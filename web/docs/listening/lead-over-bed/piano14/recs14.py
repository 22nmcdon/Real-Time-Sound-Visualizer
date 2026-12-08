"""Round 14's additions A1, C and D against the recordings (numbers only: bivib14.json from BiVib, and Plath and Bader's anechoic
grand read where round 11 read it), the model beside them. Writes recs14.json.

    python3 web/docs/listening/lead-over-bed/piano14/recs14.py [PLATH_DIR]

A1  Velocity matched on loudness, so the Disklavier's unknown curve drops out. For C3, C4 and C5, BiVib's peak level (and its first
    50 ms) at each of its ten velocities against velocity 67; the model (at the player, the room on, its level trim held) struck at
    fixed speeds; each velocity's speed is where the model's level has grown as BiVib's has, from the base map's speed at 67 (1.45 m/s).
    A map 0.25 x b^(v/127)-like is fitted to them (two numbers), and the share above 2 kHz from 40 ms compared at those speeds: at
    equal loudness, does the model brighten as BiVib does? With round 13's hammer and round 14's.
C   Distributions, C3 to B5: neighbouring steps of the share above 2 kHz (velocity 67 in BiVib, 70 in the model), each key's growth of
    the share from 40 ms from 45 to 100, and each key's mono loss alone (BiVib and the model at the bench with the room on; Plath and
    Bader's seven C's beside). Where the model falls in each.
D   The lid band by band: closed less open and removed less open, C1 to C8 at 45 and 100, BiVib's and the model's.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common14 as C14
import lidrec11 as LR
import measures4 as M4
import study13 as S13
FS = C14.FS; OUT = os.path.join(HERE, "recs14.json")
B = json.load(open(os.path.join(HERE, "bivib14.json"))); R = json.load(open(os.path.join(HERE, "results14.json"))); X = json.load(open(os.path.join(HERE, "extras14.json")))
L = {n: f for n, f, _ in R["rungs"] + R["minus"]}
VELS = [12, 23, 34, 45, 56, 67, 78, 89, 100, 111]
SPEEDS = [0.3, 0.45, 0.65, 0.9, 1.2, 1.6, 2.1, 2.8, 3.6, 4.6, 5.8, 7.0]
def q(a): a = np.asarray(a, float); return {p: float(np.percentile(a, p)) for p in (5, 10, 25, 50, 75, 90, 95)} | {"n": int(len(a))}
def rank(x, a): return float(100 * np.mean(np.asarray(a) <= x))
def level(x):
    i = LR.onset(x, FS); return 20 * math.log10(np.abs(x[i:i + int(0.5 * FS)]).max()), 10 * math.log10(np.mean(x[i:i + int(0.05 * FS)] ** 2))
# the nulls: rank of a value under all of a list is 0 and over all is 100; a doubled tone's level reads 6 dB more
assert rank(-1, [0, 1]) == 0 and rank(2, [0, 1]) == 100
_t = np.arange(FS) / FS; _x = np.stack([np.sin(2 * np.pi * 300 * _t)] * 2, 1); _x[:100] = 0; assert abs(level(2 * _x)[0] - level(_x)[0] - 6.02) < 0.01

def main(plath_dir=None):
    out = {}
    op = B["open"]; have = lambda k, v: "%d %d" % (k, v) in op
    # ---- A1 ----
    a1 = {}
    for name, key in (("C3", 48), ("C4", 60), ("C5", 72)):
        if not all(have(key, v) for v in VELS): continue
        bl = {v: (op["%d %d" % (key, v)]["peak_db"], op["%d %d" % (key, v)]["attack_db"], op["%d %d" % (key, v)]["share40"]) for v in VELS}
        for hr in ("bs1", "lt14"):
            m = L["h3"].replace("+hr=lt14", "") + ("+hr=lt14" if hr == "lt14" else "") + "+spd=%g"
            mod = {s: level(C14.any_piano(m % s, [(0.0, 1.5, key, 80)], 1.5)) + (S13.share40(C14.any_piano(m % s, [(0.0, 1.5, key, 80)], 1.5)),) for s in SPEEDS}
            ls = np.log(SPEEDS); pk = np.array([mod[s][0] for s in SPEEDS]); sh = np.array([mod[s][2] for s in SPEEDS])
            s67 = 0.25 * 28 ** (67 / 127); ref = float(np.interp(math.log(s67), ls, pk))
            sp = {}
            for v in VELS:
                want = ref + bl[v][0] - bl[67][0]
                sp[v] = float(math.exp(np.interp(want, pk, ls))) if pk.min() <= want <= pk.max() else None
            ok = [v for v in VELS if sp[v]]; fit = np.polyfit(np.array(ok) / 127, np.log([sp[v] for v in ok]), 1)
            shm = {v: float(np.interp(math.log(sp[v]), ls, sh)) for v in ok}
            a1["%s %s" % (name, hr)] = {"bivib_peak_rel67": {v: bl[v][0] - bl[67][0] for v in VELS}, "bivib_share40": {v: bl[v][2] for v in VELS},
                                       "speed": sp, "map_fit": {"s0": math.exp(fit[1]), "per127": math.exp(fit[0])}, "model_share40": shm,
                                       "model_peak_range_db": float(pk.max() - pk.min()), "bivib_peak_range_db": float(bl[111][0] - bl[12][0]),
                                       "growth_45_100": {"bivib": bl[100][2] - bl[45][2], "model": shm.get(100, float("nan")) - shm.get(45, float("nan"))}}
            print("a1", name, hr, {v: round(s, 2) if s else None for v, s in sp.items()}, "growth", {k: round(x, 1) for k, x in a1["%s %s" % (name, hr)]["growth_45_100"].items()}, flush=True)
    out["a1"] = a1
    # ---- C ----
    keys = list(range(48, 84)); c = {}
    bk = [k for k in keys if have(k, 67)]
    if len(bk) == len(keys):
        b_sh = np.array([op["%d 67" % k]["share0"] for k in keys]); c["bivib_steps"] = q(np.abs(np.diff(b_sh)))
        c["bivib_growth"] = q([op["%d 100" % k]["share40"] - op["%d 45" % k]["share40"] for k in keys if have(k, 100) and have(k, 45)])
        c["bivib_mono"] = q([op["%d 67" % k]["mono_loss"] for k in keys])
        for rung in ("b14", "h3"):
            sh = np.array(R["measures"]["neighbours"]["%s player" % rung]["share"]); st = np.abs(np.diff(sh))
            gro = [S13.share40(C14.any_piano(L[rung], [(0.0, 1.5, k, 100)], 1.5)) - S13.share40(C14.any_piano(L[rung], [(0.0, 1.5, k, 45)], 1.5)) for k in keys]
            mono = [M4.mono_loss(C14.any_piano(L[rung], [(0.0, 1.5, k, 70)], 1.5)[: 2 * FS]) for k in keys]
            c[rung] = {"steps": q(st), "growth": q(gro), "mono": q(mono),
                       "rank_in_bivib": {"steps_median": rank(float(np.median(st)), np.abs(np.diff(b_sh))), "growth_median": rank(float(np.median(gro)), [op["%d 100" % k]["share40"] - op["%d 45" % k]["share40"] for k in keys]),
                                         "mono_median": rank(float(np.median(mono)), [op["%d 67" % k]["mono_loss"] for k in keys])}}
            print("c", rung, c[rung]["rank_in_bivib"], flush=True)
    if plath_dir:
        pl = {}
        for k, n in (("C1", 4), ("C2", 16), ("C3", 28), ("C4", 40), ("C5", 52), ("C6", 64), ("C7", 76)):
            for take in (0, 1):
                p = os.path.join(plath_dir, "D1_PROD08_%02d_0000_M%04d.csv" % (n, take))
                if not os.path.exists(p): continue
                a = np.loadtxt(p, delimiter=";", skiprows=1); fs = round(1 / (a[1, 0] - a[0, 0])); x = a[:, 3:5]
                if fs != FS:
                    m_ = int(round(len(x) * FS / fs)); x = np.fft.irfft(np.fft.rfft(x, axis=0)[:m_ // 2 + 1] * (m_ / len(x)), m_, axis=0)
                i = LR.onset(x, FS); pl["%s %d" % (k, take)] = {"mono_loss": M4.mono_loss(x[max(0, i - 480):i + 2 * FS]), "share0": LR.bright(x, FS)[0]}
        c["plath"] = pl; print("plath", {k: round(v["mono_loss"], 2) for k, v in pl.items()}, flush=True)
    out["c"] = c
    # ---- D ----
    dm = X.get("d", {}).get("model"); TH = LR.TH
    if dm:
        d = {}
        for src, tab in (("bivib", B), ("model", dm)):
            for other in ("closed", "removed"):
                diffs = []
                for k in range(24, 109, 12):
                    for v in (45, 100):
                        kk = "%d %d" % (k, v)
                        a = tab["open"].get(kk); b = tab[other].get(kk)
                        if a is None or b is None: continue
                        a = a["thirds"] if isinstance(a, dict) else a; b = b["thirds"] if isinstance(b, dict) else b
                        diffs.append(np.array(b) - np.array(a))
                if diffs: d["%s %s-open" % (src, other)] = {str(round(TH[i])): float(np.mean([x[i] for x in diffs])) for i in range(len(TH)) if 500 <= TH[i] <= 12600}
        out["d"] = d; print("d", {k: {b: round(v[b], 1) for b in ("1000", "2000", "4000", "8000") if b in v} for k, v in d.items()}, flush=True)
    json.dump(out, open(OUT, "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
