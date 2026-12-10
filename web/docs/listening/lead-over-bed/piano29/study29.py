"""Round 29's measures (10 Dec): the board's loss near 500-600 Hz (for C5's and C#5's knock), and round 15's hammer splice at C6 (for
C6 to E6's missing knock), each read by round 28's tables.

    python3 web/docs/listening/lead-over-bed/piano29/study29.py     # study29.json

Through round 26's engine natively (switch 23 the board's loss factor, 24 the hammer from C6: 1 carried on from B5, 2 crossfaded into
round 15's by G6). Read:
  - the thud over its own body (round 27's table), A4 to C8, at the player and the audience, the string solo and the whole sound;
  - round 28's trill steps and "EP" test for the board's rungs (A4 to E5);
  - the rest of the register for each change: every key A0 to C8's loudness and spectral centroid against the base's.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano27", "piano28", "piano25"): sys.path.insert(0, os.path.join(LOB, d))
import measure27 as M, study28 as S
FS = 44100; UP = list(range(69, 109))
def tob(model, k, sw, solo):
    x = M.render(model, k, ("15=1," if solo else "") + sw); return M.lowband(x, k) - M.read(x)["body"]
def cen(x):
    y = x[int(0.1 * FS):int(0.9 * FS)].mean(1); P = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / FS); return float(np.sum(f * P) / np.sum(P))
def register(sw, keys):
    out = {}
    for k in keys:
        a = S.note(M.MODEL, k, "16=0"); b = S.note(M.MODEL, k, sw); out[M.nm(k)] = [S.loud(b) - S.loud(a), 100 * (cen(b) / cen(a) - 1)]
    return out
def main():
    R = {}
    V = [("base", "16=0"), ("board loss x3", "23=3"), ("board loss x6", "23=6"), ("hammer carried on from B5", "24=1"), ("hammer crossfaded into round 15's by G6", "24=2")]
    for name, sw in V:
        r = {"switches": sw}
        keys = UP if (name == "base" or name.startswith("hammer")) else list(range(69, 77))
        for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
            r["thud_solo_" + pt] = {M.nm(k): tob(model, k, sw, True) for k in keys}
            r["thud_full_" + pt] = {M.nm(k): tob(model, k, sw, False) for k in keys}
        if name.startswith("board") or name == "base":
            r["trill"] = {p: S.trill(M.MODEL, sw, a, b) for p, (a, b) in (("B4-C5", (71, 72)), ("C5-D5", (72, 74)), ("C#5-D5", (73, 74)), ("C#5-C5", (73, 72)))}
            r["ep"] = S.ep(M.MODEL, sw)
        if name != "base": r["register"] = register(sw, list(range(21, 109)) if name.startswith("board") else list(range(81, 109)))
        R[name] = r; print(name, "C5 %.1f C#5 %.1f" % (r["thud_solo_player"]["C5"], r["thud_solo_player"]["C#5"]), flush=True)
    json.dump(R, open(os.path.join(HERE, "study29.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
