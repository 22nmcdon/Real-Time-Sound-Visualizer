"""Round 18's listening page, from results18.json (its words here, their numbers read from it).

    python3 web/docs/listening/lead-over-bed/piano18/page18.py     # index.html (parts not yet measured say so)
"""
import html, json, os, random, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results18.json"))) if os.path.exists(os.path.join(HERE, "results18.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'
ABL = [("as", "As it is (round 17's best)"), ("nobounce", "No damper bounce"), ("nodamper", "No damper at all (every note rings on)"), ("nobank", "No sympathetic bank"),
       ("noduplex", "No duplex lengths"), ("roomfull", "The room's tail at the full rate"), ("noroom", "No room"), ("notilt", "The audience's +12 dB over 3 kHz off"),
       ("noknock", "No knock (the keybed)"), ("bankfull", "The sympathetic bank at the full rate"), ("novoices", "No voice limit"), ("qsm", "The damper's contact smoothed over 3 ms")]
POS = [(0.16, -12), (0.16, -6), (0.4, 0), (1.0, 0), (1.5874, 2), (2.5198, 2), (4.0, 2)]
def card(c, cls, label=None, note=""):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS%s</div></div>' % (cls, E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"], note))
def group(title, ids, labels=None, best=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if best and best in i else "proto", label=(labels or {}).get(i)) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def fmt(v): return " / ".join("%.1f" % x for x in v) if isinstance(v, list) else "-" if v is None else "%.1f" % v
def db(x): return "nothing" if x < -200 else "%.0f" % x

def ablations():
    if not any(k.startswith("ab-") for k in CL): return PENDING
    out = ""
    for fx, t in (("ch", "The four chords at the audience, no pedal"), ("chp", "The four chords at the audience, pedalled"), ("c5", "C5 alone at mf, let go at 0.7 s, at the audience"), ("mid", "The mid figure at mf, at the audience")):
        out += group(t + ": each with one thing taken out", ["ab-%s-%s" % (fx, lab) for lab, _ in ABL], {"ab-%s-%s" % (fx, lab): "%d. %s" % (i + 1, name) for i, (lab, name) in enumerate(ABL)})
    return out

def measure():
    if "rounds" not in M: return PENDING
    rows = [[lab.replace("r", "Round "), " / ".join(db(x) for x in v["added"])] for lab, v in M["rounds"].items()]
    out = tab(["What each of the four chords' releases adds between the partials, 2.8 to 7 kHz, at the audience, no pedal (dB re the chord's peak)", "Releases 1 / 2 / 3 / 4"], rows)
    r17 = M["rounds"]["r17"]["releases"]
    out += tab(["Round 17's best: the third-octave bands a release raises 3 dB or more between the partials (centre Hz: dB over held, dB re the chord's peak)", "Bands", "Peaks (Hz: dB re the chord's peak)"],
               [["Release %d" % (i + 1), ", ".join("%d: %+.0f, %.0f" % (fc, d, L) for fc, d, L in q["bands"] if d > 3), ", ".join("%.0f: %.0f" % (f0, L) for f0, d, L in q["peaks"])] for i, q in enumerate(r17)])
    ab = M.get("ablations", {}); names = dict(ABL); names["fix"] = "Round 18's candidate: smoothed and no bounce"
    out += tab(["Round 17's best with one thing out: what the releases add, 2.8 to 7 kHz (dB re the chord's peak)", "Releases 1 / 2 / 3 / 4", "Release 2's peaks (Hz: dB)"],
               [[E(names[k]), " / ".join(db(x) for x in v["added"]), ", ".join("%.0f: %.0f" % (f0, L) for f0, d, L in v["peaks2"])] for k, v in ab.items()])
    ld = M.get("landing", {})
    if ld: out += tab(["What the dampers' landing adds, against the same render with no damper, 2.8 to 7 kHz (dB re the render's loudest frame)", "Round 17's best", "Round 18's candidate"],
                      [[t, " / ".join(db(x) for x in ld["%s r17" % fx]), " / ".join(db(x) for x in ld["%s fix" % fx])] for fx, t in (("chp", "The four chords, pedalled (each pedal change: the next chord's strike fills the window, so the measure sees nothing either way)"), ("mid", "The mid figure (its end)"), ("c5", "C5 alone (its release)"))])
    return out

def blind():
    out, key = "", []
    for pt, pn, seed in (("pl", "the player", 3), ("au", "the audience", 9)):
        ids = {"b18": "la-b18-%s-ph" % pt, "n1": "la-n1-%s-ph" % pt}
        if not all(i in CL for i in ids.values()): return PENDING
        rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq)
        cards = []
        for n, who in enumerate(seq):
            letter = "ABC"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(re.sub(r'<div class="lvl">[^<]*</div>', "", card(c, "proto", label=letter).replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"b18": "round 17's best", "n1": "round 18's best"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

def fix():
    ck = M.get("checks")
    if not ck: return PENDING
    out = tab(["Round 18's checks", "Value", "Bound", "Passes", "On round 17's best (the null)"], [[E(c["name"]), fmt(c["value"]), E(c["bound"]), "yes" if c["pass"] else "<b>no</b>", fmt(c["null"])] for c in ck])
    for fx, t in (("ch", "The four chords, no pedal"), ("chp", "The four chords, pedalled"), ("c5", "C5 alone"), ("mid", "The mid figure")):
        out += group("%s: round 17's best and round 18's, at the audience and the player" % t, ["ab-%s-as" % fx, "fx-%s-au" % fx, "fx-%s-pl" % fx],
                     {"ab-%s-as" % fx: "Round 17's best, audience", "fx-%s-au" % fx: "Round 18's best, audience", "fx-%s-pl" % fx: "Round 18's best, player"})
    rows = []
    pp = M.get("partpedal", {})
    for k in (43, 55):
        rows.append(["G2" if k == 43 else "G3"] + ["%.0f; %.0f / %.0f; %.0f" % (pp["r17 %d %.2f" % (k, p)]["fall_first"], pp["r17 %d %.2f" % (k, p)]["tail_at_1.4"], pp["fix %d %.2f" % (k, p)]["fall_first"], pp["fix %d %.2f" % (k, p)]["tail_at_1.4"]) for p in (0.0, 0.35, 1.0)])
    if pp: out += tab(["Part-pedalling kept? Struck ff, let go at 0.4 s: the first 0.3 s's fall, dB/s; the tail at 1.4 s, dB - round 17's / round 18's", "Pedal 0", "Pedal 0.35", "Pedal 1"], rows)
    return out

def ladder():
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Round 17's best and round 18's at %s: %s" % (pn, t), ["la-b18-%s-%s" % (pt, k), "la-n1-%s-%s" % (pt, k)], best="n1")
    return out

def control():
    ct = M.get("control")
    if not ct: return PENDING
    rows = [["%d%s" % (p + 1, " (default)" if p == 3 else ""), "x%.2f" % c["K"], "%+d" % c["shelf"], "%.1f / %.0f" % tuple(c["player"]["phrase"]), "%.1f / %.0f" % tuple(c["audience"]["phrase"]),
             " / ".join("%.1f" % c["player"]["figure"][v][0] for v in ("45", "70", "100")), " / ".join("%.1f" % c["audience"]["figure"][v][0] for v in ("45", "70", "100")), "%+.1f" % (c["player"]["lufs"] - ct[3]["player"]["lufs"])] for p, c in enumerate(ct)]
    out = tab(["Position", "Felt stiffness", "Treble shelf, dB", "Phrase at the player: share over 2 kHz (dB) / centroid (Hz)", "... audience", "Figure at the player, pp / mf / ff", "... audience", "Loudness, LU"], rows)
    mo = M.get("control_monotone", {})
    out += tab(["Every step one way?", "The shares, positions 1 to 7", "Monotone"], [[k, " ".join("%.1f" % x for x in v["row"]), "yes" if v["monotone"] else "<b>no</b>"] for k, v in mo.items()])
    def lab(p): return "Position %d, K x%.2f%s%s" % (p + 1, POS[p][0], ", shelf %+d dB" % POS[p][1] if POS[p][1] else "", " (default)" if p == 3 else "")
    for pt, pn in (("player", "the player"), ("audience", "the audience")):
        ids = ["br-%d-%s" % (p, pt) for p in range(7)]; out += group("The control at %s: the phrase" % pn, ids, {i: lab(p) for p, i in enumerate(ids)})
        for dyn in ("pp", "mf", "ff"):
            ids = ["bf-%d-%s-%s" % (p, pt, dyn) for p in range(7)]; out += group("... the figure C4, E4, G4, C5 at %s, %s" % (pn, dyn), ids, {i: lab(p) + ", " + dyn for p, i in enumerate(ids)})
    return out

def c5():
    c = M.get("c5", {})
    if "timeline" not in c: return PENDING
    out = "<h3>First: at the press or the release?</h3>"
    for dyn in ("mf", "ff"):
        for lab, t in (("as", "The mid figure as written"), ("held", "The mid figure, C5 held 2 s and nothing after"), ("alone", "C5 alone, held 2 s")):
            out += group("%s, %s" % (t, dyn), ["c5t-%s-%s-pl" % (lab, dyn), "c5t-%s-%s-au" % (lab, dyn)], {"c5t-%s-%s-pl" % (lab, dyn): "At the player", "c5t-%s-%s-au" % (lab, dyn): "At the audience"})
            out += '<p class="soft">Keys: %s.</p>' % E(c["timeline"]["%s %s" % (lab, dyn)])
    on = c.get("onset")
    if on:
        rows = []
        for key, lab in (("l10", "Level, first 10 ms"), ("l30", "Level, first 30 ms"), ("l60", "Level, first 60 ms"), ("s10", "Share over 2 kHz, 10 ms"), ("s30", "Share over 2 kHz, 30 ms"), ("s60", "Share over 2 kHz, 60 ms"), ("atk_body", "Attack (60 ms) less body (200 to 300 ms)")):
            rows.append([lab] + ["%+.1f" % on["%s %d" % (pt, v)][key]["over"] for pt in ("player", "audience") for v in (45, 70, 100)])
        out += "<h3>C5's onset against its neighbours (A4 to E5 without it, their median)</h3>"
        out += tab(["C5 over its neighbours, dB", "Player pp", "mf", "ff", "Audience pp", "mf", "ff"], rows)
        out += """<p><b>What sets C5 apart.</b> Its first 10 ms is louder than its neighbours' at every velocity, 2 dB at the player and 5 to 7 at the audience, and darker
(its share over 2 kHz 4 to 10 dB under theirs). By 60 ms its level is level with theirs. So C5's onset is not brighter: it starts louder and lower, and then the board takes some of it away.
That fits its +6 dB loudness trim. The trim is there because C5's fundamental falls in a dip at the player, so it lifts the note's start before the board's dip has shaped it.
Number 4 below (the trim at its neighbours', in the figure) tests that by ear. Number 5 cuts C5's attack above 2 kHz by 6 dB; the measure says C5's attack is not too bright, so
that one is a guess the measure does not support. Nothing is fixed until your ear agrees.</p>"""
    abl = c.get("ablations")
    if abl:
        out += "<h3>Which one loses the C5 sound? C5 alone changed, in the figure; each clip matched as a whole</h3>"
        for fx, t in (("mid", "The mid figure at mf (C4, E4, G4, C5)"), ("top", "The top figure at mf (C5, E5, G5, C6)"), ("run", "A4, B4, C5, C#5, D5 at mf")):
            for pt, pn in (("pl", "the player"), ("au", "the audience")):
                ids = ["c5a-%s-%s-%s" % (fx, lab, pt) for lab, _, _ in abl]
                out += group("%s, at %s" % (t, pn), ids, {i: "%d. %s" % (n + 1, abl[n][2]) for n, i in enumerate(ids)})
            out += '<p class="soft">Keys: %s.</p>' % E(c.get("times " + fx, ""))
    return out

def costs():
    co, cp, cl, st = M.get("cost"), M.get("cost_pedal"), M.get("clicks"), M.get("stereo")
    if not (co and cp): return PENDING
    out = tab(["Per cent of a core", "Value"], [["Round 17's best, 16 voices held", "%.1f" % (100 * co["base"])], ["Rung 1 over it, 16 held", "%+.2f" % (100 * co["n1"])], ["Rung 1 over it, 40 staccato releases", "%+.2f" % (100 * co["releases"])]])
    out += tab(["A pedalled passage, per cent of a core", "16 voices", "32", "64"], [[lab] + ["%.1f" % (100 * cp[n][v]) for v in ("16", "32", "64")] for n, lab in (("r17", "Round 17's best"), ("r18", "Round 18's best"))])
    if cl and st: out += tab(["Clicks, every / fast and broadband; mono loss, dB", "Phrase", "Chords", "Chords pedalled", "Mono loss, player / audience"],
                             [[m] + ["%d / %d" % (cl[m][x]["every"], cl[m][x]["fast_broadband"]) for x in ("phrase", "chords", "chords pedalled")] + ["%.2f / %.2f" % (st[m]["player"], st[m]["audience"])] for m in cl])
    return out

W = {}
W["intro"] = """<p><b>Round 17 stilled a pitch glide that was real but was not your squeak</b>: you heard no difference. Its check agreed with your ear on where the sound was
(high keys, at the release, moved by the pedal), not on what it was. A check that your problem passes is not proof that your problem is gone. So this round looks for the sound
before fixing anything. It looks by ear, with every candidate part taken out one at a time, and by a measure written without a guess at the cause.</p>"""
W["wab"] = """<p>Each clip is round 17's best with <b>one</b> thing taken out, matched for loudness, with "as it is" first. Which one loses the squeak (or the C5 sound)?
If more than one does, say which. If none does, say that too: it rules out every part tried. Number 12 is the measure's own candidate (below). Number 3 lets every note ring on,
so it removes anything a damper does, which tells you whether the sound is the damper at all.</p>"""
W["wm"] = """<p><b>The measure.</b> Each release of the four chords, at the audience, no pedal, against the same chords held. Between the sounding partials, what does
a release add? <b>Round 14's dampers add nothing measurable. From round 15 on, every release adds treble</b>: 3.2 to 6.4 kHz, 10 to 45 dB over the held chords, with
discrete peaks near 2.5, 3.75, 4.0 and 4.4 kHz, the loudest 35 to 40 dB under the chord's peak. It came with round 15's +5 rung, where you first heard the squeak.
Taking parts out one at a time:</p>
<ul>
<li><b>Makes no difference:</b> the sympathetic bank, the duplex, the knock, the voice limit.</li>
<li><b>Only scales it:</b> the room and the audience's tilt (which raise it by 6 to 12 dB where you heard it most).</li>
<li><b>Removes it:</b> no damper; the damper's gain held still; its contact smoothed over 3 ms; and, most of the way, the damper landing without its bounce.</li>
</ul>
<p>The damper's contact is computed every sample from a fast follower of the string's swing over a closing gap. As the gap closes, it flickers, and the damper bounces, so the
string's loss is switched at audio rates. That makes new partials: a buzz, which the pedal (setting the gap) changes. This is the measure's account, and it agrees with
ablations 2, 3 and 12. <b>Whether it is your sound is your call, from the clips above.</b></p>"""
W["wfix"] = """<p><b>A candidate fix.</b> The damper's contact is smoothed over 3 ms and it lands without a bounce. It is measured, with its check null-tested on round 17's best. Every release then adds
nothing between the partials that the measure can see, pedalled or not. It is offered as round 18's best for the blind test and the clips. Part-pedalling's three stages are kept
(the table), with one change: at G2 with the pedal at 0.35 the first fall is faster (43 dB/s against 15) and the tail lower (-16 dB against -7). It also costs more than it should:
4.6 per cent of a core over 16 held voices, and a pedalled passage at 64 voices 66.6 per cent against 61.0. The study code recomputes an exponential every sample for every voice, which a port would compute once.
If your ear says the squeak is still there, this fix, like round 17's, is not the answer, and the ablations say where to look next.</p>"""
W["wc5"] = """<p>You hear C5 stand out in the figures, not alone. Round 16's four C5s were each played alone and matched for loudness, so "its trim at its neighbours'"
could not be heard: the trim scales the whole note, and the match undid it. That test could not show the trim. Here C5 is changed inside the figure, and each clip is matched as a whole.
First, three clips that separate the press from the release, with the key times under each. Then C5's onset measured against its neighbours. Then the figures with C5 changed one way at a time:
its onset (hammer, treble voicing, trim, attack) and its release (its damper's bounce, its damper, its contact). Numbers 9 to 11 change shared parts, so they change every note.</p>"""
W["wbr"] = """<p><b>A lower dark end, and every step one way.</b> In round 17 the felt's stiffness alone zigzagged at pp. Every note came out darker at a quarter and two fifths of
the default stiffness than at the values around them, most likely as the felt's contact time crossed the string's reflections. So below a sixth of the default stiffness, the darkest two positions use round 16's
treble shelf as well, 12 and 6 dB down. That makes the dark end some 12 to 14 dB lower than round 17's in the figure. It stands for the hammers' voicing taken past what the felt alone
reaches in the model; it is not a measured felt. The three bright positions take 2 dB of the same shelf, because the felt alone moved the pp figure by only 0.1 to 0.4 dB from the default to position 5.
The default is round 16's and 17's sound.</p>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round eighteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 18: finding the squeak</h1>
<p class="soft">The listening page for "Round 18 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built.</p>
%(intro)s
<h2>Which one loses the sound?</h2>
%(wab)s
%(ab)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>In each of the four ablation groups, which numbered clip loses the squeak?</b> Is it more than one, or none?</li>
<li><b>C5, first:</b> in the three "at the press or the release?" clips, does the C5 sound come when C5 goes down or when it comes up? (The key times are under each clip.)</li>
<li><b>C5, then:</b> which numbered clip, with only C5 changed in the figure, loses it?</li>
<li><b>The candidate fix</b> (below, and the blind test): is the squeak gone, at the audience especially?</li>
<li><b>The brightness:</b> is the dark end dark enough now, and does every step change the sound?</li>
</ol></div>
<h2>C5, on its own</h2>
%(wc5)s
%(c5)s
<h2>What the measure found</h2>
%(wm)s
%(meas)s
<h2>The candidate fix</h2>
%(wfix)s
%(fix)s
<h3>Blind: round 17's best against round 18's</h3>
<p>Three versions at each point, one twice, matched for loudness, in orders that differ between the points.</p>
%(blind)s
%(ladder)s
<h2>The brightness</h2>
%(wbr)s
%(ct)s
<h2>Clicks and costs</h2>
%(costs)s
</main></body></html>
"""
fill = dict(W); fill.update(c5=c5(), css=CSS, ab=ablations(), meas=measure(), fix=fix(), blind=blind(), ladder=ladder(), ct=control(), costs=costs())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
