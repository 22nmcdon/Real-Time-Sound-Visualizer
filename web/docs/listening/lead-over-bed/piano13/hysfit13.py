"""Round 13's 1: the felt's hysteresis, Stulov's three-parameter law F = K (u^p + alpha d(u^p)/dt), fitted to keep each key's contact time.

    python3 web/docs/listening/lead-over-bed/piano13/hysfit13.py      # tables/hr_hys<s>.txt, hysfit13.json

The research (research-brightness.md, A2 and A4): the felt's rate-stiffening steepens a hard blow's pulse more than a soft one's, which
the power law alone cannot. Each key keeps round 12's p (the power law that meets Russell and Rossing's f_max and its exponent) and
takes Stulov's retarded time alpha (fit 1, 248 + 1.83 n - 0.055 n^2 microseconds, key n from A0) scaled by s; its K is then solved
again so its contact at mf (velocity 70) is as long as round 12's - the contact times already meet Askenfelt and Jansson's 4, 2 and
under 1 ms. Fitted at every third key and interpolated (in log K) between, to B5 as the research hammer reaches; under G2 not at all and
easing in to C3, since its first contact there ends on the string's own reflections (no contact time steers K) and the owner settled
the bass a third darker in round 11. Only s is chosen, by the
touch's growth against BiVib's (measured from 40 ms after onset, leaving out the action noise).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common13 as C13
SRC = os.path.join(C13.TABLES, "hr_bs1.txt")

def ramp(key): return min(1.0, max(0.0, (key - 43) / 5.0))     # from G2 to C3: the bass the owner settled keeps its hammer
def alpha(n): return (248 + 1.83 * n - 0.055 * n * n) * 1e-6 * ramp(n + 20)
def rows(): return [[float(x) for x in l.split()] for l in open(SRC) if l.strip()]
def write(name, table):
    with open(os.path.join(C13.TABLES, "hr_%s.txt" % name), "w") as f:
        for r in table: f.write("%d %.6g %.4f %.4g %.5f %.5f\n" % (int(r[0]), r[1], r[2], r[3], r[4], r[5]))
def contact(model, key, vel=70):
    r = C13.probe(model, key, vel); c = r["contacts"]; return (c[0][1] - c[0][0]) if c else None

# ---- the null: with alpha nought the table is the source's, and its contact is the source's to the sample ----
def main():
    base = rows(); out = {}
    for s in [float(x) for x in (sys.argv[1:] or ["0.5", "1", "2"])]:
        name = "hys%g" % s; tab = [list(r) for r in base]
        fitK = {}
        for i in [j for j in list(range(0, len(base), 3)) + [len(base) - 1] if ramp(int(base[j][0])) > 0]:
            key = int(base[i][0]); n = key - 20
            want = contact("r13+hr=bs1+vt=zero", key)
            lo, hi = math.log(0.05), math.log(1.5)
            for _ in range(14):
                mid = 0.5 * (lo + hi); t2 = [list(r) for r in base]; t2[i][1] = base[i][1] * math.exp(mid); t2[i][3] = s * alpha(n); write(name, t2)
                got = contact("r13+hr=%s+vt=zero" % name, key)
                (lo, hi) = (mid, hi) if (got is not None and got > want) else (lo, mid)    # too long a contact: stiffer
            fitK[i] = 0.5 * (lo + hi)
        idx = sorted(fitK); lk = np.interp(range(len(base)), idx, [fitK[i] for i in idx]) * np.array([ramp(int(r[0])) for r in base])
        for i, r in enumerate(tab): r[1] = base[i][1] * math.exp(lk[i]); r[3] = s * alpha(int(r[0]) - 20)
        write(name, tab); out[name] = {"s": s, "log_k_scale": {int(base[i][0]): fitK[i] for i in idx}}
        print(name, {int(base[i][0]): round(math.exp(fitK[i]), 3) for i in idx}, flush=True)
    json.dump(out, open(os.path.join(HERE, "hysfit13.json"), "w"), indent=1)

if __name__ == "__main__":
    t = rows(); write("hyscheck", t)
    a = contact("r13+hr=bs1+vt=zero", 60); b = contact("r13+hr=hyscheck+vt=zero", 60)
    assert a == b, (a, b)
    main()
