"""Each law at each knob, three realisations (the knob nudged by a ten-thousandth, which round 2 found
no listener can hear but which the closed loop takes down another path), the measures averaged:
motion, swell and tremolo as powers, the share from them, the regularity as means.
    python3 round3/avg.py LAW... [--x 0.4,0.7,1]   -> round3/avg.json"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import explore as E, long3 as L3, laws

NUDGE = [0, 1e-4, 2e-4]
STORE = os.path.join(HERE, "avg.json")

def mean(ms):
    p = lambda k: np.mean([10 ** (m[k] / 10) for m in ms])
    sw, tr = p("swell"), p("tremolo")
    out = {"motion": round(L3.db(sw + tr), 1), "swell": round(L3.db(sw), 1), "tremolo": round(L3.db(tr), 1),
           "share": round(100 * sw / (sw + tr))}
    for k in ("acf", "pulse", "peak"):
        v = [m[k] for m in ms]; out[k] = round(float(np.mean(v)), 2); out[k + "_sd"] = round(float(np.std(v)), 2)
    out["pulse_hz"] = [m["pulse_hz"] for m in ms]
    return out

def jobs(names, xs):
    J = []
    for n in names:
        if n == "today": J += [(s, "today", None) for s in E.SOUNDS]; continue
        for x in xs:
            for d in NUDGE: J += [(s, "%s:%g:%g" % (n, x, d), laws.env(n, x + d)) for s in E.SOUNDS]
    return J

if __name__ == "__main__":
    xs = [0.4, 0.7, 1.0]
    args = sys.argv[1:]
    if "--x" in args:
        i = args.index("--x"); xs = [float(v) for v in args[i + 1].split(",")]; args = args[:i] + args[i + 2:]
    with Pool(4) as p: res = p.map(E.one, jobs(args, xs))
    old = json.load(open(STORE)) if os.path.exists(STORE) else {}
    groups = {}
    for r in res:
        parts = r["name"].split(":")
        key = "today" if parts[0] == "today" else "%s:%s" % (parts[0], parts[1])
        groups.setdefault((r["sound"], key), []).append(r)
    for (s, key), rs in sorted(groups.items(), key=lambda g: (g[0][1], E.SOUNDS.index(g[0][0]))):
        old.setdefault(key, {})[s] = {h: mean([r[h] for r in rs]) for h in ("hold1", "hold2")}
        m = old[key][s]["hold1"]
        print("%-12s %-8s motion %6.1f trem %6.1f share %3d%%  acf %.2f±%.2f  pulse %5.1f±%.1f %s" % (
            key, s, m["motion"], m["tremolo"], m["share"], m["acf"], m["acf_sd"], m["pulse"], m["pulse_sd"], m["pulse_hz"]), flush=True)
    json.dump(old, open(STORE, "w"), default=float)
