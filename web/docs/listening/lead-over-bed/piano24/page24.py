"""Round 24's listening page, from results24.json, measure24.json, split24.json and cands24_reads.json.

    python3 web/docs/listening/lead-over-bed/piano24/page24.py
"""
import html, json, os, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results24.json"))); CL = R["clips"]
MS = json.load(open(os.path.join(HERE, "measure24.json"))); RD = MS["reads"]; SP = json.load(open(os.path.join(HERE, "split24.json")))
CR = json.load(open(os.path.join(HERE, "cands24_reads.json"))); W = json.load(open(os.path.join(HERE, "words24.json")))
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
KEYS = MS["keys"]; PTS = (("au", "the audience", "+mic=audR"), ("pl", "the player", ""))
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
FIXN = {"run": "A4, B4, C5, C#5, D5", "mid": "The mid figure (C4 E4 G4 C5)", "top": "The top figure (C5 E5 G5 C6)"}

def scan():
    out = ""
    for pt, pn, _ in PTS:
        out += group("%d. The chromatic scan, G3 to C7, at %s" % (num(), pn), ["scan-%s" % pt], {"scan-%s" % pt: "G3 to C7, each alone at mf"})
    out += '<p class="soft">Each note is held 0.5 s, one a second. The times, from the start: %s.</p>' % E("; ".join("%s %.1f s" % (k, t) for k, t in R["scan"]))
    return out

def part_a():
    out = ""
    for fx in ("run", "mid", "top"):
        for pt, pn, _ in PTS:
            n = num(); ids = ["a-%s-%d-%s" % (fx, db, pt) for db in (0, 3, 6, 9)]
            out += group("%d. %s, at %s" % (n, FIXN[fx], pn), ids, {i: "%d.%d %s" % (n, j + 1, "As it is" if j == 0 else "Every onset -%d dB" % (3 * j)) for j, i in enumerate(ids)})
    return out

def part_b():
    out = ""; ear = [c for c in R["cands"] if not c.get("blind_only")]
    for fx in ("run", "mid", "top"):
        for pt, pn, _ in PTS:
            n = num(); ids = ["a-%s-0-%s" % (fx, pt)] + ["b-%s-%s-%s" % (fx, c["id"], pt) for c in ear]
            lab = {ids[0]: "%d.1 As it is" % n}; lab.update({ids[j + 1]: "%d.%d %s" % (n, j + 2, c["label"]) for j, c in enumerate(ear)})
            out += group("%d. %s, at %s" % (n, FIXN[fx], pn), ids, lab)
    return out

def blind():
    out, key = "", []; bl = [c for c in R["cands"] if c.get("blind")]
    names = {"base": "the base"}; names.update({c["id"]: c["label"][0].lower() + c["label"][1:] for c in bl}); names["all"] = "(b)'s three together"; names["a6"] = "every onset -6 dB"
    for fx, fn in (("ph", "the phrase"), ("ch", "the four chords, pedalled")):
        for pt, pn, seed in (("pl", "the player", 31 if fx == "ph" else 41), ("au", "the audience", 37 if fx == "ph" else 43)):
            ids = {v: "bl-%s-%s-%s" % (fx, v, pt) for v in names}
            rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq); cards = []
            for n, who in enumerate(seq):
                letter = "ABCD"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s-%s.mp3" % (fx, pt, letter.lower())
                src = os.path.join(HERE, c["audio"])
                if os.path.exists(src): shutil.copyfile(src, os.path.join(HERE, dst))   # (the sources are removed below, so a rebuild reuses the neutral copies)
                c["audio"] = dst; cards.append(card(c, letter, lvl=False)); key.append("%s, %s, %s: %s" % (fn.capitalize(), pn, letter, names[who]))
            out += '<h3>%s</h3><div class="clips">%s</div>' % (E("%d. Blind, %s, at %s" % (num(), fn, pn)), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

def measures():
    out = ""
    for pt, pn, mic in PTS[::-1]:
        rows = []
        for vn, v in MS["vels"].items():
            g = lambda part, q: [RD["r24%s|%d|%d" % (mic, k, v)][part][q] for k in KEYS]
            rows += [["%s: the thump, first 100 ms" % vn] + ["%+.1f" % x for x in g("thump", "e100_vs_string")],
                     ["%s: ... its part under 0.7 f0" % vn] + ["%+.1f" % SP["%s|%d|%d" % (mic, k, v)]["under_vs_string"] for k in KEYS],
                     ["%s: the keybed knock, loudest 5 ms" % vn] + ["%+.1f" % x for x in g("knock", "peak5_vs_string")],
                     ["%s: the knock's start after the string's, ms" % vn] + ["%+.0f" % x for x in g("knock", "first_vs_string_ms")],
                     ["%s: the string's first 100 ms, dB" % vn] + ["%.1f" % x for x in g("string", "e100_db")]]
        out += tab(["At %s: each part against the string's onset, dB (the knock's loudest 5 ms against the string's)" % pn] + [nm(k) for k in KEYS], rows)
    for pt, pn, mic in PTS[::-1]:
        rows = [["%s: the thump's centroid" % vn] + ["%.0f" % RD["r24%s|%d|%d" % (mic, k, v)]["thump"]["centroid_hz"] for k in KEYS] for vn, v in MS["vels"].items()]
        rows += [["%s: the knock's centroid" % vn] + ["%.0f" % RD["r24%s|%d|%d" % (mic, k, v)]["knock"]["centroid_hz"] for k in KEYS] for vn, v in MS["vels"].items()]
        out += tab(["At %s: spectrum, Hz (the first 100 ms)" % pn] + [nm(k) for k in KEYS], rows)
    nl = MS["nulls"]
    out += tab(["The nulls", "Knock moved, dB", "Thump moved, dB"], [[k, "%+.2f" % v["knock"], "%+.2f" % v["thump"]] for k, v in nl.items() if isinstance(v, dict)])
    off = [v for k, v in nl.items() if not isinstance(v, dict)][0]
    out += '<p class="soft">Switched off, the knock and thump read %.0f and %.0f dB (nothing). The split at 0.7 f0: a sine at 0.4 f0 added to the thump raises its under part %.1f dB, one at f0 its over part %.1f dB and its under part %.2f dB.</p>' % (off[0], off[1], SP["null"]["0.4 f0 sine raises under, dB"], SP["null"]["f0 sine raises over, dB"], SP["null"]["f0 sine raises under, dB"])
    out += tab(["The hammer's contact time, ms (the probe)", "pp", "mf", "ff"], [[k] + v for k, v in W["contacts"].items()])
    rows = []
    for c, part, q, f, lab in (("+kk=-2.69", "knock", "peak5_vs_string", "%+.1f", "The knock 11 dB lower: its loudest 5 ms against the string's"), ("+kkt24", "knock", "first_vs_string_ms", "%+.0f", "The knock's timing: its start after the string's, ms"),
                               ("+thumplp24=330", "thump", "centroid_hz", "%.0f", "The thump under 330 Hz: its centroid, Hz"), ("+thumplp24=330", "thump", "e100_vs_string", "%+.1f", "... its level, first 100 ms")):
        for vn, v in MS["vels"].items():
            rows.append(["%s, %s, player" % (lab, vn)] + [(f % RD["r24|%d|%d" % (k, v)][part][q]) + " &rarr; " + (f % CR["r24%s|%d|%d" % (c, k, v)][part][q]) for k in KEYS])
    out += tab(["(b)'s candidates read again (as it is &rarr; the candidate)"] + [nm(k) for k in KEYS], rows)
    return out

sc, a, b, bl, me = scan(), part_a(), part_b(), blind(), measures()
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty-four</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 24: the knock in every note's onset</h1>
<p class="soft">The listening page for "Round 24 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built into the base.</p>
%(intro)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Groups 1 and 2, the scan:</b> where does the knock start, and where does it stop? The note times are under the clips.</li>
<li><b>Groups 3 to 8:</b> with every onset lowered, at -3, -6 or -9 dB, is the knock quiet enough, and does the piano still strike?</li>
<li><b>Groups 9 to 14:</b> which of the three changes to the onset's kind moves the knock towards the kind you heard on a real piano? Or all three together?</li>
<li><b>Groups 15 to 18, blind:</b> which do you prefer on the phrase and the chords, at each point?</li>
</ol></div>
<h2>The scan</h2>
%(scan)s
<h2>(a) The onset lowered on every key</h2>
%(wa)s
%(a)s
<h2>(b) The onset's kind</h2>
%(wb)s
%(b)s
<h2>Blind: the base, (a) at -6 dB and (b) together</h2>
%(wblind)s
%(blind)s
<h2>What the literature gives, and ours against it</h2>
%(wresearch)s
%(me)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, scan=sc, a=a, b=b, blind=bl, me=me))
for f in os.listdir(os.path.join(HERE, "audio")):   # the blind's sources, once copied to neutral names: every file on disk is on the page
    if f.startswith("bl-"): os.remove(os.path.join(HERE, "audio", f))
print("index.html")
