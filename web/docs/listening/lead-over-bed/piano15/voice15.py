"""Round 15's loudness voicing: round 10's fit (fit10.fit_voicing, one pass: each key measured with no trim, its trim the target less
what it measured), then passes that measure each key with its fitted trims and take up what is left. With round 15's 3 a key's thump
takes its neighbours' trim, so a key's loudness no longer moves one for one with its own; one pass left A3 10 dB under its neighbours."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8"): sys.path.insert(0, os.path.join(LOB, d))
import common15 as C15
import fit10 as F
F.C10 = C15
def fit(model, name, passes=4, vels=(40, 80, 110)):
    """Each pass takes up 0.7 of what is left, at most 6 dB a key: a quiet note's gated loudness moves more than one for one with its
    level (A3 at 40 gained 11 dB for 5), so a full step overshoots."""
    t = F.fit_voicing(model, name, vels); trims = {v: np.array(t[v]) for v in vels}
    for p in range(passes):
        for v in vels:
            got = np.array([F.lufs(model + "+vt=" + name, k, v) for k in F.KEYS])
            trims[v] = trims[v] + np.clip(0.7 * (F.target(v) - got), -6, 6)
            F.write_vt(name, trims)
            print("pass", p, "velocity", v, "worst left %.1f dB" % np.max(np.abs(F.target(v) - got)), flush=True)
    left = {v: float(np.max(np.abs(np.array([F.lufs(model + "+vt=" + name, k, v) for k in F.KEYS]) - F.target(v)))) for v in vels}
    return left
if __name__ == "__main__":
    print(fit(sys.argv[1], sys.argv[2]))
