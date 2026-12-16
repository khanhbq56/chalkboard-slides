<div align="center">

<img src="docs/media/demo.gif" alt="A slide of the sample deck: a flow draws itself, then a ring and a callout land on it, then two exits appear. Each step is one key press." width="800">

# chalkboard-slides

**An agent skill that builds hand-drawn, chalkboard-style slide decks in one HTML file:
diagrams that draw themselves, one key press per beat.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-5CC8FF?labelColor=0A0D14)](https://agentskills.io/specification)
[![License: MIT](https://img.shields.io/badge/License-MIT-F5C451?labelColor=0A0D14)](LICENSE)
[![CI](https://github.com/khanhbq56/chalkboard-slides/actions/workflows/ci.yml/badge.svg)](https://github.com/khanhbq56/chalkboard-slides/actions/workflows/ci.yml)
[![skills.sh](https://skills.sh/b/khanhbq56/chalkboard-slides)](https://skills.sh/khanhbq56/chalkboard-slides)

[Install](#install) · [Use it](#use-it) · [How it works](#how-it-works) · [Design rules](#design-rules) ·
[Checks](#checks) · [Examples](examples/) · [Contributing](CONTRIBUTING.md)

</div>

## What it makes

A deck to present live from a browser: a dark board, strokes that wobble like chalk, handwriting
for names and monospace for code. Each press of a key adds one idea, and the new strokes draw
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
# Any agent, with the skills CLI: Claude Code, Codex, Cursor, Copilot and 75 more.
# It finds the agents on the machine; -g installs for every project of the user.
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

To present a deck you need only a browser. The check scripts need Python 3.8 or later; the walk in
a headless browser also needs [Playwright](https://playwright.python.org/):
`pip install playwright && python -m playwright install chromium`. An agent with a browser tool can
do the walk without it.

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

The agent loads the skill in stages, so a deck does not cost more context than it needs:

| File | When it is read | Size |
|---|---|---|
| `SKILL.md` | Its name and description at the start; its body when the skill is used | 143 lines |
| `references/design-rules.md`, `patterns.md` | At the outline, and again for each slide that is built | 200 and 138 lines |
| `references/library.md`, `testing.md` | While drawing; before the hand-over | 216 and 181 lines |
| `assets/template.html` | When building: the nearest sample slide, never the whole file | 7 slides |
| `scripts/` | Run, not read | 5 scripts |

## Design rules

`references/design-rules.md` has all of them. The ones that shape a deck the most:

- A title asks the question the slide answers. It never states the finding or carries a count.
- Each slide answers the question raised by the one before: read in a row, the titles form a chain.
- A slide is a picture, a title and at most one line at the bottom. Text is for reading in three
  seconds; everything else is spoken.
- Two or three presses per slide, and a press adds one idea. Objects appear where they end up;
  arrows and labels come after.
- An evolving flow is one drawing that transforms in place: nothing moves once it is placed.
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

## The sample deck

`assets/template.html` is the deck every new deck starts from. Open it with a double-click.
The samples are in English; the skill writes in the language of the request.

| | |
|---|---|
| [![Slide 2: three cards with their limits](docs/media/slide-02.webp)](docs/media/slide-02.webp) | [![Slide 4: a stage with a miniature in the title row](docs/media/slide-04.webp)](docs/media/slide-04.webp) |
| [![Slide 5: a chart with its source row](docs/media/slide-05.webp)](docs/media/slide-05.webp) | [![Slide 6: a schema with code](docs/media/slide-06.webp)](docs/media/slide-06.webp) |
| [![Slide 7: a wrap-up with five stations](docs/media/slide-07.webp)](docs/media/slide-07.webp) | [![A deck built from one brief: retry with jitter](docs/media/example-slide-04.webp)](docs/media/example-slide-04.webp) |

<details>
<summary>The other slides of the sample deck, of the example, and the same style in Vietnamese</summary>

| | |
|---|---|
| [![Slide 1: the title and a strip](docs/media/slide-01.webp)](docs/media/slide-01.webp) | [![Slide 3: a flow that gains a part](docs/media/slide-03.webp)](docs/media/slide-03.webp) |
| [![The example: three ways to retry and their limits](docs/media/example-slide-02.webp)](docs/media/example-slide-02.webp) | [![The same style in Vietnamese: slide 3 of the sample as it was in version 1](docs/media/vietnamese-slide-03.webp)](docs/media/vietnamese-slide-03.webp) |

</details>

## Examples

- **The sample deck**: 7 slides, 15 beats, 21 presses, on approving an expense claim.
- **[A deck built from one brief](examples/retry-backoff-jitter/)** in one unattended run: retry
  with exponential backoff and jitter, 6 slides, 11 beats. Every figure on it was checked again on
  its source page: [examples/README.md](examples/README.md) has the table.

## Tested with, and not yet

Built and checked on Windows 11 with Python 3.12, Node.js 22, Chromium through Playwright, and
the in-app browser of ZCode. The skill is documents, a template and scripts: any agent that can
read files and run shell commands can use it.

Not verified yet:

- print on paper (the stylesheet prints every slide in its final state; the pagination was not
  looked at in a print preview);
- the motion on a real projector, and swipe on a touch screen (the engine has a handler for it);
- a deck offline: the fonts come from Google Fonts and fall back to local ones, and that fallback
  was not reviewed;
- four kinds of slide that `references/patterns.md` describes without a sample: a 2 × 2 matrix,
  several charts one per press, a map that zooms out, and a slide of limitations.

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
