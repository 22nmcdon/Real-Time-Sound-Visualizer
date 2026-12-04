"""Round 3's listening page: ../round3.html from results3.json and the measures beside it.

    python3 web/docs/listening/scan-string/round3/page3.py
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
from pagebits import STYLE, esc, table, n
import long3 as L3

J = lambda name: json.load(open(os.path.join(HERE, name)))
R = J("results3.json")
CL = {c["id"]: c for c in R["clips"]}
AVG = J("avg.json")
TR = J("travel3.json")
PH = R["phrase"]
SOUNDS = ["crossed", "pad", "fifths", "saw"]
SHORT = {"crossed": "Crossed", "pad": "Pad", "fifths": "Fifths", "saw": "Saw"}
NAMES = {"crossed": "Crossed hands", "pad": "Slow pad", "fifths": "Turning fifths", "saw": "A saw with Scan"}
LAWNAME = {"today": "Today", "even": "Round 1", "calm": "(a) Calm", "swing": "(b) Swing", "slow": "(c) Slow string",
           "spread": "(d) Spread rates", "wander": "(e) Wandering rate", "drift": "(f) Drift"}
LAWWHAT = {
    "even": "Round 1's string, as you heard it in round 1.",
    "slow": "Round 1's loose string, slowed: its swing under about 0.8 Hz, its springs softer.",
    "spread": "Slow and loose, each harmonic swinging at its own rate, none at a simple ratio to another.",
    "wander": "Slow and loose, the whole string's rate drifting up and down as the picture's brightness drifts.",
    "drift": "(d) and (e) together: rates spread across the harmonics, and drifting with the picture.",
}
LAWINK = {"today": "var(--text-soft)", "even": "var(--slate)", "slow": "var(--gold)", "spread": "var(--sage)",
          "wander": "var(--rust)", "drift": "var(--charcoal)"}
NEW = ["slow", "spread", "wander", "drift"]

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .lvl { color: var(--text-soft); font-size: 0.74rem; line-height: 1.35; }
  .clip.today { border-left: 4px solid var(--line); } .clip.even { border-left: 4px solid var(--slate); }
  .clip.slow { border-left: 4px solid var(--gold); } .clip.spread { border-left: 4px solid var(--sage); }
  .clip.wander { border-left: 4px solid var(--rust); } .clip.drift { border-left: 4px solid var(--charcoal); }
  .clip svg { width: 100%; height: auto; display: block; margin-top: 4px; }
  .row { margin: 22px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .lawrow { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin: 6px 0 10px; }
  .lawhead { font-size: 0.8rem; color: var(--text-soft); margin: 10px 0 0; }
  .plain { font-size: 1.02rem; }
  .multi { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 10px; margin: 10px 0; }
  .panel { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 8px; }
  .panel b { color: var(--charcoal); font-size: 0.86rem; }
  .panel svg { width: 100%; height: auto; display: block; }
  .legend { font-size: 0.84rem; color: var(--text); margin: 6px 0; line-height: 1.9; }
  .legend i { display: inline-block; width: 18px; height: 3px; vertical-align: middle; margin: 0 4px 0 10px; }
  details summary { cursor: pointer; color: var(--slate); }
  td.good { color: var(--sage); font-weight: 600; }
"""

# ---------------------------------------------------------------- the line under each clip
def scale(sound):
    v = np.concatenate([np.abs(np.array(c["swell"]) + np.array(c["trem"])) for c in R["clips"] if c["sound"] == sound])
    return max(float(np.percentile(v, 99.5)), 1e-6)
SCALE = {s: scale(s) for s in SOUNDS}

def motion_svg(c, label):
    """The tables' motion over the phrase: the swell (under 2 Hz) in sage, the tremolo (2 to 8 Hz) in rust,
    both on one scale for every clip of the sound."""
    W, H, T, B = 240, 78, 4, 12
    end, fps = PH["end"], PH["fps"]
    m = SCALE[c["sound"]]
    px = lambda i: 2 + (W - 4) * (i / fps) / end
    mid = T + (H - T - B) / 2
    py = lambda y: mid - (H - T - B) / 2 * max(-1, min(1, y / m))
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, H, esc(label)),
         '<line x1="2" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (mid, W - 2, mid)]
    for t, lab in ((PH["on1"], "chord"), (PH["off1"], "change"), (PH["off2"], "off")):
        x = 2 + (W - 4) * t / end
        s.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="var(--line)" stroke-dasharray="2 2"/>' % (x, T, x, H - B))
        s.append('<text x="%.1f" y="%d" font-size="8" fill="var(--text-soft)" text-anchor="%s">%s</text>' % (x, H - 2, "start" if lab == "chord" else "middle", lab))
    for key, ink, w in (("swell", "var(--sage)", 1.6), ("trem", "var(--rust)", 1.1)):
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (
            " ".join("%.1f,%.1f" % (px(i), py(v)) for i, v in enumerate(c[key])), ink, w))
    return "".join(s) + "</svg>"

def card(c):
    label = "Today (nought)" if c["law"] == "today" else "%s, String %d" % (LAWNAME[c["law"]], round(c["x"] * 100))
    m = c["hold1"]
    lvl = "held: motion %s dB · %d%% under 2 Hz · regularity %.2f" % (n(m["motion"]), m["share"], m["acf"])
    return ('<div class="clip %s"><div class="name">%s</div><div class="lvl">%s</div><audio controls preload="none" src="%s"></audio>%s</div>'
            % (c["law"], esc(label), lvl, esc(c["audio"]), motion_svg(c, label + ": the motion over the phrase, swell and tremolo")))

def sound_block(sound):
    name, what = R["sounds"][sound]
    out = '<div class="row"><b>%s</b> <span class="what">%s.</span></div>' % (esc(name), esc(what))
    out += '<div class="lawhead">Today and round 1</div><div class="lawrow">%s</div>' % "".join(
        card(CL[i]) for i in ("%s-today-000" % sound, "%s-even-070" % sound, "%s-even-100" % sound))
    for law in NEW:
        out += '<div class="lawhead">%s. %s</div><div class="lawrow">%s</div>' % (esc(LAWNAME[law]), esc(LAWWHAT[law]), "".join(
            card(CL["%s-%s-%03d" % (sound, law, round(x * 100))]) for x in (0.4, 0.7, 1.0)))
    return out

# ---------------------------------------------------------------- the summary: three measures per law, three realisations each
def avg(key, s): return AVG[key][s]["hold1"]
def four(key, f): return " · ".join(f(avg(key, s)) for s in SOUNDS)
ROWS = [("today", None)] + [("even", x) for x in (0.4, 0.7, 1)] + [("calm", 1), ("swing", 1)] + [(l, x) for l in NEW for x in (0.4, 0.7, 1)]
def summary():
    rows = []
    for law, x in ROWS:
        key = "today" if law == "today" else "%s:%g" % (law, x)
        name = LAWNAME[law] + ("" if x is None else ", %d" % round(x * 100))
        rows.append([esc(name), four(key, lambda m: n(m["motion"])), four(key, lambda m: "%d" % m["share"]),
                     four(key, lambda m: n(m["tremolo"])), four(key, lambda m: "%.2f" % m["acf"])])
    head = ["Law, String", "Motion while held, dB", "Under 2 Hz, %", "Tremolo (2-8 Hz), dB", "Regularity, 0 to 1"]
    return table(head, rows)

# ---------------------------------------------------------------- the travel: motion and regularity at every 5%
def travel_panel(sound, key, lo, hi, ticks, fmt):
    W, H, L, B, T = 230, 150, 30, 20, 8
    px = lambda x: L + (W - L - 6) * x
    py = lambda y: T + (H - T - B) * (hi - max(lo, min(hi, y))) / (hi - lo)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s along the knob">' % (W, H, esc(NAMES[sound]))]
    for y in ticks:
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (L, py(y), W - 6, py(y)))
        s.append('<text x="%d" y="%.1f" font-size="9" fill="var(--text-soft)" text-anchor="end">%s</text>' % (L - 4, py(y) + 3, fmt(y)))
    for x in (0, 0.5, 1.0):
        s.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="%s">%d%%</text>' % (px(x), H - 5, "end" if x == 1 else ("start" if x == 0 else "middle"), round(x * 100)))
    t0 = avg("today", sound)[key]
    s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--text-soft)" stroke-dasharray="4 3"/>' % (L, py(t0), W - 6, py(t0)))
    for law in ["even"] + NEW:
        if law not in TR: continue
        pts = sorted((float(x), v[key]) for x, v in TR[law][sound].items())
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' %
                 (" ".join("%.1f,%.1f" % (px(x), py(y)) for x, y in pts), LAWINK[law], 2.4 if law == "drift" else 1.6))
        for x, y in pts:
            s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="transparent"><title>%s at %d%%: %s</title></circle>' % (px(x), py(y), LAWNAME[law], round(x * 100), fmt(y)))
    return '<div class="panel"><b>%s</b>%s</svg></div>' % (esc(NAMES[sound]), "".join(s))

LEG = ('<div class="legend">%s; the dashed line is today:' + "".join(
    '<i style="background:%s"></i>%s' % (LAWINK[l], esc(LAWNAME[l])) for l in ["even"] + NEW) + '</div>')
def travel(key, what, lo, hi, ticks, fmt):
    return LEG % what + '<div class="multi">%s</div>' % "".join(travel_panel(s, key, lo, hi, ticks, fmt) for s in SOUNDS)

def worst_trem():
    rows = []
    for law in ["even"] + NEW:
        if law not in TR: continue
        row = [esc(LAWNAME[law])]
        for s in SOUNDS:
            t0 = avg("today", s)["tremolo"]
            w = max((v["tremolo"] - t0, float(x)) for x, v in TR[law][s].items() if float(x) > 0)
            row.append("%s%s (%d%%)" % ("+" if w[0] > 0 else "", n(round(w[0], 1)), round(w[1] * 100)))
        rows.append(row)
    return table(["Law"] + [NAMES[s] for s in SOUNDS], rows)

# ---------------------------------------------------------------- the checks
def nulls_table():
    rows = []
    for k, v in L3.nulls(0).items():
        rows.append([esc(k), n(v["motion"]), "%d" % v["share"], "%.2f" % v["acf"]])
    return table(["Synthetic levels", "Motion, dB", "Under 2 Hz, %", "Regularity"], rows)

def even_rows():
    OL = json.load(open(os.path.join(HERE, "openloop3.json")))
    rows = []
    for s in ("sine", "saw", "pad", "crossed"):
        for law in ["even"] + NEW:
            v = OL[law][s]
            rows.append([{"sine": "A sine with Scan", **NAMES}[s], LAWNAME[law], n(min(v)), n(max(v)), n(round(max(v) - min(v), 1))])
    return table(["Sound", "Law", "Smallest step, dB", "Largest step, dB", "Spread, dB"], rows)

def rest_line():
    r = J("rest3.json")
    ok = all(x["at_nought"] for x in r); nl = all(x["null_differs"] for x in r)
    return "%d of %d renders at nought the same to the bit as today; the null, a ten-thousandth, differs in %d of %d." % (
        sum(x["at_nought"] for x in r), len(r), sum(x["null_differs"] for x in r), len(r))

def click_rows():
    C3 = J("clicks3.json")
    rows = []
    for s in SOUNDS:
        get = lambda law, x, kick=0: [r["clicks"] for r in C3 if r["sound"] == s and r["law"] == law and r["x"] == x and r["kick"] == kick][0]
        rows.append([NAMES[s], str(get("today", 0))] + [str(get(l, x)) for l in NEW for x in (0.5, 1.0)] + [str(get("drift", 1.0, 300))])
    return table(["Sound", "Today"] + ["%s %d" % (LAWNAME[l][:3], x) for l in NEW for x in (50, 100)] + ["Null"], rows)

def runaway_rows():
    RA = J("runaway3.json")
    rows = []
    for r in RA:
        rows.append([NAMES[r["sound"]], ("The null: negative damping" if r["null"] else LAWNAME[r["law"]]),
                     " · ".join(n(v) for v in r["size"]), " · ".join(n(v) for v in r["motion"])])
    return table(["Sound", "Law at 100", "Table's size, dB, each 15 s", "Motion, dB, each 15 s"], rows)

PAGE = open(os.path.join(HERE, "page3.html.in")).read()

VERDICT = """<div class="box decide-box"><span class="tag decide">What it says</span><ul>
<li><b>Round 1 at 100</b> moves the most of the old laws, but 13 to 64%% of its motion is tremolo, and it
peaks at about once a second (0.9 to 2 Hz) with a regularity up to 0.64.</li>
<li><b>(a) and (b)</b> move no more than today, as you heard: their motion is within 5 dB of today's at
100, and on Turning fifths and the saw (b) is more regular than today (0.85 and 0.95), because it smooths
away everything but the chord's own slow beat.</li>
<li><b>(f) Drift at 100</b> moves as much as round 1 within 2 dB on all four sounds (-18.3, -12.8, -13.8
and -12.0 dB against round 1's -16.3, -12.5, -11.8 and -12.4), with 92 to 99%% of it under 2 Hz (round 1's
36 to 87%%), its tremolo under today's on three sounds and 1.2 dB over on the saw, and a regularity of 0.29
to 0.45, under round 1's on three sounds (not Turning fifths, 0.42 against 0.33) and under today's on three.</li>
<li><b>(c) Slow string</b> moves most, but the loop pulls it back into a regular swing near the top on
Crossed hands (regularity 0.67, its tremolo 6 to 9 dB over today's from 75%%). <b>(d)</b> and <b>(e)</b>
wander too (regularity 0.28 to 0.44 at 100), each with up to 3 dB less motion than (f) on every sound but the saw.</li>
<li><b>On one knob, the motion arrives late.</b> Every new law is close to today below about 75%%: a swing
slow enough not to pulse only comes where the path's pull is under about 1 Hz. The design document says
what two knobs would change.</li></ul></div>"""

REMEASURE = """Today's tremolo while held moved by less than 1 dB on every sound (-36.1, -24.7, -26.1 and -21.9 dB
against round 2's -35.3, -24.5, -26.9 and -21.9), and round 1's by -3 to +6 dB at single points, in both
directions, on the three sounds with a Picture amount; the saw, which has none, is the same to a tenth
at every point. Moves in both directions, only where the loop is closed, read as the loop's own wander
rather than a shift, and removing the push changed none of round 2's conclusions: round 1's tremolo is
still 6 to 9 dB over today's at 40 and 70."""

TRIED = """<ul>
<li><b>(c) with its pull at 0.4 Hz and round 1's shared damping.</b> The most motion of anything (-8 to -13.5 dB),
but it sat on the chord's own 0.37 Hz beat and doubled it: regularity 0.63 to 0.91. Moved to 0.55 Hz.</li>
<li><b>Damping at 0.06 of critical rather than a tenth.</b> More motion still, but the loop's swing came back
above 2 Hz: the tremolo up to 5 dB over today's on the pad and Turning fifths.</li>
<li><b>(e)'s drift smoothed over 3 s rather than 1.5.</b> Slower drift, and on Crossed hands the string had time
to settle into one tempo between moves: regularity 0.76.</li>
<li><b>Each law placed u = S<sup>0.15</sup></b>, to bring the motion lower on the knob. It moved the middle a
little (Turning fifths at 70) and not the rest, and made the first steps the largest of any law (-8 dB) and
the spread up to 22 dB. A second knob does this job better.</li>
</ul>"""


def main():
    v = dict(style=STYLE, extra=EXTRA, summary=summary(), rows="".join(sound_block(s) for s in SOUNDS),
             t_motion=travel("motion", "Motion while held (0.25 to 8 Hz), dB, at every 5% of the knob", -30, -5, (-25, -20, -15, -10), lambda y: "%d" % y),
             t_trem=travel("tremolo", "Tremolo while held (2 to 8 Hz), dB, at every 5% of the knob", -55, -10, (-50, -40, -30, -20), lambda y: "%d" % y),
             t_acf=travel("acf", "Regularity while held, 0 (a wander) to 1 (a metronome), at every 5% of the knob", 0, 1, (0.25, 0.5, 0.75), lambda y: "%.2f" % y),
             worst=worst_trem(), verdict=VERDICT, remeasure=REMEASURE, tried=TRIED, smallest="-34",
             clicknote="No law adds a click on the pad or Turning fifths; the saw counts its own ninety or so note changes with every law, and Crossed hands 3 to 6 against today's 2, the loop's wander (round 2 found 1 to 4 at a ten-thousandth). As in round 2 the null does not trip: the voice crossfades into every new table, so a table cannot click, and the build's click check needs the null the design describes.",
             runnote="Under every law the table's size holds within about 1 dB across the 90 seconds and its motion does not grow. The null's grows until the string overflows within 30 seconds, and its table goes dark (the -120s), which the build's check reads as the failure it is.",
             nulls=nulls_table(), even=even_rows(), rest=rest_line(), clicks=click_rows(), runaway=runaway_rows())
    out = os.path.join(HERE, "..", "round3.html")
    open(out, "w").write(PAGE % v)
    print("round3.html", os.path.getsize(out))

if __name__ == "__main__":
    main()
