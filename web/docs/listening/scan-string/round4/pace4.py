"""Pace's default: which Pace at String 100 best matches round 3's (f) Drift at 100 (the study's patched
core, laws.py's `drift`), the measures each the mean of six realisations (r4.NUDGES) on the four sounds.
The distance: motion's difference over 3 dB, the share's over 5 points and the regularity's over 0.1,
added over the sounds.    python3 round4/pace4.py   -> round4/pace4.json"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r4, laws, common as C
import long as LG, long3 as L3

PACES = [29, 34, 39, 44, 49, 54, 59]
# Six realisations: three left the distance non-monotone in Pace, the loop's own wander larger than the steps.
r4.NUDGES = [0, 0.007, 0.013, 0.019, 0.026, 0.031]

def proto(job):
    sound, d = job
    y, out = C.readings(r4.script(sound, nudge=d), "proto", laws.env("drift", 1.0))
    H = {l: LG.levels(out, l) for l in "AB"}
    k = int(round(d * LG.FPS))
    return sound, d, L3.merged([L3.measures(h[k:], *L3.HOLD1) for h in H.values() if len(h) and h.any()])

def built(job):
    sound, p, d = job
    return sound, p, d, r4.measure(sound, 100, p, d)

if __name__ == "__main__":
    with Pool(4) as pool:
        F = pool.map(proto, [(s, d) for s in r4.SOUNDS for d in r4.NUDGES])
        B = pool.map(built, [(s, p, d) for s in r4.SOUNDS for p in PACES for d in r4.NUDGES])
    ref = {s: r4.mean([m for so, d, m in F if so == s]) for s in r4.SOUNDS}
    res = {"f": ref, "pace": {}}
    for p in PACES:
        ms = {s: r4.mean([m for so, pp, d, m in B if so == s and pp == p]) for s in r4.SOUNDS}
        dist = sum(abs(ms[s]["motion"] - ref[s]["motion"]) / 3 + abs(ms[s]["share"] - ref[s]["share"]) / 5
                   + abs(ms[s]["acf"] - ref[s]["acf"]) / 0.1 for s in r4.SOUNDS)
        res["pace"][p] = {"measures": ms, "distance": round(dist, 2)}
        print("Pace %d  distance %.2f  " % (p, dist) + "  ".join("%s %.1f/%d/%.2f" % (s, ms[s]["motion"], ms[s]["share"], ms[s]["acf"]) for s in r4.SOUNDS))
    print("(f) 100          " + "  ".join("%s %.1f/%d/%.2f" % (s, ref[s]["motion"], ref[s]["share"], ref[s]["acf"]) for s in r4.SOUNDS))
    json.dump(res, open(os.path.join(HERE, "pace4.json"), "w"), indent=1)
