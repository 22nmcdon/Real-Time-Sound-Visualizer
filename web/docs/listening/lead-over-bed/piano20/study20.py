"""Round 20's clips and measures (9 Dec): the knock looked for by ablation, and the damper's two ways offered side by side.

    python3 web/docs/listening/lead-over-bed/piano20/study20.py     # results20.json and audio/
    python3 web/docs/listening/lead-over-bed/piano20/page20.py      # index.html

The base ("r20") is round 19's to the bit. Every part is taken out alone, everything else the base; every clip matched for loudness.
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common20 as C20
import knock20 as K
import study16 as S16
import study7 as S7
C = C20.C; RES = os.path.join(HERE, "results20.json"); AUD = "+mic=audR"; BEST = "r20"
CLIPS = [("mid", 60, "The mid figure as written: listen to C5, the last note (down at 1.08 s)", "knocks"),
         ("mid2", 62, "The mid figure up a tone: listen to D4, the first note (down at 0.00 s), and D5, the last (1.08 s, no knock)", "knocks (D4)"),
         ("top", 72, "The top figure as written: listen to C5, the first note (down at 0.00 s)", "knocks"),
         ("top2", 74, "The top figure up a tone: listen to D5, the first note (down at 0.00 s) - the control, no knock", "no knock")]
PARTS = [("as", "", "As it is"), ("soft", "+feltk=0.5", "The hammer felt half as stiff (longer contact)"), ("hr14", "+hr=lt14", "Round 14's hammer table (before the lighter hammer reached C8)"),
         ("noduplex", "+-duplex", "No duplex lengths"), ("noroom", "+-room=studio14+-rm14", "No room"), ("notilt", "+atilt=-10", "The audience's +12 dB over 3 kHz off (audience only)"),
         ("flattrim", "+trimnb16", "Every key's loudness trim at its neighbours' (the per-key trims flattened)"), ("notone", "+-tone=t16", "No treble voicing table (every key's shelves flat)"),
         ("noknock", "+noknock16+nolow16", "No keybed knock and no thump under the fundamental"), ("nodry", "+dry=-200", "No direct string sound (the board alone)"),
         ("nohalo", "+nohalo", "No undamped treble strings"), ("nolowmean", "+-lowmean", "Round 15's thump split off")]
def _r(a): m, n, s, p = a; C20.any_piano(m, n, s, list(p)); return 0
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C20.build(); S7.C7.AUDIO = C20.AUDIO
    def put(cid, x, label, what, target):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    jobs = [(BEST + ex + mic, K.fig(root), 3.0, ()) for _, ex, _ in PARTS for _, root, _, _ in CLIPS for mic in ("", AUD)]
    with ProcessPoolExecutor(4) as E: list(E.map(_r, jobs))
    for cid, root, what, lab in CLIPS:
        for pt, mic in (("pl", ""), ("au", AUD)):
            for p, ex, name in PARTS:
                if p == "notilt" and pt == "pl": continue
                put("ab-%s-%s-%s" % (cid, p, pt), C20.any_piano(BEST + ex + mic, K.fig(root), 3.0), name, what + (", at the player" if pt == "pl" else ", at the audience"), -29)
    R["parts"] = PARTS; R["clipset"] = CLIPS; save(); print("ablations", flush=True)
    # the measure search, kept as it ran (knock20.py)
    rows = []
    for c, r, j, l in K.LABELS:
        for pt, mic in (("pl", ""), ("au", AUD)):
            n = K.fig(r); rows.append({"clip": c, "point": pt, "label": l, "features": K.features(C20.any_piano(BEST + mic, n, 3.0), n, j)})
    names = list(rows[0]["features"].keys())
    me["search"] = {"rows": rows, "spearman": {pt: {nm: K.spearman([q["features"][nm] for q in rows if pt == "both" or q["point"] == pt], [q["label"] for q in rows if pt == "both" or q["point"] == pt]) for nm in names} for pt in ("pl", "au", "both")}}
    save(); print("search", flush=True)
    # the damper's two ways, side by side
    cn, cs, cped = S16.chords_short()
    for lab, m, name in (("base", BEST, "The base: the contact smoothed, no bounce"), ("bounce", BEST + "+-nobounce18", "The contact smoothed, the bounce kept (round 18's ablation 12)")):
        put("dm-ch-%s" % lab, C20.any_piano(m + AUD, cn, cs), name, "The four chords at the audience, no pedal", -23)
        put("dm-chp-%s" % lab, C20.any_piano(m + AUD, cn, cs, cped), name, "The four chords at the audience, pedalled", -23)
        put("dm-ph-%s" % lab, C20.any_piano(m + AUD, C.phrase()), name, "The phrase at the audience", -23)
    save(); print("done", flush=True)
if __name__ == "__main__": main()
