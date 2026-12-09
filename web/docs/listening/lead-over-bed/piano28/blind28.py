"""Round 28's blind: rungs 2 and 3 change every key's sound (the dip fill acts on all of them), so they are heard blind against the base
on the phrase and the four pedalled chords, at both points - loudness-matched (-23 LUFS), lettered, one version twice, the orders
differing, the key in a closed details on the page. The clips go beside the playable page (piano26/audio/), under neutral names.

    python3 web/docs/listening/lead-over-bed/piano28/blind28.py     # piano26/audio/blind28-*.mp3 and blind28.json (the key)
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
def main():
    S7.C7.AUDIO = OUT; R = json.load(open(os.path.join(HERE, "study28.json"))); key = []
    cn, cs, cped = S16.chords_short(); ph = C25.C.phrase(); out = {"groups": []}
    for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
        V = {"the base": "16=0", "rung 2, the dip fill": R["versions"]["rung 2: the dip fill|" + pt]["switches"], "rung 3, both": R["versions"]["rung 3: both|" + pt]["switches"]}
        for piece, (notes, secs, ped), seed in (("the phrase", (ph, C25.C.PHRASE_S, []), 71 if pt == "player" else 73), ("the four chords, pedalled", (cn, cs, cped), 79 if pt == "player" else 83)):
            names = sorted(V); rnd = random.Random(seed); twice = rnd.choice(names); seq = names + [twice]; rnd.shuffle(seq); cards = []
            for i, who in enumerate(seq):
                letter = "ABCD"[i]; cid = "blind28-%s-%s-%s" % ("ph" if piece == "the phrase" else "ch", pt[:2], letter.lower())
                c = S7.clip(cid, S7.safe(render(model, notes, secs, ped, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at %s, %s: %s" % (piece.capitalize(), "the " + pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards})
            print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind28.json"), "w"), indent=1)
if __name__ == "__main__": main()
