"""The modulation row (G5a of web/docs/the-face-second-pass.md): a card per
source across the window, each drawing its source; the drawn editors; and
Routings, with a switch per source and the fade.

What would go wrong, and what is checked for it:

- the row in the wrong place, or the old strip still in the screen's column:
  the row must run under both the screen's column and the tabs, from the
  screen's left to the tabs' right, over the Picture section, with Routings
  and its count in the right-hand corner. The null is the screen's column,
  which held the cards until G5a and runs under the screen only;
- a fourth card that is only a label: the Photocell's card must be there
  with the photocell off, and a routing made from it - a real drag onto a
  knob - must move the control. Its null is the same routing with the
  reticle in the dark, where it reads nought and moves nothing;
- a card or an editor that draws a picture of nothing in particular. Each
  drawing is read back off its canvas: the ink must be where its source's
  shape puts it and not where another shape would, and each dot must move
  as its source moves. An LFO's shape is checked an eighth of a cycle in,
  where a sine (0.71) and a square (1) differ - a quarter-cycle point would
  pass either;
- the Envelope's curve following the wrong envelope: following Play it must
  move with Play's attack and not with its own, and the other way round
  with its own, each with its null;
- the Envelope's dot jumping about its card (the owner, 11 Nov): over a note
  held and let go, on the instrument, in Mono and Poly, following Play and its
  own, read every frame, the dot must go through attack, decay, sustain and
  release in that order and only forwards, and sit on the curve drawn; over
  notes in a row it may go back only into a new note's attack. The null is
  the guess it used to make from which way the level moved, put back in the
  page for one run, which the same reading must fail;
- the photocell's crop being a picture of somewhere else: the inked pixels
  of the trace around the reticle must be inked in the crop, and the same
  pixels a crop-width away must not all be (the null);
- a silence that loses the routing or silences nothing: switched off, the
  routing must stop moving its control, stay in the setup and come back
  when switched on; the instrument behind the page must be told every
  routing and the silence (since G5b, which stores it: a restore keeps it,
  where in G5a it forgot it). And Routings must list by source and by
  destination;
- the fade not working from its new home: chosen there, the fade must be the
  page's, and Settings must no longer hold it.

Parallel: everything is read off values and pixels at a moment; the dots'
movement is asked of a few hundred milliseconds and any change passes.
"""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, red, detail=""):
    """A check's null: the same comparison fed a value it must reject."""
    check("null: " + name, red, detail)

# The darkest pixel down one column of a canvas, in CSS pixels, and how dark
# it is: where a drawing's ink is at that x. Lines of the paper's own ink
# (the midline, the floor) are light; the strokes are the darkest thing.
INK = """window.__inkAt = (canvas, xCss) => {
  const dpr = window.devicePixelRatio || 1, g = canvas.getContext('2d');
  const x = Math.min(canvas.width - 1, Math.max(0, Math.round(xCss * dpr)));
  const d = g.getImageData(x, 0, 1, canvas.height).data;
  let best = -1, dark = -1;
  for (let y = 0; y < canvas.height; y++) {
    const a = d[y * 4 + 3] / 255, lum = (d[y * 4] + d[y * 4 + 1] + d[y * 4 + 2]) / 3;
    const v = a * (255 - lum);
    if (v > dark || v !== v) { dark = v; best = y; }  // compare: a NaN is kept, not skipped
  }
  return { y: best / dpr, dark };
};
window.__pixel = (canvas, xCss, yCss) => {
  const dpr = window.devicePixelRatio || 1;
  return Array.from(canvas.getContext('2d').getImageData(Math.round(xCss * dpr), Math.round(yCss * dpr), 1, 1).data);
};
true"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append(str(e)))
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(1200)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.locator("#trace").click(position={"x": 5, "y": 5}); p.wait_for_timeout(500)
    p.evaluate("() => { setView('bench'); setBenchTab('play'); setDisplay('xy'); }")
    p.evaluate(INK)
    p.wait_for_timeout(400)

    print("\n--- the row ---")
    row = p.evaluate("""() => {
      const box = (e) => e.getBoundingClientRect();
      const r = box(el.modRow), side = box(el.benchSide), main = box(document.querySelector('.bench-main'));
      // Routings and its line under it, as a block in the corner.
      const routes = box(el.routingsButton.parentElement), bar = box(el.pictureBar);
      const wrap = el.modRow.querySelector('.wrap'), inner = box(wrap).right - parseFloat(getComputedStyle(wrap).paddingRight);
      const lastCard = Math.max(...[...el.modStrip.querySelectorAll('.mod-card')].map((c) => box(c).right));
      return { cards: [...el.modStrip.querySelectorAll('.mod-card')].map((c) => c.dataset.source),
               photoOn: photo.on,
               underBoth: r.top >= side.bottom - 1 && r.top >= main.bottom - 1, overBar: r.bottom <= bar.top + 1,
               spans: r.left <= side.left && r.right >= main.right,
               inColumn: !!el.modStrip.closest('#benchSide'),
               cornerGap: Math.round(inner - routes.right), pastCards: routes.left > lastCard, count: el.routingsCount.textContent,
               columnSpans: side.left <= side.left && side.right >= main.right };
    }""")
    print("    %s" % row)
    check("four cards, LFO 1, LFO 2, the Envelope and the Photocell, the Photocell's with the photocell off",
          row["cards"] == ["lfo1", "lfo2", "env.note", "photo.1"] and row["photoOn"] is False, str(row["cards"]))
    null("F4's three would not do", ["lfo1", "lfo2", "env.note"] != row["cards"])
    check("the row runs under the screen and the tabs, from the screen's left to the tabs' right, over the Picture section",
          row["underBoth"] and row["spans"] and row["overBar"] and not row["inColumn"], str(row))
    null("the screen's column, where the cards were, does not span the tabs", row["columnSpans"] is False)
    check("Routings is in the right-hand corner, past the cards, with its count",
          abs(row["cornerGap"]) <= 2 and row["pastCards"] and row["count"] == "· 0", str(row))
    counted = p.evaluate("""async () => { state.modRoutings = []; touchRoutings(); addRouting('lfo1', 'view.rotate'); addRouting('lfo2', 'gen.freq');
      await new Promise((r) => setTimeout(r, 400)); const c = el.routingsCount.textContent; state.modRoutings = []; touchRoutings();
      await new Promise((r) => setTimeout(r, 400)); return [c, el.routingsCount.textContent]; }""")
    check("its count follows the routings", counted == ["· 2", "· 0"], str(counted))

    print("\n--- each card draws its source, with a dot that moves ---")
    lfo = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      // Through its Rate, as a hand turns it, so the instrument behind the page
      // runs it at 2 Hz too: the phase the card draws is the instrument's.
      const rate = (v) => { const r = document.getElementById('lfoRate0'); r.value = String(v); r.dispatchEvent(new Event('input', { bubbles: true })); };
      lfos[0].shape = 'sine'; rate(200);
      await wait(300);
      const canvas = el.modStrip.querySelector('[data-source="lfo1"] canvas');
      const a = canvas._drawn.dot.slice();
      const under = __pixel(canvas, a[0], a[1]), corner = __pixel(canvas, 1, 1);
      await wait(260);
      const b = canvas._drawn.dot.slice();
      // Drawn now, beside the phase it was drawn from: the dot's x is the
      // LFO's phase across the first of the two cycles.
      paintModLive();
      const at = { x: canvas._drawn.dot[0], want: (lfos[0].phase % TWO_PI) / TWO_PI * canvas._drawn.w / 2 };
      // A sixteenth of a cycle in, the first cycle being the left half: the
      // card is 36 px tall, and there a sine (0.38) and a square (1) are nine
      // pixels apart where at an eighth they were four.
      const x = canvas._drawn.w / 32, h = canvas._drawn.h;
      const ink = __inkAt(canvas, x);
      const mid = h / 2, amp = h / 2 - 3;
      rate(20);
      // The null's shape is the ramp, which a sixteenth in is near its foot.
      return { a, b, at, under, corner, ink: ink.y, sine: mid - Math.sin(Math.PI / 8) * amp, ramp: mid - (2 / 16 - 1) * amp };
    }""")
    print("    %s" % lfo)
    check("LFO 1's card: its dot is drawn where it says, in the dark ink", lfo["under"][3] > 200 and sum(lfo["under"][:3]) / 3 < 110, str(lfo["under"]))
    null("the card's corner, away from the dot and the wave, is not that ink", lfo["corner"][3] < 50, str(lfo["corner"]))
    # Across, not only up and down: a dot held at one x still rises and falls
    # with the wave's value, and passed this check until it asked for the x
    # (the mutation pass).
    check("and the dot moves across as the LFO runs, at the LFO's phase", abs(lfo["a"][0] - lfo["b"][0]) > 20
          and abs(lfo["at"]["x"] - lfo["at"]["want"]) < 1.5, "%s then %s; %s" % (lfo["a"], lfo["b"], lfo["at"]))
    check("the wave drawn is a sine: a sixteenth of a cycle in, the ink is at 0.38 of its height",
          abs(lfo["ink"] - lfo["sine"]) < 2.5, "ink at %.1f, sine %.1f" % (lfo["ink"], lfo["sine"]))
    null("a ramp's height there is somewhere else", abs(lfo["ink"] - lfo["ramp"]) > 8, "ramp %.1f" % lfo["ramp"])

    env = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      el.menvOwn.checked = true; el.menvOwn.dispatchEvent(new Event('change'));
      for (const [id, v] of [['menvAtk', 900], ['menvDec', 300], ['menvSus', 50], ['menvRel', 900]]) setControl(id, v);
      setScreenKeys(true); await wait(200);
      const canvas = el.modStrip.querySelector('[data-source="env.note"] canvas');
      const idle = canvas._drawn.dot.slice(), idleStage = canvas._drawn.stage;
      midiNoteOn(60, 100); await wait(250);
      const early = canvas._drawn.dot.slice(), earlyStage = canvas._drawn.stage;
      await wait(350);
      const later = canvas._drawn.dot.slice();
      midiNoteOff(60); midiPanic(); setScreenKeys(false); await wait(1300);
      el.menvOwn.checked = false; el.menvOwn.dispatchEvent(new Event('change'));
      return { idle, idleStage, early, earlyStage, later };
    }""")
    print("    %s" % env)
    check("the Envelope's card: its dot rests with nothing played", env["idleStage"] == "idle", str(env))
    check("and climbs the attack as a note is held, moving on", env["earlyStage"] == "attack" and env["later"][0] > env["early"][0]
          and env["later"][1] < env["early"][1], str(env))
    null("the resting dot is not where the attack took it", env["early"] != env["idle"])

    photo = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      // Found afresh each time: the cards are built again as sources come and go.
      const canvas = () => el.modStrip.querySelector('[data-source="photo.1"] canvas');
      const off = canvas()._drawn.dot.slice(), offValue = canvas()._drawn.value;
      el.photoButton.click(); await wait(1500);
      const on = canvas()._drawn.dot.slice();
      return { off, offValue, on, value: canvas()._drawn.value, photo: photo.value, reading: el.modStrip.querySelector('[data-source="photo.1"] .reading').textContent };
    }""")
    print("    %s" % photo)
    check("the Photocell's card: off, it draws nought; on the figure, its dot is at its reading",
          photo["offValue"] == 0 and photo["value"] > 0.1 and abs(photo["value"] - photo["photo"]) < 0.05 and photo["on"][1] < photo["off"][1] - 3,
          str(photo))
    null("on, the dot is not where it was off", photo["on"] != photo["off"])

    print("\n--- the Photocell, routable from its card ---")
    # A real drag of the card onto Space's Turn, with the photocell off: the
    # drag switches it on, and the instrument is told the routing. (The
    # Plane's Turn, the screen's rotation, until 30 Nov, when Space took the
    # turn and the screen's went under the Plane's older moves. A generator
    # slot has no reading on the face, so what the turn does to the sound and
    # the figure is the core's pieces/space.py, "a routing on Space's Turn
    # moves the line".) Space open, so its Turn is on show whether or not it is on.
    p.evaluate("() => { el.photoButton.click(); state.modRoutings = []; touchRoutings(); setBenchTab('space'); openFx('space', true); }")
    p.wait_for_timeout(300)
    card = p.locator('.mod-card[data-source="photo.1"]').bounding_box()
    knob = p.locator('[data-mod-dest="gen.spaceTurn"] .knob-face').first.bounding_box()
    p.mouse.move(card["x"] + card["width"] / 2, card["y"] + card["height"] / 2); p.mouse.down()
    p.mouse.move(card["x"] + 40, card["y"] - 40, steps=4)
    p.mouse.move(knob["x"] + knob["width"] / 2, knob["y"] + knob["height"] / 2, steps=8); p.mouse.up()
    p.wait_for_timeout(1500)
    routed = p.evaluate("""() => ({ on: photo.on, routes: state.modRoutings.map((r) => r.sourceId + '>' + r.destId),
      value: photo.value, told: hostSync.routings })""")
    p.evaluate("() => movePhoto(0.02, 0.02)"); p.wait_for_timeout(2200)
    dark = p.evaluate("() => ({ value: photo.value })")
    print("    %s; in the dark %s" % (routed, dark))
    check("dragged off with the photocell off, it is switched on and routed onto the Turn",
          routed["on"] and routed["routes"] == ["photo.1>gen.spaceTurn"], str(routed))
    check("and on the figure it reads light, and the instrument is told the routing",
          routed["value"] > 0.1 and str(routed["told"]).startswith("photo.1>gen.spaceTurn@"), str(routed))
    null("in the dark it reads nought", dark["value"] < 0.02, str(dark))
    offered = p.evaluate("""() => { el.photoButton.click(); state.modRoutings = []; touchRoutings();
      // The control's editor, opened as its menu opens it since G5b (from the shoulder's dots until then).
      const row = document.querySelector('[data-mod-dest="gen.vcf"]') || document.querySelector('[data-mod-dest]');
      const dest = row.dataset.modDest; openModEditor(dest, row);
      const adds = [...document.querySelectorAll('.over [data-add]')].map((b) => b.dataset.add); closeOverlay();
      return { dest, adds, on: photo.on }; }""")
    check("a control's own list offers the four cards, the Photocell's while it is off",
          offered["adds"] == ["lfo1", "lfo2", "env.note", "photo.1"] and offered["on"] is False, str(offered))
    p.evaluate("() => setBenchTab('play')")

    print("\n--- the editors, drawn ---")
    p.locator('.mod-card[data-source="lfo1"]').click(); p.wait_for_timeout(300)
    wave = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      /* An eighth of a cycle in, where a sine is 0.71 and the LFO's square 0.9 (its height). The
         editor draws one cycle as an SVG path since 19 Nov (the drawn LFOs): its line is read off the
         path it drew, the corner nearest that x, where it read the canvas's darkest pixel until then. */
      const read = () => { drawLfoEditor(true); paintModLive(); const svg = document.getElementById('lfoPlot'), g = svg._g;
        const path = svg.querySelector('[data-curve]').getAttribute('d'), x = g.x(0.125);
        const corners = (path.match(/[ML][^ML]+/g) || []).map((c) => c.slice(1).trim().split(/\s+/).map(Number));
        const near = corners.reduce((a, c) => (Math.abs(c[0] - x) < Math.abs(a[0] - x) ? c : a));
        return { ink: near[1], sine: g.y(Math.SQRT1_2), square: g.y(0.9), shape: lfos[0].shape, dot: svg._drawn.dot.slice() }; };
      const sine = read();
      const shape = document.getElementById('lfoShape0'); shape.value = 'square'; shape.dispatchEvent(new Event('change'));
      await wait(100);
      const square = read();
      shape.value = 'sine'; shape.dispatchEvent(new Event('change'));
      return { open: !el.modEditor.hidden, sine, square, over: el.modEditor.getBoundingClientRect().left >= el.traceSheet.getBoundingClientRect().right,
               coversTabs: el.modEditor.getBoundingClientRect().top <= el.benchRail.getBoundingClientRect().top + 1 };
    }""")
    print("    %s" % wave)
    check("LFO 1's editor draws its wave large: a sine an eighth of a cycle in at 0.71", wave["open"] and wave["sine"]["shape"] == "sine"
          and abs(wave["sine"]["ink"] - wave["sine"]["sine"]) < 3, str(wave["sine"]))
    check("and with Square chosen, at its height, 0.9", wave["square"]["shape"] == "square" and abs(wave["square"]["ink"] - wave["square"]["square"]) < 3,
          str(wave["square"]))
    null("the square is not drawn at the sine's height", abs(wave["square"]["ink"] - wave["square"]["sine"]) > 4)
    check("the editor is over the tabs, their cards too, and beside the screen", wave["over"] and wave["coversTabs"], str(wave))
    p.locator('.mod-card[data-source="lfo1"]').click(); p.wait_for_timeout(200)
    check("pressing the card again puts it away", p.evaluate("() => el.modEditor.hidden && editingSource === null"))

    p.locator('.mod-card[data-source="env.note"]').click(); p.wait_for_timeout(300)
    curve = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const canvas = el.menvCurve;
      // The attack's end, the drawn envelope's third point (18 Nov: its points, where they were the ADSR's corners).
      const attackX = () => { paintModLive(); menvPlot.draw(true); return canvas._drawn.xs[2]; };
      const out = {};
      // Following: the switch went on 17 Nov, Follow is the way back, and setControl writes with no hand.
      menvFollowAmp(); await wait(50);
      setControl('envAttack', 0); setControl('menvAtk', 0); const a0 = attackX();
      setControl('envAttack', 200); const a1 = attackX();
      setControl('menvAtk', 2000); const a2 = attackX();
      out.follows = { own: canvas._drawn.own, play: a1 - a0, its: a2 - a1, grey: canvas._drawn.ink };
      el.menvOwn.checked = true; el.menvOwn.dispatchEvent(new Event('change')); await wait(50);
      setControl('menvAtk', 0); const b0 = attackX();
      setControl('menvAtk', 2000); const b1 = attackX();
      setControl('envAttack', 0); const b2 = attackX();
      out.own = { own: canvas._drawn.own, its: b1 - b0, play: b2 - b1, ink: canvas._drawn.ink, checked: el.menvOwn.checked };
      menvFollowAmp(); setControl('envAttack', 8); setControl('menvAtk', 10);
      return out;
    }""")
    print("    %s" % curve)
    check("following Play, the Envelope's curve is Play's: Play's attack moves its corner", curve["follows"]["own"] is False
          and curve["follows"]["play"] > 5, str(curve["follows"]))
    null("and its own attack does not", abs(curve["follows"]["its"]) < 0.5, str(curve["follows"]))
    check("its own, the curve is its own: its attack moves the corner", curve["own"]["own"] is True and curve["own"]["checked"] is True
          and curve["own"]["its"] > 5, str(curve["own"]))
    null("and Play's does not", abs(curve["own"]["play"]) < 0.5, str(curve["own"]))
    check("greyed following Play and in its ink with its own", curve["follows"]["grey"] != curve["own"]["ink"],
          "%s / %s" % (curve["follows"]["grey"], curve["own"]["ink"]))

    p.locator('.mod-card[data-source="photo.1"]').click(); p.wait_for_timeout(300)
    seen = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const off = { crop: !!document.getElementById('photoCrop'), on: photo.on, inEditor: el.photoButton.closest('#modEditor') !== null,
                    shown: !!el.photoButton.offsetParent };
      /* A note held, so there is a figure for the crop to show: the site waits
         for one since 10 Nov, and this cropped the circle it drew with none.
         In Mono and at full sustain it is the circle the drone drew, where
         the reticle sits; a lone note in Poly is a ring of its own, and under
         the envelope's 0.7 smaller still. */
      el.envSustain.value = '100'; el.envSustain.dispatchEvent(new Event('input'));
      el.midiMono.click(); midiNoteOn(57, 127);
      // Drawn before the photocell is switched on, which lands it on the figure.
      await wait(600);
      el.photoButton.click(); await wait(4400);
      const crop = document.getElementById('photoCrop');
      paintModLive();
      const d = crop._drawn, dpr = window.devicePixelRatio || 1;
      const trace = el.trace.getContext('2d').getImageData(0, 0, el.trace.width, el.trace.height);
      const cropImg = crop.getContext('2d').getImageData(0, 0, crop.width, crop.height);
      const tw = el.trace.width, cw = crop.width, ch = crop.height;
      const inkAt = (img, w, x, y) => { const k = (y * w + x) * 4; return img.data[k + 1] < 185; };
      // Each inked trace pixel inside the crop's window, outside the reticle's ring and cross.
      const count = (shift) => { let n = 0, hit = 0;
        for (let i = 2; i < cw - 2; i += 2) for (let j = 2; j < ch - 2; j += 2) {
          const ox = i - cw / 2, oy = j - ch / 2; if (Math.hypot(ox, oy) < cw * 0.24) continue;
          if (Math.abs(ox) < 2 * dpr || Math.abs(oy) < 2 * dpr) continue;
          const tx = Math.floor(d.from[0] + shift + (i + 0.5) / cw * d.from[2]), ty = Math.floor(d.from[1] + (j + 0.5) / ch * d.from[2]);
          if (tx < 0 || ty < 0 || tx >= tw || ty >= el.trace.height) continue;
          if (!inkAt(trace, tw, tx, ty)) continue;
          n++;
          // The crop is scaled up, so a stroke's edge can fall a pixel either side.
          let near = false;
          for (let a = -2; a <= 2 && !near; a++) for (let c = -2; c <= 2 && !near; c++) {
            const x = i + a, y = j + c; if (x >= 0 && y >= 0 && x < cw && y < ch && inkAt(cropImg, cw, x, y)) near = true; }
          if (near) hit++;
        }
        return [n, hit]; };
      const here = count(0), there = count(d.from[2]);
      /* And the window is the reticle's, as the reticle is placed on the
         screen (placeReticle): a crop that compared well with the trace but
         was cut from somewhere else passed the comparison above until the
         mutation pass, since the comparison reads the window the crop says. */
      const ret = el.photoReticle.getBoundingClientRect(), tr = el.trace.getBoundingClientRect();
      const centre = [((ret.left + ret.width / 2) - tr.left) * d.scale, ((ret.top + ret.height / 2) - tr.top) * d.scale];
      const window_ = [d.from[0] + d.from[2] / 2, d.from[1] + d.from[2] / 2];
      const graph = document.getElementById('photoGraph');
      const g = graph._drawn;
      const midInk = __inkAt(graph, g.w / 2);
      const out = { off, here, there, centre, window_, span: g.span, points: g.points, value: g.value, photo: photo.value,
                    now: document.getElementById('photoNow').textContent, midY: midInk.y, floor: g.h - 6 };
      midiNoteOff(57); el.envSustain.value = '70'; el.envSustain.dispatchEvent(new Event('input')); el.midiPoly.click();
      el.photoButton.click(); await wait(4400); paintModLive();
      // Found afresh: the editor is built again as its source comes and goes.
      const after = document.getElementById('photoGraph');
      out.offMid = __inkAt(after, after._drawn.w / 2).y; out.offNow = document.getElementById('photoNow').textContent;
      return out;
    }""")
    print("    %s" % seen)
    check("the Photocell's editor holds its switch, and its drawings", seen["off"]["crop"] and seen["off"]["inEditor"] and seen["off"]["shown"],
          str(seen["off"]))
    check("its crop is the screen around the reticle: the trace's inked pixels there are inked in the crop",
          seen["here"][0] >= 20 and seen["here"][1] >= 0.9 * seen["here"][0], str(seen["here"]))
    null("the trace a crop's width to the right is not what the crop shows", seen["there"][0] == 0 or seen["there"][1] < 0.6 * seen["there"][0],
         str(seen["there"]))
    check("and it is cut around the reticle as the screen places it", abs(seen["centre"][0] - seen["window_"][0]) < 3
          and abs(seen["centre"][1] - seen["window_"][1]) < 3, "%s / %s" % (seen["centre"], seen["window_"]))
    check("its graph is the last four seconds, ending at its reading, which it says",
          3500 <= seen["span"] <= 4100 and seen["points"] > 60 and abs(seen["value"] - seen["photo"]) < 0.01 and seen["value"] > 0.1
          and seen["now"] == "%.2f" % seen["value"], str(seen))
    check("two seconds back it was reading the figure, above nought", seen["midY"] < seen["floor"] - 5, str(seen))
    null("switched off for four seconds, the same place on the graph is at nought, and it says off",
         abs(seen["offMid"] - seen["floor"]) < 2 and seen["offNow"] == "off", str(seen))
    p.locator("#modEditorClose").click(); p.wait_for_timeout(200)

    print("\n--- Routings ---")
    p.evaluate("""() => { state.modRoutings = []; touchRoutings();
      addRouting('lfo1', 'view.rotate'); addRouting('lfo1', 'gen.freq'); addRouting('lfo2', 'view.rotate'); }""")
    p.wait_for_timeout(300)
    p.locator("#routingsButton").click(); p.wait_for_timeout(300)
    by_source = p.evaluate("""() => [...el.routingsList.querySelectorAll('.route-group')].map((g) =>
      [g.dataset.source, [...g.querySelectorAll('.mod-edit')].map((r) => r.dataset.dest)])""")
    p.locator("#routingsByDest").click(); p.wait_for_timeout(200)
    by_dest = p.evaluate("""() => [...el.routingsList.querySelectorAll('.route-group')].map((g) =>
      [g.dataset.dest, [...g.querySelectorAll('.mod-edit')].map((r) => r.dataset.source)])""")
    print("    by source %s\n    by destination %s" % (by_source, by_dest))
    check("by source: the four cards, each with its routings",
          by_source == [["lfo1", ["view.rotate", "gen.freq"]], ["lfo2", ["view.rotate"]], ["env.note", []], ["photo.1", []]], str(by_source))
    check("by destination: each control with every source on it",
          by_dest == [["view.rotate", ["lfo1", "lfo2"]], ["gen.freq", ["lfo1"]]], str(by_dest))
    null("the two lists are not the same list", [x[1] for x in by_source[:2]] != [x[1] for x in by_dest])
    p.locator("#routingsBySource").click(); p.wait_for_timeout(200)

    # The silence: LFO 2 alone on the Turn, at full rate and depth, so the Turn moves by it alone.
    p.evaluate("""() => { state.modRoutings = state.modRoutings.filter((r) => r.sourceId !== 'lfo1'); touchRoutings();
      lfos[1].rate = 3; lfos[1].free = 3; state.modRoutings[0].amount = 0.5; touchRoutings(); }""")
    p.wait_for_timeout(400)
    TURNS = """async () => { const out = []; for (let i = 0; i < 12; i++) { out.push(state.rotateMod);
      await new Promise((r) => setTimeout(r, 50)); } return Math.max(...out.map(Math.abs)); }"""
    heard = p.evaluate(TURNS)
    code = p.evaluate("() => snapshot().mod")
    p.locator('[data-silence="lfo2"]').click(); p.wait_for_timeout(500)
    quiet = p.evaluate(TURNS)
    held = p.evaluate("""() => ({ heard: state.modRoutings.length, kept: routingsKept().map((r) => r.sourceId + '>' + r.destId + '@' + r.amount),
      code: snapshot().mod, told: hostSync.routings, switch: document.querySelector('[data-silence="lfo2"]').getAttribute('aria-checked'),
      card: el.modStrip.querySelector('[data-source="lfo2"]').dataset.silent !== undefined, count: el.routingsCount.textContent })""")
    p.locator('[data-silence="lfo2"]').click(); p.wait_for_timeout(500)
    back = p.evaluate(TURNS)
    after = p.evaluate("() => state.modRoutings.map((r) => r.sourceId + '>' + r.destId + '@' + r.amount)")
    print("    turning %.3f; silenced %.4f %s; back %.3f %s" % (heard, quiet, held, back, after))
    check("LFO 2 on the Turn moves it", heard > 0.05, "%.3f" % heard)
    check("switched off in Routings, the Turn is still", quiet < 0.002, "%.4f" % quiet)
    check("and the routing is kept: in the setup as it was, counted, its card marked silent, the switch off",
          held["heard"] == 0 and held["kept"] == ["lfo2>view.rotate@0.5"] and held["code"] == code and held["switch"] == "false"
          and held["card"] and held["count"] == "· 1", str(held))
    # Every routing and, after a bar, the source silenced, since G5b, so the plugin keeps it in its project (scope::Instrument::route).
    check("the instrument behind the page is told every routing and the silence after a bar",
          held["told"] == "lfo2>view.rotate@0.5|lfo2", repr(held["told"]))
    check("switched on, it is back as it was and moving the Turn", after == ["lfo2>view.rotate@0.5"] and back > 0.05, "%s %.3f" % (after, back))
    null("silenced, the Turn did not move as it moves heard", quiet < heard / 10)
    # Stored since G5b (in G5a a restore forgot it): the setup names it, and putting the setup back keeps it.
    forgot = p.evaluate("""() => { silenceSource('lfo2', true); const before = held.size; restore(decodeSetup(encodeSetup(snapshot())));
      return { before, after: held.size, heard: state.modRoutings.map((r) => r.sourceId), kept: routingsKept().length }; }""")
    check("a silence is kept when a setup is put back: the routing kept and not heard",
          forgot == {"before": 1, "after": 1, "heard": [], "kept": 1}, str(forgot))
    patched = p.evaluate("""() => { silenceSource('lfo2', true); addRouting('lfo2', 'gen.freq');
      return { silenced: held.has('lfo2'), heard: state.modRoutings.map((r) => r.sourceId + '>' + r.destId) }; }""")
    check("patching a silenced source switches it back on", patched == {"silenced": False, "heard": ["lfo2>view.rotate", "lfo2>gen.freq"]},
          str(patched))

    print("\n--- the fade, in Routings ---")
    fade = p.evaluate("""() => ({ inRoutings: !!el.fadeMode.closest('#routingsPanel'), inSettings: !!el.fadeMode.closest('#menuPanel'),
      home: homeOf(el.fadeGroup) })""")
    p.select_option("#fadeMode", "both"); p.wait_for_timeout(200)
    chosen = p.evaluate("() => fade.mode")
    p.locator("#routingsClose").click(); p.wait_for_timeout(200)
    shown = p.evaluate("() => { showControl('fadeRestart'); return { open: !el.routingsPanel.hidden, seen: !!el.fadeRestart.offsetParent }; }")
    p.select_option("#fadeMode", "off"); p.wait_for_timeout(150)
    print("    %s; chosen %s; shown %s" % (fade, chosen, shown))
    check("the fade is in Routings and not in Settings", fade == {"inRoutings": True, "inSettings": False, "home": "routings"}, str(fade))
    check("chosen there, it is the page's fade", chosen == "both", chosen)
    check("and showing one of its controls opens Routings", shown == {"open": True, "seen": True}, str(shown))
    p.keyboard.press("Escape"); p.wait_for_timeout(200)
    check("Esc closes Routings", p.evaluate("() => el.routingsPanel.hidden && !routingsOpen"))

    print("\n--- chips, on the compact face and under 900 tall ---")
    chips = {}
    for w, h in ((1400, 900), (1400, 860), (1200, 680)):
        p.set_viewport_size({"width": w, "height": h}); p.wait_for_timeout(350)
        chips[(w, h)] = p.evaluate("""() => { const c = el.modStrip.querySelector('[data-source="lfo1"]'), cv = c.querySelector('canvas');
          return { chips: document.body.dataset.chips !== undefined, compact: document.body.dataset.compact !== undefined,
                   height: Math.round(el.modRow.getBoundingClientRect().height), drawing: [cv.clientWidth, cv.clientHeight] }; }""")
    print("    %s" % chips)
    check("at 1400x900 cards, each with its drawing", not chips[(1400, 900)]["chips"] and chips[(1400, 900)]["drawing"][1] == 36,
          str(chips[(1400, 900)]))
    check("under 900 tall, chips, each still with a small drawing of its shape, the row under 40 px",
          chips[(1400, 860)]["chips"] and not chips[(1400, 860)]["compact"] and chips[(1400, 860)]["drawing"] == [44, 16]
          and chips[(1400, 860)]["height"] <= 40 and chips[(1200, 680)]["chips"], str(chips))
    null("the cards' row is taller than the chips'", chips[(1400, 900)]["height"] > 2 * chips[(1400, 860)]["height"])

    print("\n--- the Envelope's corner word, at every window fittest.py measures ---")
    # "follows the amp envelope" (11 Nov, the owner's words over "follows
    # Play") is twice as long as what it replaced. The card's reading is the
    # auto column and the count the one that gives way, so the word must come
    # out whole - its box no wider than its text needs and inside its card -
    # on the card and the chip, and the row must still end short of Routings.
    WORD = """(said) => {
      const card = el.modStrip.querySelector('[data-source="env.note"]'), reading = card.querySelector('.reading');
      if (said !== null) reading.textContent = said;
      const r = reading.getBoundingClientRect(), c = card.getBoundingClientRect(), pad = parseFloat(getComputedStyle(card).paddingRight);
      const last = el.modStrip.lastElementChild.getBoundingClientRect(), routes = el.routingsButton.getBoundingClientRect();
      return { text: reading.textContent, whole: reading.scrollWidth <= reading.clientWidth, inside: r.right <= c.right - pad + 0.5,
               clear: last.right <= routes.left, chips: document.body.dataset.chips !== undefined, width: Math.round(r.width) };
    }"""
    words = {}
    for w, h in ((1400, 900), (1100, 860), (1200, 680), (1100, 680), (960, 600)):
        p.set_viewport_size({"width": w, "height": h}); p.wait_for_timeout(350)
        words[(w, h)] = p.evaluate(WORD, None)
    print("    %s" % words)
    fits = lambda m: m["text"] == "follows the amp envelope" and m["whole"] and m["inside"] and m["clear"]
    check("following Play's envelope, the card says so whole, card and chip, at every window", all(fits(m) for m in words.values())
          and words[(1400, 900)]["chips"] is False and words[(960, 600)]["chips"] is True, str(words))
    # The same measure, at the narrowest card, given a word longer than the
    # card has room for: it has to see the ellipsis.
    long = p.evaluate(WORD, "follows the amp envelope, and then a good deal more")
    null("a reading the card cannot hold is not whole", not long["whole"], str(long))
    p.evaluate("() => paintCards()")
    p.set_viewport_size({"width": 1400, "height": 900}); p.wait_for_timeout(350)


    print("\n--- the Envelope's dot, along a note ---")
    # Every frame's dot off the card: its stage, where it is, and how far it
    # is from the curve drawn there (the polyline through the corners).
    TRACE = """async ([mode, own, phrase]) => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      midiPanic(); await wait(100);
      const set = (id, v) => { const i = document.getElementById(id); i.value = String(v); i.dispatchEvent(new Event('input', { bubbles: true })); };
      // Slow enough to see each stretch at the few frames a second a busy machine draws:
      // 600 ms up, 800 ms down to a half, 1 s away.
      for (const [id, v] of [['envAttack', 600], ['envDecay', 800], ['envSustain', 50], ['envRelease', 1000],
                             ['menvAtk', 600], ['menvDec', 800], ['menvSus', 50], ['menvRel', 1000]]) set(id, v);
      if (el.menvOwn.checked !== own) { el.menvOwn.checked = own; el.menvOwn.dispatchEvent(new Event('change')); }
      (mode === 'mono' ? el.midiMono : el.midiPoly).click();
      await wait(400);
      const canvas = () => el.modStrip.querySelector('[data-source="env.note"] canvas');
      // How far the dot is below the curve there, in pixels: negative above it.
      const offLine = (d) => {
        const [x, y] = d.dot, c = d.corners;
        for (let i = 0; i + 1 < c.length; i++) {
          const [x0, y0] = c[i], [x1, y1] = c[i + 1];
          if (x >= x0 - 0.01 && x <= x1 + 0.01) {
            const f = x1 > x0 ? (x - x0) / (x1 - x0) : 0;
            return y - (y0 + (y1 - y0) * f);
          }
        }
        return 99;
      };
      const out = []; let run = true, strikes = 0;
      const tick = () => {
        if (!run) return;
        const d = canvas()._drawn;
        if (d) out.push({ strikes, stage: d.stage, x: +d.dot[0].toFixed(2), off: +offLine(d).toFixed(2),
                          level: +MOD_SOURCES.get('env.note').value().toFixed(4), vel: envWhere.velocity, y: d.dot[1], h: d.h });
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      if (phrase) {
        for (const n of [57, 60, 64, 67]) { strikes++; midiNoteOn(n, 100); await wait(500); midiNoteOff(n); await wait(100); }
        await wait(1800);
      } else {
        strikes++; midiNoteOn(57, 100); await wait(2600); midiNoteOff(57); await wait(1800);
      }
      run = false;
      if (own) { el.menvOwn.checked = false; el.menvOwn.dispatchEvent(new Event('change')); }
      return out;
    }"""
    # The guess the card made until 11 Nov, put back for one run: the stage
    # from which way the level moved and `gated` taken for a key held, the
    # velocity left in the level.
    OLD_GUESS = """() => {
      window.__stepEnvWhere = stepEnvWhere;
      let last = 0, stage = 'idle';
      window.stepEnvWhere = (level) => {
        const gated = !!(state.source && state.source.gated);
        const rising = level > last + 1e-4, falling = level < last - 1e-4;
        if (level < 1e-3 && !rising) stage = 'idle';
        else if (rising) stage = 'attack';
        else if (falling && !gated) stage = 'release';
        else if (falling) stage = stage === 'sustain' ? 'sustain' : 'decay';
        else if (stage === 'attack' || stage === 'decay') stage = 'sustain';
        last = level;
        envWhere.level = level; envWhere.stage = stage; envWhere.velocity = 1; envWhere.from = 0.5;
      };
    }"""
    ORDER = ["attack", "decay", "sustain", "release", "idle"]

    def off_curve(f):
        """Off the curve drawn: by more than a pixel and a half either way, but
        in a release only below it - one let go mid-attack starts above the
        sustain's line and comes down to it, since the dot is the level."""
        return f["off"] > 1.5 or (f["stage"] != "release" and f["off"] < -1.5)

    def along(trace):
        """What is wrong with a note's dot: the frames from its attack on must
        go through the stages in order and only forwards, sit on the curve,
        and see every stage; nothing wrong is an empty list."""
        wrong = []
        start = next((i for i, f in enumerate(trace) if f["stage"] == "attack"), None)
        if start is None: return ["never an attack"]
        frames = trace[start:]
        seen = [f["stage"] for f in frames]
        for a, b in zip(frames, frames[1:]):
            if ORDER.index(b["stage"]) < ORDER.index(a["stage"]):
                wrong.append("back from %s to %s" % (a["stage"], b["stage"])); break
        for a, b in zip(frames, frames[1:]):
            if b["x"] < a["x"] - 0.5:
                wrong.append("x back from %.1f to %.1f in %s" % (a["x"], b["x"], b["stage"])); break
        far = [f for f in frames if off_curve(f)]
        if far: wrong.append("%d frames off the curve, the first %s" % (len(far), far[0]))
        missing = [s for s in ORDER if s not in seen]
        if missing: wrong.append("never in " + ", ".join(missing))
        return wrong

    def phrase(trace):
        """Over notes in a row: back only into a new note's attack, on the curve throughout."""
        wrong = []
        for a, b in zip(trace, trace[1:]):
            if b["x"] < a["x"] - 0.5 and b["stage"] != "attack":
                wrong.append("x back from %.1f to %.1f into %s" % (a["x"], b["x"], b["stage"])); break
        far = [f for f in trace if off_curve(f)]
        if far: wrong.append("%d frames off the curve, the first %s" % (len(far), far[0]))
        if not any(f["stage"] == "release" for f in trace): wrong.append("never a release")
        return wrong

    # Until stage 5, step 3, batch 4 (13 Nov) these ran twice, here and on a
    # second page on ?brain=js, where the dot read the page brain's own
    # envelope stage and level: six checks, the same claims. That brain is
    # being retired and the instrument's leg holds every claim, so the leg went.
    for label, page in (("the instrument", p),):
        for mode in ("mono", "poly"):
            for own in (False, True):
                trace = page.evaluate(TRACE, [mode, own, False])
                wrong = along(trace)
                stages = []
                for f in trace:
                    if not stages or stages[-1] != f["stage"]: stages.append(f["stage"])
                check("on %s in %s, %s: over a note held and let go the dot goes attack, decay, sustain, release, only forwards and on the curve"
                      % (label, mode.capitalize(), "its own" if own else "following Play"),
                      not wrong, "%s; %d frames, %s" % ("; ".join(wrong), len(trace), " > ".join(stages)))
        rowed = page.evaluate(TRACE, ["poly", False, True])
        wrong = phrase(rowed)
        check("on %s, over notes in a row in Poly, the dot goes back only into a new note's attack, and stays on the curve" % label,
              not wrong, "; ".join(wrong))
        # The level it is drawn at is the source's own, what a routing takes, over the note's velocity: since
        # 18 Nov the card draws the shape at full scale, as the editor does, and the dot rides it.
        # Not in a release: one begun above the sustain, a note let go mid-decay, rides the drawn release
        # from the core's place, as the editor's dot does, where until 18 Nov the card's came down at the level.
        heights = [f for f in rowed if f["level"] > 0 and f["stage"] != "release"]
        check("and its height is the source's level over the note's velocity, on the shape drawn at full scale",
              heights and all(abs((f["h"] - 2) - f["y"] - min(1, f["level"] / f["vel"]) * ((f["h"] - 2) - 3)) < 0.75 for f in heights),
              str([f for f in heights if abs((f["h"] - 2) - f["y"] - min(1, f["level"] / f["vel"]) * ((f["h"] - 2) - 3)) >= 0.75][:3] or heights[:2]))
    # The null: the guess put back, on the instrument, Mono, following Play.
    p.evaluate(OLD_GUESS)
    guessed = p.evaluate(TRACE, ["mono", False, False])
    guessedRow = p.evaluate(TRACE, ["poly", False, True])
    p.evaluate("() => { window.stepEnvWhere = window.__stepEnvWhere; }")
    null("the old guess, put back, fails the same reading over a held note", along(guessed) != [], "; ".join(along(guessed)))
    null("and over notes in a row", phrase(guessedRow) != [], "; ".join(phrase(guessedRow)))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("the row, its drawings and Routings hold")
