"""
JARVIS v11 - Multimodal Screen Vision Plugin
Allows Jarvis to see and analyze the active desktop screen.
"""
from io import BytesIO
from PIL import ImageGrab
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, MODEL_NAME, OWNER


def analyze_screen(question: str = ""):
    prompt = question.strip() if question.strip() else (
        f"Describe what is currently on {OWNER}'s screen in 2-3 concise sentences. "
        "If there is an error, code bug, or important message, highlight the fix."
    )

    try:
        screenshot = ImageGrab.grab()
        # Resize slightly for fast upload & low RAM usage
        screenshot.thumbnail((1366, 768))

        buf = BytesIO()
        screenshot.save(buf, format="JPEG", quality=80)
        image_bytes = buf.getvalue()

        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                prompt,
            ],
        )
        return (response.text or "I scanned your screen, sir, but found nothing unusual.").strip()
    except Exception as e:
        return f"Screen vision error, sir: {e}"


def register(router):
    router.register("scan screen", analyze_screen)
    router.register("look at my screen", analyze_screen)
    router.register("what is on my screen", analyze_screen)
    router.register("check my screen", analyze_screen, prefix=True)
    router.register("read screen", analyze_screen, prefix=True)
    router.register("fix screen error", lambda: analyze_screen(
        "Look at the error or code on this screen and give me the exact fix concisely."
    ))
