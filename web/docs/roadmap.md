# Where the instrument goes after the synth

A roadmap, not a plan of work. Written 1 December from the owner's question: *"right now we
are making a synthesizer, and then we plan on taking it and creating an audio plugin that can
be added to any sound later; are there other directions this could also take in the future?
For example, a vocoder feels like it might fit in."* The answer here was discussed and agreed
in conversation the same day. Each direction below gets its own study and its own plan before
anything is built, as the Plane did.

## The release comes first

The release waits until the plugin feels complete with the oscilloscope drawing style (the
owner's, 30 November). Paint, and anything else found on the way, comes after that. There is
no date: this is a long-term project, and the release goes out when it feels ready, not when
a list is done. Nothing on this page comes before it.

## What makes a direction right for this instrument

Each product is a cost to keep up, so it has to earn its place. The test: **does it use what
only this instrument has?** The sound is a figure on a screen, the screen remembers, and Scan
plays the picture back into the sound. A direction that uses one of those is a sibling of the
synth. One that does not is just another plugin, and the market has plenty.

## The directions, in the order agreed

### 1. The effect version

Any audio in, through the figure, the rack and the Scan loop. This was always the plan
(`making-it-one-instrument.md`, *Two plugins, one instrument*: the synth ships first, the
effect follows), and the core already has the path for a live input through the Plane
(`effect()`). It shares nearly everything with the synth, so it is the cheapest second
product and the most natural one.

### 2. A phosphor vectorscope and meter

Mixing engineers read a stereo vectorscope or goniometer every day, and most of them look
clinical. This instrument's screen, with its real phosphor glow and beam physics, would make
the best-looking one there is, with very little new work, since the screen already exists. It
could be free, as a way people find the instrument.

### 3. A vocoder, as a study first

The owner's suggestion, and a strong fit. Much of the groundwork exists: the core already
listens to incoming audio (the input into the generator, and the parked hearing step that
takes its spectrum), and the face already has a spectrum view. A vocoder puts a voice's
spectral shape onto the synth's notes, so the engine is closer to one than most synths are.

Plain vocoders are common, so this one should be the one only this instrument makes. Two
ideas for the study:

- **The voice drawn on the screen.** The voice's shape becomes the figure the synth's notes are
  drawn through, so Scan reads a picture of the voice and the loop gives it a life no ordinary
  vocoder has.
- **A resonator vocoder from Orbit.** Instead of fixed band filters, the direction-aware
  resonators tuned to each note, so speech makes the chord ring and talk. Resonator vocoders
  exist; direction-aware ones drawn as rosettes do not, as far as the Plane's research found
  (`web/docs/research/plane/`).

At first it would live inside the synth plugin with a sidechain input (Logic and most hosts
support one), not as a product of its own; it can be split out later if it proves special.
The study is a listening page comparing a plain vocoder with the two ideas above.

### 4. A learning tool, joined to the jazz and guitar apps

Intervals and chords drawn as Lissajous figures make harmony visible: a perfect fifth is a
still shape, and one slightly out of tune slowly turns. The brand is already shared with
those apps (`DESIGN.md`), so this joins the products up. It waits until those apps are ready
to connect.

## Further out, not planned

- **Drawing a sound.** Draw a shape or text and hear it: oscilloscope music's territory, and
  crowded (osci-render is there). Better as a feature than a product. The draw-a-sound study
  is already on the list.
- **Visual output for performers.** The picture sent to a second screen or a projector, or to
  a laser, which takes exactly this X–Y signal and which oscilloscope-music artists use. Niche,
  but a striking live show.
- **A percussion instrument** built on Orbit and the strike, **MPE** controllers, or
  **hardware**: a desktop box with a real CRT, or a Eurorack module. Lovely, and much bigger
  undertakings.

## What this page is for

A place to keep the directions so they are not lost, and a test to hold new ideas to. When one
of them becomes real work, it gets a plan of its own beside this one, and this page links to it.
