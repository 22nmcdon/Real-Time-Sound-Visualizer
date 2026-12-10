"""C5, part by part (round 33's follow-up to the owner's "the C5 boom is not gone, still there", heard with the board at x3 in the string
solo, while measure33's boom fell 26 dB - so what the owner hears is not what that measure reads).

    python3 web/docs/listening/lead-over-bed/piano33/c5parts.py         # c5parts.json, and the ladder's clips with --clips

Each configuration plays B4, C5 and D5 at mf at the player, and reads:
  - C5's loudness (measure33's ISO 226 sones, 30-500 ms) over B4's and D5's mean, on a scale where +10 is twice as loud;
  - where C5's excess lies: its third-octave levels over B4's and D5's mean, the first 300 ms, the three largest bands;
  - C5's level by time: its 0-40 ms, 40-300 ms and 300-800 ms over its neighbours' mean, in dB.
The configurations take each part alone (the engine's solos) and each part out (its switches), with the trims from one smooth curve
(switch 42) and the listener at the audience (switch 38) beside them.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import measure33 as M
B = M.BASE
CONF = [("the whole sound", B), ("the string through the board and the listener (string only)", B + ",15=1"),
        ("the string alone, before trim, board and listener (its raw bridge force)", B + ",15=6"),
        ("the thump alone", B + ",15=2"), ("the keybed knock alone", B + ",15=3"), ("the ring alone", B + ",15=4"), ("the room alone", B + ",15=5"),
        ("without the thump", B + ",0=2"), ("without the knock", B + ",2=0"), ("without the ring", B + ",4=1"), ("without the room", B + ",5=1"),
        ("without the duplex", B + ",8=1"), ("the trims from one smooth curve", B + ",42=1"), ("string only, trims from one smooth curve", B + ",15=1,42=1"),
        ("at the audience", B + ",38=1"), ("the board's low modes x3", B + ",40=2"), ("string only, board x3", B + ",15=1,40=2")]
KEYS = (71, 72, 74)
def render(k, sw): return M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.3, sw)
def thirds(x, a, b):
    m = x.mean(1) if x.ndim == 2 else x; seg = m[int((0.1 + a) * M.FS):int((0.1 + b) * M.FS)]
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / M.FS)
    return np.array([10 * np.log10(P[(f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))].sum() + 1e-30) for fc in M.ISO_F])
def lev(x, a, b): m = x.mean(1); return 10 * np.log10(np.mean(m[int((0.1 + a) * M.FS):int((0.1 + b) * M.FS)] ** 2) + 1e-30)
def one(name, sw):
    X = {k: render(k, sw) for k in KEYS}; nb = lambda f: 0.5 * (f(X[71]) + f(X[74]))
    loud = {M.nm(k): M.sone_db(M.loudness(X[k])) for k in KEYS}
    ex = thirds(X[72], 0, 0.3) - nb(lambda x: thirds(x, 0, 0.3)); top = np.argsort(ex)[::-1][:3]
    return {"loudness": loud, "C5 over neighbours (sone scale)": loud["C5"] - 0.5 * (loud["B4"] + loud["D5"]),
            "C5's largest excess, third octaves (Hz: dB)": {str(M.ISO_F[i]): round(float(ex[i]), 1) for i in top},
            "C5 over neighbours by time (dB)": {w: round(float(lev(X[72], a, b) - nb(lambda x: lev(x, a, b))), 1) for w, (a, b) in (("0-40 ms", (0, 0.04)), ("40-300 ms", (0.04, 0.3)), ("300-800 ms", (0.3, 0.8)))}}
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: R = dict(zip([c[0] for c in CONF], p.starmap(one, CONF)))
    json.dump(R, open(os.path.join(HERE, "c5parts.json"), "w"), indent=1, default=float)
    for n, r in R.items():
        print("%-72s C5 %+5.1f | by time %s | excess at %s" % (n, r["C5 over neighbours (sone scale)"], r["C5 over neighbours by time (dB)"], r["C5's largest excess, third octaves (Hz: dB)"]))
