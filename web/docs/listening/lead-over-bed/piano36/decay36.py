"""Round 36: what the reactive bridge (switch 56) does to how a note dies away - the prompt sound, the aftersound and the knee.

    python3 web/docs/listening/lead-over-bed/piano36/decay36.py     # decay36.json

For C2, C3, C4, C5 and C6 at v80, held 8 s, the raw string (solo 6, before the board), the fundamental's envelope (a 50 ms average of
the signal turned down by f0), in dB, from 0.05 to 7.5 s, fitted by two straight lines that meet (the knee searched every 10 ms): the
prompt rate (dB/s), the aftersound rate, the knee's time and how far the note has fallen by it. At 56 = 0 (the base), 0.5, 1, 2, 3.
Beside them, the published figures the study already credits: Weinreich's one tone, prompt about 8 dB/s and aftersound under 2
(KTH, "Five lectures", 1990; piano16/research.md), and the aftersound's T60 the model is built to (piano.h's afterT60, after Fletcher
and Rossing: 35 s at C2, 15 at C4, 6.8 at C6 - 1.7, 4.0 and 8.8 dB/s).
Null: the fit finds a made two-stage envelope's rates and knee (-20 then -3 dB/s, knee at 1.0 s) within 0.5 dB/s and 50 ms.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"
def fit2(t, e):
    best = None
    for kn in np.arange(t[0] + 0.15, t[-1] - 0.5, 0.01):
        a = t <= kn; b = ~a
        A = np.column_stack([np.ones_like(t), t - kn, np.where(b, t - kn, 0)])   # continuous at the knee
        c, *_ = np.linalg.lstsq(A, e, rcond=None); err = np.sum((A @ c - e) ** 2)
        if best is None or err < best[0]: best = (err, kn, c[1], c[1] + c[2], c[0])
    return {"prompt_db_s": best[2], "after_db_s": best[3], "knee_s": best[1], "fall_by_knee_db": best[4] - e[0]}
def env(k, sw):
    y = M.run(M.MODEL, ["0.1 8 %d 80\n" % k], 8, sw + ",15=6").mean(1); f0 = M.hz(k); t = np.arange(len(y)) / M.FS
    z = y * np.exp(-2j * np.pi * f0 * t); n = int(0.05 * M.FS); e = 20 * np.log10(np.abs(np.convolve(z, np.ones(n) / n, "same")) + 1e-15)
    i = np.arange(int(0.15 * M.FS), int(7.6 * M.FS), int(0.01 * M.FS)); return t[i] - 0.1, e[i]
def one(a):
    k, r = a; t, e = env(k, B + ",56=%g" % r); return M.nm(k), r, fit2(t, e)
def nulls():
    t = np.arange(0.05, 7.5, 0.01); e = np.where(t < 1, -20 * t, -20 - 3 * (t - 1)); f = fit2(t, e)
    assert abs(f["prompt_db_s"] + 20) < 0.5 and abs(f["after_db_s"] + 3) < 0.5 and abs(f["knee_s"] - 1) < 0.05, f; return f
if __name__ == "__main__":
    nulls(); from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for n, r, f in p.map(one, [(k, r) for k in (36, 48, 60, 72, 84) for r in (0, 0.5, 1, 2, 3)]):
            out.setdefault(n, {})["56=%g" % r] = f
            print("%-3s 56=%-3g prompt %6.1f dB/s, aftersound %6.1f dB/s, knee %.2f s, fallen %5.1f dB by it" % (n, r, f["prompt_db_s"], f["after_db_s"], f["knee_s"], f["fall_by_knee_db"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "decay36.json"), "w"), indent=1)
