"""The morph between two sets of sliders, and the macros' going.

Not morphtest.py, which is the shape morph - sine through square. This was
macrotest.py, Stage L's macros and the morph, until P8d cut the macros (the
plugin's host knobs are the loop's own controls now); the morph's checks are
kept whole, and the macros' are replaced by checks that they have gone and
that an old code naming them loads as its nearest survivor.

Against the way each would fail:

- a morph that is a straight line where it should not be, or reaches what it
  should not: halfway between 220 and 880 is 440, not 550; the amplitude is
  halfway; the generator hears both; a menu set differently in A and B is
  left alone; the fader, the keys' strike and the Picture amount are never
  stored;
- a morph that fights the hand: at rest it leaves a slider the hand moved,
  and only moving the fader takes it back;
- a fader the matrix cannot drive: a source on it moves every slider;
- a morph that outlives its sound, or is lost with it: a preset clears it; a
  code brings both ends back exactly, and short;
- macros half gone: a knob, a source, a family or a preset section left
  behind, or an old code whose macro routes are kept by name, moving nothing.
"""
import os
from playwright.sync_api import sync_playwright
import corpus

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

STUB = """
  window.__wait = (ms) => new Promise((r) => setTimeout(r, ms));
  window.__set = (id, v, kind) => { el[id].value = String(v); el[id].dispatchEvent(new Event(kind || 'input')); };
  // The generator's pitch as drawn: upward crossings of lane one over a
  // tenth of a second, the generator silent so it runs on this thread.
  window.__pitch = async () => {
    await __wait(250);
    const w = state.source.getLatestWindow(8820)[0], rate = state.source.sampleRate || 44100;
    let ups = 0;
    for (let i = 1; i < w.length; i++) if (w[i - 1] <= 0 && w[i] > 0) ups++;
    return ups * rate / w.length;
  };
"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME,
                           args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.on("console", lambda m: bad.append("console: " + m.text)
         if m.type == "error" and "ERR_CERT" not in m.text else None)
    p.add_init_script(STUB)
    # The picture stage out (?picture=0): this suite measures something else,
    # and the stage, on in everything played, is stagetest.py's and looptest.py's.
    p.goto(f"file://{ART}/scope.html?picture=0"); p.wait_for_timeout(700)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()

    print("\n--- the macros, gone ---")
    gone = p.evaluate("""() => {
      const ids = Array.from(document.querySelectorAll('[id]')).map((e) => e.id).filter((id) => /^macro/i.test(id));
      const sources = Array.from(MOD_SOURCES.keys()).filter((id) => id.startsWith('macro.'));
      const families = SOURCE_FAMILIES.map(([id]) => id);
      const sections = PRESETS.map(([name]) => name);
      const morphHome = homeOf(el.morphGroup), title = el.morphGroup.querySelector('.menu-title').textContent;
      // A version-5 code with the macros set, named and routed, read the way
      // a pasted code is read, and loaded.
      const old = { v: 5, mac1: 40, mac3: 100, macroNames: 'Brighten|Grit|Space|Swirl', freq: 330,
                    mod: 'macro.1>gen.vcf@0.700;lfo1>gen.amp@0.400;macro.2>gen.drive@0.800' };
      /* The site's codec, the compiled core's (setupCodec.kind "wasm"). The
         page's own was read beside it until stage 5's step 6 (decodeSetupHere),
         since a check on decodeSetup alone never ran the page's own pass. */
      const read = decodeSetup(btoa(JSON.stringify(old)));
      const codec = setupCodec.kind;
      restore(read);
      const kept = state.modRoutings.map((r) => r.sourceId + '>' + r.destId);
      // The null: the same code stamped version 6 keeps what it says, so a
      // pass that did nothing would read the same as this.
      const stamped = decodeSetup(btoa(JSON.stringify(Object.assign({}, old, { v: 6 }))));
      restore({});
      return { ids, sources, families, sections, morphHome, title, read, codec, kept, stamped,
               version: SETUP_VERSION };
    }""")
    print("    %s" % {k: gone[k] for k in ("ids", "sources", "morphHome", "title", "kept", "version")})
    check("no macro knob, name, source, family or preset section is left on the page",
          gone["ids"] == [] and gone["sources"] == [] and "macros" not in gone["families"]
          and "Macros" not in gone["sections"], str(gone["ids"] + gone["sources"]))
    check("the morph keeps a section of its own, in the header's Perform menu since F3", gone["morphHome"] == "perform"
          and gone["title"] == "Morph", "%s %s" % (gone["morphHome"], gone["title"]))
    # Up to the current version, whatever that is now: the version-7 and -8
    # passes (the latch, the kaleidoscope) came after this was written and
    # leave a code with none of their fields as it was.
    migrated = lambda r: (r["v"] == gone["version"] and r["freq"] == 330 and r["mod"] == "lfo1>gen.amp@0.400"
                          and not any(k in r for k in ("mac1", "mac3", "macroNames")))
    check("a version-5 code loses the macros' values, names and routes, and keeps the rest as written - "
          "read by the site's compiled codec",
          gone["version"] >= 7 and gone["codec"] == "wasm" and migrated(gone["read"])
          and gone["kept"] == ["lfo1>gen.amp"], "%s / %s" % (gone["read"], gone["kept"]))
    check("null: the same code marked version 6 keeps its macro routes, so the pass is what took them",
          all("macro.1>gen.vcf@0.700" in r["mod"] and r.get("mac1") == 40 for r in (gone["stamped"],)),
          "%s" % gone["stamped"])

    print("\n--- the morph ---")
    blend = p.evaluate("""async () => {
      const out = {};
      __set('shape', 'saw', 'change'); __set('freq', 220); __set('amp', 55);
      el.morphStoreA.click();
      out.stored = { pos: el.morphPos.value, a: el.morphStoreA.getAttribute('aria-pressed'),
                     b: el.morphStoreB.getAttribute('aria-pressed'), note: el.morphNote.textContent };
      __set('freq', 880); __set('amp', 100); __set('shape', 'square', 'change');
      el.morphStoreB.click();
      out.both = { pos: el.morphPos.value, b: el.morphStoreB.getAttribute('aria-pressed'),
                   note: el.morphNote.textContent, moving: morphMoving() };
      out.kept = MORPH_IDS.filter((id) => ['morphPos', 'keysVelocity', 'pictureAmount', 'timebase', 'zoom',
                                           'level', 'position', 'holdoff'].includes(id));
      out.has = ['freq', 'vcfCut', fxControl('delay', 'mix'), fxControl('plane', 'radius'), 'tempo', 'filterCutoff', 'lag'].every((id) => MORPH_IDS.includes(id));
      __set('morphPos', 50); await __wait(120);
      out.half = { freq: Number(el.freq.value), amp: Number(el.amp.value), genFreq: genSettings().freq,
                   genAmp: genSettings().amp, shape: el.shape.value };
      __set('morphPos', 0); await __wait(120);
      out.zero = { freq: Number(el.freq.value), amp: Number(el.amp.value), shape: el.shape.value };
      // The hand, with the fader at rest.
      __set('morphPos', 50); await __wait(120);
      __set('amp', 20); await __wait(200);
      out.hand = Number(el.amp.value);
      __set('morphPos', 60); await __wait(120);
      out.moved = Number(el.amp.value);
      return out;
    }""")
    print("    %s" % blend)
    check("storing an end puts the fader there, marks it stored, and the note says what is left to do",
          blend["stored"] == {"pos": "0", "a": "true", "b": "false",
                              "note": "A is stored. Change the sound and store B."}
          and blend["both"]["pos"] == "100" and blend["both"]["b"] == "true", str(blend["stored"]))
    check("and with both, it counts what moves: two sliders, and the menu is not one of them",
          # In the page's order, which since G7 has Level in the Generator, before Frequency on Ink.
          blend["both"]["moving"] == ["amp", "freq"]
          and blend["both"]["note"] == "2 sliders move between A and B. Menus, switches and the scope's view stay as they are.",
          str(blend["both"]))
    check("halfway, the pitch is an octave from each end, 440 not 550, and the amplitude is halfway",
          blend["half"]["freq"] == 440 and blend["half"]["amp"] == 78, str(blend["half"]))
    check("and the generator hears it, as it hears a hand on the slider",
          blend["half"]["genFreq"] == 440 and abs(blend["half"]["genAmp"] - 0.78) < 1e-9,
          "%s, %s" % (blend["half"]["genFreq"], blend["half"]["genAmp"]))
    check("at nought it is A, but a menu set differently in A and B stays where it is",
          blend["zero"] == {"freq": 220, "amp": 55, "shape": "square"}, str(blend["zero"]))
    check("the fader, the keys' strike, the Picture amount and the scope's view are never stored; the tempo, "
          "the trace filter and the lag are",
          blend["kept"] == [] and blend["has"], "%s, %s" % (blend["kept"], blend["has"]))
    check("at rest it leaves a slider the hand has moved, and moving the fader takes it back",
          blend["hand"] == 20 and blend["moved"] == round(55 + 45 * 0.6), "%s then %s" % (blend["hand"], blend["moved"]))

    # A note held in Mono, so the pitch is the slider's: the site waits for a
    # note since 10 Nov, and this heard the tone it drew with none.
    corpus.held_tone(p)
    driven = p.evaluate("""async () => {
      /* A source the instrument has, held still: since stage 5, step 5b's
         second half where the fader stands is the instrument's offset (its
         matrix's, posted with the screen's), and the face's walk follows it.
         Until then a source of this suite's own, registered on the page
         alone, moved the page's own sum, which the instrument never heard.
         LFO 1 as a square at its slowest, a hundredth of a hertz, restarted
         by a lock let go: a constant at its depth for fifty seconds. */
      const fire = (id, v, kind) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event(kind)); };
      openModCard('lfo1'); fire('lfoShape0', 'square', 'change'); fire('lfoRate0', '1', 'input');
      fire('lfoSync0', '4', 'change'); fire('lfoSync0', '', 'change'); await __wait(300);
      const square = lfos[0].value;
      __set('morphPos', 0); await __wait(120);
      addRouting('lfo1', 'morph.pos');
      const r = state.modRoutings.find((x) => x.sourceId === 'lfo1' && x.destId === 'morph.pos');
      setDepth(r, 50, true); await __wait(400);
      const half = { freq: Number(el.freq.value), pitch: await __pitch() };
      setDepth(r, 100, true); await __wait(400);
      const full = { freq: Number(el.freq.value), pitch: await __pitch() };
      dropRoutingOn('lfo1', 'morph.pos'); await __wait(400);
      const back = Number(el.freq.value);
      // The null: the same routing told the page alone, which the instrument never hears.
      state.modRoutings.push({ sourceId: 'lfo1', destId: 'morph.pos', amount: 1 }); await __wait(400);
      const alone = Number(el.freq.value);
      state.modRoutings.pop(); touchRoutings();
      return { square, half, full, back, alone };
    }""")
    print("    %s" % driven)
    # And let go, since a held note sets the pitch a setup loaded after it names.
    p.evaluate("() => midiPanic()")
    # Geometric in the frequency (MORPH_GEOMETRIC): A's 220 to B's 880 is two octaves, so t is 2^(2t) of 220.
    sq = driven["square"]
    want = lambda t: round(220 * 4 ** max(0, min(1, t)))
    check("a source on the fader drives the morph: half way and all the way at its depth, and the generator plays it",
          sq > 0.5 and driven["half"]["freq"] == want(0.5 * sq) and driven["full"]["freq"] == want(sq) and driven["back"] == 220
          and abs(driven["full"]["pitch"] - want(sq)) < 15, "square %.3f, wanted %d and %d: %s" % (sq, want(0.5 * sq), want(sq), driven))
    check("null: the same routing told the page alone moves nothing", driven["alone"] == 220, str(driven["alone"]))

    print("\n--- in a setup code ---")
    code = p.evaluate("""async () => {
      /* A slider A moved off its default and B left on it: the phase, 45 in
         A and 90 - where the page starts it - in B. Without one, B stored
         against the defaults and read back against A came out the same, and
         the mutation pass could not tell the two apart. */
      __set('morphPos', 0); await __wait(120);
      __set('phase', 45); el.morphStoreA.click();
      const phases = [morph.a.phase, morph.b.phase, Number(el.phase.defaultValue)];
      __set('morphPos', 30); await __wait(120);
      const a = JSON.stringify(morph.a), b = JSON.stringify(morph.b);
      const snap = snapshot(), text = encodeSetup(snap);
      // A preset has no morph, and loading one clears it.
      restore({ freq: 330 }); await __wait(120);
      __set('morphPos', 80); await __wait(120);
      const cleared = { a: morph.a, b: morph.b, freq: Number(el.freq.value), note: el.morphNote.textContent };
      restore(decodeSetup(text)); await __wait(150);
      const back = { a: JSON.stringify(morph.a) === a, b: JSON.stringify(morph.b) === b,
                     pos: el.morphPos.value, freq: Number(el.freq.value), amp: Number(el.amp.value) };
      __set('morphPos', 100); await __wait(120);
      back.toB = Number(el.freq.value);
      // Nothing different: nothing to move.
      el.morphStoreA.click(); el.morphStoreB.click();
      const same = el.morphNote.textContent;
      restore({});
      return { length: text.length, cleared, back, same, phases };
    }""")
    print("    %s" % code)
    check("a preset clears the morph: the fader moves nothing and the note starts again",
          code["cleared"]["a"] is None and code["cleared"]["b"] is None and code["cleared"]["freq"] == 330
          and code["cleared"]["note"].startswith("Store A"), str(code["cleared"]))
    check("a code brings both ends back exactly, and the fader where it was, in under a kilobyte",
          code["back"]["a"] and code["back"]["b"] and code["back"]["pos"] == "30"
          and code["back"]["freq"] == round(220 * 4 ** 0.3) and code["back"]["toB"] == 880
          and code["length"] < 1000 and code["phases"] == [45, 90, 90],
          "%s, %d characters, phases %s" % (code["back"], code["length"], code["phases"]))
    check("and two ends that are the same say so", code["same"] == "A and B are the same: nothing to move.",
          code["same"])

    print("\n--- the scope's view stays where the player set it (G8) ---")
    # Two ends that differ in every one of the view's five and in two sound
    # controls - the cutoff, and the tempo, which is heard - and then the
    # player sets a view of their own, as one would while sliding. The view
    # must stay theirs at every point of the fader while both sound controls
    # walk. The null puts the five back into the walk, as the list was until
    # G8, and stores the same ends: the view then moves, so the check can fail.
    # Every timebase here is 8 or under: past it the buffer has no room and the
    # slider is put back to 8, which read at first as a morph that moved it.
    VIEW =["timebase", "zoom", "level", "position", "holdoff"]
    view = p.evaluate("""async (view) => {
      const ends = [{ timebase: 3, zoom: 0, level: -400, position: 10, holdoff: 0, vcfCut: 200, tempo: 90 },
                    { timebase: 6, zoom: 12, level: 500, position: 60, holdoff: 30, vcfCut: 900, tempo: 150 }];
      const mine = { timebase: 5, zoom: 4, level: 100, position: 25, holdoff: 10 };
      const put = (vals) => { for (const [id, v] of Object.entries(vals)) __set(id, v); };
      const read = () => Object.assign(Object.fromEntries([...view, 'vcfCut', 'tempo'].map((id) => [id, Number(el[id].value)])),
                                       { bpm: transport.bpm });
      const run = async () => {
        restore({}); await __wait(150);
        __set('morphPos', 0); await __wait(120);
        put(ends[0]); el.morphStoreA.click();
        put(ends[1]); el.morphStoreB.click();
        put(mine); await __wait(60);
        const seen = [];
        for (const at of [25, 50, 100, 0]) { __set('morphPos', at); await __wait(120); seen.push(read()); }
        return seen;
      };
      const now = await run();
      // The null: the list as it was before G8.
      MORPH_IDS.push(...view);
      let old;
      try { old = await run(); } finally { for (const id of view) MORPH_IDS.splice(MORPH_IDS.indexOf(id), 1); }
      const back = view.filter((id) => MORPH_IDS.includes(id));
      restore({}); await __wait(120);
      return { now, old, mine, back };
    }""", VIEW)
    print("    now %s\n    old %s" % (view["now"], view["old"]))
    still = lambda seen: all(all(r[k] == v for k, v in view["mine"].items()) for r in seen)
    check("sliding from A to B and back leaves the timebase, the zoom and the trigger's level, position and "
          "holdoff where the player set them", still(view["now"]), str(view["now"]))
    check("while the cutoff and the tempo walk: a quarter, half, all the way and back, and the clock plays the tempo",
          [(r["vcfCut"], r["tempo"], r["bpm"]) for r in view["now"]] == [(375, 105, 105), (550, 120, 120), (900, 150, 150), (200, 90, 90)],
          str([(r["vcfCut"], r["tempo"], r["bpm"]) for r in view["now"]]))
    null_view = not still(view["old"]) and all(view["old"][2][k] == v for k, v in
                                               {"timebase": 6, "zoom": 12, "level": 500, "position": 60, "holdoff": 30}.items())
    check("null: with the view back in the walk, as before G8, the same slide takes the view to B's",
          null_view and view["back"] == [], "%s, left in: %s" % (view["old"][2], view["back"]))

    # A code saved before G8 could hold the view in a morph's ends. Read now,
    # the ends keep only what the morph walks, so the code's own view stays
    # under the fader; its frequency still walks. Read by the site's codec and
    # the page's own, as the macros' check above is. The null is the same
    # ends read with the view ids put back into the walk.
    old_code = p.evaluate("""async (view) => {
      const setup = { timebase: 7, zoom: 2, freq: 220, morphPos: 0,
                      morphA: '=timebase:2,zoom:10,level:-500,freq:220', morphB: '=timebase:5,zoom:20,level:600,freq:880' };
      const text = btoa(JSON.stringify(setup));
      const out = {};
      for (const [name, decode] of [['site', decodeSetup]]) {
        restore(decode(text)); await __wait(150);
        __set('morphPos', 100); await __wait(150);
        out[name] = { timebase: Number(el.timebase.value), zoom: Number(el.zoom.value), level: Number(el.level.value),
                      freq: Number(el.freq.value), ends: [morph.a && 'timebase' in morph.a, morph.b && 'zoom' in morph.b] };
      }
      MORPH_IDS.push(...view);
      try {
        restore(decodeSetup(text)); await __wait(150);
        __set('morphPos', 100); await __wait(150);
        out.null = { timebase: Number(el.timebase.value), zoom: Number(el.zoom.value), level: Number(el.level.value) };
      } finally { for (const id of view) MORPH_IDS.splice(MORPH_IDS.indexOf(id), 1); }
      restore({}); await __wait(120);
      return out;
    }""", VIEW)
    print("    %s" % old_code)
    check("a code from before G8 with the view in its morph's ends slides the frequency and leaves its own "
          "timebase, zoom and trigger level, read by the site's codec",
          all(old_code[k] == {"timebase": 7, "zoom": 2, "level": 0, "freq": 880, "ends": [False, False]} for k in ("site",)),
          str(old_code))
    check("null: with the view back in the walk, those ends take the timebase, the zoom and the level to B's",
          old_code["null"] == {"timebase": 5, "zoom": 20, "level": 600}, str(old_code["null"]))

    print("\n--- the instrument walks it ---")
    # Until 14 Nov the two ends lived in the face alone, which walked them
    # and sent each slider as a hand; the instrument, which has a morph of its
    # own, was never given the ends, so in the plugin a host moving the fader
    # with the editor shut moved nothing. Now the stores are presses the
    # instrument keeps (Instrument::keepMorph). So this cuts the face's walk
    # (morphApply, which since then only puts the face's knobs where the
    # instrument's fader is) and reads the pitch the instrument drew: halfway
    # from 220 to 880 is 440 there. The null is the same run with the stores
    # kept from the instrument, which is the bug as it was: the fader moves
    # and the instrument goes on playing B's 880.
    def walked(cut_stores):
        q = b.new_page(viewport={"width": 1400, "height": 900})
        q.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
        q.add_init_script(STUB)
        q.goto(f"file://{ART}/scope.html?picture=0"); q.wait_for_timeout(1500)
        if q.locator("#helpClose").is_visible(): q.locator("#helpClose").click()
        corpus.held_tone(q)
        out = q.evaluate("""async (cut) => {
          if (cut) { HOST_CLICKS.delete('morphStoreA'); HOST_CLICKS.delete('morphStoreB'); }
          morphApply = () => {};
          __set('freq', 220); await __wait(150);
          el.morphStoreA.click();
          __set('freq', 880); await __wait(150);
          el.morphStoreB.click(); await __wait(150);
          const atB = await __pitch();
          __set('morphPos', 50); await __wait(300);
          const half = await __pitch();
          const s = await scopeHost.call('scopeState');
          const kept = decodeSetup(s.code) || {};
          return { atB, half, face: Number(el.freq.value), a: kept.morphA || '', b: kept.morphB || '' };
        }""", cut_stores)
        q.close()
        return out
    heard, unheard = walked(False), walked(True)
    print("    stores sent %s" % heard)
    print("    stores kept from the instrument %s" % unheard)
    check("the instrument walks the morph itself: its fader halfway plays 440 with the face's walk cut",
          abs(heard["atB"] - 880) < 20 and abs(heard["half"] - 440) < 15 and heard["face"] == 880, str(heard))
    check("... and keeps both ends in the setup its state is made from, so a project reopened has them",
          heard["a"].startswith("=") and "freq:880" in heard["b"], "%r %r" % (heard["a"], heard["b"]))
    check("null: with the stores kept from it, the instrument stays at B's 880 as the fader moves",
          abs(unheard["half"] - 880) < 20 and unheard["a"] == "" and unheard["b"] == "", str(unheard))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print("\n%d failed" % len(fails) if fails else "\nall passed")
raise SystemExit(1 if fails else 0)
