"""Round 5's clips and costs (7 Dec).

    python3 web/docs/listening/lead-over-bed/piano5/fit_bensa.py     # bensa_table.h (t3's share by key)
    python3 web/docs/listening/lead-over-bed/piano5/measures5.py     # measures5.json
    python3 web/docs/listening/lead-over-bed/piano5/study5.py        # audio/, results5.json
    python3 web/docs/listening/lead-over-bed/piano5/page5.py         # index.html

Matched as before (BS.1770's K weighting, ungated): keys, the top and the registers clip at -29 LUFS, the phrase
at -23; over the bed, the bed at -27 and the lead at -24. Each phrase clip has its mono fold, (L + R) / 2, beside it.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common5 as C5
C = C5.C
BEST = "r5+e1+e3+t1+t2+t3"

VARIANTS = [
    ("felt", "Felt piano, today", "The bank's piano (the core), for reference."),
    ("r5", "Round 4's best", "The base of this round, exactly as built: what you heard as much closer."),
    ("r5+e1", "e1. Side 6 dB under the mid", "In every third octave and on every note the side is held at least 6 dB under the mid. The mono fold is unchanged."),
    ("r5+e2", "e2. Side 10 dB under the mid", "The same, at 10 dB: narrower."),
    ("r5+e3", "e3. The knock in the middle", "The hammer's blow on the board heard in the mid only (the frame and the halo already were): a thump from the whole structure has no side."),
    ("r5+t1", "t1. The knock rises with the trim", "The blow is trimmed with its strings, so the top keeps c's knock-to-tone balance (round 4's best lost 17 dB of it)."),
    ("r5+t1+k3", "t1 + 3 dB", "The same knock 3 dB louder."),
    ("r5+t1+k6", "t1 + 6 dB", "The same knock 6 dB louder."),
    ("r5+t2", "t2. The halo leaves out the struck key", "A sounding note's own undamped strings, and any within 5 cents of its first three partials, are left out of the halo while it sounds."),
    ("r5+t3", "t3. Bensa as fitted", "The string's share of Bensa et al.'s losses fitted key by key: C7's fundamental at 90 dB/s, as theirs."),
    (BEST, "Round 5's best", "e1, e3, t1, t2 and t3."),
]
STEREO_SET = ["r5", "r5+e1", "r5+e2", "r5+e3", BEST]
TOP_SET = ["r5", "r5+t1", "r5+t1+k3", "r5+t1+k6", "r5+t2", "r5+t3", BEST]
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
    ns, t = [], 0.0
    for s in (1.0, 2.2):
        v = C5.velocity_of(s)
        for k in (33, 36, 60, 64, 84, 88): ns.append((t, 1.2, k, v)); t += 1.4
        t += 0.6
    return ns, t + 0.6

def write(name, y):
    old = C.AUDIO; C.AUDIO = C5.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y), lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)

def fold(x): m = (x[:, 0] + x[:, 1]) / 2; return np.stack([m, m], 1)

def cost():
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C5.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C5.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", m, str(C5.FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(5))
    base = run("base"); out = {"base_per_voice": base / 160}
    for m in ("base+e1", "base+e3", "base+t2", BEST.replace("r5", "base")): out[m] = (run(m) - base) / 10
    print(out, flush=True)
    return out

def main():
    phrase = C.phrase(); res = {"clips": {}}
    top, top_s = top_demo(); regs, regs_s = registers_demo()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["keys-" + s] = clip("keys-" + s, C.match(C5.any_piano(model, keys_demo(), 15.8), -29), label, "keys", what=what)
        res["clips"]["top-" + s] = clip("top-" + s, C.match(C5.any_piano(model, top, top_s), -29), label, "top", what=what)
        x = C5.any_piano(model, phrase)
        res["clips"]["alone-" + s] = clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        res["clips"]["mono-" + s] = clip("mono-" + s, C.match(fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        if model in ("r5", BEST):
            res["clips"]["regs-" + s] = clip("regs-" + s, C.match(C5.any_piano(model, regs, regs_s), -29), label, "regs", what=what)
    bed = C.match(C.render(dict(C.BASE, **C.BED), phrase), -27)
    res["clips"]["bed"] = clip("bed", bed, "Your bed alone", "bed", what="Your setup code as sent, through the core.")
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["over-" + s] = clip("over-" + s, bed + C.match(C5.any_piano(model, phrase), -24), label + " over the bed", "over", what=what)
    res["cost"] = cost()
    json.dump(res, open(os.path.join(HERE, "results5.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
