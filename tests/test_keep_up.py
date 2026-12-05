"""keep_up.py: the session's pipe held while the door behind it stops and
starts again, each request it owed answered, and a door on an old pin or
old code replaced between answers."""

import json
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEEP = ROOT / "keep_up.py"

#: a door that says which process answered and how often it was opened;
#: "stop" ends it without an answer, and STOP_AT_ONCE ends it as it starts
FAKE = """
import json, os, sys
if os.environ.get("STOP_AT_ONCE"):
    sys.exit(3)
opened = 0
for raw in sys.stdin:
    msg = json.loads(raw)
    if msg.get("method") == "stop":
        sys.exit(1)
    if msg.get("method") == "initialize":
        opened += 1
    if "id" in msg and "method" in msg:
        print(json.dumps({"jsonrpc": "2.0", "id": msg["id"],
                          "result": {"pid": os.getpid(), "opened": opened}}), flush=True)
"""


class Session:
    def __init__(self, tmp_path, *extra, env=None):
        fake = tmp_path / "fake_door.py"
        fake.write_text(FAKE)
        self.watched = tmp_path / "pin.json"
        self.watched.write_text("{}")
        cmd = [sys.executable, str(KEEP), "--watch", str(self.watched), *extra,
               "--", sys.executable, str(fake)]  # fmt: skip
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1,
            env={**os.environ, **(env or {})},
        )  # fmt: skip
        self.lines = queue.Queue()
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for raw in self.proc.stdout:
            self.lines.put(json.loads(raw))

    def send(self, i, method, **params):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": method,
                                          "params": params}) + "\n")  # fmt: skip
        self.proc.stdin.flush()

    def notify(self, method):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        self.proc.stdin.flush()

    def got(self):
        return self.lines.get(timeout=30)

    def ask(self, i, method, **params):
        self.send(i, method, **params)
        return self.got()

    def close(self):
        self.proc.stdin.close()
        return self.proc.wait(30)


def test_lines_pass_through_as_they_are(tmp_path):
    s = Session(tmp_path)
    opened = s.ask(1, "initialize", protocolVersion="2025-11-25")
    s.notify("notifications/initialized")
    listed = s.ask(2, "tools/list")
    assert opened["id"] == 1 and listed["id"] == 2
    assert listed["result"]["pid"] == opened["result"]["pid"]
    assert s.close() == 0


def test_a_door_that_stops_owes_its_answer_and_the_next_request_has_a_new_one(tmp_path):
    s = Session(tmp_path)
    first = s.ask(1, "initialize", protocolVersion="2025-11-25")["result"]
    s.notify("notifications/initialized")
    cut = s.ask(2, "stop")
    assert cut["id"] == 2 and cut["error"]["code"] == -32603
    assert "stopped before it answered" in cut["error"]["message"]
    again = s.ask(3, "tools/list")
    assert again["id"] == 3  # the initialize handed again was answered to no one
    assert again["result"]["pid"] != first["pid"]
    assert again["result"]["opened"] == 1  # the new door was opened as the session was
    assert s.close() == 0


def test_a_door_whose_pin_moved_is_replaced_between_answers(tmp_path):
    s = Session(tmp_path)
    first = s.ask(1, "initialize", protocolVersion="2025-11-25")["result"]
    same = s.ask(2, "tools/list")["result"]
    assert same["pid"] == first["pid"]
    time.sleep(0.05)
    s.watched.write_text('{"commit": "new"}')
    moved = s.ask(3, "tools/list")["result"]
    assert moved["pid"] != first["pid"] and moved["opened"] == 1
    assert s.close() == 0


def test_a_door_that_keeps_stopping_rests_and_says_so(tmp_path):
    s = Session(tmp_path, env={"STOP_AT_ONCE": "1"})
    told = [s.ask(i, "tools/list") for i in range(1, 6)]
    assert all(t["error"]["code"] == -32603 for t in told)
    assert [t["id"] for t in told] == [1, 2, 3, 4, 5]
    assert "stopped 3 times in a minute" in told[-1]["error"]["message"]
    assert s.close() == 0


def test_the_real_door_answers_through_it(box, tmp_path):
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-11-25", "capabilities": {}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]  # fmt: skip
    run = subprocess.run(
        [sys.executable, str(KEEP), "--box", str(box)],
        input="".join(json.dumps(m) + "\n" for m in msgs),
        capture_output=True, text=True, check=False, timeout=120,
    )  # fmt: skip
    got = [json.loads(ln) for ln in run.stdout.splitlines()]
    ids = [g.get("id") for g in got if "id" in g]
    assert ids == [1, 2], run.stderr
    assert got[-1]["result"]["tools"]


def test_it_imports_no_door_and_nothing_that_decides():
    text = KEEP.read_text()
    assert "import runtime" not in text and "from doors" not in text
