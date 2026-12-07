"""Scan String on the face (4 Dec, web/docs/scan-string.md): what the core does
with String is core/tests/pieces/scanstring.py; here, that the face has it
where the design put it, says what it is doing, sends it, stores it and keeps
each hand's. One knob since 7 Dec (the owner's): its Pace went from the face
and the setup, fixed in the core's law, so the checks that were Pace's are
checks that it is gone.

What would go wrong, and what is checked for it:

- PLACE. String a knob in the Picture's Advanced, under What Scan reads,
  which shows with one hand; nought to start, the core's default. No Pace
  anywhere on the page (null: the same lookup finds String), and String's row
  one line, the height of its knob row, so what is under it stands where it
  stood with two knobs beside each other (null: the row with a second knob
  under the first, as an unwrapped Pace would have stood, is taller).
- FAINT. String faint while the hand's Scan is at nought, as Spread is while
  Unison is off; read before and after the value that lifts it, so it passes
  neither by being always on nor always off.
- READINGS. String "off" at nought and a per cent above.
- SENT. A turn of String is a slider the instrument hears (scopeSlider with
  its id); the null, Strike untouched, sends no Strike; and nothing sends a
  Pace.
- STORED. The setup carries scanString and no scanPace (null: the same
  lookup finds scanString), a code made and loaded brings String back, a code
  from before it loads String at nought (the null: the code that names it does
  not), and a code from testing's two knobs, naming scanPace and bScanPace,
  loads its String and keeps neither.
- HANDS. Linked, the setup has no bScanString; the Picture unlinked and the
  upper hand edited, String writes bScanString and leaves the lower's.
- MORPH. String is a slider the morph walks, after Input depth, where the
  core's kMorphIds has it, and Pace is not.
"""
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

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    # SCOPE_PAGE: another copy of the page, for a mutation pass.
    p.goto("file://" + os.environ.get("SCOPE_PAGE", f"{ART}/scope.html")); p.wait_for_timeout(1500)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.wait_for_function("state.source && state.source.kind === 'host'", timeout=20000)
    p.evaluate("""() => { window.__calls = []; const call = scopeHost.call.bind(scopeHost);
      scopeHost.call = (name, ...args) => { window.__calls.push([name, ...args]); return call(name, ...args); }; }""")

    print("\n--- where it is ---")
    p.evaluate("() => setPictureOpen(true)"); p.wait_for_timeout(300)
    place = p.evaluate("""() => { const g = document.getElementById('scanGroup');
      return { inGroup: g.contains(el.scanString), home: g.dataset.home,
               shown: !!g.offsetParent && !!el.scanStringRow.offsetParent,
               inPanel: el.picturePanel.contains(g), knob: el.scanString.classList.contains('knob-dial'),
               start: el.scanString.value, title: document.getElementById('scanTitle').textContent }; }""")
    check("String is a knob in the Picture's Advanced, under What Scan reads, shown with one hand",
          place["inGroup"] and place["home"] == "picture" and place["shown"] and place["inPanel"] and place["knob"]
          and place["title"] == "What Scan reads", str(place))
    check("it starts at nought, the core's default", place["start"] == "0", str(place["start"]))
    gone = p.evaluate("""() => ['scanPace', 'scanPaceRow', 'scanPaceValue'].map((id) => !!document.getElementById(id))
                                 .concat([!!document.querySelector('[for="scanPace"]'), 'scanPace' in el])""")
    check("no Pace anywhere on the page: no knob, row, reading or label", not any(gone), str(gone))
    null("the same lookup finds String", p.evaluate("() => !!document.getElementById('scanString') && !!document.querySelector('[for=\"scanString\"]')"))
    rows = p.evaluate("""() => { const k = document.querySelector('#scanGroup .scan-string-knobs');
      const one = () => k.getBoundingClientRect().height;
      const alone = one(), row = el.scanStringRow.getBoundingClientRect().height;
      const copy = el.scanStringRow.cloneNode(true); copy.removeAttribute('id'); copy.style.flexBasis = '100%';
      k.appendChild(copy); const two = one(); copy.remove();
      return [alone, row, two]; }""")
    check("String's row is one line, the height of its knob row, as the two knobs side by side were",
          abs(rows[0] - rows[1]) < 0.5 and rows[1] > 20, str(rows))
    null("a second knob on a line of its own under it makes the row taller", rows[2] > rows[0] + 10, str(rows))

    print("\n--- faint while it does nothing ---")
    def idle():
        p.evaluate("() => paintScanStringIdle()")
        return p.evaluate("() => [el.scanStringRow.classList.contains('is-idle'), getComputedStyle(el.scanStringRow).opacity]")
    def slide(id_, v):
        p.evaluate("([id, v]) => { el[id].value = String(v); el[id].dispatchEvent(new Event('input', { bubbles: true })); }", [id_, v])
        p.wait_for_timeout(120)
    slide("oscScan", 0); off = idle()
    slide("oscScan", 60); scan = idle()
    slide("scanString", 40); strung = idle()
    check("Scan at nought: String faint", off[0] and float(off[1]) < 0.6, str(off))
    check("Scan on: String clear, at nought and turned up", (not scan[0]) and float(scan[1]) > 0.9 and (not strung[0])
          and float(strung[1]) > 0.9, str([scan, strung]))

    print("\n--- its reading ---")
    def read(id_, v):
        slide(id_, v); return p.evaluate("(id) => el[id + 'Value'].textContent", id_)
    rs = [read("scanString", 0), read("scanString", 40)]
    check("String reads off at nought and a per cent above", rs == ["off", "40%"], str(rs))

    print("\n--- sent to the instrument ---")
    p.evaluate("() => { window.__calls = []; }")
    slide("scanString", 70)
    calls = p.evaluate("() => window.__calls.filter((c) => c[0] === 'scopeSlider').map((c) => [c[1], String(c[2])])")
    check("a turn of String is a slider the instrument hears", ["scanString", "70"] in calls, str(calls))
    null("Strike, untouched, was not sent", not any(c[0] == "scanStrike" for c in calls))
    # Every range in What Scan reads turned, and what the instrument hears from them: String, and nothing that is Pace's.
    p.evaluate("""() => { window.__calls = []; for (const r of document.querySelectorAll('#scanGroup input[type=range]')) {
      r.value = String(Number(r.value) === 30 ? 31 : 30); r.dispatchEvent(new Event('input', { bubbles: true })); } }""")
    p.wait_for_timeout(150)
    sent = p.evaluate("() => window.__calls.filter((c) => c[0] === 'scopeSlider').map((c) => c[1])")
    check("every range in What Scan reads turned sends String's slider and no Pace", "scanString" in sent
          and not any("Pace" in s for s in sent), str(sent))
    slide("scanString", 70)

    print("\n--- stored ---")
    snap = p.evaluate("() => { const s = snapshot(); return ['scanString' in s, s.scanString, ['scanPace', 'bScanPace'].some((k) => k in s), 'bScanString' in s]; }")
    check("the setup carries String and no Pace, and no upper hand's while linked", snap == [True, 70, False, False], str(snap))
    null("the same lookup finds scanString in it", snap[0])
    fields = p.evaluate("() => ['scanPace', 'bScanPace'].filter((k) => k in SETUP_FIELDS).concat(['scanString', 'bScanString'].filter((k) => !(k in SETUP_FIELDS)))")
    check("the table of fields has scanString and bScanString and no Pace", fields == [], str(fields))
    code = p.evaluate("() => encodeSetup(snapshot())")
    slide("scanString", 0)
    p.evaluate("(c) => loadCode(c)", code); p.wait_for_timeout(500)
    back = p.evaluate("() => el.scanString.value")
    check("a code made and loaded brings String back", back == "70", str(back))
    raw = json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))
    old = dict(raw); old.pop("scanString", None)
    enc = lambda d: base64.b64encode(json.dumps(d).encode()).decode().rstrip("=")
    p.evaluate("(c) => loadCode(c)", enc(old)); p.wait_for_timeout(500)
    then = p.evaluate("() => el.scanString.value")
    check("a code from before it loads String at nought", then == "0", str(then))
    null("the code that names it did not load so", back != "0")
    # A code from testing's two knobs (4 to 7 Dec): its Pace is read by nothing, and does not come back out.
    two = dict(raw, scanString=55, scanPace=100, bScanPace=0)
    p.evaluate("(c) => loadCode(c)", enc(two)); p.wait_for_timeout(500)
    kept = p.evaluate("() => { const s = snapshot(); return [el.scanString.value, ['scanPace', 'bScanPace'].some((k) => k in s)]; }")
    check("a code naming scanPace and bScanPace loads its String and keeps neither", kept == ["55", False], str(kept))

    print("\n--- each hand's own ---")
    p.evaluate("() => { setPictureOpen(false); showControl('shape'); }"); p.wait_for_timeout(200)
    p.locator("#midiPoly").click(); p.locator("#midiTwoHands").click(); p.wait_for_timeout(200)
    p.locator("#midiKindKey").click(); p.wait_for_timeout(300)
    slide("oscScan", 60); slide("scanString", 30)
    linked_ = p.evaluate("() => { const s = snapshot(); return [s.scanString, 'bScanString' in s, linked('picture')]; }")
    p.evaluate("() => { setLink('picture', false); midi.layers.edit = 1; syncLayerPanel(); }"); p.wait_for_timeout(200)
    slide("scanString", 80)
    own = p.evaluate("() => { const s = snapshot(); return [s.scanString, s.bScanString, linked('picture'), pictureHands.map((h) => h.string)]; }")
    check("linked, String is one value and the setup names no upper hand's", linked_ == [30, False, True], str(linked_))
    check("unlinked, the upper hand's String is its own: bScanString 80, the lower's 30 kept", own[0] == 30 and own[1] == 80
          and own[3] == [30, 80], str(own))

    print("\n--- the morph walks it ---")
    ids = p.evaluate("() => MORPH_IDS")
    at = ids.index("inputDepth") if "inputDepth" in ids else -1
    check("String is a morph slider, after Input depth as the core's kMorphIds has it, and Pace is not",
          at >= 0 and ids[at + 1] == "scanString" and "scanPace" not in ids, str(ids[at:at + 3]))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("Scan String on the face holds")
