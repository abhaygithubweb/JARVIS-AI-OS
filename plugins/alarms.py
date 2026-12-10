"""
JARVIS v11 - Proactive Alarms & Reminders Plugin
"""
from datetime import datetime, timedelta
import re
import threading
import time
from typing import Callable, List, Dict

_reminders: List[Dict] = []
_voice_callback: Callable[[str], None] | None = None
_scheduler_started = False


def set_voice_callback(fn: Callable[[str], None]):
    global _voice_callback
    _voice_callback = fn


def _scheduler_loop():
    while True:
        now = datetime.now()
        due = [r for r in _reminders if not r["fired"] and now >= r["trigger_at"]]
        for item in due:
            item["fired"] = True
            msg = f"Reminder, sir: {item['task']}"
            if _voice_callback:
                _voice_callback(msg)
        time.sleep(1)


def _ensure_scheduler():
    global _scheduler_started
    if not _scheduler_started:
        threading.Thread(target=_scheduler_loop, daemon=True).start()
        _scheduler_started = True


def set_reminder(arg: str = ""):
    """
    Examples:
      - remind me in 10 minutes to check the server
      - remind me in 30 seconds to drink water
      - remind me at 20:30 to take creatine
      - remind me at 8:30 pm to study cybersecurity
    """
    _ensure_scheduler()
    text = arg.lower().strip()

    # Pattern 1: "in X minutes/seconds/hours to <task>"
    rel = re.match(r"^in\s+(\d+)\s*(second|seconds|sec|minute|minutes|min|hour|hours|hr)\s*(?:to|that)?\s*(.*)$", text)
    if rel:
        amount = int(rel.group(1))
        unit = rel.group(2)
        task = rel.group(3).strip() or "Scheduled timer complete"

        if unit.startswith("sec"):
            delta = timedelta(seconds=amount)
        elif unit.startswith("min"):
            delta = timedelta(minutes=amount)
        else:
            delta = timedelta(hours=amount)

        trigger = datetime.now() + delta
        _reminders.append({"task": task, "trigger_at": trigger, "fired": False})
        return f"Timer set for {trigger.strftime('%I:%M:%S %p')}: {task}."

    # Pattern 2: "at HH:MM [am/pm] to <task>"
    abs_m = re.match(r"^at\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*(?:to|that)?\s*(.*)$", text)
    if abs_m:
        hour = int(abs_m.group(1))
        minute = int(abs_m.group(2) or 0)
        meridiem = abs_m.group(3)
        task = abs_m.group(4).strip() or "Alarm"

        if meridiem == "pm" and hour < 12:
            hour += 12
        elif meridiem == "am" and hour == 12:
            hour = 0

        now = datetime.now()
        trigger = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if trigger <= now:
            trigger += timedelta(days=1)

        _reminders.append({"task": task, "trigger_at": trigger, "fired": False})
        return f"Reminder scheduled for {trigger.strftime('%I:%M %p')}: {task}."

    return "Try: 'remind me in 15 minutes to review code' or 'remind me at 8:30 pm to take creatine'."


def list_reminders():
    active = [r for r in _reminders if not r["fired"]]
    if not active:
        return "You have no active reminders, sir."
    lines = [
        f"{i}. {r['task']} at {r['trigger_at'].strftime('%I:%M %p')}"
        for i, r in enumerate(active, start=1)
    ]
    return "Active reminders:\n" + "\n".join(lines)


def register(router):
    _ensure_scheduler()
    router.register("remind me", set_reminder, prefix=True)
    router.register("set reminder", set_reminder, prefix=True)
    router.register("set timer", set_reminder, prefix=True)
    router.register("set alarm", set_reminder, prefix=True)
    router.register("show reminders", list_reminders)
    router.register("my reminders", list_reminders)
