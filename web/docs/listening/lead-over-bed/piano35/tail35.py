"""Round 35, after the owner's first listening: the loud pedalled chord's tail "feels phasey" - what moves in it?

    python3 web/docs/listening/lead-over-bed/piano35/tail35.py     # prints the table in README.md's "The phasey tail"

The page's figure (C2 G2 C3 E3 G3 C4 E4 G4 C5 E5 at v120, pedalled, held 3 s). Over 1.0-3.2 s, the spectrum in 0.2 s frames every
50 ms from 100 Hz to 5 kHz; each bin's level less a smooth (quadratic) decay; the spread of what is left, weighted by each bin's power -
how much the tail's spectrum moves (beats and moving notches), for the mono sum, the left channel and the side (L - R). Each part
switched off in turn. Null: the base's mono through a moving comb (a flanger, 1.5-4 ms at 0.3 Hz) reads far above the base.
"""
import sys, numpy as np; sys.path.insert(0, "piano33"); import measure33 as M
from multiprocessing import Pool
B = "24=2,28=2,39=2,40=2"
CH = ["pedal 0.02 1\n"] + ["0.1 3.0 %d 120\n" % k for k in (36, 43, 48, 52, 55, 60, 64, 67, 72, 76)]
def flux(x, a=1.0, b=3.2, W=0.2, hop=0.05):
    n = int(W * M.FS); h = int(hop * M.FS); fr = []; N = 1 << 14; f = np.fft.rfftfreq(N, 1 / M.FS); sel = (f > 100) & (f < 5000)
    for s in range(int(a * M.FS), int(b * M.FS) - n, h): fr.append(10 * np.log10(np.abs(np.fft.rfft(x[s:s + n] * np.hanning(n), N))[sel] ** 2 + 1e-20))
    S = np.array(fr); t = np.arange(len(S))[:, None]
    fit = np.polyval(np.polyfit(np.arange(len(S)), S, 2), t) if False else None
    c = np.polyfit(np.arange(len(S)), S, 2); trend = c[0] * t ** 2 + c[1] * t + c[2]
    res = S - trend; w = 10 ** (S.mean(0) / 10); w /= w.sum()
    return float(np.sum(w * res.std(0)))
def one(a):
    lab, model, sw = a; x = M.run(model, CH, 3.3, sw); L, R = x[:, 0], x[:, 1]
    return lab, flux(0.5 * (L + R)), flux(L), flux(L - R + 1e-9 * np.random.randn(len(L))), (lambda: None) and 0
CASES = [("base", M.MODEL, B), ("no ring (4=1)", M.MODEL, B + ",4=1"), ("no room (5=1)", M.MODEL, B + ",5=1"), ("no early taps (6=1)", M.MODEL, B + ",6=1"), ("no room tail (7=1)", M.MODEL, B + ",7=1"),
         ("no duplex (8=1)", M.MODEL, B + ",8=1"), ("no bank", M.MODEL.replace("+bank15=2", ""), B), ("unisons from research (50=3)", M.MODEL, B + ",50=3"),
         ("ring and room from board (44,45)", M.MODEL, B + ",44=0.535,45=1.826"), ("audience ear (38=1)", M.MODEL, B + ",38=1"), ("string only", M.MODEL, B + ",15=1"), ("raw string", M.MODEL, B + ",15=6")]
def flanged(x, d0=0.0015, d1=0.004, rate=0.3):
    t = np.arange(len(x)) / M.FS; d = (d0 + (d1 - d0) * 0.5 * (1 + np.sin(2 * np.pi * rate * t))) * M.FS
    idx = np.arange(len(x)) - d; i0 = np.floor(idx).astype(int).clip(0, len(x) - 2); fr = idx - np.floor(idx)
    return 0.5 * (x + (1 - fr) * x[i0] + fr * x[i0 + 1])

def main():
  with Pool(4) as p:
      for lab, m, l, s, _ in p.map(one, CASES): print("%-34s tail fluctuation: mono %.2f dB, left %.2f dB, side (L-R) %.2f dB" % (lab, m, l, s), flush=True)

  x = M.run(M.MODEL, CH, 3.3, B); m = 0.5 * (x[:, 0] + x[:, 1]); a_, b_ = flux(m), flux(flanged(m)); assert b_ > 3 * a_, (a_, b_)
  print("null: base mono %.2f dB, through a moving comb %.2f dB" % (a_, b_))
  with Pool(3) as p:
      for lab, mo, l, s_, _ in p.map(one, [("50=1 dispersion", M.MODEL, B + ",50=1"), ("50=2 and stretch", M.MODEL, B + ",50=2")]): print("%-34s tail fluctuation: mono %.2f dB, left %.2f dB, side (L-R) %.2f dB" % (lab, mo, l, s_))
if __name__ == "__main__": main()
