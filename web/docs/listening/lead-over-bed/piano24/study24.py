"""Round 24's clips (9 Dec): the knock as a part of every note's onset in this register - its level (a) and its kind (b) - and a chromatic scan.

    python3 web/docs/listening/lead-over-bed/piano24/measure24.py   # (2): our onset's parts, measure24.json
    python3 web/docs/listening/lead-over-bed/piano24/split24.py     # (2): the thump part split at 0.7 f0, split24.json
    python3 web/docs/listening/lead-over-bed/piano24/study24.py     # results24.json and audio/
    python3 web/docs/listening/lead-over-bed/piano24/page24.py      # index.html
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano23", "piano22", "piano21", "piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common24 as C24
import study7 as S7
import study16 as S16
FS = C24.FS; C = C24.C; RES = os.path.join(HERE, "results24.json"); AUD = "+mic=audR"; BASE = "r24"
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
FIX = [("run", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 73, 74))], 2.6, "A4, B4, C5, C#5, D5, 0.4 s apart"),
       ("mid", fig(60), 3.0, "The mid figure, C4 E4 G4 C5 (C5 last, down at 1.08 s)"), ("top", fig(72), 3.0, "The top figure, C5 E5 G5 C6 (C5 first)")]
# (a) the onset lowered on every key; (b) the candidates for its kind, filled in from what (2) and the research find (CANDS)
A = [(0, ""), (3, "+onset24=-3"), (6, "+onset24=-6"), (9, "+onset24=-9")]
CANDS = json.load(open(os.path.join(HERE, "cands24.json"))) if os.path.exists(os.path.join(HERE, "cands24.json")) else []
SCAN_KEYS = list(range(55, 97)); SCAN_GAP = 1.0
SCAN = [(0.5 + SCAN_GAP * i, 0.5, k, 70) for i, k in enumerate(SCAN_KEYS)]; SCAN_S = 0.5 + SCAN_GAP * len(SCAN_KEYS) + 1.5
def _r(a): m, n, s, p = a; C24.any_piano(m, n, s, list(p)); return 0
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C24.build(); S7.C7.AUDIO = C24.AUDIO
    def put(cid, x, label, what, target=-29):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    cn, cs, cped = S16.chords_short(); ph = C.phrase()
    EAR = [c for c in CANDS if not c.get("blind_only")]
    models = [BASE + ex for _, ex in A] + [BASE + c["tokens"] for c in EAR]
    jobs = [(m + mic, n, s, ()) for m in models for _, n, s, _ in FIX for mic in ("", AUD)] + [(BASE + mic, SCAN, SCAN_S, ()) for mic in ("", AUD)]
    blind = [c for c in CANDS if c.get("blind")]
    jobs += [(m + mic, nn, ss, pp) for m in [BASE] + [BASE + c["tokens"] for c in blind] for mic in ("", AUD) for nn, ss, pp in ((ph, C.PHRASE_S, ()), (cn, cs, tuple(cped)))]
    with ProcessPoolExecutor(4) as E: list(E.map(_r, jobs))
    for pt, mic in (("pl", ""), ("au", AUD)): put("scan-%s" % pt, C24.any_piano(BASE + mic, SCAN, SCAN_S), "G3 to C7, each alone at mf", "The chromatic scan", -23)
    R["scan"] = [[nm(k), t] for t, _, k, _ in SCAN]
    for fx, n, s, what in FIX:
        for pt, mic in (("pl", ""), ("au", AUD)):
            for db, ex in A: put("a-%s-%d-%s" % (fx, db, pt), C24.any_piano(BASE + ex + mic, n, s), "As it is" if db == 0 else "Every onset -%d dB" % db, what)
            for c in EAR: put("b-%s-%s-%s" % (fx, c["id"], pt), C24.any_piano(BASE + c["tokens"] + mic, n, s), c["label"], what)
    for pt, mic in (("pl", ""), ("au", AUD)):
        for v, m in [("base", BASE)] + [(c["id"], BASE + c["tokens"]) for c in blind]:
            put("bl-ph-%s-%s" % (v, pt), C24.any_piano(m + mic, ph), v, "The phrase", -23); put("bl-ch-%s-%s" % (v, pt), C24.any_piano(m + mic, cn, cs, cped), v, "The four chords, pedalled", -23)
    R["cands"] = CANDS; R["fix"] = [[f, w] for f, _, _, w in FIX]; save(); print("done", flush=True)
if __name__ == "__main__": main()
