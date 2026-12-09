"""Round 19's 3: part-pedalling's three stages (Lehtonen, Askenfelt and Valimaki 2009), measured on a key struck ff and let go at 0.4 s with
the pedal at a fixed depth. The envelope in 20 ms frames (no room); the release level; the fall over the first 0.3 s after it (dB/s, the
damper-string interaction where there is one); the fall from 1 to 2 s after (dB/s, the final free vibration); and the level at 1 s
after, against the release (where the final free vibration starts).
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FS = 48000
def stages(x, rel=0.4):
    s = x.sum(1) if x.ndim == 2 else x; fr = int(0.02 * FS)
    e = np.array([10 * math.log10(np.mean(s[i:i + fr] ** 2) + 1e-30) for i in range(0, len(s) - fr, fr)]); r = int(rel / 0.02)
    return {"first": float((e[r + 15] - e[r]) / 0.3), "late": float((e[r + 100] - e[r + 50]) / 1.0), "at1": float(e[r + 50] - e[r])}
_t = np.arange(4 * FS) / FS; _env = np.where(_t < 0.4, 1.0, np.where(_t < 0.7, 10 ** (-40 * (_t - 0.4) / 20), 10 ** (-12 / 20) * 10 ** (-5 * (_t - 0.7) / 20)))
_q = stages(np.sin(2 * np.pi * 98 * _t) * _env)
assert abs(_q["first"] + 40) < 3 and abs(_q["late"] + 5) < 1, _q    # the null: a synthetic three-stage decay reads its own rates
