"""
=========================================
JARVIS v12
Stark Tactical HUD Sound Effects (SFX)
Author : Abhay Singh
=========================================
"""

import threading

try:
    import winsound
    SFX_AVAILABLE = True
except ImportError:
    SFX_AVAILABLE = False


def _play_sequence(tones: list[tuple[int, int]]):
    if not SFX_AVAILABLE:
        return
    for freq, dur in tones:
        try:
            winsound.Beep(freq, dur)
        except Exception:
            pass


def play_async(tones: list[tuple[int, int]]):
    threading.Thread(target=_play_sequence, args=(tones,), daemon=True).start()


def boot_chime():
    play_async([(520, 70), (780, 70), (1040, 110)])


def click_beep():
    play_async([(920, 35)])


def wake_chime():
    play_async([(740, 55), (1180, 85)])


def execute_beep():
    play_async([(660, 45), (880, 55)])


def alert_tone():
    play_async([(980, 90), (620, 90), (980, 110)])
