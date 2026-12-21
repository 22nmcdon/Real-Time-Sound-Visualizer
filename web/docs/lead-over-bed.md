# A lead over a bed

A design study, 5 Dec. Nothing here is built, no preset changed and nothing under `core/`
moved. The listening page is `web/docs/listening/lead-over-bed/index.html`; its scripts, the
three piano prototypes and their numbers are beside it (its README says how to run them).

## What the owner found

Their jazz app's piano and this synth were on one MIDI input by accident. The synth played an
ambient bed, the piano a stable lead over it, and it was their favourite sound from the
instrument so far: *"the best part of this is that the header sound is very stable and
unaffected by the image, while the ambient effect is."* Their bed:

    {"v":17,"shape":"sine","oscScan":60,"amp":40,"cycles":"","atk":30,"dec":600,"sus":80,"rel":800,
     "display":"xy","persistence":"0.12","timebase":3,"midiMode":"poly","soundWidth":100,
     "pictureAmount":0,"dl1.mix":35,"ch1.mix":30,"ph1.mix":44,"rv1.mix":15,"sp1.width":150,
     "sp1.turn":45,"sp1.swing":200,"sp1.offset":200}

What moves the bed is Scan at 60: its wave is read off its own figure, and Space's swing and
offset keep turning that figure, so what is read keeps changing. The Picture amount is nought;
nothing is pushed. They asked for three things: layers, each of which can be told whether the
picture acts on it, without setting up two hands section by section; a preset of this kind;
and a piano that is good, which theirs is and Felt piano is not, and which *"probably wouldn't
really read the image"*. No sampled sound ships: the piano has to be made by the core.

**Does it act on the loop?** (`making-it-one-instrument.md`'s first rule.) The bed is the loop
at work: you play, the beam draws, the phosphor remembers, Scan reads it, you hear it. The lead
is ink the loop does not read - it is drawn, so nothing is heard that is not on the screen, and
it is what the owner heard the loop *against*: the contrast is what made the bed's movement
audible as movement rather than as an unsteady instrument. One menu that exists today turns the
lead into the loop's ink too (the bed reading both figures, part c), measured below. So the
lead is on an arrow (the beam draws), and the design keeps the way onto the next one open.

## (a) Layering made easy

### What a layer is today

There is no separate idea of a layer: there are two **hands**, and *Two hands* on the
Keyboard band with **Layer** (`layers: "layer"`) has both sound every note. Each hand's sound
is the setup's fields for the lower hand and their twins for the upper (`bShape`, `bAtk`,
`bVcfCut` and the rest; a rack module's as its instance fields with `.b`, `dl1.mix.b`). Links
are never stored (`linksSettle`, page and core): a section is the upper hand's own exactly where
the setup gives a twin that differs, or a routing on it has its own upper depth. The picture is
per hand already - `bPictureAmount`, `bScan`, `bScanStrike`, how it responds - and so is what
each hand's Scan reads (`scanReadsA`, `scanReadsB`: its own figure, the other's, or both) and
whose picture moves it (`pictureMovesA`, `pictureMovesB`). With Layer and the pair drawn
*each*, each hand draws its own figure in its own ink.

### Are the per-hand Scan and Picture amount enough?

**For the sound, yes**, and the study proves it in the core rather than assuming it
(`layer_check.py`, `study.py`). With the owner's bed in the lower hand and Felt piano in the
upper at Scan and Picture amount nought, its ambience off:

- the upper hand alone (the lower muted) is Felt piano alone, unread, **to the bit**;
- the lower hand alone is the owner's bed alone, to the bit;
- the pair together, before the limiter, is the bed plus the piano to **-142 dB** of the bed's
  power - float rounding. The lead is not read and the bed does not hear it. The check's null:
  the same sum with the solo piano an octave up is +8 dB, so the measure can fail.

So nothing in the engine is missing. **What is missing is the face**, three ways:

1. **No way to put a whole sound into one hand.** The only route is section by section.
2. **No one place that says whether a hand reads the picture.** It is three values (Amount,
   Scan, Strike) behind a hand's link on the Picture section, and Scan alone decides the owner's
   case.
3. **One trap found on the way:** a rack module's upper-hand fields (`dl1.mix.b`) are read only
   while `bPlane` is on, a field named for the Plane that gates the whole rack's upper hand
   (`restore.h`, `rackOwn`). The study's first in-core render set every `.b` field and played
   the bed's delay, chorus and swing on the piano. The page's snapshot writes it whenever the
   upper hand owns any module, so a code made on the face carries it and a player never meets
   it; anything that writes twins itself (below) must set it too.

### The owner's case, counted

Starting from their bed loaded, to get Felt piano as an unread lead over it in one instrument,
the setup has to change in **39 fields** (`results.json`, `edits_today`). On today's face:

| Step | Actions |
|---|---|
| *Two hands*, then *Layer* | 2 |
| *Editing: Upper* | 1 |
| Unlink: Generator, Amp envelope, Voice filter, the Picture, Space, the EQ, Phaser, Chorus, Delay, Reverb | 10 |
| Generator: Shape, Level | 3 |
| Amp envelope: Attack, Decay, Sustain, Release | 4 |
| Voice filter: type, Cutoff, Track, Env amount, Velocity, and its envelope's four | 9 |
| Picture: Scan to nought, Strike | 2 |
| Space, Phaser, Delay and Reverb off in the upper hand | 4 |
| Chorus: Mix, Rate, Depth | 3 |
| EQ: on, Low and its frequency, High and its frequency, the low cut and its frequency | 7 |
| **Total** | **45**, each value typed or dragged to a number read off the other preset first |

The last clause is the real cost: there is no way to *see* Felt piano's values while editing
the bed, so the player loads Felt piano, writes down twenty-odd numbers, loads the bed and types
them back. **Proposed: 4** - Browse, the piano's card, *Load into Upper*, and the upper hand's
*reads the picture* switch off (or 3, when the piano preset already reads nothing).

### What was considered

**1. Load into Lower / Upper (proposed).** In the preset browser, beside *Load*: *Load into
Lower* and *Load into Upper*. It writes the preset's one-hand fields into that hand as its
twins, by the table restore already reads (`{ "oscScan", "bScan" }` and the rest, `restore.h`),
and the preset's rack modules as their `.b` fields with `bPlane` on; it leaves everything the
hands share as it stands (Frequency, Phase, Glide, Interval, Tuning, the Keyboard's mode, the
rack's order, the screen); and it turns *Two hands* on as Layer if it was off. Links then come
out right by themselves: `linksSettle` unlinks every section the preset differs in, so there is
nothing new about links to store or explain. One step of undo.

- *Into Lower* first pins the upper hand: wherever the upper has no twin of its own, it is
  given the lower's current value as one, so loading a new bed does not drag the lead with it.
- A two-handed preset (a split under either heading) offers only *Load*: which of its hands
  would go where is a question with no good answer.
- **Known limits, said where a player meets them:** the LFOs and the Envelope card are shared
  by both hands, so *Load into* keeps the current ones and brings the preset's routings with
  their depths on that hand only (`amountB`, `modB`); a preset whose sound rests on its own LFO
  shape sounds different loaded into a hand, and the browser's line under the button says so
  for such presets. The morph walks one hand's sliders as it does today.
- Cost: no stored field, no version, no decode pass. A setup made this way is an ordinary
  two-hand code that today's core already plays (that is how the study rendered it).

**2. A switch per hand: does the picture act on it (proposed, with 1).** In the header, after
each hand's name and its speaker (23 Nov's mute): a second small mark, an eye, that says
whether that hand reads the picture. It is the mute's grammar - the speaker is *heard or not*,
the eye *read or not* - in the one place the hands are named. It is **a view over values, not a
field**, as a rack module's switch is (`switchFx`, `fxKept`): off takes the hand's Scan and its
Picture amount to nought and keeps them; on puts them back; with nothing kept, on is a start
(Scan 40, the Picture amount left at nought: Scan is what the owner's bed uses, and the push is
a stronger, different thing). So a setup, a preset, a code or a host that moves either value
moves the eye with it, and nothing stored changes. Two steps, each a different sound whenever
the hand reads anything (the house rule). Shown only with Two hands on, as the speakers are.
The alternative, a row on the Picture section's *Advanced*, was rejected for being where the
owner would not look: they described a layer as "affected by the visual or not", which is a
property of the hand, not of the picture.

**3. The links' defaults.** Not wrong, and not stored, so there is nothing to change: *Same in
both* is right for a split (two halves of one sound) and right on switching to Layer from
nothing (it starts as a doubling, and the first edit says which hand). What made the owner's
case cumbersome was writing twenty values twice, which *Load into* removes; with it, the links
are whatever the loaded preset makes them.

**4. More than two layers.** Rejected for now. The owner's sound is two; a third hand
multiplies the voice budget, adds a third figure to the screen and a third twin of every
field, and nothing found needs it. If it is wanted later, the hand would become a list (the
`layers` field has stopped having one answer - CLAUDE.md's rule) with a version pass, and that
is a design of its own.

**5. A "lead" voice outside the hands** (a piano slot that skips the rack and the picture).
Rejected: a third voice path, beside two hands that already do it to the bit.

### One interaction the accident did not have

The instrument has one output limiter over both hands. On the study's phrase it turns the
layered pair down by up to **4.3 dB** (`results.json`, `limiter_db`), so a loud lead ducks the
bed - something the owner's two instruments, each with its own output, did not do. A preset can
set its levels for headroom (the proposed preset would), and that is the first build's answer;
a limiter per hand is a larger change for a later question.

## (b) A modelled piano that is good

### Why Felt piano loses, measured

`measures.py` holds each piano to the piano's laws on single notes (each measure null-tested:
a harmonic sum must read as unstretched, a stiff one as stretched, a steady tone as not
decaying). Felt piano is a triangle through a low pass, and every number says so:

- **Hollow.** A triangle has odd harmonics only: Felt piano's second partial is 31 to 36 dB
  under its first and its fourth 87 to 99 dB under. A struck string's even partials are as
  strong as its odd ones (only the strike point's multiples are weak).
- **An organ that fades to a plateau.** Held, it falls 7 to 9 dB a second for a second and then
  not at all (0.0 dB a second from 2 to 4 s): its amp envelope sustains at 30. A piano note
  never stops dying.
- **No stretch.** Its partials sit at exact multiples; a piano's run sharp (B, below), which is
  much of why a piano sounds like a piano and a chord on it shimmers.
- **Barely brighter when struck harder:** its spectral centroid at middle C is 263 Hz soft and
  263 Hz hard. A piano's rises by about a third.

### The methods

- **Additive with measured partials** (analysis and resynthesis of recordings, which the
  overview below surveys): the most accurate, and the tables are a recording by another name, which
  the owner's rule excludes. The study uses the same structure fed by **laws** instead.
- **Modal synthesis** (Adrien; the modal-based string of Bank's thesis): each string partial a
  decaying resonator, struck by the hammer's force. The core already has the resonator.
- **Digital waveguides** (Smith; Van Duyne and Smith's stiff string; Rauhala and Välimäki's
  dispersion filters; Bank, Avanzini, Borin, De Poli, Fontana and Rocchesso's overview): a string as a delay loop with a dispersion filter for stiffness
  and a loss filter. Very cheap per voice; tuning a stiff loop needs its dispersion fitted per
  key, and a pitch that moves changes the loop's length.
- **Commuted synthesis** (Smith and Van Duyne): the soundboard's impulse
  response folded into the excitation. Excellent, and the response is a recording of a real
  soundboard - excluded by the same rule. Our soundboard is a fixed bank of resonances instead.
- **Finite differences** (Chabassier, Chaigne and Joly; Bensa, Bilbao, Kronland-Martinet and
  Smith; Bilbao's book): the string, hammer and board
  solved as physics. The best there is and far beyond a voice budget.
- Modartt's Pianoteq is the product that shows modelling can be good enough to play.

### What the core already has

Orbit's mode is the Mathews and Smith phasor filter - a complex one-pole that is exactly modal
synthesis's resonator, stable however fast its frequency moves (`scope/orbit.h`). Orbit's
Mallet is a struck burst fed into modes. The voices keep per-voice state taken from spares (the
noise's `nz`, `NoteState`), so a voice allocates nothing in a block; Mseg gives a damper its
release; the voice filter, the EQ and the Reverb are there. What is missing is the piano's
laws: inharmonic partials by key, a decay per partial, two or three slightly detuned unison
strings, a hammer whose spectrum follows velocity, dampers that stop above F6, and a soundboard.

### Three prototypes

All three in `piano.h` (study-only), on the same laws from the literature, none fitted to any
recording: B from about 1e-4 in the wound bass rising two decades to the top (Fletcher,
Blackham and Stratton); a felt hammer whose contact shortens with velocity and up the keyboard
(Hall; Askenfelt and Jansson; Stulov); the strike at about an eighth of the string; a two-stage
decay from mistuned unisons (Weinreich); a partial's loss rising with the square of its
frequency (Chaigne and Askenfelt; Bank).

- **A, Modal strings.** Decaying partials a note, two components each (the unison's fast
  in-phase motion and its slow out-of-phase one, a cent apart).
- **B, Modal strings and soundboard.** A, with a third string above the bass, the hammer's
  thump on the board, and the board itself: ten fixed resonances, 92 Hz to 2.7 kHz, under
  every note.
- **C, Waveguide strings.** Two delay-loop strings a note, six allpasses of dispersion fitted
  per key to the stiff string's first six partials, a loss filter, coupled through a shared
  bridge so the two-stage decay *happens* rather than being written in; struck by a pulse at an
  eighth of the string, heard through B's soundboard.

| At middle C, struck at 100 | Felt piano | A | B | C |
|---|---|---|---|---|
| Second partial, dB under the first | 36 | +0.6 over | 2.4 | +2.7 over |
| Eighth partial's stretch, cents | 0 | 28 | 30 | 27 |
| Fall in the first second, dB/s | 7.5 | 16 | 20 | 17 |
| Fall from 2 to 4 s, dB/s | 0.0 | 5.8 | 6.1 | 9.9 |
| Centroid soft / hard, Hz | 263 / 263 | 579 / 783 | 571 / 765 | 531 / 686 |
| Work per voice, per cent of a core | (core) | 0.18 | 0.42 | 0.15 |

All three have the two-stage decay (a steep first second and a slow tail), the stretch, the
even partials and a brighter strike. The work is per voice-second at 48 kHz, from the study's
render of sixteen held notes, the soundboard included in B and C; Felt piano is the core's
ordinary voice. (A first measurement put A at twelve per cent of a core: `std::complex`'s
checked multiply and partials left to decay into the denormals. Both are fixed in the
prototype and both matter in the core: a bank would be a fixed array with a quiet partial
skipped.)

### What is proposed

**Build B's shape as a Shape**, with C kept as the alternative if the owner hears it as the
better piano. Reasons, beside whatever the ears say:

- **It follows pitch for nothing.** A modal bank's rotation is multiplied by the voice's
  frequency each sample, so glide, vibrato, the wheel, the quantiser and the picture's own
  pitch push all move it cleanly, as Orbit's modes do. A waveguide's loop length is the pitch:
  moving it means interpolating a delay, which smears and clicks, and its dispersion fit is per
  pitch.
- **Every law is a line.** B's stretch, decay, strike and board are each one function of the key
  and velocity, so a check can hold each by its own numbers (`core/tests/pieces/`), the way the
  core's other pieces are held.
- **It is Orbit's arithmetic**, a phasor bank, so its numerics are already known in the core.

The smallest piece: **`scope/piano.h`, and `Shape::Piano` (`"piano"`) in the Generator's
Shape menu.** Each Poly voice holds a piano string set from spares, made with the generator as
`spareNotes` are: up to 48 partials of two components (three above the bass), per-key tables
built once (B, T60, the strike point), the damper on note-off from F6 down. One soundboard per
hand on the hand's sum. Mono and Dyad strike at each start of the amp envelope's attack
(`Mseg::starts`), as Orbit's Mallet does. The shape's line in the Wave band holds **one knob,
Hammer** - soft felt to hard, the contact time's scale and the thump with it - which changes the
spectrum on every key at every step (a check over every 5 per cent on C2, C4 and C6, a sine of
the house rule's kind having no meaning for a struck string). No second knob until one is
missed: a Unison detune was considered and left out, since at nought it still changes only the
beat, which the ear hears as a different instrument rather than a setting.

How the picture meets it, if a player turns Scan up on a piano: Scan mixes a read table into
the wave; on a piano voice its share should follow the strings' own energy, so a read piano
still dies away instead of growing a sustained scanned tone under it. That is a line in the
voice loop, decided in the build.

The governor counts a piano voice at its measured cost (`kPianoCost`, as `kSpinCost`), and the
Picture's pushes reach it as they reach any shape.

## (c) The picture's part

**The bed reads its own figure; the lead is drawn and not read.** Measured on the study's
phrase, before the limiter (`results.json`, `reads`), what the lead does to the bed by what the
bed's Scan reads:

| The bed reads | The lead's effect on the bed |
|---|---|
| Its own figure (`scanReadsA: "A"`, today's default) | -142 dB: none, float rounding |
| Both figures, averaged | -7.4 dB: the bed answers every chord of the lead |
| The lead's figure | -4.0 dB: the bed is the lead's figure, read |

The owner's accident was the first row - the piano was not in the instrument at all - and
their words were that the bed is "affected by the image" and the lead is not. So the default is
the bed's own figure, which is today's default and needs no change. *Both* is a real and
different sound (the listening page has it), the lead playing the bed through the screen; it
is one menu today (*Reads* on the Picture's Advanced), and a preset could choose it.

**What the screen draws:** both figures, each in its hand's ink, as Layer draws them today
(`layerPair: "each"`): nothing heard that is not drawn. The lead's figure is the steady one; a
modelled piano's stretched partials make even a single held note's figure turn slowly, so it is
alive without moving anything. Enlarge's *Which hands* already hides either for a player who
wants only the bed's.

## A preset

*Piano over the bed*, under **Breathing**: the bed moves while a chord is held and stops when
it is let go, which is what Breathing measures, and the lead is the still thing over it. It
would be the bank's first two-hand Layer preset (the others are splits). It waits for the piano
piece: with Felt piano in it, it would ship the sound the owner said was worse than their app's.

## Order of building, if taken

1. *Load into Lower / Upper*, and the eye beside each hand's speaker. Face only: no field.
2. The piano piece, B's shape, held by its own pieces; a Settled piano preset if the owner
   wants one alone (question 3).
3. *Piano over the bed* under Breathing, written by `write_presets.py`, measured by
   `honestytest.py`.

## Questions for the owner

1. **Which piano?** Listen to A, B and C on the page. *Recommended: B*, unless C is clearly
   better to your ear: B follows pitch moves cleanly and every part of it can be checked.
2. **Where does "reads the picture" live?** *Recommended: an eye beside each hand's speaker in
   the header*, a view over that hand's Scan and Picture amount. The alternative is a row in
   the Picture section's Advanced.
3. **Is a piano that reads nothing a preset on its own?** Breathing and Settled both describe
   what the loop does; a piano at Scan nought does neither, and `honestytest.py` would fail it
   under both. *Recommended: ship it only inside Piano over the bed*, and let a player *Load
   into* a hand from it; a piano alone under Settled would read a little (Scan about 15, its
   strike answering each key) to belong there.
4. **Should the bed answer the lead?** *Recommended: no by default* (the bed reads its own
   figure, as in your accident), with *both* left one menu away.
5. **The shared limiter** ducks the bed under a loud lead by up to 4.3 dB on the study's phrase.
   *Recommended: leave it, and set the preset's levels for headroom*; a limiter per hand only if
   you hear the ducking.

## Round 2 of the piano

7 Dec. A study again: nothing under `core/` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano2/index.html`; the model is `piano2/piano2.h`, which
includes round 1's `piano.h` and keeps its laws (stretch, decay, strike point, the loss and
dispersion fits), so what differs from round 1's C is only what is named here.

### What the owner heard in round 1

None of A, B or C sounds like a real piano; **C, the waveguide strings, had the best sound**, and
is the one to refine (B's engineering advantage, that a modal bank follows pitch moves for
nothing, matters less on a piano). Their diagnosis: *"it sounds like it is trying to emulate a
plucked string not a hammered string, and a piano uses the strings in parallel for each note not
one or two, it also has all of the other strings in the piano as small quiet harmonics that might
resonate etc. though that isn't nearly as important as the main sound."* Round 2 takes the three
in that order.

### 1. Hammered, not plucked

Round 1's C added a fixed raised cosine at an eighth of the string. Whatever the string did, the
same force went in, which is what a pluck is. Round 2's hammer is a mass on a felt spring: the
string is split at the strike point into a short stretch to the agraffe and a long one to the
bridge (two delay lines and a third back from the bridge), and at every sample the force is
solved from how far the felt is squeezed between the moving hammer and the moving string, the
string answering the force at once (the hammer stepped by symplectic Euler, each string's force
by Newton on a convex function, which approaches its root from above in a few steps). So contact
ends when the string throws the hammer off, the wave back from the agraffe meets the felt while
it is still on (the strike point's comb is shaped by the contact, not fixed), and the hammer can
come back for a second contact. Three felts, tried one at a time on the same strings:

- **Power law**, F = K d^p (Chaigne and Askenfelt): hammer mass, K and p through their values for
  C2, C4 and C7, carried on in log at the ends.
- **Hunt and Crossley**, F = K d^p (1 + mu d'), mu 0.2 s/m: the felt loses energy as it is
  squeezed fast.
- **Stulov's hereditary felt**, F = Q0 [d^p - (eps/tau0) int d^p e^-(t-s)/tau0 ds], eps 0.8,
  tau0 10 us, Q0 (1 - eps) = K: a slow squeeze meets Chaigne's felt, a fast one a stiffer one,
  and the felt does not give back what it took (integrated exactly over each sample).

And, to tell the hammer from the strings, **round 1's pulse into round 2's strings**. The hammer's
speed runs from 0.3 m/s at velocity 0 to 5.4 at 127, a constant ratio a step. K is the felt
against one string; a unison's strings each meet a strip of the face, a third (or a half) of it.
(Dividing it by a half power or not at all was tried: the top's darkness, below, is the strings'
loss, not this.)

| Middle C, struck 30 / 80 / 120 | Round 1's pulse | Power law | Hunt-Crossley | Stulov |
|---|---|---|---|---|
| Contact, ms | 1.35 / 0.96 / 0.65 | 1.71 / 1.27 / 1.08 | 1.73 / 1.29 / 1.10 | 1.65 / 1.21 / 1.00 |
| Force shape, soft against hard (1 is one shape) | 1.000 | 0.934 | 0.934 | 0.954 |
| Hammer's speed kept on leaving (at 80): C2, C4, C7 | - | 0.36, 0.72, 1.00 | 0.32, 0.69, 0.88 | 0.32, 0.66, 0.72 |
| Partials 6-12 against 1-3, hard less soft: C2, C4, C6, dB | 4.9, 23.4, 34.8 | 3.4, 9.5, 29.8 | 3.3, 8.0, 30.3 | 3.6, 8.4, 30.1 |

Across the keyboard every hammer's contact shortens with velocity at every key (C2 2.8 to 1.3 ms,
C7 0.9 to 0.4) and from C3 up the keyboard, and every bass key's is longer than every key's from
C4 up; at C2 struck hard a second contact follows the first.

What the numbers say, since I cannot listen:

- **The step that matters is from the pulse to any hammer.** The pulse is one shape stretched at
  every velocity (its correlation 1.000, the measure's null); every hammer's force changes shape,
  with a notch at middle C where the agraffe's wave arrives.
- **Round 1's pulse brightened too much at middle C, by fiat.** Its contact law shortened 2.7
  times from soft to hard; a real hammer on a real string shortens only 1.6 times there, because
  the string throws it off whatever the felt does, so the hammer brightens middle C by 8 to 10 dB
  (partials 6-12 against 1-3) where the pulse did by 23. In the treble it is the other way round
  and both brighten by about 30. This may be part of what sounded plucked: a pluck's brightness
  follows how hard it is plucked; a hammer's follows the string.
- **The three felts measure alike**: within a decibel on every partial and 5 per cent on contact.
  Where they differ is what the felt keeps: the power law gives back all it takes, so a C7 hammer
  leaves at its full speed; Hunt and Crossley keep a little, Stulov the most (0.72), which is what
  felt measured does. Of the three, Stulov's is the one I would choose, on that and at the
  same cost.

**A fourth, fitted to the owner's research** (`piano2/research.md`, which arrived during the
round). It says to choose one hammer-mass source and fit the felt to measured contact times:
about 4 ms in the bass, 2 ms at middle C forte and under 1 ms at the top, varying about 20 per
cent either way from piano to fortissimo at middle C (Askenfelt and Jansson). The three above
touch for about half that. *Fitted* is Stulov's law on PASP's hammer masses (about 11 g in the
bass to 5 g at the top, two to three times Chaigne and Askenfelt's: an equivalent mass against a
weighed head), a speed of 0.5 to 6 m/s, and the felt's stiffness bisected key by key until a
strike at 100 touches for the target (`fit_hammer.py`, `fit_table.h`; all thirteen keys within 2
per cent).

| Struck 30 / 80 / 120 | C2 | C4 | C6 | C7 |
|---|---|---|---|---|
| Contact, ms | 5.5 / 4.3 / 3.8 | 2.85 / 2.19 / 1.85 | 1.98 / 1.33 / 1.04 | 1.79 / 1.08 / 0.75 |

Middle C's contact moves +30 and -16 per cent around mezzo, near the measured 20. Partials 6-12
against 1-3 now rise 12 dB at C2 and 13 at C4 from soft to hard (the literature felts: 3 and 8 to
10), so the bass brightens with force as a real one does. The cost is that it is darker: middle
C's centroid is 330 Hz soft and 430 hard, against 540 and 700 for Stulov's on the lighter hammer
and 530 and 690 for round 1's C, and its third partial sits 19 dB under the first. A 2 ms contact
on a 3.8 ms period low-passes hard, which the research itself predicts. coopiano's steeper felt
(p from 2.85 to 3.7), refitted to the same contacts, was tried: middle C's third partial came up
7 dB, but its contact then swung +39 and -18 per cent, and C6 went darker, so the fit keeps
Chaigne and Askenfelt's exponents. **Fitted is the one I would choose**, because it is held to
measurement rather than to a guess. If it sounds dull to the owner, Stulov's on the lighter
hammer is the brighter answer. *Full* is built on Fitted.

### 2. Strings in parallel

**One string a note from A0 to F#1, two from G1 to C3, three from C#3 up** - the ten, eighteen and
sixty that HyperPhysics gives for a grand. Makes differ. An Acoustics Today article describes one
with ten and fifteen. coopiano uses one below MIDI 31 and two below 41. The research's Steinway D
figure is 8 single, 5 double and 7 wound triple; it comes from a forum post, is unverified, and
could not be checked against Conklin (1996) here. Each string is a little out of tune with its neighbours (within about a
cent, a fixed scatter by key), all end on one bridge, and the bridge's admittance is set so the
unison's in-phase motion loses what round 1's did (three times the aftersound's rate more), now
shared by however many strings there are. The out-of-phase motion does not move the bridge, so
it lingers, and the mistuning turns it slowly back into motion the bridge hears: the aftersound
comes from the coupling (Weinreich). The hammer is never level with all three: each string meets
the felt a few hundredths of a millimetre apart, which puts energy into the out-of-phase motion
from the first moment. A lone bass string has two polarisations, the vertical one the hammer
drives and the bridge loses through, and a horizontal one struck half as hard and heard 10 dB
under, losing a third as much - a lone string's own double decay (Weinreich again); its vertical
loses five times the aftersound's rate rather than three, or its knee came after the eighth
second.

| Key | A0 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|
| Strings | 1 | 2 | 2 | 3 | 3 | 3 | 3 |
| Fall in the first second / from 3 to 7.5 s, dB/s | 5.8 / 3.4 | 7.6 / 1.7 | 11.4 / 2.9 | 22.1 / 4.2 | 39.1 / 9.1 | 21.4 / 16.0 | 29.7 / 7.5 |

Two stages at every key but C6, where both stages are steep (struck at 90, the fitted hammer). A three-string
note also beats - a cent apart is a beat every seven seconds at middle C - which is the shimmer of
a held unison and is why the measure reads the whole note, not the fundamental's band.

### 3. The rest of the piano (*Full*)

- **Sympathetic strings**: one plain loop a key (its loss and a fractional allpass, no
  stiffness), driven by the force on the bridge from every voice and heard through it, one-way
  (back into the voices it would be a few per cent, and one-way cannot run away). Undamped above
  F6 always, every key with the pedal down, less the keys sounding. After a C major chord struck
  and damped, the top strings leave a tail 31 dB under the strike where there was none. With the
  pedal down they add a tenth of a decibel to the held notes' own tail, a halo far quieter than the
  research's coopiano-against-Pianoteq comparison suggests a piano has. The coupling was set on the
  literature hammers, where the tail sat 39 dB under. A first try left it 29 dB under, too loud for
  a chord a real piano damps. The research recommends a shared bank of 8 to 16 partials a key, which
  is the next form of this.
- **Phantom partials** in the bass (Conklin; Bank and Sujbert): the square of the bridge force,
  without its DC, flat and through a resonance at sixteen times the fundamental, fading out by
  G#3 as coopiano's do (the research). At C2 struck hard they are 27 dB under the note, and they
  grow 32.9 dB from 40 to 120 where the note grows 16.0: twice, as a product of the string's motion
  must (the measure's null, a part linear in the note, grows once and fails).
- **The knock** of the key meeting the keybed and the blow reaching the board (round 1's B's
  thump, after Askenfelt's transient components), by the hammer's speed squared, louder low,
  **timed by velocity** (Goebl, Bresin and Galembo, via the research). It comes 12 ms after the
  hammer meets the string at 1 m/s and 3 ms before it at 5 m/s, so at forte the voice holds its
  strike back by as much.
- **The damper landing** over about 40 ms, the felt taking the top first, with a soft low knock.
  (This ramp is in all the round-2 strings; the knock only in *Full*.)
- **A board of 32 resonances**, round 1's ten and twenty-two more up to about 4.5 kHz.

### What it costs

Per voice, sixteen notes held ten seconds at 48 kHz, as round 1 measured: **0.27 to 0.31 per cent
of a core** for every hammer, against round 1's C at 0.15. The difference is the third string. The
hammer costs nothing measurable, since it acts for a few milliseconds and is then gone, as the
research predicted. *Full* is 0.31 a voice (the phantoms and the knock). The sympathetic strings
are a hand's, not a voice's: **0.75 per cent of a core with the pedal up** (the twenty above F6)
and **2.5 with it down** (all but the sounding ones). Each plain string costs about two-thirds of
a voice's string. For scale, faust-coopiano reports 2.0 per cent a voice natively and 10 to 38 for
its shared body. If the sympathetic cost matters, Bank, Zambon and Fontana's modal bank (a few
resonators a string) is the way down.

### Pitch moves, for C

A waveguide's pitch is its loop's length, so bends, glide and the picture's pitch push all move
the loop. Within about a semitone the fractional allpass already in each loop can be retuned
block by block (its delay moves smoothly between a half and one and a half samples, and the
integer length steps by one with a short crossfade between the two taps when it has to); the
dispersion's coefficient is a per-key fit, held in a table by semitone and interpolated. A piano
does not bend, and a glide on one is not a sound anyone knows: the proposal is that **bends and
the picture's push move the loop within two semitones, and glide re-strikes** (a legato note
struck again at its pitch). None of this drove the sound.

### Not done

No recording of a real piano was fetched to hold these against: none freely licensed was
reachable from the session (round 1's Salamander download was refused; this round's fetch of
Chaigne and Askenfelt's paper was too). coopiano and faust-coopiano (MIT) were read for method,
their READMEs and part of `piano.hpp`; no code was taken. Not taken from the research yet: the loss
filter fitted per partial, Rauhala's closed-form dispersion, a soundboard in regions, and
oversampling the contact above C6. Not tried: a bridge with a reactive admittance (Weinreich's
real-valued bridge locks or beats; a reactive one shapes how), Rauhala and Välimäki's dispersion
design in place of the search, a loss filter fitted at more than two points, longitudinal modes
as their own strings, and the bass's brightness when struck hard on the literature felts (partials 6-12
rise only 3 to 4 dB at C2). The fitted hammer answers that one, by 12 dB.

### Recommendation

**Take round 2's strings struck by the fitted hammer as the piano's voice**, if the owner hears
the hammer as what was missing. If it sounds dull, take Stulov's law on the lighter hammer. Every
felt costs the same. Keep
*Full*'s parts one at a time by ear: the knock and the damper are cheap; the sympathetic strings
are a hand's 0.75 to 2.5 per cent and only worth it if heard. Next round, if wanted: the
research's ranks 4, 5 and 8 (the loss fitted per partial, Rauhala's dispersion, a board in
regions), a reactive bridge, and a recording to fit against if one can be reached.

### Questions for the owner

1. **Does the hammer stop it sounding plucked?** Round 1's C, the strings with the old pulse and
   the three hammers are side by side; the second tells you whether it was the strike or the
   strings.
2. **Fitted, or the literature's felts?** Fitted is held to the measured contact times and is
   darker; the three literature felts are brighter and sound alike to the measures.
   *Recommended: Fitted*, unless it is dull to you.
3. **Full: a piano in a room, or only busier?** And if better, which part - the halo with the
   pedal, the knock, the bass?
4. **Is it a piano yet?** If not, what is most wrong: the attack, the tail, the top, the bass?
5. **Pitch moves:** is "bends within two semitones, glide re-strikes" right for a piano?

## Round 3 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano3/index.html`. Round 2's voice (`piano2/piano2.h`) gained
round 3's options, each off by default, so round 2 still renders to the bit (checked). What is new
is in `piano3/`: the dense board, the renderer, the measures and the clip through the instrument's
own Reverb.

### What the owner heard in round 2

**Fitted is the best yet**, "definitely on the right track", but "it still feels like it's missing
something, though it's hard to actually place". **Full sounds off**: "it has some extra 'click'
sounds ... I think it is the knock and the damper landing that just sound off." And the strings:
"the high end sounds more like an EP than a real piano; the low end is the closest it's been yet."
So round 3 keeps Fitted as the base and makes **one change a clip** against it.

### The changes, and what each measured

| Change | What it is | What it did to the top (C5 / C6 / C7) |
|---|---|---|
| Full, its noises out | round 2's Full less its laid-on knock and damper burst | the first 30 ms off the partials: -15 / -13 / -3 dB became -37 / -37 / -26. At C7 the burst was nearly as loud as the note's attack: the click |
| Knock from the force | the hammer's own force also drives the board, the frame's path, at 0.03 of its newtons | scales with the strike; alone through round 1's ten-mode board it adds little (-35 / -36 / -23) |
| Dense board | 256 modes shared by all voices, in stereo: 32 from 45 to 300 Hz, then evenly to 12 kHz (a plate's modal density is about constant), loss factor 0.015 + 0.02 sqrt(f / 1 kHz), each heard left and right with its own weight and sign | the attack's woody part: -20 / -17 / -9 dB off the partials |
| The top dies sooner | the aftersound's T60 from 10 s at C5 down to 1.5 s at C7 (round 1's law kept 4.5), and the loss filter fitted to the eighth partial | C6's fundamental falls 27 dB/s, not 20 |
| Wider unisons | 0.3 to 2 cents a key (the research), not 0.5 to 1 | the shimmer moves by -2.4 to +1.2 dB by key, with no direction to it |
| The top's stretch | Rigaud, David and Daudet's B from middle C up | C7's second partial 28 cents sharp, not 17 |
| Voiced top | from C5 up the hammer lighter (towards Chaigne and Askenfelt's mass) and its felt harder | the strike's partials 3 and 4 at C6 come up 11 to 15 dB in the first 100 ms; C7's partial 2 by 8 |
| Keys across the stereo | A0 at -0.9 to C8 at +0.9 along the bridge | the image only |

**Round 3's best** is Fitted with the force knock, the dense board, the top dying sooner, the top's
stretch, the voiced top and the keys across the stereo. It is on the page alone, over the bed, and
through the **instrument's own Reverb** at its switch's Mix of 15. That clip runs the core's rack
(`scope/plane.h`, untouched) from `piano3/room.cpp`, so the owner can tell the model from the room.
The wider unisons are left out of the best: they made no consistent difference to anything measured.

### What the numbers say about the top

The owner asked whether the top's upper partials outlive its fundamental (a tine), whether its
unisons lock rather than shimmer, and whether its stretch makes it a bell:

- **It is too pure, not too stretched.** At C6 only one partial is within 50 dB of the
  fundamental, and at C7 only one. A piano's top is not a sine, and an electric piano's is close to
  one. Most of this was the fitted hammer. Its contact at C6 (1.3 ms at 80) is longer than C6's
  period (0.96 ms), which low-passes the strike: in its force the second harmonic is 24 dB under the
  first, where Stulov's lighter hammer's is 8. PASP's equivalent masses (about 6.7 g at C6) are what
  keep it long. A harder felt alone barely moved it (the mass bounds the contact, Askenfelt's
  m c / 2T), which is why *Voiced top* lightens the hammer as well.
- **The stretch is under the literature, not over it.** Round 1's law gives half of Rigaud's B at
  C7 (12 cents on the second partial against 22). So the top is not a bell; *The top's stretch* only
  brings it to the law.
- **The unisons shimmer rather than lock**: the top's level wanders 4 to 5 dB about its smooth decay
  (middle C's 0.8). Whether that is too much is for the ear. The wider unisons do not reduce it.
- **The top still rings too long against Bensa et al.** Their fitted strings put C7's fundamental
  at about 80 dB/s; every variant here is at 20 to 30 in its first second, the prompt stage the
  bridge sets. *The top dies sooner* shortens the aftersound but not that stage. The tine measure at
  C7 stays negative in every variant: its fundamental dies faster than its one readable partial.
  The research's rank 4, the loss filter fitted per partial, is the next lever there, and this
  round did not take it.

### Costs

A voice: **0.20 to 0.23 per cent of a core** with every change. The knock, the voicing, the stretch
and the top's loss cost nothing measurable, since they set filters and the hammer, not per-sample
work. The dense board runs **once for the instrument: 1.3 per cent of a core**, against coopiano's 10
to 36 for its 732-pole board in 4 bridge regions. This board has one input point and no regions;
regions, each with their own response, are the next step if the stereo image wants them.

### Recommendation

**Keep Fitted and take Full's laid-on noises out for good**: the knock comes from the hammer's force
driving a board, which scales with the strike and never stands apart from it. **Take the dense
board**: it is the largest single change to the top's attack and costs 1.3 per cent of a core once.
Whether to take the voiced top, the top's stretch and the shorter top is for the owner's ear on
section 2 of the page. Each is cheap, and each moves a number towards the literature. If the top
still sounds like an EP after the best, the next round fits the loss filter per partial at the top
(the research's rank 4). That round should begin by finding a freely licensed recording of real top
notes to measure against.

### Questions for the owner

1. **Were the clicks the noises?** Is *Full, its noises out* clean?
2. **The top:** which single change moves it most from an electric piano, and does round 3's best
   get there?
3. **The room:** does the reverb clip make the "something missing" go, or is it still in the model?
4. **Keys across the stereo:** wanted, or should a lead stay narrow over the bed?

## Round 4 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano4/index.html`, and the owner's second research, which this
round follows, is `piano4/research.md`. Its thesis: the model sent the strings' own spectrum
straight to the output, where a piano's board filters what reaches the listener, and that one
root is behind the bass, the top and the stereo.

### What the owner heard in round 3

- Full with its noises out has no clicks, so the laid-on knock and damper noise were the clicks.
- Best's top is "much much better", and the upper middle is now the best part.
- Still off: the bass, too full and loud ("could be how it's being played"), and the very top,
  still a little like an electric piano.
- The Reverb makes it feel in a room, but like added reverb: the "something missing" is in the
  model.
- Pan by key is wrong: "a piano doesn't have straight stereo like its being done here", and a
  piano should sound right in mono.

### The base, and the changes

The base is **Best, centred**: round 3's best less its pan by key. It is round 3's best to the bit
at middle C (checked), and round 2's Fitted still renders to the bit with round 4's option off.
Each change goes on the base alone:

| Change | What it is |
|---|---|
| a. Bass radiation | Each board mode's output weighted by sqrt(sigma(f)), sigma = 1 / (1 + (150/f)^4), the steep end of the research's range: the board radiates "very little below 80 Hz" (Suzuki). At 120 Hz cubed, a board mode at 54.5 Hz still carried A1's fundamental level with its strongest partial. A 90 Hz second-order high-pass on the strings' own path. A per-key level trim (`fit_trim.py`) so that, at 1 m/s, level rises 2 dB an octave to C5 and is flat above (Goebl and Bresin: higher is louder at the same velocity; they give no slope). No more loss on the strings. |
| b. The top's decay, per partial | From C5 up, each partial's loss from Bensa et al.'s Eq. 37, σn = b1 + b2 (nπ/L)², which gives their Table I at C7. Theirs are a whole note's equivalent losses, so the string takes 0.8 of them and the bridge's prompt stage half its usual share. The loss filter is fitted at the fundamental and the fourth partial. |
| c. Knock through the frame | The hammer's force goes into the shared board through a frame share rising from C5 (0.15 more at C8), plus a shared frame and keybed bank at 95, 100 and 330 Hz and five frame modes up to 1.6 kHz, 25 to 80 ms each (Askenfelt 1993). No laid-on noise. |
| d. The undamped treble's halo | G#6 to C8, the seventeen notes a Steinway D leaves without dampers (Haigh, Dunkerley and Rogers): three partials each, two strings half a cent apart, Bensa's losses, driven by the board. 102 resonators for the instrument. |
| e. Stereo as mid and side | M is the mono model, the strings' path and the board through one set of weights. S is a second, zero-mean set on the same 256 board modes, nought below 150 Hz and whole from 400, 6 dB under M on white noise. L = M + S and R = M − S, so the mono fold is M exactly. No delays. |

**Round 4's best** is all five. Two were left out:

- **(f), the bass's two-stage decay through secondary resonators**, was not tried; time went to
  the five above.
- **Wider S.** At S level with M the phrase's correlation fell to 0.42 and three notes of fifteen
  went out of phase.

Choices made by measuring:

- The halo's coupling was turned down four times from its first value, because the struck key's
  own halo strings slowed its fundamental (C7 at 55 dB/s).
- The frame and the halo needed the board's denormal floor: ringing out between blows they cost
  five per cent of a core.

### The page

The changes, Felt piano and Fitted are each heard on:

- the three keys at three velocities;
- the top alone;
- the phrase, alone and over the bed.

Two things are new:

- **1b.** Bass, middle and top struck at one hammer speed in one clip, matched as a whole, so the
  bass's level against the middle is heard and not normalised away.
- **Mono folds**, beside the stereo clip for the centred base, the mid/side change and the best.

The phrase does not strike its bass harder: its bass notes (C2, D2, G2, A2) at 60 to 78, mean 69,
and everything above at 58 to 88, mean 71.

### What the numbers say

With the research's own measures (its 1.4, 2.4 and 3.5), each first seen to fail on a known-wrong
input (`measures4.py`).

**The bass was too loud for the model's reasons, not the player's.** At one hammer speed the base's
bass stood up to 4 dB **over** middle C (-1 to +4 by key), and its top 18 to 23 dB under it. Goebl and Bresin have
higher notes louder. The trim puts the bass 4 to 9 dB under C4 at every speed in *a* and the
best, and the top level with C4. The fundamental against the strongest of partials 2 to 10, in
the first 300 ms at 1 and 4 m/s:

| | A0 | E1 | A1 | E2 | A2 | C3 |
|---|---|---|---|---|---|---|
| Fletcher's upright | -23 | | (-26 at G1) | | (0 at G2) | |
| Best, centred | -16 / -17 | -12 / -14 | -9 / -11 | -6 / -7 | -10 / -11 | 2 / 0 |
| a. Bass radiation | -14 / -16 | -16 / -18 | -15 / -18 | -7 / -8 | -14 / -15 | -2 / -4 |
| Round 4's best | -33 / -34 | -29 / -30 | -3 / -8 | 1 / -1 | -6 / -7 | 1 / 0 |

- **A0 and E1 are now too weak in the best.** A0's 27.5 Hz is under the board's lowest mode, and
  the high-pass takes 20 dB more.
- **A1 is still too strong.** The board's mode near 54.5 Hz rings it even weighted down 17 dB.
- **Why the best and *a* differ by key.** *a* is read on L + R through round 3's two independent
  sets of board weights, whose sum partly cancels; the best's M does not cancel. The next step in
  the bass is the board's lowest modes themselves.

**The top's early decay was already fast; what it lacked was the knock.** Over the research's 20
to 300 ms:

- The base's C7 fundamental already fell 143 dB/s: round 3's slow 21 to 30 dB/s was a later window.
- A spectrum read straight off the audio puts its fundamental 70 dB down by 1.2 s, so the top does
  not ring on.
- *b* puts C7 at 167 dB/s and C8 at 395, faster than Bensa's (80 to 100 at C7, extrapolated above).
- The best, with its halo, reads 60 dB/s. The struck key's own halo strings ring with it even at a
  quarter of the first coupling.

Bensa's target is met by no single variant. The energy below f0 in C7's first 100 ms, which a
knock puts there and a tine lacks:

| C7, 100 ms | Under f0, at 1 / 4 m/s | Centroid at 5 ms, at 4 m/s |
|---|---|---|
| Best, centred | -10 / -18 dB | 2300 Hz |
| c. Knock through the frame | +1 / -8 dB | 600 Hz |
| Round 4's best | -18 / -26 dB | 2090 Hz |

So *c* alone gives the top the low thump a tine lacks, but in the best the trim lifts the top's
strings 17 dB over their knock, which is not trimmed, and the knock's share falls back. **Whether
the knock should rise with the trim is the next question for the top, and the ear should answer
it.** The centroid falls from the knock towards f0 over 100 ms in *c*, as the research expects; it
starts low, as Askenfelt's thump does, not high.

**Stereo: round 3's board was the fault, and mid/side fixes it.** Round 3's board heard each mode
with independent signs on the left and the right:

| | Phrase correlation | Mono loss, phrase | Worst note's mono loss | Notes out of phase (of 30) |
|---|---|---|---|---|
| Best, centred | -0.26 | 3.9 dB | 11.6 dB | 8 |
| e. Mid and side | 0.33 | 2.0 dB | 10.0 dB | 7 |
| Round 4's best | 0.82 | 0.4 dB | 3.4 dB | 1 |

- **The base is the stereo fault the owner heard.** Its L and R anticorrelate over the phrase.
- **On the base, *e*'s S outweighs M on the top notes,** where the untrimmed knock drives the board
  more than the strings do.
- **In the best, the trim restores the balance.** Its one out-of-phase note is the next fix (a
  per-note bound on S against M).
- **The third-octave coherence cannot see any of this.** It reads near 1 in most bands for every
  variant, because two filterings of one source are always fully coherent. A real board's width
  comes from many sources moving independently; a modal model driven at one point has no such
  ensemble.
- **The research's target** (a broadband correlation of 0.3 to 0.7 and a mono fold within 1 to 2 dB
  everywhere) is met on the phrase's fold but not on its correlation (0.82, a little narrow).

**Clicks**, by the core's own measure (`core/tests/pieces/clicks.py`'s `clicks()`, run
unchanged), in the top alone at -23 LUFS, every candidate / fast and broadband:

| Clip | Count |
|---|---|
| Round 2's Full (the null) | 5 / 0 |
| Full, its noises out | 0 / 0 |
| Best, centred | 6 / 2 |
| c. Knock through the frame | 3 / 2 |
| Round 4's best | 0 / 0 |

The phrase has none in any of them. **Round 4's best has none by either count.** Two things the
counts say about the measure itself:

- **Round 2's Full, whose clicks the owner heard, has only bright starts by the core's newer
  test** (fast and broadband, given the notes). That test was made for synth clicks and does not
  count this knock; the plain count does.
- **Round 3's best, which the owner heard as clean, has two fast and broadband ones** at about 1e-3
  RMS, the core's own "loud", about -60 dB.

### Costs

- **A voice:** 0.35 per cent of a core on this run, round 3's model unchanged (rounds 2 and 3
  timed 0.2 to 0.3 on the same render; the machine's load moves it).
- **Shared, once for the instrument, over the base:** each change and all five together time
  between 0.1 and 1.0 per cent of a core, all five 0.65, inside the timer's noise of about half a
  per cent. By count:
  - the halo is 102 resonators, about 40 per cent of the board;
  - the frame is 8;
  - mid and side is one more weighted sum over the board's 256;
  - the radiation weighting and the trim cost nothing at run time.

### Recommendation

**Take a, c and e, and the trim, as the direction:**

- They are what the research says and what the numbers confirm: the bass under the middle at
  equal touch, a knock that is the hammer's force through the frame with no click by either
  count, and a stereo that folds to mono within half a decibel on the phrase.
- Leave the pan by key out for good.

**Take *b* and *d* only if the ear wants them.** By the numbers *b* overshoots Bensa at C7 and C8,
and *d* slows the struck note.

Next, in order:

1. The board's lowest modes, which carry A1's fundamental (no board radiates there).
2. Whether the knock rises with the trim, for the top.
3. A per-note bound on S.

### Questions for the owner

1. **The bass:** in section 1b, is its level against the middle right now? Is *a. Bass
   radiation* a piano's bass, or now too thin at the very bottom (A0 and E1 measure weak)?
2. **The top:** which of *b*, *c* and *d* takes the last of the electric piano out? Is the
   best's top better or worse than *c* alone? In the best the trim lifts the strings over the knock.
3. **Stereo and mono:** is *e*'s width right in the best (narrow by the research's measure), and
   do the mono folds sound right to you?

## Round 5 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano5/index.html`. The base is round 4's best, all five of its
changes, exactly as built: `piano5_render` reproduces it to the bit (checked on two passages).
Each change goes on the base alone, and every phrase clip has its mono fold beside it.

### What the owner heard in round 4

"This is sounding much much closer." Two things remain:

- **The top** is "still a little tiney" (the closest yet).
- **The centre:** in round 4's best "it feels like almost all of the sound is coming from the
  sides". Nothing was said against the bass, which is left as round 4 had it.

### The centre

**Measured first**: S's energy against M's, and L against R's correlation, in each third octave,
over the phrase and per note (`measures5.py`). The nulls: M alone reads a side ratio under -100 dB
and a correlation of 1; an S equal to M reads 0 dB.

**Where it lived: 400 to 1250 Hz.** Over the phrase, round 4's best put the side

- 1.6 dB **over** the mid at 400 Hz, and 0.6 dB over at 630 Hz, with L and R anticorrelated
  there (-0.2 and -0.08);
- about 3 dB under it from 800 Hz to 1.25 kHz;
- and on the worst single note, up to 4 dB over it at 630 Hz.

Its phrase correlation of 0.82 was carried by the bass, where S is nought, as the parent session
suspected. In the band where the body of a piano's middle sits, the sound came as much from the
sides as from the middle, and the middle partly cancelled.

- **e1, the side at least 6 dB under the mid in every band**, read through 21 sharp third-octave
  band passes on the mid and the side (5 ms to follow, 1 ms down, 50 ms back), applied as a gain on
  the board modes in that band, in S's weights.
  - **The phrase:** -4.5 to -8 dB from 400 Hz to 1.25 kHz, correlation 0.7 to 0.8 there.
  - **Single notes:** still up to -1.3 dB at 630 Hz. A top note's side lives in the knock's first
    milliseconds, which the band readers' own delay lets through.
  - **Mono:** the mid is never touched, so the mono fold is round 4's.
  - **Three things failed on the way, each found by the measure.**
    - Bands made as one low pass less the one under it let C7's fundamental, 45 dB over the board's
      1 kHz, into the mid's 1 kHz reading.
    - Octave bands hid a third octave's excess beside the mid's power elsewhere in the octave.
    - Gains applied through a band split broke the split's cancellation between neighbours, and
      raised the side.
- **e2, the same at 10 dB:** -8 to -11 dB there, correlation 0.85 to 0.9; narrower.
- **e3, the knock in the mid only** (a second board pass for the hammer's blow, read as M; the frame
  bank and the halo already were): C7's 1 kHz side from -4.7 to -6.6 dB. Over the phrase, nothing
  measurable, since its knock is small there.

### The top

| C7 | Fundamental, dB/s (1 / 4 m/s) | Under f0, first 100 ms, dB | Centroid at 5 / 45 / 95 ms, Hz (1 m/s) |
|---|---|---|---|
| Round 4's best | 60 / 60 | -18 / -26 | 1381 / 2079 / 2077 (4 m/s: 2088 / 2095 / 2090) |
| t1, the knock with the trim | 60 / 60 | -7 / -16 | 282 / 1960 / 1936 |
| t1 + 3 dB | 60 / 60 | -5 / -13 | 239 / 1866 / 1828 |
| t1 + 6 dB | 60 / 60 | -2 / -10 | 216 / 1710 / 1654 |
| t2, the struck key out of the halo | 168 / 169 | -7 / -16 | 1281 / 1981 / 1533 |
| t3, Bensa as fitted | 25 / 25 | -20 / -28 | 1411 / 2084 / 2086 |
| Round 5's best | 90 / 92 | -3 / -12 | 265 / 1844 / 1591 |

**t1. The knock rises with the trim.** The blow is trimmed with its strings, so c's knock-to-tone
balance is kept in the best. With it:

- C7's energy under f0 rises 11 dB, and the off-partial share of the first 50 ms goes from -12 to
  -3 dB.
- Its centroid now starts at the thump and moves to the tone, where round 4's best sat at 2090 Hz
  throughout, the tine's steady signature.
- +3 and +6 dB are there for the ear: no published radiated ratio exists.

**t2. The halo leaves out the struck key.** Each halo string a sounding note would hold, its own and
any within 5 cents of its first three partials, fades out of the halo over 4 ms while the note
sounds, and back after.

- The struck string is then the struck string: C7 falls 168 dB/s, round 4's Bensa share showing
  through.
- Cut in one sample, the muting clicked. The fade fixed that, and t2's two remaining counts are
  something else (below).

**t3. Bensa as fitted.** The string's share of Bensa's losses is bisected at five keys
(`fit_bensa.py`, fitted with t2 on, so it reads the string and not its halo). The targets, log by key:
C6 42 dB/s (their Eq. 37), C7 90 and C8 160 (the research's).

- **C6 to C7's neighbours** meet theirs.
- **C8 does not.** Its fall does not move steadily with the share, because the unison's beats sit
  inside the window, and it reads 100 to 110 at the share the fit ends on.
- **Alone over the base**, C7 falls only 25 dB/s: the halo holds the fundamental, which is why t2
  and t3 go together.

**Not met: the upper partials' decay against the fundamental's.** In the best, C7's partials 2 to 4
fall 0.4 to 1.3 times as fast as its fundamental, where Bensa's are 1.5, 2.5 and 3.8. The loss filter
is fitted at the fourth partial with the string's share, and the board and the remaining halo hold
the upper partials. This is where the top's last tine-likeness most likely is, and it is the next
step.

**Clicks** (`core/tests/pieces/clicks.py`'s `clicks()`, unchanged, on the phrase and the top alone at
-23 LUFS):

- **Round 5's best counts none.** Neither do t1 at any level, t3 or the base. Round 2's Full, the
  null, counts 5.
- **t2 counts two, at one moment:** the hard C6's own onset above 15 kHz, 6e-4 RMS, just over the
  count's floor of 5e-4. The base's halo filled the 80 ms around it; with the struck key's halo gone,
  it stands out.

### Round 5's best

**e1, e3, t1, t2 and t3.**

- **e2** was left out. Its 10 dB is narrower than the research's guidance (a correlation of 0.3 to
  0.7). e1 already takes every band of the phrase to -4.5 dB or under, from +1.6.
- **The knock's +3 and +6 dB** were left out: no published ratio exists, so the best keeps t1 at
  the trimmed balance and leaves the louder knocks to the ear.

### Costs

- **A voice:** 0.41 per cent of a core on this run.
- **Shared, over the base:**
  - e1's bound, 1.6 per cent (42 band passes, the band of each mode found once; first written with a
    logarithm per mode per sample, it cost 13.5);
  - e3's second board pass, 1.8;
  - t2, 0.1;
  - the best's all together, 3.7.

### Recommendation

- **Take e1 and e3 for the centre, and t1, t2 and t3 for the top.** Each moves a number the owner's
  complaint pointed at, and none brings a click back.
- **Next for the top:** the upper partials' decay against the fundamental's. Fit the loss filter at
  more than two points, and keep the board's and halo's modes from holding a struck note's partials.
- **Next for the centre:** a look-ahead on the bound for single top notes, if the ear still hears
  their attacks wide.

### Questions for the owner

1. **The centre:** does e1 bring the piano in front of you, or does it want e2's narrower image?
2. **The knock:** t1 at its level, or 3 or 6 dB more?
3. **The top:** is the best's top a piano's now, or still a little tine-like?

## Round 6 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano6/index.html`. The base is round 5's best exactly as built:
`piano6_render` reproduces it to the bit (checked on two passages).

### What the owner heard in round 5

"e1 for sure. Definitely not louder [knock], maybe actually a little quieter than t1 is. It is
definitely getting more and more like a piano, it still feels slightly off and I don't know quite
what it is, but this is the strongest version yet and is very very good, it's only the small
things now." So this round is smaller:

- **A:** three corrections, one at a time;
- **B:** clips to help find the thing the owner cannot name.

### A. Corrections

- **k1 and k2, the knock 2 and 4 dB under t1's.**
  - Under-f0 energy at C7 falls from -12 dB to -13 and -15; the centroid starts higher (at 5 ms,
    740 Hz becomes 940 and 1160).
  - **k2 counts two clicks** in the top alone. They are the hard C6's own onset above 15 kHz, at the
    count's floor, standing out once less knock fills the 80 ms around it (round 5's t2 showed the
    same).
- **p, the top's partials die faster.**
  - **The cause:** the bridge's prompt stage adds the same loss per pass to every partial, which
    flattened the heard ratios.
  - **The fix:** the fourth partial's string loss is set so that, with the stage added, the heard
    ratio is Bensa's. The stage is counted as 1.5 of the string's fundamental rate, measured: 0.5
    left C7 at 1.0 / 1.3 / 2.7, and 3.0 overshot.
  - **Where it lands:**
    - C7's partials 2 to 4 now fall 1.2, 2.3 and 4.0 times as fast as its fundamental (Bensa's
      1.6, 2.5 and 3.8).
    - C8's fundamental falls at 163 dB/s, the research's 160.
    - But C6 and F#6, whose upper partials already fell faster than Bensa's, go further over: C6
      reads 2.6 / 2.5 / 2.6 against 1.2 / 1.5 / 2.0.
  - **What it would take:** one fit across the top would need a loss filter with more than one bend.
- **b, the bass's fundamentals:** a 60 Hz high-pass on the strings' own path, not 90, and the board's
  modes under 70 Hz turned down to 0.3.
  - **The middle is untouched** (middle C changes by a difference 39 dB down).
  - **But it does not move the bass towards Fletcher's.** A1 comes 8 dB nearer (-6 to -14), E1 goes
    5 dB further away (-29 to -34), and A0 barely moves (-34 to -32). A0's fundamental is under the
    board's lowest mode, so turning the dry path's high-pass down returns little.
  - Not in the best.

**Round 6's best is k1 and p.**

- **k1** because the owner leaned "a little quieter", and k2 lets a strike's own onset show.
- **p** because it brings C7 and C8 to the research's figures; its overshoot at C6 is said on the
  page.

The best counts no clicks on the phrase or the top alone. Its stereo is round 5's: correlation
0.88, mono loss 0.27 dB.

### B. Finding "slightly off"

All from the base, each set matched for loudness as a set (lowered as a set where a clip would
otherwise peak over -1 dBFS):

1. **The phrase by register:** its bass notes alone, its middle alone, its top alone.
2. **The strikes against the rest:** each note rendered alone, then its first 80 ms or everything
   after, joined by a 10 ms raised cosine.
   - The click count reads the gates as adding nothing.
   - Each note is bounded by itself in the side's bound; the rest of the model is linear.
3. **The parts:**
   - the strings alone (the bridge force through the bass's high-pass);
   - the board alone, with its knock and the frame;
   - the halo alone.
4. **Long notes**, C2, C4 and C6 held 5 s.
5. **A chord held 4 s, against the same chord struck four times.**

**The question for the owner**, on the page: which one slice sounds most off, and is the wrong thing
at the start of the notes, in the middle, or at the end?

### What the model does not do yet

On the page as a list, in case one of them is the missing thing:

- **No sustain pedal** since round 3, so no sympathetic ring of the whole string set (round 2's Full
  had one).
- **No re-striking of a sounding string:** every strike is a fresh voice.
- **Velocity's range:** 0.5 to 6 m/s, and its timbre checked only at 1 and 4.
- **No stretch tuning:** each note is tuned to equal temperament at its fundamental. A piano's
  octaves are tuned wide to match its own partials, which against the bed's pure sines would sit
  slightly sharp up top.
- **No lid, rim or floor reflections.**
- **No key, action or pedal noise:** taken out in round 3 as clicks.
- **No phantom partials:** they were in round 2's Full only.
- **No duplex scale and no una corda.**
- **One drive point on the board for every key.**

### Costs

- **A voice:** 0.97 per cent of a core on this run's machine. Round 5's 0.41 was another machine;
  the code is the same.
- **The best's changes:** nothing the timer can see. They set filters and the knock's gain.

### C. The pedal, touch, re-striking and tuning (round 6's addition)

After round 6 was first pushed, the owner's third research arrived (`piano6/research.md`: the pedal, the
dampers, re-striking, touch and stretch tuning). Four studies were added over round 6's best, in the
parent session's order, with clips in section C of the page (`study6b.py`). Each measure was first
seen to fail on a known-wrong input. One null caught a broken measure: the residual read a pure tone as
-12 dB until it was windowed and its bands followed the model's stretch.

**1. The sustain pedal.** The base has had no pedal since round 3, and every clip so far has been dry.
Here the phrase is played pedalled as a pianist would, the pedal changing at each chord. While the
pedal is down, a string register rings in sympathy. It is the research's gated modal design:

- **What it holds:** A0 to F#6, each string's partials under 4 kHz, about 450 resonators at their own
  stretched frequencies with Bensa's losses. G#6 and up is round 4's halo.
- **When it is open:** while the pedal is down and its key is not sounding, through a 15 ms damper lag.
  Once its damper is down it dies at a 0.5 s T60.
- **What drives it:** the board and the hammer's blow. It is heard in the mid.
- **Two fixes on the way.** Each resonator's input is scaled by 1 - r: unscaled, a bass partial's gain
  of about 1e5 buried every note under the register's own decay. And the deep bass strings' loss is
  floored at C2's.

Held 8 s at 80, pedal up against down:

| | C2 | C3 | C4 | A4 | C6 |
|---|---|---|---|---|---|
| T60 change | +1.7 s (+22%) | +5.1 s (+99%) | +1.7 s (+28%) | +0.3 s (+11%) | +0.1 s (+5%) |
| Residual, no pedal / pedal, dB | -40.6 / -37.8 | -41.5 / -37.0 | -43.7 / -39.1 | -27.0 / -25.4 | -5.9 / -2.4 |

- **The residual rises with the pedal at every key** (+1.6 to +4.6 dB), in the research's direction.
- **The T60s do not follow the research's register profile.** The middle should gain 2 to 5 s with the
  bass and the treble under 10 per cent. Here C3 gains 5 s and C4 1.7, C6 is right, and C2 overshoots
  by 22 per cent.
- **The pedalled phrase against the dry one is also a slice for part B.** Real pianos are nearly always
  heard pedalled, so it is the likeliest candidate for "slightly off".
- **It costs 7.5 per cent of a core**, scalar at the full rate. The research's estimate, with SIMD and
  the bass at a lower rate, is 0.5 to 2.

**2. The velocity map.** Today the study strikes at 0.5 x 12^(v/127) m/s: 0.51 m/s at v 1, 1.38 at 52,
3.68 at 102, 6.0 at 127. That is not the SE map. Variant v is the SE map, 2^((v - 52)/25) m/s, capped by
register at 6.25 m/s to C2, rising to 7.75 above C6.

- **Span:** v widens each key's level from soft to hard from 22 to 25 dB to 31 to 35 dB.
- **Monotonic:** level rises at every velocity step on every key measured, until A0 and C2 reach
  their cap, where it goes flat. Today's map rises at every step everywhere.

**3. Re-striking.** The study's renderer has started a fresh set of strings at every strike. A key
struck while it rings sounds as two unisons, "the classic tell". It now also strikes the same strings
again (`restrike` in `piano2.h`): the hammer is put back just under the strings where they are, and
their motion is kept, as Chaigne and Askenfelt do. A repeated middle C, both ways, measured as the
research asks: the second strike's partials 1 to 8 against a strike from rest.

- **Fresh strings** reproduce a strike from rest exactly (a spread of 0 dB, the null).
- **The same strings** spread the partials by 19, 15, 7, 5 dB at 30, 100, 250 and 500 ms apart: each partial
  gains or cancels by where the strings were in their swing.

The build allocates by key whatever the ear says.

**4. Tuning against the bed.** The study's fundamentals are equal-tempered. Concert stretch from the
model's own B by 2:1 octave matching is A0 -2.2, C2 -1.0, C4 +0.0, C6 +3.2, C7 +10.6, C8 +32.6 cents. The bass stretch is far under the Railsback curve's -30
cents: round 1's bass B is the low end of the published range, so this is mostly the treble's share.
The page pairs it against flat over the bed.

**No clicks** in any clip of section C, by the core's count.

**For the port, not built** (from the research):

- **Allocate by key**, not by note-on: each key keeps its strings while they ring, and a re-strike hits
  them with relative-velocity contact.
- **Dampers** as a 10 to 20 ms lag with a bounce, a frequency-dependent loss ramped in over 10 to 30 ms,
  and an amplitude limiter at the damper's gap. Map the pedal (CC64) to that gap for part-pedalling,
  with post-release T60s scattered around 0.5 s and a longer bass tail.
- **Una corda:** weight the hammer on the strings at about 0.1, 1 and 1, and soften the felt a little.
- **The key-bottom knock** timed against hammer contact: up to 35 ms after it when soft, 4 ms before it
  when loud (round 2's Full had a version, taken out in round 3).
- **The velocity map** as the SE's, with high-resolution velocity accepted.
- **No action delay** in live play, under 10 ms of latency and 1 ms of jitter.
- **Tuning:** ship Concert, Flat and a half-way Match, and export the tuning as MTS or Scala so a
  layered synth can follow.
- **A haptic channel:** a low-passed copy of the keybed's signal.

**Further question for the owner:** is the pedalled phrase what was missing?

### Questions for the owner

1. **Knock:** k1 (2 dB quieter) or k2 (4 dB)?
2. **The top:** does p make each top note end as a struck string?
3. **Finding it:** in part B, which slice sounds most off, and is it the start of the notes, the
   middle, or the end?
4. **Is it on the list of what the model does not do yet?** The pedal and stretch tuning are the two
   most likely to be heard as "slightly off" against the bed.

## Round 7 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano7/index.html`.

### What the owner heard in round 6

- **The knock:** the first level (k0) may be fine overall, but it is too loud in the upper registers.
- **Re-striking** the key's own strings "definitely adds a real factor", so it is kept.
- **Stretch tuning:** a toggle in the future editor, not the default.
- **Una corda:** later.
- **The main "slightly off" is now the bass:** the middle and top sound like a piano, the bass
  noticeably more synthesized.

### The base

- **Round 6's p.**
- **The same strings struck again on a repeated key.**
- **The knock at its first level, tapered above middle C by 2.5 dB an octave** (5 dB down at C6, 10 at
  C8). The slope is taken between round 6's k1 and k2 at C6, where the frame's share of the knock starts
  rising. It puts the energy under the fundamental in C6's and C7's first 100 ms 3 and 5 dB under the
  untapered knock's.
- **No stretch, no SE map.**
- **With the taper off**, the base renders round 6's base with p and re-strike to the bit.

### The bass diagnostic

Measured on the base against the figures already credited (`bass7.py`, each measure first seen to
fail on a known-wrong input), furthest off first:

1. **The strike is narrow and barely changes with touch.**
   - Twelve to fifteen partials within 40 dB in A0 to E1's first 100 ms, to about 500 Hz. Galembo et
     al.'s grand A0 has over a hundred, to 4-5 kHz.
   - C1's brightness rises only from 115 to 153 Hz between 0.5 and 7 m/s, where Russell and Rossing's
     hammer law, v^0.41, has it nearly triple.
   - This is the bass hammer: round 2's fitted one, about 10 g with a 4 ms contact.
   - **None of the listed changes reaches it.** It is the next round's first lever.
2. **The partials die too fast.** A tenth partial falls 10, 7 and 3.4 times faster than Bensa's
   strings at A0, E1 and C2. Some of it is the loss filter (change d); most is the bridge's prompt
   stage.
3. **The bass is too harmonic.** B measured from the output is a third to a half of the published:
   A0 4.4e-5, against Galembo and Askenfelt's 1.6e-4 on a concert grand.

**Of the listed candidates, the diagnostic predicts that phantom partials and the duplex lengths matter
most**, since they add energy above the narrow strike. The board regions and the reflections matter
least. Two changes are added from the diagnostic:

- **i:** the bass's B as published (1.6e-4 at A0, falling to about 1e-4 at C3), its dispersion fitted
  over 20 partials, not 6.
- **d:** the bass's upper partials losing as Bensa's do.

### The changes

Each heard against the base on the low notes alone, a bass octave pp then ff, a pedalled left-hand
pattern, and the phrase with its mono fold:

- **i** brings B to the published values from E1 to C3. At A0 and C1, six first-order allpasses cannot
  make that much dispersion at 27 to 33 Hz.
- **d** moves C2's tenth partial from 3.4 to 2.4 times Bensa's fall.
- **Phantom partials** are quadratic, so they show at ff and barely at 80.
- **Duplex** brings the tenth partials' fall nearer Bensa's: C2 from 3.4 to 2.7 times.
- **Board regions** (six drive points along the bass bridge and the long bridge) lower the side, but
  unevenly change each key's balance. C3's fundamental stood 15 dB over its strongest partial, where
  Fletcher's G2 is about level. They are also the dearest change.
- **The lid, rim and floor**, at 1.6, 2.9 and 4.7 ms and -10, -15 and -12 dB, bring A0's and E1's
  fundamentals nearer Fletcher's. At -5 dB their comb notched the mid until the side stood 1.8 dB under
  it in one band; at these levels the phrase's worst band is -4.0 dB against the base's -4.5.
- **Touch's full range** (0.25 to 7 m/s) reaches a softer pp and a louder ff, but the brightness by touch
  is unchanged.
- **Key and action noise**, at a quarter of round 2's level and timed by touch, is offered as an
  optional study for an editor toggle.

**Round 7's best is i, d, phantom partials, duplex, the reflections and touch's full range. The board
regions are left out.**

- In the best, A0's fundamental is -31 dB under its strongest partial and E1's -26 (Fletcher: -23 at
  A0, -26 at G1).
- Stereo correlation 0.87, mono loss 0.30 dB.
- No clicks in any variant, by the core's count.

### Costs

- **A voice:** about 1 per cent of a core on this machine (the same code timed 0.41 in round 5 on
  another).
- **Over the base, as timed:** the board regions 4 to 5 per cent, the best 4.5, each other change under
  the timer's noise of about 1.5 per cent.

### Next

**The bass hammer.** Its contact, its felt's exponent and its mass in the bass, held to Russell and
Rossing's bandwidth law and Galembo's partial count. Then the bridge's prompt-stage share in the bass,
held to Bensa's decays.

### Questions for the owner

1. **Does the taper fix the top's knock?**
2. **Which change makes the bass stop sounding synthesized?** Or none of them: the diagnostic's first
   finding, the hammer, is not among them.
3. **Should key noise be a toggle?**

## Round 8 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano8/index.html`.

### What the owner heard in round 7

- **Every round-7 change adds realism.**
- **The taper could not be heard:** every clip was at or under C4, where it does nothing.
- **The board regions may be the biggest change.** The owner asked: "Is it just sounding from 3 separate
  spots?"
- **The bass hammer is for round 9.** Round 8 does no hammer work.

### The base

Round 7's best, unchanged: i, d, phantom partials, duplex, the lid, rim and floor, touch's full range, the
knock's taper and the same strings struck again.

### G2's overshoot was the measure's

Round 7 read G2's tenth partial falling at 0.1 times Bensa's, where the best read 0.2. That looked like
change d overshooting. It is not a fitting error, and d is unchanged. Three things were wrong with the
reading, none of them d's:

1. **G2's tenth partial is not there.** The strike falls near a tenth of the string, so partial 10 starts
   85 to 100 dB under partial 2, and its band held the floor.
2. **The band rang in time.** A brick-wall band left the envelope a floor about 40 dB under its start, so
   any partial falling faster than about 20 dB a second read slow.
3. **The upper partials beat.** At G2 and C3 they dip to a null near 1 s and return, so a line from 0.5 to
   2.5 s ran through the beat.

The fall is now the median over partials 8 to 12 of those within 50 dB of the strongest, by a Gaussian
band, over 0.1 to 0.8 s. Each step was first seen to fail on a known-wrong input. Read so, G2's upper
partials fall 4.3 times Bensa's in round 7's base and 3.3 in its best (C2: 4.4 and 3.7). They are too fast
still, not too slow.

### The taper, where it acts

C5 to C8 alone, at a moderate touch (1.3 m/s) and a hard one (5.1 m/s), and a right-hand passage from C6 to
C8, each with and without the taper under one gain. Without the taper, against the base:

| | Whole note, moderate / hard | First 40 ms, moderate / hard |
|---|---|---|
| C5 (knock 2.5 dB down) | +0.5 / +0.3 dB | +1.6 / +1.2 dB |
| C6 (5 dB) | +2.4 / +1.2 | +4.5 / +3.9 |
| C7 (7.5 dB) | +1.1 / +0.3 | +4.5 / +2.2 |
| C8 (10 dB) | +5.3 / +1.3 | +7.8 / +3.7 |
| The passage | +1.6 | +4.4 |

The taper is heard in the attack, most at a moderate touch. At a hard touch the string's own strike covers
more of the knock.

### What the board regions do

**It is not three or six places sounding.** It is one board of 256 resonances (modes), each a pattern of the
whole board moving, pushed at different places:

- **A key's place decides how it pushes each mode.** A string crossing its bridge on a mode's crest drives it
  fully, near its nodal line barely, and across the line the other way.
- **In the base every key pushes at one spot**, so the board colours every note alike.
- **With regions there are six spots:** two along the bass bridge and four along the long bridge. So the same
  resonances answer each part of the keyboard in different proportions and signs, and in a chord some push
  together and others against each other.

The page draws the board, the two bridges, the six points and which keys drive which (`zones.py`).

**Round 7's regions interpolate.** A key between two points is a blend of both:

- Where the two points have a mode with opposite signs, the blend passes through nought: a node, and a
  key there misses that mode.
- Each point's weights run from nought to 1.41 at random. In the sparse bass a key's low band rests on
  two or three modes, which is how C3's fundamental stood 15 dB over its strongest partial.

**C3's bump is the phase draw's accident.** G2 to C#3 all drive one point (the page's point 3) alone. Under
300 Hz a fundamental lands on one or two modes, whose weights there come from one random phase draw, and
the weights hold unit power only over all 256 modes, not per key or band. With other draws (`seeds8.py`)
C3 reads +1, +1 and -5 dB, and the bump goes to other keys instead: D4 -22, A#1 +17, A0 -29.

**Balanced** does three things:

- **Signs only.** Each mode keeps only its sign at each point, so every key drives every mode at the base's
  strength.
- **The base's drive under 300 Hz.** Signs alone still swung a bass key's fundamental by up to 17 dB, since
  a few overlapping modes add or cancel between their peaks by their signs.
- **The nearest point, whole.** A blend of opposite signs would be a node again.

**The cost of balancing** is zones: six of them share the board exactly, and the colour changes at a zone's
edge in one step, not key by key.

### Measured

- **C3's fundamental** against its strongest partial: +15 dB with regions, 0 balanced, as in the base.
- **Every other key against the base:**
  - Loudness: RMS 4.8 dB with regions, 3.0 balanced.
  - Balanced, A0 to B3 stay within 0.8 dB of the base. Above that both still swing to about ±11 dB, which
    is the regions' own effect where modes are dense.
- **The top passage's side** (worst band against the mid): -6.6 dB with regions, -2.9 balanced, -3.9 in the
  base.
- **Clicks:** none by the core's rule in any variant. The top passage's twelve raw counts are its own
  treble strikes, 1 ms after the notes.
- **Costs:** a voice is 1.1 per cent of a core. Over the base, the regions cost 3.8 per cent and balanced
  3.5.

### What sits behind the top notes

The owner heard regions as "a big improvement" with "almost like some sort of ambient resonance that sits
in behind the sound", most in the higher notes. The page plays the exact difference, regions minus base,
on the top passage, C6 and C7 (`behind8.py`; base minus base is silent to the sample).

- **It is the note's own partials, not anything added.** Nearly all of the difference lies on them. Off
  them, regions leave the sound as it was or quieter, and the board's modes there die in about 60 ms.
- **Above C5 a held note is its fundamental after the first second.** So what regions change, heard, is
  how loud each treble note's fundamental is: C5's 8 dB down, C6's 9 up, C7's 5 down, through the whole
  note, against a knock and upper partials that stay within 2 dB. (Round 9 corrected this: it said first
  that the strike was unchanged and only the sustain lifted.) Where it is lifted, the note is a purer,
  louder tone over the same knock, held as long as the note (at C6 a T60 of 2.0 s against the note's 1.0),
  and each zone does it to its own notes.
- **Not mainly the board's sparse modes.** With the board's modes two and four times as dense above
  300 Hz at the same power, the heard partials' swing falls only from 6.7 dB RMS to 5.7. Two sums of
  randomly signed modes differ about as much however many modes go into them.

The question for round 9, with the research the owner may send: how far a real board's transfer swings
from key to key at one frequency, and how much of the sustain the dry string should carry against the board.

### Questions for the owner

1. **Can you hear the taper now, and is the top's knock right?**
2. **Regions, regions balanced, or neither?**
3. **Did the diagram answer what regions do?**

## Round 9 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano9/index.html`; the owner's soundboard research is `piano9/research.md`.

### What the owner heard in round 8

Board regions are a big improvement, with a halo behind the top notes. The bass hammer moves to round 10.

### What the research says against our board

- **Damping:** ours rose from 2.1 per cent at 100 Hz to 5.5 at 4 kHz; measured boards hold about 2 per cent.
- **Spacing:** ours was 52 Hz apart above 300 Hz, an overlap of 0.28 at 500 Hz, under Schroeder's third.
- **Per-key drive:** one point, or round 8's six random points, where the research builds each key's from a ribbed plate.
- **Evenness:** the base itself steps by a median 2.6 dB between neighbouring keys, up to 9.

### The changes

1. **Damping** flat at 2 per cent, each mode's from 1 to 3.
2. **Spacing:** 25 modes from 60 to 400 Hz at a plate's density, 161 log-spaced to 10 kHz at an overlap of one, 70 in the knock's band.
3. **Each key's drive from a ribbed plate** (a Steinway-D-like layout: 17 ribs, f_g 1355 Hz, a rigid bridge under 300 Hz,
   localised modes above f_g), through 16 or 24 buses.
4. **Voicing:** each key trimmed to the base's register trend.

Each is held to the base's power in every third of an octave.

### What it gave

- **The research's checks are met:** a swing of ±7 dB at a key (±12 at its peaks), the bass bridge 10 dB under the long
  (by a fitted factor), neighbours' mobility 0.4 dB apart.
- **Voiced, neighbouring keys are within 0.5 dB at 80,** but up to 5.5 at 40: the trim is fitted at one touch.
- **What sits behind the top notes, measured** (a finding, not a target: the owner hears it as what a board does). Each treble note's fundamental against its knock runs 5.9 dB rough from key to
  key on the plate board, 6.2 on round 8's regions, 4.6 on the base.
- **Localisation and overlap conflict at 256 modes:** a key sees an overlap of 0.18 over f_g, under Schroeder's third.
- **Rank:** at 24 the worst key's drive is only 6 dB clean; 32 would make it 14.
- **Cost:** 14 per cent of a core at rank 24 here, in scalar double precision.
- **The held treble's bare fundamental agrees with Bensa et al.'s losses.** How much of it should come through the board, against
  the string's direct path, the research does not say; ours is 4 dB under at the median key and is round 10's question.

### A correction to round 8

Section 6 said the strike was unchanged and only the sustain lifted. The fundamental moves through the whole note (at C6 9.8 dB
in the first 100 ms); the knock and upper partials stay within 2 dB. Round 8's page and section are corrected.

### Questions for the owner

1. **How does what sits behind the top notes sound now, against round 8's regions?**
2. **Does the rebuilt board keep what regions added?**
3. **Is the voicing trim needed, or does the plate model alone sound even?**

## Round 10 of the piano

7 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano10/index.html`.

### What the owner heard in round 9

Round 9 "sounds really good", and voicing is needed, especially in the middle register. What sits behind the top notes is
heard as a board's character, not a defect.

### The base

Round 9's change 4: the plate board at rank 24, voiced at 80. Every change carries its own voicing, fitted on its own model.

### The changes

1. **Voicing across touch.** Trims fitted at 40, 80 and 110 to a cubic of round 8's loudness at each touch, linear in the
   velocity between. 1b, each felt also set at pp and ff as the research recommends, is as even in loudness; brightness
   between neighbours is set by the board's per-key response, not the felt, so neither evens it. The worst neighbouring step at 40 falls from 5.5 dB to 0.7, at 110 from 2.1 to 0.5; in the middle (A3
   to E4) at 40 from 2.3 to 0.3. It costs nothing a sample.
2. **The bass hammer.** Refitted first to the published felt but kept at round 2's 4 ms contact, it changed nothing, and
   this round first read the hammer as already right: it brightened by Russell and Rossing's ratio. **That was wrong.** The
   4 ms fit keeps the felt two to three times too dark against their f_max.
   - **2R and 2R0, from the owner's hammer research** (`piano10/research-hammers.md`): Stulov's masses and retarded times,
     each key's felt refitted to Russell and Rossing's f_max at 1 and 4 m/s, interpolated as force at 0.5 and 1 mm, the
     research's strike ratios, re-contact live. A0 then has 54 partials within 40 dB at pp and 115 at ff, to 3.1 kHz (round 2's
     felt: 9 and 18; Russell and Rossing: up to 50 to about 3 kHz; Galembo: over 100 to 4-5 kHz). A0 to E1 widen most;
     C2 to C3 little. It touches A0 for 1.1 ms, where Askenfelt and Jansson measured about 4: the two published targets
     disagree, and the fit follows the research. The bass strikes twice at ff by itself.
   - **Stulov's hysteresis and Russell and Rossing's exponents cannot both hold.** With his alpha the refitted p falls under
     2 and the onsets step, so the core's click rule finds clicks (4 in the phrase; 34 in the top passage over the whole
     keyboard). As a plain power law (2R0) p lands on their p_eff (2.2 in the bass) and on (p - 1) / (p + 1), and it is
     clean. 2R0 is the research hammer used; above B5 round 3's voiced treble hammer stays.
   - **2S:** 2R0 with the voicer's 7.5 per cent scatter, as a separate change.
   - **2b, a study:** the board's mean response falls about 7 dB an octave, where a point-driven plate's radiation is flat.
     Flattening it brightens the whole instrument and barely widens the bass.
3. **The bass's bridge share:** the prompt stage turned down to 5 per cent at A0 to G2, so the upper partials fall 1.0 to 1.8
   times Bensa's (from 3.2 to 6.7). Round 7's reading was right.
4. **Rank 32:** the worst key's drive 14 dB clean, from 6, for about 6 per cent of a core more; barely heard.
5. **A study, less direct sound:** 6 and 12 dB down, the board needs no make-up for the phrase; held treble notes go from the
   board 5.4 dB under the direct sound to 0.6 and 6.6 over. Each key's own board shows (unvoiced, a worst step of 3.5 and 6.2
   dB at 80), and what sits behind the top notes runs a little smoother.
6. **The best is 6R:** 1, the research's hammer (2R0), 3 and 4. 6, with the first hammer, is beside it.

### Questions for the owner

1. **Is the middle even now at every touch?** And 1 or 1b?
2. **Does the bass stop sounding synthesized?** With 2 or 2R? With hysteresis or without (2R0)?
3. **Rank 32 or 24?**
4. **Does less direct sound make the piano truer or duller?**

## Round 11 of the piano

8 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano11/index.html`; the owner's research on how the sound reaches the listener is
`piano11/research-radiation.md`.

### What the owner heard in round 10

The middle is even at every touch, but the knock is really loud in the middle runs. The bass no longer sounds synthesized,
so the bass search is closed (round 10's open candidates for a narrow C2 to C3 stay a note). Rank 32 sounded no different
from 24, and less direct sound made virtually no difference.

### The base

Round 10's 6R at rank 24: the research hammer (the power law), the bass's bridge share, voiced across touch.

### The changes

0. **The knock's level**, -3, -6 and -9 dB from A0, the taper taking over where it is lower. Measured, the knock carries -3
   to -7 dB of the whole note's first 40 ms from C3 to E4 (-7 to -12 at -6). No published figure for its share was found.
1. **The direct path 25 dB under the board**, high-passed at 500 Hz. Switching it moves the phrase's bands by 0.26 dB at most
   to 5 kHz in mono, near the research's 0.2; above 8 kHz the board has no modes and the path shows.
2. **The board's radiation after Suzuki and Giordano**, in place of the 7 dB an octave fall: much brighter.
3. **Three listening points**, two virtual microphones each from the board's mode shapes by a Rayleigh integral. The close
   pair correlates 0.48 at 250 Hz and 0.20 at 500 (DPA: 0.40 at 50 cm) and loses 0.98 dB in mono; the player and the audience
   correlate 0.85 to 1.
4. **The lid and the underside**, in place of round 7's taps, open, half and closed. Open minus closed at the audience passes
   the research's test; the comb is under 2 dB at the close pair and the player (1.1, 1.2), 2.9 at the audience.
5. **The knock placed by key** at the player (up to 3 dB and 0.4 ms), and round 7's key and damper noise as the switch.
6. **The best:** 1, 2, the player, the lid open, the knock at -6 dB placed by key with the key noise. Its top passage is wide
   (1.5 dB lost in mono).

Added the same day, after the owner heard round 10 again (6R better than 6 but its bass perhaps a little too bright; 1b
"much better than 1, pretty crazy difference honestly", 1 "almost muffled"):

0b. **The bass a little darker**, by the hammer, not a filter: Russell and Rossing's f_max targets scaled at and under C2,
   easing back by C4, each felt solved again and re-voiced. On the energy above 1 kHz at A0 to C2, pp and ff (6R -33.7 dB,
   the old felt -76.0), a third of the way back is f_max times 0.56 and two thirds times 0.32; A0's partials within 40 dB go
   from 54 and 115 (pp, ff) to 24 and 54, and 14 and 37. Both are softer than the published spread: Stulov's makers' 2.7 times
   in stiffness moves it only 15 per cent of the way.
0c. **What 1b changed that evenness missed: brightness.** Evenness reads loudness, and both were voiced to it. In the middle
   (A3 to E4, each key's first 300 ms) 1 has 25, 19 and 10 dB less above 2 kHz than 1b at pp, mf and ff, its centroid
   288 against 443 Hz at pp: round 2's soft felt, worst at soft touches. The share above 2 kHz and the centroid there,
   by touch, are now a check beside evenness; the bass steps keep the middle within 0.9 dB of the base.

**The update** (8 Dec, after the owner's first hearing: a thump after every key, "super noticeable" in the middle runs and
untouched by the knock's cut; and from now on, changes as a ladder rather than each over the base):

- **The thump is the knock**, found by rendering the middle run at mf with each part alone or taken out, notes held 0.2 s
  so releases and strikes are read apart. Under 150 Hz, where none of A3 to E4's partials are, the 100 ms after a strike
  carry -7.8 dB of everything; without the knock -20.8, the held note's level; without the board's lowest modes, unmoved.
  Releases are 23 dB under. On Askenfelt's scale (the knock about 40 dB under the partials) ours is 24 to 34 dB under: too
  loud by 6 to 16 dB, and the same 91 Hz tap on every key, bare in a slow run. Round 11's -9 dB left it 32 to 43 under,
  which is why it seemed untouched. A ladder: as now, -6, -15 (Askenfelt's level) and gone. The sound the owner called the
  knock was this thump; what a player might call the knock - a key bottoming, the damper landing - is round 7's key and
  damper noise, heard in a ladder of its own with the thump at -15: the knock alone, placed by key, with the key noise,
  and with it 6 dB louder.
- **The base was already 1b's**: 6R carries 1b's hammer and its voicing across touch, and reads as 1b on the brightness
  check, so section 0 and the best were not rendered again. The best's 3.5 dB step at 64 is B7 to C8, not the middle.
- **The ladder**: the new base (the owner chose the bass a third darker; the knock at -15 dB, its round 10 law lowered,
  since round 11's -6 was aimed at the wrong sound), then each change on top (1, 2, the player, the lid as it was, the
  knock placed, the key noise: the best), each rung voiced on its own model, and the best with each change taken out.
- **Answered:** the bass a third darker ("definitely the best one by far"), the base from now; the player as the
  listening point, the choice to come in the editor with the microphones; the lid waits for the owner's research
  (`piano11/research-lid.md`), for round 12, which waits for the owner's research on what a player hears above 2 kHz.

### Questions for the owner

All answered. The thump at -20 dB ("sounds better"), the knock's level from now on, 43 to 54 dB under the partials and
below Askenfelt's bridge figure by the owner's choice; the key and damper noise ("I can't hear the key noise") out of the
default, a switch for later; the bass a third darker, which "doesn't feel synthesized anymore"; the player as the listening point; the lid
waits for its research.

## Round 12 of the piano

8 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano12/index.html`; the owner's research for it is `piano12/research-player.md`, with
round 11's `research-lid.md` and `research-knock.md`.

### The base

Round 11's best with the owner's answers: 6R's research hammer with 1b's voicing at rank 24, the bass a third darker, the
knock at -20 dB, no key noise (the switch kept), the direct path at -25 dB, the Suzuki and Giordano radiation, at the player
with the lid open.

### Measured first

- **Why the player was dark** (`diag12.py`): the board's radiation efficiency is about one over 1.3 kHz - its power is right
  - but its 256 smooth modes beam in narrow lobes, the player 4 to 17 dB under the hemisphere's mean in every band from
  1.6 to 10 kHz; round 11's normalising over six microphones deepened it, and its 4 cm grid aliases over 4.3 kHz. The
  board's representation, as the research judged, not the bench.
- **Recordings, numbers only** (round 11's page): an anechoic dummy head at the bench puts -17 dB of a middle C's first 300
  ms above 2 kHz, round 11's best -48; BiVib's lid moves the bench's treble by 1 to 4 dB and shortens its early decay closed.

### The changes, as a ladder

1. **The board's high band and the player's seat.** Over 1.2 kHz the points hear the board's own output, a statistical
   radiator, with a broad directivity (the player 6 dB under, the top of the research's 2 to 6) and the player an explicit
   occlusion over 2 kHz, -3 to -8 dB by register. Player minus audience: -6.1, -3.9 and -11.6 dB at 2, 4 and 8 kHz (the window
   -3 to -8, -5 to -12, -6 to -15: 4 kHz 1 dB short). The middle's share above 2 kHz at mf goes from -47.5 to -37.6 dB. The top
   passage loses 2.4 dB in mono against 1.7: the high band's side is wider than two ears 18 cm apart.
2. **The lid, rebuilt** by point: the upper face only; closed, a cavity of seven modes with the leak, its gains and the
   player's leak fitted to BiVib's closed minus open at the bench (nine numbers, 1.19 dB RMS against 1.49 unfitted); open,
   image taps high-passed at 130 Hz with a shadow edge; the short stick's wedge comb; removed, the faces' cancellation.
   Closed is about as loud (-0.5 LUFS at the player), its tail 0.15 s at 150 Hz; every state moves the player's treble by a
   dB or less; the audience's open minus closed falls 6.4 and 5.4 dB at 2 and 4 kHz.
3. **The knock by key**: a key-bottom pulse per voice timed by touch (before the strike at f held at with: no look-ahead)
   into a shared twelve-mode keybed bank through each key's weights, the board through its own, the shank's 260 Hz from A4
   up and a tick at every key; matched to the old knock's contribution under 150 Hz at the owner's -20 dB (kk 8.4 dB). Its
   spectrum falls -14.4 dB an octave over 800 Hz (Keane: -12), neighbours differ by 1.8 dB RMS (the research: 1 to 3), and it
   sits 48 to 62 dB under the partials (Askenfelt: 40; the owner's -20 is below it). Two corrections came from its own
   tests: matched alone it was 20 dB over in the whole sound, and its first spectrum was a thud.

No clicks in any rung (0). Costs over the base, cumulative: 2.8, 2.6 and 7.3 per cent of a core.

**For round 13, the owner's call:** the treble grows 8 dB with touch at C4 where BiVib's grows 19; the hammer's force grows
11 but the strings at the bridge only 7, so the growth is lost in the string model, not the hammer or the board.

### Questions for the owner

1. **Is the best's treble at the player right now?**
2. **Do the lid states sound like a lid?**
3. **Is the knock by key better than one tap?**

## Round 13 of the piano

8 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano13/index.html`; the owner's research for it is `piano13/research-room.md`. Four
changes on round 12's best (with the denormal guard), each rung voiced on its own model, the ladder base, +1, +2, +3, +4 and
the best with each taken out, at the player and the audience.

1. **Brightness with touch.** The loss that did not follow touch was the unison's three string offsets: the hammer met the
   strings in turn, by a time that shrank with speed, and the bridge fell up to 5.6 dB short of the force's growth by partial.
   Mated, it follows within 1.4. But the share above 2 kHz still grows 8 to 10 dB at C4 between v45 and v100 (mated alone, then the best) against BiVib's
   18 (re-measured from 40 ms, as asked: 18, 18 and 16 dB at C3, C4, C5). Stulov's hysteresis moved C4's contact ratio from
   1.27 to about 1.4 and added no growth; not taken. The model's brightness saturates over about 3.5 m/s: round 14's.
2. **The board's drive evened** to the mean over the keys from 1.1 to 3 kHz: neighbour steps C3 to B5 at the board 3.0 dB
   median (was 6.3), 16 at the 95th (target 6 to 8, missed); at the player 7.3 median.
3. **The audience and the room.** The audience's high band 6 dB under and the lid image over eight taps: its body over treble
   10.8 dB (was 1.6; the player 16.8). A near-field room at both points - floor, ceiling and walls from image sources fed by
   the lid's send, a velvet tail to 80 ms - in three sizes, studio the default, the tail fitted to the research's early
   energy. Section F: tail coherence and colour met (the recital hall's over 1 kHz too high, 0.3); the audience's mono fold
   (to 4 dB), the floor's first dip and the ceiling's level missed. The lid's early decay at the bench stays 2.98 s in every
   state: a room ending at 80 ms reaches none of BiVib's 4.8 / 2.9 / 3.7; that is the hall's. A held note still settles. It
   costs 3.8 per cent of a core, over the research's 1.
4. **The high band's side narrowed** to 0.6: the top passage loses 2.1 dB in mono at the best, short of 1.7 (the evened drive
   widened it).

Questions for the owner on the page: is the audience still tinny, can you hear the lid, which room, does a loud note brighten
more like a piano, are neighbouring keys even.

## Round 14 of the piano

8 Dec. A study again: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano14/index.html`, with a blind section first (five versions of the phrase at each point under
letters, round 13's best among them twice, the key closed at the end). The base is round 13's best with its studio; the ladder base,
+1, +2, +3, each rung voiced on its own model, and the best with each taken out.

1. **Brightness with touch, diagnosed.** Not the map: matched on loudness to BiVib's ten velocities, 45 lands at 0.77 to 0.89 m/s and
   100 at 3.0 to 3.5, the base's own. Not the strings, nor anything after them (linear, and the bridge follows the force within about
   2 dB), nor the contact's sampling (the model at 96 kHz reads the same), nor the phantoms (0.1 dB): the hammer. Round 12's is heavy
   for its felt, so the strings end a hard blow's contact and its pulse stops changing shape. **The rung**: the hammer 0.89, 0.71 and
   0.52 of its mass at C3, C4 and C5, each key's felt solved to keep its contact time; the share above 2 kHz from 40 ms then grows 19, 18
   and 17 dB from 45 to 100 (BiVib 18, 18, 16; it grew 13, 10, 7). At the best, change 2's voicing takes C5 back to 12. Across C3 to
   B5 the best's median growth is BiVib's 36th percentile; round 13's was under all of BiVib's keys.
2. **The worst neighbours**: the board's treble a sum of random-sign modes (Rayleigh, a key 15 to 20 dB off by chance), now heard near
   the bridge as same-signed residues; the undamped strings rung by accident of tuning, now stretched with the keyboard as a tuner
   does; and loudness voicing against the board's low modes, now each key's treble voiced at the player. Steps C3 to B5 at the player
   2.6 dB median and 9.7 at the 95th (were 9.5 and 20.3; BiVib's own 3.3 and 10.0); the board 4.4 and 10.7; the audience 3.6 and 15.6,
   hardly better (its lows are its own point's). The worst pairs sit at 2 to 3.2 kHz, not where the board thins.
3. **The studio alone**: 1.2 per cent of a core alone (was 4.1; the research asked under 1); the ceiling -0.2 dB against the direct
   with the lid's and 7.8 lower closed; the floor's dip at 510 Hz; the audience's fold -1.6 (was -3.0; 1 would want the tail's
   coherence over 1 kHz at about 0.45, where section F asks 0.2); the top passage 1.80 and 1.85 dB in mono (1.7 asked; the room's
   reflections most of it; a real piano at BiVib's dummy head loses 1.6 on a single note at the median). **Worse than round 13**: the
   tail is cut over 5.5 kHz and fails section F's colour; the audience's treble is much darker (4 kHz -33.5 dB against 1 kHz, from
   -14.8), so the player now reads brighter than the audience, against the research.
4. **The lid** as it was. Against BiVib band by band: closing it moves the bench's treble about as BiVib's does (-0.5 to -1.2 dB
   against -1.1 to -1.4); removing it barely moves the model's, where BiVib's moves -1.4 to -1.8 in places: under-modelled. Written
   down for later: the lid's state as the piano's send to the rack Reverb, since its audible effect in the recordings is the long ring.

Two click candidates at the best, on a fortissimo C7-C8 chord, under the core's floor; the count's bright-start test cannot judge the
top octave (it reads equal-tempered harmonics). For the port: the hammer table and its contact solve, the near-bridge weights made
once, the stretch on voices and halo alike, the halo's denormal flush (round 5's halo in the base has the same latent cost), the
voicing table, the room's third rate.

Questions for the owner on the page: do soft, medium and loud notes sound like a piano's; are neighbouring keys even now; is anything
at either point worse than in round 13.


## Round 15 of the piano

8 Dec. A study: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano15/index.html`: a blind section first (round 13's, 14's and 15's best at each point under
letters, one twice, the key closed at the end); the ladder base (round 14's best), +1 to +5, each rung voiced for loudness on its
own model; the best with each taken out; the brightness at three anchors under letters; the velocity figure; pedal clips.

Round 14's rungs darkened the mf phrase's share over 2 kHz, player / audience: the lighter hammer -4.0 / -4.6 dB, the treble voicing
0 / -0.8, the studio -0.7 / -6.0.

1. **Re-voiced, halfway** (the owner's change: round 13 too bright, round 14 too dark). The lighter hammer, now carried to C8, and the
   keys' evenness kept, the dull keys raised (a treble voicing to a cubic target, -15 to +20 dB), and an anchor on every voice - an
   RBJ high shelf at 1.8 kHz (+9.8 dB) and a low shelf at 300 Hz (+4.5) - with the halo through each point's 3 kHz tilt, since the
   undamped strings carry nearly all of the phrase's treble. The share over 2 kHz -20.9 dB at the player and -22.1 at the audience
   (halfway -21.5 and -22.7); the centroids 387 and 400 Hz (halfway 367 and 389). The anchor was found on a trial voicing and the
   best's own loudness fit moved it: 0.6 dB bright, and the player's centroid 5 per cent over halfway and over both rounds' (which
   lie within 7 Hz). Growth with touch, each key's median 14.8 dB against BiVib's 15.9. Loudness evenness: every key within 1.4 dB
   of the fit at every touch, the middle within 0.6. Neighbouring steps at the player 4.2 dB median and 12.7 at the 95th (round 14:
   2.6 and 9.7; BiVib 3.3 and 10.0): worse, the price of the raised keys; the board's 3.8 and 8.9.
2. **The audience's treble**: 4 kHz -21.5 dB against 1 kHz (round 13 -14.8, round 14 -33.5), the player 3.8 dB under it, the right
   way round; the research's 5 to 12 not reached.
3. **The knock**: not the knock itself, which is even key to key (its level alone falls smoothly, -18.9 to -23.1 dB): C5's loudness
   trim of +7.8 dB lifted its attack thump with the rest. A Linkwitz-Riley split at 0.7 of each key's fundamental gives the part
   under it the neighbours' median trim. C5 now 1.6 dB off its neighbours (was 8.2); the thump's steps 2.0 dB median and 6.6 at the
   95th (3.3 and 11.6); no key more than 7.5 off its neighbours (D3 +7.5, C4 -7.0). C6, the top figure's first note, needed the
   lighter hammer carried past B5 (4.6 dB over its neighbours).
4. **The room's tail at half rate**: its colour 2.2 and 2.0 dB at the two points (section F: 2; at a third, 4.8 and 7.3), for about
   0.4 per cent of a core more.
5. **The pedal**: continuous dampers (a gap from the damper's height, a rubbing load, a buzz near contact and a landing), a shared
   sympathetic bank at a quarter of the rate (A0 to G6, partials under 4 kHz, stretched, +2 dB, a 550 Hz corner), una corda (the third
   string's share 0.1, the hammer harder), sostenuto, and a voice limit stealing the quietest over 5 ms. Lehtonen 2007: C4 +4.5 s, A4
   +2.5, C2 -2 per cent, C3 -2, C6 +3. Part-pedalling's three stages, G2's tail 1.4 s on rising 40 dB from no pedal to 0.2 and
   levelling by 0.35. Una corda: less beating (0.3 against 1.5) and a relatively larger aftersound (19.9 dB under the attack against
   24.8). Sostenuto holds the bass (-25.2 against -50.8 dB at 2.5 s) while staccato over it stops. No clicks: the pedalled phrase,
   a pedal pressed and let go mid-note, 64 voices stolen. A pedalled passage costs 39, 47 and 57 per cent of a core at 16, 32 and
   64 voices; the bank alone 1.5.

For the port: the voicing is three tables a voice editor would show (the loudness trim by key and touch, the treble voicing by key,
the keyboard's anchor - the brightness knob); the thump's split is a voice; the hammer table runs A0 to C8 and moving a mass means
solving its felt again; the dampers drive piano2's loop gain and low pass from outside, so the voice stays; the bank is shared, at a
quarter of the rate, set every 64 samples; flush every resonator a muted voice leaves; 64 voices pedalled is the budget to plan for.

Questions for the owner on the page: which do you prefer blind; does the pedal sound like a piano's (the ring, half-pedal, una
corda); is the knock even now; is anything worse than round 14.

## Round 16 of the piano

9 Dec. A study: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano16/index.html`. It has a blind section first (round 15's best and round 16's at each point under letters, one twice, the key closed),
the ladder (round 15's best, +1, +2, +4, +5), the best with each change taken out, the pedal's new fixtures, the knock's diagnosis by ear, the
brightness control at seven positions, and the velocity figure. The brief, `research.md`, has had its tags checked against Lehtonen's thesis and papers.

1. **The dampers without their added noises.** The landing's 8 ms burst and the rub's buzz are out; no measurement supported either. Part-pedalling's
   three stages stay, since they are the damper acting on the string's loop. No damped note's loudness moved (0.000 dB), so this rung keeps round 15's voicing.
2. **The pedal made audible.** Round 7's duplex lengths rang undamped at the board's full level and filled 300 Hz to 1.7 kHz with the pedal up. So Lehtonen's
   residual rose 0 to 7 dB on round 15's best, where he measured 5 to 30.
   - **The changes.** The duplex is 30 dB down, and the bank's strings are pairs mistuned by 0.3 to 3 cents.
   - **The residual now.** It rises by a median of 17.8 dB (C4) and 16.9 (C6) on Bark bands 4 to 11, and falls to 0.2 dB by 2.3 to 3.2 kHz.
   - **The damped strings.** The bank's gain is unchanged, and Lehtonen's damped-group ratio is met: -32.0 dB for A0 to C2 (his -30) and -42.0 for C6 and D6 (his -45).
     The null takes the bank out, and the ratio falls to -68 and -74.
   - **Released notes.** A note let go under the pedal stands 36 / 55 dB (C3) and 30 / 42 (C4) over the same note damped, 0.5 / 1 s after. C5 stands 19 / 22 and **fails** its 20 / 25.
   - **The fixtures.** Four chords held only by the pedal stand at least 21 dB over unpedalled between chords. A chord let go stands 35 / 48 dB, and a broken chord 38.
     The legato line's check reads nought and **fails**: as written, it measures the note being played.
   - **What falls short.** C4's rise over 1 to 5 s is 17 dB, where Lehtonen reads about 10. Under 300 Hz the board's own 66 and 79 Hz modes hold the rise under 5 dB.
3. **The knock, measured and left.** The measure covers pp, mf and ff, timed from the model's key-bottom, in three bands, with ISO 226 loudness over the tone's
   Bark-scale masking. It had to name C5 at every velocity before anything was fixed. It did not. Measure A puts C5 +5.3 / +4.3 / +3.7 phons over its
   neighbours, and D#5, C#4 and B5 stand higher. Measure B (exactly what the knock parts add) puts C5 +2.7 / +3.5 / +3.9, C6 +10.6 to +13.1, C4 +8.3 to +13.6
   and D3 up to +16.1. So the knock is unchanged, and the page asks which of four C5s is the knock the owner hears. C5 has no longitudinal components in
   the model (none above G#3).
4. **The treble voiced again on round 16's own model.** Round 15 fitted its table before changing the hammer and the loudness. Neighbouring steps, median / 95th:
   - The player: 4.2 / 12.7 (round 15) to 2.2 / 9.7 after this rung, and 2.3 / 10.7 on the best.
   - The audience: 3.8 / 11.2 (round 15) to 2.6 / 10.6, and 2.9 / 11.2 on the best. The audience's 95th is not won back.
5. **The brightness, a control.** It stands for the hammers' voicing: a 1.8 kHz high shelf and a 300 Hz low shelf on every voice, the same at every velocity.
   - **Travel.** Seven positions, from half a span darker than round 14 to round 13. The share over 2 kHz runs -25.8 to -19.0 dB at the player and -25.9 to -19.0 at the
     audience, 1.0 to 1.3 dB a step. Loudness rises about 0.5 LU a step.
   - **The default.** Round 14's, found on the final voicing: -23.3 dB at the player (round 14's -23.8; 0.5 dB bright after two passes, accepted).
   - **The audience.** The default reads -23.4 there (round 14's -28.4), because the audience's own band was left as round 15 had it.

Costs, per cent of a core. Each rung over the base, 16 voices held: +1 -0.5, +2 +0.9, +4 +1.2, +5 +1.4 (within the clock's noise but for the pedal). A pedalled
passage at 16, 32 and 64 voices: 42.1, 50.3 and 60.9. Round 15's best, measured beside it: 40.1, 47.3 and 57.5. The bank alone costs 3.1 per cent with pairs
and 1.6 single; the duplex 0.75.

For the port:
- The dampers add no sound of their own.
- The bank is shared at a quarter of the rate, each string two modes.
- The duplex is 30 dB down, or could go.
- The brightness is one knob over two shelves, seven marked steps.

Questions for the owner on the page:
- Blind, which do you prefer?
- Can you hear the pedal now?
- Do the releases still sound synthetic?
- Which C5 is the knock?
- Where would you leave the brightness?

## Round 17 of the piano

9 Dec. A study: nothing under `core/` or `web/scope.html` moved, no preset changed. The page is
`web/docs/listening/lead-over-bed/piano17/index.html`. It has a blind section first (round 16's best and round 17's, one twice, the points in different orders),
the ladder, the squeak (the high keys let go and the four chords at both points, round 16's against 17's), the legato line, the brightness
control at seven positions at both points and three velocities, and C5 in the velocity figure.

1. **The squeak.**
   - **What it was.** Round 15's damper moved each string's one-pole loop filter as it landed and rubbed. The loop lengthened, so the pitch fell: through the damped
     decay, the fundamental 30 cents at G5, 38 at C6 and 52 at E6. With the low pass frozen it held within a few cents; with the gain frozen nothing changed. The measure
     found it before anything was fixed.
   - **The fix.** A symmetric five-tap FIR crossfaded in by the damper, its delay two samples at every setting, behind a switch in piano2.h that is off for earlier rounds.
     A held note is the same to the bit.
   - **The check.** Partials 1 and 2 through the landing, no pedal, the pedal let up and part-pedalled. Round 17's best: 5.1 cents at worst. Its null, round 16's best: 21.1.
   - **The cost.** The damped decay is a little brighter in the middle (5 to 6 dB over 2 kHz at C4 and C5), and rung 1 costs 0.4 per cent of a core.
   - **Above the dampers.** The model damps to E6, inside the research's D#6 to G6, so no key is damped above a real grand's dampers.
2. **The legato line.** The check reads each released note at its own partials. Under the pedal they stand within 1.6 dB of the same keys held (the null, no pedal:
   38.5 dB away). At a pedal change the old bar falls as keys let go would, within 0.1 dB (the null, no change: 12.1). The overlap was right already, so nothing changed;
   the squeak at every pedal change may be what was heard.
3. **The brightness as the felt.** Every hammer's K is scaled from a quarter to four times in seven equal ratios, the default round 16's.
   - **The phrase.** Its share over 2 kHz runs -35.0 to -18.1 dB at the player (round 16's span: 6.8), 4.3 dB a step at the dark end and 1.3 at the bright end.
   - **By velocity.** On C4 the span is 31 dB at pp, 24 at mf and 15 at ff, as felt behaves.
   - **Where it fails.** One step at pp in the figure goes the wrong way (positions 1 to 2), and single treble notes move unevenly.
   - **The audience.** Its band is left as round 15 set it.
4. **C5 in the velocity figure.** Its +6 dB trim puts it on the line, not over it. Alone at mf it reads -29.9 LUFS, between G4 (-28.4) and E5 (-30.8), on a line that falls
   about 1 LU a note up the figure; at its neighbours' trim it would read -36.0. The knock is not touched.

Costs, per cent of a core. A pedalled passage at 16, 32 and 64 voices: round 16's best 41.9, 49.7 and 60.1; round 17's 42.4, 49.7 and 62.8. Rung 1 over the
base: +0.4 with 16 voices held, +0.25 over 40 staccato releases.

**The owner's answer: the squeak is unchanged.** The glide was real and is gone, but it was not the sound. The check agreed with the ear on where, not on what.
A check that the owner's problem passes is not proof that the problem is gone.

Questions for the owner on the page:
- Blind, which do you prefer?
- Is the squeak gone?
- Is the legato line right now?
- Are the brightness's ends a real dark and a real bright piano?
- Does C5's table match what you hear?

## Round 18 of the piano

9 Dec. A diagnosis round; nothing under `core/` or `web/scope.html` moved. The page is `web/docs/listening/lead-over-bed/piano18/index.html`.
It leads with the ablations: the four chords at the audience (no pedal and pedalled), C5 alone and the mid figure, each with one of twelve
things taken out, for the owner to say which loses the sound. Then the questions. Then C5 on its own: clips that separate the press from the release, its onset measured, and the figures with C5 alone
changed eleven ways. Then the measure, the candidate fix with a blind test, and the brightness.

- **The measure.** Every release since round 15 adds treble between the partials (3.2 to 6.4 kHz, peaks near 4 kHz, the loudest 35 to 40 dB
  under the chord's peak). Round 14's does not. It goes with the damper's contact smoothed over 3 ms or its bounce taken out, and with no damper.
  - **The check.** The candidate fix (both) leaves nothing measurable. Its check: the four chords' releases and C5's add nothing between the
    partials above -70 dB (nulls on round 17's best: -37.5 and -61.2).
  - **What it costs.** It changes part-pedalling at G2, and costs more than it should (an exponential a sample in the study code).
  - **What the measure cannot do.** Pedalled, it cannot see the landings, so the pedalled clips rest on the ear.
- **C5.** Its first 10 ms is 2 dB louder than its neighbours' at the player and 5 to 7 at the audience, and darker, at every velocity. That fits its +6 dB
  trim. Round 16's test, each C5 matched alone, could not show the trim.
- **The brightness.** The dark end is 12 to 14 dB lower, using round 16's shelf below a sixth of the felt's stiffness. Every step moves one way at
  pp, mf and ff at both points (positions 1 to 7, phrase at the player: -45.2 to -16.7 dB over 2 kHz).

Costs, per cent of a core. A pedalled passage at 16, 32 and 64 voices: round 17's best 42.2, 50.2 and 61.0; round 18's 43.6, 52.3 and 66.6.

## Round 19 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved. The page is `web/docs/listening/lead-over-bed/piano19/index.html`. It leads with C5: the
figures moved down and up a semitone and a tone, C5 in other contexts, each clip naming the note to hear. The base sound is round 18's best
to the bit, so there is no blind section.

- **The damper.** Round 18's best is the base. Computing its smoothing once takes its cost from 44.3 to 39.9 per cent of a core over 16 held voices (round 17's 40.0).
  - **The checks.** Round 18's squeak checks pass, and their nulls on round 17's best fail.
  - **Part-pedalling.** The three stages are held by a new check: at pedal 0.2, G2 and G3 fall 2.4 times faster than at full pedal; with no damper the ratio is 1.0. The range widens on G2 but still brackets Lehtonen's 0.5 mm.
- **C5 follows the key, with C#5.** These are the two keys whose treble voicing hit the fit's floor. Their trims lift the attack with the body.
  - **At the audience** the attack stands 7 to 8 dB over its neighbours' while the body stands 8 under.
  - **The ear test.** It moves the trim onto the fundamental. Nothing is fixed until the owner hears it.

Costs, a pedalled passage at 16 / 32 / 64 voices: round 19's base 44.2 / 53.6 / 68.4 per cent of a core; round 17's, measured beside it, 47.4 / 56.4 / 68.4.

## Round 20 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 19's to the bit. The page is
`web/docs/listening/lead-over-bed/piano20/index.html`.

**Round 19's C5 measure was wrong.** The owner's answers contradict it: moved, C#5 measured loudest and knocks least, while B4, A#4 and D4
measured little and knock. A check that agrees on where is not proof of what.

So round 20 takes parts out one at a time, the method that found the squeak in round 18. It has three knocking clips (the mid figure, the mid figure up a tone with D4
first, the top figure) and a control (the top figure up a tone, D5 first), at both points. The eleven parts:
- the felt softened
- round 14's hammer table
- the duplex
- the room
- the audience's tilt
- the per-key trims flattened
- the treble voicing table
- the knock and thump
- the direct string sound
- the undamped treble
- round 15's thump split

No measure ranks round 19's clips as the owner did: the best of seven onset features reaches a rank correlation of about 0.5, no better than round 19's own. So the ears decide, and no fix is offered.

The damper's two ways (the base, and the bounce kept) are offered side by side for the owner to choose.

## Round 21 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 20's to the bit. The page is
`web/docs/listening/lead-over-bed/piano21/index.html`.

The owner's round 20 had no room take most of the knock away at the audience and nothing help at the player. This round splits the room at the
audience, on the mid and top figures with the up-a-tone control: its early reflections, tail, shelves, level and resampling.

The room there is strong and early: within 50 ms its reflections carry about the direct sound's energy, at 6.5, 9.3 and 17.4 ms. But it adds as
much at the control as at C5, so no measure built on it is trusted. At the player, round 20's nine parts are stripped at once and put back one at a
time, and the voice's core is changed one thing at a time (hammer mass, the felt's exponent, the radiation shaping, the player's tilt and
occlusion). No fix; the ears decide.

## Round 22 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 21's to the bit. The page is
`web/docs/listening/lead-over-bed/piano22/index.html`.

The owner's ladder in round 21 named the per-key trims and, most, the keybed knock and thump. The code shows neither is scaled by the
key's own trim. The knock has one level for the keyboard; the thump takes the median of the seven trims around it.

Measured on its own, the knock is negligible (20 dB under the thump). The thump does not single out C5: F#5, C4 and C6 stand out more, and a
null giving every key C5's knock changes nothing. With everything stripped, C5's attack is level with its neighbours' and its body 9.5 dB under at the player.

Four candidates are offered as ear tests on three knocking clips and the control:
- a, the thump's level smooth across the keys;
- b, a and 6 dB lower;
- c, the treble voicing without its floor, which cut C5 to the new limit instead and left its loudness fit 4.7 dB off;
- d, a and c.

c and d are also heard blind against the base on the phrase. No check or bound changed.

## Round 23 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 22's to the bit. The page is
`web/docs/listening/lead-over-bed/piano23/index.html`.

Round 22's candidates changed nothing, and the owner could not tell the base, c and d apart blind, so they are dropped. This round asks whether
the knock is in C5's first 30 ms or in the hollow body after it.

1. **The onsets swapped.** C5 is rendered struck with D5's settings and D5 with C5's, each keeping its own strings and pitch. The first 30 ms is
   joined to the key's own body by an equal-power crossfade, with no click. Heard alone and in both figures, at both points. Most of what moves
   is level: C5's trim is +7 and D5's -8, so C5's onset with D5's settings is 8.6 dB quieter, and D5's with C5's 11.8 dB louder.
2. **The hollow filled.** C5's and C#5's body is raised +3, +6 and +9 dB from 30 ms, the onset untouched. Heard on the two figures and
   A4 to D5, with the control.
3. **The voicing smoothed.** A seven-key median, then a cubic, through the treble voicing; the loudness refitted, leaving at most 0.3 dB, where the
   base leaves 1.6. C5's and C#5's treble rises 20 dB off its floor, and C5's trim falls from +7.3 to -0.2. Smoothing the trims as well leaves the
   loudness up to 10.4 dB uneven, because they correct a jagged instrument. Both are heard as ear tests and blind on the phrase and the four chords.

No check or bound changed.

## Round 24 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 23's to the bit. The page is
`web/docs/listening/lead-over-bed/piano24/index.html`.

**The knock is not a C5 fault.** The owner heard D5 knock with either onset and every note of the A4 to D5 run knock: it is how notes in
this register start. Rounds 19 to 23 treated C5 as the odd one out. Measured, C5 is the most prominent because its string onset is the
quietest at the player, 29.6 dB down at mf against 21.5 to 26.2 for its neighbours, with its thump only 2.4 dB under that.

The owner judged ours too loud and the wrong kind against a real piano. So this round:

- reads the literature on the onset's transients (`piano24/research.md`, from search extracts and later papers' accounts; the primary pages could
  not be reached);
- takes our onset apart into its string, thump and keybed knock, G4 to E5 at three touches and both points;
- offers, on every key:
  - (a) every onset 3, 6 or 9 dB lower;
  - (b) the parts found outside the published range brought into it, one at a time and together: the knock 11 dB lower, the knock at
    Askenfelt and Jansson's timing, and the thump kept under 330 Hz;
- adds a chromatic scan from G3 to C7.

No transient's level against the tone is published, so "too loud" is left to the ear. The touch precursor is missing from the model and not
invented, since its spectrum is not published. (a) at -6 and (b) together are heard blind on the phrase and the chords. No check or bound changed.

**The diagnosis against a real piano** (the owner's addendum). The University of Iowa's Steinway model B samples (G3 to C7, pp, mf and ff) were
read outside the repository for diagnosis only. Nothing was derived from them and none of their audio is on the page. They were compared only
within each note, since the microphones stand elsewhere.

In G4 to E5, our start is 14 dB too heavy under the note at the player: the thump, at the right time but the wrong level. The excess fades
towards the top, because a real note's low band rises 7 dB an octave against its partials and ours is flat. Our start is 5 to 7 dB too light in
its partials. Its bite over 2 kHz swells in over about 9 ms, up to 30 at E5, where a real one is there in 2 to 3; that swell is in the string voice.
So (a), which lowers the whole start, helps the thump and harms the partials. The thump under 330 Hz acts on the right part. Nothing was fixed
from these numbers.

## Round 25 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved; the base is round 24's to the bit. The page is
`web/docs/listening/lead-over-bed/piano25/index.html`.

The owner's scan put the knock at A#4 to C5, where round 24's diagnosis found ours furthest over the Steinway. The ear and the measure agree.
Nothing in round 24 moved the knock, because our thump was the voice's own part under 0.7 f0: it followed the note and, around B4 and C5, took in
the string's own onset.

**The thump, rebuilt as the structure's response.** The hammer's contact force drives four resonators at Askenfelt's structural frequencies
(100, 95, 330 and 250 Hz), whatever the key, and the voice's old part is dropped. It is offered as a ladder of four levels for the ear.
- G4 to E5's low band falls from 8 to 16 dB under the partials (the Steinway: 22), and B4 from +3 to -13.
- What is left is mostly the keybed knock. With it 11 dB lower too, G4 to E5 reads 20 dB under.
- The band still does not rise across the register as a real one does.

**The late bite is not a bug, and round 24 named the wrong part.** The voice's bite is prompt. The late energy over 2 kHz is the undamped
strings' sympathetic ring and the room's reflections together; with both out the bite is prompt. They are offered as diagnoses, since the room
is the listening point's.

**An older confound.** Round 16's `nolow16` also silenced the board's modes under 150 Hz, through the renderer's substring switches. It moved
rounds 16 to 24's thump readings by up to 1.6 dB and changed no conclusion.

No check or bound changed.

## Round 26 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved. The page is `web/docs/listening/lead-over-bed/piano26/index.html`, a playable
study piano.

The new thump did not take the knock away at any rung, and blind the owner could no longer choose: "it's getting very hard to choose when
I can't actually play it myself." So the knock rounds stop here. Round 25's piano is now playable in the browser, with every part they
took apart on a switch, so the owner can find the knock by ear while playing:
- the thump (old, new with its level, or off);
- the keybed knock's level and timing;
- the sympathetic ring;
- the room, with its early reflections and tail;
- the duplex;
- the trims and the treble voicing (as is, flat, or smoothed);
- every onset lowered;
- the hammer's felt and mass, and brightness;
- the listening point;
- a solo for each part.

**How it is built.** Round 25's renderer is made a block engine by a generator, `make_engine.py`. Its `main()` becomes a C++20 coroutine
that yields after each block, so the engine is the renderer's own text. It runs as WebAssembly in an AudioWorklet.

**The tests** (`test26.py`, 62 checks, each nulled):
- The native engine matches round 25's renderer to the bit. The worklet in Chromium matches the native engine within a float32 step,
  differing by 9e-10 at most, because WASI's maths library differs from glibc's.
- Every switch moves the sound.
- The solos sum to the whole within -149 dB at the audience.
- At 16 voices, Chromium counted no underrun in 30 s in every run after the worklet's fixes. 32 underran, so 16 is the default.

**One shared header changed:** `piano2.h` gains a dispersion-fit cache, off by default, which leaves every earlier round the same to
the bit.

No check or bound changed.

## Round 27 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano27/README.md`; the
switches are on round 26's playable page.

Playing round 26's string solo, the owner found the knock in minutes: "The string on exactly C5 and Db5 have a much much louder knock than
anything else does." Every per-key input of the string voice was listed side by side, B4 to D5.
- **The dispersion fit converged** and is not peaky there.
- **The loop filter, the hammer's stiffness and the strike point** change from C#5 up, so they take in D5 too.
- **Only the loudness trims and the treble voicing jump at exactly C5 and C#5:** the trims 15 dB over B4's and D5's, and the voicing on
  its -15 dB floor.

**What the ear named, measured.** In the string solo, C5's and C#5's first 40 ms under 0.7 f0 (the blow's own low thud, which the string
keeps through its split) stand 18 and 13 dB over B4's and D5's, at both points, while their bodies are level. The cause is the trims. They
make up a dip at those fundamentals at the player with a gain on the whole voice, so the thud, which is not in the dip, is lifted 15 dB.
- The neighbours' trims remove the thud's excess but leave the notes 19 dB weak.
- The neighbours' voicing or hammer change nothing.

**A fault, not a voicing choice.** The proposed fix puts the two keys' voice on their neighbours' line and the rest of the trim as a peak
at the fundamental. It brings the thud level with the neighbours (within 1.3 dB) and keeps the body where it was. It is a switch on the
page, not built into the base until the owner hears it. `test26.py` now holds 71 checks, all passing.

**Round 27's addendum.** The owner heard no change with the trims or the voicing flat, and was right. A trim is one gain on the thud and
the note alike, and C5's and C#5's thud over their own bodies is the same flat or not (31 and 30 dB at the player, against at most 25 for
the rest of A4 to E5). The string voice's own output is clean at every key. What differs is the path from the bridge to the player's ear:
C5's and C#5's fundamentals arrive 8 and 10 dB down, so their notes are quiet under a thud that is not. The proposed fix lifts only the
fundamental, which is why it works (14 and 16 dB). The trims and voicing are marked ruled out on the page.

## Round 28 of the piano

9 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano28/README.md`; the ladder,
a trill player and a blind are on the playable page.

The owner found round 27's lift-the-fundamental removed the knock but made C5 and C#5 sound "more like an EP" and jump in level in a
trill, and the neighbours' trims made them too quiet. The measures agree:
- the fundamental 34.7 dB over its next partials, against 1.8 to 22 for the neighbours;
- trill steps of 4.4 dB, against 0.3 to 0.6 as built.

So the fix was sought in the board's path, keeping the notes level, as a ladder:
1. **C5 and C#5 drive the board from the neighbours' places, with a plain level.**
2. **The dip in the board's response at the point gently filled for every key.** It is one peaking EQ read off our own board model:
   +8.2 dB at 515 Hz at the player.
3. **Both.**

**None removes the knock by the measure** (the thud over the note's own body). The dip fill brings C5 within the rest of A4 to E5
(31 to 24 in the string solo) without turning it fundamental-heavy. It cannot reach C#5, whose dip is at 554 Hz at its own place on the
bridge, invisible in the average over places. The rungs keep the notes level (trill steps of 0.2 to 2 dB).

The brief's rung 1 rested on reading the owner's "trims from the neighbours" as the places switch; the write-up says so.

The next step, not yet taken, is a less ragged board response near 500 to 600 Hz, so that no drive point falls in a narrow notch. No
check or bound changed.

## Round 29 of the piano

10 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano29/README.md`.

**The board's loss near 500-600 Hz** (every key, each mode's power kept) does not fix C5 and helps C#5 only part way. At ×6, in the string
solo at the player, C#5 goes from 30 to 23 and C5 from 31 to 34. C5's dip is a cancellation between modes of opposite sign at its place
and the player's ears, which broader modes deepen. Round 28's fill is still needed. The way left that is not key-specific is a listener
averaged over a small area, in place of round 11's two points.

**C6 to E6 had no knock because of round 15's hammer splice at C6.** Its felt there is ten times softer, matched to the old heavy hammer's
contact time, so C6 to E6 are struck by a blow half as long again as B5's (1.12 against 0.75 ms), softer and darker, until G6. The proposed
fix crossfades the felt from B5's into round 15's by G6. The contact is then continuous (the largest step 0.04 ms), with the trims
re-levelled to keep each key's loudness.

Both are switches on the playable page, with B5-C6 and E6-F6 in the trill player and a blind of each.


## Round 30 of the piano

10 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano30/README.md`.

**Every key, swept** (`sweep30.py`, the owner's ask: a list to confirm by ear rather than a search). Every key at both points was
measured for thud, onset, loudness, brightness, decay, board and room path at its fundamental, and hammer contact. A key is flagged
for a path dip or peak with the thud moving to match, for a heard measure far off its neighbours' line, or for a step in its hammer.

The four known keys flag. The null (paths an octave away) does not, and the C6 splice flags only with the hammer as it was.
C5 and C#5 have the two deepest board dips on the keyboard at the player.

33 keys flag at the player. New and largest:
- **F#6**, about 4.5 dB under its neighbours;
- **A1**, whose hammer contact steps up 63%, more than C6's splice did;
- **B5**, C5's kind and B6's together;
- **D3** and **D2**, C5's kind in the bass;
- hammer-table steps at **F#2**, **C#3** and **A#5**.

They are on the page as a figure and a table, and in the trill player.
Round 29's crossfaded hammer is now the base, with *As is* kept as a switch. Which of round 29's blind treble versions the owner
preferred is not known.

**B6's knock is mostly the room's.** At the player, its fundamental (1984.8 Hz as played) falls in a notch of the room's response:
11 dB under its neighbours' at the left ear and 7 at the right. The board's own path costs it 4 dB at the left ear and nothing at
the right. In the treble the room carries much of the sustain, so B6 keeps its onset and loses part of its body: C5's shape, by
another path. It is not the hammer's crossfade (complete at G6), the halo, or the dampers.

The notch comes from the room's short, fixed tail. Every held tone meets a gain of its own there, and C5 also sits in one at the
player (-11 dB), on top of its board dip. Another seed moves the notches, but across ten seeds the shipped one is the most even.
The page offers seeds 11 and 3 as a probe, not a fix. A real fix would smooth the room's response to a held tone; that is for a
later round.

**The listener averaged over a small area** (a ball 10 or 20 cm across, round 11's Rayleigh integral over 33 points) changes no
key's loudness by more than 1 dB and leaves the top octave's brightness alone. It does not reach C5's and C#5's dips at the player,
which are cancellations at their drive places on the bridge, so round 28's fill is still needed. At the audience, the 20 cm ball
halves C#5's standout.

On the page: both ball sizes at each point, the room's seed as a probe, and A#6-B6 and B6-C7 in the trill player. There is no
blind, since nothing new is proposed for the base.

## Round 31 of the piano

11 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano31/README.md`.

The owner listened through the sweep's flags. They confirmed D2 (the strongest yet), C5, E6, F#6 and B6, and cleared B5 and F7. They
also asked why everything from F6 up rings after release when E6 and below cut off at once. The sweep gained the release, dropped the
onset as a flag on its own, and now flags all five confirmed keys and not F7.

- **D2 is the last string on our bass bridge,** with D#2 the first on the long one. From the bass bridge's end the board answers D2's
  fundamental about 30 dB under D#2's. There are two switches. The C2-C4 fill (round 28's, over the owner's range) lifts D2 and D3 about
  10 dB but makes D2 6.6 dB louder at full. The break's blend lifts D2's fundamental 10 dB with its loudness kept; on the numbers it is
  the better fix for D2, and the fill the better for D3.
- **E6 is our last damped string,** and every damper from C4 up stopped its string in the same 0.12 s. A taper of the top damped
  octave (0.6, 1.5 and 4 s) lengthens C6 to D#6's release step by step. E6 resists, because its own strings' beating dips just after
  its release while F6's rise; part of the edge is that, not the dampers.
- **F#6 is 4.2 dB under its neighbours,** and a trim brings it level. By the meter, the treble falls more gently than the middle, so the
  steeper fall the ear hears is offered as a ladder (1 or 2 dB an octave over C6). E6 measures no quieter; its cut-off is the suspect.
- **The room moving** (two draws of the tail crossfaded at 0.4 Hz) clears five treble loudness flags and eases B6 a little.

All of it is on the page as switches, the sweep with each switch, a release player and a blind of each change.

## Round 32 of the piano

11 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano32/README.md`.

**The base** is now everything accepted: the hammer crossfaded from C6, and the top dampers tapered to 1.5 s.

**The page** now shows only this round:
- **The base** in one line at the top.
- **Four switches:** C5 fix, A2 fix, treble levels, and the room moving for B6.
- **Two ways of listening:** the string solo and the listening point.
- **This round's trill pairs,** the release player, and a blind of what would change the base.

Every earlier switch is still in the engine and the tests.

**C5's knock is its trim lifting the blow.** In the string solo C5's thud is 16 dB over B4's and 20 over D5's, while its body is
ordinary. The board answers C5's place as it answers its neighbours'. But C5's loudness trim is +7.3 dB against B4's -13.5: it makes up
the board's dip at C5's fundamental, and lifts the hammer's broadband blow with it.

A drive spread over the unison's three strings and the bridge's width, from our own plate model, changes nothing. At 523 Hz a unison is
a point to the board.

**The C5 fix** does three things:
- every key trimmed over the smooth trim line plays its first 15 ms at that line;
- at the player, round 28's fill;
- C5's and C#5's levels are re-solved.

C5's thud over its body goes from 31 to 19, and C#5's from 30 to 16, with no EP colour, the same loudness and trill steps of 1.5 dB at
most.

**A2 is C5's opposite.** At the player the board peaks 17.7 dB at A2's second partial, 219.9 Hz, which is also A3's fundamental. A2 and
A3 were trimmed down for it and lost their attacks: A2's onset is -8.8 dB against about -1. The fix cuts the peak and brings A2 and A3
back to their neighbours' loudness, which restores their attacks. The costs: trill steps of about 4 dB at A2, and 1.2 dB off the
neighbours.

## Round 33 of the piano

11 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano33/README.md`. The round
follows an independent review of the model (`review33/REVIEW.md`), whose plan for rounds 33 to 35 the owner approved, with a rule of
their own: no per-key patching. The base is unchanged; every change is a switch.

**Headroom.** A forte chord no longer clips. The worklet plays the engine times a half through a lookahead limiter at -1 dBFS: ten notes
at v127 under the pedal had peaked at +18 dBFS at the audience.

**The page.**
- Every key from A0 to C8 plays.
- The listening point changes while notes sound: the engine now holds both points' ears and crossfades them, steady on either one to
  the bit.
- This round's switches act on held notes.
- A Figures row plays the review's listening list.

**The bass's bridge** (switch 39, three rungs).
- Round 10 had cut the bass's coupling to a twentieth, and the bass lost its two-stage decay.
- A bridge whose loss falls with frequency, at one law for every key, does not bring the second stage back by itself, and neither does an
  unequal strike (measured). A bass unison's out-of-phase motion turns audible only over tens of seconds.
- What does: each string's horizontal polarisation, on the bridge's other direction. Rung 2 gives two stages at every key from A0 to C4,
  takes away the step across C#3-G3, and keeps the upper partials' fall.

**The board's low modes** (switch 40: x2, x3, x5 their loss).
- The model's 1-3 per cent loss factor is already the published mean for an assembled piano; the review's figure, x3, is at the top of
  the published spread for these modes.
- Rung 2 (x3) takes C5's boom down 26 dB and the hum after staccato low notes down 13 to 22 dB.
- It leaves the 220-260 Hz cluster at +13 to +16 dB over its band at the player (the review's target was 6-8). That height is the
  point's, not the modes' Q: round 34.
- A2, A3 and C4, trimmed against the cluster, come out 5 to 9 dB quieter. The trims are round 35's.

**Measures.**
- Loudness from ISO 226's contours at a stated level, in place of a K-weighted meter.
- The knock split into thud, boom and bright attack.
- The native cost: idle 26-28 per cent of a core here, 45-49 at 16 voices, about three times that on a Raspberry Pi 5 (assumed): too
  much for one core either way.

## Round 34 of the piano

11 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano34/README.md`.

**The base** now has round 33's bridge (x2) and board (x3), the owner's word.

**Round 34** takes the per-key patches out and makes the instrument's structure one design, as a ladder of six steps on the page:
1. **The ring, the halo and the duplex** driven by the board, so the ring no longer changes with the listening point: 1.96 -> 0.51 dB on
   a pedalled low chord. The room is fed the whole mix.
2. **The dampers to G6,** where the halo's own source puts the edge.
3. **One listener to 2 kHz,** instead of two models stitched through D6, and **a cheaper board:** a third less compute idle.
4. **One smooth hammer law,** with the felt's hysteresis. The largest step between neighbouring keys in contact falls from 76 per cent
   to 7.
5. **The bass tuned as its strings and its tuners have it:** B at A0 4.1e-5 -> 1.8e-4, A0 13 cents flat, octaves that beat.
6. **The trims and the voicing from smooth curves:** the loudness spread across the keyboard halves. About 35 keys stay 3 to 12 dB off
   even, from two design causes found and not trimmed away: the path to one listening point, and the treble's strings themselves.

The low notes' knock was measured, not tuned, as the owner asked.

## Round 35 of the piano

21 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano35/README.md`.

**The base is unchanged**, and nothing is proposed into it yet; each of round 34's steps is a card of its own on the page.

- **The loudness meter counted some notes twice.** It summed sones over third octaves, so a tone at a band's edge read up to twice as
  loud (C#7 8.6 sone dB over C7). A Moore and Glasberg excitation-pattern meter (`meter35.py`) replaces it, with nulls; round 34's
  trims and its "too loud" room had both been read on the old one.
- **Round 34's thin treble** is two steps together: its trims (fitted to the old meter and to a total with the room in it) make the
  treble nearly twice as loud, and one listener with the cheaper board brings the bare string 6 dB nearer the front. Round 35's trims
  are fitted to the string alone, on the new meter.
- **C5's string and hammer are even with their neighbours.** It and C#5 are 7 to 9 dB quiet at the player because each key drives the
  board through its own point on the bridge below 1.1 kHz; evening the drive from 350 Hz (a switch) brings them within 3.
- **The hammer struck the treble's strings in the wrong place**: the strike point was a fraction of the loop's whole samples, not of
  the string (G6 struck 60 per cent nearer the end than meant). A switch places it exactly, the tuning kept.

## Round 36 of the piano

21 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano36/README.md`.

- **The ring on B4 and C5** is the board's least-damped modes (593 Hz at 1.0 per cent loss, 536 Hz at 1.2), rung in the attack; the
  same pattern runs to B5. A floor on the board's loss (a switch), each mode's power kept, takes it 16 to 17 dB down against the keys'
  own notes, and the treble is no duller.
- **The phasey pedalled tail** is the unisons: each note's strings beat, and each ear hears the beats through its own board. The
  model's bridge couples the strings but, nearly resistive, cannot hold them together (Weinreich); a bridge given a reactive part (a
  switch) all but stills the tail, at the cost of the prompt drop and a longer sustain. The unisons closer are the plain alternative.
- **The page** has Hold, a latch for building chords key by key, and chord figures across the registers.

## Round 37 of the piano

21 Dec. Nothing under `core/` or `web/scope.html` moved. The write-up is `web/docs/listening/lead-over-bed/piano37/README.md`.

- **Every card is now checked through the page itself**, end to end, after round 36's floor reached the engine and was not heard.
- **The sympathetic ring** heard only in Whole: the halo (the undamped top strings) and the room are put up as tests.
- **C5's boom**: the board mode 42 cents above C5's fundamental makes C5 alone wobble at the beat and lose its first energy faster;
  moving that mode takes both away, a test for the ear before any design.
- **The tail**: the unisons closer in three steps, each keeping the decay. **Boxy**: the board's 66 Hz mode under every treble note.
