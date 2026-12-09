"""Round 22's clips and measures (9 Dec): the knock and thump on their own, by key; four candidate fixes as ear tests; a blind test.

    python3 web/docs/listening/lead-over-bed/piano22/tone22.py "r22+-tone=t16"   # (c)'s treble voicing, no -15 dB floor: tables/tone_t22.txt
    python3 web/docs/listening/lead-over-bed/piano22/voice22.py MODEL NAME       # the candidates' loudness voicings (a22, c22, d22)
    python3 web/docs/listening/lead-over-bed/piano22/study22.py                  # results22.json and audio/
    python3 web/docs/listening/lead-over-bed/piano22/page22.py                   # index.html
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano21", "piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common22 as C22
import study7 as S7
FS = C22.FS; C = C22.C; RES = os.path.join(HERE, "results22.json"); AUD = "+mic=audR"; BASE = "r22"
VERS = [("base", BASE, "As it is (the base)"), ("a", BASE + "+thumpsm22+vt=a22", "a. The thump's level a smooth function of key (not its neighbours' trims)"),
        ("b", BASE + "+thumpsm22+thumpdb22=-6+kk=2.41+vt=a22", "b. As a, the knock and thump 6 dB lower"),
        ("c", BASE + "+tone=t22+vt=c22", "c. The treble voicing re-fitted without its -15 dB floor"), ("d", BASE + "+tone=t22+thumpsm22+vt=d22", "d. a and c together")]
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
FIX = [("mid", fig(60), 3.0, "The mid figure as written: listen to C5, the last note (down at 1.08 s)"), ("top", fig(72), 3.0, "The top figure as written: listen to C5, the first note (down at 0.00 s)"),
       ("run", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 73, 74))], 2.6, "A4, B4, C5, C#5, D5: listen to C5 (down at 0.80 s) and C#5 (1.20 s)"),
       ("ctl", fig(74), 3.0, "The control, the top figure up a tone: listen to D5, the first note (down at 0.00 s)")]
STRIP = "+feltk=0.5+-duplex+-room=studio14+-rm14+trimnb16+-tone=t16+noknock16+nolow16+dry=-200+nohalo+-lowmean"
def lev(s, a, b): seg = s[int(a * FS):int(b * FS)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)
def _kt(a):
    m, k, v, pt = a; mic = AUD if pt == "au" else ""
    full = C22.any_piano(m + mic, [(0.1, 1.0, k, v)], 1.3).mean(1); off = C22.any_piano(m + mic + "+noknock16+nolow16", [(0.1, 1.0, k, v)], 1.3).mean(1)
    nk = C22.any_piano(m + mic + "+nolow16", [(0.1, 1.0, k, v)], 1.3).mean(1)
    return m, k, v, pt, [lev(full - off, 0.1, 0.2), lev(nk - off, 0.1, 0.2), lev(off, 0.1, 0.2)]
def _st(a):
    k, pt = a; x = C22.any_piano(BASE + STRIP + (AUD if pt == "au" else ""), [(0.1, 1.0, k, 70)], 1.3).mean(1); return k, pt, [lev(x, 0.1, 0.11), lev(x, 0.3, 0.5)]
def _r(a): m, n, s = a; C22.any_piano(m, n, s); return 0
def over(L): return [L[i] - float(np.median([L[j] for j in range(max(0, i - 3), min(len(L), i + 4)) if j != i])) for i in range(len(L))]
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C22.build(); S7.C7.AUDIO = C22.AUDIO
    def put(cid, x, label, what, target=-29):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    KEYS = list(range(60, 85))
    # ---- the knock and thump on their own, by key: the base, its null (every key's knock C5's own), and the candidates ----
    models = [BASE, BASE + "+kkflat22"] + [m for _, m, _ in VERS[1:]]
    with ProcessPoolExecutor(4) as E: rows = list(E.map(_kt, [(m, k, v, pt) for m in models for k in KEYS for v in (45, 70, 100) for pt in ("pl", "au")]))
    d = {(m, k, v, pt): r for m, k, v, pt, r in rows}; kt = {}
    for m in models:
        for v in (45, 70, 100):
            for pt in ("pl", "au"):
                L = [d[(m, k, v, pt)][0] for k in KEYS]; N = [d[(m, k, v, pt)][0] - d[(m, k, v, pt)][2] for k in KEYS]; K = [d[(m, k, v, pt)][1] for k in KEYS]
                kt["%s|%d|%s" % (m, v, pt)] = {"level": L, "over": over(L), "against_note": over(N), "knock_over": over(K), "c5": d[(m, 72, v, pt)]}
    me["kt"] = kt; me["models"] = models; save(); print("isolated", flush=True)
    # ---- the residue with everything stripped: each key's first 10 ms and body, over its neighbours ----
    with ProcessPoolExecutor(4) as E: rows = list(E.map(_st, [(k, pt) for k in KEYS for pt in ("pl", "au")]))
    sd = {(k, pt): r for k, pt, r in rows}
    me["stripped"] = {pt: {"attack": over([sd[(k, pt)][0] for k in KEYS]), "body": over([sd[(k, pt)][1] for k in KEYS])} for pt in ("pl", "au")}; save(); print("stripped", flush=True)
    # ---- the candidates as ear tests ----
    with ProcessPoolExecutor(4) as E: list(E.map(_r, [(m + mic, n, s) for _, m, _ in VERS for _, n, s, _ in FIX for mic in ("", AUD)]))
    for fx, n, s, what in FIX:
        for v, m, name in VERS:
            for pt, mic in (("pl", ""), ("au", AUD)):
                put("cd-%s-%s-%s" % (fx, v, pt), C22.any_piano(m + mic, n, s), name, what + (", at the player" if pt == "pl" else ", at the audience"))
    R["vers"] = VERS; R["fix"] = [(a, c) for a, _, _, c in FIX]; save(); print("candidates", flush=True)
    # ---- the blind test: (c) and (d) change the base across the keyboard; the phrase, not the knock fixture ----
    ph = C.phrase()
    for v, m in (("base", BASE), ("c", VERS[3][1]), ("d", VERS[4][1])):
        for pt, mic in (("pl", ""), ("au", AUD)): put("bl-%s-%s" % (v, pt), C22.any_piano(m + mic, ph), v, "The phrase", -23)
    me["voicings"] = {n: open(os.path.join(C22.TABLES, "vt_%s.txt" % n)).read().count("\n") for n in ("a22", "c22", "d22")}
    tone = {t: {int(l.split()[0]): float(l.split()[1]) for l in open(os.path.join(C22.TABLES, "tone_%s.txt" % t))} for t in ("t16", "t22")}
    vt = {t: {int(l.split()[0]): [float(q) for q in l.split()[1:]] for l in open(os.path.join(C22.TABLES, "vt_%s.txt" % t))} for t in ("n5", "c22")}
    me["tables"] = {str(k): {"t16": tone["t16"].get(k), "t22": tone["t22"].get(k), "n5": vt["n5"][k], "c22": vt["c22"][k]} for k in range(66, 80)}
    save(); print("done", flush=True)
if __name__ == "__main__": main()
