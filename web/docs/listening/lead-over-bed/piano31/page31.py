"""Round 31's sweep on the playable page, in place of round 30's: the figure (with the release), the flagged keys and their likely causes,
each of round 31's switches against the sweep, and the flagged keys in the trill player - from flags31.json, between the page's markers.

    python3 web/docs/listening/lead-over-bed/piano31/page31.py
"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano30")); import page30 as P30
PAGE = P30.PAGE; nm = P30.nm; IDX = P30.IDX
P30.ROWS = [r for r in P30.ROWS if r[0] != "onset_mf"] + [("onset_mf", "Onset over tail (an effect only)", "dB", "onset"), ("release", "Release: time to fall 20 dB", "log10 s", "release")]
def causes(k, ms):
    out = [c for c in P30.causes(k, ms) if not c.startswith("not explained")]
    if any(m[1] == "release" for m in ms): out.append("the dampers' edge: E6 the last damped string, F6 the first left to ring" if 86 <= k <= 90 else "how its damper stops it")
    return out or ["not explained by any path or table measured here: one to hear"]
CONFIG_WORDS = {"bass fill 1": "C2-C4 fill, half", "bass fill 2": "C2-C4 fill, full", "break blend": "across the break, blended", "damper 1": "dampers tapered, 0.6 s",
                "damper 2": "dampers tapered, 1.5 s", "damper 3": "dampers tapered, 4 s", "treble 1": "F#6 trimmed", "treble 2": "F#6, fall eased 1 dB/oct",
                "treble 3": "F#6, fall eased 2 dB/oct", "room moving": "room, a listener moving"}
def main():
    F = json.load(open(os.path.join(HERE, "flags31.json"))); P = F["points"]["player"]["base"]; A = F["points"]["audience"]["base"]
    fl = sorted(P["flagged"].items(), key=lambda kv: IDX[kv[0]])
    rows = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (k, "; ".join(html.escape("%s: %s %s" % (m[0], m[1], m[2])) for m in ms), html.escape("; ".join(causes(IDX[k], ms)))) for k, ms in fl)
    sw = ""
    for name, words in CONFIG_WORDS.items():
        cells = []
        for pt in ("player", "audience"):
            c = F["points"][pt][name]; fmt = lambda L: ", ".join(sorted({x[0] for x in L}, key=lambda q: IDX[q])) or "none"
            cells.append("%d keys; clears %s; adds %s" % (len(c["flagged"]), html.escape(fmt(c["cleared"])), html.escape(fmt(c["added"]))))
        sw += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (html.escape(words), cells[0], cells[1])
    sec = ('<!-- sweep30 -->\n<div class="band" style="padding-top:0">\n  <h2>Every key, swept (round 31)</h2>\n'
           '  <p class="note">Every key at the player, at mf, against a straight line through its twelve neighbours, measure by measure: a bar is how far it lies off that line, the dashed lines twice the measure\'s own spread, and a bar in orange is a flag in the list. Round 30\'s rule with your ear\'s corrections: a key is flagged for its path at the fundamental over 2 spreads off its line, or a step, with its thud or onset moved the matching way; for its loudness, brightness, decay, thud or release alone over 3 spreads; for a step in its hammer\'s contact or in its release (the dampers\' edge). The onset no longer flags a key alone (F7, its one such flag, you heard as right). B5, which you also cleared, still flags on its paths: its numbers are stronger than B6\'s, which you kept, so no threshold on these measures parts them. Hover a bar for its number. The list is also in the trill player. The sweep: <code>piano31/sweep31.py</code>.</p>\n'
           '  %s\n  <h3>Flagged at the player: %d keys (at the audience %d)</h3>\n  <div style="overflow-x:auto"><table class="note"><tr><th>Key</th><th>Flagged by (kind, how far)</th><th>Likely cause</th></tr>%s</table></div>\n'
           '  <h3>Each of round 31\'s switches against the sweep</h3>\n  <div style="overflow-x:auto"><table class="note"><tr><th>Switch on</th><th>At the player (base %d keys)</th><th>At the audience (base %d keys)</th></tr>%s</table></div>\n</div>\n<!-- /sweep30 -->') % (
        P30.figure(P), len(fl), len(A["flagged"]), rows, len(fl), len(A["flagged"]), sw)
    s = open(PAGE).read(); assert s.count("<!-- sweep30 -->") == 1
    s = re.sub(r"<!-- sweep30 -->.*?<!-- /sweep30 -->", lambda m: sec, s, flags=re.S)
    opts = []
    for k, ms in fl:
        q = IDX[k]; nb = q - 1 if nm(q - 1) not in P["flagged"] else q + 1 if nm(q + 1) not in P["flagged"] else q - 1
        opts.append('<option value="%d,%d">%s %s (flagged)</option>' % (min(q, nb), max(q, nb), nm(min(q, nb)), nm(max(q, nb))))
    grp = '<optgroup label="Flagged keys, round 31" id="flag30">%s</optgroup>' % "".join(opts)
    s = re.sub(r'<optgroup label="Flagged keys, round 3[01]" id="flag30">.*?</optgroup>', lambda m: grp, s, flags=re.S)
    open(PAGE, "w").write(s); print("page: %d flagged keys at the player" % len(fl))
if __name__ == "__main__": main()
