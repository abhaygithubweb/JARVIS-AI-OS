"""
JARVIS v10 - Notes Plugin
"""
from core.memory import MemoryManager

_mem = MemoryManager()


def add_note(text: str = ""):
    _mem.load_all()
    return _mem.add_note(text)


def show_notes():
    _mem.load_all()
    notes = _mem.get_notes()
    if not notes:
        return "Your notes list is empty, sir."

    lines = [f"{i}. {item['text']} ({item['created_at']})" for i, item in enumerate(notes, start=1)]
    return "Your saved notes:\n" + "\n".join(lines)


def delete_note(query: str = ""):
    _mem.load_all()
    return _mem.delete_note(query)


def clear_notes():
    _mem.load_all()
    return _mem.clear_notes()


def register(router):
    router.register("add note", add_note, prefix=True)
    router.register("take note", add_note, prefix=True)
    router.register("write note", add_note, prefix=True)
    router.register("note", add_note, prefix=True)
    router.register("show notes", show_notes)
    router.register("read notes", show_notes)
    router.register("my notes", show_notes)
    router.register("delete note", delete_note, prefix=True)
    router.register("remove note", delete_note, prefix=True)
    router.register("clear notes", clear_notes)
