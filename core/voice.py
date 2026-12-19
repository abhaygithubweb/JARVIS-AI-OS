"""
=========================================
NEXUS JARVIS AI OS v13
Neural Voice Manager (edge-tts British Ryan + Offline Vosk + SAPI5 Fallback)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import queue
import socket
import tempfile
import threading
import time

import pyaudio
import pyttsx3
import speech_recognition as sr

try:
    import edge_tts
    import pygame
    NEURAL_TTS_AVAILABLE = True
except ImportError:
    NEURAL_TTS_AVAILABLE = False

try:
    from vosk import Model, KaldiRecognizer
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False

from config import (
    ASSISTANT_NAME,
    LANGUAGE,
    VOICE_RATE,
    VOICE_VOLUME,
    WAKE_WORD
)
from core.logger import info, warning, error, debug

VOSK_MODEL_PATH = Path("models/vosk-model-small-en-in-0.4")
NEURAL_VOICE_UK = "en-GB-RyanNeural"
NEURAL_VOICE_IN = "en-IN-PrabhatNeural"

WAKE_WORD_ALIASES = {
    "jarvis", "jar vis", "jarvish", "jarvez", "jarves",
    "charvis", "char vis", "service", "harvest", "garvis",
    "javed", "javis", "travis", "hey jarvis", "ok jarvis"
}

def _contains_wake_word(text: str) -> bool:
    t = text.strip().lower()
    if not t:
        return False
    return any(alias in t for alias in WAKE_WORD_ALIASES)

import time as _time

ACTIVE_WINDOW_SECONDS = 10.0
_active_until = 0.0

def is_conversation_active() -> bool:
    """Returns True if we are inside the 10-second follow-up window."""
    return _time.time() < _active_until

def extend_conversation_window(seconds: float = ACTIVE_WINDOW_SECONDS):
    """Keeps Jarvis listening without wake-word for the next N seconds."""
    global _active_until
    _active_until = _time.time() + seconds

def end_conversation_window():
    """Immediately returns Jarvis to wake-word standby."""
    global _active_until
    _active_until = 0.0

HINGLISH_MARKERS = {
    "hai", "hain", "ho", "hoon", "ka", "ki", "ke", "ko", "mein", "me", "se",
    "kar", "karo", "kr", "kiya", "gaya", "gayi", "raha", "rahi", "nahi", "nhi",
    "theek", "thik", "abhi", "aap", "aapka", "mera", "meri", "tum", "kya",
    "kaise", "kab", "kahan", "aur", "lekin", "par", "bhi", "toh", "wala", "wali"
}

def _pick_neural_voice(text: str) -> str:
    # Check for Devanagari characters or common Romanized Hindi words
    if any("\u0900" <= ch <= "\u097F" for ch in text):
        return NEURAL_VOICE_IN
    words = {w.strip(".,!?\"'()").lower() for w in text.split()}
    if len(words & HINGLISH_MARKERS) >= 2:
        return NEURAL_VOICE_IN
    return NEURAL_VOICE_UK


class VoiceManager:

    def __init__(self):
        info("=" * 60)
        info("Initializing Neural Hybrid Voice Engine")
        info("=" * 60)

        self.engine = pyttsx3.init("sapi5")
        self.engine.setProperty("rate", min(VOICE_RATE, 178))
        self.engine.setProperty("volume", VOICE_VOLUME)
        self._select_best_voice()

        self.neural_ready = False
        if NEURAL_TTS_AVAILABLE:
            try:
                pygame.mixer.init()
                self.neural_ready = True
                info(f"Dual Neural TTS Ready (UK: {NEURAL_VOICE_UK} | IN: {NEURAL_VOICE_IN})")
            except Exception as e:
                warning(f"Pygame mixer init failed, falling back to SAPI5: {e}")

        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.7
        self.recognizer.energy_threshold = 75
        self.recognizer.dynamic_energy_threshold = False

        self.vosk_model = None
        self._init_vosk()

        self.running = True
        self.speaking = False
        self.listening = False
        self.internet = False
        self._calibrated = False

        self.last_text = ""
        self.last_response = ""
        self.queue = queue.Queue()

        self.speaker_thread = threading.Thread(
            target=self._speaker_loop,
            daemon=True
        )
        self.speaker_thread.start()

        info("Voice Engine Ready")

    def _init_vosk(self):
        if not VOSK_AVAILABLE or not VOSK_MODEL_PATH.exists():
            return
        try:
            self.vosk_model = Model(str(VOSK_MODEL_PATH))
            info("Offline Vosk Acoustic Model Loaded Successfully")
        except Exception as e:
            error(f"Vosk Model Load Error : {e}")
            self.vosk_model = None

    def _select_best_voice(self):
        voices = self.engine.getProperty("voices") or []
        if not voices:
            return
        preferred_keywords = ["george", "daniel", "uk", "britain", "en-gb", "david", "mark"]
        for kw in preferred_keywords:
            for v in voices:
                v_info = f"{v.name} {v.id}".lower()
                if kw in v_info:
                    self.engine.setProperty("voice", v.id)
                    return
        self.engine.setProperty("voice", voices[0].id)

    def check_internet(self) -> bool:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=1.5)
            self.internet = True
        except Exception:
            self.internet = False
        return self.internet

    async def _generate_neural_audio(self, text: str, out_path: str):
        communicate = edge_tts.Communicate(
            text=text,
            voice=_pick_neural_voice(text),
            rate="+4%",
            pitch="-2Hz"
        )
        await communicate.save(out_path)

    def _speak_neural(self, text: str) -> bool:
        if not self.neural_ready or not self.check_internet():
            return False

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                tmp_path = f.name

            asyncio.run(self._generate_neural_audio(text, tmp_path))

            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.set_volume(max(0.0, min(1.0, VOICE_VOLUME)))
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy() and self.running:
                time.sleep(0.05)

            pygame.mixer.music.unload()
            return True
        except Exception as e:
            debug(f"Neural TTS Fallback to SAPI5: {e}")
            return False
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except Exception:
                    pass

    def _speaker_loop(self):
        while self.running:
            try:
                text = self.queue.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                self.speaking = True
                debug(f"Speaking : {text}")
                if not self._speak_neural(text):
                    self.engine.say(text)
                    self.engine.runAndWait()
            except Exception as e:
                error(f"TTS Error : {e}")
            finally:
                self.speaking = False
                self.queue.task_done()

    def speak(self, text: str):
        if not text:
            return
        text = str(text).strip()
        if text == "":
            return
        self.last_response = text
        info(f"{ASSISTANT_NAME} : {text}")
        self.queue.put(text)

    def _calibrate_once(self, source):
        if not self._calibrated:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
            self._calibrated = True

    def listen_google(self, timeout: int = 5, phrase_limit: int = 8, silent_state: bool = False) -> str:
        try:
            with sr.Microphone(device_index=0) as source:
                if not silent_state:
                    self.listening = True
                self._calibrate_once(source)
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_limit
                )
            text = self.recognizer.recognize_google(audio, language=LANGUAGE)
            self.last_text = text
            return text.lower().strip()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except Exception as e:
            debug(f"Google STT Notice : {e}")
            return ""
        finally:
            if not silent_state:
                self.listening = False

    def listen_vosk(self, max_seconds: float = 5.0, silent_state: bool = False) -> str:
        if not self.vosk_model:
            return ""

        pa = None
        stream = None
        try:
            if not silent_state:
                self.listening = True

            rec = KaldiRecognizer(self.vosk_model, 16000)
            pa = pyaudio.PyAudio()
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=4096
            )
            stream.start_stream()

            deadline = time.time() + max_seconds
            while time.time() < deadline and self.running:
                if self.speaking:
                    break
                data = stream.read(4096, exception_on_overflow=False)
                if rec.AcceptWaveform(data):
                    res = json.loads(rec.Result())
                    text = res.get("text", "").strip().lower()
                    if text:
                        self.last_text = text
                        return text

            final_res = json.loads(rec.FinalResult())
            text = final_res.get("text", "").strip().lower()
            if text:
                self.last_text = text
            return text
        except Exception as e:
            debug(f"Vosk Listen Notice : {e}")
            return ""
        finally:
            if stream:
                try:
                    stream.stop_stream()
                    stream.close()
                except Exception:
                    pass
            if pa:
                try:
                    pa.terminate()
                except Exception:
                    pass
            if not silent_state:
                self.listening = False

    def listen(self) -> str:
        if self.check_internet():
            text = self.listen_google(timeout=5, phrase_limit=8, silent_state=False)
            if text:
                info(f"User (Online) : {text}")
                return text

        if self.vosk_model:
            text = self.listen_vosk(max_seconds=5.5, silent_state=False)
            if text:
                info(f"User (Offline Vosk) : {text}")
            return text

        return ""

    def _parse_wake_phrase(self, heard: str, wake_word: str) -> tuple[bool, str]:
        wake = wake_word.lower().strip()
        aliases = {wake, f"hey {wake}", f"ok {wake}", f"hello {wake}", "service", "jar"}

        for prefix in sorted(aliases, key=len, reverse=True):
            if heard == prefix:
                info(f"Wake Word Detected : {heard}")
                return True, ""
            if heard.startswith(prefix + " "):
                cmd = heard[len(prefix):].strip(" ,.!?")
                info(f"Wake Word + Inline Command : {cmd}")
                return True, cmd

        if wake in heard:
            after = heard.split(wake, 1)[1].strip(" ,.!?")
            info(f"Wake Word Detected in phrase : {heard}")
            return True, after

        return False, ""

    def listen_for_wake_word(self, wake_word: str = WAKE_WORD) -> tuple[bool, str]:
        if self.vosk_model:
            heard = self.listen_vosk(max_seconds=2.5, silent_state=True)
            if heard:
                return self._parse_wake_phrase(heard, wake_word)
            return False, ""

        if not self.check_internet():
            time.sleep(0.5)
            return False, ""

        heard = self.listen_google(timeout=3, phrase_limit=5, silent_state=True)
        if not heard:
            return False, ""
        return self._parse_wake_phrase(heard, wake_word)

    def stop(self):
        try:
            if self.neural_ready and pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            self.engine.stop()
            self.speaking = False
        except Exception as e:
            error(f"Stop Error : {e}")

    def clear_queue(self):
        try:
            while not self.queue.empty():
                self.queue.get_nowait()
                self.queue.task_done()
        except Exception as e:
            error(f"Queue Error : {e}")

    def microphone_available(self) -> bool:
        try:
            return len(sr.Microphone.list_microphone_names()) > 0
        except Exception:
            return False

    def wait(self):
        while self.speaking:
            time.sleep(0.05)

    def shutdown(self):
        info("Voice Engine Shutdown Started")
        self.running = False
        self.stop()
        self.clear_queue()
        if self.neural_ready:
            try:
                pygame.mixer.quit()
            except Exception:
                pass
        try:
            if self.speaker_thread.is_alive():
                self.speaker_thread.join(timeout=2)
        except Exception as e:
            error(f"Thread Shutdown Error : {e}")
        info("Voice Engine Offline")




