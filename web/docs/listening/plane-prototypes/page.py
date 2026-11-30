"""The Plane prototypes' page: index.html from results.json, validate.json and the words below.

    python3 web/docs/listening/plane-prototypes/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, xy_svg, table, n

R = json.load(open(os.path.join(HERE, "results.json")))
V = json.load(open(os.path.join(HERE, "validate.json")))
CL = {c["id"]: c for c in R["clips"]}
MS = {(m["name"], m["notes"], m["width"]): m for m in R["measures"]}
COST = {c["name"]: c for c in R["cost"]}
MATNAME = {"saw": "Saw note", "sine": "Sine note", "pad": "Saw triad", "glass": "Tidal glass", "bass": "Round bass",
           "pluck": "Plucked wire", "owner": "Your preset"}

EXTRA_STYLE = """
  .mini { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; margin-top: 4px; }
  .mini.one { grid-template-columns: 1fr; max-width: 120px; }
  .mini svg { width: 100%; height: auto; display: block; background: var(--cream); border-radius: 4px; }
  .clip .mat { color: var(--text-soft); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.05em; }
  .clip .lvl { color: var(--slate); font-size: 0.74rem; }
  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  @media (max-width: 600px) { .pair { grid-template-columns: 1fr; } }
  details { margin: 8px 0; } summary { cursor: pointer; color: var(--slate); }
  .dirs td.n { min-width: 3.2em; }
  .lean { color: var(--rust); }
"""

def thin(pts, k=320):
    step = max(1, len(pts) // k)
    return pts[::step]

def card(cid, extra=""):
    c = CL[cid]
    figs = c["figs"]
    mini = "".join(xy_svg(thin(p), size=110, label="the figure at %.1f s" % t) for p, t in zip(figs, c["fig_t"]))
    cls = "mini" if len(figs) > 1 else "mini one"
    lvl = "" if cid.startswith("plain-") else '<span class="lvl"> · %s dB before matching</span>' % n(c["level"])
    return ('<div class="clip"><div class="mat">%s%s</div><div>%s%s</div><div class="%s">%s</div>'
            '<audio controls preload="none" src="%s"></audio></div>') % (
        esc(MATNAME[c["mat"]]), lvl, esc(c["label"]), extra, cls, mini, esc(c["audio"]))

def cards(ids): return '<div class="clips">' + "".join(card(i) for i in ids) + "</div>"

def dirs_row(label, d):
    cells = []
    for a, b in d:
        if a > -40 and b > -40 and abs(a - b) < 3: cells.append("line")
        elif max(a, b) < -40: cells.append("&middot;")
        else: cells.append(("&#8634; " if a > b else "&#8635; ") + n(max(a, b), 0))
    return [label] + cells

# ---------------------------------------------------------------- the words

def at(name, notes=3, width=50): return MS[(name, notes, width)]

dry3 = at("dry")
P = []
P.append("""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Plane prototypes</title>
<!-- The Plane prototypes (30 Nov). study.py renders and measures through a copy of the core, page.py writes
     this from results.json. Nothing here changes the instrument. -->
<style>""" + STYLE + EXTRA_STYLE + """</style>
</head>
<body>
<main>
<h1>The Plane as the complex plane</h1>
<p class="soft">30 November. A listening study, not a build. Every type below was prototyped in a copy of the instrument's core
  and heard through the whole of it: the voices, Scan, the picture. Nothing in the instrument changed. It follows your direction
  of 30 November: the Plane's point-by-point stages all sound like distortion, so rebuild it as the complex plane, each stereo sample
  one point z = L + iR, acted on over time.</p>
<nav><a href="#decide">Decide</a><a href="#found">Found on the way</a><a href="#orbit">1. Orbit</a><a href="#spin">2. Spin</a>
  <a href="#rosette">3. Rosette and Power</a><a href="#crush">4. Crush</a><a href="#glow">5. Afterglow</a><a href="#drift">6. Drift</a>
  <a href="#blind">7. Blind test</a><a href="#measures">8. Measures</a><a href="#how">How it was made</a></nav>
""")

# ---- decisions
sc = at("spin clean 0.5x"); sr = at("spin raw 0.5x")
P.append("""
<h2 id="decide">What you are asked to decide</h2>
<div class="box decide-box">
  <div class="tag decide">For you to decide. My leans come from the measures and the pictures, not from my ears; yours decide.</div>
  <ol>
    <li><b>Which types and modes earn a place.</b> <span class="lean">Lean: Orbit, Spin and Rosette, with Crush kept as it is.
      All three keep a held chord as clean as the source (section 8) and add no new partials where they should not.
      Power out: it aliases (grit %s dB on the triad, where the source reads %s) and the Rosette does the useful part of it, cleanly.</span></li>
    <li><b>Spin's default mode.</b> <span class="lean">Lean: Clean, as a ratio of each note. It is mono-safe (the mono sum loses
      %s dB, as the dry sound does; Raw loses %s), a chord stays clean and in tune with itself, and Raw stays one turn of the
      Handedness knob away for the turning-figure sound only this instrument has.</span></li>
    <li><b>Whether Vortex belongs inside Spin.</b> <span class="lean">Lean: yes, as Feedback, Twist and Time on Spin, idle at
      Feedback nought. It costs about three times a plain Spin while it runs (%s units a voice against %s), and a second of
      delay line a voice, so it may want to run on the sum rather than each note.</span></li>
    <li><b>Orbit's controls.</b> <span class="lean">Lean: Pitch (a ratio of each note), Decay, Handedness, Split and an Amount.
      Angle only if Axis earns a place; the eight-harmonic bank as a setting of the same engine if you like it.</span></li>
    <li><b>Rosette or Power.</b> <span class="lean">Lean: Rosette.</span></li>
    <li><b>Afterglow and Drift: in or out, and where.</b> <span class="lean">Lean: Afterglow in, as a rack module of its own
      after the Delay, if Kinetics is audible to you (clip pairs in section 5 and blind pair D). Drift in as a mode of the Chorus,
      as the research proposed, if blind pair E is not a coin toss.</span></li>
    <li><b>One more, found on the way: what Width the direction-aware types hear.</b> <span class="lean">Lean: let Orbit and the
      Rosette read each voice at its full quarter turn whatever the Width, so they choose the same harmonics at any Width
      (next box).</span></li>
  </ol>
</div>
""" % (n(at("power 2")["grit"]), n(dry3["grit"]), n(sc["mono"]), n(sr["mono"]), n(COST["vortex"]["units"], 0),
       n(COST["spin-clean-4"]["units"], 0)))

# ---- found on the way
d50 = at("dry", 1, 50)["dirs"]; d100 = at("dry", 1, 100)["dirs"]
P.append("""
<h2 id="found">Found on the way</h2>
<div class="box judgement-box">
  <div class="tag judgement">Two things the brief assumed</div>
  <ul>
    <li><b>The Width decides which way each harmonic turns.</b> Each voice's left is its right late by the Width times a
      quarter of its period. At Width 100 that is a quarter, and the harmonics alternate as the research says: 1, 5 and 9 one
      way, 3, 7 and 11 the other, the even ones lines. But your Width is 50 by default, an eighth: then the pattern repeats
      every eight harmonics, 2 and 6 are the pure circles (opposite ways), 4 and 8 the lines, and the odd ones lopsided ellipses.
      So a direction-aware type picks different harmonics at different Widths. Most clips below are at the default 50; the
      ones that show the selection most plainly are marked Width 100.</li>
    <li><b>The screen draws the fundamental clockwise</b> (L across, R up: measured below), the mirror of what the digest says.
      Nothing depends on it but the words; this page says clockwise for the fundamental's way.</li>
  </ul>
""")
head = ["Saw note, A3"] + ["%d" % (i + 1) for i in range(9)]
P.append(table(head, [dirs_row("Width 50 (the default)", d50), dirs_row("Width 100", d100)], numeric=set(range(1, 10))))
P.append("""<p class="soft">Each harmonic of a held saw note: &#8635; turning clockwise, &#8634; counter-clockwise, with its level in dB under
  the whole; "line" where both ways are equal; a dot where it is absent. Read off the screen's own pair (section 8 says how).</p>
</div>
""")

# ---- 1. Orbit
oc = at("orbit ccw", 1, 100); ow = at("orbit cw", 1, 100)
P.append("""
<h2 id="orbit">1. Orbit: a resonator that knows which way the figure turns</h2>
<p>A stereo mass on a spring with a sideways force, built as two complex one-pole filters (the phasor filter of Mathews and Smith)
  at the note's pitch times a ratio: one rings only for what turns counter-clockwise, the other only for what turns clockwise.
  <b>Handedness</b> weighs them, <b>Split</b> pulls their tunings apart, <b>Decay</b> is how long they ring, <b>Amount</b> how much
  ringing is added. It follows each note, so a chord rings in tune. With Handedness at nought and no Split it is a plain resonator on
  each channel alike, which is the reference.</p>
<p>What it does on the figure, measured at Width 100 with Pitch 3: harmonic 3 turns counter-clockwise, so the counter-clockwise
  Orbit lifts it from %s to %s dB, and the clockwise Orbit leaves the note exactly as it was (%s dB change) - it finds nothing turning
  its way at that pitch. The plain resonator rings whatever is there. Sweep the Pitch and the two directions ring on different harmonics.</p>
<h3>Sweeps</h3>
""" % (n(d100[2][0], 0), n(oc["dirs"][2][0], 0), n(ow["level"])))
P.append(cards(["orbit-pitch-ccw", "orbit-pitch-cw", "orbit-pitch-ref", "orbit-pitch-ccw-w50", "orbit-hand", "orbit-split",
                "orbit-hand-lfo", "orbit-decay"]))
P.append("""<h3>Axis and the bank, as settings of the same engine</h3>
<p><b>Axis</b>: two springs along an Angle and at right angles to it, Split apart; the figure leans along the spring.
  <b>The bank</b>: a mode at each of the first eight harmonics, each the direction Handedness chooses; draw a circle one way and
  only one set rings.</p>""")
P.append(cards(["orbit-axis", "orbit-bank"]))
P.append("<h3>On every material, beside the plain resonator</h3>")
P.append(cards(sum([["orbit-" + m, "orbit-ref-" + m] for m in ("sine", "glass", "bass", "pluck", "owner")], [])))

# ---- 2. Spin
P.append("""
<h2 id="spin">2. Spin: the frequency shifter, and Vortex</h2>
<p>Each channel is made analytic by a Hilbert pair (Niemitalo's two chains of four allpass sections) and the figure split into what
  turns each way. <b>Raw</b> (Polar) turns the whole figure as drawn: what turns with it goes up, what turns against it goes down, and a
  line is ring-modulated. <b>Clean</b> shifts each channel up by the same rate, every partial up, mono-safe. <b>Handedness</b> runs
  between the two. <b>Mid only</b> makes a circle of the middle and turns that. <b>Rate</b> is in hertz or, per voice, a ratio of each
  note's pitch. <b>Mix</b> is taken against the allpassed signal, so it adds no phasing at a rate of nought. <b>Low keep</b> leaves the
  bass below a crossover unshifted.</p>
<h3>The rose standing still</h3>
<p>Raw on a saw note, as the screen draws it, at two moments 0.6 s apart: at a simple ratio of the note the figure closes into a
  rose and stands still; just off one (0.51) it turns.</p>
<div class="figs">""")
for r in R["roses"]:
    P.append('<div class="fig"><div class="pair">%s%s</div><div class="cap">Rate %s times the note (%s)</div></div>'
             % (xy_svg(thin(r["a"], 400), size=120, label="at 2.0 s"), xy_svg(thin(r["b"], 400), size=120, label="at 2.6 s"), esc(r["ratio"]), esc(r["label"])))
P.append("</div><h3>Sweeps</h3>")
P.append(cards(["spin-ratio-clean", "spin-ratio-raw", "spin-hand", "spin-hand-w100", "spin-mid", "spin-slow-mix", "spin-lfo"]))
gs = at("spin clean 20 Hz")
P.append("""<h3>A chord: a ratio of each note, or the same hertz for all, beside a standard shifter</h3>
<p>In hertz every note moves by the same amount, so the intervals sour; as a ratio each note keeps its own, and the chord stays a chord.
  The standard shifter is an ideal one made offline from the plain chord; Clean in hertz should sound the same (blind pair F).
  Counted off where a clean shift puts each partial, the chord's grit is %s dB at 20 Hz and %s at half of each note, against the source's %s.</p>"""
         % (n(gs["grit_shifted"]), n(at("spin clean 0.5x")["grit_shifted"]), n(dry3["grit"])))
P.append(cards(["spin-hz-chord", "spin-ratio-chord", "spin-ssb-chord"]))
P.append("""<h3>Vortex: the shifter in a feedback loop</h3>
<p>Each echo comes back turned by Twist and shifted again (Echobode's arrangement), the radius limited and DC blocked inside. A
  short Time makes a comb whose peaks sit off the harmonics; a drifting twist slides them forever.</p>""")
P.append(cards(["vortex-feedback", "vortex-feedback-raw", "vortex-twist", "vortex-time", "vortex-drift"]))
hi = {(h["sections"], h["hz"]): h["image"] for h in R["hilbert"]}
P.append("""<h3>Low keep, and four sections or six</h3>
<p>Niemitalo's four-section pair holds its 90 degrees from about 22 Hz at 48 kHz; below that the wrong sideband leaks (%s dB at
  12 Hz, %s at 20). A six-section refit (by HIIR's design) holds it to %s dB at 12 Hz for %s units a voice instead of %s. Low keep
  is the other answer: leave the bass unshifted.</p>""" % (n(hi[(4, 12.0)]), n(hi[(4, 20.0)]), n(hi[(6, 12.0)]),
                                                          n(COST["spin-clean-6"]["units"], 0), n(COST["spin-clean-4"]["units"], 0)))
P.append(cards(["spin-lowkeep", "spin-slow-4", "spin-slow-6"]))
P.append("<h3>On every material</h3>")
P.append(cards(["spin-" + m for m in ("sine", "glass", "bass", "pluck", "owner")]))

# ---- 3. Rosette
r4a = at("rosette 4 against", 1, 100)
P.append("""
<h2 id="rosette">3. Rosette: symmetry chooses the harmonics</h2>
<p>Copies of each note's figure, each a further n-th of its period late and a further n-th of a turn round, added. Only the harmonics
  that fit the n-fold symmetry survive, and which those are depends on which way each turns. The <b>turn</b> chooses the set: with the
  note, the fundamental is kept; against, it is dropped. An ordinary comb with the same delays cannot tell the two ways apart.</p>
<p>The plainest case, at Width 100 with four petals: turned with the note the Rosette keeps every odd harmonic, exactly as the comb
  does; turned against, the comb still keeps them all and the Rosette keeps none - the note falls %s dB. That is the
  handedness-selective behaviour, on this instrument's own figure.</p>
<h3>Sweeps</h3>""" % n(-r4a["level"]))
P.append(cards(["rosette-petals", "comb-petals", "rosette-class", "comb-class", "rosette-class-w50"]))
P.append("<h3>On every material</h3>")
P.append(cards(["rosette-pad"] + ["rosette-" + m for m in ("sine", "glass", "bass", "pluck", "owner")]))
P.append("""<h3>Power, for comparison</h3>
<p>The figure's angle multiplied, a point at a time: on one note it moves the register up (2 an octave, 3 an octave and a fifth)
  rather than choosing harmonics. It is a bend, so it adds harmonics and, unoversampled here, aliases: %s dB of grit on the triad
  where the Rosette reads %s.</p>""" % (n(at("power 2")["grit"]), n(at("rosette 3")["grit"])))
P.append(cards(["power-steps", "power-pad", "power-glass", "power-owner"]))

# ---- 4. Crush
P.append("""
<h2 id="crush">4. Crush: today's Snap, unchanged</h2>
<p>The reference the new types are heard against: Snap 5 on each note, the one bend you use. Your preset is shown with its own Snap 6.</p>""")
P.append(cards(["crush-" + m for m in ("saw", "pad", "glass", "bass", "pluck", "owner")]))
P.append("<h3>The plain materials, and your preset as it is today</h3>")
P.append(cards(["plain-" + m for m in ("saw", "saw-w100", "sine", "pad", "glass", "bass", "pluck", "owner", "owner-today")]))

# ---- 5. Afterglow
P.append("""
<h2 id="glow">5. Afterglow: an echo that fades like a phosphor</h2>
<p>A rack candidate. A phosphor does not fade at a fixed rate: bright light fades fast and dim light lingers, so a loud hit and a soft
  one end in the same faint ghost. <b>Kinetics</b> runs from an ordinary echo (nought: exactly a plain feedback delay, the reference)
  to a phosphor's decay. The echo's half-life is tied to the screen: here 20 times the trace's half-life at its Persistence, so the
  echo fades with the trace (the trace's own half-life, 32 ms at 0.3, is too short for an echo). <b>Two phosphors</b> adds a slower,
  darker tail. The arpeggio's accents are struck harder than the rest, which is where Kinetics shows; the preset's own delay is off.</p>""")
P.append(cards(["glow-kinetics", "glow-plain", "glow-full", "glow-two", "glow-lfo", "glow-owner"]))
P.append("<h3>Tied to Persistence: the same echo at the screen's three steps</h3>")
P.append(cards(["glow-persist-0.3", "glow-persist-0.12", "glow-persist-0.04"]))

# ---- 6. Drift
P.append("""
<h2 id="drift">6. Drift: a frequency-shift ensemble</h2>
<p>A rack candidate, proposed in the research as "Shimmer"; that name is taken by the shimmer reverb, so it is <b>Drift</b> here.
  Three to six copies, each with its own 5 to 30 ms delay and its own slow, unrelated shift: every partial beats at the same rate and
  nothing wobbles in pitch, so it moves without vibrato. <b>Wander</b> walks each shift on its own. The copies are high-passed at 150 Hz
  so the bass stays dry. The reference is the instrument's own Chorus.</p>""")
P.append(cards(["drift-delay", "drift-copies", "drift-wander", "drift-pad", "chorus-pad", "drift-glass", "chorus-glass", "drift-owner"]))

# ---- 7. Blind
P.append("""
<h2 id="blind">7. Blind: can you tell these apart?</h2>
<p>Pairs and triples, unlabelled and in a shuffled order, each matched in loudness. Decide before you open the answers.</p>""")
for b in R["blind"]:
    P.append('<h3>%s</h3><div class="clips">' % esc(b["key"]))
    for i, f in enumerate(b["files"]):
        P.append('<div class="clip"><div>%s%d</div><audio controls preload="none" src="%s"></audio></div>' % (esc(b["key"]), i + 1, esc(f["file"])))
    P.append("</div>")
P.append("<details><summary>The answers</summary><ul>")
for b in R["blind"]:
    P.append("<li><b>%s</b>: %s %s</li>" % (esc(b["key"]), " &middot; ".join("%s%d is %s (%s)" % (esc(b["key"]), i + 1, esc(f["is"]), esc(MATNAME[f["mat"]]))
                                                                    for i, f in enumerate(b["files"])), esc(b["answer"])))
P.append("</ul></details>")

# ---- 8. Measures
P.append("""
<h2 id="measures">8. Measures</h2>
<p>On the saw: a triad held (A3, C#4, E4) for chord grit, and one note for new partials, each against the plain saw through the core as
  it is. Grit is the audit's: the share of the held chord's energy off every note's harmonics. New partials: the energy farther than
  3 Hz from anything the source had. Mono loss: the mono sum against the two ears, the dry saw reading %s dB.
  A shifter moves every partial by design, so for Spin the grit is also counted off where a clean shift puts each one.</p>""" % n(dry3["mono"]))
rows = []
names = [("dry", "the plain saw"), ("orbit ccw", "Orbit, Pitch 3, counter-clockwise"), ("orbit cw", "Orbit, Pitch 3, clockwise"),
         ("orbit, plain resonator", "a plain resonator (reference)"), ("orbit split 6 Hz", "Orbit, Pitch 2, Split 6 Hz"),
         ("axis 45 degrees", "Axis, 45 degrees"), ("orbit bank ccw", "the bank, counter-clockwise"),
         ("spin clean 0.5x", "Spin Clean, half of each note"), ("spin raw 0.5x", "Spin Raw, half of each note"),
         ("spin handed 0.5x", "Spin, Handedness half way"), ("spin mid 0.5x", "Spin Mid only"), ("spin clean 20 Hz", "Spin Clean, 20 Hz"),
         ("spin raw 20 Hz", "Spin Raw, 20 Hz"), ("spin clean 0.3 Hz mix 50", "Spin Clean 0.3 Hz, Mix 50"), ("vortex 3 Hz fb 0.7", "Vortex, 3 Hz, Feedback 0.7"),
         ("rosette 3", "Rosette, 3 petals"), ("rosette 4", "Rosette, 4 petals, with"), ("rosette 4 against", "Rosette, 4 petals, against"),
         ("comb 4", "comb, 4 copies (reference)"), ("power 2", "Power 2"), ("power 3", "Power 3"), ("crush", "Crush (Snap 5, each note)"),
         ("afterglow kin 1", "Afterglow, Kinetics 1"), ("drift 4", "Drift, 4 copies")]
for k, lab in names:
    a = at(k); o = at(k, 1)
    rows.append([lab, n(a["level"]), n(a["grit"]) + (" (%s shifted)" % n(a["grit_shifted"]) if "grit_shifted" in a else ""),
                 n(o["added"]), n(a["mono"])])
P.append(table(["Setting", "Level (dB)", "Chord grit (source %s)" % n(dry3["grit"]), "New partials, one note", "Mono loss"], rows,
               numeric={1, 2, 3, 4}, hot=lambda r, c, v: c == 2 and not v.startswith("-4") and not v.startswith("-5") and not v.startswith("-6") and "shifted" not in v))
P.append("""<p class="soft">Marked: grit above -40 dB, where the audit's chords began to sound gritty. Spin's plain grit reads near nought
  because every partial has moved off the notes' harmonics, which is the point; counted where it puts them, Clean is as clean as the
  source. New partials read near nought for every shifter for the same reason, and should read low for Orbit, the Rosette, the comb
  and Afterglow, which only make partials louder or quieter.</p>""")
P.append("<h3>The selection, harmonic by harmonic (saw note, Width 100)</h3>")
P.append(table(head, [dirs_row("plain", d100), dirs_row("Orbit, Pitch 3, counter-clockwise", oc["dirs"]),
                      dirs_row("Orbit, Pitch 3, clockwise", ow["dirs"]), dirs_row("Rosette 4, with", at("rosette 4", 1, 100)["dirs"]),
                      dirs_row("Rosette 4, against", r4a["dirs"]), dirs_row("comb 4", at("comb 4", 1, 100)["dirs"])],
               numeric=set(range(1, 10))))
P.append("<h3>The Hilbert pair: what is left of the wrong sideband</h3>")
hz = sorted({h["hz"] for h in R["hilbert"]})
P.append(table(["Sections"] + ["%g Hz" % h for h in hz], [["%d" % s] + [n(hi[(s, h)]) for h in hz] for s in (4, 6)], numeric=set(range(1, len(hz) + 1))))
P.append("<p class=\"soft\">A sine at each frequency through Clean Spin at +7 Hz: the power left at the frequency less 7 Hz under the power at "
         "plus 7, in dB.</p>")
P.append("<h3>Cost</h3>")
P.append(table(["Stage", "ns a sample", "Units"], [[esc(c["name"]), n(c["ns"]), n(c["units"])] for c in R["cost"]], numeric={1, 2}))
P.append("""<p class="soft">Timed on this machine against the Plane's own step at 2x through Mirror, which the governor's model costs at 30 units;
  the dearest of three runs. The budget is 350 units; a plain saw voice costs about 4.5, and Each note's bend 27 a voice at 2x. The
  types cost per voice, the rack candidates per module. The Rosette here computes its turns afresh each sample; a build would hold them,
  and would cost less. The bank and the seven-petal Rosette are dear enough that a full chord of either would bring the governor in.</p>""")

# ---- how
ar = R["at_rest"]
P.append("""
<h2 id="how">How it was made</h2>
<ul>
  <li>The prototypes are <code>proto.h</code>; <code>build.py</code> copies the core's headers and patches three of them (voices, plane,
    generator) to call it, the Plane and Space study's method. Each type acts on each Poly voice's heard pair before the sum, as Each note
    does, at the voice's own pitch, and the screen draws the heard mix, so Scan reads what is heard. Round bass plays one note at a time,
    so there the type sits at the Plane's place on the sum, at the playing note's pitch. Afterglow and Drift sit where a rack module would.</li>
  <li>At rest the copy is the core to the bit: %d of %d renders identical (every material, your preset as it is, and Snap on each note).</li>
  <li>Clips are 8 seconds: a sweep runs from 0.6 s to 7 s; parked clips compare two choices. Matched in loudness (the sounding stretch at
    -20 dB RMS), 64 kbps MP3. The "dB before matching" on each clip is its level against the plain material.</li>
  <li>Each measure was null-tested first (<code>validate.py</code>): %d checks on signals with known answers, each seen to go red when the
    measure is broken on purpose. Failures: %s.</li>
  <li>Your preset is the cross-reading one from the Plane and Space study, with its Twist and Snap taken out so the type replaces them.</li>
</ul>
<p class="soft">Sources are in REFERENCES.md: Niemitalo's Hilbert pair, HIIR's design, Bode and Echobode, Mathews and Smith's phasor filter,
  Wardle, Schroeder, Weinreich, Esqueda, Valimaki and Parker, and the Becquerel law for the phosphor.</p>
</main>
</body>
</html>
""" % (sum(1 for a in ar if a["identical"]), len(ar), len(V["checks"]) + len(V["image_checks"]) + 2, ", ".join(V["failures"]) or "none"))

open(os.path.join(HERE, "index.html"), "w").write("".join(P))
print("index.html", os.path.getsize(os.path.join(HERE, "index.html")))
