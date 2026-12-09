"""Round 28's (2): the dip fill, derived from our own board model - nothing from any recording.

    python3 web/docs/listening/lead-over-bed/piano28/fill28.py      # fill28.json: each point's response near 520 Hz, and the fill's centre, gain and Q

The board-to-ear path is read by the engine's diagnosis switch (22): each voice a unit impulse into the board at its key's place on the
bridge, the string solo (no thump, knock, ring or room), one second. Its power spectrum, averaged over the eight places of A4 to E5, is the
board's response at the point as those keys drive it. The fill is the shortfall of that response, smoothed over a sixth of an octave,
under its trend, smoothed over an octave, between 430 and 650 Hz: its largest value is the fill's gain, where it falls is its centre, and
its width at half that gain sets the Q (centre over width). A peaking EQ of those three is the gentlest one filter that fills it, and it
acts on every key's sound at the point, so nothing is key-specific. A point whose response has no shortfall there gets no fill.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano27"))
import measure27 as M
FS = 44100
def response(model, keys=range(69, 77), extra=""):
    acc = None
    for k in keys:
        x = M.render(model, k, "15=1,22=1" + extra); y = x[int(M.ON * FS):int((M.ON + 1.0) * FS)]
        Y = np.abs(np.fft.rfft(y, 1 << 16)) ** 2; acc = Y if acc is None else acc + Y
    return np.fft.rfftfreq(1 << 16, 1 / FS), acc / len(list(keys))
def smooth(f, P, fc, frac): return 10 * np.log10(np.mean(P[(f >= fc * 2 ** (-frac / 2)) & (f < fc * 2 ** (frac / 2))]) + 1e-30)
def fill(f, P):
    grid = np.geomspace(430, 650, 120); short = np.array([smooth(f, P, g, 1.0) - smooth(f, P, g, 1 / 6) for g in grid])
    i = int(np.argmax(short)); g = float(short[i])
    if g <= 0: return {"gain_db": 0.0, "centre_hz": None, "q": None, "grid": grid.tolist(), "shortfall": short.tolist()}
    half = short >= g / 2; lo = i; hi = i
    while lo > 0 and half[lo - 1]: lo -= 1
    while hi < len(grid) - 1 and half[hi + 1]: hi += 1
    width = grid[hi] - grid[lo]; return {"gain_db": g, "centre_hz": float(grid[i]), "q": float(grid[i] / max(width, 1.0)), "width_hz": float(width), "grid": grid.tolist(), "shortfall": short.tolist()}
def main():
    out = {}
    for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
        f, P = response(model); fl = fill(f, P)
        out[pt] = {"fill": fl, "at": {str(fc): smooth(f, P, fc, 1 / 6) for fc in (392, 415, 440, 466, 494, 523, 554, 587, 622, 659, 698)}}
        print(pt, {k: v for k, v in fl.items() if k not in ("grid", "shortfall")})
    json.dump(out, open(os.path.join(HERE, "fill28.json"), "w"), indent=1)
if __name__ == "__main__": main()
