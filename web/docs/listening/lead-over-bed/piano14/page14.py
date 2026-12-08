"""Round 14's listening page, from results14.json, diag14.json and the round's fits (its words in words14.py, their numbers read from them).

    python3 web/docs/listening/lead-over-bed/piano14/page14.py     # index.html (parts not yet measured say so)
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results14.json"))) if os.path.exists(os.path.join(HERE, "results14.json")) else {}
D = json.load(open(os.path.join(HERE, "diag14.json"))) if os.path.exists(os.path.join(HERE, "diag14.json")) else {}
M = R.get("measures", {}); CL = R.get("clips", {})
import words14
W = words14.words(R, D)
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'

def card(c, cls, label=None, note=""):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS%s</div></div>' % (cls, E(label or c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"], note))
def group(title, ids, labels=None, best=None, notes=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if best and best in i else "proto", label=(labels or {}).get(i), note=(notes or {}).get(i, "")) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
RUNGS = R.get("rungs", []); MINUS = R.get("minus", []); LAB = {nm: lab for nm, _, lab in RUNGS + MINUS}

def ladder():
    if not CL: return PENDING
    out = ""
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf"), ("lows", "the low notes"), ("top", "the top two octaves")):
            out += group("Up the ladder at %s: %s" % (pn, t), ["la-%s-%s-%s" % (nm, pt, k) for nm, _, _ in RUNGS], {"la-%s-%s-%s" % (nm, pt, k): LAB[nm] for nm, _, _ in RUNGS}, best="h3")
        for k, t in (("ph", "the phrase"), ("mid", "the middle, mf")):
            ids = ["la-h3-%s-%s" % (pt, k)] + ["la-%s-%s-%s" % (nm, pt, k) for nm, _, _ in MINUS]
            out += group("The best with each change taken out, at %s: %s" % (pn, t), ids, dict([("la-h3-%s-%s" % (pt, k), "The best")] + [("la-%s-%s-%s" % (nm, pt, k), LAB[nm]) for nm, _, _ in MINUS]), best="h3")
    return out
def velocity():
    vs = M.get("vel_share40")
    if not vs: return PENDING
    bv = {"low": "C3", "mid": "C4", "top": "C5"}; out = ""
    for reg in ("low", "mid", "top"):
        ids, notes = [], {}
        for dyn, v in (("pp", 45), ("mf", 70), ("ff", 100)):
            for nm in ("z1", "h3"):
                cid = "vel-%s-%s-%s" % (nm, reg, dyn); ids.append(cid)
                b = M["growth"]["bivib"][bv[reg]]; ref = {45: b[0], 100: b[1]}.get(v)
                notes[cid] = "<br>its root alone over 2 kHz from 40 ms: <b>%.1f dB</b>%s" % (vs[cid], (" (BiVib %.1f)" % ref) if ref is not None else "")
        out += group("The %s register: pp, mf and ff, without and with the lighter hammer (at the player, each at its own loudness)" % reg, ids, notes=notes)
    return out

def blind():
    """The parent's F: the phrase at each point, loudness-matched (every clip at -23 LUFS or under its peak limit, as the ladder's),
    under letters in an order the page does not reveal, round 13's best among them twice (a hidden copy), the key closed at the end.
    The files are copied to neutral names, so the audio's own address gives nothing away."""
    import random, re, shutil   # (each card's level line is left off: two copies of one file would read the same to the decimal)
    out, key = "", []
    for pt, pn in (("pl", "the player"), ("au", "the audience")):
        ids = ["la-b14-%s-ph" % pt, "la-b14-%s-ph" % pt, "la-h1-%s-ph" % pt, "la-h2-%s-ph" % pt, "la-h3-%s-ph" % pt]
        if not all(i in CL for i in ids): return PENDING
        order = list(range(len(ids))); random.Random(1414 + len(pt) + ord(pt[0])).shuffle(order)
        cards = []
        for n, j in enumerate(order):
            letter = "ABCDE"[n]; c = dict(CL[ids[j]]); dst = "audio/blind-%s-%s.mp3" % (pt, letter.lower())
            shutil.copyfile(os.path.join(HERE, c["audio"]), os.path.join(HERE, dst)); c["audio"] = dst
            cards.append(card(c, "proto", label=letter)); key.append("%s, %s: %s%s" % (pn.capitalize(), letter, LAB[ids[j].split("-")[1]], " (the hidden copy)" if j == 1 else ""))
        out += '<h3>%s</h3><div class="clips">%s</div>' % (E("Blind, at %s: the phrase" % pn), "".join(re.sub(r'<div class="lvl">[^<]*</div>', "", c.replace('<div class="soft">The phrase</div>', '<div class="soft">&nbsp;</div>')) for c in cards))
    return out + "<details><summary>The key (open after listening)</summary><ul>%s</ul></details>" % "".join("<li>%s</li>" % E(k) for k in key)
def change1():
    g = M.get("growth")
    if not g or not D: return PENDING
    mp = D["map"]
    t0 = "<p>The map: velocity 45 strikes at %.2f m/s and 100 at %.2f, %.1f times (the research's estimate 2.5 to 4); the whole range %.2f to %.1f m/s (the research's about 0.4 to 5).</p>" % (mp["v45"], mp["v100"], mp["ratio"], mp["v1"], mp["v127"])
    sp = ["0.9", "1.8", "3.5", "7.0"] if "0.9" in D.get("bs1 C4", {}) else []
    rows = []
    for hr, nm in (("bs1", "Round 13's hammer"), ("lt14", "The lighter hammer")):
        for k in ("C3", "C4", "C5"):
            d = D.get("%s %s" % (hr, k))
            if d: rows.append(["%s, %s" % (nm, k)] + ["%.1f / %.1f / %.1f / %.2f" % (d[s]["force"], d[s]["bridge"], d[s]["player40"], d[s]["contact_ms"] or 0) for s in sp])
    t1 = tab(["Struck at a fixed speed (m/s): the share over 2 kHz of the hammer's force / at the bridge / at the player from 40 ms, dB; the contact, ms"] + sp, rows)
    rows = [["BiVib, lid open (from 40 ms)"] + ["%.1f / %.1f (%+.1f)" % (g["bivib"][k][0], g["bivib"][k][1], g["bivib"][k][1] - g["bivib"][k][0]) for k in ("C3", "C4", "C5")]]
    rows += [[E(LAB[nm])] + ["%.1f / %.1f (%+.1f)" % (g[nm][k][0], g[nm][k][1], g[nm][k][1] - g[nm][k][0]) for k in ("C3", "C4", "C5")] for nm in ("b14", "h1", "h3", "z1") if nm in g]
    t2 = tab(["At the player, the share above 2 kHz from 40 ms for 300 ms, dB: velocity 45 / 100 (growth)", "C3", "C4", "C5"], rows)
    cr = M.get("contact_ratio_c4", {})
    return t0 + t1 + t2 + ("<p>C4's contact, velocity 35 over 110: %.2f before, %.2f with the lighter hammer (about 1.5 in Askenfelt and Jansson).</p>" % (cr["b14"], cr["h1"]) if cr else "")
def change2():
    nb = M.get("neighbours")
    if not nb: return PENDING
    rows = []
    for nm in ("b14", "h1", "h2", "h3"):
        if "%s board" % nm not in nb: continue
        rows.append([E(LAB[nm])] + ["%.1f / %.1f / %.1f" % (nb["%s %s" % (nm, p)]["median"], nb["%s %s" % (nm, p)]["p95"], nb["%s %s" % (nm, p)]["max"]) for p in ("board", "player", "audience")])
    return tab(["Neighbouring keys' share above 2 kHz at velocity 70, C3 to B5, steps in dB: median / 95th / worst", "The board's own output", "At the player (where 2's voicing was fitted)", "At the audience"], rows)
def checks():
    mu, ev, st, bt = M.get("muffle"), M.get("evenness"), M.get("stereo"), M.get("body_vs_treble")
    if not (mu and ev and st and bt): return PENDING
    rows = []
    for nm, full, lab in RUNGS + MINUS:
        if full not in mu: continue
        rows.append([E(lab), " / ".join("%.1f" % mu[full][t]["above_2k_db"] for t in ("pp", "mf", "ff")), " / ".join("%.1f" % ev[full][v]["max_db"] for v in ("40", "64", "110")),
                     "%.2f / %.2f" % (st[full]["player"]["phrase"]["mono_loss_db"], st[full]["player"]["top"]["mono_loss_db"]),
                     "%.2f / %.2f" % (st[full]["audience"]["phrase"]["mono_loss_db"], st[full]["audience"]["top"]["mono_loss_db"]),
                     "%.2f / %.2f" % (st[full]["player"]["top"]["corr"], st[full]["audience"]["top"]["corr"]),
                     "%.1f / %.1f" % (bt[full]["player"], bt[full]["audience"])])
    return tab(["Each rung", "Brightness check: middle above 2 kHz, dB, pp / mf / ff", "Worst neighbouring step in loudness, dB, at 40 / 64 / 110",
                "Mono loss at the player, dB: phrase / top", "... at the audience", "The top passage's correlation: player / audience", "Body over treble (200-600 Hz over 2-8 kHz), phrase: player / audience"], rows)
def roompart():
    rm = M.get("room")
    if not rm or "14 ceiling" not in rm: return PENDING
    rows = []
    for tag, nm in (("13", "Round 13's studio"), ("14", "Round 14's")):
        for pt in ("player", "audience"):
            x = rm["%s %s" % (tag, pt)]
            rows.append(["%s, %s" % (nm, pt), "%.1f" % x["early_db"], "%.1f" % x["c50_db"], "%.2f" % (x["edt_s"] or 0), "%.2f / %.2f" % (x["tail_ic_low"], x["tail_ic_high"]),
                         "%.1f; %.1f" % (x["tail_colour_sd_db"], x["tail_isolated_db"]), "%+.1f (at %.0f Hz)" % (x["fold_db"][0], x["fold_worst_hz"]),
                         ("%.0f Hz, %.1f dB" % (x["floor_dip_hz"], x["floor_dip_db"])) if "floor_dip_hz" in x else "-"])
    t1 = tab(["The listening point's response (lid open), against section F", "Early reflected over direct, dB (impulse)", "C50, dB (no hall: the rack's)", "EDT, s",
              "Tail coherence, <200 Hz / >1 kHz (F7: >=0.7 / <=0.2)", "Tail colour SD; worst isolated, dB (F7: <=2; <=6)", "Mono fold, worst third (F8: +-1)", "Floor's first dip at the audience (F4: 400-520 Hz)"], rows)
    tv = rm["14 audience"].get("tail_vs_13_db", {}); tp = rm["14 player"].get("tail_vs_13_db", {})
    t2 = "<p>Round 14's tail against round 13's, 40 to 80 ms, dB: %s at the player, %s at the audience.</p>" % (", ".join("%s Hz %+.1f" % (k, v) for k, v in tp.items()), ", ".join("%s Hz %+.1f" % (k, v) for k, v in tv.items()))
    c = rm["14 ceiling"]
    t3 = tab(["The ceiling tap alone at the audience, 2-4 kHz", "Against the direct sound with the lid's, dB (F5: -3 to 0)", "Its own level, dB"],
             [["Lid open", "%.1f" % c["open"]["vs_direct_db"], "%.1f" % c["open"]["abs_db"]], ["Lid closed", "%.1f" % c["closed"]["vs_direct_db"], "%.1f (%.1f lower; F5: 6 or more)" % (c["closed"]["abs_db"], c["open"]["abs_db"] - c["closed"]["abs_db"])]])
    se = M.get("settle_db", {})
    t4 = "<p>A held chord's level about its own decay from 1.5 to 4.5 s, its frames' standard deviation: %.2f dB with the room, %.2f without.</p>" % (se["with_room"], se["without_room"]) if se else ""
    return t1 + t2 + t3 + t4
def rest():
    ck, co = M.get("clicks"), M.get("cost")
    if not (ck and co): return PENDING
    lab = {f: l for _, f, l in RUNGS + MINUS}
    t1 = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage", "Phrase at the audience"],
             [[E(lab.get(m, m))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top", "phrase_audience")] for m, c in ck.items()])
    names = {"room13_alone": "Round 13's studio alone", "room14_alone": "Round 14's studio alone"}
    t2 = tab(["Change (cumulative)", "Per cent of a core over the base"], [[E(names.get(m, lab.get(m, m))), "%.2f" % (100 * x)] for m, x in co.items() if m != "base_per_voice"])
    return t1 + "<p>A voice: %.2f per cent of a core on this machine.</p>" % (100 * co["base_per_voice"]) + t2

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round fourteen</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 14: touch diagnosed, even keys, one studio</h1>
<p class="soft">The listening page for "Round 14 of the piano" in <code>web/docs/lead-over-bed.md</code>, 8 Dec. A study: nothing is built. The owner's research
behind it is round 12's <code>research-brightness.md</code> and round 13's <code>research-room.md</code>.</p>
%(intro)s
<h2>Blind first</h2>
<p>Five versions of the phrase at each point under letters, matched for loudness, in an order this page does not give away. Round 13's best is
among them twice. Which do you prefer, and do the two copies of one version sound alike to you? The key is at the end of this section.</p>
%(blind)s
<h2>The ladder: base, +1, +2, +3</h2>
%(wlad)s
%(ladder)s
<h2>1. Brightness with touch: the diagnosis, and a lighter hammer</h2>
%(w1)s
%(c1)s
<h3>By ear</h3>
%(vel)s
<h2>2. The worst neighbouring keys</h2>
%(w2)s
%(c2)s
<h2>3. One room: the studio</h2>
%(w3)s
%(room)s
<h2>4. The lid, for later</h2>
%(w4)s
<h2>The checks, rung by rung</h2>
%(checks)s
<h2>Clicks and costs</h2>
%(rest)s
<h2>For the port</h2>
%(port)s
<h2>Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Do the soft, medium and loud notes sound like a piano's?</b></li>
<li><b>Are neighbouring keys even now?</b></li>
<li><b>Is anything at either listening point worse than in round 13?</b></li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(css=CSS, blind=blind(), ladder=ladder(), vel=velocity(), c1=change1(), c2=change2(), room=roompart(), checks=checks(), rest=rest())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
