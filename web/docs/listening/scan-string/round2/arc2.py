"""Round 2's placement, round 1's method (tools/arc.py): each law's path walked in 200 steps of u on each
sound's recorded readings (open loop), the distance each step moves the tables added up, and the knob
placed so every twentieth walks the same distance, averaged over the four sounds.
    python3 round2/arc2.py calm swing   -> round2/arc2.json (u at every twentieth, per law)"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import evenness  # builds openloop against the current sstring.h
import laws
from openloop import frames, BIN

U = [round(k / 200, 4) for k in range(201)]

def arc(sound, env_over):
    env = dict(os.environ); env.update({k: str(v) for k, v in env_over.items()})
    out = subprocess.run([BIN, frames(sound)] + ["0"] + [str(u) for u in U[1:]], check=True, capture_output=True, text=True, env=env).stdout
    d = np.array([float(l.split()[2]) for l in out.splitlines()])
    return np.concatenate([[0], np.cumsum(d)])

if __name__ == "__main__":
    path = os.path.join(HERE, "arc2.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for law in sys.argv[1:]:
        base = {k: v for k, v in laws.LAWS[law + "-path"](0.5).items() if k not in ("SS_S", "SS_UP", "SS_UMAP")}
        A = {s: arc(s, base) for s in ["sine", "saw", "pad", "crossed"]}
        mean = np.mean([a / a[-1] for a in A.values()], axis=0)
        us = np.interp(np.linspace(0, 1, 21), mean, U)
        us[0] = 0.0
        res[law] = [round(float(u), 4) for u in us]
        print(law, "u at every twentieth:", " ".join("%.3f" % u for u in us), flush=True)
    json.dump(res, open(path, "w"))
