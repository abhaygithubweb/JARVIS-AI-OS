"""
=========================================
JARVIS v11 - Movie Edition
Assistant Controller
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import time
from typing import Optional

from config import (
    ASSISTANT_NAME,
    VERSION,
    OWNER,
    WAKE_WORD,
    ENABLE_VOICE
)

from core.logger import info, warning, error, debug
from core.brain import Brain
from core.voice import VoiceManager


class Assistant:

    def __init__(self):
        info("=" * 60)
        info(f"{ASSISTANT_NAME} v{VERSION} Starting...")
        info("=" * 60)

        self.brain = Brain()
        self.voice = None

        if ENABLE_VOICE:
            self.voice = VoiceManager()

        self.running = False
        self.listening = False
        self.processing = False
        self.start_time = time.time()

        self.current_command: Optional[str] = None
        self.current_response: Optional[str] = None

        info("Assistant Initialized")

    @property
    def uptime(self):
        return int(time.time() - self.start_time)

    def startup(self):
        info("Assistant Startup")
        self.brain.startup()
        self.running = True

        if self.voice:
            self.voice.speak(
                f"All systems are now fully operational. At your service, {OWNER}."
            )

        info("Assistant Ready")

    def speak(self, text: str):
        self.current_response = text
        info(f"{ASSISTANT_NAME} : {text}")
        if self.voice:
            self.voice.speak(text)

    def listen(self) -> str:
        if not self.voice:
            warning("Voice Engine Disabled")
            return ""

        self.listening = True
        debug("Listening...")

        try:
            command = self.voice.listen()
        except Exception as e:
            error(f"Listen Error : {e}")
            command = ""

        self.listening = False
        return command

    def process_command(self, command: str) -> str:
        if not command:
            return ""

        self.processing = True
        self.current_command = command
        debug(f"User : {command}")

        response = self.brain.process(command)
        self.processing = False
        return response

    def execute(self, command: str) -> str:
        response = self.process_command(command)
        if response:
            self.speak(response)
        return response

    def run(self):
        if self.running:
            warning("Assistant Already Running")
            return

        self.startup()

        while self.running:
            try:
                if not self.voice:
                    time.sleep(0.5)
                    continue

                if self.voice.speaking:
                    time.sleep(0.2)
                    continue

                detected, inline_cmd = self.voice.listen_for_wake_word(WAKE_WORD)
                if not detected:
                    continue

                command = inline_cmd
                if not command:
                    self.speak("At your service, sir.")
                    self.voice.wait()
                    command = self.listen()

                if not command:
                    continue

                if command.lower() in ("exit", "quit", "shutdown jarvis", "stop jarvis"):
                    self.shutdown()
                    break

                response = self.execute(command)
                debug(f"Response : {response}")

            except KeyboardInterrupt:
                warning("Keyboard Interrupt")
                self.shutdown()
                break
            except Exception as e:
                error(f"Assistant Error : {e}")
                self.speak("I appear to have encountered a minor malfunction, sir.")

    def shutdown(self):
        if not self.running:
            return

        info("Assistant Shutdown Initiated")
        self.running = False
        self.listening = False
        self.processing = False

        if self.voice:
            self.voice.speak(f"Powering down all systems. Until next time, {OWNER}.")
            self.voice.wait()
            self.voice.shutdown()

        self.brain.shutdown()
        info("Assistant Offline")
