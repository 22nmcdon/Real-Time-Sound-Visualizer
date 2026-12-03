# Scan String

A design for the build, 3 Dec. Not built: the owner chose "design, then build", and this
waits on the owner's word. It takes up the loop study's third prototype
(`claude/loop-study`, `web/docs/listening/loop-study/`, its `proto.h`'s "Scan String" and
`stringed()`), which the owner liked at full on Crossed hands and found, with the rest of the
String set, "cool". The listening page is `web/docs/listening/scan-string/` (`index.html`), and
every number here comes from its rig (`study.py`, `tools/`), through a patched copy of the
core with the instrument running two seconds before the first note.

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
