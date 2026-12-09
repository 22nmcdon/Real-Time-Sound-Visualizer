"""Round 17's 2: the legato line under the pedal, measured where the ear hears the overlap - each released note at its own partials.

The line is round 16's (a note every 0.45 s, each let go as the next sounds, the pedal held through each bar of four and changed at the
bar, up for 80 ms). For each note let go inside a bar, from 0.15 to 0.35 s after it was let go, the power within 1.5 per cent of its
first four partials, leaving out any partial within 3 per cent of one of the other notes in its bar or the next. Three renders:
pedalled; the same line with every key held to its bar's end and no pedal (what lifting the dampers should equal); and no pedal at all
(the null: released notes damped). The number: pedalled less held, per note (dB), and after each pedal change the bar's notes 0.3 s on,
less the same line unpedalled.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FS = 48000
KS = (60, 62, 64, 65, 67, 69, 71, 72, 71, 69, 67, 65, 64, 62, 60, 55)
def hz(k): return 440.0 * 2 ** ((k - 69) / 12)
def line(gap=0.08):
    notes = [(0.45 * i, 0.5, k, 62 + (i % 3) * 4) for i, k in enumerate(KS)]
    ped = [("pedal", 0.05, 1)] + sum([[("pedal", 1.8 * b, 0), ("pedal", 1.8 * b + gap, 1)] for b in range(1, 4)], []) + [("pedal", 7.6, 0)]
    return notes, 8.5, ped
def held():
    """Each key held to its bar's end (its bar: four notes, 1.8 s), no pedal."""
    return [(0.45 * i, 1.8 * (i // 4 + 1) - 0.45 * i, k, 62 + (i % 3) * 4) for i, k in enumerate(KS)], 8.5
def own(x, i, t0=0.15, t1=0.35):
    """Note i's power at its own partials, t0 to t1 after it was let go (dB)."""
    s = x.mean(1) if x.ndim == 2 else x; rel = 0.45 * i + 0.5; seg = s[int((rel + t0) * FS):int((rel + t1) * FS)]; N = 1 << 16
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2; f = np.fft.rfftfreq(N, 1 / FS); b = i // 4
    others = [KS[j] for j in range(len(KS)) if j != i and (j // 4 in (b, b + 1))]
    keep = np.zeros_like(P, bool)
    for m in range(1, 5):
        fm = m * hz(KS[i]); band = np.abs(f - fm) < 0.015 * fm
        if any(abs(fm / (n * hz(o)) - 1) < 0.03 for o in others for n in range(1, 9)): continue
        keep |= band
    return 10 * math.log10(P[keep].sum() + 1e-30) if keep.any() else float("nan")
INSIDE = [i for i in range(len(KS) - 1) if i % 4 != 3]   # let go inside a bar (the bar's last is let go as the pedal changes)
def overlap(ped, ref): return [own(ped, i) - own(ref, i) for i in INSIDE]
def after_change(ped, dry, t=0.3):
    """After each pedal change (1.8, 3.6, 5.4 s), the bar before's notes at their own partials t s on: pedalled less unpedalled (dB)."""
    out = []
    for b in (1, 2, 3):
        s1, s2 = (y.mean(1) for y in (ped, dry)); a = int((1.8 * b + t) * FS); N = 1 << 16; e = []
        for y in (s1, s2):
            seg = y[a:a + int(0.15 * FS)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2; f = np.fft.rfftfreq(N, 1 / FS); keep = np.zeros_like(P, bool)
            for i in range(4 * (b - 1), 4 * b - 1):   # the bar's last note is let go 50 ms after the change, by the line's own timing: left out
                for m in (1, 2):
                    fm = m * hz(KS[i])
                    if any(abs(fm / (n * hz(KS[j])) - 1) < 0.03 for j in range(4 * b, min(4 * b + 4, len(KS))) for n in range(1, 9)): continue
                    keep |= np.abs(f - fm) < 0.015 * fm
            e.append(10 * math.log10(P[keep].sum() + 1e-30))
        out.append(e[0] - e[1])
    return out
