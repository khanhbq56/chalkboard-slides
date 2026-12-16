#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare a speaking script with the deck, using the text dump made in the browser.

    python -I scripts/check_script.py script.md slide_texts.txt [wpm]

script.md        one "### SLIDE NN — <title>" section per slide; what is said is in straight double
                 quotes ("…"); each beat is a "#### … Beat k — …" heading ("Nhịp k" in a Vietnamese
                 script; see assets/script-template.md)
slide_texts.txt  the lines returned by __deckCheck.lines(report.texts) after
                 __deckCheck.run({ texts: true }) in the browser (scripts/deck_check.js)
wpm              speaking rate for the duration estimate (default 150, a rate assumed for English;
                 about 190 for Vietnamese; neither was measured)

Checks per slide: the title equals the title of the deck; the beats equal the deck's; how much of
what is said also appears on the slide (shared runs of 28 letters or more); numbers that are said
but are not on the slide (a review list: such a number needs a source). Then the word count and the
estimated minutes. Exit code 1 when the titles or the beats do not match.
"""
import re
import sys
import unicodedata
from difflib import SequenceMatcher

RUN = 28          # a shared run of this many characters counts as "read from the slide"
OVERLAP = 5.0     # percent of the spoken characters above which the script is reported as reading the slide
NUM = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?(?![\w])")


def fold(text):
    """Lower-case, drop the diacritics, keep ASCII letters and digits.
    Returns the folded text and, for each folded character, its index in the lower-cased text."""
    out, idx = [], []
    for i, ch in enumerate(text.lower()):
        stripped = "".join(c for c in unicodedata.normalize("NFD", ch) if unicodedata.category(c) != "Mn")
        for c in stripped:
            if c.isascii() and c.isalnum():
                out.append(c)
                idx.append(i)
    return "".join(out), idx


def squash(text):
    return re.sub(r"\s+", "", text)


def main(script_path, dump_path, wpm):
    problems, notes = [], []
    sc = open(script_path, encoding="utf-8").read()
    dump = open(dump_path, encoding="utf-8").read()
    deck, titles, beats, shown = {}, {}, {}, {}
    for blk in re.split(r"^######## SLIDE ", dump, flags=re.M)[1:]:
        n = blk[:2]
        # header "NN · eyebrow · title ########": the eyebrow may contain " · " itself, the title never does
        titles[n] = blk.split(" ########")[0].split(" · ")[-1].strip()
        deck[n] = fold(blk)[0]
        rows = re.findall(r"^\s*\[beat (\d+)\] (.*)$", blk, flags=re.M)
        last = max(rows, key=lambda r: int(r[0]))[1] if rows else ""
        shown[n] = squash(last)
        beats[n] = max([int(r[0]) for r in rows] or [0])
    parts = re.split(r"^### SLIDE (\d\d) — ", sc, flags=re.M)
    if len(parts) < 3:
        print("PROBLEM: no '### SLIDE NN — ' section found in the script")
        return 1
    tot_words = tot_said = tot_shared = tot_extra = 0
    print("  slide | beats script/deck | words | read from the slide | numbers said but not shown")
    for i in range(1, len(parts), 2):
        n, body = parts[i], parts[i + 1]
        body = re.split(r"^#{1,3} ", body, flags=re.M)[0]
        if n not in deck:
            problems.append(f"slide {n}: the dump has no slide {n}")
            continue
        m = re.match(r"`([^`]+)`", body)
        stitle = m.group(1) if m else ""
        if squash(stitle) != squash(titles[n]):
            problems.append(f"slide {n}: title differs: script {stitle!r}, deck {titles[n]!r}")
        sbeats = [int(x) for x in re.findall(r"^#### .*?(?:Beat|Nhịp) (\d+) — ", body, flags=re.M)]
        if sbeats != list(range(1, beats[n] + 1)):
            problems.append(f"slide {n}: beats in the script {sbeats}, the deck has 1..{beats[n]}")
        shared, extra, words, said = [], [], 0, 0
        for q in re.findall(r'"([^"\n]*)"', body):
            clean = re.sub(r"[`*_]", "", q)
            words += len(re.findall(r"\w+", clean))
            qn, idx = fold(clean)
            said += len(qn)
            rest, off = qn, 0
            while len(rest) >= RUN:
                mm = SequenceMatcher(None, rest, deck[n], autojunk=False).find_longest_match(0, len(rest), 0, len(deck[n]))
                if mm.size < RUN:
                    break
                shared.append(clean.lower()[idx[off + mm.a]:idx[off + mm.a + mm.size - 1] + 1])
                rest = rest[mm.a + mm.size:]
                off += mm.a + mm.size
            extra += [x for x in NUM.findall(clean) if x not in shown[n]]
        extra = sorted(set(extra), key=lambda x: (len(x), x))
        pct = 100.0 * sum(len(fold(h)[0]) for h in shared) / said if said else 0.0
        print(f"  {n}    | {len(sbeats)}/{beats[n]:<16} | {words:<5} | {pct:>5.1f} %{' !' if pct > OVERLAP else '':<8} | {', '.join(extra) or '-'}")
        for h in shared:
            print(f"         · read from the slide: {h}")
        if pct > OVERLAP:
            notes.append(f"slide {n}: {pct:.1f} % of what is said is on the slide: rephrase the lead-ins")
        if extra:
            notes.append(f"slide {n}: numbers said but not shown, each needs a source: {', '.join(extra)}")
        tot_words += words
        tot_said += said
        tot_shared += sum(len(fold(h)[0]) for h in shared)
        tot_extra += len(extra)
    pct = 100.0 * tot_shared / tot_said if tot_said else 0.0
    print(f"TOTAL: {tot_words} spoken words = about {tot_words / wpm:.0f} min at {wpm} words/min (an estimate, not timed) · "
          f"read from the slide {pct:.1f} % · numbers to review: {tot_extra}")
    for x in notes:
        print("NOTE:", x)
    print("PROBLEMS:", problems if problems else "none")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) not in (3, 4):
        print("usage: python -I scripts/check_script.py <script.md> <slide_texts.txt> [words per minute]")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 150))
