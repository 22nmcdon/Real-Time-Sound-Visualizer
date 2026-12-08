"""Round 12, measured for the owner's decision (measure only; nothing changed): what the knock by key costs, part by part.

    python3 web/docs/listening/lead-over-bed/piano12/costkk12.py     # costkk12.json (run alone on the machine: it times)

The renderer's cost verb times a render (the work only, no file written). The knock by key at the best (kk at its calibrated level)
against the same best with round 11's knock, with each part skipped in turn - the per-voice pulse and its weights, the shared keybed
bank, the drive into the 256-mode board, the shank resonator, the tick - so each part's cost is the full knock less the knock without
it. Two loads, each at 8, 16 and 32 voices: the page's (voices struck once and held 10 s, the knock firing once a voice) and a busy
one (each voice struck again every 150 ms for 10 s, the knock always firing). A core's share is the work over the seconds rendered;
each the least of five runs. Then the same with the denormal guard ("kkdn", a study switch: a constant 1e-30 at the resonators'
inputs, the sound within 1e-32), and the cheaper candidates - no drive into the board, the board reached by four shared modes - each
at the level that matches the owner's -20 dB (kkcal12.py's way) and held to the knock's tests: Keane's slope over 800 Hz and the
neighbouring keys' spread (study12.py's measures).
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common12 as C12
FS = C12.FS
BEST = "r12+hb=1200+occ+lid12=open+vt=h3"
KK = "+kk=%.2f" % json.load(open(os.path.join(HERE, "kkcal12.json")))["kk_db"]
SECS = 10.0

def notes(n, busy):
    keys = [21 + round(i * 87 / max(1, n - 1)) for i in range(n)]
    if not busy: return [(0.0, SECS, k, 90) for k in keys]
    out = []
    for i, k in enumerate(keys):
        t = 0.15 * i / n
        while t < SECS: out.append((round(t, 4), 0.2, k, 90)); t += 0.15
    return sorted(out)
def cost(model, ns):
    path = os.path.join(C12.BUILD, "costkk.txt"); open(path, "w").write("\n".join("%r %r %d %d" % x for x in ns) + "\n")
    exe = C12.build()
    return min(json.loads(subprocess.run([exe, "cost", C12.full(model), str(FS), str(SECS), path], check=True, capture_output=True, text=True, env=C12.env()).stdout)["work"]
               for _ in range(5)) / SECS

PARTS = [("board", "+kknob"), ("bank", "+kknobank"), ("shank", "+kknoshank"), ("tick", "+kknotick")]

def main():
    out = {}
    for busy in (False, True):
        for n in (8, 16, 32):
            ns = notes(n, busy); base = cost(BEST, ns); full = cost(BEST + KK, ns)
            row = {"without_knock_by_key": base, "knock_total": full - base}
            for nm, tok in PARTS: row[nm] = full - cost(BEST + KK + tok, ns)
            row["pulse_and_rest"] = cost(BEST + KK + "".join(t for _, t in PARTS), ns) - base
            row["few_board_modes"] = cost(BEST + KK + "+kkbm", ns) - base
            row["no_board"] = cost(BEST + KK + "+kknob", ns) - base
            out["%s %d" % ("busy" if busy else "held", n)] = row
            print("busy" if busy else "held", n, {k: round(100 * v, 2) for k, v in row.items()}, flush=True)
    # with the guard
    for busy in (False, True):
        for n in (8, 16, 32):
            ns = notes(n, busy); base = cost(BEST, ns); g = "+kkdn"; full = cost(BEST + KK + g, ns)
            row = {"knock_total": full - base}
            for nm, tok in PARTS: row[nm] = full - cost(BEST + KK + g + tok, ns)
            row["pulse_and_rest"] = cost(BEST + KK + g + "".join(t for _, t in PARTS), ns) - base
            row["few_board_modes"] = cost(BEST + KK + g + "+kkbm", ns) - base
            row["no_board"] = cost(BEST + KK + g + "+kknob", ns) - base
            out["guarded %s %d" % ("busy" if busy else "held", n)] = row
            print("guarded", "busy" if busy else "held", n, {k: round(100 * v, 2) for k, v in row.items()}, flush=True)
    json.dump(out, open(os.path.join(HERE, "costkk12.json"), "w"), indent=1)
    # the candidates' tests
    import kkcal12 as K, study12 as S
    import numpy as np
    P = "r12+hb=1200+occ+lid12=open+vt=zero"; want = K.low(P, P + "+kn=-300"); tests = {}
    for nm, tok in (("full", ""), ("no_board", "+kknob"), ("few_board_modes", "+kkbm")):
        lo, hi = -10.0, 50.0
        for _ in range(11):
            mid = 0.5 * (lo + hi); got = K.low(P + "+kk=%.2f" % mid + tok, P + "+kn=-300"); (lo, hi) = (mid, hi) if got < want else (lo, mid)
        kk = 0.5 * (lo + hi); m = "r12+vt=zero+kk=%.2f" % kk + tok
        sh = []
        for k in range(55, 67):
            f, Q = S.spec(C12.any_piano(m + "+solo=knock", [(0.0, 1.5, k, 70)], 1.5).sum(1)); sh.append(Q)
        Qm = np.mean(sh, axis=0); band = lambda a, b: float(np.mean(Qm[(f >= a) & (f < b)]))
        # neighbours: the whole knock's contribution (with less without), since a solo leaves out the board's part
        th = lambda y: np.array([10 * np.log10(np.sum(np.abs(np.fft.rfft(y[:int(0.1 * FS)] * np.hanning(int(0.1 * FS)))) ** 2 *
                                 ((np.fft.rfftfreq(int(0.1 * FS), 1 / FS) >= c * 2 ** (-1 / 6)) & (np.fft.rfftfreq(int(0.1 * FS), 1 / FS) < c * 2 ** (1 / 6)))) + 1e-30)
                                 for c in [50 * 2 ** (i / 3) for i in range(14)]])
        ys = {k: th(C12.any_piano(P + "+kk=%.2f" % kk + tok, [(0.0, 1.5, k, 70)], 1.5).sum(1) - C12.any_piano(P + "+kn=-300", [(0.0, 1.5, k, 70)], 1.5).sum(1)) for k in range(55, 68)}
        nb = [float(np.std(ys[k + 1] - ys[k])) for k in range(55, 67)]
        tests[nm] = {"kk_db": kk, "low_db": K.low(P + "+kk=%.2f" % kk + tok, P + "+kn=-300"), "want_db": want,
                     "keane_slope_db_oct": (band(2800, 3600) - band(700, 900)) / 2, "neighbours_rms_db": float(np.mean(nb))}
        print(nm, tests[nm], flush=True)
    out["tests"] = tests
    json.dump(out, open(os.path.join(HERE, "costkk12.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
