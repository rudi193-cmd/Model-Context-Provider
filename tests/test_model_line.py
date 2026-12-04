"""The line to this machine's models: Ollama runs at the line's address while
a session's lookup server answers, and nothing answers there once the last
one stops. Something else at that address keeps it closed, and says so. A
stand-in `ollama` here; never the real one."""

import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_lookups import answering, run_dir  # noqa: F401  (a fixture)

import runtime

pytestmark = pytest.mark.skipif(
    not hasattr(socket, "AF_UNIX"), reason="no Unix sockets"
)
LINE = Path(__file__).resolve().parents[1] / "model_line.py"


def answers(at: str) -> bool:
    host, _, port = at.rpartition(":")
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((host, int(port))) == 0


def until(test, wait: float = 20) -> bool:
    end = time.monotonic() + wait
    while time.monotonic() < end:
        if test():
            return True
        time.sleep(0.2)
    return False


@pytest.fixture
def line(run_dir):  # noqa: F811
    """The line's address: a free port, a stand-in ollama (run_dir)."""
    return runtime.line_at()


def test_the_line_opens_with_a_session_and_closes_when_its_lookups_stop(box, line):
    assert runtime.line_state()["state"] == "closed" and not answers(line)
    runtime.call(box, "lookups_start", door="session")
    answering(box)
    assert until(lambda: runtime.line_state()["state"] == "open" and answers(line))
    assert runtime.line_state()["at"] == line
    (runtime.state(box) / "model.json").write_text(
        json.dumps({"url": f"http://{line}/v1", "model": "m"})
    )
    assert runtime.the_local_model(box) is not None  # open: a model may be asked
    assert runtime.line_start()  # a second start finds the first and leaves
    [s] = runtime.lookups_running()
    runtime.call(box, "lookups_stop", s["id"], door="page")
    assert until(lambda: not answers(line))
    assert until(lambda: runtime.line_state()["state"] == "closed")
    with pytest.raises(runtime.LineClosed):
        runtime.the_local_model(box)
    got = runtime.call(box, "draft", "tomatoes", door="pipe")
    assert got.get("code") == "line_closed", got


def test_something_else_at_the_address_keeps_it_closed_and_says_so(box, line):
    host, _, port = line.rpartition(":")
    with socket.socket() as held:
        held.bind((host, int(port)))
        held.listen()
        runtime.call(box, "lookups_start", door="session")
        answering(box)
        assert until(lambda: "something else" in runtime.line_state().get("why", ""))
        got = subprocess.run(
            [sys.executable, str(LINE)], capture_output=True, check=False
        )
        assert got.returncode == 3
    assert runtime.line_state()["state"] == "closed"


def test_no_lookups_folder_no_line(box, monkeypatch):
    monkeypatch.setenv("PROVIDER_LOOKUPS", "")
    assert runtime.line_start() is False
    assert runtime.line_state()["state"] == "closed"
