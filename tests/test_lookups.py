"""The lookup server: Willow's bite-serve, one process a box that keeps its
record checked. A bite asked of it is the bite asked without it, its row the
same; the session door and the page start it, the page lists it and stops
it, and no model's door can do any of that. Without a runtime folder there
is no server, and the bite is as it was."""

import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

import runtime

pytestmark = pytest.mark.skipif(
    not hasattr(socket, "AF_UNIX"), reason="no Unix sockets"
)
DOOR = Path(__file__).resolve().parents[1] / "doors" / "session.py"


#: a stand-in for `ollama serve`: answers at OLLAMA_HOST until stopped
FAKE_OLLAMA = """#!{python}
import os, signal, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
host, port = os.environ["OLLAMA_HOST"].rsplit(":", 1)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Ollama is running")
    def log_message(self, *a): pass
signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
HTTPServer((host, int(port)), H).serve_forever()
"""


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def run_dir(monkeypatch):
    """A runtime folder of the test's own, with a short path, and every
    server started in it stopped after. A lookup server opens the line to
    the models, so a stand-in ollama is first on PATH and the line is at a
    free port: a test never starts the machine's own."""
    with tempfile.TemporaryDirectory(prefix="lk") as d:
        monkeypatch.setenv("PROVIDER_LOOKUPS", d)
        fake = Path(d) / "bin" / "ollama"
        fake.parent.mkdir()
        fake.write_text(FAKE_OLLAMA.format(python=sys.executable))
        fake.chmod(0o755)
        monkeypatch.setenv("PATH", f"{fake.parent}{os.pathsep}{os.environ['PATH']}")
        monkeypatch.setenv("PROVIDER_LINE_AT", f"127.0.0.1:{free_port()}")
        yield Path(d)
        for s in runtime.lookups_running():
            runtime.lookups_stop(s["id"])
        line = runtime.line_state()
        if line["state"] == "open":
            os.kill(int(line["pid"]), signal.SIGTERM)


def answering(box: Path, wait: float = 15) -> str:
    sock = runtime.lookup_socket(box)
    end = time.monotonic() + wait
    while time.monotonic() < end:
        if os.path.exists(sock) and runtime.lookups_running():
            return sock
        time.sleep(0.1)
    raise AssertionError("the lookup server never answered")


def last_row(box: Path) -> dict:
    row = json.loads((box / "record.jsonl").read_text().splitlines()[-1])
    return {k: v for k, v in row.items() if k not in ("ts", "n", "prev", "hash")}


def test_no_runtime_folder_no_server_and_the_bite_as_before(box):
    assert runtime.lookup_socket(box) is None
    got = runtime.call(box, "lookups_start", door="session")
    assert got["state"] == "off"
    assert runtime.bite(box, "tomatoes").returncode in (0, 42)


def test_a_bite_asked_of_the_server_is_the_bite_without_it(box, run_dir):
    without = runtime.bite(box, "tomatoes")
    row_without = last_row(box)
    assert runtime.call(box, "lookups_start", door="session")["state"] == "started"
    answering(box)
    assert runtime.call(box, "lookups_start", door="page")["state"] == "running"
    served = runtime.bite(box, "tomatoes")
    assert (served.returncode, served.stdout) == (without.returncode, without.stdout)
    assert last_row(box) == row_without
    [s] = runtime.lookups_running()
    assert s["bites"] == 1 and Path(s["box"]) == box.resolve()


def test_the_page_lists_and_stops_it(box, run_dir):
    runtime.call(box, "lookups_start", door="page")
    sock = answering(box)
    [s] = runtime.call(box, "lookups", door="page")["lookups"]
    assert runtime.call(box, "lookups_stop", s["id"], door="page")["state"] == "stopped"
    end = time.monotonic() + 10
    while os.path.exists(sock) and time.monotonic() < end:
        time.sleep(0.1)
    assert not os.path.exists(sock) and runtime.lookups_running() == []
    assert runtime.bite(box, "tomatoes").returncode in (0, 42)  # as before
    got = runtime.call(box, "lookups_stop", s["id"], door="page")
    assert got["code"] == "no_lookups"
    assert (
        runtime.call(box, "lookups_stop", "../x", door="page")["code"] == "no_lookups"
    )


@pytest.mark.parametrize("door", ["mcp", "hook", "guard"])
def test_no_model_or_host_door_can_start_list_or_stop_it(box, run_dir, door):
    for verb in ("lookups_start", "lookups", "lookups_stop"):
        got = runtime.call(box, verb, "0" * 16, door=door)
        assert got.get("state") == "refused", (verb, got)
    assert runtime.lookups_running() == []


def test_the_session_door_starts_it(box, run_dir):
    sent = json.dumps({"hook_event_name": "SessionStart", "session_id": "s1"})
    got = subprocess.run([sys.executable, str(DOOR), "--box", str(box)],
                         input=sent, capture_output=True, text=True, env=os.environ.copy())  # fmt: skip
    assert got.returncode == 0, got.stderr
    answering(box)
