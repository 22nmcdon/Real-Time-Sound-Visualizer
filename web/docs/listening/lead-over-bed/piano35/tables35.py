"""Round 35: the trims as smooth design curves fitted on the base alone (switch 51=2; table vt_s35, the voicing tone_s34 as round 34's), to the
string's own loudness (string only, solo 1) - round 34 fitted them to the whole sound with its room too loud, and turned the strings down
where the room dominated (C5 by 11) and up in the treble (by up to 16). A copy of round 34's tables34.py with those two changes.

    python3 web/docs/listening/lead-over-bed/piano35/tables35.py     # tables/vt_s35.txt, tables35.json (rebuilds the engine)

The base's trims are per-key tables (piano4's trimDb and round 5's vt_n5, swinging by 20 dB between neighbours), fitted to a loudness
meter the review showed misjudges the bass and the treble, and its voicing a per-key table at its limits (tone_t16). Here:
  - the voicing: a cubic through the voicing that plays today (tone_t16, nought where it has no key) - which comes out nearly flat,
    -0.3 to +1.4 dB, the table's swings being corrections that cancel;
  - the trims: at each of the table's velocities (40, 80, 110), one cubic in key, fitted so that every key's loudness (meter35's; measure33's ISO
    226 sones, 30-500 ms of a note held 1 s, at the player) comes as near as a cubic can to the base's mean loudness at that velocity -
    an even instrument at the level it has. Two passes on the engine itself (a trim moves loudness about one for one).
Nothing is fitted to one key: each key's residual - its loudness off the even line once the curve is in - is reported, and the review's
mark is +-3 dB; a key past it is a design fault to find, not a key to trim.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano33")); import measure33 as M
import meter35; M.loudness = meter35.loudness   # round 35's meter: measure33's summed bands counted a tone at a band's edge twice (meter35.py)
B34 = "24=2,28=2,39=2,40=2,15=1"; R34 = B34 + ",51=2";   # the base, string only; and with the smooth tables
KEYS = list(range(21, 109)); VELS = (40, 80, 110)
def loud(args):
    k, v, sw = args; return M.sone_db(M.loudness(M.run(M.MODEL, ["0.1 1.0 %d %d\n" % (k, v)], 1.2, sw)))
def all_loud(sw):
    from multiprocessing import Pool
    with Pool(4) as p: r = p.map(loud, [(k, v, sw) for v in VELS for k in KEYS])
    return {v: np.array(r[i * 88:(i + 1) * 88]) for i, v in enumerate(VELS)}
def main():
    x = (np.array(KEYS) - 64.5) / 43.5; tab = os.path.join(HERE, "tables", "vt_s35.txt")
    base = all_loud(B34); target = {v: float(np.mean(base[v])) for v in VELS}
    trims = {v: np.zeros(88) for v in VELS}; hist = []
    for it in range(3):
        np.savetxt(tab, np.column_stack([KEYS] + [trims[v] for v in VELS]), fmt=["%d", "%.4f", "%.4f", "%.4f"])
        subprocess.run([sys.executable, os.path.join(LOB, "piano26", "build.py")], check=True, capture_output=True)
        L = all_loud(R34); res = {v: L[v] - target[v] for v in VELS}
        hist.append({v: float(np.abs(res[v] - np.polyval(np.polyfit(x, res[v], 3), x)).max()) for v in VELS})
        print("pass %d: mean off the level %s; largest residual off a cubic %s" % (it, {v: round(float(np.mean(res[v])), 1) for v in VELS}, {v: round(hist[-1][v], 1) for v in VELS}), flush=True)
        if it == 2: break
        for v in VELS: trims[v] = trims[v] - np.polyval(np.polyfit(x, res[v], 3), x)
    resid = {v: L[v] - target[v] for v in VELS}
    out = {"target_sone_db": target, "trims_db": {str(v): dict(zip(map(M.nm, KEYS), trims[v].tolist())) for v in VELS},
           "base_loudness": {str(v): dict(zip(map(M.nm, KEYS), base[v].tolist())) for v in VELS},
           "new_loudness": {str(v): dict(zip(map(M.nm, KEYS), L[v].tolist())) for v in VELS},
           "residual": {str(v): dict(zip(map(M.nm, KEYS), resid[v].tolist())) for v in VELS},
           "keys_past_3": {str(v): [M.nm(k) for k, r in zip(KEYS, resid[v]) if abs(r) > 3] for v in VELS},
           "base_spread": {str(v): float(np.std(base[v])) for v in VELS}, "new_spread": {str(v): float(np.std(L[v])) for v in VELS}}
    json.dump(out, open(os.path.join(HERE, "tables35.json"), "w"), indent=1)
    for v in VELS: print("v%d: loudness spread (std) base %.1f -> %.1f; keys past +-3: %s" % (v, out["base_spread"][str(v)], out["new_spread"][str(v)], out["keys_past_3"][str(v)]))
if __name__ == "__main__": main()
