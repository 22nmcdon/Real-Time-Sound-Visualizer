"""Round 4's listening page: ../round4.html from results4.json, pace4.json and arc4.json.

    python3 web/docs/listening/scan-string/round4/page4.py

The page is filled by named placeholders ({{name}}) rather than %-formatting, so no value's per cent sign
can come out doubled (round 3's page printed "%%" where a value carried one).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from pagebits import STYLE, esc, table, n

J = lambda name: json.load(open(os.path.join(HERE, name)))
R = J("results4.json")
CL = {c["id"]: c for c in R["clips"]}
PH = R["phrase"]
SOUNDS = ["crossed", "pad", "fifths", "saw"]
NAMES = {"crossed": "Crossed hands", "pad": "Slow pad", "fifths": "Turning fifths", "saw": "A saw with Scan"}
PACES = [(0, "slow end", "0.25 Hz, wandering an octave and a half either way"),
         (44, "default", "0.50 Hz, wandering an octave: round 3's (f) at full, and the one-knob law"),
         (100, "fast end", "1.20 Hz, wandering a third of an octave")]
INK = {0: "var(--sage)", 44: "var(--charcoal)", 100: "var(--rust)"}

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .lvl { color: var(--text-soft); font-size: 0.74rem; line-height: 1.35; }
  .clip.today { border-left: 4px solid var(--line); } .clip.p0 { border-left: 4px solid var(--sage); }
  .clip.p44 { border-left: 4px solid var(--charcoal); } .clip.p100 { border-left: 4px solid var(--rust); }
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
"""

def scale(sound):
    v = np.concatenate([np.abs(np.array(c["swell"]) + np.array(c["trem"])) for c in R["clips"] if c["sound"] == sound])
    return max(float(np.percentile(v, 99.5)), 1e-6)
SCALE = {s: scale(s) for s in SOUNDS}

def motion_svg(c, label):
    """The tone's colour moving over the phrase: the swell (under 2 Hz) in sage, the tremolo (2 to 8 Hz) in rust,
    on one scale for every clip of the sound (round 3's line)."""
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

def measures_line(m):
    return "held: motion %s dB · %d%% under 2 Hz · regularity %.2f" % (n(m["motion"]), m["share"], m["acf"])

def card(c):
    label = "Today (String nought)" if c["x"] == 0 else "String %d, Pace %d" % (c["x"], c["pace"])
    cls = "today" if c["x"] == 0 else "p%d" % c["pace"]
    return ('<div class="clip %s"><div class="name">%s</div><div class="lvl">%s</div><audio controls preload="none" src="%s"></audio>%s</div>'
            % (cls, esc(label), measures_line(c["hold1"]), esc(c["audio"]), motion_svg(c, label + ": the motion over the phrase")))

def sound_block(sound):
    name, what = R["sounds"][sound]
    out = '<div class="row"><b>%s</b> <span class="what">%s.</span></div>' % (esc(name), esc(what))
    out += '<div class="lawhead">Today</div><div class="lawrow">%s</div>' % card(CL["%s-s000-p044" % sound])
    for p, short, what_ in PACES:
        out += '<div class="lawhead">Pace %d, its %s: %s</div><div class="lawrow">%s</div>' % (p, short, esc(what_), "".join(
            card(CL["%s-s%03d-p%03d" % (sound, x, p)]) for x in (40, 70, 100)))
    return out

def summary():
    four = lambda c, f: " · ".join(f(CL[c % s]["hold1"]) for s in SOUNDS)
    rows = [["Today", four("%s-s000-p044", lambda m: n(m["motion"])), four("%s-s000-p044", lambda m: "%d" % m["share"]),
             four("%s-s000-p044", lambda m: "%.2f" % m["acf"])]]
    for p, short, _ in PACES:
        for x in (40, 70, 100):
            k = "%%s-s%03d-p%03d" % (x, p)
            rows.append(["String %d, Pace %d" % (x, p), four(k, lambda m: n(m["motion"])), four(k, lambda m: "%d" % m["share"]),
                         four(k, lambda m: "%.2f" % m["acf"])])
    return table(["Knobs", "Motion while held, dB", "Under 2 Hz, %", "Regularity, 0 to 1"], rows)

def travel_panel(sound, key, lo, hi, ticks, fmt):
    W, H, L, B, T = 230, 150, 30, 20, 8
    px = lambda x: L + (W - L - 6) * x / 100
    py = lambda y: T + (H - T - B) * (hi - max(lo, min(hi, y))) / (hi - lo)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s along String">' % (W, H, esc(NAMES[sound]))]
    for y in ticks:
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (L, py(y), W - 6, py(y)))
        s.append('<text x="%d" y="%.1f" font-size="9" fill="var(--text-soft)" text-anchor="end">%s</text>' % (L - 4, py(y) + 3, fmt(y)))
    for x in (0, 50, 100):
        s.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="%s">%d</text>' % (px(x), H - 5, "end" if x == 100 else ("start" if x == 0 else "middle"), x))
    tr = {int(k): v for k, v in R["travel"][sound].items()}
    t0 = tr[0][key]
    s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--text-soft)" stroke-dasharray="4 3"/>' % (L, py(t0), W - 6, py(t0)))
    pts = sorted(tr.items())
    s.append('<polyline points="%s" fill="none" stroke="var(--charcoal)" stroke-width="2" stroke-linejoin="round"/>' %
             " ".join("%.1f,%.1f" % (px(x), py(v[key])) for x, v in pts))
    for x, v in pts:
        s.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="var(--charcoal)"><title>String %d: %s</title></circle>' % (px(x), py(v[key]), x, fmt(v[key])))
    return '<div class="panel"><b>%s</b>%s</svg></div>' % (esc(NAMES[sound]), "".join(s))

def travel(key, what, lo, hi, ticks, fmt):
    return ('<div class="legend">%s, at every tenth of String with Pace at 44; the dashed line is today.</div>' % what +
            '<div class="multi">%s</div>' % "".join(travel_panel(s, key, lo, hi, ticks, fmt) for s in SOUNDS))

def pace_rows():
    P = J("pace4.json")
    rows = [["(f) Drift at 100, round 3's"] + [" · ".join(n(P["f"][s][k]) if k == "motion" else ("%d" % P["f"][s][k] if k == "share" else "%.2f" % P["f"][s][k])
                                                       for s in SOUNDS) for k in ("motion", "share", "acf")] + ["-"]]
    for p, v in sorted(P["pace"].items(), key=lambda kv: int(kv[0])):
        m = v["measures"]
        rows.append(["String 100, Pace %s" % p] + [" · ".join(n(m[s][k]) if k == "motion" else ("%d" % m[s][k] if k == "share" else "%.2f" % m[s][k])
                                                         for s in SOUNDS) for k in ("motion", "share", "acf")] + [n(v["distance"], 2)])
    return table(["Knobs", "Motion, dB", "Under 2 Hz, %", "Regularity", "Distance from (f)"], rows)

def ladder_rows():
    A = J("arc4.json")
    rows = []
    for key, label in (("SL_springsU0=0.3 SL_springsU1=1 SL_dampLeg=0.6 n1=10", "Built: the first leg over String's first half"),
                       ("SL_springsU0=0.3 SL_springsU1=1 SL_dampLeg=0.35 n1=9", "Tried: loosening further on the first leg, over 45%"),
                       ("SL_springsU0=0.3 SL_springsU1=1", "Tried: every twentieth the same distance, no split")):
        if key not in A: continue
        for s, v in A[key]["ladder"].items():
            rows.append([esc(label), {"sine": "A sine with Scan", **NAMES}[s], n(min(v)), n(max(v)), n(max(v) - min(v))])
    return table(["Placement", "Sound", "Smallest step, dB", "Largest step, dB", "Spread, dB"], rows)

PAGE = open(os.path.join(HERE, "page4.html.in")).read()

def main():
    v = {"style": STYLE, "extra": EXTRA, "summary": summary(), "rows": "".join(sound_block(s) for s in SOUNDS),
         "t_motion": travel("motion", "Motion while held (0.25 to 8 Hz), dB", -30, -8, (-25, -20, -15, -10), lambda y: "%d" % y),
         "t_acf": travel("acf", "Regularity while held, 0 (a wander) to 1 (a metronome)", 0, 1, (0.25, 0.5, 0.75), lambda y: "%.2f" % y),
         "pace": pace_rows(), "ladder": ladder_rows()}
    out = PAGE
    for k, val in v.items(): out = out.replace("{{" + k + "}}", val)
    assert "{{" not in out and "%%" not in out, "a placeholder left, or a doubled per cent"
    path = os.path.join(HERE, "..", "round4.html")
    open(path, "w").write(out)
    print("round4.html", os.path.getsize(path))

if __name__ == "__main__":
    main()
