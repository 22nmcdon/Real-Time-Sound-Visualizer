"""Round 14's diagnosis of brightness with touch: where the share above 2 kHz stops growing, by speed and by stage.

The model's map from velocity to hammer speed against the research's estimate, then at C3, C4 and C5 struck at fixed speeds from 0.4
to 7 m/s (spd=, so each trim is the same): the share above 2 kHz of the hammer's force on the strings, of the voice's force on the
bridge (the force over 60 ms, the bridge 0.3 s, both from onset) and at the player from 40 ms (as BiVib is measured), with round 13's
hammer and round 14's lighter one (lighter14.py). Writes diag14.json.
"""
import json, math, os, sys
import numpy as np
import common14 as C14
sys.path.insert(0, os.path.join(C14.LOB, "piano13"))
import study13 as S13  # noqa: E402
FS = C14.FS; HERE = C14.HERE
sys.path.insert(0, os.path.join(C14.LOB, "piano2")); sys.path.insert(0, C14.LOB)

def speed(vel): return 0.25 * 28 ** (vel / 127)         # the base's map ("vrange", since round 9: 0.25 to 7 m/s)
def win(n):
    """Flat from the start, faded over its last quarter: the hammer's pulse is at the start, where a Hann window is nought (this
    script's first version used one, and read the force's share from the window's edge)."""
    w = np.ones(n); m = n // 4; w[-m:] = np.hanning(2 * m)[m:]; return w
def share(x, fs=FS):
    n = len(x); P = np.abs(np.fft.rfft(x * win(n))) ** 2; f = np.fft.rfftfreq(n, 1 / fs); return 10 * math.log10(P[f > 2000].sum() / P.sum() + 1e-30)
# null: a 3 kHz tone is all over 2 kHz, a 500 Hz one none of it
_t = np.arange(FS // 4) / FS
assert share(np.sin(2 * np.pi * 3000 * _t)) > -0.1 and share(np.sin(2 * np.pi * 500 * _t)) < -25
_p = np.zeros(FS // 4); _p[:96] = np.sin(np.pi * np.arange(96) / 96)   # a 2 ms half-sine at the start: its share must not be lost to the window
_P = np.abs(np.fft.rfft(_p)) ** 2; _f = np.fft.rfftfreq(len(_p), 1 / FS); _rect = 10 * math.log10(_P[_f > 2000].sum() / _P.sum())
_H = np.abs(np.fft.rfft(_p * np.hanning(len(_p)))) ** 2; _hann = 10 * math.log10(_H[_f > 2000].sum() / _H.sum())
assert abs(share(_p) - _rect) < 0.5 and abs(_hann - _rect) > 3   # this window reads it as no window does; a Hann one does not

SPEEDS = [0.4, 0.6, 0.9, 1.2, 1.8, 2.5, 3.5, 5.0, 7.0]
def main():
    R = {"map": {"v45": speed(45), "v100": speed(100), "ratio": speed(100) / speed(45), "v1": speed(1), "v127": speed(127),
                 "research": "45 to 100 about 2.5 to 4 times; the whole range about 0.4 to 5 m/s (research-brightness.md)"}}
    for hr in ("bs1", "lt14"):
      M = "r14+vt=g4+-room=studio+hr=" + hr
      for name, key in (("C3", 48), ("C4", 60), ("C5", 72)):
        row = {}
        for s in SPEEDS:
            m = M + "+spd=%g" % s
            p = C14.probe2(m, key, 80); F = p["F"].sum(1); n = int(0.3 * FS)
            x = C14.piano14(m, [(0.0, 1.5, key, 80)], 1.5)
            c = C14.probe(m, key, 80)["contacts"]
            row[s] = {"force": share(F[:int(0.06 * FS)]), "bridge": share(p["y"][:n]), "player40": S13.share40(x), "peakN": float(np.abs(F).max()),
                      "contact_ms": (c[0][1] - c[0][0]) * 1e3 if c else None}
            print(hr, name, s, {k: round(v, 2) for k, v in row[s].items()}, flush=True)
        R["%s %s" % (hr, name)] = row
    json.dump(R, open(os.path.join(HERE, "diag14.json"), "w"), indent=1)
if __name__ == "__main__": main()
