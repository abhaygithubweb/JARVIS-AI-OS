"""
JARVIS v10 - YouTube Direct Video Player Plugin
"""
import re
import urllib.parse
import webbrowser
import requests


def open_youtube():
    webbrowser.open("https://www.youtube.com")
    return "Opening YouTube."


def play_youtube(query: str = ""):
    query = query.strip()
    if not query:
        return open_youtube()

    encoded = urllib.parse.quote_plus(query)
    search_url = f"https://www.youtube.com/results?search_query={encoded}"

    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        html = requests.get(search_url, headers=headers, timeout=5).text
        video_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if video_ids:
            watch_url = f"https://www.youtube.com/watch?v={video_ids[0]}&autoplay=1"
            webbrowser.open(watch_url)
            return f"Playing {query} on YouTube, sir."
    except Exception:
        pass

    webbrowser.open(search_url)
    return f"Searching YouTube for {query}."


def search_youtube(query: str = ""):
    query = query.strip()
    if not query:
        return open_youtube()
    encoded = urllib.parse.quote_plus(query)
    webbrowser.open(f"https://www.youtube.com/results?search_query={encoded}")
    return f"Searching YouTube for {query}."


def register(router):
    router.register("open youtube", open_youtube)
    router.register("youtube", open_youtube)
    router.register("search youtube", search_youtube, prefix=True)
    router.register("youtube search", search_youtube, prefix=True)
    router.register("play on youtube", play_youtube, prefix=True)
    router.register("youtube play", play_youtube, prefix=True)
    router.register_pattern("play", "on youtube", play_youtube)
    router.register_pattern("play", "in youtube", play_youtube)
