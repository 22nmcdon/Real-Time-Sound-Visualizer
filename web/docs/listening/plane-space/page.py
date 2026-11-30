"""The Plane and Space study's page: index.html, from results.json and validate.json.

    python3 web/docs/listening/plane-space/page.py

Every number on the page is read from the results here, so a rerun of study.py
rewrites the page's figures; the prose around them states what they decided
when this was written (30 Nov), and says where a number would change a
recommendation.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pagebits as Hm  # the page's stylesheet and helpers

R = json.load(open(os.path.join(HERE, "results.json")))
V = json.load(open(os.path.join(HERE, "validate.json")))
P1, P2, P3, P4, P5 = (R["part%d" % i] for i in range(1, 6))
M1, M2, M3 = P1["measures"], P2["measures"], P3["measures"]
STAGES = ["mirror", "clip", "fold", "twist", "snap"]
SNAME = {"mirror": "Mirror (both)", "clip": "Clip", "fold": "Fold", "twist": "Twist 50", "snap": "Snap 5", "off": "Plane off"}
SRC = {"sine": "the base (sine)", "saw": "the base with Saw", "brass": "Velocity brass"}
n, esc, table, fig, clip, xy_svg, curve_svg = Hm.n, Hm.esc, Hm.table, Hm.fig, Hm.clip, Hm.xy_svg, Hm.curve_svg

def m1(src, stage, notes, mode="chord"): return M1["%s|%s|%s|%s" % (src, stage, notes, mode)]
def m2(src, stage, s, notes, mode, os_=2): return M2["%s|%s|%s|%s|%s|%d" % (src, stage, s, notes, mode, os_)]
def m3(src, move): return M3["%s|%s" % (src, move)]

# ---------------------------------------------------------------- numbers the prose quotes

def rng(vals, d=0):
    lo, hi = min(vals), max(vals)
    return n(lo, d) if round(lo, d) == round(hi, d) else "%s to %s" % (n(lo, d), n(hi, d))

grit_chord = {s: [m1(src, s, nn)["grit"] for src in SRC for nn in ("dyad", "triad")] for s in STAGES}
grit_each = {s: [m1(src, s, nn, "each")["grit"] for src in SRC for nn in ("dyad", "triad")] for s in STAGES}
grit_off = {src: [m1(src, "off", nn)["grit"] for nn in ("dyad", "triad")] for src in SRC}
louder = [m1(src, s, "triad", "each")["loud"] - m1(src, s, "triad")["loud"] for src in SRC for s in STAGES]
cost = {(c["factor"], c["stage"]): c for c in R["cost"]}
MODEL = {1: 3.3, 2: 30, 4: 60}
def units(f, st, soft=False):
    c = cost[(f, st)]
    return MODEL[f] * (c["voice_soft_ns"] if soft else c["voice_ns"]) / c["plane_ns"] * 2   # two passes: drawn and heard
unit2 = [units(2, s) for s in STAGES]; unit1 = [units(1, s) for s in STAGES]; unit4 = [units(4, s) for s in STAGES]
fit2 = int(350 // (max(unit2) + 2))
snap_grit = [(m2(src, "snap", 0, "dyad", "chord")["grit"], m2(src, "snap", 1.0, "dyad", "chord")["grit"]) for src in SRC]
other_grit_moved = [abs(m2(src, s, 1.0, "dyad", "chord")["grit"] - m2(src, s, 0, "dyad", "chord")["grit"]) for src in SRC for s in ("mirror", "clip", "twist")]
fold_grit = [(m2(src, "fold", 0, "dyad", "chord")["grit"], m2(src, "fold", 1.0, "dyad", "chord")["grit"]) for src in SRC]
rest = R["at_rest"]
rest_ok = sum(r["identical"] for r in rest)
each_rest = [r for r in rest if r.get("each_samples_differ") is not None]
turn = P4["turn"]; tnull = P4["turn_null_land3ms"]
census = P5["census"]; owner = P5["owner"]

# ---------------------------------------------------------------- the page

def figure_row(items, scale=None):
    return '<div class="figs">' + "".join(items) + "</div>"

def part1_html():
    out = []
    head = ["Stage", "One note: harmonics over the fundamental", "centroid (harmonics)", "aliasing", "stair",
            "A3 + third: Chord", "Each note", "Triad: Chord", "Each note", "Triad louder in Each note"]
    for src, label in SRC.items():
        rows = []
        for st in ["off"] + STAGES:
            one = m1(src, st, "note")
            d_c, t_c = m1(src, st, "dyad"), m1(src, st, "triad")
            d_e = m1(src, st, "dyad", "each") if st != "off" else d_c
            t_e = m1(src, st, "triad", "each") if st != "off" else t_c
            rows.append([SNAME[st], n(one["rich"]), n(one["centroid"], 2), n(one["alias"]), n(one["stair"]),
                         n(d_c["grit"]), n(d_e["grit"]), n(t_c["grit"]), n(t_e["grit"]),
                         "-" if st == "off" else "%+.1f dB" % (t_e["loud"] - t_c["loud"])])
        out.append("<h3>From %s%s</h3>" % (label, " (Clip and Fold at a radius of %d)" % R["radius"][src]))
        out.append(table(head, rows, numeric=set(range(1, 10)),
                         hot=lambda r, c, v: c in (5, 7) and v not in ("-",) and float(v) > -20))
        figs = [fig(xy_svg(P1["pictures"]["%s|off|chord" % src], label="off"), "Plane off, A3 and its third", P1["clips"]["%s|off|chord" % src])]
        for st in STAGES:
            for mode in ("chord", "each"):
                figs.append(fig(xy_svg(P1["pictures"]["%s|%s|%s" % (src, st, mode)], label=st + " " + mode),
                                "%s, %s" % (SNAME[st], "Chord" if mode == "chord" else "Each note"), P1["clips"]["%s|%s|%s" % (src, st, mode)]))
        out.append(figure_row(figs))
        notes = [fig(xy_svg(P1["pictures"]["%s|%s|note" % (src, st)], label=st), "%s, one note" % SNAME[st]) for st in ["off"] + STAGES]
        out.append(figure_row(notes))
    return "".join(out)

def cost_html():
    rows = []
    for f in (1, 2, 4):
        for st in STAGES:
            c = cost[(f, st)]
            rows.append(["%dx" % f, SNAME[st], n(c["plane_ns"], 0), n(c["voice_ns"], 0), n(c["voice_soft_ns"], 0),
                         n(units(f, st), 1), n(units(f, st, True), 1), str(int(350 // (units(f, st) + 2)))])
    return table(["Oversampling", "Stage", "The Plane's pass, ns a sample", "One voice's bend", "with Soft 100",
                  "Units a voice (drawn and heard)", "with Soft 100", "Saw voices in 350 units"], rows, numeric=set(range(2, 8)))

def part2_html():
    out = []
    for st in STAGES:
        rows = []
        for s in (0, 0.3, 0.6, 1.0):
            sn, wn = m2("sine", st, s, "note", "chord"), m2("saw", st, s, "note", "chord")
            w1 = m2("saw", st, s, "note", "chord", 1)
            rows.append(["%d" % (s * 100), n(sn["above"]), n(sn["alias"]), n(sn["stair"]), n(wn["alias"]), n(w1["alias"]),
                         n(m2("sine", st, s, "dyad", "chord")["grit"]), n(m2("saw", st, s, "dyad", "chord")["grit"]),
                         n(m2("brass", st, s, "dyad", "chord")["grit"]),
                         n(m2("saw", st, s, "dyad", "each")["grit"]), n(m2("saw", st, s, "dyad", "each", 1)["grit"])])
        curves = [P2["curves"]["%s|%s" % (st, float(s))] for s in (0, 0.3, 0.6, 1.0)]
        cap = {"twist": "the angle turned, against the distance (a twist of pi)", "snap": "the step drawn four times larger, to be seen"}.get(st, "out against in, a radius of 0.4")
        out.append("<h3>%s</h3>" % SNAME[st])
        out.append('<div class="figs">' + fig(curve_svg(curves, label=st), "The curve at Soft 0, 30, 60, 100 (charcoal, gold, sage, rust): " + cap) +
                   "".join(fig(xy_svg(P2["pictures"]["saw|%s|%s|%s" % (st, s, mode)]), "Soft %d, %s" % (s * 100, "Chord" if mode == "chord" else "Each note"),
                               P2["clips"]["saw|%s|%s|%s" % (st, s, mode)]) for s in (0, 0.3, 0.6, 1.0) for mode in ("chord", "each")) + "</div>")
        out.append(table(["Soft", "Sine, one note: above 10 kHz", "aliasing", "stair", "Saw, one note: aliasing", "at 1x",
                          "A3 + third, Chord: sine", "saw", "brass", "Each note: saw", "at 1x"], rows, numeric=set(range(1, 11))))
    return "".join(out)

MOVE_NAME = {"none": "As it is", "turn22": "Turn 22.5", "turn45": "Turn 45", "turn90": "Turn 90", "turn45swing": "Turn 45, held (safe)", "turn90swing": "Turn 90, held at 45 (safe)",
             "spin01": "Spin 0.1 Hz", "spin05": "Spin 0.5 Hz (a bar at 120)",
             "spin05swing": "Spin 0.5 Hz, a swing (safe)", "spin05safe": "Spin 0.5 Hz, triangle swing (first try, rejected)", "width0": "Width 0", "width50": "Width 50", "width150": "Width 150",
             "crossplain": "Crossfeed 50, plain", "cross50": "Crossfeed 50, headphone", "offset05": "Offset 0.5 ms", "offset2": "Offset 2 ms",
             "offset10": "Offset 10 ms"}
SPACE_SRC = {"saw": "Saw, one note", "brass": "Velocity brass, one note", "chord": "Saw, A3 and its third", "mono": "Saw drawn and heard as a line (Width 0)"}

def part3_html():
    out = []
    for sk, label in SPACE_SRC.items():
        rows = []
        for mk, name in MOVE_NAME.items():
            v = m3(sk, mk)
            rows.append([name, n(v["mono"]), "%+.1f" % v["mono_moved"], n(v["corr"], 2), "%+.1f" % v["loud"], n(v["added"]), "%+.1f" % v["comb"]])
        out.append("<h3>%s</h3>" % label)
        out.append(table(["Move", "Mono sum against both ears (dB)", "moved by the move", "Correlation", "Level, both ears", "New partials (dB)",
                          "Largest mono-sum harmonic change (dB)"], rows, numeric=set(range(1, 7)),
                         hot=lambda r, c, v: (c == 2 and float(v) < -2.5) or (c == 6 and float(v) < -6) or (c == 5 and float(v) > -50)))
        if sk in ("chord", "mono"):
            figs = []
            for mk, name in MOVE_NAME.items():
                key = "%s|%s" % (sk, mk)
                if key not in P3["pictures"]: continue
                cap = name
                a = P3["clips"].get(key)
                if a: cap += '<audio controls preload="none" src="%s"></audio>' % esc(a)
                if "%s|mono" % key in P3["clips"]:
                    cap += 'summed to mono:<audio controls preload="none" src="%s"></audio>' % esc(P3["clips"]["%s|mono" % key])
                figs.append(fig(xy_svg(P3["pictures"][key]), cap))
            out.append(figure_row(figs))
    return "".join(out)

LOOP_NAME = {"none": "No Space", "spin01": "Spin 0.1 Hz", "spin05": "Spin 0.5 Hz", "spin05swing": "Spin 0.5 Hz, a swing (safe)",
             "spin05safe": "Spin 0.5 Hz, triangle swing (rejected)", "turn45": "Turn 45",
             "offset2": "Offset 2 ms", "offset10": "Offset 10 ms", "width150": "Width 150"}
LOOP_SRC = {"loop": "The base, Scan 60, Picture 80", "brass": "Velocity brass as shipped (Settled)", "open": "The base, loop open: the null"}

def part4_html():
    rows = []
    for sk, sl in LOOP_SRC.items():
        for mk, ml in LOOP_NAME.items():
            v = P4["moves"]["%s|%s" % (sk, mk)]
            rows.append([sl if mk == "none" else "", ml,
                         n(v["suite"]["early"], 3), n(v["suite"]["late"], 3), "/".join(sorted(set(v["suite"]["verdicts"]))),
                         n(v["picture"]["late"], 3), "/".join(sorted(set(v["picture"]["verdicts"]))),
                         n(v["heard"]["late"], 3), "/".join(sorted(set(v["heard"]["verdicts"])))])
    t1 = table(["Sound", "Space", "Suite's probe: early", "late", "reads", "Picture, both lanes: late", "reads", "Heard, both ears: late", "reads"],
               rows, numeric={2, 3, 5, 7})
    trows = []
    for sk in ("open", "loop", "brass"):
        for r in ("12.5", "25", "-25"):
            v = turn["%s|%s" % (sk, r)]
            trows.append([LOOP_SRC[sk] if r == "12.5" else "", {"12.5": "45 degrees", "25": "90", "-25": "-90"}[r],
                          n(v["identical"]), "%.2g" % v["max_diff"], n(v["spectral"], 3),
                          n(tnull.get(sk), 3) if sk in tnull else "0 (the bit)", "%+.2f" % (v["loud_b"] - v["loud_a"])])
    t2 = table(["Sound", "Today's Turn", "Heard the same to the bit", "Largest sample difference", "Spectral distance from Turn 0",
                "The key 3 ms later (the loop's own chaos)", "Level change, dB"], trows, numeric={3, 4, 5, 6})
    return t1, t2

def part5_html():
    rows = [[esc(b["name"]), "bank", esc(", ".join("%s %s" % kv for kv in b["uses"].items()))] for b in census["bank"]]
    rows += [[esc(b["name"]), "corpus", esc(", ".join("%s %s" % kv for kv in b["uses"].items()))] for b in census["corpus"]]
    rows += [["The owner's code", "owner", esc(", ".join("%s %s" % kv for kv in census["owner"].items()))]]
    t1 = table(["Setup", "Where", "The Plane's fields it uses away from their defaults"], rows)
    o = owner
    names = {"chord": "Chord, Soft 0 (what an old code would load as)", "linear_after": "Scale X and Y moved after the bend (into Space)",
             "each": "Each note", "each_soft30": "Each note, Soft 30", "chord_soft30": "Chord, Soft 30"}
    orows = [["Null: the key 3 ms later", n(o["null_land3ms"][0], 3), "%+.2f" % o["null_land3ms"][1], n(o["open_null_land3ms"][0], 3), "-"],
             ["Null: a different chord (C#5 for D5)", n(o["null_other_chord"][0], 3), "%+.2f" % o["null_other_chord"][1], "-", "-"]]
    for k, nm in names.items():
        orows.append([nm, n(o[k]["distance"][0], 3), "%+.2f" % o[k]["distance"][1], n(o["open"][k][0], 3), n(o[k]["grit"])])
    t2 = table(["Change", "Distance from today (as played: Scan 100, Picture 96)", "Level", "Distance with the loop open (Scan 0, Picture 0)", "Chord grit"],
               orows, numeric={1, 2, 3, 4})
    figs = figure_row([fig(xy_svg(o["pictures"]["today"]), "Today", o["clips"]["today"]),
                       fig(xy_svg(o["pictures"]["each"]), "Each note", o["clips"]["each"]),
                       fig("", "Each note, Soft 30", o["clips"]["each_soft30"]),
                       fig("", "Scale moved after the bend", o["clips"]["linear_after"])])
    return t1, t2, figs

def validate_html():
    rows = [[esc(c["name"]), "ok" if c["ok"] else "FAIL", esc(", ".join(c["red_under"]))] for c in V["checks"]]
    return table(["Check on a reference whose answer is known", "Reading", "Red under (the nulls)"], rows)

PAGE = open(os.path.join(HERE, "prose.html")).read()

def main():
    t4a, t4b = part4_html()
    t5a, t5b, t5f = part5_html()
    blocks = {
        "PART1": part1_html(), "COST": cost_html(), "PART2": part2_html(), "PART3": part3_html(),
        "PART4_MOVES": t4a, "PART4_TURN": t4b, "PART5_CENSUS": t5a, "PART5_OWNER": t5b, "PART5_FIGS": t5f, "VALIDATE": validate_html(),
    }
    # the prose's numbers: {name} fields read from the results above
    nums = dict(
        rest_ok=rest_ok, rest_n=len(rest),
        each_rest_samples=max(r["each_samples_differ"] for r in each_rest), each_rest_db=n(max(r["each_max_db"] or -200 for r in each_rest)),
        grit_chord_mirror=rng(grit_chord["mirror"]), grit_chord_fold=rng(grit_chord["fold"]), grit_chord_clip=rng(grit_chord["clip"]),
        grit_chord_twist=rng(grit_chord["twist"]), grit_chord_snap=rng(grit_chord["snap"]),
        grit_each_mirror=rng(grit_each["mirror"]), grit_each_fold=rng(grit_each["fold"]), grit_each_clip=rng(grit_each["clip"]),
        grit_each_twist=rng(grit_each["twist"]), grit_each_snap=rng(grit_each["snap"]),
        off_sine=rng(grit_off["sine"]), off_saw=rng(grit_off["saw"]), off_brass=rng(grit_off["brass"]),
        louder=rng(louder, 1), unit2=rng(unit2), unit1=rng(unit1, 1), unit4=rng(unit4), fit2=fit2,
        snap_grit=", ".join("%s to %s" % (n(a), n(b)) for a, b in snap_grit),
        other_grit_moved=n(max(other_grit_moved), 1),
        fold_grit=", ".join("%s to %s" % (n(a), n(b)) for a, b in fold_grit),
        **{k: v for k, v in EXTRA().items()},
    )
    page = PAGE
    for k, v in blocks.items(): page = page.replace("<!--%s-->" % k, v)
    for k, v in nums.items(): page = page.replace("{%s}" % k, str(v))
    head = ('<!doctype html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>The Plane and Space</title>\n<!-- The Plane and Space study (30 Nov). study.py renders and measures through the core, page.py writes\n'
            '     this from results.json and prose.html. Nothing here changes the instrument. -->\n<style>%s</style>\n</head>\n<body>\n<main>\n' % Hm.STYLE)
    leftover = [w for w in __import__("re").findall(r"\{[a-z0-9_]+\}", page)]
    assert not leftover, leftover
    open(os.path.join(HERE, "index.html"), "w").write(head + page + "\n</main>\n</body>\n</html>\n")
    print("index.html", os.path.getsize(os.path.join(HERE, "index.html")))

def EXTRA():
    """Numbers for parts 3 to 5, read once the run is in."""
    s = lambda k, f: m3(k.split("|")[0], k.split("|")[1])[f]
    return dict(
        mono_turn90=n(s("mono|turn90", "mono_moved")), mono_turn45=n(s("mono|turn45", "mono_moved")),
        mono_turn90held=n(s("mono|turn90swing", "mono_moved")), mono_swing=n(s("mono|spin05swing", "mono_moved")),
        mono_spin05=n(s("mono|spin05", "mono_moved")), mono_spin01=n(s("mono|spin01", "mono_moved")),
        swing_added=rng([s(k + "|spin05swing", "added") for k in ("saw", "brass", "chord", "mono")]),
        tri_added=rng([s(k + "|spin05safe", "added") for k in ("saw", "chord", "mono")]),
        floor_added=rng([s(k + "|none", "added") for k in ("saw", "brass", "chord", "mono")]),
        open_swing_late=n(P4["moves"]["open|spin05swing"]["heard"]["late"], 3), open_tri_late=n(P4["moves"]["open|spin05safe"]["heard"]["late"], 3),
        mono_off05=n(s("mono|offset05", "comb")), mono_off2=n(s("mono|offset2", "comb")), mono_off10=n(s("mono|offset10", "comb")),
        mono_off2_loss=n(s("mono|offset2", "mono_moved")),
        saw_turn90=n(s("saw|turn90", "mono_moved")), saw_turn45=n(s("saw|turn45", "mono_moved")),
        cross_plain_corr=n(s("saw|crossplain", "corr"), 2), width_spin_added=n(s("saw|spin05", "added")),
        brass_turn_added=n(max(s("brass|turn45", "added"), s("brass|turn90", "added"))),
        brass_spin_added=n(s("brass|spin05", "added")),
        turn_brass=rng([turn["brass|%s" % r]["spectral"] for r in ("12.5", "25", "-25")], 2), turn_brass_null=n(tnull["brass"], 3),
        turn_loop=rng([turn["loop|%s" % r]["spectral"] for r in ("12.5", "25", "-25")], 2), turn_loop_null=n(tnull["loop"], 3),
        brass_none_late=n(P4["moves"]["brass|none"]["heard"]["late"], 3),
        brass_spin05_late=n(P4["moves"]["brass|spin05"]["heard"]["late"], 3), brass_spin01_late=n(P4["moves"]["brass|spin01"]["heard"]["late"], 3),
        brass_spin05safe_late=n(P4["moves"]["brass|spin05swing"]["heard"]["late"], 3),
        brass_spin05_suite=n(P4["moves"]["brass|spin05"]["suite"]["late"], 3), brass_spin01_suite=n(P4["moves"]["brass|spin01"]["suite"]["late"], 3),
        brass_off10_late=n(P4["moves"]["brass|offset10"]["heard"]["late"], 3), brass_turn45_late=n(P4["moves"]["brass|turn45"]["heard"]["late"], 3),
        open_spin_late=n(max(P4["moves"]["open|%s" % m]["heard"]["late"] for m in LOOP_NAME if "safe" not in m and "swing" not in m), 3),
        census_bank=len(census["bank"]), census_corpus=len(census["corpus"]), corpus_n=census["corpus_n"], bank_n=census["bank_n"],
        owner_each=n(owner["each"]["distance"][0], 3), owner_null=n(owner["null_land3ms"][0], 3), owner_after=n(owner["linear_after"]["distance"][0], 3),
        owner_open_each=n(owner["open"]["each"][0], 3), owner_open_after=n(owner["open"]["linear_after"][0], 3), owner_open_null=n(owner["open_null_land3ms"][0], 3),
        owner_each_loud="%+.1f" % owner["each"]["distance"][1], owner_today_equal="yes" if owner["today_bytes_equal_chord"] else "NO",
        n_checks=len(V["checks"]), n_fails=len(V["fails"]),
    )

if __name__ == "__main__":
    main()
