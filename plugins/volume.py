"""
JARVIS v10 - Volume Control Plugin
"""
import re
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyautogui


def _get_volume_interface():
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


def set_volume(arg: str = ""):
    match = re.search(r"\d+", arg)
    if not match:
        return "Please specify a volume level between 0 and 100."

    level = max(0, min(100, int(match.group())))
    try:
        vol = _get_volume_interface()
        vol.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"Volume set to {level} percent."
    except Exception as e:
        return f"Could not set volume: {e}"


def volume_up():
    for _ in range(5):
        pyautogui.press("volumeup")
    return "Volume increased."


def volume_down():
    for _ in range(5):
        pyautogui.press("volumedown")
    return "Volume decreased."


def mute_volume():
    pyautogui.press("volumemute")
    return "Audio mute toggled."


def register(router):
    router.register("set volume", set_volume, prefix=True)
    router.register("volume", set_volume, prefix=True)
    router.register("volume up", volume_up)
    router.register("increase volume", volume_up)
    router.register("volume down", volume_down)
    router.register("decrease volume", volume_down)
    router.register("mute", mute_volume)
    router.register("unmute", mute_volume)
