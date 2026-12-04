"""Round 4's placement of String, round 2's method (round2/arc2.py): the path walked in 200 steps of u on
each sound's own recorded readings (open loop), the distance each step moves the tables added up, and
the knob placed so every twentieth walks the same distance, averaged over the four sounds; at Pace's
default. Then the ladder: each twentieth's step, as placed, in dB.
    python3 round4/arc4.py [SL_field=value ...]   -> round4/arc4.json"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import build4
from openloop import frames

SOUNDS = ["sine", "saw", "pad", "crossed"]
U = [k / 200 for k in range(201)]
IDENT = ",".join("%g" % (k / 20) for k in range(21))
PACE = 0.44

def call(sound, xs, env_over, pace=PACE, col=2):
    exe = build4.build()["openloop4"]
    env = dict(os.environ); env.update(env_over)
    out = subprocess.run([exe, frames(sound), str(pace)] + ["%.6f" % x for x in xs], check=True, capture_output=True, text=True, env=env).stdout
    return [float(l.split()[col]) for l in out.splitlines()]

def arc(sound, law):
    d = np.array(call(sound, U, dict(law, SL_place=IDENT)))
    return np.concatenate([[0], np.cumsum(d)])

def place(law, n1=None):
    """Every twentieth the same distance; or, with n1, the path's first leg (to SL_leg) over the first n1
    twentieths and the second over the rest, each leg's twentieths the same distance within it."""
    A = {s: arc(s, law) for s in SOUNDS}
    if n1 is None:
        mean = np.mean([a / a[-1] for a in A.values()], axis=0)
        us = np.interp(np.linspace(0, 1, 21), mean, U)
    else:
        leg = float(law.get("SL_leg", 0.3)); j = int(round(leg * 200))
        m1 = np.mean([a[:j + 1] / a[j] for a in A.values()], axis=0)
        m2 = np.mean([(a[j:] - a[j]) / (a[-1] - a[j]) for a in A.values()], axis=0)
        us = np.concatenate([np.interp(np.linspace(0, 1, n1 + 1), m1, U[:j + 1]),
                             np.interp(np.linspace(0, 1, 21 - n1), m2, U[j:])[1:]])
    us[0] = 0.0; us[-1] = 1.0
    return [round(float(u), 4) for u in us]

def ladder(law, place_, pace=PACE):
    e = dict(law, SL_place=",".join("%g" % u for u in place_))
    return {s: call(s, [k / 20 for k in range(21)], e, pace, col=1) for s in SOUNDS}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("n1=")]
    n1 = [int(a[3:]) for a in sys.argv[1:] if a.startswith("n1=")]
    law = dict(a.split("=", 1) for a in args)
    p = place(law, n1[0] if n1 else None)
    print("place", " ".join("%.3f" % u for u in p))
    L = ladder(law, p)
    for s, r in L.items(): print(s.ljust(8), "smallest %6.1f largest %6.1f spread %5.1f |" % (min(r), max(r), max(r) - min(r)), " ".join("%5.1f" % v for v in r))
    path = os.path.join(HERE, "arc4.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old[" ".join(sys.argv[1:]) or "default"] = {"place": p, "ladder": L}
    json.dump(old, open(path, "w"), indent=1)
