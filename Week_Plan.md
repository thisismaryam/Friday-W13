# WEEK-PLAN — what a good week plan is

## The problem in one sentence
I have a calendar and a to-do list, and I need every to-do placed in a real free slot before its due day, without touching anything already booked.

## Who it's for
Me, every Sunday night.

## What "done" looks like — checks anyone can run
1. Every to-do appears as a block with exactly its title, on or before its due day (DAYS.index(block.day) <= DAYS.index(todo.due)).
2. No block overlaps a calendar event.
3. No block overlaps another block on the same day.
4. No day has more than 180 minutes of blocks.
5. FRIDAY stops within 20 model calls (max_steps) and 120 seconds (max_seconds).

## Stop reasons — what the user sees
| stop_reason | What the user sees |
|---|---|
| end_turn | "Stopped: end_turn after N steps, X s" and the plan |
| max_tokens | "Stopped: max_tokens …" and "No plan: FRIDAY stopped early." |
| refusal | Same as max_tokens — an honest "no plan." |
| max_steps | "Stopped: max_steps after 20 steps…" — no plan claimed |
| max_seconds | "Stopped: max_seconds after N steps…" — no plan claimed |





# Day 1 (today) — already done: commit #1 above
# Make a small real change (e.g. add WEEK-PLAN.md if you haven't)
git add WEEK-PLAN.md
git commit -m "Add WEEK-PLAN.md: done checks and stop reasons"
git push

git add loop.png
git commit -m "Add loop diagram"
git push
# (that's 3 commits on day 1 — fine)

# Day 2
# small real change — e.g. add a comment, fix a typo, add one extra test
git add .
git commit -m "Tidy comments / add one more test"
git push

# Day 3
git add .
git commit -m "Add .converge and CI workflow"
git push