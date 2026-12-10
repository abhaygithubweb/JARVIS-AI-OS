"""
JARVIS v10 - System Control Plugin
"""
import os
import subprocess
import webbrowser

APP_MAP = {
    "chrome": "chrome",
    "google chrome": "chrome",
    "vs code": "code",
    "vscode": "code",
    "code": "code",
    "notepad": "notepad",
    "calculator": "calc",
    "cmd": "cmd",
    "terminal": "wt",
    "powershell": "powershell",
    "explorer": "explorer",
    "file explorer": "explorer",
    "task manager": "taskmgr",
    "settings": "ms-settings:",
    "excel": "excel",
    "word": "winword",
    "virtualbox": r"C:\Program Files\Oracle\VirtualBox\VirtualBox.exe",
}

PROCESS_MAP = {
    "chrome": "chrome.exe",
    "vs code": "Code.exe",
    "vscode": "Code.exe",
    "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe",
    "excel": "EXCEL.EXE",
    "spotify": "Spotify.exe",
}


def open_app(target: str = ""):
    target = target.lower().strip()
    if not target:
        return "Please specify which app or website to open."

    if target in APP_MAP:
        cmd = APP_MAP[target]
        try:
            os.startfile(cmd)
        except Exception:
            subprocess.Popen(cmd, shell=True)
        return f"Opening {target}."

    if "." in target and " " not in target:
        url = target if target.startswith("http") else f"https://{target}"
        webbrowser.open(url)
        return f"Opening {target}."

    try:
        os.startfile(target)
        return f"Opening {target}."
    except Exception:
        return f"Sorry sir, I could not find {target}."


def close_app(target: str = ""):
    target = target.lower().strip()
    proc = PROCESS_MAP.get(target, f"{target}.exe")
    res = subprocess.run(
        ["taskkill", "/F", "/IM", proc],
        capture_output=True,
        text=True
    )
    if res.returncode == 0:
        return f"Closed {target}."
    return f"{target} is not running or could not be closed."


def lock_pc():
    os.system("rundll32.exe user32.dll,LockWorkStation")
    return "Locking the system."


def shutdown_pc():
    os.system("shutdown /s /t 10")
    return "System will shut down in 10 seconds. Say cancel shutdown to abort."


def restart_pc():
    os.system("shutdown /r /t 10")
    return "System will restart in 10 seconds."


def cancel_shutdown():
    os.system("shutdown /a")
    return "Scheduled shutdown cancelled."


def register(router):
    router.register("open", open_app, prefix=True)
    router.register("launch", open_app, prefix=True)
    router.register("close", close_app, prefix=True)
    router.register("lock pc", lock_pc)
    router.register("lock screen", lock_pc)
    router.register("shutdown pc", shutdown_pc)
    router.register("restart pc", restart_pc)
    router.register("cancel shutdown", cancel_shutdown)
