"""Round 3's measures: the top, and what each change does to it.

    python3 web/docs/listening/lead-over-bed/piano3/measures3.py      # measures3.json

New this round, each held to a known-wrong input first (CLAUDE.md's null tests):

- tine: how a key's upper partials die against its fundamental, over 0.15 to 1.2 s. A piano's
  die faster (Bank's b1 + b3 w^2); a tine's fundamental outlives an attack that dies, or its
  upper partials outlive the fundamental - either way the sound ends as a sine. Read as the
  mean decay of partials 2 to 4 less the fundamental's, dB/s, over the partials that are within
  50 dB of the fundamental (under that, the band reads the floor: at C7 the third and fourth sit
  70 to 100 dB down and "decayed" at 13 dB/s whatever was done). Null: a sum whose upper partials
  outlast its fundamental reads negative and fails; one whose die faster reads positive.
- knock: the share of the first 30 ms off the partials, dB. A struck board knocks; a tine
  barely does. Null: a pure harmonic sum reads under -40 dB and fails "knocks" (over -20).
- shimmer: how much a held note's level wanders about its own smooth decay (a unison's beats),
  dB, 0.2 to 3 s. Null: one smooth exponential reads under 0.1 and fails "shimmers" (over 0.5).
- sustain: the fundamental's fall, dB/s, against Bensa et al.'s fitted b1 (C4 1.1, C7 9.17 1/s,
  so 9.6 and 80 dB/s), the top's ringing on.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common3 as C3
M = C3.C2.C  # round 1's common; measures.py is round 1's measures
sys.path.insert(0, os.path.dirname(HERE))
import measures as M1

FS = C3.FS
BEST = "fit+knock+board+toploss+stretch+voiced+wide"
VARIANTS = ["fit", "full-fit", "full-fit-quiet", "fit+knock", "fit+board", "fit+toploss", "fit+unison", "fit+stretch",
            "fit+voiced", "fit+wide", BEST]
TOP = [72, 84, 96]

def band(y, f, w=0.015):
    Y = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / FS); Y[(fr < f * (1 - w)) | (fr > f * (1 + w))] = 0
    return np.fft.irfft(Y, len(y))

def rate(e, a=0.15, b=1.2, hop=0.05):
    t = np.arange(len(e)) * hop; m = (t >= a) & (t <= b)
    return -float(np.polyfit(t[m], e[m], 1)[0])

def tine(y, f0):
    ps = M1.partials(y, f0, 4, dur=0.5)
    r1 = rate(M1.env_db(band(y, ps[0][0]), 0.05))
    ups = [rate(M1.env_db(band(y, p[0]), 0.05)) for p in ps[1:] if p[1] > ps[0][1] - 50]
    return (float(np.mean(ups)) - r1 if ups else None), r1, len(ups)

def knock(y, f0, B=0.01):
    """Off-partial share of the first 30 ms. Blackman-Harris (its sidelobes 92 dB down; a Hann's at 31
    dB read a pure harmonic sum as -28 dB of "knock"), its main lobe 133 Hz each side, so the bands
    are that wide and the measure reads only from C5 up, where partials are 520 Hz or more apart."""
    n = int(0.03 * FS); k = np.arange(n) / (n - 1)
    w = 0.35875 - 0.48829 * np.cos(2 * np.pi * k) + 0.14128 * np.cos(4 * np.pi * k) - 0.01168 * np.cos(6 * np.pi * k)
    seg = y[:n] * w; N = 1 << 16
    X = np.abs(np.fft.rfft(seg, N)) ** 2; f = np.fft.rfftfreq(N, 1 / FS); on = np.zeros_like(f, bool)
    for m in range(1, 80):
        fm = m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B)
        on |= (f > fm - max(140, 0.02 * fm)) & (f < fm + max(140, 0.02 * fm))
    return 10 * math.log10(X[~on].sum() / X.sum() + 1e-30)

def attack(y, f0, B=0.0):
    """Partials 2 to 4 against the first in the first 100 ms, dB: how bright the strike is before the
    tail has its say. Null: a sine reads under -100 for all three."""
    n = int(0.1 * FS); X = np.abs(np.fft.rfft(y[:n] * np.hanning(n), 1 << 17)); fr = np.fft.rfftfreq(1 << 17, 1 / FS)
    pk = lambda f: X[(fr > f * 0.97) & (fr < f * 1.05)].max() + 1e-30
    at = lambda m: m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B)   # where partial m is, stretched
    return [20 * math.log10(pk(at(m)) / pk(at(1))) for m in (2, 3, 4)]

def shimmer(y):
    e = M1.env_db(y, 0.05); t = np.arange(len(e)) * 0.05; m = (t >= 0.2) & (t <= 3.0)
    fit = np.polyval(np.polyfit(t[m], e[m], 2), t[m])
    return float(np.std(e[m] - fit))

# ---- the nulls ----
_t = np.arange(int(3.5 * FS)) / FS; _f = 523.25
_tine = np.exp(-_t / 0.2) * np.sin(2 * np.pi * _f * _t) + sum(0.3 * np.exp(-_t / 1.5) * np.sin(2 * np.pi * m * _f * _t) for m in (2, 3, 4))
_piano = np.exp(-_t / 1.5) * np.sin(2 * np.pi * _f * _t) + sum(0.3 * np.exp(-_t / (1.5 / m)) * np.sin(2 * np.pi * m * _f * _t) for m in (2, 3, 4))
assert tine(_tine, _f)[0] < 0 and tine(_piano, _f)[0] > 0, "tine's null"
assert knock(sum(np.sin(2 * np.pi * m * _f * _t) / m for m in range(1, 8)), _f, 0.0) < -40, "knock's null"
assert max(attack(np.sin(2 * np.pi * _f * _t), _f)) < -100 and attack(_piano, _f)[0] > -20, "attack's null"
assert shimmer(np.exp(-_t / 1.0) * np.sin(2 * np.pi * _f * _t)) < 0.1, "shimmer's null"
assert shimmer(np.exp(-_t / 1.0) * np.sin(2 * np.pi * _f * _t) * (1 + 0.4 * np.sin(2 * np.pi * 0.7 * _t))) > 0.5, "shimmer's null, the other way"

def measure():
    out = {}
    for v in VARIANTS:
        m = {}
        for k in [60] + TOP:
            y = C3.any_piano(v, [(0.0, 3.5, k, 100)], 3.5).sum(axis=1)
            d, r1, n = tine(y, M1.hz(k))
            B = math.exp(0.0926 * k - 13.64) if "stretch" in v and k >= 60 else 10 ** (-4 + 2 * max(0, k - 33) / 75)
            m[str(k)] = {"tine_db_per_s": d, "partials_read": n, "fund_db_per_s": r1, "knock_db": knock(y, M1.hz(k), B) if k >= 72 else None,
                         "shimmer_db": shimmer(y), "attack_db": attack(y, M1.hz(k), B)}
        out[v] = m
        print(v, {k: {a: (round(b, 2) if isinstance(b, float) else b) for a, b in x.items()} for k, x in m.items()}, flush=True)
    out["bensa_fund_db_per_s"] = {"60": 1.1 * 8.686, "96": 9.17 * 8.686}
    return out

if __name__ == "__main__":
    json.dump(measure(), open(os.path.join(HERE, "measures3.json"), "w"), indent=1)
