"""Round 24's (2), the thump read more closely: the "thump" part (the voice's part under 0.7 of its fundamental, split by a Linkwitz-Riley pair at
24 dB an octave) holds what lies under 0.7 f0 and what the crossover lets through from the fundamental itself, about 14 dB down half an octave
over. This splits that part's first 100 ms by frequency: under 0.7 f0 (the impact's own low content: the thump proper) and over (the leak),
each against the string's first 100 ms, as measure24.py reads.

    python3 web/docs/listening/lead-over-bed/piano24/split24.py     # split24.json (the renders are measure24.py's, cached)
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common24 as C24, measure24 as M
FS = C24.FS
def bandE(x, lo, hi):
    i0 = int(M.ON * FS); y = x[i0:i0 + int(0.1 * FS)]; P = np.abs(np.fft.rfft(y, 1 << 15)) ** 2; f = np.fft.rfftfreq(1 << 15, 1 / FS)
    return float(np.sum(P[(f >= lo) & (f < hi)]))
def main():
    out = {}
    for mic in ("", M.AUD):
        for k in M.KEYS:
            for vn, v in M.VELS.items():
                p = M.parts("r24" + mic, k, v); f0 = 440 * 2 ** ((k - 69) / 12); s = bandE(p["string"], 0, FS / 2)
                out["%s|%d|%d" % (mic, k, v)] = {"under_vs_string": 10 * np.log10(bandE(p["thump"], 0, 0.7 * f0) / s + 1e-30), "over_vs_string": 10 * np.log10(bandE(p["thump"], 0.7 * f0, FS / 2) / s + 1e-30),
                                                 "knock_under_1k_share": bandE(p["knock"], 0, 1000) / (bandE(p["knock"], 0, FS / 2) + 1e-30)}
    # the null: a sine at 0.4 f0 added to the thump part must come out under, and one at f0 over
    k = 72; f0 = 440 * 2 ** ((k - 69) / 12); t = np.arange(int(1.3 * FS)) / FS; p = M.parts("r24", k, 70)
    a = 10 * np.log10(bandE(p["thump"] + 0.05 * np.sin(2 * np.pi * 0.4 * f0 * t), 0, 0.7 * f0) / bandE(p["thump"], 0, 0.7 * f0))
    b = 10 * np.log10(bandE(p["thump"] + 0.05 * np.sin(2 * np.pi * f0 * t), 0.7 * f0, FS / 2) / bandE(p["thump"], 0.7 * f0, FS / 2))
    c = 10 * np.log10(bandE(p["thump"] + 0.05 * np.sin(2 * np.pi * f0 * t), 0, 0.7 * f0) / bandE(p["thump"], 0, 0.7 * f0))
    out["null"] = {"0.4 f0 sine raises under, dB": a, "f0 sine raises over, dB": b, "f0 sine raises under, dB": c}
    json.dump(out, open(os.path.join(HERE, "split24.json"), "w"), indent=1); print(out["null"])
if __name__ == "__main__": main()
