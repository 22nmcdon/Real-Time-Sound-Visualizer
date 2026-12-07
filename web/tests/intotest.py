"""Load into Lower or Upper, and each hand's eye (7 Dec, the owner's; web/docs/lead-over-bed.md,
options 1 and 2): a lead over a bed in one instrument without setting up two hands section by
section.

What would go wrong, and what is checked for it:

- INTO A HAND, THE WRONG SOUND. Into Upper must give the upper hand every one-hand field of the
  sound as the sound has it loaded whole (the voice, the Picture, every rack module), leave the
  lower hand as it was and everything the hands share as it was, and turn Two hands on as Layer.
  Each is compared field by field with the sound loaded on its own; the null is the same
  comparison against the bed, which must find the upper hand different.
- THE TRAP. A rack module's upper fields are read only while bPlane is on: Into Upper must set
  it, so the piano's chorus and EQ are its own (their sections unlinked, the values the core is
  sent). The null: the same setup with bPlane taken out loads with those sections linked.
- INTO LOWER, THE LEAD DRAGGED WITH IT. Into Lower pins the upper hand first: from one hand, where
  the upper follows the lower, the upper keeps the old sound and the lower takes the new; the
  null is the same setup unpinned, whose upper is the new sound.
- ROUTINGS. A sound's routings come with their depths on the hand alone (modB), and the line
  under the buttons says the LFOs and Envelope are both hands'; a sound without them has no line.
- OFFERED WHERE IT MEANS SOMETHING. A two-hand preset offers only Load (picked by what it is,
  never by name); a one-hand one offers both, the null.
- ONE STEP OF UNDO, after a real press: Ctrl+Z with real keys puts back the setup to the field.
- THE EYE. Shown only with two hands. Open while a hand's Scan or Picture amount is above
  nought, on a preset's own values; a real press shuts it, taking both to nought on that hand
  alone and keeping them, the other hand untouched; a press opens it with them back; with nothing
  kept it opens on Scan 40, the Picture amount at nought (the null: the kept path gave 60). A
  value moved by a setup moves the eye. The instrument is told by the same path a hand takes:
  the face put on the hand, the slider, the face put back. One undo step a press.
- NOTHING MOVES when the eye is pressed (the owner's rule): every visible element with an id, to
  half a pixel; the null is a probe that widens one eye by six pixels, which the same measure sees.
"""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, ok, detail=""): check("null: " + name, ok, detail)

# The owner's bed, as they set it up (the study's opening).
BED = {"v": 17, "shape": "sine", "oscScan": 60, "amp": 40, "atk": 30, "dec": 600, "sus": 80, "rel": 800,
       "display": "xy", "persistence": "0.12", "timebase": 3, "midiMode": "poly", "soundWidth": 100,
       "pictureAmount": 0, "dl1.mix": 35, "ch1.mix": 30, "ph1.mix": 44, "rv1.mix": 15, "sp1.width": 150,
       "sp1.turn": 45, "sp1.swing": 200, "sp1.offset": 200}

# Each hand's sound read off a snapshot: the upper's twin where it has one, else the lower's.
HANDS = """(snap) => {
  const lower = {}, upper = {}, firsts = rackFirstsOf(rackEntriesOf(snap.rack));
  for (const [a, b] of HAND_FIELD_PAIRS) {
    const at = handFieldIn(a, firsts), twin = handFieldIn(b, firsts);
    if (at === null || !(at in snap)) continue;
    lower[a] = snap[at]; upper[a] = twin in snap ? snap[twin] : snap[at];
  }
  return { lower, upper };
}"""
DIFF = "(a, b) => Object.keys(a).filter((k) => JSON.stringify(a[k]) !== JSON.stringify(b[k]))"
# Every visible element with an id, where it is: the face moving is any of these moving.
BOXES = """() => {
  const out = {};
  for (const e of document.querySelectorAll('[id]')) {
    if (!e.offsetParent && getComputedStyle(e).position !== 'fixed') continue;
    const r = e.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    out[e.id] = [r.left, r.top, r.width, r.height, e.textContent];
  }
  return out;
}"""
# Moved: an element whose words are the same and whose box is not. A reading whose words changed
# (Scan's "48%" to "off", centred) changes its own box as it does when the knob is turned by hand;
# if that moved anything, the thing moved is caught here. The header's "edited" mark may appear,
# as it does for any change.
APPEARS = {"presetEdited"}
def moved(a, b):
    keys = (set(a) | set(b)) - APPEARS
    out = []
    for k in keys:
        if k not in a or k not in b: out.append(k); continue
        if a[k][4] != b[k][4]: continue
        if any(abs(x - y) > 0.5 for x, y in zip(a[k][:4], b[k][:4])): out.append(k)
    return sorted(out)

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = br.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.add_init_script("window.__calls = [];")
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(1500)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.wait_for_function("state.source && state.source.kind === 'host'", timeout=20000)
    p.evaluate("""() => { const call = scopeHost.call.bind(scopeHost);
      scopeHost.call = (name, ...args) => { window.__calls.push([name, ...args]); return call(name, ...args); }; }""")
    hands = lambda: p.evaluate("(f) => (eval(f))(snapshot())", HANDS)
    diff = lambda a, b: p.evaluate("([f, a, b]) => (eval(f))(a, b)", [DIFF, a, b])
    settle = lambda: p.wait_for_timeout(900)

    # A one-hand bank preset with a chorus and an EQ of its own, so the trap is exercised: by what it has, not its name.
    lead = p.evaluate("""() => { for (const [, e] of PRESETS) for (const [n, st] of e)
      if (!hasTwoHands(st) && st.chorusMix > 0 && st.eqOn) return 'b:' + n; return null; }""")
    two = p.evaluate("() => { for (const [, e] of PRESETS) for (const [n, st] of e) if (hasTwoHands(st)) return 'b:' + n; return null; }")
    # Each sound loaded whole, its hand read off it: what Into must give the hand.
    p.evaluate("(v) => applyPreset(v)", lead)
    alone = hands()["lower"]
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(bed)", BED)); settle()
    bed = p.evaluate("() => snapshot()")
    bedHands = hands()
    print("    the lead %s; a two-hand preset %s" % (lead, two))

    print("\n--- offered for a one-hand sound only ---")
    p.click("#presetBrowse"); p.wait_for_timeout(250)
    def chosen(value):
        p.evaluate("(v) => { const i = PRESETS.findIndex(([, e]) => e.some(([n]) => 'b:' + n === v)); presetSection = i; renderPresetBrowser(); }", value)
        p.click('.preset-card[data-value="%s"]' % value); p.wait_for_timeout(150)
        return p.evaluate("() => [el.presetInto.hidden, el.presetIntoLower.offsetWidth > 0, el.presetIntoUpper.offsetWidth > 0, el.presetIntoNote.hidden]")
    on_two = chosen(two)
    on_lead = chosen(lead)
    check("a two-hand preset offers only Load", on_two[0] and not on_two[1] and not on_two[2], str(on_two))
    null("a one-hand preset offers Load into Lower and Upper, with no line, as it rests on nothing shared",
         on_lead == [False, True, True, True], str(on_lead))

    print("\n--- Into Upper: the lead over the bed ---")
    undo0 = p.evaluate("() => undoHistory.undo.length")
    p.evaluate("() => { window.__calls = []; }")
    p.locator("#presetIntoUpper").click(); settle()
    got = hands(); snap = p.evaluate("() => snapshot()")
    up_wrong = diff(got["upper"], alone)
    low_wrong = diff(got["lower"], bedHands["lower"])
    check("the upper hand is the sound loaded whole, every one-hand field (%d)" % len(alone), up_wrong == [], str(up_wrong[:6]))
    null("the bed's upper hand is not that sound", len(diff(bedHands["upper"], alone)) > 10, str(diff(bedHands["upper"], alone)[:4]))
    check("the lower hand is the bed as it was", low_wrong == [], str(low_wrong[:6]))
    pairs = p.evaluate("() => HAND_FIELD_PAIRS.flat().concat(HAND_FIELD_PAIRS.map(([a, b]) => handFieldIn(a, rackFirstsOf(rackHeld)))).concat(HAND_FIELD_PAIRS.map(([a, b]) => handFieldIn(b, rackFirstsOf(rackHeld))))")
    shared = [k for k in set(bed) | set(snap) if k not in pairs and k not in ("layers", "bPlane", "mod", "modB")
              and json.dumps(bed.get(k)) != json.dumps(snap.get(k))]
    check("what the hands share is as it was: the screen, the tuning, the rack's order, the LFOs", shared == [], str(shared[:6]))
    state = p.evaluate("() => [snapshot().layers, layersOn(), snapshot().bPlane, linked('chorus'), linked('eq'), handReads(0), handReads(1)]")
    check("Two hands on as Layer, bPlane on, and the piano's chorus and EQ its own", state[:5] == ["layer", True, True, False, False], str(state))
    sent = p.evaluate("""() => { const s = window.__calls.filter((c) => c[0] === 'scopeSetup').pop();
      if (!s) return null; const d = decodeSetup(s[1]); return [d.bPlane, d['ch1.mix.b'], d['eq1.on.b'], d['ch1.mix'], d.layers]; }""")
    check("and the instrument is sent it whole: the upper hand's chorus and EQ, the lower's chorus", sent == [True, 12, True, 30, "layer"], str(sent))
    trap = p.evaluate("""() => { const s = snapshot(); delete s.bPlane; const kept = snapshot();
      hostQuietly(() => restore(s)); const r = [linked('chorus'), linked('eq')]; hostQuietly(() => restore(kept)); return r; }""")
    null("the same setup without bPlane loads the chorus and EQ linked, their upper fields unread", trap == [True, True], str(trap))

    print("\n--- one step of undo, by real keys ---")
    undo1 = p.evaluate("() => undoHistory.undo.length")
    p.locator("#presetClose").click(); p.wait_for_timeout(200)
    p.locator("#trace").click(position={"x": 5, "y": 5}); p.wait_for_timeout(100)
    p.keyboard.press("Control+z"); settle()
    back = p.evaluate("() => snapshot()")
    back_wrong = [k for k in set(bed) | set(back) if json.dumps(bed.get(k)) != json.dumps(back.get(k))]
    check("Into Upper was one step, and Ctrl+Z puts the bed back to the field", undo1 == undo0 + 1 and back_wrong == [],
          "%d steps; differs in %s" % (undo1 - undo0, back_wrong[:6]))
    null("and it was not the bed before the undo: the same comparison finds the two apart",
         len([k for k in set(bed) | set(snap) if json.dumps(bed.get(k)) != json.dumps(snap.get(k))]) > 5)

    print("\n--- Into Lower: the bed changes and the lead stays ---")
    # From one hand, where the upper follows the lower: a second one-hand preset, its shape another.
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(bed)", BED)); settle()
    other = p.evaluate("""(lead) => { for (const [, e] of PRESETS) for (const [n, st] of e)
      if (!hasTwoHands(st) && 'b:' + n !== lead && st.shape && st.shape !== 'sine') return 'b:' + n; return null; }""", lead)
    p.evaluate("(v) => applyPreset(v)", other); other_alone = hands()["lower"]
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(bed)", BED)); settle()
    p.click("#presetBrowse"); p.wait_for_timeout(250)
    chosen(other)
    p.locator("#presetIntoLower").click(); settle()
    got = hands()
    check("the lower hand is the new sound (%s)" % other, diff(got["lower"], other_alone) == [], str(diff(got["lower"], other_alone)[:6]))
    check("and the upper keeps the bed it followed, pinned", diff(got["upper"], bedHands["lower"]) == [], str(diff(got["upper"], bedHands["lower"])[:6]))
    unpinned = p.evaluate("""(f) => { const s = snapshot(), kept = snapshot();
      for (const [a, b] of HAND_FIELD_PAIRS) { const t = handFieldIn(b, rackFirstsOf(rackHeld)); if (t) delete s[t]; }
      hostQuietly(() => restore(s)); const r = (eval(f))(snapshot()); hostQuietly(() => restore(kept)); return r.upper.shape; }""", HANDS)
    null("the same setup unpinned plays the new sound in the upper hand too", unpinned == other_alone["shape"], str(unpinned))

    print("\n--- a sound's routings, on its hand, and the line that says what is shared ---")
    p.evaluate("""() => { const all = readSaved();
      all['Wobble'] = Object.assign({}, BASE_SETUP, { shape: 'ramp', mod: 'lfo1>gen.vcf@0.500' }); writeSaved(all); }""")
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(bed)", BED)); settle()
    p.evaluate("() => { presetSection = PRESETS.length; renderPresetBrowser(); }")
    p.click('.preset-card[data-value="s:Wobble"]'); p.wait_for_timeout(150)
    line = p.evaluate("() => [el.presetIntoNote.hidden, el.presetIntoNote.textContent, el.presetIntoNote.offsetHeight > 0]")
    p.locator("#presetIntoUpper").click(); settle()
    routes = p.evaluate("() => [snapshot().mod, snapshot().modB, linked('vcf')]")
    check("the saved sound's routing is the upper hand's alone: nought on the lower, its depth on the upper",
          routes[0] == "lfo1>gen.vcf@0.000" and routes[1] == "lfo1>gen.vcf@0.500" and routes[2] is False, str(routes))
    check("and the line under the buttons says its LFOs are both hands'", line[0] is False and "both hands" in line[1] and line[2], str(line))
    # A routing the bed had, on a section the loaded hand now owns: nought on that hand, the bed's depth kept.
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(Object.assign({}, bed, { mod: 'lfo2>gen.vcf@0.300' }))", BED)); settle()
    p.evaluate("(v) => loadPresetInto(v, 1)", lead); settle()
    kept_route = p.evaluate("() => [snapshot().mod, snapshot().modB]")
    check("a routing the bed had keeps its depth on the bed and is nought on the hand loaded",
          kept_route == ["lfo2>gen.vcf@0.300", "lfo2>gen.vcf@0.000"], str(kept_route))
    p.locator("#presetClose").click(); p.wait_for_timeout(200)

    print("\n--- the eye: only with two hands ---")
    p.evaluate("(v) => applyPreset(v)", lead); settle()
    one = p.evaluate("() => [layersOn(), document.getElementById('eyeHandA').offsetWidth, document.getElementById('eyeHandB').offsetWidth]")
    # A Layer preset whose upper hand reads nothing and whose lower reads: by what it is.
    layered = p.evaluate("""() => { for (const [, e] of PRESETS) for (const [n, st] of e)
      if (st.layers === 'layer' && st.oscScan > 0 && st.bScan === 0) return 'b:' + n; return null; }""")
    p.evaluate("(v) => applyPreset(v)", layered); settle()
    shown = p.evaluate("() => [layersOn(), document.getElementById('eyeHandA').offsetWidth > 0, document.getElementById('eyeHandB').offsetWidth > 0]")
    check("with one hand there is no eye; with two each hand has one", one[0] is False and one[1] == 0 and one[2] == 0 and shown == [True, True, True],
          "%s, %s" % (one, shown))
    eyes = p.evaluate("() => ['eyeHandA', 'eyeHandB'].map((id) => document.getElementById(id).getAttribute('aria-checked'))")
    check("%s: the bed's eye open, the lead's shut, read off the preset's own values" % layered, eyes == ["true", "false"], str(eyes))

    print("\n--- a press shuts it, on that hand alone, and nothing moves ---")
    before = p.evaluate("() => [handScan(0), pictureHands[0].amount, handScan(1), pictureHands[1].amount, undoHistory.undo.length]")
    # The pointer on the eye first, so what pointing shows (the info line) is shown in both measures.
    p.locator("#eyeHandA").hover(); p.wait_for_timeout(400)
    boxes0 = p.evaluate(BOXES)
    p.evaluate("() => { window.__calls = []; }")
    p.locator("#eyeHandA").click(); settle()
    after = p.evaluate("() => [handScan(0), pictureHands[0].amount, handScan(1), pictureHands[1].amount, undoHistory.undo.length, document.getElementById('eyeHandA').getAttribute('aria-checked')]")
    boxes1 = p.evaluate(BOXES)
    check("the lower hand's Scan and Picture amount to nought, the upper's as they were, and the eye shut",
          after[:4] == [0, 0, before[2], before[3]] and before[0] == 60 and after[5] == "false", "%s -> %s" % (before, after))
    check("one step of undo", after[4] == before[4] + 1, "%d -> %d" % (before[4], after[4]))
    TOLD = """() => window.__calls.filter((c) => c[0] === 'scopeClick' || (c[0] === 'scopeSlider' && ['oscScan', 'pictureAmount'].includes(c[1])))
      .map((c) => c[0] === 'scopeClick' ? c[1] : c[1] + '=' + c[2])"""
    told = p.evaluate(TOLD)
    check("the instrument told as a hand tells it, the face already on the lower hand: both sliders at nought",
          told == ["oscScan=0", "pictureAmount=0"], str(told))
    still = moved(boxes0, boxes1)
    check("nothing on the face moved, to half a pixel (%d elements)" % len(boxes0), still == [], str(still[:8]))
    probe = p.evaluate("""(f) => { const e = document.getElementById('eyeHandA'); const was = e.style.paddingRight;
      e.style.paddingRight = (parseFloat(getComputedStyle(e).paddingRight) + 6) + 'px'; const r = (eval(f))(); e.style.paddingRight = was; return r; }""", BOXES)
    null("one eye six pixels wider is seen moving the header", len(moved(boxes1, probe)) > 0, str(moved(boxes1, probe)[:4]))

    print("\n--- a press opens it with what it kept, and with nothing kept on its start ---")
    p.locator("#eyeHandA").click(); settle()
    kept = p.evaluate("() => [handScan(0), pictureHands[0].amount, document.getElementById('eyeHandA').getAttribute('aria-checked')]")
    # The bed ships at a Picture of 80 (7 Dec), so the amount kept is seen
    # coming back too; at its old nought a lost amount read the same.
    check("the lower hand's Scan back to 60 and its Picture amount to 80", kept == [60, 80, "true"], str(kept))
    p.locator("#eyeHandB").click(); settle()
    start = p.evaluate("() => [handScan(1), pictureHands[1].amount, handScan(0), document.getElementById('eyeHandB').getAttribute('aria-checked')]")
    check("the upper hand, with nothing kept, opens on Scan 40 with the Picture amount at nought, the lower untouched",
          start == [40, 0, 60, "true"], str(start))
    null("and the kept path gave 60, not the start", kept[0] != start[0], "%s against %s" % (kept[0], start[0]))
    p.keyboard.press("Control+z"); settle()
    undone = p.evaluate("() => [handScan(1), document.getElementById('eyeHandB').getAttribute('aria-checked')]")
    check("Ctrl+Z shuts it again", undone == [0, "false"], str(undone))

    print("\n--- from a Picture both hands share: its link opened, the face on the hand and back ---")
    linked_bed = dict(BED, layers="layer")
    p.evaluate("(c) => loadCode(c)", p.evaluate("(bed) => encodeSetup(bed)", linked_bed)); settle()
    was = p.evaluate("() => [linked('picture'), editLayer(), handScan(0), handScan(1)]")
    p.evaluate("() => { window.__calls = []; }")
    p.locator("#eyeHandB").click(); settle()
    told = p.evaluate(TOLD)
    now = p.evaluate("() => [linked('picture'), editLayer(), handScan(0), handScan(1)]")
    check("the upper hand's eye shut: the link opened, the face on the upper hand, the sliders, the face back",
          told == ["linkPicture", "editHandB", "oscScan=0", "pictureAmount=0", "editHandA"], str(told))
    check("and the lower hand still reads, the face still on it", was == [True, 0, 60, 60] and now == [False, 0, 60, 0], "%s -> %s" % (was, now))
    p.keyboard.press("Control+z"); settle()
    p.evaluate("() => { const s = snapshot(); delete s.bScan; s.bPictureAmount = 0; hostQuietly(() => restore(s)); }")
    linked_now = p.evaluate("() => linked('picture')")
    unlinked = p.evaluate("""() => { setControl('oscScan', 0); return [handScan(0), handScan(1)]; }""")
    null("written on a shared Picture without the link opened, Scan goes to nought in both hands", linked_now and unlinked == [0, 0],
         "%s %s" % (linked_now, unlinked))

    print("\n--- a setup that moves the values moves the eye ---")
    p.evaluate("(v) => applyPreset(v)", layered); settle()
    p.evaluate("() => { const s = snapshot(); s.bScan = 30; hostQuietly(() => restore(s)); paintHandLinks(); }"); p.wait_for_timeout(200)
    moved_eye = p.evaluate("() => document.getElementById('eyeHandB').getAttribute('aria-checked')")
    check("a setup with the upper hand's Scan at 30 opens its eye", moved_eye == "true", moved_eye)

    check("no page errors", not bad, "; ".join(bad[:3]))
    br.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("a sound loads into one hand as that hand's own, and each hand's eye says and sets whether it reads the picture")
