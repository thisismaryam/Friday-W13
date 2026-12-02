"""Shared test helpers. pytest loads this file by itself, before the tests.

Script is a pretend model (lab-s4v2-agent-loop's tests use the same one): it hands out the replies you give it, in
order, so a test knows exactly what the model will do, with no network and no key.
"""
import pytest


class Script:
    def __init__(self, replies, forever=None):
        self.replies, self.forever, self.calls = list(replies), forever, 0

    def __call__(self, messages):
        self.calls += 1
        assert self.calls <= 50, "the model was called 50 times: the loop never stops"
        if not self.replies and self.forever is not None:
            return dict(self.forever)
        assert self.replies, "the model was called again after a reply that should have ended the loop"
        return self.replies.pop(0)


def use(tool, **inp):
    return {"stop_reason": "tool_use", "tool": tool, "input": inp, "id": "call_" + tool}


def done(text):
    return {"stop_reason": "end_turn", "text": text}


@pytest.fixture
def week_files(tmp_path, monkeypatch):
    """A test week.json and todos.json in a fresh folder, so your real files are never touched."""
    (tmp_path / "week.json").write_text('{"events": [{"day": "Mon", "start": "11:00", "minutes": 60, "title": "Football"}], "blocks": []}', encoding="utf-8")
    (tmp_path / "todos.json").write_text('[{"title": "History essay", "minutes": 90, "due": "Thu"}]', encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path
