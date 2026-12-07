"""Round 6's clips, measures and costs (7 Dec): small corrections, and clips to find "slightly off".

    python3 web/docs/listening/lead-over-bed/piano6/study6.py      # audio/, results6.json (the measures with them)
    python3 web/docs/listening/lead-over-bed/piano6/page6.py       # index.html

Matched as before (BS.1770's K weighting, ungated): keys, the top and single notes at -29 LUFS, phrase clips at
-23 with their mono folds, over the bed the bed at -27 and the lead at -24. Every diagnostic set is matched as a
set: each of its clips to the same loudness. Measures, each with its null, are round 4's and 5's (measures4.py,
measures5.py), imported with their nulls; the clicks are core/tests/pieces/clicks.py's.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano5")); sys.path.insert(0, os.path.join(LOB, "piano4"))
import common6 as C6
import measures4 as M4
import measures5 as M5
C = C6.C
BEST = "r6+k1+p"
VARIANTS = [
    ("r6", "Round 5's best", "The base, exactly as built: what you heard as the strongest yet."),
    ("r6+k1", "k1. Knock 2 dB quieter", "The hammer's knock 2 dB under t1's level."),
    ("r6+k2", "k2. Knock 4 dB quieter", "The hammer's knock 4 dB under t1's level."),
    ("r6+p", "p. The top's partials die faster", "From C5 up each upper partial falls against its fundamental at Bensa et al.'s ratios (at C7 about 1.5, 2.5 and 3.8 times)."),
    ("r6+b", "b. The bass's fundamentals", "The strings' own path high-passed at 60 Hz rather than 90, and the board's modes under 70 Hz turned down: towards Fletcher's A0 to G2."),
    (BEST, "Round 6's best", "k1 and p."),
]
def slug(m): return m.replace("+", "-")
def hz(k): return 440 * 2 ** ((k - 69) / 12)

def keys_demo():
    ns, t = [], 0.0
    for k in (36, 60, 84):
        for v in (40, 80, 120): ns.append((t, 1.4, k, v)); t += 1.7
    return ns

def top_demo():
    ns, t = [], 0.0
    for k in (72, 76, 79, 84, 88, 91, 96, 91, 88, 84): ns.append((t, 0.35, k, 80)); t += 0.3
    t += 0.4
    for i, k in enumerate((84, 88, 91)): ns.append((t + 0.01 * i, 1.6, k, 90))
    t += 2.0
    for v in (40, 80, 120): ns.append((t, 1.2, 84, v)); t += 1.5
    return ns, t + 0.5

def write(name, y):
    old = C.AUDIO; C.AUDIO = C6.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y), lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)

def fold(x): m = (x[:, 0] + x[:, 1]) / 2; return np.stack([m, m], 1)

def clicks_of(x, notes):
    x = C.match(x, -23)
    ev = [(t, (0x90, k, v)) for t, d, k, v in notes] + [(t + d, (0x80, k, 0)) for t, d, k, v in notes]
    return {"every": len(M4.clicks(x, C6.FS)), "fast_broadband": len(M4.clicks(x, C6.FS, events=ev))}

# ---- the diagnostics, all from the base ----
def gate(n, start, attack=True, keep=0.08, fade=0.01):
    """A gain over n samples: the note's first `keep` s (attack) or all after it (sustain), with a raised-cosine
    crossfade of `fade` s at the join, so the gate itself adds no step (the click count checks it)."""
    t = np.arange(n) / C6.FS - start
    g = np.clip((keep + fade - t) / fade, 0, 1); g = 0.5 - 0.5 * np.cos(np.pi * g)
    return g if attack else 1 - g

def gated(notes, secs, attack):
    """The phrase with every note rendered alone (the board and the halo are shared and linear, the side's bound
    is not: a note alone is bounded by itself, a small difference said on the page), gated, and summed."""
    total = np.zeros((int(secs * C6.FS), 2))
    for t, d, k, v in notes:
        x = C6.piano6("base", [(0.0, d, k, v)], min(secs - t, d + 3.0))
        a = int(t * C6.FS); n = min(len(x), len(total) - a)
        total[a:a + n] += x[:n] * gate(n, 0.0, attack)[:, None]
    return total

def diagnostics(res):
    ph = C.phrase(); out = res["diag"] = {}
    sets = {}
    sets["slices"] = [("diag-bass", "The phrase's bass notes alone", "C2, D2, G2 and A2: listen for the low end's weight and its decay.",
                       C6.piano6("base", [n for n in ph if n[2] < 48])),
                      ("diag-middle", "Its middle alone", "Everything from C3 to B4: the chords' body, where most of a piano's sound is.",
                       C6.piano6("base", [n for n in ph if 48 <= n[2] < 72])),
                      ("diag-top", "Its top alone", "C5 and up, the line over the chords: the attack and how each note ends.",
                       C6.piano6("base", [n for n in ph if n[2] >= 72]))]
    att, sus = gated(ph, C.PHRASE_S, True), gated(ph, C.PHRASE_S, False)
    sets["gates"] = [("diag-attack", "Every note's first 80 ms", "The strikes alone: the hammer, the knock and the first bloom of the board.", att),
                     ("diag-sustain", "Every note after its first 80 ms", "The same notes without their strikes: the ring, the beating and the ends.", sus)]
    sets["parts"] = [("diag-dry", "The strings alone", "The strings' own sound at the bridge, through the bass's high pass: no board, knock or halo.",
                      C6.piano6("base+solo=dry", ph)),
                     ("diag-board", "The board alone, with its knock", "The 256 board modes (mid and side) driven by the strings and the hammer's blow, and the frame and keybed.",
                      C6.piano6("base+solo=board", ph)),
                     ("diag-halo", "The halo alone", "The undamped treble strings, G#6 to C8, ringing from the board, less any note being played.",
                      C6.piano6("base+solo=halo", ph))]
    sets["long"] = [("diag-long-%d" % k, "%s held 5 s" % name, "Struck at 80 and held: the whole decay, the beating of its strings and the aftersound.",
                     C6.piano6("base", [(0.0, 5.0, k, 80)], 6.0)) for k, name in ((36, "C2"), (60, "C4"), (84, "C6"))]
    chord = (60, 64, 67, 72)
    sets["chord"] = [("diag-held", "A chord held 4 s", "C4, E4, G4 and C5 struck once at 80 and held: how the notes blend as they ring.",
                      C6.piano6("base", [(0.01 * i, 4.0, k, 80) for i, k in enumerate(chord)], 5.0)),
                     ("diag-restruck", "The same chord struck four times", "Struck at 0, 1, 2 and 3 s, each let go as the next comes: how the strikes stack.",
                      C6.piano6("base", [(s + 0.01 * i, 0.95, k, 80) for s in (0.0, 1.0, 2.0, 3.0) for i, k in enumerate(chord)], 5.0))]
    # The slices and the gates at -26: the top alone and the strikes alone are sparse and peaked over full scale at -23.
    target = {"slices": -26, "gates": -26, "parts": -23, "long": -29, "chord": -26}
    # Each set at its target, or lower if a clip of it would peak over -1 dBFS there (a short top note decays
    # so fast that 5 s of it at -29 LUFS peaks at +2.5 dB): one loudness for the whole set either way.
    for name, items in sets.items():
        room = min(C.lufs(x) - C.peak_db(x) - 1.0 for _, _, _, x in items)
        level = min(target[name], room)
        out[name] = [clip(cid, C.match(x, level), label, name, what=what) for cid, label, what, x in items]
    res["gate_clicks"] = {"attack": clicks_of(att, ph), "sustain": clicks_of(sus, ph)}

# ---- the measures ----
def bensa_ratio(k, n):
    f0 = hz(k); L = 0.62 * 2 ** (-(k - 60) * 0.88 / 12); b1 = 4.4e-3 * f0 - 0.04; b2 = 1.0e-6 * f0 + 1.1e-5
    s = lambda m: b1 + b2 * (m * math.pi / L) ** 2
    return s(n) / s(1)

def measures(res):
    m = res["measures"] = {"top": {}, "bass": {}, "clicks": {}, "stereo": {}}
    for v in ("r6", "r6+k1", "r6+k2", "r6+p", BEST):
        row = {}
        for k in (84, 90, 96, 102, 108):
            y = M4.mono(C6.any_piano(v, [(0.0, 1.5, k, C6.velocity_of(4.0))], 1.5))
            r1, rs = M4.top_rates(y, M4.hz(k), M4.top_B(k))
            row[str(k)] = {"fund_db_per_s": r1, "ratios": rs, "bensa": [bensa_ratio(k, n) for n in (2, 3, 4)],
                           "below_f0_db": M4.below_f0(y, M4.hz(k)), "centroid_path_hz": M4.centroid_path(y),
                           "residual_db": M5.residual(y, M4.hz(k), M4.top_B(k))}
        m["top"][v] = row
    for v in ("r6", "r6+b"):
        m["bass"][v] = {str(k): M4.l1_less_max(M4.mono(C6.any_piano(v, [(0.0, 3.0, k, C6.velocity_of(2.2))], 3.0)), M4.hz(k), M4.bass_B(k))
                        for k in (21, 28, 33, 40, 45, 48)}
    a, b = M4.mono(C6.any_piano("r6", [(0, 2, 60, 80)], 2)), M4.mono(C6.any_piano("r6+b", [(0, 2, 60, 80)], 2))
    m["bass"]["c4_change_db"] = 10 * math.log10(np.sum((a - b) ** 2) / np.sum(a ** 2))
    top, top_s = top_demo()
    for v, _, _ in VARIANTS:
        m["clicks"][v] = {"phrase": clicks_of(C6.any_piano(v, C.phrase()), C.phrase()), "top": clicks_of(C6.any_piano(v, top, top_s), top)}
    for v in ("r6", BEST):
        x = C6.any_piano(v, C.phrase()); m["stereo"][v] = {"side_ratio": M5.side_ratio(x), "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}

def cost():
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C6.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C6.build()
    run = lambda mm: min(json.loads(subprocess.run([exe, "cost", mm, str(C6.FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(5))
    base = run("base"); return {"base_per_voice": base / 160, "best_over_base": (run(BEST.replace("r6", "base")) - base) / 10}

def main():
    ph = C.phrase(); res = {"clips": {}}
    top, top_s = top_demo()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["keys-" + s] = clip("keys-" + s, C.match(C6.any_piano(model, keys_demo(), 15.8), -29), label, "keys", what=what)
        res["clips"]["top-" + s] = clip("top-" + s, C.match(C6.any_piano(model, top, top_s), -29), label, "top", what=what)
        x = C6.any_piano(model, ph)
        res["clips"]["alone-" + s] = clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        res["clips"]["mono-" + s] = clip("mono-" + s, C.match(fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
    bed = C.match(C.render(dict(C.BASE, **C.BED), ph), -27)
    res["clips"]["bed"] = clip("bed", bed, "Your bed alone", "bed", what="Your setup code as sent, through the core.")
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["over-" + s] = clip("over-" + s, bed + C.match(C6.any_piano(model, ph), -24), label + " over the bed", "over", what=what)
    diagnostics(res); print("diagnostics", res["gate_clicks"], flush=True)
    measures(res); print("measures", json.dumps(res["measures"]["clicks"]), flush=True)
    res["cost"] = cost(); print(res["cost"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results6.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
