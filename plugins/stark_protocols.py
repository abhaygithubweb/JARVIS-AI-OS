"""
JARVIS v11 - Movie Edition Stark Tactical Protocols
"""
import os
import subprocess
import psutil
import pyautogui


def run_diagnostics():
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("D:/" if os.path.exists("D:/") else "C:/")
    bat = psutil.sensors_battery()

    bat_str = (
        f"power cells at {bat.percent}% ({'charging' if bat.power_plugged else 'discharging'})"
        if bat else "running on direct AC power"
    )

    health = "nominal" if (cpu < 80 and ram.percent < 85) else "experiencing elevated load"

    return (
        f"Full system diagnostics complete, sir. All core subsystems are {health}. "
        f"Processor load is at {cpu}%, memory utilization is {ram.percent}%, "
        f"storage capacity is {100 - disk.percent:.0f}% free, and {bat_str}."
    )


def house_party_protocol():
    """
    Launches the full developer workspace in one command (VS Code, Chrome, Spotify).
    """
    launched = []
    for name, target in [("VS Code", "code"), ("Chrome", "chrome"), ("Spotify", "spotify:")]:
        try:
            os.startfile(target)
            launched.append(name)
        except Exception:
            try:
                subprocess.Popen(target, shell=True)
                launched.append(name)
            except Exception:
                pass

    return (
        "Initiating the House Party Protocol, sir. "
        f"Deploying {', '.join(launched)} across your workspace."
    )


def protocol_sleep():
    pyautogui.press("volumemute")
    os.system("rundll32.exe user32.dll,LockWorkStation")
    return "Engaging standby mode. Audio muted and workstation secured, sir."


def jarvis_intro():
    return (
        "Allow me to introduce myself. I am JARVIS, a virtual artificial intelligence, "
        "and I am here to assist you with a variety of tasks as best I can, "
        "twenty-four hours a day, seven days a week. At your service, sir."
    )


def register(router):
    router.register("run diagnostics", run_diagnostics)
    router.register("system diagnostic", run_diagnostics)
    router.register("diagnostics", run_diagnostics)
    router.register("house party protocol", house_party_protocol)
    router.register("activate house party protocol", house_party_protocol)
    router.register("work mode", house_party_protocol)
    router.register("protocol sleep", protocol_sleep)
    router.register("standby mode", protocol_sleep)
    router.register("who are you", jarvis_intro)
    router.register("introduce yourself", jarvis_intro)
