"""Fit the fitted hammer's felt to Askenfelt and Jansson's contact times (the owner's research, 7 Dec).

    python3 web/docs/listening/lead-over-bed/piano2/fit_hammer.py     # fit_table.h

At each of a dozen keys, struck at 100, the felt's stiffness (a factor on Chaigne and Askenfelt's K,
in log10) is bisected until the contact - from the first touch to the last release - is the target
(piano2.h's contactTarget). A stiffer felt always shortens it, so the bisection is sound where the
target can be reached at all; where it cannot (the string throws the hammer off first) the softest
felt tried is kept and the miss is printed and written into the table's comment.
"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common2 as C2

KEYS = [21, 28, 36, 43, 50, 57, 64, 71, 78, 85, 92, 99, 108]

def target(k):
    if k <= 36: return 4.0
    return 4.0 * 0.5 ** ((k - 36) / 24) if k <= 60 else 2.0 * 0.35 ** ((k - 60) / 48)

def span(k, lg, vel=100):
    out = os.path.join(C2.BUILD, "fit.f32")
    subprocess.run([C2.PIANO2, "probe", "fit", str(C2.FS), str(k), str(vel), out, repr(lg)], check=True, capture_output=True)
    f = np.fromfile(out, dtype=np.float32); nz = np.nonzero(f > 0)[0]
    return (nz[-1] - nz[0] + 1) / C2.FS * 1000 if len(nz) else 0.0

def main():
    rows = []
    for k in KEYS:
        lo, hi = -4.0, 3.0           # log10 factor: soft (long contact) .. stiff (short)
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            (lo, hi) = (mid, hi) if span(k, mid) > target(k) else (lo, mid)
        lg = 0.5 * (lo + hi); got = span(k, lg)
        rows.append((k, lg, got)); print(k, "log10 %.3f" % lg, "contact %.2f ms (target %.2f)" % (got, target(k)), flush=True)
    miss = [r for r in rows if abs(r[2] - target(r[0])) > 0.1 * target(r[0])]
    with open(os.path.join(HERE, "fit_table.h"), "w") as f:
        f.write("// Written by fit_hammer.py: the fitted hammer's felt stiffness, log10 of a factor on Chaigne and\n"
                "// Askenfelt's K, at these keys (interpolated between), each fitted so a strike at 100 touches the\n"
                "// strings for contactTarget's time. Edit by running the script, not by hand.\n")
        f.write("// Contact reached, ms (target): %s\n" % ", ".join("%d %.2f (%.2f)" % (k, g, target(k)) for k, _, g in rows))
        if miss: f.write("// Missed by more than a tenth: %s\n" % ", ".join(str(r[0]) for r in miss))
        f.write("#pragma once\nnamespace piano2 {\nconstexpr int kFitN = %d;\n" % len(rows))
        f.write("constexpr double kFitKeys[kFitN] = { %s };\n" % ", ".join(str(k) for k, _, _ in rows))
        f.write("constexpr double kFitLog[kFitN] = { %s };\n}  // namespace piano2\n" % ", ".join("%.4f" % l for _, l, _ in rows))

if __name__ == "__main__":
    main()
