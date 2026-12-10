"""The owner's "when the velocity is turned up, the lower notes' knocks get much louder, more noticeable than the actual sound" (round 33),
measured for round 34's hammer law: A0 to C3 at the player, v40, v80, v110 and v127, each part alone (the engine's solos):
  - the keybed knock (15=3) and the thump (15=2), over their first 60 ms;
  - the string (15=1) over its first 60 ms (its attack) and over 60-500 ms (its tone);
each as a level (dB) and as loudness (measure33's ISO 226 sones, on a scale where +10 is twice as loud); and how fast each grows with
velocity (dB per step from v40 to v127), the knock's against the tone's.
    python3 web/docs/listening/lead-over-bed/piano33/knock_velocity.py     # knock_velocity.json
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import measure33 as M
KEYS = (21, 24, 28, 33, 36, 40, 45, 48); VELS = (40, 80, 110, 127)
def one(args):
    k, v = args; out = {}
    for part, solo in (("knock", 3), ("thump", 2), ("string", 1)):
        x = M.run(M.MODEL, ["0.1 1.0 %d %d\n" % (k, v)], 1.2, M.BASE + ",15=%d" % solo).mean(1); i0 = int(0.1 * M.FS)
        lv = lambda a, b: 10 * np.log10(np.mean(x[i0 + int(a * M.FS):i0 + int(b * M.FS)] ** 2) + 1e-30)
        out[part + " 0-60 ms dB"] = lv(0, 0.06)
        if part == "string": out["string 60-500 ms dB"] = lv(0.06, 0.5); out["string sones"] = M.sone_db(M.loudness(x, 0.06, 0.5))
        else: out[part + " sones"] = M.sone_db(M.loudness(x, 0.0, 0.06))
    return out
if __name__ == "__main__" and "--bright" not in sys.argv:
    from multiprocessing import Pool
    with Pool(4) as p: R = dict(zip([(k, v) for k in KEYS for v in VELS], p.map(one, [(k, v) for k in KEYS for v in VELS])))
    out = {}
    for k in KEYS:
        rows = {str(v): R[(k, v)] for v in VELS}; out[M.nm(k)] = rows
        g = lambda q: (R[(k, 127)][q] - R[(k, 40)][q])
        print("%-4s " % M.nm(k) + " | ".join("v%d knock %+5.1f thump %+5.1f string-atk %+5.1f tone %+5.1f (sones: knock %4.1f tone %4.1f)" % (v, R[(k, v)]["knock 0-60 ms dB"], R[(k, v)]["thump 0-60 ms dB"], R[(k, v)]["string 0-60 ms dB"], R[(k, v)]["string 60-500 ms dB"], R[(k, v)]["knock sones"], R[(k, v)]["string sones"]) for v in (40, 127)))
        print("      growth v40->v127, dB: knock %+.1f, thump %+.1f, string attack %+.1f, tone %+.1f; knock over tone at v40 %+.1f, at v127 %+.1f" % (g("knock 0-60 ms dB"), g("thump 0-60 ms dB"), g("string 0-60 ms dB"), g("string 60-500 ms dB"), R[(k, 40)]["knock 0-60 ms dB"] - R[(k, 40)]["string 60-500 ms dB"], R[(k, 127)]["knock 0-60 ms dB"] - R[(k, 127)]["string 60-500 ms dB"]))
        out[M.nm(k)]["growth v40-v127 dB"] = {q: g(q) for q in ("knock 0-60 ms dB", "thump 0-60 ms dB", "string 0-60 ms dB", "string 60-500 ms dB")}
    json.dump(out, open(os.path.join(HERE, "knock_velocity.json"), "w"), indent=1, default=float)

def bright(args):
    """The attack's top: the whole sound's 2-8 kHz over its first 40 ms against the same band over 0.1-0.5 s (dB), and the first 40 ms'
    spectral centroid (Hz)."""
    k, v = args; x = M.run(M.MODEL, ["0.1 1.0 %d %d\n" % (k, v)], 1.2, M.BASE).mean(1); i0 = int(0.1 * M.FS)
    def band(a, b, lo, hi):
        seg = x[i0 + int(a * M.FS):i0 + int(b * M.FS)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2 / len(seg); f = np.fft.rfftfreq(len(seg), 1 / M.FS)
        return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-30), float((P * f).sum() / P.sum())
    a, c = band(0, 0.04, 2000, 8000); t, _ = band(0.1, 0.5, 2000, 8000); return a - t, c
if __name__ == "__main__" and "--bright" in sys.argv:
    from multiprocessing import Pool
    with Pool(4) as p: R = dict(zip([(k, v) for k in KEYS for v in VELS], p.map(bright, [(k, v) for k in KEYS for v in VELS])))
    out = json.load(open(os.path.join(HERE, "knock_velocity.json")))
    for k in KEYS:
        out[M.nm(k)]["attack's 2-8 kHz over the tone's, dB, by velocity"] = {str(v): R[(k, v)][0] for v in VELS}
        out[M.nm(k)]["attack's centroid Hz, by velocity"] = {str(v): R[(k, v)][1] for v in VELS}
        print("%-4s attack top over tone's: %s | centroid: %s" % (M.nm(k), " ".join("v%d %+5.1f" % (v, R[(k, v)][0]) for v in VELS), " ".join("v%d %4.0f" % (v, R[(k, v)][1]) for v in VELS)))
    json.dump(out, open(os.path.join(HERE, "knock_velocity.json"), "w"), indent=1, default=float)
