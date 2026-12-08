"""Round 15's 1: each key's treble voiced again on round 15's model (tables/tone_t15.txt, tone15.json).

    python3 web/docs/listening/lead-over-bed/piano15/tone15.py

Round 14's voicing (tone14.py) evened the keys to a cubic through them on round 14's model. Round 15 fits again from none, after the
knock's thump moved to the neighbours' trims: two first-order shelves over 1.2 kHz, fitted at the player at velocity 70 from C2 to C6
to a cubic through the shares, four passes, -15 to +20 dB. Raising only the dull keys was tried first (the target lifted to the
bright keys' envelope, boosts only): the 95th percentile of neighbouring steps rose from 14 to 15 dB, since the brightest two (C5 and
C#5, whose fundamentals fall in a dip at the player, so that their treble outweighs their lows even without the halo) set the envelope
and only a cut brings them to the line. So the line is the cubic, and the whole keyboard is then raised by one gain (anchor15.py) to
round 13's brightness: after it the keys under the line are raised and few are cut (the page counts them).
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano11"))
import common15 as C15
import lidrec11 as LR
FS = C15.FS; KEYS = list(range(36, 85))
MODEL = "r15+vt=b15+lowmean+rmdec=2+-tone=t14"
def share(a): m, k = a; return LR.bright(C15.piano15(m, [(0.0, 1.5, k, 70)], 1.5), FS)[0]
def write(name, tone):
    with open(os.path.join(C15.TABLES, "tone_%s.txt" % name), "w") as f:
        for k in KEYS: f.write("%d %.3f\n" % (k, tone[k]))
def shares(m):
    with ProcessPoolExecutor(4) as E: return dict(zip(KEYS, E.map(share, [(m, k) for k in KEYS])))
def main(name="t15", passes=4):
    C15.build(); tone = {k: 0.0 for k in KEYS}; write(name, tone); out = {"passes": []}
    # the null: a table of noughts plays the model without it to the sample
    a = C15.piano15(MODEL, [(0.0, 1.0, 60, 70)], 1.0); b = C15.piano15(MODEL + "+tone=" + name, [(0.0, 1.0, 60, 70)], 1.0); assert np.array_equal(a, b)
    s0 = shares(MODEL + "+tone=" + name); x = np.array(KEYS, float); y = np.array([s0[k] for k in KEYS])
    cub = np.polyval(np.polyfit(x, y, 3), x); target = cub
    out["before"] = s0; out["target"] = dict(zip(KEYS, target.tolist())); s = s0
    for p in range(passes):
        for i, k in enumerate(KEYS): tone[k] = float(np.clip(tone[k] + (target[i] - s[k]), -15, 20))
        write(name, tone); s = shares(MODEL + "+tone=" + name); st = np.abs(np.diff([s[k] for k in KEYS]))
        out["passes"].append({"tone": dict(tone), "share": s, "median": float(np.median(st)), "p95": float(np.percentile(st, 95))})
        print("pass", p, "median %.1f p95 %.1f, boosts %.1f to %.1f dB" % (out["passes"][-1]["median"], out["passes"][-1]["p95"], min(tone.values()), max(tone.values())), flush=True)
    json.dump(out, open(os.path.join(HERE, "tone15.json"), "w"), indent=1)
if __name__ == "__main__": main()
