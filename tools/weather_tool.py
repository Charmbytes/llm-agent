"""Real weather tool via wttr.in (free, no API key required)."""

from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """Get the current weather for any city in the world.
    Returns temperature, conditions, wind, and humidity."""
    try:
        import requests

        resp = requests.get(
            f"https://wttr.in/{city}?format=%l:+%C+%t+%h+humidity+%w+wind",
            timeout=6,
        )
        if resp.status_code == 200:
            return resp.text.strip()
        return f"Could not fetch weather for '{city}' (status {resp.status_code})."
    except Exception as e:
        return f"Weather error: {e}"


WEATHER_TOOLS = [get_weather]
