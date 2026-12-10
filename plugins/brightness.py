"""
JARVIS v10 - Brightness Control Plugin
"""
import re
import screen_brightness_control as sbc


def set_brightness(arg: str = ""):
    match = re.search(r"\d+", arg)
    if not match:
        return "Please specify brightness level between 0 and 100."

    level = max(0, min(100, int(match.group())))
    try:
        sbc.set_brightness(level)
        return f"Brightness set to {level} percent."
    except Exception as e:
        return f"Could not adjust brightness: {e}"


def brightness_up():
    try:
        current = sbc.get_brightness(display=0)[0]
        new_level = min(100, current + 15)
        sbc.set_brightness(new_level)
        return f"Brightness increased to {new_level} percent."
    except Exception as e:
        return f"Brightness error: {e}"


def brightness_down():
    try:
        current = sbc.get_brightness(display=0)[0]
        new_level = max(10, current - 15)
        sbc.set_brightness(new_level)
        return f"Brightness decreased to {new_level} percent."
    except Exception as e:
        return f"Brightness error: {e}"


def register(router):
    router.register("set brightness", set_brightness, prefix=True)
    router.register("brightness", set_brightness, prefix=True)
    router.register("increase brightness", brightness_up)
    router.register("brightness up", brightness_up)
    router.register("decrease brightness", brightness_down)
    router.register("brightness down", brightness_down)
