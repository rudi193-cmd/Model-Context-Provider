"""The grant's loop closed: once the person's dialog is started, the grant
tool reads the kernel's record for their answer and says what they did with
it; and a grant settled after the tool gave up is said once, at the session's
next prompt. Here the fixture's test key stands in for the person's click;
no dialog is ever opened, and nothing in the runtime seals."""

import json

import pytest

import runtime

ON = {"where": "/work/a", "session": "s1"}


def kernel(box, verb, subject):
    """The person's act, done here with the fixture's test key."""
    run = runtime.willow("kernel.py", verb, "--box", str(box), subject)
    assert run.returncode == 0, run.stderr


@pytest.fixture
def clicked(box, monkeypatch):
    """ask-here on, and a dialog that, instead of opening, is answered by
    the test key with VERB ("seal", "decline" or None for never)."""
    (runtime.state(box) / "ask-here").write_text("")
    answer = {"verb": None}

    def started(argv, *a, **kw):
        if answer["verb"]:
            kernel(box, answer["verb"], argv[-1])

    monkeypatch.setattr(runtime, "launch", started)
    monkeypatch.setattr(runtime, "ASK_HERE_EVERY", 0.01)
    return answer


def test_a_yes_in_the_dialog_comes_back_as_sealed_just_now(box, clicked):
    clicked["verb"] = "seal"
    got = runtime.call(box, "grant", door="mcp", **ON)
    assert got["state"] == "granted" and got["sealed"] == "just now", got
    assert "sealed it just now" in got["say"]
    assert runtime.call(box, "context", "frost", door="mcp", **ON)["state"] == "left"


def test_a_no_in_the_dialog_comes_back_as_declined_and_stays_so(box, clicked):
    clicked["verb"] = "decline"
    got = runtime.call(box, "grant", door="mcp", **ON)
    assert got["state"] == "declined" and "declined" in got["say"], got
    assert runtime.call(box, "grant", door="mcp", **ON)["state"] == "declined"


def test_no_answer_in_time_still_says_waiting(box, clicked, monkeypatch):
    monkeypatch.setattr(runtime, "ASK_HERE_WAIT", 0.05)
    got = runtime.call(box, "grant", door="mcp", **ON)
    assert got["state"] == "waiting" and got["seal"].startswith("proposal:")


def test_without_the_dialog_nothing_waits(box, monkeypatch):
    slept = []
    monkeypatch.setattr(runtime.time, "sleep", slept.append)
    got = runtime.call(box, "grant", door="mcp", **ON)
    assert got["state"] == "waiting" and slept == []


def prompt(box, session="s1"):
    sent = {"hook_event_name": "UserPromptSubmit", "session_id": session,
            "cwd": "/work/a", "prompt": "go on"}  # fmt: skip
    return runtime.call(box, "event", sent, door="hook")


def test_a_seal_after_the_tool_gave_up_is_said_once_at_the_next_prompt(box):
    got = runtime.call(box, "grant", door="mcp", **ON)
    assert got["state"] == "waiting"
    assert "sealed grant" not in json.dumps(prompt(box))
    kernel(box, "seal", got["seal"])
    said = prompt(box)
    assert said["state"] == "handed", said
    assert f"the person sealed grant {got['grant']} (this folder)" in said["says"]
    assert "frost" not in said["says"] and "/work/a" not in said["says"]
    assert "sealed grant" not in json.dumps(prompt(box))  # said once
    assert "sealed grant" not in json.dumps(prompt(box, session="s2"))  # not theirs


def test_a_decline_is_said_too_and_a_grant_the_tool_reported_is_not(box, clicked):
    got = runtime.call(box, "grant", door="mcp", where="/work/a", session="s2")
    kernel(box, "decline", got["seal"])
    said = prompt(box, session="s2")
    assert f"the person declined grant {got['grant']}" in said["says"]
    clicked["verb"] = "seal"
    assert runtime.call(box, "grant", door="mcp", **ON)["sealed"] == "just now"
    assert "sealed grant" not in json.dumps(prompt(box))  # the tool told it already
