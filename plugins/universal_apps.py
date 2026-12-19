"""
=========================================
JARVIS v16 - Universal Windows 11 App Launcher
Scans Start Menu UWP Apps, Registry App Paths, System PATH & Shortcuts
Author : Abhay Singh
=========================================
"""

from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import subprocess

# Common Hinglish/English aliases -> Exact Windows app names
APP_ALIASES = {
    "vs code": "Visual Studio Code",
    "vscode": "Visual Studio Code",
    "code": "Visual Studio Code",
    "excel": "Excel",
    "ms excel": "Excel",
    "word": "Word",
    "ms word": "Word",
    "powerpoint": "PowerPoint",
    "ppt": "PowerPoint",
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "brave": "Brave",
    "edge": "Microsoft Edge",
    "whatsapp": "WhatsApp",
    "telegram": "Telegram",
    "spotify": "Spotify",
    "virtualbox": "Oracle VirtualBox",
    "vm": "Oracle VirtualBox",
    "obs": "OBS Studio",
    "vlc": "VLC media player",
    "settings": "Settings",
    "control panel": "Control Panel",
    "task manager": "Task Manager",
    "file explorer": "File Explorer",
    "explorer": "File Explorer",
    "this pc": "File Explorer",
    "terminal": "Windows Terminal",
    "powershell": "Windows PowerShell",
    "cmd": "Command Prompt",
    "calculator": "Calculator",
    "calc": "Calculator",
    "notepad": "Notepad",
    "paint": "Paint",
    "camera": "Camera",
    "store": "Microsoft Store",
}

URI_SCHEMES = {
    "settings": "ms-settings:",
    "windows settings": "ms-settings:",
    "wifi settings": "ms-settings:network-wifi",
    "bluetooth settings": "ms-settings:bluetooth",
    "display settings": "ms-settings:display",
    "camera": "microsoft.windows.camera:",
    "store": "ms-windows-store:",
    "calculator": "calculator:",
    "mail": "outlookmail:",
}


def _launch_via_start_apps(query: str) -> str | None:
    """Queries Windows 11 Get-StartApps (covers ALL Store/UWP & Win32 Start Menu apps)."""
    ps_script = (
        f"$apps = Get-StartApps | Where-Object {{ $_.Name -like '*{query}*' }} | "
        f"Sort-Object {{ $_.Name.Length }}; "
        f"if ($apps) {{ $first = $apps[0]; "
        f"Start-Process ('shell:AppsFolder\\' + $first.AppID); "
        f"Write-Output $first.Name }}"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=10,
        )
        launched = (res.stdout or "").strip()
        if launched:
            return launched
    except Exception:
        pass
    return None


def _launch_via_shortcuts(query: str) -> str | None:
    """Scans Start Menu & Desktop .lnk shortcuts for partial name matches."""
    search_dirs = [
        Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / r"Microsoft\Windows\Start Menu\Programs",
        Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
        Path.home() / "Desktop",
    ]
    q = query.lower()
    best_match: Path | None = None

    for folder in search_dirs:
        if not folder.exists():
            continue
        for lnk in folder.rglob("*.lnk"):
            name = lnk.stem.lower()
            if "uninstall" in name or "help" in name:
                continue
            if q == name:
                best_match = lnk
                break
            if q in name and (best_match is None or len(lnk.stem) < len(best_match.stem)):
                best_match = lnk
        if best_match and best_match.stem.lower() == q:
            break

    if best_match:
        try:
            os.startfile(str(best_match))
            return best_match.stem
        except Exception:
            pass
    return None


def smart_open_app(raw_name: str = ""):
    clean = (
        raw_name.lower()
        .replace("app", "")
        .replace("application", "")
        .replace("software", "")
        .replace("kholo", "")
        .replace("khol do", "")
        .replace("chalu karo", "")
        .strip(" .,!?\"'")
    )
    if not clean:
        return "Kaunsa app open karna hai, sir?"

    target = APP_ALIASES.get(clean, clean)

    # 1. Check built-in Windows URI schemes (Settings, Camera, Store, etc.)
    if clean in URI_SCHEMES:
        try:
            os.startfile(URI_SCHEMES[clean])
            return f"Opening {target}, sir."
        except Exception:
            pass

    # 2. Check Windows 11 Start Menu & Microsoft Store UWP Registry (Get-StartApps)
    launched_uwp = _launch_via_start_apps(target)
    if launched_uwp:
        return f"Opening {launched_uwp}, sir."

    if target.lower() != clean:
        launched_raw = _launch_via_start_apps(clean)
        if launched_raw:
            return f"Opening {launched_raw}, sir."

    # 3. Check Start Menu & Desktop .lnk shortcuts
    launched_lnk = _launch_via_shortcuts(target)
    if launched_lnk:
        return f"Opening {launched_lnk}, sir."

    # 4. Check System PATH or direct executable name
    exe_path = shutil.which(clean) or shutil.which(f"{clean}.exe")
    if exe_path:
        try:
            subprocess.Popen([exe_path], shell=False)
            return f"Launching {clean}, sir."
        except Exception:
            pass

    # 5. Final fallback via Windows 'start' shell command
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", f"Start-Process '{clean}'"],
            capture_output=True,
            text=True,
            timeout=6,
        )
        if res.returncode == 0:
            return f"Launched {clean}, sir."
    except Exception:
        pass

    return f"'{raw_name}' aapke laptop mein installed nahi mila, sir."


def close_any_app(raw_name: str = ""):
    clean = raw_name.lower().replace("app", "").replace("band karo", "").strip(" .,!?")
    if not clean:
        return "Kaunsa app close karna hai, sir?"

    proc_map = {
        "chrome": "chrome.exe",
        "google chrome": "chrome.exe",
        "vs code": "Code.exe",
        "vscode": "Code.exe",
        "excel": "EXCEL.EXE",
        "word": "WINWORD.EXE",
        "powerpoint": "POWERPNT.EXE",
        "whatsapp": "WhatsApp.exe",
        "telegram": "Telegram.exe",
        "spotify": "Spotify.exe",
        "notepad": "notepad.exe",
        "calculator": "CalculatorApp.exe",
        "virtualbox": "VirtualBox.exe",
    }
    exe = proc_map.get(clean, f"{clean}.exe")
    try:
        res = subprocess.run(
            ["taskkill", "/F", "/IM", exe],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            return f"Closed {clean}, sir."
        return f"{clean} abhi background mein chal nahi raha hai, sir."
    except Exception as e:
        return f"Close error: {e}"


def register(router):
    router.register("smart open", smart_open_app, prefix=True)
    router.register("launch", smart_open_app, prefix=True)
    router.register("open", smart_open_app, prefix=True)
    router.register("kholo", smart_open_app, prefix=True)
    router.register("close", close_any_app, prefix=True)
    router.register("band karo", close_any_app, prefix=True)
