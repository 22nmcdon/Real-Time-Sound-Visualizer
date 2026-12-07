"""Round 9's listening page, from plate9.json and results9.json.

    python3 web/docs/listening/lead-over-bed/piano9/page9.py     # index.html
"""
import html, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R = json.load(open(os.path.join(HERE, "results9.json")))
P = json.load(open(os.path.join(HERE, "plate9.json")))
M = R["measures"]
import words9
WORDS = words9.words(R, P, M)
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
from study9 import VARIANTS, PLATE, BEST, ALONE, slug
LABEL = {m: l for m, l, _ in VARIANTS}; WHAT = {m: w for m, _, w in VARIANTS}

def card(c, cls, what=None, label=None):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(label or c["label"]), E(what if what is not None else c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def cls(m): return "ref" if m == "r9" else "wet" if m == BEST else "proto"
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
KIND = [("lows", "Low notes alone"), ("oct", "Octave pp, then ff"), ("lh", "Left hand, pedalled"), ("alone", "Phrase"), ("mono", "Phrase in mono"),
        ("top", "Top two octaves")] + [(nm, nm + " alone, at 80") for nm in ALONE.values()]
def ab(m):
    s = slug(m)
    return ('<h3>%s</h3><p class="soft">%s</p><div class="clips">%s</div>' % (E(LABEL[m]), E(WHAT[m]),
            "".join(card(R["clips"][k + "-" + s], cls(m), what=w, label=LABEL[m]) for k, w in KIND)))
def behind():
    out = []
    for what, title in (("top", "The top passage"), ("C6", "C6 alone, at 80"), ("C7", "C7 alone, at 80")):
        b = R["behind"]
        out.append('<h3>%s</h3><div class="clips">%s%s%s</div>' % (title, card(b["%s-ref" % what], "ref", what="The base, at the gain the differences have"),
                   card(b["%s-plate" % what], "proto", what="3b minus the base: what the plate board adds, unvoiced"),
                   card(b["%s-best" % what], "wet", what="4 minus the base: what the voiced plate board adds")))
    return "".join(out)

v = P["validate"]
VNAME = {"base": "Base: one point, DenseBoard", "eta2_alloc_one_point": "Changes 1 and 2, one point", "regions": "Round 8's regions",
         "balanced": "Round 8's regions, balanced", "plate": "Changes 1 to 3: the plate"}
valid = tab(["Board", "Swing with frequency at a key, ± dB (10-90 per cent / 1-99)", "Bass bridge against long, dB", "Neighbours' mean mobility, median / worst dB",
             "Neighbours alike under f_g / over f_g (same zone; across a rib)", "Modal mass that puts the long bridge at 10<sup>3</sup> kg/s"],
            [[E(VNAME[k]), "%.1f / %.1f" % (x["swing_db_median"], x["peaks_db_median"]), "%+.1f" % x["bass_vs_long_db"],
              "%.2f / %.2f" % (x["neighbour_db_median"], x["neighbour_db_max"]),
              "%.2f / %.2f (%.2f; %.2f)" % (x["neighbour_corr_under_fg"], x["neighbour_corr_over_fg"], x["corr_over_fg_same_zone"], x["corr_over_fg_across_rib"]),
              "%.1f kg" % x["modal_mass_kg"]] for k, x in ((k, v[k]) for k in ("base", "eta2_alloc_one_point", "regions", "balanced", "plate"))])
rank = tab(["Rank K", "Energy kept", "Worst key's error, dB under its drive", "Median key's"],
           [[k, "%.1f per cent" % (100 * x["energy_kept"]), "%.1f" % x["worst_key_error_db"], "%.1f" % x["median_key_error_db"]] for k, x in P["rank"].items() if k != "88"])
loc = tab(["Localisation (fall per zone / zones reached)", "Overlap a key sees over f_g (Schroeder: 0.33)", "Neighbours across a rib alike, over f_g"],
          [["e per zone / 1 (the research's, built)" if k == "1/1" else "e per %s zones / %s" % tuple(k.split("/")), "%.2f" % x["overlap"], "%.2f" % x["corr_across_rib"]]
           for k, x in P["localisation"].items()] + [["One point (every key every mode)", "%.2f" % P["overlap_over_fg"]["one_point"], "1.00"]])
def three(d): return ["%.1f" % d["rms_db"], "%+.1f" % d["worst_db"], "%.0f per cent" % (100 * d["over_6db"])]
halo = tab(["Against the base, every third key C5 to C8", "Fundamental against the strike's rest: RMS", "Worst", "Over 6 dB",
            "Heard partials' change (round 8's swing): RMS", "Worst", "Over 6 dB"],
           [[E(LABEL[m])] + three(M["halo"][m]) + three(M["swing"][m]) for m in M["halo"]])
bal = tab(["Each board on its own terms, every key C5 to C8", "Fundamental against the strike's rest: roughness about its trend, RMS dB",
           "Neighbours' step, median / worst dB"],
          [[E(LABEL[m]), "%.1f" % x["rough_rms_db"], "%.1f / %.1f" % (x["neighbour_median_db"], x["neighbour_max_db"])] for m, x in M["balance"].items()])
share = tab(["Board against the string direct, held 0.1-1 s, every key C5 to C8", "Median dB", "Range"],
            [[E(LABEL[m]), "%+.1f" % x["median_db"], "%+.1f to %+.1f" % (x["min_db"], x["max_db"])] for m, x in M["board_share"].items()])
ev = M["evenness"]
even = tab(["Every key A0 to C8 at 80, 1.5 s", "Against the base, RMS dB", "Neighbours' step, median dB", "Worst", "Steps over 1 dB"],
           [[E(LABEL[m]), "%.1f" % x["vs_base_rms_db"], "%.2f" % x["neighbour_median_db"], "%.1f" % x["neighbour_max_db"], "%.0f per cent" % (100 * x["neighbour_over_1db"])]
            for m, x in ev.items()] + [["4, struck at %s" % t, "%.1f" % x["vs_base_rms_db"], "%.2f" % x["neighbour_median_db"], "%.1f" % x["neighbour_max_db"],
                                       "%.0f per cent" % (100 * x["neighbour_over_1db"])] for t, x in M["voicing_other_touch"].items()])
KN = {"21": "A0", "24": "C1", "28": "E1", "36": "C2", "43": "G2", "48": "C3"}
bass = tab(["Upper partials' fall against Bensa's (stood); B; partials within 40 dB; L1 - max"] + list(KN.values()),
           [[E(LABEL[m])] + ["%s (%d); %.1e; %d; %.0f" % ("-" if d[k]["upper_fall"] is None else "%.1fx" % d[k]["upper_fall"], d[k]["upper_stood"], d[k]["B"],
                                                         d[k]["partials_within_40db"], d[k]["l1_less_max_db"]) for k in KN] for m, d in M["bass"].items()])
td = M["treble_decay"]
decay = tab(["Base, at 80", "Partial 2 against the fundamental, early (0.05-0.15 s)", "Held (1-2 s)", "Bensa et al.'s losses predict, held"],
            [[k, "%.0f dB" % x["early_db"], "%.0f dB" % x["held_db"], "%.0f dB" % x["bensa_predicts_db"]] for k, x in td.items()])
st = M["stereo"]
stereo = tab(["", "Phrase: worst side band dB / corr. / mono loss dB", "Left hand", "Top passage"],
             [[E(LABEL[m])] + ["%.1f / %.2f / %.2f" % (x[c]["worst_side_db_250_5k"], x[c]["corr"], x[c]["mono_loss_db"]) for c in ("phrase", "lh", "top")] for m, x in st.items()])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Low notes", "Top passage"],
          [[E(LABEL[m])] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "lows", "top")] for m, c in M["clicks"].items()])
cost = M["cost"]
costs = tab(["Change", "Per cent of a core, over the base"],
            [[E(LABEL.get(m, "3c. The plate whole (rank 88), for reference")), "%.1f" % (100 * x)] for m, x in cost.items() if m != "base_per_voice"])
vo = np.array([R["voicing"][str(k)] for k in range(21, 109)])

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round nine</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 9: the board rebuilt from the research</h1>
<p class="soft">The listening page for "Round 9 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built. The owner's
research is <code>research.md</code> beside this page. The base is round 8's: round 7's best, one drive point. The bass hammer is round 10's.</p>
%(intro)s

<h2>1. What the research says against our board, checked</h2>
%(checked)s

<h2>2. The changes, one at a time</h2>
%(changes)s
<h3>The plate's rank</h3>%(rank)s
%(rankwords)s

<h2>3. The research's validation</h2>
%(validwords)s
%(valid)s
<h3>Localisation against overlap</h3>%(locwords)s%(loc)s

<h2>4. What sits behind the top notes</h2>
<p class="soft">A finding, not a target: nothing here is tuned to change it. The owner hears it as what a board does, and asked to see what the research's board makes of it.</p>
%(halowords)s
%(behind)s
%(halo)s
%(balwords)s
%(bal)s
%(share)s

<h2>5. Each against the base</h2>
<p>The usual notes: the low notes alone (A0, C1, E1, C2, G2, C3 at 80), a bass octave pp then ff, the left-hand pattern pedalled, the phrase and its
mono fold, the top passage (C6 to C8), and C5 to C8 alone. Matched for loudness (the low notes, octaves and single notes at -29 LUFS, the rest at -23,
each lower if it would peak over -1 dBFS).</p>
%(ab)s

<h2>6. Measured</h2>
<h3>Every key's loudness, and the voicing</h3>%(voicewords)s%(even)s
<h3>The bass</h3>%(bass)s
<h3>Stereo</h3>%(stereowords)s%(stereo)s
<h3>Clicks</h3>%(clk)s<p>The top passage's twelve are its own treble strikes, 1 ms after the notes, as in round 8; none survives the core's rule.</p>
<h3>Costs</h3><p>A voice: %(v).2f per cent of a core on this machine. Over the base, shared, as timed (the timer's noise here is about 1.5 per cent):</p>%(costs)s
%(costwords)s

<h2>7. What the research does not answer</h2>
<h3>How much of a held treble note comes through the board</h3>%(sharewords)s
<h3>The held treble is nearly bare fundamental: do published decays agree?</h3>%(decaywords)s%(decay)s

<h2>8. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>How does what sits behind the top notes sound now, compared with round 8's regions?</b></li>
<li><b>Does the rebuilt board keep what regions added?</b></li>
<li><b>Is the voicing trim needed, or does the plate model alone sound even?</b> (3b is the plate alone, 4 the plate voiced.)</li>
</ol></div>
</main></body></html>
"""
fill = dict(WORDS); fill.update(css=CSS, rank=rank, valid=valid, loc=loc, behind=behind(), halo=halo, bal=bal, share=share,
                                ab="".join(ab(m) for m, _, _ in VARIANTS), even=even, bass=bass, stereo=stereo, clk=clk, costs=costs, decay=decay,
                                v=100 * cost["base_per_voice"])
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
