"""Round 27's figure: the string alone, B4 to D5 at mf at the player - each note's first 50 ms, and the part of it under 0.7 f0 (the
blow's low thud) as it is and with the proposed fix (C5's and C#5's trim on the fundamental). Plain SVG, no plotting library.

    python3 web/docs/listening/lead-over-bed/piano27/fig27.py     # onset27.svg
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import measure27 as M
FS = 44100; KEYS = [71, 72, 73, 74]; W, H = 900, 540; ML, MR, MT = 70, 20, 56; ROW = 105
def lowpart(x, k, n):
    f0 = 440 * 2 ** ((k - 69) / 12); i0 = int(M.ON * FS); seg = x[i0 - 2048:i0 + n + 2048]; N = 1 << int(np.ceil(np.log2(len(seg) * 2)))
    F = np.fft.rfft(seg, N); f = np.fft.rfftfreq(N, 1 / FS); F[f >= 0.7 * f0] = 0; return np.fft.irfft(F, N)[2048:2048 + n]
def main():
    n = int(0.05 * FS); t = np.arange(n) / FS * 1000; parts = []
    base = {k: M.render(M.MODEL, k, "15=1,16=0") for k in KEYS}; fix = {k: M.render(M.MODEL, k, "15=1,16=8") for k in KEYS}
    peak = max(np.abs(base[k][int(M.ON * FS):int(M.ON * FS) + n]).max() for k in KEYS)
    X = lambda ms: ML + (W - ML - MR) * ms / 50
    parts.append('<text x="%d" y="20" font-size="15" font-weight="600">The string alone, its first 50 ms at mf, at the player</text>' % ML)
    parts.append('<text x="%d" y="38" font-size="12" fill="#555">Grey: the note. Orange: its thud (under 0.7 f0) as built. Black: the thud with the fix. "thud" is its level against the note\'s first 50 ms.</text>' % ML)
    for r, k in enumerate(KEYS):
        y0 = MT + 20 + r * ROW + ROW / 2; sc = (ROW / 2 - 6) / peak
        def path(v, col, wdt):
            pts = " ".join("%.1f,%.1f" % (X(tt), y0 - vv * sc) for tt, vv in zip(t[::2], v[::2])); return '<polyline fill="none" stroke="%s" stroke-width="%s" points="%s"/>' % (col, wdt, pts)
        x = base[k][int(M.ON * FS):int(M.ON * FS) + n]; lb = lowpart(base[k], k, n); lf = lowpart(fix[k], k, n)
        parts.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#ccc"/>' % (ML, W - MR, y0, y0))
        parts.append(path(x, "#b8bbc2", 1)); parts.append(path(lb, "#ff4f00", 1.6)); parts.append(path(lf, "#111", 1.2))
        db = 10 * np.log10(np.mean(lb ** 2) / np.mean(x ** 2) + 1e-30)
        parts.append('<text x="8" y="%.1f" font-size="15" font-weight="600">%s</text><text x="8" y="%.1f" font-size="12" fill="#555">thud %+.0f dB</text>' % (y0 - 4, M.nm(k), y0 + 14, db))
    yb = MT + 20 + 4 * ROW + 10
    for ms in range(0, 51, 10): parts.append('<text x="%.1f" y="%d" font-size="12" text-anchor="middle" fill="#555">%d ms</text>' % (X(ms), yb, ms))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="system-ui,sans-serif"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W, H, W, H, "".join(parts))
    open(os.path.join(HERE, "onset27.svg"), "w").write(svg); print("onset27.svg")
if __name__ == "__main__": main()
