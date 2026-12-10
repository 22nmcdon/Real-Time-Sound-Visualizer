"""Round 31's blind: every switch that would change the base, heard against it on a piece that has the change in it, at both points -
loudness-matched (-23 LUFS), lettered, one version twice, the orders differing, the key in a closed details on the page. The clips go
beside the playable page (piano26/audio/), under neutral names.

    python3 web/docs/listening/lead-over-bed/piano31/blind31.py     # piano26/audio/blind31-*.mp3 and blind31.json (the key)

The pieces:
  the low voicings   C2 to C4, where the owner says the piano matters most: ii-V-I voicings with D2, A2, D3 and E3 in them, and a walking
                     line through the break (C#2, D2, D#2, E2) - for the bass fill (half, full) and the blend across the bass bridge's break;
  the edge, short    a staccato line up and down through D#6 to G6, each note let go after 0.15 s, no pedal - for the dampers' taper (1.5 s, 4 s);
  the treble tune    a tune held a little longer around E6 to A6, F#6 in it four times - for F#6's trim and the eased fall;
  the held B6        A#6, B6 and C7 held 1.5 s each, then a chord on B6 - for the room's moving listener.
"""
import json, os, random, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano25", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano27", "piano28"): sys.path.insert(0, os.path.join(LOB, d))
import study7 as S7, measure27 as M
FS = 44100; OUT = os.path.join(LOB, "piano26", "audio"); os.makedirs(OUT, exist_ok=True)
def render(model, notes, secs, sw):
    n = os.path.join(M.TMP, "b31.txt"); open(n, "w").write("".join("%r %r %d %d\n" % tuple(x) for x in notes))
    o = os.path.join(M.TMP, "b31.f32"); subprocess.run([M.API, model, str(FS), str(secs), n, o, "128", sw], check=True); return np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64)
def chords():   # Dm9, G13, Cmaj9, A7alt in C2-C4, each 1.4 s, then a walking line through the break
    V = [[38, 48, 53, 57, 64], [31, 41, 47, 52, 57], [36, 47, 52, 55, 62], [33, 43, 49, 53, 58]]
    n = [(0.2 + 1.5 * i + 0.012 * j, 1.35, k, 66 + 2 * (j == 0)) for i, v in enumerate(V) for j, k in enumerate(v)]
    walk = [36, 37, 38, 39, 40, 41, 40, 38, 37, 38]
    return n + [(6.4 + 0.33 * i, 0.3, k, 72) for i, k in enumerate(walk)] + [(9.8, 1.6, k, 64) for k in (38, 45, 48, 53)], 11.8
def edge():
    up = [84, 86, 87, 88, 89, 90, 91, 93, 91, 90, 89, 88, 87, 86, 84]
    return [(0.2 + 0.38 * i, 0.15, k, 70) for i, k in enumerate(up)] + [(6.2, 0.15, k, 70) for k in (88, 91)] + [(6.9, 0.15, k, 70) for k in (87, 90)], 8.4
def tune():
    t = [88, 90, 91, 93, 91, 90, 88, 86, 88, 90, 89, 90, 91, 95, 93, 90]
    return [(0.2 + 0.42 * i, 0.38, k, 68) for i, k in enumerate(t)], 7.8
def held():
    return [(0.2 + 1.7 * i, 1.5, k, 70) for i, k in enumerate((94, 95, 96))] + [(5.4, 2.2, k, 66) for k in (83, 88, 91, 95)], 8.4
GROUPS = [("the low voicings", "lo", chords, {"the base": "24=2", "the C2-C4 fill, half": "24=2,26=1", "the C2-C4 fill, full": "24=2,26=2", "the break blended": "24=2,27=1"}),
          ("the edge, short notes", "ed", edge, {"the base": "24=2", "the dampers tapered, 1.5 s": "24=2,28=2", "the dampers tapered, 4 s": "24=2,28=3"}),
          ("the treble tune", "tu", tune, {"the base": "24=2", "F#6 trimmed": "24=2,29=1", "F#6 trimmed, the fall eased 1 dB/oct": "24=2,29=2"}),
          ("the held B6", "b6", held, {"the base": "24=2", "the room, a listener moving": "24=2,30=1"})]
def main():
    S7.C7.AUDIO = OUT; key = []; out = {"groups": []}
    for pt, model, s0 in (("player", M.MODEL, 131), ("audience", M.AUD, 151)):
        for g, (piece, tag, fn, V) in enumerate(GROUPS):
            notes, secs = fn(); names = sorted(V); rnd = random.Random(s0 + 7 * g); twice = rnd.choice(names); seq = names + [twice]; rnd.shuffle(seq); cards = []
            for i, who in enumerate(seq):
                letter = "ABCDE"[i]; cid = "blind31-%s-%s-%s" % (tag, pt[:2], letter.lower())
                S7.clip(cid, S7.safe(render(model, notes, secs, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at the %s, %s: %s" % (piece.capitalize(), pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards}); print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind31.json"), "w"), indent=1)
if __name__ == "__main__": main()
