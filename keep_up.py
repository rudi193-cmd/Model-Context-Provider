"""Keeps the MCP door up for as long as the assistant's session is: the
assistant starts this in the door's place, and it starts the door.

    python keep_up.py --box DIR
    python keep_up.py [--watch FILE]... -- COMMAND...

An assistant starts its MCP server as a child, on a pipe of its own, so
nothing outside can hand a session a new one. This holds that pipe and
starts the door behind it, carrying each line across as it is. When the
door stops, each request it owed an answer is answered with that, in plain
words, and the next request starts a new door, handed again the
initialize the session opened with. When the door's own code or Willow's
pin has changed since it started (a repin, a pull), the next request
starts a new door between answers, so the session is never left on a pin
it no longer has.

It decides nothing and reads nothing: no door is imported, and nothing of
the person's passes here but on its way through. A door that stops three
times in a minute is not started again until the minute is out, and is
said so; one that hangs is still the assistant's to restart (/mcp).
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOOR = HERE / "doors" / "mcp.py"
#: what a door runs: a change to any of these, and the next door is a new one
WATCHED = ("willow.pin.json", "willow_pin.py", "runtime.py", "doors/mcp.py")
#: JSON-RPC's own code for an error inside the server
STOPPED = -32603
#: the door may stop this many times in WINDOW seconds before it waits
TRIES, WINDOW = 3, 60.0
#: how long a new door has to answer the initialize it is handed again
OPENING = 60.0

CUT = (
    "The Provider stopped before it answered this. A new one starts with "
    "the next request. What this asked may have been done in part: look "
    "before asking again."
)
RESTING = (
    "The Provider stopped {n} times in a minute, so it wasn't started again "
    "and this wasn't answered. Why it stopped is in the assistant's log for "
    "this server. It is tried again after a minute, or now with /mcp."
)


def stamp(paths: list[Path]) -> tuple:
    """Each watched file's size and time, or None where it isn't."""
    out = []
    for p in paths:
        try:
            st = p.stat()
        except OSError:
            out.append(None)
        else:
            out.append((st.st_mtime_ns, st.st_size))
    return tuple(out)


class Kept:
    """The one door behind the session's pipe, started again as needed."""

    def __init__(self, command: list[str], watched: list[Path], out=None):
        self.command, self.watched = command, watched
        self.out = out or sys.stdout
        self.lock = threading.Lock()
        self.door = None  # the door running now, or None
        self.carrier = None  # the thread carrying its lines out
        self.since = None  # what the watched files were when it started
        self.owed: dict = {}  # each of the client's requests it owes, by id
        self.opening = None  # the session's initialize, as the client sent it
        self.opened = None  # and its notifications/initialized
        self.handed = None  # the id of an initialize handed again
        self.ready = threading.Event()
        self.stops: list[float] = []  # when a door stopped by itself
        self.n = 0

    def say(self, msg: dict) -> None:
        with self.lock:
            print(json.dumps(msg), file=self.out, flush=True)

    def start(self) -> bool:
        self.since = stamp(self.watched)
        try:
            door = subprocess.Popen(  # its stderr is the assistant's log, as before
                self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                text=True, bufsize=1,
            )  # fmt: skip
        except OSError as e:
            print(f"keep_up: the door couldn't be started: {e}", file=sys.stderr)
            self.stops.append(time.monotonic())
            return False
        self.door = door
        self.carrier = threading.Thread(target=self.carry, args=(door,), daemon=True)
        self.carrier.start()
        if self.opening is None:
            return True
        self.n += 1
        msg = {**self.opening, "id": f"keep-up-opening-{self.n}"}
        self.handed = msg["id"]
        self.ready.clear()
        if not self.hand(json.dumps(msg)) or not self.ready.wait(OPENING):
            return False
        if door.poll() is not None:
            return False
        return self.opened is None or self.hand(self.opened)

    def hand(self, raw: str) -> bool:
        """One line to the door; False when it can't be."""
        door = self.door
        if door is None or door.poll() is not None:
            return False
        try:
            door.stdin.write(raw.rstrip("\n") + "\n")
            door.stdin.flush()
        except OSError:
            return False
        return True

    def carry(self, door) -> None:
        """Every line the door writes goes to the client as it is, but the
        answer to an initialize handed again, which is no one's."""
        for raw in door.stdout:
            try:
                msg = json.loads(raw)
            except ValueError:
                msg = None
            if isinstance(msg, dict) and "method" not in msg and "id" in msg:
                if msg["id"] == self.handed and self.handed is not None:
                    self.handed = None
                    self.ready.set()
                    continue
                with self.lock:
                    self.owed.pop(msg["id"], None)
            with self.lock:
                self.out.write(raw if raw.endswith("\n") else raw + "\n")
                self.out.flush()
        door.wait()
        self.ready.set()
        if door is self.door:  # it stopped by itself, not because it was retired
            self.stops.append(time.monotonic())
            self.door = None
            self.cut()

    def cut(self) -> None:
        """Every request still owed is answered: the door that owed it is gone."""
        with self.lock:
            owed, self.owed = list(self.owed), {}
        for mid in owed:
            self.say({"jsonrpc": "2.0", "id": mid,
                      "error": {"code": STOPPED, "message": CUT}})  # fmt: skip

    def retire(self) -> None:
        """The door ends as at the end of a session: its input closed, so
        each stream still open is told it ended."""
        door, carrier = self.door, self.carrier
        self.door = None
        if door is None:
            return
        try:
            door.stdin.close()
        except OSError:
            pass
        try:
            door.wait(10)
        except subprocess.TimeoutExpired:
            door.kill()
            door.wait()
        if carrier is not None:
            carrier.join(10)
        self.cut()

    def busy(self) -> bool:
        """Whether the door owes an answer other than an open stream's."""
        with self.lock:
            return any(m != "subscriptions/listen" for m in self.owed.values())

    def up(self) -> bool:
        """A door ready for the next request, started again if need be."""
        if self.door is not None and self.door.poll() is None:
            if stamp(self.watched) == self.since or self.busy():
                return True
            self.retire()  # its code or its pin moved: the next door is new
            return self.start()
        if self.carrier is not None:
            self.carrier.join(10)  # the door that stopped is answered for first
        now = time.monotonic()
        self.stops = [t for t in self.stops if now - t < WINDOW]
        if len(self.stops) >= TRIES:
            return False
        return self.start()

    def run(self, lines) -> int:
        self.start()
        for raw in lines:
            if not raw.strip():
                continue
            try:
                msg = json.loads(raw)
            except ValueError:
                msg = None
            method = msg.get("method") if isinstance(msg, dict) else None
            asks = method is not None and "id" in msg
            if asks and not self.up():
                self.say({"jsonrpc": "2.0", "id": msg["id"], "error": {
                    "code": STOPPED, "message": RESTING.format(n=len(self.stops))}})  # fmt: skip
                continue
            if method == "initialize":
                self.opening, self.opened = msg, None
            elif method == "notifications/initialized":
                self.opened = raw
            if asks:
                with self.lock:
                    self.owed[msg["id"]] = method
            if not self.hand(raw) and asks:
                door = self.door
                if door is not None:
                    door.wait()
                with self.lock:
                    lost = self.owed.pop(msg["id"], None) is not None
                if lost:
                    self.say({"jsonrpc": "2.0", "id": msg["id"],
                              "error": {"code": STOPPED, "message": CUT}})  # fmt: skip
        self.retire()
        return 0


def main(argv: list[str]) -> int:
    watched, command = [], None
    if "--" in argv:
        at = argv.index("--")
        argv, command = argv[:at], argv[at + 1 :]
    while argv[:1] == ["--watch"] and len(argv) > 1:
        watched.append(Path(argv[1]))
        argv = argv[2:]
    if command is None and len(argv) == 2 and argv[0] == "--box" and not watched:
        command = [sys.executable, str(DOOR), "--box", argv[1]]
        watched = [HERE / w for w in WATCHED]
    elif argv or not command:
        print("usage: keep_up.py --box DIR | keep_up.py [--watch FILE]... -- COMMAND...",
              file=sys.stderr)  # fmt: skip
        return 2
    return Kept(command, watched).run(sys.stdin)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
