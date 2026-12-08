"""Round 15's listening page, from results15.json and anchor15.json (its words in words15.py, their numbers read from them).

    python3 web/docs/listening/lead-over-bed/piano15/page15.py     # index.html (parts not yet measured say so)
"""
import html, json, os, random, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results15.json"))) if os.path.exists(os.path.join(HERE, "results15.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
import words15
W = words15.words(R)
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NAMES[k % 12] + str(k // 12 - 1)

def card(c, cls, label=None, note=""):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS%s</div></div>' % (cls, E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"], note))
def group(title, ids, labels=None, best=None, notes=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if best and best in i else "proto", label=(labels or {}).get(i), note=(notes or {}).get(i, "")) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
RUNGS = R.get("rungs", []); MINUS = R.get("minus", []); LAB = {nm_: lab for nm_, _, lab in RUNGS + MINUS}; LAB["r13"] = "Round 13's best"

def blind():
    """Round 13's, 14's and 15's best at each point, one of them twice (chosen by the page's seed, not said), under letters, matched for
    loudness, the files copied to neutral names and their level lines left off; the key closed at the end."""
    out, key = "", []
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        ids = {"r13": "bl-r13-%s-ph" % pt, "b15": "la-b15-%s-ph" % pt, "k5": "la-k5-%s-ph" % pt}
        if not all(i in CL for i in ids.values()): return PENDING
        rnd = random.Random(1515 + ord(pt[0])); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq)
        cards = []
        for n, who in enumerate(seq):
            letter = "ABCD"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(re.sub(r'<div class="lvl">[^<]*</div>', "", card(c, "proto", label=letter).replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"r13": "round 13's best", "b15": "round 14's best", "k5": "round 15's best"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)
def anchors():
    """The owner's comparison: the best at three brightness anchors, nothing else changed, matched for loudness, under letters."""
    out, key = "", []
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        ids = {lab: "an-%s-%s" % (lab, pt) for lab in ("r14", "mid", "r13")}
        if not all(i in CL for i in ids.values()): return PENDING
        seq = sorted(ids); random.Random(77 + ord(pt[0])).shuffle(seq); cards = []
        for n, who in enumerate(seq):
            letter = "XYZ"[n]; c = dict(CL[ids[who]]); dst = "audio/anchor-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(re.sub(r'<div class="lvl">[^<]*</div>', "", card(c, "proto", label=letter).replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"r14": "round 14's brightness", "mid": "halfway (the best)", "r13": "round 13's brightness"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("The anchor by ear, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)
def ladder():
    if not CL: return PENDING
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Up the ladder at %s: %s" % (pn, t), ["la-%s-%s-%s" % (n, pt, k) for n, _, _ in RUNGS], {"la-%s-%s-%s" % (n, pt, k): LAB[n] for n, _, _ in RUNGS}, best="k5")
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf")):
            ids = ["la-k5-%s-%s" % (pt, k)] + ["la-%s-%s-%s" % (n, pt, k) for n, _, _ in MINUS]
            out += group("The best with each change taken out, at %s: %s" % (pn, t), ids, dict([("la-k5-%s-%s" % (pt, k), "The best")] + [("la-%s-%s-%s" % (n, pt, k), LAB[n]) for n, _, _ in MINUS]), best="k5")
    return out
def velocity():
    vs = M.get("vel_share40"); g = M.get("growth")
    if not vs or not g: return PENDING
    bv = {"low": "C3", "mid": "C4", "top": "C5"}; out = ""; bivib = {"C3": (-39.1, -20.8), "C4": (-40.1, -22.1), "C5": (-34.6, -18.7)}
    for reg in ("low", "mid", "top"):
        ids, notes = [], {}
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for n in ("r14", "best"):
                cid = "vel-%s-%s-%s" % (n, reg, dyn); ids.append(cid); ref = {45: bivib[bv[reg]][0], 100: bivib[bv[reg]][1]}.get(v)
                notes[cid] = "<br>its root alone over 2 kHz from 40 ms: <b>%.1f dB</b>%s" % (vs[cid], (" (BiVib %.1f)" % ref) if ref is not None else "")
        out += group("The %s register: pp, mf and ff, round 14's best and round 15's (at the player, each at its own loudness)" % reg, ids, notes=notes)
    return out
def change1():
    b = M.get("brightness"); d = M.get("r14_darkening"); g = M.get("growth")
    if not (b and d and g): return PENDING
    r14lab = {"b14": "Round 13's best", "h1": "Round 14: + the lighter hammer", "h2": "+ the treble even (near-bridge board, stretch, voicing)", "h3": "+ the room and mono: round 14's best"}
    t0 = tab(["How round 14 darkened the mf phrase: share over 2 kHz (dB) / centroid (Hz)", "Phrase, player", "Middle, player", "Phrase, audience", "Middle, audience"],
             [[E(r14lab[n])] + ["%.1f / %.0f" % tuple(d[n][pt][w]) for pt in ("player", "audience") for w in ("phrase", "middle")] for n in ("b14", "h1", "h2", "h3")])
    t1 = tab(["Round 15, rung by rung: share over 2 kHz (dB) / centroid (Hz)", "Phrase, player", "Middle, player", "Phrase, audience", "Middle, audience"],
             [[E(LAB.get(n, n))] + ["%.1f / %.0f" % tuple(b[n][pt][w]) for pt in ("player", "audience") for w in ("phrase", "middle")] for n in b])
    gd = M.get("growth_dist", {})
    rows = [["BiVib (from 40 ms)", "-39.1 / -20.8 (+18.3)", "-40.1 / -22.1 (+18.0)", "-34.6 / -18.7 (+15.9)"]]
    rows += [[E(LAB[n])] + ["%.1f / %.1f (%+.1f)" % (g[n][k][0], g[n][k][1], g[n][k][1] - g[n][k][0]) for k in ("C3", "C4", "C5")] for n in g]
    t2 = tab(["At the player, the share over 2 kHz from 40 ms, velocity 45 / 100 (growth)", "C3", "C4", "C5"], rows)
    t3 = tab(["Each key's growth, C3 to B5, dB", "10th", "25th", "Median", "75th", "90th"], [[k] + ["%.1f" % np.percentile(v, q) for q in (10, 25, 50, 75, 90)] for k, v in
             (("BiVib", gd.get("bivib", [0])), ("Round 14's best", gd.get("b15", [0])), ("Round 15's best", gd.get("k5", [0])))]) if gd else ""
    nb = M.get("neighbours", {})
    t4 = tab(["Neighbouring steps of the share over 2 kHz at 70, C3 to B5, dB: median / 95th / worst", "The board", "The player", "The audience"],
             [["BiVib (the bench, 67)", "-", "%.1f / %.1f / %.1f" % (nb["bivib"]["median"], nb["bivib"]["p95"], nb["bivib"]["max"]), "-"]] +
             [[E(LAB[n])] + ["%.1f / %.1f / %.1f" % (nb["%s %s" % (n, p)]["median"], nb["%s %s" % (n, p)]["p95"], nb["%s %s" % (n, p)]["max"]) for p in ("board", "player", "audience")] for n in ("b15", "k1", "k5") if "%s board" % n in nb]) if nb else ""
    return t0 + t1 + t2 + t3 + t4
def change2():
    t = M.get("tilt")
    if not t: return PENDING
    return tab(["The phrase against its 1 kHz, dB", "Player 2 / 4 / 8 kHz", "Audience 2 / 4 / 8 kHz", "Player less audience at 4 kHz (the research: -5 to -12)"],
               [[E(LAB.get(n, n))] + [" / ".join("%.1f" % x for x in v["player"]), " / ".join("%.1f" % x for x in v["audience"]), "%+.1f" % (v["player"][1] - v["audience"][1])] for n, v in t.items()])
def change3():
    th = M.get("thump"); ka = M.get("knock_alone")
    if not th: return PENDING
    kk = list(range(48, 97)); rows = []
    for n, v in th.items():
        v = np.array(v); st = np.abs(np.diff(v)); d = v - np.convolve(v, np.ones(5) / 5, mode="same")
        rows.append([E(LAB.get(n, n)), "%.1f / %.1f / %.1f" % (np.median(st), np.percentile(st, 95), st.max()), "%+.1f at %s" % (d[2:-2].max(), nm(kk[2 + int(np.argmax(d[2:-2]))])), "%.1f" % v[72 - 48], "%.1f / %.1f" % (v[71 - 48], v[73 - 48])])
    t = tab(["The attack's thump: its energy under 0.8 of the key's fundamental in its first 30 ms, against all of it, C3 to C7 at 70", "Steps: median / 95th / worst, dB", "The most over its neighbours", "C5", "B4 / C#5"], rows)
    ta = M.get("thump_abs")
    if ta:
        rows = []
        for n, v in ta.items():
            v = np.array(v); st = np.abs(np.diff(v)); d = v - np.convolve(v, np.ones(5) / 5, mode="same")
            rows.append([E(LAB.get(n, n)), "%.1f / %.1f / %.1f" % (np.median(st), np.percentile(st, 95), st.max()), "%+.1f at %s" % (d[2:-2].max(), nm(kk[2 + int(np.argmax(d[2:-2]))])), "%.1f" % (v[72 - 48] - 0.5 * (v[71 - 48] + v[73 - 48])), "%.1f" % (v[84 - 48] - 0.5 * (v[83 - 48] + v[85 - 48]))])
        t += tab(["The thump's own level (every key voiced to one loudness: what the ear sets beside its neighbours'), C3 to C7 at 70", "Steps: median / 95th / worst, dB", "The most over its neighbours", "C5 over B4 and C#5", "C6 over B5 and C#6"], rows)
    if ka:
        st = np.abs(np.diff(ka)); t += "<p>The knock alone (no room), key to key at 100: steps %.1f dB at the median, %.1f at the 95th, %.1f at worst.</p>" % (np.median(st), np.percentile(st, 95), st.max())
    return t
def change4():
    rm = M.get("room")
    if not rm: return PENDING
    return tab(["The studio's tail, 20 to 80 ms", "Colour SD, dB (F7: 2 or less)", "Coherence <200 Hz / >1 kHz (F7: 0.7+ / 0.2-)"],
               [["%s rate, %s" % (k.split()[0].capitalize(), k.split()[1]), "%.1f" % v["colour_sd"], "%.2f / %.2f" % (v["ic_low"], v["ic_high"])] for k, v in rm.items()])
def change5():
    le = M.get("lehtonen")
    if not le: return PENDING
    out = group("The phrase, pedalled as a pianist would", ["pd-ph-dry", "pd-ph-ped", "pd-ph-ped-r14"])
    out += group("A legato line: pedal up, half, down", ["pd-leg-none", "pd-leg-half", "pd-leg-full"])
    out += group("Una corda against normal", ["pd-uc-normal", "pd-uc-soft"])
    out += group("Sostenuto: a bass octave held under staccato", ["pd-sost-off", "pd-sost-on"])
    out += tab(["Lehtonen et al. 2007: held 8 s at 80, pedal up against down, T60, s (the middle +2 to 5 s; bass and treble under 10 per cent)"] + [nm(int(k)) for k in le],
               [["Up / down (change)"] + ["%.1f / %.1f (%+.1f, %+.0f%%)" % (v["off"], v["on"], v["on"] - v["off"], 100 * (v["on"] - v["off"]) / v["off"]) for v in le.values()]])
    pp = M.get("partpedal", {})
    if pp:
        ks = sorted({k.split()[0] for k in pp}); ps = sorted({k.split()[1] for k in pp})
        out += tab(["Part-pedalling (Lehtonen, Askenfelt and Valimaki 2009): struck ff, let go at 0.4 s: the first 0.3 s's fall / a later second's, dB/s; the tail at 1.4 s against the release"] + ["Pedal %s" % p for p in ps],
                   [[nm(int(k))] + ["%.0f / %.0f; %.0f" % (pp["%s %s" % (k, p)]["fall_first"], pp["%s %s" % (k, p)]["fall_late"], pp["%s %s" % (k, p)]["tail_at_1.4"]) for p in ps] for k in ks])
    uc, so = M.get("unacorda"), M.get("sostenuto")
    if uc: out += tab(["Una corda, C4 at 80 (Weinreich: the aftersound larger against the attack, less beating)", "Aftersound less attack, dB", "Beating, SD of 50 ms frames, dB"],
                      [[k.capitalize(), "%.1f" % (v["aftersound"] - v["attack"]), "%.2f" % v["beating_sd"]] for k, v in uc.items()])
    if so: out += tab(["Sostenuto: C2 struck and let go at 0.5 s (the pedal pressed at 0.3 while it is held), staccatos above", "The C2 at 2.5 to 3 s, dB", "A staccato's fall 0.3 s after it is struck, dB"], [[k.capitalize(), "%.1f" % v["bass_at_2.5"], "%.1f" % v["staccato_fall"]] for k, v in so.items()])
    cp = M.get("cost_pedal")
    if cp: out += tab(["A pedalled passage (200 notes in 10 s, the pedal down), per cent of a core", "16 voices", "32 voices", "64 voices", "The pedal's bank alone"], [["", "%.2f" % (100 * cp["16"]), "%.2f" % (100 * cp["32"]), "%.2f" % (100 * cp["64"]), "%.2f" % (100 * cp["bank_alone"])]])
    return out
def checks():
    mu, ev, st, bt = M.get("muffle"), M.get("evenness"), M.get("stereo"), M.get("body_vs_treble")
    if not (mu and ev and st and bt): return PENDING
    rows = []
    for n, full, lab in RUNGS + MINUS:
        if full not in mu: continue
        rows.append([E(lab), " / ".join("%.1f" % mu[full][t]["above_2k_db"] for t in ("pp", "mf", "ff")), " / ".join("%.1f" % ev[full][v]["max_db"] for v in ("40", "64", "110")),
                     "%.2f / %.2f" % (st[full]["player"]["phrase"]["mono_loss_db"], st[full]["player"]["top"]["mono_loss_db"]),
                     "%.2f / %.2f" % (st[full]["audience"]["phrase"]["mono_loss_db"], st[full]["audience"]["top"]["mono_loss_db"]),
                     "%.1f / %.1f" % (bt[full]["player"], bt[full]["audience"])])
    return tab(["Each rung", "Brightness check: middle above 2 kHz, dB, pp / mf / ff", "Worst neighbouring step in loudness, dB, at 40 / 64 / 110",
                "Mono loss at the player, dB: phrase / top", "... at the audience", "Body over treble, phrase: player / audience"], rows)
def rest():
    ck, co, cp = M.get("clicks"), M.get("cost"), M.get("clicks_pedal")
    if not (ck and co): return PENDING
    lab = {f: l for _, f, l in RUNGS + MINUS}
    t1 = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage"], [[E(lab.get(m, m))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top")] for m, c in ck.items()])
    if cp: t1 += tab(["The pedal's clicks (the best), every / fast and broadband", ""], [[E(k), "%d / %d" % (v["every"], v["fast_broadband"])] for k, v in cp.items()])
    t2 = tab(["Change (cumulative)", "Per cent of a core over the base (16 voices held)"], [[E(lab.get(m, m)), "%.2f" % (100 * x)] for m, x in co.items() if m != "base_per_voice"])
    return t1 + "<p>A voice: %.2f per cent of a core on this machine.</p>" % (100 * co["base_per_voice"]) + t2

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round fifteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 15: round 13's brightness kept, the knock even, the pedal</h1>
<p class="soft">The listening page for "Round 15 of the piano" in <code>web/docs/lead-over-bed.md</code>, 8 Dec. A study: nothing is built. The research behind the
pedal is round 6's <code>research.md</code> (Lehtonen et al. 2007 and 2009, Weinreich, Repp, Askenfelt and Jansson).</p>
%(intro)s
<h2>Blind first</h2>
<p>Four versions of the phrase at each point under letters, matched for loudness, in an order this page does not give away: round 13's best,
round 14's and round 15's, one of them twice. Which do you prefer? The key is at the end of this section.</p>
%(blind)s
<h2>The ladder: base, +1 to +5</h2>
%(wlad)s
%(ladder)s
<h2>1. Re-voiced: round 14's gains, halfway between round 13's brightness and round 14's</h2>
%(w1)s
%(c1)s
<h3>The anchor by ear</h3>
<p>The best at three brightnesses - round 14's, halfway, round 13's - with nothing else changed, matched for loudness, under letters.</p>
%(anc)s
<h3>The velocity figure again</h3>
%(vel)s
<h2>2. The audience's treble</h2>
%(w2)s
%(c2)s
<h2>3. The knock on C5</h2>
%(w3)s
%(c3)s
<h2>4. The room's tail at half rate</h2>
%(w4)s
%(c4)s
<h2>5. The pedal and the voice budget</h2>
%(w5)s
%(c5)s
<h2>The checks, rung by rung</h2>
%(checks)s
<h2>Clicks and costs</h2>
%(rest)s
<h2>For the port</h2>
%(port)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Blind: which do you prefer?</b></li>
<li><b>Does the pedal sound like a piano's: the ring, the half-pedal, una corda?</b></li>
<li><b>Is the knock even now?</b></li>
<li><b>Anything worse than round 14?</b></li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(css=CSS, anc=anchors(), blind=blind(), ladder=ladder(), vel=velocity(), c1=change1(), c2=change2(), c3=change3(), c4=change4(), c5=change5(), checks=checks(), rest=rest())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
