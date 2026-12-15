"""Poly: every held note sounding, and a picture that draws some of them.

What would go wrong, and what is checked for it:

- the draw rule picking the wrong notes. The fixture is five notes pressed in
  an order that is not their pitch order, with the top note pressed FIRST, so
  that "outer", "highest" and "most recent" all give different answers and no
  two rules can pass for each other;
- what is heard and what is drawn coming apart. Since P4 of the plan they are
  one pair: every held note is drawn, the outer two leaning onto their axes
  and the rest in the middle, and what is heard is the picture. Checked at the
  core, by energy at each note's own frequency in each lane, and again through
  the worklet, where the picture crosses a thread and the sound goes to the
  speakers;
- voices sharing an envelope, so releasing one note ends the chord;
- the tuning: just is the lowest note's small whole-number ratios, exactly;
- the chord being clamped, when louder was asked for and the limiter is what
  catches it - and the picture with it, since it is the sound;
- the cap, the readout, the sources and the setup code;
- poly lingering after the thing that made it poly has gone.

Frequencies are read by a Hann-windowed single-bin transform at each note's
frequency, never by the page's pitch estimator: that counts zero crossings, and
a sum of notes crosses zero at the rate of none of them.
"""
import os, sys
from playwright.sync_api import sync_playwright
import compare
import corpus

HERE = os.path.dirname(os.path.abspath(__file__))
# The compiled core's generator, rendered in the page (stage 5, step 6): compiled_core.js.
COMPILED_CORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compiled_core.js")
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

HZ = lambda note: 440 * 2 ** ((note - 69) / 12)

# Energy at one frequency, installed once.
BIN = """(src) => { window.__bin = eval(src); }"""
BIN_SRC = """(x, f, rate) => {
  let re = 0, im = 0;
  for (let i = 0; i < x.length; i++) {
    const w = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (x.length - 1));
    re += x[i] * w * Math.cos(2 * Math.PI * f * i / rate);
    im -= x[i] * w * Math.sin(2 * Math.PI * f * i / rate);
  }
  return Math.hypot(re, im) / x.length;
}"""

# A core of its own, driven directly: the arithmetic under test without a
# frame loop or a keyboard between it and the assertion.
CORE = """([voices, seconds, shape]) => {
  const rate = 44100;
  const quiet = [0, 1].map(() => ({ shape: 'sine', rate: 1, depth: 0, phase: 0, held: 0, value: 0 }));
  const core = compiledGenerator(rate, GEN_SLOTS, quiet);
  core.set('shape', shape || 'sine');
  core.set('voices', voices);
  window.__core = core;
  const n = Math.round(rate * seconds);
  const pl = new Float32Array(n), pr = new Float32Array(n);
  const hl = new Float32Array(n), hr = new Float32Array(n);
  core.block(pl, pr, n, hl, hr);
  window.__run = { pl, pr, hl, hr, rate };
  return n;
}"""

# Energy at each of the given frequencies in the last `tail` seconds of each
# of the four channels, as a fraction of the loudest.
READ = """([freqs, tail]) => {
  const { pl, pr, hl, hr, rate } = window.__run;
  const take = (x) => x.subarray(x.length - Math.round(rate * tail));
  const out = {};
  for (const [k, x] of [['pl', pl], ['pr', pr], ['hl', hl], ['hr', hr]]) {
    out[k] = freqs.map((f) => window.__bin(take(x), f, rate));
  }
  let peak = { pl: 0, pr: 0, hl: 0, hr: 0 };
  for (const [k, x] of [['pl', pl], ['pr', pr], ['hl', hl], ['hr', hr]]) {
    const t = take(x);
    let m = 0, s = 0;
    for (let i = 0; i < t.length; i++) { m = Math.max(m, Math.abs(t[i])); s += t[i] * t[i]; }
    peak[k] = { max: m, rms: Math.sqrt(s / t.length) };
  }
  out.peak = peak;
  return out;
}"""


def rounded(xs):
    return [round(x, 4) for x in xs]


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME,
                           args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.on("console", lambda m: bad.append("console: " + m.text)
         if m.type == "error" and "ERR_CERT" not in m.text else None)
    p.add_init_script(path=COMPILED_CORE)
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(700)
    corpus.old_opening(p)  # the opening it was written against (P8h)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.wait_for_timeout(200)
    p.evaluate(BIN, BIN_SRC)

    print("\n--- the core: what is drawn, and what is heard ---")
    C, E, G = HZ(48), HZ(48) * 5 / 4, HZ(48) * 3 / 2
    chord = [{"note": 48, "freq": C, "velocity": 1, "role": "x"},
             {"note": 52, "freq": E, "velocity": 1, "role": "u"},
             {"note": 55, "freq": G, "velocity": 1, "role": "y"}]
    p.evaluate(CORE, [chord, 0.6, "sine"])
    r = p.evaluate(READ, [[C, E, G], 0.3])
    print("    energy at C, E, G - picture L %s, picture R %s, heard L %s, heard R %s"
          % (rounded(r["pl"]), rounded(r["pr"]), rounded(r["hl"]), rounded(r["hr"])))
    full = max(r["pl"][0], 1e-9)
    # The lean: X's note on the left at full and the right at half, Y's the
    # mirror, an inner note in the middle at the power of a leaning one. The
    # first hard pan - X's note on the left alone - came apart across the
    # ears; the version before P4 drew the outer two hard and left the inner
    # note out of the picture. Both are read here as wrong, by feeding the
    # check their shape.
    LEAN, INNER = 0.5, ((1 + 0.25) / 2) ** 0.5
    def leans(pl, pr):
        near = lambda a, b: abs(a - b) < 0.03
        return (near(pl[2] / pl[0], LEAN) and near(pr[0] / pr[2], LEAN) and near(pr[2], pl[0])
                and near(pl[1] / pl[0], INNER) and near(pr[1] / pr[2], INNER))
    check("X's note leans left and Y's right, by half, and the inner E is drawn in the middle",
          leans(r["pl"], r["pr"]), "X %s, Y %s" % (rounded(r["pl"]), rounded(r["pr"])))
    check("and the check fails on the hard pan, and on the inner note left out",
          not leans([1, INNER, 0], [0, INNER, 1]) and not leans([1, 0, LEAN], [LEAN, 0, 1]))
    same = p.evaluate("""() => { const { pl, pr, hl, hr } = window.__run; let w = 0;
      for (let i = 0; i < pl.length; i++) w = Math.max(w, Math.abs(hl[i] - pl[i]), Math.abs(hr[i] - pr[i]));
      let z = 0; for (let i = 0; i < pl.length; i++) z = Math.max(z, Math.abs(hl[i] - pr[i]));
      return { w, z }; }""")
    # Until 16 Nov what was heard was the picture, sample for sample, and the
    # outer notes leaned in the ears as on the screen. Every note is heard in
    # both ears at full now, the same in each, whatever the picture leans
    # (web/docs/both-ears.md): each note's energy in the left the right's.
    even = lambda hl, hr: all(abs(hl[k] / max(hr[k], 1e-12) - 1) < 0.03 and abs(hl[k] / max(hl[0], 1e-12) - 1) < 0.03
                              for k in range(3))
    check("what is heard is every note in both ears alike, each as loud as the others, where the picture leans them",
          even(r["hl"], r["hr"]), "heard L %s, heard R %s" % (rounded(r["hl"]), rounded(r["hr"])))
    check("null: the picture, which was what was heard, leans them", not even(r["pl"], r["pr"]) and same["w"] > 0.05,
          "picture L %s, R %s; heard from it by %.3g" % (rounded(r["pl"]), rounded(r["pr"]), same["w"]))
    # The first version panned the drawn notes as a dyad does - bass left,
    # melody right - and this check asserted it. Played, a chord came apart
    # across the ears: the root alone in one and everything else in the other.
    check("and every note is heard in both ears",
          all(r[side][k] > full * 0.4 for side in ("hl", "hr") for k in range(3)),
          "heard L %s, heard R %s" % (rounded(r["hl"]), rounded(r["hr"])))

    # Louder, not normalised - and the picture keeps its edge.
    four = [{"note": n, "freq": HZ(n), "velocity": 1, "role": "u"} for n in (48, 52, 55, 59)]
    p.evaluate(CORE, [four[:1], 0.5, "sine"]); one = p.evaluate(READ, [[C], 0.3])["peak"]
    p.evaluate(CORE, [four, 0.5, "sine"]); many = p.evaluate(READ, [[C], 0.3])["peak"]
    print("    one voice heard: rms %.3f, peak %.3f; four: rms %.3f, peak %.3f"
          % (one["hl"]["rms"], one["hl"]["max"], many["hl"]["rms"], many["hl"]["max"]))
    check("four notes are louder than one - about twice, not the same",
          many["hl"]["rms"] > one["hl"]["rms"] * 1.6, "%.3f against %.3f"
          % (many["hl"]["rms"], one["hl"]["rms"]))
    check("and what is heard is not clamped, because the limiter is what catches it",
          many["hl"]["max"] > 1.0, "peak %.3f" % many["hl"]["max"])
    p.evaluate(CORE, [[dict(v, role="xy") for v in four], 0.5, "sine"])
    edge = p.evaluate(READ, [[C], 0.3])["peak"]
    # Before P4 the picture was held to full scale, the edge of the screen,
    # and this check asserted it. With the picture the sound, a clamp there
    # would clip every loud chord; the screen clips where it draws instead.
    check("and nor is the picture, which is the sound: the screen clips where it draws",
          edge["pl"]["max"] > 1.0 and abs(edge["pl"]["max"] - edge["hl"]["max"]) < 1e-6,
          "picture %.4f, heard %.4f" % (edge["pl"]["max"], edge["hl"]["max"]))

    # A note changing role - from leaning left to leaning right as the chord
    # changes - has its gains glide rather than step. A square wave, because
    # its value is always near full either way: with a sine the switch could
    # land near a zero crossing and a step would look like a glide by luck.
    # Read as the peak of a few samples either side of the switch, so a
    # square's edge in the window does not decide it.
    jump = p.evaluate("""([C]) => {
      const rate = 44100;
      const quiet = [0, 1].map(() => ({ shape: 'sine', rate: 1, depth: 0, phase: 0, held: 0, value: 0 }));
      const core = compiledGenerator(rate, GEN_SLOTS, quiet);
      core.set('shape', 'square');
      core.set('voices', [{ note: 48, freq: C, velocity: 1, role: 'x' }]);
      const a = [0, 1, 2, 3].map(() => new Float32Array(8820));
      core.block(a[0], a[1], 8820, a[2], a[3]);
      core.set('voices', [{ note: 48, freq: C, velocity: 1, role: 'y' }]);
      const b = [0, 1, 2, 3].map(() => new Float32Array(2205));
      core.block(b[0], b[1], 2205, b[2], b[3]);
      const peak = (x, from, to) => { let m = 0; for (let i = from; i < to; i++) m = Math.max(m, Math.abs(x[i])); return m; };
      return { before: peak(a[1], 8800, 8820), first: peak(b[1], 0, 20), later: peak(b[1], 2005, 2205) };
    }""", [C])
    print("    C moving from X to Y: its right side was %.4f, first samples after %.4f, 50 ms later %.4f"
          % (jump["before"], jump["first"], jump["later"]))
    glides = lambda j: j["first"] < j["before"] * 1.25 and j["later"] > j["before"] * 1.8
    check("a note moving across the picture glides over milliseconds, not in one sample",
          glides(jump), str(jump))
    check("and the check fails on a step", not glides(dict(jump, first=jump["later"])))

    print("\n--- each voice has its own envelope ---")
    # Read by the sound since stage 5's step 6: the page's own generator,
    # whose voices could be read back stage by stage, went with its engine, and
    # the compiled core rendered here hands back samples and readings, not its
    # voices. Each note's energy, at its own frequency, over the last 8192
    # samples of a run. That a note added to a chord does not restart the
    # others' envelopes is held now by core/tests/core_tests.py's generator
    # runs, recorded from the page's (its voicesRun chords change mid-note).
    env = p.evaluate("""([chord]) => {
      const core = window.__core;
      const rate = 44100;
      const run = (seconds) => {
        const n = Math.round(rate * seconds);
        const a = [0, 1, 2, 3].map(() => new Float32Array(n));
        core.block(a[0], a[1], n, a[2], a[3]);
        return a;
      };
      const levels = (a) => { const x = a[2].subarray(a[2].length - 8192); return chord.map((v) => window.__bin(x, v.freq, rate)); };
      core.set('voices', null);
      core.set('releaseMs', 60);
      core.set('voices', chord);
      const before = levels(run(0.3));
      core.set('voices', chord.filter((v) => v.note !== 52));   // E released
      const after = levels(run(0.4));
      return { before, after };
    }""", [chord])
    print("    held %s; E released %s" % (rounded(env["before"]), rounded(env["after"])))
    (c0, e0, g0), (c1, e1, g1) = env["before"], env["after"]
    check("releasing one note releases that voice and no other: E falls silent, C and G sound on at their level",
          e0 > 0.05 and e1 < c1 * 0.01 and abs(c1 / c0 - 1) < 0.05 and abs(g1 / g0 - 1) < 0.05,
          "C %.4f -> %.4f, E %.4f -> %.5f, G %.4f -> %.4f" % (c0, c1, e0, e1, g0, g1))
    check("null: and the reading sees a voice still sounding: E before its release is not silent", not (e0 < c0 * 0.01), "%.4f" % e0)

    print("\n--- the draw rules, through the keyboard ---")
    # The top note pressed first, so outer, highest and most recent disagree.
    p.evaluate("() => { setScreenKeys(true); el.midiPoly.click(); }")
    p.wait_for_timeout(150)
    ORDER = [74, 48, 52, 55, 59]
    p.evaluate("(order) => { for (const n of order) midiNoteOn(n, 100); }", ORDER)

    def roles(count, which):
        return p.evaluate("""([count, which]) => {
          el.midiDrawCount.value = String(count); el.midiDrawCount.dispatchEvent(new Event('change'));
          el.midiDrawWhich.value = which; el.midiDrawWhich.dispatchEvent(new Event('change'));
          const out = {};
          for (const v of genSettings().voices) out[v.note] = v.role;
          return out;
        }""", [count, which])

    def xy(r):
        return (sorted(int(n) for n, v in r.items() if v == "x"),
                sorted(int(n) for n, v in r.items() if v == "y"))

    cases = [
        (2, "outer", ([48], [74])),
        (3, "outer", ([48], [59, 74])),
        (3, "lowest", ([48], [52, 55])),
        (2, "highest", ([59], [74])),
        (2, "recent", ([55], [59])),
    ]
    for count, which, want in cases:
        got = xy(roles(count, which))
        check("draw %d, %s: X %s, Y %s" % (count, which, want[0], want[1]),
              got == want, "got X %s, Y %s" % got)

    counts = p.evaluate("""() => { const v = genSettings().voices;
      return { n: v.length, u: v.filter((x) => x.role === 'u').length }; }""")
    check("everything not drawn is still sounding", counts == {"n": 5, "u": 3}, str(counts))

    p.wait_for_timeout(450)
    readout = p.evaluate("() => el.readoutDetail.textContent")
    check("the readout says how many notes make the outline",
          "outline 2 of 5 notes" in readout, readout)

    # Two notes: every rule is the dyad.
    p.evaluate("(order) => { for (const n of order) midiNoteOff(n); }", ORDER)
    p.evaluate("() => { midiNoteOn(55, 100); midiNoteOn(48, 100); }")
    two = [xy(roles(2, w)) for w in ("outer", "lowest", "highest", "recent")]
    check("two notes held are the dyad under every rule - lower on X, upper on Y",
          all(t == ([48], [55]) for t in two), str(two))
    p.wait_for_timeout(450)
    quiet = p.evaluate("() => el.readoutDetail.textContent")
    check("and with nothing left out, the readout says nothing about it",
          "drawing" not in quiet, quiet)
    p.evaluate("() => { midiNoteOff(48); }")
    one_role = p.evaluate("() => genSettings().voices.map((v) => v.role)")
    check("one note is drawn on both axes, the unison it has always been",
          one_role == ["xy"], str(one_role))
    p.evaluate("() => midiNoteOff(55)")

    print("\n--- tuning ---")
    # The report this is written against: hold a high C, add an A under it and
    # the C's waveform changed; add an E flat instead and it changed a different
    # way. Just intonation tuned to the lowest note did that - the A became the
    # reference and the C moved 16 cents to sit a just minor third above it -
    # and it was on by default because it followed the dyad's Just switch,
    # which is on by default. So this runs with that switch ON.
    tuned = p.evaluate("""() => {
      setTuning(true);
      const c5 = () => genSettings().voices.find((v) => v.note === 72).freq;
      midiNoteOn(72, 100); const alone = c5();
      midiNoteOn(69, 100); const underA = c5(); midiNoteOff(69);
      midiNoteOn(63, 100); const underEb = c5(); midiNoteOff(63);
      midiNoteOff(72);
      for (const n of [48, 52, 55]) midiNoteOn(n, 100);
      const equal = genSettings().voices.map((v) => v.freq);
      el.midiPolyJust.checked = true; el.midiPolyJust.dispatchEvent(new Event('change'));
      const just = genSettings().voices.map((v) => v.freq);
      for (const n of [48, 52, 55]) midiNoteOff(n);
      midiNoteOn(72, 100); midiNoteOn(69, 100); const justUnderA = c5();
      midiNoteOff(69); midiNoteOff(72);
      el.midiPolyJust.checked = false; el.midiPolyJust.dispatchEvent(new Event('change'));
      return { alone, underA, underEb, equal, just, justUnderA, row: !el.midiPolyJustRow.hidden };
    }""")
    print("    C5 alone %.2f, over A4 %.2f, over E flat 4 %.2f; triad equal %s, just %s"
          % (tuned["alone"], tuned["underA"], tuned["underEb"],
             [round(f, 2) for f in tuned["equal"]], [round(f, 2) for f in tuned["just"]]))
    check("by default a note under the melody does not retune it, even with Just on",
          tuned["alone"] == HZ(72) and tuned["underA"] == HZ(72) and tuned["underEb"] == HZ(72),
          "%.3f, %.3f, %.3f" % (tuned["alone"], tuned["underA"], tuned["underEb"]))
    check("by default each key is as it is",
          all(abs(f - HZ(n)) < 1e-9 for f, n in compare.pairs(tuned["equal"], (48, 52, 55))),
          str(tuned["equal"]))
    c0 = tuned["just"][0]
    check("tuned to its lowest note, a triad is 4:5:6 exactly",
          abs(tuned["just"][1] / c0 - 5 / 4) < 1e-12 and abs(tuned["just"][2] / c0 - 3 / 2) < 1e-12,
          str(tuned["just"]))
    check("and then the melody does move with what is under it - which is why it is not the default",
          abs(tuned["justUnderA"] - HZ(69) * 6 / 5) < 1e-9, "%.3f" % tuned["justUnderA"])
    check("the choice is offered where a chord plays", tuned["row"], str(tuned["row"]))

    print("\n--- the cap ---")
    capped = p.evaluate("""() => {
      for (let n = 48; n < 58; n++) midiNoteOn(n, 100);
      const v = genSettings().voices.map((x) => x.note);
      return { v, held: midi.notes.length, poly: midi.poly };
    }""")
    p.wait_for_timeout(450)
    said = p.evaluate("() => el.readoutDetail.textContent")
    p.evaluate("() => { for (let n = 48; n < 58; n++) midiNoteOff(n); }")
    print("    ten held: %s; %s" % (capped, said))
    check("ten held, eight sound - the eight most recent",
          capped["v"] == list(range(50, 58)) and capped["held"] == 10, str(capped["v"]))
    check("and the readout says so", "8 of 10 held sound" in said, said)

    # The note sources - how many held, their spread, the melody and the inner
    # voices - were cut in F4b (7 Nov) with the matrix's other sources. The
    # null: a chord held registers none of them.
    print("\n--- the note sources are gone ---")
    gone = p.evaluate("""() => {
      midiNoteOn(48, 127); midiNoteOn(52, 64); midiNoteOn(55, 127);
      const out = ['notes.count', 'notes.spread', 'notes.top', 'notes.inner'].filter((id) => MOD_SOURCES.has(id));
      for (const n of [48, 52, 55]) midiNoteOff(n);
      return out;
    }""")
    check("a chord held registers none of the cut note sources", gone == [], str(gone))

    rowed = p.evaluate("""() => {
      setMidiMode('poly');
      // A wireframe was the other place with no row, until G2 took it.
      const out = { wave: !el.midiDrawRow.hidden };
      setMidiMode('dyad'); out.dyad = !el.midiDrawRow.hidden;
      setMidiMode('poly');
      return out;
    }""")
    check("the Draw row is there only where a chord can play",
          rowed == {"wave": True, "dyad": False}, str(rowed))

    # While the input is drawn, whole or in bands, the generator's own figure
    # is not, so there is no second figure to lay notes across: every note is
    # on both sides. Asked of the rule itself, under a source that draws its
    # input and one that has the band split's lanes; the null is the same
    # chord on the generator's own, which has an outline. Until P5 the stand-in
    # was the generator as a rack's lane.
    racked = p.evaluate("""() => {
      setMidiMode('poly');
      el.midiDrawCount.value = '2'; el.midiDrawCount.dispatchEvent(new Event('change'));
      for (const n of [48, 52, 55]) midiNoteOn(n, 100);
      const own = polyVoices(0).map((v) => v.role);
      const saved = state.source;
      let lane, bands;
      try {
        state.source = Object.create(saved, { lanes: { value: null }, drawsInput: { value: true } });
        lane = polyVoices(0).map((v) => v.role);
        state.source = Object.create(saved, { lanes: { value: [{}, {}, {}, {}] }, drawsInput: { value: false } });
        bands = polyVoices(0).map((v) => v.role);
      } finally { state.source = saved; }
      for (const n of [48, 52, 55]) midiNoteOff(n);
      return { own, lane, bands };
    }""")
    print("    roles of C, E, G: on its own %s, input drawn %s, in bands %s" % (racked["own"], racked["lane"], racked["bands"]))
    check("with the input drawn, whole or in bands, every note of a chord is on both sides",
          racked["lane"] == ["xy", "xy", "xy"] and racked["bands"] == ["xy", "xy", "xy"], str(racked))
    check("and on its own the same chord has an outline, which the check would not pass",
          racked["own"] != racked["lane"] and "x" in racked["own"], str(racked))

    print("\n--- it stops being poly when it should ---")
    gone = p.evaluate("""() => {
      midiNoteOn(48, 100); midiNoteOn(55, 100);
      const out = { on: genSettings().voices !== null };
      setMidiMode('dyad'); out.dyad = genSettings().voices;
      setMidiMode('poly'); out.back = genSettings().voices !== null;
      // A harmonograph played no chord either, until G2 took it.
      midiApplyGate(); out.wave = genSettings().voices !== null;
      setScreenKeys(false); midiApplyGate(); out.closed = genSettings().voices;
      return out;
    }""")
    print("    %s" % gone)
    check("switching to dyad ends the chord", gone["on"] and gone["dyad"] is None, str(gone))
    check("and back to poly resumes it", gone["back"], str(gone))
    # Until 10 Nov the keys shut, with no port, ended the chord too: poly
    # asked for a keyboard as the gate did. It plays the notes held with none
    # since, as the site waits for a note as the plugin does; these two were
    # struck from code rather than on the keys, so shutting them lets go of
    # neither.
    closed = [v["note"] for v in gone["closed"]] if isinstance(gone["closed"], list) else None
    check("and the keys shut leave the chord the notes hold", closed == [48, 55], str(gone))

    print("\n--- through the worklet: the picture crosses a thread, the sound does not ---")
    heard = p.evaluate("""async () => {
      setScreenKeys(true); setMidiMode('poly');
      genSet('shape', 'sine');
      el.midiDrawCount.value = '2'; el.midiDrawCount.dispatchEvent(new Event('change'));
      await applyGeneratorSound();
      for (const n of [48, 52, 55]) midiNoteOn(n, 100);
      const chain = Array.from(monitorChains)[0];
      const ctx = chain.input.context;
      const tap = ctx.createAnalyser(); tap.fftSize = 16384;
      chain.input.connect(tap);
      await new Promise((r) => setTimeout(r, 900));
      const x = new Float32Array(tap.fftSize); tap.getFloatTimeDomainData(x);
      const w = state.source.getLatestWindow(16384);
      const rate = ctx.sampleRate;
      const tone = genSettings().voices.map((v) => v.freq);
      const out = { audible: state.source.audible(), chains: monitorChains.size,
        heard: tone.map((f) => window.__bin(x, f, rate)),
        drawnL: tone.map((f) => window.__bin(w[0], f, rate)),
        drawnR: tone.map((f) => window.__bin(w[1], f, rate)) };
      for (const n of [48, 52, 55]) midiNoteOff(n);
      { const v = genVoice(); if (v) await v.setSound(false); syncGeneratorSound(); }
      return out;
    }""")
    print("    C, E, G - heard %s; drawn X %s; drawn Y %s"
          % (rounded(heard["heard"]), rounded(heard["drawnL"]), rounded(heard["drawnR"])))
    top = max(heard["drawnL"][0], 1e-9)
    check("the worklet is sounding", heard["audible"] and heard["chains"] == 1, str(heard))
    # Before P4 the speakers had the E and the picture did not, and these
    # two checks asserted it. Now the picture posted back has every note, and
    # the speakers have them in the picture's proportions: the analyser
    # hears the two lanes' average, so each note's share is its two lanes'.
    check("the picture it posts back has the inner E, on both lanes",
          heard["drawnL"][1] > top * 0.5 and heard["drawnR"][1] > top * 0.5,
          "X %s, Y %s" % (rounded(heard["drawnL"]), rounded(heard["drawnR"])))
    def shares(h, dl, dr):
        both = [a + b for a, b in compare.pairs(dl, dr)]
        return all(abs(h[k] / h[0] - both[k] / both[0]) < 0.12 * both[k] / both[0] for k in (1, 2))
    check("and the speakers have the notes in the picture's proportions",
          shares(heard["heard"], heard["drawnL"], heard["drawnR"]),
          "heard %s" % rounded(heard["heard"]))
    check("and the check fails on the E missing from what is heard",
          not shares([heard["heard"][0], 0, heard["heard"][2]], heard["drawnL"], heard["drawnR"]))

    print("\n--- the setup code carries it ---")
    trip = p.evaluate("""() => {
      setMidiMode('poly');
      el.midiDrawCount.value = '4'; el.midiDrawCount.dispatchEvent(new Event('change'));
      el.midiDrawWhich.value = 'highest'; el.midiDrawWhich.dispatchEvent(new Event('change'));
      el.midiPolyJust.checked = true; el.midiPolyJust.dispatchEvent(new Event('change'));
      const snap = snapshot();
      setMidiMode('dyad'); midi.draws[0] = { count: 2, which: 'outer' }; midi.polyJust = false;
      restore(snap);
      // Copied: the second restore below writes into the same object.
      return { mode: midi.mode, draw: { ...midi.draws[0] }, box: el.midiDrawCount.value,
               which: el.midiDrawWhich.value, just: midi.polyJust, box2: el.midiPolyJust.checked,
               old: (() => { restore({ midiMode: 'dyad' }); return { ...midi.draws[0], just: midi.polyJust }; })() };
    }""")
    print("    %s" % trip)
    check("poly and its draw rule survive a setup code",
          trip["mode"] == "poly" and trip["draw"] == {"count": 4, "which": "highest"}
          and trip["box"] == "4" and trip["which"] == "highest"
          and trip["just"] is True and trip["box2"] is True, str(trip))
    check("and a code from before poly existed comes back as the defaults",
          trip["old"] == {"count": 2, "which": "outer", "just": False}, str(trip["old"]))

    print("\n--- Glide in Poly ---")
    # Until 9 Nov Glide moved only the one pitch Dyad and Mono share, and a
    # chord's notes stepped whatever it said. Now a new note starts where the
    # last had got to and slides to its own. C4 held, let go, then G4 alone:
    # in its first 40 ms G4 is still on its way up from C4 with Glide at
    # 300 ms, and there three seconds later. The null: the same with Glide off is
    # at G4 from the start, so the early reading can tell a glide from none.
    GLIDE = """(glideMs) => {
      const rate = 44100, quiet = [0, 1].map(() => ({ shape: 'sine', rate: 1, depth: 0, phase: 0, held: 0, value: 0 }));
      const core = compiledGenerator(rate, GEN_SLOTS, quiet);
      core.set('shape', 'sine'); core.set('glideMs', glideMs); core.set('releaseMs', 2);
      const run = (sec) => { const n = Math.round(rate * sec), a = [0, 1, 2, 3].map(() => new Float32Array(n));
                             core.block(a[0], a[1], n, a[2], a[3]); return a[2]; };
      // C4, let go and quiet before G4, so the early reading is G4's alone:
      // under C4's tail the two read as the octave below C4.
      core.set('voices', [{ note: 60, freq: 261.63, velocity: 1, role: 'xy' }]); run(0.4);
      core.set('voices', []); run(0.05);
      core.set('voices', [{ note: 67, freq: 392.0, velocity: 1, role: 'xy' }]);
      // Late after ten of the glide's 300 ms, since it nears its note as an exponential does.
      const early = run(0.04), late = (run(3), run(0.1));
      return { early: estimateFrequency(early, rate), late: estimateFrequency(late, rate) };
    }"""
    slid = p.evaluate(GLIDE, 300)
    still = p.evaluate(GLIDE, 0)
    print("    Glide 300 ms: G4's first 40 ms read %s Hz, three seconds on %s; Glide off: %s, %s" % (
        slid["early"] and round(slid["early"], 1), slid["late"] and round(slid["late"], 1),
        still["early"] and round(still["early"], 1), still["late"] and round(still["late"], 1)))
    check("with Glide, a new note in Poly starts on its way from the last note's pitch and arrives",
          slid["early"] is not None and 262 < slid["early"] < 380 and slid["late"] is not None and abs(slid["late"] - 392) < 1,
          str(slid))
    check("null: with Glide off it is at its own pitch from the start",
         still["early"] is not None and abs(still["early"] - 392) < 1, str(still))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("every held note sounds, and the picture says which of them it draws")
