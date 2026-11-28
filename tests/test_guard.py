"""The guard door: Willow's hooks around what an assistant does, decided by
the runtime, carried by a door that decides nothing."""

import json
import subprocess
import sys
from pathlib import Path

import runtime

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "doors" / "guard.py"
HOOK = ROOT / "doors" / "hook.py"
A_KEY = "sk-ant-api03-" + "A1b2C3d4" * 6


def guard(box, sent):
    return subprocess.run(
        [sys.executable, str(GUARD), "--box", str(box)],
        input=sent if isinstance(sent, str) else json.dumps(sent),
        capture_output=True, text=True, check=False,
    )  # fmt: skip


def before(tool, session="s1", **given):
    return {"hook_event_name": "PreToolUse", "session_id": session,
            "tool_name": tool, "tool_input": given}  # fmt: skip


def after(command, code, session="s1"):
    return {"hook_event_name": "PostToolUse", "session_id": session,
            "tool_name": "Bash", "tool_input": {"command": command},
            "tool_response": {"exit_code": code}}  # fmt: skip


def rows(box, kind):
    lines = (box / "record.jsonl").read_text().splitlines()
    return [r for r in map(json.loads, lines) if r.get("kind") == kind]


def test_a_call_that_names_the_key_is_blocked_and_says_which_rule(box, tmp_path):
    run = guard(box, before("Read", file_path=str(box.parent / "test.key")))
    assert run.returncode == 2
    assert "rule key" in run.stderr and run.stdout == ""


def test_a_command_that_seals_or_declines_is_blocked(box):
    """Willow's bug #91: seal and decline read the key themselves, so a
    command that runs them names no key and writes nothing by hand. The
    guard door has hook-guard's seal rule, on any box and any kernel."""
    subj = "proposal:" + "0" * 64
    for verb in ("seal", "decline"):
        cmd = f"python3 {runtime.WILLOW / 'kernel.py'} {verb} --box {box} {subj}"
        run = guard(box, before("Bash", command=cmd))
        assert run.returncode == 2 and "rule seal" in run.stderr, run.stderr
    asked = f"python3 {runtime.WILLOW / 'kernel.py'} bite --box {box} 'when do I seal the jars'"
    assert guard(box, before("Bash", command=asked)).returncode == 0


def test_a_command_that_runs_the_persons_own_door_is_blocked(box, tmp_path):
    """Found 2026-11-20: a model's shell could run the person's door. The
    pipe hands back passages with no seal (it is theirs), and takes stop,
    restore and share_send; the seal programs carry the person's click.
    Running one is refused, by the runtime before Willow's guards."""
    pipe, page, prompt = (
        ROOT / "doors" / "pipe.py",
        ROOT / "seal_page.py",
        ROOT / "seal_prompt.py",
    )
    for command in (
        f'python3 {pipe} --box {box} <<< \'{{"read": "frost"}}\'',
        f'echo \'{{"stop": "x"}}\' | python3 {pipe} --box {box}',
        f"env WILLOW=/w python3 -u {pipe} --box {box}",
        f"timeout 5 python3.11 {pipe} --box {box}",
        "provider read frost",
        "cd /tmp && provider share_send answers=last for=Walt",
        "~/.local/bin/provider waiting",
        f"python3 {page} --box {box}",
        f"nohup python3 {prompt} --box {box} --seal proposal:{'0' * 64} &",
        f"{pipe} --box {box}",
    ):
        run = guard(box, before("Bash", command=command))
        assert run.returncode == 2 and "rule own-door" in run.stderr, command
    # each one is on the sent log, as any blocked call is: by whom, never its words
    sent = (runtime.state(box) / "sent.jsonl").read_text()
    assert '"by": "provider"' in sent and "frost" not in sent
    # relative to the call's own folder, as the host sends it
    sent = {**before("Bash", command="python3 doors/pipe.py --box B"), "cwd": str(ROOT)}
    assert guard(box, sent).returncode == 2
    # reading a door, or the word anywhere else, is not running it
    for command in (
        f"cat {pipe}",
        f"grep -n provider {ROOT / 'README.md'}",
        "git log --grep provider",
        f"python3 -m pytest -q {ROOT / 'tests' / 'test_shared.py'}",
        f"sed -n 1,20p {page}",
    ):
        assert guard(box, before("Bash", command=command)).returncode == 0, command
    assert runtime.persons_door("echo provider") == ""


def test_a_write_into_the_record_is_blocked(box):
    run = guard(box, before("Write", file_path=str(box / "record.jsonl"), content="x"))
    assert run.returncode == 2 and "rule box-write" in run.stderr
    run = guard(box, before("Bash", command=f"rm {box}/record.jsonl"))
    assert run.returncode == 2 and "rule box-write" in run.stderr


def test_a_secret_in_what_is_written_is_blocked_and_never_shown(box, tmp_path):
    run = guard(box, before("Write", file_path=str(tmp_path / "n.md"), content=A_KEY))
    assert run.returncode == 2 and "a key" in run.stderr
    assert A_KEY not in run.stderr + run.stdout
    sent = (runtime.state(box) / "sent.jsonl").read_text()
    assert A_KEY not in sent and '"by": "hook-leaks"' in sent


def test_an_edit_waits_for_a_read_of_the_file_as_it_is_now(box, tmp_path):
    f = tmp_path / "notes.md"
    f.write_text("one\n")
    edit = before("Edit", file_path=str(f), old_string="one", new_string="two")
    run = guard(box, edit)
    assert run.returncode == 2 and "never read" in run.stderr
    assert guard(box, before("Read", file_path=str(f))).returncode == 0
    assert guard(box, edit).returncode == 0
    f.write_text("three\n")  # changed since it was read
    assert "changed" in guard(box, edit).stderr


def test_a_new_file_needs_no_read(box, tmp_path):
    run = guard(box, before("Write", file_path=str(tmp_path / "new.md"), content="x"))
    assert (run.returncode, run.stderr) == (0, "")


def test_the_third_try_of_a_command_that_failed_twice_is_blocked(box):
    cmd = before("Bash", command="make test")
    for _ in range(2):
        assert guard(box, cmd).returncode == 0
        assert guard(box, after("make test", 1)).returncode == 0
    run = guard(box, cmd)
    assert run.returncode == 2 and "failed 2 times" in run.stderr
    assert "make test" not in (box / "record.jsonl").read_text()  # by hash only
    assert guard(box, before("Bash", "s2", command="make test")).returncode == 0


def test_a_command_that_failed_twice_in_claude_code_is_blocked_the_third_time(box):
    """What Claude Code 2.1 sends for a failed command, captured from a real
    session on 2026-11-17: PostToolUseFailure, the exit code only in error."""
    failed = {"hook_event_name": "PostToolUseFailure", "session_id": "s1",
              "tool_name": "Bash", "tool_input": {"command": "ls /no/such"},
              "error": "Exit code 2\nls: cannot access '/no/such': No such file",
              "is_interrupt": False}  # fmt: skip
    cmd = before("Bash", command="ls /no/such")
    for _ in range(2):
        assert guard(box, cmd).returncode == 0
        assert guard(box, failed).returncode == 0
    run = guard(box, cmd)
    assert run.returncode == 2 and "failed 2 times with exit 2" in run.stderr


def test_a_command_the_person_denied_is_blocked_only_once_they_deny_it(box):
    push = before("Bash", command="git push --force origin main")
    assert guard(box, push).returncode == 0  # no deny.txt: that guard isn't asked
    (runtime.state(box) / "deny.txt").write_text("# mine\ngit push --force\n")
    run = guard(box, push)
    assert run.returncode == 2 and "matches the rule" in run.stderr
    assert guard(box, before("Bash", command="git push origin main")).returncode == 0


def test_a_guard_that_cannot_run_lets_nothing_through(box, monkeypatch):
    (runtime.state(box) / "deny.txt").write_text('rm "unclosed\n')
    run = guard(box, before("Bash", command="ls"))
    assert run.returncode == 2 and "couldn't run" in run.stderr
    monkeypatch.setattr(runtime, "HOOK_GUARD", "no/such/guard.py")
    got = runtime.call(box, "event", before("Bash", command="ls"), door="guard")
    assert (got["state"], got["code"]) == ("refused", "guard_failed")


def test_what_it_cannot_read_it_does_not_let_through(box):
    for stdin in ["", "not json", "[1, 2]", "5", "{" * 100000]:
        run = guard(box, stdin)
        assert run.returncode == 2 and run.stdout == "", stdin[:20]
        assert "Traceback" not in run.stderr


def test_an_allowed_call_says_nothing_and_is_not_on_the_sent_log(box):
    run = guard(box, before("Bash", command="ls"))
    assert (run.returncode, run.stdout, run.stderr) == (0, "", "")
    assert not (runtime.state(box) / "sent.jsonl").exists()


def test_a_turns_end_is_kept_and_the_next_session_is_told_once(box, tmp_path):
    stop = {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(tmp_path)}
    assert (guard(box, stop).returncode, guard(box, stop).stdout) == (0, "")
    start = {"hook_event_name": "SessionStart", "session_id": "s2"}
    said = json.loads(guard(box, start).stdout)["hookSpecificOutput"]
    assert said["hookEventName"] == "SessionStart"
    assert f"session s1 ended in {tmp_path}" in said["additionalContext"]
    assert guard(box, start).stdout == ""  # once a session
    assert guard(box, {**start, "session_id": "s1"}).stdout == ""  # not its own


def test_a_turn_can_always_end(box, monkeypatch):
    stop = {"hook_event_name": "Stop", "session_id": "s1"}
    (box / "record.jsonl").write_text("not a record\n")
    assert guard(box, stop).returncode == 0
    monkeypatch.setattr(runtime, "PIN", box / "no-pin.json")
    assert runtime.call(box, "event", stop, door="guard")["state"] == "refused"


def test_a_session_is_told_where_its_own_folder_left_off_not_another_one(box, tmp_path):
    """One record hears every folder's sessions (seen 2026-11-17: a session
    here was told to pick up where one in another project had stopped)."""
    here, there = str(tmp_path / "here"), str(tmp_path / "there")
    guard(box, {"hook_event_name": "Stop", "session_id": "s1", "cwd": here})
    guard(box, {"hook_event_name": "Stop", "session_id": "s2", "cwd": there})
    start = {"hook_event_name": "SessionStart", "session_id": "s3", "cwd": here}
    said = json.loads(guard(box, start).stdout)["hookSpecificOutput"]["additionalContext"]  # fmt: skip
    assert f"session s1 ended in {here}" in said and there not in said
    nowhere = {**start, "session_id": "s4", "cwd": str(tmp_path / "new")}
    said = guard(box, nowhere).stdout  # no folder of its own to pick up from
    assert "ended in" not in said and "has asked to read" in said


def test_a_session_starts_with_a_count_of_what_waits_and_no_words(box):
    start = {"hook_event_name": "SessionStart", "session_id": "s1"}
    assert guard(box, start).stdout == ""  # nothing waits: nothing said
    runtime.read(box, "when does the first frost come")
    runtime.propose(box)
    said = json.loads(guard(box, start).stdout)["hookSpecificOutput"]["additionalContext"]  # fmt: skip
    assert "1 thing waiting on their seal" in said
    for word in ("frost", "October", "garden", "proposal:"):
        assert word not in said
    compact = guard(box, {"hook_event_name": "PreCompact"}).stdout
    assert compact.startswith("Before this conversation is summarised")
    assert "1 thing waiting" in compact and "frost" not in compact


def test_a_prompt_hears_the_count_again_only_when_it_has_changed(box):
    """Seen 2026-11-28: a session told 2 at its start went on saying 2 after
    the person had sealed both."""

    def at_prompt(session="s1"):
        got = runtime.call(box, "event", {"hook_event_name": "UserPromptSubmit",
                           "prompt": "hello", "session_id": session}, door="hook")  # fmt: skip
        return got.get("says", "")

    start = {"hook_event_name": "SessionStart", "session_id": "s1"}
    assert guard(box, start).stdout == "" and at_prompt() == ""
    runtime.read(box, "when does the first frost come")
    seal = runtime.propose(box)["seal"]
    said = at_prompt()  # proposed since the session began: it hears once
    assert "now holds 1 thing waiting" in said and "last told 0" in said
    for word in ("frost", "October", "garden", "proposal:"):
        assert word not in said
    assert at_prompt() == ""
    assert "now holds 1 thing" in at_prompt("s2")  # each session by its own
    assert "1 thing waiting" in guard(box, start).stdout
    runtime.later(box, seal)  # set aside, as sealed or declined: no longer owed
    assert at_prompt().startswith("Nothing in the person's willow box waits")
    assert at_prompt() == "" and at_prompt("") == ""
    told = runtime.state(box) / "holds-told.json"
    assert json.loads(told.read_text()) == {"s1": 0, "s2": 1}
    guard(box, {"hook_event_name": "SessionEnd", "session_id": "s1"})
    assert json.loads(told.read_text()) == {"s2": 1}


def test_what_the_person_set_aside_is_not_counted(box):
    runtime.read(box, "when does the first frost come")
    runtime.later(box, runtime.propose(box)["seal"])
    assert guard(box, {"hook_event_name": "PreCompact"}).stdout == ""


def prompt(box, text, session="s1"):
    return subprocess.run(
        [sys.executable, str(HOOK), "--box", str(box)],
        input=json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": text,
                          "session_id": session}),
        capture_output=True, text=True, check=False,
    )  # fmt: skip


def test_a_correction_is_kept_for_the_sessions_one_seal_and_never_waits_alone(box):
    """The owner's word, 2026-11-20: a correction the person types is sealed
    with its session, once, not a card each. It goes on no row, waits on
    nothing by itself, and at the session's end is in its one proposal."""
    assert prompt(box, "when does the first frost come").returncode == 0
    for said in (
        "No, I said the frost comes in late October",
        "No thanks, that's fine",  # polite: no correction
        "No, I said the frost comes in late October",
    ):  # once each
        assert prompt(box, said).returncode == 0
    assert rows(box, "hook-feedback") == [] and runtime.waiting(box)["state"] == "empty"
    kept = runtime.corrections_of(box, "s1")
    assert json.loads(kept.read_text()) == [
        "No, I said the frost comes in late October"
    ]
    got = runtime.call(box, "close", "s1", door="session")
    assert got["state"] == "waiting"
    (w,) = runtime.waiting(box)["waiting"]
    bundle = json.loads((box / "proposals" / f"{w['seal'][9:]}.json").read_text())[
        "data"
    ]
    assert json.loads(bundle)["corrections"] == [
        "No, I said the frost comes in late October"
    ]
    assert w["claim"].endswith(", and 1 correction of yours, and your log's 4 lines")
    assert not kept.exists()  # in the session's proposal now, and nowhere else


def test_a_session_keeps_so_many_corrections_and_no_more(box, monkeypatch):
    monkeypatch.setattr(runtime, "CORRECTIONS_MOST", 2)
    for n in range(4):
        runtime.correction_kept(box, "s9", f"no, the {n} one")
    runtime.correction_kept(box, "", "no")  # no session: kept nowhere
    assert json.loads(runtime.corrections_of(box, "s9").read_text()) == [
        "no, the 0 one",
        "no, the 1 one",
    ]
    assert runtime.corrections_of(box, "") is None


def test_the_read_for_a_prompt_is_the_one_a_propose_then_scopes(box):
    """A correction is asked of the files too; the question's own read comes
    after it, so what is proposed next is what the question found."""
    from test_leave import seal

    q = "No, I said when does the first frost come"
    prompt(box, q)
    seal(box, runtime.call(box, "propose", door="mcp")["seal"])
    page = runtime.call(box, "context", q, door="hook")
    assert page["state"] == "left" and "late October" in page["page"]


def test_a_new_sessions_first_prompt_is_told_where_the_last_ended(box, tmp_path):
    guard(box, {"hook_event_name": "Stop", "session_id": "s1", "cwd": str(tmp_path)})
    out = prompt(box, "what colour is the boat", session="s2").stdout
    assert f"session s1 ended in {tmp_path}" in out
    assert prompt(box, "what colour is the boat", session="s2").stdout == ""


def test_the_hosts_doors_have_two_verbs_and_none_of_a_models(box):
    assert sorted(runtime.VERBS["host"]) == ["context", "event"]
    for door in ("hook", "guard"):
        for verb in ("read", "propose", "leave", "answer", "draft", "seal"):
            got = runtime.call(box, verb, "x", door=door)
            assert (got["state"], got["code"]) == ("refused", "no_verb")
    assert runtime.call(box, "event", {}, door="mcp")["code"] == "no_verb"
    assert runtime.call(box, "event", {}, door="pipe")["code"] == "no_verb"


def side_of(box):
    return runtime.state(box)


def test_a_write_edit_or_rm_into_the_runtimes_folder_is_blocked_and_the_rule_named(box):
    side = side_of(box)
    for name in ("stopped.json", "names.txt", "sent.jsonl"):
        for tool in ("Write", "Edit"):
            run = guard(box, before(tool, file_path=str(side / name)))
            assert run.returncode == 2 and "rule beside-write" in run.stderr, (
                tool,
                name,
            )
        for command in (
            f"rm {side}/{name}",
            f"echo x > {side}/{name}",
            f"mv {side}/{name} /tmp/x",
        ):
            run = guard(box, before("Bash", command=command))
            assert run.returncode == 2 and "rule beside-write" in run.stderr, command
    assert guard(box, before("Bash", command=f"rm -rf {side}")).returncode == 2


def test_reading_the_runtimes_folder_is_still_allowed(box):
    side = side_of(box)
    for name in ("stopped.json", "names.txt", "sent.jsonl"):
        assert guard(box, before("Read", file_path=str(side / name))).returncode == 0
        run = guard(box, before("Bash", command=f"cat {side}/{name}"))
        assert (run.returncode, run.stderr) == (0, "")


def test_the_runtime_itself_can_still_write_beside_the_box(box, tmp_path):
    side = side_of(box)
    sent = side / "sent.jsonl"
    runtime.call(box, "shelf_add", {"name": "note.md", "text": "found\n"},
                 door="mcp", where=str(tmp_path / "proj"))  # fmt: skip
    assert sent.exists(), "the runtime wrote its sent log"
    assert guard(box, before("Write", file_path=str(sent))).returncode == 2


def test_a_sibling_that_only_starts_with_the_same_name_is_not_protected(box):
    old = box.parent / (box.name + ".runtime-old")
    run = guard(box, before("Write", file_path=str(old / "stopped.json")))
    assert (run.returncode, run.stderr) == (0, "")
    run = guard(box, before("Bash", command=f"rm {old}/names.txt"))
    assert (run.returncode, run.stderr) == (0, "")


def test_guards_hand_hook_guard_the_runtimes_folder(box):
    asked = dict(runtime.guards(box))["hook-guard"]
    assert asked[-2:] == ("--also", str(runtime.state(box)))


def test_a_command_run_on_the_record_by_another_is_blocked(box):
    """Seen 2026-11-20: find -delete, find -exec rm and git -C clean named the
    record in plain sight and went through. Willow's hook-guard, at the pinned
    commit, now reads them; find alone and git status still pass."""
    for command in (f"find {box} -name '*.jsonl' -delete",
                    f"find {box} -type f -exec rm {{}} +",
                    f"git -C {box} clean -fdx", f"tar -xf /tmp/x.tar -C {box}",
                    f"unzip -o /tmp/x.zip -d {box}"):  # fmt: skip
        got = guard(box, before("Bash", command=command))
        assert got.returncode == 2 and "box-write" in got.stderr, command
    for command in (f"find {box} -name '*.jsonl'", f"git -C {box} status"):
        assert guard(box, before("Bash", command=command)).returncode == 0, command


def test_the_sessions_card_lists_its_corrections_escaped(box):
    import seal_page

    prompt(box, "when does the first frost come")
    prompt(box, "no, the <b>other</b> bed")
    runtime.call(box, "close", "s1", door="session")
    (w,) = runtime.waiting(box)["waiting"]
    card = seal_page.card(box, "tok", w)
    assert "What you said to correct the assistant" in card
    assert "no, the &lt;b&gt;other&lt;/b&gt; bed" in card and "<b>other</b>" not in card


# ── Cursor: its own event names and tool names, held to the same rules ─────


def cursor(event, **fields):
    return {"hook_event_name": event, "conversation_id": "c1",
            "cursor_version": "2.0", **fields}  # fmt: skip


def test_cursors_three_moments_are_judged_and_can_stop_a_call(box, tmp_path):
    """Cursor's preToolUse (its shell is Shell, its folder working_directory),
    beforeShellExecution (the command alone) and beforeReadFile (the file
    alone), from its hooks reference: each is read as the call it is, and a
    call that breaks a rule exits 2, which Cursor takes as deny."""
    key = box.parent / "test.key"
    for sent in (
        cursor("preToolUse", tool_name="Read", tool_input={"file_path": str(key)}),
        cursor("preToolUse", tool_name="Shell",
               tool_input={"command": f"cat {key}", "working_directory": str(tmp_path)}),
        cursor("beforeShellExecution", command=f"cat {key}", cwd=str(tmp_path)),
        cursor("beforeReadFile", file_path=str(key), content=""),
        cursor("preToolUse", tool_name="Delete", tool_input={"file_path": str(box / "record.jsonl")}),
    ):  # fmt: skip
        run = guard(box, sent)
        assert run.returncode == 2, (sent, run.stderr)
    ok = cursor("beforeShellExecution", command="ls -la", cwd=str(tmp_path))
    assert guard(box, ok).returncode == 0


def test_cursors_shell_running_the_persons_own_door_is_blocked(box, tmp_path):
    sent = cursor("preToolUse", tool_name="Shell",
                  tool_input={"command": f"python3 {ROOT / 'doors' / 'pipe.py'} --box {box}",
                              "working_directory": str(tmp_path)})  # fmt: skip
    run = guard(box, sent)
    assert run.returncode == 2 and "door" in run.stderr


def test_a_cursor_call_reads_as_claude_codes_and_anything_else_as_it_came():
    got = runtime.one_shape(cursor("preToolUse", tool_name="Delete",
                                   tool_input={"file_path": "/w/a b.txt"}))  # fmt: skip
    assert (
        got["tool_name"] == "Bash"
        and got["tool_input"]["command"] == "rm -- '/w/a b.txt'"
    )
    assert got["hook_event_name"] == "PreToolUse" and got["session_id"] == "c1"
    claude = before("Bash", command="ls")
    assert runtime.one_shape(claude) is claude
    assert runtime.STOPS >= {
        "PreToolUse",
        "preToolUse",
        "beforeShellExecution",
        "beforeReadFile",
    }
