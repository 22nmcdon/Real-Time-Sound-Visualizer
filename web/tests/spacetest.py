"""Space (30 Nov), on the face: the rack's second module. What the core does
with it is core/tests/pieces/space.py; here, that the face shows it, stores
it, switches it and says it.

What would go wrong, and what is checked for it, each with its null:

- In the wrong place: after the Plane and before the EQ, as Plane::step runs
  it (racktest.py holds the whole order).
- A switch that is not a view over the values: off takes Width, Turn, Swing
  and Offset to rest and keeps what they were; on puts those back - not the
  start, so they are set away from it first; and with nothing kept on gives
  its start, Width 130. The null is the values read before the switch.
- Stored wrongly: a code made with every control away from rest loads back
  so from a page left at rest; a code without the fields is Space at rest.
- Each hand's own: unlinked, the upper hand's Turn stored as `bSpaceTurn`
  and the lower's left; linked again they are one.
- Its line: the comb said with an Offset and "not mono-safe" with the whole
  rotation, the line's whole sentence its title; the drawing turns with the
  Turn (the null: Swing in, which moves the Swing's reach and not the figure,
  leaves the figure's path as it was).
- The menu and the switch never heard: Swing in and the whole rotation sent
  to the instrument as controls, as the plugin hears them.
- Something moving when the menu or the switch is chosen (the owner's rule):
  every box on Space's line, to half a pixel.
- The Turn not a destination: it carries gen.spaceTurn, and the matrix knows
  it, as the screen's rotation did.
- The Plane's older moves: hidden for a sound that has none, shown for the
  owner's own code, which scales, with its Scale X and Y as the code has them
  (the null is the base, where they are hidden).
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

BOXES = """() => Array.from(document.querySelectorAll('#' + fxControl('space', '') + ' .fx-head *')).filter((n) => n.offsetParent !== null)
  .map((n) => { const r = n.getBoundingClientRect(); return [n.id || n.className, Math.round(r.x * 2) / 2, Math.round(r.y * 2) / 2,
    Math.round(r.width * 2) / 2, Math.round(r.height * 2) / 2]; })"""
OWNER = base64.b64encode(json.dumps({"v": 15, "oscScan": 100, "midiMode": "poly", "pictureAmount": 96, "planeOS": 4,
                                     "planeTwist": 15, "planeSnap": 6, "planeScaleX": 77, "planeScaleY": 63}).encode()).decode().rstrip("=")
VALUES = "() => [fxControl('space', 'width'), fxControl('space', 'turn'), fxControl('space', 'swing'), fxControl('space', 'offset')].map((id) => el[id].value)"
FOUR = "...[fxControl('space', 'width'), fxControl('space', 'turn'), fxControl('space', 'swing'), fxControl('space', 'offset')].map((id) => el[id].value)"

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

    print("\n--- its place ---")
    order = p.evaluate("() => Array.from(document.querySelectorAll('#rackList > .fx-module')).map((m) => m.dataset.fx)")
    check("Space is after the Plane and before the EQ", order[:3] == ["plane", "space", "eq"], str(order))

    print("\n--- the switch is a view over its values ---")
    rest = p.evaluate(VALUES)
    p.locator('[data-fx-on="space"]').click(); p.wait_for_timeout(300)
    start = p.evaluate(VALUES)
    check("with nothing kept, on gives its start: Width 130 and the rest at rest", start == ["130", "0", "0", "0"], str(start))
    null("at rest before it was pressed", rest == ["100", "0", "0", "0"], str(rest))
    p.evaluate("""() => { for (const [id, v] of [[fxControl('space', 'width'), 140], [fxControl('space', 'turn'), 20], [fxControl('space', 'swing'), 30], [fxControl('space', 'offset'), 50]]) {
      el[id].value = String(v); el[id].dispatchEvent(new Event('input')); } }""")
    p.wait_for_timeout(200)
    p.locator('[data-fx-on="space"]').click(); p.wait_for_timeout(300)
    off = p.evaluate("() => [" + FOUR + ", document.querySelector('#' + fxControl('space', '') + '').dataset.on]")
    p.locator('[data-fx-on="space"]').click(); p.wait_for_timeout(300)
    back = p.evaluate(VALUES)
    check("off takes all four to rest", off[:4] == ["100", "0", "0", "0"] and off[4] == "0", str(off))
    check("and on puts back what they were, not the start", back == ["140", "20", "30", "50"], str(back))

    print("\n--- its line, its drawing ---")
    p.evaluate("() => { el[fxControl('space', 'full')].checked = true; el[fxControl('space', 'full')].dispatchEvent(new Event('change')); paintRack(); }")
    p.wait_for_timeout(300)
    line = p.evaluate("() => { const s = document.querySelector('[data-fx-sum=space]'); return [s.textContent, s.title]; }")
    check("the line says the comb, and that the whole rotation is not mono-safe, and the whole of it is its title",
          "a comb in mono" in line[0] and "not mono-safe" in line[0] and line[1] == line[0], str(line))
    p.evaluate("() => { el[fxControl('space', 'full')].checked = false; el[fxControl('space', 'full')].dispatchEvent(new Event('change')); }")
    p.locator('[data-fx-open="space"]').click(); p.wait_for_timeout(300)
    fig = lambda: p.evaluate("() => el[fxControl('space', 'figure')].querySelector('.sp-fig').getAttribute('d')")
    f0 = fig()
    p.evaluate("() => { el[fxControl('space', 'sync')].value = '2'; el[fxControl('space', 'sync')].dispatchEvent(new Event('change')); }"); p.wait_for_timeout(200)
    f1 = fig()
    p.evaluate("() => { el[fxControl('space', 'turn')].value = '-30'; el[fxControl('space', 'turn')].dispatchEvent(new Event('input')); }"); p.wait_for_timeout(200)
    f2 = fig()
    check("the drawing turns with the Turn", f2 != f1, "")
    null("Swing in, which moves the Swing and not the figure, leaves the figure's path as it was", f1 == f0)

    print("\n--- the menu and the switch reach the instrument, and nothing moves ---")
    p.evaluate("() => { window.__calls = []; }")
    boxes0 = p.evaluate(BOXES)
    p.locator("#sp1-sync").select_option("4"); p.wait_for_timeout(200)
    p.locator("#sp1-full").check(); p.wait_for_timeout(300)
    boxes1 = p.evaluate(BOXES)
    sent = p.evaluate("() => window.__calls.filter((c) => c[0] === 'scopeControl' && (c[1] === fxControl('space', 'sync') || c[1] === fxControl('space', 'full'))).map((c) => [c[1], c[2]])")
    check("Swing in and the whole rotation are sent to the instrument as controls", ["sp1-sync", "4"] in sent and ["sp1-full", True] in sent,
          str(sent))
    check("and nothing on Space's line moved when they were chosen, to half a pixel", boxes0 == boxes1,
          str([(x, y) for x, y in zip(boxes0, boxes1) if x != y][:3]))  # compare: the message only; the check is boxes0 == boxes1
    # The null: the Plane opened above it pushes Space's line down, which the measure must see.
    p.locator('[data-fx-open="plane"]').click(); p.wait_for_timeout(400)
    null("the Plane opened above it moves the line's boxes, so the measure can see a move", p.evaluate(BOXES) != boxes1)
    p.locator('[data-fx-open="plane"]').click(); p.wait_for_timeout(300)

    print("\n--- stored ---")
    code = p.evaluate("() => encodeSetup(snapshot())")
    p.evaluate("() => restore({})"); p.wait_for_timeout(300)
    was = p.evaluate("() => [" + FOUR + ", el[fxControl('space', 'sync')].value, el[fxControl('space', 'full')].checked]")
    p.evaluate("(c) => loadCode(c)", code); p.wait_for_timeout(500)
    got = p.evaluate("() => [" + FOUR + ", el[fxControl('space', 'sync')].value, el[fxControl('space', 'full')].checked, faceSetupOf(snapshot()).spaceTurn]")
    check("a code with every control away from rest loads back so", got == ["140", "-30", "30", "50", "4", True, -30], str(got))
    null("from a page left at rest", was == ["100", "0", "0", "0", "", False], str(was))

    print("\n--- each hand's own ---")
    p.evaluate("() => { restore({}); showControl('shape'); }"); p.wait_for_timeout(300)
    p.locator("#midiPoly").click(); p.locator("#midiTwoHands").click(); p.wait_for_timeout(200)
    p.locator("#midiKindKey").click(); p.wait_for_timeout(300)
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)
    p.locator("#sp1-link").click(); p.wait_for_timeout(200)
    p.locator("#editHandB").click(); p.wait_for_timeout(200)
    p.evaluate("() => { el[fxControl('space', 'turn')].value = '25'; el[fxControl('space', 'turn')].dispatchEvent(new Event('input')); }"); p.wait_for_timeout(200)
    own = p.evaluate("() => { const s = faceSetupOf(snapshot()); return [s.spaceTurn, s.bSpaceTurn, echo.spTurn, echoB.spTurn]; }")
    check("unlinked, the upper hand's Turn is its own and stored as bSpaceTurn, the lower's left", own == [0, 25, 0, 25], str(own))
    p.locator("#sp1-link").click(); p.wait_for_timeout(300)
    one = p.evaluate("() => { const s = faceSetupOf(snapshot()); return [s.bSpaceTurn, echo.spTurn, echoB.spTurn]; }")
    check("linked again they are one", one[0] is None and one[1] == one[2], str(one))
    null("unlinked they differed", own[2] != own[3])
    p.evaluate("() => showControl('shape')"); p.wait_for_timeout(200)
    p.locator("#midiTwoHands").click(); p.wait_for_timeout(300)

    print("\n--- the Turn is a destination ---")
    dest = p.evaluate("""() => [document.querySelector('#' + fxControl('space', 'turn') + '').closest('[data-mod-dest]').dataset.modDest,
      MOD_DESTS.has('gen.spaceTurn'), (GEN_DESTS.find((d) => d.id === 'gen.spaceTurn') || {}).slot]""")
    # On Space's instance's place since the free rack's R1 (the core's slot::rack(kRackSpace, 0)); 40 was its slot before.
    check("Space's Turn carries gen.spaceTurn, which the matrix knows, at the core's slot 45", dest == ["gen.spaceTurn", True, 45], str(dest))

    print("\n--- the Plane's older moves ---")
    p.evaluate("() => { restore({}); setBenchTab('space'); }"); p.wait_for_timeout(300)
    base = p.evaluate("() => el[fxControl('plane', 'old')].hidden")
    p.evaluate("(c) => loadCode(c)", OWNER); p.wait_for_timeout(500)
    owner = p.evaluate("() => [el[fxControl('plane', 'old')].hidden, el[fxControl('plane', 'scaleX')].value, el[fxControl('plane', 'scaleY')].value]")
    check("the owner's code shows the Plane's older moves, its Scale X and Y as the code has them", owner == [False, "77", "63"], str(owner))
    null("the base hides them", base is True, str(base))

    check("no page errors", not bad, str(bad[:3]))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all space checks passed")
