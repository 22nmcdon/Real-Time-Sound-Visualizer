"""Round 37: C5's boom and the sympathetic ring, by moving what might make them.

    python3 web/docs/listening/lead-over-bed/piano37/boom37.py     # boom37.json

The boom (String only and Whole): does moving the board's modes at 536.2 and 560.2 Hz (switch 58, per cent) change C5? For C5 and C#5
at v80, String only, held 1.2 s:
  - wobble: the fundamental's envelope (the signal turned down by f0, a 10 ms average), 0.05-0.6 s after the strike (the note starts at 0.1 s), in dB; its power
    from 8 to 25 Hz against its whole variation about a straight decay (dB) - a beat at 13 Hz, as 536 against 523, reads here;
  - early loss: how far the fundamental falls from its peak to 0.3 s (dB);
  - level: meter35's loudness.
The sympathetic ring (Whole only): the halo's lines at 1668 and 1873 Hz against each key's fundamental over 0.15-1.3 s, B4, C5 and D5,
with the halo (switch 57) at 1 and 0, and the room off (switch 5) beside them.
Null: the wobble of a pure tone at C5 decaying 20 dB/s, and of the same with a tone 13 Hz above it at -10 dB, must differ by 10 dB.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano33")); sys.path.insert(0, os.path.join(LOB, "piano35"))
import measure33 as M, meter35; M.loudness = meter35.loudness
B = "24=2,28=2,39=2,40=2"
def wobble(y, f0, on=0.1):
    t = np.arange(len(y)) / M.FS; z = y * np.exp(-2j * np.pi * f0 * t); n = int(0.01 * M.FS)
    e = 20 * np.log10(np.abs(np.convolve(z, np.ones(n) / n, "same")) + 1e-15)
    a, b = int((on + 0.05) * M.FS), int((on + 0.6) * M.FS); tt = t[a:b]; ee = e[a:b] - np.polyval(np.polyfit(tt, e[a:b], 1), tt)
    P = np.abs(np.fft.rfft(ee * np.hanning(len(ee)))) ** 2; f = np.fft.rfftfreq(len(ee), 1 / M.FS)
    band = P[(f >= 8) & (f <= 25)].sum(); tot = P[(f > 0.5) & (f < 100)].sum()
    i0 = int(np.argmax(e[:int((on + 0.1) * M.FS)])); return 10 * np.log10(band / tot + 1e-12), float(np.std(ee)), e[i0] - e[int((on + 0.3) * M.FS)]
def boom(a):
    k, sh = a; x = M.run(M.MODEL, ["0.1 1.2 %d 80\n" % k], 1.4, B + ",15=1,58=%g" % sh); y = x.mean(1)
    w, sd, fall = wobble(y, M.hz(k)); return k, sh, w, sd, fall, M.sone_db(M.loudness(x))
def halo(a):
    k, lab, sw = a; y = M.run(M.MODEL, ["0.1 1.2 %d 80\n" % k], 2.0, sw).mean(1); f0 = M.hz(k)
    seg = y[int(0.15 * M.FS):int(1.3 * M.FS)]; N = 1 << 19; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2; f = np.fft.rfftfreq(N, 1 / M.FS)
    pf = P[np.abs(f - f0) < 0.012 * f0].max(); lv = lambda c: 10 * np.log10(P[np.abs(f - c) < 6].max() / pf)
    return k, lab, lv(1668), lv(1873)
def nulls():
    t = np.arange(int(1.4 * M.FS)) / M.FS; f0 = M.hz(72); d = 10 ** (-20 * t / 20)
    a = wobble(d * np.sin(2 * np.pi * f0 * t), f0, 0.0)[0]; b = wobble(d * (np.sin(2 * np.pi * f0 * t) + 0.316 * np.sin(2 * np.pi * (f0 + 13) * t)), f0, 0.0)[0]
    assert b > a + 10, (a, b); return a, b
if __name__ == "__main__":
    print("null: wobble of a pure tone %.1f dB, with a tone 13 Hz above at -10 dB %.1f dB" % nulls())
    from multiprocessing import Pool
    out = {"boom": {}, "halo": {}}
    with Pool(4) as p:
        for k, sh, w, sd, fall, L in p.map(boom, [(k, sh) for k in (72, 73, 71, 74) for sh in (-6, -3, 0, 3, 6)]):
            out["boom"]["%s 58=%g" % (M.nm(k), sh)] = {"wobble_8_25hz_db": w, "envelope_sd_db": sd, "fall_to_0.4s_db": fall, "loudness": L}
            print("%-4s 58=%+g  wobble %6.1f dB (envelope sd %.2f dB), fall by 0.4 s %5.1f dB, loudness %.1f" % (M.nm(k), sh, w, sd, fall, L), flush=True)
        cases = [] if '--boom' in sys.argv else [(k, lab, sw) for k in (71, 72, 74) for lab, sw in (("whole", B), ("whole, halo off (57=0)", B + ",57=0"), ("whole, room off (5=1)", B + ",5=1"), ("string only", B + ",15=1"))]
        for k, lab, a, b in p.map(halo, cases):
            out["halo"]["%s %s" % (M.nm(k), lab)] = {"1668": a, "1873": b}; print("%-4s %-24s 1668 Hz %+6.1f dB, 1873 Hz %+6.1f dB" % (M.nm(k), lab, a, b), flush=True)
    json.dump(out, open(os.path.join(HERE, "boom37.json"), "w"), indent=1)
