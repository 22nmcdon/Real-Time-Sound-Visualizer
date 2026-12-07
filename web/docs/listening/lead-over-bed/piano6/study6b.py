"""Round 6's addition after the owner's third research (piano6/research.md): the pedal, the velocity map,
re-striking and stretch tuning, each over round 6's best.

    python3 web/docs/listening/lead-over-bed/piano6/study6b.py     # audio/, results6b.json
    python3 web/docs/listening/lead-over-bed/piano6/page6.py       # index.html (section C)

Each measure is held to a known-wrong input first (the asserts under "the nulls").
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common6 as C6
import study6 as S6
C = C6.C
FS = C6.FS
BEST = S6.BEST                      # r6+k1+p
PEDALS = [(0.1, 1), (1.98, 0), (2.1, 1), (3.98, 0), (4.1, 1), (5.98, 0), (6.1, 1), (9.0, 0)]

def t60(y):
    """Schroeder's backward integral, fitted from -5 to -25 dB (T20) and read as T60, s."""
    e = np.cumsum((y ** 2)[::-1])[::-1]; d = 10 * np.log10(e / e[0] + 1e-30); t = np.arange(len(d)) / FS
    m = (d <= -5) & (d >= -25)
    return -60 / np.polyfit(t[m], d[m], 1)[0] if m.sum() > 10 else None

def residual(y, k):
    """Energy off the struck note's partials against on them, 0-2 s, dB: Lehtonen's inverse comb as a mask."""
    # Hann-windowed, the bands 5 Hz or 1 per cent about each partial where the model's stretch puts it: unwindowed,
    # with bands of 0.4 per cent, a pure harmonic sum read -12 dB of residual (the null).
    seg = y[: 2 * FS] * np.hanning(2 * FS); X = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS); f0 = 440 * 2 ** ((k - 69) / 12)
    B = bOf(k)
    on = np.zeros_like(f, bool)
    for m in range(1, 120):
        fm = m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B); on |= np.abs(f - fm) < max(5, 0.01 * fm)
    return 10 * math.log10(X[~on].sum() / X[on].sum() + 1e-30)

def bOf(k): return math.exp(0.0926 * k - 13.64) if k >= 60 else 10 ** (-4 + 2 * max(0, k - 33) / 75)

def peak_db(y, win=0.01):
    n = int(win * FS); m = len(y) // n; return 20 * math.log10(np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1)).max() + 1e-30)

def shimmer(y, a, b):
    n = int(0.05 * FS); seg = y[int(a * FS): int(b * FS)]; m = len(seg) // n
    e = 20 * np.log10(np.sqrt((seg[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-30); t = np.arange(m)
    return float(np.std(e - np.polyval(np.polyfit(t, e, 2), t)))

# ---- the nulls ----
_t = np.arange(8 * FS) / FS
assert abs(t60(np.exp(-_t * 6.91 / 5.0) * np.sin(2 * np.pi * 261.6 * _t)) - 5.0) < 0.1, "T60's null: a 5 s decay reads 5"
_B = bOf(60); _h = sum(np.sin(2 * np.pi * m * 261.63 * math.sqrt((1 + _B * m * m) / (1 + _B)) * _t[:2 * FS]) / m for m in range(1, 9))
assert residual(_h, 60) < -40 and residual(_h + 0.1 * np.random.default_rng(4).standard_normal(len(_h)), 60) > -30, "residual's null: a tone reads under -40, the same with noise over -30"
assert all(b > a for a, b in zip([1, 2, 3], [2, 3, 4])) and not all(b > a for a, b in zip([1, 2, 2], [2, 2, 3])), "monotone's null"

def write(name, y): return S6.write(name, y)
def clip(name, y, label, what): return S6.clip(name, y, label, "c", what=what)
def fold(x): return S6.fold(x)

def main():
    res = {"clips": {}, "measures": {}}
    ph = C.phrase(); m = res["measures"]
    # 1. The pedal.
    dry = C6.piano6(BEST.replace("r6", "base") + "+s", ph)
    ped = C6.piano6(BEST.replace("r6", "base") + "+s", ph, C.PHRASE_S, PEDALS)
    for cid, x, label, what in (("c-dry", dry, "Round 6's best, no pedal", "The phrase as every clip so far: each note's damper falls as it is let go."),
                                ("c-pedal", ped, "Round 6's best, pedalled", "The same phrase with the sustain pedal changed at each chord (down 0.1 s after it, up just before the next) and the string register free to ring while it is down.")):
        res["clips"][cid] = clip(cid, C.match(x, -23), label, what)
        res["clips"][cid + "-mono"] = clip(cid + "-mono", C.match(fold(x), -23), label + ", in mono", "(L + R) / 2 of the clip beside it.")
    bed = C.match(C.render(dict(C.BASE, **C.BED), ph), -27)
    res["clips"]["c-pedal-over"] = clip("c-pedal-over", bed + C.match(ped, -24), "Pedalled, over your bed", "The pedalled phrase over the bed.")
    res["clips"]["c-dry-over"] = clip("c-dry-over", bed + C.match(dry, -24), "No pedal, over your bed", "The dry phrase over the bed.")
    m["pedal"] = {}
    for k in (36, 48, 60, 69, 84):
        off = C6.piano6("base+k1+p+s", [(0.0, 8.0, k, 80)], 8.0, [(0.0, 0)]).sum(1)
        on = C6.piano6("base+k1+p+s", [(0.0, 8.0, k, 80)], 8.0, [(0.0, 1)]).sum(1)
        m["pedal"][str(k)] = {"t60_off": t60(off), "t60_on": t60(on), "residual_off_db": residual(off, k), "residual_on_db": residual(on, k)}
    # 2. The velocity map.
    m["velocity"] = {}
    for model in ("base+k1+p", "base+k1+p+v"):
        row = {}
        for k in (21, 36, 60, 84, 96, 108):
            lv = [peak_db(C6.piano6(model, [(0.0, 0.5, k, v)], 0.5).sum(1)) for v in range(1, 128, 6)]
            row[str(k)] = {"levels": lv, "monotone": all(b > a for a, b in zip(lv, lv[1:])), "span_db": lv[-1] - lv[0]}
        m["velocity"][model] = row
    m["speeds"] = {"today": {v: 0.5 * 12 ** (v / 127) for v in (1, 52, 77, 102, 127)},
                   "se": {v: 2 ** ((v - 52) / 25) for v in (1, 52, 77, 102, 127)}}
    # 3. Re-striking: middle C repeated 30, 100, 250 and 500 ms apart, fresh strings against the same strings.
    pairs, t = [], 0.0
    for gap in (0.03, 0.1, 0.25, 0.5):
        pairs += [(t, gap + 1.5, 60, 80), (t + gap, 1.5, 60, 80)]; t += gap + 2.6
    fresh = C6.piano6("base+k1+p", pairs, t); same = C6.piano6("base+k1+p+re", pairs, t)
    lvl = min(C.lufs(fresh), C.lufs(same))
    res["clips"]["c-fresh"] = clip("c-fresh", C.match(fresh, -26), "Repeated C4, fresh strings", "As the study plays today: the second strike starts a second set of strings beside the first, both ringing.")
    res["clips"]["c-same"] = clip("c-same", C.match(same, -26), "Repeated C4, the same strings", "The second strike hits the strings the first set moving. 30, 100, 250 and 500 ms apart.")
    # The second strike's own sound, partial by partial: the pair less the first note alone, against a strike from
    # rest (the research's measure). Fresh strings give the strike from rest exactly (that is the null); the same
    # strings give each partial its own gain or loss, by where the strings were in their swing.
    m["restrike"] = {}
    t = 0.0
    single = C6.piano6("base+k1+p", [(0.0, 3.0, 60, 80)], 3.0).sum(1)
    def partials(y, a):
        i, w = int(round(a * FS)), int(0.3 * FS); seg = np.pad(y[i: i + w], (0, max(0, w - len(y[i: i + w])))) * np.hanning(w); X = np.abs(np.fft.rfft(seg, 1 << 17)); f = np.fft.rfftfreq(1 << 17, 1 / FS)
        B = bOf(60); out = []
        for n in range(1, 9):
            fn = n * 261.63 * math.sqrt((1 + B * n * n) / (1 + B)); out.append(20 * math.log10(X[(f > fn * 0.99) & (f < fn * 1.01)].max() + 1e-30))
        return np.array(out)
    for gap in (0.03, 0.1, 0.25, 0.5):
        n = int(round((t + gap) * FS)); first = np.zeros(len(fresh)); first[int(t * FS): int(t * FS) + len(single)] = single[: len(fresh) - int(t * FS)]
        ref = partials(np.concatenate([np.zeros(n), single])[: len(fresh)], t + gap)
        df = partials(fresh.sum(1) - first, t + gap) - ref; ds = partials(same.sum(1) - first, t + gap) - ref
        m["restrike"]["%d" % (gap * 1000)] = {"fresh_db": df.tolist(), "same_db": ds.tolist(), "fresh_spread_db": float(df.max() - df.min()), "same_spread_db": float(ds.max() - ds.min())}
        t += gap + 2.6
    # 4. Tuning against the bed.
    flat = C6.piano6("base+k1+p", ph); conc = C6.piano6("base+k1+p+st", ph)
    res["clips"]["c-flat-over"] = clip("c-flat-over", bed + C.match(flat, -24), "Flat, over your bed", "Each fundamental equal-tempered, as every clip so far.")
    res["clips"]["c-stretch-over"] = clip("c-stretch-over", bed + C.match(conc, -24), "Concert stretch, over your bed",
                                          "Each note's octaves matched to its own partials (2:1), from the model's own B: C2 -1 cent, C6 +3, C7 +11, C8 +33.")
    m["stretch_cents"] = {name: (lambda k: 0)(k) for name, k in ()}
    import subprocess
    def sc(k):
        def bOf(j): return math.exp(0.0926 * j - 13.64) if j >= 60 else 10 ** (-4 + 2 * max(0, j - 33) / 75)
        def octv(j): B = bOf(j); return 1200 * math.log2(math.sqrt((1 + 4 * B) / (1 + B)))
        if 60 <= k <= 71: return 0.0
        return sc(k - 12) + octv(k - 12) if k > 71 else sc(k + 12) - octv(k)
    m["stretch_cents"] = {str(k): sc(k) for k in (21, 24, 36, 48, 60, 72, 84, 96, 108)}
    # Clicks on each new clip.
    m["clicks"] = {}
    for cid, x, notes in (("dry", dry, ph), ("pedal", ped, ph), ("fresh", fresh, pairs), ("same", same, pairs), ("stretch", conc, ph)):
        m["clicks"][cid] = S6.clicks_of(x, notes)
    # Cost: the pedal's bank, shared, with the pedal down.
    import subprocess
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C6.BUILD, "cost6b.txt"); open(path, "w").write("\n".join(["%r %r %d %d" % n for n in ns] + ["pedal 0.0 1"]) + "\n")
    exe = C6.build()
    run = lambda mm: min(json.loads(subprocess.run([exe, "cost", mm, str(FS), "10", path], check=True, capture_output=True, text=True).stdout)["work"] for _ in range(3))
    m["cost"] = {"bank_per_second": (run("base+k1+p+s") - run("base+k1+p")) / 10}
    json.dump(res, open(os.path.join(HERE, "results6b.json"), "w"), indent=1, default=float)
    print(json.dumps(m, default=float)[:3000])

if __name__ == "__main__":
    main()
