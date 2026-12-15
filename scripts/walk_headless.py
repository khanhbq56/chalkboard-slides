#!/usr/bin/env python3
"""Walk a deck in a headless browser and report every layout problem.

scripts/deck_check.js does the checking; this script runs it without a browser tool, so any agent
that can run Python can verify a deck. It opens the deck in headless Chromium (Playwright), injects
the checker and presses to the end of the deck and back.

    pip install playwright && python -m playwright install chromium      # once

    python scripts/walk_headless.py deck.html                         # the report; exit 1 on a problem
    python scripts/walk_headless.py deck.html --texts slide_texts.txt  # plus the visible text of every beat
    python scripts/walk_headless.py deck.html --shots shots/           # plus a PNG of every beat, forward
    python scripts/walk_headless.py deck.html --shots shots/ --last    # only the last beat of each slide

Options: --no-backward  skip the way back
         --no-walk      with --shots: take the pictures, do not walk
         --wait MS      time for one beat to draw (default 450)
         --scale N      size factor of the screenshots (default 2 with --shots, else 1)
         --timeout S    give up after S seconds (default 300)
"""

import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
START = """() => {
  window.__bbdWalk = { done: false, error: null, report: null };
  window.__deckCheck.run(%s)
    .then(function (r) { window.__bbdWalk.report = r; window.__bbdWalk.done = true; })
    .catch(function (e) { window.__bbdWalk.error = String((e && e.stack) || e); window.__bbdWalk.done = true; });
}"""


def checker_js():
    return (HERE / "deck_check.js").read_text(encoding="utf-8").rstrip()


def open_deck(browser, deck, scale=1):
    """Open the deck at its first beat with the checker injected. Returns (page, console lines)."""
    page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=scale)
    logs = []
    page.on("console", lambda m: logs.append(m.text) if m.type in ("log", "warning", "error") else None)
    page.goto(pathlib.Path(deck).resolve().as_uri() + "#slide-1", wait_until="load")
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(600)
    page.evaluate(checker_js())
    return page, logs


def shoot(page, out, last_only=False):
    """Save a PNG of every beat from here to the end of the deck. Returns the issues seen."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    total = page.evaluate("document.querySelectorAll('.slide').length")
    issues = []
    while True:
        page.evaluate("__deckCheck.finish()")
        page.wait_for_timeout(350)
        st = page.evaluate("__deckCheck.state()")
        issues += ["slide %d beat %d: %s" % (st["slide"], st["step"], x) for x in st["issues"]]
        if not last_only or st["step"] == st["max"]:
            page.screenshot(path=str(out / ("slide-%02d_beat-%d.png" % (st["slide"], st["step"]))))
        if st["slide"] == total and st["step"] >= st["max"]:
            break
        page.evaluate("__deckCheck.key('ArrowRight')")
        page.wait_for_timeout(250)
    return issues


def walk(page, wait=450, backward=True, texts=None, timeout=300):
    """Press to the end of the deck and back. Returns the checker's report."""
    opts = json.dumps({"wait": wait, "backward": backward, "texts": bool(texts)})
    page.evaluate(START % opts)
    deadline = time.time() + timeout
    while not page.evaluate("window.__bbdWalk.done"):
        if time.time() > deadline:
            sys.exit("walk_headless: the walk did not finish in %d s" % timeout)
        page.wait_for_timeout(1000)
    res = page.evaluate("window.__bbdWalk")
    if res["error"]:
        sys.exit("walk_headless: the checker failed: " + res["error"])
    if texts:
        lines = page.evaluate("__deckCheck.lines(window.__bbdWalk.report.texts)")
        with open(texts, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines).lstrip("\n") + "\n")
    return res["report"]


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):          # the report carries the copy of the deck: print it as UTF-8
        if (getattr(stream, "encoding", "") or "").lower().replace("-", "") != "utf8":
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="walk_headless.py", description="Walk a deck in a headless browser with deck_check.js.")
    ap.add_argument("deck", help="the deck, an HTML file")
    ap.add_argument("--texts", metavar="FILE", help="also write the visible text of every beat (for scripts/check_script.py)")
    ap.add_argument("--shots", metavar="DIR", help="also save a PNG of every beat into DIR")
    ap.add_argument("--last", action="store_true", help="with --shots: only the last beat of each slide")
    ap.add_argument("--no-walk", action="store_true", help="with --shots: take the pictures and stop")
    ap.add_argument("--no-backward", action="store_true", help="do not press back to the start")
    ap.add_argument("--wait", type=int, default=450, metavar="MS", help="time for one beat to draw (default 450)")
    ap.add_argument("--scale", type=int, default=0, metavar="N", help="size factor of the screenshots (default 2 with --shots, else 1)")
    ap.add_argument("--timeout", type=int, default=300, metavar="S", help="give up after S seconds (default 300)")
    args = ap.parse_args(argv)

    deck = pathlib.Path(args.deck)
    if not deck.is_file():
        sys.exit("walk_headless: no such file: %s" % deck)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("walk_headless: Playwright is not installed. Run: pip install playwright && python -m playwright install chromium")

    with sync_playwright() as p:
        page, logs = open_deck(p.chromium.launch(), deck, args.scale or (2 if args.shots else 1))
        shot_issues = shoot(page, args.shots, args.last) if args.shots else []
        report = None if (args.shots and args.no_walk) else walk(page, args.wait, not args.no_backward, args.texts, args.timeout)
        browser = page.context.browser
        page.close()
        browser.close()

    for line in logs:
        print(line)
    if args.texts and report is not None:
        print("texts: %d beats written to %s" % (len(report["texts"]), args.texts))
    if args.shots:
        n = len(list(pathlib.Path(args.shots).glob("slide-*_beat-*.png")))
        print("shots: %d pictures in %s" % (n, args.shots))
    if shot_issues:
        print("SHOTS: %d issues\n- %s" % (len(shot_issues), "\n- ".join(shot_issues)))
    ok = (report is None or report["ok"]) and not shot_issues
    if report is not None:
        print("walk_headless: %s" % ("OK" if ok else "PROBLEMS"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
