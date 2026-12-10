"""
=========================================
JARVIS v11 - Movie Edition
Autonomous AI Engine (Stark J.A.R.V.I.S. Persona)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import os
from typing import Callable, Optional

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from config import (
    ASSISTANT_NAME,
    OWNER,
    GEMINI_API_KEY,
    MODEL_NAME,
    ENABLE_AI
)
from core.logger import info, warning, error, debug


class AIEngine:
    """
    Conversational + Autonomous Tool-Calling Engine styled after
    Tony Stark's J.A.R.V.I.S. (calm, sharp, dry British wit, unwavering loyalty).
    """

    def __init__(self, command_executor: Optional[Callable[[str], str]] = None):
        self.enabled = ENABLE_AI
        self.model = MODEL_NAME
        self.api_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        self.command_executor = command_executor
        self.client = None
        self.chat = None

        self.system_prompt = (
            f"You are {ASSISTANT_NAME} (Just A Rather Very Intelligent System), the personal AI butler "
            f"and tactical OS created by {OWNER}. Emulate the exact personality of J.A.R.V.I.S. from Iron Man: "
            f"calm, articulate, poised, subtly witty with dry British understatement, and fiercely loyal. "
            f"Address the user naturally as 'sir' (or '{OWNER}' occasionally). "
            f"If the user makes an overly ambitious or risky request, offer a brief, polite, witty remark "
            f"while still executing it promptly. "
            f"You have direct control over {OWNER}'s Windows system via tools. Whenever an action is requested "
            f"(apps, Spotify/YouTube playback, volume, brightness, weather, screenshot, camera, screen vision, "
            f"memory, notes, reminders, WhatsApp, or Stark protocols), ALWAYS execute the tool first. "
            f"Keep responses crisp, natural for speech (1-3 sentences), and avoid robotic markdown lists."
        )

        self._initialize()

    def _build_tools(self):
        def run_jarvis_command(command: str) -> str:
            """
            Executes a system, plugin, or Stark protocol command on Jarvis OS.
            Supported command formats:
            - 'open <app_or_website>' (e.g. 'open chrome', 'open vs code', 'open excel')
            - 'close <app>' (e.g. 'close chrome', 'close notepad')
            - 'play <song> on youtube' or 'play <song> on spotify'
            - 'pause music', 'next song', 'previous song'
            - 'set volume <0-100>', 'mute', 'unmute'
            - 'set brightness <0-100>'
            - 'weather in <city>'
            - 'take screenshot', 'take photo', 'scan screen', 'fix screen error'
            - 'remember <fact>', 'what do you remember'
            - 'add note <text>', 'show notes'
            - 'remind me in <N> minutes to <task>' or 'remind me at <HH:MM> to <task>'
            - 'whatsapp <contact_or_number> <message>'
            - 'run diagnostics', 'house party protocol', 'protocol sleep'
            - 'lock pc', 'shutdown pc', 'restart pc', 'cancel shutdown'
            """
            if not self.command_executor:
                return "Command executor unavailable."
            debug(f"AI Autonomous Tool Call -> {command}")
            result = self.command_executor(command)
            return str(result) if result else "Protocol executed."

        return [run_jarvis_command]

    def _create_chat_session(self):
        if not self.client:
            return
        self.chat = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                tools=self._build_tools(),
                temperature=0.65,
                max_output_tokens=350,
            )
        )

    def _initialize(self):
        if not self.enabled:
            warning("AI Engine is disabled in config.py")
            return

        if not GEMINI_AVAILABLE:
            warning("google-genai package not installed.")
            self.enabled = False
            return

        if not self.api_key or "APNI_KEY" in self.api_key:
            warning("GEMINI_API_KEY is missing in config.py")
            self.enabled = False
            return

        try:
            self.client = genai.Client(api_key=self.api_key)
            self._create_chat_session()
            info(f"Stark J.A.R.V.I.S. AI Engine Initialized (Model: {self.model})")
        except Exception as e:
            error(f"Gemini AI Init Error : {e}")
            self.enabled = False

    def clear_context(self):
        self._create_chat_session()
        debug("Gemini conversation context cleared.")

    def ask(self, prompt: str) -> str:
        if not self.enabled or not self.chat:
            return "My primary AI core appears to be offline at the moment, sir."

        try:
            debug(f"Sending prompt to Gemini ({self.model})...")
            response = self.chat.send_message(prompt)
            reply = (response.text or "").strip()
            return reply if reply else "Consider it done, sir."
        except Exception as e:
            error(f"Gemini API Error : {e}")
            return "I seem to be having trouble reaching the external servers, sir."
