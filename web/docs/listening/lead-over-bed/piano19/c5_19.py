"""Round 19's 4: does C5's onset belong to the key or to the figure?

    python3 web/docs/listening/lead-over-bed/piano19/c5_19.py     # into results19.json ("c5") and audio/

The mid and top figures transposed down and up a semitone and a whole tone, so another key takes C5's place and C5 takes another's; C5 in
other contexts (alone after silence, in two chords, in a scale A4 to E5 at even spacing and the same scale a tone higher). The figures'
velocities and spacing are already even (every note at one velocity, 0.36 s apart): said, not re-rendered. For every note of every clip,
its onset: the level of its first 10, 30 and 60 ms (the sum's, from its key-down) less the level in the 20 ms before, and the same less
the median of the clip's other notes - so a step that follows the key and one that follows the position read differently.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common19 as C19
import study7 as S7
FS = C19.FS; RES = os.path.join(HERE, "results19.json"); AUD = "+mic=audR"; BEST = "r19"
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
CLIPS = []
for t in (-2, -1, 0, 1, 2):
    CLIPS.append(("mid%+d" % t, fig(60 + t), 3.0, "The mid figure %s" % ("as written" if t == 0 else "moved %+d semitone%s" % (t, "s" if abs(t) > 1 else ""))))
    CLIPS.append(("top%+d" % t, fig(72 + t), 3.0, "The top figure %s" % ("as written" if t == 0 else "moved %+d semitone%s" % (t, "s" if abs(t) > 1 else ""))))
CLIPS += [("alone", [(1.0, 1.5, 72, 70)], 3.0, "C5 alone after a second's silence"),
          ("chord", [(0.3, 1.5, k, 70) for k in (60, 64, 67, 72)], 2.5, "C4, E4, G4, C5 struck together"),
          ("chord2", [(0.3, 1.5, k, 70) for k in (65, 69, 72, 77)], 2.5, "F4, A4, C5, F5 struck together"),
          ("scale", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 74, 76))], 2.6, "A4, B4, C5, D5, E5, evenly"),
          ("scale2", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((67, 69, 71, 72, 74))], 2.6, "G4, A4, B4, C5, D5, evenly (C5 a place later)")]
def lev(s, a, b): seg = s[max(0, int(a * FS)):int(b * FS)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)
def onsets(x, notes):
    s = x.mean(1); out = []
    for a, _, k, _ in notes:
        pre = lev(s, a - 0.02, a) if a > 0.03 else -200.0
        out.append({"key": k, "at": a, **{"d%d" % w: lev(s, a, a + w / 1000) - pre for w in (10, 30, 60)}, **{"l%d" % w: lev(s, a, a + w / 1000) for w in (10, 30, 60)}})
    return out
def listen(notes):
    ks = [k for _, _, k, _ in notes]
    if 72 in ks: return "Listen to C5, the %s note (key down at %.2f s)." % (["first", "second", "third", "fourth", "fifth"][ks.index(72)], notes[ks.index(72)][0])
    return "No C5 here: listen to %s, the note in C5's place." % nm(ks[-1] if notes[0][2] < 72 else ks[0])
def keys(notes): return "; ".join("%s down %.2f s, up %.2f s" % (nm(k), a, a + b) for a, b, k, _ in notes)
def _r(a): m, n, s = a; C19.any_piano(m, n, s); return 0
def one(a):
    k, v, mic = a; x = C19.any_piano(BEST + mic, [(0.1, 1.5, k, v)], 1.7).mean(1)
    return k, v, mic, [lev(x, 0.1, 0.1 + w / 1000) for w in (10, 30, 60)]
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    C19.build(); S7.C7.AUDIO = C19.AUDIO
    with ProcessPoolExecutor(4) as E: list(E.map(_r, [(BEST + mic, n, s) for _, n, s, _ in CLIPS for mic in ("", AUD)]))
    c5 = {}
    for cid, n, s, what in CLIPS:
        for pt, mic in (("pl", ""), ("au", AUD)):
            x = C19.any_piano(BEST + mic, n, s); key = "c5-%s-%s" % (cid, pt)
            if key not in clips or not os.path.exists(os.path.join(HERE, clips[key]["audio"])): clips[key] = S7.clip(key, S7.safe(x, -29), what + (", at the player" if pt == "pl" else ", at the audience"), "note", what=what)
            c5["%s %s" % (cid, pt)] = onsets(x, n)
        c5["listen " + cid] = listen(n); c5["keys " + cid] = keys(n)
    # single notes, C4 to C6, the first 10, 30 and 60 ms at three velocities and both points (round 18's measure carried wider)
    with ProcessPoolExecutor(4) as E: rows = list(E.map(one, [(k, v, mic) for k in range(60, 85) for v in (45, 70, 100) for mic in ("", AUD)]))
    c5["single"] = {"%d %d %s" % (k, v, "pl" if mic == "" else "au"): l for k, v, mic, l in rows}
    me["c5"] = c5; json.dump(R, open(RES, "w"), indent=1, default=float); print("done", flush=True)
if __name__ == "__main__": main()
