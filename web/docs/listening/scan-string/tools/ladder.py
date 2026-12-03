"""Every twentieth of the knob on each sound, under a named law: measures.py's numbers, kept in ladder-<law>.json."""
import json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C, measures as M
import laws

XS = [round(k / 20, 2) for k in range(21)]
SOUNDS = ["sine", "saw", "pad", "crossed"]

def one(job):
    law, sound, s = job
    L, end = C.script(sound)
    env = laws.env(law, s)
    return job, C.render(L, "proto" if env else "stock", env)

def run(law, nudge=1e-4):
    jobs = [(law, snd, s) for snd in SOUNDS for s in XS] + [(law, snd, s + nudge) for snd in SOUNDS for s in (0.05, 0.5, 0.95)]
    with Pool(4) as p:
        got = dict(p.map(one, jobs))
    out = {}
    for snd in SOUNDS:
        L, end = C.script(snd)
        dry = got[(law, snd, 0.0)]
        rows = []
        for i, s in enumerate(XS):
            y = got[(law, snd, s)]
            r = {"x": s, **M.stats(y, 0.2, end)}
            if i:
                prev = got[(law, snd, XS[i - 1])]
                r.update(diff=M.diff_db(y, prev, dry, 0.2, end), colour=M.colour_dist(y, prev, 0.2, end))
            rows.append(r)
        floors = []
        for s in (0.05, 0.5, 0.95):
            a, b = got[(law, snd, s)], got[(law, snd, s + nudge)]
            floors.append({"x": s, "diff": M.diff_db(a, b, dry, 0.2, end), "colour": M.colour_dist(a, b, 0.2, end),
                           "stats": M.stats(b, 0.2, end)})
        out[snd] = {"rows": rows, "floors": floors}
    json.dump(out, open(os.path.join(C.HERE, "tools", "ladder-%s.json" % law), "w"), indent=1)
    return out

if __name__ == "__main__":
    for law in sys.argv[1:]:
        res = run(law)
        for snd, v in res.items():
            print(law, snd)
            for r in v["rows"]: print("  ", r)
            for f in v["floors"]: print("   floor", f)
