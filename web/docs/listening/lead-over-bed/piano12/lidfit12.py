"""Round 12's 2: the closed lid's cavity, fitted to BiVib's closed minus open at the bench (numbers only, piano11/lidrec11.json).

    python3 web/docs/listening/lead-over-bed/piano12/lidfit12.py     # tables/lid12_res.txt, the player's leak in tables/lid12_params.txt

A handful of parameters fitted to a measured ratio, as the owner allows: the seven resonators' gains (their frequencies and Q fixed
from the research's geometry) and the player's leak, its lows and highs, so that the rebuilt lid's closed minus open at the
player matches the median over BiVib's fourteen notes (C1 to C7 at two touches, a note's first 300 ms, bands where the open note
has energy within 50 dB of its strongest) in third octaves from 63 Hz to 8 kHz. No recording, impulse response or curve from it
enters the model. The fit reads the lid's own response from the renderer (its lidir verb) at each step.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); import common12 as C12
FS = C12.FS
TH = [1000 * 2 ** (i / 3) for i in range(-12, 10)]          # 63 Hz to 8 kHz

def target():
    d = json.load(open(os.path.join(LOB, "piano11", "lidrec11.json"))); T = d["thirds_hz"]; diffs = []
    for key in ("C1", "C2", "C3", "C4", "C5", "C6", "C7"):
        for vel in ("45_55", "100_110"):
            o = np.array(d["early"]["open %s %s" % (key, vel)]); c = np.array(d["early"]["closed %s %s" % (key, vel)])
            diffs.append(np.where(o > o.max() - 50, c - o, np.nan))
    D = np.nanmedian(np.array(diffs), axis=0)
    return np.array([D[int(np.argmin([abs(t - b) for t in T]))] for b in TH])
def bands(ir):
    X = np.abs(np.fft.rfft(ir, 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / FS)
    return np.array([10 * math.log10(X[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].mean()) for c in TH])
def write(g, lo, hi):
    open(os.path.join(C12.TABLES, "lid12_res.txt"), "w").write("1 " + " ".join("%.5f" % x for x in g) + "\n")
    rows = open(os.path.join(C12.TABLES, "lid12_params.txt")).read().split("\n")
    q = rows[1].split(); q[7], q[8] = "%.3f" % lo, "%.3f" % hi; rows[1] = " ".join(q)
    open(os.path.join(C12.TABLES, "lid12_params.txt"), "w").write("\n".join(rows))
def closed_minus_open(g, lo, hi):
    write(g, lo, hi); return bands(C12.lidir("r12+lid12=closed")) - bands(C12.lidir("r12+lid12=open"))

# ---- the null: the target is read from the right file and is not flat (a fit to nothing would pass anything) ----
assert np.nanmax(np.abs(target())) > 2

def main():
    T = target(); x = np.array([0.0, 0.7, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0])            # seven gains, the leak's lows and highs (dB)
    lo_b = np.array([0.0] * 7 + [-6.0, -12.0]); hi_b = np.array([1.5] * 7 + [6.0, 3.0])
    cost = lambda x: float(np.nansum((closed_minus_open(x[:7], x[7], x[8]) - T) ** 2))
    c0 = cost(x); step = np.array([0.25] * 7 + [1.0, 1.0])
    for it in range(14):
        for i in range(9):
            for d in (step[i], -step[i]):
                y = x.copy(); y[i] = np.clip(y[i] + d, lo_b[i], hi_b[i]); c = cost(y)
                if c < c0: x, c0 = y, c
        step *= 0.75
        print(it, round(c0, 2), np.round(x, 3), flush=True)
    write(x[:7], x[7], x[8]); got = closed_minus_open(x[:7], x[7], x[8])
    json.dump({"bands_hz": TH, "target_db": T.tolist(), "fit_db": got.tolist(), "gains": x[:7].tolist(), "leak_lo_db": x[7], "leak_hi_db": x[8],
               "rms_db": float(np.sqrt(np.nanmean((got - T) ** 2))), "rms_unfitted_db": float(np.sqrt(np.nanmean((closed_minus_open(np.zeros(7), 0, -1) - T) ** 2)))},
              open(os.path.join(HERE, "lidfit12.json"), "w"), indent=1)
    write(x[:7], x[7], x[8])

if __name__ == "__main__":
    main()
