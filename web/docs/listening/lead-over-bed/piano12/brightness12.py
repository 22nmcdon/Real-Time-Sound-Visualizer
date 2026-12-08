"""Round 12, measured for round 13 (the owner's research-brightness.md; measure only, nothing changed).

    python3 web/docs/listening/lead-over-bed/piano12/brightness12.py     # brightness12.json

Part A:
- The linearity check (the research's recommendation 1): for each partial k of C2, C4 and C6, its level at ff (velocity 110) less pp
  (35), on the hammer's force on the string (the renderer's probe, the force's spectrum read at the partial's frequency) and at the
  bridge (the strings alone, the direct path with its 500 Hz high pass off, a note's first 300 ms, the partial's peak). Everything
  between is linear and time-invariant, so the two should agree partial by partial; where the bridge's grows less, something that
  does not scale with the touch has been added, and taking the candidates out one at a time (the phantom partials, the duplex, the
  knock) names it.
- The force pulse's tail: its spectrum's slope (dB an octave) from 2 to 8 kHz at pp and ff, at C2, C4 and C7 (the research: steeper
  than -12, pp steeper still).
- Contact times at C2, C4 and C7 at mf (70), and pp over ff (the research: about 4, 2 and under 1 ms, and about 1.5).
Part B:
- The board's modes: their loss factor (eta), where they run out, their density and the modal overlap n(f) eta f at 150 Hz, 1 kHz and
  3 kHz (the research: about 2 per cent; 0.3, 1 and 0.6).
- The spread between neighbouring keys above 2 kHz: each key's share above 2 kHz in its first 300 ms at mf, A0 to C8, the steps
  between neighbours, median and 95th percentile (the research: 3 and 6 to 8 dB), at the board's own output and at the best's player.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12, common11 as C11, lidrec11 as LR, behind8 as BH
FS = C12.FS
KK = json.load(open(os.path.join(HERE, "kkcal12.json")))["kk_db"]
BEST = "r12+hb=1200+occ+lid12=open+kk=%.2f+vt=h3" % KK
PROBE = "r11+hr=bs1+vt=zero"                     # the probe's voice is round 12's (the hammer and its setup are round 11's renderer's)

def force_db(F, f):
    n = len(F); N = 1 << int(math.ceil(math.log2(8 * n))); X = np.abs(np.fft.rfft(F, N)); fr = np.fft.rfftfreq(N, 1 / FS)
    return np.array([20 * math.log10(np.interp(x, fr, X) + 1e-30) for x in f])
def partial_db(y, key, ks):
    n = int(0.3 * FS); X = np.abs(np.fft.rfft(y[:n] * np.hanning(n), 4 * n)); fr = np.fft.rfftfreq(4 * n, 1 / FS); out = []
    for k in ks:
        fk = BH.partial_hz(key, k); sel = np.abs(fr - fk) < max(3.0, 0.004 * fk); out.append(20 * math.log10(X[sel].max() + 1e-30) if sel.any() else float("nan"))
    return np.array(out)
def tail_slope(F):
    n = len(F); N = 1 << int(math.ceil(math.log2(8 * n))); P = np.abs(np.fft.rfft(F, N)) ** 2; fr = np.fft.rfftfreq(N, 1 / FS)
    sel = (fr >= 2000) & (fr <= 8000); return float(np.polyfit(np.log2(fr[sel]), 10 * np.log10(P[sel] + 1e-40), 1)[0])

# ---- the nulls: a half-sine force's tail falls 12 dB an octave; a square one's 6 ----
_hs = np.concatenate([np.sin(np.pi * np.arange(96) / 96), np.zeros(4000)]); _sq = np.concatenate([np.ones(96), np.zeros(4000)])
assert -14 < tail_slope(_hs) < -10 and -8 < tail_slope(_sq) < -4, (tail_slope(_hs), tail_slope(_sq))

def main():
    out = {"linearity": {}, "tail_db_oct": {}, "contact_ms": {}, "board": {}, "neighbours": {}}
    STR = "r12+-dhp+solo=dry+vt=zero"
    for name, key in (("C2", 36), ("C4", 60), ("C6", 84)):
        ks = [k for k in range(1, 41) if BH.partial_hz(key, k) < 12000]; fk = [BH.partial_hz(key, k) for k in ks]
        Fp, Ff = C11.probe(PROBE, key, 35)["force"], C11.probe(PROBE, key, 110)["force"]
        dF = force_db(Ff, fk) - force_db(Fp, fk)
        row = {"k": ks, "hz": fk, "force_db": dF.tolist()}
        for lab, extra in (("bridge", ""), ("bridge_no_phantom", "+-phantom"), ("bridge_no_duplex", "+-duplex"), ("bridge_no_knock", "+kn=-300")):
            yp = C12.any_piano(STR + extra, [(0.0, 1.5, key, 35)], 1.5).sum(1); yf = C12.any_piano(STR + extra, [(0.0, 1.5, key, 110)], 1.5).sum(1)
            row[lab + "_db"] = (partial_db(yf, key, ks) - partial_db(yp, key, ks)).tolist()
        out["linearity"][name] = row
        d = np.array(row["bridge_db"]) - dF
        print(name, "force", np.round(dF[:12], 1), "\n   bridge-force", np.round(d[:12], 1), flush=True)
    for name, key in (("C2", 36), ("C4", 60), ("C7", 96)):
        pr = {v: C11.probe(PROBE, key, v) for v in (35, 70, 110)}
        out["tail_db_oct"][name] = {"pp": tail_slope(pr[35]["force"]), "ff": tail_slope(pr[110]["force"])}
        ct = {v: 1000 * (pr[v]["contacts"][0][1] - pr[v]["contacts"][0][0]) if pr[v]["contacts"] else None for v in pr}
        out["contact_ms"][name] = {"pp": ct[35], "mf": ct[70], "ff": ct[110], "pp_over_ff": ct[35] / ct[110] if ct[35] and ct[110] else None,
                                   "contacts_ff": len(pr[110]["contacts"])}
        print(name, out["tail_db_oct"][name], out["contact_ms"][name], flush=True)
    m = C12.info("modes", "r12+vt=zero"); f = np.array(m["f"]); eta = np.array(m["eta"])
    def density(fc): sel = (f >= fc / 2 ** 0.5) & (f < fc * 2 ** 0.5); return sel.sum() / (fc * 2 ** 0.5 - fc / 2 ** 0.5)
    out["board"] = {"n_modes": int(len(f)), "f_top_hz": float(f.max()), "eta_median": float(np.median(eta)), "eta_p10": float(np.percentile(eta, 10)), "eta_p90": float(np.percentile(eta, 90)),
                    "overlap": {str(fc): float(density(fc) * np.median(eta[(f >= fc / 2 ** 0.5) & (f < fc * 2 ** 0.5)]) * fc) for fc in (150, 1000, 3000)},
                    "density_per_hz": {str(fc): float(density(fc)) for fc in (150, 1000, 3000, 6000)}}
    print(out["board"], flush=True)
    for lab, mdl in (("board_own", "r12+-mic=playerR+-lid=open+solo=board+vt=zero"), ("best_player", BEST)):
        sh = np.array([LR.bright(C12.any_piano(mdl, [(0.0, 1.5, k, 70)], 1.5), FS)[0] for k in range(21, 109)]); st = np.abs(np.diff(sh))
        out["neighbours"][lab] = {"share_db": sh.tolist(), "median_db": float(np.median(st)), "p95_db": float(np.percentile(st, 95)), "max_db": float(st.max()),
                                  "middle_median_db": float(np.median(st[(np.arange(21, 108) >= 48) & (np.arange(21, 108) < 84)]))}
        print(lab, {k: round(v, 1) for k, v in out["neighbours"][lab].items() if k != "share_db"}, flush=True)
    json.dump(out, open(os.path.join(HERE, "brightness12.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
