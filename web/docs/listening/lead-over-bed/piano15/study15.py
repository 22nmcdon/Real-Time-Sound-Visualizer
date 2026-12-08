"""Round 15's clips and measures (8 Dec): the re-voice anchored to round 13's brightness, the audience's treble, the knock's thump,
the room at half rate, and the pedal with the voice budget.

    python3 web/docs/listening/lead-over-bed/piano15/tone15.py      # each key's treble voiced again: tables/tone_t15.txt
    python3 web/docs/listening/lead-over-bed/piano15/anchor15.py    # the brightness anchored to round 13's: anchor15.json
    python3 web/docs/listening/lead-over-bed/piano15/study15.py     # voicings, clips, measures: results15.json (saved after each stage)
    python3 web/docs/listening/lead-over-bed/piano15/page15.py      # index.html

The base is round 14's best. The ladder, each rung voiced for loudness at the player on its own model: 1 the treble voiced again and
the whole keyboard's brightness anchored halfway between round 13's and round 14's at the player (the owner's); 2 the audience's treble (its high band's level and tilt) anchored
too; 3 the knock's thump (each key's sound under its fundamental trimmed as its neighbours are, and with the knock's board share
through the mean drive; the lighter hammer carried on from C6 to C8, extend15.py); 4 the studio's tail at half rate; 5 the pedal (continuous dampers, the sympathetic bank, una corda,
sostenuto) and a limit of 64 voices. Every measure is held to a known-wrong input first.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common15 as C15
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import study11b as S11B
import study11c as S11C
import study12 as S12
import lidrec11 as LR
import measures4 as M4
import study13 as S13
import voice15 as V15
F.C10 = C15; S10.C10 = C15; S10.H.C10 = C15; S11C.C11 = C15
C = C15.C; FS = C15.FS
A = json.load(open(os.path.join(HERE, "anchor15.json")))
H1 = "+tone=t15+bright=%.3f+warm=%.3f+ptilt=-10" % (A["bright"], A["warm"])
H2 = "+audg=%.3f+atilt=12" % A["audg"]
H3 = "+hr=lt15+lowmean"; H4 = "+rmdec=2"; H5 = "+ped15+bank15=2+bankl=0.25+bankfc=550+voices=64"
AUD = "+mic=audR"; NOROOM = "+-room=studio14+-rm14"
RES = os.path.join(HERE, "results15.json")
share40 = S13.share40
def phr(x):
    P = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return [10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())]
def t60(y):
    e = np.cumsum((y ** 2)[::-1])[::-1]; d = 10 * np.log10(e / e[0] + 1e-30); t = np.arange(len(d)) / FS; m = (d <= -5) & (d >= -25)
    return float(-60 / np.polyfit(t[m], d[m], 1)[0]) if m.sum() > 10 else None
def lev(x, a, b): return 10 * math.log10(np.mean(x[int(a * FS):int(b * FS)] ** 2) + 1e-30)
def thump(x, k):
    i = int(np.argmax(np.abs(x).max(1) > 0.05 * np.abs(x).max())); seg = x[i:i + int(0.03 * FS)].mean(1)
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / FS); f0 = 440 * 2 ** ((k - 69) / 12)
    return 10 * math.log10(P[(f > 40) & (f < 0.8 * f0)].sum() / P.sum() + 1e-30)
def steps(a): st = np.abs(np.diff(a)); return {"median": float(np.median(st)), "p95": float(np.percentile(st, 95)), "max": float(st.max())}
# ---- the nulls ----
_t = np.arange(8 * FS) / FS
assert abs(t60(np.exp(-_t * 6.91 / 5.0) * np.sin(2 * np.pi * 261.6 * _t)) - 5.0) < 0.1                    # a 5 s decay reads 5
_x = np.stack([np.sin(2 * np.pi * 3000 * _t[:FS])] * 2, 1); assert phr(_x)[0] > -0.1 and abs(phr(_x)[1] - 3000) < 20
_k = np.zeros((FS, 2)); _k[100:2500] = np.sin(2 * np.pi * 100 * np.arange(2400) / FS)[:, None]; assert thump(_k, 60) > -1   # a 100 Hz thump under C4 is all of it
_k[100:2500] = np.sin(2 * np.pi * 1000 * np.arange(2400) / FS)[:, None]; assert thump(_k, 60) < -20                         # and a 1 kHz tone none of it
assert steps(np.array([0.0, 3.0, 3.0]))["max"] == 3

def pedalled(notes):
    """Pedalled as a pianist would (legato pedalling): the pedal down 80 ms after the first chord, and at each new chord up as it is
    struck and down again 80 ms later; up as the last note ends."""
    on = sorted({round(n[0], 3) for n in notes}); ev = [("pedal", on[0] + 0.08, 1)]
    for t in on[1:]: ev += [("pedal", t, 0), ("pedal", t + 0.08, 1)]
    return ev + [("pedal", max(n[0] + n[1] for n in notes), 0)]
def figure(root, v): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    rungs = [("b15", "r15", "Base: round 14's best"), ("k1", "r15" + H1, "+ 1, re-voiced, the brightness halfway between round 13's and 14's"),
             ("k2", "r15" + H1 + H2, "+ 2, the audience's treble anchored"), ("k3", "r15" + H1 + H2 + H3, "+ 3, the knock's thump evened"),
             ("k4", "r15" + H1 + H2 + H3 + H4, "+ 4, the room's tail at half rate"), ("k5", "r15" + H1 + H2 + H3 + H4 + H5, "+ 5, the pedal and 64 voices: the best")]
    minus = [("m1", "r15" + H2 + H3 + H4 + H5, "The best without 1 (round 14's voicing)"), ("m2", "r15" + H1 + H3 + H4 + H5, "The best without 2 (round 14's audience)"),
             ("m3", "r15" + H1 + H2 + H4 + H5, "The best without 3 (the knock's thump as it was)"), ("m4", "r15" + H1 + H2 + H3 + H5, "The best without 4 (the tail at a third)"),
             ("m5", "r15" + H1 + H2 + H3 + H4, "The best without 5 (round 14's dampers, no pedal bank)")]
    C15.build()
    for nm, m, _ in rungs + minus:
        if nm != "b15" and not os.path.exists(os.path.join(C15.TABLES, "vt_%s.txt" % nm)): print("voiced", nm, V15.fit(m, nm), flush=True)
    L = {nm: m + "+vt=" + nm for nm, m, _ in rungs + minus}; BEST = L["k5"]; R14 = L["b15"]; R13 = "r14+vt=b14"
    R["rungs"] = [(nm, L[nm], lab) for nm, _, lab in rungs]; R["minus"] = [(nm, L[nm], lab) for nm, _, lab in minus]; R["anchor"] = A; save(); print("fits", flush=True)
    S7.C7.AUDIO = C15.AUDIO
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ns, secs = S10.middle_run(70)
    def put(cid, x, label, kind, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for nm, full, lab in R["rungs"]:
            put("la-%s-%s-ph" % (nm, pt), C15.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C15.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
            put("la-%s-%s-lows" % (nm, pt), C15.any_piano(full + mic, lo, lo_s), lab, "lows", "Low notes alone", -29)
            put("la-%s-%s-top" % (nm, pt), C15.any_piano(full + mic, tp, tp_s), lab, "top", "Top two octaves", -23)
        for nm, full, lab in R["minus"]:
            put("la-%s-%s-ph" % (nm, pt), C15.any_piano(full + mic, ph), lab, "alone", "The phrase", -23)
            put("la-%s-%s-mid" % (nm, pt), C15.any_piano(full + mic, ns, secs), lab, "midmf", "The middle, mf", -29)
        put("bl-r13-%s-ph" % pt, C15.any_piano(R13 + mic, ph), "Round 13's best", "alone", "The phrase", -23)
        save(); print("ladder clips", pt, flush=True)
    # the pedal's clips, at the player, on the best
    legato = [(0.45 * i, 0.55, k, 62 + (i % 3) * 4) for i, k in enumerate((60, 62, 64, 65, 67, 69, 71, 72, 71, 69, 67, 65, 64, 62, 60))]
    stacc = [(0.0, 0.6, 36, 85), (0.0, 0.6, 48, 80)] + [(0.8 + 0.4 * i, 0.12, k, 72) for i, k in enumerate((72, 76, 79, 76, 72, 67, 72, 76, 79, 84))]
    put("pd-ph-dry", C15.any_piano(BEST, ph), "The best, no pedal", "alone", "The phrase", -23)
    put("pd-ph-ped", C15.any_piano(BEST, ph, C.PHRASE_S, pedalled(ph)), "The best, pedalled", "alone", "The phrase, pedalled as a pianist would (down after each chord, up as the next is struck)", -23)
    put("pd-ph-ped-r14", C15.any_piano(L["m5"], ph, C.PHRASE_S, pedalled(ph)), "Round 14's dampers, pedalled", "alone", "The phrase, pedalled the same way, with round 14's on-off dampers and no pedal bank", -23)
    for lab, p in (("none", 0.0), ("half", 0.3), ("full", 1.0)):
        put("pd-leg-%s" % lab, C15.any_piano(BEST, legato, 8.5, [("pedal", 0.0, p)]), "Legato, pedal %s" % {"none": "up", "half": "at 0.3 (half)", "full": "down"}[lab], "alone", "A legato line, each note let go as the next sounds", -23)
    for lab, ped in (("normal", []), ("soft", [("soft", 0.0, 1)])):
        put("pd-uc-%s" % lab, C15.any_piano(BEST, ph, C.PHRASE_S, ped), "Una corda" if lab == "soft" else "Normal", "alone", "The phrase" + (" with the soft pedal down" if lab == "soft" else ""), -23)
    for lab, ped in (("off", []), ("on", [("sost", 0.3, 1), ("sost", 5.2, 0)])):
        put("pd-sost-%s" % lab, C15.any_piano(BEST, stacc, 5.5, ped), "Sostenuto" if lab == "on" else "No sostenuto", "alone", "A bass octave struck and let go, staccato above" + (" - the sostenuto pressed while the octave is held" if lab == "on" else ""), -23)
    # the owner's anchor by ear: the best with the brightness at round 14's level, the midpoint and round 13's, nothing else changed
    for lab in ("r14", "mid", "r13"):
        an = A["anchors"][lab]; m = BEST.replace(H1, "+tone=t15+bright=%.3f+warm=%.3f+ptilt=-10" % (an["bright"], an["warm"])).replace(H2, "+audg=%.3f+atilt=12" % an["audg"])
        for pt, mic in (("pl", ""), ("au", AUD)): put("an-%s-%s" % (lab, pt), C15.any_piano(m + mic, ph), lab, "alone", "The phrase", -23)
    vel = {}
    for reg, root in (("low", 48), ("mid", 60), ("top", 72)):
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for nm, m in (("r14", R14), ("best", BEST)):
                cid = "vel-%s-%s-%s" % (nm, reg, dyn)
                put(cid, C15.any_piano(m, figure(root, v), 3.0), ("Round 15's best" if nm == "best" else "Round 14's best") + ", %s" % dyn, "note", "%s register, velocity %d" % (reg, v), -23 if dyn == "ff" else -29 if dyn == "mf" else -35)
                vel[cid] = share40(C15.any_piano(m, [(0.0, 1.5, root, v)], 1.5))
    me["vel_share40"] = vel; save(); print("set clips", flush=True)
    # ---- measures ----
    # 1 and 2: the brightness by rung (the phrase and the middle at both points), round 14's darkening by its rung, the 4 kHz relation
    rl = json.load(open(os.path.join(LOB, "piano14", "results14.json"))); L14 = {n: f for n, f, _ in rl["rungs"]}
    me["r14_darkening"] = {n: {pt: {"phrase": phr(C15.any_piano(L14[n] + mic, ph)), "middle": phr(C15.any_piano(L14[n] + mic, ns, secs))} for pt, mic in (("player", ""), ("audience", AUD))} for n in ("b14", "h1", "h2", "h3")}
    me["brightness"] = {n: {pt: {"phrase": phr(C15.any_piano(m + mic, ph)), "middle": phr(C15.any_piano(m + mic, ns, secs))} for pt, mic in (("player", ""), ("audience", AUD))}
                        for n, m in [("r13", R13)] + [(nm, L[nm]) for nm, _, _ in rungs]}
    i4 = [i for i, c in enumerate(S12.TH) if round(c) == 4000][0]; i2 = [i for i, c in enumerate(S12.TH) if round(c) == 2000][0]; i8 = [i for i, c in enumerate(S12.TH) if round(c) == 8000][0]
    me["tilt"] = {}
    for n, m in [("r13", R13)] + [(nm, L[nm]) for nm, _, _ in rungs]:
        p = S12.tilt(C15.any_piano(m, ph)); a = S12.tilt(C15.any_piano(m + AUD, ph))
        me["tilt"][n] = {"player": [float(p[i2]), float(p[i4]), float(p[i8])], "audience": [float(a[i2]), float(a[i4]), float(a[i8])]}
    me["growth"] = {nm: {k: [share40(C15.any_piano(L[nm], [(0.0, 1.5, n, v)], 1.5)) for v in (45, 100)] for k, n in (("C3", 48), ("C4", 60), ("C5", 72))} for nm in ("b15", "k1", "k5")}
    B = json.load(open(os.path.join(HERE, "bivib14.json")))["open"]; keys = list(range(48, 84))
    me["growth_dist"] = {"bivib": [B["%d 100" % k]["share40"] - B["%d 45" % k]["share40"] for k in keys]}
    for nm in ("b15", "k5"): me["growth_dist"][nm] = [share40(C15.any_piano(L[nm], [(0.0, 1.5, k, 100)], 1.5)) - share40(C15.any_piano(L[nm], [(0.0, 1.5, k, 45)], 1.5)) for k in keys]
    me["neighbours"] = {"bivib": steps(np.array([B["%d 67" % k]["share0"] for k in keys]))}
    for nm in ("b15", "k1", "k5"):
        for lab, ex in (("board", "+-mic=playerR+-lid12=open+-hb=1200+-occ+solo=board"), ("player", ""), ("audience", AUD)):
            sh = np.array([LR.bright(C15.any_piano(L[nm] + ex, [(0.0, 1.5, k, 70)], 1.5), FS)[0] for k in keys]); me["neighbours"]["%s %s" % (nm, lab)] = dict(steps(sh), share=sh.tolist())
    save(); print("measures 1-2", flush=True)
    # 3: the knock's thump by key, C3 to C7, at 70: before (round 14's best) and the best; the knock alone, key to key
    kk = list(range(48, 97))
    me["thump"] = {nm: [thump(C15.any_piano(L[nm], [(0.0, 1.0, k, 70)], 1.0), k) for k in kk] for nm in ("b15", "k3", "k5")}
    def thump_abs(x, k):
        i = int(np.argmax(np.abs(x).max(1) > 0.05 * np.abs(x).max())); seg = x[i:i + int(0.03 * FS)].mean(1)
        P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / FS); f0 = 440 * 2 ** ((k - 69) / 12)
        return 10 * math.log10(P[(f > 40) & (f < 0.8 * f0)].sum() + 1e-30)
    # the thump's own level, key by key: every key voiced to one loudness, so this is what the ear sets beside its neighbours'
    me["thump_abs"] = {nm: [thump_abs(C15.any_piano(L[nm], [(0.0, 1.0, k, 70)], 1.0), k) for k in kk] for nm in ("b15", "k3", "k5")}
    me["knock_alone"] = [10 * math.log10((C15.any_piano(BEST + NOROOM + "+solo=knock", [(0.0, 0.5, k, 100)], 0.5) ** 2).mean(1)[:int(0.08 * FS)].sum() + 1e-30) for k in kk]
    save(); print("measures 3", flush=True)
    # 4: the room's tail, a third against half the rate, against section F
    def rir(m):
        exe = C15.build(); out = os.path.join(C15.BUILD, "rir-%d.f32" % os.getpid()); subprocess.run([exe, "roomir", C15.full(m), str(FS), "0.6", out], check=True, env=C15.env())
        a = np.fromfile(out, dtype=np.float32).astype(float).reshape(-1, 2); os.remove(out); return a
    me["room"] = {}
    for lab, ex in (("third", ""), ("half", H4)):
        for pt, mic in (("player", ""), ("audience", AUD)):
            ir = rir("r15+vt=b15" + ex + mic); seg = ir[int(0.02 * FS):int(0.08 * FS)]
            TH, Lb = S13.thirds(seg.mean(1)); cs = np.array([x for c, x in zip(TH, Lb) if 200 <= c <= 8000])
            me["room"]["%s %s" % (lab, pt)] = {"colour_sd": float(np.std(cs - np.polyval(np.polyfit(np.arange(len(cs)), cs, 1), np.arange(len(cs))))),
                                                "ic_low": S13.coherence(seg[:, 0], seg[:, 1], 30, 200), "ic_high": S13.coherence(seg[:, 0], seg[:, 1], 1000, 16000)}
    save(); print("measures 4", flush=True)
    # 5: the pedal - Lehtonen 2007 (held 8 s at 80, pedal up against down), part-pedalling's three stages (G2, G3), una corda, sostenuto
    me["lehtonen"] = {}
    for k in (36, 48, 60, 69, 84):
        off = t60(C15.any_piano(BEST, [(0.0, 8.0, k, 80)], 8.0, [("pedal", 0.0, 0)]).sum(1)); on = t60(C15.any_piano(BEST, [(0.0, 8.0, k, 80)], 8.0, [("pedal", 0.0, 1)]).sum(1))
        me["lehtonen"][str(k)] = {"off": off, "on": on}
    me["partpedal"] = {}
    for k in (43, 55):
        for p in (0.0, 0.2, 0.35, 0.5, 1.0):
            x = C15.piano15(BEST + NOROOM, [(0.0, 0.4, k, 110)], 4.0, [("pedal", 0.0, p)]).sum(1); fr = int(0.02 * FS)
            e = np.array([10 * math.log10(np.mean(x[i:i + fr] ** 2) + 1e-30) for i in range(0, len(x) - fr, fr)]); r = 20
            me["partpedal"]["%d %.2f" % (k, p)] = {"fall_first": float((e[r + 15] - e[r]) / 0.3), "fall_late": float((e[r + 100] - e[r + 50]) / 1.0), "tail_at_1.4": float(e[r + 50] - e[r])}
    uc = {}
    for lab, ped in (("normal", []), ("soft", [("soft", 0.0, 1)])):
        x = C15.piano15(BEST + NOROOM, [(0.1, 3.0, 60, 80)], 3.5, ped).sum(1); n = int(0.05 * FS)
        e = 20 * np.log10(np.sqrt((x[int(1.1 * FS):int(3.0 * FS)][:(int(1.9 * FS) // n) * n].reshape(-1, n) ** 2).mean(1)) + 1e-30); t = np.arange(len(e))
        uc[lab] = {"attack": lev(x, 0.1, 0.15), "aftersound": lev(x, 1.1, 3.0), "beating_sd": float(np.std(e - np.polyval(np.polyfit(t, e, 2), t)))}
    me["unacorda"] = uc
    so = {}
    sfix = [(0.0, 0.5, 36, 80), (1.0, 0.15, 60, 70), (1.5, 0.15, 64, 70), (2.0, 0.15, 67, 70)]   # C2 held and let go; three staccatos above
    for lab, ped in (("off", []), ("on", [("sost", 0.3, 1), ("sost", 4.0, 0)])):
        x = C15.piano15(BEST + NOROOM, sfix, 4.0, ped).sum(1)
        so[lab] = {"bass_at_2.5": lev(x, 2.5, 3.0), "staccato_fall": lev(x, 1.35, 1.45) - lev(x, 1.02, 1.12)}
    me["sostenuto"] = so
    save(); print("measures 5", flush=True)
    # checks by rung: evenness, the brightness check, mono, clicks (the pedal's too), body against treble
    me["evenness"] = {L[nm]: S10.evenness(L[nm], vels=(40, 64, 110)) for nm, _, _ in rungs + minus}
    me["muffle"] = {L[nm]: S11B.muffle(C15.any_piano, L[nm]) for nm, _, _ in rungs + minus}
    me["stereo"] = {}; me["clicks"] = {}; me["body_vs_treble"] = {}
    for nm, _, _ in rungs + minus:
        for pt, mic in (("player", ""), ("audience", AUD)):
            for cn, (notes, sc) in (("phrase", (ph, C.PHRASE_S)), ("top", (tp, tp_s))):
                x = C15.any_piano(L[nm] + mic, notes, sc); me["stereo"].setdefault(L[nm], {}).setdefault(pt, {})[cn] = {"mono_loss_db": M4.mono_loss(x), "corr": M4.corr(x)}
            me["body_vs_treble"].setdefault(L[nm], {})[pt] = S13.body_vs_treble(C15.any_piano(L[nm] + mic, ph))
        me["clicks"][L[nm]] = {"phrase": S7.clicks_of(C15.any_piano(L[nm], ph), ph), "top": S7.clicks_of(C15.any_piano(L[nm], tp, tp_s), tp)}
    chord = [(0.0, 0.8, k, 75) for k in (48, 55, 60, 64, 67)] + [(1.2, 0.3, k, 70) for k in (72, 76)]
    midnote = [("pedal", 0.3, 1), ("pedal", 0.6, 0), ("pedal", 1.0, 1), ("pedal", 1.4, 0.3), ("pedal", 1.8, 0)]
    dense = [(0.06 * i, 0.4, 36 + (i * 7) % 48, 60 + (i * 13) % 40) for i in range(80)]
    def ck(x, notes): return S7.clicks_of(x, notes)
    me["clicks_pedal"] = {"pedalled phrase": ck(C15.any_piano(BEST, ph, C.PHRASE_S, pedalled(ph)), ph),
                          "pedal pressed and let go mid-note": ck(C15.any_piano(BEST, chord, 2.5, midnote), chord),
                          "64 voices stolen (a dense pedalled passage)": ck(C15.any_piano(BEST.replace("voices=64", "voices=16"), dense, 6.0, [("pedal", 0.0, 1)]), dense)}
    save(); print("measures 6", flush=True)
    # costs: per rung over the base, and a pedalled passage at 16, 32 and 64 voices
    exe = C15.build()
    def cost(m, notes, secs_, peds=()):
        path = os.path.join(C15.BUILD, "cost15.txt"); open(path, "w").write("\n".join(["%r %r %d %d" % n for n in notes] + [" ".join(str(q) for q in p) for p in peds]) + "\n")
        return min(json.loads(subprocess.run([exe, "cost", C15.full(m), str(FS), str(secs_), path], check=True, capture_output=True, text=True, env=C15.env()).stdout)["work"] for _ in range(3)) / secs_
    held = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    base = cost(L["b15"], held, 10); me["cost"] = {"base_per_voice": base / 16}
    for nm in ("k1", "k2", "k3", "k4", "k5"): me["cost"][L[nm]] = cost(L[nm], held, 10) - base
    passage = [(0.05 * i, 1.2, 28 + (i * 5) % 64, 55 + (i * 11) % 50) for i in range(200)]
    me["cost_pedal"] = {str(v): cost(BEST.replace("voices=64", "voices=%d" % v), passage, 10.0, [("pedal", 0.0, 1)]) for v in (16, 32, 64)}
    me["cost_pedal"]["bank_alone"] = cost(BEST, held, 10, [("pedal", 0.0, 1)]) - cost(BEST.replace("+bank15=2", ""), held, 10, [("pedal", 0.0, 1)])
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
