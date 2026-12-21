"""Round 37, after the owner described the boom: "maybe 1 millisecond after the initial sound ... like a hollow wood block getting hit".
An attack event, so first the hammer: how many times does each key's hammer touch its strings, and when?

    python3 web/docs/listening/lead-over-bed/piano37/contacts37.py     # contacts37.json

The hammers' summed force (solo 7, as round 34 read it), every key at v40, v80 and v110: each contact (force over 1 per cent of its peak,
gaps over 0.1 ms joined), its start and length in ms after the first touch, and its peak against the first's.
Null: a made force of two half-sines 1 ms apart reads as two contacts, and one as one.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"
def contacts(F, fs):
    on = F > 0.01 * F.max(); idx = np.nonzero(on)[0]
    if not len(idx): return []
    segs = []; s = idx[0]; p = idx[0]
    for i in idx[1:]:
        if i - p > int(0.0001 * fs) + 1: segs.append((s, p)); s = i
        p = i
    segs.append((s, p)); t0 = segs[0][0]
    return [{"start_ms": 1000 * (a - t0) / fs, "length_ms": 1000 * (b - a + 1) / fs, "peak_re_first": float(F[a:b + 1].max() / F[segs[0][0]:segs[0][1] + 1].max())} for a, b in segs]
def one(a):
    k, v = a; F = M.run(M.MODEL, ["0.1 0.5 %d %d\n" % (k, v)], 0.3, B + ",15=7")[:, 0]; return M.nm(k), v, contacts(F[int(0.09 * M.FS):], M.FS)
def nulls():
    fs = M.FS; t = np.arange(int(0.01 * fs)) / fs; h = lambda a: np.where((t >= a) & (t < a + 0.0008), np.sin(np.pi * (t - a) / 0.0008), 0)
    assert len(contacts(h(0.001) + 0.5 * h(0.0028), fs)) == 2 and len(contacts(h(0.001), fs)) == 1
if __name__ == "__main__":
    nulls(); from multiprocessing import Pool
    with Pool(4) as p: R = p.map(one, [(k, v) for k in range(21, 109) for v in (40, 80, 110)])
    out = {}
    for n, v, c in R: out.setdefault(n, {})["v%d" % v] = c
    for n, d in out.items():
        print("%-4s " % n + " | ".join("%s: %d (%s)" % (v, len(c), ", ".join("%.2f+%.2f ms x%.2f" % (x["start_ms"], x["length_ms"], x["peak_re_first"]) for x in c[:4])) for v, c in d.items()))
    json.dump(out, open(os.path.join(HERE, "contacts37.json"), "w"), indent=1)
