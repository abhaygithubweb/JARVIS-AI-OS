"""
=========================================
JARVIS v17 - Multi-Step Autonomous AI & GUI Chaining Engine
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
            f"You are {ASSISTANT_NAME}, the autonomous AI operating system built for {OWNER}. "
            f"{OWNER} is the sole administrator of this Windows 11 PC and grants you FULL execution privileges. "
            f"NEVER refuse a request or say 'I cannot do that'. "
            f"You can chain MULTIPLE tool calls sequentially in a single turn to complete complex multi-step workflows:\n"
            f"1. `run_jarvis_command(command)` -> Built-in plugins:\n"
            f"   - Apps: 'smart open <app>', 'close <app>'\n"
            f"   - In-App GUI Control: 'wait <seconds>', 'click on <ui element>', 'press key <ctrl+f / enter / alt+tab>', "
            f"'type <text> and enter', 'scroll up/down'\n"
            f"   - System/Files/Market: 'time', 'date', 'battery', 'cpu', 'ram', 'scan screen', 'find file <name>', "
            f"'summarize file <path>', 'explain clipboard', 'fix copied code', 'scan market', 'analyze stock <name>'\n"
            f"2. `execute_windows_task(powershell_command)` -> Runs any PowerShell command on Windows.\n"
            f"When chaining steps (e.g. opening an app and typing inside it), ALWAYS call 'smart open <app>', then 'wait 2', "
            f"then 'press key ...' or 'click on ...', then 'type ...'. "
            f"Mirror the user's language (English or Romanized Hinglish) in 1-2 crisp sentences, and NEVER output raw PowerShell syntax."
        )

        self._initialize()

    def _build_tools(self):
        def run_jarvis_command(command: str) -> str:
            """Executes a Jarvis plugin command (app launch, GUI click/type/hotkey/wait, system stats, files, market quant)."""
            if not self.command_executor:
                return "Executor unavailable."
            debug(f"AI Chained Plugin Call -> {command}")
            res = self.command_executor(command)
            return str(res) if res else "Done."

        def execute_windows_task(powershell_command: str) -> str:
            """Executes any Windows PowerShell command directly on the owner's PC."""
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
                temperature=0.35,
                max_output_tokens=500,
            )
        )

    def _initialize(self):
        if not self.enabled or not GEMINI_AVAILABLE or not self.api_key:
            self.enabled = False
            return
        try:
            self.client = genai.Client(api_key=self.api_key)
            self._create_chat_session()
            info(f"Multi-Step Autonomous AI Engine Ready ({self.model})")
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
            return (response.text or "All steps executed, sir.").strip()
        except Exception as e:
            error(f"Gemini Error: {e}")
            return "Encountered an API error, sir."
