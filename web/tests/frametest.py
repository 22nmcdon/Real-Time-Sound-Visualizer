"""What a frame may not do again when nothing has changed (27 Dec).

A profile of the page playing a chord on the plain sine found over half of its
frame in the browser's style and layout, asked for by words nobody could see
change. What would go wrong again, and what is checked for it:

- the Picture's readings written every frame with the words they already hold:
  a new text node each, and the layout above it worked out again. Counted by a
  MutationObserver over calls that change nothing; the null is a call that does;
- a page-wide :has() in the stylesheet, which the browser asks again of every
  element whenever any text changes: a thousand elements a frame. Every rule
  read; and the elements restyled a frame counted as a chord plays, with the
  null the old rule put back;
- the two classes that replaced the :has() left behind when a knob's row
  moves: a row laid out as something it is not, in a state nobody looked at.
  Held to what the :has() would have answered in every state here; the null is
  one mark taken off;
- the cycles' tables worked out again for every sound loaded, a fifth of a
  second of the page held still, half of it these; or, kept, the wrong ones
  handed back. Counted as sounds load, compared with tables made afresh, and
  the null is a cycle not seen before, which must be made.

Counts and not milliseconds, so it may run beside the others.
"""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + str(detail)) if detail else ""))
    if not ok: fails.append(name)

# The marks that are wrong, by what the stylesheet used to ask of :has().
WRONG = """() => {
  const name = (e) => e.tagName + '#' + e.id + '.' + e.className;
  const differ = (mark, truth) => {
    const a = new Set(document.querySelectorAll(mark)), b = new Set(document.querySelectorAll(truth));
    return [...a].filter((e) => !b.has(e)).concat([...b].filter((e) => !a.has(e))).map((e) => mark + ' ' + name(e));
  };
  return differ('.holds-knobs', ':has(> .menu-row.knob-row)').concat(differ('.before-knob', '.knob-row:has(+ .knob-row)'));
}"""
# A :has() with nothing before it in its compound is every element's; a sibling's asks of every row.
PAGE_WIDE = """() => {
  const found = [];
  const walk = (rules) => { for (const r of rules) {
    if (r.selectorText && /(^|[\\s>+~,(])(\\*)?:has\\(|:has\\(\\s*\\+/.test(r.selectorText)) found.push(r.selectorText);
    if (r.cssRules) walk(r.cssRules);
  } };
  for (const sheet of document.styleSheets) { try { walk(sheet.cssRules); } catch (e) { /* the webfonts' */ } }
  return found;
}"""

def restyled(p, cdp, ms=1500):
    """The elements restyled a frame, as the browser counts them, over `ms` of playing."""
    events = []
    take = lambda m: events.extend(m["value"])
    cdp.on("Tracing.dataCollected", take)
    done = []
    end = lambda m: done.append(1)
    cdp.on("Tracing.tracingComplete", end)
    cdp.send("Tracing.start", {"transferMode": "ReportEvents", "traceConfig": {"includedCategories": ["devtools.timeline"]}})
    frames = p.evaluate("""(ms) => new Promise((r) => { let n = 0; const t0 = performance.now();
      const step = () => { n++; if (performance.now() - t0 < ms) requestAnimationFrame(step); else r(n); }; requestAnimationFrame(step); })""", ms)
    cdp.send("Tracing.end")
    for _ in range(200):
        if done: break
        p.wait_for_timeout(50)
    cdp.remove_listener("Tracing.dataCollected", take); cdp.remove_listener("Tracing.tracingComplete", end)
    n = sum(e.get("args", {}).get("elementCount", 0) for e in events if e["name"] == "UpdateLayoutTree")
    return n / frames, frames

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append(str(e)))
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(1500)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    ev = p.evaluate

    print("\n--- words written only when they differ ---")
    COUNT = """(hand) => {
      syncPictureHand(); placeReticle();
      const seen = new MutationObserver(() => {});
      seen.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true });
      if (hand) pictureHands[handShown('picture')].strike = 37;
      for (let k = 0; k < 10; k++) { syncPictureHand(); placeReticle(); }
      const n = seen.takeRecords().length;
      seen.disconnect();
      return { n, says: el.scanStrikeValue.textContent };
    }"""
    still = ev(COUNT, False)
    check("ten frames of the Picture's readings with nothing changed write nothing", still["n"] == 0, still)
    moved = ev(COUNT, True)
    check("null: a Strike that moved is written, once and right", 0 < moved["n"] < 10 and moved["says"] == "37%", moved)

    print("\n--- no rule asked of the whole page ---")
    wide = ev(PAGE_WIDE)
    check("no :has() in the stylesheet is every element's or a sibling's", wide == [], wide[:4])
    ev("""() => { const s = document.createElement('style'); s.id = 'oldRule';
      s.textContent = ':has(> .menu-row.knob-row) { display: flex; } :has(> .menu-row.knob-row) > :not(.knob-row) { min-width: 0; }'
        + '.menu-row.knob-row:not(.knob-row + .knob-row):not(:has(+ .knob-row)) { row-gap: 0; }'; document.head.append(s); }""")
    old = ev(PAGE_WIDE)
    check("null: the old rules put back are all found", len(old) == 3, old)
    ev("() => document.getElementById('oldRule').disabled = true")
    ev("() => { applyPreset('n:' + BASE_NAME); }")
    p.keyboard.press("m"); p.keyboard.down("a"); p.wait_for_timeout(700)
    cdp = b.new_browser_cdp_session()
    now, frames = restyled(p, cdp)
    # The old page's frame: the rules asked again, and a word written that says the same.
    ev("""() => { document.getElementById('oldRule').disabled = false;
      const again = () => { el.scanStrikeValue.textContent = el.scanStrikeValue.textContent; window.__again = requestAnimationFrame(again); }; again(); }""")
    then, _ = restyled(p, cdp)
    ev("() => { cancelAnimationFrame(window.__again); document.getElementById('oldRule').remove(); }")
    p.keyboard.up("a"); p.keyboard.press("m")
    check("a note held restyles under 200 elements a frame", frames > 10 and now < 200, "%.0f a frame over %d frames" % (now, frames))
    check("null: the old rules and a word written again restyle over 500", then > 500, "%.0f a frame" % then)

    print("\n--- the marks the knobs are laid out by ---")
    wrong, states = [], [0]
    def held(where):
        states[0] += 1
        wrong.extend(where + ": " + w for w in ev(WRONG))
    held("as it opens")
    check("there are marks to hold", ev("() => document.querySelectorAll('.holds-knobs').length") > 10
          and ev("() => document.querySelectorAll('.before-knob').length") > 40)
    for size in ((1400, 900), (960, 600)):
        p.set_viewport_size({"width": size[0], "height": size[1]}); p.wait_for_timeout(300)
        for tab in ev("() => BENCH_TABS.map(([id]) => id)"):
            ev("(t) => setBenchTab(t)", tab); held("%s at %d" % (tab, size[0]))
        for sub in ev("() => FIG_SUBS.map(([s]) => s)"):
            ev("(s) => setFigSub(s)", sub); held("figure " + sub)
        for source in ev("() => MOD_CARDS.map((c) => typeof c === 'string' ? c : c.id)"):
            ev("(s) => openModCard(s)", source); held("editor " + source)
        ev("() => closeModCard()"); held("editor shut")
        ev("() => openEqEditor()")
        for band in range(5):
            ev("(k) => { eqEd.sel = k; eqShowKnobs(); }", band); held("EQ band %d" % band)
        ev("() => closeEqEditor()"); held("EQ shut")
        ev("() => setMeasureOpen(true)"); held("measure"); ev("() => setMeasureOpen(false)")
        ev("() => setPerformOpen(true)"); held("perform"); ev("() => setPerformOpen(false)")
        ev("() => setEnlarged(true)"); held("enlarged"); ev("() => setEnlarged(false)"); held("back")
    p.set_viewport_size({"width": 1400, "height": 900})
    for fx in ("delay", "plane", "eq"):
        ev("(f) => rackAdd(f)", fx); p.wait_for_timeout(100); held("a further " + fx)
    for name in ev("() => PRESETS.flatMap((s) => s[1].map((x) => x[0]))"):
        ev("(n) => applyPreset('b:' + n)", name); held(name)
    check("in %d states every parent and every neighbour is marked as the :has() had it" % states[0], wrong == [], wrong[:4])
    ev("() => document.querySelector('.before-knob').classList.remove('before-knob')")
    check("null: one mark taken off is found", len(ev(WRONG)) == 1, ev(WRONG))
    ev("() => { const box = document.querySelector('.holds-knobs'); box.classList.remove('holds-knobs'); markKnobRows(); }")
    check("and markKnobRows puts both back", ev(WRONG) == [])

    print("\n--- the cycles' tables kept ---")
    got = ev("""() => {
      const real = cycleTables; let made = 0;
      window.cycleTables = (p) => { made++; return real(p); };
      const names = PRESETS.flatMap((s) => s[1].map((x) => x[0]));
      cyclesKept.clear();
      for (const n of names) applyPreset('b:' + n);
      const first = made; made = 0;
      for (const n of names) applyPreset('b:' + n);
      const again = made; made = 0;
      const right = drawnCycle.slots.every((p, k) => JSON.stringify(real(p)) === JSON.stringify(drawnCycle.bank[k]));
      /* One point moved a little: another cycle, whose tables are its own and not the last's. */
      const pts = drawnCycle.slots[0].slice(); pts[3] += 0.01;
      const fresh = cycleTablesKept(pts), one = made;
      const own = JSON.stringify(fresh) === JSON.stringify(real(pts)) && JSON.stringify(fresh) !== JSON.stringify(drawnCycle.bank[0]);
      for (let k = 0; k < 40; k++) { const q = pts.slice(); q[5] = k / 50; cycleTablesKept(q); }
      const kept = cyclesKept.size;
      window.cycleTables = real;
      return { first, again, right, one, own, kept, sounds: names.length };
    }""")
    check("the bank loaded a second time makes no tables, the first having made some", got["again"] == 0 < got["first"], got)
    check("and what each slot plays is what its points make afresh", got["right"])
    check("null: a cycle one point different is made, and is its own", got["one"] == 1 and got["own"], got)
    check("forty strokes on, sixteen are kept", got["kept"] == 16, got["kept"])
    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print("\nall passed" if not fails else "\n%d FAILED:\n  %s" % (len(fails), "\n  ".join(fails)))
sys.exit(1 if fails else 0)
