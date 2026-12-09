"""Round 20's listening page, from results20.json.

    python3 web/docs/listening/lead-over-bed/piano20/page20.py
"""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results20.json"))); M = R.get("measures", {}); CL = R.get("clips", {})
def card(c, label=None):
    return ('<div class="clip proto"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>' % (E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def group(title, ids, labels=None, note=""):
    cards = [card(CL[i], (labels or {}).get(i)) for i in ids if i in CL]
    return ('<h3>%s</h3>%s<div class="clips">%s</div>' % (E(title), ('<p class="soft">%s</p>' % E(note)) if note else "", "".join(cards))) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
PARTS = R["parts"]; CLIPS = R["clipset"]

def ablations():
    out = ""
    for cid, root, what, lab in CLIPS:
        for pt, pn in (("au", "the audience"), ("pl", "the player")):
            ids = ["ab-%s-%s-%s" % (cid, p, pt) for p, _, _ in PARTS]
            out += group("%s - at %s (%s)" % (what.split(":")[0], pn, lab), ids, {i: "%d. %s" % (n + 1, PARTS[n][2]) for n, i in enumerate(ids)}, note=what.split(": ", 1)[1].capitalize() + ".")
    return out

def search():
    s = M.get("search")
    if not s: return ""
    sp = s["spearman"]; names = list(sp["both"].keys())
    out = tab(["Each feature at the note you named, against your labels (knock 2, weaker 1, none 0): Spearman's rank correlation (1 would rank them as you did)", "Player", "Audience", "Both"],
              [[E(n), "%+.2f" % sp["pl"][n], "%+.2f" % sp["au"][n], "%+.2f" % sp["both"][n]] for n in names])
    rows = [[E(q["clip"]), "audience" if q["point"] == "au" else "player", str(q["label"])] + ["%.1f" % v for v in q["features"].values()] for q in s["rows"]]
    out += tab(["Clip", "Point", "Your label"] + [E(n) for n in names], rows)
    return out

W = {}
W["intro"] = """<p><b>Round 19 was wrong about C5, and its measure with it.</b> It measured each note's first 10 ms against the others and found C5 and C#5 standing out.
It concluded the knock was those two keys' voicing. Your answers contradict it where it matters. Moved up a semitone, C#5 as the mid figure's last note measured the loudest on the page and knocks least.
Moved down, B4 and A#4 measured little and knock. Moved up a tone, D4 measured under its neighbours and knocks. The measure agreed with your ear about where to look,
near C5, but not about what the sound is. As with the squeak in round 17: <b>a check that agrees on where is not proof of what.</b></p>
<p>So this round goes back to the method that found the squeak in round 18. It takes parts out one at a time and lets you say which one loses the knock.</p>"""
W["wab"] = """<p>Four clips at mf, at both points. Three knock: the mid figure as written (C5, last), the mid figure up a tone (D4, first), and the top figure as written (C5, first).
One does not: the top figure up a tone, with D5 first. That one is the control: a part that takes the knock out of the other three should leave it as it was. In each group,
number 1 is the base as it is, and every other clip has one part taken out, everything else the base, each clip matched for loudness. The sympathetic bank is not among them. Without
the pedal its strings are all damped, so taking it out changes nothing in these clips. Number 3, round 14's hammer table, is the same file as number 1 in the two mid figures: that table differs from today's only from C6 up, so it reaches only the top figures' C6 and D6.</p>"""
W["wsearch"] = """<p><b>No measure found ranks the clips your way.</b> Seven features were tried at the note you named, each against your labels. These were the first 10 ms against the clip's other notes
(round 19's, the null), and the jump from the 30 ms before in four bands. They also included the attack against the body, and the lows against the mids. The best reaches about 0.5, no better than the null.
The jumps are swamped by notes that start after silence, so a first note always jumps. With eleven labels, a search through more features would find one by luck, so it stopped here.
The ears decide this round, and no candidate fix is offered until one part, by ear, takes the knock out of the three and leaves the control.</p>"""
W["wdm"] = """<p><b>The damper's two ways, for you to choose.</b> The base smooths the damper's contact over 3 ms and lets it land without a bounce. The other keeps the bounce (round 18's ablation 12, the one you
praised). Round 18 measured the bounce leaving one release in four with a little treble (-62 dB against -38 before); the base leaves none.</p>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 20: the knock, by ablation</h1>
<p class="soft">The listening page for "Round 20 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built. The base sound is round 19's to the bit, so there is no blind test.</p>
%(intro)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>For each of the three knocking clips, which numbered clip loses the knock?</b> Is it the same number in all three? Does that number leave the control (D5) as it was?</li>
<li><b>If none loses it, does any make it weaker?</b></li>
<li><b>The damper:</b> the base, or with the bounce kept?</li>
</ol></div>
<h2>Which part is the knock?</h2>
%(wab)s
%(ab)s
<h2>The damper: the base against the bounce kept</h2>
%(wdm)s
%(dm)s
<h2>The measure that was looked for</h2>
%(wsearch)s
%(search)s
</main></body></html>
"""
dm = "".join(group(t, ["dm-%s-base" % fx, "dm-%s-bounce" % fx]) for fx, t in (("ch", "The four chords at the audience, no pedal"), ("chp", "The four chords at the audience, pedalled"), ("ph", "The phrase at the audience")))
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, ab=ablations(), dm=dm, search=search()))
print("index.html")
