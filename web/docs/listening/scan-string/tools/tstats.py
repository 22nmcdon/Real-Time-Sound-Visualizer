"""Every twentieth of the knob, closed loop, read off the tables the instrument plays: their mean
harmonic centroid (the steady colour) and their motion (how far the harmonics move a frame), with the
same two for the knob nudged by a ten-thousandth at three places - the loop's own wandering."""
import json, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C, laws
from tables import tables

XS = [round(k / 20, 2) for k in range(21)]
SOUNDS = ["sine", "saw", "pad", "crossed"]
NUDGES = [(0.05, 1e-4), (0.05, 2e-4), (0.5, 1e-4), (0.5, 2e-4), (0.95, 1e-4), (0.95, 2e-4)]

def stat(H):
    h = H[int(2.2 * 60):]
    h = h[h.sum(1) > 0]
    m = h.mean(0)
    k = np.arange(1, 65)
    return {"centroid": round(float((m * k).sum() / m.sum()), 4),
            "motion": round(float(np.abs(np.diff(h, axis=0)).sum(1).mean()), 5),
            "h": [round(float(v), 4) for v in m[:8]]}

def one(job):
    law, snd, s = job
    out = {"A": stat(tables(snd, laws.env(law, s), layer="A"))}
    if snd == "crossed": out["B"] = stat(tables(snd, laws.env(law, s), layer="B"))
    return job, out

if __name__ == "__main__":
    law = sys.argv[1]
    jobs = [(law, snd, s) for snd in SOUNDS for s in XS] + [(law, snd, round(a + d, 6)) for snd in SOUNDS for a, d in NUDGES]
    with Pool(4) as p: got = dict(p.map(one, jobs))
    res = {snd: {"rows": [{"x": s, **got[(law, snd, s)]} for s in XS],
                 "nudged": [{"x": round(a + d, 6), **got[(law, snd, round(a + d, 6))]} for a, d in NUDGES]} for snd in SOUNDS}
    json.dump(res, open(os.path.join(C.HERE, "tools", "tstats-%s.json" % law), "w"), indent=1)
    for snd in SOUNDS:
        print(law, snd)
        for r in res[snd]["rows"]: print("   %.2f  centroid %.3f  motion %.4f" % (r["x"], r["A"]["centroid"], r["A"]["motion"]), r["A"]["h"][:5])
        for r in res[snd]["nudged"]: print("   nudge %.4f  centroid %.3f  motion %.4f" % (r["x"], r["A"]["centroid"], r["A"]["motion"]))
