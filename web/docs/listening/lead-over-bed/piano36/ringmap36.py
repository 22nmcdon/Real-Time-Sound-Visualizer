"""Round 36: which of the board's modes ring in each key's attack, across the keyboard - the ring the owner heard on B4 and C5 (round
35's ring35.py found the modes at 560.2 and 593.2 Hz there), looked for everywhere before anything is changed.

    python3 web/docs/listening/lead-over-bed/piano36/ringmap36.py [switches]     # ringmap36.json (or ringmap36-<switches>.json)

For every key at v80, over 0.15-0.45 s of a note held 1.6 s (the attack's ring), String only (solo 1: the string through the board and
the listener): the strongest line more than 2.5 per cent from every one of the key's partials, between half its fundamental and 5
kHz, against the key's own fundamental (dB); the same frequency in the bare string (solo 6), so a line the string itself has is told
apart; and the board mode nearest it, with that mode's loss factor (piano9.h's allocation and its drawn loss, reproduced here).
Null: a pure tone of the key's own pitch, put through the same reading, finds no line within 40 dB.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"
EXTRA = sys.argv[1] if len(sys.argv) > 1 else ""
M32 = 0xffffffff
def xs(h): h ^= (h << 13) & M32; h ^= h >> 17; h ^= (h << 5) & M32; return h
def modes():
    """piano9.h's allocation (sorted) and each mode's drawn loss factor, in the order rebuild() draws them."""
    h = 0x6a09e667; u = []
    def u01():
        nonlocal h; h = xs(h); return (h & 0xffffff) / 16777215.0
    f = [60 + 340 * (i + 0.15 + 0.7 * u01()) / 25 for i in range(25)] + [400 * math.exp(math.log(25) * (i + 0.15 + 0.7 * u01()) / 161) for i in range(161)]
    f += [1000 * math.exp(math.log(4) * (i + 0.15 + 0.7 * u01()) / 70) for i in range(70)]
    f.sort(); he = 0x3c6ef372; eta = []
    for _ in f: he = xs(he); eta.append(0.02 + 0.01 * (2 * ((he & 0xffffff) / 16777215.0) - 1))
    return np.array(f), np.array(eta)
MF, ME = modes()
def spec(y, a=0.15, b=0.45):
    seg = y[int(a * M.FS):int(b * M.FS)]; N = 1 << 18; return np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2, np.fft.rfftfreq(N, 1 / M.FS)
def line(P, f, f0, B_=0.0003):
    own = np.zeros(len(f), bool)
    for h in range(1, 60): own |= np.abs(f - h * f0 * np.sqrt(1 + B_ * h * h)) < 0.025 * h * f0
    m = (f > 0.5 * f0) & (f < 5000) & ~own; pf = P[np.abs(f - f0) < 0.012 * f0].max()
    if not m.any(): return None, -300.0
    i = np.where(m)[0][np.argmax(P[m])]; return f[i], 10 * np.log10(P[i] / pf)
def one(k):
    ln = ["0.1 1.6 %d 80\n" % k]; f0 = M.hz(k)
    P, f = spec(M.run(M.MODEL, ln, 0.6, B + EXTRA + ",15=1").mean(1)); fr, lv = line(P, f, f0)
    if fr is None: return M.nm(k), None
    Pr, _ = spec(M.run(M.MODEL, ln, 0.6, B + EXTRA + ",15=6").mean(1)); raw = 10 * np.log10(Pr[np.abs(f - fr) < 3].max() / Pr[np.abs(f - f0) < 0.012 * f0].max())
    j = int(np.argmin(np.abs(MF - fr)))
    return M.nm(k), {"line_hz": float(fr), "line_db": float(lv), "bare_string_db": float(raw), "mode_hz": float(MF[j]), "mode_eta": float(ME[j])}
def nulls():
    t = np.arange(int(0.6 * M.FS)) / M.FS; f0 = M.hz(72); P, f = spec(np.sin(2 * np.pi * f0 * t)); fr, lv = line(P, f, f0); assert lv < -40, lv
    assert abs(MF[np.argmin(np.abs(MF - 593))] - 593.2) < 0.1 and abs(ME[np.argmin(np.abs(MF - 593))] - 0.0101) < 0.0002   # round 35's mode, reproduced
    return lv
if __name__ == "__main__":
    print("null: a pure C5 reads its strongest line at %.0f dB" % nulls())
    from multiprocessing import Pool
    with Pool(4) as p: R = dict(p.map(one, range(21, 109)))
    print("each key's strongest ring over -45 dB that the bare string does not have, by the board mode nearest it:")
    cnt = {}
    for n, r in R.items():
        if r and r["line_db"] > -45 and r["bare_string_db"] < r["line_db"] - 10: cnt.setdefault(round(r["mode_hz"], 1), []).append((n, round(r["line_db"], 1)))
    for fm, ks in sorted(cnt.items()): print("  mode %.1f Hz (eta %.4f): %s" % (fm, ME[np.argmin(np.abs(MF - fm))], ks))
    json.dump({"rings": R, "modes": {"hz": MF.tolist(), "eta": ME.tolist()}}, open(os.path.join(HERE, "ringmap36%s.json" % ("-" + EXTRA.strip(",").replace(",", "_").replace("=", "") if EXTRA else "")), "w"), indent=1)
