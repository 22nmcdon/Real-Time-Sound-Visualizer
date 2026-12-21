"""Round 35: a loudness meter that does not count a tone twice when it sits between two bands.

    python3 web/docs/listening/lead-over-bed/piano35/meter35.py     # its nulls, and the old meter's fault shown beside them

measure33's meter (rounds 33 and 34) sums sones band by band over third octaves. A tone near a band's edge, or a unison spread across
one, puts its power into two bands; each is about 3 dB down, and two bands at 37 phon make nearly twice the sones of one at 40, since
sones grow by a power law and the bands do not share their loudness. C#7's fundamental (2217 Hz, stretched to about 2245, the edge of
the 2 kHz band) read 8.6 sone dB over C7's at the same level - a doubling the ear does not hear (piano35/README.md). Every trim fitted
to that meter followed its edges, key by key.

This meter is Moore and Glasberg's in its simplest steady form (Moore, Glasberg and Baer 1997; Glasberg and Moore 2006): the spectrum
through the outer and middle ear (taken from ISO 226:2003's threshold, as measure33 took its contours), spread into an excitation
pattern by roex(p) filters one ERB wide at centres every quarter ERB, each centre's excitation made specific loudness by a compressive
law, and those summed over ERB number. A tone moving across the scale moves its excitation pattern along it, so its loudness changes
smoothly; nothing at a band edge. It is level-independent in its filters (one p, the symmetric roex) and its constants are the 1997
paper's for frequencies over 500 Hz, used at all frequencies - a simplification the low bass pays for (its threshold rise is taken
whole as transfer, not partly as internal noise). Scaled so a 1 kHz tone at 40 dB SPL is 1 sone.
Same use as measure33's: loudness(x, a, b, on) on a render, -20 dBFS heard at 75 dB SPL, sone_db for a scale where +10 is twice.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
FS = M.FS
OLD_LOUDNESS = M.loudness   # measure33's own, kept for the null below: scripts that use this meter put it in measure33's place
def erb(f): return 24.7 * (4.37 * f / 1000 + 1)
def cam(f): return 21.4 * np.log10(4.37 * f / 1000 + 1)
def cam_inv(c): return (10 ** (c / 21.4) - 1) * 1000 / 4.37
CENTRES = cam_inv(np.arange(1.8, 38.9, 0.25)); DCAM = 0.25
def transfer_db(f):
    """The outer and middle ear, from ISO 226:2003's threshold (in log frequency, held flat past its ends): a tone's excitation is its
    SPL less its threshold's rise above the threshold at 1 kHz."""
    lf = np.log10(np.clip(f, M.ISO_F[0], M.ISO_F[-1])); tf = np.interp(lf, np.log10(M.ISO_F), M.ISO_TF)
    return -(tf - np.interp(3.0, np.log10(M.ISO_F), M.ISO_TF))
C_, ALPHA, A_, ETHRQ = 0.047, 0.2, 4.62, 10 ** (2.4 / 10)   # the 1997 paper's over 500 Hz; ETHRQ the threshold at 1 kHz (ISO 226: 2.4 dB)
_cache = {}
def _weights(n):
    """roex(p) weights, centres by FFT bins, for a segment of n samples (cached: a render's segments are all one length)."""
    if n in _cache: return _cache[n]
    f = np.fft.rfftfreq(n, 1 / FS); keep = (f > 15) & (f < 18000); fk = f[keep]
    p = 4 * CENTRES / erb(CENTRES); g = np.abs(fk[None, :] - CENTRES[:, None]) / CENTRES[:, None]
    W = (1 + p[:, None] * g) * np.exp(-p[:, None] * g); W[g > 1.5] = 0
    _cache[n] = (keep, W * 10 ** (transfer_db(fk) / 10)[None, :]); return _cache[n]
def loudness_ms(P, n):
    """Sones from each FFT bin's mean square (as measure33 scales it) for a segment of n samples."""
    keep, W = _weights(n)
    E = (W @ (P[keep] * 10 ** ((20 + M.SPL_AT_M20) / 10)))   # intensity on the dB SPL scale, as measure33's bands are
    Ns = C_ * ((E / ETHRQ * 1.0 + A_) ** ALPHA - A_ ** ALPHA)   # E relative to the threshold's excitation
    return float(np.maximum(Ns, 0).sum() * DCAM) / K1
def spectrum(m):
    P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; return P / (np.sum(np.hanning(len(m)) ** 2) * len(m) / 2)
def loudness(x, a=0.03, b=0.5, on=0.1):
    """Sones of the mono signal over [on + a, on + b] s."""
    m = x.mean(1) if x.ndim == 2 else x; seg = m[int((on + a) * FS):int((on + b) * FS)]
    return loudness_ms(spectrum(seg), len(seg))
sone_db = M.sone_db
def tone(f, spl, secs=0.47):
    """A sine whose mean square, on measure33's scale, is spl dB SPL."""
    t = np.arange(int(secs * FS)) / FS; amp = np.sqrt(2 * 10 ** ((spl - 20 - M.SPL_AT_M20) / 10)); return amp * np.sin(2 * np.pi * f * t)
K1 = 1.0
K1 = loudness(tone(1000, 40), 0, 0.47, 0)   # the scale: 1 kHz at 40 dB SPL is 1 sone
def nulls():
    """1. 1 kHz at 40 dB is one sone, and at 50 near two (the sone's definition; the 1997 model gives about 1.9 to 2).
    2. A tone swept across the 2 kHz band's upper edge (2245 Hz), its level following the ear's transfer so its excitation is the same,
       changes this meter's reading by under 0.5 sone dB; and at one level measure33's by over 4 - the old fault, read so the check
       can fail (the ear's own change over the sweep is about 1 dB).
    3. A tone 10 dB louder reads louder by 7 to 11 sone dB (the meter moves with level at all).
    4. A unison of three tones 1 Hz apart at the same total power reads within 0.5 sone dB of one tone (no double count by spread)."""
    r = {}
    r["1k40"] = loudness(tone(1000, 40), 0, 0.47, 0); r["1k50"] = loudness(tone(1000, 50), 0, 0.47, 0)
    assert abs(r["1k40"] - 1) < 1e-6 and 1.7 < r["1k50"] < 2.3, r
    fs_ = np.linspace(2150, 2350, 21)
    new = [sone_db(loudness(tone(f, 55 - float(transfer_db(f))), 0, 0.47, 0)) for f in fs_];   # the ear's own sensitivity taken out, so only the meter moves
    old = [sone_db(OLD_LOUDNESS(tone(f, 55)[:, None].repeat(2, 1), 0, 0.47, 0)) for f in fs_]
    r["sweep_new_span"] = max(new) - min(new); r["sweep_old_span"] = max(old) - min(old)
    assert r["sweep_new_span"] < 0.5, r; assert r["sweep_old_span"] > 4, r
    r["10dB"] = sone_db(loudness(tone(500, 60), 0, 0.47, 0)) - sone_db(loudness(tone(500, 50), 0, 0.47, 0)); assert 7 < r["10dB"] < 11, r
    u = tone(2000, 55) + tone(2001, 55) + tone(2002, 55); w = np.hanning(len(u)); one = tone(2001, 55)
    u *= np.sqrt(np.sum((one * w) ** 2) / np.sum((u * w) ** 2))   # the same windowed power as the one tone (three beat within the window)
    r["unison"] = sone_db(loudness(u, 0, 0.47, 0)) - sone_db(loudness(tone(2001, 55), 0, 0.47, 0)); assert abs(r["unison"]) < 0.5, r
    return r
if __name__ == "__main__":
    r = nulls()
    print("1 kHz: 40 dB %.2f sone, 50 dB %.2f sone; a tone swept across 2245 Hz spans %.2f sone dB here, %.2f on measure33's meter; "
          "10 dB louder reads %+.1f; a three-tone unison %+.2f" % (r["1k40"], r["1k50"], r["sweep_new_span"], r["sweep_old_span"], r["10dB"], r["unison"]))
