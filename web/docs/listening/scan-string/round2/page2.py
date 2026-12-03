"""Round 2's listening page: ../round2.html from results2.json and the measures in m-*.json.

    python3 web/docs/listening/scan-string/round2/page2.py
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from pagebits import STYLE, esc, table, n

R = json.load(open(os.path.join(HERE, "results2.json")))
CL = {c["id"]: c for c in R["clips"]}
M = {law: json.load(open(os.path.join(HERE, "m-%s.json" % law))) for law in ("even", "calm", "swing", "calm1", "calmhz", "swing2")}
OM = json.load(open(os.path.join(HERE, "openmod.json")))
OL = json.load(open(os.path.join(HERE, "openloop2.json")))
OL1 = json.load(open(os.path.join(HERE, "..", "tools", "openloop.json")))
NAMES = {"crossed": "Crossed hands", "pad": "Slow pad", "fifths": "Turning fifths", "saw": "A saw with Scan"}
LAWNAME = {"today": "Today", "even": "Round 1", "calm": "(a) Calm", "swing": "(b) Swing", "calm1": "(a), first try", "calmhz": "Calm above 2 Hz", "swing2": "(b), first try"}
LAWINK = {"today": "var(--text-soft)", "even": "var(--slate)", "calm": "var(--sage)", "swing": "var(--rust)"}
PH = R["phrase"]

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .lvl { color: var(--text-soft); font-size: 0.74rem; }
  .clip.today { border-left: 4px solid var(--line); } .clip.even { border-left: 4px solid var(--slate); }
  .clip.calm { border-left: 4px solid var(--sage); } .clip.swing { border-left: 4px solid var(--rust); }
  .clip svg { width: 100%; height: auto; display: block; margin-top: 4px; }
  .row { margin: 22px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .lawrow { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin: 6px 0 10px; }
  .lawhead { font-size: 0.8rem; color: var(--text-soft); margin: 10px 0 0; }
  .plain { font-size: 1.02rem; }
  .multi { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 10px; margin: 10px 0; }
  .panel { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 8px; }
  .panel b { color: var(--charcoal); font-size: 0.86rem; }
  .panel svg { width: 100%; height: auto; display: block; }
  .legend { font-size: 0.84rem; color: var(--text); margin: 6px 0; }
  .legend i { display: inline-block; width: 18px; height: 3px; vertical-align: middle; margin: 0 4px 0 12px; }
  details summary { cursor: pointer; color: var(--slate); }
"""

# ---------------------------------------------------------------- the small plot beside each clip
YMIN, YMAX = -60, -5
def course_svg(c, label):
    """The tremolo band's depth (2-8 Hz) over the phrase, in 2 s windows; today's faint behind it."""
    W, H, L, B, T = 220, 70, 24, 12, 4
    end = PH["end"]
    px = lambda t: L + (W - L - 4) * t / end
    py = lambda y: T + (H - T - B) * (YMAX - max(YMIN, min(YMAX, y))) / (YMAX - YMIN)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, H, esc(label))]
    for y in (-50, -30, -10):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (L, py(y), W - 4, py(y)))
        s.append('<text x="%d" y="%.1f" font-size="8" fill="var(--text-soft)" text-anchor="end">%d</text>' % (L - 3, py(y) + 3, y))
    for t, lab in ((PH["on1"], "chord"), (PH["off1"], "change"), (PH["off2"], "off")):
        s.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="var(--line)" stroke-dasharray="2 2"/>' % (px(t), T, px(t), H - B))
        s.append('<text x="%.1f" y="%d" font-size="8" fill="var(--text-soft)" text-anchor="middle">%s</text>' % (px(t), H - 2, lab))
    ref = CL["%s-today-000" % c["sound"]]["course"]
    def line(pts, ink, w, op=1):
        return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-opacity="%s" stroke-linejoin="round"/>' % (
            " ".join("%.1f,%.1f" % (px(t), py(y)) for t, y in pts), ink, w, op)
    if c["law"] != "today": s.append(line(ref, "var(--text-soft)", 1.2, 0.6))
    s.append(line(c["course"], LAWINK[c["law"]], 2))
    return "".join(s) + "</svg>"

def card(c):
    label = "Today (nought)" if c["law"] == "today" else "%s, String %d" % (LAWNAME[c["law"]], round(c["x"] * 100))
    held = (c["hold1"]["tremolo"] if c["law"] == "today" else c["hold1"]["tremolo"] - CL["%s-today-000" % c["sound"]]["hold1"]["tremolo"])
    lvl = ("tremolo while held: %s dB" % n(c["hold1"]["tremolo"])) if c["law"] == "today" else \
          ("tremolo while held: %s dB, %s%s dB on today" % (n(c["hold1"]["tremolo"]), "+" if held > 0 else "", n(round(held, 1))))
    return ('<div class="clip %s"><div class="name">%s</div><div class="lvl">%s</div><audio controls preload="none" src="%s"></audio>%s</div>'
            % (c["law"], esc(label), lvl, esc(c["audio"]), course_svg(c, label + ": the tremolo band over the phrase")))

def sound_block(sound):
    name, what = R["sounds"][sound]
    out = '<div class="row"><b>%s</b> <span class="what">%s.</span></div>' % (esc(name), esc(what))
    out += '<div class="lawrow">%s</div>' % card(CL["%s-today-000" % sound])
    for law in R["laws"]:
        out += '<div class="lawhead">%s</div><div class="lawrow">%s</div>' % (esc(LAWNAME[law]), "".join(
            card(CL["%s-%s-%03d" % (sound, law, round(x * 100))]) for x in R["points"]))
    return out

# ---------------------------------------------------------------- the travel: the tremolo band at every 5%
def travel_panel(sound, key, band="tremolo"):
    W, H, L, B, T = 230, 150, 30, 20, 8
    ymin, ymax = -60, -10
    px = lambda x: L + (W - L - 6) * x
    py = lambda y: T + (H - T - B) * (ymax - max(ymin, min(ymax, y))) / (ymax - ymin)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s: the tremolo band at every step">' % (W, H, esc(NAMES[sound]))]
    for y in (-50, -40, -30, -20):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (L, py(y), W - 6, py(y)))
        s.append('<text x="%d" y="%.1f" font-size="9" fill="var(--text-soft)" text-anchor="end">%d</text>' % (L - 4, py(y) + 3, y))
    for x in (0, 0.5, 1.0):
        s.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="%s">%d%%</text>' % (px(x), H - 5, "end" if x == 1 else ("start" if x == 0 else "middle"), round(x * 100)))
    for law in ("even", "calm", "swing"):
        rows = sorted([r for r in M[law] if r["sound"] == sound], key=lambda r: r["x"])
        pts = [(r["x"], tdb(r, key, band)) for r in rows]
        if law == "even":
            s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--text-soft)" stroke-dasharray="4 3"/>' % (L, py(pts[0][1]), W - 6, py(pts[0][1])))
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' %
                 (" ".join("%.1f,%.1f" % (px(x), py(y)) for x, y in pts), LAWINK[law]))
        for x, y in pts:
            s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="transparent"><title>%s at %d%%: %.1f dB</title></circle>' % (px(x), py(y), LAWNAME[law], round(x * 100), y))
    return '<div class="panel"><b>%s</b>%s</svg></div>' % (esc(NAMES[sound]), "".join(s))

def tdb(r, key, band="tremolo"):
    import math
    vals = [v[key][band] for v in r["layers"].values()]
    return round(10 * math.log10(sum(10 ** (v / 10) for v in vals) / len(vals)), 1)

def LEG(what): return ('<div class="legend">%s, dB, at every 5%% of the knob; the dashed line is today:'
       '<i style="background:var(--slate)"></i>Round 1<i style="background:var(--sage)"></i>(a) Calm<i style="background:var(--rust)"></i>(b) Swing</div>' % what)
travel1 = LEG("The tremolo band (2 to 8 Hz) while the first chord is held") + '<div class="multi">%s</div>' % "".join(travel_panel(s, "hold1") for s in NAMES)
travel2 = LEG("The swell band (0.25 to 2 Hz) in the three seconds after the change") + '<div class="multi">%s</div>' % "".join(travel_panel(s, "after", "swell") for s in NAMES)

def travel_table(key, band="tremolo"):
    xs = sorted({r["x"] for r in M["even"]})
    rows = []
    for x in xs:
        row = ["%d%%" % round(x * 100)]
        for s in NAMES:
            for law in ("even", "calm", "swing"):
                r = [q for q in M[law] if q["sound"] == s and q["x"] == x][0]
                row.append(n(tdb(r, key, band)))
        rows.append(row)
    return table(["Knob"] + ["%s, %s" % (NAMES[s], LAWNAME[l]) for s in NAMES for l in ("even", "calm", "swing")], rows, numeric=set(range(1, 13)))

def even_rows():
    rows = []
    for s in ("sine", "saw", "pad", "crossed"):
        for law, src in (("ring", OL1), ("even", OL1), ("calm", OL), ("swing", OL)):
            v = src[law][s]
            rows.append([{"sine": "A sine with Scan", **NAMES}[s], {"ring": "The prototype", **LAWNAME}[law], n(min(v)), n(max(v)), n(round(max(v) - min(v), 1))])
    return table(["Sound", "Law", "Smallest step, dB", "Largest step, dB", "Spread, dB"], rows, numeric={2, 3, 4})

def at(law, sound, x, key="hold1", band="tremolo"):
    return tdb([q for q in M[law] if q["sound"] == sound and q["x"] == x][0], key, band)

def why_rows():
    """Open loop against closed, round 1's law: the string on today's readings, and in the instrument."""
    rows = []
    for s in NAMES:
        for x in (0.5, 1.0):
            q = lambda xx: [r for r in M["even"] if r["sound"] == s and r["x"] == xx][0]["layers"]["A"]["hold1"]["tremolo"]
            rows.append([NAMES[s], "%d%%" % round(x * 100), n(q(0.0)), n(OM["even"][s][round(x * 10)]), n(q(x))])
    return table(["Sound (the lower hand's, for Crossed hands)", "Knob", "Today", "Round 1, open loop", "Round 1, in the instrument"], rows, numeric={2, 3, 4})

def tried_rows():
    rows = []
    for law, what, why in (
            ("calm1", "(a) with round 1's damping at full, 0.084", "Calm to 85%, then round 1's tremolo back at 90 and 100: the loop's own swing."),
            ("calmhz", "Round 1, but any harmonic ringing faster than 2 Hz held at critical",
             "The slow harmonics still swing loosely, and the loop turns their swing into tremolo."),
            ("swing2", "(b) calming over two of the pull's periods",
             "Calm, but firm again before a Breathing sound's new figure had arrived, so a change barely swung.")):
        worst = max((at(law, s, x) - at("even", s, 0.0), s, x) for s in NAMES for x in sorted({q["x"] for q in M[law]}) if x > 0)
        rows.append([esc(what), "%s%s dB (%s, %d%%)" % ("+" if worst[0] > 0 else "", n(round(worst[0], 1)), NAMES[worst[1]], round(worst[2] * 100)), esc(why)])
    return table(["Tried", "Most tremolo over today, while held", "Why it went"], rows)

PAGE = open(os.path.join(HERE, "page2.html.in")).read()

def summary_rows():
    rows = []
    for law in ("even", "calm", "swing"):
        row = [LAWNAME[law]]
        for s in NAMES:
            xs = sorted({q["x"] for q in M[law]})
            worst = max(at(law, s, x) - at("even", s, 0.0) for x in xs if x > 0)
            row.append(("+" if worst > 0 else "") + n(round(worst, 1)))
        rows.append(row)
    return table(["Law"] + [NAMES[s] for s in NAMES], rows, numeric={1, 2, 3, 4})

def click_rows():
    C2 = json.load(open(os.path.join(HERE, "clicks2.json")))
    rows = []
    for s in NAMES:
        get = lambda law, x, kick=0: [r["clicks"] for r in C2 if r["sound"] == s and r["law"] == law and r["x"] == x and r["kick"] == kick][0]
        rows.append([NAMES[s], str(get("today", 0))] + [str(get(l, x)) for l in ("even", "calm", "swing") for x in (0.5, 1.0)] + [str(get("calm", 1.0, 300))])
    wander = sorted(r["clicks"] for r in C2 if r["sound"] == "crossed" and 0 < r["x"] < 0.001)
    return table(["Sound", "Today"] + ["%s %d" % (LAWNAME[l], x) for l in ("even", "calm", "swing") for x in (50, 100)] + ["The null: (a) 100, its table stepped"],
                 rows, numeric=set(range(1, 9))), "%d to %d" % (wander[0], wander[-1])

def main():
    ct, cw = click_rows()
    v = dict(clicks=ct, click_wander=cw, style=STYLE, extra=EXTRA, rows="".join(sound_block(s) for s in NAMES), travel1=travel1, travel2=travel2,
             t_hold=travel_table("hold1"), t_after=travel_table("after", "swell"), even=even_rows(), why=why_rows(),
             tried=tried_rows(), summary=summary_rows())
    out = os.path.join(HERE, "..", "round2.html")
    open(out, "w").write(PAGE % v)
    print("round2.html", os.path.getsize(out))

if __name__ == "__main__":
    main()
