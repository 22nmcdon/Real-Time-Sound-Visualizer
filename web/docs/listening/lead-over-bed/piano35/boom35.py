"""Round 35, asked after the write-up: is C5's boom, which the owner heard with Hear set to String only, a level at all?

    python3 web/docs/listening/lead-over-bed/piano35/boom35.py     # prints the table in README.md's "C5's boom"

String only (solo 1) is not the string alone: it is the string's drive through the board's modes and the listener, with the knock,
the thump, the ring and the room taken out (make_engine.py's gStr26: the string's share is the only part left in). Solo 6 is the
string alone (the raw bridge force). For B4 to E5, v80, held 2 s, over 0.13-2 s of the mono sum:
  - the energy under 0.8 f0 and between the partials (more than 3 per cent of f0 from every stretched partial), dB of the total;
  - the loudest line between the partials, its frequency and its level against the fundamental;
  - a hump (the fundamental's envelope rising after its first 60 ms) and its ripple about a straight decay (beats), 0.2-1.8 s.
"""
import sys, numpy as np; sys.path.insert(0, "piano33"); import measure33 as M
from multiprocessing import Pool
B = "24=2,28=2,39=2,40=2,51=2"
def env(y, f, w=0.02):
    t = np.arange(len(y)) / M.FS; z = y * np.exp(-2j * np.pi * f * t); n = int(w * M.FS); return 20 * np.log10(np.abs(np.convolve(z, np.ones(n) / n, "same")) + 1e-12)
def one(a):
    k, sw = a; y = M.run(M.MODEL, ["0.1 2.0 %d 80\n" % k], 2.3, sw).mean(1); f0 = M.hz(k)
    seg = y[int(0.13 * M.FS):int(2.0 * M.FS)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)) ** 2; f = np.fft.rfftfreq(1 << 18, 1 / M.FS)
    tot = P[f > 20].sum(); sub = 10 * np.log10(P[(f > 20) & (f < 0.8 * f0)].sum() / tot)
    near = np.zeros(len(f), bool)
    for h in range(1, 30): near |= np.abs(f - h * f0 * (1 + 0.0004 * h * h)) < 0.03 * f0
    off = 10 * np.log10(P[(~near) & (f > 20) & (f < 8000)].sum() / tot)
    m = (~near) & (f > 20) & (f < 8000); i = np.argmax(np.where(m, P, 0)); top = (f[i], 10 * np.log10(P[i] / P[np.argmin(np.abs(f - f0))]))
    e = env(y, f0); a0 = int(0.12 * M.FS); pk = e[a0:a0 + int(0.06 * M.FS)].max(); later = e[a0 + int(0.06 * M.FS):int(1.5 * M.FS)]
    hump = later.max() - pk   # a rise after the attack
    # beating of the fundamental: ripple of the envelope about its slope, 0.2-1.8 s
    tt = np.arange(int(0.2 * M.FS), int(1.8 * M.FS)); ee = e[tt]; fit = np.polyval(np.polyfit(tt, ee, 1), tt); ripple = np.percentile(ee - fit, 95) - np.percentile(ee - fit, 5)
    return sub, off, top, hump, ripple
if __name__ == "__main__":
  ks = [69, 70, 71, 72, 73, 74, 75, 76]
  with Pool(4) as p:
      for lab, sw in (("solo 6 raw", B + ",15=6"), ("solo 1 string only", B + ",15=1"), ("solo 1, 53=1", B + ",53=1,15=1"), ("whole", B), ("whole, 53=1", B + ",53=1")):
          print(lab)
          for k, (sub, off, top, hump, rip) in zip(ks, p.map(one, [(k, sw) for k in ks])):
              print("  %-4s under 0.8f0 %6.1f dB  off-partial %6.1f dB  loudest off-partial %6.0f Hz at %+5.1f dB re f0  hump %+5.1f  f0 ripple %4.1f dB" % (M.nm(k), sub, off, top[0], top[1], hump, rip))
