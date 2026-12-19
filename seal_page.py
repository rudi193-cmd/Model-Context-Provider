"""seal_page.py: your seal, by a click, on this machine only. Python 3.9+.

    python seal_page.py --box DIR [--port N] [--no-open] [--idle MINUTES]
    python seal_page.py launcher --box DIR [--write]

It prints a link and opens it in your browser, on Home: whether anything
needs you, who can read your files now (with Stop), and what has left
lately. What waits on your seal is shown there each as what it is: a
session's actions, a page a model would be given (as it would leave,
withheld), or a model's sentence. Under each:

- **Seal**: the kernel's own `seal`, proved with your key.
- **Decline**: the kernel's own `decline`, proved with your key, and final.
- **Not now**: nothing on your record and no key; it waits, and you aren't
  told again until you bring it back.

A second page, "What you've shared", lists every page you were asked to
share and where it stands, with **Stop** under each (never given to a model
again; no key, since refusing to send only makes things safer), and what
has left, to whom and when.

Ctrl-C stops it, and so does "Close this page"; with `--idle MINUTES` it
stops itself when nobody has asked it anything for that long.

`launcher` prints a file that starts this page with a double-click, for
macOS, Windows and Linux, and says where to save each. With `--write` it
saves the one for this machine, and never over a file that differs.

This is not a door. A door hands a model's request to the runtime; this
faces only you, and it is the one place in this project that carries out a
seal. It decides nothing: the decision is your click, and the seal is the
kernel's, run by its command line exactly as if you had typed it. The key is
read by the kernel and never by this file. No door imports it
(`tests/test_doors.py` fails one that does), so no model's door can reach it.

Who can reach it, and what stops each (Willow's browse keeps the same table):

- another computer: it listens on 127.0.0.1 only;
- another website in your browser: each start makes a new secret. The link
  hands it to your browser as an HttpOnly, SameSite=Strict cookie, and every
  form carries it too; without both, 403. A form whose Origin isn't this
  page (or is missing, or `null`) gets 403;
- a website renaming itself as this machine: a Host that isn't
  127.0.0.1:PORT or localhost:PORT gets 403;
- a website framing it under a button: frame-ancestors 'none' and
  X-Frame-Options: DENY;
- words in a passage or a model's sentence: every one is escaped, and the
  page runs one script, its own file (/app.js): the CSP allows no other, none
  inline and no eval, and that script writes words only as text. It can't
  seal on its own: a click goes to the page's form, and where the key is
  in an account of its own, your word is asked in your desktop's dialog;
- a program already running as you: nothing. It could run `kernel.py seal`
  itself, so the page gives it no reach it didn't have.

It also opens the files your answers come from, at their line, and saves
your change to one on your click: only a file your box points to, where it
lives (a copy opens to read only), and never over a file that changed
since you opened it. "Your files" lists your home folder by name and size,
and what you bring in from it goes on your desk by where it lives, to open,
ask (by code, by your box, or by your own model on this machine through
its line) and put away. That is your own reach on your own files, given to
nobody the table above keeps out, and no door has a verb for it.

While it runs it leaves its port beside the box (`seal-page.json`), never
the secret, so a model's assistant can offer the person the page's address
(MCP's URL elicitation). The address alone lets nothing in: without the
cookie the person's own browser got from the link above, every request is
a 403, as from any other program.
"""

from __future__ import annotations

import hashlib
import hmac
import html
import http.cookies
import http.server
import json
import platform
import re
import secrets
import shlex
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runtime  # noqa: E402

SUBJECT = re.compile(r"proposal:[0-9a-f]{64}")
ACTS = ("seal", "seal_standing", "decline", "later", "back", "stop", "turn_on",
        "turn_off")  # fmt: skip
#: the one script the page runs: its own file, never a word inline
APP_TAG = '<script src="/app.js" defer></script>'
PAGES = ("/", "/strip", "/shared", "/status", "/promises", "/tools", "/hooks", "/hide")
#: the Workshop: everything past Home, for a person who wants to look under
#: the hood, in the order it is listed there
WORKSHOP = {"/status": "How things stand", "/shared": "What you’ve shared",
            "/tools": "What a model is offered",
            "/hooks": "What runs around your assistant",
            "/hide": "What your assistant’s shell never has",
            "/promises": "What a model can never do"}  # fmt: skip
LATELY = 5  # lines of what has left, on Home
ANSWERED = 8  # passages shown for a question the person asks
COMING = 6  # lines of each report on the coming-up card
MOST = 8192  # bytes of a form; ours are a few hundred
#: bytes of a file saved from the page: the runtime's own most, and its form
FILE_MOST = 3 * 1_000_000

HEADERS = {
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; connect-src 'self'; "
        "style-src 'self'; form-action 'self'; "
        "frame-ancestors 'none'; base-uri 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    # same-origin, not no-referrer: under no-referrer Chromium sends
    # `Origin: null` on the page's own forms (found by Willow's browse)
    "Referrer-Policy": "same-origin",
    "Cache-Control": "no-store",
}

CSS = """
:root { color-scheme: light dark; --ink: #1c1b18; --soft: #6b675e;
  --paper: #f7f4ec; --card: #fffdf7; --line: #d9d3c3; --go: #2f5d3a;
  --no: #8a2c22; --catkin: #b89a1e; }
@media (prefers-color-scheme: dark) { :root { --ink: #ece8dc; --soft: #a39d8e;
  --paper: #191815; --card: #22201c; --line: #3a372f; --go: #8fc79c;
  --no: #e39a8f; --catkin: #d9bf4f; } }
* { box-sizing: border-box; }
/* the page is as wide as its window, so a page or a report to seal is read
   whole; only running prose is kept to a line a person reads easily */
body { margin: 0; padding: 2rem clamp(1rem, 4vw, 4rem) 4rem;
  background: var(--paper); color: var(--ink);
  font: 1rem/1.5 Georgia, 'Iowan Old Style', serif; }
h1 { font-size: 1.5rem; margin: 0 0 .25rem; }
h2 { font-size: 1.1rem; margin: 0 0 .25rem; }
p { margin: .4rem 0; max-width: 46rem; }
.soft, .kind { color: var(--soft); font-size: .9rem; }
.kind { text-transform: uppercase; letter-spacing: .06em; font-size: .75rem; }
/* a seal's id or a long path in a card's prose breaks rather than widening
   the page: on a phone it scrolled sideways (seen 2026-11-20) */
.card { background: var(--card); border: 1px solid var(--line);
  border-radius: .5rem; padding: 1rem 1.25rem; margin: 1rem 0;
  overflow-wrap: anywhere; }
.note { border-left: .25rem solid var(--go); }
.note.refused { border-left-color: var(--no); }
pre, blockquote { background: var(--paper); border: 1px solid var(--line);
  border-radius: .35rem; padding: .75rem; margin: .6rem 0; overflow-x: auto;
  white-space: pre-wrap; overflow-wrap: anywhere;
  font: .85rem/1.45 ui-monospace, Menlo, Consolas, monospace; }
blockquote { font: inherit; }
/* what an assistant wrote, read as a page: its own words, never markup */
.said { max-width: 46rem; margin: .6rem 0; }
.said h2 { font-size: 1.3rem; margin: 1.2rem 0 .4rem; }
.said h3 { font-size: 1.1rem; margin: 1.2rem 0 .3rem;
  border-bottom: 1px solid var(--line); padding-bottom: .15rem; }
.said h4 { font-size: 1rem; margin: 1rem 0 .25rem; color: var(--soft); }
.said p { white-space: pre-line; }
.said ul, .said ol { margin: .4rem 0; padding-left: 1.4rem; }
.said li { margin: .3rem 0; }
.said code { background: var(--paper); border: 1px solid var(--line);
  border-radius: .25rem; padding: 0 .25rem; }
details { margin: .5rem 0; }
summary { cursor: pointer; color: var(--soft); font-size: .9rem; }
.acts { display: flex; flex-wrap: wrap; gap: .75rem 1.25rem;
  align-items: center; margin-top: .9rem; padding-top: .9rem;
  border-top: 1px solid var(--line); }
form { margin: 0; display: flex; align-items: center; gap: .5rem; }
button { font: inherit; padding: .4rem 1rem; border-radius: .35rem;
  border: 1px solid var(--line); background: var(--card); color: var(--ink);
  cursor: pointer; }
button.seal { background: var(--go); border-color: var(--go);
  color: var(--paper); font-weight: bold; }
button.decline { color: var(--no); border-color: var(--no); }
label { font-size: .85rem; color: var(--soft); }
.says { margin: .6rem 0 0; }
.file { margin: .75rem 0 0; font-size: .8rem; color: var(--soft); }
.file a.src { color: inherit; font-weight: 600; text-decoration: none; border-bottom: 1px dotted currentColor; }
.file a.src:hover { color: var(--ink, inherit); }
.file .where { opacity: .55; font-size: .72rem; margin-left: .35rem; }
.file .lacks { color: #a15c00; font-size: .78rem; margin-left: .5rem; }
.file-edit { padding: .75rem; }
.crumbs { font-size: .9rem; }
.browse li.f { display: flex; gap: .6rem; align-items: center; padding: .25rem 0;
  border-bottom: 1px solid var(--line); }
.browse li.f > a { flex: 1; }
.browse li.f .i { width: 1rem; text-align: center; color: var(--soft); }
.browse li.f form { margin: 0; }
.browse li.box > a { font-weight: 600; }
.desk-item { padding: .4rem 0; border-bottom: 1px solid var(--line); }
.desk-ask { display: flex; gap: .4rem; align-items: center; margin: .35rem 0; }
.desk-ask input[name=q] { flex: 1; }
blockquote.model { border-left-color: var(--wait); }
.editor { width: 100%; box-sizing: border-box; min-height: 60vh; resize: vertical;
  font: .85rem/1.45 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  tab-size: 4; white-space: pre; overflow: auto; padding: .75rem;
  border: 1px solid var(--line, #ccc); border-radius: .5rem; background: inherit; color: inherit; }
.editor[readonly] { opacity: .85; }
.file-edit .acts { display: flex; gap: .75rem; align-items: center; margin-top: .5rem; }
.line { margin: 0 0 .5rem; font-size: .75rem; color: var(--soft); }
nav.top { border: 0; margin: 0 0 1.5rem; padding: 0;
  justify-content: space-between; font-size: .95rem; }
a { color: inherit; }
dl { margin: .6rem 0; }
dt { color: var(--soft); font-size: .8rem; margin-top: .5rem; }
dd { margin: 0; overflow-wrap: anywhere; }
code { font: .8rem/1.4 ui-monospace, Menlo, Consolas, monospace;
  overflow-wrap: anywhere; }
table { border-collapse: collapse; width: 100%; margin: .6rem 0;
  font-size: .9rem; }
th { text-align: left; color: var(--soft); font-size: .8rem;
  font-weight: normal; }
th, td { padding: .25rem .6rem .25rem 0; vertical-align: top;
  border-bottom: 1px solid var(--line); }
td:first-child { text-align: right; padding-right: 1rem;
  font-variant-numeric: tabular-nums; }
/* Home: the catkin ring says whether anything needs you, before a word is
   read: calm and thin when nothing does, full and catkin-coloured when
   something waits (mockup 10's ring, without its script: the page has none) */
.home { display: flex; align-items: center; gap: 1.25rem; margin: 0 0 1.5rem; }
.ring { flex: none; width: 5.5rem; height: 5.5rem; border-radius: 50%;
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; border: .3rem solid var(--line);
  background: var(--card); line-height: 1.1; }
.ring b { font-size: 1.6rem; }
.ring span { font-size: .7rem; color: var(--soft); }
.ring.calm { border-color: var(--go); }
.ring.waits { border: .6rem solid var(--catkin); }
.home h1 { font-size: 1.7rem; }
.needs { border-left: .25rem solid var(--catkin); }
ul.plain { list-style: none; padding: 0; margin: .5rem 0; }
ul.plain li { padding: .45rem 0; border-bottom: 1px solid var(--line); }
ul.plain li:last-child { border-bottom: 0; }
ul.plain .acts { margin: .3rem 0 0; padding: 0; border: 0; }
nav.sub { font-size: .9rem; margin: -1rem 0 1.25rem; color: var(--soft); }
footer { margin-top: 2.5rem; }
/* the strip: one line, for a small window left open (mockup 10's Strip) */
body.strip { padding: .6rem 1rem; }
.strip p { margin: 0; max-width: none; }
/* the workspace, without its script: the ask box and the projects in a row */
.stage .core { display: flex; flex-direction: column; gap: .75rem; }
.stage .home { margin: 0; }
form.ask { display: flex; gap: .5rem; max-width: 34rem; }
form.ask input { flex: 1; min-width: 0; font: inherit; padding: .45rem .9rem;
  border: 1px solid var(--line); border-radius: 1.2rem; background: var(--card);
  color: var(--ink); }
form.ask button { border-radius: 1.2rem; }
ul.orbit { list-style: none; padding: 0; margin: 1rem 0 1.5rem; display: flex;
  flex-wrap: wrap; gap: .5rem; }
li.project, .sat { padding: .25rem .8rem; border: 1px solid var(--line);
  border-radius: 1rem; background: var(--card); font: inherit; font-size: .85rem;
  color: var(--soft); cursor: pointer; white-space: nowrap; }
li.project::before, .sat::before { content: ""; display: inline-block;
  width: .5rem; height: .5rem; border-radius: 50%; background: var(--line);
  margin-right: .45rem; vertical-align: middle; }
li.project.lit, .sat.here { color: var(--ink); border-color: var(--go); }
li.project.lit::before, .sat.here::before { background: var(--go); }
li.project.box, .sat.boxsat { color: var(--ink); font-weight: 600;
  border-radius: .4rem; border-color: var(--catkin); }
li.project.box::before, .sat.boxsat::before { border-radius: .1rem;
  background: var(--catkin); }
li.project.box a { color: inherit; text-decoration: none; }
.card.answer, .card.beside { border-left: .25rem solid var(--go); }
/* one question asked of several places: each its own column; one that holds
   nothing says 0, in the same place an answer would be */
.card.beside .cols { display: grid; gap: .8rem;
  grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr)); margin: .5rem 0; }
.card.beside .col { border-top: 2px solid var(--catkin); padding-top: .3rem; min-width: 0; }
.card.beside .col[data-place="@"] { border-top-color: var(--go); }
.card.beside .col h3 { font-size: .85rem; margin: 0 0 .25rem; }
.card.beside .none { color: var(--soft); font-style: italic; }
.card.beside blockquote { margin: .2rem 0 .5rem; font-size: .85rem; }
form.besideask { display: flex; gap: .4rem; margin-top: .4rem; }
form.besideask input[name="q"] { flex: 1; min-width: 0; }
.aim { outline: 2px dashed var(--catkin); outline-offset: 6px; }
.flash { outline: 2px solid var(--catkin); outline-offset: 4px; }
.card.pending { opacity: .8; }
p.pending { color: var(--soft); font-style: italic; }
#toast { position: fixed; left: 50%; bottom: 3.2rem; transform: translateX(-50%);
  background: var(--ink); color: var(--paper); padding: .55rem 1.1rem;
  border-radius: 1rem; max-width: min(40rem, 90vw); font-size: .9rem; opacity: 0;
  transition: opacity .25s; pointer-events: none; z-index: 90; }
#toast.show { opacity: .94; }
#toast.refused { background: var(--no); }
/* the room: mockup 10, with the page's script. Willow at the centre, the
   cards out in the air round her, the projects on the orbit */
body.roomy.size-room, body.roomy.size-strip { overflow: hidden; }
body.roomy.size-room main, body.roomy.size-room footer,
body.roomy.size-strip main, body.roomy.size-strip footer { display: none; }
body.roomy:not(.size-room) #room { display: none; }
body.roomy nav.top { position: relative; z-index: 70; }
body.roomy.size-room nav.top, body.roomy.size-strip nav.top { position: fixed;
  top: 0; left: 0; right: 0; padding: .8rem clamp(1rem, 4vw, 4rem); margin: 0; }
#room { position: fixed; inset: 0; overflow: hidden; z-index: 1;
  background: var(--paper); }
/* the projects still sit on an oval round Willow, but it isn't drawn: drawn,
   with her ring in the middle, the room looked like an eye looking back
   (the owner, 2026-12-01) */
svg.sky { display: none; }
#orbit { display: block; position: absolute; inset: 0; pointer-events: none;
  overflow: visible; }
#orbit .star { fill: var(--soft); }
#orbit .orb { fill: none; stroke: var(--soft); stroke-width: .7; }
#orbit .edge { stroke: var(--line); stroke-width: .8; opacity: .8; }
#orbit .edge.box { stroke: var(--catkin); opacity: .45; }
#orbit .edge.here { stroke: var(--go); opacity: .7; }
#orbit .edge.part { stroke-dasharray: 3 3; opacity: .55; }
#orbit .node { fill: var(--paper); stroke: var(--line); stroke-width: .8; }
#orbit .node.box { stroke: var(--catkin); }
#core { --wait: 0deg; position: absolute; z-index: 5; border-radius: 50%; display: grid;
  place-items: center; text-align: center; cursor: default;
  background: radial-gradient(circle at 38% 34%, var(--card), var(--paper) 75%);
  box-shadow: 0 0 0 1px var(--line), 0 0 40px -12px var(--go); }
#core .halo { position: absolute; inset: -9px; border-radius: 50%;
  pointer-events: none;
  background: conic-gradient(var(--catkin) 0 var(--wait), transparent var(--wait) 100%);
  -webkit-mask: radial-gradient(circle, transparent calc(50% - 5px), #000 calc(50% - 4px));
  mask: radial-gradient(circle, transparent calc(50% - 5px), #000 calc(50% - 4px)); }
#core.calm .halo { background: var(--go); opacity: .45; }
#core .tree { font: 11px/1.05 ui-monospace, Menlo, Consolas, monospace;
  color: var(--go); white-space: pre; margin-bottom: 4px; }
#core .count { font-size: 1.5rem; font-weight: bold; line-height: 1.1; }
#core.calm .count { display: none; }
#core .sub { font-size: .75rem; color: var(--soft); }
/* above the boxes and Willow, under a card you put over it */
#room form.ask { position: absolute; z-index: 8; max-width: none; margin: 0; }
.sat { position: absolute; z-index: 3; touch-action: none; }
.sat.part { font-size: .75rem; font-weight: normal; padding: .15rem .6rem; }
.sat.drag { transition: none; z-index: 60; cursor: grabbing;
  box-shadow: 0 10px 24px -10px rgba(0, 0, 0, .4); }
#core.near { outline: 2px dashed var(--go); outline-offset: 10px; }
#room .air.k-project { border-left: 3px solid var(--go); }
#room .air.k-project .part { margin-top: .8rem; padding-top: .6rem;
  border-top: 1px solid var(--line); }
#room .air.k-project .part .kind { margin: 0 0 .3rem; }
#room .card.air { position: absolute; z-index: 10; width: 300px; margin: 0;
  padding: .55rem .8rem .7rem; font-size: .9rem; cursor: grab;
  touch-action: none; max-height: 72vh; overflow: auto;
  box-shadow: 0 10px 30px -14px rgba(0, 0, 0, .35);
  transition: left .52s, top .52s, opacity .52s, transform .52s, width .3s; }
#room .card.air.open { width: 460px; z-index: 20; }
#room .card.air.drag { transition: none; cursor: grabbing; z-index: 60;
  box-shadow: 0 18px 40px -12px rgba(0, 0, 0, .45); }
#room .air:not(.open) > :where(:not(.cardbar, .kind, h2, .says, .acts, .pending, .lead)) { display: none; }
#room .air:not(.open) .acts form:has(button.decline) { display: none; }
#room .air.k-lately:not(.open) > ul.plain { display: block; }
#room .air.k-lately:not(.open) ul.plain li:nth-child(n+3) { display: none; }
#room .air:not(.open) blockquote.lead { max-height: 4.5em; overflow: hidden; }
#room .card.air.beside { width: 420px; }
#room .card.air.beside.open { width: 620px; }
#room .air.beside:not(.open) > .cols { display: grid; }
#room .air.beside:not(.open) > form.besideask { display: flex; }
#room .air.beside:not(.open) .said.more { display: none; }
#room .air.beside:not(.open) .col blockquote { max-height: 4.5em; overflow: hidden; }
#room .air h2 { font-size: 1rem; }
#room .air .says { font-size: .85rem; margin-top: .35rem; }
#room .air .acts { margin-top: .5rem; padding-top: .5rem; gap: .5rem; }
#room .air button { padding: .25rem .7rem; font-size: .85rem; }
#room .air ul.plain li { padding: .3rem 0; font-size: .85rem; }
#room .air.k-waits { border-left: .25rem solid var(--catkin); }
#room .air.k-answer, #room .air.k-reading { border-left: .25rem solid var(--go); }
#room .air.k-lately { border-left: .25rem solid var(--line); }
.cardbar { float: right; display: flex; gap: .2rem; margin: -.15rem -.35rem .2rem .5rem; }
#room .cardbar button { border: 0; background: none; color: var(--soft);
  font-size: .75rem; padding: .1rem .3rem; cursor: pointer; }
#room .cardbar button:hover { color: var(--ink); text-decoration: underline; }
#aside { position: absolute; right: 0; top: 80px; bottom: 80px; width: 30px;
  display: flex; flex-direction: column; gap: 6px; align-items: flex-end; z-index: 8; }
.spine { writing-mode: vertical-rl; transform: rotate(180deg); font: inherit;
  font-size: .72rem; color: var(--soft); background: var(--card);
  border: 1px solid var(--line); border-right: 0; border-radius: 6px 0 0 6px;
  padding: .6rem .25rem; max-height: 10rem; overflow: hidden;
  white-space: nowrap; text-overflow: ellipsis; cursor: pointer; }
.spine:hover { color: var(--ink); }
#sizes { position: fixed; top: .8rem; left: 50%; transform: translateX(-50%);
  z-index: 75; display: flex; gap: 2px; background: var(--paper);
  border: 1px solid var(--line); border-radius: 1rem; padding: 2px; }
#sizes button { font: inherit; font-size: .8rem; border: 0; background: none;
  color: var(--soft); padding: .2rem .8rem; border-radius: .8rem; cursor: pointer; }
#sizes button.on { background: var(--card); color: var(--ink);
  box-shadow: 0 0 0 1px var(--line); }
#stripbar { position: fixed; left: 0; right: 0; bottom: 0; height: 2.5rem;
  display: flex; align-items: center; gap: 1rem; padding: 0 1.25rem;
  background: var(--card); border-top: 1px solid var(--line); font-size: .9rem;
  transform: translateY(100%); transition: transform .52s; cursor: pointer; z-index: 65; }
body.size-strip #stripbar { transform: none; }
body.roomy.size-strip::after { content: "Folded to the strip below: click it, or press 1.";
  position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%);
  color: var(--soft); font-size: .9rem; }
#stripbar .sep { color: var(--soft); }
#stripbar .go { margin-left: auto; color: var(--soft); font-size: .8rem; }
body.roomy.size-project main, body.roomy.size-project footer { display: none; }
body.roomy.size-project { overflow: hidden; }
body.roomy.size-project nav.top { position: fixed; top: 0; left: 0; right: 0;
  padding: .8rem clamp(1rem, 4vw, 4rem); margin: 0; }
body.roomy.size-project #room { display: block; }
body.size-project #room .air, body.size-project .sat, body.size-project #orbit,
body.size-project #aside { display: none; }
body:not(.size-project) #projectroom { display: none; }
#projectroom { position: absolute; top: 4.5rem; bottom: 4.5rem; left: 50%;
  transform: translateX(-50%); width: min(720px, calc(100% - 300px));
  overflow: auto; padding: 0 .5rem 1rem; z-index: 12; }
#projectroom .back { border: 0; background: none; color: var(--soft);
  padding: 0; margin: 0 0 .75rem; cursor: pointer; font-size: .9rem; }
#projectroom .back:hover { color: var(--ink); text-decoration: underline; }
.projecthead h1 { margin: 0; }
.projecthead { margin: 0 0 1rem; }
form.add { display: flex; gap: .5rem; margin-top: .75rem; }
form.add input { flex: 1; min-width: 0; font: inherit; padding: .4rem .7rem;
  border: 1px solid var(--line); border-radius: .35rem; background: var(--paper);
  color: var(--ink); }
li.done { color: var(--soft); text-decoration: line-through; }
body.size-project #core .tree, body.size-project #core .sub { display: none; }
#where { position: fixed; left: clamp(1rem, 4vw, 4rem); bottom: .8rem;
  font-size: .75rem; color: var(--soft); max-width: min(34%, 26rem); z-index: 7; }
body:not(.size-room) #where { display: none; }
@media (prefers-reduced-motion: reduce) {
  #room .card.air, .sat, #stripbar, #toast { transition: none; } }
"""

#: the page's own script, served as /app.js and nothing else: the CSP lets no
#: other script run, inline or from anywhere else
APP_JS = r"""// app.js: the workspace's own script, and the only one the page runs.
// Mockup 10's room (2026-11-13: Jarvis and Sonique), over the real page:
// Willow at the centre with the ring of what needs you, your projects on
// the orbit, and the page's own cards out in the air round her: small
// until you pull one apart, dragged where you like, a card you only read
// flicked to the edge. Three sizes: the room, the list (the page as it is
// without this script) and the strip. Words from your files are only ever
// the page's own escaped HTML or text; nothing here can seal: a click on
// Sign is the page's own form, and your word, where it is asked, is asked
// in your desktop's own dialog.
"use strict";
(function () {
  var AIR = 5; // cards you only read, in the air at once; never counts one that waits on you
  var ANG = [-150, -30, 30, 150, -90, -120, -60, 120, 60];
  var SIZES = ["room", "list", "strip"]; // and "project", opened from the orbit
  var project = ""; // the project open in its own room, by its folder
  var busy = 0;
  var seen = "";
  var size = "room";
  var cards = []; // {slot, el, waits, aside, ws}
  var placed = {}; // slot -> {x, y}, where you left a card
  var asideSlots = {};
  // the lit projects already say who can read; what left is for looking up:
  // both start at the edge, one click from coming out
  var QUIET = { reading: true, lately: true };
  var room;

  function $(s, el) { return (el || document).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  document.documentElement.classList.add("js");
  try {
    size = SIZES.indexOf(sessionStorage.getItem("size")) >= 0 ? sessionStorage.getItem("size") : "room";
    placed = JSON.parse(sessionStorage.getItem("placed") || "{}");
    asideSlots = JSON.parse(sessionStorage.getItem("aside") || "{}");
  } catch (e) { /* a private window keeps nothing: the room opens as new */ }
  function keep() {
    try {
      sessionStorage.setItem("size", size);
      sessionStorage.setItem("placed", JSON.stringify(placed));
      sessionStorage.setItem("aside", JSON.stringify(asideSlots));
    } catch (e) { /* nothing kept */ }
  }

  function toast(text, refused) {
    var t = $("#toast");
    if (!t) {
      t = el("div");
      t.id = "toast";
      t.setAttribute("role", "status");
      document.body.appendChild(t);
    }
    t.textContent = text;
    t.className = refused ? "show refused" : "show";
    clearTimeout(toast.t);
    toast.t = setTimeout(function () { t.className = t.className.replace("show", ""); }, 6000);
  }

  // ── which card is which, so a card keeps its place when the page looks again
  function slotOf(card) {
    if (card.classList.contains("project")) return "project:" + card.dataset.folder;
    if (card.classList.contains("needs")) {
      var s = $('input[name="subject"]', card);
      return "seal:" + (s ? s.value : "");
    }
    if (card.classList.contains("answer")) return "ask:" + ($("h2", card) || {}).textContent;
    if (card.classList.contains("beside")) return "beside:" + card.dataset.q + "|" + card.dataset.places;
    var kind = ($(".kind", card) || {}).textContent || "";
    if (kind.indexOf("Who can read") === 0) return "reading";
    if (kind.indexOf("What has left") === 0) return "lately";
    if (kind.indexOf("Coming up") === 0) return "coming";
    if ($("details", card) && !kind) return "later";
    return "card:" + kind;
  }
  function looksOf(slot) {
    return slot.indexOf("seal:") === 0 ? "k-waits"
      : slot.indexOf("ask:") === 0 || slot.indexOf("beside:") === 0 ? "k-answer"
      : slot.indexOf("project:") === 0 ? "k-project"
      : slot === "reading" ? "k-reading" : slot === "lately" || slot === "coming" ? "k-lately" : "k-other";
  }

  // ── the room: Willow, the orbit, the ask, the edge, the sizes, the strip
  function build() {
    room = el("div");
    room.id = "room";
    // the sky is the page's own empty svg, moved in: its namespace is taken
    // from it, so no address is written in this script
    var orbit = $("svg.sky") || el("div");
    orbit.id = "orbit";
    SVG = orbit.namespaceURI;
    var core = el("div");
    core.id = "core";
    core.title = "Double-click to fold: the room, the list, the strip";
    core.appendChild(el("div", "halo"));
    var inner = el("div");
    inner.appendChild(el("div", "tree", "  ⌇⌇⌇\n ⌇⌇⌇⌇⌇\n⌇⌇ ┃ ⌇⌇"));
    inner.appendChild(el("div", "count"));
    inner.appendChild(el("div", "sub"));
    core.appendChild(inner);
    core.addEventListener("dblclick", function () { setSize(size === "room" ? "list" : size === "list" ? "strip" : "room"); });
    var aside = el("div");
    aside.id = "aside";
    aside.title = "Set aside: click one to bring it back";
    room.appendChild(orbit);
    room.appendChild(core);
    room.appendChild(aside);
    document.body.appendChild(room);

    var sizes = el("div");
    sizes.id = "sizes";
    [["room", "Room", "1"], ["list", "List", "2"], ["strip", "Strip", "3"]].forEach(function (s) {
      var b = el("button", "", s[1]);
      b.type = "button";
      b.dataset.size = s[0];
      b.title = "Key " + s[2];
      b.addEventListener("click", function () { setSize(s[0]); });
      sizes.appendChild(b);
    });
    document.body.appendChild(sizes);

    var strip = el("div");
    strip.id = "stripbar";
    strip.title = "Click to unfold";
    strip.addEventListener("click", function () { setSize("room"); });
    document.body.appendChild(strip);

    var where = el("div");
    where.id = "where";
    where.textContent = "Click a project, or drag it onto Willow, to bring it out; Go in to work in it. Drag a card. Drop what you asked on a box, or one box on another, to ask them beside each other. Double-click one to pull it apart. Flick a card you only read to the edge. Nothing is allowed but by your click.";
    document.body.appendChild(where);
  }

  // what the page says, into the room: the head, the projects, the cards
  function fill() {
    var main = $("main");
    if (!main || !room) return;
    var home = $(".stage", main);
    var core = $("#core");
    var n = parseInt((($(".ring b", main) || {}).textContent || "0"), 10) || 0;
    var head = ($("h1", main) || {}).textContent || "";
    $(".count", core).textContent = String(n);
    $(".sub", core).textContent = n ? (n === 1 ? "needs you" : "need you") : "Nothing needs you";
    core.classList.toggle("calm", !n);
    core.style.setProperty("--wait", (n ? Math.min(n / 5, 1) * 360 : 0) + "deg");
    core.title = head + " Double-click to fold.";

    // the ask: the page's own form, moved into the room
    var ask = home && $("form.ask", home);
    var oldAsk = $("form.ask", room);
    if (ask && !oldAsk) room.appendChild(ask);
    else if (ask && oldAsk && ask !== oldAsk) ask.parentNode.removeChild(ask);

    // the projects, as satellites
    $$(".sat", room).forEach(function (s) { s.parentNode.removeChild(s); });
    $$("li.project", main).forEach(function (li) {
      var s = el("button", "sat" + (li.classList.contains("lit") ? " here" : ""), li.textContent);
      s.type = "button";
      s.title = li.title;
      s.dataset.folder = li.dataset.box ? "box:" + li.dataset.box : li.dataset.folder;
      if (li.dataset.box) s.classList.add("boxsat");
      s.dataset.weight = li.dataset.files || "0";
      grabSat(s);
      room.appendChild(s);
      // a box's parts hang off it, each on its own line
      (li.dataset.parts ? li.dataset.parts.split("|") : []).forEach(function (p) {
        var bits = p.split(":");
        var c = el("button", "sat boxsat part", bits[0]);
        c.type = "button";
        c.title = bits[0] + ": a part of " + li.dataset.box;
        c.dataset.folder = s.dataset.folder;
        c.dataset.parent = s.dataset.folder;
        c.dataset.node = s.dataset.folder + "/" + bits[0];
        c.dataset.weight = bits[1] || "0";
        grabSat(c);
        room.appendChild(c);
      });
    });

    // the cards: copies of the page's own, small until pulled apart; what
    // you asked and the projects you brought out stay in the air
    var mine = function (c) { return c.slot.indexOf("ask:") === 0 || c.slot.indexOf("project:") === 0; };
    var kept = cards.filter(mine);
    cards.forEach(function (c) {
      if (mine(c)) return;
      if (c.el.parentNode) c.el.parentNode.removeChild(c.el);
      if (c.spine && c.spine.parentNode) c.spine.parentNode.removeChild(c.spine);
    });
    cards = kept;
    kept.forEach(function (c) { if (c.slot.indexOf("project:") === 0) projectCard(c.el.dataset.folder); });
    $$("section.card", main).forEach(function (sec) {
      if (sec.classList.contains("note")) {
        toast(sec.textContent, sec.classList.contains("refused"));
        return;
      }
      if (sec.classList.contains("answer")) return; // asked here: already in the air
      add(sec.cloneNode(true), false);
    });
    strip();
    layout();
  }

  function strip() {
    var bar = $("#stripbar");
    if (!bar) return;
    var head = ($("main h1") || {}).textContent || "";
    var lit = $$("li.project.lit").length;
    bar.textContent = "";
    bar.appendChild(el("b", "", head.replace(/\.$/, "")));
    bar.appendChild(el("span", "sep", "·"));
    bar.appendChild(el("span", "", lit ? lit + (lit === 1 ? " project an assistant can read" : " projects an assistant can read") : "no assistant can read your files"));
    bar.appendChild(el("span", "go", "click to unfold · 1 2 3"));
  }

  // a card into the air: its bar (open, set aside), its gestures
  function add(sec, fromCore) {
    var slot = slotOf(sec);
    var waits = slot.indexOf("seal:") === 0;
    sec.classList.add("air", looksOf(slot));
    $$("[data-wired]", sec).forEach(function (f) { delete f.dataset.wired; });
    $$("button.aside", sec).forEach(function (b) { b.parentNode.removeChild(b); });
    var bar = el("div", "cardbar");
    var open = el("button", "", "open");
    open.type = "button";
    open.addEventListener("click", function (ev) { ev.stopPropagation(); pull(sec); });
    bar.appendChild(open);
    if (!waits) {
      var off = el("button", "", "set aside");
      off.type = "button";
      off.addEventListener("click", function (ev) { ev.stopPropagation(); setAside(c, true); });
      bar.appendChild(off);
    }
    sec.insertBefore(bar, sec.firstChild);
    // small, a card shows its first passage: the rest when pulled apart
    var lead = $("p.file", sec);
    if (lead && slot.indexOf("ask:") === 0) {
      lead.classList.add("lead");
      var quote = $("blockquote", sec);
      if (quote) quote.classList.add("lead");
    }
    room.appendChild(sec);
    var c = { slot: slot, el: sec, waits: waits, aside: false, ws: placed[slot] || null };
    if (fromCore) {
      sec.style.left = room.clientWidth / 2 - 150 + "px";
      sec.style.top = room.clientHeight / 2 - 40 + "px";
      sec.style.opacity = "0";
      sec.style.transform = "scale(.3)";
    }
    cards.push(c);
    grab(c);
    var bf = sec.classList.contains("beside") && $("form.besideask", sec);
    if (bf) bf.addEventListener("submit", function (ev) {
      ev.preventDefault();
      askBeside(bf.elements.q.value.trim(), (sec.dataset.places || "").split("|").filter(Boolean), [sec]);
    });
    var quiet = asideSlots[slot] !== undefined ? asideSlots[slot] : QUIET[slot];
    if (quiet && !waits) setAside(c, true, true);
    var air = cards.filter(function (o) { return !o.aside && !o.waits; });
    if (air.length > AIR) setAside(air[0] === c ? air[1] : air[0], true, true);
    wireActs();
    load(sec);
    return c;
  }

  // a card the page fills after it opens (the reports read the whole folder)
  var loaded = {};
  function load(sec) {
    var from = sec.dataset.load;
    if (!from) return;
    var put = function (html) {
      var got = new DOMParser().parseFromString(html, "text/html").body.firstElementChild;
      if (!got) return;
      $$(":scope > :not(.cardbar)", sec).forEach(function (n) { sec.removeChild(n); });
      Array.prototype.slice.call(got.childNodes).forEach(function (n) { sec.appendChild(n); });
      delete sec.dataset.load;
      layout();
    };
    if (loaded[from]) return put(loaded[from]);
    fetch(from, { headers: { "X-Want": "json" }, credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (got) { if (got) { loaded[from] = got.html; put(got.html); } })
      .catch(function () {});
  }

  function pull(sec) {
    sec.classList.toggle("open");
    var b = $(".cardbar button", sec);
    if (b) b.textContent = sec.classList.contains("open") ? "close" : "open";
    layout();
  }

  // a project, brought out: first a small card in the air (where it stands,
  // Go in); pulled apart, its to-do, its shelf, Stop; Go in, its own room
  function openProject(s) {
    return projectCard(s.dataset.folder, true);
  }

  function goIn(folder) {
    project = folder;
    setSize("project");
    return showProject();
  }

  // a project is a folder an assistant asked from, or ("box:NAME") one of
  // the boxes the person set up, with its parts
  function urlOf(key) {
    return key.indexOf("box:") === 0
      ? "/box?p=" + encodeURIComponent(key.slice(4))
      : "/project?f=" + encodeURIComponent(key);
  }

  function projectCard(folder, bring) {
    return fetch(urlOf(folder), { credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.text() : null; })
      .then(function (text) {
        var main = text && $("main", new DOMParser().parseFromString(text, "text/html"));
        if (!main) return;
        var have = cards.filter(function (c) { return c.slot === "project:" + folder; })[0];
        var sec = have ? have.el : el("section", "card project");
        sec.dataset.folder = folder;
        $$(":scope > :not(.cardbar)", sec).forEach(function (n) { sec.removeChild(n); });
        sec.appendChild(el("p", "kind", folder.indexOf("box:") === 0 ? "Your box" : "Project"));
        sec.appendChild(el("h2", "", (($(".projecthead h1", main) || {}).textContent) || folder));
        sec.appendChild(el("p", "says", (($(".projecthead .says", main) || {}).textContent) || ""));
        var acts = el("div", "acts");
        var go = el("button", "", "Go in");
        go.type = "button";
        go.title = "Open the project as a room of its own";
        go.addEventListener("click", function (ev) { ev.stopPropagation(); goIn(folder); });
        acts.appendChild(go);
        sec.appendChild(acts);
        $$("section.card", main).forEach(function (part) {
          if (part.classList.contains("note")) return;
          if (part.classList.contains("needs")) return; // already in the air, as its own card
          var div = el("div", "part");
          Array.prototype.slice.call(part.childNodes).forEach(function (n) { div.appendChild(n); });
          sec.appendChild(div);
        });
        if (have) {
          wireActs();
          if (bring && have.aside) setAside(have, false);
          layout();
          return;
        }
        if (!bring) return;
        add(sec, true);
        requestAnimationFrame(function () { requestAnimationFrame(layout); });
      })
      .catch(function () { toast("The project couldn't be opened just now.", true); });
  }

  // a project dragged onto Willow comes out as its card; let go anywhere
  // else, it stays where you put it, and the others make room
  function grabSat(s) {
    var sx, sy, ox, oy, moved = false;
    s.addEventListener("pointerdown", function (ev) {
      if (size !== "room") return;
      s.setPointerCapture(ev.pointerId);
      sx = ev.clientX; sy = ev.clientY; ox = s.offsetLeft; oy = s.offsetTop; moved = false;
      s.classList.add("drag");
    });
    s.addEventListener("pointermove", function (ev) {
      if (!s.classList.contains("drag")) return;
      var dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      if (!moved) return;
      var n = nodes[keyOf(s)];
      if (n) {
        n.drag = true;
        n.x = ev.clientX; n.y = ev.clientY; n.vx = 0; n.vy = 0;
      } else {
        s.style.left = ox + dx + "px";
        s.style.top = oy + dy + "px";
      }
      $("#core").classList.toggle("near", over(ev));
      aim(ev, s);
    });
    s.addEventListener("pointerup", function (ev) {
      if (!s.classList.contains("drag")) return;
      s.classList.remove("drag");
      $("#core").classList.remove("near");
      aim(null);
      var n = nodes[keyOf(s)];
      if (n) n.drag = false;
      if (moved) {
        if (over(ev)) {
          openProject(s);
          if (n) n.held = null; // back to its own place on the orbit
        } else if (besideDrop(s, ev)) {
          if (n) n.held = null; // asked beside: back to its place
        } else if (n) {
          hold(n);
        }
        if (!n) layout();
      }
    });
    s.addEventListener("click", function (ev) {
      if (moved) { moved = false; ev.preventDefault(); return; }
      openProject(s);
    });
  }
  function over(ev) {
    var r = $("#core").getBoundingClientRect();
    return ev.clientX >= r.left - 20 && ev.clientX <= r.right + 20 && ev.clientY >= r.top - 20 && ev.clientY <= r.bottom + 20;
  }

  // ── asked beside each other (mockup 10): drop what you asked on one of
  // your boxes, a box on what you asked, or one box on another, and the
  // one question is asked of each, each answer its own column. A place
  // that holds nothing says 0. By code: no model is asked.
  function placesOf(t) {
    if (!t) return null;
    if (t.classList.contains("sat")) {
      var k = keyOf(t) || "";
      return k.indexOf("box:") === 0 ? { q: "", places: [k.slice(4)] } : null;
    }
    if (t.classList.contains("beside")) {
      return { q: t.dataset.q || "", places: (t.dataset.places || "").split("|").filter(Boolean) };
    }
    if (t.classList.contains("answer")) return { q: (($("h2", t) || {}).textContent) || "", places: ["@"] };
    var f = t.dataset.folder || "";
    if (t.classList.contains("project") && f.indexOf("box:") === 0) return { q: "", places: [f.slice(4)] };
    return null;
  }
  function under(ev, self) {
    var at = document.elementsFromPoint(ev.clientX, ev.clientY);
    for (var i = 0; i < at.length; i++) {
      if (self.contains(at[i])) continue;
      var t = at[i].closest(".sat, section.card");
      if (t && t !== self && !t.classList.contains("needs")) return t;
    }
    return null;
  }
  function joined(self, t) {
    var a = placesOf(self), b = placesOf(t);
    if (!a || !b) return null;
    var places = b.places.concat(a.places).filter(function (p, i, all) { return all.indexOf(p) === i; });
    places.sort(function (x, y) { return (y === "@") - (x === "@"); }); // your files first
    return places.length > 1 ? { q: a.q || b.q, places: places } : null;
  }
  var aimed = null;
  function aim(ev, self) { // the place it would be asked beside, lit while you hold it there
    var t = ev ? under(ev, self) : null;
    t = t && joined(self, t) ? t : null;
    if (aimed === t) return;
    if (aimed) aimed.classList.remove("aim");
    aimed = t;
    if (t) t.classList.add("aim");
  }
  function besideDrop(self, ev) {
    var t = under(ev, self), j = t && joined(self, t);
    if (!j) return false; // over nothing that can be asked: only a move
    askBeside(j.q, j.places, [t, self].filter(function (e) { return e.classList.contains("beside"); }));
    return true;
  }
  function askBeside(q, places, gone) {
    var url = "/beside?q=" + encodeURIComponent(q || "")
      + places.map(function (p) { return "&b=" + encodeURIComponent(p); }).join("");
    fetch(url, { headers: { "X-Want": "json" }, credentials: "same-origin" })
      .then(function (r) { return r.json(); })
      .then(function (got) {
        var sec = new DOMParser().parseFromString(got.html, "text/html").body.firstElementChild;
        if (!sec) return;
        cards.slice().forEach(function (c) { // the cards it grew from, and one asked the same
          if ((gone || []).indexOf(c.el) < 0 && c.slot !== slotOf(sec)) return;
          if (c.el.parentNode) c.el.parentNode.removeChild(c.el);
          if (c.spine && c.spine.parentNode) c.spine.parentNode.removeChild(c.spine);
          cards.splice(cards.indexOf(c), 1);
        });
        add(sec, true);
        requestAnimationFrame(function () { requestAnimationFrame(layout); });
      })
      .catch(function () { toast("These couldn't be asked beside each other just now.", true); });
  }

  function showProject() {
    if (!project) return Promise.resolve();
    var pane = $("#projectroom");
    if (!pane) {
      pane = el("div");
      pane.id = "projectroom";
      room.appendChild(pane);
    }
    return fetch(urlOf(project), { credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.text() : null; })
      .then(function (text) {
        if (!text) return;
        var main = $("main", new DOMParser().parseFromString(text, "text/html"));
        if (!main) return;
        $$("section.note", main).forEach(function (n) {
          toast(n.textContent, n.classList.contains("refused"));
          n.parentNode.removeChild(n);
        });
        pane.textContent = "";
        var back = el("button", "back", "\u2190 Back to the room");
        back.type = "button";
        back.addEventListener("click", function () { setSize("room"); });
        pane.appendChild(back);
        Array.prototype.slice.call(main.childNodes).forEach(function (n) { pane.appendChild(n); });
        wireActs();
      })
      .catch(function () { toast("The project couldn't be opened just now.", true); });
  }

  // ── set aside, and back: a spine at the right edge
  function setAside(c, on, quiet) {
    if (c.waits) return; // one that waits on you has Not now, which is yours to say
    c.aside = on;
    if (on) {
      asideSlots[c.slot] = true;
      c.ws = null;
      delete placed[c.slot];
      var spine = el("button", "spine", (($("h2", c.el) || $(".kind", c.el) || {}).textContent) || "a card");
      spine.type = "button";
      spine.title = "Bring it back";
      if (c.spine && c.spine.parentNode) c.spine.parentNode.removeChild(c.spine);
      c.spine = spine;
      spine.addEventListener("click", function () {
        setAside(c, false);
        var air = cards.filter(function (o) { return !o.aside && !o.waits && o !== c; });
        if (air.length >= AIR) setAside(air[0], true, true);
      });
      $("#aside").appendChild(spine);
      if (!quiet) toast("Set aside, at the edge of the page. Nothing was done.");
    } else {
      asideSlots[c.slot] = false; // brought out by you: it stays out
      if (c.spine && c.spine.parentNode) c.spine.parentNode.removeChild(c.spine);
      c.spine = null;
    }
    keep();
    layout();
  }

  // ── grab, drag, flick, open
  function grab(c) {
    var e = c.el;
    var sx, sy, ox, oy, moved, trail, last = 0;
    e.addEventListener("pointerdown", function (ev) {
      if (size !== "room" || ev.target.closest("a,button,input,label,summary,select,textarea")) return;
      e.setPointerCapture(ev.pointerId);
      sx = ev.clientX; sy = ev.clientY; ox = e.offsetLeft; oy = e.offsetTop; moved = false;
      trail = [[ev.clientX, ev.clientY, performance.now()]];
      e.classList.add("drag");
    });
    e.addEventListener("pointermove", function (ev) {
      if (!e.classList.contains("drag")) return;
      var dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      e.style.left = ox + dx + "px";
      e.style.top = oy + dy + "px";
      trail.push([ev.clientX, ev.clientY, performance.now()]);
      if (trail.length > 6) trail.shift();
      if (moved) aim(ev, e);
    });
    e.addEventListener("pointerup", function (ev) {
      if (!e.classList.contains("drag")) return;
      e.classList.remove("drag");
      aim(null);
      if (!moved) {
        var t = performance.now();
        if (t - last < 400) { last = 0; pull(e); } else last = t;
        return;
      }
      if (besideDrop(e, ev)) return; // dropped on a box, or a box's card
      var tn = performance.now();
      // a flick is still moving when it is let go: held still first, it is put down
      var recent = trail.filter(function (p) { return tn - p[2] < 90; });
      var a = recent[0], b = trail[trail.length - 1];
      var vx = recent.length > 1 ? (b[0] - a[0]) / Math.max(16, b[2] - a[2]) : 0;
      if (Math.abs(vx) > 1.1 && !c.waits) return setAside(c, true); // a flick
      c.ws = { x: e.offsetLeft, y: e.offsetTop };
      placed[c.slot] = c.ws;
      keep();
    });
  }

  // ── where things go
  function place(e, x, y, w, h) {
    e.style.left = x + "px";
    e.style.top = y + "px";
    if (w != null) { e.style.width = w + "px"; e.style.height = h + "px"; }
  }
  // the sky behind the room, in light lines as a plot or a star chart draws
  // them: orbits at several sizes and tilts (never one oval round Willow,
  // which read as an eye), a hairline from Willow to each box and project,
  // and a scatter of points thicker towards the middle, for depth
  var SVG = ""; // the svg namespace, from the page's own svg (build)
  // an object's own names, spelled out by hand: this page's source never
  // names the key's word after a dot, not even in a builtin's name
  function names(o) {
    var out = [];
    for (var n in o) if (Object.prototype.hasOwnProperty.call(o, n)) out.push(n);
    return out;
  }
  function svg(tag, cls, at) {
    var n = document.createElementNS(SVG, tag);
    if (cls) n.setAttribute("class", cls);
    names(at).forEach(function (k) { n.setAttribute(k, at[k]); });
    return n;
  }
  function sky(w, h, cx, cy, RX, RY) {
    var s = $("#orbit");
    if (!s || !SVG) return;
    s.setAttribute("viewBox", "0 0 " + w + " " + h);
    s.setAttribute("width", w);
    s.setAttribute("height", h);
    s.textContent = "";
    // the same points every time: a small seeded generator, not Math.random
    var seed = 7;
    var rnd = function () { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    // two arms, wound loosely out from the middle, and a little dust off them
    for (var i = 0; i < 150; i++) {
      var arm = i % 2, t = Math.pow(rnd(), 0.7);
      var a = arm * Math.PI + t * 3.4 + (rnd() - 0.5) * 0.9;
      var d = 0.12 + t * 1.05;
      var x = cx + Math.cos(a) * RX * d + (rnd() - 0.5) * 30;
      var y = cy + Math.sin(a) * RY * d * 0.8 + (rnd() - 0.5) * 24;
      if (x < 0 || y < 0 || x > w || y > h) continue;
      s.appendChild(svg("circle", "star", { cx: x.toFixed(1), cy: y.toFixed(1),
        r: (0.5 + rnd() * 1.1).toFixed(2), opacity: (0.12 + (1 - t) * 0.4 * rnd()).toFixed(2) }));
    }
    // orbits: each its own size and tilt, the outer ones fainter, some broken
    [[0.34, -14, 0.5, ""], [0.58, 9, 0.38, "2 6"], [0.8, -5, 0.3, ""], [1.0, 12, 0.22, "1 5"],
     [1.18, -9, 0.14, ""]].forEach(function (o) {
      s.appendChild(svg("ellipse", "orb", { cx: cx, cy: cy, rx: (RX * o[0]).toFixed(1),
        ry: (RY * o[0] * 0.86).toFixed(1), opacity: o[2], "stroke-dasharray": o[3],
        transform: "rotate(" + o[1] + " " + cx + " " + cy + ")" }));
    });
    // the edges are their own layer, drawn again as the nodes move
    s.appendChild(svg("g", "edges", {}));
  }

  // ── the boxes as a graph: each a node weighted by how much it holds, on a
  // spring to its place (round Willow, or round the box it is a part of),
  // the nodes pushing each other apart, the whole drifting slowly round.
  // Drag one: the others make room; let go: it stays where you put it.
  var nodes = {}; // key -> {x, y, vx, vy, m, el, parent, a, held, drag}
  var world = null, running = false, spin = 0, last = 0;
  var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  function keyOf(s) { return s.dataset.node || s.dataset.folder; }
  function weigh(s) { return 1 + Math.log(1 + (parseInt(s.dataset.weight || "0", 10) || 0)) / 2.2; }

  function graph(cx, cy, RX, RY) {
    world = { cx: cx, cy: cy, RX: RX, RY: RY };
    var sats = $$(".sat", room), live = {};
    var tops = sats.filter(function (s) { return !s.dataset.parent; });
    tops.forEach(function (s, i) {
      var k = keyOf(s), a = -Math.PI / 2 + i * (2 * Math.PI / tops.length) + Math.PI / tops.length;
      var n = nodes[k] || (nodes[k] = { x: cx + RX * Math.cos(a), y: cy + RY * Math.sin(a), vx: 0, vy: 0 });
      n.el = s; n.m = weigh(s); n.parent = null; n.a = a; live[k] = n;
      s.style.fontSize = (0.78 + (n.m - 1) * 0.12).toFixed(2) + "rem";
    });
    var kids = {};
    sats.forEach(function (s) {
      var p = s.dataset.parent;
      if (!p || !nodes[p]) return;
      var k = keyOf(s), j = (kids[p] = (kids[p] || 0) + 1);
      var n = nodes[k] || (nodes[k] = { x: nodes[p].x + 30 * Math.cos(j), y: nodes[p].y + 30 * Math.sin(j), vx: 0, vy: 0 });
      n.el = s; n.m = weigh(s) * 0.7; n.parent = p; n.j = j - 1; live[k] = n;
    });
    names(kids).forEach(function (p) { nodes[p].kids = kids[p]; });
    names(nodes).forEach(function (k) { if (!live[k]) delete nodes[k]; });
    if (!running) { running = true; last = 0; requestAnimationFrame(step); }
  }

  // where a node would rest: its own place on the orbit, turning slowly, or
  // where the person put it; a part, a little way out from its box
  function rest(n) {
    var w = world;
    if (!n.parent) {
      var a = (n.held ? n.held.a : n.a) + spin, d = n.held ? n.held.d : 1;
      return { x: w.cx + w.RX * d * Math.cos(a), y: w.cy + w.RY * d * Math.sin(a) };
    }
    var p = nodes[n.parent];
    if (n.held) return { x: p.x + n.held.dx, y: p.y + n.held.dy };
    var out = Math.atan2(p.y - w.cy, p.x - w.cx);
    var b = out + (n.j - ((p.kids || 1) - 1) / 2) * 0.75, len = 62 + 10 * n.m;
    return { x: p.x + len * Math.cos(b), y: p.y + len * Math.sin(b) };
  }

  // let go somewhere: that is its place now, turning with the rest
  function hold(n) {
    var w = world;
    if (!w) return;
    if (n.parent && nodes[n.parent]) {
      n.held = { dx: n.x - nodes[n.parent].x, dy: n.y - nodes[n.parent].y };
      return;
    }
    var ux = (n.x - w.cx) / w.RX, uy = (n.y - w.cy) / w.RY;
    n.held = { a: Math.atan2(uy, ux) - spin, d: Math.max(0.45, Math.min(1.15, Math.hypot(ux, uy))) };
  }

  function step(t) {
    if (size !== "room" || document.hidden || !world) { running = false; return; }
    var dt = last ? Math.min(48, t - last) : 16;
    last = t;
    if (!still) spin += dt * 0.000012; // once round in about nine minutes
    var w = world, list = names(nodes).map(function (k) { return nodes[k]; });
    list.forEach(function (n) {
      if (n.drag) return;
      var r = rest(n), fx = (r.x - n.x) * 0.02, fy = (r.y - n.y) * 0.02;
      list.forEach(function (o) { // the others push it away, harder close to
        if (o === n || o.drag) return; // the one in your hand doesn't: it can land on another
        var dx = n.x - o.x, dy = n.y - o.y, d = Math.hypot(dx, dy) || 1;
        var reach = 70 + 14 * (n.m + o.m);
        if (d < reach) { var f = (reach - d) / d * 0.06 * o.m; fx += dx * f; fy += dy * f; }
      });
      var cx = n.x - w.cx, cy = n.y - w.cy, dc = Math.hypot(cx, cy) || 1; // and Willow, and her ask
      if (dc < 190) { fx += cx / dc * (190 - dc) * 0.05; fy += cy / dc * (190 - dc) * 0.05; }
      n.vx = (n.vx + fx / n.m) * 0.8;
      n.vy = (n.vy + fy / n.m) * 0.8;
      n.x += n.vx; n.y += n.vy;
    });
    var W = room.clientWidth, H = room.clientHeight;
    list.forEach(function (n) {
      var e = n.el, ew = e.offsetWidth, eh = e.offsetHeight;
      n.x = Math.max(ew / 2 + 8, Math.min(W - ew / 2 - 40, n.x));
      n.y = Math.max(eh / 2 + 56, Math.min(H - eh / 2 - 8, n.y));
      e.style.left = (n.x - ew / 2).toFixed(1) + "px";
      e.style.top = (n.y - eh / 2).toFixed(1) + "px";
    });
    edges(list);
    requestAnimationFrame(step);
  }

  // a hairline from Willow to each box, from a box to each of its parts
  function edges(list) {
    var g = $("#orbit .edges");
    if (!g) return;
    g.textContent = "";
    list.forEach(function (n) {
      var p = n.parent ? nodes[n.parent] : null;
      var fx = p ? p.x : world.cx, fy = p ? p.y : world.cy;
      var box = n.el.classList.contains("boxsat"), here = n.el.classList.contains("here");
      g.appendChild(svg("line", "edge" + (box ? " box" : "") + (here ? " here" : "") + (p ? " part" : ""),
        { x1: fx.toFixed(1), y1: fy.toFixed(1), x2: n.x.toFixed(1), y2: n.y.toFixed(1) }));
      g.appendChild(svg("circle", "node" + (box ? " box" : ""),
        { cx: n.x.toFixed(1), cy: n.y.toFixed(1), r: (2 + n.m).toFixed(1) }));
    });
  }
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && size === "room" && !running && world) { running = true; last = 0; requestAnimationFrame(step); }
  });

  function layout() {
    if (!room) return;
    var w = room.clientWidth, hh = room.clientHeight, cx = w / 2, cy = hh / 2;
    if (size === "project") { // Willow small in the corner, the project as a column
      place($("#core"), 24, 64, 96, 96);
      var pask = $("form.ask", room);
      var colW = Math.min(720, w - 300);
      if (pask) place(pask, Math.max(150, cx - colW / 2), hh - 56, colW, 40);
      return;
    }
    if (size !== "room") return;
    var r = 74, RX = w * 0.46, RY = hh * 0.44, rx = Math.min(w * 0.3, 440), ry = hh * 0.3;
    place($("#core"), cx - r, cy - r - 10, r * 2, r * 2);
    var ask = $("form.ask", room);
    if (ask) place(ask, cx - 180, cy + r + 4, 360, 40);
    sky(w, hh, cx, cy - 10, RX, RY);
    graph(cx, cy - 10, RX, RY);
    var taken = [];
    cards.forEach(function (c) {
      if (c.aside) {
        c.el.style.opacity = "0";
        c.el.style.transform = "scale(.1)";
        c.el.style.left = w - 40 + "px";
        c.el.style.pointerEvents = "none";
        return;
      }
      c.el.style.opacity = "1";
      c.el.style.transform = "none";
      c.el.style.pointerEvents = "";
      if (c.ws) {
        place(c.el, Math.max(0, Math.min(w - 120, c.ws.x)), Math.max(48, Math.min(hh - 60, c.ws.y)));
        return;
      }
      var k = 0;
      while (taken.indexOf(k) >= 0) k++;
      taken.push(k);
      var ang = ANG[k % ANG.length] * Math.PI / 180;
      var ring = 1 + Math.floor(k / ANG.length) * 0.18;
      var ow = c.el.offsetWidth, oh = c.el.offsetHeight;
      place(c.el, Math.round(Math.max(8, Math.min(w - ow - 40, cx + rx * ring * Math.cos(ang) - ow / 2))),
        Math.round(Math.max(56, Math.min(hh - oh - 40, cy + ry * ring * Math.sin(ang) - oh / 2))));
    });
  }

  function setSize(s) {
    if (window.innerWidth < 900 && s === "room") s = "list"; // a phone reads the list
    size = s;
    if (s !== "project") keep();
    if (s !== "project") project = "";
    document.body.classList.remove("size-room", "size-list", "size-strip", "size-project");
    document.body.classList.add("size-" + s);
    $$("#sizes button").forEach(function (b) { b.classList.toggle("on", b.dataset.size === s); });
    if (s === "room" || s === "project") requestAnimationFrame(layout);
  }

  // ── a click on a card's own form, answered in place
  function wireActs() {
    $$('form[action="/act"]').forEach(function (f) {
      var act = f.elements.act ? f.elements.act.value : "";
      if (act === "quit" || f.dataset.wired) return;
      f.dataset.wired = "1";
      f.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var card = f.closest(".card");
        $$("button", card || f).forEach(function (b) { b.disabled = true; });
        if (act === "seal" && card) {
          var p = el("p", "pending", "Waiting for your yes. If a dialog asks for your word, it is on your desktop.");
          card.appendChild(p);
          card.classList.add("pending");
        }
        busy++;
        fetch("/act", {
          method: "POST",
          body: new URLSearchParams(new FormData(f)),
          headers: { "X-Want": "json" },
          credentials: "same-origin",
        })
          .then(function (r) { return r.ok ? r.json() : { said: "Nothing was done: the page refused that click.", refused: true }; })
          .catch(function () { return { said: "Nothing was done: the page didn't answer.", refused: true }; })
          .then(function (got) {
            busy--;
            toast(got.said, got.refused);
            if (card && !got.refused && card.classList.contains("air") && !card.classList.contains("project")) {
              card.style.opacity = "0";
              card.style.transform = "scale(.3)";
            }
            return refresh();
          });
      });
    });
  }

  function wireAsk() {
    var f = $("form.ask");
    if (!f || f.dataset.wired) return;
    f.dataset.wired = "1";
    f.addEventListener("submit", function (ev) {
      var q = f.elements.q.value.trim();
      if (!q) return;
      ev.preventDefault();
      fetch("/ask?q=" + encodeURIComponent(q), { headers: { "X-Want": "json" }, credentials: "same-origin" })
        .then(function (r) { return r.json(); })
        .then(function (got) {
          var sec = new DOMParser().parseFromString(got.html, "text/html").body.firstElementChild;
          if (!sec) return;
          if (size === "project") {
            var pane = $("#projectroom");
            var top = pane && $(".projecthead", pane);
            if (pane) pane.insertBefore(sec, top ? top.nextSibling : pane.firstChild);
          } else if (size === "room") {
            cards.filter(function (c) { return c.slot === slotOf(sec); }).forEach(function (c) {
              if (c.el.parentNode) c.el.parentNode.removeChild(c.el);
              cards.splice(cards.indexOf(c), 1);
            });
            add(sec, true);
            requestAnimationFrame(function () { requestAnimationFrame(layout); });
          } else {
            var main = $("main");
            var st = $(".stage", main);
            main.insertBefore(sec, st ? st.nextSibling : main.firstChild);
          }
          f.elements.q.value = "";
        })
        .catch(function () { toast("Your files couldn't be asked just now.", true); });
    });
  }

  // ── look again at the page, in place
  function refresh() {
    var path = location.pathname === "/ask" ? "/" : location.pathname;
    return fetch(path, { credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.text() : null; })
      .then(function (text) {
        if (!text) return;
        var fresh = $("main", new DOMParser().parseFromString(text, "text/html"));
        var old = $("main");
        if (!fresh || !old) return;
        old.parentNode.replaceChild(fresh, old);
        enhance();
        if (size === "project") showProject();
        return look(true);
      })
      .catch(function () {});
  }

  function look(quiet) {
    return fetch("/state", { credentials: "same-origin" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (s) {
        if (!s) return;
        var changed = seen && s.print !== seen;
        seen = s.print;
        if (changed && !quiet && !busy) {
          return refresh().then(function () { toast("Something changed; the page is up to date."); });
        }
      })
      .catch(function () {});
  }

  function enhance() {
    if (room) fill();
    else $$("main section.card[data-load]").forEach(load);
    wireActs();
    wireAsk();
  }

  document.addEventListener("keydown", function (ev) {
    var t = ev.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) {
      if (ev.code === "Escape") t.blur();
      return;
    }
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
    var q = $("form.ask input");
    if (ev.code === "Slash" && q) {
      ev.preventDefault();
      if (size === "strip") setSize("room");
      q.focus();
    } else if (room && ev.code === "Digit1") {
      setSize("room");
    } else if (room && ev.code === "Digit2") {
      setSize("list");
    } else if (room && ev.code === "Digit3") {
      setSize("strip");
    } else if (ev.code === "Escape") {
      if (size === "project") setSize("room");
      else $$(".air.open").forEach(pull);
    }
  });

  // A file opened here: at its line, saved with Save or Ctrl+S in place,
  // and never refreshed under you while it is open.
  var editor = $("textarea.editor");
  function wireEditor(ed) {
    var line = parseInt(ed.dataset.line || "1", 10);
    var at = 0;
    for (var n = 1; n < line && at !== -1; n++) at = ed.value.indexOf("\n", at) + 1 || -1;
    if (at < 0) at = 0;
    var lh = parseFloat(getComputedStyle(ed).lineHeight) || 18;
    ed.scrollTop = Math.max(0, (line - 4) * lh);
    ed.focus({ preventScroll: true });
    ed.setSelectionRange(at, at);
    var f = ed.closest("form");
    if (!f) return;
    var dirty = false;
    ed.addEventListener("input", function () { dirty = true; });
    window.addEventListener("beforeunload", function (ev) {
      if (dirty) { ev.preventDefault(); ev.returnValue = ""; }
    });
    function save() {
      busy++;
      return fetch("/file", {
        method: "POST",
        body: new URLSearchParams(new FormData(f)),
        headers: { "X-Want": "json" },
        credentials: "same-origin",
      })
        .then(function (r) { return r.ok ? r.json() : { said: "Nothing was saved: the page refused that.", refused: true }; })
        .catch(function () { return { said: "Nothing was saved: the page didn't answer.", refused: true }; })
        .then(function (got) {
          busy--;
          toast(got.said, got.refused);
          if (!got.refused) { dirty = false; if (got.seen) f.elements.seen.value = got.seen; }
        });
    }
    f.addEventListener("submit", function (ev) { ev.preventDefault(); save(); });
    ed.addEventListener("keydown", function (ev) {
      if ((ev.ctrlKey || ev.metaKey) && ev.code === "KeyS") { ev.preventDefault(); save(); }
      else if (ev.code === "Tab" && !ev.shiftKey && !ed.readOnly) {
        ev.preventDefault();
        ed.setRangeText("    ", ed.selectionStart, ed.selectionEnd, "end");
        dirty = true;
      }
    });
  }
  if (editor) wireEditor(editor);

  if ($(".stage")) { // Home: the room
    build();
    document.body.classList.add("roomy");
    setSize(size);
  }
  window.addEventListener("resize", function () {
    if (!room) return;
    if (window.innerWidth < 900 && size === "room") setSize("list");
    cards.forEach(function (c) { if (!placed[c.slot]) c.ws = null; });
    layout();
  });
  setInterval(function () {
    if (document.visibilityState === "visible" && !busy && !editor) look(false);
  }, 15000);
  enhance();
  look(true);
})();
"""


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def whole(box: Path, subject: str) -> dict:
    """A waiting proposal's own file: what the key would sign. Read, shown,
    and nothing else."""
    try:
        doc = json.loads((box / "proposals" / f"{subject[9:]}.json").read_text())
    except (OSError, ValueError):
        return {}
    return doc if isinstance(doc, dict) else {}


def held(data: str) -> str:
    """What a proposal holds, laid out to be read: a session's rows as a
    table (which row, what it was, its hash), other JSON a key a line, and
    words as words."""
    try:
        doc = json.loads(data)
    except ValueError:
        doc = None
    if not isinstance(doc, (dict, list)):
        return f"<pre>{esc(data.strip()[:20000])}</pre>"
    rows = doc.get("rows") if isinstance(doc, dict) else None
    if not (
        isinstance(rows, list)
        and all(isinstance(r, list) and len(r) == 3 for r in rows)
    ):
        return (
            f"<pre>{esc(json.dumps(doc, indent=2, ensure_ascii=False)[:20000])}</pre>"
        )
    said = []
    if "from" in doc and "to" in doc:
        said.append(f"Rows {esc(doc['from'])} to {esc(doc['to'])} of your record.")
    if doc.get("tip"):
        said.append(f"The record ended, at the last of them, at <code>{esc(doc['tip'])}</code>.")  # fmt: skip
    body = "".join(
        f"<tr><td>{esc(n)}</td><td>{esc(kind)}</td><td><code>{esc(h)}</code></td></tr>"
        for n, kind, h in rows[:2000]
    )
    more = f"<p class=\"soft\">…and {len(rows) - 2000} more rows.</p>" if len(rows) > 2000 else ""  # fmt: skip
    return (
        "".join(f"<p>{x}</p>" for x in said)
        + "<table><thead><tr><th>Row</th><th>What it was</th><th>Its hash on your "
        f"record</th></tr></thead><tbody>{body}</tbody></table>{more}"
    )


def exactly(box: Path, subject: str, prop: dict, more: str = "") -> str:
    """What the key would sign, said so it can be read: what a seal does, in
    full; where it would be written, what it claims, what it holds; then the
    file itself, as it is."""
    try:
        raw = (box / "proposals" / f"{subject[9:]}.json").read_text()
    except OSError:
        raw = ""
    cites = prop.get("cites") or []
    facts = [
        ("Its name on your record", f"<code>{esc(subject)}</code>"),
        ("It says", esc(prop.get("claim", ""))),
        ("Sealing writes it to", f"<code>written/{esc(prop.get('path', ''))}</code>"),
        (
            "It cites",
            esc(
                f"{len(cites)} passage{'s' * (len(cites) != 1)} of your folder"
                if cites
                else "no passage of your folder"
            ),
        ),  # fmt: skip
        (
            "The question it was made under",
            f"<code>{esc(prop.get('bite_key', ''))}</code> (the question’s key; your "
            "record never keeps its words)",
        ),  # fmt: skip
    ]
    return (
        "<details><summary>Exactly what you’d be sealing</summary>"
        + (f'<p class="soft">{more}</p>' if more else "")
        + "<dl>"
        + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in facts)
        + '</dl><p class="soft">What it holds:</p>'
        + held(str(prop.get("data", "")))
        + "<details><summary>The file itself, as it is kept</summary>"
        f"<pre>{esc(raw[:40000])}</pre></details></details>"
    )


def decide(box: Path, act: str, subject: str) -> dict:
    """Carry out what the person clicked, on one thing that waits on them.
    Seal and decline are the kernel's own, by its command line, on the Willow
    this was built on; the kernel reads the key and proves the row. Not now
    and its undoing are the runtime's, beside the record. Nothing else can be
    asked for, and nothing that isn't waiting can be named."""
    if act in ("turn_on", "turn_off"):  # a group of tools: the runtime's switch
        if subject not in runtime.FAMILIES:
            return {"state": "refused", "why": "that isn't a group of tools"}
        asked = {"on" if act == "turn_on" else "off": [subject]}
        got = runtime.call(box, "tools", asked, door="page")
        if got.get("state") != "listed":
            return got
        return {"state": "switched", "family": subject, "on": act == "turn_on"}
    if act in ("hook_on", "hook_off"):  # a hook: the runtime's switch
        if subject not in runtime.HOOKS or subject in runtime.HOOKS_ALWAYS:
            return {"state": "refused", "why": "that isn't a hook that can be switched"}
        asked = {"on" if act == "hook_on" else "off": [subject]}
        got = runtime.call(box, "hooks", asked, door="page")
        if got.get("state") != "listed":
            return got
        return {"state": "hooked", "hook": subject, "on": act == "hook_on"}
    if act in ("hide_add", "hide_remove"):  # hide.txt: the runtime's list
        got = runtime.call(box, "hide", {act[5:]: subject}, door="page")
        if got.get("state") != "listed":
            return got
        return {"state": "hid" if act == "hide_add" else "shown", "path": subject}
    if (
        act == "lookups_stop"
    ):  # the runtime's: it holds nothing that can't be read again
        got = runtime.call(box, "lookups_stop", subject, door="page")
        return (
            {**got, "state": "lookups_stopped"}
            if got.get("state") == "stopped"
            else got
        )
    if act in ("desk_add", "desk_drop"):  # the person's desk: by where things live
        return runtime.call(box, act, subject, door="page")
    if act == "since_seen":  # the person's word that they have looked
        return runtime.call(box, "since_seen", door="page")
    if act == "task_drop":  # the runtime's: it only narrows what a model is given
        if subject not in runtime.tasks_known(box):
            return {"state": "refused", "why": "that isn't a task here"}
        return runtime.call(box, "task_drop", subject, door="page")
    if act not in ACTS or not SUBJECT.fullmatch(subject):
        return {"state": "refused", "why": "that isn't something this page does"}
    if act in ("later", "back", "stop"):  # the runtime's, and no key
        got = runtime.call(box, act, subject, door="page")
        if act == "stop" and subject in runtime.grant_seals(box):
            got = {**got, "grant": True}  # said as a session stopped, not a page
        return got
    at = runtime.helper_for(box)
    if act == "seal_standing":  # one click, two seals: from now on, and this session
        folder = next((e.get("for") for e in runtime.grants_known(box).values()
                       if e.get("seal") == subject), None)  # fmt: skip
        offer = offer_for(box, folder) if folder else ""
        if not offer:
            return {"state": "refused", "why": "there is no yes from now on offered "
                    "for that session's project; it may still be allowed for itself"}  # fmt: skip
        if at is not None:
            return handed(box, at, "seal", offer, also=subject)
        got = carried(box, "seal", offer)
        return carried(box, "seal", subject) if got.get("state") == "sealed" else got
    if at is not None:  # the key in an account of its own, behind your word
        return handed(box, at, act, subject)
    return carried(box, act, subject)


#: the programs that ask for a passphrase on a desktop, as seal_prompt.py's
PINENTRIES = ("pinentry", "pinentry-gnome3", "pinentry-qt", "pinentry-gtk-2",
              "pinentry-x11", "pinentry-mac")  # fmt: skip
WORD_WAIT = 300  # seconds a dialog nobody answers is left up


def word_asked(what: str) -> str | None:
    """Your word, asked in the system's own passphrase dialog, which no
    page and no session draws: the word typed, or None for Not now, a
    dialog nobody answered, or no dialog to ask with. Never kept, never
    written anywhere."""
    program = next(filter(shutil.which, PINENTRIES), None)
    if program is None:
        return None

    def esc(text: str) -> str:
        return text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")

    said = "\n".join([
        "SETTITLE Your record", f"SETDESC {esc(what)}", "SETPROMPT Your word:",
        "SETOK Yes", "SETCANCEL Not now", f"SETTIMEOUT {WORD_WAIT}", "GETPIN",
        "BYE", "",
    ])  # fmt: skip
    try:
        run = subprocess.run([program], input=said, capture_output=True, text=True,
                             timeout=WORD_WAIT + 30, check=False)  # fmt: skip
    except (OSError, subprocess.TimeoutExpired):
        return None
    # a greeting, six settings, then the answer: a line of data, or an error
    got = [ln.rstrip("\r") for ln in run.stdout.splitlines()]
    if len(got) < 8 or any(not ln.startswith("OK") for ln in got[:7]):
        return None
    if not got[7].startswith("D "):
        return None
    return urllib.parse.unquote(got[7][2:])


def handed(box: Path, at: Path, act: str, subject: str, also: str = "") -> dict:
    """A seal or a decline handed to the keyholder's helper with your word,
    asked for here and now. This account can't read the key, so nothing
    here could carry it out; the helper does, exactly as `carried` would.
    `also` is a second seal the same click said (a session, beside a yes
    from now on for its project): one word, said once, for both."""
    got = runtime.call(box, "waiting", door="page")
    if got.get("state") == "refused":
        return got
    waits = {w["seal"]: w for w in got.get("waiting", [])}
    if subject not in waits or (also and also not in waits):
        return {"state": "refused", "why": "that isn't waiting on your seal"}
    w = waits[subject]
    if also:
        what = ("Sign to let assistant sessions in this project in from now on, "
                "and this one now?\n\nType your word to say it is you.")  # fmt: skip
    else:
        what = (f"{'Sign' if act == 'seal' else 'Decline'} this {shown_as(w)}"
                f"{': ' + str(w['path']) if w.get('path') else ''}?\n\n"
                "Type your word to say it is you.")  # fmt: skip
    word = word_asked(what)
    if word is None:
        return {"state": "refused",
                "why": "your word wasn't given, so nothing was done; it still waits"}  # fmt: skip
    try:
        pin = runtime.willow_pin.load(runtime.PIN)["commit"]
    except (OSError, ValueError, KeyError):
        pin = ""
    back = None
    try:
        for one in (subject, also) if also else (subject,):
            back = helper_said(at, {"act": act, "seal": one, "word": word, "pin": pin})
            if not isinstance(back, dict) or back.get("state") != (
                "sealed" if act == "seal" else "declined"
            ):
                break
    finally:
        del word
    if not isinstance(back, dict) or back.get("state") not in (
        "sealed", "declined", "refused",
    ):  # fmt: skip
        return {"state": "refused",
                "why": "the helper that seals with your key didn't answer; an "
                       "administrator can look at it (systemctl status)"}  # fmt: skip
    return back


def helper_said(at: Path, asked: dict) -> dict | None:
    """One request to the keyholder's helper, and its answer, or None. What
    was asked, the word in it, is cleared as soon as it is sent."""
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(120)
            s.connect(str(at))
            s.sendall((json.dumps(asked) + "\n").encode("utf-8"))
            asked.clear()
            data = b""
            while b"\n" not in data and len(data) < 65536:
                more = s.recv(65536)
                if not more:
                    break
                data += more
        return json.loads(data.decode("utf-8"))
    except (OSError, ValueError):
        return None
    finally:
        asked.clear()


def carried(box: Path, act: str, subject: str) -> dict:
    """The kernel's own seal or decline, on one thing that waits, by the
    account that can read the key: the person's own, or a keyholder's."""
    if act not in ("seal", "decline") or not SUBJECT.fullmatch(subject):
        return {"state": "refused", "why": "that isn't something this page does"}
    got = runtime.call(box, "waiting", door="page")
    if got.get("state") == "refused":  # Willow off its pin, or a broken record
        return got
    if subject not in {w["seal"] for w in got.get("waiting", [])}:
        return {"state": "refused", "why": "that isn't waiting on your seal"}
    run = runtime.willow("kernel.py", act, "--box", str(box), subject)
    if run.returncode != 0:
        why = (run.stderr or run.stdout).strip().removeprefix("refused: ")
        if held := runtime.account_holding_key(box):  # the key in an account of its own
            why = (f"your key is kept in the account {held}, which this page isn't "
                   f"running as, and no helper of {held}'s is listening to seal on "
                   f"your word (an administrator can look: systemctl status "
                   f"{held}-seal.service). Or it seals when it is started as {held}; "
                   "python set_up.py --box BOX --keyholder NAME prints that line")  # fmt: skip
        return {"state": "refused", "why": why or "the kernel refused"}
    return {"state": "sealed" if act == "seal" else "declined",
            "seal": subject, "said": run.stdout.strip()}  # fmt: skip


def note_of(got: dict) -> tuple[str, str]:
    """What to say back after a click, and whether it was a refusal."""
    state = got.get("state")
    if state == "sealed":  # where the kernel wrote it is on your record, not said here
        return "Signed, and sealed with your key.", ""
    if state == "declined":
        return "Declined, with your key. It won't be offered again.", ""
    if state == "later":
        return ("Set aside. Nothing was written on your record; it still waits, "
                "under “Set aside” below."), ""  # fmt: skip
    if state == "waiting":
        return "Brought back.", ""
    if state == "on_desk":
        return f"{got.get('name', 'It')} is on your desk, on Home.", ""
    if state == "put_away":
        return (
            f"{got.get('name', 'It')} is off your desk. Nothing was changed in it.",
            "",
        )
    if state == "saved":
        return f"Saved {got.get('file', 'the file')}.", ""
    if state == "stopped" and got.get("grant"):
        return ("Stopped. That session can't read your files any more. A new "
                "session asks again, and you say yes or no then."), ""  # fmt: skip
    if state == "stopped":
        return ("Stopped. It won't be given to a model again. To share it again, "
                "ask the question in other words, and seal that."), ""  # fmt: skip
    if state == "dropped":
        return "Dropped. No assistant is given it now.", ""
    if state == "lookups_stopped":
        return ("Stopped. Lookups read your whole record again each time, a "
                "little slower, until a new session or this page starts it."), ""  # fmt: skip
    if state == "task_added":
        return ("Added. It waits for your signature above; then an assistant working "
                "in this project can take it up."), ""  # fmt: skip
    if state == "switched":
        if got.get("on"):
            return (f"Turned on. A model is offered the {got['family']} tools from "
                    "now on; a client that is open is told the list changed."), ""  # fmt: skip
        return (f"Turned off. A model that asks for the {got['family']} tools is "
                "refused from now on, by any door."), ""  # fmt: skip
    if state == "hooked":
        if got.get("on"):
            return (
                f"Turned on. {got['hook']} runs again from the next moment it is for.",
                "",
            )
        return (f"Turned off. {got['hook']} isn't asked from now on, and writes "
                "nothing on your record."), ""  # fmt: skip
    if state == "hid":
        return (f"Added. {got['path']} isn't there for the next command an "
                "assistant's shell runs, where hide-shell or kart-shell is on."), ""  # fmt: skip
    if state == "shown":
        return (f"Taken off. {got['path']} is there again for the next command "
                "an assistant's shell runs."), ""  # fmt: skip
    if got.get("code") == "hide_refused" and got.get("why"):
        return f"Nothing was done: {got['why']}.", "refused"
    say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
    return "Nothing was done: " + (say or got.get("why") or "refused") + ".", "refused"


# What each of sentence-check's checks holds, said plainly and no larger than
# it is (it checks words and numbers, not what a sentence means).
CHECKED = {
    "every cite was served": "Every passage it cites is one on the page you sealed.",
    "every box cited": "Every passage on that page is cited.",
    "nothing the boxes lack": "No number or word in it is missing from that "
    "page (bar small joining words).",
    "your words quoted exactly": "Anything it puts in quotes is in your own "
    "words, exactly.",
}


def checked(kept) -> str:
    """The lines under a sentence: each check that was run, from what it said.
    A check that held is said by what it holds; one that said anything else is
    shown as it said it. No record of them says so, and never that it passed."""
    rows = kept.get("checks") if isinstance(kept, dict) else None
    head = "<p><b>What code checked before this reached you</b></p>"
    if not isinstance(rows, list) or not rows:
        return (
            head + '<p class="soft">The record of its checks isn’t kept for '
            "this sentence, so it can’t be shown here that any passed.</p>"
        )
    lines = []
    for r in rows:
        name, said = str(r.get("name", "")), str(r.get("said", ""))
        if said == "held" and name in CHECKED:
            lines.append(f"{CHECKED[name]} (held)")
        elif said == "nothing quoted" and name in CHECKED:
            lines.append("It quotes no one, so there was nothing to check there.")
        else:
            lines.append(f"{name}: {said}")
    return (
        head + "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in lines) + "</ul>"
        '<p class="soft">This checks words and numbers against the page. It '
        "doesn’t check that the sentence is true, or what it means.</p>"
        + left_out(kept)
    )


def left_out(kept: dict) -> str:
    """What was on the sealed page and isn't in the sentence. A sentence may
    cite only some of its page (the owner's ruling, 2026-11-19), so what it
    leaves out is shown beside it: by file and the passage's id, never its
    words, since the record of the checks keeps none. A sentence kept before
    that ruling has no list, and cited its whole page."""
    left = kept.get("left_out")
    if not isinstance(left, list):
        return ""
    if not left:
        return "<p>It cites every passage on the page you sealed.</p>"
    rows = "".join(
        f"<li>{esc(str(b.get('file') or 'a passage'))} "
        f'<span class="soft">({esc(str(b.get("id", "")))})</span></li>'
        for b in left
        if isinstance(b, dict)
    )
    of = kept.get("passages")
    total = f" of the {of} on the page" if isinstance(of, int) else ""
    return (
        f"<p><b>Left out: {len(left)}{total}</b></p><ul>{rows}</ul>"
        '<p class="soft">The sentence says nothing of these. A sentence can '
        "mislead by what it leaves out, so read them in your files before "
        "you keep it.</p>"
    )


def kind_of(w: dict) -> str:
    path = str(w.get("path", ""))
    if path.startswith("sessions/"):
        return "session"
    if "preview" in w:
        return "page"
    if path.startswith("answers/"):
        return "sentence"
    if path.startswith("reports/"):
        return "report"
    if path.startswith("tasks/"):
        return "task"
    if path.startswith("skills/"):
        return "skill"
    if path.startswith("grants/standing-"):
        return "standing"
    if path.startswith("grants/"):
        return "grant"
    if path.startswith("shares/"):
        return "share"
    return "suggestion"


def offer_for(box: Path, folder: str) -> str:
    """The yes from now on offered for this folder and waiting, by its seal, or ""."""
    owed = runtime.waiting_seals(box)
    return next((e["seal"] for e in runtime.standings_known(box).values()
                 if e.get("for") == folder and e.get("seal") in owed), "")  # fmt: skip


def folded(box: Path, items: list) -> list:
    """What waits, with a yes from now on left out while the session it was
    offered beside still waits: it is a button on that session's card."""
    asking = {g["for"] for g in runtime.grants_known(box).values()
              if g.get("seal") in {w["seal"] for w in items if kind_of(w) == "grant"}}  # fmt: skip
    offers = {e["seal"] for e in runtime.standings_known(box).values()
              if e.get("for") in asking}  # fmt: skip
    return [w for w in items if w["seal"] not in offers]


def button(
    token: str, act: str, subject: str, words: str, sure: str = "", at: str = "/",
    back: bool = False,
) -> str:  # fmt: skip
    check = (f'<label><input type="checkbox" name="sure" value="yes" required> '
             f"{esc(sure)}</label>" if sure else "")  # fmt: skip
    if back:  # a decline may say why, to whoever proposed it
        check += (f'<label class="back">Send back with a note (if you like): what to '
                  f'change<textarea name="note" rows="2" maxlength="{runtime.BACK_MOST}">'
                  "</textarea></label>")  # fmt: skip
    return (
        '<form method="post" action="/act">'
        f'<input type="hidden" name="k" value="{esc(token)}">'
        f'<input type="hidden" name="act" value="{esc(act)}">'
        f'<input type="hidden" name="subject" value="{esc(subject)}">'
        f'<input type="hidden" name="at" value="{esc(at)}">'
        f'<button class="{esc(act)}" type="submit">{esc(words)}</button>{check}</form>'
    )


def done_said(came: dict) -> str:
    """What a session did, in the person's words, from session-seal's counts
    of the kernel's rows (`bite: served`, `proposal: pass`, `seal`): the
    questions asked of their files and how many found something, what was
    handed in for their seal, what they sealed or declined. The kernel's
    bookkeeping (`out`, `boot`) is left out; a kind it doesn't know is
    said as it is."""

    def n(k: str) -> int:
        return int(came.get(k, 0) or 0)

    asked = n("bite: served") + n("bite: empty") + n("bite: sealed")
    said = []
    if asked:
        found = n("bite: served") + n("bite: sealed")
        said.append(f"{asked} question{'s' * (asked != 1)} asked of your files, "
                    f"{found} of them finding something")  # fmt: skip
    handed = sum(int(v or 0) for k, v in came.items() if k.startswith("proposal"))
    if handed:
        said.append(f"{handed} thing{'s' * (handed != 1)} handed in for your seal")
    for k, word in (("seal", "sealed"), ("decline", "declined")):
        if n(k):
            said.append(f"{n(k)} {word}")
    known = {"bite: served", "bite: empty", "bite: sealed", "seal", "decline",
             "out", "boot", "open", "words"}  # fmt: skip
    said += [f"{v} × {k}" for k, v in sorted(came.items())
             if k not in known and not k.startswith("proposal")]  # fmt: skip
    return "; ".join(said)


def page_files(box: Path, claim: str) -> list[str]:
    """The files of the page a model's sentence was said of. The sentence's
    claim names its scope; the scope's proposal names its passages by the
    kernel's ids; the record's bites say where each id was served from,
    where they were made before a bite row kept only a marked place (Willow
    #424). Since, where each passage of the scope lives is what was kept
    beside the box when it was proposed, by the passage's hash. Read here,
    on the person's side, never a word of the passages."""
    scope = SUBJECT.search(claim or "")
    cites = set(whole(box, scope.group(0)).get("cites", [])) if scope else set()
    if not cites:
        return []
    files = set()
    try:
        kept = json.loads((runtime.state(box) / "places.json").read_text())
    except (OSError, ValueError):
        kept = {}
    for text in runtime.scopes(box).get(scope.group(0), []):
        at = kept.get(hashlib.sha256(text.encode()).hexdigest(), {})
        files.add(
            str(at.get("where", "") if isinstance(at, dict) else "").rsplit(":", 1)[0]
        )
    try:
        lines = (box / "record.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        for s in row.get("served", []) if row.get("kind") == "bite" else []:
            if isinstance(s, dict) and s.get("id") in cites:
                files.add(str(s.get("where", "")).rsplit(":", 1)[0])
    return sorted(files - {""})


def passages_shown(pv: dict) -> str:
    """A page to share as it reads: each file a small heading, each passage a
    quote, its line under it. The page that leaves is the same; only how it
    is shown to the person differs. Every word is escaped."""
    files = pv.get("files")
    if not files:
        return f"<pre>{esc(pv.get('page', 'The page can’t be shown.'))}</pre>"
    out = []
    for f in files:
        out.append(f'<p class="file">{esc(f.get("file", ""))}</p>')
        for p in f.get("passages", []):
            line = str(p.get("where", "")).rpartition(":")[2]
            out.append(f"<blockquote>{esc(p.get('text', ''))}</blockquote>")
            if line.isdigit():
                out.append(f'<p class="line">line {esc(line)}</p>')
    return "".join(out)


#: what is most at stake first: a session's yes lets a model read without
#: asking again, then what leaves, then what is only kept
ORDER = ("grant", "standing", "page", "share", "skill", "task", "report",
         "sentence", "session", "note", "suggestion")  # fmt: skip
#: each kind as the count line says it, one and many
NAMED = {
    "grant": ("a session asking to read your files", "sessions asking to read your files"),
    "standing": ("a project to allow from now on", "projects to allow from now on"),
    "page": ("a page to share", "pages to share"),
    "share": ("a package to send someone", "packages to send someone"),
    "skill": ("a skill to give a model", "skills to give a model"),
    "task": ("a task to do", "tasks to do"),
    "report": ("a report to share", "reports to share"),
    "sentence": ("a model’s sentence", "sentences from a model"),
    "session": ("a session’s actions", "sessions’ actions"),
    "note": ("a note", "notes"),
    "suggestion": ("a suggestion", "suggestions"),
}  # fmt: skip


def shown_as(w: dict) -> str:
    """Its kind as the page orders and counts it: a note apart from a suggestion."""
    kind = kind_of(w)
    if kind == "suggestion" and str(w.get("path", "")).startswith("captured/note-"):
        return "note"
    return kind


def kinds_said(now: list) -> str:
    """What waits, by kind, most at stake first: "a page to share and 2
    notes"."""
    by: dict = {}
    for w in now:
        by[shown_as(w)] = by.get(shown_as(w), 0) + 1
    said = [NAMED[k][0] if by[k] == 1 else f"{by[k]} {NAMED[k][1]}"
            for k in ORDER if k in by]  # fmt: skip
    return said[0] if len(said) == 1 else ", ".join(said[:-1]) + " and " + said[-1]


def counted(now: list) -> str:
    """How many wait, and of what, most at stake first."""
    n = len(now)
    return f"{n} thing{'s' * (n != 1)} wait{'s' * (n == 1)} on your seal: {kinds_said(now)}."


def card(box: Path, token: str, w: dict, at: str = "/") -> str:
    """One thing that waits, said as what it is, with what the key would sign
    folded under it. Every word from the box or a model is escaped."""
    subject, kind = w["seal"], kind_of(w)
    prop = whole(box, subject)
    data = str(prop.get("data", w.get("words", "")))
    if kind == "session":
        try:
            bundle = json.loads(data)
            came = bundle.get("came_of", {})
            said = [str(t) for t in bundle.get("corrections", []) if isinstance(t, str)]
        except (ValueError, AttributeError):
            came, said = {}, []
        did = done_said(came)
        body = (
            '<p class="kind">A session</p>'
            f"<h2>{esc(w.get('claim') or 'A session’s actions')}</h2>"
            + (f"<p>What was done: {esc(did)}.</p>" if did else "")
            + (
                "<p><b>What you said to correct the assistant</b></p><ul>"
                + "".join(f"<li>{esc(t)}</li>" for t in said)
                + "</ul>"
                + '<p class="soft">Each was caught by its words. Sealing keeps '
                "them with the session; one that wasn’t a correction is kept "
                "as it was said, and goes nowhere else.</p>"
                if said
                else ""
            )
        )
        line = "Signing says these actions were yours. It lets no page leave."
        more = ("Sealing says these actions were yours. It lets no page leave: a "
                "page leaves only on its own seal.")  # fmt: skip
        sealing = "Sign: these were my actions"
    elif kind == "page":
        got = runtime.call(box, "preview", subject, door="page")
        pv = (got.get("previews") or [{}])[0]
        n = pv.get("passages", 0)
        body = (
            '<p class="kind">A page to share</p>'
            f"<h2>{esc(n)} passage{'s' * (n != 1)} of your folder, for one "
            "question</h2>" + passages_shown(pv)
        )
        line = ("Signing gives this page to a model for this question, withheld, "
                "until it changes or you stop it.")  # fmt: skip
        more = ("This is the page as it would leave, with names, numbers and "
                "addresses withheld. Sealing lets it be given to a model for "
                "this question, whole, until it changes in your files or you "
                "stop it.")  # fmt: skip
        sealing = "Sign: share this page"
    elif kind == "sentence":
        body = (
            '<p class="kind">A model’s sentence</p>'
            f"<blockquote>{esc(data.strip())}</blockquote>"
            + checked(w.get("checks"))
            + (
                f"<p>Said of the page you sealed from {esc(', '.join(files))}.</p>"
                if (files := page_files(box, str(w.get("claim", ""))))
                else ""
            )
        )
        line = "Signing keeps this sentence in your record."
        more = (f"{esc(w.get('claim', ''))}. Sealing keeps it in your record, at "
                f"{esc(w.get('path', ''))}.")  # fmt: skip
        sealing = "Sign: keep this sentence"
    elif kind == "report":
        body = (
            '<p class="kind">A report to share</p>'
            f"<h2>{esc(w.get('claim') or 'A report from your files')}</h2>"
            f"<pre>{esc(data.strip())}</pre>"
        )
        line = "Signing this now gives it to no one; decline it to clear it."
        more = ("These are lines of your own files, as they would leave, with "
                "names, numbers and addresses withheld. This one was asked for "
                "before a report stopped waiting on a seal of its own: sealing "
                "it now gives it to no one. A session you let in is given a "
                "report as it reads; decline this to clear it.")  # fmt: skip
        sealing = "Sign: share this report"
    elif kind == "task":
        folder, said = runtime.task_parse(data)
        by = "a model proposed" if "/model-" in str(w.get("path", "")) else "you wrote"
        body = (
            '<p class="kind">A task to do</p>'
            f"<h2>{esc(w.get('claim') or 'A task')}</h2>"
            f"<blockquote>{esc(said)}</blockquote>"
        )
        line = (f"This task: {esc(by)}, for "
                f"{esc('any project' if folder == 'any' else folder)}. A yes lets a "
                "session there be given these words and claim it.")  # fmt: skip
        more = ("Sealing says yes, do this: a session in that project may be "
                "given these words, withheld as a page is, and may claim the "
                "task. It grants no tool, no file and no leave: the guard still "
                "holds every tool call, and what is done is still closed over "
                "for one seal.")  # fmt: skip
        sealing = "Sign: do this"
    elif kind == "skill":
        body = (
            '<p class="kind">A skill to give a model</p>'
            f"<h2>{esc(w.get('claim') or 'A skill')}</h2>"
            f"<pre>{esc(data.strip())}</pre>"
        )
        line = ("A model that asks for this skill is given exactly these words and "
                "may follow them: read them as you would anything you let run.")  # fmt: skip
        more = ("These are instructions. A model that asks for this skill by "
                "name will be given exactly these words and may follow them, so "
                "read them as you would anything you let run: what they tell it "
                "to do, and what they tell it to reach for. Sealing covers these "
                "words alone. If the file changes afterwards, the skill is given "
                "to no one until you name it again and seal what it then says.")  # fmt: skip
        sealing = "Sign: give this skill"
    elif kind == "share":
        body = (
            '<p class="kind">A package to send someone</p>'
            f"<h2>{esc(w.get('claim') or 'A package')}</h2>"
            f"<pre>{esc(data.strip())}</pre>"
        )
        line = ("A yes packs these sentences for the person named; nothing is "
                "sent. Check the name and the key are who you mean.")  # fmt: skip
        more = ("A model put this together from sentences you already sealed. If "
                "you say yes, exactly these sentences are packed for the person "
                "named, signed with your sharing identity (not your seal key), "
                "into a file beside your record, and a row is written on your "
                "record. Nothing is sent: the file is yours to pass on. Check the "
                "name and the key are who you mean.")  # fmt: skip
        sealing = "Sign: pack this"
    elif kind == "grant":
        folder = next(
            (ln[5:] for ln in data.splitlines() if ln.startswith("for: ")), "?"
        )
        n, offer = runtime.yeses(box, folder), offer_for(box, folder)
        abox = folder.startswith(runtime.BOX_KEY)
        what = "box" if abox else "project"
        before = (f"You’ve allowed this {what} {'once' if n == 1 else f'{n} times'} "
                  "before." if n else "")  # fmt: skip
        if offer:
            before += (" You can allow it from now on, so a session isn’t asked "
                       f"about this {what} again until you stop it or its box’s "
                       "stack changes.")  # fmt: skip
        body = (
            '<p class="kind">A session asking to read '
            + ("one of your boxes" if abox else "your files")
            + "</p>"
            f"<h2>{esc(runtime.folder_said(folder) if abox else folder)}</h2>"
            + (f'<p class="soft ladder">{esc(before.strip())}</p>' if before else "")
        )
        line = (
            "A yes lets this session read "
            + ("this box" if abox else "your files")
            + ", withheld, until it ends. You can stop it any time."
        )
        more = (("An assistant session asks to read from this box, one you set "
                 "up to work from. If you say yes, it is answered directly until "
                 "that session ends: what this box holds on what it asks, with "
                 "names and numbers withheld. Your other boxes stay closed to it. "
                 if abox else
                 "An assistant session working in this folder asks to read from "
                 "your files. If you say yes, it is answered directly until that "
                 "session ends: what your files hold on what it asks, and what a "
                 "job it runs in the sandbox prints, with names and numbers "
                 "withheld. ")
                + "You are not asked again for each one. Everything it is "
                "given is on your shared page, and you can stop it there at any "
                "time. It ends by itself when the session does.")  # fmt: skip
        sealing = "Sign: let this session read"
    elif kind == "standing":
        folder = next(
            (ln[5:] for ln in data.splitlines() if ln.startswith("for: ")), "?"
        )
        n = runtime.yeses(box, folder)
        abox = folder.startswith(runtime.BOX_KEY)
        body = (
            f'<p class="kind">A {"box" if abox else "project"} you keep allowing</p>'
            f"<h2>{esc(runtime.folder_said(folder) if abox else folder)}</h2>"
            f'<p class="soft ladder">You’ve allowed a session '
            f"{'into it' if abox else 'here'} {esc(n)} time{'s' * (n != 1)}.</p>"
        )
        line = (("A yes lets every assistant session read this box, withheld, "
                 "without asking you, until you stop it.") if abox else
                ("A yes lets every assistant session working in this folder read "
                 "your files, withheld, without asking you, until you stop it."))  # fmt: skip
        more = ("You have said yes to sessions "
                + ("asking for this box" if abox else "in this folder") + " again and again, so "
                "you are offered a yes from now on: each assistant session that "
                + ("asks for it is let in" if abox else "works here is let in when it starts")
                + ", as if you had allowed it, "
                "and is given what your files hold on what it asks, with names "
                "and numbers withheld. Everything it is given is still on your "
                "shared page. Stop ends it for every session. It also ends by "
                "itself when the stack beside your box changes, and you are asked "
                "again. Saying no, or Not now, changes nothing: you are offered "
                "it again after three more yeses.")  # fmt: skip
        sealing = "Sign: from now on"
    else:
        note = str(w.get("path", "")).startswith("captured/note-")
        kind_said = "A note to keep" if note else "A suggestion"
        title = "" if note else (w.get("claim") or "A suggestion")
        body = (
            f'<p class="kind">{kind_said}</p>'
            + (f"<h2>{esc(title)}</h2>" if title else "")
            + f"<blockquote>{esc(data.strip()[:2000])}</blockquote>"
        )
        path = str(w.get("path", ""))
        # A file signed before is replaced, and says so: the button a person
        # presses names what it does, and replacing what they signed is not
        # the same act as writing something new.
        again = not note and bool(path) and (box / "written" / path).is_file()
        verb = "replaces" if again else "writes"
        line = ("Signing keeps it; a model may then be given it, withheld."
                if note else
                f"Signing replaces what you signed before at {esc(path)}."
                if again else f"Signing writes it to {esc(path)}.")  # fmt: skip
        more = (f"Sealing {verb} it {'at' if again else 'to'} {esc(path)}"
                + ("; your record keeps the seal of what was there." if again else ".")
                + (" A model may then be given this note, withheld as a page is."
                   if note else ""))  # fmt: skip
        sealing = "Sign: keep this note" if note else f"Sign: {verb} {path}"
    exact = exactly(box, subject, prop, more)
    acts = (
        '<div class="acts">'
        + button(token, "seal", subject, sealing, at=at)
        + (
            button(token, "seal_standing", subject, "Sign: from now on", at=at)
            if kind == "grant" and offer_for(box, folder)
            else ""
        )  # fmt: skip
        + button(token, "later", subject, "Not now", at=at)
        + button(
            token,
            "decline",
            subject,
            "Decline",
            "final: never offered again",
            at=at,
            back=True,
        )
        + "</div>"
    )
    return (f'<section class="card">{body}<p class="says">{line}</p>{exact}'
            f"{acts}</section>")  # fmt: skip


def when(ts: str) -> str:
    """A time kept in UTC, said at this machine's own time."""
    return runtime.local_time(ts)


def reading_now(box: Path) -> list[dict]:
    """The sessions that can read the person's files now: each grant the
    runtime lists as open (sealed, not stopped, not declined, its session
    not ended)."""
    got = runtime.call(box, "grants", door="page")
    return [g for g in got.get("grants", []) if g.get("stands") == "open"]


def left_lately(box: Path) -> list[str]:
    """What has left, newest first: the runtime's own lines, as the shared
    page shows them, the last few only."""
    return list(reversed(runtime.call(box, "shared", door="page").get("lines", [])))


def headline(now: list, refused: bool) -> str:
    if refused:
        return "Your record can’t be read right now."
    if not now:
        return "Nothing needs you."
    return f"{len(now)} thing{'s' * (len(now) != 1)} need{'s' * (len(now) == 1)} you."


def ring(now: list, refused: bool) -> str:
    """The catkin ring: how many need you, calm when none do."""
    look = "waits" if now else "" if refused else "calm"
    return (f'<div class="ring {look}"><b>{"?" if refused else len(now)}</b>'
            "<span>need you</span></div>")  # fmt: skip


def page(
    box: Path, token: str, note: tuple[str, str] = ("", ""), asked: str = ""
) -> str:
    """Home: whether anything needs you, and each thing that does as a card
    with its buttons; who can read your files now, with Stop; and what has
    left lately. Around the ring, the person's projects and a box to ask
    their own files, answered by code. What a person comes to check, first;
    the rest is in the Workshop. It all works without the page's script,
    which only lays it out and answers in place."""
    got = runtime.call(box, "waiting", door="page")
    refused = got.get("state") == "refused"
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    if refused:
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    items = folded(box, got.get("waiting", []))
    now = sorted((w for w in items if not w.get("later")),
                 key=lambda w: ORDER.index(shown_as(w)))  # fmt: skip
    aside = [w for w in items if w.get("later")]
    sub = ("Each thing below waits for your yes or no. Nothing happens until "
           "you click." if now else "When an assistant asks for something, it "
           "shows up here, and nothing happens until you say yes.")  # fmt: skip
    if aside and not now:
        sub = f"{len(aside)} set aside, still waiting, at the bottom of this page."
    head = (f'<div class="home">{ring(now, refused)}<div><h1>'
            f"{esc(headline(now, refused))}</h1>"
            f'<p class="soft">{"" if refused else esc(sub)}</p></div></div>')  # fmt: skip
    head = stage(box, head, asked)
    if asked.strip():
        parts.insert(
            0, answer_card(asked, runtime.call(box, "ask", asked, door="page"))
        )
    if now:
        what = kinds_said(now)  # the count is in the headline: here, only what
        parts.append(f'<p class="count">{esc(what[:1].upper() + what[1:])}.</p>')
    parts += [card(box, token, w).replace('class="card"', 'class="card needs"', 1)
              for w in now]  # fmt: skip
    parts.append(wrote_up_card(box, token))
    parts.append(desk_card(box, token))
    # the desk over their boxes, only where they listed some
    if runtime.person_boxes(box):
        parts.append(since_placeholder())
    parts.append(coming_placeholder())
    parts.append(reading_card(box, token))
    parts.append(lately_card(box))
    parts.append(lookups_card(box, token))
    if aside:
        rows = "".join(
            f'<div class="acts"><span>{esc(w.get("claim") or kind_of(w))}</span>'
            + button(token, "back", w["seal"], "Bring back")
            + "</div>"
            for w in aside
        )
        parts.append(
            f'<section class="card"><details><summary>Set aside: {len(aside)}, '
            f"still waiting</summary>{rows}</details></section>"
        )
    return shell(box, token, "/", parts, head)


def where_said(f: str) -> str:
    """A grant's folder as a row heads it: its name in bold and where it is,
    or one of the person's boxes as "your box NAME" and its folder."""
    if f.startswith(runtime.BOX_KEY):
        return (f"<b>{esc(runtime.folder_said(f))}</b> "
                f'<span class="soft">{esc(f[len(runtime.BOX_KEY) :])}</span>')  # fmt: skip
    return f'<b>{esc(Path(f).name or f)}</b> <span class="soft">{esc(f)}</span>'


def projects(box: Path) -> list[dict]:
    """Each project folder a session has asked from, newest first: lit while
    a session there can read the person's files."""
    seen: dict = {}
    for g in runtime.call(box, "grants", door="page").get("grants", []):
        f = str(g.get("for", ""))
        if not f or f.startswith(runtime.BOX_KEY):  # a box is said as one of theirs
            continue
        lit = seen.get(f, {}).get("lit", False) or g.get("stands") == "open"
        seen[f] = {"for": f, "since": g.get("since", ""), "lit": lit}
    others = [
        s.get("project", "")
        for s in runtime.call(box, "shelves", door="page").get("shelves", [])
    ]
    others += [
        t.get("for", "")
        for t in runtime.call(box, "tasks", door="page").get("tasks", [])
    ]
    for f in others:  # a project with a shelf or a task, and no session asking now
        if f and f != "any" and f not in seen:
            seen[f] = {"for": f, "since": "", "lit": False}
    return sorted(seen.values(), key=lambda p: p["since"], reverse=True)


def stage(box: Path, home: str, asked: str = "") -> str:
    """The ring and its headline, the box to ask your own files, and your
    projects around them (mockup 10's orbit, laid out by the page's script;
    without it, a row)."""
    # the boxes the person set up come first: what they made to work from,
    # lit while a session can read one of them
    reading = {g["for"] for g in runtime.call(box, "grants", door="page").get("grants", [])
               if g.get("stands") == "open"}  # fmt: skip

    def lit(g: list) -> bool:
        return any(runtime.BOX_KEY + b["box"] in reading for b in g)

    chips = "".join(
        f'<li class="project box{" lit" * lit(g)}" data-box="{esc(name)}" '
        f'data-files="{sum(b["files"] for b in g if not b["part"]) or sum(b["files"] for b in g)}" '
        f'data-parts="{esc("|".join(b["part"] + ":" + str(b["files"]) for b in g if b["part"]))}" '
        f'title="{esc(name)}: '
        + esc(f"your box{' and its ' + str(len(g) - 1) + ' part' + 's' * (len(g) != 2) if len(g) > 1 else ''}")
        + (f", {sum(b['waits'] or 0 for b in g)} waiting on your seal"
           if any(b["waits"] for b in g) else "")
        + (", an assistant can read it now" if lit(g) else "")
        + f'"><a href="/box?p={urllib.parse.quote(name, safe="")}">{esc(name)}</a></li>'
        for name, g in your_boxes(box).items()
    )  # fmt: skip
    chips += "".join(
        f'<li class="project{" lit" * p["lit"]}" data-folder="{esc(p["for"])}" '
        f'title="{esc(p["for"])}: '
        + ("an assistant can read your files here now" if p["lit"]
           else "no assistant can read your files here now")
        + f'">{esc(Path(p["for"]).name or p["for"])}</li>'
        for p in projects(box)
    )  # fmt: skip
    orbit = (f'<ul class="orbit" aria-label="Your projects">{chips}</ul>' if chips
             else "")  # fmt: skip
    return (
        f'<section class="stage"><div class="core">{home}'
        '<form class="ask" method="get" action="/ask" role="search">'
        '<input type="search" name="q" autocomplete="off" '
        'aria-label="Ask your files" placeholder="Ask your files…" '
        f'value="{esc(asked)}"><button type="submit">Ask</button></form>'
        f'</div>{orbit}<svg class="sky" aria-hidden="true"></svg></section>'
    )


def ago(ts: str) -> str:
    """How long ago, in a person's words: today, yesterday, 3 days ago."""
    try:
        then = time.mktime(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
    except (TypeError, ValueError):
        return ""
    days = int((time.time() - then) // 86400)
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    if days < 60:
        return f"{days} days ago"
    return f"{days // 30} months ago"


def file_link(where: str, place: str = "", desk: str = "", line: int = 0) -> str:
    if desk:
        return "/file?" + urllib.parse.urlencode({"path": desk, "line": line or 1})
    q = {"at": where, **({"p": place} if place and place != runtime.HERE_SAID else {})}
    return "/file?" + urllib.parse.urlencode(q)


def from_line(s: dict, place: str = "") -> str:
    """Where a passage is from, as what it is: the project, the file's own
    title and what the line sits under, and when it last changed; a link
    that opens the file here, at that line. The place a model cites stays,
    small, after."""
    where = str(s.get("where", ""))
    lacks = s.get("lacks") or []
    # the question's words this passage doesn't hold: served on the rest,
    # which on a broad folder is often the ordinary half (osier's `lacks`)
    missing = (f' <span class="lacks">doesn’t hold {esc(", ".join(f"“{w}”" for w in lacks[:6]))}</span>'
               if lacks else "")  # fmt: skip
    if not s.get("opens"):
        return f'<p class="file">{esc(where)}{missing}</p>'
    name = s.get("title") or s.get("file") or where
    desk = str(s.get("desk") or "")
    href = file_link(where, place, desk, int(s.get("line") or 1)) + (
        "" if desk else "#line"
    )
    bits = [f'<a class="src" href="{esc(href)}">'
            f"{esc(s.get('project', ''))} · {esc(name[:90])}</a>"]  # fmt: skip
    if s.get("under"):
        bits.append(f"under “{esc(s['under'][:80])}”")
    if ago(s.get("changed", "")):
        bits.append(f"changed {ago(s['changed'])}")
    shown = f"{s.get('file', '')}:{s.get('line', 1)}" if desk else where
    return (f'<p class="file">{" · ".join(bits)} '
            f'<span class="where">{esc(shown)}</span>{missing}</p>')  # fmt: skip


def answer_card(asked: str, got: dict) -> str:
    """What the person's files hold on their own question: each passage by
    file and line, answered by code. No model is asked."""
    passages = got.get("passages") or []
    if got.get("state") == "refused":
        body = f"<p>{esc(' '.join(x for x in (got.get('say'), got.get('next')) if x) or 'It couldn’t be asked.')}</p>"  # fmt: skip
    elif not passages:
        body = "<p>Your files hold nothing on that.</p>"
    else:
        body = "".join(
            f'{from_line(p)}<blockquote>{esc(p["text"].strip())}</blockquote>'
            for p in passages[:ANSWERED]
        )  # fmt: skip
    return (
        '<section class="card answer"><p class="kind">Asked of your files · '
        f"by code, no model</p><h2>{esc(asked)}</h2>{body}</section>"
    )


#: passages a place shows on a card asked beside others, before it is pulled apart
BESIDE_SHOWN = 3


def beside_card(asked: str, places: list[str], got: dict) -> str:
    """One question asked of several of the person's places beside each
    other, each its own column: what it holds, by file and line, or that it
    holds nothing (0). With no question yet, the places and a box to ask
    them. By code, no model."""
    keep = "|".join(places)
    if got.get("state") == "refused":
        said = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        return ('<section class="card beside" data-q="" data-places="">'
                '<p class="kind">Asked beside each other · by code, no model</p>'
                f"<p>{esc(said or 'It couldn’t be asked.')}</p></section>")  # fmt: skip
    cols = ""
    for p in got.get("beside", []):
        name = p["place"]
        head = "Your files" if name == runtime.HERE_SAID else f"Your box {name}"
        if not asked:
            body = ""
        elif not p["found"]:
            body = '<p class="none">Nothing here · 0</p>'
        else:
            body = (f'<p class="soft">{p["found"]} passage{"s" * (p["found"] != 1)}</p>'
                    + "".join(
                        f'<div class="said{" more" * (i >= BESIDE_SHOWN)}">'
                        f"{from_line(s, name)}"
                        f"<blockquote>{esc(s['text'].strip())}</blockquote></div>"
                        for i, s in enumerate(p["passages"][:ANSWERED])))  # fmt: skip
        cols += f'<div class="col" data-place="{esc(name)}"><h3>{esc(head)}</h3>{body}</div>'
    form = (
        '<form class="besideask" method="get" action="/beside">'
        + "".join(f'<input type="hidden" name="b" value="{esc(p)}">' for p in places)
        + f'<input name="q" maxlength="500" value="{esc(asked)}" '
        'placeholder="Ask these beside each other…" aria-label="Ask these beside each other">'
        '<button type="submit">Ask</button></form>'
    )
    return (
        f'<section class="card beside" data-q="{esc(asked)}" data-places="{esc(keep)}">'
        '<p class="kind">Asked beside each other · by code, no model</p>'
        + (
            f"<h2>{esc(asked)}</h2>"
            if asked
            else "<h2>Ask these beside each other</h2>"
        )
        + f'<div class="cols">{cols}</div>{form}</section>'
    )


def coming_card(box: Path) -> str:
    """What is coming up and what is marked to do, from the person's files
    (Willow's coming-up and todo reports): "anything I'm about to forget?",
    answered before it is asked, by code, each line by file and line."""
    parts = []
    for name, said in (("coming-up", "Coming up"), ("todo", "Marked to do")):
        got = runtime.call(box, "report", name, door="page")
        lines = [
            ln.removeprefix("## ")
            for ln in str(got.get("text", "")).splitlines()[1:]
            if ln.strip()
        ]
        if lines:
            more = len(lines) - COMING
            parts.append(
                f'<p><b>{esc(said)}</b></p><ul class="plain">'
                + "".join(f"<li>{esc(ln)}</li>" for ln in lines[:COMING])
                + "</ul>"
                + (f'<p class="soft">…and {more} more.</p>' if more > 0 else "")
            )
    body = "".join(parts) or (
        "<p>Nothing dated in your files for the next two weeks, and nothing marked to do.</p>"
    )
    return f'<section class="card coming"><p class="kind">Coming up, and to do</p>{body}</section>'


def since_said(b: dict) -> list[str]:
    """One box's news as the person reads it, each a short phrase."""
    said = []
    if b["first"]:
        said.append(f"{b['files']}{'+' if b['more'] else ''} files, not looked at yet")
    for k, word in (("new", "new"), ("edited", "changed"), ("gone", "gone")):
        if b[k]:
            said.append(f"{b[k]} file{'s' * (b[k] != 1)} {word}")
    if b["waits"]:
        said.append(f"{b['waits']} wait{'s' * (b['waits'] == 1)} on your seal")
    n = b["coming_up"]["count"]
    if n:
        said.append(f"{n} date{'s' * (n != 1)} coming up")
    n = b["todo"]["count"]
    if n:
        said.append(f"{n} marked to do")
    if b["ran"] is not None:
        said.append("its stack ran today" if b["ran"] == 0
                    else f"its stack last ran {b['ran']} day{'s' * (b['ran'] != 1)} ago")  # fmt: skip
    return said


def since_card(box: Path, token: str) -> str:
    """Since you last looked: each of the person's boxes where something
    happened, one line each, and nothing about the ones where nothing did.
    Read by code from the boxes, written in none of them; "I've looked"
    keeps where things stand, so next time says only what came after."""
    got = runtime.call(box, "since", door="page")
    if got.get("state") != "listed":
        return ""  # no boxes listed: Home is as it was
    news = [b for b in got["boxes"] if b["news"]]
    quiet = len(got["boxes"]) - len(news)
    rows = []
    for b in news:
        dates = "".join(
            f"<li class='soft'>{esc(ln)}</li>" for ln in b["coming_up"]["lines"]
        )
        rows.append(
            f'<li><a href="/box?p={urllib.parse.quote(b["name"].split("/")[0])}">'
            f"<b>{esc(b['name'])}</b></a>: {esc(' · '.join(since_said(b)))}"
            + (f'<ul class="plain">{dates}</ul>' if dates else "")
            + "</li>"
        )
    when = (f"since {esc(got['looked'][:16].replace('T', ' '))} UTC" if got.get("looked")
            else "since you set them up")  # fmt: skip
    body = (f'<ul class="plain">{"".join(rows)}</ul>' if rows
            else "<p>Nothing new in your boxes.</p>")  # fmt: skip
    if quiet and rows:
        body += f'<p class="soft">Nothing new in {quiet} other box{"es" * (quiet != 1)}.</p>'
    return (
        f'<section class="card since"><p class="kind">Since you last looked, {when}</p>'
        f"{body}{button(token, 'since_seen', 'all', 'I’ve looked')}</section>"
    )


def since_placeholder() -> str:
    """Home's place for the desk: filled after the page opens, since it reads
    every box; without the page's script, a link to it."""
    return (
        '<section class="card since" data-load="/since"><p class="kind">Since you last '
        'looked</p><p><a href="/since">What happened in your boxes</a></p></section>'
    )


def coming_placeholder() -> str:
    """Home's place for the coming-up card: filled after the page opens,
    since the reports read the whole folder; without the page's script, a
    link to it."""
    return (
        '<section class="card coming" data-load="/coming"><p class="kind">Coming up, and to '
        'do</p><p><a href="/coming">What is coming up, and what is marked to do</a></p></section>'
    )


def project_link(folder: str) -> str:
    return "/project?f=" + urllib.parse.quote(folder, safe="")


def project_page(
    box: Path, token: str, folder: str, note: tuple[str, str] = ("", "")
) -> str:
    """One project, to work in: whether an assistant can read the person's
    files here now (Stop) or asks to (Sign); what is to do here, with a box
    to add something for an assistant to do (it waits on the person's
    signature) and Drop; and what an assistant left on this project's shelf."""
    at = project_link(folder)
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    waits = folded(box, runtime.call(box, "waiting", door="page").get("waiting", []))
    known = runtime.grants_known(box)
    grant_for = {e.get("seal"): e.get("for") for e in known.values()}
    grant_for.update({e["seal"]: e.get("for")
                      for e in runtime.standings_known(box).values()})  # fmt: skip
    tasks = runtime.call(box, "tasks", door="page").get("tasks", [])
    task_seal = {tid: e.get("seal") for tid, e in runtime.tasks_known(box).items()}
    mine = {task_seal.get(t["id"]) for t in tasks if t.get("for") == folder}
    for w in waits:  # what here waits on the person: a session asking, a task
        if w.get("later"):
            continue
        if grant_for.get(w["seal"]) == folder or w["seal"] in mine:
            parts.append(
                card(box, token, w, at).replace('class="card"', 'class="card needs"', 1)
            )
    reading = [g for g in reading_now(box) if g.get("for") == folder]
    parts.append(
        '<section class="card"><p class="kind">Your assistant here</p>'
        + (
            "".join(
                f"<p>A session can read your files here, since {esc(when(g['since']))}.</p>"
                + '<div class="acts">' + button(token, "stop", g["seal"], "Stop", at=at) + "</div>"
                for g in reading
            )
            or "<p>No assistant can read your files here now. When one working in this "
            "folder asks, it shows up above.</p>"
        )
        + "</section>"
    )  # fmt: skip
    rows = []
    for t in tasks:
        if t.get("for") != folder or str(t.get("stands", "")).startswith("waiting"):
            continue
        done = t.get("stands") in ("done", "dropped") or t.get("stands", "").startswith(
            "not given"
        )
        drop = "" if done else button(token, "task_drop", t["id"], "Drop", at=at)
        rows.append(
            ("<li class='done'>" if done else "<li>") + f"{esc(t.get('words', ''))}"
            f'<br><span class="soft">{esc(t.get("stands", ""))}</span>'
            + (f'<div class="acts">{drop}</div>' if drop else "")
            + "</li>"
        )
    parts.append(
        '<section class="card todo"><p class="kind">To do here</p>'
        + (f'<ul class="plain">{"".join(rows)}</ul>' if rows else "<p>Nothing to do here yet.</p>")
        + '<form method="post" action="/act" class="add">'
        f'<input type="hidden" name="k" value="{esc(token)}">'
        '<input type="hidden" name="act" value="task_add">'
        f'<input type="hidden" name="for" value="{esc(folder)}">'
        '<input type="text" name="subject" required maxlength="2000" autocomplete="off" '
        'aria-label="Something for your assistant to do here" '
        'placeholder="Something for your assistant to do here…">'
        '<button type="submit">Add</button></form>'
        '<p class="soft">It waits for your signature; then an assistant working in this '
        "project can take it up.</p></section>"
    )  # fmt: skip
    shelf = next((s for s in runtime.call(box, "shelves", door="page").get("shelves", [])
                  if s.get("project") == folder), {})  # fmt: skip
    items = "".join(
        f'<li><a href="/shelf?f={urllib.parse.quote(folder, safe="")}&amp;name='
        f'{urllib.parse.quote(i["name"], safe="")}">{esc(i["name"])}</a> '
        f'<span class="soft">{esc(when(i.get("when", "")))}</span></li>'
        for i in shelf.get("items", [])
    )
    parts.append(
        '<section class="card shelf"><p class="kind">From your assistant</p>'
        + (f'<ul class="plain">{items}</ul>' if items else
           "<p>Nothing on this project’s shelf yet. What an assistant makes here "
           "for you is kept on it.</p>")
        + "</section>"
    )  # fmt: skip
    asks = sum(1 for p in parts if 'class="card needs"' in p)
    open_rows = sum(1 for r in rows if not r.startswith("<li class='done'>"))
    kept = len(shelf.get("items", []))
    said = [
        "an assistant can read here" if reading else "no assistant can read here",
        f"{open_rows} to do" if open_rows else "nothing to do yet",
    ]
    if kept:
        said.append(f"{kept} on its shelf")
    if asks:
        said.insert(0, f"{asks} waiting on your signature")
    line = "; ".join(said)
    head = (
        f'<div class="projecthead"><h1>{esc(Path(folder).name or folder)}</h1>'
        f'<p class="soft">{esc(folder)}</p>'
        f'<p class="says">{esc(line[:1].upper() + line[1:])}.</p></div>'
    )
    return shell(box, token, "/project", parts, head)


def your_boxes(box: Path) -> dict:
    """The person's boxes, by project, in the order they listed: each
    project's own box first, then its parts."""
    out: dict = {}
    for b in runtime.call(box, "boxes", door="page").get("boxes", []):
        out.setdefault(b["project"], []).append(b)
    return out


def box_page(box: Path, token: str, name: str) -> str:
    """One project of the person's boxes: each box, its own and its parts,
    with the folders it reads and how many files they hold, the stacks
    beside it, and how many things wait on their seal there."""
    group = your_boxes(box).get(name)
    if not group:
        parts = ['<section class="card"><p>That isn’t one of your boxes. The boxes '
                 "you work from are the ones listed in boxes.txt beside your "
                 "record.</p></section>"]  # fmt: skip
        return shell(box, token, "/box", parts, f"<h1>{esc(name)}</h1>")
    parts, files, waits = [], 0, 0
    for b in group:
        files += b["files"]
        waits += b["waits"] or 0
        reads = "".join(
            f"<li><b>{esc(k)}</b> <span class='soft'>{esc(v)}</span></li>"
            for k, v in b["reads"].items()
        )
        n = f"{'more than ' if b['more'] else ''}{b['files']}"
        stacks = (f"Its stack{'s' * (len(b['stacks']) != 1)}: "
                  f"{esc(', '.join(b['stacks']))}." if b["stacks"]
                  else "No stack beside it yet.")  # fmt: skip
        owed = ("Its record can’t be read right now." if b["waits"] is None
                else f"{b['waits']} wait{'s' * (b['waits'] == 1)} on your seal there."
                if b["waits"] else "Nothing waits on your seal there.")  # fmt: skip
        parts.append(
            f'<section class="card boxcard"><p class="kind">'
            f"{'A part of ' + esc(name) if b['part'] else 'The box'}</p>"
            f"<h2>{esc(b['part'] or name)}</h2>"
            f"<p>It reads {esc(n)} file{'s' * (n != '1')} from:</p>"
            f'<ul class="plain">{reads}</ul>'
            f'<p class="soft">{stacks} {owed}</p></section>'
        )
    kids = len(group) - 1
    said = [f"{kids} part{'s' * (kids != 1)}" if kids else "one box",
            f"{files} file{'s' * (files != 1)}"]  # fmt: skip
    if waits:
        said.insert(0, f"{waits} waiting on your seal")
    line = "; ".join(said)
    head = (
        f'<div class="projecthead"><h1>{esc(name)}</h1>'
        f'<p class="says">{esc(line[:1].upper() + line[1:])}.</p></div>'
    )
    return shell(box, token, "/box", parts, head)


_BOLD = re.compile(r"\*\*(.+?)\*\*")
_CODE = re.compile(r"`([^`]+)`")
_LIST = re.compile(r"^(?:[-*] |\d{1,3}[.)] )")


def inline(raw: str) -> str:
    """One line's words, every character escaped first; then `code` and
    **bold** become tags, bold reaching across a code span. What a span
    holds was escaped already, so it can only ever be text; and code is not
    read for bold."""
    spans: list[str] = []

    def keep(m: re.Match) -> str:
        spans.append(f"<code>{m.group(1)}</code>")
        return f"\x00{len(spans) - 1}\x00"

    text = _CODE.sub(keep, esc(raw.replace("\x00", "")))
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def as_page(text: str) -> str:
    """Words an assistant wrote, as a person reads them: `# ` lines as
    headings, `- ` and `1. ` lines as lists, `**bold**` and `code` as
    themselves, a blank line between paragraphs, and a fenced block as it
    is. Every character is escaped before any tag is made, so what an
    assistant wrote is never markup of its own; a link is never made, a
    `[word](address)` stays as the characters it is. It reads the same rule
    Willow's browse reads a suggestion's answer by, written again here."""
    out: list[str] = []
    para: list[str] = []
    items: list[str] = []
    ordered = False
    fence: list[str] | None = None

    def close() -> None:
        if items:
            tag = "ol" if ordered else "ul"
            out.append(
                f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>"
            )
            items.clear()
        if para:
            out.append("<p>" + "\n".join(para) + "</p>")
            para.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if fence is not None:
            if line.startswith("```"):
                out.append("<pre>" + esc("\n".join(fence)) + "</pre>")
                fence = None
            else:
                fence.append(raw)
        elif line.startswith("```"):
            close()
            fence = []
        elif not line:
            close()
        elif line.startswith("#"):
            close()
            level = min(len(line) - len(line.lstrip("#")), 3)
            said = line.lstrip("#")
            if said[:1] in (" ", ""):
                out.append(f"<h{level + 1}>{inline(said.strip())}</h{level + 1}>")
            else:
                para.append(inline(line))
        elif _LIST.match(line):
            numbered = line[0].isdigit()
            if para or (items and numbered != ordered):
                close()
            ordered = numbered
            items.append(inline(_LIST.sub("", line, 1)))
        else:
            if items:
                close()
            para.append(inline(line))
    if fence is not None:  # a fence never closed: what it held is still shown
        out.append("<pre>" + esc("\n".join(fence)) + "</pre>")
    close()
    return "".join(out)


def reads_as_page(name: str) -> bool:
    """A shelf item that is a page to read, not a file to look at: named .md."""
    return name.lower().endswith((".md", ".markdown"))


def page_title(text: str, name: str) -> str:
    """What a page is called: its first `# ` line, or its name."""
    for ln in text.splitlines():
        if ln.startswith("# ") and ln[2:].strip():
            return re.sub(r"[*`]", "", ln[2:]).strip()[:120]
    return name


#: how many projects' write-ups Home shows
WROTE_MOST = 3


def wrote_up_card(box: Path, token: str = "") -> str:
    """What an assistant wrote up lately, on Home: the newest thing named
    .md on each project's shelf, newest first, a few. They are the
    assistant's words, shown as such, with the way to read each; Home shows
    nothing here when there is none. It decides nothing and asks for no seal."""
    found = []
    for s in runtime.call(box, "shelves", door="page").get("shelves", []):
        pages = [
            i for i in s.get("items", []) if reads_as_page(i["name"]) and i.get("when")
        ]
        if s.get("project") and pages:
            found.append(
                (s["project"], max(pages, key=lambda i: (i["when"], i["name"])))
            )
    found.sort(key=lambda f: (f[1]["when"], f[0]), reverse=True)
    rows = []
    for folder, item in found[:WROTE_MOST]:
        got = runtime.call(
            box, "shelf_read", {"project": folder, "name": item["name"]}, door="page"
        )
        title = page_title(got.get("says", ""), item["name"])
        made = " · ".join(
            x for x in (when(item["when"]),
                        f"session {item['session'][:8]}" if item.get("session") else "")
            if x
        )  # fmt: skip
        link = (f'/shelf?f={urllib.parse.quote(folder, safe="")}&amp;name='
                f'{urllib.parse.quote(item["name"], safe="")}')  # fmt: skip
        rows.append(
            f"<li>Your assistant wrote up <b>{esc(Path(folder).name or folder)}</b>: "
            f'<a href="{link}">{esc(title)}</a>'
            f'<br><span class="soft">{esc(made)}</span></li>'
        )
    if not rows:
        return ""
    return (
        '<section class="card wrote"><p class="kind">What your assistant wrote up</p>'
        f'<ul class="plain">{"".join(rows)}</ul>'
        '<p class="soft">These are its words about its own work, not your files.</p>'
        "</section>"
    )


def shelf_page(box: Path, token: str, folder: str, name: str) -> str:
    """One thing off a project's shelf: what an assistant wrote there, said
    to be the assistant's and not the person's files. A page named .md is
    read as a page; anything else is shown as it is."""
    got = runtime.call(
        box, "shelf_read", {"project": folder, "name": name}, door="page"
    )
    if got.get("state") != "taken":
        body = f"<p>{esc(' '.join(x for x in (got.get('say'), got.get('next')) if x) or 'It isn’t on the shelf.')}</p>"  # fmt: skip
    else:
        body = (
            '<p class="soft">An assistant wrote this in this project. It is its words, '
            "not your files.</p>"
            + (f'<div class="said">{as_page(got.get("says", ""))}</div>'
               if reads_as_page(name) else f"<pre>{esc(got.get('says', ''))}</pre>")
        )  # fmt: skip
    parts = [
        f'<section class="card"><p class="kind">From your assistant</p><h2>{esc(name)}</h2>'
        f'{body}<p><a href="{esc(project_link(folder))}">Back to {esc(Path(folder).name or folder)}</a></p></section>'
    ]
    return shell(
        box, token, "/project", parts, f"<h1>{esc(Path(folder).name or folder)}</h1>"
    )


def reading_card(box: Path, token: str) -> str:
    """Who can read the person's files now: each session they let in, by
    its project folder, with Stop. Said plainly when there is none."""
    now = reading_now(box)
    ever = from_now_on(box)
    if not now and not ever:
        return (
            '<section class="card"><p class="kind">Who can read your files now</p>'
            "<p>No assistant can read your files right now. One that asks shows "
            "up at the top of this page.</p></section>"
        )
    # a project allowed from now on first, as one row with one Stop: the
    # sessions let in by it are counted in that row, not each listed
    rows = ""
    for s in ever:
        under = sum(1 for g in now if g["seal"] == s["seal"])
        reading = (f" {under} session{'s' * (under != 1)} reading now."
                   if under else " No session is reading now.")  # fmt: skip
        abox = s["for"].startswith(runtime.BOX_KEY)
        rows += (
            f'<li class="ever" data-folder="{esc(s["for"])}">'
            + where_said(s["for"])
            + "<br>"
            f"<b>Signed from now on</b>, since {esc(when(s['since']))}: each "
            "assistant session that "
            + ("asks for this box" if abox else "works here")
            + f" is let in without asking you.{reading}"
            '<div class="acts">'
            + button(token, "stop", s["seal"], "Stop from now on")
            + "</div></li>"
        )
    standing = {s["seal"] for s in ever}
    rows += "".join(
        f'<li data-folder="{esc(g["for"])}">'
        + where_said(g["for"])
        + "<br>"
        + (
            "An assistant session reading this box"
            if g["for"].startswith(runtime.BOX_KEY)
            else "An assistant session working in this folder"
        )
        + f", since {esc(when(g['since']))}. "
        "It is given what your files hold on what it asks, with names and "
        "numbers withheld, until the session ends."
        + '<div class="acts">'
        + button(token, "stop", g["seal"], "Stop")
        + "</div></li>"
        for g in now
        if g["seal"] not in standing
    )
    n = len(now)
    said = f"{n} session{'s' * (n != 1)}" if n else "No session right now"
    return (
        '<section class="card"><p class="kind">Who can read your files now</p>'
        f'<h2>{said}</h2><ul class="plain">{rows}</ul></section>'
    )


def lookups_card(box: Path, token: str) -> str:
    """The lookup servers running for the person's boxes, each with Stop:
    one process that keeps a box's record checked so a lookup answers
    quickly. Nothing is shown while none runs."""
    running = runtime.call(box, "lookups", door="page").get("lookups", [])
    if not running:
        return ""
    rows = "".join(
        "<li>"
        + f"<b>{esc(Path(s.get('box', '')).parent.name or s.get('box', ''))}</b>"
        + f", since {esc(when(s.get('since') or ''))}: your record checked once "
        "and kept ready, so a lookup doesn't read it all again. "
        + f"{int(s.get('bites') or 0)} lookup{'s' * (s.get('bites') != 1)} so far. "
        f"It stops by itself after {runtime.LOOKUP_IDLE // 60} minutes with "
        "nobody asking."
        '<div class="acts">'
        + button(token, "lookups_stop", s["id"], "Stop")
        + "</div></li>"
        for s in running
    )
    line = runtime.line_state()
    if line.get("state") == "open":
        rows += (
            f"<li><b>The line to your local models</b>, since "
            f"{esc(when(line.get('since') or ''))}: open while one of these "
            "runs, and closed with the last, so nothing can ask a model on "
            "this machine while you're away.</li>"
        )
    return (
        '<section class="card"><p class="kind">Kept ready on this machine</p>'
        f'<ul class="plain">{rows}</ul></section>'
    )


def from_now_on(box: Path) -> list[dict]:
    """The projects the person allowed from now on, and still allows."""
    got = runtime.call(box, "grants", door="page")
    return [s for s in got.get("from_now_on", []) if s.get("stands") == "open"]


def lately_card(box: Path) -> str:
    """What has left lately, newest first, and the way to all of it."""
    lines = left_lately(box)
    if not lines:
        return (
            '<section class="card"><p class="kind">What has left lately</p>'
            "<p>Nothing has left your files yet.</p></section>"
        )
    rows = "".join(f"<li>{esc(ln)}</li>" for ln in lines[:LATELY])
    return (
        '<section class="card"><p class="kind">What has left lately</p>'
        f'<ul class="plain">{rows}</ul><p><a href="/shared">Everything that has '
        f"left ({len(lines)})</a></p></section>"
    )


def state_print(box: Path) -> str:
    """A short print of what Home shows: what waits and what was set aside,
    who can read the files now, how much has left. The page's script looks
    at it now and then, and looks again at Home only when it changes."""
    waits = runtime.call(box, "waiting", door="page").get("waiting", [])
    seen = {
        "waits": sorted(f"{w.get('seal')}:{bool(w.get('later'))}" for w in waits),
        "reading": sorted(g["seal"] for g in reading_now(box)),
        "ever": sorted(s["seal"] for s in from_now_on(box)),
        "left": len(left_lately(box)),
        "wrote": sorted(
            f"{s.get('project')}:{i['name']}:{i.get('when')}"
            for s in runtime.call(box, "shelves", door="page").get("shelves", [])
            for i in s.get("items", [])
            if reads_as_page(i["name"])
        ),
    }
    return hashlib.sha256(json.dumps(seen, sort_keys=True).encode()).hexdigest()[:16]


def strip(box: Path) -> str:
    """The strip: one line, for a small window left open. It looks again
    each minute by itself (a refresh, not a script), and has no buttons:
    a click on it opens Home."""
    got = runtime.call(box, "waiting", door="page")
    refused = got.get("state") == "refused"
    now = [w for w in folded(box, got.get("waiting", [])) if not w.get("later")]
    said = [headline(now, refused).rstrip(".")]
    if not refused:
        n = len(reading_now(box))
        said.append(f"{n} session{'s' * (n != 1)} can read your files" if n
                    else "no assistant can read your files")  # fmt: skip
        lines = left_lately(box)
        if lines:
            said.append("last left " + lines[0][:16])
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta http-equiv="refresh" content="60">'
        f"<title>{esc(said[0])}</title>"
        '<link rel="stylesheet" href="/style.css">'
        '</head><body class="strip"><p class="strip">'
        + esc(" · ".join(said))
        + ' · <a href="/" target="_blank">Open Home</a></p></body></html>'
    )


def shell(box: Path, token: str, at: str, parts: list[str], head: str = "") -> str:
    """Any page, whole: Home, the Workshop and the strip to go to, and a way
    to stop; on a Workshop page, its pages too. Then the page's name (or
    Home's own head), what it holds, and whose record it is."""
    titles = {"/": "Home", "/project": "Project", "/box": "Box", "/since": "Since you last looked", "/coming": "Coming up",
              "/beside": "Beside each other", "/file": "A file",
              "/files": "Your files", "/desk": "Asked of your desk",
              **WORKSHOP}  # fmt: skip
    top = [("/", "Home"), ("/status", "Workshop"), ("/strip", "Strip")]
    here = "/status" if at in WORKSHOP else at
    nav = " · ".join(
        f"<strong>{esc(t)}</strong>"
        if href == here
        else f'<a href="{href}">{esc(t)}</a>'
        for href, t in top
    )
    sub = ""
    if at in WORKSHOP:
        sub = '<nav class="sub">' + " · ".join(
            f"<strong>{esc(t)}</strong>" if href == at else f'<a href="{href}">{esc(t)}</a>'
            for href, t in WORKSHOP.items()
        ) + "</nav>"  # fmt: skip
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{esc(titles[at])}</title>"
        '<link rel="stylesheet" href="/style.css">'
        + APP_TAG
        + f'</head><body><nav class="acts top"><span>{nav}</span>'
        + button(token, "quit", "", "Close this page")
        + f"</nav>{sub}<main>{head or f'<h1>{esc(titles[at])}</h1>'}"
        + "".join(parts)
        + f'</main><footer class="soft">Your record: {esc(box)}. This page is on this '
        "machine only. Signing or declining is proved with your key, which this "
        "page never reads, shows or sends.</footer></body></html>"
    )


def file_page(box: Path, token: str, where: str, place: str = "",
              note: tuple[str, str] = ("", ""), desk: str = "", line: int = 1) -> str:  # fmt: skip
    """A passage's file, opened on the page at its line: its words to read
    and, where it is the file itself, to change and save. Saved only on the
    person's click, and only if the file is as they opened it; a copy opens
    to read only, and says so. Nothing here is a model's."""
    asked = {"desk": desk, "line": line} if desk else {"where": where, "box": place}
    got = runtime.call(box, "source", asked, door="page")
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    if got.get("state") != "opened":
        said = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card"><p>{esc(said or "That file can’t be opened.")}</p></section>')  # fmt: skip
        return shell(box, token, "/file", parts)
    line = int(got.get("line") or 1)
    bits = [x for x in (f"line {line}",
                        f"under “{got['under']}”" if got.get("under") else "",
                        f"changed {ago(got.get('changed', ''))}") if x]  # fmt: skip
    head = (f'<h1>{esc(got.get("title") or got.get("file"))}</h1>'
            f'<p class="soft">{esc(got.get("project", ""))} · {esc(got.get("file", ""))} · '
            f'{esc(" · ".join(bits))}</p>')  # fmt: skip
    rows = got["text"].count("\n") + 1
    area = (f'<textarea name="text" id="text" class="editor" data-line="{line}" '
            f'rows="{min(max(rows, 12), 40)}" spellcheck="false"'
            f'{"" if got.get("writes") else " readonly"}>\n{esc(got["text"])}</textarea>')  # fmt: skip
    if got.get("writes"):
        form = (
            '<form method="post" action="/file" class="card file-edit">'
            f'<input type="hidden" name="k" value="{esc(token)}">'
            f'<input type="hidden" name="where" value="{esc(where)}">'
            f'<input type="hidden" name="p" value="{esc(place)}">'
            f'<input type="hidden" name="desk" value="{esc(desk)}">'
            f'<input type="hidden" name="seen" value="{esc(got["seen"])}">'
            f'{area}<div class="acts"><button type="submit" class="save">Save</button>'
            f'<span class="soft">Saved to the file itself, where it lives. Your record '
            f"reads it as changed the next time it looks.</span></div></form>"
        )  # fmt: skip
    else:
        why = ("This file can't be changed by you, so it opens to read only."
               if got.get("own") else
               "This is a copy your box keeps, so it opens to read only: a change "
               "here would be lost when the copy is made again.")  # fmt: skip
        form = f'<section class="card file-edit">{area}<p class="soft">{esc(why)}</p></section>'
    return shell(box, token, "/file", [*parts, form], head=head)


def size_said(n: float) -> str:
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024
    return ""


def files_page(box: Path, token: str, d: str = "~", hidden: bool = False,
               note: tuple[str, str] = ("", "")) -> str:  # fmt: skip
    """The person's own file browser: a folder of their home, its folders
    and files, each to open or bring onto the desk. Names and sizes only;
    nothing in a file is read until they open it."""
    got = runtime.call(box, "files", {"dir": d, "hidden": hidden}, door="page")
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    if got.get("state") != "listed":
        said = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card"><p>{esc(said or "That folder can’t be listed.")}</p></section>')  # fmt: skip
        return shell(box, token, "/files", parts)
    here, home = Path(got["dir"]), Path(got["home"])
    crumbs, at = [], here
    while True:
        crumbs.insert(0, (at, "Home folder" if at == home else at.name))
        if at == home or at == at.parent:
            break
        at = at.parent
    trail = " / ".join(
        f'<a href="/files?{esc(urllib.parse.urlencode({"d": str(c)}))}">{esc(n)}</a>'
        for c, n in crumbs)  # fmt: skip
    on = set(got.get("desk", []))
    here_back = "/files?" + urllib.parse.urlencode({"d": str(here)})
    rows = []
    for f in got["files"]:
        folder = f["kind"] == "folder"
        q = urllib.parse.urlencode({"d": f["path"]} if folder else {"path": f["path"]})
        href = ("/files?" if folder else "/file?") + q
        kind = "box" if f.get("box") else f["kind"]
        icon = {"box": "▣", "folder": "▸", "file": "·"}[kind]
        bring = ('<span class="soft">on your desk</span>' if f["path"] in on else
                 button(token, "desk_add", f["path"], "Bring in", at=here_back))  # fmt: skip
        size = "" if folder else size_said(f["size"]) + " · "
        rows.append(f'<li class="f {kind}"><span class="i">{icon}</span>'
                    f'<a href="{esc(href)}">{esc(f["name"])}</a>'
                    f'<span class="soft">{esc(size)}{esc(ago(f["changed"]))}</span>{bring}</li>')  # fmt: skip
    more = f'<p class="soft">And {got["more"]} more.</p>' if got.get("more") else ""
    flip = urllib.parse.urlencode({"d": str(here), **({} if hidden else {"h": "1"})})
    bring_here = ('<span class="soft">This folder is on your desk.</span>' if str(here) in on
                  else button(token, "desk_add", str(here), "Bring this folder in", at=here_back))  # fmt: skip
    head = (f'<h1>Your files</h1><p class="crumbs">{trail}</p>'
            f'<div class="acts"><a href="/files?{esc(flip)}">'
            f'{"Hide" if hidden else "Show"} hidden files</a>{bring_here}</div>')  # fmt: skip
    listed = "".join(rows) or "<li>Nothing here.</li>"
    body = f'<section class="card files"><ul class="plain browse">{listed}</ul>{more}</section>'
    return shell(box, token, "/files", [*parts, body], head=head)


def desk_card(box: Path, token: str) -> str:
    """What the person brought in to work with, each by where it lives: a
    file to open and change, a folder or a box to ask and to work on with a
    session, any of it put away again. And the way to bring more in."""
    got = runtime.call(box, "desk", door="page")
    items = []
    for d in got.get("desk", []):
        path, name = d["path"], d.get("name") or Path(d["path"]).name
        away = button(token, "desk_drop", path, "Put away")
        if d.get("gone"):
            items.append(f'<li class="desk-item"><b>{esc(name)}</b> <span class="soft">isn’t '
                         f'there any more.</span><div class="acts">{away}</div></li>')  # fmt: skip
            continue
        kind = d.get("kind", "file")
        if kind == "file":
            opens = f'<a class="go" href="/file?{esc(urllib.parse.urlencode({"path": path}))}">Open</a>'
            work = ""
        else:
            opens = f'<a class="go" href="/files?{esc(urllib.parse.urlencode({"d": path}))}">Look inside</a>'
            work = f'<a class="go" href="{esc(project_link(path))}">Work on it together</a>'
        mine = ('<label class="soft"><input type="checkbox" name="m" value="1"> '
                "ask your model</label>" if kind == "file" else "")  # fmt: skip
        ask = (f'<form class="desk-ask" method="get" action="/desk">'
               f'<input type="hidden" name="path" value="{esc(path)}">'
               f'<input name="q" maxlength="500" placeholder="Ask {esc(name)}…" required>'
               f'<button type="submit">Ask</button>{mine}</form>')  # fmt: skip
        what = {"box": "a box", "folder": "a folder", "file": "a file"}[kind]
        items.append(f'<li class="desk-item {kind}"><b>{esc(name)}</b> <span class="soft">'
                     f"{what} in {esc(d.get('project', ''))} · brought in "
                     f"{esc(ago(d.get('since', '')))}</span>{ask}"
                     f'<div class="acts">{opens}{work}{away}</div></li>')  # fmt: skip
    empty = ("" if items else "<p>Nothing on your desk yet. Bring in a file, a folder "
             "or a box to work with it here.</p>")  # fmt: skip
    return ('<section class="card desk"><p class="kind">Your desk</p>'
            f'{empty}<ul class="plain">{"".join(items)}</ul>'
            '<p><a class="go" href="/files">Your files</a></p></section>')  # fmt: skip


def desk_answer(asked: dict, got: dict) -> str:
    """A thing on the desk, asked: lines found by code, each opening its
    file at its line, or what the person's own model said, marked so."""
    name = Path(str(asked.get("path", ""))).name
    q = str(asked.get("question", ""))
    if got.get("state") == "refused":
        said = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        body = f"<p>{esc(said or 'It couldn’t be asked.')}</p>"
    elif got.get("said"):
        body = (f'<blockquote class="model">{esc(got["said"])}</blockquote>'
                f'<p class="soft">Said by {esc(got.get("by", "your model"))}, from the file '
                "alone. Nothing checked it, and nothing left this machine.</p>")  # fmt: skip
    elif not got.get("passages"):
        body = f"<p>{esc(name)} holds nothing on that.</p>"
    else:
        body = "".join(f"{from_line(p)}<blockquote>{esc(p['text'].strip())}</blockquote>"
                       for p in got["passages"][:ANSWERED])  # fmt: skip
        if got.get("more"):
            body += f'<p class="soft">And {got["more"]} more lines.</p>'
    by = got.get("by", "")
    return (f'<section class="card answer"><p class="kind">Asked of {esc(name)}'
            f'{" · " + esc(by) if by else ""}</p><h2>{esc(q)}</h2>{body}</section>')  # fmt: skip


def shared_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """Every page the person was asked to share and where it stands, each
    with a way to stop it; then what has left, to whom and when."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "scopes", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    elif not got.get("scopes"):
        parts.append('<section class="card">You haven’t been asked to share a page yet.</section>')  # fmt: skip
    for sc in got.get("scopes", []):
        subject, stands = sc["seal"], str(sc.get("stands", ""))
        pv = runtime.call(box, "preview", subject, door="page")
        text = (pv.get("previews") or [{}])[0].get("page", "The page can’t be shown.")
        places = "; ".join(sc.get("places", []))
        stop = (
            ""
            if stands.startswith("stopped")
            else '<div class="acts">'
            + button(token, "stop", subject, "Stop sharing this", at="/shared")
            + '<span class="soft">it is never given to a model again</span></div>'
        )
        parts.append(
            '<section class="card"><p class="kind">A page to share</p>'
            f"<h2>{esc(places)}</h2><p>{esc(stands[:1].upper() + stands[1:])}.</p>"
            f"<details><summary>What this page holds</summary><pre>{esc(text)}</pre>"
            f'<p class="soft">Its name on your record: <code>{esc(subject)}</code></p>'
            f"</details>{stop}</section>"
        )
    log = runtime.call(box, "shared", door="page")
    lines = log.get("lines", [])
    if lines:
        last = "\n".join(reversed(lines[-300:]))
        parts.append(
            '<section class="card"><p class="kind">What has left</p>'
            f"<h2>{len(lines)} line{'s' * (len(lines) != 1)}, the newest first</h2>"
            '<p class="soft">Each time a model was told anything, or a page left: '
            "when, to whom, and what, by file and line.</p>"
            f"<pre>{esc(last)}</pre></section>"
        )
    return shell(box, token, "/shared", parts)


def status_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """How things stand, in one look: the runtime's `status`, each part a
    card. It only shows; nothing on it seals, stops or changes anything."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "status", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    else:
        said = str(got.get("said", ""))
        parts.append(f'<section class="card">{esc(said[:1].upper() + said[1:])}.</section>')  # fmt: skip
    for g in got.get("groups", []):
        rows = "".join(
            f"<tr><th>{esc(r['where'])}</th><td>{esc(r['what'])}</td></tr>"
            for r in g["rows"]
        )
        parts.append(
            f'<section class="card"><p class="kind">{esc(g["name"])}</p>'
            f"<table>{rows}</table></section>"
        )
    return shell(box, token, "/status", parts)


def tools_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """Which groups of tools a model is offered: the runtime's `tools`, a
    card for each group with what it is for, the tools in it, whether it is
    on and why, and a button to switch it. The switch is the runtime's, kept
    beside the record; no key is needed, and the core has no button."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "tools", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    groups = got.get("families", [])
    offered = sum(len(g["tools"]) for g in groups if g["on"])
    if groups:
        parts.append(
            f'<section class="card">A model is offered {offered} tool'
            f"{'s' * (offered != 1)} now. Fewer is easier for it to keep track "
            "of, and each tool’s description is sent to it at the start of "
            "every session. A group you turn off is refused, not only left "
            "off its list. Your own door is not affected.</section>"
        )
    for g in groups:
        held = []
        for name in g["tools"]:
            actions = [a for a in runtime.TOOLS[name][1] if a]
            held.append(f"<code>{esc(name)}</code>"
                        + (f" ({esc(', '.join(actions))})" if actions else ""))  # fmt: skip
        switch = ""
        if g["family"] != "core":
            switch = '<div class="acts">' + button(
                token, "turn_off" if g["on"] else "turn_on", g["family"],
                "Turn this off" if g["on"] else "Turn this on", at="/tools",
            ) + "</div>"  # fmt: skip
        parts.append(
            f'<section class="card"><p class="kind">{"On" if g["on"] else "Off"}'
            f": {esc(g['why'])}</p><h2>{esc(g['family'])}</h2>"
            f"<p>{esc(g['what'][:1].upper() + g['what'][1:])}.</p>"
            f'<p class="soft">Tools: {", ".join(held)}</p>{switch}</section>'
        )
    return shell(box, token, "/tools", parts)


def hooks_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """Which hooks run around what the assistant does: the runtime's `hooks`,
    a card for each with what it is for, whether it runs and why, and a
    button to switch it. The switch is the runtime's, kept beside the
    record; no key is needed, and the guard of the key has no button."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "hooks", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    hooks = got.get("hooks", [])
    if hooks:
        n = sum(1 for h in hooks if h["on"])
        parts.append(
            f'<section class="card">{n} of {len(hooks)} hooks run now. Each one '
            "that runs writes on your record when it acts, so fewer means fewer "
            "rows; a hook turned off is a guard you no longer have. The guard of "
            "your key and record is always on.</section>"
        )
    for h in hooks:
        switch = ""
        if h["hook"] not in runtime.HOOKS_ALWAYS:
            switch = '<div class="acts">' + button(
                token, "hook_off" if h["on"] else "hook_on", h["hook"],
                "Turn this off" if h["on"] else "Turn this on", at="/hooks",
            ) + "</div>"  # fmt: skip
        parts.append(
            f'<section class="card"><p class="kind">{"On" if h["on"] else "Off"}'
            f": {esc(h['why'])}</p><h2>{esc(h['hook'])}</h2>"
            f"<p>{esc(h['what'][:1].upper() + h['what'][1:])}.</p>{switch}</section>"
        )
    return shell(box, token, "/hooks", parts)


def hide_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """What an assistant's shell never has: the runtime's `hide`, which is
    hide.txt beside the record. What is always gone, said once; a card for
    each path the person named, with a button to take it off; a box to add
    one. The list is the runtime's, and no key is needed."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "hide", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    runs = got.get("runs", [])
    parts.append(
        '<section class="card"><p class="kind">'
        + (f"In use: {esc(' and '.join(runs))} "
           f"{'is' if len(runs) == 1 else 'are'} on" if runs else
           "Not in use: hide-shell and kart-shell are both off")
        + "</p><p>Where one of them is on, a command your assistant’s shell runs "
        "never has your record, its key, or the runtime’s folder beside it. "
        "What else it should never have is yours to say here: a file or a "
        "folder, by its path. An empty folder stands where a folder was, and "
        "nothing readable where a file was.</p>"
        '<p class="soft">Hide what a command needs and it stops working: '
        "without <code>~/.ssh</code>, <code>git push</code> fails. Turn them on "
        'or off under <a href="/hooks">What runs around your assistant</a>.</p>'
        "</section>"
    )  # fmt: skip
    for h in got.get("hidden", []):
        parts.append(
            f'<section class="card"><p class="kind">{esc(h["there"][:1].upper() + h["there"][1:])}'
            f"</p><h2>{esc(h['path'])}</h2>"
            '<div class="acts">'
            + button(token, "hide_remove", h["path"], "Take this off the list", at="/hide")
            + "</div></section>"
        )  # fmt: skip
    parts.append(
        '<section class="card"><h2>Add a file or a folder</h2>'
        '<form method="post" action="/act">'
        f'<input type="hidden" name="k" value="{esc(token)}">'
        '<input type="hidden" name="act" value="hide_add">'
        '<input type="hidden" name="at" value="/hide">'
        "<p><label>Its path (<code>~</code> is your home) "
        '<input type="text" name="subject" size="40" required '
        'autocomplete="off" spellcheck="false"></label></p>'
        '<button class="hide_add" type="submit">Never in my assistant’s shell</button>'
        "</form></section>"
    )
    return shell(box, token, "/hide", parts)


def promises_page(box: Path, token: str, note: tuple[str, str] = ("", "")) -> str:
    """What a model can never do, from the code itself: the runtime's
    `promises`, each part a card. It only shows; nothing on it changes anything."""
    parts = []
    if note[0]:
        parts.append(f'<section class="card note {esc(note[1])}">{esc(note[0])}</section>')  # fmt: skip
    got = runtime.call(box, "promises", door="page")
    if got.get("state") == "refused":
        say = " ".join(x for x in (got.get("say"), got.get("next")) if x)
        parts.append(f'<section class="card note refused">{esc(say)}</section>')
    else:
        said = str(got.get("said", ""))
        parts.append(f'<section class="card">{esc(said[:1].upper() + said[1:])}.</section>')  # fmt: skip
    for g in got.get("groups", []):
        rows = "".join(
            f"<tr><th>{esc(r['where'])}</th><td>{esc(r['what'])}</td></tr>"
            for r in g["rows"]
        )
        parts.append(
            f'<section class="card"><p class="kind">{esc(g["name"])}</p>'
            f"<table>{rows}</table></section>"
        )
    return shell(box, token, "/promises", parts)


def handler(box: Path, secret: str):
    """The page's requests, each held to the table at the top of this file
    before anything is read or done."""

    class Page(http.server.BaseHTTPRequestHandler):
        server_version = "seal-page"
        note = ("", "")  # what the last click did, shown once

        def log_message(self, *a):  # the link holds the secret: log nothing
            pass

        def say(self, code: int, body: str, kind: str = "text/html", extra=()):
            raw = body.encode()
            self.send_response(code)
            for k, v in (*HEADERS.items(), *extra):
                self.send_header(k, v)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def json(self, code: int, doc: dict):
            self.say(code, json.dumps(doc), "application/json")

        def wants_json(self) -> bool:
            """The page's own script asking: it says so, and gets the
            answer as data rather than being sent to a page."""
            return self.headers.get("X-Want") == "json"

        def no(self, why: str):
            self.say(403, f"403: {why}\n", "text/plain")

        def here(self) -> bool:
            port = self.server.server_address[1]
            return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")  # fmt: skip

        def knows(self) -> bool:
            jar = http.cookies.SimpleCookie()
            try:
                jar.load(self.headers.get("Cookie", ""))
            except http.cookies.CookieError:
                return False
            got = jar["seal"].value if "seal" in jar else ""
            return hmac.compare_digest(got.encode(), secret.encode())

        def do_GET(self):
            if not self.here():
                return self.no("this page answers only as this machine")
            url = urllib.parse.urlsplit(self.path)
            given = urllib.parse.parse_qs(url.query).get("k", [""])[0]
            if url.path == "/" and given:
                if not hmac.compare_digest(given.encode(), secret.encode()):
                    return self.no("that link is from another start of this page")
                cookie = f"seal={secret}; HttpOnly; SameSite=Strict; Path=/"
                return self.say(303, "", extra=(("Set-Cookie", cookie), ("Location", "/")))  # fmt: skip
            if not self.knows():
                return self.no("open the link this page printed when it started")
            if url.path == "/style.css":
                return self.say(200, CSS, "text/css")
            if url.path == "/app.js":
                return self.say(200, APP_JS, "text/javascript")
            if url.path == "/state":  # what the page's script looks at, to know
                return self.json(200, {"print": state_print(box)})  # to look again
            if url.path == "/ask":  # the person's own question, answered by code
                self.server.last = time.monotonic()
                asked = urllib.parse.parse_qs(url.query).get("q", [""])[0][:500]
                if self.wants_json():
                    got = runtime.call(box, "ask", asked, door="page")
                    return self.json(200, {"asked": asked,
                                           "html": answer_card(asked, got)})  # fmt: skip
                note, Page.note = Page.note, ("", "")
                return self.say(200, page(box, secret, note, asked))
            query = urllib.parse.parse_qs(url.query)
            if url.path == "/since":  # every listed box is read: asked apart
                self.server.last = time.monotonic()
                if self.wants_json():
                    return self.json(200, {"html": since_card(box, secret)})
                return self.say(
                    200, shell(box, secret, "/since", [since_card(box, secret)])
                )
            if url.path == "/coming":  # the reports read the whole folder: asked apart
                self.server.last = time.monotonic()
                if self.wants_json():
                    return self.json(200, {"html": coming_card(box)})
                return self.say(200, shell(box, secret, "/coming", [coming_card(box)]))
            if url.path == "/beside":  # one question, several places, by code
                self.server.last = time.monotonic()
                asked = query.get("q", [""])[0][:500]
                places = query.get("b", [])[: runtime.BESIDE_MOST + 1]
                got = runtime.call(box, "beside", {"question": asked, "boxes": places},
                                   door="page")  # fmt: skip
                card = beside_card(asked, places, got)
                if self.wants_json():
                    return self.json(200, {"html": card})
                return self.say(200, shell(box, secret, "/beside", [card]))
            if url.path == "/box":  # one of the person's boxes, with its parts
                self.server.last = time.monotonic()
                name = query.get("p", [""])[0]
                if not name:
                    return self.say(404, "404\n", "text/plain")
                return self.say(200, box_page(box, secret, name))
            if url.path == "/file":  # a passage's file, or one on the desk, opened here
                self.server.last = time.monotonic()
                note, Page.note = Page.note, ("", "")
                where = query.get("at", [""])[0][:1000]
                place = query.get("p", [""])[0][:200]
                desk = query.get("path", [""])[0][:2000]
                try:
                    line = int(query.get("line", ["1"])[0])
                except ValueError:
                    line = 1
                return self.say(
                    200, file_page(box, secret, where, place, note, desk, line)
                )
            if url.path == "/files":  # the person's own file browser
                self.server.last = time.monotonic()
                note, Page.note = Page.note, ("", "")
                d = query.get("d", ["~"])[0][:2000]
                return self.say(
                    200,
                    files_page(box, secret, d, query.get("h", [""])[0] == "1", note),
                )
            if url.path == "/desk":  # a thing on the desk, asked
                self.server.last = time.monotonic()
                asked = {"path": query.get("path", [""])[0][:2000],
                         "question": query.get("q", [""])[0][:500],
                         "model": query.get("m", [""])[0] == "1"}  # fmt: skip
                card = desk_answer(
                    asked, runtime.call(box, "desk_ask", asked, door="page")
                )
                if self.wants_json():
                    return self.json(200, {"html": card})
                return self.say(200, shell(box, secret, "/desk", [card]))
            if url.path in ("/project", "/shelf"):
                self.server.last = time.monotonic()
                folder = query.get("f", [""])[0]
                if not folder:
                    return self.say(404, "404\n", "text/plain")
                if url.path == "/shelf":
                    name = query.get("n", query.get("name", [""]))[0]
                    return self.say(200, shelf_page(box, secret, folder, name))
                note, Page.note = Page.note, ("", "")
                return self.say(200, project_page(box, secret, folder, note))
            if url.path not in PAGES:
                return self.say(404, "404\n", "text/plain")
            self.server.last = time.monotonic()
            if url.path == "/strip":  # one line; a note waits for the next page
                return self.say(200, strip(box))
            note, Page.note = Page.note, ("", "")
            show = {"/": page, "/shared": shared_page, "/status": status_page,
                    "/promises": promises_page, "/tools": tools_page,
                    "/hooks": hooks_page, "/hide": hide_page}  # fmt: skip
            self.say(200, show[url.path](box, secret, note))

        def do_POST(self):
            port = self.server.server_address[1]
            if not self.here():
                return self.no("this page answers only as this machine")
            if self.headers.get("Origin") not in (
                f"http://127.0.0.1:{port}", f"http://localhost:{port}"
            ):  # fmt: skip
                return self.no("that form isn't this page's")
            if not self.knows():
                return self.no("open the link this page printed when it started")
            try:
                size = int(self.headers.get("Content-Length", ""))
            except ValueError:
                size = -1
            most = FILE_MOST if self.path == "/file" else MOST
            if self.path not in ("/act", "/file") or not 0 <= size <= most:
                return self.no("that isn't one of this page's forms")
            form = urllib.parse.parse_qs(
                self.rfile.read(size).decode("utf-8", "replace")
            )
            one = {k: v[0] for k, v in form.items() if len(v) == 1}
            if not hmac.compare_digest(one.get("k", "").encode(), secret.encode()):
                return self.no("that form isn't this page's")
            act, subject = one.get("act", ""), one.get("subject", "")
            self.server.last = time.monotonic()
            if (
                self.path == "/file"
            ):  # the person's change to a file, saved on their click
                where, place, desk = (
                    one.get("where", ""),
                    one.get("p", ""),
                    one.get("desk", ""),
                )
                got = runtime.call(box, "source_save", {
                    "where": where, "box": place, "seen": one.get("seen", ""),
                    "desk": desk, "text": one.get("text", "")}, door="page")  # fmt: skip
                said = note_of(got)
                if self.wants_json():
                    return self.json(200, {"said": said[0], "refused": bool(said[1]),
                                           "seen": got.get("seen", "")})  # fmt: skip
                Page.note = said
                back = file_link(where, place, desk)
                return self.say(303, "", extra=(("Location", back),))
            if act == "quit":  # stops the page; touches nothing
                self.server.done = True
                return self.say(200, "Closed. Whatever you didn't seal still waits. "
                                "You can close this tab.\n", "text/plain")  # fmt: skip
            if (
                act == "task_add"
            ):  # the person's own, for this project: it waits on them
                folder = one.get("for", "")
                got = runtime.call(
                    box, "task", {"text": subject, "for": folder}, door="page"
                )
                if got.get("state") == "waiting":
                    got = {"state": "task_added"}
                said = note_of(got)
                if self.wants_json():
                    return self.json(200, {"said": said[0], "refused": bool(said[1])})
                Page.note = said
                return self.say(303, "", extra=(("Location", project_link(folder)),))
            if act == "decline" and one.get("sure") != "yes":
                said = ("Nothing was done: tick the box beside Decline to "
                        "say you mean it; a decline is final.", "refused")  # fmt: skip
            else:
                got = decide(box, act, subject)
                said = note_of(got)
                why = one.get("note", "").strip()
                if act == "decline" and got.get("state") == "declined" and why:
                    back = runtime.call(box, "send_back", {"seal": subject, "note": why},
                                        door="page")  # fmt: skip
                    said = (("Declined, with your key, and sent back with your note: "
                             "the assistant that proposed it is given it when it asks "
                             "what came back. It won't be offered again.", "")
                            if back.get("state") == "sent_back"
                            else (said[0] + " Your note wasn't sent: "
                                  + back.get("say", back.get("why", "")), "refused"))  # fmt: skip
            if self.wants_json():  # said in place, where it was clicked
                return self.json(200, {"said": said[0], "refused": bool(said[1])})
            Page.note = said
            at = one.get("at", "")
            if at.startswith("/project?f="):  # back to that project, its name made safe
                at = project_link(urllib.parse.unquote(at[len("/project?f=") :]))
            elif at.startswith("/files?"):  # back to that folder, its name made safe
                d = urllib.parse.parse_qs(at[len("/files?") :]).get("d", ["~"])[0]
                at = "/files?" + urllib.parse.urlencode({"d": d})
            elif at not in PAGES:
                at = "/"
            self.say(303, "", extra=(("Location", at),))

    return Page


def serve(box: Path, port: int = 0):
    """The server, bound to this machine only, and the link that opens it."""
    secret = secrets.token_urlsafe(32)
    server = http.server.HTTPServer(("127.0.0.1", port), handler(box, secret))
    server.done, server.last = False, time.monotonic()
    return server, f"http://127.0.0.1:{server.server_address[1]}/?k={secret}"


def run(server, idle: float = 0) -> str:
    """Answer until the person closes the page, or (with idle, in seconds)
    nobody has asked it anything for that long. Says which."""
    server.timeout = 0.5
    while not server.done:
        server.handle_request()
        if idle and time.monotonic() - server.last > idle:
            return "idle"
    return "closed"


NAME = "Seal page"


def desktop_arg(a: str) -> str:
    """One argument of a .desktop file's Exec line: quoted, its reserved
    characters escaped, then the escapes a desktop file's strings take."""
    a = re.sub(r'(["`$\\])', r"\\\1", a)
    return '"' + a.replace("\\", "\\\\").replace("%", "%%") + '"'


def launchers(box: Path, home: Path) -> dict[str, tuple[Path, str]]:
    """For each system, the file that starts this page with a double-click
    and where it goes. Each names this Python, this file, this Willow and
    this record by their whole paths, and stops itself after half an hour
    with nobody asking."""
    argv = [sys.executable or "python3", str(HERE / "seal_page.py"),
            "--box", str(box.resolve()), "--idle", "30"]  # fmt: skip
    willow = f"WILLOW={Path(runtime.WILLOW_SOURCE).resolve()}"
    return {
        "Darwin": (
            home / "Desktop" / f"{NAME}.command",
            f"#!/bin/sh\n{shlex.quote(willow)} exec {shlex.join(argv)}\n",
        ),
        "Windows": (
            home / "Desktop" / f"{NAME}.bat",
            f'@echo off\r\nset "{willow}"\r\n{subprocess.list2cmdline(argv)}\r\n',
        ),
        "Linux": (
            home / ".local/share/applications/model-context-provider-seal.desktop",
            "[Desktop Entry]\nType=Application\n"
            f"Name={NAME}\nComment=Read and seal what waits on you, on this "
            "machine only\nTerminal=false\nCategories=Utility;\n"
            f"Exec=env {' '.join(desktop_arg(a) for a in [willow, *argv])}\n",
        ),
    }


def launcher(box: Path, write: bool, home: Path, system: str) -> tuple[int, str]:
    """Print each system's launcher and where to save it; or, with write,
    save this machine's: never over a file that differs."""
    all_ = launchers(box, home)
    if not write:
        names = {"Darwin": "macOS"}
        return 0, "\n".join(
            f"{names.get(sysname, sysname)}: save as {to}"
            + ("; then in Terminal once: chmod +x on it" if sysname == "Darwin" else "")
            + f"\n\n{text}"
            for sysname, (to, text) in all_.items()
        )
    if system not in all_:
        return 2, f"There's no launcher for {system}; start the page from a terminal."
    to, text = all_[system]
    if to.exists():
        if to.read_bytes() == text.encode():
            return 0, f"Already there: {to}"
        return 2, (f"{to} is there already and differs, and it's never written "
                   "over. Move it away first, if you mean this one to win.")  # fmt: skip
    to.parent.mkdir(parents=True, exist_ok=True)
    with open(to, "xb") as f:
        f.write(text.encode())
    if system != "Windows":
        to.chmod(0o755)
    where = ("your applications menu, as “Seal page”" if system == "Linux"
             else "your Desktop")  # fmt: skip
    return 0, f"Saved {to}\nLook for it in {where}."


USAGE = (
    "usage: seal_page.py --box DIR [--port N] [--no-open] [--idle MINUTES]\n"
    "       seal_page.py launcher --box DIR [--write]"
)


def main(argv: list[str]) -> int:
    launch = argv[:1] == ["launcher"]
    opts, it = {"--port": "0", "--idle": "0"}, iter(argv[1:] if launch else argv)
    for a in it:
        if a in ("--box", "--port", "--idle"):
            opts[a] = next(it, "")
        elif a in ("--no-open", "--write"):
            opts[a] = "yes"
        else:
            opts["bad"] = a
    if (
        "bad" in opts
        or not opts.get("--box")
        or not opts["--port"].isdigit()
        or not opts["--idle"].isdigit()
        or ("--write" in opts) > launch
    ):
        print(USAGE, file=sys.stderr)
        return 2
    box = Path(opts["--box"]).resolve()
    if not (box / "kernel.json").is_file():
        print(f"There's no record at {box}. Name your record with --box.", file=sys.stderr)  # fmt: skip
        return 2
    runtime.share_writes(box)  # run as a keyholder, it writes for both accounts
    if launch:
        code, said = launcher(box, "--write" in opts, Path.home(), platform.system())
        print(said, file=sys.stderr if code else sys.stdout)
        return code
    runtime.call(box, "lookups_start", door="page")  # your lookups, kept warm
    try:
        server, link = serve(box, int(opts["--port"]))
    except OSError as why:
        print(f"The page couldn't start: {why}. Try another --port.", file=sys.stderr)
        return 2
    print(f"Your seal page, on this machine only:\n\n  {link}\n\nCtrl-C stops it.", flush=True)  # fmt: skip
    if "--no-open" not in opts:
        webbrowser.open(link)
    runtime.page_here(box, server.server_address[1])
    try:
        why = run(server, int(opts["--idle"]) * 60)
        print("Stopped: " + ("nobody asked for a while." if why == "idle"
                             else "you closed the page.")
              + " Whatever you didn't seal still waits.")  # fmt: skip
    except KeyboardInterrupt:
        print("\nStopped. Whatever you didn't seal still waits.")
    finally:
        runtime.page_gone(box)
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
