"""Round 14's clips and measures (8 Dec): brightness with touch diagnosed and given a rung, the worst neighbouring keys, the studio alone.

    python3 web/docs/listening/lead-over-bed/piano14/diag14.py      # why brightness stopped growing: diag14.json
    python3 web/docs/listening/lead-over-bed/piano14/lighter14.py 0.89 0.71 0.52 lt14   # the lighter hammer: tables/hr_lt14.txt
    python3 web/docs/listening/lead-over-bed/piano14/tone14.py      # each key's treble voiced at the player: tables/tone_t14.txt
    python3 web/docs/listening/lead-over-bed/piano14/room14.py      # the studio's geometry, the floor from the upper face: tables/room_studio14.txt
    python3 web/docs/listening/lead-over-bed/piano14/study14.py     # voicings, clips, measures: results14.json (saved after each stage)
    python3 web/docs/listening/lead-over-bed/piano14/page14.py      # index.html

The base is round 13's best with its studio. The changes, as a ladder, each rung voiced at the player on its own model: 1 the hammer
lighter by register, its felt solved to keep each contact time; 2 the board heard near the bridge in the treble, the keyboard tuned
with stretched octaves (the undamped strings with it) and each key's treble voiced; 3 the studio made cheaper and corrected (the
ceiling, the floor, the fold) and the high band's side narrowed for mono. Every measure is held to a known-wrong input first.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common14 as C14
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import study11b as S11B
import study11c as S11C
import lidrec11 as LR
import measures4 as M4
import study13 as S13
F.C10 = C14; S10.C10 = C14; S10.H.C10 = C14; S11C.C11 = C14
C = C14.C; FS = C14.FS
H1, H2, H3 = "+hr=lt14", "+colo+tune14+tone=t14", "+room=studio14+rm14+hbw=0.3"
AUD = "+mic=audR"; NOR = "+-room=studio"
RES = os.path.join(HERE, "results14.json")
BIVIB40 = S13.BIVIB40
share40, thirds, coherence, edt = S13.share40, S13.thirds, S13.coherence, S13.edt
def band(ir, lo, hi):
    Y = np.fft.rfft(ir, axis=0); f = np.fft.rfftfreq(len(ir), 1 / FS); Y[(f < lo) | (f > hi)] = 0; return np.fft.irfft(Y, len(ir), axis=0)
def fold(ir):
    TH, Lm = thirds((ir[:, 0] + ir[:, 1]) / 2); _, Ll = thirds(ir[:, 0]); _, Lr = thirds(ir[:, 1]); return np.array(TH), Lm - 10 * np.log10((10 ** (Ll / 10) + 10 ** (Lr / 10)) / 2)
def steps(sh): st = np.abs(np.diff(sh)); return {"median": float(np.median(st)), "p95": float(np.percentile(st, 95)), "max": float(st.max())}
# ---- the nulls ----
_t = np.arange(FS) / FS; _same = np.stack([np.sin(2 * np.pi * 700 * _t)] * 2, 1)
assert abs(fold(_same)[1][2:]).max() < 0.01                                        # one signal in both channels folds to nothing
_q = np.stack([np.sin(2 * np.pi * 700 * _t), -np.sin(2 * np.pi * 700 * _t)], 1); assert fold(_q)[1][6] < -40   # antiphase folds away
assert steps(np.array([1.0, 1.0, 1.0]))["max"] == 0 and steps(np.array([0.0, 10.0]))["max"] == 10
_b = band(np.stack([np.sin(2 * np.pi * 3000 * _t), np.sin(2 * np.pi * 500 * _t)], 1), 2000, 4000)
assert np.sum(_b[:, 0] ** 2) > 0.9 * np.sum(np.sin(2 * np.pi * 3000 * _t) ** 2) and np.sum(_b[:, 1] ** 2) < 1e-6 * FS   # the band keeps 3 kHz, drops 500 Hz

def figure(root, v): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    rungs = [("b14", "r14", "Base: round 13's best, the studio"), ("h1", "r14" + H1, "+ 1, the hammer lighter by register"),
             ("h2", "r14" + H1 + H2, "+ 2, the treble even key to key"), ("h3", "r14" + H1 + H2 + H3, "+ 3, the studio corrected and mono: the best")]
    minus = [("z1", "r14" + H2 + H3, "The best without 1 (the hammer as it was)"), ("z2", "r14" + H1 + H3, "The best without 2 (the treble as it was)"),
             ("z3", "r14" + H1 + H2, "The best without 3 (round 13's studio and side)")]
    C14.build()
    for nm, m, _ in rungs + minus:
        if not os.path.exists(os.path.join(C14.TABLES, "vt_%s.txt" % nm)): F.fit_voicing(m, nm); print("voiced", nm, flush=True)
    L = {nm: m + "+vt=" + nm for nm, m, _ in rungs + minus}; BEST = L["h3"]
    R["rungs"] = [(nm, L[nm], lab) for nm, _, lab in rungs]; R["minus"] = [(nm, L[nm], lab) for nm, _, lab in minus]; save(); print("fits", flush=True)
    S7.C7.AUDIO = C14.AUDIO
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ns, secs = S10.middle_run(70)
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, full, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C14.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C14.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C14.any_piano(full + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C14.any_piano(full + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
        for nm, full, lab in R["minus"]:
            put("la-%s-%s-ph" % (nm, pt), C14.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C14.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
        save(); print("ladder clips", pt, flush=True)
    # 1's comparison by ear: one figure in each register at pp, mf and ff, with and without the lighter hammer, at the player; each
    # clip at its own loudness (the touch is the point), the share above 2 kHz from 40 ms of its root struck alone beside it
    vel = {}
    for reg, root in (("low", 48), ("mid", 60), ("top", 72)):
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for nm in ("z1", "h3"):
                cid = "vel-%s-%s-%s" % (nm, reg, dyn)
                if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])):
                    clips[cid] = S7.clip(cid, S7.safe(C14.any_piano(L[nm], figure(root, v), 3.0), -23 if dyn == "ff" else -29 if dyn == "mf" else -35),
                                         ("With" if nm == "h3" else "Without") + " the lighter hammer, %s" % dyn, "note", what="%s register, velocity %d" % (reg, v))
                vel[cid] = share40(C14.any_piano(L[nm], [(0.0, 1.5, root, v)], 1.5))
    me["vel_share40"] = vel; save(); print("velocity clips", flush=True)
    # ---- measures ----
    # 1: the map, the growth from 40 ms against BiVib's, C4's contact ratio
    me["map"] = {"v45": 0.25 * 28 ** (45 / 127), "v100": 0.25 * 28 ** (100 / 127), "v1": 0.25 * 28 ** (1 / 127), "v127": 0.25 * 28 ** (127 / 127)}
    me["growth"] = {nm: {k: [share40(C14.any_piano(L[nm], [(0.0, 1.5, n, v)], 1.5)) for v in (45, 100)] for k, n in (("C3", 48), ("C4", 60), ("C5", 72))} for nm in ("b14", "h1", "h3", "z1")}
    me["growth"]["bivib"] = {k: list(v) for k, v in BIVIB40.items()}
    def cratio(m):
        a, b = C14.probe(m, 60, 35)["contacts"][0], C14.probe(m, 60, 110)["contacts"][0]; return (a[1] - a[0]) / (b[1] - b[0])
    me["contact_ratio_c4"] = {nm: cratio(L[nm]) for nm in ("b14", "h1")}
    save(); print("measures 1", flush=True)
    # 2: neighbours above 2 kHz, C3 to B5, at the board, the player and the audience
    me["neighbours"] = {}
    for nm in ("b14", "h1", "h2", "h3"):
        for lab, ex in (("board", "+-mic=playerR+-lid12=open+-hb=1200+-occ+solo=board" + ("+-room=studio" if "room=studio14" not in L[nm] else "")), ("player", ""), ("audience", AUD)):
            m = L[nm] + ex
            if lab == "board" and "room=studio14" in m: m = m.replace("+room=studio14+rm14", "")
            sh = np.array([LR.bright(C14.any_piano(m, [(0.0, 1.5, k, 70)], 1.5), FS)[0] for k in range(48, 84)])
            me["neighbours"]["%s %s" % (nm, lab)] = dict(steps(sh), share=sh.tolist())
        save(); print("neighbours", nm, flush=True)
    # 3: evenness, the brightness check, the mono folds, clicks, body against treble
    me["evenness"] = {L[nm]: S10.evenness(L[nm], vels=(40, 64, 110)) for nm, _, _ in rungs + minus}
    me["muffle"] = {L[nm]: S11B.muffle(C14.any_piano, L[nm]) for nm, _, _ in rungs + minus}
    me["stereo"] = {}; me["clicks"] = {}; me["body_vs_treble"] = {}
    for nm, _, _ in rungs + minus:
        for pt, mic in (("player", ""), ("audience", AUD)):
            for cn, (notes, sc) in (("phrase", (ph, C.PHRASE_S)), ("top", (tp, tp_s))):
                x = C14.any_piano(L[nm] + mic, notes, sc); me["stereo"].setdefault(L[nm], {}).setdefault(pt, {})[cn] = {"mono_loss_db": M4.mono_loss(x), "corr": M4.corr(x)}
            me["body_vs_treble"].setdefault(L[nm], {})[pt] = S13.body_vs_treble(C14.any_piano(L[nm] + mic, ph))
        me["clicks"][L[nm]] = {"phrase": S7.clicks_of(C14.any_piano(L[nm], ph), ph), "top": S7.clicks_of(C14.any_piano(L[nm], tp, tp_s), tp),
                               "phrase_audience": S7.clicks_of(C14.any_piano(L[nm] + AUD, ph), ph)}
    save(); print("measures 3", flush=True)
    # 4: the studio against section F, round 13's and round 14's, from the listening point's response (the roomir verb)
    room = {}
    for tag, ex in (("13", "+room=studio"), ("14", "+room=studio14+rm14")):
        for pt, mic in (("player", ""), ("audience", AUD)):
            ir = C14.roomir("r14+lid12=open" + ex + mic); lid = C14.roomir("r14+lid12=open" + NOR + mic); e = (ir ** 2).sum(1)
            d, r80 = e[:int(0.0025 * FS)].sum(), e[int(0.0025 * FS):int(0.08 * FS)].sum()
            c50 = 10 * math.log10(e[:int(0.05 * FS)].sum() / (e[int(0.05 * FS):].sum() + 1e-30)); seg = ir[int(0.02 * FS):int(0.08 * FS)]
            TH, Lb = thirds(seg.mean(1)); cs = np.array([x for c, x in zip(TH, Lb) if 200 <= c <= 8000]); tr = np.convolve(cs, np.ones(3) / 3, mode="same")
            TF, fo = fold(ir); _, fl = fold(lid)
            x = {"early_db": 10 * math.log10(r80 / d), "c50_db": c50, "edt_s": edt(ir), "tail_ic_low": coherence(seg[:, 0], seg[:, 1], 30, 200),
                 "tail_ic_high": coherence(seg[:, 0], seg[:, 1], 1000, 16000), "tail_colour_sd_db": float(np.std(cs - np.polyval(np.polyfit(np.arange(len(cs)), cs, 1), np.arange(len(cs))))),
                 "tail_isolated_db": float(np.max((cs - tr)[1:-1])), "fold_db": [float(fo[2:].min()), float(fo[2:].max())], "fold_worst_hz": float(TF[2 + int(np.argmin(fo[2:]))]),
                 "lid_fold_db": float(fl[2:].min())}
            # the tail in band against round 13's, 40 to 80 ms (Room14's tail runs at a third of the rate, low-passed at 5.5 kHz)
            if tag == "14":
                a = C14.roomir("r14+lid12=open+room=studio" + mic)
                def bE(z, lo_, hi_):
                    q = z[int(0.04 * FS):int(0.08 * FS)]; X = np.abs(np.fft.rfft(q, axis=0)) ** 2; f = np.fft.rfftfreq(len(q), 1 / FS); return X[(f >= lo_) & (f < hi_)].sum()
                x["tail_vs_13_db"] = {"%d-%d" % b: 10 * math.log10(bE(ir, *b) / bE(a, *b)) for b in ((200, 1000), (1000, 4000), (4000, 8000))}
            if pt == "audience":
                first = ir[:int(0.006 * FS)].mean(1); X = np.abs(np.fft.rfft(first, 1 << 15)); f = np.fft.rfftfreq(1 << 15, 1 / FS); s_ = (f > 250) & (f < 800)
                j = np.argmin(X[s_]); x["floor_dip_hz"] = float(f[s_][j]); x["floor_dip_db"] = float(20 * math.log10(X[s_][j] / np.median(X[(f > 200) & (f < 2000)])))
            room["%s %s" % (tag, pt)] = x
        # the ceiling tap alone (the room's other parts silenced: rmcls=1, Room14 only) at the audience, 2-4 kHz, against the direct
        # sound with the lid's (0 to 4 ms of the response without the room), and its own level open and closed
        if tag == "14":
            cl = {}
            for lid in ("open", "closed"):
                dd = band(C14.roomir("r14+lid12=%s%s%s" % (lid, NOR, AUD)), 2000, 4000)
                r = band(C14.roomir("r14+lid12=%s+room=studio14+rm14+rmcls=1%s" % (lid, AUD)), 2000, 4000) - dd
                cl[lid] = {"vs_direct_db": 10 * math.log10((r ** 2).sum() / (dd[:int(0.004 * FS)] ** 2).sum()), "abs_db": 10 * math.log10((r ** 2).sum())}
            room["14 ceiling"] = cl
    me["room"] = room; save(); print("measures 4", flush=True)
    def settle(m):
        x = C14.any_piano(m, [(0.0, 3.0, k, 75) for k in (48, 55, 60, 64, 67, 72)], 5.0).mean(1); fr = int(0.1 * FS)
        lv = np.array([10 * math.log10(np.mean(x[i:i + fr] ** 2) + 1e-30) for i in range(int(1.5 * FS), int(4.5 * FS), fr)])
        return float(np.std(lv - np.polyval(np.polyfit(np.arange(len(lv)), lv, 1), np.arange(len(lv)))))
    me["settle_db"] = {"with_room": settle(BEST), "without_room": settle(BEST.replace("+room=studio14+rm14", "+-room=studio"))}
    save(); print("measures 5", flush=True)
    # 6: costs, cumulative over the base, and each room alone
    ns_ = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C14.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns_) + "\n")
    exe = C14.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C14.full(m), str(FS), "10", path], check=True, capture_output=True, text=True, env=C14.env()).stdout)["work"] for _ in range(5))
    noroom = run(L["b14"] + NOR); base = run(L["b14"]); me["cost"] = {"base_per_voice": noroom / 160}
    for nm in ("h1", "h2", "h3"): me["cost"][L[nm]] = (run(L[nm]) - base) / 10
    me["cost"]["room13_alone"] = (base - noroom) / 10
    me["cost"]["room14_alone"] = (run(L["b14"] + "+room=studio14+rm14") - noroom) / 10
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
