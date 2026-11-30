"""The Plane prototypes, round 2: index.html from results.json and the words below.

    python3 web/docs/listening/plane-prototypes/musical/page.py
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
"""

def card(cid):
    c = CL[cid]
    is_dry = c["label"] == "Dry" or c["id"].endswith("-even")
    figs = "".join(xy_svg(p[::max(1, len(p) // 240)], size=90, label="the figure at %.0f s" % t) for p, t in zip(c["figs"], c["fig_t"]))
    lvl = "" if is_dry else '<div class="lvl">%s dB before matching</div>' % n(c["level"])
    name = "Dry" if c["label"] == "Dry" else c["label"]
    if c["id"].endswith("-even"): name = "Delay, fade Even (as today)"
    return ('<div class="clip %s"><div class="name">%s</div><div class="set">%s</div>%s<div class="mini">%s</div>'
            '<audio controls preload="none" src="%s"></audio></div>') % ("dry" if is_dry else "wet", esc(name), esc(c["settings"]), lvl, figs, esc(c["audio"]))

def row(title, ids):
    c = CL[ids[0]]
    return ('<div class="row"><b>%s</b> <span class="what">%s, %s.</span></div><div class="clips">%s</div>'
            % (esc(title), esc(SND[c["sound"]][0]), esc(PHR[c["phrase"]]), "".join(card(i) for i in ids)))

P = ["""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plane prototypes, musically</title>
<!-- The Plane prototypes, round 2 (30 Nov). study.py renders through a copy of the core, page.py writes this. -->
<style>""" + STYLE + EXTRA + """</style>
</head>
<body>
<main>
<h1>The Plane prototypes, played</h1>
<p class="soft">30 November, round 2. You said round 1 tested the effects on sounds they are not made for, mostly a raw saw held
  still. Here each one is on a sound and in a short phrase it suits, the dry phrase first and then the effect, matched in loudness,
  with settings chosen to sound good. The engine is round 1's, heard through a copy of the instrument's core, so the picture and
  Scan are all there; nothing in the instrument changed. <a href="../index.html">Round 1</a> has the sweeps, references and measures.</p>
<nav><a href="#ask">Questions</a><a href="#sounds">The sounds</a><a href="#orbit">Orbit</a><a href="#spin">Spin</a>
  <a href="#rosette">Rosette</a><a href="#delay">Delay: Phosphor</a><a href="#drift">Drift</a><a href="#notes">Notes</a></nav>

<h2 id="ask">For you: keep or drop, and what for?</h2>
<div class="box decide-box">
  <ol>
    <li><b>Orbit.</b> Keep or drop? If you keep it, what is it for: a ring tuned to each note on plucks, pianos and mallets, like
      sympathetic strings? And is the clockwise or counter-clockwise choice one you would reach for?</li>
    <li><b>Spin.</b> Keep or drop? Which of its four uses would you play: the sub-octave from Raw, Clean as a ratio (a hollow octave
      down at a half, a brighter tone at one), Vortex's spiral echoes, or the slow barber pole on a pad?</li>
    <li><b>Rosette.</b> Keep or drop? For organ-stop voicings that change with the petal count?</li>
    <li><b>Phosphor on the Delay.</b> Should the Delay gain a fade choice, Even (as today) or Phosphor, and a "Follows persistence"
      switch for its feedback? Or is the difference too small to earn a control?</li>
    <li><b>Drift.</b> Keep it, as a mode of the Chorus? At what Width?</li>
  </ol>
</div>
""" ]

P.append('<h2 id="sounds">The sounds, and why</h2><ul>')
used = sorted({c["sound"] for c in R["clips"]}, key=lambda k: list(SND).index(k))
for k in used: P.append("<li><b>%s</b>: %s.</li>" % (esc(SND[k][0]), esc(SND[k][1])))
P.append("</ul><p>No raw saw anywhere. Pianos, plucks and a mallet carry the resonator and the echoes, because a ring needs a strike to "
         "answer; pads carry the slow movements; the organ carries the Rosette, whose petals are organ stops in all but name; the lead and "
         "the bass carry Spin's sub-octave, which only makes sense under a line.</p>")

# Orbit
P.append("""<h2 id="orbit">Orbit</h2>
<p>A resonator tied to each note's pitch, which rings only for what turns its way on the screen. On these sounds it adds a ring
  after each strike, like a sympathetic string. The first row compares the two directions on the same chords.</p>
<div class="box judgement-box"><div class="tag judgement">The "droplet" you heard</div>
<p>Orbit is a resonance at a pitch tied to the note. While its Pitch glides, the resonance travels between the note's harmonics. Each time it
  crosses one turning its way, that harmonic rings out for a moment, and the ring slides upward with the glide: a short tone rising in pitch,
  which is what a water drop sounds like. Held on a harmonic it is a steady ring; between harmonics it is silent. The mallet's two clips show
  both: stepped, it rings steadily; gliding, it drips.</p></div>""")
P.append(row("Clockwise or counter-clockwise", ["orbit-tine-dry", "orbit-tine-ccw", "orbit-tine-cw"]))
P.append(row("A mallet melody", ["orbit-mallet-dry", "orbit-mallet", "orbit-mallet-sweep"]))
P.append(row("An arpeggio, Handedness moving", ["orbit-pluck-dry", "orbit-pluck"]))
P.append(row("A bass line", ["orbit-bass-dry", "orbit-bass"]))
P.append(row("A pad, the bank of harmonics", ["orbit-glass-dry", "orbit-glass"]))

# Spin
sub = R["sub"]
P.append("""<h2 id="spin">Spin</h2>
<p>The frequency shifter. Four uses, each on what it suits.</p>
<div class="box judgement-box"><div class="tag judgement">The "bass note" you heard in blind pair A</div>
<p>At your default Width of 50 each voice's fundamental is drawn as an ellipse, not a circle: mostly turning clockwise, with a smaller part
  turning the other way. Raw turns the whole figure clockwise at half the note. The clockwise part goes up, to one and a half times the note;
  the smaller part goes down, to half of it: an octave under the note you play. On the lead below, what sits an octave under the notes rises
  from %s dB to %s dB of the whole. At Width 100 the fundamental is a pure circle, and there is no sub-octave.</p></div>""" % (n(sub["spin-lead-dry"]), n(sub["spin-lead-raw"])))
P.append(row("Raw: the sub-octave under a line", ["spin-lead-dry", "spin-lead-raw"]))
P.append(row("Raw on the bass", ["spin-bass-dry", "spin-bass-raw"]))
P.append(row("Clean as a ratio of each note, on chords", ["spin-tine-dry", "spin-tine-half", "spin-tine-one"]))
P.append(row("Vortex: spiral echoes", ["spin-pluck-dry", "spin-pluck-vortex"]))
P.append(row("A slow barber pole", ["spin-pad-dry", "spin-pad-barber"]))

# Rosette
P.append("""<h2 id="rosette">Rosette</h2>
<p>Copies of each note's figure, a fraction of its period apart and turned, added: only the harmonics that fit the symmetry survive, so each
  petal count is a different stop of the same organ. On the organ the count changes with each chord.</p>""")
P.append(row("Petals changing with each chord", ["rosette-organ-dry", "rosette-organ"]))
P.append(row("Three petals on a pad", ["rosette-glass-dry", "rosette-glass"]))

# Delay
P.append("""<h2 id="delay">Afterglow as a fade on the Delay</h2>
<p>You asked whether Afterglow is essentially a delay. It is: the same echo with the feedback each pass is given changed. So here it is the
  instrument's own Delay, every setting the same, with one new choice. <b>Even</b> is today's: each echo is the last times the Feedback.
  <b>Phosphor</b> divides that by how bright the echo coming back is, as a phosphor fades: loud echoes fall away fast and faint ones
  linger, so a loud stab and a soft one end in the same faint trail. <b>Follows persistence</b> sets the feedback from the screen's
  half-life instead of the Feedback knob, so the echoes fade with the trace. The stabs alternate loud and soft, which is where Phosphor
  shows.</p>""")
P.append(row("An arpeggio with accents", ["glow-pluck-even", "glow-pluck-phosphor", "glow-pluck-sweep"]))
P.append(row("Stabs, loud and soft", ["glow-felt-even", "glow-felt-phosphor", "glow-felt-follows"]))

# Drift
def corr(i): return n(CL[i]["corr"], 2)
P.append("""<h2 id="drift">Drift, wider</h2>
<div class="box judgement-box"><div class="tag judgement">Why it was narrower, and what widened it</div>
<p>In round 1 each of Drift's copies was delayed and shifted the same in both ears, so it added movement but no difference between the ears.
  The Chorus moves its two ears in opposite phase (one on a sine, the other on a cosine), so each ear wobbles differently, and that is
  width. And Drift turned the dry sound down a little to make room. Now <b>Width</b> sends the copies to alternate sides: at 100 each copy
  is in one ear only, so the two ears hear different copies.</p></div>
<p>How alike the two ears are (1 the same, 0 unrelated) over each phrase: Felt piano dry %s, Chorus %s, Drift at Width 0 %s, 50 %s,
  100 %s. Width 50 is about the Chorus's width on the piano; 100 is clearly wider than the Chorus on every sound. Felt piano's own
  touch of chorus is off under Drift, so only one ensemble is heard.</p>""" % (corr("drift-felt-dry"), corr("drift-felt-chorus"), corr("drift-felt-w0"),
                                                                       corr("drift-felt-w50"), corr("drift-felt-w100")))
P.append(row("Piano chords", ["drift-felt-dry", "drift-felt-chorus", "drift-felt-w0", "drift-felt-w50", "drift-felt-w100"]))
P.append(row("A pad", ["drift-glass-dry", "drift-glass-chorus", "drift-glass-w50", "drift-glass-w100"]))
P.append(row("A clean lead", ["drift-lead-dry", "drift-lead-chorus", "drift-lead-w50", "drift-lead-w100"]))

# Notes
rest = R["at_rest"]
rows = [[esc(c["label"] if c["label"] != "Dry" else "Dry"), esc(SND[c["sound"]][0]), n(c["level"]), n(c["corr"], 2), n(c["mono"])]
        for c in R["clips"] if c["section"] == "drift"]
P.append("""<h2 id="notes">Notes</h2>
<ul class="soft">
  <li>Every clip is matched in loudness (the phrase at -20 dB RMS), 64 kbps MP3. The "dB before matching" under each effect is its level
    against the dry phrase. The four small pictures under each clip are the screen at 1, 3, 5 and 7 seconds.</li>
  <li>With no prototype asked, the copy of the core is the core to the bit: %d of %d phrases identical, the Delay's new fade hook in place.</li>
  <li>The Delay's Phosphor and Follows persistence, and Drift's Width, are new in this round (<code>../proto.h</code>: <code>delayFade</code>,
    <code>driftStep</code>); the rest is round 1's engine, whose measures and null tests are on <a href="../index.html#measures">round 1's page</a>.</li>
  <li>The sub-octave reading is the power within 3 Hz of half of each note's pitch against the whole phrase's.</li>
</ul>
""" % (sum(1 for r in rest if r["identical"]), len(rest)))
P.append("<details><summary>Drift and the Chorus, in numbers</summary>")
P.append(table(["Clip", "Sound", "Level (dB)", "Ears alike", "Mono loss (dB)"], rows, numeric={2, 3, 4}))
P.append("</details>\n</main>\n</body>\n</html>\n")
open(os.path.join(HERE, "index.html"), "w").write("".join(P))
print("index.html", os.path.getsize(os.path.join(HERE, "index.html")))
