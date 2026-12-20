# Slide patterns

Every pattern names the deck that shows it: a sample slide of `assets/template.html`, or
`examples/showcase/` for section 8. To build a slide, copy the `<section>` and the JS block of the
slide that shows it, then change the content; delete the sample slides you do not use (both the
`<section>` and the JS block) and renumber what is left.
`references/design-rules.md` says what may go on a slide; this file says how to build it.

A deck of this style usually has two to three presses per slide. A slide whose picture is simple
takes one beat.

## 1. Title and a strip — sample slide 01

**Use for:** the first slide. The title (66 px) with one phrase in gold, and under it the plain flow
of the topic: what happens today, drawn as one row of icon nodes joined by arrows.

**Build:** `<section class="slide s-title">`; one `<svg viewBox="0 0 1152 300">`; nodes on one lane
(`drawDocCard`, `drawFunnel`, `drawBarStack`, `drawNeuralBox`, …), each with `cap()` under it,
joined by `sArrow`; the first node amber, the last one sage with a `drawCheck`. No beats: draw into
`grp(svg, 0)`.

**Rules:** the title is the name of the talk, short enough to stay on one line at 66 px (about 30
characters); the first question of the talk is asked by slide 2. The strip shows the situation before
the talk's idea, never the solution. It must be technically correct: these are the standard steps of
the topic.

## 2. Cards: the existing options and their walls — sample slide 02

**Use for:** the slide before a new option is introduced: the need, then what exists and where each
existing way fails.

**Beats:** (1) the cards, one after another: `dg(svg, 1, …)` with one `sg` per card, each card a
`sRect` frame, an icon (`icon.*` scaled 1.6) and a name; (2) the limits: coral `✕` lines under each
card, one `sg` per card; (3) the punch line with the conclusion.

**Rules:** the same number of limits per card, phrased in the same grammatical shape; the title asks
a question; the punch is where the judgement comes, not the title.

## 3. A flow that gains a part on each beat — sample slide 03

**Use for:** showing what a pipeline lacks and where a new step goes, without leaving the picture.

**Beats:**
1. The plain flow on one lane: icon nodes and boxes (`sRect` + `mono-lbl` text), joined by arrows,
   one `sg` per arrow-plus-node so the eye follows it left to right. Draw the arrow at the joint
   where the new step will go at its full length.
2. A gold `ring()` lands on that arrow; a `callout()` above it carries the narrow question it asks;
   its name goes at the upper right of the ring.
3. The exits of the ring: one line down from the ring, a horizontal line under the lane, two
   arrows down to two `chip()` cards: the condition and what the code then does.

The punch line changes on every beat (`data-xgroup`).

**Rules:** every part of an earlier beat stays in place; the exits go under the lane so no line
crosses another; a chip names one condition and one action. Number rings in reading order (1, 2, …)
and keep those numbers on the stage slide and on the wrap-up.

## 4. One picture per press (stage) — sample slide 04

**Use for:** a part of the talk with several zoom-ins on one flow: each step of a pipeline, each
route of a system. The last picture is the overview.

**Build:** one picture per beat with `stage(svg, k, function (s) { dg(s, k, …); })`; the overview is
`stage(svg, K, …, true)`. The engine shows the latest picture that has started.

**Header miniature:** in a `.row-head`, `<svg class="head-mini" viewBox="0 0 400 74" data-step="1">`
holding the same flow without labels (height about 30 px on a lane at y = 40). The steps the slide
zooms into are soft rings: `ring(mini, x, 40, 11, '1', C.gold, rng, { soft: true }).setAttribute('data-lit', '1 3')`
(lit from beat 1 to beat 3). Only the lit rings show their number.

**Rules:** the miniature arrives with the first picture, never alone at beat 0. All pictures share
one composition (source on the left, the part under talk at the same x, the exits on the right), so
the eye does not have to search. Two to five pictures per slide. In print only the overview stays.

## 5. A chart: the evidence — sample slide 05

**Use for:** a measured result. One chart per press, at full width.

**Beats:** (1) the axis with both end labels and its unit, in one `sg`, then the ticks; (2) the bars:
before and after as one comparison, each bar a `bar()` with its name at the left and its value at
the end; the legend in the title row arrives with them; (3) the delta on a `dashed()` guide dropped
from the end of the shorter bar, then the punch line.

**Rules:** the picture states the unit of the number (the unit at the end of the axis, the same unit
on every value); the delta is said in that unit; the punch line repeats the same numbers. Real data
gets a source row at the bottom edge (`.links`, the slide has class `has-links`); an estimate gets a
row that says so. Several charts never share one slide as a grid.

## 6. The schema, with code — sample slide 06

**Use for:** only when the call or the schema itself is the topic. Never on a concept slide or a
case-study slide.

**Build:** `.two-col` with two `.plug-col` (`data-step="1"` and `"2"`), each a `.plug-sketch-sm`
(the input, the numbered ring, the output) above a `.code-box`. Tabs: `.code-tabs` with
`<button class="stab" data-tab="sdk">` and the matching `<pre class="code-pre" id="code-sdk">`.

**Rules:** the two samples keep the same shape (same call, same keys in the same order). The sketch
above a box names the input and the output with the same values as the code. A box holds about 19
lines of 72 characters; the JSON of one sample must agree with its code (a confidence and its
probabilities are one example of numbers that must agree).

## 7. The wrap-up as a picture row — sample slide 07

**Use for:** the last slide. One station per part of the talk, each a way back into that part.

**Build:** one `sArrow` across the slide (y = 264 in a `viewBox="0 0 1152 545"`). Stations alternate
above (`TOP_Y = 54`) and below (`BOT_Y = 294`) the axis. The sample lays the row out from the number
of stations: add or remove an entry in the `ST` array (it ends with a trailing comma, so a new
station is one more line) and the spacing, the frame width and the scale of the miniatures follow.
Up to five stations keep frames 332 wide; six and seven get narrower frames, in which the
miniatures shrink. Frames on the same side of the axis sit two steps apart, which is why they never
touch. Each station, in one `sg`: the part label (`PART n`, mono, dim); the name (`hand-num`,
18.5 px); a `sRect` frame inside a `<g class="frame">`; a small picture of that part; a stem to the
axis; a numbered node (`sCircle` r 15) on the axis; and a transparent `<path class="hit"
data-goto="N">` over the name, the frame and the node. The station group has class `link`, which
turns its frame chalk on hover. One beat: the axis, then the stations one after another
(`--cs-d: 0.14s`).

**Rules:** station names are short nouns; no caption lines and no conclusion strip. The picture in a
frame is that part's own diagram in miniature, with the same ring numbers. `data-goto` opens the
first slide of the part with every beat revealed. More than seven stations make the miniatures too
small to read: group the parts instead.

## 8. A flow that changes with its stages, a chart that changes scale — `examples/showcase/`

**Use for:** one system seen through its stages over time (the parts that stay move to their new
place, and the next stage adds its own), and a comparison whose scale changes (a field of points
on a scale of milliseconds and cents, then the same field on a scale of seconds and dollars). The
sample deck does not show it; the showcase deck does, and `docs/media/demo.gif` is recorded from it.

**Build:** both slides keep their state in a table and run it from the hook of the engine,
`svg.__apply = function (step, instant)`.

- A flow that transforms itself (slide 01): every node is a `<g>` drawn once with the library, with
  its name below it, and a table gives each node its `[x, y, scale]` for every beat. The hook
  starts a tween of about 0.7 s over a list of `from → to` per node: a node that stays glides to
  its new place, a node new at this stage grows in from 0.55 of its scale with a small overshoot,
  and a node that leaves fades out. The tween reads its progress from an `Animation` (`svg.animate({
  opacity: [1, 1] }, { duration })`) on its own `requestAnimationFrame` loop, so that `finish()`
  (the walk, print) and `pause()` / `currentTime` (a recorder) carry the tween along with the
  strokes. Every arrow is a `<g>` with two strokes and two head strokes, redrawn on every frame
  from the current places of the two nodes it joins; a name beside an arrow is placed from the
  middle of the line. Colour says what is new: a node added at this stage is chalk, an earlier one
  gray, the LLM sky, the query amber, the answer sage at every beat. A diagram that belongs to one
  beat only (the overlay of beat 3, the tray of tools of beat 4) is a group the hook shows and
  hides with a class; the tray of the last beat is a `[data-step]` group, so that the engine
  counts the last beat.
- A chart that changes scale (slide 02): the axes are drawn once. The near scale is a plain
  group with its grid, its ticks and its axis names: the ten points of the System One cluster sit
  in the `[data-step]` groups of the beats they arrive at, the hook moves them to their far-scale
  place with a CSS transition on `transform`, and a class on the `<svg>` fades the near grid and
  their names out. The far scale — its grid, its ticks, the LLM points and the footnotes — is one
  `grp(svg, 3)`, shown on the last beat. The bottom line changes with the beat: the hook swaps the
  pill and the text of the punch line, and a CSS animation brings them in again.

**Rules:** at rest every text is fully opaque or fully invisible, and every `[data-step]` group
that is shown is fully shown, or the walk reports it. Everything a picture draws must be complete
when the animations finish: check every beat after `finish()`, and look at frames in between, where
two scales cross-fade. Four beats fit a slide only when each one is a whole stage.

## Variants the sample does not show

Starting points for kinds of slide the sample leaves out. None of them has been built and checked
with this template yet: budget a look at every beat, and apply the rules above.

- **2 × 2 matrix** (placing the talk's option as a fourth card): four `sRect` cards in a grid.
  Beats: the two axes with both end labels, in one press; the three existing options one by one;
  the gold card last.
- **Several charts, one per press** (a benchmark): the stage pattern without a miniature, each
  chart at full width, plus a header row of short result lines, one per chart, each arriving with
  its chart. Current models from several providers, never a live leaderboard rank.
- **A map that zooms out:** beat 1 the few things under talk, beat 2 the lines between them, beat 3
  the wider field drawn smaller and dimmer around them.
- **A limitation slide:** the list under the plain word `Limitations:` (never a coined label), and a
  closing card that says when the thing should be used.
