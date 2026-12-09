"""Round 23's (3): the voicing tables smoothed - each a seven-key median, then a cubic through it across the keys it covers - and the
loudness voicing fitted again on the smoothed treble voicing (round 15's damped passes). No recordings: the same tables as before.

    python3 web/docs/listening/lead-over-bed/piano23/smooth23.py     # tables/tone_s23.txt, vt_s23.txt (refit), vt_s23m.txt (its trims smoothed too)
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common23 as C23
def smooth(keys, vals):
    v = np.array(vals); med = np.array([np.median(v[max(0, i - 3):i + 4]) for i in range(len(v))]); x = (np.array(keys) - np.mean(keys)) / np.ptp(keys)
    return np.polyval(np.polyfit(x, med, 3), x)
def main():
    T = os.path.join(C23.TABLES, "tone_t16.txt"); tk, tv = zip(*[(int(a), float(b)) for a, b in (l.split() for l in open(T))])
    ts = smooth(tk, tv); open(os.path.join(C23.TABLES, "tone_s23.txt"), "w").write("".join("%d %.3f\n" % (k, v) for k, v in zip(tk, ts)))
    import voice23 as V
    left = V.fit("r23+tone=s23", "s23"); left2 = V.refine("r23+tone=s23", "s23", passes=3)
    rows = [l.split() for l in open(os.path.join(C23.TABLES, "vt_s23.txt"))]; keys = [int(r[0]) for r in rows]
    cols = [smooth(keys, [float(r[1 + i]) for r in rows]) for i in range(3)]
    open(os.path.join(C23.TABLES, "vt_s23m.txt"), "w").write("".join("%d %.4f %.4f %.4f\n" % (k, cols[0][i], cols[1][i], cols[2][i]) for i, k in enumerate(keys)))
    resid = {v: float(np.max(np.abs(V.lufs_all("r23+tone=s23+vt=s23m", v) - V.target(v)))) for v in (40, 80, 110)}
    json.dump({"fit_left": left2, "smoothed_trims_left": resid}, open(os.path.join(HERE, "smooth23.json"), "w"), indent=1); print(left2, resid)
if __name__ == "__main__": main()
