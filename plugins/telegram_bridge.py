"""
=========================================
JARVIS v18 - Secure Telegram Remote Bridge
Controls PC remotely via phone: /screen, /status, /cmd, /file
Strictly locked to TELEGRAM_OWNER_ID for zero unauthorized access.
Author : Abhay Singh
=========================================
"""
from __future__ import annotations
import asyncio
import io
import os
from pathlib import Path
import threading

try:
    from PIL import ImageGrab
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, ContextTypes
    TG_AVAILABLE = True
except ImportError:
    TG_AVAILABLE = False

try:
    from core.logger import info, warning, error
except Exception:
    def info(msg): print(f"[INFO] {msg}")
    def warning(msg): print(f"[WARN] {msg}")
    def error(msg): print(f"[ERROR] {msg}")

import config

BOT_TOKEN = getattr(config, "TELEGRAM_BOT_TOKEN", os.getenv("TELEGRAM_BOT_TOKEN", ""))
OWNER_ID = int(getattr(config, "TELEGRAM_OWNER_ID", os.getenv("TELEGRAM_OWNER_ID", "0")) or 0)

_bridge_started = False
_router_ref = None

def _is_authorized(update: Update) -> bool:
    user = update.effective_user
    if not user or OWNER_ID == 0:
        return False
    return int(user.id) == OWNER_ID

async def _cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_authorized(update):
        warning(f"Unauthorized Telegram access attempt from ID: {update.effective_user.id}")
        await update.message.reply_text("Access Denied. This Jarvis node is locked to its owner.")
        return
    await update.message.reply_text(
        "J.A.R.V.I.S. Remote Bridge Online, sir.\n\n"
        "/screen - Capture live laptop screenshot\n"
        "/status - Live CPU, RAM & Battery health\n"
        "/cmd <command> - Run any Jarvis or system command\n"
        "/file <path> - Download any file from laptop"
    )

async def _cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_authorized(update):
        return
    if not PSUTIL_AVAILABLE:
        await update.message.reply_text("psutil not installed on laptop.")
        return
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    bat = psutil.sensors_battery()
    bat_str = f"{int(bat.percent)}% ({'Charging' if bat.power_plugged else 'On Battery'})" if bat else "N/A"
    await update.message.reply_text(
        f"Laptop Status:\n• CPU: {cpu}%\n• RAM: {ram.percent}% ({round(ram.used/(1024**3),1)}/{round(ram.total/(1024**3),1)} GB)\n• Battery: {bat_str}"
    )

async def _cmd_screen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_authorized(update):
        return
    if not PIL_AVAILABLE:
        await update.message.reply_text("Pillow not installed for screenshot capture.")
        return
    try:
        img = ImageGrab.grab()
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        await update.message.reply_photo(photo=buf, caption="Live Laptop Screen")
    except Exception as e:
        await update.message.reply_text(f"Screenshot error: {e}")

async def _cmd_exec(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_authorized(update):
        return
    cmd_text = " ".join(context.args).strip()
    if not cmd_text:
        await update.message.reply_text("Usage: /cmd <jarvis command>")
        return
    if not _router_ref:
        await update.message.reply_text("Jarvis command router unavailable.")
        return
    try:
        res = _router_ref.execute(cmd_text)
        await update.message.reply_text(str(res)[:3500] if res else "Executed successfully, sir.")
    except Exception as e:
        await update.message.reply_text(f"Execution error: {e}")

async def _cmd_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not _is_authorized(update):
        return
    raw_path = " ".join(context.args).strip().strip('"')
    if not raw_path:
        await update.message.reply_text("Usage: /file D:\\path\\to\\file.xlsx")
        return
    p = Path(raw_path)
    if not p.exists() or not p.is_file():
        await update.message.reply_text(f"File not found: {raw_path}")
        return
    size_mb = p.stat().st_size / (1024 * 1024)
    if size_mb > 45:
        await update.message.reply_text(f"File too large ({round(size_mb,1)} MB).")
        return
    try:
        with open(p, "rb") as f:
            await update.message.reply_document(document=f, filename=p.name)
    except Exception as e:
        await update.message.reply_text(f"File transfer error: {e}")

def _run_bot_loop():
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        app = Application.builder().token(BOT_TOKEN).build()
        app.add_handler(CommandHandler("start", _cmd_start))
        app.add_handler(CommandHandler("status", _cmd_status))
        app.add_handler(CommandHandler("screen", _cmd_screen))
        app.add_handler(CommandHandler("cmd", _cmd_exec))
        app.add_handler(CommandHandler("file", _cmd_file))
        info("Secure Telegram Remote Bridge started (locked to Owner ID).")
        app.run_polling(drop_pending_updates=True)
    except Exception as e:
        error(f"Telegram Bridge error: {e}")

def start_bridge(router):
    global _bridge_started, _router_ref
    _router_ref = router
    if _bridge_started or not TG_AVAILABLE:
        return
    if not BOT_TOKEN or "APNA_BOT_TOKEN" in BOT_TOKEN or OWNER_ID == 0:
        warning("Telegram Bridge skipped: set TELEGRAM_BOT_TOKEN and TELEGRAM_OWNER_ID in config.py")
        return
    _bridge_started = True
    threading.Thread(target=_run_bot_loop, daemon=True, name="JarvisTelegramBridge").start()

def bridge_status(arg: str = ""):
    if _bridge_started:
        return f"Telegram Remote Bridge active hai, sir (Locked to Owner ID: {OWNER_ID})."
    return "Telegram Bridge inactive hai. config.py check karein."

def register(router):
    start_bridge(router)
    router.register("telegram status", bridge_status)
    router.register("remote status", bridge_status)
