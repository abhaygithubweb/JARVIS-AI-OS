"""
JARVIS v10 - Long-Term Memory Plugin
"""
from core.memory import MemoryManager

_mem = MemoryManager()


def remember_this(text: str = ""):
    _mem.load_all()
    # Clean common filler words like "that"
    cleaned = text.strip()
    if cleaned.lower().startswith("that "):
        cleaned = cleaned[5:].strip()
    return _mem.add_fact(cleaned)


def recall_memory():
    _mem.load_all()
    facts = _mem.get_facts()
    if not facts:
        return "I do not have any saved memories yet, sir."

    lines = [f"{i}. {item['text']}" for i, item in enumerate(facts, start=1)]
    return "Here is what I remember:\n" + "\n".join(lines)


def forget_this(keyword: str = ""):
    _mem.load_all()
    return _mem.forget_fact(keyword)


def clear_memory():
    _mem.load_all()
    return _mem.clear_facts()


def register(router):
    router.register("remember", remember_this, prefix=True)
    router.register("save memory", remember_this, prefix=True)
    router.register("what do you remember", recall_memory)
    router.register("show memory", recall_memory)
    router.register("my memory", recall_memory)
    router.register("forget", forget_this, prefix=True)
    router.register("clear memory", clear_memory)
