# A lead over a bed

A design study, 5 Dec. Nothing here is built, no preset changed and nothing under `core/`
moved. The listening page is `web/docs/listening/lead-over-bed/index.html`; its scripts, the
three piano prototypes and their numbers are beside it (its README says how to run them).

## What was built (7 Dec)

The owner's decisions of 7 Dec, and what came of each. The study below is as it was written; where
the build went another way it says so here.

- **Load into Lower / Load into Upper** (option 1), in the preset browser beside *Load*, as the
  option describes: the sound's one-hand fields into the hand's twins by restore's table (the
  voice's, the Picture's and every rack module's, `HAND_FIELD_PAIRS` in the page), the rack's as
  `.b` fields with `bPlane` on; what the hands share left; Two hands on as Layer if off; *Into
  Lower* pinning the upper hand first; a two-hand sound offering only *Load*; one step of undo; the
  line under the buttons for a sound whose routings come from the LFOs or the Envelope. No stored
  field, no version. Two things the option did not say: the sound's own values are read by
  loading it quietly and reading the face back, since a preset is a partial setup over the
  defaults and restore is what knows what a field left out comes to; and Two hands needs Poly, so
  turning them on from Mono or Dyad puts the keyboard in Poly, the one shared field it moves. A
  further module of the sound's own (a second delay) is not brought, only the first of each type.
- **The eye** (option 2), after each hand's speaker in the header, a view over the hand's Scan and
  Picture amount as option 2 describes, Scan 40 with nothing kept. It writes the hand alone the
  way *Copy to the other hand* does, the face put on the hand and back, and opens the Picture's
  link first if it was shut. Nothing on the face moves when it is pressed (`intotest.py` measures
  every element with an id).
- **A preset now, with Felt piano as the lead** (the owner listened: "it sounds quite cool"):
  *Felt piano over the bed* under Breathing, the bank's first Layer - the bed above in the lower
  hand reading its own figure, Felt piano in the upper reading nothing. The bed's Picture amount
  is 80, not the owner's nought (their answer: the bed was a starter; every Breathing preset
  breathes with its picture at work, which `memoryplane.py` holds): measured on the bed's own
  pair, the picture's pushes are plainly at work from 80, and 100 is louder for little more. The
  piano's is nought. With any Picture amount on the bed the piano is 1.2 dB quieter, the same at
  10 as at 100: the voice's shaper, switched in by Glow's push on the bed's hand, changes the
  other hand too (a routing on the fold at a thousandth does the same), a behaviour of the core
  left for its owner. The levels are the owner's
  40 and 50 brought to 28 and 35 for the shared limiter, left as it is: at 40 and 50 a four-note
  chord in both hands held it 2.3 dB down, at 28 and 35 it reads its floor, the 0.68 dB every
  quiet sound reads, and still does at a Picture of 80. Measured Breathing at all five moments,
  silent after.
  When the modelled piano (part b) is built in another session, it is to be offered in Felt
  piano's place; no piano is built here and no piano-alone preset was added (question 3).
- **The trap, in a shipped preset.** *Bass under the felt piano* named its piano's chorus and EQ
  as the upper hand's without `bPlane`, so they were never read, and the bank's check let it off
  because the section loaded linked. Its sound is left as shipped and measured (the piano hand
  without either); the fields it never read were taken out, so it says what it plays, and
  `presettest.py` now catches a field named and not read. With `bPlane` the piano's hand fails
  Settled by a hair (late 0.006 against half its early 0.011), so putting them back is the
  owner's to hear.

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

*Built 7 Dec with Felt piano as the lead, as* Felt piano over the bed *(above): the owner heard it
and liked it, so it did not wait for the piano piece.* As first proposed: *Piano over the bed*, under **Breathing**: the bed moves while a chord is held and stops when
it is let go, which is what Breathing measures, and the lead is the still thing over it. It
would be the bank's first two-hand Layer preset (the others are splits). It waits for the piano
piece: with Felt piano in it, it would ship the sound the owner said was worse than their app's.

## Order of building, if taken

1. *Load into Lower / Upper*, and the eye beside each hand's speaker. Face only: no field. *Built 7 Dec.*
2. The piano piece, B's shape, held by its own pieces; a Settled piano preset if the owner
   wants one alone (question 3).
3. *Piano over the bed* under Breathing, written by `write_presets.py`, measured by
   `honestytest.py`. *Built 7 Dec with Felt piano, as* Felt piano over the bed*; the modelled
   piano takes its place when it is built.*

## Questions for the owner

*Answered 7 Dec: 2, the eye in the header; 3, no piano alone; 4, the bed reads its own figure;
5, the limiter left and the levels set for headroom. 1 waits on the piano, prototyped in another
session.*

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
