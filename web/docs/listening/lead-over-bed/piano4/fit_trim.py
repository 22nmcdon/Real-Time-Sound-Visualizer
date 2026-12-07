"""Fit round 4's per-key level trim (research 1.3): at one hammer speed, level flat-to-rising with pitch.

    python3 web/docs/listening/lead-over-bed/piano4/fit_trim.py     # trim_table.h

Goebl and Bresin (2003): "The higher the pitch, the louder the radiated sound at the same MIDI velocity."
They give no slope; this takes 2 dB an octave from A0 to C5 and flat above, a gentle reading of
"flat-to-rising". Each key is struck alone at 1 m/s (the research's measuring speed) through the base
with the board's radiation weighting and the strings' high pass but no trim, its peak 10 ms RMS read
(research 1.4 c), the readings smoothed by a cubic in the key (one key's own beat should not set its
trim), and the trim is the target less the smoothed level, nought at middle C.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common4 as C4

KEYS = list(range(21, 109, 3)) + [108]

def peak_db(x, win=0.01):
    y = x.sum(axis=1); n = int(win * C4.FS); m = len(y) // n
    r = np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1))
    return 20 * np.log10(r.max() + 1e-30)

def target(k): return 2.0 * (min(k, 72) - 60) / 12.0

def main():
    v = C4.velocity_of(1.0)
    raw = np.array([peak_db(C4.piano4("base+rad-notrim", [(0.0, 0.6, k, v)], 0.6)) for k in KEYS])
    smooth = np.polyval(np.polyfit(KEYS, raw, 3), KEYS)
    trim = np.array([target(k) for k in KEYS]) - (smooth - np.polyval(np.polyfit(KEYS, raw, 3), 60))
    for k, a, b in zip(KEYS, raw, trim): print(k, "raw %.1f dB" % a, "trim %+.1f" % b)
    with open(os.path.join(HERE, "trim_table.h"), "w") as f:
        f.write("// Written by fit_trim.py: round 4's per-key level trim, dB, at these keys (interpolated between).\n")
        f.write("// Raw peak 10 ms RMS at 1 m/s, dB: %s\n" % ", ".join("%d %.1f" % (k, a) for k, a in zip(KEYS, raw)))
        f.write("#pragma once\nnamespace piano4 {\nconstexpr int kTrimN = %d;\n" % len(KEYS))
        f.write("constexpr double kTrimKeys[kTrimN] = { %s };\n" % ", ".join(str(k) for k in KEYS))
        f.write("constexpr double kTrimDb[kTrimN] = { %s };\n" % ", ".join("%.3f" % t for t in trim))
        f.write("""inline double trimDb(int key) {
  if (kTrimN == 1 || key <= kTrimKeys[0]) return kTrimDb[0];
  for (int i = 1; i < kTrimN; i++) if (key <= kTrimKeys[i])
    return kTrimDb[i - 1] + (kTrimDb[i] - kTrimDb[i - 1]) * (key - kTrimKeys[i - 1]) / (kTrimKeys[i] - kTrimKeys[i - 1]);
  return kTrimDb[kTrimN - 1];
}
}  // namespace piano4
""")

if __name__ == "__main__":
    main()
