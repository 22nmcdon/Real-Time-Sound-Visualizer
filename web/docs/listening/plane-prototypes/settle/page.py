"""The Plane prototypes, round 3: index.html from results.json and the words below.

    python3 web/docs/listening/plane-prototypes/settle/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pagebits import STYLE, esc, xy_svg, table, n

R = json.load(open(os.path.join(HERE, "results.json")))
CL = {c["id"]: c for c in R["clips"]}
SND = R["sounds"]; PHR = R["phrases"]

EXTRA = """
  .mini { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3px; margin-top: 4px; }
  .mini svg { width: 100%; height: auto; display: block; background: var(--cream); border-radius: 4px; }
  .clip.dry { border-left: 4px solid var(--line); } .clip.wet { border-left: 4px solid var(--gold); }
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .set { color: var(--text-soft); font-size: 0.76rem; line-height: 1.35; margin-top: 2px; }
  .clip .lvl { color: var(--slate); font-size: 0.74rem; }
  .row { margin: 14px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .clips { grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); }
  .plot svg { width: 100%; height: auto; display: block; }
  .key { font-size: 0.8rem; color: var(--text-soft); }
  .key b.e { color: var(--slate); } .key b.p { color: var(--rust); }
"""

def card(cid):
    c = CL[cid]
    is_dry = c["label"] == "Dry" or cid in ("glow-even", "vortex-plain")
    figs = "".join(xy_svg(p[::max(1, len(p) // 200)], size=90, label="the figure at %.1f s" % t) for p, t in zip(c["figs"], c.get("fig_t", [])))
    extra = ""
    if "diff" in c:
        ref = "the plain Delay" if cid.startswith(("glow", "vortex")) else "the dry"
        extra = '<div class="lvl">differs from %s by %s dB · %s dB before matching</div>' % (ref, n(c["diff"]), n(c["level"]))
    if "side_db" in c:
        extra = '<div class="lvl">the sides at %s dB of the whole</div>' % n(c["side_db"])
    mini = '<div class="mini">%s</div>' % figs if figs else ""
    return ('<div class="clip %s"><div class="name">%s</div><div class="set">%s</div>%s%s<audio controls preload="none" src="%s"></audio></div>'
            % ("dry" if is_dry else "wet", esc(c["label"]), esc(c["settings"]), extra, mini, esc(c["audio"])))

def row(title, ids):
    c = CL[ids[0]]
    return ('<div class="row"><b>%s</b> <span class="what">%s, %s.</span></div><div class="clips">%s</div>'
            % (esc(title), esc(SND[c["sound"]][0]), esc(PHR[c["phrase"]]), "".join(card(i) for i in ids)))

# ---- the echo plot
ce, cp = R["curves"]["glow-even"], R["curves"]["glow-phosphor"]
top = max(max(ce), max(cp)); lo = top - 60
W, H = 720, 200
def path(v, ink):
    pts = " ".join("%.1f,%.1f" % (W * i / (len(v) - 1), H * (top - max(lo, min(top, y))) / (top - lo)) for i, y in enumerate(v))
    return '<polyline points="%s" fill="none" stroke="var(%s)" stroke-width="1.4"/>' % (pts, ink)
dur = len(ce) * 0.025
marks = "".join('<line x1="%.1f" y1="0" x2="%.1f" y2="%d" stroke="var(--grid)"/><text x="%.1f" y="12" font-size="9" fill="var(--text-soft)">%s</text>'
                % (W * t / dur, W * t / dur, H, W * t / dur + 2, "loud" if v >= 100 else "soft" if v <= 40 else str(v)) for t, v in R["vel_events"])
grid = "".join('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)" stroke-dasharray="2 3"/><text x="%d" y="%.1f" font-size="9" fill="var(--text-soft)" text-anchor="end">%d dB</text>'
               % (H * k / 60, W, H * k / 60, W - 2, H * k / 60 - 2, -k) for k in (20, 40))
PLOT = ('<div class="plot"><svg viewBox="0 0 %d %d" role="img" aria-label="the level over time, Even and Phosphor">%s%s%s%s</svg></div>'
        '<div class="key"><b class="e">Even</b> and <b class="p">Phosphor</b>: the whole sound\'s level over time, a value every 25 ms, '
        'the loudest at the top. Each note is marked.</div>') % (W, H, grid, marks, path(ce, "--slate"), path(cp, "--rust"))

def at(curve, t): return curve[min(len(curve) - 1, int(round(t / 0.025)))]
# The third repeat of each of the four alternating notes (375 ms apart), against the loud one's: how far the soft trail sits under the loud.
alt = [t for t, v in R["vel_events"][:4]]
gap = {}
for k, cv in (("even", ce), ("phosphor", cp)):
    third = [at(cv, t + 3 * 0.375 + 0.03) for t in alt]
    gap[k] = round(((third[0] + third[2]) - (third[1] + third[3])) / 2, 1)

# ---- words
oc = lambda i: CL[i]["diff"]
dr = lambda i, k: CL[i]["balance"][k]
P = ["""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plane prototypes, settled</title>
<!-- The Plane prototypes, round 3 (30 Nov). study.py renders through a copy of the core, page.py writes this. -->
<style>""" + STYLE + EXTRA + """</style>
</head>
<body>
<main>
<h1>The Plane prototypes: settling what is open</h1>
<p class="soft">30 November, round 3. Five questions your round 2 verdicts left open, each with a few clips, dry first, matched in loudness,
  the settings under each. No Tine piano. <a href="../musical/index.html">Round 2</a> · <a href="../index.html">Round 1</a>.</p>

<h2 id="ask">What to listen for, and what to decide</h2>
<div class="box decide-box"><ol>
  <li><b>Orbit</b>: listen for the ring that hangs over each chord when it is strong. Decide: worth a place as an ambient resonator, or drop.</li>
  <li><b>Rosette</b>: listen for the tone changing at each chord as the petal count steps. Decide: keep or drop.</li>
  <li><b>Phosphor on the Delay</b>: listen to the soft notes' repeats against the loud ones'. Decide: add Phosphor as the Delay's second fade, or not.</li>
  <li><b>Drift's Width</b>: listen to the sides-only clips in headphones. Decide: keep Drift, and whether its Width should run to the new, wider 100.</li>
  <li><b>Vortex on the Delay</b>: listen for each repeat climbing or falling in pitch. Decide: "shift each repeat" on the Delay beside Phosphor, or drop Vortex.</li>
</ol></div>
"""]

P.append("""<h2 id="orbit">1. Orbit: too subtle, or not useful?</h2>
<p>Pushed as far as it musically goes: the bank of eight harmonic modes, a four-second decay and a high Amount, on a slow pad, Felt piano
  with the sustain pedal held in a reverb, and a drone. Each is dry, then round 2's setting, then strong. Plainly: <b>at round 2's setting it
  was nearly inaudible on the pedalled piano</b> (it differs from the dry by %s dB, well under the sound) and modest on the pad (%s dB);
  <b>strong, it is unmistakable</b>, %s to %s dB of difference, a held ring over every chord that thickens it and blurs one chord into the
  next. Whether that ring is a sound you want is the question; it is no longer whether you can hear it.</p>"""
         % (n(oc("orbit-pedal-plain")), n(oc("orbit-pad-plain")), n(oc("orbit-pad-strong")), n(oc("orbit-drone-strong"))))
P.append(row("A slow pad", ["orbit-pad-dry", "orbit-pad-plain", "orbit-pad-strong"]))
P.append(row("Piano with the pedal down, in reverb", ["orbit-pedal-dry", "orbit-pedal-plain", "orbit-pedal-strong"]))
P.append(row("A drone, and the strength swept from nought", ["orbit-drone-dry", "orbit-drone-strong", "orbit-drone-sweep"]))

P.append("""<h2 id="rosette">2. Rosette on material rich enough to show it</h2>
<p>On Drawbar organ with only three drawbars there were few harmonics for the petals to choose between, so most chords sounded alike.
  Here the organ has all nine drawbars out, and there is a string pad and Slow pad; each chord holds for three seconds with its own petal
  count, 2, 3, 4 then 5. The last clip changes nothing but the Rosette, over one held chord: dry for the first two seconds, then 2 to 6 petals.</p>""")
P.append(row("Organ, every drawbar out", ["rosette-organ-dry", "rosette-organ"]))
P.append(row("Slow pad", ["rosette-pad-dry", "rosette-pad"]))
P.append(row("A string pad", ["rosette-strings-dry", "rosette-strings"]))
P.append(row("Only the Rosette changing", ["rosette-held"]))

P.append("""<h2 id="glow">3. Phosphor with loud and soft notes</h2>
<p>Loud and soft notes alternate, each left alone long enough for its repeats to be heard, then a crescendo, then one quiet note, through the
  same Delay. Under <b>Even</b> each repeat is the last times the Feedback, so a soft note's trail stays as far under a loud one's as it
  started. Under <b>Phosphor</b> a bright repeat is cut back hard and a faint one barely at all, so the loud note's trail falls fast to
  meet the soft one's. Measured at the third repeat: the soft note's trail is %s dB under the loud one's with Even; with Phosphor the
  two are level (%s).</p>"""
         % (n(gap["even"]), ("the soft one %s dB above" % n(-gap["phosphor"])) if gap["phosphor"] < 0 else ("the soft one %s dB under" % n(gap["phosphor"]))))
P.append(PLOT)
P.append(row("The same phrase, Even and Phosphor", ["glow-even", "glow-phosphor"]))

def sd(i): return n(dr(i, "sd"))
P.append("""<h2 id="drift">4. Drift's width, explained and heard</h2>
<div class="box judgement-box"><div class="tag judgement">Does it move from ear to ear?</div>
<p>On a single held note, yes. Each copy shifts at its own slow rate, about a third of a hertz to one and a half, and at high Width
  each copy is in one ear, so each ear beats on its own pattern: the note swings between the ears, slowly and without a regular
  rhythm. The left-against-right balance moves by %s dB (its spread) at Width 100, %s at 50, against %s for the Chorus and none dry.
  On a pad, whose own movement is already wide, the swing hides in the width: %s at 100 against the Chorus's %s.</p>
<p>Why 50 and 100 sounded alike: the dry sound stays in both ears whatever the copies do, and it is most of what you hear, so
  doubling the copies' spread adds little (the sides-only clips differ by under a decibel). <b>Rescaled</b>, the new 100 pushes each
  copy past its side, so it is also taken out of the other ear: the two ears become unrelated (how alike they are falls from %s to %s
  on the note, %s to %s on the pad), at the cost of about 3 dB in mono, as two unrelated channels always cost. On that scale the old
  100 would be 50. (A second idea, giving the right ear's copies other delays and opposite shifts, widened nothing and is not used.)</p></div>"""
         % (sd("drift-softpad-w100"), sd("drift-softpad-w50"), sd("drift-softpad-chorus"), sd("drift-glass-w100"), sd("drift-glass-chorus"),
            n(CL["drift-softpad-w100"]["corr"], 2), n(CL["drift-softpad-w200"]["corr"], 2), n(CL["drift-glass-w100"]["corr"], 2), n(CL["drift-glass-w200"]["corr"], 2)))
P.append(row("One note held", ["drift-softpad-dry", "drift-softpad-chorus", "drift-softpad-w50", "drift-softpad-w100", "drift-softpad-w200"]))
P.append(row("A pad", ["drift-glass-dry", "drift-glass-chorus", "drift-glass-w50", "drift-glass-w100", "drift-glass-w200"]))
P.append("""<p><b>Headphones only:</b> the sides, left minus right, of the pad clips above, at the gain their full clips were matched at, so
  louder here is wider there. The same sound in both ears.</p>""")
P.append(row("The sides only", ["drift-glass-chorus-sides", "drift-glass-w50-sides", "drift-glass-w100-sides", "drift-glass-w200-sides"]))

P.append("""<h2 id="vortex">5. Vortex as a Delay option</h2>
<p>The instrument's own Delay with one option: <b>shift each repeat</b>. What comes back is frequency-shifted before it is heard and fed back,
  so each repeat is shifted again: the repeats climb (or fall) by 7 Hz a pass, a spiral. Everything else is the plain Delay beside it.</p>""")
P.append(row("A plucky arpeggio", ["vortex-plain", "vortex-up", "vortex-down"]))

rest = R["at_rest"]
P.append("""<h2 id="notes">Notes</h2><ul class="soft">
  <li>Matched in loudness (the phrase at -20 dB RMS), 64 kbps MP3. "Differs from the dry" is the difference's power against the dry phrase's:
    near nought or above is a large change, -20 dB is hard to hear. The pictures are the screen at 1.5, 4.5, 7.5 and 10.5 s.</li>
  <li>With nothing asked the copy of the core is the core to the bit: %d of %d phrases identical, with this round's Delay hooks in place
    (<code>../proto.h</code>: <code>delayFade</code>, <code>delayShift</code>, Drift's Width).</li>
  <li>How alike the ears are is the correlation of left and right over the phrase. The balance's spread is the standard deviation of the
    left's level against the right's in 50 ms windows.</li>
</ul>
</main>
</body>
</html>
""" % (sum(1 for r in rest if r["identical"]), len(rest)))
open(os.path.join(HERE, "index.html"), "w").write("".join(P))
print("index.html", os.path.getsize(os.path.join(HERE, "index.html")), gap)
