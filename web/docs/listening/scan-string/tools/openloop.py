"""The open-loop ladder: openloop.cpp on each sound's recorded readings, under each law."""
import os, subprocess, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C, laws
from tables import tables

XS = [round(k / 20, 2) for k in range(21)]
BIN = os.path.join(C.BUILD, "openloop")

def frames(sound):
    """The stock instrument's tables for the sound, every frame, at 256 points: its readings, up to the
    peak's scale and the mean, neither of which a table keeps."""
    path = os.path.join(C.BUILD, "frames-%s.f64" % sound)
    if not os.path.exists(path):
        L, end = C.script(sound)
        L = L[:2] + [["every", 1 / 60, "table"]] + L[2:]
        _, out = C.readings(L, "stock", None)
        rows = [np.array([float(x) for x in l.split()[3:]])[::2] for l in out.splitlines() if l.startswith("table A") and l.split()[2] != "-"]
        np.array(rows, dtype=np.float64).tofile(path)
    return path

def ladder(sound, law):
    env = dict(os.environ); env.update({k: str(v) for k, v in (laws.LAWS[law](0.5) or {}).items() if k != "SS_S"})
    out = subprocess.run([BIN, frames(sound)] + [str(x) for x in XS], check=True, capture_output=True, text=True, env=env).stdout
    return [float(l.split()[1]) for l in out.splitlines()]

if __name__ == "__main__":
    res = {}
    for law in sys.argv[1:]:
        for snd in ["sine", "saw", "pad", "crossed"]:
            r = ladder(snd, law); res.setdefault(law, {})[snd] = r
            print(law.ljust(5), snd.ljust(8), " ".join("%6.1f" % v for v in r))
    json.dump(res, open(os.path.join(C.HERE, "tools", "openloop.json"), "w"))
