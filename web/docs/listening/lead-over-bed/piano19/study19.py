"""Round 19's clips and measures (9 Dec): round 18's damper as the base and made cheap, part-pedalling held to Lehtonen 2009, and C5's onset
traced to the key and its attack-to-body balance (c5_19.py has the transpositions).

    python3 web/docs/listening/lead-over-bed/piano19/c5_19.py       # C5: key or figure
    python3 web/docs/listening/lead-over-bed/piano19/study19.py     # the rest: results19.json
    python3 web/docs/listening/lead-over-bed/piano19/page19.py      # index.html

The base ("r19") is round 18's best to the bit, its smoothing's coefficient computed once. The base sound does not change this round.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common19 as C19
import partped19 as PP
import release18 as RL
import study16 as S16
import study7 as S7
FS = C19.FS; C = C19.C; RES = os.path.join(HERE, "results19.json"); AUD = "+mic=audR"; NR = "+-room=studio14+-rm14"
BEST = "r19"; SMOOTH = "r19+-nobounce18"; R17 = "r18"
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
def check(name, value, ok, null_value, null_ok, bound):
    assert not null_ok, "the null of %s passed: the check cannot fail" % name
    return {"name": name, "value": value, "pass": bool(ok), "null": null_value, "bound": bound}
def added(r, lo=2800, hi=7000):
    return [float(10 * np.log10(sum(10 ** (L / 10) for fc, d, L in q["bands"] if lo <= fc <= hi and d > 3) + 1e-30)) for q in r]
def lev(s, a, b): seg = s[int(a * FS):int(b * FS)]; return 10 * math.log10(np.mean(seg ** 2) + 1e-30)
def anyp(m, *a): return (C19.C18.any_piano if m.startswith("r18") else C19.any_piano)(m, *a)
def _pp(a):
    lab, m, k, p = a; return lab, k, p, PP.stages(anyp(m + NR, [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, p)]))
def _ab(a):
    ex, k, pt, v = a; x = C19.any_piano(BEST + ex + (AUD if pt == "au" else ""), [(0.1, 1.5, k, v)], 1.7).mean(1)
    return ex, k, pt, v, [lev(x, 0.1, 0.11), lev(x, 0.3, 0.5)]
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C19.build(); S7.C7.AUDIO = C19.AUDIO
    def put(cid, x, label, what, target=-23):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "alone", what=what)
    ck = me.setdefault("checks", []); ck.clear()
    # ---- the damper: round 18's squeak checks on the base; smoothing alone against smoothing with no bounce ----
    n, s = RL.chords(); hn, hs = RL.held(); cn, cs, cped = S16.chords_short()
    sq = {}
    for lab, m in (("r17", R17), ("smooth", SMOOTH), ("best", BEST)):
        sq[lab] = added(RL.release_adds(anyp(m + AUD, n, s), anyp(m + AUD, hn, hs)))
        c5x = anyp(m + AUD, [(0.1, 0.6, 72, 70)], 1.6); c5h = anyp(m + "+nodamper18" + AUD, [(0.1, 0.6, 72, 70)], 1.6)
        sq[lab + " c5"] = added(RL.release_adds(c5x, c5h, starts=[0.7], keys=[72]))
    me["squeak"] = sq
    ck.append(check("Round 18's: the four chords at the audience, no pedal, what each release adds between the partials, 2.8 to 7 kHz, the loudest, dB re the chord's peak",
                    max(sq["best"]), max(sq["best"]) <= -70, max(sq["r17"]), max(sq["r17"]) <= -70, "-70 (the null: round 17's best)"))
    ck.append(check("Round 18's: C5 alone, what its release adds against no damper, dB re its loudest frame", max(sq["best c5"]), max(sq["best c5"]) <= -70, max(sq["r17 c5"]), max(sq["r17 c5"]) <= -70, "-70"))
    for lab, m, name in (("r17", R17, "Round 17's best (the squeak)"), ("smooth", SMOOTH, "The contact smoothed, the bounce kept (round 18's ablation 12)"), ("best", BEST, "Smoothed and no bounce (round 18's best, the base)")):
        put("dm-ch-%s" % lab, anyp(m + AUD, cn, cs), name, "The four chords at the audience, no pedal")
        put("dm-chp-%s" % lab, anyp(m + AUD, cn, cs, cped), name, "The four chords at the audience, pedalled")
        put("dm-ph-%s" % lab, anyp(m + AUD, C.phrase()), name, "The phrase at the audience")
    save(); print("damper", flush=True)
    # ---- part-pedalling: the three stages, G2 and G3, struck ff, let go at 0.4 s, the pedal at a fixed depth ----
    P = (0.0, 0.2, 0.3, 0.35, 0.4, 0.5, 0.7, 1.0)
    with ProcessPoolExecutor(4) as E: rows = list(E.map(_pp, [(lab, m, k, p) for lab, m in (("r17", R17), ("smooth", SMOOTH), ("best", BEST)) for k in (43, 55) for p in P]))
    pp = {"%s %d %.2f" % (lab, k, p): q for lab, k, p, q in rows}; me["partpedal"] = pp
    nd = {k: PP.stages(C19.any_piano(BEST + "+nodamper18" + NR, [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, 0.2)]))["first"] / PP.stages(C19.any_piano(BEST + "+nodamper18" + NR, [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, 1.0)]))["first"] for k in (43, 55)}
    ratio = {k: pp["best %d 0.20" % k]["first"] / pp["best %d 1.00" % k]["first"] for k in (43, 55)}
    ck.append(check("Part-pedalling's three stages (Lehtonen, Askenfelt and Valimaki 2009): at pedal 0.2, G2's and G3's first 0.3 s fall against full pedal's, the smaller ratio",
                    min(ratio.values()), min(ratio.values()) >= 1.5, min(nd.values()), min(nd.values()) >= 1.5, "1.5 (the null: no damper)"))
    for lab, m in (("r17", R17), ("best", BEST)):
        put("pp-%s" % lab, anyp(m + NR, [(0.0, 0.4, 43, 110)], 3.0, [("pedal", 0.0, 0.35)]), "Round 17's best" if lab == "r17" else "Round 19's base", "G2 struck ff and let go at 0.4 s, the pedal held at 0.35")
    save(); print("partpedal", flush=True)
    # ---- C5: the attack against the body, its trim moved onto its fundamental (the ear test) ----
    with ProcessPoolExecutor(4) as E: rows = list(E.map(_ab, [(ex, k, pt, v) for ex in ("", "+fund19=72,73") for k in (69, 70, 71, 72, 73, 74, 75) for pt in ("pl", "au") for v in (45, 70, 100)]))
    d = {(ex, k, pt, v): r for ex, k, pt, v, r in rows}; ab = {}
    for v in (45, 70, 100):
        for pt in ("pl", "au"):
            nb = [float(np.median([d[("", k, pt, v)][i] for k in (69, 70, 71, 74, 75)])) for i in range(2)]
            for ex in ("", "+fund19=72,73"):
                for k in (72, 73): ab["%s %d %s %d" % (ex or "as", k, pt, v)] = [d[(ex, k, pt, v)][0] - nb[0], d[(ex, k, pt, v)][1] - nb[1]]
    me["c5ab"] = ab
    trims = {int(l.split()[0]): [float(q) for q in l.split()[1:]] for l in open(os.path.join(C19.TABLES, "vt_n5.txt"))}; tone = {int(l.split()[0]): float(l.split()[1]) for l in open(os.path.join(C19.TABLES, "tone_t16.txt"))}
    me["c5tables"] = {str(k): {"trim": trims[k], "tone": tone.get(k)} for k in range(68, 78)}
    for fx, nn, ss, what in (("mid", fig(60), 3.0, "The mid figure at mf (C4, E4, G4, C5): listen to C5, the last note, down at 1.08 s"),
                             ("top", fig(72), 3.0, "The top figure at mf (C5, E5, G5, C6): listen to C5, the first note, down at 0.00 s"),
                             ("scale", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 73, 74))], 2.6, "A4, B4, C5, C#5, D5 at mf: listen to C5 (down at 0.80 s) and C#5 (1.20 s)")):
        for pt, mic in (("pl", ""), ("au", AUD)):
            for lab, ex, name in (("as", "", "As it is"), ("fund", "+fund19=72,73", "C5's and C#5's trim on their fundamentals, their attack at their neighbours'")):
                put("cf-%s-%s-%s" % (fx, lab, pt), C19.any_piano(BEST + ex + mic, nn, ss), name, what + (", at the player" if pt == "pl" else ", at the audience"), -29)
    save(); print("c5", flush=True)
    # ---- costs: the base over round 17's, 16 voices held and a pedalled passage ----
    held = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    me["cost"] = {"r17": C19.C18.cost(R17, held, 10), "r18": C19.C18.cost(C19.R18BEST, held, 10), "r19": C19.cost(BEST, held, 10)}
    passage = [(0.05 * i, 1.2, 28 + (i * 5) % 64, 55 + (i * 11) % 50) for i in range(200)]
    me["cost_pedal"] = {"r17": {str(v): C19.C18.cost(R17 + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)},
                        "r19": {str(v): C19.cost(BEST + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)}}
    me["clicks"] = {"chords": S7.clicks_of(C19.any_piano(BEST, cn, cs), cn), "chords pedalled": S7.clicks_of(C19.any_piano(BEST, cn, cs, cped), cn)}
    save(); print("done", flush=True)
if __name__ == "__main__": main()
