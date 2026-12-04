# What was owed and done, and what was found along the way

The two lists as they grew from 2026-11-18 to 2026-11-29: what was owed,
with what was tried and done, and what was found along the way and not
asked for, most of it since done.

Moved here from [OPEN.md](OPEN.md) on 2026-12-01, when that list was cut
down to what is open, and put in order under headings. The words are as
they were written, each with its date; it was one long page then, so
"above" and "below" may mean another section, or another of the pages
OPEN.md names.

1. [What was owed, by date](#1-what-was-owed-by-date)
2. [Found along the way](#2-found-along-the-way): the guards, records of several sources, a model's tools, how it reads, the repositories beside it, the check

## 1. What was owed, by date

### 2026-11-18

Done 2026-11-18: `share` was tried between the owner's real record and a
second one made for the test (an identity each, each named on the other, a
sealed sentence sent, received and listed on both sides), and `feed` was
written from the real record. The owner ran each step and said all went
through; `timeline` had been seen over the real folder earlier that day.

Done 2026-11-18: the per-item seal paths were reviewed. A report's own
seal went, and naming a skill became the yes; a page for a question, a
kept note, a task, a kept answer and a package to share stay sealed one at
a time. Not built with it: a button on the seal page to stop a skill
(`{"stop": "NAME"}` on the pipe does it).

### 2026-11-19, in a cloud container over a made-up record

Tried 2026-11-19, through the doors in a cloud container over a made-up
record, never sealing, so not yet in a real client:
- a folder skill: a key file (`id_ed25519`) was listed and given, and hid
  the file after it; both fixed (below);
- `stored`, `remove` and `archive`: each hole on the record, the archive's
  own fingerprint kept, a second remove and a path out of the kind refused;
- the `mail` and `sms` importers: the mirrors as their cards say, an
  attachment named and never read, emails and phone numbers withheld on
  the page; "Gate code is 4471" was not, which is Willow's `privacy`
  (willow-memory/Willow#380, the pin moved with it).
Not tried there: the desktop dialog (no desktop), `share_forward` and a
correction (they need sealed sentences), and a job (kart's sandbox needs
`bwrap`, which the container had not).

Done 2026-11-19, each from that session, with tests that fail without it:
- `withhold` hands back every text in its place: an unterminated key in
  one passage took the separators after it, so later passages came back
  under other passages' places, or not at all.
- A key, by its kind or by a private key's words, is never listed in a
  skill nor named as one.
- What a model hands in has an end: a note at most 20,000 characters, at
  most 50 waiting at once, a project's shelf at most 200 things or 50 MB
  (40 MB had gone in, in seconds, from a session never let in).
- A JSON-RPC batch, or JSON that is no object, is answered `invalid
  request` rather than left without a reply.
- A model's client is told more before it calls anything: `instructions`
  at initialize (with the hooks and without), annotations on each tool,
  the runtime's limits in each schema, and a version with the pinned
  Willow commit.
- A refusal names what the person types (`provider waiting`, the seal
  page), and speaks to them on their own door.
- `nothing_to_scope` says the last question found nothing, or something
  else was asked since.
- The strict answer's cite rule, on the owner's ruling (below).
- The README says which numbers are withheld, not all of them.

### As of 2026-11-29

As of 2026-11-29, the owner's next work here: the key pair's stage 3, with
stage 2 (the ports) in Willow before or beside it. The pin moved to a
Willow with the key pair on 2026-11-28, and `hide.txt` has its page. The order and what
each touches is under "The key in an account of its own", at "What is
left". Before that, nothing since 2026-11-19. Still under "Not yet seen in a real client"
above, for whenever the owner is at the keys: the desktop dialog, a
folder skill, `share_forward` and a correction, a job that travels,
`stored`/`remove`/`archive`, and the `mail` and `sms` importers.

## 2. Found along the way

Not asked for. A line struck through, or one that says "Done", is done;
what is still open is gathered in [OPEN.md](OPEN.md).

### The guards, and the person's own doors

- ~~**The guard door, unwired by an assistant.**~~ Done 2026-11-21, from
  the Grove's one-box design (threat 3, "the doors can be removed"): an
  Edit of `~/.claude/settings.json` passed every guard, and removed them
  all. `set_up.py --write managed` writes the hooks for Claude Code's
  managed settings with the line that installs them, and `check` names
  where the guard door is. Not built from that design: "door missing", a
  session whose turns come with no door called, reported loudly.

- ~~**The person's own door, run by a model's shell.**~~ Done 2026-11-21:
  `runtime.own_doors_guard()`, asked before Willow's guards, blocks a tool
  call that runs the pipe, the `provider` command, the seal page or the
  seal prompt (as the program, past `env`, `timeout` and the like, or the
  script an interpreter is handed), naming the door, on the sent log by
  whom. Reading their files, and the word anywhere else, is let by. A
  script the model writes, or `python -c`, gets past it, as past
  `hook-guard`. `tests/test_guard.py` holds both sides.

### Records made from several places

- ~~**A record made with `--from` and the Provider's backup.**~~ Done
  2026-11-21, and wider than backup: on a record of two sources, backup,
  `coming-up`, `pii-audit`, `secrets-audit`, `ref-check` and `timeline`
  each passed a scrap of Willow's traceback to the person. `one_folder()`
  reads the kernel's own refusal (CONST-VI-9) in what the add-on said and
  answers `reads_one_folder` in plain words; no list of add-ons is kept,
  so each one Willow fixes under #383 simply starts working.

### A model's tools, pushed over the real record

- **From a push on a model's tools over the real record (2026-11-18).**
  What held: the sandbox (a write into the folder and a fetch both
  failed), a path off the shelf, a job's long print cut at a whole line,
  a task already done, a missing argument named. Where they could be
  better:
  - (Fixed the same day: an empty question read as a record that
    wouldn't open, and `answer` with no sealed page blamed `WILLOW`.)
  - (Fixed the same day: a refusal a model can put right itself now says
    so to it, with no "Tell the person"; `timeline`'s says what each
    argument is.)
  - ~~`timeline` with `since` says `empty` when no line falls in those days,
    yet writes the whole timeline to a file (150 KB here) and names it.
    Each asking leaves a file in `made/`.~~ **Done 2026-11-26:** an empty answer makes no file and names none.
  - ~~`report` names are held to their exact case (`Todo` is refused).
    (The names are in the report tool's schema since 2026-11-19, so a
    model is told them before it asks; `Todo` is still refused.)~~ **Done 2026-11-26:** a name in any case.
  - ~~`minutes` is over the most shared at once on the real folder, and a
    report has no parts as a timeline has, so a session let in gets none
    of it.~~ **Done 2026-11-26:** a report comes to a session let in in parts
    of whole lines under the most, `after` asking for the next (the report
    tool takes it), and nothing said of the rest, never a count; only a
    line too long alone is refused. Not yet tried on the real folder.
  - A timeline counts front-matter lines (`metadata:`, `node_type:`) as
    lines about the matter. Willow's `timeline`, by passage.
  - (Fixed 2026-11-19: after a reconnect the client still showed the
    older descriptions of `report`, `context` and `skill`. The door told a
    client the list changed only when a tool's name did, and only within
    one run. It now keeps the fingerprint of the whole list it last sent,
    names, words, schemas and hints, and a new session whose list differs
    is told so at once.)

- ~~A strict answer must cite every passage on its page~~, which could
  force a clause that has nothing to do with the question (seen
  2026-11-18).
  - **Ruled 2026-11-19, by the owner:** a sentence cites at least one
    passage on its page, and need not cite them all. Every other check
    stands over the passages it cites (each cite on the page, nothing they
    lack); the others are sentence-check's earlier boxes, whose words
    count only when cited. With it, as asked: the seal page lists beside
    the sentence each passage it left out, by file and id, never words.

- Fewer rows on the record still: a read-only way to ask the kernel what
  is sealed and what waits (a Willow add-on), and a switch for which hooks
  are on, as the tool groups have. Measure what is left first.
  **Context (2026-11-26, from the boxes):** the rows come from `kernel.py out`, which
  appends an `out` row each time it is asked what waits
  (`kernel.py:1202` on Willow's branch), and the runtime asks it whenever its note of what
  waits is cleared (`OWED`, `runtime.py:46`): 595 times in one run of the
  tests. A read-only add-on would answer from the same `read`, `sealed` and
  `waiting` the kernel's `out` uses, without the `append`.
  **Done 2026-11-26:** Willow's `seals-waiting` (new on the branch, its
  mutants all killed and every demo folder held) is that add-on, and the
  runtime asks it instead of `out`: asking what waits writes nothing on the
  record. The switch for which hooks are on is still open.
  **Done 2026-11-26: the switch for which hooks are on** (`hooks` on the
  person's door, `hooks.txt` beside the record; `hook-guard` always on;
  [doors.md](doors.md), "Which hooks run"). Measured first, on the hooks'
  own record: on its busiest recent day, 879 rows, `hook-read-first` 371,
  the prompt hook's bites 329, `hook-handoff` 116, `out` 30 (none since
  `seals-waiting`). The seal page has a page for it too, "What runs around
  your assistant", as the tools have.

### Importers, reports and feeds

- ~~More importers that fit by their card, none run by hand yet: `mastodon`,
  `goodreads`, `karakeep`, `opml`, `takeout`, `bookmarks`, `zotero`.~~
  **Done 2026-11-26:** each is a `bring_in` kind, and so is `code-graph`
  (Willow's `codebase-memory`, codebase-memory-mcp's graph), each pinned and
  held by a test that brings a small export in, finds it by a question,
  and leaves the original as it was. Not yet run on a real export.
  **Context (2026-11-26, from the boxes):** each is a built Willow card at 0.1.0 that
  writes only to its `--to`: `mastodon` (an account archive's
  `outbox.json`, posts as dated lines), `goodreads` (Goodreads and
  StoryGraph exports), `karakeep` (its JSON export), `opml` (feed and
  podcast lists, outliner exports), `takeout` (Google's My Activity and
  YouTube history), `bookmarks` (HTML and Firefox exports, and history from
  a copy of its SQLite file) and `zotero` (a copy of `zotero.sqlite`, with
  each item's citation). Wiring one is a line in `BRING_IN`
  (`runtime.py:2182`, as `mail` and `sms` are), its card added to the pin
  (`willow_pin.py repin --add NAME`), and a test that brings one in.

- Not looked at: `milestones`, `projects`, `handover`. `pile-store` was
  measured and left out (no gain on the real folder).
  **Context (2026-11-26, from the boxes):** `milestones` (0.1.1, uses `habits`) is a
  child's firsts, words and heights by age, and writes nothing. `projects`
  (0.1.1) and `handover` (0.1.2) read a folder of projects, each its own
  folder holding its record, its stack files and the folders it ran them
  into (`projects.py` `find`). Run over the boxes of `boxes/lay.py`, it
  found the nine records but none of their stacks or runs, since `lay.py`
  keeps the stacks and runs apart from the boxes. Laid one folder a
  repository (its box, `orient.md`, `owes.md`, `ask.md`, its runs),
  `handover` would say where each repository's stacks stand, with nothing
  built.
  **Done 2026-11-26:** `lay.py` lays each repository so; `projects --home
  WORK` lists every one's record, stacks and last runs, and `handover
  --project WORK/NAME` says what each stack flagged, with the run's file.
  `milestones` is left: it reads a child's notes, not these.

- Willow's `rss-out` can write inside the record's folder; the runtime
  refuses that, the add-on itself does not.
  **Done 2026-11-26:** `rss-out` refuses a feed inside the box or a folder
  it reads (Willow's branch, `75aa36dc`).
  (Before that, `rss_out.py` opened `--to` with `O_CREAT | O_EXCL`
  wherever it named, with no check that it was outside the folder the box
  reads.) On Willow's main since #401.

### How it reads: the seal page, the model's side, and the broad fix

- **The seal page, read as the person on a phone (2026-11-20).** From its
  own HTML rendered over a throwaway record, at 390 pixels, in headless
  Chromium. Several break the plain-words rule the refusals are held to
  (no `bite`, `kernel`, `proposal:`):
  1. A session's card says what was done in the kernel's words: "2 × bite:
     empty, 4 × bite: served, 1 × boot, 4 × out, 5 × proposal: pass, 1 ×
     seal". In the person's: questions asked of their files and how many
     found something, things given to a model, things handed in, sealed.
  2. A model's sentence's card ends on "the page of proposal:" and 64 hex
     digits, "(page sha256 …); sentence-check held it". The checks above
     it say what held; it could name the question the page was sealed for.
  3. A page to share shows the page's own markup: `## car.md`, `car.md:1`
     and its code fences. The file as a heading and the passage as a quote.
  4. No count at the top, and the cards in the order they came: a session
     asking to read, the one with most at stake, can be anywhere. A line
     saying how many wait, and grants first.
  5. A note's card is headed "A suggestion" and titled "a note to keep".
  6. Each card ends in two to four grey paragraphs, so on a phone its
     buttons are far from what they decide. The detail could fold into
     "Exactly what you'd be sealing", one line left above the buttons.
  1, 2, 5 and the count are wording; 3, 4's order and 6 are layout, to be
  seen as a mock-up first. None changes what a seal does.
  **Context (2026-11-26, from the boxes):** 1 is built at `seal_page.py:418`, from a
  session's `came_of` counts in the kernel's own names; 5 is the
  `suggestion` card at `seal_page.py:534`. willow-mcp's approvals page and
  its terminal one answer "what does pressing this row do" from one module
  both use, `gates_actions.py` (`describe` and `apply`; its commit
  `bfd9a3bf`), with its tests: the shape for 4 and 6 to keep the page and
  any other way in to it saying the same thing.
  **Done 2026-11-26: 1, 2 and 5, and the count.** A session's card says
  what was done in the person's words (`done_said`: questions asked of
  their files and how many found something, things handed in for their
  seal, sealed, declined; the kernel's bookkeeping left out); a model's
  sentence names the files of the page it was said of (from the scope's
  cites and the record's bites, never a passage's words), its claim kept
  as it is sealed; a note is headed "A note to keep"; and a line says how
  many things wait. 3, 4's order and 6 wait on a mock-up.
  **Done 2026-11-26:** 1, 2, 5 and the count earlier; 3, 4 and 6 on the
  owner's yes to the mock-up. A page to share reads as files and quoted
  passages with their lines (the page that leaves is unchanged); the cards
  come most at stake first (a session's yes, then what leaves, then what is
  kept) under a count by kind; one plain line above the buttons, the rest
  folded into "Exactly what you'd be sealing".

- **The model's side, read as a model in a whole session (2026-11-20).**
  The MCP door driven from initialize to the shelf over a throwaway record,
  a page and a session's yes sealed with the test key between calls. A
  refusal carries `say` and `next`; most of what stalls is in replies that
  aren't refusals:
  1. A struck answer gives no way forward: `"nothing the boxes lack":
     "failed: comes is no box's"`, with no `say` or `next`. "Box" is
     sentence-check's word, never the model's, and the word was on the
     page, in the passage the sentence didn't cite. It could say so:
     "comes isn't in the passage you cited; it is in 5015f34a7102". With
     the ruling that a sentence may cite part of its page, that is the
     next step.
  2. A reply that waits (`propose`, `grant`, `note keep`) gives a 64-hex
     seal id and nothing to tell the person. It could carry a `next` as a
     refusal does: what waits, for which question, on their seal page.
  3. The sealed page comes as markup (ids in backticks beside
     "human-sealed", passages in code fences) that the model must take
     apart to cite. The same reply could carry the passages as data: id,
     file, text.
  4. `context` not let in says only `populated`, with no next step, where
     `timeline`'s refusal says to ask with `grant`.
  5. Under a yes, "what is left to do in the garden" gave the frost line,
     not the line marked to do: the kernel's rank, by design. Nothing
     tells a model `report todo` is for that; the tools' words could.
  1 and 2 matter most.
  **Done 2026-11-26: 5.** `context`'s words say to use `report todo` for
  what is left to do.
  **Context (2026-11-26, from the boxes):** for 1, a struck answer comes back at
  `runtime.py:1777` as its checks alone, while the passages the sentence
  left uncited are in hand above it (`left`, `runtime.py:1758`): the
  one holding the word the check names can be found there and named. The
  drafting path already turns the checks into a reason and a second try
  (`runtime.py:827` to `832`).
  **Done 2026-11-26: 1, 2 and 4.** A reply to a model that isn't a refusal
  but would leave it stuck now carries `say` and `next` (`runtime.ahead`): a
  struck sentence says what failed and names, by its id, the uncited
  passage on the page that holds each word it added (`in_uncited`); a reply
  that waits says on whom and where; a bare `populated` names `grant` and
  `page`'s `propose`. tests/test_ahead.py holds them, and that the words
  added carry none of the files'. 3 is done since 2026-11-25 (`passages`).

- **The broad fix for both lists, and other ways to see it (2026-11-20).**
  Asked of Claude after the two lists above; the owner is working on the
  fix from another angle, so these are views to weigh, not a plan.
  - **One translation at the edge.** Both lists are the inside leaking
    out: `bite`, `box`, `proposal:` and a hash, `came_of`, a page's
    markup. Refusals don't leak because they pass through `PLAIN` and
    `test_plain` holds every code to plain words. Everything else never
    did. Every state, not only a refusal, could carry `say` and `next`
    for its reader (model and person), held by a test the same way; name
    things by what they are about (the question, the folder), not by an
    id, from what is kept beside the record since the record keeps no
    question's words; prose for the reader and data for a machine (a
    page's passages as id, file, text); what is at stake first, the
    detail folded under "Exactly what you'd be sealing".
  - **The person's jobs, not the system's verbs.** List the few things the
    person comes to do (let an assistant work on these notes; what did it
    see this week; take that back) and count the steps each takes now. It
    asks whether a reply should be seen at all, not how it reads.
  - **Decisions, not screens.** Each card is a decision: show what the
    person needs to make it well (what leaves, to whom, for how long, and
    whether it can be undone) and nothing else. A grant's card says
    "until the session ends" but not what has been read so far.
  - **The model as the interface.** Most people won't open the seal page;
    they hear of it from their assistant. So a reply to a model is what it
    should say to the person: write each as that sentence. A waiting reply
    with a seal id fails at once.
  - **Dead ends, and getting out of them.** Every reply where the reader
    can't act next without knowing more (a bare `sealed`, a struck
    answer, `populated`), held by a test as `test_plain` holds refusals.
  - **Names at birth.** A scope, a grant or a note gets only a hash when
    it is made. A handle given then (the question, the folder, a note's
    first words), kept beside the record, and most of the display needs
    no translating.
  - **What the protocol already offers.** MCP has elicitation (a client
    asks the person natively) and resource subscriptions (a client is
    told something changed): a yes asked and settled in the assistant the
    person already uses, the page for review. Elicitation was left out
    because a hook can answer it, which is the right worry, so it needs
    care.
  - **Measure it, as Willow's studies do.** Freeze a few real tasks, have
    a few models and the person do them cold, count steps, dead ends and
    wrong turns, change one thing, run again: the only view that says
    whether a fix helped rather than read better.
  Claude's pairing: the translation layer with the model as the
  interface (it settles who each sentence is for, so the two lists become
  one), then measuring it.

### From the repositories beside it

- **From the repositories beside it (2026-11-25).** Asked of the boxes
  over the six repositories worked on beside this one and the MCP
  specification ([boxes/](../boxes/README.md)). Built that day: the seal
  page offered in the person's assistant (URL elicitation), a page's
  passages as data, and seventeen more assistants from codebase-memory-mcp's
  installer. The rest, each a lead with where it came from:
  - **The assistants left out of that table.** Kilo Code, Crush, OpenClaw,
    Pochi, Amp and Mistral Vibe write servers in shapes whose field for the
    environment isn't known (codebase-memory-mcp writes none, so its code
    can't say), and the door needs `WILLOW` there; Goose, Hermes and
    Continue keep YAML, which the standard library can't edit safely; TRAE,
    Roo Code, Sourcegraph Cody and Visual Studio have no fixed path. Each
    could be shown to paste once its environment field is confirmed.
  - **Prompt hooks for more of them.** codebase-memory-mcp installs hooks
    that add context for Qoder, Qwen Code, Devin, Factory Droid and GitLab
    Duo in Claude Code's shape (`hookSpecificOutput.additionalContext`),
    Kimi as plain text, Hermes as `{"context": …}` and Cline as
    `contextModification` (its `hook_augment.c`). `doors/hook.py --host`
    speaks three dialects now; the first five may need only the Claude
    one, each to be tried.
  - ~~**MCP 2026-07-28, the move to plan.**~~ The door speaks 2025-11-25 and
    older; the newest version makes the protocol stateless. No
    `initialize`: each request carries its version and the client's
    capabilities in `_meta`, and a server answers `server/discover`.
    Server-initiated requests (`sampling/createMessage`,
    `elicitation/create`) give way to multi round-trip requests: a result
    of `resultType: "input_required"` that the client answers and sends
    back. Every result carries `resultType`; list and read results carry
    `ttlMs` and `cacheScope`; `resources/subscribe` becomes
    `subscriptions/listen`; tasks move to an extension
    (`io.modelcontextprotocol/tasks`). The drafting through sampling and
    the pointing both ride on server-initiated requests, so both change
    shape. Not urgent: clients still speak the older versions.
    (`docs/specification/2026-07-28/changelog.mdx` in the spec.)
    **Done 2026-11-26**, beside the older versions, not in place of them
    ([doors.md](doors.md), "The protocol's two versions"): discover,
    `resultType`, caching hints, the new error codes, multi round-trip
    requests for sampling and the seal page (the state signed by a key of
    the process's own, bound to the request, half an hour, once), and
    `subscriptions/listen` for the tools. Not built: the tasks extension
    (below), `resourceSubscriptions` and `promptsListChanged` (nothing here
    sends either yet). Not yet tried with a real client that speaks
    2026-07-28.
    **Context (2026-11-26, from the boxes):** the spec pages are `basic/patterns/mrtr.mdx`
    (multi round-trip requests), `server/discover.mdx` and
    `basic/patterns/subscriptions.mdx` under `docs/specification/2026-07-28`;
    the door's code they would change is `doors/mcp.py:223` (initialize),
    `:289` (`Asker`, sampling) and `:328` (`Pointer`, the seal page).
  - ~~**Tell the client when the seal is made.**~~ **Done 2026-11-26:** on
    the next request after the person seals or declines what they were
    shown, the door sends it (`runtime.settled`, from the record's own
    rows). URL elicitation has
    `notifications/elicitation/complete` for when the out-of-band part is
    done. The runtime could send it when the person seals or declines
    what they were pointed at, so their assistant can say so; it needs a
    way to see the seal land while the door waits for the next request.
    **Context (2026-11-26, from the boxes):** the notification is
    `notifications/elicitation/complete`, optional, carrying the
    `elicitationId` (`docs/specification/2025-11-25/client/elicitation.mdx:398`);
    the runtime makes that id (`point_person`), so it can say which.
  - **The tasks extension and the task queue.** SEP-1686's tasks (durable
    requests, polled) and this project's `task_add`/`task_claim`/
    `task_done` answer different questions (a long call, a job the person
    said yes to); whether one should be spoken as the other is open.
  - **willow-mcp's patterns, to read before taking.** It needs Python 3.11
    and `cryptography`, so no code comes over as it is; only its docstrings
    were read. `gates_actions` gives the live HTML page and the terminal UI
    one tested answer for what each row does: a shape for the seal page's
    layout items (grants first, a count, the detail folded). Its
    `egress_authorization` binds an approval to one task id and the exact
    task text, single-use by the row's own state: close to step 3 of "my
    rig", and to a grant that can't be used twice. `build_lease` is
    time-boxed, where a grant here lasts "until the session ends".
  - ~~**codebase-memory-mcp's graph as a report.**~~ **Done 2026-11-26**
    as the `bring_in` kind `code-graph`, a source the record reads rather
    than a report. Willow's
    `codebase-memory` add-on mirrors its SQLite graph as passages (each
    function, its file and line, what it calls); for a person whose folder
    is code, a `report` of it, or a source of the record, would answer
    "what calls this" without a page of the code.
  - **The check, by test and not by file.** cpython splits one large test
    module into a package of files so its runner can run them in parallel
    (`Lib/test/test_io/__init__.py:3`); `tests/test_grant.py`, which bounds
    a part of `check.py`, could be split the same way. Its runner also
    kills a worker that has said nothing for a while
    (`Lib/test/libregrtest/run_workers.py`), which `check.py`'s parts don't.
    **Done 2026-11-26, the second half:** a part that runs past 600 s is
    stopped and fails the check, saying which files it was running and,
    from pytest's stack dump after 120 s on one test, the lines in this
    folder's own files where it was (`PART_SECONDS`, `STACK_SECONDS`).
    **Measured, and left: the first half.** In the last passing run's times
    the tests took 342 s in all, about 43 s a part of eight, and
    `test_grant` 35 s (then `test_share` 33, `test_guard` 26): no file
    bounds a part now, so splitting one buys little.
  - **A change past the noise.** pyperformance compares two runs with a
    two-tailed t-test at 95% (`doc/usage.rst:555`): the rule `model-drift`
    needs for "only a change past the rig's own noise counts", and the one
    a "measure it" study would use.

### The check

- The check, faster still: Willow's `test-impact` (only the tests a change
  can reach, first) and `ci-memo` are written around Willow's own layout
  and were not used; `slow-tests` reads the timing file the check now
  keeps. The largest test file (`tests/test_grant.py`) bounds a part:
  cutting by test, not by file, would even the parts further.
