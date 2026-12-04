# Model Context Provider

MCP, the Model Context *Protocol*, names a wire: how a model reaches tools and
context. This is a Model Context *Provider*: the one place that decides what a
model is given from a person's own files, whatever wire carries it.

The difference is who holds what. Over a plain MCP server, the model holds the
tools and reaches for context. Here the model never sees the person's files.
It learns only whether their files hold a question. It is given one page, and
only the page the person sealed. And it can send back one sentence, which code
checks and the person seals. The wire, whether MCP, an editor hook or a pipe,
is only a door.

It runs on the person's own machine, over [Willow](https://github.com/willow-memory/Willow),
with the standard library and nothing else.

## The two lines

1. **A grant guards what leaves, never what is read.**
   Reading the person's own material never needs a grant. What leaves the
   machine (the question, the payload, the context handed to a model) does,
   and that is where the gate sits.

2. **Hooks are doors, not verbs: one local runtime decides.**
   Every way in (an MCP server, an editor hook, a pipe, a page) is a shim
   that hands over and takes back. None of them decides what the model is
   given. One local runtime does, the same way for every door.

## How a question goes

Say the person's notes say the first frost comes in late October, and an AI
assistant is asked when it comes.

1. **The model asks.** It learns `populated`: the files hold something. It
   gets no passage, no file name and no count.
2. **The runtime proposes a scope:** the passages that read served, waiting
   on the person.
3. **The person seals it,** with their key. Nothing else can.
4. **The page leaves.** The model gets one page: the sealed passages, under
   ids it can't guess. Names the person listed, emails, keys and passwords,
   and the numbers [Willow's `privacy`](https://github.com/willow-memory/Willow/blob/main/adapters/stdlib/privacy/README.md)
   knows by their kind (phones, cards, bank and ID numbers, a code that
   opens something) are withheld. A number it can't tell apart from any
   other is not, so read a page before you seal it. The page leaves only
   whole; if a sealed passage has changed since, nothing leaves.
5. **The model answers** in one sentence, citing the page's ids. Willow's
   sentence-check holds it there: it cites at least one passage, every cite
   was on the page, and it adds nothing the passages it cites lack. A
   struck sentence goes nowhere.
6. **The answer waits** for the person's seal, like everything else. The
   seal page shows beside it each passage of the page it left out, so a
   sentence that misleads by what it leaves out is seen before it is kept.

Every step that reached the model is written down, by hash, on a chained log
beside the person's record.

## Set it up

You need Python 3.9 or newer and a Willow git checkout that has the commit
[willow.pin.json](willow.pin.json) names, on any branch: what runs is a copy
of that commit, made from its git the first time and kept in its git folder.
The pin holds every file of Willow this runs (the kernel and each add-on it
uses) by its SHA-256, and nothing runs on a Willow whose files differ:
`python3 willow_pin.py check` says which.
Nothing else in Willow matters to it. Make your record in Willow's UI: pick
your folders, keep the starter words list ticked in the words step and add
your own, seal it, and press **Start it**. A question in your own words
finds less without a words list; the UI ticks the starter list when your
stack holds it (`python ui/assemble.py add starter-words --to STACK`, in
Willow), and `set_up.py --stack` says so before your record is made. A
record made without one can be given one later (`kernel.py words`), and
`set_up.py` prints the two lines that do it. Then:

    python set_up.py --stack PATH/TO/YOUR/STACK

It checks Willow, your record and your words, and prints what to paste:

- the `claude mcp add --scope user …` line for Claude Code;
- the hooks for `~/.claude/settings.json`: the prompt hook, the session
  door on SessionStart and SessionEnd, and [the guard door](docs/doors.md#the-guard-door)
  around what the assistant does;
- Cursor and the other assistants from Willow's hosts table
  (`hosts.py show cursor --box BOX`), and seventeen more where
  codebase-memory-mcp's installer writes them (Kiro, Junie, Cline, Qwen
  Code, Amazon Q and others: `hosts.py list`).

By default it changes nothing of your client's. To finish one:

    python set_up.py --box BOX --write cursor
    python set_up.py --box BOX --write claude-code
    python set_up.py --box BOX --write all

`--write` merges the MCP door into that assistant's home settings (and for
Cursor, the session hooks that tell you what waits). It never overwrites an
entry by our name that already differs, nor a file with comments in it.
`--write all` writes one of the seventeen only where its folder already is,
so it makes no settings for an assistant you don't have. For Claude Code, the guard door
there sits in your own settings, which an assistant allowed to edit
`~/.claude` could switch off; setup says so, and

    python set_up.py --box BOX --write managed

writes the same hooks for Claude Code's managed settings, with the one
`sudo` line that installs them where only an administrator writes. With
them go Claude Code's sandbox and deny rules: no command an assistant runs
can read your key or change your record or this code, whatever its words,
because the system refuses it, not a guard. It changes every project in
Claude Code (shell commands run sandboxed), and setup says how before you
install it.

Cursor gets the guard door too: `--write cursor` puts it in
`~/.cursor/hooks.json`, before a tool, a shell command and a read of a
file, failing closed, and

    python set_up.py --box BOX --write cursor-managed

writes the same hooks for Cursor's administrator's file
(`/etc/cursor/hooks.json`, Linux and WSL), with the `sudo` line. Cursor has no
sandbox rule that refuses one path, so in Cursor the guard holds by words:
the key in an account of its own is the guarantee there (docs/OPEN.md).

To draft answers with a model on this
machine (Ollama, llama.cpp, LM Studio…), add `--model
http://127.0.0.1:11434/v1 NAME`. That writes `model.json` beside your record,
and nothing else. A model off this machine is refused.

A model on another machine of yours (a rig in the next room, reached over
your home network) is refused the same way: on a shared network anyone on
it can read a page sent in plain HTTP, and another box could take the
rig's address. Tunnel it to this machine instead, and name the tunnel:

    ssh -N -o ExitOnForwardFailure=yes -o StrictHostKeyChecking=yes \
        -L 21434:localhost:11434 you@rig
    python set_up.py --box BOX --model http://127.0.0.1:21434/v1 NAME

The wire is SSH's, and SSH's host key says it is your rig once you have
checked its fingerprint the first time, read off the rig's own screen
(before that it is the first answer's word; `StrictHostKeyChecking=yes`
refuses a key it doesn't know). Use a port nothing here uses (21434, not
Ollama's own 11434): a model already serving on this machine would answer
in the rig's place, and with `ExitOnForwardFailure` a tunnel that can't
open says so instead of leaving the port to it. What it doesn't prove is
which weights the rig serves: that is your own machine's word.

Your own door, for everything a model can't do, is easiest as a command:

    python set_up.py --box BOX --write command

That saves `provider` in `~/.local/bin`, with your record filled in. Then:

    provider waiting
    provider shared
    provider timeline mould landlord
    provider share_send answers=last for=Walt note="As asked"

No word after the verb asks it plainly; `name=value` words make its
argument; anything else is its argument as it reads. The same door takes
one JSON request a line, which is how the rest of these pages write it
(`{"waiting": true}` is `provider waiting`):

    python doors/pipe.py --box BOX
    {"waiting": true}
    {"preview": true}
    {"shared": true}
    {"backup": "/media/usb"}
    {"restore": "/media/usb/model-context-provider-20261117-120000.zip"}

## The rest, by what you want to do

| To read about | See |
|---|---|
| What each side of the runtime can do, the doors that carry it, and what a model's door lists and offers | [docs/doors.md](docs/doors.md) |
| The one yes a session asks for, what its tools give under it, and the one seal that closes a session | [docs/session.md](docs/session.md) |
| The page where you read what waits and seal or decline it | [docs/seal-page.md](docs/seal-page.md) |
| Reports of your own files, and the two files made to hand on | [docs/reports.md](docs/reports.md) |
| Instructions you name for a model to follow | [docs/skills.md](docs/skills.md) |
| Sending a sealed sentence, or a job, to another person | [docs/sharing.md](docs/sharing.md) |
| Notes, tasks, shelves, what piles up beside your record, and importing from elsewhere | [docs/keeping.md](docs/keeping.md) |
| What it runs on, what stays on the machine, what has been seen working, and where the design comes from | [docs/background.md](docs/background.md) |
| What is left, and where what was asked and built is told | [docs/OPEN.md](docs/OPEN.md) |
| Everyone's base assistant: the layers, what fills each, and what is left to build | [docs/base-jarvis.md](docs/base-jarvis.md) |
| What changed, and when | [CHANGELOG.md](CHANGELOG.md) |
| Every file, and what it is | [FILES.md](FILES.md) |
| Design notes | [docs/NOTES.md](docs/NOTES.md) |

## Working on it

    WILLOW=/path/to/Willow python check.py

That is the check a change is held to, and it runs here: Willow held to
its pin, `ruff check`, `ruff format --check`, and the tests. Name each
Python to run the tests under (`--python PY`, as often as wanted; Willow's
kernel promises 3.9). `--commit REV` checks that commit as it was
committed, unpacked somewhere else, so a change not yet committed can't
pass for it.

It is made to be quick enough to run every time:

- **The tests run in parts, one a core.** Willow's `test-shards` cuts the
  test files by how long each took last time, so the parts end about
  together. `--jobs N` runs another number at once; `--jobs 1` is one run.
- **A pass is remembered by what the tests can read**: every file here but
  the words of the docs. While none of that has changed, the tests aren't
  run again; only the one that holds [FILES.md](FILES.md) to the folder
  is. So a change to the docs alone is checked in seconds. `--all` runs
  every test regardless. The pin and the lint are asked every time.

To hold `main` to it on this machine, with no server asked:

    python check.py hook --python PY --python PY39 --write

That saves a git hook in this checkout. Whatever is about to become `main`
(by a commit, a merge, a fast-forward or a pull) is checked first, and
refused if it fails. A commit that passed is remembered and not checked
twice. The workflow on GitHub runs the same commands, as a second opinion:
it can only see a Willow commit that has been pushed.

[CONTRIBUTING.md](CONTRIBUTING.md) has the rules a change is held to;
[AGENTS.md](AGENTS.md) is the short form for an agent;
[SECURITY.md](SECURITY.md) says what counts as a hole. Apache-2.0.

Nothing here reads the person's key: the kernel does, when the person
seals. The key is the user's.
