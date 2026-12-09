"""Round 16's listening page, from results16.json, anchor16.json and tone16.json (its words here, their numbers read from those).

    python3 web/docs/listening/lead-over-bed/piano16/page16.py     # index.html (parts not yet measured say so)
"""
import html, json, os, random, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results16.json"))) if os.path.exists(os.path.join(HERE, "results16.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
A = json.load(open(os.path.join(HERE, "anchor16.json")))
T = json.load(open(os.path.join(HERE, "tone16.json"))) if os.path.exists(os.path.join(HERE, "tone16.json")) else {}
A15 = json.load(open(os.path.join(LOB, "piano15", "anchor15.json")))
R15M = json.load(open(os.path.join(LOB, "piano15", "results15.json")))["measures"]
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
RUNGS = R.get("rungs", []); MINUS = R.get("minus", []); LAB = {n: lab for n, _, lab in RUNGS + MINUS}

def blind():
    """Round 15's best and round 16's at each point, one of them twice (chosen by the page's seed, not said, and seeded so the two points differ), under letters, matched for
    loudness, copied to neutral names with their level lines left off; the key closed at the end."""
    out, key = "", []
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        ids = {"b16": "la-b16-%s-ph" % pt, "n5": "la-n5-%s-ph" % pt}
        if not all(i in CL for i in ids.values()): return PENDING
        rnd = random.Random(404 + ord(pt[0])); twice = rnd.choice(sorted(ids)); seq = sorted(ids) + [twice]; rnd.shuffle(seq)
        cards = []
        for n, who in enumerate(seq):
            letter = "ABC"[n]; c = dict(CL[ids[who]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(re.sub(r'<div class="lvl">[^<]*</div>', "", card(c, "proto", label=letter).replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')))
            key.append("%s, %s: %s" % (pn.capitalize(), letter, {"b16": "round 15's best", "n5": "round 16's best"}[who]))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)

def ladder():
    if not CL: return PENDING
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Up the ladder at %s: %s" % (pn, t), ["la-%s-%s-%s" % (n, pt, k) for n, _, _ in RUNGS], {"la-%s-%s-%s" % (n, pt, k): LAB[n] for n, _, _ in RUNGS}, best="n5")
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf")):
            ids = ["la-n5-%s-%s" % (pt, k)] + ["la-%s-%s-%s" % (n, pt, k) for n, _, _ in MINUS]
            out += group("The best with each change taken out, at %s: %s" % (pn, t), ids, dict([("la-n5-%s-%s" % (pt, k), "The best")] + [("la-%s-%s-%s" % (n, pt, k), LAB[n]) for n, _, _ in MINUS]), best="n5")
    return out

def rung1():
    return group("Round 15's best against rung 1, at the player: the phrase, each note let go as written", ["dn-r15", "dn-n1"])

def rung2():
    pd = M.get("pedal", {}); ck = M.get("checks", [])
    if "n5" not in pd: return PENDING
    out = ""
    for fx, t in (("chords", "Four chords, each key let go after 0.15 s: only the pedal holds them"), ("broken", "A broken chord over four octaves"),
                  ("letgo", "A chord held a second and let go"), ("legato", "A legato line, the pedal changed each bar of four")):
        out += group(t + ": no pedal, pedalled, and round 15's best pedalled", ["pd-%s-up" % fx, "pd-%s-down" % fx, "pd-%s-r15" % fx])
    out += group("The four chords at the audience: no pedal, pedalled", ["pd-chords-up-au", "pd-chords-down-au"])
    rows = []
    for n in ("b16", "n5"):
        for k in ("36", "60", "84"):
            r = pd[n][k]["rise"]
            rows.append(["%s, %s" % ("Round 15's best" if n == "b16" else "Round 16's best", nm(k)), " ".join("%.0f" % x for x in r[:7]), " ".join("%.0f" % x for x in r[7:14]), " ".join("%.0f" % x for x in r[14:17]),
                         "%.1f" % float(np.median(r[3:11])), "%.1f" % pd[n][k]["late"], "%.1f / %.1f" % (pd[n][k]["rough_up"], pd[n][k]["rough_down"])])
    out += tab(["The residual (the struck key's partials removed), pedal down over up, dB, Bark bands (Lehtonen et al. 2007: +5 to +30 on bands 1 to 14, falling from 1.5 kHz to about nought by 2.5 kHz; C4 about +10 over 1 to 5 s)",
                "Bands 1-7 (0-770 Hz)", "Bands 8-14 (770 Hz-2.3 kHz)", "15-17 (to 3.7 kHz)", "Median, bands 4-11", "Over 1 to 5 s, bands 1-14", "Roughness up / down, dB"], rows)
    dg = {n: pd[n]["damped_group"] for n in ("b16", "n5")}
    out += tab(["The struck strings damped at 1.5 s under the pedal: 3 to 3.5 s against 0.2 to 0.7 s, dB (Lehtonen 2007: about -30 for the lowest, -45 for the highest)"] + [nm(k) for k in dg["n5"]],
               [["Round 15's best"] + ["%.1f" % v for v in dg["b16"].values()], ["Round 16's best"] + ["%.1f" % v for v in dg["n5"].values()]])
    rg = {n: pd[n]["release_gap"] for n in ("b16", "n5")}
    out += tab(["A note held 1 s at 70 and let go: under the pedal over damped, 0.5 s / 1 s after, dB"] + [nm(k) for k in rg["n5"]],
               [["Round 15's best"] + ["%.0f / %.0f" % tuple(v) for v in rg["b16"].values()], ["Round 16's best"] + ["%.0f / %.0f" % tuple(v) for v in rg["n5"].values()]])
    def fmt(v): return " / ".join("%.1f" % x for x in v) if isinstance(v, list) else "-" if v is None else "%.1f" % v
    out += tab(["The pedal's checks on round 16's best", "Value", "Bound", "Passes", "Fed the unpedalled render (or nothing damped): its value"],
               [[E(c["name"]), fmt(c["value"]), E(c["bound"]), "yes" if c["pass"] else "<b>no</b>", fmt(c["null"])] for c in ck])
    t6 = {n: pd[n]["t60"] for n in ("b16", "n5")}
    out += tab(["Held 8 s at 80, T60 pedal up / down, s (Lehtonen 2007: longer in the middle, little change in the bass and the treble)"] + [nm(k) for k in t6["n5"]],
               [[lab] + ["%.1f / %.1f" % (v["off"], v["on"]) for v in t6[n].values()] for n, lab in (("b16", "Round 15's best"), ("n5", "Round 16's best"))])
    pp = pd["n5"]["partpedal"]; ks = sorted({k.split()[0] for k in pp}); ps = sorted({k.split()[1] for k in pp})
    out += tab(["Part-pedalling on round 16's best (Lehtonen, Askenfelt and Valimaki 2009): struck ff, let go at 0.4 s: the first 0.3 s's fall / a later second's, dB/s; the tail at 1.4 s"] + ["Pedal %s" % p for p in ps],
               [[nm(int(k))] + ["%.0f / %.0f; %.0f" % (pp["%s %s" % (k, p)]["fall_first"], pp["%s %s" % (k, p)]["fall_late"], pp["%s %s" % (k, p)]["tail_at_1.4"]) for p in ps] for k in ks])
    return out

def rung3():
    kn = M.get("knock")
    if not kn or "n5" not in kn: return PENDING
    out = ""
    for dyn in ("pp", "mf", "ff"):
        out += group("C5 among its neighbours (A4, B4, C5, C#5, D5), %s: round 15's best and round 16's" % dyn, ["kn-r15-%s" % dyn, "kn-r16-%s" % dyn])
    for dyn in ("mf", "ff"):
        out += group("C5 alone on round 15's best, four ways, %s: which is the knock you hear?" % dyn, ["kd-as-%s" % dyn, "kd-nokb-%s" % dyn, "kd-nolow-%s" % dyn, "kd-trim-%s" % dyn])
    rows = []
    for n in ("b16", "n2", "n4", "n5"):
        for lab in ("A", "B"):
            s = kn[n][lab]
            rows.append(["%s, measure %s" % (LAB.get(n, n), lab)] + ["%+.1f / %+.1f / %+.1f / %+.1f" % (s[v]["over"]["72"], s[v]["over"]["50"], s[v]["over"]["60"], s[v]["over"]["84"]) for v in ("45", "70", "100")]
                        + [", ".join("%s %+.1f" % (nm(k), s["70"]["over"][str(k)]) for k in s["70"]["top"][:3]), "yes" if all(s[v]["names_C5"] for v in ("45", "70", "100")) else "no"])
    out += tab(["The knock over its six neighbours' median, phons: C5 / D3 / C4 / C6", "pp (45)", "mf (70)", "ff (100)", "C4 to C6's largest at mf", "Names C5 at every velocity?"], rows)
    return out

def rung4():
    nb = M.get("neighbours", {})
    if not nb: return PENDING
    rows = [["BiVib (the bench, 67)", "-", "%.1f / %.1f / %.1f" % tuple(R15M["neighbours"]["bivib"][q] for q in ("median", "p95", "max")), "-"],
            ["Round 14's best"] + ["%.1f / %.1f / %.1f" % tuple(R15M["neighbours"]["b15 %s" % p][q] for q in ("median", "p95", "max")) for p in ("board", "player", "audience")]]
    rows += [[E(LAB[n])] + ["%.1f / %.1f / %.1f" % (nb["%s %s" % (n, p)]["median"], nb["%s %s" % (n, p)]["p95"], nb["%s %s" % (n, p)]["max"]) for p in ("board", "player", "audience")] for n in ("b16", "n2", "n4", "n5") if "%s board" % n in nb]
    return tab(["Neighbouring steps of the share over 2 kHz (first 300 ms) at 70, C3 to B5, dB: median / 95th / worst", "The board", "The player", "The audience"], rows)

def rung5():
    ct = M.get("control")
    if not ct: return PENDING
    rows = [["Round 14's best (the target)", "-", "%.1f / %.0f" % tuple(A15["r14"]["player"]), "%.1f / %.0f" % tuple(A15["r14"]["audience"]), "-"],
            ["Round 13's best", "-", "%.1f / %.0f" % tuple(A15["r13"]["player"]), "%.1f / %.0f" % tuple(A15["r13"]["audience"]), "-"]]
    l2 = ct[2]["player"]["lufs"]
    for p, c in enumerate(ct):
        rows.append(["Position %d%s" % (p, " (default)" if p == 2 else ""), "%+.1f / %+.1f" % (c["bright"], c["warm"]), "%.1f / %.0f" % tuple(c["player"]["phrase"]), "%.1f / %.0f" % tuple(c["audience"]["phrase"]), "%+.1f" % (c["player"]["lufs"] - l2)])
    out = tab(["The brightness control: the mf phrase's share over 2 kHz (dB) / centroid (Hz)", "Shelves: 1.8 kHz / 300 Hz, dB", "Player", "Audience", "Loudness against the default, LU"], rows)
    st = [ct[p + 1]["player"]["phrase"][0] - ct[p]["player"]["phrase"][0] for p in range(6)]; sa = [ct[p + 1]["audience"]["phrase"][0] - ct[p]["audience"]["phrase"][0] for p in range(6)]
    out += "<p>Each step's move in the share over 2 kHz: at the player %s dB, at the audience %s dB.</p>" % (", ".join("%+.1f" % x for x in st), ", ".join("%+.1f" % x for x in sa))
    g = M.get("control_growth", {})
    if g: out += tab(["The share over 2 kHz from 40 ms at velocity 45 / 100 (growth), at the player", "C3", "C4", "C5"],
                     [["Position %s" % p] + ["%.1f / %.1f (%+.1f)" % (v[k][0], v[k][1], v[k][1] - v[k][0]) for k in ("C3", "C4", "C5")] for p, v in g.items()])
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        out += group("The control at %s: the phrase at its seven positions (each matched for loudness)" % pn, ["br-%d-%s" % (p, pt) for p in range(7)])
    return out

def velocity():
    vs = M.get("vel_share40")
    if not vs: return PENDING
    out = ""
    for reg in ("low", "mid", "top"):
        ids, notes = [], {}
        for dyn in ("pp", "mf", "ff"):
            for n in ("r15", "best"):
                cid = "vel-%s-%s-%s" % (n, reg, dyn); ids.append(cid); notes[cid] = "<br>its root alone over 2 kHz from 40 ms: <b>%.1f dB</b>" % vs[cid]
        out += group("The %s register: pp, mf and ff, round 15's best and round 16's (at the player, each at its own loudness)" % reg, ids, notes=notes)
    return out

def brightness():
    b = M.get("brightness")
    if not b: return PENDING
    return tab(["Rung by rung: share over 2 kHz (dB) / centroid (Hz)", "Phrase, player", "Middle, player", "Phrase, audience", "Middle, audience"],
               [[E(LAB.get(n, n))] + ["%.1f / %.0f" % tuple(b[n][pt][w]) for pt in ("player", "audience") for w in ("phrase", "middle")] for n in b])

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
    ck, co, cp = M.get("clicks"), M.get("cost"), M.get("cost_pedal")
    if not (ck and co and cp): return PENDING
    lab = {f: l for _, f, l in RUNGS + MINUS}
    t1 = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage"], [[E(lab.get(m, m))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top")] for m, c in ck.items()])
    t1 += tab(["The pedal's clicks (round 16's best), every / fast and broadband", ""], [[E(k), "%d / %d" % (v["every"], v["fast_broadband"])] for k, v in M.get("clicks_pedal", {}).items()])
    t2 = tab(["Change (cumulative)", "Per cent of a core over the base (16 voices held)"], [[E(LAB[n]), "%+.2f" % (100 * co[n])] for n in ("n1", "n2", "n4", "n5")])
    r15 = M.get("cost_pedal_r15", {})
    t3 = tab(["A pedalled passage (200 notes in 10 s, the pedal down), per cent of a core", "16 voices", "32 voices", "64 voices"],
             [["Round 15's best"] + ["%.1f" % (100 * r15[v]) for v in ("16", "32", "64")], ["Round 16's best"] + ["%.1f" % (100 * cp[v]) for v in ("16", "32", "64")]])
    t3 += "<p>The bank alone, pedal down: %.2f per cent of a core with its strings in pairs, %.2f single. The duplex lengths: %.2f.</p>" % (100 * cp["bank_pairs"], 100 * cp["bank_single"], 100 * cp["duplex"])
    return t1 + "<p>A voice: %.2f per cent of a core on this machine.</p>" % (100 * co["base_per_voice"]) + t2 + t3

W = {}
W["intro"] = """<p><b>What changed, from your answers to round 15.</b> Round 15's best is the base. The dampers lose the two noises they added (the landing's burst
and the rub's buzz), which made every key release sound synthetic on the ladder's top rung. The pedal is made audible where the research
says it is heard, and checked against those numbers. The knock was measured as the ear hears it, but the measure did not agree with your ear
on C5, so this round leaves the knock alone and asks you, by ear, which knock you hear. Each key's treble is voiced again on this model, which wins
back part of the neighbouring steps. The brightness is a control, and its default is round 14's.</p>"""
W["wlad"] = """<p>Each rung is voiced for loudness at the player on its own model, as round 15's were. Rung 1 moves no damped note's loudness (0.000 dB
over 21 keys and touches), so it keeps round 15's voicing. Rung 3 is the knock's measure and changes nothing in the sound (section 3), so the ladder
goes from 2 to 4.</p>"""
W["w1"] = """<p>Round 15's dampers added two sounds at every key release: an 8 ms burst of noise low-passed at 800 Hz, sent to the knock, and a buzz while the felt
rubbed. You heard them on every audience clip of the top rung, "too loud and too synthetic". Round 16's research found no measurement of either. What
Lehtonen, Askenfelt and Valimaki (2009) and Stulov et al. (2012) measured is what the damper does to the string: it chokes the string, and in the
bass it moves energy up the spectrum while it rubs. So both noises are gone. Part-pedalling's three stages stay, because they are the
damper acting on the string's loop (its loss and its low pass), not a sound added beside it. No contact sound is left. No measured number could
justify one, so none goes through the string's radiation either. Stulov's energy moving up the spectrum is not modelled; it needs the felt's
nonlinear limit inside the string, which round 16 leaves for a later round.</p>"""
W["w2"] = """<p><b>Why round 15's pedal was hard to hear.</b> Two reasons. The pedalled phrase lifted the pedal at every new chord on notes already held to that
chord, so the fixture could barely show it. And the model already had a bed between the partials with the pedal up: round 7's duplex and
aliquot lengths, 160 resonators heard at the board's full level and never damped. With the pedal up they filled 300 Hz to 1.7 kHz as loudly as
the pedal's own strings do with it down. So Lehtonen's measure (the residual, the struck key's partials removed, from a 1 s excerpt 110 ms
after the strike, by Bark band) rose only 0 to 7 dB on round 15's best. He measured 5 to 30 (Lehtonen, Penttinen, Rauhala and Valimaki 2007). Round 4's
research had said the duplex levels were unmeasured and should be treated as subtle.</p>
<p><b>What round 16 does.</b> Three things:</p>
<ul>
<li><b>The duplex is 30 dB down.</b> This is not fitted to a measurement, since none exists. At this level the pedal's rise on C4 and C6 sits inside
Lehtonen's range in the bands he measured.</li>
<li><b>Each of the bank's strings is a pair</b>, a fraction of a cent to 3 cents apart. Lehtonen's listeners caught the synthetic pedal in the middle register by
its "regular and metallic" decay. Single strings left the pedal-down bed 0.5 to 2 dB smoother than the pedal-up one, by the roughness of its band
envelopes; pairs bring it to within about 1 dB.</li>
<li><b>The bank's gain stays at round 15's.</b> Lehtonen's ratio of the struck strings damped under the pedal (the rest still ringing) to the note, about
-30 dB for the lowest notes and -45 for the highest, is met at that gain.</li>
</ul>
<p><b>Where it falls short.</b> Three places:</p>
<ul>
<li>C4's rise over 1 to 5 s is about 17 dB, where Lehtonen reads about 10 off his figure. The bank is held to his damped-group ratio instead, which is a number he states.</li>
<li>Under 300 Hz the rise stays under 5 dB. There the pedal-up residual is two of the board's own modes, at 66 and 79 Hz, which the pedal does not touch.</li>
<li>Two of the checks below fail, and they are reported, not loosened:
<ul>
<li>C5 let go under the pedal stands 19 / 22 dB over C5 damped, against bounds of 20 / 25. Round 15's stood 23 / 27, so round 16 has narrowed C5's gap, and this round does not say why.</li>
<li>The legato line's check reads nought. Its window is the bar's last 0.35 s, where the note being played covers the ones let go, so as written it cannot show the blur. That is the fixture's fault, not the pedal's: listen to the clip.</li>
</ul></li>
</ul>
<p>The fixtures below are written so the pedal can show: keys let go early and held only by the pedal, and a chord let go with the pedal
down against up. Every check below has been fed the unpedalled render (or nothing damped), and that input fails it.</p>"""
W["w3"] = """<p><b>The measure first.</b> The measure works as follows:</p>
<ul>
<li>It covers pp, mf and ff (45, 70 and 100), C3 to C7, at the player as heard.</li>
<li>Its 50 ms window starts 5 ms before the model's own key-bottom: 16 ms after the strike at pp, 5 ms at mf, 0 to 1.5 ms at ff.</li>
<li>It reads three bands: under 150 Hz (and under 0.8 f0); 150 Hz to 0.8 f0; and between the partials from f0 to 5 kHz.</li>
<li>It weights each band by loudness through ISO 226's contours, over the masking of the tone's own partials on the Bark scale.</li>
</ul>
<p>Before it was first run, it was required to name C5 at every velocity: at least 2 phons over its six neighbours' median, and the largest such from C4 to C6.</p>
<p><b>It did not.</b> On round 15's best, measure A (the sound as heard, the partials removed) puts C5 4 to 5 phons over its neighbours. D#5, C#4 and B5 stand out more.</p>
<p>Measure A counts the tone's own onset as knock. So a second measure, B, was set the same test: exactly what the model's knock parts add (the keybed's
knock and each voice's thump under 0.7 f0), masked by everything else. It puts C5 3 to 4 phons over, and C6 and C4 8 to 14. D3 stands 14 to 16 over at pp and ff.
So B agrees with round 15's own list of outliers (D3, C4, C6), but not with your ear on C5.</p>
<p><b>What this round does about it.</b> As planned, it does not even the knock on a measure that disagrees with you. The four versions of C5 below
are the way forward. If one of them is the knock you hear, the next round can measure that and fix it:</p>
<ol>
<li>As it is.</li>
<li>Without the keybed's knock.</li>
<li>Without its thump under its fundamental.</li>
<li>With its whole loudness trim at its neighbours'. C5's trim is about +6 dB, because its fundamental falls in a dip at the player, and its neighbours' run from -6 to +6.</li>
</ol>
<p>Two more readings. C5's attack against its own sustain does not stand out either. Round 16's model has no longitudinal components above G#3
(Bank and Lehtonen 2010 hear them up to C5 at ff, and call A3 to C5 subtle), so they are not what makes C5 knock here.</p>"""
W["w4"] = """<p>Round 15 voiced each key's treble on a model without the lighter hammer carried past B5 and before its own loudness fit, then changed both.
Round 16 voices it again on its own model (rungs 1 and 2 and their voicing), starting from round 15's table. Each key takes the mean of its distances from the player's
and the audience's smooth lines, since a key's shelf moves both. Then it is voiced for loudness.</p>
<p>The steps after the treble voicing alone (rung 4) are 2.2 / 9.7 dB at the player and 2.6 / 10.6 at the audience, median / 95th. Round 15's best had
4.2 / 12.7 and 3.8 / 11.2. The brightness and the loudness voicing under it took some of that back: the best has 2.3 / 10.7 and 2.9 / 11.2. The player and both
medians are won back. The audience's 95th is not: it is round 15's again.</p>"""
W["w5"] = """<p><b>What it stands for: the hammers' voicing.</b> Every voice goes through two shelves before the board: a high shelf at 1.8 kHz and a low one at 300 Hz.
The low shelf holds the centroid where round 13's and round 14's both had it. That is a technician hardening or softening the felt's surface across the keyboard, and it is
the same at every velocity, so the lighter hammer's growth with touch is kept (the table under the clips). It is not the lid. The lid shapes the board's radiation,
and it changes the player and the audience differently and the room's send with them. A voicing changes what the strings carry, and the undamped strings
and the board then carry it to both points alike.</p>
<p><b>Its travel.</b> Seven positions in equal steps of both shelves' dB, from half the span darker than round 14 (0) through round 14 (2, the default) to round 13 (6).
The default was found last, on the final voicing, and the voicing was then fitted again under it. The audience's own high band stays as round 15 left it.</p>
<p><b>Where the default landed.</b> At the player the default is 0.5 dB bright of round 14's: its share over 2 kHz is -23.3 dB against -23.8. Two passes of anchoring
and voicing left it there, and it was accepted rather than chased a third time. At the audience it is -23.4 dB against round 14's -28.4. You asked for round 14's brightness
at both points, and also to leave the audience's treble as round 15 has it; those two cannot both hold with one control on the voices. This round kept the second.
If the audience sounds too bright, position 0 or 1 is round 14's there by this measure, or the audience's band can come down by itself.</p>
<p><b>Every step moves the sound.</b> Each step moves the share over 2 kHz by 1.0 to 1.3 dB at both points (the line under the table). The centroid is
not monotonic at the player: the low shelf moves with the high one. So the share is the step you hear.</p>"""
W["port"] = """<ul>
<li><b>The dampers.</b> No noise source is left: piano2's loop gain and low pass, driven from outside as round 15 has them.</li>
<li><b>The pedal.</b> The bank shared at a quarter of the rate, each string two modes; the duplex at -30 dB (or gone: it costs a little and the pedal no longer
needs its absence to be heard). The bank's cost doubles with pairs and stays small beside the voices.</li>
<li><b>The voicing.</b> Three tables a voice editor would show: the loudness by key and touch, the treble by key, and the brightness control's
two shelves, a single knob with seven marked steps.</li>
<li><b>Cheaper, untried.</b> The bank's pairs double its cost (1.6 to 3.1 per cent of a core). Pairs on the bank's lower partials only might keep the beating for
less; the duplex, 30 dB down, might go altogether (0.75 per cent). At 16 voices the voices themselves are the cost.</li>
</ul>"""

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round sixteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 16: the pedal heard, the dampers quiet, a brightness control</h1>
<p class="soft">The listening page for "Round 16 of the piano" in <code>web/docs/lead-over-bed.md</code>, 9 Dec. A study: nothing is built. The research is
<code>research.md</code> beside this page (Lehtonen et al. 2007 and 2009, Bank and Lehtonen 2010, ISO 226, Askenfelt, Goebl).</p>
%(intro)s
<h2>Blind first</h2>
<p>Three versions of the phrase at each point under letters, matched for loudness, in an order this page does not give away: round 15's best and
round 16's, one of them twice. Which do you prefer? The key is at the end of this section.</p>
%(blind)s
<h2>The ladder: base, +1, +2, +4, +5</h2>
%(wlad)s
%(ladder)s
%(bright)s
<h2>1. The dampers without their added noises</h2>
%(w1)s
%(r1)s
<h2>2. The pedal, made audible</h2>
%(w2)s
%(r2)s
<h2>3. The knock: measured, and left</h2>
%(w3)s
%(r3)s
<h2>4. The neighbouring steps</h2>
%(w4)s
%(r4)s
<h2>5. The brightness, a control</h2>
%(w5)s
%(r5)s
<h3>The velocity figure again</h3>
%(vel)s
<h2>The checks, rung by rung</h2>
%(checks)s
<h2>Clicks and costs</h2>
%(rest)s
<h2>For the port</h2>
%(port)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Blind: which do you prefer, at each point?</b></li>
<li><b>Can you hear the pedal now?</b> The four chords and the chord let go are the clearest.</li>
<li><b>Do the releases still sound synthetic</b> on the ladder's last rungs?</li>
<li><b>The knock: which of the four C5s is the knock you hear?</b> If it is none of them, describe it: when it comes, how high it sounds.</li>
<li><b>The brightness control: where would you leave it</b>, and does each step sound different?</li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(css=CSS, blind=blind(), ladder=ladder(), bright=brightness(), r1=rung1(), r2=rung2(), r3=rung3(), r4=rung4(), r5=rung5(), vel=velocity(), checks=checks(), rest=rest())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
