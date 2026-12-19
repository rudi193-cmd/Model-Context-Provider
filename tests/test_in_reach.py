"""A box laid inside a folder it reads, or its runtime folder beside it, is
refused: the kernel serves every file under a folder the box reads as the
person's own passage, so a model's note kept in the runtime's folder would
come back cited as theirs. Boxes here are throwaway: a kernel.json naming a
pile and nothing else; the runtime reads those settings and never a key."""

import json
from pathlib import Path

import pytest

import runtime
import set_up


def laid(box: Path, **settings) -> Path:
    box.mkdir(parents=True)
    (box / "kernel.json").write_text(json.dumps(settings))
    return box


def test_a_box_in_its_pile_is_refused_at_every_door_and_nothing_is_made(tmp_path):
    pile = tmp_path / "notes"
    box = laid(pile / "box", pile=str(pile), key=str(tmp_path / "no.key"))
    for door in ("pipe", "mcp", "page", "hook", "guard", "session"):
        got = runtime.call(box, "waiting", door=door)
        assert (got["state"], got["code"]) == ("refused", "runtime_in_reach"), door
        assert "beside" in got["why"] and got["say"] and got["next"]
    assert not (pile / "box.runtime").exists()
    with pytest.raises(runtime.InReach):
        runtime.state(box)
    assert not (pile / "box.runtime").exists()


def test_the_runtime_folder_alone_in_the_pile_is_refused(tmp_path):
    # the box lies outside, but is named by a link in the pile, so the
    # folder kept beside it as named would be in the pile
    pile = tmp_path / "notes"
    pile.mkdir()
    real = laid(tmp_path / "elsewhere" / "box", pile=str(pile))
    (pile / "box").symlink_to(real)
    why = runtime.in_reach(pile / "box")
    assert "its runtime folder" in why and "beside" in why
    with pytest.raises(runtime.InReach):
        runtime.state(pile / "box")
    assert runtime.in_reach(real) == ""


def test_a_source_counts_as_much_as_the_pile(tmp_path):
    src = tmp_path / "work"
    box = laid(
        src / "deep" / "box",
        pile=str(tmp_path / "pile"),
        sources={"work": str(src), "list": "@" + str(tmp_path / "list.txt")},
    )
    why = runtime.in_reach(box)
    assert str(src.resolve()) in why and "beside" in why


def test_beside_the_folder_works(tmp_path, monkeypatch):
    pile = tmp_path / "notes"
    pile.mkdir()
    box = laid(tmp_path / "box", pile=str(pile))
    assert runtime.in_reach(box) == ""
    d = runtime.state(box)
    assert d == box.parent / (box.name + ".runtime") and d.is_dir()
    # the same folder named by a symlink is still the folder
    link = tmp_path / "link"
    link.symlink_to(pile)
    assert runtime.in_reach(laid(pile / "box2", pile=str(link)))


def test_under_a_hidden_folder_in_the_pile_is_refused_as_the_kernel_refuses_it(
    tmp_path,
):
    # the kernel's walk skips a hidden folder, but Willow's init and bite
    # refuse a box inside a folder it reads all the same, hidden or not
    pile = tmp_path / "notes"
    for box in (
        laid(pile / ".willow" / "box", pile=str(pile)),
        laid(pile / "a" / ".hidden" / "box", pile=str(pile)),
    ):
        why = runtime.in_reach(box)
        assert "inside" in why and why.endswith("beside that folder, not in it"), box
        with pytest.raises(runtime.InReach):
            runtime.state(box)
        assert not (box.parent / (box.name + ".runtime")).exists()


def test_a_record_that_cannot_be_read_is_left_to_the_checks_that_say_so(tmp_path):
    box = tmp_path / "box"
    box.mkdir()
    assert runtime.in_reach(box) == ""
    (box / "kernel.json").write_text("not json")
    assert runtime.in_reach(box) == ""
    (box / "kernel.json").write_text("[]")
    assert runtime.in_reach(box) == ""


def test_set_up_refuses_it_too(tmp_path, capsys):
    pile = tmp_path / "notes"
    box = laid(pile / "box", pile=str(pile))
    assert set_up.main(["--box", str(box)]) == 2
    assert "Lay the box beside" in capsys.readouterr().err
    assert not (pile / "box.runtime").exists()
