"""Round 37: the unisons closer (switch 55) at 0.5, 0.65 and 0.8 - where does the phasiness go, and is the decay kept?

    python3 web/docs/listening/lead-over-bed/piano37/unisons37.py     # unisons37.json

For each value and the base: the loud pedalled chord's tail (round 35's tail35.py measure, mono and between the ears), and C2, C3, C4
and C5's decay (round 36's decay36.py fit: prompt rate, aftersound rate and how far the note falls by the knee). The base's decay is
the published figures' (round 36); a value that keeps it must stay within 2 dB/s of the base's rates and 4 dB of its fall.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano35")); sys.path.insert(0, os.path.join(LOB, "piano36"))
import tail35 as T, decay36 as D; M = T.M
B = "24=2,28=2,39=2,40=2"
VALS = (1, 0.8, 0.65, 0.5)
def tail(v): x = M.run(M.MODEL, T.CH, 3.3, B + ",55=%g" % v); return v, T.flux(0.5 * (x[:, 0] + x[:, 1])), T.flux(x[:, 0] - x[:, 1])
def dec(a): k, v = a; t, e = D.env(k, B + ",55=%g" % v); return M.nm(k), v, D.fit2(t, e)
if __name__ == "__main__":
    from multiprocessing import Pool
    out = {"tail": {}, "decay": {}}
    with Pool(4) as p:
        for v, m, s in p.map(tail, VALS): out["tail"]["55=%g" % v] = {"mono": m, "side": s}; print("55=%-4g tail mono %.2f, between the ears %.2f" % (v, m, s), flush=True)
        for n, v, f in p.map(dec, [(k, v) for k in (36, 48, 60, 72) for v in VALS]):
            out["decay"].setdefault(n, {})["55=%g" % v] = f
            print("%-3s 55=%-4g prompt %6.1f, after %5.1f dB/s, knee %.2f s, fallen %5.1f dB" % (n, v, f["prompt_db_s"], f["after_db_s"], f["knee_s"], f["fall_by_knee_db"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "unisons37.json"), "w"), indent=1)
