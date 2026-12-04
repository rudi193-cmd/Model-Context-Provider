"""The line to this machine's models: open while a session is, closed after.

The runtime starts this when a session starts or the page opens, beside the
box's lookup server. It runs Ollama itself at Ollama's own address
(runtime.LINE_AT), so whatever asks Ollama on this machine asks through the
line, and stops it when no lookup server answers any more: 30 minutes after
the last lookup, or when the person presses Stop on Home. While it is
closed nothing answers at that address, so no model on this machine can be
asked, by the Provider or anything else.

For that to hold, nothing else may run Ollama there: Ollama's own service
is turned off by the person (sudo systemctl disable --now ollama). Until it
is, this finds the address taken, says so, and leaves.

It runs as the person, so its models are the person's own: Ollama's folder
in their home (~/.ollama/models), where a pull, a create or a remove works.

One runs at a time (a lock in the lookups folder). It never reads a box,
a record or a key; it seals nothing and is no door.

python model_line.py
"""

from __future__ import annotations

import fcntl
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import runtime

#: how often it looks whether a lookup server still answers, in seconds
EVERY = 5
#: how long it waits at the start for the lookup server it was started beside
FIRST = 30


def taken(at: str) -> bool:
    host, _, port = at.rpartition(":")
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((host, int(port))) == 0


def say(where: Path, doc: dict) -> None:
    tmp = where.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc))
    os.replace(tmp, where)


def main() -> int:
    run_dir = runtime.lookups_dir()
    if not run_dir or not os.path.isdir(run_dir):
        return 0
    lock = open(os.path.join(run_dir, "mcp-model-line.lock"), "w")  # noqa: SIM115
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return 0  # the line is already held open
    said = Path(run_dir, "mcp-model-line.json")
    end = time.monotonic() + FIRST
    while not runtime.lookups_alive():
        if time.monotonic() > end:
            say(said, {"state": "closed", "why": "no session is open"})
            return 0
        time.sleep(0.5)
    at = runtime.line_at()
    if taken(at):
        say(said, {"state": "closed", "why": f"something else answers at {at}: "
                   "Ollama's own service is still on (sudo systemctl disable --now ollama)"})  # fmt: skip
        return 3
    ollama = shutil.which("ollama")
    if not ollama:
        say(said, {"state": "closed", "why": "no ollama on this machine"})
        return 3
    # its models are where Ollama keeps them for this account (~/.ollama),
    # or where OLLAMA_MODELS says: the line's Ollama owns what it pulls
    env = {**os.environ, "OLLAMA_HOST": at}
    serve = subprocess.Popen(  # noqa: S603
        [ollama, "serve"], env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )  # fmt: skip
    since = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    say(said, {"state": "open", "at": at, "since": since, "pid": os.getpid()})

    def close(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, close)
    why = "the last session's lookups stopped"
    try:
        while serve.poll() is None:
            time.sleep(EVERY)
            if not runtime.lookups_alive():
                break
        else:
            why = "ollama stopped by itself"
    except KeyboardInterrupt:
        why = "stopped"
    finally:
        if serve.poll() is None:
            serve.terminate()
            try:
                serve.wait(timeout=10)
            except subprocess.TimeoutExpired:
                serve.kill()
        say(said, {"state": "closed", "why": why})
    return 0


if __name__ == "__main__":
    sys.exit(main())
