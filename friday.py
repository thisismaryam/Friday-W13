"""FRIDAY, week 13: plans your week in several steps, shows every step, and always stops."""
import sys
import time
from pathlib import Path

import feed
import tools
from agent import run_agent
from model import real_model

LIMITS = {"max_steps": 20, "max_seconds": 120}
TASK = ("Plan my week. Read my calendar and my to-dos, then use add_block to put every to-do in a free slot "
        "on or before its due day, with no more than 3 hours of to-dos on any day. Say done when every to-do is placed.")


def write_plan(path, result, blocks):
    """Writes plan.md: the blocks FRIDAY placed, then its last words and why it stopped."""
    lines = ["# My week", ""]
    for b in blocks:
        lines.append(
            f"- {b['day']} {b['start']}, {b['minutes']} min: {b['title']}")
    lines.append("")
    if result.get("answer"):
        lines.append(result["answer"])
    else:
        lines.append("No plan: FRIDAY stopped early.")
    lines.append("")
    lines.append(f"Stop reason: {result['stop_reason']}. "
                 f"Steps: {result['steps']}. Time: {result['seconds']:.1f} s.")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def plan():
    started = time.monotonic()
    week = tools.load(tools.WEEK)
    week["blocks"] = []  # start the week's plan fresh
    tools.save(tools.WEEK, week)
    result = run_agent(real_model(tools.SCHEMAS),
                       tools.TOOLS, TASK, LIMITS, feed.show)
    write_plan("plan.md", result, tools.load(tools.WEEK)["blocks"])
    print(f"Wrote plan.md in {time.monotonic() - started:.1f} s.")


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        plan()
    else:
        print("Try: python friday.py plan")
