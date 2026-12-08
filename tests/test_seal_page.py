"""The seal page: the person's click carries out the kernel's own seal, and
nothing but the person's browser, on this machine, can make that click."""

import html
import http.client
import json
import re
import threading
import time
import urllib.parse
from pathlib import Path

import pytest

import runtime
import seal_page

FROST = "when does the first frost come"
ROOT = Path(__file__).resolve().parents[1]


class Browser:
    """A browser that opened the link: it holds the cookie, reads the form's
    secret off the page, and says where it is posting from."""

    def __init__(self, server, link):
        self.server = server
        self.port = server.server_address[1]
        self.link = urllib.parse.urlsplit(link)
        self.cookie = ""

    def ask(self, method, path, body=None, **headers):
        con = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        if self.cookie and "Cookie" not in headers:
            headers["Cookie"] = self.cookie
        headers = {k.replace("_", "-"): v for k, v in headers.items() if v is not None}
        con.request(method, path, body=body, headers=headers)
        got = con.getresponse()
        text = got.read().decode()
        con.close()
        return got, text

    def open(self):
        got, _ = self.ask("GET", f"/?{self.link.query}")
        assert got.status == 303 and got.getheader("Location") == "/"
        self.cookie = got.getheader("Set-Cookie").split(";")[0]
        return got

    def page(self):
        got, text = self.ask("GET", "/")
        assert got.status == 200, text
        return text

    def click(self, act, subject, k=None, origin="", sure=None, note=None, **headers):
        form = {"k": self.secret() if k is None else k, "act": act, "subject": subject}
        if sure:
            form["sure"] = sure
        if note is not None:
            form["note"] = note
        headers.setdefault("Origin", origin or f"http://127.0.0.1:{self.port}")
        return self.ask("POST", "/act", urllib.parse.urlencode(form),
                        Content_Type="application/x-www-form-urlencoded", **headers)  # fmt: skip

    def secret(self):
        return urllib.parse.parse_qs(self.link.query)["k"][0]


@pytest.fixture
def browser(box):
    server, link = seal_page.serve(box)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Browser(server, link)
    server.shutdown()
    server.server_close()


def a_scope(box):
    runtime.call(box, "read", FROST, door="mcp")
    return runtime.call(box, "propose", door="mcp")["seal"]


def own(text):
    """A page with the one script it may run, its own file, taken out."""
    return text.replace(seal_page.APP_TAG, "")


def kinds(box):
    rows = (box / "record.jsonl").read_text().splitlines()
    return [json.loads(r)["kind"] for r in rows]


def test_it_listens_on_this_machine_only(browser, box):
    server, _ = seal_page.serve(box)
    assert server.server_address[0] == "127.0.0.1"
    server.server_close()


def test_the_link_opens_the_page_and_shows_the_page_that_would_leave(box, browser):
    subject = a_scope(box)
    got = browser.open()
    assert "HttpOnly" in got.getheader("Set-Cookie")
    assert "SameSite=Strict" in got.getheader("Set-Cookie")
    text = browser.page()
    assert "first frost comes in late October" in text
    # read as the page reads: the file as a heading, the passage quoted, its line
    assert '<p class="file">garden.md</p>' in text and "line 1" in text
    assert "```" not in text.split("<details")[0] and "## garden.md" not in text
    assert "MOT" not in text  # the scope's page, not the folder
    assert subject in text  # its name on the record, under "exactly what"
    assert "Sign: share this page" in text and "Not now" in text and "Decline" in text


def test_a_click_on_seal_is_the_kernels_own_seal(box, browser):
    subject = a_scope(box)
    browser.open()
    got, _ = browser.click("seal", subject)
    assert got.status == 303
    assert "seal" in kinds(box)
    assert runtime.willow("kernel.py", "verify", "--box", str(box)).returncode == 0
    assert runtime.call(box, "waiting", door="pipe")["state"] == "empty"
    assert "late October" in runtime.call(box, "leave", door="mcp")["page"]
    text = browser.page()
    assert "Signed, and sealed with your key." in text and "Nothing needs you." in text
    assert "Signed, and sealed with your key." not in browser.page()  # said once


def test_a_click_on_decline_is_the_kernels_own_and_final(box, browser):
    subject = a_scope(box)
    browser.open()
    browser.click("decline", subject)  # the box beside it not ticked
    assert "decline" not in kinds(box)
    assert "tick the box" in browser.page()
    browser.click("decline", subject, sure="yes")
    assert "decline" in kinds(box) and "seal" not in kinds(box)
    assert runtime.call(box, "waiting", door="pipe")["state"] == "empty"
    run = runtime.willow("kernel.py", "seal", "--box", str(box), subject)
    assert run.returncode == 2 and "you declined" in run.stderr


def test_a_decline_can_be_sent_back_with_a_note_and_stays_final(box, browser):
    """Finding 31 of osier's toy-store trial: every decline was final, with no
    way to say why. A decline may carry a note to whoever proposed it; it is
    kept beside the record, the decline on it is the kernel's own, and the
    model is given the note withheld, as anything it is given."""
    subject = a_scope(box)
    (runtime.state(box) / "names.txt").write_text("aoife\n")
    browser.open()
    text = browser.page()
    assert 'name="note"' in text and "Send back with a note" in text
    # a note is no decline: without the tick nothing is done, and nothing kept
    browser.click("decline", subject, note="Ask Aoife about May")
    assert "decline" not in kinds(box)
    assert "sent_back" not in runtime.call(box, "propose", door="mcp")
    browser.click(
        "decline", subject, sure="yes", note="  Ask Aoife about May, not October. "
    )
    assert kinds(box).count("decline") == 1 and "seal" not in kinds(box)
    assert "sent back with your note" in browser.page()
    # the next thing the model hands in is answered with it, once
    runtime.call(box, "read", FROST, door="mcp")
    got = runtime.call(box, "propose", door="mcp")
    (back,) = got["sent_back"]
    assert back["seal"] == subject and "stays declined" in back["said"]
    assert back["note"] == "Ask [withheld: name] about May, not October."
    assert "Aoife" not in json.dumps(got)
    assert "sent_back" not in runtime.call(box, "propose", door="mcp")
    log = (runtime.state(box) / "sent.jsonl").read_text()
    assert subject in log and "October" not in log  # by seal, never its words
    # and still final: the kernel says so, and the note opens nothing again
    run = runtime.willow("kernel.py", "seal", "--box", str(box), subject)
    assert run.returncode == 2 and "you declined" in run.stderr
    assert "Aoife" not in (box / "record.jsonl").read_text()
    # only a decline already on the record can carry a note
    other = "proposal:" + "0" * 64
    got = runtime.call(box, "send_back", {"seal": other, "note": "x"}, door="pipe")
    assert got["code"] == "not_declined"
    assert "send_back" not in runtime.VERBS["model"]  # the person's alone
    assert "sent_back" not in runtime.VERBS["model"]  # no tool: it comes back


def test_not_now_is_kept_beside_the_record_and_never_on_it(box, browser):
    subject = a_scope(box)
    browser.open()
    browser.click("later", subject)
    assert {"seal", "decline"}.isdisjoint(kinds(box))
    assert json.loads((runtime.state(box) / "later.json").read_text()) == [subject]
    (w,) = runtime.call(box, "waiting", door="pipe")["waiting"]
    assert w["seal"] == subject and w["later"]  # it still waits
    assert runtime.call(box, "owed", door="pipe") == {"state": "empty", "later": 1}
    assert not (runtime.state(box) / "needs-you.txt").exists()
    text = browser.page()
    assert "Set aside: 1, still waiting" in text and "Bring back" in text
    assert "Sign: share this page" not in text
    browser.click("back", subject)
    assert "Sign: share this page" in browser.page()
    assert runtime.call(box, "owed", door="pipe")["state"] == "waiting"


def test_a_session_and_a_sentence_are_each_said_as_what_they_are(box, browser):
    from test_leave import seal

    seal(box, a_scope(box))
    page = runtime.call(box, "leave", door="mcp")["page"]
    (sid,) = [b["id"] for b in runtime.boxes_of(page)]
    said = f"The first frost comes in late October [{sid}]."
    assert runtime.call(box, "answer", said, door="mcp")["state"] == "waiting"
    assert runtime.call(box, "close", door="session")["state"] == "waiting"
    browser.open()
    text = browser.page()
    assert "A model’s sentence" in text and "late October" in text
    assert "A session" in text and "these were my actions" in text
    assert "Sign: these were my actions" in text
    # what would be sealed is laid out to be read, not JSON inside JSON
    assert "<th>What it was</th>" in text and "<td>proposal</td>" in text
    assert "Sealing writes it to" in text and "written/sessions/" in text
    shown = text.split("The file itself")[0]
    assert "\\&quot;" not in shown and "came_of" not in shown
    # in the person's words, not the kernel's: what was asked, what was
    # handed in, how many wait; the sentence by the files of its page
    assert " × " not in shown and "bite" not in shown.split("<details")[0]
    assert "asked of your files" in text and "handed in for your seal" in text
    assert "Said of the page you sealed from garden.md" in text
    assert "A model’s sentence and a session’s actions." in text
    for w in runtime.call(box, "waiting", door="pipe")["waiting"]:
        browser.click("seal", w["seal"])
    assert runtime.call(box, "waiting", door="pipe")["state"] == "empty"
    assert runtime.willow("kernel.py", "verify", "--box", str(box)).returncode == 0


REFUSED = {
    "no cookie": {"Cookie": "seal=wrong"},
    "another site": {"origin": "http://evil.example"},
    "a sandboxed frame": {"origin": "null"},
    "another port here": {"origin": "http://127.0.0.1:1"},
    "no origin": {"Origin": None},
    "the wrong secret in the form": {"k": "wrong"},
    "no secret in the form": {"k": ""},
    "renamed as this machine": {"Host": "evil.example:80"},
}


@pytest.mark.parametrize("how", sorted(REFUSED))
def test_a_click_that_is_not_the_persons_gets_403_and_seals_nothing(box, browser, how):
    subject = a_scope(box)
    browser.open()
    for act in ("seal", "decline", "later", "stop", "quit"):
        got, _ = browser.click(act, subject, sure="yes", **REFUSED[how])
        assert got.status == 403, (how, act)
    assert {"seal", "decline"}.isdisjoint(kinds(box))
    assert not (runtime.state(box) / "later.json").exists()
    assert not (runtime.state(box) / "stopped.json").exists()
    assert browser.server.done is False
    assert runtime.call(box, "leave", door="mcp")["state"] == "refused"


def test_the_page_is_shown_to_nobody_without_the_link(box, browser):
    a_scope(box)
    for headers in ({}, {"Cookie": "seal=wrong"}):
        got, text = browser.ask("GET", "/", **headers)
        assert got.status == 403 and "October" not in text
    got, text = browser.ask("GET", "/?k=wrong")
    assert got.status == 403 and got.getheader("Set-Cookie") is None
    browser.open()
    got, text = browser.ask("GET", "/", Host="evil.example")
    assert got.status == 403 and "October" not in text


def test_only_what_waits_can_be_sealed_and_only_these_acts(box, browser):
    subject = a_scope(box)
    browser.open()
    for act, subj in (
        ("seal", "proposal:" + "0" * 64),
        ("seal", "--box"),
        ("verify", subject),
        ("init", subject),
    ):
        got, _ = browser.click(act, subj)
        assert got.status == 303
        assert "Nothing was done" in browser.page()
    assert {"seal", "decline"}.isdisjoint(kinds(box))
    got, _ = browser.ask("POST", "/seal", "k=x", Origin=f"http://127.0.0.1:{browser.port}")  # fmt: skip
    assert got.status == 403


def test_it_cannot_be_framed_and_runs_no_script(box, browser):
    a_scope(box)
    browser.open()
    got, text = browser.ask("GET", "/")
    csp = got.getheader("Content-Security-Policy")
    assert "frame-ancestors 'none'" in csp and "default-src 'none'" in csp
    assert "script-src 'self';" in csp and "unsafe" not in csp
    assert got.getheader("X-Frame-Options") == "DENY"
    assert got.getheader("Referrer-Policy") == "same-origin"
    assert got.getheader("Cache-Control") == "no-store"
    assert text.count("<script") == 1 and seal_page.APP_TAG in text  # its own file
    assert "<script" not in own(text) and not re.search(r"\son\w+=", text)
    assert " style=" not in text  # the one stylesheet is the page's own file
    got, css = browser.ask("GET", "/style.css")
    assert got.status == 200 and got.getheader("Content-Type").startswith("text/css")


def test_words_from_the_folder_cannot_write_markup(box, browser):
    (box.parent / "pile" / "garden.md").write_text(
        'The first frost <script>alert(1)</script> comes in "late" October.\n'
    )
    a_scope(box)
    browser.open()
    text = browser.page()
    assert "<script>" not in text and "&lt;script&gt;alert" in text


def test_a_refusal_of_the_kernels_is_said_and_nothing_is_sealed(box, browser):
    subject = a_scope(box)
    (box.parent / "test.key").chmod(0o644)  # a key others can read is refused
    browser.open()
    browser.click("seal", subject)
    text = browser.page()
    assert "Nothing was done" in text and "chmod 600" in text
    assert "seal" not in kinds(box)


def test_the_key_is_never_read_here_and_the_runtime_still_cannot_seal():
    src = (ROOT / "seal_page.py").read_text()
    assert ".key" not in src.replace("kernel.py", "") and '["key"]' not in src
    assert {"seal", "decline"}.isdisjoint(runtime.VERBS["person"])
    assert {"seal", "decline", "later", "back"}.isdisjoint(runtime.VERBS["model"])
    kernel_seal = re.compile(r"willow\(\s*\"kernel\.py\",\s*\"(seal|decline)\"")
    for f in [ROOT / "runtime.py", *(ROOT / "doors").glob("*.py")]:
        assert not kernel_seal.search(f.read_text()), f.name
        assert "seal_page" not in f.read_text().replace("seal_page.py", ""), f.name


def test_the_needs_you_card_names_the_page_and_never_its_secret(box, browser):
    a_scope(box)
    got = runtime.call(box, "owed", door="session")
    assert "seal_page.py" in got["card"] and "seal_page.py" in got["say"]
    for text in (got["card"], got["say"]):
        assert browser.secret() not in text and "?k=" not in text


def test_a_model_can_neither_set_aside_nor_bring_back(box):
    subject = a_scope(box)
    for verb in ("later", "back"):
        assert runtime.call(box, verb, subject, door="mcp")["state"] == "refused"
    assert not (runtime.state(box) / "later.json").exists()


def test_what_you_shared_is_listed_and_a_click_stops_it(box, browser):
    from test_leave import seal

    subject = a_scope(box)
    seal(box, subject)
    assert runtime.call(box, "leave", door="mcp")["state"] == "left"
    browser.open()
    got, text = browser.ask("GET", "/shared")
    assert got.status == 200
    assert "garden.md:1" in text and "Sealed." in text and "late October" in text
    assert "Stop sharing this" in text
    assert "the AI assistant (MCP): the page you sealed: garden.md:1" in text
    got, _ = browser.ask(
        "POST", "/act",
        urllib.parse.urlencode({"k": browser.secret(), "act": "stop",
                                "subject": subject, "at": "/shared"}),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip
    assert got.status == 303 and got.getheader("Location") == "/shared"
    again = runtime.call(box, "leave", door="mcp")
    assert (again["state"], again["code"]) == ("refused", "stopped")
    assert {"decline"}.isdisjoint(kinds(box))  # a stop is beside the record
    got, text = browser.ask("GET", "/shared")
    text = html.unescape(text)
    assert "Stopped. It won't be given to a model again." in text  # said once
    assert "Stopped: it won't be shared again." in text  # where it stands now
    assert "Stop sharing this" not in text


def test_the_shared_page_is_held_to_the_same_table(box, browser):
    a_scope(box)
    got, text = browser.ask("GET", "/shared")
    assert got.status == 403 and "garden" not in text
    browser.open()
    got, text = browser.ask("GET", "/shared")
    assert got.status == 200 and "<script" not in own(text)
    assert "frame-ancestors 'none'" in got.getheader("Content-Security-Policy")
    got, _ = browser.click("seal", "x")  # where a click goes back to is one of two
    assert got.getheader("Location") == "/"


def test_close_this_page_stops_it_and_so_does_nobody_asking(box):
    server, link = seal_page.serve(box)
    said = []
    t = threading.Thread(target=lambda: said.append(seal_page.run(server)))
    t.start()
    b = Browser(server, link)
    b.open()
    assert "Close this page" in b.page()
    got, text = b.click("quit", "")
    assert got.status == 200 and "still waits" in text
    t.join(10)
    server.server_close()
    assert said == ["closed"]
    assert {"seal", "decline"}.isdisjoint(kinds(box))
    server, _ = seal_page.serve(box)
    assert seal_page.run(server, idle=0.01) == "idle"
    server.server_close()


def test_a_launcher_is_printed_for_each_system_and_writes_nothing(box, tmp_path):
    home = tmp_path / "home"
    code, said = seal_page.launcher(box, False, home, "Linux")
    assert code == 0 and not home.exists()
    for name in ("macOS", "Windows", "Linux"):
        assert f"{name}: save as" in said
    assert "seal_page.py" in said and str(box.resolve()) in said
    assert "--idle 30" in said and "WILLOW=" in said and "Terminal=false" in said
    assert "?k=" not in said  # a launcher holds no secret: each start makes one


def test_the_launcher_is_saved_once_and_never_over_one_that_differs(box, tmp_path):
    home = tmp_path / "home"
    code, said = seal_page.launcher(box, True, home, "Linux")
    (f,) = (home / ".local/share/applications").iterdir()
    assert code == 0 and str(f) in said and f.stat().st_mode & 0o100
    assert seal_page.launcher(box, True, home, "Linux") == (0, f"Already there: {f}")
    kept = f.read_text()
    f.write_text(kept + "# mine\n")
    code, said = seal_page.launcher(box, True, home, "Linux")
    assert code == 2 and "never written over" in said
    assert f.read_text() == kept + "# mine\n"
    assert seal_page.launcher(box, True, home, "Plan9")[0] == 2
    for system, name in (("Darwin", "Seal page.command"), ("Windows", "Seal page.bat")):
        assert seal_page.launcher(box, True, home, system)[0] == 0
        assert (home / "Desktop" / name).is_file()


def test_a_desktop_files_exec_line_survives_a_space_and_a_percent():
    assert seal_page.desktop_arg("/my files/50%/box") == '"/my files/50%%/box"'
    assert seal_page.desktop_arg('a"b$c\\d') == '"a\\\\"b\\\\$c\\\\\\\\d"'


def test_the_launcher_starts_the_page(box, tmp_path):
    import shlex
    import subprocess
    import sys

    _, text = seal_page.launchers(box, tmp_path)["Darwin"]
    line = text.splitlines()[1].replace(" exec ", " ", 1).replace("--idle 30", "--bad")
    env, *argv = shlex.split(line)
    assert env.startswith("WILLOW=") and argv[0] == sys.executable
    run = subprocess.run(argv, capture_output=True, text=True, check=False)
    assert run.returncode == 2 and "usage: seal_page.py" in run.stderr


def switch(browser, act, family):
    return browser.ask(
        "POST", "/act",
        urllib.parse.urlencode({"k": browser.secret(), "act": act,
                                "subject": family, "at": "/tools"}),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip


def test_the_tools_page_lists_each_group_and_a_click_switches_it(box, browser):
    browser.open()
    got, text = browser.ask("GET", "/tools")
    text = html.unescape(text)
    assert got.status == 200 and "A model is offered 9 tools now." in text
    for word in ("<h2>shelf</h2>", "<code>shelf</code> (add, list, read, remove)",
                 "On: on unless you turn it off", "Off: off until you use it or turn it on",
                 "On: always on", "<code>grant</code>"):  # fmt: skip
        assert word in text, word
    assert text.count("Turn this off") == 6 and text.count("Turn this on") == 2
    got, _ = switch(browser, "turn_off", "jobs")
    assert got.status == 303 and got.getheader("Location") == "/tools"
    assert (runtime.state(box) / "tools.txt").read_text() == "-jobs\n"
    told = runtime.call(box, "job", "ls", door="mcp", where="/w", session="s")
    assert (told["state"], told["code"]) == ("refused", "tool_off")
    got, text = browser.ask("GET", "/tools")
    text = html.unescape(text)
    assert "Turned off. A model that asks for the jobs tools is refused" in text  # once
    assert (
        "A model is offered 8 tools now." in text and "Off: you turned it off" in text
    )
    switch(browser, "turn_on", "jobs")
    switch(browser, "turn_on", "sharing")
    got, text = browser.ask("GET", "/tools")
    assert "A model is offered 11 tools now." in html.unescape(text)
    assert kinds(box).count("seal") == 0  # a switch is beside the record, and no key


def test_the_core_and_anything_that_is_no_group_cannot_be_switched(box, browser):
    browser.open()
    for act, family in (("turn_off", "core"), ("turn_off", "seal"), ("turn_on", "../x"),
                        ("turn_off", "proposal:" + "0" * 64), ("switch", "jobs")):  # fmt: skip
        got, _ = switch(browser, act, family)
        assert got.status == 303, (act, family)
        _, text = browser.ask("GET", "/tools")
        assert "Nothing was done:" in html.unescape(text), (act, family)
    assert not (runtime.state(box) / "tools.txt").exists()
    got, text = browser.ask("GET", "/tools")
    assert (
        "<script" not in own(text) and text.count('value="core"') == 0
    )  # no button for it


def test_the_tools_page_is_held_to_the_same_table(box, browser):
    got, text = browser.ask("GET", "/tools")  # no link opened yet
    assert got.status == 403 and "shelf" not in text
    got, _ = browser.click("turn_off", "jobs", k="wrong")
    assert got.status == 403
    got, _ = browser.click("turn_off", "jobs", origin="http://evil.example")
    assert got.status == 403
    assert not (runtime.state(box) / "tools.txt").exists()


def hook_switch(browser, act, hook):
    return browser.ask(
        "POST", "/act",
        urllib.parse.urlencode({"k": browser.secret(), "act": act,
                                "subject": hook, "at": "/hooks"}),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip


def test_the_hooks_page_lists_each_hook_and_a_click_switches_it(box, browser):
    browser.open()
    got, text = browser.ask("GET", "/hooks")
    text = html.unescape(text)
    # all but the ones that are off until the person turns them on
    all_, n = len(runtime.HOOKS), len(runtime.HOOKS) - len(runtime.HOOKS_OFF)
    assert got.status == 200 and f"{n} of {all_} hooks run now." in text
    for word in ("<h2>hook-read-first</h2>", "On: always on", "<h2>kart-shell</h2>",
                 "Off: off unless you turn it on",
                 "On: on unless you turn it off", "What runs around your assistant"):  # fmt: skip
        assert word in text, word
    assert text.count("Turn this off") == n - 1
    assert "<h2>hide-shell</h2>" in text
    assert text.count("Turn this on") == len(runtime.HOOKS_OFF) == 2
    got, _ = hook_switch(browser, "hook_off", "hook-read-first")
    assert got.status == 303 and got.getheader("Location") == "/hooks"
    assert (runtime.state(box) / "hooks.txt").read_text() == "-hook-read-first\n"
    assert "hook-read-first" not in [name for name, _ in runtime.guards(box)]
    got, text = browser.ask("GET", "/hooks")
    text = html.unescape(text)
    assert "Turned off. hook-read-first isn't asked from now on" in text
    assert (
        f"{n - 1} of {all_} hooks run now." in text and "Off: you turned it off" in text
    )
    hook_switch(browser, "hook_on", "hook-read-first")
    _, text = browser.ask("GET", "/hooks")
    assert f"{n} of {all_} hooks run now." in html.unescape(text)
    assert kinds(box).count("seal") == 0  # a switch is beside the record, and no key


def test_the_guard_and_anything_that_is_no_hook_cannot_be_switched(box, browser):
    browser.open()
    for act, hook in (("hook_off", "hook-guard"), ("hook_off", "seal"),
                      ("hook_on", "../x"), ("hook_off", "jobs"),
                      ("turn_off", "hook-leaks")):  # fmt: skip
        got, _ = hook_switch(browser, act, hook)
        assert got.status == 303, (act, hook)
        _, text = browser.ask("GET", "/hooks")
        assert "Nothing was done:" in html.unescape(text), (act, hook)
    assert not (runtime.state(box) / "hooks.txt").exists()
    _, text = browser.ask("GET", "/hooks")
    assert "<script" not in own(text) and text.count('value="hook-guard"') == 0


def test_the_hooks_page_is_held_to_the_same_table(box, browser):
    got, text = browser.ask("GET", "/hooks")  # no link opened yet
    assert got.status == 403 and "hook-read-first" not in text
    got, _ = browser.click("hook_off", "hook-leaks", k="wrong")
    assert got.status == 403
    got, _ = browser.click("hook_off", "hook-leaks", origin="http://evil.example")
    assert got.status == 403
    assert not (runtime.state(box) / "hooks.txt").exists()


def test_a_long_word_in_a_card_breaks_rather_than_widening_the_page():
    """A model's sentence quotes its page's seal, a 70-character id with no
    break, in a card's prose: at a phone's 390 pixels the page ran 137 too
    wide and scrolled sideways (seen in headless Chromium, 2026-11-20)."""
    import re

    (card,) = re.findall(r"\.card \{[^}]*\}", seal_page.CSS)
    assert "overflow-wrap: anywhere" in card


def test_the_kernels_counts_are_said_in_the_persons_words():
    said = seal_page.done_said({"bite: served": 4, "bite: empty": 2, "boot": 1,
                                "out": 4, "proposal: pass": 5, "seal": 1})  # fmt: skip
    assert said == ("6 questions asked of your files, 4 of them finding something; "
                    "5 things handed in for your seal; 1 sealed")  # fmt: skip
    assert seal_page.done_said({"bite: empty": 1}) == (
        "1 question asked of your files, 0 of them finding something"
    )
    assert seal_page.done_said({"odd": 2}) == "2 × odd"  # a kind it doesn't know
    assert seal_page.done_said({}) == ""


def suggest(box, data, question=FROST):
    """A suggestion written to notes/frost.md, citing what the question served,
    proposed by the kernel's own command: its name on the record."""
    served = json.loads(
        runtime.willow("kernel.py", "bite", "--box", str(box), question).stdout
    )
    line = {"path": "notes/frost.md", "data": data, "claim": "When the frost comes",
            "cites": [s["id"] for s in served["served"]]}  # fmt: skip
    f = box.parent / "suggestion.jsonl"
    f.write_text(json.dumps(line) + "\n")
    got = runtime.willow("kernel.py", "propose", "--box", str(box), "--file", str(f))
    return re.search(r"proposal:[0-9a-f]{64}", got.stdout).group(0)


def test_a_suggestions_button_says_it_writes_and_then_that_it_replaces(box, browser):
    """The button a person presses says what it does. A file they signed
    before is replaced by the next, and the button says replaces, not writes:
    the toy-store trial's correction read "Allowing writes it to
    decisions/van.md", the same words as the decision it replaced."""
    first = suggest(box, "The first frost comes in late October.")
    browser.open()
    text = browser.page()
    assert "Sign: writes notes/frost.md" in text and "replaces" not in text
    assert '<p class="says">Signing writes it to notes/frost.md.</p>' in text
    browser.click("seal", first)
    # asked again in other words: a question once sealed returns its answer
    suggest(
        box,
        "The first frost comes in late October; the dahlias come up then.",
        "when do the dahlias come up",
    )
    text = browser.page()
    assert "Sign: replaces notes/frost.md" in text
    assert "Signing replaces what you signed before at notes/frost.md." in text
    assert "your record keeps the seal of what was there" in text


def test_a_note_is_headed_as_a_note_to_keep(box, browser):
    got = runtime.call(box, "capture", "Ring the plumber about the boiler.", door="mcp")
    assert got["state"] == "waiting", got
    browser.open()
    text = browser.page()
    assert "A note to keep" in text and "A suggestion" not in text
    assert '<p class="count">A note.</p>' in text


def test_what_is_most_at_stake_comes_first_and_is_counted(box, browser):
    runtime.call(box, "capture", "Ring the plumber about the boiler.", door="mcp")
    a_scope(box)
    runtime.call(box, "grant", door="mcp", where="/work/a", session="s1")
    browser.open()
    text = browser.page()
    assert ("A session asking to read your files, "
            "a page to share and a note.") in text  # fmt: skip
    kinds = re.findall(r'<p class="kind">([^<]+)</p>', text)
    assert kinds == ["A session asking to read your files", "A page to share",
                     "A note to keep", "Your desk", "Coming up, and to do", "Who can read your files now",
                     "What has left lately"]  # fmt: skip


def test_one_plain_line_sits_above_the_buttons_and_the_rest_is_folded(box, browser):
    runtime.call(box, "grant", door="mcp", where="/work/a", session="s1")
    browser.open()
    card = browser.page().split('<section class="card needs">')[1]
    says, rest = card.split('<p class="says">')[1].split("</p>", 1)
    assert says == ("A yes lets this session read your files, withheld, until it "
                    "ends. You can stop it any time.")  # fmt: skip
    assert rest.startswith("<details><summary>Exactly what you’d be sealing")
    folded = rest.split('<div class="acts">')[0]
    assert "You are not asked again for each one." in folded  # the whole of it, kept
    assert "You are not asked again" not in card.split('<p class="says">')[0]


def test_the_count_names_many_of_a_kind_by_number():
    notes = [{"path": f"captured/note-{i}.md"} for i in range(2)]
    page = [{"path": "written/x.md", "preview": {}}]
    assert seal_page.counted(notes + page) == (
        "3 things wait on your seal: a page to share and 2 notes."
    )
    assert seal_page.counted(notes[:1]) == "1 thing waits on your seal: a note."


def hide_click(browser, act, path):
    return browser.ask(
        "POST", "/act",
        urllib.parse.urlencode({"k": browser.secret(), "act": act,
                                "subject": path, "at": "/hide"}),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip


def test_the_hide_page_lists_what_a_shell_never_has_and_a_click_changes_it(
    box, browser, tmp_path
):
    browser.open()
    got, text = browser.ask("GET", "/hide")
    text = html.unescape(text)
    assert got.status == 200 and "What your assistant’s shell never has" in text
    assert "Not in use: hide-shell and kart-shell are both off" in text
    assert 'name="subject"' in text and "Take this off the list" not in text
    taxes = tmp_path / "ta<x>es"  # a name is shown as words, never as markup
    taxes.mkdir()
    got, _ = hide_click(browser, "hide_add", str(taxes))
    assert got.status == 303 and got.getheader("Location") == "/hide"
    assert (runtime.state(box) / "hide.txt").read_text() == f"{taxes}\n"
    _, raw = browser.ask("GET", "/hide")
    assert "<x>" not in raw and "<script" not in own(raw)
    text = html.unescape(raw)
    assert f"Added. {taxes} isn't there" in text and f"<h2>{taxes}</h2>" in text
    assert "A folder" in text and text.count("Take this off the list") == 1
    runtime.call(box, "hooks", {"on": ["hide-shell"]}, door="pipe")
    hide_click(browser, "hide_remove", str(taxes))
    _, text = browser.ask("GET", "/hide")
    text = html.unescape(text)
    assert "Taken off." in text and "In use: hide-shell is on" in text
    assert (runtime.state(box) / "hide.txt").read_text() == ""
    hide_click(browser, "hide_add", "/")
    _, text = browser.ask("GET", "/hide")
    assert "Nothing was done:" in text and "whole machine" in html.unescape(text)
    assert kinds(box).count("seal") == 0  # a list beside the record, and no key


def test_the_hide_page_is_held_to_the_same_table(box, browser, tmp_path):
    got, text = browser.ask("GET", "/hide")  # no link opened yet
    assert got.status == 403
    got, _ = browser.click("hide_add", str(tmp_path), k="wrong")
    assert got.status == 403
    got, _ = browser.click("hide_add", str(tmp_path), origin="http://evil.example")
    assert got.status == 403
    assert not (runtime.state(box) / "hide.txt").exists()


def a_grant(box, where="/work/a", session="s1"):
    got = runtime.call(box, "grant", door="mcp", where=where, session=session)
    return got["seal"]


def test_home_says_first_whether_anything_needs_you(box, browser):
    browser.open()
    text = html.unescape(browser.page())
    head = text.split('<div class="home">')[1].split("</div></div>")[0]
    assert 'class="ring calm"' in head and "<h1>Nothing needs you.</h1>" in head
    assert "No assistant can read your files right now." in text
    assert "Nothing has left your files yet." in text
    a_scope(box)
    text = browser.page()
    assert 'class="ring waits"><b>1</b>' in text
    assert "<h1>1 thing needs you.</h1>" in text
    assert '<p class="count">A page to share.</p>' in text  # the count once, above
    assert '<p class="says">Signing gives this page' in text  # said as the button
    assert '<p class="says">A seal' not in text
    assert '<section class="card needs">' in text and "Sign: share this page" in text
    assert "<script" not in own(text)


def test_home_says_who_can_read_your_files_and_stop_ends_it(box, browser):
    from test_leave import seal

    subject = a_grant(box)
    seal(box, subject)
    assert runtime.granted(box, "/work/a", "s1")
    browser.open()
    text = html.unescape(browser.page())
    reading = text.split("Who can read your files now</p>")[1].split("</section>")[0]
    assert "<h2>1 session</h2>" in reading and "<b>a</b>" in reading
    assert "/work/a" in reading and ">Stop</button>" in reading
    got, _ = browser.click("stop", subject)
    assert got.status == 303 and got.getheader("Location") == "/"
    assert not runtime.granted(box, "/work/a", "s1")
    assert {"decline"}.isdisjoint(kinds(box))  # a stop is beside the record
    text = html.unescape(browser.page())
    assert "Stopped. That session can't read your files any more." in text
    assert "No assistant can read your files right now." in text


def test_a_declined_grant_is_never_said_to_be_open(box, browser):
    subject = a_grant(box)
    browser.open()
    browser.click("decline", subject, sure="yes")
    (g,) = runtime.call(box, "grants", door="pipe")["grants"]
    assert g["stands"] == "declined"
    assert "No assistant can read your files right now." in browser.page()


def test_home_lists_what_left_lately_newest_first(box, browser):
    from test_leave import seal

    for n in range(seal_page.LATELY + 2):
        runtime.call(box, "read", f"{FROST} {n}", door="mcp")
    subject = a_scope(box)
    seal(box, subject)
    runtime.call(box, "leave", door="mcp")
    browser.open()
    text = html.unescape(browser.page())
    lately = text.split("What has left lately</p>")[1].split("</section>")[0]
    lines = re.findall(r"<li>([^<]+)</li>", lately)
    assert len(lines) == seal_page.LATELY
    assert "the page you sealed: garden.md:1" in lines[0]  # the newest first
    shared = runtime.call(box, "shared", door="pipe")["lines"]
    assert f'<a href="/shared">Everything that has left ({len(shared)})</a>' in lately


def test_the_strip_is_one_line_and_leaves_a_note_for_home(box, browser):
    subject = a_scope(box)
    got, _ = browser.ask("GET", "/strip")
    assert got.status == 403  # held to the same table
    browser.open()
    got, text = browser.ask("GET", "/strip")
    assert got.status == 200
    assert "1 thing needs you · no assistant can read your files" in text
    assert '<meta http-equiv="refresh" content="60">' in text
    assert "<form" not in text and "<script" not in text
    assert "frame-ancestors 'none'" in got.getheader("Content-Security-Policy")
    browser.click("later", subject)
    browser.ask("GET", "/strip")
    assert "Set aside." in browser.page()  # the strip didn't take the note


def test_the_workshop_holds_every_page_past_home(box, browser):
    browser.open()
    home = browser.page()
    assert '<a href="/status">Workshop</a>' in home and 'class="sub"' not in home
    for href, title in seal_page.WORKSHOP.items():
        got, text = browser.ask("GET", href)
        assert got.status == 200
        assert "<strong>Workshop</strong>" in text
        sub = text.split('<nav class="sub">')[1].split("</nav>")[0]
        assert f"<strong>{html.escape(title)}</strong>" in sub
        assert sub.count("<a href=") == len(seal_page.WORKSHOP) - 1


def test_the_one_script_is_the_pages_own_file_and_writes_words_as_text(box, browser):
    got, _ = browser.ask("GET", "/app.js")
    assert got.status == 403  # held to the same table as every page
    browser.open()
    got, js = browser.ask("GET", "/app.js")
    assert got.status == 200 and got.getheader("Content-Type").startswith(
        "text/javascript"
    )
    assert js == seal_page.APP_JS
    for never in ("eval(", "new Function", "innerHTML", "outerHTML", "insertAdjacentHTML",
                  "document.write", "http://", "https://"):  # fmt: skip
        assert never not in js, never
    assert "frame-ancestors 'none'" in got.getheader("Content-Security-Policy")


def test_a_click_from_the_pages_script_is_answered_in_place(box, browser):
    subject = a_scope(box)
    browser.open()
    got, text = browser.click("later", subject, X_Want="json")
    assert got.status == 200 and got.getheader("Content-Type").startswith(
        "application/json"
    )
    assert json.loads(text) == {
        "said": "Set aside. Nothing was written on your record; it still waits, "
        "under “Set aside” below.",
        "refused": False,
    }
    assert "Set aside. Nothing was written" not in browser.page()  # said once, there
    got, text = browser.click("decline", subject, X_Want="json")  # no tick
    assert json.loads(text)["refused"] and "decline" not in kinds(box)
    got, _ = browser.click(
        "later", subject, X_Want="json", origin="http://evil.example"
    )
    assert got.status == 403  # the same table, asked as data or not


def test_you_can_ask_your_own_files_and_no_model_is_asked(box, browser):
    a_scope(box)  # a model's door read and proposed: its last read is kept
    kept = (runtime.state(box) / "last-read.json").read_text()
    got, _ = browser.ask("GET", "/ask?q=first+frost", X_Want="json")
    assert got.status == 403
    browser.open()
    got, text = browser.ask(
        "GET", "/ask?q=when+does+the+first+frost+come", X_Want="json"
    )
    assert got.status == 200
    card = json.loads(text)["html"]
    assert card.startswith('<section class="card answer">')
    assert (
        "by code, no model" in card
        and "garden.md:1</span></p>" in card
        and 'href="/file?at=garden.md%3A1#line"' in card
    )
    assert "late October" in card and "MOT" not in card
    assert (
        runtime.state(box) / "last-read.json"
    ).read_text() == kept  # a model's, as it was
    assert runtime.call(box, "ask", "frost", door="mcp")["code"] == "no_verb"
    assert runtime.call(box, "shared", door="pipe")["lines"][-1].endswith(
        "waiting on your seal"
    )
    _, text = browser.ask("GET", "/ask?q=what+colour+is+the+boat", X_Want="json")
    assert "Your files hold nothing on that." in json.loads(text)["html"]
    _, text = browser.ask(
        "GET", "/ask?q=%3Cscript%3Ex%3C%2Fscript%3E+frost", X_Want="json"
    )
    assert (
        "<script>" not in json.loads(text)["html"]
    )  # the question is words, never markup
    _, text = browser.ask(
        "GET", "/ask?q=when+does+the+first+frost+come"
    )  # no script: a page
    assert '<section class="card answer">' in text
    assert 'value="when does the first frost come"' in text


def test_the_page_looks_again_only_when_something_changed(box, browser):
    browser.open()
    _, first = browser.ask("GET", "/state")
    _, again = browser.ask("GET", "/state")
    assert json.loads(first) == json.loads(again)
    a_scope(box)
    _, after = browser.ask("GET", "/state")
    assert json.loads(after)["print"] != json.loads(first)["print"]


def test_your_projects_are_round_the_ring_lit_while_one_can_read(box, browser):
    from test_leave import seal

    seal(box, a_grant(box, "/work/garden", "s1"))
    a_grant(box, "/work/taxes", "s2")  # waits
    browser.open()
    text = browser.page()
    orbit = text.split('<ul class="orbit" aria-label="Your projects">')[1].split(
        "</ul>"
    )[0]
    assert '<li class="project lit" data-folder="/work/garden"' in orbit
    assert '<li class="project" data-folder="/work/taxes"' in orbit
    assert '<form class="ask" method="get" action="/ask" role="search">' in text


def add_task(browser, folder, words, **headers):
    form = {"k": browser.secret(), "act": "task_add", "subject": words, "for": folder}
    return browser.ask(
        "POST", "/act", urllib.parse.urlencode(form),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}", **headers,
    )  # fmt: skip


def test_a_project_is_a_room_to_work_in(box, browser):
    from test_leave import seal

    seal(box, a_grant(box, "/work/garden", "s1"))
    got, _ = browser.ask("GET", "/project?f=%2Fwork%2Fgarden")
    assert got.status == 403  # held to the same table
    browser.open()
    got, text = browser.ask("GET", "/project?f=%2Fwork%2Fgarden")
    assert got.status == 200
    text = html.unescape(text)
    assert "<h1>garden</h1>" in text and "A session can read your files here" in text
    assert "Nothing to do here yet." in text and 'name="act" value="task_add"' in text
    # where it stands, in a line: the small card in the room says this
    assert '<p class="says">An assistant can read here; nothing to do yet.</p>' in text
    got, _ = add_task(browser, "/work/garden", "Sort the seed list by month")
    assert (
        got.status == 303 and got.getheader("Location") == "/project?f=%2Fwork%2Fgarden"
    )
    text = html.unescape(browser.ask("GET", "/project?f=%2Fwork%2Fgarden")[1])
    assert "Added. It waits for your signature above" in text
    assert "Sort the seed list by month" in text and "Sign: do this" in text
    assert (
        '<p class="says">1 waiting on your signature; an assistant can read here'
        in text
    )
    (t,) = runtime.call(box, "tasks", door="pipe")["tasks"]
    assert t["for"] == "/work/garden" and t["stands"] == "waiting on your seal"
    assert "seal" not in kinds(box)[-1:]  # waiting: nothing sealed for the person


def test_a_task_is_dropped_by_the_person_and_no_key_is_asked(box, browser):
    from test_leave import seal

    browser.open()
    add_task(browser, "/work/garden", "Find the frost dates")
    (t,) = runtime.call(box, "tasks", door="pipe")["tasks"]
    seal(box, runtime.tasks_known(box)[t["id"]]["seal"])
    got, text = browser.click("task_drop", t["id"], X_Want="json")
    assert json.loads(text) == {
        "said": "Dropped. No assistant is given it now.",
        "refused": False,
    }
    (t,) = runtime.call(box, "tasks", door="pipe")["tasks"]
    assert t["stands"] == "dropped"
    _, text = browser.click("task_drop", "not-a-task", X_Want="json")
    assert json.loads(text)["refused"]


def test_a_click_goes_back_to_its_project_and_nowhere_else(box, browser):
    browser.open()
    subject = a_scope(box)
    form = {"k": browser.secret(), "act": "later", "subject": subject,
            "at": "/project?f=%2Fwork%2Fa%0d%0aSet-Cookie:%20x=1"}  # fmt: skip
    got, _ = browser.ask(
        "POST", "/act", urllib.parse.urlencode(form),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip
    assert got.status == 303 and got.getheader("Set-Cookie") is None
    assert (
        got.getheader("Location") == "/project?f=%2Fwork%2Fa%0D%0ASet-Cookie%3A%20x%3D1"
    )
    form["at"] = "https://evil.example/"
    got, _ = browser.ask(
        "POST", "/act", urllib.parse.urlencode(form),
        Content_Type="application/x-www-form-urlencoded",
        Origin=f"http://127.0.0.1:{browser.port}",
    )  # fmt: skip
    assert got.getheader("Location") == "/"


def test_what_is_coming_up_is_made_by_code_from_your_files(box, browser):
    (box.parent / "pile" / "plans.md").write_text(
        f"TODO: ring the plumber about the boiler\n{time.strftime('%Y-%m-%d')} dentist at 10:30\n"
    )
    browser.open()
    home = browser.page()
    assert 'data-load="/coming"' in home  # filled after the page opens
    got, text = browser.ask("GET", "/coming", X_Want="json")
    card = json.loads(text)["html"]
    assert card.startswith('<section class="card coming">')
    assert "ring the plumber" in card and "plans.md" in card
    got, text = browser.ask("GET", "/coming")  # without the page's script: a page
    assert got.status == 200 and "Coming up, and to do" in text


def test_your_projects_include_one_with_only_a_task(box, browser):
    browser.open()
    add_task(browser, "/work/roof", "Get a second quote")
    assert 'data-folder="/work/roof"' in browser.page()


def test_a_passage_says_which_of_your_words_it_doesnt_hold(box):
    """The kernel serves a passage holding half the question's words. On
    your own question, each passage says the words it lacks (osier's
    `lacks`, by Willow's why-not), so one served on the ordinary half shows
    as that. What is served, and its order, are the kernel's own."""
    got = runtime.ask_own(box, "when is the frost party")
    (p,) = got["passages"]
    assert p["where"] == "garden.md:1" and p["lacks"] == ["party"]
    card = seal_page.answer_card("when is the frost party", got)
    assert "doesn’t hold “party”" in card
    whole = runtime.ask_own(box, "when does the first frost come")
    assert whole["passages"][0]["lacks"] == []
    assert "doesn’t hold" not in seal_page.answer_card("q", whole)
    assert [q["where"] for q in got["passages"]] == [
        s["where"]
        for s in json.loads(runtime.bite(box, "when is the frost party").stdout)[
            "served"
        ]
    ]
    assert not list(runtime.state(box).glob("bite.*.json"))  # handed over, then gone


# What an assistant wrote up, read as a page on the shelf and told on Home.
HOSTILE = (
    "# Tonight <script>alert(1)</script>\n\n"
    "- <img src=x onerror=alert(2)> and **<b onclick=alert(3)>bold</b>**\n"
    "- `<script>alert(4)</script>` and [a link](javascript:alert(5))\n"
    "1. javascript:alert(6)\n\n"
    "## Then *</h2><script>x</script>*\n"
    "```\n<script>alert(7)</script> **not bold**\n```\n"
)


def shelve(box, folder, name, text, session="s1"):
    folder.mkdir(exist_ok=True)
    sent = {
        "hook_event_name": "SessionStart",
        "session_id": session,
        "cwd": str(folder),
    }
    runtime.note_session(box, sent)
    got = runtime.call(box, "shelf_add", {"name": name, "text": text}, door="mcp",
                       where=str(folder))  # fmt: skip
    assert got["state"] == "shelved", got
    return got["name"]


def test_an_assistants_words_are_read_as_a_page_and_never_as_markup():
    out = seal_page.as_page(HOSTILE)
    assert "<script" not in out and "<img" not in out and "<b " not in out
    assert "onerror=alert" not in out.replace("&lt;img src=x onerror=alert(2)&gt;", "")
    for escaped in ("&lt;script&gt;alert(1)&lt;/script&gt;",
                    "&lt;img src=x onerror=alert(2)&gt;",
                    "<strong>&lt;b onclick=alert(3)&gt;bold&lt;/b&gt;</strong>",
                    "<code>&lt;script&gt;alert(4)&lt;/script&gt;</code>",
                    "&lt;script&gt;alert(7)&lt;/script&gt; **not bold**"):  # fmt: skip
        assert escaped in out
    # nothing is ever a link, so a `javascript:` address is only characters
    assert "<a " not in out and "href" not in out
    assert (
        "[a link](javascript:alert(5))" in out and "<li>javascript:alert(6)</li>" in out
    )
    assert out.startswith("<h2>Tonight &lt;script&gt;")
    assert "<ol><li>javascript:alert(6)</li></ol>" in out
    assert "<h3>Then *&lt;/h2&gt;&lt;script&gt;x&lt;/script&gt;*</h3>" in out
    assert out.count("<pre>") == 1 and out.count("</pre>") == 1
    # nothing a person typed has a tag but the ones made here
    tags = set(re.findall(r"</?([a-z0-9]+)", out))
    assert tags <= {"h2", "h3", "h4", "p", "ul", "ol", "li", "strong", "code", "pre"}


def test_plain_words_and_odd_markdown_still_read_fine():
    assert seal_page.as_page("Just a line.\nAnd another.\n\nA second paragraph.") == (
        "<p>Just a line.\nAnd another.</p><p>A second paragraph.</p>"
    )
    assert seal_page.as_page("#hashtag and ** unfinished and `open") == (
        "<p>#hashtag and ** unfinished and `open</p>"
    )
    assert seal_page.as_page("") == ""
    got = seal_page.as_page("```\nnever closed <b>")
    assert got == "<pre>never closed &lt;b&gt;</pre>"
    assert seal_page.as_page("- one\n- two\ntext after") == (
        "<ul><li>one</li><li>two</li></ul><p>text after</p>"
    )
    # bold reaches across a code span; code itself is never read for bold
    assert seal_page.as_page("**bold `code **x** ` here** end") == (
        "<p><strong>bold <code>code **x** </code> here</strong> end</p>"
    )
    assert seal_page.as_page("a\x000\x00b `<i>`") == "<p>a0b <code>&lt;i&gt;</code></p>"


def test_a_shelf_item_named_md_is_a_page_and_any_other_is_shown_as_it_is(
    box, browser, tmp_path
):
    folder = tmp_path / "garden"
    page = shelve(box, folder, "tonight.md", HOSTILE)
    txt = shelve(box, folder, "notes.txt", "# not a heading\n<script>x</script>")
    browser.open()
    where = "/shelf?f=" + urllib.parse.quote(str(folder), safe="")
    got, text = browser.ask("GET", f"{where}&name={page}")
    assert got.status == 200
    assert '<div class="said"><h2>Tonight &lt;script&gt;' in text
    assert "<script>alert" not in text and "<img src=x" not in text
    assert "It is its words, not your files." in text
    got, text = browser.ask("GET", f"{where}&name={txt}")
    assert "<pre># not a heading\n&lt;script&gt;x&lt;/script&gt;</pre>" in text
    assert "<h2># not" not in text and 'class="said"' not in text
    # served as /shelf always was: not without the page's own cookie
    stranger = Browser(browser.server, browser.link.geturl())
    got, _ = stranger.ask("GET", f"{where}&name={page}")
    assert got.status == 403
    assert "<script>" not in got.getheader("Content-Security-Policy", "")
    csp = browser.ask("GET", f"{where}&name={page}")[0].getheader(
        "Content-Security-Policy"
    )
    assert "script-src 'self'" in csp


def test_home_tells_what_an_assistant_wrote_up_under_what_waits_on_you(
    box, browser, tmp_path
):
    browser.open()
    assert "What your assistant wrote up" not in browser.page()  # none: no card
    garden, roof = tmp_path / "garden", tmp_path / "roof"
    shelve(box, garden, "old.md", "# Old note\n\nx", session="sess-old-111111")
    shelve(box, garden, "week.md", "# The **week** <i>in</i> the garden\n\n- done\n",
           session="abcdef0123456789")  # fmt: skip
    shelve(box, garden, "data.json", '{"a": 1}')
    shelve(box, roof, "plain.md", "No heading here, only words.\n")
    shelve(box, tmp_path / "taxes", "list.txt", "not a page")
    runtime.call(box, "read", FROST, door="mcp")
    runtime.call(box, "propose", door="mcp")  # something waits on the person's seal
    text = browser.page()
    assert text.index('class="ring waits"') < text.index("What your assistant wrote up")
    assert text.index('class="card needs"') < text.index("What your assistant wrote up")
    card = text.split('<section class="card wrote">')[1].split("</section>")[0]
    assert card.count("<li>") == 2  # a project's newest .md; taxes has none
    assert "Your assistant wrote up <b>garden</b>: " in card
    assert (
        "The week &lt;i&gt;in&lt;/i&gt; the garden</a>" in card
    )  # its first # line, escaped
    assert "old.md" not in card and "data.json" not in card and "list.txt" not in card
    assert "Your assistant wrote up <b>roof</b>: " in card and "plain.md" in card
    assert (
        "session abcdef01" in card
        and "its words about its own work, not your files" in card
    )
    link = re.search(r'href="(/shelf\?[^"]+)"', card).group(1)
    got, page = browser.ask("GET", html.unescape(link))
    assert got.status == 200 and "<h2>" in page
    assert "<i>in</i>" not in text


def test_home_shows_a_few_write_ups_at_most_newest_first(box, browser, tmp_path):
    for n in range(5):
        shelve(box, tmp_path / f"p{n}", "w.md", f"# Page {n}\n")
        card = runtime.shelf_card(*[c for _, c in [runtime.shelf_at(box, str(tmp_path / f"p{n}"))]], str(tmp_path / f"p{n}"))  # fmt: skip
        card["items"]["w.md"]["ts"] = f"2026-12-0{n + 1}T10:00:00Z"
        runtime.shelf_at(box, str(tmp_path / f"p{n}"))[1].write_text(json.dumps(card))
    browser.open()
    cardtext = (
        browser.page().split('<section class="card wrote">')[1].split("</section>")[0]
    )
    names = re.findall(r"wrote up <b>(p\d)</b>", cardtext)
    assert names == ["p4", "p3", "p2"]


def test_a_new_write_up_changes_what_home_looks_again_for(box, browser, tmp_path):
    browser.open()
    _, first = browser.ask("GET", "/state")
    shelve(box, tmp_path / "garden", "week.md", "# A week\n")
    _, after = browser.ask("GET", "/state")
    assert json.loads(after)["print"] != json.loads(first)["print"]
    assert json.loads(after) == {
        **json.loads(first),
        "print": json.loads(after)["print"],
    }


def test_reading_a_write_up_decides_nothing_and_seals_nothing(box, browser, tmp_path):
    shelve(box, tmp_path / "garden", "week.md", "# A week\n")
    browser.open()
    before = kinds(box)
    browser.page()
    browser.ask(
        "GET",
        "/shelf?f="
        + urllib.parse.quote(str(tmp_path / "garden"), safe="")
        + "&name=week.md",
    )
    assert "seal" not in kinds(box)[len(before) :]
    assert not runtime.call(box, "waiting", door="page")["waiting"]
