"""Round 22's listening page, from results22.json.

    python3 web/docs/listening/lead-over-bed/piano22/page22.py
"""
import html, json, os, random, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results22.json"))); M = R.get("measures", {}); CL = R.get("clips", {})
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
KEYS = list(range(60, 85))
def card(c, label=None, lvl=True):
    return ('<div class="clip proto"><div class="name">%s</div><audio controls preload="none" src="%s"></audio>%s</div>'
            % (E(label or c["label"]), c["audio"], ('<div class="lvl">%.1f LUFS, peak %.1f dBFS</div>' % (c["lufs"], c["peak"])) if lvl else ""))
def group(title, ids, labels, note=""):
    return '<h3>%s</h3>%s<div class="clips">%s</div>' % (E(title), ('<p class="soft">%s</p>' % E(note)) if note else "", "".join(card(CL[i], labels.get(i)) for i in ids if i in CL))
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
VERS = R["vers"]

def candidates():
    out = ""
    for fx, what in R["fix"]:
        for pt, pn in (("au", "the audience"), ("pl", "the player")):
            ids = ["cd-%s-%s-%s" % (fx, v, pt) for v, _, _ in VERS]
            out += group("%s, at %s" % (what.split(":")[0], pn), ids, {i: "%d. %s" % (n + 1, VERS[n][2]) for n, i in enumerate(ids)}, note=what.split(": ", 1)[1].capitalize() + ".")
    return out

def isolated():
    kt = M["kt"]; models = M["models"]; lab = {models[0]: "The base", models[1]: "The null: every key's knock C5's own"}
    lab.update({m: "Candidate " + VERS[i + 1][0] for i, m in enumerate(models[2:])})
    rows = []
    for m in models:
        for pt in ("pl", "au"):
            q = kt["%s|70|%s" % (m, pt)]
            rows.append(["%s, %s" % (lab[m], "player" if pt == "pl" else "audience")] + ["%+.1f" % x for x in q["over"]])
    out = tab(["The knock and thump on their own at mf (the render less the same without them), each key's first 100 ms over its six neighbours' median, dB"] + [nm(k) for k in KEYS], rows)
    rows = [["%s, %s" % (lab[m], "player" if pt == "pl" else "audience")] + ["%+.1f" % x for x in kt["%s|70|%s" % (m, pt)]["against_note"]] for m in models[:1] for pt in ("pl", "au")]
    out += tab(["... the same against the note's own sound, so a quiet note's thump counts as much as a loud one's"] + [nm(k) for k in KEYS], rows)
    rows = [["The keybed knock alone, %s" % ("player" if pt == "pl" else "audience")] + ["%+.1f" % x for x in kt["%s|70|%s" % (models[0], pt)]["knock_over"]] for pt in ("pl", "au")]
    out += tab(["... the keybed knock alone (the thump left in)"] + [nm(k) for k in KEYS], rows)
    c5 = kt["%s|70|pl" % models[0]]["c5"]
    out += "<p>At C5, mf, at the player, the first 100 ms: knock and thump %.1f dB, the keybed knock alone %.1f, the rest of the note %.1f.</p>" % tuple(c5)
    st = M.get("stripped")
    if st: out += tab(["With everything stripped (round 21's number 1): each key's first 10 ms and its body (0.2 to 0.4 s) over its neighbours', dB"] + [nm(k) for k in KEYS],
                      [["%s, %s" % (w, "player" if pt == "pl" else "audience")] + ["%+.1f" % x for x in st[pt][w]] for pt in ("pl", "au") for w in ("attack", "body")])
    t = M.get("tables")
    if t: out += tab(["The voicing tables near C5"] + [nm(int(k)) for k in t], [["Treble voicing, round 16 (dB)"] + ["%+.0f" % v["t16"] for v in t.values()], ["... re-fitted without the floor (c)"] + ["%+.0f" % v["t22"] for v in t.values()],
                                                                       ["Loudness trim at 80, the base"] + ["%+.0f" % v["n5"][1] for v in t.values()], ["... with c's voicing"] + ["%+.0f" % v["c22"][1] for v in t.values()]])
    return out

def blind():
    out, key = "", []
    for pt, pn, seed in (("pl", "the player", 5), ("au", "the audience", 11)):
        ids = {v: "bl-%s-%s" % (v, pt) for v in ("base", "c", "d")}
        rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq); cards = []
        for n, who in enumerate(seq):
            letter = "ABCD"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            src = os.path.join(HERE, c["audio"])
            if os.path.exists(src): shutil.copyfile(src, os.path.join(HERE, dst))   # (the sources are removed below, so a rebuild reuses the neutral copies)
            c["audio"] = dst
            cards.append(card(c, letter, lvl=False))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"base": "the base", "c": "c, the treble voicing without its floor", "d": "d, a and c"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

W = {}
W["intro"] = """<p><b>From your answers to round 21.</b> The room is ruled out: it makes the knock a little quieter, but the other notes too, so C5 still stands out. With everything stripped the
knock is faintly there. It then grows with every part put back, most of all with the per-key trims and, biggest, with the keybed knock and thump. None of the core changes moved it.</p>
<p><b>What the code says.</b> The reading sent with this round was that the per-key trims scale the keybed knock and thump. They do not, quite.</p>
<ul>
<li><b>The keybed knock</b> takes one level for the whole keyboard. Its per-key parts are its own: a mass falling up the keyboard, a shank resonance from A4, a tick, the keybed's twelve mode weights by position. No trim reaches it.</li>
<li><b>The thump</b> (the voice's own sound under 0.7 of its fundamental) takes the median of the seven trims around the key, not the key's own. At C5 that is about -1 dB, where C5's own trim is +7.</li>
<li><b>C5's own trim</b> lifts the rest of the voice, its attack included.</li>
</ul>
<p>So the two compound in what you hear, but not because one scales the other.</p>"""
W["wiso"] = """<p><b>The part you named, on its own.</b> The knock and thump alone (each render less the same render without them) by key, C4 to C6.</p>
<ul>
<li><b>The keybed knock is negligible:</b> about 20 dB under the thump.</li>
<li><b>The thump is not:</b> in C5's first 100 ms it stands only a few dB under the rest of the note.</li>
<li><b>It does not single C5 out.</b> C5's thump stands 2 to 3 dB over its neighbours', and more against its own note, but F#5's, C4's and C6's stand out more.</li>
<li><b>The null changes nothing:</b> giving every key C5's own knock moves almost nothing. The thump's shape by key comes from the board's drive, not from the knock's own parameters.</li>
</ul>
<p>So this measure agrees on the part, the thump, but not on the key: it does not say why C5. The ears decide. <p><b>The residue with everything stripped</b> (the last tables). C5's first 10 ms is level with its neighbours' (-0.4 dB at the player, +0.4 at the audience). Its body,
0.2 to 0.4 s on, stands 9.5 dB under theirs at the player (2.8 over at the audience). So what is left at the player may be a normal attack over a weak body, the imbalance round 19 found, rather than a louder attack.
C#5's body stands 9 to 17 dB under at both points. That is a reading, not a finding until your ear agrees.</p>"""
W["wcand"] = """<p><b>Four candidates, as ear tests beside the base</b>, each numbered and matched for loudness, the control last. Each candidate that changes the voicing has its own loudness fit:</p>
<ul>
<li>a: the thump's level is a smooth curve through every key's trim, so no key's own trim and no neighbour's reaches it.</li>
<li>b: as a, with the knock and thump 6 dB lower. It keeps a's voicing, since the thump sits under the fundamental.</li>
<li>c: the treble voicing re-fitted from round 16's table, by round 16's method, without the -15 dB floor that C5 and C#5 sat on.
<b>It did not do what it was meant to.</b> The idea was that C5 and C#5 would then need no large trim. Freed, the fit cut C5's treble further, to the new limit of -40 dB, and C#5's to -18.
C5's fundamental falls in a dip at the player, so its treble reads too bright against its own body, and a fit on that ratio keeps cutting. Its loudness fit then left up to 4.7 dB
(at velocity 40) uncorrected, where the base's leaves 1.6. It is offered because you asked for it. The tables at the end show both voicings.</li>
<li>d: a and c together.</li>
</ul>
<p>No test bound or check was changed.</p>"""
W["wblind"] = """<p>c and d change the sound across the keyboard, so they are also heard blind on the phrase, which is not a knock fixture: the base, c and d, one of them twice, matched for loudness, in orders that differ between the points.</p>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty-two</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 22: the thump, and four ways to quiet C5</h1>
<p class="soft">The listening page for "Round 22 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built into the base.</p>
%(intro)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Which of 2 to 5 takes the knock out of C5</b> (and C#5) in the first three groups, and leaves the control as it was?</li>
<li><b>Blind:</b> which do you prefer on the phrase, at each point?</li>
</ol></div>
<h2>The candidates</h2>
%(wcand)s
%(cand)s
<h2>Blind: the base, c and d</h2>
%(wblind)s
%(blind)s
<h2>The knock and thump on their own</h2>
%(wiso)s
%(iso)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, cand=candidates(), blind=blind(), iso=isolated()))
for f in os.listdir(os.path.join(HERE, "audio")):   # the blind's sources, once copied to neutral names: every file on disk is on the page
    if f.startswith("bl-"): os.remove(os.path.join(HERE, "audio", f))
print("index.html")
