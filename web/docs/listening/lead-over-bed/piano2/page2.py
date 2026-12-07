"""Round 2's listening page, from results2.json and measures2.json.

    python3 web/docs/listening/lead-over-bed/piano2/page2.py     # index.html
"""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results2.json")))
M = json.load(open(os.path.join(HERE, "measures2.json")))
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
COLS = [("felt", "Felt piano"), ("guide", "Round 1's C"), ("pulse", "Strings, old pulse"), ("power", "Power law"),
        ("hc", "Hunt-Crossley"), ("stulov", "Stulov"), ("fit", "Fitted"), ("full-fit", "Full")]
HAM = ["pulse", "power", "hc", "stulov", "fit"]

def clip(cid, cls="proto"):
    c = R["clips"][cid]
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))

def cls(m): return "ref" if m in ("felt", "guide") else "wet" if m.startswith("full") else "proto"

def force_svg(model, key):
    """The force on the strings over the first 4 ms, struck at 30, 80 and 120, each scaled to its own peak."""
    w, h = 220, 80; inks = ["var(--sage)", "var(--slate)", "var(--rust)"]
    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="hammer force, %s, key %d">' % (w, h + 12, model, key),
           '<line x1="0" y1="%d" x2="%d" y2="%d" stroke="var(--line)"/>' % (h, w, h)]
    for v, ink in zip((30, 80, 120), inks):
        f = R["forces"]["%s-%d-%d" % (model, key, v)]; pk = max(max(f), 1e-9); n = len(f)
        pts = " ".join("%.1f,%.1f" % (i / (0.004 * 48000) * w, h - 2 - (h - 8) * a / pk) for i, a in enumerate(f))
        out.append('<polyline fill="none" stroke="%s" stroke-width="1.4" points="%s"/>' % (ink, pts))
    for ms in (1, 2, 3):
        out.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="middle">%d ms</text>' % (ms / 4 * w, h + 11, ms))
    out.append("</svg>")
    return "".join(out)

def table(rows, cols=COLS):
    h = "<tr><th></th>%s</tr>" % "".join("<th>%s</th>" % E(n) for _, n in cols)
    body = ""
    for label, f, fmt in rows:
        cells = []
        for m, _ in cols:
            try: v = f(m); cells.append('<td class="n">%s</td>' % (fmt % v if v is not None else "-"))
            except (KeyError, TypeError): cells.append('<td class="n">-</td>')
        body += "<tr><th>%s</th>%s</tr>" % (label, "".join(cells))
    return '<div class="scroll"><table>%s%s</table></div>' % (h, body)

L = M["laws"]; K = M["contact"]; cost = R["cost"]
def cpct(m):
    if m == "full-fit": return 100 * cost["full-fit-nos"]
    if m == "guide": return 0.15
    return 100 * cost[m] if m in cost else None
laws = table([
    ("Second partial at C4, dB against the first", lambda m: L[m]["60"]["levels_db"][1], "%.1f"),
    ("Fifth partial at C4, dB against the first", lambda m: L[m]["60"]["levels_db"][4], "%.1f"),
    ("Eighth partial's stretch at C4, cents", lambda m: None if m == "felt" else L[m]["60"]["stretch_cents"][7], "%.0f"),   # Felt piano has no eighth partial: the finder reads noise there
    ("C4: fall in the first second / from 3 to 7.5 s, dB/s", lambda m: "%.1f / %.1f" % (L[m]["60"]["early_db_per_s"], L[m]["60"]["late_db_per_s"]), "%s"),
    ("C2: the same", lambda m: "%.1f / %.1f" % (L[m]["36"]["early_db_per_s"], L[m]["36"]["late_db_per_s"]), "%s"),
    ("Centroid at C4, soft (35) / hard (115), Hz", lambda m: "%.0f / %.0f" % (L[m]["centroid_soft_hz"], L[m]["centroid_hard_hz"]), "%s"),
    ("Partials 6-12 against 1-3, hard less soft, C2 / C4 / C6, dB", lambda m: " / ".join("%.1f" % L[m]["bright"][k]["rise"] for k in ("36", "60", "84")), "%s"),
    ("Contact at C4, struck 30 / 80 / 120, ms", lambda m: " / ".join("%.2f" % K[m]["60"][v]["contact_ms"] for v in ("30", "80", "120")), "%s"),
    ("Contact at C2 struck 120: first, ms, and how many", lambda m: "%.2f, %d" % (K[m]["36"]["120"]["contact_ms"], K[m]["36"]["120"]["contacts"]), "%s"),
    ("Hammer speed kept on leaving, C4 at 80", lambda m: K[m]["60"]["80"]["rebound"], "%.2f"),
    ("Force shape soft against hard at C4 (1 = one shape)", lambda m: K[m]["answer_c4"], "%.3f"),
    ("Work per voice, per cent of a core", cpct, "%.2f"),
])
S = M["strings"]
strings = '<div class="scroll"><table><tr><th>Key</th><th>Strings</th><th>Units</th><th>Fall, first second, dB/s</th><th>Fall, 3 to 7.5 s, dB/s</th><th>Two stages</th></tr>%s</table></div>' % "".join(
    "<tr><th>%s</th><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%.1f</td><td class=\"n\">%.1f</td><td>%s</td></tr>"
    % (k, v["strings"], v["units"], v["early_db_per_s"], v["late_db_per_s"], "yes" if v["two_stage"] else "no") for k, v in S.items())
ph = M["phantoms"]["full-fit"]; sy = M["sympathy"]["full-fit"]
contacts = "".join('<div class="panel"><b>%s, %s</b>%s</div>' % (E(dict(COLS)[m]), n, force_svg(m, k))
                   for m in HAM for k, n in ((36, "C2"), (60, "C4"), (84, "C6")))

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round two</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 2: hammered</h1>
<p class="soft">The listening page for "Round 2 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is
built and no preset changed. Round 2 refines C, the waveguide strings, in the order you gave: a hammer instead of a pluck, the strings
a piano has, then the rest of the piano.</p>

<div class="box judgement-box"><b>What to listen for.</b> First, <i>Round 1's C</i> against <i>Strings, old pulse</i> against the
hammers: does the hammer stop it sounding plucked, and is that the hammer or the strings? Then the three literature felts against each
other (they measure within a decibel) and against <i>Fitted</i>, the same felt law on your research's heavier hammers, its stiffness fitted
key by key to the contact times Askenfelt and Jansson measured: longer contacts, so darker, but brightening more with force in the bass
and middle. Last, whether <i>Full</i> (built on <i>Fitted</i>), with the sympathetic strings and the pedal, sounds more like a piano in a
room or only busier.</div>

<div class="box numbers-box"><b>How the clips were made and matched.</b>
<ul>
<li>Felt piano and the bed are the core (<code>render_cpp</code> over <code>core/include</code>, untouched); round 1's C is
<code>../piano.h</code>; everything else is <code>piano2.h</code>. No recording of any piano is read by any of them, and none was used
to fit them: every number is a law from the literature (the doc lists them).</li>
<li>Matched as round 1: BS.1770's K weighting, ungated. Keys at -29 LUFS, the phrase alone at -23; over the bed, the bed at -27 and the
lead at -24 before they are summed.</li>
<li>The first six are through round 1's ten-resonance board, so that between them only the hammer and the strings differ. <i>Full</i> has
its own board of 32.</li>
<li>The keys: C2, C4 and C6, each struck at 40, 80 and 120. The phrase is round 1's ii-V-I-VI.</li>
</ul></div>

<h2>1. One key, three velocities</h2>
<div class="clips">%(keys)s</div>

<h2>2. The phrase, alone</h2>
<div class="clips">%(alone)s</div>

<h2>3. Over your bed</h2>
<div class="clips">%(bed)s%(over)s</div>

<h2>4. The hammer, drawn</h2>
<p>The force on the strings over the first 4 ms, struck at <span style="color:var(--sage)">30</span>,
<span style="color:var(--slate)">80</span> and <span style="color:var(--rust)">120</span>, each drawn to its own peak so the shapes
compare. Round 1's pulse is one shape, stretched. A hammer's force changes shape as the strike is harder: at middle C the wave
reflected from the agraffe arrives while the felt is still on the string and puts a notch in the force, and at C2 struck hard a small
second contact follows the first.</p>
<div class="multi">%(contacts)s</div>

<h2>5. The pianos measured</h2>
<p><code>measures2.py</code>; each measure was first seen to fail on a known-wrong input. Struck at 100 unless said.</p>
%(laws)s
<h3>Strings a note, and the two-stage decay</h3>
<p>One string from A0 to F#1, two from G1 to C3, three from C#3 up (the count HyperPhysics gives for a grand). A lone string decays in two
stages through its two polarisations; a unison through its coupling at the bridge. Struck at 90, the fitted hammer.</p>
%(strings)s
<div class="box numbers-box"><b>The rest of the piano, in Full.</b> The bass's phantom partials at C2 are %(ph).0f dB under the note
struck hard, and grow %(phg).1f dB from 40 to 120 where the note grows %(ng).1f (twice, as a product of the string's motion should).
After a C major chord struck and damped, the strings above F6, which have no dampers, leave a tail %(sy).0f dB under the strike where
there was none; with the pedal down the other strings add %(sp).1f dB to the tail the held notes leave. The sympathetic strings cost
%(su).1f per cent of a core per hand with the pedal up and %(sd).1f down.</div>

<h2>6. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Does the hammer stop it sounding plucked?</b> Compare round 1's C, the strings with the old pulse and the three hammers.</li>
<li><b>Fitted or the literature's felts?</b> Fitted matches the measured contact times and is darker; the three literature felts are
brighter and measure alike. Recommended: Fitted, unless it sounds dull to you, in which case Stulov's.</li>
<li><b>Full: better, or only busier?</b> If better, which part (the halo with the pedal, the knock, the bass)?</li>
<li><b>Is it a piano yet?</b> If not, what is most wrong: the attack, the tail, the brightness of the top, the bass?</li>
</ol></div>
</main></body></html>
""" % dict(css=CSS,
           keys="".join(clip("keys-" + m, cls(m)) for m, _ in COLS),
           alone="".join(clip("alone-" + m, cls(m)) for m, _ in COLS) + clip("alone-pedal", "wet"),
           bed=clip("bed", "ref"), over="".join(clip("over-" + m, cls(m)) for m, _ in COLS) + clip("over-pedal", "wet"),
           contacts=contacts, laws=laws, strings=strings,
           ph=-ph["share_hard_db"], phg=ph["phantom_growth_db"], ng=ph["note_growth_db"], sy=-sy["damped_tail_db"],
           sp=sy["pedal_adds_db"], su=100 * cost["sympathy_up_per_second"], sd=100 * cost["sympathy_down_per_second"])
open(os.path.join(HERE, "index.html"), "w").write(page)
print("index.html", len(page))
