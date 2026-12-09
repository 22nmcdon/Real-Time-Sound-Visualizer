"""Round 19's listening page, from results19.json.

    python3 web/docs/listening/lead-over-bed/piano19/page19.py
"""
import html, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results19.json"))); M = R.get("measures", {}); CL = R.get("clips", {})
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured.</p>'
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[int(k) % 12] + str(int(k) // 12 - 1)
def card(c, label=None):
    return ('<div class="clip proto"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>' % (E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def group(title, ids, labels=None, note=""):
    cards = [card(CL[i], (labels or {}).get(i)) for i in ids if i in CL]
    return ('<h3>%s</h3><div class="clips">%s</div>%s' % (E(title), "".join(cards), ('<p class="soft">%s</p>' % E(note)) if note else "")) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def fmt(v): return " / ".join("%.1f" % x for x in v) if isinstance(v, list) else "%.1f" % v
def db(x): return "nothing" if x < -200 else "%.0f" % x

def c5():
    c = M.get("c5")
    if not c: return PENDING
    out = ""
    order = ["mid%+d" % t for t in (-2, -1, 0, 1, 2)] + ["top%+d" % t for t in (-2, -1, 0, 1, 2)] + ["alone", "chord", "chord2", "scale", "scale2"]
    for cid in order:
        out += group(CL.get("c5-%s-pl" % cid, {}).get("what", cid), ["c5-%s-pl" % cid, "c5-%s-au" % cid], {"c5-%s-pl" % cid: "At the player", "c5-%s-au" % cid: "At the audience"},
                     note="%s Keys: %s." % (c["listen " + cid], c["keys " + cid]))
    rows = []
    for pt in ("au", "pl"):
        for cid in order[:10] + ["scale", "scale2"]:
            o = c["%s %s" % (cid, pt)]
            rows.append(["%s, %s" % (cid, "audience" if pt == "au" else "player"), "  ".join("%s %+.1f" % (nm(n["key"]), n["l10"] - np.median([q["l10"] for q in o if q is not n])) for n in o)])
    out += "<h3>Each note's first 10 ms against the clip's other notes (dB)</h3>" + tab(["Clip", "Notes, in order"], rows)
    rows = []
    for pt in ("au", "pl"):
        for v in (45, 70, 100):
            L = [c["single"]["%d %d %s" % (k, v, pt)][0] for k in range(60, 85)]
            over = [L[i] - np.median([L[j] for j in range(max(0, i - 3), min(len(L), i + 4)) if j != i]) for i in range(len(L))]
            rows.append(["%s, %d" % ("Audience" if pt == "au" else "Player", v)] + ["%+.1f" % o for o in over])
    out += "<h3>Each key alone: its first 10 ms over its six neighbours' median (dB)</h3>" + tab(["Point, velocity"] + [nm(k) for k in range(60, 85)], rows)
    ab = M.get("c5ab")
    if ab:
        rows = [["%s, %s, %d" % (nm(k), "audience" if pt == "au" else "player", v)] + ["%+.1f / %+.1f" % tuple(ab["%s %d %s %d" % (ex, k, pt, v)]) for ex in ("as", "+fund19=72,73")]
                for k in (72, 73) for pt in ("au", "pl") for v in (45, 70, 100)]
        out += "<h3>The attack (first 10 ms) and the body (0.2 to 0.4 s) against A4, A#4, B4, D5 and D#5's median (dB)</h3>" + tab(["Key, point, velocity", "As it is: attack / body", "Its trim on its fundamental: attack / body"], rows)
        t = M.get("c5tables", {})
        out += tab(["The voicing tables"] + [nm(k) for k in t], [["Loudness trim at 40 / 80 / 110, dB"] + [" / ".join("%+.0f" % x for x in v["trim"]) for v in t.values()],
                                                          ["Treble voicing, dB (the fit's floor is -15)"] + ["%+.0f" % v["tone"] if v["tone"] is not None else "-" for v in t.values()]])
        for fx, title in (("mid", "The mid figure"), ("top", "The top figure"), ("scale", "A4, B4, C5, C#5, D5")):
            out += group("%s: as it is, and with C5's and C#5's trim on their fundamentals (the ear test)" % title, ["cf-%s-as-pl" % fx, "cf-%s-fund-pl" % fx, "cf-%s-as-au" % fx, "cf-%s-fund-au" % fx],
                         {"cf-%s-as-pl" % fx: "As it is, player", "cf-%s-fund-pl" % fx: "Trim on the fundamental, player", "cf-%s-as-au" % fx: "As it is, audience", "cf-%s-fund-au" % fx: "Trim on the fundamental, audience"},
                         note=CL.get("cf-%s-as-pl" % fx, {}).get("what", ""))
    return out

def damper():
    sq, pp, ck = M.get("squeak"), M.get("partpedal"), M.get("checks")
    if not (sq and pp and ck): return PENDING
    out = tab(["Round 19's checks", "Value", "Bound", "Passes", "The null's value"], [[E(c["name"]), fmt(c["value"]), E(c["bound"]), "yes" if c["pass"] else "<b>no</b>", fmt(c["null"])] for c in ck])
    out += tab(["What the releases add between the partials, 2.8 to 7 kHz (dB re the chord's peak)", "The four chords, releases 1 / 2 / 3 / 4", "C5 alone"],
               [[lab, " / ".join(db(x) for x in sq[k]), " / ".join(db(x) for x in sq[k + " c5"])] for k, lab in (("r17", "Round 17's best"), ("smooth", "Smoothed, the bounce kept"), ("best", "Smoothed, no bounce (the base)"))])
    for fx, t in (("ch", "The four chords at the audience, no pedal"), ("chp", "The four chords at the audience, pedalled"), ("ph", "The phrase at the audience")):
        out += group(t + ": round 17's best; smoothed with the bounce; smoothed without", ["dm-%s-r17" % fx, "dm-%s-smooth" % fx, "dm-%s-best" % fx])
    P = ("0.00", "0.20", "0.30", "0.35", "0.40", "0.50", "0.70", "1.00")
    rows = [["%s, %s" % ({"r17": "Round 17's best", "smooth": "Smoothed, bounce kept", "best": "The base"}[lab], "G2" if k == 43 else "G3")] + ["%.0f / %.0f" % (pp["%s %d %s" % (lab, k, p)]["first"], pp["%s %d %s" % (lab, k, p)]["at1"]) for p in P]
            for k in (43, 55) for lab in ("r17", "smooth", "best")]
    out += tab(["Part-pedalling: struck ff, let go at 0.4 s, the pedal held at a depth: the first 0.3 s's fall (dB/s) / the level 1 s on (dB)"] + ["Pedal %s (%.2f mm)" % (p, 1.2 * float(p)) for p in P], rows)
    out += group("G2 struck ff and let go, the pedal held at 0.35", ["pp-r17", "pp-best"])
    co, cp = M.get("cost"), M.get("cost_pedal")
    if co and cp:
        out += tab(["Per cent of a core, 16 voices held", "Round 17's best", "Round 18's best (an exponential a sample)", "Round 19's base (computed once)"], [["", "%.1f" % (100 * co["r17"]), "%.1f" % (100 * co["r18"]), "%.1f" % (100 * co["r19"])]])
        out += tab(["A pedalled passage, per cent of a core", "16 voices", "32", "64"], [[lab] + ["%.1f" % (100 * cp[n][v]) for v in ("16", "32", "64")] for n, lab in (("r17", "Round 17's best"), ("r19", "Round 19's base"))])
    return out

W = {}
W["intro"] = """<p><b>From your answers to round 18.</b> The squeak was the damper: it went with no damper and with the damper's contact smoothed, which you called the most piano-like yet.
That is now the base, made cheap. C5 sounds at the press, at both points, and none of round 18's changes moved it. So this round asks whether the sound belongs to the key or to the figure.
The base sound is round 18's best to the bit, so there is no blind test.</p>"""
W["wc5"] = """<p><b>It belongs to the key, and C#5 has it too.</b> Move the mid figure up a semitone and C#5, now its top note, stands out more than C5 did (12 dB over the clip's other notes in its first 10 ms at
the audience, against C5's 10). Up a tone, D5 in the same place does not (-1). Move C5 to a different place in a scale and it still stands out (8 to 9 dB). Alone, C5 and C#5 are the two keys from C4 to C6 whose first 10 ms stands 6 to 7 dB over their neighbours' at the audience (2 at the player).
C5 and C#5 are also the only two keys whose treble voicing hit the fit's floor of -15 dB. Their loudness trims, +5 to +7 dB, were set to make up the rest. Those trims bring their
body up at the player, where they were fitted, but they lift the attack with it. At the audience the body of C5 is still 8 dB under its neighbours' (its fundamental falls in a deeper dip
there), while its attack stands 7 to 8 dB over. A loud start over a weak body is a knock. That is also why round 18's trim-at-the-neighbours' test changed nothing you could hear: it lowered the attack and the body together, and left the gap.</p>
<p><b>The ear test, not a fix.</b> The last clips move C5's and C#5's trims off the attack and onto the fundamental. Their voices take their neighbours' trim, and the rest goes to a
peaking filter at the fundamental. At the player the attack is then level with its neighbours' and the body a little over. At the audience the attack stands 3 to 5 dB over and the body is still 9 dB under.
The audience's dip near 523 Hz is out of the voicing's reach, so this may not be the whole answer. Tell us which you hear, and whether it is less of a knock.</p>"""
W["wd"] = """<p><b>The damper, made cheap.</b> The smoothing's coefficient is computed once, not every sample. Round 18's +4.6 per cent of a core is gone (the cost table). Round 18's squeak checks still pass.
<b>What the bounce adds.</b> With the contact smoothed but the bounce kept (round 18's ablation 12, the one you praised), one release in four still adds a little treble (round 18 measured -62 dB, against -38 before).
Taking the bounce out leaves nothing. It also changes part-pedalling (next).</p>
<p><b>Part-pedalling.</b> Lehtonen, Askenfelt and Valimaki (2009) found three stages: a free decay, a fast one while the damper touches, and a slow final one. They place part-pedalling's middle "roughly 0.5 mm above full damping" on G3, and say the
effect lies "within a very limited range of damper height". Round 17's G2 stopped damping by 0.36 mm (pedal 0.3). The smoothing carries it to about 0.84 mm (pedal 0.7), which brackets their 0.5 mm.
G3 ends near 0.4 mm in both. So the smoothing has not moved it out of what they measured. It is wider on G2, and they give no number for the width. It is left as it is, and the three stages are held by the check above.</p>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round nineteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 19: C5, the key or the figure</h1>
<p class="soft">The listening page for "Round 19 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built.</p>
%(intro)s
<h2>C5</h2>
%(wc5)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>In the moved figures, does the sound follow C5,</b> wherever it falls, or stay in the figure's place? Does C#5 have it too? (Each clip says which note to listen to.)</li>
<li><b>The ear test:</b> with C5's and C#5's trim on their fundamentals, is the knock less, gone, or the same, at the player and at the audience?</li>
<li><b>The damper:</b> smoothed with the bounce kept, or without? (The base is without.)</li>
</ol></div>
%(c5)s
<h2>The damper: its cost and part-pedalling</h2>
%(wd)s
%(damper)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, c5=c5(), damper=damper()))
print("index.html")
