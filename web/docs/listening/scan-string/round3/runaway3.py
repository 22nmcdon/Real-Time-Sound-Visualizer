"""Nothing runs away: one chord held 90 s at full under each round-3 law, the tables' motion and their
size in 15 s windows, which must not grow; the null, the string at a slightly negative damping
(SS_Z1 = -0.02, each mode's swing growing), must grow.   -> round3/runaway3.json"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "round2"))
import common as C, laws, long as LG, long3 as L3

HOLD = 90.0
def script(sound):
    a, _ = LG.CHORDS.get(sound, LG.CHORDS["default"])
    L = [["make", C.FS, C.code_of(dict(C.SOUND[sound][1]))], ["every", 1 / LG.FPS, "table"]]
    L += [["to", 0.2]] + [["midi", 0x90, n, 85] for n in a] + [["to", 0.2 + HOLD]] + [["midi", 0x80, n, 0] for n in a] + [["to", HOLD + 1]]
    return L

def one(job):
    sound, law, over = job
    env = dict(laws.env(law, 1.0), **over)
    _, out = C.readings(script(sound), "proto", env)
    H = LG.levels(out, "A")
    win = [(t, t + 15) for t in range(2, int(HOLD) - 14, 15)]
    return {"sound": sound, "law": law, "null": bool(over),
            "motion": [L3.measures(H, a, b)["motion"] for a, b in win],
            "size": [round(L3.db(float(np.mean((H[int(a * 60):int(b * 60), :16] ** 2).sum(1)))), 1) for a, b in win]}

if __name__ == "__main__":
    S = ["crossed", "pad", "fifths", "saw"]
    jobs = [(s, l, {}) for s in S for l in ("slow", "spread", "wander", "drift")] + [(s, "drift", {"SS_Z1": -0.02, "SS_ZHZ": 0, "SS_ZC": 0}) for s in S]
    with Pool(4) as p: res = p.map(one, jobs)
    for r in res: print(r, flush=True)
    json.dump(res, open(os.path.join(HERE, "runaway3.json"), "w"), indent=0)
