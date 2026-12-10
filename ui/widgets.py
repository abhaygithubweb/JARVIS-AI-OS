"""
=========================================
JARVIS v10
HUD Telemetry & Quick Action Widgets
Author : Abhay Singh
=========================================
"""

import tkinter as tk
from typing import Callable
from ui.theme import PALETTE, FONTS


class TelemetryBar(tk.Frame):
    """
    Sci-Fi progress bar widget for CPU, RAM, and Battery telemetry.
    """

    def __init__(self, master, label: str, **kwargs):
        super().__init__(master, bg=PALETTE["bg_panel"], **kwargs)

        top = tk.Frame(self, bg=PALETTE["bg_panel"])
        top.pack(fill="x", pady=(0, 3))

        self.lbl_name = tk.Label(
            top, text=label, fg=PALETTE["text_muted"],
            bg=PALETTE["bg_panel"], font=FONTS["small"]
        )
        self.lbl_name.pack(side="left")

        self.lbl_val = tk.Label(
            top, text="0%", fg=PALETTE["primary"],
            bg=PALETTE["bg_panel"], font=FONTS["small"]
        )
        self.lbl_val.pack(side="right")

        self.canvas = tk.Canvas(
            self, height=8, bg=PALETTE["bg_card"],
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        self.canvas.pack(fill="x")

    def set_value(self, percent: float, text_override: str = ""):
        pct = max(0.0, min(100.0, float(percent)))
        self.lbl_val.config(text=text_override if text_override else f"{pct:.0f}%")

        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 220
        fill_w = int((pct / 100.0) * w)

        bar_color = PALETTE["primary"]
        if pct >= 85:
            bar_color = PALETTE["danger"]
        elif pct >= 65:
            bar_color = PALETTE["processing"]

        if fill_w > 0:
            self.canvas.create_rectangle(0, 0, fill_w, 8, fill=bar_color, outline="")


class AudioSpectrumWidget(tk.Canvas):
    """
    Live horizontal waveform bar visualizer below the hologram core.
    """

    def __init__(self, master, width: int = 340, height: int = 46, **kwargs):
        super().__init__(
            master, width=width, height=height,
            bg=PALETTE["bg_main"], highlightthickness=0, **kwargs
        )
        self.w = width
        self.h = height

    def draw_bars(self, levels: list[float], color: str):
        self.delete("all")
        count = len(levels)
        if count == 0:
            return
        gap = 4
        bar_w = max(3, (self.w - (count - 1) * gap) // count)
        mid_y = self.h // 2

        for idx, lvl in enumerate(levels):
            x1 = idx * (bar_w + gap)
            x2 = x1 + bar_w
            half_h = max(2, int((self.h * 0.45) * lvl))
            self.create_rectangle(
                x1, mid_y - half_h, x2, mid_y + half_h,
                fill=color, outline=""
            )


class HUDButton(tk.Button):
    """
    Styled Cyan neon HUD button.
    """

    def __init__(self, master, text: str, command: Callable, accent: bool = False, **kwargs):
        fg = PALETTE["bg_main"] if accent else PALETTE["primary"]
        bg = PALETTE["primary"] if accent else PALETTE["bg_card"]

        super().__init__(
            master,
            text=text,
            command=command,
            fg=fg,
            bg=bg,
            activeforeground=PALETTE["bg_main"],
            activebackground=PALETTE["primary_glow"],
            font=FONTS["small"],
            relief="flat",
            bd=0,
            padx=10,
            pady=6,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=PALETTE["border"],
            **kwargs
        )
