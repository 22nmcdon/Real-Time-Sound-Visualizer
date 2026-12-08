"""Round 11's fits, clips, measures and costs (7 Dec): the knock's level, and how the sound reaches the listener.

    python3 web/docs/listening/lead-over-bed/piano11/plate11.py     # the listening points' weights: tables/mic_*.txt
    python3 web/docs/listening/lead-over-bed/piano11/study11.py     # voicings, clips, measures: results11.json
    python3 web/docs/listening/lead-over-bed/piano11/page11.py      # index.html

The base is round 10's 6R at rank 24 (the owner heard no difference at 32), voiced across touch on its own model. A change
that moves evenness is voiced on its own model (fit10.py's method); the knock levels, the lid and the knock's placing are
heard on the base's voicing. Matched as before. Each measure is held to a known-wrong input first.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common11 as C11
import fit10 as F
import study10 as S10
import study7 as S7
import study8 as S8
import measures4 as M4
import measures5 as M5
F.C10 = C11; S10.C10 = C11; S10.H.C10 = C11          # the earlier rounds' fits and measures, run on this renderer
C = C11.C; FS = C11.FS

def pedal_passage():
    """A held chord under the pedal, released; short notes without it; another chord, pedalled and let go: the releases and
    the dampers that Fletcher's jury heard."""
    ns = [(0.0, 1.2, k, 72) for k in (48, 52, 55, 60)] + [(1.9 + 0.3 * i, 0.12, k, 80) for i, k in enumerate((67, 69, 71, 72, 74, 76))]
    ns += [(4.0, 1.0, k, 85) for k in (41, 53, 57, 60, 65)]
    return ns, [(0.05, 1), (1.5, 0), (4.05, 1), (5.4, 0)], 6.8

def note(m, k, v=80, s=1.5): return C11.any_piano(m, [(0.0, s, int(k), int(v))], s)
def bands(x, lo=63, hi=12500):
    """Third-octave levels of a signal's mono sum, dB."""
    y = x.mean(1) if x.ndim == 2 else x; Y = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2; f = np.fft.rfftfreq(len(y), 1 / FS)
    out = {}
    for i in range(-13, 11):
        fc = 1000 * 2 ** (i / 3)
        if lo <= fc <= hi: out[round(fc)] = 10 * math.log10(Y[(f >= fc * 2 ** (-1 / 6)) & (f < fc * 2 ** (1 / 6))].sum() + 1e-30)
    return out
def coherence(x, n=4096):
    """Magnitude coherence of left and right in third-octave bands (Welch, Hann, half overlap)."""
    L, R = x[:, 0], x[:, 1]; w = np.hanning(n); Sll = Srr = Slr = 0
    for i in range(0, len(L) - n, n // 2):
        a = np.fft.rfft(L[i:i + n] * w); b = np.fft.rfft(R[i:i + n] * w); Sll = Sll + np.abs(a) ** 2; Srr = Srr + np.abs(b) ** 2; Slr = Slr + a * np.conj(b)
    f = np.fft.rfftfreq(n, 1 / FS); out = {}
    for i in range(-10, 10):
        fc = 1000 * 2 ** (i / 3); s = (f >= fc * 2 ** (-1 / 6)) & (f < fc * 2 ** (1 / 6))
        out[round(fc)] = float(np.abs(Slr[s].sum()) / math.sqrt(Sll[s].sum() * Srr[s].sum() + 1e-30))
    return out
def correlation(x, n=None):
    """DPA's measure: the zero-lag correlation of the two channels, each band-passed to a third of an octave (a Gaussian in
    frequency), over the whole signal. For a single partial it is the cosine of the phase between the channels, which
    coherence, always 1 there, cannot see."""
    L, R = x[:, 0], x[:, 1]; A, B = np.fft.rfft(L), np.fft.rfft(R); f = np.fft.rfftfreq(len(L), 1 / FS); out = {}
    for i in range(-10, 10):
        fc = 1000 * 2 ** (i / 3); g = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / fc) / (1 / 6)) ** 2)
        a, b = np.fft.irfft(A * g, len(L)), np.fft.irfft(B * g, len(R))
        out[round(fc)] = float(np.sum(a * b) / math.sqrt(np.sum(a * a) * np.sum(b * b) + 1e-30))
    return out
def octaves(x):
    b = bands(x); ks = sorted(b)
    return {fc: 10 * math.log10(sum(10 ** (b[k] / 10) for k in ks if fc / 1.42 <= k < fc * 1.42)) for fc in (125, 250, 500, 1000, 2000, 4000)}
def knock_share(model, keys=(36, 48, 57, 60, 64, 72, 84), vels=(35, 70, 110)):
    """The knock (its board and the frame) against the whole note in the first 40 ms, dB, by key and touch."""
    out = {}
    for k in keys:
        for v in vels:
            a = note(model + "+solo=knock", k, v, 0.5).mean(1); b = note(model, k, v, 0.5).mean(1); n = int(0.04 * FS)
            out["%d-%d" % (k, v)] = 10 * math.log10(np.sum(a[:n] ** 2) / np.sum(b[:n] ** 2) + 1e-30)
    return out
def board_share(model, keys=range(72, 109, 3)):
    out = []
    for k in keys:
        d = note(model + "+solo=dry", k, 80, 2.5).mean(1); b = note(model + "+solo=board", k, 80, 2.5).mean(1)
        e = lambda y: 10 * math.log10(np.mean(y[int(0.1 * FS):int(1 * FS)] ** 2) + 1e-30)
        out.append(e(b) - e(d))
    return float(np.median(out))
def chord(): return [(0.0, 3.0, k, 75) for k in (48, 55, 60, 64, 67, 72)], 3.5

# ---- the nulls ----
_n = np.random.default_rng(3).standard_normal((FS * 2, 2))
assert all(v < 0.2 for v in coherence(_n).values()), "two independent noises are not coherent"
_t = np.arange(FS) / FS; _s = np.sin(2 * np.pi * 1000 * _t)
assert abs(correlation(np.stack([_s, np.sin(2 * np.pi * 1000 * _t + 1.2)], 1))[1000] - math.cos(1.2)) < 0.02, "a phase reads its cosine"
assert coherence(np.stack([_s, np.sin(2 * np.pi * 1000 * _t + 1.2)], 1))[1000] > 0.99, "where coherence reads one"
assert all(v > 0.99 for v in coherence(np.stack([_n[:, 0], _n[:, 0]], 1)).values()), "one signal twice is"
_b = bands(_n); assert abs(_b[1000] - bands(_n * 2)[1000] - (-6.02)) < 0.01, "a band reads a level"
assert C11.full("r11") != C11.full("r11+vt=zero"), "a voicing named replaces the base's"

def dry_for(share):
    """The direct path's gain for it to sit 25 dB under the board in a held treble note, from the base's share (board
    against direct, median dB), since its level against the board is what the research gives."""
    return -25 + share

def makeup(model_fn):
    """The board's make-up, dB, that keeps the phrase as loud as the base's (bisected)."""
    ph = C.phrase(); want = C.lufs(C11.any_piano("r11", ph)); lo, hi = -6.0, 18.0
    for _ in range(10):
        mid = 0.5 * (lo + hi); (lo, hi) = (mid, hi) if C.lufs(C11.any_piano(model_fn(mid), ph)) < want else (lo, mid)
    return 0.5 * (lo + hi)

def main():
    res = {"fits": {}, "clips": {}, "measures": {}, "models": {}}
    me = res["measures"]; fits = res["fits"]
    fits["b11"] = F.fit_voicing("r11", "b11")
    share = board_share("r11"); me["base_board_share_db"] = share
    dd = dry_for(share)
    bd = makeup(lambda x: "r11+dhp+dry=%.2f+bd=%.3f" % (dd, x))
    D1 = "r11+dhp+dry=%.2f+bd=%.3f" % (dd, bd)
    fits["d1"] = F.fit_voicing(D1, "d1")
    fits["r2"] = F.fit_voicing("r11+rad=sg", "r2")
    for p in ("close", "player", "aud"): fits["m" + p] = F.fit_voicing("r11+mic=" + p, "m" + p)
    # The best at the player, voiced with all it holds: the lid's comb moves keys, so it is voiced with the lid on.
    BEST_CORE = D1 + "+rad=sg+mic=playerR+kn=-6+lid=open+kp+noise"
    fits["b6"] = F.fit_voicing(BEST_CORE, "b6")
    BEST = BEST_CORE + "+vt=b6"
    V = [("r11", "Base", "Round 10's 6R at rank 24: the research hammer, the bass's bridge share, voiced across touch."),
         ("r11+kn=-3", "0. Knock -3 dB", "The knock 3 dB down from A0, the taper taking over where it is lower."),
         ("r11+kn=-6", "0. Knock -6 dB", "6 dB down."),
         ("r11+kn=-9", "0. Knock -9 dB", "9 dB down."),
         (D1 + "+vt=d1", "1. The direct path at -25 dB", "The strings' direct sound 25 dB under the board, high-passed at 500 Hz, the board made up, re-voiced."),
         ("r11+rad=sg+vt=r2", "2. The board's radiation", "After Suzuki and Giordano: level from 150 Hz to 1 kHz, up 2 dB by 1.4 kHz, level to 5 kHz, then falling."),
         ("r11+mic=close+vt=mclose", "3a. Close pair", "Two omnis 25 cm over the board, 50 cm apart."),
         ("r11+mic=player+vt=mplayer", "3b. The player", "Two ears 55 cm up over the keyboard."),
         ("r11+mic=aud+vt=maud", "3c. The audience", "A pair 4 m out on the lid's side, 2.5 m up."),
         ("r11+lid=open", "4. Lid open", "The lid and the underside, in place of round 7's reflections."),
         ("r11+lid=half", "4. Lid on half stick", "The lid tap 3 dB weaker, the highs 2 dB down."),
         ("r11+lid=closed", "4. Lid closed", "No lid tap, the cavity's lows up, the highs 5 dB down."),
         ("r11+kn=-6+kp", "5. The knock placed by key", "At the player: a level difference of up to 3 dB and a delay of up to 0.4 ms by key; the knock at -6 dB."),
         ("r11+kn=-6+kp+noise", "5. ... with key and damper noise", "Round 7's key and damper noise, timed by touch, at a quarter of its first level: the switch."),
         (BEST, "6. The best", "1, 2, at the player, the lid open, the knock at -6 dB placed by key, with key noise.")]
    res["variants"] = V; res["models"] = {"D1": D1, "BEST": BEST}
    print("fits done", D1, flush=True)
    ph = C.phrase(); lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); tp, tp_s = S8.top_passage(); pp, pp_ped, pp_s = pedal_passage()
    S7.C7.AUDIO = C11.AUDIO
    c = res["clips"]
    def put(cid, x, label, kind, what, target): c[cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    full_set = {"r11", D1 + "+vt=d1", "r11+rad=sg+vt=r2", "r11+kn=-6+kp", "r11+kn=-6+kp+noise", BEST}
    for i, (m, label, what) in enumerate(V):
        s = "v%02d" % i
        x = C11.any_piano(m, ph)
        c["alone-" + s] = S7.clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        c["mono-" + s] = S7.clip("mono-" + s, C.match(S7.fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        if m in full_set or m.startswith("r11+lid"):
            put("top-" + s, C11.any_piano(m, tp, tp_s), label, "top", what, -23)
        if m in full_set:
            put("lows-" + s, C11.any_piano(m, lo, lo_s), label, "lows", what, -29)
            put("oct-" + s, C11.any_piano(m, oc, oc_s), label, "oct", what, -29)
            put("lh-" + s, C11.any_piano(m, lh, lh_s, lh_ped), label, "lh", what, -23)
        if m in ("r11", "r11+kn=-3", "r11+kn=-6", "r11+kn=-9"):
            for dyn, vel in (("pp", 35), ("mf", 70), ("ff", 110)):
                ns, secs = S10.middle_run(vel); put("mid%s-%s" % (dyn, s), C11.any_piano(m, ns, secs), label, "mid" + dyn, what, -29)
        if m in ("r11", "r11+kn=-6+kp", "r11+kn=-6+kp+noise", BEST):
            put("pedal-" + s, C11.any_piano(m, pp, pp_s, pp_ped), label, "pedal", what, -23)
        print("clips", m, flush=True)
    me["knock_share"] = {m: knock_share(m) for m in ("r11", "r11+kn=-6")}
    # The research's tests.
    dryoff = lambda m: m.replace("+dry=%.2f" % dd, "+dry=-200")
    me["dry_switch"] = {}
    for p in ("", "+mic=close", "+mic=player", "+mic=aud"):
        m_on = D1 + p; a, b = bands(C11.any_piano(m_on, ph)), bands(C11.any_piano(dryoff(m_on), ph))
        me["dry_switch"][p or "mono"] = {"to_5k": max(abs(a[k] - b[k]) for k in a if k <= 5100), "all": max(abs(a[k] - b[k]) for k in a),
                                        "bands": {k: a[k] - b[k] for k in a}}
    ch, ch_s = chord()
    oc_ = octaves(C11.any_piano("r11+mic=aud+lid=open", ch, ch_s)); cc_ = octaves(C11.any_piano("r11+mic=aud+lid=closed", ch, ch_s))
    me["open_minus_closed_aud"] = {k: oc_[k] - cc_[k] for k in oc_}
    me["correlation"] = {p: correlation(C11.any_piano("r11+mic=%s" % p, ch, ch_s)) for p in ("close", "player", "aud")}
    me["correlation"]["base"] = correlation(C11.any_piano("r11", ch, ch_s))
    me["correlation_phrase"] = {p: correlation(C11.any_piano("r11+mic=%s" % p, ph)) for p in ("close", "player", "aud")}
    me["comb"] = {}
    for p in ("", "+mic=close", "+mic=player", "+mic=aud"):
        a, b = bands(C11.any_piano("r11" + p + "+lid=open", ch, ch_s)), bands(C11.any_piano("r11" + p + "+lid=bare", ch, ch_s))
        d = np.array([a[k] - b[k] for k in a]); tr = np.convolve(d, np.ones(3) / 3, mode="same")
        lk = np.array([C.lufs(note("r11" + p + "+lid=open", k)) - C.lufs(note("r11" + p + "+lid=bare", k)) for k in range(48, 100, 2)])
        me["comb"][p or "mono"] = {"ripple_db": float(np.max(np.abs(d - tr)[1:-1])), "keys_rms_db": float(np.std(lk)), "keys_worst_db": float(np.max(np.abs(lk - lk.mean())))}
    print("tests", me["dry_switch"], me["comb"], flush=True)
    me["evenness"] = {m: S10.evenness(m) for m in ("r11", BEST)}
    me["bass"] = {m: S10.bass(m) for m in ("r11", BEST)}
    me["balance"] = {m: S10.balance(m) for m in ("r11", D1 + "+vt=d1", "r11+rad=sg+vt=r2", BEST)}
    me["stereo"] = {}; me["clicks"] = {}
    for m, _, _ in V:
        for nm, (notes, secs, ped) in (("phrase", (ph, C.PHRASE_S, ())), ("lh", (lh, lh_s, lh_ped)), ("top", (tp, tp_s, ()))):
            x = C11.any_piano(m, notes, secs, ped); sr = M5.side_ratio(x)
            me["stereo"].setdefault(m, {})[nm] = {"worst_side_db_250_5k": max(v for kk, v in sr.items() if 250 <= float(kk) <= 5040), "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
        me["clicks"][m] = {"phrase": S7.clicks_of(C11.any_piano(m, ph), ph), "top": S7.clicks_of(C11.any_piano(m, tp, tp_s), tp),
                           "pedal": S7.clicks_of(C11.any_piano(m, pp, pp_s, pp_ped), pp)}
    print("clicks", json.dumps(me["clicks"])[:400], flush=True)
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C11.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C11.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C11.full(m), str(FS), "10", path], check=True, capture_output=True, text=True, env=C11.env()).stdout)["work"] for _ in range(3))
    base = run("r11"); me["cost"] = {"base_per_voice": base / 160}
    for m, _, _ in V[1:]: me["cost"][m] = (run(m) - base) / 10
    json.dump(res, open(os.path.join(HERE, "results11.json"), "w"), indent=1, default=float)
    print(me["cost"], flush=True)

if __name__ == "__main__":
    main()
