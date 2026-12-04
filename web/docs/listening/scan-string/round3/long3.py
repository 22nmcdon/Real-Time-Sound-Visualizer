"""Round 3's measures, on round 2's phrase (round2/long.py: a chord held 20 s, a change, another held 10 s).

Round 2 measured the tremolo band alone, and its two laws removed the tremolo by keeping the string still
while a chord is held, which the owner heard as "almost stopped having an effect after the initial burst".
So round 3 measures three things while the first chord is held, from 2 s after it struck:

  motion      how much the tables' harmonic levels move at 0.25 to 8 Hz, dB of the table's own power
              (round 2's swell and tremolo bands added): round 1 has it, (a) and (b) mostly do not.
  swell share the share of that motion under 2 Hz: the swell, against the tremolo above.
  regularity  how periodic the motion is: the first peak of the autocorrelation of the levels' motion
              (0.25 to 8 Hz, harmonics 1 to 16 summed), after its first fall through nought. A pure
              tremolo reads near one; a wander reads near nought. And, beside it, how peaked the
              modulation spectrum is: its largest bin over the median of the bins within an octave either
              side (a red spectrum, all its power at the bottom, is not called peaked by this, which a
              peak over the band's mean would call it).

The nulls are synthetic (`nulls()`): a pure 5 Hz tremolo and a pure 0.6 Hz swell must read periodic, and
filtered noise of the same spectral weight must not.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "round2"))
import long as LG

FPS = LG.FPS
LO, MID, HI = 0.25, 2.0, 8.0
# The pulse: how peaked the spectrum is above 0.6 Hz. Below it every sound here already pulses, today: the
# chords' equal-tempered fifths beat against their roots' third harmonics at 0.37 Hz (330 - 329.63 Hz), and
# the figure turns with the beat, so today's own motion peaks at 0.39 Hz, period 2.6 s, on three of the four.
# That is the chord, not the string, and the owner has never heard it as a fault; the string's own swing
# (round 1's, 0.9 to 2.3 Hz) is above it.
PULSE = 0.6
HOLD1, HOLD2 = LG.HOLD1, LG.HOLD2

def _band(x, a, b):
    """x (frames, harmonics) less its mean, kept only between a and b Hz (a brick wall in the FFT)."""
    X = np.fft.rfft(x - x.mean(0), axis=0)
    f = np.fft.rfftfreq(len(x), 1 / FPS)
    X[(f < a) | (f >= b)] = 0
    return np.fft.irfft(X, len(x), axis=0)

def spectrum(seg, kmax=16):
    """round2/long.py's modulation spectrum: each harmonic's level less its mean, Hann-windowed, the power
    summed over harmonics, over the table's mean power."""
    seg = seg[:, :kmax]
    m = seg.mean(0); x = seg - m
    w = np.hanning(len(x))
    P = (np.abs(np.fft.rfft(x * w[:, None], axis=0)) ** 2).sum(1) * 2 / (w ** 2).sum() / len(x)
    return np.fft.rfftfreq(len(x), 1 / FPS), P / max((m ** 2).sum(), 1e-30)

def db(v): return float(10 * np.log10(max(v, 1e-12)))

def acf_peak(seg, kmax=16):
    """The first peak of the motion's autocorrelation after it first falls through nought, and its lag."""
    x = _band(seg[:, :kmax], LO, HI)
    n = len(x)
    X = np.fft.rfft(x, 2 * n, axis=0)
    r = np.fft.irfft((np.abs(X) ** 2).sum(1), 2 * n)[:n]
    r = r / max(r[0], 1e-30)
    r = r / (1 - np.arange(n) / n)             # unbiased: a lag is not penalised for overlapping less
    lim = int(4.0 * FPS)                        # a period no longer than 4 s, a quarter of the hold
    z = np.argmax(r[1:lim] < 0) + 1
    if r[z] >= 0: return 0.0, None
    j = z + int(np.argmax(r[z:lim]))
    first = z + int(np.argmax(r[z:lim] >= 0.9 * r[j]))   # the lag: the first that comes near it, not a multiple
    return round(float(max(r[j], 0.0)), 2), round(first / FPS, 2)

def peakedness(f, P, lo=LO):
    """The largest bin in lo-8 Hz over the median of the bins within an octave either side of it."""
    sel = np.where((f >= lo) & (f < HI))[0]
    i = sel[np.argmax(P[sel])]
    near = (f >= max(LO, f[i] / 2)) & (f <= min(HI, f[i] * 2)) & (np.abs(np.arange(len(f)) - i) > 2)
    return round(min(40.0, db(P[i] / max(np.median(P[near]), 1e-30))), 1), round(float(f[i]), 2)

def measures(H, t0, t1):
    seg = H[int(t0 * FPS):int(t1 * FPS)]
    f, P = spectrum(seg)
    swell = P[(f >= LO) & (f < MID)].sum(); trem = P[(f >= MID) & (f < HI)].sum()
    acf, lag = acf_peak(seg)
    pk, pkhz = peakedness(f, P)
    pu, puhz = peakedness(f, P, PULSE)
    return {"pulse": pu, "pulse_hz": puhz, "motion": round(db(swell + trem), 1), "swell": round(db(swell), 1), "tremolo": round(db(trem), 1),
            "share": round(100 * swell / max(swell + trem, 1e-30)), "acf": acf, "acf_lag": lag, "peak": pk, "peak_hz": pkhz}

def merged(ms):
    """Both hands where there are two (Crossed hands): powers averaged, the share from them, the regularity
    the larger hand's (the more moving one is what is heard)."""
    if len(ms) == 1: return ms[0]
    sw = np.mean([10 ** (m["swell"] / 10) for m in ms]); tr = np.mean([10 ** (m["tremolo"] / 10) for m in ms])
    big = max(ms, key=lambda m: m["motion"])
    return {"motion": round(db(sw + tr), 1), "swell": round(db(sw), 1), "tremolo": round(db(tr), 1),
            "share": round(100 * sw / (sw + tr)), "acf": big["acf"], "acf_lag": big["acf_lag"], "peak": big["peak"], "peak_hz": big["peak_hz"],
            "pulse": max(m["pulse"] for m in ms), "pulse_hz": max(ms, key=lambda m: m["pulse"])["pulse_hz"]}

def trace(H, kmax=16, step=2):
    """The motion as a line for the page: the levels' movement projected on its own main direction over the
    whole phrase, over the table's mean power, split into the swell (0.25-2 Hz) and the tremolo (2-8 Hz).
    Every `step`th frame (30 a second)."""
    x = H[:, :kmax]
    m = np.sqrt((x.mean(0) ** 2).sum())
    a = int(HOLD1[0] * FPS); b = int(HOLD1[1] * FPS)
    sw, tr = _band(x, LO, MID), _band(x, MID, HI)
    u, s, vt = np.linalg.svd((sw + tr)[a:b], full_matrices=False)
    d = vt[0]
    return (sw @ d / m)[::step], (tr @ d / m)[::step]

def nulls(seed=0):
    """Synthetic levels, sixteen harmonics at 60 frames a second over the hold: each must read as named."""
    rng = np.random.default_rng(seed)
    n = int((HOLD1[1] - HOLD1[0]) * FPS) + 1
    t = np.arange(n) / FPS
    base = 1 / np.arange(1, 17)
    ph = rng.uniform(0, 2 * np.pi, 16)
    def lv(mod): return base[None, :] * (1 + mod)
    out = {}
    out["a pure tremolo, 5 Hz"] = lv(0.1 * np.sin(2 * np.pi * 5 * t[:, None] + ph))
    out["a pure swell, 0.6 Hz"] = lv(0.1 * np.sin(2 * np.pi * 0.6 * t[:, None] + ph))
    f = np.fft.rfftfreq(n, 1 / FPS)
    for name, c, wid in (("a wander: noise round 0.7 Hz", 0.7, 0.8), ("noise round 2 Hz", 2.0, 1.2)):
        Z = np.fft.rfft(rng.standard_normal((n, 16)), axis=0) * np.exp(-0.5 * (np.log2(np.maximum(f, 1e-3) / c) / wid) ** 2)[:, None]
        z = np.fft.irfft(Z, n, axis=0)
        out[name] = lv(0.1 * z / z.std())
    return {k: measures(v, 0, n / FPS) for k, v in out.items()}

if __name__ == "__main__":
    for seed in range(3):
        for k, v in nulls(seed).items(): print(seed, k.ljust(28), v)
