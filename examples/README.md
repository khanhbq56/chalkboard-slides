# Examples

Two decks show what the skill builds. Both pass its checks.

## The sample deck: `assets/template.html`

Seven slides on approving an expense claim: a title with a strip, three cards with their limits, a
flow that gains a part on each beat, a stage with one picture per press, a chart with its source
row, a schema with code, and a wrap-up with five clickable stations. Open it with a double-click;
it is also the file every new deck starts from.

| Check | Result on 2026-12-16 |
|---|---|
| `scripts/check_deck.py` | 7 slides, 15 beats, 21 presses, no problem |
| `scripts/walk_headless.py` | 22 checks forward, 21 backward, no problem |

## A deck built from one brief: `retry-backoff-jitter/`

`retry-backoff-jitter-slides.html` was built by an agent from the skill in one unattended run, as a
test of the skill: six slides, 11 beats, 16 presses, on retry with exponential backoff and jitter
for a backend team. It was built in Vietnamese and rewritten in English for version 1.1.0, with
the same figures and the same layout. `slide_texts.txt` holds the visible text of every beat, which
`scripts/check_script.py` takes as its input.

| Check | Result on 2026-12-16 |
|---|---|
| `scripts/check_deck.py` | 6 slides, 11 beats, 16 presses, no problem |
| `scripts/walk_headless.py` | 17 checks forward, 16 backward, no problem |

Every figure on it was checked again on its source page:

| On the slide | Source | The sentence on the page |
|---|---|---|
| 5 layers × 3 tries: load × 243 | [AWS Builders' Library, 2019](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | "a five-deep stack of service calls … three retries at each layer … the load on the database will increase 243x" |
| full jitter cut the call count by more than half, with 100 contending clients | [AWS Architecture Blog, 2015](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) | "In the case with 100 contending clients, we've reduced our call count by more than half." |
| `sleep = min(cap, base * 2 ** attempt)` and the two variants | the same post, its figures | the three formulas are copied from the figures of the post |
| call again at most 3 times | [Google SRE book, Handling Overload](https://sre.google/sre-book/handling-overload/) | "First, we implement a per-request retry budget of up to three attempts." |

The sequence 100, 200, 400, 800 ms and the parameters in the code are marked on the slides as
illustrations.

## Send one in

A deck built with the skill is welcome here: see [CONTRIBUTING.md](../CONTRIBUTING.md).
