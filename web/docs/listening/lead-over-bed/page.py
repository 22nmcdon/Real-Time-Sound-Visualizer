"""The lead-over-bed listening page, from results.json and measures.json.

    python3 web/docs/listening/lead-over-bed/page.py     # index.html
"""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
M = json.load(open(os.path.join(HERE, "measures.json")))
CSS = open(os.path.join(HERE, "page_css.txt")).read()
E = html.escape
MODELS = [("felt", "Felt piano"), ("modal", "A"), ("board", "B"), ("guide", "C")]

def clip(cid, cls="proto"):
    c = R["clips"][cid]
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))

def bars(model):
    """The first eight partials at middle C, struck at 100: dB under the strongest, as bars."""
    lv = M[model]["60"]["levels_db"]; top = max(lv); w, h = 160, 70
    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="partial levels">' % (w, h + 14)]
    for i, v in enumerate(lv):
        d = max(0.0, min(60.0, top - v)); bh = (60 - d) / 60 * h
        out.append('<rect x="%.1f" y="%.1f" width="14" height="%.1f" fill="var(--slate)"/>' % (6 + i * 19, h - bh, bh))
        out.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="middle">%d</text>' % (13 + i * 19, h + 11, i + 1))
    out.append("</svg>")
    return "".join(out)

def row(label, f, fmt="%.1f"):
    return "<tr><th>%s</th>%s</tr>" % (label, "".join('<td class="n">%s</td>' % (fmt % f(m)) for m, _ in MODELS))

def table():
    h = "<tr><th></th>%s</tr>" % "".join("<th>%s</th>" % E(n) for _, n in MODELS)
    c = lambda m: M[m]["60"]
    rows = [row("Second partial, dB against the first", lambda m: c(m)["levels_db"][1]),
            row("Fourth partial, dB against the first", lambda m: c(m)["levels_db"][3]),
            row("Eighth partial's stretch, cents", lambda m: c(m)["stretch_cents"][7]),
            row("Fall in the first second, dB/s", lambda m: c(m)["fall_0_1_db_per_s"]),
            row("Fall from 2 to 4 s, dB/s", lambda m: c(m)["fall_2_4_db_per_s"]),
            row("Centroid struck soft (35), Hz", lambda m: M[m]["centroid_soft_hz"], "%.0f"),
            row("Centroid struck hard (115), Hz", lambda m: M[m]["centroid_hard_hz"], "%.0f"),
            "<tr><th>Work per voice, per cent of a core</th><td class=\"n\">(core)</td>%s</tr>"
            % "".join('<td class="n">%.2f</td>' % (100 * R["cost"][m]) for m in ("modal", "board", "guide"))]
    return '<div class="scroll"><table>%s%s</table></div>' % (h, "".join(rows))

reads = R["reads"]
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lead over bed</title><style>%(css)s</style></head><body><main>
<h1>A lead over a bed</h1>
<p class="soft">The listening page for <code>web/docs/lead-over-bed.md</code>, 5 Dec. A study: nothing here is built, and the
three modelled pianos are a study-only header (<code>piano.h</code>), not the core.</p>

<div class="box judgement-box"><b>What to listen for.</b> Whether any of A, B and C is a piano you would play over your bed,
and which. Then whether the bed answering the lead (the last pair) is a sound you want, or the accident's stillness is.</div>

<div class="box numbers-box"><b>How the clips were made and matched.</b>
<ul>
<li>The bed and Felt piano are the core itself (<code>render_cpp</code> built from <code>core/include</code> untouched), each run two
seconds before the first note so the bed's Scan has a figure to read. A, B and C are <code>piano.h</code>. No recording of any piano is
read by any of them.</li>
<li>Every clip is matched in loudness by BS.1770's K weighting over the whole clip, ungated: pianos alone at -23 LUFS, single notes
(with silence between) at -29. Over the bed, the bed at -27 and the lead at -24 before they are summed, so between those clips only
the piano differs. The two clips made in one instrument are the core's own sum, matched as a whole to the same loudness as the
mixes. The small line under each clip is what it measured.</li>
<li>The phrase is a ii-V-I-VI in C: rootless voicings over a bass note, a short line over the top, the same notes to the bed and the
piano, as your two instruments heard one keyboard.</li>
<li><b>No sampled reference.</b> The Salamander Grand was to be here, marked as a reference only; this session's network refused the
download (a 403 from its proxy), so it is skipped. Your jazz app's piano is the comparison that counts in any case.</li>
<li>Felt piano here is at Scan nought, as a lead would be. The mixes are summed after each part's own limiter; in one instrument
both hands share one, which turns the pair down by up to %(lim).1f dB on this phrase (the in-one-instrument clips have it).</li>
</ul></div>

<h2>1. One key</h2>
<p>C2, C4 and C6 struck at 100 and held, then middle C four times from soft (30) to hard (120). Listen for the tail that never stops
dying, the shimmer of a held note (two strings a cent apart), and the hard strike's brightness.</p>
<div class="clips">%(notes)s</div>

<h2>2. The phrase, alone</h2>
<div class="clips">%(alone)s</div>

<h2>3. Over your bed</h2>
<p>Your bed alone first, then each piano over it. The bed reads its own figure; the piano is not read.</p>
<div class="clips">%(bed)s%(over)s</div>

<h2>4. In one instrument, today</h2>
<p>Both made by one setup in the core: the lower hand your bed, the upper Felt piano at Scan and Picture nought with its ambience off
(<code>layer_check.py</code> proves each hand alone is the one-hand sound to the bit). The second has the bed reading both hands'
figures, so the lead plays the bed through the screen.</p>
<div class="clips">%(layer)s</div>
<div class="box numbers-box"><b>What the lead does to the bed</b>, before the limiter: the layered pair less the piano alone less the
bed alone, against the bed. Reading its own figure: <b>%(rA).1f dB</b> (nothing: float rounding). Both: <b>%(rboth).1f dB</b>. The
lead's alone: <b>%(rB).1f dB</b>. The measure's null, the solo piano an octave up: %(null).1f dB, so it can fail.</div>

<h2>5. The pianos measured</h2>
<p>Middle C struck at 100 unless said (<code>measures.py</code>; each measure is first held to a known-wrong input). Felt piano's
even partials are missing (a triangle), it sustains at a plateau, and harder playing does not brighten it.</p>
%(table)s
<div class="multi">%(bars)s</div>

<h2>6. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Which piano?</b> Recommended: B, unless C is clearly better to your ear. B follows glide, vibrato and the wheel cleanly, and
each of its laws can be checked by its own numbers.</li>
<li><b>Where does "reads the picture" live?</b> Recommended: an eye beside each hand's speaker in the header, a view over that
hand's Scan and Picture amount.</li>
<li><b>Is a piano that reads nothing a preset on its own?</b> Recommended: only inside <i>Piano over the bed</i> (under Breathing),
with <i>Load into Upper</i> to put it in any hand.</li>
<li><b>Should the bed answer the lead?</b> Recommended: no by default (as your accident), with <i>both</i> one menu away.</li>
<li><b>The shared limiter</b> ducks the bed under a loud lead by up to %(lim).1f dB here. Recommended: leave it, and set the preset's
levels for headroom.</li>
</ol></div>
</main></body></html>
""" % dict(css=CSS, lim=-R["limiter_db"], rA=reads["A"], rboth=reads["both"], rB=reads["B"], null=R["reads_null"],
           notes="".join(clip("notes-" + m, "ref" if m == "felt" else "proto") for m, _ in MODELS),
           alone="".join(clip("alone-" + m, "ref" if m == "felt" else "proto") for m, _ in MODELS),
           bed=clip("bed", "wet"), over="".join(clip("over-" + m, "ref" if m == "felt" else "proto") for m, _ in MODELS),
           layer=clip("layer-A", "ref") + clip("layer-both", "wet"), table=table(),
           bars="".join('<div class="panel"><b>%s: partials 1 to 8 at C4</b>%s</div>' % (E(n), bars(m)) for m, n in MODELS))
open(os.path.join(HERE, "index.html"), "w").write(page)
print("index.html", len(page))
