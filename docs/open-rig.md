# A model on the person's own rig (designed 2026-11-21, not built)

**Where it stands.** The tunnel is written up in the README and setup's
refusal names it (2026-11-26); trying it end to end waits on the person's
step with the rig's host key. "My rig", sealed, is designed and not built.

Moved here from [OPEN.md](OPEN.md) on 2026-12-01, when that list was cut
down to what is open, and put in order under headings. The words are as
they were written, each with its date; it was one long page then, so
"above" and "below" may mean another section, or another of the pages
OPEN.md names.

## Why

**Why.** People run very large models on rigs of their own: a machine
with the GPUs in another room, reached over the home network, with the
person's laptop running the Provider. `on_this_machine()` takes only
`localhost` and loopback addresses, so a rig at `192.168.1.20` is refused
like a cloud server, though it is the person's own hardware.
[background.md](background.md) names "someone else's server" as not yet,
and not this third case. It counts more as hosted models get dearer: the
Grove's build order (the moat is context, the model last and smallest) is
the side of that bet this project is already on.

**What "only this machine" stood for.** Two questions, answered by one
address check:
- *Is this the model the person chose and tested?* Willow's cards answer
  this by what a model is, not where it runs.
- *Can anyone else read the page on its way?* The cards don't answer
  this; the path does.

## What Willow already has, and what it doesn't give

**What Willow already has.** Each is a card, used as it is:

| Card | What it gives a rig |
|---|---|
| `weights-card` | a card from the weights file's own header: architecture, quantization, context length, licence and SHA-256; run on the rig |
| `weights-pin` | on the rig, in front of its server (`weights_pin.py --card … && llama-server -m …`): weights that differ from their card never run |
| `model-card` | the model behind each suggestion named on the record: weights hash, where it runs, licence |
| `model-exam` | any model scored against the answers the person already sealed, before they trust it; it reaches the endpoint they configure |
| `model-drift` | frozen questions asked again now and then, flagging answers that change while the name and card stay the same: a model swapped on the rig |
| `model-shelf`, `model-fit`, `model-quantized` | what a machine has, whether a model fits, and the smallest quantization that still gets the box's own questions right |
| `openai-compatible` | an endpoint of the person's choosing, its card saying where it reaches |

**What none of them gives.** The laptop can't see the rig's weights:
`weights-pin` runs there, so the laptop has the rig's word for the hash,
not proof. And Ollama, llama.cpp and vLLM usually serve plain HTTP, so on
a shared network anyone else on it can read a sealed page as it passes,
and another box could take the rig's address.

## Today, with no code: a tunnel

**The way that works today, with no code: a tunnel.**

    ssh -N -L 11434:localhost:11434 me@rig

The Provider then asks `http://127.0.0.1:11434/v1`, which is loopback, so
it is allowed. The wire is encrypted, and SSH's host key says it is the
rig, once its fingerprint has been checked the first time (before that it
is the first answer's word). Owed for it: a paragraph in the README,
`set_up.py --model`'s refusal of an address off this machine saying "a
model on another machine of yours: tunnel it", and a try end to end.
**Done 2026-11-26: the paragraph and the refusal**, with the two holes
below closed in what they name (`ExitOnForwardFailure`, port 21434,
`StrictHostKeyChecking=yes`), held by `tests/test_setup.py`. **Still owed:
the try end to end.** Tried over a tunnel to this same machine, it stopped
at "Host key verification failed": the host key wasn't known, and taking it
on is the person's step (the fingerprint read off the rig), so it waits for
them at the keys.

**Two holes in the tunnel as written** (found 2026-11-21, by research and
the boxes):
- *Shadowing.* Anything already listening on that loopback port (a local
  Ollama on 11434 is the usual one) passes `on_this_machine`, and a
  tunnel that failed to bind says so only in the terminal that ran it:
  the page goes to the wrong server, which is still this machine. So the
  tunnel takes `-o ExitOnForwardFailure=yes` and a port nothing else uses
  (`-L 21434:localhost:11434`), and the check at each draft is the
  sealed weights hash against what the server says it serves (Ollama's
  `/api/show` names the blob by its SHA-256), not the address.
- *The host key.* `-o StrictHostKeyChecking=yes` with a known-hosts file
  of the rig's alone, its fingerprint read once off the rig's own screen;
  the fingerprint is what step 3 seals.

## The way to build: "my rig", sealed

**The way to build: "my rig", sealed.**
1. *On the rig:* `weights-card` writes the card, and `weights-pin` stands
   in front of the server.
2. *On the laptop:* the person runs `model-exam` against their own sealed
   answers, through the path in step 3.
3. *Named once, sealed:* the rig goes into `model.json` as a proposal
   through the kernel, like a session's grant, holding the card's SHA-256,
   the exam's score, and the path: an SSH tunnel with the rig's host-key
   fingerprint, or HTTPS with the rig's certificate pinned by its SHA-256.
   Python's standard library pins one cleanly: that certificate as the
   only trust anchor (`load_verify_locations`), or the peer certificate's
   SHA-256 compared after the handshake, which proves the rig holds its
   key. The seal names the certificate, not an address, so a Tailscale
   `100.64/10` or an IPv6 address needs no rule of its own. Plain HTTP off
   this machine stays refused, and so do redirects. A pinned certificate
   proves the rig to the laptop, not the laptop to the rig: the server
   takes an API key (`llama-server` and vLLM have `--api-key`) or mTLS,
   and Ollama, which has neither, stays behind the tunnel.
4. *Every draft:* the page goes only by that path; the sent log says "to
   your rig at …"; withholding is as it is now; the record names the model
   by `model-card`.
5. *Now and then:* `model-drift` asks its frozen questions; a changed
   answer stops the rig until the person looks, and looking is a seal.
   Temperature 0 is not deterministic (batch size, cache state, a runtime
   or driver update move it, and a seed does nothing at temperature 0), so
   each question is asked more than once at freezing, the rig's own noise
   measured, and only a change past it counts. The frozen file names the
   runtime and its version, the template and the context length
   (`num_ctx`), since an Ollama Modelfile changes all three over the same
   weights.

**What this proves, and what it doesn't.** The path keeps the page from
anyone else on the network and from a box that took the rig's address.
The hash and drift catch a swapped or changed model by accident. A rig
that lies is out of reach: it reports a hash it chose and answers a drift
question it recognises, and nothing proves the weights served at home
(confidential computing on a data-centre GPU attests the GPU, not the
weights, and no consumer card has it). That is the person's own machine;
saying so is the design.

A cloud address stays refused: the step to someone else's server is not
taken here. The Provider's own code is a check against the sealed rig
and the last drift result; every judgement in it is a Willow card's.

## Open in it, the owner's

**Open in it, the owner's:**
- Whether naming a rig is one seal or two (the rig, then each model on
  it).
- What "now and then" is for `model-drift`, and whether a missed check
  stops the rig or only says so.
- Whether `model-exam`'s score has a floor below which a rig isn't
  offered, or only shows.
- Whether the tunnel is set up by the person, as today, or by
  `set_up.py`, which would then be running `ssh`.
- Whether the Grove's D10 (no Tailscale Funnel or cloudflared,
  `one-box/README.md:223`) covers a private tailnet, which isn't public
  ingress; until then the tunnel and a pinned certificate are the paths.
- ~~Willow's `openai-compatible`, `model-exam` and `model-drift` cards say
  temperature 0 with a fixed seed says the same thing twice. Not always:
  theirs to correct.~~ **Context (2026-11-26, from the boxes):** corrected in Willow's
  `bfb6714f` ("temperature 0 and a seed aren't the same answer every
  time"): `model-drift/README.md:62` and `openai-compatible/README.md:36`
  say so, and `model-exam` names the settings without the claim. For the
  rig's noise, Willow's `same-way` (0.1.1) already asks a model each
  question three times and counts how often its answer flips.
