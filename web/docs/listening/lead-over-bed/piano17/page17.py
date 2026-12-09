"""Round 17's listening page, from results17.json (its words here, their numbers read from it).

    python3 web/docs/listening/lead-over-bed/piano17/page17.py     # index.html (parts not yet measured say so)
"""
import html, json, os, random, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results17.json"))) if os.path.exists(os.path.join(HERE, "results17.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NAMES[int(k) % 12] + str(int(k) // 12 - 1)
def card(c, cls, label=None, note=""):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS%s</div></div>' % (cls, E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"], note))
def group(title, ids, labels=None, best=None, notes=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if best and best in i else "proto", label=(labels or {}).get(i), note=(notes or {}).get(i, "")) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
RUNGS = R.get("rungs", []); LAB = {n: lab for n, _, lab in RUNGS}
BASE, BEST = "r17", "r17+fir17"
def fmt(v): return " / ".join("%.1f" % x for x in v) if isinstance(v, list) else "-" if v is None else "%.1f" % v

def blind():
    out, key = "", []
    for pt, pn, seed in (("pl", "the player", 7), ("au", "the audience", 12)):
        ids = {"b17": "la-b17-%s-ph" % pt, "n1": "la-n1-%s-ph" % pt}
        if not all(i in CL for i in ids.values()): return PENDING
        rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq)
        cards = []
        for n, who in enumerate(seq):
            letter = "ABC"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(re.sub(r'<div class="lvl">[^<]*</div>', "", card(c, "proto", label=letter).replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"b17": "round 16's best", "n1": "round 17's best"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

def ladder():
    if not CL: return PENDING
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Round 16's best and round 17's at %s: %s" % (pn, t), ["la-%s-%s-%s" % (n, pt, k) for n, _, _ in RUNGS], {"la-%s-%s-%s" % (n, pt, k): LAB[n] for n, _, _ in RUNGS}, best="n1")
    return out

def squeak():
    sq = M.get("squeak")
    if not sq: return PENDING
    out = ""
    for pt, pn in (("au", "the audience"), ("pl", "the player")):
        out += group("The four chords at %s, no pedal: round 16's best and round 17's" % pn, ["sq-ch-r16-%s" % pt, "sq-ch-r17-%s" % pt])
        out += group("The four chords at %s, pedalled" % pn, ["sq-chp-r16-%s" % pt, "sq-chp-r17-%s" % pt])
        out += group("C5 to E6 staccato at %s, no pedal" % pn, ["sq-st-r16-%s" % pt, "sq-st-r17-%s" % pt])
        out += group("C5 to E6 at %s, the pedal let up after each" % pn, ["sq-stp-r16-%s" % pt, "sq-stp-r17-%s" % pt])
    fr = sq["frames"]; rows = []
    for m, lab in ((BASE, "Round 16's best"), (BEST, "Round 17's best")):
        for k in ("79", "84", "88"):
            f = [r for r in fr[m][k] if -0.02 <= r[0] <= 0.12]
            rows.append(["%s, %s" % (lab, nm(k))] + ["%+.0f" % r[1] for r in f[::2]])
    times = [r[0] for r in fr[BASE]["79"] if -0.02 <= r[0] <= 0.12][::2]
    out += tab(["The fundamental through the release, no pedal: power-weighted cents in 5 ms frames, ms after the key let go"] + ["%+.0f" % (1000 * t) for t in times], rows)
    sh = sq["shift"]; rows = []
    for m, lab in ((BASE, "Round 16's best"), (BASE + "+lpfix17", "Round 16's, its low pass held (the diagnosis)"), (BEST, "Round 17's best")):
        for mode, ml in (("nopedal", "no pedal"), ("pedal", "the pedal let up"), ("part", "part-pedalled at 0.3")):
            g = sh[m][mode]; rows.append(["%s, %s" % (lab, ml)] + ["%+.1f / %+.1f" % (g[k]["1"], g[k].get("2", float("nan"))) for k in ("60", "67", "72", "76", "79", "84", "88")])
    out += tab(["Partials 1 / 2 through the landing, 30 to 150 ms after, power-weighted, cents"] + [nm(k) for k in (60, 67, 72, 76, 79, 84, 88)], rows)
    dd = M.get("damped", {})
    if dd: out += tab(["The damped decay, struck at 80 and let go: the level 0.1 / 0.3 s after, against before (dB); the share over 2 kHz 50 to 250 ms after (dB)"] + [nm(k) for k in ("60", "72", "84")],
                      [[lab] + ["%.0f / %.0f; %.1f" % (dd[m][k]["fall"][0], dd[m][k]["fall"][1], dd[m][k]["share"]) for k in ("60", "72", "84")] for m, lab in ((BASE, "Round 16's best"), (BEST, "Round 17's best"))])
    return out

def legato():
    lg = M.get("legato")
    if not lg: return PENDING
    out = group("The legato line: round 16's best and round 17's, pedalled; round 17's with each key held to its bar's end; and with no pedal", ["lg-r16-ped", "lg-r17-ped", "lg-r17-held", "lg-r17-dry"])
    out += tab(["Each note let go inside a bar, at its own partials 0.15 to 0.35 s on, less the same with its key held (dB; nan where every partial is shared)", "Round 16's best", "Round 17's best", "Round 17's, no pedal (the null)"],
               [["Note %d" % (i + 1), "%.1f" % a, "%.1f" % b, "%.1f" % c] for i, (a, b, c) in enumerate(zip(lg["r16"]["overlap"], lg["r17"]["overlap"], lg["r17"]["null"]))])
    out += tab(["At each pedal change (up 80 ms), the bar before's notes, pedalled less let go at the change (dB)", "Change 1", "Change 2", "Change 3"],
               [["%d ms on" % int(1000 * float(t))] + ["%.1f" % x for x in v] for t, v in lg["r17"]["change"].items()])
    return out

def control():
    ct = M.get("control")
    if not ct: return PENDING
    rows = []
    for p, c in enumerate(ct):
        rows.append(["%d%s" % (p + 1, " (default)" if p == 3 else ""), "x%.2f" % c["K"], "%.1f / %.0f" % tuple(c["player"]["phrase"]), "%.1f / %.0f" % tuple(c["audience"]["phrase"]),
                     " / ".join("%.1f" % c["player"]["figure"][v][0] for v in ("45", "70", "100")), " / ".join("%.1f" % c["audience"]["figure"][v][0] for v in ("45", "70", "100")), "%+.1f" % (c["player"]["lufs"] - ct[3]["player"]["lufs"])])
    out = tab(["Position", "The felt's stiffness", "Phrase at the player: share over 2 kHz (dB) / centroid (Hz)", "... at the audience", "The figure C4-C5 at the player, pp / mf / ff: share over 2 kHz", "... at the audience", "Loudness against the default, LU"], rows)
    rows = []
    for k in ("48", "60", "72", "84"):
        for v in ("45", "70", "100"):
            d = ct[3]["notes"]["%s %s" % (k, v)]; rows.append(["%s at %s" % (nm(k), v)] + ["%+.1f" % (c["notes"]["%s %s" % (k, v)] - d) for c in ct])
    out += tab(["One note, its share over 2 kHz from 40 ms against the default (dB)"] + ["Position %d" % (p + 1) for p in range(7)], rows)
    # (the study names these clips by "player" and "audience", not the ladder's "pl" and "au")
    def lab(p): return "Position %d, K x%.2f%s" % (p + 1, ct[p]["K"], " (default)" if p == 3 else "")
    for pt, pn in (("player", "the player"), ("audience", "the audience")):
        ids = ["br-%d-%s" % (p, pt) for p in range(7)]
        out += group("The control at %s: the phrase at its seven positions" % pn, ids, {i: lab(p) for p, i in enumerate(ids)})
        for dyn in ("pp", "mf", "ff"):
            ids = ["bf-%d-%s-%s" % (p, pt, dyn) for p in range(7)]
            out += group("... the figure C4, E4, G4, C5 at %s, %s" % (pn, dyn), ids, {i: lab(p) + ", " + dyn for p, i in enumerate(ids)})
    return out

def c5():
    c = M.get("c5")
    if not c: return PENDING
    n = c["notes"]; rows = []
    for v in ("45", "70", "100"):
        rows.append(["Velocity %s: alone, LUFS" % v] + ["%.1f" % n["%d %s" % (k, v)]["lufs"] for k in (60, 64, 67, 72, 76, 79, 84)] + ["%.1f" % n["72nb %s" % v]["lufs"]])
        rows.append(["... its first 100 ms, LUFS"] + ["%.1f" % n["%d %s" % (k, v)]["attack"] for k in (60, 64, 67, 72, 76, 79, 84)] + ["%.1f" % n["72nb %s" % v]["attack"]])
    out = tab(["The velocity figure's notes on round 17's best"] + [nm(k) for k in (60, 64, 67, 72, 76, 79, 84)] + ["C5 at its neighbours' trim"], rows)
    out += tab(["The loudness trim, dB, at 40 / 80 / 110 (vt_n5)"] + [nm(k) for k in c["trims"]], [["Trim"] + [" / ".join("%+.1f" % x for x in v) for v in c["trims"].values()]])
    for reg in ("mid", "top"):
        out += group("The %s figure, pp, mf and ff: round 16's best and round 17's" % reg, ["vel-%s-%s-%s" % (n_, reg, d) for d in ("pp", "mf", "ff") for n_ in ("r16", "best")])
    return out

def checks():
    ck = M.get("checks")
    if not ck: return PENDING
    out = tab(["Round 17's checks", "Value", "Bound", "Passes", "Fed the known-wrong input: its value"],
              [[E(c["name"]), fmt(c["value"]), E(c["bound"]), "yes" if c["pass"] else "<b>no</b>", fmt(c["null"])] for c in ck])
    ev, cl, st = M.get("evenness"), M.get("clicks"), M.get("stereo")
    if ev and cl and st:
        out += tab(["Each rung", "Worst loudness step, dB, at 40 / 64 / 110", "Clicks, every / fast and broadband: phrase; top; chords pedalled; staccato, pedal let up", "Mono loss, dB, player / audience"],
                   [[E(LAB[n])] + [" / ".join("%.1f" % ev[m][v]["max_db"] for v in ("40", "64", "110")), "; ".join("%d / %d" % (cl[m][x]["every"], cl[m][x]["fast_broadband"]) for x in cl[m]), "%.2f / %.2f" % (st[m]["player"], st[m]["audience"])] for n, m, _ in RUNGS])
    return out

def costs():
    co, cp = M.get("cost"), M.get("cost_pedal")
    if not (co and cp): return PENDING
    return (tab(["Per cent of a core", "Value"], [["Round 16's best, 16 voices held", "%.1f" % (100 * co["base"])], ["Rung 1 over it, 16 held", "%+.2f" % (100 * co["n1"])], ["Rung 1 over it, 40 staccato releases in 10 s", "%+.2f" % (100 * co["releases"])]])
            + tab(["A pedalled passage (200 notes in 10 s), per cent of a core", "16 voices", "32 voices", "64 voices"], [[lab] + ["%.1f" % (100 * cp[n][v]) for v in ("16", "32", "64")] for n, lab in (("r16", "Round 16's best"), ("r17", "Round 17's best"))]))

W = {}
W["intro"] = """<p><b>What changed, from your answers to round 16.</b> The squeak was found where the research said to look, and stilled. Its check was written before the fix, and
round 16's best fails it. The legato line now has a check that hears the released notes under the sounding one. That check finds the overlap right, so the line is left as it is. The brightness is now the hammers'
felt, and its span is wider and moves the soft notes most, as felt does. The knock is not touched. C5's loudness in the velocity figure is reported.</p>"""
W["w1"] = """<p><b>The squeak was a glide.</b> Round 15's damper, as it landed and rubbed, moved each string's loop low pass toward a darker one. A one-pole's delay grows with its
pole, so the loop grew longer and the note fell in pitch. Through the damped decay, with no pedal, the fundamental fell 30 cents at G5, 38 at C6 and 52 at E6 (the frames below). Round 17's
brief predicted 35 at C6. A glide needs about 20 to 23 cents to be heard there: 0.1 ERB, Jarvelainen 2003. The pedal moves the same filter through the dampers, which is why the squeak
followed the pedalling, and the audience's lifted treble made it louder there. Taking the low pass's movement out (the diagnosis below) left the
fundamental within a few cents. Taking the gain's movement out did not. So the measure finds the squeak where you hear it, and it was found before anything was fixed.</p>
<p><b>The fix keeps the pitch still.</b> The low pass stays where the string was struck. The damper crossfades in a symmetric five-tap FIR, whose delay is two samples at every frequency
and every setting (Smith's linear-phase loop filter; Erkut et al. 2000 move the gain alone, for the same reason). It is fitted to the damped one-pole's magnitude, and its gain is never
over one, so the loop stays passive. Its two samples come out of the string's run to the bridge, so a held note is the same to the bit. What it costs: the damper darkens a little less
high up, 0.82 a pass at 5 kHz against 0.71. In the damped decay (the table below), the level falls the same (within 0.6 dB at 0.1 and 0.3 s). Over 2 kHz, C4 and C5 die about 5 to 6 dB brighter and C6 3 dB darker.
Rung 1 costs 0.4 per cent of a core with 16 voices held, and 0.25 over 40 staccato releases.</p>
<p><b>Keys above the dampers.</b> The model damps up to E6. Haigh, Dunkerley and Rogers (2021, ch. 5, quoted in round 4) give G#6 up as a Steinway D's undamped notes, and round 17's brief gives D#6 to G6 [A] as where
dampers stop. So nothing above a real piano's dampers is damped here, and that was not the squeak. Its keys, C5 to E6, are all damped on a real grand.</p>
<p>Not tried: a point damper inside the string (Pakarinen 2005), and a separately damped string crossfaded in. Moving the gain alone was the diagnosis.</p>"""
W["w2"] = """<p>The check now reads each released note at its own partials, leaving out any partial shared with another note of its bar. The number to meet is holding the keys: lifting the dampers
is what holding the keys does, so a released note under the pedal should stand where it would if its key were held. It does, within 2 dB, and without the pedal the same notes stand 27 to 40 dB lower (the null). At each pedal change,
while the pedal is up for 80 ms, the previous bar's notes fall exactly as keys let go would. After that they ring on from where the dampers left them. The model's overlap was
already right by this measure, so rung 2 changes nothing. What sounded "not quite right" may have been the squeak at each pedal change, where every damper landed at once. Rung 1 takes that out, so listen to the line again.</p>"""
W["w3"] = """<p><b>The control is now the hammers' felt.</b> Each hammer's stiffness K is scaled from a quarter to four times, in seven equal ratios. The default, position 4, is round 16's felt.
Round 16's shelves stay at its default. A felt change moves soft blows most: halving to doubling K moved a toy hammer's high band about 11 dB at pp, 6 at mf and 4 at ff (round 17's brief). Here, from a quarter to four times
on C4, the share over 2 kHz runs about 31 dB at pp, 24 at mf and 15 at ff (the second table). The span was chosen by ear-facing reasoning, not measurement: no
published span exists, and the ends are meant to be a clearly dark and a clearly bright piano. Harder hammers are also a little louder in the treble (the loudness column). The
audience's own band is left as round 15 set it, so at the default the audience stands where round 16 put it, 5 dB brighter than round 14's there. Positions 2 or 3 bring
it near round 14's at the audience; that choice is yours.</p>
<p>Only K moves. The brief suggests the exponent should move the other way, but that would mean solving each hammer's felt again. <p><b>Every step moves the sound.</b> The phrase's share over 2 kHz runs -35.0, -30.7, -26.5, -23.3, -21.1, -19.4 and -18.1 dB at the player (round 16's control spanned 6.8 dB; this one 17).
The steps are 4.3 dB at the dark end and 1.3 at the bright end, because a harder felt brightens less the harder it gets. The figure at mf and ff moves at every step in one direction. At pp it does not: it reads -37.7 dB at position 1 and -42.4 at position 2, a step the wrong way,
from C5's contact in that figure. Single treble notes also move unevenly (the second table). Loudness moves 1.1 LU across the whole travel.</p>"""
W["w4"] = """<p>The question was whether C5's loudness trim makes it louder than the figure's other notes. The first table gives each note of the two figures alone, whole and in its first 100 ms, and C5 again with its trim at its neighbours'.
The loudness voicing holds every key to one smooth line, so C5 alone sits on that line, and its trim is what keeps it there (its fundamental falls in a dip at the player). Whether C5 stands out
in the figure is the difference between its own column and its neighbours' columns.</p>
<p><b>It does not stand out.</b> Alone at mf, C5 reads -29.9 LUFS, between G4's -28.4 and E5's -30.8, on a line that falls by about 1 LU a note up the figure. In its first 100 ms it reads -21.5, against -22.2 and -21.2.
With its trim at its neighbours' it would read -36.0, about 6 dB under the line. So the +6 dB trim does not make C5 louder than its neighbours; it puts it back on the line its fundamental's dip at the player
took it off. If C5 sounds louder in the figure, the reason is not its loudness alone: it is the mid figure's top note and the top figure's first. The knock is not touched.</p>"""
W["port"] = """<ul>
<li><b>The damper</b>: a symmetric five-tap FIR in each string's loop, fitted once a note to its damped pole, crossfaded by the damper's contact. The one-pole stays put. Five multiplies a string a sample while a damper touches.</li>
<li><b>The brightness</b>: one knob over the hammers' stiffness, seven marked steps. A port that solves its felt per key must scale K before it solves the contact.</li>
</ul>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round seventeen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 17: the squeak stilled, the felt as the brightness</h1>
<p class="soft">The listening page for "Round 17 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built. The research is <code>research.md</code> beside this page.</p>
%(intro)s
<h2>Blind first</h2>
<p>Three versions of the phrase at each point under letters, matched for loudness: round 16's best and round 17's, one of them twice, in orders this page does not give away and that differ between the points.</p>
%(blind)s
<h2>The ladder: round 16's best, +1</h2>
<p>Only rung 1 changes the default sound. Rung 2 measured and changed nothing, rung 3 is a control whose default is round 16's, and rung 4 is a report.</p>
%(ladder)s
<h2>1. The squeak</h2>
%(w1)s
%(sq)s
<h2>2. The legato line</h2>
%(w2)s
%(lg)s
<h2>3. The brightness, as the felt</h2>
%(w3)s
%(ct)s
<h2>4. C5 in the velocity figure</h2>
%(w4)s
%(c5)s
<h2>The checks</h2>
%(checks)s
<h2>Costs</h2>
%(costs)s
<h2>For the port</h2>
%(port)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Blind: which do you prefer, at each point?</b></li>
<li><b>Is the squeak gone?</b> Try the four chords at the audience, and the staccato with the pedal let up.</li>
<li><b>The legato line under the pedal: does it sound right now?</b> If not, is it the blur within a bar, or the pedal change?</li>
<li><b>The brightness: are the ends now a real dark and a real bright piano?</b> Where would you leave it, and at the audience?</li>
<li><b>C5 in the figure: does the table match what you hear?</b></li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(css=CSS, blind=blind(), ladder=ladder(), sq=squeak(), lg=legato(), ct=control(), c5=c5(), checks=checks(), costs=costs())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
