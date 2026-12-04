"""No clicks under the round-3 laws: round 2's fast phrase and its count (round2/clicks2.py, the core's
measure), today and each law at 50 and 100; the null, (f) at 100 with its table stepped (SS_KICK), must
add clicks.   -> round3/clicks3.json"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "round2"))
import clicks2 as K

if __name__ == "__main__":
    S = ["crossed", "pad", "fifths", "saw"]
    jobs = [(s, "today", 0, 0) for s in S] + [(s, l, x, 0) for s in S for l in ("slow", "spread", "wander", "drift") for x in (0.5, 1.0)]
    jobs += [(s, "drift", 1.0, 300) for s in S]
    with Pool(4) as p: res = p.map(K.one, jobs)
    out = [{"sound": j[0], "law": j[1], "x": j[2], "kick": j[3], "clicks": n} for j, n in res]
    for r in out: print(r)
    json.dump(out, open(os.path.join(HERE, "clicks3.json"), "w"), indent=0)
