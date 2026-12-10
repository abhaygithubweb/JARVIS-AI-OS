"""
=========================================
NEXUS JARVIS AI OS v12
Hybrid Voice Manager (Offline Vosk Wake-Word + Online Google STT)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import queue
import socket
import threading
import time

import pyaudio
import pyttsx3
import speech_recognition as sr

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


class VoiceManager:

    def __init__(self):
        info("=" * 60)
        info("Initializing Hybrid Voice Engine")
        info("=" * 60)

        self.engine = pyttsx3.init("sapi5")
        self.engine.setProperty("rate", min(VOICE_RATE, 178))
        self.engine.setProperty("volume", VOICE_VOLUME)
        self._select_best_voice()

        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.7
        self.recognizer.energy_threshold = 250
        self.recognizer.dynamic_energy_threshold = True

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
        if not VOSK_AVAILABLE:
            warning("Vosk package not installed; using online wake-word fallback.")
            return
        if not VOSK_MODEL_PATH.exists():
            warning(f"Vosk model not found at {VOSK_MODEL_PATH}; using online fallback.")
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
                    info(f"Selected Voice Profile : {v.name}")
                    return
        self.engine.setProperty("voice", voices[0].id)
        info(f"Selected Default Voice : {voices[0].name}")

    def status(self):
        return {
            "assistant": ASSISTANT_NAME,
            "running": self.running,
            "speaking": self.speaking,
            "listening": self.listening,
            "internet": self.internet,
            "vosk_offline": self.vosk_model is not None,
            "queue": self.queue.qsize()
        }

    def check_internet(self) -> bool:
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            self.internet = True
        except Exception:
            self.internet = False
        return self.internet

    def _speaker_loop(self):
        while self.running:
            try:
                text = self.queue.get(timeout=0.2)
            except queue.Empty:
                continue
            try:
                self.speaking = True
                debug(f"Speaking : {text}")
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
            with sr.Microphone() as source:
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
        """Offline speech recognition using local Vosk acoustic model."""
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
        """Uses Google STT when online, automatically falls back to offline Vosk."""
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
        """
        Zero-latency offline wake-word detection via Vosk (works without internet).
        Falls back to Google STT if Vosk model is unavailable.
        """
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

    def reset(self):
        self.stop()
        self.clear_queue()
        self.last_text = ""
        self.last_response = ""
        self.listening = False
        self.speaking = False

    def shutdown(self):
        info("Voice Engine Shutdown Started")
        self.running = False
        self.stop()
        self.clear_queue()
        try:
            if self.speaker_thread.is_alive():
                self.speaker_thread.join(timeout=2)
        except Exception as e:
            error(f"Thread Shutdown Error : {e}")
        info("Voice Engine Offline")
