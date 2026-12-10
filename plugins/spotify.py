"""
JARVIS v10 - Spotify Plugin
"""
import os
import time
import urllib.parse
import webbrowser
import pyautogui


def open_spotify():
    try:
        os.startfile("spotify:")
    except Exception:
        webbrowser.open("https://open.spotify.com")
    return "Opening Spotify, sir."


def play_on_spotify(query: str = ""):
    query = query.strip()
    if not query:
        return open_spotify()

    encoded = urllib.parse.quote(query)
    try:
        os.startfile(f"spotify:search:{encoded}")
        time.sleep(2.5)
        pyautogui.press("enter")
    except Exception:
        webbrowser.open(f"https://open.spotify.com/search/{encoded}")

    return f"Playing {query} on Spotify."


def pause_or_resume():
    pyautogui.press("playpause")
    return "Toggled playback."


def next_track():
    pyautogui.press("nexttrack")
    return "Skipped to the next track."


def previous_track():
    pyautogui.press("prevtrack")
    return "Playing previous track."


def register(router):
    router.register("open spotify", open_spotify)
    router.register("spotify", open_spotify)
    router.register("play on spotify", play_on_spotify, prefix=True)
    router.register("spotify play", play_on_spotify, prefix=True)
    router.register("play song", play_on_spotify, prefix=True)
    router.register_pattern("play", "on spotify", play_on_spotify)
    router.register_pattern("play", "in spotify", play_on_spotify)
    # Default "play <song>" -> Spotify (evaluated after "play * on youtube")
    router.register("play", play_on_spotify, prefix=True)
    router.register("pause music", pause_or_resume)
    router.register("resume music", pause_or_resume)
    router.register("next song", next_track)
    router.register("next track", next_track)
    router.register("previous song", previous_track)
    router.register("previous track", previous_track)
