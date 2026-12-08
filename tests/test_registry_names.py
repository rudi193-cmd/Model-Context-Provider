"""Who sent a package, by an organisation's registry. osier checks the
registrar's signed registry and keeps what it found beside the box
(registry-names.json); the Provider reads it, never writes or checks it,
and says who signed each layer by it, beside the names the person gave."""

import json

from test_leave import seal
from test_share import SAID, mine, model, pipe, walt  # noqa: F401  (fixtures)

import runtime


def kept(box, keys, holds=True, rows=None, org="Acme", **more):
    """What osier's registry.py check --names writes, beside the box."""
    doc = {"holds": holds, "registrar": "f" * 64, "rows": rows or len(keys) + 1,
           "keys": keys if holds else {}, **more}  # fmt: skip
    if holds:
        doc.update(org=org, tip="0" * 64)
    (runtime.state(box) / runtime.REGISTRY_NAMES).write_text(json.dumps(doc))


def row(name, n, ended=None, how="", why=""):
    return {"name": name, "row": n, "ended": ended, "how": how, "why": why}


def received(box, mine, walt):  # noqa: F811
    """Walt's box, given a package from this one and a session let in."""
    sent = pipe(
        box, "share_send", {"answers": mine[1], "for": "Walt", "note": "As asked"}
    )
    theirs = walt[0]
    assert pipe(theirs, "share_receive", sent["file"])["verdict"] == "good"
    seal(theirs, model(theirs, "grant")["seal"])
    return theirs


def test_with_no_registry_nothing_is_said_of_one(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    got = model(theirs, "share_received")
    assert "registry" not in got and "registered" not in got["packages"][0]["layers"][0]


def test_a_sender_the_person_never_named_is_named_by_the_registry(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    kept(theirs, {mine[0]: row("Ines", 1), "a" * 64: row("Bo", 2)})
    got = model(theirs, "share_received")
    (layer,) = got["packages"][0]["layers"]
    assert layer["from"] == mine[0][:12]  # the person named no one
    assert layer["registered"] == "Ines, by Acme's registry (row 1)"
    assert got["registry"] == {
        "holds": True, "said": "Acme's registry as osier last checked it, at 3 rows"}  # fmt: skip
    # and Willow's own words, on the person's door, say it by that name
    sent = pipe(box, "share_send", {"answers": mine[1], "for": "Walt", "note": "2"})
    said = pipe(theirs, "share_receive", sent["file"])["said"]
    assert f"Ines, by Acme's registry ({mine[0][:12]}…)" in said


def test_a_party_outside_the_organisation_is_said_to_be(box, mine, walt):  # noqa: F811
    """osier's registry binds a supplier or a bank `--outside`: said as its
    `who` says it, so they read as who they are, never as staff."""
    theirs = received(box, mine, walt)
    kept(theirs, {mine[0]: {**row("Birchwood", 4), "outside": "  supplier "}})
    got = model(theirs, "share_received")
    (layer,) = got["packages"][0]["layers"]
    assert (
        layer["registered"]
        == "Birchwood, outside (supplier), by Acme's registry (row 4)"
    )
    sent = pipe(box, "share_send", {"answers": mine[1], "for": "Walt", "note": "2"})
    said = pipe(theirs, "share_receive", sent["file"])["said"]
    assert (
        f"Birchwood, outside (supplier), by Acme's registry ({mine[0][:12]}…)" in said
    )
    # a row without it says nothing of it, and an empty one is none
    kept(theirs, {mine[0]: {**row("Birchwood", 4), "outside": " "}})
    got = model(theirs, "share_received")
    assert (
        got["packages"][0]["layers"][0]["registered"]
        == "Birchwood, by Acme's registry (row 4)"
    )


def test_a_name_the_person_gave_stands_beside_the_registrys(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    pipe(theirs, "share_person", {"name": "Ines O", "key": mine[0]})
    kept(theirs, {mine[0]: row("Ines Ortega", 1)})
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["from"] == "Ines O" and layer["registered"].startswith("Ines Ortega,")


def test_a_revoked_key_is_said_revoked_and_a_stranger_is_no_one(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    kept(theirs, {mine[0]: row("Ines", 1, ended=3, how="revoked", why="left the firm")},
         rows=4)  # fmt: skip
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["registered"] == (
        "Ines, by Acme's registry (row 1); but revoked at row 3: left the firm"
    )
    kept(theirs, {"a" * 64: row("Bo", 1)})
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["registered"] == "no one Acme's registry names"


def test_a_rotated_key_is_followed_back_to_the_one_registered(box, mine, walt):  # noqa: F811
    first = mine[0]
    pipe(
        box, "share_send", {"answers": mine[1], "for": "Walt"}
    )  # a rotation needs a send
    assert pipe(box, "share_rotate")["state"] == "rotated"
    theirs = received(box, mine, walt)
    kept(theirs, {first: row("Ines", 1)})
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["from"] != first[:12]
    assert layer["registered"] == (
        "Ines, by Acme's registry (row 1, by a signed rotation from that key)"
    )
    kept(theirs, {first: row("Ines", 1), layer_key(theirs): row("Mallory", 2)})
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["registered"].startswith("not one person")


def layer_key(box):
    (f,) = (runtime.state(box) / "packages" / "in").iterdir()
    return json.loads(f.read_text())["from"]


def test_a_registry_that_doesnt_hold_names_no_one_and_says_why(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    kept(theirs, {}, holds=False, rows=3, why="cut short: 3 rows, where 5 were seen")
    got = model(theirs, "share_received")
    assert "registered" not in got["packages"][0]["layers"][0]
    assert got["registry"]["holds"] is False
    assert "doesn't hold (cut short" in got["registry"]["said"]


def test_a_registry_grown_since_osier_checked_it_is_said_so(box, mine, walt, tmp_path):  # noqa: F811
    theirs = received(box, mine, walt)
    kept(theirs, {mine[0]: row("Ines", 1)}, rows=2)
    reg = tmp_path / "registry.jsonl"
    reg.write_text("{}\n{}\n{}\n")
    (runtime.state(theirs) / "install.json").write_text(
        json.dumps({"registry": str(reg)})
    )
    said = model(theirs, "share_received")["registry"]["said"]
    assert "it has 3 rows now, so it may say otherwise" in said


def test_a_name_the_person_withholds_is_withheld_from_the_registry_too(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    kept(theirs, {mine[0]: row("Ines", 1)})
    (runtime.state(theirs) / "names.txt").write_text("Ines\n")
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["registered"] == "[withheld: name], by Acme's registry (row 1)"


def test_a_file_that_isnt_osiers_is_read_as_no_registry(box, mine, walt):  # noqa: F811
    theirs = received(box, mine, walt)
    f = runtime.state(theirs) / runtime.REGISTRY_NAMES
    for bad in ("not json", "[]", '{"holds": "yes", "rows": 1, "keys": {}}'):
        f.write_text(bad)
        assert "registry" not in model(theirs, "share_received")
    kept(theirs, {"short": row("Eve", 1), mine[0]: {"name": 7, "row": 1}})
    (layer,) = model(theirs, "share_received")["packages"][0]["layers"]
    assert layer["registered"] == "no one Acme's registry names"  # neither row read
