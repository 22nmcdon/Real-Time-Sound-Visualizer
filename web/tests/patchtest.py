"""Putting a source on a control.

Third design of this surface. The first was a split thumb, which could state
one attachment and not two; the second was a lane you dragged, which could
state any number and was horrible to aim. Both made a drag the only way in, and
both were hard to use for the same reason: the target was a few pixels tall and
nothing said it was there until you had already picked something up.

So: a way in on every control that can take a patch, whether or not anything
is on it, opening a panel of ordinary sliders. One gesture, the same on a
pointer, a keyboard and a thumb. Until G5b it was a button at the knob's
shoulder - a hollow ring, then a dot per source - and since G5b it is the
control's right-click menu (a long press on a thumb, Shift+F10 or the menu key
on a keyboard), while the ring round the knob and its ticks say what is on it.
What is asserted here is mostly that - that the way in is on every control,
that the panel is made of real controls, and that using it never changes the
shape of the page underneath. ringtest.py holds the menu and the ring in
detail.
"""
import os, sys
from playwright.sync_api import sync_playwright
import webfonts, playfigs as PF

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
SHOTS = os.path.join(HERE, "shots"); os.makedirs(SHOTS, exist_ok=True)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

ROUTES = "() => state.modRoutings.map((r) => r.sourceId + '>' + r.destId + '@' + r.amount)"
def null(name, red, detail=""):
    """A check's null: the same comparison fed a value it must reject."""
    check("null: " + name, red, detail)


def open_bench(page):
    page.goto(f"file://{ART}/scope.html"); page.wait_for_timeout(700)
    if page.locator("#helpClose").is_visible(): page.locator("#helpClose").click()
    # The drawer that hid the hollow rings went in F4; the rings are there,
    # seen when the control is pointed at, and a press points at it first.
    page.evaluate("""() => {
      // Ink: Frequency, the destination this suite patches, has been there since G3.
      setView('bench'); setBenchTab('ink'); state.modRoutings = []; focusSource = null; paintRoutings();
    }""")
    page.wait_for_timeout(350)


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])

    p = b.new_page(viewport={"width": 1440, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.on("console", lambda m: bad.append("console: " + m.text)
         if m.type == "error" and "ERR_CERT" not in m.text else None)
    open_bench(p)

    print("\n--- the way in is always there ---")
    # The complaint about both earlier designs: nothing on an unpatched control
    # said it could take a patch. Every one of them has its right-click menu
    # since G5b, empty or not, with the modulation in it - the shoulder's
    # button, which was there until then, has gone.
    ways = p.evaluate("""() => {
      const rows = Array.from(document.querySelectorAll('[data-mod-dest]'));
      const ranges = rows.map((r) => r.querySelector('input[type=range]')).filter(Boolean);
      return { rows: rows.length, ranges: ranges.length,
               missing: ranges.filter((c) => menuControl(c) !== c).map((c) => c.id),
               button: menuControl(el.clearButton) === null,
               shoulders: document.querySelectorAll('.mod-open').length };
    }""")
    check("every destination's control has a right-click menu", ways["ranges"] >= 30 and ways["missing"] == [], str(ways))
    null("a button has none", ways["button"], str(ways))
    check("and the shoulder's buttons are gone", ways["shoulders"] == 0, str(ways))

    print("\n--- the editor is made of ordinary controls ---")
    # A real right-click, and the menu's Modulate with.
    fx, fy = (lambda bb: (bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2))(
        p.locator('[data-mod-dest="gen.freq"] .knob-face').bounding_box())
    p.mouse.click(fx, fy, button="right"); p.wait_for_timeout(300)
    menu = p.evaluate("() => [...document.querySelectorAll('.over.ctx .ctx-item[data-item=add]')].map((b) => b.dataset.source)")
    p.locator('.ctx-item[data-item="add"][data-source="lfo1"]').click(); p.wait_for_timeout(300)
    added = p.evaluate(ROUTES)
    p.mouse.click(fx, fy, button="right"); p.wait_for_timeout(300)
    p.locator('.ctx-item[data-item="routing"][data-source="lfo1"]').click(); p.wait_for_timeout(300)
    p.locator('.over .mod-edit-off').click(); p.wait_for_timeout(300)
    opened = p.evaluate("""() => {
      const over = document.querySelector('.over');
      if (!over) return null;
      return { title: over.querySelector('.over-title').textContent,
               sub: over.querySelector('.over-sub').textContent,
               rows: over.querySelectorAll('.mod-edit').length,
               add: Array.from(over.querySelectorAll('.mod-add-one'))
                 .map((n) => n.textContent.trim()) };
    }""")
    check("right-clicked, its menu offers the cards' sources, and one patches it",
          menu == ["lfo1", "lfo2", "env.note", "photo.1"] and added == ["lfo1>gen.freq@0.35"], "%s %s" % (menu, added))
    check("choosing it there opens the editor on that parameter, and its cross takes it off again",
          opened and opened["title"] == "Frequency" and opened["rows"] == 0, str(opened))
    check("it says what the control is at", opened["sub"] == "220 Hz", str(opened))
    # Counted from the registry rather than pinned at three. It was three, and
    # then the note envelope became a source and three tests in this file said
    # the page was broken. What the panel promises is "every source you have",
    # not "three".
    # Every source that may reach a value: an event source - the onset -
    # strikes things and is never offered on a slider (S3), which the counts
    # below would otherwise call a missing row.
    # Every source a hand can patch: the picture stage's three reads are
    # registered and routed by the stage alone (byHand), so never offered.
    # And only the modulation cards' since F4: the oscillators and the
    # Envelope, where it was every source a hand could patch, twenty-odd;
    # and the Photocell since G5a, whose card is offered whether or not it is
    # on (cardSources), so it is counted from the cards, not the registry,
    # where it is only while it is on.
    every = p.evaluate("() => cardSources().filter((s) => s.event !== true && byHand(s)).length")
    check("nothing on it now, so every card's source is offered, and only those four, the Photocell's while it is off",
          every == 4 and p.evaluate("() => photo.on") is False and
          len(opened["add"]) == every and len(menu) == every, "%d offered of %d"
          % (len(opened["add"]), every))

    p.locator('.mod-add-one[data-add="lfo1"]').click(); p.wait_for_timeout(300)
    check("adding one patches it", p.evaluate(ROUTES) == ["lfo1>gen.freq@0.35"],
          str(p.evaluate(ROUTES)))
    row = p.evaluate("""() => {
      const line = document.querySelector('.over .mod-edit');
      const slider = line.querySelector('input[type=range]');
      return { name: line.querySelector('.mod-edit-name').textContent,
               kind: slider.type, value: slider.value,
               reads: line.querySelector('.mod-edit-val').value,
               offered: document.querySelectorAll('.mod-add-one').length };
    }""")
    check("and it becomes a row with a real slider in it",
          row["kind"] == "range" and row["value"] == "35", str(row))
    check("named, read out, and no longer in the offer list",
          row["name"] == "LFO 1" and row["reads"] == "+35%"
          and row["offered"] == every - 1,
          "%s, %d offered of %d" % (row["name"], row["offered"], every))

    print("\n--- the slider is the depth ---")
    p.locator(".over .mod-edit input[type=range]").fill("-80")
    p.wait_for_timeout(250)
    check("dragging it sets the routing",
          abs(p.evaluate("() => state.modRoutings[0].amount") + 0.8) < 1e-6,
          str(p.evaluate("() => state.modRoutings[0].amount")))
    # A box to type into since G5b, written with a true minus.
    check("and the readout follows",
          p.evaluate("() => document.querySelector('.over .mod-edit-val').value") == "\u221280%")
    # A keyboard gets this for nothing, which neither earlier design managed.
    p.locator(".over .mod-edit input[type=range]").focus()
    p.keyboard.press("ArrowRight"); p.wait_for_timeout(200)
    check("arrows work on it because it is a real input",
          abs(p.evaluate("() => state.modRoutings[0].amount") + 0.79) < 1e-6,
          str(p.evaluate("() => state.modRoutings[0].amount")))

    print("\n--- several sources, same panel ---")
    p.locator('.mod-add-one[data-add="lfo2"]').click(); p.wait_for_timeout(250)
    p.locator('.mod-add-one[data-add="env.note"]').click(); p.wait_for_timeout(250)
    # Whatever else is registered, so "nothing left to offer" stays a
    # statement about the panel rather than about how many sources exist.
    # Added in the page rather than by pointer, so that an overlay grown off the
    # foot of the window fails the check below with a measurement instead of a
    # thirty-second timeout on a click - which is how this was found, in a
    # newer Chromium whose rows are taller, and how it read until then.
    grown = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      for (let i = 0; i < 80 && document.querySelector('.mod-add-one'); i++) {
        document.querySelector('.mod-add-one').click(); await wait(60);
      }
      await wait(200);
      const node = document.querySelector('.over'), r = node.getBoundingClientRect();
      node.scrollTop = node.scrollHeight;
      const last = node.querySelectorAll('.mod-edit'), end = last[last.length - 1].getBoundingClientRect();
      return { top: r.top, bottom: r.bottom, h: r.height, win: window.innerHeight,
               scrolls: node.scrollHeight > node.clientHeight, lastBottom: end.bottom };
    }""")
    check("grown by every source, the overlay stays inside the window and its last row can be scrolled to",
          grown["top"] >= 0 and grown["bottom"] <= grown["win"] and grown["lastBottom"] <= grown["win"], str(grown))
    while p.locator(".mod-add-one").count() > 0:
        p.locator(".mod-add-one").first.click(); p.wait_for_timeout(200)
    many = p.evaluate("""() => ({
      rows: document.querySelectorAll('.over .mod-edit').length,
      add: document.querySelectorAll('.mod-add-one').length,
      routings: state.modRoutings.length,
    })""")
    check("every source is a row of its own",
          many["rows"] == every and many["routings"] == every,
          "%d rows, %d routings, %d sources" % (many["rows"], many["routings"], every))
    check("with nothing left to offer", many["add"] == 0, str(many))

    before = p.evaluate(ROUTES)
    p.locator(".over .mod-edit .mod-edit-off").first.click(); p.wait_for_timeout(250)
    after = p.evaluate(ROUTES)
    # One fewer, and the one whose cross was pressed - rather than a count,
    # which said two and meant "the three that were here when this was
    # written".
    check("and the cross on a row removes that one",
          len(after) == len(before) - 1 and before[0] not in after
          and all(r in after for r in before[1:]),
          "%s became %s" % (before, after))

    print("\n--- and the page underneath does not move ---")
    # The property both earlier designs lost. Measured across the whole range,
    # waiting for the repaint each time, because reading in the same tick
    # passes whatever the design does.
    p.keyboard.press("Escape"); p.wait_for_timeout(250)
    shape = p.evaluate("""async () => {
      /* A knob since P8c, so what must not move is the cell and the face in
         it - its box, and where the face and the reading sit. It used to be
         the slider's x and width, which a knob's hidden input (one pixel,
         out of the flow) would pass whatever the cell did. The opener sits
         at the face's shoulder out of the flow; put it back in the flow and
         three pips widen the cell, which is the failure this is for. */
      const row = document.querySelector('[data-mod-dest="gen.freq"]');
      const face = row.querySelector('.knob-face');
      const reading = row.querySelector('.reading');
      const settle = () => new Promise((done) => requestAnimationFrame(
        () => requestAnimationFrame(done)));
      const snap = () => {
        const f = face.getBoundingClientRect(), r = reading.getBoundingClientRect();
        return { h: row.offsetHeight, w: row.offsetWidth,
                 x: Math.round(f.x), y: Math.round(f.y), fw: Math.round(f.width),
                 rx: Math.round(r.x), knob: row.classList.contains('knob-row') };
      };

      state.modRoutings = []; paintRoutings(); await settle();
      const none = snap();
      addRouting('lfo1', 'gen.freq');     await settle();  const one = snap();
      addRouting('lfo2', 'gen.freq');     await settle();  const two = snap();
      addRouting('env.note', 'gen.freq'); await settle();  const three = snap();
      return { none, one, two, three, ring: !face.querySelector('.lane-span').hidden,
               ticks: face.querySelectorAll('.lane-tick').length };
    }"""); p.wait_for_timeout(200)
    same = (shape["none"] == shape["one"] == shape["two"] == shape["three"]) and shape["none"]["knob"]
    check("nought, one, two and three sources measure the same", same,
          "%s / %s / %s / %s" % (shape["none"], shape["one"], shape["two"], shape["three"]))
    # The ring and its ticks, outside the face, are what count them since G5b.
    check("and the ring and its ticks count them: one ring, two ticks", shape["ring"] and shape["ticks"] == 2, str(shape))

    print("\n--- dragging a card is the quick way ---")
    # From the modulation cards under the screen onto a control on another tab
    # than the one the patch began on: the cards stay in the side column on
    # every tab so that this works wherever the control is.
    p.evaluate("() => { state.modRoutings = []; setBenchTab('space'); paintRoutings(); }")
    p.wait_for_timeout(350)
    # Space's Turn since 30 Nov (the Plane module's Turn, the screen's
    # rotation, from F5): on Space's line, which shows its knobs once it is on.
    p.locator('.fx-on[data-fx-on="space"]').click(); p.wait_for_timeout(300)
    chip = p.locator('.mod-card[data-source="lfo1"]')
    target = p.locator('[data-mod-dest="gen.spaceTurn"]')
    cb, tb = chip.bounding_box(), target.bounding_box()
    p.mouse.move(cb["x"] + cb["width"] / 2, cb["y"] + cb["height"] / 2)
    p.mouse.down()
    p.mouse.move(tb["x"] + 40, tb["y"] + tb["height"] / 2, steps=12)
    highlighted = p.evaluate("() => document.querySelectorAll('.mod-target').length")
    p.mouse.up(); p.wait_for_timeout(300)
    check("the control lights up under the card", highlighted == 1, str(highlighted))
    check("and the drop makes a routing", p.evaluate(ROUTES) == ["lfo1>gen.spaceTurn@0.35"],
          str(p.evaluate(ROUTES)))

    print("\n--- a section's detail is moved, not copied ---")
    # Counted before it opens rather than written down here. What this is about
    # is that ALL of a section's secondary content moves and none of it stays
    # behind - not that the filter has two paragraphs, which is a fact about
    # today's prose and changed the first time a paragraph was added.
    # The oscillator on Ink: a section with prose and rows behind its dots.
    # (The trace filter was this fixture until F1 took it to Scope & measure,
    # and the plane until F5 made it a module of the rack, whose rest is
    # behind its arrow rather than the dots.)
    p.evaluate("() => setBenchTab('ink')"); p.wait_for_timeout(200)
    had = p.evaluate("""() => ({
      notes: document.querySelectorAll('#oscGroup .menu-note').length,
      rows: document.querySelectorAll('#oscGroup [data-more]').length,
    })""")
    p.locator('#oscGroup .more-dots').click(); p.wait_for_timeout(300)
    detail = p.evaluate("""() => ({
      title: document.querySelector('.over-title').textContent,
      notes: document.querySelectorAll('.over-body .menu-note').length,
      rows: document.querySelectorAll('.over-body [data-more]').length,
      stayed: document.querySelectorAll(
        '#oscGroup .menu-note, #oscGroup [data-more]'
      ).length,
      leftBehind: document.querySelectorAll('#benchBody .menu-note').length,
      dupes: (() => { const seen = new Set(), d = [];
        for (const n of document.querySelectorAll('[id]')) {
          if (seen.has(n.id)) d.push(n.id); else seen.add(n.id); }
        return d; })(),
    })""")
    check("the dots open the section's own detail", detail["title"] == "Oscillator", str(detail))
    check("with all of its prose and its secondary rows, and none left behind",
          detail["notes"] == had["notes"] and detail["rows"] == had["rows"]
          and detail["stayed"] == 0 and had["notes"] > 0,
          "%d notes and %d rows, %d stayed" % (detail["notes"], detail["rows"],
                                               detail["stayed"]))
    check("moved rather than copied, so no id is answered twice",
          detail["dupes"] == [], str(detail["dupes"]))

    p.keyboard.press("Escape"); p.wait_for_timeout(300)
    home = p.evaluate("""() => ({
      notes: document.querySelectorAll('#oscGroup .menu-note').length,
      more: document.querySelectorAll('#oscGroup [data-more]').length,
      over: document.querySelectorAll('.over').length,
      switchWorks: (() => { el.seeDry.click(); const a = state.analyseAt;
                            el.seeWet.click(); return a === 'pre' && state.analyseAt === 'post'; })(),
    })""")
    check("Escape puts it away", home["over"] == 0)
    check("and everything goes home",
          home["notes"] == had["notes"] and home["more"] == had["rows"], str(home))
    check("still wired to what it drives", home["switchWorks"], str(home))

    print("\n--- neither panel scrolls ---")
    # The thing this redesign is for. Checked in the modes that add the most
    # rows, since those are where it would first give way.
    modes = p.evaluate("""async () => {
      const settle = () => new Promise((d) => setTimeout(d, 260));
      /* Every tab, since the Bench became tabs: a mode's extra rows land on
         whichever tab their section is on, and the rule is that no tab
         scrolls - the worst of them is the answer. */
      const fits = () => {
        const body = el.benchBody, side = el.benchSide, was = benchTab;
        let worst = -Infinity, sideWorst = -Infinity, at = '';
        for (const [tab] of BENCH_TABS) {
          setBenchTab(tab);
          const over = body.scrollHeight - body.clientHeight;
          if (over > worst || over !== over) { worst = over; at = tab; }  // compare: a NaN is kept, not skipped
          sideWorst = Math.max(sideWorst, side.scrollHeight - side.clientHeight);
        }
        setBenchTab(was);
        return { body: worst, side: sideWorst, at };
      };
      const out = {};
      // The waveform, the one kind since G2: the four were each measured here.
      await settle();
      out['wave'] = fits();
      el.filterOn.checked = true; el.filterOn.dispatchEvent(new Event('change'));
      el.lagOn.checked = true; el.lagOn.dispatchEvent(new Event('change'));
      await settle();
      out['filter+lag'] = fits();
      // Poly adds its Draw row, and the switch that chooses it is three words
      // wide - which is what first made this panel scroll, by twelve pixels.
      el.midiPoly.click();
      await settle();
      out['poly+filter+lag'] = fits();
      // Two more rows with a split on - the Layers menu and the pairing (Edit A / B went to the header in G6) -
      // and a keyboard present, which the layers need and which takes the
      // bottom of the page. Then with layer B on the panel, whose note is the
      // one row B adds to the generator section.
      setScreenKeys(true);
      el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split+keys'] = fits();
      // Split by notes (16 Nov): the end, the count and the Chord window beside the pairing, in Learn's place.
      el.midiSplitBy.value = 'notes'; el.midiSplitBy.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split by notes+keys'] = fits();
      el.midiSplitBy.value = 'key'; el.midiSplitBy.dispatchEvent(new Event('change'));
      await settle();
      // The upper hand, every section its own, so each title's link shows (G6).
      document.getElementById('editHandB').click();
      document.querySelectorAll('.hand-link[aria-pressed="true"]').forEach((link) => { if (link.getAttribute('aria-pressed') === 'true') link.click(); });
      await settle();
      out['poly+split, editing B'] = fits();
      // The drawbars add the registration row under the menu, on both layers.
      el.shape.value = 'drawbars'; el.shape.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split, editing B, drawbars'] = fits();
      document.getElementById('editHandA').click();
      el.shape.value = 'drawbars'; el.shape.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split+keys, drawbars'] = fits();
      // And the morph's row, which is a slider rather than a line of text.
      el.shape.value = 'morph'; el.shape.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split+keys, morph'] = fits();
      // The plane's radius row, shown only while a limit is chosen, on the
      // Shape tab with the morph's row and three other sections.
      el[fxControl('plane', 'limit')].value = '2'; el[fxControl('plane', 'limit')].dispatchEvent(new Event('change'));
      await settle();
      out['poly+split+keys, morph, a radial limit'] = fits();
      el[fxControl('plane', 'limit')].value = '0'; el[fxControl('plane', 'limit')].dispatchEvent(new Event('change'));
      // The voice filter's rows, shown only while it is on, on the Shape tab
      // with the morph's row and four other sections.
      el.vcfType.value = '1'; el.vcfType.dispatchEvent(new Event('change'));
      await settle();
      out['poly+split+keys, morph, the voice filter on'] = fits();
      el.vcfType.value = '0'; el.vcfType.dispatchEvent(new Event('change'));
      el.shape.value = 'harmonic'; el.shape.dispatchEvent(new Event('change'));
      document.querySelectorAll('.hand-link[aria-pressed="false"]').forEach((link) => { if (link.getAttribute('aria-pressed') === 'false') link.click(); });
      document.getElementById('editHandA').click();
      el.midiLayers.value = 'off'; el.midiLayers.dispatchEvent(new Event('change'));
      setScreenKeys(false);
      el.midiDyad.click();
      return out;
    }""")
    for mode, over in modes.items():
        check("%s fits without scrolling" % mode,
              over["body"] <= 0 and over["side"] <= 0,
              "body over by %d, side by %d" % (over["body"], over["side"]))

    # Width, which the check above cannot see: a row wider than its column
    # does not scroll anything, it runs over the next column. The Draw row's
    # two menus did, by 89 px over the Trigger heading, from poly onwards.
    # Measured in the keyboard section, whose rows are the ones that grow.
    wide = p.evaluate("""async () => {
      const settle = () => new Promise((d) => setTimeout(d, 260));
      const over = () => {
        const group = el.midiGroup.getBoundingClientRect();
        return Array.from(el.midiGroup.querySelectorAll('input, select, button'))
          .filter((c) => c.getBoundingClientRect().width > 0)
          .map((c) => [c.id || c.className, Math.round(c.getBoundingClientRect().right - group.right)])
          .filter(([, by]) => by > 1);
      };
      const out = {};
      setBenchTab('play');
      setScreenKeys(true);
      el.midiPoly.click(); await settle();
      out.poly = over();
      el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change')); await settle();
      out.split = over();
      el.midiSplitLearn.click(); await settle();
      out.learning = over();
      el.midiSplitLearn.click();
      el.midiLayers.value = 'off'; el.midiLayers.dispatchEvent(new Event('change'));
      setScreenKeys(false);
      el.midiDyad.click();
      return out;
    }""")
    for mode, over in wide.items():
        check("the keyboard section's controls stay inside its column (%s)" % mode, not over, str(over))

    # And every section on every tab, which the keyboard's own check could
    # not see: the Drawbars section's Use drawbars button sat over the
    # Plane's Mirror label from the day it was added, a note and a button
    # on one line that would not fit a column.
    spill = p.evaluate("""async () => {
      const out = {};
      // The lag's row is shown only with the lag on, and the drawbars' note
      // only with another shape playing: both on, rather than trusting the
      // sections above to have left them so.
      el.lagOn.checked = true; el.lagOn.dispatchEvent(new Event('change'));
      el.shape.value = 'harmonic'; el.shape.dispatchEvent(new Event('change'));
      for (const [tab] of BENCH_TABS) {
        setBenchTab(tab);
        await new Promise((d) => setTimeout(d, 60));
        for (const g of document.querySelectorAll('.menu-group[data-home="bench"]')) {
          const box = g.getBoundingClientRect();
          if (box.width === 0) continue;
          for (const c of g.querySelectorAll('input, select, button, .reading, .menu-label')) {
            const r = c.getBoundingClientRect();
            if (r.width === 0) continue;
            const by = Math.round(r.right - box.right);
            if (by > 1) (out[tab] = out[tab] || []).push([g.id, c.id || c.className, by]);
          }
        }
      }
      el.lagOn.checked = false; el.lagOn.dispatchEvent(new Event('change'));
      setBenchTab('play');
      return out;
    }""")
    check("no control, reading or label runs past its section's edge, on any tab", not spill, str(spill))

    p.screenshot(path=f"{SHOTS}/bench-patched.png")
    check("no page errors", not bad, "; ".join(bad[:3]))
    p.close()

    # ---------------- touch -------------------------------------------------
    print("\n--- on a touch screen ---")
    ctxb = b.new_context(viewport={"width": 430, "height": 900}, has_touch=True, is_mobile=True)
    t = ctxb.new_page()
    tbad = []
    t.on("pageerror", lambda e: tbad.append("pageerror: " + str(e)))
    open_bench(t)

    # A thumb has no right button: a long press is the menu (G5b), by real
    # touches through the browser's protocol, since Playwright's own tap is short.
    face = t.locator('[data-mod-dest="gen.freq"] .knob-face').bounding_box()
    tx, ty = face["x"] + face["width"] / 2, face["y"] + face["height"] / 2
    cdp = ctxb.new_cdp_session(t)
    def long_press():
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": tx, "y": ty}]})
        t.wait_for_timeout(900)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        t.wait_for_timeout(300)
    long_press()
    check("a long press on the knob opens its menu",
          t.evaluate("() => !!document.querySelector('.over.ctx')"))
    t.locator('.ctx-item[data-item="add"][data-source="lfo1"]').tap(); t.wait_for_timeout(300)
    check("and a source can be added with one tap",
          t.evaluate(ROUTES) == ["lfo1>gen.freq@0.35"], str(t.evaluate(ROUTES)))
    long_press()
    t.locator('.ctx-item[data-item="routing"][data-source="lfo1"]').tap(); t.wait_for_timeout(350)
    check("a long press and a tap on it open the editor",
          t.evaluate("() => !!document.querySelector('.over.mod-over')"))
    size = t.evaluate("() => { const r = document.querySelector('.over .mod-edit-off').getBoundingClientRect(); return { w: r.width, h: r.height }; }")
    t.locator(".over .mod-edit-off").tap(); t.wait_for_timeout(300)
    check("and taken off with another", t.evaluate(ROUTES) == [], "%s %s" % (t.evaluate(ROUTES), size))

    t.locator(".over-close").tap(); t.wait_for_timeout(250)
    check("the close button puts it away",
          t.evaluate("() => document.querySelectorAll('.over').length") == 0)
    check("no sideways overflow",
          t.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth"))
    t.screenshot(path=f"{SHOTS}/bench-touch.png", full_page=True)
    check("no page errors on touch", not tbad, "; ".join(tbad[:3]))

    print("\n--- nothing on Play moves when something is chosen (18 Nov, play-figures.md) ---")
    # The cell invariance above, for the whole tab: every box on Play (playfigs.BOXES - the band, its
    # strip, line and modes, the settings row's fields, the figure area, its bar and subtabs, the view's
    # tools, pill, drawings and knob cells) compared to half a pixel across what the owner's rule names:
    # Two hands in Dyad, Mono and Poly; the amp's Loop, Sustain here, No sustain and a note held; each
    # filter type and its envelope's Loop; the link pills linked and not; Amp to Filter and Wave (outside
    # the view); and the Envelope's editor opening over the tabs. At the six windows, in the webfonts.
    BOX = PF.BOXES
    def play_page(w, h):
        q = b.new_page(viewport={"width": w, "height": h})
        webfonts.route(q)
        qbad = []
        q.on("pageerror", lambda e: qbad.append("pageerror: " + str(e)))
        q.goto(f"file://{ART}/scope.html?picture=0"); q.wait_for_timeout(900)
        if q.locator("#helpClose").is_visible(): q.locator("#helpClose").click()
        webfonts.settle(q)
        q.evaluate("() => { setView('bench'); setBenchTab('play'); setMidiMode('poly'); el.vcfType.value = '1'; el.vcfType.dispatchEvent(new Event('change', { bubbles: true })); setControl('vcfEnvAmt', 15); setFigSub('amp'); }")
        q.wait_for_timeout(300)
        return q, qbad
    def boxes(q, js=None, wait=150):
        if js: q.evaluate(js)
        q.wait_for_timeout(wait)
        return q.evaluate(BOX)
    def menu_item(q, key, item):
        q.locator('#ampPlot [data-handle="%s"]' % key).click(button="right"); q.wait_for_timeout(200)
        q.locator('.ctx-item[data-item="%s"]' % item).click(); q.wait_for_timeout(150)
    HANDS = "(two) => { if ((midi.layers.mode !== 'off') !== two) el.midiTwoHands.click(); }"
    CHORD = "() => { for (const n of [48, 55, 64, 67, 71, 76, 79]) midiNoteOn(n, 100); }"
    UNCHORD = "() => { for (const n of [48, 55, 64, 67, 71, 76, 79]) midiNoteOff(n); }"
    COUNT = "(c) => { el.midiSplitCount.value = String(c); el.midiSplitCount.dispatchEvent(new Event('change', { bubbles: true })); syncMidi(); }"
    # Within each state, besides where its boxes are (19 Nov, play-band.md): the line's sentence on one line,
    # nothing in the split row cut by its right edge or laid over the next thing, and nothing over the keys.
    FIT = """() => {
      const z = pageZoom || 1, R = (n) => n.getBoundingClientRect(), row = el.midiKindsRow, keys = R(el.midiStrip.closest('.kb-box'));
      const kids = [...row.querySelectorAll(':scope > .switch, :scope > .kb-own:not([hidden]) > *:not([hidden])')].filter((n) => n.getClientRects().length);
      let cut = 0, overlap = 0;
      kids.forEach((n, i) => { cut = Math.max(cut, (R(n).right - R(row).right) / z); if (i) overlap = Math.max(overlap, (R(kids[i - 1]).right - R(n).left) / z); });
      const line = el.midiStripLine;
      const over = [...el.midiGroup.querySelectorAll('.kb-split, .kb-split *, .kb-line, .kb-line *')].filter((n) => n.getClientRects().length)
        .some((n) => R(n).bottom > keys.top + 0.5 && R(n).top < keys.bottom - 0.5);
      return { cut, overlap, line: line.scrollWidth - line.clientWidth, words: line.textContent, over, spare: (R(row).right - Math.max(...kids.map((n) => R(n).right))) / z };
    }"""
    def fits(f):
        return f["cut"] <= 0.5 and f["overlap"] <= 0.5 and f["line"] <= 0 and not f["over"]
    for w, h in PF.SIZES:
        q, qbad = play_page(w, h)
        tag = "%dx%d" % (w, h)
        base = boxes(q)
        out, unfit = [], []
        def state(what, js, against, wait=200):
            bx = boxes(q, js, wait)
            ok, moved, nk = PF.same(against, bx)
            out.append((what, ok, moved, nk))
            f = q.evaluate(FIT)
            if not fits(f): unfit.append((what, f))
            return bx
        for mode in ("poly", "dyad", "mono"):
            for two in (False, True):
                if two and mode != "poly": continue
                state("%s, %s" % (mode.capitalize(), "two hands" if two else "one hand"),
                      "() => { setMidiMode('%s'); (%s)(%s); }" % (mode, HANDS, "true" if two else "false"), base, 250)
                if not two: continue
                # Each way of sharing the notes, and all that the way chosen lays out in the split row.
                for kind in ("Notes", "Layer", "Key"):
                    state("Poly, two hands, %s" % kind, "() => el.midiKind%s.click()" % kind, base)
                # Key: the split moved to a name of another width (C#4), and Learn waiting: in the mockup Learn
                # moved with the split point's name until its reading was one width.
                kb = boxes(q, "() => el.midiKindKey.click()")
                for what, js in (("the split at C#4", "() => stripSplitAt(61)"), ("the split at C4 again", "() => stripSplitAt(60)"),
                                 ("Learn waiting", "() => el.midiSplitLearn.click()"), ("Learn let go", "() => el.midiSplitLearn.click()"),
                                 ("a chord held", CHORD), ("the strip an octave up", "() => el.midiStripUp.click()"),
                                 ("and down again", "() => el.midiStripDown.click()"), ("nothing held", UNCHORD)):
                    state("Poly, Key, " + what, js, kb)
                # Notes: each count from either end, a chord held and none.
                nb = boxes(q, "() => { el.midiKindNotes.click(); el.midiEndLow.click(); (%s)(1); }" % COUNT, 250)
                for end in ("Low", "High"):
                    for held in (False, True):
                        q.evaluate(CHORD if held else UNCHORD)
                        for c in range(1, 7):
                            state("Poly, Notes, %s, %d counted, %s" % ("from the bottom" if end == "Low" else "from the top", c, "a chord held" if held else "nothing held"),
                                  "() => { el.midiEnd%s.click(); (%s)(%d); }" % (end, COUNT, c), nb, 120)
                q.evaluate(UNCHORD)
                state("Poly, Notes, the strip an octave up", "() => el.midiStripUp.click()", nb)
                q.evaluate("() => { el.midiStripDown.click(); (%s)(1); el.midiEndLow.click(); el.midiKindKey.click(); }" % COUNT)
                state("Poly, one hand again", "() => (%s)(false)" % HANDS, base)
        state("Dyad after two hands", "() => setMidiMode('dyad')", base)
        q.evaluate("() => setMidiMode('poly')")
        bad = [(what, moved, nk) for what, ok, moved, nk in out if not ok]
        check("%s: every box on Play where it was across %d states of the band (modes, one hand and two, Key, Notes and Layer, the split moved, Learn, "
              "each count from either end with a chord and without, an octave up) %s" % (tag, len(out), bad[:2] or ""), not bad)
        check("%s: and in each of them the line's sentence on one line, nothing in the split row cut or overlapping, nothing over the keys %s"
              % (tag, [(u, {k: v for k, v in f.items() if k != "words"}, f["words"]) for u, f in unfit[:2]] or ""), not unfit)
        # Wave: each of the fourteen shapes, with the Generator as its header (19 Nov), moves nothing on Play.
        wb = boxes(q, "() => { setFigSub('wave'); el.shape.value = 'sine'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); }", 300)
        shapes = q.evaluate("() => Array.from(el.shape.options).map((o) => o.value)")
        moved_w = []
        for sh in shapes:
            ok, moved, nk = PF.same(wb, boxes(q, "() => { el.shape.value = '%s'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); }" % sh, 200))
            if not ok: moved_w.append((sh, moved))
        q.evaluate("() => { el.shape.value = 'harmonic'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); setFigSub('amp'); }")
        check("%s: Wave with each of the %d shapes, the Generator its header: all %d boxes on Play where they were %s" % (tag, len(shapes), nk, moved_w[:2] or ""), not moved_w)
        # The amp's view.
        base = boxes(q, "() => setFigSub('amp')")
        bx = boxes(q, "() => el.ampLoop.click()"); ok, moved, nk = PF.same(base, bx)
        check("%s: the amp's Loop: all %d boxes where they were %s" % (tag, nk, moved or ""), ok)
        q.evaluate("() => el.ampLoop.click()")
        menu_item(q, "p2", "sustain"); ok, moved, nk = PF.same(base, boxes(q))
        check("%s: Sustain here on the peak: all %d boxes where they were %s" % (tag, nk, moved or ""), ok)
        menu_item(q, "p2", "oneshot"); ok, moved, nk = PF.same(base, boxes(q))
        check("%s: No sustain: all %d boxes where they were %s" % (tag, nk, moved or ""), ok)
        q.evaluate("() => { el.envShape.value = ''; el.envShape.dispatchEvent(new Event('input', { bubbles: true })); el.envShape.dispatchEvent(new Event('change', { bubbles: true })); }")
        bx = boxes(q, "() => msegHoldOn()", 500); ok, moved, nk = PF.same(base, bx)
        q.evaluate("() => msegHoldOff()")
        check("%s: a note held: all %d boxes where they were %s" % (tag, nk, moved or ""), ok)
        # The link pills: with two hands, each section's own and linked.
        q.evaluate("() => { (" + HANDS + ")(true); }")
        for sub, link in (("amp", "linkAmpEnv"), ("filter", "linkVcf"), ("wave", "linkGen")):
            a2 = boxes(q, "() => setFigSub('%s')" % sub, 250)
            b2 = boxes(q, "() => document.getElementById('%s').click()" % link, 200)
            ok, moved, nk = PF.same(a2, b2)
            q.evaluate("() => document.getElementById('%s').click()" % link)
            check("%s: %s's link pill, linked and the hand's own: all %d boxes where they were %s" % (tag, sub.capitalize(), nk, moved or ""), ok)
        q.evaluate("() => { (" + HANDS + ")(false); setFigSub('filter'); }"); q.wait_for_timeout(200)
        # The filter's view: each type, Off saying the filter is off, and its envelope's Loop.
        base = boxes(q)
        for t in (0, 2, 3, 4, 1):
            ok, moved, nk = PF.same(base, boxes(q, "() => el.vcfTypes.querySelector('[data-type=\"%d\"]').click()" % t))
            check("%s: the filter's type %s: all %d boxes where they were %s" % (tag, ["Off", "Low", "Band", "High", "Notch"][t], nk, moved or ""), ok)
        ok, moved, nk = PF.same(base, boxes(q, "() => el.vcfLoop.click()")); q.evaluate("() => el.vcfLoop.click()")
        check("%s: the filter envelope's Loop: all %d boxes where they were %s" % (tag, nk, moved or ""), ok)
        # The subtabs: everything outside the view stays.
        a2 = boxes(q, "() => setFigSub('amp')", 250)
        for other in ("filter", "wave"):
            ok, moved, nk = PF.same(a2, boxes(q, "() => setFigSub('%s')" % other, 250), lambda k: not k.startswith("view"))
            check("%s: Amp to %s: all %d boxes outside the view where they were %s" % (tag, other.capitalize(), nk, moved or ""), ok)
        # The Envelope's editor opening over the tabs moves nothing under it.
        a2 = boxes(q, "() => setFigSub('amp')", 250)
        ok, moved, nk = PF.same(a2, boxes(q, "() => openModCard('env.note')", 300))
        q.evaluate("() => closeModCard()")
        check("%s: the Envelope's editor open over the tabs: all %d boxes under it where they were %s" % (tag, nk, moved or ""), ok)
        if (w, h) == (1400, 900):
            # Nulls: the band 6 px taller with two hands, as testing had it; and a link pill put before the tools.
            a2 = boxes(q, "() => setFigSub('amp')")
            grown = boxes(q, "() => { (" + HANDS + ")(true); el.midiGroup.style.height = (el.midiGroup.offsetHeight + 6) + 'px'; }", 250)
            ok, moved, nk = PF.same(a2, grown)
            null("the band 6 px taller with two hands, as testing had it, is seen to move %s" % (moved[0][0] if moved else "nothing"), not ok)
            q.evaluate("() => { el.midiGroup.style.height = ''; }")
            STYLE = "(css) => { const st = document.createElement('style'); st.id = 'nullStyle'; st.textContent = css; document.head.appendChild(st); }"
            UNSTYLE = "() => { const st = document.getElementById('nullStyle'); if (st) st.remove(); }"
            # The octave buttons taken out by notes, as testing did for low and high: the line moves.
            a2 = boxes(q, "() => { (" + HANDS + ")(true); el.midiKindKey.click(); }", 250)
            q.evaluate(STYLE, "body:has(#midiKindNotes[aria-checked=true]) .kb-octs { display: none; }")
            ok, moved, nk = PF.same(a2, boxes(q, "() => el.midiKindNotes.click()", 200))
            null("the octave buttons taken out by notes, as testing did for low and high, are seen to move %s" % (moved[0][0] if moved else "nothing"), not ok)
            q.evaluate(UNSTYLE)
            # Key, Notes, Layer on the keys' top edge, as testing had it: seen to lie over the keys.
            q.evaluate(STYLE, "#midiKindsRow { grid-row: 2; align-self: start; z-index: 1; }"); q.wait_for_timeout(150)
            f = q.evaluate(FIT)
            null("Key, Notes, Layer on the keys' top edge, as testing had it, is seen to lie over the keys", f["over"])
            q.evaluate(UNSTYLE)
            # The split row narrower than what it holds: seen to be cut.
            q.evaluate(STYLE, "#midiKindsRow { width: 260px; justify-self: start; }"); q.wait_for_timeout(150)
            f = q.evaluate(FIT)
            null("a split row narrower than what it holds is seen to be cut (%.1f px)" % f["cut"], f["cut"] > 0.5)
            q.evaluate(UNSTYLE)
            # Testing's line put back, its sentence and the Chord window's in one line: seen not to fit.
            q.evaluate("() => say(el.midiStripLine, 'Lowest 2: the lower hand. Press a place for how many. Chord window: 10 ms, in Settings, and a word or two more than there is room for')")
            f = q.evaluate(FIT)
            null("testing's line put back is seen not to fit on one line (%d px over)" % f["line"], f["line"] > 0)
            q.evaluate("() => { el.midiKindKey.click(); }"); q.wait_for_timeout(150)
            # The split point's reading at its own width: Learn moves with the name, as in the mockup.
            q.evaluate(STYLE, "#midiSplitAtRead { width: auto !important; }")
            a2 = boxes(q, "() => stripSplitAt(60)", 200)
            ok, moved, nk = PF.same(a2, boxes(q, "() => stripSplitAt(61)", 200))
            null("the split point's reading at its own width is seen to move %s with C#4" % (moved[0][0] if moved else "nothing"), not ok)
            q.evaluate(UNSTYLE); q.evaluate("() => { stripSplitAt(60); (" + HANDS + ")(false); }")
            # Wave: a band sized to its shape, and the Generator's names over their controls.
            a2 = boxes(q, "() => { setFigSub('wave'); el.shape.value = 'drawbars'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); }", 250)
            q.evaluate(STYLE, ".bench-body .wave-band { height: auto !important; }")
            ok, moved, nk = PF.same(a2, boxes(q, "() => { el.shape.value = 'pulse'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); }", 250))
            null("a Wave band sized to its shape is seen to move %s" % (moved[0][0] if moved else "nothing"), not ok)
            q.evaluate(UNSTYLE)
            a2 = boxes(q, None, 200)
            q.evaluate(STYLE, ".bench-body #toneRows > .menu-row:not([data-more]) { flex-direction: column !important; display: flex !important; }")
            ok, moved, nk = PF.same(a2, boxes(q, None, 250))
            null("the Generator's names over their controls are seen to move %s" % (moved[0][0] if moved else "nothing"), not ok)
            q.evaluate(UNSTYLE); q.evaluate("() => { el.shape.value = 'harmonic'; el.shape.dispatchEvent(new Event('change', { bubbles: true })); setFigSub('amp'); }")
            a2 = boxes(q, None, 200)
            first = boxes(q, "() => { const t = el.ampEnvGroup.querySelector('.fig-tools'); t.prepend(el.linkAmpEnv); }", 200)
            ok, moved, nk = PF.same(a2, first)
            null("the link pill put before the tools is seen to move %s" % (moved[0][0] if moved else "nothing"), not ok)
        check("%s: no page errors" % tag, not qbad, "; ".join(qbad[:2]))
        q.close()
    b.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("all patching checks pass")
