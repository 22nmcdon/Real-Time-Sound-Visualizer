"""Round 15's 1 and 2: the brightness anchored to round 13's best (anchor15.json).

    python3 web/docs/listening/lead-over-bed/piano15/anchor15.py

The owner, blind: round 14's every rung "too dark and muted". The phrase at mf (C.phrase(), velocities 58 to 88), its share above 2 kHz
over the whole clip: round 13's best read -19.1 dB at the player and -17.0 at the audience. First one gain on every key's treble
voicing ("bright=", a high shelf at 1.8 kHz on every voice) is bisected so the player's phrase meets round 13's;
then the audience's high band ("audg=", round 13's 6 dB under replaced by a level of its own) so the audience's does. A shelf the
same at every velocity keeps the growth with touch the lighter hammer gave: soft notes darker than the anchor, loud ones brighter.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common15 as C15
FS = C15.FS; C = C15.C
R13 = "r14+vt=b14"   # round 13's best, as round 14 played it
def share(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return 10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())
# the null: a 3 kHz tone is all over 2 kHz, its centroid 3 kHz
_t = np.arange(FS) / FS; _s = share(np.stack([np.sin(2 * np.pi * 3000 * _t)] * 2, 1)); assert _s[0] > -0.1 and abs(_s[1] - 3000) < 20
def bisect(fn, want, lo, hi, n=8):
    for _ in range(n):
        mid = 0.5 * (lo + hi); (lo, hi) = (mid, hi) if fn(mid) < want else (lo, mid)
    return 0.5 * (lo + hi)
def main(model="r15+vt=b15+lowmean+rmdec=2+tone=t15"):
    ph = C.phrase(); out = {"model": model}
    out["r13"] = {pt: share(C15.any_piano(R13 + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    out["before"] = {pt: share(C15.any_piano(model + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    g = bisect(lambda G: share(C15.any_piano(model + "+bright=%.3f" % G, ph))[0], out["r13"]["player"][0], -10, 20); out["bright"] = g
    m2 = model + "+bright=%.3f" % g
    a = bisect(lambda A: share(C15.any_piano(m2 + "+audg=%.3f+mic=audR" % A, ph))[0], out["r13"]["audience"][0], -20, 12); out["audg"] = a
    m3 = m2 + "+audg=%.3f" % a
    out["after"] = {pt: share(C15.any_piano(m3 + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    json.dump(out, open(os.path.join(HERE, "anchor15.json"), "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
