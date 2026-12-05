# The owner's to decide (changes to Willow), and the owner's own

Moved here from [OPEN.md](OPEN.md) on 2026-12-01, when that list was cut
down to what is open, and put in order under headings. The words are as
they were written, each with its date; it was one long page then, so
"above" and "below" may mean another section, or another of the pages
OPEN.md names.

## Open

- **The Forge on a box laid with `--from`.** #383 is fixed and closed
  (2026-12-05: of 209 add-ons run on a box, 208 read a box of two places
  and `instruction-files` asks for one folder). The Forge's `suggest` no
  longer crashes there, but refuses: "a step's command line names one
  folder; ask the Forge with a box laid on a pile". The boxes' stacks still
  hand those steps `--from {repo}`; `browse` checks an index against
  one folder only, as the hook did; `unpinned` says a repository with a
  `pyproject.toml` has neither `package.json` nor `requirements.txt`; and
  the forge misses `git-history` for "commit history" (a line for
  `ui/search-words.txt`).
- **A "nothing hosted" check.** Run the base assistant
  ([base-jarvis.md](base-jarvis.md)) with the network off and only a model
  on this machine, and write down what works and what breaks: the kernel,
  the seal page, the person's door and `local-model` should all hold; the
  MCP door needs a client, and the voice loop is half ideas. The answer to
  "what if hosted models get dear or go", as a test rather than a claim.
- What Kartikeya's scan of a job missed (written up above).

## Done, or settled since

- An early exit in the kernel's date reader: `on-this-day`, `coming-up`
  and `people` still take 16 to 22 seconds on the real folder there.
  **Note (2026-11-26):** done, on Willow's main since #401 (`77a99403`,
  vectors `e3c98033`), and the pin is on it (`e118af87`): `newest`
  jumps to the next digit or web address, 34.6 s to 3.8 s over cpython's
  710,290 passages with every date the same, and `stem` keeps what it
  worked out. Not yet measured on the real folder.
- ~~Quoted speech in the `todo` report.~~ Done, above.
- ~~The privacy filter reading a run of four-digit numbers as a card.~~
  Done, above.
- **Also in #402** (2026-11-26, merged and in the pin): `hook-guard` 0.2.2
  read a word that starts with a tilde naming no user, with a glob
  character in it, by asking for a home that isn't there, crashed, and so
  refused the command; such a word is read as written now. `hook-guard` and
  `hook-leaks` read Cursor's calls. Willow's test timings were refreshed, a
  week stale, which had let `strip` run past its 900 s on main.
- **The seal by a key pair** (the owner's ruling, 2026-11-26): Willow's
  `docs/design/key-pair.md` on branch `kernel/key-pair`, not built. Account
  A alone breaks every question, since `sealed()` reads the key to check
  each seal; with a key pair, the public half checks and the private half
  stays with the keyholder. Old seals sit as sealed, vouched for by one
  `rekey` row, and until it `seal` signs beside them.
  **Since (2026-11-28):** stage 1 is built and on Willow's main, and the
  pin is on it; [open-key.md](open-key.md), section 4.
- ~~**#91's fix, to main.**~~ Done 2026-11-21: willow-memory/Willow#387
  merged `hook-guard` 0.2.0, whose `seal` rule refuses a command that runs
  the kernel's `seal` or `decline` (any kernel, any port, any box). The pin
  is on `0c07be1`, and `tests/test_guard.py` holds it through the guard
  door. A script the model writes to get round it still gets through: keep
  the key where the account the assistant runs as can't read it.
- ~~**#90, a search of the key's folder.**~~ Fixed (`6310940`, `hook-guard`
  0.2.1), on Willow's main and in the pin (`e118af87`):
  a Grep over the key's folder or one above it, and a recursive Glob there
  that could name the key, are refused; a search whose own filter leaves
  the key out is let by. Its shell twin is fixed beside it (`ce79466`): a
  glob the shell expands to the key (`cat` of a star in its folder) and a
  recursive read of its folder or one above it (`grep -r`, `rg`, `cp -r`,
  `rsync -a`, `zip -r`, `tar` making an archive). The Provider's guard,
  hook and session tests pass on it.
- ~~**The same Willow branch's other two.**~~ Done in #387 with it:
  `gh-json` 0.2.0, and the contract test that holds every add-on to
  "refuse or read" on a box of sources (#383, 37 strict xfails to fix).
- ~~**`starter.py copy` names `init --words`.**~~ Fixed (`9ee4693`,
  `starter-words` 0.1.1), on Willow's main: the copy names `kernel.py words` for a record already made, beside
  `init --words` for a new one.
- ~~**Willow's branch `ccr-8607467b-iah1ml`, to main** (2026-11-25):~~
  `index-cache --from @LIST` and `--box`, a check that reads again only
  the files whose details on disk moved, and claude-code's hook answering
  a box laid from several places from its index; since then scan reading
  only what a question needs, the kernel's faster reads, the hook's
  `--keep`, `rss-out`'s refusal and the new `seals-waiting`. **Merged
  2026-11-26** as willow-memory/Willow#401; the pin is on that commit of
  main, `e118af87`.
- ~~**The kernel's `listed()` is quadratic**~~: it looked back along the
  list for each line, which on a list of 5,000 files was most of a check's
  time. Fixed by a set (`77a99403`, in #401), with the date reader above.

## The owner's own

Name socratic-fork as a folder; an `ask-here` file to turn the dialog on;
a `deny.txt` for `hook-shell`; a copy of `share.id` kept somewhere safe.

**Done since.** Willow's commits are pushed: willow-memory/Willow#380 (the game-box flake,
`removed`'s mutants, `strip` showing why, `privacy`'s codes, `hook-guard`'s
find, git, tar and unzip, `hook-feedback`'s words list, `session-seal
--with`, the UI's words example) merged on 2026-11-20 as 6714ea5, and the
pin is on that commit of main. Its one red was `strip (3.14)` timing out
on shard 3, whose `test_cores.py` the timings file prices at 35 s against
139 s; `times.py write --run latest` refreshes it, and needs gh. A kernel
command to give a record its words list after it is made is the owner's,
under way. It landed on 2026-11-21 as willow-memory/Willow#386
(`abf3b0b`): `words --box DIR --words FILE` in `kernel.py` and all five
ports, held by `vectors/compare.py`'s session, `box-health` and
`record-history` reading its row, and `known-gaps`' freeze 17. The pin is
on that commit, and `set_up.py`'s "your words: none" prints the two lines
that give a record the starter list.
