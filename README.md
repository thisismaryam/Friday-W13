# FRIDAY, week 13: plan my week

FRIDAY reads my calendar and to-dos, plans my week in several steps, shows every step, and always stops.

(Rewrite these lines in your own words, and write `WEEK-PLAN.md` and `loop.png` yourself: they are yours alone.)

## What is in this starter

- `agent.py`: the loop, with the step and time limits checked before every model call, every stop reason, and the events.
- `tools.py`: `get_calendar`, `get_todos` and `add_block` over `week.json` and `todos.json`.
- `feed.py`: turns events into plain lines. `checks.py`: your done lines as code.
- `model.py`: done for you: a free model in the shape the loop reads.
- `friday.py`: `python friday.py plan` asks the model, prints the feed live and writes `plan.md`.
- `tests/`: ready tests with a pretend model (`tests/conftest.py`), so they need no network and no key.

Every TODO names the card that teaches it.

## Fill it in

```
python -m pip install -r requirements.txt
python -m pytest
```

On a Mac or Linux, type `python3` if `python` is not found. Fill in TODO 1, run the tests, then TODO 2, and so on.

## Plan your real week

Put your week in `week.json` and your to-dos in `todos.json`. Set your free model's settings (never in a file):

```
export FRIDAY_URL=http://localhost:11434/v1/chat/completions
export FRIDAY_MODEL=a-model-that-can-call-tools
export FRIDAY_API_KEY=your-key        # not needed for a local runner
python friday.py plan
```

On Windows PowerShell, use `$env:FRIDAY_URL = "..."` instead of `export`. Pick a model that can call tools.
