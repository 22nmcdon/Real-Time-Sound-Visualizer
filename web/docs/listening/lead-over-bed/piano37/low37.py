"""Round 37: the board's 66 and 79 Hz modes, the lead for "boxy" - how loud beside each key's fundamental, and from which part.

    python3 web/docs/listening/lead-over-bed/piano37/low37.py     # low37.json

Every sixth key from A0 at v80, held 1 s, 0.15-1.1 s: the level at 65.6 and 78.9 Hz (the board's modes there; piano9.h's allocation)
against the key's fundamental, in the whole sound and in each part alone - the knock (solo 3), the thump (2), the ring (4), the room
(5), the string through the board (1). Keys whose own partials fall within 3 Hz of either line are marked, since there the line is
the note's.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"
PARTS = {"whole": "", "string": ",15=1", "thump": ",15=2", "knock": ",15=3", "ring": ",15=4", "room": ",15=5"}
def one(a):
    k, part = a; y = M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.3, B + PARTS[part]).mean(1); ref = M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.3, B).mean(1)
    sp = lambda x: np.abs(np.fft.rfft(x[int(0.25 * M.FS):int(1.2 * M.FS)] * np.hanning(int(0.95 * M.FS)), 1 << 19)) ** 2
    P, R = sp(y), sp(ref); f = np.fft.rfftfreq(1 << 19, 1 / M.FS); f0 = M.hz(k); pf = R[np.abs(f - f0) < max(1.5, 0.012 * f0)].max()
    own = any(abs(h * f0 - c) < 3 for h in range(1, 8) for c in (65.6, 78.9))
    return M.nm(k), part, [10 * np.log10(P[np.abs(f - c) < 1.5].max() / pf) for c in (65.6, 78.9)], own
if __name__ == "__main__":
    from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for n, part, (a, b), own in p.map(one, [(k, part) for k in range(21, 109, 6) for part in PARTS]):
            out.setdefault(n, {"own_partial_near": own})[part] = {"66": a, "79": b}
    for n, d in out.items():
        print("%-4s%s " % (n, "*" if d["own_partial_near"] else " ") + " ".join("%s %+.0f/%+.0f" % (pt, d[pt]["66"], d[pt]["79"]) for pt in PARTS))
    json.dump(out, open(os.path.join(HERE, "low37.json"), "w"), indent=1)
