"""Scan String's listening page: index.html from results.json and the travel's measures in tools/.

    python3 web/docs/listening/scan-string/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, table, n

R = json.load(open(os.path.join(HERE, "results.json")))
OL = json.load(open(os.path.join(HERE, "tools", "openloop.json")))
TS = {law: json.load(open(os.path.join(HERE, "tools", "tstats-%s.json" % law))) for law in ("ring", "even")}
CL = {c["id"]: c for c in R["clips"]}
NAMES = {"sine": "A sine with Scan", "saw": "A saw with Scan", "pad": "Slow pad", "crossed": "Crossed hands"}

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .lvl { color: var(--slate); font-size: 0.74rem; }
  .clip.ref { border-left: 4px solid var(--line); } .clip.wet { border-left: 4px solid var(--gold); }
  .clip.proto { border-left: 4px solid var(--slate); }
  .row { margin: 18px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .clips { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
  .plain { font-size: 1.02rem; }
  .multi { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 10px; margin: 10px 0; }
  .panel { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 8px; }
  .panel b { color: var(--charcoal); font-size: 0.86rem; }
  .panel svg { width: 100%; height: auto; display: block; }
  .legend { font-size: 0.84rem; color: var(--text); margin: 6px 0; }
  .legend i { display: inline-block; width: 18px; height: 2px; vertical-align: middle; margin: 0 4px 0 12px; }
  details summary { cursor: pointer; color: var(--slate); }
"""

def card(c, label, kind):
    lvl = ('<div class="lvl">%s dB before matching</div>' % (("+" if c["vs_today"] > 0 else "") + n(c["vs_today"]))) if kind != "ref" else '<div class="lvl">today, the core as it is</div>'
    return '<div class="clip %s"><div class="name">%s</div>%s<audio controls preload="none" src="%s"></audio></div>' % (kind, esc(label), lvl, esc(c["audio"]))

def row(sound):
    name, what = R["sounds"][sound]
    out = '<div class="row"><b>%s</b> <span class="what">%s.</span></div><div class="clips">' % (esc(name), esc(what))
    for x in R["points"]:
        c = CL["%s-%s-%03d" % (sound, R["law"] if x > 0 else "today", round(x * 100))]
        out += card(c, "Today (nought)" if x == 0 else "String %d" % round(x * 100), "ref" if x == 0 else "wet")
    return out + "</div>"

def proto_row():
    out = '<div class="row"><b>Crossed hands, the loop study\'s prototype</b> <span class="what">its own law and engine, for comparison with the row above.</span></div><div class="clips">'
    for x in (0.2, 1.0):
        out += card(CL["crossed-ring-%03d" % round(x * 100)], "Prototype %d" % round(x * 100), "proto")
    return out + "</div>"

# ---------------------------------------------------------------- the open-loop chart: small multiples, a sound each
def panel(sound):
    W, H, L, B, T = 230, 150, 30, 20, 8
    ymin, ymax = -46, -6
    xs = [k / 20 for k in range(1, 21)]
    def px(x): return L + (W - L - 6) * (x - 0.05) / 0.95
    def py(y): return T + (H - T - B) * (ymax - y) / (ymax - ymin)
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s: how far each step moves the tables">' % (W, H, esc(NAMES[sound]))]
    for y in (-40, -30, -20, -10):
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (L, py(y), W - 6, py(y)))
        s.append('<text x="%d" y="%.1f" font-size="9" fill="var(--text-soft)" text-anchor="end">%d</text>' % (L - 4, py(y) + 3, y))
    for x in (0.05, 0.5, 1.0):
        s.append('<text x="%.1f" y="%d" font-size="9" fill="var(--text-soft)" text-anchor="%s">%d%%</text>' % (px(x), H - 5, "end" if x == 1.0 else "middle", round(x * 100)))
    for law, ink, label in (("ring", "var(--slate)", "Prototype"), ("even", "var(--rust)", "Proposal")):
        ys = OL[law][sound]
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' %
                 (" ".join("%.1f,%.1f" % (px(x), py(y)) for x, y in zip(xs, ys)), ink))
        for x, y in zip(xs, ys):
            s.append('<circle cx="%.1f" cy="%.1f" r="5" fill="transparent"><title>%s, %d%% from %d%%: %.1f dB</title></circle>' %
                     (px(x), py(y), label, round(x * 100), round((x - 0.05) * 100), y))
    return '<div class="panel"><b>%s</b>%s</svg></div>' % (esc(NAMES[sound]), "".join(s))

chart = ('<div class="legend">How far each 5%% step moves the tables, in dB (higher is a bigger step):'
         '<i style="background:var(--slate)"></i>Prototype<i style="background:var(--rust)"></i>Proposal</div>'
         '<div class="multi">%s</div>' % "".join(panel(s) for s in ("sine", "saw", "pad", "crossed")))
ol_rows = [["%d%%" % (k * 5)] + [n(OL[law][s][k - 1]) for s in ("sine", "saw", "pad", "crossed") for law in ("ring", "even")] for k in range(1, 21)]
ol_table = table(["Step to"] + ["%s, %s" % (NAMES[s], l) for s in ("sine", "saw", "pad", "crossed") for l in ("prototype", "proposal")],
                 ol_rows, numeric=set(range(1, 9)))

def cents(law):
    rows = []
    for k in range(21):
        rows.append(["%d%%" % (k * 5)] + [n(TS[law][s]["rows"][k]["A"]["centroid"], 2) for s in ("sine", "saw", "pad", "crossed")])
    return rows
cent_table = table(["Knob", "Sine", "Saw", "Pad", "Crossed (lower)"], cents("ring"), numeric={1, 2, 3, 4})
cent_table_even = table(["Knob", "Sine", "Saw", "Pad", "Crossed (lower)"], cents("even"), numeric={1, 2, 3, 4})
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scan String</title><style>%(style)s%(extra)s</style></head><body><main>
<h1>Scan String</h1>
<p class="soft">A listening page for the design in <code>web/docs/scan-string.md</code>, 3 Dec. Nothing here is built.</p>
<div class="box decide-box"><b>Round 2 is here: <a href="round2.html">round2.html</a>.</b> After this round the middle of the
travel was heard as a tremolo. Round 2 measures it, and plays two new laws that stay calm while a chord is held,
over long clips.</div>
<nav><a href="#listen">Listen</a><a href="#travel">The travel</a><a href="#how">How this was made</a></nav>

<div class="box plain">
<p><b>What it is.</b> Scan reads the light round a circle on the screen sixty times a second, and the
voice's wave is made from that reading. Scan String hangs the wave from the reading on a string: a ring
of masses on springs that the reading pulls. Turned up, the tone lags the picture, overshoots, sloshes
back and rings on after the figure stops, the upper harmonics faster than the low ones. The pitch never
moves. At nought it is today's Scan exactly.</p>
<p><b>How to listen.</b> Each row is one sound playing three chords, three seconds each (Turning fifths
plays fifths), from today's sound on the left to the String at full on the right. Every clip is matched
in loudness (-20 dB RMS over the phrase), so nothing wins by being louder; the small number is how much
louder or quieter it was before matching. Listen to the same chord across a row: the tone getting
calmer and rounder at first, then late, swinging and ringing towards full.</p>
<p><b>The sounds.</b> These are Breathing sounds, which move while held, so no two renders are alike in
detail, even of the same setting. Listen for the character, not for a sample-exact change.</p>
</div>

<h2 id="listen">Listen</h2>
%(rows)s
%(proto)s
<div class="box judgement-box"><span class="tag judgement">What to listen for</span>
<ul>
<li>Between today and 20: the tone loses the frame-by-frame flutter Scan reads off the screen and
grows rounder. The prototype does all of that at its first step.</li>
<li>From 40 up: the tone arrives after the chord changes, overshoots and settles, and keeps moving
after the figure is still.</li>
<li>At full the proposal is the prototype's string at full, solved a cheaper way. The two Crossed hands
clips at full should sound like the same instrument. They will not be the same clip: the loop wanders.</li>
</ul></div>

<h2 id="travel">The travel</h2>
<p>A control must change the sound at every step of its travel. These sounds wander by themselves, so
two renders a ten-thousandth of the knob apart differ as much as two steps do. So the travel is
measured two ways that the wander cannot hide.</p>
<h3>Open loop: the string on each sound's own readings</h3>
<p>The readings the instrument made for each sound, frame by frame, are handed to the string at every
step of the knob, so the readings are the same at every step and only the knob differs. The measure is
how far each step moves the tables the voice would play. The prototype's steps run from big at its first
step, to tiny over its first third, to big again at the top. The proposal's sit in one band.</p>
%(chart)s
<details><summary>The numbers as a table</summary>%(ol_table)s</details>
<h3>Closed loop: the colour of the tables the instrument plays</h3>
<p>The mean harmonic centroid of the tables over the chords: lower is darker. The loop's own wander,
from renders a ten-thousandth apart, is about 0.005 low on the travel and up to 0.07 near full.
Today's sound is the 0%% row.</p>
<div class="multi"><div><b>Prototype</b>%(cent_table)s</div><div><b>Proposal</b>%(cent_table_even)s</div></div>

<h2 id="how">How this was made</h2>
<p>Through a copy of the core with one line of <code>scan.h</code> changed to hand each layer's reading
to <code>sstring.h</code> (<code>build.py</code>); nothing under <code>core/include</code> is touched, and
with the String at nought the copy is the core to the bit. The instrument runs two seconds before the
first note of every clip, so the screen is drawn and Scan's table read when the first chord lands
(the loop study's lead-in). The proposal's law: the pull from 60 Hz to 1 Hz, its damping from 0.7 to
0.084 of critical, the springs' cutoff from the 64th harmonic to the 4th, each on a log scale along a
path <i>u</i>, with <i>u</i> = <i>S</i><sup>0.3</sup>, solved a harmonic at a time. The prototype is the
loop study's own (<code>claude/loop-study</code>). <code>study.py</code> renders the clips,
<code>tools/</code> holds the measures, <code>page.py</code> writes this page.</p>
</main></body></html>
"""

def main():
    v = dict(style=STYLE, extra=EXTRA, rows="".join(row(s) for s in ("crossed", "pad", "fifths", "saw")), proto=proto_row(),
             chart=chart, ol_table=ol_table, cent_table=cent_table, cent_table_even=cent_table_even)
    open(os.path.join(HERE, "index.html"), "w").write(PAGE % v)
    print("index.html", os.path.getsize(os.path.join(HERE, "index.html")))

if __name__ == "__main__":
    main()
