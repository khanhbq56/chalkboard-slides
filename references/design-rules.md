# Design rules of the chalkboard deck

These rules come from the review rounds of the first deck built in this style. They hold unless the
requester overrides one for a deck. Read them before writing the outline, and run the checklist at
the end before handing a deck over. `patterns.md` says how to build each kind of slide.

## 1. Titles

- A title states the question the slide answers, or a neutral situation. It never states the finding
  and it never carries the count ("Where do the three ways fail?", not "All three ways are outdated").
- An assertion is acceptable in a title only when the slide before has led the audience to it.
- Put the key phrase of a title in gold (`<span class="y">`), one phrase, never the whole title.
- A pronoun in a title ("what", "where") must point at something shown on the slide just before.
  Do not lean on a pronoun in three titles in a row, and do not stretch one point over three slides.
- The title of the first slide is the name of the talk, short enough to stay on one line at 66 px
  (about 30 characters). The first question of the talk is asked by slide 2.
- The art on the title slide must not show the solution either.

## 2. The order of the talk

- Each slide answers the question the previous slide raised. Read the titles in a row: they have to
  form a chain of natural questions. A title that needs a sentence of explanation is in the wrong
  place or has the wrong wording.
- A new option arrives in three steps: the need, then the existing options and the wall each of them
  hits, then the new option.
- A concept gets its own slide, with a diagram of its own.
- Knowledge slides stay pure: one idea each. Bridging between two of them gets its own slide, whose
  content is agreed with the requester before it is built.
- A summary beat that only repeats what the previous slide already shows is redundant: cut it.
- For an audience of non-specialists, open with a familiar analogy. Word it the way the source
  defines it, with no caveat of your own.
- Examples must not feel foreign. One everyday scenario shared by the concept slides is fine when the
  talk's own case comes later. An example the requester hands over is a suggestion to improve on.

## 3. What goes on one slide

- A slide is a picture plus a title plus at most one line at the bottom. Text on a slide is for
  reading in three seconds; everything else is spoken.
- Names of the things a slide walks through go in the title row, at near-title size (about 34 px),
  when the picture does not carry them. The bottom line keeps only the takeaway.
- A block that cannot be read from the back of the room gets explained in two words or is removed.
- No instruction or hint lines on a slide ("press → to continue", "not measured", "expected"). What
  the audience must know about a number is said, or it is in the source row.
- Limitations are labelled with the plain word `Limitations:`, never with a coined label.
- A code box appears only when the call or the schema is the topic. Never on a concept slide or a
  case-study slide.
- One slide does not carry the proposals for several parts. Each part gets its own concluding slide;
  the last slide is at most a single wrap-up.

## 4. Beats: what each press adds

- Reveal the objects in their final positions first; the structure between them (arrows, brackets,
  labels) comes after.
- An axis and both of its end labels arrive in one press.
- A locator (a miniature in the title row, an index, a map of what is to come) arrives together with
  the first object it locates, never alone at beat 0.
- Do not split one dense picture into many presses. Two or three presses per slide is the default;
  a press should add one idea, at most about eight parts, and take about a second to draw.
- A flow that evolves is one drawing that transforms in place: each lane and each node keep their
  position across the beats, and every stage stays visible in every beat.
- A flow seen through its stages over time (versions, generations) is the other kind of flow: one
  stage is on screen at a time, the parts that the next stage keeps glide to their new place, and
  nothing else moves (`references/patterns.md`, section 8).
- A `?` placeholder for the thing about to appear is optional. When the next slide is the explainer
  of that thing, name it on the slide before and let the next title ask the question.
- A flow beat must not look tangled: few, clean exits from a fork; no line crossing another; no
  duplicate label; routing shown as blocks being skipped.

## 5. Diagrams

- A diagram must be technically correct: standard step names, the keywords the field expects, and
  no component that the slide does not justify.
- The start and the end of a flow get their own colour: input amber, answer sage.
- Unrelated groups need a gap wider than the spacing inside a group.
- A loop is drawn with an icon, not written as text.
- A numbered marker sits on the thing it names and carries that name next to the number. The same
  thing keeps the same number on every slide.
- A result diagram speaks the unit of the number it reports; steps of a scale get plain, generic
  names; no label sits on a stroke.
- A vertical scale puts the high end on top.
- Five cramped frames in one row become a staggered layout (three over two) with larger frames.
- One colour means one thing in the whole deck: gold is what the talk introduces, sky is a model,
  sage is verified or the result, coral is a risk or a limit, amber is the input, gray is what
  already exists.

## 6. Numbers and sources

- Research comes first: read the primary source before a figure goes into the outline. The table of
  sources (figure, who measured it, URL, the sentence on the page, the date) is finished before the
  outline is written.
- A figure that sits in an image on the source page (a formula, a chart, a table rendered as a
  picture) is read from the image itself: download it and read it. A text-only fetch or a summariser
  drops it or invents its content.
- A figure quoted from a source is checked again on the source page before it goes on a slide.
- An attributed number names its source on the slide (a source row at the bottom edge). An
  unsourced number may stay only as an estimate, and the slide or the script must say it is one.
- Numbers that must agree on one slide are reviewed as a set, not one by one:
  - a ratio says what it counts ("the input price is 2.4× higher", not just "2.4× higher");
  - parallel examples keep the same structure, and a number in a sketch equals the number in the
    code under it;
  - no absolute claim without a source ("100%", "always", "never");
  - when one number changes, sweep every label that was derived from it.
- When the requester dictates a replacement figure and says the point must land, put the figure on
  the slide and put the emphasis in the script.
- A chart that compares products or models carries current ones from several makers (an LLM
  benchmark: the current models of several providers). No live leaderboard rank on a slide: a rank
  changes and the slide becomes wrong.
- An evidence slide shows the improvement visibly: before, after, and the delta between them, in the
  unit of the measurement. Keep every claim true, and ask the requester where the losses go.
- Several charts never share one slide as a grid. One chart per press, at full width, with a header
  row of short result lines. Name benchmark concepts in plain words on the slide.

## 7. Special slides

- **Case study.** Explain the current system first: an overview that is still accurate about how it
  routes and what data each path reads, then one slide per part, in the order of the talk. Propose
  changes only at the end, one part per slide. Do not jump from "current" to "proposal" in two slides.
- **Wrap-up.** It summarises the whole talk as a picture row: one station per part, short noun names,
  a small picture of that part in each frame, no caption lines and no conclusion strip. Each station
  is a way back into its part. Offer two or three alternatives for the title of the talk.
- **Limitations.** A list under `Limitations:`, then one card that says when the thing should be used.
- **Links.** A link is white text followed by a coloured `↗`; the link text itself is never coloured.
  Footers and source rows sit at the bottom edge of the slide.

## 8. Language

- Write in the language of the request. The samples in this skill are in English and carry no
  language of their own. Keep technical terms in English whichever language the deck is in (model,
  embedding, rerank, pipeline, token, benchmark, latency, confidence).
- English copy:
  - In prose, a decimal point and a thousands comma (`2.4×`, `1,500 characters`; four digits and up
    always get the comma).
  - Inside code, the way the code writes it (`0.94`, `1500`).
  - One spelling in the whole file, US or UK, never mixed (`color`, `colour`): one word of the
    other is enough to make the copy look mixed.
  - No superlative without a source (`the only`, `the best`, `the leading`); plain comparisons
    (`highest`, `lowest`, `most important`) are fine.
  - Plain words over jargon and over translated idioms.
  - In a speaking script the speaker says "I" and addresses the audience as "you".
  - The file is NFC and uses LF line endings.
- Vietnamese copy:
  - In prose, a decimal comma and a thousands dot (`2,4×`, `1.500 ký tự`; four digits and up always
    get the dot). A percentage never takes a decimal point. A value with three decimals is written
    with a period, the way the code prints it (`0.019`, `$0.042`), or in words: a decimal comma
    followed by three digits reads as an English thousands separator.
  - Inside code, the way the code writes it (`0.94`, `1500`).
  - One tone-mark style in the whole file, the modern one (`tuỳ`, `khoá`, `hoạ`, `huỷ`, `toà`, `hoà`,
    `thuỷ`, `khoẻ`, `xoá`). One old-style word is enough to make the copy look mixed.
  - No superlative without a source (`duy nhất`, `tốt nhất`, `hàng đầu`, `số một`); `cao nhất`,
    `thấp nhất`, `quan trọng nhất` are plain comparisons and are fine.
  - Plain words over calques: `người dùng`, `commit`, `deploy lên production`.
  - In a speaking script the speaker is "mình" and the audience is "mọi người", never "bạn" or
    "quý vị".
  - The file is NFC and uses LF line endings.

## 9. Review rounds with the requester

- Snapshot a version (folder with the file and a short note) before every round of edits, and build
  a layout experiment on a saved copy, never on the only file.
- While slides are being iterated, do not touch the speaking script. Sync it once, when asked.
- When a reviewer sends a list, split it in three before applying: on-slide fixes, script, and what
  you decline with the reason. Show the three lists first.
- "Is this reasonable?" gets a judgement first, with the reasons. Nothing is built.
- "Decide for yourself, just keep it correct" delegates one round, with correctness as the bound:
  check every figure at its source first, build what adds a picture without adding text, replace a
  vague wording with a measured number before adding a line, and report each decision with its source.
- "Can these be merged?" gets two or three concrete ways with a recommendation. Nothing is built
  until the requester picks one.
- A position that can be read two ways ("top of the chart" or "top of the slide") gets one quick
  question, or a screenshot of the first reading, before any polishing.
- Report what was not verified: motion, a real projector, print pagination, a number nobody could
  find at its source.

## 10. The speaking script

It is written only when asked, after the slides are stable.

- The script is carried by its lead-ins and does not read the slide aloud. Referring to what is on
  the slide is fine; repeating it is not. Measured on the first deck: 0.3 % of the spoken characters
  also appear on the slide (`scripts/check_script.py`).
- Per slide: a line for entering the slide; per beat: a lead-in, then what is said; before each
  press: the sentence that joins the next slide.
- Write more for the part the requester says they do not grasp themselves: each metric in one plain
  sentence, the chart read out, the insight as a slow closing line, and the likely questions.
- Numbers in the script equal the numbers on the slide. A number that is spoken but not shown must
  come from a source.
- Estimate the duration from the word count (about 150 words a minute in English and 190 in
  Vietnamese, assumptions that were never timed) and say that it is an estimate.

## Checklist before handover

1. Titles in a row form a chain of questions; none states a finding or a count.
2. Every slide: one picture, one title, at most one bottom line; no hint lines.
3. Every axis arrived with both end labels; every locator arrived with its first object.
4. Two to three presses per slide (one per stage on a slide of stages); nothing moves that was
   already placed, except from one stage to the next on such a slide.
5. Every number on a slide was checked at its source, or is marked as an estimate.
6. Numbers that depend on each other agree (sketch, code, punch line, chart).
7. Rings and stations keep the same numbers across slides.
8. `python -I scripts/check_deck.py` reports no problem.
9. `deck_check.js` walks the whole deck forward and backward with no problem.
10. A screenshot of every beat that changed was looked at.
11. Every link opens; every `data-goto` lands on the right slide.
12. A snapshot of the previous version exists; the report lists what was not verified.
