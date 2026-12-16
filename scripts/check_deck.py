#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static checks for a chalkboard deck (one self-contained HTML file).

    python -I scripts/check_deck.py path/to/deck.html

Standard library only, Python 3.9+. Reads the file without a browser: structure, ids,
beats, syntax. Layout (overlapping text, overflow) is checked in the browser with
deck_check.js; that walk is the authority. Exit code 1 when there is a PROBLEM.
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


def norm(x):
    return re.sub(r"\s+", " ", x).strip()


def main(path):
    p = pathlib.Path(path)
    raw = p.read_bytes()
    problems, notes = [], []
    if b"\r" in raw:
        problems.append("CR found (CRLF line endings): the deck uses LF")
    try:
        t = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        print("PROBLEM: file is not valid UTF-8:", e)
        return 1
    if unicodedata.normalize("NFC", t) != t:
        notes.append("file is not NFC-normalised (some letters are written in two code forms)")

    # ---- 1. the file carries everything ----
    if re.search(r"<script[^>]*\ssrc=", t):
        problems.append("<script src=...> found: the deck must load no library")
    if "@import" in t:
        problems.append("@import found: the deck must load no stylesheet")
    if re.search(r"url\(\s*['\"]?https?:", t):
        problems.append("CSS url(http...) found: no remote image or font file")
    if re.search(r"<(?:img|video|audio|iframe|object|embed)\b", t, flags=re.I):
        problems.append("media element found (<img>, <video>, ...): draw everything in SVG")
    for href in re.findall(r'<link[^>]*href="https?://([^"/]+)', t):
        if href not in FONT_HOSTS:
            notes.append(f"<link> to a new host: {href}")
    # Links to sources are expected and are listed, not judged: only what the page loads is checked above.
    src_links = re.findall(r'<a [^>]*href="https?://([^"/]+)', t)
    if src_links:
        print(f"source links: {len(src_links)} to {', '.join(sorted(set(src_links)))}")

    # ---- 2. slides in order ----
    secs = re.findall(r'<section class="slide[^"]*" data-num="(\d+)">([\s\S]*?)</section>', t)
    if not secs:
        print("PROBLEM: no <section class=\"slide\" data-num=\"NN\"> found")
        return 1
    n = len(secs)
    nums = [a for a, _ in secs]
    if nums != [f"{i:02d}" for i in range(1, n + 1)]:
        problems.append(f"data-num must run 01..{n:02d} without a gap, found {','.join(nums)}")
    active = re.findall(r'<section class="slide[^"]*\bactive\b[^"]*" data-num="(\d+)"', t)
    if active != ["01"]:
        problems.append(f'exactly the first section must carry the class "active" in the HTML, found {active or "none"}')
    if t.count('class="slide') != n and len(re.findall(r'class="slide(?:\s|")', t)) != n:
        notes.append("the count of class=\"slide...\" differs from the count of sections: check the CSS too")

    # ---- 3. JavaScript blocks per slide (between the "// ---- SLIDE NN:" banners) ----
    scripts = re.findall(r"<script>([\s\S]*?)</script>", t)
    if len(scripts) != 1:
        problems.append(f"exactly one <script> block expected, found {len(scripts)}")
    js = scripts[0] if scripts else ""
    js_marks = [(m.start(), m.group(1)) for m in re.finditer(r"^\s*// ---- SLIDE (\d\d): ", js, flags=re.M)]
    js_blocks = {}
    for i, (pos, num) in enumerate(js_marks):
        end = js_marks[i + 1][0] if i + 1 < len(js_marks) else len(js)
        js_blocks[num] = js[pos:end]
    if not js_marks:
        notes.append('no "// ---- SLIDE NN:" banner in the script: beats drawn in JS are not counted below')

    all_ids = re.findall(r'\bid="([^"]+)"', t)
    rows = []
    for num, body in secs:
        ids = re.findall(r'<svg id="([^"]+)"', body)
        steps = [int(x) for x in re.findall(r'data-step="(\d+)"', body)]
        block = js_blocks.get(num, "")
        js_steps = [int(x) for x in re.findall(r"\b(?:dg|stage|grp)\(\s*[\w.]+\s*,\s*(\d+)", block)]
        beats = sorted(set(steps) | set(js_steps) - {0})
        m = re.search(r"<h[12][^>]*>([\s\S]*?)</h[12]>", body)
        title = norm(html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))) if m else "(no title)"
        got_from = "html" if steps else ("js" if beats else "-")
        rows.append((num, ",".join(ids), "/".join(map(str, beats)) or "0", got_from, title))
    print(f"file: {p.name} · {len(raw):,} bytes · {n} slides")
    print("  slide | svg ids              | beats      | beats read from | title")
    for num, ids, beats, src, title in rows:
        print(f"  {num}    | {ids:<21} | {beats:<10} | {src:<15} | {title}")
    total = 0
    for _, _, beats, _, _ in rows:
        vals = [int(x) for x in beats.split("/") if x.isdigit()]
        total += max(vals) if vals else 0
    print(f"presses to walk forward from the first beat: {total + n - 1} ({total} beats + {n - 1} slide changes)")

    # ---- 4. ids ----
    dup = sorted({i for i in all_ids if all_ids.count(i) > 1})
    if dup:
        problems.append("duplicate ids: " + ", ".join(dup))
    called = sorted(set(re.findall(r"getElementById\('([^']+)'\)", t)))
    missing = [c for c in called if c not in all_ids]
    if missing:
        problems.append("getElementById on an id that is not in the HTML: " + ", ".join(missing))
    for num, body in secs:
        for sid in re.findall(r'<svg id="([^"]+)"', body):
            if sid not in called:
                notes.append(f"svg #{sid} has no drawing code (no getElementById('{sid}'))")

    # ---- 5. per-slide hooks: the engine calls __apply only on <svg> and [data-hook] ----
    for var in set(re.findall(r"\b(\w+)\.__apply\s*=", js)):
        d = re.search(r"\b%s\s*=\s*document\.getElementById\('([^']+)'\)" % re.escape(var), js)
        if not d:
            continue
        tag = re.search(r'<(\w+)[^>]*\bid="%s"[^>]*>' % re.escape(d.group(1)), t)
        if tag and tag.group(1) != "svg" and "data-hook" not in tag.group(0):
            problems.append(f"hook {var}.__apply sits on an element that is neither an <svg> nor has data-hook: the engine never calls it")

    # ---- 6. jump targets ----
    gotos = [int(x) for x in re.findall(r'data-goto="(\d+)"', t)]
    gotos += [int(x) for x in re.findall(r"'data-goto':\s*'?(\d+)", js)]
    bad = sorted({g for g in gotos if not 1 <= g <= n})
    if bad:
        problems.append(f"data-goto outside 1..{n}: {bad}")

    # ---- 7. banners agree with the slides ----
    hb = re.findall(r"^\s*SLIDE (\d\d) — ", t, flags=re.M)
    jb = [num for _, num in js_marks]
    if hb and hb != nums:
        problems.append(f"HTML banner comments {','.join(hb)} differ from data-num {','.join(nums)}")
    if jb and jb != nums:
        problems.append(f"JS banners {','.join(jb)} differ from data-num {','.join(nums)}")

    # ---- 8. static page counter, shown before the script runs ----
    pg = re.search(r'id="pagerNum">(\d+) / (\d+)<', t)
    if not pg:
        problems.append("static #pagerNum not found")
    elif (int(pg.group(1)), int(pg.group(2))) != (1, n):
        problems.append(f"static page counter says {pg.group(1)} / {pg.group(2)}, the deck has {n} slides")

    # ---- 9. leftovers ----
    if re.search(r"\n[ \t]*</pre>", t):
        notes.append("a newline right before </pre> (the engine trims it; it would render as an empty line)")
    if re.search(r"\b(TODO|TBD|FIXME|lorem ipsum)\b", t, flags=re.I):
        notes.append("placeholder text found (TODO / TBD / FIXME / lorem ipsum)")
    if "Demo · sample deck" in t or "bộ slide mẫu" in t:
        notes.append('the sample title is still there ("Demo · sample deck"): the deck was not renamed')
    no_comments = re.sub(r"<!--[\s\S]*?-->|/\*[\s\S]*?\*/", "", t)
    bare = len(re.findall(r"<svg\b(?![^>]*aria-)", no_comments))
    if bare:
        notes.append(f"{bare} <svg> without aria-label / aria-hidden")

    # ---- 10. JS syntax (needs Node.js) ----
    node = shutil.which("node")
    if node and js:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8", newline="\n") as tmp:
            tmp.write(js)
            tmp_path = tmp.name
        r = subprocess.run([node, "--check", tmp_path], capture_output=True, text=True, encoding="utf-8", errors="replace")
        pathlib.Path(tmp_path).unlink(missing_ok=True)
        if r.returncode != 0:
            problems.append("JS syntax error (node --check):\n" + r.stderr.strip()[:600])
        else:
            print("JS_SYNTAX_OK (node --check)")
    elif js:
        notes.append("Node.js not found: JS syntax not checked by command; open the deck and read the Console")

    for x in notes:
        print("NOTE:", x)
    print("PROBLEMS:", problems if problems else "none")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print("usage: python -I scripts/check_deck.py <deck.html>")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
