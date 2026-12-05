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
#: "stop" ends it without an answer, and STOP_AT_ONCE ends it as it starts.
#: For the watch: "hang" does nothing; "spin" works S seconds without a
#: beat; "beat" waits S seconds beating as the runtime does; "child" starts
#: a program, writes its pid to PIDFILE and waits on it; "ask" asks the
#: client and waits for the answer.
FAKE = """
import json, os, subprocess, sys, time
if os.environ.get("STOP_AT_ONCE"):
    sys.exit(3)
opened = 0
for raw in sys.stdin:
    msg = json.loads(raw)
    method, p = msg.get("method"), msg.get("params") or {}
    if method == "stop":
        sys.exit(1)
    if method == "hang":
        time.sleep(10_000)
    if method == "spin":
        end = time.monotonic() + p["s"]
        while time.monotonic() < end:
            pass
    if method == "beat":
        end = time.monotonic() + p["s"]
        while time.monotonic() < end:
            os.utime(os.environ["KEEP_UP_BEAT"])
            time.sleep(0.3)
    if method == "child":
        kid = subprocess.Popen(["sleep", "10000"])
        open(p["pidfile"], "w").write(str(kid.pid))
        kid.wait()
    if method == "ask":
        print(json.dumps({"jsonrpc": "2.0", "id": "door-1", "method": "sampling/createMessage",
                          "params": {}}), flush=True)
        sys.stdin.readline()
    if method == "initialize":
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


# ── a door that hangs ────────────────────────────────────────────────────────
QUIET = ("--quiet", "1.5")


def opened_with(s):
    first = s.ask(1, "initialize", protocolVersion="2025-11-25")["result"]
    s.notify("notifications/initialized")
    return first


def test_a_door_that_does_nothing_is_stopped_and_what_it_owed_is_answered(tmp_path):
    s = Session(tmp_path, *QUIET)
    first = opened_with(s)
    began = time.monotonic()
    cut = s.ask(2, "hang")
    assert cut["id"] == 2 and cut["error"]["code"] == -32603
    assert "did nothing on this for 1.5 seconds" in cut["error"]["message"]
    assert time.monotonic() - began < 15
    again = s.ask(3, "tools/list")["result"]
    assert again["pid"] != first["pid"] and again["opened"] == 1
    assert s.close() == 0


def test_a_door_that_works_or_beats_is_never_stopped_for_it(tmp_path):
    s = Session(tmp_path, *QUIET)
    first = opened_with(s)
    for i, method in ((2, "spin"), (3, "beat")):  # each over twice the limit
        got = s.ask(i, method, s=4)
        assert got["id"] == i and got["result"]["pid"] == first["pid"], got
    assert s.close() == 0


def test_a_door_waiting_on_the_client_is_never_stopped_for_it(tmp_path):
    s = Session(tmp_path, *QUIET)
    first = opened_with(s)
    s.send(2, "ask")
    asked = s.got()
    assert asked["method"] == "sampling/createMessage"
    time.sleep(4)  # the person's assistant drafting, over twice the limit
    s.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": asked["id"],
                                   "result": {"content": {}}}) + "\n")  # fmt: skip
    s.proc.stdin.flush()
    got = s.got()
    assert got["id"] == 2 and got["result"]["pid"] == first["pid"], got
    assert s.close() == 0


def test_what_a_hung_door_started_is_stopped_with_it(tmp_path):
    s = Session(tmp_path, *QUIET)
    opened_with(s)
    pidfile = tmp_path / "kid.pid"
    cut = s.ask(2, "child", pidfile=str(pidfile))
    assert "did nothing" in cut["error"]["message"]
    kid = int(pidfile.read_text())
    for _ in range(50):  # reaped by no one here, so gone or a zombie
        try:
            state = Path(f"/proc/{kid}/stat").read_text().rpartition(")")[2].split()[0]
        except OSError:
            break
        if state == "Z":
            break
        time.sleep(0.1)
    else:
        raise AssertionError(f"{kid} still runs")
    assert s.close() == 0


def test_without_quiet_a_command_door_is_not_watched(tmp_path):
    s = Session(tmp_path)
    opened_with(s)
    s.send(2, "spin", s=0.1)
    assert s.got()["id"] == 2
    assert s.close() == 0


def test_the_runtime_beats_only_at_a_step_of_work(tmp_path, monkeypatch):
    import runtime

    f = tmp_path / "beat"
    f.write_text("")
    os.utime(f, (0, 0))
    monkeypatch.setattr(runtime, "BEAT", str(f))
    monkeypatch.setattr(runtime, "_BEAT_AT", [0.0])
    runtime.willow("kernel.py", "--help")
    assert f.stat().st_mtime > 0
    os.utime(f, (0, 0))
    runtime.beat()  # within the second: once is enough
    assert f.stat().st_mtime == 0


def test_a_bad_quiet_is_refused():
    for argv in (["--quiet", "0", "--box", "x"], ["--quiet", "soon", "--", "true"]):
        got = subprocess.run([sys.executable, str(KEEP), *argv], capture_output=True,
                             text=True, check=False, timeout=30)  # fmt: skip
        assert got.returncode == 2 and "usage" in got.stderr
