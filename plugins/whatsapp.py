"""
JARVIS v11 - WhatsApp Plugin with Contact Book
"""
import json
import os
from pathlib import Path
import re
import urllib.parse
import webbrowser

CONTACTS_PATH = Path("data/contacts.json")


def _load_contacts() -> dict:
    if not CONTACTS_PATH.exists():
        return {}
    try:
        data = json.loads(CONTACTS_PATH.read_text(encoding="utf-8-sig"))
        return data.get("contacts", {})
    except Exception:
        return {}


def _save_contacts(contacts: dict):
    CONTACTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONTACTS_PATH.write_text(json.dumps({"contacts": contacts}, indent=4), encoding="utf-8")


def save_contact(arg: str = ""):
    """Usage: save contact mummy +919876543210"""
    parts = arg.strip().split()
    if len(parts) < 2:
        return "Usage: save contact <name> <phone_number>"
    name = parts[0].lower()
    phone = parts[1]
    if not phone.startswith("+"):
        phone = "+91" + phone.lstrip("0")

    contacts = _load_contacts()
    contacts[name] = phone
    _save_contacts(contacts)
    return f"Saved contact '{name}' with number {phone}."


def open_whatsapp():
    try:
        os.startfile("whatsapp:")
    except Exception:
        webbrowser.open("https://web.whatsapp.com")
    return "Opening WhatsApp, sir."


def send_whatsapp_message(arg: str = ""):
    arg = arg.strip()
    if not arg:
        return open_whatsapp()

    if arg.lower().startswith("to "):
        arg = arg[3:].strip()

    parts = arg.split(maxsplit=1)
    target = parts[0].lower()
    text = parts[1].strip() if len(parts) > 1 else ""

    contacts = _load_contacts()
    if target in contacts:
        phone = contacts[target]
    elif re.match(r"^\+?\d{10,15}$", target):
        phone = target if target.startswith("+") else "+91" + target
    else:
        return (
            f"Contact '{target}' not found. Save it first using: "
            f"save contact {target} +91XXXXXXXXXX"
        )

    encoded_text = urllib.parse.quote(text)
    try:
        os.startfile(f"whatsapp://send?phone={phone}&text={encoded_text}")
    except Exception:
        webbrowser.open(f"https://wa.me/{phone.lstrip('+')}?text={encoded_text}")

    return f"Opening WhatsApp chat with {target} ({phone})."


def register(router):
    router.register("open whatsapp", open_whatsapp)
    router.register("whatsapp", send_whatsapp_message, prefix=True)
    router.register("whatsapp message", send_whatsapp_message, prefix=True)
    router.register("send whatsapp", send_whatsapp_message, prefix=True)
    router.register("save contact", save_contact, prefix=True)
