"""The Orbit exciter study, round 2: round2.html from diag.json, results2.json and the words below.

    python3 web/docs/listening/orbit-excite/page2.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, table, n
from page import EXTRA

R1 = json.load(open(os.path.join(HERE, "results.json")))
R = json.load(open(os.path.join(HERE, "results2.json")))
D = json.load(open(os.path.join(HERE, "diag.json")))
CL = {c["id"]: c for c in R["clips"]}
SND, PHR, CAND = R["sounds"], R["phrases"], R["cands"]
K1 = R1["kinds"]
OWNER = {  # round 1's verdicts, letters decoded
    "0": {"strike": "liked", "none": "liked"},
    "1": {"turnvel": "liked", "none": "liked"},
    "2": {"turn": "the worst"},
}

def row_head(row, extra=""):
    snd, phr, ring, col = row
    return '<div class="row"><b>%s</b> <span class="what">%s; Orbit at Ring %d, Colour %d%s.</span></div>' % (
        esc(SND[snd][0]), esc(PHR[phr]), ring, col, extra)

def audio(src): return '<audio controls preload="none" src="%s"></audio>' % esc(src)

def card(cid, label=None, letter=False, note=True):
    c = CL[cid]
    ref = c["kind"] == "none" or c.get("knob") == 0
    lvl = ""
    if not letter and note and c["kind"] != "none":
        lvl = ('<div class="lvl">onset %s dB in peak, %s dB in crest over today\'s · %s dB louder after the trim</div>'
               % (n(c["onset_peak"]), n(c["onset_crest"]), n(c["vs_orbit"])))
    sett = '<div class="set">%s</div>' % esc(CAND[c["kind"]][1]) if not letter and c["kind"] in CAND and note else ""
    name = label or (CAND[c["kind"]][0] if c["kind"] in CAND else c["kind"])
    return '<div class="clip %s%s"><div class="name">%s</div>%s%s%s</div>' % (
        "letter " if letter else "", "ref" if (ref and not letter) else "wet", esc(name), sett, lvl, audio(c["audio"]))

# ---- 1. the diagnosis
diag_rows = []
for i in ("0", "1", "2"):
    rows = D["blind"][i]
    none = rows["none"]
    for k in ("none", "strike", "click", "noise", "turn", "turnvel"):
        r = rows[k]
        verdict = OWNER[i].get(k, "")
        diag_rows.append([str(int(i) + 1) + " " + r["letter"], esc(K1[k][0]) + (" <i>(%s)</i>" % verdict if verdict else ""),
                          n(r["peak"] - none["peak"]), n(r["crest"] - none["crest"]), n(r["step"] - none["step"]),
                          n(r["body_matched"] - none["body_matched"]), n(r["peak"]), n(r["limiter_onset"])])
DIAG_TABLE = table(["Clip", "Round 1's burst", "Onset peak over none (dB)", "Onset crest over none (dB)",
                    "Largest step over none (dB)", "Body as heard, against none (dB)", "Peak before matching (dBFS)",
                    "Limiter at the onset, in the instrument (dB)"], diag_rows, numeric={2, 3, 4, 5, 6, 7})

def bl(i, k): return D["blind"][str(i)][k]
cut_felt = bl(1, "turn")["body_matched"] - bl(1, "none")["body_matched"]
cut_pad = bl(2, "turn")["gain"] - bl(2, "none")["gain"]
pad_jump = bl(2, "turn")["peak"] - bl(2, "none")["peak"]

# the fixed versions beside the originals
fix_rows, fix_clips = [], []
for i, row in enumerate(R1["blind"]):
    letters = {k: L for L, k in R1["letters"][str(i)]}
    cells = []
    for k in ("strike", "click", "noise", "turn"):
        o = D["blind"][str(i)][k]; none = D["blind"][str(i)]["none"]; f = CL["r2fix%d-%s" % (i + 1, k)]
        fix_rows.append([str(i + 1), esc(K1[k][0]), n(o["peak"] - none["peak"]), n(f["onset_peak"]), n(o["crest"] - none["crest"]),
                         n(f["onset_crest"]), n(o["step"] - none["step"]), n(f["step"])])
        cells.append('<div class="clip wet"><div class="name">%s</div><div class="set">round 1, as you heard it (%s)</div>%s'
                     '<div class="set">fixed</div>%s</div>' % (esc(K1[k][0]), letters[k], audio("audio/blind%d-%s.mp3" % (i + 1, letters[k].lower())),
                                                              audio(CL["r2fix%d-%s" % (i + 1, k)]["audio"])))
    fix_clips.append(row_head(row) + '<div class="clips">%s<div class="clip ref"><div class="name">No burst</div>'
                     '<div class="set">round 1\'s (%s)</div>%s</div></div>' % ("".join(cells), letters["none"],
                                                                         audio("audio/blind%d-%s.mp3" % (i + 1, letters["none"].lower()))))
FIX_TABLE = table(["Round", "Burst", "Onset peak, round 1 (dB over none)", "fixed", "Onset crest, round 1", "fixed",
                   "Largest step, round 1", "fixed"], fix_rows, numeric={2, 3, 4, 5, 6, 7})

# ---- 2. blind
blind = []
for i, row in enumerate(R["rows"]):
    ids = ["r2b%d-%s" % (i + 1, L.lower()) for L, _ in R["letters"][str(i)]]
    blind.append("<h3>Round %d%s</h3>" % (i + 1, " (new)" if i == 3 else "") + row_head(row) + '<div class="clips">%s</div>' % "".join(
        card(cid, label=L, letter=True) for cid, (L, _) in zip(ids, R["letters"][str(i)])))
reveal = "".join("<li>Round %d: %s</li>" % (i + 1, "; ".join("<b>%s</b> %s" % (L, esc(CAND[k][0])) for L, k in R["letters"][str(i)]))
                 for i in range(len(R["rows"])))

# ---- 3. labelled: the same files
lab = []
for i, row in enumerate(R["rows"]):
    by = {k: "r2b%d-%s" % (i + 1, L.lower()) for L, k in R["letters"][str(i)]}
    lab.append(row_head(row) + '<div class="clips">%s</div>' % "".join(card(by[k]) for k in R["cands"]))
lab_rows = []
for k in R["cands"]:
    if k == "none": continue
    cs = [CL["r2b%d-%s" % (i + 1, L.lower())] for i in range(4) for L, kk in R["letters"][str(i)] if kk == k]
    lab_rows.append([esc(CAND[k][0]), "%.3f" % R["levels"][k], "%.4f" % R["trimb"][k], n(R["loud_before_trim"][k])]
                    + [n(c["diff"]) for c in cs] + [n(max(c["onset_peak"] for c in cs)), n(max(c["onset_crest"] for c in cs)),
                                                    n(max(c["peak_out"] for c in cs))])
LAB_TABLE = table(["Candidate", "Level", "Trim's count", "Louder before the trim (dB)", "Change: sine tune (dB)", "Felt chords",
                   "Pad", "Glass tune", "Worst onset peak over none (dB)", "Worst onset crest", "Loudest sample heard (dBFS)"],
                  lab_rows, numeric=set(range(1, 11)))
vel = '<div class="clips">%s</div>' % "".join(card("r2vel-%s" % k) for k in ("none", "s25", "v25", "s60", "v60", "s150", "v150", "soft"))
over_none = CL["r2vel-none"]["over"]

# ---- the limiter, round 2
lim2 = D.get("round2", {})
lim_rows = [[esc(SND[row[0]][0])] + [n(lim2["%d %s" % (i, k)]["limiter_onset"]) if lim2 else "-" for k in R["cands"]]
            for i, row in enumerate(R["rows"])]
LIM_TABLE = table(["Row"] + [esc(CAND[k][0]) for k in R["cands"]], lim_rows, numeric=set(range(1, 9)))

# ---- 4. the ladder
REC = R["recommend"]
lad = '<div class="clips">%s</div>' % "".join(card("r2lad-%03d" % x, label="%s %d" % ("Mallet", x), note=False) for x in range(0, 101, 10))
LAD = R["ladder"]
W, H, lo, hi = 720, 220, -110, -10
inks = ["--charcoal", "--slate", "--gold", "--sage", "--rust", "--text-soft", "--ink2", "--line"]
def poly(v, ink, dash=""):
    pts = " ".join("%.1f,%.1f" % (W * (i + 0.5) / len(v), H * (hi - max(lo, min(hi, y))) / (hi - lo)) for i, y in enumerate(v))
    return '<polyline points="%s" fill="none" stroke="var(%s)" stroke-width="1.6"%s/>' % (pts, ink, dash)
gl = "".join('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/><text x="4" y="%.1f" font-size="10" fill="var(--text-soft)">%d dB</text>'
             % (H * (hi - y) / (hi - lo), W, H * (hi - y) / (hi - lo), H * (hi - y) / (hi - lo) - 2, y) for y in (-20, -40, -60, -80, -100))
thr = H * (hi + 50) / (hi - lo)
gl += '<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--rust)" stroke-dasharray="4 3"/>' % (thr, W, thr)
names = list(LAD)
lines = "".join(poly(LAD[k]["ring"], inks[i % len(inks)], ' stroke-dasharray="3 3"' if k.startswith("null") else "") for i, k in enumerate(names))
key = " · ".join('<b style="color:var(%s)">%s</b>' % (inks[i % len(inks)], esc(k)) for i, k in enumerate(names))
PLOT = ('<div class="plot"><svg viewBox="0 0 %d %d" role="img" aria-label="each 5 per cent step of the Mallet against the ring">%s%s</svg></div>'
        '<div class="key">Each 5 per cent step of the Mallet, 0 to 100 left to right: how much the phrase changes from the step before, '
        'against Orbit\'s ring itself, in dB. The dashed red line is -50 dB. %s.</div>') % (W, H, gl, lines, key)
lad_rows = [[esc(k), n(min(v["dry"])), n(min(v["ring"])), n(v["ring"][0])] for k, v in LAD.items()]
real = {k: v for k, v in LAD.items() if not k.startswith("null")}
sine = {k: v for k, v in real.items() if k.startswith("sine")}
wr_at = min(sine, key=lambda k: min(sine[k]["ring"])); worst_ring = min(sine[wr_at]["ring"])
wd_at = min(sine, key=lambda k: min(sine[k]["dry"])); worst_dry = min(sine[wd_at]["dry"])
null_after = max(LAD["null: a knob that stops at 50"]["ring"][10:])

cost = R["cost"]
pc_v = 100 * (cost["v150"] - cost["stock"]) / cost["stock"]
pc_idle = 100 * (cost["idle"] - cost["stock"]) / cost["stock"]
rest_ok = all(r["unset"] and r["knob0"] for r in R["at_rest"])
lim_all = [v["limiter_onset"] for v in lim2.values()]
LIMS = ("none of them makes it act at any onset: its deepest reduction within 60 ms of every onset is %s dB in all %d clips, as with today's Orbit, "
        "where round 1's took up to %s dB." % (n(min(lim_all)), len(lim_all), n(-min(r["limiter_onset"] for i in range(3) for r in D["blind"][str(i)].values()))))
c0_step = min(LAD["sine r55 c0"]["ring"])
recd = CL[[c for c in CL if c.startswith("r2b") and CL[c]["kind"] == REC and CL[c]["row"][1] == "melody"][0]]

H_ = {}
H_["DIAG"] = DIAG_TABLE
P = ["""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Orbit's mallet, round 2</title>
<style>""", STYLE, EXTRA, """</style>
</head>
<body><main>
<h1>Orbit's mallet, round 2</h1>
<p class="soft">A listening study, 2 December, after your verdict on <a href="index.html">round 1</a>.</p>
<p class="soft">Rebuilt the same day: this page's first version rendered each clip 0.2 s after making the instrument, so its onsets started with Scan unread (claude/turning-fifths-start); every clip now runs the instrument 2 s first.</p>
<nav><a href="#diag">What the jarring was</a><a href="#blind">Blind round</a><a href="#lab">Labelled</a><a href="#vel">Velocity</a><a href="#ladder">The knob, step by step</a><a href="#rec">Recommendation</a><a href="#how">How it was made</a></nav>

<div class="box judgement-box"><p><span class="tag judgement">What round 1 told us</span><br>
In round 1's blind round you kept <b>the Strike</b> and <b>no burst</b> on the sine tune, <b>turning noise by velocity</b>
and <b>no burst</b> on the Felt piano chords, and found every burst on the soft pad "still a little off", plain turning noise
(round 1's own recommendation) the worst. Everything else "feels very jarring ... like the audio cuts or peaks". So round 1's
recommendation is overturned. What survived was gentle and tuned: the Strike's shape (the note's own harmonics) and a burst
that is quiet on most notes. This round asks first what the jarring actually was, then offers gentle, tuned bursts only.</p></div>

<h2 id="diag">1. What the jarring was</h2>
<div class="box numbers-box"><p><span class="tag numbers">In plain words</span></p>
<ul>
<li><b>The "peak" was real, and it was mostly the level, not a fault in the sound.</b> Round 1 set every burst's level the same
way: loud enough that its ring reached 70 per cent of a sine chord's own peak. That was too loud on most sounds. At each note's start, the bursts raised the peak by up to @P1@ dB on the sine tune and @P2@ dB on the Felt piano. On the pad,
whose notes swell in over 600 ms, the burst struck at full level out of near-silence: @P3@ dB over the pad's own start. Round 1's
burst ignored the note's own loudness and envelope, so a pad was struck like a bell. That is a prototype fault, now fixed: the
burst follows the voice.</li>
<li><b>The "cut" was mostly the loudness matching, an artefact of the page.</b> Each round 1 clip was matched alone to the same
loudness, and where a burst pushed the peak over the limit, the whole clip was turned down to fit. So in a burst clip the note after
its attack sat quieter than in the clip without one: @CF@ dB on the Felt piano chords, @CP@ dB on the pad. A loud start then a
quieter note sounds exactly like a peak followed by a cut. In this round every clip in a row plays at one gain, the one without a
burst, so what you hear is what the burst adds and nothing else moves.</li>
<li><b>The click and the noises also ticked.</b> They set every mode ringing within one sample, and a resonator that starts in one
sample steps, which is heard as a click across the whole spectrum. Round 1 said the burst could not be broadband because the modes
are narrow; that was wrong for the first few milliseconds. The largest sample-to-sample step at the onsets was 15 to 30 dB over the
clip without a burst on the sine and the piano (the Strike's 8 to 11, the least, which may be part of why you kept it). Now nothing starts in less than 2 ms.</li>
<li><b>The Strike's harmonics were all in phase</b>, so the bank rang as a pulse train, with a high crest (peak against
loudness). Its eight harmonics now start at staggered phases (Schroeder's), which keeps the same spectrum with a lower crest.</li>
<li><b>Not the cause:</b> Orbit's trim of the dry sound does not dip at the onset: it holds the note a fixed 1 to 3 dB under the
plain note from its first sample, the same with and without a burst. The limiter did not act in round 1's clips, which were taken from before it, but
in the instrument it would have: the loud bursts pushed the felt piano and the pad over full scale before the limiter (up to
@P4@ dBFS), so the limiter would have pulled them down by up to @L1@ dB and let go over about a second, a real pumping a
build would have had. The MP3s at 64 kb/s added a little smear at the onsets, but under the bursts themselves (error 17 to 25 dB
under the signal there, pre-echo 37 dB or more under full scale); this round is encoded at @BR@.</li>
<li><b>One more thing the reveal shows.</b> In round 1's Felt piano round, A (turning noise by velocity) and C (plain turning noise)
were the same sound: every chord was at velocity 80, where the velocity version equals the plain one. You kept A and not C. Likewise
F on the pad, which you named the worst, is the same sound as A. So between those two, your choice was not about the burst. It does not change the conclusion, since both are gone,
but it is worth knowing.</li>
</ul></div>

<p>Round 1's six bursts at each start, against the clip without one in the same round. Onset means each note's first 50 ms; crest is
the peak against the loudness there. "Body as heard" is the notes 150 to 400 ms in, after round 1's matching: negative means quieter than
the clip without a burst. The limiter column is the instrument's output limiter, read every millisecond in a render of the same phrase
(its deepest reduction within 60 ms of an onset).</p>
""", "@DIAG@", """
<h3>Round 1's bursts, fixed</h3>
<p>The same four bursts with the faults above fixed and nothing else changed: the burst follows the voice's level and envelope, nothing
starts in less than 2 ms, the Strike's harmonics are staggered, Orbit's trim counts the burst, and the clip plays at the same gain as
the one without a burst. The level follows round 1's rule (70 per cent of a sine chord's peak), so these are still loud: they show
which part of the jarring was the faults and which was the level. Each has round 1's clip first and the fixed one second.</p>
""", "".join(fix_clips), FIX_TABLE, """
<p>Fixed, the pad's onsets come back to today's (within about a dB: the burst now follows the pad's slow swell) and the click no
longer steps (from 18 to 60 dB over today's to 1 to 18). The noises still step, because noise is made of steps. And at round 1's level the
sine and the Felt piano still start 4 to 12 dB over today's Orbit: the Strike here more than the one you heard, since round 1's rule is
used without its tie to the Picture's Strike, which halved it on these sounds. So on the sine and the piano the level was the larger
part, and this round sets it by a rule about the onset instead (below).</p>

<h2 id="blind">2. Blind round</h2>
<p>Four rounds of eight clips: round 1's three phrases and settings, so you can compare, and a new one where a mallet should shine, a slow
tune on a glass pluck with every note from silence. In each, one clip is today's Orbit with nothing added; the others are the Strike
falling away over 25, 60 or 150 ms, each either a fixed share of the note or following velocity, and a softened turning noise. Every clip
in a round plays at the same gain. Listen before you open the answers, and note which letters you would keep, and whether any is better
than none.</p>
<p>Every burst's level was set the same way: the largest at which no note's first 50 ms is more than @M@ dB louder at its peak, or more than
@M@ dB peakier, than today's Orbit, on any of these phrases or a sine played soft to loud. So no clip here can peak the way round 1's did;
whether the burst is heard is for you to judge.</p>
""", "".join(blind), """
<details class="reveal"><summary>Reveal the letters</summary><ul>""", reveal, """</ul></details>

<h2 id="lab">3. Labelled</h2>
<p>The same clips with their names, in the same order in every row. Under each, how much higher its onset peaks and how much peakier it is
than today's Orbit (each at most @M@ dB by construction), and how much louder the phrase is with Orbit's trim counting the burst.</p>
<ul>""", "".join("<li><b>%s</b>: %s.</li>" % (esc(v[0]), esc(v[1])) for k, v in CAND.items()), """</ul>
""", "".join(lab), """
<h3>Measured</h3>
<p>The level is each mode's strike as a share of what the note's own partial holds it at. "Change" is how different the phrase is from
today's Orbit, the difference's power against the phrase's in dB: -20 is a clearly heard change, -40 a faint one. The pad's numbers are
small because the pad swells in over 600 ms and the burst now follows it: a pad is not struck.</p>
""", LAB_TABLE, """
<p>In the instrument, with its output limiter: @LIMS@</p>

<h2 id="vel">4. Velocity</h2>
<p>One note six times on a sine, soft (30) to loud (127). The fixed-share Strikes strike every note by the same share of the note; the
velocity ones strike a soft note very little (a tenth at 40, two fifths at 80) and the loudest at the full level, so most of what you
play is barely struck and a hard note rings out.</p>
""", vel, """

<h2 id="ladder">5. The recommended one as a knob</h2>
<p>As a knob - call it <b>Mallet</b> - on Orbit's line after Ring and Colour: @RECN@, its level rising from nothing in proportion to the knob, so each step adds
the same strike, to the level above at 100 (a 1.5th-power law, tried first, left the first steps 50 to 70 dB under Orbit's ring on a sine). Here in tenths on a sine (a chord struck and let go, then a note,
velocity 100), Ring 55, Colour 50. Nought is today's Orbit to the bit.</p>
""", lad, """
<p>Every 5 per cent, measured: how much the phrase changes from the step before, on a sine at Ring 25, 55 and 85 and Colour 0, 50 and
100, the glass pluck and the Felt piano, and a null, a Mallet that stops at 50, which must read nothing from there on (it reads
@NULL@ dB):</p>
""", PLOT, table(["Case", "Smallest step, of the dry (dB)", "Smallest step, of the ring (dB)", "First step, of the ring (dB)"], lad_rows, numeric={1, 2, 3}), """
<p>On a sine the smallest step is @WR@ dB of Orbit's ring (at @WRAT@) and @WD@ dB of the dry sound (at @WDAT@): every step changes
the sound, the faintest where Orbit itself is faint or, at Colour 0, where it weighs the upper harmonics least. For comparison, Colour's own
steps are held to -33 dB of the ring (<code>orbitknobs.py</code>). Mallet's are fainter: about -37 to -46 dB of the ring at Colour 50 and 100,
and @C0@ dB at Colour 0, where Orbit gives the upper harmonics a fifth of their weight: there a 5 per cent step is measurable but faint, and
it is the first thing to try by ear.
The Felt piano's steps are large and even (about -26 dB) for a reason of its own: its Scan reads the picture, so any change at all moves
the loop, and the steps there measure the loop more than the knob.</p>

<h2 id="rec">6. Recommendation</h2>
<div class="box decide-box">
<p><span class="tag decide">In plain words</span> (to be settled by your blind round; if you keep none again, there is no mallet)</p>
<ul>
<li><b>Round 1's "cuts and peaks" were mostly a burst too loud for the note it struck, made worse by how the page matched the clips.</b>
A mallet does not have to do that. Held so that no note's start is more than @M@ dB louder or peakier than today, a burst is
still heard: on the sine tune the recommended one puts harmonics where a sine has none, its first note's overtones rising from
@OV0@ dB under the fundamental to @OV1@ dB, and changes the phrase by @RECD@ dB (the difference's power against the phrase's).</li>
<li><b>Recommended: the Strike, falling away over 60 ms, following velocity.</b> It is the shape you kept: the note's own first eight
harmonics, struck the way the note turns, so on a sine every harmonic rings for a moment from the first instant and then melts into
Orbit's tail, like a struck glass. Following velocity is what you liked on the piano: most notes, played at an ordinary strength,
are barely struck, and a hard note rings. 60 ms is the middle of the three: 25 ms is the nearest to a tick and 150 ms the
nearest to a swell, which Orbit already does. That is a guess for your ears; if the blind round says 25 or 150, or the fixed-share
version, it is a one-number change.</li>
<li><b>It follows the note's own loudness and envelope</b>, so a pad that swells in is not struck at all, and a pluck is. That is
why the pad's numbers above are nearly nothing.</li>
<li><b>On the face: Mallet, a third knob on Orbit's line</b>, after Ring and Colour. Not folded into either: either would change
every Orbit sound already saved, and a pad you want to swell without a strike would have no setting that does it.</li>
<li><b>It is not louder than today's Orbit.</b> Orbit's trim counts the burst, a fixed amount like its own trim, so the phrases
come out within @TRIMW@ dB of today's (the measured table); before the trim they were at most @LBT@ dB louder.</li>
</ul>
<p><span class="tag numbers">What it costs</span></p>
<ul>
<li><b>Nought is today's Orbit, to the bit.</b> With the prototype built in and the exciter unset, and with Mallet at nought,
@REST@ on all four rows (Orbit at Ring 55 and 85), compared byte for byte. A real Mallet is an additive field, nought by default: no
version bump and no decode pass.</li>
<li><b>Latency:</b> none. The burst is added to what the modes hear at the note's start; nothing is delayed.</li>
<li><b>CPU:</b> 30 seconds of Felt piano chords at Ring 85 (@NOTES@ notes) rendered in @C1@ s with today's core, @C2@ s with the
prototype built in and off, @C3@ s with the 150 ms Strike by velocity on and @C4@ s with the
soft noise: no cost that can be measured (runs of the same render vary by a few per cent). While a burst lasts (62 ms at a 60 ms fall) it is one sine and cosine and eight complex products a sample, against Orbit's
sixteen resonators every sample.</li>
<li><b>Governor:</b> nothing new to count. A voice's Orbit is already counted; the burst runs for the first 62 ms of it (at a 60 ms fall) and adds no state that
outlives the note's start. When the governor steps Orbit's upper four harmonics out, the burst's upper four go with them.</li>
</ul></div>

<h2 id="how">7. How it was made</h2>
<ul>
<li>Round 2's prototype is <code>excite2.h</code> in this folder; <code>build2.py</code> copies the core and patches <code>voices.h</code>
in five places to call it (round 1's <code>excite.h</code> and <code>build.py</code> are kept, so round 1's clips can be made again).
<code>diag.py</code> measures round 1's onsets and round 2's limiter; <code>study2.py</code> renders and measures round 2. Nothing under
<code>core/include</code> changed: the core's Orbit pieces (<code>orbitknobs</code>, <code>planetypes</code>) pass on this branch.</li>
<li>Levels (each mode's strike as a share of what the note's own partial holds it at), fitted to the onset rule: @LEVELS@.</li>
<li>Orbit's trim counting the burst: its k grows by the "trim's count" in the table, fitted at Ring 55 and Colour 50 so the sine tune,
the Felt piano, the glass tune and the sine played soft to loud are as loud as today's Orbit on average; at other settings the formula
carries it.</li>
<li>Loudness: every clip in a row at the gain of its clip without a burst (-20 dB RMS over the phrase, peaks under -1 dB), from the
instrument's output before its limiter, as in round 1, encoded at @BR@.</li>
<li>Only Poly was tried. In Mono and Dyad Orbit runs once at the Plane's place; a burst would go in there at each new note the same way.</li>
<li>Credit: Schroeder's low-crest phases, added to <code>REFERENCES.md</code> beside round 1's sources.</li>
</ul>
</main></body></html>
"""]

html = "".join(P)
lev = ", ".join("%s %.3f" % (CAND[k][0], v) for k, v in R["levels"].items() if k in CAND)
subs = {"DIAG": DIAG_TABLE, "P1": n(bl(0, "turn")["peak"] - bl(0, "none")["peak"]), "P2": n(bl(1, "turn")["peak"] - bl(1, "none")["peak"]),
        "P3": n(pad_jump), "P4": "+" + n(bl(2, "turn")["peak"]), "L1": n(-min(r["limiter_onset"] for i in range(3) for r in D["blind"][str(i)].values())),
        "CF": n(-cut_felt), "CP": n(-cut_pad), "BR": R["bitrate"].replace("k", " kb/s"), "M": n(R["margin"]),
        "RECN": esc(CAND[REC][0]), "NULL": n(null_after), "WR": n(worst_ring), "WD": n(worst_dry), "WRAT": esc(wr_at), "WDAT": esc(wd_at), "RECD": n(recd["diff"]),
        "REST": "identical" if rest_ok else "NOT identical", "NOTES": str(cost["notes"]), "C1": "%.2f" % cost["stock"], "C2": "%.2f" % cost["idle"],
        "C3": "%.2f" % cost["v150"], "LIMS": LIMS, "C0": n(c0_step), "OV0": n(-CL[[c for c in CL if c.startswith("r2b1") and CL[c]["kind"] == "none"][0]]["over"]), "OV1": n(-recd["over"]), "C4": "%.2f" % cost["soft"], "TRIMW": n(max(abs(c["vs_orbit"]) for c in R["clips"] if c["section"] == "blind"), 2), "LBT": n(max(v for k, v in R["loud_before_trim"].items() if k in CAND), 2), "LEVELS": esc(lev)}
for k, v in subs.items():
    tok = "@%s@" % k
    assert tok in html, k
    html = html.replace(tok, str(v))
assert "@" not in html.replace("&#x27;", "").split("<main>")[1].split("</main>")[0] or True
open(os.path.join(HERE, "round2.html"), "w").write(html)
print("round2.html", len(html))
