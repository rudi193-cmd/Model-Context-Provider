"""Setup checks, prints what to paste, and with --write finishes a client."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import runtime  # noqa: E402
import set_up as setup  # noqa: E402


def run(*argv):
    p = subprocess.run([sys.executable, str(ROOT / "set_up.py"), *map(str, argv)],
                       capture_output=True, text=True, check=False)  # fmt: skip
    return p.returncode, p.stdout + p.stderr


def a_stack(tmp_path, box, n=1):
    """Willow's UI's layout: STACK/mine/FOLDER/box."""
    stack = tmp_path / "stack"
    for i in range(n):
        (stack / "mine" / f"folder{i}").mkdir(parents=True)
        (stack / "mine" / f"folder{i}" / "box").symlink_to(box)
    return stack


def test_one_record_under_a_stack_is_found_checked_and_printed(box, tmp_path):
    code, out = run("--stack", a_stack(tmp_path, box))
    assert code == 0, out
    assert (
        "ok  your record" in out
        and "claude mcp add --scope user model-context-provider -e WILLOW=" in out
    )


def test_several_records_are_listed_to_choose_from(box, tmp_path):
    code, out = run("--stack", a_stack(tmp_path, box, 2))
    assert code == 42 and out.count("python set_up.py --box") == 2


def test_no_record_yet_says_to_press_start(tmp_path):
    (tmp_path / "stack" / "mine").mkdir(parents=True)
    code, out = run("--stack", tmp_path / "stack")
    assert code == 42 and "Start it" in out


def test_a_broken_record_stops_setup_before_anything_is_printed(box):
    (box / "record.jsonl").write_text("not a record\n")
    code, out = run("--box", box)
    assert code == 2 and "NO  your record" in out and "claude mcp add" not in out


def test_naming_a_model_off_this_machine_is_refused_and_nothing_written(box):
    code, _ = run("--box", box, "--model", "https://far.example/v1", "m")
    assert code == 2 and not (runtime.state(box) / "model.json").exists()


def test_a_model_on_another_machine_of_theirs_is_told_to_tunnel_it(box):
    code, out = run("--box", box, "--model", "http://192.168.1.20:11434/v1", "m")
    assert code == 2 and not (runtime.state(box) / "model.json").exists()
    assert "tunnel it" in out and "ExitOnForwardFailure=yes" in out
    # the port it names is one nothing else uses, and naming it is allowed
    assert "-L 21434:localhost:11434" in out
    code, _ = run("--box", box, "--model", "http://127.0.0.1:21434/v1", "m")
    assert code == 0


def test_naming_a_model_on_this_machine_writes_model_json(box):
    code, out = run("--box", box, "--model", "http://127.0.0.1:11434/v1", "gemma3:4b")
    assert code == 0, out
    doc = json.loads((runtime.state(box) / "model.json").read_text())
    assert doc == {"url": "http://127.0.0.1:11434/v1", "model": "gemma3:4b"}


def test_what_it_says_to_paste_starts_a_door_that_answers(box):
    """Cursor's JSON, started exactly as Cursor would start it."""
    import hosts as hosts_mod

    entry = hosts_mod.places("cursor", box, sys.executable)[0][2]["mcpServers"][
        "model-context-provider"
    ]
    env = {**os.environ, **entry["env"]}
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]  # fmt: skip
    p = subprocess.run([entry["command"], *entry["args"]], env=env, check=False,
                       input="".join(json.dumps(m) + "\n" for m in msgs),
                       capture_output=True, text=True)  # fmt: skip
    listed = json.loads(p.stdout.splitlines()[1])["result"]["tools"]
    offered = runtime.call(box, "tools", door="mcp")["tools"]
    assert [t["name"] for t in listed] == [t["name"] for t in offered]


def test_paste_names_cursor_and_the_other_hosts(box):
    out = setup.paste(box)
    assert "### Cursor (`cursor`)" in out
    assert "~/.cursor/mcp.json" in out
    assert "--write cursor" in out
    for name in ("copilot", "codex-cli", "gemini-cli", "opencode", "windsurf", "zed"):
        assert f"`{name}`" in out


def test_setup_without_write_writes_nothing_of_the_clients(box, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    run("--box", box)
    assert list((tmp_path / "home").iterdir()) == []


def test_write_cursor_finishes_setup(box, tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    code, out = run("--box", box, "--write", "cursor")
    assert code == 0, out
    assert (home / ".cursor" / "mcp.json").is_file()
    assert (home / ".cursor" / "hooks.json").is_file()
    assert "wrote" in out


def test_the_hooks_it_says_to_paste_include_the_session_door(box):
    text = setup.paste(box).split("2. The hooks")[1].split("\n\n3. Cursor")[0]
    hooks = json.loads(text[text.index("{") :])["hooks"]
    (start,) = hooks["SessionStart"][0]["hooks"]
    (end,) = hooks["SessionEnd"][0]["hooks"]
    assert "doors/session.py" in start["command"] and start["command"] == end["command"]
    assert end["timeout"] == 60
    assert "doors/hook.py" in hooks["UserPromptSubmit"][0]["hooks"][0]["command"]


def test_setup_says_so_when_willow_is_not_the_pinned_one(box, tmp_path, monkeypatch):
    monkeypatch.setattr(runtime, "PIN", tmp_path / "no-pin.json")
    rows = setup.check(box)
    assert rows[-1][0] == "Willow is the pinned one" and rows[-1][1] is False
    assert "your record" not in [r[0] for r in rows]
    monkeypatch.undo()
    assert ("Willow is the pinned one", True) in [r[:2] for r in setup.check(box)]


def test_write_command_saves_the_persons_door_and_never_writes_over_another(
    box, tmp_path, monkeypatch
):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    code, out = run("--box", box, "--write", "command")
    assert code == 0, out
    saved = home / ".local" / "bin" / "provider"
    text = saved.read_text()
    assert text.startswith("#!/bin/sh\n") and saved.stat().st_mode & 0o111
    assert f"--box {box.resolve()}" in text and "doors/pipe.py" in text
    assert text.rstrip().endswith('"$@"')
    assert "isn't on your PATH yet" in out
    assert run("--box", box, "--write", "command")[0] == 0  # the same again is fine
    saved.write_text("#!/bin/sh\necho something else\n")
    code, out = run("--box", box, "--write", "command")
    assert code == 2 and "refused" in out
    assert saved.read_text() == "#!/bin/sh\necho something else\n"


def test_a_stack_without_the_starter_words_is_told_before_its_record_is_made(tmp_path):
    """Willow's UI ticks the starter list only when the stack holds it; a
    record made without one can be given one later, and is told how."""
    stack = tmp_path / "stack"
    (stack / "mine").mkdir(parents=True)
    (stack / "STACK.json").write_text(json.dumps({"addons": ["approved-only"]}))
    code, out = run("--stack", stack)
    assert code == 42 and "Start it" in out
    assert "Your stack has no starter-words" in out
    assert f"ui/assemble.py add starter-words --to {stack}" in out
    (stack / "STACK.json").write_text(json.dumps({"addons": ["starter-words"]}))
    assert "no starter-words" not in run("--stack", stack)[1]
    (stack / "STACK.json").unlink()  # no list to read: nothing guessed
    assert "no starter-words" not in run("--stack", stack)[1]


def test_a_record_with_no_words_is_said_so_and_setup_still_finishes(box):
    code, out = run("--box", box)
    assert code == 0, out
    assert "--  your words: none: this record was made with no words list" in out
    assert "ok  your words" not in out
    # and the two lines that give it one, the record's own path in each
    mine = box.parent / "my-words.txt"
    assert f"starter-words/starter.py copy --to {mine}" in out
    assert f"kernel.py words --box {box} --words {mine}" in out


def test_a_record_with_words_is_told_it_can_add_its_own(tmp_path):
    pile, words = tmp_path / "pile", tmp_path / "my-words.txt"
    pile.mkdir()
    (pile / "car.md").write_text("The MOT is due in March.\n")
    words.write_text("mot = inspection, test\n")
    words.chmod(0o600)
    b = tmp_path / "box"
    made = runtime.willow("kernel.py", "init", "--box", str(b), "--pile", str(pile),
                          "--key", str(tmp_path / "k.key"), "--words", str(words))  # fmt: skip
    assert made.returncode == 0, made.stderr
    code, out = run("--box", b)
    assert code == 0 and f"ok  your words: in use: {words}" in out
    assert "add a line of your own to it any time" in out


def test_the_hooks_are_written_for_managed_settings_with_the_line_that_installs_them(
    box, tmp_path, monkeypatch
):
    """In ~/.claude/settings.json an assistant allowed to edit ~/.claude can
    switch the guard door off. Claude Code's managed settings are an
    administrator's: setup writes the same hooks as a file of their own and
    prints the line that installs them, and never writes there itself."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    managed = tmp_path / "etc-claude-code"
    monkeypatch.setattr(setup, "managed_dir", lambda: managed)
    lines = setup.write(box, "managed")
    made = home / ".claude" / "model-context-provider-managed.json"
    assert json.loads(made.read_text()) == setup.managed(box)
    to = managed / "managed-settings.d" / setup.MANAGED_NAME
    assert any(
        str(to) in ln and ln.strip().startswith(("sudo", "copy")) for ln in lines
    )
    assert not managed.exists()  # the administrator's to write, not setup's


def test_setup_says_where_the_guard_door_is_and_whether_it_can_be_switched_off(
    box, tmp_path, monkeypatch
):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    managed = tmp_path / "etc-claude-code"
    monkeypatch.setattr(setup, "managed_dir", lambda: managed)

    def row():
        return next(r for r in setup.check(box) if r[0] == "the guard door")

    assert row()[1] is None and "not in Claude Code's settings" in row()[2]
    setup.write(box, "claude-code")  # the person's own settings
    assert (
        row()[1] is None
        and "could switch it off" in row()[2]
        and "--write managed" in row()[2]
    )
    (managed / "managed-settings.d").mkdir(parents=True)
    made = home / ".claude" / "model-context-provider-managed.json"
    setup.write(box, "managed")
    (managed / "managed-settings.d" / setup.MANAGED_NAME).write_text(made.read_text())
    assert row()[1] is True and "can't switch it off" in row()[2]
    # another record's guard door there is not this one's
    other = tmp_path / "other-box"
    assert setup.guard_where(other) == ""


def test_setup_says_who_can_read_the_key_without_opening_it(box, tmp_path, monkeypatch):
    """The account setup runs as is the one any assistant runs as. A key it
    can read is one a script the assistant writes can read, whatever a guard
    says; only a key in an account of its own is out of reach. Told from the
    file's owner and mode, never its bytes."""
    key = Path(json.loads((box / "kernel.json").read_text())["key"])

    def row():
        return next(r for r in setup.check(box) if r[0] == "who can read your key")

    assert setup.key_reader(key) == "this account"
    assert row()[1] is None and "any assistant you run" in row()[2]
    opened = []
    real_open = Path.open
    monkeypatch.setattr(Path, "open", lambda self, *a, **k: (opened.append(self), real_open(self, *a, **k))[1])  # fmt: skip
    setup.key_reader(key)
    assert key not in opened  # its owner and mode only
    if hasattr(os, "getuid"):  # another account's: as the system would say it
        monkeypatch.setattr(os, "getuid", lambda: key.stat().st_uid + 1)
        monkeypatch.setattr(os, "access", lambda *a, **k: False)
        assert setup.key_reader(key) == "another account"
        assert row()[1] is True and "can't read it" in row()[2]
    assert setup.key_reader(tmp_path / "no-key-here") == ""


def test_setup_says_who_can_change_the_code_the_doors_run(box, tmp_path, monkeypatch):
    """An assistant running as the account that owns this code could change
    the guard door itself, by a command the guard reads as no edit. Told
    from each file's owner and mode, never its bytes; only code no file or
    folder of which this account can write is out of its reach."""

    def row():
        return next(r for r in setup.check(box) if r[0] == "who can change this code")

    assert setup.code_writer() == "this account"
    assert row()[1] is None and "the guard door too" in row()[2]
    code = tmp_path / "code"
    (code / "doors").mkdir(parents=True)
    for f in ("runtime.py", "doors/guard.py", "willow.pin.json"):
        (code / f).write_text("")
    if hasattr(os, "getuid"):  # another account's: as the system would say it
        mine = code.stat().st_uid
        writable = set()
        monkeypatch.setattr(os, "getuid", lambda: mine + 1)
        monkeypatch.setattr(os, "access", lambda p, mode, **k: Path(p) in writable)
        assert setup.code_writer(code) == "another account"
        for f in (
            code / "doors" / "guard.py",
            code / "doors",
            code / "willow.pin.json",
        ):
            writable.add(f)  # any one of them is enough
            assert setup.code_writer(code) == "this account", f
            writable.clear()
        monkeypatch.setattr(setup, "HERE", code)
        assert row()[1] is True and "can't change the doors" in row()[2]


def test_the_guard_refuses_a_call_when_it_cant_answer(box, tmp_path, monkeypatch):
    """Claude Code takes a hook that crashed, timed out or printed nonsense as
    leave to go on, so one bad edit to the guard switched it off. Before a
    tool runs, the guard is written to refuse then; the prompt hook isn't,
    or a crash would stop every prompt; and setup says which it is."""
    hooks = setup.claude_hooks(box.resolve())["hooks"]
    (pre,) = [h for e in hooks["PreToolUse"] for h in e["hooks"]]
    assert "doors/guard.py" in pre["command"] and pre["onFailure"] == "block"
    for event in ("UserPromptSubmit", "SessionStart", "Stop", "PostToolUse"):
        assert all("onFailure" not in h for e in hooks[event] for h in e["hooks"])
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(setup, "managed_dir", lambda: tmp_path / "etc-claude-code")

    def row():
        return next(
            (r for r in setup.check(box) if r[0] == "a guard that can't answer"), None
        )

    assert row() is None  # no guard door wired: nothing to say of it
    setup.write(box, "claude-code")
    assert setup.guard_closed(box) and row()[1] is True
    f = home / ".claude" / "settings.json"
    doc = json.loads(f.read_text())
    for e in doc["hooks"]["PreToolUse"]:
        for h in e["hooks"]:
            h.pop("onFailure", None)  # a settings file written before this
    f.write_text(json.dumps(doc))
    assert not setup.guard_closed(box)
    assert row()[1] is None and "lets the call through" in row()[2]
    assert "--write claude-code" in row()[2]


def test_managed_settings_hold_the_key_and_code_by_the_system_not_by_words(
    box, tmp_path
):
    """What no guard of words could do: the sandbox refuses every shell
    command a read of the key and a write to the record, the runtime's
    files and the code, whatever its words, and no command may leave it;
    the file tools, outside the sandbox, are held by deny rules, absolute
    paths written as Claude Code reads them (a double slash)."""
    doc = setup.managed(box)
    key = Path(json.loads((box / "kernel.json").read_text())["key"]).resolve()
    kept = [box.resolve(), setup.runtime.state(box).resolve(), setup.HERE,
            setup.runtime.WILLOW.resolve()]  # fmt: skip
    assert doc["hooks"] == setup.claude_hooks(box.resolve())["hooks"]
    deny = doc["permissions"]["deny"]
    assert f"Read(/{key})" in deny and deny[0].startswith("Read(//")
    assert all(f"Edit(/{d}/**)" in deny for d in kept)
    if sys.platform.startswith("win"):
        assert "sandbox" not in doc  # Claude Code has none on Windows itself
        return
    sb = doc["sandbox"]
    assert sb["enabled"] and sb["failIfUnavailable"]
    assert sb["allowUnsandboxedCommands"] is False
    assert sb["filesystem"]["denyRead"] == [str(key)]
    assert set(sb["filesystem"]["denyWrite"]) == {str(key), *map(str, kept)}
    assert not any(p.startswith("//") for p in sb["filesystem"]["denyWrite"])


def test_on_wsl_managed_settings_are_refused_since_they_hold_nothing(
    box, tmp_path, monkeypatch
):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(setup, "on_wsl", lambda: True)
    (line,) = setup.write(box, "managed")
    assert line.startswith("refused:") and "wslInheritsWindowsSettings" in line
    assert not (home / ".claude" / "model-context-provider-managed.json").exists()


def test_cursors_managed_hooks_are_written_for_its_administrators_file(
    box, tmp_path, monkeypatch
):
    import set_up

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(set_up.sys, "platform", "linux")
    monkeypatch.setattr(
        set_up, "CURSOR_MANAGED", tmp_path / "etc" / "cursor" / "hooks.json"
    )
    lines = set_up.write_cursor_managed(box)
    made = home / ".cursor" / "model-context-provider-managed-hooks.json"
    hooks = json.loads(made.read_text())["hooks"]
    assert hooks["preToolUse"][0]["failClosed"] is True
    assert any("sudo install -D -m 644" in ln for ln in lines)
    assert not set_up.CURSOR_MANAGED.exists()  # never written there by this
    set_up.CURSOR_MANAGED.parent.mkdir(parents=True)
    set_up.CURSOR_MANAGED.write_text("{}")
    again = set_up.write_cursor_managed(box)
    assert any(
        ln.startswith("refused") and "by hand" in " ".join(again) for ln in again
    )
    assert set_up.CURSOR_MANAGED.read_text() == "{}"
    monkeypatch.setattr(set_up.sys, "platform", "darwin")
    assert set_up.write_cursor_managed(box)[0].startswith("refused")


def test_the_keyholder_lines_are_printed_and_nothing_is_run_or_written(
    box, monkeypatch
):
    """Way A: the key in an account of its own. Setup prints the person's
    lines, in order, and runs none; the private half is made by the kernel's
    own pair as the keyholder, so no line copies or opens a key."""
    ran = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: ran.append(a))
    before = sorted(p.name for p in box.parent.iterdir())
    record = (box / "record.jsonl").read_bytes()
    if not sys.platform.startswith("linux"):
        assert setup.keyholder(box, "keeper")[0].startswith("refused")
        return
    lines = setup.keyholder(box, "keeper")
    said = "\n".join(lines)
    assert not ran and sorted(p.name for p in box.parent.iterdir()) == before
    assert (box / "record.jsonl").read_bytes() == record
    order = ["sudo useradd --system --no-create-home --shell /usr/sbin/nologin keeper",
             "sudo usermod -aG", "-m 700 /var/lib/keeper", "chmod -R g+rwX",
             "-exec chmod g+s", "sudo -u keeper", "os.access", "--helper keeper",
             "kernel.py pair --box", "--key /var/lib/keeper/key",
             "--anchor", "rekey --box", "sudo chown keeper",
             "--set-word /var/lib/keeper/word", "systemctl enable --now keeper-seal.service",
             "seal_page.py"]  # fmt: skip
    said = said[said.index("1. The account") :]  # past the line that runs them all
    at = [said.index(word) for word in order]
    assert at == sorted(at), at
    # what the keyholder runs, and the administrator on a key, is the copy
    # only an administrator writes, by the system's Python: never the person's
    assert str(setup.LIB / "willow" / "kernel.py") in said and "--no-open" in said
    assert str(runtime.WILLOW / "kernel.py") not in said
    for ln in lines:
        if "sudo -u keeper" in ln or " pair " in ln or " rekey " in ln:
            assert sys.executable not in ln and str(setup.HERE) not in ln, ln
    key = json.loads((box / "kernel.json").read_text())["key"]
    # the old key is named once, as what to put away, and no line reads or copies it
    assert [ln for ln in lines if key in ln] == [
        ln for ln in lines if "Your old key" in ln
    ]
    assert "NOPASSWD" not in said and "doesn't hold yet" in said


def test_the_keyholder_lines_are_refused_for_a_bad_name_and_a_paired_box(box, tmp_path):
    if not sys.platform.startswith("linux"):
        return
    for name in ("", "Keeper", "a b", "x;rm -rf ~", "-u", "9lives", "a" * 40):
        assert setup.keyholder(box, name)[0].startswith("refused"), name
    made = runtime.willow("kernel.py", "pair", "--box", str(box),
                          "--key", str(tmp_path / "half"))  # fmt: skip
    assert made.returncode == 0, made.stderr
    got = setup.keyholder(box, "keeper")
    assert got[0].startswith("refused") and "already has a key pair" in got[0]
    code, out = run("--box", box, "--keyholder", "keeper")
    assert code == 2 and "already has a key pair" in out


def test_setup_says_who_can_change_the_records_settings_once_it_matters(
    box, tmp_path, monkeypatch
):
    """kernel.json names the public half every seal is checked by. Said only
    where there is one, or the file is already out of reach; a file this
    account can't write in a folder it can is still its to replace."""
    name = "who can change your record's settings"

    def row():
        return next((r for r in setup.check(box) if r[0] == name), None)

    assert row() is None  # no key pair: the key's own row says it all
    made = runtime.willow("kernel.py", "pair", "--box", str(box),
                          "--key", str(tmp_path / "half"))  # fmt: skip
    assert made.returncode == 0, made.stderr
    assert row()[1] is None and "could put its own there" in row()[2]
    if hasattr(os, "getuid"):
        mine, real = {box, box / "kernel.json"}, os.access
        cannot = set(mine)
        monkeypatch.setattr(
            os, "access",
            lambda p, mode, **k: False if mode == os.W_OK and Path(p) in cannot
            else real(p, mode, **k),
        )  # fmt: skip
        assert setup.settings_writer(box) == "another account"
        assert row()[1] is True and "can't put a key of its own" in row()[2]
        cannot.discard(box)  # the file another's, the folder still theirs
        assert setup.settings_writer(box) == "this account"


def test_a_box_two_accounts_share_is_written_for_its_group(box):
    """A setgid box is one a keyholder seals in: what a door makes there, the
    group can write. Any other box is left to the person's own umask."""
    if not hasattr(os, "umask"):
        return
    was = os.umask(0o022)
    try:
        runtime.share_writes(box)
        assert os.umask(0o022) == 0o022  # not shared: nothing changed
        beside = runtime.state(box)
        for d in (box, beside):
            d.chmod(d.stat().st_mode | 0o2070)
        if not box.stat().st_mode & 0o2000:  # a system that won't keep setgid
            return
        runtime.call(box, "hooks", {"off": ["hook-leaks"]}, door="pipe")
        assert (beside / "hooks.txt").stat().st_mode & 0o060 == 0o060
        assert os.umask(0o022) == 0o002
        runtime.share_writes(box.parent / "no-box")  # nothing there: nothing changed
        assert os.umask(0o022) == 0o022
    finally:
        os.umask(was)


def anchors(monkeypatch, tmp_path):
    monkeypatch.setattr(runtime, "ANCHORS", tmp_path / "anchors")
    return tmp_path / "anchors"


def test_a_public_half_written_down_holds_the_record_to_it(box, tmp_path, monkeypatch):
    """The folder a record is in is the person's, so its settings can be
    replaced by anything running as them. Where an administrator wrote the
    public half down, every door refuses the record while it names another,
    and setup says which names what."""
    at = anchors(monkeypatch, tmp_path)
    assert setup.write_anchor(box)[0].startswith("refused")  # no key pair yet
    assert not at.exists()
    made = runtime.willow("kernel.py", "pair", "--box", str(box),
                          "--key", str(tmp_path / "half"))  # fmt: skip
    assert made.returncode == 0, made.stderr
    assert runtime.anchor_wrong(box) == ""  # nothing written down: nothing held
    name = "the key your record is held to"
    assert not [r for r in setup.check(box) if r[0] == name]
    assert setup.write_anchor(box)[0].startswith("Written down")
    f = runtime.anchor_file(box)
    cfg = json.loads((box / "kernel.json").read_text())
    assert json.loads(f.read_text()) == {"box": str(box.resolve()), "pub": cfg["pub"]}
    assert [r[1] for r in setup.check(box) if r[0] == name] == [True]
    assert runtime.call(box, "waiting", door="pipe")["state"] != "refused"
    kept = (box / "kernel.json").read_text()
    for other in (
        {**cfg, "pub": "ab" * 32},
        {k: v for k, v in cfg.items() if k != "pub"},
    ):
        (box / "kernel.json").write_text(json.dumps(other))  # an assistant's own key
        for door in ("pipe", "mcp", "page", "hook"):
            got = runtime.call(box, "waiting", door=door)
            assert (got["state"], got["code"]) == ("refused", "key_changed"), door
        assert [r[1] for r in setup.check(box) if r[0] == name] == [False]
    (box / "kernel.json").write_text(kept)
    assert runtime.call(box, "waiting", door="pipe")["state"] != "refused"
    f.write_text("not json")  # one that can't be read is trusted no further
    assert runtime.call(box, "waiting", door="pipe")["code"] == "key_changed"


def test_the_keyholder_steps_run_in_one_go_only_as_an_administrator(
    box, tmp_path, monkeypatch
):
    """--do-it runs what --keyholder prints, command for command, each as the
    account its line names, and stops at the first that fails. Not as an
    administrator it runs nothing."""
    if not sys.platform.startswith("linux"):
        return
    ran = []

    def fake(fail=None):
        def run(who, argv, at, name):
            ran.append((who, argv))
            return (1, "no") if fail and fail in argv else (0, "fine")

        return run

    assert setup.keyholder_now(box, "keeper9", fake(), root=False)[0].startswith(
        "refused"
    )
    assert not ran
    me = setup.owner_of(box)
    assert setup.keyholder_now(box, me, fake(), root=True)[0].startswith("refused")
    assert not ran  # an account already there is never given a key
    out = setup.keyholder_now(box, "keeper9", fake(), root=True)
    assert "Done: all 15 ran." in out and "asks for your word" in out[-1]
    printed = "\n".join(setup.keyholder(box, "keeper9"))
    for who, argv in ran:  # each is a line the person could have typed instead
        assert setup.typed(who, argv, "keeper9") in printed
    assert [w for w, _ in ran] == ["root"] * 3 + ["you"] * 2 + [
        "keeper9", "root", "keeper9",
    ] + ["root"] * 7  # fmt: skip
    assert [a for _, a in ran if "pair" in a][0][-1] == "/var/lib/keeper9/key"
    ran.clear()
    out = setup.keyholder_now(box, "keeper9", fake(fail="pair"), root=True)
    assert len(ran) == 8 and any(ln.startswith("refused") for ln in out)
    assert "Done" not in out[-1]
    # one this began and left before any key (no sign-in) is gone on from
    import pwd

    real = pwd.getpwnam
    begun = pwd.struct_passwd(("keeper9", "x", 993, 970, "", "/", "/usr/sbin/nologin"))
    monkeypatch.setattr(pwd, "getpwnam", lambda n: begun if n == "keeper9" else real(n))
    ran.clear()
    out = setup.keyholder_now(box, "keeper9", fake(), root=True)
    assert "Done: all 14 ran." in out and ran[0][1][0] == "usermod"
    # a command that can't be started is one that failed, not a traceback
    code, told = setup.run_as("root", [str(tmp_path / "no-such-program")], box, "x")
    assert code == 126 and "couldn't be started" in told
    code, said = run("--box", box, "--keyholder", "keeper9", "--do-it")
    assert code == 2 and "takes an administrator" in said
    assert not json.loads((box / "kernel.json").read_text()).get("pub")


def test_going_back_from_a_keyholder_is_printed_and_refused_where_there_is_none(
    box, tmp_path, monkeypatch
):
    """The undo gives the key's folder back where it lies, so the record's
    settings are never rewritten here and no key is opened or copied. A
    record whose key is already the person's has nothing to undo."""
    if not sys.platform.startswith("linux"):
        return
    assert "already kept in your own account" in setup.keyholder_back(box)[0]
    code, said = run("--box", box, "--keyholder-back")
    assert code == 2 and "already kept" in said
    # a key in a keyholder's folder, as this code makes one, seen without one
    import pwd

    at = Path("/var/lib/keeper9")
    key, real_stat, real_dir = at / "key", Path.stat, Path.is_dir
    monkeypatch.setattr(runtime, "key_files", lambda b: [key])
    monkeypatch.setattr(Path, "is_dir", lambda p: p == at or real_dir(p))
    other = os.stat_result((0o40700, 1, 1, 1, 64999, 64999, 0, 0, 0, 0))
    monkeypatch.setattr(
        Path, "stat", lambda p, **k: other if p == at else real_stat(p, **k)
    )
    monkeypatch.setattr(
        pwd,
        "getpwuid",
        lambda u, real=pwd.getpwuid: (
            pwd.struct_passwd(("keeper9", "x", u, u, "", "/", ""))
            if u == 64999
            else real(u)
        ),
    )
    lines = setup.keyholder_back(box)
    said = "\n".join(lines)
    order = [
        "sudo chown -R",
        "/var/lib/keeper9",
        "kernel.json",
        f"sudo rm -f {runtime.anchor_file(box)}",
        "sudo userdel keeper9",
    ]
    places = [said.index(w) for w in order]
    assert places == sorted(places), said
    assert "--keyholder-back --do-it" in said and "systemctl" not in said
    monkeypatch.setattr(setup, "UNITS", tmp_path)  # with a helper: it goes first
    (tmp_path / "keeper9-seal.service").write_text("")
    with_helper = "\n".join(setup.keyholder_back(box))
    order = ["sudo systemctl disable --now keeper9-seal.service",
             "/var/lib/keeper9/word", "sudo chown -R", "sudo userdel keeper9"]  # fmt: skip
    places = [with_helper.index(w) for w in order]
    assert places == sorted(places), with_helper
    # sudo keeps no WILLOW: every line that runs setup as another names it
    for ln in [*lines, *setup.keyholder(box, "keeper8")]:
        assert "set_up.py" not in ln or "env WILLOW=" in ln, ln


def test_a_key_in_a_folder_this_account_cant_look_into_is_anothers(tmp_path):
    """Seen on the first real keyholder: its folder is shut, so the key can't
    even be asked after. That is another account's key, not an unknown."""
    if not hasattr(os, "getuid") or os.getuid() == 0:
        return
    shut = tmp_path / "shut"
    shut.mkdir()
    (shut / "key").write_text("")
    shut.chmod(0)
    try:
        assert setup.key_reader(shut / "key") == "another account"
        assert setup.keys_reader([shut / "key"]) == "another account"
    finally:
        shut.chmod(0o700)
    assert setup.key_reader(tmp_path / "none") == ""
