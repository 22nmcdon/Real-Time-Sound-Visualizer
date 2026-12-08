"""Round 14's 2: each key's treble voiced at the player, as a technician voices hammers (tables/tone_<name>.txt, tone14.json).

    python3 web/docs/listening/lead-over-bed/piano14/tone14.py      # tables/tone_t14.txt

Why the neighbours stepped (diag in the README): each key is trimmed to sound as loud as its neighbours (the voicing tables, by its
level, which its lows carry), and the board's low modes are where its fundamental lands - a key on a strong mode is trimmed down by as
much as 10 dB, and its treble with it. Even loudness then leaves uneven tone, which is what a technician evens by hardening a dull
hammer and needling a bright one (the research: makers remove such steps; Conklin's patent; Boutillon and Ege). Here a first-order
high shelf over 1.2 kHz (two first-order, half the gain each: one alone moved the share by a third of its gain) on each key's
voice, its gain fitted, from C2 to C6 (over C6 a key's fundamental nears 2 kHz and the share means little), so the player's share above 2 kHz at velocity 70 follows a
cubic in the key through the shares as they are; capped at 15 dB either way; four passes. Fitted on the model it is for (round 14's
1 and the board heard near the bridge with the keyboard stretched); checked at the board and the audience, where it was not fitted.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano11"))
import common14 as C14
import lidrec11 as LR
FS = C14.FS; KEYS = list(range(36, 85))
MODEL = "r14+vt=g4+hr=lt14+colo+tune14+rm14"

def share(a):
    m, k = a; return LR.bright(C14.piano14(m, [(0.0, 1.5, k, 70)], 1.5), FS)[0]
def write(name, tone):
    with open(os.path.join(C14.TABLES, "tone_%s.txt" % name), "w") as f:
        for k in KEYS: f.write("%d %.3f\n" % (k, tone[k]))
def shares(m, ex=4):
    with ProcessPoolExecutor(ex) as E: return dict(zip(KEYS, E.map(share, [(m, k) for k in KEYS])))

def main(name="t14", passes=4):
    C14.build(); tone = {k: 0.0 for k in KEYS}; out = {"passes": []}
    write(name, tone); s0 = shares(MODEL + "+tone=" + name)
    # the null: a table of noughts plays the model without it to the sample
    a = C14.piano14(MODEL, [(0.0, 1.0, 60, 70)], 1.0); b = C14.piano14(MODEL + "+tone=" + name, [(0.0, 1.0, 60, 70)], 1.0); assert np.array_equal(a, b)
    x = np.array(KEYS, float); y = np.array([s0[k] for k in KEYS]); target = np.polyval(np.polyfit(x, y, 3), x)
    out["target"] = dict(zip(KEYS, target.tolist())); out["before"] = s0; s = s0
    for p in range(passes):
        for i, k in enumerate(KEYS): tone[k] = float(np.clip(tone[k] + 1.0 * (target[i] - s[k]), -15, 15))
        write(name, tone); s = shares(MODEL + "+tone=" + name)
        st = np.abs(np.diff([s[k] for k in KEYS])); out["passes"].append({"tone": dict(tone), "share": s, "median": float(np.median(st)), "p95": float(np.percentile(st, 95))})
        print("pass", p, "median %.1f p95 %.1f" % (out["passes"][-1]["median"], out["passes"][-1]["p95"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "tone14.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
