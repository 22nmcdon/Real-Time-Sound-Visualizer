"""Round 7's clips, measures and costs (7 Dec): the bass.

    python3 web/docs/listening/lead-over-bed/piano7/study7.py     # audio/, results7.json
    python3 web/docs/listening/lead-over-bed/piano7/page7.py      # index.html

Matched as before (BS.1770's K weighting, ungated): the low notes and the octaves at -29 LUFS, the left hand and
the phrase at -23 with mono folds. Every measure is held to a known-wrong input (bass7.py's nulls, and rounds 4
and 5's, imported with theirs); the clicks are core/tests/pieces/clicks.py's.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano5")); sys.path.insert(0, os.path.join(LOB, "piano4"))
import common7 as C7
import bass7 as B7
import measures4 as M4
import measures5 as M5
C = C7.C
FS = C7.FS
BEST = "r7+phantom+duplex+refl+vrange+d+i"
VARIANTS = [
    ("r7", "Base", "Round 6's p, the same strings struck again, and the knock at its first level tapered above middle C."),
    ("r7+notaper", "1. No taper", "The knock at its first level on every key: the base less its taper, to hear what the taper does."),
    ("r7+i", "i. The bass's inharmonicity", "From the diagnostic: the bass's B as published for a concert grand, its dispersion fitted over 20 partials, not 6."),
    ("r7+d", "d. The bass's partials ring on", "From the diagnostic: the bass's upper partials lose as Bensa et al.'s strings do, not twice to three times faster."),
    ("r7+phantom", "3. Phantom partials", "The bass's longitudinal partials, at sums of its own: quadratic in the string's motion, so mostly when struck hard."),
    ("r7+duplex", "4. Duplex and aliquot", "The strings' undamped lengths behind the bridges, ringing faintly from the board."),
    ("r7+regions", "2. Board regions", "Each key drives the board at its own place along its bridge, bass bridge or long bridge."),
    ("r7+refl", "5. Lid, rim and floor", "The instrument's own early reflections, 1.6 to 4.7 ms, before any room."),
    ("r7+vrange", "6. Touch's full range", "Hammer speeds from 0.25 to 7 m/s, where the base runs 0.5 to 6."),
    ("r7+noise", "7. Key and action noise (optional)", "The key bottoming and the damper's return at a quarter of round 2's level, timed by touch: a study for an editor toggle, not a base change."),
    (BEST, "Round 7's best", "i, d, phantom partials, duplex, lid, rim and floor, and touch's full range. Not the board regions (the page says why)."),
]
def slug(m): return m.replace("+", "-")

def lows():
    ns, t = [], 0.0
    for k in (21, 24, 28, 36, 43, 48): ns.append((t, 1.4, k, 80)); t += 1.7
    return ns, t + 0.6
def octaves():
    return [(0.0, 2.2, 24, 25), (0.005, 2.2, 36, 25), (2.6, 2.2, 24, 115), (2.605, 2.2, 36, 115)], 5.4
def left_hand():
    """C2 G2 C3 E3 G3 E3 C3 G2 in eighths at 100 bpm over C, A minor, F and G, the pedal changed with each chord."""
    roots = [(36, [36, 43, 48, 52, 55, 52, 48, 43]), (33, [33, 40, 45, 48, 52, 48, 45, 40]),
             (29, [29, 36, 41, 45, 48, 45, 41, 36]), (31, [31, 38, 43, 47, 50, 47, 43, 38])]
    ns, ped, t, step = [], [], 0.0, 0.3
    for _, pat in roots:
        ped += [(t + 0.05, 1)]
        for i, k in enumerate(pat): ns.append((t + i * step, step * 0.9, k, 70 if i else 82))
        t += len(pat) * step; ped += [(t - 0.02, 0)]
    return ns, ped, t + 1.5

def write(name, y):
    old = C.AUDIO; C.AUDIO = C7.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name
def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y), lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)
def fold(x): m = (x[:, 0] + x[:, 1]) / 2; return np.stack([m, m], 1)
def safe(x, target):
    return C.match(x, min(target, C.lufs(x) - C.peak_db(x) - 1.0))
def clicks_of(x, notes):
    x = C.match(x, -23)
    ev = [(t, (0x90, k, v)) for t, d, k, v in notes] + [(t + d, (0x80, k, 0)) for t, d, k, v in notes]
    return {"every": len(M4.clicks(x, FS)), "fast_broadband": len(M4.clicks(x, FS, events=ev))}

def touch(model):
    """The centroid of the first 300 ms against the hammer's speed, at C1, C2 and C4 (vrange's map reaches 0.25 and 7)."""
    out = {}
    speeds = (0.25, 0.5, 1.0, 2.0, 4.0, 7.0)
    for k in (24, 36, 60):
        row = []
        for s in speeds:
            v = round(127 * math.log(s / 0.25) / math.log(28)) if "vrange" in model else round(127 * math.log(max(0.5, min(6, s)) / 0.5) / math.log(12))
            v = max(1, min(127, v)); y = C7.any_piano(model, [(0.0, 1.0, k, v)], 1.0).sum(1)
            row.append({"speed": s, "velocity": v, "centroid_hz": M4.centroid(y), "peak_db": M4.peak_db(y)})
        out[str(k)] = row
    return out

def main():
    res = {"clips": {}, "measures": {}}
    ph = C.phrase(); lo, lo_s = lows(); oc, oc_s = octaves(); lh, lh_ped, lh_s = left_hand()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["lows-" + s] = clip("lows-" + s, safe(C7.any_piano(model, lo, lo_s), -29), label, "lows", what=what)
        res["clips"]["oct-" + s] = clip("oct-" + s, safe(C7.any_piano(model, oc, oc_s), -29), label, "oct", what=what)
        x = C7.any_piano(model, lh, lh_s, lh_ped)
        res["clips"]["lh-" + s] = clip("lh-" + s, safe(x, -23), label, "lh", what=what)
        x = C7.any_piano(model, ph)
        res["clips"]["alone-" + s] = clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        res["clips"]["mono-" + s] = clip("mono-" + s, C.match(fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
    m = res["measures"]
    m["bass"] = {model: B7.diagnose(model) for model, _, _ in VARIANTS if model != "r7+notaper" and model != "r7+noise"}
    print("bass done", flush=True)
    m["knock"] = {}
    for model in ("r7", "r7+notaper"):
        row = {}
        for k in (60, 72, 84, 96):
            y = M4.mono(C7.any_piano(model, [(0.0, 1.5, k, C7.velocity_of(4.0))], 1.5))
            row[str(k)] = {"below_f0_db": M4.below_f0(y, M4.hz(k)), "centroid_path_hz": M4.centroid_path(y)}
        m["knock"][model] = row
    m["touch"] = {model: touch(model) for model in ("r7", "r7+vrange")}
    m["stereo"] = {}
    for model in ("r7", "r7+refl", "r7+regions", BEST):
        x = C7.any_piano(model, ph); sr = M5.side_ratio(x)
        m["stereo"][model] = {"worst_side_db_250_5k": max(v for k, v in sr.items() if 250 <= float(k) <= 5040), "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    m["clicks"] = {}
    for model, _, _ in VARIANTS:
        m["clicks"][model] = {"phrase": clicks_of(C7.any_piano(model, ph), ph), "lows": clicks_of(C7.any_piano(model, lo, lo_s), lo)}
    print("clicks", json.dumps(m["clicks"]), flush=True)
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C7.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C7.build()
    run = lambda mm: min(json.loads(subprocess.run([exe, "cost", mm, str(FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(3))
    base = run("base"); m["cost"] = {"base_per_voice": base / 160}
    for model, _, _ in VARIANTS[1:]:
        mm = model.replace("r7", "base"); m["cost"][model] = (run(mm) - base) / 10
    print(m["cost"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results7.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
