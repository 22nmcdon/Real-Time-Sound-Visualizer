"""Round 36: the board's loss floor (switch 54) - does it take the ring off B4 to B5, and leave the treble no duller?

    python3 web/docs/listening/lead-over-bed/piano36/floor36.py     # floor36.json

For the base and floors of 1.5 and 2 per cent, at v80, at the player:
  - the ring: over 0.15-0.45 s, the level at the low-loss mode each key rang most in ringmap36.json, against the key's own fundamental
    (C5 536.2, C#5 593.2, D#5 651.7, B5 739.1 Hz; B4 and C5 at 593.2 too, the owner's);
  - the treble's brightness, level-matched: over every third key from C6 to C8 and C4 to B5, the share of 2-8 kHz and the spectral
    centroid over f0 (first 300 ms), and the loudness (meter35), whose change says whether the floor turned anything down.
Null: the ring reading for the base against itself reads nought, and for the base against a render 6 dB quieter reads nought too
(it is a ratio to the key's own fundamental, so a level change cannot pass for a fix).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano33")); sys.path.insert(0, os.path.join(LOB, "piano35"))
import measure33 as M, meter35; M.loudness = meter35.loudness
B = "24=2,28=2,39=2,40=2"
FLOORS = {"base": "", "floor 1.5%": ",54=1.5", "floor 2%": ",54=2"}
RING = [(71, 593.2), (72, 593.2), (72, 536.2), (73, 593.2), (75, 651.7), (83, 739.1)]
def spec(y, a, b):
    seg = y[int(a * M.FS):int(b * M.FS)]; N = 1 << 18; return np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2, np.fft.rfftfreq(N, 1 / M.FS)
def ring_db(y, k, fm):
    P, f = spec(y, 0.15, 0.45); f0 = M.hz(k); return 10 * np.log10(P[np.abs(f - fm) < 3].max() / P[np.abs(f - f0) < 0.012 * f0].max())
def ring(a):
    k, fm, sw = a; return ring_db(M.run(M.MODEL, ["0.1 1.6 %d 80\n" % k], 0.6, sw).mean(1), k, fm)
def bright(a):
    k, sw = a; x = M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, sw); m = x.mean(1); P, f = spec(m, 0.1, 0.4)
    return 10 * np.log10(P[(f >= 2000) & (f < 8000)].sum() / P[f > 20].sum()), (P * f).sum() / P.sum() / M.hz(k), M.sone_db(M.loudness(x))
def nulls():
    y = M.run(M.MODEL, ["0.1 1.6 72 80\n"], 0.6, B).mean(1); a, b = ring_db(y, 72, 593.2), ring_db(0.5 * y, 72, 593.2); assert abs(a - b) < 1e-9; return a
if __name__ == "__main__":
    print("null: C5's ring at 593 Hz %.1f dB, the same 6 dB quieter the same" % nulls())
    from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for name, x in FLOORS.items():
            sw = B + x; r = p.map(ring, [(k, fm, sw) for k, fm in RING])
            tr = np.array(p.map(bright, [(k, sw) for k in range(84, 109, 3)])); mid = np.array(p.map(bright, [(k, sw) for k in range(60, 84, 3)]))
            out[name] = {"ring_db": {"%s at %.1f" % (M.nm(k), fm): v for (k, fm), v in zip(RING, r)},
                         "treble": dict(zip(("share_2_8k_db", "centroid_over_f0", "loudness"), tr.mean(0).tolist())), "middle": dict(zip(("share_2_8k_db", "centroid_over_f0", "loudness"), mid.mean(0).tolist()))}
            print("%-11s ring " % name + " ".join("%s %+.1f" % (n.split()[0], v) for n, v in out[name]["ring_db"].items()) +
                  " | treble 2-8k %.1f dB, centroid %.2f f0, loudness %.1f | middle 2-8k %.1f, centroid %.2f, loudness %.1f" % (*out[name]["treble"].values(), *out[name]["middle"].values()), flush=True)
    json.dump(out, open(os.path.join(HERE, "floor36.json"), "w"), indent=1)
