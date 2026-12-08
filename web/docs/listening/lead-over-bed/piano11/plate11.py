"""Round 11's listening points (change 3): each board mode's complex pressure at two virtual microphones, written as
tables/mic_<point>.txt (and mic_<point>R.txt for the board with change 2's radiation).

    python3 web/docs/listening/lead-over-bed/piano11/plate11.py

- Each mode's shape over the whole board is round 9's plate model (piano9/plate9.py's phi, the same draws in the same
  order), read off the bridges: a plate wave of the research's bending wavelength under f_g, localised in its inter-rib
  zone and the two beside it over f_g, crossfaded between.
- Its pressure at a microphone is the Rayleigh integral over the board (a 4 cm grid on a 2.2 by 1.45 m board), each
  element's velocity times e^(-jkr) / r: the phase and the spreading from every part of the board, so two microphones hear
  each mode with their own level and phase and the channels' coherence falls with frequency by itself (the research's
  section 3), where Board4's side was a random sign per mode.
- Levels: each mode keeps the board's own law on average (its |gm|, the base's radiation and balance), divided by the
  RMS over all six microphones of its band's pressures, so that what differs between the listening points is their place,
  and each point is scaled so its mono sum carries the base's white-noise power. The research's DPA coherence table is for
  a pair 50 cm apart along a string; the close pair is 50 cm apart.
- The points (board plane z = 0, u along the grain from the keyboard's end, v across): close, two omnis 25 cm up,
  (0.45 and 0.95, 0.75); player, two ears 18 cm apart 55 cm up over the keyboard, (-0.35, 0.725 -+ 0.09); audience, a pair
  30 cm apart 4 m out on the lid's side, 2.5 m up, (1.0 -+ 0.15, -3.0). Geometry, not measurement; the lid is change 4's.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano9"))
import common11 as C11
import plate9 as P9
FS = C11.FS
POINTS = {"close": [(0.45, 0.75, 0.25), (0.95, 0.75, 0.25)], "player": [(-0.35, 0.635, 0.55), (-0.35, 0.815, 0.55)],
          "aud": [(0.85, -3.0, 2.5), (1.15, -3.0, 2.5)]}

def shapes(freqs, U, V, seed=9):
    """Each mode's shape at board points (U, V), replaying phi's draws."""
    rng = np.random.default_rng(seed + 1)
    ribs, pos, arc = P9.layout(seed)
    zq = [P9.zone_of(u, ribs) for u in pos[:, 0]]; crossed = sorted(set(z for z, _ in zq))
    zg = np.array([P9.zone_of(u, ribs) for u in U.ravel()]); zU = zg[:, 0].astype(int).reshape(U.shape); qU = zg[:, 1].reshape(U.shape)
    out = np.zeros((len(freqs),) + U.shape)
    for i, f in enumerate(freqs):
        lam = 0.92 * math.sqrt(100 / f); k = 2 * math.pi / lam; th = rng.uniform(0, math.pi / 2)
        a, b = rng.uniform(0, 2 * math.pi, 2)
        smk = np.sin(k * math.cos(th) * pos[:, 0] + a) * np.sin(k * math.sin(th) * pos[:, 1] + b)
        sm = np.sin(k * math.cos(th) * U + a) * np.sin(k * math.sin(th) * V + b)
        zc = rng.choice(crossed); sg = rng.choice([-1.0, 1.0], 16)
        ph = rng.uniform(0, 2 * math.pi)
        dec = np.where(np.abs(zU - zc) <= 1, np.exp(-np.abs(zU - zc)), 0.0)
        loc = sg[np.clip(zU, 0, 15)] * dec * (0.5 + 0.5 * np.sin(math.pi * qU)) * np.cos(k * V + ph)
        lock = np.array([sg[z] * (math.exp(-abs(z - zc)) if abs(z - zc) <= 1 else 0.0) * (0.5 + 0.5 * math.sin(math.pi * q)) * math.cos(k * v + ph)
                         for (z, q), v in zip(zq, pos[:, 1])])
        rms = lambda x: math.sqrt(np.mean(x ** 2)) or 1.0
        c = float(np.clip(math.log(f / (0.8 * P9.FG)) / math.log(1.25 / 0.8), 0, 1))
        out[i] = math.sqrt(1 - c) * sm / rms(smk) + math.sqrt(c) * loc / rms(lock)
    return out

def weights(model, tag):
    modes = C11.info("modes", model); f = np.array(modes["f"]); eta = np.array(modes["eta"]); gm = np.array(modes["gm"])
    du = 0.04; U, V = np.meshgrid(np.arange(0, 2.2, du) + du / 2, np.arange(0, 1.45, du) + du / 2, indexing="ij")
    S = shapes(f, U, V)                                           # modes x grid
    k = 2 * np.pi * f / 343.0
    p = {}
    for name, mics in POINTS.items():
        for j, (mu, mv, mz) in enumerate(mics):
            r = np.sqrt((U - mu) ** 2 + (V - mv) ** 2 + mz ** 2)
            p[(name, j)] = np.einsum("mij,mij->m", S, np.exp(-1j * k[:, None, None] * r[None]) / r[None]) * du * du
    band = np.floor(3 * np.log2(f / 1000)).astype(int)
    ref = np.zeros(len(f))
    for bb in set(band):
        sel = band == bb; ref[sel] = np.sqrt(np.mean([np.abs(v[sel]) ** 2 for v in p.values()]))
    r2 = np.exp(-2 * np.pi * f * eta / FS) ** 2
    white = lambda w: np.sum(np.abs(w) ** 2 / (2 * (1 - r2)))
    want = white(gm)
    out = {}
    for name in POINTS:
        wl = np.abs(gm) * p[(name, 0)] / ref; wr = np.abs(gm) * p[(name, 1)] / ref
        g = math.sqrt(want / white(0.5 * (wl + wr))); wl *= g; wr *= g
        with open(os.path.join(C11.TABLES, "mic_%s%s.txt" % (name, tag)), "w") as fh:
            for i in range(len(f)): fh.write("%d %.9g %.9g %.9g %.9g\n" % (i, wl[i].real, -wl[i].imag, wr[i].real, -wr[i].imag))
        out[name] = {"mono_gain_db": 20 * math.log10(g)}
    return out

# ---- the nulls ----
# Two microphones at one point must give identical weights; the replayed shapes at the bridge's keys must be phi's.
_r, _pos, _ = P9.layout(9)
_m = C11.info("modes", "r11+vt=zero")
_S = shapes(np.array(_m["f"][:40]), _pos[:, 0][:, None], _pos[:, 1][:, None])[:, :, 0]
_P, _ = P9.phi(_m["f"])
_hi = np.array(_m["f"][:40]) > 300
assert np.allclose(_S[_hi] / np.sqrt(np.mean(_S[_hi] ** 2, axis=1, keepdims=True)), _P[:, :40].T[_hi], atol=1e-6), "the replayed shapes are phi's"

if __name__ == "__main__":
    print(weights("r11+vt=zero", ""))
    print(weights("r11+vt=zero+rad=sg", "R"))
