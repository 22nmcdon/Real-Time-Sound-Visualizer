"""Round 23's listening page, from results23.json.

    python3 web/docs/listening/lead-over-bed/piano23/page23.py
"""
import html, json, os, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results23.json"))); M = R.get("measures", {}); CL = R.get("clips", {})
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
PTS = (("au", "the audience"), ("pl", "the player"))
def card(c, label=None, lvl=True):
    return ('<div class="clip proto"><div class="name">%s</div><audio controls preload="none" src="%s"></audio>%s</div>'
            % (E(label or c["label"]), c["audio"], ('<div class="lvl">%.1f LUFS, peak %.1f dBFS</div>' % (c["lufs"], c["peak"])) if lvl else ""))
def group(title, ids, labels, note=""):
    return '<h3>%s</h3>%s<div class="clips">%s</div>' % (E(title), ('<p class="soft">%s</p>' % E(note)) if note else "", "".join(card(CL[i], labels.get(i)) for i in ids if i in CL))
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
N = [0]
def num(): N[0] += 1; return N[0]

def swap():
    out = ""
    for fx, what in (("alone", "alone, at mf"), ("mid", "last in the mid figure"), ("top", "first in the top figure")):
        for pt, pn in PTS:
            ids = ["sw-C5-%s-as-%s" % (fx, pt), "sw-C5-%s-gr-%s" % (fx, pt), "sw-D5-%s-as-%s" % (fx, pt), "sw-D5-%s-gr-%s" % (fx, pt)]
            n = num(); lab = {ids[0]: "%d.1 C5 as it is" % n, ids[1]: "%d.2 C5 with D5's onset" % n, ids[2]: "%d.3 D5 as it is (the control)" % n, ids[3]: "%d.4 D5 with C5's onset" % n}
            out += group("%d. C5 and D5 %s, at %s" % (n, what, pn), ids, lab, note={"alone": "Each note alone, down at 0.30 s.", "mid": "C5 is the figure's last note (down at 1.08 s); D5's figure is the same up a tone.",
                                                                                     "top": "C5 is the figure's first note (down at 0.00 s); D5's figure is the same up a tone."}[fx])
    ck = M["swap_clicks"]
    out += tab(["Clicks found (round 7's detector, every / fast broadband)", "As it is", "Grafted"],
               [[k, "%d / %d" % (v["as"]["every"], v["as"]["fast_broadband"]), "%d / %d" % (v["graft"]["every"], v["graft"]["fast_broadband"])] for k, v in ck.items()])
    return out

def body():
    out = ""
    for fx, nme, what in (("mid", "the mid figure", "C5 is the last note, down at 1.08 s."), ("top", "the top figure", "C5 is the first note, down at 0.00 s."),
                          ("run", "A4, B4, C5, C#5, D5", "C5 is down at 0.80 s, C#5 at 1.20 s."), ("ctl", "the control: the top figure up a tone", "Nothing here is raised: all four should sound the same.")):
        for pt, pn in PTS:
            n = num(); ids = ["bd-%s-%d-%s" % (fx, db, pt) for db in (0, 3, 6, 9)]
            out += group("%d. %s, at %s" % (n, nme[0].upper() + nme[1:], pn), ids, {i: "%d.%d %s" % (n, j + 1, ("As it is" if j == 0 else "Body +%d dB" % (3 * j))) for j, i in enumerate(ids)}, note=what)
    return out

def smooth():
    out = ""
    for fx, nme in (("mid", "the mid figure (C5 last)"), ("top", "the top figure (C5 first)"), ("run", "A4, B4, C5, C#5, D5"), ("ctl", "the control: the top figure up a tone")):
        for pt, pn in PTS:
            n = num(); ids = ["sm-%s-%s-%s" % (fx, v, pt) for v in ("base", "s", "sm")]
            out += group("%d. %s, at %s" % (n, nme[0].upper() + nme[1:], pn), ids, {ids[0]: "%d.1 As it is" % n, ids[1]: "%d.2 Voicing smoothed" % n, ids[2]: "%d.3 Voicing and trims smoothed" % n})
    t = M["tables"]; ks = sorted(int(k) for k in t["tone_t16"]); near = [k for k in ks if 60 <= k <= 84]
    out += tab(["The treble voicing, dB"] + [nm(k) for k in near], [["Round 16 (the base)"] + ["%+.1f" % t["tone_t16"][str(k)] for k in near], ["Smoothed"] + ["%+.1f" % t["tone_s23"][str(k)] for k in near],
                                                               ["Moved"] + ["%+.1f" % (t["tone_s23"][str(k)] - t["tone_t16"][str(k)]) for k in near]])
    vk = sorted(int(k) for k in t["vt_n5"]); vn = [k for k in vk if 60 <= k <= 84]
    out += tab(["The loudness trim at velocity 80, dB"] + [nm(k) for k in vn], [["The base"] + ["%+.1f" % t["vt_n5"][str(k)] for k in vn], ["Fitted again on the smoothed voicing"] + ["%+.1f" % t["vt_s23"][str(k)] for k in vn],
                                                                          ["... smoothed too"] + ["%+.1f" % t["vt_s23m"][str(k)] for k in vn]])
    return out

def blind():
    out, key = "", []
    names = {"base": "the base", "s": "the voicing smoothed", "sm": "the voicing and the trims smoothed"}
    for fx, fn in (("ph", "the phrase"), ("ch", "the four chords, pedalled")):
        for pt, pn, seed in (("pl", "the player", 7 if fx == "ph" else 19), ("au", "the audience", 13 if fx == "ph" else 23)):
            ids = {v: "bl-%s-%s-%s" % (fx, v, pt) for v in names}
            rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq); cards = []
            for n, who in enumerate(seq):
                letter = "ABCD"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s-%s.mp3" % (fx, pt, letter.lower())
                src = os.path.join(HERE, c["audio"])
                if os.path.exists(src): shutil.copyfile(src, os.path.join(HERE, dst))   # (the sources are removed below, so a rebuild reuses the neutral copies)
                c["audio"] = dst; cards.append(card(c, letter, lvl=False))
                key.append("%s, %s, %s: %s" % (fn.capitalize(), pn, letter, names[who]))
            out += '<h3>%s</h3><div class="clips">%s</div>' % (E("%d. Blind, %s, at %s" % (num(), fn, pn)), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

W = json.load(open(os.path.join(HERE, "words23.json")))
sw, bd, sm, bl = swap(), body(), smooth(), blind()
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty-three</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 23: the onset or the body?</h1>
<p class="soft">The listening page for "Round 23 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built into the base.</p>
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Groups 1 to 6: does the knock follow the onset?</b> If it moves to D5 with C5's onset (x.4) and leaves C5 with D5's (x.2), it is in the first 30 ms. If it stays with C5, it is in the body.</li>
<li><b>Groups 7 to 14: does filling C5's body take the knock away?</b> If so, at which of +3, +6 and +9 dB? Groups 13 and 14 are the control and should not change.</li>
<li><b>Groups 15 to 22: does the smoothed voicing</b> change the knock, or anything else you hear?</li>
<li><b>Groups 23 to 26, blind:</b> which do you prefer on the phrase and on the chords, at each point? Is any of them the same as another to you?</li>
</ol></div>
%(intro)s
<h2>1. Swap the onsets</h2>
%(wswap)s
%(swap)s
<h2>2. Fill the hollow</h2>
%(wbody)s
%(body)s
<h2>3. Smooth the voicing</h2>
%(wsmooth)s
%(smooth)s
<h2>Blind: the base and the two smoothings</h2>
%(wblind)s
%(blind)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, swap=sw, body=bd, smooth=sm, blind=bl))
for f in os.listdir(os.path.join(HERE, "audio")):   # the blind's sources, once copied to neutral names: every file on disk is on the page
    if f.startswith("bl-"): os.remove(os.path.join(HERE, "audio", f))
print("index.html")
