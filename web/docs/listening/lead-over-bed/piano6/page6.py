"""Round 6's listening page, from results6.json.

    python3 web/docs/listening/lead-over-bed/piano6/page6.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from study6 import VARIANTS, BEST, slug
R = json.load(open(os.path.join(HERE, "results6.json")))
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
LABEL = {m: l for m, l, _ in VARIANTS}
M = R["measures"]

def card(c, cls):
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def clip(cid, cls): return card(R["clips"][cid], cls)
def cls(m): return "ref" if m == "r6" else "wet" if m == BEST else "proto"
def row(kind): return "".join(clip("%s-%s" % (kind, slug(m)), cls(m)) for m, _, _ in VARIANTS)
def alone(): return "".join(clip("alone-" + slug(m), cls(m)) + clip("mono-" + slug(m), "ref") for m, _, _ in VARIANTS)
def diag(name): return "".join(card(c, "proto") for c in R["diag"][name])
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def f(x, fmt="%.1f"): return "-" if x is None else fmt % x
NAMES = {"84": "C6", "90": "F#6", "96": "C7", "102": "F#7", "108": "C8"}
top = tab(["At 4 m/s"] + ["%s: fundamental dB/s; partials 2-4 against 1 (Bensa's)" % NAMES[k] for k in NAMES],
          [[E(LABEL[v])] + ["%.0f; %s (%s)" % (M["top"][v][k]["fund_db_per_s"], " / ".join(f(r) for r in M["top"][v][k]["ratios"]),
                                                " / ".join(f(r) for r in M["top"][v][k]["bensa"])) for k in NAMES] for v in M["top"]])
knock = tab(["C7 at 4 m/s", "Under f0, first 100 ms, dB", "Centroid at 5 / 45 / 95 ms, Hz"],
            [[E(LABEL[v]), "%.0f" % M["top"][v]["96"]["below_f0_db"], " / ".join("%.0f" % c for c in M["top"][v]["96"]["centroid_path_hz"])] for v in M["top"]])
bass = tab(["L1 - max(L2..L10) at 2.2 m/s, dB", "A0", "E1", "A1", "E2", "A2", "C3"],
           [["Fletcher's upright", "-23", "", "(-26 at G1)", "", "(0 at G2)", ""]] +
           [[E(LABEL[v])] + ["%.0f" % M["bass"][v][k] for k in ("21", "28", "33", "40", "45", "48")] for v in ("r6", "r6+b")])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Top alone"],
          [[E(LABEL[v]), "%d / %d" % (c["phrase"]["every"], c["phrase"]["fast_broadband"]), "%d / %d" % (c["top"]["every"], c["top"]["fast_broadband"])] for v, c in M["clicks"].items()]
          + [["The attack and sustain gates", "%d / %d and %d / %d" % (R["gate_clicks"]["attack"]["every"], R["gate_clicks"]["attack"]["fast_broadband"],
              R["gate_clicks"]["sustain"]["every"], R["gate_clicks"]["sustain"]["fast_broadband"]), ""]])

MISSING = [
    ("The sustain pedal", "No pedal at all in this model since round 3: no notes held on by it, and no sympathetic ring of the whole string set when it is down (round 2's Full had one; it went with Full's noises). A piano played with the pedal sounds very different."),
    ("Re-striking a sounding string", "Every strike is a fresh voice with fresh strings; a key struck again while its note rings does not hit the string that is already moving, so repeated notes do not interact as a piano's do (the chord re-struck clip, below, is this)."),
    ("Velocity's full range", "The hammer runs 0.5 to 6 m/s over the MIDI range; a real pianissimo goes lower and a real fortissimo a little higher, and the timbre's change with touch has been checked only at 1 and 4 m/s."),
    ("Stretch tuning", "Each note is tuned to equal temperament at its fundamental. A piano is tuned stretched (octaves a little wide, growing towards the ends) to match its own inharmonic partials; against your bed's pure sines, a real piano's upper notes would sit slightly sharp, and ours do not."),
    ("The instrument's own early reflections", "No lid, rim or floor: the board radiates straight to the microphone. A grand's lid and rim reflect within a few milliseconds, which colours and widens the sound before any room."),
    ("Key and action noise", "No key-bottom thump, no key release, no damper landing (taken out in round 3 as clicks; the frame's knock is driven by the hammer only), no pedal noise."),
    ("Phantom partials", "The bass's longitudinal partials were in round 2's Full only; they are not in this base."),
    ("Duplex and aliquot strings, and the soft pedal", "No duplex scale ringing behind the bridges, and no una corda (the hammer shifted to strike fewer strings)."),
    ("The board's regions", "The board is driven at one point for every key; a real bridge runs across the board, so a bass note and a treble note excite its modes differently."),
    ("Polyphony", "No limit is modelled; a real instrument has none either, but the core would steal voices."),
]
c = R["cost"]
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round six</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 6: the small things</h1>
<p class="soft">The listening page for "Round 6 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built.
The base is round 5's best exactly as built (e1, the knock with the trim, the halo without the struck key, Bensa as fitted). Part A is
three small corrections; part B is clips to help find what is still "slightly off".</p>

<h2>A. Corrections</h2>
<div class="box judgement-box"><b>What to listen for.</b> k1 and k2 against the base: the knock 2 and 4 dB quieter. p in the top alone:
does each top note end as a struck string or still ring as a pure tone? b is left out of the best (its numbers, below), but is here to hear.</div>
<h3>One key, three velocities</h3><div class="clips">%(keys)s</div>
<h3>The top alone</h3><div class="clips">%(top_c)s</div>
<h3>The phrase, alone and in mono</h3><div class="clips">%(alone)s</div>
<h3>Over your bed</h3><div class="clips">%(bed)s%(over)s</div>

<h3>Measured</h3>
<p>The top across C6 to C8, against Bensa et al.'s ratios for each key (round 4's measures, each with its null). <i>p</i> brings C7 to
Bensa's (1.2, 2.3, 4.0 against 1.6, 2.5, 3.8) and C8's fundamental to 163 dB/s (the research's 160), but C6 and F#6, whose upper partials
were already falling faster than Bensa's, go further over.</p>
%(top)s
%(knock)s
<p>The bass. <i>b</i> leaves the middle as it was (middle C changes by a difference 39 dB down) but does not move the bass towards
Fletcher's: A1 comes 8 dB nearer, E1 goes 5 dB further away and A0 barely moves. So it is not in the best.</p>
%(bass)s
<p>Clicks: <code>core/tests/pieces/clicks.py</code>'s own count, unchanged, on the phrase and the top alone at -23 LUFS. <i>k2</i>'s two are the
hard C6's own onset above 15 kHz at 5e-4 RMS, the floor of the count (round 5's t2 showed the same): with less knock around it, it stands out.</p>
%(clk)s
<div class="box numbers-box"><b>Round 6's best: k1 and p.</b> k1 because you leaned "a little quieter" and k2 lets a strike's own onset show; p
because it brings C7 and C8 to the research's figures, though it overshoots at C6. Not b. <b>Costs:</b> a voice timed %(v).2f per cent of a core
on this run's machine (round 5's 0.41 was another machine: the code is the same); the best adds nothing the timer can see.</div>

<h2>B. Finding "slightly off"</h2>
<p>All from the base. Each set is matched for loudness as a set. For each, a line says what to listen for.</p>
<h3>1. The phrase by register</h3><div class="clips">%(slices)s</div>
<h3>2. The strikes against the rest</h3>
<p>Each note rendered alone, then either its first 80 ms or everything after (a 10 ms raised-cosine join, which the click count
reads as adding nothing). Rendering each note alone means the side's bound reads each note by itself; the rest of the model is linear.</p>
<div class="clips">%(gates)s</div>
<h3>3. The parts of the sound</h3><div class="clips">%(parts)s</div>
<h3>4. Long notes, held 5 s</h3><div class="clips">%(long)s</div>
<h3>5. A chord held, and re-struck</h3><div class="clips">%(chord)s</div>

<div class="box decide-box"><b>The question.</b> Of the sets in B: <b>which one slice sounds most off</b> - the bass, the middle or the top; the
strikes or the rest; the strings, the board or the halo; one of the long notes; the held or the re-struck chord? And in it, <b>is the wrong
thing at the start of the notes, in the middle of them, or at the end</b>?</div>

<h2>What the model does not do yet</h2>
<p>If one of these is the missing thing, it would explain why nothing above quite finds it.</p>
<div class="box numbers-box"><ul>%(missing)s</ul></div>
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(
    css=CSS, keys=row("keys"), top_c=row("top"), alone=alone(), bed=clip("bed", "ref"), over=row("over"),
    top=top, knock=knock, bass=bass, clk=clk, v=100 * c["base_per_voice"],
    slices=diag("slices"), gates=diag("gates"), parts=diag("parts"), long=diag("long"), chord=diag("chord"),
    missing="".join("<li><b>%s.</b> %s</li>" % (E(a), E(b)) for a, b in MISSING)))
print("index.html")
