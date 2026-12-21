"""Round 36: the pedalled chord's phasey tail - the unisons, and a bridge that can hold them.

    python3 web/docs/listening/lead-over-bed/piano36/tail36.py     # tail36.json

The loud pedalled chord (the page's figure) read by round 35's tail35.py: how much the tail's spectrum moves over 1.0-3.2 s once a
smooth decay is taken out, in the mono sum and between the ears (L - R); its null, a moving comb on the base's, reads 4.36 against
0.47. For the unisons' spread (55: 0, 0.5, 1, 2 times the base's) and the reactive bridge (56: 0, 0.3, 0.6, 1, 3), with and without
round 34's unisons (50=3); then what the bridge costs: the raw string's level second by second over 8 s (C2, C4, C5, C6, v80, solo 6),
since a bridge that holds the strings together changes how the prompt sound gives way to the aftersound.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano35"))
import tail35 as T; M = T.M
B = "24=2,28=2,39=2,40=2"
def tail(a):
    lab, sw = a; x = M.run(M.MODEL, T.CH, 3.3, sw); return lab, T.flux(0.5 * (x[:, 0] + x[:, 1])), T.flux(x[:, 0] - x[:, 1])
def level(a):
    k, r = a; y = M.run(M.MODEL, ["0.1 8 %d 80\n" % k], 8, B + ",56=%g,15=6" % r).mean(1)
    return "%s 56=%g" % (M.nm(k), r), [20 * np.log10(np.sqrt(np.mean(y[int(t * M.FS):int((t + 1) * M.FS)] ** 2)) + 1e-15) for t in range(8)]
if __name__ == "__main__":
    from multiprocessing import Pool
    cases = [("55=%g" % d, B + ",55=%g" % d) for d in (0, 0.5, 1, 2)] + [("56=%g%s" % (r, t), B + ",56=%g%s" % (r, t)) for t in ("", ",50=3", ",15=1") for r in (0, 0.3, 0.6, 1, 3)]
    out = {"tail": {}, "level_db_by_second": {}}
    with Pool(4) as p:
        for lab, m, s in p.map(tail, cases): out["tail"][lab] = {"mono": m, "side": s}; print("%-14s mono %.2f side %.2f" % (lab, m, s), flush=True)
        for lab, l in p.map(level, [(k, r) for k in (36, 60, 72, 84) for r in (0, 1, 3)]): out["level_db_by_second"][lab] = l; print(lab, " ".join("%.0f" % v for v in l), flush=True)
    json.dump(out, open(os.path.join(HERE, "tail36.json"), "w"), indent=1)
