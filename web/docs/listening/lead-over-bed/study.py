"""The lead-over-bed study's clips and numbers (5 Dec).

    python3 web/docs/listening/lead-over-bed/study.py     # audio/, results.json
    python3 web/docs/listening/lead-over-bed/page.py      # index.html

The bed and Felt piano are the core (render_cpp, core/include untouched); the
three modelled pianos are piano.h, a study-only header. Every clip is matched in
loudness by BS.1770's K weighting, ungated (common.py's lufs): the pianos alone
at -23 LUFS (single notes, with silence between, at -29); over the bed, the bed
at -27 and the lead at -24 before they are summed, so the only thing that differs between those clips is the piano. The
two "in one instrument" clips are the core's own sum, matched as a whole to
the mixes' loudness. Mixes are summed after each part's own limiter, so the
instrument's one limiter over both hands, which ducks the bed under a loud lead
(layer_check.py measures it), is not in them: said where it is heard.
"""
import json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import layer_check as L

PIANOS = [("felt", "Felt piano, today", "The bank's piano: a triangle through a low pass, chorus and EQ (core)."),
          ("modal", "A: Modal strings", "Decaying partials a note, stretched, struck at an eighth, two stages of decay."),
          ("board", "B: Modal strings and soundboard", "A, with a third string above the bass, a soundboard and the hammer's thump."),
          ("guide", "C: Waveguide strings", "Two coupled delay-loop strings a note, stiff and lossy, through the same soundboard.")]

def piano_of(model, notes, seconds=C.PHRASE_S):
    if model == "felt":
        return C.render(dict(C.BASE, **dict(L.FELT, oscScan=0)), notes, seconds=seconds)
    return C.piano(model, notes, seconds)

def notes_demo():
    """C2, C4 and C6 struck and held, then C4 four times from soft to hard: what one key does."""
    ns = [(0.0, 2.2, 36, 100), (2.5, 2.2, 60, 100), (5.0, 2.2, 84, 100)]
    ns += [(7.5 + 0.9 * i, 0.8, 60, v) for i, v in enumerate((30, 60, 90, 120))]
    return ns

def cost():
    """Seconds of work per voice-second, each model: sixteen notes held ten seconds."""
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    src = "\n".join("%r %r %d %d" % n for n in ns)
    path = os.path.join(C.BUILD, "cost.txt"); open(path, "w").write(src + "\n")
    out = {}
    for model in ("modal", "board", "guide"):
        best = 1e9
        for _ in range(3):
            t = time.perf_counter()
            subprocess.run([C.PIANO, model, str(C.FS), "10", path, os.path.join(C.BUILD, "cost.f32")], check=True)
            best = min(best, time.perf_counter() - t)
        out[model] = best / 160.0
    return out

def clip(name, y, label, kind, **extra):
    return dict(id=name, label=label, kind=kind, audio=C.write_mp3(name, y), lufs=round(C.lufs(y), 1),
                peak=round(C.peak_db(y), 1), **extra)

def main():
    phrase, res = C.phrase(), {"clips": {}}
    # 1. Each piano alone, the phrase and one key.
    for model, label, what in PIANOS:
        x = C.match(piano_of(model, phrase), -23)
        res["clips"]["alone-" + model] = clip("alone-" + model, x, label, "alone", what=what)
        y = C.match(piano_of(model, notes_demo(), 11.5), -29)
        res["clips"]["notes-" + model] = clip("notes-" + model, y, label, "notes", what=what)
    # 2. Over the owner's bed: the same notes to both, as their two instruments heard one keyboard.
    bed = C.match(C.render(dict(C.BASE, **C.BED), phrase), -27)
    res["clips"]["bed"] = clip("bed", bed, "The owner's bed alone", "bed", what="Their setup code as sent, through the core.")
    target = None
    for model, label, what in PIANOS:
        mix = bed + C.match(piano_of(model, phrase), -24)
        target = C.lufs(mix) if target is None else target
        res["clips"]["over-" + model] = clip("over-" + model, mix, label + " over the bed", "over", what=what)
    # 3. In one instrument today: the bed in the lower hand, Felt piano unread in the upper, layered.
    for reads, label, what in (("A", "Today's Layer: the bed reads its own figure",
                                "One setup: lower hand the bed, upper hand Felt piano with Scan and Picture at nought, its ambience off."),
                               ("both", "The same, the bed reading both figures",
                                "As before, but the lower hand's Scan reads both hands' figures averaged (scanReadsA both).")):
        x = C.render(L.layered(reads), phrase)
        x = C.match(x, target)
        res["clips"]["layer-" + reads] = clip("layer-" + reads, x, label, "layer", what=what)
    # 4. The picture's part, measured before the limiter: what the lead does to the bed, by what the bed reads.
    P = "prelimit"
    felt = C.render(dict(C.BASE, **dict(L.FELT, oscScan=0, soundWidth=100)), phrase, what=P)
    bedp = C.render(dict(C.BASE, **C.BED), phrase, what=P)
    res["reads"] = {}
    for reads in ("A", "both", "B"):
        d = C.render(L.layered(reads), phrase, what=P) - felt - bedp
        res["reads"][reads] = round(10 * np.log10(max(np.sum(d ** 2), 1e-30) / np.sum(bedp ** 2)), 1)
    # The null: the same sum with the lead's notes an octave up in the solo render must not cancel.
    wrong = C.render(dict(C.BASE, **dict(L.FELT, oscScan=0, soundWidth=100)), [(t, d, k + 12, v) for t, d, k, v in phrase], what=P)
    d = C.render(L.layered("A"), phrase, what=P) - wrong - bedp
    res["reads_null"] = round(10 * np.log10(np.sum(d ** 2) / np.sum(bedp ** 2)), 1)
    assert res["reads"]["A"] < -100 and res["reads_null"] > -20, res
    # The limiter's share: how far the one limiter turns down the layered pair on this phrase.
    lines = [["make", C.FS, C.code_of(L.layered("A"))], ["to", C.LEAD_S], ["every", 0.05, "limiter"]] + C.midi_lines(phrase) + [["to", C.LEAD_S + C.PHRASE_S]]
    path = os.path.join(C.BUILD, "lim.txt"); open(path, "w").write("\n".join(json.dumps(l) for l in lines) + "\n")
    out = subprocess.run([C.RENDER, path], capture_output=True, text=True, check=True).stdout
    res["limiter_db"] = round(min(float(l.split()[1]) for l in out.splitlines() if l.startswith("limiter")), 1)
    res["edits_today"] = sorted(L.edits_today())
    res["cost"] = cost()
    json.dump(res, open(os.path.join(C.HERE, "results.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "clips"}, indent=1))

if __name__ == "__main__":
    main()
