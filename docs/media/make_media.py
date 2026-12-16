#!/usr/bin/env python3
"""Makes the pictures of the README from the sample deck and the example.

    python docs/media/make_media.py    # slide-NN.webp, example-slide-NN.webp, demo.gif, social-preview.png

Needs Playwright with Chromium (pip install playwright; python -m playwright install chromium),
Pillow for the stills, and ffmpeg on the PATH for the GIF. Every picture comes from
assets/template.html and from the example as they are: nothing is drawn here.
vietnamese-slide-03.webp is kept from version 1.0, when the sample was in Vietnamese, and is not
made here.

The GIF does not record the deck in real time. Every animation of a beat is paused at its start and
then moved to fixed times, so the frames are exact and the file stays small.
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import walk_headless as walk  # noqa: E402

DECK = ROOT / "assets" / "template.html"
EXAMPLE = ROOT / "examples" / "retry-backoff-jitter" / "retry-backoff-jitter-slides.html"
EXAMPLE_SHOTS = (2, 4)               # the slides of the example that the README shows
OUT = pathlib.Path(__file__).resolve().parent
GIF_SLIDE, GIF_BEATS = 3, 3          # the flow that gains a part: three beats
STEP_MS, TILL_MS, HOLD = 100, 1300, 4  # one frame every 100 ms up to 1.3 s, then 4 frames of rest

PAUSE = """() => {
  const a = document.getAnimations();
  a.forEach(function (x) { try { x.pause(); x.currentTime = 0; } catch (e) {} });
  return a.length;
}"""
SEEK = """t => document.getAnimations().forEach(function (a) { try { a.currentTime = t; } catch (e) {} })"""


def last_beats(browser, deck, tmp):
    """A PNG of the last beat of every slide of a deck, as the walk saves them."""
    page, _ = walk.open_deck(browser, deck, scale=2)
    walk.shoot(page, tmp, last_only=True)
    page.close()
    return sorted(tmp.glob("slide-*_beat-*.png"))


def to_webp(png, name):
    """A PNG of the walk as a 1280 × 720 WebP in the media folder; the PNG is removed."""
    img = Image.open(png).convert("RGB")
    img.resize((1280, 720), Image.LANCZOS).save(OUT / name, quality=86, method=6)
    png.unlink()


def stills(browser, tmp):
    """The last beat of every slide of the sample deck."""
    for png in last_beats(browser, DECK, tmp):
        to_webp(png, png.name[:8] + ".webp")
    return sorted(p.name for p in OUT.glob("slide-*.webp"))


def example(browser, tmp):
    """The last beat of the slides of the example that the README shows."""
    for png in last_beats(browser, EXAMPLE, tmp):
        number = int(png.name[6:8])
        if number in EXAMPLE_SHOTS:
            to_webp(png, "example-slide-%02d.webp" % number)
        else:
            png.unlink()
    return sorted(p.name for p in OUT.glob("example-slide-*.webp"))


def frames(browser, tmp):
    """PNG frames of the beats of one slide, each animation moved to fixed times."""
    page, _ = walk.open_deck(browser, DECK, scale=1)
    page.evaluate("location.hash = '#slide-%d'" % GIF_SLIDE)
    page.wait_for_timeout(700)
    names, count = [], []
    for _ in range(GIF_BEATS):
        page.evaluate("__deckCheck.finish()")
        page.wait_for_timeout(250)
        page.evaluate("() => new Promise(function (r) { __deckCheck.key('ArrowRight'); requestAnimationFrame(() => requestAnimationFrame(r)); })")
        count.append(page.evaluate(PAUSE))
        for t in range(0, TILL_MS + 1, STEP_MS):
            page.evaluate(SEEK, t)
            name = tmp / ("f_%03d.png" % len(names))
            page.screenshot(path=str(name))
            names.append(name)
        last = names[-1]                                              # a short rest at the end of each beat
        for _ in range(HOLD):
            copy = tmp / ("f_%03d.png" % len(names))
            shutil.copy(last, copy)
            names.append(copy)
    page.close()
    return names, count


def gif(tmp, dest, width=800):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(1000 // STEP_MS), "-i", str(tmp / "f_%03d.png"),
           "-vf", ("scale=%d:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];"
                   "[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle") % width,
           "-loop", "0", str(dest)]
    subprocess.run(cmd, check=True)


def social(browser, tmp):
    """The 1280 × 640 picture GitHub shows in the link preview of the repository."""
    page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=2)
    page.goto((OUT / "social-preview.html").as_uri(), wait_until="load")
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(400)
    png = tmp / "social.png"
    page.screenshot(path=str(png))
    page.close()
    Image.open(png).convert("RGB").resize((1280, 640), Image.LANCZOS).save(OUT / "social-preview.png", optimize=True)


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("make_media: pip install playwright && python -m playwright install chromium")
    with tempfile.TemporaryDirectory(prefix="bbd-media-") as d:
        tmp = pathlib.Path(d)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            print("stills:", ", ".join(stills(browser, tmp)))
            print("example:", ", ".join(example(browser, tmp)))
            names, count = frames(browser, tmp)
            print("frames: %d, animations per beat: %s" % (len(names), count))
            social(browser, tmp)
            browser.close()
        gif(tmp, OUT / "demo.gif")
    for name in sorted(OUT.glob("*.*")):
        if name.suffix in (".webp", ".gif", ".png") and name.name != "make_media.py":
            print("%-20s %6.0f KB" % (name.name, name.stat().st_size / 1024))


if __name__ == "__main__":
    main()
