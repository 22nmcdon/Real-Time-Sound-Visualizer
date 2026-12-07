"""Round 8's listening page, from results8.json.

    python3 web/docs/listening/lead-over-bed/piano8/page8.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zones as Z
VARIANTS = [("r8", "1. Base"), ("r8+regions", "2. Base + board regions"), ("r8+regions+balanced", "3. Base + board regions, balanced")]
WHAT = {
    "r8": "Round 7's best: i, d, phantom partials, duplex, lid, rim and floor, touch's full range, the taper and the same strings struck again.",
    "r8+regions": "Round 7's regions exactly: six drive points, each key between its two nearest, each mode's weight at a point anywhere from nought to 1.41.",
    "r8+regions+balanced": "The same six points, each mode only its sign there (+1 or -1) and under 300 Hz the base's drive, each key its nearest point whole.",
}
R = json.load(open(os.path.join(HERE, "results8.json")))
SEEDS = json.load(open(os.path.join(HERE, "seeds8.json")))
BH = json.load(open(os.path.join(HERE, "behind8.json")))
M = R["measures"]
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
LABEL = dict(VARIANTS); LABEL["r7"] = "Round 7's base"
KN = {"21": "A0", "24": "C1", "28": "E1", "36": "C2", "43": "G2", "48": "C3"}

def card(c, cls, extra=""):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS%s</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"], extra))
def cls(m): return "ref" if m == "r8" else "proto"
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
KIND = [("lows", "Low notes alone"), ("oct", "Octave pp, then ff"), ("lh", "Left hand, pedalled"), ("alone", "Phrase"), ("mono", "Phrase in mono"), ("top", "Top two octaves")]
def ab(m):
    s = m.replace("+", "-")
    cards = []
    for k, what in KIND:
        c = dict(R["clips"][k + "-" + s]); c["what"] = what; c["label"] = LABEL[m]
        cards.append(card(c, cls(m)))
    return '<h3>%s</h3><p class="soft">%s</p><div class="clips">%s</div>' % (E(LABEL[m]), E(WHAT[m]), "".join(cards))

# ---- the taper ----
def taper_pair(key):
    t = R["taper"][key]
    head = "%s, %s" % (t["key"], Z_TOUCH[t["vel"]]) if t["key"] != "passage" else "The top two octaves: arpeggio, a run down from A7, a chord struck hard"
    return ('<div class="pair"><div class="name">%s</div><div class="clips">%s%s</div><p class="numbers">Without the taper: the whole note %+.1f dB, '
            'its first 40 ms %+.1f dB.</p></div>' % (E(head), card(t["with"], "ref"), card(t["without"], "proto"), t["whole_db"], t["attack_db"]))
Z_TOUCH = {64: "moderate (64, 1.3 m/s)", 115: "hard (115, 5.1 m/s)"}
OCT = {"C5": 1, "C6": 2, "C7": 3, "C8": 4}
taper_rows = []
for kn in ("C5", "C6", "C7", "C8"):
    taper_rows.append("<h3>%s - the knock %.1f dB down with the taper</h3>%s" % (kn, 2.5 * OCT[kn], "".join(taper_pair("%s-%d" % (kn, v)) for v in (64, 115))))
taper_rows.append("<h3>A right-hand passage, C6 to C8</h3>" + taper_pair("passage"))

# ---- the diagram ----
COL = ["var(--slate)", "var(--sage)", "var(--gold)", "var(--rust)", "var(--charcoal)", "var(--text-soft)"]
def bez(p0, c, p1, t): return tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * c[i] + t * t * p1[i] for i in (0, 1))
LB = ((150, 78), (250, 285), (612, 330))          # the long bridge: G2 at the back, C8 at the front right
BB = ((58, 300), (58, 190), (100, 118))           # the bass bridge, behind it, A0 to F#2
PTS = [bez(*BB, 0.2), bez(*BB, 0.8)] + [bez(*LB, u) for u in (0.1, 0.37, 0.63, 0.9)]
BOARD = "M40 380 L40 52 C40 26 66 20 118 22 C250 30 330 118 420 206 C500 284 590 300 640 306 L640 380 Z"
def svg_board():
    s = ['<svg viewBox="0 0 680 560" role="img" aria-label="A grand piano\'s soundboard from above, with its two bridges and six drive points" '
         'style="width:100%;max-width:680px;display:block;margin:10px 0">']
    s.append('<defs><clipPath id="board"><path d="%s"/></clipPath></defs>' % BOARD)
    s.append('<path d="%s" fill="var(--paper)" stroke="var(--text-soft)" stroke-width="1.5"/>' % BOARD)
    s.append('<rect x="40" y="388" width="600" height="20" rx="3" fill="none" stroke="var(--text-soft)"/><text x="340" y="402" text-anchor="middle" font-size="12" fill="var(--text-soft)">the keyboard (A0 on the left, C8 on the right)</text>')
    # one mode's nodal line, between points 3 and 4
    s.append('<g clip-path="url(#board)"><path d="M120 225 C200 190 250 175 340 20" fill="none" stroke="var(--text-soft)" stroke-dasharray="5 4"/>'
             '<path d="M320 390 C380 300 450 260 640 250" fill="none" stroke="var(--text-soft)" stroke-dasharray="5 4"/></g>')
    for x, y, t in ((205, 120, "+"), (345, 165, "−"), (520, 330, "+")):
        s.append('<text x="%d" y="%d" font-size="22" fill="var(--text-soft)" text-anchor="middle">%s</text>' % (x, y, t))
    s.append('<text x="440" y="60" font-size="12" fill="var(--text-soft)">dashed: one of the board\'s 256 modes,</text>'
             '<text x="440" y="76" font-size="12" fill="var(--text-soft)">where it stands still; the + and −</text>'
             '<text x="440" y="92" font-size="12" fill="var(--text-soft)">areas move opposite ways</text>')
    for (p0, c, p1), name in ((LB, "long bridge"), (BB, "bass bridge")):
        s.append('<path d="M%.0f %.0f Q%.0f %.0f %.0f %.0f" fill="none" stroke="var(--charcoal)" stroke-width="5" stroke-linecap="round"/>' % (p0 + c + p1))
    s.append('<text x="190" y="320" font-size="13" fill="var(--charcoal)">long bridge: G2 → C8</text>')
    s.append('<text x="40" y="168" font-size="13" fill="var(--charcoal)" transform="rotate(-80 40 168)" text-anchor="middle">bass bridge</text>')
    for i, (x, y) in enumerate(PTS):
        s.append('<circle cx="%.0f" cy="%.0f" r="11" fill="%s" stroke="var(--paper)" stroke-width="2"/><text x="%.0f" y="%.0f" font-size="12" font-weight="700" '
                 'fill="var(--paper)" text-anchor="middle">%d</text>' % (x, y, COL[i], x, y + 4, i + 1))
    # the two keyboards: which point each key drives
    def strip(y, runs, title):
        out = ['<text x="40" y="%d" font-size="13" fill="var(--charcoal)" font-weight="600">%s</text>' % (y - 8, E(title))]
        w = 600 / 88
        for a, b, v in runs:
            x0, x1 = 40 + (a - 21) * w, 40 + (b - 20) * w
            if "-" in v:
                p, q = (int(t) for t in v.split("-")); gid = "g%d%d%d" % (y, p, q)
                out.append('<defs><linearGradient id="%s"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
                           % (gid, COL[p - 1], COL[q - 1]))
                fill = "url(#%s)" % gid
            else: fill = COL[int(v) - 1]
            out.append('<rect x="%.1f" y="%d" width="%.1f" height="18" fill="%s"/>' % (x0, y, x1 - x0, fill))
            if "-" not in v: out.append('<text x="%.1f" y="%d" font-size="11" font-weight="700" fill="var(--paper)" text-anchor="middle">%s</text>' % ((x0 + x1) / 2, y + 13, v))
            out.append('<text x="%.1f" y="%d" font-size="10" fill="var(--text-soft)">%s</text>' % (x0 + 1, y + 31, Z.name(a)))
        return "".join(out)
    s.append(strip(450, Z.interpolated(), "2. Regions (round 7's): between two points, a blend of both"))
    s.append(strip(520, Z.nearest(), "3. Balanced: the nearest point, whole"))
    s.append("</svg>")
    return "".join(s)

def seed_words():
    out = []
    for s, d in SEEDS.items():
        far = max(d.items(), key=lambda kv: abs(kv[1]))
        out.append("draw %s, C3 %+.0f dB and furthest %s %+.0f" % (hex(int(s)), d["48"], Z.name(int(far[0])), far[1]))
    return "; ".join(out[1:]) + " (round 7's own draw: C3 %+.0f)" % SEEDS[list(SEEDS)[0]]["48"]

PAIRNAME = {"regions": "Regions", "balanced": "Regions, balanced", "dense2": "Regions, board twice as dense", "dense4": "Regions, board four times as dense"}
def behind_clips():
    out = []
    for what, title in (("top", "The top passage"), ("C6", "C6 alone, at 80"), ("C7", "C7 alone, at 80")):
        cards = [card(BH["clips"]["behind-%s-regions" % what]["ref"], "ref")]
        for name in ("regions", "balanced", "dense4"):
            c = dict(BH["clips"]["behind-%s-%s" % (what, name)]); c["what"] = PAIRNAME[name] + " minus its base"
            cards.append(card(c, "proto"))
        out.append('<h3>%s</h3><div class="clips">%s</div>' % (title, "".join(cards)))
    return "".join(out)
def behind_table():
    rows = []
    for name in ("regions", "balanced"):
        for nt, m in BH["pairs"][name].items():
            big = sorted(m["partials"], key=lambda q: -abs(q["change_db"]))[:2]
            rows.append([E("%s, %s" % (PAIRNAME[name], nt)), "%+.1f" % m["diff_vs_note_db"], "%.1f" % m["diff_on_partials_share_db"],
                         "%+.1f" % m["off_partials_change_db"], "%.2f / %.2f" % (m["t60_diff"] or 0, m["t60_note"] or 0),
                         ", ".join("partial %d (%.0f Hz) %+.0f dB" % (q["n"], q["hz"], q["change_db"]) for q in big)])
    return tab(["Note, held 2 s at 80", "The difference against the note, dB", "Of the difference, on the note's partials, dB",
                "Off the partials, regions against base, dB", "T60, difference / note, s", "The partials changed most, 1-2 s"], rows)
def swing_table():
    return tab(["Every third key C5 to C8, the partials within 40 dB of the strongest, 1-2 s, against its own base", "RMS change, dB", "Furthest", "Over 6 dB"],
               [[E(PAIRNAME[n]), "%.1f" % v["rms_db"], "%+.1f" % v["worst_db"], "%.0f per cent" % (100 * v["over_6db"])] for n, v in BH["swing"].items()])

def zone_words(runs):
    out = []
    for a, b, v in runs:
        rng = Z.name(a) if a == b else "%s to %s" % (Z.name(a), Z.name(b))
        out.append("%s: %s" % (rng, ("point %s" % v) if "-" not in v else "blended from point %s to point %s" % tuple(v.split("-"))))
    return "; ".join(out)

# ---- the bass table ----
bass_rows = []
for m in ("r7", "r8", "r8+regions", "r8+regions+balanced"):
    d = M["bass"][m]
    bass_rows.append([E(LABEL[m])] + ["%s (%d); %.1e; %d; %.0f" % ("-" if d[k]["upper_fall"] is None else "%.1fx" % d[k]["upper_fall"], d[k]["upper_stood"], d[k]["B"],
                                                                 d[k]["partials_within_40db"], d[k]["l1_less_max_db"]) for k in KN])
bass = tab(["Upper partials' fall against Bensa's (how many of 8-12 stood); B; partials within 40 dB; L1 - max(L2..L10), dB"] + list(KN.values()), bass_rows)
r7 = M["bass"]["r7"]; b8 = M["bass"]["r8"]

def even_stats(m):
    ev = M["evenness"][m]
    lu = [r["lufs_db"] for r in ev]; l1 = [r["l1_db"] for r in ev if "l1_db" in r]
    worst = max(ev, key=lambda r: abs(r.get("l1_db", 0)))
    return [E(LABEL[m]), "%.1f to %+.1f" % (min(lu), max(lu)), "%.1f" % (sum(x * x for x in lu) / len(lu)) ** 0.5,
            "%.0f to %+.0f" % (min(l1), max(l1)), "%.1f" % (sum(x * x for x in l1) / len(l1)) ** 0.5, "%s %+.0f" % (Z.name(worst["key"]), worst["l1_db"])]
even = tab(["Every other key, A0 to B7, alone at 80, against the base", "Loudness, dB", "RMS", "L1 - max, under C5, dB", "RMS", "Furthest"],
           [even_stats(m) for m in ("r8+regions", "r8+regions+balanced")])
st = M["stereo"]
stereo = tab(["", "Phrase: worst side band, dB / corr. / mono loss", "Left hand", "Top passage"],
             [[E(LABEL[m])] + ["%.1f / %.2f / %.2f" % (v[c]["worst_side_db_250_5k"], v[c]["corr"], v[c]["mono_loss_db"]) for c in ("phrase", "lh", "top")] for m, v in st.items()])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Low notes", "Top passage"],
          [[E(LABEL.get(m, "Base without the taper"))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "lows", "top")] for m, c in M["clicks"].items()])
cost = M["cost"]
costs = tab(["Change", "Per cent of a core, over the base"], [[E(LABEL[m]), "%.1f" % (100 * v)] for m, v in cost.items() if m != "base_per_voice"])

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round eight</title><style>%(css)s
.pair { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; margin: 10px 0; }
.pair .name { font-weight: 600; color: var(--charcoal); }
</style></head><body><main>
<h1>A piano, round 8: the regions balanced, the taper heard</h1>
<p class="soft">The listening page for "Round 8 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built. The base is
round 7's best - i, d, phantom partials, duplex, lid, rim and floor, touch's full range, with the knock's taper and the same strings struck again - unchanged.
No hammer work: the bass hammer is round 9's.</p>

<h2>1. G2's "overshoot" was the measure's</h2>
<div class="box numbers-box">
<p>Round 7 read <i>the tenth partial's fall against Bensa's</i> from partial 10 whatever its level, by a line through its band's envelope from 0.5 to 2.5 s.
That went wrong three ways at once at G2, and none of them is d's:</p>
<ol>
<li><b>G2's tenth partial is not there.</b> The hammer strikes G2 near a tenth of its length, so partial 10 starts 100 dB under partial 2 (85 dB under
in round 7's best, at the bottom of the strike's notch). Its band held the floor and its neighbours' leakage, which barely fall: 0.1 times Bensa's.</li>
<li><b>The band ranged in time.</b> A brick-wall band in frequency left the envelope a floor some 40 dB under its start, so any partial falling faster
than about 20 dB a second read slow (a twelfth partial at under 0.6 of its fall, on a test tone). The band is now a Gaussian.</li>
<li><b>The upper partials beat.</b> At G2 and C3 they dip to a null near 1 s and come back (three strings and the board's modes near them), so a
line from 0.5 to 2.5 s runs through the beat and reads anything from 1.4 times Bensa's to a rise.</li>
</ol>
<p>So the fall is now the median, over partials 8 to 12, of those within 50 dB of the strongest, over the first stage (0.1 to 0.8 s) - each step seen to
fail first on a known-wrong input (<code>bass8.py</code>'s nulls). Read so, d does not overshoot: G2's upper partials fall %(g2r7).1f times Bensa's in
round 7's base and %(g2r8).1f in the best, in line with C2 (%(c2r7).1f to %(c2r8).1f) - too fast still, not too slow. d's own arithmetic at G2 asks the
loss filter for 1.11 times the fundamental's loss at partial 8, Bensa's own ratio there. <b>d is unchanged</b>; the base is round 7's best to the bit.</p>
</div>

<h2>2. The taper, where it acts</h2>
<p>The base's knock - the hammer's blow through the board and the frame - is at its first level up to middle C and falls 2.5 dB an octave above it: 2.5 dB
down at C5, 5 at C6, 7.5 at C7 and 10 at C8. Round 7's clips were all at or under C4, where the taper does nothing. Here each note is alone, with
and without the taper, under one gain for both (set by the base), so what differs is only the taper. The numbers under each pair are the untapered
note against the base: the whole note's loudness and its first 40 ms, where the knock is.</p>
%(taper)s

<h2>3. What the board regions do</h2>
%(svg)s
<div class="box">
<p><b>Not three or six places sounding.</b> There is one board, and in this model it is 256 resonances - modes - each a pattern of the whole board
moving at once, with lines where it stands still (dashed above, for one mode) and areas either side moving opposite ways (+ and &minus;). Every
mode reaches the listener the same way whichever key drives it. What a drive point changes is <b>how hard and which way each key pushes each mode</b>:
a string crossing its bridge on a crest of a mode drives it fully, one near its nodal line barely, and one across the line drives it the other way.</p>
<p>In the base every string crosses the board at one spot, so every key wakes every mode alike and the board colours every note the same way. With
regions there are six spots: two along the bass bridge, four along the long bridge (numbered above). So two keys far apart wake the same
resonances in different proportions and signs: each region of the keyboard is coloured a little differently by the same board, and in a chord
keys at different places push some modes together and others against each other. That is what lowered the side in round 7 and what the
owner may hear as width or as unevenness.</p>
<p><b>Between points.</b> Round 7's regions blend (interpolate): %(interp)s. A blended key's push on each mode is the mix of its two points'. Where the
two have the mode with the same sign, the mix changes smoothly key by key; where they have opposite signs, the mix passes through nought
somewhere between them, and the key there misses that mode - as a real string would on that mode's nodal line. And each point's weights run from
nought to 1.41 at random. Where modes are dense (the treble) that averages out over a third of an octave; where they are sparse (the bass) a key's
low band hangs on two or three modes, which is how C3, driving point 3 alone, found the modes near its fundamental at full size and its fundamental
stood 15 dB over its strongest partial.</p>
<p><b>C3's bump is the phase draw's accident, not the regions' design.</b> G2 to C#3 all sit at the start of the long bridge, before point 3,
so all of them drive point 3 alone. Under 300 Hz a note's fundamental lands on one or two of the board's modes, and their weights at point 3 come
from one random phase draw: anywhere from nought to 1.41 each. The weights hold unit power only over all 256 modes, not per key or per band. So
point 3 happened to give the modes near C3's 131 Hz large weights and those near G2's 98 Hz small ones. Drawn again with other seeds
(<code>seeds8.py</code>), round 7's regions put the bump elsewhere: %(seeds)s. A real board's mobility at the bridge does vary from key to key, and
that is what regions are for; but where the variation lands here is the dice's, not the board's, and one draw put 15 dB on a single key.</p>
<p><b>Balanced</b> does three things. Each mode keeps only its sign at each point (+1 or &minus;1), so every key drives every mode at the base's
strength. Under 300 Hz every point drives as the base's one point does: signs alone still swung a bass key's fundamental against its partials by
up to 17 dB, because there a few modes overlap and their signs decide whether they add or cancel between their peaks (and the board's lowest modes
are its longest waves, the least changed from one point to the next). And a key takes its nearest point whole, since a blend of two opposite
signs is a node again: %(near)s. (Normalising each point's weights per band, the other way to even a key's low band, comes to nearly
the same as signs alone under 300 Hz, where a band holds one or two modes: and signs alone still swung there, as above.) So the bass is as even as the base, and the regions act where the board's modes are dense enough to average; but
keys come in six zones that share the board exactly, and the colour changes at a zone's edge in one step rather than key by key. Blended is the
more varied and the more like a real board; nearest is the more even. Both cost about the same.</p>
</div>

<h2>4. The three against each other</h2>
<p>The low notes alone (A0, C1, E1, C2, G2, C3 at 80), a bass octave pp then ff (C1 and C2 at 25, then 115), the left-hand pattern pedalled (C, A minor,
F, G), the phrase with its mono fold, and the top passage of section 2. Matched for loudness (the low notes and octaves at -29 LUFS, the rest at -23,
each lower if it would peak over -1 dBFS).</p>
%(ab)s

<h2>5. Measured</h2>
<h3>The bass</h3>%(bass)s
<p>L1 - max is the fundamental against its strongest partial (Fletcher: about -23 at A0, -26 at G1, level at G2). Round 7's regions put C3's at
%(c3reg)+.0f; balanced, %(c3bal)+.0f (the base %(c3base)+.0f).</p>
<h3>Every key's balance</h3><p>Each key's difference from the base, every other key from A0: how evenly each way of driving the board treats the keyboard.</p>%(even)s
<h3>Stereo</h3>%(stereo)s
<h3>Clicks</h3>%(clk)s<p>The top passage's twelve are six moments in two channels, each a millisecond after a note's strike (0.75, 1.625, 1.875,
2.125, 2.625 and 3.625 s): the treble's own attacks. None survives the core's rule for a click that is not a note's, in any of the four, the taper's
twin included.</p>
<h3>Costs</h3><p>A voice: %(v).2f per cent of a core on this machine. Over the base, shared, as timed (the timer's noise here is about 1.5 per cent):</p>%(costs)s

<h2>6. What sits behind the top notes</h2>
<p>The owner heard regions as a big improvement, but with "almost like some sort of ambient resonance that sits in behind the sound", most in the
higher notes. Here is what regions change there. Each <i>what regions add</i> clip is the regions' render minus the base's, the same notes from the same program,
subtracted sample for sample under the gain the base's clip gets (beside it). Base minus base is silent, to the sample; regions minus base is not
(<code>behind8.py</code>'s nulls).</p>
%(bclips)s
<div class="box numbers-box">
<p><b>What the difference is: the treble's sustained fundamentals, louder or softer.</b></p>
<ul>
<li><b>It is the note's own partials, not anything added.</b> Nearly all of the difference lies on the note's partials (third column, within
a dB of all of it from C5 to C7). Off them, regions leave the sound as it was or quieter (fourth column). It is not the board ringing on its own: its
modes there die in about 60 ms.</li>
<li><b>Above C5 a held note is its fundamental after the first second</b>, the second partial 30 dB under it and the rest far under. So what
regions change, heard, is how loud each treble note's sustained fundamental is against its strike: C5's down 8 dB (12 balanced), C6's up 9 (7
balanced), C7's down 5 (6 balanced).</li>
<li><b>The whole note's fundamental moves, against an unchanged knock.</b> (Corrected in round 9: this said first that the strike was
unchanged and only the sustain lifted. Measured, at C6 regions lift the fundamental 9.8 dB in the first 100 ms and 9.2 held; what stays is the
rest of the strike, the knock and the upper partials, within 2 dB.) So where a zone lifts a treble note's fundamental, the note is a purer, louder
tone over the same knock, held as long as the note is; where it drops it, the knock stands out of a thinner note. At C6 the difference has a T60
of 2.0 s against the note's 1.0, because it is the fundamental, the note's longest-lived part. Each zone does this to its own notes, so in a
passage some notes carry a tone over their strike and others lose it.</li>
</ul>
</div>
%(btable)s
<p><b>The suspicion: sparse board modes.</b> Above 300 Hz the board's modes are about 52 Hz apart, and at 500 Hz to 1 kHz their bandwidth is
15 to 35 Hz: a modal overlap under one, separate resonances. Made two and four times as dense at the same power (a question only,
<code>piano8.h</code>'s <code>densify</code>), the swing of the partials that are heard (within 40 dB of the note's strongest) falls by only about
a dB:</p>
%(bswing)s
<p><b>So it is not mainly the sparseness, and the halo does not go.</b> A partial is one frequency. The board's response there is a sum of the
modes near it, each with a sign; with regions, each key's sum has other weights. Two such sums differ about as much however many modes go into
them (a sum of many randomly signed terms has the same spread of sizes as a sum of a few, a Rayleigh spread), so a denser board leaves each partial's
change from the base nearly as large. A real board does the same: its mobility at a frequency varies from one bridge
point to the next. What the owner hears in regions is that every key used to share one colouring; with regions each zone has its own,
and where it lifts a treble note's fundamental by 7 to 9 dB, the note is heard as a louder, purer tone over the same knock. The next step is round 9's, with the research the owner
may send on how a real board should be modelled: how far a real board's transfer swings from key to key at a single frequency, and whether the
dry string should carry more of the sustain against the board.</p>

<h2>7. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Can you hear the taper now, and is the top's knock right?</b> (Too much, too little, or right at C7 and C8?)</li>
<li><b>Regions, regions balanced, or neither?</b></li>
<li><b>Did the diagram answer what regions do?</b></li>
</ol></div>
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(
    css=CSS, seeds=E(seed_words()), bclips=behind_clips(), btable=behind_table(), bswing=swing_table(), taper="".join(taper_rows), svg=svg_board(), interp=E(zone_words(Z.interpolated())), near=E(zone_words(Z.nearest())),
    ab="".join(ab(m) for m, _ in VARIANTS), bass=bass, even=even, stereo=stereo, clk=clk, costs=costs, v=100 * cost["base_per_voice"],
    g2r7=r7["43"]["upper_fall"], g2r8=b8["43"]["upper_fall"], c2r7=r7["36"]["upper_fall"], c2r8=b8["36"]["upper_fall"],
    c3reg=M["bass"]["r8+regions"]["48"]["l1_less_max_db"], c3bal=M["bass"]["r8+regions+balanced"]["48"]["l1_less_max_db"], c3base=b8["48"]["l1_less_max_db"]))
print("index.html")
