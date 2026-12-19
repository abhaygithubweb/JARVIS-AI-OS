"""
=========================================
JARVIS v17 - GUI Ghost Operator (Keyboard, Hotkeys, Scroll & Vision Click)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations
import json
import re
import time

try:
    import pyautogui
    import pyperclip
    from PIL import ImageGrab
    pyautogui.FAILSAFE = True  # Move mouse to top-left corner (0,0) to abort anytime
    pyautogui.PAUSE = 0.15
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False

from google import genai
from config import GEMINI_API_KEY, MODEL_NAME


def gui_type(text: str = ""):
    """Types any text reliably into the active window using clipboard paste + optional Enter."""
    if not GUI_AVAILABLE:
        return "pyautogui not installed, sir."
    raw = text.strip()
    if not raw:
        return "No text provided to type, sir."

    press_enter = False
    if raw.lower().endswith(" and enter") or raw.lower().endswith(" + enter"):
        raw = re.sub(r"\s+(and|\+)\s+enter$", "", raw, flags=re.IGNORECASE).strip()
        press_enter = True

    try:
        pyperclip.copy(raw)
        pyautogui.hotkey("ctrl", "v")
        if press_enter:
            time.sleep(0.1)
            pyautogui.press("enter")
        return f"Typed '{raw[:60]}' into active window, sir."
    except Exception as e:
        return f"GUI type error: {e}"


def gui_hotkey(keys_str: str = ""):
    """Presses keyboard shortcuts like 'ctrl+s', 'alt+tab', 'ctrl+f', 'enter', 'win+d'."""
    if not GUI_AVAILABLE:
        return "pyautogui not installed, sir."
    clean = keys_str.strip().lower().replace(" ", "")
    if not clean:
        return "Specify keys, sir. Example: press key ctrl+s"

    key_map = {
        "control": "ctrl",
        "windows": "win",
        "escape": "esc",
        "return": "enter",
        "spacebar": "space",
    }
    keys = [key_map.get(k, k) for k in clean.split("+") if k]

    try:
        if len(keys) == 1:
            pyautogui.press(keys[0])
        else:
            pyautogui.hotkey(*keys)
        return f"Executed shortcut {'+'.join(keys)}, sir."
    except Exception as e:
        return f"Hotkey error: {e}"


def gui_scroll(direction_str: str = "down"):
    """Scrolls up or down inside the active window."""
    if not GUI_AVAILABLE:
        return "pyautogui not installed, sir."
    d = direction_str.strip().lower()
    amount = 500 if "up" in d else -500
    try:
        pyautogui.scroll(amount)
        return f"Scrolled {'up' if amount > 0 else 'down'}, sir."
    except Exception as e:
        return f"Scroll error: {e}"


def gui_wait(sec_str: str = "2"):
    """Waits N seconds between multi-step UI actions (max 15s)."""
    try:
        sec = min(15.0, max(0.5, float(sec_str.strip())))
    except ValueError:
        sec = 2.0
    time.sleep(sec)
    return f"Waited {sec}s, sir."


def gui_vision_click(target_desc: str = ""):
    """Captures the live screen, asks Gemini Vision for target coordinates, and clicks it."""
    if not GUI_AVAILABLE:
        return "pyautogui/Pillow not installed, sir."
    target = target_desc.strip()
    if not target:
        return "Specify what UI element to click, sir."
    if not GEMINI_API_KEY or "APNI_KEY" in GEMINI_API_KEY:
        return "Gemini API key missing for vision click, sir."

    try:
        screen = ImageGrab.grab()
        width, height = screen.size

        prompt = (
            f"You are a precision UI coordinate locator on a {width}x{height} screen. "
            f"Locate the center (x, y) pixel coordinates of the UI element matching: '{target}'. "
            f"Respond ONLY with valid JSON: {{\"found\": true, \"x\": 123, \"y\": 456}} "
            f"or {{\"found\": false}} if not visible."
        )

        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, screen]
        )
        raw = (resp.text or "").strip()
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return f"Could not locate '{target}' on screen, sir."

        data = json.loads(match.group(0))
        if not data.get("found"):
            return f"'{target}' is not visible on the current screen, sir."

        x = max(5, min(width - 5, int(data["x"])))
        y = max(5, min(height - 5, int(data["y"])))

        pyautogui.moveTo(x, y, duration=0.25)
        pyautogui.click()
        return f"Clicked '{target}' at ({x}, {y}), sir."
    except Exception as e:
        return f"Vision click error: {e}"


def register(router):
    router.register("type", gui_type, prefix=True)
    router.register("press key", gui_hotkey, prefix=True)
    router.register("hotkey", gui_hotkey, prefix=True)
    router.register("scroll", gui_scroll, prefix=True)
    router.register("wait", gui_wait, prefix=True)
    router.register("click on", gui_vision_click, prefix=True)
    router.register("click", gui_vision_click, prefix=True)
