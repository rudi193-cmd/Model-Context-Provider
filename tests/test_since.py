"""Since you last looked: the desk over every box the person listed, said
only where something happened, read by code and written in no box; their
word that they have looked keeps where things stand beside their record."""

import json

import pytest

import demo
import runtime
import seal_page


@pytest.fixture
def teo(tmp_path):
    to = tmp_path / "demo"
    listed = demo.demo(to, "teodora")
    return to / "box", listed


def records(listed):
    return {b: (b / "record.jsonl").read_bytes() if (b / "record.jsonl").exists() else b""
            for b in listed}  # fmt: skip


def test_first_look_says_each_box_and_writes_in_none(teo):
    box, listed = teo
    before = records(listed)
    got = runtime.call(box, "since", door="page")
    assert got["state"] == "listed" and got["looked"] is None
    assert {b["box"] for b in got["boxes"]} == {str(b) for b in listed}
    assert all(b["first"] and b["news"] is not None for b in got["boxes"])
    assert records(listed) == before  # nothing written in any box


def test_after_looking_only_what_came_after_is_said(teo):
    box, listed = teo
    seen = runtime.call(box, "since_seen", door="page")
    assert seen["state"] == "seen" and seen["boxes"] == len(listed)
    kept = json.loads((runtime.state(box) / runtime.SINCE_AT).read_text())
    assert set(kept["boxes"]) == {str(b) for b in listed}
    got = runtime.call(box, "since", door="page")
    assert not any(
        b["first"] or b["new"] or b["edited"] or b["gone"] for b in got["boxes"]
    )
    work = listed[0]
    folder = next(
        iter(json.loads((work / "kernel.json").read_text())["sources"].values())
    )
    (runtime.Path(folder) / "a new note.md").write_text("call the landlord\n")
    got = {b["box"]: b for b in runtime.call(box, "since", door="page")["boxes"]}
    assert got[str(work)]["new"] == 1 and got[str(work)]["news"]
    assert sum(b["new"] for b in got.values()) == 1


def test_a_model_has_no_verb_for_the_desk(teo):
    box, _ = teo
    for door in ("mcp", "hook", "guard", "nobody"):
        for verb in ("since", "since_seen"):
            assert runtime.call(box, verb, door=door)["code"] == "no_verb"


def test_the_card_names_boxes_with_news_and_counts_the_quiet(teo):
    box, listed = teo
    runtime.call(box, "since_seen", door="page")
    folder = next(
        iter(json.loads((listed[0] / "kernel.json").read_text())["sources"].values())
    )
    (runtime.Path(folder) / "new.md").write_text("x\n")
    html = seal_page.since_card(box, "tok")
    assert "1 file new" in html and "I’ve looked" in html
    assert "other box" in html
    assert 'data-load="/since"' in seal_page.page(box, "tok")


def test_the_page_acts_on_their_look(teo):
    box, _ = teo
    assert seal_page.decide(box, "since_seen", "all")["state"] == "seen"


def test_without_a_list_there_is_no_desk(box):
    assert runtime.call(box, "since", door="page") == {"state": "empty", "boxes": []}
    assert seal_page.since_card(box, "tok") == ""
    assert 'data-load="/since"' not in seal_page.page(box, "tok")


def test_a_box_nothing_changed_in_is_not_read_again(teo, monkeypatch):
    box, listed = teo
    runtime.call(box, "since", door="page")
    ran = []
    was = runtime.report_lines
    monkeypatch.setattr(
        runtime, "report_lines", lambda b, n: ran.append(b) or was(b, n)
    )
    runtime.call(box, "since", door="page")
    assert ran == []  # every box as it was: its reports kept
    folder = next(
        iter(json.loads((listed[0] / "kernel.json").read_text())["sources"].values())
    )
    (runtime.Path(folder) / "later.md").write_text("pay rent 2099-01-01\n")
    runtime.call(box, "since", door="page")
    assert set(ran) == {listed[0]}  # only the box that changed is read again
