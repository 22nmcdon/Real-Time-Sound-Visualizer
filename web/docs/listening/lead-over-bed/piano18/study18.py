"""Round 18's clips and measures (9 Dec): the squeak looked for by ear and by measure before anything is fixed, and the brightness
control's dark end lowered.

    python3 web/docs/listening/lead-over-bed/piano18/study18.py     # results18.json, saved after each stage
    python3 web/docs/listening/lead-over-bed/piano18/page18.py      # index.html

The base is round 17's best ("r18"). 1, the measure (release18.py): what each release adds between the sounding partials, on rounds
14 to 17 and with one part taken out at a time. 2, the ablation clips: the four chords at the audience, no pedal and pedalled, C5 alone
and the mid figure at mf, each with one thing taken out. 3, a fix only where the measure and an ablation agree. 4, the brightness.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common18 as C18
import release18 as RL
import study16 as S16
import study10 as S10
import study7 as S7
import study8 as S8
import measures4 as M4
import fit10 as F
F.C10 = C18; S10.C10 = C18; S10.H.C10 = C18
C = C18.C; FS = C18.FS
RES = os.path.join(HERE, "results18.json")
AUD = "+mic=audR"
BASE = "r18"; FIX = "+qsm18=0.003+nobounce18"; BEST = BASE + FIX
ROUNDS = {"r14": "r15+vt=b15", "r15": C18.C16.R15BEST, "r16": C18.R16BEST, "r17": BASE}
ABL = [("as", "", "As it is (round 17's best)"), ("nobounce", "+nobounce18", "No damper bounce"), ("nodamper", "+nodamper18", "No damper at all (every note rings on)"),
       ("nobank", "+-bank15=2", "No sympathetic bank"), ("noduplex", "+-duplex", "No duplex lengths"), ("roomfull", "+rmdec=1", "The room's tail at the full rate"),
       ("noroom", "+-room=studio14+-rm14", "No room"), ("notilt", "+atilt=-10", "The audience's +12 dB over 3 kHz off (the player's tilt)"), ("noknock", "+noknock16", "No knock (the keybed)"),
       ("bankfull", "+bankfull18", "The sympathetic bank at the full rate"), ("novoices", "+voices=1000", "No voice limit"), ("qsm", "+qsm18=0.003", "The damper's contact smoothed over 3 ms (the measure's candidate)")]
B0, W0 = 6.235, 7.475   # round 16's shelves, the default
POS = [(0.16, -12), (0.16, -6), (0.4, 0), (1.0, 0), (1.5874, 2), (2.5198, 2), (4.0, 2)]
def at(p, m=None):
    K, sh = POS[p]; return (m or BEST) + ("+feltk=%g" % K if K != 1 else "") + ("+bright=%.3f+warm=%.3f" % (B0 + sh, W0) if sh else "")

def _render(a): m, notes, secs, peds = a; C18.any_piano(m, notes, secs, list(peds)); return 0
def prerender(jobs):
    with ProcessPoolExecutor(4) as E: list(E.map(_render, jobs))
def phr(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return [10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())]
def check(name, value, ok, null_value, null_ok, bound):
    assert not null_ok, "the null of %s passed: the check cannot fail" % name
    return {"name": name, "value": value, "pass": bool(ok), "null": null_value, "bound": bound}
def added(r, lo=2800, hi=7000):
    """Per release: the power a release adds between the partials from lo to hi Hz (bands up 3 dB or more), dB re the chord's peak."""
    return [float(10 * np.log10(sum(10 ** (L / 10) for fc, d, L in q["bands"] if lo <= fc <= hi and d > 3) + 1e-30)) for q in r]
def figure(root, v): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    C18.build(); S7.C7.AUDIO = C18.AUDIO
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    n, s = RL.chords(); hn, hs = RL.held(); cn, cs, cped = S16.chords_short()
    # ---- 1. the measure: rounds 14 to 17, and round 17's best with one part out ----
    prerender([(m + AUD, n, s, ()) for m in ROUNDS.values()] + [(m + AUD, hn, hs, ()) for m in ROUNDS.values()]
              + [(BASE + ex + AUD, n, s, ()) for _, ex, _ in ABL] + [(BASE + ex + AUD, hn, hs, ()) for _, ex, _ in ABL] + [(BEST + AUD, n, s, ()), (BEST + AUD, hn, hs, ())])
    me["rounds"] = {}
    for lab, m in ROUNDS.items():
        r = RL.release_adds(C18.any_piano(m + AUD, n, s), C18.any_piano(m + AUD, hn, hs)); me["rounds"][lab] = {"added": added(r), "releases": r}
    me["ablations"] = {}
    for lab, ex, _ in ABL + [("fix", FIX, "")]:
        r = RL.release_adds(C18.any_piano(BASE + ex + AUD, n, s), C18.any_piano(BASE + ex + AUD, hn, hs)); me["ablations"][lab] = {"added": added(r), "peaks2": r[1]["peaks"]}
    save(); print("measure", flush=True)
    # ---- 2. the ablation clips: four fixtures at the audience, one thing out at a time ----
    c5 = ([(0.1, 0.6, 72, 70)], 1.6); mid = (figure(60, 70), 3.0)
    FX = [("ch", "The four chords, no pedal", cn, cs, ()), ("chp", "The four chords, pedalled", cn, cs, tuple(cped)), ("c5", "C5 alone at mf, let go at 0.7 s", c5[0], c5[1], ()), ("mid", "The mid figure at mf", mid[0], mid[1], ())]
    prerender([(BASE + ex + AUD, nn, ss, pp) for _, ex, _ in ABL for _, _, nn, ss, pp in FX])
    for fx, what, nn, ss, pp in FX:
        for lab, ex, name in ABL:
            put("ab-%s-%s" % (fx, lab), C18.any_piano(BASE + ex + AUD, nn, ss, list(pp)), name, "alone", what + ", at the audience", -23)
    save(); print("ablations", flush=True)
    # the pedalled chords and the mid figure measured against the same render with no damper falling (what a landing adds)
    pd = {}
    for fx, nn, ss, pp, starts in (("chp", cn, cs, list(cped), [1.2, 2.4, 3.6, 5.6]), ("mid", mid[0], mid[1], [], [2.4]), ("c5", c5[0], c5[1], [], [0.7])):
        for lab, m in (("r17", BASE), ("fix", BEST)):
            x = C18.any_piano(m + AUD, nn, ss, pp); h = C18.any_piano(m + "+nodamper18" + AUD, nn, ss, pp)
            pd["%s %s" % (fx, lab)] = added(RL.release_adds(x, h, starts=starts, keys=sorted({k for _, _, k, _ in nn})))
    me["landing"] = pd; save(); print("landing", flush=True)
    # ---- 3. the fix: only where the measure and an ablation agree (see the page); its check, its null round 17's best ----
    ck = me.setdefault("checks", []); ck.clear()
    a = me["ablations"]; worst = max(a["fix"]["added"]); null = max(a["as"]["added"])
    ck.append(check("The four chords at the audience, no pedal: what each release adds between the partials, 2.8 to 7 kHz, the loudest of four, dB re the chord's peak",
                    worst, worst <= -70, null, null <= -70, "-70 dB (round 14's dampers added nothing measurable)"))
    # (pedalled, each landing comes with the next chord's strike, whose onset fills the window in both renders: the measure sees nothing
    # on round 17's best either, so it cannot be a check - its numbers are reported, not held)
    w5 = max(pd["c5 fix"]); n5 = max(pd["c5 r17"])
    ck.append(check("C5 alone at mf, at the audience: what its release adds between its partials against the same with no damper, 2.8 to 7 kHz, dB re its loudest frame",
                    w5, w5 <= -70, n5, n5 <= -70, "-70 dB"))
    save()
    R["rungs"] = [("b18", BASE, "Base: round 17's best"), ("n1", BEST, "+ 1, the damper's contact smoothed and its bounce taken out: the best")]
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ns, secs = S10.middle_run(70)
    prerender([(m + mic, nn, ss, ()) for _, m, _ in R["rungs"] for mic in ("", AUD) for nn, ss in ((ph, C.PHRASE_S), (ns, secs), (lo, lo_s), (tp, tp_s))])
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, m, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C18.any_piano(m + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C18.any_piano(m + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C18.any_piano(m + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C18.any_piano(m + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
        for fx, what, nn, ss, pp in FX:
            put("fx-%s-%s" % (fx, pt), C18.any_piano(BEST + mic, nn, ss, list(pp)), "Round 18's best", "alone", what, -23)
    # part-pedalling's three stages kept? (round 15's measure, G2 and G3, struck ff, let go at 0.4 s)
    ppd = {}
    for lab, m in (("r17", BASE), ("fix", BEST)):
        for k in (43, 55):
            for p in (0.0, 0.35, 1.0):
                x = C18.piano18(m + "+-room=studio14+-rm14", [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, p)]).sum(1); fr = int(0.02 * FS)
                e = np.array([10 * math.log10(np.mean(x[i:i + fr] ** 2) + 1e-30) for i in range(0, len(x) - fr, fr)]); r0 = 20
                ppd["%s %d %.2f" % (lab, k, p)] = {"fall_first": float((e[r0 + 15] - e[r0]) / 0.3), "tail_at_1.4": float(e[r0 + 50] - e[r0])}
    me["partpedal"] = ppd; save(); print("fix", flush=True)
    # ---- 4. the brightness: seven positions, the phrase at both points, the figure at pp, mf and ff ----
    prerender([(at(p) + mic, ph, C.PHRASE_S, ()) for p in range(7) for mic in ("", AUD)] + [(at(p) + mic, figure(60, v), 3.0, ()) for p in range(7) for mic in ("", AUD) for v in (45, 70, 100)])
    ctl = []
    for p in range(7):
        row = {"K": POS[p][0], "shelf": POS[p][1]}
        for pt, mic in (("player", ""), ("audience", AUD)):
            x = C18.any_piano(at(p) + mic, ph); row[pt] = {"phrase": phr(x), "lufs": C.lufs(x), "figure": {str(v): phr(C18.any_piano(at(p) + mic, figure(60, v), 3.0)) for v in (45, 70, 100)}}
            put("br-%d-%s" % (p, pt), x, "Position %d" % (p + 1), "alone", "The phrase", -23)
            for dyn, v, tgt in (("pp", 45, -35), ("mf", 70, -29), ("ff", 100, -23)):
                put("bf-%d-%s-%s" % (p, pt, dyn), C18.any_piano(at(p) + mic, figure(60, v), 3.0), "Position %d, %s" % (p + 1, dyn), "note", "C4, E4, G4, C5 at %d" % v, tgt)
        ctl.append(row)
    me["control"] = ctl
    mono = {}
    for pt in ("player", "audience"):
        for v in ("45", "70", "100"):
            row = [c[pt]["figure"][v][0] for c in ctl]; mono["%s %s" % (pt, v)] = {"row": row, "monotone": bool(all(b > a for a, b in zip(row, row[1:])))}
        row = [c[pt]["phrase"][0] for c in ctl]; mono["%s phrase" % pt] = {"row": row, "monotone": bool(all(b > a for a, b in zip(row, row[1:])))}
    me["control_monotone"] = mono; save(); print("control", flush=True)
    # ---- checks by rung and costs ----
    me["clicks"] = {m: {"phrase": S7.clicks_of(C18.any_piano(m, ph), ph), "chords": S7.clicks_of(C18.any_piano(m, cn, cs), cn), "chords pedalled": S7.clicks_of(C18.any_piano(m, cn, cs, cped), cn)} for _, m, _ in R["rungs"]}
    me["stereo"] = {m: {pt: M4.mono_loss(C18.any_piano(m + mic, ph)) for pt, mic in (("player", ""), ("audience", AUD))} for _, m, _ in R["rungs"]}
    held = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]; base = C18.cost(BASE, held, 10)
    rel = [(0.25 * i, 0.15, 60 + (i * 5) % 28, 80) for i in range(40)]
    me["cost"] = {"base": base, "n1": C18.cost(BEST, held, 10) - base, "releases": C18.cost(BEST, rel, 10) - C18.cost(BASE, rel, 10)}
    passage = [(0.05 * i, 1.2, 28 + (i * 5) % 64, 55 + (i * 11) % 50) for i in range(200)]
    me["cost_pedal"] = {nm: {str(v): C18.cost(m + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)} for nm, m in (("r17", BASE), ("r18", BEST))}
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
