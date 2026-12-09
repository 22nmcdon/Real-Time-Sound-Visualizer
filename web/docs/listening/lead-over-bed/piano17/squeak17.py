"""Round 17's 1: the squeak, measured as the pitch of each partial through a high key's release.

A partial's instantaneous frequency: the band of 0.35 f0 either side of it taken out of the spectrum (zero phase), its analytic
signal's phase differentiated and smoothed over 2 ms. Read from 50 ms before the damper meets the string to 150 ms after, while the
partial stands within 45 dB of its level before the release; against its median over the 200 ms before, in cents.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FS = 48000
def hz(k): return 440.0 * 2 ** ((k - 69) / 12)

def track(x, fm, f0, rel, pre=0.2, post=0.15, floor_db=30.0):
    """The partial at fm (Hz) through a release at `rel` s: (times from rel, cents from its median before, the level in dB)."""
    s = x.mean(1) if x.ndim == 2 else x; n = len(s); X = np.fft.rfft(s); f = np.fft.rfftfreq(n, 1 / FS)
    X = np.where(np.abs(f - fm) < 0.35 * f0, X, 0); Z = np.zeros(n, complex); Z[:len(X)] = X; Z[1:len(X)] *= 2; a = np.fft.ifft(Z)   # analytic
    ph = np.unwrap(np.angle(a)); fi = np.diff(ph) * FS / (2 * np.pi); env = np.abs(a[1:])
    w = int(0.002 * FS); k = np.ones(w) / w; fi = np.convolve(fi, k, mode="same"); env = np.convolve(env, k, mode="same")
    i0, i1, ib = int((rel - pre) * FS), int((rel + post) * FS), int((rel - 0.05) * FS)
    ref = np.median(fi[i0:int((rel - 0.02) * FS)]); lref = 20 * np.log10(np.median(env[i0:int((rel - 0.02) * FS)]) + 1e-30)
    t = (np.arange(ib, i1) / FS) - rel; c = 1200 * np.log2(np.maximum(fi[ib:i1], 1e-9) / ref); L = 20 * np.log10(env[ib:i1] + 1e-30) - lref
    return t, np.where(L > -floor_db, c, np.nan), L

def weighted(x, fm, f0, rel, frame=0.005, floor_db=30.0):
    """A glide as the ear takes one: in 5 ms frames, the partial's instantaneous frequency averaged by its power (so the spikes a beat's
    null throws, where the power is nought, weigh nothing), in cents from before; the widest frame while the partial stands within
    floor_db of its level before the release."""
    t, c, L = track(x, fm, f0, rel, floor_db=200.0); n = int(frame * FS); best = 0.0
    p = 10 ** (L / 10); ok = L > -floor_db
    for i in range(0, len(c) - n, n):
        w = p[i:i + n] * ok[i:i + n]
        if w.sum() <= 0 or not ok[i:i + n].mean() > 0.5: continue
        best = max(best, abs(float((c[i:i + n] * w).sum() / w.sum())))
    return best

def glide(x, key, rel, partials=(1, 2, 3, 4)):
    """Each partial's widest excursion (cents) through the release: {m: max |cents|}, and the partials' own frequencies before it."""
    s = x.mean(1) if x.ndim == 2 else x; a = int((rel - 0.3) * FS); seg = s[a:int((rel - 0.02) * FS)]; N = 1 << 18
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); f = np.fft.rfftfreq(N, 1 / FS); f0 = hz(key); out = {}
    est = f0
    for m in partials:
        sel = np.abs(f - m * est) < 0.2 * f0
        if not sel.any() or m * est > 20000: break
        fm = f[np.argmax(np.where(sel, P, 0))]; est = fm / m
        out[m] = weighted(x, fm, f0, rel)
    return out

# the nulls: a steady tone reads under a cent; a tone gliding down 50 cents over 10 ms at the release reads 50 within 5
_t = np.arange(int(1.0 * FS)) / FS; _f = 1047.0
_st = np.sin(2 * np.pi * _f * _t) * np.exp(-_t)
assert glide(_st, 84, 0.6, (1,))[1] < 1.0, glide(_st, 84, 0.6, (1,))
_inst = _f * 2 ** (-50 / 1200 * np.clip((_t - 0.6) / 0.01, 0, 1)); _gl = np.sin(2 * np.pi * np.cumsum(_inst) / FS) * np.exp(-_t)
_g = glide(_gl, 84, 0.6, (1,))[1]; assert abs(_g - 50) < 5, _g

def landing_shift(x, key, rel, partials=(1, 2, 3), t0=0.03, t1=0.15, floor_db=30.0):
    """The squeak's measure: each partial's pitch through the damper's landing and rub, as one number - its instantaneous frequency
    weighted by its power from t0 to t1 after the key (or the pedal) let go (the damper meets the string some 20 to 50 ms after),
    while it stands within floor_db of its level before, in cents from its median before. {m: cents}."""
    s = x.mean(1) if x.ndim == 2 else x; a = int((rel - 0.3) * FS); seg = s[a:int((rel - 0.02) * FS)]; N = 1 << 18
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); f = np.fft.rfftfreq(N, 1 / FS); f0 = hz(key); out = {}; est = f0
    for m in partials:
        sel = np.abs(f - m * est) < 0.2 * f0
        if not sel.any() or m * est > 20000: break
        fm = f[np.argmax(np.where(sel, P, 0))]; est = fm / m
        t, c, L = track(x, fm, f0, rel, floor_db=200.0); ok = (t >= t0) & (t <= t1) & (L > -floor_db)
        w = 10 ** (L / 10) * ok; out[m] = float((np.nan_to_num(c) * w).sum() / w.sum()) if w.sum() > 0 else float("nan")
    return out

_s = landing_shift(_st, 84, 0.6, (1,))[1]; assert abs(_s) < 0.5, _s                       # a steady tone: nought
_s = landing_shift(_gl, 84, 0.6, (1,))[1]; assert abs(_s + 50) < 3, _s                    # the 50-cent glide reads -50
