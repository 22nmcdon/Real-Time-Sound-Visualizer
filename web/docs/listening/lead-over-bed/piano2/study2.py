"""Round 2's clips and costs (7 Dec).

    python3 web/docs/listening/lead-over-bed/piano2/study2.py      # audio/, results2.json
    python3 web/docs/listening/lead-over-bed/piano2/page2.py       # index.html

Matched as round 1's were (BS.1770's K weighting, ungated; round 1's common.py):
the pianos alone at -23 LUFS, the keys at -29, over the bed the bed at -27 and
the lead at -24 before they are summed. Felt piano and the bed are the core;
round 1's C is ../piano.h; everything else is piano2.h.
"""
import json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common2 as C2
C = C2.C

VARIANTS = [
    ("felt", "Felt piano, today", "The bank's piano (the core), for reference."),
    ("guide", "Round 1's C", "Two coupled waveguide strings everywhere, struck by a fixed pulse: what you heard on 7 Dec."),
    ("pulse", "Round 2 strings, round 1's pulse", "Round 2's strings (one, two or three a note, on one bridge) struck by round 1's pulse: the strings alone changed."),
    ("power", "Round 2 hammer: power law", "The strings, struck by a felt hammer that interacts with them: F = K d^p (Chaigne and Askenfelt)."),
    ("hc", "Round 2 hammer: Hunt-Crossley", "The same, the felt losing energy as it is squeezed fast (Hunt and Crossley)."),
    ("stulov", "Round 2 hammer: Stulov", "The same, the felt with a memory, stiffer to a fast blow (Stulov)."),
    ("fit", "Round 2 hammer: fitted", "Stulov's felt on the research's hammer masses, its stiffness fitted key by key to Askenfelt and Jansson's contact times (4 ms bass, 2 ms middle C, under 1 ms top)."),
    ("full-fit", "Round 2 full: fitted and the rest", "The fitted hammer, sympathetic strings, the bass's phantom partials, the knock, the damper landing, a 32-resonance board."),
]
PEDALS = [(0.1, 1), (1.98, 0), (2.1, 1), (3.98, 0), (4.1, 1), (5.98, 0), (6.1, 1), (9.0, 0)]

def keys_demo():
    """C2, C4 and C6, each struck soft (40), mezzo (80) and hard (120), held 1.4 s."""
    ns, t = [], 0.0
    for k in (36, 60, 84):
        for v in (40, 80, 120): ns.append((t, 1.4, k, v)); t += 1.7
    return ns

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y),
                lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)

def write(name, y):
    """Round 1's mp3 writer, into this directory's audio/."""
    old = C.AUDIO; C.AUDIO = C2.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name

def cost():
    """Seconds of work per voice-second, sixteen notes held ten seconds (round 1's measure), best of five.
    The sympathetic strings are a hand's, not a voice's: their share is the full model less itself
    without them, per second, with the pedal up (the twenty strings above F6) and down (all but the
    sixteen sounding)."""
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C2.BUILD, "cost.txt")
    def run(model, pedal):
        open(path, "w").write(C2.notes_text(ns, [(0.0, 1)] if pedal else []))
        return min(json.loads(subprocess.run([C2.PIANO2, "cost", model, str(C2.FS), "10", path], check=True,
                                             capture_output=True, text=True).stdout)["work"] for _ in range(5))
    out = {m: run(m, 0) / 160.0 for m in ("pulse", "power", "hc", "stulov", "fit", "full-fit-nos")}
    out["sympathy_up_per_second"] = (run("full-fit", 0) - run("full-fit-nos", 0)) / 10.0
    out["sympathy_down_per_second"] = (run("full-fit", 1) - run("full-fit-nos", 1)) / 10.0
    print(out, flush=True)
    return out

def main():
    phrase = C.phrase(); res = {"clips": {}}
    for model, label, what in VARIANTS:
        y = C.match(C2.any_piano(model, keys_demo(), 15.8), -29)
        res["clips"]["keys-" + model] = clip("keys-" + model, y, label, "keys", what=what)
        x = C.match(C2.any_piano(model, phrase), -23)
        res["clips"]["alone-" + model] = clip("alone-" + model, x, label, "alone", what=what)
    bed = C.match(C.render(dict(C.BASE, **C.BED), phrase), -27)
    res["clips"]["bed"] = clip("bed", bed, "The owner's bed alone", "bed", what="Your setup code as sent, through the core.")
    for model, label, what in VARIANTS:
        mix = bed + C.match(C2.any_piano(model, phrase), -24)
        res["clips"]["over-" + model] = clip("over-" + model, mix, label + " over the bed", "over", what=what)
    lab = "Round 2 full, with the pedal"
    what = "As Round 2 full, the sustain pedal changed at each chord (down 0.1 s after it, up just before the next)."
    x = C.match(C2.piano2("full-fit", phrase, C.PHRASE_S, PEDALS), -23)
    res["clips"]["alone-pedal"] = clip("alone-pedal", x, lab, "alone", what=what)
    res["clips"]["over-pedal"] = clip("over-pedal", bed + C.match(C2.piano2("full-fit", phrase, C.PHRASE_S, PEDALS), -24), lab + " over the bed", "over", what=what)
    # The force each hammer puts into middle C and C2, for the page's drawing.
    res["forces"] = {}
    for model in ("pulse", "power", "hc", "stulov", "fit"):
        for key in (36, 60, 84):
            for v in (30, 80, 120):
                f = C2.probe(model, key, v)["force"]
                res["forces"]["%s-%d-%d" % (model, key, v)] = [round(float(a), 3) for a in f[: int(0.004 * C2.FS)]]
    res["cost"] = cost()
    json.dump(res, open(os.path.join(HERE, "results2.json"), "w"), indent=1)

AUDIO = C2.AUDIO
if __name__ == "__main__":
    main()
