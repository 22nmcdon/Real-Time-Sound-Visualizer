"""The stock instrument's tables over the long phrase, every frame, at Scan's 256 points: the readings the
open-loop measures drive the string with (round 1's tools/openloop.py did the same over its short phrase)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import long as LG, common as C

def frames(sound, layer="A"):
    path = os.path.join(C.BUILD, "r2frames-%s-%s.f64" % (sound, layer))
    if not os.path.exists(path):
        _, out = C.readings(LG.script(sound, every=True), "stock", None)
        rows = []
        for l in out.splitlines():
            if not l.startswith("table " + layer): continue
            p = l.split()
            rows.append(np.zeros(256) if p[2] == "-" else np.array([float(x) for x in p[3:]])[::2])
        np.array(rows, dtype=np.float64).tofile(path)
    return path

if __name__ == "__main__":
    for s in ["crossed", "pad", "fifths", "saw"]:
        F = np.fromfile(frames(s), dtype=np.float64).reshape(-1, 256)
        P = np.fft.rfft(F, axis=1)[:, 1:65] * 2 / 256
        m = np.abs(P)
        bar = m[0].copy(); nov = []
        a = 1 - np.exp(-1 / 60 / 0.5)
        for row in m:
            nov.append(np.abs(row - bar).sum() / max(bar.sum(), 1e-9)); bar += a * (row - bar)
        nov = np.array(nov)
        t = np.arange(len(nov)) / 60
        def q(t0, t1): s_ = nov[(t >= t0) & (t < t1)]; return "med %.3f p95 %.3f max %.3f" % (np.median(s_), np.percentile(s_, 95), s_.max())
        print(s, "| onset", q(0.2, 1.2), "| hold1", q(3, 20), "| change", q(20.2, 21.2), "| hold2", q(22, 30))
