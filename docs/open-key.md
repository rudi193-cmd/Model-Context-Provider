# The key in an account of its own

**Where it stands (2026-12-01).** Built, and in use on the owner's real
record: the key is in an account of its own, the record is held to the
public half written down under `/etc`, and a seal happens only on the
person's word, asked in a dialog on their desktop. What follows is how it
got there, in seven sections. For what was built and how it ran, read
section 5 alone. What is still open in it is in [OPEN.md](OPEN.md).

Moved here from [OPEN.md](OPEN.md) on 2026-12-01, when that list was cut
down to what is open, and put in order under headings. The words are as
they were written, each with its date; it was one long page then, so
"above" and "below" may mean another section, or another of the pages
OPEN.md names.

1. [Why, and the target](#1-why-and-the-target)
2. [The ways a seal can cross to the key's account](#2-the-ways-a-seal-can-cross-to-the-keys-account): the design of 2026-11-21, ways A to D
3. [The assistant's shell, until the key moved](#3-the-assistants-shell-until-the-key-moved): Claude Code's sandbox, Cursor, the Kart shell, `hide-shell`
4. [The key pair](#4-the-key-pair): why, what it costs, stage 1 in Willow, the pin here, stage 2 to do
5. [Way A and the helper, as built](#5-way-a-and-the-helper-as-built): setup, the record held to its key, the helper, the real runs
6. [The record and the code, the same way](#6-the-record-and-the-code-the-same-way): designed, not built
7. [Open in it, the owner's](#7-open-in-it-the-owners)

## 1. Why, and the target

**Why.** Every guard here judges words: a path, a glob, a program's name.
Code an assistant writes gets past all of them, and every card says so.
The one guarantee words can't give is the system's own: a key in a file
the account the assistant runs as can't read. Any assistant runs as the
person, so that means an account of the key's own. The owner's machine
already has this shape (the vault in an account of its own); this is that
shape for anyone, on any system, with no name of ours in it.
`set_up.py` now says who can read the key, from the file's owner and mode,
never its bytes.

**The Grove's word on it** (`docs/design/one-box/README.md`, "the four
that change the design", 1): a check of which account calls keeps out
other users and sandboxes, not the model in the person's own shell; acts
only the person does (grant, seal) take a passkey every time, never an
account alone. A password every time is the weaker form that every system
has. And it goes further than the ways below: the click itself is a
**WebAuthn passkey** (`one-box/README.md:243`), its challenge the SHA-256
of what is approved and a nonce, with user verification required, so it
takes a touch or a PIN that no process on the machine can make; the
challenge hashing the content means a Yes covers those bytes and no
others (`:560`, for an outbound grant). That is the target; A to D are
the ways to it, or around it until it is built.

## 2. The ways a seal can cross to the key's account

Written 2026-11-21, before any of it was built. A, with the helper of C,
is what was built (section 5); B was refused; D waits.

**The steps, for when sealing can cross** (not to follow yet: today they
would stop the seal page and the desktop prompt from sealing). The person
names the account, `KEYHOLDER`:
- *Linux:* `sudo useradd --system --no-create-home --shell /usr/sbin/nologin KEYHOLDER`
- *macOS:* a role account in Users & Groups, or `sysadminctl`
- *Windows:* a local account, and `icacls` for the file
- then the key's folder and the key to it, 700 and 600.

**Sealing across the line.** The kernel's `seal` and `decline` read the
key, so they run as `KEYHOLDER`. Three ways for the person's click to get
there:
- *A.* The seal page runs as the keyholder (`sudo -u KEYHOLDER python3
  seal_page.py --box BOX`). The page reads the box and the runtime's files,
  so those need a group both accounts share.
- *B.* The page stays the person's, and a click runs `sudo -u KEYHOLDER
  kernel.py seal`. Without a terminal that is `NOPASSWD`, which the
  assistant can use as well as the person: refused.
- *C.* A small seal helper, run as the keyholder, that the page hands a
  click to and that asks for a passkey (or a password, with sudoers'
  `timestamp_timeout=0` so no earlier ticket carries it) every time. The
  Grove's shape.

- *D.* The key in a password manager, behind its own switch: no second
  account at all. Most managers can ask the person on each read: 1Password
  and Bitwarden by Touch ID or Windows Hello, macOS Keychain by confirming
  each access, KeePassXC by confirming a client's request. That is "the
  person, every time" on every system, by a fingerprint where there is one,
  **but only in a per-request mode**: 1Password's SSH agent approves once
  per app and session by default (per request is a setting; "all
  applications" gives the guarantee up), Bitwarden's is unverified, and a
  binary on a macOS Keychain item's trusted list reads it with no prompt.
  And no agent's prompt shows *what* it signs: a process running as the
  person can ask for a signature over a forged seal row at the moment
  they expect a prompt. So the signed bytes hold the seal row's hash and a
  nonce the seal page shows beside it, as the Grove's passkey challenge
  does; the prompt is a second factor, the page the content check. On
  X11 any client can click another's dialog (XTEST), so a prompt there is
  no barrier; Wayland's is, and Yama's `ptrace_scope` at 1 or more keeps a
  process running as the person out of an unlocked agent's memory. Not
  GNOME's keyring: unlocked for the session, it answers any program
  running as the person, no better than a file. Willow has no add-on for a
  manager (2026-11-21: none built; `encrypt`, for the record at rest, is an
  idea), and the box found the question asked nowhere before.

Claude's lean (2026-11-21, after the research): the Grove's passkey as the
target, its challenge holding the seal row's hash; the managed sandbox
now, for Claude Code; *D* where the kernel takes a key pair, in a
per-request mode, with the row's hash in what is signed; *C* with a
password where a passkey isn't there yet; *A* as the way to try it first.

## 3. The assistant's shell, until the key moved

What kept an assistant's shell from the key and the record while the key
was still a file of the person's, in the order it was built.

### Claude Code's sandbox

**Much of it without a second account: Claude Code's sandbox** (its docs,
sandboxing, checked 2026-11-21). From managed settings, with
`allowUnsandboxedCommands: false` (which makes `dangerouslyDisableSandbox`
ignored, and a project can't loosen it) and `failIfUnavailable: true`,
`filesystem.denyRead` on the key makes the system refuse the read to every
command the assistant runs, and what it starts, whatever its words: the
thing no guard of words could do. The sandbox covers shell commands only;
file tools, hooks and MCP servers run outside it, so the same paths take
managed deny rules for Read, Edit and Write. Hooks and the runtime running
outside it is what lets sealing still read the key. `set_up.py --write
managed` writes all of it now. It holds for Claude Code, not for another
assistant, nor for code the person runs; and on WSL, where
`/etc/claude-code` is the person's to write, not at all. The account of
the key's own stays the guarantee for everything else.

### Cursor

**Cursor (2026-11-26, the owner uses it beside Claude Code here).** Its CLI on
this machine allowed every read, write and shell command, had no guard hooks
and its sandbox off: a Cursor session could read the key. Its sandbox has no
rule that refuses one path (`sandbox.json`'s `readBoundary` asks, it doesn't
refuse; `Read(...)` rules are reported not to hold), so in Cursor only words
guard. Built: the runtime reads Cursor's `preToolUse`, `beforeShellExecution`
and `beforeReadFile` as Claude Code's calls (`one_shape`; a `Delete` is the
`rm` it amounts to); `hosts.py` writes the guard door for all three, failing
closed (`failClosed`); `--write cursor-managed` writes them for
`/etc/cursor/hooks.json`, Cursor's administrator's file. And in Willow
(#402): `hook-guard` and `hook-leaks` read Cursor's names and shapes, which
`hook-guard`'s card claimed and its code didn't. **The owner's order:** these
now, then the account of the key's own as way A, then C's passkey. **Not
yet:** installed or tried in a real Cursor session; whether Cursor's CLI
runs `preToolUse`, and whether it runs Claude Code's own hooks (its docs say
it can, and the page on how is a 404). Cursor's user hooks were written here
2026-11-26 (`--write cursor`); the administrator's copy waits on the owner's
sudo.

### The order the owner set (2026-11-26)

**The order since (the owner, 2026-11-26).** Account A alone breaks every
question (`sealed()` reads the key to check each seal), so the key pair
(Willow's `docs/design/key-pair.md`) comes before any account of its own.
And before the key pair: **the assistant's shell runs in Kart.**

### The Kart shell: every command in a sandbox

**The Kart shell (the owner's picture, 2026-11-26, not built).** Every shell
command an assistant runs goes through a Kart sandbox: the project folder
writable, the key and the record never mounted, network only on a signed
request. What makes it reachable:
- the guard door rewrites a shell call rather than only judging it: Claude
  Code's `PreToolUse` takes an `updatedInput`, Cursor's `preToolUse` an
  `updated_input`; the command runs inside Kart, and the assistant sees its
  output and exit code as before;
- Kartikeya's sandbox is set by a policy file (`$KART_SANDBOX_CONFIG`, then
  `$WILLOW_HOME/kart-sandbox.json`, then its default: willow-mcp's
  `kart-lift-spec.md`), so a writable project folder is a policy line;
  Willow's `kart` card today mounts the folder read-only, one scratch, no
  network, no environment but `PATH`, `LANG` and `HOME`, and never the box or
  the key;
- network is already a request in Kartikeya (0.0.2 on: a host authorizer for
  every network row; willow-mcp's is an Ed25519-signed envelope over the exact
  task's hash, an expiry and a one-use nonce, its B-37): the key pair is what
  signs the person's yes to one.
To build, in order: a policy for this mode (project writable; home and system
read-only; the box, its key, `BOX.runtime`, the Provider's live checkout and
the pinned Willow never in it; no network; few variables); a synchronous
`kart shell` in Willow's card, no seal per command, since it is the
session's own shell; the rewrite in the runtime, for both assistants; tests
that a command inside can't see the key, the record or the network. The file
tools stay guarded by words, with Claude Code's deny rules once installed:
Kart covers what words couldn't, code that builds its own paths. Then the
key pair, then signed network requests through it.

**Built 2026-11-26, pinned, not turned on, not seen in a real client.**
- *Willow, kart 0.1.4 (willow-memory/Willow#403, merged, pinned here at
  `3ebccf8a960e`):* `kart.py shell --box --project --command [--cwd] [--hide]
  [--hold] [--timeout]` and `policy --project`. The project writable; home,
  /usr and /etc read-only; a private /tmp; no network; PATH, LANG and HOME.
  Kartikeya's policy only lists what to mount, so home is mounted *around*
  the box, the key and each `--hide` path, piece by piece; `--hold` is
  read-only wherever it is, the project too. The command goes in as a file,
  since Kartikeya splits a task's fenced blocks into steps. One line of JSON
  back; no seal, no proposal, no row.
- *Here:* the hook `kart-shell`, **off unless
  turned on** (the first hook that is); `before_tool` hands an allowed shell
  command back as the same command through `doors/shell.py` (Claude Code's
  `updatedInput`, whole; Cursor's `updated_input`); the door runs it by
  `kart shell`, hiding `BOX.runtime` and this checkout, and the pinned
  Willow (held read-only instead where it lies inside the project, as it
  does in Willow's own `.git`). The guards judge the command inside the
  door; only a door written for this box and this session's project counts.
  With it on, Cursor's `beforeShellExecution` blocks a command that didn't
  come through the door, since it can't be handed one there.
- *Through the real sandbox,* `tests/test_kart_shell.py` holds the door to
  the command's own exit code and output, the project written, the record
  and `BOX.runtime` not there and no row; by hand the key, this checkout and
  the network were not there either. On this machine Willow's own gate for
  kart fails under its write guard, on main too: Kartikeya writes into the
  `kart.slice` resource group set up here.
- *Not known, to be seen in a real session:* whether Claude Code keeps its
  own permission prompt when a hook gives `updatedInput` with no
  `permissionDecision` (its hooks page doesn't say; none is sent, so no
  prompt is skipped on our word); Cursor's shapes, taken from the note
  above, unread this time (its docs could not be fetched).
- *What it costs a session, known now:* no network (git push, gh, pip);
  /tmp is new for every command; nothing outside the project can be written
  (`~/.cache`, a venv elsewhere); output comes when the command ends, not
  as it runs; a background command is ended at 30 minutes; a session whose
  project is this checkout, or holds the box, is refused every command.
- *Seen in a real Claude Code session, 2026-11-27 (the owner turned it on):*
  a rewritten command ran in the sandbox, and its output and exit code came
  back as before; a write in the project landed; no network; a private
  /tmp; this checkout not there. **Claude Code keeps its own permission
  prompt:** on accept-edits the owner was asked for the command, and in auto
  mode its classifier went on judging, by the command as the assistant
  wrote it (it refused one for what it would have done outside a sandbox).
  Cursor still unseen.
- *What that session found wrong:*
  - **a write outside the project was lost, not refused** (`touch ~/x`
    exited 0 and the file was gone with the command): home is mounted around
    what is hidden, so home's own folder and `/` were the sandbox's scratch.
    *Fixed in Willow, kart 0.1.5 (willow-memory/Willow#404, merged, pinned
    here at `5cb19cd746d4`):* `shell` closes the folders above its mounts
    before the command starts; `tests/test_kart_shell.py` holds it.
  - **only the Provider's key was hidden** (`~/.ssh`, `~/.config/gh`,
    `~/.claude.json` and a vault of other keys could be read). *Fixed here:* `SHELL_HIDDEN`, and the person's `hide.txt` beside
    `hooks.txt`. The owner's vault is theirs to name there.
  - **no sandbox inside the sandbox:** bubblewrap can't make a namespace
    there, so Willow's kart tests and `tests/test_kart_shell.py` fail with
    it on. Kart's shell can't be worked on through Kart's shell. Not fixed;
    said in `doors.md`.
  - **a git worktree of this checkout is broken inside:** its `.git` points
    into the live checkout, which is hidden (`-dev` here is one). Not fixed.
    `--hold` on the live checkout's `.git` would keep it readable, at the
    cost of the runtime's own history in the sandbox.
  - *not looked at:* `hide.txt` has no page on the seal page and no word in
    `provider hooks`; the guard's rule for `BOX.runtime` covers writing it.

### `hide-shell`: only the box hidden

**Two levels, 2026-11-27 (the owner: "user friendly, not so restrictive
that they would immediately delete it").** Kart contains a job; what the
Provider promises is smaller, that the box can't be reached. So:
- *`hide-shell`, built, and on in a real session 2026-11-28 (below):* `doors/hide.py`
  becomes `bwrap --dev-bind / /` with a tmpfs over each hidden folder and
  nothing readable over each hidden file; all else as the person's shell.
  Hidden: the box, the key, `BOX.runtime`, `hide.txt`'s paths (no default
  list: with a network, hiding `~/.ssh` breaks `git push`). Read-only: this
  checkout and the pinned Willow, so a worktree of it keeps its git.
- *`kart-shell` stays* for work that isn't trusted; it wins where both are on.
- *Known holes in hide, said in `doors.md`:* a program outside asked for the
  file (`systemd-run --user`, `ssh localhost`), and `/proc/PID/root` of a
  process outside, since the process table is shared (unsharing it would end
  a background command with the command that started it). The key pair is
  the wall.
- *Still no sandbox inside:* on this machine AppArmor forbids a namespace
  made from inside bubblewrap, under either level. Not ours to lift.
- *Tried on Willow's demos, by hand, a throwaway box, 2026-11-27:*
  demo/shared-runs' dry sweep (13 machine runs, the real simulation) and
  demo/johnson's `private.py` came out the same under hide as plain, in the
  same time, and under kart-shell too once given a project and an
  environment inside it. demo/johnson's `jobs.py` stops at its first
  `kart run` under either: a command under bubblewrap runs as AppArmor's
  `unpriv_bwrap`, which may not make a namespace. So an assistant's shell
  under either level can't run a Kart job on Ubuntu. Ways out: a profile of
  the Provider's own installed once as root, or no sandbox at all and the
  key pair (file permissions don't nest).
- *To decide once it has been lived in:* whether `hide-shell` is on by
  default where bubblewrap is there; a page for `hide.txt` on the seal page.
- *A thing the tests showed:* the word guards allow `cat` of the record by
  its path (they block the key's); `hide-shell` is what covers the record.

**`hide-shell` in a real Claude Code session, 2026-11-28 (the owner turned
it on, then off; #15 and #16 merged).** Every command went through the
door. The box and `BOX.runtime` were empty folders, the owner's vault of
keys (named in their `hide.txt`) an empty folder, the key nothing; a write
in home landed, the network answered, a write into this checkout was
refused. `~/.ssh` and `~/.config/gh` stayed, as this level means them to.
- *Found and fixed (#16):* the emptied folder still held the path to the
  key as an empty file, since the key was covered a second time inside a
  folder already gone. What is inside a hidden folder is left to it.
- *Found and fixed (#16):* a session was told "2 things waiting on their
  seal" at its start and said so for two days after both were sealed. Each
  prompt now counts again (`holds_changed`, `BOX.runtime/holds-told.json`)
  and speaks only where the count differs from what that session was told.
  One `seals-waiting` run a prompt: 0.2 s on a 5,100-row record. A guard
  on the record's size was tried and taken out: every prompt writes rows.
- *Found, not fixed:* **a door already running keeps the pin it started
  with.** After a repin, this session's MCP server (started two pins
  before) refused every call with `willow_unpinned`, naming the old pinned
  copy; `willow_pin.py check` passed and a seal page started that day was
  right. `/mcp` reconnect puts it right. The refusal's `next` tells the
  person to run `willow_pin.py check`, which says all is well: it should
  say the door is older than the pin and to reconnect it.
- *Still as it was:* a command under the door runs as `unpriv_bwrap`, so no
  Kart job from an assistant's shell while it is on; `hide.txt` has no page.
- *Still to decide:* on by default where bubblewrap is there.

### A page for `hide.txt` (done 2026-11-29)

~~*A page for `hide.txt`* on the seal page, and its word in `provider
hooks`.~~ **Done 2026-11-29:** `hide` on the person's door (the list,
`add`, `remove`; `runtime.hide_set`), the seal page's "What your
assistant's shell never has", and the list in `provider hooks`'s reply.
Refused: the whole machine, the person's whole home, a path that isn't
whole, and one with a comma or a `#`. Function before form: the page
works and has not been looked at for layout, nor seen in a real browser.

## 4. The key pair

### Why a key pair, and what it costs (research, 2026-11-21)

**The catch is the kernel.** `sealed()` reads the key on every question,
every `verify` and every `out`, to check each seal row's proof, and the
proofs are HMACs, which only the secret that made them can check. With
"ask every time" on, the person would be asked at every question, not at
each seal. **The way past it is a key pair**, which the Grove already names
("Keys are HMAC secrets. The real thing is passkeys or Ed25519",
`docs/design/one-script/next-pile.md`): the private half signs a seal and
stays in the manager behind its switch; the public half, in the box,
checks every proof, so the manager asks exactly once a seal. That is the
kernel's change and the law's (CONST-0-4, the human key), in all five
ports and the vectors. Python's standard library has no Ed25519, but
Willow does: `adapters/stdlib/share/ed25519.py`, sign and check from RFC
8032 in the standard library alone, held to RFC 8032's vectors and to
pyca/cryptography's. The kernel starts from it. The owner's.

**Each port, and its standard library** (checked 2026-11-21 on this
machine's runtimes):

| Port | Ed25519 in its own library | What it takes |
|---|---|---|
| Python (`kernel.py`) | no: `hashlib` and `hmac`, no signatures | Willow's own `share/ed25519.py`, with the checks below and a faster pass |
| Go | yes, `crypto/ed25519` (Go 1.13) | nothing; the port's floor is 1.15 |
| TypeScript (Node) | yes, `crypto.sign`/`verify` with `ed25519` | nothing (Node 14 has it; seen on 22) |
| Java | yes from JDK 15 (seen on 21) | its floor from JDK 11 to 15, or 17 |
| Rust | no: `std` has no crypto, the port takes no crates | its own code, from Go's, as the port already is |
| C# (.NET 8) | no: ECDSA, no Ed25519 | its own code, or a package the port doesn't take |

ECDSA, which four of them have, isn't in Python or Rust either, and its
signatures differ each time unless made deterministic, which fights the
vectors. Ed25519 signs the same bytes everywhere; **checking is not the
same everywhere** ("Taming the many EdDSAs", 2020): libraries differ on
a non-canonical encoding, a small-order point and the cofactor. So the
ports share one rule, written down:
- refuse S ≥ L, and an A or R whose y is ≥ p;
- refuse the eight small-order encodings for A and R;
- check `[S]B = R + [k]A` without the cofactor;
- check the person's public key once, when it is installed: it decodes
  and is of prime order. With that, the checks with and without the
  cofactor agree.

Go's, Node's and Java's own checks then need only a small check of the
bytes in front (Java compares decoded points, so the y ≥ p rule is what
makes it agree). ZIP-215's looser rule would mean code of our own in
every port. Willow's `ed25519.py` holds the first and third rules and
not the small-order ones; the Grove's pinned verifier refuses
small-order and non-canonical keys (`tests/test_onescript_sign.py`),
which are the first edge vectors. Then Wycheproof's EdDSA vectors and
C2SP's CCTV edge cases, beside RFC 8032's, each port's expected answer
made by the Python rule. Rust's port needs its own SHA-512 as well.

**Signing and checking are split.** A seal is signed once, at the
person's click, and that need not be the kernel: 1Password, Bitwarden,
KeePassXC and Secretive each act as an SSH agent that asks the person on
every signature, and the agent's protocol is a few length-prefixed
messages on a Unix socket, which the standard library speaks with no
program of its own. The private key then never reaches the kernel at all.
A key file signed in the kernel stays for people with no manager.
Checking needs only the public half, so the ports' own code holds no
secret, and the timing care hand-written signing needs doesn't arise.

**Measured** (2026-11-21, a scratch Ed25519 from RFC 8032's reference,
standard library only, holding its vectors 1 and 2 and refusing a changed
message or another signature):

| One seal | Python 3.9 | 3.13 | 3.14 |
|---|---|---|---|
| today's HMAC check | 0.003 ms | 0.002 ms | 0.002 ms |
| Ed25519 check, RFC 8032's reference | 4.2 ms | 3.6 ms | 3.9 ms |
| Ed25519 check, one pass over both scalars (Straus) | 2.8 ms | 2.3 ms | not run |
| Ed25519 signing, once a seal | 4.0 ms | 3.4 ms | 3.7 ms |

Every command reads the whole record, and `sealed()` checks every seal
row: `bite` once, `propose`, `seal` and `decline` twice, `out` and
`verify` once each, every decline row too. At 2.5 ms a row, 500 seals is
over a second a question.

**Two changes make it a non-issue for questions:**
- *Check only the seals a question can use.* `bite` serves a sealed
  answer only for its own question (`asked == k`), so it can check those
  rows alone: one check or none a question, at any size of record. Worth
  doing with the HMACs now, too. `verify`, `out`, `propose` and a seal
  still read every row once: about 1 to 2.5 s for 500.
- *Remember a checked row within one process.* A row's proof never
  changes, the record only growing, so a memo by the row's hash, in
  memory, halves `propose` and `seal`, and in a process that stays up,
  as `pile-serve` does, checks each seal once in its life. Never on disk:
  the kernel keeps no index on purpose (LIMITS.md) and trusts no file in
  the box, and a file saying "these were checked" would be one that code
  could write a forged seal into.

**What else it costs:** the seals there are, HMACs that only the old
secret checks, need a way across (one row proven under both keys that
vouches for every seal before it, then the old secret retired; `share`
already keeps a chain of rotations, each signed by both its keys, which
is that shape); and
passkeys are another algorithm again: Apple's, Google's and Windows
Hello's sign with ECDSA P-256, so passkeys later mean P-256 checking in
every port as well.

Until then, with no code: a password manager can keep a copy of the key,
as `backup`'s card says the key belongs somewhere other than the backup.

### Stage 1, in Willow (merged 2026-11-28)

**The key pair, stage 1, is in Willow (willow-memory/Willow#405, merged
2026-11-28 as `d8e3bca4`, and pinned here the same day: only `kernel.py`
moved).** What `kernel.py` has now, by its
`docs/design/key-pair.md`:
- Ed25519 in the standard library, with the one checking rule written
  above (S < L, y < p, no small-order A or R, no cofactor, a public key of
  prime order), held to RFC 8032 and to `vectors/ed25519.json` (122 cases
  of the kernel's own making; the CCTV set has no licence file, so it was
  not copied in);
- two verbs, the person's own: `pair --box DIR --key FILE` writes the
  public half as `pub` in `kernel.json`, makes `key` the private half's
  file and keeps the HMAC secret as `old_key`; `rekey --box DIR` appends
  one row that vouches for every seal and decline before it by row number,
  after which `old_key` can go;
- `seal` and `decline` on a paired box write a `sig` where they wrote a
  `proof`; `sealed()` checks a signed row with `pub` alone. **A question,
  `verify` and `out` on a box that is paired and rekeyed read no key.**
  That is what account A, and a manager that asks every time, waited on;
- a box that isn't paired is as it was, and a box whose settings name no
  key still raises.
Not in stage 1: the other four ports (they can't yet check a signed
seal), the law's text (CONST-0-4), and a beat for a pair in `kernel.py
test`.

### The pin here, to a Willow with the pair (done 2026-11-28)

**Done 2026-11-28:**
the pin is `d8e3bca41263`, and each place was read against a paired box,
`tests/test_paired.py` holding what follows.
- *Found: none of the five places knew `old_key`,* the second secret
  between `pair` and `rekey`. Now one reading of the box's settings
  (`runtime.key_files`: `key`, and `old_key` while it is named) serves
  them all: neither is named as a skill nor listed in a folder skill,
  `hide-shell` takes both away, the managed settings refuse both to
  Claude Code, and setup says "this account" while it can read either.
- *Found:* `kart-shell` hid only `key` (Willow's kart reads that one
  itself); the runtime hands it the other on its `--hide` list.
- *Found:* a backup was kept in the old secret's folder (Willow's
  `backup` refuses only `key`'s). The runtime refuses either's.
- *As they were, and held now:* a click on the seal page and a yes in the
  desktop dialog write a `sig`, with the seal from before the pair still
  standing; no backup holds either secret; and once the box is rekeyed
  and both files are gone, `verify`, a question, what waits and a sealed
  page all answer. That last is what account A waits on.
- *Found, and fixed in Willow:* the word guard refused a read of `key`
  and let one of `old_key` by (`hook_guard.py` read `key` alone, as
  `kart.py` and `backup.py` did). Seen by hand: `cat` and Read of the old
  secret both passed the guard door. All three read both secrets since
  Willow #419 (ed843fb1, 2026-12-05), with a test each; pinned here.
- *Not looked at:* a way to pair from here (stage 3), and the words of
  the seal page and setup, which still speak of one key.

### Still to do: stage 2, in Willow

Go, TypeScript, Java, Rust and C# check a signed
seal by the same rule, held to `vectors/ed25519.json`; the law's text.

## 5. Way A and the helper, as built

All of this has since been run as two real accounts: on a throwaway record
(2026-11-30) and on the owner's real record (2026-12-01), where a seal was
made on the page with the word typed in the real dialog. Where a line here
says "not yet run" or "not seen", that was so when it was written.

Stage 3 is the key where the assistant's account can't read it
(A to D above, now possible since only sealing reads it), a way for the
person to pair from `set_up.py` or the seal page, and what the design
page says stage 3 must not miss: **`kernel.json` has to be the
keyholder's to write**, or an assistant swaps `pub` for one of its own.
**Way A, built 2026-11-29 on the owner's word ("let's try A"), not yet
run on a real machine: it needs their sudo.**

### What setup does

- *`set_up.py --box BOX --keyholder NAME`* prints the person's lines for
  Linux and runs none: the account (no sign-in) joins the group of the
  record's folder; the record and `BOX.runtime` become group-written and
  setgid; **the kernel's `pair` runs as the keyholder**, so the private
  half is born in `/var/lib/NAME` and is never a file of the person's;
  `rekey` runs once as the administrator, the one account that can read
  both keys; `kernel.json` is given to the keyholder, 644; then the seal
  page is started as the keyholder. A record already paired is refused:
  the kernel has no command that hands a private half over.

- *The keyholder joins the person's group,* rather than a new group both
  join: it holds at once (a new group waits on the person signing in
  again) and no file changes its group. The keyholder can then read what
  the person's group can; it already holds the key.

- *Two accounts, one box:* where the box's folder is setgid, every door
  and the seal page let the group write what they make
  (`runtime.share_writes`), so neither leaves the other a file it can't
  add to. Any other box is as it was.

- *Setup says who can change the record's settings* once there is a key
  pair, and the seal page started from the person's own account says
  which account holds the key instead of the kernel's `PermissionError`.

### The record held to its key

- ~~**Found, and not closed: `kernel.json` being the keyholder's file does
  not make it the keyholder's to write.**~~ The folder is the person's (the
  ruling: shared by a group), and a file in a folder you can write is
  yours to replace by a rename. **Closed the first way, 2026-11-29, on the
  owner's word ("go ahead"; the easiest for an everyday user, since the
  record stays where it is):** the public half is written down a second
  time under `/etc/model-context-provider/`, by the box's whole path
  (`set_up.py --box BOX --anchor`, an administrator's line, now step 3 of
  the keyholder's), and `runtime.decided` refuses every verb on every door
  (`key_changed`) while `kernel.json` names another or none. The seal
  page asks the runtime what waits before any seal, so it refuses too.
  Setup has a row for it. A box with nothing written down is as it was.

- **What the written-down half doesn't hold, found while building it:**
  it is by path, so an assistant running as the person could point its
  own doors at another record with a key of its own (what names the
  record to each client is the person's file); and the check is this
  code, which is the person's to change too (setup's "who can change
  this code" row). Both are the same step further: the code and the
  clients' settings out of the person's account, which `--write managed`
  begins for Claude Code. Not built.

### In one go, and the way back

- *All of it in one go:* `sudo python set_up.py --box BOX --keyholder NAME
  --do-it` runs the same steps the lines print, from one list
  (`keyholder_steps`), each as the account its line names, and stops at
  the first that fails. It refuses unless it is the administrator, and
  refuses a name an account already has. Tested with the commands
  stood in for; **not run as an administrator anywhere yet.**

- *Going back:* `set_up.py --box BOX --keyholder-back` prints the lines
  (with sudo and `--do-it`, runs them): the keyholder's folder and the
  key in it become the person's where they lie, so `kernel.json` is never
  rewritten here and no key is opened or copied; the settings file theirs
  again; the written-down half removed; the account removed. Only a
  folder this code made (`/var/lib/NAME`, NAME's) is undone.

### The helper

- ~~*What stops sealing after it:* the seal page from the person's
  account, its desktop launcher, and `seal_prompt.py` (`ask-here`).~~
  **The keyholder's helper, built 2026-11-29 on the owner's word (way C,
  with pinentry as the box the word is typed into, as willow-mcp asks
  presence): `seal_helper.py`.** It runs as the keyholder from the
  machine's start (systemd, `NAME-seal.service`), listens on
  `/run/NAME/seal.sock` (the record's group, and the system's word on
  who asks: the record's owner alone), and carries out the kernel's seal
  or decline only on **the person's word**, asked by the seal page in
  the desktop's own pinentry at every seal and decline. The word is kept
  as a PBKDF2 sum in the keyholder's folder, set at a terminal by the
  administrator's run (`--set-word`). A wrong word seals nothing, and the
  wait before another is heard doubles, to five minutes. The page, its
  launcher and the dialog seal again from the person's own account.

  - *The helper runs from a copy only an administrator writes*
    (`/usr/local/lib/model-context-provider/`: this code, and the pinned
    Willow's files, checked against the pin; `set_up.py --helper NAME`),
    by the system's Python, never the person's: code the person's
    account can change, run as the keyholder, would hand the key over.
    The page sends its pin's commit and the helper refuses another, so
    a copy left behind says so instead of sealing with an older kernel.

  - *Seen:* a seal through the helper, run from its installed copy, in
    the tests, one account standing in for both and the dialog stood in
    for. **Not seen: any of it as two real accounts; the real pinentry
    dialog; the service under systemd.** All need the owner at the keys.

  - **First run as two real accounts, 2026-11-30, on a throwaway record:
    it stopped at `pair`.** The keyholder couldn't start the person's own
    Python: one folder on the way shut the person's group out (an access
    list, `group::---`), and a member of a shut-out group is stopped even
    where everyone else is let by. So joining the person's group can make
    a path worse. Changed: the copy only an administrator writes is made
    before any key (now step 3), and `pair`, `rekey`, the helper and the
    page-as-keyholder all run from it by the system's Python, so nothing
    the keyholder runs lies behind a folder of the person's or is theirs
    to change; the keyholder tries the record before anything about
    sealing changes; a command that can't be started is a plain refusal;
    and `--do-it` goes on from an account it began and left before any
    key. **Second run, the same day: it stopped at the keyholder's try
    of the record,** which was mine to get wrong: it asked the `test`
    command, and this machine's (the Rust coreutils) leaves out the
    groups an account joined (seen: a file readable only through a
    second group, `test -r` no, the system yes). The try is now the
    system's own answer, by Python. **Third run: all of it ran.** The
    helper is active under systemd, its socket `keeper:` the person's
    group, 660; setup says the key is another account's (after one
    more fix: a key in a folder that can't be looked into was "can't
    be told") and the record held to its written-down half. **Then seen by
    the owner, the same day ("it all worked as said"): a seal on the
    page with the word typed in the real dialog (Wayland,
    pinentry-gnome3), a wrong word refused, and the way back,** after
    which the account, the service and the written-down half are gone
    and the key's folder is the person's. Left behind by the way back,
    on purpose: the administrator's copy of the code, and the key's
    folder where the record names it.

  - *What it doesn't hold:* it knows the word, not the person. A program
    running as them that drew a dialog like the real one, or changed the
    page's code (theirs to change), could catch the word once, and then
    seal. An assistant can also make the person wait: wrong words by the
    socket hold the helper shut up to five minutes at a time. On X11 any
    program can read another's dialog; on Wayland not.

  - *Could do:* the `ask-here` dialog asks twice where there is a helper
    (yes or no, then the word); one dialog would do. The word once for a
    page's few minutes rather than at each seal, if each seal grates
    (the owner chose each seal first). `--set-word` again changes the
    word; setup has no line for it yet.

### Not built

- *Not built:* macOS and Windows lines; more than one record for one
  keyholder (the key is `/var/lib/NAME/key`).
- **A button to renew the keyholder's copy, on the page.** Asked
  2026-12-06: when the helper refuses as `stale` (its copy's Willow pin
  isn't the page's), the page flashes the warning and stops there. It
  should offer a button that renews it: the same steps as `set_up.py --box
  BOX --helper NAME` and a restart of the helper's service, run as the
  administrator after the system's own password dialog (pkexec, not a
  terminal, which the page doesn't have), then the seal asked again. The
  catch: the page runs as the person, so the button can only start the
  administrator's step. It mustn't carry the word through it or touch the
  key. The same check when the page starts would warn before a seal fails.

## 6. The record and the code, the same way

Designed 2026-11-21, not built, but for the helper's own copy of the code
(section 5).

**The record, shared and append-only.** The kernel writes the record as
the person while asking and as the keyholder while sealing, so the box's
folder takes a group both are in (setgid, so new files keep it). And
`chattr +a` (Linux) or `chflags uappend` (macOS) on `record.jsonl` lets
rows be added and none rewritten, by either; the chain and Willow's
`tip-pin` already show a rewrite, this stops one. Restore and Willow's
`removed` add rows, so they keep working; nothing here truncates it.

**The code, the same way: installed where only an administrator writes.**
Managed settings keep an assistant from unwiring the guard door, but not
from changing it: the hook runs `doors/guard.py` from the Provider's
folder, and that folder is the person's. `sed -i` on `runtime.py` or a door
is a command whose words name no file the guard holds (the key, the
record, `BOX.runtime`), so it is let by, and an Edit is held only until a
Read. Willow's files need nothing more: the pin refuses a Willow whose
files differ, so a changed Willow stops the runtime rather than getting
past it. But the pin is in the Provider's folder too. `set_up.py` now
says who can change this code ("who can change this code"), from each
file's and folder's owner and mode, never their bytes.

Two more, found 2026-11-21. **A hook that fails lets the call through**:
Claude Code treats a crash, a timeout or bad output as a non-blocking
error, so one bad edit to `doors/guard.py` switched the guard off with no
word. `set_up.py` now writes the guard door with `onFailure: "block"`
(Claude Code 2.1.295 and later), so a guard that can't answer is a No,
and says whether it is there. (The Grove's 2026-10-06 research says Claude
Code has no such switch; it has one now.) And **for Claude Code, managed
`denyWrite` and Edit/Write deny rules on this folder** stop the edit
before an install is built; `--write managed` writes them, so the folder
hooks run from is no longer one to work on the Provider in.

The steps, when built (the person names where):
- *Linux:* `sudo install -d -o root -g root -m 755 /opt/model-context-provider`,
  then a copy of the Provider in it, owned by root, 644 and 755; the same
  for the Willow it is pinned to, beside it.
- *macOS:* the same under `/Library/Application Support/`, owned by root.
- *Windows:* under `C:\Program Files\`, which only an administrator writes.
- then `set_up.py --write` run from that copy, so the hooks, the MCP
  configuration and the managed settings all name it, never the person's
  own checkout.

**Unlike the key, nothing crosses at run time.** The doors are read and run
as the person, and the runtime writes only beside the box (`BOX.runtime`)
and in the person's client settings, never in its own folder; Python skips
its `__pycache__` where it can't write. Only changing the code takes the
administrator: updating it, and `willow_pin.py repin`, which is on purpose.
So it doesn't wait on sealing across, and `set_up.py` could print the lines
now, as `--write managed` does. The tests and `check.py` stay in the
person's own checkout, which is where changes are made.

**Context (2026-11-26, from the boxes):** willow-mcp has built this shape for its own
trust root: `deploy/provision-uids.sh` makes login-disabled system accounts
(the trust owner, which owns its key, and the runtime), and its runbook
(`docs/deploy/dedicated-uid-deployment.md`) has the one step way *B* needs:
the person's own command builds and checks everything first, then asks sudo
to run only a narrow helper as the owning account, which never gets the
person's home, agent socket or private key, and `doctor` checks the
separation from the person's side ("uid separation: OK"). It needs Python
3.11 and `cryptography`, so the pattern comes over, not the code.

## 7. Open in it, the owner's

**Open in it, the owner's:**
- Whether `set_up.py` prints the code's install lines now, ahead of the
  key's, and where by default.
- A, C, D, or more than one; and a password until passkeys, or passkeys first.
- For D: a key pair in the kernel, and how, with the standard library
  holding no Ed25519 (a port of it in the kernel's own code, or a signature
  the standard library has, or the kernel calling out to one).
- Whether the box's folder is the person's with a shared group, or the
  keyholder's with the person reading it.
- Whether `chattr +a` is a step setup prints, or only said.
- Windows, where neither `sudo` nor `chattr` is.
