"""The even law: the path from a pull of 60 Hz (a frame, the reading within a per cent) to the
prototype's full string, walked in fine steps on each sound's recorded readings; the distance each
step moves the tables (open loop, openloop.cpp, the RMS of the change over the RMS of the tables)
added up along the path; and the knob placed so that every twentieth walks the same distance,
averaged over the four sounds."""
import os, subprocess, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C
from openloop import frames, BIN

U = [round(k / 200, 4) for k in range(201)]
def arc(sound, env_over):
    env = dict(os.environ); env.update(env_over)
    out = subprocess.run([BIN, frames(sound)] + ["0"] + [str(u) for u in U[1:]], check=True, capture_output=True, text=True, env=env).stdout
    d = np.array([float(l.split()[2]) for l in out.splitlines()])
    return np.concatenate([[0], np.cumsum(d)])

if __name__ == "__main__":
    path = {"SS_LAW": "modal", "SS_F0": "60", "SS_TK": "64"}
    A = {s: arc(s, path) for s in ["sine", "saw", "pad", "crossed"]}
    mean = np.mean([a / a[-1] for a in A.values()], axis=0)
    for s, a in A.items(): print(s, "whole path", round(a[-1], 2), "half the distance by u =", U[int(np.searchsorted(a / a[-1], 0.5))])
    # u at each twentieth of the knob
    us = np.interp(np.linspace(0, 1, 21), mean, U)
    print("u(S) at every twentieth:", " ".join("%.3f" % u for u in us))
    json.dump({"U": U, "arcs": {s: list(a) for s, a in A.items()}, "u_of_S": list(us)}, open(os.path.join(C.HERE, "tools", "arc.json"), "w"))
