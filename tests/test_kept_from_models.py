"""A narrator's grant may keep their words from models (Willow's
consent-register, `--not-to`): osier keeps which of a box's files beside it
(held-from.json), and whatever asks the Provider is an assistant, maybe a
cloud model's, so it is never served them. The person's own page is."""

import json

import runtime

ADA = "brought-in/notes-narrators/ada/first.md.txt"
Q = "rode to Moab in the rain"


def narrated(box):
    f = box.parent / "pile" / ADA
    f.parent.mkdir(parents=True)
    f.write_text("We rode to Moab in the rain, Ada said.\n")


def held_from(box, text: str) -> None:
    d = box.parent / (box.name + ".runtime")
    d.mkdir(exist_ok=True)
    (d / "held-from.json").write_text(text)


def wheres(got: dict) -> list[str]:
    return [s["where"].rsplit(":", 1)[0] for s in got.get("served", [])]


def test_no_list_and_every_passage_is_served(box):
    narrated(box)
    got = runtime.read(box, Q)
    assert wheres(got) == [ADA] and "kept_from_models" not in got


def test_a_file_a_grant_keeps_from_models_is_never_served_to_one(box):
    narrated(box)
    for reach in ("cloud", "assistants"):
        held_from(box, json.dumps({"files": {ADA: reach}}))
        got = runtime.read(box, Q)
        assert wheres(got) == [] and got["kept_from_models"] == 1, reach
        kept = json.loads((box.parent / "box.runtime" / "last-read.json").read_text())
        assert kept == [], "a model's propose can't cite it either"
    own = runtime.ask_own(box, Q)
    assert [p["text"] for p in own["passages"]] == [
        "We rode to Moab in the rain, Ada said."
    ], "the person's own page shows their own files"


def test_a_list_that_cant_be_read_keeps_every_narrators_file(box):
    narrated(box)
    for text in ("{not json", '{"files": {"x": "radio"}}', '{"files": []}'):
        held_from(box, text)
        got = runtime.read(box, Q)
        assert wheres(got) == [] and got["kept_from_models"] == 1, text
    got = runtime.read(box, "when does the first frost come")
    assert wheres(got) == ["garden.md"], "the rest of the box is served"
