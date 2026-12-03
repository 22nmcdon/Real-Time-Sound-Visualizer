"""The Scan tables a render plays, every frame: their harmonics' magnitudes over time."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C, laws

def tables(sound, env, every=1 / 60, layer="A"):
    L, end = C.script(sound)
    L = L[:2] + [["every", every, "table"]] + L[2:]
    _, out = C.readings(L, "proto" if env else "stock", env)
    H = []
    for line in out.splitlines():
        if line.startswith("table " + layer) and line.split()[2] != "-":
            v = np.array([float(x) for x in line.split()[3:]])
            H.append(np.abs(np.fft.rfft(v))[1:65] * 2 / len(v))
        elif line.startswith("table " + layer): H.append(np.zeros(64))
    return np.array(H)

if __name__ == "__main__":
    snd = sys.argv[1]
    for s in [0, 0.05, 0.25, 0.5, 1.0]:
        H = tables(snd, laws.env("modal", s))
        hold = H[int(2.2 * 60):]
        m = hold.mean(0)
        cen = (m * np.arange(1, 65)).sum() / m.sum()
        print("S %.2f  harmonics 1-8 %s  centroid %.2f  above 8: %.3f" % (s, np.round(m[:8], 3), cen, m[8:].sum() / m.sum()))
