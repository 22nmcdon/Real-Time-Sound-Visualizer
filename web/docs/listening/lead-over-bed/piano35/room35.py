"""Round 35: the room, by register - is it where "boxy" lives?

    python3 web/docs/listening/lead-over-bed/piano35/room35.py     # room35.json

calibrate35.py found the room fed the whole sound (45, round 34's step 1) as loud as the base's room by loudness on its two fixtures at
1.83, round 34's own gain - so not too loud overall. Here, single notes at v80 held 1 s, at the player, every third key:
  - the room alone (solo 5), the base's and the whole-mix room at 1.826: its loudness (meter35's sones, over the note's 1.2 s), by
    register, and its share under 300 Hz (dB of its power, 30-1100 ms) - the part of a room that makes a sound boxy;
  - the room against the whole sound: the whole's loudness less the room alone's, by register (how far the room sits under the piano).
Null: the low share reads about 0 dB for a 100 Hz tone and under -30 dB for a 2 kHz one.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
import meter35; M.loudness = meter35.loudness
B = "24=2,28=2,39=2,40=2"
ROOMS = {"the base's room": B, "the room fed the whole sound (45=1.826)": B + ",45=1.826"}
REG = {"low A0-B2": range(21, 48, 3), "middle C3-B5": range(48, 84, 3), "treble C6-C8": range(84, 109, 3)}
def low_share(y, a=0.13, b=1.2):
    seg = y[int(a * M.FS):int(b * M.FS)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / M.FS)
    return 10 * np.log10(P[(f > 20) & (f < 300)].sum() / P[f > 20].sum() + 1e-12)
def one(args):
    k, sw = args; ln = ["0.1 1.0 %d 80\n" % k]
    room = M.run(M.MODEL, ln, 1.4, sw + ",15=5"); whole = M.run(M.MODEL, ln, 1.4, sw)
    Lr = M.sone_db(M.loudness(room, 0.03, 1.2)); Lw = M.sone_db(M.loudness(whole, 0.03, 1.2))
    return Lr, low_share(room.mean(1)), Lw - Lr
def nulls():
    t = np.arange(int(1.4 * M.FS)) / M.FS
    lo, hi = low_share(np.sin(2 * np.pi * 100 * t)), low_share(np.sin(2 * np.pi * 2000 * t)); assert lo > -0.5 and hi < -30, (lo, hi); return lo, hi
if __name__ == "__main__":
    print("null: the low share of 100 Hz %.1f dB, of 2 kHz %.1f dB" % nulls())
    from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for name, sw in ROOMS.items():
            out[name] = {}
            for reg, ks in REG.items():
                R = np.array(p.map(one, [(k, sw) for k in ks])); out[name][reg] = dict(zip(("room_loudness", "room_low_share_db", "whole_over_room"), R.mean(0).tolist()))
            print("%-42s " % name + " | ".join("%s: room %.1f, under 300 Hz %.1f dB, whole over room %.1f" % (reg.split()[0], *out[name][reg].values()) for reg in REG), flush=True)
    json.dump(out, open(os.path.join(HERE, "room35.json"), "w"), indent=1)
