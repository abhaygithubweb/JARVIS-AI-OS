"""
=========================================
JARVIS v10
Animated Arc-Reactor / Hologram Core
Author : Abhay Singh
=========================================
"""

import math
import tkinter as tk
from ui.theme import PALETTE, FONTS
from ui.animations import HUDAnimator


class HologramCore(tk.Canvas):
    """
    60 FPS Sci-Fi Hologram Core that reacts to Jarvis states:
    idle | listening | processing | speaking
    """

    def __init__(self, master, size: int = 380, **kwargs):
        super().__init__(
            master,
            width=size,
            height=size,
            bg=PALETTE["bg_main"],
            highlightthickness=0,
            **kwargs
        )
        self.size = size
        self.cx = size // 2
        self.cy = size // 2
        self.state = "idle"
        self.animator = HUDAnimator()

    def set_state(self, state: str):
        self.state = state

    def _active_color(self) -> str:
        return {
            "idle": PALETTE["primary"],
            "listening": PALETTE["listening"],
            "processing": PALETTE["processing"],
            "speaking": PALETTE["speaking"],
        }.get(self.state, PALETTE["primary"])

    def render_frame(self):
        self.animator.step(self.state)
        self.delete("all")

        color = self._active_color()
        dim_color = PALETTE["primary_dim"]
        pulse = self.animator.pulse(
            amplitude=6.0 if self.state != "idle" else 3.0,
            freq=0.14 if self.state != "idle" else 0.06
        )

        # 1. Subtle Crosshair Grid Lines
        self.create_line(16, self.cy, self.size - 16, self.cy, fill="#0D263D", dash=(4, 4))
        self.create_line(self.cx, 16, self.cx, self.size - 16, fill="#0D263D", dash=(4, 4))

        # 2. Outer Segmented Arcs
        r_outer = 166 + pulse * 0.4
        for offset in (0, 90, 180, 270):
            start = self.animator.outer_angle + offset
            self.create_arc(
                self.cx - r_outer, self.cy - r_outer,
                self.cx + r_outer, self.cy + r_outer,
                start=start, extent=58,
                style=tk.ARC, outline=color, width=3
            )

        # 3. Secondary Dashed Ring
        r_mid = 140
        self.create_oval(
            self.cx - r_mid, self.cy - r_mid,
            self.cx + r_mid, self.cy + r_mid,
            outline=dim_color, width=1, dash=(6, 6)
        )

        # Counter-rotating inner arcs
        for offset in (0, 120, 240):
            start = self.animator.mid_angle + offset
            self.create_arc(
                self.cx - 125, self.cy - 125,
                self.cx + 125, self.cy + 125,
                start=start, extent=75,
                style=tk.ARC, outline=PALETTE["secondary"], width=2
            )

        # 4. Radial Tick Marks
        for deg in range(0, 360, 15):
            rad = math.radians(deg + self.animator.inner_angle * 0.5)
            r1 = 104
            r2 = 112 if deg % 45 == 0 else 107
            x1 = self.cx + r1 * math.cos(rad)
            y1 = self.cy + r1 * math.sin(rad)
            x2 = self.cx + r2 * math.cos(rad)
            y2 = self.cy + r2 * math.sin(rad)
            self.create_line(x1, y1, x2, y2, fill=color, width=1)

        # 5. Larger Glowing Core Circle (cleanly fits J.A.R.V.I.S text)
        r_core = 82 + pulse
        self.create_oval(
            self.cx - r_core - 6, self.cy - r_core - 6,
            self.cx + r_core + 6, self.cy + r_core + 6,
            outline=dim_color, width=2
        )
        self.create_oval(
            self.cx - r_core, self.cy - r_core,
            self.cx + r_core, self.cy + r_core,
            fill=PALETTE["bg_panel"], outline=color, width=3
        )

        # 6. Center Label & State Indicator
        self.create_text(
            self.cx, self.cy - 12,
            text="J.A.R.V.I.S",
            fill=PALETTE["text_main"],
            font=FONTS["hud_big"]
        )
        self.create_text(
            self.cx, self.cy + 16,
            text=f"[ {self.state.upper()} ]",
            fill=color,
            font=FONTS["hud_status"]
        )
