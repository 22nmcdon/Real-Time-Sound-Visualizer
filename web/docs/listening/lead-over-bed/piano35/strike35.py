"""Round 35: the strike point placed on the string's whole loop (switch 52) - does the raw string's treble come even, and is the
tuning kept?

    python3 web/docs/listening/lead-over-bed/piano35/strike35.py     # strike35.json

where35.py found the raw bridge force (solo 6) even to B5 and swinging above it - G6 to A6 8 to 9 dB under a smooth line, C#7 8
over - and the voice's own numbers showed why: the hammer's side of the string was the strike ratio of the loop's whole samples,
not of the loop, and rounded to a sample (piano2.h, round 35's note). Here, for 52=0 (as it was), 1 (the ratio of the whole loop,
rounded) and 2 (to a fraction of a sample), at v80, every key from C5 to C8:
  - the raw bridge force's loudness (solo 6, meter35's sones), its residual off a cubic over C5-C8, and the largest step between neighbours;
  - the same for the string at the player (solo 1), with round 35's smooth trims (51=2), which were fitted with 52=0;
  - the fundamental's pitch against 52=0's (cents, from 0.3 to 1.1 s of solo 6): 2 must keep the tuning, 1 keeps it by construction.
    At v80 the strike's own dynamics move a few keys' pitch by 1 to 3 cents (D#6, D7: the base's moves as much between v20 and v80);
    at v20 every key is within 0.03 cents, which test26.py holds.
Nulls: the pitch reader finds 5 cents put into a sine; the residual reads a 6 dB step put into a smooth line.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35; M.loudness = meter35.loudness   # round 35's meter (meter35.py)
B = "24=2,28=2,39=2,40=2,51=2"
KEYS = list(range(72, 109)); X = (np.array(KEYS) - 90) / 18
def pitch(y, f0):
    """The fundamental's frequency by a zero-padded spectrum's peak near f0, refined by a parabola."""
    seg = y[int(0.3 * M.FS):int(1.1 * M.FS)]; N = 1 << 20; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); f = np.fft.rfftfreq(N, 1 / M.FS)
    m = (f > f0 * 0.97) & (f < f0 * 1.03); i = np.where(m)[0][np.argmax(P[m])]
    a, b, c = np.log(P[i - 1:i + 2]); return f[i] + 0.5 * (a - c) / (a - 2 * b + c) * (f[1] - f[0])
def one(args):
    k, s = args; ln = ["0.1 1.2 %d 80\n" % k]
    raw = M.run(M.MODEL, ln, 1.3, B + ",52=%d,15=6" % s); st = M.run(M.MODEL, ln, 1.3, B + ",52=%d,15=1" % s)
    return M.sone_db(M.loudness(raw)), M.sone_db(M.loudness(st)), pitch(raw.mean(1), M.hz(k))
def resid(L): return L - np.polyval(np.polyfit(X, L, 3), X)
def nulls():
    t = np.arange(int(1.3 * M.FS)) / M.FS; f = 1000 * 2 ** (5 / 1200)
    got = 1200 * np.log2(pitch(np.sin(2 * np.pi * f * t), 1000.0) / 1000); assert abs(got - 5) < 0.2, got
    c = X ** 3 - X; b = c.copy(); b[18:] += 6; assert np.abs(np.diff(resid(b))).max() > 4, "a step reads"
    assert np.abs(resid(c)).max() < 1e-9
if __name__ == "__main__":
    nulls(); from multiprocessing import Pool
    out = {}; p0 = None
    with Pool(4) as p:
        for s in (0, 1, 2):
            R = np.array(p.map(one, [(k, s) for k in KEYS])); r6, r1 = resid(R[:, 0]), resid(R[:, 1])
            if p0 is None: p0 = R[:, 2]
            cents = 1200 * np.log2(R[:, 2] / p0)
            out["52=%d" % s] = {"raw_residual": dict(zip(map(M.nm, KEYS), r6.tolist())), "string_residual": dict(zip(map(M.nm, KEYS), r1.tolist())),
                                "raw_std": float(r6.std()), "raw_largest_step": float(np.abs(np.diff(R[:, 0])).max()),
                                "string_std": float(r1.std()), "string_largest_step": float(np.abs(np.diff(R[:, 1])).max()),
                                "cents_vs_0": dict(zip(map(M.nm, KEYS), cents.tolist())), "largest_cents": float(np.abs(cents).max())}
            o = out["52=%d" % s]
            print("52=%d: raw std %.1f, largest step %.1f | string std %.1f, largest step %.1f | pitch off 52=0 by at most %.2f cents" % (
                s, o["raw_std"], o["raw_largest_step"], o["string_std"], o["string_largest_step"], o["largest_cents"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "strike35.json"), "w"), indent=1)
