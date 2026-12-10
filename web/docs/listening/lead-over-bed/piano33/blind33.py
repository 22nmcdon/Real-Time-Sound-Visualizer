"""Round 33's blind, only for what would change the base, each a change of structure heard over a whole figure (the review's point: a dB
at one key is not something a blind can be chosen on):
  - the bass's bridge at x2 (switch 39=2) against the base, on held C2, C3 and G3 and a voicing over C3-A3;
  - the board's low modes at x3 (switch 40=2, the review's figure; x2 is the published spread's top) against the base, on staccato C1, D#1 and C2 and a phrase
    around C5.
Both at both points, loudness-matched (-23 LUFS), lettered, one version twice, the orders differing between groups and points (checked
here, below), the key in a closed details. The clips go beside the playable page.

    python3 web/docs/listening/lead-over-bed/piano33/blind33.py     # piano26/audio/blind33-*.mp3, blind33.json
"""
import html, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano31")); import blind31 as B
def bass():   # held C2, C3, G3, then the voicing C3-E3-G3-A3, at mf
    return [(0.2, 3.0, 36, 72), (3.6, 3.0, 48, 72), (7.0, 3.0, 55, 72)] + [(10.4, 4.0, k, 66) for k in (48, 52, 55, 57)], 15.0
def board():   # staccato C1, D#1, C2 with room to hear after each, then a line around C5 at mf
    n = [(0.2 + 1.5 * i, 0.12, k, 76) for i, k in enumerate((24, 27, 36))]
    line = [69, 71, 72, 74, 72, 73, 74, 72, 71, 72]
    return n + [(4.8 + 0.4 * i, 0.36, k, 70) for i, k in enumerate(line)], 9.6
G = [("the bass, held notes and a voicing", "bs", bass, {"the base": "24=2,28=2", "the bridge at x2": "24=2,28=2,39=2"}),
     ("staccato low notes and a line around C5", "bd", board, {"the base": "24=2,28=2", "the board's low modes at x3": "24=2,28=2,40=2"})]
SEEDS = {"player": 331, "audience": 351}   # 347 gave the player's bass and the audience's board one order; main() checks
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
                letter = "ABC"[i]; cid = "blind33-%s-%s-%s" % (tag, pt[:2], letter.lower())
                B.S7.clip(cid, B.S7.safe(B.render(model, notes, secs, V[who]), -23), letter, "note", what=piece)
                cards.append({"letter": letter, "audio": "audio/%s.mp3" % cid}); key.append("%s, at the %s, %s: %s" % (piece.capitalize(), pt, letter, who))
            out["groups"].append({"title": "Blind, %s, at the %s" % (piece, pt), "cards": cards}); print(pt, piece, seq, flush=True)
    out["key"] = key; json.dump(out, open(os.path.join(HERE, "blind33.json"), "w"), indent=1)
    grid = "".join('<div class="sw"><h3>%s</h3><div class="blind">%s</div></div>' % (html.escape(g["title"]), "".join('<div><b>%s</b><audio controls preload="none" src="%s"></audio></div>' % (c["letter"], c["audio"]) for c in g["cards"])) for g in out["groups"])
    sec = '''<!-- blind33 -->
<div class="band" style="padding-top:0">
  <h2>Blind: what would change the base</h2>
  <p class="note">Two changes of structure, each over a whole figure: the bass's bridge at x2 against the base, on held C2, C3 and G3 and a voicing over C3 to A3; and the board's low modes at x3 against the base, on staccato C1, D#1 and C2 (listen after each) and a line around C5. One version is heard twice in each, all matched to -23 LUFS, in orders that differ. The live page has the same switches, to try with your own playing.</p>
  <div class="grid">%s</div>
  <details class="note"><summary>The key (open after listening)</summary><ul>%s</ul></details>
</div>
<!-- /blind33 -->''' % (grid, "".join("<li>%s</li>" % html.escape(k) for k in key))
    p = os.path.join(LOB, "piano26", "index.html"); s = open(p).read(); assert s.count("<!-- blind33 -->") == 1
    s = re.sub(r"<!-- blind33 -->.*?<!-- /blind33 -->", lambda m: sec, s, flags=re.S); open(p, "w").write(s)
if __name__ == "__main__": main()
