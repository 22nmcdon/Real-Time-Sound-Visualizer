"""Round 7's listening page, from results7.json.

    python3 web/docs/listening/lead-over-bed/piano7/page7.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from study7 import VARIANTS, BEST, slug
R = json.load(open(os.path.join(HERE, "results7.json")))
M = R["measures"]
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
LABEL = {m: l for m, l, _ in VARIANTS}
NAMES = {"21": "A0", "24": "C1", "28": "E1", "36": "C2", "43": "G2", "48": "C3"}

def card(c, cls):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def clip(cid, cls): return card(R["clips"][cid], cls)
def cls(m): return "ref" if m == "r7" else "wet" if m == BEST else "proto"
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def ab(m):
    s = slug(m); base = m == "r7"
    head = '<h3>%s</h3><p class="soft">%s</p>' % (E(LABEL[m]), E([w for mm, _, w in VARIANTS if mm == m][0]))
    return head + '<div class="clips">%s</div>' % "".join(clip(k + "-" + s, cls(m)) for k in ("lows", "oct", "lh", "alone", "mono"))

b0 = M["bass"]["r7"]
diag = tab(["The base, struck at 80", "B, measured from the output (published)", "Tenth partial's fall against Bensa's",
            "Partials within 40 dB, first 100 ms (Galembo: 100+ to 4-5 kHz at A0)", "L1 - max(L2..L10), dB (Fletcher)", "Centroid at v 30 / 127, Hz"],
           [[NAMES[k], "%.1e (%s)" % (b0[k]["B"], {"21": "1.6e-4", "48": "about 1e-4"}.get(k, "-")),
             "-" if b0[k]["rate_ratio_n10"] is None else "%.1f x" % b0[k]["rate_ratio_n10"],
             "%d, to %.0f Hz" % (b0[k]["partials_within_40db"], b0[k]["highest_hz"]), "%.0f (%s)" % (b0[k]["l1_less_max_db"], {"21": "-23", "43": "0 at G2"}.get(k, "-")),
             "%.0f / %.0f" % (b0[k]["centroid_hz"][0], b0[k]["centroid_hz"][-1])] for k in NAMES])
bassrows = []
for m in M["bass"]:
    d = M["bass"][m]
    bassrows.append([E(LABEL[m])] + ["B %.1e; %s; %d; %.0f" % (d[k]["B"], "-" if d[k]["rate_ratio_n10"] is None else "%.1fx" % d[k]["rate_ratio_n10"],
                                                           d[k]["partials_within_40db"], d[k]["l1_less_max_db"]) for k in ("21", "28", "36", "43", "48")])
bass = tab(["B; tenth partial's fall against Bensa's; partials within 40 dB; L1 - max"] + [NAMES[k] for k in ("21", "28", "36", "43", "48")], bassrows)
kn = M["knock"]
knock = tab(["At 4 m/s", "Under f0 in the first 100 ms, dB: C4 / C5 / C6 / C7"],
            [[E(LABEL[m]), " / ".join("%.0f" % kn[m][k]["below_f0_db"] for k in ("60", "72", "84", "96"))] for m in ("r7+notaper", "r7")])
to = M["touch"]
touch = tab(["Centroid of the first 300 ms, Hz, at 0.25 / 0.5 / 1 / 2 / 4 / 7 m/s"] + ["C1", "C2", "C4"],
            [[E(LABEL[m])] + [" / ".join("%.0f" % r["centroid_hz"] for r in to[m][k]) for k in ("24", "36", "60")] for m in to])
st = M["stereo"]
stereo = tab(["Phrase", "Worst third octave's side against mid, 250 Hz-5 kHz, dB", "Correlation", "Mono loss, dB"],
             [[E(LABEL[m]), "%.1f" % v["worst_side_db_250_5k"], "%.2f" % v["corr"], "%.2f" % v["mono_loss_db"]] for m, v in st.items()])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Low notes"],
          [[E(LABEL[m]), "%d / %d" % (c["phrase"]["every"], c["phrase"]["fast_broadband"]), "%d / %d" % (c["lows"]["every"], c["lows"]["fast_broadband"])] for m, c in M["clicks"].items()])
cost = M["cost"]
costs = tab(["Change", "Per cent of a core, over the base"], [[E(LABEL[m]), "%.1f" % (100 * v)] for m, v in cost.items() if m != "base_per_voice"])

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round seven</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 7: the bass</h1>
<p class="soft">The listening page for "Round 7 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built. The base is
round 6's p, the same strings struck again on a repeated key, and the knock at its first level tapered above middle C by 2.5 dB an octave (so 5 dB
down at C6, 10 at C8). No stretch, no SE map.</p>

<h2>1. What separates our bass from a grand's</h2>
<p>Measured on the base (<code>bass7.py</code>, each measure first seen to fail on a known-wrong input), against the published figures already
credited. Furthest off first.</p>
%(diag)s
<div class="box numbers-box"><b>What the diagnostic says.</b> Three numbers are furthest off, in this order:
<ol>
<li><b>The strike is narrow and barely changes with touch.</b> Twelve to fifteen partials within 40 dB at A0 to E1, to about 500 Hz, where a grand's A0
has over a hundred to 4-5 kHz; and C1's brightness rises by a third from the softest touch to the hardest (115 to 153 Hz), where Russell and Rossing's hammer law, v^0.41, has it nearly triple. This is
the bass hammer: the fitted one, heavy (about 10 g) with a 4 ms contact. None of the listed changes reaches it; it is the next round's first lever.</li>
<li><b>The partials die too fast.</b> A tenth partial falls 3 to 10 times faster than Bensa's strings at A0 to C2. Part is the loss filter
(change d), most is the bridge's prompt stage, whose share in the bass the next round should fit.</li>
<li><b>The bass is too harmonic.</b> B measured from the output is a third to a half of the published (A0 4.4e-5 against 1.6e-4). Change i fixes it
from E1 to C3; at A0 and C1 six first-order allpasses cannot make that much dispersion at 27 to 33 Hz.</li>
</ol>
Of the listed changes 2 to 6, it predicts the <b>phantom partials</b> and the <b>duplex lengths</b> matter most for the bass - they are what add energy
above the narrow strike - and the board regions and the reflections least. So the bass changes are below in that order, after i and d.</div>

<h2>2. Each change against the base</h2>
<p>Each on the same notes: the low notes alone (A0, C1, E1, C2, G2, C3 at 80), a bass octave pp then ff (C1 and C2 at 25, then 115), a left-hand
pattern pedalled (C, A minor, F, G), and the phrase with its mono fold. Matched for loudness (the low notes and octaves at -29 LUFS or lower if they would
peak over -1 dBFS; the rest at -23).</p>
%(ab)s

<h2>3. Measured</h2>
<h3>The bass, by change</h3>%(bass)s
<p>The best leaves out the board regions: they change each key's balance unevenly - C3's fundamental stood 15 dB over its strongest partial, where
Fletcher's G2 is about level - and cost the most. The reflections bring A0 and E1's fundamentals nearer Fletcher's (-31 and -26 in the best, against -23
and -26).</p>
<h3>The knock's taper</h3>%(knock)s
<h3>Touch</h3><p>Brightness against hammer speed. The base cannot go under 0.5 m/s or over 6; the full range reaches 0.25 and 7. Neither makes the bass
brighten as a grand's does: the hammer, above.</p>%(touch)s
<h3>Stereo</h3>%(stereo)s
<h3>Clicks</h3>%(clk)s
<h3>Costs</h3><p>A voice: %(v).2f per cent of a core on this machine. Over the base, shared, as timed (the timer's noise here is about 1.5 per cent):</p>%(costs)s

<h2>4. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Does the taper fix the top's knock?</b></li>
<li><b>Which change makes the bass stop sounding synthesized?</b> (Or none: the diagnostic's first finding, the bass hammer, is not among them.)</li>
<li><b>Should key noise be a toggle?</b></li>
</ol></div>
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(css=CSS, diag=diag, ab="".join(ab(m) for m, _, _ in VARIANTS), bass=bass, knock=knock,
                                                            touch=touch, stereo=stereo, clk=clk, costs=costs, v=100 * cost["base_per_voice"]))
print("index.html")
