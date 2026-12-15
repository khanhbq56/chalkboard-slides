// browser_walk.mjs — drives the ZCode in-app browser for a chalkboard deck, so a check takes a few lines.
// (Any agent that can run Python: scripts/walk_headless.py does the same in a headless browser.)
//
// Inside a node_repl call, after the control-browser bootstrap and after `tab` is bound to the tab:
//
//   const { pathToFileURL } = await import("node:url");
//   const walk = await import(pathToFileURL("<skill>/scripts/browser_walk.mjs").href);
//   await walk.open(tab, "http://127.0.0.1:18428/deck.html");      // fresh load, checker injected
//   await walk.start(tab);                                           // whole-deck walk, started in the page
//   const report = await walk.collect(tab);                         // null if not finished: call again
//   const lines = await walk.textLines(tab, 0, 40);                 // visible text per beat, paged
//
//   // one beat at a time, with a screenshot of each
//   await walk.open(tab, url, "#slide-3");
//   await walk.press(tab, 2);                                        // two presses, 800 ms apart
//   await walk.shot(tab, (png) => nodeRepl.emitImage(png));         // jumps animations to their end first
//   const st = await walk.state(tab);                                // { slide, step, issues, minor, texts }
//
// The walk takes one to six minutes in a pane that is not in the foreground. A node_repl call may
// last 120 s at most: pass a timeout_ms to the tool and call collect() again when it returns null.
import fs from "node:fs";

const CHECK = new URL("./deck_check.js", import.meta.url);
const checker = () => fs.readFileSync(CHECK, "utf8").replace(/\s+$/, "");
const sleep = (tab, ms) => tab.playwright.waitForTimeout(ms);

// Open the deck with a fresh marker (or the page does not reload), then inject the checker.
export async function open(tab, url, hash = "#slide-1") {
  await tab.goto(url + (url.includes("?") ? "&" : "?") + "r=" + Date.now() + hash);
  await tab.playwright.waitForLoadState({ state: "domcontentloaded" });
  await sleep(tab, 2500);
  await tab.playwright.evaluate(checker());
}

export function hasChecker(tab) {
  return tab.playwright.evaluate(`typeof window.__deckCheck === 'object'`);
}

export async function inject(tab) {
  await tab.playwright.evaluate(checker());
}

// State of the slide on screen, with every animation jumped to its end first: in a pane that is not
// in the foreground a transition does not advance until a frame is drawn, and a half-faded beat
// would be reported as stuck.
export async function state(tab) {
  return JSON.parse(await tab.playwright.evaluate(`(() => { window.__deckCheck.finish(); return JSON.stringify(window.__deckCheck.state()); })()`));
}

export async function press(tab, times) {
  for (let i = 0; i < times; i++) {
    await tab.playwright.evaluate(`__deckCheck.key('ArrowRight')`);
    await sleep(tab, 800);
  }
}

// Move during a test: slide n (from 1), by default with every beat revealed. Use this instead of
// setting location.hash by hand: the engine rewrites the hash after every step, and the browser's own
// hashchange then arrives later and repeats the navigation at beat 0.
export async function go(tab, n, all = true) {
  await tab.playwright.evaluate(`(window.Deck.go(${n - 1}, ${all}), 'ok')`);
  await sleep(tab, 400);
}

// Jump every animation to its end, wait for a real frame, then take the screenshot. The first frame
// after a change can be black or half drawn, so one screenshot is taken and thrown away.
export async function shot(tab, emit) {
  await tab.playwright.evaluate(`(__deckCheck.finish(), 'ok')`);
  await sleep(tab, 1500);
  try { await tab.screenshot(); } catch (e) { /* the throwaway frame is allowed to fail */ }
  let last = null;
  for (let i = 0; i < 3; i++) {
    try {
      await sleep(tab, i ? 4000 : 2500);
      const png = await tab.screenshot();
      if (emit) emit(png);
      return true;
    } catch (e) { last = e; }
  }
  throw last;
}

export async function start(tab) {
  await tab.playwright.evaluate(`(() => { window.__dc = { done: false };
    window.__deckCheck.run({ texts: true }).then(function (r) { window.__dc = { done: true, report: r }; },
                                           function (e) { window.__dc = { done: true, error: String(e) }; });
    return 'started'; })()`);
}

// Returns the report without the text dump: { slides, forward, backward, ok, problems, minor }.
// Returns null while the walk is still running, or { error } if it failed.
export async function collect(tab, maxMs = 100000) {
  const t0 = Date.now();
  for (;;) {
    const done = await tab.playwright.evaluate(`(window.__dc && window.__dc.done) ? 'done' : 'running'`);
    if (done === "done") break;
    if (Date.now() - t0 > maxMs) return null;
    await sleep(tab, 2500);
  }
  return JSON.parse(await tab.playwright.evaluate(`(() => { const d = window.__dc;
    if (d.error) return JSON.stringify({ error: d.error });
    const r = d.report; return JSON.stringify({ slides: r.slides, forward: r.forward, backward: r.backward, ok: r.ok, problems: r.problems, minor: r.minor, states: r.texts.length }); })()`));
}

// The visible text of every beat, as printable lines, `count` lines from `from`. Returns "" past the end.
export async function textLines(tab, from = 0, count = 40) {
  return tab.playwright.evaluate(`__deckCheck.lines(window.__dc.report.texts).slice(${from}, ${from + count}).join("\\n")`);
}

// Where a click at viewport point (x, y) would land. It must be the element that carries data-goto.
export async function elementAt(tab, x, y) {
  return tab.playwright.evaluate(`(() => { const e = document.elementFromPoint(${x}, ${y});
    return e ? e.tagName + '.' + (e.getAttribute('class') || '') + ' data-goto=' + (e.getAttribute('data-goto') || '') : null; })()`);
}

// Dispatch a click on the first element matching the selector (a real click may not reach a throttled page).
export async function click(tab, selector) {
  return tab.playwright.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(selector)});
    if (!e) return 'not found'; e.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); return 'clicked'; })()`);
}
