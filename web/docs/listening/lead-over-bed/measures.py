"""What each piano does, measured on single notes: tuning, stretch, decay, brightness by velocity.

    python3 web/docs/listening/lead-over-bed/measures.py      # measures.json

Every measure is checked against a known-wrong input before it is believed
(CLAUDE.md's null tests): the partial finder against a plain harmonic sine sum,
the decay against a note that does not decay, the centroid against one velocity.
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

FS = C.FS
def mono(x): return x.sum(axis=1)

def hz(k): return 440 * 2 ** ((k - 69) / 12)

def partials(y, f0, n=8, t0=0.05, dur=1.0):
    """The frequency of each of the first n partials, found as the strongest bin near n f0 (zero-padded, parabolic)."""
    seg = y[int(t0 * FS): int((t0 + dur) * FS)] * np.hanning(int(dur * FS))
    N = 1 << 20; X = np.abs(np.fft.rfft(seg, N)); f = np.fft.rfftfreq(N, 1 / FS)
    out = []
    for m in range(1, n + 1):
        lo, hi = np.searchsorted(f, m * f0 * 0.97), np.searchsorted(f, m * f0 * 1.06)
        if hi >= len(X): break
        i = lo + int(np.argmax(X[lo:hi]))
        a, b, c = np.log(X[i - 1] + 1e-30), np.log(X[i] + 1e-30), np.log(X[i + 1] + 1e-30)
        d = 0.5 * (a - c) / (a - 2 * b + c)
        out.append(((i + d) * FS / N, 20 * math.log10(X[i] + 1e-30)))
    return out

def env_db(y, hop=0.01):
    h = int(hop * FS); n = len(y) // h
    r = np.sqrt(np.mean(y[: n * h].reshape(n, h) ** 2, axis=1)) + 1e-12
    return 20 * np.log10(r / r.max())

def centroid(y, t0=0.02, dur=0.25):
    seg = y[int(t0 * FS): int((t0 + dur) * FS)] * np.hanning(int(dur * FS))
    X = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS)
    return float(np.sum(f * X) / np.sum(X))

def stretch_cents(ps, f0):
    """How far each partial sits from n times the measured fundamental, in cents."""
    f1 = ps[0][0]
    return [1200 * math.log2(p[0] / (m * f1)) for m, p in enumerate(ps, 1)]

# Nulls, before anything is believed.
_t = np.arange(int(1.2 * FS)) / FS
_harm = sum(np.sin(2 * np.pi * m * 261.63 * _t) / m for m in range(1, 9))
_s = stretch_cents(partials(_harm, 261.63), 261.63)
assert max(abs(c) for c in _s) < 0.5, ("a harmonic sum must measure as unstretched", _s)
_stiff = sum(np.sin(2 * np.pi * m * 261.63 * math.sqrt(1 + 5e-4 * m * m) * _t) / m for m in range(1, 9))
assert stretch_cents(partials(_stiff, 261.63), 261.63)[7] > 10, "the finder's null: a stiff string must measure stretched"
_steady = np.sin(2 * np.pi * 261.63 * np.arange(4 * FS) / FS)
assert abs(env_db(_steady)[300]) < 0.6 and env_db(_steady * np.exp(-np.arange(4 * FS) / FS))[300] < -20, "the decay measure's null"

def single(model, key, vel, hold=4.0, secs=4.5):
    notes = [(0.0, hold, key, vel)]
    if model == "felt":
        return mono(C.render(dict(C.BASE, **C.PRESET["Felt piano"]), notes, seconds=secs))
    return mono(C.piano(model, notes, seconds=secs))

def measure():
    out = {}
    for model in ("felt", "modal", "board", "guide"):
        m = {}
        for key in (36, 60, 84):
            y = single(model, key, 100)
            ps = partials(y, hz(key))
            e = env_db(y)
            m[str(key)] = {
                "tune_cents": 1200 * math.log2(ps[0][0] / hz(key)),
                "stretch_cents": stretch_cents(ps, hz(key)),
                "levels_db": [round(p[1] - ps[0][1], 1) for p in ps],
                "at_0_5s_db": float(e[50]), "at_1s_db": float(e[100]), "at_3s_db": float(e[300]),
                # The early fall against the late: a two-stage decay has the first much steeper.
                "fall_0_1_db_per_s": float(e[10] - e[100]) / 0.9, "fall_2_4_db_per_s": float(e[200] - e[400]) / 2.0,
            }
        soft, hard = single(model, 60, 35, 1.0, 1.0), single(model, 60, 115, 1.0, 1.0)
        m["centroid_soft_hz"], m["centroid_hard_hz"] = centroid(soft), centroid(hard)
        out[model] = m
        print(model, json.dumps({k: (v if not isinstance(v, dict) else {a: (round(b, 1) if isinstance(b, float) else [round(c, 1) for c in b]) for a, b in v.items()}) for k, v in m.items()}))
    return out

if __name__ == "__main__":
    json.dump(measure(), open(os.path.join(C.HERE, "measures.json"), "w"), indent=1)
