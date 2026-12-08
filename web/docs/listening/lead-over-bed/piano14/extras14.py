"""Round 14's additions (the parent's A to E after two outside reviews), measure only: nothing here changes the model.

    python3 web/docs/listening/lead-over-bed/piano14/extras14.py [stage ...]     # extras14.json; stages a2 a3 b d e (default all)

a2  the contact oversampled: the whole model at 96 kHz (two times, a superset of oversampling the contact alone), C4 struck at fixed
    speeds to 7 m/s, the hammer's force and the bridge's share above 2 kHz against 48 kHz; and where the growth goes at 3.5 to 5 m/s.
a3  the phantom partials' part in the share above 2 kHz from 40 ms, at velocity 45 and 100, C3 C4 C5 (the best with and without).
b   the worst 5 per cent of neighbouring pairs, C3 to B5, at the board, the player and the audience: for each, the third octave over
    2 kHz that differs most between the two keys, the partial there, and the structures within a key of it (the scale breaks, the
    hammer tables' joins, the darker bass's ends, the 1.1 to 3 kHz blend).
d   the lid at the bench, band by band: the model's open, closed and removed at the player, C1 to C8 at 45 and 100, third octaves
    over the first 300 ms, closed less open and removed less open (BiVib's, from bivib14.json, beside them in the page).
e   the mono loss of the top passage, part by part (the room, the high band's side, the lid), at both points; and the player's
    4 kHz against the audience's (round 12's -3.9 dB, the research's -5 to -12), part by part (the player's high band 6 dB under, the
    occlusion).
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common14 as C14
import lidrec11 as LR
import measures4 as M4
import study8 as S8
import study12 as S12
import study13 as S13
FS = C14.FS; OUT = os.path.join(HERE, "extras14.json"); RES = os.path.join(HERE, "results14.json")
AUD = "+mic=audR"
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NAMES[k % 12] + str(k // 12 - 1)
def win(n): w = np.ones(n); m = n // 4; w[-m:] = np.hanning(2 * m)[m:]; return w
def share(x, fs):
    n = len(x); P = np.abs(np.fft.rfft(x * win(n))) ** 2; f = np.fft.rfftfreq(n, 1 / fs); return 10 * math.log10(P[f > 2000].sum() / P.sum() + 1e-30)
TH = [1000 * 2 ** (i / 3) for i in range(3, 13)]   # 2 kHz to 16 kHz
def thirds(x, t=0.3):
    i = LR.onset(x, FS); seg = x[i:i + int(t * FS)]; n = len(seg); P = (np.abs(np.fft.rfft(seg * np.hanning(n)[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(n, 1 / FS)
    return np.array([10 * math.log10(P[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-30) for c in TH])
# structures by key: (key where it starts, what)
BREAKS = [(31, "one string to two (A#1/B1)"), (49, "two strings to three, wound to plain (C3/C#3)"), (48, "the occlusion's bass and middle buses (B2/C3)"),
          (84, "the occlusion's middle and treble buses; the research hammer ends (B5/C6)"), (36, "the darker bass's lower end (C2)"), (60, "the darker bass's upper end; Rigaud's B starts (C4)"),
          (43, "the lighter hammer eases in (G2)"), (48, "the lighter hammer's C3 point"), (60, "the lighter hammer's C4 point"), (72, "the lighter hammer's C5 point")]
# the nulls
assert abs(share(np.sin(2 * np.pi * 3000 * np.arange(4800) / 48000), 48000)) < 0.1
_t = np.arange(FS) / FS; _a = np.stack([np.sin(2 * np.pi * 2520 * _t)] * 2, 1); assert int(np.argmax(thirds(_a))) == 1   # 2.5 kHz lands in its band

def probe2(model, key, vel, fs):
    exe = C14.build(); out = os.path.join(C14.BUILD, "probe2x-%d.f32" % os.getpid())
    subprocess.run([exe, "probe2", C14.full(model), str(fs), str(key), str(vel), out], check=True, capture_output=True, env=C14.env())
    a = np.fromfile(out, dtype=np.float32).astype(np.float64).reshape(-1, 4); os.remove(out); return a[:, :3].sum(1), a[:, 3]

def main(stages):
    X = json.load(open(OUT)) if os.path.exists(OUT) else {}
    def save(): json.dump(X, open(OUT, "w"), indent=1)
    R = json.load(open(RES)); L = {n: f for n, f, _ in R["rungs"] + R["minus"]}; BEST = L["h3"]
    if "a2" in stages:
        a = {}
        for hr in ("bs1", "lt14"):
            for fs in (48000, 96000):
                row = {}
                for s in (0.8, 1.8, 3.5, 4.0, 5.0, 7.0):
                    F, y = probe2("r14+vt=g4+-room=studio+hr=%s+spd=%g" % (hr, s), 60, 80, fs)
                    row[str(s)] = {"force": share(F[:int(0.06 * fs)], fs), "bridge": share(y[:int(0.3 * fs)], fs)}
                a["%s %d" % (hr, fs)] = row; print("a2", hr, fs, {k: round(v["force"], 1) for k, v in row.items()}, flush=True)
        X["a2"] = a; save()
    if "a3" in stages:
        a = {}
        for k, n in (("C3", 48), ("C4", 60), ("C5", 72)):
            for v in (45, 100):
                w = S13.share40(C14.any_piano(BEST, [(0.0, 1.5, n, v)], 1.5)); wo = S13.share40(C14.any_piano(BEST + "+-phantom", [(0.0, 1.5, n, v)], 1.5))
                a["%s %d" % (k, v)] = {"with": w, "without": wo}
        X["a3"] = a; save(); print("a3", flush=True)
    if "b" in stages:
        b = {}
        for rung in ("b14", "h3"):
            for pt, ex in (("board", "+-mic=playerR+-lid12=open+-hb=1200+-occ+solo=board"), ("player", ""), ("audience", AUD)):
                m = L[rung] + ex
                if pt == "board": m = m.replace("+room=studio14+rm14", "")
                sh = np.array(R["measures"]["neighbours"]["%s %s" % (rung, pt)]["share"]); st = np.abs(np.diff(sh)); cut = np.percentile(st, 95)
                rows = []
                for i in [j for j in range(len(st)) if st[j] >= cut]:
                    k = 48 + i; ta = thirds(C14.any_piano(m, [(0.0, 1.5, k, 70)], 1.5)); tb = thirds(C14.any_piano(m, [(0.0, 1.5, k + 1, 70)], 1.5))
                    # the band carrying the step: the largest difference among the bands that hold the louder key's energy over 2 kHz
                    top = np.maximum(ta, tb); live = top > top.max() - 20; d = np.where(live, tb - ta, 0); j = int(np.argmax(np.abs(d)))
                    f0 = 440 * 2 ** ((k - 69) / 12)
                    near = sorted({w for q, w in BREAKS if abs(q - k) <= 1 or abs(q - (k + 1)) <= 1})
                    rows.append({"pair": "%s-%s" % (nm(k), nm(k + 1)), "step_db": float(sh[i + 1] - sh[i]), "band_hz": TH[j], "band_diff_db": float(d[j]),
                                 "partial": TH[j] / f0, "above_3k": TH[j] > 3000, "near": near})
                b["%s %s" % (rung, pt)] = rows; print("b", rung, pt, [(r["pair"], round(r["step_db"], 1), round(r["band_hz"])) for r in rows], flush=True)
        X["b"] = b; save()
    if "d" in stages:
        d = {}
        for lid in ("open", "closed", "removed"):
            m = BEST.replace("+lid12=open", "") + "+lid12=" + lid
            d[lid] = {"%d %d" % (k, v): LR.thirds(C14.any_piano(m, [(0.0, 1.5, k, v)], 1.5), FS, 0.3) for k in range(24, 109, 12) for v in (45, 100)}
        X["d"] = {"bands": LR.TH, "model": d}; save(); print("d", flush=True)
    if "e" in stages:
        tp, tp_s = S8.top_passage(); ph = C14.C.phrase()
        nr = BEST.replace("+room=studio14+rm14", "+-room=studio")
        parts = {"the best": BEST, "no room": nr, "the high band's side at nought": BEST.replace("+hbw=0.3", "+hbw=0"), "no lid": BEST + "+-lid12=open",
                 "no room, side nought": nr.replace("+hbw=0.3", "+hbw=0")}
        e = {}
        for pt, mic in (("player", ""), ("audience", AUD)):
            for lab, m in parts.items():
                x = C14.any_piano(m + mic, tp, tp_s); e.setdefault(pt, {})[lab] = {"mono_loss_db": M4.mono_loss(x), "corr": M4.corr(x)}
        pv = {}
        for lab, ex in (("the best", ""), ("no occlusion", "+-occ"), ("the player's high band not under", "+hbd=0"), ("neither", "+-occ+hbd=0"), ("round 13's best", None)):
            mp = (BEST + ex) if ex is not None else L["b14"]; ma = ((BEST) if ex is not None else L["b14"]) + AUD
            dd = S12.tilt(C14.any_piano(mp, ph)) - S12.tilt(C14.any_piano(ma, ph)); pv[lab] = {str(round(c)): float(dd[i]) for i, c in enumerate(S12.TH)}
        i4 = [i for i, c_ in enumerate(S12.TH) if round(c_) == 4000][0]
        aud4k = {n: float(S12.tilt(C14.any_piano(L[n] + AUD, ph))[i4]) for n in ("b14", "h1", "h2", "h3")}   # the audience's 4 kHz against its 1 kHz, by rung
        X["e"] = {"mono_top": e, "player_vs_audience": pv, "aud4k": aud4k}; save(); print("e", aud4k, flush=True)

if __name__ == "__main__":
    main(sys.argv[1:] or ["a2", "a3", "b", "d", "e"])
