"""Set the Model Context Provider up over your record, in one go.

By default it changes nothing of your client's: it checks what's there and
prints what to paste (Claude Code, and Cursor and the other assistants from
Willow's hosts table). With --write it merges the MCP door (and Cursor's
session hooks) into the home settings file, and refuses when an entry by our
name already differs. The one other file it writes is model.json beside your
record, and only when you name a model.

    python set_up.py --stack STACK
    python set_up.py --box BOX
    python set_up.py --box BOX --model URL NAME
    python set_up.py --box BOX --write cursor
    python set_up.py --box BOX --write all
    python set_up.py --box BOX --write command    your own door, as `provider`
    python set_up.py --box BOX --write managed    Claude Code's hooks, for its
                                                  managed settings, and the line
                                                  that installs them
    python set_up.py --box BOX --write cursor-managed
                                                  Cursor's hooks, guard door and
                                                  all, for its administrator's
                                                  file, and the line that
                                                  installs it
    python set_up.py --box BOX --keyholder NAME   the lines that put your key in
                                                  an account of its own, NAME,
                                                  which seals; it runs none
    sudo python set_up.py --box BOX --keyholder NAME --do-it
                                                  the same, run in one go as the
                                                  administrator you became
    python set_up.py --box BOX --keyholder-back   the lines that undo it (with
                                                  sudo and --do-it, run)
    sudo python set_up.py --box BOX --helper NAME put the keyholder's helper,
                                                  which seals on your word,
                                                  where only an administrator
                                                  writes (again after this code
                                                  changes)
    sudo python set_up.py --box BOX --anchor      write your record's public half
                                                  down where only an
                                                  administrator writes
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import hosts
import runtime
import willow_pin

HERE = Path(__file__).resolve().parent


def boxes(stack: Path) -> list[Path]:
    """The records Willow's UI made under a stack: STACK/mine/FOLDER/box."""
    return sorted(p.parent for p in (stack / "mine").glob("*/box/kernel.json"))


#: Willow's base list of what a person's words mean in their files
STARTER = "starter-words"
#: its copy of the starter list, made readable by its owner alone, as the kernel asks
STARTER_COPY = "adapters/stdlib/starter-words/starter.py"


def stack_has_starter(stack: Path) -> bool | None:
    """Whether a stack's add-ons hold the starter words list; None when the
    stack's own list can't be read."""
    try:
        got = json.loads((stack / "STACK.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    names = got.get("addons") if isinstance(got, dict) else None
    return STARTER in names if isinstance(names, (list, dict)) else None


def no_words_yet(stack: Path) -> str:
    """What to do before the record is made, when the stack holds no words
    list: the one time a record can take one."""
    add = shlex.join([sys.executable, str(runtime.WILLOW / "ui" / "assemble.py"),
                      "add", STARTER, "--to", str(stack)])  # fmt: skip
    return (
        "Your stack has no starter-words, so the words step starts with no "
        "words list ticked, and a question in your own words finds less "
        "without one. Add it first, then keep it ticked in the words step "
        "(a record made without one can be given one later, with "
        f"kernel.py words):\n\n    {add}\n"
    )


def check(box: Path) -> list[tuple[str, bool | None, str]]:
    """What setup looked at: (what, fine, said). Fine is None for what is
    worth knowing and stops nothing."""
    out = []
    willow_ok = (runtime.WILLOW / "kernel.py").is_file()
    out.append(("Willow", willow_ok, str(runtime.WILLOW) if willow_ok
                else f"not at {runtime.WILLOW}; set WILLOW to your Willow folder"))  # fmt: skip
    if not willow_ok:
        return out
    off = willow_pin.problems(runtime.WILLOW, runtime.PIN)
    out.append(("Willow is the pinned one", not off, "; ".join(off[:5]) if off
                else f"commit {willow_pin.load(runtime.PIN)['commit'][:12]}"))  # fmt: skip
    if off:
        return out
    run = runtime.willow("kernel.py", "verify", "--box", str(box))
    out.append(("your record", run.returncode == 0,
                run.stdout.strip() or run.stderr.strip()))  # fmt: skip
    cfg = json.loads((box / "kernel.json").read_text())
    if cfg.get("words"):
        out.append(("your words", True, f"in use: {cfg['words']}; add a line of your own "
                    "to it any time (your word = what your files call it, another)"))  # fmt: skip
    else:
        mine = box.parent / "my-words.txt"
        copy = shlex.join([sys.executable, str(runtime.WILLOW / STARTER_COPY), "copy",
                           "--to", str(mine)])  # fmt: skip
        give = shlex.join([sys.executable, str(runtime.WILLOW / "kernel.py"), "words",
                           "--box", str(box), "--words", str(mine)])  # fmt: skip
        out.append(("your words", None, "none: this record was made with no words list, "
                    "so a question in your own words finds less. Give it the starter "
                    f"list, then add lines of your own to it:\n\n    {copy}\n    {give}\n"))  # fmt: skip
    reader = keys_reader(runtime.key_files(box))
    out.append(("who can read your key", None if reader != "another account" else True,
                "an account of its own: an assistant running as you can't read it"
                if reader == "another account" else
                "this account, the one any assistant you run works as, so a script it "
                "writes can read it, whatever a guard says. On Linux, --keyholder NAME "
                "prints the lines that keep it in an account of its own instead. "
                "For Claude Code, --write managed has its sandbox refuse the read to "
                "every command"
                if reader == "this account" else
                "can't be told here"))  # fmt: skip
    settings = settings_writer(box)
    if "pub" in cfg or settings == "another account":
        out.append(("who can change your record's settings",
                    None if settings != "another account" else True,
                    "an account of its own: an assistant running as you can't put a "
                    "key of its own in kernel.json"
                    if settings == "another account" else
                    "this account. Your record's seals are checked by the public half "
                    "kernel.json names, so an assistant running as you could put its "
                    "own there, or replace the file, its folder being yours to write"
                    if settings == "this account" else
                    "can't be told here"))  # fmt: skip
    wrong = runtime.anchor_wrong(box)
    if wrong or runtime.anchor_file(box).exists():
        out.append(("the key your record is held to", not wrong,
                    "its public half is written down where only an administrator "
                    "writes, and your record names the same one"
                    if not wrong else
                    f"{wrong}. Every door refuses your record until they agree. If you "
                    "didn't change your key, something else did: put kernel.json back "
                    "from a backup. If you did: sudo " + this_setup(box.resolve())
                    + " --anchor"))  # fmt: skip
    writer = code_writer()
    out.append(("who can change this code", None if writer != "another account" else True,
                "an account of its own: an assistant running as you can't change the doors"
                if writer == "another account" else
                f"this account, so an assistant running as you could change the doors in "
                f"{HERE} by a command, the guard door too. Installed where only an "
                "administrator can write is designed in docs/OPEN.md, not built. For "
                "Claude Code, --write managed has its sandbox and deny rules refuse the edit"
                if writer == "this account" else
                "can't be told here"))  # fmt: skip
    where = guard_where(box)
    out.append(("the guard door", True if where == "managed" else None,
                "in Claude Code's managed settings: an assistant can't switch it off"
                if where == "managed" else
                "in ~/.claude/settings.json, where an assistant let edit ~/.claude could "
                "switch it off; to make it the administrator's: python set_up.py --box "
                f"{shlex.quote(str(box))} --write managed" if where == "user" else
                "not in Claude Code's settings (another assistant's hooks are its own)"))  # fmt: skip
    if where:
        out.append(("a guard that can't answer", True if guard_closed(box) else None,
                    "refuses the call (onFailure: block)" if guard_closed(box) else
                    "lets the call through: Claude Code takes a guard that crashed or timed "
                    "out as leave to go on. Write the hooks again: python set_up.py --box "
                    f"{shlex.quote(str(box))} --write " + ("managed" if where == "managed"
                                                          else "claude-code")))  # fmt: skip
    model = runtime.state(box) / "model.json"
    out.append(("a model to draft with", True, f"named in {model}" if model.exists()
                else "none: drafting needs a client that samples, or --model URL NAME"))  # fmt: skip
    return out


#: the tools the guard is asked about before they run: the ones that read a
#: file by name, change one, or run a command
GUARDED = "Write|Edit|MultiEdit|NotebookEdit|Read|NotebookRead|Grep|Glob|Bash"


def claude_hooks(box: Path) -> dict:
    """Claude Code's hooks, as its settings file holds them: the prompt hook,
    the session door, and the guard door at each moment it answers."""
    env = f"WILLOW={runtime.WILLOW_SOURCE}"

    def line(door: str) -> str:
        argv = [sys.executable, str(HERE / "doors" / door), "--box", str(box)]
        return " ".join([env, *map(shlex.quote, argv)])

    def run(door: str, **more) -> dict:
        return {"type": "command", "command": line(door), **more}

    guard = run("guard.py")
    # before a tool runs, a guard that can't answer is a No: Claude Code
    # otherwise takes a crash, a timeout or bad output as leave to go on
    # (Claude Code 2.1.295 and later). Not on the prompt hook, whose failure
    # would block every prompt, nor where the call has already run.
    gate = {**guard, "onFailure": "block"}
    return {"hooks": {
        "UserPromptSubmit": [{"hooks": [run("hook.py")]}],
        "SessionStart": [{"hooks": [run("session.py")]}, {"hooks": [guard]}],
        "SessionEnd": [{"hooks": [run("session.py", timeout=60)]}, {"hooks": [guard]}],
        "PreToolUse": [{"matcher": GUARDED, "hooks": [gate]}],
        "PostToolUse": [{"matcher": "Bash", "hooks": [guard]}],
        "PostToolUseFailure": [{"matcher": "Bash", "hooks": [guard]}],
        "Stop": [{"hooks": [guard]}],
        "PreCompact": [{"hooks": [guard]}],
    }}  # fmt: skip


def paste(box: Path) -> str:
    """What to paste: Claude Code's MCP + hooks, then every other assistant
    from Willow's hosts table, each in its own settings shape. --write does
    the merge instead."""
    env = f"WILLOW={runtime.WILLOW_SOURCE}"
    door = [sys.executable, str(HERE / "keep_up.py"), "--box", str(box)]
    settings = claude_hooks(box)
    others = hosts.paste_all(box)
    return "\n".join([
        "1. The MCP door, for Claude Code in every folder (run it once):",
        "",
        "    claude mcp add --scope user model-context-provider -e " + shlex.quote(env) + " -- " + shlex.join(door),
        "",
        "2. The hooks, in ~/.claude/settings.json (merge them with what's there): the prompt",
        "   hook; the session door, which closes each session for your one seal and",
        "   tells you at the next start what waits on it; and the guard door, which",
        "   stops a tool call that names your key, writes into your record, holds a",
        "   secret, edits a file it hasn't read, or repeats a command that failed twice:",
        "",
        *("    " + ln for ln in json.dumps(settings, indent=2).splitlines()),
        "",
        "3. Cursor and the other assistants (Willow's hosts table).",
        "   Finish one: python set_up.py --box " + shlex.quote(str(box)) + " --write cursor",
        "   Or paste:  python hosts.py show cursor --box " + shlex.quote(str(box)),
        "",
        others.rstrip(),
        "",
        "To seal what waits on you with a click, in a terminal of your own:",
        "  python seal_page.py --box " + shlex.quote(str(box)),
        "Or save a launcher to start it with a double-click:",
        "  python seal_page.py launcher --box " + shlex.quote(str(box)) + " --write",
        "",
        "Your door has more: python doors/pipe.py --box " + shlex.quote(str(box)),
        '  with {"waiting": true}, {"preview": true}, {"shared": true}, {"backup": "/media/usb"} a line.',
        "Or save it as a command, and say: provider waiting",
        "  python set_up.py --box " + shlex.quote(str(box)) + " --write command",
    ])  # fmt: skip


def write_claude_hooks(box: Path) -> list[str]:
    """Merge Claude Code's prompt, session and guard hooks into
    ~/.claude/settings.json."""
    patch = claude_hooks(box.resolve())
    path = Path.home() / ".claude" / "settings.json"
    existing: dict = {}
    if path.is_file():
        try:
            existing = json.loads(path.read_text() or "{}")
        except ValueError:
            return [f"refused: {path} is not JSON"]
    if not isinstance(existing, dict):
        return [f"refused: {path} is not an object"]
    hooks = dict(existing.get("hooks") or {})
    for event, entries in patch["hooks"].items():
        have = list(hooks.get(event) or [])
        kept = [
            e
            for e in have
            if not (
                isinstance(e, dict)
                and any(
                    "model-context-provider" in str(h.get("command", ""))
                    or "doors/hook.py" in str(h.get("command", ""))
                    or "doors/session.py" in str(h.get("command", ""))
                    or "doors/guard.py" in str(h.get("command", ""))
                    for h in (e.get("hooks") or [e])
                    if isinstance(h, dict)
                )
            )
        ]
        hooks[event] = kept + entries
    out = {**existing, "hooks": hooks}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n")
    return [
        f"wrote {path} ({', '.join(patch['hooks'])})",
        "MCP for Claude Code still needs: claude mcp add --scope user … "
        "(printed above when you run without --write)",
    ]


#: the Provider's own file among Claude Code's managed settings: a drop-in,
#: so it never touches managed-settings.json or anyone else's file there
MANAGED_NAME = "50-model-context-provider.json"


def managed_dir() -> Path:
    """Where Claude Code reads its managed settings on this system (its docs,
    managed-settings): only an administrator writes there, so a hook in it is
    one an assistant running as the person can't edit or switch off."""
    if sys.platform == "darwin":
        return Path("/Library/Application Support/ClaudeCode")
    if sys.platform.startswith("win"):
        return Path(r"C:\Program Files\ClaudeCode")
    return Path("/etc/claude-code")


def guard_closed(box: Path) -> bool:
    """Whether the settings that run this record's guard door (managed first,
    then the person's own) have it refuse a tool call when it can't answer:
    onFailure "block" on its PreToolUse entry."""
    d = managed_dir()
    files = [d / "managed-settings.json",
             *sorted((d / "managed-settings.d").glob("*.json")),
             Path.home() / ".claude" / "settings.json"]  # fmt: skip
    mine = str(box.resolve())
    for f in files:
        try:
            doc = json.loads(f.read_text())
            entries = doc["hooks"]["PreToolUse"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        hooks = [h for e in entries if isinstance(e, dict)
                 for h in e.get("hooks") or [] if isinstance(h, dict)
                 and "doors/guard.py" in str(h.get("command", ""))
                 and mine in str(h.get("command", ""))]  # fmt: skip
        if hooks:
            return all(h.get("onFailure") == "block" for h in hooks)
    return False


def guard_where(box: Path) -> str:
    """Where Claude Code is told to run this record's guard door: "managed"
    when a managed settings file holds it, "user" when only the person's own
    settings do, "" when neither."""

    def holds(f: Path) -> bool:
        try:
            text = f.read_text()
        except (OSError, UnicodeDecodeError):
            return False
        return "doors/guard.py" in text and str(box.resolve()) in text

    d = managed_dir()
    managed = [
        d / "managed-settings.json",
        *sorted((d / "managed-settings.d").glob("*.json")),
    ]
    if any(holds(f) for f in managed):
        return "managed"
    return "user" if holds(Path.home() / ".claude" / "settings.json") else ""


def key_reader(key: Path) -> str:
    """Who can read the key, from what the system says of the file, never
    its bytes: "this account" when the account setup runs as can (the one an
    assistant runs as, whatever it is told), "another account" when it can't,
    "" when it can't be told (no file there, or no owner to ask, as on
    Windows)."""
    try:
        st = key.stat()
    except PermissionError:  # in a folder this account can't even look into
        return "another account" if hasattr(os, "getuid") else ""
    except OSError:
        return ""
    if not hasattr(os, "getuid"):
        return ""
    if st.st_uid == os.getuid() or os.access(key, os.R_OK):
        return "this account"
    return "another account"


def settings_writer(box: Path) -> str:
    """Who can change kernel.json, which names the public half every seal is
    checked by: "this account" when it can write the file or the folder it
    is in (a file in a folder you can write is yours to replace), "another
    account" when neither, "" when it can't be told."""
    f = box / "kernel.json"
    if not hasattr(os, "getuid") or not f.is_file():
        return ""
    if os.access(f, os.W_OK) or os.access(box, os.W_OK):
        return "this account"
    return "another account"


#: an account's name as useradd takes it
ACCOUNT = re.compile(r"[a-z_][a-z0-9_-]{0,30}")


def typed(who: str, argv: list[str], name: str) -> str:
    """One command as the person would type it: sudo before the
    administrator's, sudo -u before the keyholder's, nothing before theirs."""
    before = {"root": "sudo ", "you": ""}.get(who, f"sudo -u {name} ")
    return "    " + before + " ".join(shlex.quote(a) for a in argv)


def this_setup(box: Path) -> str:
    """Setup over this record as a line to type, Willow named in it: sudo
    keeps no WILLOW of the person's, and a new terminal may have none."""
    q = shlex.quote
    return (f"env WILLOW={q(str(Path(runtime.WILLOW_SOURCE).resolve()))} "
            f"{q(sys.executable)} {q(str(HERE / 'set_up.py'))} --box {q(str(box))}")  # fmt: skip


def owner_of(box: Path) -> str:
    """The account the record is a file of: the person's."""
    import pwd

    return pwd.getpwuid(box.stat().st_uid).pw_name


#: what the keyholder runs to try the record: can it add to it, by the system
TRIES = ("import os,sys;ok=os.access(sys.argv[1],os.W_OK);"
         'print("can add to it" if ok else "cannot add to "+sys.argv[1]);'
         "sys.exit(0 if ok else 1)")  # fmt: skip


def keyholder_steps(box: Path, name: str):
    """Way A as steps, each its words and its commands, a command being who
    runs it ("root", "you", or the keyholder) and its arguments: what
    `keyholder` prints and `carry_out` runs, from one list. A refusal is a
    line of words instead."""
    if not sys.platform.startswith("linux"):
        return ("refused: these lines are written for Linux only so far; macOS and "
                "Windows are in docs/OPEN.md, not built")  # fmt: skip
    if not ACCOUNT.fullmatch(name):
        return (f"refused: {name!r} isn't a name an account can have: small letters, "
                "digits, - and _, a letter first")  # fmt: skip
    box = box.resolve()
    cfg = json.loads((box / "kernel.json").read_text())
    if "pub" in cfg:
        return ("refused: this record already has a key pair, and its private half is "
                f"a file of this account's ({cfg.get('key')}). The kernel has no "
                "command that hands a private half to another account, and a copy "
                "of it would leave the first behind. Not built")  # fmt: skip
    import grp

    group = grp.getgrgid(box.stat().st_gid).gr_name
    beside = box.parent / (box.name + ".runtime")  # runtime.state, making nothing
    key = Path("/var/lib") / name / "key"
    # everything run as the keyholder, or by the administrator on a key, is the
    # copy only an administrator writes, by the system's Python: neither is
    # the person's to change, and neither lies behind a folder of theirs
    py = [helper_python(), "-E", "-s", "-B"]
    kernel = [*py, str(LIB / "willow" / "kernel.py")]
    # sudo keeps no WILLOW of yours, and setup needs to be told
    setup = ["env", f"WILLOW={Path(runtime.WILLOW_SOURCE).resolve()}",
             sys.executable, "-B", str(HERE / "set_up.py"), "--box", str(box)]  # fmt: skip
    both = [str(box)] + ([str(beside)] if beside.is_dir() else [])
    settings = str(box / "kernel.json")
    return [
        ([f"1. The account, with no way to sign in, in your group ({group}) so it can",
          "   add to your record, and a folder only it can open:"],
         [("root", ["useradd", "--system", "--no-create-home", "--shell",
                    "/usr/sbin/nologin", name]),
          ("root", ["usermod", "-aG", group, name]),
          ("root", ["install", "-d", "-o", name, "-g", name, "-m", "700",
                    str(key.parent)])]),
        (["2. Your record and what is kept beside it, written by both accounts from",
          f"   here on (your own files: no sudo); then {name} tries your record, so",
          "   a folder on the way that shuts it out stops this here, before anything",
          "   about sealing has changed:"],
         [("you", ["chmod", "-R", "g+rwX", *both]),
          ("you", ["find", *both, "-type", "d", "-exec", "chmod", "g+s", "{}", "+"]),
          # the system's own answer: some `test` commands leave out the groups
          # an account joined, which is the one way this account gets in
          (name, [*py, "-c", TRIES, str(box / "record.jsonl")])]),
        (["3. A copy of this code, and of the Willow it runs, where only an",
          f"   administrator writes. Everything {name} runs is that copy:"],
         [("root", [*setup, "--helper", name])]),
        ([f"4. The key pair, made by the kernel as {name}: the private half is born in",
          "   its folder and is never a file of yours. Its public half is written",
          "   down a second time where only an administrator writes, and from then",
          "   every door refuses a record that names another:"],
         [(name, [*kernel, "pair", "--box", str(box), "--key", str(key)]),
          ("root", [*setup, "--anchor"])]),
        (["5. The crossing, straight after 4 (between them nothing can be sealed), as",
          "   the administrator, who alone can read both keys: every seal you made",
          "   before is checked a last time and vouched for. Then your record's",
          "   settings become the keyholder's to change:"],
         [("root", [*kernel, "rekey", "--box", str(box)]),
          ("root", ["chown", name, settings]),
          ("root", ["chmod", "644", settings])]),
        (["6. Your word, and the helper that seals when it hears it, run as",
          f"   {name} from the machine's start (systemd). You are asked for the word",
          "   twice, here in this terminal; choose one you can keep, of 8",
          "   characters or more, that isn't a single dictionary word:"],
         [("root", [*py, str(LIB / "code" / "seal_helper.py"), "--set-word",
                    str(key.parent / "word")]),
          ("root", ["systemctl", "daemon-reload"]),
          ("root", ["systemctl", "enable", "--now", unit_of(name).name])]),
    ]  # fmt: skip


def keyholder(box: Path, name: str) -> list[str]:
    """The lines that put the key in an account of its own (way A): the
    keyholder is made, joins the group of the record's folder, and is where
    the kernel's own `pair` makes the private half, so it is never a file of
    the person's; `rekey` crosses; from then the seal page runs as the
    keyholder. Every line is the person's to run, in a terminal of their
    own: this prints, and runs and writes nothing, and never opens a key."""
    steps = keyholder_steps(box, name)
    if isinstance(steps, str):
        return [steps]
    box = box.resolve()
    q = shlex.quote
    old = json.loads((box / "kernel.json").read_text()).get("key")
    page = (f"env WILLOW={q(str(LIB / 'willow'))} {q(helper_python())} -E -s -B "
            f"{q(str(LIB / 'code' / 'seal_page.py'))}")  # fmt: skip
    me = this_setup(box)
    out = [
        f"The lines that put your key in an account of its own, {name}. Nothing here",
        "has run. Run each in a terminal of your own, in this order; the ones with",
        "sudo ask for your password, which is the point: an assistant running as you",
        "can't answer. Or have them all run in one go, with your password once:",
        "",
        f"    sudo {me} --keyholder {name} --do-it",
        "",
    ]
    for words, commands in steps:
        out += [*words, "", *(typed(who, argv, name) for who, argv in commands), ""]
    out += [
        f"7. Your old key ({old}) proves nothing after step 5. Put it",
        "   away or delete it yourself.",
        "",
        "From then on you seal as you did: your seal page, its launcher and the",
        "desktop dialog (ask-here), from your own account. At each seal or decline",
        "a dialog on your desktop asks for your word, and the helper seals when it",
        "is right. An assistant running as you can reach the helper, and has no",
        "word to give it. Questions, reports and everything a session does go on as",
        "they did, reading no key.",
        "",
        "After this code or its pin changes, the copy is renewed by the line of",
        "step 3, then: sudo systemctl restart " + unit_of(name).name,
        "Without the helper (steps 1 to 5 alone), sealing is the seal page run as",
        f"{name}, from the copy; open the link it prints:",
        "",
        f"    sudo -u {name} {page} --box {q(str(box))} --no-open",
        "",
        "What it doesn't hold yet: the public half is held for this record at this",
        "path. What tells each assistant which record to use is still a file of",
        "yours, so an assistant running as you could point itself at another record,",
        "one with a key of its own. And the helper knows your word, not you: a",
        "program running as you that drew a dialog like the real one could catch",
        "it as you typed. Run setup again to see what it says of your key",
        "and your record's settings. Steps 1 to 3 change nothing about sealing;",
        "from step 4 on, a seal is the keyholder's.",
        "",
        "To go back, your key a file of your own again:",
        "",
        f"    {me} --keyholder-back",
        "",
        f"If a line run as {name} says permission denied, {name} can't reach a folder",
        "on the way to your record: each needs to let your group through. One that",
        "shuts your group out stops it even where it lets everyone else by.",
    ]
    return out


def keyholder_back_steps(box: Path):
    """Going back from way A as steps: the keyholder's folder and the key in
    it become the person's where they lie (the record still names that path,
    so nothing of the kernel's is rewritten and no key is opened or copied),
    the record's settings theirs again, the public half written down for the
    administrator taken away, and the account removed."""
    if not sys.platform.startswith("linux"):
        return "refused: these lines are written for Linux only so far"
    box = box.resolve()
    keys = runtime.key_files(box)
    if not keys or not keys[0].parent.is_dir():
        return "refused: this record names no key in a folder that is there"
    import grp
    import pwd

    at = keys[0].parent
    try:
        name = pwd.getpwuid(at.stat().st_uid).pw_name
    except KeyError:
        return (
            f"refused: no account owns {at} any more; that one is yours to mend by hand"
        )
    mine = box.stat()
    if at.stat().st_uid == mine.st_uid:
        return "refused: your key is already kept in your own account"
    if at != Path("/var/lib") / name or not ACCOUNT.fullmatch(name):
        return (f"refused: {at} isn't a keyholder's folder as this code makes one "
                f"(/var/lib/NAME, owned by NAME), so it isn't this code's to undo")  # fmt: skip
    you = f"{pwd.getpwuid(mine.st_uid).pw_name}:{grp.getgrgid(mine.st_gid).gr_name}"
    settings = str(box / "kernel.json")
    helper = []
    if unit_of(name).exists():
        helper = [("root", ["systemctl", "disable", "--now", unit_of(name).name]),
                  ("root", ["rm", "-f", str(unit_of(name)), str(at / "word")]),
                  ("root", ["systemctl", "daemon-reload"])]  # fmt: skip
    return name, [
        *([(["0. The helper stopped, and what was kept of your word removed:"], helper)]
          if helper else []),
        (["1. The key, and the folder it is in, yours where they lie (your record",
          "   still names that path), and your record's settings yours to change:"],
         [("root", ["chown", "-R", you, str(at)]),
          ("root", ["chown", you, settings])]),
        (["2. The public half written down for the administrator, taken away, so no",
          f"   door holds your record to it; and the account {name}, removed:"],
         [("root", ["rm", "-f", str(runtime.anchor_file(box))]),
          ("root", ["userdel", name])]),
    ]  # fmt: skip


def keyholder_back(box: Path) -> list[str]:
    """The lines that undo way A, printed; this runs none."""
    got = keyholder_back_steps(box)
    if isinstance(got, str):
        return [got]
    name, steps = got
    me = this_setup(box.resolve())
    out = [
        f"The lines that make your key a file of your own again, and remove {name}.",
        "Nothing here has run. Run each yourself, or all in one go:",
        "",
        f"    sudo {me} --keyholder-back --do-it",
        "",
    ]
    for words, commands in steps:
        out += [*words, "", *(typed(who, argv, name) for who, argv in commands), ""]
    out += [
        "After it, the seal page, its launcher and the desktop dialog seal from",
        "your own account as they did, and any assistant running as you can read",
        "the key again. Your record keeps its key pair and every seal.",
    ]
    return out


def as_account(who: str, box: Path, name: str) -> dict:
    """What subprocess needs to run a command as that account, from a program
    the administrator started: nothing for the administrator's own."""
    if who == "root":
        return {}
    import pwd

    p = pwd.getpwuid(box.stat().st_uid) if who == "you" else pwd.getpwnam(name)
    return {"user": p.pw_uid, "group": p.pw_gid,
            "extra_groups": os.getgrouplist(p.pw_name, p.pw_gid),
            "env": {"HOME": p.pw_dir, "PATH": "/usr/sbin:/usr/bin:/sbin:/bin"}}  # fmt: skip


def run_as(who: str, argv: list[str], box: Path, name: str) -> tuple[int, str]:
    """Run one command of a step as its account; what it said, both streams.
    One that couldn't be started is a command that failed, said plainly."""
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin"}
    try:
        p = subprocess.run(argv, cwd="/", capture_output=True, text=True, check=False,
                           **{"env": env, **as_account(who, box, name)})  # fmt: skip
    except (OSError, KeyError) as e:
        return 126, f"it couldn't be started as {who}: {e}"
    return p.returncode, (p.stdout + p.stderr).strip()


class Told(list):
    """Lines kept, and said as they come where someone is watching: a run
    that stops to ask for a word has said what it is doing by then."""

    def __init__(self, tell=None):
        super().__init__()
        self.tell = tell

    def __iadd__(self, more):
        more = list(more)
        for ln in more if self.tell else ():
            self.tell(ln)
        return super().__iadd__(more)

    def append(self, one):
        self += [one]


def carry_out(
    steps, box: Path, name: str, run=run_as, root=None, tell=None
) -> list[str]:
    """Run the steps in order, as the administrator the person became by
    typing their password, and stop at the first command that fails, saying
    which and what it said. Nothing here opens a key: the kernel's own
    commands do, as the accounts the steps name."""
    if isinstance(steps, str):
        return [steps]
    if root is None:
        root = hasattr(os, "geteuid") and os.geteuid() == 0
    if not root:
        return ["refused: this changes accounts, which takes an administrator. Run "
                "it as setup prints it without --do-it, sudo and all; it asks for "
                "your password, which an assistant running as you can't give"]  # fmt: skip
    out, done = Told(tell), 0
    for words, commands in steps:
        out += words
        for who, argv in commands:
            out += [typed(who, argv, name)]
            code, told = run(who, argv, box, name)
            out += [f"      {ln}" for ln in told.splitlines()]
            if code != 0:
                out += ["", f"refused: that command failed ({code}), so it stopped there, "
                            f"after {done} that ran. Nothing after it has run; the lines "
                            "without --do-it are the rest, to finish by hand"]  # fmt: skip
                return out
            done += 1
        out.append("")
    out.append(f"Done: all {done} ran.")
    return out


def keyholder_now(box: Path, name: str, run=run_as, root=None, tell=None) -> list[str]:
    """Way A in one go: the same steps `keyholder` prints, run in order. An
    account by that name already there is refused, whoever's it is: this
    makes a new one, and never gives a key to one it didn't make."""
    steps = keyholder_steps(box, name)
    if isinstance(steps, str):
        return [steps]
    try:
        import pwd

        there = pwd.getpwnam(name)
        at = Path("/var/lib") / name
        ours = (there.pw_shell.endswith("nologin") and there.pw_uid < 1000
                and (not at.exists() or at.stat().st_uid == there.pw_uid)
                and not (at / "key").exists())  # fmt: skip
        if not ours:
            return [f"refused: there is already an account {name}, and it isn't one "
                    "this began and left unfinished (no sign-in, no key yet). Choose "
                    "a name no account has"]  # fmt: skip
        # one this began, stopped before any key: go on from it
        steps[0] = (steps[0][0], steps[0][1][1:])
    except KeyError:
        pass
    box = box.resolve()
    old = json.loads((box / "kernel.json").read_text()).get("key")
    out = carry_out(steps, box, name, run, root, tell)
    if not out[-1].startswith("Done"):
        return out
    return [
        *out,
        "",
        f"Your key is kept in the account {name} now, and your old key ({old})",
        "proves nothing: put it away or delete it yourself. You seal as you did,",
        "on your seal page; a dialog asks for your word each time.",
    ]


#: where the helper's own copy of this code and of the pinned Willow is put:
#: an administrator's folder, so what runs as the keyholder is nothing an
#: assistant running as the person can change
LIB = Path("/usr/local/lib/model-context-provider")
UNITS = Path("/etc/systemd/system")


def unit_of(name: str) -> Path:
    return UNITS / f"{name}-seal.service"


def helper_python() -> str:
    """The system's own Python for the helper: one in the person's folders
    is theirs to change. This one's, where there is no other."""
    return shutil.which("python3", path="/usr/bin:/bin") or sys.executable


def helper_unit(box: Path, name: str) -> str:
    """The service that keeps the helper running as the keyholder, from the
    code in LIB alone, on the Willow copied there."""
    return "\n".join([
        "[Unit]",
        "Description=Seals for one record, by the account that holds its key",
        "",
        "[Service]",
        f"User={name}",
        f"RuntimeDirectory={name}",
        "RuntimeDirectoryMode=0755",
        f"Environment=WILLOW={LIB / 'willow'}",
        # -E -s: nothing of anyone's environment or home is read as code
        f"ExecStart={helper_python()} -E -s -B {LIB / 'code' / 'seal_helper.py'} "
        f"--box {box}",
        "Restart=on-failure",
        "NoNewPrivileges=yes",
        "",
        "[Install]",
        "WantedBy=multi-user.target",
        "",
    ])  # fmt: skip


def write_helper(box: Path, name: str) -> list[str]:
    """Put a copy of this code and of the Willow it is pinned to where only
    an administrator writes, and write the service that runs the helper from
    there as the keyholder. Run again after this code or its pin changes:
    the helper refuses a seal page on another pin."""
    box = box.resolve()
    if not ACCOUNT.fullmatch(name):
        return [f"refused: {name!r} isn't a name an account can have"]
    if any(c in str(box) for c in "\n\r %\"'\\"):
        return [f"refused: {box} has a character a service's line can't carry"]
    off = willow_pin.problems(runtime.WILLOW, runtime.PIN)
    if off:
        return ["refused: the Willow here isn't the pinned one: " + "; ".join(off[:3])]
    try:
        for part in ("code", "willow"):
            shutil.rmtree(LIB / part, ignore_errors=True)
            (LIB / part).mkdir(mode=0o755, parents=True)
        for g in CODE:
            for f in sorted(HERE.glob(g)):
                to = LIB / "code" / f.relative_to(HERE)
                to.parent.mkdir(mode=0o755, exist_ok=True)
                shutil.copyfile(f, to)
        for rel in willow_pin.load(runtime.PIN)["files"]:
            to = LIB / "willow" / rel
            to.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
            shutil.copyfile(runtime.WILLOW / rel, to)
        for f in [LIB, *LIB.rglob("*")]:  # read by all, written by its owner
            f.chmod(0o755 if f.is_dir() else 0o644)
        off = willow_pin.problems(LIB / "willow", LIB / "code" / "willow.pin.json")
        if off:
            return ["refused: the copy isn't the pinned Willow: " + "; ".join(off[:3])]
        unit_of(name).write_text(helper_unit(box, name))
        unit_of(name).chmod(0o644)
    except OSError as e:
        return [f"refused: {LIB} or {unit_of(name)} couldn't be written "
                f"({type(e).__name__}): only an administrator writes there"]  # fmt: skip
    return [f"The helper's own copy of this code is in {LIB}, and its service is",
            f"{unit_of(name)}. Run this again after the code here changes."]  # fmt: skip


def write_anchor(box: Path) -> list[str]:
    """Write the record's public half down where only an administrator
    writes, by the record's whole path. Every door then refuses the record
    while its settings name another. No key is opened: the public half is
    read from the record's own settings."""
    box = box.resolve()
    try:
        pub = json.loads((box / "kernel.json").read_text()).get("pub")
    except (OSError, ValueError, AttributeError):
        pub = None
    if not isinstance(pub, str) or not pub:
        return ["refused: this record has no key pair, so there is no public half "
                "to write down"]  # fmt: skip
    f = runtime.anchor_file(box)
    try:
        f.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
        new = f.with_suffix(".new")
        new.write_text(json.dumps({"box": str(box), "pub": pub}, sort_keys=True) + "\n")
        new.chmod(0o644)
        os.replace(new, f)
    except OSError as e:
        return [f"refused: {f} couldn't be written ({type(e).__name__}): only an "
                "administrator writes there. Run: sudo " + this_setup(box) + " --anchor"]  # fmt: skip
    return [f"Written down: {f} holds the public half {pub[:16]}… for {box}.",
            "Every door refuses this record while its settings name another."]  # fmt: skip


def keys_reader(keys: list[Path]) -> str:
    """key_reader over every secret the box names (after the kernel's `pair`
    there are two until `rekey`): "this account" if it can read any of them,
    "another account" only when it can read none."""
    readers = {key_reader(k) for k in keys}
    if "this account" in readers:
        return "this account"
    return "another account" if readers == {"another account"} else ""


#: what runs when a door does: the runtime, the doors, and the pin that holds
#: Willow to the bytes it was built on (so Willow's own files need no more)
CODE = ("*.py", "doors/*.py", "willow.pin.json")


def code_writer(root: Path | None = None) -> str:
    """Who can change the code that runs when a door does, from what the
    system says of each file and folder, never their bytes: "this account"
    when the account setup runs as can change any of them (the one an
    assistant runs as, so it could change the guard itself, by a command the
    guard can't read as an edit), "another account" when it can change none,
    "" when it can't be told (as on Windows)."""
    if not hasattr(os, "getuid"):
        return ""
    root = HERE if root is None else root
    paths = [root, root / "doors", *(f for g in CODE for f in sorted(root.glob(g)))]
    for f in paths:
        try:
            st = f.stat()
        except OSError:
            continue
        if st.st_uid == os.getuid() or os.access(f, os.W_OK):
            return "this account"
    return "another account"


def on_wsl() -> bool:
    """Linux under Windows, where /etc/claude-code is the person's to write."""
    try:
        return "microsoft" in Path("/proc/version").read_text().lower()
    except OSError:
        return False


def managed(box: Path) -> dict:
    """What goes in Claude Code's managed settings: the hooks, then what an
    assistant's own code can't get past, since the system holds it, not a
    guard of words. The sandbox (not on Windows itself, where Claude Code
    has none) refuses every shell command it runs, and what that starts, a
    read of the key and a write to the record, the runtime's files or the
    code the doors run; no command may leave it, and Claude Code doesn't
    start without it. The file tools run outside the sandbox, so deny rules
    hold the same paths for them. Hooks and MCP servers run outside both:
    that is how sealing still reads the key."""
    box = box.resolve()
    keys = runtime.key_files(box)  # after the kernel's pair, the old secret too
    kept = [box, runtime.state(box).resolve(), HERE, runtime.WILLOW.resolve()]
    doc = claude_hooks(box)
    doc["permissions"] = {"deny": [*(f"{tool}(/{k})" for k in keys for tool in ("Read", "Edit")),
                                   *(f"Edit(/{d}/**)" for d in kept)]}  # fmt: skip
    if not sys.platform.startswith("win"):
        doc["sandbox"] = {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "filesystem": {"denyRead": [*map(str, keys)],
                           "denyWrite": [*map(str, keys), *map(str, kept)]},
        }  # fmt: skip
    return doc


def write_managed(box: Path) -> list[str]:
    """Claude Code's managed settings for this record (managed() says what),
    as a file of their own, and the line that installs it. That folder is an
    administrator's, so this never writes there: the person runs the line,
    with sudo. Once it is there, an assistant that can edit ~/.claude can't
    switch the guard door off, and disableAllHooks or a project's sandbox
    settings don't reach it. Refused on WSL, where that folder is the
    person's to write and so no barrier."""
    if on_wsl():
        return ["refused: on WSL, /etc/claude-code is yours to write, so managed "
                "settings there hold nothing against an assistant running as you. "
                "Use Windows' own, C:\\Program Files\\ClaudeCode, with Claude Code's "
                "wslInheritsWindowsSettings"]  # fmt: skip
    text = json.dumps(managed(box), indent=2) + "\n"
    made = Path.home() / ".claude" / "model-context-provider-managed.json"
    made.parent.mkdir(parents=True, exist_ok=True)
    made.write_text(text)
    to = managed_dir() / "managed-settings.d" / MANAGED_NAME
    if sys.platform.startswith("win"):
        install = f'copy "{made}" "{to}"   (in a terminal run as administrator)'
    elif sys.platform == "darwin":
        install = (f"sudo mkdir -p {shlex.quote(str(to.parent))} && "
                   f"sudo install -m 644 {shlex.quote(str(made))} {shlex.quote(str(to))}")  # fmt: skip
    else:
        install = (
            f"sudo install -D -m 644 {shlex.quote(str(made))} {shlex.quote(str(to))}"
        )
    return [
        f"wrote {made}: the hooks, the sandbox and the deny rules, for Claude Code's",
        "managed settings. Read it before you install it. Install it in a terminal of",
        "your own (it needs your administrator password), readable by everyone (644):",
        "a managed file Claude Code can't read is skipped without a word.",
        "",
        f"    {install}",
        "",
        "Then an assistant can't switch the guard door off by editing your settings,",
        "and no command it runs can read your key or change your record, this",
        f"runtime's files, or the code in {HERE} and {runtime.WILLOW}, whatever its words.",
        "What else it changes, for every project in Claude Code:",
        *(
            [
                "  - every shell command runs in Claude Code's sandbox: it writes only in the",
                "    project's folder, and network to a new host asks you first;",
                "  - Claude Code won't start where the sandbox can't run"
                + (
                    " (Linux needs bubblewrap and socat: sudo apt install bubblewrap socat);"
                    if sys.platform.startswith("linux")
                    else ";"
                ),
            ]
            if not sys.platform.startswith("win")
            else [
                "  - Windows itself has no sandbox: only the deny rules hold, for the file tools;"
            ]
        ),
        f"  - an assistant can't edit the Provider in {HERE}, nor the Willow it runs",
        f"    in {runtime.WILLOW}: work on the Provider in another checkout, not the",
        "    one the hooks run from (docs/OPEN.md).",
        "The same hooks in ~/.claude/settings.json can stay: a hook named twice runs once.",
        'To block every hook but managed ones too, add "allowManagedHooksOnly": true to the',
        "file before you install it; that blocks your own other hooks as well.",
    ]


#: where Cursor reads hooks an administrator set (its hooks reference,
#: "Enterprise"), on Linux and WSL: a file only root writes, so an assistant
#: running as the person can't switch the guard door off by editing it
CURSOR_MANAGED = Path("/etc/cursor/hooks.json")


def write_cursor_managed(box: Path) -> list[str]:
    """Cursor's hooks for this record, the guard door failing closed among
    them, as the file Cursor reads from its administrator's folder, and the
    line that installs it. That folder is root's, so this never writes
    there: the person runs the line, with sudo. Only Linux and WSL, where
    Cursor's docs name the place; a file there already is someone's, so it is
    never written over: merge by hand."""
    if not sys.platform.startswith("linux"):
        return ["refused: Cursor's docs name its administrator's hooks file for Linux "
                "and WSL only (/etc/cursor/hooks.json); elsewhere, --write cursor puts "
                "the same hooks in ~/.cursor/hooks.json"]  # fmt: skip
    made = Path.home() / ".cursor" / "model-context-provider-managed-hooks.json"
    made.parent.mkdir(parents=True, exist_ok=True)
    made.write_text(json.dumps(hosts.cursor_hooks(box), indent=2) + "\n")
    to = CURSOR_MANAGED
    if to.exists():
        return [f"wrote {made}: Cursor's hooks for your record, the guard door among them.",
                f"refused: {to} is there already, and is someone's: merge {made}'s hooks into it",
                "by hand, as root, rather than have it written over."]  # fmt: skip
    return [
        f"wrote {made}: Cursor's hooks for your record, the guard door among them,",
        "failing closed (a guard that can't answer is a No). Read it, then install it",
        "in a terminal of your own (it needs your administrator password):",
        "",
        f"    sudo install -D -m 644 {shlex.quote(str(made))} {shlex.quote(str(to))}",
        "",
        "Then an assistant in Cursor can't switch the guard door off by editing your",
        "settings. It guards by words, as every hook does: Cursor's shell has no rule",
        "that refuses one path, so a command an assistant builds can still get past it.",
        "The key in an account of its own is the guarantee that doesn't (docs/OPEN.md).",
    ]


COMMAND = "provider"


def write_command(box: Path) -> list[str]:
    """Save the person's own door as a command, `provider`, with their
    record and this Python filled in: ~/.local/bin/provider. One that is
    there and differs is never written over."""
    pipe = Path(__file__).resolve().parent / "doors" / "pipe.py"
    willow = os.environ.get("WILLOW")
    text = "#!/bin/sh\n# Model Context Provider: your own door, by words.\n" + (
        f"export WILLOW={shlex.quote(willow)}\n" if willow else ""
    ) + (
        f"exec {shlex.quote(sys.executable)} {shlex.quote(str(pipe))} "
        f'--box {shlex.quote(str(box.resolve()))} "$@"\n'
    )  # fmt: skip
    path = Path.home() / ".local" / "bin" / COMMAND
    if path.exists() and path.read_text() != text:
        return [f"refused: {path} is there already and differs; move it, then run this again"]  # fmt: skip
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)
    on_path = str(path.parent) in os.environ.get("PATH", "").split(os.pathsep)
    return [
        f"wrote {path}",
        f"Try it: {COMMAND} waiting",
        *(
            []
            if on_path
            else [f"{path.parent} isn't on your PATH yet: add it, or run {path}"]
        ),  # fmt: skip
    ]


def write(box: Path, which: str) -> list[str]:
    """Finish setup for one host, or all MCP hosts plus Claude's hooks; or
    save the person's own door as a command."""
    if which == "command":
        return write_command(box)
    if which == "managed":
        return write_managed(box)
    if which == "cursor-managed":
        return write_cursor_managed(box)
    if which == "claude-code":
        return write_claude_hooks(box)
    if which == "all":
        lines = write_claude_hooks(box)
        for name in hosts.HOSTS:
            if not hosts.here_now(name):
                continue  # not on this machine: no settings made for it
            lines.extend(hosts.write_host(name, box))
            if name == "cursor":
                lines.extend(hosts.write_cursor_hooks(box))
        return lines
    if which not in hosts.HOSTS:
        return [
            f"refused: no host called {which}; try hosts.py list, or claude-code, or all"
        ]
    lines = hosts.write_host(which, box)
    if which == "cursor":
        lines.extend(hosts.write_cursor_hooks(box))
    return lines


#: what to do instead when the model is on another machine of the person's
#: own: a tunnel, so the Provider asks this machine and the wire is SSH's.
#: Its own port, so a model already serving here can't answer in its place,
#: and a tunnel that couldn't open says so rather than leaving that port
#: to whatever holds it (docs/OPEN.md, "A model on the person's own rig")
TUNNEL = (
    "A model on another machine of yours: tunnel it to this one, "
    "ssh -N -o ExitOnForwardFailure=yes -L 21434:localhost:11434 you@rig, "
    "then --model http://127.0.0.1:21434/v1 NAME."
)


def name_model(box: Path, url: str, model: str) -> str:
    if not runtime.on_this_machine(url):
        return f"refused: {url} is not on this machine. {TUNNEL}"
    f = runtime.state(box) / "model.json"
    f.write_text(json.dumps({"url": url, "model": model}) + "\n")
    return f"wrote {f}"


def main(argv: list[str]) -> int:
    opts, i = {}, 0
    while i < len(argv):
        a = argv[i]
        if a in (
            "--stack",
            "--box",
            "--write",
            "--keyholder",
            "--helper",
        ) and i + 1 < len(argv):
            opts[a], i = argv[i + 1], i + 2
        elif a in ("--do-it", "--anchor", "--keyholder-back"):
            opts[a], i = True, i + 1
        elif a == "--model" and i + 2 < len(argv):
            opts[a], i = (argv[i + 1], argv[i + 2]), i + 3
        else:
            print(__doc__, file=sys.stderr)
            return 2
    if ("--stack" in opts) == ("--box" in opts):
        print("setup: one of --stack or --box", file=sys.stderr)
        return 2
    if "--stack" in opts:
        found = boxes(Path(opts["--stack"]))
        if not found:
            if stack_has_starter(Path(opts["--stack"])) is False:
                print(no_words_yet(Path(opts["--stack"])))
            print(f"No record under {opts['--stack']}/mine yet: seal your pick in "
                  "Willow's UI and press Start it, then run this again.")  # fmt: skip
            return 42
        if len(found) > 1:
            print("Your stack has a record for each folder. Run again with one:")
            print(
                "\n".join(
                    f"    python set_up.py --box {shlex.quote(str(b))}" for b in found
                )
            )
            return 42
        box = found[0]
    else:
        box = Path(opts["--box"])
        if not (box / "kernel.json").is_file():
            print(
                f"{box} isn't a record: Willow's UI makes one when you press Start it."
            )
            return 2
    stuck = runtime.in_reach(box)
    if stuck:
        print(f"refused: {stuck}", file=sys.stderr)
        return 2
    if "--anchor" in opts or "--do-it" in opts or "--helper" in opts:
        # an administrator's run: only what was asked, nothing checked or made
        # as them among the person's files
        said = []

        def tell(ln):
            said.append(ln)
            print(ln, flush=True)

        if "--anchor" in opts:
            lines = write_anchor(box)
        elif "--helper" in opts:
            lines = write_helper(box, opts["--helper"])
        elif "--keyholder-back" in opts:
            got = keyholder_back_steps(box)
            name, steps = got if isinstance(got, tuple) else ("", got)
            lines = carry_out(steps, box, name, tell=tell)
        elif "--keyholder" in opts:
            lines = keyholder_now(box, opts["--keyholder"], tell=tell)
        else:
            print("setup: --do-it goes with --keyholder NAME or --keyholder-back",
                  file=sys.stderr)  # fmt: skip
            return 2
        if lines[len(said) :]:
            print("\n".join(lines[len(said) :]))
        return 2 if any(ln.startswith("refused") for ln in lines) else 0
    if "--model" in opts:
        said = name_model(box, *opts["--model"])
        print(said)
        if said.startswith("refused"):
            return 2
    print(f"Your record: {box}\n")
    looked = check(box)
    for what, fine, said in looked:
        print(f"  {'ok ' if fine else '-- ' if fine is None else 'NO '} {what}: {said}")
    if any(fine is False for _, fine, _ in looked):
        print("\nFix what says NO first; nothing below would work without it.")
        return 2
    if "--keyholder-back" in opts:
        lines = keyholder_back(box)
        print("\n" + "\n".join(lines))
        return 2 if any(ln.startswith("refused") for ln in lines) else 0
    if "--keyholder" in opts:
        lines = keyholder(box, opts["--keyholder"])
        print("\n" + "\n".join(lines))
        return 2 if any(ln.startswith("refused") for ln in lines) else 0
    if "--write" in opts:
        lines = write(box, opts["--write"])
        print("\n" + "\n".join(lines))
        return 2 if any(ln.startswith("refused") for ln in lines) else 0
    print("\n" + paste(box))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
