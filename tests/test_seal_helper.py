"""The keyholder's helper: it seals on the person's word and on nothing
else, from a copy of this code only an administrator writes. Here one
account stands in for both, with a test key: never a real one."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

import runtime
import seal_helper
import seal_page
import set_up as setup

FROST = "when does the first frost come"
WORD = "nine green dahlias"
ROOT = Path(__file__).resolve().parents[1]


def a_scope(box):
    runtime.call(box, "read", FROST, door="mcp")
    return runtime.call(box, "propose", door="mcp")["seal"]


def kinds(box):
    rows = (box / "record.jsonl").read_text().splitlines()
    return [json.loads(r)["kind"] for r in rows]


def pin():
    return runtime.willow_pin.load(runtime.PIN)["commit"]


@pytest.fixture
def word_at(tmp_path):
    at = tmp_path / "word"
    assert seal_helper.set_word(at, WORD, rounds=1000) == ""
    return at


def test_a_word_is_kept_only_as_what_it_weighs_to(tmp_path):
    at = tmp_path / "word"
    assert "8 characters" in seal_helper.set_word(at, "short")
    assert not at.exists()
    assert seal_helper.set_word(at, WORD, rounds=1000) == ""
    assert WORD not in at.read_text() and set(json.loads(at.read_text())) == {
        "salt", "rounds", "sum",
    }  # fmt: skip
    if os.name == "posix":
        assert at.stat().st_mode & 0o777 == 0o600
    assert seal_helper.word_is(at, WORD)
    for other in (WORD + " ", "", None, 7, WORD.upper()):
        assert not seal_helper.word_is(at, other)
    assert not seal_helper.word_is(tmp_path / "none", WORD)
    if os.name == "posix":  # one others can read is one they can guess against
        at.chmod(0o644)
        assert not seal_helper.word_is(at, WORD)
    said = iter([WORD, WORD, WORD, "another one"])
    assert seal_helper.asked_twice(lambda _: next(said)) == (WORD, "")
    assert seal_helper.asked_twice(lambda _: next(said))[0] == ""


def test_a_wrong_word_seals_nothing_and_the_wait_doubles(box, word_at):
    subject = a_scope(box)
    now = [0.0]
    wrong = seal_helper.Wrong(clock=lambda: now[0])
    before = kinds(box)
    ask = {"act": "seal", "seal": subject, "pin": pin()}
    for n, wait in ((1, 2), (2, 4), (3, 8)):
        got = seal_helper.answer(box, {**ask, "word": "not the word"}, word_at, wrong)
        assert (
            got["state"] == "refused" and got["wrong_word"] and wrong.waiting() == wait
        )
        # while it waits not even the right word is heard
        got = seal_helper.answer(box, {**ask, "word": WORD}, word_at, wrong)
        assert got["state"] == "refused" and f"{wait} s" in got["why"]
        now[0] += wait
    for _ in range(20):
        wrong.again()
    assert wrong.waiting() == seal_helper.LONGEST_WAIT
    now[0] += seal_helper.LONGEST_WAIT
    assert kinds(box) == before
    got = seal_helper.answer(box, {**ask, "word": WORD}, word_at, wrong)
    assert got["state"] == "sealed" and kinds(box)[-1] == "seal"
    assert wrong.waiting() == 0 and wrong.n == 0


def test_it_seals_only_what_waits_and_only_on_this_codes_pin(box, word_at):
    subject = a_scope(box)
    wrong = seal_helper.Wrong()
    before = kinds(box)
    right = {"act": "seal", "seal": subject, "word": WORD, "pin": pin()}
    for bad in (None, [], "seal", {**right, "act": "later"}, {**right, "act": "stop"},
                {**right, "seal": "proposal:xyz"}, {**right, "seal": 7},
                {k: v for k, v in right.items() if k != "seal"}):  # fmt: skip
        assert seal_helper.answer(box, bad, word_at, wrong)["state"] == "refused"
    got = seal_helper.answer(box, {**right, "pin": "0" * 40}, word_at, wrong)
    assert got["state"] == "refused" and got["stale"]
    other = {**right, "seal": "proposal:" + "a" * 64}
    got = seal_helper.answer(box, other, word_at, wrong)
    assert got == {"state": "refused", "why": "that isn't waiting on your seal"}
    assert kinds(box) == before and wrong.n == 0
    got = seal_helper.answer(box, {**right, "act": "decline"}, word_at, wrong)
    assert got["state"] == "declined" and kinds(box)[-1] == "decline"


def pinentry(tmp_path, answer):
    """A pinentry that says what a real one says to GETPIN."""
    f = tmp_path / f"pinentry-{abs(hash(answer))}"
    f.write_text(
        "#!/bin/sh\necho 'OK Pleased to meet you'\n"
        "while read -r line; do\n"
        f'  echo "$line" >> {tmp_path / "asked.txt"}\n'
        '  case "$line" in\n'
        f"    GETPIN) {answer} ;;\n"
        "    BYE) echo OK; exit 0 ;;\n"
        "    *) echo OK ;;\n"
        "  esac\ndone\n"
    )
    f.chmod(0o755)
    return str(f)


def test_the_word_is_asked_in_the_desktops_own_dialog(tmp_path, monkeypatch):
    if os.name != "posix":
        return
    typed = pinentry(tmp_path, "echo 'D nine green%25 dahlias'; echo OK")
    monkeypatch.setattr(seal_page, "PINENTRIES", (typed,))
    assert (
        seal_page.word_asked("Seal this page?\nIt is yours.") == "nine green% dahlias"
    )
    asked = (tmp_path / "asked.txt").read_text()
    assert "SETDESC Seal this page?%0AIt is yours." in asked and "GETPIN" in asked
    for answer in ("echo 'ERR 83886179 Operation cancelled'", "echo OK", "exit 1"):
        monkeypatch.setattr(seal_page, "PINENTRIES", (pinentry(tmp_path, answer),))
        assert seal_page.word_asked("Seal?") is None, answer
    monkeypatch.setattr(seal_page, "PINENTRIES", (str(tmp_path / "none"),))
    assert seal_page.word_asked("Seal?") is None


def test_with_no_helper_a_click_is_carried_out_here_as_ever(box, monkeypatch):
    """A record whose key this account reads has no helper to hand to, and
    is never asked for a word."""
    monkeypatch.setattr(seal_page, "word_asked", lambda what: 1 / 0)
    assert runtime.helper_for(box) is None
    assert seal_page.decide(box, "seal", a_scope(box))["state"] == "sealed"


@pytest.fixture
def installed(box, tmp_path, monkeypatch):
    """The helper put where setup puts it (a folder standing in for the
    administrator's), and run from that copy alone."""
    if os.name != "posix":
        pytest.skip("a socket by a path")
    monkeypatch.setattr(setup, "LIB", tmp_path / "lib")
    monkeypatch.setattr(setup, "UNITS", tmp_path / "units")
    (tmp_path / "units").mkdir()
    said = setup.write_helper(box, "keeper9")
    assert not said[0].startswith("refused"), said
    short = Path(tempfile.mkdtemp(prefix="mcp-"))  # a socket's path is short
    word = short / "word"
    assert seal_helper.set_word(word, WORD, rounds=1000) == ""
    lib = tmp_path / "lib"
    ran = subprocess.Popen(
        [sys.executable, "-E", "-s", "-B", str(lib / "code" / "seal_helper.py"),
         "--box", str(box), "--socket", str(short / "s"), "--word", str(word)],
        env={"WILLOW": str(lib / "willow"), "PATH": os.environ.get("PATH", "")},
        cwd="/", stderr=subprocess.PIPE, text=True,
    )  # fmt: skip
    for _ in range(100):
        if (short / "s").exists() or ran.poll() is not None:
            break
        time.sleep(0.1)
    assert ran.poll() is None, ran.stderr.read()
    monkeypatch.setattr(runtime, "helper_for", lambda b: short / "s")
    yield lib, short / "s"
    ran.terminate()
    ran.wait(10)
    shutil.rmtree(short, ignore_errors=True)


def test_the_page_hands_a_seal_to_the_helper_with_the_word(
    box, installed, tmp_path, monkeypatch
):
    lib, at = installed
    # what runs is the copy, whole: this code and the pinned Willow, no more
    assert (lib / "code" / "runtime.py").read_bytes() == (
        ROOT / "runtime.py"
    ).read_bytes()
    assert (lib / "code" / "doors" / "pipe.py").is_file()
    assert not runtime.willow_pin.problems(
        lib / "willow", lib / "code" / "willow.pin.json"
    )
    unit = (tmp_path / "units" / "keeper9-seal.service").read_text()
    assert "User=keeper9" in unit and f"--box {box.resolve()}" in unit
    assert str(lib / "code" / "seal_helper.py") in unit and str(ROOT) not in unit
    assert at.stat().st_mode & 0o777 == 0o660
    subject = a_scope(box)
    before = kinds(box)
    said = []
    monkeypatch.setattr(seal_page, "word_asked", lambda what: said.append(what))
    got = seal_page.decide(box, "seal", subject)  # Not now in the dialog
    assert got["state"] == "refused" and "still waits" in got["why"]
    assert "Allow this" in said[0] and kinds(box) == before
    monkeypatch.setattr(seal_page, "word_asked", lambda what: "a wrong word")
    got = seal_page.decide(box, "seal", subject)
    assert got["state"] == "refused" and got["wrong_word"] and kinds(box) == before
    time.sleep(2.1)  # the wait after one wrong word
    monkeypatch.setattr(seal_page, "word_asked", lambda what: WORD)
    got = seal_page.decide(box, "seal", subject)
    assert got["state"] == "sealed", got
    assert kinds(box)[-1] == "seal"
    # what isn't a seal or a decline never goes to the helper or asks a word
    monkeypatch.setattr(seal_page, "word_asked", lambda what: 1 / 0)
    seal_page.decide(box, "later", subject)
    got = seal_page.decide(box, "seal", "proposal:" + "b" * 64)
    assert got["state"] == "refused"


def test_a_helper_that_is_gone_is_said_plainly(box, tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "helper_for", lambda b: tmp_path / "no-socket")
    monkeypatch.setattr(seal_page, "word_asked", lambda what: WORD)
    got = seal_page.decide(box, "seal", a_scope(box))
    assert got["state"] == "refused" and "didn't answer" in got["why"]
    assert kinds(box)[-1] != "seal"


def test_it_refuses_to_start_for_an_account_that_holds_no_key(box, tmp_path):
    run = subprocess.run(
        [sys.executable, str(ROOT / "seal_helper.py"), "--box", str(tmp_path)],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert run.returncode == 2 and "isn't a record" in run.stderr
    run = subprocess.run([sys.executable, str(ROOT / "seal_helper.py")],
                         capture_output=True, text=True, check=False)  # fmt: skip
    assert run.returncode == 2
