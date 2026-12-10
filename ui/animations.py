"""
=========================================
JARVIS v10
HUD Math & Animation Helpers
Author : Abhay Singh
=========================================
"""

import math


class HUDAnimator:
    """
    Manages angular rotation and harmonic pulse values at 60 FPS.
    """

    def __init__(self):
        self.tick = 0
        self.outer_angle = 0.0
        self.mid_angle = 0.0
        self.inner_angle = 0.0

    def step(self, state: str = "idle"):
        self.tick += 1

        speed_mult = {
            "idle": 1.0,
            "listening": 2.2,
            "processing": 3.8,
            "speaking": 2.8,
        }.get(state, 1.0)

        self.outer_angle = (self.outer_angle + 0.6 * speed_mult) % 360
        self.mid_angle = (self.mid_angle - 1.1 * speed_mult) % 360
        self.inner_angle = (self.inner_angle + 1.8 * speed_mult) % 360

    def pulse(self, amplitude: float = 6.0, freq: float = 0.08) -> float:
        return math.sin(self.tick * freq) * amplitude

    def wave_bars(self, count: int = 24, active: bool = False) -> list[float]:
        bars = []
        for i in range(count):
            if not active:
                val = 0.15 + 0.08 * math.sin(self.tick * 0.06 + i * 0.4)
            else:
                val = (
                    0.45
                    + 0.35 * math.sin(self.tick * 0.28 + i * 0.65)
                    + 0.20 * math.cos(self.tick * 0.41 - i * 0.35)
                )
            bars.append(max(0.08, min(1.0, val)))
        return bars
