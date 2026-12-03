"""The measures: what a step of the knob does to a render, and what the loop alone does."""
import numpy as np
import common as C
FS = C.FS

def bands_t(x, t0, t1, hop=0.05, n=4096):
    """Third-octave band powers, 50 Hz to 12 kHz, in frames `hop` apart: (frames, bands)."""
    seg = x[int(t0 * FS):int(t1 * FS)].sum(axis=1)
    fr = np.fft.rfftfreq(n, 1 / FS)
    edges = 50 * 2 ** (np.arange(0, 25) / 3)
    idx = [(fr >= a) & (fr < b) for a, b in zip(edges[:-1], edges[1:])]
    w = np.hanning(n)
    out = []
    for i in range(0, len(seg) - n, int(hop * FS)):
        p = np.abs(np.fft.rfft(seg[i:i + n] * w)) ** 2
        out.append([p[m].sum() for m in idx])
    return np.array(out), edges

def diff_db(a, b, ref, t0, t1):
    i0, i1 = int(t0 * FS), int(t1 * FS)
    d = a[i0:i1] - b[i0:i1]
    return round(C.db(np.mean(d ** 2) / max(np.mean(ref[i0:i1] ** 2), 1e-30), 1e-15), 1)

def colour_dist(a, b, t0, t1):
    """The loop study's: half the summed absolute difference of the two renders' band shares, dB."""
    A, B = bands_t(a, t0, t1)[0].sum(0), bands_t(b, t0, t1)[0].sum(0)
    A, B = A / A.sum(), B / B.sum()
    return round(C.db(np.abs(A - B).sum() / 2, 1e-12), 1)

def stats(x, t0, t1):
    """A render's colour and motion, phase-blind, so a chaotic loop's detail does not count:
    brightness - the power-weighted mean band, in octaves over 50 Hz;
    motion - how fast the colour moves: the mean frame-to-frame change of the band shares (in dB, power-
      weighted), per second;
    slosh - the frequency, in hertz, below which half the motion's power lies (the colour's modulation
      spectrum's median): a slower string sloshes lower."""
    P, edges = bands_t(x, t0, t1)
    tot = P.sum(1, keepdims=True) + 1e-30
    share = P / tot
    oct_ = np.log2(edges[:-1] * 2 ** (1 / 6) / 50)
    bright = float((share * oct_).sum(1).mean())
    cen = (share * oct_).sum(1)  # the colour's centre, frame by frame
    L = 10 * np.log10(P + 1e-20)
    dL = np.abs(np.diff(L, axis=0))
    wgt = share[1:] + share[:-1]
    motion = float((dL * wgt).sum(1).mean() / 0.05 / 2)
    c = cen - cen.mean()
    spec = np.abs(np.fft.rfft(c * np.hanning(len(c)))) ** 2
    f = np.fft.rfftfreq(len(c), 0.05)
    cs = np.cumsum(spec[1:]); slosh = float(f[1:][np.searchsorted(cs, cs[-1] / 2)])
    return {"bright": round(bright, 3), "motion": round(motion, 2), "slosh": round(slosh, 2)}
