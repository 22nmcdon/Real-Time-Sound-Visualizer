"""Round 4's renders of the built instrument: the four sounds on round 2's phrase (a chord held 20 s, a
change, 10 s more), at a String and a Pace, through render_law (build4.py: the core, its law's constants
from the environment, nothing there the core to the bit), and round 3's three measures while the first
chord is held. Realisations are the phrase started a few milliseconds later (`nudge`), since the knobs
are on a step of one and a ten-thousandth cannot be given; the closed loop takes another path from each."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("", "..", "../round2", "../round3"): sys.path.insert(0, os.path.join(HERE, d))
import common as C, long as LG, long3 as L3, build4

SOUNDS = ["crossed", "pad", "fifths", "saw"]
NUDGES = [0, 0.007, 0.013]
C.RENDER["law"] = build4.build()["render_law"]

def script(sound, string=None, pace=None, nudge=0.0, every=True, over=None):
    a, b = LG.CHORDS.get(sound, LG.CHORDS["default"])
    ev = [(LG.ON1 + nudge, LG.OFF1 + nudge, n, 85) for n in a] + [(LG.ON2 + nudge, LG.OFF2 + nudge, n, 85) for n in b]
    setup = dict(C.SOUND[sound][1])
    if string is not None: setup["scanString"] = string
    if pace is not None: setup["scanPace"] = pace
    setup.update(over or {})
    L = [["make", C.FS, C.code_of(setup)], ["record", "prelimit", None]]
    if every: L.append(["every", 1 / LG.FPS, "table"])
    msgs = [(t0, 1, (0x90, n, v)) for t0, t1, n, v in ev] + [(t1, 0, (0x80, n, 0)) for t0, t1, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", LG.END + nudge], ["record", "prelimit"]]
    return L

def run(sound, string=None, pace=None, nudge=0.0, law=None, over=None):
    y, out = C.readings(script(sound, string, pace, nudge, over=over), "law", law)
    H = {l: LG.levels(out, l) for l in "AB"}
    k = int(round(nudge * LG.FPS))
    return y, {l: h[k:] for l, h in H.items() if len(h) and h.any()}

def measure(sound, string=None, pace=None, nudge=0.0, law=None, over=None, hold=None):
    _, H = run(sound, string, pace, nudge, law, over)
    return L3.merged([L3.measures(h, *(hold or L3.HOLD1)) for h in H.values()])

def mean(ms):
    p = lambda k: np.mean([10 ** (m[k] / 10) for m in ms])
    sw, tr = p("swell"), p("tremolo")
    return {"motion": round(L3.db(sw + tr), 1), "swell": round(L3.db(sw), 1), "tremolo": round(L3.db(tr), 1),
            "share": round(100 * sw / (sw + tr)), "acf": round(float(np.mean([m["acf"] for m in ms])), 2)}

def avg(sound, string=None, pace=None, law=None, over=None):
    return mean([measure(sound, string, pace, d, law, over) for d in NUDGES])
