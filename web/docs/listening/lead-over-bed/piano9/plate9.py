"""Round 9's plate model: each key's drive of each of the board's 256 modes, from a ribbed board with a Steinway-D-like
layout (research.md, section 2 and 3), reduced to rank K by its SVD and written as plate9_table.h; and the research's
validation of a board's mobility, for this board and the earlier ones.

    python3 web/docs/listening/lead-over-bed/piano9/plate9.py            # plate9_table.h, plate9.json

The model, and what it takes from where:
- The board, 2.2 m along its grain (u) by 1.45 m across (v). Seventeen ribs across the grain at 12.7 cm, each placed
  with a scatter of 0.9 cm (Boutillon, Ege and Paulello's Steinway D; the scatter as a fraction of the spacing is the
  measured Pleyel's, Chaigne, Cotte and Viggiano).
- The long bridge carries Bb1 to C8 (MIDI 39 to 108, 70 keys) over 1.45 m, running mostly along the grain, so it
  crosses the ribs; the bass bridge A0 to D2 (21 to 38, Elie, Cotte and Boutillon's keys 1 to 18) over 0.42 m near the
  tail. Strings evenly spaced along each.
- Under f_g = 1355 Hz (the Steinway D's), each mode is a smooth plate wave, its wavelength the research's law
  (92 cm at 100 Hz, as f^-1/2), its direction and phases drawn: the ribbed plate's orthotropy folded into that measured
  law, the directions uniform. Under 300 Hz each bridge moves as a rigid body (Chaigne et al.): a mode's values along
  a bridge are replaced by their least-squares line.
- Over f_g, each mode is localised: it lives in one inter-rib zone the bridges cross, at 1/e in the zone either side
  and nothing beyond (Boutillon and Ege: "the one containing Q and the two adjacent ones"), with a sign drawn per zone, and a half sine
  across the zone with a floor of a half, so a string on a rib drives it 6 dB less (Giordano: 2 to 3 times the
  impedance near a rib). From 0.8 to 1.25 f_g the two are crossfaded at constant power.
- Along its strip a localised mode is a standing wave of the same wavelength, so the keys in one zone, at different
  places along it, drive it differently.
- Each mode's drive is normalised to unit mean power over all 88 keys (the base's one point gives every key a drive of
  one), and then the bass bridge's keys are scaled so that their mean mobility is 10 dB under the long bridge's (Elie et
  al.: "locally stiffer at the bass bridge"). A plain 10 dB put them 15 under: the smooth shapes' rigid lines are
  smaller on a short bridge, so the factor is set by the measure, and is a fit.
  Normalising over the long bridge alone, first tried, read the bass bridge 9 dB over the long: a low mode that the
  long bridge's rigid line left small was divided up to unit there and came out large on the bass bridge.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common9 as C9

FG = 1355.0
KEYS = np.arange(21, 109)
BASS = KEYS <= 38
LONG = ~BASS

def layout(seed=9):
    rng = np.random.default_rng(seed)
    ribs = 0.08 + 0.127 * np.arange(17) + rng.normal(0, 0.009, 17)
    pos = np.zeros((88, 2)); arc = np.zeros(88)
    s = np.linspace(0, 1, 18)                                        # the bass bridge, A0 at the tail end
    pos[:18, 0] = 2.02 - 0.12 * s; pos[:18, 1] = 1.05 - 0.40 * s
    s = np.linspace(0, 1, 70)                                        # the long bridge, Bb1 at its bass end
    pos[18:, 0] = 1.70 - 1.42 * s; pos[18:, 1] = 0.40 + 0.55 * s - 0.25 * s * s
    for a, b in ((0, 18), (18, 88)):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pos[a:b], axis=0).T))]; arc[a:b] = d
    return ribs, pos, arc

def zone_of(u, ribs):
    """The inter-rib zone a point is in (0 to 15), and how far across it (0 to 1); outside the rib field, the nearest."""
    j = int(np.clip(np.searchsorted(ribs, u) - 1, 0, len(ribs) - 2))
    return j, float(np.clip((u - ribs[j]) / (ribs[j + 1] - ribs[j]), 0, 1))

def phi(freqs, seed=9, spread=1.0, reach=1):
    rng = np.random.default_rng(seed + 1)
    ribs, pos, arc = layout(seed)
    n = len(freqs); P = np.zeros((88, n))
    zq = [zone_of(u, ribs) for u in pos[:, 0]]
    crossed = sorted(set(z for z, _ in zq))
    for i, f in enumerate(freqs):
        lam = 0.92 * math.sqrt(100 / f); k = 2 * math.pi / lam; th = rng.uniform(0, math.pi / 2)
        a, b = rng.uniform(0, 2 * math.pi, 2)
        sm = np.sin(k * math.cos(th) * pos[:, 0] + a) * np.sin(k * math.sin(th) * pos[:, 1] + b)
        if f < 300:
            for sel in (BASS, LONG):
                c = np.polyfit(arc[sel], sm[sel], 1); sm[sel] = np.polyval(c, arc[sel])
        zc = rng.choice(crossed); sg = rng.choice([-1.0, 1.0], 16)
        # Along its strip the localised mode is a standing wave of the same wavelength, so the keys of one zone, at
        # different places along it (the bridge runs across the strip at an angle), do not drive it alike.
        ph = rng.uniform(0, 2 * math.pi)
        loc = np.array([sg[z] * (math.exp(-abs(z - zc) / spread) if abs(z - zc) <= reach else 0.0) * (0.5 + 0.5 * math.sin(math.pi * q)) * math.cos(k * v + ph)
                        for (z, q), v in zip(zq, pos[:, 1])])
        def unit(x): r = math.sqrt(np.mean(x ** 2)); return x / r if r > 0 else x
        c = float(np.clip(math.log(f / (0.8 * FG)) / math.log(1.25 / 0.8), 0, 1))
        w = math.sqrt(1 - c) * unit(sm) + math.sqrt(c) * unit(loc)
        P[:, i] = unit(w)
    return P, {"ribs": ribs.tolist(), "zones_crossed": len(crossed), "zones_long": len(set(zq[i][0] for i in range(18, 88))),
               "zones_bass": len(set(zq[i][0] for i in range(18)))}

def reduce(P, K):
    U, S, Vt = np.linalg.svd(P, full_matrices=False)
    return U[:, :K], (Vt[:K].T * S[:K]), S

def mobility(freqs, etas, P, grid):
    """Each key's drive-point mobility over `grid`, unit modal masses: sum_i P_ki^2 jw / (w_i^2 - w^2 + j eta_i w_i w)."""
    w = 2 * math.pi * grid[None, :]; wi = 2 * math.pi * np.asarray(freqs)[:, None]; e = np.asarray(etas)[:, None]
    H = 1j * w / (wi ** 2 - w ** 2 + 1j * e * wi * w)                 # modes x grid
    return np.abs((P ** 2) @ H)                                     # keys x grid

def validate(freqs, etas, P):
    """The research's checks: the long bridge's mean impedance (set to 10^3 kg/s by the one modal mass, which is
    therefore a calibration, not a check, and is reported), the swing with frequency at a key, the bass bridge against
    the long, neighbouring keys' mean mobility, and how alike neighbours' curves are under and over f_g."""
    grid = np.geomspace(25, 5000, 1500)
    Y = mobility(freqs, etas, P, grid)
    gm = np.exp(np.log(Y + 1e-30).mean(1))                         # each key's geometric mean, 25 Hz to 5 kHz (Elie et al.'s)
    mass = float(np.exp(np.log(gm[LONG]).mean()) * 1000)           # the modal mass that puts the long bridge at 10^3 kg/s
    db = 20 * np.log10(Y / mass + 1e-30)
    band = (grid >= 100)
    trend = np.array([np.convolve(r, np.ones(101) / 101, mode="same") for r in db])
    dev = (db - trend)[:, band][:, 60:-60]
    swing = np.percentile(dev, 90, axis=1) - np.percentile(dev, 10, axis=1)
    peaks = np.percentile(dev, 99, axis=1) - np.percentile(dev, 1, axis=1)
    gdb = 20 * np.log10(gm / mass)
    nb = np.abs(np.diff(gdb))[17 + 1:]                              # neighbours on the long bridge
    lo, hi = (grid > 100) & (grid < 0.8 * FG), grid > 1.25 * FG
    # Neighbours' curves compared with their trends taken out: every key's mobility shares the board's rise and fall,
    # which made raw curves read 0.98 alike whatever the keys did.
    dt = db - trend
    def corr(sel, pairs=None): return float(np.median([np.corrcoef(dt[i, sel], dt[i + 1, sel])[0, 1] for i in (pairs or range(18, 87))]))
    ribs, pos, _ = layout()
    z = [zone_of(u, ribs)[0] for u in pos[:, 0]]
    same = [i for i in range(18, 87) if z[i] == z[i + 1]]; across = [i for i in range(18, 87) if z[i] != z[i + 1]]
    return {"modal_mass_kg": mass, "long_impedance_kg_s": 1000.0, "swing_db_median": float(np.median(swing[LONG]) / 2), "peaks_db_median": float(np.median(peaks[LONG]) / 2),
            "bass_vs_long_db": float(np.mean(gdb[BASS]) - np.mean(gdb[LONG])), "neighbour_db_median": float(np.median(nb)),
            "neighbour_db_max": float(nb.max()), "neighbour_corr_under_fg": corr(lo), "neighbour_corr_over_fg": corr(hi),
            "corr_over_fg_same_zone": corr(hi, same), "corr_over_fg_across_rib": corr(hi, across),
            "key_db": gdb.tolist()}

def set_bass(P, freqs, etas, want=-10.0):
    """Scale the bass bridge's rows until validate() reads their mean mobility `want` dB from the long bridge's."""
    g = 1.0
    for _ in range(6):
        Q = P.copy(); Q[BASS] *= g
        g *= 10 ** ((want - validate(freqs, etas, Q)["bass_vs_long_db"]) / 40)   # mobility goes as P squared
    P[BASS] *= g
    return 20 * math.log10(g)

def overlap(freqs, etas, P, lo=1.25 * FG, hi=4000.0):
    """The modal overlap a key sees over f_g: in the band, the modes' participation number for that key,
    (sum P^2)^2 / sum P^4, times eta f over the band's width. One drive point sees every mode alike."""
    f = np.asarray(freqs); e = np.asarray(etas); sel = (f >= lo) & (f <= hi)
    w = P[:, sel] ** 2; part = w.sum(1) ** 2 / (w ** 2).sum(1)
    fc = math.sqrt(lo * hi); return part * float(np.mean(e[sel])) * fc / (hi - lo)

def write_table(P, path):
    out = ["// Written by plate9.py: the plate model's drive table at ranks 16, 24 and 88 (whole), for the board of",
           "// changes 1 and 2 mode for mode. U is 88 keys by K, B is 256 modes by K. Do not edit by hand.", "#pragma once",
           "namespace plate9 {", "constexpr int kModes = %d;" % P.shape[1]]
    for K in (16, 24, 88):
        U, B, _ = reduce(P, K)
        out.append("inline const double U%d[%d] = {%s};" % (K, U.size, ", ".join("%.9g" % x for x in U.ravel())))
        out.append("inline const double B%d[%d] = {%s};" % (K, B.size, ", ".join("%.9g" % x for x in B.ravel())))
    out.append("}  // namespace plate9")
    open(path, "w").write("\n".join(out) + "\n")

# ---- the nulls ----
# The rank: at K = 88 the table must give back the whole drive; at K = 1 it must not.
_P = np.random.default_rng(1).standard_normal((88, 40))
_U, _B, _ = reduce(_P, 88); assert np.abs(_U @ _B.T - _P).max() < 1e-9, "rank 88 must be the whole table"
_U, _B, _ = reduce(_P, 1); assert np.abs(_U @ _B.T - _P).max() > 0.5, "rank 1 must not"
# The swing: one isolated, lightly damped mode must read a swing far over a dense, well-damped board's.
_g = np.geomspace(25, 5000, 1500)
_sparse = validate(np.array([500.0, 3000.0]), np.array([0.002, 0.002]), np.ones((88, 2)))["swing_db_median"]
_dense = validate(np.geomspace(30, 9000, 1200), np.full(1200, 0.05), np.ones((88, 1200)))["swing_db_median"]
assert _sparse > 3 * _dense, ("the swing's null", _sparse, _dense)

def main():
    modes = C9.info("modes", "r9+eta2+alloc")
    P, geo = phi(modes["f"])
    geo["bass_factor_db"] = set_bass(P, modes["f"], modes["eta"])
    # The table is the drive as heard: the map, with the bass bridge's strings pushing 10 dB harder (their heavier strings
    # are why the bridge is stiffer), so a bass key's drive into the board is the base's on average. Taken into the SVD
    # as the map alone, the bass rows were so small that ranks 16 and 24 dropped bass keys whole.
    D = P.copy(); D[BASS] *= 10 ** (10 / 20)
    write_table(D, os.path.join(HERE, "plate9_table.h"))
    res = {"geometry": geo, "rank": {}, "validate": {}}
    _, _, S = reduce(D, 88)
    for K in (8, 16, 24, 32, 48, 88):
        U, B, _ = reduce(D, K); R = U @ B.T
        err = 10 * np.log10(((R - D) ** 2).sum(1) / (D ** 2).sum(1) + 1e-30)
        res["rank"][str(K)] = {"energy_kept": float((S[:K] ** 2).sum() / (S ** 2).sum()), "worst_key_error_db": float(err.max()),
                               "median_key_error_db": float(np.median(err))}
    res["validate"]["plate"] = validate(modes["f"], modes["eta"], P)
    res["localisation"] = {}
    for sp, rc in ((1, 1), (2, 3), (3, 4), (5, 8)):
        Q, _ = phi(modes["f"], spread=sp, reach=rc)
        res["localisation"]["%g/%d" % (sp, rc)] = {"overlap": float(np.median(overlap(modes["f"], modes["eta"], Q))),
                                                    "corr_across_rib": validate(modes["f"], modes["eta"], Q)["corr_over_fg_across_rib"]}
    res["overlap_over_fg"] = {"plate": float(np.median(overlap(modes["f"], modes["eta"], P))),
                              "one_point": float(np.median(overlap(modes["f"], modes["eta"], np.ones_like(P))))}
    for name, model in (("base", "r9"), ("regions", "r9+regions"), ("balanced", "r9+regions+balanced"), ("eta2_alloc_one_point", "r9+eta2+alloc")):
        m = C9.info("modes", model); ph = np.array(C9.info("phi", model)["phi"])
        res["validate"][name] = validate(m["f"], m["eta"], ph)
    json.dump(res, open(os.path.join(HERE, "plate9.json"), "w"), indent=1)
    for k, v in res["validate"].items():
        print(k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items() if a != "key_db"})
    print(res["rank"], geo)

if __name__ == "__main__":
    main()
