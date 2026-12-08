"""Round 12's 3: the knock by key's level, matched to the owner's -20 dB on the middle run's low band.

    python3 web/docs/listening/lead-over-bed/piano12/kkcal12.py     # kkcal12.json

The knock's contribution is the whole sound with it less the whole sound without it - exact, since nothing the knock does
reaches the strings - at the player, through the high band, the board's own path and the lid. Its energy under 150 Hz in the
100 ms after each strike of the middle run (A3 to E4 and back, 0.45 s a note, mf) is matched to round 11's knock board at the
owner's -20 dB, read the same way. (A first match on the knock alone left out its path into the board, and the whole sound came
out 20 dB over.)
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12, study11c as S11C
FS = C12.FS
RUN = list(range(57, 65)) + list(range(63, 56, -1))
NS = [(i * 0.45, 0.42, k, 70) for i, k in enumerate(RUN)]; SECS = len(RUN) * 0.45 + 1.5
def low(m_with, m_without):
    d = C12.any_piano(m_with, NS, SECS).sum(1) - C12.any_piano(m_without, NS, SECS).sum(1); lo = S11C.band(d)
    return float(np.mean([10 * math.log10(S11C.e(lo, t, t + 0.1)) for t, _, _, _ in NS]))

# ---- the null: a model against itself contributes nothing ----
assert low("r12+vt=zero", "r12+vt=zero") < -200

def main():
    P = "r12+hb=1200+occ+lid12=open+vt=zero"
    want = low(P, P + "+kn=-300")                    # round 11's knock at -20 dB (the base's kn), its contribution
    lo, hi = -10.0, 50.0
    for _ in range(12):
        mid = 0.5 * (lo + hi); got = low(P + "+kk=%.2f" % mid, P + "+kn=-300"); print(round(mid, 2), round(got, 2), round(want, 2), flush=True)
        (lo, hi) = (mid, hi) if got < want else (lo, mid)
    kk = 0.5 * (lo + hi)
    json.dump({"tap_low_db": want, "kk_db": kk, "key_low_db": low(P + "+kk=%.2f" % kk, P + "+kn=-300")}, open(os.path.join(HERE, "kkcal12.json"), "w"), indent=1)
    print("kk", round(kk, 2))

if __name__ == "__main__":
    main()
