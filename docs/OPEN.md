# Open: what is left

This page holds only what is open, each thing in a line or two with where
its detail is. What was asked and built, and the long designs, are on pages
of their own:

| Page | What it holds |
|---|---|
| [open-handoff.md](open-handoff.md) | The handoff Grok wrote on 2026-11-17, held line by line, with what was added and thrown in since |
| [open-found.md](open-found.md) | What was owed and done, and what was found along the way, 2026-11-18 to 2026-11-29 |
| [open-key.md](open-key.md) | The key in an account of its own, in seven sections: the design, the assistant's shell, the key pair, way A and the helper as built |
| [open-rig.md](open-rig.md) | A model on the person's own rig: designed, not built |
| [open-beside.md](open-beside.md) | Work beside this repo: the forge at the table, Willow's branches, boxes that point |
| [open-willow.md](open-willow.md) | Changes to Willow that are the owner's to decide, and the owner's own steps |

**How it is kept.** Two lists, kept apart on the owner's word (2026-11-18):
what is owed, and what was found along the way and not asked for.
Something found while working goes on the second list unless the owner
says otherwise. When a thing is done it leaves this page: a line goes in
the [CHANGELOG](../CHANGELOG.md), and what was learned goes on the page
that holds its detail. Last held to the code on 2026-12-05.

## Where things stand

The key in an account of its own is built and in use on the owner's real
record since 2026-12-01: setup in one go, the record held to its key, and a
seal only on the person's word in a dialog on their desktop, seen there by
the owner. That was the key pair's stage 3, by way A with the helper of
way C.

Since 2026-12-04 (#18) the page is a workspace: a lookup server per box
keeps the record checked while a session is open, the line to the person's
own models is open only then, an answer's passages name their file in words
and open it in an editor on the page, and a file browser brings a file, a
folder or a box onto a desk to open, change and ask. On this branch the
pin is Willow's branch `ccr-0ae53aeb-32fl0l` (51b99523): main with
bite-serve (#418), the `old_key` guards and `why-not --bite`. It waits on
that branch's merge, then a repin to the merge commit.

## Owed

1. **The key pair's stage 2, in Willow.** Go, TypeScript, Java, Rust and C#
   check a signed seal by the one rule, held to `vectors/ed25519.json`; the
   law's text (CONST-0-4); a beat for a pair in `kernel.py test`.
   ([open-key.md](open-key.md), section 4, "Still to do")
2. **Willow's guards read `key` alone.** Between `pair` and `rekey` the word
   guard lets a read of `old_key` by (`hook_guard.py`, and `kart.py` and
   `backup.py` the same). The runtime covers it here; the fix is Willow's.
   Built 2026-12-05 on Willow's branch `ccr-0ae53aeb-32fl0l` (all three
   read both secrets, with a test each), and pinned here on this branch;
   waiting on the owner's merge of Willow's, then a repin to it. ([open-key.md](open-key.md), section 4, "The pin here")
3. **`box/stack_walk.py` in Die-Namic.** Ruled 2026-11-26, not built: the
   forge played at the table through the Provider's door. It waits on
   Die-Namic's repin. ([open-beside.md](open-beside.md))

## For the owner, at the keys

Built, and not yet seen where it counts. Each needs the owner's hands.

- **The Provider kept up, in their Claude Code:** the old entry removed
  and setup's new line added once (`claude mcp remove
  model-context-provider --scope user`, then the line `set_up.py` prints),
  and a stop or a repin seen to come back without `/mcp`.
  ([doors.md](doors.md#the-mcp-door-kept-up))
- **The old key of the real record:** it proves nothing now; put away or
  deleted, by them.
- **In a real client:** the `ask-here` desktop dialog; a folder skill;
  `share_forward` and a correction; a job that travels;
  `stored`, `remove` and `archive`; reading notes back; the checks on a
  sentence; "What a model can never do"; a task added under a grant; a
  correction ("No, …") in a session. ([open-handoff.md](open-handoff.md),
  "Still loose"; [open-found.md](open-found.md), section 1)
- **On real material:** the `notes`, `calendar`, `mail` and `sms` importers
  and the eight added 2026-11-26, each on a real export; `status`,
  `people`, `on-this-day` and `coming-up` over the real record; a report
  given in parts on the real folder; the date reader's speed there.
- **In another assistant:** the guard door in a real Cursor session, and
  its administrator's copy (their sudo); the twelve tools in a client other
  than Claude Code; a client that speaks MCP 2026-07-28.
- **The page for `hide.txt`** in a real browser.
- **Kart:** its limits put back after a reload of systemd, and a refused
  worker's words coming back with `job_result`.
- **The rig's tunnel, end to end:** it stopped at the host key, which is
  the person's step. ([open-rig.md](open-rig.md))
- **The workspace in a real browser:** the seal page restarted from the
  hooks checkout, so it is #18's page; the editor's save, the file browser
  and the desk there, and a desk question asked of their own model through
  the line.
- **The old models folder:** `/usr/share/ollama`'s copy is unused since
  the line runs from their own home's; deleting it is theirs (sudo).
- **What the line closed:** with Ollama's own service off, willow-bot's
  deterministic runner and the Grove watcher have no model while no session
  is open. Whether that stands is theirs to see.

## The owner's to decide

- **`hide-shell` on by default** where bubblewrap is there.
  ([open-key.md](open-key.md), section 3, "`hide-shell`")
- **After the key in its account:** the code installed where only an
  administrator writes, and whether setup prints those lines; a passkey in
  place of the word; `chattr +a` on the record as a step or only said;
  macOS and Windows. ([open-key.md](open-key.md), section 7)
- **The rig:** one seal or two; what "now and then" is for `model-drift`;
  a floor for `model-exam`'s score; who sets up the tunnel; whether a
  private tailnet is allowed. ([open-rig.md](open-rig.md), "Open in it")
- **Personal history or work first:** how far to lean into Willow's
  personal-history add-ons (`milestones` and the like).
  ([open-handoff.md](open-handoff.md), "Open design questions")
- **MCP's tasks extension and the task queue:** whether one is spoken as
  the other. ([open-found.md](open-found.md), "From the repositories
  beside it")
- **In Willow and beside it:** the `retire` branch, which ships on their
  word; boxes that point rather than copy; `words-later-set-aside`; the
  default model for `model-sentence`; the six verdicts' one vocabulary,
  parked. ([open-beside.md](open-beside.md))
- **Changes to Willow:** the Forge on a box laid with `--from` (#383 is
  closed: no add-on crashes on one); what Kartikeya's scan of a job missed;
  a "nothing hosted" check. ([open-willow.md](open-willow.md))

## The owner's own

Steps only they take: name socratic-fork as a folder (`skill_add` with its
path); an `ask-here` file to turn the dialog on; a `deny.txt` for
`hook-shell`; a copy of `share.id` kept somewhere safe.
([open-willow.md](open-willow.md), "The owner's own")

## Could do, not asked for

**The key and the helper** ([open-key.md](open-key.md), section 5)
- `ask-here` asks twice where there is a helper (yes or no, then the
  word); one dialog would do.
- The word once for a page's few minutes, if each seal grates.
- A line in setup for changing the word (`--set-word` again does it).
- More than one record for one keyholder; macOS and Windows lines.
- The clients' settings and the checking code out of the person's account,
  so the written-down half can't be stepped round by pointing a door at
  another record.

**The assistant's shell** ([open-key.md](open-key.md), section 3)
- A door that hangs is stopped by `keep_up.py` (2026-12-05) when neither
  its beat nor its CPU time moves for 10 minutes; a door that waits on
  something outside it for longer, using no CPU and with no limit of its
  own (a slow network disk, a lock held elsewhere), would be stopped too.
  On Windows itself a hang is still `/mcp`.
- No sandbox inside the sandbox, so no Kart job from an assistant's shell
  under either level; a profile of the Provider's own, installed once as
  root, is one way out.
- A git worktree of this checkout is broken inside `kart-shell`.
- The guard stops careless tool writes, not code a model runs.
  ([open-handoff.md](open-handoff.md), "Still loose")
- "Door missing": a session whose turns come with no door called, said
  loudly. ([open-found.md](open-found.md))

**Doors and the protocol** ([open-found.md](open-found.md), "From the
repositories beside it")
- The assistants left out of setup's table, each once its environment
  field is known; prompt hooks for more of them.
- `resourceSubscriptions` and `promptsListChanged` in MCP 2026-07-28.
- willow-mcp's patterns, read before taking: one answer for what each row
  does, an approval bound to one task, a lease with a time on it.
- A button on the seal page to stop a skill.

**Reading and reports**
- `my-installs`: what is installed on this machine and what each can
  touch. An idea in Willow first. ([open-handoff.md](open-handoff.md),
  "Thrown in along the way")
- Willow's three demos of sharing not yet read; kart's `wasm` and noised
  counts for `share`.
- `milestones`, and `batch-ask` for many questions at once.
- A timeline counts front-matter lines as lines about the matter
  (Willow's `timeline`).

**How it reads, and whether a fix helped** ([open-found.md](open-found.md),
"The broad fix")
- One translation at the edge, for every reply and not only refusals; the
  model as the interface; names given at birth.
- Measure it as Willow's studies do: frozen tasks, done cold, steps and
  dead ends counted, one thing changed. A change counts only past the
  noise (a two-tailed t-test, as pyperformance does).

**The check**
- Only the tests a change can reach, first (Willow's `test-impact`).
  Splitting the largest test file was measured and left.

**Lookups**
- A bite through the lookup server is 0.44 s, against 0.61 s without it;
  most of what is left is parsing the record again, fixity rows being 13 of
  its 17.9 MB. Fixity rows kept as a digest is the next lever (Willow's).

## Designed, not built

- **The rest of the workspace** (2026-12-01, mockup 11 for an everyday
  person): Set up as a link to Willow's canvas; skins with a dark and a
  light mode; dropping a card on another to ask them beside each other;
  notes kept per project; asking inside one project only; your word asked
  in the desktop dialog also where the key is in your own account, so a
  click alone never seals; a file dragged into the room; several files open
  side by side on the desk. The room, the projects as rooms of their own
  (to do, the shelf, Allow and Stop), coming up, the ask box, the sizes, the
  Workshop, the editor, the file browser and the desk are built
  ([seal-page.md](seal-page.md)).
- **A model on the person's own rig, sealed**: the card, the exam, the path
  and the drift check, five steps. ([open-rig.md](open-rig.md))
- **The code where only an administrator writes**, for all of it and not
  only the helper's copy. ([open-key.md](open-key.md), section 6)
- **A passkey for the click**, its challenge the hash of what is sealed;
  and the key in a password manager (way D). ([open-key.md](open-key.md),
  sections 1 and 2)
- **The record append-only** (`chattr +a`). ([open-key.md](open-key.md),
  section 6)

## Known, and not held

What the code says plainly it doesn't promise.

- The helper knows the word, not the person: a program running as them that
  drew a dialog like the real one could catch it. On X11 any program can
  read another's dialog.
- Wrong words sent to the helper can hold it shut up to five minutes at a
  time.
- The written-down half is by the record's path, and the code that checks
  it is the person's to change.
- `hide-shell` can be stepped round by a program outside asked for the file
  (`systemd-run --user`, `ssh localhost`) or by `/proc/PID/root`. The key
  in its own account is the wall.
- A path built at run time gets past the guards of words.
- A rig that lies is out of reach: it reports a hash it chose.
- The key in its own account is Linux with systemd only.
