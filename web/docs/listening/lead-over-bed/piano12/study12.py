"""Round 12's fits, clips and measures (8 Dec): the board's high band and the player's seat, the lid rebuilt, the knock by key.

    python3 web/docs/listening/lead-over-bed/piano12/diag12.py      # (a) why the player was dark: diag12.json
    python3 web/docs/listening/lead-over-bed/piano12/lidfit12.py    # the closed lid's cavity fitted to BiVib's ratio: tables/lid12_*
    python3 web/docs/listening/lead-over-bed/piano12/study12.py     # voicings, clips, measures: results12.json (saved after each stage)
    python3 web/docs/listening/lead-over-bed/piano12/page12.py      # index.html

The base is round 11's best with the owner's answers (common12.py). The changes are heard as a ladder - base, +1, +1+2, +1+2+3 (the
best) - and the best with each taken out, each rung voiced on its own model (fit10.py's method); then the lid's four states and the
knock as one tap against by key, on the best. Every measure is held to a known-wrong input first.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import study11b as S11B
import study11c as S11C
import lidrec11 as LR
import measures4 as M4
import measures5 as M5
F.C10 = C12; S10.C10 = C12; S10.H.C10 = C12; S11C.C11 = C12
C = C12.C; FS = C12.FS
KK = "+kk=%.2f" % json.load(open(os.path.join(HERE, "kkcal12.json")))["kk_db"]   # the knock by key matched to the old knock's low band at the owner's -20 dB (kkcal12.py)
ONE = "+hb=1200+occ"; TWO = "+lid12=open"; THREE = KK
TH = [1000 * 2 ** (i / 3) for i in range(-6, 10)]
RES = os.path.join(HERE, "results12.json")

def thirds(x, t=None):
    if t: x = x[:int(t * FS)]
    X = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return np.array([10 * math.log10(X[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-30) for c in TH])
def tilt(x):
    L = thirds(x); return L - L[[i for i, c in enumerate(TH) if 700 < c < 1300]].mean()
def octaves(x):
    X = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    return {b: 10 * math.log10(X[(f >= b / 2 ** 0.5) & (f < b * 2 ** 0.5)].sum() + 1e-30) for b in (63, 125, 250, 500, 1000, 2000, 4000, 8000)}
def t60(ir, band):
    # a Gaussian band a third of an octave wide (a brick wall rings in time and reads a decay twice as long: the null below caught it)
    Y = np.fft.rfft(ir, 1 << 16); f = np.fft.rfftfreq(1 << 16, 1 / FS); Y *= np.exp(-0.5 * (np.log2(np.maximum(f, 1e-9) / band) / (1 / 6)) ** 2)
    y = np.fft.irfft(Y, 1 << 16)[:len(ir)]; e = (y ** 2)[::-1].cumsum()[::-1]; d = 10 * np.log10(e / e[0] + 1e-30)
    i5, i25 = int(np.argmax(d < -5)), int(np.argmax(d < -25)); return 3 * (i25 - i5) / FS if i25 > i5 else None
def spec(y, t=0.1):
    n = int(t * FS); X = np.abs(np.fft.rfft(y[:n] * np.hanning(n), 8 * n)); return np.fft.rfftfreq(8 * n, 1 / FS), 20 * np.log10(X + 1e-20)
def env(y, ms=2.0):
    k = int(ms * 1e-3 * FS); return np.sqrt(np.convolve(y ** 2, np.ones(k) / k, "same"))
def chord(): return [(0.0, 3.0, k, 75) for k in (48, 55, 60, 64, 67, 72)], 3.5

# ---- the nulls ----
_ir = np.zeros(FS); _t = np.arange(FS) / FS; _ir[:] = np.exp(-_t * 6.91 / 0.2) * np.sin(2 * np.pi * 150 * _t)
assert abs(t60(_ir, 150) - 0.2) < 0.02, t60(_ir, 150)                          # a 0.2 s decay reads 0.2 s
_w = tilt(np.stack([np.random.default_rng(2).standard_normal(4 * FS)] * 2, 1))
assert abs(_w[-1] - 10 * math.log10(TH[-1] / 1000)) < 1.5, _w[-1]            # white noise rises 3 dB an octave in third octaves, against 1 kHz
_x = np.stack([np.sin(2 * np.pi * 440 * _t)] * 2, 1)
assert tilt(_x).max() > 30                                                     # a tone is not flat

def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    fits = R.setdefault("fits", {}); me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    rungs = [("b12", "r12", "Base: round 11's best, the owner's answers"), ("h1", "r12" + ONE, "+ 1, the board's high band and the player's seat"),
             ("h2", "r12" + ONE + TWO, "+ 2, the lid rebuilt"), ("h3", "r12" + ONE + TWO + THREE, "+ 3, the knock by key: the best")]
    minus = [("x1", "r12" + TWO + THREE, "The best without 1 (round 11's treble at the player)"), ("x2", "r12" + ONE + THREE, "The best without 2 (round 11's lid)"),
             ("h2", "r12" + ONE + TWO, "The best without 3 (one tap, round 11's knock)")]
    for nm, m, _ in rungs + minus:
        if not os.path.exists(os.path.join(C12.TABLES, "vt_%s.txt" % nm)): fits[nm] = F.fit_voicing(m, nm)
    L = {nm: m + "+vt=" + nm for nm, m, _ in rungs + minus}; BEST = L["h3"]
    R["rungs"] = [(nm, L[nm], lab) for nm, _, lab in rungs]; R["minus"] = [(nm, L[nm], lab) for nm, _, lab in minus]; save(); print("fits", flush=True)
    S7.C7.AUDIO = C12.AUDIO
    ph = C.phrase(); lo, lo_s = S7.lows(); tp, tp_s = S8.top_passage(); ch, ch_s = chord()
    def put(cid, x, label, kind, what, target): clips[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    # The ladder and the best less each, on the phrase, the middle at mf, the low notes and the top passage.
    for nm, full, lab in R["rungs"] + R["minus"][:2]:
        ns, secs = S10.middle_run(70)
        put("la-%s-ph" % nm, C12.any_piano(full, ph), lab, "alone", "The phrase", -23)
        put("la-%s-mid" % nm, C12.any_piano(full, ns, secs), lab, "midmf", "The middle, mf", -29)
        put("la-%s-lows" % nm, C12.any_piano(full, lo, lo_s), lab, "lows", "Low notes alone", -29)
        put("la-%s-top" % nm, C12.any_piano(full, tp, tp_s), lab, "top", "Top two octaves", -23)
    save(); print("ladder clips", flush=True)
    # The lid's four states on the best, at the player and at the audience (the audience's point with the high band, its directivity 0 dB).
    LIDS = ("open", "half", "closed", "removed")
    for pt, mic in (("player", ""), ("audience", "+mic=audR")):
        for lid in LIDS:
            m = BEST.replace("+lid12=open", "+lid12=" + lid) + mic
            put("lid-%s-%s-ph" % (pt, lid), C12.any_piano(m, ph), "%s, lid %s" % (pt.capitalize(), lid), "alone", "The phrase", -23)
            put("lid-%s-%s-ch" % (pt, lid), C12.any_piano(m, ch, ch_s), "%s, lid %s" % (pt.capitalize(), lid), "chord", "A held chord, C3 to C5", -23)
    # The knock: one identical tap (round 11's knock board at -20 dB, on the best's other changes) against by key, on the middle run.
    ns, secs = S10.middle_run(70)
    put("kn-tap-mid", C12.any_piano(L["h2"], ns, secs), "One tap (round 11's knock at -20 dB)", "midmf", "The middle, mf", -29)
    put("kn-key-mid", C12.any_piano(BEST, ns, secs), "By key (the best)", "midmf", "The middle, mf", -29)
    save(); print("set clips", flush=True)
    # ---- measures ----
    # 1: player against audience, in tilts against 1 kHz on the phrase, for the base and the best (the research's window).
    pa = {}
    for nm in ("b12", "h1", "h3"):
        mp = L[nm]; ma = mp.replace("+mic=playerR", "") + "+mic=audR"
        d = tilt(C12.any_piano(mp, ph)) - tilt(C12.any_piano(ma, ph)); pa[nm] = {str(round(c)): float(d[i]) for i, c in enumerate(TH)}
    me["player_vs_audience"] = pa
    me["muffle"] = {L[nm]: S11B.muffle(C12.any_piano, L[nm]) for nm, _, _ in rungs + minus}
    me["bench"] = {L[nm]: {"%s %d" % (k, v): LR.bright(C12.any_piano(L[nm], [(0.0, 1.5, n, v)], 1.5), FS)[0] for k, n in (("C3", 48), ("C4", 60), ("C5", 72)) for v in (45, 100)}
                   for nm in ("b12", "h1", "h3")}
    me["evenness"] = {L[nm]: S10.evenness(L[nm], vels=(40, 64, 110)) for nm, _, _ in rungs + minus}
    me["stereo"] = {}
    for nm, _, _ in rungs + minus:
        for cn, (notes, secs) in (("phrase", (ph, C.PHRASE_S)), ("top", (tp, tp_s))):
            x = C12.any_piano(L[nm], notes, secs); me["stereo"].setdefault(L[nm], {})[cn] = {"corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    save(); print("measures 1", flush=True)
    # 2: the lid's tests.
    lt = {}
    oa = octaves(C12.any_piano(BEST + "+mic=audR", ch, ch_s)); ca = octaves(C12.any_piano(BEST.replace("+lid12=open", "+lid12=closed") + "+mic=audR", ch, ch_s))
    lt["aud_open_minus_closed"] = {str(b): oa[b] - ca[b] for b in oa}
    lt["level_closed_minus_open_lufs"] = {pt: C.lufs(C12.any_piano(BEST.replace("+lid12=open", "+lid12=closed") + mic, ph)) - C.lufs(C12.any_piano(BEST + mic, ph))
                                          for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    # the cavity's tail: the closed lid's response after its first 5 ms (the leak's shelf and the underside are over by then)
    lt["tail_t60_s"] = {pt: {str(b): t60(C12.lidir(BEST.replace("+lid12=open", "+lid12=closed") + mic)[int(0.005 * FS):], b) for b in (150, 800)} for pt, mic in (("player", ""), ("audience", "+mic=audR"))}
    pol = thirds(C12.any_piano(BEST, ph))
    lt["player_treble"] = {lid: {str(round(c)): float(thirds(C12.any_piano(BEST.replace("+lid12=open", "+lid12=" + lid), ph))[i] - pol[i]) for i, c in enumerate(TH) if c > 1500}
                           for lid in ("half", "closed", "removed")}
    lt["fit"] = json.load(open(os.path.join(HERE, "lidfit12.json")))
    me["lid"] = lt; save(); print("measures 2", flush=True)
    # 3: the knock's tests, by key against round 11's tap (the null comparator: one tap on every key).
    kt = {}
    for nm, m in (("tap", L["h2"]), ("key", BEST)):
        ask, keane, nb, em = {}, {}, [], {}
        for k in (48, 60, 72):
            for v in (35, 70, 110):
                f, S = spec(C12.any_piano(m + "+kn=-300" if nm == "tap" else m.replace(KK, ""), [(0.0, 1.5, k, v)], 1.5).sum(1))
                _, Q = spec(C12.any_piano(m + "+solo=knock", [(0.0, 1.5, k, v)], 1.5).sum(1)); ask["%d-%d" % (k, v)] = float(S.max() - Q.max())
        # Keane: the knock alone's broadband shape over a note's first 100 ms, its slope over 800 Hz (dB an octave) and its spread under
        sh = []
        for k in range(55, 67):
            f, Q = spec(C12.any_piano(m + "+solo=knock", [(0.0, 1.5, k, 70)], 1.5).sum(1)); sh.append(Q)
        Qm = np.mean(sh, axis=0); band = lambda a, b: float(np.mean(Qm[(f >= a) & (f < b)]))
        keane = {"slope_db_oct_800_3200": (band(2800, 3600) - band(700, 900)) / 2, "spread_db_100_800": float(np.std([band(100 * 2 ** (i / 2), 100 * 2 ** ((i + 1) / 2)) for i in range(6)]))}
        # neighbours: third octaves 50 Hz to 1 kHz of the knock alone, adjacent keys, the RMS difference about its mean
        th = lambda y: np.array([10 * math.log10(np.sum(np.abs(np.fft.rfft(y[:int(0.1 * FS)] * np.hanning(int(0.1 * FS)))) ** 2 *
                                 ((np.fft.rfftfreq(int(0.1 * FS), 1 / FS) >= c * 2 ** (-1 / 6)) & (np.fft.rfftfreq(int(0.1 * FS), 1 / FS) < c * 2 ** (1 / 6)))) + 1e-30)
                                 for c in [50 * 2 ** (i / 3) for i in range(14)]])
        ys = {k: th(C12.any_piano(m + "+solo=knock", [(0.0, 1.5, k, 70)], 1.5).sum(1)) for k in range(55, 68)}
        for k in range(55, 67):
            d = ys[k + 1] - ys[k]; nb.append({"rms_db": float(np.std(d)), "mean_db": float(np.mean(d))})
        # treble emergence: C7 and C8, the time from onset until the strings (no knock) pass the knock alone, 2 ms envelopes
        for k in (96, 108):
            s_ = env(C12.any_piano(m + "+kn=-300" if nm == "tap" else m.replace(KK, ""), [(0.0, 1.0, k, 70)], 1.0).sum(1))
            q_ = env(C12.any_piano(m + "+solo=knock", [(0.0, 1.0, k, 70)], 1.0).sum(1)); i0 = int(np.argmax(np.maximum(s_, q_) > 1e-6))
            j = np.argmax(s_[i0:] > q_[i0:]); em[str(k)] = 1000 * float(j) / FS
        kt[nm] = {"askenfelt_db": ask, "keane": keane, "neighbours": nb, "emergence_ms": em}
    me["knock"] = kt
    me["thump"] = {nm: S11C.thump(m) for nm, m in (("tap", L["h2"]), ("key", BEST))}
    save(); print("measures 3", flush=True)
    me["clicks"] = {}
    for nm, _, _ in rungs + minus:
        me["clicks"][L[nm]] = {"phrase": S7.clicks_of(C12.any_piano(L[nm], ph), ph), "top": S7.clicks_of(C12.any_piano(L[nm], tp, tp_s), tp)}
    ns_ = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C12.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns_) + "\n")
    exe = C12.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C12.full(m), str(FS), "10", path], check=True, capture_output=True, text=True, env=C12.env()).stdout)["work"] for _ in range(3))
    base = run(L["b12"]); me["cost"] = {"base_per_voice": base / 160}
    for nm in ("h1", "h2", "h3"): me["cost"][L[nm]] = (run(L[nm]) - base) / 10
    save(); print("done", flush=True)

if __name__ == "__main__":
    main()
