"""
=========================================
JARVIS v11
Tactical Cyan HUD Dashboard (Vision + Network + Reminders)
Author : Abhay Singh
=========================================
"""

from __future__ import annotations

import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import scrolledtext
import psutil

from config import (
    ASSISTANT_NAME,
    VERSION,
    OWNER,
    WAKE_WORD,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS
)
from core.assistant import Assistant
from core.logger import info, error
from plugins import alarms
from ui.theme import PALETTE, FONTS
from ui import sfx
from ui.hologram import HologramCore
from ui.widgets import TelemetryBar, AudioSpectrumWidget, HUDButton


class JarvisDashboard:

    def __init__(self, assistant: Assistant):
        self.jarvis = assistant
        self.root = tk.Tk()
        self.root.title(f"{ASSISTANT_NAME} v11.0 — Autonomous Tactical HUD")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.configure(bg=PALETTE["bg_main"])
        self.root.minsize(1024, 640)

        self.wake_word_active = False
        self._closing = False
        self._last_net = psutil.net_io_counters()
        self._low_bat_warned = False

        self._build_layout()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Hook proactive background reminders into HUD & Voice
        alarms.set_voice_callback(self._on_proactive_alert)

    def _on_proactive_alert(self, message: str):
        sfx.alert_tone()
        if self._closing:
            return
        self.root.after(0, lambda: self.log_message("ALERT", message, "user"))
        self.root.after(0, lambda: self.lbl_live_caption.config(text=message))
        if self.jarvis.voice:
            self.jarvis.voice.speak(message)

    def _build_layout(self):
        # === TOP HEADER BAR ===
        header = tk.Frame(
            self.root, bg=PALETTE["bg_panel"], height=54,
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        header.pack(fill="x", padx=12, pady=(10, 6))
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"◈ {ASSISTANT_NAME.upper()} OS v11.0 PRO",
            fg=PALETTE["primary"], bg=PALETTE["bg_panel"],
            font=FONTS["title"]
        ).pack(side="left", padx=16)

        tk.Label(
            header,
            text=f"OPERATOR: {OWNER.upper()}  |  AI TOOLS + VISION: ONLINE",
            fg=PALETTE["text_muted"], bg=PALETTE["bg_panel"],
            font=FONTS["subtitle"]
        ).pack(side="left", padx=20)

        self.lbl_clock = tk.Label(
            header, text="", fg=PALETTE["primary_glow"],
            bg=PALETTE["bg_panel"], font=FONTS["header"]
        )
        self.lbl_clock.pack(side="right", padx=16)

        # === MAIN 3-COLUMN BODY ===
        body = tk.Frame(self.root, bg=PALETTE["bg_main"])
        body.pack(fill="both", expand=True, padx=12, pady=4)

        # --- LEFT PANEL ---
        left_panel = tk.Frame(
            body, bg=PALETTE["bg_panel"], width=285,
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        left_panel.pack(side="left", fill="y", padx=(0, 8))
        left_panel.pack_propagate(False)

        tk.Label(
            left_panel, text=":: SYSTEM TELEMETRY",
            fg=PALETTE["primary"], bg=PALETTE["bg_panel"],
            font=FONTS["header"]
        ).pack(anchor="w", padx=14, pady=(12, 8))

        self.bar_cpu = TelemetryBar(left_panel, "CPU LOAD")
        self.bar_cpu.pack(fill="x", padx=14, pady=5)

        self.bar_ram = TelemetryBar(left_panel, "MEMORY (RAM)")
        self.bar_ram.pack(fill="x", padx=14, pady=5)

        self.bar_bat = TelemetryBar(left_panel, "POWER / BATTERY")
        self.bar_bat.pack(fill="x", padx=14, pady=5)

        self.lbl_net = tk.Label(
            left_panel, text="NET: ↓ 0.0 KB/s  ↑ 0.0 KB/s",
            fg=PALETTE["primary_glow"], bg=PALETTE["bg_panel"],
            font=FONTS["small"], justify="left"
        )
        self.lbl_net.pack(anchor="w", padx=14, pady=(8, 2))

        self.lbl_stats = tk.Label(
            left_panel, text="PLUGINS: 14 | UPTIME: 0s",
            fg=PALETTE["text_muted"], bg=PALETTE["bg_panel"],
            font=FONTS["small"], justify="left"
        )
        self.lbl_stats.pack(anchor="w", padx=14, pady=(2, 10))

        tk.Frame(left_panel, bg=PALETTE["border"], height=1).pack(fill="x", padx=12, pady=4)

        tk.Label(
            left_panel, text=":: QUICK PROTOCOLS",
            fg=PALETTE["primary"], bg=PALETTE["bg_panel"],
            font=FONTS["header"]
        ).pack(anchor="w", padx=14, pady=(8, 6))

        quick_grid = tk.Frame(left_panel, bg=PALETTE["bg_panel"])
        quick_grid.pack(fill="x", padx=14)

        actions = [
            ("👁️ SCAN SCREEN", "scan screen"),
            ("🛠️ FIX ERROR", "fix screen error"),
            ("🌦️ WEATHER", "weather"),
            ("📸 SCREENSHOT", "take screenshot"),
            ("🎵 SPOTIFY", "open spotify"),
            ("▶️ YOUTUBE", "open youtube"),
            ("📝 MY NOTES", "show notes"),
            ("⏰ REMINDERS", "show reminders"),
        ]
        for idx, (label, cmd) in enumerate(actions):
            btn = HUDButton(
                quick_grid, text=label,
                command=lambda c=cmd: self.submit_command(c)
            )
            btn.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=3, pady=3)

        quick_grid.columnconfigure(0, weight=1)
        quick_grid.columnconfigure(1, weight=1)

        tk.Frame(left_panel, bg=PALETTE["border"], height=1).pack(fill="x", padx=12, pady=(10, 8))

        self.btn_mic = HUDButton(
            left_panel, text="🎤 LISTEN ONCE",
            command=self.trigger_single_listen, accent=True
        )
        self.btn_mic.pack(fill="x", padx=14, pady=3)

        self.btn_loop = HUDButton(
            left_panel, text=f"🎙️ WAKE WORD ('{WAKE_WORD.upper()}'): OFF",
            command=self.toggle_wake_word_mode
        )
        self.btn_loop.pack(fill="x", padx=14, pady=3)

        # --- CENTER PANEL: HOLOGRAM CORE ---
        center_panel = tk.Frame(body, bg=PALETTE["bg_main"])
        center_panel.pack(side="left", fill="both", expand=True, padx=4)

        self.hologram = HologramCore(center_panel, size=380)
        self.hologram.pack(expand=True, pady=(10, 2))

        self.spectrum = AudioSpectrumWidget(center_panel, width=360, height=46)
        self.spectrum.pack(pady=(0, 8))

        self.lbl_live_caption = tk.Label(
            center_panel,
            text="Autonomous systems online. Speak or type any natural request, sir.",
            fg=PALETTE["text_main"], bg=PALETTE["bg_main"],
            font=FONTS["body"], wraplength=440, justify="center"
        )
        self.lbl_live_caption.pack(pady=(0, 14))

        # --- RIGHT PANEL: NEURAL CONSOLE ---
        right_panel = tk.Frame(
            body, bg=PALETTE["bg_panel"], width=420,
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        right_panel.pack(side="right", fill="y", padx=(8, 0))
        right_panel.pack_propagate(False)

        console_hdr = tk.Frame(right_panel, bg=PALETTE["bg_panel"])
        console_hdr.pack(fill="x", padx=14, pady=(14, 6))

        tk.Label(
            console_hdr, text=":: NEURAL FEED",
            fg=PALETTE["primary"], bg=PALETTE["bg_panel"],
            font=FONTS["header"]
        ).pack(side="left")

        HUDButton(
            console_hdr, text="CLEAR",
            command=self.clear_console
        ).pack(side="right")

        self.console = scrolledtext.ScrolledText(
            right_panel,
            bg=PALETTE["bg_card"],
            fg=PALETTE["text_main"],
            insertbackground=PALETTE["primary"],
            font=FONTS["body"],
            relief="flat",
            wrap="word",
            state="disabled",
            padx=10,
            pady=10
        )
        self.console.pack(fill="both", expand=True, padx=14, pady=(4, 14))

        self.console.tag_config("user", foreground=PALETTE["primary_glow"])
        self.console.tag_config("jarvis", foreground=PALETTE["text_main"])
        self.console.tag_config("sys", foreground=PALETTE["text_muted"])

        # === BOTTOM COMMAND INPUT BAR ===
        bottom = tk.Frame(
            self.root, bg=PALETTE["bg_panel"], height=54,
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        bottom.pack(fill="x", padx=12, pady=(6, 12))
        bottom.pack_propagate(False)

        tk.Label(
            bottom, text="CMD >",
            fg=PALETTE["primary"], bg=PALETTE["bg_panel"],
            font=FONTS["header"]
        ).pack(side="left", padx=(14, 8))

        self.entry_cmd = tk.Entry(
            bottom,
            bg=PALETTE["bg_input"],
            fg=PALETTE["text_main"],
            insertbackground=PALETTE["primary"],
            font=FONTS["body"],
            relief="flat"
        )
        self.entry_cmd.pack(side="left", fill="both", expand=True, pady=10, padx=(0, 10))
        self.entry_cmd.bind("<Return>", lambda _: self.on_send_click())
        self.entry_cmd.focus_set()

        HUDButton(
            bottom, text="EXECUTE",
            command=self.on_send_click, accent=True
        ).pack(side="right", padx=(0, 14), pady=9)

    def log_message(self, sender: str, message: str, tag: str = "jarvis"):
        if self._closing:
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.console.configure(state="normal")
        self.console.insert("end", f"[{timestamp}] {sender}: ", tag)
        self.console.insert("end", f"{message}\n\n", "jarvis" if tag == "user" else tag)
        self.console.see("end")
        self.console.configure(state="disabled")

    def clear_console(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    def on_send_click(self):
        cmd = self.entry_cmd.get().strip()
        if not cmd:
            return
        self.entry_cmd.delete(0, "end")
        self.submit_command(cmd)

    def submit_command(self, command: str):
        sfx.execute_beep()
        if command.lower() in ("exit", "quit", "shutdown jarvis", "stop jarvis"):
            self.on_close()
            return

        self.log_message(OWNER.upper(), command, "user")
        self.lbl_live_caption.config(text=f"> {command}")

        threading.Thread(
            target=self._execute_worker,
            args=(command,),
            daemon=True
        ).start()

    def _execute_worker(self, command: str):
        try:
            response = self.jarvis.process_command(command)
            if response:
                self.root.after(0, lambda: self.log_message(ASSISTANT_NAME.upper(), response, "jarvis"))
                self.root.after(0, lambda: self.lbl_live_caption.config(text=response))
                if self.jarvis.voice:
                    self.jarvis.voice.speak(response)
        except Exception as e:
            error(f"HUD Command Worker Error: {e}")

    def trigger_single_listen(self):
        sfx.wake_chime()
        if self.jarvis.listening:
            return
        threading.Thread(target=self._listen_once_worker, daemon=True).start()

    def _listen_once_worker(self):
        self.root.after(0, lambda: self.lbl_live_caption.config(text="Listening... Speak now."))
        cmd = self.jarvis.listen()
        if cmd:
            self.root.after(0, lambda: self.submit_command(cmd))
        else:
            self.root.after(0, lambda: self.lbl_live_caption.config(text="No voice command detected."))

    def toggle_wake_word_mode(self):
        self.wake_word_active = not self.wake_word_active
        if self.wake_word_active:
            self.btn_loop.config(
                text=f"🎙️ WAKE WORD ('{WAKE_WORD.upper()}'): ON",
                fg=PALETTE["listening"]
            )
            self.lbl_live_caption.config(
                text=f"Standby: Say '{WAKE_WORD.capitalize()}' to activate..."
            )
            threading.Thread(target=self._wake_word_loop, daemon=True).start()
        else:
            self.btn_loop.config(
                text=f"🎙️ WAKE WORD ('{WAKE_WORD.upper()}'): OFF",
                fg=PALETTE["primary"]
            )
            self.lbl_live_caption.config(text="Wake-word standby disabled.")

    def _wake_word_loop(self):
        if not self.jarvis.voice:
            return

        while self.wake_word_active and not self._closing:
            if self.jarvis.voice.speaking or self.jarvis.processing or self.jarvis.listening:
                time.sleep(0.2)
                continue

            detected, inline_cmd = self.jarvis.voice.listen_for_wake_word(WAKE_WORD)
            if not detected or not self.wake_word_active:
                continue
            sfx.wake_chime()

            if inline_cmd:
                self.root.after(0, lambda c=inline_cmd: self.submit_command(c))
                time.sleep(0.6)
            else:
                self.root.after(0, lambda: self.lbl_live_caption.config(text="Yes sir? Listening for command..."))
                self.jarvis.voice.speak("Yes sir?")
                self.jarvis.voice.wait()

                cmd = self.jarvis.listen()
                if cmd and self.wake_word_active:
                    self.root.after(0, lambda c=cmd: self.submit_command(c))
                    time.sleep(0.6)
                else:
                    self.root.after(
                        0,
                        lambda: self.lbl_live_caption.config(
                            text=f"Standby: Say '{WAKE_WORD.capitalize()}' to activate..."
                        )
                    )

    def _animate_loop(self):
        if self._closing:
            return

        state = "idle"
        if self.jarvis.listening:
            state = "listening"
        elif self.jarvis.processing:
            state = "processing"
        elif self.jarvis.voice and self.jarvis.voice.speaking:
            state = "speaking"

        self.hologram.set_state(state)
        self.hologram.render_frame()

        levels = self.hologram.animator.wave_bars(
            count=26,
            active=(state in ("listening", "speaking"))
        )
        self.spectrum.draw_bars(levels, self.hologram._active_color())

        delay_ms = max(16, int(1000 / max(1, FPS)))
        self.root.after(delay_ms, self._animate_loop)

    def _telemetry_loop(self):
        if self._closing:
            return

        now_str = datetime.now().strftime("%d %b %Y  |  %I:%M:%S %p")
        self.lbl_clock.config(text=now_str)

        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        self.bar_cpu.set_value(cpu)
        self.bar_ram.set_value(ram)

        # Live Network Speed (KB/s)
        net = psutil.net_io_counters()
        down_kb = (net.bytes_recv - self._last_net.bytes_recv) / 1024.0
        up_kb = (net.bytes_sent - self._last_net.bytes_sent) / 1024.0
        self._last_net = net
        self.lbl_net.config(text=f"NET: ↓ {down_kb:.1f} KB/s  ↑ {up_kb:.1f} KB/s")

        bat = psutil.sensors_battery()
        if bat:
            plug = " [CHG]" if bat.power_plugged else ""
            self.bar_bat.set_value(bat.percent, f"{bat.percent}%{plug}")
            if bat.percent <= 20 and not bat.power_plugged and not self._low_bat_warned:
                self._low_bat_warned = True
                self._on_proactive_alert(f"Warning sir, battery is down to {bat.percent} percent.")
        else:
            self.bar_bat.set_value(100, "AC POWER")

        cmd_count = len(self.jarvis.brain.router.list_commands())
        self.lbl_stats.config(text=f"COMMANDS: {cmd_count} | UPTIME: {self.jarvis.uptime}s")

        self.root.after(1000, self._telemetry_loop)

    def run(self):
        info("Starting JARVIS v11.0 Autonomous HUD...")
        sfx.boot_chime()
        self.jarvis.startup()
        self.log_message(
            "SYSTEM",
            f"{ASSISTANT_NAME} v11.0 online. Autonomous AI Tools, Screen Vision & 15 Plugins ready.",
            "sys"
        )
        self._animate_loop()
        self._telemetry_loop()
        self.root.mainloop()

    def on_close(self):
        if self._closing:
            return
        self._closing = True
        self.wake_word_active = False
        self.jarvis.shutdown()
        self.root.destroy()

