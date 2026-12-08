"""Round 11's second part (8 Dec): the bass a little darker, and a check that a voicing change does not muffle the piano.

    python3 web/docs/listening/lead-over-bed/piano11/bass11.py      # the two darker bass hammers: tables/hr_bs1.txt, hr_bs2.txt
    python3 web/docs/listening/lead-over-bed/piano11/study11b.py    # their voicings, clips and measures, into results11.json
    python3 web/docs/listening/lead-over-bed/piano11/page11.py      # index.html

The owner on round 10: 1b "very pure, much more like a piano in a typical setting", 1 "almost muffled" - and the evenness measure, which
reads loudness, called them alike. So the check is brightness: in the middle register (A3 to E4, each key alone, its first 300 ms, the two
channels summed) the spectral centroid and the share of the energy above 2 kHz, at pp, mf and ff. Every change from here is read on it.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common11 as C11, common10 as C10
import fit10 as F
import study10 as S10
import study7 as S7
import bass11 as B11
F.C10 = C11; S10.C10 = C11; S10.H.C10 = C11
C = C11.C; FS = C11.FS
MID = range(57, 65); TOUCH = (("pp", 35), ("mf", 70), ("ff", 110))

def spectrum(y, t=0.3):
    seg = y[:int(t * FS)] * np.hanning(int(t * FS)); return np.fft.rfftfreq(len(seg), 1 / FS), np.abs(np.fft.rfft(seg)) ** 2
def centroid(y):
    f, X = spectrum(y); return float((f * X).sum() / X.sum())
def above(y, cut=2000):
    f, X = spectrum(y); return 10 * math.log10(X[f > cut].sum() / X.sum() + 1e-30)
def muffle(any_piano, model):
    """Brightness in the middle register by touch: the mean over the eight keys of the share above 2 kHz (dB) and of the centroid (Hz)."""
    out = {}
    for tag, v in TOUCH:
        ys = [any_piano(model, [(0.0, 1.5, k, v)], 1.5).sum(1) for k in MID]
        out[tag] = {"above_2k_db": float(np.mean([above(y) for y in ys])), "centroid_hz": float(np.mean([centroid(y) for y in ys])),
                    "keys_above_2k_db": [above(y) for y in ys]}
    return out
def bass_centroid(any_piano, model):
    return {"%d-%s" % (k, tag): centroid(any_piano(model, [(0.0, 1.5, k, v)], 1.5).sum(1)) for k in B11.KEYS for tag, v in (("pp", 26), ("ff", 114))}   # 0.5 and 5 m/s, as bass11.py

# ---- the nulls: each measure reads a known input as it is, and tells a dark tone from a bright one ----
_t = np.arange(FS) / FS
assert abs(centroid(np.sin(2 * np.pi * 440 * _t)) - 440) < 5, "a 440 Hz tone's centroid is 440"
assert above(np.sin(2 * np.pi * 440 * _t)) < -60 and above(np.sin(2 * np.pi * 3000 * _t)) > -0.1, "above 2 kHz: none of A4, all of 3 kHz"

def main():
    R = json.load(open(os.path.join(HERE, "results11.json")))
    out = {"fits": {}, "muffle": {}, "bass": {}, "evenness": {}, "bass_detail": {}, "clips": {}}
    out["muffle"]["1"] = muffle(C10.any_piano, "r10+vt=v1")
    out["muffle"]["1b"] = muffle(C10.any_piano, "r10+hr=rr0b+vt=r1")
    print("muffle 1/1b", {k: {t: round(x[t]["above_2k_db"], 1) for t in x} for k, x in out["muffle"].items()}, flush=True)
    for nm in ("bs1", "bs2"):   # a fit already written is kept (a restart of the container lost one run half-way)
        if not os.path.exists(os.path.join(C11.TABLES, "vt_v%s.txt" % nm)): out["fits"]["v" + nm] = F.fit_voicing("r11+hr=" + nm, "v" + nm)
    M = [("r11", "Base", "Round 11's base: 6R at rank 24, voiced across touch."),
         ("r11+hr=bs1+vt=vbs1", "0b. Bass a third darker", "The hammer's f_max under C2 scaled by %.2f, easing back to the research's by C4; re-voiced."),
         ("r11+hr=bs2+vt=vbs2", "0b. Bass two thirds darker", "Scaled by %.2f; re-voiced.")]
    bj = json.load(open(os.path.join(HERE, "bass11.json")))
    M[1] = (M[1][0], M[1][1], M[1][2] % bj["steps"]["bs1"]["scale"]); M[2] = (M[2][0], M[2][1], M[2][2] % bj["steps"]["bs2"]["scale"])
    out["variants"] = M
    out["bass"]["old"] = {"brightness_db": bj["old"]["brightness_db"], "partials": bj["old"]["partials"], "centroid": bass_centroid(C10.any_piano, "r10")}
    for m, _, _ in M:
        out["muffle"][m] = muffle(C11.any_piano, m)
        b, n = B11.brightness(C11.any_piano, m)
        out["bass"][m] = {"brightness_db": b, "partials": n, "centroid": bass_centroid(C11.any_piano, m)}
        out["evenness"][m] = S10.evenness(m); out["bass_detail"][m] = S10.bass(m)
        print(m, out["bass"][m]["brightness_db"], {t: round(x["above_2k_db"], 1) for t, x in out["muffle"][m].items()}, flush=True)
    S7.C7.AUDIO = C11.AUDIO
    lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); ph = C.phrase()
    for i, (m, label, what) in enumerate(M):
        def put(kind, x, target):
            cid = "%s-b%d" % (kind, i); out["clips"][cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
        put("lows", C11.any_piano(m, lo, lo_s), -29); put("oct", C11.any_piano(m, oc, oc_s), -29)
        put("lh", C11.any_piano(m, lh, lh_s, lh_ped), -23); put("alone", C11.any_piano(m, ph), -23)
        for dyn, vel in TOUCH:
            ns, secs = S10.middle_run(vel); put("mid" + dyn, C11.any_piano(m, ns, secs), -29)
    R["bass11"] = out
    json.dump(R, open(os.path.join(HERE, "results11.json"), "w"), indent=1, default=float)
    print("done", flush=True)

if __name__ == "__main__":
    main()
