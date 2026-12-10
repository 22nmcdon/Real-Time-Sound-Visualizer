"""Round 32's blind, only for what changes the base: the dampers' taper at 1.5 s (now the base) against the old base, on short notes
through the edge; and the C5 fix against the new base, on a phrase around C5 and C#5 - both at both points, loudness-matched (-23 LUFS),
lettered, one version twice, the orders differing, the key in a closed details. The clips go beside the playable page.

    python3 web/docs/listening/lead-over-bed/piano32/blind32.py     # piano26/audio/blind32-*.mp3, blind32.json
"""
import html, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano31")); import blind31 as B
C5 = json.load(open(os.path.join(HERE, "c5fix32.json")))
def phrase():   # around C5: a line through B4, C5, C#5, D5, a short trill C5-D5, a dyad, at mf
    line = [69, 71, 72, 74, 72, 73, 74, 72, 71, 72]
    n = [(0.2 + 0.4 * i, 0.36, k, 70) for i, k in enumerate(line)] + [(4.4 + 0.16 * i, 0.15, (72, 74)[i % 2], 70) for i in range(12)]
    return n + [(6.6, 1.4, 72, 72), (6.6, 1.4, 76, 66), (8.3, 1.2, 73, 72)], 10.2
def main():
    B.S7.C7.AUDIO = B.OUT; key = []; out = {"groups": []}
    for pt, model, s0, c5sw in (("player", B.M.MODEL, 211, C5["player"]["switches"]), ("audience", B.M.AUD, 224, "24=2,28=2,32=3")):
        G = [("the edge, short notes", "ed", B.edge, {"the old base (dampers as they were)": "24=2", "the new base (dampers tapered, 1.5 s)": "24=2,28=2"}),
             ("around C5", "c5", phrase, {"the base": "24=2,28=2", "the C5 fix": c5sw})]
        for g, (piece, tag, fn, V) in enumerate(G):
            notes, secs = fn(); names = sorted(V); rnd = random.Random(s0 + 5 * g); twice = rnd.choice(names); seq = names + [twice]; rnd.shuffle(seq); cards = []
            for i, who in enumerate(seq):
                letter = "ABC"[i]; cid = "blind32-%s-%s-%s" % (tag, pt[:2], letter.lower())
                B.S7.clip(cid, B.S7.safe(B.render(model, notes, secs, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at the %s, %s: %s" % (piece.capitalize(), pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards}); print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind32.json"), "w"), indent=1)
    grid = "".join('<div class="sw"><h3>%s</h3><div class="blind">%s</div></div>' % (html.escape(g["title"]), "".join('<div><b>%s</b><audio controls preload="none" src="%s"></audio></div>' % (c["letter"], c["audio"]) for c in g["cards"])) for g in out["groups"])
    sec = '''<!-- blind32 -->
<div class="band" style="padding-top:0">
  <h2>Blind: what would change the base</h2>
  <p class="note">The dampers tapered at 1.5 s (which you chose; now the base) against the old base, on short notes through D#6 to G6; and the C5 fix against the new base, on a phrase around C5 and C#5 with a short trill (at the audience the fix is only its first part). One version twice in each, all matched to -23 LUFS, in orders that differ.</p>
  <div class="grid">%s</div>
  <details class="note"><summary>The key (open after listening)</summary><ul>%s</ul></details>
</div>
<!-- /blind32 -->''' % (grid, "".join("<li>%s</li>" % html.escape(k) for k in key))
    p = os.path.join(LOB, "piano26", "index.html"); s = open(p).read(); assert s.count("<!-- blind32 -->") == 1
    s = re.sub(r"<!-- blind32 -->.*?<!-- /blind32 -->", lambda m: sec, s, flags=re.S); open(p, "w").write(s)
if __name__ == "__main__": main()
