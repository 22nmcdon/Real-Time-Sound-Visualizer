"""The Plane's Chord · Each note and its Soft (30 Nov), on the face. What the
core does with them is core/tests/pieces/planemodes.py; here, that the face
sends them, stores them, shows them and says them.

What would go wrong, and what is checked for it, each with its null:

- A switch that changes its look and not the sound: a press on Each note
  writes the hidden menu, the setup's `planeMode`, and tells the instrument
  `planeMode` as a control, as the plugin hears it; Chord puts each back. The
  null is the state read before the press.
- Stored wrongly: a code made in Each note at Soft 30 loads back as Each note
  at 30 (the switch's look with it) from a page left on Chord at nought; a
  code without the fields is Chord at nought, the old Plane.
- Undo missing it: a press is one step, and undo puts Chord back.
- Each hand's own: with two hands and the Plane unlinked, the upper hand in
  Each note and the lower in Chord, stored as `bPlaneMode` and the lower's
  `planeMode`; linked again they are one (the null: unlinked, the two differ).
- Something moving when it is chosen (the owner's rule): every box on the
  Plane's line, measured before and after a press, to half a pixel; the null
  is the same measure across opening the module, which moves things.
- The switch talking about a sum in Dyad and Mono, where there is none: faint
  there, and its words on the line; not in Poly.
- The governor's step down unsaid: a real chord of eight with seven copies,
  through Mirror in Each note, played to the instrument, and the Plane's line
  says each note is bent at 1x while the budget's own word says so too; the
  null is the same chord in Chord, whose line says nothing of it.
- The morph: Soft walks between two ends; the mode, a menu, stays where it is
  set, as every menu does (the morph's note says so).
"""
# Since the free rack's R1 (1 Dec) a setup names each module's fields by its
# instance (`dl1.mix`), and the page's faceSetupOf reads one back in today's
# names, the face's. This suite's checks are of the face and were written in
# those names, so it reads snapshots and codes through faceSetupOf; that the
# two namings are one is core_tests.py's and schematest.py's.
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, ok, detail=""): check("null: " + name, ok, detail)

BOXES = """() => Array.from(document.querySelectorAll('#' + fxControl('plane', '') + ' .fx-head *')).filter((n) => n.offsetParent !== null)
  .map((n) => { const r = n.getBoundingClientRect(); return [n.id || n.className, Math.round(r.x * 2) / 2, Math.round(r.y * 2) / 2,
    Math.round(r.width * 2) / 2, Math.round(r.height * 2) / 2]; })"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(1500)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.wait_for_function("state.source && state.source.kind === 'host'", timeout=20000)
    p.evaluate("""() => { window.__calls = []; const call = scopeHost.call.bind(scopeHost);
      scopeHost.call = (name, ...args) => { window.__calls.push([name, ...args]); return call(name, ...args); }; }""")
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)
    # Custom's bends, where the switch acts (1 Dec: a fresh setup is Spin, which acts on each note by design).
    p.evaluate("() => { el[fxControl('plane', 'type')].value = 'custom'; el[fxControl('plane', 'type')].dispatchEvent(new Event('change')); }"); p.wait_for_timeout(200)
    p.locator('[data-fx-on="plane"]').click()
    # Switching the Plane on is a step of its own: waited for, so the press
    # below is a step alone and undo of it is undo of the press, not of both.
    p.wait_for_function("() => undoHistory.undo.length >= 1", timeout=10000)

    print("\n--- the switch drives the menu, the setup and the instrument ---")
    read = """() => [el[fxControl('plane', 'mode')].value, faceSetupOf(snapshot()).planeMode, Array.from(el[fxControl('plane', 'modes')].querySelectorAll('button')).map((b) => b.getAttribute('aria-checked')),
      window.__calls.filter((c) => c[0] === 'scopeControl' && c[1] === fxControl('plane', 'mode')).map((c) => c[2])]"""
    before = p.evaluate(read)
    p.evaluate("() => { window.__calls = []; }")
    boxes0 = p.evaluate(BOXES)
    steps0 = p.evaluate("() => undoHistory.undo.length")
    p.locator('#pl1-modes button[data-mode="each"]').click(); p.wait_for_timeout(500)
    after = p.evaluate(read)
    boxes1 = p.evaluate(BOXES)
    check("pressing Each note writes the menu and the setup, shows it pressed, and tells the instrument",
          after == ["each", "each", ["false", "true"], ["each"]], str(after))
    null("before the press it was Chord, and nothing was sent", before[:3] == ["chord", "chord", ["true", "false"]], str(before))
    check("nothing on the Plane's line moved when it was chosen, to half a pixel", boxes0 == boxes1,
          str([(x, y) for x, y in zip(boxes0, boxes1) if x != y][:4]))  # compare: the message only; the check is boxes0 == boxes1
    # Waited for by the step itself, not a fixed time. Until 1 Dec this read
    # the history 500 ms after the press, against a change that is a step once
    # it has held still for 400 ms (UNDO_SETTLE) - but watchUndo looks only
    # every 120 ms, first to see the change and then to see it has held, so
    # the step lands 400 to 640 ms after the press, and a read at 500 found
    # none in one run of two or three. The undo itself was always right.
    try: p.wait_for_function("(n) => undoHistory.undo.length > n", arg=steps0, timeout=10000)
    except Exception: pass  # read as nought steps below, and the check says so
    steps = p.evaluate("() => undoHistory.undo.length") - steps0
    p.evaluate("() => undoStep(true)"); p.wait_for_timeout(400)
    undone = p.evaluate(read)
    check("the press was a step of undo, and undo puts Chord back", steps == 1 and undone[0] == "chord" and undone[1] == "chord",
          "%d steps, %s" % (steps, undone[:2]))
    # The null needs the Plane off: an off module's line shows only its head,
    # and opening it lays out its main knobs, which moves the line's boxes; an
    # on one's head does not move when it opens. Until 1 Dec the undo above
    # switched it off unasked - the switch and the press, 300 ms apart, were
    # one step - so the null was red only by that accident. Switched off here.
    p.locator('[data-fx-on="plane"]').click()
    p.wait_for_function("() => document.querySelector('#' + fxControl('plane', '') + '').dataset.on === '0'", timeout=10000)
    # Waited for by what it does, not by a fixed time: under the pool's load 400 ms was too soon.
    p.locator('[data-fx-open="plane"]').click()
    p.wait_for_function("() => !document.querySelector('#' + fxControl('plane', '') + ' .fx-rest').hidden && document.querySelector('#' + fxControl('plane', '') + '').dataset.open !== undefined")
    p.wait_for_timeout(300)
    opened = p.evaluate(BOXES)
    null("opening the module does move the line's boxes, so the measure can see a move", opened != boxes1)

    print("\n--- stored in a code, Soft with it ---")
    p.locator('#pl1-modes button[data-mode="each"]').click(); p.wait_for_timeout(200)
    p.evaluate("() => { el[fxControl('plane', 'soft')].value = '30'; el[fxControl('plane', 'soft')].dispatchEvent(new Event('input')); }"); p.wait_for_timeout(200)
    code = p.evaluate("() => encodeSetup(snapshot())")
    p.locator('#pl1-modes button[data-mode="chord"]').click()
    p.evaluate("() => { el[fxControl('plane', 'soft')].value = '0'; el[fxControl('plane', 'soft')].dispatchEvent(new Event('input')); }"); p.wait_for_timeout(200)
    was = p.evaluate("() => [el[fxControl('plane', 'mode')].value, el[fxControl('plane', 'soft')].value]")
    p.evaluate("(c) => loadCode(c)", code); p.wait_for_timeout(600)
    back = p.evaluate("() => [el[fxControl('plane', 'mode')].value, el[fxControl('plane', 'soft')].value, el[fxControl('plane', 'softValue')].textContent, faceSetupOf(snapshot()).planeMode, faceSetupOf(snapshot()).planeSoft, "
                      "el[fxControl('plane', 'modes')].querySelector('[data-mode=\"each\"]').getAttribute('aria-checked')]")
    check("a code made in Each note at Soft 30 loads back as Each note at 30, the switch with it",
          back == ["each", "30", "30%", "each", 30, "true"], str(back))
    null("from a page left on Chord at nought", was == ["chord", "0"], str(was))
    old = p.evaluate("""() => { loadCode(encodeSetup(Object.fromEntries(Object.entries(faceSetupOf(snapshot())).filter(([k]) => k !== 'planeMode' && k !== 'planeSoft'))));
      return [el[fxControl('plane', 'mode')].value, el[fxControl('plane', 'soft')].value]; }""")
    check("a code without the fields is Chord at nought, the Plane as it was", old == ["chord", "0"], str(old))

    print("\n--- each hand its own ---")
    p.evaluate("() => showControl('shape')"); p.wait_for_timeout(200)
    p.locator("#midiPoly").click(); p.locator("#midiTwoHands").click(); p.wait_for_timeout(200)
    p.locator("#midiKindKey").click(); p.wait_for_timeout(300)
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)
    if p.evaluate("() => el[fxControl('plane', 'mirror')].value") == "0":
        p.evaluate("() => { el[fxControl('plane', 'mirror')].value = '3'; el[fxControl('plane', 'mirror')].dispatchEvent(new Event('change')); }")
    p.evaluate("() => { el[fxControl('plane', 'mode')].value = 'chord'; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change')); }")
    p.locator("#pl1-link").click(); p.wait_for_timeout(200)
    p.locator("#editHandB").click(); p.wait_for_timeout(200)
    p.locator('#pl1-modes button[data-mode="each"]').click(); p.wait_for_timeout(300)
    own = p.evaluate("() => { const s = faceSetupOf(snapshot()); return [s.planeMode, s.bPlaneMode, plane.mode, planeB.mode]; }")
    check("unlinked, the upper hand in Each note and the lower in Chord, stored apart", own == ["chord", "each", "chord", "each"], str(own))
    p.locator("#pl1-link").click(); p.wait_for_timeout(300)
    one = p.evaluate("() => { const s = faceSetupOf(snapshot()); return [s.planeMode, s.bPlaneMode, plane.mode, planeB.mode]; }")
    check("linked again they are one: the hand on the face copied over the other", one[2] == one[3] and one[1] is None, str(one))
    null("unlinked they differed", own[2] != own[3])
    # One hand again, from Play's band, where the switch is.
    p.evaluate("() => showControl('shape')"); p.wait_for_timeout(200)
    p.locator("#midiTwoHands").click(); p.wait_for_timeout(300)
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)

    print("\n--- Dyad and Mono ---")
    p.evaluate("() => el.midiDyad.click()"); p.wait_for_timeout(700)
    dyad = p.evaluate("() => [el[fxControl('plane', 'modeRow')].dataset.moot || '', document.querySelector('[data-fx-sum=plane]').textContent]")
    p.evaluate("() => el.midiPoly.click()"); p.wait_for_timeout(700)
    poly = p.evaluate("() => [el[fxControl('plane', 'modeRow')].dataset.moot || '', document.querySelector('[data-fx-sum=plane]').textContent]")
    p.evaluate("() => { el[fxControl('plane', 'mode')].value = 'each'; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change')); }")
    p.evaluate("() => el.midiDyad.click()"); p.wait_for_timeout(700)
    dyadEach = p.evaluate("() => [el[fxControl('plane', 'modeRow')].dataset.moot || '', document.querySelector('[data-fx-sum=plane]').textContent]")
    check("in Dyad the switch is faint, and in Each note the line says each note is the chord there",
          dyad[0] == "1" and dyadEach[0] == "1" and "each note is the chord in Dyad" in dyadEach[1], "%s, %s" % (dyad, dyadEach))
    null("in Poly it is not faint", poly[0] == "", str(poly))
    p.evaluate("() => el.midiPoly.click()"); p.wait_for_timeout(300)

    print("\n--- the governor's step down, said ---")
    def chord_line(mode):
        p.evaluate("""(m) => { el[fxControl('plane', 'mode')].value = m; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change'));
          el[fxControl('plane', 'mirror')].value = '3'; el[fxControl('plane', 'mirror')].dispatchEvent(new Event('change'));
          el.shape.value = 'ramp'; el.shape.dispatchEvent(new Event('change'));
          el.oscUnison.value = '7'; el.oscUnison.dispatchEvent(new Event('change')); }""", mode)
        p.wait_for_timeout(300)
        notes = [48, 51, 55, 58, 62, 65, 69, 72]
        for n in notes: p.evaluate("(n) => scopeHost.midi([0x90, n, 100])", n)
        p.wait_for_timeout(1200)
        got = p.evaluate("() => [genBudget() && genBudget().eachLate, document.querySelector('[data-fx-sum=plane]').textContent, budgetSaid(genBudget(), false)]")
        for n in notes: p.evaluate("(n) => scopeHost.midi([0x80, n, 0])", n)
        p.wait_for_timeout(600)
        return got
    each = chord_line("each")
    check("a chord of eight with seven copies in Each note is bent at 1x, and the Plane's line and the budget's word say so",
          each[0] is True and "each note at 1×" in each[1] and "each note bent at 1×" in each[2], str(each))
    chord = chord_line("chord")
    null("the same chord in Chord says nothing of it", not chord[0] and "1×" not in chord[1], str(chord))

    print("\n--- the morph: Soft walks, the mode stays ---")
    p.evaluate("""() => { el[fxControl('plane', 'mode')].value = 'chord'; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change'));
      el[fxControl('plane', 'soft')].value = '0'; el[fxControl('plane', 'soft')].dispatchEvent(new Event('input')); morphStore('a');
      el[fxControl('plane', 'mode')].value = 'each'; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change'));
      el[fxControl('plane', 'soft')].value = '80'; el[fxControl('plane', 'soft')].dispatchEvent(new Event('input')); morphStore('b');
      el[fxControl('plane', 'mode')].value = 'chord'; el[fxControl('plane', 'mode')].dispatchEvent(new Event('change')); }""")
    walked = []
    for t in (0, 0.25, 0.75, 1):
        p.evaluate("(t) => { state.morphPos = t; morph.applied = null; morphStep(); }", t)
        walked.append(p.evaluate("() => [Number(el[fxControl('plane', 'soft')].value), el[fxControl('plane', 'mode')].value]"))
    check("Soft walks between the ends, nought to 80", [w[0] for w in walked] == [0, 20, 60, 80], str(walked))
    check("and the mode stays where it was set, as every menu does", all(w[1] == "chord" for w in walked), str(walked))

    print("\n--- words ---")
    words = p.evaluate("() => [CONTROL_WORDS[fxControl('plane', 'modes')] && CONTROL_WORDS[fxControl('plane', 'modes')][1], CONTROL_WORDS[fxControl('plane', 'soft')] && CONTROL_WORDS[fxControl('plane', 'soft')][1]]")
    check("the switch and Soft have their info line's words", all(w and len(w) <= 150 for w in words) and "Fold act sooner" in words[1],
          str(words))

    check("no page errors", not bad, str(bad[:3]))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all plane mode checks passed")
