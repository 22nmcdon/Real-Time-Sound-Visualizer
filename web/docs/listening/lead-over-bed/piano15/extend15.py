"""Round 15's 3: the lighter hammer carried on from C6 to C8 (tables/hr_lt15.txt, extend15.json).

    python3 web/docs/listening/lead-over-bed/piano15/extend15.py

Round 14's lighter hammer (lighter14.py) was the research hammer's table, A0 to B5, its mass scaled; from C6 up the old fitted
hammer played on, about twice as heavy as B5's (6.7 g against 3.5), and C6's attack thumped 6 dB over its neighbours'. Here the
table goes on to C8: the mass B5's times the fitted hammer's own fall from B5 up (hammerMassFit), the felt's exponent on the
research hammer's slope from C5 to B5 (held at 3.2 at most), the strike point the instrument's own (strikeAt), and K solved at every
third key (interpolated in log between) so that each key keeps the contact time it has now at velocity 70.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common15 as C15
SRC = os.path.join(C15.TABLES, "hr_lt14.txt"); M0 = "r15+vt=b15+-room=studio14+-rm14"
def mass_fit(k): n = k - 20; return (11.074 - 0.074 * n + 0.0001 * n * n) * 1e-3
def strike_at(k): return 0.122 - 0.05 * min(max(k - 21, 0), 87) / 87.0
def rows(): return [[float(x) for x in l.split()] for l in open(SRC) if l.strip()]
def write(name, table):
    with open(os.path.join(C15.TABLES, "hr_%s.txt" % name), "w") as f:
        for r in table: f.write("%d %.6g %.4f %.4g %.5f %.5f\n" % (int(r[0]), r[1], r[2], r[3], r[4], r[5]))
def contact(model, key, vel=70):
    c = C15.probe(model, key, vel)["contacts"]; return (c[0][1] - c[0][0]) if c else None
def main():
    base = rows(); last = base[-1]; b72 = [r for r in base if int(r[0]) == 72][0]
    slope = (last[2] - b72[2]) / (last[0] - 72); kslope = math.log(last[1] / b72[1]) / (last[0] - 72)
    new = []
    for k in range(int(last[0]) + 1, 109):
        new.append([k, last[1] * math.exp(kslope * (k - last[0])), min(3.2, last[2] + slope * (k - last[0])), 0.0, last[4] * mass_fit(k) / mass_fit(int(last[0])), strike_at(k)])
    want = {r[0]: contact(M0 + "+hr=lt14", int(r[0])) for r in new}
    pts = [i for i in range(0, len(new), 3)] + [len(new) - 1]; fit = {}
    for i in pts:
        k = int(new[i][0]); lo, hi = math.log(1e-3), math.log(1e3)
        for _ in range(22):
            mid = 0.5 * (lo + hi); t = [list(r) for r in new]; t[i][1] = new[i][1] * math.exp(mid); write("lt15", base + t)
            g = contact(M0 + "+hr=lt15", k); (lo, hi) = (mid, hi) if (g is not None and g > want[new[i][0]]) else (lo, mid)
        fit[i] = 0.5 * (lo + hi)
    idx = sorted(fit)
    for i, r in enumerate(new): r[1] = r[1] * math.exp(float(np.interp(i, idx, [fit[j] for j in idx])))
    write("lt15", base + new)
    got = {int(r[0]): contact(M0 + "+hr=lt15", int(r[0])) for r in new}
    out = {"rows": new, "contact_want": {int(k): v for k, v in want.items()}, "contact_got": got}
    json.dump(out, open(os.path.join(HERE, "extend15.json"), "w"), indent=1)
    print({int(r[0]): (round(r[4] * 1e3, 2), round(want[r[0]] * 1e3, 3) if want[r[0]] else None, round(got[int(r[0])] * 1e3, 3) if got[int(r[0])] else None) for r in new})
if __name__ == "__main__":
    write("lt14check", rows()); assert contact(M0 + "+hr=lt14", 70) == contact(M0 + "+hr=lt14check", 70); os.remove(os.path.join(C15.TABLES, "hr_lt14check.txt"))
    main()
