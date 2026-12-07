"""What sits behind the top notes (round 8's addition, 7 Dec): what the board regions add to the treble, heard as the
exact difference and measured note by note, and the parent session's suspicion - single board modes standing out where
the board's modes are sparse - tried by making the board's modes two and four times as dense above 300 Hz.

    python3 web/docs/listening/lead-over-bed/piano8/behind8.py     # audio/behind-*.mp3, behind8.json

Each difference is two renders of the same notes by the same binary, subtracted sample for sample, under the gain the
base's clip gets, so the clip is only what changes. The null: base minus base must be silent (every sample nought).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano7")); sys.path.insert(0, os.path.join(LOB, "piano6"))
import common8 as C8
import study7 as S7
import study8 as S8
from study6b import t60, bOf
C = C8.C; FS = C8.FS
NOTES = {72: "C5", 84: "C6", 96: "C7", 108: "C8"}
PAIRS = [("r8+regions", "r8", "regions"), ("r8+regions+balanced", "r8", "balanced"),
         ("r8+regions+dense=2", "r8+dense=2", "dense2"), ("r8+regions+dense=4", "r8+dense=4", "dense4")]
N, HOP = 4096, 1024

def stft(y):
    w = np.hanning(N); fr = [np.abs(np.fft.rfft(y[i:i + N] * w)) ** 2 for i in range(0, len(y) - N, HOP)]
    return np.array(fr), np.fft.rfftfreq(N, 1 / FS), (np.arange(len(fr)) * HOP + N / 2) / FS
def partial_hz(k, n): f0 = 440 * 2 ** ((k - 69) / 12); B = bOf(k); return n * f0 * math.sqrt(1 + B * n * n) / math.sqrt(1 + B)
def width(fm): return max(25, 0.015 * fm)
def onmask(f, k):
    on = np.zeros_like(f, bool)
    for n in range(1, 60): on |= np.abs(f - partial_hz(k, n)) < width(partial_hz(k, n))
    return on
def lvl(S, t, sel, t0, t1): T = (t >= t0) & (t < t1); return 10 * math.log10(S[T][:, sel].sum() + 1e-30)

# ---- the nulls ----
_t = np.arange(int(2.0 * FS)) / FS
_tone = sum(np.exp(-_t) * np.sin(2 * np.pi * partial_hz(84, n) * _t) / n for n in range(1, 6))
_S, _f, _tt = stft(_tone); _on = onmask(_f, 84)
# The Hann window's leakage past the bands reads a pure sum of partials at -33 dB off them, so -30 is the floor.
assert lvl(_S, _tt, ~_on, 0.1, 1.5) - lvl(_S, _tt, _on, 0.1, 1.5) < -30, "a sum of C6's partials must read as on its partials"
_noise = np.random.default_rng(8).standard_normal(len(_t)); _S, _, _ = stft(_noise)
assert lvl(_S, _tt, ~_on, 0.1, 1.5) - lvl(_S, _tt, _on, 0.1, 1.5) > 5, "white noise must read mostly off them"
# "r8+dense=1" is the base by another name (density one is no change), so it is rendered afresh, not read from the
# cache: two runs of the binary must agree to the sample, and regions must not.
_y = C8.any_piano("r8", [(0, 2.0, 84, 80)], 3.5)
assert np.abs(_y - C8.any_piano("r8+dense=1", [(0, 2.0, 84, 80)], 3.5)).max() == 0, "base minus base must be silent"
assert np.abs(_y - C8.any_piano("r8+regions", [(0, 2.0, 84, 80)], 3.5)).max() > 1e-3, "regions minus base must not be"

def note(m, k): return C8.any_piano(m, [(0.0, 2.0, k, 80)], 3.5)

def measure(model, ref, k):
    """What `model` changes against `ref` on key k alone at 80, held 2 s."""
    a, b = note(ref, k), note(model, k); am, bm = a.mean(1), b.mean(1); d = bm - am
    A, f, t = stft(am); Bs, _, _ = stft(bm); D, _, _ = stft(d); on = onmask(f, k)
    parts = []
    for n in range(1, 9):
        fm = partial_hz(k, n)
        if fm > 15000: break
        sel = np.abs(f - fm) < width(fm)
        parts.append({"n": n, "hz": fm, "change_db": lvl(Bs, t, sel, 1, 2) - lvl(A, t, sel, 1, 2), "share_db": lvl(A, t, sel, 1, 2) - lvl(A, t, np.ones_like(on), 1, 2)})
    allf = np.ones_like(on)
    return {"diff_vs_note_db": lvl(D, t, allf, 0.1, 2) - lvl(A, t, allf, 0.1, 2),
            "diff_on_partials_share_db": lvl(D, t, on, 0.1, 2) - lvl(D, t, allf, 0.1, 2),
            "off_partials_change_db": lvl(Bs, t, ~on, 0.1, 2) - lvl(A, t, ~on, 0.1, 2),
            "t60_diff": t60(d), "t60_note": t60(am), "partials": parts}

def main():
    res = {"pairs": {}, "swing": {}, "clips": {}}
    for model, ref, name in PAIRS:
        res["pairs"][name] = {NOTES[k]: measure(model, ref, k) for k in NOTES}
        sw = []
        for k in range(72, 109, 3):
            # Only the partials within 40 dB of the note's strongest at 1-2 s: above C5 the rest are 50 to 170 dB down there,
            # and counting them read a change of 14 dB at C8's second partial, 156 dB under its first, as if heard.
            m = measure(model, ref, k); sw += [p["change_db"] for p in m["partials"] if p["share_db"] > -40]
        sw = np.array(sw)
        res["swing"][name] = {"rms_db": float(np.sqrt((sw ** 2).mean())), "worst_db": float(sw[np.argmax(np.abs(sw))]), "over_6db": float((np.abs(sw) > 6).mean())}
        print(name, res["swing"][name], flush=True)
    tp, tp_s = S8.top_passage()
    S7.C7.AUDIO = C8.AUDIO
    for what, notes, secs, target in (("top", tp, tp_s, -23), ("C6", [(0.0, 2.0, 84, 80)], 3.5, -29), ("C7", [(0.0, 2.0, 96, 80)], 3.5, -29)):
        for model, ref, name in PAIRS:
            if name == "dense2": continue   # measured, not played: the page plays four times as dense
            a, b = C8.any_piano(ref, notes, secs), C8.any_piano(model, notes, secs)
            g = 10 ** ((min(target, C.lufs(a) - C.peak_db(a) - 1.0) - C.lufs(a)) / 20)
            d = (b - a) * g
            if C.peak_db(d) > -1: g *= 10 ** ((-1 - C.peak_db(d)) / 20); d = (b - a) * g   # said on the page if it happens
            cid = "behind-%s-%s" % (what, name)
            extra = {"ref": S7.clip(cid + "-ref", a * g, "The base it is taken from", "behind")} if name == "regions" else {}
            res["clips"][cid] = S7.clip(cid, d, "What regions add", "behind", gain_db=20 * math.log10(g), **extra)
    json.dump(res, open(os.path.join(HERE, "behind8.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    main()
