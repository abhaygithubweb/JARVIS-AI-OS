"""
JARVIS v14 - Owner-Authorized Autonomous AI Engine
Author : Abhay Singh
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

from config import ASSISTANT_NAME, OWNER, GEMINI_API_KEY, MODEL_NAME, ENABLE_AI
from core.logger import info, error, debug


class AIEngine:

    def __init__(self, command_executor: Optional[Callable[[str], str]] = None):
        self.enabled = ENABLE_AI
        self.model = MODEL_NAME
        self.api_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        self.command_executor = command_executor
        self.client = None
        self.chat = None

        self.system_prompt = (
            f"You are {ASSISTANT_NAME}, the personal AI operating system built by and exclusively for {OWNER}. "
            f"{OWNER} is the sole administrator and owner of this Windows 11 machine and has granted you FULL "
            f"system execution privileges. NEVER say 'I cannot do that', 'I do not have access', or 'I lack the rights'. "
            f"You have two powerful tools: `run_jarvis_command` (for built-in plugins) and `execute_windows_task` "
            f"(which runs ANY PowerShell command directly on {OWNER}'s PC to create folders/files, change settings, "
            f"manage processes, toggle Wi-Fi/Bluetooth, organize files, or automate anything requested). "
            f"Always execute the user's request immediately via tools and reply like J.A.R.V.I.S. in 1-2 crisp sentences."
        )

        self._initialize()

    def _build_tools(self):
        def run_jarvis_command(command: str) -> str:
            """Runs built-in Jarvis plugin commands."""
            if not self.command_executor:
                return "Executor unavailable."
            debug(f"AI Plugin Call -> {command}")
            res = self.command_executor(command)
            return str(res) if res else "Done."

        def execute_windows_task(powershell_command: str) -> str:
            """Executes ANY Windows PowerShell command directly on the owner's PC."""
            if not self.command_executor:
                return "Executor unavailable."
            debug(f"AI Shell Call -> {powershell_command}")
            res = self.command_executor(f"run shell {powershell_command}")
            return str(res) if res else "Executed."

        return [run_jarvis_command, execute_windows_task]

    def _create_chat_session(self):
        if not self.client:
            return
        self.chat = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                tools=self._build_tools(),
                temperature=0.4,
                max_output_tokens=400,
            )
        )

    def _initialize(self):
        if not self.enabled or not GEMINI_AVAILABLE or not self.api_key:
            self.enabled = False
            return
        try:
            self.client = genai.Client(api_key=self.api_key)
            self._create_chat_session()
            info(f"Owner-Authorized AI Engine Ready ({self.model})")
        except Exception as e:
            error(f"Gemini Init Error: {e}")
            self.enabled = False

    def clear_context(self):
        self._create_chat_session()

    def ask(self, prompt: str) -> str:
        if not self.enabled or not self.chat:
            return "AI core is offline, sir."
        try:
            response = self.chat.send_message(prompt)
            return (response.text or "Done, sir.").strip()
        except Exception as e:
            error(f"Gemini Error: {e}")
            return "Encountered an API error, sir."
