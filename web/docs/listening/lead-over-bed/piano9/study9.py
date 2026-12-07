"""Round 9's clips, measures and costs (7 Dec): the board rebuilt from the owner's soundboard research.

    python3 web/docs/listening/lead-over-bed/piano9/plate9.py      # the plate model's table, its validation: plate9.json
    python3 web/docs/listening/lead-over-bed/piano9/study9.py      # the voicing (voicing9.h), clips, measures: results9.json
    python3 web/docs/listening/lead-over-bed/piano9/page9.py       # index.html

Matched as before (BS.1770's K weighting, ungated): the low notes, the octaves and the notes alone at -29 LUFS, the left
hand, the phrase and the top passage at -23 with the phrase's mono fold, each lower if it would peak over -1 dBFS. The
difference clips are section 6 of round 8's: two renders subtracted sample for sample under the base clip's gain. Every
measure is held to a known-wrong input first (the asserts under "the nulls", and those of the rounds it imports).
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common9 as C9
import study7 as S7
import study8 as S8
import bass8 as B8
import behind8 as BH
import measures4 as M4
import measures5 as M5
from study6b import t60, bOf
C = C9.C; FS = C9.FS

PLATE = "r9+eta2+alloc+plate=24"
BEST = PLATE + "+voiced"
VARIANTS = [
    ("r9", "Base", "Round 8's base, round 7's best: one drive point, DenseBoard's damping and spacing."),
    ("r9+eta2", "1. Damping flat at 2 per cent", "Each mode's loss factor drawn from 1 to 3 per cent, where the base's rose from 2.1 at 100 Hz to 5.5 at 4 kHz."),
    ("r9+eta2+alloc", "2. + the research's spacing", "25 modes from 60 to 400 Hz at a plate's constant density, 161 log-spaced to 10 kHz at an overlap of one, 70 more in the knock's band."),
    ("r9+eta2+alloc+plate=16", "3a. + each key's drive from the plate, rank 16", "The ribbed plate's table through 16 buses."),
    (PLATE, "3b. + each key's drive from the plate, rank 24", "The same through 24 buses."),
    (BEST, "4. + the voicing", "3b with each key trimmed so it sounds as loud as the base's, the voicer's job (fitted below)."),
    ("r9+regions", "Round 8's regions", "For comparison: six drive points, round 7's weights."),
    ("r9+regions+balanced", "Round 8's regions, balanced", "For comparison: six points, signs only above 300 Hz."),
]
ALONE = {72: "C5", 84: "C6", 96: "C7", 108: "C8"}
def slug(m): return m.replace("+", "-").replace("=", "")

def note(model, k, v=80, secs=1.5): return C9.any_piano(model, [(0.0, secs, k, v)], secs)

# ---- the voicing (change 4) ----
def fit_voicing(model=PLATE):
    """Each key's trim so that, struck at 80 and held 1.5 s, it is as loud (BS.1770, ungated) as a smooth register curve:
    a cubic in the key fitted to the base's loudness. The voicer evens a board's loudness key by key and leaves the
    register's trend. Fitted first to the base's own keys, it copied the base's unevenness - its neighbours step by a
    median 2.6 dB and up to 9 (G#6 to A6), the one point's wolf notes - so the target is the base's trend, not the base.
    Fitted at 80 and checked at 40 and 110 below. Written as voicing9.h; rewritten only if it changed, since the renderer
    is rebuilt, and every render made again, when it does."""
    keys = np.arange(21, 109); base = np.array([C.lufs(note("r9", k)) for k in keys])
    target = np.polyval(np.polyfit(keys, base, 3), keys)
    trims = {int(k): float(t - C.lufs(note(model, int(k)))) for k, t in zip(keys, target)}
    src = ("// Written by study9.py's fit_voicing: each key's trim, dB, so that %s at 80 is as loud as the base.\n"
           "#pragma once\nnamespace plate9 {\ninline double voicingDb(int key) {\n  static const double t[88] = {%s};\n"
           "  return key >= 21 && key <= 108 ? t[key - 21] : 0.0;\n}\n}\n") % (model, ", ".join("%.3f" % trims[k] for k in range(21, 109)))
    path = os.path.join(HERE, "voicing9.h")
    if open(path).read() != src: open(path, "w").write(src)
    return trims

# ---- the measures ----
def halo(model, ref="r9", keys=range(72, 109, 3)):
    """The halo: how each treble note's fundamental (held, 1-2 s) stands against the rest of its strike - the knock and the
    upper partials, everything off the fundamental in the first 100 ms - against the base's same key, dB. Round 8's
    regions move a treble fundamental through the whole note (at C6 +9.8 dB in the first 100 ms, +9.2 held) and the rest
    of the strike barely (-1.9): measured against the whole strike, which above C5 is mostly that fundamental, the
    change read nought (this measure's own first null, which failed)."""
    out = []
    for k in keys:
        row = []
        for m in (model, ref):
            y = note(m, k, 80, 3.5).mean(1); S, f, t = BH.stft(y); f1 = BH.partial_hz(k, 1)
            sel = np.abs(f - f1) < BH.width(f1)
            row.append(BH.lvl(S, t, sel, 1, 2) - BH.lvl(S, t, ~sel, 0, 0.1))
        out.append(row[0] - row[1])
    v = np.array(out)
    return {"rms_db": float(np.sqrt((v ** 2).mean())), "worst_db": float(v[np.argmax(np.abs(v))]), "over_6db": float((np.abs(v) > 6).mean()), "keys": v.tolist()}

def swing(model, ref="r9"):
    sw = []
    for k in range(72, 109, 3):
        m = measure_partials(model, ref, k)
        sw += [p["change_db"] for p in m["partials"] if p["share_db"] > -40]
    sw = np.array(sw)
    return {"rms_db": float(np.sqrt((sw ** 2).mean())), "worst_db": float(sw[np.argmax(np.abs(sw))]), "over_6db": float((np.abs(sw) > 6).mean())}

def measure_partials(model, ref, k):
    """Round 8's behind8.measure, rendered by this round's renderer."""
    a, b = note(ref, k, 80, 3.5), note(model, k, 80, 3.5); am, bm = a.mean(1), b.mean(1)
    A, f, t = BH.stft(am); Bs, _, _ = BH.stft(bm)
    parts = []
    for n in range(1, 9):
        fm = BH.partial_hz(k, n)
        if fm > 15000: break
        sel = np.abs(f - fm) < BH.width(fm)
        parts.append({"n": n, "hz": fm, "change_db": BH.lvl(Bs, t, sel, 1, 2) - BH.lvl(A, t, sel, 1, 2),
                      "share_db": BH.lvl(A, t, sel, 1, 2) - BH.lvl(A, t, np.ones_like(sel), 1, 2)})
    return {"partials": parts}

def evenness(model, v=80):
    """Every key alone at v, 1.5 s: its loudness against the base's, and the step between neighbours."""
    d = np.array([C.lufs(note(model, k, v)) - C.lufs(note("r9", k, v)) for k in range(21, 109)])
    own = np.array([C.lufs(note(model, k, v)) for k in range(21, 109)])
    step = np.abs(np.diff(own))
    return {"vs_base_rms_db": float(np.sqrt((d ** 2).mean())), "vs_base_min": float(d.min()), "vs_base_max": float(d.max()),
            "neighbour_median_db": float(np.median(step)), "neighbour_max_db": float(step.max()),
            "neighbour_over_1db": float((step > 1).mean()), "keys_vs_base": d.tolist()}

def bass(model):
    out = {}
    for k in B8.KEYS:
        y = note(model, k, 80, 3.0).sum(1); ps = B8.B7.find_partials(y, B8.hz(k), 20); uf, un = B8.upper_fall(y, B8.hz(k))
        bw = B8.B7.bandwidth(y, B8.hz(k))
        out[str(k)] = {"B": B8.B7.estimate_B(ps), "upper_fall": uf, "upper_stood": un, "partials_within_40db": bw[0],
                       "l1_less_max_db": M4.l1_less_max(y, B8.hz(k), B8.B7.B_law(k))}
    return out

def board_share(model, keys=range(72, 109)):
    """For a held treble note, 0.1 to 1 s, the board's part (board, frame and knock board) against the string's direct
    part, dB, key by key. (1 to 2 s, first tried, found C8's string long gone and read 100 dB.)"""
    out = []
    for k in keys:
        d = note(model + "+solo=dry", k, 80, 2.5).mean(1); b = note(model + "+solo=board", k, 80, 2.5).mean(1)
        e = lambda y: 10 * math.log10(np.mean(y[int(0.1 * FS):int(1 * FS)] ** 2) + 1e-30)
        out.append(e(b) - e(d))
    v = np.array(out)
    return {"median_db": float(np.median(v)), "min_db": float(v.min()), "max_db": float(v.max()), "keys": v.tolist()}

def balance(model, keys=range(72, 109)):
    """The halo on a board's own terms: each treble note's held fundamental (1-2 s) against the rest of its strike (the
    knock and upper partials, 0-0.1 s), key by key, and how unevenly it runs - the RMS about its own 5-key trend, and the
    median step between neighbours. Against the base, any rebuilt board reads 7 dB (the halo table): a fundamental falls
    on or between a board's modes by the board's own draw, the base's included, so the question is how even each is."""
    h = []
    for k in keys:
        y = note(model, k, 80, 3.5).mean(1); S, f, t = BH.stft(y); f1 = BH.partial_hz(k, 1); sel = np.abs(f - f1) < BH.width(f1)
        h.append(BH.lvl(S, t, sel, 1, 2) - BH.lvl(S, t, ~sel, 0, 0.1))
    h = np.array(h); tr = np.convolve(h, np.ones(5) / 5, mode="same"); dev = (h - tr)[2:-2]
    return {"rough_rms_db": float(np.sqrt((dev ** 2).mean())), "neighbour_median_db": float(np.median(np.abs(np.diff(h)))),
            "neighbour_max_db": float(np.abs(np.diff(h)).max()), "keys": h.tolist()}

def treble_decay(model="r9"):
    """Partial 2 against the fundamental early (0.05-0.15 s) and held (1-2 s), and what Bensa et al.'s losses predict for
    the held from the early: the early difference less (rate 2 - rate 1) times the time between."""
    out = {}
    for k, nm in ALONE.items():
        if k == 108: continue
        y = note(model, k, 80, 3.5).mean(1); S, f, t = BH.stft(y)
        def at(n, a, b): fm = BH.partial_hz(k, n); return BH.lvl(S, t, np.abs(f - fm) < BH.width(fm), a, b)
        early = at(2, 0.05, 0.15) - at(1, 0.05, 0.15); held = at(2, 1, 2) - at(1, 1, 2)
        r = B8.B7.bensa_rates(k, 2)
        out[nm] = {"early_db": early, "held_db": held, "bensa_predicts_db": early - (r[1] - r[0]) * 1.4, "bensa_rates_db_s": r}
    return out

# ---- the nulls ----
_b = balance("r9", keys=range(84, 90))
assert _b["rough_rms_db"] > 0, "a board's own balance must vary key to key"
_h = halo("r9", keys=(84, 96))
assert _h["rms_db"] == 0, "the halo's null: the base against itself must read nought"
_h = halo("r9+regions", keys=(84,))
assert abs(_h["keys"][0]) > 3, ("the halo's null: round 8's regions lifted C6's sustained fundamental", _h)
# "r9+dense=1" is the base by another name, so it is rendered afresh: the differences need two renders to agree to the sample.
assert np.abs(note("r9", 84, 80, 3.5) - note("r9+dense=1", 84, 80, 3.5)).max() == 0, "two renders of the base must agree"

def main():
    trims = fit_voicing()
    print("voicing fitted: %.1f to %+.1f dB" % (min(trims.values()), max(trims.values())), flush=True)
    res = {"clips": {}, "behind": {}, "measures": {}, "voicing": trims}
    ph = C.phrase(); lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); tp, tp_s = S8.top_passage()
    S7.C7.AUDIO = C9.AUDIO
    for model, label, what in VARIANTS:
        s = slug(model); c = res["clips"]
        c["lows-" + s] = S7.clip("lows-" + s, S7.safe(C9.any_piano(model, lo, lo_s), -29), label, "lows", what=what)
        c["oct-" + s] = S7.clip("oct-" + s, S7.safe(C9.any_piano(model, oc, oc_s), -29), label, "oct", what=what)
        c["lh-" + s] = S7.clip("lh-" + s, S7.safe(C9.any_piano(model, lh, lh_s, lh_ped), -23), label, "lh", what=what)
        x = C9.any_piano(model, ph)
        c["alone-" + s] = S7.clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        c["mono-" + s] = S7.clip("mono-" + s, C.match(S7.fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        c["top-" + s] = S7.clip("top-" + s, S7.safe(C9.any_piano(model, tp, tp_s), -23), label, "top", what=what)
        for k, nm in ALONE.items():
            c["%s-%s" % (nm, s)] = S7.clip("%s-%s" % (nm, s), S7.safe(note(model, k, 80, 2.5), -29), label, nm, what=what)
        print("clips", model, flush=True)
    for what, notes, secs, target in (("top", tp, tp_s, -23), ("C6", [(0.0, 2.0, 84, 80)], 3.5, -29), ("C7", [(0.0, 2.0, 96, 80)], 3.5, -29)):
        a = C9.any_piano("r9", notes, secs)
        g = 10 ** ((min(target, C.lufs(a) - C.peak_db(a) - 1.0) - C.lufs(a)) / 20)
        res["behind"]["%s-ref" % what] = S7.clip("behind-%s-ref" % what, a * g, "The base", "behind")
        for model, name in ((PLATE, "plate"), (BEST, "best")):
            d = (C9.any_piano(model, notes, secs) - a) * g
            if C.peak_db(d) > -1: d *= 10 ** ((-1 - C.peak_db(d)) / 20)
            res["behind"]["%s-%s" % (what, name)] = S7.clip("behind-%s-%s" % (what, name), d, "What it adds", "behind", gain_db=20 * math.log10(g))
    m = res["measures"]
    m["halo"] = {mm: halo(mm) for mm, _, _ in VARIANTS[1:]}
    m["swing"] = {mm: swing(mm) for mm, _, _ in VARIANTS[1:]}
    print("halo", {k: round(v["rms_db"], 1) for k, v in m["halo"].items()}, flush=True)
    m["evenness"] = {mm: evenness(mm) for mm, _, _ in VARIANTS}
    m["voicing_other_touch"] = {str(v): evenness(BEST, v) for v in (40, 110)}
    print("evenness", {k: round(v["neighbour_max_db"], 1) for k, v in m["evenness"].items()}, flush=True)
    m["bass"] = {mm: bass(mm) for mm in ("r9", PLATE, BEST, "r9+regions+balanced")}
    m["board_share"] = {mm: board_share(mm) for mm in ("r9", PLATE, "r9+regions", "r9+regions+balanced")}
    m["balance"] = {mm: balance(mm) for mm, _, _ in VARIANTS}
    print("balance", {k: round(v["rough_rms_db"], 1) for k, v in m["balance"].items()}, flush=True)
    m["treble_decay"] = treble_decay("r9")
    m["stereo"] = {}
    for model, _, _ in VARIANTS:
        for nm, (notes, secs, ped) in (("phrase", (ph, C.PHRASE_S, ())), ("lh", (lh, lh_s, lh_ped)), ("top", (tp, tp_s, ()))):
            x = C9.any_piano(model, notes, secs, ped); sr = M5.side_ratio(x)
            m["stereo"].setdefault(model, {})[nm] = {"worst_side_db_250_5k": max(v for kk, v in sr.items() if 250 <= float(kk) <= 5040),
                                                    "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    m["clicks"] = {}
    for model, _, _ in VARIANTS:
        m["clicks"][model] = {"phrase": S7.clicks_of(C9.any_piano(model, ph), ph), "lows": S7.clicks_of(C9.any_piano(model, lo, lo_s), lo),
                              "top": S7.clicks_of(C9.any_piano(model, tp, tp_s), tp)}
    print("clicks", json.dumps(m["clicks"]), flush=True)
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C9.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C9.build()
    run = lambda mm: min(json.loads(subprocess.run([exe, "cost", mm.replace("r9", C9.BASE8, 1), str(FS), "10", path], check=True, capture_output=True,
                                                   text=True).stdout)["work"] for _ in range(3))
    base = run("r9"); m["cost"] = {"base_per_voice": base / 160}
    for model in [v[0] for v in VARIANTS[1:]] + ["r9+eta2+alloc+plate=88"]:
        m["cost"][model] = (run(model) - base) / 10
    print(m["cost"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results9.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
