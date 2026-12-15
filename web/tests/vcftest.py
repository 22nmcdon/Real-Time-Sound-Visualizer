"""The voice filter (H3): a state-variable filter in every note, with key
tracking and an envelope of its own.

What would go wrong, and what is checked for it:

- the wrong response, and a filter that blows up when its cutoff moves:
  core/tests/pieces/vcf.py's since stage 5's step 6 (the core's filter held
  to Web Audio's biquad law, four types, three cutoffs and three Qs, to
  0.01 dB, and swept at audio rate at a Q of 20); the renders below are the
  compiled core's, through tests/compiled_core.js;
- key tracking that tracks the wrong thing: a saw's harmonics, each divided
  by the same saw unfiltered, are the cookbook response at the cutoff the
  note should have moved it to;
- the envelope: a note is bright as it opens and settles to the plain
  cutoff; each note of a chord has its own, from its own start; the dyad's is
  gated with the amplifier's;
- a source on the cutoff, layer B's own filter, the rows shown only while it
  is on, the panel and setup codes.
"""
import math, os, sys
import numpy as np
from playwright.sync_api import sync_playwright
import compare

HERE = os.path.dirname(os.path.abspath(__file__))
# The compiled core's generator, rendered in the page (stage 5, step 6): compiled_core.js.
COMPILED_CORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compiled_core.js")
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

RATE = 44100
BH = [0.35875, 0.48829, 0.14128, 0.01168]

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, ok, detail=""): check("null: " + name, ok, detail)


def line(x, f):
    x = np.asarray(x, dtype=float)
    n = len(x)
    i = np.arange(n)
    w = (BH[0] - BH[1] * np.cos(2 * np.pi * i / n)
         + BH[2] * np.cos(4 * np.pi * i / n) - BH[3] * np.cos(6 * np.pi * i / n))
    return abs(np.sum(x * w * np.exp(-2j * np.pi * f * i / RATE))) / np.sum(w) * 2


def cookbook_lp(f, fc, q):
    """The cookbook low pass's magnitude at f - the bilinear transform of the
    same prototype the filter is."""
    w0 = 2 * np.pi * fc / RATE
    alpha = np.sin(w0) / (2 * q)
    b = np.array([(1 - np.cos(w0)) / 2, 1 - np.cos(w0), (1 - np.cos(w0)) / 2])
    a = np.array([1 + alpha, -2 * np.cos(w0), 1 - alpha])
    z = np.exp(-1j * 2 * np.pi * f / RATE)
    return abs((b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z))


CORE = """(setup) => {
  const still = () => ({ shape: 'sine', rate: 0.2, depth: 0, phase: 0, held: 0, value: 0 });
  const core = compiledGenerator(44100, GEN_SLOTS, [still(), still()]);
  core.set('amp', 0.5); core.set('interval', 0); core.set('phase', 0);
  core.set('shape', 'ramp');
  for (const k in setup.tone) core.set(k, setup.tone[k]);
  for (const k in setup.toneB || {}) core.set(k, setup.toneB[k], 1);
  if (setup.route) core.setRoutes([{ held: setup.route.held, slot: VCF_SLOT, amount: 1 }]);
  if (setup.gated) { core.setGated(true); core.gate(true, 1); }
  const out = { L: [], HL: [], BL: [] };
  for (const step of setup.steps || [{ n: setup.n }]) {
    for (const k in step.tone || {}) core.set(k, step.tone[k]);
    const n = step.n, L = new Float32Array(n), R = new Float32Array(n);
    const HL = new Float32Array(n), HR = new Float32Array(n), BL = new Float32Array(n), BR = new Float32Array(n);
    core.block(L, R, n, HL, HR, BL, BR);
    for (let i = 0; i < n; i++) { out.L.push(L[i]); out.HL.push(HL[i]); out.BL.push(BL[i]); }
  }
  const from = setup.skip || 0;
  return { L: out.L.slice(from), HL: out.HL.slice(from), BL: out.BL.slice(from) };
}"""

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
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.wait_for_timeout(200)
    def run(tone, n=48510, skip=4410, **kw):
        out = p.evaluate(CORE, dict({"tone": tone, "n": n, "skip": skip}, **kw))
        return {k: np.asarray(v) for k, v in out.items()}

    # Against Web Audio's biquad, the Q trap and a cutoff swept every sample
    # were the page's own svfG and svfStep here, run in the page until stage
    # 5's step 6 deleted them with its engine: core/tests/pieces/vcf.py holds
    # the core's filter to the same three claims, each with its null.

    print("\n--- key tracking ---")
    rows = []
    # Half-way too: at nought and at one, "all the way whenever it is on"
    # gives the same answers as the real law, and a mutation of it passed.
    for f0 in (220, 880):
        for track in (0, 0.5, 1):
            fc = 1000 * (f0 / 261.63) ** track
            filt = run({"freq": f0, "vcfType": 1, "vcfCutoff": 1000, "vcfTrack": track}, n=88200)["L"]
            dry = run({"freq": f0}, n=88200)["L"]
            err = compare.peak(20 * math.log10(line(filt, k * f0) / line(dry, k * f0) / cookbook_lp(k * f0, fc, math.sqrt(0.5)))
                      for k in (1, 2, 3, 5, 8))
            rows.append((f0, track, round(fc), err))
    print("    note, track, cutoff it should be at, worst harmonic off the cookbook: %s"
          % [(a, b2, c, round(d, 4)) for a, b2, c, d in rows])
    check("each harmonic is cut by the cookbook's response at the tracked cutoff, to 0.02 dB: fixed at 0, half-way at 0.5, following the note at 1",
          all(r[3] < 0.02 for r in rows), str(rows))

    print("\n--- the envelope ---")
    one = [{"note": 57, "freq": 220, "velocity": 1, "role": "xy"}]
    env = run({"voices": one, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fDecayMs": 150,
               "fSustain": 0, "attackMs": 1, "sustain": 1}, n=44100, skip=0)["HL"]
    still = run({"voices": one, "vcfType": 1, "vcfCutoff": 300, "attackMs": 1, "sustain": 1}, n=44100, skip=0)["HL"]
    early, late = env[220:1102], env[30870:39690]
    b_early = line(early, 1100) / line(early, 220)
    b_late = line(late, 1100) / line(late, 220)
    b_still = line(still[30870:39690], 1100) / line(still[30870:39690], 220)
    print("    fifth harmonic against the note: %.4f as it opens, %.5f settled, %.5f with no envelope"
          % (b_early, b_late, b_still))
    check("a note opens bright and settles to the plain cutoff: its envelope, four octaves, then sustain nought",
          b_early > 10 * b_late and abs(b_late - b_still) < 0.01 * b_still, "%.4f, %.5f, %.5f" % (b_early, b_late, b_still))
    # Two notes, the second 400 ms after the first: each has its own.
    two = run({"voices": one, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fDecayMs": 150,
               "fSustain": 0, "attackMs": 1, "sustain": 1}, n=0, skip=0,
              steps=[{"n": 17640}, {"n": 4410, "tone": {"voices": one + [{"note": 64, "freq": 330, "velocity": 1, "role": "xy"}]}}])["HL"]
    win = two[17640 + 220:17640 + 1543]
    first = line(win, 1100) / line(win, 220)
    second = line(win, 1650) / line(win, 330)
    print("    30 ms after the second note: fifth harmonic of the first %.5f, of the second %.4f" % (first, second))
    check("each note of a chord has its own filter envelope, from its own start",
          second > 10 * first, "%.5f, %.4f" % (first, second))
    # A key let go: the filter's release is its own, so a note with a long
    # amplifier release and a short filter release goes dark while it is
    # still sounding.
    held = {"voices": one, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fSustain": 1,
            "fReleaseMs": 30, "attackMs": 1, "sustain": 1, "releaseMs": 2000}
    rel = run(held, n=0, skip=0, steps=[{"n": 13230}, {"n": 13230, "tone": {"voices": []}}])["HL"]
    before, after = rel[4410:13230], rel[13230 + 4410:26460]
    r_before = line(before, 1100) / line(before, 220)
    r_after = line(after, 1100) / line(after, 220)
    print("    fifth harmonic held open %.4f, and 100 ms after the key %.5f, the note still at %.2f of its level"
          % (r_before, r_after, line(after, 220) / line(before, 220)))
    check("letting go closes the filter on its own release while the note sounds on",
          r_after < 0.2 * r_before and line(after, 220) > 0.5 * line(before, 220), "%.4f, %.5f" % (r_before, r_after))
    # A cutoff moved in the middle of a sustained note, nothing else moving:
    # the coefficient is cached, and this is what would go stale.
    # The filter's own envelope settled - attack 1 ms, sustain 1 - so that
    # nothing but the cutoff moves: the first version left it decaying, its
    # level changed every sample, the cache was refreshed anyway and a stale
    # cache passed.
    still_env = {"voices": one, "vcfType": 1, "attackMs": 1, "sustain": 1, "fAttackMs": 1, "fSustain": 1}
    moved = run(dict(still_env, vcfCutoff=300), n=0, skip=0,
                steps=[{"n": 8820}, {"n": 17640, "tone": {"vcfCutoff": 3000}}])["HL"][8820 + 4410:]
    ref3k = run(dict(still_env, vcfCutoff=3000), n=26460, skip=13230)["HL"]
    m5, r5 = line(moved, 1100) / line(moved, 220), line(ref3k, 1100) / line(ref3k, 220)
    check("a cutoff moved in the middle of a held note takes effect there and then",
          abs(m5 - r5) < 1e-3 * r5, "%.5f against %.5f" % (m5, r5))
    # Layer B's filter envelope runs on B's times: B's decay long, A's short.
    vbe = {"shape": "ramp", "amp": 0.5, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1,
           "fDecayMs": 2000, "fSustain": 0, "attackMs": 1, "sustain": 1,
           "voices": [{"note": 69, "freq": 440, "velocity": 1, "role": "xy"}]}
    both = run({"voices": one, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fDecayMs": 20,
                "fSustain": 0, "attackMs": 1, "sustain": 1}, n=17640, skip=8820, toneB=vbe)
    a_dark = line(both["L"], 1100) / line(both["L"], 220)
    b_bright = line(both["BL"], 2200) / line(both["BL"], 440)
    check("layer B's filter envelope runs on B's own times: B still open at 200 ms, A long shut",
          b_bright > 5 * a_dark, "B %.4f, A %.5f" % (b_bright, a_dark))
    gatedRun = run({"freq": 220, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fDecayMs": 150,
                    "fSustain": 0}, n=44100, skip=0, gated=True)["L"]
    ungated = run({"freq": 220, "vcfType": 1, "vcfCutoff": 300, "vcfEnv": 4, "fAttackMs": 1, "fDecayMs": 150,
                   "fSustain": 0}, n=44100, skip=0)["L"]
    g_early = line(gatedRun[220:1102], 1100) / line(gatedRun[220:1102], 220)
    u_early = line(ungated[220:1102], 1100) / line(ungated[220:1102], 220)
    check("the dyad's filter envelope opens with a key, and stays shut with nothing gating it",
          g_early > 10 * u_early, "%.4f gated, %.5f not" % (g_early, u_early))

    print("\n--- a source on it, and layer B ---")
    pushed = run({"freq": 220, "vcfType": 1, "vcfCutoff": 500}, n=8820, route={"held": 0.5})["L"]
    fixed = run({"freq": 220, "vcfType": 1, "vcfCutoff": 500 * 2 ** 1.5}, n=8820)["L"]
    check("a source on the cutoff at half depth moves it an octave and a half",
          np.abs(pushed - fixed).max() < 1e-6, "%.2e" % np.abs(pushed - fixed).max())
    vb = {"shape": "ramp", "amp": 0.5, "vcfType": 1, "vcfCutoff": 300,
          "voices": [{"note": 69, "freq": 440, "velocity": 1, "role": "xy"}]}
    lay = run({"voices": [{"note": 57, "freq": 220, "velocity": 1, "role": "xy"}], "attackMs": 1, "sustain": 1},
              n=48510, toneB=dict(vb, attackMs=1, sustain=1))
    plainB = run({"voices": [{"note": 57, "freq": 220, "velocity": 1, "role": "xy"}], "attackMs": 1, "sustain": 1},
                 n=48510, toneB=dict(vb, vcfType=0, attackMs=1, sustain=1))
    a5 = line(lay["L"], 1100) / line(lay["L"], 220)
    b5 = line(lay["BL"], 2200) / line(lay["BL"], 440)
    b5plain = line(plainB["BL"], 2200) / line(plainB["BL"], 440)
    check("layer B filters its own voice: B's top cut, A's saw untouched",
          b5 < 0.2 * b5plain and abs(a5 - 0.2) < 0.01, "B %.4f of %.4f, A %.4f" % (b5, b5plain, a5))

    print("\n--- the panel and setup codes ---")
    page = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const set = (id, v, kind) => { el[id].value = String(v); el[id].dispatchEvent(new Event(kind)); };
      // On Play's Filter figure since 18 Nov, a subtab of its own.
      setView('bench'); setBenchTab('play'); setFigSub('filter');
      // Off, since G3: the four main controls on show and greyed (disabled); since 18 Nov (Play's
      // Filter figure) the envelope's six as well, greyed and kept, where they were hidden, which moved
      // the drawing beside them. On: all of them, live.
      const envRow = () => el.vcfAtk.closest('.menu-row');
      const hidden = el.vcfCut.disabled && !el.vcfCut.closest('.menu-row').hidden && !envRow().hidden && el.vcfAtk.disabled;
      set('vcfType', 3, 'change');
      const shownOn = !el.vcfCut.disabled && !envRow().hidden && el.vcfGroup.offsetHeight > 0;
      set('vcfCut', 500, 'input'); set('vcfRes', 100, 'input'); set('vcfTrack', 50, 'input');
      set('vcfEnvAmt', -25, 'input'); set('vcfAtk', 20, 'input'); set('vcfDec', 400, 'input');
      set('vcfSus', 60, 'input'); set('vcfRel', 900, 'input');
      const g = genSettings();
      const a = [g.vcfType, Math.round(g.vcfCutoff * 100) / 100, Math.round(g.vcfQ * 1000) / 1000, g.vcfTrack, g.vcfEnv,
                 g.fAttackMs, g.fDecayMs, g.fSustain, g.fReleaseMs];
      const words = [el.vcfCutValue.textContent, el.vcfResValue.textContent, el.vcfTrackValue.textContent,
                     el.vcfEnvAmtValue.textContent];
      const code = snapshot();
      restore({}); await wait(30);
      const g0 = genSettings();
      const old = [g0.vcfType, el.vcfCut.disabled];
      restore(code); await wait(30);
      const g1 = genSettings();
      const back = [g1.vcfType, Math.round(g1.vcfCutoff * 100) / 100, Math.round(g1.vcfQ * 1000) / 1000, g1.vcfTrack,
                    g1.vcfEnv, g1.fAttackMs, g1.fDecayMs, g1.fSustain, g1.fReleaseMs, el.vcfCut.disabled];
      restore({ vcfType: 1, bVcf: 2, bVcfCut: 800 }); await wait(30);
      const split = [genSettings().vcfType, genSettings(1).vcfType, Math.round(genSettings(1).vcfCutoff)];
      // A's filter off and B's on, so the rows are right only if the switch
      // looks again: with both on they would show whether it did or not.
      restore({ vcfType: 0, bVcf: 2 }); await wait(30);
      showLayerOnPanel(1);
      const bRows = el.vcfCut.disabled;
      showLayerOnPanel(0);
      const aRows = el.vcfCut.disabled;
      restore({ vcfType: 4 }); await wait(30);
      const fallback = genSettings(1).vcfType;
      restore({}); await wait(30);
      return { hidden, shownOn, a, words, old, back, split, bRows, aRows, fallback };
    }""")
    print("    %s" % page)
    check("the filter's controls are greyed while it is off, its envelope's with them, and all live when it is on",
          page["hidden"] and page["shownOn"], "%s, %s" % (page["hidden"], page["shownOn"]))
    check("its controls reach the generator in its own units: hertz on the trace filter's law, Q 0.71 to 20",
          page["a"] == [3, 632.46, 20.0, 0.5, -2.5, 20, 400, 0.6, 900], str(page["a"]))
    check("and say so", page["words"] == ["632 Hz", "Q 20.00", "50%", "-2.5 oct"], str(page["words"]))
    check("a setup code carries it back, rows and all", page["back"] == page["a"] + [False], str(page["back"]))
    check("a code from before has it off, its controls greyed", page["old"] == [0, True], str(page["old"]))
    check("layer B filters from its own fields, and from A's where a code has none of B's",
          page["split"] == [1, 2, round(20 * 1000 ** 0.8)] and page["fallback"] == 4, "%s, %s" % (page["split"], page["fallback"]))
    # A was set off-and-on above; B is on. Switching the panel to B has to
    # show B's rows, or B's cutoff cannot be reached from the panel.
    check("switching the panel to B, filter on, makes its controls live, and back to A, filter off, greys them",
          page["bRows"] is False and page["aRows"] is True, "%s, %s" % (page["bRows"], page["aRows"]))

    def search(q):
        p.evaluate("(q) => { el.benchSearch.value = q; el.benchSearch.dispatchEvent(new Event('input')); }", q)
        return p.evaluate("""() => Array.from(el.benchResults.querySelectorAll('button'))
          .map((b) => [b.firstChild.textContent, b.querySelector('.crumb').textContent])""")
    # On and off: since G3 its main controls are on show while it is off,
    # greyed, and search finds them as it finds anything on show - which is
    # how a player who searches for key tracking finds there is a filter.
    off = search("keytrack")
    off_greyed = p.evaluate("() => el.vcfTrack.disabled")
    p.evaluate("() => { el.vcfType.value = '1'; el.vcfType.dispatchEvent(new Event('change')); }")
    found = search("keytrack")
    p.evaluate("() => { el.vcfType.value = '0'; el.vcfType.dispatchEvent(new Event('change')); }")
    check("keytrack finds the voice filter while it is on, and while it is off finds it greyed",
          ["Key track", "Voice filter"] in found and ["Key track", "Voice filter"] in off and off_greyed,
          "%s / %s / greyed %s" % (found[:2], off[:2], off_greyed))

    print("\n--- the sweep as the last note made it (23 Nov) ---")
    # The owner's report: +3.3 octaves from 2 kHz played softly stayed dark,
    # because the sweep is the Amount times the velocity and the face drew it
    # at full velocity whatever was played. The drawing and its words now
    # follow the newest note on the hand being edited, which the instrument
    # serves (Instrument::envelopeStruck); before any note they say "at full
    # velocity", and with Velocity at nought they leave velocity out, since
    # every note sweeps the whole Amount. Played through the instrument as the
    # keyboard plays it (scopeHost.midi), and read off the drawing.
    sweep = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const set = (id, v, kind) => { el[id].value = String(v); el[id].dispatchEvent(new Event(kind, { bubbles: true })); };
      setView('bench'); setBenchTab('play'); setFigSub('filter');
      restore({ vcfType: 1, vcfCut: 667, vcfEnvAmt: 33, vcfAtk: 0, vcfDec: 300, vcfSus: 0, vcfRel: 1 }); await wait(200);
      const read = () => { paintFigs(true); const r = el.vcfResp.querySelector('[data-sweep]');
        return [el.vcfSweeps.textContent, r ? Number(r.dataset.top) : null,
                Array.from(el.fenvPlot.querySelectorAll('.mseg-grid text')).map((t) => t.textContent)[0]]; };
      const before = read();
      // Until the instrument's reading has the note (a block and a reading later; longer on a loaded machine).
      const struck = async (v) => { for (let t = 0; t < 60; t++) { const s = state.source.envelopeStruck;
        if (s && Math.abs(s[0] - v / 127) < 1e-9) return; await wait(50); } };
      scopeHost.midi([0x90, 48, 64]); await struck(64); scopeHost.midi([0x80, 48, 0]); await wait(100);
      const soft = read();
      scopeHost.midi([0x90, 48, 127]); await struck(127); scopeHost.midi([0x80, 48, 0]); await wait(100);
      const hard = read();
      set('vcfVel', 0, 'input'); await wait(100);
      const all = read();
      set('vcfVel', 100, 'input');
      restore({}); await wait(100);
      return { before, soft, hard, all, cut: cutoffHz(667) };
    }""")
    print("    before a note %s; at 64 %s; at 127 %s; Velocity nought %s" % (sweep["before"], sweep["soft"], sweep["hard"], sweep["all"]))
    want64 = sweep["cut"] * 2 ** (3.3 * 64 / 127)
    check("before any note the sweep is drawn at full velocity and says so",
          sweep["before"][0] == "+3.3 oct at full velocity" and abs(sweep["before"][1] - sweep["cut"] * 2 ** 3.3) < 1,
          str(sweep["before"]))
    check("after a note at 64 the band ends where that note took the cutoff, the words and the drawing's top say it",
          sweep["soft"][0] == "+1.7 oct at velocity 64" and abs(sweep["soft"][1] - want64) < 1 and sweep["soft"][2] == "6.3k",
          "%s, want %.1f" % (sweep["soft"], want64))
    null("and the reading as it stood before the note fails that: it follows the note, not the knob",
         sweep["before"][1] != sweep["soft"][1] and sweep["before"][0] != sweep["soft"][0])
    check("a note at 127 is the whole sweep again, and at Velocity nought every note is, without a velocity named",
          sweep["hard"][0] == "+3.3 oct at velocity 127" and sweep["all"][0] == "sweeps +3.3 oct", "%s, %s" % (sweep["hard"], sweep["all"]))

    # And where half the sweep is gone, which the drawing marks (23 Nov): the
    # owner found 300 ms of decay "not very noticeable", and the decay's bend
    # has done half its octaves long before it ends. Held to the core's own
    # envelope (mseg.h through mseg_cpp), sample by sample at 48 kHz.
    import subprocess, tempfile
    exe = os.path.join(tempfile.mkdtemp(), "mseg_cpp")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(ART, "..", "core", "include"),
                    os.path.join(ART, "..", "core", "tests", "tools", "mseg_cpp.cpp"), "-o", exe], check=True)
    def core_half(dec):
        path = exe + ".txt"
        with open(path, "w") as f:
            f.write("rate 48000\ntone attackMs 0\ntone decayMs %d\ntone sustain 0\ntone releaseMs 1\nreset 0\nat 0 gate 1 1\nrun 192000\n" % dec)
        v = [float.fromhex(l.split()[0]) for l in subprocess.run([exe, "new", path], check=True, capture_output=True, text=True).stdout.split("\n") if l.strip()]
        top = max(range(len(v)), key=lambda i: v[i])
        return next(i for i in range(top, len(v)) if v[i] <= v[top] / 2) / 48.0
    halves = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      setView('bench'); setBenchTab('play'); setFigSub('filter');
      const out = [];
      for (const dec of [300, 1200]) {
        restore({ vcfType: 1, vcfCut: 667, vcfEnvAmt: 33, vcfAtk: 0, vcfDec: dec, vcfSus: 0, vcfRel: 1 }); await wait(150);
        paintFigs(true);
        const h = el.fenvPlot.querySelector('[data-half]');
        out.push(h ? Number(h.dataset.half) : null);
      }
      restore({}); await wait(50);
      return out;
    }""")
    cores = [core_half(300), core_half(1200)]
    print("    half the sweep gone, the drawing %s ms, the core %s ms" % (halves, [round(c, 2) for c in cores]))
    check("the drawing marks where half the sweep is gone where the core's envelope gets there, to a millisecond, at two decays",
          None not in halves and all(abs(a - b) < 1 for a, b in compare.pairs(halves, cores)), "%s against %s" % (halves, cores))
    null("and the short decay's mark is not the long one's: the comparison sees the decay", abs(halves[0] - cores[1]) > 50)

    # The Amount's range (29 Nov, the owner's): four octaves could not open a low cutoff
    # on the strike, so it runs ten either way. The sound's half is the core's
    # (core/tests/pieces/vcfrange.py: 200 Hz and +6.6 open to 19.4 kHz, read off the
    # render); here the face: the range, the drawn sweep and its words, what a code is
    # held to, and the knob, which turns on a square-root law either side of nought so
    # the first octave is not 9 px of a 180 px drag. Dragged with the real mouse and
    # stepped with real keys, since the law is the face's alone.
    print("\n--- the Amount, ten octaves either way ---")
    amt = p.evaluate("""async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      setView('bench'); setBenchTab('play'); setFigSub('filter');
      const top = async (a) => { restore({ vcfType: 1, vcfCut: 333, vcfEnvAmt: a, vcfAtk: 0, vcfVel: 0 }); await wait(120); paintFigs(true);
        const r = el.vcfResp.querySelector('[data-sweep]'); return [genSettings().vcfEnv, el.vcfEnvAmtValue.textContent, r ? Number(r.dataset.top) : null]; };
      const wide = await top(66), old = await top(40), most = await top(100), past = await top(140), least = await top(-100);
      const frac = [0, 10, 40, 100, -10, -100].map((v) => Math.round(knobFraction(el.vcfEnvAmt, v) * 1000) / 1000);
      return { range: [el.vcfEnvAmt.min, el.vcfEnvAmt.max], wide, old, most, past, least, frac, cut: cutoffHz(333) };
    }""")
    print("    %s" % amt)
    check("the Amount runs ten octaves either way, and a code's +6.6 reaches the filter as 6.6 and is said so",
          amt["range"] == ["-100", "100"] and amt["wide"][:2] == [6.6, "+6.6 oct"], "%s, %s" % (amt["range"], amt["wide"]))
    check("from 200 Hz the drawn sweep ends within 5 per cent of 20 kHz", abs(amt["wide"][2] - 20000) < 1000,
          "top %.0f Hz from %.1f Hz" % (amt["wide"][2], amt["cut"]))
    null("and at the old cap, +4, it ends near 3.2 kHz", abs(amt["old"][2] - amt["cut"] * 16) < 1, "top %.0f" % amt["old"][2])
    check("a code at +10 and -10 is taken whole, and one at +14 is held to the end, +10",
          amt["most"][0] == 10 and amt["least"][0] == -10 and amt["past"][0] == 10, "%s, %s, %s" % (amt["most"], amt["least"], amt["past"]))
    check("the knob's face on its law: nought at the top, the first octave a third of the half, the old four 82 per cent, the ends the ends",
          amt["frac"] == [0.5, 0.658, 0.816, 1, 0.342, 0], str(amt["frac"]))
    p.evaluate("() => { restore({ vcfType: 1, vcfCut: 333, vcfEnvAmt: 0 }); setView('bench'); setBenchTab('play'); setFigSub('filter'); }")
    p.wait_for_timeout(150)
    box = p.evaluate("() => { const r = knobFaces.get(el.vcfEnvAmt).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    def drag(px, shift=False):
        p.evaluate("() => { el.vcfEnvAmt.value = '0'; el.vcfEnvAmt.dispatchEvent(new Event('input', { bubbles: true })); }")
        p.mouse.move(box[0], box[1]); p.mouse.down()
        if shift: p.keyboard.down("Shift")
        for k in range(1, 11): p.mouse.move(box[0], box[1] - px * k / 10)
        if shift: p.keyboard.up("Shift")
        p.mouse.up()
        return int(p.evaluate("() => Number(el.vcfEnvAmt.value)"))
    d28, d9, s60 = drag(28), drag(9), drag(60, True)
    p.evaluate("() => { el.vcfEnvAmt.value = '0'; el.vcfEnvAmt.dispatchEvent(new Event('input', { bubbles: true })); el.vcfEnvAmt.focus(); }")
    keys = []
    for k in ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowDown"]:
        p.keyboard.press(k); keys.append(int(p.evaluate("() => Number(el.vcfEnvAmt.value)")))
    print("    dragged 28 px %d, 9 px %d, 60 px with Shift %d; the arrows %s" % (d28, d9, s60, keys))
    # Along the law, 28 px is (28/180 * 2)^2 of the half, 0.97 of an octave; 9 px a tenth; with Shift 60 px two tenths.
    check("dragged 28 px up from nought the Amount is an octave, 9 px a tenth, and with Shift 60 px two tenths",
          9 <= d28 <= 11 and 1 <= d9 <= 2 and s60 == 2, "%d, %d, %d" % (d28, d9, s60))
    null("straight across the range, 28 px would be 31 tenths: the drag reads the law", abs(d28 - 31) > 5, str(d28))
    check("the arrows step a tenth of an octave near nought, either way", keys == [1, 2, 1, 0, -1], str(keys))
    p.evaluate("() => restore({})")

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("every note has a filter of its own, and it is the cookbook's")
