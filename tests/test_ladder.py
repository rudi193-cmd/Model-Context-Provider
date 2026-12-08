"""The ladder, on the person's yeses: asked once, answered; twice, noticed;
three times, offered a yes from now on for that folder. Offering is all the
runtime does: the yes is still the person's seal, Stop ends it, and the
box's stacks changing asks again (the owner's ruling, 2026-12-01)."""

import json

from test_leave import seal

from conftest import facts
import runtime
import seal_page

FROST = "when does the first frost come"


def call(box, verb, arg=None, where="/work/a", session="s1", door="mcp"):
    return runtime.call(box, verb, arg, door=door, where=where, session=session)


def yes(box, session, where="/work/a"):
    """A session asks here and the person says yes to it alone."""
    got = call(box, "grant", where=where, session=session)
    assert got["state"] == "waiting", got
    seal(box, got["seal"])
    return got


def test_the_third_asking_after_two_yeses_is_offered_from_now_on(box):
    first = yes(box, "s1")
    assert "offer" not in first
    second = yes(box, "s2")
    assert "offer" not in second  # twice: noticed, on the card, not offered
    third = call(box, "grant", session="s3")
    assert third["state"] == "waiting" and third["offer"].startswith("proposal:")
    assert call(box, "grant", session="s3")["offer"] == third["offer"]  # once
    owed = {w["seal"]: w for w in runtime.waiting(box)["waiting"]}
    assert owed[third["offer"]]["path"].startswith("grants/standing-")
    assert "for: /work/a" in owed[third["offer"]]["words"]


def test_a_decline_is_never_counted_and_another_folder_is_its_own(box):
    yes(box, "s1")
    no = call(box, "grant", session="s2")
    run = runtime.willow("kernel.py", "decline", "--box", str(box), no["seal"])
    assert run.returncode == 0, run.stderr
    yes(box, "s3", where="/work/b")
    assert runtime.yeses(box, "/work/a") == 1
    assert "offer" not in call(box, "grant", session="s4")


def test_a_yes_from_now_on_lets_the_next_session_in_without_asking(box):
    yes(box, "s1")
    yes(box, "s2")
    third = call(box, "grant", session="s3")
    seal(box, third["offer"])
    seal(box, third["seal"])
    assert call(box, "context", FROST, session="s3")["state"] == "left"
    n = len(runtime.waiting(box).get("waiting", []))
    got = call(box, "grant", session="s4")
    assert got == {"state": "granted", "grant": got["grant"], "for": "/work/a",
                   "standing": True}  # fmt: skip
    assert len(runtime.waiting(box).get("waiting", [])) == n  # nothing proposed
    assert call(box, "context", FROST, session="s4")["state"] == "left"
    # a session start says it was let in
    start = {"hook_event_name": "SessionStart", "session_id": "s5", "cwd": "/work/a"}
    assert "has let this session read" in runtime.call(box, "event", start, door="guard")["says"]  # fmt: skip
    # another folder is still asked
    assert call(box, "grant", where="/work/b", session="s6")["state"] == "waiting"


def test_stop_ends_it_for_every_session_and_the_next_is_asked(box):
    yes(box, "s1")
    yes(box, "s2")
    third = call(box, "grant", session="s3")
    seal(box, third["offer"])
    call(box, "grant", session="s4")
    assert runtime.call(box, "stop", third["offer"], door="pipe")["state"] == "stopped"
    assert facts(call(box, "context", FROST, session="s4")) == {"state": "populated"}
    again = call(box, "grant", session="s5")
    assert again["state"] == "waiting" and "offer" not in again  # three more first
    listed = runtime.call(box, "grants", door="pipe")["from_now_on"]
    assert [s["stands"] for s in listed] == ["stopped"]


def test_a_changed_stack_asks_again(box):
    (box.parent / "stack.md").write_text("# a stack\n- markdown -- --from notes\n")
    yes(box, "s1")
    yes(box, "s2")
    third = call(box, "grant", session="s3")
    seal(box, third["offer"])
    assert call(box, "grant", session="s4")["state"] == "granted"
    (box.parent / "stack.md").write_text("# a stack\n- markdown -- --from elsewhere\n")
    assert facts(call(box, "context", FROST, session="s4")) == {"state": "populated"}
    again = call(box, "grant", session="s5")
    # a yes the person gave, ended by the stack and not by them: offered at once
    assert again["state"] == "waiting" and again["offer"] != third["offer"]
    old, new = runtime.call(box, "grants", door="pipe")["from_now_on"]
    assert old["stands"] == "asks again: its stacks changed"
    assert new["stands"] == "waiting on your seal"


def test_a_yes_from_now_on_written_beside_the_box_lets_no_one_in(box):
    f = runtime.state(box) / "standing.json"
    stack = runtime.stack_print(box)
    f.write_text(json.dumps({"abc": {"seal": "proposal:" + "0" * 64, "for": "/work/a",
                                     "stack": stack, "after": 2}}))  # fmt: skip
    assert call(box, "grant")["state"] == "waiting"
    assert facts(call(box, "context", FROST)) == {"state": "populated"}


def test_the_seal_page_offers_it_on_the_sessions_card_and_one_click_seals_both(box):
    yes(box, "s1")
    yes(box, "s2")
    third = call(box, "grant", session="s3")
    waits = runtime.waiting(box)["waiting"]
    shown = seal_page.folded(box, waits)
    assert [w["seal"] for w in shown] == [third["seal"]]  # the offer is on its card
    html = seal_page.card(box, "tok", shown[0])
    assert "You’ve allowed this project 2 times before" in html
    assert "Sign: from now on" in html and "Sign: let this session read" in html
    got = seal_page.decide(box, "seal_standing", third["seal"])
    assert got["state"] == "sealed", got
    assert runtime.waiting(box)["state"] == "empty"
    assert call(box, "grant", session="s4")["state"] == "granted"
    call(box, "grant", session="s5")
    card = seal_page.reading_card(box, "tok")
    # one row for the project, its sessions counted in it, and one Stop for all
    # (s1 to s3 hold yeses of their own, each still listed with its own Stop)
    assert card.count('class="ever"') == 1 and "Signed from now on" in card
    assert "2 sessions reading now" in card and card.count(">Stop from now on") == 1
    assert card.count("<li") == 4 and card.index('class="ever"') < card.index(
        "<li data"
    )


def test_the_offer_left_waiting_is_its_own_card_once_the_session_is_answered(box):
    yes(box, "s1")
    yes(box, "s2")
    third = call(box, "grant", session="s3")
    seal(box, third["seal"])  # allowed for this session alone
    (w,) = seal_page.folded(box, runtime.waiting(box)["waiting"])
    assert w["seal"] == third["offer"] and seal_page.kind_of(w) == "standing"
    html = seal_page.card(box, "tok", w)
    assert "A project you keep allowing" in html and "Sign: from now on" in html
    assert "seal_standing" not in html
