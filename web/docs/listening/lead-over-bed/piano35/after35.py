"""Round 35: what after the string makes its blocks of loud and quiet keys (C5 and C#5 6 dB quiet, F5 and F#5 7 dB loud) - the
listening point, the board, or the trims' path.

    python3 web/docs/listening/lead-over-bed/piano35/after35.py     # after35.json

where35.py found the string's bridge force even below C6 (residual off a cubic within 2.5 dB at every key below A#5) and the string
at the player (solo 1) in blocks. Here the same residual, string only at v80, C3 to C7, is read with what follows the string changed
one part at a time:
  - the base (the player's right ear, the board, the lid);
  - the second ear (38=1, the listening point crossfaded to the other ear);
  - the audience's microphone in place of the player's (the model's mic=audR);
  - one listener to 2 kHz and the cheaper board (47=2);
  - the board's low-mode loss as round 33 had it (40=0);
  - the lid removed; the plate's whole table in place of its rank-24 reduction; the early reflections, fir17, colo and occ each off;
  - the board's modes four times as dense above 300 Hz (dense=4, piano8's question), the bank off, the smooth drive off;
  - the smooth drive (round 13's: each key's board drive above 1100 Hz the board's mean, not its own point) from 600 or 350 Hz.
A block made by the listening point moves when the point moves; one made by the board stays where the board's modes are. Each
variant's residual is compared with the base's (correlation over the keys): a part whose change leaves the blocks in place is not it.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35
OLD = "--old" in sys.argv   # measure33's band-summed meter (the fault meter35.py shows) in place of meter35's
if OLD: sys.argv.remove("--old")
else: M.loudness = meter35.loudness
B = "24=2,28=2,39=2,40=2,51=2,15=1"
KEYS = list(range(48, 97)); X = (np.array(KEYS) - 72) / 24
VAR = {"base": (M.MODEL, B), "second ear (38=1)": (M.MODEL, B + ",38=1"), "audience mic": (M.AUD, B), "one listener, cheaper board (47=2)": (M.MODEL, B + ",47=2"),
       "board loss as round 33 (40=0)": (M.MODEL, B.replace("40=2", "40=0")),
       "lid removed": (M.MODEL.replace("lid12=open", "lid12=removed"), B), "the plate's whole table (plate=88)": (M.MODEL.replace("plate=24", "plate=88"), B),
       "no reflections (refl off)": (M.MODEL.replace("+refl+", "+"), B), "no fir17": (M.MODEL.replace("+fir17", ""), B), "no colo": (M.MODEL.replace("+colo+", "+"), B),
       "no occ": (M.MODEL.replace("+occ+", "+"), B), "the board's modes 4 times as dense (dense=4)": (M.MODEL + "+dense=4", B),
       "no bank": (M.MODEL.replace("+bank15=2", ""), B), "no smooth drive": (M.MODEL.replace("+smooth+", "+"), B),
       "smooth drive from 600 Hz (smlo=600)": (M.MODEL + "+smlo=600", B), "smooth drive from 350 Hz (smlo=350)": (M.MODEL + "+smlo=350", B),
       "switch 53 (the drive evened from 350 Hz, at once)": (M.MODEL, B + ",53=1")}
if len(sys.argv) > 1: VAR = {n: v for n, v in VAR.items() if n == "base" or any(a in n for a in sys.argv[1:])}   # a few by name
for _n, (_m, _s) in VAR.items(): assert _n == "base" or _m != M.MODEL or _s != B, _n   # each variant changes something (a token that did not match would not)
def loud(args):
    k, model, sw = args; return M.sone_db(M.loudness(M.run(model, ["0.1 1.0 %d 80\n" % k], 1.2, sw)))
def resid(L): return L - np.polyval(np.polyfit(X, L, 3), X)
if __name__ == "__main__":
    from multiprocessing import Pool
    out = {}; rb = None
    with Pool(4) as p:
        for name, (model, sw) in VAR.items():
            r = resid(np.array(p.map(loud, [(k, model, sw) for k in KEYS])))
            if rb is None: rb = r
            out[name] = {"residual": dict(zip(map(M.nm, KEYS), r.tolist())), "std": float(r.std()), "corr_with_base": float(np.corrcoef(r, rb)[0, 1])}
            print("%-36s std %.1f, correlation with the base %.2f; C5 %+.1f C#5 %+.1f F5 %+.1f F#5 %+.1f" % (name, r.std(), out[name]["corr_with_base"],
                  *(out[name]["residual"][n] for n in ("C5", "C#5", "F5", "F#5"))), flush=True)
    json.dump(out, open(os.path.join(HERE, "after35%s.json" % ("-oldmeter" if OLD else "")), "w"), indent=1)
