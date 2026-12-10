"""
=========================================
JARVIS v10
Main Entry Point (HUD / Voice / Text)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import sys
from config import ASSISTANT_NAME, VERSION, OWNER, ENABLE_VOICE, ENABLE_HUD
from core.assistant import Assistant
from core.logger import startup, shutdown, info, error


def run_text_mode(jarvis: Assistant):
    jarvis.brain.startup()
    jarvis.running = True
    print(f"\n[{ASSISTANT_NAME} v{VERSION}] Text Mode Active. Type 'exit' to quit.\n")

    while jarvis.running:
        try:
            command = input(f"{OWNER} : ").strip()
            if not command:
                continue

            if command.lower() in ("exit", "quit", "shutdown jarvis", "stop jarvis"):
                print(f"{ASSISTANT_NAME} : Shutting down. Goodbye {OWNER}.")
                jarvis.brain.shutdown()
                jarvis.running = False
                break

            response = jarvis.process_command(command)
            print(f"{ASSISTANT_NAME} : {response}\n")

        except KeyboardInterrupt:
            print(f"\n{ASSISTANT_NAME} : Interrupted. Shutting down.")
            jarvis.brain.shutdown()
            break


def run_hud_mode(jarvis: Assistant):
    from ui.dashboard import JarvisDashboard
    dashboard = JarvisDashboard(jarvis)
    dashboard.run()


def main():
    startup()
    jarvis = Assistant()

    try:
        if "--text" in sys.argv:
            run_text_mode(jarvis)
        elif "--voice" in sys.argv:
            jarvis.run()
        elif ENABLE_HUD:
            run_hud_mode(jarvis)
        elif ENABLE_VOICE:
            jarvis.run()
        else:
            run_text_mode(jarvis)

    except Exception as e:
        error(f"Fatal Error in main.py : {e}")
        jarvis.shutdown()

    finally:
        shutdown()


if __name__ == "__main__":
    main()