"""A box with a key pair (the kernel's `pair`, then `rekey`): what the
runtime hides, refuses and says of the key holds for both secrets while
there are two, and a seal by the person's click is a signed one. The keys
here are test keys, named so that nothing knows them by their name."""

import json
import subprocess
import threading
import zipfile
from pathlib import Path

import pytest

import runtime
import seal_page
import set_up as setup
from test_seal_page import Browser, a_scope
from test_seal_prompt import CONFIRMED, asked, clicks, context
from test_seal_prompt import run as prompt

FROST = "when does the first frost come"


def kernel(box, verb, *more):
    run = runtime.willow("kernel.py", verb, "--box", str(box), *more)
    assert run.returncode == 0, run.stderr
    return run


def rows(box):
    return [json.loads(x) for x in (box / "record.jsonl").read_text().splitlines()]


@pytest.fixture
def paired(tmp_path):
    """(the box, the secret it was made with, the private half): one seal
    under the old secret, then the kernel's pair. Not yet rekeyed, so the
    box names two secrets."""
    pile = tmp_path / "pile"
    pile.mkdir()
    (pile / "garden.md").write_text(
        "The first frost comes in late October, so the dahlias come up then.\n"
    )
    (pile / "car.md").write_text("The car's MOT is due on the 3rd of March.\n")
    box, old, new = tmp_path / "box", tmp_path / "old-one", tmp_path / "new-half"
    kernel(box, "init", "--pile", str(pile), "--key", str(old))
    kernel(box, "seal", a_scope(box))
    kernel(box, "pair", "--key", str(new))
    for memo in (runtime.OWED, runtime.ASKED, runtime.REMEMBERED):
        memo.clear()
    return box, old.resolve(), new.resolve()


def test_the_box_names_two_secrets_until_rekey_and_then_one(paired):
    box, old, new = paired
    assert runtime.key_files(box) == [new, old]
    kernel(box, "rekey")
    assert runtime.key_files(box) == [new]
    assert runtime.key_files(box.parent / "no-box") == []


def test_neither_secret_is_named_as_a_skill_nor_listed_in_one(paired, tmp_path):
    box, old, new = paired
    for key in (old, new):
        got = runtime.call(
            box, "skill_add", {"name": "k", "path": str(key)}, door="pipe"
        )
        assert got["state"] == "refused", got
        assert runtime.skill_words(box, key)[0] is None
    # a folder that holds them both lists what else is in it, and neither
    (tmp_path / "notes.md").write_text("Dahlias come up after the frost.\n")
    listed = set(runtime.skill_files(box, tmp_path))
    assert "notes.md" in listed and listed.isdisjoint({old.name, new.name})


def test_hide_shell_takes_both_secrets_away(paired):
    box, old, new = paired
    gone, _ = runtime.hide_places(box)
    assert {old, new} <= set(gone)


def test_kart_shell_is_told_to_hide_the_old_secret_too(paired, tmp_path, monkeypatch):
    """Willow's kart hides the box's key by itself; the secret from before
    the pair goes on the list the runtime hands it."""
    box, old, _ = paired
    ran = []

    def stand_in(argv, **more):
        ran.append(argv)
        return subprocess.CompletedProcess(argv, 0, '{"exit": 0}', "")

    monkeypatch.setattr(runtime.subprocess, "run", stand_in)
    project = tmp_path / "work"
    project.mkdir()
    runtime.kart_shell(box, str(project), str(project), "true", 5)
    (argv,) = ran
    assert str(old) in argv[argv.index("--hide") + 1].split(",")


def test_managed_settings_refuse_both_secrets(paired):
    box, old, new = paired
    doc = setup.managed(box)
    for key in (old, new):
        assert {f"Read(/{key})", f"Edit(/{key})"} <= set(doc["permissions"]["deny"])
        if "sandbox" in doc:
            files = doc["sandbox"]["filesystem"]
            assert str(key) in files["denyRead"] and str(key) in files["denyWrite"]


def test_setup_says_this_account_while_it_can_read_either(paired, monkeypatch):
    box, old, new = paired
    assert setup.keys_reader([new, old]) == "this account"
    real = setup.key_reader
    monkeypatch.setattr(
        setup, "key_reader", lambda k: "another account" if k == new else real(k)
    )
    # the private half out of reach is not enough while the old secret is not
    assert setup.keys_reader([new, old]) == "this account"
    assert setup.keys_reader([new]) == "another account"
    assert setup.keys_reader([]) == ""


def test_a_click_on_the_seal_page_signs_and_the_older_seal_still_stands(paired):
    box, _, _ = paired
    runtime.call(box, "read", "when is the MOT due", door="mcp")
    subject = runtime.call(box, "propose", door="mcp")["seal"]
    server, link = seal_page.serve(box)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        browser = Browser(server, link)
        browser.open()
        got, _ = browser.click("seal", subject)
        assert got.status == 303
    finally:
        server.shutdown()
        server.server_close()
    seals = [r for r in rows(box) if r["kind"] == "seal"]
    assert "proof" in seals[0] and "sig" not in seals[0]  # from before the pair
    assert "sig" in seals[-1] and "proof" not in seals[-1]
    kernel(box, "verify")
    assert runtime.call(box, "leave", door="mcp")["state"] == "left"


def test_a_page_that_is_not_the_keyholders_says_whose_the_key_is(paired, monkeypatch):
    """With the key in an account of its own, the page started from the
    person's account can't seal, and says which account can."""
    import os
    import pwd

    box, _, new = paired
    assert runtime.account_holding_key(box) == ""  # this account reads it
    runtime.call(box, "read", "when is the MOT due", door="mcp")
    subject = runtime.call(box, "propose", door="mcp")["seal"]
    real = os.access
    monkeypatch.setattr(
        os, "access", lambda p, mode, **k: Path(p) != new and real(p, mode, **k)
    )
    me = pwd.getpwuid(new.parent.stat().st_uid).pw_name
    assert runtime.account_holding_key(box) == me
    new.chmod(0o000)  # as another account's key reads from here
    try:
        got = seal_page.decide(box, "seal", subject)
    finally:
        new.chmod(0o600)
    if os.getuid():  # an administrator reads any file
        assert got["state"] == "refused" and f"the account {me}" in got["why"]
        assert "sig" not in rows(box)[-1]


def test_the_desktop_dialog_signs_a_sessions_yes(paired, tmp_path):
    box, _, _ = paired
    subject = asked(box)
    got = prompt(box, subject, clicks(tmp_path, CONFIRMED))
    assert got.returncode == 0 and got.stdout.strip() == f"sealed {subject}", got.stderr
    assert "sig" in [r for r in rows(box) if r["kind"] == "seal"][-1]
    assert context(box)["state"] == "left"


def test_after_rekey_a_question_is_answered_with_no_secret_to_read(paired):
    """What account A waits on: once the box has crossed, asking and checking
    read no key at all. Both files gone stands in for an account that can't
    read them; only a seal would need the private half."""
    box, old, new = paired
    kernel(box, "rekey")
    old.unlink()
    new.unlink()
    kernel(box, "verify")
    # the page sealed before the pair, vouched for by the rekey row's signature
    assert runtime.call(box, "read", FROST, door="mcp")["state"] == "sealed"
    assert runtime.call(box, "waiting", door="pipe")["state"] == "empty"
    assert runtime.call(box, "leave", door="mcp")["state"] == "left"


def test_no_backup_holds_either_secret(paired, tmp_path_factory):
    box, old, new = paired
    usb = tmp_path_factory.mktemp("usb")
    got = runtime.call(box, "backup", str(usb), door="pipe")
    assert got["state"] == "kept", got
    secrets = [k.read_bytes().strip() for k in (old, new)]
    for name in (got["box"], got["runtime"]):
        with zipfile.ZipFile(usb / name) as z:
            for n in z.namelist():
                assert not any(s in z.read(n) for s in secrets)


def test_a_backup_beside_either_secret_is_refused(paired, tmp_path):
    box, old, new = paired
    away = tmp_path / "elsewhere"
    away.mkdir()
    moved = away / "old-one"
    old.rename(moved)
    cfg = json.loads((box / "kernel.json").read_text())
    cfg["old_key"] = str(moved)
    (box / "kernel.json").write_text(json.dumps(cfg, sort_keys=True) + "\n")
    for folder in (new.parent, away):
        got = runtime.call(box, "backup", str(folder), door="pipe")
        assert got["state"] == "refused", (folder, got)
    assert Path(moved).is_file()
