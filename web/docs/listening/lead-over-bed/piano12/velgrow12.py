"""Round 12, a measure for round 13 (the owner's question, not a change): how much the treble grows with touch, stage by stage.

    python3 web/docs/listening/lead-over-bed/piano12/velgrow12.py     # velgrow12.json

BiVib's bench grows 19 dB above 2 kHz from velocity 45 to 100 at C4 and the model about 7. The share above 2 kHz in a note's first
300 ms (the brightness check's measure) at C3, C4 and C5, at velocities 45 and 100 (0.81 and 3.45 m/s on the model's map), read at
each stage of the sound: the hammer's force on the string (the renderer's probe, its first 80 ms), the strings at the bridge (the
direct path alone, its 500 Hz high pass off), the board's own output, and at the player with change 1. The stage where the growth
goes is where round 13 would look.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12, common11 as C11, lidrec11 as LR
FS = C12.FS
KEYS = (("C3", 48), ("C4", 60), ("C5", 72))

def force_share(F):
    n = len(F); X = np.abs(np.fft.rfft(F, 8 * n)) ** 2; f = np.fft.rfftfreq(8 * n, 1 / FS); return 10 * math.log10(X[f > 2000].sum() / X.sum())

# ---- the null: a force pulse of half a millisecond is brighter than one of three ----
_p = lambda w: np.concatenate([np.sin(np.pi * np.arange(int(w * FS)) / (w * FS)), np.zeros(FS // 10)])
assert force_share(_p(0.0005)) > force_share(_p(0.003)) + 10

def main():
    out = {"speeds_m_s": [0.81, 3.45]}
    out["hammer_force"] = {k: [force_share(C11.probe("r11+hr=bs1+vt=zero", n, v)["force"]) for v in (45, 100)] for k, n in KEYS}
    for lab, m in (("strings", "r12+-dhp+solo=dry+vt=zero"), ("board", "r12+-mic=playerR+-lid=open+solo=board+vt=zero"),
                   ("player_base", "r12+vt=b12"), ("player_change1", "r12+hb=1200+occ+vt=h1")):
        out[lab] = {k: [LR.bright(C12.any_piano(m, [(0.0, 1.5, n, v)], 1.5), FS)[0] for v in (45, 100)] for k, n in KEYS}
    d = json.load(open(os.path.join(LOB, "piano11", "lidrec11.json")))
    out["bivib_open"] = {k: [d["bright"]["open %s 45_55" % k][0], d["bright"]["open %s 100_110" % k][0]] for k, _ in KEYS}
    json.dump(out, open(os.path.join(HERE, "velgrow12.json"), "w"), indent=1)
    for st, v in out.items():
        if st != "speeds_m_s": print(st, {k: round(x[1] - x[0], 1) for k, x in v.items()})

if __name__ == "__main__":
    main()
