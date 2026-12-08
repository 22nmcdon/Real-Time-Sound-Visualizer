"""Round 12, measured for the owner (measure only; nothing changed): does the rebuilt lid reproduce the recordings' early decay, and
how far apart are its states in level before the clips were matched?

    python3 web/docs/listening/lead-over-bed/piano12/lidedt12.py /path/to/BiVib/wav     # lidedt12.json

- The early decay time (round 11's lidrec11.edt: Schroeder, 0 to -10 dB, times six), broadband and by octave, of C2, C4 and C6 at
  velocity 100 at the best for each lid state, at the bench (the player) and at the audience, beside BiVib's at the bench.
- Level before matching: each state against open, (i) the phrase's loudness (LUFS) at the player and the audience, and (ii) on
  BiVib's own terms - the C keys C1 to C7 at velocities 45 and 100, each note's first 2 s, unweighted power over both ears, the
  mean in dB - for BiVib at the bench and the model at the bench and the audience. BiVib is read only to measure (round 11's rules).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12, lidrec11 as LR
FS = C12.FS; C = C12.C
BEST = "r12+hb=1200+occ+lid12=open+kk=%.2f+vt=h3" % json.load(open(os.path.join(HERE, "kkcal12.json")))["kk_db"]
STATES = ("open", "half", "closed", "removed")
POINTS = (("bench", ""), ("audience", "+mic=audR"))
KEYS = (("C1", 24), ("C2", 36), ("C3", 48), ("C4", 60), ("C5", 72), ("C6", 84), ("C7", 96))

def power_db(x, fs, t=2.0):
    i = LR.onset(x, fs); seg = x[i:i + int(t * fs)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)

# ---- the null: a copy at half amplitude reads 6 dB down ----
_x = np.stack([np.sin(2 * np.pi * 440 * np.arange(FS) / FS)] * 2, 1)
assert abs(power_db(_x, FS) - power_db(0.5 * _x, FS) - 6.02) < 0.01

def main():
    root = sys.argv[1]; out = {"edt": {}, "lufs_phrase": {}, "level_notes": {}}
    for pt, mic in POINTS:
        for lid in STATES:
            m = BEST.replace("+lid12=open", "+lid12=" + lid) + mic
            for key, n in (("C2", 36), ("C4", 60), ("C6", 84)):
                x = C12.any_piano(m, [(0.0, 6.0, n, 100)], 6.0)
                out["edt"]["%s %s %s" % (pt, lid, key)] = {"all": LR.edt(x, FS), **{str(b): LR.edt(x, FS, b) for b in (125, 250, 500, 1000, 2000, 4000)}}
            out["lufs_phrase"]["%s %s" % (pt, lid)] = C.lufs(C12.any_piano(m, C.phrase()))
            out["level_notes"]["%s %s" % (pt, lid)] = float(np.mean([power_db(C12.any_piano(m, [(0.0, 2.5, n, v)], 2.5), FS) for _, n in KEYS for v in (45, 100)]))
            print(pt, lid, out["edt"]["%s %s C4" % (pt, lid)]["all"], round(out["lufs_phrase"]["%s %s" % (pt, lid)], 2), round(out["level_notes"]["%s %s" % (pt, lid)], 2), flush=True)
    bv = {}
    for lid in ("open", "closed", "removed"):
        lv = []
        for key, _ in KEYS:
            for vel in ("45_55", "100_110"):
                x, fs = LR.read(os.path.join(root, "Grand", "binaural samples", "grand-" + lid, "%s_%s.wav" % (key, vel))); lv.append(power_db(x, fs))
        bv[lid] = float(np.mean(lv))
    out["bivib_level_notes"] = bv
    rec = json.load(open(os.path.join(LOB, "piano11", "lidrec11.json")))["edt"]
    out["bivib_edt"] = {"%s %s" % (lid, key): rec["%s %s 100_110" % (lid, key)] for lid in ("open", "closed", "removed") for key in ("C2", "C4", "C6")}
    json.dump(out, open(os.path.join(HERE, "lidedt12.json"), "w"), indent=1)
    print("bivib levels", {k: round(v - bv["open"], 2) for k, v in bv.items()})

if __name__ == "__main__":
    main()
