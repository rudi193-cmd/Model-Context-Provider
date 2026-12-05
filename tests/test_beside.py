"""Asked beside each other (mockup 10: "drop a card on another ... asks them
beside, the 0 said as the answer, no model asked"): one question of the
person's own, asked of their record and of their boxes, each answer apart,
a place that holds nothing said as 0. The person's alone: a model's door has
no verb for it, and nothing is sent."""

import json
import threading
import urllib.parse

import pytest
from test_box_grant import theirs  # noqa: F401  (a fixture: their boxes)
from test_seal_page import Browser

import runtime
import seal_page

FROST = "when does the first frost come"


@pytest.fixture
def browser(box):
    server, link = seal_page.serve(box)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Browser(server, link)
    server.shutdown()
    server.server_close()


def beside(box, question, *places, door="page"):
    return runtime.call(box, "beside", {"question": question, "boxes": list(places)},
                        door=door)  # fmt: skip


def test_one_question_is_asked_of_each_place_and_kept_apart(box, theirs):  # noqa: F811
    got = beside(box, FROST, "@", "garden", "kitchen")
    assert got["state"] == "populated" and got["question"] == FROST
    by = {p["place"]: p for p in got["beside"]}
    assert [p["place"] for p in got["beside"]] == ["@", "garden", "kitchen"]
    assert by["garden"]["found"] >= 1
    assert any("late October" in s["text"] for s in by["garden"]["passages"])
    assert by["kitchen"] == {
        "place": "kitchen",
        "passages": [],
        "found": 0,
    }  # the 0, said
    # kept apart: each place's passages are from its own files alone
    assert {s["where"] for s in by["garden"]["passages"]} == {"notes/notes.md:1"}
    assert "notes/notes.md:1" not in {s["where"] for s in by["@"]["passages"]}
    # nothing written beside their boxes, nothing in the record of what left
    assert not (theirs["garden"].parent / "box.runtime").exists()
    # each passage of theirs says what of the question it lacks, all the same
    assert all(isinstance(s.get("lacks"), list) for s in by["garden"]["passages"])
    assert runtime.shared(box)["state"] == "empty"


def test_places_without_a_question_wait_for_one_and_a_wrong_name_is_refused(
    box,
    theirs,  # noqa: F811
):
    got = beside(box, "", "garden", "garden/seeds")
    assert got["state"] == "asking" and [p["place"] for p in got["beside"]] == [
        "garden",
        "garden/seeds",
    ]
    assert beside(box, FROST, "garden", "attic")["code"] == "no_such_box"
    assert beside(box, FROST)["code"] == "nothing_beside"
    assert (
        beside(box, FROST, "@", "garden", "garden/seeds", "kitchen", "x")["code"]
        == "nothing_beside"
    )


def test_a_model_has_no_verb_for_it(box, theirs):  # noqa: F811
    for door in ("mcp", "hook", "guard"):
        assert beside(box, FROST, "@", "garden", door=door)["code"] == "no_verb"


def test_the_page_answers_it_as_a_card_and_without_the_script_as_a_page(
    box,
    theirs,  # noqa: F811
    browser,
):
    browser.open()
    q = urllib.parse.urlencode(
        [("q", FROST), ("b", "@"), ("b", "garden"), ("b", "kitchen")]
    )
    got, text = browser.ask("GET", f"/beside?{q}", X_Want="json")
    assert got.status == 200
    card = json.loads(text)["html"]
    assert card.startswith('<section class="card beside"')
    assert 'data-places="@|garden|kitchen"' in card
    assert "Your files" in card and "Your box garden" in card and "late October" in card
    assert "Nothing here · 0" in card and "no model" in card
    got, text = browser.ask("GET", f"/beside?{q}")
    assert (
        got.status == 200
        and "<title>Beside each other" in text
        and "late October" in text
    )
    # two boxes and no question yet: a box to ask them, carrying both
    q = urllib.parse.urlencode([("q", ""), ("b", "garden"), ("b", "kitchen")])
    card = json.loads(browser.ask("GET", f"/beside?{q}", X_Want="json")[1])["html"]
    assert "Ask these beside each other" in card
    assert '<input type="hidden" name="b" value="garden">' in card
    # never without the page's link
    browser.cookie = ""
    assert browser.ask("GET", f"/beside?{q}")[0].status == 403


def test_the_script_has_the_gesture(box):
    js = seal_page.APP_JS
    for part in (
        "function besideDrop",
        "function askBeside",
        '"/beside?q="',
        "besideask",
    ):
        assert part in js, part
