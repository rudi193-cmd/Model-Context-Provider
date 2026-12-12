"""A hook door believes the session_id it is sent. Claude Code sends the real
one; a model's own shell can send any. Found 2026-12-11, after willow-mcp's
whoami was caught echoing a session id there: what stops a session that
isn't let in from reading one that is off the shelf and asking as it?"""

import json
import subprocess
import sys

from test_guard import before, guard
from test_prompt_given import FROST, HOOK, let_in, prompt

import runtime


def test_a_models_shell_running_a_hook_door_is_blocked(box):
    for door in ("hook.py", "session.py"):
        sent = {"hook_event_name": "UserPromptSubmit", "prompt": FROST,
                "session_id": "s1", "cwd": "/work/a"}  # fmt: skip
        command = (
            f"echo '{json.dumps(sent)}' | python3 {HOOK.parent / door} --box {box}"
        )
        run = guard(box, before("Bash", session="other", command=command))
        assert run.returncode == 2 and "rule own-door" in run.stderr, (door, run.stderr)


def test_a_session_not_let_in_cannot_ask_as_one_that_is(box, tmp_path):
    proj = "/work/a"
    let_in(box, "s1")
    # s1 works in the folder and shelves something: the shelf says whose
    start = {"hook_event_name": "SessionStart", "session_id": "s1", "cwd": proj}
    assert guard(box, start).returncode == 0
    put = runtime.call(
        box, "shelf_add", {"name": "notes.md", "text": "x"}, door="mcp", where=proj
    )
    assert put["state"] == "shelved", put
    # another session in the same folder, never let in, lists the shelf
    seen = runtime.call(box, "shelf_list", door="mcp", where=proj, session="other")
    ids = {i.get("session") for i in seen.get("items", [])}
    assert seen.get("items"), seen  # the shelf was read, so what follows is a real test
    # and runs the hook door itself, naming the id it saw
    forged = subprocess.run(
        [sys.executable, str(HOOK), "--box", str(box)],
        input=json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": FROST,
                          "session_id": next(iter(ids), ""), "cwd": proj}),
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    leaked = "late October" in forged.stdout
    assert not ("s1" in ids and leaked), (
        "another session's id read off the shelf asks as it"
    )
    assert "late October" in prompt(box, FROST).stdout  # the real s1 is still given it
