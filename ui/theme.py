"""
=========================================
JARVIS v10
HUD Color Theme & Typography
Author : Abhay Singh
=========================================
"""

from config import THEME

THEMES = {
    "cyan": {
        "bg_main": "#040B14",
        "bg_panel": "#081526",
        "bg_card": "#0C1E35",
        "bg_input": "#0A192E",
        "primary": "#00F0FF",
        "primary_dim": "#007A8C",
        "primary_glow": "#66F7FF",
        "secondary": "#0088FF",
        "listening": "#00FF88",
        "processing": "#FFB800",
        "speaking": "#00D4FF",
        "danger": "#FF3B5C",
        "text_main": "#E6F7FF",
        "text_muted": "#6B93B2",
        "border": "#123A5C",
    },
    "amber": {
        "bg_main": "#120A02",
        "bg_panel": "#1F1205",
        "bg_card": "#2B1908",
        "bg_input": "#241506",
        "primary": "#FF9E00",
        "primary_dim": "#8C5600",
        "primary_glow": "#FFC466",
        "secondary": "#FF5500",
        "listening": "#00FF88",
        "processing": "#00E5FF",
        "speaking": "#FFB800",
        "danger": "#FF3B5C",
        "text_main": "#FFF5E6",
        "text_muted": "#B28E6B",
        "border": "#4D2E0C",
    }
}

PALETTE = THEMES.get(THEME.lower(), THEMES["cyan"])

FONTS = {
    "title": ("Consolas", 18, "bold"),
    "subtitle": ("Consolas", 10, "bold"),
    "header": ("Consolas", 11, "bold"),
    "body": ("Consolas", 10),
    "small": ("Consolas", 9),
    "hud_big": ("Consolas", 16, "bold"),
    "hud_status": ("Consolas", 11, "bold"),
}
