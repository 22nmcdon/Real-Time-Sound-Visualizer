"""Round 32's sweep on the playable page, kept short: the keys flagged on the new base at the player, and what each of this round's fixes
clears and adds at both points (flags32.json).

    python3 web/docs/listening/lead-over-bed/piano32/page32.py
"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano30")); sys.path.insert(0, os.path.join(LOB, "piano31")); import page30 as P30, page31 as P31
def main():
    F = json.load(open(os.path.join(HERE, "flags32.json"))); P = F["points"]["player"]["base"]; IDX = P30.IDX
    fl = sorted(P["flagged"].items(), key=lambda kv: IDX[kv[0]])
    rows = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (k, "; ".join(html.escape("%s: %s %s" % (m[0], m[1], m[2])) for m in ms), html.escape("; ".join(P31.causes(IDX[k], ms)))) for k, ms in fl)
    sw = ""
    for name in ("C5 fix", "A2 fix"):
        cells = []
        for pt in ("player", "audience"):
            c = F["points"][pt][name]; fmt = lambda L: ", ".join(sorted({x[0] for x in L}, key=lambda q: IDX[q])) or "none"
            cells.append("%d keys (base %d); clears %s; adds %s" % (len(c["flagged"]), len(F["points"][pt]["base"]["flagged"]), html.escape(fmt(c["cleared"])), html.escape(fmt(c["added"]))))
        sw += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (name, cells[0], cells[1])
    sec = ('<!-- sweep30 -->\n<div class="band" style="padding-top:0">\n  <h2>Every key, swept (round 32)</h2>\n'
           '  <p class="note">Round 31\'s sweep on the new base (the dampers tapered at 1.5 s), at mf: a key is flagged for its path at the fundamental off its neighbours\' line with its thud or onset moved to match, for a heard measure far off the line alone, or for a step in its hammer\'s contact or its release. <code>piano32/sweep32.py</code>.</p>\n'
           '  <h3>This round\'s fixes against the sweep</h3>\n  <div style="overflow-x:auto"><table class="note"><tr><th>Fix on</th><th>At the player</th><th>At the audience</th></tr>%s</table></div>\n'
           '  <details class="note"><summary>Flagged on the base at the player: %d keys</summary><div style="overflow-x:auto"><table class="note"><tr><th>Key</th><th>Flagged by</th><th>Likely cause</th></tr>%s</table></div></details>\n</div>\n<!-- /sweep30 -->') % (sw, len(fl), rows)
    p = P30.PAGE; s = open(p).read(); assert s.count("<!-- sweep30 -->") == 1
    s = re.sub(r"<!-- sweep30 -->.*?<!-- /sweep30 -->", lambda m: sec, s, flags=re.S); open(p, "w").write(s); print("page: %d flagged at the player" % len(fl))
if __name__ == "__main__": main()
