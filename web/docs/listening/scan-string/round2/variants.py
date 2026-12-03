"""Variants tried on the way to round 2's laws, on the worst sounds, at the top of the travel."""
import sys, os
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import laws, long as LG
V = {
    "swing-t4": lambda s: dict(laws.LAWS["even"](s), SS_ZC=1.0, SS_SWING="1", SS_SWT=4),
    "swing-c5": lambda s: dict(laws.LAWS["even"](s), SS_ZC=0.5, SS_SWING="1", SS_SWT=2),
    "swing-c3": lambda s: dict(laws.LAWS["even"](s), SS_ZC=0.3, SS_SWING="1", SS_SWT=2),
    "calm-z2": lambda s: dict(laws.LAWS["even"](s), SS_ZC=1.0, SS_ZU=0.8, SS_Z1=0.2),
    "calm-z35": lambda s: dict(laws.LAWS["even"](s), SS_ZC=1.0, SS_ZU=0.8, SS_Z1=0.35),
}
def one(j):
    name, s, x = j
    _, H = LG.run(s, "proto", V[name](x))
    h = H["A"]
    return name, s, x, LG.bands(h, *LG.HOLD1), LG.bands(h, LG.ON2, LG.ON2 + 3)
if __name__ == "__main__":
    names = sys.argv[1:] or list(V)
    jobs = [(nm, s, x) for nm in names for s in ["pad", "fifths", "saw"] for x in (0.7, 0.85, 1.0)]
    with Pool(4) as p:
        for nm, s, x, h, a in p.imap(one, jobs):
            print("%-9s %-7s %.2f  held: swell %6.1f trem %6.1f | after: swell %6.1f trem %6.1f" % (nm, s, x, h["swell"], h["tremolo"], a["swell"], a["tremolo"]), flush=True)
