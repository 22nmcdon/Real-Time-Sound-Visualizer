"""Round 35, after the owner's first listening: the ring on B4 and C5 that is "still trying to have that boom" and not on D5.

    python3 web/docs/listening/lead-over-bed/piano35/ring35.py     # prints the table in README.md's "The ring on B4 and C5"

Over 0.15-0.45 s of a note held 1.6 s at v80 (the attack's ring), the level at the board's modes 592.8 and 559.9 Hz against the
note's own fundamental, and against the base's - so a change that turns the key down (masking) reads apart from one that changes
how hard the mode is rung. The modes are the board's (piano9.h's allocation, 560.2 and 593.2 Hz; their loss factors 1.69 and 1.01 per
cent, Q 59 and 99, T60 0.23 and 0.37 s).
"""
import sys, numpy as np; sys.path.insert(0, "piano33"); import measure33 as M
import sys, numpy as np; sys.path.insert(0, "piano33"); import measure33 as M
from multiprocessing import Pool
B = "24=2,28=2,39=2,40=2"
def att(a):
    k, sw = a; y = M.run(M.MODEL, ["0.1 1.6 %d 80\n" % k], 1.0, sw).mean(1); yb = M.run(M.MODEL, ["0.1 1.6 %d 80\n" % k], 1.0, B).mean(1)
    W = int(0.3 * M.FS); N = 1 << 18; f = np.fft.rfftfreq(N, 1 / M.FS)
    spec = lambda x: np.abs(np.fft.rfft(x[int(0.15 * M.FS):int(0.15 * M.FS) + W] * np.hanning(W), N)) ** 2
    P, Pb = spec(y), spec(yb); f0 = M.hz(k); own = P[np.abs(f - f0) < 0.01 * f0].max(); ownb = Pb[np.abs(f - f0) < 0.01 * f0].max()
    lv = lambda Q, c, r: 10 * np.log10(Q[np.abs(f - c) < 4].max() / r)
    return lv(P, 592.8, own), lv(P, 592.8, ownb), lv(P, 559.9, own), 10 * np.log10(own / ownb)
CASES = [("base", B), ("trims 34 (51=1)", B + ",51=1"), ("trims 35 (51=2)", B + ",51=2"), ("drive (53=1)", B + ",53=1"), ("trims 35 + drive", B + ",51=2,53=1")]
ks = [70, 71, 72, 76]
if __name__ == "__main__":
  with Pool(4) as p:
      for lab, sw in CASES:
          R = p.map(att, [(k, sw) for k in ks])
          print("%-18s " % lab + "  ".join("%s: 593 %+.0f re own f0, %+.0f re base f0; 560 %+.0f; f0 %+.1f dB" % (M.nm(k), *r) for k, r in zip(ks, R)), flush=True)
