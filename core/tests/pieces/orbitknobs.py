"""Orbit's two knobs and its clicks (1 Dec, the owner's, after trying it on
testing: "it produces a lot of cracking and audio blips", it was silent on a
sine at every setting maxed, and "this type of effect, where sometimes it does
absolutely nothing in certain settings, needs to be set up with far fewer
controls ... that can then be turned, and every step has a slight change").
What would go wrong, and what is checked for it, each with its null:

- Clicks. A released voice was erased with its ring still sounding, about two
  a note; a voice faded out by the governor or past the tail cap was skipped
  for the rest of its block before its ring was handed on; in Mono and Dyad
  the one ring retuned to a new note in one sample; and the ring's gain, up to
  twelve times unity, drove the limiter, whose gain moving on a low ring
  clicked. Held: Orbit at Ring 100 and Colour 0, 50 and 100 clicks no more
  than the dry sound (nought, every case) on a sine in Poly, Mono and Dyad,
  the pad, the felt piano, the crossed hands and a sine let go over three
  seconds, each over passages of sixteenths at 120 and 240 bpm, detached,
  legato and overlapping, lines, one key, leaps and chords - measured as
  pieces/clicks.py measures, after the limiter, as heard. A raw saw is not a
  fixture: it clicks dry on every passage, its own edges, so "no more than
  the dry" reads nothing about Orbit there (the pad is a filtered saw). The
  nulls: each fix taken out of a copy of the core, on a passage it is for,
  clicks again.
- A dead stretch on either knob. Every 5 per cent of Ring, at Colour 0, 50
  and 100, changes a chord struck, held, let go and rung out by at least
  -50 dB of the dry; every 5 per cent of Colour, at Ring 10, 50 and 100,
  changes it by at least -40 dB of the ring itself (the wet less the dry,
  since at Ring 10 the whole ring is faint) - on a sine, a saw, the pad and
  the felt piano. The nulls: a core whose Ring stops at 80 and one whose
  Colour stops at 50, each a dead stretch, read nothing there.
- Ring not lengthening the ring: the tail after a note falls 60 dB in the
  Decay Ring asks (0.49, 1.4 and 4 s at Ring 40, 70 and 100), within 2 per
  cent; the null, the Decay held at 4 s, which no dead-stretch check sees
  since the Amount still moves.
- Ring at nought not the dry: Orbit chosen at Ring nought, at any Colour, is
  the plain sound to the bit, heard pair and lanes; the null, Ring 1, is not.
- Loudness: the trim keeps the phrase within 6 dB of the dry at Colour's ends
  and middle and Ring 50 and 100 (+3.3 to -4.6 measured); the null, the trim
  taken out, is 7 dB or more over on at least one.
- A knob turned over a held chord stepping a ring: Ring and Colour turned in
  tenths, up and down, click no more than the dry on a sine, a filtered saw
  and the pad; the null, the weights stepped rather than glided, clicks.
- The governor: a chord let go leaves its rings ringing, counted as voices'
  Orbit until they go; the null, Orbit off, leaves none.
"""
import hashlib, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from pieces.clicks import broken, clicks, grid, passage
from pieces.headroom import bank, code
from pieces.kit import BUILD

RATE = 48000
CHORD = [57, 61, 64]


def _render(exe, setup, version, events, end, what="heard"):
    tag = hashlib.sha1(json.dumps([exe, setup, events, end, what], sort_keys=True).encode()).hexdigest()[:16]
    out, script = (os.path.join(BUILD, "orbitknobs-%s-%d.%s" % (tag, os.getpid(), x)) for x in ("f32", "txt"))
    lines = [["make", RATE, code(setup, version)], ["record", what, out]]
    for t, m in events: lines += [["to", t], ["midi", *m]]
    lines += [["to", end], ["record", what]]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(float)
    for p in (out, script): os.remove(p)
    return x


def phrase():
    """A chord struck, held, let go; a note struck alone and let go; its ring heard out."""
    ev = [(0.1, [0x90, n, 100]) for n in CHORD] + [(1.6, [0x80, n, 0]) for n in CHORD]
    return ev + [(2.2, [0x90, 52, 100]), (2.7, [0x80, 52, 0])], 4.5


def db(a, b):
    return 10 * np.log10(max(np.mean(a ** 2), 1e-30) / max(np.mean(b ** 2), 1e-30))


def orbit(ring, colour):
    return {"planeType": "orbit", "orbitRing": ring, "orbitColour": colour}


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    sounds, version = bank()
    S = dict(sounds)
    sine = dict(S["the base (Plain sine)"], midiMode="poly", pictureAmount=0)
    pool = ThreadPoolExecutor(max(1, min(8, os.cpu_count() or 1)))

    # --- Ring at nought is the dry to the bit ---
    def whole(setup):
        ev, end = phrase()
        return hashlib.sha1(_render(exe, setup, version, ev, end, "heard").tobytes()
                            + _render(exe, setup, version, ev, end, "lanes").tobytes()).hexdigest()
    plain = whole(sine)
    noughts = [whole(dict(sine, **orbit(0, c))) for c in (0, 50, 100)]
    check("Orbit at Ring nought is the dry sound to the bit, heard and drawn, at Colour 0, 50 and 100",
          all(h == plain for h in noughts))
    null("and at Ring 1 it is not", whole(dict(sine, **orbit(1, 50))) != plain)

    # --- no dead stretch on either knob ---
    four = {"sine": sine, "saw": dict(sine, shape="ramp"), "pad": dict(S["Slow pad"], pictureAmount=0),
            "felt piano": dict(S["Felt piano"], pictureAmount=0)}

    def series(exe_, setup, knob, other):
        ev, end = phrase()
        dry = _render(exe_, setup, version, ev, end, "prelimit")
        xs = list(pool.map(lambda v: _render(exe_, dict(setup, **orbit(v if knob == "ring" else other, v if knob == "colour" else other)),
                                              version, ev, end, "prelimit"), range(0, 101, 5)))
        # Ring's steps against the dry; Colour's against the ring itself (the wet less the dry).
        return [(5 * i, db(xs[i] - xs[i - 1], dry) if knob == "ring" else db(xs[i] - xs[i - 1], xs[i] - dry))
                for i in range(1, len(xs))]
    worst_ring, worst_colour = (0, None), (0, None)
    for name, setup in four.items():
        for c in (0, 50, 100):
            low = min(series(exe, setup, "ring", c), key=lambda r: r[1])
            if worst_ring[1] is None or low[1] < worst_ring[1]: worst_ring = ("%s, Colour %d, Ring %d" % (name, c, low[0]), low[1])
        for r in (10, 50, 100):
            low = min(series(exe, setup, "colour", r), key=lambda x: x[1])
            if worst_colour[1] is None or low[1] < worst_colour[1]: worst_colour = ("%s, Ring %d, Colour %d" % (name, r, low[0]), low[1])
    check("every 5 per cent of Ring changes a sine, a saw, the pad and the felt piano, at Colour 0, 50 and 100: "
          "the least step %.1f dB of the dry (%s)" % (worst_ring[1], worst_ring[0]), worst_ring[1] > -50)
    check("every 5 per cent of Colour changes them, at Ring 10, 50 and 100: the least step %.1f dB of the ring (%s)"
          % (worst_colour[1], worst_colour[0]), worst_colour[1] > -40)
    # The nulls: a dead stretch put in on purpose, the knob held where it was past a point.
    stuck_ring = broken(kit, "orbit-ring-stuck", [("orbit.h", "  const double r = std::isfinite(ring) ? std::fmax(0.0, std::fmin(1.0, ring)) : 0;",
                                                    "  const double r = std::isfinite(ring) ? std::fmax(0.0, std::fmin(0.8, ring)) : 0;")])
    stuck_colour = broken(kit, "orbit-colour-stuck", [("orbit.h", "  const double c = std::isfinite(colour) ? std::fmax(0.0, std::fmin(1.0, colour)) : 0.5;",
                                                        "  const double c = std::isfinite(colour) ? std::fmax(0.0, std::fmin(0.5, colour)) : 0.5;")])
    sr = min(r[1] for r in series(stuck_ring, sine, "ring", 50))
    sc = min(r[1] for r in series(stuck_colour, sine, "colour", 50))
    null("Ring held past 80 reads its dead stretch (%.0f dB), and Colour held past 50 its own (%.0f dB)" % (sr, sc),
         sr < -50 and sc < -40)

    # --- Ring is how long, too: the tail after a note falls 60 dB in the Decay Ring asks ---
    def decays(exe_):
        short = dict(sine, rel=5)
        out = []
        for ring in (40, 70, 100):
            x = _render(exe_, dict(short, **orbit(ring, 50)), version, [(0.1, [0x90, 57, 100]), (1.1, [0x80, 57, 0])], 2.0, "prelimit")
            f = 480
            e = np.sqrt((x[:len(x) // f * f] ** 2).sum(1).reshape(-1, f).mean(1))
            t = np.arange(len(e)) * f / RATE
            sel = (t > 1.15) & (t < 1.45)  # the ring alone: the note's 5 ms release is over
            slope = np.polyfit(t[sel], 20 * np.log10(e[sel] + 1e-12), 1)[0]
            out.append((ring, -60000 / slope, 120 * (4000 / 120) ** (ring / 100)))
        return out
    dk = decays(exe)
    check("the ring after a note falls 60 dB in the Decay Ring asks, 0.49, 1.4 and 4 s at Ring 40, 70 and 100, within 2 per cent: %s"
          % [(r, round(m)) for r, m, _ in dk], all(abs(m / want - 1) < 0.02 for _, m, want in dk))
    fixed = broken(kit, "orbit-decay-fixed", [("orbit.h", "  s.decayMs = kOrbitDecayLow * std::pow(kOrbitDecayTop / kOrbitDecayLow, r);",
                                                "  s.decayMs = kOrbitDecayTop + 0 * r;")])
    df = decays(fixed)
    null("with the Decay held at 4 s the same reading sees it: %s" % [(r, round(m)) for r, m, _ in df],
         not all(abs(m / want - 1) < 0.02 for _, m, want in df))

    # --- loudness ---
    def loudness(exe_):
        ev, end = phrase()
        out = []
        for name, setup in four.items():
            dry = _render(exe_, setup, version, ev, end, "prelimit")
            for c in (0, 50, 100):
                for r in (50, 100):
                    out.append((db(_render(exe_, dict(setup, **orbit(r, c)), version, ev, end, "prelimit"), dry), name, c, r))
        return out
    lv = loudness(exe)
    check("the trim keeps the phrase near the dry's loudness: %+.1f to %+.1f dB over four sounds, Colour 0, 50 and 100, Ring 50 and 100"
          % (min(lv)[0], max(lv)[0]), all(abs(v[0]) < 6 for v in lv), str([(round(v[0], 1),) + v[1:] for v in lv if abs(v[0]) >= 6]))
    untrimmed = broken(kit, "orbit-untrimmed", [("orbit.h", "inline constexpr double kOrbitTrim = 0.7;", "inline constexpr double kOrbitTrim = 0;")])
    lu = loudness(untrimmed)
    null("without it the ring makes it louder: up to %+.1f dB" % max(lu)[0], max(lu)[0] > 7)

    # --- clicks ---
    cases = {"a sine in Poly": sine, "a sine in Mono": dict(sine, midiMode="mono"), "a sine in Dyad": dict(sine, midiMode="dyad"),
             "the pad": S["Slow pad"], "the felt piano": S["Felt piano"], "the crossed hands": S["Crossed hands"],
             "a sine let go over 3 s": dict(sine, rel=3000)}
    runs = grid([120, 240], [0.5, 1.0, 1.8], ["line", "same", "leaps", "chords"])

    def count(exe_, setup, runs_):
        def one(r):
            ev, end = passage(*r)
            return len(clicks(_render(exe_, setup, version, ev, end), RATE))
        return sum(pool.map(one, runs_))
    for name, setup in cases.items():
        dry = count(exe, setup, runs)
        wet = {c: count(exe, dict(setup, **orbit(100, c)), runs) for c in (0, 50, 100)}
        check("%s, %d passages: Orbit at Ring 100 clicks no more than the dry (%d) at Colour 0, 50 and 100: %s"
              % (name, len(runs), dry, wet), all(v <= dry for v in wet.values()))
    # Each fix taken out, on a passage it is for: the clicks come back.
    unfix = {
        "ring tails": ([("generator.h", "            orbitTails_[l].keep(voice.orbit, voice.orbitHz, voice.born, ctx_.cutSamples);", "            {}")],
                       dict(sine, rel=300), grid([120], [0.5], ["line"])),
        "hand-over at a cut": ([("voices.h", "      if (orbitLoudest(voice.orbit) >= 1e-5) c.orbitTails->keep(voice.orbit, voice.orbitHz, voice.born, c.cutSamples);",
                                 "      {}")], dict(sine, rel=1500), grid([120], [0.5], ["line"])),
        "pitch's glide": ([("orbit.h", "inline double orbitHzGlide(double rate) { return 1 - std::exp(-1 / std::fmax(1.0, 0.003 * rate)); }",
                            "inline double orbitHzGlide(double) { return 1; }")], dict(sine, midiMode="dyad"), grid([120], [1.8], ["leaps"])),
        # The trim at Colour 0, where the fundamental rings most: the limiter's gain moving on a low ring, which
    # only the crossed hands' low notes show (17 over the 24 passages untrimmed, and none of the others).
    "trim": ([("orbit.h", "inline constexpr double kOrbitTrim = 0.7;", "inline constexpr double kOrbitTrim = 0;")],
                 S["Crossed hands"], runs, 0),
    }
    for name, (edits, setup, runs_, *colour) in unfix.items():
        wet = dict(setup, **orbit(100, colour[0] if colour else 50))
        exe_ = broken(kit, "orbit-" + name.replace(" ", "-").replace("'", ""), edits)
        n, fixed = count(exe_, wet, runs_), count(exe, wet, runs_)
        null("without the %s, its passage clicks (%d), and with it not (%d)" % (name, n, fixed), n > 0 and fixed == 0)

    # --- a knob turned over a held chord: every derived setting glides, so no step reaches a ring ---
    def turned(exe_, setup, knob):
        vals = list(range(0, 101, 10)) + list(range(100, -1, -10))
        out, script = (os.path.join(BUILD, "orbitknobs-turn-%d-%s.%s" % (os.getpid(), knob, x)) for x in ("f32", "txt"))
        lines = [["make", RATE, code(setup, version)], ["record", "heard", out], ["to", 0.1]] + [["midi", 0x90, n, 100] for n in CHORD]
        # The knob by its control, the first Plane's since the free rack's R2 ("pl1-orbitColour"); `knob` is the setup's field.
        for i, v in enumerate(vals): lines += [["to", 0.8 + 0.05 * i], ["slider", "pl1-" + knob, str(v)]]
        lines += [["to", 0.8 + 0.05 * len(vals) + 0.5], ["record", "heard"]]
        with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        subprocess.run([exe_, script], check=True, capture_output=True)
        x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(float)
        for p in (out, script): os.remove(p)
        return len(clicks(x, RATE))
    swept = {}
    for name in ("sine", "saw", "pad"):
        base = four[name] if name != "saw" else dict(four["saw"], vcfType=1, vcfCut=700)
        for knob, other in (("orbitColour", {"orbitRing": 100}), ("orbitRing", {"orbitColour": 50})):
            swept[(name, knob)] = turned(exe, dict(base, planeType="orbit", **other, **{knob: 0}), knob)
    check("Ring and Colour each turned in tenths, up and down, over a held chord: no clicks on a sine, a filtered saw or the pad: %s"
          % sorted(set(swept.values())), all(v == 0 for v in swept.values()), str(swept))
    unglided = broken(kit, "orbit-unglided", [("orbit.h", "    for (std::size_t m = 0; m < st.w.size(); m++) st.w[m] += (s.w[m] - st.w[m]) * s.glide;",
                                                "    st.w = s.w;")])
    n = turned(unglided, dict(four["sine"], planeType="orbit", orbitRing=100, orbitColour=0), "orbitColour")
    null("with the weights stepped rather than glided, Colour turned clicks: %d" % n, n > 0)

    # --- the governor counts the rings let go ---
    def units(setup):
        lines = [["make", RATE, code(dict(sine, **setup), version)], ["to", 0.05]] + [["midi", 0x90, n, 100] for n in CHORD]
        lines += [["to", 0.5]] + [["midi", 0x80, n, 0] for n in CHORD] + [["to", 1.2], ["read", "budget"]]
        return float(kit.render(lines)[-1]["budget"][0])
    let_go, off = units(orbit(100, 50)), units({})
    check("a chord let go under Orbit leaves its three rings counted, a bank's 40 each: %.1f units over the dry's" % (let_go - off),
          abs(let_go - off - 3 * 40) < 1e-9)
    null("with Orbit off nothing is left counted: %.1f" % (units(orbit(0, 50)) - off), units(orbit(0, 50)) == off)
    pool.shutdown()
