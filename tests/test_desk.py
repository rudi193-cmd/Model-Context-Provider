"""The person's file browser and desk: their home folder listed by name and
size, a file, a folder or a box brought onto the desk by where it lives,
opened, changed, asked and put away again. Nothing outside their home, and
nothing of it a model's."""

import json
import re
import threading
import urllib.parse

import pytest
from test_seal_page import Browser

import runtime
import seal_page


@pytest.fixture
def home(box, monkeypatch):
    """The person's home: the folder the box was made in, with a project of
    notes, a hidden file, and the box itself."""
    h = box.parent
    monkeypatch.setenv("HOME", str(h))
    work = h / "work"
    (work / "plans").mkdir(parents=True, exist_ok=True)
    (work / "plans" / "garden.md").write_text(
        "# Garden\n\n## Beds\n\nRaise the tomato beds in March.\n"
    )
    (work / "todo.txt").write_text("call the plumber\nbuy tomato stakes\n")
    (h / ".hidden").write_text("not shown\n")
    return h


@pytest.fixture
def browser(box):
    server, link = seal_page.serve(box)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Browser(server, link)
    server.shutdown()
    server.server_close()


def call(box, verb, arg=None, door="page"):
    return runtime.call(box, verb, arg, door=door)


def test_the_browser_lists_a_folder_of_home_by_name_only(box, home):
    got = call(box, "files", "~")
    names = [f["name"] for f in got["files"]]
    assert got["state"] == "listed" and "work" in names and ".hidden" not in names
    assert next(f for f in got["files"] if f["name"] == box.name)["box"] is True
    assert ".hidden" in [
        f["name"] for f in call(box, "files", {"dir": "~", "hidden": True})["files"]
    ]
    assert call(box, "files", str(home / "work"))["up"] == str(home.resolve())


@pytest.mark.parametrize("where", ["/", "/etc", "~/../..", "~/nothing-here"])
def test_nothing_outside_home_is_listed_or_brought_in(box, home, where):
    assert call(box, "files", where)["code"] == "no_folder"
    assert call(box, "desk_add", where)["code"] == "no_folder"


@pytest.mark.parametrize("door", ["mcp", "hook", "guard"])
def test_no_model_or_host_door_has_the_browser_or_the_desk(box, home, door):
    call(box, "desk_add", str(home / "work"))
    for verb, arg in (("files", "~"), ("desk", None), ("desk_add", "~"),
                      ("desk_drop", str(home / "work")),
                      ("desk_ask", {"path": str(home / "work"), "question": "tomato"}),
                      ("source", {"desk": str(home / "work" / "todo.txt")})):  # fmt: skip
        assert call(box, verb, arg, door=door)["state"] == "refused", verb
    assert len(call(box, "desk")["desk"]) == 1


def test_brought_in_by_where_it_lives_and_put_away_untouched(box, home):
    assert call(box, "desk_add", str(home / "work"))["state"] == "on_desk"
    assert call(box, "desk_add", str(home / "work" / "todo.txt"))["state"] == "on_desk"
    assert call(box, "desk_add", str(box))["state"] == "on_desk"
    desk = call(box, "desk")["desk"]
    assert [d["kind"] for d in desk] == ["box", "file", "folder"]
    assert call(box, "desk_drop", str(home / "work"))["state"] == "put_away"
    assert (home / "work" / "todo.txt").read_text().startswith("call the plumber")
    assert call(box, "desk_drop", str(home / "work"))["code"] == "not_on_desk"


def test_a_file_in_a_folder_on_the_desk_opens_and_saves_and_no_other(box, home):
    f = home / "work" / "plans" / "garden.md"
    assert call(box, "source", {"desk": str(f)})["code"] == "no_source"
    call(box, "desk_add", str(home / "work"))
    got = call(box, "source", {"desk": str(f), "line": 5})
    assert got["state"] == "opened" and got["writes"] and got["under"] == "Beds"
    saved = call(box, "source_save", {"desk": str(f), "seen": got["seen"],
                                      "text": got["text"] + "And the beans.\n"})  # fmt: skip
    assert saved["state"] == "saved" and f.read_text().endswith("And the beans.\n")
    stale = call(box, "source_save", {"desk": str(f), "seen": got["seen"], "text": "x"})
    assert stale["code"] == "source_moved"


def test_a_folder_is_asked_by_code_each_line_with_its_file(box, home):
    call(box, "desk_add", str(home / "work"))
    got = call(box, "desk_ask", {"path": str(home / "work"), "question": "tomato beds"})
    assert got["state"] == "answered" and got["by"] == "code, no model"
    top = got["passages"][0]
    assert (
        top["file"] == "garden.md" and top["line"] == 5 and "tomato beds" in top["text"]
    )
    assert any(p["file"] == "todo.txt" for p in got["passages"])


def test_a_box_on_the_desk_is_asked_as_the_kernel_answers_it(box, home):
    call(box, "desk_add", str(box))
    got = call(
        box,
        "desk_ask",
        {"path": str(box), "question": "when does the first frost come"},
    )
    assert got["state"] == "answered" and got["by"] == "your box, by code"


def test_your_model_is_asked_only_through_the_open_line(box, home):
    f = home / "work" / "todo.txt"
    call(box, "desk_add", str(f))
    ask = {"path": str(f), "question": "what do I need to buy?", "model": True}
    assert call(box, "desk_ask", ask)["code"] == "no_model"
    (runtime.state(box) / "model.json").write_text(
        json.dumps({"url": f"http://{runtime.line_at()}/v1", "model": "m"})
    )
    assert call(box, "desk_ask", ask)["code"] == "line_closed"
    folder = {**ask, "path": str(home / "work")}
    call(box, "desk_add", str(home / "work"))
    assert call(box, "desk_ask", folder)["code"] == "not_a_file"


def test_on_the_page_brought_in_asked_opened_and_saved(box, home, browser):
    browser.open()
    _, text = browser.ask(
        "GET", "/files?" + urllib.parse.urlencode({"d": str(home / "work")})
    )
    assert "plans" in text and "todo.txt" in text and "Bring in" in text
    got, _ = browser.click("desk_add", str(home / "work"))
    assert got.status == 303
    page = browser.page()
    assert "Your desk" in page and "Work on it together" in page
    _, text = browser.ask("GET", "/desk?" + urllib.parse.urlencode(
        {"path": str(home / "work"), "q": "plumber"}))  # fmt: skip
    assert "call the plumber" in text and "/file?path=" in text
    f = home / "work" / "todo.txt"
    _, text = browser.ask(
        "GET", "/file?" + urllib.parse.urlencode({"path": str(f), "line": 2})
    )
    fields = dict(re.findall(r'name="(\w+)" value="([^"]*)"', text))
    assert fields["desk"] == str(f.resolve())
    got, _ = browser.ask("POST", "/file", urllib.parse.urlencode({**fields, "text": "all done\n"}),
                         Content_Type="application/x-www-form-urlencoded",
                         Origin=f"http://127.0.0.1:{browser.port}")  # fmt: skip
    assert got.status == 303 and f.read_text() == "all done\n"


def test_bring_in_goes_back_to_the_folder_and_nowhere_else(box, home, browser):
    browser.open()
    form = {"k": browser.secret(), "act": "desk_add", "subject": str(home / "work"),
            "at": "/files?d=" + urllib.parse.quote(str(home)) + "%0d%0aSet-Cookie:x=1"}  # fmt: skip
    got, _ = browser.ask("POST", "/act", urllib.parse.urlencode(form),
                         Content_Type="application/x-www-form-urlencoded",
                         Origin=f"http://127.0.0.1:{browser.port}")  # fmt: skip
    where = got.getheader("Location")
    assert where.startswith("/files?d=") and "\r" not in where and "\n" not in where
    assert got.getheader("Set-Cookie") is None
