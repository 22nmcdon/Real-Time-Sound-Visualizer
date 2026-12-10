"""Round 34's blind: round 34 whole (switches 44 to 51) against the new base (round 33's bridge and board in it), each heard over a whole
figure:
  - across the keyboard: a bass chord under a line through the middle and up into the treble;
  - the bass: held C2, C3 and G3, a slow A0 to C2, and a voicing over C3 to A3.
Both at both points, loudness-matched (-23 LUFS), lettered, one version twice, the orders differing between groups and points (checked
here, below), the key in a closed details. The clips go beside the playable page.

    python3 web/docs/listening/lead-over-bed/piano34/blind34.py     # piano26/audio/blind34-*.mp3, blind34.json
"""
import html, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano31")); import blind31 as B
B34 = "24=2,28=2,39=2,40=2"; R34 = B34 + ",44=0.70,45=1.84,46=1,47=2,49=1,50=3,51=1"
def across():   # a bass chord under a line through the middle into the treble, at mf
    n = [(0.2, 3.2, k, 64) for k in (36, 43, 52)]
    line = [60, 64, 67, 72, 76, 79, 84, 88, 91, 96, 91, 88, 84, 79]
    return n + [(0.3 + 0.36 * i, 0.32, k, 70) for i, k in enumerate(line)], 6.0
def bass():   # held C2, C3, G3; a slow A0 to C2; the voicing C3-E3-G3-A3
    n = [(0.2, 2.2, 36, 72), (2.6, 2.2, 48, 72), (5.0, 2.2, 55, 72)]
    n += [(7.6 + 0.45 * i, 0.4, k, 72) for i, k in enumerate(range(21, 37, 2))]
    return n + [(11.4, 3.5, k, 66) for k in (48, 52, 55, 57)], 15.4
G = [("across the keyboard", "ax", across, {"the new base": B34, "round 34 whole": R34}),
     ("the bass, held notes, the lowest octave and a voicing", "bs", bass, {"the new base": B34, "round 34 whole": R34})]
SEEDS = {"player": 431, "audience": 453}   # 451 gave two groups one order; main() checks
def orders():
    out = {}
    for pt in SEEDS:
        for g, (piece, tag, fn, V) in enumerate(G):
            names = sorted(V); rnd = random.Random(SEEDS[pt] + 5 * g); twice = rnd.choice(names); seq = names + [twice]; rnd.shuffle(seq)
            out[(pt, g)] = [names.index(x) for x in seq]
    return out
def main():
    o = orders(); seqs = list(o.values())
    assert len(set(map(tuple, seqs))) == len(seqs), ("the orders must differ between groups and points", o)
    B.S7.C7.AUDIO = B.OUT; key = []; out = {"groups": []}
    for pt, model in (("player", B.M.MODEL), ("audience", B.M.AUD)):
        for g, (piece, tag, fn, V) in enumerate(G):
            notes, secs = fn(); names = sorted(V); seq = [names[i] for i in o[(pt, g)]]; cards = []
            for i, who in enumerate(seq):
                letter = "ABC"[i]; cid = "blind34-%s-%s-%s" % (tag, pt[:2], letter.lower())
                B.S7.clip(cid, B.S7.safe(B.render(model, notes, secs, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at the %s, %s: %s" % (piece.capitalize(), pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards}); print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind34.json"), "w"), indent=1)
    grid = "".join('<div class="sw"><h3>%s</h3><div class="blind">%s</div></div>' % (html.escape(g["title"]), "".join('<div><b>%s</b><audio controls preload="none" src="%s"></audio></div>' % (c["letter"], c["audio"]) for c in g["cards"])) for g in out["groups"])
    sec = '''<!-- blind34 -->
<div class="band" style="padding-top:0">
  <h2>Blind: what would change the base</h2>
  <p class="note">Round 34 whole against the new base, each over a whole figure: across the keyboard (a bass chord under a line up into the treble), and the bass (held C2, C3, G3, a slow A0 to C2, a voicing over C3 to A3). One version is heard twice in each, all matched to -23 LUFS, in orders that differ. On headphones that are kind to the bass if you can; the ladder above lets you take the steps one at a time.</p>
  <div class="grid">%s</div>
  <details class="note"><summary>The key (open after listening)</summary><ul>%s</ul></details>
</div>
<!-- /blind34 -->''' % (grid, "".join("<li>%s</li>" % html.escape(k) for k in key))
    p = os.path.join(LOB, "piano26", "index.html"); s = open(p).read(); assert s.count("<!-- blind34 -->") == 1
    s = re.sub(r"<!-- blind34 -->.*?<!-- /blind34 -->", lambda m: sec, s, flags=re.S); open(p, "w").write(s)
if __name__ == "__main__": main()
