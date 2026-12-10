"""
JARVIS v10 - Screenshot Plugin
"""
from datetime import datetime
from pathlib import Path
import pyautogui


def take_screenshot():
    save_dir = Path("data/screenshots")
    save_dir.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime("screenshot_%Y%m%d_%H%M%S.png")
    filepath = save_dir / filename

    img = pyautogui.screenshot()
    img.save(filepath)
    return f"Screenshot saved as {filename}."


def register(router):
    router.register("take screenshot", take_screenshot)
    router.register("screenshot", take_screenshot)
    router.register("capture screen", take_screenshot)
