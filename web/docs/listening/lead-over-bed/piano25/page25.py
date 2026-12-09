"""Round 25's listening page, from results25.json and bite25.json (and round 24's diag24.json, summary readings only, for the diagnosis).

    python3 web/docs/listening/lead-over-bed/piano25/page25.py
"""
import html, json, os, random, shutil
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results25.json"))); CL = R["clips"]; ME = R["measures"]; D = ME["diag"]; P = ME["part"]
BT = json.load(open(os.path.join(HERE, "bite25.json"))); DG = json.load(open(os.path.join(LOB, "piano24", "diag24.json"))); W = json.load(open(os.path.join(HERE, "words25.json")))
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
PTS = (("au", "the audience"), ("pl", "the player")); VERS = R["vers"]; VN = {v: lab for v, _, lab in VERS}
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
FIXN = {"scan": "The chromatic scan, G3 to C7 at mf", "run": "A4, B4, C5, C#5, D5", "mid": "The mid figure (C4 E4 G4 C5)", "top": "The top figure (C5 E5 G5 C6)"}

def ear():
    out = ""
    for fx in ("scan", "run", "mid", "top"):
        for pt, pn in PTS:
            n = num(); ids = ["%s-%s-%s" % (fx, v, pt) for v, _, _ in VERS]
            out += group("%d. %s, at %s" % (n, FIXN[fx], pn), ids, {i: "%d.%d %s" % (n, j + 1, VERS[j][2]) for j, i in enumerate(ids)})
            if fx == "scan" and pt == "pl": out += '<p class="soft">The scan\'s note times, from the start: %s.</p>' % E("; ".join("%s %.1f s" % (k, t) for k, t in R["scan"]))
    return out

def blind():
    out, key = "", []; names = {"base": "the base", "t20": "the new thump at -20", "t20b1": "the new thump at -20 with the sympathetic ring off"}
    for fx, fn in (("ph", "the phrase"), ("ch", "the four chords, pedalled")):
        for pt, pn, seed in (("pl", "the player", 53 if fx == "ph" else 61), ("au", "the audience", 59 if fx == "ph" else 67)):
            ids = {v: "bl-%s-%s-%s" % (fx, v, pt) for v in names}
            rnd = random.Random(seed); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq); cards = []
            for n, who in enumerate(seq):
                letter = "ABCD"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s-%s.mp3" % (fx, pt, letter.lower())
                src = os.path.join(HERE, c["audio"])
                if os.path.exists(src): shutil.copyfile(src, os.path.join(HERE, dst))   # (the sources are removed below, so a rebuild reuses the neutral copies)
                c["audio"] = dst; cards.append(card(c, letter, lvl=False)); key.append("%s, %s, %s: %s" % (fn.capitalize(), pn, letter, names[who]))
            out += '<h3>%s</h3><div class="clips">%s</div>' % (E("%d. Blind, %s, at %s" % (num(), fn, pn)), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

def thump_tables():
    K = list(range(55, 97)); REG = [("G3 to F#4", 55, 66), ("G4 to E5", 67, 76), ("F5 to C6", 77, 84), ("C#6 to C7", 85, 96)]
    f = lambda r: r["bands"][0]["p30_db"] - r["bands"][1]["p30_db"]; real = np.array([f(DG["real"]["%d|mf" % k]) for k in K])
    rows = [["The Iowa Steinway (round 24's readings)"] + ["%+.0f" % np.median([f(DG["real"]["%d|mf" % k]) for k in K if a <= k <= b]) for _, a, b in REG] + ["%+.1f" % (12 * np.polyfit(K, real, 1)[0]), "", ""]]
    for v, _, lab in VERS:
        if v in ("b1", "b2"): continue
        for pt, pn in (("pl", "player"), ("au", "audience")):
            o = np.array([f(D["%s|%s|%d|70" % (v, pt, k)]) for k in K]); ex = o - real
            rows.append(["%s, %s" % (lab, pn)] + ["%+.0f" % np.median([o[i] for i, k in enumerate(K) if a <= k <= b]) for _, a, b in REG] + ["%+.1f" % (12 * np.polyfit(K, o, 1)[0]), "%+.0f (%s)" % (ex.max(), nm(K[int(np.argmax(ex))])), "%+.0f / %+.0f / %+.0f" % (o[K.index(70)], o[K.index(71)], o[K.index(72)])])
    out = tab(["mf: the low band (under 0.7 f0) against the partials, first 30 ms, dB (the median over each stretch)"] + [r[0] for r in REG] + ["Rise per octave", "Worst over the Steinway", "A#4 / B4 / C5"], rows)
    rows = []
    for db, g in R["ladder"]:
        for pt, pn in (("pl", "player"), ("au", "audience")):
            rows.append(["Rung %d, %s (gain %.3f)" % (db, pn, g)] + ["%+.1f" % np.median([P["%s|%d|%d|%g" % (pt, k, vel, g)] for k in range(67, 77)]) for vel in (35, 70, 110)])
    out += tab(["The new thump on its own against the string's loudest 5 ms, G4 to E5 (median), dB", "pp", "mf", "ff"], rows)
    nl = ME["nulls"]
    out += '<p class="soft">The nulls: the bank at nought is the old thump at -400 dB to the bit (largest difference %.1f); the bank doubled moves its part %+.2f dB; the bank\'s loudest under 400 Hz is %.0f Hz at C4 and %.0f Hz at C6, the same whatever the key.</p>' % (
        nl["the bank at nought is the old thump at -400 dB, C5: largest difference"], nl["the bank doubled: its part moves, dB"], *nl["the bank's own peak under 400 Hz at C4 and at C6, Hz (the same whatever the key)"])
    return out

def bite_tables():
    rows = [[v["name"]] + ["%.0f / %.0f / %.0f" % (v[pt]["rise_med"], v[pt]["rise_max"], v[pt]["centre_med"]) for pt in ("pl", "au")] for v in BT["versions"]]
    out = tab(["Over 2 kHz, G4 to E5 at mf: first within 6 dB of its loudest (median / worst), and its energy's centre, ms", "Player", "Audience"], rows)
    out += '<p class="soft">The Iowa Steinway: about 2 to 3 ms, its centre 24 ms (round 24). The voice alone, before anything the render adds: %s.</p>' % E(", ".join("%s %.0f ms" % (nm(int(k)), v[0]) for k, v in BT["voice"].items()))
    out += tab(["The board's modes", "Modes", "Loss factor (median)", "Build-up, 1/(pi f eta), ms (median)"], [["%d to %d Hz" % (b[0], b[1]), "%d" % b[2], "%.4f" % b[3], "%.1f" % b[4]] for b in BT["board"]])
    return out

ea, bl, tt, bt = ear(), blind(), thump_tables(), bite_tables()
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twenty-five</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 25: the thump rebuilt, and why the bite comes late</h1>
<p class="soft">The listening page for "Round 25 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built into the base.</p>
%(intro)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Groups 1 to 8: does the new thump take the knock away</b>, around A#4 to C5 in the scan (15.5 to 17.5 s) and in the run and figures? At which rung, 25, 20, 15 or 10 dB under the string's onset (x.2 to x.5)?</li>
<li><b>Is the knock now its right kind</b>, low and short like the real one, or does something else knock? x.9 also lowers the keybed knock: does that finish it?</li>
<li><b>The bite (x.6, x.7):</b> with the sympathetic ring off, or the ring and the room off, does the attack sound more like a struck string? Is the ring missed?</li>
<li><b>Groups 9 to 12, blind:</b> which do you prefer on the phrase and the chords?</li>
</ol></div>
<h2>The ear tests</h2>
%(wear)s
%(ear)s
<h2>Blind: the base, the new thump, and the new thump without the ring</h2>
%(wblind)s
%(blind)s
<h2>1. The thump rebuilt</h2>
%(wthump)s
%(tt)s
<h2>2. Why the bite comes late</h2>
%(wbite)s
%(bt)s
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(W, css=CSS, ear=ea, blind=bl, tt=tt, bt=bt))
for f in os.listdir(os.path.join(HERE, "audio")):   # the blind's sources, once copied to neutral names: every file on disk is on the page
    if f.startswith("bl-"): os.remove(os.path.join(HERE, "audio", f))
print("index.html")
