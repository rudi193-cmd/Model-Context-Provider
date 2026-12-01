"""The person's switch for the hooks around what an assistant does, as the
tool groups have one: each on unless they turn it off, kept beside the box.
Fewer hooks, fewer rows on the record. The guard of the key and the record
is never off, and nothing here is a model's to switch."""

import json
from pathlib import Path

import runtime


def hooks(box, arg=None):
    return runtime.call(box, "hooks", arg, door="pipe")


def on(box):
    return {h["hook"]: h["on"] for h in hooks(box)["hooks"]}


def test_every_hook_is_on_until_the_person_turns_one_off(box):
    got = hooks(box)
    # but the ones that are off until turned on: each changes what every
    # command can reach, so it is the person's to start
    off = [h["hook"] for h in got["hooks"] if not h["on"]]
    assert got["state"] == "listed"
    assert off == list(runtime.HOOKS_OFF) == ["hide-shell", "kart-shell"]
    why = {h["hook"]: h["why"] for h in got["hooks"]}
    assert why["kart-shell"] == "off unless you turn it on"
    hooks(box, {"on": ["kart-shell"]})
    assert on(box)["kart-shell"] is True
    assert {h["hook"]: h["why"] for h in hooks(box)["hooks"]}[
        "kart-shell"
    ] == "you turned it on"
    (runtime.state(box) / "hooks.txt").unlink()
    assert [h["hook"] for h in got["hooks"]] == list(runtime.HOOKS)
    assert all(h["what"] and h["why"] for h in got["hooks"])
    assert not (runtime.state(box) / "hooks.txt").exists()  # asked, nothing written


def test_turned_off_it_stays_off_and_says_why(box):
    hooks(box, {"off": ["hook-read-first", "hook-handoff"]})
    assert on(box)["hook-read-first"] is False and on(box)["hook-handoff"] is False
    why = {h["hook"]: h["why"] for h in hooks(box)["hooks"]}
    assert why["hook-read-first"] == "you turned it off"
    hooks(box, {"on": "hook-read-first"})
    assert on(box)["hook-read-first"] is True and on(box)["hook-handoff"] is False


def test_the_guard_of_the_key_is_never_off(box):
    got = hooks(box, {"off": ["hook-guard"]})
    assert got["state"] == "refused" and got["code"] == "hooks_refused"
    (runtime.state(box) / "hooks.txt").write_text("-hook-guard\n")  # by hand
    assert on(box)["hook-guard"] is True
    assert "hook-guard" in [n for n, _ in runtime.guards(box)]


def test_a_name_that_isnt_a_hook_or_both_ways_at_once_is_refused(box):
    assert hooks(box, {"off": ["no-such-hook"]})["code"] == "hooks_refused"
    got = hooks(box, {"on": ["hook-errors"], "off": ["hook-errors"]})
    assert got["code"] == "hooks_refused"
    assert not (runtime.state(box) / "hooks.txt").exists()


def test_a_guard_turned_off_isnt_asked(box):
    before = [n for n, _ in runtime.guards(box)]
    assert "hook-read-first" in before and "hook-leaks" in before
    hooks(box, {"off": ["hook-read-first", "hook-leaks"]})
    after = [n for n, _ in runtime.guards(box)]
    assert after == [n for n in before if n not in ("hook-read-first", "hook-leaks")]


def edit_unread(box, tmp_path):
    f = tmp_path / "never-read.txt"
    f.write_text("x\n")
    return {"hook_event_name": "PreToolUse", "tool_name": "Edit", "session_id": "s1",
            "cwd": str(tmp_path), "tool_input": {"file_path": str(f),
            "old_string": "x", "new_string": "y"}}  # fmt: skip


def test_an_edit_of_a_file_not_read_is_let_by_once_read_first_is_off(box, tmp_path):
    sent = edit_unread(box, tmp_path)
    assert runtime.call(box, "event", sent, door="guard")["state"] == "blocked"
    hooks(box, {"off": ["hook-read-first"]})
    assert runtime.call(box, "event", sent, door="guard")["state"] == "allowed"


def kinds(box):
    rows = (box / "record.jsonl").read_text().splitlines()
    return [json.loads(r).get("kind") for r in rows]


def test_a_hook_turned_off_writes_nothing_on_the_record(box, tmp_path):
    stop = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(tmp_path)}
    failed = {"hook_event_name": "PostToolUseFailure", "session_id": "s1",
              "cwd": str(tmp_path), "tool_name": "Bash",
              "tool_input": {"command": "false"}, "error": "Exit code 1"}  # fmt: skip
    hooks(box, {"off": ["hook-handoff", "hook-errors"]})
    n = len(kinds(box))
    assert runtime.call(box, "event", stop, door="guard")["state"] == "empty"
    assert runtime.call(box, "event", failed, door="guard")["state"] == "empty"
    assert len(kinds(box)) == n
    hooks(box, {"on": ["hook-handoff", "hook-errors"]})
    runtime.call(box, "event", stop, door="guard")
    runtime.call(box, "event", failed, door="guard")
    assert {"hook-handoff", "hook-errors"} <= set(kinds(box)[n:])


def test_prompt_context_off_asks_the_files_nothing(box):
    asked = "when does the first frost come"
    assert runtime.call(box, "context", asked, door="hook")["state"] != "off"
    n = len(kinds(box))
    hooks(box, {"off": ["prompt-context"]})
    assert runtime.call(box, "context", asked, door="hook") == {"state": "off"}
    assert len(kinds(box)) == n  # no bite


def test_a_model_has_no_switch(box):
    got = runtime.call(box, "hooks", {"off": ["hook-leaks"]}, door="mcp")
    assert got["state"] == "refused" and got["code"] == "no_verb"
    assert on(box)["hook-leaks"] is True


def hide(box, arg=None):
    return runtime.call(box, "hide", arg, door="pipe")


def test_the_person_adds_and_takes_off_what_a_shell_never_has(box, tmp_path):
    """hide.txt beside the record, by the person's own door: a path as they
    wrote it, their remarks kept, and hide-shell reads the same file."""
    f = runtime.state(box) / "hide.txt"
    assert hide(box) == {"state": "listed", "hidden": [], "runs": []}
    assert not f.exists()  # listing writes nothing
    f.write_text("# the other keys\n~/no-such-vault  # mine\n")
    taxes = tmp_path / "taxes"
    taxes.mkdir()
    got = hide(box, {"add": str(taxes)})
    assert got["hidden"] == [{"path": "~/no-such-vault", "there": "not there now"},
                             {"path": str(taxes), "there": "a folder"}]  # fmt: skip
    assert f.read_text() == f"# the other keys\n~/no-such-vault  # mine\n{taxes}\n"
    assert taxes.resolve() in runtime.hide_places(box)[0]
    assert hide(box, {"add": f"{taxes}/"})["state"] == "listed"  # there already
    assert f.read_text().count(str(taxes)) == 1
    assert runtime.call(box, "hooks", door="pipe")["hide"] == ["~/no-such-vault", str(taxes)]  # fmt: skip
    hide(box, {"remove": "~/no-such-vault"})
    assert f.read_text() == f"# the other keys\n{taxes}\n"
    runtime.call(box, "hooks", {"on": ["hide-shell"]}, door="pipe")
    assert hide(box, {"remove": str(taxes)}) == {
        "state": "listed", "hidden": [], "runs": ["hide-shell"]}  # fmt: skip


def test_a_path_that_cannot_be_hidden_is_refused_and_nothing_is_written(box, tmp_path):
    f = runtime.state(box) / "hide.txt"
    for arg in ({"add": "/"}, {"add": "~"}, {"add": str(Path.home().parent)},
                {"add": "taxes"}, {"add": ""}, {"add": "/a,b"}, {"add": "/a#b"},
                {"add": "/a\nb"}, {"add": ["/a"]}, {"remove": "/not/listed"},
                {"add": "/a", "remove": "/b"}):  # fmt: skip
        got = hide(box, arg)
        assert got["state"] == "refused" and got["code"] == "hide_refused", arg
    assert not f.exists()


def test_no_model_has_the_list_or_the_way_to_change_it(box, tmp_path):
    for arg in (None, {"add": str(tmp_path)}):
        got = runtime.call(box, "hide", arg, door="mcp")
        assert got["state"] == "refused", got
    assert not (runtime.state(box) / "hide.txt").exists()
