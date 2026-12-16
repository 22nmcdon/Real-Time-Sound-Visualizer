# What each control says

The info line's sentence for every control on the face (G3b of
[the second pass](the-face-second-pass.md)), drafted 9 Nov for the owner to read before
it ships. The line on the face shows the control's name, its value, a gold dot when a host
can automate it and the hand it applies to; the sentence here comes after them. At most
150 characters each. *Paragraph* marks the controls whose card (opened from *More*) needs
more than the line can carry, with what it should say.

461 controls: 461 lines, none marked as removed by a later stage, 110 wanting a paragraph
(counted again in G5a, which added the Routings panel's, the Photocell's editor's and the
Envelope's two switches, and moved the fade to Routings; in G5b, which added a depth's
three - its slider, its number and its cross - wherever a row of depths is, and whose
right-click menu has no controls of its own to describe: its items are its words, and
*What is this?* in it opens a control's card; and in G6, which took Edit A / B, the rack's
Together / A / B and B's turn on a row of its own, gave the turn the Turn's place, and
added the header's Editing and a link on eleven sections; on 11 Nov, which added the five
of *How the picture responds*; and on 12 Nov, with the constellation's prototype, Draw's way,
its place, its hands and Reseed; and again on 12 Nov, the Width beside the Output; and on
14 Nov, which took those four away again with the prototype, in stage 5's step 4; and on
16 Nov, which added the split by notes' three and its Chord window, took the Quarter
turn away when every note came to be heard in both ears, and added what the Width applies
to, its two halves, and the sound's own Width; and on 17 Nov, with the Keyboard's band: Two
hands, Key, Notes and Layer, the strip and its two octave buttons, low and high, Learn's new
words and the way to the Chord window, which went to Settings' MIDI with the on-screen keys;
and again on 17 Nov, the EQ's seven knobs and its link; and again on 17 Nov, the voice filter's
*Its envelope*, which opens its drawing, and the Envelope's two switches made one *Follow*, since
it follows until it is edited); and again on 17 Nov, the EQ drawn: its switch made a field,
its curve on the line, its editor's switch and Close, and a point on its curve; and on 18 Nov,
the drawn envelopes: each envelope's Delay and Hold, the amp envelope's and the filter's blocks that
open the editor, the editor's Close, Shape, Loop, Hold a note, the filter's type and its two drawings,
and the Envelope card's Shape, Loop and Hold a note, with *Its envelope* gone into the filter's block; and
again on 18 Nov, painting's Paint, a fourth place in the display switch; and again on 18 Nov, Play's figures: the blocks, the
editor beside them and the Ink tab's ways to the cycle and the drawbars gone, the Amp, Filter and Wave
subtabs, each figure's drawing, Shape, Loop and Hold a note, the cycle drawn on, and the Generator's
second link on Wave; and on 19 Nov, the drawn LFOs: the LFO card's editor's Phase, Starts again, the drawn
shape's text, the Grid, Hold a note and Silence, with Shape and Sync out of sight behind its seven shapes and
Rate in, and the Rate knob's new words; and again on 19 Nov, Ink's figures: its two subtabs, the Oscillator's
pattern and figure, Wave · Figure and Hold to watch it drift, and Shaping's curve and two cycles;
and on 20 Nov, the UI review: Scope & measure's four subtabs, the Picture strip's Draw width, the one control for what the Width applies to;
Perform's names - Pattern, Step, Octaves, Start · stop, Quantise pitch, Store A and B - and the clock's three
parts; and Scope & measure's Pitch and Timebase from the keys and Readouts; and on 23 Nov, the EQ's two cuts, each
where it cuts and its Q, and a point's words for a cut's resonance; and again on 23 Nov, the EQ's band strip:
a band's cell and its switch, the five switches, Reset band, and the cuts' new start; and again on 23 Nov,
the second hand's ink as a row of seven swatches like the first hand's, its menu kept out of sight; and on 30 Nov,
the Plane's Chord · Each note, its switch and the menu it drives, and its Soft; and again on 30 Nov, Space: its link,
Width, Turn, Swing, Swing in, Offset and the whole rotation, and the Plane's older moves' words for where they went;
and on 1 Dec, the Plane's types: the Type switch and the menu it drives, Spin's Mix, Rate (of the note and in
hertz), Rate in, its switch and menu, Hand and Low keep, and the host's Plane amount, hidden, with Twist and the bends
Custom's); and again on 1 Dec, the Delay's Shift and its Even · Phosphor with the menu it drives, and the Chorus's
Chorus · Drift with its menu and Drift's Width, Copies and Wander, the Centre's words saying Drift's Delay;
and on 2 Dec, Orbit's Mallet; and on 8 Dec, the Rotary: its link, Mix, Speed, Width and Brake.
Each line was checked against the control's code, its section's notes and the help sheet.

## Questions for the owner

Seven are about the instrument rather than the words - the drafting found them by reading
what each control actually does:

1. ~~**Glide does nothing in Poly**~~ - settled 9 Nov: fixed. Each new note slides from the
   last note's pitch, a chord's notes together, out of silence too; page and core, with
   parity. Still open: **Interval**, **Phase** and **Tuning** are idle in Poly (chords play
   at their keys, tuned by *Tune a chord*); say so in the line, or grey them in Poly?
2. **The Plane's Turn is not heard by default.** The speakers turn with the figure only
   while *Speakers get* (Scope & measure › Filter) is on *Shaped*, and it starts on
   *Input*; the help sheet says the Turn turns the sound with the figure. The same holds
   for the trace filter and AC coupling. Which is meant, and does the plugin turn the sound
   at all?
3. **The Beam is under "Only the look" but reaches the sound.** With Intensity above Off,
   the dimmed strokes are what goes into the light Scan, the reads, the photocell and the
   score read (page and core alike). Move the Beam out of *Only the look*, or have the
   grid take undimmed strokes?
4. ~~**Stop may not hold the tone in the compiled instrument.**~~ - settled 14 Nov (the
   owner, stage 5's step 5 decisions; built in 5a): on the site Stop holds the picture the
   instrument reads, so the tone holds while notes sound on; the plugin has no Stop and is
   unchanged.
5. ~~**The Photocell can be switched on but not routed by hand**~~ - settled in G5a: it
   is a card, routed as the others are, and its switch is *On* in its editor.
6. ***A against B* puts layer A in the left ear only and B in the right.** Nothing on the
   face says so. Intended?
7. **Kind has one choice once G2 takes the drawings.** Keep a one-item menu, or let it go
   with them? *Answered in G2: it went with them, and its row with it.*

And about the words:

8. **Strike's** agreed line does not say it does nothing while Scan is at nought; Softness's
   does. Add it to Strike's (it would need shortening), or leave it to the card?
9. **The scope's tools change what Scan reads** (the filter, AC, full scale, zoom and the
   rest feed the grid). Only the filter's line says so. Say it for the family?
10. ~~**Lines name today's A and B**~~ - settled in G6: the hands are *Lower* and *Upper*
    on a split and *A* and *B* layered, on the face as in these lines.
11. **Plugin-only differences**: MIDI and the audio device are the host's in the plugin.
    The device line says so; should the MIDI lines?
12. **Loose words**: what FM, Resonance and the upper drawbars do to the figure ("busier",
    "draws its ringing", "finer turns") - sharper wording welcome.
13. **The drawbars' note** says 5⅓′ is a fifth above the 16′; it is a fifth above the note.
    The line says the latter, and the note goes when the cards replace the notes.

## Controls with no id

The pointer rests on these as often as on anything, and the table of words needs a key for
them; G3b gives each a `data-say` with the key in the first column:

| key | what | line | chars |
|---|---|---|---|
| fx-switch | A rack module's switch | Takes the Mix to nought and keeps it; on puts it back, or its start. The EQ's keeps its curve: on, it is heard. Its tag names what the Picture moves. | 149 |
| fx-arrow | A rack module's arrow | Opens the rest of this module under it, one module at a time. | 61 |
| fx-handle | A rack module's handle | Drag to move the module anywhere below the Plane, the Reverb too, or give it the keyboard and use the arrows. The Plane stays on top. | 133 |
| fx-menu | A rack module's dots | Duplicate this module, its settings and routings straight after it; delete it and its routings; or move it up or down. | 118 |
| mod-card | A modulation card | Drag it onto a knob to move that knob with this source; press it to open its editor and show its ring on every knob it is on. | 125 |
| route-switch | A source’s switch in Routings | Off silences every routing from this source and keeps them; on puts them back as they were. A silence is kept with the sound. | 125 |
| tab-play | The Play tab | What you play: the keyboard and its expression, the generator and its envelope, the voice filter. | 97 |
| tab-ink | The Ink tab | What gives the figure its character, drawn: the oscillator's pattern and the shaper's curve, each with its controls under it. | 125 |
| tab-space | The Space & Memory tab | What happens to the drawing after it is made: the Plane on top, then Space, the EQ, the phaser, chorus, delay and reverb, in the order you put them. | 148 |
| mod-depth | A source’s depth | How far this source moves the control, filling out from the middle: right is more, left a minus. Alt-drag the knob, or its ring, for the same. | 142 |
| mod-depth-typed | A depth, typed | The depth as a number: type one, with or without its sign and per cent, and press Enter. As far as the source can reach and no further. | 135 |
| mod-remove | Take it off | Takes this source off this control. The source goes on moving everything else it is on. | 87 |
| eq-point | A point on the EQ's curve | A band of the EQ, on its own curve: sideways is where it acts, up and down its gain, or a cut's resonance. Shift widens the mid. | 128 | 132 |
| eq-cell | A band of the EQ | A band in the EQ's strip, in its own colour, with its values; press it to choose it, its point and curve stronger and its knobs below. | 134 | - |
| eq-lamp | A band's switch | Whether this band is in: off, it is out of the sound and keeps its values; on, you hear it. Moving its point switches it on. | 124 | - |

## Play

### Keyboard

The band across the top of Play (17 Nov, `play-redesign.md`; with room since 19 Nov, `play-band.md`): how the notes sound and are drawn on its left; on its right the split row, the keys and a line under them. The menus that hold the split's values (Layers, Split by, Counted, How many) are out of sight there, and keep their words for the plugin's panel and the search.

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| midiTwoHands | Two hands | In Poly, a second sound: Key, Notes or Layer, in the row over the keys, then says how the hands share the notes. Off, every note plays one sound. | 145 | yes: on the generator only; kept but not applied while your input is drawn, and the note under the strip says so; off and on again comes back as the split it was |
| midiDyad | Dyad | Two held notes are the two channels, the lower on X, so the interval you play is the figure: a fifth stands still, a third walks. | 129 | yes: the two most recent notes, ordered by pitch whichever landed first; a third note replaces the older; one note alone is a unison unless Hold is ticked; the strip marks them X and Y |
| midiMono | Mono | The newest note sets the pitch and the Interval menu puts the second channel above it, so one finger plays the whole figure. | 124 | - |
| midiPoly | Poly | Every held note sounds, up to eight, each with its own envelope. Outline chooses which of them make the figure's outline. | 121 | yes: outline notes lean to their side, the rest drawn along the diagonal, and every note is heard in both ears at the Width; Glide, Phase and Interval do nothing to a chord; the voice budget |
| midiKindKey | Key | Splits at a key: under it the lower hand, from it up the upper. Press a key on the strip to split there. | 104 | yes: or learn from a key and play it, which in the plugin is a key your host plays; Split at, beside it, names the key |
| midiKindNotes | Notes | Splits by the notes held: the lowest (or highest) few are one hand, the rest the other, wherever you play them. | 111 | yes: by notes every note waits the Chord window (10 ms by default, in Settings' MIDI), so a chord's notes landing a few milliseconds apart are dealt together by pitch before any sounds; a note's hand is set as it starts, by its rank among the notes held, and kept until it is let go; a key the pedal holds still counts; a key struck again is ranked again |
| midiKindLayer | Layer | Every note plays in both hands, A and B, so each is two voices at once. | 71 | - |
| midiStrip | The strip | The keys held, each in the hand it plays in. Splitting at a key, press one to split there; by notes, each held note is numbered from the counted end. | 149 | yes: three octaves at a time, with the octave buttons under it; a gold dot on a button is a note held out of view that way; by notes the counted notes' numbers sit on paper discs, and a dashed rule falls after the last counted |
| midiStripDown | Down an octave | Moves the strip's view down an octave, to see or split at a lower key. It changes what is shown, never the sound. | 113 | - |
| midiStripUp | Up an octave | Moves the strip's view up an octave, to see or split at a higher key. It changes what is shown, never the sound. | 112 | - |
| midiEndLow | Lowest | By notes, counts from the bottom: the lowest notes held are the lower hand, the rest the upper. | 95 | - |
| midiEndHigh | Highest | By notes, counts from the top: the highest notes held are the upper hand, the rest the lower. | 93 | - |
| midiCountPlaces | How many | By notes, how many notes the counted hand takes from its end, one to six; the rest are the other hand's. Choose it with nothing held. | 133 | - |
| midiSplitLearn | Learn from a key | Splitting at a key, takes the split point from the next key played, on your keyboard or, in the plugin, your host's. | 116 | - |
| midiWindowGo | Chord window | Goes to the Chord window, in Settings' MIDI: how long every note waits, split by notes, so a chord is dealt by pitch. | 117 | - |
| midiLayers | Layers | Whether a second sound plays: one, a split at a key or by the notes held, or layered. The strip's Two hands and Key, Notes, Layer set it. | 137 | yes: Poly only; out of sight on the face, kept for the plugin, presets and codes |
| midiSplitBy | Split by | How a split gives each note its hand: at a key, or by the notes held, counted from one end. The strip's Key and Notes set it. | 125 | - |
| midiSplitEnd | Counted | By notes, which end is counted: the lowest notes held for the lower hand, or the highest for the upper. The strip's low and high set it. | 136 | - |
| midiSplitCount | How many | By notes, how many the counted hand takes, one to six. A press on the strip's places sets it. With fewer held, every note is its own. | 133 | - |
| midiLayerPair | How the two hands are drawn | A figure each, overlaid in their own inks, or A against B: one figure, A's notes on X and B's on Y. Every note is heard in both ears. | 133 | yes: with a figure each, each figure is a picture of its own that moves a sound (Pictures, in the Picture section's Advanced); A against B draws A on X only and B on Y only, and each note is heard in both ears at the Width all the same |
| midiDrawCount | Outline | How many held notes make the figure's outline, for the hand being edited. The rest are drawn along the diagonal. | 112 | - |
| midiDrawWhich | Outline | Which notes make the outline: bass and melody, the lowest, the highest or the most recent. The lowest leans onto X, the rest onto Y. | 132 | yes: with two notes held it is the dyad whatever is chosen; the readout says how many make the outline and what interval it is |
| midiPolyJust | Tune a chord | Tunes each chord to whole-number ratios of its lowest note, so a major triad is 4:5:6 and its figure closes. Notes move a few cents to get there. | 145 | yes: every note moves by a different amount depending on what is under it, so a held melody note retunes as the chord under it changes; not the Tuning switch |
| midiHold | Hold the interval | In Dyad, a single note keeps the last interval above it, so one finger walks a figure up a melody. Off, one note is a unison. | 125 | - |
| midiRetrig | Retrigger each note | A key over a held one strikes the amp's and the filter's envelopes again, as a mono synth does. Off, it slides on legato from where they were. | 142 | - |

### Expression

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| midiBendRange | Pitch bend | How far the bend wheel takes every note, either way, in semitones. All the notes bend together, so the figure keeps its shape. | 126 | yes: in Paint the strokes bend with the pitch, since pitch is the radius, and each note reads the ring it is bent to; a bend away from rest is a palette knife: it pushes the wet stroke aside the way the pitch went as one levelled slab, which Scan reads too; the bend back cuts nothing |
| midiWheelTo | Mod wheel | The wheel moves a vibrato, the Picture amount, Scan's depth or nothing. In Paint it also loads the brush, from the bottom; on Nothing it only paints. | 149 | yes: on the Picture amount or Scan's depth the wheel sets that knob outright, so moving it replaces where the knob was left; in Paint the brush reads the wheel as well, whatever this menu gives it to (painting, step 3): at rest at the bottom it is the plain brush, and up it loads it, to twice as wide and five times the paint at the top, laid thick and wet. The vibrato is up to a third of a semitone. On Nothing the wheel moves no sound and still loads the brush: the owner's way to the brush alone (21 Nov), so there is no switch for it |
| midiPressureTo | Pressure | Leaning on a held key moves a vibrato, the Picture amount, Scan's depth or nothing. In Paint it presses the brush wider; on Nothing it only paints. | 147 | yes: in Paint the brush reads pressure as well, whatever this menu gives it to (painting, step 3): leaning on a key widens its stroke and presses it in, which smears the wet paint it crosses. It reads only if your keyboard sends it. On Nothing it moves no sound and still presses the brush: the brush alone, with no switch for it (21 Nov) |
| midiVelocityTo | Velocity | How hard you play always sets a note's level and how brightly it strikes the screen. With FM, a harder note is also brighter in tone. | 133 | - |

### Generator

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkGen | Generator’s link | Whether the Generator is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 143 | yes — linked, a knob moved on either hand moves both, and a routing on it moves both; unlinked, the hand being edited alone, and its routings say which hand; the drawbars and the morph are the Generator’s |
| shape | Shape | The wave each note is made of. A sine is pure and draws smooth curves; sharper shapes are brighter and put corners in the figure. | 129 | yes: the gist of each - pulse, the noises, stepped, drawbars, morph, drawn cycle, wavetable - and which of them bring a row of their own |
| morph | Morph | One knob through sine, triangle, saw and square, crossfading each pair. Put a source on it and the tone and the figure change as you play. | 138 | - |
| width | Width | How much of each cycle the pulse is up, 5 to 95 per cent. At 50 it is the square; narrower is thinner and more nasal. | 117 | - |
| table | Position | Where the wavetable sits among its four drawn cycles, crossfading the two either side. Put a source on it and the timbre travels. | 129 | - |
| linkGenWave | Generator’s link | Whether the Generator is the same in both hands or this hand’s own, as at its name above. Wave draws the hand being edited. | 125 | - |
| glide | Glide | How long each new note slides from the last note's pitch rather than stepping; off at nought. In Poly every note of a chord slides from there. | 142 | yes: one Glide for both hands; a note out of silence slides from the last note however long ago; a sliding note does not land in step with the chord, so its figure turns a little before it settles; under a held note in Mono it glides a turn of Frequency too |
| interval | Interval | The second channel against the first, in Mono; in Dyad the notes you play set it. Small whole-number ratios close the figure: a fifth is a still 2:3. | 149 | yes: the menu shows what the notes set; Poly's chords ignore it; at a unison Phase decides between line and circle |
| tuneJust | Just | Snaps the interval to its whole-number ratio, so a fifth is exactly 2:3 and its figure stands still. Poly's chords have their own tick. | 135 | yes: how fast tempered intervals turn - a fifth about three quarters of a turn a second, a major third nearly nine, a blur under persistence |
| tuneEqual | Equal | Takes the keys as an equal-tempered piano has them, a little off the ratios, so the figure turns at the rate the interval beats. | 128 | - |
| amp | Level | How loud the generator plays, and so how large it draws its figure and what Scan reads. Each hand’s, or both while the Generator is linked. | 139 | yes — in the Picture section’s corner until G7, where it read as a master volume it never was; the Output there now is how loud you hear, and leaves the picture alone |

### Amp envelope

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkAmpEnv | Amp envelope’s link | Whether the amp envelope is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 146 | - |
| envAttack | Attack | How long a note takes to reach full level once its key goes down, and the figure grows with it. Between notes the generator is silent. | 134 | yes: a second key over a held one changes the pitch without starting the envelope again; until 10 Nov, on the site with no keyboard and the keys on screen shut, the level was the knob's and nothing else |
| envDecay | Decay | How long a note takes to fall from its peak to the sustain level. Short, with a low sustain, is a pluck. | 104 | - |
| envSustain | Sustain | The level a note holds while its key stays down, as a share of its peak. At nought every note dies away on its own. | 115 | - |
| envRelease | Release | How long a note takes to fade once you let go of its key. The figure shrinks with it. | 85 | - |
| envDelay | Delay | Silence before the attack starts, up to five seconds. A gold ring on the drawing where the silence ends; drag it. | 113 | - |
| envHold | Hold | How long the note stays at its peak before the decay, up to five seconds. A gold ring on the drawing where the peak ends; drag it. | 130 | - |
| ampShapes | Shape | Starts the amp envelope from a shape: its six knobs and its points together. ADSR is the old envelope's. | 104 | - |
| ampLoop | Loop | Loops the shape while a key is held, from the attack's end back to the sustain point. Right-click a point to loop from it. | 122 | - |
| ampHold | Hold a note | Plays a note on the hand being edited while it is held down, so the shape is heard and its dot rides the drawing. | 113 | - |
| ampPlot | The drawing | Drag a point; press the line twice to add one and a point you added twice to take it away. Right-click a point for more. | 120 | yes: square-root time; Delay and Hold are the gold rings; a point keeps its share when its knob turns; Sustain here, No sustain (a one-shot) and Loop are on a point's menu; the bends are the small hollow rounds |
| envShape | The shape | The amp envelope's points between its knobs, as text: what its drawing writes and a setup carries. Draw it rather than type it. | 127 | - |

### Voice filter

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkVcf | Voice filter’s link | Whether the voice filter is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 146 | - |
| vcfType | Type | Which filter is in every note: low pass darkens, high pass thins, band pass keeps a middle, notch takes one out. Off, the knobs below are idle. | 143 | yes: not the Filter in Scope & measure, which is on the whole trace and for looking |
| vcfCut | Cutoff | Where the filter starts taking the top off. Lower is darker, and the figure gets rounder, since the harmonics that put corners in it go first. | 142 | - |
| vcfRes | Resonance | How sharply the filter peaks at its cutoff. Higher rings at that pitch, and a sweep of the cutoff draws its ringing in the figure. | 130 | - |
| vcfTrack | Key track | How far the cutoff follows the note, from middle C. At 100 per cent a high note is as bright as a low one; at nought, high notes are duller. | 140 | - |
| vcfEnvAmt | Amount | How many octaves the filter's own envelope sweeps the cutoff, up or down, up to ten: enough to open any cutoff fully on the strike. | 131 | yes: its four times below; it opens from where Cutoff is; on the dyad each channel is filtered at its own pitch; how much of it a softer note loses is Velocity's, beside the envelope's knobs; the drawing shows the last note's sweep; the knob turns on a square-root law either side of nought, so the first octave has a third of each half's travel |
| vcfAtk | Attack | How long the filter's sweep takes to reach its height once a key goes down. Moves nothing while Envelope is at nought. | 118 | - |
| vcfDec | Decay | How long the sweep takes to fall from its height to its sustain. Short gives each note a pluck or a wah. | 104 | - |
| vcfSus | Sustain | Where the sweep holds while the key is down, as a share of Envelope's octaves. At nought each note opens and closes again. | 122 | - |
| vcfRel | Release | How long the cutoff takes to come back once you let go of the key. | 66 | - |
| vcfDelay | Delay | How long after a key goes down the filter's sweep starts, up to five seconds. | 77 | - |
| vcfHold | Hold | How long the sweep stays at its height before it falls, up to five seconds. | 75 | - |
| vcfVel | Velocity | How much of the sweep follows how hard you play. At 100% a soft note sweeps less; at nought every note sweeps the whole Amount. | 127 | - |
| vcfResp | The response | The filter's response from 20 Hz to 20 kHz: drag its point sideways for the cutoff and up or down for the resonance. | 116 | - |
| vcfShapes | Shape | Starts the filter's envelope from a shape: its six knobs and its points together. | 83 | - |
| vcfLoop | Loop | Loops the filter's sweep while a key is held, from the attack's end back to the sustain point. | 96 | - |
| vcfHoldNote | Hold a note | Plays a note on the hand being edited while it is held down, so the sweep is heard and its dot rides the drawing. | 113 | - |
| fenvPlot | Its envelope | The filter's sweep drawn, grey while Amount is nought: drag a point, press the line twice to add one; right-click a point for more. | 133 | - |
| vcfShape | The shape | The filter envelope's points between its knobs, as text: what its drawing writes and a setup carries. | 101 | - |

### Drawn cycle

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| cycleCanvas | The cycle | One cycle of what the generator plays, the hand being edited's. With the Drawn cycle or the Wavetable, draw on it with the pointer. | 132 | - |
| cycleSine | Sine | Starts the drawing again from a sine. With the wavetable, only the slot chosen beside it. | 89 | - |
| cycleSmooth | Smooth | Rounds the corners of what you drew, a little each press: the top harmonics soften, and the figure's sharp turns with them. | 123 | - |
| cycleGrab | Grab | Takes one cycle of what is playing as the drawn wave. Hold the same note on the keyboard and the period is exact; without one it is measured. | 141 | yes: it grabs from the trigger lane - your input, or the generator's own output; the reading beside it says which, and why a grab failed |

### Drawbars

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| bar0 | 16′ | An octave under the note, the organ's deepest bar. Out at all, the wave repeats only every other cycle of the note, and so does the figure. | 139 | yes: nought to eight, about three decibels a step; with the 16′ or 5⅓′ out the readout's frequency is an octave under the key, and the tuner can be told to read the key |
| bar1 | 5⅓′ | A fifth above the note. Out at all, as with the 16′, the wave repeats only every other cycle of the note. | 105 | - |
| bar2 | 8′ | The note you play, as a sine. This bar alone at eight is a full-scale sine; adding others changes the colour, not the level. | 124 | - |
| bar3 | 4′ | An octave above the note, the second harmonic. Each bar draws out from nought to eight, about three decibels a step. | 116 | - |
| bar4 | 2⅔′ | An octave and a fifth above the note, the third harmonic. Upper bars brighten the tone and put finer turns in the figure's line. | 128 | - |
| bar5 | 2′ | Two octaves above the note, the fourth harmonic. | 48 | - |
| bar6 | 1⅗′ | Two octaves and a major third above the note, the fifth harmonic, which gives the organ its reedy edge. | 103 | - |
| bar7 | 1⅓′ | Two octaves and a fifth above the note, the sixth harmonic. | 59 | - |
| bar8 | 1′ | Three octaves above the note, the eighth harmonic. On the highest notes it is left out rather than folded back. | 111 | - |

### Oscillator

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkOsc | Oscillator’s link | Whether the oscillator is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 144 | - |
| freq | Frequency | The pitch: a note in Dyad or Mono sets it, and a turn moves the note held. On Y–T, higher puts more cycles on the screen. | 121 | yes: Poly's chords leave it where it is; it is clamped to 30 Hz to 4 kHz, so the top of the keyboard stops at 4 kHz |
| phase | Phase | Where the second channel starts against the first: at a unison 0° draws a line and 90° a circle. You hear it scaled by the Width, 45° at its default. | 149 | yes: what is heard is turned by the Phase times the Width over 100, so the figure's 90° is heard as 45° at the default Width of 50 and as drawn at 100, and at nought every note is the same in both ears; at 360° and a Width of 50 a unison is half a cycle apart and cancels in mono. Not for Poly's chords. |
| oscRatio | Ratio | The voice's second oscillator, as a ratio to the note, heard only through FM and Ring. A 3:2 sounds harmonic for the reason a 3:2 figure closes. | 144 | - |
| oscFm | FM | How far the second oscillator swings the voice's phase: pure at nought, then brighter, then bells and clangour. The figure gets busier with it. | 143 | yes: above about ten on a sharp shape the top folds back; Velocity's FM rides on this |
| oscBend | Warp | Bends the wave at one point of its cycle: up pinches it there, down swells it. The figure bulges or sharpens there and the tone brightens, in tune. | 147 | yes: in X–Y you can take hold of the figure and pull, which sets Warp and Warp at; it is FM at one to one, so it stays in tune |
| oscBendAt | Warp at | Where in the cycle Warp bends the wave, in degrees. Moves nothing while Warp is off; in X–Y, pulling the figure sets it. | 120 | - |
| oscRing | Ring | Multiplies the voice by the second oscillator instead: at full the note itself goes, leaving the sum and difference tones. | 122 | - |
| oscSync | Sync | Runs the shape faster than the note and restarts it every note cycle, so the pitch stays and the tone tears. For the saw and square; off at 1×. | 143 | - |
| oscSub | Sub | How much of a square or sine an octave or two under the note is mixed in. It deepens the sound without making it louder. | 120 | - |
| oscUnison | Unison | Stacks detuned copies of each note, so the sound thickens and the figure shimmers in place. | 91 | yes: the copies are not spread left and right, since in X–Y that would smear one axis into the other; a big chord gives copies up first |
| oscSpread | Spread | How far apart Unison's copies are tuned, in cents either way. Wider beats faster and smears the figure further. Idle while Unison is off. | 137 | - |
| oscSubOct | Sub octave | Whether the sub sits one octave or two under the note. Idle while Sub is off. | 77 | - |
| oscSubShape | Sub shape | The sub's wave: a square fills out the bottom with a buzz, a sine is a plain deep tone. Idle while Sub is off. | 110 | - |
| oscWave | The pattern | The left channel bold, the right in slate, the plain shape dashed: what the oscillator adds is the difference. Unison is drawn still. | 133 | yes: the span is as many of the note's cycles as it takes to repeat; Unison's copies faint and their average bold, 4.33 of the note's cycles in, so the fan grows with Spread |
| oscXY | The figure | The figure the two channels draw, left against right: the same as the screen's, at rest. At Phase 0° it is a line whatever the oscillator does. | 143 | - |
| inkDraws | Wave · Figure | Whether Ink draws the oscillator's pattern or the figure it makes. Only the look: never in the sound or the setup, and kept by this browser. | 140 | - |
| inkDrift | Hold to watch it drift | Unison's copies drawn running on while it is held, so you can see how fast they beat. Let go and the drawing is still again. | 124 | - |

### Shaping

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkShp | Shaping’s link | Whether the shaping is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 141 | - |
| shpDrive | Drive | Pushes the wave into a soft ceiling: a sine rounds towards a square, and so does its figure. The reading is how much quiet parts are lifted. | 140 | - |
| shpFold | Fold | Bends the wave back each time it would pass full scale: on Y–T the peaks fold inward, and in X–Y the figure grows petals. | 121 | - |
| shpBits | Crush | Fewer levels for each sample, the stepped grit of a bitcrusher: the trace turns to a staircase. Off keeps every level. | 118 | - |
| shpRate | Rate | Holds each sample longer, as a lower sample rate would, for the folded-back whine of a lo-fi sampler. Off is the full rate. | 123 | - |
| shpOS | Oversampling | How finely Drive and Fold are worked. Four times is cleaner for a hard drive on a high note and costs twice as much for every voice. | 132 | yes: a chord too big for four times is worked at twice anyway, which the readout says; a shaped voice is 0.7 ms later either way |
| shpCurve | The curve | What comes out for each level that goes in, the straight line dashed behind it. Crush's bits are the steps it takes. | 116 | - |
| shpCycle | Two cycles | Two cycles of the oscillator before (dashed) and after the shaper and the crush, with Rate's holds at the note's frequency. | 123 | - |

## Space & Memory

### The rack

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| rack | Rack order | The modules from top to bottom, the order the sound goes through them. Drag one by its handle, or the arrow keys; the Plane stays on top. | 137 | yes — what the order changes (phaser before the delay keeps each repeat’s sweep; after, the repeats are swept with what you play now; a module after the reverb shapes its cloud, and its line says so); one order for both hands; the sound changes on letting go |
| rackAdd | Add | Puts in another module, of any type, more than one of a kind if you like, and up to four Planes; it arrives on and opened. Greyed where the CPU or the four says no. | 142 | yes — up to sixteen in all, though the rack's share of the CPU stops it first: five further modules at most (five EQs), so twelve with one Plane and fifteen with all four; a new one stands where its type starts in the rack; the menu says how many of each still fit; Undo takes it out again |

### Plane

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| pl1-link | Plane’s link | Whether the Plane is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 139 | - |
| pl1-types | Type | One kind of Plane at a time. Spin shifts each note's partials; Orbit rings over them; Crush puts them on a grid. Custom is an older setup's. | 140 | yes — Custom shows only while a setup has it, and nothing new makes it; choosing a type with the Plane on starts the new type; the Picture pushes nothing on the Plane since 2 Dec (the owner's) |
| pl1-type | Type | The Plane's type: Spin, Orbit, Crush, or Custom for an older setup's bends. | 75 | - |
| pl1-spinMix | Mix | How much of the shifted sound you hear. At nought Spin is off; between, the shift beats against the note, and a figure turns as it plays. | 137 | yes — the dry half is the same sound through the same allpass, so a rate of nought adds no phasing at any Mix |
| pl1-spinRatio | Rate | How far each partial is shifted, as a part of each note's own pitch, so a chord stays in tune with itself. At ×0.5 a fifth above becomes a new root. | 148 | yes — at a simple ratio (a half, one, one and a half) the figure closes into a rose and stands still; just off one it turns; below nought it shifts down |
| pl1-spinHz | Rate | How far every partial is shifted, in hertz, the same for every note: slow, a barber pole; faster, a chord turns inharmonic, bell-like. | 134 | - |
| pl1-spinIns | Rate in | Whether Spin's rate follows each note's pitch, so a chord keeps its intervals, or is the same number of hertz for every note. | 125 | - |
| pl1-spinIn | Rate in | What Spin's rate is in: a ratio of each note's pitch, or hertz. | 63 | - |
| pl1-spinHand | Hand | Clean shifts every partial up, mono-safe. Raw turns the figure as drawn: what turns against it goes down, an octave under a lead at ×0.5. | 137 | yes — between them the two halves of the figure turn at different rates; Raw's octave down needs Width under 100, where the note draws an ellipse rather than a circle |
| pl1-spinLowKeep | Low keep | Leaves everything under this frequency unshifted, so the bass stays where it is while what is above it moves. Off at nought. | 124 | - |
| pl1-orbitRing | Ring | How much Orbit rings over each note and how long: nought is off, and every step up rings a little more and a little longer, to four seconds. | 140 | yes — a strong ring makes the start of each note quieter and the ring swells up to it, the loudness kept near the dry's; on a pure tone it can only swell under the note and carry it on after |
| pl1-orbitColour | Colour | Where Orbit rings: low in each note's harmonics to the left, high to the right, leaning one way of turning or the other; near the top the ring moves. | 138 | yes — it never rings only one way, so something always rings, a sine included; the governor may ring only the lower four of eight on a heavy chord, and the line says so |
| pl1-orbitMallet | Mallet | How hard each note's start strikes Orbit's ring, by the note's velocity: its own harmonics, so a sine rings in all of them. Nought is none. | 139 | yes — the strike follows the note's own loudness as it starts, so a sound that swells in is barely struck; in Mono and Dyad a legato note is not struck again unless Retrigger is on; louder only, and the loudness is kept near today's Orbit |
| pl1-orbitNote | Orbit | What Orbit does: a ring at each note's harmonics, more the way the figure turns. On a pure tone it only swells, unless the Mallet strikes the rest. | 147 | - |
| pl1-amount | Plane amount | The host's one knob on the Plane: Spin's Mix, Orbit's Ring, Crush's grid, or an older setup's Twist. Its dot is on that control. | 130 | - |
| pl1-twist | Twist | Custom's: turns each point by more the further it is from the middle, so loud parts swirl and the quiet centre stays still. | 129 | yes — the reading is the turn at full scale; a source swirls it half a turn at most, in every type; the Picture's Memory no longer pushes it (2 Dec, the owner's) |
| rotate | Screen turn | From an older setup: turns the figure on the screen only, and Scan reads it turned. Space's Turn turns the sound itself. | 120 | yes — shown only while a setup has it away from nought; nothing new writes it; worth most with a source on it; Numbers read decides whether the readings follow it |
| pl1-turn | B's turn | From an older setup: the upper hand's own turn, while the Plane is its own. Space's Turn, the hand's own, does it now. | 118 | - |
| pl1-mirror | Mirror | Folds the figure onto one half of itself; to the ear, the octave-up pedal, every harmonic even. The folded wave sits above zero. | 128 | yes — which half each choice folds; the offset reaches the speakers unless AC coupling, under Vertical, takes it off |
| pl1-limit | Radial | What happens where the figure meets a circle of the Radius. Clip rounds loud parts off without bending the stereo image; Fold reflects them back in. | 148 | - |
| pl1-radius | Radius | Where the clip or fold acts, as a part of full scale. Smaller, and more of the figure meets the circle: quieter and more distorted. | 131 | yes — marked at 0.2, where the owner found the clip quieter and distorted in a way worth keeping; two taps land there; shown only while Radial is on |
| pl1-snap | Snap | Puts both channels on a grid: a bitcrusher to the ear and pixels on the screen. Five bits is the coarser. | 105 | - |
| pl1-modes | Chord · Each note | Where Crush and Custom act. Chord bends the sum of the notes, which turns a chord to grit; Each note bends every note alone. | 129 | yes — Each note is matched to Chord's level as you play, settling over about half a second; in Dyad and Mono the notes are not summed, so the two are the same; under a full voice budget Each note steps down to 1× before a note goes, and the line says so; Spin acts on each note by design, so the switch shows Each note, faint, under it |
| pl1-mode | Chord · Each note | Where the bends act: on the chord, after the notes are summed, or on each note before the sum. | 94 | - |
| pl1-os1 | Oversampling (1×) | The bending ones at the sample rate: cheapest, and what they add above half of it folds back as stray notes out of the key. | 123 | yes — the bending ones are Mirror, Radial, Twist and Snap; while any is on the picture and sound are 0.7 ms later; the clip’s worst stray tone at 4 kHz is 27, 55 and 108 dB down at 1×, 2× and 4× |
| pl1-os2 | Oversampling (2×) | The bending ones at twice the sample rate, the default, so most of the stray tones they add are filtered off rather than folded back. | 133 | yes — as 1× |
| pl1-os4 | Oversampling (4×) | Four times the sample rate: cleaner still on a hard clip or a high note, at twice the cost of 2×. Fold and Snap stay rough at any rate. | 135 | yes — as 1× |
| pl1-scaleX | Scale X | From an older setup: the left's level before the bend, kept so it plays as it did. Space's Width widens after the bend. | 119 | - |
| pl1-scaleY | Scale Y | From an older setup: the right's level before the bend, kept so it plays as it did. Space's Width widens after the bend. | 120 | - |
| pl1-shear | Shear | From an older setup: some of the right fed into the left, before the bend, kept so it plays as it did. | 102 | - |
| pl1-soft | Soft | Rounds the corners of Mirror, Fold and Snap: less fizz, and at 100 Snap's steps are smooth. It makes Fold act sooner, below the radius too. | 139 | yes — Clip and Twist have no corner to round and ignore it; at 100 Fold is a sine folder, which lifts a figure inside the radius by up to 3.9 dB |

### EQ

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| eq1-link | EQ’s link | Whether the EQ is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 136 | - |
| sp1-link | Space's link | Whether Space is the same in both hands or this hand's own. Unlinking starts the other hand as a copy; linking copies this one over it. | 135 | - |
| sp1-width | Width | The side scaled, the middle kept: nought is mono, 100 as it was, 150 wider. The mono sum never changes. | 103 | - |
| sp1-turn | Turn | Turns the sound and the figure up to 45 degrees either way: on a mono sound a pan that keeps its power, and mono-safe. | 118 | yes — at 45 degrees a mono line loses 3 dB in mono and no more; past it a line would cancel in mono, so the knob stops there; it can take a source |
| sp1-swing | Swing | Swings the turn back and forth smoothly at this rate, within 45 degrees. With the Picture reading, it can keep a held note moving. | 130 | yes — under the arrow it can follow the tempo in bars, or go right round, which is not mono-safe; it adds no partial, only movement |
| sp1-sync | Swing in | Ties the Swing to the tempo, from eight bars to a beat; Free uses its own rate. | 86 | - |
| sp1-offset | Offset | Puts the right channel up to 20 ms later: a line opens into an ellipse. In mono it is a comb, notches through the sound. | 120 | - |
| sp1-full | Swing all the way round | Turns the sound right round rather than swinging it: through the angles where a mono sound cancels in mono. | 107 | - |
| eq1-on | EQ on | Whether the EQ is in: off, it is not there at all and keeps its curve; on, you hear the curve. Its switch, and the editor's, press it. | 134 | - |
| eq1-thumb | The EQ’s curve | What the five points do together, 20 Hz to 20 kHz; flat and grey while the EQ is off. Press it to shape the curve over the tabs. | 128 | - |
| eqEditorOn | EQ on or off | Off, the EQ is not there at all and its curve is kept; on, you hear the bands switched on. Moving a point switches it on. | 121 | - |
| eqEditorClose | Close | Closes the EQ’s editor and brings the tab back. The curve stays as you left it. | 79 | - |
| eq1-low | Low | Lifts or cuts everything below the low shelf’s corner, from 16 dB down to 12 up: weight under the sound, the figure longer at its lowest notes. | 143 | yes — a shelf, the Web Audio node’s, on both channels alike; where it acts is Low at, in the editor, under the curve |
| eq1-mid | Mid | Lifts or cuts a band around Mid at, as wide as Width, from 16 dB down to 12 up: a boost brings that part forward, a cut hollows it out. | 135 | - |
| eq1-high | High | Lifts or cuts everything above the high shelf’s corner, from 16 dB down to 12 up: air over the sound, or a darker one with softer corners. | 138 | - |
| eq1-lowFreq | Low at | Where the low shelf turns, anywhere from 20 Hz to 20 kHz; it starts at 160 Hz. The gain is half its full amount there. | 118 | - |
| eq1-midFreq | Mid at | The middle of the mid band, anywhere from 20 Hz to 20 kHz; it starts at 1 kHz. | 78 | - |
| eq1-midWidth | Width | How wide the mid band is, from a fifth of an octave, a narrow notch or peak, to four octaves, a broad tilt of the middle. | 121 | - |
| eq1-highFreq | High at | Where the high shelf turns, anywhere from 20 Hz to 20 kHz; it starts at 4 kHz. Near the top it reaches only the last overtones. | 127 | - |
| eq1-cutLowFreq | Low cut | Takes away everything below it, 12 dB an octave, anywhere from 20 Hz to 20 kHz. It starts at 30 Hz, switched off. | 113 | - |
| eq1-cutLowQ | Q | The low cut's resonance: 0.71 is the flattest, with no bump; up to 4 rings a bump of 12 dB at the cut; 0.5 rounds it softer. | 124 | - |
| eq1-cutHighFreq | High cut | Takes away everything above it, 12 dB an octave, anywhere from 20 Hz to 20 kHz. It starts at 18 kHz, switched off. | 114 | - |
| eq1-cutHighQ | Q | The high cut's resonance: 0.71 is the flattest, with no bump; up to 4 rings a bump of 12 dB at the cut; 0.5 rounds it softer. | 125 | - |
| eq1-cutLowOn | Low cut on | Whether the low cut is in. It starts off, at 30 Hz; switched on, it cuts there at once. Its lamp in the strip presses it. | 121 | - |
| eq1-lowOn | Low shelf on | Whether the low shelf is in: off, it is out of the sound and keeps its gain. Its lamp in the EQ's strip presses it. | 115 | - |
| eq1-midOn | Mid on | Whether the mid band is in: off, it is out of the sound and keeps its gain and width. Its lamp in the EQ's strip presses it. | 124 | - |
| eq1-highOn | High shelf on | Whether the high shelf is in: off, it is out of the sound and keeps its gain. Its lamp in the EQ's strip presses it. | 116 | - |
| eq1-cutHighOn | High cut on | Whether the high cut is in. It starts off, at 18 kHz; switched on, it cuts there at once. Its lamp in the strip presses it. | 123 | - |
| eqBandReset | Reset band | Puts the chosen band back where it starts, a gain of nought or a cut at its start, and leaves its switch as it is. | 114 | - |

### Phaser

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| ph1-link | Phaser’s link | Whether the phaser is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 140 | - |
| ph1-mix | Mix | How much phaser you hear; nought is off. It opens a line into a loop that widens and closes, and twists a figure unevenly. | 122 | yes — with Picture above nought, Memory brings it in on a figure that has stopped moving; a source on it runs the phaser from nought |
| ph1-rate | Sweep | How fast the notches sweep, one channel on a sine and the other on its cosine: the pace at which the loop widens and closes. | 124 | - |
| ph1-depth | Range | How far the sweep reaches, up to two and a half octaves either side of 700 Hz. At nought the notches stand still. | 113 | - |
| ph1-feedback | Resonance | Feeds the phaser back on itself to sharpen its two notches. Stops at 0.75 so it never rings on, and takes no source. | 116 | - |

### Chorus

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| ch1-link | Chorus’s link | Whether the chorus is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 140 | - |
| ch1-mix | Mix | How much chorus you hear; nought is off. A late copy of the pair whose lateness swings, so the figure breathes and turns. | 121 | - |
| ch1-rate | Rate | How fast the copy’s lateness swings, one channel on a sine and the other on its cosine: the pace the figure breathes and turns at. | 130 | - |
| ch1-depth | Depth | How far the copy’s lateness swings either side of Centre. More is a wider wobble in pitch and a figure that breathes further. | 125 | - |
| ch1-time | Centre · Delay | How late the copy sits, 1 to 30 ms; short, with Feedback up, it rings. In Drift, Delay: how late the latest copy sits, from 5 ms. | 129 | - |
| ch1-feedback | Feedback | Feeds the copy back into itself, which makes the chorus a flanger: with a short Centre it rings at a pitch of its own. | 118 | - |
| ch1-modes | Chorus · Drift | The Chorus, a late copy swinging in time, or Drift: three to six copies, each shifted by its own slow hertz, so it moves with no wobble in pitch. | 145 | yes — Drift is a frequency-shift ensemble: each copy beats against the sound at its own rate, rates that share no small ratio, so the motion never lines up; the copies are high passed at 150 Hz, so the bass stays dry and in the middle; Depth and Feedback are the Chorus's alone, Width, Copies and Wander Drift's; Mix, Rate and the Delay (the Chorus's Centre) are both's |
| ch1-mode | Mode | The Chorus's mode: the Chorus, or Drift. | 40 | - |
| ch1-width | Width | Spreads Drift's copies to the two sides. 50% is about the Chorus's width; 100% makes the ears unrelated and loses about 3 dB in mono. | 133 | yes — measured on a held triad at a Mix of 60: the left and right alike by 0.69 at nought, 0.34 at 50%, 0.09 at 75% and -0.11 at 100%, against the Chorus's 0.64; in mono the copies are where they were at every Width, so what the Width adds to the sides is lost there, 1.0 dB more than the dry at 50%, 1.9 at 75% and 2.8 at 100%; the line says not mono-safe from 75% |
| ch1-copies | Copies | How many shifted copies Drift makes, three to six, each its own lateness and its own slow shift. More is thicker. | 113 | - |
| ch1-wander | Wander | Lets each copy's shift wander on its own, so the motion never quite repeats. At nought each shift is steady. | 108 | - |

### Delay

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| dl1-link | Delay’s link | Whether the delay is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 139 | - |
| dl1-mix | Mix | How loud the repeats are; nought is off. In X–Y they are ghost figures trailing the live one. | 93 | yes — a source on it brings repeats in from none, and the delay keeps listening at nought; with Picture above nought, Motion pushes it; near full it keeps a held chord moving |
| dl1-ms | Time | How long before each repeat, up to two seconds. Greyed while Sync follows the tempo; a source on it bends the repeats’ pitch, like tape. | 136 | - |
| dl1-feedback | Feedback | How many times each repeat comes back. Stops at 0.9, so it always dies away, and no source can be patched onto it. | 114 | - |
| dl1-tone | Tone | Darkens each repeat on its way round, so each comes back duller than the last. At the top it is open and changes nothing. | 121 | - |
| dl1-lowCut | Low cut | Thins each repeat on its way round, up to 1 kHz, so each comes back thinner than the last. At nought it is off. | 111 | - |
| dl1-width | Width | How far apart the repeats are heard. At nought they collapse to a line on the diagonal; at 100% as played; at 200% twice as wide. | 129 | - |
| dl1-wow | Wow | Drifts the delay time slowly, as a tape’s speed drifts, so each repeat is a little off pitch and its ghost figure turns. | 120 | - |
| dl1-sync | Sync | Free, or the time as a note value of the tempo in Perform, following it when it moves. While it is synced, Time is greyed. | 122 | - |
| dl1-pingPong | Ping-pong | Sends each repeat to the other side, so the ghost figures alternate between the figure and its reflection across the diagonal. | 126 | - |
| dl1-shift | Shift | Turns each repeat this many hertz up or down before it is heard and fed back, so the repeats climb or fall a step a pass. Nought is off. | 136 | yes — a clean frequency shift, every partial moved by the same hertz, so a repeat is not transposed but bent out of tune and further each pass; inside the loop a low pass at the top less the shift and, shifted down, a high pass at the shift keep a pass from wrapping past the top or through nought, so it stays bounded at any Feedback |
| dl1-fades | Even · Phosphor | How the repeats fade. Even: each by the Feedback. Phosphor: a loud one faster and a soft one slower, so their trails end at the same faint level. | 145 | yes — a phosphor's light fades hyperbolically, bright light fast and dim light slowly; here each pass's Feedback is divided by one plus twenty times how loud the repeat coming back is; the law is fixed, with no Kinetics knob: the Feedback already says how long a trail is |
| dl1-fade | Fade | How the repeats fade: Even, by the Feedback, or Phosphor, loud ones faster than soft. | 85 | - |

### Reverb

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| rv1-link | Reverb’s link | Whether the reverb is the same in both hands or this hand’s own. Unlinking starts the other hand as a copy; linking copies this one over it. | 140 | - |
| rv1-mix | Mix | How loud the tail is; nought is off. Past 0.2 it keeps a held chord moving: the screen goes on drawing the tail and Scan reading it. | 132 | yes — its switch gives 0.15, which keeps every preset under its heading; the loudest settings are bounded, not forbidden, the owner’s call over a defence that would make Scan’s knob lie |
| rv1-size | Size | How long the tail takes to fall away, from 0.3 to 9 seconds. Longer leaves a longer trail of where the figure has been. | 119 | - |
| rv1-tone | Tone | How dark the tail is: lower takes more of the top off it, down to 500 Hz. At the top it is open. | 96 | - |
| rv1-pre | Pre-delay | How long before the tail starts, up to 100 ms, so a note’s attack is heard clear of it. | 87 | - |
| rv1-spread | Spread | At nought both channels get the same tail and the figure survives it. Up, each gets its own, an ordinary stereo reverb, and the figure clouds over. | 147 | yes — two identical networks, one per channel, alike to the last coefficient at nought; turned up, the cloud is what Scan reads and the loop hears |

### Rotary

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| ro1-link | Rotary’s link | Whether the Rotary is the same in both hands or this hand’s own. Unlinked, each hand’s rotors turn at their own speed. | 118 | - |
| ro1-mix | Mix | How much of what you hear is the speaker; nought is off. The speaker is the sound itself, so its switch gives 100. | 114 | - |
| ro1-speed | Speed | Chorale at nought, tremolo at 100. The horn gets there in about a second and a half, the drum five or six seconds behind. | 121 | yes — a measured Leslie 147’s speeds, 0.80 and 6.70 turns a second the horn, 0.67 and 5.70 the drum; between them on a log scale; a routing on it is the organist’s half-moon switch, and the rotors still follow with their own weight; while they turn the speaker keeps a held chord moving |
| ro1-width | Width | How far apart the two microphones stand round the cabinet, up to 60 degrees either side: wider swings the figure and the sound further. | 135 | yes — both microphones hear one Doppler, so the pair stays mono-safe: at most 1.8 dB lost in mono at the widest; not a modulation destination, since a source on it would swing that loss |
| ro1-brake | Brake | Stops both rotors where they are: the horn parked at some angle, coloured but still. Let off, they spin back up to Speed. | 121 | - |

## The picture and the modulation

### The screen's toolbar

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| dispYT | Y–T | Each channel drawn against time, as a waveform. Scan reads the waveform as it is drawn, so the timebase moves the tone too. | 123 | yes — in Y–T Scan and the three reads read the lanes as drawn, so timebase and zoom reach the sound |
| dispXY | X–Y | The left channel against the right, drawn as one figure: the picture Scan is made to read. Turns Persistence on if it was off. | 126 | yes — switching in with Persistence off sets it to a short fade, once; change it after and it stays |
| dispSpect | Spect | Frequency up, time running right to left, loudness as ink. Scan and the picture read nothing here, so the tone keeps its last wave. | 131 | yes — the photocell reads nothing too, and Persistence is greyed |
| drawPaint | Paint | The sound paints, and Scan and the Picture amount read the paint; the photocell and score still read the trace. Y–T, X–Y or Spect go back. | 138 | yes — painting, step 2: the fourth place in the display switch; time goes clockwise, one turn in 8 s, pitch outward; each note reads its own ring; Glow is wet paint, Motion paint being laid, Memory new paint on old; Persistence is the painting's own half-life, kept apart from the trace's; the player's hands are on the brush (step 3): the pedal joins a hand's notes into one stroke, the wheel loads it from its rest at the bottom, the bend moves it and, away from rest, pushes the wet stroke aside like a palette knife, a hard strike throws drops of paint and pressure widens it, the wheel and pressure as well as what Expression gives them to; the photocell and the score read the trace's grid, which goes on underneath, a known limit of this step |
| clearButton | Clear | Wipes the screen and the light Scan and the photocell read, so the picture builds up again from nothing. Persistence stays as set. | 130 | - |
| enlargeButton | Enlarge | Fills the window with the screen; Esc or this again brings the face back. Nothing it does changes the sound or is a step in undo. | 129 | yes — added in G4: it replaced the Scope view; the panes show only in it; the light Scan reads is kept as it opens and closes, the canvas redrawn from blank |

### The screen's toolbar › Enlarge

Shown only while the screen is enlarged (G4). All of them are the look's alone.

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| pictureOnly | Picture only | Hides all that is drawn over the trace: the graticule and its labels, the reticle, the loop, the hand's mark, the verdict and the panes. | 136 | yes — what it hides is drawn apart from the light Scan reads, so the sound is the same either way |
| handsBoth | Which hands: Both | Draws both hands' figures. Only the look: Scan reads both however many are drawn. | 81 | - |
| handsA | Which hands: Lower (A) | Draws only the lower hand’s figure (A’s, layered), so two figures piled into one cloud can be seen apart. Only the look. | 120 | - |
| handsB | Which hands: Upper (B) | Draws only the upper hand’s figure (B’s, layered), so two figures piled into one cloud can be seen apart. Only the look. | 120 | - |
| enlargeTrail | Trail | How long the enlarged screen keeps a stroke: as heard, half as long, or short. Only the look: Scan reads the Persistence's trail. | 129 | yes — Half halves the half-life, Short is the Persistence menu's Short; an infinite Persistence's Half is Long's |

### The Picture section

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| linkPicture | Picture’s link | Whether Amount, Scan and Strike are the same in both hands or each hand’s own. Softness and Persistence are the screen’s, shared. | 129 | yes — unlinking starts the other hand as a copy of this one and linking copies this one over it; the title says the hand while it is its own; a host’s Amount and Strike move both while linked, the hand being edited otherwise |
| pictureMore | Advanced | Opens what Scan reads and the score, and the screen’s look: the beam, its inks, the panes and the loop overlay. | 111 | - |
| pictureAmount | Amount | How far the picture moves the sound by itself: its glow folds it, its motion echoes it, its memory phases it. At nought, a plain synthesiser. | 141 | yes — the three reads and their meters; a keyboard’s expression pedal (CC 11) sets it; every preset sets it; it shares half a control’s reach with the photocell |
| oscScan | Scan | How much of the voice’s wave is read off the screen, up to 80 per cent. A moving picture moves the tone; a still one is a still tone. | 133 | yes — read sixty times a second round a circle by the figure; the pitch holds; reined in to a quarter while the loop runs away; with a split, the hand being edited, or both while the Picture is linked |
| scanStrike | Strike | How brightly each note lights the screen where Scan reads it. Higher, and every new note flares in the tone, then settles as the light fades. | 141 | yes — only while Scan is above nought; each note at its own place round the circle, as hard as it was played |
| scanSoft | Softness | How much the light is blurred before Scan reads it. At nought thin lines read as spikes and buzz; higher is rounder. Only while Scan is on. | 139 | - |
| scanMemory | Persistence | How long a stroke takes to fade to half: the trace’s, or in Paint the painting’s own. Longer, and the tone and the picture’s reads remember more. | 145 | yes — the screen’s, shared by both hands; in Trace the photocell’s memory too and the same setting as the menu over the screen; in Paint the painting’s half-life, a second to two minutes, kept apart from the trace’s |
| output | Output | How loud you hear it, after everything, and nothing else: the picture, Scan and the loop are the same at any setting. No preset changes it. | 139 | yes — both hands’, on what is heard alone, like a monitor’s volume; −6 dB at 71, −12 dB at 50, unity at the top; no preset, code, undo step or morph moves it; this browser remembers it, and in the plugin the project keeps it and a host can automate it; its meter is what is heard |
| stereoWidth | Width | How wide each note is heard: at nought every note the same in both ears, at a hundred each its own ring. No note moves as others join it. | 137 | yes — both hands’, on what is heard alone, before the Output; every note in both ears whatever else is held, its left behind its right by up to a quarter of its own cycle, so a hundred is a lone note as it always was, fifty an eighth and nought mono; the rack's modules come after it, so a delay's or a reverb's own spread is theirs; the picture, Scan and the loop are the same to the bit at any setting; the input is heard as it comes; no preset, code, undo step or morph moves it; this browser remembers it, and in the plugin the project keeps it and a host can automate it; while the Width is on what's drawn too it is put away, and the sound's own Width takes its place |
| soundWidth | Width | The sound's own Width, saved with it, while the Width is on what's drawn too: the screen draws every note at it, and you hear what's drawn. | 139 | yes - the ring before its name says it is the sound's, as a gold dot says the host can move one; in the setup as soundWidth, so a preset, a code, undo and the morph move it, where the Width on what you hear is the player's and none of theirs; nought draws and plays every note the same on both sides, a hundred each its own ring |
| widthDraw | Draw width | On, the Width is the sound's and drawn too: Scan reads it and the setup keeps it. Off, it is only how wide you hear, and the screen never sees it. | 146 | - |
| widthHeard | Heard | The Width is yours and only how wide you hear: the screen draws the notes against each other, and the picture and Scan never hear it. | 133 | - |
| widthDrawn | Drawn too | The Width is the sound's: the screen draws every note at it, so the speakers are the screen again, Scan reads it, and the setup keeps it. | 137 | yes: what it costs - the figure of two notes drawn against each other goes, the notes' rings summed instead, so Scan and the picture read another figure and the sound changes; the effects run once rather than twice; a preset made on what you hear plays differently here |

### Picture › Advanced

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| pictureClose | Close | Closes Advanced. Everything set in it stays set, the loop overlay and the panes included. | 89 | - |

### Picture › Advanced › What Scan reads

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| scanReadsA | Reads (Lower) | Whose picture the lower hand’s Scan reads: its own, the upper’s, or both averaged. Crossed, each hand’s tone comes from the other’s figure. | 139 | yes — shown only while each hand draws a figure; crossed loops are reined in together when either runs away |
| scanReadsB | Reads (Upper) | Whose picture the upper hand’s Scan reads: its own, the lower’s, or both averaged. Shown only while each hand draws a figure of its own. | 136 | - |
| scanString | String | How loosely the wave hangs from what Scan reads. Higher, and the tone lags the picture, overshoots and drifts, and a held chord keeps moving. | 141 | yes — Scan String (4 Dec, web/docs/scan-string.md): a string between the reading and the wave, each harmonic its own slow swing; at nought, today's Scan to the bit; each hand's own on the Picture's link; faint while the hand's Scan is at nought; neither a modulation destination nor a host knob; one knob since 7 Dec (the owner's), its Pace fixed in the law at half a hertz, where that knob's default stood |
| pictureMovesA | Pictures (Lower) | Whose sound the lower hand’s picture moves through the Amount: its own, the upper’s, or both. A sound hearing two takes their average. | 134 | - |
| pictureMovesB | Pictures (Upper) | Whose sound the upper hand’s picture moves through the Amount: its own, the lower’s, or both. Shown only while each hand draws a figure. | 136 | - |

### Picture › Advanced › How the picture responds

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| pictureResponds | Responds to | What the Amount’s push follows: Change flares at a new or harder gesture and settles; Level follows how much is lit; Both is a base with a flare. | 145 | yes — each hand’s own on the Picture’s link, or both while it is linked; Change is the start until the owner has heard the three; the read is the hand’s own picture’s, so with *Pictures* crossed a hand’s response goes with its picture to the other’s sound; on a fixed scale, so a held chord settles rather than swelling by itself; the upper hand's own (and its Swell, Rise and fall) acts only while each hand draws its own figure, in X–Y - in Y–T both hands follow the lower hand's, and the line says so while the upper hand's own is being edited (23 Nov) |
| pictureSwell | Swell | The picture breathing by itself while a chord is held, smoothly, at a rate the Persistence sets: slower as the light lingers. Off, a held chord rests. | 150 | - |
| pictureFeel | Rise, fall | How quickly the push comes and how slowly it goes: Snappy, Smooth or Slow, or Custom with a knob for each. | 106 | - |
| pictureRise | Rise | How long the push takes to come when the picture asks for more. Shown with Custom. | 82 | - |
| pictureFall | Fall | How long the push takes to go when the picture asks for less. Longer, and a swell outlasts the playing that made it. | 116 | - |

### Picture › Advanced › Score

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| scoreOn | Play the picture | Plays the screen as a score: a playhead crosses it at the tempo, low on the screen low in pitch, and the brightest points are the notes. | 136 | yes — in the page’s key, in the generator’s voice and out to MIDI; heard, not drawn; silent while the scope is stopped |
| scoreStep | Step | How long the playhead stays on each column of the screen, as a note value at the tempo. Shorter, and the melody runs faster. | 124 | - |
| scoreVoices | Notes a step | The most notes a step plays: the brightest points in the column, loudest first. One note is a melody; more are chords. | 118 | - |
| scoreLow | From | The note at the bottom of the screen. The rows go up from it in the page’s key. | 79 | - |
| scoreOctaves | Octaves | How many octaves the screen’s height covers, up from the bottom note. More octaves, wider leaps from the same picture. | 118 | - |

### Picture › Advanced › Only the look

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| loopButton | Loop | Draws over the screen where Scan reads, the wave it is playing and the picture’s verdict. Only the look; nothing shows until Scan is on. | 136 | - |
| panesButton | Panes | Chooses the panes shown beside the screen in Enlarge: goniometer, spectrum, harmonics and tuner, and the spectrogram’s span. Only the look. | 139 | - |
| panesClose | Close | Closes the list of panes; the ones ticked show beside the enlarged screen. | 74 | - |

### Picture › Advanced › Beam

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| beamLevel | Intensity | How much the trace dims where it moves fast, as a real beam does: bright at the turns, faint in the sweeps. Scan reads the dimming too. | 135 | yes — under “Only the look”, yet the dimmed light is what Scan and the reads take in (see Questions) |
| inkAccent | Ink: Rose | Draws the X–Y figure in rose, the accent. Only the look: Scan reads the light, not its colour, and Y–T lanes keep their own inks. | 129 | - |
| inkCh1 | Ink: Charcoal | Draws the X–Y figure in charcoal. Only the look: Scan reads the light, not its colour. | 86 | - |
| inkCh2 | Ink: Slate | Draws the X–Y figure in slate. Only the look: Scan reads the light, not its colour. | 83 | - |
| inkCh3 | Ink: Olive | Draws the X–Y figure in olive. Only the look: Scan reads the light, not its colour. | 83 | - |
| inkCh4 | Ink: Sage | Draws the X–Y figure in sage. Only the look: Scan reads the light, not its colour. | 82 | - |
| inkCh5 | Ink: Plum | Draws the X–Y figure in plum. Only the look: Scan reads the light, not its colour. | 82 | - |
| bInk | The second hand’s ink | The colour of the second hand’s figure while each hand draws one, kept for the row of swatches beside the first hand’s: its lane’s ink to start. | 144 | - |
| bInkLane | Second hand: its lane’s ink | Draws the second hand’s figure in its lane’s ink, as in Y–T. Dimmed with one figure drawn, and still choosable for when there are two. | 134 | - |
| bInkAccent | Second hand: Rose | Draws the second hand’s figure in rose. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 128 | - |
| bInkCh1 | Second hand: Charcoal | Draws the second hand’s figure in charcoal. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 132 | - |
| bInkCh2 | Second hand: Slate | Draws the second hand’s figure in slate. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 129 | - |
| bInkCh3 | Second hand: Olive | Draws the second hand’s figure in olive. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 129 | - |
| bInkCh4 | Second hand: Sage | Draws the second hand’s figure in sage. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 128 | - |
| bInkCh5 | Second hand: Plum | Draws the second hand’s figure in plum. Dimmed with one figure drawn, and still choosable for when there are two. Only the look. | 128 | - |
| traceWidth | Thickness | How thick the trace is drawn. Only the look: Scan reads where the beam went, not how wide it was drawn. | 103 | - |
| graticuleOn | Graticule | Rules the screen’s divisions over the paper, or leaves it bare. Only the look: Scan never reads the grid. | 105 | - |
| beamXY | X–Y | Lets Intensity dim the X–Y figure where it moves fast. Unticked, the whole figure is full ink, and Scan reads it that way. | 122 | - |
| beamYT | Y–T waveform | Lets Intensity dim the waveform where it moves fast, and Scan reads the dimming. Off to start: dimming a square’s steep edge hides what Y–T shows. | 146 | - |
| beamGoni | Goniometer | Lets Intensity dim the goniometer’s trace where it moves fast, as on the main screen. Only the look. | 100 | - |

### A modulation card’s editor

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| modEditorClose | Close | Closes the editor and brings the tab back. The source keeps moving everything it is on. | 87 | - |
| routingsButton | Routings | Opens every routing in one place, by source or by destination, with a switch per source and the fade. The number is how many. | 125 | - |

### A modulation card’s editor › LFO 1 and LFO 2

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| lfoShape0 | Shape | The shape the LFO plays: one of today's five, or drawn. The editor's seven small shapes and its drawing set it. | 111 | - |
| lfoSync0 | Sync | Free, or the note value the LFO follows in tempo, starting again on the beat. Rate in sets it; in tempo, the Rate knob turns it. | 128 | - |
| lfoRate0 | Rate | How fast the LFO sweeps, from 0.01 to 8 cycles a second. In tempo it turns through the note values instead. | 107 | - |
| lfoPhase0 | Phase | Where in its cycle the shape is read from, 0 to 355 degrees: where a restart begins, and how far LFO 1 sits from LFO 2. | 119 | - |
| lfoStarts0 | Starts again | Free runs on; Each note starts the shape again on every key; Each phrase on a key struck with no other down. | 108 | - |
| lfoDrawn0 | The shape | The LFO's drawn points as text: what its drawing writes and a setup carries. | 76 | - |
| lfoGrid | Grid | How many steps to the cycle a dragged point snaps to. Hold Shift while dragging to place it freely. | 99 | - |
| lfoHoldNote | Hold a note | Plays a note while it is held down, so the shape can be heard and its dot watched without a keyboard. | 101 | - |
| lfoSilence | Silence | Keeps the LFO's routings and hears none of them, as its switch in Routings does. Press it again to hear them. | 109 | - |
| srcDetail-add | Add a destination | Puts this source on another control, from every one it can reach. Dragging its card onto a knob does the same. | 110 | - |

### A modulation card’s editor › The Envelope

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| menvOwn | Its own | Gives the Envelope four times of its own, one swell for the notes held. Off, it follows Play’s amp envelope. | 108 | yes — it follows until any of its four is edited, which makes it its own; its own ignores how hard you play; Play’s, in poly, is the loudest note’s; it moves only while a keyboard plays the generator |
| menvFollow | Follow the amp envelope | Puts the Envelope back to following Play’s amp envelope. Its own four are kept, for the next time it is edited. | 111 | - |
| menvPhrase | Each phrase | Starts when you play after silence; notes played while it is open join the same swell. Choosing it makes the envelope its own. | 126 | - |
| menvEvery | Every note | Starts its attack again on every new note, from where it has got to, so a run is a row of rises. Choosing it makes it its own. | 126 | - |
| menvAtk | Attack | How long the Envelope takes to rise when it starts, up to twenty seconds. Following, it shows Play’s; turning it makes it its own. | 130 | - |
| menvDec | Decay | How long it takes to fall from the top to Sustain, up to twenty seconds. Following, it shows Play’s; turning it makes it its own. | 129 | - |
| menvSus | Sustain | Where it rests while notes are held, from nought to the top. Following, it shows Play’s; turning it makes it its own. | 117 | - |
| menvRel | Release | How long it takes to fall to nought after the last key lifts, up to twenty seconds. Turning it while following makes it its own. | 128 | - |
| menvDelay | Delay | How long after it starts the Envelope waits before it rises, up to five seconds. Turning it while following makes it its own. | 125 | - |
| menvHold | Hold | How long it stays at the top before it falls, up to five seconds. Turning it while following makes it its own. | 110 | - |
| menvShape | The shape | The Envelope's own points between its knobs, as text: what its drawing writes and a setup carries. | 98 | - |
| menvShapes | Shape | Starts the Envelope from a shape: its six knobs and its points. Choosing one while following makes it its own. | 110 | - |
| menvLoop | Loop | Loops the Envelope while a note is held, from the attack's end back to its sustain point. Press it again for no loop. | 117 | - |
| menvHoldNote | Hold a note | Plays a note while it is held down, so the shape can be heard and its dot watched without a keyboard. | 101 | - |

### Play's figures

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| figTab-amp | Amp | The amp envelope, drawn the figure area's width with its six knobs. Its summary is the attack, decay, sustain and release. | 121 | - |
| figTab-filter | Filter | The voice filter's response and its envelope, with their ten knobs. Its summary is the type, the cutoff and the sweep. | 117 | - |
| figTab-wave | Wave | One cycle of what the generator plays, with the shape's own controls under it: the pulse's width, the morph, the drawbars. | 121 | - |

### Ink's figures

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| inkTab-osc | Oscillator | Both channels over the voice's whole pattern, with its controls in one row. Its summary is the ratio and whatever is turned. | 124 | - |
| inkTab-shp | Shaping | The shaper's curve and two cycles through it, with Drive, Fold, Crush and Rate. Its summary is whatever is turned, or clean. | 124 | - |

### The on-screen keyboard

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| keysDown | Down an octave | Moves the on-screen keys down an octave; Z does the same from the computer keyboard. | 84 | - |
| keysUp | Up an octave | Moves the on-screen keys up an octave; X does the same from the computer keyboard. | 82 | - |
| keysLatch | Tap to hold | Each tap holds its note until you tap it again, so a mouse can hold a chord. Unticking lets go of every note it held. | 117 | - |
| keysPedal | Pedal | The sustain pedal: press to hold every note after you let go, press again to lift. Holding the space bar does the same. | 119 | yes: in Paint a note struck while it is down goes on with the last one's stroke, even after the last one has died away; the brush still lays only while there is sound, so a pluck under the pedal is painted as it sounds |
| keysVelocity | Velocity | How hard the on-screen keys and the typed letters play: louder, and a brighter strike on the screen where Scan reads. | 117 | - |
| keysClose | Hide the keyboard | Hides the keys and lets go of every note they hold. The letters and the space bar go back to their usual jobs. | 110 | - |

## Around the instrument

### Header

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| editHandA | Editing: Lower | Puts the lower hand on the face: its own sections show and write its values. Named A when layered. Only with a split or layers. | 127 | yes — a section linked is both hands whichever is chosen; the hand’s figure’s ink on its dot; the tab cards say where the hands differ |
| editHandB | Editing: Upper | Puts the upper hand on the face: its own sections show and write its values. Named B when layered. Only with a split or layers. | 127 | - |
| muteHandA | Mute: Lower | Silences the lower hand, heard and drawn: the picture is the sound, so its figure goes too. Alt-click to hear it alone. Never saved. | 132 | yes: only with two hands; a preset or a code loaded, or one hand again, unmutes both; undo leaves it, since it puts back the sound and not what you were listening to; the instrument is told and keeps nothing of it, so a host's project never opens with a hand silent |
| muteHandB | Mute: Upper | Silences the upper hand, heard and drawn: the picture is the sound, so its figure goes too. Alt-click to hear it alone. Never saved. | 132 | yes: only with two hands; a preset or a code loaded, or one hand again, unmutes both; undo leaves it, since it puts back the sound and not what you were listening to; the instrument is told and keeps nothing of it, so a host's project never opens with a hand silent |
| eyeHandA | Reads the picture: Lower | Whether the lower hand’s sound is read off the screen. Shut, its Scan and Picture amount go to nought and are kept; open, they come back. | 137 | yes: only with two hands; a view over the hand's Scan and Picture amount, never a field, so a setup or a host that moves either moves it; opening with nothing kept gives Scan 40 and the Picture amount at nought (web/docs/lead-over-bed.md) |
| eyeHandB | Reads the picture: Upper | Whether the upper hand’s sound is read off the screen. Shut, its Scan and Picture amount go to nought and are kept; open, they come back. | 137 | yes: only with two hands; a view over the hand's Scan and Picture amount, never a field, so a setup or a host that moves either moves it; opening with nothing kept gives Scan 40 and the Picture amount at nought (web/docs/lead-over-bed.md) |
| presetPrev | The previous preset | Loads the previous sound in the bank, in the browser’s order, without opening anything. Your saved sounds are not stepped through. | 130 | - |
| preset | Plain sine | The sound loaded now, with its heading above it, and edited once you change it; Custom for a code pasted. Press to open the preset browser. | 139 | - |
| presetNext | The next preset | Loads the next sound in the bank, in the browser’s order, without opening anything. Your saved sounds are not stepped through. | 126 | - |
| presetBrowse | Browse | Opens the preset browser: the bank under Settled and Breathing, and your saved sounds. Choosing a card there loads nothing. | 123 | - |
| presetSaveHead | Save | Opens the preset browser at its save field, to keep the sound as it is now under a name of your own, in this browser. | 117 | - |
| undoButton | Undo | Takes back your last change, up to a hundred. A knob turned counts once, after it has rested; Ctrl or ⌘ Z does the same. | 120 | yes — what counts as a step (400 ms at rest, only after your own hand; a host’s automation is never one), and that only what a setup code holds is undone (not the fade, the size or the input) |
| redoButton | Redo | Puts back a change Undo took away. Any new change clears what was left to redo; Ctrl or ⌘ Shift Z does the same. | 112 | - |
| performButton | Perform | Opens what is set at the start and played over: the arpeggiator, the clock, the key and tempo, and the morph. | 109 | - |
| helpButton | How this works | Opens the help sheet: what each part of the instrument does to the sound and the picture, and where to find it. | 111 | - |
| menuButton | Settings | Opens what is set once and left: MIDI, the modulation fade, this window’s size, the input and the audio device. | 111 | - |
| persistence | (hidden menu) | Never shown, so never pointed at: the plugin's panel names it. The Persistence knob in the Picture section is the one people turn. | 130 | - |

### Perform

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| performClose | Close | Closes Perform; the arpeggiator and the clock keep running. | 59 | - |

### Perform › Arpeggiator

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| arpMode | Pattern | Plays a held chord a note at a time at the tempo: up, down, up and back, as played or at random. Letting go stops it. | 117 | yes — in the dyad each step pairs your lowest note with the next; switching off with keys down gives the generator the chord; its notes go out through MIDI out |
| arpRate | Step | How long each step of the arpeggio is, at the tempo: from a crotchet (1/4) to a semiquaver triplet (1/16t). | 107 | - |
| arpOctaves | Octaves | How many octaves the arpeggio spreads the chord over, from one to three. | 72 | - |

### Perform › Clock

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| transportPlay | Start · stop | Stops the bar and silences the score; pressed again, starts it from the one and restarts the synced oscillators with it. | 120 | yes — the bar counts in fours and the score reads its columns from it; a device’s MIDI clock, Start, Stop and Continue drive it; the arpeggiator does not follow it |
| clockFrom | Clock | Where the beat comes from: the page’s own clock, a device’s MIDI clock, or the host’s while the plugin plays in a project. | 122 | - |
| transportAt | Position | Where the clock is, by the bar and the beat, counted in fours from the one. Start begins it again from the one. | 111 | - |
| transportState | Clock | Whether the clock is running. Stopped, the score is silent and the bar stands where it was; the arpeggiator follows your hands. | 127 | - |

### Perform › Morph

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| morphStoreA | Store A | Stores every knob as the fader’s left end, and puts the fader there. Store, change the sound, store the other end, then slide. | 126 | - |
| morphPos | Morph | Slides the whole sound between the two stored ends: pitch by octaves, every other knob in a straight line. Menus, switches and the scope’s view stay. | 149 | yes — a knob turned by hand keeps its place until the fader moves; an LFO on it moves the whole sound; the ends are part of the setup code; the timebase, the zoom and the trigger are the view and stay where the player set them, the tempo is heard and slides (G8) |
| morphStoreB | Store B | Stores every knob as the fader’s right end, and puts the fader there, so storing moves nothing you hear. | 104 | - |

### Perform › Key and tempo

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| keyRoot | Key | The page’s one key, which the quantiser and the score play in. | 62 | - |
| keyScale | Scale | Which notes of the key count: Chromatic (every semitone), major, minor or one of the modes. The quantiser and the score use it. | 127 | - |
| quantise | Quantise pitch | Moves the generator’s pitch, after everything patched onto it, to the nearest note of the key: an LFO on the frequency plays a melody. | 134 | yes — a key played outside the scale moves too; it waits a tenth of a semitone past half-way and steps at most forty times a second, so a resting pitch does not flicker |
| quantiseGlide | Glide | How long the quantised pitch takes to slide to each new note, up to 300 ms; off, it steps. Only while Quantise is on. | 117 | - |
| tempo | Tempo | The page’s one tempo, 30 to 300 BPM: the arpeggiator, the score and every synced LFO or delay play at it. | 105 | yes — a device sending MIDI clock sets it while the clock runs and hands it back half a second after it stops |
| tempoTap | Tap tempo | Sets the tempo from your last four taps, and starts the synced oscillators on the beat you tapped. | 98 | - |

### Settings

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| menuClose | Close | Closes Settings. What is set here stays set when you load another sound. | 72 | - |

### Settings › MIDI

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| midiConnect | MIDI in | Asks the browser for MIDI, then listens to every keyboard connected. Needs a secure page; Safari has no Web MIDI. | 113 | yes — a page in an iframe needs the embedding page to allow MIDI, so the published artifact cannot, and the GitHub Pages copy can; setting up a Nord Electro |
| midiOut | MIDI out | A port to send the score’s and the arpeggiator’s notes to. With a synth on Local Off, the picture plays it. | 107 | yes — at most forty notes a second; every note is ended when the scope stops, the page is hidden or the port changes; the readout says sending |
| midiOutCh | MIDI out channel | The MIDI channel those notes go out on, one to sixteen. Changing it ends every note already sent. | 97 | - |
| midiSplitWindow | Chord window | Split by notes, every note waits this many ms so a chord struck at once is dealt by pitch. 0 plays at once. | 107 | yes: 0 to 15 ms, 10 by default; the release and the pedal wait alike, so each note keeps its length and a roll its gaps; at 0 each note is dealt by its rank as it arrives; Play's strip says it and comes here |
| keysOpen | On-screen keys | Two octaves of keys along the foot of the window, played by pointer or computer keyboard. M opens and shuts them from anywhere. Not in the plugin. | 146 | yes: the computer keyboard plays as music software lays it out (A is C, W C sharp, S D, along two rows), Z and X for octaves, Space a held pedal; letters play notes rather than shortcuts while open; Tap to hold for a mouse; in the plugin the host has its own keys and musical typing, so the row is hidden there and M does nothing |

### A modulation card’s editor › The Photocell

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| photoButton | On | Puts a light sensor on the screen, landing on the figure; drag its reticle there to aim it. Off, it reads nought. | 113 | yes — how bright the screen is under it, a source that moves a control at most half way and no faster than two swings a second; Persistence is its memory |
| photoPlace | Place it on the figure | Moves the reticle to the nearest bright part of the figure, as switching it on does. Off, it switches it on. | 108 | - |

### Routings

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| routingsBySource | By source | Lists every routing under the card it comes from, each source with its switch. | 78 | - |
| routingsByDest | By destination | Lists every routing under the control it moves, to see all that is on one knob. | 79 | - |
| routingsClose | Close | Closes Routings and brings the tab back. Every routing and switch stays as set. | 79 | - |
| routingsAllOff | Switch all off | Silences every source’s routings and keeps them; pressed again, it puts them all back. | 86 | - |
| routingsClear | Clear every routing | Takes every routing off, from every source. Undo puts them back. | 64 | - |

### Routings › Fade

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| fadeMode | Fade | Whether modulation eases in and out rather than arriving at once: a routing patched or taken off, a note struck or let go. | 122 | yes — the envelope drawn under it and how to drag it; LFOs, the picture and knobs are not eased; a sound loaded (a preset, New, a code, undo) is never eased but lands at once, knobs and routings, whatever the fade (the owner's call, 11 Nov); kept in this browser, not in a setup code |
| fadeEditA | Fade · Lower (A) | Shows the lower hand’s fade envelope to draw, the upper’s faint behind. Each hand’s sound follows its own; only with two hands. | 127 | - |
| fadeEditB | Fade · Upper (B) | Shows the upper hand’s fade envelope to draw, the lower’s faint behind. Each hand’s sound follows its own; only with two hands. | 127 | - |
| fadeRestart | Restart | Runs the fade’s envelope again, from where it is, on every note you strike. | 75 | - |
| fadeLoop | Loop | Sends the fade’s attack and decay round again and again for as long as a note is held. | 86 | - |

### Settings › This window

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| helpFirst | Help sheet at first | Opens the help sheet over the instrument the first time it opens, in a browser or a host. The ? in the header opens it any time. | 128 | - |
| infoLineOn | Info line | Shows a line like this one along the foot, saying what the control you rest on does. Off hides it; this browser remembers. | 122 | - |
| sizeAuto | Size | 90% in a window under 1100 wide or 680 tall, 100% otherwise, so the plugin’s smallest window fits. Only the look changes. | 121 | - |
| size90 | Size | Everything on the face at 90%, whatever the window. This browser remembers it. | 78 | - |
| size100 | Size | Everything on the face at its own size, whatever the window. This browser remembers it. | 87 | - |
| size125 | Size | Everything on the face at 125%, whatever the window. This browser remembers it. | 79 | - |
| diagCopy | Diagnostic report | Copies what this browser is doing to paste to someone helping: its rate, how long each block of sound takes, the budget, the setup. | 131 | - |

### Settings › Input

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| srcTone | Source | Draws and plays the instrument’s own generator, the one your keys play. Where the instrument starts. | 100 | - |
| srcMic | Source | Draws what comes in at the audio input instead of the generator, a microphone or a line. Choose the device under Audio. | 119 | - |
| micWhole | Split | Draws the input as it arrives: one pair, left against right. | 60 | - |
| micBands | Split | Splits the input into four bands by pitch, so one instrument down one input draws four lanes and a figure that moves as you play. | 129 | yes — four crossovers, honest about it: a kick and a hi-hat part by frequency, not by being recognised; Lanes solos, mutes and lays them out; a band split is never monitored |

### Settings › Audio

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| device | Device | Which input Mic draws. The site’s choice only: in the plugin, the host’s input is used. | 87 | - |
| kindMic | Input is | Says a microphone is plugged in, so it is never sent to the speakers: it would hear them and feed back. | 103 | - |
| kindLine | Input is | Says a line input is plugged in, a keyboard or an interface, which has no ear, so it may be heard through the page. | 115 | yes — a claim you make that the browser cannot check; get it wrong with a microphone and the feedback loop is real |
| monitorLive | Hear it through the page | Plays a line input through the page, tens of milliseconds late. Only for a line, never a band split; wear headphones the first time. | 132 | yes — the latency shown is the browser’s output side only, a floor; hearing the instrument directly and letting the page only look has none |

### Scope & measure

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| measureButton | Scope & measure | Opens the oscilloscope’s own tools over the screen: run, trigger, timebase, scale, the trace filter and the readouts. | 117 | - |
| measureClose | Close | Closes Scope & measure. Its settings stay as you left them, and the readouts stay if you switched them on. | 106 | - |

### Scope & measure › Run

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| mtab-trigger | Trigger | Where the trace starts: the edge, the source lane, the level, the position and the holdoff, drawn on a trace. Its summary is the four. | 134 | - |
| mtab-time | Time | How much time the screen holds and the slice Zoom shows of it, the keys' pitch, and the lag. Its summary is the timebase. | 121 | - |
| mtab-vertical | Vertical | Each lane's scale and offset, AC and mid / side, and the trace filter with its response. Its summary is the lanes shown and the filter. | 135 | - |
| mtab-measure | Measure | The readouts under the screen, the cursors, what the numbers read and a saved reference. Its summary is whether each shows. | 123 | - |
| run | Stop | Holds the trace and the picture the sound reads, so the tone stands while notes sound on. Also silences the score and ends every MIDI note sent. | 144 | - |
| modeAuto | Auto | Draws whatever arrives, triggered or not, so the trace never stops and Scan reads it all. A grey trace is free-running, not a fault. | 132 | - |
| modeNormal | Normal | Holds the last triggered picture while nothing crosses the level, rather than drawing an untriggered one. Scan reads the held picture. | 134 | - |
| modeSingle | Single | Waits for one edge, draws it and stops: how to catch a transient. Scan reads the stopped picture, so the tone stands. Run arms it again. | 136 | - |
| autoset | Autoset | Reads the signal and picks a timebase, a full scale for each lane and a trigger level to fit it, then runs in Auto. | 115 | - |

### Scope & measure › Trigger

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| edgeRising | Rising | Starts the trace where the signal crosses the level going up. Scan reads the trace from there, so the edge changes the sound too. | 129 | - |
| edgeFalling | Falling | Starts the trace where the signal crosses the level going down. Scan reads the trace from there, so the edge changes the sound too. | 131 | - |
| level | Trigger level | How high the signal must cross to start the trace, as a share of full scale: the dashed rose line. Scan reads the trace from there, so the sound too. | 149 | - |
| trigSource0 | Source | Takes the trigger from the first lane. Every lane is cut at that lane’s edge, so they stay in step, and Scan reads them cut there. | 130 | - |
| trigSource1 | Source | Takes the trigger from the second lane. Every lane is cut at that lane’s edge, so they stay in step, and Scan reads them cut there. | 131 | - |
| position | Position | How much of the screen shows what came before the trigger. At 10%, a tenth. Scan reads the window it frames, so the sound changes too. | 134 | - |
| holdoff | Holdoff | Ignores an edge with another close behind it, up to 5 ms, which settles a wave that crosses the level twice a cycle. Scan reads the trace it settles. | 149 | - |

### Scope & measure › Time

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| timebase | Timebase | How much time the screen holds, from a millisecond to half a second across. Scan reads what it holds, in X–Y as in Y–T, so the sound changes too. | 145 | yes — the longest settings depend on the converter’s rate (743 ms at 44.1 kHz, 341 at 96); past it the reading says past the buffer |
| zoom | Zoom | Magnifies the screen: in Y–T a slice around the trigger, in X–Y the figure, on the spectrogram the band. Only the look: Scan reads the whole. | 141 | - |

### Scope & measure › Lanes

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| layStack | Layout | In Y–T, each lane in its own strip with its name: what each part is doing. Scan reads the strips as drawn, so the sound changes too. | 132 | - |
| layOver | Layout | In Y–T, every lane on one graticule: how the lanes line up against each other. Scan reads them as drawn, so the sound changes too. | 130 | - |
| xyX | X–Y pair | Which lane is drawn across, the figure’s X, and so what Scan reads. The goniometer follows the same pair. | 105 | - |
| xyY | X–Y pair | Which lane is drawn upward, the figure’s Y, and so what Scan reads. One lane against itself draws a diagonal line. | 114 | - |

### Scope & measure › Filter

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| filterOn | Filter the trace | Filters the trace, and so what Scan reads from it: a low pass rounds a square towards a sine. Heard directly only on Shaped. | 124 | yes — it runs on the samples, not the audio graph; the screen’s and the speakers’ switches are separate, and straddle the filter, the AC coupling and the turn |
| filterType | Type | Which part the trace filter keeps, and so what Scan reads: low pass the bottom, high pass the top, band pass a band; a notch carves one out. | 140 | - |
| filterCutoff | Cutoff | Where the trace filter acts, 20 Hz to 20 kHz. Lower on a low pass rounds the trace’s corners and what Scan reads; a source on it sweeps. | 136 | - |
| filterRes | Resonance | A peak at the cutoff, in what Scan reads too: nought is gentle, a hundred rings. High, it can push the trace past full scale: Clipping. | 135 | yes — nothing turns it down, since a compressor on the screen would lie about the level; lower Full scale or the amplitude |
| seeDry | Screen reads | The screen, and so Scan, reads the signal as it came in, before the filter, the AC coupling and the turn. The readout says so. | 126 | - |
| seeWet | Screen reads | The screen, and so Scan, reads the signal after the filter, the AC coupling and the turn. | 89 | - |
| hearDry | Speakers get | The speakers get the signal as it came in: the filter, the AC coupling and the turn change the picture, and the sound only through Scan. | 136 | yes — the four combinations of the two switches and what each is for; the instrument's limiter comes before the shaping, so on Shaped a resonant trace is held under full scale by a backstop, not compressed |
| hearWet | Speakers get | The speakers get the trace after the filter, the AC coupling and the turn, all after the instrument's limiter, so a resonant trace can be loud. | 143 | - |

### Scope & measure › Vertical

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| ch1On | Show | Draws this lane in Y–T and gives it a row in the readouts. In Y–T Scan reads only the lanes drawn, so the sound changes too. | 124 | - |
| ch1Ac | AC | Blocks what is not moving, so a DC offset cannot push this lane off the screen. Scan reads the lane coupled, so the sound changes too. | 134 | yes — a one-pole high pass at AC corner; the readouts are about the coupled signal and name the corner |
| ch1Scale | Full scale | The level that reaches the top of the screen, 0 to −50 dBFS. Lower opens up a quiet signal; Scan reads the larger figure, so the sound changes. | 143 | - |
| ch1Offset | Offset | Moves this lane’s trace up or down the screen, and in X–Y the figure along its axis. Scan reads it where it is drawn, so the sound moves too. | 141 | - |
| ch2On | Show | Draws this lane in Y–T and gives it a row in the readouts. In Y–T Scan reads only the lanes drawn, so the sound changes too. | 124 | - |
| ch2Ac | AC | Blocks what is not moving, so a DC offset cannot push this lane off the screen. Scan reads the lane coupled, so the sound changes too. | 134 | yes — as ch1Ac |
| ch2Scale | Full scale | The level that reaches the top of the screen, 0 to −50 dBFS. Lower opens up a quiet signal; Scan reads the larger figure, so the sound changes. | 143 | - |
| ch2Offset | Offset | Moves this lane’s trace up or down the screen, and in X–Y the figure along its axis. Scan reads it where it is drawn, so the sound moves too. | 141 | - |
| midSide | Mid / side | Draws the sum and the difference of a stereo pair in place of left and right: the figure turned 45°, as Scan reads it. Turns Lag X–Y off. | 137 | - |
| lagOn | Lag X–Y | Plots the signal against itself a moment later: one input draws a loop shaped by its harmonics, and Scan reads that loop, so the sound changes. | 143 | yes — a phase portrait, not a Lissajous figure; Auto locks slowly so vibrato turns the loop; not offered on a band split |
| lagAuto | Delay | Sets the delay to a quarter of the note’s period, locked slowly: a pure tone draws a circle, vibrato turns it, and Scan reads it so. | 132 | - |
| lagManual | Delay | Holds the delay where its knob puts it, whatever the note. Scan reads the loop it draws, so the sound changes too. | 114 | - |
| lag | Delay | How far behind the delayed copy is, 0.1 to 40 ms; Scan reads the loop it draws. Only on Set; on Auto it shows what the lock found. | 130 | - |
| lagMix | Heard | How much of the delayed copy reaches the right speaker when the speakers get Shaped: a comb that follows the pitch. Up to 50%. | 126 | yes — 20% is mostly width; in headphones the top of the knob takes some harmonics out of the right ear entirely, on purpose |
| midiTruth | Pitch from the keys | Takes the pitch from the key you play, for the Auto lag and the tuner, rather than estimating it from the sound. | 112 | - |
| midiFollow | Timebase from the keys | Also sets the timebase from the note: about four periods of the lowest note held, so the wave keeps its size as you play. | 121 | - |
| acCorner | AC corner | Where AC coupling starts taking things away, 0.5 to 20 Hz, in what Scan reads too. Ten removes a drift; twenty thins a bass note’s bottom. | 138 | yes — at one hertz an asymmetric signal can read a third higher, which is AC coupling, not a fault; the corner reaches the speakers on Shaped |

### Scope & measure › Measure

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| readoutsOn | Readouts | Shows the numbers under the screen, a row per lane: peak, RMS, frequency, the nearest note, THD. Off to start. | 110 | yes — what each number means; the frequency is the sound’s period, and shows a dash rather than a guess |
| cursorsOn | Cursors | Two time and two level cursors to drag on the Y–T screen; the readout gives each pair’s difference, and Δt as a frequency. | 122 | - |
| measurePre | Numbers read | The numbers read the signal as it arrived, before the Plane’s Turn. | 67 | - |
| measurePost | Numbers read | The numbers read the signal after the Plane’s Turn, as the screen shows it. The level meter and Clipping stay on the signal. | 124 | - |
| saveReference | Save reference | Freezes the trace on screen and keeps it dashed behind the live one in Y–T, so you can see what a change did. | 109 | - |
| clearReference | Clear | Takes the saved reference trace off the screen. | 47 | - |

### Picture › Advanced › Panes

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| goniOn | Goniometer & correlation | A pane beside the screen: left against right turned 45°. Upright is mono, a circle is wide, flat means the channels fight. | 122 | - |
| spectrumOn | Spectrum | A pane beside the screen showing how much of the sound is at each frequency. | 76 | - |
| harmonicsOn | Harmonics & THD | A pane of the fundamental and its partials as bars, with the distortion they add up to. Needs a tone; noise gets no number. | 123 | - |
| tunerOn | Tuner | A pane naming the nearest note, with a needle for how many cents off; against the key you play, if there is one. | 112 | - |
| spectroSpan | Span | How many seconds the spectrogram shows across the screen, two to thirty. Only in the Spect display. | 99 | - |

### Find a control

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| benchSearch | Find a control | Finds any control by name, and by a few other words (adsr, lfo). Choosing a result opens whatever it is behind. Press / from anywhere. | 134 | - |

### Preset browser

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| presetNew | New · a still sine | Loads the still sine the instrument opens on, with the picture at nought, and closes the browser: a start for a sound of your own. | 130 | - |
| presetClose | Close | Closes the browser and keeps what is loaded. Choosing a card loads nothing; Load or a double-click does. | 104 | - |
| presetLoad | Load | Loads the chosen sound and leaves the browser open, to compare it with another. Enter or a double-click loads and closes. | 121 | - |
| presetIntoLower | Load into Lower | Loads the chosen sound into the lower hand as its own, the upper kept as it is; turns Two hands on, layered, if they were off. | 126 | only for a one-hand sound; what the hands share - the tuning, the keyboard, the rack's order, the screen, the LFOs and the Envelope - is left as it is; one step of undo (web/docs/lead-over-bed.md) |
| presetIntoUpper | Load into Upper | Loads the chosen sound into the upper hand as its own, the lower kept as it is; turns Two hands on, layered, if they were off. | 126 | only for a one-hand sound; what the hands share - the tuning, the keyboard, the rack's order, the screen, the LFOs and the Envelope - is left as it is; one step of undo (web/docs/lead-over-bed.md) |
| presetSaveOpen | Save this sound… | Opens a field to name the sound as it is now and keep it under Saved, in this browser, with its figure as the thumbnail. | 120 | - |
| presetName | Save this sound as | The name to keep the sound under; Enter saves. A name already saved is replaced without asking. | 95 | - |
| presetSave | Save | Keeps the sound under Saved in this browser, with what is sounding now as its figure. The setup code takes it elsewhere. | 120 | - |
| presetDelete | Delete saved | Deletes the saved sound chosen, or the saved one loaded, from this browser, without asking. The bank’s own cannot be deleted. | 125 | - |
| presetCode | Setup code | The whole setup as text: copy it to send a sound to someone, or paste one in and press Paste to load it. | 104 | yes — what a code holds and does not (the source, the fade, Settings), and that the site and the plugin read each other’s |
| presetCopy | Copy | Copies the setup code of the sound as it is now, for a message, another browser or the plugin. | 94 | - |
| presetPaste | Paste | Loads the code pasted into the field, or else the one on the clipboard if the browser hands it over. | 100 | - |

### Without Paint, on the stable site

Paint is held back from the stable site for the first release (22 Nov; `RELEASE` at the top
of the page's script). A control whose line names Paint has a second line here, keyed
`stable:` and its id, which the stable site shows in its place; the testing site, a file
and the plugin show the line above. Not controls of their own, so not counted with them.

| id | name | line | chars | paragraph |
|---|---|---|---|---|
| stable:midiWheelTo | Mod wheel | The wheel moves a vibrato, the Picture amount, Scan's depth or nothing. | 71 | - |
| stable:midiPressureTo | Pressure | Leaning on a held key moves a vibrato, the Picture amount, Scan's depth or nothing. | 83 | - |
| stable:scanMemory | Persistence | How long a stroke takes to fade to half. Longer, and the tone and the picture’s reads remember more. | 100 | - |
