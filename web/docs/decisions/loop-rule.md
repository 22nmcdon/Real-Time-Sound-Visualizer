# The loop rule, rewritten

**In force since 16 Dec.** Proposed on 15 Dec; the owner approved it on 16 Dec: "it is solid
and I agree with it". It replaces the first rule of `making-it-one-instrument.md`, which now
points here. The base-and-first-preset proposal (*The first minute*) and the answer to
question 2 (Picture 0 exactly off) were approved with it; questions 1 and 3 stay open.

## The rule it replaces

The plan's first rule, under the loop sentence (*you play → the beam draws → the phosphor
remembers → it is read back → you hear it → the beam draws*):

> A feature stays if it acts on one of those arrows, and moves to a drawer or goes if it
> does not.

With it, for the synth: *does it need to change the ink, or to know exactly what the ink is
doing? If it is another way to make a sound (more waveforms, more voice tricks, more unison),
it is the old synth panel, and it fails.* And behind both, the owner's words from November:
*"with the picture affecting the sound always, not as a setting that is allowed."*

That rule did its job. It cut a synth panel nobody reached for, and 268 presets down to a
bank under two headings. But by 10 Dec it had stopped telling features apart:

- **It is too loose.** P4 made the instrument coherent, so nothing is heard that is not
  drawn. Every control that changes the sound changes the drawing, so every control acts on
  the arrow from the beam to the phosphor and passes. The Plane was kept "as Space" because
  its transforms change what the phosphor holds, and the phaser was admitted on the same
  argument. Any effect could be.
- **It is too strict.** The synth test rejects any new way to make a sound. The piano and
  the organ, which the owner wants, fail it on its words.
- **It makes the loop compulsory, which makes it less useful.** The owner, 10 Dec: if every
  sound only sounds good with the loop at work, there is no reason ever to turn it down,
  so automating it is useless. And a musician who wants a sound to stop breathing for a
  bridge has nowhere to go. In practice the bank already disagrees with the old rule:
  every Settled preset sits at Picture 0.

So this changes the owner's November words on purpose. The picture affecting the sound
becomes something the musician sets and automates, and it is the instrument's reason to
exist because it is excellent when it is on, not because it cannot be turned off.

## The rule

There are two kinds of thing in the instrument, and each has its own test.

### 1. The loop

The read-back: Scan, the picture stage, the score, and the controls that say how much and
how (the Picture amount, Scan, Strike, Softness, Persistence, Responds to, Rise and Fall,
Swell). It passes when it is:

- **Graded.** Every step of the Picture amount's travel changes the sound, and the step
  sizes are even enough that an automation lane drawn from 0 to 100 sounds like a ramp,
  not a switch. This is the standing rule that a control must change the sound at every
  step of its travel, applied where it matters most. Today it fails: the review found the
  push dead above 75, with the Glow into the fold carrying the whole effect. *18 Dec:* measured
  again, the top was not dead (the 11 Nov clamp had gone on 12 Nov) but the effect was bunched
  into the last fifth; the fold's route now follows the root of the amount, and the amount
  can cross nought without a click (`core/tests/pieces/picturegrade.py`, web/README.md).
- **Safe to automate.** Any automation rate a host can send, from a step to a fast ramp,
  gives no click and no zipper. The amount is smoothed in the core, not in the face.
- **Repeatable.** The same notes and the same automation give the same sound, to the bit,
  on every playback and every bounce, at any block size. The core is already bit-identical
  across block sizes; this extends that to the loop's own state, which must start from the
  same place on every playback.
- **Off means the read-back stops, not the drawing.** At Picture 0 the readings move
  nothing, and the sound is the voice and the room alone. The beam still draws what is
  heard, because coherence stays: nothing is heard that is not drawn.

### 2. Voices and the room

Whatever makes the sound and whatever it plays in: the generator's shapes, the piano, the
organ, the rack's modules, the reverb. Each passes when it:

- **Sounds good with the loop off.** At Picture 0 it is a sound you would keep, not a
  demonstration that needs the loop to be interesting.
- **Draws a figure of its own.** It is on an oscilloscope, so what it draws should be told
  apart from what the others draw. A voice that draws the same blob as another is a second
  way to make a sound that already exists, and that still fails.
- **Reads back well when the loop is on.** It does not run away and does not go dead, by
  the measures `honestytest.py` already uses under the two headings.
- **Fits the budget.** Its cost at sixteen voices fits the plugin's target, and the Pi's
  once that is decided.

A voice may also stay off a part of the chain where it does harm. The piano, for example,
stays off the waveshaper, which the study found adds DC and aliasing to it.

### What still fails

- Anything that is heard but not drawn. Coherence is kept.
- A second way to do something the instrument already does, in sound or in the figure.
- A control that neither a voice nor the loop needs.
- In the synth-or-effect split, a synth-only feature that does not need the synth's own
  ink. That test, and the containment check that goes with it, stay as written.

## What stays as it is

- **Coherence**, as Question 2 of the plan answered it.
- **The two headings**, Settled and Breathing. Settled presets at Picture 0 stop being an
  exception and become what the rule expects of a voice.
- **The feature freeze** until the plugin's release blockers are fixed. This note admits no
  feature by itself.

## The first minute

The plan's first test (open it, hold a chord, and within ten seconds hear the picture
change the sound) was given up when the base became a still sine. With the loop optional
there is a real risk that someone plays for an hour and never meets it. Approved with the rule: the base
stays still, and the first preset the arrows step to from the base is a Breathing one
chosen to show the loop at its best. `presettest.py` could hold that.

## Open questions for the owner

1. **Off and still.** Should there also be a *hold* that keeps the colour the loop has put
   into the sound and stops it moving? Mid-song that may be what a musician wants more than
   off. It would be a feature, so it waits for the freeze to lift either way.
2. **Picture 0 exactly off.** Should Picture 0 be the same, to the bit, as a build with no
   read-back at all? Yes, approved with the rule, and measured, not assumed.
3. **Drawing a figure of its own.** Is that too strong for voices like the piano, whose
   figure on a scope will look much like any rich tone? The weaker form is *draws honestly
   and does not hide the others*.
4. **The arpeggiator and the host's beat.** Repeatability in a DAW suggests the
   arpeggiator should follow the host's beat while the transport runs. That is the open A1
   question, and it belongs to this rule as much as to A1. **Answered, 16 Dec: yes.** While
   the host's transport runs the arpeggiator follows its beat; stopped, it runs free on the
   audio clock.

## What changed when it was approved (16 Dec)

- `making-it-one-instrument.md`:
  - line 13: the November words stay, as history, with a dated note pointing here;
  - the decision on what "the picture always affects the sound" means is marked *Taken* and
    points here;
  - the rule under the loop sentence (line 141) is replaced by a pointer here;
  - the synth test (around line 297) keeps "does it need the synth's own ink" for the
    synth-or-effect split, and loses "another way to make a sound fails", which this note's
    voice test replaces.
- `CLAUDE.md` line 21 changes from "its first rule is that a feature has to act on the loop
  it describes" to a pointer to this note, and the decisions index gains a line.
- The Picture push study stops being optional. Grading the amount becomes a release
  blocker beside A3, because automation is the reason to make the loop optional at all;
  `CLAUDE.md`'s freeze line names it.
