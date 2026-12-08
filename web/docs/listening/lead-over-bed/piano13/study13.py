"""Round 13's clips and measures (8 Dec): brightness with touch, the board's drive evened, the audience and the near-field room, the
mono fold.

    python3 web/docs/listening/lead-over-bed/piano13/hysfit13.py    # the felt's hysteresis, tried (not taken): tables/hr_hys*.txt
    python3 web/docs/listening/lead-over-bed/piano13/room13.py      # the rooms' geometry: tables/room_*.txt
    python3 web/docs/listening/lead-over-bed/piano13/roomfit13.py   # the rooms' tails fitted to the research's early energy
    python3 web/docs/listening/lead-over-bed/piano13/study13.py     # voicings, clips, measures: results13.json (saved after each stage)
    python3 web/docs/listening/lead-over-bed/piano13/page13.py      # index.html

The base is round 12's best with the knock by key and the denormal guard. The changes, as a ladder, each rung voiced at the player on
its own model: 1 the unison's strings mated to the hammer, 2 the board's drive evened along the bridge over 1.1 kHz, 3 the audience's
high band 6 dB under, the lid's image over eight taps and the near-field room (a studio), 4 the high band's side narrowed. Every
measure is held to a known-wrong input first.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common13 as C13
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import study11b as S11B
import study11c as S11C
import lidrec11 as LR
import measures4 as M4
F.C10 = C13; S10.C10 = C13; S10.H.C10 = C13; S11C.C11 = C13
C = C13.C; FS = C13.FS
O, T, RM, W = "+offs=0.17", "+smooth+smband", "+aud6+img8+room=studio", "+hbw=0.6"
AUD = "+mic=audR"
RES = os.path.join(HERE, "results13.json")
# BiVib's open lid at the bench, the share above 2 kHz from 40 ms after onset for 300 ms (measured from the recordings in this round,
# numbers only; the recordings are not kept): velocity 45 and 100
BIVIB40 = {"C3": (-39.1, -20.8), "C4": (-40.1, -22.1), "C5": (-34.6, -18.7)}

def share40(x, fs=FS, t0=0.04, t=0.3):
    i = LR.onset(x, fs) + int(t0 * fs); seg = x[i:i + int(t * fs)]; n = len(seg)
    P = (np.abs(np.fft.rfft(seg * np.hanning(n)[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(n, 1 / fs); return 10 * math.log10(P[f > 2000].sum() / P.sum())
def body_vs_treble(x):
    X = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return 10 * math.log10(X[(f >= 200) & (f < 600)].sum() / X[(f >= 2000) & (f < 8000)].sum())
def thirds(x, lo=-10, hi=10):
    TH = [1000 * 2 ** (i / 3) for i in range(lo, hi + 1)]; X = np.abs(np.fft.rfft(x, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / FS)
    return TH, np.array([10 * math.log10(X[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-30) for c in TH])
def coherence(a, b, lo, hi):
    A, B = np.fft.rfft(a), np.fft.rfft(b); f = np.fft.rfftfreq(len(a), 1 / FS); s = (f >= lo) & (f < hi)
    return float(abs(np.sum(A[s] * np.conj(B[s]))) / math.sqrt(np.sum(abs(A[s]) ** 2) * np.sum(abs(B[s]) ** 2) + 1e-30))
def edt(ir):
    e = (ir ** 2).sum(1)[::-1].cumsum()[::-1]; d = 10 * np.log10(e / e[0] + 1e-30); j = int(np.argmax(d < -10)); return 6 * j / FS if j else None

# ---- the nulls ----
_t = np.arange(FS) / FS; _x = np.stack([np.sin(2 * np.pi * 3000 * _t)] * 2, 1)
assert share40(_x) > -0.1                                                           # all of a 3 kHz tone is over 2 kHz
_n = np.random.default_rng(5).standard_normal((2, 4800))
assert coherence(_n[0], _n[0], 0, 20000) > 0.999 and coherence(_n[0], _n[1], 1000, 20000) < 0.1   # a signal with itself, and two noises
_ir = np.zeros((FS, 2)); _ir[:, 0] = _ir[:, 1] = np.exp(-_t * 6.91 / 1.0)
assert abs(edt(_ir) - 1.0) < 0.02                                                   # a 1 s decay

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    rungs = [("b13", "r13", "Base: round 12's best"), ("g1", "r13" + O, "+ 1, the strings mated to the hammer"), ("g2", "r13" + O + T, "+ 2, the board's drive evened"),
             ("g3", "r13" + O + T + RM, "+ 3, the audience and the room (a studio)"), ("g4", "r13" + O + T + RM + W, "+ 4, the high band narrowed: the best")]
    minus = [("y1", "r13" + T + RM + W, "The best without 1 (the strings as they were)"), ("y2", "r13" + O + RM + W, "The best without 2 (the drive as it was)"),
             ("y3", "r13" + O + T + W, "The best without 3 (round 12's audience, no room)"), ("g3", "r13" + O + T + RM, "The best without 4 (the high band as wide as round 12's)")]
    for nm, m, _ in rungs + minus:
        if not os.path.exists(os.path.join(C13.TABLES, "vt_%s.txt" % nm)): F.fit_voicing(m, nm)
    L = {nm: m + "+vt=" + nm for nm, m, _ in rungs + minus}; BEST = L["g4"]
    R["rungs"] = [(nm, L[nm], lab) for nm, _, lab in rungs]; R["minus"] = [(nm, L[nm], lab) for nm, _, lab in minus]; save(); print("fits", flush=True)
    S7.C7.AUDIO = C13.AUDIO
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ch, ch_s = [(0.0, 3.0, k, 75) for k in (48, 55, 60, 64, 67, 72)], 3.5
    ns, secs = S10.middle_run(70)
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, full, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C13.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C13.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C13.any_piano(full + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C13.any_piano(full + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
        for nm, full, lab in R["minus"][:3]:
            put("la-%s-%s-ph" % (nm, pt), C13.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C13.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
        save(); print("ladder clips", pt, flush=True)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for lid in ("open", "half", "closed", "removed"):
            m = BEST.replace("+lid12=open", "") + "+lid12=" + lid + mic
            put("lid-%s-%s-ph" % (pt, lid), C13.any_piano(m, ph), "Lid %s" % lid, "alone", "The phrase", -23)
            put("lid-%s-%s-ch" % (pt, lid), C13.any_piano(m, ch, ch_s), "Lid %s" % lid, "chord", "A held chord", -23)
    for rm in ("living", "studio", "recital"):
        m = BEST.replace("room=studio", "room=" + rm) + AUD
        put("room-%s-ph" % rm, C13.any_piano(m, ph), rm.capitalize(), "alone", "The phrase", -23)
        put("room-%s-ch" % rm, C13.any_piano(m, ch, ch_s), rm.capitalize(), "chord", "A held chord", -23)
    for nm in ("b13", "g1"):
        for v in (35, 110):
            put("vel-%s-%d" % (nm, v), C13.any_piano(L[nm], [(0.0, 2.5, 60, v)], 3.0), "%s, velocity %d" % ("Before" if nm == "b13" else "After 1", v), "note", "C4 alone", -23)
    save(); print("set clips", flush=True)
    # ---- measures ----
    # 1: brightness with touch, from 40 ms (BiVib's the same), C4's contact ratio, the linearity check at C4
    me["growth"] = {nm: {k: [share40(C13.any_piano(L[nm], [(0.0, 1.5, n, v)], 1.5)) for v in (45, 100)] for k, n in (("C3", 48), ("C4", 60), ("C5", 72))} for nm in ("b13", "g1", "g4")}
    me["growth"]["bivib"] = {k: list(v) for k, v in BIVIB40.items()}
    def cratio(m):
        a, b = C13.probe(m, 60, 35)["contacts"][0], C13.probe(m, 60, 110)["contacts"][0]; return (a[1] - a[0]) / (b[1] - b[0])
    me["contact_ratio_c4"] = {nm: cratio(L[nm]) for nm in ("b13", "g1")}
    def lin(m):
        import behind8 as BH, brightness12 as B12
        ks = list(range(1, 15)); fk = [BH.partial_hz(60, k) for k in ks]; r = {v: C13.probe2(m, 60, v) for v in (35, 110)}
        N = 1 << 18; fr = np.fft.rfftfreq(N, 1 / FS)
        sp = lambda x: np.array([20 * math.log10(np.interp(q, fr, np.abs(np.fft.rfft(x, N))) + 1e-30) for q in fk])
        dF = sp(r[110]["F"].sum(1)[:int(0.06 * FS)]) - sp(r[35]["F"].sum(1)[:int(0.06 * FS)])
        dB = B12.partial_db(r[110]["y"], 60, ks) - B12.partial_db(r[35]["y"], 60, ks); return (dB - dF).tolist()
    me["linearity_c4"] = {nm: lin(L[nm]) for nm in ("b13", "g1")}
    save(); print("measures 1", flush=True)
    # 2: neighbours above 2 kHz, C3 to B5 and A0 to C8, the board's own and the player
    me["neighbours"] = {}
    for nm in ("b13", "g2"):
        for lab, ex in (("board", "+-mic=playerR+-lid12=open+-hb=1200+-occ+solo=board"), ("player", "")):
            sh = np.array([LR.bright(C13.any_piano(L[nm] + ex, [(0.0, 1.5, k, 70)], 1.5), FS)[0] for k in range(21, 109)])
            st = np.abs(np.diff(sh)); mid = st[27:62]
            me["neighbours"]["%s %s" % (nm, lab)] = {"all_median": float(np.median(st)), "all_p95": float(np.percentile(st, 95)), "mid_median": float(np.median(mid)),
                                                    "mid_p95": float(np.percentile(mid, 95)), "mid_max": float(mid.max()), "share": sh.tolist()}
    save(); print("measures 2", flush=True)
    # 3: evenness, the brightness check, the mono folds, clicks, the audience's body against its treble
    me["evenness"] = {L[nm]: S10.evenness(L[nm], vels=(40, 64, 110)) for nm, _, _ in rungs + minus[:3]}
    me["muffle"] = {L[nm]: S11B.muffle(C13.any_piano, L[nm]) for nm, _, _ in rungs + minus[:3]}
    me["stereo"] = {}; me["clicks"] = {}; me["body_vs_treble"] = {}
    for nm, _, _ in rungs + minus[:3]:
        for pt, mic in (("player", ""), ("audience", AUD)):
            for cn, (notes, sc) in (("phrase", (ph, C.PHRASE_S)), ("top", (tp, tp_s))):
                x = C13.any_piano(L[nm] + mic, notes, sc); me["stereo"].setdefault(L[nm], {}).setdefault(pt, {})[cn] = {"mono_loss_db": M4.mono_loss(x), "corr": M4.corr(x)}
            me["body_vs_treble"].setdefault(L[nm], {})[pt] = body_vs_treble(C13.any_piano(L[nm] + mic, ph))
        me["clicks"][L[nm]] = {"phrase": S7.clicks_of(C13.any_piano(L[nm], ph), ph), "top": S7.clicks_of(C13.any_piano(L[nm], tp, tp_s), tp),
                               "phrase_audience": S7.clicks_of(C13.any_piano(L[nm] + AUD, ph), ph)}
    save(); print("measures 3", flush=True)
    # 4: the room against the research's section F, from the listening point's response (the roomir verb)
    rf = json.load(open(os.path.join(HERE, "roomfit13.json"))); room = {}
    for rm in ("living", "studio", "recital"):
        for pt, mic in (("player", ""), ("audience", AUD)):
            ir = C13.roomir("r13+lid12=open+room=%s%s" % (rm, mic)); e = (ir ** 2).sum(1)
            d, r80 = e[:int(0.0025 * FS)].sum(), e[int(0.0025 * FS):int(0.08 * FS)].sum()
            c50 = 10 * math.log10(e[:int(0.05 * FS)].sum() / (e[int(0.05 * FS):].sum() + 1e-30))
            seg = ir[int(0.02 * FS):int(0.08 * FS)]
            TH, Lb = thirds(seg.mean(1)); cs = [x for c, x in zip(TH, Lb) if 200 <= c <= 8000]; cs = np.array(cs)
            tr = np.convolve(cs, np.ones(3) / 3, mode="same")
            mono_ = (ir[:, 0] + ir[:, 1]) / 2; _, Lm = thirds(mono_); _, Ll = thirds(ir[:, 0]); _, Lr = thirds(ir[:, 1])
            fold = Lm - 10 * np.log10((10 ** (Ll / 10) + 10 ** (Lr / 10)) / 2)
            room["%s %s" % (rm, pt)] = {"early_db": 10 * math.log10(r80 / d), "early_want_db": rf["%s %s" % (rm, pt)]["want_db"], "c50_db": c50, "edt_s": edt(ir),
                                        "tail_ic_low": coherence(seg[:, 0], seg[:, 1], 30, 200), "tail_ic_high": coherence(seg[:, 0], seg[:, 1], 1000, 16000),
                                        "tail_colour_sd_db": float(np.std(cs - np.polyval(np.polyfit(np.arange(len(cs)), cs, 1), np.arange(len(cs))))),
                                        "tail_isolated_db": float(np.max((cs - tr)[1:-1])), "fold_db": [float(np.min(fold[2:])), float(np.max(fold[2:]))]}
            if pt == "audience":
                first = ir[:int(0.006 * FS)].mean(1); X = np.abs(np.fft.rfft(first, 1 << 15)); f = np.fft.rfftfreq(1 << 15, 1 / FS); s_ = (f > 250) & (f < 800)
                j = np.argmin(X[s_]); room["%s %s" % (rm, pt)]["floor_dip_hz"] = float(f[s_][j]); room["%s %s" % (rm, pt)]["floor_dip_db"] = float(20 * math.log10(X[s_][j] / np.median(X[(f > 200) & (f < 2000)])))
        # the ceiling by the lid's state, at the audience: 2-4 kHz in the ceiling's window against the direct's
        cl = {}
        for lid in ("open", "closed"):
            ir = C13.roomir("r13+lid12=%s+room=%s%s" % (lid, rm, AUD)).mean(1); Y = np.fft.rfft(ir); f = np.fft.rfftfreq(len(ir), 1 / FS); Y[(f < 2000) | (f > 4000)] = 0; y = np.fft.irfft(Y, len(ir))
            dl = [float(x.split()[3]) for x in open(os.path.join(C13.TABLES, "room_%s.txt" % rm)) if x.startswith("tap 3 1 ")][0]
            cl[lid] = 10 * math.log10(np.sum(y[int((dl - 0.0004) * FS):int((dl + 0.0004) * FS)] ** 2) / np.sum(y[:int(0.0004 * FS)] ** 2))
        room["%s ceiling" % rm] = cl
    me["room"] = room; save(); print("measures 4", flush=True)
    # 5: the lid's early decay at the bench with the room (BiVib 4.8 open, 2.9 closed, 3.7 removed), and a held note's settling
    me["lid_edt"] = {lid: LR.edt(C13.any_piano(BEST.replace("+lid12=open", "") + "+lid12=" + lid, [(0.0, 6.0, 60, 100)], 6.0), FS) for lid in ("open", "half", "closed", "removed")}
    me["lid_edt_no_room"] = {lid: LR.edt(C13.any_piano(BEST.replace("+lid12=open", "").replace("+room=studio", "") + "+lid12=" + lid, [(0.0, 6.0, 60, 100)], 6.0), FS) for lid in ("open", "closed", "removed")}
    def settle(m):
        x = C13.any_piano(m, ch, 5.0).mean(1); fr = int(0.1 * FS); lv = np.array([10 * math.log10(np.mean(x[i:i + fr] ** 2) + 1e-30) for i in range(int(1.5 * FS), int(4.5 * FS), fr)])
        return float(np.std(lv - np.polyval(np.polyfit(np.arange(len(lv)), lv, 1), np.arange(len(lv)))))
    me["settle_db"] = {"with_room": settle(BEST), "without_room": settle(BEST.replace("+room=studio", ""))}
    save(); print("measures 5", flush=True)
    # 6: costs, cumulative over the base, and the room alone
    ns_ = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C13.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns_) + "\n")
    exe = C13.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C13.full(m), str(FS), "10", path], check=True, capture_output=True, text=True, env=C13.env()).stdout)["work"] for _ in range(5))
    base = run(L["b13"]); me["cost"] = {"base_per_voice": base / 160}
    for nm in ("g1", "g2", "g3", "g4"): me["cost"][L[nm]] = (run(L[nm]) - base) / 10
    me["cost"]["room_alone"] = (run(L["g2"] + "+room=studio") - run(L["g2"])) / 10
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
