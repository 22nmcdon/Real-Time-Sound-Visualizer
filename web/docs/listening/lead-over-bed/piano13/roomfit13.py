"""Round 13's 3: each room's early tail fitted to the research's early energy (only the tail's level is fitted; the taps are geometry).

    python3 web/docs/listening/lead-over-bed/piano13/roomfit13.py     # the tail levels in tables/room_<preset>.txt, roomfit13.json

The research's table C gives D/R and C80 for a whole room, its late hall included; here the hall is the rack's Reverb (the owner's
decision), so the room is held to the early part only: the reflected energy from 2.5 to 80 ms against the direct (0 to 2.5 ms, the
audience's floor in it), which D/R and C80 fix together - E_rev = E_d 10^(-D/R/10), E(0-80) = (E_d + E_rev) C/(1 + C) with C = 10^(C80/10),
the early reflected energy E(0-80) - E_d. Read from the listening point's response to an impulse in the board's sound (the roomir verb:
the rebuilt lid and the room), the tail's level bisected to it. Where the taps alone already carry more, the tail is left at -60 dB and
it is said.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common13 as C13
FS = C13.FS
TARGET = {"living": {"player": (-1.0, 13.0), "audience": (-13.0, 10.5)}, "studio": {"player": (3.4, 14.0), "audience": (-8.6, 10.0)},
          "recital": {"player": (9.5, 13.0), "audience": (-2.6, 4.0)}}      # (D/R, C80) dB, research-room.md table C
MIC = {"player": "", "audience": "+mic=audR"}

def early_db(ir):
    e = (ir ** 2).sum(1); d = e[:int(0.0025 * FS)].sum(); r = e[int(0.0025 * FS):int(0.08 * FS)].sum(); return 10 * math.log10(r / d + 1e-30)
def want_db(dr, c80):
    ed = 1.0; er = ed * 10 ** (-dr / 10); c = 10 ** (c80 / 10); e80 = (ed + er) * c / (1 + c); return 10 * math.log10(max(e80 - ed, 1e-9) / ed)
def set_tail(name, pt, db):
    p = os.path.join(C13.TABLES, "room_%s.txt" % name); L = open(p).read().splitlines()
    L = ["tail %d %.2f" % (pt, db) if l.startswith("tail %d" % pt) else l for l in L]; open(p, "w").write("\n".join(L) + "\n")

# ---- the nulls: a lone impulse has no early reflected energy; the target from D/R +inf is nothing ----
assert early_db(np.array([[1.0, 1.0]] + [[0.0, 0.0]] * 5000)) < -200 and want_db(60, 60) < -50

def main():
    out = {}
    for name, pts in TARGET.items():
        for pt, (dr, c80) in pts.items():
            pi = 2 if pt == "player" else 3; want = want_db(dr, c80); m = "r13+lid12=open+room=%s%s" % (name, MIC[pt])
            set_tail(name, pi, -60); floor = early_db(C13.roomir(m))
            if floor >= want: out["%s %s" % (name, pt)] = {"want_db": want, "got_db": floor, "tail_db": -60, "taps_alone_over": True}; continue
            lo, hi = -60.0, 20.0
            for _ in range(16):
                mid = 0.5 * (lo + hi); set_tail(name, pi, mid); got = early_db(C13.roomir(m)); (lo, hi) = (mid, hi) if got < want else (lo, mid)
            set_tail(name, pi, 0.5 * (lo + hi)); got = early_db(C13.roomir(m))
            out["%s %s" % (name, pt)] = {"want_db": want, "got_db": got, "tail_db": 0.5 * (lo + hi), "taps_alone_db": floor, "taps_alone_over": False}
            print(name, pt, {k: round(v, 2) if isinstance(v, float) else v for k, v in out["%s %s" % (name, pt)].items()}, flush=True)
    json.dump(out, open(os.path.join(HERE, "roomfit13.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
