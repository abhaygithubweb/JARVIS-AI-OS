"""
=========================================
JARVIS v11
Autonomous Brain Engine
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional, List
import importlib
import pkgutil
import plugins
import platform
import psutil

from config import ASSISTANT_NAME, VERSION, OWNER
from core.logger import info, warning, error, debug
from core.command_router import CommandRouter
from core.ai import AIEngine
from core.memory import MemoryManager


class Brain:

    def __init__(self):
        self.router = CommandRouter()
        self.memory = MemoryManager()
        # Pass router execution capability to Gemini for Autonomous Function Calling
        self.ai = AIEngine(command_executor=self._execute_from_ai)

        self.history: List[str] = []
        self.max_history = 100

        info("Autonomous Brain Initialized")

    def _execute_from_ai(self, command: str) -> str:
        cleaned = self.preprocess_command(command)
        builtin = self.handle_builtin(cleaned)
        if builtin is not None:
            return builtin
        plugin_res = self.handle_plugins(cleaned)
        if plugin_res is not None:
            return plugin_res
        return f"No matching tool found for '{command}'."

    def preprocess_command(self, command: str) -> str:
        if command is None:
            return ""
        command = command.lower().strip()
        return " ".join(command.split())

    def add_history(self, command: str):
        self.history.append(command)
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def clear_history(self):
        self.history.clear()
        info("Command History Cleared")

    def get_time(self):
        return datetime.now().strftime("%I:%M %p")

    def get_date(self):
        return datetime.now().strftime("%d %B %Y")

    def get_day(self):
        return datetime.now().strftime("%A")

    def system_info(self):
        return f"{platform.system()} {platform.release()}"

    def cpu_usage(self):
        return psutil.cpu_percent()

    def ram_usage(self):
        return psutil.virtual_memory().percent

    def battery(self):
        battery = psutil.sensors_battery()
        if battery is None:
            return "Battery not detected."
        return f"{battery.percent}%"

    def introduce_owner(self):
        return f"My creator is {OWNER}. I am {ASSISTANT_NAME} version {VERSION}."

    def handle_builtin(self, command: str) -> Optional[str]:
        if command in ("time", "what is the time", "current time"):
            return f"The current time is {self.get_time()}."
        if command in ("date", "today date", "current date"):
            return f"Today is {self.get_date()}."
        if command in ("day", "today"):
            return f"Today is {self.get_day()}."
        if command == "cpu":
            return f"CPU Usage is {self.cpu_usage()} percent."
        if command == "ram":
            return f"RAM Usage is {self.ram_usage()} percent."
        if command == "battery":
            return f"Battery level is {self.battery()}."
        if command in ("system", "system info"):
            return self.system_info()
        if command in ("introduce yourself", "introduce myself", "who made you"):
            return self.introduce_owner()
        if command == "version":
            return f"{ASSISTANT_NAME} Version {VERSION}"
        if command == "history":
            return "\n".join(self.history[-10:]) if self.history else "History is empty."
        if command == "clear history":
            self.clear_history()
            return "History cleared."
        return None

    def handle_plugins(self, command: str) -> Optional[str]:
        try:
            result = self.router.execute(command)
            if result is not None:
                return result
        except Exception as e:
            error(f"Plugin Error : {e}")
            return "Plugin execution failed."
        return None

    def handle_ai(self, command: str) -> str:
        debug("AI Autonomous Fallback Activated")
        self.memory.load_all()
        context = self.memory.build_context_prompt()

        if context:
            enriched_prompt = f"[Context from user's saved memory]\n{context}\n\n[User query]\n{command}"
            return self.ai.ask(enriched_prompt)

        return self.ai.ask(command)

    def process(self, command: str) -> str:
        try:
            command = self.preprocess_command(command)
            if command == "":
                return ""

            debug(f"Processing : {command}")
            self.add_history(command)

            response = self.handle_builtin(command)
            if response is not None:
                info("Built-in Command Executed")
                return response

            response = self.handle_plugins(command)
            if response is not None:
                info("Plugin Command Executed")
                return response

            return self.handle_ai(command)

        except Exception as e:
            error(f"Brain Error : {e}")
            return "Sorry sir, something went wrong."

    def reset(self):
        self.clear_history()
        self.ai.clear_context()

    def shutdown(self):
        info("Brain Shutdown")
        self.memory.save_all()
        self.reset()
        return "Brain Offline."

    def load_plugins(self):
        info("Loading Plugins...")
        loaded_count = 0

        for _, module_name, _ in pkgutil.iter_modules(plugins.__path__):
            if module_name.startswith("_"):
                continue
            try:
                module = importlib.import_module(f"plugins.{module_name}")
                if hasattr(module, "register"):
                    module.register(self.router)
                    loaded_count += 1
                    info(f"Plugin Loaded : {module_name}")
            except Exception as e:
                error(f"Failed to load plugin '{module_name}' : {e}")

        info(f"Total Plugins Loaded : {loaded_count}")

    def startup(self):
        info("Brain Startup")
        self.memory.load_all()
        self.load_plugins()
        info("Brain Ready")
