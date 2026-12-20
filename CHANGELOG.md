# Changelog

## Unreleased

- **No session can ask as another** (2026-12-11): the hook doors believe the `session_id` they are sent, and a model's shell could send one. A session never let in could read a granted session's id off the shelf, run `doors/hook.py` naming it, and be given the passages that session's grant allows. Now a model is told only "this session" or "another session" on the shelf, on a claimed task and when a task is taken, never the id (the person's own view keeps it); and the guard blocks a model's shell running `doors/hook.py`, `doors/session.py` or `doors/guard.py`, which the host runs itself. The guard is a test of words, so a script a model writes that imports the runtime still gets through: the Kart shell is what closes that. `tests/test_forged_hook.py` holds both.
- **On Willow main again, and the Provider reads what `share` says now** (2026-12-08): the pin moves to Willow `ae127dc`, where #448, #449 and #450 merged. #450 made `share` print whether a package holds (`holds`, `holds, but not for you`, `does not hold: broken`) where it printed `good`, `not-for-you` and `broken`, and the Provider read the printed word: a package that held would have come in as `broken`, and none would have been kept as received. It reads both, and takes each back to the verdict the record keeps.
The first cut, built one piece at a time on 2026-11-17, each with its tests.

- **The pin holds what its add-ons reach** (2026-12-08): `coming-up`
  loads `renewals` by path, and the pin didn't name it, so its files
  weren't held to their hashes, and a copy of the pinned files alone (a
  bundle, as ratatosk's rat now makes) would have failed. `renewals` is
  pinned at the same Willow commit, and `repin` refuses a pin missing an
  add-on a pinned one reaches, naming it to `--add`; a test holds the pin
  to it. osier's `willow_pin.py`, the same file, has the same change.
- **A party outside the organisation is said to be** (2026-12-08). osier's
  registry binds a supplier or a bank `--outside`, and its names file says
  so; the runtime kept only name, row, ended, how and why, so a supplier's
  package read as staff's. A layer's `registered` and the received line
  now say "Birchwood, outside (supplier), by Acme's registry (row 4)", as
  osier's `who` does.
- **Sign, with what it does on the button** (2026-12-08). The person's yes
  is "Sign" everywhere they press it, with what it does after the colon:
  "Sign: share this page", "Sign: let this session read", "Sign: from now
  on", and an answer's own file, "Sign: writes notes/frost.md". When that
  file holds one they signed before, the button says "Sign: replaces
  notes/frost.md" and the line above it says so: a toy-store trial's
  correction read "Allowing writes it to decisions/van.md", the same words
  as the false decision it replaced. Seal stays the kernel's word, for what
  happens on the record; the desktop dialog's yes is "Sign: let this
  session read".
- **A decline can be sent back with a note** (2026-12-08). Every decline
  was final with no way to say why (osier's toy-store trial, finding 31).
  The seal page's Decline takes a note if the person likes: the decline is
  still the kernel's own, proved with their key and final, and the note is
  kept beside the record (`sent_back.json`, the newest fifty), never on it.
  The next reply to a model that hands something in (propose, answer,
  draft, capture, task_add, share_propose) carries it once, withheld as
  anything a model is given, and says the thing stays declined; the sent
  log names it by its seal, never its words. A seal page offered in the
  assistant says it with its outcome. No tool was added: the list of tools
  is held under its size. `send_back` is the person's verb alone.
- **The grant says what you did in the dialog** (2026-12-07). Where the
  desktop dialog is on (`ask-here`), the grant tool reads the kernel's
  record for up to 90 seconds after starting it and answers "sealed just
  now" or "declined", instead of "waiting" while you were still clicking.
  A grant you settle after that is told to its own session once, at its
  next prompt, by its id and the time, never a box's name or a file's
  words. A declined grant asked again says declined rather than being
  refused. Only the record is read: never the dialog, its answer or the
  helper's socket, and nothing new seals.
- **The dialog comes up sooner, and the seal lands sooner after the
  click** (2026-12-07). The grant starts the dialog straight after
  proposing, judging "settled before" from the record's own seal and
  decline rows instead of the kernel's whole `out`; `seal_prompt.py` reads
  the proposal's own file to word the dialog and asks the kernel what
  waits while the dialog is on screen, so the click is carried out without
  that wait. The record's seal and decline rows are read once and then
  only what was added since.
- **Willow with no file names on its record, and its box pinned**
  (2026-12-06). The pin moves to a Willow whose bite rows keep a marked
  place, never a file's name (Willow #424), and whose record pins the key
  and folders a box was made with, so settings pointed at another key or
  folder are refused (Willow #436). The seal page names the files a
  model's sentence was said of from what was kept beside the box when its
  page was proposed, and from a bite row's own `where` on a record made
  before.
- **What an assistant wrote up is read on Home.** A shelf item named `.md`
  is shown on the seal page as a page (headings, lists, bold, code, every
  character escaped first, no link ever made) instead of raw text, still
  said to be the assistant's words and not your files. Home gains a card
  under what waits on you, "Your assistant wrote up garden: *title*" with
  when and which session, three projects at most, newest first, and no card
  while there is none. A new prompt, `write_up`, asks a session in plain
  words for a page of its own work, grouped and ranked, each item naming
  where the whole of it is, put on the project's shelf; it reads none of
  your files, so it needs no grant. No new verb, no seal, no new route.
- **A box laid inside the folder it reads is refused** (2026-12-06). The
  kernel serves every file under a folder a box reads as the person's own
  passage, so the runtime's folder (`BOX.runtime/`) inside one would give a
  model's own notes back cited as theirs. Every door's call, and `set_up.py`,
  now refuse a box (or its runtime folder) inside its pile or any source,
  say why, and say to lay the box beside the folder. A box under a hidden
  folder there (`~/notes/.willow/box`) is refused too, as Willow's kernel
  refuses it (willow-memory/Willow#443): the walk skipping a hidden folder
  is no promise that what is kept there is never read.
- **Since you last looked** (2026-12-06). A card on Home goes over every
  box listed in `boxes.txt` and says, one line each, only the boxes where
  something happened: files new, changed or gone in the folders it reads
  (by size and time, never a file's words), what waits on your seal there,
  dates in the next two weeks and lines marked to do, and how long since
  its stack ran. **I've looked** keeps where things stand, in `since.json`
  beside your record, so next time says only what came after. Nothing is
  written in any box, and no model is asked; a model's door has no verb
  for it (`since`, `since_seen` are the person's). The boxes are read side
  by side, and a box's reports are read again only when its files changed
  or a day has passed (`since-reports.json`): on eight real boxes, 26.5 s
  before, 11.9 s the first look of a day, 0.5 s after.
- **A narrator's words kept from models stay kept** (2026-12-05). A grant
  in Willow's consent-register may keep a narrator's words from the cloud
  or from every model (`--not-to`); osier keeps which of a box's files
  beside it, in `held-from.json`. Whatever asks the Provider is an
  assistant, perhaps a cloud model's, so every file listed there is taken
  out of what a bite serves it, and counted (`kept_from_models`), so a
  model's propose can't cite it either. A list that can't be read keeps
  every narrator's file. The person's own page still shows their files.
- **A Provider that hangs is started again.** `keep_up.py` watches a
  Provider that owes an answer: the runtime marks each step of real work,
  and the Provider and its programs use CPU. When neither moves for 10
  minutes, it is stopped with everything it started, what it owed is
  answered in plain words, and the next request starts a new one. A
  Provider waiting on your assistant or on you isn't watched until that
  is answered.
- **Who sent you a package, by your organisation's registry.** Where
  osier set the Provider up, a package from a key you never named says
  whose it is by your organisation's signed registry ("Ines, by Acme's
  registry (row 1)"), through the sender's key rotations, and says a
  revoked key is revoked, and why. osier checks the registry and keeps
  what it found beside your record; the Provider reads it, and says when
  the registry has grown since it was checked.
- **`check.py` names itself by `pyproject.toml`,** so the same file is
  osier's check too, copied unchanged, as `willow_pin.py` is.
- **A passage says which of your words it doesn't hold.** On your own
  question, a passage the kernel served without every word you asked
  says so beside where it is from: "doesn’t hold “party”". The kernel
  serves a passage holding half your words, which on a broad folder is
  often the ordinary half, so you see a near miss for what it is before
  you rely on it or seal it. osier's `ask` already said this; it comes by
  Willow's `why-not`, handed the bite you already have, so it costs
  milliseconds. Nothing served changes. The pin moves to Willow ed843fb1
  (#419, merged 2026-12-05), with `why-not --served`/`--bite` and the
  `old_key` guards.
- **Every reader your Willow has, with no list kept here.** What you can
  bring in is now read from Willow's own add-ons, as osier does it: each
  one in the pin that says it reads, stays on your machine and gives a
  `mirror` command. The same fifteen as before; one more added to the pin
  can be brought in with at once, and the options it takes come from its
  own card. `code-graph` still works, and what was brought in under it
  stays where it was; `codebase-memory` is its name now.
- **The Provider comes back by itself.** Your assistant now starts
  `keep_up.py`, which keeps the line to it open and starts the Provider
  again behind it when it stops: the request it was answering is told so,
  and the next one has a fresh Provider, already opened as your session
  was. After a repin or a pull, the next request gets one on the new
  code, so a session no longer refuses everything on a pin it no longer
  has. If it stops three times in a minute it rests and says so. No more
  `/mcp` for those. The door itself no longer stops on a request whose
  `params` aren't an object: it says so and goes on.
- **Your files, and a desk to bring them onto.** "Your files" on the page
  browses your home folder. Bring in a file, a folder or a box and it sits
  on your desk on Home, by where it lives, nothing copied. A file opens in
  the page to change and save. A folder or a box can be asked (a box as
  your record answers it, a folder searched by code, each line opening its
  file), looked inside, or worked on together with a session in its own
  project room. A file can be asked of your own model on this machine,
  while the line is open, and what it says is marked as its own. Put
  away takes a thing off the desk and leaves it untouched. No model can
  list, bring in, open or ask any of it.
- **Where an answer comes from, in words, and the file opened right there.**
  Each passage on your page says what it is from: the project, the file's
  own title, the heading it sits under and when the file last changed,
  rather than only a path and a line. Click it and the file opens on the
  page at that line. Where your box points at the file itself, you can
  change it and Save (or Ctrl+S): it is written where it lives, and never
  over a file that changed since you opened it. A copy opens to read only.
  No model can open or save a file.
- **Your local models only while you're here.** The line to the models on
  this machine opens with your lookups and closes with them: Ollama runs at
  its own address while a session or your page keeps them ready, and is
  stopped 30 minutes after the last lookup, or at Stop on Home. While it is
  closed nothing on this machine can ask a local model, and the Provider
  says so plainly. It takes Ollama's own service being turned off; until
  then the line stays shut and says why. Its models are your own, in your home
  folder, so pulling one works while it is open.
- **Your lookups kept ready.** A session starting, or your page opening,
  starts one process for your box that keeps your record checked (Willow's
  bite-serve), so a lookup doesn't read the whole record again: 0.61 s a
  lookup before, 0.44 s now, on a busy machine. It answers exactly as
  before, the same row on your record, and only for that box. Home shows it
  under "Kept ready on this machine" with Stop; it stops by itself after 30
  minutes with nobody asking. No model can start, see or stop it.
- **A lookup checks your record once, not twice.** The runtime now runs on
  a Willow whose kernel, after reading the record, adds its row by checking
  only what's new (Willow #415), with pile-serve's faster search beside it
  (#414). On a large record a lookup took 1.02 s and now takes 0.79 s, and
  a prompt you let a session in on makes two. The same Willow reads a
  record kept in several places for every report, the timeline and the
  backup (#383), so none of them is refused there any more; if one ever
  is, it is still said in plain words.
- **The hook does the looking.** At every prompt, a session you let in is
  given what your files hold on it, withheld and framed as data, as the
  `context` tool gives it, so it has looked before it asks you anything,
  rather than being told to go and look. It is the lookup the hook already
  made at every prompt, with your yes checked: on a large record 1.46 s a
  prompt before, 1.82 s now. A session still waiting on your yes writes
  nothing on your record at a prompt.
  Willow's pile-serve was measured for it and left out: kept in the
  background over that record it took 14 s a question (its pile-rank,
  0.5 s, found none of the same passages).
- **Your box names stay on your machine.** A model that asks for a box
  that isn't yours is now refused without being told the names of yours.
  They say something of your life, and the model may not
  be on your machine; the door can't tell, so it doesn't guess. An empty
  `model-here` file beside your record says the model is here, and only
  then the refusal names them, for a small local model that needs them.
- **A card put over the ask box stays on top of it,** and a card dragged
  and held still before it is let go is put down there, not flicked away.
- **Ask beside each other.** Drop what you asked on one of your boxes, a
  box on what you asked, or one box on another, and one question is asked
  of each: your files and each box its own column, by file and line, and a
  place that holds nothing says so, `Nothing here · 0`. Two boxes with no
  question yet come out with a box to ask them; drop another box on the
  card for another column, up to four. By code alone: no model is asked
  and nothing is sent. Without the script it is `/beside?q=…&b=@&b=work`.
- **What has left lately names the box** an assistant asked for or read.
- **An assistant asks for a box of yours, the way it asks for a folder.**
  `grant` with `box` (`work`, `work/clients`) asks for one of the boxes
  you listed; your seal lets that session read that box alone, with
  `context` and the same `box`, until the session ends or you stop it.
  The card says "your box work", the box lights up on Home while it is
  read, and Who can read lists it by name. The ladder counts your yeses
  per box: the third offers Allow from now on for that box, which asks
  again when the stacks beside it change. A name that isn't one of yours
  is refused with the names that are.
- **Your boxes come first, as a graph.** List the boxes you set up to
  work from in `boxes.txt` beside your record, one a line, and Home puts
  them round Willow ahead of the folders an assistant asked from: each
  weighted by how much it holds, a project's parts hanging off it on
  lines of their own. They drift slowly round her, held by springs and
  making room for each other; drag one and it stays where you put it,
  drop it on Willow for its card, Go in for each box, its folders, its
  stacks and what waits there. The room's sky is drawn in light lines:
  orbits at several tilts, an edge to each box, a scatter of points.
  Without the script, each box is a link. Nothing drifts where motion is
  turned down.
- **A demo person to try it on.** `python demo.py --to DIR` makes one of
  Willow's demo people (Teodora, a bookkeeper) in DIR, with her files,
  her record and her seven boxes, sealed with a throwaway key, so the
  page can be tried without your own files in it.
- **It asks less once you keep saying yes.** The third time you allow a
  session in the same project, and every third time after, its card also
  offers **Allow from now on**. One click (and your word, where your key
  is kept apart) allows this session and every later one there, without
  asking you again. Who can read your files lists it, and Stop ends it for
  every session. It also ends by itself when the stack beside your box
  changes. A decline is never counted. Willow's ladder (asked once,
  answered; twice, noticed; three times, offered), on your yeses.
- **A project comes out as a card first.** Click a project on the orbit, or
  drag it onto Willow, and a small card says where it stands; pull it apart
  to work in it there, or Go in for its own room.
- **A project is a room to work in.** Go in to a project and it
  opens: whether your assistant can read your files there (Stop) or asks to
  (Allow), its to-do list, where you add something for your assistant to do
  (it waits for your Allow) and drop what is no longer wanted, and what
  your assistant left on its shelf. The room also shows what is coming up
  and what your files mark to do, made by code from them, unasked; who
  can read your files and what left start at the edge.
- **Home opens as mockup 10's room.** Willow at the centre with her ring,
  your projects on the orbit, and the page's cards out in the air round
  her, small until pulled apart: drag one, flick one you only read to the
  edge, double-click to open it. Three sizes, Room, List and Strip (1, 2,
  3). A card that waits on you shows only Allow and Not now until opened;
  Decline is inside. The list is what a phone gets, and the page without
  its script.
- **Home is a workspace.** Your projects sit round the ring, each lit
  while an assistant can read your files there. Under the ring, Ask your
  files answers your own question by code, each passage by file and line,
  with no model asked; it leaves what a model's door last read as it was.
  Allow, Decline and Not now are answered where you click, answers stay as
  cards in the air, a card you only read can be set aside to the edge, and
  the page looks again by itself when something changes. Keys: `/`, `1`,
  `2`, `3`. The page now runs one script, its own file: the CSP allows no
  other, none inline and no eval, and every page still works without it.
  After Allow it says only that it was allowed, not where the kernel wrote
  it.
- **The seal page opens on Home.** First, whether anything needs you: a
  ring that is calm when nothing does and full when something waits, then
  each thing that waits with its buttons. Then who can read your files
  now, each session you let in by its folder, with Stop; and the last few
  things that left, newest first. The other six pages moved under a
  Workshop link, and a Strip link gives one line for a small window. A
  grant you declined is now said to be declined, never open, here and on
  How things stand. The first step of taking Willow's workspace mockups to
  an everyday person; still no script on the page. The buttons say
  Allow ("Allow: share this page", "Allow for this session"), here and in
  the desktop dialog, and the line above each says what allowing does;
  what they do is the same seal, with your key.
- **What left under a grant says where it came from, at your own time.**
  A page given to a session you let in was logged with no passages, so
  What you've shared said "the page you sealed:" and then nothing. It now
  names each passage by file and line, says it went under the yes you gave
  that session, and a session's asking reads as asking, not "grant:
  waiting". Times on the page are this machine's, not UTC. Lines logged
  before this say their places weren't kept.
- **The open list says only what is open.** `docs/OPEN.md` had grown to
  1,800 lines of what was asked, built and left, in the order it happened.
  It is now a page of what is left (owed, for the owner at the keys, theirs
  to decide, could do, designed and not built, known and not held), each
  line naming where its detail is. The rest moved word for word to six
  pages beside it (`docs/open-*.md`). The key in an account of its own is
  in use on a real record since 2026-12-01, and the list says so.
- **With your key in an account of its own, you seal as you did, on your
  word.** `seal_helper.py` runs as the account that holds your key and
  seals or declines only when it hears your word, which your seal page asks
  for in your desktop's own passphrase dialog at each seal. So the page,
  its launcher and the desktop dialog work from your own account again,
  and an assistant running as you, which can reach the helper, has no word
  to give it. The helper runs from a copy of this code that only an
  administrator writes. Setup's steps install it and ask you to choose the
  word. It knows your word, not you: a program that showed you a false
  dialog could catch it. Not yet run as two real accounts.
- **Your key in an account of its own, in one go, with a way back; and
  your record held to its key.** `sudo python set_up.py --box BOX
  --keyholder NAME --do-it` runs the steps `--keyholder NAME` prints, with
  your password once. The public half of your key is now also written down
  under `/etc/model-context-provider/`, where only an administrator
  writes, and every door refuses your record while its settings name
  another key: an assistant running as you can no longer swap in a key of
  its own there. Setup says whether the two agree. `--keyholder-back`
  prints the lines that undo it all (with sudo and `--do-it`, runs them).
  Linux only, and not yet run as an administrator on a real machine.
- **Your key in an account of its own: the lines, and a box two accounts
  can share.** `python set_up.py --box BOX --keyholder NAME` prints what to
  run, in order, on Linux, and runs none of it: an account with no sign-in,
  the kernel's own `pair` run as that account so the private half is never
  a file of yours, `rekey`, and the seal page started as the keyholder.
  After it an assistant running as you can't read the key whatever it
  runs, and questions go on as they did. A record whose folder keeps its
  group (setgid) is written for that group by every door. Setup says who
  can change your record's settings. Not yet run on a real machine.
- **A page for what your assistant's shell never has.** `hide.txt` was a
  file to edit by hand. Now `provider hide` lists it, `provider hide
  add=PATH` and `remove=PATH` change it, and the seal page has a page for
  it with a button for each path and a box to add one. `provider hooks`
  shows the list beside the two hooks that use it. The whole machine and
  your whole home are refused. The list is yours alone: no door that faces
  a model reads or writes it.
- **The pin moves to a Willow whose kernel can seal by a key pair, and
  both secrets are kept out of reach while there are two.** After the
  kernel's `pair`, a box names its new private half as `key` and the secret
  from before as `old_key`, until `rekey`. Everything here that knew where
  the key is now knows both: neither is named as a skill, `hide-shell` and
  `kart-shell` take both away, `--write managed` refuses both, setup says
  who can read either, and a backup is refused beside either. A box that
  isn't paired is as it was. Pairing is the kernel's own command, the
  person's; nothing here does it.
- **A session hears when what waits on your seal has changed.** It was told
  the count once, at its start, and went on saying "2 things waiting" after
  you had sealed both (seen 2026-11-28). Now each prompt counts again and
  says so only where the count differs from what that session was last
  told, with no claim, words or place, as before. Kept in
  `BOX.runtime/holds-told.json`, a count a session, dropped at its end.
- **hide-shell: a hidden file inside a hidden folder no longer shows its
  name.** Run live on 2026-11-28, the emptied folder still held the path to
  the key as an empty file, because the key was covered a second time. What
  is inside a folder already gone is now left to that folder.
- **hide-shell: the box gone from an assistant's shell, and nothing else
  changed.** `kart-shell` contains a command (no network, home read-only,
  a new /tmp), which is right for work you don't trust and too much to live
  in: no `git push`, no `pip`, output only at the end. `hide-shell` is the
  light one. Each allowed shell command runs through `doors/hide.py` and
  bubblewrap as it would have run, with your box, its key, `BOX.runtime` and
  what `hide.txt` names not there. Off unless you turn it on, until it has
  been lived in. It hides by where a file is; it is not a wall against a
  command that asks another program for the file.

- **kart-shell hides where a home keeps keys.** Turned on in a real
  session, the sandbox hid the Provider's key and nothing else: `~/.ssh`,
  `gh`'s sign-in and a vault of other keys could be read inside. Now a
  command there never has the usual places (`SHELL_HIDDEN`: ssh, gnupg,
  keyrings, netrc, git, gh, the clouds', the package tools' and the
  assistants' sign-ins), nor any path you put in `hide.txt` beside your
  record. With Willow's kart 0.1.5, a write outside the project is refused:
  before, `touch ~/x` succeeded and the file was gone with the command.

- **kart-shell: an assistant's shell commands, run in Kart's sandbox.** A
  hook that is off unless you turn it on. With it on, each shell command the
  guards allowed is handed back to the host as the same command through
  `doors/shell.py`, which runs it by Willow's `kart shell`: the project
  writable, home read-only, no network, and the box, its key, `BOX.runtime`
  and this checkout never mounted. It needs a pinned Willow whose kart has
  `shell`; until then the door says nothing ran.

- **Cursor gets the guard door.** Cursor's `preToolUse`,
  `beforeShellExecution` and `beforeReadFile` are read as the calls they are
  and held to the same rules, failing closed; `--write cursor` writes them,
  and `--write cursor-managed` writes them for Cursor's administrator's file
  with the `sudo` line. In Cursor the guard holds by words: it has no sandbox
  rule that refuses one path.

- **A check that hangs ends.** A part of the tests that runs past ten
  minutes is stopped and fails the check, saying which files it was
  running and where in them it was, from a stack dump of any one test that
  passes two minutes. Before, a test that waited on a line that never came
  held the check forever.

- **Which hooks run is yours to switch.** `provider hooks` lists the hooks
  around what your assistant does, each with what it is for; `off=` and
  `on=` turn one off or on, kept in `hooks.txt` beside your record. The
  guard of your key and record is always on, and no model has the switch.
  A hook turned off writes nothing on the record: on a busy day,
  `hook-read-first` alone wrote 371 of 879 rows. The seal page has a page
  for it, "What runs around your assistant", a card and a button a hook.

- **A long report comes in parts.** A session you let in was refused a
  report over 20,000 characters whole (`minutes`, on a real folder). It is
  now given whole lines up to that, and asks for the next part with
  `after`, told nothing of the rest. `context` tells a model to use
  `report todo` for what is left to do.

- **A model on another machine of yours: tunnel it.** `set_up.py --model`
  still refuses an address off this machine, and now says how instead: an
  SSH tunnel on a port nothing here uses, that says so if it can't open,
  to a host key you've checked. The README says why, and what it doesn't
  prove (which weights the rig serves).

- **MCP 2026-07-28, beside the older versions.** The door answers a
  request whose `_meta` names 2026-07-28 statelessly: `server/discover`,
  `resultType` and the server named in every reply, caching hints that keep
  nothing, `-32022` for a version it doesn't speak and `-32602` for a
  resource not found. A sentence from the client's model and the seal page
  shown to you go out in the reply and come back on a retry (multi
  round-trip requests), carried by a state signed with this process's own
  key, bound to the request, good for half an hour and once. A retry after
  the seal page never runs the request again, and says whether you've
  sealed it since. `subscriptions/listen` hears when the tools change. A
  client that opens with `initialize` is spoken to as before.

- **The seal page, laid out for a phone.** A page to share reads as it
  reads: each file a small heading, each passage a quote with its line under
  it, where it showed the page's own markup; the page that leaves is the
  same. What waits comes most at stake first (a session asking to read your
  files, then what would leave, then what is only kept), under a line that
  counts it by kind. Each card has one plain line above its buttons; the
  rest of what it said is folded into "Exactly what you'd be sealing".
  Nothing changes what a seal does.
- **Asking what waits no longer writes on the record.** The runtime asked
  `kernel.py out`, which appends a row each time: 595 in one run of the
  tests, and most of a busy record's rows. It asks Willow's new
  `seals-waiting`, which says the same and appends nothing. The pin moves
  to Willow `12ea88df`, which also has `rss-out` refusing a feed written
  inside the record's folder.

- **Your assistant hears when you've sealed.** After your seal page was
  offered in your assistant, sealing or declining it there is told to the
  assistant on its next request (MCP's `notifications/elicitation/complete`).

- **The boxes, one project a repository.** `boxes/lay.py` lays each
  repository as Willow's `projects` and `handover` read a project: its box,
  its stacks and the runs of them in one folder. `handover` then says
  where each repository's stacks stand, with nothing built for it.

- **Eight more things to bring in.** `bring_in` takes `mastodon`,
  `goodreads`, `karakeep`, `opml`, `takeout`, `bookmarks`, `zotero` and
  `code-graph` (codebase-memory-mcp's graph: each function, its file and
  line, what it calls), each Willow's card for it, pinned.

- **The seal page in the person's words.** A session's card says what was
  done as questions asked of their files and how many found something,
  things handed in, sealed and declined, not as the kernel's rows
  (`4 × bite: served`); a model's sentence says which files the page it
  was said of came from; a note is headed "A note to keep"; and the page
  says how many things wait.

- **Two rough edges off the model's tools.** A report is named in any
  case (`Todo` is `todo`), and a timeline with nothing in the days asked
  for makes no file and names none, where it wrote the whole timeline and
  named it.

- **A model is told what to do next, not only when it is refused.** A
  struck sentence says what failed and names the passage, on its page but
  not cited, that holds each word it added; a reply that waits says on
  whom and where; a bare `populated` names the two ways on (`grant`, or
  `page`'s `propose`). The words added carry nothing of the files.

- **The tests' box is made once a run.** Each test made a box with the
  kernel's init, 624 a run. The box is now made once a test process, at a
  fixed place, and put back as it was made before each test, at the same
  path: a box's record names its folder by its path, so it is never moved.
  What the runtime keeps in memory for a box starts empty each test.
  `check.py` 71 s to 64 s; the whole suite passes in reverse order too.

- **A question is one program.** The runtime ran index-cache and then the
  hook's bite, two programs a question; Willow's hook now takes `--keep`
  and brings the index current itself, checking it once. A question on
  cpython's box 0.68 s to 0.46 s, on willow-mcp's 0.25 s to 0.16 s, each
  past the noise; `check.py` 81 s to 71 s. The pin moves to Willow
  `9db2472a`.

- **Willow's commands start faster, and its kernel reads faster.** The
  runtime runs each Willow command as `python SCRIPT` would, but loads the
  script by the loader that keeps its compiled code (`runtime.LAUNCH`),
  where Python compiled it from source every time: about 60 ms to 45 ms a
  command, `check.py` 88 s to 81 s, a question on willow-mcp's box 0.29 s
  to 0.25 s (past the noise). The pin moves to Willow `e3c98033`, whose
  kernel reads the same dates, plain forms and lists faster: cpython's
  index is built in 28 s where it took 66, byte for byte the same, and the
  kernel's vectors made again under Python 3.14 change in nothing but the
  kernel's hash.

- **A question in a fraction of the time.** On the box over cpython's
  source a question through the runtime took 5.63 s ± 0.11 and takes
  0.68 s ± 0.03 (8.3x); on willow-mcp's, 0.96 s to 0.29 s (3.4x), each a
  real difference by pyperformance's t-test, five runs after a warm-up. The
  pin moves to Willow `da6136cc`, whose scan reads only the passages and
  words a question needs (an offsets file beside the index, each word found
  by a search of the sorted word list) where it read all 390 MB of
  cpython's index, and whose index-cache walks files as strings. `bench.py`
  is the measure: `run` times a question, `compare` says whether two
  timings differ past the noise, with pyperformance's own t-test.

- **Seventeen more assistants.** `hosts.py` takes the MCP door to Amazon Q,
  Antigravity, Augment, Cline (and its editor extension), CodeBuddy, Devin,
  Factory Droid, GitLab Duo, IBM Bob, Junie, Kimi, Kiro, OpenHands, Qoder,
  Qwen Code, Rovo Dev and Tabnine, each where codebase-memory-mcp's
  installer writes it and in its shape. `--write all` writes one only where
  its folder already is, as that installer only installs what it finds.

- **Your seal page, in your own assistant.** When a model asks for
  something that waits on your seal and your assistant can show a link
  (MCP's URL elicitation, protocol 2025-11-25, now spoken), the runtime has
  the MCP door ask it to show you your seal page: what waits, and the
  page's address. Only while the page runs; it leaves its port beside the
  record, never its secret, so the address lets in only your own browser
  and nothing is sealed by it. What you answered comes back as `pointed`
  and goes on the sent log.
- **A page given comes as data too.** Beside `page`, `passages` holds each
  passage's id, file and text as the page has them, withheld, so a model
  cites without taking the markup apart; a session let in gets each by
  where it is, never the kernel's id (the hash of its text before
  withholding). `context` and `page` carry an `outputSchema` saying so.

- **A box laid from several places is answered from an index.** A box
  that reads its files where they are kept (`kernel.py init --from`, a
  folder or a list) has no pile folder, so the runtime kept no index for it
  and every question read every file again: twelve seconds on willow-mcp,
  ninety on cpython. `runtime.index()` now asks Willow's `index-cache
  --box`, which indexes everything the box reads, named as the kernel names
  its passages, and the hook answers from it as the kernel's bite would. A
  box with only a pile keeps the index it had. A check reads again only
  the files whose details on disk moved, so on cpython's 9,425 files it
  takes under a second where it took seven. The pin moved to Willow
  `28009362`, on Willow's branch `ccr-8607467b-iah1ml` until it merges.

- **Boxes over the repositories built beside this.** `boxes/lay.py` lays a
  Willow box over each of the seven (this one, Willow, willow-mcp,
  codebase-memory-mcp, cpython-fork, pyperformance-fork, and the official
  MCP specification, modelcontextprotocol) and one over all
  of them, each pointed at the files where they are kept, with mirrors of
  their comments, their commit messages and (with a built
  codebase-memory-mcp) their call graph beside, and a words list that reads
  a question's words as the code's. Then it runs four stacks: orient, owes,
  each repository's own questions, and the questions across them. One
  command, since a cloud session's container is gone when it ends. Nothing
  in it seals or opens a key; a box laid again goes beside the old one.
  Each source keeps an index (Willow's index-cache), rebuilt only when a
  file in it changed, and the questions are asked of those: about a second
  each, where reading the box took twelve on willow-mcp and ninety on
  cpython.

- **The pin is the commit that runs.** The runtime ran whatever checkout
  `WILLOW` named and refused it when it wasn't the pin, so a Willow
  switched to another branch blocked every tool call, and moving the pin
  meant parking a worktree by hand. Now `WILLOW` names Willow's git, on any
  branch, and what runs is a copy of the pinned commit made from it once
  and kept in its git folder (Die-Namic's `box/willow_pin.py` keeps the
  same copies). `willow_pin.py follow [COMMIT]` is the whole move: fetch,
  repin (origin/main when no commit is named), `check.py`, and a commit of
  the pin only when the check passes. `repin --at COMMIT` pins any commit
  from git, whatever is checked out. Hosts' settings name Willow's git,
  never the copy. A `WILLOW` that isn't git runs where it is, as before.
  `prune [--days N]` lets go of the copies nothing has run for N days.

- **A guard that can't answer is a No.** Claude Code took a hook that
  crashed, timed out or printed nonsense as leave to go on, so one bad
  edit to `doors/guard.py` switched the guard off. Its PreToolUse entry
  now carries `onFailure: "block"` (Claude Code 2.1.295 and later), and
  `set_up.py` says whether the wired one has it. Only there: the prompt
  hook's failure would block every prompt.
- **Managed settings hold by the system, not by words.** `--write managed`
  adds Claude Code's sandbox (`enabled`, `failIfUnavailable`,
  `allowUnsandboxedCommands: false`), refusing every shell command a read
  of the key and a write to the record, `BOX.runtime`, the Provider's
  folder and Willow's, however the path is built; and managed deny rules
  for the file tools, which the sandbox doesn't cover, on the same paths.
  It says what it changes for every project before you install it, and
  that the file must be readable (644). Not on Windows itself (no
  sandbox: the deny rules only); refused on WSL, where `/etc/claude-code`
  is the person's to write.
- **OPEN.md held to the research.** Four research runs and the boxes:
  the Grove's passkey with a content-hashed challenge named as the
  target; option D's caveats (per-request mode only; a prompt doesn't
  show what it signs); Willow's own `share/ed25519.py` and its rotation
  chain, already there; one Ed25519 check for every port; and the rig's
  tunnel shadowing, host-key and threat model.
- **Your seal pins the sent log's end.** A chained log can't vouch for its
  last line, so a cut there showed only against a pin kept by hand. Each
  session's close now hands Willow's session-seal the log (`--log`), and
  the one proposal you seal holds its lines and its last line's hash; the
  claim says "and your log's N lines". `check` with no pin holds the log to
  the last session you sealed (holds, cut short, rewritten, or not sealed
  yet), and `status` says it under Shared. A log that doesn't hold is left
  out of the seal, and close says so. The kernel reads your key; this never
  does. Pinned to Willow `9446bf9`, on its branch until it merges.
- **Setup says who can change this code.** Managed settings stop an
  assistant unwiring the guard door, not changing it: the hook runs the
  door from the Provider's folder, and a command that edits it names no
  file the guard holds. From each file's and folder's owner and mode,
  never their bytes. Installing it where only an administrator writes is
  designed in `docs/OPEN.md`, not built; unlike the key, it needs nothing
  to cross accounts at run time.
- **Setup says who can read your key.** From the file's owner and mode,
  never its bytes: the account setup runs as is the one any assistant runs
  as, so a key it can read is one a script the assistant writes can read.
  The key in an account of its own, with sealing across it, is designed in
  `docs/OPEN.md`, not built, with a fourth way: the key in a password
  manager behind its ask-every-time switch, which waits on a key pair in
  the kernel. Each port's library, and the cost measured: Ed25519 checks
  at 2.3 to 4.2 ms a seal in pure Python, a non-issue for questions once
  `bite` checks only its own question's seals.
- **The guard door where an assistant can't switch it off.** In
  `~/.claude/settings.json` an assistant allowed to edit `~/.claude` could
  unwire it. `set_up.py --write managed` writes the same hooks for Claude
  Code's managed settings (a drop-in, `managed-settings.d/`) and prints the
  `sudo` line that installs them; `set_up.py` says which of the two the
  guard door is in. The Grove's one-box design, threat 3.
- **A record made from several places is told, not shown a traceback.**
  Backup, `coming-up`, `pii-audit`, `secrets-audit`, `ref-check` and
  `timeline` refuse in plain words (`reads_one_folder`) on a record made
  with `init --from`, whose Willow add-ons read one folder (Willow #383).
- **The guard door refuses the person's own door.** A model's tool call
  that runs the pipe, the `provider` command, the seal page or the seal
  prompt is blocked by the runtime, before Willow's guards, naming the door;
  the pipe had handed back passages with no seal, and takes `stop`,
  `restore` and `share_send`. Reading their files is let by.
- **The guard door refuses a seal.** A model's shell could run the
  kernel's `seal` or `decline`, which read the key themselves (Willow bug
  #91); the pin moves to Willow's `0c07be1` (#387), whose `hook-guard`
  refuses it, and `tests/test_guard.py` holds that through the guard door.
- **A record with no words list is told how to give it one.** Willow's
  `kernel.py words` (willow-memory/Willow#386) lets a record take its list
  after it was made; `set_up.py`'s "your words: none" prints the two lines
  that do it, with the record's own paths (`starter.py copy`, then
  `kernel.py words`), and the stack notice and README no longer say a
  record takes its list only when it is made. The pin is on `abf3b0b`.
- **A model on the person's own rig, designed.** `docs/OPEN.md`: a rig
  on the home network is refused today like a cloud server. The way that
  works now (an SSH tunnel, so the Provider asks loopback), and the way to
  build: the rig named once and sealed, by Willow's cards (`weights-card`
  and `weights-pin` on the rig, `model-exam` on the person's sealed
  answers, `model-card` on the record, `model-drift` now and then), over a
  tunnel or pinned TLS. Not built.
- **The base Jarvis page, corrected and widened.** The base is the
  Grove, as the owner decided on 2026-09-01 (quoted from the Grove's
  phone-surface notes); with the rules it inherits (no inside names reach
  the person, a conversation, an age gate, small models each on a slice)
  and the gaps none of the four piles answers: a lost key, other people's
  words, a household, the phone's plaintext.
- **A base Jarvis, written down.** `docs/base-jarvis.md`: everyone's base
  assistant as the Grove's five layers (voice, desk, tools, memory,
  trust), what already fills each across Willow, this Provider, Die-Namic
  and the Grove, the rule it inherits (record choices, never people), what
  is left to build, and what Willow's forge gave when asked (hand built).
- **The seal page fits a phone.** A model's sentence quotes its page's
  seal, a 70-character id with no break, and at a phone's width the page
  ran 137 pixels too wide and scrolled sideways. A card's text now breaks a
  word that can't fit. Seen by rendering the page's own HTML, with its own
  headers, in headless Chromium: never served, nothing clicked; the policy
  let no script run and nothing load but its stylesheet.
- **A session's corrections go in the backup.** They wait beside the
  record until the session ends, in `corrections/`, which `backup` and
  `restore` didn't carry; now they do, held to the same names.
- **Under a session's yes, a question you sealed a page for gives that
  page.** The kernel answers a sealed question with its seal and serves no
  passage, and under a yes `context` passed that on as a bare
  `{"state": "sealed"}`: nothing a model could use, and no word that the
  page was stopped when it was. It now gives the page, as `leave` does, and
  a page you stopped is refused as `stopped`.
- **The pin is on Willow's main.** willow-memory/Willow#380 merged as
  6714ea5; the pin names that commit, and no pinned file differs from the
  branch commit it named before.
- **A record is pointed at a words list before it is made.** A record
  takes its words list only when it is made, and Willow's UI ticks the
  starter list only when the stack holds `starter-words`; nothing here
  said so, and `set_up.py` called "your words: none" ok. Now `set_up.py
  --stack` on a stack with no record yet and no `starter-words` gives the
  one command that adds it, a record with no words is a notice (`--`) that
  says what it costs and stops nothing, a record with words is told it
  can add its own lines any time, and the README's setup says to keep the
  starter list ticked.
- **Corrections are sealed with their session, once.** Each correction the
  person typed was a card of its own on the seal page, past any cap, and
  "No thanks, that's fine" or "no worries" counted as one while "nope,
  not that" didn't. On the owner's word: a correction is known by Willow's
  `hook-feedback` words list (`match`, which writes nothing; a list of
  your own in `BOX.runtime/corrections.txt`), kept beside the record for
  its session, 50 at most and once each, and handed to `session-seal
  --with` at the session's end, so it is in the session's one proposal.
  The session's card lists them. The pin moves to Willow's
  `hook-feedback` 0.1.1 and `session-seal` 0.3.1 (#380).
- **The guard reads a command run on the record by another.** Probed with
  34 direct calls, the guard door refused 33; `find BOX -delete` went
  through, and so did `find -exec rm`, `git -C BOX clean`, `tar -C BOX` and
  `unzip -d BOX`. The pin moves to Willow's `hook-guard` 0.1.2
  (willow-memory/Willow#380), which reads each; `find`, `git status`,
  `tar -t` and `unzip -l` still pass.
- **A page can't close its own frame.** The prompt hook frames a sealed
  page in `<sealed-page>` tags. A page holding those tags itself (a note,
  or another person's email brought in with `mail`) closed the frame
  early, so what followed looked to stand outside it. The frame's name
  inside a page now has its hyphen made a non-breaking one: it reads the
  same, and the frame closes once, at its end.
- **A client that reconnects is told the list changed.** After a
  reconnect a client could still show older tool descriptions: the door
  sent `list_changed` only when a tool's name changed, and only within one
  run. It now keeps, beside the record, the fingerprint of the whole list
  it last sent (names, words, schemas, hints); a new session whose list
  differs is told at once, and a change within a session to any of those
  is told as a name's was.
- **A sentence cites the passages it comes from, and what it left out is
  shown.** On the owner's ruling (2026-11-19), a strict answer cites at
  least one passage on its page and need not cite them all: citing every
  one forced clauses that had nothing to do with the question. The
  passages it cites are sentence-check's boxes, every check held over
  them; the rest are its earlier boxes, whose words count only when cited,
  so a word from a passage it leaves out still strikes it. A sentence that
  cites nothing on its page is refused (`no_cite`). Kept with its checks,
  by id and file and never words, is what it left out, and the seal page
  shows it beside the sentence ("Left out: 1 of the 2 on the page").
- **A refusal names what you type.** Its next step named a verb on your
  door in brackets, as `(waiting)` or `(stored)`, which a model passed on
  as "Tell the person: look at what waits on you (waiting)". Each now names
  the command, `provider waiting`, and the seal page where it does the
  same. Three that spoke of you as "the person" on your own door (a tool
  turned off, no identity to share with, nobody by that name) now speak to
  you, with the words to type: `provider tools on=GROUP`, `provider
  share_id`, `provider share_person name=NAME key=KEY`.
- **A model's client is told more before it calls anything.** The door's
  `initialize` said nothing of how its tools go together, and named itself
  version `0`. Now it gives `instructions` (the two ways in, that sealing
  is the person's, and that with the Provider's hooks what they seal
  comes into a later turn by itself, while without them a model calls
  again; how to read `read (question)`), and its version with
  the Willow commit it is pinned to. Each tool carries MCP's annotations
  (none reaches past this machine; only the shelf takes anything away;
  `context` and `report` only read), and its schema holds the runtime's
  own limits: a note's length, a shelf or skill name's pattern, the report
  names, a date's form. The nine everyday tools are 6,172 characters, under
  the 7,000 they are held to.
- **What a model hands in has an end.** A model never let in could write
  without limit beside the person's record: a note of any size, any number
  of them (each kept in the record's proposals, each waiting on the seal
  page), and a shelf of any number of things a megabyte each. 40 MB went in
  seconds. Now a note is at most 20,000 characters (`note_too_long`), at
  most 50 wait at once (`notes_waiting`), and a project's shelf holds 200
  things or 50 MB (`shelf_full`); each refusal is plain, with its next step.
- **A batch is answered.** A JSON-RPC batch, or a line that is JSON but no
  object, had no reply, so a client waited on it for ever. It is now told
  `invalid request` (MCP has had no batches since 2025-06-18).
- **A code that opens something is withheld.** The pin moves to Willow's
  `privacy` 0.1.1 (willow-memory/Willow#380): a gate, door or alarm code, a
  passcode, a PIN or a combination, 3 to 10 digits after what it opens,
  the label kept (`Gate code is [withheld: code]`). Two files differ, its
  code and its card; the card says what it still misses, a few digits with
  nothing before them saying what they open.
- **Withholding hands back every text, in its place.** `withhold` scrubs
  many texts in one pass, joined by a separator. Willow's pattern for a
  private key runs to its END, or to the end of what it is given when
  there is none, so a key cut short took the separators after it: with a
  whole key further on, each text after it came back as the one two places
  later (a passage under another's place on a session's page) and the
  last ones were gone. Seen in a folder skill whose `id_ed25519` hid the
  file after it. When fewer texts come back than went in, each is now
  scrubbed alone; if one still doesn't come back whole, nothing leaves.
- **A key is never listed in a skill.** A folder skill skipped only a
  `.key` file and the box's own key, so `id_ed25519` was listed and given
  (its words withheld by the scrub). Now a key by its kind (`.key`,
  `.pem`, `.p12`, `.pfx`) or by a private key's words is never listed, nor
  named as a skill of its own.
- **Nothing to share says why it can be.** `nothing_to_scope` told the
  person "no question has found anything in your files", even straight
  after a read that found something and a second that found nothing. It
  now says the last question found nothing, or something else was asked of
  them since; a model's door says to read again with a question their files
  hold, then propose straight after.
- **Both repos have a pull request.** Willow's commits this was built on
  are willow-memory/Willow#379. Its rule is one version step for each
  add-on a pull request changes, so `kart` (stepped to 0.1.7 a commit at a
  time), `timeline` and `todo` (to 0.1.3) are numbered kart 0.1.3,
  timeline 0.1.2 and todo 0.1.2 there. The pin moves to that commit:
  three add-on cards differ by their version line, and nothing else.
- **A model is told what is its own to fix.** A refusal's next step began
  "Tell the person:" at a model's door whatever it was. For the ones a
  model can put right itself (a report's name, a question with no words,
  a missing argument, a date not written year-month-day, a task or shelf
  name that isn't there, a grant not yet asked for) it is now said to the
  model, in words written for it. What only the person can fix is still
  passed on to them.
- **A check quick enough to run every time.** The tests took six minutes
  under each Python: six hundred of them, each starting a few programs,
  one after another on one core. `check.py` now runs them in parts, one a
  core, cut by Willow's `test-shards` (in the pin) from each file's past
  time; and a pass is remembered by everything the tests can read, so a
  change to the docs alone runs only the test that holds `FILES.md`.
  `--all` runs everything; `--jobs N` sets how many at once.
- **Two refusals that gave the wrong cause.** A question with no words was
  refused as a record that wouldn't open; it is now refused as a question
  with no words, before the kernel is asked. `answer` after a read under a
  grant blamed `WILLOW`; it now says there is no sealed page to answer.
- **The ignore file says what it relied on others for.** `.venv/` and
  `.ruff_cache/` (each ignored only by its own tool), an assistant's
  settings for this machine (ignored only by the owner's own global
  file), and what must never be committed from here: `*.key`, `share.id`
  and `.env`.
- **Easier to use, from one day's friction.** The person's door takes one
  request by words (`pipe.py --box DIR waiting`, `name=value` for an
  argument) and answers so a person can read it; `set_up.py --write
  command` saves it as `provider` with the record filled in. `share_send`
  takes `"answers": "last"`, and `shares` lists the sentences that could
  go by their first words. The prompt hook no longer tells a session that
  asked to be let in that it is given nothing: it points at the `context`
  tool, decided beside the box with no row written. The `page` tool's
  description says what its check holds a sentence to. What `share_receive`
  and `shares` say names a key by the name the person gave it.
- **A short front page, and a list of every file.** The README keeps the
  two lines, how a question goes and set-up; its other sections moved,
  word for word, into `docs/`, with the open list (`docs/OPEN.md`, once
  `GROK-HANDOFF.md`) and the design notes. `FILES.md` names every file
  and what it is, and `tests/test_files.py` fails when it and the folder
  disagree, as Willow's own does.
- **Two seal paths gone (the owner's rulings, 2026-11-18).** On the real
  record the per-item reading seals had been used five times, against four
  sessions let in. *A report* no longer waits on a seal of its own: a model
  is told there is one, and a session let in is given it as it reads now.
  `reports.json` is no longer written, and a report still waiting from
  before says so on the seal page. *A skill*: naming it, on the person's
  door, is the yes. Its fingerprint is kept beside the box, a model is
  given it while the file still reads that way, and `{"stop": "NAME"}`
  stops it until it is named again. One sealed before stands by that seal.
  Still sealed one at a time: a page for a question, a kept note, a task, a
  kept answer, a package to share, and a session's own yes.
- **Three rulings of the owner's, 2026-11-18.** A task a session took up
  is always listed and weighs nothing toward the task list's limit, so
  claimed work never crowds out what is still to do. The `plate` prompt
  asks for `minutes` too, and says only its open actions. `bring_in` takes
  `mail` (`.eml` and `.mbox`) and `sms` (a phone's backup of its texts and
  calls, with `me` and `tz` handed on), both Willow's add-ons, in the pin.
- **Fewer rows on the record.** A third of a day's rows were this runtime
  asking the kernel what it had already said: whether a grant, a task, a
  note or a skill is sealed (a row each time), and what waits (a row each
  time, often twice a call). A yes is now remembered by the door that
  asked, in memory only, with the fingerprint of the proposal file it was
  for, and stands only while that file reads the same (Willow's forge:
  put to the person once and remembered; stale seals, asked again). A no
  is never remembered. What waits is asked once while a call is answered.
- **Four more reports.** `ref-check` (links and `file:line` places that no
  longer hold), `pii-audit` (where personal numbers sit), `secrets-audit`
  (where passwords and keys sit) and `minutes` (decisions and actions from
  meeting notes), each one of Willow's add-ons, each a line in the reports
  and in the pin (with `habits`, which `minutes` loads; `privacy` was
  already there). The audits list a kind and a place and never the value:
  Willow's `pii-audit` shows the last digits of a number; the person's own
  door keeps them, and for a model this leaves
  them out, and a test fails if any digit or secret comes back. `minutes`
  names who owns each action, so it says it names people, like `people`,
  but its rows stay decisions and actions.
- **Three more things to bring in: Joplin, Evernote and Google Keep.**
  `bring_in` takes `joplin` (a `.jex` export), `evernote` (`.enex` files)
  and `google-keep` (the `.json` notes of a Takeout), each by Willow's
  add-on of that name, run by its command line as `notes` is: a text mirror
  in `brought-in/KIND-NAME/`, the original never changed, and the same
  folder again under the same name safe. Still the person's door only. The
  three add-ons load only the kernel, and join the pin.
- **A limit on the whole task list.** `tasks` gives a model at most 20,000
  characters of words at once. Over it, the oldest tasks that fit are given
  and the answer says `more: true`: never how many, and only tasks that
  session may see are weighed. Not refused whole, as the notes are, since a
  session given no task can take none up. Finish a task and ask again for
  the rest. Tasks are now given oldest first.
- **A smaller default for what a job prints.** `job` and `job_result` give
  4,000 characters, not 20,000. A longer print is cut at a whole line and
  says so, and how to get the rest: `more: yes` gives up to 20,000 (`run`
  runs the job again; `result` reads the same print again). It is still
  withheld before it is cut, and `clipped` and `how` are unchanged.

- **A page for the tool groups.** The seal page's fifth page, **What a
  model is offered**, shows each group, the tools in it, whether it is on
  and why, with a button to switch it. It is held to the same table as
  every other page; the core has no button.
- **Twelve tools, not 26.** A model's verbs are grouped into tools with an
  action each (`shelf`, `task`, `job`, `page`, `note`, `share`), in groups
  the person switches with `tools`: nine tools and about 1,200 tokens by
  default, from 26 and about 3,000. Sharing and skills come on when they
  are used. A group that is off is refused at every door that faces a
  model, not only left off the list; its resources and prompts go with it;
  a client is told when the list changes. The verbs, and what is written
  down, are unchanged. Refusals and prompts name the tool a model has.
- **What is kept, and taking it away.** `stored` shows what is kept beside
  the record; `remove` deletes what the person names and `archive` packs
  it into a tarball first. Before a file goes, its name, size and
  fingerprint are written on the record by Willow's new `removed` add-on,
  never its words; if that row can't be written, nothing is removed. A
  session the person let in can take a thing off its own shelf
  (`shelf_remove`). `changed`, and every session's start (at most once an
  hour), runs Willow's `what-changed`, so a file deleted from the folder
  leaves its hole too. (The owner, 2026-11-18: it is the person's data to
  delete or archive; the hole stays in the record.)
- **Faster over a big folder.** The pin moves to Willow's `timeline`
  and `todo` as they read only the files that matter for dates: 35
  seconds to 8, and 18 to 7, over 190,000 passages, the output unchanged.
  `pile-store` was measured and left out: reading the folder takes 1.4
  seconds, loading a store 2.3.
- **Two files to hand on.** `timeline` writes one matter from the folder
  in date order, each line cited (Willow's `timeline`); `feed` writes the
  sentences the person sealed as an RSS file (Willow's `rss-out`), or
  everything sealed on their word. Both are on the person's door, and a
  session they let in can have either made for them; a timeline comes
  back to it withheld, a feed not at all. The pin now covers both add-ons.
  A long timeline comes to a session in parts of whole lines, by date if
  it asks, without what the person leaves out of reports. The pin moves to
  Willow's `timeline` 0.1.2: `--every`, used first here, and no line that
  holds no letter or digit (found reading a 787-line timeline, 2026-11-18).
- **A job that travels, and corrections.** On the person's door,
  `job_write`, `job_take`, `job_run` and `job_gather` carry Willow's kart
  round trip: a job sealed and sent, taken and sealed where it lands, run
  in the sandbox, its result sealed and sent back, the results added up.
  A run is always held to whole numbers, and `share_send` refuses a result
  that isn't (the owner's ruling of 2026-11-18). `replaces` on a send, a
  forward or a model's proposal makes a correction, and `share_receive`
  says where the package it replaces went next.
- **A new key, and a record held to what others kept.** `share_rotate`
  makes a new sharing identity signed by the old one, keeps the old file
  under another name, and every later package carries the rotation.
  `share_witness` holds the record to packages signed over where it stood:
  holds, rewritten or cut short. `backup` now leaves the identity out.
  `uv.lock` is ignored.
- **Sharing with another person**, by Willow's `share`. On the person's
  door: `share_id` (an identity that is not the seal key), `share_person`,
  `share_send`, `share_receive`, `share_forward`, `shares`. Only a sentence
  the person sealed goes in a package. A model may put one together for
  the person's seal (`share_propose`), for someone they named, by name and
  never by key; sealed, it is packed once and the file is the person's to
  send. A package that arrived and held is read by a session the person
  let in (`share_received`), checked again each time. (The owner's rulings
  of 2026-11-18.)
- **The rest of a model's tools, under that yes.** While a session's grant
  stands, `report` gives the report as it reads now, `skill` gives a skill
  the person named as it reads now (never one they declined or stopped),
  `notes` reads back a note still waiting, marked so, and a task a model
  adds for its own folder is open at once to sessions the person let in
  there, marked as not sealed. Nothing is proposed for any of them. A task
  for another folder, a note to keep, a sentence back and a file that
  leaves still wait on the seal.
- **A skill can be a folder.** Naming a folder that holds a `SKILL.md`
  seals its words and, under them, each other text file by the fingerprint
  of its words. A model asks for a file by its name on that list and is
  given it only while it reads as listed; a file changed, added or removed
  unseals the folder. Links, hidden files, keys and anything outside the
  folder are never listed.
- **One yes for a session.** A session asks once, at its start, to read
  from the person's files while it works in its folder; sealed, `context`
  answers it directly, withheld, until the session ends or the person
  stops it. A session that starts again asks anew. Without it, everything
  is as before. (The owner, 2026-11-17: a seal should be something the
  person really needs to do.)
- **Asked where you are.** `seal_prompt.py` asks for a session's grant in a
  pinentry dialog on the person's desktop (seal, decline, not now) and
  carries out the click by the kernel's command. It is no door, asks about
  nothing else, and runs only where `ask-here` sits beside the box. An
  answer that isn't a clear yes or no is never a yes.
- **`job_later` and `job_result`.** A job too long to wait on is queued in
  the session's own queue (Kartikeya's SQLite queue, through Willow's kart
  0.1.6) and worked in the background; the worker stops when the queue is
  empty and the queue goes with the session. A worker that refused (no
  sandbox, a resource group that isn't ready) is said with the job that
  still waits. The pin moves to a kart that puts back the limits a
  reload of systemd empties out of the resource group.
- **A job says how it ended.** One that ended badly says how; one whose
  output Kartikeya clipped says so; the runtime no longer waits on a job
  without a limit. The pin moves to Willow's kart 0.1.5, which keeps a
  failed job's last printed line off the record (found putting kart
  through its paces, 2026-11-18).
- **`job`, under that yes.** A shell job over the folder in Kartikeya's
  sandbox, by Willow's `kart try`: read-only, no network, no box, no key.
  The pin now covers `share` and `adapters/deps/kart`, and moves to Willow
  ba274db5 (kart 0.1.4).
- **A skill, sealed by its words.** `skill_add`, on the person's door
  alone, names a file of instructions; its words as it reads now wait on
  the seal. A model's `skill` asks by name and is given exactly the sealed
  words, from the kernel, and never a file it named. A skill whose file
  changed since is given to no one until it is named again and sealed as it
  then reads; `stop` covers it; `skills` says where each stands; the seal
  page shows one as instructions to read first.
- **`question_me`, a fourth prompt.** Over a page the person sealed, the
  model asks three questions one at a time, each naming its passage, and
  answers nothing for them (Willow's `socratic` idea, as a prompt).
- **The guard now covers `BOX.runtime`.** A model with file tools could write,
  or `rm`, `stopped.json`, `names.txt`, `sent.jsonl` and the rest of what the
  runtime keeps beside the box, and so un-stop a page or cut the sent log. The
  guard gives Willow's `hook-guard` that folder (`--also`) and the pin moves to
  a Willow where it holds it, and where a `mv` out of the box is refused too.
  Reading the folder is still fine, and the runtime still writes there. It
  stops a careless or direct tool call, not code a model runs that builds a
  path at run time.
- **`people`, a fourth report.** Everyone the person's files name, a line
  each: how often, in how many files, over what dates; never every place
  they are mentioned. Its first line and its claim on the seal page say it
  names people. It is one call to Willow: the pin moves to a Willow whose
  `people` 0.1.2 gives its roster and every drill-down as one report
  (`--json`), where asking a person at a time read the whole folder once a
  person. Proposed as a task on the queue, sealed by the person, and done
  from it.
- **A report's exit code says what it found.** `report` took any exit but
  0 for a failure; Willow's reports exit 42 when something waits on the
  person, or when there is nothing. 0 and 42 are both read by what the
  report says.
- **`promises`: what a model can never do, to look at.** On the person's
  door, and a fourth page of the seal page. It lists the verbs each kind of
  door has, read from the code as it stands; what no model's door can do
  (no verb to seal or decline, the verbs only the person has, an unknown
  door treated as a model's); and fifteen promises, each with the test that
  holds it. A test fails if a named test is gone, or if the list of verbs
  drifts from the code. Nothing on the page but Close. No model's door has
  it, and it writes nothing to the sent log.
- **The checks on a sentence, shown on its card.** When a model's sentence
  stands and is proposed, the runtime keeps each check `sentence-check` ran
  and what it said, with the hash of the page it was held to and none of the
  page's words, in `checks.json` beside the box. `waiting` hands them on, and
  the seal page lists them under the sentence in plain words. A sentence with
  no kept checks says its record isn't kept, never that it passed.
- **`bring_in` and `brought_in`: a notes vault or a calendar, brought into
  your folder.** On the person's door only: Willow's `notes` and `calendar`
  add-ons write a text mirror of an Obsidian or Logseq vault, or of .ics and
  .vcf files, into `brought-in/KIND-NAME/` in the folder the record reads,
  so the next question finds it. The original is never changed. A `from`
  inside the record or the folder, a name that is not one plain folder name,
  and a mirror that is already there from somewhere else are refused. The
  same folder again under the same name is safe: files are written again
  and none removed. What was brought in is kept in `brought-in.json` beside
  the record (so `backup` carries it), listed by `brought_in` and shown in
  `status`. `notes` and `calendar` join the pin.
- **A task queue, and the notes you kept.** A model can read back the notes
  you sealed to keep (`notes`, the person's ruling of 2026-11-17): each is
  asked of the kernel under its own question and given only when sealed,
  withheld, whole, and never over 20,000 characters (then refused, not cut).
  A task is proposed by you (`task`) or a model (`task_add`) for your seal,
  which means "yes, do this" and grants nothing else. A model is given only
  sealed tasks of its own project (`tasks`), takes one up (`task_claim`, the
  first wins) and finishes it (`task_done`, the result on the project's shelf).
  `task_drop` takes one off every list and needs no seal. Before a seal a model
  learns only that its own task waits. Nothing under `written/` is read on
  trust, nothing runs a task, and the seal page, `owed` and `status` show a
  task as a task. Five new refusals in plain words. `capture` no longer says
  a model cannot read a note back.

- **`status`: how things stand, in one look.** On the person's door, and a
  third page of the seal page: what waits on the seal, counted by what each
  thing is; what the folder needs (Willow's `digest`, less the folders left
  out of reports); what was shared and kept, and each project's shelf; how
  this is set; and whether the record is all right (Willow's `box-health`).
  A part that couldn't be looked at says so and the rest still shows.
  `digest`, `stale-answers` and `box-health` join the pin. No model's door
  has it.
- **A propose scopes its own read.** One record hears every session, and
  another session's question could land on it between this door's read and
  its propose: the propose then refused with nothing to share, or scoped
  the other question's passages (which failed closed when the page was
  asked for). The question is now asked again at the propose, from this
  process's memory and nowhere written down.
- **Prompts that say what to type.** Each prompt's menu line says what to
  type after it and what comes back; `ask` no longer needs its question
  typed after the command: run bare, the assistant asks for it.
- **Resources and prompts.** The MCP door lists what it can be asked for
  (the reports by name, the page last sealed, this project's shelf) and
  reads each as the verb it stands for (`report`, `leave`, `shelf_read`), so a
  read is decided, refused and written down as that verb is, and the list
  says nothing of the person's files. It also lists three prompts the
  person can start from their own client: `plate` (what's on my plate),
  `ask` (a question, by its sealed page) and `wrap_up` (keep what a session
  found). Neither list is a tool: a model is never offered them to call.
- **A report of your files.** `report` gives a model one of Willow's
  reports over the person's files, `todo` or `on-this-day`, the way a
  question goes (the person's ruling of 2026-11-17): unsealed, the model
  learns only that there is one; the report's own words, withheld, are
  proposed under a question that names those exact words and wait on the
  seal; sealed, they leave as one page. A report that would read
  differently now waits on a seal of its own. `stop` covers a report, the
  seal page shows one as "A report to share", and the person's `report`
  gives it as it is. `on-this-day` joins the pin. The first real `todo`
  report ran to 571 lines, most of them prose, so: `report-skip.txt` beside
  the record leaves folders and files out of every report; a report over
  20,000 characters is never proposed, and a model is told so without its
  size; and the pin moves to Willow `fca52619`, where `todo` 0.1.2 counts a
  mark only as it is written to mark something.
- **`coming-up`, a third report.** Every line of the person's folder that
  holds a date in the next 14 days, soonest first, sealed like the others.
  Willow's `coming-up` and the `pieces` it loads join the pin.
- **A session hears its own folder's handoff.** One record hears every
  project's sessions, and a session here was told to pick up where one in
  another project had stopped. The pin moves to a Willow where
  `hook-handoff` 0.1.1 gives the last handoff that ended in the asking
  session's folder, and `todo` no longer counts a checkbox that opens with a
  template's blank (`- [ ] {item}`).
- **The seal page fills its window.** It was held to a fixed width, which
  made a long report hard to read; only running prose keeps a short line.
- **A shelf for each project.** A session puts what it makes (a report, a
  list, working notes) on the shelf of the folder it is working in:
  `shelf_add`, `shelf_list` and `shelf_read` on a model's door, with no seal, since
  nothing on a shelf was ever the person's files and nothing on it leaves.
  Shelves live under `BOX.runtime/shelf/`, beside the record and outside
  the folder questions read; nothing on one is written over; each thing
  says which session put it there; `backup` and `restore` carry them; and
  `shelves` and `shelf_read` on the person's door read any of it. A moment named
  in `capture.txt` now goes on the shelf, not to the seal. The MCP door
  tells the runtime the folder it was started in, and its tools can take
  two strings.
- **The check runs here.** `python check.py` is the check a change is held
  to, on this machine: Willow at its pin, lint, format, and the tests under
  each Python named. `--commit REV` checks a commit as committed, unpacked
  elsewhere. `check.py hook --write` saves a git hook that checks whatever
  is about to become `main` and refuses it when the check fails, with no
  server asked; the workflow on GitHub is a second opinion.
- **One place to keep things.** `capture` hands in one thing to keep (a
  note, a finding), from a model's door or the person's: it is proposed
  under a question of its own and waits on the seal. Sealed, the kernel
  writes it under `written/captured/` in the box, and `captured`, on the
  person's door only, reads it there. A model reads back only what was
  sealed, through `notes`.
- **A guard door.** `doors/guard.py` carries Claude Code's hooks around what
  the assistant does to one new verb, `event`, decided in the runtime by
  seven of Willow's hooks, now pinned. Before a tool call: `hook-guard` (the
  key, the record), `hook-leaks` (a secret in what is written), `hook-shell`
  (the commands in `deny.txt` beside the record), `hook-read-first` (an edit
  of a file not read) and `hook-errors` (a command that failed twice). At a
  prompt, through the prompt hook: `hook-feedback` proposes a correction for
  the person's seal. At a turn's end and the next start: `hook-handoff`. At
  a session's start and before a summary the model is told how many things
  wait on the seal, as a count. A blocked call goes on the sent log; a guard
  that can't run blocks; only a tool call is ever blocked. The two hook
  doors now face a host, with `context` and `event` and none of a model's
  verbs. `set_up.py` prints and writes the hooks. Not yet seen in a real
  client.
- **A seal page.** `python seal_page.py --box DIR` prints a link and opens a
  page, on this machine only, showing what waits on the person's seal: a
  session's actions, a page as it would leave, a model's sentence, each with
  the bytes the key would sign folded under it. **Seal** and **Decline** are
  the kernel's own commands, proved with the key the kernel reads; **Not
  now** writes nothing on the record. It is not a door, no door can import
  it, and the runtime still has no verb to seal. Held to Willow browse's
  table of who can reach it (127.0.0.1 only, a secret for each start as
  cookie and form field, Origin and Host checked, never framed, no script),
  in the tests and in a real Chrome.
- **What you've shared, on the seal page.** A second page lists each page
  the person was asked to share and where it stands, with **Stop sharing
  this** (the runtime's `stop`), and what has left, to whom and when (its
  `shared`). Held to the same table as the first.
- **A launcher for the seal page.** `seal_page.py launcher --box DIR` prints
  a double-click file for macOS, Windows and Linux; `--write` saves this
  machine's, never over one that differs. **Close this page** stops the
  page, and `--idle MINUTES` stops it when nobody has asked for that long.
- **Not now.** The person's `later` sets one waiting thing aside, beside
  the record and never on it, and `back` brings it back. `owed` and the
  needs-you card leave out what was set aside; `waiting` still shows it. One
  new refusal in plain words: `not_waiting`.
- **The needs-you card names the seal page**, as a command for the person's
  own terminal, never a link or its secret.
- **Setup that finishes.** `hosts.py` keeps Willow's hosts table (Cursor,
  Copilot, Codex, Gemini, OpenCode, Windsurf, Zed) pointed at `doors/mcp.py`.
  `set_up.py --write cursor` (or `claude-code`, or `all`) merges the MCP door
  into the home settings file and refuses when an entry by our name already
  differs; default still only prints. Cursor also gets session hooks.
- **Something needs you, in the client.** `owed` keeps the one-line count and
  adds a card of each waiting claim with its seal line, written to
  `needs-you.txt`. The session door takes `--host cursor`: `user_message` at
  session start, a desktop notice, and the same notice after this server's
  MCP tools. Claude Code still gets `systemMessage` only, never passage words.
- **Willow by its pin.** `willow.pin.json` pins Willow's commit and every
  file this runs (the kernel and twelve add-ons) by SHA-256. Every door
  refuses, in plain words, to run on a Willow whose files differ;
  `set_up.py` says so first; `willow_pin.py check` names each file, and
  `repin` is the one way to move it. CI checks out the pinned commit.
- **Preview before sealing.** The person's `preview` shows each waiting
  scope's page as it would leave, withheld, by place: the same texts a sealed
  page is held to. `waiting` points at it. Nothing is sealed or sent.
- **Restore.** The person's `restore` puts the runtime's zip from a backup
  back beside the box: checked first (flat names, every CRC, no key, no box,
  the sent log's chain), never written over a file that differs, each file
  read back. Three new refusals in plain words: `no_box`, `not_backup`,
  `restore_over`.
- **The runtime and its two lines.** Reading through Willow's kernel needs no
  grant; only a scope the person sealed leaves, whole, as one page.
- **Doors:** a pipe for the person; MCP over stdio and Claude Code's prompt
  hook for a model. A model's door learns whether the files hold a question,
  never what they say, until a page is sealed.
- **The model's way back:** one sentence, held by Willow's sentence-check,
  proposed through the kernel to wait for the person's seal. `draft` asks a
  model for it: the client's (MCP sampling) or one on this machine
  (`model.json`).
- **What leaves is written down**, chained, and can be pinned and checked;
  `shared` reads it back as places. Names, numbers and addresses are
  withheld from every page.
- **The person's verbs:** `waiting`, `scopes`, `stop`, `backup`, `models`,
  `pin`, `check`; every refusal in plain words with a next step; `set_up.py`
  prints what to paste into a client.
- **One seal a session.** `doors/session.py`, Claude Code's SessionEnd and
  SessionStart hooks, facing the person: the runtime's `close` bundles each
  session's actions with Willow's `session-seal` for one seal, and `owed`
  tells the person at the next start, in one line shown only to them, what
  waits. `set_up.py` prints both hooks. After a close, a model reads again
  before it can propose.
- **An index of the folder**, kept beside the box by Willow's
  `index-cache`: each read, and each session's close, is answered from it
  by `claude-code`'s `bite` while it is current, the kernel's own answer in
  seconds instead of half a minute. The kernel reads the folder when the
  index can't answer.
