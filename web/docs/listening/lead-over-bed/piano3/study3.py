"""Round 3's clips and costs (7 Dec).

    python3 web/docs/listening/lead-over-bed/piano3/study3.py      # audio/, results3.json
    python3 web/docs/listening/lead-over-bed/piano3/page3.py       # index.html

Matched as rounds 1 and 2 (BS.1770's K weighting, ungated): keys and the top at -29 LUFS, the
phrase alone at -23, over the bed the bed at -27 and the lead at -24 before they are summed.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common3 as C3
from measures3 import BEST
C = C3.C

VARIANTS = [
    ("felt", "Felt piano, today", "The bank's piano (the core), for reference."),
    ("fit", "Round 2's Fitted", "The base: what you heard as the best yet."),
    ("full-fit", "Round 2's Full", "Fitted and the rest, with the laid-on knock and damper noise you heard as clicks."),
    ("full-fit-quiet", "Full, its noises out", "Round 2's Full less only its laid-on knock and damper noise."),
    ("fit+knock", "Fitted + knock from the force", "The hammer's own force also drives the board (the frame's path): the knock scales with the strike."),
    ("fit+board", "Fitted + dense board", "A shared board of 256 modes in stereo in place of round 1's ten."),
    ("fit+toploss", "Fitted + the top dies sooner", "From C5 up the aftersound shortens to 1.5 s at C7, and the loss filter is fitted to the eighth partial."),
    ("fit+unison", "Fitted + wider unisons", "Each note's strings 0.3 to 2 cents apart, drawn per key (the research), where round 2 had 0.5 to 1."),
    ("fit+stretch", "Fitted + the top's stretch", "The inharmonicity from middle C up by Rigaud's law, about twice round 2's at C7."),
    ("fit+voiced", "Fitted + voiced top", "From C5 up the hammer lighter (towards Chaigne and Askenfelt's masses) and its felt harder."),
    ("fit+wide", "Fitted + keys across the stereo", "Each key panned by its place along the bridge, A0 left to C8 right."),
    (BEST, "Round 3's best", "Fitted with the force knock, the dense board, the top dying sooner, the top's stretch, the voiced top and the keys across the stereo."),
]

def keys_demo():
    """C2, C4 and C6, each struck soft (40), mezzo (80) and hard (120), held 1.4 s (round 2's)."""
    ns, t = [], 0.0
    for k in (36, 60, 84):
        for v in (40, 80, 120): ns.append((t, 1.4, k, v)); t += 1.7
    return ns

def top_demo():
    """The top alone, C5 to C7: a line up and down at 80, a chord of C6 E6 G6, then C6 at 40, 80 and 120."""
    ns, t = [], 0.0
    for k in (72, 76, 79, 84, 88, 91, 96, 91, 88, 84):
        ns.append((t, 0.35, k, 80)); t += 0.3
    t += 0.4
    for i, k in enumerate((84, 88, 91)): ns.append((t + 0.01 * i, 1.6, k, 90))
    t += 2.0
    for v in (40, 80, 120): ns.append((t, 1.2, 84, v)); t += 1.5
    return ns, t + 0.5

def write(name, y):
    old = C.AUDIO; C.AUDIO = C3.AUDIO
    try: C.write_mp3(name, y)
    finally: C.AUDIO = old
    return "audio/%s.mp3" % name

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=write(name, y), lufs=round(C.lufs(y), 1), peak=round(C.peak_db(y), 1), **extra)

def slug(model): return model.replace("+", "-")

def cost():
    """Seconds of work per voice-second, sixteen notes held ten seconds, best of five (rounds 1 and 2's);
    and the dense board, once for the instrument: Fitted with it less Fitted without, per second."""
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C3.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    run = lambda m: min(json.loads(subprocess.run([C3.PIANO3, "cost", m, str(C3.FS), "10", path], check=True,
                                                  capture_output=True, text=True).stdout)["work"] for _ in range(5))
    base, board, best = run("fit+"), run("fit+board"), run(BEST)
    out = {"fit_per_voice": base / 160, "best_per_voice_without_board": (best - (board - base)) / 160,
           "board_per_second": (board - base) / 10}
    print(out, flush=True)
    return out

def main():
    phrase = C.phrase(); res = {"clips": {}}
    top, top_s = top_demo()
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["keys-" + s] = clip("keys-" + s, C.match(C3.any_piano(model, keys_demo(), 15.8), -29), label, "keys", what=what)
        res["clips"]["top-" + s] = clip("top-" + s, C.match(C3.any_piano(model, top, top_s), -29), label, "top", what=what)
        res["clips"]["alone-" + s] = clip("alone-" + s, C.match(C3.any_piano(model, phrase), -23), label, "alone", what=what)
    bed = C.match(C.render(dict(C.BASE, **C.BED), phrase), -27)
    res["clips"]["bed"] = clip("bed", bed, "Your bed alone", "bed", what="Your setup code as sent, through the core.")
    for model, label, what in VARIANTS:
        s = slug(model)
        res["clips"]["over-" + s] = clip("over-" + s, bed + C.match(C3.any_piano(model, phrase), -24), label + " over the bed", "over", what=what)
    # The best in the room: through the instrument's own Reverb at its switch's Mix of 15 (scope/plane.h).
    lab, what = "Round 3's best, in the room", "The same phrase through the instrument's own Reverb at a Mix of 15, its switch's start."
    dry = C3.piano3(BEST, phrase)
    res["clips"]["room-best"] = clip("room-best", C.match(C3.room(dry, 0.15), -23), lab, "alone", what=what)
    res["clips"]["room-top"] = clip("room-top", C.match(C3.room(C3.piano3(BEST, top, top_s), 0.15), -29), lab, "top", what="The top alone, the same.")
    res["cost"] = cost()
    json.dump(res, open(os.path.join(HERE, "results3.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
