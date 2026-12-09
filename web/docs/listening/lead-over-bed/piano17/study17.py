"""Round 17's clips and measures (9 Dec): the squeak found and stilled, the legato line measured where it is heard, the brightness as
the hammers' felt, and C5 in the velocity figure.

    python3 web/docs/listening/lead-over-bed/piano17/study17.py     # clips and measures: results17.json, saved after each stage
    python3 web/docs/listening/lead-over-bed/piano17/page17.py      # index.html

The base is round 16's best ("r17"). The ladder has one rung that changes the default sound: 1, the damper's loop filter made linear
phase (fir17). Rung 2 changes nothing (its check finds the overlap right); rung 3 is a control whose default is round 16's felt; 4 is a
report. Each check is held to a known-wrong input first: the squeak's to round 16's best, the legato's to the unpedalled line.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common17 as C17
import squeak17 as SQ
import legato17 as LG
import study16 as S16
import study10 as S10
import study7 as S7
import study8 as S8
import study13 as S13
import fit10 as F
import measures4 as M4
F.C10 = C17; S10.C10 = C17; S10.H.C10 = C17
C = C17.C; FS = C17.FS
RES = os.path.join(HERE, "results17.json")
AUD = "+mic=audR"; DRY = "+-room=studio14+-rm14+solo=dry"
BASE = "r17"; BEST = "r17+fir17"
KPOS = [4 ** ((p - 3) / 3) for p in range(7)]   # the felt's stiffness at the control's seven positions: x0.25 .. x4, the default x1
def at(p): return BEST + ("" if p == 3 else "+feltk=%.4f" % KPOS[p])

def _render(a): m, notes, secs, peds = a; C17.any_piano(m, notes, secs, list(peds)); return 0
def prerender(jobs):
    with ProcessPoolExecutor(4) as E: list(E.map(_render, jobs))
def phr(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return [10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())]
def check(name, value, ok, null_value, null_ok, bound):
    assert not null_ok, "the null of %s passed: the check cannot fail" % name
    return {"name": name, "value": value, "pass": bool(ok), "null": null_value, "bound": bound}
def release(mode):
    """A key struck at 80 and let go at 0.7 s: no pedal; pedalled (the pedal let up at 1.0 s, where the damper lands); part-pedalled at 0.3."""
    if mode == "nopedal": return 1.3, (), 0.7
    if mode == "pedal": return 1.6, (("pedal", 0.0, 1), ("pedal", 1.0, 0)), 1.0
    return 1.3, (("pedal", 0.0, 0.3),), 0.7
def _shift(a):
    m, k, mode = a; secs, peds, rel = release(mode); return m, k, mode, SQ.landing_shift(C17.any_piano(m + DRY, [(0.1, 0.6, k, 80)], secs, list(peds)), k, rel, (1, 2))
def frames(m, k):
    x = C17.any_piano(m + DRY, [(0.1, 0.6, k, 80)], 1.3); s = x.mean(1); seg = s[int(0.4 * FS):int(0.68 * FS)]; N = 1 << 18
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); f = np.fft.rfftfreq(N, 1 / FS); f0 = SQ.hz(k); fm = f[np.argmax(np.where(np.abs(f - f0) < 0.2 * f0, P, 0))]
    t, c, L = SQ.track(x, fm, f0, 0.7, floor_db=200); n = int(0.005 * FS); out = []
    for i in range(0, len(c) - n, n):
        w = 10 ** (L[i:i + n] / 10); out.append([float(t[i]), float((c[i:i + n] * w).sum() / w.sum()), float(L[i:i + n].max())])
    return out

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    R["rungs"] = [("b17", BASE, "Base: round 16's best"), ("n1", BEST, "+ 1, the damper's filter linear in phase: the best")]
    R["voiced_as_before"] = "Rung 1 moves no damped note's loudness (a held note's sound is the same to the bit until it is let go), so it keeps round 16's voicing."
    C17.build(); S7.C7.AUDIO = C17.AUDIO
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ns, secs = S10.middle_run(70)
    # ---- the ladder (two steps) ----
    prerender([(m + mic, n_, s_, ()) for _, m, _ in R["rungs"] for mic in ("", AUD) for n_, s_ in ((ph, C.PHRASE_S), (ns, secs), (lo, lo_s), (tp, tp_s))])
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, m, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C17.any_piano(m + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C17.any_piano(m + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C17.any_piano(m + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C17.any_piano(m + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
    save(); print("ladder", flush=True)
    # ---- the squeak: high keys let go, round 16's and 17's; the four chords the owner named, at both points ----
    stac = [(0.4 * i, 0.12, k, 80) for i, k in enumerate((72, 76, 79, 84, 88, 84, 79, 76, 72))]
    pedst = [("pedal", 0.0, 1)] + sum([[("pedal", 0.4 * i + 0.3, 0), ("pedal", 0.4 * i + 0.38, 1)] for i in range(9)], [])
    chords, cs, cped = S16.chords_short()
    jobs = []
    for m in (BASE, BEST):
        for mic in ("", AUD): jobs += [(m + mic, stac, 4.2, ()), (m + mic, stac, 4.2, tuple(pedst)), (m + mic, chords, cs, ()), (m + mic, chords, cs, tuple(cped))]
    prerender(jobs)
    for nm, m in (("r16", BASE), ("r17", BEST)):
        lab = "Round 16's best" if nm == "r16" else "Round 17's best"
        for pt, mic in (("pl", ""), ("au", AUD)):
            put("sq-st-%s-%s" % (nm, pt), C17.any_piano(m + mic, stac, 4.2), lab + ", no pedal", "alone", "C5 to E6 staccato, each let go after 0.12 s", -23)
            put("sq-stp-%s-%s" % (nm, pt), C17.any_piano(m + mic, stac, 4.2, pedst), lab + ", the pedal let up after each", "alone", "C5 to E6, the pedal holding each and let up 0.3 s on", -23)
            put("sq-ch-%s-%s" % (nm, pt), C17.any_piano(m + mic, chords, cs), lab + ", no pedal", "alone", "The four chords, each key let go after 0.15 s", -23)
            put("sq-chp-%s-%s" % (nm, pt), C17.any_piano(m + mic, chords, cs, cped), lab + ", pedalled", "alone", "The four chords, held by the pedal", -23)
    save(); print("squeak clips", flush=True)
    # the squeak's measure and check: each partial's pitch through the landing, C4 to E6, three ways, round 16's best and 17's
    keys = (60, 67, 72, 76, 79, 84, 88); jobs = [(m, k, mode) for m in (BASE, BEST, BASE + "+lpfix17") for k in keys for mode in ("nopedal", "pedal", "part")]
    with ProcessPoolExecutor(4) as E: rows = list(E.map(_shift, jobs))
    sh = {}
    for m, k, mode, g in rows: sh.setdefault(m, {}).setdefault(mode, {})[str(k)] = g
    me["squeak"] = {"shift": sh, "frames": {m: {str(k): frames(m, k) for k in (79, 84, 88)} for m in (BASE, BEST)}}
    def worst(m):
        v = []
        for mode in ("nopedal", "pedal", "part"):
            for k in keys:
                if k < 72: continue
                g = sh[m][mode][str(k)]; v.append(abs(g["1"] if "1" in g else g[1]))
                if k <= 84: v.append(abs(g["2"] if "2" in g else g[2]))
        return max(v)
    ck = me.setdefault("checks", []); ck.clear()
    wb, wn = worst(BEST), worst(BASE)
    ck.append(check("A high key let go: its fundamental (C5 to E6) and second partial (C5 to C6) through the damper's landing, 30 to 150 ms on, power-weighted, the widest of no pedal, the pedal let up and part-pedalled, cents",
                    wb, wb <= 6, wn, wn <= 6, "6 cents (a glide needs about 20 to 23 here: 0.1 ERB, Jarvelainen 2003)"))
    # the damped decay: what the FIR leaves of the damper's darkening - the level 0.1 and 0.3 s after release, and the share over 2 kHz
    dd = {}
    for m in (BASE, BEST):
        for k in (60, 72, 84):
            x = C17.any_piano(m, [(0.0, 0.6, k, 80)], 1.6); d = [MSlev(x, 0.6 + t - 0.05, 0.6 + t + 0.05) - MSlev(x, 0.45, 0.55) for t in (0.1, 0.3)]
            seg = x[int(0.65 * FS):int(0.85 * FS)]; dd.setdefault(m, {})[str(k)] = {"fall": d, "share": phr(seg)[0]}
    me["damped"] = dd; save(); print("squeak", flush=True)
    # ---- the legato line ----
    notes, s, ped = LG.line(); hn, hs = LG.held()
    lg = {}
    for nm, m in (("r16", BASE), ("r17", BEST)):
        p = C17.any_piano(m, notes, s, ped); d = C17.any_piano(m, notes, s); h = C17.any_piano(m, hn, hs)
        lg[nm] = {"overlap": LG.overlap(p, h), "null": LG.overlap(d, h), "change": {str(t): LG.after_change(p, h, t) for t in (0.02, 0.05, 0.08, 0.15, 0.3)}}
        put("lg-%s-ped" % nm, p, ("Round 16's best" if nm == "r16" else "Round 17's best") + ", pedalled", "alone", "The legato line, the pedal changed each bar", -23)
        if nm == "r17":
            put("lg-r17-held", h, "Round 17's best, each key held to its bar's end, no pedal", "alone", "What the pedal should equal", -23)
            put("lg-r17-dry", d, "Round 17's best, no pedal", "alone", "The legato line", -23)
    me["legato"] = lg
    ov = [v for v in lg["r17"]["overlap"] if v == v]; nv = [v for v in lg["r17"]["null"] if v == v]
    ck.append(check("The legato line: each note let go inside a bar, at its own partials 0.15 to 0.35 s on, pedalled less each key held to the bar's end, the widest, dB",
                    max(abs(v) for v in ov), max(abs(v) for v in ov) <= 2, max(abs(v) for v in nv), max(abs(v) for v in nv) <= 2, "2 dB (lifting the dampers is holding the keys)"))
    cw = max(abs(v) for v in lg["r17"]["change"]["0.05"]); notes2 = [(a, b, k, v) for a, b, k, v in notes]
    nc = LG.after_change(C17.any_piano(BEST, notes2, s, [("pedal", 0.05, 1), ("pedal", 7.6, 0)]), C17.any_piano(BEST, hn, hs), 0.05)
    ck.append(check("... at each pedal change, the bar before's notes 50 ms on (the pedal still up), pedalled less those keys let go at the change, the widest, dB",
                    cw, cw <= 2, max(abs(v) for v in nc), max(abs(v) for v in nc) <= 2, "2 dB (the null: the pedal never changed)"))
    save(); print("legato", flush=True)
    # ---- the brightness control: seven positions of the felt, the phrase at both points, a figure at pp, mf and ff ----
    fig = S16.figure
    jobs = [(at(p) + mic, ph, C.PHRASE_S, ()) for p in range(7) for mic in ("", AUD)] + [(at(p) + mic, fig(60, v), 3.0, ()) for p in range(7) for mic in ("", AUD) for v in (45, 70, 100)]
    jobs += [(at(p), [(0.0, 1.5, k, v)], 1.5, ()) for p in range(7) for k in (48, 60, 72, 84) for v in (45, 70, 100)]
    prerender(jobs)
    ctl = []
    for p in range(7):
        row = {"K": KPOS[p]}
        for pt, mic in (("player", ""), ("audience", AUD)):
            x = C17.any_piano(at(p) + mic, ph); row[pt] = {"phrase": phr(x), "lufs": C.lufs(x), "figure": {str(v): phr(C17.any_piano(at(p) + mic, fig(60, v), 3.0)) for v in (45, 70, 100)}}
            put("br-%d-%s" % (p, pt), x, "Position %d%s" % (p + 1, " (the default, round 16's felt)" if p == 3 else ""), "alone", "The phrase", -23)
            for dyn, v, tgt in (("pp", 45, -35), ("mf", 70, -29), ("ff", 100, -23)):
                put("bf-%d-%s-%s" % (p, pt, dyn), C17.any_piano(at(p) + mic, fig(60, v), 3.0), "Position %d, %s" % (p + 1, dyn), "note", "C4, E4, G4, C5 at %d" % v, tgt)
        row["notes"] = {"%d %d" % (k, v): S13.share40(C17.any_piano(at(p), [(0.0, 1.5, k, v)], 1.5)) for k in (48, 60, 72, 84) for v in (45, 70, 100)}
        ctl.append(row)
    me["control"] = ctl; save(); print("control", flush=True)
    # ---- C5 in the velocity figure: each note's loudness alone and in its first 100 ms, C5 with its trim and at its neighbours' ----
    vf = {}
    for v in (45, 70, 100):
        for k in (60, 64, 67, 72, 76, 79, 84):
            x = C17.any_piano(BEST, [(0.0, 1.5, k, v)], 1.5); vf["%d %d" % (k, v)] = {"lufs": C.lufs(x), "attack": C.lufs(x[:int(0.1 * FS)])}
        x = C17.any_piano(BEST + "+trimnb16", [(0.0, 1.5, 72, v)], 1.5); vf["72nb %d" % v] = {"lufs": C.lufs(x), "attack": C.lufs(x[:int(0.1 * FS)])}
    vt = {int(l.split()[0]): [float(q) for q in l.split()[1:]] for l in open(os.path.join(C17.TABLES, "vt_n5.txt"))}
    me["c5"] = {"notes": vf, "trims": {str(k): vt[k] for k in range(68, 78)}}
    for reg, root in (("mid", 60), ("top", 72)):
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for nm, m in (("r16", BASE), ("best", BEST)):
                put("vel-%s-%s-%s" % (nm, reg, dyn), C17.any_piano(m, fig(root, v), 3.0), ("Round 17's best" if nm == "best" else "Round 16's best") + ", %s" % dyn, "note", "%s register, velocity %d" % (reg, v), -23 if dyn == "ff" else -29 if dyn == "mf" else -35)
    save(); print("c5", flush=True)
    # ---- checks by rung and costs ----
    me["evenness"] = {m: S10.evenness(m, vels=(40, 64, 110)) for _, m, _ in R["rungs"]}
    me["clicks"] = {m: {"phrase": S7.clicks_of(C17.any_piano(m, ph), ph), "top": S7.clicks_of(C17.any_piano(m, tp, tp_s), tp),
                        "chords pedalled": S7.clicks_of(C17.any_piano(m, chords, cs, cped), chords), "staccato, the pedal let up": S7.clicks_of(C17.any_piano(m, stac, 4.2, pedst), stac)} for _, m, _ in R["rungs"]}
    me["stereo"] = {m: {pt: M4.mono_loss(C17.any_piano(m + mic, ph)) for pt, mic in (("player", ""), ("audience", AUD))} for _, m, _ in R["rungs"]}
    held = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]; base = C17.cost(BASE, held, 10)
    me["cost"] = {"base": base, "n1": C17.cost(BEST, held, 10) - base}
    rel16 = [(0.25 * i, 0.15, 60 + (i * 5) % 28, 80) for i in range(40)]   # releases are where the FIR works
    me["cost"]["releases"] = C17.cost(BEST, rel16, 10) - C17.cost(BASE, rel16, 10)
    passage = [(0.05 * i, 1.2, 28 + (i * 5) % 64, 55 + (i * 11) % 50) for i in range(200)]
    me["cost_pedal"] = {nm: {str(v): C17.cost(m + "+voices=%d" % v, passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)} for nm, m in (("r16", BASE), ("r17", BEST))}
    save(); print("done", flush=True)

def MSlev(x, a, b):
    s = x[int(a * FS):int(b * FS)].mean(1); return 10 * math.log10(np.mean(s ** 2) + 1e-30)

if __name__ == "__main__":
    main()
