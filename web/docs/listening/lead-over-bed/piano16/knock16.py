"""Round 16's 3: the knock measured as the ear hears it, key by key, at pp, mf and ff (measures16.knock_bands).

    python3 web/docs/listening/lead-over-bed/piano16/knock16.py MODEL [MODEL ...]    # prints, and writes knock16-<tag>.json

Each key, C3 to C7, struck alone for 1.5 s at the player as heard (the lid and the room), velocities 45, 70 and 100 (round 15's
velocity figure). The window is timed from the model's own key-bottom (the renderer's "keybottom" verb: the knock's t0). The
agreement with the owner's ear, decided before the measure was first run: on round 15's best, at each velocity, C5 stands at least
2 phons over its six neighbours' median in the total and is the largest such from C4 to C6.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common16 as C16, measures16 as M
from concurrent.futures import ProcessPoolExecutor
KEYS = list(range(48, 97)); VELS = (45, 70, 100)

def keybottom(model, k, v):
    return json.loads(subprocess.run([C16.build(), "keybottom", C16.full(model), str(C16.FS), str(k), str(v)], capture_output=True, text=True, env=C16.env(), check=True).stdout)["t0"]

def calibrate(model="r16"):
    """dB SPL at a mean square of one: C4 at mf, held, 72 dB SPL over 50 to 300 ms at the player (a piano at mf, at the bench). Fixed
    on round 15's best, so every model is read on one scale."""
    return 72.0 - M.lev(C16.any_piano(model, [(0.0, 1.5, 60, 70)], 1.5), 0.05, 0.3)

def one(args):
    model, k, v, cal = args; M.CAL = cal
    x = C16.any_piano(model, [(0.1, 1.5, k, v)], 1.6); kb = keybottom(model, k, v); b, refs = M.knock_bands(x, k, kb, on=0.1)
    q = C16.any_piano(model + "+noknock16+nolow16", [(0.1, 1.5, k, v)], 1.6); bb = M.knock_b(x, q, k, kb, on=0.1, refs=refs)
    return k, v, b, bb

def run(model, cal):
    with ProcessPoolExecutor(4) as ex: rows = list(ex.map(one, [(model, k, v, cal) for v in VELS for k in KEYS]))
    out, outb = {}, {}
    for k, v, b, bb in rows: out.setdefault(str(v), {})[str(k)] = b; outb.setdefault(str(v), {})[str(k)] = bb
    return out, outb

def summary(res):
    s = {}
    for v in VELS:
        tot = [sum(res[str(v)][str(k)].values()) for k in KEYS]
        over = {k: M.over_neighbours(tot, KEYS, k) for k in KEYS}
        bands = {g: {k: M.over_neighbours([res[str(v)][str(j)][g] for j in KEYS], KEYS, k) for k in KEYS} for g in (1, 2, 3)}
        mid = {k: over[k] for k in range(60, 85)}; top = sorted(mid, key=lambda k: -mid[k])[:4]
        st = np.abs(np.diff([M.phon_of(t) for t in tot]))
        s[str(v)] = {"over": over, "bands": {str(g): bands[g] for g in bands}, "top": top, "C5": over[72], "names_C5": bool(over[72] >= 2 and top[0] == 72),
                     "steps": {"median": float(np.median(st)), "p95": float(np.percentile(st, 95))}, "phon": {k: M.phon_of(t) for k, t in zip(KEYS, tot)}}
    return s

if __name__ == "__main__":
    cal = calibrate(); print("calibration %.2f dB" % cal)
    for model in sys.argv[1:]:
        res, resb = run(model, cal); sm = summary(res); smb = summary(resb)
        tag = model.replace("+", "_").replace("=", "")[:80]
        json.dump({"model": model, "cal": cal, "res": res, "summary": sm, "resB": resb, "summaryB": smb}, open(os.path.join(C16.BUILD, "knock16-%s.json" % tag), "w"), default=float)
        for lab, sm in (("A", sm), ("B", smb)):
          print(model, "measure", lab)
          for v in VELS:
            q = sm[str(v)]
            print("  vel %d: C5 %+.1f phon over its neighbours (bands %+.1f %+.1f %+.1f); C4-C6's largest %s; names C5: %s; steps %.1f / %.1f"
                  % (v, q["C5"], q["bands"]["1"][72], q["bands"]["2"][72], q["bands"]["3"][72], ["%s %+.1f" % (k, q["over"][k]) for k in q["top"]], q["names_C5"], q["steps"]["median"], q["steps"]["p95"]))
            print("     D3 %+.1f  C4 %+.1f  C6 %+.1f | phon C5 %.1f" % (q["over"][50], q["over"][60], q["over"][84], q["phon"][72]))
