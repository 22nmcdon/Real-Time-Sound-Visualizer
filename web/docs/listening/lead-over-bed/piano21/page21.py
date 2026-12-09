"""Round 21's listening page, from results21.json.

    python3 web/docs/listening/lead-over-bed/piano21/page21.py
"""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results21.json"))); M = R.get("measures", {}); CL = R.get("clips", {})
def card(c, label=None):
    return ('<div class="clip proto"><div class="name">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>' % (E(label or c["label"]), c["audio"], c["lufs"], c["peak"]))
def group(title, ids, labels, note=""):
    cards = [card(CL[i], labels.get(i)) for i in ids if i in CL]
    return '<h3>%s</h3>%s<div class="clips">%s</div>' % (E(title), ('<p class="soft">%s</p>' % E(note)) if note else "", "".join(cards))
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
CLIPS = R["clipset"]
def section(prefix, steps, where):
    out = ""
    for cid, root, what in CLIPS:
        ids = ["%s-%s-%s" % (prefix, cid, s[0]) for s in steps]
        out += group(what.split(":")[0] + ", at " + where, ids, {i: "%d. %s" % (n + 1, steps[n][-1].replace("knock or thump", "knock and thump")) for n, i in enumerate(ids)}, note=what.split(": ", 1)[1].capitalize() + ".")
    return out

def roomfacts():
    r = M.get("room")
    if not r: return ""
    out = tab(["The room at the audience: its impulse response's energy by window, against the direct sound's first millisecond (dB)"] + list(r["windows"].keys()), [[""] + ["%+.1f" % v for v in r["windows"].values()]])
    out += "<p>Its discrete arrivals over a quarter of the direct's peak, within 50 ms: %s ms.</p>" % ", ".join("%.1f" % a for a in r["arrivals"])
    out += tab(["At each note you named, what the room adds (the render with the room less the render without it), dB", "Your ear", "Room, 5 to 50 ms, over the dry 0 to 50 ms", "Room, 0 to 5 ms", "With over without, first 30 ms"],
               [[E(q["note"]), q["ear"], "%+.1f" % q["room 5-50 ms over the dry 0-50"], "%+.1f" % q["room 0-5 ms over the dry 0-50"], "%+.1f" % q["on over off, first 30 ms"]] for q in r["adds"]])
    return out

W = {}
W["intro"] = """<p><b>From your answers to round 20.</b> Taking the room out made the knock way less noticeable at the audience, and helped nothing at the player. No other part
helped at either point. You now hear every up-a-tone clip as much less knocky, D4 included (round 19 you heard D4 knock), and that is noted as you said it. You hear no difference in the damper's bounce, so the base keeps it out and the question is closed.
So there seem to be two things: at the audience, the room makes the knock, or most of it; at the player, something none of the twelve parts removes.</p>"""
W["wroom"] = """<p><b>The audience: the room split.</b> Each clip is at the audience with one part of the room taken out, everything else the base, matched for loudness. Number 2 is round 20's "no room".
Which of 3 to 7 loses the knock as 2 did, and leaves the control (the last group) as it was?</p>"""
W["wfacts"] = """<p><b>What the room is, at the audience.</b> It is strong and early. Within 50 ms of a note its reflections carry about as much energy as the direct sound, in discrete arrivals at the times
below, any of which could read as a flam. <b>But this does not pick out the notes that knock.</b> The room adds as much or more at D5 (the control) as at C5. So a measure built on it
would again agree only on where. A check that agrees on where is not proof of what. No such measure is offered, and the ears decide which part of the room it is.</p>"""
W["wlad"] = """<p><b>The player: everything stripped, then put back.</b> Number 1 has all nine of round 20's parts out at once: the felt softened, no duplex, no room,
the trims flattened, no treble voicing table, no knock or thump, no direct string sound, no undamped treble, no thump split. Each step then puts one back. The last is the base. Is the knock there in number 1?
If it is, it lives in the core of the voice, the next section. If not, which step brings it back?</p>"""
W["wcore"] = """<p><b>The player: the voice's core, one change at a time</b> on the base: the hammer's mass, the felt's exponent, the board's radiation shaping, and the player's own treble
tilt and occlusion. The phantom partials end below G#3 and are not in these figures.</p>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty-one</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 21: the knock, the room and the voice</h1>
<p class="soft">The listening page for "Round 21 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built, and the base is round 20's to the bit, so there is no blind test.</p>
%(intro)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>At the audience:</b> which numbered part of the room loses the knock, as no room did? Does it leave the control as it was?</li>
<li><b>At the player, the ladder:</b> is the knock there with everything stripped (number 1)? If not, which number brings it back?</li>
<li><b>At the player, the core:</b> does any change lose it or make it weaker?</li>
</ol></div>
<h2>1. At the audience: the room, part by part</h2>
%(wroom)s
%(room)s
%(wfacts)s
%(facts)s
<h2>2. At the player: everything stripped, put back one at a time</h2>
%(wlad)s
%(ladder)s
<h2>3. At the player: the voice's core</h2>
%(wcore)s
%(core)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, room=section("rm", R["room"], "the audience"), facts=roomfacts(),
                                                               ladder=section("ld", R["ladder"], "the player"), core=section("co", R["core"], "the player")))
print("index.html")
