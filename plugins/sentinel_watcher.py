"""
=========================================
JARVIS v17.5 - Proactive Battery & 8GB RAM Sentinel
Silently monitors Battery (<=20% / >=95%) & RAM (>=85%) in background
Author : Abhay Singh
=========================================
"""

from __future__ import annotations
import gc
import threading
import time

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from core.logger import info, warning
except Exception:
    def info(msg): print(f"[INFO] {msg}")
    def warning(msg): print(f"[WARN] {msg}")

# Optional TTS hook if available
_speak_fn = None
try:
    from core.voice import speak as _voice_speak
    _speak_fn = _voice_speak
except Exception:
    pass

# Thresholds & Cooldowns
LOW_BATTERY_PCT = 20
HIGH_BATTERY_PCT = 95
HIGH_RAM_PCT = 85
CHECK_INTERVAL_SEC = 30
ALERT_COOLDOWN_SEC = 600  # 10 minutes cooldown per alert type

_watcher_started = False
_last_alerts = {"low_bat": 0.0, "high_bat": 0.0, "high_ram": 0.0}


def _notify(msg: str):
    warning(f"[SENTINEL] {msg}")
    print(f"\n[SENTINEL ALERT]: {msg}\n")
    if _speak_fn:
        try:
            _speak_fn(msg)
        except Exception:
            pass


def _sentinel_loop():
    info("Proactive Battery/RAM Sentinel active (LowBat<=20% | HighBat>=95% | HighRAM>=85%).")
    while True:
        try:
            now = time.time()

            # 1. Battery Check
            bat = psutil.sensors_battery()
            if bat is not None:
                pct = int(bat.percent)
                plugged = bat.power_plugged

                if (not plugged) and pct <= LOW_BATTERY_PCT:
                    if now - _last_alerts["low_bat"] > ALERT_COOLDOWN_SEC:
                        _last_alerts["low_bat"] = now
                        _notify(f"Boss, battery {pct} percent bachi hai. Please charger plug in kar dijiye.")

                elif plugged and pct >= HIGH_BATTERY_PCT:
                    if now - _last_alerts["high_bat"] > ALERT_COOLDOWN_SEC:
                        _last_alerts["high_bat"] = now
                        _notify(f"Boss, battery {pct} percent charge ho chuki hai. Battery health ke liye charger nikal sakte hain.")

            # 2. RAM Check (especially helpful on 8GB RAM laptops)
            ram = psutil.virtual_memory()
            if ram.percent >= HIGH_RAM_PCT:
                if now - _last_alerts["high_ram"] > ALERT_COOLDOWN_SEC:
                    _last_alerts["high_ram"] = now
                    used_gb = round(ram.used / (1024 ** 3), 1)
                    total_gb = round(ram.total / (1024 ** 3), 1)
                    _notify(f"Alert! RAM usage {int(ram.percent)} percent ({used_gb}/{total_gb} GB) pahunch gaya hai. 'free ram' bolkar memory clean karein.")

        except Exception as e:
            warning(f"Sentinel check error: {e}")

        time.sleep(CHECK_INTERVAL_SEC)


def start_sentinel():
    global _watcher_started
    if _watcher_started or not PSUTIL_AVAILABLE:
        return
    _watcher_started = True
    t = threading.Thread(target=_sentinel_loop, daemon=True, name="JarvisSentinel")
    t.start()


def system_health_cmd(arg: str = ""):
    if not PSUTIL_AVAILABLE:
        return "psutil installed nahi hai, sir."
    ram = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=0.5)
    bat = psutil.sensors_battery()
    bat_str = f"{int(bat.percent)}% ({'Charging' if bat.power_plugged else 'On Battery'})" if bat else "N/A"
    return (
        f"System Health — CPU: {cpu}% | RAM: {ram.percent}% "
        f"({round(ram.used/(1024**3),1)}/{round(ram.total/(1024**3),1)} GB) | Battery: {bat_str}"
    )


def free_ram_cmd(arg: str = ""):
    """Runs Python garbage collection and reports freed RAM status."""
    before = psutil.virtual_memory().percent if PSUTIL_AVAILABLE else 0
    gc.collect()
    after = psutil.virtual_memory().percent if PSUTIL_AVAILABLE else 0
    return f"Memory cleanup done, sir. RAM usage: {before}% -> {after}%."


def register(router):
    start_sentinel()
    router.register("system health", system_health_cmd)
    router.register("sentinel status", system_health_cmd)
    router.register("free ram", free_ram_cmd)
    router.register("clean ram", free_ram_cmd)
