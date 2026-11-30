"""The simple Plane study's page: index.html from results.json and validate.json.

    python3 web/docs/listening/simple-plane/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, table, n

R = json.load(open(os.path.join(HERE, "results.json")))
V = json.load(open(os.path.join(HERE, "validate.json")))
M, CL = R["measures"], R["clips"]
AM = R["amounts"]
SOUNDS = ["saw1", "saw3", "pad3", "bass1", "brass3"]
SHORT = {"saw1": "Saw, one note", "saw3": "Saw, triad", "pad3": "Tidal glass", "bass1": "Round bass", "brass3": "Velocity brass"}
MAIN = {"saw1": "each", "saw3": "each", "pad3": "each", "bass1": "chord", "brass3": "each"}

def key(sk, mode, v, a, mix=1, law="lin"): return "|".join(str(p) for p in (sk, mode, v, a, mix, law))
def plain(sk): return M[key(sk, "plain", "-", 0)]

def flags(sk, mode, v, a, mix=1, law="lin"):
    """What the measures say to listen for: grit like today's unusable Plane (Each note over -20 dB
    and 3 dB over the sound's own), or a level that jumps (more than 3 dB either way)."""
    m = M.get(key(sk, mode, v, a, mix, law))
    if not m: return []
    out = []
    p = plain(sk)
    if "grit" in m and mode == "each" and m["grit"] > -20 and m["grit"] > p["grit"] + 3: out.append("grit")
    if abs(m["loud"] - p["loud"]) > 3: out.append("level")
    return out

def svg(points, scale):
    if not points: return ""
    s = 46 / scale
    if len(points) > 120: points = [points[round(i * (len(points) - 1) / 119)] for i in range(120)]
    pts = " ".join("%d,%d" % (round(50 + a * s), round(50 - b * s)) for a, b in points)
    return ('<svg viewBox="0 0 100 100" role="img" aria-label="the figure"><path d="M50 0V100M0 50H100" stroke="var(--grid)"/>'
            '<polyline points="%s" fill="none" stroke="var(--ink)" stroke-width="1"/></svg>' % pts)

def cell(k, scale, cap):
    c = CL.get(k)
    if not c: return '<div class="fig empty"></div>'
    parts = k.split("|")
    if parts[2] == "zero": parts[1] = "plain"
    f = flags(*[parts[0], parts[1], parts[2], float(parts[3]) if parts[3] != "0" else 0, float(parts[4]), parts[5]]) if parts[1] != "plain" else []
    mark = "".join('<span class="flag" title="%s">%s</span>' % (esc(FLAGTIP[x]), x) for x in f)
    return ('<div class="fig">%s<div class="cap">%s %s</div><audio controls preload="none" src="%s"></audio></div>'
            % (svg(c["fig"], scale), cap, mark, esc(c["clip"])))

FLAGTIP = {"grit": "Chord grit over -20 dB in Each note: the measure says this will sound like today's unusable Plane",
           "level": "the level moves more than 3 dB before matching: the clips are matched, the instrument would not be"}

def scale_of(keys):
    return max([1e-6] + [max(max(abs(a), abs(b)) for a, b in CL[k]["fig"]) for k in keys if k in CL and CL[k]["fig"]])

def grid(v, sounds=SOUNDS, amounts=AM, mode=None, title=""):
    """Rows the sounds, columns the plain sound then each Amount: a figure and a clip each."""
    head = '<div class="row head"><div></div><div>Plain</div>%s</div>' % "".join("<div>Amount %d</div>" % round(a * 100) for a in amounts)
    rows = []
    for sk in sounds:
        md = mode or MAIN[sk]
        if md not in ("each", "chord"): continue
        if mode == "each" and sk == "bass1": continue
        ks = [key(sk, md, "zero", 0)] + [key(sk, md, v, a) for a in amounts]
        if not any(k in CL for k in ks[1:]): continue
        sc = scale_of(ks)
        rows.append('<div class="row"><div class="who">%s<span class="soft">%s</span></div>%s</div>'
                    % (SHORT[sk], "" if sk == "bass1" else ("Each note" if md == "each" else "Chord"),
                       "".join(cell(k, sc, "") for k in ks)))
    t = "<h3>%s</h3>" % title if title else ""
    return t + '<div class="grid g%d">%s%s</div>' % (len(amounts) + 1, head, "".join(rows))

def measure_table(variants, sounds=("saw1", "saw3", "pad3", "bass1", "brass3")):
    head = ["Type", "Sound", "Mode"] + ["%d" % round(a * 100) for a in AM]
    rows, hot = [], set()
    for v in variants:
        for sk in sounds:
            for mode in ("each", "chord"):
                if sk == "bass1" and mode == "each": continue
                p = plain(sk)
                cells = []
                for a in AM:
                    m = M.get(key(sk, mode, v, a))
                    if not m: cells.append("-"); continue
                    d = m["loud"] - p["loud"]
                    if "grit" in m: s = "%s dB &middot; grit %s" % (n(d, 1), n(m["grit"], 0))
                    else: s = "%s dB &middot; stair %s &middot; rich %s" % (n(d, 1), n(m["stair"], 0), n(m["rich"], 1))
                    f = flags(sk, mode, v, a)
                    if f: hot.add((len(rows), 3 + len(cells)))
                    cells.append(s)
                rows.append([R["variants"][v], SHORT[sk] + (" (own %s)" % ("grit %s" % n(p["grit"], 0) if "grit" in p else "rich %s" % n(p["rich"], 1))),
                             "Each note" if mode == "each" else ("Chord" if sk != "bass1" else "Mono")] + cells)
    return ('<details><summary>The measures, every sound and both modes</summary>%s<p class="soft">Each cell: the level '
            'change before matching, then Chord grit on a triad, or Stair and richness on one note. Marked: what the '
            'measures say to listen for.</p></details>' % table(head, rows, hot=lambda r, c, v: (r, c) in hot))

def pair_clips(items):
    """Small side-by-side cells: (label, key)."""
    sc = scale_of([k for _, k in items])
    return '<div class="figs">%s</div>' % "".join(cell(k, sc, esc(lbl)) for lbl, k in items)

def P(t): return "<p>%s</p>" % t
POWER = ["octy0", "crush0", "fold"]
TYPE = {"octy0": "Octave", "crush0": "Crush", "fold": "Fold"}

# ---------------------------------------------------------------- the words

def m(sk, mode, v, a, f="loud", mix=1, law="lin"):
    x = M[key(sk, mode, v, a, mix, law)][f]
    return x - plain(sk)["loud"] if f == "loud" else x

cost = R["cost"]
census = R["census"]
crows = census["rows"]
by = {}
for r in crows: by.setdefault((r["where"], r["lands"]), []).append(r["name"])

decide = """
<div class="box decide-box">
<p class="tag decide">Decide in chat - each line has my lean, from the measures; the ear decides</p>
<ol>
<li><b>Which types stay.</b> Octave, Crush and Fold, I'd say. Twist: keep or cut by ear (I'd cut it: on one note it
brightens much as Fold does, and on the sum it is the grittiest of all). Round, the one new candidate, I'd leave out.</li>
<li><b>Which Amount curve.</b> Octave: <i>moving fold line</i> or <i>crossfade</i> (I'd take the fold line: it keeps the level
better, and you can watch the line rise through the figure). Crush: <i>by bits</i> or <i>even</i> (I'd take by bits: its steps
grow evenly along the whole travel). Fold has one curve to approve.</li>
<li><b>Hard or soft Crush.</b> Hard, I'd say: Soft 20 and 40 take the steps away at the coarse end, which is the bitcrusher.
And one more for Crush: is its grid <i>fixed</i>, like Snap's (a fading note crumbles as it fades), or does it <i>follow the note</i>?
I'd keep it fixed.</li>
<li><b>The Mix law.</b> Linear. The wet and dry are the same note, so equal power makes the middle 2 to 5 dB louder than linear.</li>
<li><b>What the switch starts at.</b> Each note. Every candidate is clean there; on the sum (Chord) every one but Crush has
the grit you called unusable from about Amount 35 up.</li>
</ol>
</div>"""

intro = P("""You said the Plane's options hardly ever sound good, except Mirror Y on one note and Snap as a
bitcrusher. Here is the simpler module you agreed to test: one <b>Type</b> at a time, one <b>Amount</b> where 0 is nothing,
a <b>Mix</b>, and the <b>Each note &middot; Chord</b> switch already built. Every clip is the instrument itself, built
with the prototype types in place of today's bend, so the loop and the picture are all there.""") + P(
"""Each row is one sound; each column an Amount, after the plain sound. Every clip is matched in loudness and is
3.4 seconds long. Under each clip is the figure the screen draws. A small red word marks a setting where the measures
say to listen for something: <span class="flag">grit</span> is a chord grit like today's unusable Plane, and
<span class="flag">level</span> means the level moves more than 3 dB before matching (the clips are matched, but the
instrument would not be, unless the build matches it).""")

octave = (
    "<h2 id=\"octave\">1. Octave</h2>" + P(
    """Today's Mirror on the Y axis, the one mirror you would use: the right ear's signal folded onto its positive half,
    which on a sine is its octave. The figure folds into the top half of the screen. The left ear keeps the plain note.
    At Amount 100 both curves below are today's Mirror Y to the bit (checked on three sounds in both modes).""") +
    P("""<b>Two ways to make it continuous.</b> The <i>crossfade</i> mixes the plain right ear into the folded one; halfway
    it is a half-wave rectifier, so it acts from the first per cent. The <i>moving fold line</i> starts the fold line below
    the figure and raises it to the centre; nothing is folded until the line reaches the figure's lowest point, and then
    more and more. On the pad, the crossfade loses %s dB at 60 before matching where the fold line loses %s; on one saw
    note they reach the same octave at 100.""" % (n(-m("pad3", "each", "octy0", 0.6), 1), n(-m("pad3", "each", "octy1", 0.6), 1))) +
    grid("octy1", title="Moving fold line") + grid("octy0", title="Crossfade") +
    "<h3>Mirror X beside it</h3>" + P("""The same fold on the left ear instead, so you can confirm Y is the one. On one
    note the two measure almost the same (only the ear and the figure's direction differ); listen in headphones.""") +
    pair_clips([("%s, X, %d" % (SHORT[sk], round(a * 100)), key(sk, MAIN[sk], "octx0", a)) for sk in ("saw1", "bass1", "brass3") for a in (0.35, 1.0)]
               + [("%s, Y, %d" % (SHORT[sk], 100), key(sk, MAIN[sk], "octy0", 1.0)) for sk in ("saw1", "bass1", "brass3")]) +
    "<h3>On the sum (Chord)</h3>" + P("""The same Octave through Chord on a triad: every note folds against the others,
    and the grit climbs to about %s dB on the saw at 100 - what you heard as unusable. In Mono and Dyad there is no
    sum to go before, so the switch makes no difference there; that is where you found Mirror Y usable.""" % n(m("saw3", "chord", "octy0", 1.0, "grit"), 0)) +
    pair_clips([("%s, Chord, %d" % (SHORT[sk], round(a * 100)), key(sk, "chord", "octy0", a)) for sk in ("saw3", "pad3", "brass3") for a in (0.35, 1.0)]) +
    measure_table(["octy1", "octy0", "octx0"]))

crush = (
    "<h2 id=\"crush\">2. Crush</h2>" + P(
    """Snap, your bitcrusher: the figure rounded onto a grid of steps, both ears. Amount sets the step, from barely
    stepped (1/128 of full scale) to very coarse (a quarter). Today's Snap 6 sits at about 40 and Snap 5 at 60 on the
    <i>by bits</i> curve. A first try ran to a step of a half: at the top it rounded a quiet pad note to silence, and the
    first half of the travel did nothing you could hear, so both ends were brought in.""") +
    P("""<b>Two curves.</b> <i>By bits</i> doubles the step at an even rate, a bit for every fifth of the travel; its Stair on
    one saw note goes %s, %s, %s, %s across 15 to 100, evenly. <i>Even</i> grows the step faster, so more of the travel
    is coarse (%s, %s, %s, %s).""" % tuple(n(m("saw1", "each", v, a, "stair"), 0) for v in ("crush0", "crush1") for a in AM)) +
    grid("crush0", title="By bits, hard") + grid("crush1", title="Even, hard") +
    "<h3>Hard or soft</h3>" + P("""Today's Soft on the same grid, 20 and 40, beside hard. Soft rounds each riser; at the
    coarse end that takes the steps away (Stair reads none at 100 with either), which is the bitcrusher gone. At 35 and
    60 it mainly takes off the fizz.""") +
    pair_clips([("%s, %s, %d" % (SHORT[sk], lbl, round(a * 100)), key(sk, MAIN[sk], v, a))
                for sk in ("saw1", "bass1", "brass3") for a in (0.35, 0.6) for v, lbl in (("crush0", "hard"), ("crushS20", "Soft 20"), ("crushS40", "Soft 40"))]) +
    "<h3>A fixed grid, or one that follows the note</h3>" + P("""Snap's grid is fixed: a quiet note is crushed harder than a loud
    one, and a fading note crumbles as it fades - that is what a bitcrusher does. The alternative makes the step a share of
    the note's own running size (the same follower as Fold, below), so every note gets the same grain whatever its level.""") +
    grid("crushR", title="By bits, the grid follows the note") +
    "<h3>On the sum (Chord)</h3>" + P("""Crush is the one type that stays fairly clean on the sum until high Amounts
    (the saw triad's grit is %s dB at 60 and %s at 100 in Chord, against %s in Each note), because a grid does not
    multiply one note by another.""" % (n(m("saw3", "chord", "crush0", 0.6, "grit"), 0), n(m("saw3", "chord", "crush0", 1.0, "grit"), 0), n(m("saw3", "each", "crush0", 1.0, "grit"), 0))) +
    pair_clips([("%s, Chord, %d" % (SHORT[sk], round(a * 100)), key(sk, "chord", "crush0", a)) for sk in ("saw3", "pad3", "brass3") for a in (0.35, 1.0)]) +
    measure_table(["crush0", "crush1", "crushR", "crushS20", "crushS40"]))

fold = (
    "<h2 id=\"fold\">3. Fold</h2>" + P(
    """Soft 100's Fold, the sine folder, on the distance from the centre, with one change: its radius is a share of the
    sound's own running size rather than of full scale. So Amount 0 is nothing, the first few per cent already bend the
    figure's edge in, and it does the same to a loud note and a quiet one. Past about 15 the edge folds back in, and once
    more for every further tenth or so; at 100 it folds three times. The folded figure fills the size the plain one had.""") +
    P("""<b>How the running size is measured:</b> a peak follower on the distance from the centre, at the base rate, on
    the bend's input - it jumps up to a new peak at once (the oversampler's 31 samples of latency are already in front of
    it, so it is never late) and falls back with a 150 ms release. That is slower than any note's cycle (a low E is 24 ms),
    so it reads the figure's reach rather than each instant's distance, and quicker than a note's decay. <b>On a decaying
    note</b>, the radius shrinks with the note, so the note keeps its folds and its colour all the way down instead of
    unfolding and going dull as it fades, as today's fixed-radius Fold does. In Each note every voice has its own
    follower; in Chord the sum has one.""") +
    P("""<b>Listen for:</b> the level rises %s to %s dB before matching on the triads (a folded figure keeps its reach and
    has more in it), and on the pad the grit is marked from 35 up even in Each note: the pad's own movement folds
    against itself. On the sum it is as harsh as today's (grit %s dB on the saw triad at 60).""" % (
        n(min(m(sk, "each", "fold", a) for sk in ("saw3", "brass3") for a in AM), 0),
        n(max(m(sk, "each", "fold", a) for sk in ("saw3", "brass3") for a in AM), 0), n(m("saw3", "chord", "fold", 0.6, "grit"), 0))) +
    grid("fold") +
    "<h3>On the sum (Chord)</h3>" +
    pair_clips([("%s, Chord, %d" % (SHORT[sk], round(a * 100)), key(sk, "chord", "fold", a)) for sk in ("saw3", "pad3", "brass3") for a in (0.35, 1.0)]) +
    measure_table(["fold"]))

twist = (
    "<h2 id=\"twist\">4. Twist: keep or cut</h2>" + P(
    """Today's Twist, the figure turned by its distance from the centre, on the same terms as Fold: relative to the
    running size, so at 100 the figure's edge is turned a whole turn against its centre (today's Twist 50 is about 25
    here). In Each note it behaves: the level holds and one saw note brightens smoothly (richness %s, %s, %s, %s dB).
    On the sum it is the grittiest type of all (%s dB on the saw triad at 100). It overlaps Fold, which also brightens;
    it does not have a bitcrusher's or an octave's clear job.""" % (
        tuple(n(m("saw1", "each", "twist", a, "rich"), 1) for a in AM) + (n(m("saw3", "chord", "twist", 1.0, "grit"), 0),))) +
    grid("twist") +
    "<h3>On the sum (Chord)</h3>" +
    pair_clips([("%s, Chord, %d" % (SHORT[sk], round(a * 100)), key(sk, "chord", "twist", a)) for sk in ("saw3", "pad3", "brass3") for a in (0.35, 1.0)]) +
    measure_table(["twist"]))

roundsec = (
    "<h2 id=\"round\">5. Tried and left out: Round</h2>" + P(
    """One new candidate, a radial saturation: a soft clip of the distance from the centre, relative to the running size
    and scaled so the figure keeps its reach - it rounds a line's ends and pulls a square towards a circle, gentler than
    Clip. It is clean in Each note, but what it does to the sound is mostly make a saw duller and louder (richness on one
    note %s dB at 100 against %s plain; level up to %s dB before matching), and on a figure that is already round it does
    nothing at all. That is not clearly good enough for your time, so it is not in the decisions. A row, if you want it:""" % (
        n(m("saw1", "each", "round", 1.0, "rich"), 1), n(plain("saw1")["rich"], 1), n(max(m(sk, "each", "round", 1.0) for sk in ("saw3", "brass3", "pad3")), 0))) +
    grid("round", sounds=["saw1", "saw3", "bass1"]))

mix = (
    "<h2 id=\"mix\">Mix</h2>" + P(
    """In the prototype the Mix is inside the bend - in each voice's oversampler in Each note, in the Plane's in Chord -
    so dry and wet line up to the sample. That matters for Each note's level match (<code>bend.h</code>, the generator's
    <code>eachMatch</code>): the match bends the hand's unbent sum the same way, Mix included, to learn what Chord would
    make of it, so a Mix inside the bend is matched as it plays with nothing added. A Mix after the sum would need the
    match to know about it.""") +
    P("""<b>Linear or equal power?</b> The wet and dry are the same note, bent: correlated, not two unrelated signals.
    Linear (dry times 1 - Mix, wet times Mix) adds them as amplitudes, so the middle sits between the two ends: Fold at
    35 on the saw triad is %s dB before matching, and at Mix 50 linear it is %s, between that and the dry. Equal power
    assumes they add as powers, and puts the middle %s to %s dB above linear on every type and sound tried (Fold's Mix 50
    is then %s, louder than Fold alone). The one exception is Twist, whose wet is the figure turned: half of it cancels
    the dry, and linear dips %s dB. Linear, then, with Twist (if kept) the one type that would want its own trim.""" % (
        n(m("saw3", "each", "fold", 0.35), 1), n(m("saw3", "each", "fold", 0.35, mix=0.5), 1),
        n(min(m(sk, md, v, 0.35, mix=0.5, law="pow") - m(sk, md, v, 0.35, mix=0.5) for sk in ("saw3", "brass3", "pad3", "bass1") for md in ("each", "chord") for v in POWER if not (sk == "bass1" and md == "each")), 1),
        n(max(m(sk, md, v, 0.35, mix=0.5, law="pow") - m(sk, md, v, 0.35, mix=0.5) for sk in ("saw3", "brass3", "pad3", "bass1") for md in ("each", "chord") for v in POWER if not (sk == "bass1" and md == "each")), 1),
        n(m("saw3", "each", "fold", 0.35, mix=0.5, law="pow"), 1), n(-m("saw3", "each", "twist", 0.35, mix=0.5), 1))) +
    pair_clips([("%s, Mix 50, %s" % (TYPE[v], "linear" if law == "lin" else "equal power"), key("saw3", "each", v, 0.35, 0.5, law))
                for v in ("octy0", "crush0", "fold") for law in ("lin", "pow")]) +
    "<h3>Every type at Amount 35, Mix 50 (linear)</h3>" +
    pair_clips([("%s, %s" % (SHORT[sk], R["variants"][v]), key(sk, "each", v, 0.35, 0.5)) for v in ("octy1", "octy0", "crush0", "crushR", "fold", "twist", "round") for sk in ("saw3", "brass3")]))

def names(where, lands): return ", ".join(esc(x) for x in by.get((where, lands), []))
corpus_custom = len(by.get(("corpus", "Custom"), []))
routed_only = sum(1 for r in crows if r["where"] == "corpus" and list(r["uses"]) == ["routed"])
custom = (
    "<h2 id=\"custom\">Custom (older sound)</h2>" + P(
    """It works. A hidden type whose arithmetic is today's <code>bendPoint</code>, over the fields a setup already stores
    (Mirror, Clip or Fold and its radius, Twist, Snap, Soft, and their routings), plays every older setup to the bit,
    because it is the same function on the same values. The prototype shows the shape of it: the copy of the core with a
    type switch in front of <code>bendPoint</code> plays the owner's code and today's Mirror Y to the bit when no new type
    is chosen (%d of %d checks identical).""" % (sum(1 for c in R["checks"] if c["identical"]), len(R["checks"]))) +
    P("""Where each setup would land - a hand's Plane exactly as one type, or Custom:""") +
    "<ul>" +
    "<li><b>The bank</b> (%d with the base): all Off but <i>%s</i>, which uses Clip at radius 20 and so lands in Custom. Clip is not one of the new types; the preset could stay on Custom or be re-voiced.</li>" % (census["n"]["bank"], names("bank", "Custom")) +
    "<li><b>Your code</b>: Custom (Twist 15 with Snap 6: two stages at once).</li>" +
    "<li><b>The old library</b> (%d setups): %d land in Custom, %d of them only because a routing moves Twist (which turns the bend on). %s land on Crush at an older Snap's step exactly (%s; %s). Mirror alone is on both axes or X there, never Y alone, so none lands on Octave.</li>"
    % (census["n"]["corpus"], corpus_custom, routed_only, len(by.get(("corpus", "Crush at Snap 4's step"), [])) + len(by.get(("corpus", "Crush at Snap 3's step"), [])),
       names("corpus", "Crush at Snap 4's step"), names("corpus", "Crush at Snap 3's step")) + "</ul>" +
    P("""For a single stage, landing exactly on a type needs the type to reach that exact value: Octave at 100 is today's
    Mirror Y to the bit (checked), but Crush's Amount curve only passes near Snap's steps, so the build should store
    the step itself for such a setup, or simply put them in Custom too. Fold and Twist are now relative to the running size,
    so no old Fold or Twist can land on them exactly: those go to Custom."""))

knob = (
    "<h2 id=\"knob\">The host's Twist knob</h2>" + P(
    """Twist is one of the plugin's eighteen host parameters (<code>kKnobs</code> in <code>PluginProcessor.h</code>, id
    <code>twist</code>, writing <code>planeTwist</code>). In the proposal it becomes the Plane's Amount. What an old
    project that automates Twist would do:""") +
    "<ul><li><b>A. Keep the id and index, rename it Plane amount (my choice).</b> The host keeps the automation by id. An old"
    " project whose Plane used Twist loads as Custom, and there the knob keeps writing the old Twist, so it plays as it did."
    " Anywhere else the knob moves the chosen type's Amount. The one loss: a project that automated Twist on a Plane otherwise"
    " off loads with the Plane Off, and its automation now does nothing (before, it twisted).</li>"
    "<li><b>B. A new Plane amount parameter at the end, Twist kept.</b> Old projects play exactly, but the host lists a"
    " nineteenth knob, and Twist means nothing outside Custom - a knob that usually does nothing.</li>"
    "<li><b>C. Same id, Amount everywhere.</b> Simplest, but an old project's Twist automation would sweep the Amount of"
    " whatever its Plane loads as, which changes the sound of every old project that used it.</li></ul>")

def ns(k): return "%d" % round(cost.get(k))
costsec = (
    "<h2 id=\"cost\">Cost</h2>" + P(
    """One voice's bend at 2x, nanoseconds a sample on this machine, the quickest of three runs: today's stages in
    <code>bend.h</code>'s oversampler, and each candidate in the same oversampler with its follower. Most of the cost is the
    oversampler's filters, which every type shares, so the candidates but Round sit inside today's range: Octave %s against
    Mirror %s, Crush %s against Snap %s and soft Snap %s, Fold %s against soft Fold %s, Twist %s against %s, and Round %s, a tenth over today's dearest.
    The governor's Each note cost (<code>kEachCost2</code>, 27, set at the dear end) need not move for Octave, Crush or
    Fold; the build should time its own types with <code>budget.py</code>'s Each note cases, as that number was.
    The prototype reads its settings through a function each sample and the follower adds a square root, so the
    build's own will be no dearer than these.""" % (
        ns("octy:type"), ns("today:mirrorY"), ns("crush:type"), ns("today:snap"), ns("today:snapSoft40"), ns("fold:type"),
        ns("today:foldSoft100"), ns("twist:type"), ns("today:twist"), ns("round:type"))))

chks = V["checks"]
method = (
    "<h2 id=\"measures\">The measures, and how this was made</h2>" + P(
    """Four light measures, the sound audit's, as the Plane and Space study copied them: <b>chord grit</b> (a held triad's
    energy off every note's harmonics), <b>Stair</b> (how stepped one note's wave is), <b>richness</b> (one note's
    harmonics against its fundamental) and the <b>level change</b> before matching. Each was checked on sounds with known
    answers and then broken on purpose; every check went red under its null (<code>validate.py</code>):""") +
    table(["Check", "Holds", "Red under"], [[esc(c["what"]), "yes" if c["holds"] else "<b>no</b>", esc(", ".join(c["red_under_null"]))] for c in chks]) +
    P("""Note the pad's own grit is %s dB: Tidal glass moves and shimmers by itself, so a mark on it means 3 dB over that,
    not over -20 alone.""" % n(plain("pad3")["grit"], 0)) +
    P("""<b>Made with:</b> <code>proto.h</code> (the types, the follower, the Mix), <code>build.py</code> (a copy of the core
    whose <code>bendPoint</code> runs the type asked for, so both modes and Each note's match hear it), <code>study.py</code>
    (%d renders measured, %d clips), <code>validate.py</code>, <code>bench.cpp</code> and this page's <code>page.py</code>.
    Nothing in the instrument changed. Round bass is Mono as shipped, so it has no Each note. Each type needs the Plane on
    in the core; the renders switch it on with Snap 5, which the type then replaces.""" % (len(M), len(CL))))

STYLE2 = """
  .grid { display: grid; gap: 6px; margin: 8px 0 14px; }
  .grid .row { display: grid; grid-template-columns: 110px repeat(5, minmax(0, 1fr)); gap: 6px; align-items: start; }
  .grid .head div { font-size: 0.78rem; color: var(--text-soft); text-align: center; }
  .grid .who { font-size: 0.82rem; color: var(--charcoal); padding-top: 4px; }
  .grid .who span { display: block; font-size: 0.72rem; }
  .fig { padding: 4px; } .fig .cap { min-height: 0; }
  .fig audio { height: 26px; }
  .flag { color: var(--rust); font-size: 0.68rem; font-weight: 700; text-transform: uppercase; margin-left: 3px; }
  details { margin: 8px 0; } summary { cursor: pointer; color: var(--slate); font-size: 0.9rem; }
  @media (max-width: 700px) { .grid .row { grid-template-columns: repeat(3, minmax(0, 1fr)); } .grid .row .who { grid-column: 1 / -1; }
    .grid .head { display: none; } }
"""

page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>A simpler Plane</title><style>%s%s</style></head><body><main>
<h1>A simpler Plane, by ear</h1>
<p class="soft">A listening study, 30 November. Nothing in the instrument has changed.</p>
%s%s
<nav><a href="#octave">Octave</a><a href="#crush">Crush</a><a href="#fold">Fold</a><a href="#twist">Twist</a><a href="#round">Round</a>
<a href="#mix">Mix</a><a href="#custom">Custom</a><a href="#knob">Twist knob</a><a href="#cost">Cost</a><a href="#measures">Measures</a></nav>
%s%s%s%s%s%s%s%s%s%s
</main></body></html>
""" % (STYLE, STYLE2, decide, intro, octave, crush, fold, twist, roundsec, mix, custom, knob, costsec, method)

open(os.path.join(HERE, "index.html"), "w").write(page)
print("index.html", len(page) // 1024, "KB")
