"""Fit the share of Bensa et al.'s losses the string takes, key by key, so the top falls as theirs (round 5, t3).

    python3 web/docs/listening/lead-over-bed/piano5/fit_bensa.py     # bensa_table.h

Round 4's b gave the string 0.8 of Bensa's losses everywhere, and the bridge's prompt stage on top of them
overshot: C7 at 167 dB/s, C8 at 395. Here the share is bisected at five keys until the fundamental's fall over
20 to 300 ms (the research's measure 2.4 a, measures4.py's `rate`) at 2.2 m/s (Bensa's measuring speed) is the
target: log-linear by key through C6's 42 dB/s (Eq. 37, b1 and b2), C7's 90 and C8's 160 (the research's
figures). It is fitted with the struck key out of the halo (t2), so it reads the string and not its echo.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano4"))
import common5 as C5
import measures4 as M4

KEYS = [84, 90, 96, 102, 108]
def target(k):
    pts = [(84, 42.0), (96, 90.0), (108, 160.0)]
    for (a, ta), (b, tb) in zip(pts, pts[1:]):
        if k <= b: return math.exp(math.log(ta) + (math.log(tb) - math.log(ta)) * (k - a) / (b - a))
    return pts[-1][1]

def fall(k, share):
    y = M4.mono(C5.piano5("base+t2+t3+share=%.4f" % share, [(0.0, 1.5, k, C5.velocity_of(2.2))], 1.5))
    return M4.rate(M4.band(y, M4.hz(k)))

def main():
    rows = []
    for k in KEYS:
        lo, hi = 0.05, 1.5
        for _ in range(14):
            mid = math.sqrt(lo * hi)
            (lo, hi) = (lo, mid) if fall(k, mid) > target(k) else (mid, hi)
        s = math.sqrt(lo * hi); got = fall(k, s); rows.append((k, s, got))
        print(k, "share %.3f" % s, "fall %.0f dB/s (target %.0f)" % (got, target(k)), flush=True)
    with open(os.path.join(HERE, "bensa_table.h"), "w") as f:
        f.write("// Written by fit_bensa.py: the share of Bensa et al.'s losses the string takes, by key (interpolated between).\n")
        f.write("// Fall reached, dB/s (target): %s\n" % ", ".join("%d %.0f (%.0f)" % (k, g, target(k)) for k, _, g in rows))
        f.write("#pragma once\nnamespace piano5 {\nconstexpr int kShareN = %d;\n" % len(rows))
        f.write("constexpr double kShareKeys[kShareN] = { %s };\n" % ", ".join(str(k) for k, _, _ in rows))
        f.write("constexpr double kShare[kShareN] = { %s };\n" % ", ".join("%.4f" % s for _, s, _ in rows))
        f.write("""inline double shareOf(int key) {
  if (kShareN == 1 || key <= kShareKeys[0]) return kShare[0];
  for (int i = 1; i < kShareN; i++) if (key <= kShareKeys[i])
    return kShare[i - 1] + (kShare[i] - kShare[i - 1]) * (key - kShareKeys[i - 1]) / (kShareKeys[i] - kShareKeys[i - 1]);
  return kShare[kShareN - 1];
}
}  // namespace piano5
""")

if __name__ == "__main__":
    main()
