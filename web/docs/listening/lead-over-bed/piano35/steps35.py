"""Round 35: each of round 34's steps alone on the base, not stacked (the owner heard round 34's treble thin and metallic and its low
register synthetic; which step does it?).

    python3 web/docs/listening/lead-over-bed/piano35/steps35.py     # steps35.json

For each step alone, at the player, v80, notes held 1 s, by register (the treble C6-C8, the middle C4-B5, the low A0-C2):
  - loudness (measure33's ISO 226 sones, 30-500 ms), the register's mean - the first look, on the meter meter35.py later found
    counting a tone at a band's edge twice; steps35b.py is the reading to use;
  - the spectral centroid over the first 300 ms, over f0 (how bright, as a multiple of the note);
  - the share of the 2-8 kHz band (dB of the total, first 300 ms);
  - partial 2 against partial 1 (dB), the register's mean.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"
STEPS = {"base": B, "1 ring and room (by loudness)": B + ",44=0.627,45=1.623", "2 dampers to G6": B + ",46=1", "3a one listener": B + ",47=1",
         "3b one listener and the cheaper board": B + ",47=2", "4 hammer law": B + ",49=1", "5a dispersion": B + ",50=1", "5b and the stretch": B + ",50=2",
         "5c and the unisons": B + ",50=3"}
REG = {"treble C6-C8": range(84, 109, 3), "middle C4-B5": range(60, 84, 3), "low A0-C2": range(21, 37, 2)}
def one(args):
    k, sw = args; x = M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, sw); m = x.mean(1); seg = m[int(0.1 * M.FS):int(0.4 * M.FS)]
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / M.FS); f0 = M.hz(k)
    cen = (P * f).sum() / P.sum() / f0; hb = 10 * np.log10(P[(f >= 2000) & (f < 8000)].sum() / P.sum())
    p = lambda n: P[(f > n * f0 * 0.97) & (f < n * f0 * 1.06)].sum()
    return M.sone_db(M.loudness(x)), cen, hb, 10 * np.log10(p(2) / p(1))
if __name__ == "__main__":
    from multiprocessing import Pool
    out = {}
    with Pool(4) as pool:
        for name, sw in STEPS.items():
            out[name] = {}
            for reg, ks in REG.items():
                R = np.array(pool.map(one, [(k, sw) for k in ks])); out[name][reg] = dict(zip(("loudness", "centroid_over_f0", "share_2_8k_db", "p2_over_p1_db"), R.mean(0).tolist()))
            print("%-40s " % name + " | ".join("%s: loud %.1f cen %.1f hb %.1f p2 %.1f" % (reg.split()[0], *out[name][reg].values()) for reg in REG), flush=True)
    json.dump(out, open(os.path.join(HERE, "steps35.json"), "w"), indent=1)
