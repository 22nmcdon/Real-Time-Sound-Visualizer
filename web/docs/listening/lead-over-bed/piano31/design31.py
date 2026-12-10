"""Round 31's designs from our own model (never a recording): the bass fill's filters (fill31.json) and the treble trims (treble31.json).

    python3 web/docs/listening/lead-over-bed/piano31/design31.py fill        # from piano30/flags30.json: the first draw
    python3 web/docs/listening/lead-over-bed/piano31/design31.py refine      # one pass measured through the engine with the fill on
    python3 web/docs/listening/lead-over-bed/piano31/design31.py treble      # F#6's trim solved to its neighbours' loudness

The bass fill (switch 26), round 28's fill carried over the owner's range: for each key C2 to C4 whose board path at its fundamental (both
ears' power, from its own drive place) lies more than 3 dB under the line through its twelve neighbours (the sweep's deviation), one
peaking filter (Bristow-Johnson's) at its played fundamental, Q 17 (about a semitone wide, so it reaches its neighbours' fundamentals by
under a decibel), on the board's sound at the point. Rung 1 fills half the shortfall, at most 6 dB; rung 2 all of it, at most 12. Each
point its own.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano30")); import sweep30 as W
RANGE = range(36, 61); Q = 17.0; CAP = {1: (0.5, 6.0), 2: (1.0, 12.0)}
def first():
    F = json.load(open(os.path.join(LOB, "piano30", "flags30.json"))); R = json.load(open(os.path.join(LOB, "piano30", "sweep30.json"))); out = {}
    for pt, mic in (("player", "playerR"), ("audience", "audR")):
        dev = F["points"][pt]["flags"]["board1"]["dev"]; run = {int(k): v for k, v in R["runs"][pt]["mf"].items()}
        short = {k: -dev[k - 21] for k in RANGE if dev[k - 21] < -3}
        out[mic] = {"shortfall": {W.M.nm(k): round(v, 2) for k, v in short.items()},
                    "rungs": {str(r): [[run[k]["fp"][0], Q, round(min(f * v, cap), 2)] for k, v in short.items()] for r, (f, cap) in CAP.items()}}
    json.dump(out, open(os.path.join(HERE, "fill31.json"), "w"), indent=1)
def path_at(model, k, fp, sw):
    x = W.render(model, k, "15=1,22=1,24=2" + sw, 70, 4.0)[int(0.1 * W.FS):]; P = [np.abs(np.fft.rfft(x[:, e], 1 << 18)) ** 2 for e in (0, 1)]
    return 10 * np.log10(0.5 * (10 ** (W.band(P[0], fp) / 10) + 10 ** (W.band(P[1], fp) / 10)))
def refine():
    """One pass: each filled key's path measured with its rung on against off; what the rung was meant to add and did not, added (the
    filters overlap a little, and the bank's own sum is not each filter's gain). The caps hold."""
    D = json.load(open(os.path.join(HERE, "fill31.json"))); R = json.load(open(os.path.join(LOB, "piano30", "sweep30.json")))
    for pt, model, mic in (("player", W.M.MODEL, "playerR"), ("audience", W.M.AUD, "audR")):
        for r in ("1", "2"):
            f, cap = CAP[int(r)]; got = {}
            for i, (hz, q, db) in enumerate(D[mic]["rungs"][r]):
                k = int(round(69 + 12 * np.log2(hz / 440))); want = min(f * D[mic]["shortfall"][W.M.nm(k)], cap)
                d = path_at(model, k, hz, ",26=%s" % r) - path_at(model, k, hz, ""); got[W.M.nm(k)] = [round(want, 2), round(d, 2)]
                D[mic]["rungs"][r][i][2] = round(float(np.clip(db + 0.8 * (want - d), 0, cap)), 2)
            D[mic].setdefault("refine", {})[r] = got; print(mic, r, got, flush=True)
    if "--check" not in sys.argv: json.dump(D, open(os.path.join(HERE, "fill31.json"), "w"), indent=1)   # --check: measure what the built engine does, write nothing
if __name__ == "__main__":
    {"fill": first, "refine": refine}[sys.argv[1]]()
