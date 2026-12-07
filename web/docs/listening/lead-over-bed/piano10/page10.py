"""Round 10's listening page, from results10.json (its words in words10.py, their numbers read from the results).

    python3 web/docs/listening/lead-over-bed/piano10/page10.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R = json.load(open(os.path.join(HERE, "results10.json")))
M = R["measures"]
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
from study10 import VARIANTS as V1, BEST, TREBLE, slug
from study10b import R_VARIANTS, BEST_R
VARIANTS = V1[:2] + R_VARIANTS[:1] + V1[2:3] + R_VARIANTS[1:4] + V1[3:] + R_VARIANTS[4:]
import words10
W = words10.words(R)
LABEL = {m: l for m, l, _ in VARIANTS}; WHAT = {m: w for m, _, w in VARIANTS}

def card(c, cls, what=None, label=None):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(label or c["label"]), E(what if what is not None else c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def cls(m): return "ref" if m == "r10" else "wet" if m in (BEST, BEST_R) else "proto"
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def group(title, ids, models, what):
    cards = [card(R["clips"]["%s-%s" % (i, slug(m))], cls(m), what=what, label=LABEL[m]) for i in ids for m in models if "%s-%s" % (i, slug(m)) in R["clips"]]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards))
KIND = [("lows", "Low notes alone"), ("oct", "Octave pp, then ff"), ("lh", "Left hand, pedalled"), ("alone", "Phrase"), ("mono", "Phrase in mono"), ("top", "Top two octaves")]
def ab(m):
    s = slug(m)
    extra = [(nm, nm + " alone, at 80") for nm in TREBLE.values() if "%s-%s" % (nm, s) in R["clips"]]
    return ('<h3>%s</h3><p class="soft">%s</p><div class="clips">%s</div>' % (E(LABEL[m]), E(WHAT[m]),
            "".join(card(R["clips"][k + "-" + s], cls(m), what=w, label=LABEL[m]) for k, w in KIND + extra)))

ev = M["evenness"]
VEL = ("40", "64", "80", "95", "110")
even = tab(["Neighbouring keys' step, worst dB (median), A0 to C8"] + ["at %s" % v for v in VEL],
           [[E(LABEL[m])] + ["%.1f (%.2f)" % (ev[m][v]["max_db"], ev[m][v]["median_db"]) for v in VEL] for m in ev])
mid = tab(["The middle, A3 to E4: worst step, dB"] + ["at %s" % v for v in VEL], [[E(LABEL[m])] + ["%.1f" % ev[m][v]["middle_max_db"] for v in VEL] for m in ev])
e80 = M["evenness80"]
even80 = tab(["Each other change, at 80", "Worst step, dB", "Median"], [[E(LABEL[m]), "%.1f" % x["80"]["max_db"], "%.2f" % x["80"]["median_db"]] for m, x in e80.items()])
KN = {"21": "A0", "24": "C1", "28": "E1", "36": "C2", "43": "G2", "48": "C3"}
bass = tab(["Upper partials' fall against Bensa's (stood); partials within 40 dB, to Hz; L1 - max"] + list(KN.values()),
           [[E(LABEL[m])] + ["%s (%d); %d, %.0f; %.0f" % ("-" if d[k]["upper_fall"] is None else "%.1fx" % d[k]["upper_fall"], d[k]["upper_stood"], d[k]["partials_40db"],
                                                       d[k]["highest_hz"], d[k]["l1_less_max_db"]) for k in KN] for m, d in M["bass"].items()])
touch = tab(["The strike by touch, 0.5 to 7 m/s: the hammer's force bandwidth (40 dB down), Hz; the note's centroid, times"] + list(KN.values()),
            [[E(LABEL[m])] + ["%.0f &rarr; %.0f (x%.1f); x%.2f" % (d[k]["force_bw_pp"], d[k]["force_bw_ff"], d[k]["force_bw_ff"] / d[k]["force_bw_pp"], d[k]["centroid_ratio"])
                              for k in KN] for m, d in M["bass"].items()])
FF = M["fund_fall"]
twostage = tab(["The fundamental's own fall at 80, dB a second: 0.1-0.8 s / 2-5 s (a rise reads negative)", "C1", "C2", "G2", "C3"],
               [[E(LABEL[m])] + ["%.1f / %.1f" % (d[k]["early"], d[k]["late"]) for k in ("24", "36", "43", "48")] for m, d in FF.items()])
HF = M["hammer_fit"]
hfit = tab(["Russell and Rossing's keys", "f_max at 1 / 4 m/s, Hz: theirs", "2R (hysteresis)", "p, b, (p-1)/(p+1)", "2R0 (power law)", "p, b, (p-1)/(p+1)"],
           [[a["note"], "%.0f / %.0f" % (a["a"], a["a"] * 4 ** a["b"]), "%.0f / %.0f" % (a["f1"], a["f4"]), "%.2f, %.2f, %.2f" % (a["p"], a["b_got"], a["b_power_law"]),
             "%.0f / %.0f" % (b["f1"], b["f4"]), "%.2f, %.2f, %.2f" % (b["p"], b["b_got"], b["b_power_law"])] for a, b in zip(HF["rr"]["fit"], HF["rr0"]["fit"])])
CT = M["contacts"]; HN = {"r10": "Base (round 2's felt)", "r10+hm=pub": "2 (published felt, round 2's fit)", "r10+hr=rrb": "2R", "r10+hr=rr0b": "2R0", "r10+hr=rr0sb": "2S"}
contacts = tab(["On the strings, struck at 100: first contact, ms; contacts at 127"] + ["A0", "C1", "E1", "C2", "G2", "C3", "C4"],
               [[E(HN[m])] + ["%.2f; %d" % (d[k]["first_ms"], d[k]["ff_contacts"]) for k in ("21", "24", "28", "36", "43", "48", "60")] for m, d in CT.items()])
PP = M["partials_pp_ff"]
ppff = tab(["Partials within 40 dB, first 100 ms, to Hz; L1 - max", "A0 pp (0.5 m/s)", "A0 ff (5 m/s)", "C1 pp", "C1 ff"],
           [[E(HN[m])] + ["%d to %.0f; %.0f" % (d[k]["partials_40db"], d[k]["highest_hz"], d[k]["l1_less_max_db"]) for k in ("21-pp", "21-ff", "24-pp", "24-ff")] for m, d in PP.items()]
           + [["Russell and Rossing (A0, dynamic not given)", "up to 50, to about 3 kHz; to -25", "", "", ""], ["Galembo et al. (A0)", "over 100, to 4-5 kHz", "", "", ""]])
bal = tab(["What sits behind the top notes (round 9's measure), every key C5 to C8", "Roughness about its trend, RMS dB", "Mean, fundamental held against the strike's rest, dB"],
          [[E(LABEL[m]), "%.1f" % x["rough_rms_db"], "%+.1f" % x["mean_db"]] for m, x in M["balance"].items()])
share = tab(["Held treble note, 0.1-1 s", "The board against the direct sound, median dB"], [[E(LABEL[m]), "%+.1f" % x] for m, x in M["board_share"].items()])
st = M["stereo"]
stereo = tab(["", "Phrase: worst side band dB / corr. / mono loss dB", "Left hand", "Top passage"],
             [[E(LABEL[m])] + ["%.1f / %.2f / %.2f" % (x[c]["worst_side_db_250_5k"], x[c]["corr"], x[c]["mono_loss_db"]) for c in ("phrase", "lh", "top")] for m, x in st.items()])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Low notes", "Top passage"],
          [[E(LABEL[m])] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "lows", "top")] for m, c in M["clicks"].items()])
cost = M["cost"]
costs = tab(["Change", "Per cent of a core, over the base"], [[E(LABEL[m]), "%.1f" % (100 * x)] for m, x in list(cost.items()) + list(M["cost_r"].items()) if m != "base_per_voice"])

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round ten</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 10: even at every touch, and the bass</h1>
<p class="soft">The listening page for "Round 10 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built. The base is
round 9's 4, the plate board at rank 24, voiced at 80. Every change carries its own voicing, fitted on its own model, so it is heard as even as it can
be made.</p>
%(intro)s

<h2>1. Voicing across touch</h2>
%(w1)s
%(mid_clips)s
%(even)s
%(mid)s

<h2>2. The bass hammer</h2>
%(w2)s
%(lows_clips)s
<h3>The research's hammer, fitted</h3>%(w2r)s%(hfit)s
<h3>On the strings</h3>%(contacts)s%(ppff)s
<h3>Brightness by touch</h3>%(touch)s

<h2>3. The bass's bridge share</h2>
%(w3)s
%(bass)s
%(twostage)s

<h2>4. Rank 32</h2>
%(w4)s

<h2>5. Study: less of the direct sound</h2>
%(w5)s
%(share)s
%(bal)s

<h2>6. Each against the base</h2>
<p>The usual notes: the low notes alone (A0 to C3 at 80), a bass octave pp then ff, the left-hand pattern pedalled, the phrase and its mono fold,
the top passage, and, for the base, the direct-sound studies and the best, C5 to C8 alone. Matched for loudness (low notes, octaves and single notes
at -29 LUFS, the rest at -23, each lower if it would peak over -1 dBFS).</p>
%(ab)s

<h2>7. Measured</h2>
<h3>Evenness at 80, the other changes</h3>%(even80)s
<h3>Stereo</h3>%(stereo)s
<h3>Clicks</h3>%(clk)s<p>The top passage's twelve are its own treble strikes, 1 ms after the notes, as in rounds 8 and 9; none survives the core's rule.</p>
<h3>Costs</h3><p>A voice: %(v).2f per cent of a core on this machine. Over the base, shared, as timed (the timer's noise here is about 1.5 per cent):</p>%(costs)s
%(wcost)s

<h2>8. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Is the middle even now at every touch?</b> And 1, a trim alone, or 1b, the felt set at pp and ff and a trim?</li>
<li><b>Does the bass stop sounding synthesized?</b> With 2 (the first fit) or 2R (the research's hammer)? With hysteresis or without (2R0)?</li>
<li><b>Rank 32 or 24?</b></li>
<li><b>Does less direct sound make the piano truer or duller?</b></li>
</ol></div>
</main></body></html>
"""
LOWM = ["r10", "r10+hm=pub+vt=h80", "r10+hr=rrb+vt=r80", "r10+hr=rr0b+vt=r080", "r10+hr=rr0sb+vt=rs80", "r10+flat=1+vt=f80", "r10+cs=s1+vt=s80", BEST, BEST_R]
fill = dict(W)
fill.update(css=CSS, even=even, mid=mid, even80=even80, bass=bass, touch=touch, twostage=twostage, bal=bal, share=share, stereo=stereo, clk=clk, costs=costs,
            v=100 * cost["base_per_voice"], ab="".join(ab(m) for m, _, _ in VARIANTS),
            hfit=hfit, contacts=contacts, ppff=ppff,
            mid_clips="".join(group("The middle, A3 to E4 and back, " + d, ["mid" + d], ["r10", "r10+vt=v1", "r10+hr=rr0b+vt=r1", BEST, BEST_R], "Chromatic, 0.45 s a note") for d in ("pp", "mf", "ff")),
            lows_clips="".join(group("The low notes, " + d, ["lows" + d], LOWM, "A0, C1, E1, C2, G2, C3") for d in ("pp", "ff")) + group("The octave, pp then ff", ["oct"], LOWM, "C1 and C2"))
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
