"""Round 20's 3: a measure of the knock that ranks the owner's clips in the owner's order, or the honest word that none does.

The owner's labels (round 19's clips, mf): 2 knocks, 1 weaker, 0 none, for the note named. A feature is taken at the named note's key-down
in the clip as heard (mono), and judged by Spearman's rank correlation with the labels; round 19's first-10-ms measure is the null
(the owner's answers contradict it) and must not pass.
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FS = 48000
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
# (clip, figure root, index of the note named, label)
LABELS = [("mid-2", 58, 3, 2), ("mid-1", 59, 3, 2), ("mid+0", 60, 3, 2), ("mid+1", 61, 3, 1), ("mid+2", 62, 3, 0), ("mid+2 D4", 62, 0, 2),
          ("top-2", 70, 0, 1), ("top-1", 71, 0, 1), ("top+0", 72, 0, 2), ("top+1", 73, 0, 2), ("top+2", 74, 0, 0)]
def band(s, lo, hi):
    X = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1 / FS); return np.fft.irfft(np.where((f >= lo) & (f < hi), X, 0), len(s))
def lev(s, a, b): seg = s[max(0, int(a * FS)):int(b * FS)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)
def features(x, notes, j):
    s = x.mean(1); a = notes[j][0]; others = [n[0] for i, n in enumerate(notes) if i != j]; f0 = 440 * 2 ** ((notes[j][2] - 69) / 12)
    def jump(y, w): return lev(y, a, a + w) - (lev(y, a - 0.03, a) if a > 0.04 else -120.0)
    lo = band(s, 40, 0.8 * f0); md = band(s, 0.8 * f0, 1500); hi = band(s, 2000, 8000)
    l10 = lev(s, a, a + 0.01); o10 = float(np.median([lev(s, b, b + 0.01) for b in others]))
    return {"r19 first 10 ms against the others (the null)": l10 - o10,
            "jump, first 10 ms over the 30 ms before": jump(s, 0.01),
            "jump under 0.8 f0, first 30 ms": jump(lo, 0.03),
            "jump 0.8 f0 to 1.5 kHz, first 30 ms": jump(md, 0.03),
            "jump 2 to 8 kHz, first 30 ms": jump(hi, 0.03),
            "attack over body, first 10 ms over 0.2 to 0.4 s": l10 - lev(s, a + 0.2, a + 0.4),
            "under 0.8 f0 against 0.8 f0 to 1.5 kHz, first 30 ms": lev(lo, a, a + 0.03) - lev(md, a, a + 0.03)}
def spearman(a, b):
    ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b)); return float(np.corrcoef(ra, rb)[0, 1])
