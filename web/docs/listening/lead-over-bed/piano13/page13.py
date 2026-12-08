"""Round 13's listening page, from results13.json and the round's fits (its words in words13.py, their numbers read from them).

    python3 web/docs/listening/lead-over-bed/piano13/page13.py     # index.html (parts not yet measured say so)
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results13.json"))) if os.path.exists(os.path.join(HERE, "results13.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
import words13
W = words13.words(R)
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'

def card(c, cls, label=None):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>' % (cls, E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def group(title, ids, labels=None, best=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if best and best in i else "proto", label=(labels or {}).get(i)) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
RUNGS = R.get("rungs", []); MINUS = R.get("minus", []); LAB = {nm: lab for nm, _, lab in RUNGS + MINUS}
FULL = {nm: f for nm, f, _ in RUNGS + MINUS}

def ladder():
    if not CL: return PENDING
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Up the ladder at %s: %s" % (pn, t), ["la-%s-%s-%s" % (nm, pt, k) for nm, _, _ in RUNGS], {"la-%s-%s-%s" % (nm, pt, k): LAB[nm] for nm, _, _ in RUNGS}, best="g4")
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf")):
            ids = ["la-g4-%s-%s" % (pt, k)] + ["la-%s-%s-%s" % (nm, pt, k) for nm, _, _ in MINUS]
            out += group("The best with each change taken out, at %s: %s" % (pn, t), ids, dict([("la-g4-%s-%s" % (pt, k), "The best")] + [("la-%s-%s-%s" % (nm, pt, k), LAB[nm]) for nm, _, _ in MINUS]), best="g4")
    return out
def sets():
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("ch", "a held chord")):
            out += group("The lid's four states with the room, at %s: %s" % (pn, t), ["lid-%s-%s-%s" % (pt, lid, k) for lid in ("open", "half", "closed", "removed")])
    for k, t in (("ph", "the phrase"), ("ch", "a held chord")):
        out += group("The three rooms at the audience: %s" % t, ["room-%s-%s" % (rm, k) for rm in ("living", "studio", "recital")])
    out += group("C4 alone, soft (35) and loud (110), before and after change 1", ["vel-b13-35", "vel-b13-110", "vel-g1-35", "vel-g1-110"])
    return out or PENDING

def change1():
    g = M.get("growth")
    if not g: return PENDING
    rows = [["BiVib, lid open (from 40 ms)"] + ["%.1f / %.1f (%+.1f)" % (g["bivib"][k][0], g["bivib"][k][1], g["bivib"][k][1] - g["bivib"][k][0]) for k in ("C3", "C4", "C5")]]
    rows += [[E(LAB[nm])] + ["%.1f / %.1f (%+.1f)" % (g[nm][k][0], g[nm][k][1], g[nm][k][1] - g[nm][k][0]) for k in ("C3", "C4", "C5")] for nm in ("b13", "g1", "g4")]
    t1 = tab(["Share above 2 kHz from 40 ms after onset for 300 ms, dB: velocity 45 / 100 (growth)", "C3", "C4", "C5"], rows)
    li = M["linearity_c4"]
    t2 = tab(["C4, each partial: ff less pp at the bridge less the same on the hammer's force, dB"] + ["k=%d" % k for k in range(1, 15)],
             [[E(LAB[nm])] + ["%+.1f" % x for x in li[nm]] for nm in li])
    cr = M["contact_ratio_c4"]
    return t1 + t2 + "<p>C4's contact, pp over ff: %.2f before, %.2f after (about 1.5 in Askenfelt and Jansson).</p>" % (cr["b13"], cr["g1"])
def change2():
    nb = M.get("neighbours")
    if not nb: return PENDING
    return tab(["Neighbouring keys' share above 2 kHz, steps in dB", "C3 to B5: median / 95th / worst", "A0 to C8: median / 95th"],
               [["%s, %s" % ("Before" if k.startswith("b13") else "After 2", k.split()[1].replace("board", "the board's own output").replace("player", "at the player")),
                 "%.1f / %.1f / %.1f" % (v["mid_median"], v["mid_p95"], v["mid_max"]), "%.1f / %.1f" % (v["all_median"], v["all_p95"])] for k, v in nb.items()])
def checks():
    mu, ev, st, bt = M.get("muffle"), M.get("evenness"), M.get("stereo"), M.get("body_vs_treble")
    if not (mu and ev and st and bt): return PENDING
    rows = []
    for nm, full, lab in RUNGS + MINUS[:3]:
        if full not in mu: continue
        rows.append([E(lab), " / ".join("%.1f" % mu[full][t]["above_2k_db"] for t in ("pp", "mf", "ff")), " / ".join("%.1f" % ev[full][v]["max_db"] for v in ("40", "64", "110")),
                     "%.2f / %.2f" % (st[full]["player"]["phrase"]["mono_loss_db"], st[full]["player"]["top"]["mono_loss_db"]),
                     "%.2f / %.2f" % (st[full]["audience"]["phrase"]["mono_loss_db"], st[full]["audience"]["top"]["mono_loss_db"]),
                     "%.1f / %.1f" % (bt[full]["player"], bt[full]["audience"])])
    return tab(["Each rung", "Brightness check: middle above 2 kHz, dB, pp / mf / ff", "Worst neighbouring step, dB, at 40 / 64 / 110",
                "Mono loss at the player, dB: phrase / top", "... at the audience", "Body over treble (200-600 Hz over 2-8 kHz), phrase: player / audience"], rows)
def roompart():
    rm = M.get("room")
    if not rm: return PENDING
    rows = []
    for r in ("living", "studio", "recital"):
        for pt in ("player", "audience"):
            x = rm["%s %s" % (r, pt)]
            rows.append(["%s, %s" % (r.capitalize(), pt), "%.1f / %.1f" % (x["early_db"], x["early_want_db"]), "%.1f" % x["c50_db"], "%.2f" % (x["edt_s"] or 0),
                         "%.2f / %.2f" % (x["tail_ic_low"], x["tail_ic_high"]), "%.1f; %.1f" % (x["tail_colour_sd_db"], x["tail_isolated_db"]),
                         "%+.1f to %+.1f" % tuple(x["fold_db"]), ("%.0f Hz, %.1f dB" % (x["floor_dip_hz"], x["floor_dip_db"])) if "floor_dip_hz" in x else "-"])
    t1 = tab(["The listening point's response (lid open), against section F", "Early reflected over direct, dB: got / fitted to", "C50, dB (no hall: the rack's)", "EDT, s",
              "Tail coherence, <200 Hz / >1 kHz (F7: >=0.7 / <=0.2)", "Tail colour SD; worst isolated, dB (F7: <=2; <=6)", "Mono fold, dB (F8: +-1)", "Floor's first dip (F4: 400-520 Hz)"], rows)
    t2 = tab(["The ceiling at the audience, 2-4 kHz against the direct, dB (F5: open within -3 to 0 at 2.6 m; closed 6 or more lower)", "Open", "Closed"],
             [[r.capitalize(), "%.1f" % rm["%s ceiling" % r]["open"], "%.1f" % rm["%s ceiling" % r]["closed"]] for r in ("living", "studio", "recital")])
    le, ln = M.get("lid_edt", {}), M.get("lid_edt_no_room", {})
    t3 = tab(["Early decay at the bench, C4 at velocity 100, s", "Open", "Short stick", "Closed", "Removed"],
             [["BiVib (its room)", "4.8", "-", "2.9", "3.7"], ["The best, no room", "%.2f" % ln.get("open", 0), "-", "%.2f" % ln.get("closed", 0), "%.2f" % ln.get("removed", 0)],
              ["The best, the studio", "%.2f" % le.get("open", 0), "%.2f" % le.get("half", 0), "%.2f" % le.get("closed", 0), "%.2f" % le.get("removed", 0)]]) if le else ""
    se = M.get("settle_db", {})
    t4 = "<p>A held chord's level about its own decay from 1.5 to 4.5 s, its frames' standard deviation: %.2f dB with the room, %.2f without.</p>" % (se["with_room"], se["without_room"]) if se else ""
    return t1 + t2 + t3 + t4
def rest():
    ck, co = M.get("clicks"), M.get("cost")
    if not (ck and co): return PENDING
    lab = {f: l for _, f, l in RUNGS + MINUS}
    t1 = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage", "Phrase at the audience"],
             [[E(lab.get(m, m))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top", "phrase_audience")] for m, c in ck.items()])
    t2 = tab(["Change (cumulative)", "Per cent of a core over the base"], [[E(lab.get(m, m)) if m != "room_alone" else "The room alone (a studio)", "%.2f" % (100 * x)] for m, x in co.items() if m != "base_per_voice"])
    return t1 + "<p>A voice: %.2f per cent of a core on this machine.</p>" % (100 * co["base_per_voice"]) + t2

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round thirteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 13: brightness with touch, even keys, the audience and a room</h1>
<p class="soft">The listening page for "Round 13 of the piano" in <code>web/docs/lead-over-bed.md</code>, 8 Dec. A study: nothing is built. The owner's research
for it is <code>research-room.md</code> beside this page and, in round 12's folder, <code>research-brightness.md</code>.</p>
%(intro)s
<h2>The ladder: base, +1, +2, +3, +4</h2>
%(wlad)s
%(ladder)s
<h2>1. Brightness with touch</h2>
%(w1)s
%(c1)s
<h2>2. The board's drive, evened along the bridge</h2>
%(w2)s
%(c2)s
<h2>3. The audience and the near-field room</h2>
%(w3)s
%(room)s
<h2>4. The mono fold</h2>
%(w4)s
<h2>The checks, rung by rung</h2>
%(checks)s
<h2>Sets on the best</h2>
%(sets)s
<h2>Clicks and costs</h2>
%(rest)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Does the audience still sound tinny?</b></li>
<li><b>Can you hear the lid now?</b></li>
<li><b>Which room?</b></li>
<li><b>Does a loud note brighten more like a piano now?</b></li>
<li><b>Are neighbouring keys even?</b></li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(css=CSS, ladder=ladder(), c1=change1(), c2=change2(), room=roompart(), checks=checks(), sets=sets(), rest=rest())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
