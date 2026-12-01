# Beside this repo (carried in from two handoffs, 2026-11-26)

What the handoffs of 2026-11-21 and 2026-11-25 left open that this list
didn't hold. Most of it is Willow's or Die-Namic's work, with the Provider as
the door; every item is the owner's to decide or to ship.

Moved here from [OPEN.md](OPEN.md) on 2026-12-01, when that list was cut
down to what is open, and put in order under headings. The words are as
they were written, each with its date; it was one long page then, so
"above" and "below" may mean another section, or another of the pages
OPEN.md names.

## The forge, played at the table (ruled, not built)

**The forge played at the table, through the Provider's door** (the
owner's direction, 2026-11-21: "a yes in session, is a yes"). Three
pieces, each with its own job: Die-Namic's table (`box/play.py`) is how a
person walks in and types their own answer; the Provider is the door and
the yes; Willow's forge (`adapters/deps/forge`) offers a base set, then
what could come next, "until they've completed their goal".
- **Proposed, not started:** one script in the shape of `play.py` that
  walks a stack the way a night is played: each fork is "Your call" with
  its chances, the typed answer sealed or declined by the script, what
  could come next offered, ending at "That's our stack?" and one session
  seal. ~~**Open, the owner's:** where it lives, beside `play.py` in
  Die-Namic (the recommendation then) or inside the forge add-on.~~
  **Ruled 2026-11-26, by the owner:** in Die-Namic, beside `play.py`, as
  a script of its own (`box/stack_walk.py`) reusing the table's steps. It
  asks the forge card by its command line for the base set, each fork and
  what could come next, and the typed answer is sealed or declined as
  `play.py` does. Not built: it waits on Willow #402 and Die-Namic's repin.
- **What a decision is moved into the Forge engine (2026-11-26, the
  owner's word).** Not-now, several picks at one fork, blind forks and the
  confidence stated from them had been built in Willow's forge card; they
  are the engine's now (forge-play/Forge#60, released as forge-play
  0.13.0: `willow_record` and `forks`), and the card (forge 0.6.0, on
  Willow #402) calls them. What is about Willow stays in the card: the
  base set, what could come next, matching words to Willow's cards.
- **Parked:** one vocabulary for the six verdicts (yes, no, maybe,
  overwritten, changed mind, went a different direction), and how a later
  answer speaks to an earlier one. Read `docs/keeping.md`,
  `docs/sharing.md`, `docs/doors.md`, `docs/base-jarvis.md` and this list
  before proposing anything.

## Willow's `retire` branch (built, not committed)

**Built, not committed, on Willow's branch `retire`:** the `retire` add-on
(a sealed answer set aside only on the person's seal; the kernel still
serves it, so readers must ask `set_aside`); in the forge, `defaults.txt`
(todo, coming-up, duplicates, contradictions and people in every stack,
never a fork option), not-now as every fork's other way out, multi-pick
(`--choose WORD=A,B`) and `next`; and `ui/search-words.txt`. Only `next`'s
tests were run after its last change; mutants, real data and the guard
have not been run on any of it. It ships on the owner's word.

## Gaps written down then, not fixed

**Gaps written down then, not fixed:**
- no add-on builds the table of what follows what from session maps;
- `latent` was refused in three large parts for passing its 0.5 GiB limit;
- the flow mapper runs by hand;
- a sealed stack cannot grow: the kernel serves the first seal for its words;
- nothing honours a retirement yet;
- the forge fills each step's arguments from the add-on's contract test
  (sample files and ports); a step that needs something from the person
  should ask for it.

## Boxes that point rather than copy (not started)

**Boxes that point rather than copy** (Willow #399, `init --from` and
`gather --point`). A box can switch only when every step reads it through
the kernel: the 53 add-ons on `kernel.folder()` and the steps given
`--from STACK/pile/...` refuse a box with sources, and teaching them
`kernel.pile_of_box` is what makes more boxes switchable. Not started; it
needs the owner's word. Die-Namic's `boxes/*/rebuild.sh` still copy each
repository at its pinned commit.

## A small model's judging (a lead)

**A small model's judging, measured 2026-11-21** (the escalation
benchmark's own aggregate): models of 3B and up were right 87.5 to 100% of
the time judging one claim against one chunk that settles it, and
confident anyway 60 to 100% of the time when the chunk doesn't;
`qwen3:4b`, the model Willow's `model-sentence` asks by default, scored
20%. A lead for that card's default, the owner's to weigh.

## Settled: Willow's branches

~~**Willow branches left for the owner:** `addons/pile-store-sources` (5
commits) and `pools/run-memory` (32), never pushed: keep, push or drop;
`addons/words-later-set-aside` (on GitHub, "built and working, and refused
by the guard"), which one stack still needs for its `words-layers` step;
and the pushed `die-namic/engines`, which Willow's main holds all of:
delete or keep.~~ **Settled 2026-11-26, the owner's word:**
`die-namic/engines` deleted (main holds all its add-ons);
`pile-store-sources` dropped (superseded by `gather --point` and
`index-cache`); `pools/run-memory` pushed; `words-later-set-aside` kept
until `words-later` is wanted or not. The stack's `words-layers` step is
on Willow's main as `word-layers`.
