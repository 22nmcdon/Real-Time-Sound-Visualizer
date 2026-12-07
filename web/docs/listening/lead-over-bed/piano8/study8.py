"""Round 8's clips, measures and costs (7 Dec): the board regions balanced, and the taper made audible.

    python3 web/docs/listening/lead-over-bed/piano8/study8.py     # audio/, results8.json
    python3 web/docs/listening/lead-over-bed/piano8/page8.py      # index.html

Matched as before (BS.1770's K weighting, ungated): the low notes and the octaves at -29 LUFS, the left hand, the phrase
and the top passage at -23 with mono folds, each lower if it would peak over -1 dBFS. The taper's pairs are matched
together - one gain for both, set by the base - so the difference between them is the taper's. Every measure is held to
a known-wrong input (bass8.py's nulls, and rounds 4, 5 and 7's, imported with theirs); the clicks are
core/tests/pieces/clicks.py's.
"""
import json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano7")); sys.path.insert(0, os.path.join(LOB, "piano5")); sys.path.insert(0, os.path.join(LOB, "piano4"))
import common8 as C8
import bass8 as B8
import study7 as S7
import measures4 as M4
import measures5 as M5
C = C8.C
FS = C8.FS
VARIANTS = [
    ("r8", "1. Base", "Round 7's best: i, d, phantom partials, duplex, lid, rim and floor, touch's full range, the taper and the same strings struck again."),
    ("r8+regions", "2. Base + board regions", "Round 7's regions exactly: six drive points, each key between its two nearest, each mode's weight at a point anywhere from nought to 1.41."),
    ("r8+regions+balanced", "3. Base + board regions, balanced", "The same six points, each mode only its sign there (+1 or -1) and under 300 Hz the base's drive, each key its nearest point whole."),
]
TAPER = [("r8", "with taper (the base)"), ("r8+notaper", "without taper")]
TOP_KEYS = {72: "C5", 84: "C6", 96: "C7", 108: "C8"}
TOUCHES = {64: "moderate (64, 1.3 m/s)", 115: "hard (115, 5.1 m/s)"}
def slug(m): return m.replace("+", "-")

def top_passage():
    """The right hand in the top two octaves, C6 to C8: an arpeggio up and down in sixteenths at 120, a run down from A7
    in eighths, and a four-note chord struck hard."""
    ns, t = [], 0.0
    for k in (84, 88, 91, 96, 100, 103, 108, 103, 100, 96, 91, 88): ns.append((t, 0.12, k, 78)); t += 0.125
    t += 0.125
    for k in (105, 105, 105, 103, 101, 100, 98, 96): ns.append((t, 0.22, k, 88)); t += 0.25
    for k in (96, 100, 103, 108): ns.append((t, 1.6, k, 110))
    return ns, t + 2.2

def lufs_of(x): return C.lufs(x)
def attack_db(x, ms=40):
    n = int(ms * FS / 1000); m = (x[:, 0] + x[:, 1]) / 2
    on = int(np.argmax(np.abs(m) > 1e-4 * np.abs(m).max()))
    return 20 * math.log10(np.sqrt(np.mean(m[on:on + n] ** 2)) + 1e-30)

def pair(name, a, b, target):
    """The base and its untapered twin under one gain (the base's, safe for the louder peak of the two), so the level between them is the taper's."""
    g = 10 ** ((min(target, C.lufs(a) - max(C.peak_db(a), C.peak_db(b)) - 1.0) - C.lufs(a)) / 20)
    ca = S7.clip(name + "-with", a * g, TAPER[0][1], "taper")
    cb = S7.clip(name + "-without", b * g, TAPER[1][1], "taper")
    return {"with": ca, "without": cb, "whole_db": C.lufs(b) - C.lufs(a), "attack_db": attack_db(b) - attack_db(a)}

def evenness(model, keys=range(21, 109, 2)):
    """Each key alone at 80, 1.5 s: its loudness and its L1 - max against the base's, key by key."""
    out = []
    for k in keys:
        a = C8.any_piano("r8", [(0.0, 1.5, k, 80)], 1.5); b = C8.any_piano(model, [(0.0, 1.5, k, 80)], 1.5)
        row = {"key": k, "lufs_db": C.lufs(b) - C.lufs(a)}
        if k < 72: row["l1_db"] = M4.l1_less_max(b.sum(1), B8.hz(k), B8.B7.B_law(k)) - M4.l1_less_max(a.sum(1), B8.hz(k), B8.B7.B_law(k))
        out.append(row)
    return out

def main():
    S7.C7.AUDIO = C8.AUDIO
    res = {"clips": {}, "measures": {}, "taper": {}}
    ph = C.phrase(); lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); tp, tp_s = top_passage()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["lows-" + s] = S7.clip("lows-" + s, S7.safe(C8.any_piano(model, lo, lo_s), -29), label, "lows", what=what)
        res["clips"]["oct-" + s] = S7.clip("oct-" + s, S7.safe(C8.any_piano(model, oc, oc_s), -29), label, "oct", what=what)
        res["clips"]["lh-" + s] = S7.clip("lh-" + s, S7.safe(C8.any_piano(model, lh, lh_s, lh_ped), -23), label, "lh", what=what)
        x = C8.any_piano(model, ph)
        res["clips"]["alone-" + s] = S7.clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        res["clips"]["mono-" + s] = S7.clip("mono-" + s, C.match(S7.fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        res["clips"]["top-" + s] = S7.clip("top-" + s, S7.safe(C8.any_piano(model, tp, tp_s), -23), label, "top", what=what)
    print("clips", flush=True)
    for k, kn in TOP_KEYS.items():
        for v in TOUCHES:
            a = C8.any_piano("r8", [(0.0, 2.0, k, v)], 2.5); b = C8.any_piano("r8+notaper", [(0.0, 2.0, k, v)], 2.5)
            res["taper"]["%s-%d" % (kn, v)] = dict(key=kn, vel=v, **pair("taper-%s-%d" % (kn, v), a, b, -29))
    a = C8.any_piano("r8", tp, tp_s); b = C8.any_piano("r8+notaper", tp, tp_s)
    res["taper"]["passage"] = dict(key="passage", vel=0, **pair("taper-passage", a, b, -23))
    print("taper", {k: (round(v["whole_db"], 1), round(v["attack_db"], 1)) for k, v in res["taper"].items()}, flush=True)
    m = res["measures"]
    m["bass"] = {model: B8.diagnose(model) for model, _, _ in VARIANTS}
    m["bass"]["r7"] = B8.diagnose("r7")   # round 7's base, for the G2 reading
    m["evenness"] = {model: evenness(model) for model in ("r8+regions", "r8+regions+balanced")}
    print("evenness", flush=True)
    m["stereo"] = {}
    for model, _, _ in VARIANTS:
        for clipname, (notes, secs, ped) in (("phrase", (ph, C.PHRASE_S, ())), ("lh", (lh, lh_s, lh_ped)), ("top", (tp, tp_s, ()))):
            x = C8.any_piano(model, notes, secs, ped); sr = M5.side_ratio(x)
            m["stereo"].setdefault(model, {})[clipname] = {"worst_side_db_250_5k": max(v for k, v in sr.items() if 250 <= float(k) <= 5040),
                                                          "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    m["clicks"] = {}
    for model in [v[0] for v in VARIANTS] + ["r8+notaper"]:
        m["clicks"][model] = {"phrase": S7.clicks_of(C8.any_piano(model, ph), ph), "lows": S7.clicks_of(C8.any_piano(model, lo, lo_s), lo),
                              "top": S7.clicks_of(C8.any_piano(model, tp, tp_s), tp)}
    print("clicks", json.dumps(m["clicks"]), flush=True)
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C8.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C8.build()
    run = lambda mm: min(json.loads(subprocess.run([exe, "cost", mm, str(FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(3))
    base = run(C8.BASE8); m["cost"] = {"base_per_voice": base / 160}
    for model, _, _ in VARIANTS[1:]:
        m["cost"][model] = (run(model.replace("r8", C8.BASE8, 1)) - base) / 10
    print(m["cost"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results8.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
