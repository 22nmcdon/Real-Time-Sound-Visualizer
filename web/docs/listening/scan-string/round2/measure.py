"""Round 2's measures: the tremolo band (2-8 Hz) of the tables' harmonic levels, at each step of a law,
on the four sounds, over the long phrase.   python3 round2/measure.py LAW [step]   -> round2/m-LAW.json"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import long as LG, laws

SOUNDS = ["crossed", "pad", "fifths", "saw"]

def one(job):
    sound, law, x = job
    env = laws.env(law, x)
    _, H = LG.run(sound, "proto" if env else "stock", env)
    r = {"sound": sound, "law": law, "x": x, "layers": {}}
    for l, h in H.items():
        r["layers"][l] = {"hold1": LG.bands(h, *LG.HOLD1), "hold2": LG.bands(h, *LG.HOLD2),
                          "peak1": LG.peak_hz(h, *LG.HOLD1),
                          "after": LG.bands(h, LG.ON2, LG.ON2 + 3), "onset": LG.bands(h, LG.ON1, LG.ON1 + 3), "course": LG.course(h)}
    return r

def main():
    law = sys.argv[1]
    step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
    xs = [round(k * step, 3) for k in range(int(round(1 / step)) + 1)]
    jobs = [(s, law, x) for s in SOUNDS for x in xs]
    with Pool(4) as p: res = p.map(one, jobs)
    json.dump(res, open(os.path.join(HERE, "m-%s.json" % law), "w"))
    for r in res:
        L = r["layers"]
        print("%-8s %-5s %4.2f " % (r["sound"], law, r["x"]) + "  ".join(
            "%s: swell %6.1f trem %6.1f flut %6.1f | trem2 %6.1f pk %5.2f" % (l, v["hold1"]["swell"], v["hold1"]["tremolo"], v["hold1"]["flutter"], v["hold2"]["tremolo"], v["peak1"]) for l, v in L.items()))

if __name__ == "__main__":
    main()
