"""The boxes the person set up to work from: listed by them beside their
record, said on Home ahead of the folders an assistant asked from, each a
project with its parts. And demo.py, which makes a demo person with theirs."""

import pytest

import demo
import runtime
import seal_page


@pytest.fixture(scope="module")
def teo(tmp_path_factory):
    to = tmp_path_factory.mktemp("teo") / "demo"
    listed = demo.demo(to, "teodora")
    return to, listed


def test_the_demo_person_is_made_with_her_boxes_and_her_list(teo):
    to, listed = teo
    assert (to / "life" / "work").is_dir() and (to / "box" / "kernel.json").is_file()
    assert len(listed) == 7 and all((b / "kernel.json").is_file() for b in listed)
    said = (runtime.state(to / "box") / "boxes.txt").read_text()
    assert (
        said.startswith("#") and str(to / "work" / "parts" / "clients" / "box") in said
    )


def test_the_demo_is_made_only_where_there_is_nothing(tmp_path):
    (tmp_path / "x").write_text("mine")
    with pytest.raises(SystemExit, match="isn't empty"):
        demo.demo(tmp_path, "teodora")
    with pytest.raises(SystemExit, match="no demo person"):
        demo.demo(tmp_path / "new", "nobody")


def test_each_box_is_said_with_its_project_parts_folders_and_files(teo):
    to, _ = teo
    got = runtime.call(to / "box", "boxes", door="page")
    assert got["state"] == "listed"
    by = {(b["project"], b["part"]): b for b in got["boxes"]}
    assert set(by) == {("work", ""), ("work", "clients"), ("work", "invoices"),
                       ("home", ""), ("family", ""), ("study", ""), ("recipes", "")}  # fmt: skip
    work = by[("work", "")]
    assert set(work["reads"]) == {"work", "email"} and work["files"] > 50
    assert work["waits"] == 0 and work["stacks"] == []
    names = [(b["project"], b["part"]) for b in got["boxes"]]
    assert names.index(("work", "")) < names.index(
        ("work", "clients")
    )  # its own box first


def test_the_list_is_the_persons_and_a_model_has_no_verb_for_it(teo, tmp_path):
    to, listed = teo
    for door in ("mcp", "hook", "guard", "nobody"):
        assert runtime.call(to / "box", "boxes", door=door)["code"] == "no_verb"
    f = runtime.state(to / "box") / "boxes.txt"
    was = f.read_text()
    try:  # a note, a box that isn't there, a folder that isn't a box, one twice
        f.write_text(f"# mine\n{listed[0]}  # the work box\n{tmp_path / 'gone'}\n"
                     f"{tmp_path}\nrelative/box\n{listed[0]}\n")  # fmt: skip
        assert runtime.person_boxes(to / "box") == [listed[0]]
    finally:
        f.write_text(was)


def test_home_puts_her_boxes_on_the_orbit_ahead_of_folders_and_a_box_opens(teo):
    to, _ = teo
    html = seal_page.page(to / "box", "tok")
    assert 'class="project box" data-box="work"' in html
    assert 'data-parts="clients:10|invoices:' in html and 'href="/box?p=work"' in html
    page = seal_page.box_page(to / "box", "tok", "work")
    assert "2 parts" in page and "A part of work" in page and "clients" in page
    assert "No stack beside it yet" in page
    assert "isn’t one of your boxes" in seal_page.box_page(to / "box", "tok", "nope")


def test_without_a_list_home_is_as_it_was(box):
    assert runtime.call(box, "boxes", door="page") == {"state": "empty", "boxes": []}
    assert 'class="project box"' not in seal_page.page(box, "tok")
