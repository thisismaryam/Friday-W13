"""FRIDAY's loop, tools, feed and checks, with a pretend model: no network, no key. Run: python -m pytest
A red test names the TODO it waits for. Add your own tests too: a bug you find is a test you can write."""
import json
import subprocess
import sys
from pathlib import Path

import agent
import checks
import feed
import tools
from conftest import Script, done, use

LIMITS = {"max_steps": 10, "max_seconds": 60}
FAKE_TOOLS = {"get_calendar": lambda days=7: "Mon 11:00 for 60 min: Football", "get_todos": lambda: "History essay: 90 min, due Thu",
              "add_block": lambda **k: "Added"}


def run(model, limits=LIMITS, tools_=FAKE_TOOLS):
    events = []
    result = agent.run_agent(model, tools_, "plan my week", limits, events.append)
    return result, events


def test_a_three_step_run_ends_with_end_turn_and_a_plan():
    result, _ = run(Script([use("get_calendar", days=7), use("get_todos"), done("Essay on Monday at 16:00.")]))
    assert result["stop_reason"] == "end_turn" and result["answer"] == "Essay on Monday at 16:00.", f"TODO 1 and 2 in agent.py: got {result!r}"
    assert result["steps"] == 3, f"TODO 1: three model calls means steps 3, got {result['steps']}"


def test_a_model_that_never_says_done_stops_at_max_steps():
    model = Script([], forever=use("get_calendar"))
    result, _ = run(model, {"max_steps": 4, "max_seconds": 60})
    assert result["stop_reason"] == "max_steps" and result["answer"] is None, f"TODO 1: a runaway must hit the step limit, got {result!r}"
    assert model.calls == 4, f"TODO 1: max_steps 4 means exactly 4 model calls, got {model.calls}"


def test_the_time_limit_is_checked_before_every_call(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(agent.time, "monotonic", lambda: now[0])
    slow = {"get_calendar": lambda days=7: now.__setitem__(0, now[0] + 25) or "Mon: nothing"}  # each tool run takes 25 s
    model = Script([], forever=use("get_calendar"))
    result, _ = run(model, {"max_steps": 50, "max_seconds": 60}, slow)
    assert result["stop_reason"] == "max_seconds", f"TODO 1 (card time-check): 25 s per step and a 60 s limit must stop with max_seconds, got {result!r}"
    assert model.calls == 3, f"TODO 1: the calls start at 0 s, 25 s and 50 s; at 75 s the limit is spent, so 3 calls, got {model.calls}"


def test_a_cut_off_reply_is_not_a_plan():
    result, _ = run(Script([{"stop_reason": "max_tokens", "text": "Essay on Mon"}]))
    assert result["stop_reason"] == "max_tokens" and result["answer"] is None, f"TODO 2: a cut-off reply returns no plan, got {result!r}"


def test_events_come_out_in_order():
    result, events = run(Script([use("get_calendar", days=7), done("Done.")]))
    kinds = [e["type"] for e in events]
    assert kinds == ["tool_start", "tool_result", "text", "end"], f"TODO 3 (card emit-events): events in order, got {kinds}"
    assert events[-1]["stop_reason"] == "end_turn" and events[-1]["steps"] == 2, f"TODO 3: the end event carries the stop reason and steps, got {events[-1]!r}"


def test_a_tool_that_fails_is_an_event_and_the_loop_goes_on():
    def broken(days=7):
        raise TimeoutError("calendar did not answer")
    result, events = run(Script([use("get_calendar"), done("Sorry, no calendar today.")]), LIMITS, {"get_calendar": broken})
    assert [e["type"] for e in events][:2] == ["tool_start", "tool_error"], f"TODO 3: a failing tool sends tool_error, got {events!r}"
    assert result["stop_reason"] == "end_turn", f"TODO 3: after a tool error the model still gets an answer and the loop goes on, got {result!r}"


def test_add_block_rejects_an_overlap(week_files):
    said = tools.add_block("Mon", "10:30", 60, "History essay")
    assert said.startswith("Error") and "Football" in said, f"TODO 4 and 5 in tools.py: 10:30 for 60 min overlaps Football at 11:00; got {said!r}"
    assert tools.add_block("Mon", "12:00", 60, "History essay").startswith("Added"), "TODO 5: 12:00 only touches Football's end, so it fits"
    blocks = json.loads((week_files / "week.json").read_text(encoding="utf-8"))["blocks"]
    assert blocks == [{"day": "Mon", "start": "12:00", "minutes": 60, "title": "History essay"}], f"TODO 4: the block is saved in week.json, got {blocks}"


def test_the_feed_says_each_step_in_plain_words():
    lines = [feed.line(e) for e in [{"type": "tool_start", "tool": "get_calendar"}, {"type": "tool_error", "tool": "get_calendar", "error": "timeout"},
                                    {"type": "end", "stop_reason": "max_steps", "steps": 20, "seconds": 3.5}]]
    assert "calendar" in lines[0].lower() and "get_calendar" not in lines[0], f"TODO 6 in feed.py: plain words, not the tool's name: {lines[0]!r}"
    assert "done" not in lines[1].lower(), f"TODO 6: a failure is never shown as done: {lines[1]!r}"
    assert "max_steps" in lines[2] and "20" in lines[2], f"TODO 6: the last line names the stop reason and the steps: {lines[2]!r}"


def test_check_plan_finds_a_late_and_an_overlapping_block():
    week = {"events": [{"day": "Mon", "start": "11:00", "minutes": 60, "title": "Football"}]}
    todos = [{"title": "History essay", "minutes": 90, "due": "Tue"}]
    good = [{"day": "Mon", "start": "16:00", "minutes": 90, "title": "History essay"}]
    assert checks.check_plan(good, week, todos) == [], "TODO 7 in checks.py: a good plan has no problems"
    late = [{"day": "Fri", "start": "16:00", "minutes": 90, "title": "History essay"}]
    clash = [{"day": "Mon", "start": "10:30", "minutes": 90, "title": "History essay"}]
    assert checks.check_plan(late, week, todos), "TODO 7: a block after its due day is a problem"
    assert checks.check_plan(clash, week, todos), "TODO 7: a block over Football is a problem"


def test_plan_md_is_written(tmp_path):
    from friday import write_plan
    write_plan(tmp_path / "plan.md", {"answer": "All placed.", "stop_reason": "end_turn", "steps": 4, "seconds": 2.0},
               [{"day": "Mon", "start": "16:00", "minutes": 90, "title": "History essay"}])
    text = (tmp_path / "plan.md").read_text(encoding="utf-8")
    assert "History essay" in text and "end_turn" in text, f"TODO 8 in friday.py: plan.md lists the blocks and the stop reason, got {text!r}"


def test_friday_reads_its_command():
    root = Path(__file__).resolve().parent.parent
    out = subprocess.run([sys.executable, "friday.py"], capture_output=True, text=True, cwd=root, timeout=30).stdout
    assert "python friday.py plan" in out, f"TODO 9 in friday.py: with no command, say how to start it; it printed {out!r}"
