# A rotary speaker

*A design study, 8 Dec. Nothing in the instrument is changed by it: `web/scope.html`, `core/` and
`plugin/` are as they were. The prototype, its measures and the listening page are in
`web/docs/listening/rotary/` (its README says how to make them). The research it rests on is the
owner's, `web/docs/research/rotary-and-organ.md`, section 1; the proposal it answers is
`making-it-one-instrument.md`'s *Voices worth editing* (7 Dec): a rotary speaker as a rack module for
any sound, the organ's first step.*

## In plain words

A rotary speaker is two spinning things in a box: a horn on top for everything over 800 Hz and a
drum under the bass speaker for everything below. As the horn turns, its sound comes towards you and
goes away (the pitch wobbles), and points at you and away (the top swells and dulls). The drum mostly
makes the low-mid throb. The two have different weights, so when you switch from slow to fast the
horn is there in about a second and the drum takes five or six, and the beating between them keeps
changing until it arrives. That arrival is what organists switch for.

The study built a prototype of it as a module of the Space & Memory rack, in the shape the core's
modules are written in, held it to the research's own tests and found it passes all of them, heard it
on the instrument's own sounds, and answers the face's questions with measurements. The short of
it:

- **A ninth type for the rack, added with *+ Add*, not one of the modules a new sound starts with**,
  so the rack nobody grew still fits every window unscrolled. Add puts it after the Delay, before the
  Reverb; it can go anywhere under the Planes.
- **On its line: Mix and Speed**, Speed a single knob from chorale at nought to tremolo at 100, the
  rotors following with their own inertia. Under the arrow, Width and a Brake, and a drawing of the
  two rotors from above.
- **Each channel through a cabinet of its own on one pair of rotors**, not the pair summed into one
  input as a Leslie has: the instrument's pair draws a figure, and summed it lost 6 to 10 dB in some
  bands on every sound in the bank.
- **Coincident microphones only**; the spaced pair failed the mono test and stays in the study.
- **No amp in the module.** It costs a quarter of the module even at nought, the click rule caps it
  at a gentle saturation, and the free rack can already put a drive above the speaker.
- **Speed and Mix are modulation destinations; Width is not**, since a source on it would swing the
  mono fold, which is why the Chorus's Drift Width is not one either.
- **Its line says it keeps a held chord moving whenever the rotors turn.** Spinning, every preset's
  held note reads as Breathing. Braked, the speaker is still; but with Scan reading the figure the loop can
  still move a held note by itself, as the build found on the Drawbar organ (*As built*).
- **0.33% of a core** at 48 kHz for one pair, as recommended; the governor's terms would be
  measured by `budget.py` when it is built.

## 1. Where each number comes from

The research is careful to say which of its numbers are measured and which are not, and this
design keeps that. *Measured* means someone timed or read a real cabinet; *factory* a manufacturer's
published setting; *enthusiast* a forum or service-shop figure; *model* our choice, with the reason.

| What | Value | Kind and source |
|---|---|---|
| Horn speeds | 0.80 Hz chorale, 6.70 Hz tremolo (48 and 402 rpm) | **Measured**: John Fisher's Leslie 147, the Hammond-Leslie FAQ 1.4.2 (48 / 400 rpm); the research's suggested targets |
| Drum speeds | 0.67 Hz, 5.70 Hz (40 and 342 rpm) | **Measured**: the same 147 |
| Horn ramp | time constants 0.60 s up, 0.40 s down: 90% of tremolo in 1.40 s, within 10% of chorale in 1.95 s | **Model**, fitted to the research's band of 1.0 to 1.8 s, which spans an **enthusiast's** stopwatch on a 1967 122 (1.25 s up, 1 s down) and the **factory** 122H (1.8 s up, 2.4 s down) |
| Drum ramp | 2.4 s up, 1.5 s down: 90% of tremolo in 5.53 s, within 10% of chorale in 6.54 s | **Model**, fitted to 4 to 7 s up (enthusiast 5 s; factory 7 s) and 5 to 8 s down (the 147 **service manual**'s "five to eight seconds"; enthusiast 7 to 8 s) |
| Ramp shape | each rotor's speed approaches its target exponentially, separate constants up and down | **Model**: the research's recommendation; Henricksen (1981) gives the mechanism, the drum's inertia |
| Crossover | 800 Hz, 12 dB an octave each way (Linkwitz-Riley second order, the horn's side inverted, summing to an allpass) | **Factory**: Henricksen's 800 Hz, 12 dB/octave passive network. LR2 rather than the research's LR4 because it is the network's slope |
| Horn radius | 0.20 m, so 2.45% of Doppler (42 cents) each way at 6.70 Hz | **Model**: no radius is published; the research derives 0.15 to 0.25 m, ±30%; an **enthusiast** estimates 2.9% at 360 rpm |
| Doppler | the horn's mouth on its circle, each path's distance over 343 m/s | **Measured law**: Smith, Serafin, Abel and Berners (DAFx-02), r·ω/c |
| Horn level by angle | a floor of 0.5 and a cardioid over it (-6 dB behind), falling with distance | **Model**, shaped on Smith et al.'s measured "mostly a level drop off-axis"; the depth is not published. Henricksen calls the horn with its diffuser almost omnidirectional |
| Horn brightness by angle | one-pole lowpass from 16 kHz on axis to 2.5 kHz behind | **Model**, on Smith et al.'s "HF falling faster" off axis |
| Reflections | three image sources (back wall 0.25 m behind, sides 0.38 m), each 0.45 | **Model**: Smith et al.'s multiple Doppler paths; the cabinet's figures are not published (Herrera, Hanson and Abel measured them, behind the AES's paywall, and the owner's rule allows only fitting numbers to measurements, never filtering with them) |
| Drum | the band under 800 Hz split again at 200 Hz (LR4); over it a swing with a floor of 0.25 (-12 dB) and a delay moving 0.08 ms; one back-wall reflection of 0.15 | **Model** on Henricksen's "AM only above about 200 Hz"; the depth is chosen to pass the research's drum test, which it does by 0.3 dB (below) |
| Microphones | 1 m out, ±45 degrees at Width 75, coincident | **Model**: the research's coincident pair; Shure's XY-on-the-horn practice ("collapses down to mono perfectly") |
| Speed knob's law | rate = chorale × (tremolo / chorale) to the power Speed | **Model**: equal steps in log rate, so each 5% is 11% faster |

## 2. The prototype

`web/docs/listening/rotary/rotary.h`, about 470 lines, written as the core's rack stages are
(`scope/space.h`): settings handed in, state an instance, the rotors' work once every 32 samples and
the sound's once a pair, nothing allocated after it is made. `rotary_cli.cpp` runs it on a file. In
the order the sound goes through it:

1. **Two cabinets.** Each channel goes into a cabinet of its own and comes out of its own
   microphone; the two cabinets' rotors are one pair. A Leslie has one input, and the prototype
   began that way, but the instrument's pair is a figure: the bank's sounds summed lose 6 to 10 dB
   in their worst third of an octave (the dry chord on the listening page 10.4 dB, the pad 7.9, the
   piano 8.2) and 0.7 to 1.4 LU, so one input coloured every sound and flattened every figure into a
   line before the rotors turned it. Section 3 of the page has the chord through one input to hear.
   What it cost: the cabinet's work twice over, all but the rotors and the geometry.
2. **The crossover**, 800 Hz, LR2.
3. **The horn**: a delay line read at four distances a channel (the horn's mouth and its three
   images), each with its own level and lowpass by the angle between where the horn points and the
   microphone, read with four-point Lagrange interpolation. Coincident, both channels' paths are
   read at the front microphone's distances, so the two channels carry one Doppler and the weights
   are worked out once.
4. **The drum**: the 200 Hz split, then a level swing and a small moving delay over it, read in a
   straight line between samples (at 800 Hz it loses 0.01 dB, and costs a third of a Lagrange read).
5. **The rotors**: two speeds chasing their targets, each angle integrated, the geometry worked out
   every 32 samples (two thirds of a millisecond, 1.6 degrees of the horn at full speed) and walked
   between.
6. **Mix**: the dry pair against the speaker's, glided over 20 ms, as Width is.

**The amp** is in the prototype, off unless asked for, so the owner can hear what it adds: tanh with
a small bias at twice the rate, before the crossover, gain up to 3 (section 5 says why it is not in
the module).

## 3. The measures

Each is the research's section 1(d) unless said, read off the sound and never off the prototype's
state, and each has a null: a known-wrong case fed to the same check and seen red, as CLAUDE.md asks.
`measures.py` makes them; all hold, 13 checks and 19 nulls.

| Measure | Result | Null, seen red |
|---|---|---|
| **Speed**: steady rates within 3% (the level's envelope, a turn between upward crossings) | horn 0.804 and 6.700 Hz, drum 0.669 and 5.622 Hz | a horn at 7.2 Hz |
| **Ramp**: horn to 90% of tremolo in 1.0 to 1.8 s; drum up in 4 to 7 s, down to within 10% of chorale in 5 to 8 s | horn 1.40 s (down 1.95 s), drum 5.53 s up and 6.54 s down | a horn twice as slow (2.77 s); a drum as quick as the horn (2.08 s); a drum falling three times as fast (2.74 s) |
| **The whole horn's turn**, reflections and all (the envelope's autocorrelation) | 6.700 Hz | the same reading of a horn at 7.2 Hz |
| **Doppler**: a 3 kHz sine's frequency (Hilbert) swings r·ω/c within 10%, sinusoidally, its peak a quarter turn before the level's | 2.498% against 2.455% (+1.8%), 99% of it at the rotor's rate, level 90 degrees after pitch | a 0.26 m horn read against 0.20 m's law; a horn pointing at its axis (level 269 degrees after); no Doppler |
| **Drum band**: its swing at 100 Hz 10 dB under 500 Hz's; its FM at 400 Hz under a fifth of the horn's at 3 kHz | 0.6 and 10.9 dB (10.3 apart); 0.30% against 2.50% (0.12) | the swing over the whole band, no split (9.0 and 11.2 dB); a drum with a horn's Doppler (2.14%) |
| **Crossover**, rotors aside | each branch 6 dB down at 798 and 802 Hz, -12.5 and +11.9 dB an octave, the sum flat to 0.000 dB | a crossover at 900 Hz |
| **Mono fold**: pink noise at tremolo, the worst third-octave deficit of (L + R) / 2 against L and R over 10 s, under 2 dB coincident | 0.15, 0.55, 1.10 and 1.76 dB at Width 25, 50, 75 and 100 | the spaced pair at Width 25 and 50 (4.19 and 2.78 dB); a pair with the right 1 ms late (19.8 dB) |
| **Clicks**, the core's rule (`core/tests/pieces/clicks.py`, above 15 kHz and 4 to 15 kHz), through switching, the brake, Mix, Width and Drive turned, on an organ chord and line | 0 over 10 runs | a step of 0.02 laid into the output, counted |
| **Every step** (Orbit's rule, the owner's of 1 Dec): every 5% of Speed, Mix, Width and Drive changes a sine and an organ chord by at least -50 dB of the dry | the least: Speed -9.7, Mix -30.7, Width -34.5, Drive -47.1 dB | a Drive law held still past half way |
| **The figure**: a sine's line turns more than 20 degrees at chorale and tremolo | 38 degrees (14.8 at Width 25, 44.4 at 100) | Width 0, and the brake: 0.0 and 0.1 degrees |
| **The headings** (section 6) | spinning, every preset's held note Breathing; braked, every one keeps its heading | the dry bank does not all read as moving |
| **Cost** at 48 kHz, one pair, the least of five reads of the process's own time | 0.33% of a core (spaced 0.35%) | the dearest way, spaced with the amp, 0.54% |

Five things the measures found on the way, each changed in the prototype:

- **The research's mono test misses a comb that moves.** Over 10 seconds and thirds of an octave,
  the spaced pair at Width 100 averaged 1.24 dB and passed; read every 85 ms, its 95th percentile
  is 2.78 dB against coincident's 2.07. The coincident pair loses level in mono only where its two
  microphones hear different levels, and that grows with their angle: at ±90 degrees it lost 3.1 dB,
  so Width's widest is ±60 degrees (1.76 dB).
- **A horn measure at 2 kHz counts the crossover.** At 2 kHz the drum's side still passes 17 dB
  down, unmoving, and the Doppler'd horn beats against it; at chorale that put a second bump in each
  turn and the count read 1.76 Hz for 0.80. The ramp is read at 4 kHz.
- **The drum's depth is set by the test.** At a floor of 0.35 (-9 dB) the drum's swing was 8.5 dB
  at 500 Hz alone, under the 10 dB the test needs over 100 Hz's; 0.25 gives 10.9. With the horn,
  whose share at 500 Hz through the 12 dB crossover is 11 dB down and Doppler'd, a single sine beats
  between the two and swings 20 dB and more; the drum's test is read on the drum.
- **An amp skipped at nought clicked when it came in**: its 12.5 samples of latency arrived with it.
  It runs whenever it is in, straight at nought.
- **The amp's clicks were a chord's, not aliasing.** At a gain of 18 the organ's chord tripped the
  click rule 438 times even braked, and about as often at eight times the rate: a hard-clipped five-note
  chord's intermodulation bursts above 15 kHz, which is the case the core's rule already sets aside
  for Harmonic tone's chords through its fold. A gain of 3 at the top holds the rule.

## 4. Where it sits in the rack

The study's brief asked whether it is a fixed stage before the movable Phaser, Chorus and Delay or
one of them, and what that does to the six orders. Since R3 (2 Dec) the question has gone: every
module goes anywhere under the Planes, and `kFxOrders` with its six orders is kept only for the
version-17 pass, the recorded runs and an old project's hand (`plane.h`). A new type changes none of
it. What it needs is what R4 gave every type:

- **A place**: an eighth `RackPlace` before `kRackPlaces` (`rack_places.h`), its code `ro`, its first
  instance `ro1`. A place's number is never stored, so the further instances' slots moving up by one
  breaks nothing saved; `kRackSlots` follows from it.
- **Where Add puts it** (`rackAddAt`, page and core): after the Delay and before the Reverb. An
  organ's speaker plays into the room, so the Reverb after it is the room around the cabinet; a Delay
  after it (a player's move) repeats the swirl. After the Reverb, its line says what every module's
  does there, *after the reverb: shapes its cloud*, and it then spins the room, which is a sound of
  its own.
- **Not one of the modules a new sound starts with.** Decision 1 of `free-rack.md` keeps today's
  seven, off, so that the face and the host's knobs stay; the Rotary comes in with *+ Add*. This is
  also the fit (section 9).
- **The costs**: `kRackTick`, `kRackPair`, `kRackFurtherTick`, `kRackFurtherPair` and `kRackCost`
  gain an entry each, measured by `core/tests/pieces/budget.py` as the others were (section 10).

## 5. The amp: not in the module

The research puts the classic overdrive in the Leslie's own power stage, before the crossover, and
two of its effects need that place: a chord's intermodulation, which the per-note Shaping stage
cannot make since it shapes each note alone, and a low note's harmonics sent up into the horn and
spun there. The prototype has it, and the listening page lets the owner hear it. It is left out of
the module for three reasons:

1. **What it costs.** It has to run whenever it might be used, straight at nought, or its latency
   comes and goes and clicks. That is 0.10% of a core at nought, a third as much again as the
   speaker's 0.33%, and 0.19% driven; with it the module is 0.43 to 0.52%, at or over the target.
2. **What the click rule leaves of it.** The rule holds up to a gain of 3 on the bank's loudest
   chord: a warm saturation, not the growl. The growl trips the rule as any hard-clipped chord does.
3. **The free rack already gives it its place.** A drive module above the Rotary is exactly an amp
   before the crossover; one module per job is what the rack's Add, Duplicate and Move are for, and
   such a drive would serve the Plane's Crush and anything else on the chord. The voice editor's
   proposal (7 Dec) puts the organ's own overdrive on the organ's side of the one editor; the owner
   may prefer it there.

If the owner wants it in the module after hearing it (question 5), it goes under the arrow as
*Drive*, not a destination, with its 12.5 samples reported to the host.

## 6. Honesty: it keeps a held chord moving

A turning rotor moves the sound for as long as it turns, as the Reverb does at its fullest and the
Delay at full. `honestytest.py`'s measure, read on each preset's held note through the prototype:

| | Settled presets' late movement | Breathing presets' |
|---|---|---|
| dry | 0.000 to 0.006 | 0.018 to 0.228 |
| braked | 0.000 to 0.006 | 0.018 to 0.259 |
| chorale | **0.050 to 0.154** | 0.060 to 0.415 |
| tremolo | **0.070 to 0.225** | 0.076 to 0.411 |

Settled's ceiling is 0.015 and Breathing's floor 0.019; nothing sounds after the key (RMS 0.0000).
So, spinning, every Settled preset reads as Breathing, at chorale too, and braked none changes (the prototype, outside the loop; in the instrument, see *As built*)
heading. The Reverb at its fullest is held to 0.10 late; the speaker at chorale is already about
there and at tremolo twice it. The design proposes no bound, because motion is the module's purpose
and the owner's rule of 17 Nov lets a module a preset does not contain take it under the other
heading. Three consequences:

- **The switch's start is chorale at Mix 100**: a speaker switched on spins, slowly. Starting braked
  would keep every preset's heading, but a Leslie switched on that does not turn is not what anyone
  presses for.
- **Its line says so.** While the rotors turn: *keeps a held chord moving*, as the Reverb's line
  does; braked: *braked, the horn parked*, information, not a warning.
- **A preset that ships with the speaker goes under Breathing.** It passes Breathing's rules as shipped:
  the movement is held and the speaker adds nothing after the key.

One reading worth knowing: Width 0 moves the measure more than Width 100 (0.31 against 0.15 on the
organ at tremolo), because the measure adds the channels' powers, and wide microphones trade power
between the channels where narrow ones swing both together.

## 7. The face

**Its line**: icon, *Rotary*, switch, what it is doing, then Mix and Speed. What it is doing is read
from the rotors themselves a few times a second (`paintRack`), from the core as the LFOs' dots are
(`Instrument::lfoLevels`; here a `rotorRates` or the like): *chorale*, *tremolo*, *speeding up, the
drum on its way*, *slowing, the drum still turning*, *braked*, and *keeps a held chord moving* while
anything turns. The line is one height whatever it says, as every line's words keep their box.

**Its switch** (`switchFx`, `fxKept`): off takes the Mix to nought and keeps it; on puts it back,
or with nothing kept starts at Mix 100, Speed 0 (`FX_MIX` gains the entry, `core/tests/pieces/starts.py`
holds it). A setup, host or code that moves the Mix switches it with it, as every module's does.
Speed, Width and the brake are outside the switch's view: off keeps them.

**Its knobs**: **Mix** (0 to 100, the dry pair against the speaker's) and **Speed** (0 chorale to
100 tremolo). Every 5% of each changes a sine and an organ chord by at least -50 dB of the dry: the
least steps measured were -30.7 and -9.7 dB. Mix between the ends sums the dry pair with a pair
delayed by a moving few samples, which is a moving comb, a flange under the swirl; a Leslie is all
speaker, so Mix is for blending one in, and its start is 100.

A **two-way switch for Speed**, as an organ has (a half-moon), was weighed: it is the player's
gesture and the knob's ends are it. One knob was chosen because it is one control on the line where
the switch and a knob would be two, a routing on it is the switch (a square LFO, the Envelope, the
mod wheel) as well as everything between, and a host's automation of it is one lane. What it costs:
a player who wants exactly the two speeds has to turn the knob to its ends, or route something to
it. Question 2 asks the owner.

**Under its arrow**: **Width** (0 to 100, the microphones from the front to ±60 degrees, 75 to start)
and **Brake** (a switch: both rotors coast to a stop where they are, so the horn is parked at some
angle, coloured but still; off, they spin back up to Speed). And a drawing, as the Plane's types
each draw theirs (`paintPlaneFigure`): the cabinet from above, the horn and the drum each at its
angle from the core, the microphones at their Width, so the drum lagging the horn is seen as well as
heard. **Spaced** microphones are not offered: they fail the mono test at Width 25 and 50 and only
pass at 100 on the 10-second average, which misses their moving comb. If the owner hears them as
better (question 3), they would go under the arrow with *not mono-safe* on the line, as Space's full
circle and Drift's Width do.

**Its modulation destinations**: **Speed** (the obvious one: a routing pushes the target, and the
rotors still follow with their inertia, so a square LFO is the half-moon switch and a slow one a
player easing between) and **Mix**, as every module's Mix is. Not **Width**: a source on it would
swing the mono fold between 0 and 1.76 dB, which is why Drift's Width is not a destination either.
Not the brake, which is a switch. Each destination changes the sound at every step (above).

**The hands** (G6, R4): the module's own state per hand is its place's bit in the upper hand's own
mask (`timeOwn` as was), its link a section of its own with B twins of Mix, Speed, Width and the brake
under `linksSettle`. Linked, the two hands' pairs go through one pair of rotors, so their figures swing
together; the upper hand's own has rotors of its own, with their own speed and inertia, so a split
can have the bass at chorale and the right hand at tremolo. The rotors' state is per instance and per
hand, made with the rack, as Space's swing is.

## 8. The picture

The rack acts on the drawn pair and the heard pair alike and the screen draws the end of the chain
(`free-rack.md`, section 7), so what the speaker does is drawn: Scan reads it and the Picture's
readings see it.

- **The figure swings.** Each channel's microphone hears the horn louder as it points its way, so a
  line (a sine played, both channels one signal) turns back and forth through 38 degrees at Width 75
  (15 at Width 25, 44 at 100), once a turn: slowly at chorale, a blur at tremolo where the trail
  holds several turns. A figure (the bank's pairs) keeps its shape and swings, breathing wider and
  narrower as the two channels' levels trade. The drum's throb is the figure's size pulsing. Braked,
  the line stays where it was (0.1 degrees).
- **Scan reads a moving figure**, so with Scan on the generator's wave changes with the rotors: the
  speaker acts on the loop as well as on the sound. This study measured the sound and the figure, not
  Scan's tables through the core; the build's first check should be Scan's table changing at the
  rotor's rate with the speaker on and not with it braked, with that as its null.
- **The Picture's pushes.** The first-made Rotary would be the Picture's to push, as decision 4 has
  it. One push is proposed for the owner's ear rather than built: **Memory onto Speed**. Memory is
  how far a held chord's figure repeats itself; pushing it onto Speed spins the rotors up as a chord
  holds still, which moves the figure, which lowers Memory: a loop that settles at a speed between,
  the opposite of a runaway. *Motion* onto Speed would be the runaway (more motion, faster, more
  motion), held only by Speed's top. Not measured; a question.

## 9. Fitting the tab

`fittest.py` requires the rack nobody grew - the base, every preset, today's seven with every
effect on - to fit unscrolled at every window it measures. A line is about 40 px, folded 28 px with
3 between while the tab is tight; with every effect on and the Plane open, the tallest Space &
Memory had 10 px to spare at 960x600 (`web/README.md`, 17 Nov). An eighth default line would be 31 px
over there. Since the Rotary comes in by *Add*, a rack with it is a grown rack, whose list may scroll
(R4), and the rack nobody grew is unchanged. The module's own line is a line like the Delay's: Mix
and Speed are two knobs, no more than the Delay's line holds; its rest (Width, Brake, the drawing)
is under the Space's rest's height. Nothing on the page was changed to measure this; the build's
`fittest.py` grown-rack case should include it open.

## 10. What the setup stores, and what the core needs

**Stored**, additive, no version bump: the rack's list naming an `ro<n>` instance, and that
instance's fields, `ro1.mix`, `ro1.speed`, `ro1.width`, `ro1.brake`, with B twins under
`linksSettle`, each written only away from its start. A code without them has no speaker, which is
every code today, so the rack nobody grew plays to the bit as it did and the golden recordings do
not move. As the first instance fields of a new type after version 17, they go in the face's map
beside the frozen one (`RACK_BINDINGS_SINCE`, `kRackFaceSince`), never in the 16 -> 17 pass's.

**The core** would need:

- `scope/rotary.h`, from the prototype: its settings, its state (the rotors and the geometry, ticked
  once a rack a sample), its lines (a pair's, stepped), made with the instance at the rate so nothing
  is allocated on the audio thread, and the warmed store R4 gave every type (`warmRack`).
- The rack's eighth place: `kRackCodes`, `rackAddAt` on both sides, `panel_controls.h`'s per-type
  table (`ro1-mix`, `ro1-speed`, `ro1-width`, `ro1-brake`), `SETUP_FIELDS` and `write_schema.py`, the
  morph's `MORPH_IDS` (Mix, Speed and Width walk; the brake does not, as menus do not).
- Two destinations, `gen.rotarySpeed` and the Mix's, numbered after today's slots
  (`GEN_SLOTS`, never renumbered).
- What the face reads: the rotors' rates and angles, for the line and the drawing.
- The governor's terms, measured: the prototype costs 0.33% of a core for one pair, most of it in
  the pair's work (the rotors and the geometry are worked out once every 32 samples), so its
  `kRackPair` will be large and its `kRackTick` small. In the instrument it runs on the heard and drawn pairs, and in a hand
  with its own rack twice that, so budget.py's worst passes will ask about four times the one pair.
- **No host parameter to begin with.** If one is wanted (a footswitch on Speed is the organist's
  habit), it goes after the last group so no index moves, as the amp's Attack and Release did. The
  mod wheel, which the instrument still learns, can be routed to Speed today.

Tests, when built: the measures above ported into `core/tests/pieces/rotary.py` with their nulls,
`racktest.py`'s Add of the new type, `fittest.py`'s grown rack with it open, `starts.py`'s start,
and the honesty reading of section 6 for whatever preset first ships with it.

## 11. Known limits of the prototype

- **One pair of rotors for both cabinets.** A stereo Leslie setup has two motors and drifts; one
  pair is the simpler and keeps the two channels' Doppler one, which is what keeps it mono-safe.
- **No cabinet tail**: the research's small-room FDN is left to the rack's Reverb, after it.
- **No wind noise, motor hum or belt slip.** Recordings of a real cabinet have them; this has
  none.
- **The horn's directivity is a cardioid over a floor**, not a measured pattern: the measured ones
  are behind a paywall and could only have been fitted, not used, under the owner's rule.
- **Its depth is a model choice.** The horn's swing (6 dB, and a lowpass to 2.5 kHz behind) and the
  drum's (12 dB) are set by ear and by the research's drum test, not by a measurement of a cabinet.

## 12. Questions for the owner

1. **The ramp**: does switching sound right, the horn there in a second and a half and the drum five
   or six seconds behind?
2. **Speed as one knob** on the line, chorale at nought to tremolo at 100, or a two-way switch?
3. **The blind round**: which speaker would you keep? Is the spaced pair (R) worth its mono fold?
4. **One input or two cabinets**: does the chord summed into one cabinet sound truer, or does keeping
   the figure matter more?
5. **The amp**: in the module, under the arrow, or a drive module of its own that you put above it?
6. **The brake**: keep it, or drop it?
7. **The Picture's push**: Memory onto Speed (a held chord spins the rotors up until it moves), or no
   push?
8. **Its sound for any voice**: the pad and the piano on the page (section 4) - is a rotary speaker
   a sound you would put on those, or is it the organ's alone?

## The owner's answers, 8 Dec

Heard on the listening page the same day; the study goes to the build.

1. **The ramp is right.** Nothing sounded off; the rotors' constants stay as section 1 has them.
2. **Speed is one knob**, chorale at nought to tremolo at 100, on the line after Mix.
3. **No preference in the blind round.** All five sounded similar and good - P (less the drum), Q and S
   (the whole, coincident), R (spaced) and T (less the reflections) - so the whole model is built,
   coincident, and **no spaced option**.
4. **Two cabinets on one pair of rotors**, as the prototype has it.
5. **The amp is not in the module.** The free rack has no drive or shaping module to put before the
   speaker: its types are the Plane (Spin, Orbit, Crush and the older setups' Custom), Space, the EQ,
   the Phaser, the Chorus, the Delay and the Reverb, and Crush is a bit depth rather than a drive, while
   Custom's folds are kept only for older setups. So the amp is left out and **a drive module is a
   follow-up**, not part of this build.
6. **The Brake stays**, under the arrow.
7. **No built-in Picture push.** Speed and Mix are modulation destinations, Width is not. Memory onto
   Speed is a routing a player can make; the build measures that it settles if that is cheap to do.
8. **For any sound**, not the organ's alone: the owner could see using it on sounds that are not an
   organ.

## As built (8 Dec)

The module is in the core (`core/include/scope/rotary.h`) and on the face, as section 7 has it with the owner's
answers above: the eighth type of the rack, code `ro`, added by *+ Add* after the Delay
and before the Reverb and never one of a new sound's modules (`kRackToday`, seven, beside `kRackPlaces`, now
eight). What went into it, and what could have gone the other way:

- **The port is the prototype to the bit.** `core/tests/tools/rotary_cpp` runs the core's speaker with the
  prototype's command line, and `core/tests/pieces/rotary.py` holds the two equal on noise with the speed
  switched and the brake. The rate's constants and the lowpass's table moved out of the instance's state into
  a `RotaryConst` the rack makes once, because a module the hands share is copied from the lower hand's state
  to the upper's every sample, and a table in the state made that copy half a kilobyte.
- **Today's seven and the eighth.** Every table the type count sizes gained the Rotary's row; the places that
  meant "the rack a new sound starts with" (the Rack's first order, the brain's rack, the matrix's default
  instances, a test tool's order) say `kRackToday`. An eighth place moves every further module's slot up by
  one (four of the generator's slots); a slot is never stored, so nothing saved changes.
- **Its destinations are the first born after 17.** The face names a first-made module's destinations by
  today's names (`gen.echo`) through a frozen map, which no new name may enter. `gen.rotaryMix` and
  `gen.rotarySpeed` sit in a map beside it, `kRackDestSince` and the page's `RACK_DEST_SINCE`, read by the
  face and by the instrument's routings and never by the 16 -> 17 pass, as `kRackFaceSince` is for fields.
- **The face reads the rotors from the core.** Four numbers appended last to the readings (the site's
  `brain_readings`, the plugin's `lfos.bin`, `Instrument::rotorsServed`): the horn's and drum's rates and
  angles. The line's words and the drawing come from them, so a routing on Speed, the rotors' weight and the
  brake are all in what the face says; the page works none of it out.
- **The amp is out**, and no drive module exists to put above it (the owner's answer 5): a follow-up.
- **Costs** are the governor's measured terms (rack_places.h), as section 10 asked.
- **Braked is still, but the loop is not always.** The study measured the prototype outside the instrument, where
  the brake left every preset's heading alone. In the instrument, with Scan reading the figure, a braked Rotary
  colours the figure Scan reads, and on the Drawbar organ (Scan 14) the loop then never settles: late movement
  0.0225 against Settled's ceiling of 0.015, where the dry organ reads 0.0029. With the loop open (Scan at nought)
  the braked speaker moves no held note of the bank more than dry (`pieces/rotary.py` holds that, its null the
  speaker spinning). So the brake is the speaker standing still, not a promise about the loop; under the owner's
  rule of 17 Nov a module a preset does not contain may take it under the other heading. The line says
  *braked, the horn parked*, and makes no claim about the heading.
