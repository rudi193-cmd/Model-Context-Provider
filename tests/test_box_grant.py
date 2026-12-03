"""An assistant asking for one of the person's own boxes, the way it asks
for a folder: by the box's name, once a session, sealed by the person; let
in, it reads that box alone. The ladder counts the yeses per box, and a box's
own stacks changing asks again (the owner's ruling, 2026-12-01: "the boxes
are more important than the repos ... the agent should ask for permission
the same way")."""

import json

import pytest
from test_leave import seal

from conftest import facts
import runtime
import seal_page

FROST = "when does the first frost come"


@pytest.fixture
def theirs(box, tmp_path):
    """Two boxes of the person's, listed beside their record: garden (with a
    part, garden/seeds) and kitchen, each made by the kernel's own init."""
    made = {}
    for where, words in (("garden/box", "The first frost comes in late October, "
                                        "so the dahlias are lifted before it."),
                         ("garden/parts/seeds/box", "Seeds are sown in March."),
                         ("kitchen/box", "Bread is baked on Sundays.")):  # fmt: skip
        src = tmp_path / "files" / where.replace("/", "-")
        src.mkdir(parents=True)
        (src / "notes.md").write_text(words + "\n")
        b = tmp_path / "theirs" / where
        b.parent.mkdir(parents=True, exist_ok=True)
        run = runtime.willow("kernel.py", "init", "--box", str(b), "--key",
                             str(box.parent / "test.key"), "--from", f"notes={src}")  # fmt: skip
        assert run.returncode == 0, run.stderr
        made[runtime.box_name(b)] = b
    (runtime.state(box) / "boxes.txt").write_text(
        "".join(f"{b}\n" for b in made.values())
    )
    return made


def call(box, verb, arg=None, session="s1", where="/work/a"):
    return runtime.call(box, verb, arg, door="mcp", where=where, session=session)


def tool(at, name, session="s1", **given):
    return runtime.call(at, "tool", {"name": name, "arguments": given}, door="mcp",
                        where="/work/a", session=session)  # fmt: skip


def test_a_box_is_asked_for_by_its_name_and_read_once_the_person_says_yes(box, theirs):
    got = tool(box, "grant", box="garden")
    assert got["state"] == "waiting" and got["seal"].startswith("proposal:")
    owed = {w["seal"]: w for w in runtime.waiting(box)["waiting"]}
    assert f"for: box:{theirs['garden']}" in owed[got["seal"]]["words"]
    assert "your box garden" in owed[got["seal"]]["claim"]
    # waiting, its box gives nothing; the folder isn't let in by it either
    assert tool(box, "context", question=FROST, box="garden")["code"] == "no_grant"
    seal(box, got["seal"])
    assert tool(box, "grant", box="garden")["state"] == "granted"
    read = tool(box, "context", question=FROST, box="garden")
    assert read["state"] == "left" and "late October" in read["page"]
    assert not runtime.granted(box, "/work/a", "s1")  # the folder is its own
    # another box, and the box's own part, are asked for on their own
    assert tool(box, "context", question="bread", box="kitchen")["code"] == "no_grant"
    assert (
        tool(box, "context", question="sown", box="garden/seeds")["code"] == "no_grant"
    )
    # and the session's next one, or another session, asks again
    assert (
        tool(box, "context", question=FROST, box="garden", session="s2")["code"]
        == "no_grant"
    )


def test_only_a_box_the_person_listed_is_one_and_its_names_stay_on_the_machine(
    box, theirs
):
    # the line is the machine's edge: by default a model is never told the
    # names of their boxes, not even in a refusal
    got = tool(box, "grant", box="attic")
    assert got["code"] == "no_such_box" and "ask the person" in got["why"]
    text = json.dumps(got)
    assert not any(n in text for n in ("garden", "seeds", "kitchen"))
    assert not any(n in json.dumps(tool(box, "context", question=FROST, box="attic"))
                   for n in ("garden", "kitchen"))  # fmt: skip
    # where the person says the model is on this machine, it is told them
    (runtime.state(box) / "model-here").write_text("")
    assert "garden, garden/seeds, kitchen" in tool(box, "grant", box="attic")["why"]
    (runtime.state(box) / "model-here").unlink()
    for named in (str(theirs["garden"]), "../garden", "garden/../kitchen"):
        assert tool(box, "grant", box=named)["code"] == "no_such_box"
    # nothing is written beside their box: its index is kept beside this one
    seal(box, tool(box, "grant", box="kitchen")["seal"])
    assert tool(box, "context", question="bread", box="kitchen")["state"] == "left"
    assert not (theirs["kitchen"].parent / "box.runtime").exists()


def test_only_the_person_says_the_model_is_here_never_a_models_tool(box, theirs):
    at = runtime.state(box) / "model-here"
    for name, given in (("Write", {"file_path": str(at), "content": ""}),
                        ("Bash", {"command": f"touch {at}"})):  # fmt: skip
        ev = {"hook_event_name": "PreToolUse", "session_id": "s1", "cwd": "/work/a",
              "tool_name": name, "tool_input": given}  # fmt: skip
        assert runtime.call(box, "event", ev, door="guard")["state"] == "blocked"
    assert not runtime.model_here(box)


def test_without_a_box_grant_and_context_are_as_they_were(box, theirs):
    got = tool(box, "grant")
    assert got["state"] == "waiting"
    assert "for: /work/a" in {w["seal"]: w for w in runtime.waiting(box)["waiting"]}[got["seal"]]["words"]  # fmt: skip
    assert facts(tool(box, "context", question=FROST)) in ({"state": "populated"}, {"state": "empty"})  # fmt: skip


def test_the_ladder_counts_a_box_and_its_own_stack_asks_again(box, theirs):
    key = runtime.BOX_KEY + str(theirs["garden"])
    for s in ("s1", "s2"):
        seal(box, tool(box, "grant", session=s, box="garden")["seal"])
    assert runtime.yeses(box, key) == 2 and runtime.yeses(box, "/work/a") == 0
    third = tool(box, "grant", session="s3", box="garden")
    assert third["offer"].startswith("proposal:")
    owed = {w["seal"]: w for w in runtime.waiting(box)["waiting"]}
    assert (
        "every session may read from your box garden" in owed[third["offer"]]["claim"]
    )
    seal(box, third["offer"])
    got = tool(box, "grant", session="s4", box="garden")
    assert got["state"] == "granted" and got["standing"] is True
    assert (
        tool(box, "context", question=FROST, box="garden", session="s4")["state"]
        == "left"
    )
    # a stack beside the Provider's box doesn't touch it; one beside theirs asks again
    (box.parent / "other.md").write_text("a stack of the Provider's\n")
    assert tool(box, "grant", session="s5", box="garden")["state"] == "granted"
    (theirs["garden"].parent / "garden.md").write_text("a stack of theirs\n")
    assert tool(box, "grant", session="s6", box="garden")["state"] == "waiting"


def test_what_left_says_which_box(box, theirs):
    got = tool(box, "grant", box="garden")
    assert got["box"] == "garden"
    seal(box, got["seal"])
    assert tool(box, "context", question=FROST, box="garden")["box"] == "garden"
    assert "box" not in tool(box, "grant", box="attic")  # not one of theirs
    lines = "\n".join(runtime.shared(box)["lines"])
    assert "asked to read your box garden in this session, waiting on your yes" in lines
    assert "what your box garden holds on its question" in lines
    assert "attic" not in lines


def test_the_page_says_a_box_as_theirs_and_lights_it_while_it_is_read(box, theirs):
    got = tool(box, "grant", box="garden")
    html = seal_page.page(box, "tok")
    assert "one of your boxes" in html and "your box garden" in html
    seal(box, got["seal"])
    html = seal_page.page(box, "tok")
    assert 'class="project box lit" data-box="garden"' in html
    assert 'class="project box" data-box="kitchen"' in html
    assert "An assistant session reading this box" in html
    assert 'data-folder="box:' not in html.split('class="orbit"')[1].split("</ul>")[0]
