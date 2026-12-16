# Drawing library reference

The library sits inline in `assets/template.html`, in the block marked `DECK LIB`. Do not edit that
block or the `ENGINE` block: slides are drawn with the functions below, and the checkers assume them.
Coordinates are those of the slide's `<svg viewBox>`; (0,0) is its top-left corner and y grows downward.

## Anatomy of a slide

```html
<section class="slide" data-num="03">                      <!-- 01..NN in order, zero-padded -->
  <div>
    <div class="eyebrow">Part 2 · The flow</div>                  <!-- small mono line above the title -->
    <h2>What does the flow <span class="y">still need</span>?</h2>
  </div>
  <div class="svg-main">
    <svg id="s03" viewBox="0 0 1152 440" aria-label="what the picture shows, for a screen reader"></svg>
  </div>
  <div class="punch" data-step="1" data-xgroup> … </div>    <!-- optional bottom line -->
</section>
```

```js
// ---- SLIDE 03: what the slide establishes ----
(function () {
  const svg = document.getElementById('s03');
  if (!svg) return;                                 // a deleted slide must not break the script
  const rng = makeRng(303);                         // one seed per slide: the wobble never changes
  svg.style.setProperty('--cs-d', '0.08s');         // gap between the parts of one beat (default 0.12s)
  // … draw with the functions below
})();
```

The slide number appears in four places that must agree (the static checker compares them):
`data-num`, the `<svg id="sNN">`, the HTML banner comment `SLIDE NN — …` and the JS banner
`// ---- SLIDE NN: …`. The static page counter `#pagerNum` holds `01 / NN`.

## Beats

| Call | Result |
|---|---|
| `dg(parent, step, drawFn)` | One press: a `<g data-step="step" class="cs-draw">` whose strokes draw themselves when the beat is shown. `step = 0` draws a static group with no beat. |
| `sg(parent, drawFn)` | One part of a beat. Parts appear one after another, in the order they are created. Call it only inside the `drawFn` of a `dg`. |
| `stage(parent, step, drawFn, all)` | One picture of a stage slide (it replaces the previous picture). `all = true` marks the overview that print keeps. |
| `grp(parent, step, attrs)` | A bare `<g>`, with `data-step` when `step > 0`: it fades in as a whole, no self-drawing. |
| `el(tag, attrs, parent)` | Any SVG element. |

Inside one `dg`, group with `sg` what should arrive together (a box and its arrow, a label pair).
The picture of a beat should take about one second: five to eight parts at `--cs-d: 0.08s`.

Classes the engine understands (set them yourself only when you do not use the calls above):

- `data-step="k"` on any element: revealed at beat k and it stays.
- `class="stage"` + `data-step`: the latest picture that has started is the one on screen (`.stage-on`).
- `data-xgroup` on a container, `data-x="k"` on its children: only the child with the largest `k` not above the beat is shown (`.x-on`). Used for a bottom line that changes on every beat.
- `data-lit="1-2 7"` on a `.ring`: the ring gets `.lit` while the beat is inside one of the ranges.
- `data-goto="N"` on any element: a click opens slide N with every beat revealed.
- `data-hook` on an HTML element, or an `<svg>`: the engine calls `el.__apply(step, instant)` on every beat. Use it for something the generic rules cannot express; keep everything else declarative.

## Strokes

Every stroke is two slightly bowed quadratic curves with a little jitter, so it looks drawn by hand.
All of them take `rng` and return nothing; they append to `parent`.

| Call | Draws |
|---|---|
| `sLine(parent, x1, y1, x2, y2, color, sw, rng, passes)` | A line. `sw` 1.5–2.2. `passes = 1` for short strokes (ticks, arrow heads). |
| `sRect(parent, x, y, w, h, color, sw, rng, fillOpacity)` | A rounded box; `fillOpacity` (for example `0.04`) adds a faint fill. |
| `sCircle(parent, cx, cy, r, color, sw, rng, fill)` | A circle; pass a colour as `fill` for a 9 % tint. |
| `sArrow(parent, x1, y1, x2, y2, color, sw, rng)` | A line with a hand-drawn head at `(x2, y2)`. Leave 8–10 px between the head and the box it points at. |
| `dashed(parent, d, color, sw)` | A dashed path from a path string (`class="cs-plain"`, it does not self-draw). Use for guides. |
| `sText(parent, x, y, txt, color, size, anchor, cls)` | Text. `anchor`: `'middle'` (default), `'start'`, `'end'`. `cls`: `'hand-label'` (default, the handwritten font), `'hand-num'` (bold handwriting: numbers, names), `'mono-lbl'` (small monospace: types, ticks, code-like labels). |

`y` is the baseline of the text. A line of text at size S is about S tall above the baseline plus
0.25 S below; leave at least 1.4 S between two baselines.

## Shapes

| Call | Size and use |
|---|---|
| `drawDocCard(g, x, y, w, h, color, rng)` | A document: a box with two text lines. Top-left corner `(x, y)`. |
| `drawFunnel(g, cx, cy, w, h, color, rng)` | A funnel centred on `(cx, cy)`: filter, search, retrieval. |
| `drawBarStack(g, x, y, w, h, count, color, rng)` | `count` horizontal lines in a `w × h` box: a list, a queue, a corpus. |
| `drawNeuralBox(g, x, y, w, h, color, rng)` | A 4-6-6-4 network in a box: a model. Top-left corner `(x, y)`. |
| `drawCylinder(g, cx, cy, rx, h, color, rng)` | A database centred on `(cx, cy)`, total height `h`. |
| `drawCheck(g, cx, cy, size, color, rng)` / `drawCross(g, cx, cy, size, color, rng)` | A tick or a cross centred on `(cx, cy)`, about `size` wide. |
| `drawBranch(g, x, y, r, color, rng)` | A disc with three outgoing lines: a router, a fork. |
| `bar(g, x, y, w, h, color, rng)` | A chart bar that grows from its left edge when its beat is shown. |

## Components

```js
cap(g, x, y, name, sub, color, subColor)        // name under an icon node (15.5 px) + optional mono line (11.5 px) at y + 19
ring(parent, x, y, r, num, color, rng, opt)     // a numbered ring: a step the talk adds. r 22–28. opt.soft = a miniature ring
stamp(g, x, y, rng)                             // a sage tick badge for the corner of a node
callout(g, cx, by, txt, w)                      // the narrow question a ring asks: a bubble of width w whose bottom edge is at by, tail 11 px below
chip(g, x, y, w, h, label, color, action, ax, rng)   // "label → what the code does" card; ax = distance from the left edge to the action text
```

- A ring that is added to an existing flow lands on an arrow: draw the arrow in the earlier beat,
  full length; the ring has an opaque centre and covers the middle of it.
- The name of a ring goes where its whole width fits. The width is characters × size × 0.51:
  `'exponential backoff'` at 17 px is about 20 × 8.6 = 172 px. At the upper right
  (`sText(g, x + 30, y - 22, name, C.gold, 17, 'start')`) only when the next node starts at least
  `x + 30 + width + 14` to the right; otherwise below the ring (`y + 50`), when no line leaves the
  ring downward. When neither fits, make room: a longer arrow before the next node, or a shorter name.
- `callout` is centred on `cx`: check that `cx - w / 2` is not negative, that the bubble does not
  touch the lines that leave the ring, and that a fork after the ring starts at least 40 px right of
  the bubble's edge.
- Width of a callout: text width + 40. Width of a chip: `ax` + action width + 24.

## Icons

`icon.NAME(g, color, rng)` draws around (0,0): 44 to 76 px wide and 40 to 52 px tall, except `search`
(96 × 104) and `gen` (116 × 66). Put it in a translated group and scale it:

```js
icon.search(el('g', { transform: 'translate(576 150) scale(1.6)' }, k), C.chalk, rng);
```

`docs` (a document) · `embed` (a grid of dots: a vector) · `graph` (nodes and edges) · `image` · `globe`
(the web) · `pencil` (a document and a pencil: rewriting) · `search` (a funnel, 96 × 104) · `rerank`
(four bars of different lengths and two arrows) · `compress` (a box squeezed by two arrows) · `gen`
(a network: a model) · `answer` (a document with a tick) · `route` (a diamond with a three-way branch) ·
`rule` (a diamond with a question mark).

Need another icon: write it as a small function in the JS block of the slide (or a `const icons = {…}`
there, shared by the slides of that deck), drawn with the strokes above around (0,0). Leave `icon`
in `DECK LIB` as it is. Look at a new icon on screen before trusting it: a circle with a detached
arrow head reads as a sign, not as a loop.

## Colour

| Name | Use for |
|---|---|
| `C.gold` (`--gold`) | what the talk introduces: rings, new parts, the highlighted phrase of a title |
| `C.sky` (`--sky`) | models, neural networks |
| `C.sage` (`--sage`) | verified, the result, the end of a flow |
| `C.coral` (`--coral`) | noise, risk, a limit, a wrong path |
| `C.amber` (`--amber`) | the input, a warning, the start of a flow |
| `C.gray` (`--gray`) | what already exists, arrows between existing parts |
| `C.chalk` | neutral text and frames |
| `C.dim`, `C.faint` | secondary text, station frames |
| `C.bg` | the board: opaque covers (the centre of a ring) |

One colour means one thing across the whole deck. In HTML the same colours are the classes
`.y` (gold), `.c` (sky), `.m` (sage), `.r` (coral), `.a` (amber) and the CSS variables `--gold`, …

## Type sizes

| Role | Class | Size |
|---|---|---|
| Slide title | `h2` | 38 px (HTML) |
| Name of a thing the slide walks through (header row) | `hand-num` | 34 px |
| Station name on the wrap-up | `hand-num` | 18.5 px |
| Name under an icon node | `hand-label` | 15.5–17 px |
| Question in a callout, action on a chip | `hand-label` | 15 px |
| Label inside a box, a list of steps | `mono-lbl` | 13–14 px |
| Type of a node, a small note | `mono-lbl` / `hand-label` | 11.5–13 px |
| Number in a ring | `hand-num` | 19 px (r 22), 21 px (r ≥ 26) |
| Value on a chart | `hand-num` | 17 px |
| Tick on an axis | `mono-lbl`, `C.dim` | 12 px |
| Part label (`PART 1`) | `mono-lbl`, `C.dim` | 11.5 px |

Measured width per character (Playpen Sans and JetBrains Mono; the figures hold for English and
Vietnamese text): handwriting ≈ 0.51 × size (`hand-num` 0.53), monospace = 0.60 × size.
So `'check form'` at 17 px is about 10 × 8.6 = 86 px wide. Estimates can be off by 20 % for
short strings: measure in the browser before tightening a layout (`text.getComputedTextLength()`).

## HTML-side pieces

```html
<!-- Bottom line that changes on every beat. The pill is always visible from beat 1. -->
<div class="punch" data-step="1" data-xgroup>
  <span class="punch-pill gray">CURRENT FLOW</span>      <!-- .sage .sky .coral .gray -->
  <span data-x="1">Three steps in a row: <b>none of them asks again</b>.</span>
  <span data-x="2">Insert <b>one narrow question</b> just before the check.</span>
</div>

<!-- Legend in the title row, shown with the things it names -->
<div class="row-head">
  <div> <div class="eyebrow">…</div> <h2>…</h2> </div>
  <div class="legend" data-step="2">
    <span><i style="background: #94A3B8;"></i>before</span>
    <span><i style="background: var(--sage);"></i>after</span>
  </div>
</div>

<!-- Sources at the bottom edge. The slide needs class "has-links". -->
<div class="links">
  <div><span class="lnk-src">SOURCE NAME</span><a href="https://…">Title of the page</a></div>
  <div><span class="lnk-src">ILLUSTRATIVE</span><span class="lnk-txt">A note that is not a link</span></div>
</div>
```

A link is the title text in white, followed by a sky `↗` that the stylesheet adds. Never colour the
link text itself.

Height budget of a slide: 720 − 46 (top) − 50 (bottom) = 624 px. The title block takes about 70 px
(about 95 px with a miniature or a legend in the title row). A punch line takes 57 px, a source row
28 px. The `<svg>` is centred in the space that is left, so give it the height of what you draw:
the lowest y of the picture minus its highest, plus the same margin above and below, and never more
than the space left. The samples use `0 0 1152 440` (punch line), `0 0 1152 520` (stage slide),
`0 0 1152 420` (chart with a punch line and sources) and `0 0 1152 545` (wrap-up). A picture 270
units tall in a 440-unit box floats high with an empty lower half: work the extent out from the
coordinates before the first screenshot, then look at the screenshot.

## Code box

Use it only when the call or the schema itself is the topic. Markup is in slide 06 of the template:
`.two-col` → two `.plug-col` (each with `data-step`) → a `.plug-sketch-sm` (110 px, `viewBox="0 0 540 110"`)
above a `.code-box` (`.code-bar` with a title, optional `.code-tabs` with `.stab[data-tab]`, then one
`.code-pre` per tab with `id="code-<tab>"`). Token colours: `.t-fn` (function, sky), `.t-k` (key, gold),
`.t-s` (string, sage), `.t-n` (number, amber), `.t-c` (comment, dim).

Limits: 12.2 px monospace, 1.52 line height, so about 19–20 lines fit next to a sketch and a line
should stay under 72 characters. The browser check reports an overflow as `CODE_OVERFLOW_H`.
