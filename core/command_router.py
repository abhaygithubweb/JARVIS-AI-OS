"""
=========================================
JARVIS v10
Command Router (Exact + Prefix + Natural Suffix)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import inspect
from typing import Callable, Dict, List, Tuple

from core.logger import info, warning


class CommandRouter:

    def __init__(self):
        self.routes: Dict[str, Callable] = {}
        self.prefix_routes: List[Tuple[str, Callable]] = []
        # Pattern routes: (start_prefix, end_suffix, fn) e.g. ("play", "on youtube", fn)
        self.pattern_routes: List[Tuple[str, str, Callable]] = []

        info("Command Router Initialized")

    def _invoke(self, function: Callable, arg: str = ""):
        sig = inspect.signature(function)
        if len(sig.parameters) == 0:
            return function()
        return function(arg)

    def register(self, command: str, function: Callable, prefix: bool = False):
        command = command.lower().strip()

        if prefix:
            self.prefix_routes = [
                (p, fn) for p, fn in self.prefix_routes if p != command
            ]
            self.prefix_routes.append((command, function))
            self.prefix_routes.sort(key=lambda item: len(item[0]), reverse=True)
            info(f"Registered Prefix : {command}")
        else:
            self.routes[command] = function
            info(f"Registered : {command}")

    def register_pattern(self, start_prefix: str, end_suffix: str, function: Callable):
        start_prefix = start_prefix.lower().strip()
        end_suffix = end_suffix.lower().strip()
        self.pattern_routes.append((start_prefix, end_suffix, function))
        self.pattern_routes.sort(key=lambda item: len(item[0]) + len(item[1]), reverse=True)
        info(f"Registered Pattern : {start_prefix} * {end_suffix}")

    def unregister(self, command: str):
        command = command.lower().strip()
        if command in self.routes:
            del self.routes[command]
            info(f"Removed : {command}")
        self.prefix_routes = [
            (p, fn) for p, fn in self.prefix_routes if p != command
        ]

    def execute(self, command: str):
        command = command.lower().strip()

        # 1. Exact match check
        if command in self.routes:
            return self._invoke(self.routes[command])

        # 2. Pattern match check (e.g. "play gale lag ja on youtube" -> arg="gale lag ja")
        for start_p, end_s, function in self.pattern_routes:
            if command.startswith(start_p + " ") and command.endswith(" " + end_s):
                arg = command[len(start_p):-len(end_s)].strip()
                if arg:
                    return self._invoke(function, arg)

        # 3. Prefix match check
        for prefix, function in self.prefix_routes:
            if command == prefix:
                return self._invoke(function, "")
            if command.startswith(prefix + " "):
                arg = command[len(prefix):].strip()
                return self._invoke(function, arg)

        warning(f"Unknown Command : {command}")
        return None

    def list_commands(self):
        exact = list(self.routes.keys())
        prefixes = [f"{p} *" for p, _ in self.prefix_routes]
        patterns = [f"{s} * {e}" for s, e, _ in self.pattern_routes]
        return sorted(exact + prefixes + patterns)
