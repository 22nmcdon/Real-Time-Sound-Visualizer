"""Round 4's clips and costs (7 Dec).

    python3 web/docs/listening/lead-over-bed/piano4/fit_trim.py     # trim_table.h (the per-key level trim)
    python3 web/docs/listening/lead-over-bed/piano4/measures4.py    # measures4.json
    python3 web/docs/listening/lead-over-bed/piano4/study4.py       # audio/, results4.json
    python3 web/docs/listening/lead-over-bed/piano4/page4.py        # index.html

Matched as before (BS.1770's K weighting, ungated): keys, the top and the register clip at -29 LUFS,
the phrase at -23; over the bed, the bed at -27 and the lead at -24 before they are summed. A mono fold
is (L + R) / 2 matched as its stereo clip was, so the two compare at one loudness.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common4 as C4
C = C4.C
BEST = "base+rad+bensa+frame+halo+ms"

VARIANTS = [
    ("felt", "Felt piano, today", "The bank's piano (the core), for reference."),
    ("fit", "Round 2's Fitted", "Round 2's best, for reference."),
    ("base", "Best, centred", "Round 3's best less its pan by key: every key in the middle. The base of this round."),
    ("base+rad", "a. Bass radiation", "The board's outputs weighted by how well it radiates (very little under 80 Hz), a 90 Hz high pass on the strings' own path, and a per-key trim so higher keys are a little louder at the same touch."),
    ("base+bensa", "b. The top's decay, per partial", "From C5 up each partial loses as Bensa et al. fitted a real piano's: C7's fundamental about 100 dB/s, its upper partials faster still."),
    ("base+frame", "c. Knock through the frame", "The hammer's blow reaches the board through the frame, more of it from C5 up, and rings a small frame and keybed (95, 100 and 330 Hz). No laid-on noise."),
    ("base+halo", "d. The undamped treble's halo", "G#6 to C8, which have no dampers, ring faintly in sympathy with the board."),
    ("base+ms", "e. Stereo as mid and side", "The board heard twice, as M and as a side S that is nought below 150 Hz and 6 dB under: L = M + S, R = M - S. The mono fold is M exactly."),
    (BEST, "Round 4's best", "All five: a, b, c, d and e."),
]
MONO = ("base", "base+ms", BEST)

def slug(m): return m.replace("+", "-")

def keys_demo():
    ns, t = [], 0.0
    for k in (36, 60, 84):
        for v in (40, 80, 120): ns.append((t, 1.4, k, v)); t += 1.7
    return ns

def top_demo():
    """Round 3's: a line C5 to C7 and back at 80, a chord of C6 E6 G6, then C6 at 40, 80 and 120."""
    ns, t = [], 0.0
    for k in (72, 76, 79, 84, 88, 91, 96, 91, 88, 84): ns.append((t, 0.35, k, 80)); t += 0.3
    t += 0.4
    for i, k in enumerate((84, 88, 91)): ns.append((t + 0.01 * i, 1.6, k, 90))
    t += 2.0
    for v in (40, 80, 120): ns.append((t, 1.2, 84, v)); t += 1.5
    return ns, t + 0.5

def registers_demo():
    """Bass, middle and top at one velocity (1 m/s, then 2.2): A1, C2, then C4, E4, then C6, E6, each held 1.2 s."""
    ns, t = [], 0.0
    for s in (1.0, 2.2):
        v = C4.velocity_of(s)
        for k in (33, 36, 60, 64, 84, 88): ns.append((t, 1.2, k, v)); t += 1.4
        t += 0.6
    return ns, t + 0.6

def write(name, y):
    old = C.AUDIO; C.AUDIO = C4.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y), lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)

def fold(x): m = (x[:, 0] + x[:, 1]) / 2; return np.stack([m, m], 1)

def cost():
    """A voice: seconds of work per voice-second, sixteen notes held ten seconds, best of five. The shared
    parts: each model less the base, per second of audio, the same sixteen notes."""
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C4.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C4.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", m, str(C4.FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(5))
    base = run("base"); out = {"base_per_voice": base / 160}
    for m in ("base+rad", "base+bensa", "base+frame", "base+halo", "base+ms", BEST): out[m] = (run(m) - base) / 10
    print(out, flush=True)
    return out

def phrase_velocities():
    """Which velocities the phrase strikes its bass notes and the rest with."""
    ph = C.phrase(); bass = [v for t, d, k, v in ph if k < 48]; rest = [v for t, d, k, v in ph if k >= 48]
    return {"bass_keys": sorted(set(k for t, d, k, v in ph if k < 48)), "bass": bass, "rest": rest,
            "bass_mean": sum(bass) / len(bass), "rest_mean": sum(rest) / len(rest)}

def main():
    phrase = C.phrase(); res = {"clips": {}, "phrase_velocities": phrase_velocities()}
    top, top_s = top_demo(); regs, regs_s = registers_demo()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["keys-" + s] = clip("keys-" + s, C.match(C4.any_piano(model, keys_demo(), 15.8), -29), label, "keys", what=what)
        res["clips"]["top-" + s] = clip("top-" + s, C.match(C4.any_piano(model, top, top_s), -29), label, "top", what=what)
        res["clips"]["regs-" + s] = clip("regs-" + s, C.match(C4.any_piano(model, regs, regs_s), -29), label, "regs", what=what)
        x = C.match(C4.any_piano(model, phrase), -23)
        res["clips"]["alone-" + s] = clip("alone-" + s, x, label, "alone", what=what)
        if model in MONO:
            res["clips"]["mono-" + s] = clip("mono-" + s, C.match(fold(C4.any_piano(model, phrase)), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
    bed = C.match(C.render(dict(C.BASE, **C.BED), phrase), -27)
    res["clips"]["bed"] = clip("bed", bed, "Your bed alone", "bed", what="Your setup code as sent, through the core.")
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["over-" + s] = clip("over-" + s, bed + C.match(C4.any_piano(model, phrase), -24), label + " over the bed", "over", what=what)
    res["cost"] = cost()
    json.dump(res, open(os.path.join(HERE, "results4.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
