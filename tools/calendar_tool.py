"""Mock calendar tool for checking and creating events.

Swap for the Google Calendar / Outlook Calendar API when going live.
"""

from langchain_core.tools import tool

_MOCK_EVENTS = [
    {"id": "e1", "title": "Standup", "time": "2026-07-06 09:30"},
    {"id": "e2", "title": "Client call — Q3 review", "time": "2026-07-06 11:00"},
    {"id": "e3", "title": "1:1 with manager", "time": "2026-07-07 15:00"},
]


@tool
def list_events(day: str = "") -> str:
    """List calendar events. Optionally filter by a date string like '2026-07-06'."""
    events = [e for e in _MOCK_EVENTS if day in e["time"]] if day else _MOCK_EVENTS
    if not events:
        return f"No events found for '{day}'."
    return "\n".join(f"{e['id']} | {e['time']} | {e['title']}" for e in events)


@tool
def create_event(title: str, time: str) -> str:
    """Create a new calendar event with the given title and time (e.g. '2026-07-08 14:00').
    Returns confirmation with the new event id."""
    new_id = f"e{len(_MOCK_EVENTS) + 1}"
    _MOCK_EVENTS.append({"id": new_id, "title": title, "time": time})
    return f"Created event {new_id}: '{title}' at {time}."


CALENDAR_TOOLS = [list_events, create_event]
