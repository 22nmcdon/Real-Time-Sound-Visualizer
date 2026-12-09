"""Round 22's (c): each key's treble voiced again without the -15 dB floor (tables/tone_t22.txt, tone22.json), from round 16's table, by round 16's method.

    python3 web/docs/listening/lead-over-bed/piano16/tone16.py MODEL

Round 15 voiced the treble (tone15.py) on a model without the lighter hammer carried past B5 and before its own loudness fit, then
changed both: its neighbouring steps rose to 4.2 dB at the median and 12.7 at the 95th at the player (round 14: 2.6 and 9.7). Here the
fit starts from round 15's table on the model it plays in (rungs 1 and 2, their voicing), two first-order shelves over 1.2 kHz as
before, -15 to +20 dB, C2 to C6 at velocity 70. A key's shelf moves both listening points alike, so each pass takes, for each key, the
mean of its share's distance (over 2 kHz, the first 300 ms) from the player's and from the audience's cubic through the keys. Four
passes; the measure of steps is round 15's (C3 to B5, the player, the audience and the board alone).
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano11"))
import common22 as C16
import lidrec11 as LR
FS = C16.FS; KEYS = list(range(36, 85)); AUD = "+mic=audR"
BOARD = "+-mic=playerR+-lid12=open+-hb=1200+-occ+solo=board"
def share(a): m, k = a; return LR.bright(C16.piano22(m, [(0.0, 1.5, k, 70)], 1.5), FS)[0]
def shares(m, keys=KEYS):
    with ProcessPoolExecutor(4) as E: return dict(zip(keys, E.map(share, [(m, k) for k in keys])))
def steps(m, keys=range(48, 84)):
    s = shares(m, list(keys)); st = np.abs(np.diff([s[k] for k in keys]))
    return {"median": float(np.median(st)), "p95": float(np.percentile(st, 95)), "max": float(st.max()), "share": [s[k] for k in keys]}
def write(name, tone):
    with open(os.path.join(C16.TABLES, "tone_%s.txt" % name), "w") as f:
        for k in KEYS: f.write("%d %.3f\n" % (k, tone[k]))
LO = -40.0   # the floor taken down from round 16's -15 (C5 and C#5 sat on it)
def main(model, name="t22", passes=4):
    t15 = {int(a): float(b) for a, b in (l.split() for l in open(os.path.join(C16.TABLES, "tone_t16.txt")))}
    tone = {k: t15.get(k, 0.0) for k in KEYS}; write(name, tone); out = {"model": model, "passes": []}
    m = model + "+tone=" + name; x = np.array(KEYS, float)
    out["before"] = {pt: steps(m + mic) for pt, mic in (("player", ""), ("audience", AUD))}
    for p in range(passes):
        dev = np.zeros(len(KEYS))
        for mic in ("", AUD):
            s = shares(m + mic); y = np.array([s[k] for k in KEYS]); dev += 0.5 * (np.polyval(np.polyfit(x, y, 3), x) - y)
        for i, k in enumerate(KEYS): tone[k] = float(np.clip(tone[k] + dev[i], LO, 20))
        write(name, tone)
        out["passes"].append({"tone": dict(tone), **{pt: steps(m + mic) for pt, mic in (("player", ""), ("audience", AUD))}})
        q = out["passes"][-1]; print("pass", p, "player %.1f / %.1f, audience %.1f / %.1f" % (q["player"]["median"], q["player"]["p95"], q["audience"]["median"], q["audience"]["p95"]), flush=True)
    out["board"] = steps(m + BOARD)
    json.dump(out, open(os.path.join(HERE, "tone22.json"), "w"), indent=1)
if __name__ == "__main__": main(sys.argv[1])
