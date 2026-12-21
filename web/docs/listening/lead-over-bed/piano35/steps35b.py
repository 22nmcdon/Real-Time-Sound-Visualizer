"""Round 35: which of round 34's steps makes the treble thin and metallic - each step alone on the base, and round 34 whole less each step.

    python3 web/docs/listening/lead-over-bed/piano35/steps35b.py     # steps35b.json

steps35.py measured each step alone and found no step that alone moves the treble's 2-8 kHz share up; but it left out step 6 (the
smooth trims, 51=1) and measured only the first 300 ms. Here, per register (as steps35.py), at the player, v80, a note held 1.2 s:
  - loudness (meter35's sones, as sone dB), the register's mean;
  - body: the share below 500 Hz, 30-500 ms (dB of the total) - in the treble that is the board, the knock and the room under the
    string, the thing a thin sound lacks;
  - air: the share from 4 to 16 kHz, 30-500 ms (dB) - the string's upper partials and anything brittle;
  - string over the rest: the string alone (solo 1) less the whole, in sone dB - how far the strings stand out of what is around them
    (nought would be all string);
  - metal: the share of 300-1100 ms that lies away from the string's own partials (more than 2 per cent off every peak of the string
    alone's spectrum, in dB) - a halo or a ring the string does not have.
Leave-one-out reads the same in the other direction: a step whose absence takes the treble back is the step.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35; M.loudness = meter35.loudness   # round 35's meter: measure33's summed bands counted a tone at a band's edge twice (meter35.py)
B = "24=2,28=2,39=2,40=2"
STEP = {"1 ring and room": "44=0.70,45=1.84", "2 dampers": "46=1", "3 listener and board": "47=2", "4 hammer": "49=1", "5 bass tuning": "50=3",
        "6 smooth trims": "51=1"}
ALONE1 = "44=0.535,45=1.826"   # step 1 alone at round 35's gains (calibrate35.json), since round 34's were set by energy
CONF = {"base": B}
for s, v in STEP.items(): CONF["alone: " + s] = B + "," + (ALONE1 if s.startswith("1") else v)
CONF["round 34 whole"] = B + "," + ",".join(STEP.values())
for s in STEP: CONF["34 less " + s] = B + "," + ",".join(v for t, v in STEP.items() if t != s)
REG = {"treble C6-C8": range(84, 109, 3), "middle C4-B5": range(60, 84, 3), "low A0-C2": range(21, 37, 2)}
N = 1 << 17; F = np.fft.rfftfreq(N, 1 / M.FS)
def spec(x, a, b):
    seg = x.mean(1)[int(a * M.FS):int(b * M.FS)]; return np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2
def offpeak(P, Ps):
    """The share of P lying more than 2 per cent from every peak of Ps (the string alone), in dB; peaks are bins 30 dB within the
    string's largest and local maxima over 1 per cent."""
    db = 10 * np.log10(Ps + 1e-30); top = db.max(); near = np.zeros(len(P), bool)
    w = max(3, int(0.01 * 200 / (F[1])))
    cand = np.where((db > top - 30) & (F > 40))[0]
    for i in cand:
        lo, hi = max(0, i - int(i * 0.01) - 1), i + int(i * 0.01) + 2
        if db[i] >= db[lo:hi].max(): near |= (F > F[i] * 0.98) & (F < F[i] * 1.02)
    return 10 * np.log10(P[~near & (F > 40)].sum() / P[F > 40].sum() + 1e-12)
def one(args):
    k, sw = args; ln = ["0.1 1.2 %d 80\n" % k]
    x = M.run(M.MODEL, ln, 1.4, sw); s = M.run(M.MODEL, ln, 1.4, sw + ",15=1")
    P = spec(x, 0.13, 0.6); tot = P[F > 20].sum()
    body = 10 * np.log10(P[(F > 20) & (F < 500)].sum() / tot); air = 10 * np.log10(P[(F >= 4000) & (F < 16000)].sum() / tot)
    L = M.sone_db(M.loudness(x)); Ls = M.sone_db(M.loudness(s))
    metal = offpeak(spec(x, 0.4, 1.2), spec(s, 0.4, 1.2))
    return L, body, air, Ls - L, metal
KEYS = ("loudness", "body_lt500_db", "air_4_16k_db", "string_over_whole", "metal_offpeak_db")
def nulls():
    """The off-peak share reads near its floor for the string against itself, and high for a string against a different note (a known
    wrong pairing), so it can tell a halo from the string."""
    s = M.run(M.MODEL, ["0.1 1.2 96 80\n"], 1.4, B + ",15=1"); o = M.run(M.MODEL, ["0.1 1.2 91 80\n"], 1.4, B + ",15=1")
    same = offpeak(spec(s, 0.4, 1.2), spec(s, 0.4, 1.2)); other = offpeak(spec(o, 0.4, 1.2), spec(s, 0.4, 1.2))
    assert same < -25, same; assert other > -6, other
    return same, other
if __name__ == "__main__":
    print("null: off-peak share, string against itself %.1f dB, against another note %.1f dB" % nulls(), flush=True)
    from multiprocessing import Pool
    out = {}
    with Pool(4) as pool:
        for name, sw in CONF.items():
            out[name] = {"switches": sw}
            for reg, ks in REG.items():
                R = np.array(pool.map(one, [(k, sw) for k in ks])); out[name][reg] = dict(zip(KEYS, R.mean(0).tolist()))
            print("%-30s " % name + " | ".join("%s: L %.1f body %.1f air %.1f str %.1f metal %.1f" % (reg.split()[0], *out[name][reg].values()) for reg in REG), flush=True)
    json.dump(out, open(os.path.join(HERE, "steps35b.json"), "w"), indent=1)
