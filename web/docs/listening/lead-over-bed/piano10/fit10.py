"""Round 10's fits, each written to tables/ (read by the renderer at run time):

- voicing (changes 1, and every change's own at 80): each key's trim at 40, 80 and 110 so it is as loud (BS.1770,
  ungated, 1.5 s) as a cubic in the key fitted to round 8's base at that touch - the register's trend without the one
  point's wolf notes (round 9's target, now at three touches). The renderer interpolates linearly in the velocity.
- the bass's bridge share (change 3): the factor on the bridge's prompt stage, bisected at A0 to C4 until the upper
  partials' first-stage fall (bass8.upper_fall) is Bensa et al.'s, interpolated in the key between.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano8", "piano7", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common10 as C10
C = C10.C
KEYS = np.arange(21, 109)

def lufs(model, k, v): return C.lufs(C10.any_piano(model, [(0.0, 1.5, int(k), int(v))], 1.5))
def target(v):
    """Round 8's base (one point, round 7's best: "r9" in round 9's names) at velocity v, its cubic in the key."""
    base = np.array([lufs("r9", k, v) for k in KEYS])
    return np.polyval(np.polyfit(KEYS, base, 3), KEYS)

def write_vt(name, trims):
    """trims: {velocity: array over KEYS}; a velocity missing is the 80's (a trim at one touch, held at all)."""
    t80 = trims[80]; rows = [(k, trims.get(40, t80)[i], t80[i], trims.get(110, t80)[i]) for i, k in enumerate(KEYS)]
    src = "".join("%d %.4f %.4f %.4f\n" % r for r in rows)
    path = os.path.join(C10.TABLES, "vt_%s.txt" % name)
    if not os.path.exists(path) or open(path).read() != src: open(path, "w").write(src)

def fit_voicing(model, name, vels=(40, 80, 110)):
    """`model` without any voicing (its own "+vt=zero" is added): trims so each key meets the target at each touch."""
    trims = {}
    for v in vels:
        own = np.array([lufs(model + "+vt=zero", k, v) for k in KEYS])
        trims[v] = target(v) - own
    write_vt(name, trims)
    return {v: t.tolist() for v, t in trims.items()}

def write_cs(name, scale):
    src = "".join("%d %.5f\n" % (k, scale(k)) for k in range(21, 61))
    path = os.path.join(C10.TABLES, "cs_%s.txt" % name)
    if not os.path.exists(path) or open(path).read() != src: open(path, "w").write(src)

def fit_share(model, name, keys=(21, 24, 28, 36, 43, 48, 54), floor=0.05):
    """Bisect the bridge's prompt stage at each key (log scale, `floor` to 1) until the upper partials fall as Bensa's;
    C4 keeps today's (1). Where even the floor leaves them faster than Bensa's, the floor is kept and said."""
    import bass8 as B8
    got = {}
    def fall(k, x):
        got[k] = x; write_cs(name, lambda kk: float(np.exp(np.interp(kk, list(got) + [60], [math.log(got[j]) for j in got] + [0.0]))))
        y = C10.any_piano(model + "+cs=" + name, [(0.0, 3.0, k, 80)], 3.0).sum(1)
        return B8.upper_fall(y, B8.hz(k))[0]
    out = {}
    for k in keys:
        lo, hi = math.log(floor), 0.0
        if fall(k, floor) is None: got[k] = 1.0; out[k] = None; continue
        if fall(k, floor) > 1.0: got[k] = floor; out[k] = (floor, fall(k, floor)); continue
        for _ in range(10):
            mid = 0.5 * (lo + hi); f = fall(k, math.exp(mid))
            (lo, hi) = (mid, hi) if f < 1.0 else (lo, mid)
        x = math.exp(0.5 * (lo + hi)); out[k] = (x, fall(k, x))
    ks = sorted(got); write_cs(name, lambda kk: float(np.exp(np.interp(kk, ks + [60], [math.log(got[j]) for j in ks] + [0.0]))))
    return out
