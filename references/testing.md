# Testing a deck

A deck is done when all of the steps below have run on the final file. Do them in this order: each
one catches what the previous one cannot.

Do not wait for the end to start: after each slide is drawn, open it (`walk.open(tab, url, "#slide-N")`),
press up to its last beat (`walk.press`) and read `walk.state(tab)` at every beat, then fix that
slide before drawing the next. The whole-deck walk at the end is for what slipped through.

## 1. Static check (no browser)

```bash
python -I scripts/check_deck.py path/to/deck.html
```

It prints a table of slides with their beats and the number of presses, and reports: a `data-num`
out of order, a section other than the first marked `active`, a duplicate or missing id, a hook the
engine never calls, a jump target outside the deck, banner comments that disagree with the slides, a
wrong static page counter, an external script or stylesheet, a media element, and a JS syntax error
(needs Node.js). Exit code 1 means a PROBLEM; a NOTE is something to look at once.

The file keeps LF line endings: the checker reports a CR as a problem. A script that writes the deck
opens it with `newline='\n'`.

If the `vietnamese-tech-writing` skill is installed (MIT, `github.com/trussary/vietnamese-language-skill`)
and the copy is Vietnamese, also run its validator and read its summary line (its exit code is 0 for
warnings too). `<skills>` is where the agent keeps personal skills (`~/.agents/skills`,
`~/.claude/skills`):

```bash
python -I -X utf8 <skills>/vietnamese-tech-writing/scripts/validate_copy.py <deck>.html --register eng-impersonal
```

The copy rules that validator checks are the Vietnamese ones in `design-rules.md`, section 8.

## 2. Walk the whole deck in the browser

`scripts/deck_check.js` presses its way to the end of the deck and back, and at every beat looks
for: text that overlaps other text, text outside the 1280 × 720 frame, a beat stuck half-faded, a
picture that runs into the bottom line, a bottom line that wrapped to two lines, a block that
overflows the slide, a code box that scrolls, a stage slide with no picture on screen, a jump
target that does not exist, and any JS error.

By hand: open the deck, paste the whole file into the DevTools Console, then `await __deckCheck.run()`.

The result to require: `RESULT: OK`, with `N slides`, `presses + 1` checks forward (one per beat
plus one per slide at beat 0) and `presses` checks backward. With `{ texts: true }` the report also
carries the visible text of every beat, in reading order.

### Without a browser tool: headless

`scripts/walk_headless.py` runs the same checker in headless Chromium, so any agent that can run
Python can do the walk, keep its text dump and look at a picture of every beat:

```bash
pip install playwright && python -m playwright install chromium     # once per machine
python scripts/walk_headless.py deck.html --texts slide_texts.txt --shots shots/
```

It prints the checker's report and exits with code 1 on a problem. `--shots` writes
`shots/slide-NN_beat-k.png` for every beat on the way forward, at twice the size for legibility
(`--last` keeps only the last beat of each slide): look at each picture that changed. The report
carries the copy of the deck, so the terminal has to show UTF-8.

With another browser tool (an MCP server that drives a browser, for example) do the same by hand:
open the deck, evaluate the content of `scripts/deck_check.js`, start `__deckCheck.run()` without
waiting for it inside the same call, then read `window.__deckCheck.state()` or the report.

### Driving it from the agent (ZCode in-app browser)

The in-app browser cannot open `file:` URLs, so serve the folder on any free port (18428 below;
take another one if it is taken, in the command and in the examples):

```bash
python -I -m http.server 18428 --bind 127.0.0.1 --directory "<folder of the deck>"
```

`scripts/browser_walk.mjs` does the rest: it opens the deck with a fresh marker, injects the
checker (which is gone after every reload), starts the walk without waiting for it, and collects
the report. In a node_repl call, after the control-browser bootstrap and with `tab` bound to the tab
(the id comes from `browser.tabs.list()`):

```js
const { pathToFileURL } = await import("node:url");
const walk = await import(pathToFileURL("<skill>/scripts/browser_walk.mjs").href);

await walk.open(tab, "http://127.0.0.1:18428/deck.html");     // a third argument "#slide-N-all" opens a slide at its last beat
await walk.start(tab);
let report = null;
for (let i = 0; i < 3 && !report; i++) report = await walk.collect(tab, 30000);   // null while the walk runs
// report = { slides, forward, backward, ok, problems, minor } or { error }
const text = await walk.textLines(tab, 0, 40);                  // the text dump, 40 lines at a time
```

Write the text dump to `slide_texts.txt`: it is the input of step 5 and of `check_script.py`.
For one beat at a time: `walk.open(tab, url, "#slide-3")`, `walk.press(tab, 2)`,
`walk.shot(tab, (png) => nodeRepl.emitImage(png))` and `walk.state(tab)`. For clicks:
`walk.elementAt(tab, x, y)` says what a click at that point would hit; `walk.click(tab, selector)`
dispatches a click on an element. To move to slide n during a test: `walk.go(tab, n)`
(`window.Deck.go(index, revealAll)`, index from 0). Do not navigate by setting `location.hash` by
hand: the engine rewrites the hash after every step, and the browser's own `hashchange` then arrives
later and repeats the navigation at beat 0.

`<skill>` is the folder of this skill, the folder that holds the `SKILL.md` you are reading.

### Reading the report

| Code | Meaning |
|---|---|
| `POSITION` | after a key press the deck is not where it was expected: the beats of a slide are not 1..k |
| `OUT` | a text leaves the 1280 × 720 frame |
| `OPAQUE` | a visible text is half transparent |
| `a × b (wxh)` | two texts overlap by more than 5 × 5 px |
| `PUNCH_H` | the bottom line wrapped (taller than 50 px): shorten it |
| `SVG_OVER_PUNCH`, `BLOCK_OUT` | the picture or a block runs past its place: lower the `viewBox` height or move things up |
| `CODE_OVERFLOW_H`, `CODE_OVERFLOW_W` | a code box scrolls: fewer lines, or shorter ones |
| `STAGE_NONE` | a stage slide has no picture on screen |
| `GOTO_BAD` | a `data-goto` points outside the deck |
| `STEP_STUCK` | a beat that is on (`shown`) is still transparent |
| `JS ERROR` | an exception since the checker was pasted |

`minor` lists pairs of texts closer than 5 px. Look at each one by eye.

## 3. Screenshots of every beat that changed

Numbers cannot tell whether a picture looks right. For each slide: open `#slide-N`, press with
`__deckCheck.key('ArrowRight')` (wait 800 ms after each), call `__deckCheck.finish()`, wait three or
four seconds, then look at a screenshot. `#slide-N-all` opens a slide at its last beat directly.
From the agent, `walk.open`, `walk.press` and `walk.shot` do the same, and `walk_headless.py
--shots DIR --last` takes one picture of every slide without a browser tool.

Look for: a label touching a line, two things that read as one group, a picture that sits high or
low in its space, a ring whose name has no room, a beat that adds too much or too little.

## 4. Things a walk does not press

- **Keyboard edges:** `End` and `Shift + →` on the last slide do nothing; `Home` and `Shift + ←` on
  the first slide do nothing; `←` at beat 0 goes to the previous slide at its last beat.
- **Clicks:** each `data-goto` lands on the right slide with every beat revealed. Check the hit
  area with `document.elementFromPoint(x, y)`: it must return the element that carries `data-goto`.
- **Tabs:** each `.stab` shows its own `.code-pre` and hides the others.
- **Links:** each `<a href>` in a `.links` row opens the page it names.
- **URL:** `#slide-N` and `#slide-N-all` open the right state after a fresh load.

## 5. Numbers

Take `slide_texts.txt`, pick out every number, and for each write the slide, the figure, the
source URL and the sentence on the source page that carries it, or the word *estimate*. Then check
that numbers which depend on each other agree across the slide: the sketch and the code under it,
the chart and its bottom line, a ratio and the two numbers it compares.

## 6. Print

Print shows every slide in its final state; a stage slide keeps only its overview. Real pagination
(a page per slide at 1280 × 720, nothing cut) can only be confirmed in the print preview of a
browser: ask for a look, or say in the report that it was not checked.

## 7. The speaking script (when one was asked for)

```bash
python -I scripts/check_script.py script.md slide_texts.txt
```

Titles and beats must match the deck (a PROBLEM otherwise). The share of spoken characters that
also appear on the slide should stay near zero; numbers that are spoken but not shown each need a
source. The duration is an estimate from the word count.

## What has not been verified with this template

Never claim one of these in a report. Say that it was not checked, or check it with the requester:

- print pagination on paper (the stylesheet prints every slide in its final state; the pagination
  was not looked at in a print preview);
- the motion on a real projector, and swipe on a touch screen (the engine has a handler for it);
- a deck offline (the fonts come from Google Fonts and fall back to local ones, and that fallback
  was not reviewed);
- the four kinds of slide that `references/patterns.md` describes without a sample.

## What the ZCode in-app browser does to a test

- A pane that is not in the foreground throttles timers (100 ms becomes about 1 s) and animations.
  The walk still works, only slower; wait for it instead of guessing.
- Screenshots right after a navigation or a key press can be all black or a stale mid-animation
  frame: call `__deckCheck.finish()`, wait, take one throwaway screenshot, then the real one. A
  screenshot can time out after 30 s: wait and take it once more, in a new call.
- `evaluate` has about three seconds and takes one expression: never await a long loop inside it,
  start the job and poll a `done` flag. An empty array kept in a page global can come back as
  `undefined`: poll the flag, read the data afterwards.
- Synthetic input may not reach a throttled page: use `__deckCheck.key()` and dispatch a
  `MouseEvent('click')` on the element; a locator `click()` can wait forever for stability.
- Read the layout only after the fonts have loaded and the entrance transition has ended
  (`__deckCheck.finish()` does both).
