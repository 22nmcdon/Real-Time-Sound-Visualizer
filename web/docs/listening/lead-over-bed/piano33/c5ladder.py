"""C5, part by part, as a listening ladder (round 33's follow-up, piano33/c5parts.py measures the same): a phrase of B4, C5 and D5 at mf,
at the player, in each configuration - each part alone, each part taken out, and the per-key tables made smooth - each clip matched to
-23 LUFS as a whole, so within it C5 stands against B4 and D5 as the configuration has it. Labelled, not blind: it is a diagnosis.

    python3 web/docs/listening/lead-over-bed/piano33/c5ladder.py     # piano26/audio/c5-*.mp3, and the page's section
"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano31")); import blind31 as B
sys.path.insert(0, HERE); import measure33 as M
BS = "24=2,28=2"
LADDER = [("whole", "The whole sound", BS), ("string", "String only (through the board, to you)", BS + ",15=1"),
          ("raw", "The string alone, before its trim, the board and the listener", BS + ",15=6"),
          ("thump", "The thump alone", BS + ",15=2"), ("knock", "The keybed knock alone", BS + ",15=3"),
          ("ring", "The ring alone", BS + ",15=4"), ("room", "The room alone", BS + ",15=5"),
          ("nothump", "Without the thump", BS + ",0=2"), ("noknock", "Without the knock", BS + ",2=0"), ("noring", "Without the ring", BS + ",4=1"), ("noroom", "Without the room", BS + ",5=1"),
          ("board3", "The board's low modes x3", BS + ",40=2"),
          ("trims", "Trims from one smooth curve", BS + ",42=1"), ("tables", "Trims and voicing smooth", BS + ",42=1,10=2"),
          ("tablesstr", "String only, trims and voicing smooth", BS + ",15=1,42=1,10=2")]
def phrase():
    line = [71, 72, 74, 72, 71, 72, 74]
    return [(0.2 + 0.6 * i, 0.5, k, 72) for i, k in enumerate(line)], 4.9
def main():
    B.S7.C7.AUDIO = B.OUT; notes, secs = phrase(); P = json.load(open(os.path.join(HERE, "c5parts.json")))
    cards = []
    for tag, label, sw in LADDER:
        cid = "c5-" + tag; B.S7.clip(cid, B.S7.safe(B.render(B.M.MODEL, notes, secs, sw), -23), label, "note", what="B4 C5 D5")
        cards.append('<div><b>%s</b><audio controls preload="none" src="audio/%s.mp3"></audio></div>' % (html.escape(label), cid)); print(cid, flush=True)
    sec = '''<!-- c5parts -->
<div class="band" style="padding-top:0">
  <h2>C5, part by part</h2>
  <p class="note">Your "the C5 boom is not gone": B4, C5, D5, C5, B4, C5, D5 at mf at the player, each clip matched to -23 LUFS, so within it C5 stands against B4 and D5 as that version has it. Not blind: a diagnosis. Measured, the string alone and the path to you are ordinary at C5; what is not is its loudness trim (+14 dB) and its treble voicing (-15 dB, the table's limit), which leave its low end - the hammer's blow and its fundamental - about 14 dB up. With the trims and the voicing both from smooth curves, A4 to E5 come into line (C5 -2.6 against B4 and D5, from +2.8). If the last three sound right to you, C5 is the tables, and round 35's refit comes forward.</p>
  <div class="grid"><div class="sw"><div class="blind">%s</div></div></div>
</div>
<!-- /c5parts -->''' % "".join(cards)
    p = os.path.join(LOB, "piano26", "index.html"); s = open(p).read()
    if "<!-- c5parts -->" in s: s = re.sub(r"<!-- c5parts -->.*?<!-- /c5parts -->", lambda m: sec, s, flags=re.S)
    else: assert s.count("<!-- blind33 -->") == 1; s = s.replace("<!-- blind33 -->", sec + "\n\n<!-- blind33 -->")
    open(p, "w").write(s)
if __name__ == "__main__": main()
