# Scan String

A design for the build, 3 Dec. Not built: the owner chose "design, then build", and this
waits on the owner's word. It takes up the loop study's third prototype
(`claude/loop-study`, `web/docs/listening/loop-study/`, its `proto.h`'s "Scan String" and
`stringed()`), which the owner liked at full on Crossed hands and found, with the rest of the
String set, "cool". The listening page is `web/docs/listening/scan-string/` (`index.html`), and
every number here comes from its rig (`study.py`, `tools/`), through a patched copy of the
core with the instrument running two seconds before the first note.

**Revised after a second listening round, 3 Dec** (`round2.html`, `round2/`). The owner heard
round 1's law as a tremolo in the middle of its travel. Round 2 measured it, found its cause, and
tried two laws that stay calm while a chord is held. *Round 2: the tremolo, and the law to build*,
below, is the current design wherever it differs; the round-1 text is kept as it was, as the
history, with a pointer where round 2 replaces it.

**Revised again after a third, 4 Dec** (`round3.html`, `round3/`). The owner heard (a) and (b) as too
still once a chord is held, and round 1's motion as too quick and regular. Round 3 measured how much the
tone moves, how slowly and how regularly, and tried four laws that keep moving slowly without a pulse.
*Round 3: moving while held, slowly and without a pulse* is the current design wherever it differs from
round 2, and recommends (f) Drift, and says plainly that two knobs would serve better than one.

**Built, 4 Dec** (`core/include/scope/scanstring.h`; round 4, `round4.html`, plays it). The owner chose (f),
Drift, after round 3. *Built: two knobs*, below, is the design as built that day wherever it differs from
the rounds before it.

**One knob, 7 Dec** (the owner's, from round 4). Pace went from the face; String is the one control, with
the pull fixed where Pace 44 stood. *One knob*, next, is the design as it now is wherever it differs from
*Built: two knobs*, which is kept as the history.

## One knob (7 Dec)

**String**, 0 to 100, nought to start, alone on its row in *What Scan reads* behind the Picture's
*Advanced*. Pace is gone from the face, the setup and the core.

**Why.** Round 4 played the built two knobs, and its numbers (`round4/pace4.txt`, `round4.html`) showed
Pace's fast end making String's top stiller and more regular than today: one knob working against the
other, so that turning String up with Pace high could take the drift away rather than add it. That is
against the house rule that a control must change the sound at every step of its travel, and against
Orbit's lesson of 1 Dec, that an effect whose controls can cancel each other gets fewer, combined ones.
Round 4 had already named the one-knob law: String with Pace at 44, its default, where String 100 is
round 3's (f) at full, the drift the owner chose. So the law is that, and nothing else moved.

**The law.** `ScanStringLaw::pull` is the pull where the first leg ends, 0.4985 Hz: 0.25 Hz times 4.8 to the
0.44, written out to seventeen digits as the knob computed it, so the core plays String exactly as it
did at Pace 44 (a render of Crossed hands at String 100 is byte for byte the two-knob core's at Pace 44).
The wander follows from the pull as it did, about an octave either way (1.002). Everything else of
String is as built: nought is today to the bit, every step changes the sound, no tremolo over today's,
the wander, the string held in the dark, each hand's own, a string a voice in Paint.

**`scanPace` is dropped, not kept as a hidden field.** Scan String reached `testing` and never `main`, so,
as Orbit's six controls were when they became two knobs, nothing the owner sent anyone stores Pace, and
there is nothing to migrate. The core no longer reads `scanPace` or `bScanPace`: a code that names them
loads at the law's pace, and the page's snapshot does not write them, so they do not come back out. Nothing
on testing depended on them: no preset names Scan String, the host's parameters never had Pace, and the
setup recording's map of fields born after version 17 (`core_tests.py`'s `BORN_AFTER_17`) loses the two.
The restore recordings were rewritten, since every restored panel held Pace's range. *The cost:* a sound
saved on the testing page between 4 and 7 Dec with Pace away from 44 now plays at 44, which is a
different drift; and round 4's tools that set Pace (`round4/build4.py`, `openloop4.cpp`, `pace4.py`,
`travel4.py`) build against the core at `14e0023`, not today's. Keeping it as a hidden field would have
kept those sounds, at the price of a value no control can reach and every reader of the setup asking
what it is for.

**The face.** The knob row in *What Scan reads* is String alone. The two knobs stood side by side on one
line, so String alone is the same height and nothing under it moved: every element of the face was
measured old against new at `fittest.py`'s six windows, one hand and split, Advanced shut and open, and
none moved by half a pixel. String is faint while the hand's Scan is at nought, as it was.

**The checks.** `core/tests/pieces/scanstring.py` keeps every check that was not Pace's. Pace's open-loop
steps and its ends' regularity went; in their place, the law's pull is Pace 44's and a code naming
`scanPace` plays as one that does not (null: the two-knob core plays it differently, and String 95 is not
100). The tremolo check at Pace 100 went with Pace, and it was the only thing that saw the calm above 1.5
Hz, so the calm has a check of its own now: at String 10 and 20, where every mode is faster than 1.5 Hz, a
turned reading is not overshot (null: without the calm, by 1 to 3 per cent). `web/tests/scanstringtest.py`
checks that no Pace is on the page, in the setup, the table of fields, the morph or anything the
instrument hears, each seen red on testing's page.

## Built: two knobs

**String**, 0 to 100, nought to start, and **Pace**, 0 to 100, 44 to start, both in *What Scan reads*
behind the Picture's *Advanced*. That group now shows with one hand too; it hid without a split until
today. Each knob is each hand's own under the Picture's link (`scanString`, `scanPace`, B twins
`bScanString`, `bScanPace`; additive, no version bump). Neither is a modulation destination nor a host
parameter, no preset uses either, and the morph walks both.

- **String's path has two legs**, each round 3's (f) frame: each mode damped at a fraction of its own
  critical, any mode faster than 1.5 Hz held at critical, the harmonics' rates spread three quarters of
  an octave along the golden ratio's sequence (the hands' differently), and the whole rate wandering with
  the picture's brightness. On the **first leg** the pull slows from 60 Hz to Pace's rate while the
  damping loosens from critical to 0.6 of it: a firm, slowing lag. On the **second** the neighbours'
  springs stiffen from nothing to the 4th harmonic's cutoff and the damping loosens on to a tenth.
- **Placed by round 2's method, each leg within its own share.** Placed evenly over the whole path, the
  slowing takes about two thirds of the knob, and closed loop the motion then rose over today's only
  from about 60. So the first leg is given String's first half and each leg's twentieths are spaced evenly
  within it (`round4/arc4.py`). Half is as short as the first leg goes with every open-loop step within 8
  dB of the smallest (5.7 to 7.5 dB here). At 45%, with the first leg loosening further, the spread was
  9 to 11 dB. *The cost*: the motion grows over String's top half, against (f)'s top quarter, but not from
  its first fifth as *Two knobs* hoped. The 8 dB bound is what holds it there.
- **Pace** is the pull's rate where the first leg ends, 0.25 to 1.2 Hz on a log scale, and with it how
  far the rate wanders: an octave and a half either way at 0.25 Hz, an octave at 0.5, a third of one at
  1.2 (one plus half the octaves under 0.5 Hz). Without the wander the slow end is still the less
  regular of the two, since the slow rate itself does most of it.
- **Pace's default is 44**, 0.50 Hz with an octave of wander, which is (f) at full exactly. Of Pace 29 to
  59, six realisations each, 44 and 49 tied as the nearest to round 3's (f) at 100 (`round4/pace4.py`).
  **The one-knob law is String with Pace fixed at 44.**
- **Paint**: a string for each painted voice lives in its brush's slot (made with the painter),
  rather than in `Voice` as *The engine* proposed. The slot is the voice's own reading's home already,
  and it forgets the string as it takes a new voice. Mono's and Dyad's line has one string of its own.
- **Cost**: 4.3 to 5 µs a string a frame with its coefficients remade, measured
  (`scanstring_cpp cost`), twice *Cost*'s estimate. Sixteen painted voices are under 0.5% of a core.
  The governor does not count it.
- **Check 2's nulls and the Pace check** are as amended by round 3, with one change found on the way.
  A Pace whose rate does not wander was meant as the null for "the slow end is less regular". It still
  read the slow end less regular, so the null is a Pace that does nothing.

## What it is

Scan reads 256 points of light round its circle sixty times a second, and the voice's wave is
made from that reading. Scan String puts a string between the two: the reading pulls a ring of
masses on springs, each joined to its neighbours, and the wave is made from the ring, not
from the reading. It is scanned synthesis (Verplank, Mathews and Shaw, `REFERENCES.md`): a
slow shape that moves on its own, read out at the pitch you play.

In the instrument's terms it changes **how the picture becomes the sound**. Turned up, the
tone stops following the figure frame by frame and hangs from it: a change in the picture
reaches the tone a moment late, overshoots and sloshes back, the upper harmonics faster than
the fundamental as a string's do, and a picture that stops moving leaves the tone ringing on
for a second or two. The pitch never moves.

It acts on the loop (`making-it-one-instrument.md`'s first rule) at the arrow *it is read
back → you hear it*: the reading is the same, the wave it becomes is not, and since you hear
that wave and the beam draws it, the figure the next reading finds is changed too. A sloshing
tone draws a sloshing figure.

That document also says (under Scan) that slewing the table's harmonics so the timbre glides
"took the interest out of the best picture", and that a glide is at most a control. Scan
String is that control, and it is not a glide. A glide only lags, and a lagged picture is a
duller one. The string lags, overshoots and rings, and each harmonic does it at its own rate,
so a still picture can leave a moving tone. At nought it is today's Scan to the bit.

## The control

**String**, a knob, 0 to 100, nought to start. Its line: *How loosely the wave hangs from
what Scan reads. Higher, and the tone lags the picture, overshoots and sloshes, and rings on
after the figure stops. Only while Scan is on.*

**Where it lives: Picture › Advanced, in *What Scan reads*, as a knob row under Reads.** The
other choice was the Picture strip beside Scan. The strip has seven knobs, and its info line
gets what is left: 301 px at 960x600, which is where every one of the 391 lines was made to
fit in three lines (`picture-strip.md`). An eighth knob takes a compact cell and a gap, about
60 px, from that line, and `fittest.py` and the strip's line check would fail at the plugin's
smallest window. Advanced is where the rest of how Scan reads already is. *The cost:* the
owner liked it at full, and a control behind Advanced is found less. If the owner wants it on
the strip, the info line gives up the 60 px and its longest lines are shortened. That is a
cost to the words, not to the engine, and it is the owner's call (Questions, below).

**Each hand's own, under the Picture's link** with Amount, Scan and Strike. The engine has a
string per layer already, because each layer has its own reading. On Crossed hands each
hand's tone hangs from the other's figure by its own string. Linked, a hand writes both.

**Neither a modulation destination nor a host parameter. It is in the morph.**
- *Not a destination*, as Orbit's Colour and Mallet are not. An LFO sweeping how loosely the
  wave hangs is a sound nobody has asked for, and it would add to the routing grammar for it.
  Nothing in the engine stops it later: the modal string (below) remakes its coefficients
  cheaply enough to follow a knob every frame.
- *Not a host parameter.* The host's list grows only at its end, and the owner has decided
  every addition so far. Asked below.
- *In the morph*: the morph walks every slider, and the string is continuous in its knob:
  coefficients change and the state does not, so a morph through it is smooth.

### The travel

*Round 1's law. Round 2 keeps its pull and springs and replaces its damping and its placement
(below).*

The prototype's one knob S loosens the string along a path. The pull's frequency falls from
10 Hz to 1 Hz on a log scale, and its damping from 0.7 of critical to 0.084. The neighbours'
springs are a fixed quarter of the pull at the first harmonic, so harmonic *k* rests at
1 / (1 + k²/16) of the reading's and rings at the pull's frequency times √(1 + k²/16).

I measured it at every 5% from nought to full on a sine with Scan, a saw with Scan, the Slow
pad and Crossed hands. Every one of the four is a loop that wanders by itself: two renders
whose knobs differ by a ten-thousandth differ by -9 to -18 dB sample for sample, as much as
two neighbouring steps do. So a sample difference cannot tell a step from the loop's own
wandering, on any of them. Two measures can:

- **Closed loop, the colour of the tables the instrument plays:** each harmonic's mean
  magnitude over the chords, and their centroid. The loop's own wander, from six renders
  nudged by a ten-thousandth, is about 0.005 of a harmonic low on the travel and up to 0.07
  near full.
- **Open loop, the tables the string makes from a sound's own recorded readings:** the stock
  instrument's tables for that sound, every frame, handed to the string at every step. The
  readings are the same at every step, so the loop's wander is out of it. The measure is how
  far each step moves the tables from the step before's, in dB of their power.

What the prototype does along its travel (`tools/tstats-ring.json`, `tools/openloop.json`):

| | sine | saw | pad | Crossed hands |
|---|---|---|---|---|
| Table centroid at nought | 1.88 | 2.34 | 2.13 | 2.28 |
| at 5% | 1.31 | 1.68 | 1.55 | 1.66 |
| at 35% | 1.33 | 1.71 | 1.61 | 1.66 |
| Open loop, the 0→5% step | -18.9 dB | -14.4 | -13.6 | -18.0 |
| the 5→10% step | -36.7 dB | -33.3 | -31.0 | -43.8 |
| the 95→100% step | -10.5 dB | -8.7 | -9.5 | -13.4 |

So the prototype does change something at small S. What it does is all at the first step: the
table darkens there all at once and then holds still for a third of the travel. From 5% to
35% the colour moves less than the loop's own wander on all four sounds. Most of that first
step was not the springs. At 10 Hz the pull already smooths away Scan's frame-to-frame
flutter, and that flutter is most of a reading's upper harmonics. The springs' darkening
adds the rest.

**The proposed law** walks the same path from a string that is not there to the prototype's
full one, and places the knob so that every step moves the tables the same distance:

- The path, from u = 0 to u = 1. The pull falls from 60 Hz to 1 Hz on a log scale: 60 Hz is a
  frame, which leaves each reading within a per cent of itself. The damping falls from 0.7 of
  critical to 0.084, on a log scale. The springs' cutoff harmonic 1/√T falls from the 64th
  (the table's last, so they do nothing) to the 4th, on a log scale. At u = 1 it is the
  prototype's string at full, exactly.
- The knob: **u = S^0.3**. Walking the path in 200 steps on each sound's recorded readings
  and adding up how far each step moves the tables (`tools/arc.py`), then placing the
  twentieths so each walks the same distance (averaged over the four sounds), gives u at
  every twentieth within 0.02 of S^0.3. Half the distance is walked by u ≈ 0.8, so the law
  spends half the knob below about 2 Hz, where the sloshing is.

What it does along its travel (`tools/tstats-even.json`, `tools/openloop.json`):

| | sine | saw | pad | Crossed hands |
|---|---|---|---|---|
| Table centroid at nought | 1.88 | 2.34 | 2.13 | 2.28 |
| at 5% | 1.61 | 2.05 | 1.90 | 2.09 |
| at 50% | 1.65 | 2.05 | 1.94 | 1.87 |
| at full | 1.61 | 1.76 | 1.62 | 1.68 |
| Open loop, the smallest step | -21.5 dB | -17.0 | -15.6 | -25.9 |
| the largest step | -13.0 dB | -11.1 | -11.1 | -16.4 |
| the prototype's, smallest and largest | -36.7, -10.5 | -33.3, -8.7 | -31.0, -9.5 | -43.8, -13.4 |

Open loop, every step of the proposal moves the tables by -11 to -26 dB, and on each sound the
largest and smallest steps are within 10 dB of each other. The prototype's are within 26 to 30 dB.
Closed loop, it is less tidy, and that is worth saying plainly. The first step still takes about
half of the prototype's darkening (a sine's centroid 1.88 to 1.61, against the prototype's 1.31),
because 60 Hz to 11 Hz in one step is where the flutter goes. Above that, on the sine, the colour
moves within the loop's own wander all the way to full. On the saw, the pad and Crossed hands it
darkens slowly from the middle to full. Every step still changes what each sound plays, open loop,
but in the whole instrument the loop's wander hides the colour of most single steps on a sine.
What changes there is the timing, the lag and the ringing, which the colour does not measure. The
listening page is where that is judged. Loudness moves by no more than 1.7 dB anywhere on the
travel (the Slow pad at full; `results.json`).

Nought is today's sound to the bit. The engine is not run at nought, as Orbit's Mallet is not
(the check, below).

## Round 2: the tremolo, and the law to build

### What the owner heard

On the round-1 page (the owner's words, condensed): Crossed hands best at String 80 and 100,
"though not 100% sure that would be the case when played over a period of time". The Slow pad:
"after the initial wobble it then just oscillates from two different frequencies at different
speeds which sounds off, almost like tremolo". Turning fifths the same, less noticeable at 80 and
100, "probably due to the distances between oscillations getting long the higher the string is".
The saw with Scan the same, much less noticeable, with 80 and 100 best.

### What it was

The measure (`round2/long.py`): a chord held 20 s, a change, another held 10 s, the instrument
running two seconds before the first note; every table the voice plays, sixty a second, its
harmonics 1 to 16; and the modulation spectrum of their levels, in three bands - swell (0.25 to
2 Hz), tremolo (2 to 8 Hz), flutter (8 to 30 Hz) - as the band's power over the table's own, dB.
The first hold is measured from 2 s after the chord struck. At every 5% of the knob
(`round2/m-*.json`):

| Most tremolo over today, while held, at any step | Crossed hands | Slow pad | Turning fifths | Saw with Scan |
|---|---|---|---|---|
| Today's tremolo band | -35.3 dB | -24.5 | -26.9 | -21.9 |
| Round 1's law | **+11.7** | **+8.9** | **+11.4** | **+8.4** |
| (a) Calm | -1.2 | +0.2 | +1.0 | -0.5 |
| (b) Swing | -2.1 | -0.3 | -0.4 | -0.6 |

The reading before round 2 (the pull and the low harmonics at 2 to 8 Hz in the middle of the
travel, lightly damped, struck again and again by a picture that never stops moving) was half of
it. Round 1's string driven open loop by today's own readings (`round2/openmod.py`), with nothing
fed back, adds 2 to 7.5 dB of tremolo at 50%; in the instrument, with the loop closed, it adds 6.6
to 11.4. The loop is the other half: the string's lag, fed back through the beam and the picture
to the reading, keeps a swing going by itself once the string is loose enough. That is why the top
was not the cure it sounded like. At full round 1's tremolo band is still 6 to 9 dB over today's;
the swing there is mostly slower, about 1 Hz, and reads as a swell, which the owner liked.

Two things tried and dropped on the way (`round2.html`, *Tried and dropped*):
- *Calm above 2 Hz*: round 1's damping, but any harmonic ringing faster than 2 Hz held at
  critical. +10.7 dB: the slow harmonics still swing loosely, and the loop turns their swing into
  tremolo. A string swinging at 1 Hz in a closed loop makes energy at 2 to 8 Hz however clean its
  own modes are.
- *(a) at round 1's damping at full* (0.084 of critical): calm to 85%, then round 1's tremolo back
  at 90 and full, +10.0 dB. Past a point the loop sustains its swing, and that point is somewhere
  between 0.084 and 0.2 of critical on these sounds (`round2/variants.py` tried 0.2 and 0.35).

### The two laws

Both keep round 1's pull (60 Hz to 1 Hz) and springs (the cutoff harmonic from the 64th to the
4th), each on a log scale along a path *u* from nought to one. What changes is the damping, which
is now each harmonic's own: the modal string damps harmonic *k*, of undamped frequency *W*, at a
rate *a* of its own, where round 1's shared the pull's *z w* with every harmonic, so the faster
upper ones were the less damped. The ring could not have done this; the modal string does it for
nothing.

- **(a) Calm.** Every harmonic at critical damping (*a* = *W*) up to *u* = 0.8, where the pull is
  2.3 Hz; from there the rate moves on a log scale to the pull's 0.2 of critical (*a* = 0.2 *w*)
  at full. So the string smooths and lags through the lower and middle travel and does not ring;
  it loosens only over the top, and never past the loop's own swing.
- **(b) Swing.** Round 1's damping just after each note, moving on a log scale to critical over
  four of the pull's periods (*a* = *W*^(1-e) (*z w*)^e, *e* falling as exp(-t f / 4)). A new
  chord arrives late, overshoots and sloshes; held, the string firms up and smooths. Continuous:
  only the rate moves, the state never. The first idea for (b) was to loosen on a change in what
  Scan reads, not on a note. On these Breathing sounds a new chord does not change the reading
  more than the held chord's own movement does (`round2/frames.py`: the change in the tables'
  harmonic levels, fast against slow, is as large in a hold as at a change), so that string would
  be loose all the time. It loosens on a note, which the instrument knows exactly. Two periods
  firmed it before a new figure had arrived (Scan's follow takes about a second): four.

Each law's knob is placed along its path by round 1's method (`round2/arc2.py`): with the middle
calm, round 1's *u* = S^0.3 left the middle steps at -39 dB open loop, so each twentieth is placed
afresh to walk the same distance, as a table of 21 values of *u* (`round2/arc2.json`):

> (a) 0, 0.192, 0.284, 0.359, 0.427, 0.489, 0.546, 0.600, 0.652, 0.702, 0.752, 0.802, 0.851,
> 0.886, 0.913, 0.934, 0.951, 0.966, 0.979, 0.990, 1

So (a) is calm to about 55% of the knob and loosens over the rest.

### What they do

| | Crossed hands | Slow pad | Turning fifths | Saw with Scan |
|---|---|---|---|---|
| Tremolo while held at 70%: round 1, (a), (b) | -33.7, -41.1, -44.3 | -16.1, -29.4, -30.3 | -17.7, -35.7, -36.6 | -15.8, -27.8, -29.5 |
| Swell while held at full: today, round 1, (a), (b) | -25.6, -17.0, -22.4, -28.5 | -18.5, -16.1, -17.3, -20.1 | -20.9, -13.6, -16.4, -22.6 | -15.3, -16.8, -15.3, -16.0 |
| Swell in the 3 s after the change, at full: today, round 1, (a), (b) | -27.1, -16.1, -24.0, -21.9 | -21.0, -17.9, -18.6, -18.1 | -22.3, -11.6, -15.2, -14.1 | -16.8, -16.6, -14.7, -13.8 |

Open loop, round 1's step check on each sound's recorded readings (`round2/evenness.py`), each
step's move of the tables, smallest to largest:

| | Sine | Saw | Pad | Crossed hands |
|---|---|---|---|---|
| Round 1 | -21.5 to -13.0 dB | -17.0 to -11.1 | -15.6 to -11.1 | -25.9 to -16.4 |
| (a) Calm | -30.4 to -29.1 | -28.5 to -26.0 | -27.0 to -24.3 | -36.3 to -31.4 |
| (b) Swing, as held | -33.1 to -31.5 | -30.8 to -28.3 | -28.7 to -26.6 | -38.8 to -34.1 |

- **Both remove the tremolo.** While a chord is held, the tremolo band is within 1 dB of today's
  or under it at every 5% on all four sounds, where round 1's was 8 to 12 dB over.
- **(a) keeps the top's swell; (b) does not.** At full, (a)'s held chord still swells slowly
  above today's on Crossed hands and Turning fifths (3.2 and 4.5 dB), the thing the owner liked at
  80 and 100, without the tremolo. (b)'s held chord is stiller than today's, by up to 3 dB of
  swell: while held it smooths away some of the picture's own movement, so a Breathing sound
  breathes a little less - the glide this design set out not to be (*What it is*).
- **Both swing after a change at the top**, (b) a little more than (a) on all four (1 to 2 dB of
  swell). Neither as much as round 1 on Crossed hands and Turning fifths, whose swing then pulses
  on.
- **Every step changes each sound, more evenly and by less.** Open loop, every step of each sound
  is within 5 dB of its others (round 1's within 10), but the steps are smaller, -24 to -39 dB
  against -11 to -26, because a string that does not ring moves the tables less over its whole
  travel. A sine's step is about -30 dB, a change of 3% in the table. Closed loop, the tremolo and
  swell bands move monotonically along both laws (`round2.html`, *The travel*). The long clips are
  where to hear whether a 5% step is heard.
- **Nought is today to the bit** under both, on the four sounds and the sine, and a
  ten-thousandth is not (`round2/rest2.json`).
- **No clicks, and a null that did not trip.** The core's click measure counts the same with
  every law as today: none on the pad and Turning fifths, about ninety on the saw at its own note
  changes, and 4 or 5 on Crossed hands, where today counts 3 and the string at a ten-thousandth
  (nothing audible) counts 1 to 4, the loop's wander. But a table stepped by a tenth of its peak
  made no click either: the voice crossfades into every new table, so the string cannot click
  through the table at all, and the measure cannot tell a smooth string from a stepped one.

### Recommendation: build (a), Calm

(a), for three reasons. It removes the tremolo at every step while keeping, at the top, the slow
swell the owner liked, both while held and after a change; (b) removes it by making a held chord
stiller than today's, which is the glide this control was meant not to be. It is a function of
the knob alone: (b) needs the note-ons of each hand's own layer (and, in Paint, each voice's
birth), a gate the string has never needed, and its sound depends on how the chords are played.
And it is the smaller change to round 1's design: one rate per harmonic, remade with the
coefficients.

(b) is the alternative if the owner hears (a)'s top as too restless while held, or wants the
swing only when they play. Both are on the page at 40, 70 and 100 over 32 seconds, beside round
1's and today's, to decide by ear.

### What it changes in the design above

- **The travel.** Round 1's damping (0.7 to 0.084 of the pull's critical, shared) and its
  placement *u* = S^0.3 are replaced by (a)'s: critical for each harmonic to *u* = 0.8, then on a
  log scale to 0.2 of the pull's critical at full, placed by the table above.
- **The engine.** `ScanString`'s four coefficients per harmonic now take the harmonic's own decay
  rate, and the step is the exact one under, at and over critical (cosine or hyperbolic cosine,
  `sstring.h`); critical itself is the limit, taken where the discriminant is within 1e-9. The
  placement is a constant table of 21 in `scan.h`, interpolated straight between. The cost is the
  same: the rate is one more multiply and log a harmonic when the coefficients are remade.
- **Check 2, every step.** Open loop: each step at least -40 dB, the largest within 8 dB of the
  smallest on each sound. *Null:* round 1's placement of the same law (S^0.3) has a middle step
  at -35 to -42 dB and a spread of 17 to 22, and must fail the spread.
- **A new check, the tremolo** (`core/tests/pieces/scanstring.py`). Each of the four sounds held
  20 s: the tremolo band of the tables' harmonic levels, at every 5%, no more than 3 dB over
  today's. *Null:* round 1's law must fail it, by 8 to 12 dB.
- **Check 4, no clicks.** The table cannot click, as found; so the check counts clicks at the
  voice as planned, and its null is a table swapped in one sample with the crossfade taken out
  (a copy of the core, as `clicks.py`'s nulls are), which must trip it.

### The four questions, after round 2

1. **Where it lives.** Unchanged: Advanced. Round 2 does not bear on it.
2. **Presets.** Unchanged: none. With (a) a Settled preset at String moves less than round 1's
   would have, but the owner's rule of 17 Nov stands either way.
3. **A host parameter.** Unchanged: no.
4. **One knob or two.** Round 2 strengthens one. Both laws make the bottom of the travel the calm
   smoothing and the top the swing, on one path, and the split the owner asked about is where
   the tremolo was: a second knob for the damping would put the loop's own swing back within
   reach. (b) would have a case for a second control, how long it swings after a note; (a) has
   none.

## Round 3: moving while held, slowly and without a pulse

### What the owner heard

On the round-2 page, 4 Dec, nearly verbatim: "In a lot of the cases I liked the round 1 sound more.
It had more character. It felt like the other two almost stopped having an effect after the initial
burst, while the original round one still did. My only issue with round one is its 'tremolo effect'.
It makes it feel too rigid and structured, since it is oscillating back and forth almost on a
consistent tempo, and the oscillation is pretty quick, versus a slower, more subtle change, or one that
is less back and forth really fast."

So the aim is round 1's living motion while a chord is held, without its quick, regular
back-and-forth: drifting, not pulsing. (a) Calm and (b) Swing removed the tremolo by keeping the string
still once held, which is the opposite fault.

### First, round 2's numbers again

Memory no longer pushes the Plane (testing at 440bc63), and Crossed hands, the pad and Turning fifths
all have a Picture amount. So today's and round 1's references were rendered again on the new testing
before anything was compared (`round3/explore.json`). **Today's tremolo while held moved by under 1 dB**
on every sound (-36.1, -24.7, -26.1 and -21.9 dB against round 2's -35.3, -24.5, -26.9 and -21.9).
Round 1's moved by -3 to +6 dB at single knob settings, in both directions, and only on the three sounds
with a Picture amount: the saw, which has none, is the same to a tenth at every setting. That is the
loop's own wander, not a shift, and no conclusion of round 2 changes: round 1's tremolo is still 6 to 9 dB
over today's at 40 and 70.

### The measures

Round 2's bands, the modulation spectrum of the tables' harmonics 1 to 16, on round 2's phrase (a chord
held 20 s, a change, 10 s more), while the first chord is held from 2 s after it struck
(`round3/long3.py`). Three of them now:

- **Motion**: the swell and tremolo bands added (0.25 to 8 Hz), dB of the table's own power. How much
  the tone moves while held.
- **Under 2 Hz**: the swell's share of that motion. Where it sits.
- **Regularity**: the first peak of the motion's autocorrelation after it first falls through nought,
  nought to one. *Nulls* (synthetic levels, `nulls()`): a pure 5 Hz tremolo and a pure 0.6 Hz swell read
  1.00; noise shaped round 0.7 Hz or 2 Hz reads 0.11 to 0.19 over three seeds. The peak of the
  spectrum over the median of its octave was tried beside it and is on the page's search, but a red
  spectrum reads as peaked by any band mean, and the autocorrelation needs no such care.

**Today already pulses, slowly.** On the pad, Turning fifths and the saw, today's motion peaks at 0.39 Hz
with a regularity of 0.5 to 0.75. Each chord holds an equal-tempered fifth over its root, and that fifth
beats against the root's third harmonic at 0.37 Hz (330 against 329.63 Hz), which turns the figure at
that rate. It is the chord, not the string, and the owner has never heard it as a fault. But it shapes
the results: a string that smooths away the picture's other movement leaves that beat exposed, so (a) on
Turning fifths and (b) on Turning fifths and the saw read *more* regular than today (0.69 to 0.95), and a
string tuned to it doubles it (below). Each number below is the mean of three renders whose knobs differ by a
ten-thousandth (`round3/avg.py`), since one render of a closed loop wanders by several dB.

### The laws

All four share one frame (`laws.py`, `sstring.h`'s round-3 switches): round 1's path from a 60 Hz pull,
placed *u* = *S*^0.3, slowing to about 0.5 Hz at full rather than 1 Hz; each harmonic damped at a tenth of
its own critical damping at full (a constant Q, where round 1 shared the pull's damping and so let the
faster upper harmonics ring longest); and any harmonic faster than 1.5 Hz held at critical (from 0.75 Hz,
a log scale with the octave). That last is round 2's lesson: the swing must never be loose where it is
fast. They differ in what keeps the slow swing from settling into one tempo.

- **(c) Slow string.** Round 1's string slowed: the pull to 0.55 Hz, the neighbours' springs softened to
  a cutoff at the 8th harmonic, so the upper harmonics stay under 0.8 Hz.
- **(d) Spread rates.** Harmonic *k*'s rate moved by 2^(1.5 (g − ½)), *g* the fractional part of *k*
  times the golden ratio (offset for the second hand): within three quarters of an octave either way,
  no two at a simple ratio, so their swings never line up into one beat.
- **(e) Wandering rate.** The whole string's rate times 2^(1.5 *d*), *d* the picture's own drift: the
  reading's brightness (its harmonics' centroid, which the modal string already has) smoothed over
  1.5 s, less the same over 6 s, over its running size, through tanh. The rate follows how the figure
  changes, never a clock or noise.
- **(f) Drift.** (d) with (e) at an octave.

### What they do

While the first chord is held, three renders each; four sounds in order Crossed hands, Slow pad,
Turning fifths, Saw:

| | Motion, dB | Under 2 Hz, % | Tremolo, dB | Regularity |
|---|---|---|---|---|
| Today | -25.4, -17.2, -20.2, -14.4 | 91, 82, 74, 82 | -36.1, -24.7, -26.1, -21.9 | 0.40, 0.52, 0.57, 0.74 |
| Round 1, 70 | -18.7, -12.7, -12.5, -11.3 | 92, 67, 73, 65 | -29.8, -17.5, -18.2, -15.8 | 0.57, 0.41, 0.41, 0.73 |
| Round 1, 100 | -16.3, -12.5, -11.8, -12.4 | 87, 59, 81, 36 | -25.3, -16.3, -19.0, -14.3 | 0.57, 0.56, 0.33, 0.64 |
| (a) Calm, 100 | -22.3, -16.8, -17.1, -14.9 | 97, 89, 91, 90 | -37.9, -26.5, -27.7, -25.0 | 0.45, 0.41, 0.69, 0.31 |
| (b) Swing, 100 | -29.3, -20.6, -21.8, -16.0 | 100, 97, 99, 99 | -53.4, -35.5, -40.6, -35.5 | 0.28, 0.55, 0.85, 0.95 |
| (c) Slow string, 100 | -13.3, -12.4, -12.4, -10.8 | 97, 94, 98, 95 | -28.4, -24.5, -28.8, -24.1 | 0.67, 0.47, 0.27, 0.59 |
| (d) Spread rates, 100 | -18.3, -14.7, -14.7, -9.6 | 99, 95, 99, 96 | -38.5, -27.8, -34.1, -23.4 | 0.31, 0.30, 0.44, 0.36 |
| (e) Wandering rate, 100 | -21.1, -14.3, -14.6, -11.8 | 100, 96, 97, 95 | -46.3, -28.3, -29.4, -24.5 | 0.40, 0.37, 0.37, 0.28 |
| **(f) Drift, 100** | -18.3, -12.8, -13.8, -12.0 | 99, 94, 98, 92 | -41.1, -24.9, -31.6, -23.1 | 0.44, 0.29, 0.42, 0.45 |
| (f) Drift, 70 | -23.6, -17.5, -17.6, -15.4 | 100, 95, 98, 98 | -46.8, -30.8, -33.9, -32.4 | 0.43, 0.29, 0.62, 0.88 |

The most each law's tremolo rises over today's at any 5% step, closed loop, one render a step
(`round3/travel3.json`): round 1 +8.4 to +12.2 dB; (c) +9.0 (Crossed hands, 85%); (d) +4.6 and (e) +4.7
(Turning fifths, 85%); **(f) +2.5** (Turning fifths, 95%), within round 2's 3 dB on all four sounds at
every step.

- **Round 1** moves the most of the old laws, but 13 to 64% of its motion is tremolo, and it peaks at
  about once a second or faster (0.9 to 2 Hz) with a regularity up to 0.64. That is the owner's quick,
  steady back-and-forth, now measured.
- **(a) and (b) move no more than today**, as the owner heard: within 4 dB of today's motion at 100, and
  on Turning fifths and the saw (b) is more regular than today.
- **(f) Drift moves as much as round 1** at 100, within 2 dB on all four sounds, with 92 to 99% of the
  motion under 2 Hz (round 1's 36 to 87%), its tremolo under today's on three sounds and 1.2 dB over on
  the saw, and a regularity of 0.29 to 0.45: under round 1's on three sounds (not Turning fifths, 0.42
  against 0.33) and under today's on three (not Crossed hands, 0.44 against 0.40).
- **The loop pulls (c) back.** It moves most, but from 75% on Crossed hands its tremolo is 6 to 9 dB over
  today's and its regularity 0.67: one slow string in a closed loop settles into a swing of its own, as
  round 2 found for round 1. (d) and (e) wander without being pulled back, each with up to 3 dB less
  motion than (f) on every sound but the saw, and each a little over round 2's 3 dB once (+4.6, +4.7).
- **On one knob the motion arrives late.** Every round-3 law is near today below about 75%, and at 70 (f)
  is still close to today (and regular on the saw, 0.88, the chord's beat exposed). A swing slow enough
  not to pulse only comes where the path's pull is under about 1 Hz, which this path reaches at 60%, and
  the loop only keeps it moving once the damping is light, near the top. Placing the knob *u* = *S*^0.15
  (`round3/avg-placed.txt`) moved Turning fifths at 70 and nothing else, and made the first steps -8 dB
  and the spread 22 dB.

The checks (`round3/`), each with its null:

- **Nought is today to the bit**: 20 of 20 renders (four laws, the four sounds and the sine); a
  ten-thousandth differs in 20 of 20 (`rest3.json`).
- **Every step changes each sound**, open loop (`openloop3.json`): the smallest step of any law on any
  sound is -34 dB, the largest -12.5 dB. Less even than round 2's placed laws (the largest within 10 to 19 dB
  of the smallest, against 5), because each is placed as round 1 was: the build places the chosen law by
  round 2's method (`arc2.py`).
- **No clicks** (`clicks3.json`): the pad and Turning fifths none, the saw its own 90 or 91, Crossed hands
  3 to 6 against today's 2, the loop's wander. As in round 2 the stepped-table null does not trip,
  because the voice crossfades into every table; the build's check keeps the null the design names.
- **Nothing runs away** (`runaway3.json`): one chord held 90 s at 100, the table's size within about 1 dB
  from window to window and its motion not growing, under every law. *Null:* (f) with its damping slightly
  negative grows until the string overflows inside 30 s and the table goes dark.

### Recommendation: build (f), Drift; and two knobs would serve the owner's wish better

**(f) Drift**, because it is the only law that does all three things asked: it moves as much as round 1
while held (within 2 dB, every sound), nearly all of it slowly (92 to 99% under 2 Hz), and without a
tempo (regularity at or near today's, and the chord's own beat is the steadiest thing left in it). It is
also the only one within round 2's tremolo limit at every step on every sound. It is a function of the
knob and the picture alone: no note gate, as (b) needed, and the drift is the picture's own brightness,
which the instrument already reads.

**Two knobs.** Plainly: two knobs would serve this wish better than one, and the measurements say why.
On one knob the motion lives in its top quarter, because the path has to pass through the fast rates
(held calm, so as not to pulse) before it reaches the slow ones that can move without pulsing. So 0 to 70
is a smoothing the owner has already called too still, and 70 to 100 is where the character is. Two
knobs:

- **String**, how much it moves: from nought (today) through a firm, slow lag to a loose slow drift. With
  its own rate set by the other knob, it could reach the slow rates in its first fifth and spend the rest
  loosening the damping from critical to a tenth, so motion grows across most of its travel instead of
  its last quarter.
- **Pace**, how fast and how steady: the swing's rate (about 0.25 to 1.2 Hz) and, with it, how far the
  rate drifts, so the slow end is also the least regular. The owner asked for "slower, more subtle" and
  "less back and forth"; Pace is that, a choice rather than a fixed point.

*The cost*: Pace does nothing while String is at nought, as an LFO's rate does nothing at depth nought.
The house rule (1 Dec) is about a control silent at many of its own settings, which Pace is not, but it
is a second control where Orbit's rule prefers one, and it is untested: this round measured the one-knob
laws only. If the owner wants two, round 4 plays String and Pace over the same clips; if one, (f) as it
stands, placed afresh by round 2's method.

### What it changes in the design above

Wherever round 2 says (a):

- **The travel.** (f)'s path: the pull 60 Hz to 0.5 Hz, each harmonic damped at its own critical falling
  to a tenth, critical held above 1.5 Hz, the spread and the drift; placed afresh by round 2's method.
- **The engine.** Per harmonic, one more constant (its spread factor, set once); per layer, the drift:
  the reading's centroid over harmonics 1 to 16, which the modal string has already computed, and three
  one-pole smoothers, a frame's work. The coefficients are remade every frame while the rate drifts:
  2,150 ns a layer a frame by *Cost*'s measure, 0.03% of one core for two layers. The drift's
  state is the string's, and freezes, follows and seeds as the string does.
- **A new check, the wander** (`core/tests/pieces/scanstring.py`): each of the four sounds held 20 s at
  full, three renders nudged a ten-thousandth: motion within 3 dB of round 1's, at least 85% of it under
  2 Hz, regularity no more than today's plus 0.1. *Null:* round 1's law must fail the share (36 to 87%),
  and (c) the regularity on Crossed hands.
- **The tremolo check** stays as round 2 wrote it (3 dB over today's at every 5%), with round 1 as its
  null.
- **Check 3, the harmonics slosh faster than the fundamental**, goes: (f)'s spread gives each harmonic its
  own rate on purpose, and the springs' √(1 + k²/16) no longer orders them.

## The engine

### Where it goes

`core/include/scope/scan.h`, inside `scanTables`, between the analysis and the synthesis.
`scanTables` already takes the reading's harmonics 1 to 64 (`a[k]`, `b[k]`) and sums them
into the seven levels. The string replaces `a[k]`, `b[k]` with its own harmonics before the
sum. The prototype ran on the 256 points before `scanTables`, but nothing it did above the
64th harmonic ever reached a table, so this placement hears all of it and nothing more.

The ring is shift-invariant, so its spatial harmonics are independent. Harmonic *k* (cosine
and sine parts alike, which never mix) is one damped oscillator driven by the reading's
harmonic *k*:

> x'' = w² (p − x) − w² T k'² x − 2 z w x′, with k'² = (N/2π)² (2 − 2 cos 2πk/N)

Here w = 2π × the pull's frequency, z is the damping and T the springs. k'² is the ring's
own, so this is the prototype's ring term for term. With the reading held over the frame,
it is stepped by its exact solution: it rests at p / (1 + T k'²) and leaves that rest as a
damped cosine. So it is stable at any frame length, any frequency and any damping under
critical, where the prototype's Euler steps needed 48 substeps. Open loop, on random figures
changing every half second with noise, the modal string and the prototype's ring leave the
same tables to -50 to -57 dB over the run (`tools/equiv.cpp`). Their difference is the
ring's own substep error.

A new struct, `ScanString` in `scan.h`: for each harmonic its position and velocity, cosine
and sine (`std::array<double, 65>` four times), and its four coefficients, remade only when
the knob or the frame's length changes. `ScanReader` holds one per layer, beside
`tables_`. `scanTables` gains an optional `ScanString*` and the knob, and with none, or the
knob at nought, it is today's function to the bit.

**Paint.** In Paint, Scan reads a table per voice (Poly) or one line (Mono and Dyad), through
`Painter::readRings` and `readLine`, which call `scanTables` too. A control that did nothing
in Paint would break the every-step rule there, so each Poly voice gets its own `ScanString`
in `Voice` (fixed, made with the pool, so nothing allocates), seeded at rest at the voice's
first reading. The line gets one. *Not heard:* the study and the listening page are the trace
only. The build should render Paint at full before it lands.

### Cost

Per layer per picture frame (`tools/cost.cpp`, this container, -O2):

| | ns | of one core, two layers at 60 a second |
|---|---|---|
| The prototype's ring (48 substeps over 256 masses) | 22,900 | 0.27% |
| The modal string, its 64 harmonics stepped | 180 | 0.002% |
| The same with its coefficients remade every frame | 2,150 | 0.03% |
| `scanTables`, which every scanned frame already runs | 55,000 | 0.66% |

The ring's 23 µs lands in the one block every sixtieth that already carries Scan, which is
the block that ran past its deadline in the page's worklet until 24 Nov (`scanBlurRead`'s
comment). The modal string is about 130 times cheaper and sounds the same, so the build
takes it. In Paint, sixteen voices cost 2.9 µs a frame.

### The freeze, the follow, a load, silence and Each note

- **The freeze at a load** (`kScanFreezeMs`, `freeze`, `hasPlayed`). Nothing is read while a
  layer is frozen, so the string is not stepped and its state is kept. `freeze` marks each
  layer's string unseeded. The first reading after the freeze seeds it **at rest on that
  reading** (each harmonic at p / (1 + T k'²), velocity nought). So a preset lands on its
  own table as it does today, darkened by its springs, with no slosh carried over from the
  sound before and none started by the load. The prototype seeded at the reading itself, so
  every load with springs began with a slosh from bright to dark. The load that makes the
  instrument (`hasPlayed` false, every layer held) is the same: it seeds at the first
  reading. A layer with no table that reads at once since 2 Dec seeds at its first reading.
- **`kScanFollow`.** The follow moves *where* Scan reads, over a second. The string moves
  *what* the reading becomes. They are in series and independent, and the follow is
  untouched.
- **A note in silence.** When the screen has gone dark, the reading is below `kScanDark` and
  `scanTables` holds the last table. The string holds with it: it is not stepped on a dark
  reading, and its velocity is set to nought, so it rests where it was. The prototype stepped
  on dark readings, so the ring relaxed to flat and every note after a silence grew from
  nothing, its upper harmonics first, a bright chirp the player did not play. With the hold,
  a note in silence starts from the last note's shape and is pulled, sloshing, to its own.
  That is the string's memory, and it is the same memory today's held table has.
- **A voice in Each note mode.** Nothing changes. The trace's table is per layer and shared
  by its voices. The string sits before the voices. Each note acts after them, on each
  voice's heard pair.
- **The Spect view** reads nothing, and the string holds, as the table does.

### On the audio thread

Nothing allocates. The strings are fixed arrays in `ScanReader` and in `Voice`, made with
them, and the coefficients are remade into the same arrays. No `std::vector` grows. The
build's check runs the allocation counter the core's tests already use on the audio path.

### The governor

It does not count the string. At 180 ns a layer and 2.9 µs for sixteen painted voices, it is
under the governor's noise, and there is nothing worth stepping down: a string at half its
harmonics would be a different sound.

## The stored field

**`scanString`**, 0 to 100, nought, `["within", 0, 100]`. Its B twin **`bScanString`**,
`["twin", "scanString"]`, in the Picture's link group (`restore.h`'s
`{ "picture", "linkPicture", ... }`) beside `scanStrike` / `bScanStrike`. `linksSettle`
reads it as it reads Strike.

It is additive: an old code has no `scanString`, `Object.assign` over the defaults gives it
nought, and nought is today's sound. So there is **no version bump** and no decode pass. The
schema is written with `core/tests/tools/write_schema.py`, the panel control's range with
the slider, and `MORPH_IDS` takes it as a slider.

## What the presets do

Nothing moves. No preset names `scanString`, so every preset loads at nought, which is
today's sound to the bit, and `honestytest.py` and the recordings are unchanged.

Whether any preset should use it is the owner's question. This design proposes none and no
retuning of the bank. The owner's rule of 17 Nov stands either way: a preset answers to its
heading as shipped. A String turned up on a Settled preset can leave it moving for a second
or two after each change (at full the string's decay time is 1.9 s), which may take it under
Breathing, and that is not a fault.

## The checks the build will need

Each with its null, fed one known-wrong value as it is written (CLAUDE.md).

1. **Nought to the bit** (`core/tests/pieces/scanstring.py`). Each of the four sounds, and the
   bank's Breathing presets, rendered with `scanString` absent and at nought: byte for byte
   the same as the recordings. *Null:* the same with the string forced on at a
   ten-thousandth must differ.
2. **Every step changes a sine, a saw, a pad and Crossed hands.**
   - Open loop, where it can be measured without the loop's wander: each sound's recorded
     readings (the stock tables, every frame, kept as a fixture beside the piece) through
     the core's string at every twentieth. Each step moves the tables by at least -30 dB, none by
     more than -8 dB, and on each sound the largest step is within 12 dB of the smallest. That
     is the evenness the law was built for (here: -11 to -26 dB, within 10). *Null:* the
     prototype's law through the same fixture must fail it, at its 5→10% step (-31 to -44 dB)
     and on the spread (26 to 30 dB).
   - Closed loop, in the whole instrument: each twentieth renders differently from the one
     before, and the tables' centroid at 25%, 50% and 100% stands outside the loop's own
     wander (six renders nudged by a ten-thousandth) from nought's. *Null:* a law that
     stops at 50% (the knob clamped) must fail the step check above 50%.
3. **Harmonics slosh faster than the fundamental** (`tools/slosh.cpp`'s measure). The reading
   jumps from one figure to another and is held. Each harmonic's ringing frequency is read
   off the string's output by the time between its crossings of its new rest. At full they
   must rise with *k*, as √(1 + k²/16) within 5%: 1.03, 1.11, 1.26, 1.39, 1.58, 1.81, 2.00 and
   2.21 Hz for harmonics 1 to 8 here. *Null:* with the springs taken out, all eight ring at
   1.01 Hz, and the check must fail.
4. **No clicks** (`core/tests/pieces/clicks.py`'s measure). Each of the four sounds at full and
   at 50%, played in lines and chords with fast changes, has no more clicks than at nought.
   The string moves a table's harmonics smoothly, and the voice's crossfade between tables
   is unchanged. *Null:* the string's output stepped by a tenth of its peak on one frame must
   trip it.
5. **`honestytest.py` still passes**, unchanged: the bank loads at nought.
6. **The freeze and silence** (`pieces/scanfreeze.py`'s readings). A load over a scanned
   sound with the string at full: the first table after the freeze is the new sound's
   reading at rest, within -60 dB of a fresh instrument's at the same reading. *Null:* the
   prototype's seeding at the reading leaves it sloshing. A note after two seconds of
   silence: its first table is pulled from the last note's shape. *Null:* the prototype's
   stepping in the dark starts it from flat, which reads as no table at all.
7. **Each hand's own** (`handstest.py`, the core's hands piece). Unlinked, a String on the
   upper hand moves only the upper hand's tables. *Null:* the lower hand's tables compared
   against themselves must not pass as moved.
8. **Paint** (`pieces/painting.py`). Every step changes a Poly voice's painted table, and a
   voice born mid-chord starts at rest on its own first reading.
9. **No allocation** on the audio path at full, in the trace and in Paint.
10. **The face.** The knob in *What Scan reads*, its line fitting at every window, the row
    faint while Scan is at nought (as Spread is while Unison is off), and `fittest.py` with
    Advanced open at 960x600.

## Choices that could have gone the other way

- **The modal string over the prototype's ring.** It is the same string to -50 dB and 130
  times cheaper. *Cost:* the ring could be bent into shapes the modal one cannot, such as a
  string that is not uniform, or masses that stiffen as they swing. Those would need the
  ring back, or a modal basis of their own.
- **The springs scale with the knob.** The prototype's were fixed, so the whole darkening
  came at the first step. *Cost:* the middle of the travel is darker than the prototype's at
  the same knob. The prototype's 50% (a 3.2 Hz pull) is the proposal's 33%, with less
  darkening.
- **The pull starts at 60 Hz, not 10.** Otherwise the first step smooths away Scan's flutter
  all at once. *Cost:* the bottom of the knob is no longer the prototype's "a frame behind".
  That was never a quiet place anyway.
- **Even steps by table distance, open loop.** A perceptual spacing, judged by ear, could
  differ, and closed loop the first step is still the largest change in colour. Distance in the tables is a proxy for what is heard, and it weighs every harmonic
  by its size. *Cost:* the first 5% walks from 60 Hz to 11 Hz, which is a big change in
  pull for a step the same size in tables as the others.
- **Seed at rest, hold in the dark.** Both remove a slosh nobody played: one at a load, one
  after a silence. *Cost:* the prototype's chirp after a silence was, to some ears, part of
  its life. It was never heard on its own, and the listening page plays a note after a
  silence only inside its phrases.
- **Advanced over the strip.** Argued above. The owner's to overturn.
- **Not a destination, not a host parameter.** Argued above. Either can be added later
  without touching what is stored.
- **One string per layer, not per voice, in the trace.** That is the table's own grain.
  *Cost:* in Poly, every voice of a hand hangs from one string, as every voice of a hand
  plays one table today. A string per voice exists only in Paint, where the readings are
  per voice already.

## Questions for the owner

1. **Where it lives.** Advanced (this design), or the strip beside Scan at the cost of 60 px
   of the info line at 960x600?
2. **Should any preset use it?** None does here, and nothing in the bank is retuned.
3. **A host parameter?** It would be the list's next.
4. **The law.** The listening page plays the proposal at 20, 40, 60, 80 and full, beside the
   prototype at 20 and full on Crossed hands. Is the bottom of the travel (where the tone
   loses its flutter) wanted on the same knob as the top (where it sloshes), or as two?
   This design says one, after Orbit's rule that each control be a path on which every step
   changes something.

Round 2 changes the answer to none of the four (*The four questions, after round 2*, above), and
adds a fifth:

5. **(a) Calm or (b) Swing?** `round2.html` plays both at 40, 70 and 100 over a 20-second hold and
   a change. This design recommended (a). *Answered, 4 Dec: neither; both too still once held.*

Round 3 replaces 5 with two:

6. **Which of round 3's laws?** `round3.html` plays (c) to (f) at 40, 70 and 100 beside round 1 and
   today. This design recommends (f) Drift.
7. **One knob or two?** Round 3 reverses round 2's answer to question 4: String and Pace (*Round 3*,
   above) would put the slow motion across most of String's travel instead of its top quarter, at the
   cost of a second control. Untested; round 4 would play it. *Answered, 7 Dec, after round 4: one.
   String alone, Pace fixed at 44 (*One knob*, above).*
