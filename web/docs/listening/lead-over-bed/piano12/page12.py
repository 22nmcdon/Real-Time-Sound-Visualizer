"""Round 12's listening page, from results12.json, diag12.json and lidfit12.json (its words in words12.py, their numbers read from them).

    python3 web/docs/listening/lead-over-bed/piano12/page12.py     # index.html (parts not yet measured say so)
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
E = html.escape
CSS = open(os.path.join(LOB, "page_css.txt")).read()
R = json.load(open(os.path.join(HERE, "results12.json"))) if os.path.exists(os.path.join(HERE, "results12.json")) else {}
DG = json.load(open(os.path.join(HERE, "diag12.json")))
LR = json.load(open(os.path.join(LOB, "piano11", "lidrec11.json")))
M = R.get("measures", {}); CL = R.get("clips", {})
import words12
W = words12.words(R, DG, LR)
PENDING = '<p class="soft"><b>Rendering.</b> This part is still being rendered and measured, and will be here in the next update.</p>'

def card(c, cls, label=None, what=None):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div><audio controls preload="none" src="%s"></audio>'
            '<div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>' % (cls, E(label or c["label"]), E(what if what is not None else c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def group(title, ids, labels=None):
    cards = [card(CL[i], "ref" if k == 0 else "wet" if i.startswith("la-h3") else "proto", label=(labels or {}).get(i)) for k, i in enumerate(ids) if i in CL]
    return '<h3>%s</h3><div class="clips">%s</div>' % (E(title), "".join(cards)) if cards else ""
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def g(d, *ks):
    for k in ks:
        if not isinstance(d, dict) or k not in d: return None
        d = d[k]
    return d

# 0a: the diagnosis
dg = DG["grid_4cm"]; d15 = DG["grid_1.5cm"]
DIAG = tab(["Third octave", "Modes", "Radiation efficiency, dB (about 0 over 1.4 kHz in the physics)", "On-axis, 1 m over the middle", "Player", "Audience", "Close pair",
            "Player on a 1.5 cm grid"],
           [[b, r["n"], "%.1f" % r["sigma_db"], "%+.1f" % r["on-axis_di_db"], "%+.1f" % r["player_di_db"], "%+.1f" % r["audience_di_db"], "%+.1f" % r["close_di_db"],
             "%+.1f" % d15[b]["player_di_db"] if b in d15 else ""] for b, r in dg.items() if float(b) >= 400])
# 0b: the bench's treble against the recordings
def bench():
    rows = [["BiVib, lid open (a room, KEMAR)"] + ["%.1f / %.1f" % (LR["bright"]["open %s 45_55" % k][0], LR["bright"]["open %s 100_110" % k][0]) for k in ("C3", "C4", "C5")],
            ["Plath and Bader (anechoic, a firm strike)"] + ["- / %.1f" % (sum(LR["plath"]["%s %d" % (k, t)]["bright"][0] for t in (0, 1)) / 2) for k in ("C3", "C4", "C5")]]
    lab = {r[0]: r[2] for r in R.get("rungs", [])}
    for full, v in g(M, "bench").items() if g(M, "bench") else []:
        rows.append([E(lab.get(full, full))] + ["%.1f / %.1f" % (v["%s 45" % k], v["%s 100" % k]) for k in ("C3", "C4", "C5")])
    return tab(["Share above 2 kHz in a note's first 300 ms, dB: velocity 45 / 100 (the recordings' dummy heads lift 2 to 5 kHz by 10 to 15 dB)", "C3", "C4", "C5"], rows)

VG = json.load(open(os.path.join(HERE, "velgrow12.json")))
VGL = [("hammer_force", "The hammer's force on the string"), ("strings", "The strings at the bridge"), ("board", "The board's own output"),
       ("player_base", "At the player, the base"), ("player_change1", "At the player, with change 1"), ("bivib_open", "BiVib at the bench, lid open")]
VELG = tab(["Share above 2 kHz, first 300 ms, dB: velocity 45 / 100 (growth)", "C3", "C4", "C5"],
           [[lab] + ["%.1f / %.1f (%+.1f)" % (VG[st][k][0], VG[st][k][1], VG[st][k][1] - VG[st][k][0]) for k in ("C3", "C4", "C5")] for st, lab in VGL])
RUNGS = R.get("rungs", []); MINUS = R.get("minus", [])
LAB = {nm: lab for nm, _, lab in RUNGS + MINUS}
def ladder():
    if not CL: return PENDING
    out = ""
    for k, t in (("ph", "Up the ladder: the phrase"), ("mid", "... the middle, A3 to E4 and back, mf"), ("lows", "... the low notes alone"), ("top", "... the top two octaves")):
        out += group(t, ["la-%s-%s" % (nm, k) for nm, _, _ in RUNGS], {"la-%s-%s" % (nm, k): LAB[nm] for nm, _, _ in RUNGS})
    for k, t in (("ph", "The best with each change taken out: the phrase"), ("mid", "... the middle, mf")):
        ids = ["la-h3-%s" % k] + ["la-%s-%s" % (nm, k) for nm, _, _ in MINUS]
        out += group(t, ids, dict([("la-h3-%s" % k, "The best")] + [("la-%s-%s" % (nm, k), LAB[nm]) for nm, _, _ in MINUS]))
    return out or PENDING

def window():
    pa = g(M, "player_vs_audience")
    if not pa: return PENDING
    lab = {"b12": "Base (round 11's points)", "h1": "+ 1", "h3": "The best"}
    return tab(["Player minus audience, phrase, against 1 kHz, dB", "2 kHz (the window: -3 to -8)", "3.2 kHz", "4 kHz (-5 to -12)", "6.3 kHz", "8 kHz (-6 to -15)"],
               [[lab[nm]] + ["%+.1f" % d[b] for b in ("2000", "3175", "4000", "6350", "8000")] for nm, d in pa.items()])
def checks():
    mu, ev, st = g(M, "muffle"), g(M, "evenness"), g(M, "stereo")
    if not (mu and ev and st): return PENDING
    rows = []
    for nm, full, lab in RUNGS + MINUS[:2]:
        rows.append([E(lab), " / ".join("%.1f" % mu[full][t]["above_2k_db"] for t in ("pp", "mf", "ff")), " / ".join("%.1f" % ev[full][v]["max_db"] for v in ("40", "64", "110")),
                     "%.2f / %.2f" % (st[full]["phrase"]["mono_loss_db"], st[full]["top"]["mono_loss_db"]), "%.2f / %.2f" % (st[full]["phrase"]["corr"], st[full]["top"]["corr"])])
    return tab(["Each rung", "Brightness check: middle above 2 kHz, dB, pp / mf / ff", "Neighbouring keys' worst step, dB, at 40 / 64 / 110",
                "Mono loss, dB: phrase / top passage", "Correlation: phrase / top passage"], rows)

def lidpart():
    lt = g(M, "lid")
    fit = json.load(open(os.path.join(HERE, "lidfit12.json")))
    ft = tab(["BiVib's closed minus open at the bench, against the rebuilt lid's at the player, dB"] + ["%d" % round(b) for b in fit["bands_hz"]],
             [["BiVib (the median of 14 notes)"] + ["%+.1f" % x for x in fit["target_db"]], ["The rebuilt lid, fitted"] + ["%+.1f" % x for x in fit["fit_db"]]])
    if not lt: return ft + PENDING
    ao = lt["aud_open_minus_closed"]
    t1 = tab(["Open minus closed at the audience, a held chord, octaves, dB (the research: within 1.5 under 250 Hz, 3 or more down at 2 to 4 kHz)"] + ["%s Hz" % b for b in ao],
             [["The best"] + ["%+.1f" % v for v in ao.values()]])
    lv = lt["level_closed_minus_open_lufs"]; tl = lt["tail_t60_s"]
    t2 = tab(["Closed against open", "Loudness, phrase, LUFS", "The cavity's tail, T60 at 150 Hz, s", "at 800 Hz, s"],
             [[pt.capitalize(), "%+.1f" % lv[pt], "-" if tl[pt]["150"] is None else "%.2f" % tl[pt]["150"], "-" if tl[pt]["800"] is None else "%.2f" % tl[pt]["800"]] for pt in ("player", "audience")])
    ptb = lt["player_treble"]; bands = list(next(iter(ptb.values())).keys())
    t3 = tab(["At the player, each state minus open, phrase, third octaves, dB (the research: 1 to 3 dB; BiVib: 1 to 4)"] + ["%s Hz" % b for b in bands],
             [[lid.capitalize()] + ["%+.1f" % ptb[lid][b] for b in bands] for lid in ptb])
    clips = ""
    for pt in ("player", "audience"):
        for k, t in (("ph", "the phrase"), ("ch", "a held chord")):
            clips += group("%s, %s: lid open, on the short stick, closed, removed" % (pt.capitalize(), t), ["lid-%s-%s-%s" % (pt, lid, k) for lid in ("open", "half", "closed", "removed")])
    return ft + t1 + t2 + t3 + clips

def knockpart():
    kt = g(M, "knock")
    clips = group("The middle, mf: one tap against the knock by key", ["kn-tap-mid", "kn-key-mid"])
    if not kt: return clips + PENDING
    KEYS = {"48": "C3", "60": "C4", "72": "C5"}
    t1 = tab(["Partials' peak over the knock's, first 100 ms, dB (Askenfelt: about 40 at C4); pp / mf / ff"] + list(KEYS.values()),
             [[{"tap": "One tap (round 11's at -20 dB)", "key": "By key"}[nm]] + [" / ".join("%.0f" % kt[nm]["askenfelt_db"]["%s-%d" % (k, v)] for v in (35, 70, 110)) for k in KEYS] for nm in kt])
    t2 = tab(["The knock alone", "Slope 800 Hz to 3.2 kHz, dB an octave (Keane: about -12)", "Spread of its bands 100 to 800 Hz, dB (Keane: flat)",
              "Neighbours' difference, 50 Hz to 1 kHz, RMS dB (the research: 1 to 3)", "... their mean, dB (the same envelope: near 0)", "Emergence at C7 / C8, ms (tens of ms)"],
             [[{"tap": "One tap", "key": "By key"}[nm], "%.1f" % kt[nm]["keane"]["slope_db_oct_800_3200"], "%.1f" % kt[nm]["keane"]["spread_db_100_800"],
               "%.1f" % (sum(x["rms_db"] for x in kt[nm]["neighbours"]) / len(kt[nm]["neighbours"])), "%.1f" % (sum(abs(x["mean_db"]) for x in kt[nm]["neighbours"]) / len(kt[nm]["neighbours"])),
               "%.0f / %.0f" % (kt[nm]["emergence_ms"]["96"], kt[nm]["emergence_ms"]["108"])] for nm in kt])
    return clips + t1 + t2

def rest():
    ck, co = g(M, "clicks"), g(M, "cost")
    if not (ck and co): return PENDING
    lab = {full: l for _, full, l in RUNGS + MINUS}
    t1 = tab(["Clicks, every / fast and broadband", "Phrase", "Top passage"], [[E(lab.get(m, m))] + ["%d / %d" % (c[x]["every"], c[x]["fast_broadband"]) for x in ("phrase", "top")] for m, c in ck.items()])
    t2 = tab(["Change (cumulative)", "Per cent of a core over the base, shared"], [[E(lab.get(m, m)), "%.2f" % (100 * x)] for m, x in co.items() if m != "base_per_voice"])
    return t1 + "<p>A voice: %.2f per cent of a core on this machine.</p>" % (100 * co["base_per_voice"]) + t2

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round twelve</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 12: the treble at the bench, the lid, the knock by key</h1>
<p class="soft">The listening page for "Round 12 of the piano" in <code>web/docs/lead-over-bed.md</code>, 8 Dec. A study: nothing is built. The owner's
research for it is <code>research-player.md</code> beside this page and, in round 11's folder, <code>research-lid.md</code> and <code>research-knock.md</code>.</p>
%(intro)s
<h2>0. Measured first</h2>
<h3>(a) Why the player heard the board so dark</h3>
%(w0a)s
%(diag)s
<h3>(b) The bench against recordings</h3>
%(w0b)s
%(bench)s
<h2>The ladder: base, +1, +1+2, +1+2+3</h2>
%(wlad)s
%(ladder)s
<h2>1. The board's high band and the player's seat</h2>
%(w1)s
%(window)s
%(checks)s
<h3>The treble's growth with touch, for round 13</h3>
%(wvel)s
%(velg)s
<h2>2. The lid, rebuilt</h2>
%(w2)s
%(lid)s
<h2>3. The knock by key</h2>
%(w3)s
%(knock)s
<h2>4. Clicks and costs</h2>
%(rest)s
<h2>5. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Is the best's treble at the player right now?</b></li>
<li><b>Do the lid states sound like a lid?</b></li>
<li><b>Is the knock by key better than one tap?</b></li>
</ol></div>
</main></body></html>
"""
fill = dict(W); fill.update(velg=VELG, css=CSS, diag=DIAG, bench=bench(), ladder=ladder(), window=window(), checks=checks(), lid=lidpart(), knock=knockpart(), rest=rest())
open(os.path.join(HERE, "index.html"), "w").write(page % fill)
print("index.html")
