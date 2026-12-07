"""Round 10's bass hammer (change 2): the felt fitted in the published ranges, and measured as the diagnostic measured it.

    python3 web/docs/listening/lead-over-bed/piano10/hammer10.py      # tables/hm_*.txt, hammer10.json

A candidate is the felt's exponent p, Stulov's eps and tau0, at A0 to C3 (blended back to today's felt by C4). For each,
the felt's stiffness is bisected key by key so that a strike at 100 touches the strings for Askenfelt and Jansson's time
(piano2's contactTarget: 4 ms to C2, halving by C4) - round 2's fit, kept. Then: the partials within 40 dB of the
strongest in the first 100 ms at 80 (Galembo et al.: a grand's A0 has over a hundred, to 4-5 kHz), and the brightness
from 0.5 to 7 m/s (Russell and Rossing: a hammer's bandwidth as v^0.41, so 2.95 times over that range).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano7", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common10 as C10
import bass7 as B7
import measures4 as M4
FS = C10.FS
KEYS = list(range(21, 61))
PROBE_KEYS = [21, 28, 36, 43, 48, 54, 60]

def target(k):
    if k <= 36: return 4.0
    return 4.0 * 0.5 ** ((k - 36) / 24) if k <= 60 else 2.0 * 0.35 ** ((k - 60) / 48)
def feltP(k):
    if k <= 36: v = 2.3 + (2.5 - 2.3) * (k - 36) / 24
    else: v = 2.3 + (2.5 - 2.3) * (k - 36) / 24
    return min(3.2, max(2.2, v))
FIT_KEYS = [21, 28, 36, 43, 50, 57, 64]; FIT_LOG = [-1.4877, -1.5208, -1.1278, -0.6203, -0.7523, -0.6851, -0.7293]
def fitLog(k): return float(np.interp(k, FIT_KEYS, FIT_LOG))

def blend(k, p, eps, tau):
    """The candidate at and under C3, today's felt by C4 (p from feltP, eps 0.8, tau0 10 us), linear in the key between."""
    w = 1.0 if k <= 48 else max(0.0, (60 - k) / 12)
    return w * p + (1 - w) * feltP(k), w * eps + (1 - w) * 0.8, math.exp(w * math.log(tau) + (1 - w) * math.log(1e-5))

def write(name, rows):
    with open(os.path.join(C10.TABLES, "hm_%s.txt" % name), "w") as f:
        for k, (p, e, t, lg) in sorted(rows.items()): f.write("%d %.4f %.4f %.4g %.5f\n" % (k, p, e, t, lg))

def contact_ms(model, k, vel=100):
    c = C10.probe(model, k, vel)["contacts"]
    return 1000 * (c[-1][1] - c[0][0]) if c else 0.0

def fit(name, p, eps, tau):
    """Bisect each probe key's felt factor to its contact target, interpolate the factor between them, write the table."""
    rows = {k: (*blend(k, p, eps, tau), fitLog(k)) for k in KEYS}
    got = {}
    for k in PROBE_KEYS:
        lo, hi = -6.0, 4.0
        for _ in range(22):
            mid = 0.5 * (lo + hi); rows[k] = (*rows[k][:3], mid); write(name, rows)
            (lo, hi) = (mid, hi) if contact_ms("r10+hm=" + name, k) > target(k) else (lo, mid)
        rows[k] = (*rows[k][:3], 0.5 * (lo + hi))
        got[k] = 0.5 * (lo + hi)
    for k in KEYS: rows[k] = (*rows[k][:3], float(np.interp(k, PROBE_KEYS, [got[j] for j in PROBE_KEYS])))
    write(name, rows)
    return {k: contact_ms("r10+hm=" + name, k) for k in PROBE_KEYS}

def vel_of(speed): return max(1, min(127, round(127 * math.log(speed / 0.25) / math.log(28))))

def measure(model, keys=(21, 24, 28, 36, 43, 48)):
    out = {}
    for k in keys:
        y = C10.any_piano(model, [(0.0, 1.5, k, 80)], 1.5).sum(1)
        n, top = B7.bandwidth(y, B7.hz(k))
        cs = [M4.centroid(C10.any_piano(model, [(0.0, 1.0, k, vel_of(s))], 1.0).sum(1)) for s in (0.5, 7.0)]
        c = C10.probe(model, k, 100)["contacts"]; ff = C10.probe(model, k, 127)["contacts"]; pp = C10.probe(model, k, vel_of(0.5))["contacts"]
        span = lambda c: 1000 * (c[-1][1] - c[0][0]) if c else 0
        out[str(k)] = {"partials_40db": n, "highest_hz": top, "centroid_pp": cs[0], "centroid_ff": cs[1], "bright_ratio": cs[1] / cs[0],
                       "contact_ms_100": span(c), "contact_ms_pp": span(pp), "contact_ms_ff": span(ff)}
    return out

if __name__ == "__main__":
    import sys as _s
    p, eps, tau = float(_s.argv[1]), float(_s.argv[2]), float(_s.argv[3]); name = _s.argv[4]
    print("contact at 100:", {k: round(v, 2) for k, v in fit(name, p, eps, tau).items()})
    for k, v in measure("r10+hm=" + name, keys=(24, 36)).items(): print(k, {a: round(b, 2) for a, b in v.items()})
