"""A passage's file, opened on the person's page: its place said as what it
is, its words to read, and, where the box points at the file itself, to
change and save on their click. Never a copy, never outside the box, never
over a file changed since it was opened, and never a model's."""

import hashlib
import re
import urllib.parse

import pytest
import threading

from test_seal_page import Browser

import runtime
import seal_page

NOTE = (
    "# Garden notes\n\nIntro.\n\n## Tomatoes\n\nPlant after the frost.\nWater daily.\n"
)


@pytest.fixture
def browser(box):
    server, link = seal_page.serve(box)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Browser(server, link)
    server.shutdown()
    server.server_close()


@pytest.fixture
def linked(box, tmp_path):
    """A note that lives outside the box, and the box's pile pointing at it."""
    real = tmp_path / "elsewhere" / "notes.md"
    real.parent.mkdir()
    real.write_text(NOTE)
    pile = runtime.pile_of(box)
    (pile / "notes.md").symlink_to(real)
    yield real
    (pile / "notes.md").unlink(missing_ok=True)


def form_of(text: str) -> dict:
    return {k: v for k, v in re.findall(r'name="(\w+)" value="([^"]*)"', text)}


def save(browser, fields, **headers):
    headers.setdefault("Origin", f"http://127.0.0.1:{browser.port}")
    return browser.ask("POST", "/file", urllib.parse.urlencode(fields),
                       Content_Type="application/x-www-form-urlencoded", **headers)  # fmt: skip


def test_a_passage_is_said_as_what_it_is(box, linked):
    said = runtime.source_said(box, "notes.md:7")
    assert said["title"] == "Garden notes" and said["under"] == "Tomatoes"
    assert said["own"] and said["line"] == 7 and said["where"] == "notes.md:7"
    copy = runtime.source_said(box, "garden.md:1")
    assert copy["opens"] and not copy["own"]


@pytest.mark.parametrize(
    "where", ["../x.md:1", "/etc/hosts:1", "nothing-here.md:1", ""]
)
def test_nothing_outside_the_box_opens(box, where):
    assert runtime.source_said(box, where) == {"where": where}
    got = runtime.call(box, "source", where, door="page")
    assert got["state"] == "refused" and got["code"] == "no_source"


@pytest.mark.parametrize("door", ["mcp", "hook", "guard"])
def test_no_model_or_host_door_can_open_or_save_a_file(box, linked, door):
    for verb, arg in (("source", "notes.md:1"),
                      ("source_save", {"where": "notes.md:1", "text": "x", "seen": ""})):  # fmt: skip
        assert runtime.call(box, verb, arg, door=door)["state"] == "refused"
    assert linked.read_text() == NOTE


def test_the_file_opens_at_its_line_and_a_save_is_the_persons_click(
    box, linked, browser
):
    browser.open()
    got, text = browser.ask("GET", "/file?at=notes.md%3A7")
    assert got.status == 200 and "Garden notes" in text and "Tomatoes" in text
    assert 'data-line="7"' in text and 'action="/file"' in text
    fields = form_of(text)
    assert fields["seen"] == hashlib.sha256(NOTE.encode()).hexdigest()
    changed = NOTE.replace("Water daily.", "Water every other day.").replace(
        "\n", "\r\n"
    )
    got, _ = save(browser, {**fields, "text": changed})
    assert got.status == 303
    assert linked.read_text() == NOTE.replace("Water daily.", "Water every other day.")
    _, text = browser.ask("GET", "/file?at=notes.md%3A7")
    assert "Saved notes.md." in text


def test_a_file_changed_since_it_was_opened_is_not_saved_over(box, linked, browser):
    browser.open()
    _, text = browser.ask("GET", "/file?at=notes.md%3A1")
    fields = form_of(text)
    linked.write_text(NOTE + "Someone else's line.\n")
    save(browser, {**fields, "text": "mine"})
    assert linked.read_text().endswith("Someone else's line.\n")
    _, text = browser.ask("GET", "/file?at=notes.md%3A1")
    assert "changed since you opened it" in text.lower() or "changed since" in text


def test_a_copy_opens_to_read_only_and_is_never_written(box, browser):
    browser.open()
    copy = runtime.pile_of(box) / "garden.md"
    before = copy.read_text()
    _, text = browser.ask("GET", "/file?at=garden.md%3A1")
    assert "readonly" in text and 'action="/file"' not in text
    got = runtime.call(box, "source_save", {"where": "garden.md:1", "text": "x",
                                            "seen": hashlib.sha256(before.encode()).hexdigest()},
                       door="page")  # fmt: skip
    assert got["code"] == "source_copy" and copy.read_text() == before


@pytest.mark.parametrize("how", ["no cookie", "other origin", "no secret"])
def test_a_save_that_is_not_the_persons_gets_403(box, linked, browser, how):
    browser.open()
    _, text = browser.ask("GET", "/file?at=notes.md%3A1")
    fields = {**form_of(text), "text": "taken"}
    if how == "no cookie":
        got, _ = save(browser, fields, Cookie="seal=nope")
    elif how == "other origin":
        got, _ = save(browser, fields, Origin="http://evil.example")
    else:
        got, _ = save(browser, {**fields, "k": "nope"})
    assert got.status == 403 and linked.read_text() == NOTE


def test_an_answer_on_home_links_each_passage_to_its_file(box, linked, browser):
    browser.open()
    got = runtime.call(box, "ask", "tomatoes", door="page")
    for p in got.get("passages", []):
        assert "opens" in p and "where" in p
    _, text = browser.ask("GET", "/ask?q=tomatoes")
    if got.get("passages"):
        assert 'class="src" href="/file?at=' in text
