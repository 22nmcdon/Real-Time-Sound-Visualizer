"""String's travel closed loop: the measures at every tenth (or the steps given) on the four sounds, one
render a step, at a Pace, under a law (SL_ fields, build4.py).
    python3 round4/travel4.py PACE [SL_field=value ...] [--steps 0,10,...]"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r4

def one(job):
    sound, s, pace, law = job
    return sound, s, r4.measure(sound, s, pace, 0, law)

if __name__ == "__main__":
    args = sys.argv[1:]
    steps = list(range(0, 101, 10))
    if "--steps" in args:
        i = args.index("--steps"); steps = [int(v) for v in args[i + 1].split(",")]; args = args[:i] + args[i + 2:]
    pace = float(args[0]); law = dict(a.split("=", 1) for a in args[1:])
    with Pool(4) as p: res = p.map(one, [(snd, s, pace, law) for s in steps for snd in r4.SOUNDS])
    for snd in r4.SOUNDS:
        rs = [m for so, s, m in res if so == snd]
        print(snd.ljust(8), "motion", " ".join("%6.1f" % m["motion"] for m in rs))
        print(" " * 8, "trem  ", " ".join("%6.1f" % m["tremolo"] for m in rs))
        print(" " * 8, "share ", " ".join("%6d" % m["share"] for m in rs))
        print(" " * 8, "acf   ", " ".join("%6.2f" % m["acf"] for m in rs))
