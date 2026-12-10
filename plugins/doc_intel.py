"""
=========================================
JARVIS v13 - Clipboard AI & Document Intel Plugin
Author : Abhay Singh
=========================================
"""

from pathlib import Path
import tkinter as tk
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


def _get_clipboard_text() -> str:
    try:
        root = tk.Tk()
        root.withdraw()
        text = root.clipboard_get()
        root.destroy()
        return text.strip()
    except Exception:
        return ""


def _ask_gemini(prompt: str) -> str:
    if not GEMINI_API_KEY or "APNI_KEY" in GEMINI_API_KEY:
        return "Gemini API key is missing in config.py, sir."
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        return (resp.text or "No analysis returned, sir.").strip()
    except Exception as e:
        return f"Analysis error, sir: {e}"


def analyze_clipboard(mode: str = "explain"):
    text = _get_clipboard_text()
    if not text:
        return "Your clipboard appears to be empty, sir. Copy some text or code first."

    snippet = text[:4000]
    prompts = {
        "explain": f"Explain this copied text or code clearly in 3-4 concise sentences:\n\n{snippet}",
        "fix": f"Find any bugs, syntax errors, or improvements in this copied code and provide the concise fix:\n\n{snippet}",
        "summarize": f"Summarize the key points of this copied text in 3 crisp bullet points:\n\n{snippet}",
        "hindi": f"Translate this copied text naturally into Hinglish/Hindi:\n\n{snippet}",
    }
    return _ask_gemini(prompts.get(mode, prompts["explain"]))


def find_file(query: str = ""):
    query = query.strip().lower()
    if not query:
        return "Specify a file name to locate, sir. Example: find file cashbook"

    search_roots = [
        Path.home() / "Desktop",
        Path.home() / "Documents",
        Path.home() / "Downloads",
        Path("D:/"),
    ]

    matches = []
    for base in search_roots:
        if not base.exists():
            continue
        try:
            for item in base.rglob("*"):
                if any(part.startswith(".") or part in ("Windows", "Program Files", "$RECYCLE.BIN", ".venv") for part in item.parts):
                    continue
                if item.is_file() and query in item.name.lower():
                    matches.append(item)
                    if len(matches) >= 8:
                        break
        except Exception:
            continue
        if len(matches) >= 8:
            break

    if not matches:
        return f"No files matching '{query}' were found across Desktop, Documents, Downloads, or D drive, sir."

    lines = [f"{i}. {m}" for i, m in enumerate(matches, start=1)]
    return f"Located {len(matches)} matching file(s):\n" + "\n".join(lines)


def summarize_file(filepath: str = ""):
    path = Path(filepath.strip().strip('"'))
    if not path.exists() or not path.is_file():
        return f"File not found at '{filepath}', sir. Provide the full path or run 'find file <name>' first."

    ext = path.suffix.lower()
    content = ""

    try:
        if ext in (".txt", ".md", ".py", ".log", ".json", ".csv"):
            content = path.read_text(encoding="utf-8", errors="ignore")[:5000]
        elif ext in (".xlsx", ".xlsm") and OPENPYXL_AVAILABLE:
            wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
            rows_out = []
            for sheet in wb.sheetnames[:2]:
                ws = wb[sheet]
                rows_out.append(f"--- Sheet: {sheet} ---")
                for row in list(ws.iter_rows(values_only=True))[:25]:
                    if any(row):
                        rows_out.append(" | ".join(str(c) if c is not None else "" for c in row))
            content = "\n".join(rows_out)[:5000]
        else:
            return f"Unsupported file format '{ext}' for direct reading, sir."
    except Exception as e:
        return f"Could not read file: {e}"

    if not content.strip():
        return "The file appears to be empty, sir."

    return _ask_gemini(
        f"Analyze and summarize this file ({path.name}) in 3-4 clear, actionable sentences:\n\n{content}"
    )


def register(router):
    router.register("explain clipboard", lambda: analyze_clipboard("explain"))
    router.register("read clipboard", lambda: analyze_clipboard("explain"))
    router.register("fix copied code", lambda: analyze_clipboard("fix"))
    router.register("debug clipboard", lambda: analyze_clipboard("fix"))
    router.register("summarize clipboard", lambda: analyze_clipboard("summarize"))
    router.register("translate clipboard", lambda: analyze_clipboard("hindi"))
    router.register("find file", find_file, prefix=True)
    router.register("locate file", find_file, prefix=True)
    router.register("summarize file", summarize_file, prefix=True)
