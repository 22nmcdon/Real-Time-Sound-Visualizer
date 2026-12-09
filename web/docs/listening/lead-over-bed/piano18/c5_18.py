"""Round 18's C5: is its sound at the press or the release, and what sets it apart from its neighbours - by measure and by ear.

    python3 web/docs/listening/lead-over-bed/piano18/c5_18.py      # into results18.json (the "c5" measures and clips)

The owner hears C5 stand out in the figures, not alone; round 16's four C5s were each played alone and matched for loudness, so a trim
at the neighbours' could not be heard (the match undid it). Here C5 is changed in the figure and the clip matched as a whole.
1. When: the mid figure as written; the same with C5 held 2 s and a gap before anything follows; C5 alone held 2 s - at mf and ff, both points.
2. The onset: C5 against A4 to E5, the first 10, 30 and 60 ms (level, share over 2 kHz) and the attack against the body 200 ms on.
3. The ablations, C5 alone changed ("only18=72"), in the mid figure, the top figure and A4 to D5: its hammer as its neighbours'; its
   treble voicing at their line; its trim at theirs; its attack's high band cut to their level; no bounce, no damper, the contact
   smoothed (C5's damper); and, for the whole instrument (they are shared), no bank, no duplex, the room's tail at the full rate.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common18 as C18
import study7 as S7
C = C18.C; FS = C18.FS
RES = os.path.join(HERE, "results18.json"); AUD = "+mic=audR"; BASE = "r18"
def fig(root, v): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
def run5(v): return [(0.7 * i, 0.6, k, v) for i, k in enumerate((69, 71, 72, 73, 74))]
def times(notes):
    NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    return "; ".join("%s%d down %.2f s, up %.2f s" % (NM[k % 12], k // 12 - 1, a, a + b) for a, b, k, _ in notes)
def lev(x, a, b): s = x[int(a * FS):int(b * FS)].mean(1); return 10 * math.log10(np.mean(s ** 2) + 1e-30)
def share(x, a, b):
    s = x[int(a * FS):int(b * FS)].mean(1); n = max(len(s), 256); P = np.abs(np.fft.rfft(s * np.hanning(len(s)), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / FS)
    return 10 * math.log10(P[f > 2000].sum() / P.sum() + 1e-30)
def onset(a):
    k, v, mic = a; x = C18.any_piano(BASE + mic, [(0.1, 1.5, k, v)], 1.7); o = 0.1
    return k, v, mic, {"l10": lev(x, o, o + 0.01), "l30": lev(x, o, o + 0.03), "l60": lev(x, o, o + 0.06), "s10": share(x, o, o + 0.01), "s30": share(x, o, o + 0.03),
                       "s60": share(x, o, o + 0.06), "atk_body": lev(x, o, o + 0.06) - lev(x, o + 0.2, o + 0.3)}
def _render(a): m, notes, secs = a; C18.any_piano(m, notes, secs); return 0

def main():
    R = json.load(open(RES)); me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C18.build(); S7.C7.AUDIO = C18.AUDIO
    def put(cid, x, label, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    out = me.setdefault("c5", {})
    # ---- 1. when ----
    tl = {}
    for dyn, v, tgt in (("mf", 70, -29), ("ff", 100, -23)):
        ws = fig(60, v); held = [(a, b, k, vv) for a, b, k, vv in ws[:3]] + [(1.08, 2.0, 72, v)]; alone = [(0.3, 2.0, 72, v)]
        for lab, notes, secs, what in (("as", ws, 3.0, "The mid figure as written"), ("held", held, 4.5, "The mid figure, C5 held 2 s, nothing after"), ("alone", alone, 3.5, "C5 alone, held 2 s")):
            for pt, mic in (("pl", ""), ("au", AUD)):
                cid = "c5t-%s-%s-%s" % (lab, dyn, pt); put(cid, C18.any_piano(BASE + mic, notes, secs), "%s, %s, at the %s" % (what, dyn, "player" if pt == "pl" else "audience"), what, tgt)
            tl["%s %s" % (lab, dyn)] = times(notes)
    out["timeline"] = tl; save(); print("when", flush=True)
    # ---- 2. the onset ----
    with ProcessPoolExecutor(4) as E: rows = list(E.map(onset, [(k, v, mic) for k in range(69, 77) for v in (45, 70, 100) for mic in ("", AUD)]))
    d = {(k, v, mic): r for k, v, mic, r in rows}; on = {}
    for v in (45, 70, 100):
        for mic, pt in (("", "player"), (AUD, "audience")):
            row = {}
            for m in ("l10", "l30", "l60", "s10", "s30", "s60", "atk_body"):
                nb = [d[(k, v, mic)][m] for k in (69, 70, 71, 73, 74, 75)]; row[m] = {"C5": d[(72, v, mic)][m], "over": d[(72, v, mic)][m] - float(np.median(nb)),
                                                                                         "keys": {str(k): d[(k, v, mic)][m] for k in range(69, 77)}}
            on["%s %d" % (pt, v)] = row
    out["onset"] = on; save(); print("onset", flush=True)
    # the attack's high band at its neighbours': the cut is C5's 30 ms share over theirs at mf at the player (dB of a 2 kHz shelf, a first guess)
    cut = -max(0.0, on["player 70"]["s30"]["over"]); out["atk_cut"] = cut
    # ---- 3. the ablations in the figures, C5 alone changed ----
    ABL = [("as", "", "As it is"), ("hamnb", "+only18=72+hamnb18", "C5's hammer as its neighbours'"), ("tonenb", "+only18=72+tonenb18", "C5's treble voicing at its neighbours' line"),
           ("trimnb", "+only18=72+trimnb16", "C5's loudness trim at its neighbours' (in the figure)"), ("atk", "+only18=72+atkhb18=%.1f" % cut if cut < -0.5 else "+only18=72+atkhb18=-6", "C5's attack high band cut to its neighbours' level"),
           ("nobounce", "+only18=72+nobounce18", "C5's damper without its bounce"), ("nodamper", "+only18=72+nodamper18", "No damper on C5 (it rings on)"), ("qsm", "+only18=72+qsm18=0.003", "C5's damper contact smoothed"),
           ("nobank", "+-bank15=2", "No sympathetic bank (all keys)"), ("noduplex", "+-duplex", "No duplex lengths (all keys)"), ("roomfull", "+rmdec=1", "The room's tail at the full rate (all keys)")]
    out["ablations"] = [(a, b, c) for a, b, c in ABL]
    FX = [("mid", fig(60, 70), 3.0, "The mid figure at mf (C4, E4, G4, C5)"), ("top", fig(72, 70), 3.0, "The top figure at mf (C5, E5, G5, C6)"), ("run", run5(70), 4.0, "A4, B4, C5, C#5, D5 at mf")]
    with ProcessPoolExecutor(4) as E: list(E.map(_render, [(BASE + ex + mic, nn, ss) for _, ex, _ in ABL for _, nn, ss, _ in FX for mic in ("", AUD)]))
    for fx, nn, ss, what in FX:
        for lab, ex, name in ABL:
            for pt, mic in (("pl", ""), ("au", AUD)):
                put("c5a-%s-%s-%s" % (fx, lab, pt), C18.any_piano(BASE + ex + mic, nn, ss), name, what + " at the " + ("player" if pt == "pl" else "audience") + "; the clip matched as a whole", -29)
        out["times " + fx] = times(nn)
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
