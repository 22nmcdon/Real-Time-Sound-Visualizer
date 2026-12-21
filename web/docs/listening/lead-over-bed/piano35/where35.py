"""Round 35: where the string's key-to-key unevenness comes from - the string and hammer, or what the string passes through.

    python3 web/docs/listening/lead-over-bed/piano35/where35.py     # where35.json

tables35.py found the string alone (solo 1), with every per-key table out and one cubic for the trims, still swinging by up to 12 dB
between neighbours, in blocks of three to eight keys (C5 and C#5 among the quiet ones). The engine has three places a key can differ:
  - the hammer and the string (solo 7, the hammer's force; solo 6, the voices' raw bridge force, before any trim, board or listener);
  - the trims (none here: switch 51=2's cubic, smooth by construction);
  - the board, its modes and the listener (solo 1 less solo 6).
Each is read, at v80, for all 88 keys, as its residual off a cubic in key (the smooth part an even instrument would have), so a block
that stands out in solo 1 and not in solo 6 is made after the string.
Loudness is meter35's (--old for measure33's, whose band edges made C#6 and C#7 read 6 to 8 loud); solo 6's and 7's is read like the rest: their absolute level is arbitrary, their key-to-key shape not.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35
OLD = "--old" in sys.argv   # measure33's band-summed meter (the fault meter35.py shows) in place of meter35's
if OLD: sys.argv.remove("--old")
else: M.loudness = meter35.loudness
B = "24=2,28=2,39=2,40=2,51=2"
KEYS = list(range(21, 109)); X = (np.array(KEYS) - 64.5) / 43.5
SOLO = {"hammer force (solo 7)": "7", "raw bridge force (solo 6)": "6", "string at the player (solo 1)": "1"}
def loud(args):
    k, so = args; return M.sone_db(M.loudness(M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, B + ",15=" + so)))
def resid(L): return L - np.polyval(np.polyfit(X, L, 3), X)
def nulls():
    """A residual off a cubic reads nought for a cubic and a block of 6 dB for a block of 6 dB put in, so a block it reports is there."""
    c = 3 * X ** 3 - X + 2; assert np.abs(resid(c)).max() < 1e-9
    b = c.copy(); b[40:45] += 6; r = resid(b); assert r[40:45].mean() > 4.5, r[40:45].mean()
if __name__ == "__main__":
    nulls(); from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for name, so in SOLO.items():
            L = np.array(p.map(loud, [(k, so) for k in KEYS])); r = resid(L)
            out[name] = {"loudness": dict(zip(map(M.nm, KEYS), L.tolist())), "residual": dict(zip(map(M.nm, KEYS), r.tolist())), "residual_std": float(r.std())}
            print("%-32s residual std %.1f, largest %+.1f at %s" % (name, r.std(), r[np.abs(r).argmax()], M.nm(KEYS[np.abs(r).argmax()])), flush=True)
    r1 = np.array(list(out["string at the player (solo 1)"]["residual"].values())); r6 = np.array(list(out["raw bridge force (solo 6)"]["residual"].values()))
    out["after the string (solo 1 less solo 6)"] = {"residual": dict(zip(map(M.nm, KEYS), (r1 - r6).tolist())), "residual_std": float((r1 - r6).std()),
                                                   "correlation_1_with_6": float(np.corrcoef(r1, r6)[0, 1])}
    print("after the string: residual std %.1f; solo 1's residual correlates with solo 6's at %.2f" % ((r1 - r6).std(), np.corrcoef(r1, r6)[0, 1]))
    json.dump(out, open(os.path.join(HERE, "where35%s.json" % ("-oldmeter" if OLD else "")), "w"), indent=1)
