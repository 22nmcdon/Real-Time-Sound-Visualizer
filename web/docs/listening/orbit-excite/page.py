"""The Orbit exciter study: index.html from results.json and the words below.

    python3 web/docs/listening/orbit-excite/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, table, n

R = json.load(open(os.path.join(HERE, "results.json")))
CL = {c["id"]: c for c in R["clips"]}
SND, PHR, KIND = R["sounds"], R["phrases"], R["kinds"]

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .set { color: var(--text-soft); font-size: 0.76rem; line-height: 1.35; margin-top: 2px; }
  .clip .lvl { color: var(--slate); font-size: 0.74rem; }
  .clip.ref { border-left: 4px solid var(--line); } .clip.wet { border-left: 4px solid var(--gold); }
  .clip.letter .name { font-size: 1.3rem; }
  .row { margin: 16px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .clips { grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); }
  details.reveal { margin: 6px 0 12px; } details.reveal summary { cursor: pointer; color: var(--rust); font-weight: 600; }
  .grid6 { display: grid; grid-template-columns: 110px repeat(2, 1fr); gap: 6px; align-items: center; margin: 6px 0 14px; }
  .grid6 .h { font-weight: 600; color: var(--charcoal); font-size: 0.86rem; }
  .grid6 .cell { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 4px 6px; font-size: 0.76rem; }
  .grid6 audio { width: 100%; height: 28px; }
  .plot svg { width: 100%; height: auto; display: block; background: var(--paper); border: 1px solid var(--line); border-radius: 8px; }
  .key { font-size: 0.8rem; color: var(--text-soft); }
  @media (max-width: 600px) { .grid6 { grid-template-columns: 70px 1fr 1fr; } }
"""

def card(cid, label=None, setting=True, letter=False):
    c = CL[cid]
    ref = c["kind"] == "none" or (c["kind"] == "ladder" and c["ladder"] == 0)
    lvl = ""
    if not letter and c["diff"] is not None:
        lvl = '<div class="lvl">differs from today\'s Orbit by %s dB · %s dB louder before matching</div>' % (n(c["diff"]), n(c["vs_orbit"]))
    sett = '<div class="set">%s</div>' % esc(KIND[c["kind"]][1]) if setting and c["kind"] in KIND and not letter else ""
    return ('<div class="clip %s%s"><div class="name">%s</div>%s%s<audio controls preload="none" src="%s"></audio></div>'
            % ("letter " if letter else "", "ref" if (ref and not letter) else "wet", esc(label or c["label"]), sett, lvl, esc(c["audio"])))

def head(c, extra=""):
    return '<div class="row"><b>%s</b> <span class="what">%s; Orbit at Ring %d, Colour %d%s.</span></div>' % (
        esc(SND[c["sound"]][0]), esc(PHR[c["phrase"]]), c["ring"], c["colour"], extra)

# ---- the blind round
blind = []
for i, (snd, phr, ring, col) in enumerate(R["blind"]):
    ids = ["blind%d-%s" % (i + 1, L.lower()) for L, _ in R["letters"][str(i)]]
    blind.append('<h3>Round %d</h3>' % (i + 1) + head(CL[ids[0]]) + '<div class="clips">%s</div>' % "".join(
        card(cid, label=L, letter=True) for cid, (L, _) in zip(ids, R["letters"][str(i)])))
reveal = "".join("<li>Round %d: %s</li>" % (i + 1, "; ".join("<b>%s</b> %s" % (L, esc(KIND[k][0])) for L, k in R["letters"][str(i)]))
                 for i in range(len(R["blind"])))

# ---- every candidate on every sound
EACH = (("sine", "melody"), ("harmonic", "held"), ("felt", "chords"), ("softpad", "held"), ("glass", "repeated"))
each = "".join(head(CL["each-%s-none" % s]) + '<div class="clips">%s</div>' % "".join(
    card("each-%s-%s" % (s, k)) for k in ("none", "noise", "click", "strike", "turn")) for s, _ in EACH)
over_rows = [[esc(SND[s][0])] + [n(CL["each-%s-%s" % (s, k)]["over"]) for k in ("none", "noise", "click", "strike", "turn")] for s, _ in EACH]

vel = "".join(head(CL["vel-%s-none" % s]) + '<div class="clips">%s</div>' % "".join(
    card("vel-%s-%s" % (s, k)) for k in ("none", "turn", "turnvel", "noise", "noisevel", "strike")) for s in ("sine", "felt"))

# ---- Ring and Colour
def gridblock(snd):
    c0 = CL["grid-%s-r25-c30-none" % snd]
    rows = ['<div class="h"></div><div class="h">Colour 30</div><div class="h">Colour 75</div>']
    for ring in (25, 55, 85):
        rows.append('<div class="h">Ring %d</div>' % ring)
        for col in (30, 75):
            a, b = CL["grid-%s-r%d-c%d-none" % (snd, ring, col)], CL["grid-%s-r%d-c%d-turn" % (snd, ring, col)]
            rows.append('<div class="cell">today<audio controls preload="none" src="%s"></audio>with the burst <span class="lvl">(%s dB)</span>'
                        '<audio controls preload="none" src="%s"></audio></div>' % (esc(a["audio"]), n(b["diff"]), esc(b["audio"])))
    return '<div class="row"><b>%s</b> <span class="what">%s.</span></div><div class="grid6">%s</div>' % (
        esc(SND[snd][0]), esc(PHR[c0["phrase"]]), "".join(rows))
grids = "".join(gridblock(s) for s in ("sine", "felt", "glass"))

# ---- the ladder
lad = '<div class="clips">%s</div>' % "".join(card("ladder-%03d" % x, setting=False) for x in range(0, 101, 10))
LAD = R["ladder"]
W, H, lo, hi = 720, 220, -90, -10
inks = ["--charcoal", "--slate", "--gold", "--sage", "--rust", "--text-soft", "--ink2", "--line"]
def poly(v, ink, dash=""):
    pts = " ".join("%.1f,%.1f" % (W * (i + 0.5) / len(v), H * (hi - max(lo, min(hi, y))) / (hi - lo)) for i, y in enumerate(v))
    return '<polyline points="%s" fill="none" stroke="var(%s)" stroke-width="1.6"%s/>' % (pts, ink, dash)
gl = "".join('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/><text x="4" y="%.1f" font-size="10" fill="var(--text-soft)">%d dB</text>'
             % (H * (hi - y) / (hi - lo), W, H * (hi - y) / (hi - lo), H * (hi - y) / (hi - lo) - 2, y) for y in (-20, -40, -60, -80))
thr = H * (hi + 50) / (hi - lo)
gl += '<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--rust)" stroke-dasharray="4 3"/>' % (thr, W, thr)
names = list(LAD)
lines = "".join(poly(LAD[k]["ring"], inks[i % len(inks)], ' stroke-dasharray="3 3"' if k.startswith("null") else "") for i, k in enumerate(names))
key = " · ".join('<b style="color:var(%s)">%s</b>' % (inks[i % len(inks)], esc(k)) for i, k in enumerate(names))
PLOT = ('<div class="plot"><svg viewBox="0 0 %d %d" role="img" aria-label="each 5 per cent step of the Mallet against the ring">%s%s</svg></div>'
        '<div class="key">Each 5 per cent step of the Mallet, from 0 to 100 left to right: how much the phrase changes, against the ring itself, in dB. '
        'The dashed red line is -50 dB. %s.</div>') % (W, H, gl, lines, key)
lad_rows = [[esc(k), n(min(v["dry"])), n(min(v["ring"]))] for k, v in LAD.items()]

worst_ring = min(min(v["ring"]) for k, v in LAD.items() if not k.startswith("null"))
worst_dry = min(min(v["dry"]) for k, v in LAD.items() if not k.startswith("null"))
cost = R["cost"]
extra_pc = 100 * (cost["proto_burst"] - cost["stock"]) / cost["stock"]
at_rest = all(r["identical"] for r in R["at_rest"])
lv = R["levels"]

P = ["""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Orbit's mallet</title>
<style>""", STYLE, EXTRA, """</style>
</head>
<body><main>
<h1>Orbit's mallet</h1>
<p class="soft">A listening study, 2 December. Should Orbit be struck at the start of each note, and how?</p>
<div class="box decide-box"><p><span class="tag decide">Round 2</span> Your blind round overturned this page's recommendation.
<a href="round2.html">Round 2</a> says what the jarring was and offers gentle, tuned bursts in its place.</p></div>
<nav><a href="#blind">Blind round</a><a href="#each">Every candidate</a><a href="#vel">Velocity</a><a href="#grid">Ring and Colour</a><a href="#ladder">The knob, step by step</a><a href="#rec">Recommendation</a><a href="#how">How it was made</a></nav>

<div class="box judgement-box"><p><span class="tag judgement">The question</span><br>
Orbit rings each harmonic of a note in the direction that harmonic turns. A sine has only one harmonic, so on a sine
Orbit can only swell the note and carry it on. The idea was an <b>exciter</b>: a tiny burst at the start of each note,
fed only into Orbit's ringing and never heard directly, so that even a sine sets all eight of Orbit's harmonics
ringing, like a glass struck with a mallet or a drop of water. This page lets you choose which burst, if any.</p></div>

<p>Every clip on this page is matched in loudness to the others, so you are comparing colour, not volume. Everything is
Poly, on sounds Orbit is for: a sine, Harmonic tone, the Felt piano, a soft pad and a glass pluck made for this page,
playing tunes, chords, held chords and repeated notes (no lead, no bass, no Tine piano).</p>

<h2 id="blind">1. Blind round</h2>
<p>Three rounds of six clips. In each, one is today's Orbit with nothing added and the others are five different bursts.
Listen before you open the answers, and note which letter you would keep in each round, and whether any is better than
none at all.</p>
""", "".join(blind), """
<details class="reveal"><summary>Reveal the letters</summary><ul>""", reveal, """</ul></details>

<h2 id="each">2. Every candidate, labelled</h2>
<p>The five on each sound, at a middle Ring (55) and Colour (50). What each one is:</p>
<ul>""", "".join("<li><b>%s</b>: %s.</li>" % (esc(v[0]), esc(v[1])) for k, v in KIND.items() if not k.endswith("vel")), """</ul>
<p>Each burst's level was set once, the same way for all: on a sine chord at Ring 55, the ring it adds peaks at %d per cent
of the chord's own peak. Ring and Colour then act on the burst as they act on the note's own ring. The Strike follows each
sound's own Strike knob, which is 50 on everything here but the Felt piano (70), so it plays at about half the others' level:
that is what tying it to the Picture's Strike would mean.</p>
""" % round(100 * R["onset"]), each, """
<h3>What the burst adds, measured</h3>
<p>How much of the first half second of the first note or chord is not the notes' fundamentals, in dB (on a sine, all of it is
Orbit's ring on the upper harmonics; higher is more):</p>
""", table(["Sound", "Today", "Noise", "Click", "Strike", "Turning noise"], over_rows, numeric={1, 2, 3, 4, 5}), """
<p>For the same peak at the start, noise that turns with the note gives the most ring and the Strike (tuned to the note) the
least: a burst drawn the way the voice draws itself lands its energy on exactly the modes Orbit weighs, where plain noise and a
click spend half of it on the other direction.</p>

<h2 id="vel">3. Velocity</h2>
<p>One note six times, soft to loud. The plain bursts strike every note alike; the velocity versions strike a soft note
softly and a loud one hard and short, so a harder note rings brighter, as a felt hammer does. The Strike follows velocity
by design.</p>
""", vel, """
<h2 id="grid">4. Ring and Colour, with and without the burst</h2>
<p>Turning noise at Ring 25, 55 and 85 and Colour 30 and 75. Each cell has today's Orbit first and the burst second; the
figure in brackets is how different the second is from the first. At Ring 25 the burst is faint, as all of Orbit is; at
Ring 85 with a high Colour it is a large part of the sound.</p>
""", grids, """
<h2 id="ladder">5. The knob, step by step</h2>
<p>If the burst becomes a knob - call it <b>Mallet</b> - every step of it has to change the sound, a sine included. Here
it is in tenths on a sine (a chord struck and let go, then a note), Ring 55, Colour 50. Mallet raises the burst's level in
proportion and makes it harder as it goes, from a soft 12 ms to a hard 1.5 ms. Nought is today's Orbit exactly.</p>
""", lad, """
<p>Every 5 per cent, measured: how much the phrase changes from the step before. Seven cases on a sine (Ring 25, 55, 85; Colour 0, 50, 100), the Felt piano and the
soft pad, and a null, a Mallet that stops at 50, which must read nothing from there on (it does, -150 dB):</p>
""", PLOT, table(["Case", "Smallest step, of the dry (dB)", "Smallest step, of the ring (dB)"], lad_rows, numeric={1, 2}), """
<p>The smallest step anywhere is @WR@ dB of the ring itself and @WD@ dB of the dry sound (at Ring 25, where Orbit is faint
throughout). Every step changes the sound on a sine.</p>

<h2 id="rec">6. Recommendation</h2>
<div class="box decide-box">
<p><span class="tag decide">In plain words</span></p>
<ul>
<li><b>Yes, an exciter belongs</b>, if you like what you hear in the blind round. On a sine it is the difference between a
note that swells and a struck glass: the upper harmonics ring from the first instant, then fade into Orbit's tail. On the
Felt piano and the pad it adds a bell-like shimmer at each new note.</li>
<li><b>The one to use is the noise that turns with the note.</b> It is the loudest ring for the same attack, it keeps
Orbit's idea (each harmonic struck the way the note itself turns it, so the picture's rosette keeps its direction) and it
cannot click: nothing of the burst is heard except through Orbit's ringing, which is narrow, so the attack is a ring, not a
tick. The click sounds more like a pluck; the Strike, tied to the Picture, is too quiet at most sounds' Strike setting and
would change every preset that already sets a Strike, so it is not recommended.</li>
<li><b>It should follow how hard you play</b> (the "by velocity" clips): a soft note barely strikes, a hard one strikes
hard and bright. Judge it on the soft-to-loud rows in section 3; if you prefer every note struck alike, that is an
easy change.</li>
<li><b>On the face: a third knob on Orbit's line, Mallet</b>, after Ring and Colour. Nought is today's Orbit exactly, so
every setup you have stays as it is until you turn it. Every step of it changes the sound, measured above.</li>
<li><b>Why not fold it into Ring or Colour.</b> Either would change every Orbit sound already saved, which the rule for this
work forbids, and each would then move two things at once: Ring would no longer be "how much" alone, and a pad you want to
swell without a mallet would have no setting that does it. A switch was the third option, but one fixed level is too loud at
Ring 85 and inaudible at Ring 25; a knob lets you set it to the sound.</li>
<li><b>One thing to fix if it is built:</b> Orbit's loudness trim does not yet count the mallet, so at Ring 85 with a high
Colour the sound before matching is up to 9 dB louder than today's Orbit (the Felt piano's melody). The trim would need to
take the Mallet into account, as it takes the Colour.</li>
</ul>
<p><span class="tag numbers">What it costs</span></p>
<ul>
<li><b>Latency:</b> none. The burst is added to what the modes hear at the moment the note starts.</li>
<li><b>CPU:</b> 30 seconds of Felt piano chords at Ring 85 rendered in @C1@ s with today's core, @C2@ s with the prototype
switched off and @C3@ s with the burst on, about @PC@ per cent of the whole instrument and inside the noise. The burst lasts
a few milliseconds a note: two random numbers and a few multiplications a sample while it lasts, against Orbit's sixteen
resonators every sample.</li>
<li><b>Governor:</b> nothing new to count. A voice's Orbit is already counted (40 units, <code>kOrbitBankCost</code>); the burst is over before the governor could
step anything down.</li>
<li><b>Old setups:</b> bit-exact. With the prototype in the core and switched off, @REST@ on all four sounds tried with Orbit at
Ring 85 (the renders compared byte for byte). A real Mallet would be an additive field, nought by default: no version bump,
no decode pass.</li>
</ul></div>

<h2 id="how">7. How it was made</h2>
<ul>
<li>The prototype is <code>excite.h</code> in this folder; <code>build.py</code> copies the core and patches
<code>voices.h</code> in four places to call it, and <code>study.py</code> renders through that copy and the core as it is.
Nothing under <code>core/include</code> changed: the core's Orbit pieces (<code>orbitknobs</code>, <code>planetypes</code>) pass
on this branch.</li>
<li>The burst is added where <code>orbit.h</code> says an exciter would go: to the voice's pair at its full quarter turn,
handed to the modes, divided by each mode's input gain so it starts the ring at the same level whatever the Ring.</li>
<li>Levels, calibrated as in section 2 (the burst's level in units of a mode's unity gain): noise @L1@, click @L2@, Strike @L3@
(at Strike 100 and velocity 80), turning noise @L4@, Mallet at 100 @L5@.</li>
<li>Loudness: every clip at -20 dB RMS over its phrase, peaks under -1 dB, from the instrument's output before its limiter,
encoded at 64 kbps.</li>
<li>Only Poly was tried. In Mono and Dyad Orbit runs once at the Plane's place, not per voice; the burst would go in there at
each new note in the same way.</li>
<li>Credit: Karplus and Strong's plucked string, Adrien's modal synthesis, Cook's PhISM, Chaigne and Askenfelt's felt hammer
and Mutable Instruments' Elements, each in <code>REFERENCES.md</code> with what it gave.</li>
</ul>
</main></body></html>
"""]

html = "".join(P)
for k, v in {"WR": n(worst_ring), "WD": n(worst_dry), "C1": "%.2f" % cost["stock"], "C2": "%.2f" % cost["proto_idle"],
             "C3": "%.2f" % cost["proto_burst"], "PC": "%.0f" % extra_pc, "REST": "identical" if at_rest else "NOT identical",
             "L1": lv["noise"], "L2": lv["click"], "L3": lv["strike"], "L4": lv["turn"], "L5": lv["ladder"]}.items():
    assert html.count("@%s@" % k) == 1, k
    html = html.replace("@%s@" % k, str(v))
open(os.path.join(HERE, "index.html"), "w").write(html)
print("index.html", len(html))
