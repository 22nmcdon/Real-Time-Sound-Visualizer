"""Round 10's plate table: round 9's plate model (piano9/plate9.py), unchanged, written at ranks 16, 24, 32 and 88.

    python3 web/docs/listening/lead-over-bed/piano10/plate10.py     # plate10_table.h
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano9"))
import plate9 as P9, common9 as C9

def main():
    modes = C9.info("modes", "r9+eta2+alloc")
    P, _ = P9.phi(modes["f"]); P9.set_bass(P, modes["f"], modes["eta"])
    D = P.copy(); D[P9.BASS] *= 10 ** (10 / 20)
    out = ["// Written by plate10.py: round 9's plate drive table at ranks 16, 24, 32 and 88 (whole). Do not edit by hand.",
           "#pragma once", "namespace plate9 {", "constexpr int kModes = %d;" % D.shape[1]]
    for K in (16, 24, 32, 88):
        U, B, _ = P9.reduce(D, K)
        out.append("inline const double U%d[%d] = {%s};" % (K, U.size, ", ".join("%.9g" % x for x in U.ravel())))
        out.append("inline const double B%d[%d] = {%s};" % (K, B.size, ", ".join("%.9g" % x for x in B.ravel())))
    out.append("}  // namespace plate9")
    open(os.path.join(HERE, "plate10_table.h"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
