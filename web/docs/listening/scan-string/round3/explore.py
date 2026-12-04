"""Round 3's search: any law (laws.py's name, or a raw environment as JSON) at any knob on the four sounds,
the three measures while the first chord is held and round 2's bands, printed and kept in explore.json.

    python3 round3/explore.py today calm:0.7 even:0.4,0.7,1 '{"SS_LAW":"modal","SS_S":1,...}'
"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "round2"))
import long as LG, long3 as L3, laws

SOUNDS = ["crossed", "pad", "fifths", "saw"]
STORE = os.path.join(HERE, "explore.json")

def one(job):
    sound, name, env = job
    _, H = LG.run(sound, "proto" if env else "stock", env)
    m1 = L3.merged([L3.measures(h, *L3.HOLD1) for h in H.values()])
    m2 = L3.merged([L3.measures(h, *L3.HOLD2) for h in H.values()])
    return {"sound": sound, "name": name, "env": env, "hold1": m1, "hold2": m2}

def jobs(args):
    out = []
    for a in args:
        if a == "today": out += [(s, "today", None) for s in SOUNDS]
        elif a.startswith("{"):
            e = json.loads(a); nm = e.pop("NAME", a); out += [(s, nm, e) for s in SOUNDS]
        else:
            law, xs = a.split(":")
            for x in xs.split(","): out += [(s, "%s:%s" % (law, x), laws.env(law, float(x))) for s in SOUNDS]
    return out

def show(r):
    m = r["hold1"]
    return "%-7s %-26s motion %6.1f swell %6.1f trem %6.1f share %3d%% acf %4.2f@%-5s peak %5.1f@%-5s pulse %5.1f@%-5s| held2 motion %6.1f trem %6.1f acf %4.2f" % (
        r["sound"], r["name"][:26], m["motion"], m["swell"], m["tremolo"], m["share"], m["acf"], m["acf_lag"], m["peak"], m["peak_hz"], m["pulse"], m["pulse_hz"],
        r["hold2"]["motion"], r["hold2"]["tremolo"], r["hold2"]["acf"])

if __name__ == "__main__":
    J = jobs(sys.argv[1:])
    with Pool(4) as p: res = p.map(one, J)
    old = json.load(open(STORE)) if os.path.exists(STORE) else []
    key = lambda r: (r["sound"], r["name"])
    have = {key(r): r for r in old}; have.update({key(r): r for r in res})
    json.dump(list(have.values()), open(STORE, "w"), default=float)
    for r in sorted(res, key=lambda r: (r["name"], SOUNDS.index(r["sound"]))): print(show(r))
