"""Round 35: the ring's and the room's new feeds (round 34's switches 44 and 45) given gains by loudness, not by RMS.

    python3 web/docs/listening/lead-over-bed/piano35/calibrate35.py     # calibrate35.json

Round 34 matched each new feed to the base's by RMS on two fixtures, and its room came out about 5 louder by loudness (the owner: "the
ring in the room is far too loud"). Here each gain is bisected (in dB) until the part alone - the ring (solo 4), the room (solo 5) - is
as loud by meter35's loudness (sones over the whole clip; measure33's counted a tone at a band's edge twice) as the base's own, at the player, on each fixture; the gain is the
geometric mean of the two.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35; M.loudness = meter35.loudness   # round 35's meter: measure33's summed bands counted a tone at a band's edge twice (meter35.py)
B = "24=2,28=2,39=2,40=2"
FIX = {"pedalled D2-D3-D4": (["pedal 0.05 1\n"] + ["0.1 3.0 %d 80\n" % k for k in (38, 50, 62)], 3.5),
       "a C4-C5 figure": (["%r %r %d 70\n" % (0.36 * i, 2.4 - 0.36 * i, 60 + d) for i, d in enumerate((0, 4, 7, 12))], 3.0)}
def loud(lines, secs, sw): return M.sone_db(M.loudness(M.run(M.MODEL, lines, secs, sw), 0.0, secs - 0.2, on=0.1))
def solve(solo, sid):
    gains = {}
    for name, (lines, secs) in FIX.items():
        want = loud(lines, secs, B + ",15=%d" % solo); lo, hi = -30.0, 15.0
        for _ in range(14):
            mid = 0.5 * (lo + hi); got = loud(lines, secs, B + ",15=%d,%d=%.5f" % (solo, sid, 10 ** (mid / 20)))
            (lo, hi) = (mid, hi) if got < want else (lo, mid)
        gains[name] = 10 ** (0.5 * (lo + hi) / 20)
    return float(np.exp(np.mean(np.log(list(gains.values()))))), gains
if __name__ == "__main__":
    out = {}
    for part, solo, sid, old in (("ring", 4, 44, 0.70), ("room", 5, 45, 1.84)):
        g, per = solve(solo, sid); out[part] = {"gain": g, "per_fixture": per, "round34_gain": old}
        print("%s: gain by loudness %.3f (round 34's by RMS %.2f); per fixture %s" % (part, g, old, {k: round(v, 3) for k, v in per.items()}), flush=True)
    json.dump(out, open(os.path.join(HERE, "calibrate35.json"), "w"), indent=1)
