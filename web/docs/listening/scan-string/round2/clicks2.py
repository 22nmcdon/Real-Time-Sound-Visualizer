"""No clicks: each sound played fast - eight chord changes 0.4 s apart, then a line at eight notes a second -
today, and under each law at 50 and 100, its clicks counted with the core's own measure
(core/tests/pieces/clicks.py's `clicks`: a millisecond whose energy above 15 kHz is eight times the median
of the 80 ms round it). The null: the string's table kicked by a tenth of its peak on one frame (SS_KICK)
must add clicks, so the measure can see what a string could do wrong.   -> round2/clicks2.json"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import numpy as np
import common as C, laws

# core/tests/pieces/clicks.py's measure, copied whole (importing it builds the core's test kit).
TAIL = 0.06
def clicks(x, rate, k=8.0, floor=5e-4, cut=15000, win=0.001, ctx=0.04):
    out = []
    for ch in (0, 1):
        pad = 4800
        y = np.concatenate([np.zeros(pad), x[:, ch].astype(float), np.zeros(pad)])
        spec = np.fft.rfft(y)
        spec[np.fft.rfftfreq(len(y), 1 / rate) < cut] = 0
        h = np.fft.irfft(spec, len(y))[pad:-pad]
        n = int(win * rate)
        m = len(h) // n
        e = np.sqrt((h[:m * n].reshape(m, n) ** 2).mean(1))
        c = int(ctx / win)
        for i in range(m - int(TAIL / win)):
            if e[i] < floor: continue
            ref = np.median(e[max(0, i - c):i + c + 1])
            if e[i] > k * ref and e[i] >= e[max(0, i - 1)] and e[i] >= e[min(m - 1, i + 1)]:
                out.append((ch, i * n / rate, float(e[i])))
    return out

def script(sound):
    seq = [[45, 57, 64, 69, 72], [41, 53, 60, 65, 69], [48, 55, 64, 67, 72], [43, 55, 62, 67, 71]] * 2
    ev = [(0.2 + 0.4 * i, 0.2 + 0.4 * i + 0.38, n, 90) for i, ch in enumerate(seq) for n in ch]
    line = [57, 60, 64, 69, 72, 69, 64, 60, 55, 59, 62, 67, 71, 67, 62, 59]
    ev += [(3.6 + 0.125 * i, 3.6 + 0.125 * i + 0.12, n, 90) for i, n in enumerate(line)]
    end = 3.6 + 0.125 * len(line) + 0.5
    L = [["make", C.FS, C.code_of(dict(C.SOUND[sound][1]))], ["record", "prelimit", None]]
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", end + 0.3], ["record", "prelimit"]]
    return L

def one(job):
    sound, law, x, kick = job
    env = laws.env(law, x) if law != "today" else None
    if kick: env = dict(env, SS_KICK=kick)
    y = C.render(script(sound), "proto" if env else "stock", env)
    return job, len(clicks(y, C.FS))

if __name__ == "__main__":
    jobs = [(s, "today", 0, 0) for s in ["crossed", "pad", "fifths", "saw"]]
    jobs += [(s, l, x, 0) for s in ["crossed", "pad", "fifths", "saw"] for l in ("even", "calm", "swing") for x in (0.5, 1.0)]
    jobs += [(s, "calm", 1.0, 300) for s in ["crossed", "pad", "fifths", "saw"]]
    # The loop's own wander in the count: Crossed hands clicks at its own chord changes today, so each law
    # at a ten-thousandth and two more nudges, which change nothing a listener could hear.
    jobs += [("crossed", l, x, 0) for l in ("even", "calm", "swing") for x in (1e-4, 2e-4, 3e-4)]
    with Pool(4) as p: res = p.map(one, jobs)
    out = [{"sound": j[0], "law": j[1], "x": j[2], "kick": j[3], "clicks": n} for j, n in res]
    for r in out: print(r)
    json.dump(out, open(os.path.join(HERE, "clicks2.json"), "w"), indent=0)
