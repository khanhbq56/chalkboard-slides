<div align="center">

<img src="docs/media/demo.gif" width="800" alt="The showcase deck in motion. Slide 1: one flow of retrieval-augmented generation transforms itself through four stages, Naive, Advanced, Modular and Agentic; the parts that stay move to their new place and the next stage adds its own. Slide 2: a chart of latency and price on the System One ecosystem of 2026 widens its scale from milliseconds and cents to seconds and dollars, and twelve LLMs of seven providers appear beside ten System One models. Each step is one key press.">

# chalkboard-slides

**An agent skill that builds hand-drawn, chalkboard-style slide decks in one HTML file:
diagrams that draw themselves, one key press per beat.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-5CC8FF?labelColor=0A0D14)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-F5C451?labelColor=0A0D14)](LICENSE)
[![CI](https://github.com/khanhbq56/chalkboard-slides/actions/workflows/ci.yml/badge.svg)](https://github.com/khanhbq56/chalkboard-slides/actions/workflows/ci.yml)
[![skills.sh](https://skills.sh/b/khanhbq56/chalkboard-slides)](https://skills.sh/khanhbq56/chalkboard-slides)

[Install](#install) · [Use it](#use-it) · [How it works](#how-it-works) · [Design rules](#design-rules) ·
[Checks](#checks) · [Examples](#examples) · [Contributing](CONTRIBUTING.md)

</div>

## What it makes

A deck to present live from a browser: a dark board, strokes that wobble like chalk, handwriting
for names and monospace for code. Each key press adds one idea, and the new strokes draw
themselves. The whole talk is one HTML file with no build step and no server: double-click it.

The skill is more than the look. It carries a way of working that came out of many review rounds:

- the sources are read before the outline, and every number is checked where it comes from;
- you approve one row per slide before anything is built;
- rules say what may go on a slide: a picture, a title, at most one line at the bottom;
- two checkers walk the deck, so the result is verified rather than assumed.

## Install

The skill follows the [Agent Skills](https://agentskills.io/specification) specification: a folder
with a `SKILL.md`. The repository is that folder.

```bash
# Any agent that the skills CLI knows: Claude Code, Codex, Cursor, Copilot and more
npx skills add khanhbq56/chalkboard-slides

# Codex, ZCode and every agent that reads ~/.agents/skills
git clone https://github.com/khanhbq56/chalkboard-slides.git ~/.agents/skills/chalkboard-slides

# Claude Code, without a plugin
git clone https://github.com/khanhbq56/chalkboard-slides.git ~/.claude/skills/chalkboard-slides
```

Claude Code can also install it as a plugin, which follows the commits of `main`:

```
/plugin marketplace add khanhbq56/chalkboard-slides
/plugin install chalkboard-slides@chalkboard-slides
```

On Windows, the same clone in PowerShell is
`git clone https://github.com/khanhbq56/chalkboard-slides.git "$HOME/.agents/skills/chalkboard-slides"`.
Without git, use **Code → Download ZIP** and copy the folder next to your other skills.

To present a deck you need only a browser. The checks need Python 3.8 or later, and the walk in a
headless browser also needs [Playwright](https://playwright.python.org/):
`pip install playwright && python -m playwright install chromium`.

## Use it

Ask in your own words. The skill wakes up on "slides", "a deck", "bộ slide", "làm slide", "kiểu
chalkboard", "kiểu blackboard", "vẽ tay", or on a talk to present from the browser, and it writes
the deck in the language you asked in:

```
Build a deck in the chalkboard style about <topic>, 15 minutes, for a team of backend engineers.
  Here is my material: …

Add a slide after slide 5 of deck.html that shows …

Check deck.html and show me a picture of every beat.

Write the speaking script for deck.html.
```

It stops after the outline and waits for your approval. The script of the talk is written only
when you ask for it.

| While presenting | |
|---|---|
| `→` `↓` `Page Down` `Space` | the next beat |
| `←` `↑` `Page Up` | the previous beat |
| `Shift` + `→` or `←` | the next or the previous slide, with every beat shown |
| `Home` `End` | the first slide; the last slide with every beat shown |
| `#slide-N` in the address bar | opens slide N at its first beat (`#slide-N-all`: every beat shown) |
| Print | every slide in its final state |

## How it works

| Step | What the agent does |
|---|---|
| 1. Research | Reads the primary sources and finishes a table of them (figure, who measured it, URL, the sentence on the page, the date) before the outline. A figure inside an image is read from the image. |
| 2. Outline | One row per slide: title as a question, what the slide establishes, the picture, what each press adds, the bottom line, the sources. Then it waits for you. |
| 3. Build | Copies `assets/template.html`, takes the nearest sample slide for each slide of the outline, and draws only with the library of the template. |
| 4. Verify | Runs the static check, walks the deck forward and backward, looks at a picture of every beat, and checks every number against the table of sources. |
| 5. Deliver | Hands over one file, with a saved copy of the previous version for every round of edits. |
| 6. Script | On request only: a lead-in for each slide, what is said at each beat, the sentence that joins the next slide. |

The agent loads the skill in stages (the rules at the outline, the nearest sample slide for each
slide it builds), so a deck costs no more context than it needs. `SKILL.md` lists every file and
when it is read.

## Design rules

`references/design-rules.md` has all of them. The ones that shape a deck the most:

- A title asks the question the slide answers. It never states the finding or carries a count.
- Each slide answers the question raised by the one before: read in a row, the titles form a chain.
- A slide is a picture, a title and at most one line at the bottom. Text is for reading in three
  seconds; everything else is spoken.
- Two or three presses per slide, and a press adds one idea. Objects appear where they end up;
  arrows and labels come after.
- A flow that gains a part transforms in place: nothing moves once it is placed. A flow seen
  through its stages glides: the parts that stay move to their new place and the stage adds its
  own.
- One colour means one thing in the whole deck: gold is what the talk introduces, sage is the
  result, coral is a risk, amber is the input.
- A diagram is technically correct, with the standard names of its field.
- An attributed number names its source on the slide; one without a source is marked as an estimate.
- No instruction lines on a slide, and code only when the call itself is the topic.

## Checks

```bash
python -I scripts/check_deck.py deck.html                           # static, in a second
python scripts/walk_headless.py deck.html --texts slide_texts.txt --shots shots/
```

The static check reports slides, beats and presses, and catches a broken id, a jump to a slide
that does not exist, an external script, a wrong page counter and a JavaScript syntax error.

The walk presses to the end of the deck and back in a real browser. At every beat it looks for
text that overlaps other text or leaves the frame, a beat stuck half-faded, a picture that runs
into the bottom line, a bottom line that wrapped, a code box that scrolls, and any JavaScript
error. It writes the visible text of every beat and a picture of each, so the agent can look at
what it built. Both scripts exit with code 1 when something is wrong, which is also what
[CI](.github/workflows/ci.yml) runs on every push.

## Examples

Three decks, each passing both checks.

### The showcase: [`examples/showcase/`](examples/showcase/)

The two slides of the animation above, from a talk on retrieval-augmented generation and System
One models: 2 slides, 7 beats, 8 presses. The first follows RAG through four stages, Naive,
Advanced, Modular and Agentic, in one flow that transforms itself at each beat. The second plots
ten System One models and twelve LLMs of seven providers on latency and input price, then widens
the scale to set them side by side. [examples/README.md](examples/README.md) lists the sources and
the caveats.

### The sample deck: `assets/template.html`

The deck every new deck starts from; open it with a double-click. 7 slides, 15 beats, 21 presses,
on approving an expense claim: a title with a strip, cards and their limits, a flow that gains a
part on each beat, one picture per press, a chart with its source row, a schema with code, and a
wrap-up with five clickable stations. The samples are in English; the skill writes in the language
of the request.

### A deck built from one brief: [`examples/retry-backoff-jitter/`](examples/retry-backoff-jitter/)

Built by an agent from the skill in one unattended run, as a test of the skill: retry with
exponential backoff and jitter for a backend team. 6 slides, 11 beats, 16 presses. Every figure on
it was checked again on its source page.

| | |
|---|---|
| [![The showcase: one flow of retrieval-augmented generation at its fourth stage, an LLM agent with a tray of tools](docs/media/showcase-slide-01.webp)](docs/media/showcase-slide-01.webp) | [![The showcase: ten System One models against twelve LLMs of seven providers, on latency and input price](docs/media/showcase-slide-02.webp)](docs/media/showcase-slide-02.webp) |
| [![Slide 3 of the sample: a flow that gains a part on each beat](docs/media/slide-03.webp)](docs/media/slide-03.webp) | [![Slide 4 of the sample: a stage with one picture per press](docs/media/slide-04.webp)](docs/media/slide-04.webp) |
| [![Slide 5 of the sample: a chart with its source row](docs/media/slide-05.webp)](docs/media/slide-05.webp) | [![Slide 6 of the sample: a schema with code](docs/media/slide-06.webp)](docs/media/slide-06.webp) |

<details>
<summary>The other slides of the sample deck, two of the example, and the same style in Vietnamese</summary>

| | |
|---|---|
| [![Slide 1 of the sample: the title and a strip](docs/media/slide-01.webp)](docs/media/slide-01.webp) | [![Slide 2 of the sample: three cards with their limits](docs/media/slide-02.webp)](docs/media/slide-02.webp) |
| [![Slide 7 of the sample: a wrap-up with five stations](docs/media/slide-07.webp)](docs/media/slide-07.webp) | [![The example: three ways to retry and their limits](docs/media/example-slide-02.webp)](docs/media/example-slide-02.webp) |
| [![The example: the code and its parameters](docs/media/example-slide-04.webp)](docs/media/example-slide-04.webp) | [![The same style in Vietnamese: slide 3 of the sample as it was in version 1](docs/media/vietnamese-slide-03.webp)](docs/media/vietnamese-slide-03.webp) |

</details>

## Contributing

A rule here is only as good as the case behind it. If the skill built a slide that was wrong or
ugly, open an issue with the before and after: [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). The decks load Playpen Sans, Be Vietnam Pro and JetBrains Mono from Google Fonts
(SIL Open Font License); the fonts are not part of this repository.

## Acknowledgements

The format follows the [Agent Skills](https://agentskills.io/specification) specification, and
the structure of the skill its [best practices](https://agentskills.io/skill-creation/best-practices):
what the agent would not know, when to load which file, and a check after every step.
