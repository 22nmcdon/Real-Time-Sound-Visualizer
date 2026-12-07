"""Round 7's bass diagnostic: what separates our C1 to C3 from a grand's, by the published figures.

    imported by study7.py; run alone it prints the base's numbers.

Each measure is held to a known-wrong input first (the asserts under "the nulls").
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano4"))
import common7 as C7
import measures4 as M4
FS = C7.FS
KEYS = [21, 24, 28, 36, 43, 48]          # A0, C1, E1, C2, G2, C3
NAMES = {21: "A0", 24: "C1", 28: "E1", 36: "C2", 43: "G2", 48: "C3", 60: "C4"}
def hz(k): return 440 * 2 ** ((k - 69) / 12)
def B_law(k): return 10 ** (-4 + 2 * max(0, k - 33) / 75)          # round 1's, under middle C

def find_partials(y, f0, n, t0=0.05, dur=1.0, Bguess=3e-4):
    """Frequency and level of partials 1..n, each the strongest bin within 1.5 per cent of where a string of B up
    to Bguess would put it (zero-padded, Hann, parabolic)."""
    seg = y[int(t0 * FS): int((t0 + dur) * FS)] * np.hanning(int(dur * FS)); N = 1 << 21
    X = np.abs(np.fft.rfft(seg, N)); f = np.fft.rfftfreq(N, 1 / FS); out = []
    for m in range(1, n + 1):
        lo, hi = m * f0 * 0.985, m * f0 * math.sqrt(1 + Bguess * m * m) * 1.015
        a, b = np.searchsorted(f, lo), np.searchsorted(f, hi)
        if b >= len(X) - 1: break
        i = a + int(np.argmax(X[a:b])); A, Bv, Cv = np.log(X[i - 1] + 1e-30), np.log(X[i] + 1e-30), np.log(X[i + 1] + 1e-30)
        d = 0.5 * (A - Cv) / (A - 2 * Bv + Cv); out.append(((i + d) * FS / N, 20 * math.log10(X[i] + 1e-30)))
    return out

def estimate_B(ps, lo=2, hi=16):
    """B from partials lo..hi: (f_n / n)^2 = A (1 + B n^2), a line in n^2 whose slope over its intercept is B."""
    n = np.arange(1, len(ps) + 1); f = np.array([p[0] for p in ps]); sel = (n >= lo) & (n <= hi)
    slope, icpt = np.polyfit(n[sel] ** 2, (f[sel] / n[sel]) ** 2, 1); return slope / icpt

def band(y, f, w=0.006):
    Y = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / FS); Y[(fr < f * (1 - w)) | (fr > f * (1 + w))] = 0
    return np.fft.irfft(Y, len(y))

def partial_rates(y, ps, a=0.5, b=2.5):
    """Each partial's fall, dB/s, over a to b s (the aftersound's stretch), by a line through its band's envelope."""
    out = []
    for fp, _ in ps:
        e = M4.env(band(y, fp), 0.05); t = np.arange(len(e)) * 0.05; m = (t >= a) & (t <= b)
        out.append(-float(np.polyfit(t[m], e[m], 1)[0]))
    return out

def bensa_rates(k, n):
    f0 = hz(k); L = 0.62 * 2 ** ((48 - k) * 0.35 / 12) * 2 ** (12 * 0.88 / 12) if k < 48 else 0.62 * 2 ** (-(k - 60) * 0.88 / 12)
    b1 = max(0.05, 4.4e-3 * f0 - 0.04); b2 = 1.0e-6 * f0 + 1.1e-5
    return [8.686 * (b1 + b2 * (m * math.pi / L) ** 2) for m in range(1, n + 1)]

def bandwidth(y, f0, t=0.1, floor=40):
    """How many partials of the first 100 ms stand within `floor` dB of the strongest, and the highest one's frequency
    (Galembo et al.: a grand's A0 has over a hundred to 4-5 kHz, in groups of about eight)."""
    ps = find_partials(y, f0, int(min(150, 0.45 * FS / f0)), 0.0, t)
    top = max(p[1] for p in ps); inn = [i for i, p in enumerate(ps) if p[1] > top - floor]
    return len(inn), (ps[inn[-1]][0] if inn else 0.0)

def low_share(y, t=0.3, cut=100):
    """Energy under `cut` Hz in the first 300 ms against all of it, dB: the board's lowest modes and the fundamentals."""
    seg = y[: int(t * FS)] * np.hanning(int(t * FS)); X = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS)
    return 10 * math.log10(X[f < cut].sum() / X.sum() + 1e-30)

# ---- the nulls ----
_t = np.arange(int(3.0 * FS)) / FS
_Bt = 2e-4; _f0 = 65.41
_stiff = sum(np.exp(-_t * 0.3 * m) * np.sin(2 * np.pi * m * _f0 * math.sqrt((1 + _Bt * m * m) / (1 + _Bt)) * _t) / m for m in range(1, 18))
_harm = sum(np.exp(-_t * 0.3 * m) * np.sin(2 * np.pi * m * _f0 * _t) / m for m in range(1, 18))
assert abs(estimate_B(find_partials(_stiff, _f0, 16)) / _Bt - 1) < 0.05, "B's null: 2e-4 must read 2e-4"
assert abs(estimate_B(find_partials(_harm, _f0, 16))) < 1e-5, "B's null: a harmonic sum must read nought"
_r = partial_rates(_stiff, find_partials(_stiff, _f0, 6))
# Within 15 per cent (the second and sixth partials of the null read 12 per cent slow): enough for gaps of two or three times.
assert all(abs(r / (0.3 * m * 8.686) - 1) < 0.15 for m, r in enumerate(_r, 1)), ("the rates' null", _r)
_few = sum(np.sin(2 * np.pi * m * 110 * _t[:FS]) for m in range(1, 6))
assert bandwidth(_few, 110)[0] == 5, ("bandwidth's null: five partials read five", bandwidth(_few, 110))

def diagnose(model):
    out = {}
    for k in KEYS:
        y = C7.any_piano(model, [(0.0, 3.0, k, 80)], 3.0).sum(axis=1)
        ps = find_partials(y, hz(k), 20)
        rates = partial_rates(y, ps[:16]); ben = bensa_rates(k, len(rates))
        e, l = M4.two_slope(y)
        bw = bandwidth(y, hz(k))
        out[str(k)] = {"B": estimate_B(ps), "B_law": B_law(k), "rates_db_per_s": rates, "bensa_db_per_s": ben,
                       "rate_ratio_n10": rates[9] / ben[9] if len(rates) > 9 else None,
                       "early_db_per_s": e, "late_db_per_s": l, "shimmer_db": float(np.std(M4.env(y, 0.05)[6:50] - np.polyval(np.polyfit(np.arange(44), M4.env(y, 0.05)[6:50], 2), np.arange(44)))),
                       "partials_within_40db": bw[0], "highest_hz": bw[1], "low_share_db": low_share(y),
                       "l1_less_max_db": M4.l1_less_max(y, hz(k), B_law(k))}
        s = [M4.centroid(C7.any_piano(model, [(0.0, 1.0, k, v)], 1.0).sum(axis=1)) for v in (30, 64, 100, 127)]
        out[str(k)]["centroid_hz"] = s
    return out

if __name__ == "__main__":
    import json
    d = diagnose(sys.argv[1] if len(sys.argv) > 1 else "r7")
    for k, v in d.items():
        print(NAMES[int(k)], "B %.2e (law %.2e)" % (v["B"], v["B_law"]), "rates n1,5,10,15:", [round(v["rates_db_per_s"][i], 1) for i in (0, 4, 9, 14) if i < len(v["rates_db_per_s"])],
              "Bensa:", [round(v["bensa_db_per_s"][i], 1) for i in (0, 4, 9, 14) if i < len(v["bensa_db_per_s"])],
              "early/late %s/%s" % (None if v["early_db_per_s"] is None else round(v["early_db_per_s"], 1), None if v["late_db_per_s"] is None else round(v["late_db_per_s"], 1)),
              "shim %.1f" % v["shimmer_db"], "partials<40dB %d to %.0f Hz" % (v["partials_within_40db"], v["highest_hz"]), "low %.1f" % v["low_share_db"],
              "L1-max %.0f" % v["l1_less_max_db"], "centroid", [round(c) for c in v["centroid_hz"]])
