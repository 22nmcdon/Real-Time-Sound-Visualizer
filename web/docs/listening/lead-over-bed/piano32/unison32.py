"""Round 32: each key's drive of the board spread over its unison, from round 9's own plate model (piano9/plate9.py), not a point.

    python3 web/docs/listening/lead-over-bed/piano32/unison32.py     # unison32_table.h (the key rows at rank 24), unison32.json

Round 30 found C5's and C#5's dips made at their drive places (a cancellation of the board's modes there), which moving the ear cannot
undo. A real key does not push the bridge at a point: its three unison strings cross the bridge at three places along it, and each string
over the bridge's cap between its two pins, across it. Round 9's plate model places its strings evenly along each bridge (its layout), so
the unison's outer strings sit a third of a key's spacing either side of its centre; that is version "a". Version "b" adds the bridge's
width, the strings' bearing spread 8 mm either side of the bridge's line (a grand's treble bridge cap is about 2 cm wide - Conklin, in
REFERENCES.md), each string's drive the mean over three points across. Every key alike, every mode from the model's own shape: its smooth
wave evaluated at the new points (under 300 Hz the bridge's rigid line, so the spread changes nothing there), its localised standing wave
too, each mode normalised over the 88 keys' centres exactly as plate9 does so the base's table is the centres' (the null below).

The engine's drive is round 10's table at rank 24 (U: 88 keys by 24, B: 256 modes by 24, from the SVD of the drive D). A spread drive
D' is put on the same basis, U' = D' V S^-1 (B = V S), so the engine swaps only the key rows.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano9")); import plate9 as P9, common9 as C9
def points(along, across):
    """Each key's string points: (88, n, 2) positions and (88, n) arcs - offsets along the bridge in keys, across in metres."""
    ribs, pos, arc = P9.layout(9); out = []; arcs = []
    for a, b in ((0, 18), (18, 88)):
        p = pos[a:b]; s = arc[a:b]; d = np.gradient(p, axis=0); t = d / np.linalg.norm(d, axis=1, keepdims=True); nrm = np.c_[-t[:, 1], t[:, 0]]
        for i in range(b - a):
            pts = []; ar = []
            for da in along:
                j = np.clip(i + da, 0, b - a - 1); j0 = int(min(math.floor(j), b - a - 2)); f = j - j0
                q = (1 - f) * p[j0] + f * p[j0 + 1]; sa = (1 - f) * s[j0] + f * s[j0 + 1]
                for dc in across: pts.append(q + dc * nrm[i]); ar.append(sa)
            out.append(pts); arcs.append(ar)
    return ribs, pos, arc, np.array(out), np.array(arcs)
def phi_at(freqs, along, across, seed=9, spread=1.0, reach=1):
    """plate9.phi, its draws in its order, each mode evaluated at the key centres (for its normalisation) and at the string points."""
    rng = np.random.default_rng(seed + 1); ribs, pos, arc, Q, A = points(along, across)
    n = len(freqs); P = np.zeros((88, n)); Ps = np.zeros((88, n))
    zq = [P9.zone_of(u, ribs) for u in pos[:, 0]]; crossed = sorted(set(z for z, _ in zq))
    for i, f in enumerate(freqs):
        lam = 0.92 * math.sqrt(100 / f); k = 2 * math.pi / lam; th = rng.uniform(0, math.pi / 2); a, b = rng.uniform(0, 2 * math.pi, 2)
        wave = lambda x, y: np.sin(k * math.cos(th) * x + a) * np.sin(k * math.sin(th) * y + b)
        sm = wave(pos[:, 0], pos[:, 1]); smq = wave(Q[..., 0], Q[..., 1])
        if f < 300:
            for sel in (P9.BASS, P9.LONG):
                c = np.polyfit(arc[sel], sm[sel], 1); sm[sel] = np.polyval(c, arc[sel]); smq[sel] = np.polyval(c, A[sel])
        zc = rng.choice(crossed); sg = rng.choice([-1.0, 1.0], 16); ph = rng.uniform(0, 2 * math.pi)
        def loc_at(u, v):
            z, q = P9.zone_of(u, ribs); return sg[z] * (math.exp(-abs(z - zc) / spread) if abs(z - zc) <= reach else 0.0) * (0.5 + 0.5 * math.sin(math.pi * q)) * math.cos(k * v + ph)
        loc = np.array([loc_at(u, v) for u, v in pos]); locq = np.array([[loc_at(u, v) for u, v in row] for row in Q])
        r1 = math.sqrt(np.mean(sm ** 2)) or 1.0; r2 = math.sqrt(np.mean(loc ** 2)) or 1.0
        c = float(np.clip(math.log(f / (0.8 * P9.FG)) / math.log(1.25 / 0.8), 0, 1))
        w = math.sqrt(1 - c) * sm / r1 + math.sqrt(c) * loc / r2; wq = math.sqrt(1 - c) * smq / r1 + math.sqrt(c) * locq / r2
        r = math.sqrt(np.mean(w ** 2)) or 1.0; P[:, i] = w / r; Ps[:, i] = (wq / r).mean(1)
    return P, Ps
VERSIONS = {"a": ([-1 / 3, 0, 1 / 3], [0.0]), "b": ([-1 / 3, 0, 1 / 3], [-0.008, 0.0, 0.008])}
def main():
    modes = C9.info("modes", "r9+eta2+alloc"); f = modes["f"]
    P0, _ = P9.phi(f); g = P9.set_bass(P0.copy(), f, modes["eta"])   # the bass bridge's factor, as plate10 sets it (dB)
    gb = 10 ** (g / 20) * 10 ** (10 / 20); D0 = P0.copy(); D0[P9.BASS] *= gb
    U, S, Vt = np.linalg.svd(D0, full_matrices=False); K = 24; B = Vt[:K].T * S[:K]
    # the null: no spread gives the centres' table, which is round 10's U24 to the last digit (the same SVD of the same D)
    Pc, Pn = phi_at(f, [0.0], [0.0]); assert np.abs(Pc - P0).max() < 1e-12 and np.abs(Pn - P0).max() < 1e-12, "no spread must give the base's drive"
    import re
    t = open(os.path.join(LOB, "piano10", "plate10_table.h")).read(); U24 = np.array([float(x) for x in re.search(r"U24\[\d+\] = \{([^}]*)\}", t).group(1).split(",")]).reshape(88, 24)
    assert np.abs(U[:, :K] - U24).max() < 1e-7, ("the centres' SVD must be round 10's table", np.abs(U[:, :K] - U24).max())
    out = ["// Written by unison32.py: each key's row of round 10's rank-24 drive table with its drive spread over its unison. Do not edit by hand.", "#pragma once", "namespace unison32 {"]
    res = {"bass_factor_db": g}
    for name, (al, ac) in VERSIONS.items():
        _, Ps = phi_at(f, al, ac); Ds = Ps.copy(); Ds[P9.BASS] *= gb
        Us = Ds @ Vt[:K].T / S[:K]
        out.append("inline const double U24%s[%d] = {%s};" % (name, Us.size, ", ".join("%.9g" % x for x in Us.ravel())))
        ch = 10 * np.log10(((Us - U[:, :K]) ** 2).sum(1) / (U[:, :K] ** 2).sum(1) + 1e-30)
        res[name] = {"row_change_db_median": float(np.median(ch)), "row_change_db_C5": float(ch[72 - 21]), "row_change_db_C#5": float(ch[73 - 21])}
        print(name, res[name])
    out.append("}  // namespace unison32")
    open(os.path.join(HERE, "unison32_table.h"), "w").write("\n".join(out) + "\n"); json.dump(res, open(os.path.join(HERE, "unison32.json"), "w"), indent=1)
if __name__ == "__main__": main()
