"""Round 11's listening page, from results11.json (its words in words11.py, their numbers read from the results).

    python3 web/docs/listening/lead-over-bed/piano11/page11.py     # index.html
"""
import html, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R = json.load(open(os.path.join(HERE, "results11.json")))
M = R["measures"]; V = R["variants"]
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
import words11
R["bass11_fit"] = json.load(open(os.path.join(HERE, "bass11.json")))   # the darker bass hammers' fit, bass11.py
W = words11.words(R)
IDX = {m: i for i, (m, _, _) in enumerate(V)}; LABEL = {m: l for m, l, _ in V}; WHAT = {m: w for m, _, w in V}
BEST = R["models"]["BEST"]

def card(c, cls, what=None, label=None):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(label or c["label"]), E(what if what is not None else c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def cls(m): return "ref" if m == "r11" else "wet" if m == BEST else "proto"
def cid(kind, m): return "%s-v%02d" % (kind, IDX[m])
def group(title, kind, models, what):
    cards = [card(R["clips"][cid(kind, m)], cls(m), what=what, label=LABEL[m]) for m in models if cid(kind, m) in R["clips"]]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards))
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
KIND = [("lows", "Low notes alone"), ("oct", "Octave pp, then ff"), ("lh", "Left hand, pedalled"), ("alone", "Phrase"), ("mono", "Phrase in mono"),
        ("top", "Top two octaves"), ("pedal", "Pedalled, with releases")]
def ab(m):
    cards = [card(R["clips"][cid(k, m)], cls(m), what=w, label=LABEL[m]) for k, w in KIND if cid(k, m) in R["clips"]]
    return '<h3>%s</h3><p class="soft">%s</p><div class="clips">%s</div>' % (E(LABEL[m]), E(WHAT[m]), "".join(cards))

KN = ("r11", "r11+kn=-3", "r11+kn=-6", "r11+kn=-9")
ks = M["knock_share"]
KEYN = {"36": "C2", "48": "C3", "57": "A3", "60": "C4", "64": "E4", "72": "C5", "84": "C6"}
knock = tab(["The knock against the whole note, first 40 ms, dB: pp (35) / mf (70) / ff (110)"] + list(KEYN.values()),
            [[E(LABEL[m])] + [" / ".join("%.0f" % ks[m]["%s-%d" % (k, v)] for v in (35, 70, 110)) for k in KEYN] for m in ks])
ds = M["dry_switch"]
dry = tab(["The direct path on against off, the phrase", "Largest change in a third of an octave to 5 kHz, dB (the research: under 0.2)", "Over all, to 10 kHz"],
          [[E(k), "%.2f" % v["to_5k"], "%.2f" % v["all"]] for k, v in ds.items()])
oc = M["open_minus_closed_aud"]
ocd = tab(["Open minus closed at the audience, a held chord, octave bands, dB"] + ["%s Hz" % k for k in oc], [["(the research: within 1.5 under 250 Hz, 3 or more down at 2-4 kHz)"] + ["%+.1f" % v for v in oc.values()]])
co = M["correlation"]; cp = M["correlation_phrase"]; FC = [250, 500, 1000, 2000, 4000]
gv = lambda v, f: v[str(f)] if str(f) in v else v[f]
coh = tab(["Correlation of left and right (DPA's measure), a held chord"] + ["%d Hz" % f for f in FC], [[E(k)] + ["%.2f" % gv(v, f) for f in FC] for k, v in co.items()]
          + [[E(k + ", the phrase")] + ["%.2f" % gv(v, f) for f in FC] for k, v in cp.items()]
          + [["DPA, a close pair 50 cm apart along a string (its frequency not given)", "0.40", "", "", "", ""]])
comb = tab(["The lid's own comb (against the same path with no lid)", "Ripple about the trend, a held chord, dB (the research: under 2)", "Each key's loudness moved, RMS dB", "Worst key"],
           [[E(k), "%.2f" % v["ripple_db"], "%.2f" % v["keys_rms_db"], "%.2f" % v["keys_worst_db"]] for k, v in M["comb"].items()])
ev = M["evenness"]; VEL = ("40", "64", "80", "95", "110")
even = tab(["Neighbouring keys' step, worst dB (median)"] + ["at %s" % v for v in VEL], [[E(LABEL[m])] + ["%.1f (%.2f)" % (ev[m][v]["max_db"], ev[m][v]["median_db"]) for v in VEL] for m in ev])
KB = {"21": "A0", "24": "C1", "28": "E1", "36": "C2", "43": "G2", "48": "C3"}
bass = tab(["Upper partials' fall against Bensa's; partials within 40 dB, to Hz; L1 - max"] + list(KB.values()),
           [[E(LABEL[m])] + ["%s; %d, %.0f; %.0f" % ("-" if d[k]["upper_fall"] is None else "%.1fx" % d[k]["upper_fall"], d[k]["partials_40db"], d[k]["highest_hz"], d[k]["l1_less_max_db"]) for k in KB]
            for m, d in M["bass"].items()])
bal = tab(["What sits behind the top notes (round 9's measure)", "Roughness, RMS dB", "Mean, dB"], [[E(LABEL[m]), "%.1f" % x["rough_rms_db"], "%+.1f" % x["mean_db"]] for m, x in M["balance"].items()])
st = M["stereo"]
stereo = tab(["", "Phrase: worst side band dB / corr. / mono loss dB", "Left hand", "Top passage"],
             [[E(LABEL[m])] + ["%.1f / %.2f / %.2f" % (x[c]["worst_side_db_250_5k"], x[c]["corr"], x[c]["mono_loss_db"]) for c in ("phrase", "lh", "top")] for m, x in st.items()])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage", "Pedalled"],
          [[E(LABEL[m])] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top", "pedal")] for m, c in M["clicks"].items()])
cost = M["cost"]
costs = tab(["Change", "Per cent of a core, over the base"], [[E(LABEL[m]), "%.1f" % (100 * x)] for m, x in cost.items() if m != "base_per_voice"])

B = R["bass11"]; BV = B["variants"]
def bcard(kind, i, what=None):
    c = R["clips"].get("%s-b%d" % (kind, i)) or B["clips"].get("%s-b%d" % (kind, i)); return card(c, "ref" if i == 0 else "proto", what=what) if c else ""
BKIND = [("lows", "Low notes alone"), ("oct", "Octave pp, then ff"), ("lh", "Left hand, pedalled"), ("alone", "Phrase"),
         ("midpp", "The middle, pp"), ("midmf", "The middle, mf"), ("midff", "The middle, ff")]
BASSB = "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join(bcard(k, i) for i in range(len(BV)))) for k, t in BKIND)
BK = {"21": "A0", "24": "C1", "28": "E1", "36": "C2"}
bm = B["bass"]; brows = [("old", "Round 10's base (the old felt)")] + [(m, l) for m, l, _ in BV]
btab = tab(["The bass's brightness, A0 to C2", "Above 1 kHz, first 300 ms, dB (the mean)"] + ["%s pp / ff: partials within 40 dB; centroid Hz" % BK[k] for k in BK],
           [[E(l), "%.1f" % bm[m]["brightness_db"]] + ["%d / %d; %.0f / %.0f" % (bm[m]["partials"]["%s-pp" % k], bm[m]["partials"]["%s-ff" % k],
             bm[m]["centroid"]["%s-pp" % k], bm[m]["centroid"]["%s-ff" % k]) for k in BK] for m, l in brows])
mu = B["muffle"]; mrows = [("1", "Round 10's 1 (the old felt, voiced)"), ("1b", "Round 10's 1b (the research hammer, two anchors)")] + [(m, l) for m, l, _ in BV]
mtab = tab(["The muffle check: A3 to E4, each key alone, first 300 ms", "pp (35): above 2 kHz dB; centroid Hz", "mf (70)", "ff (110)"],
           [[E(l)] + ["%.1f; %.0f" % (mu[m][t]["above_2k_db"], mu[m][t]["centroid_hz"]) for t in ("pp", "mf", "ff")] for m, l in mrows])
bev = B["evenness"]
btev = tab(["Neighbouring keys' step, worst dB (median)"] + ["at %s" % v for v in VEL], [[E(l)] + ["%.1f (%.2f)" % (bev[m][v]["max_db"], bev[m][v]["median_db"]) for v in VEL] for m, l, _ in BV])
T = R["thump11"]
def tcard(cid, cls_="proto"): c = T["clips"].get(cid); return card(c, cls_) if c else ""
THL = T["levels_labels"]
TD = json.load(open(os.path.join(HERE, "thump11d.json")))   # the owner's second answers, study11d.py
def dcard(cid, cls_="proto"): c = TD["clips"].get(cid); return card(c, cls_) if c else ""
THCLIPS = "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join([tcard("th%d-%s" % (i, k), "ref" if i == 0 else "proto") for i in range(len(THL) - 1)] + [dcard("td20-" + k)] + [tcard("th%d-%s" % (len(THL) - 1, k))]))
                  for k, t in (("mid", "The middle, A3 to E4 and back, mf: the thump as now, halved, at Askenfelt's level, -20 dB, gone"), ("ph", "The phrase, the same five")))
KYL = T.get("key_labels", [])
KEYCLIPS = "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join(tcard("kn%d-%s" % (i, k), "ref" if i == 0 else "proto") for i in range(len(KYL))))
                   for k, t in (("mid", "The middle, mf: the knock at -15 dB, then placed by key, then the key and damper noise, then that 6 dB louder"), ("ph", "The phrase, the same four"))) if KYL else RENDERING
trow = lambda lab, x: [E(lab), "%.1f" % x["onset_db"], "%.1f" % x["held_db"], "%.1f" % x["release_db"], "%.1f" % x["onset_abs_db"]]
THHEAD = ["The middle run, notes held 0.2 s", "Under 150 Hz, first 100 ms after a strike, against all of it, dB", "The next 100 ms (held)",
          "First 100 ms after a release, against the strike's 100 ms", "After a strike, level (dB, relative)"]
thparts = tab(THHEAD, [trow(l, T["parts"][m]) for m, l in T["parts_labels"]])
thlev = tab(THHEAD, [trow(l, T["levels"][m]) for m, l in THL[:-1]] + [trow("-20 dB", TD["thump_20"])] + [trow(THL[-1][1], T["levels"][THL[-1][0]])])
AK = T["askenfelt"]; AKK = {"48": "C3", "57": "A3", "60": "C4", "64": "E4"}
thask = tab(["The partials' peak over the knock's, first 100 ms, dB (Askenfelt: about 40); pp / mf / ff"] + list(AKK.values()),
            [[E({"r11": "As now", "r11+kn=-9": "-9 dB (round 11's lowest)", "r11+kn=-15": "-15 dB"}[m])] + [" / ".join("%.0f" % AK[m]["%s-%d" % (k, v)]["db"] for v in (35, 70, 110)) for k in AKK] for m in AK]
            + [["-20 dB (your choice to try: below Askenfelt's bridge figure)"] + [" / ".join("%.0f" % TD["askenfelt_20"]["%s-%d" % (k, v)]["db"] for v in (35, 70, 110)) for k in AKK]])
TKL = TD["key_labels"]
TKCLIPS = "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join(dcard("tk%d-%s" % (i, k), "ref" if i == 0 else "proto") for i in range(len(TKL))))
                  for k, t in (("mid", "The middle, mf, the thump at -20 dB: key noise off, as now, 6 dB louder, 12 dB louder"), ("ph", "The phrase, the same four")))
tktab = tab(["The key and damper noise, the thump at -20 dB", "What it adds in a note's first 100 ms, against the note, dB (the middle run)", "Clicks, the middle run: every / fast and broadband", "The phrase"],
            [[E(l), "-" if TD["key"][m]["onset_db"] is None else "%.1f" % TD["key"][m]["onset_db"],
              "%d / %d" % (TD["key"][m]["clicks_mid"]["every"], TD["key"][m]["clicks_mid"]["fast_broadband"]),
              "%d / %d" % (TD["key"][m]["clicks_phrase"]["every"], TD["key"][m]["clicks_phrase"]["fast_broadband"])] for m, l in TKL])
LR = json.load(open(os.path.join(HERE, "lidrec11.json")))   # lidrec11.py: numbers measured from recordings, no recording kept
def lr_bright():
    rows = []
    for lid in ("open", "closed", "removed"):
        rows.append(["BiVib, lid %s (Yamaha grand, KEMAR at the bench, a room)" % lid] + ["%.1f / %.1f" % (LR["bright"]["%s %s 45_55" % (lid, k)][0], LR["bright"]["%s %s 100_110" % (lid, k)][0]) for k in ("C3", "C4", "C5")])
    rows.append(["Plath and Bader (concert grand, a dummy head at the player, anechoic; one firm strike, two takes)"] +
                ["- / %.1f" % np.mean([LR["plath"]["%s %d" % (k, t)]["bright"][0] for t in (0, 1)]) for k in ("C3", "C4", "C5")])
    for lab, v in LR["model"].items(): rows.append(["The model: " + lab] + ["%.1f / %.1f" % (v["%s 45_55" % k][0], v["%s 100_110" % k][0]) for k in ("C3", "C4", "C5")])
    return tab(["Share above 2 kHz in a note's first 300 ms, dB: velocity 45 / 100", "C3", "C4", "C5"], rows)
TH3 = LR["thirds_hz"]; IDX3 = [i for i, f in enumerate(TH3) if round(f) in (125, 250, 500, 1000, 2000, 4000, 7937, 8000)]
def lr_lid():
    rows = []
    for key in ("C2", "C4", "C6"):
        for vel in ("45_55", "100_110"):
            o = LR["early"]["open %s %s" % (key, vel)]
            for lid in ("closed", "removed"):
                c = LR["early"]["%s %s %s" % (lid, key, vel)]
                rows.append(["%s minus open, %s, velocity %s" % (lid.capitalize(), key, vel.split("_")[0])] + ["%+.1f" % (c[i] - o[i]) for i in IDX3])
    return tab(["BiVib at the bench, first 300 ms, third octaves, dB"] + ["%d Hz" % round(TH3[i]) for i in IDX3], rows)
def lr_edt():
    rows = []
    for key in ("C2", "C4", "C6"):
        for vel in ("45_55", "100_110"):
            rows.append(["%s, velocity %s" % (key, vel.split("_")[0])] + ["%s" % ("-" if LR["edt"]["%s %s %s" % (lid, key, vel)]["all"] is None else "%.1f" % LR["edt"]["%s %s %s" % (lid, key, vel)]["all"]) for lid in ("open", "closed", "removed")])
    return tab(["Early decay time at the bench (Schroeder, 0 to -10 dB, times six), s", "Open", "Closed", "Removed"], rows)
LRB, LRL, LRE = lr_bright(), lr_lid(), lr_edt()
RENDERING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and will be on this page in the next update.</p>'
if T.get("ladder"):
    LAD = T["ladder"]
    def lcard(kind, nm, label, cls_): c = T["clips"].get("la-%s-%s" % (nm, kind)); return card(c, cls_, label=label) if c else ""
    UP = [r for r in LAD if not r[0].startswith("x")]; DOWN = [r for r in LAD if r[0].startswith("x")]
    LADDER = "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join(lcard(k, nm, lab, "ref" if nm == "n0" else "wet" if nm == "n6" else "proto") for nm, _, lab in UP))
                     for k, t in (("ph", "Up the ladder: the phrase"), ("mid", "Up the ladder: the middle, mf")))
    LADDER += "".join('<h3>%s</h3><div class="clips">%s</div>' % (E(t), "".join([lcard(k, "n6", "The best", "wet")] + [lcard(k, nm, lab, "proto") for nm, _, lab in DOWN]))
                      for k, t in (("ph", "The best with one change taken out: the phrase"), ("mid", "... the middle, mf")))
    TM = T["muffle"]; TE = T["evenness"]
    ltab = tab(["Each rung", "Middle above 2 kHz, dB, pp / mf / ff", "Middle centroid, Hz, pp / mf / ff", "Neighbouring keys' worst step, dB, at 40 / 64 / 110"],
               [[E(lab), " / ".join("%.1f" % TM[full][t]["above_2k_db"] for t in ("pp", "mf", "ff")), " / ".join("%.0f" % TM[full][t]["centroid_hz"] for t in ("pp", "mf", "ff")),
                 " / ".join("%.1f" % TE[full][v]["max_db"] for v in ("40", "64", "110"))] for nm, full, lab in LAD])
else:
    LADDER = RENDERING; ltab = ""
if 0 < len(T.get("ladder", [])) < 13: LADDER = RENDERING + LADDER   # the rungs done so far, more to come
MIDS = "".join(group("The middle, A3 to E4 and back, " + d, "mid" + d, KN, "Chromatic, 0.45 s a note") for d in ("pp", "mf", "ff")) + group("The phrase", "alone", KN, "")
POINTS = group("The phrase at each listening point", "alone", ["r11", "r11+mic=close+vt=mclose", "r11+mic=player+vt=mplayer", "r11+mic=aud+vt=maud"], "")
POINTSM = group("... and their mono folds", "mono", ["r11", "r11+mic=close+vt=mclose", "r11+mic=player+vt=mplayer", "r11+mic=aud+vt=maud"], "")
LIDS = group("The phrase, lid open, half and closed", "alone", ["r11", "r11+lid=open", "r11+lid=half", "r11+lid=closed"], "") + \
       group("The top passage", "top", ["r11", "r11+lid=open", "r11+lid=half", "r11+lid=closed"], "")
K5 = group("Pedalled, with releases", "pedal", ["r11", "r11+kn=-6+kp", "r11+kn=-6+kp+noise", BEST], "A chord under the pedal, released; short notes; another chord")

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round eleven</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 11: the knock, and how the sound reaches you</h1>
<p class="soft">The listening page for "Round 11 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built. The owner's
research is <code>research-radiation.md</code> beside this page. The base is round 10's 6R at rank 24 (the owner heard no difference at 32): the research
hammer, the bass's bridge share, voiced across touch. The bass search is closed; round 10's open candidates for its narrow C2 to C3 are a note there.</p>
%(intro)s
<h2>The update: the thump, the bass, and a ladder</h2>
%(wup)s

<h2>0a. The thump</h2>
%(wth)s
%(thparts)s
%(thask)s
%(thclips)s
%(thlev)s

<h2>0a2. The key and damper noise, heard</h2>
%(wkey)s
%(keyclips)s
<h3>... and once more, at the thump you chose to try</h3>
%(wkey2)s
%(tkclips)s
%(tktab)s

<h2>0b. The bass's brightness</h2>
%(w0b)s
%(btab)s
%(bassb)s
%(btev)s

<h2>0c. Muffled or pure: what 1b changed</h2>
%(wmu)s
%(mtab)s

<h2>The ladder, base to the best</h2>
%(wlad)s
%(ladder)s
%(ltab)s


<h2>0. The knock's level</h2>
%(w0)s
%(mids)s
%(knock)s

<h2>1. The direct path, demoted</h2>
%(w1)s
%(dry)s

<h2>2. The board's radiation</h2>
%(w2)s

<h2>3. Three listening points</h2>
%(w3)s
%(points)s
%(pointsm)s
%(coh)s

<h2>4. The lid and the underside</h2>
%(w4)s
%(lids)s
%(ocd)s
%(comb)s

<h2>5. The knock placed by key, and the key noise</h2>
%(w5)s
%(k5)s

<h2>6. The best, and each against the base</h2>
<p><b>The best</b> is 1, 2, the player, the lid open, and the knock at -6 dB placed by key with the key noise on, voiced with all of it. Its keys sit
within %(bev80).1f dB of each other at 80 (%(bev64).1f at 64, between the voicing's touches). <b>Its top passage is wide</b>: correlation %(btc).2f, %(btm).1f dB
lost in mono, against the base's %(rtc).2f and %(rtm).2f. With the direct path demoted and the board's highs raised, the treble at the player is the board's
own two-ear field, and 18 cm apart two ears hear 2 to 5 kHz differently; the base's direct path, the same in both channels, had hidden it. Physical,
but short of the mono fold "near what it is now"; the audience point would narrow it.</p>
<p>Each change on the usual notes where it touches them: the phrase and its mono fold for all, and the low notes, octaves, left hand, top passage
and the pedalled passage for the base, 1, 2, 5 and the best. Matched for loudness (low notes and octaves at -29 LUFS, the rest at -23, each lower if
it would peak over -1 dBFS).</p>
%(ab)s

<h2>Measured from recordings, for round 12</h2>
%(wrec)s
%(lrb)s
%(lrl)s
%(lre)s

<h2>7. Measured</h2>
<h3>Evenness</h3>%(even)s
<h3>What sits behind the top notes</h3>%(bal)s
<h3>The bass</h3>%(bass)s
<h3>Stereo</h3>%(stereo)s
<h3>Clicks</h3>%(clk)s%(wclk)s
<h3>Costs</h3><p>A voice: %(v).2f per cent of a core on this machine. Over the base, shared, as timed:</p>%(costs)s

<h2>8. Questions for you</h2>
<div class="box decide-box"><ol>
<li class="soft">Answered: the thump at -20 dB ("sounds better"), the knock's level from now on, below Askenfelt's bridge figure by your ear's
choice; the key and damper noise ("I can't hear the key noise"), out of the default, a switch for later; the bass a third darker ("definitely the best one by far"), now the base, and it "doesn't feel synthesized anymore"; the player as the listening point,
the choice to come in the editor; the lid waits for its research (<code>research-lid.md</code>), kept for round 12.</li>
</ol></div>
</main></body></html>
"""
fill = dict(W)
fill.update(bev80=ev[BEST]["80"]["max_db"], bev64=ev[BEST]["64"]["max_db"], btc=st[BEST]["top"]["corr"], btm=st[BEST]["top"]["mono_loss_db"],
            rtc=st["r11"]["top"]["corr"], rtm=st["r11"]["top"]["mono_loss_db"])
fill.update(lrb=LRB, lrl=LRL, lre=LRE)
fill.update(keyclips=KEYCLIPS, tkclips=TKCLIPS, tktab=tktab)
fill.update(thparts=thparts, thlev=thlev, thask=thask, thclips=THCLIPS, ladder=LADDER, ltab=ltab)
fill.update(btab=btab, bassb=BASSB, mtab=mtab, btev=btev)
fill.update(css=CSS, mids=MIDS, knock=knock, dry=dry, points=POINTS, pointsm=POINTSM, coh=coh, lids=LIDS, ocd=ocd, comb=comb, k5=K5,
            ab="".join(ab(m) for m, _, _ in V), even=even, bal=bal, bass=bass, stereo=stereo, clk=clk, costs=costs, v=100 * cost["base_per_voice"])
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
