"""Scan String on the face (4 Dec, web/docs/scan-string.md): what the core does
with String and Pace is core/tests/pieces/scanstring.py; here, that the face
has them where the design put them, says what they are doing, sends them,
stores them and keeps each hand's.

What would go wrong, and what is checked for it:

- PLACE. Both knobs in the Picture's Advanced, under What Scan reads, which
  shows with one hand now (it hid without a split until today); knobs, not
  sliders; String nought and Pace 44 to start, the core's defaults.
- FAINT. String faint while the hand's Scan is at nought; Pace faint while
  String is too, as Spread is while Unison is off. Each class read before and
  after the value that lifts it, so neither passes by being always on or off.
- READINGS. String "off" at nought and a per cent above; Pace in hertz, the
  core's law: 0.25 at the bottom, 0.50 at 44, 1.20 at the top.
- SENT. A turn of either is a slider the instrument hears (scopeSlider with
  its id); the null, Strike untouched, sends no Strike.
- STORED. The setup carries scanString and scanPace, a code made and loaded
  brings them back, and a code from before them loads String at nought and
  Pace at 44 (the null: a code that names them does not).
- HANDS. Linked, the setup has no bScanString; the Picture unlinked and the
  upper hand edited, String writes bScanString and leaves the lower's.
- MORPH. Both are sliders the morph walks, after Input depth, where the
  core's kMorphIds has them.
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

    print("\n--- where they are ---")
    p.evaluate("() => setPictureOpen(true)"); p.wait_for_timeout(300)
    place = p.evaluate("""() => { const g = document.getElementById('scanGroup');
      return { inGroup: g.contains(el.scanString) && g.contains(el.scanPace), home: g.dataset.home,
               shown: !!g.offsetParent && !!el.scanStringRow.offsetParent && !!el.scanPaceRow.offsetParent,
               inPanel: el.picturePanel.contains(g),
               knobs: [el.scanString, el.scanPace].every((i) => i.classList.contains('knob-dial')),
               start: [el.scanString.value, el.scanPace.value], title: document.getElementById('scanTitle').textContent }; }""")
    check("String and Pace are knobs in the Picture's Advanced, under What Scan reads, shown with one hand",
          place["inGroup"] and place["home"] == "picture" and place["shown"] and place["inPanel"] and place["knobs"]
          and place["title"] == "What Scan reads", str(place))
    check("they start at String nought and Pace 44, the core's defaults", place["start"] == ["0", "44"], str(place["start"]))

    print("\n--- faint while they do nothing ---")
    def idle():
        p.evaluate("() => paintScanStringIdle()")
        return p.evaluate("() => [el.scanStringRow.classList.contains('is-idle'), el.scanPaceRow.classList.contains('is-idle'),"
                          " getComputedStyle(el.scanPaceRow).opacity]")
    def slide(id_, v):
        p.evaluate("([id, v]) => { el[id].value = String(v); el[id].dispatchEvent(new Event('input', { bubbles: true })); }", [id_, v])
        p.wait_for_timeout(120)
    slide("oscScan", 0); off = idle()
    slide("oscScan", 60); scan = idle()
    slide("scanString", 40); strung = idle()
    check("Scan at nought: String and Pace both faint", off[0] and off[1] and float(off[2]) < 0.6, str(off))
    check("Scan on, String at nought: String clear and Pace still faint", (not scan[0]) and scan[1], str(scan))
    null("String at 40: Pace is no longer faint, so the faintness was String's", (not strung[0]) and (not strung[1])
         and float(strung[2]) > 0.9, str(strung))

    print("\n--- their readings ---")
    def read(id_, v):
        slide(id_, v); return p.evaluate("(id) => el[id + 'Value'].textContent", id_)
    rs = [read("scanString", 0), read("scanString", 40), read("scanPace", 0), read("scanPace", 44), read("scanPace", 100)]
    check("String reads off at nought and a per cent above; Pace in hertz by the core's law",
          rs == ["off", "40%", "0.25 Hz", "0.50 Hz", "1.20 Hz"], str(rs))

    print("\n--- sent to the instrument ---")
    p.evaluate("() => { window.__calls = []; }")
    slide("scanString", 70); slide("scanPace", 20)
    calls = p.evaluate("() => window.__calls.filter((c) => c[0] === 'scopeSlider').map((c) => [c[1], String(c[2])])")
    check("a turn of String or Pace is a slider the instrument hears", ["scanString", "70"] in calls and ["scanPace", "20"] in calls, str(calls))
    null("Strike, untouched, was not sent", not any(c[0] == "scanStrike" for c in calls))

    print("\n--- stored ---")
    snap = p.evaluate("() => { const s = snapshot(); return [s.scanString, s.scanPace, 'bScanString' in s]; }")
    check("the setup carries String and Pace, and no upper hand's while linked", snap == [70, 20, False], str(snap))
    code = p.evaluate("() => encodeSetup(snapshot())")
    slide("scanString", 0); slide("scanPace", 44)
    p.evaluate("(c) => loadCode(c)", code); p.wait_for_timeout(500)
    back = p.evaluate("() => [el.scanString.value, el.scanPace.value]")
    check("a code made and loaded brings them back", back == ["70", "20"], str(back))
    raw = json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))
    old = dict(raw); old.pop("scanString", None); old.pop("scanPace", None)
    olds = base64.b64encode(json.dumps(old).encode()).decode().rstrip("=")
    p.evaluate("(c) => loadCode(c)", olds); p.wait_for_timeout(500)
    then = p.evaluate("() => [el.scanString.value, el.scanPace.value]")
    check("a code from before them loads String at nought and Pace at 44", then == ["0", "44"], str(then))
    null("the code that names them did not load so", back != ["0", "44"])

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

    print("\n--- the morph walks them ---")
    ids = p.evaluate("() => MORPH_IDS")
    at = ids.index("inputDepth") if "inputDepth" in ids else -1
    check("both are morph sliders, after Input depth as the core's kMorphIds has them",
          at >= 0 and ids[at + 1:at + 3] == ["scanString", "scanPace"], str(ids[at:at + 4]))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("Scan String on the face holds")
