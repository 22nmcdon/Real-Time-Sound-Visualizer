"""Round 8's bass table: round 7's diagnostic (bass7.py), with the upper partials' fall read only where they stand.

Round 7 read "the tenth partial's fall against Bensa's" from partial 10 whatever its level. At G2 the strike falls near
a tenth of the string, so the tenth partial is all but absent - 100 dB under the second from the start in round 7's
best - and the line through its band read the floor and its neighbours' leakage: 0.1 times Bensa's, which looked like
d overshooting. It is not: d's loss filter at G2 asks partial 8 for 1.11 times the fundamental's loss (Bensa's own
ratio there), and no partial of a string can fall slower than the filter lets it. So the fall is now the median over
partials 8 to 12 of those within 50 dB of the strongest in the first second, and the count of them is reported; and
it is read over the first stage, 0.1 to 0.8 s, since at G2 and C3 the upper partials beat (a null near 1 s and a
recovery, a string's three strings and the board's modes near them), so a line from 0.5 to 2.5 s ran through a beat
and read anything from 1.4 times Bensa's to a rise.

Each measure is held to a known-wrong input first (the asserts under "the nulls").
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano7")); sys.path.insert(0, os.path.join(LOB, "piano4"))
import common8 as C8
import bass7 as B7
import measures4 as M4
FS = C8.FS
KEYS = B7.KEYS
NAMES = B7.NAMES
hz = B7.hz

def band(y, f, w=0.004, least=1.5):
    """Partial f's band by a Gaussian in frequency (sigma w f, at least `least` Hz). Round 7's brick wall rang in time:
    its band's envelope had a floor some 40 dB under the start, so a partial falling faster than 20 dB a second read slow
    (a twelfth partial at 0.4 of its true fall, on the null below)."""
    Y = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / FS); Y = Y * np.exp(-0.5 * ((fr - f) / max(w * f, least)) ** 2)
    return np.fft.irfft(Y, len(y))

def rates(y, ps, a=0.1, b=0.8):
    out = []
    for fp, _ in ps:
        e = M4.env(band(y, fp), 0.05); t = np.arange(len(e)) * 0.05; m = (t >= a) & (t <= b)
        out.append(-float(np.polyfit(t[m], e[m], 1)[0]))
    return out

def upper_fall(y, f0, lo=8, hi=12, floor=50):
    """Median over partials lo..hi standing within `floor` dB of the strongest of their fall against Bensa's, and
    how many stood. None where none does."""
    ps = B7.find_partials(y, f0, 20)
    top = max(p[1] for p in ps)
    stand = [n for n in range(lo, min(hi, len(ps)) + 1) if ps[n - 1][1] > top - floor]
    if not stand: return None, 0
    rr = rates(y, [ps[n - 1] for n in stand])
    k = int(round(69 + 12 * math.log2(f0 / 440)))
    ben = B7.bensa_rates(k, hi)
    return float(np.median([r / ben[n - 1] for r, n in zip(rr, stand)])), len(stand)

# ---- the nulls ----
# The brick wall's floor: round 7's rates read the twelfth partial under 0.6 of its fall on the string below.
# A string of known fall per partial (0.3 n nepers a second) with its tenth partial left out and a floor under it: round
# 7's reading of partial 10 must go wrong on it (it reads the floor), and this one must not count partial 10 at all and
# read the rest at their own falls.
_t = np.arange(int(3.0 * FS)) / FS; _f0 = 98.0
_rng = np.random.default_rng(8)
_x = sum((0 if m == 10 else 1) * np.exp(-_t * 0.3 * m) * np.sin(2 * np.pi * m * _f0 * _t) / m for m in range(1, 18)) + 1e-5 * _rng.standard_normal(len(_t))
_ps = B7.find_partials(_x, _f0, 12)
_old = B7.partial_rates(_x, _ps)[9] / (0.3 * 10 * 8.686)
assert abs(_old - 1) > 0.5, ("the null: reading an absent partial must go wrong", _old)
_ben = lambda k, n: [8.686 * 0.3 * m for m in range(1, n + 1)]
_keep = B7.bensa_rates; B7.bensa_rates = _ben
try:
    _new, _n = upper_fall(_x, _f0)
finally:
    B7.bensa_rates = _keep
_r7 = B7.partial_rates(_x, _ps)[11] / (0.3 * 12 * 8.686)
assert _r7 < 0.6, ("the null: round 7's brick wall reads a twelfth partial slow", _r7)
assert _n == 4 and abs(_new - 1) < 0.15, ("the null: partials 8, 9, 11 and 12 at their own falls", _new, _n)

def diagnose(model):
    out = {}
    for k in KEYS:
        y = C8.any_piano(model, [(0.0, 3.0, k, 80)], 3.0).sum(axis=1)
        ps = B7.find_partials(y, hz(k), 20)
        uf, un = upper_fall(y, hz(k))
        bw = B7.bandwidth(y, hz(k))
        out[str(k)] = {"B": B7.estimate_B(ps), "upper_fall": uf, "upper_stood": un, "partials_within_40db": bw[0], "highest_hz": bw[1],
                       "l1_less_max_db": M4.l1_less_max(y, hz(k), B7.B_law(k)), "low_share_db": B7.low_share(y)}
    return out

if __name__ == "__main__":
    d = diagnose(sys.argv[1] if len(sys.argv) > 1 else "r8")
    for k, v in d.items():
        print(NAMES[int(k)], "B %.2e" % v["B"], "upper fall", None if v["upper_fall"] is None else round(v["upper_fall"], 2), "of", v["upper_stood"],
              "partials<40dB", v["partials_within_40db"], "L1-max %.0f" % v["l1_less_max_db"])
