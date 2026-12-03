"""The window (F8): the Size setting, the compact face, the verdict under the
screen and the rack that folds only when it has to.

What would go wrong, and what is checked for it:

- a Size button that paints itself chosen and zooms nothing, or zooms and is
  forgotten: each is pressed with the mouse, in Settings, and the page's zoom,
  the stored key and the buttons' state are read; the page is opened again
  and must come back at the size chosen, and Auto must forget it, so a fresh
  window is Auto again;
- Auto zooming the wrong windows: the plugin's minimum, 960x600, must be at
  90 and its default, 1200x680, at 100, with the edges either side of the
  thresholds (1099 and 1100 wide, 679 and 680 tall) read, so a threshold off
  by one or compared the wrong way round is seen. A window resized in place
  must change its zoom and face with it, not only one opened at that size;
- the compact face chosen from the device rather than the window, or from the
  window without the zoom: at 1400x900 it is the full face at 100 and compact
  at 125, where the page is 1120x720 to itself;
- the verdict left in a band across the window on the face, or not put back
  after Enlarge: its parent and neighbours are read on the face, enlarged, and
  after going round twice (the Scope view's round trip until G4 took it);
- the rack folding always, as F5 did, or never: with every effect on and the
  Plane open the others fold and the tab does not scroll (at 1400x900 too
  since the EQ's line, 17 Nov; it kept their knobs until then), and the null is the same rack with the fold taken
  off, which must scroll - otherwise the fold is not what fits it. Since G5a
  put the modulation row across the window, 1400x900 with two layers folds
  too, by 41 px, with the same null. A module
  switched on by a value, with no press on the rack, must fold the others too
  (paintRack), and closing the module must unfold them;
- Browse gone from the header where the face is compact - the plugin opens
  compact at 1200x680, and until 22 Nov nobody there found the browser: at
  each of fittest.py's six windows, on the site and as the plugin, with one
  hand and two, Browse is on the header's one row, the header does not
  overflow, and a real click opens the browser. The null is the old rule put
  back, which hides it at 1200x680;
- the plugin's Settings showing what the host owns (the audio device, the MIDI
  ports and their note, the on-screen keys), or the site's not showing them,
  or the plugin losing what it still reads (the Chord window, the input into
  the generator, This window). The null is the plugin's page with its mark
  taken off, which must show the host's sections again.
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

def null(name, ok):
    # A check fed a known-wrong value must go red; one that never has is not believed.
    print(("  PASS  " if not ok else "  FAIL  ") + "null: " + name)
    if ok: fails.append("null: " + name)

READ = """() => ({ zoom: pageZoom, css: document.documentElement.style.zoom,
  stored: (() => { try { return localStorage.getItem('scope.size'); } catch (e) { return 'n/a'; } })(),
  checked: ['sizeAuto', 'size90', 'size100', 'size125'].filter((id) => el[id].getAttribute('aria-checked') === 'true'),
  compact: document.body.dataset.compact !== undefined })"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    bad = []

    def open_page(ctx, w, h):
        p = ctx.new_page()
        p.set_viewport_size({"width": w, "height": h})
        p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
        p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(700)
        if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
        return p

    print("\n--- Size, pressed and remembered ---")
    ctx = b.new_context()
    p = open_page(ctx, 1400, 900)
    r = p.evaluate(READ)
    check("a fresh window is Auto, at 100, the full face", r["zoom"] == 1 and r["css"] == "" and r["stored"] is None
          and r["checked"] == ["sizeAuto"] and not r["compact"], str(r))
    def press(id):
        if not p.locator("#" + id).is_visible():
            p.locator("#menuButton").click(); p.wait_for_timeout(200)
        p.locator("#" + id).click(); p.wait_for_timeout(250)
        return p.evaluate(READ)
    r = press("size90")
    ok90 = lambda r: r["zoom"] == 0.9 and r["css"] == "0.9" and r["stored"] == "0.9" and r["checked"] == ["size90"]
    check("90% pressed: the page at 0.9, stored, and only 90% marked", ok90(r), str(r))
    null("the same check reads Auto's state as 90%", ok90({"zoom": 1, "css": "", "stored": None, "checked": ["sizeAuto"]}))
    r = press("size125")
    check("125% pressed: the page at 1.25, stored, and only 125% marked",
          r["zoom"] == 1.25 and r["css"] == "1.25" and r["stored"] == "1.25" and r["checked"] == ["size125"], str(r))
    check("and at 125 a 1400x900 window is 1120x720 to the page, so the face is compact", r["compact"], str(r))
    p.close()
    p = open_page(ctx, 1400, 900)
    r = p.evaluate(READ)
    check("opened again, it comes back at 125 with 125% marked", r["zoom"] == 1.25 and r["checked"] == ["size125"], str(r))
    r = press("size100")
    check("100% pressed: no zoom on the page, stored as 1, the full face",
          r["zoom"] == 1 and r["css"] == "" and r["stored"] == "1" and not r["compact"], str(r))
    r = press("sizeAuto")
    check("Auto pressed: the key forgotten and Auto marked", r["stored"] is None and r["checked"] == ["sizeAuto"], str(r))
    p.close()
    p = open_page(ctx, 960, 600)
    r = p.evaluate(READ)
    check("and a window opened after Auto is Auto again: 960x600 at 90", r["zoom"] == 0.9 and r["checked"] == ["sizeAuto"], str(r))
    p.close(); ctx.close()

    print("\n--- Auto, at the plugin's sizes and either side of the thresholds ---")
    # (width, height, zoom Auto must choose, compact). Compact is decided in the
    # page's pixels: 960x600 at 0.9 is 1067x667, under 1100 and 860; 1099x900
    # at 0.9 is 1221x1000, the full face.
    cases = [(960, 600, 0.9, True), (1200, 680, 1, True), (1099, 900, 0.9, False), (1100, 900, 1, False),
             (1400, 679, 0.9, True), (1400, 680, 1, True), (1400, 859, 1, True), (1400, 860, 1, False),
             (1400, 900, 1, False)]
    got = {}
    ctx = b.new_context()
    for w, h, z, c in cases:
        p = open_page(ctx, w, h)
        r = p.evaluate(READ)
        got[(w, h)] = (r["zoom"], r["compact"])
        p.close()
    want = {(w, h): (z, c) for w, h, z, c in cases}
    check("Auto's zoom and the compact face at every size, edges included", got == want,
          str({k: v for k, v in got.items() if want[k] != v}) or "all as expected")
    # The null: thresholds compared the other way at the edge - 1100 zoomed and
    # 1099 not - must be told from the page's answer.
    null("an edge read the wrong way round is not what the page does",
         got == {**want, (1099, 900): (1, True), (1100, 900): (0.9, False)})

    p = open_page(ctx, 1400, 900)
    p.evaluate("() => setView('bench')"); p.wait_for_timeout(200)
    before = p.evaluate(READ)
    p.set_viewport_size({"width": 960, "height": 600}); p.wait_for_timeout(400)
    after = p.evaluate(READ)
    cols = p.evaluate("() => el.benchBody.querySelectorAll(':scope > .bench-col').length")
    check("a window resized in place from 1400x900 to 960x600 goes to 90 and compact",
          before["zoom"] == 1 and not before["compact"] and after["zoom"] == 0.9 and after["compact"], "%s -> %s" % (before, after))
    over = p.evaluate("() => el.benchBody.scrollHeight - el.benchBody.clientHeight")
    check("and its tab is dealt again and does not scroll", over <= 0, "over %d px, %d columns" % (over, cols))
    p.set_viewport_size({"width": 1400, "height": 900}); p.wait_for_timeout(400)
    back = p.evaluate(READ)
    check("and resized back it is the full face at 100 again", back["zoom"] == 1 and not back["compact"], str(back))
    p.close(); ctx.close()

    print("\n--- the compact face as drawn: three columns, and the keys under the tab ---")
    # Ink since 18 Nov: Play is a column of three, the band, the settings row and the figures (play-figures.md).
    COLS = """() => { setView('bench'); setBenchTab('play');
      const play = [...el.benchBody.children].map((c) => c.className.split(' ')[0]).join(',');
      setBenchTab('ink');
      const W = el.benchBody.clientWidth;
      const out = { dealt: Array.from(el.benchBody.querySelectorAll(':scope > .bench-col')).filter((c) => c.children.length).length,
               ink: [...el.benchBody.children].map((c) => c.className).join(','), shown: [el.oscGroup.hidden, el.shpGroup.hidden], full: Math.floor((W + BENCH_GAP) / (BENCH_COL + BENCH_GAP)), W, play };
      setBenchTab('play'); return out; }"""
    ctx = b.new_context()
    for w, h in [(960, 600), (1100, 680)]:
        p = open_page(ctx, w, h)
        r = p.evaluate(COLS)
        # The mockup draws the minimum in three columns. Two also fit, so the fit
        # cannot tell; this is what holds the drawing.
        # Play was dealt in three here until 18 Nov; Ink holds two sections since, side by side.
        check("at %dx%d Play is its band, its settings row and its figures, a column" % (w, h), r["play"] == "bench-band,play-set,play-figs", r["play"])
        # Ink since 19 Nov (ink-figures.md): a figure area, its two sections the views under its subtabs.
        check("and Ink is its figure area, the Oscillator shown and Shaping under its subtab", r["dealt"] == 0 and r["ink"] == "play-figs ink-figs"
              and r["shown"] == [False, True], str(r))
        if (w, h) == (960, 600):
            k = p.evaluate("""async () => { setScreenKeys(true); await new Promise((r) => setTimeout(r, 250));
              const keys = document.querySelector('.screen-keys').getBoundingClientRect();
              const cards = el.modStrip.getBoundingClientRect();
              // The lowest control on the tab: what a hand reaches for.
              const ctl = Array.from(el.benchBody.querySelectorAll('input, select, button, .knob-face'))
                .map((e) => e.getBoundingClientRect()).filter((r) => r.height > 0);
              const low = Math.max(...ctl.map((r) => r.bottom));
              setScreenKeys(false);
              return { top: keys.top, height: keys.height, bottom: keys.bottom, cards: cards.bottom, low }; }""")
            # Since G5a the cards are a row along the foot, over the Picture
            # section, and the keys cover them both while they are up, as they
            # covered the Picture section before: under the cards, as they
            # stopped while the cards were in the screen's column, they would
            # have 76 px for their bar and their keys. What they must not cover
            # is the tab: it is what is played with while the keys are up.
            check("at 960x600 the keys stop under the tab's lowest control, over the modulation row",
                  k["top"] >= k["low"] and k["top"] < k["cards"], str(k))
            # The null: keys at the full face's 175 px from the same foot.
            full_top = k["bottom"] - 175
            check("null: keys at the full face's height from the same foot would cover the tab's lowest control",
                  full_top < k["low"], "top would be %.0f, the lowest control ends at %.0f" % (full_top, k["low"]))
        p.close()
    ctx.close()

    print("\n--- the verdict under the screen ---")
    ctx = b.new_context()
    p = open_page(ctx, 1400, 900)
    WHERE = """() => { const d = el.dock; return { parent: d.parentElement.className.split(' ')[0] || d.parentElement.tagName,
      before: d.nextElementSibling && d.nextElementSibling.id, after: d.previousElementSibling && d.previousElementSibling.tagName,
      shown: el.verdict.getBoundingClientRect().height > 0,
      under: el.verdict.getBoundingClientRect().top >= el.benchScope.getBoundingClientRect().bottom - 1 } }"""
    # Picture only off, so the verdict is shown enlarged; it hides it otherwise (enlargetest.py).
    p.evaluate("() => { enlarge.pictureOnly = false; setEnlarged(true); }"); p.wait_for_timeout(200)
    scope0 = p.evaluate(WHERE)
    p.evaluate("() => setEnlarged(false)"); p.wait_for_timeout(200)
    bench = p.evaluate(WHERE)
    # The column's last thing since G5a, when the modulation cards it sat over
    # went to a row across the window.
    check("on the face the verdict is in the screen's column, under the screen, the column's last thing",
          bench["parent"] == "bench-side" and bench["before"] is None and bench["shown"] and bench["under"], str(bench))
    null("Enlarge's place is not the face's", scope0["parent"] == "bench-side" and scope0["before"] is None)
    p.evaluate("() => { setEnlarged(false); setEnlarged(true); setEnlarged(false); setEnlarged(true); }"); p.wait_for_timeout(200)
    scope1 = p.evaluate(WHERE)
    check("enlarged it is a line under the enlarged screen, the same after going round twice",
          scope1["parent"] == scope0["parent"] and scope1["before"] == scope0["before"] and scope1["after"] == scope0["after"]
          and scope1["shown"] and scope0["parent"] == "wrap" and scope0["after"] == "DIV", "%s / %s" % (scope0, scope1))
    p.evaluate("() => { setEnlarged(false); enlarge.pictureOnly = true; paintEnlarge(); }"); p.wait_for_timeout(200)
    back = p.evaluate(WHERE)
    check("and back on the face it is where it was", back == bench, "%s / %s" % (bench, back))
    check("and there is one verdict on the page", p.evaluate("() => document.querySelectorAll('#verdict, #dock').length") == 2)
    p.close(); ctx.close()

    print("\n--- the rack folds only when it has to ---")
    RACK = """async ([layers]) => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      setView('bench'); setBenchTab('space'); await wait(150);
      // A split needs a keyboard present: the screen's, as fittest has it.
      if (layers) { setScreenKeys(true); await wait(100); setMidiMode('poly'); el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change'));
                    await wait(120); document.getElementById('editHandB').click();
                    document.querySelectorAll('.fx-head .hand-link[aria-pressed="true"]').forEach((link) => link.click());
                    await wait(120); }
      /* Read back, so a case that never split (no source yet, say) cannot pass
         as one: the modules' links shown and each the upper hand's own (G6;
         the Plane's and the Delay's Layers rows until then). */
      const links = [...document.querySelectorAll('.fx-head .hand-link')];
      const layered = links.length === 7 && links.every((link) => !link.hidden && link.getAttribute('aria-pressed') === 'false');
      for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix')]) setControl(id, 40);
      await wait(600);
      openFx('plane', true); await wait(200);
      const rack = document.getElementById('rackGroup');
      /* The tab's overflow, the rack's list's counted (R4): the body no longer grows past the tab,
         the list scrolls inside it, and a rack nobody grew may do neither. */
      const overNow = () => Math.max(el.benchBody.scrollHeight - el.benchBody.clientHeight, el.rackList.scrollHeight - el.rackList.clientHeight);
      const read = () => ({ tight: rack.dataset.tight !== undefined,
        over: overNow(),
        knobs: ['phaser', 'chorus', 'delay'].map((fx) =>
          getComputedStyle(document.querySelector('.fx-module[data-fx="' + fx + '"] .fx-main')).display !== 'none') });
      const open = read();
      // The null: the same rack with the fold taken off, measured in the same frame.
      delete rack.dataset.tight; const unfolded = overNow();
      if (open.tight) rack.dataset.tight = '';
      openFx(null); await wait(150);
      const closed = read();
      // The null for the nothing-open case (30 Nov): the fold taken off, measured in the same frame.
      const wasTight = rack.dataset.tight !== undefined;
      delete rack.dataset.tight; closed.unfolded = overNow();
      if (wasTight) rack.dataset.tight = '';
      /* A module switched on by a value, no press on the rack: the Plane open
         with the others off (folded to their lines by being off), then their
         mixes written as a host knob would. */
      for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix')]) setControl(id, 0);
      await wait(600); openFx('plane', true); await wait(200);
      const offOpen = read();
      for (const id of [fxControl('delay', 'mix'), fxControl('chorus', 'mix'), fxControl('phaser', 'mix')]) setControl(id, 40);
      await wait(700);
      const valued = read();
      const valuedOn = ['phaser', 'chorus', 'delay'].map((fx) => document.querySelector('.fx-module[data-fx="' + fx + '"]').dataset.on);
      openFx(null);
      return { layered, open, unfolded, closed, offOpen, valued, valuedOn };
    }"""
    ctx = b.new_context()
    for w, h, layers in [(1400, 900, False), (1400, 900, True), (1200, 680, False), (1200, 680, True)]:
        p = open_page(ctx, w, h)
        # The sound started, as a player starts it: a split needs a source to lay out.
        p.locator("#trace").click(position={"x": 5, "y": 5}); p.wait_for_timeout(600)
        r = p.evaluate(RACK, [layers])
        tag = "%dx%d%s" % (w, h, ", two layers" if layers else "")
        check("at %s the rack's links are %s, each the upper hand's own" % (tag, "on show" if layers else "hidden"),
              r["layered"] == layers)
        # Two layers at 1400x900 folded from G5a to G6: the modulation row
        # across the window took 87 px from the tabs, and the layered rack
        # with its Layers rows was 41 over unfolded. G6 took those rows for
        # each module's link on its line, and two layers keep their knobs
        # there again, as one layer does, as drawn.
        # Since the EQ (17 Nov) 1400x900 folds as well: its line is 52 px,
        # and the rack with the Plane open and the others' knobs showing had
        # 15 to spare, so it is 37 over unfolded. The rule is the room, not
        # the window, and the null below still sees that the fold is what fits.
        check("at %s, every effect on and the Plane open, the others fold to their lines and the tab does not scroll" % tag,
              r["open"]["tight"] and not any(r["open"]["knobs"]) and r["open"]["over"] <= 0, str(r["open"]))
        check("null: unfolded, the same rack at %s scrolls, so the fold is what fits it" % tag, r["unfolded"] > 0,
              "%d px over" % r["unfolded"])
        # Off, the others are already lines (and since the EQ's sixth line,
        # tight ones), so what is held is that the mixes switching them on
        # grow no knobs and leave the tab unscrolled within the repaint.
        check("at %s, switched on by their mixes with the Plane open, the others fold within the rack's repaint" % tag,
              r["offOpen"]["over"] <= 0 and r["valued"]["tight"] and not any(r["valued"]["knobs"]) and r["valued"]["over"] <= 0
              and r["valuedOn"] == ["1", "1", "1"], "%s -> %s %s" % (r["offOpen"], r["valued"], r["valuedOn"]))
        # Since 30 Nov the rack folds by room with nothing open too: Space's
        # seventh line left every effect on and nothing open 22 px over at
        # 1200x680. Where there is room the knobs show, as drawn.
        check("at %s, with nothing open, the tab does not scroll, and the rack folds only if it would with the knobs showing" % tag,
              r["closed"]["over"] <= 0 and r["closed"]["tight"] == (r["closed"]["unfolded"] > 0)
              and all(r["closed"]["knobs"]) != r["closed"]["tight"], str(r["closed"]))
        if w == 1400 and not layers:
            check("and at 1400x900 with one hand there is room: the modules show their knobs", all(r["closed"]["knobs"]), str(r["closed"]))
        p.close()
    ctx.close()

    print("\n--- the screen's axis names inside it ---")
    # From a review of testing (19 Nov): the X-Y screen's vertical name ("Right ->") ran 4 px off the canvas's
    # left edge at every window, the plot being 16 px in and the name 10 px left of it. Read off the screen's
    # own pixels, beside the plot: ink left of the plot (the name is drawn), and none in the canvas's first two
    # columns or last two rows (nothing of it cut off). The null draws the name where it was, on the canvas,
    # and reads it the same way.
    SIDE = """(redraw) => {
      const c = el.trace, g = c.getContext('2d'), k = c.width / c.getBoundingClientRect().width * (pageZoom || 1);
      if (redraw) { g.save(); g.setTransform(k, 0, 0, k, 0, 0); g.fillStyle = ink['text-soft']; g.font = '10px ' + getComputedStyle(document.body).fontFamily;
        g.textAlign = 'center'; g.translate(plot.x - 10, plot.y + plot.h / 2); g.rotate(-Math.PI / 2); g.textBaseline = 'bottom'; g.fillText('Right \u2192', 0, 0); g.restore(); }
      const W = c.width, H = c.height, d = g.getImageData(0, 0, W, H).data, bg = [d[0], d[1], d[2]];
      const inked = (x, y) => { const i = (y * W + x) * 4; return Math.abs(d[i] - bg[0]) + Math.abs(d[i + 1] - bg[1]) + Math.abs(d[i + 2] - bg[2]) > 60; };
      const left = Math.floor(plot.x * k) - 1, y0 = Math.floor((plot.y + plot.h * 0.25) * k), y1 = Math.floor((plot.y + plot.h * 0.75) * k);
      let drawn = 0, edge = 0, foot = 0;
      for (let y = y0; y < y1; y++) for (let x = 0; x < left; x++) if (inked(x, y)) { drawn++; if (x < Math.floor(2 * k)) edge++; }
      for (let y = H - Math.floor(2 * k); y < H; y++) for (let x = 0; x < W; x++) if (inked(x, y)) foot++;
      return { drawn, edge, foot, plotX: plot.x };
    }"""
    ctx = b.new_context()
    for w, h in [(1660, 1050), (1400, 900), (1100, 860), (1200, 680), (1100, 680), (960, 600)]:
        p = open_page(ctx, w, h)
        p.evaluate("() => { el.dispXY.click(); }"); p.wait_for_timeout(500)
        r = p.evaluate(SIDE, False)
        check("at %dx%d the X-Y screen's names are drawn inside it: ink beside the plot, none at the canvas's left edge or foot" % (w, h),
              r["drawn"] > 20 and r["edge"] == 0 and r["foot"] == 0, str(r))
        if (w, h) == (1400, 900):
            n = p.evaluate(SIDE, True)
            null("the name drawn where testing drew it is seen at the canvas's edge (%d px of ink there)" % n["edge"], n["edge"] == 0)
        p.close()
    ctx.close()
    print("\n--- Browse in the header at every window, the plugin's included ---")
    # The plugin opens compact (1200x680), and until 22 Nov the compact face dropped Browse, the preset's name
    # opening the browser in its place: in the plugin nobody found the way in. At each of fittest.py's windows,
    # on the site and as the plugin (window.__JUCE__ is what the page reads, IN_PLUGIN), with one hand and two
    # (the header's widest, with Editing in it): Browse is drawn, on the header's one row, the header not
    # overflowing, and a real click on it opens the browser.
    BROWSE = """async (two) => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
      if (two) { setMidiMode('poly'); el.midiLayers.value = 'layer'; el.midiLayers.dispatchEvent(new Event('change')); await wait(150); }
      const head = document.querySelector('.head'), b = el.presetBrowse.getBoundingClientRect(), h = head.getBoundingClientRect();
      const name = el.preset.getBoundingClientRect();
      const kids = Array.from(head.children).map((c) => c.getBoundingClientRect()).filter((r) => r.height > 0);
      return { w: b.width, h: b.height, inRow: b.top >= h.top - 1 && b.bottom <= h.bottom + 1 && b.top < name.bottom && b.bottom > name.top,
               oneRow: Math.max(...kids.map((r) => r.top)) - Math.min(...kids.map((r) => r.top)) < name.height,
               fits: head.scrollWidth <= head.clientWidth + 1, hands: !document.getElementById('handsPick').hidden,
               compact: document.body.dataset.compact !== undefined, plugin: IN_PLUGIN };
    }"""
    WINDOWS = [(1660, 1050), (1400, 900), (1100, 860), (1200, 680), (1100, 680), (960, 600)]
    def browse_page(w, h, plugin, old_rule=False):
        ctx = b.new_context(viewport={"width": w, "height": h})
        if plugin: ctx.add_init_script("window.__JUCE__ = {};")
        p = ctx.new_page()
        p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
        p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(1500)
        if old_rule: p.add_style_tag(content="[data-compact] #presetBrowse { display: none; }")
        return ctx, p
    for w, h in WINDOWS:
        for plugin in (False, True):
            ctx, p = browse_page(w, h, plugin)
            r1 = p.evaluate(BROWSE, False)
            p.click("#presetBrowse"); p.wait_for_timeout(200)
            opened = p.evaluate("() => el.presetDialog.open && el.presetSaving.hidden")
            p.keyboard.press("Escape"); p.wait_for_timeout(150)
            r2 = p.evaluate(BROWSE, True)
            where = "%dx%d %s" % (w, h, "in the plugin" if plugin else "on the site")
            check("%s Browse is in the header's one row, the header not overflowing, with one hand and two, and a click opens the browser" % where,
                  all(r["w"] > 20 and r["inRow"] and r["oneRow"] and r["fits"] for r in (r1, r2)) and r2["hands"] and opened
                  and r1["plugin"] == plugin, "%s / %s; opened %s" % (r1, r2, opened))
            ctx.close()
    # The null: the rule the compact face had until 22 Nov hides it where the face is compact.
    ctx, p = browse_page(1200, 680, True, old_rule=True)
    r = p.evaluate(BROWSE, False)
    null("with the compact face's old rule, Browse at the plugin's 1200x680 is drawn (%s)" % r, r["w"] > 20 and r["compact"])
    ctx.close()

    print("\n--- Settings in the plugin shows only what the host does not own ---")
    # In the plugin the audio device, the MIDI ports, their note and the on-screen keys are the host's (22 Nov),
    # hidden by html[data-plugin] [data-host-owns]; the site still shows them. What stays is what the instrument
    # or the face reads: the Chord window, the input into the generator, This window.
    SETTINGS = """() => {
      const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
      el.menuButton.click();
      const size = (id) => { const r = document.getElementById(id).getBoundingClientRect(); return r.width * r.height; };
      const owned = HOST_OWNS.filter((id) => !document.getElementById(id).classList.contains('menu-note'));
      return { owns: HOST_OWNS, shown: owned.filter((id) => size(id) > 0), kept: ['midiSplitWindowRow', 'inputGroup', 'windowGroup'].filter((id) => size(id) > 0),
               open: !el.menuPanel.hidden };
    }"""
    for w, h in [(1200, 680), (1400, 900)]:
        ctx, p = browse_page(w, h, False)
        site = p.evaluate(SETTINGS); ctx.close()
        ctx, p = browse_page(w, h, True)
        plug = p.evaluate(SETTINGS)
        # The null: the plugin's page with its mark taken off shows the host's sections again, so the rule is what hides them.
        p.evaluate("() => { el.menuButton.click(); delete document.documentElement.dataset.plugin; }")
        unmarked = p.evaluate(SETTINGS); ctx.close()
        want = {"audioGroup", "midiInRow", "midiOutRow", "keysOpenRow"}
        check("%dx%d: the site's Settings shows the audio device, the MIDI ports and the on-screen keys" % (w, h),
              site["open"] and want <= set(site["shown"]) and len(site["kept"]) == 3, str(site))
        check("%dx%d: the plugin's Settings shows none of them, and keeps the Chord window, the input into the generator and This window" % (w, h),
              plug["open"] and plug["shown"] == [] and want <= set(plug["owns"]) and len(plug["kept"]) == 3, str(plug))
        null("%dx%d: the plugin's page without its mark hides the host's sections (%s shown)" % (w, h, unmarked["shown"]), unmarked["shown"] == [])

    b.close()

if bad:
    print("  FAIL  the page threw: " + "; ".join(bad[:3])); fails.append("pageerror")
print("\n%d failed" % len(fails) if fails else "\nall passed")
sys.exit(1 if fails else 0)
