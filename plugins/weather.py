"""
JARVIS v10 - Weather Plugin (wttr.in - No API Key Needed)
"""
import urllib.parse
import requests

DEFAULT_CITY = "Howrah"


def get_weather(city: str = ""):
    city = city.strip()
    for prefix in ("in ", "for ", "of ", "at "):
        if city.lower().startswith(prefix):
            city = city[len(prefix):].strip()

    target_city = city if city else DEFAULT_CITY
    encoded = urllib.parse.quote(target_city)

    try:
        url = f"https://wttr.in/{encoded}?format=j1"
        resp = requests.get(url, timeout=6, headers={"User-Agent": "Jarvis-v10"})
        resp.raise_for_status()
        data = resp.json()

        current = data["current_condition"][0]
        temp_c = current["temp_C"]
        feels_like = current["FeelsLikeC"]
        humidity = current["humidity"]
        desc = current["weatherDesc"][0]["value"]

        area = data["nearest_area"][0]["areaName"][0]["value"]
        return (
            f"Weather in {area}: {desc}, temperature is {temp_c}°C "
            f"(feels like {feels_like}°C) with {humidity}% humidity."
        )
    except Exception as e:
        return f"Sorry sir, I could not fetch the weather for {target_city}. ({e})"


def register(router):
    router.register("weather", get_weather, prefix=True)
    router.register("what is the weather", get_weather, prefix=True)
    router.register("temperature", get_weather, prefix=True)
    router.register("forecast", get_weather, prefix=True)
