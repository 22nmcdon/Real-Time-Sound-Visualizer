"""Round 12's measure first (a): why the player hears the board so dark. The research's recommendation 1.

    python3 web/docs/listening/lead-over-bed/piano12/diag12.py     # diag12.json

From round 11's 256 modes and their shapes over the whole board (plate11.py, round 9's plate), the Rayleigh integral with its
full constant, p = (j w rho / 2 pi) sum v e^(-jkr) / r dA, per mode at unit modal velocity, so that the board's radiation can be
read absolutely:
- the radiation efficiency of each third octave, sigma = P / (rho c A <v^2>), P from the far field over a hemisphere (5 m); the
  physics: low under 100 Hz, fair to 1 kHz, about 1 over 1.4 to 1.5 kHz (Suzuki; Ege and Boutillon);
- the on-axis response (1 m over the board's middle), the player's ears, the audience pair and the close pair, each against the
  hemisphere's mean (its directivity index), the modes in a band weighted alike;
- the same on a grid of 1.5 cm where the 4 cm grid the weights used is coarser than half the air's wavelength (over 4.3 kHz).
If the on-axis treble holds and the efficiency is near 1 while the player's falls 20 dB, the fault is how the player hears smooth
modes; if the on-axis treble falls too, it is the board's representation (the research's reasons 1 to 3).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano11")); sys.path.insert(0, os.path.join(LOB, "piano10")); sys.path.insert(0, os.path.join(LOB, "piano9"))
import common11 as C11
import plate11 as P11
RHO, CAIR = 1.2, 343.0
BANDS = [1000 * 2 ** (i / 3) for i in range(-10, 11)]        # 100 Hz to 10 kHz

def field(f, du, pts):
    """Each mode's complex pressure at the points (unit modal velocity amplitude), and its mean square velocity over the board."""
    U, V = np.meshgrid(np.arange(0, 2.2, du) + du / 2, np.arange(0, 1.45, du) + du / 2, indexing="ij")
    S = P11.shapes(f, U, V); k = 2 * np.pi * f / CAIR; out = []
    for (x, y, z) in pts:
        r = np.sqrt((U - x) ** 2 + (V - y) ** 2 + z ** 2)
        out.append((RHO * 2 * np.pi * f / (2 * np.pi)) * np.einsum("mij,mij->m", S, np.exp(-1j * k[:, None, None] * r[None]) / r[None]) * du * du)
    return np.array(out), (S ** 2).mean(axis=(1, 2))

def hemisphere(n=24, R=5.0):
    """Points over the hemisphere at R about the board's middle, equal-area, with their solid-angle weights."""
    pts, w = [], []
    for i in range(n):
        ct = (i + 0.5) / n; st = math.sqrt(1 - ct * ct); m = max(4, int(round(2 * n * st)))
        for j in range(m):
            ph = 2 * math.pi * (j + 0.5) / m; pts.append((1.1 + R * st * math.cos(ph), 0.725 + R * st * math.sin(ph), R * ct)); w.append(2 * math.pi / (n * m))
    return pts, np.array(w)

# ---- the nulls: a piston of one velocity at low frequency radiates as a monopole on a baffle; the hemisphere's weights sum to 2 pi ----
assert abs(hemisphere()[1].sum() - 2 * math.pi) < 1e-9

def main():
    modes = C11.info("modes", "r11+vt=zero"); f = np.array(modes["f"])
    HEM, wh = hemisphere(); R = 5.0
    POINTS = {"on-axis": [(1.1, 0.725, 1.0)], "player": P11.POINTS["player"], "audience": P11.POINTS["aud"], "close": P11.POINTS["close"]}
    names = list(POINTS); allp = sum((POINTS[n] for n in names), [])
    out = {"bands": BANDS, "f_top_hz": float(f.max()), "n_modes": int(len(f))}
    for du in (0.04, 0.015):
        sel = f > 1500 if du < 0.03 else np.ones(len(f), bool)
        ff = f[sel]; ph, v2 = field(ff, du, HEM); pp, _ = field(ff, du, allp)
        P = (np.abs(ph) ** 2 * wh[:, None]).sum(0) * R * R / (RHO * CAIR)            # radiated power per mode
        sigma = P / (RHO * CAIR * 2.2 * 1.45 * v2 / 2)                               # unit amplitude: mean square velocity v2 / 2
        hem_mean = (np.abs(ph) ** 2 * wh[:, None]).sum(0) / (2 * np.pi)              # the hemisphere's mean |p|^2 at R
        rows = {}
        for b in BANDS:
            m = (ff >= b * 2 ** (-1 / 6)) & (ff < b * 2 ** (1 / 6))
            if not m.any(): continue
            row = {"n": int(m.sum()), "sigma_db": float(10 * math.log10(np.mean(sigma[m])))}
            i = 0
            for nm in names:
                k = len(POINTS[nm]); pr = np.abs(pp[i:i + k][:, m]) ** 2; i += k
                d = np.mean([math.dist(q, (1.1, 0.725, 0.0)) for q in POINTS[nm]])
                row[nm + "_di_db"] = float(10 * math.log10(pr.mean() * d * d / (np.mean(hem_mean[m]) * R * R)))   # against the mean, at one distance
            rows["%.0f" % b] = row
        out["grid_%gcm" % (100 * du)] = rows
        print(du, json.dumps(rows)[:1500], flush=True)
    json.dump(out, open(os.path.join(HERE, "diag12.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
