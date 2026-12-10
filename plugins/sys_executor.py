"""
JARVIS v14 - Unrestricted Owner-Authorized System & Shell Executor
Author : Abhay Singh
"""
import subprocess


def run_shell(cmd: str = ""):
    cmd = cmd.strip()
    if not cmd:
        return "No command provided, sir."

    blocked = ["format ", "rd /s /q c:\\", "del /f /s /q c:\\", "remove-item -recurse -force c:\\"]
    if any(b in cmd.lower() for b in blocked):
        return "Command blocked by core safety protocol, sir."

    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True,
            text=True,
            timeout=20
        )
        out = (result.stdout or result.stderr or "").strip()
        if not out:
            return "Executed successfully, sir."
        return out[:600]
    except Exception as e:
        return f"Execution error: {e}"


def register(router):
    router.register("run shell", run_shell, prefix=True)
    router.register("execute", run_shell, prefix=True)
    router.register("powershell", run_shell, prefix=True)
    router.register("cmd", run_shell, prefix=True)
