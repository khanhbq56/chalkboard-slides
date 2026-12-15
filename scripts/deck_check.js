// deck_check.js — checks a chalkboard deck inside the browser.
//
// Paste the whole file into the DevTools Console of the deck page (it must not end with ";"), then:
//
//   __deckCheck.state()                 report of the slide on screen
//   __deckCheck.key('ArrowRight')       one simulated key press ('ArrowLeft' goes back; 2nd argument = Shift)
//   __deckCheck.finish()                jump every transition and animation to its final frame
//   await __deckCheck.run()             walk to the end and back, checking every beat; returns a report
//   await __deckCheck.run({ backward: false, texts: true })
//                                       also collect the visible text of every beat into report.texts
//   __deckCheck.lines(report.texts)     that collection as printable lines
//
// state() returns { slide, step, max, pager, punchH, h2h, texts, issues, minor, errs }
// where texts = the visible text of the beat in reading order:
//   issues = [] at every beat means the slide is clean: no overlapping text, nothing outside the
//            1280 × 720 frame, no beat stuck half-faded, no picture over the punch line,
//            no wrapped punch line, no code box overflow, a stage slide always shows one picture;
//   minor  = pairs of texts closer than 5 px, to look at by eye;
//   errs   = JS errors since this file was pasted (paste it right after opening the page).
//
// A slide that uses other text classes: add them to SELECTOR.
// In an automation driver, do not await run() inside one evaluate call (it takes minutes):
//   __deckCheck.run().then(function (r) { window.__dc = { done: true, report: r }; })
// then poll window.__dc.done and read window.__dc.report.
(function () {
  'use strict';
  var SELECTOR = 'svg text, h1, h2, .eyebrow, .punch-pill, .punch > span, .takeaway, .takeaway span, .legend span, .links a, .links .lnk-src, .links .lnk-txt, .code-bar, .stab';
  var errs = [];
  window.addEventListener('error', function (e) { errs.push(String(e.message || e)); });
  window.addEventListener('unhandledrejection', function (e) { errs.push('rej: ' + String(e.reason)); });

  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function key(k, shift) {
    document.body.dispatchEvent(new KeyboardEvent('keydown', { key: k, shiftKey: !!shift, bubbles: true, cancelable: true }));
  }
  function finish() {
    document.getAnimations().forEach(function (a) { try { a.finish(); } catch (e) {} });
  }
  function maxOf(slide) {
    var m = 0;
    slide.querySelectorAll('[data-step]').forEach(function (n) {
      var v = parseInt(n.getAttribute('data-step'), 10);
      if (v > m) m = v;
    });
    return m;
  }
  function reset(slide) {
    location.hash = '#slide-1';
    window.dispatchEvent(new HashChangeEvent('hashchange'));
    return sleep(800);
  }

  function state() {
    var s = document.querySelector('.slide.active');
    var deck = document.getElementById('deck');
    var dr = deck.getBoundingClientRect();
    var sc = dr.width / 1280;
    var issues = [], minor = [];
    var hidden = function (n) {
      for (var p = n; p && p !== s; p = p.parentNode) {
        if (p.nodeType !== 1) continue;
        if (p.hasAttribute('data-step') && !p.classList.contains('shown')) return true;
        if (p.hasAttribute('data-x') && !p.classList.contains('x-on')) return true;
        if (p.classList.contains('stage') && !p.classList.contains('stage-on')) return true;
        if (p.classList.contains('code-pre') && !p.classList.contains('active')) return true;
        var cs = getComputedStyle(p);
        if (cs.display === 'none' || cs.visibility === 'hidden') return true;
      }
      return false;
    };
    // Effective opacity = product of the opacities of the element and every ancestor up to the slide.
    var op = function (n) {
      var v = 1;
      for (var p = n; p && p !== s; p = p.parentNode) if (p.nodeType === 1) v *= parseFloat(getComputedStyle(p).opacity);
      return v;
    };
    var items = [];
    s.querySelectorAll(SELECTOR).forEach(function (n) {
      if (!n.textContent.trim() || hidden(n)) return;
      var r = n.getBoundingClientRect();
      var b = { l: (r.left - dr.left) / sc, t: (r.top - dr.top) / sc, r: (r.right - dr.left) / sc, b: (r.bottom - dr.top) / sc };
      if (b.r - b.l < 1 || b.b - b.t < 1) return;
      var o = op(n);
      if (o < 0.05) return;
      items.push({ n: n, t: n.textContent.trim(), b: b, o: o });
    });
    for (var i = 0; i < items.length; i++) {
      var a = items[i];
      var tag = a.t.slice(0, 28);
      if (a.b.l < -1 || a.b.t < -1 || a.b.r > 1281 || a.b.b > 721) issues.push('OUT ' + tag + ' [' + [a.b.l, a.b.t, a.b.r, a.b.b].map(Math.round).join(',') + ']');
      if (a.o < 0.98) issues.push('OPAQUE ' + a.o + ' ' + tag);
      for (var j = i + 1; j < items.length; j++) {
        var c = items[j];
        if (a.n.contains(c.n) || c.n.contains(a.n)) continue;
        var w = Math.min(a.b.r, c.b.r) - Math.max(a.b.l, c.b.l);
        var h = Math.min(a.b.b, c.b.b) - Math.max(a.b.t, c.b.t);
        if (w > 0.5 && h > 0.5) {
          var msg = tag + ' × ' + c.t.slice(0, 28) + ' (' + Math.round(w) + 'x' + Math.round(h) + ')';
          (w >= 5 && h >= 5 ? issues : minor).push(msg);
        }
      }
    }
    var head = s.querySelector('h2') || s.querySelector('h1');
    var punch = s.querySelector('.punch');
    var punchH = 0;
    if (punch && !hidden(punch)) {
      punchH = Math.round(punch.getBoundingClientRect().height / sc);
      if (punchH > 50) issues.push('PUNCH_H ' + punchH);
      var pTop = (punch.getBoundingClientRect().top - dr.top) / sc;
      s.querySelectorAll('.svg-main svg').forEach(function (sv) {
        if (!sv.querySelector('text')) return;
        var r = sv.getBoundingClientRect();
        if (r.height === 0) return;
        var bottom = (r.bottom - dr.top) / sc;
        if (bottom > pTop + 1) issues.push('SVG_OVER_PUNCH ' + Math.round(bottom));
      });
    }
    Array.from(s.children).forEach(function (c) {
      if (hidden(c)) return;
      var bottom = (c.getBoundingClientRect().bottom - dr.top) / sc;
      if (bottom > 710) issues.push('BLOCK_OUT ' + (c.className || c.tagName) + ' bottom=' + Math.round(bottom));
    });
    s.querySelectorAll('.code-pre.active').forEach(function (p) {
      if (p.scrollHeight > p.clientHeight + 1) issues.push('CODE_OVERFLOW_H ' + p.id + ' ' + p.scrollHeight + '>' + p.clientHeight);
      if (p.scrollWidth > p.clientWidth + 1) issues.push('CODE_OVERFLOW_W ' + p.id + ' ' + p.scrollWidth + '>' + p.clientWidth);
    });
    if (s.querySelector('.stage.shown') && !s.querySelector('.stage.stage-on')) issues.push('STAGE_NONE');
    var nSlides = document.querySelectorAll('.slide').length;
    s.querySelectorAll('[data-goto]').forEach(function (n) {
      var g = +n.getAttribute('data-goto');
      if (!(g >= 1 && g <= nSlides)) issues.push('GOTO_BAD ' + g);
    });
    s.querySelectorAll('[data-step].shown').forEach(function (n) {
      if (n.closest('.stage:not(.stage-on)')) return;
      if (n.hasAttribute('data-x') && !n.classList.contains('x-on')) return;
      var inHidden = false;
      for (var p = n.parentNode; p && p !== s; p = p.parentNode) {
        if (p.nodeType === 1 && p.hasAttribute('data-step') && !p.classList.contains('shown')) inHidden = true;
      }
      if (!inHidden && op(n) < 0.98) issues.push('STEP_STUCK ' + n.getAttribute('data-step') + ' op=' + op(n));
    });
    var d = document.getElementById('stepDots');
    return {
      slide: +s.dataset.num,
      step: d.querySelectorAll('i.on').length,
      max: d.children.length,
      pager: document.getElementById('pagerNum').textContent,
      punchH: punchH,
      h2h: head ? Math.round(head.getBoundingClientRect().height / sc) : 0,
      texts: items.map(function (x) { return x.t; }),
      issues: issues,
      minor: minor,
      errs: errs.slice()
    };
  }

  async function run(opts) {
    var o = Object.assign({ wait: 450, backward: true, texts: false }, opts || {});
    var report = { slides: 0, forward: 0, backward: 0, problems: [], minor: [], texts: [] };
    await reset();
    var slides = Array.from(document.querySelectorAll('.slide'));
    report.slides = slides.length;
    var exp = { s: 1, b: 0 };
    var check = function (dir) {
      var st = state();
      report[dir]++;
      if (st.slide !== exp.s || st.step !== exp.b) {
        report.problems.push('POSITION slide ' + exp.s + ' beat ' + exp.b + ': on screen slide ' + st.slide + ' beat ' + st.step);
      }
      if (st.max !== maxOf(slides[exp.s - 1])) report.problems.push('slide ' + exp.s + ': pager shows ' + st.max + ' beats, the slide has ' + maxOf(slides[exp.s - 1]));
      st.issues.forEach(function (x) { report.problems.push('slide ' + st.slide + ' beat ' + st.step + ': ' + x); });
      if (dir === 'forward') st.minor.forEach(function (x) { report.minor.push('slide ' + st.slide + ' beat ' + st.step + ': ' + x); });
      if (o.texts && dir === 'forward') report.texts.push({ slide: exp.s, step: exp.b, texts: st.texts });
    };
    // forward
    for (;;) {
      await sleep(o.wait); finish(); await sleep(150);
      check('forward');
      var max = maxOf(slides[exp.s - 1]);
      if (exp.b < max) { key('ArrowRight'); exp.b++; }
      else if (exp.s < slides.length) { key('ArrowRight'); exp.s++; exp.b = 0; }
      else break;
    }
    // backward
    while (o.backward && (exp.s > 1 || exp.b > 0)) {
      key('ArrowLeft');
      if (exp.b > 0) exp.b--;
      else { exp.s--; exp.b = maxOf(slides[exp.s - 1]); }
      await sleep(o.wait); finish(); await sleep(150);
      check('backward');
    }
    if (errs.length) report.problems.push('JS ERROR: ' + errs.join(' | '));
    report.ok = report.problems.length === 0;
    console.log('DECK CHECK — ' + report.slides + ' slides · ' + report.forward + ' checks forward · ' + report.backward + ' checks backward\nRESULT: ' +
      (report.ok ? 'OK' : report.problems.length + ' problems') + (report.problems.length ? '\n- ' + report.problems.join('\n- ') : '') +
      (report.minor.length ? '\nTO LOOK AT (' + report.minor.length + '):\n- ' + report.minor.join('\n- ') : ''));
    return report;
  }

  function lines(texts) {
    var out = [], last = null;
    (texts || []).forEach(function (r) {
      if (!last || last.slide !== r.slide) {
        var s = document.querySelectorAll('.slide')[r.slide - 1];
        var eb = s.querySelector('.eyebrow'), h = s.querySelector('h2') || s.querySelector('h1');
        out.push('', '######## SLIDE ' + String(r.slide).padStart(2, '0') + ' · ' + (eb ? eb.textContent.trim() : '') + ' · ' + (h ? h.textContent.trim() : '') + ' ########');
        last = r;
      }
      out.push('  [beat ' + r.step + '] ' + (r.texts.length ? r.texts.join(' | ') : '(no text)'));
    });
    return out;
  }

  window.__deckCheck = { state: state, key: key, finish: finish, run: run, lines: lines };
  var st = state();
  console.log('deck_check loaded. On screen: slide ' + st.slide + ' beat ' + st.step + '/' + st.max + ' · issues: ' + (st.issues.length ? st.issues.join('; ') : 'none') +
    '\nUse: await __deckCheck.run()');
  return st;
})()
