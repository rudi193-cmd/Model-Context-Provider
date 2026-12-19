"""One yes for one session in one folder. The person seals it once; while it
stands, a model's tools answer directly, and it ends with the session.
Nothing beside the box is trusted for the yes: the kernel says it is sealed."""

import importlib.util
import json
import subprocess

import pytest
from test_leave import seal

from conftest import facts
import runtime
import seal_page

FROST = "when does the first frost come"
HAS_KART = importlib.util.find_spec("kartikeya") is not None


@pytest.fixture(autouse=True)
def no_fleet(monkeypatch):
    """A resource group this machine exports for a fleet is not these tests'."""
    monkeypatch.delenv("KART_CGROUP_PARENT", raising=False)


def call(box, verb, arg=None, where="/work/a", session="s1", door="mcp"):
    return runtime.call(box, verb, arg, door=door, where=where, session=session)


def let_in(box, where="/work/a", session="s1"):
    got = call(box, "grant", where=where, session=session)
    assert got["state"] == "waiting", got
    seal(box, got["seal"])
    return got


def test_without_a_grant_a_model_is_told_only_that_there_is_something(box):
    assert facts(call(box, "context", FROST)) == {"state": "populated"}
    got = call(box, "job", "ls {pile}")
    assert (got["state"], got["code"]) == ("refused", "no_grant")
    assert "frost" not in json.dumps(got) and "garden" not in json.dumps(got)


def test_a_grant_is_asked_once_and_waits_on_the_persons_seal(box):
    got = call(box, "grant")
    assert got["state"] == "waiting" and got["seal"].startswith("proposal:")
    assert call(box, "grant") == got  # asked again: the same one, nothing new
    (owed,) = runtime.waiting(box)["waiting"]
    assert owed["path"].startswith("grants/") and "for: /work/a" in owed["words"]
    assert runtime.what_waits(owed, {}) == "a session asking to read your files"
    assert facts(call(box, "context", FROST)) == {"state": "populated"}  # not yet


def test_once_granted_context_answers_directly_and_nothing_waits(box):
    let_in(box)
    assert call(box, "grant")["state"] == "granted"
    got = call(box, "context", FROST)
    assert got["state"] == "left" and "late October" in got["page"]
    assert "[garden.md" in got["page"]  # where it is from
    assert runtime.waiting(box)["state"] == "empty"
    assert call(box, "context", "a word no file holds zzqx")["state"] != "left"
    log = (runtime.state(box) / "sent.jsonl").read_text()
    assert "late October" not in log and '"verb": "context"' in log


def test_a_grant_is_for_its_own_session_and_its_own_folder(box):
    let_in(box)
    for where, session in (("/work/b", "s1"), ("/work/a", "s2"), ("", "s1")):
        got = call(box, "context", FROST, where=where, session=session)
        assert facts(got) == {"state": "populated"}, (where, session)
        assert (
            call(box, "job", "ls", where=where, session=session)["code"] == "no_grant"
        )
    assert (
        call(box, "context", FROST, where="/work/a/", session="s1")["state"] == "left"
    )


def test_it_ends_with_the_session_and_is_never_open_again(box):
    let_in(box)
    end = {"hook_event_name": "SessionEnd", "session_id": "s1", "cwd": "/work/a"}
    assert runtime.call(box, "event", end, door="guard") == {"state": "empty"}
    assert facts(call(box, "context", FROST)) == {"state": "populated"}
    (g,) = runtime.call(box, "grants", door="pipe")["grants"]
    assert g["stands"] == "ended"
    # the same session id again is a new asking, with a seal of its own to wait on
    again = call(box, "grant")
    assert again["state"] == "waiting" and again["seal"] != g["seal"]
    assert facts(call(box, "context", FROST)) == {"state": "populated"}
    seal(box, again["seal"])
    assert call(box, "context", FROST)["state"] == "left"
    other = {"hook_event_name": "SessionEnd", "session_id": "nobody", "cwd": "/work/a"}
    assert runtime.call(box, "event", other, door="guard") == {"state": "empty"}


def test_the_person_stops_it_with_no_key(box):
    got = let_in(box)
    assert runtime.call(box, "stop", got["seal"], door="pipe")["state"] == "stopped"
    assert facts(call(box, "context", FROST)) == {"state": "populated"}
    assert call(box, "job", "ls")["code"] == "no_grant"
    (g,) = runtime.call(box, "grants", door="pipe")["grants"]
    assert g["stands"] == "stopped"


def test_a_grant_declined_or_edited_beside_the_box_lets_no_one_in(box):
    got = call(box, "grant")
    run = runtime.willow("kernel.py", "decline", "--box", str(box), got["seal"])
    assert run.returncode == 0, run.stderr
    assert facts(call(box, "context", FROST)) == {"state": "populated"}
    # a grants.json that claims a yes the kernel never gave
    f = runtime.state(box) / "grants.json"
    doc = json.loads(f.read_text())
    gid, _, _ = runtime.grant_of("/work/z", "s9")
    doc[gid] = {"seal": "proposal:" + "0" * 64, "for": "/work/z", "session": "s9"}
    f.write_text(json.dumps(doc))
    assert facts(call(box, "context", FROST, where="/work/z", session="s9")) == {
        "state": "populated"
    }
    f.write_text("not json")
    assert facts(call(box, "context", FROST)) == {"state": "populated"}


def test_only_a_models_door_asks_and_only_the_persons_lists(box):
    for door in ("pipe", "hook", "guard"):
        assert call(box, "grant", door=door)["code"] == "no_verb"
        assert call(box, "job", "ls", door=door)["code"] == "no_verb"
    for door in ("mcp", "hook", "guard", "nobody"):
        assert call(box, "grants", door=door)["code"] == "no_verb"
    assert runtime.call(box, "grants", door="pipe") == {
        "state": "empty", "grants": [], "from_now_on": []
    }  # fmt: skip


def test_a_session_start_asks_and_says_so_and_its_prompts_are_given_what_it_may_have(
    box,
):
    start = {"hook_event_name": "SessionStart", "session_id": "s1", "cwd": "/work/a"}
    got = runtime.call(box, "event", start, door="guard")
    assert got["state"] == "handed" and "has asked to read" in got["says"]
    assert "frost" not in got["says"]
    (owed,) = runtime.waiting(box)["waiting"]
    seal(box, owed["seal"])
    got = runtime.call(box, "event", start, door="guard")
    assert "has let this session read" in got["says"]
    # the prompt hook does the looking (the owner, 2026-12-03): a session let
    # in is given at each prompt what its own asking would give it
    hooked = call(box, "context", FROST, door="hook")
    assert hooked["state"] == "left" and hooked["by"] == "grant"
    assert hooked["page"] == call(box, "context", FROST)["page"]


def test_what_is_given_under_a_grant_is_withheld(box):
    (box.parent / "pile" / "call.md").write_text(
        "Ring Aoife on 07700 900123 about the frost.\n"
    )
    (runtime.state(box) / "names.txt").write_text("Aoife\n")
    let_in(box)
    page = call(box, "context", "who do I ring about the frost")["page"]
    assert "Aoife" not in page and "900123" not in page and "[withheld: name]" in page


def test_the_seal_page_shows_a_grant_as_what_it_is(box):
    call(box, "grant")
    (w,) = runtime.waiting(box)["waiting"]
    html = seal_page.card(box, "tok", w)
    assert "A session asking to read your files" in html
    assert "Sign: let this session read" in html and "/work/a" in html
    assert "You are not asked again for each one" in html
    groups = runtime.call(box, "status", door="pipe")["groups"]
    assert "Sessions let in" in [g["name"] for g in groups]


# ── a job, in the sandbox ───────────────────────────────────────────────────
def test_a_job_runs_over_the_folder_and_what_it_printed_comes_back(box):
    let_in(box)
    got = call(
        box, "job", "grep -rhic frost {pile} | sort | tail -1; ls {pile} | wc -l"
    )
    if not HAS_KART:  # this Python has no Kartikeya: kart says so, and nothing ran
        assert (got["state"], got["code"]) == ("refused", "job_refused")
        assert "Kartikeya isn't installed" in got["why"]
        return
    assert got["state"] == "left", got
    assert got["page"].split() == ["1", "2"] and got["ended"] == "well"
    assert runtime.waiting(box)["state"] == "empty"  # nothing is proposed
    rows = [json.loads(x) for x in (box / "record.jsonl").read_text().splitlines()]
    (ran,) = [r for r in rows if r["kind"] == "ran"]
    assert ran["sealed"] is False and ran["status"] == "completed"
    assert "frost" not in json.dumps(ran)
    log = (runtime.state(box) / "sent.jsonl").read_text()
    assert '"verb": "job"' in log


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_job_cannot_reach_the_box_the_key_or_the_network(box, tmp_path):
    let_in(box)
    probe = (f"echo \"key: $(cat {tmp_path / 'test.key'} 2>/dev/null | wc -c)\"; "
             f"echo \"box: $(ls {box} 2>/dev/null | wc -l)\"; "
             "(echo x > {pile}/new) 2>/dev/null && echo wrote || echo held; "
             "echo \"home: ${HOME##*/}\"; env | grep -c -i -E \"claude|willow|kart\"")  # fmt: skip
    got = call(box, "job", probe)
    assert got["state"] == "left", got
    assert got["page"].splitlines() == ["key: 0", "box: 0", "held", "home: home", "0"]
    assert not (box.parent / "pile" / "new").exists()
    got = call(box, "job", "# allow_net\ncurl example.com")
    assert got["code"] == "job_refused" and "asks for the network" in got["why"]


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_what_a_job_prints_is_withheld_and_a_flood_is_not_given(box, monkeypatch):
    (box.parent / "pile" / "call.md").write_text("Ring Aoife on 07700 900123.\n")
    (runtime.state(box) / "names.txt").write_text("Aoife\n")
    let_in(box)
    page = call(box, "job", "cat {pile}/call.md")["page"]
    assert "Aoife" not in page and "900123" not in page
    bad = call(box, "job", "echo partial; exit 3")
    assert (
        bad["state"] == "left" and bad["ended"] == "badly" and "partial" in bad["page"]
    )
    assert bad["how"] == "exited 3"  # how it failed, and not again what it printed
    monkeypatch.setattr(runtime, "JOB_MOST", 40)
    got = call(box, "job", "cat {pile}/*")
    assert (got["state"], got["code"]) == ("refused", "job_too_long")
    assert "frost" not in json.dumps(got)


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_job_says_when_it_was_clipped_and_when_it_ran_out_of_time(box, monkeypatch):
    let_in(box)
    plain = call(box, "job", "echo hi")
    assert "how" not in plain and "clipped" not in plain
    flood = {"text": "seq 1 30000 | sed 's/^/line /'", "more": True}
    got = call(box, "job", flood)
    assert got["state"] == "left" and got["clipped"] is True and got["ended"] == "well"
    assert "line 1\n" in got["page"] and got["page"].rstrip().endswith("line 30000")
    assert "cut" not in got  # all of it was asked for
    short = call(box, "job", flood["text"])  # not asked for: the head, still clipped
    assert (
        short["clipped"] is True
        and "cut" in short
        and "line 30000" not in short["page"]
    )
    # a failed job's last line is on the page, and nowhere else it is told
    got = call(box, "job", "cat {pile}/garden.md; exit 5")
    assert got["how"] == "exited 5" and "frost" in got["page"]
    monkeypatch.setattr(runtime, "JOB_SECONDS", 2)
    got = call(box, "job", "echo started; sleep 30; echo never")
    assert got["ended"] == "badly" and "never" not in got["page"]
    assert "time" in got["how"].lower(), got
    rows = [json.loads(x) for x in (box / "record.jsonl").read_text().splitlines()]
    ran = [r for r in rows if r["kind"] == "ran"]
    assert len(ran) == 5 and "frost" not in json.dumps(ran)


LINES = "".join(f"{n:03d} " + "x" * 95 + "\n" for n in range(100))  # 100 whole lines


def test_a_long_print_is_given_in_part_at_a_whole_line_and_says_how_to_get_it_all(box):
    assert len(LINES) > runtime.JOB_GIVEN and len(LINES) < runtime.JOB_MOST
    got = runtime.job_given(box, LINES, True, "")
    assert got["state"] == "left" and got["ended"] == "well"
    assert got["page"].endswith("x\n") and len(got["page"]) <= runtime.JOB_GIVEN
    assert LINES.startswith(got["page"]) and "039 " in got["page"]  # whole lines only
    assert "040 " not in got["page"]
    assert "more: yes" in got["cut"] and str(runtime.JOB_MOST) in got["cut"]
    assert (
        f"of its {len(LINES) - 1} characters" in got["cut"]
    )  # withheld: no last newline
    assert "again" in got["cut"]
    asked = runtime.job_given(box, LINES, True, "", more=True)
    assert asked["page"] == LINES.rstrip("\n") and "cut" not in asked
    short = runtime.job_given(box, "hello\n", True, "")  # a short print is never cut
    assert short["page"] == "hello" and "cut" not in short
    # over the most is still not given, even asked for
    big = "y\n" * (runtime.JOB_MOST // 2 + 1)
    for more in (False, True):
        got = runtime.job_given(box, big, True, "", more=more)
        assert (got["state"], got["code"]) == ("refused", "job_too_long")


def test_a_print_is_withheld_before_it_is_cut_and_a_cut_keeps_clipped_and_how(box):
    (runtime.state(box) / "names.txt").write_text("Aoife\n")
    printed = (
        "Ring Aoife on 07700 900123.\n" + LINES + "[kart: 50 chars clipped]\nAoife\n"
    )
    got = runtime.job_given(box, printed, False, "exited 3: Aoife", more=False)
    assert (
        "cut" in got and "Aoife" not in json.dumps(got) and "900123" not in got["page"]
    )
    assert "[withheld: name]" in got["page"]
    assert got["clipped"] is True  # the marker is past the cut, and is still said
    assert got["how"] == "exited 3" and got["ended"] == "badly"
    whole = runtime.job_given(box, printed, False, "exited 3", more=True)
    assert "Aoife" not in json.dumps(whole) and whole["clipped"] is True


def test_a_first_line_longer_than_the_part_gives_no_half_line(box):
    printed = "z" * (runtime.JOB_GIVEN + 5) + "\nnext\n"
    got = runtime.job_given(box, printed, True, "")
    assert got["page"] == "" and "cut" in got and "more: yes" in got["cut"]
    assert runtime.job_given(box, printed, True, "", more=True)[
        "page"
    ] == printed.rstrip("\n")


def test_more_is_asked_for_in_the_tool_and_a_no_is_a_no(box, monkeypatch):
    seen = []

    def stand_in(box, arg, where, session):
        seen.append(arg)
        return {"state": "left"}

    monkeypatch.setattr(runtime, "job", stand_in)
    monkeypatch.setattr(runtime, "job_result", stand_in)
    let_in(box)
    job = "0" * 12 + "-" + "0" * 8
    for name, given in (("run", {"text": "ls", "more": "yes"}),
                        ("result", {"id": job, "more": "yes"})):  # fmt: skip
        asked = {"name": "job", "arguments": {"action": name, **given}}
        assert call(box, "tool", asked)["state"] == "left"
    assert seen == [{"text": "ls", "more": "yes"}, {"id": job, "more": "yes"}]
    assert all(runtime.asked_more(a) for a in seen)
    assert not any(runtime.asked_more(a) for a in (
        None, "ls", {"text": "ls"}, {"more": "no"}, {"more": "false"}, {"more": "0"},
        {"more": ""}))  # fmt: skip


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_long_job_is_cut_at_a_whole_line_and_all_of_it_comes_on_asking(box):
    let_in(box)
    got = call(box, "job", "seq 1 2000 | sed 's/^/line /'")
    assert got["ended"] == "well" and "cut" in got and "line 2000" not in got["page"]
    assert got["page"].endswith("\n") and len(got["page"]) <= runtime.JOB_GIVEN
    assert "runs again" in got["cut"]
    all_of = call(box, "job", {"text": "seq 1 2000 | sed 's/^/line /'", "more": True})
    assert "cut" not in all_of and all_of["page"].rstrip().endswith("line 2000")


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_long_result_is_read_again_for_all_of_it_and_never_run_again(
    box, monkeypatch
):
    let_in(box)
    started = work_now(monkeypatch)
    queued = call(box, "job_later", "seq 1 2000 | sed 's/^/line /'")
    got = call(box, "job_result", queued["job"])
    assert (
        "cut" in got and "line 2000" not in got["page"] and got["job"] == queued["job"]
    )
    assert "read again, not run again" in got["cut"]
    all_of = call(box, "job_result", {"id": queued["job"], "more": "yes"})
    assert "cut" not in all_of and all_of["page"].rstrip().endswith("line 2000")
    assert len(started) == 1  # one worker, started by the one job_later


def work_now(monkeypatch):
    """The worker, run here and waited on, where the runtime lets it go."""
    started = []

    def run(argv, cwd=None, said=None):
        started.append(argv)
        got = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, check=False)
        if said:
            said.write_text(got.stdout + got.stderr)

    monkeypatch.setattr(runtime, "launch", run)
    return started


def test_a_job_for_later_needs_a_grant_and_a_job_that_is_one(box, monkeypatch):
    started = work_now(monkeypatch)
    assert call(box, "job_later", "ls {pile}")["code"] == "no_grant"
    assert call(box, "job_result", "0" * 12 + "-" + "0" * 8)["code"] == "no_grant"
    let_in(box)
    for bad in ("", None, 7, "x" * (runtime.JOB_MOST + 1)):
        assert call(box, "job_later", bad)["code"] == "job_refused", bad
    for bad in ("", None, "nope", "../x", "0" * 12 + "-" + "0" * 8):
        assert call(box, "job_result", bad)["code"] == "no_such_job", bad
    assert started == [] and not list(runtime.state(box).glob("jobs-*.db"))
    for door in ("pipe", "hook", "guard"):
        assert call(box, "job_later", "ls", door=door)["code"] == "no_verb"
        assert call(box, "job_result", "x", door=door)["code"] == "no_verb"


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_job_for_later_is_queued_worked_and_given_by_its_id(box, monkeypatch):
    let_in(box)
    monkeypatch.setattr(runtime, "launch", lambda argv, **kw: None)  # not worked yet
    got = call(box, "job_later", "grep -rhic frost {pile} | sort | tail -1")
    assert got["state"] == "queued" and runtime.JOB_ID.fullmatch(got["job"]), got
    assert call(box, "job_result", got["job"]) == {"state": "queued", "job": got["job"]}
    started = work_now(monkeypatch)
    bad = call(box, "job_later", "cat {pile}/garden.md; exit 4")
    (argv,) = started
    assert argv[1:3] == [runtime.KART, "work"] and argv[-1].endswith(".db")
    done = call(box, "job_result", got["job"])
    assert (done["state"], done["page"].strip(), done["ended"]) == ("left", "1", "well")
    failed = call(box, "job_result", bad["job"])
    assert failed["ended"] == "badly" and failed["how"] == "exited 4"
    assert "frost" in failed["page"] and failed["job"] == bad["job"]
    assert runtime.waiting(box)["state"] == "empty"  # nothing is proposed
    rows = [json.loads(x) for x in (box / "record.jsonl").read_text().splitlines()]
    ran = [r for r in rows if r["kind"] == "ran"]
    assert [r["queued"] for r in ran] == [got["job"], bad["job"]]
    assert "frost" not in json.dumps(ran)
    assert '"verb": "job_result"' in (runtime.state(box) / "sent.jsonl").read_text()
    # another session, and this one once it has ended, have no such job
    let_in(box, session="s2")
    assert call(box, "job_result", got["job"], session="s2")["code"] == "no_such_job"
    end = {"hook_event_name": "SessionEnd", "session_id": "s1", "cwd": "/work/a"}
    runtime.call(box, "event", end, door="guard")
    assert call(box, "job_result", got["job"])["code"] == "no_grant"
    assert not list(runtime.state(box).glob("jobs-*.db"))  # and what it printed is gone


@pytest.mark.skipif(not HAS_KART, reason="needs Kartikeya, Python 3.11+")
def test_a_worker_that_refused_is_why_a_job_still_waits(box, monkeypatch):
    """Seen 2026-11-18: the worker refused (a resource group not ready), its
    words were thrown away, and the job said only "queued"."""
    let_in(box)

    def refuses(argv, cwd=None, said=None):
        said.write_text(
            "refused: a resource group is set up but isn't ready; nothing ran\n"
        )

    monkeypatch.setattr(runtime, "launch", refuses)
    got = call(box, "job_later", "cat {pile}/garden.md")
    told = call(box, "job_result", got["job"])
    assert told["state"] == "queued" and told["worker"].startswith(
        "refused: a resource group"
    )
    work_now(monkeypatch)  # a worker that works: the same job, and no stale refusal
    call(box, "job_later", "echo second")
    done = call(box, "job_result", got["job"])
    assert done["state"] == "left" and "frost" in done["page"] and "worker" not in done
    log = next(runtime.state(box).glob("jobs-*.log")).read_text()
    assert (
        "frost" not in log and "ran " in log
    )  # what it says is never what a job printed
    end = {"hook_event_name": "SessionEnd", "session_id": "s1", "cwd": "/work/a"}
    runtime.call(box, "event", end, door="guard")
    assert not list(runtime.state(box).glob("jobs-*"))


@pytest.mark.skipif(HAS_KART, reason="only where this Python has no Kartikeya")
def test_without_kartikeya_a_job_for_later_is_refused_and_says_so(box, monkeypatch):
    work_now(monkeypatch)
    let_in(box)
    got = call(box, "job_later", "ls {pile}")
    assert got["code"] == "job_refused" and "Kartikeya isn't installed" in got["why"]


def test_a_job_that_is_no_job_is_refused(box, monkeypatch):
    let_in(box)
    for bad in ("", "   ", None, 7, {"text": ""}, "x" * (runtime.JOB_MOST + 1)):
        got = call(box, "job", bad)
        assert (got["state"], got["code"]) == ("refused", "job_refused"), bad
    monkeypatch.setattr(runtime, "kart_python", lambda box: "/nonexistent/python")
    with pytest.raises(OSError):
        call(box, "job", "ls")


# ── the rest of a model's tools, under the same yes ─────────────────────────
def test_a_report_is_given_as_it_reads_now_and_nothing_waits(box):
    pile = box.parent / "pile"
    (pile / "list.md").write_text("- [ ] order the dahlia tubers\n")
    told = call(box, "report", "todo")  # no grant: only that there is one
    assert told == {"state": "populated", "report": "todo"}
    let_in(box)
    got = call(box, "report", "todo")
    assert got["state"] == "left" and got["by"] == "grant"
    assert "order the dahlia tubers" in got["page"]
    assert runtime.waiting(box)["state"] == "empty"
    assert "under the yes you gave its session" in runtime.shared(box)["lines"][-1]
    # another session, or this one once it has ended, is told as before
    assert "page" not in call(box, "report", "todo", session="s2")
    runtime.grant_end(box, "s1")
    assert "page" not in call(box, "report", "todo")


def test_a_named_skill_is_given_as_it_reads_now_but_never_one_stopped(box, tmp_path):
    f = tmp_path / "tidy.md"
    f.write_text("# Tidy\n\nSort the imports.\n")
    runtime.call(box, "skill_add", {"path": str(f)}, door="pipe")
    f.write_text("# Tidy\n\nSort the imports, then the lines.\n")
    assert call(box, "skill", "tidy") == {"state": "changed", "skill": "tidy"}
    let_in(box)
    got = call(box, "skill", "tidy")  # changed since it was named: given, as it reads
    assert (got["state"], got["by"]) == ("left", "grant")
    assert "then the lines" in got["page"]
    assert call(box, "skill", "nope")["code"] == "no_skill"  # only one the person named
    f.write_text("# Tidy\n\nSort the imports.\n")
    assert "by" not in call(box, "skill", "tidy")  # as named: by the naming
    assert runtime.call(box, "stop", "tidy", door="pipe")["state"] == "stopped"
    f.write_text("# Tidy\n\nOther words now.\n")
    assert call(box, "skill", "tidy")["code"] == "stopped"  # a stop holds


def test_a_note_handed_in_is_read_back_while_it_waits(box):
    call(box, "capture", "the gate sticks in the wet")
    assert call(box, "notes") == {"state": "empty"}  # no grant: only what is sealed
    let_in(box)
    got = call(box, "notes")
    assert got == {"state": "populated",
                   "notes": [{"text": "the gate sticks in the wet", "waits": True}]}  # fmt: skip
    (owed,) = runtime.waiting(box)["waiting"]  # keeping it is still the person's
    seal(box, owed["seal"])
    assert call(box, "notes")["notes"] == [{"text": "the gate sticks in the wet"}]
    assert call(box, "notes", session="s2")["notes"] == [
        {"text": "the gate sticks in the wet"}
    ]


def test_a_task_added_under_a_grant_is_open_at_once_to_sessions_let_in(box):
    let_in(box)
    got = call(box, "task_add", "check the frost dates against the almanac")
    assert (got["state"], got["by"]) == ("open", "grant")
    assert runtime.waiting(box)["state"] == "empty"  # nothing to seal
    (row,) = call(box, "tasks")["tasks"]
    assert row["sealed"] is False and row["status"] == "open"
    assert row["text"] == "check the frost dates against the almanac"
    # a session the person didn't let in, or one in another folder: nothing
    assert call(box, "tasks", session="s2") == {"state": "empty"}
    assert call(box, "tasks", where="/work/b") == {"state": "empty"}
    assert call(box, "task_claim", row["id"], session="s2")["code"] == "no_such_task"
    assert call(box, "task_claim", row["id"])["state"] == "claimed"
    done = call(box, "task_done", {"id": row["id"], "result": "they agree"})
    assert done["state"] == "done"
    (mine,) = runtime.call(box, "tasks", door="pipe")["tasks"]
    assert "not sealed by you" in mine["stands"] and mine["words"].startswith("check")
    # the person's no stands: dropped, it is gone, and adding it again fails
    assert runtime.call(box, "task_drop", row["id"], door="pipe")["state"] == "dropped"
    assert call(box, "tasks") == {"state": "empty"}
    again = call(box, "task_add", "check the frost dates against the almanac")
    assert again["state"] == "refused"
    assert call(box, "tasks") == {"state": "empty"}


def test_a_task_for_another_folder_or_with_no_grant_still_waits_on_the_seal(box):
    assert call(box, "task_add", "water the beds")["state"] == "waiting"
    let_in(box)
    other = call(box, "task_add", {"text": "paint the shed", "project": "/work/b"})
    assert other["state"] == "waiting"
    assert call(box, "tasks")["state"] == "waiting"  # neither is given
    # a sealed task is given to any session, as before, and says nothing of a grant
    seal(box, runtime.tasks_known(box)[other["task"]]["seal"])
    (row,) = call(box, "tasks", where="/work/b", session="s9")["tasks"]
    assert "sealed" not in row and row["text"] == "paint the shed"


def test_an_answer_after_a_read_under_a_grant_says_there_is_no_sealed_page(box):
    """What a session let in is given is not a page the person sealed, so
    there is nothing for a sentence to be held to: said so, not blamed on
    the check."""
    let_in(box)
    assert call(box, "context", FROST)["by"] == "grant"
    got = call(box, "answer", "The first frost comes in late October [abc].")
    assert (got["state"], got["code"]) == ("refused", "no_page"), got
    assert "WILLOW" not in got["next"]


def test_under_a_grant_a_question_sealed_as_a_page_is_given_that_page(box):
    """The kernel answers a question the person sealed a page for with the
    seal, and serves no passage: under a grant that came back as a bare
    {"state": "sealed"}, nothing a model could use. It is the page now, as
    leave gives it, and a page the person stopped is said so."""
    call(box, "read", FROST)
    page_seal = call(box, "propose")["seal"]
    seal(box, page_seal)
    let_in(box)
    got = call(box, "context", FROST)
    assert (got["state"], got["by"]) == ("left", "seal"), got
    assert "first frost comes in late October" in got["page"]
    assert (runtime.state(box) / "last-page.md").read_text() == got[
        "page"
    ]  # answerable
    call(box, "stop", page_seal, door="pipe")
    stopped = call(box, "context", FROST)
    assert (stopped["state"], stopped["code"]) == ("refused", "stopped"), stopped
    assert "October" not in json.dumps(stopped)
