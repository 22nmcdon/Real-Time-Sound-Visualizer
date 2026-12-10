"""Round 30's sweep on the playable page: a figure of every key's deviations, the flagged keys with their likely causes, and the flagged
keys in the trill player - all written into piano26/index.html from flags30.json, between its markers, so it can be written again.

    python3 web/docs/listening/lead-over-bed/piano30/page30.py
"""
import html, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); PAGE = os.path.join(LOB, "piano26", "index.html")
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
KEYS = list(range(21, 109)); IDX = {nm(k): k for k in KEYS}
ROWS = [("board1", "Board path at f0 (both ears)", "dB", "board1"), ("room1", "Room path at f0 (both ears)", "dB", "room1"),
        ("board2", "Board path at the 2nd", "dB", None), ("board3", "Board path at the 3rd", "dB", None),
        ("thud_solo_mf", "Thud over body, string", "dB", "thud_solo"), ("thud_full_mf", "Thud over body, whole", "dB", "thud_full"),
        ("onset_mf", "Onset over tail", "dB", "onset"), ("loud_mf", "Loudness", "dB", "loud"), ("bright", "Brightness (centroid over f0)", "oct", "bright"),
        ("decay", "Decay of the fundamental", "log10 s", "decay"), ("contact_mf", "Hammer contact", "log ms", "contact")]
# Where the instrument's own tables change: what a step at these keys may be (the hammer's splice at C6, its crossfade's end at G6, the
# last damped key F6 and the halo's first string G#6).
BOUNDS = {84: "round 15's hammer splice at C6", 91: "the hammer crossfade's end at G6", 90: "the dampers' end (F6 the last damped)", 92: "the halo's first string (G#6)"}
def causes(k, ms):
    """The likely causes of one key's flags (sweep30.py's [rule, measure, how far]), most specific first."""
    names = {m[1] for m in ms}; out = []
    sign = lambda m: -1 if re.match(r"(a step of )?-", m[2]) else 1
    neg = lambda pre: any(m[1].startswith(pre) and m[0] == "cause and effect" and sign(m) < 0 for m in ms)
    pos = lambda pre: any(m[1].startswith(pre) and m[0] == "cause and effect" and sign(m) > 0 for m in ms)
    if neg("board"): out.append("a cancellation in the board's path from its drive place (C5's kind)")
    if pos("board"): out.append("a peak in the board's path from its drive place")
    if neg("room"): out.append("a notch in the room at its fundamental (B6's kind)")
    if pos("room"): out.append("a peak in the room at its fundamental")
    if "contact" in names: out.append("the hammer: a step in its table's contact time" + (" (" + BOUNDS[k] + ")" if k in BOUNDS else ""))
    elif k in BOUNDS: out.append("near a boundary in a table: " + BOUNDS[k])
    if names & {"loud", "bright"}: out.append("the voicing or the trims (its level or brightness)")
    if "decay" in names: out.append("the dampers or the halo" if 88 <= k <= 93 else "the string's own loss (its decay alone)")
    if not out: out.append("not explained by any path or table measured here: one to hear")
    return out
def figure(P):
    W, H, L, R, T = 900, 34, 190, 8, 14; n = len(KEYS); xw = (W - L - R) / n; rows = [r for r in ROWS if r[0] in P["flags"]]
    listed = {(k, m[1]) for k, ms in P["flagged"].items() for m in ms}
    h = T + H * len(rows) + 22; o = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Every key\'s deviation from its neighbours\' trend, by measure, at the player; flagged keys in orange" style="width:100%%;height:auto;display:block">' % (W, h)]
    for j, (q, label, unit, fam) in enumerate(rows):
        f = P["flags"][q]; dev = f["dev"]; sd = f["trend_sd"] or 1; y0 = T + H * j + H / 2; sc = (H / 2 - 3) / (4 * sd)
        o.append('<text x="%d" y="%.1f" font-size="10" fill="var(--soft)" text-anchor="end" dominant-baseline="middle">%s</text>' % (L - 6, y0, html.escape(label)))
        o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--rule)" stroke-width="0.5"/>' % (L, W - R, y0, y0))
        for s in (1, -1): o.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="var(--rule)" stroke-dasharray="2 2" stroke-width="0.5"/>' % (L, W - R, y0 - s * 2 * sd * sc, y0 - s * 2 * sd * sc))
        for i, d in enumerate(dev):
            v = max(-4 * sd, min(4 * sd, d)); x = L + i * xw; hot = (nm(KEYS[i]), fam) in listed
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"><title>%s %s: %+.2f %s off the trend%s</title></rect>' % (
                x + 0.6, min(y0, y0 - v * sc), xw - 1.2, max(0.6, abs(v * sc)), "var(--hot)" if hot else "var(--soft)", nm(KEYS[i]), html.escape(label), d, unit,
                " (flagged)" if hot else ""))
    for i, k in enumerate(KEYS):
        if k % 12 == 0: o.append('<text x="%.1f" y="%d" font-size="10" fill="var(--soft)" text-anchor="middle">%s</text>' % (L + (i + 0.5) * xw, h - 6, nm(k)))
    o.append("</svg>"); return "".join(o)
def main():
    F = json.load(open(os.path.join(HERE, "flags30.json"))); P = F["points"]["player"]; A = F["points"]["audience"]
    fl = sorted(P["flagged"].items(), key=lambda kv: IDX[kv[0]])
    rows = "".join("<tr><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % (k, "; ".join(html.escape("%s: %s %s" % (m[0], m[1], m[2])) for m in ms), html.escape("; ".join(causes(IDX[k], ms)))) for k, ms in fl)
    sizes = "".join("<li>%s: %d flags on the same measures against the point's %d; it clears %d and adds %d.</li>" % (
        lab, P["averaged_" + s]["flags"], P["averaged_" + s]["flags_base_same_measures"], len(P["averaged_" + s]["cleared"]), len(P["averaged_" + s]["added"]))
        for s, lab in (("A5", "Player, 10 cm across"), ("A10", "Player, 20 cm across")))
    sizes += "".join("<li>%s: %d flags against %d; clears %d, adds %d.</li>" % (
        lab, A["averaged_" + s]["flags"], A["averaged_" + s]["flags_base_same_measures"], len(A["averaged_" + s]["cleared"]), len(A["averaged_" + s]["added"]))
        for s, lab in (("A5", "Audience, 10 cm across"), ("A10", "Audience, 20 cm across")))
    th = F["thresholds"]; deep = ", ".join("%s %+.1f" % (n, v) for n, v in F["check"]["deepest_board_dips_player"][2:6])
    sec = ('<!-- sweep30 -->\n<div class="band" style="padding-top:0">\n  <h2>Every key, swept (round 30)</h2>\n'
           '  <p class="note">Every key at the player, at mf, against a straight line through its twelve neighbours, measure by measure: a bar is how far it lies off that line, the dashed lines twice the measure\'s own spread, and a bar in orange is a flag in the list. A key is flagged for its path at the fundamental (the board\'s or the room\'s) over %g spreads off its line, or a step, with its thud or onset moved the matching way by over %g; for a heard measure alone over %g spreads; or for a step in the hammer\'s contact. Those were set until C5, C#5, D5 and B6 flagged; B6 sits on them, so the edge is soft. C5 and C#5 have the two deepest board dips of all 88 keys at the player; next: %s. Hover a bar for its number. The list is also in the trill player (Pair), each flagged key against a neighbour. The sweep: <code>piano30/sweep30.py</code>.</p>\n'
           '  %s\n  <h3>Flagged at the player: %d keys</h3>\n  <div style="overflow-x:auto"><table class="note"><tr><th>Key</th><th>Flagged by (kind, how far)</th><th>Likely cause</th></tr>%s</table></div>\n'
           '  <h3>The averaged listener against the sweep</h3>\n  <ul class="note">%s</ul>\n</div>\n<!-- /sweep30 -->') % (th["cause"], th["effect"], th["alone"], deep, figure(P), len(fl), rows, sizes)
    s = open(PAGE).read()
    if "<!-- sweep30 -->" in s: s = re.sub(r"<!-- sweep30 -->.*?<!-- /sweep30 -->", lambda m: sec, s, flags=re.S)
    else:
        a = '<div class="band" style="padding-top:0">\n  <h2>Switches</h2>'; assert s.count(a) == 1; s = s.replace(a, sec + "\n\n" + a)
    opts = []
    for k, ms in fl:
        q = IDX[k]; nb = q - 1 if nm(q - 1) not in P["flagged"] else q + 1 if nm(q + 1) not in P["flagged"] else q - 1
        opts.append('<option value="%d,%d">%s %s (flagged)</option>' % (min(q, nb), max(q, nb), nm(min(q, nb)), nm(max(q, nb))))
    grp = '<optgroup label="Flagged keys, round 30" id="flag30">%s</optgroup>' % "".join(opts)
    if 'id="flag30"' in s: s = re.sub(r'<optgroup label="Flagged keys, round 30" id="flag30">.*?</optgroup>', lambda m: grp, s, flags=re.S)
    else:
        a = '<option value="95,96">B6 C7 (round 30)</option></select>'; assert s.count(a) == 1; s = s.replace(a, a.replace("</select>", grp + "</select>"))
    open(PAGE, "w").write(s); print("page: %d flagged keys at the player" % len(fl))
if __name__ == "__main__": main()
