# The seal page

The page where you read what waits and seal or decline it. Part of the [README](../README.md).

## The seal page

    python seal_page.py --box BOX

It prints a link and opens it in your browser, on **Home**: what a person
comes to check, first.

To try it on someone else's files first, `python demo.py --to DIR` makes
one of Willow's demo people there, with their boxes and a throwaway key,
and prints the line to start the page on them.

- **Your boxes**, round Willow, ahead of the folders an assistant asked
  from: the ones listed in `boxes.txt` beside your record (`BOX.runtime/`),
  one box folder a line, `#` for a note. Each is weighted by how many
  files it reads; a box under `PROJECT/parts/PART/` hangs off its
  project's box. Click one, or drag it onto Willow, for its card; **Go
  in** for `/box?p=PROJECT`: each box, the folders it reads, the stacks
  beside it and how many things wait on your seal there. Drag a box
  anywhere else and it stays there. The list is yours: a model's door has
  no verb for it.
- **Ask beside each other**: drop what you asked on one of your boxes, a
  box on what you asked, or one box on another. One question is asked of
  each place, your files and each box its own column, and a place that
  holds nothing says `Nothing here · 0` (mockup 10). Two boxes with no
  question yet come out with a box to ask them; drop another box on the
  card for another column, up to four. It is answered by the kernel's own
  bite, by code: no model is asked, nothing is sent, and no row is written
  in what left.

- **Whether anything needs you**, before a word is read: a ring at the top,
  calm and green when nothing does ("Nothing needs you."), full and
  catkin-coloured with the count when something waits ("1 thing needs
  you."). Under it, each thing that waits, as a card with its buttons.
- **What your assistant wrote up**, under what waits on you and never
  above it: when a session has put a page on its project's shelf (a name
  ending in `.md`; `shelf add`, no seal), one line a project, newest first,
  three at most: "Your assistant wrote up garden: *its first `# ` line, or
  the page's name*", when, which session, and the way in. It says whose
  words they are (the assistant's, about its own work, not your files) and
  is not on the page at all while there is none. The `write_up` prompt, in
  your assistant's menu, is how you ask for one in plain words.
- **Who can read your files now**: each assistant session you let in, by
  its project folder and since when, with **Stop**. Stop is the runtime's
  `stop` on that session's grant: it can't read your files any more, a
  new session asks again, and no key is needed. A grant you declined is
  never listed here. A project you signed for **from now on** is listed too,
  with its own Stop, which ends it for every session there.
- **Sign: from now on.** The third time you let a session in in the same
  project, and every third time after, the session's card says how many
  times you have, and offers **Sign: from now on** beside **Sign: let this
  session read**. That one click seals two things: a yes for the project
  (`grants/standing-ID.md`, its words naming the folder and the stacks
  beside your box as they are now), and this session's own grant. Each
  later session working there is let in when it starts, with nothing
  proposed. It ends with Stop, or by itself when a stack beside your box
  changes, and the next session is asked again. A decline is never
  counted. Signed for the session alone, the offer stays as its own card,
  **A project you keep allowing**, until you answer it.
- **What has left lately**: the last five lines of what has left, newest
  first, and a link to all of it on **What you've shared**.

Everything past that is in the **Workshop**, the second link at the top:
how things stand, what you've shared, the tools, the hooks, the hide list
and the promises, each a page of its own below. The third link, **Strip**,
is one line ("Nothing needs you · no assistant can read your files · last
left 2026-12-01 15:10") for a small window left open. It looks again each
minute by itself, with a refresh rather than a script, and has no buttons;
a click on it opens Home.

Home is the workspace, from mockups 10 and 11 (Willow's workspace drafts,
2026-11-13 and 15), made for a person who isn't a developer. With the
page's script it opens as **the room**: Willow at the centre, her ring
filling with what needs you, your projects on the orbit round her (each
folder a session asked from, lit while an assistant can read your files
there; click a lit one to find its Stop), and the page's own cards out in
the air round her, small. A card that waits on you shows its plain line
and **Sign** and **Not now**; double-click it, or its **open**, to pull it
apart: the passages, **Decline**, and exactly what you'd be sealing. Drag a
card where you like and it stays there; flick a card you only read to the
right edge to set it aside, and click its spine to bring it back. A card
that waits on you is never set aside that way: Not now is yours to say.
Under Willow is **Ask your files**: your own question, answered by code
from your files, each passage by file and line, with no model asked (the
runtime's `ask`, which only your own door has, and which leaves what a
model's door last read as it was). Its answer comes out of Willow as a
card. A passage served without every word of your question says which it
doesn't hold ("doesn’t hold “party”"): the kernel serves a passage holding
half your words, and on a broad folder that half is often the ordinary
ones. It is said by Willow's `why-not`, handed the bite already asked, as
osier's `ask` says it; nothing served changes. The same goes for a box of
yours on the desk and for places asked beside each other. A click is answered where you made it, and the room looks again by
itself when something changes.

**Your projects are where your assistants work for you.** A project is a
folder an assistant session works in: a repository, a box, the folder its
shelf is for. Click one on the orbit, or drag it onto Willow (mockup 10's
"a project on Willow"), and it comes out first as a small card in the air:
its name and where it stands in a line (how many things wait on your
signature, whether an assistant can read there, what is to do, what is on its
shelf). Pull the card apart for the rest, worked right there; it stays out
while you add, drop or stop. **Go in** and Willow moves to the corner while
the project opens as a room of its own (mockup 10's "one project"):
whether an assistant can read your files there now, with Stop, or asks to,
with Sign; **To do here**, where you add something for your assistant to
do (it waits for your signature; then a session working in that project can
take it up) and drop what is no longer wanted, with no key; and **From
your assistant**, what a session left on the project's shelf, each thing
shown as its words and never as your files. A thing named `.md` is read as
a page (`# ` and `## ` lines as headings, `- ` and `1. ` lines as lists,
`**bold**` and `` `code` `` as themselves, a blank line between paragraphs);
anything else is shown as it is. Every character an assistant wrote is
escaped before any of that is made, so its words are never markup of their
own, and nothing on a shelf is ever made into a link. `Esc` or "Back to the room"
returns. Without the page's script, the same room is `/project?f=FOLDER`.

**Coming up, and to do** sits in the room by itself: the dates in your
files over the next two weeks, and what they mark to do (Willow's
`coming-up` and `todo` reports, by file and line), so "is there anything
I'm about to forget?" is answered before it is asked. It is filled just
after the page opens, since the reports read the whole folder. Who can
read your files now and what has left lately start as spines at the edge,
one click from coming out: the lit projects already say the first.

Three sizes, as Sonique's player folds: **Room**, **List** (the page as it
reads without the script, and what a phone gets) and **Strip** (one line at
the bottom). Keys: `1`, `2`, `3`; `/` to ask; `Esc` closes what is pulled
apart; a double-click on Willow folds to the next size.

All of it works without the page's script too, as plain pages and forms;
the script only lays it out and answers in place.

Each thing that waits is shown as what it is:

- **a session**: which rows of your record, and what was done in them;
- **a page to share**: the page as it would leave, withheld, by file and
  line (the runtime's `preview`);
- **a model's sentence**: its words, where it would be kept, and under it
  each check code ran on it ("What code checked before this reached you"),
  kept beside the box with the hash of the page it was held to, and then
  each passage of that page the sentence left out, by its file and id. A
  sentence need cite only some of its page, so read what it left out before
  you keep it. A sentence from before this was kept says its checks aren't
  on record, not that it passed;
- **a task to do**: its words, who proposed it and for which project, with
  **Sign: do this**, which grants it nothing else.

Under each, "Exactly what you'd be sealing" unfolds the bytes your key
signs, and three buttons:

| Button | What it does |
|---|---|
| **Sign** | your yes: the kernel's own `seal`, proved with your key. Each says what it does after the colon ("Sign: share this page", "Sign: let this session read"); an answer's says the file it writes, or that it replaces one you signed before ("Sign: writes decisions/van.md", "Sign: replaces decisions/van.md") |
| **Decline** | the kernel's own `decline`, proved with your key, and final; it asks for a tick first. A note beside it (if you like) is sent back to whoever proposed it: kept beside your record, never on it, and given withheld, once, with the next thing a model hands in. It opens nothing again: a changed one is a new proposal |
| **Not now** | nothing on your record and no key: it still waits, and you aren't told about it again until you bring it back |

A second page, **What you've shared**, lists every page you were asked to
share, by file and line, and where each stands: waiting, sealed, changed in
your files since, or stopped. **Stop sharing this** is the runtime's `stop`:
the page is never given to a model again, by any door, and it needs no key.
Under them is what has left, to whom and when (the runtime's `shared`).

A third page, **How things stand**, is the runtime's `status`, and has
nothing to click: what waits on your seal, counted by what each thing is;
what your folder needs from you (approvals gone stale, dates coming up,
questions it never answered: Willow's `digest`, less the folders you leave
out of reports); what you've shared and kept, and each project's shelf; how
this is set (names withheld, folders left out, commands denied); and
whether the record is all right (Willow's `box-health`, the pinned Willow,
the sent log). A part that couldn't be looked at says so, and the rest
still shows. On your own door it is `{"status": true}`. No model's door
has it.

A fifth page, **What a model is offered**, lists the groups of tools a
model's client is shown, each with a button to turn it on or off. A switch
needs no key and is kept beside your record.

A fourth page, **What a model can never do**, is the runtime's `promises`,
and has nothing to click. It lists the verbs each kind of door has, read
from the code as it stands, not typed by hand; what no model's door can do
(no verb to seal or decline, the verbs only you have, an unknown door
treated as a model's); and the standing promises, each with the test that
holds it. A test fails if a test it names is gone, or if the verbs it lists
differ from the code. On your own door it is `{"promises": true}`. No
model's door has it.

**Close this page** stops it. To start it with a double-click:

    python seal_page.py launcher --box BOX --write

That saves a launcher for this machine: on Linux an entry named "Seal page"
in your applications menu, on macOS and Windows a file on your Desktop.
Without `--write` it prints all three and where each goes, and writes
nothing. It never writes over a file that differs. A page started that way
stops itself after half an hour with nobody asking (`--idle 30`). The
launcher holds no secret: each start makes its own. Only the Linux one has
been run; the macOS and Windows files are untried.

It is not a door, and it decides nothing. The decision is your click; the
seal is the kernel's, run by its command line as if you had typed it; the
kernel reads your key, and this project never does. No door imports the
page, and the runtime still has no verb to seal, so nothing a model's door
can ask for ends in a seal. Start it in a terminal of your own: the link
holds a secret made at each start, and it is printed nowhere else.

Who can reach it (the table Willow's `browse` is held to, the code written
here):

| Way in | What stops it |
|---|---|
| Another computer | It listens on 127.0.0.1 only. |
| Another website, in a browser you've opened it in | The secret is an HttpOnly, SameSite=Strict cookie, and every form carries it too; without both, 403. A form whose Origin isn't this page, or is missing or `null`, gets 403. |
| A website that renames itself as this machine | A Host that isn't `127.0.0.1:PORT` or `localhost:PORT` gets 403. |
| A website that frames it under a button | `frame-ancestors 'none'` and `X-Frame-Options: DENY`. |
| Words in a passage or a model's sentence | Every one is escaped. The page runs one script, its own file (`/app.js`): the CSP (`script-src 'self'`) allows no other, none inline and no `eval`, and that script writes words only as text. |
| A program already running as you | Nothing. It could run `kernel.py seal` itself; that includes an assistant you've given a shell or your browser. |

Checked in a real Chrome on 2026-11-17, over a made-up folder: the person's
Seal, Not now and Decline each did what they say; a page on another port
that framed it was refused by the CSP, and its form got 403 and left the
record as it was.
