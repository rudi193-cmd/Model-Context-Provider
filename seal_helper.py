"""seal_helper.py: the keyholder's side of a seal, behind your word. Python 3.9+.

    python seal_helper.py --box DIR [--socket PATH] [--word FILE]
    python seal_helper.py --set-word FILE

Where your key is kept in an account of its own (set_up.py --keyholder),
nothing running as you can read it, so nothing running as you can seal:
not your seal page, and not an assistant. This is what seals then. It runs
as the keyholder, from the machine's start, and listens on a socket only
your account and the keyholder's can reach. Your seal page, in your own
account as before, hands it one thing at a time: seal or decline, the name
of something that waits on you, and **your word**, which the page asked you
for in a dialog on your own desktop. A right word, and it carries out the
kernel's own `seal` or `decline`, exactly as the seal page did. A wrong
one, and nothing happens, and it waits longer before it hears another.

Your word is never kept: only what a slow one-way sum makes of it, in the
keyholder's folder, which your account can't open. `--set-word` asks for it
twice at a terminal and writes that. It is the administrator's line to run
(setup's steps run it once), so an assistant running as you can't set one.

This is not a door. It faces no model and decides nothing but whether the
word is yours; what may be sealed is still only what waits, by the runtime's
own list, and the seal is the kernel's, by its command line. The key is
read by the kernel and never by this file. No door imports it.

What it can't promise: it knows your word, not you. A program running as
you that showed you a dialog like the real one could catch the word as you
typed it. It hears a word again only after a wait that doubles with each
wrong one, so guessing is slow, not impossible: choose one that isn't a
single dictionary word.

Exit codes: 0 stopped, or the word set; 2 refused.
"""

from __future__ import annotations

import getpass
import hashlib
import hmac
import json
import os
import secrets
import socket
import struct
import sys
import time
from pathlib import Path

import runtime
import seal_page
import willow_pin

ROUNDS = 600_000  # of PBKDF2-HMAC-SHA256, each time a word is weighed
SHORTEST = 8  # characters in a word
MOST = 4096  # bytes of one asking; ours are a few hundred
LONGEST_WAIT = 300  # seconds, however many wrong words came before


def weighed(word: str, salt: bytes, rounds: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", word.encode("utf-8"), salt, rounds)


def set_word(at: Path, word: str, rounds: int = ROUNDS) -> str:
    """Write what the word weighs to, never the word, readable by its owner
    alone; "" when done, else why not."""
    if len(word) < SHORTEST:
        return f"a word of {SHORTEST} characters or more"
    salt = secrets.token_bytes(16)
    kept = {"salt": salt.hex(), "rounds": rounds,
            "sum": weighed(word, salt, rounds).hex()}  # fmt: skip
    new = at.with_name(at.name + ".new")
    try:
        fd = os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(kept, sort_keys=True) + "\n")
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            # the administrator sets it; it is the keyholder's, as its folder is
            st = at.parent.stat()
            os.chown(new, st.st_uid, st.st_gid)
        os.replace(new, at)
    except OSError as e:
        return f"{at} couldn't be written ({type(e).__name__})"
    return ""


def word_is(at: Path, word: str) -> bool:
    """Whether this is the word that was set. Anything unreadable: no."""
    try:
        if os.name == "posix" and at.stat().st_mode & 0o077:
            return False  # a sum others can read is one they can guess against
        kept = json.loads(at.read_text())
        salt, want = bytes.fromhex(kept["salt"]), bytes.fromhex(kept["sum"])
        rounds = int(kept["rounds"])
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return isinstance(word, str) and hmac.compare_digest(
        weighed(word, salt, rounds), want
    )


class Wrong:
    """How many wrong words in a row, and until when none is heard."""

    def __init__(self, clock=time.monotonic):
        self.clock, self.n, self.until = clock, 0, 0.0

    def waiting(self) -> int:
        return max(0, int(self.until - self.clock() + 0.999))

    def again(self):
        self.n += 1
        self.until = self.clock() + min(2**self.n, LONGEST_WAIT)

    def right(self):
        self.n, self.until = 0, 0.0


def answer(box: Path, asked, word_at: Path, wrong: Wrong) -> dict:
    """One asking, answered: seal or decline, a name, the word. Nothing is
    looked at before the word is right, so a wrong one learns nothing."""
    if (not isinstance(asked, dict) or asked.get("act") not in ("seal", "decline")
            or not isinstance(asked.get("seal"), str)
            or not seal_page.SUBJECT.fullmatch(asked["seal"])):  # fmt: skip
        return {"state": "refused", "why": "that isn't something this seals"}
    wait = wrong.waiting()
    if wait:
        return {"state": "refused", "wrong_word": True,
                "why": f"a wrong word was given; it hears another in {wait} s"}  # fmt: skip
    if not word_is(word_at, asked.get("word")):
        wrong.again()
        return {"state": "refused", "wrong_word": True,
                "why": "that isn't your word, so nothing was sealed. It hears "
                       f"another in {wrong.waiting()} s"}  # fmt: skip
    wrong.right()
    try:
        mine = willow_pin.load(runtime.PIN)["commit"]
    except (OSError, ValueError, KeyError):
        mine = ""
    if asked.get("pin") != mine:
        return {"state": "refused", "stale": True,
                "why": "the keyholder's copy of this code isn't the one your seal "
                       "page runs. An administrator renews it: set_up.py --box BOX "
                       "--keyholder NAME prints the line (--helper)"}  # fmt: skip
    return seal_page.carried(box, asked["act"], asked["seal"])


def peer(conn) -> int | None:
    """The account at the other end, where the system says (Linux)."""
    if not hasattr(socket, "SO_PEERCRED"):
        return None
    got = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
    return struct.unpack("3i", got)[1]


def heard(conn) -> object:
    """One line of JSON from the other end, or None."""
    conn.settimeout(10)
    data = b""
    try:
        while b"\n" not in data and len(data) <= MOST:
            more = conn.recv(MOST)
            if not more:
                break
            data += more
        return json.loads(data.split(b"\n", 1)[0].decode("utf-8"))
    except (OSError, ValueError):
        return None


def listening(box: Path, at: Path) -> socket.socket:
    """The socket, reachable by the record's group and no one else: the
    person's, which the keyholder is in."""
    try:
        at.unlink()
    except OSError:
        pass
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    was = os.umask(0o177)
    try:
        s.bind(str(at))
    finally:
        os.umask(was)
    os.chown(at, -1, box.stat().st_gid)
    os.chmod(at, 0o660)
    s.listen(4)
    return s


def serve(box: Path, s: socket.socket, word_at: Path, turns: int = 0) -> None:
    """Answer one asking at a time, for ever (or `turns` of them, in a test).
    Only the record's own account is heard, where the system says who asks."""
    wrong, owner, n = Wrong(), box.stat().st_uid, 0
    while not turns or n < turns:
        conn, _ = s.accept()
        n += 1
        with conn:
            try:
                who = peer(conn)
                if who is not None and who not in (owner, 0):
                    got = {"state": "refused", "why": "this record isn't yours"}
                else:
                    got = answer(box, heard(conn), word_at, wrong)
                conn.sendall((json.dumps(got) + "\n").encode("utf-8"))
            except OSError:
                continue


def asked_twice(ask=getpass.getpass) -> tuple[str, str]:
    """The word, asked at the terminal twice; ("", why) when they differ."""
    one = ask(f"Your word for sealing ({SHORTEST} characters or more): ")
    two = ask("Once more: ")
    return (one, "") if one == two else ("", "the two weren't the same")


def main(argv: list[str]) -> int:
    opts, i = {}, 0
    while i + 1 < len(argv) and argv[i] in (
        "--box",
        "--socket",
        "--word",
        "--set-word",
    ):
        opts[argv[i]], i = argv[i + 1], i + 2
    if i < len(argv) or ("--box" in opts) == ("--set-word" in opts):
        print(__doc__, file=sys.stderr)
        return 2
    if "--set-word" in opts:
        word, why = asked_twice()
        why = why or set_word(Path(opts["--set-word"]), word)
        print(f"refused: {why}; nothing was changed" if why else
              "Your word is set. It is asked for at each seal.")  # fmt: skip
        return 2 if why else 0
    box = Path(opts["--box"]).resolve()
    if not (box / "kernel.json").is_file():
        print(f"refused: {box} isn't a record", file=sys.stderr)
        return 2
    keys = runtime.key_files(box)
    if not keys or not os.access(keys[0], os.R_OK):
        print("refused: this account doesn't hold the record's key, so it "
              "couldn't seal", file=sys.stderr)  # fmt: skip
        return 2
    word_at = Path(opts["--word"]) if "--word" in opts else keys[0].parent / "word"
    at = Path(opts["--socket"]) if "--socket" in opts else runtime.helper_at(box)
    if at is None:
        print("refused: no place for a socket; name one with --socket", file=sys.stderr)
        return 2
    runtime.share_writes(box)  # what it writes beside the record is for both
    try:
        s = listening(box, at)
    except OSError as e:
        print(f"refused: {at} couldn't be listened on ({type(e).__name__})",
              file=sys.stderr)  # fmt: skip
        return 2
    try:
        serve(box, s, word_at)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
