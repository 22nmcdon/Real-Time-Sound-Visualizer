"""Round 14's 1: the hammer lighter by key, its felt's K solved again so each key keeps its contact time at mf.

    python3 web/docs/listening/lead-over-bed/piano14/lighter14.py      # tables/hr_lt<tag>.txt, lighter14.json

diag14.py found where brightness stops growing with touch: not the map from velocity to speed (45 to 100 is 4.3 times the speed,
the research's 2.5 to 4 a little short of it), and not the strings (the bridge grows within 2 dB of the hammer's force above 2 kHz),
but the hammer's force itself. Round 12's research hammer is heavy for its felt (its masses are PASP's, two to three times Chaigne
and Askenfelt's), so above about 1 m/s the strings, not the felt, end the contact: it shortens only 16 per cent from 0.8 to 3.5 m/s
(the research's 1.5 times, pp to ff), and the pulse's shape stops changing. A lighter head on a softer felt, the contact at mf held,
is the felt's regime again. The exponent was tried the same way (2.5 to 3.5: the growth fell) and round 13 tried the felt's
hysteresis (no growth).

The mass scale is three numbers, at C3, C4 and C5 (log-linear between, held above C5 to B5, where the research hammer ends; from G2
to C3 it eases in, as round 13's did, since the owner settled the bass), chosen so the player's share above 2 kHz from 40 ms grows as
BiVib's does from velocity 45 to 100 (numbers only, measured in round 13). K is solved at every third key and interpolated in log.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common14 as C14
SRC = os.path.join(C14.TABLES, "hr_bs1.txt")
M0 = "r14+vt=g4+-room=studio"

def rows(): return [[float(x) for x in l.split()] for l in open(SRC) if l.strip()]
def write(name, table):
    with open(os.path.join(C14.TABLES, "hr_%s.txt" % name), "w") as f:
        for r in table: f.write("%d %.6g %.4f %.4g %.5f %.5f\n" % (int(r[0]), r[1], r[2], r[3], r[4], r[5]))
def contact(model, key, vel=70):
    c = C14.probe(model, key, vel)["contacts"]; return (c[0][1] - c[0][0]) if c else None
def scale_at(key, s3, s4, s5):
    if key <= 43: return 1.0
    if key < 48: return math.exp(math.log(s3) * (key - 43) / 5.0)
    if key <= 60: return math.exp(math.log(s3) + (math.log(s4) - math.log(s3)) * (key - 48) / 12.0)
    if key <= 72: return math.exp(math.log(s4) + (math.log(s5) - math.log(s4)) * (key - 60) / 12.0)
    return s5

def make(name, s3, s4, s5):
    base = rows(); fitK = {}
    want = {int(r[0]): None for r in base}
    idx = [j for j in list(range(0, len(base), 3)) + [len(base) - 1] if scale_at(int(base[j][0]), s3, s4, s5) != 1.0]
    for i in idx:
        key = int(base[i][0]); ms = scale_at(key, s3, s4, s5); w = contact(M0 + "+hr=bs1", key)
        lo, hi = math.log(1e-3), math.log(2.0)
        for _ in range(18):
            mid = 0.5 * (lo + hi); t = [list(r) for r in base]; t[i][1] = base[i][1] * math.exp(mid); t[i][4] = base[i][4] * ms; write(name, t)
            g = contact(M0 + "+hr=" + name, key); (lo, hi) = (mid, hi) if (g is not None and g > w) else (lo, mid)
        fitK[i] = 0.5 * (lo + hi)
    pts = sorted(fitK); tab = [list(r) for r in base]
    for i, r in enumerate(tab):
        key = int(r[0]); ms = scale_at(key, s3, s4, s5)
        if ms == 1.0: continue
        lk = float(np.interp(i, pts, [fitK[j] for j in pts]))
        if key < 48: lk *= (key - 43) / 5.0          # eases in from G2, as the mass does
        r[1] = base[i][1] * math.exp(lk); r[4] = base[i][4] * ms
    write(name, tab)
    return {int(base[i][0]): math.exp(fitK[i]) for i in pts}

if __name__ == "__main__":
    # the null: a scale of one everywhere writes round 13's table, and its contact is round 13's to the sample
    write("ltcheck", rows()); assert contact(M0 + "+hr=bs1", 60) == contact(M0 + "+hr=ltcheck", 60)
    s3, s4, s5 = (float(a) for a in sys.argv[1:4]); name = sys.argv[4]
    k = make(name, s3, s4, s5); os.remove(os.path.join(C14.TABLES, "hr_ltcheck.txt"))
    out = json.load(open(os.path.join(HERE, "lighter14.json"))) if os.path.exists(os.path.join(HERE, "lighter14.json")) else {}
    out[name] = {"scale": [s3, s4, s5], "k_scale": k}; json.dump(out, open(os.path.join(HERE, "lighter14.json"), "w"), indent=1)
    print(name, {a: round(b, 3) for a, b in k.items()}, flush=True)
