"""Round 31's sweep: round 30's (piano30/sweep30.py), the release added, run again with each of round 31's switches on.

    python3 web/docs/listening/lead-over-bed/piano31/sweep31.py            # sweep31.json, then the flags: flags31.json (about an hour on four cores)
    python3 web/docs/listening/lead-over-bed/piano31/sweep31.py --flags    # the flags again, no rendering

At mf, both points, every key, with the crossfaded hammer (24=2), the base and each switch:
  release   the whole sound after key-up, no pedal: held 0.5 s, the time it takes to fall 20 dB from its level just before (10 ms frames,
            at most 1.2 s; log10 in the flags), and how far it has fallen 150 ms after (dB). A line fitted to the decay, tried first, read the
            damper's landing (about 100 ms after the key-up, 38 dB in 20 ms at E6) as part of a slow slope.
The rule is round 30's with two changes from the owner's ear (11 Dec): the onset over the tail no longer flags a key on its own (F7, its
one such flag, "doesn't sound wrong"), and the release joins the heard measures, alone and by its steps (a step is how the damper's edge
at F6 shows). B5, which the ear cleared too, was flagged on its paths (board -2.3 and room -3.1 spreads, with more thud): stronger
numbers than B6's, which the ear kept, so no threshold on these measures parts them - it stays listed, and the write-up says so.
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano30")); import sweep30 as W
M = W.M; KEYS = W.KEYS; FS = W.FS
CONFIGS = [("base", "24=2", True), ("bass fill 1", "24=2,26=1", True), ("bass fill 2", "24=2,26=2", True), ("break blend", "24=2,27=1", True),
           ("damper 1", "24=2,28=1", False), ("damper 2", "24=2,28=2", False), ("damper 3", "24=2,28=3", False), ("treble 1", "24=2,29=1", False), ("treble 2", "24=2,29=2", False),
           ("treble 3", "24=2,29=3", False), ("room moving", "24=2,30=1", False)]
def release(model, k, sw):
    """The release: held 0.5 s, then how long the whole sound takes to fall 20 dB from its level just before the key-up (10 ms frames,
    capped at 1.2 s), and how far it has fallen 150 ms after."""
    n = os.path.join(W.TMP, "r%d.txt" % k); o = os.path.join(W.TMP, "r%d.f32" % k)
    open(n, "w").write("%r %r %d %d\n" % (M.ON, 0.5, k, 70)); import subprocess
    subprocess.run([M.API, model, str(FS), "2.0", n, o, "128", sw], check=True)
    x = np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64).mean(1); os.remove(n); os.remove(o)
    r0 = M.ON + 0.5; fr = int(0.01 * FS); lv = lambda a: 10 * np.log10(np.mean(x[int(a * FS):int(a * FS) + fr] ** 2) + 1e-30)
    ref = lv(r0 - 0.02); t20 = 1.2
    for t in np.arange(r0, r0 + 1.2, 0.01):
        if lv(t) < ref - 20: t20 = t - r0; break
    return {"release": float(max(t20, 0.01)), "release_drop": ref - lv(r0 + 0.15)}
def run(model, sw, path):
    out = {}
    with ThreadPoolExecutor(4) as ex:
        sol = list(ex.map(lambda k: W.key_solo(model, k, sw, 70), KEYS)); ful = list(ex.map(lambda k: W.key_full(model, k, sw, 70), KEYS))
        rel = list(ex.map(lambda k: release(model, k, sw), KEYS))
        for k, a, b, c in zip(KEYS, sol, ful, rel): out[k] = {**a, **b, **c}
        if path:
            pa = list(ex.map(lambda k: W.key_path(model, k, sw, out[k]["fp"]), KEYS))
            for k, a in zip(KEYS, pa): out[k].update(a)
    return out
def measures(mf, contacts):
    A = W.measures({"mf": mf}, {"mf": contacts})
    A["release"] = [float(np.log10(mf[k]["release"])) for k in KEYS]; A["release_drop"] = [mf[k]["release_drop"] for k in KEYS]
    return A
def flagged(F):
    """Round 30's rule, the onset out of 'heard alone', the release in (its trend alone over 3 spreads, or a step)."""
    out = W.flagged(F)
    for k in list(out):
        out[k] = [m for m in out[k] if not (m[0] == "heard alone" and m[1] == "onset")]
        if not out[k]: del out[k]
    for i, k in enumerate(KEYS):
        f = F["release"]; z = f["dev"][i] / (f["trend_sd"] or 1)
        if abs(z) > W.T_CAUSE + 1: out.setdefault(M.nm(k), []).append(["heard alone", "release", "%+.1f" % z])
        if f["step"][i]: out.setdefault(M.nm(k), []).append(["the damper", "release", "a step of %+.2f (log10 T60)" % f["step"][i]])
    return out
def main():
    J = os.path.join(HERE, "sweep31.json")
    if "--flags" not in sys.argv:
        R = {"contacts": json.load(open(os.path.join(LOB, "piano30", "sweep30.json")))["contacts"]["crossfaded"]["mf"], "runs": {}}
        if os.path.exists(J): R = json.load(open(J))
        for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
            for name, sw, path in CONFIGS:
                key = "%s|%s" % (pt, name)
                if key in R["runs"]: continue
                r = run(model, sw, path)
                if not path:   # the paths do not depend on these switches: the base's
                    b = R["runs"]["%s|base" % pt]
                    for k in KEYS: r[k].update({q: v for q, v in b[str(k) if str(k) in b else k].items() if q.startswith(("board", "room"))})
                R["runs"][key] = r; json.dump(R, open(J, "w"), default=float); print(key, "done", flush=True)
    R = json.load(open(J)); out = {"points": {}}
    for pt in ("player", "audience"):
        base = None; P = {}
        for name, sw, path in CONFIGS:
            mf = {int(k): v for k, v in R["runs"]["%s|%s" % (pt, name)].items()}; A = measures(mf, R["contacts"]); F = W.flag_all(A); fl = flagged(F)
            P[name] = {"measures": A, "flags": F, "flagged": fl}
            if name == "base": base = fl
            pairs = lambda f: {(k, m[0], m[1]) for k, ms in f.items() for m in ms}
            P[name]["cleared"] = sorted(pairs(base) - pairs(fl)); P[name]["added"] = sorted(pairs(fl) - pairs(base))
            print(pt, "%-12s" % name, "%2d keys" % len(fl), "cleared", P[name]["cleared"] if name != "base" else "", "added", P[name]["added"] if name != "base" else "", flush=True)
        out["points"][pt] = P
    json.dump(out, open(os.path.join(HERE, "flags31.json"), "w"), default=float)
if __name__ == "__main__": main()
