"""The loop study's blind sets 1 and 4 again (2 Dec), rendered as the rigs now render: the instrument run
LEAD_S seconds before the first note, so Scan has read the screen. New letters; one gain per set, today's
clip's (-20 dB RMS over its phrase, the set's peaks under -1 dB), so no clip is matched alone.

    python3 web/docs/listening/turning-fifths-start/blind.py   audio/blind-*.mp3, blind.json
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import clips as K
C.LEAD_ON = True
FS, TAIL = C.FS, 2.0
TF = {**C.BASE, **C.PRESET["Turning fifths"]}

def held(): return [(0.2, 11.5, n, 85) for n in (57, 64, 69, 72)], 11.5
def phrase():
    chords = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]] * 2
    return [(0.2 + i * 1.4, 0.2 + (i + 1) * 1.4 - 0.1, n, 80) for i, ch in enumerate(chords) for n in ch], 0.2 + 8 * 1.4

def script(ev, end):   # the loop study's study.script, unchanged but for the rig's lead-in
    L = [["make", FS, C.code_of(TF)], ["record", "prelimit", None]]
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    return L + [["to", end + TAIL], ["record", "prelimit"]], end + TAIL

SETS = [
    ("set1", "Set 1 again: an A minor chord held eleven seconds", held,
     [("Twist (today)", None), ("Nothing", {"PROTO_MEM": "nothing"}), ("The type's own amount", {"PROTO_MEM": "type"}),
      ("Space's Swing", {"PROTO_MEM": "swing"})]),
    ("set4", "Set 4 again: Am, F, C, G twice, a chord every 1.4 s", phrase,
     [("Today's fade", None), ("Kinetics 50", {"PROTO_KIN": 0.5}), ("Kinetics 100", {"PROTO_KIN": 1})]),
]

def main():
    rng = np.random.default_rng(20261203)
    out = {"lead_s": C.LEAD_S, "sets": []}
    for key, title, ph, cands in SETS:
        ev, end = ph()
        L, total = script(ev, end)
        xs = [C.render(L, "proto" if env else "stock", env) for _, env in cands]
        # The check: the first note now starts from a read screen, not from the plain sine (54 ms at -10 dB).
        first = C.db(np.mean(xs[0][int(0.2 * FS):int(0.254 * FS)] ** 2))
        g = 10 ** ((-20 - C.loud(xs[0], 0.2, end)) / 20)
        pk = max(np.abs(x).max() for x in xs) * g
        if pk > 0.89: g *= 0.89 / pk
        order = list(rng.permutation(len(cands)))
        clips = []
        for j, k in enumerate(order):
            letter = "ABCD"[j]
            clips.append({"letter": letter, "label": cands[k][0], "audio": K.write_mp3("blind-%s-%s" % (key, letter.lower()), xs[k] * g),
                          "loud": round(C.loud(xs[k], 0.2, end), 1)})
        out["sets"].append({"key": key, "title": title, "gain_db": round(20 * np.log10(g), 2), "first54": round(first, 1), "clips": clips})
        print(key, out["sets"][-1]["gain_db"], first, [(c["letter"], c["label"], c["loud"]) for c in clips])
    json.dump(out, open(os.path.join(HERE, "blind.json"), "w"), indent=0, separators=(",", ":"))

if __name__ == "__main__":
    main()
