"""Round 2's phrase and its measure: one chord held 20 s, a change, another held 10 s; and the
modulation of the tables' harmonic levels, which is where a tremolo in the timbre shows.

The phrase runs the instrument LEAD_S seconds before its first note (common.py's lead-in).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import common as C

FS = C.FS
ON1, OFF1 = 0.2, 20.2          # the first chord, held 20 s
ON2, OFF2 = 20.2, 30.2         # the change, and the second chord held 10 s
TAIL = 1.5
END = OFF2 + TAIL
FPS = 60.0
CHORDS = {
    # Crossed hands is split at C4, so each chord has notes in both hands.
    "default": ([45, 57, 64, 69, 72], [41, 53, 60, 65, 69]),
    "fifths": ([45, 52, 57, 64], [50, 57, 62, 69]),
}

def script(sound, every=None):
    a, b = CHORDS.get(sound, CHORDS["default"])
    ev = [(ON1, OFF1, n, 85) for n in a] + [(ON2, OFF2, n, 85) for n in b]
    L = [["make", FS, C.code_of(dict(C.SOUND[sound][1]))], ["record", "prelimit", None]]
    if every: L.append(["every", 1 / FPS, "table"])
    msgs = [(t0, 1, (0x90, n, v)) for t0, t1, n, v in ev] + [(t1, 0, (0x80, n, 0)) for t0, t1, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", END], ["record", "prelimit"]]
    return L

def levels(out, layer):
    """Each frame's table, its harmonics 1 to 64 as magnitudes (the table is normalised to its peak, as
    the voice plays it). A frame with no table reads as nought."""
    H = []
    for line in out.splitlines():
        if not line.startswith("table " + layer): continue
        p = line.split()
        if p[2] == "-": H.append(np.zeros(64)); continue
        v = np.array([float(x) for x in p[3:]])
        H.append(np.abs(np.fft.rfft(v))[1:65] * 2 / len(v))
    return np.array(H)

def run(sound, renderer, env):
    """The audio and each layer's harmonic levels, frame by frame (frame i at i / FPS s into the phrase)."""
    y, out = C.readings(script(sound, every=True), renderer, env)
    H = {l: levels(out, l) for l in "AB"}
    return y, {l: h for l, h in H.items() if len(h) and h.any()}

BANDS = [("swell", 0.25, 2.0), ("tremolo", 2.0, 8.0), ("flutter", 8.0, 30.0)]

def mod_spectrum(H, t0, t1, kmax=16):
    """The modulation spectrum of harmonics 1 to kmax over [t0, t1]: each harmonic's level less its mean,
    Hann-windowed, its power summed over the harmonics and divided by the table's mean power, so a band's
    sum is the share of the table's level that moves at those rates (its depth squared)."""
    seg = H[int(t0 * FPS):int(t1 * FPS), :kmax]
    m = seg.mean(0)
    x = seg - m
    w = np.hanning(len(x))
    P = (np.abs(np.fft.rfft(x * w[:, None], axis=0)) ** 2).sum(1)
    P *= 2 / (w ** 2).sum() / len(x)          # Parseval: the band's sum is the mean-square fluctuation
    f = np.fft.rfftfreq(len(x), 1 / FPS)
    return f, P / max((m ** 2).sum(), 1e-30)

def bands(H, t0, t1):
    f, P = mod_spectrum(H, t0, t1)
    return {name: round(C.db(P[(f >= a) & (f < b)].sum(), 1e-9), 1) for name, a, b in BANDS}

def peak_hz(H, t0, t1, a=0.25, b=30.0):
    f, P = mod_spectrum(H, t0, t1)
    sel = (f >= a) & (f < b)
    return round(float(f[sel][np.argmax(P[sel])]), 2)

def course(H, win=2.0, hop=0.5):
    """The tremolo band's depth in windows of `win` s, every `hop` s: how long it lasts while held."""
    out = []
    t = 0.0
    while t + win <= len(H) / FPS:
        out.append([round(t + win / 2, 2), bands(H, t, t + win)["tremolo"]])
        t += hop
    return out

# The windows the page reports: the first chord held, from 2 s after it struck (its own onset aside) to
# its end, and the second from 1 s after the change.
HOLD1 = (ON1 + 2.0, OFF1)
HOLD2 = (ON2 + 1.0, OFF2)
