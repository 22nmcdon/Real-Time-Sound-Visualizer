"""The rack (F5): the effects as modules, top to bottom in the order the sound
goes through them.

What would go wrong, and what is checked for it:

- a switch that changes its pill and not the sound: off must take the
  module's Mix to nought in the control *and* in what the engine reads
  (`echo.*`, the plane's own fields), and on must put back what it had, not
  the default - so the value it is set to first is not the default, or a
  switch that forgot what it held and put the default back would pass;
- the Plane's switch missing a shaping: every one it covers, the screen's
  turn among them, is set away from rest, switched off and read back at
  rest, and switched on and read back as it was. B's own turn counts only
  while B has a plane of its own, and both halves of that are read;
- the Plane with nothing to put back doing nothing you can hear, as it did
  until 17 Nov, when it only opened its rest: it gives its start, a Twist
  of 15 (web/docs/listening/plane-start/ has why), and stays shut;
- a switch putting back what it kept for an earlier sound (11 Nov): the
  delay switched off, another setup loaded, and on again is the module's
  default, not the first sound's Mix; the Plane after a load gives its start
  again; with two hands, what the upper hand's own delay kept is not the
  lower's; and an undo step put back puts back what its switches had kept.
  The null each time is the same switch with nothing loaded between, which
  does put the kept value back;
- a module's line that only an input event writes: a setup is restored
  under the rack, with no event, and the lines and switches must follow it
  within the half second the tab lines take. The null is the line read
  before the restore;
- two modules open at once, or an arrow that does not close its own;
- an off module that does not fold to its line, or one that is open and
  still folded;
- search and `showControl` not reaching a control under a module's arrow;
- the modules out of the order the engine runs them in, which the rack's
  title claims they are in;
- the Reverb not being a module like the others (9 Nov; a dashed slot until
  then): its switch, its five knobs, and last;
- the tab's line and the rack disagreeing: a plane only turned is "Plane" on
  both, where the rule before F5 called it Dry;
- the order (F5b): the arrow keys on a handle and a drag with the mouse
  writing the menu, the setup field, the modules and both layers' engines;
  the sound moving on release and not under every pixel of a drag; Escape
  putting a drag back; codes with, without and with a wrong order; and the
  order heard, through the generator, as two sounds for two orders;
- the old name: no "Echo" on the rack, and the plugin's host knob is
  "Delay mix".
"""
# Since the free rack's R1 (1 Dec) a setup names each module's fields by its
# instance (`dl1.mix`), and the page's faceSetupOf reads one back in today's
# names, the face's. This suite's checks are of the face and were written in
# those names, so it reads snapshots and codes through faceSetupOf; that the
# two namings are one is core_tests.py's and schematest.py's.
import os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
# The compiled core's generator, rendered in the page (stage 5, step 6): compiled_core.js.
COMPILED_CORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compiled_core.js")
ART = os.path.dirname(HERE)
ROOT = os.path.dirname(ART)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.add_init_script(path=COMPILED_CORE)
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(700)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)

    print("\n--- the modules, in order ---")
    order = p.evaluate("""() => Array.from(document.querySelectorAll('#rackGroup > .fx-module'))
      .map((m) => m.dataset.fx || (m.classList.contains('fx-slot') ? 'slot' : '?'))""")
    # The engine's order (core/include/scope/plane.h, step): the plane, then
    # the phaser, so the chorus and the delay copy the phased pair. The first
    # build of the rack put them Delay, Chorus, Phaser under a title saying it
    # was the sound's order; the null is that order.
    # The EQ (17 Nov) after the Plane and before the three: eqtest.py holds it under every order.
    # Space (30 Nov) after the Plane and before the EQ, as Plane::step runs it.
    engine = ["plane", "space", "eq", "phaser", "chorus", "delay", "reverb"]
    check("Plane, Space, EQ, Phaser, Chorus, Delay, then the Reverb, top to bottom, as the engine runs them",
          order == engine, str(order))
    check("null: the first build's order is not what is there", order != ["plane", "delay", "chorus", "phaser", "reverb"])
    src = open(os.path.join(ROOT, "core", "include", "scope", "plane.h")).read()
    # Since F5b the order is the setup's: the default, the first of the core's
    # table, is still the phaser first.
    check("and the core's first order is still the phaser first",
          'kFxOrders[] = { "pcd",' in src and "fxOrder" in src)
    slot = p.evaluate("""() => { const s = document.querySelector('.fx-module[data-fx="reverb"]');
      return { slot: s.classList.contains('fx-slot'), inputs: s.querySelectorAll('input, select, button').length,
               text: s.textContent.replace(/\\s+/g, ' ').trim() }; }""")
    # Built in P9: a module like the rest, no longer the dashed slot, with a
    # switch, its five knobs and the arrow. Its null is the slot it was, which
    # had nothing to press.
    check("the Reverb is a module now, not the slot: a switch, Mix, Size, Tone, Pre-delay and Spread",
          not slot["slot"] and slot["inputs"] >= 7 and "Pre-delay" in slot["text"] and "Spread" in slot["text"], str(slot)[:200])
    check("null: the slot it was had nothing to play", not (slot["slot"] or slot["inputs"] == 0))
    names = p.evaluate("() => document.getElementById('rackGroup').innerText")
    check("the rack says Delay and never Echo", "Delay" in names and not re.search(r"\becho\b", names, re.I),
          names[:120].replace("\n", " | "))
    host = open(os.path.join(ROOT, "plugin", "src", "PluginProcessor.h")).read()
    check("the plugin's host knob is Delay mix", '"Delay mix"' in host and '"Echo"' not in host)
    mixes = p.evaluate("""() => ['delay', 'chorus', 'phaser'].map((fx) => {
      const row = document.getElementById(FX_MIX[fx][0]).closest('.menu-row');
      return row.querySelector('.menu-label').textContent.trim(); })""")
    check("every effect's first knob is called Mix", mixes == ["Mix", "Mix", "Mix"], str(mixes))

    print("\n--- a switch moves the sound and puts it back ---")
    sw = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const pill = (fx) => document.querySelector('.fx-on[data-fx-on="' + fx + '"]');
      setControl(fxControl('chorus', 'mix'), 45); paintRack();
      const before = { on: pill('chorus').getAttribute('aria-pressed'), engine: echo.chorus };
      pill('chorus').click(); await wait(50);
      const off = { mix: el[fxControl('chorus', 'mix')].value, engine: echo.chorus, on: pill('chorus').getAttribute('aria-pressed'),
                    sum: document.querySelector('[data-fx-sum="chorus"]').textContent };
      pill('chorus').click(); await wait(50);
      const back = { mix: el[fxControl('chorus', 'mix')].value, engine: echo.chorus, on: pill('chorus').getAttribute('aria-pressed') };
      // Switched on from a fresh page: the module's default Mix, not nought.
      setControl(fxControl('phaser', 'mix'), 0); delete fxKept[0].phaser; paintRack();
      pill('phaser').click(); await wait(50);
      const fresh = { mix: el[fxControl('phaser', 'mix')].value, engine: echo.phaser };
      setControl(fxControl('phaser', 'mix'), 0);
      return { before, off, back, fresh };
    }""")
    print("    %s" % sw)
    check("on, a chorus at 45 says so", sw["before"] == {"on": "true", "engine": 0.45}, str(sw["before"]))
    check("off takes its Mix to nought, in the control and in what the engine reads",
          sw["off"]["mix"] == "0" and sw["off"]["engine"] == 0 and sw["off"]["on"] == "false" and sw["off"]["sum"] == "Off",
          str(sw["off"]))
    check("on puts back the 45 it had, not the default 30", sw["back"] == {"mix": "45", "engine": 0.45, "on": "true"},
          str(sw["back"]))
    check("null: the default is not what came back", sw["back"]["mix"] != "30")
    check("with nothing kept, on is the module's default Mix", sw["fresh"] == {"mix": "30", "engine": 0.3}, str(sw["fresh"]))

    plane = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const pill = document.querySelector('.fx-on[data-fx-on="plane"]');
      /* Custom's switch, as the Plane's was until its types (1 Dec): an older setup's bends, put away
         and back. Spin's, the fresh setup's, is checked after. */
      setControl(fxControl('plane', 'type'), 'custom');
      const read = () => Object.fromEntries(planeShaping().map(([id]) => [id, el[id].value]));
      const engine = () => [plane.mirror, plane.limit, plane.twist, plane.snap, plane.scaleX, plane.scaleY,
                            plane.shear, state.rotate];
      const away = Object.fromEntries([['mirror', '1'], ['limit', '1'], ['twist', '20'], ['snap', '6'], ['scaleX', '80'],
                                       ['scaleY', '120'], ['shear', '30'], ['turn', '0']].map(([name, v]) => [fxControl('plane', name), v]));
      away.rotate = '10';
      // Nothing kept yet: on is the Plane's start, Twist 15 (17 Nov), with the module left shut.
      delete fxKept[0].plane; openFx(null);
      const rest0 = read(); pill.click(); await wait(50);
      const moved = Object.keys(rest0).filter((id) => read()[id] !== rest0[id]);
      const opened = { open: document.getElementById('rackGroup').dataset.open || null, moved,
                       twist: el[fxControl('plane', 'twist')].value, engine: plane.twist, on: fxOn('plane') };
      pill.click(); await wait(50);
      const startOff = { values: read(), on: fxOn('plane') };
      openFx(null);
      for (const [id, v] of Object.entries(away)) setControl(id, v);
      const set = { values: read(), engine: engine(), on: fxOn('plane') };
      pill.click(); await wait(50);
      const off = { values: read(), engine: engine(), on: fxOn('plane') };
      pill.click(); await wait(50);
      const back = { values: read(), engine: engine(), on: fxOn('plane') };
      pill.click(); await wait(50);
      // B's own turn: nothing while B shares A's plane, the Plane on once B has its own.
      setControl(fxControl('plane', 'turn'), '12'); paintRack();
      const shared = fxOn('plane');
      planeB.own = true;
      const own = fxOn('plane');
      planeB.own = false; setControl(fxControl('plane', 'turn'), '0'); paintRack();
      const rest = Object.fromEntries(planeShaping());
      // Spin (1 Dec): with nothing kept on is its start, a Mix of 50; off takes the Mix to nought and back.
      for (const [id, v] of Object.entries(away)) setControl(id, id === fxControl('plane', 'turn') ? '0' : rest[id]);
      setControl(fxControl('plane', 'type'), 'spin'); delete fxKept[0].plane; paintRack();
      const spin0 = { mix: el[fxControl('plane', 'spinMix')].value, on: fxOn('plane') };
      pill.click(); await wait(50);
      const spinOn = { mix: el[fxControl('plane', 'spinMix')].value, engine: plane.spinMix, on: fxOn('plane') };
      setControl(fxControl('plane', 'spinMix'), '70');
      pill.click(); await wait(50);
      const spinOff = { mix: el[fxControl('plane', 'spinMix')].value, on: fxOn('plane') };
      pill.click(); await wait(50);
      const spinBack = { mix: el[fxControl('plane', 'spinMix')].value, on: fxOn('plane') };
      // A type chosen with the module on starts the new type: Crush at 6 bits.
      el[fxControl('plane', 'types')].querySelector('[data-type="crush"]').click(); await wait(50);
      const crush = { type: plane.type, snap: el[fxControl('plane', 'snap')].value, on: fxOn('plane') };
      setControl(fxControl('plane', 'snap'), '0'); setControl(fxControl('plane', 'type'), 'spin'); setControl(fxControl('plane', 'spinMix'), '0'); paintRack();
      return { opened, startOff, away, set, off, back, rest, shared, own, spin0, spinOn, spinOff, spinBack, crush };
    }""")
    print("    %s" % plane)
    # Until 17 Nov this was "opens its rest and moves nothing", which is how
    # the owner pressed the switch and heard nothing.
    want_start = {"open": None, "moved": ["pl1-twist"], "twist": "15", "engine": 0.15, "on": True}
    check("the Plane with nothing to put back starts at Twist 15, in the control and the engine, and stays shut",
          plane["opened"] == want_start, str(plane["opened"]))
    check("null: the old behaviour, opened with nothing moved, is not what happened",
          plane["opened"] != {"open": "plane", "moved": [], "twist": "0", "engine": 0, "on": False})
    check("and off again from the start is at rest", not plane["startOff"]["on"]
          and plane["startOff"]["values"] == plane["rest"], str(plane["startOff"]))
    check("every shaping set away from rest reads on", plane["set"]["on"] and plane["set"]["values"] == plane["away"],
          str(plane["set"]))
    check("off puts every one at rest, the turn too, in the controls and the engine",
          not plane["off"]["on"] and plane["off"]["values"] == plane["rest"]
          and plane["off"]["engine"] == [0, 0, 0, 0, 1, 1, 0, 0], str(plane["off"]))
    check("null: the shaped plane is not at rest", plane["set"]["values"] != plane["rest"])
    check("on puts every one back as it was", plane["back"]["on"] and plane["back"]["values"] == plane["away"]
          and plane["back"]["engine"] == plane["set"]["engine"], str(plane["back"]))
    check("B's own turn is nothing while B shares A's plane, and the Plane on once B has its own",
          plane["shared"] is False and plane["own"] is True, str((plane["shared"], plane["own"])))
    check("Spin, the fresh setup's type, is off at a Mix of nought and starts at 50, in the control and the engine",
          plane["spin0"] == {"mix": "0", "on": False} and plane["spinOn"] == {"mix": "50", "engine": 0.5, "on": True},
          str((plane["spin0"], plane["spinOn"])))
    check("and off takes its Mix to nought and puts back the 70 it had", plane["spinOff"] == {"mix": "0", "on": False}
          and plane["spinBack"] == {"mix": "70", "on": True}, str((plane["spinOff"], plane["spinBack"])))
    check("null: Spin's start is not Custom's Twist", plane["spinOn"]["mix"] != "0" and plane["opened"]["twist"] == "15")
    check("a type chosen with the module on starts it: Crush at 6 bits, on", plane["crush"] == {"type": "crush", "snap": "6", "on": True},
          str(plane["crush"]))

    print("\n--- the Plane's line fits across, in every type, down to 960x600 ---")
    # Batch 1 of the types (1 Dec) put Spin's Rate and the module's arrow past the line's right edge at 1100 and
    # 960 wide while every height check passed: the line is held across here, each type on, at each window.
    wide = {}
    for w, h in ((1660, 1050), (1400, 900), (1200, 680), (1100, 680), (960, 600)):
        p.set_viewport_size({"width": w, "height": h}); p.wait_for_timeout(400)
        wide["%dx%d" % (w, h)] = p.evaluate("""async () => {
          const wait = (ms) => new Promise((r) => setTimeout(r, ms));
          setView('bench'); setBenchTab('space'); openFx(null);
          const head = document.querySelector('#' + fxControl('plane', '') + ' .fx-head'), out = {};
          for (const [t, name, v] of [['spin', 'spinMix', '50'], ['orbit', 'orbitRing', '60'], ['crush', 'snap', '6'], ['custom', 'twist', '15']]) {
            const id = fxControl('plane', name);
            setControl(fxControl('plane', 'type'), t); setControl(id, v); paintRack(); await wait(80);
            const arrow = head.querySelector('.fx-open').getBoundingClientRect(), box = head.getBoundingClientRect();
            out[t] = { over: head.scrollWidth - head.clientWidth, arrowIn: arrow.right <= box.right + 0.5 };
            setControl(id, '0');
          }
          setControl(fxControl('plane', 'type'), 'spin'); paintRack();
          return out;
        }""")
    p.set_viewport_size({"width": 1400, "height": 900}); p.wait_for_timeout(400)
    print("    %s" % wide)
    check("the Plane's line runs over nowhere, its arrow inside, in Spin, Orbit, Crush and Custom at five windows",
          all(v["over"] <= 0 and v["arrowIn"] for t in wide.values() for v in t.values()), str(wide))
    pushed = p.evaluate("""async () => {
      setControl(fxControl('plane', 'type'), 'spin'); setControl(fxControl('plane', 'spinMix'), '50'); paintRack();
      const head = document.querySelector('#' + fxControl('plane', '') + ' .fx-head'), extra = document.createElement('span');
      extra.style.cssText = 'flex: 0 0 900px; display: block'; head.querySelector('.fx-main').appendChild(extra);
      await new Promise((r) => setTimeout(r, 80));
      const over = head.scrollWidth - head.clientWidth; extra.remove(); setControl(fxControl('plane', 'spinMix'), '0'); paintRack();
      return over;
    }""")
    check("null: a line made 900 px wider does read as over", pushed > 0, str(pushed))

    print("\n--- the Plane's drawing: its type's, from the settings, still ---")
    # Batch 2 (1 Dec): Spin's rose, Orbit's spiral and Crush's grid in the rest, Custom none; each drawn again
    # when a control moves and at no other time, as Ink's drawings are.
    fig = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      openFx('plane', true); await wait(100);
      const svg = el[fxControl('plane', 'figure')], out = {};
      for (const t of ['spin', 'orbit', 'crush', 'custom']) {
        setControl(fxControl('plane', 'type'), t); await wait(50);
        out[t] = { shown: svg.getBoundingClientRect().width > 0, html: svg.innerHTML };
      }
      setControl(fxControl('plane', 'type'), 'spin'); setControl(fxControl('plane', 'spinMix'), '100'); setControl(fxControl('plane', 'spinRatio'), '50'); await wait(50);
      const a = svg.innerHTML; await wait(1200); const still = svg.innerHTML === a;
      setControl(fxControl('plane', 'spinRatio'), '51'); await wait(50); const moved = svg.innerHTML !== a;
      setControl(fxControl('plane', 'spinRatio'), '50'); setControl(fxControl('plane', 'spinMix'), '0');
      /* Orbit's spiral follows both knobs (1 Dec): drawn at every 5 per cent of Ring and of Colour, each a
         drawing of its own, as each step changes the sound; and the same value twice draws the same. */
      setControl(fxControl('plane', 'type'), 'orbit');
      const spirals = {};
      for (const [knob, other, value] of [['orbitRing', 'orbitColour', '50'], ['orbitColour', 'orbitRing', '60']].map(([k, o, v]) => [fxControl('plane', k), fxControl('plane', o), v])) {
        setControl(other, value); const seen = [];
        for (let v = 0; v <= 100; v += 5) { setControl(knob, String(v)); await wait(20); seen.push(svg.innerHTML); }
        spirals[knob] = new Set(seen).size;
      }
      setControl(fxControl('plane', 'orbitColour'), '30'); await wait(20); const again1 = svg.innerHTML;
      setControl(fxControl('plane', 'orbitColour'), '30'); await wait(20); const again2 = svg.innerHTML;
      setControl(fxControl('plane', 'orbitRing'), '0'); setControl(fxControl('plane', 'orbitColour'), '50'); setControl(fxControl('plane', 'type'), 'spin'); openFx(null);
      return { out, still, moved, spirals, again: again1 === again2 };
    }""")
    shown = {t: v["shown"] for t, v in fig["out"].items()}
    check("the rest draws Spin's, Orbit's and Crush's figures, each its own, and Custom none",
          shown == {"spin": True, "orbit": True, "crush": True, "custom": False}
          and len({fig["out"][t]["html"] for t in ("spin", "orbit", "crush")}) == 3, str(shown))
    check("still: a second with nothing moved draws nothing new", fig["still"])
    check("null: a Rate moved by a hundredth draws it again", fig["moved"])
    check("Orbit's spiral is drawn anew at every 5 per cent of Ring and of Colour: %s different drawings of 21 each" % fig["spirals"],
          fig["spirals"] == {"pl1-orbitRing": 21, "pl1-orbitColour": 21}, str(fig["spirals"]))
    check("null: the same Colour twice draws the same spiral, so the count above reads the knob", fig["again"])

    print("\n--- Orbit's face: three knobs, every step a change (1 Dec, the owner's; the Mallet 2 Dec) ---")
    face = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      setView('bench'); setBenchTab('space'); openFx('plane', true); setControl(fxControl('plane', 'type'), 'orbit'); await wait(80);
      const seen = (q) => [...document.querySelectorAll(q)].filter((e) => e.getBoundingClientRect().width > 0);
      const line = seen('#pl1 .fx-head [data-plane-for~="orbit"] input[type=range]').map((e) => e.id);
      const rest = seen('#pl1 .fx-rest [data-plane-for~="orbit"] input, #pl1 .fx-rest [data-plane-for~="orbit"] select').map((e) => e.id);
      const gone = ['orbitAmount', 'orbitPitch', 'orbitDecay', 'orbitHand', 'orbitSplit', 'orbitModes'].filter((id) => document.getElementById(id));
      const note = el[fxControl('plane', 'orbitNote')].getBoundingClientRect().width > 0 ? el[fxControl('plane', 'orbitNote')].textContent.replace(/\\s+/g, ' ').trim() : '';
      // The host's knob is the Ring; and the morph walks both knobs.
      setControl(fxControl('plane', 'amount'), '40'); await wait(20); const ring40 = el[fxControl('plane', 'orbitRing')].value;
      const morph = MORPH_IDS.filter((id) => id.startsWith(fxControl('plane', '') + '-orbit'));
      // The line says what it does once it rings, and nothing of Orbit at nought.
      setControl(fxControl('plane', 'orbitRing'), '0'); paintRack(); await wait(80);
      const off = document.querySelector('#' + fxControl('plane', '') + ' .fx-head').textContent.replace(/\\s+/g, ' ');
      setControl(fxControl('plane', 'orbitRing'), '100'); setControl(fxControl('plane', 'orbitColour'), '95'); paintRack(); await wait(80);
      const on = document.querySelector('#' + fxControl('plane', '') + ' .fx-head').textContent.replace(/\\s+/g, ' ');
      // The Mallet (2 Dec): the line says the notes are struck while it is up, and its reading is its level.
      setControl(fxControl('plane', 'orbitMallet'), '40'); paintRack(); await wait(80);
      const struck = document.querySelector('#' + fxControl('plane', '') + ' .fx-head').textContent.replace(/\\s+/g, ' ');
      const mallet40 = el[fxControl('plane', 'orbitMallet') + 'Value'].textContent;
      setControl(fxControl('plane', 'orbitMallet'), '0'); paintRack(); await wait(80);
      const mallet0 = el[fxControl('plane', 'orbitMallet') + 'Value'].textContent;
      setControl(fxControl('plane', 'orbitRing'), '0'); setControl(fxControl('plane', 'orbitColour'), '50'); setControl(fxControl('plane', 'type'), 'spin'); openFx(null);
      return { line, rest, gone, note, ring40, morph, off, on, struck, mallet40, mallet0 };
    }""")
    print("    %s" % {k: face[k] for k in ("line", "rest", "gone", "ring40", "morph")})
    check("Orbit's line has its three knobs and nothing else of its own: Ring, Colour and Mallet",
          face["line"] == ["pl1-orbitRing", "pl1-orbitColour", "pl1-orbitMallet"], str(face["line"]))
    check("and its rest no control at all, the six it had gone from the page", face["rest"] == [] and face["gone"] == [],
          "%s %s" % (face["rest"], face["gone"]))
    check("its rest says what it does, and what it can on a pure tone: %r" % face["note"][:60],
          "pure tone" in face["note"] and "swell" in face["note"])
    check("the host's Plane amount is the Ring: 40 writes a Ring of 40", face["ring40"] == "40", face["ring40"])
    check("the morph walks all three knobs", sorted(face["morph"]) == ["pl1-orbitColour", "pl1-orbitMallet", "pl1-orbitRing"], str(face["morph"]))
    check("the line says how long it rings, where and that it moves, at Ring 100 and Colour 95: %r" % face["on"][-80:],
          "rings 4.0 s" in face["on"] and "shimmer" in face["on"] and "moving" in face["on"])
    check("null: at Ring nought the line says none of it", "rings" not in face["off"] and "shimmer" not in face["off"])
    check("with the Mallet up the line says each note is struck, and its reading is its level: %r, %r" % (face["struck"][-60:], face["mallet40"]),
          "each note, struck" in face["struck"] and face["mallet40"] == "40%")
    check("null: at Ring 100 with the Mallet at nought it says no strike, and the reading says none",
          "struck" not in face["on"] and face["mallet0"] == "none", "%r %r" % (face["on"][-60:], face["mallet0"]))

    print("\n--- what a switch kept belongs to the sound it was kept from ---")
    kept = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const pill = (fx) => document.querySelector('.fx-on[data-fx-on="' + fx + '"]');
      const shaping = () => JSON.stringify(planeShaping().map(([id]) => el[id].value));
      // Kept, nothing loaded between: the null, which puts the 55 back.
      restore({ delayMix: 55 }); paintRack();
      pill('delay').click(); await wait(30); pill('delay').click(); await wait(30);
      const same = el[fxControl('delay', 'mix')].value;
      // Kept, then another sound loaded with its delay off.
      pill('delay').click(); await wait(30);
      restore({ delayMix: 0, chorusMix: 10 }); paintRack();
      pill('delay').click(); await wait(30);
      const loaded = { mix: el[fxControl('delay', 'mix')].value, engine: echo.mix };
      // The Plane, shaped and switched off, then a load: on is its start again, not the shaping kept.
      // Custom's (1 Dec): an older setup's type, named in the setup as a code from before it would be.
      restore({ planeType: 'custom' }); openFx(null);
      setControl(fxControl('plane', 'mirror'), '1'); setControl(fxControl('plane', 'twist'), '20'); paintRack();
      pill('plane').click(); await wait(30);
      restore({ planeType: 'custom' }); openFx(null);
      pill('plane').click(); await wait(30);
      const plane = { mirror: el[fxControl('plane', 'mirror')].value, twist: el[fxControl('plane', 'twist')].value };
      pill('plane').click(); await wait(30);
      openFx(null);
      // An undo step put back: its switches' kept values with it.
      restore({ delayMix: 55 }); paintRack();
      pill('delay').click(); await wait(30);
      const step = undoNow();
      restore({}); paintRack();
      putBack(step); paintRack();
      pill('delay').click(); await wait(30);
      const undone = el[fxControl('delay', 'mix')].value;
      putBack(Object.assign({}, step, { kept: undefined })); paintRack();
      pill('delay').click(); await wait(30);
      const undoneBare = el[fxControl('delay', 'mix')].value;
      restore({});
      return { same, loaded, plane, undone, undoneBare };
    }""")
    print("    %s" % kept)
    check("the delay switched off, another sound loaded, and on again: its default 35, not the first sound's 55",
          kept["loaded"] == {"mix": "35", "engine": 0.35}, str(kept["loaded"]))
    check("null: with nothing loaded between, on puts back the 55", kept["same"] == "55", kept["same"])
    check("the Plane switched off, a sound loaded, and on again is its start (Twist 15), not the mirror and 20 kept",
          kept["plane"] == {"mirror": "0", "twist": "15"}, str(kept["plane"]))
    check("an undo step put back puts back what its switch kept: on again is the 55",
          kept["undone"] == "55", kept["undone"])
    check("null: the same step without what was kept comes back on at the default", kept["undoneBare"] == "35",
          kept["undoneBare"])
    hands = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const pill = (fx) => document.querySelector('.fx-on[data-fx-on="' + fx + '"]');
      const click = (id) => document.getElementById(id).click();
      restore(BASE_SETUP); setScreenKeys(true); setMidiMode('poly');
      el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change'));
      click('editHandA'); await wait(30);
      setLink('delay', false);
      // The upper hand's own delay at 60, switched off: kept as the upper hand's.
      click('editHandB'); await wait(30);
      setControl(fxControl('delay', 'mix'), 60); paintRack();
      pill('delay').click(); await wait(30);
      const upperOff = { mix: echoB.mix, lower: echo.mix };
      // The lower hand's, off from the start, switched on: its default, not the upper's 60.
      click('editHandA'); await wait(30);
      pill('delay').click(); await wait(30);
      const lower = { mix: el[fxControl('delay', 'mix')].value, a: echo.mix, b: echoB.mix };
      // And the upper's on again: its own 60.
      click('editHandB'); await wait(30);
      pill('delay').click(); await wait(30);
      const upper = { mix: el[fxControl('delay', 'mix')].value, a: echo.mix, b: echoB.mix };
      click('editHandA');
      el.midiLayers.value = 'off'; el.midiLayers.dispatchEvent(new Event('change'));
      setScreenKeys(false); restore({});
      return { upperOff, lower, upper };
    }""")
    print("    %s" % hands)
    check("with the upper hand's own delay switched off, the lower's switched on is its default, not the upper's 60",
          hands["upperOff"] == {"mix": 0, "lower": 0} and hands["lower"] == {"mix": "35", "a": 0.35, "b": 0},
          str(hands))
    check("and the upper's on again is its own 60, the lower's left at 35",
          hands["upper"] == {"mix": "60", "a": 0.35, "b": 0.6}, str(hands["upper"]))

    print("\n--- the lines follow values written with no event ---")
    lines = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      restore({}); await wait(400);
      const sum = (fx) => document.querySelector('[data-fx-sum="' + fx + '"]').textContent;
      const on = (fx) => document.querySelector('.fx-module[data-fx="' + fx + '"]').dataset.on;
      const before = { delay: sum('delay'), on: on('delay'), line: document.getElementById('benchLine-space').textContent };
      restore({ delayMix: 50, delayMs: 250, delayPingPong: true, chorusMix: 20, chorusRate: 150 });
      await wait(600);
      const after = { delay: sum('delay'), on: on('delay'), chorus: sum('chorus'),
                      line: document.getElementById('benchLine-space').textContent };
      restore({ rotate: 10 }); await wait(600);
      const turned = { plane: sum('plane'), line: document.getElementById('benchLine-space').textContent };
      restore({}); await wait(400);
      return { before, after, turned };
    }""")
    print("    %s" % lines)
    check("null: before the restore the delay is off and the tab is Dry",
          lines["before"] == {"delay": "Off", "on": "0", "line": "Dry"}, str(lines["before"]))
    check("a setup restored under the rack switches the delay on and writes its line",
          lines["after"]["on"] == "1" and lines["after"]["delay"] == "250 ms · ping-pong"
          and lines["after"]["chorus"] == "1.50 Hz", str(lines["after"]))
    check("and the tab's line names both, in the rack's order", lines["after"]["line"] == "Chorus · delay", lines["after"]["line"])
    # An older setup's screen turn since 30 Nov, when Space's Turn took the face's.
    check("a plane only turned is the Plane on, in the module and on the tab, where it was Dry before F5",
          lines["turned"] == {"plane": "screen turned 36°", "line": "Plane"}, str(lines["turned"]))

    print("\n--- one open at a time, and an off module folds to its line ---")
    opens = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const arrow = (fx) => document.querySelector('.fx-open[data-fx-open="' + fx + '"]');
      const open = () => Array.from(document.querySelectorAll('.fx-module[data-fx]'))
        .filter((m) => m.querySelector('.fx-rest') && !m.querySelector('.fx-rest').hidden).map((m) => m.dataset.fx);
      const shown = (fx) => getComputedStyle(document.querySelector('.fx-module[data-fx="' + fx + '"] .fx-main')).display !== 'none';
      openFx(null);
      setControl(fxControl('delay', 'mix'), 40); setControl(fxControl('chorus', 'mix'), 0); paintRack(); await wait(50);
      const rest = { open: open(), delayMain: shown('delay'), chorusMain: shown('chorus'),
                     chorusArrow: getComputedStyle(arrow('chorus')).display !== 'none' };
      arrow('delay').click(); await wait(50);
      const one = { open: open(), expanded: arrow('delay').getAttribute('aria-expanded') };
      openFx('chorus'); await wait(50);
      const two = { open: open(), chorusMain: shown('chorus'), delayExpanded: arrow('delay').getAttribute('aria-expanded') };
      arrow('chorus').click(); await wait(50);
      const none = { open: open() };
      setControl(fxControl('delay', 'mix'), 0); paintRack();
      return { rest, one, two, none };
    }""")
    print("    %s" % opens)
    # Its arrow stays since 19 Nov (a review of testing): an off module's settings can be looked at before it is on.
    check("at rest none is open; an on module shows its knobs and an off one folds to its line, keeping its arrow",
          opens["rest"] == {"open": [], "delayMain": True, "chorusMain": False, "chorusArrow": True}, str(opens["rest"]))
    check("an arrow opens its module", opens["one"] == {"open": ["delay"], "expanded": "true"}, str(opens["one"]))
    check("opening another closes the first, and an off module opened shows its knobs",
          opens["two"] == {"open": ["chorus"], "chorusMain": True, "delayExpanded": "false"}, str(opens["two"]))
    check("null: two modules open is not what is there", opens["two"]["open"] != ["delay", "chorus"])
    check("its own arrow closes it", opens["none"] == {"open": []}, str(opens["none"]))

    print("\n--- reaching a control under an arrow ---")
    reach = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      openFx(null); setBenchTab('play'); await wait(100);
      showControl(fxControl('chorus', 'feedback')); await wait(200);
      const fb = el[fxControl('chorus', 'feedback')].getBoundingClientRect();
      const shown = { tab: benchTab, open: document.getElementById('rackGroup').dataset.open || null,
                      visible: fb.width > 0 && fb.height > 0 };
      openFx(null); setBenchTab('play'); await wait(100);
      showControl(fxControl('delay', 'mix')); await wait(200);
      const main = { tab: benchTab, open: document.getElementById('rackGroup').dataset.open || null };
      return { shown, main };
    }""")
    print("    %s" % reach)
    check("showControl on a control in a module's rest: its tab, that module open, the control on screen",
          reach["shown"] == {"tab": "space", "open": "chorus", "visible": True}, str(reach["shown"]))
    check("and on a main knob it opens nothing", reach["main"] == {"tab": "space", "open": None}, str(reach["main"]))

    print("\n--- the order (F5b) ---")
    # The arrow keys on a handle: the phaser down twice is chorus, delay,
    # phaser - the menu, the setup's field, the modules and both layers'
    # engines all saying so, and the focus still on the handle it moved.
    keys = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      restore({}); setBenchTab('space'); await wait(100);
      const shown = () => Array.from(document.querySelectorAll('#rackGroup > .fx-module')).map((m) => m.dataset.fx).join(',');
      const before = { order: fxOrder, shown: shown() };
      const handle = document.querySelector('.fx-handle[data-fx-move="phaser"]');
      handle.focus();
      for (let i = 0; i < 2; i++) handle.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
      await wait(50);
      const after = { order: fxOrder, menu: el.fxOrder.value, field: faceSetupOf(snapshot()).fxOrder, shown: shown(),
                      engines: [genSettings(0).fxOrder, genSettings(1).fxOrder], focus: document.activeElement === handle };
      // Past the bottom it stays at the bottom; up once is chorus, phaser, delay.
      handle.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
      const held = fxOrder;
      handle.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowUp', bubbles: true }));
      return { before, after, held, up: fxOrder };
    }""")
    print("    %s" % keys)
    check("at rest the order is the phaser, the chorus, the delay",
          keys["before"] == {"order": "pcd", "shown": "plane,space,eq,phaser,chorus,delay,reverb"}, str(keys["before"]))
    check("the phaser down twice: the menu, the setup, the modules and both layers' engines say chorus, delay, phaser",
          keys["after"] == {"order": "cdp", "menu": "cdp", "field": "cdp", "shown": "plane,space,eq,chorus,delay,phaser,reverb",
                            "engines": [3, 3], "focus": True}, str(keys["after"]))
    check("null: that is not the order it started in", keys["after"]["order"] != keys["before"]["order"])
    check("past the bottom it stays there, and up once is one place", keys["held"] == "cdp" and keys["up"] == "cpd",
          str((keys["held"], keys["up"])))

    # A drag with the mouse: the delay's handle to above the phaser. The
    # modules follow the pointer, the sound only the release; Escape on a
    # second drag puts the modules back where the order says.
    p.evaluate("() => { restore({}); setBenchTab('space'); openFx(null); }"); p.wait_for_timeout(150)
    def centre(sel):
        bx = p.locator(sel).bounding_box()
        return bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
    shown = "() => Array.from(document.querySelectorAll('#rackGroup > .fx-module')).map((m) => m.dataset.fx).join(',')"
    hx, hy = centre('.fx-handle[data-fx-move="delay"]')
    top = p.locator('#ph1').bounding_box()["y"]
    p.mouse.move(hx, hy); p.mouse.down(); p.mouse.move(hx, top + 4, steps=8); p.wait_for_timeout(50)
    mid = p.evaluate("() => ({ order: fxOrder, engine: genSettings(0).fxOrder })")
    mid_shown = p.evaluate(shown)
    p.mouse.up(); p.wait_for_timeout(80)
    dropped = p.evaluate("() => ({ order: fxOrder, engine: genSettings(0).fxOrder })")
    # The phaser, now in the middle, down past the chorus: a move there is to
    # put back. (The chorus, last already, would have had nothing to undo.)
    hx, hy = centre('.fx-handle[data-fx-move="phaser"]')
    p.mouse.move(hx, hy); p.mouse.down(); p.mouse.move(hx, hy + 300, steps=8); p.wait_for_timeout(50)
    escaping = p.evaluate(shown)
    p.keyboard.press("Escape"); p.mouse.up(); p.wait_for_timeout(80)
    escaped = {"order": p.evaluate("() => fxOrder"), "shown": p.evaluate(shown)}
    print("    mid-drag %s %s, dropped %s, escaping %s, escaped %s" % (mid, mid_shown, dropped, escaping, escaped))
    check("mid-drag the modules follow the pointer and the sound has not moved",
          mid_shown == "plane,space,eq,delay,phaser,chorus,reverb" and mid == {"order": "pcd", "engine": 0}, str((mid, mid_shown)))
    check("let go, the order is the delay, the phaser, the chorus, in the engine too",
          dropped == {"order": "dpc", "engine": 4}, str(dropped))
    check("and Escape mid-drag puts the modules back and leaves the order",
          escaping == "plane,space,eq,delay,chorus,phaser,reverb" and escaped == {"order": "dpc", "shown": "plane,space,eq,delay,phaser,chorus,reverb"},
          str((escaping, escaped)))

    # Setups: the order goes into a code and comes back; a code that does not
    # name one is the first order, as every code before F5b; a code naming
    # an order there is not is the first order too. And the order is heard:
    # what the page tells the engine, rendered through the generator in two
    # orders, is two different sounds, and the same order twice is one.
    codes = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      restore({ fxOrder: 'dcp', delayMix: 40 }); await wait(50);
      const code = encodeSetup(snapshot());
      restore({}); await wait(50);
      const plain = { order: fxOrder, named: 'fxOrder' in faceSetupOf(decodeSetup(encodeSetup(snapshot()))) };
      restore(decodeSetup(code)); await wait(50);
      const back = { order: fxOrder, menu: el.fxOrder.value };
      restore({ fxOrder: 'ppp' }); await wait(50);
      let bad = fxOrder;
      // And the menu written a value it has not got, as a host could: the
      // browser reads "", which is the first order, not an order of nothing.
      restore({ fxOrder: 'dcp' }); await wait(50);
      el.fxOrder.value = 'zzz'; el.fxOrder.dispatchEvent(new Event('change'));
      bad = [bad, fxOrder, genSettings(0).fxOrder];
      // The tab's line names them in the rack's order, the null the first order.
      const line = async (order) => { restore({ fxOrder: order, delayMix: 40, chorusMix: 30 }); await wait(600);
                                      return document.getElementById('benchLine-space').textContent; };
      const lines = [await line('dcp'), await line('pcd')];
      const render = (order) => {
        restore({ fxOrder: order, phaserMix: 80, phaserRate: 500, chorusMix: 60, chorusRate: 220, chorusFeedback: 40,
                  delayMix: 50, delayMs: 10, delayFeedback: 60 });
        const still = () => ({ shape: 'sine', rate: 0.2, depth: 0, phase: 0, held: 0, value: 0 });
        const core = compiledGenerator(44100, GEN_SLOTS, [still(), still()]);
        core.set('shape', 'sine'); core.set('amp', 0.5);
        const t = genSettings(0);
        for (const k of ['delayMix', 'delayMs', 'delayFeedback', 'chorusMix', 'chorusRate', 'chorusDepthMs', 'chorusMs',
                         'chorusFeedback', 'phaserMix', 'phaserRate', 'phaserDepth', 'phaserFeedback', 'fxOrder']) core.set(k, t[k]);
        const n = 8000, L = new Float32Array(n), R = new Float32Array(n);
        core.block(L, R, n, new Float32Array(n), new Float32Array(n), new Float32Array(n), new Float32Array(n));
        return L;
      };
      const a = render('pcd'), a2 = render('pcd'), d = render('dpc');
      let apart = 0, same = 0;
      for (let i = 0; i < a.length; i++) { apart = Math.max(apart, Math.abs(a[i] - d[i])); same = Math.max(same, Math.abs(a[i] - a2[i])); }
      restore({}); await wait(50);
      return { coded: faceSetupOf(decodeSetup(code)).fxOrder, plain, back, bad, apart, same, lines };
    }""")
    print("    %s" % codes)
    check("a code carries the order and gives it back", codes["coded"] == "dcp" and codes["back"] == {"order": "dcp", "menu": "dcp"},
          str((codes["coded"], codes["back"])))
    check("a code that names no order, as every one before F5b, is the first order, and the first is not written out",
          codes["plain"] == {"order": "pcd", "named": False}, str(codes["plain"]))
    check("and one naming an order there is not is the first, from a code or written to the menu",
          codes["bad"] == ["pcd", "pcd", 0], str(codes["bad"]))
    check("the tab's line names the effects in the rack's order, and in the first order the other way round",
          codes["lines"] == ["Delay \u00b7 chorus", "Chorus \u00b7 delay"], str(codes["lines"]))
    check("the order is heard: the delay first and the phaser first are two sounds, the same order twice is one",
          codes["apart"] > 0.01 and codes["same"] == 0, "%.4f, %.4g" % (codes["apart"], codes["same"]))

    print("\n--- what reaches each module from the Picture ---")
    # The owner's calls (17 Nov): a tag by every module's switch, always,
    # naming the Picture's reads routed onto it - Memory on the Phaser and the
    # Plane, Motion on the Delay, nothing on the rest ("Picture ·") - faint
    # with an empty bar until a read reaches it with the Amount above nought,
    # then lit, its bar filled to the push. Steady, on or off. A chord is held
    # so the reads are moving, and each tag read four times over two seconds,
    # so a tag that came and went with the push would be seen.
    p.locator("#trace").click(position={"x": 5, "y": 5}); p.wait_for_timeout(600)
    tags = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const fxs = ['plane', 'eq', 'phaser', 'chorus', 'delay', 'reverb'];
      const tagOf = (fx) => document.querySelector('[data-fx-picture="' + fx + '"]');
      const tag = (fx) => { const t = tagOf(fx);
                            return !t ? 'none' : t.offsetWidth > 0 ? t.textContent + (t.dataset.live ? ' (lit)' : '') : 'unseen'; };
      const run = async (amount, setup) => {
        restore(setup); await wait(300);
        el.pictureAmount.value = String(amount);
        el.pictureAmount.dispatchEvent(new Event('input', { bubbles: true }));
        for (const n of [48, 55, 64, 71]) midiBytes(new Uint8Array([0x90, n, 100]));
        const seen = Object.fromEntries(fxs.map((fx) => [fx, new Set()]));
        const bars = [];
        for (let k = 0; k < 4; k++) { await wait(500); for (const fx of fxs) seen[fx].add(tag(fx)); }
        // The meters: painted now and read at once, beside the reads the core
        // serves (instrumentFace().stage), so both are of the same moment.
        for (let k = 0; k < 12; k++) {
          await wait(250);
          paintRack();
          const face = instrumentFace();
          for (const [fx, key] of [['phaser', 'memory'], ['plane', 'memory'], ['delay', 'motion']]) {
            const i = tagOf(fx).querySelector('.picture-reads i');
            bars.push({ fx, key, drawn: i && i.offsetWidth > 0 ? Number(i.style.getPropertyValue('--v')) : null,
                        read: i ? i.dataset.read : null,
                        served: face ? Math.min(1, face.stage[key] * face.stage.hold * amount / 100) : null });
          }
        }
        // Every bar filled, by module, and the boxes: each tag's size and its place from its module's switch.
        const filled = Object.fromEntries(fxs.map((fx) => [fx, Math.max(0, ...Array.from(tagOf(fx).querySelectorAll('.picture-reads i'))
          .map((i) => Number(i.style.getPropertyValue('--v')) || 0))]));
        const boxes = Object.fromEntries(fxs.map((fx) => {
          const t = tagOf(fx).getBoundingClientRect(), pill = document.querySelector('.fx-on[data-fx-on="' + fx + '"]').getBoundingClientRect();
          return [fx, [Math.round(t.width * 10) / 10, Math.round(t.height * 10) / 10, Math.round((t.left - pill.right) * 10) / 10]];
        }));
        // What the box would be with no width kept: the name and bar as they stand.
        const natural = Object.fromEntries(fxs.map((fx) => { const t = tagOf(fx), w = t.style.width;
          t.style.width = 'auto'; const n = Math.round(t.getBoundingClientRect().width * 10) / 10; t.style.width = w; return [fx, n]; }));
        for (const n of [48, 55, 64, 71]) midiBytes(new Uint8Array([0x80, n, 0]));
        await wait(200);
        const line = document.querySelector('[data-fx-sum="delay"]').textContent;
        return { tags: Object.fromEntries(fxs.map((fx) => [fx, [...seen[fx]].join(' | ')])), bars, filled, boxes, natural, line };
      };
      // Every module switched on for the boxes, so each switch is the same width and only the tag can differ.
      const allOn = { delayMix: 40, phaserMix: 30, chorusMix: 30, reverbMix: 15, eqLow: 30, spinMix: 50 };
      const off = await run(100, {}), on = await run(100, { delayMix: 40, phaserMix: 30 }), none = await run(0, {});
      const level = await run(100, allOn);
      restore({}); await wait(300);
      return { off, on, none, level, line: off.line };
    }""")
    for k in ("off", "on", "none"): print("    %s: %s" % (k, tags[k]["tags"]))
    bars = tags["off"]["bars"]
    worst = max((abs(b["drawn"] - b["served"]) for b in bars if b["drawn"] is not None and b["served"] is not None), default=None)
    most = max((b["drawn"] or 0) for b in bars)
    print("    meters at 100: most %.3f, furthest from the core's served read at that depth %s" % (most, worst))
    lit = {"plane": "Picture · Memory (lit)", "eq": "Picture ·", "phaser": "Picture · Memory (lit)", "chorus": "Picture ·",
           "delay": "Picture · Motion (lit)", "reverb": "Picture ·"}
    faint = {"plane": "Picture · Memory", "eq": "Picture ·", "phaser": "Picture · Memory", "chorus": "Picture ·",
             "delay": "Picture · Motion", "reverb": "Picture ·"}
    check("at Amount 100, every module switched off: Memory lit by the Phaser and the Plane, Motion by the Delay, the rest faint and unnamed",
          tags["off"]["tags"] == lit, str(tags["off"]["tags"]))
    check("and the same with the Delay and the Phaser switched on: the tag is the connection, on or off",
          tags["on"]["tags"] == lit, str(tags["on"]["tags"]))
    check("at Amount nought every module's line carries the tag, the reads named and none lit",
          tags["none"]["tags"] == faint, str(tags["none"]["tags"]))
    check("null: a module without its tag is told apart: the same rule fails a line with the chorus's tag taken out",
         dict(faint, chorus="none") != faint)
    check("and at nought no bar is filled", all(v == 0 for v in tags["none"]["filled"].values()), str(tags["none"]["filled"]))
    check("the chorus, the EQ and the reverb, which no read reaches, have their bar empty at 100",
          all(tags["off"]["filled"][fx] == 0 for fx in ("chorus", "eq", "reverb")), str(tags["off"]["filled"]))
    check("and the line beside it still says what the module does: Off for a delay switched off", tags["line"] == "Off",
          tags["line"])
    # The knob rule's style: the tag's box, in size and in its place from the
    # switch, is the same on a module reached and one not, every module on so
    # the switches are alike. Its null is the box each would have with no
    # width kept, which differs between "Picture ·" and "Picture · Memory".
    boxes, natural = tags["level"]["boxes"], tags["level"]["natural"]
    print("    boxes %s; with no width kept %s" % (boxes, natural))
    check("every module's tag is one box, the same size and the same distance from its switch, reached or not",
          len(set(map(tuple, boxes.values()))) == 1, str(boxes))
    check("null: with no width kept the reached and unreached tags differ, so the rule can see a shift",
          natural["phaser"] != natural["chorus"], "%s against %s" % (natural["phaser"], natural["chorus"]))
    check("and the box kept is as wide as the widest it holds", all(boxes["phaser"][0] >= v for v in natural.values()),
          "%s against %s" % (boxes["phaser"][0], max(natural.values())))
    check("each lit tag carries a bar for its read, Memory on the Phaser and the Plane and Motion on the Delay",
          all(b["drawn"] is not None and b["read"] == b["key"] for b in bars), str(bars[:3]))
    check("on a moving figure at Amount 100 a bar reads above nought", most > 0.05, "%.3f" % most)
    check("and each bar is the push the core serves for its read at the hand's depth, within 0.05",
          worst is not None and worst < 0.05, str(worst))
    # The null of the last: the same bars against the push at half the depth,
    # an Amount of 50, are told apart wherever the read is up at all.
    halved = [abs(b["drawn"] - b["served"] / 2) for b in bars if b["served"] and b["served"] > 0.12]
    check("null: against the push at half the depth the same comparison goes red", bool(halved) and max(halved) >= 0.05,
          str(halved[:4]))

    print("\n--- every module's arrow, whatever its switch says ---")
    # From a review of testing (19 Nov): only the EQ's arrow showed while its module was off, so a player could
    # not look at a module's settings before switching it on. Each module off: its arrow seen and the thing
    # under the pointer at its middle, a real click opens its rest and leaves it off, and the arrow stands where
    # it stands with the module on. The null is one arrow hidden, as testing had it.
    ARROWS = """() => { const out = {};
      for (const m of document.querySelectorAll('.fx-module[data-fx]')) {
        const a = m.querySelector('.fx-open'), r = a.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        const hit = document.elementFromPoint(cx, cy);
        out[m.dataset.fx] = { seen: r.width > 0 && r.height > 0 && getComputedStyle(a).visibility === 'visible',
          top: !!hit && (hit === a || a.contains(hit)), on: fxOn(m.dataset.fx),
          // Across: a module's line grows with its knobs when on, and everything on it is centred on the line.
          box: [r.left, r.width].map((v) => Math.round(v * 10) / 10),
          module: [m.getBoundingClientRect().top, m.getBoundingClientRect().height].map((v) => Math.round(v * 10) / 10) };
      }
      return out; }"""
    p.evaluate("""() => { closeOverlay(); restore(BASE_SETUP); setBenchTab('space'); openFx(null); fxOpen = null;
      for (const m of document.querySelectorAll('.fx-module[data-fx]')) { const rest = m.querySelector('.fx-rest'); if (rest) rest.hidden = true; delete m.dataset.open; }
      paintRack(); }""")
    p.wait_for_timeout(300)
    off = p.evaluate(ARROWS)
    print("    off: %s" % {k: (v["seen"], v["top"], v["on"]) for k, v in off.items()})
    check("every module off, its arrow seen and the thing at its middle: %s" % ", ".join(off),
          len(off) == 7 and all(v["seen"] and v["top"] and not v["on"] for v in off.values()), str(off))
    opened = {}
    for fx in [k for k in off if k != "eq"]:
        p.locator('.fx-open[data-fx-open="%s"]' % fx).click(); p.wait_for_timeout(200)
        opened[fx] = p.evaluate("""(fx) => { const m = document.querySelector('.fx-module[data-fx="' + fx + '"]'), rest = m.querySelector('.fx-rest');
          return { open: !!rest && !rest.hidden && m.dataset.open === '1', on: fxOn(fx), main: m.querySelector('.fx-main').getClientRects().length > 0 }; }""", fx)
        p.locator('.fx-open[data-fx-open="%s"]' % fx).click(); p.wait_for_timeout(150)
    print("    opened off: %s" % opened)
    check("a press on each module's arrow, the module off, opens its settings and leaves it off (the switch is a view over values)",
          all(v["open"] and not v["on"] and v["main"] for v in opened.values()) and len(opened) == 6, str(opened))
    p.evaluate("() => { for (const fx of ['phaser', 'chorus', 'delay', 'reverb']) switchFx(fx); paintRack(); }"); p.wait_for_timeout(300)
    on = p.evaluate(ARROWS)
    p.evaluate("() => { restore(BASE_SETUP); paintRack(); }"); p.wait_for_timeout(200)
    moved = [fx for fx in ("phaser", "chorus", "delay", "reverb") if on[fx]["box"] != off[fx]["box"] or not on[fx]["on"]]
    check("and each arrow stands where it stood across its line with the module switched on", not moved, str([(fx, off[fx]["box"], on[fx]["box"]) for fx in moved]))
    # Showing the arrows moves nothing: every module's box, off, as it is with testing's rule that hid them.
    p.evaluate("""() => { const st = document.createElement('style'); st.id = 'hideArrows';
      st.textContent = '.fx-module[data-on="0"]:not([data-open]):not([data-fx="eq"]) .fx-open { display: none; }'; document.head.appendChild(st); }""")
    p.wait_for_timeout(150)
    hidden = p.evaluate(ARROWS)
    p.evaluate("() => document.getElementById('hideArrows').remove()"); p.wait_for_timeout(150)
    check("and the arrows shown move nothing: every module off stands as it did with them hidden, as testing had them",
          all(hidden[fx]["module"] == off[fx]["module"] for fx in off), str([(fx, off[fx]["module"], hidden[fx]["module"]) for fx in off if hidden[fx]["module"] != off[fx]["module"]]))
    check("null: and with them hidden the reading sees them gone", not any(hidden[fx]["seen"] for fx in off if fx != "eq"), str({k: v["seen"] for k, v in hidden.items()}))
    p.evaluate("() => document.querySelector('.fx-open[data-fx-open=\"delay\"]').style.display = 'none'"); p.wait_for_timeout(100)
    hid = p.evaluate(ARROWS)
    p.evaluate("() => document.querySelector('.fx-open[data-fx-open=\"delay\"]').style.display = ''")
    check("null: the Delay's arrow hidden, as testing hid it while off, is seen not to be there",
          not (hid["delay"]["seen"] and hid["delay"]["top"]), str(hid["delay"]))

    p.evaluate("() => { setBenchTab('space'); openFx('plane', true); }"); p.wait_for_timeout(200)
    os.makedirs(os.path.join(HERE, "shots"), exist_ok=True)
    p.screenshot(path=os.path.join(HERE, "shots", "rack-plane.png"))
    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print("\n%d failed" % len(fails) if fails else "\nall passed")
sys.exit(1 if fails else 0)
