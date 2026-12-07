"""Round 10's fits, clips, measures and costs (7 Dec): voicing across touch, the bass, rank 32, and the direct sound.

    python3 web/docs/listening/lead-over-bed/piano10/hammer10.py 2.3 0.9 1e-5 pub   # change 2's table (tables/hm_pub.txt)
    python3 web/docs/listening/lead-over-bed/piano10/study10.py                     # the rest of the fits, clips, measures: results10.json
    python3 web/docs/listening/lead-over-bed/piano10/page10.py                      # index.html

Every change carries its own voicing, fitted on its own model (fit10.py), so that each is heard as even as it can be
made and not as louder or softer keys: changes 2 to 4 at 80 alone, as round 9's base was; change 1 and the best at 40,
80 and 110. Matched as before (BS.1770, ungated): the low notes, octaves and single notes at -29 LUFS, the rest at -23,
each lower if it would peak over -1 dBFS. Each measure is held to a known-wrong input first (here and in what it imports).
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common10 as C10
import fit10 as F
import hammer10 as H
import study7 as S7
import study8 as S8
import bass8 as B8
import behind8 as BH
import measures4 as M4
import measures5 as M5
C = C10.C; FS = C10.FS

BEST = "r10+hm=pub+cs=s1+plate=32+vt=best"
VARIANTS = [
    ("r10", "Base", "Round 9's 4: the plate board at rank 24, voiced at 80."),
    ("r10+vt=v1", "1. Voicing across touch", "Each key trimmed at 40, 80 and 110, linear in the velocity between, so neighbours sit together at every touch."),
    ("r10+hm=pub+vt=h80", "2. The bass hammer, published", "Stulov's eps of 0.9 on Chaigne and Askenfelt's C2 exponent, refitted to Askenfelt and Jansson's contact times."),
    ("r10+flat=1+vt=f80", "2b. Study: the board's radiation flat", "Found while fitting the hammer: the board's mean response fell 7 dB an octave; flat, as a point-driven plate's."),
    ("r10+cs=s1+vt=s80", "3. The bass's bridge share", "The bridge's prompt stage turned down in the bass until the upper partials fall as Bensa et al.'s."),
    ("r10+plate=32+vt=k80", "4. Rank 32", "The plate's table through 32 buses, not 24."),
    ("DRY6", "5a. Study: direct sound 6 dB lower", "The string's direct path 6 dB down, the board and all it drives raised to keep the phrase as loud."),
    ("DRY12", "5b. Study: direct sound 12 dB lower", "The same, 12 dB down."),
    (BEST, "6. The best of 1 to 4", "Changes 1, 2, 3 and 4 together, voiced across touch on their own model."),
]
TREBLE = {72: "C5", 84: "C6", 96: "C7", 108: "C8"}
def slug(m): return m.replace("+", "-").replace("=", "")

def note(model, k, v=80, secs=1.5): return C10.any_piano(model, [(0.0, secs, int(k), int(v))], secs)

def middle_run(vel):
    """A slow chromatic run through the middle register, A3 to E4 and back, 0.45 s a note."""
    ks = list(range(57, 65)) + list(range(63, 56, -1))
    return [(i * 0.45, 0.42, k, vel) for i, k in enumerate(ks)], len(ks) * 0.45 + 1.5
def lows_at(vel):
    ns, t = [], 0.0
    for k in (21, 24, 28, 36, 43, 48): ns.append((t, 1.4, k, vel)); t += 1.7
    return ns, t + 0.6

def evenness(model, vels=(40, 64, 80, 95, 110), keys=range(21, 109)):
    """Every key alone at each touch, 1.5 s: the step between neighbours, over the keyboard and over A3 to E4."""
    out = {}
    for v in vels:
        keys = list(keys); L = np.array([C.lufs(note(model, k, v)) for k in keys]); st = np.abs(np.diff(L))
        mid = np.abs(np.diff(np.array([L[keys.index(k)] for k in range(57, 65)])))
        out[str(v)] = {"median_db": float(np.median(st)), "max_db": float(st.max()), "over_1db": float((st > 1).mean()),
                       "middle_max_db": float(mid.max()), "middle_median_db": float(np.median(mid))}
    return out

def balance(model, keys=range(72, 109)):
    """Round 9's measure of what sits behind the top notes: each treble note's held fundamental against the rest of its
    strike, key by key, and how roughly it runs about its own 5-key trend."""
    h = []
    for k in keys:
        y = note(model, k, 80, 3.5).mean(1); S, f, t = BH.stft(y); f1 = BH.partial_hz(k, 1); sel = np.abs(f - f1) < BH.width(f1)
        h.append(BH.lvl(S, t, sel, 1, 2) - BH.lvl(S, t, ~sel, 0, 0.1))
    h = np.array(h); tr = np.convolve(h, np.ones(5) / 5, mode="same"); dev = (h - tr)[2:-2]
    return {"rough_rms_db": float(np.sqrt((dev ** 2).mean())), "mean_db": float(h.mean()), "keys": h.tolist()}

def board_share(model, keys=range(72, 109, 3)):
    """A held treble note, 0.1 to 1 s: the board's part against the string's direct part, dB (round 9's)."""
    out = []
    for k in keys:
        d = note(model + "+solo=dry", k, 80, 2.5).mean(1); b = note(model + "+solo=board", k, 80, 2.5).mean(1)
        e = lambda y: 10 * math.log10(np.mean(y[int(0.1 * FS):int(1 * FS)] ** 2) + 1e-30)
        out.append(e(b) - e(d))
    return float(np.median(out))

def force_bandwidth(model, k, v):
    f = C10.probe(model, k, v)["force"].astype(float); Fs = np.abs(np.fft.rfft(f, 1 << 16)); fr = np.fft.rfftfreq(1 << 16, 1 / FS)
    d = 20 * np.log10(Fs / Fs.max() + 1e-12); return float(fr[np.where(d > -40)[0].max()])

def bass(model):
    out = {}
    for k in (21, 24, 28, 36, 43, 48):
        y = note(model, k, 80, 3.0).sum(1); ps = B8.B7.find_partials(y, B8.hz(k), 20); uf, un = B8.upper_fall(y, B8.hz(k))
        n, top = B8.B7.bandwidth(y, B8.hz(k)); e, l = M4.two_slope(y)
        cs = [M4.centroid(note(model, k, H.vel_of(s), 1.0).sum(1)) for s in (0.5, 7.0)]
        bp, bf = force_bandwidth(model, k, H.vel_of(0.5)), force_bandwidth(model, k, H.vel_of(7.0))
        out[str(k)] = {"B": B8.B7.estimate_B(ps), "upper_fall": uf, "upper_stood": un, "partials_40db": n, "highest_hz": top,
                       "l1_less_max_db": M4.l1_less_max(y, B8.hz(k), B8.B7.B_law(k)), "early_db_s": e, "late_db_s": l,
                       "centroid_ratio": cs[1] / cs[0], "force_bw_pp": bp, "force_bw_ff": bf}
    return out

# ---- the nulls ----
assert np.abs(note("r10", 60) - C10.any_piano("r9+eta2+alloc+plate=24+voiced", [(0.0, 1.5, 60, 80)], 1.5)).max() == 0, "the base is round 9's 4"
_e = evenness("r10", vels=(80,), keys=range(57, 66))
assert _e["80"]["max_db"] > 0, "a keyboard's steps must read something"
_r = middle_run(70)[0]; assert [k for _, _, k, _ in _r][:8] == list(range(57, 65)), "the run is A3 to E4"

def dry_model(db):
    """The direct path db down, the board raised until the phrase is as loud (unmatched) as the base's: bisected."""
    ph = C.phrase(); want = C.lufs(C10.any_piano("r10", ph)); lo, hi = 0.0, 24.0
    for _ in range(10):
        mid = 0.5 * (lo + hi); got = C.lufs(C10.any_piano("r10+dry=%g+bd=%.3f" % (db, mid), ph))
        (lo, hi) = (mid, hi) if got < want else (lo, mid)
    return "r10+dry=%g+bd=%.3f" % (db, 0.5 * (lo + hi))

def main():
    res = {"fits": {}, "clips": {}, "measures": {}}
    fits = res["fits"]
    fits["v1"] = F.fit_voicing("r10", "v1")
    for name, model in (("h80", "r10+hm=pub"), ("f80", "r10+flat=1"), ("s80", "r10+cs=s1"), ("k80", "r10+plate=32")):
        fits[name] = F.fit_voicing(model, name, vels=(80,))
    fits["best"] = F.fit_voicing("r10+hm=pub+cs=s1+plate=32", "best")
    models = {m: m for m, _, _ in VARIANTS}
    models["DRY6"] = dry_model(-6); models["DRY12"] = dry_model(-12)
    res["models"] = models
    print("fits done", models["DRY6"], models["DRY12"], flush=True)
    ph = C.phrase(); lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); tp, tp_s = S8.top_passage()
    S7.C7.AUDIO = C10.AUDIO
    c = res["clips"]
    for key, label, what in VARIANTS:
        m = models[key]; s = slug(key)
        c["lows-" + s] = S7.clip("lows-" + s, S7.safe(C10.any_piano(m, lo, lo_s), -29), label, "lows", what=what)
        c["oct-" + s] = S7.clip("oct-" + s, S7.safe(C10.any_piano(m, oc, oc_s), -29), label, "oct", what=what)
        c["lh-" + s] = S7.clip("lh-" + s, S7.safe(C10.any_piano(m, lh, lh_s, lh_ped), -23), label, "lh", what=what)
        x = C10.any_piano(m, ph)
        c["alone-" + s] = S7.clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        c["mono-" + s] = S7.clip("mono-" + s, C.match(S7.fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        c["top-" + s] = S7.clip("top-" + s, S7.safe(C10.any_piano(m, tp, tp_s), -23), label, "top", what=what)
        if key in ("r10", "DRY6", "DRY12", BEST):
            for k, nm in TREBLE.items():
                c["%s-%s" % (nm, s)] = S7.clip("%s-%s" % (nm, s), S7.safe(note(m, k, 80, 2.5), -29), label, nm, what=what)
        if key in ("r10", "r10+vt=v1", BEST):
            for dyn, vel in (("pp", 35), ("mf", 70), ("ff", 110)):
                ns, secs = middle_run(vel)
                c["mid%s-%s" % (dyn, s)] = S7.clip("mid%s-%s" % (dyn, s), S7.safe(C10.any_piano(m, ns, secs), -29), label, "mid" + dyn, what=what)
        if key in ("r10", "r10+hm=pub+vt=h80", "r10+flat=1+vt=f80", "r10+cs=s1+vt=s80", BEST):
            for dyn, vel in (("pp", 25), ("ff", 115)):
                ns, secs = lows_at(vel)
                c["lows%s-%s" % (dyn, s)] = S7.clip("lows%s-%s" % (dyn, s), S7.safe(C10.any_piano(m, ns, secs), -29), label, "lows" + dyn, what=what)
        print("clips", key, flush=True)
    me = res["measures"]
    me["evenness"] = {k: evenness(models[k]) for k in ("r10", "r10+vt=v1", BEST)}
    print("evenness", {k: v["40"]["max_db"] for k, v in me["evenness"].items()}, flush=True)
    me["evenness80"] = {k: evenness(models[k], vels=(80,)) for k, _, _ in VARIANTS if k not in me["evenness"]}
    me["bass"] = {k: bass(models[k]) for k in ("r10", "r10+hm=pub+vt=h80", "r10+flat=1+vt=f80", "r10+cs=s1+vt=s80", BEST)}
    print("bass done", flush=True)
    me["balance"] = {k: balance(models[k]) for k in ("r10", "DRY6", "DRY12", BEST, "r10+flat=1+vt=f80", "r10+plate=32+vt=k80")}
    me["board_share"] = {k: board_share(models[k]) for k in ("r10", "DRY6", "DRY12")}
    me["stereo"] = {}
    for key, _, _ in VARIANTS:
        m = models[key]
        for nm, (notes, secs, ped) in (("phrase", (ph, C.PHRASE_S, ())), ("lh", (lh, lh_s, lh_ped)), ("top", (tp, tp_s, ()))):
            x = C10.any_piano(m, notes, secs, ped); sr = M5.side_ratio(x)
            me["stereo"].setdefault(key, {})[nm] = {"worst_side_db_250_5k": max(v for kk, v in sr.items() if 250 <= float(kk) <= 5040),
                                                   "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    me["clicks"] = {}
    for key, _, _ in VARIANTS:
        m = models[key]
        me["clicks"][key] = {"phrase": S7.clicks_of(C10.any_piano(m, ph), ph), "lows": S7.clicks_of(C10.any_piano(m, lo, lo_s), lo),
                             "top": S7.clicks_of(C10.any_piano(m, tp, tp_s), tp)}
    print("clicks", json.dumps(me["clicks"])[:300], flush=True)
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C10.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C10.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C10.full(m), str(FS), "10", path], check=True, capture_output=True, text=True,
                                                  env=C10.env()).stdout)["work"] for _ in range(3))
    base = run("r10"); me["cost"] = {"base_per_voice": base / 160}
    for key, _, _ in VARIANTS[1:]:
        me["cost"][key] = (run(models[key]) - base) / 10
    print(me["cost"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results10.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
