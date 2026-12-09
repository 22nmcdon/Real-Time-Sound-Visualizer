"""Round 16's loudness voicing: round 15's (voice15.py) - round 10's fit, then damped passes each taking 0.7 of what is left, at most
6 dB a key, four passes - with each pass's keys rendered four at a time.

    python3 web/docs/listening/lead-over-bed/piano16/voice16.py MODEL NAME     # tables/vt_NAME.txt
"""
import os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common23 as C16
import fit10 as F
F.C10 = C16
def _l(a): m, k, v = a; return F.lufs(m, k, v)
def lufs_all(model, v):
    with ProcessPoolExecutor(4) as E: return np.array(list(E.map(_l, [(model, int(k), v) for k in F.KEYS])))
_T = {}
def target(v):
    if v not in _T: _T[v] = F.target(v)
    return _T[v]
def fit(model, name, passes=4, vels=(40, 80, 110)):
    trims = {v: target(v) - lufs_all(model + "+vt=zero", v) for v in vels}; F.write_vt(name, trims)
    for p in range(passes):
        for v in vels:
            got = lufs_all(model + "+vt=" + name, v)
            trims[v] = trims[v] + np.clip(0.7 * (target(v) - got), -6, 6); F.write_vt(name, trims)
            print(name, "pass", p, "velocity", v, "worst left %.1f dB" % np.max(np.abs(target(v) - got)), flush=True)
    return {v: float(np.max(np.abs(lufs_all(model + "+vt=" + name, v) - target(v)))) for v in vels}
if __name__ == "__main__":
    print(fit(sys.argv[1], sys.argv[2]))

def refine(model, name, passes=3, vels=(40, 80, 110)):
    """More damped passes from the table as it stands (a fit whose four passes left more than a decibel)."""
    rows = [l.split() for l in open(os.path.join(C16.TABLES, "vt_%s.txt" % name))]
    trims = {v: np.array([float(r[1 + i]) for r in rows]) for i, v in enumerate(vels)}
    for p in range(passes):
        for v in vels:
            got = lufs_all(model + "+vt=" + name, v)
            trims[v] = trims[v] + np.clip(0.7 * (target(v) - got), -6, 6); F.write_vt(name, trims)
            print(name, "refine", p, "velocity", v, "worst left %.1f dB" % np.max(np.abs(target(v) - got)), flush=True)
    return {v: float(np.max(np.abs(lufs_all(model + "+vt=" + name, v) - target(v)))) for v in vels}
