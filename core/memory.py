"""
=========================================
JARVIS v10
Long-Term Memory & Notes Manager
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from config import MEMORY_FILE, NOTES_FILE, OWNER_FILE, ENABLE_MEMORY
from core.logger import info, warning, error, debug


class MemoryManager:
    """
    Handles persistent JSON storage for owner profile, long-term facts, and notes.
    """

    def __init__(self):
        self.enabled = ENABLE_MEMORY
        self.memory_path = Path(MEMORY_FILE)
        self.notes_path = Path(NOTES_FILE)
        self.owner_path = Path(OWNER_FILE)

        self.memory_data: Dict[str, Any] = {"facts": [], "preferences": {}}
        self.notes_data: Dict[str, List[Dict[str, str]]] = {"notes": []}
        self.owner_data: Dict[str, Any] = {}

        if self.enabled:
            self.load_all()

    # --------------------------------------------------
    # File Helpers
    # --------------------------------------------------

    def _read_json(self, path: Path, default: Any) -> Any:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                self._write_json(path, default)
                return default
            content = path.read_text(encoding="utf-8-sig").strip()
            if not content:
                self._write_json(path, default)
                return default
            return json.loads(content)
        except Exception as e:
            error(f"Error reading {path}: {e}")
            return default

    def _write_json(self, path: Path, data: Any):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            error(f"Error writing {path}: {e}")

    def load_all(self):
        self.owner_data = self._read_json(self.owner_path, {"name": "Abhay Singh", "role": "Owner"})
        self.memory_data = self._read_json(self.memory_path, {"facts": [], "preferences": {}})
        self.notes_data = self._read_json(self.notes_path, {"notes": []})

        if "facts" not in self.memory_data or not isinstance(self.memory_data["facts"], list):
            self.memory_data["facts"] = []
        if "notes" not in self.notes_data or not isinstance(self.notes_data["notes"], list):
            self.notes_data["notes"] = []

        info(
            f"Memory Loaded ({len(self.memory_data['facts'])} facts, "
            f"{len(self.notes_data['notes'])} notes)"
        )

    def save_all(self):
        if not self.enabled:
            return
        self._write_json(self.memory_path, self.memory_data)
        self._write_json(self.notes_path, self.notes_data)
        debug("Memory & Notes Saved")

    # --------------------------------------------------
    # Facts / Long-Term Memory
    # --------------------------------------------------

    def add_fact(self, fact: str) -> str:
        fact = fact.strip()
        if not fact:
            return "Please tell me what you want me to remember."

        for item in self.memory_data["facts"]:
            if item["text"].lower() == fact.lower():
                return "I already have that saved in my memory, sir."

        entry = {
            "text": fact,
            "created_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
        }
        self.memory_data["facts"].append(entry)
        self._write_json(self.memory_path, self.memory_data)
        return f"Got it, sir. I will remember that: {fact}"

    def get_facts(self) -> List[Dict[str, str]]:
        return self.memory_data.get("facts", [])

    def forget_fact(self, keyword: str) -> str:
        keyword = keyword.lower().strip()
        if not keyword:
            return "Please specify what you want me to forget."

        before = len(self.memory_data["facts"])
        self.memory_data["facts"] = [
            f for f in self.memory_data["facts"]
            if keyword not in f["text"].lower()
        ]
        removed = before - len(self.memory_data["facts"])

        if removed > 0:
            self._write_json(self.memory_path, self.memory_data)
            return f"Removed {removed} matching memory item(s)."
        return f"I could not find anything matching '{keyword}' in my memory."

    def clear_facts(self) -> str:
        self.memory_data["facts"] = []
        self._write_json(self.memory_path, self.memory_data)
        return "All saved memories have been cleared."

    # --------------------------------------------------
    # Notes Management
    # --------------------------------------------------

    def add_note(self, text: str) -> str:
        text = text.strip()
        if not text:
            return "Please specify the note content."

        note = {
            "text": text,
            "created_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
        }
        self.notes_data["notes"].append(note)
        self._write_json(self.notes_path, self.notes_data)
        return f"Note added: {text}"

    def get_notes(self) -> List[Dict[str, str]]:
        return self.notes_data.get("notes", [])

    def delete_note(self, index_or_text: str) -> str:
        notes = self.notes_data.get("notes", [])
        if not notes:
            return "You do not have any saved notes."

        query = index_or_text.strip()
        if query.isdigit():
            idx = int(query) - 1
            if 0 <= idx < len(notes):
                removed = notes.pop(idx)
                self._write_json(self.notes_path, self.notes_data)
                return f"Deleted note {idx + 1}: {removed['text']}"
            return f"Invalid note number. You have {len(notes)} notes."

        before = len(notes)
        self.notes_data["notes"] = [
            n for n in notes if query.lower() not in n["text"].lower()
        ]
        if len(self.notes_data["notes"]) < before:
            self._write_json(self.notes_path, self.notes_data)
            return f"Deleted notes matching '{query}'."
        return f"No note found matching '{query}'."

    def clear_notes(self) -> str:
        self.notes_data["notes"] = []
        self._write_json(self.notes_path, self.notes_data)
        return "All notes cleared."

    # --------------------------------------------------
    # AI Context Summary
    # --------------------------------------------------

    def build_context_prompt(self) -> str:
        facts = [f["text"] for f in self.get_facts()[-15:]]
        notes = [n["text"] for n in self.get_notes()[-10:]]

        parts = []
        if facts:
            parts.append("Saved facts about the user: " + "; ".join(facts))
        if notes:
            parts.append("User's current notes: " + "; ".join(notes))

        return "\n".join(parts)
