"""Round 29's blind: the board's loss and the hammer from C6 change the base sound, so they are heard blind against it - the board's loss
on the phrase and the four pedalled chords, the hammer on a treble line (the phrase and the chords stay under C6, where it changes nothing)
on the phrase and the four pedalled chords, at both points - loudness-matched (-23 LUFS), lettered, one version twice, the orders
differing, the key in a closed details on the page. The clips go beside the playable page (piano26/audio/), under neutral names.

    python3 web/docs/listening/lead-over-bed/piano29/blind29.py     # piano26/audio/blind29-*.mp3 and blind29.json (the key)
"""
import json, os, random, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano25", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano27", "piano28"): sys.path.insert(0, os.path.join(LOB, d))
import common25 as C25, study7 as S7, study16 as S16, measure27 as M, study28 as S28
FS = 44100; OUT = os.path.join(LOB, "piano26", "audio"); os.makedirs(OUT, exist_ok=True)
def render(model, notes, secs, pedals, sw):
    n = os.path.join(M.TMP, "b28.txt"); open(n, "w").write("".join("%r %r %d %d\n" % tuple(x) for x in notes) + "".join("pedal %r %r\n" % (p[1], p[2]) if len(p) == 3 else "pedal %r %r\n" % tuple(p) for p in pedals))
    o = os.path.join(M.TMP, "b28.f32"); subprocess.run([M.API, model, str(FS), str(secs), n, o, "128", sw], check=True); return np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64)
# The treble line: the phrase and the chords stay under C6, where the hammer rungs change nothing, so those are heard on a line of their
# own - G5 up to A6 and down, a note every 0.3 s, with dyads on the way, mf and a little louder at the top.
TREBLE = [(0.3 * i, 0.28, k, 64 + 2 * min(i, 9)) for i, k in enumerate([79, 81, 83, 84, 86, 88, 89, 91, 93, 91, 89, 88, 86, 84, 83, 81])] + \
         [(5.0, 0.8, k, 70) for k in (84, 88)] + [(5.6, 0.3, k, 66) for k in (83, 86)]

def main():
    S7.C7.AUDIO = OUT; key = []
    cn, cs, cped = S16.chords_short(); ph = C25.C.phrase(); out = {"groups": []}
    for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
        VB = {"the base": "16=0", "the board's loss x6": "23=6"}
        VH = {"the base": "16=0", "the hammer from C6 carried on (re-levelled)": "24=1", "the hammer from C6 crossfaded (re-levelled)": "24=2"}
        for piece, (notes, secs, ped), seed, V in (("the phrase", (ph, C25.C.PHRASE_S, []), 97 if pt == "player" else 101, VB), ("the four chords, pedalled", (cn, cs, cped), 103 if pt == "player" else 108, VB),
                                                   ("the treble line", (TREBLE, 6.0, []), 109 if pt == "player" else 113, VH)):
            names = sorted(V); rnd = random.Random(seed); twice = rnd.choice(names); seq = names + [twice]; rnd.shuffle(seq); cards = []
            for i, who in enumerate(seq):
                letter = "ABCD"[i]; cid = "blind29-%s-%s-%s" % ({"the phrase": "ph", "the four chords, pedalled": "ch", "the treble line": "tr"}[piece], pt[:2], letter.lower())
                c = S7.clip(cid, S7.safe(render(model, notes, secs, ped, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at %s, %s: %s" % (piece.capitalize(), "the " + pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards})
            print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind29.json"), "w"), indent=1)
if __name__ == "__main__": main()
