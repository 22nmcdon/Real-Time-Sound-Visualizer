"""Round 21's clips and measures (9 Dec): the room split at the audience, everything stripped and put back at the player, and the voice's core.

    python3 web/docs/listening/lead-over-bed/piano21/study21.py     # results21.json and audio/
    python3 web/docs/listening/lead-over-bed/piano21/page21.py      # index.html

The base ("r21") is round 20's to the bit. Every clip matched for loudness; the control (the top figure up a tone, D5 first) beside each group.
"""
import json, math, os, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common21 as C21
import study7 as S7
FS = C21.FS; RES = os.path.join(HERE, "results21.json"); AUD = "+mic=audR"; BEST = "r21"
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
CLIPS = [("mid", 60, "The mid figure as written: listen to C5, the last note (down at 1.08 s)"), ("top", 72, "The top figure as written: listen to C5, the first note (down at 0.00 s)"),
         ("ctl", 74, "The control, the top figure up a tone: listen to D5, the first note (down at 0.00 s)")]
ROOM = [("as", "", "As it is"), ("noroom", "+-room=studio14+-rm14", "No room (round 20's 5)"), ("notaps", "+rmnotaps21", "The room's early reflections off (its tail kept)"),
        ("notail", "+rmnotail21", "The room's tail off (its early reflections kept)"), ("noeq", "+rmnoeq21", "The room's shelves and emphasis off"),
        ("half", "+rmscale21=0.5", "The room at half its level"), ("full", "+rmdec=1", "The room's tail at the full rate (no resampling)")]
STRIP = [("feltk=0.5", "the hammer felt half as stiff"), ("-duplex", "no duplex lengths"), ("-room=studio14+-rm14", "no room"), ("trimnb16", "every trim at its neighbours'"),
         ("-tone=t16", "no treble voicing table"), ("noknock16+nolow16", "no keybed knock or thump"), ("dry=-200", "no direct string sound"), ("nohalo", "no undamped treble"), ("-lowmean", "round 15's thump split off")]
def stripped(upto):
    """All nine parts out, then the first `upto` put back."""
    return BEST + "".join("+" + t for t, _ in STRIP[upto:])
LADDER = [("s0", stripped(0), "Everything stripped (all nine at once)")] + [("s%d" % (i + 1), stripped(i + 1), "... and %s put back" % STRIP[i][1].replace("no ", "the ").replace("every trim at its neighbours'", "the per-key trims").replace("the hammer felt half as stiff", "the hammer felt").replace("round 15's thump split off", "round 15's thump split").replace("the direct string sound", "the direct string sound")) for i in range(len(STRIP))]
CORE = [("as", "", "As it is"), ("m07", "+hmass21=0.7", "Every hammer 30 per cent lighter"), ("m14", "+hmass21=1.4", "Every hammer 40 per cent heavier"),
        ("pdn", "+hexp21=-0.4", "The felt's exponent 0.4 lower (a gentler contact)"), ("pup", "+hexp21=0.4", "The felt's exponent 0.4 higher (a harder contact)"),
        ("norad", "+-rad=sg", "No radiation shaping (the board's modes as they are)"), ("ptilt", "+ptilt=0", "The player's -10 dB over 3 kHz off"), ("noocc", "+-occ", "No occlusion at the player")]
def _r(a): m, n, s = a; C21.any_piano(m, n, s); return 0
def lev(s, a, b): seg = s[int(a * FS):int(b * FS)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C21.build(); S7.C7.AUDIO = C21.AUDIO
    def put(cid, x, label, what):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, -29), label, "note", what=what)
    jobs = [(BEST + ex + AUD, fig(r), 3.0) for _, ex, _ in ROOM for _, r, _ in CLIPS] + [(m, fig(r), 3.0) for _, m, _ in LADDER for _, r, _ in CLIPS] + [(BEST + ex, fig(r), 3.0) for _, ex, _ in CORE for _, r, _ in CLIPS]
    with ProcessPoolExecutor(4) as E: list(E.map(_r, jobs))
    for cid, r, what in CLIPS:
        for p, ex, name in ROOM: put("rm-%s-%s" % (cid, p), C21.any_piano(BEST + ex + AUD, fig(r), 3.0), name, what + ", at the audience")
        for p, m, name in LADDER: put("ld-%s-%s" % (cid, p), C21.any_piano(m, fig(r), 3.0), name, what + ", at the player")
        for p, ex, name in CORE: put("co-%s-%s" % (cid, p), C21.any_piano(BEST + ex, fig(r), 3.0), name, what + ", at the player")
    R["room"] = ROOM; R["ladder"] = [(a, c) for a, _, c in LADDER]; R["core"] = CORE; R["clipset"] = CLIPS; save(); print("clips", flush=True)
    # ---- what the room is at the audience, and what it adds at each named note ----
    out = os.path.join(C21.BUILD, "rir.f32"); subprocess.run([C21.build(), "roomir", C21.full(BEST + AUD), str(FS), "0.6", out], check=True, env=C21.env())
    ir = np.fromfile(out, dtype=np.float32).astype(float).reshape(-1, 2).mean(1); e = ir ** 2; d0 = e[:48].sum()
    win = {"%d-%d ms" % (1000 * a, 1000 * b): 10 * math.log10(e[int(a * FS):int(b * FS)].sum() / d0 + 1e-30) for a, b in ((0.001, 0.005), (0.005, 0.01), (0.01, 0.02), (0.02, 0.05), (0.05, 0.1))}
    arr = [round(1000 * i / FS, 1) for i in range(48, int(0.05 * FS)) if abs(ir[i]) > 0.25 * abs(ir[:48]).max() and abs(ir[i]) == abs(ir[i - 5:i + 6]).max()]
    named = [("mid C5", 60, 3, "knock"), ("mid-1 B4", 59, 3, "knock"), ("mid+1 C#5", 61, 3, "weaker"), ("mid+2 D5", 62, 3, "none"), ("top C5", 72, 0, "knock"),
             ("top+1 C#5", 73, 0, "knock"), ("top-1 B4", 71, 0, "weaker"), ("top+2 D5", 74, 0, "none")]
    adds = []
    for lab, root, j, ear in named:
        n = fig(root); on = C21.any_piano(BEST + AUD, n, 3.0).mean(1); off = C21.any_piano(BEST + AUD + "+-room=studio14+-rm14", n, 3.0).mean(1); rm = on - off; a = n[j][0]
        adds.append({"note": lab, "ear": ear, "room 5-50 ms over the dry 0-50": lev(rm, a + 0.005, a + 0.05) - lev(off, a, a + 0.05), "room 0-5 ms over the dry 0-50": lev(rm, a, a + 0.005) - lev(off, a, a + 0.05),
                     "on over off, first 30 ms": lev(on, a, a + 0.03) - lev(off, a, a + 0.03)})
    me["room"] = {"windows": win, "arrivals": arr, "adds": adds}; save(); print("done", flush=True)
if __name__ == "__main__": main()
