"""Round 18's measure, without a hypothesis: what a key's release adds, between the sounding partials.

The four chords (round 16's fixture: each key let go 0.15 s after it is struck) against the same chords with every key held to the
next chord (nothing let go). In each release's first 100 ms (two 2048-point Hann frames a hop of 1024 apart from the release), the power
between the partials (bins further than 1.5 per cent from any partial of a sounding key, its partials found in the held render's
spectrum) by third octave, the released over the held (dB), and the released bins' peaks that stand over the held ones' by 10 dB or
more, with their level against the chord's own peak. Anything a release adds that is not a sounding partial shows here.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FS = 48000
CH = [(48, 60, 64, 67), (53, 60, 65, 69), (55, 59, 62, 67), (48, 60, 64, 72)]
def hz(k): return 440.0 * 2 ** ((k - 69) / 12)
def chords(): return [(1.2 * i, 0.15, k, 72) for i, c in enumerate(CH) for k in c], 6.5
def held(): return [(1.2 * i, 1.15, k, 72) for i, c in enumerate(CH) for k in c], 6.5
THIRDS = [25 * 2 ** (i / 3) for i in range(30)]
def spec(x, a, n=2048):
    s = x.mean(1) if x.ndim == 2 else x; w = np.hanning(n); P = 0
    for j in range(2): P = P + np.abs(np.fft.rfft(s[a + j * n // 2:a + j * n // 2 + n] * w)) ** 2
    return P / 2
def partial_mask(h, i, f, keys=None, a=None, b=None):
    """Bins within 1.5 per cent (at least 25 Hz) of any partial of chord i's keys (or of `keys`), found as peaks near m f0 in the held
    render (from a to b s; by default 0.2 to 1.0 s after chord i)."""
    s = h.mean(1); a = int(((1.2 * i + 0.2) if a is None else a) * FS); seg = s[a:a + int((0.8 if b is None else b - a / FS) * FS)]; N = 1 << 17
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); fl = np.fft.rfftfreq(N, 1 / FS); near = np.zeros_like(f, bool)
    for k in (CH[i] if keys is None else keys):
        est = hz(k)
        for m in range(1, 40):
            c = m * est
            if c > 20000: break
            sel = np.abs(fl - c) < 0.15 * hz(k); fm = fl[np.argmax(np.where(sel, P, 0))]; est = fm / m
            near |= np.abs(f - fm) < max(25.0, 0.015 * fm)
    return near
def release_adds(x, h, starts=None, keys=None):
    """Per release: third-octave power between the partials, released over held (dB); and peaks added (Hz, dB over held, dB re the chord's
    peak). By default the four chords' releases; with `starts` (s) and `keys`, those releases, every key's partials masked (found in the
    held render from 0.2 s to its end less 0.2), the peak of reference the render's loudest frame."""
    f = np.fft.rfftfreq(2048, 1 / FS); out = []
    if starts is not None:
        near_all = partial_mask(h, 0, f, keys=keys, a=0.2, b=len(h) / FS - 0.2)
        top = max(spec(h, j).max() for j in range(0, len(h) - 4096, 2048))
    for i in range(4 if starts is None else len(starts)):
        if starts is None: a = int((1.2 * i + 0.15) * FS); near = partial_mask(h, i, f); ref = spec(h, int((1.2 * i + 0.02) * FS)).max()
        else: a = int(starts[i] * FS); near = near_all; ref = top
        Px, Ph = spec(x, a), spec(h, a)
        bands = []
        for fc in THIRDS:
            sel = (~near) & (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
            if sel.any(): bands.append((fc, 10 * math.log10(Px[sel].sum() / (Ph[sel].sum() + 1e-30) + 1e-30), 10 * math.log10(Px[sel].sum() / ref + 1e-30)))
        d = 10 * np.log10((Px + 1e-30) / (Ph + 1e-30)); L = 10 * np.log10(Px / ref + 1e-30)
        pk = [j for j in range(2, len(f) - 2) if not near[j] and d[j] > 10 and L[j] > -80 and Px[j] == Px[j - 2:j + 3].max()]
        pk = sorted(pk, key=lambda j: -L[j])[:12]
        out.append({"bands": bands, "peaks": [(float(f[j]), float(d[j]), float(L[j])) for j in sorted(pk)]})
    return out
# the null: a released render the same as the held adds nothing; a tone added at release, between the partials, is found
_t = np.arange(int(6.5 * FS)) / FS; _x = np.stack([sum(np.sin(2 * np.pi * m * 261.6 * _t) for m in range(1, 6))] * 2, 1) * 0.01
_r = release_adds(_x, _x); assert all(abs(b[1]) < 1e-6 for r in _r for b in r["bands"]) and not any(r["peaks"] for r in _r)
_f = np.fft.rfftfreq(2048, 1 / FS); _free = _f[(~partial_mask(_x, 0, _f)) & (_f > 3000) & (_f < 5000)]; _ft = float(_free[len(_free) // 2])   # a bin the mask leaves
_y = _x.copy(); _y[int(0.15 * FS):int(0.3 * FS)] += (0.001 * np.sin(2 * np.pi * _ft * _t[int(0.15 * FS):int(0.3 * FS)]))[:, None]
_r = release_adds(_y, _x); assert any(abs(p[0] - _ft) < 30 for p in _r[0]["peaks"]), (_ft, _r[0]["peaks"])
