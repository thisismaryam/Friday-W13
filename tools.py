"""FRIDAY's three tools, over two files: week.json (calendar events, and the blocks FRIDAY adds) and todos.json.

Each tool returns text, because the text is what goes back to the model.
"""
import json

WEEK = "week.json"
TODOS = "todos.json"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def minutes(hhmm):
    """Done for you. "10:30" gives 630, the minutes after midnight."""
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def overlaps(start, mins, other_start, other_mins):
    a = minutes(start)
    b = a + int(mins)
    c = minutes(other_start)
    d = c + int(other_mins)
    return a < d and c < b


def get_calendar(days=7):
    """Done for you. The events and blocks of the first `days` days, one line each."""
    week = load(WEEK)
    wanted = DAYS[:days]
    items = [e for e in week["events"] +
             week.get("blocks", []) if e["day"] in wanted]
    items.sort(key=lambda e: (DAYS.index(e["day"]), minutes(e["start"])))
    return "\n".join(f"{e['day']} {e['start']} for {e['minutes']} min: {e['title']}" for e in items) or "Nothing on."


def get_todos():
    """Done for you. Every to-do with how long it takes and the day it is due."""
    return "\n".join(f"{t['title']}: {t['minutes']} min, due {t['due']}" for t in load(TODOS))


def add_block(day, start, minutes_long, title):
    """Done for you, once overlaps() works. Adds a block to week.json, or explains why not, so the model can fix its call."""
    if day not in DAYS:
        return f"Error: day must be one of {', '.join(DAYS)}, not {day!r}."
    week = load(WEEK)
    for other in week["events"] + week.get("blocks", []):
        if other["day"] == day and overlaps(start, int(minutes_long), other["start"], other["minutes"]):
            return f"Error: that overlaps {other['title']} ({other['day']} {other['start']} for {other['minutes']} min). Pick another time."
    week.setdefault("blocks", []).append(
        {"day": day, "start": start, "minutes": int(minutes_long), "title": title})
    save(WEEK, week)
    return f"Added: {day} {start} for {minutes_long} min: {title}"


TOOLS = {"get_calendar": get_calendar,
         "get_todos": get_todos, "add_block": add_block}

# What the model is told about each tool (the OpenAI-style tools list; model.py sends it).
SCHEMAS = [
    {"type": "function", "function": {"name": "get_calendar", "description": "Your events and planned blocks for the next days, one line each.",
                                      "parameters": {"type": "object", "properties": {"days": {"type": "integer", "description": "How many days, 1 to 7"}}}}},
    {"type": "function", "function": {"name": "get_todos", "description": "Every to-do, with how long it takes and the day it is due.",
                                      "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "add_block", "description": "Put a to-do in a free slot. Refuses a time that overlaps, and says what is in the way.",
                                      "parameters": {"type": "object", "properties": {
                                          "day": {"type": "string", "enum": DAYS}, "start": {"type": "string", "description": "HH:MM, like 16:30"},
                                          "minutes_long": {"type": "integer"}, "title": {"type": "string"}},
                                          "required": ["day", "start", "minutes_long", "title"]}}},
]
