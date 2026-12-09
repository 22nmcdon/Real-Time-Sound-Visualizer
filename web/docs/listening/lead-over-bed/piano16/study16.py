"""Round 16's clips and measures (9 Dec): the dampers without their added noises, the pedal made audible, the knock measured, the
neighbouring steps won back, and the brightness as a control.

    python3 web/docs/listening/lead-over-bed/piano16/voice16.py MODEL NAME   # a loudness voicing (chain16.py runs the ladder's)
    python3 web/docs/listening/lead-over-bed/piano16/tone16.py MODEL         # each key's treble voiced on round 16's model: tables/tone_t16.txt
    python3 web/docs/listening/lead-over-bed/piano16/chain16.py              # rung 4's voicing, the brightness anchored, rung 5's voicing
    python3 web/docs/listening/lead-over-bed/piano16/knock16.py MODEL...     # the knock as the ear hears it (also run from here)
    python3 web/docs/listening/lead-over-bed/piano16/study16.py              # clips and measures: results16.json, saved after each stage
    python3 web/docs/listening/lead-over-bed/piano16/page16.py               # index.html

The base is round 15's best ("r16"). The ladder, each rung voiced for loudness at the player on its own model as round 15's were (a rung
that leaves every damped note's loudness where it was keeps the voicing before it, and says so): 1 the dampers' landing burst and rub
buzz taken out; 2 the pedal made audible - the duplex lengths 30 dB down and the sympathetic bank's strings in pairs; 3 the knock
measured (and not changed: the measure did not agree with the owner's ear on C5); 4 each key's treble voiced again on this model; 5 the
brightness a control, its default round 14's. Every check is held to a known-wrong input first (measures16.py's nulls, and the pedal's
checks below fed the unpedalled render).
"""
import json, math, os, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common16 as C16
import measures16 as MS
import knock16 as K16
import voice16 as V16
import anchor16 as AN
import tone16 as T16
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import study11b as S11B
import study11c as S11C
import study13 as S13
import lidrec11 as LR
import measures4 as M4
F.C10 = C16; S10.C10 = C16; S10.H.C10 = C16; S11C.C11 = C16
C = C16.C; FS = C16.FS
RES = os.path.join(HERE, "results16.json")
A = json.load(open(os.path.join(HERE, "anchor16.json")))
POS = A["positions"]
H1 = "+land=0+bucz=0"; H2 = "+dxg=-30+bankpair+bankc=3"; H4 = "+tone=t16"; H5 = AN.tok(*POS[2])
R15B = "+bright=9.766+warm=4.453"   # round 15's brightness (its shelves, in the base)
AUD = "+mic=audR"; NOROOM = "+-room=studio14+-rm14"

def _render(a): m, notes, secs, peds = a; C16.any_piano(m, notes, secs, peds); return 0
def prerender(jobs):
    """Fill the cache four at a time (each render is one core's)."""
    with ProcessPoolExecutor(4) as E: list(E.map(_render, jobs))

# ---- the pedal's fixtures: written so that the pedal can be heard (round 15's lifted at every chord, on notes held to the next) ----
def chords_short():
    """Four chords, each key let go after 0.15 s: only the pedal can hold them. Pedalled as a pianist would, down 80 ms after each
    chord and up as the next is struck, so each chord rings to the next and no further."""
    ch = [(48, 60, 64, 67), (53, 60, 65, 69), (55, 59, 62, 67), (48, 60, 64, 72)]
    notes = [(1.2 * i, 0.15, k, 72) for i, c in enumerate(ch) for k in c]
    ped = [("pedal", 0.08, 1)] + sum([[("pedal", 1.2 * i, 0), ("pedal", 1.2 * i + 0.08, 1)] for i in range(1, 4)], []) + [("pedal", 5.6, 0)]
    return notes, 6.5, ped
def broken():
    """A broken chord across four octaves, each key let go after 0.2 s, the pedal down throughout, then let go."""
    ks = (36, 43, 48, 52, 55, 60, 64, 67, 72, 76); notes = [(0.25 * i, 0.2, k, 66 + i) for i, k in enumerate(ks)]
    return notes, 6.0, [("pedal", 0.0, 1), ("pedal", 5.0, 0)]
def letgo():
    """A chord held a second and let go, the pedal down (or up) throughout."""
    return [(0.0, 1.0, k, 75) for k in (48, 52, 55, 60, 64)], 4.0, [("pedal", 0.0, 1)]
def legato():
    """A line, each note let go as the next sounds; pedalled, the pedal held through each bar of four and changed at the bar."""
    ks = (60, 62, 64, 65, 67, 69, 71, 72, 71, 69, 67, 65, 64, 62, 60, 55)
    notes = [(0.45 * i, 0.5, k, 62 + (i % 3) * 4) for i, k in enumerate(ks)]
    ped = [("pedal", 0.05, 1)] + sum([[("pedal", 1.8 * b, 0), ("pedal", 1.8 * b + 0.08, 1)] for b in range(1, 4)], []) + [("pedal", 7.6, 0)]
    return notes, 8.5, ped
FIX = {"chords": (chords_short, "Four chords, each key let go after 0.15 s: only the pedal holds them"),
       "broken": (broken, "A broken chord over four octaves, each key let go after 0.2 s"),
       "letgo": (letgo, "A chord held a second and let go"),
       "legato": (legato, "A line, each note let go as the next sounds; the pedal changed each bar of four")}

def figure(root, v): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
def phr(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return [10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())]
def t60(y):
    e = np.cumsum((y ** 2)[::-1])[::-1]; d = 10 * np.log10(e / e[0] + 1e-30); t = np.arange(len(d)) / FS; m = (d <= -5) & (d >= -25)
    return float(-60 / np.polyfit(t[m], d[m], 1)[0]) if m.sum() > 10 else None
def steps(a): st = np.abs(np.diff(a)); return {"median": float(np.median(st)), "p95": float(np.percentile(st, 95)), "max": float(st.max())}
_t = np.arange(8 * FS) / FS; assert abs(t60(np.exp(-_t * 6.91 / 5.0) * np.sin(2 * np.pi * 261.6 * _t)) - 5.0) < 0.1   # a 5 s decay reads 5

def check(name, value, ok, null_value, null_ok, bound):
    """A check and its null: the null is the same check fed a known-wrong input, which must fail."""
    assert not null_ok, "the null of %s passed: the check cannot fail" % name
    return {"name": name, "value": value, "pass": bool(ok), "null": null_value, "bound": bound}

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    m1 = "r16" + H1; m2 = m1 + H2; m4 = m2 + H4; m5 = m4 + H5
    rungs = [("b16", "r16", "Base: round 15's best"), ("n1", m1, "+ 1, the dampers without their added noises"),
             ("n2", m2, "+ 2, the pedal made audible"), ("n4", m4, "+ 4, each key's treble voiced on this model (3, the knock, measured and left)"),
             ("n5", m5, "+ 5, the brightness a control, at its default: the best")]
    minus = [("x1", "r16" + H2 + H4 + H5, "The best without 1 (the landing and the rub back)"), ("x2", "r16" + H1 + H4 + H5, "The best without 2 (round 15's duplex and bank)"),
             ("x4", "r16" + H1 + H2 + "+tone=t15" + H5, "The best without 4 (round 15's treble voicing)"), ("x5", m4, "The best without 5 (round 15's brightness)")]
    vt = {"b16": None, "n1": "k5", "n2": "n2", "n4": "n4", "n5": "n5", "x1": "n5", "x2": "x2", "x4": "x4", "x5": "n4"}
    C16.build()
    for nm, m, _ in minus:
        if vt[nm] in ("x2", "x4") and not os.path.exists(os.path.join(C16.TABLES, "vt_%s.txt" % vt[nm])): print("voiced", nm, V16.fit(m, vt[nm]), flush=True)
    L = {nm: m + ("+vt=" + vt[nm] if vt[nm] else "") for nm, m, _ in rungs + minus}; BEST = L["n5"]; R15 = L["b16"]
    R["rungs"] = [(nm, L[nm], lab) for nm, _, lab in rungs]; R["minus"] = [(nm, L[nm], lab) for nm, _, lab in minus]; R["anchor"] = A
    R["voiced_as_before"] = {"n1": "round 15's voicing (k5): rung 1 moves no damped note's loudness (0.000 dB, 21 keys and touches)", "x1": "the best's (n5), the same reason"}
    save(); print("fits", flush=True)
    S7.C7.AUDIO = C16.AUDIO
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ns, secs = S10.middle_run(70)
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    # ---- the ladder ----
    jobs = []
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, full, _ in R["rungs"]: jobs += [(full + mic, ph, C.PHRASE_S, ()), (full + mic, ns, secs, ()), (full + mic, lo, lo_s, ()), (full + mic, tp, tp_s, ())]
        for nm, full, _ in R["minus"]: jobs += [(full + mic, ph, C.PHRASE_S, ()), (full + mic, ns, secs, ())]
    prerender(jobs)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, full, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C16.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C16.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C16.any_piano(full + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C16.any_piano(full + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
        for nm, full, lab in R["minus"]:
            put("la-%s-%s-ph" % (nm, pt), C16.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C16.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
    save(); print("ladder clips", flush=True)
    # ---- the pedal's clips: each fixture up and down on the best; round 15's best pedalled beside it for two ----
    jobs = []
    for fx, (fn, _) in FIX.items():
        notes, s, ped = fn(); jobs += [(BEST, notes, s, ()), (BEST, notes, s, tuple(ped)), (R15, notes, s, tuple(ped))]
    prerender(jobs)
    for fx, (fn, what) in FIX.items():
        notes, s, ped = fn()
        put("pd-%s-up" % fx, C16.any_piano(BEST, notes, s), "Round 16's best, no pedal", "alone", what, -23)
        put("pd-%s-down" % fx, C16.any_piano(BEST, notes, s, ped), "Round 16's best, pedalled", "alone", what, -23)
        put("pd-%s-r15" % fx, C16.any_piano(R15, notes, s, ped), "Round 15's best, pedalled", "alone", what, -23)
    notes, s, ped = chords_short()
    put("pd-chords-down-au", C16.any_piano(BEST + AUD, notes, s, ped), "Round 16's best, pedalled, at the audience", "alone", FIX["chords"][1], -23)
    put("pd-chords-up-au", C16.any_piano(BEST + AUD, notes, s), "Round 16's best, no pedal, at the audience", "alone", FIX["chords"][1], -23)
    # the dampers' noises, by themselves: the phrase let go note by note on round 15's best with them and without
    put("dn-r15", C16.any_piano(R15, ph), "Round 15's best (the landing and the rub)", "alone", "The phrase", -23)
    put("dn-n1", C16.any_piano(L["n1"], ph), "Rung 1 (without them)", "alone", "The phrase", -23)
    save(); print("pedal clips", flush=True)
    # ---- the brightness control: seven positions, the phrase at both points ----
    def at(p): return BEST.replace(H5, AN.tok(*POS[p]))
    prerender([(at(p) + mic, ph, C.PHRASE_S, ()) for p in range(7) for mic in ("", AUD)] + [(at(p), ns, secs, ()) for p in range(7)])
    for p in range(7):
        for pt, mic in (("pl", ""), ("au", AUD)):
            put("br-%d-%s" % (p, pt), C16.any_piano(at(p) + mic, ph), "Position %d%s" % (p, " (the default, round 14's)" if p == 2 else " (round 13's)" if p == 6 else ""), "alone", "The phrase", -23)
    me["control"] = [{"bright": POS[p][0], "warm": POS[p][1], **{pt: {"phrase": phr(C16.any_piano(at(p) + mic, ph)), "lufs": C.lufs(C16.any_piano(at(p) + mic, ph))} for pt, mic in (("player", ""), ("audience", AUD))},
                      "middle_player": phr(C16.any_piano(at(p), ns, secs))} for p in range(7)]
    me["control_growth"] = {str(p): {k: [S13.share40(C16.any_piano(at(p), [(0.0, 1.5, n, v)], 1.5)) for v in (45, 100)] for k, n in (("C3", 48), ("C4", 60), ("C5", 72))} for p in (0, 2, 6)}
    save(); print("control", flush=True)
    # ---- the knock: C5 among its neighbours at pp, mf and ff, round 15's and 16's; and C5 alone four ways (the diagnosis by ear) ----
    run5 = [(0.7 * i, 0.6, k, 0) for i, k in enumerate((69, 71, 72, 73, 74))]
    for dyn, v, tgt in (("pp", 45, -35), ("mf", 70, -29), ("ff", 100, -23)):
        for nm, m in (("r15", R15), ("r16", BEST)):
            put("kn-%s-%s" % (nm, dyn), C16.any_piano(m, [(a, b, k, v) for a, b, k, _ in run5], 4.0), ("Round 15's best" if nm == "r15" else "Round 16's best") + ", " + dyn, "note", "A4, B4, C5, C#5, D5 at %d" % v, tgt)
    for dyn, v, tgt in (("mf", 70, -29), ("ff", 100, -23)):
        for lab, ex, what in (("as", "", "C5 as round 15's best plays it"), ("nokb", "+noknock16", "C5 without the keybed's knock"), ("nolow", "+nolow16", "C5 without its thump under 0.7 of its fundamental"),
                              ("trim", "+trimnb16", "C5 with its whole loudness trim at its neighbours' (%+.1f dB, not its own %+.1f)")):
            put("kd-%s-%s" % (lab, dyn), C16.any_piano(R15 + ex, [(0.1, 1.2, 72, v)], 1.6), what.split(" (")[0] + ", " + dyn, "note", what if lab != "trim" else "C5 with its whole loudness trim at its neighbours' median", tgt)
    vel = {}
    for reg, root in (("low", 48), ("mid", 60), ("top", 72)):
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for nm, m in (("r15", R15), ("best", BEST)):
                cid = "vel-%s-%s-%s" % (nm, reg, dyn)
                put(cid, C16.any_piano(m, figure(root, v), 3.0), ("Round 16's best" if nm == "best" else "Round 15's best") + ", %s" % dyn, "note", "%s register, velocity %d" % (reg, v), -23 if dyn == "ff" else -29 if dyn == "mf" else -35)
                vel[cid] = S13.share40(C16.any_piano(m, [(0.0, 1.5, root, v)], 1.5))
    me["vel_share40"] = vel; save(); print("knock and figure clips", flush=True)
    # ---- measures ----
    # the knock, both measures, on round 15's best and each rung that could move it
    cal = K16.calibrate(); me["knock"] = {"cal": cal}
    for nm in ("b16", "n2", "n4", "n5"):
        res, resb = K16.run(L[nm], cal); me["knock"][nm] = {"A": K16.summary(res), "B": K16.summary(resb)}
    save(); print("knock", flush=True)
    # brightness by rung, and round 14's and 13's (anchor15)
    me["brightness"] = {nm: {pt: {"phrase": phr(C16.any_piano(L[nm] + mic, ph)), "middle": phr(C16.any_piano(L[nm] + mic, ns, secs))} for pt, mic in (("player", ""), ("audience", AUD))} for nm, _, _ in rungs + minus}
    me["growth"] = {nm: {k: [S13.share40(C16.any_piano(L[nm], [(0.0, 1.5, n, v)], 1.5)) for v in (45, 100)] for k, n in (("C3", 48), ("C4", 60), ("C5", 72))} for nm in ("b16", "n5")}
    keys = list(range(48, 84)); me["neighbours"] = {}
    for nm in ("b16", "n2", "n4", "n5"):
        for lab, ex in (("board", T16.BOARD), ("player", ""), ("audience", AUD)):
            prerender([(L[nm] + ex, [(0.0, 1.5, k, 70)], 1.5, ()) for k in keys])
            sh = np.array([LR.bright(C16.any_piano(L[nm] + ex, [(0.0, 1.5, k, 70)], 1.5), FS)[0] for k in keys]); me["neighbours"]["%s %s" % (nm, lab)] = dict(steps(sh), share=sh.tolist())
    save(); print("brightness and steps", flush=True)
    # the pedal: Lehtonen 2007's residual, his damped group; the release gap; the fixtures' checks; the bed's roughness
    pd = me.setdefault("pedal", {}); ck = me.setdefault("checks", [])
    ck.clear()
    for nm in ("b16", "n5"):
        m = L[nm]; out = {}
        prerender([(m, [(0.1, 6.0, k, 80)], 6.0, (("pedal", 0.0, p),)) for k in (36, 60, 84) for p in (0, 1)])
        for k in (36, 60, 84):
            up = C16.any_piano(m, [(0.1, 6.0, k, 80)], 6.0, [("pedal", 0.0, 0)]); dn = C16.any_piano(m, [(0.1, 6.0, k, 80)], 6.0, [("pedal", 0.0, 1)])
            r, fl = MS.pedal_rise(up, dn, k, on=0.1)
            bu, ps, _ = MS.residual_bark(up, MS.hz(k), on=0.1, t0=1.0, dur=4.0); bd, _, _ = MS.residual_bark(dn, MS.hz(k), refs=ps, on=0.1, t0=1.0, dur=4.0)
            late = 10 * math.log10((10 ** (bd[:14] / 10)).sum() / (10 ** (bu[:14] / 10)).sum())
            out[str(k)] = {"rise": r.tolist(), "floor": fl.tolist(), "late": late, "rough_up": MS.bed_roughness(up, k, on=0.1), "rough_down": MS.bed_roughness(dn, k, on=0.1)}
            if k in (60, 84) and nm == "n5":
                nr, _ = MS.pedal_rise(up, up, k, on=0.1); med = float(np.median(r[3:11])); nmed = float(np.median(nr[3:11]))
                ck.append(check("The residual's rise on Bark bands 4 to 11 (300 Hz to 1.7 kHz), %s, median, dB (Lehtonen 2007: 5 to 30)" % ("C4" if k == 60 else "C6"),
                                med, 5 <= med <= 30 and r[:14].max() <= 30, nmed, 5 <= nmed <= 30, "5 to 30, no band of 1 to 14 over 30"))
                ck.append({"name": "... falling to about nought by 2.5 kHz: bands 15 and 16 (2.3 to 3.2 kHz), %s, dB" % ("C4" if k == 60 else "C6"), "value": float(r[14:16].max()),
                           "pass": bool(r[14:16].max() < 3), "null": None, "bound": "under 3 (no null: it asks that the rise stop, which the unpedalled render passes too)"})
        dg = {str(k): MS.damped_group(C16.any_piano(m, [(0.0, 4.0, k, 80)], 4.0, [("pedal", 0.0, 1), ("damp", 1.5, k)])) for k in (24, 28, 33, 36, 48, 60, 72, 84, 86)}
        out["damped_group"] = dg
        rg = {}
        for k in (36, 48, 60, 72, 84):
            ped = C16.any_piano(m, [(0.0, 1.0, k, 70)], 2.5, [("pedal", 0.0, 1)]); dry = C16.any_piano(m, [(0.0, 1.0, k, 70)], 2.5)
            rg[str(k)] = MS.release_gap(ped, dry, 1.0)
        out["release_gap"] = rg; pd[nm] = out
        if nm == "n5":
            lo_ = float(np.mean([dg[k] for k in ("24", "28", "33", "36")])); hi_ = float(np.mean([dg[k] for k in ("84", "86")]))
            # the null: the struck strings damped with no sympathetic bank to ring on (nothing damped was tried first, and passed at C6,
            # whose own note falls nearly 45 dB in 3 s: that null could not tell damping from decay at the top)
            nd = {k: MS.damped_group(C16.any_piano(m + "+-bank15=2", [(0.0, 4.0, int(k), 80)], 4.0, [("pedal", 0.0, 1), ("damp", 1.5, int(k))])) for k in ("28", "84")}
            ck.append(check("The struck strings damped under the pedal, A0 to C2: 3 s against 0.2 s, mean, dB (Lehtonen 2007: about -30)", lo_, abs(lo_ + 30) <= 5, nd["28"], abs(nd["28"] + 30) <= 5, "-30 within 5"))
            ck.append(check("... C6 and D6, mean, dB (about -45)", hi_, abs(hi_ + 45) <= 5, nd["84"], abs(nd["84"] + 45) <= 5, "-45 within 5"))
            for k in ("48", "60", "72"):
                dry = C16.any_piano(m, [(0.0, 1.0, int(k), 70)], 2.5); ng = MS.release_gap(dry, dry, 1.0)
                ck.append(check("A note let go at 1 s under the pedal over the same note damped, %s: at 0.5 s / 1 s after, dB" % {"48": "C3", "60": "C4", "72": "C5"}[k],
                                rg[k], rg[k][0] >= 20 and rg[k][1] >= 25, ng, ng[0] >= 20 and ng[1] >= 25, "20 at 0.5 s and 25 at 1 s (the research's 25 to 40, less the room's and the halo's tails)"))
            fx = {}
            for name, (fn, _) in FIX.items():
                notes, s, ped = fn(); up = C16.any_piano(BEST, notes, s); dn = C16.any_piano(BEST, notes, s, ped); fx[name] = {"up": up, "down": dn, "notes": notes, "secs": s}
            # the chords: between the chords (each key let go at 0.15 s), 0.5 to 1.1 s after each, pedalled over not
            g = [MS.lev(fx["chords"]["down"], 1.2 * i + 0.5, 1.2 * i + 1.1) - MS.lev(fx["chords"]["up"], 1.2 * i + 0.5, 1.2 * i + 1.1) for i in range(4)]
            gn = [MS.lev(fx["chords"]["up"], 1.2 * i + 0.5, 1.2 * i + 1.1) - MS.lev(fx["chords"]["up"], 1.2 * i + 0.5, 1.2 * i + 1.1) for i in range(4)]
            ck.append(check("Four chords held only by the pedal: between them (0.5 to 1.1 s after each), pedalled over not, the smallest of four, dB", min(g), min(g) >= 20, min(gn), min(gn) >= 20, "20"))
            gl = MS.release_gap(fx["letgo"]["down"], fx["letgo"]["up"], 1.0); gln = MS.release_gap(fx["letgo"]["up"], fx["letgo"]["up"], 1.0)
            ck.append(check("A chord let go: 0.5 s / 1 s after, pedal down over up, dB", gl, gl[0] >= 20 and gl[1] >= 25, gln, gln[0] >= 20 and gln[1] >= 25, "20 and 25"))
            # the legato line: the overlap - each note's level 0.3 s after it was let go (the next sounding), measured in the residual
            # of the next note is not separable; so the whole line's level in the last 0.3 s of each bar against the unpedalled line's
            gb = [MS.lev(fx["legato"]["down"], 1.8 * b + 1.4, 1.8 * b + 1.75) - MS.lev(fx["legato"]["up"], 1.8 * b + 1.4, 1.8 * b + 1.75) for b in range(4)]
            gbn = [MS.lev(fx["legato"]["up"], 1.8 * b + 1.4, 1.8 * b + 1.75) - MS.lev(fx["legato"]["up"], 1.8 * b + 1.4, 1.8 * b + 1.75) for b in range(4)]
            ck.append(check("A legato line, the pedal held each bar: the bar's last 0.35 s, pedalled over not, the smallest of four, dB (the blur)", min(gb), min(gb) >= 3, min(gbn), min(gbn) >= 3, "3"))
            gw = MS.lev(fx["broken"]["down"], 3.0, 4.5) - MS.lev(fx["broken"]["up"], 3.0, 4.5)
            gwn = MS.lev(fx["broken"]["up"], 3.0, 4.5) - MS.lev(fx["broken"]["up"], 3.0, 4.5)
            ck.append(check("A broken chord over four octaves, keys let go after 0.2 s: 3 to 4.5 s, pedalled over not, dB", gw, gw >= 20, gwn, gwn >= 20, "20"))
            pd["fixtures"] = {"chords": g, "letgo": gl, "legato": gb, "broken": gw}
    # Lehtonen 2007's T60s (held 8 s at 80) and part-pedalling's three stages on the best, against round 15's
    for nm in ("b16", "n5"):
        m = L[nm]; pd[nm]["t60"] = {str(k): {"off": t60(C16.any_piano(m, [(0.0, 8.0, k, 80)], 8.0, [("pedal", 0.0, 0)]).sum(1)), "on": t60(C16.any_piano(m, [(0.0, 8.0, k, 80)], 8.0, [("pedal", 0.0, 1)]).sum(1))} for k in (36, 48, 60, 69, 84)}
        pp = {}
        for k in (43, 55):
            for p in (0.0, 0.2, 0.35, 0.5, 1.0):
                x = C16.piano16(m + NOROOM, [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, p)]).sum(1); fr = int(0.02 * FS)
                e = np.array([10 * math.log10(np.mean(x[i:i + fr] ** 2) + 1e-30) for i in range(0, len(x) - fr, fr)]); r = 20
                pp["%d %.2f" % (k, p)] = {"fall_first": float((e[r + 15] - e[r]) / 0.3), "fall_late": float((e[r + 100] - e[r + 50]) / 1.0), "tail_at_1.4": float(e[r + 50] - e[r])}
        pd[nm]["partpedal"] = pp
    save(); print("pedal", flush=True)
    # checks by rung: evenness, the brightness check, mono, clicks, body against treble
    me["evenness"] = {L[nm]: S10.evenness(L[nm], vels=(40, 64, 110)) for nm, _, _ in rungs + minus}
    me["muffle"] = {L[nm]: S11B.muffle(C16.any_piano, L[nm]) for nm, _, _ in rungs + minus}
    me["stereo"] = {}; me["clicks"] = {}; me["body_vs_treble"] = {}
    for nm, _, _ in rungs + minus:
        for pt, mic in (("player", ""), ("audience", AUD)):
            for cn, (notes, sc) in (("phrase", (ph, C.PHRASE_S)), ("top", (tp, tp_s))):
                x = C16.any_piano(L[nm] + mic, notes, sc); me["stereo"].setdefault(L[nm], {}).setdefault(pt, {})[cn] = {"mono_loss_db": M4.mono_loss(x), "corr": M4.corr(x)}
            me["body_vs_treble"].setdefault(L[nm], {})[pt] = S13.body_vs_treble(C16.any_piano(L[nm] + mic, ph))
        me["clicks"][L[nm]] = {"phrase": S7.clicks_of(C16.any_piano(L[nm], ph), ph), "top": S7.clicks_of(C16.any_piano(L[nm], tp, tp_s), tp)}
    chord = [(0.0, 0.8, k, 75) for k in (48, 55, 60, 64, 67)] + [(1.2, 0.3, k, 70) for k in (72, 76)]
    midnote = [("pedal", 0.3, 1), ("pedal", 0.6, 0), ("pedal", 1.0, 1), ("pedal", 1.4, 0.3), ("pedal", 1.8, 0)]
    dense = [(0.06 * i, 0.4, 36 + (i * 7) % 48, 60 + (i * 13) % 40) for i in range(80)]
    me["clicks_pedal"] = {"four chords held by the pedal": S7.clicks_of(fx["chords"]["down"], fx["chords"]["notes"]),
                          "a chord let go, pedal down": S7.clicks_of(fx["letgo"]["down"], fx["letgo"]["notes"]),
                          "pedal pressed and let go mid-note": S7.clicks_of(C16.any_piano(BEST, chord, 2.5, midnote), chord),
                          "16 voices stolen (a dense pedalled passage)": S7.clicks_of(C16.any_piano(BEST + "+voices=16", dense, 6.0, [("pedal", 0.0, 1)]), dense)}
    save(); print("checks", flush=True)
    # costs: per rung over the base (16 voices held), a pedalled passage at 16, 32 and 64 voices, the bank single and paired
    held = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    base = C16.cost(L["b16"], held, 10); me["cost"] = {"base": base, "base_per_voice": base / 16}
    for nm in ("n1", "n2", "n4", "n5"): me["cost"][nm] = C16.cost(L[nm], held, 10) - base
    passage = [(0.05 * i, 1.2, 28 + (i * 5) % 64, 55 + (i * 11) % 50) for i in range(200)]
    me["cost_pedal"] = {str(v): C16.cost(BEST + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)}
    me["cost_pedal_r15"] = {str(v): C16.cost(R15 + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)}
    nob = BEST + "+-bank15=2"   # (the base's tokens are taken out by "-", never by replacing text the model string does not hold)
    me["cost_pedal"]["bank_pairs"] = C16.cost(BEST, held, 10, [("pedal", 0.0, 1)]) - C16.cost(nob, held, 10, [("pedal", 0.0, 1)])
    me["cost_pedal"]["bank_single"] = C16.cost(BEST.replace("+bankpair", ""), held, 10, [("pedal", 0.0, 1)]) - C16.cost(nob.replace("+bankpair", ""), held, 10, [("pedal", 0.0, 1)])
    me["cost_pedal"]["duplex"] = C16.cost(BEST, held, 10) - C16.cost(BEST + "+-duplex", held, 10)
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
