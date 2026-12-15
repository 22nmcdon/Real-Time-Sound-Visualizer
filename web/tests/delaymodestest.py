"""The Delay's fade and shift and the Chorus's Drift (1 Dec), on the face.
What the core does with them is core/tests/pieces/delaymodes.py; here, that
the face shows them, stores them, sends them and says them. Nothing here
reads the sound, so nothing waits on it.

What would go wrong, and what is checked for it, each with its null:

- A switch that is not heard: Chorus · Drift and Even · Phosphor each drive
  their hidden menu, the setup and the instrument (a control sent, as the
  plugin hears it), and show the one pressed; the null, before the press,
  the defaults and nothing sent.
- A press that is not one step of undo, or undo that does not put it back:
  waited for by the step itself (web/README.md, the five checks that failed
  under load), counted from before the press.
- Each mode's controls shown in the other: Drift's Width on the Chorus's line
  only in Drift, where Depth was, and Copies and Wander in its rest; the
  Chorus's Depth and Feedback only in the Chorus.
- Something moving on the Chorus's line when its mode is chosen (the owner's
  rule): every box on its head, to half a pixel; the null, the Phaser opened
  above it, which moves them.
- Its lines: the Delay's says Phosphor and the shift a repeat; the Chorus's
  says drift and its copies, and "not mono-safe" from 75 per cent of Drift's
  Width and not under it (the null: 50).
- Stored wrongly: a code with every new control away from its default loads
  back so from a page left at the defaults; a code without the fields is
  Even, unshifted and the Chorus.
- Each hand's own: unlinked, the upper hand's Drift and Phosphor stored as
  bChorusMode and bDelayFade, the lower's left; linked again they are one.
- The morph: it walks the new knobs and leaves the two menus.
"""
# Since the free rack's R1 (1 Dec) a setup names each module's fields by its
# instance (`dl1.mix`), and the page's faceSetupOf reads one back in today's
# names, the face's. This suite's checks are of the face and were written in
# those names, so it reads snapshots and codes through faceSetupOf; that the
# two namings are one is core_tests.py's and schematest.py's.
import base64, json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, ok, detail=""): check("null: " + name, ok, detail)

# Every box on the Chorus's line by its place, not its name: choosing Drift swaps Depth for Width in one place.
# A cap is turned by its value, which changes its bounding box, so it is left out; a label's text is a different
# word, so a label or a reading is held by its centre and height and not its width (a reading's width changes with any
# value, Depth's 3.0 ms or Drift's 50%).
BOXES = """() => Array.from(document.querySelectorAll('#' + fxControl('chorus', '') + ' .fx-head *')).filter((n) => n.offsetParent !== null
    && !n.matches('.knob-cap, .knob-cap *, .knob-mark'))
  .map((n) => { const r = n.getBoundingClientRect(); const text = n.matches('.menu-label, .reading');
    return [Math.round((text ? r.x + r.width / 2 : r.x) * 2) / 2, Math.round(r.y * 2) / 2, text ? 0 : Math.round(r.width * 2) / 2,
            Math.round(r.height * 2) / 2]; })"""
SHOWN = """() => [fxControl('chorus', 'depth'), fxControl('chorus', 'width'), fxControl('chorus', 'feedback'), fxControl('chorus', 'copies'), fxControl('chorus', 'wander')]
  .map((id) => el[id].closest('.menu-row').offsetParent !== null)"""
NEW = "() => [el[fxControl('chorus', 'mode')].value, el[fxControl('delay', 'fade')].value, el[fxControl('delay', 'shift')].value, el[fxControl('chorus', 'width')].value, el[fxControl('chorus', 'copies')].value, el[fxControl('chorus', 'wander')].value]"
OLD = base64.b64encode(json.dumps({"v": 16, "chorusMix": 40, "delayMix": 30}).encode()).decode().rstrip("=")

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
    for fx in ("chorus", "delay"):
        p.locator(f'[data-fx-on="{fx}"]').click()
        p.wait_for_function(f"() => document.querySelector('[data-fx=\"{fx}\"]').dataset.on === '1'", timeout=10000)
    p.wait_for_function("() => undoHistory.undo.length >= 1", timeout=10000)

    print("\n--- the switches drive their menus, the setup and the instrument ---")
    read = """() => [el[fxControl('chorus', 'mode')].value, faceSetupOf(snapshot()).chorusMode, el[fxControl('delay', 'fade')].value, faceSetupOf(snapshot()).delayFade,
      Array.from(el[fxControl('chorus', 'modes')].querySelectorAll('button')).map((b) => b.getAttribute('aria-checked')),
      Array.from(el[fxControl('delay', 'fades')].querySelectorAll('button')).map((b) => b.getAttribute('aria-checked')),
      window.__calls.filter((c) => c[0] === 'scopeControl' && (c[1] === fxControl('chorus', 'mode') || c[1] === fxControl('delay', 'fade'))).map((c) => [c[1], c[2]])]"""
    p.locator('[data-fx-open="chorus"]').click(); p.wait_for_timeout(300)
    p.evaluate("() => { window.__calls = []; }")
    before = p.evaluate(read)
    shown_chorus = p.evaluate(SHOWN)
    boxes0 = p.evaluate(BOXES)
    steps0 = p.evaluate("() => undoHistory.undo.length")
    p.locator('#ch1-modes button[data-mode="drift"]').click()
    try: p.wait_for_function("(n) => undoHistory.undo.length > n", arg=steps0, timeout=10000)
    except Exception: pass  # read as nought steps below, and the check says so
    steps = p.evaluate("() => undoHistory.undo.length") - steps0
    boxes1 = p.evaluate(BOXES)
    shown_drift = p.evaluate(SHOWN)
    p.locator('[data-fx-open="delay"]').click(); p.wait_for_timeout(300)
    p.locator('#dl1-fades button[data-fade="phosphor"]').click(); p.wait_for_timeout(300)
    after = p.evaluate(read)
    check("pressing Drift and Phosphor writes each menu and the setup, shows each pressed, and tells the instrument",
          after == ["drift", "drift", "phosphor", "phosphor", ["false", "true"], ["false", "true"],
                    [["ch1-mode", "drift"], ["dl1-fade", "phosphor"]]], str(after))
    null("before the presses the Chorus and Even, and nothing sent",
         before == ["chorus", "chorus", "even", "even", ["true", "false"], ["true", "false"], []], str(before))
    check("the Chorus shows Depth and Feedback and not Drift's three", shown_chorus == [True, False, True, False, False], str(shown_chorus))
    check("Drift shows its Width where Depth was, and Copies and Wander, and not the Chorus's two",
          shown_drift == [False, True, False, True, True], str(shown_drift))
    check("nothing on the Chorus's line moved when Drift was chosen, to half a pixel", boxes0 == boxes1,
          str([(x, y) for x, y in zip(boxes0, boxes1) if x != y][:3]))  # compare: the message only; the check is boxes0 == boxes1
    p.locator('[data-fx-open="phaser"]').click(); p.wait_for_timeout(400)
    null("the Phaser opened above it moves the line's boxes, so the measure can see a move", p.evaluate(BOXES) != boxes1)
    p.locator('[data-fx-open="phaser"]').click(); p.wait_for_timeout(300)
    p.evaluate("() => undoStep(true)"); p.wait_for_timeout(400)
    undone = p.evaluate("() => [el[fxControl('delay', 'fade')].value, el[fxControl('chorus', 'mode')].value]")
    p.evaluate("() => undoStep(true)"); p.wait_for_timeout(400)
    undone2 = p.evaluate("() => [el[fxControl('delay', 'fade')].value, el[fxControl('chorus', 'mode')].value]")
    check("pressing Drift was a step of undo (%d), and undo puts the Chorus back after Phosphor" % steps,
          steps == 1 and undone == ["even", "drift"] and undone2 == ["even", "chorus"], "%s then %s" % (undone, undone2))

    print("\n--- the lines ---")
    p.evaluate("""() => { for (const [id, v] of [[fxControl('chorus', 'mode'), 'drift'], [fxControl('delay', 'fade'), 'phosphor']]) setControl(id, v);
      setControl(fxControl('delay', 'shift'), 70); setControl(fxControl('chorus', 'width'), 50); paintRack(); }""")
    p.wait_for_timeout(300)
    sums = lambda: p.evaluate("() => ['chorus', 'delay'].map((fx) => document.querySelector('[data-fx-sum=' + fx + ']').textContent)")
    half = sums()
    p.evaluate("() => { setControl(fxControl('chorus', 'width'), 80); paintRack(); }"); p.wait_for_timeout(300)
    wide = sums()
    check("the Delay's line says Phosphor and the shift a repeat", "phosphor" in wide[1] and "+7.0 Hz a repeat" in wide[1], wide[1])
    check("the Chorus's says drift and its copies, and not mono-safe at Drift's Width 80",
          wide[0].startswith("drift") and "4 copies" in wide[0] and "not mono-safe" in wide[0], wide[0])
    null("and not at 50", "drift" in half[0] and "not mono-safe" not in half[0], half[0])

    print("\n--- stored ---")
    p.evaluate("() => { setControl(fxControl('chorus', 'copies'), 6); setControl(fxControl('chorus', 'wander'), 40); setControl(fxControl('delay', 'shift'), -125); }")
    p.wait_for_timeout(200)
    code = p.evaluate("() => encodeSetup(snapshot())")
    p.evaluate("() => restore({})"); p.wait_for_timeout(300)
    was = p.evaluate(NEW)
    p.evaluate("(c) => loadCode(c)", code); p.wait_for_timeout(500)
    got = p.evaluate(NEW)
    check("a code with every new control away from its default loads back so",
          got == ["drift", "phosphor", "-125", "80", "6", "40"], str(got))
    null("from a page left at the defaults", was == ["chorus", "even", "0", "50", "4", "0"], str(was))
    p.evaluate("(c) => loadCode(c)", OLD); p.wait_for_timeout(500)
    old = p.evaluate(NEW + ".concat([el[fxControl('chorus', 'mix')].value])")
    check("a code from before them is Even, unshifted and the Chorus", old == ["chorus", "even", "0", "50", "4", "0", "40"], str(old))
    reading = p.evaluate("() => { setControl(fxControl('delay', 'shift'), -125); return el[fxControl('delay', 'shiftValue')].textContent; }")
    check("the shift reads signed hertz", reading == "−12.5 Hz", reading)

    print("\n--- each hand's own ---")
    p.evaluate("() => { restore({}); showControl('shape'); }"); p.wait_for_timeout(300)
    p.locator("#midiPoly").click(); p.locator("#midiTwoHands").click(); p.wait_for_timeout(200)
    p.locator("#midiKindKey").click(); p.wait_for_timeout(300)
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)
    for link in ("#ch1-link", "#dl1-link"): p.locator(link).click(); p.wait_for_timeout(200)
    p.locator("#editHandB").click(); p.wait_for_timeout(200)
    p.evaluate("() => { setControl(fxControl('chorus', 'mode'), 'drift'); setControl(fxControl('delay', 'fade'), 'phosphor'); setControl(fxControl('chorus', 'width'), 90); }")
    p.wait_for_timeout(200)
    own = p.evaluate("""() => { const s = faceSetupOf(snapshot()); return [s.chorusMode, s.bChorusMode, s.delayFade, s.bDelayFade, s.bDriftWidth,
      echo.drift, echoB.drift]; }""")
    check("unlinked, the upper hand's Drift and Phosphor are its own, stored as bChorusMode and bDelayFade, the lower's left",
          own == ["chorus", "drift", "even", "phosphor", 90, False, True], str(own))
    for link in ("#ch1-link", "#dl1-link"): p.locator(link).click(); p.wait_for_timeout(300)
    one = p.evaluate("() => { const s = faceSetupOf(snapshot()); return [s.bChorusMode, s.bDelayFade, echo.drift === echoB.drift, echo.phosphor === echoB.phosphor]; }")
    check("linked again they are one", one == [None, None, True, True], str(one))
    null("unlinked they differed", own[5] != own[6])
    p.evaluate("() => showControl('shape')"); p.wait_for_timeout(200)
    p.locator("#midiTwoHands").click(); p.wait_for_timeout(300)

    print("\n--- the morph ---")
    walk = p.evaluate("() => [fxControl('chorus', 'width'), fxControl('chorus', 'copies'), fxControl('chorus', 'wander'), fxControl('delay', 'shift'), fxControl('chorus', 'mode'), fxControl('delay', 'fade')].map((id) => MORPH_IDS.includes(id))")
    check("the morph walks Drift's three knobs and the shift, and leaves the two menus", walk == [True, True, True, True, False, False], str(walk))

    print("\n--- said at the smallest window ---")
    # The line is cut with an ellipsis where it runs out of room: the words up to "not mono-safe" must end inside it.
    q = b.new_page(viewport={"width": 960, "height": 600})
    q.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    q.goto(f"file://{ART}/scope.html"); q.wait_for_timeout(1500)
    if q.locator("#helpClose").is_visible(): q.locator("#helpClose").click()
    q.wait_for_function("state.source && state.source.kind === 'host'", timeout=20000)
    q.evaluate("() => { setView('bench'); setBenchTab('space'); }"); q.wait_for_timeout(300)
    q.locator('[data-fx-on="chorus"]').click(); q.wait_for_timeout(200)
    q.evaluate("() => { setControl(fxControl('chorus', 'mode'), 'drift'); setControl(fxControl('chorus', 'width'), 80); paintRack(); }"); q.wait_for_timeout(400)
    ends = """(word) => { const s = document.querySelector('[data-fx-sum=chorus]'), t = s.firstChild, i = t.textContent.indexOf(word);
      const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + word.length);
      return [r.getBoundingClientRect().right, s.getBoundingClientRect().right]; }"""
    said, last = q.evaluate(ends, "not mono-safe"), q.evaluate(ends, " Hz")
    check("at 960x600 the Chorus's line says not mono-safe inside its room: ends at %.0f of %.0f" % tuple(said), said[0] <= said[1])
    null("its last word, the rate, is cut there (%.0f of %.0f), so the measure can see a cut" % tuple(last), last[0] > last[1])
    q.close()

    check("no page errors", not bad, str(bad[:3]))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all delay and chorus mode checks passed")
