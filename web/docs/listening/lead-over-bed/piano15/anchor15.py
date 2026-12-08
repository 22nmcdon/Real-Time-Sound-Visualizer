"""Round 15's 1 and 2: the brightness anchored to round 13's best (anchor15.json).

    python3 web/docs/listening/lead-over-bed/piano15/anchor15.py

The owner, blind: round 14's every rung "too dark and muted"; then, after it, round 13 too bright: the anchor is halfway. The phrase at mf (C.phrase(), velocities 58 to 88), its share above 2 kHz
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
R14 = "r15+vt=b15"  # round 14's best
def anchor(model, ph, want_pl, want_au, cen_pl=None):
    """bright (and, given a centroid, warm, alternately, three rounds) for the player's phrase; then audg for the audience's share."""
    w = 0.0
    for _ in range(3 if cen_pl else 1):
        g = bisect(lambda G: share(C15.any_piano(model + "+bright=%.3f+warm=%.3f" % (G, w), ph))[0], want_pl, -15, 25)
        if cen_pl: w = bisect(lambda W: -share(C15.any_piano(model + "+bright=%.3f+warm=%.3f" % (g, W), ph))[1], -cen_pl, -12, 12)
    a = bisect(lambda A: share(C15.any_piano(model + "+bright=%.3f+warm=%.3f+audg=%.3f+mic=audR" % (g, w, A), ph))[0], want_au, -25, 12)
    m = model + "+bright=%.3f+warm=%.3f+audg=%.3f" % (g, w, a)
    return {"bright": g, "warm": w, "audg": a, "after": {pt: share(C15.any_piano(m + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}}
def main(model="r15+vt=b15+hr=lt15+lowmean+rmdec=2+tone=t15+atilt=12+ptilt=-10"):
    """The owner, after round 14: round 13 too bright, round 14 too dark - the anchor is halfway, in the share over 2 kHz (dB) at each
    point; the centroid follows (it is read, not fitted). Round 13's and round 14's levels are solved too, for the page's comparison of
    the three on the best."""
    ph = C.phrase(); out = {"model": model}
    out["r13"] = {pt: share(C15.any_piano(R13 + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    out["r14"] = {pt: share(C15.any_piano(R14 + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    out["mid"] = {pt: [0.5 * (out["r13"][pt][0] + out["r14"][pt][0]), 0.5 * (out["r13"][pt][1] + out["r14"][pt][1])] for pt in ("player", "audience")}
    out["anchors"] = {lab: anchor(model, ph, out[lab]["player"][0], out[lab]["audience"][0], out[lab]["player"][1]) for lab in ("mid", "r13", "r14")}
    out["bright"] = out["anchors"]["mid"]["bright"]; out["warm"] = out["anchors"]["mid"]["warm"]; out["audg"] = out["anchors"]["mid"]["audg"]
    json.dump(out, open(os.path.join(HERE, "anchor15.json"), "w"), indent=1); print(json.dumps({k: out[k] for k in ("r13", "r14", "mid", "anchors")}, indent=0))
if __name__ == "__main__": main()
