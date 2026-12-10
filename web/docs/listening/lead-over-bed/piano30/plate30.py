"""Round 30's (3): the listener averaged over a small area - round 11's listening points (piano11/plate11.py) with each ear, or each
microphone, a small sphere instead of a point, written as tables/mic_<point>A<cm>.txt.

    python3 web/docs/listening/lead-over-bed/piano30/plate30.py      # tables/mic_playerA<r>.txt, mic_audA<r>.txt for r = 5, 10 cm

The same Rayleigh integral over the same board (round 9's plate model, round 11's shapes, the same draws), for the same board as the shipped
tables (round 11's "r11+vt=zero+rad=sg": the same 256 modes and losses as today's base, the level of each from its own gm, as those were
made). At each receiver, the complex pressures at the points of a cubic grid filling a sphere of radius r (spacing r/2, 33 points) are
averaged: an extended receiver, as a diaphragm of that size is, which smooths the sharp spatial zeros the single point has. The levels
are then set exactly as plate11 sets them - each mode's band (a third of an octave) to the board's own law over the six receivers, each
point's mono sum to the base's white-noise power - so a band's tone is kept and what changes is how the modes within it add at the ears.

The null: at r = 0 the tables must be the shipped ones (piano25/tables/mic_playerR.txt and mic_audR.txt) to the last written digit.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano11")); sys.path.insert(0, os.path.join(LOB, "piano9"))
import common11 as C11
import plate11 as P11
OUT = os.path.join(HERE, "tables"); os.makedirs(OUT, exist_ok=True)
def cluster(r):
    if r == 0: return [(0.0, 0.0, 0.0)]
    s = r / 2; g = np.arange(-2, 3) * s
    return [(x, y, z) for x in g for y in g for z in g if x * x + y * y + z * z <= r * r + 1e-12]
def weights(model, r, tag):
    modes = C11.info("modes", model); f = np.array(modes["f"]); eta = np.array(modes["eta"]); gm = np.array(modes["gm"])
    du = 0.04; U, V = np.meshgrid(np.arange(0, 2.2, du) + du / 2, np.arange(0, 1.45, du) + du / 2, indexing="ij")
    S = P11.shapes(f, U, V); k = 2 * np.pi * f / 343.0; p = {}; pts = cluster(r)
    for name, mics in P11.POINTS.items():
        for j, (mu, mv, mz) in enumerate(mics):
            acc = 0
            for (dx, dy, dz) in pts:
                rr = np.sqrt((U - mu - dx) ** 2 + (V - mv - dy) ** 2 + (mz + dz) ** 2)
                acc = acc + np.einsum("mij,mij->m", S, np.exp(-1j * k[:, None, None] * rr[None]) / rr[None]) * du * du
            p[(name, j)] = acc / len(pts)
    band = np.floor(3 * np.log2(f / 1000)).astype(int); ref = np.zeros(len(f))
    for bb in set(band):
        sel = band == bb; ref[sel] = np.sqrt(np.mean([np.abs(v[sel]) ** 2 for v in p.values()]))
    r2 = np.exp(-2 * np.pi * f * eta / P11.FS) ** 2; white = lambda w: np.sum(np.abs(w) ** 2 / (2 * (1 - r2))); want = white(gm); out = {}
    for name in P11.POINTS:
        wl = np.abs(gm) * p[(name, 0)] / ref; wr = np.abs(gm) * p[(name, 1)] / ref
        g = math.sqrt(want / white(0.5 * (wl + wr))); wl *= g; wr *= g
        path = os.path.join(OUT, "mic_%s%s.txt" % (name, tag))
        with open(path, "w") as fh:
            for i in range(len(f)): fh.write("%d %.9g %.9g %.9g %.9g\n" % (i, wl[i].real, -wl[i].imag, wr[i].real, -wr[i].imag))
        out[name] = path
    return out
def main():
    M = "r11+vt=zero+rad=sg"
    o = weights(M, 0.0, "R0")
    for name in ("player", "aud"):
        a = open(o[name]).read(); b = open(os.path.join(LOB, "piano25", "tables", "mic_%sR.txt" % name)).read()
        assert a == b, "the null: r = 0 must give the shipped table (%s)" % name
        os.remove(o[name])
    os.remove(o["close"]); print("null: r = 0 gives the shipped tables to the last digit", flush=True)
    for cm in (5, 10):
        o = weights(M, cm / 100, "A%d" % cm); os.remove(o["close"]); print(cm, "cm:", o["player"], o["aud"], flush=True)
if __name__ == "__main__": main()
