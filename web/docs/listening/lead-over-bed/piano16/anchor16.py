"""Round 16's 5: the brightness control's default and its travel, solved on the final voicing (anchor16.json).

    python3 web/docs/listening/lead-over-bed/piano16/anchor16.py MODEL    # MODEL: the best without its brightness, with its voicing

The owner, after round 15: round 14's brightness at the player and the audience, round 13's "maybe a bit too bright", "it really depends
on what I would be playing" - a control. It stands for the hammers' voicing: every voice through round 15's two shelves (an RBJ high
shelf at 1.8 kHz, "bright", and a low one at 300 Hz, "warm", which holds the centroid), the same at every velocity, so the lighter
hammer's growth with touch is kept. Round 14's and round 13's levels are solved on the model as it will play (the share over 2 kHz of
the mf phrase at the player, bright bisected; then the centroid, warm bisected; three rounds), and the control's seven positions run
in equal steps of both shelves' dB from half the span darker than round 14 (position 0) through round 14 (2, the default) to round 13
(6). The audience's own high band (round 15's 2) is left as round 15 has it (the owner: no preference there; do not chase it).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common16 as C16
FS = C16.FS; C = C16.C
A15 = json.load(open(os.path.join(os.path.dirname(HERE), "piano15", "anchor15.json")))
def share(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return 10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())
_t = np.arange(FS) / FS; _s = share(np.stack([np.sin(2 * np.pi * 3000 * _t)] * 2, 1)); assert _s[0] > -0.1 and abs(_s[1] - 3000) < 20   # the null
def bisect(fn, want, lo, hi, n=9):
    for _ in range(n):
        mid = 0.5 * (lo + hi); (lo, hi) = (mid, hi) if fn(mid) < want else (lo, mid)
    return 0.5 * (lo + hi)
def tok(b, w): return "+bright=%.3f+warm=%.3f" % (b, w)
def solve(model, ph, want, cen):
    w = 0.0; g = 0.0
    for _ in range(3):
        g = bisect(lambda G: share(C16.any_piano(model + tok(G, w), ph))[0], want, -10, 25)
        w = bisect(lambda W: -share(C16.any_piano(model + tok(g, W), ph))[1], -cen, -12, 14)
    return g, w
def positions(a):
    b14, w14, b13, w13 = a["r14"]["bright"], a["r14"]["warm"], a["r13"]["bright"], a["r13"]["warm"]
    return [(b14 + (p - 2) * (b13 - b14) / 4, w14 + (p - 2) * (w13 - w14) / 4) for p in range(7)]
def main(model):
    ph = C.phrase(); out = {"model": model}
    for lab in ("r14", "r13"):
        g, w = solve(model, ph, A15[lab]["player"][0], A15[lab]["player"][1]); m = model + tok(g, w)
        out[lab] = {"bright": g, "warm": w, "after": {pt: share(C16.any_piano(m + mic, ph)) for pt, mic in (("player", ""), ("audience", "+mic=audR"))},
                    "want": A15[lab]}
    out["positions"] = positions(out); out["default"] = 2
    json.dump(out, open(os.path.join(HERE, "anchor16.json"), "w"), indent=1); print(json.dumps(out, indent=0))
if __name__ == "__main__": main(sys.argv[1])
