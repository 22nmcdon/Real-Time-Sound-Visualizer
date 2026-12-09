"""Round 23's clips and measures (9 Dec): the sound itself tested - C5's and D5's onsets swapped, C5's body raised, the voicing smoothed.

    python3 web/docs/listening/lead-over-bed/piano23/smooth23.py    # (3)'s tables
    python3 web/docs/listening/lead-over-bed/piano23/study23.py     # results23.json and audio/
    python3 web/docs/listening/lead-over-bed/piano23/page23.py      # index.html

(1) is rendered, not resampled: the key struck with the other key's settings (keyas23: its hammer, treble voicing, loudness trims, thump
trim and keybed knock; its strings and pitch its own) is a second render of the whole clip, the same as the first to the sample until that
key's down; the two are joined by an equal-power crossfade from 26 to 34 ms after its key-down, so the first 30 ms are the other key's
onset and the rest its own body. (2) is a model switch (body23), a gain on the voice from 30 ms ramped over 10 ms.
"""
import json, math, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano22", "piano21", "piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common23 as C23
import study7 as S7
import study16 as S16
FS = C23.FS; C = C23.C; RES = os.path.join(HERE, "results23.json"); AUD = "+mic=audR"; BASE = "r23"
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
def graft(a, b, on):
    """a until `on` + 26 ms ... b before it: b's first 30 ms after `on`, a's after, joined equal-power over 26 to 34 ms."""
    out = a.copy(); i0, i1 = int((on + 0.026) * FS), int((on + 0.034) * FS); t = np.linspace(0, 1, i1 - i0)[:, None]
    out[:i0] = b[:i0]; out[i0:i1] = b[i0:i1] * np.cos(0.5 * np.pi * t) + a[i0:i1] * np.sin(0.5 * np.pi * t); return out
SWAP = [(72, 74, "mid", fig(60), 3.0, 1.08, "C5 last in the mid figure (C5 down at 1.08 s)"), (72, 74, "top", fig(72), 3.0, 0.0, "C5 first in the top figure (down at 0.00 s)"),
        (72, 74, "alone", [(0.3, 1.5, 72, 70)], 2.3, 0.3, "C5 alone (down at 0.30 s)"),
        (74, 72, "mid", fig(62), 3.0, 1.08, "D5 last in the mid figure up a tone (D5 down at 1.08 s)"), (74, 72, "top", fig(74), 3.0, 0.0, "D5 first in the top figure up a tone (down at 0.00 s)"),
        (74, 72, "alone", [(0.3, 1.5, 74, 70)], 2.3, 0.3, "D5 alone (down at 0.30 s)")]
BODY = [(0, ""), (3, "+body23=72,73:3"), (6, "+body23=72,73:6"), (9, "+body23=72,73:9")]
FIX = [("mid", fig(60), 3.0, "The mid figure as written: listen to C5, the last note (down at 1.08 s)"), ("top", fig(72), 3.0, "The top figure as written: listen to C5, the first note (down at 0.00 s)"),
       ("run", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 73, 74))], 2.6, "A4, B4, C5, C#5, D5: listen to C5 (down at 0.80 s) and C#5 (1.20 s)"),
       ("ctl", fig(74), 3.0, "The control, the top figure up a tone: listen to D5, the first note (down at 0.00 s)")]
SM = [("base", BASE, "As it is (the base)"), ("s", BASE + "+tone=s23+vt=s23", "The treble voicing smoothed, the loudness fitted again"), ("sm", BASE + "+tone=s23+vt=s23m", "... and the loudness trims smoothed too")]
def _r(a): m, n, s, p = a; C23.any_piano(m, n, s, list(p)); return 0
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C23.build(); S7.C7.AUDIO = C23.AUDIO
    def put(cid, x, label, what, target=-29):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    cn, cs, cped = S16.chords_short(); ph = C.phrase()
    jobs = [(BASE + ex + mic, n, s, ()) for k, j, _, n, s, _, _ in SWAP for ex in ("", "+keyas23=%d:%d" % (k, j)) for mic in ("", AUD)]
    jobs += [(BASE + ex + mic, n, s, ()) for _, ex in BODY for _, n, s, _ in FIX for mic in ("", AUD)]
    jobs += [(m + mic, n, s, ()) for _, m, _ in SM for _, n, s, _ in FIX for mic in ("", AUD)] + [(m + mic, nn, ss, pp) for _, m, _ in SM for mic in ("", AUD) for nn, ss, pp in ((ph, C.PHRASE_S, ()), (cn, cs, tuple(cped)))]
    with ProcessPoolExecutor(4) as E: list(E.map(_r, jobs))
    # (1) the swap
    ck = {}
    for k, j, fx, n, s, on, what in SWAP:
        for pt, mic in (("pl", ""), ("au", AUD)):
            a = C23.any_piano(BASE + mic, n, s); b = C23.any_piano(BASE + "+keyas23=%d:%d" % (k, j) + mic, n, s); g = graft(a, b, on)
            assert on == 0 or np.abs(a[:int(on * FS)] - b[:int(on * FS)]).max() == 0   # the two renders are one until the key goes down
            put("sw-%s-%s-as-%s" % (nm(k), fx, pt), a, "%s as it is" % nm(k), what); put("sw-%s-%s-gr-%s" % (nm(k), fx, pt), g, "%s with %s's onset (its first 30 ms)" % (nm(k), nm(j)), what)
            ck["%s %s %s" % (nm(k), fx, pt)] = {"as": S7.clicks_of(a, n), "graft": S7.clicks_of(g, n)}
    me["swap_clicks"] = ck; save(); print("swap", flush=True)
    # (2) the body raised
    for fx, n, s, what in FIX:
        for db, ex in BODY:
            for pt, mic in (("pl", ""), ("au", AUD)):
                put("bd-%s-%d-%s" % (fx, db, pt), C23.any_piano(BASE + ex + mic, n, s), "C5's and C#5's body %s" % ("as it is" if db == 0 else "+%d dB from 30 ms" % db), what)
    save(); print("body", flush=True)
    # (3) the voicing smoothed: ear tests and the blind
    for fx, n, s, what in FIX:
        for v, m, name in SM:
            for pt, mic in (("pl", ""), ("au", AUD)): put("sm-%s-%s-%s" % (fx, v, pt), C23.any_piano(m + mic, n, s), name, what)
    for v, m, _ in SM:
        for pt, mic in (("pl", ""), ("au", AUD)):
            put("bl-ph-%s-%s" % (v, pt), C23.any_piano(m + mic, ph), v, "The phrase", -23); put("bl-ch-%s-%s" % (v, pt), C23.any_piano(m + mic, cn, cs, cped), v, "The four chords, pedalled", -23)
    tabs = {}
    for t in ("tone_t16", "tone_s23"): tabs[t] = {int(l.split()[0]): float(l.split()[1]) for l in open(os.path.join(C23.TABLES, t + ".txt"))}
    for t in ("vt_n5", "vt_s23", "vt_s23m"): tabs[t] = {int(l.split()[0]): float(l.split()[2]) for l in open(os.path.join(C23.TABLES, t + ".txt"))}
    me["tables"] = {t: {str(k): v for k, v in d.items()} for t, d in tabs.items()}
    me["smooth"] = json.load(open(os.path.join(HERE, "smooth23.json")))
    save(); print("done", flush=True)
if __name__ == "__main__": main()
