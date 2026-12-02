"""Your done lines from WEEK-PLAN.md, as code."""
from tools import DAYS, overlaps


def check_plan(plan, week, todos):
    problems = []

    # 1. every to-do has a block with its title, on or before its due day
    for t in todos:
        placed = [b for b in plan if b["title"] == t["title"]]
        if not placed:
            problems.append(f"{t['title']} has no block at all.")
            continue
        due_i = DAYS.index(t["due"])
        for b in placed:
            if DAYS.index(b["day"]) > due_i:
                problems.append(
                    f"{t['title']} is placed on {b['day']}, after it is due on {t['due']}.")

    # 2. no block overlaps a calendar event or another block on the same day
    for b in plan:
        for e in week["events"]:
            if e["day"] == b["day"] and overlaps(b["start"], b["minutes"], e["start"], e["minutes"]):
                problems.append(
                    f"{b['title']} on {b['day']} {b['start']} overlaps {e['title']}.")
    for i, b in enumerate(plan):
        for c in plan[i + 1:]:
            if b["day"] == c["day"] and overlaps(b["start"], b["minutes"], c["start"], c["minutes"]):
                problems.append(
                    f"{b['title']} and {c['title']} overlap on {b['day']}.")

    # 3. no day has more than 180 minutes of blocks
    per_day = {}
    for b in plan:
        per_day[b["day"]] = per_day.get(b["day"], 0) + b["minutes"]
    for day, total in per_day.items():
        if total > 180:
            problems.append(f"{day} has {total} min of to-dos, more than 180.")

    return problems
