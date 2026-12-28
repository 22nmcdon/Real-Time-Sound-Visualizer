# The web scope

`scope.html` is the whole application: one file, no dependencies. Open it in a
browser and it runs. One part of it is generated rather than written: the C++
core, compiled to WebAssembly by `../core/wasm/build.py` and carried as base64
between two marker comments, which the page plays - the instrument whole in an
audio worklet, the page its face, and on the main thread the setup codec the
face reads the instrument's state by. It is the only engine: the page's own,
in JavaScript, went in stage 5 (`../plugin/STAGE5-PLAN.md`). Nothing else is built. It is also published as an artifact, but
this copy is the source of truth — the published page is a deployment of it.

The plugin in `../plugin/` is the same instrument with this page as its face,
over the C++ core. A native desktop build in Python and Qt was retired in P0 of
`docs/making-it-one-instrument.md`; it is in the history.

## Designs written down, and how much of each is built

| note | what it covers |
|---|---|
| `docs/playing-it-and-hearing-it.md` | the staged plan, with the decisions taken. Stages A (MIDI in, and poly since), B and C are built; D is built (the generator as a lane, heard, and a rack you build a lane at a time), E is built (the photocell, the picture's own sources, and the loop through the sound), and so is F (a keyboard split or layer: two sets of voices from one core) |
| `docs/laying-it-out.md` | the layout revamp, R1–R5: a fixed home for every section, the Bench as task tabs, a Sources tab, search. Built, and since replaced in part: the task tabs and the Sources tab went in P8 and F2 to F4 of `docs/making-it-one-instrument.md`, and the Bench is three tabs along the loop (`docs/decisions/face.md`) |
| `docs/shaping-the-sound.md` | the next sound plan, Stages G–L: more shapes, inside the voice, the X–Y plane as effects, sound driving the drawings, the picture playing music, breadth. G0 (the saw), G1's drawbars and morph, S5 (the page's key), S6 (the clock), K1's crossings, K2 (the quantiser), J2's pitched harmonograph, S8's *Play the figure*, Stage I (the plane's nine operations with S2, and I1's delay and chorus, on the generator and, through S1's effects worklet, on a live input or a file), and Stage H (the voice's second oscillator, sync, sub and unison; drive, fold and crush; a filter in every note) are built, and so are the rest of G (pulse, noises, wavetable, a drawn and a grabbed cycle), J and K, the breadth of L, S10's voice budget and S6's start and stop. The plan is built |
| `docs/making-it-one-instrument.md` | the plan that comes before any new feature, measured by whether the instrument gets reached for: what it is (*the sound is made from what the screen remembers* - the phosphor read back at audio rate as Scan, at control rate as the picture stage, at tempo as the score), why the picture barely moves the sound today (measured), two plugins from one codebase with the synth first (it adds only what needs an ink the loop can reach) and the effect after, what goes and the rule for the host's parameters, and stages P0-P9 with the Scan experiment run from the start. P0 to P8 built (16 Dec); P9, the effect, not begun |
| `docs/the-picture-amount.md` | a study of the picture stage, measured on the core: why its swell is inconsistent (a sound moved by its own picture through a range that closes in two seconds oscillates by itself, and notes land on its swells), what else it does (loud, noise-driven, a switch-like knob, every Settled preset made Breathing), and four options; recommended: read the other hand's picture against a slow, wide range, which keeps the swell and passes the owner's consistency test. Decided with the owner on 11 Nov and built on 12 Nov as *How the picture responds* (Responds to, Rise and Fall, Swell), each hand's own, on fixed scales a held chord cannot swell on by itself; its last section has what was built and measured |
| `docs/split-by-notes.md` | a split by the notes held as well as at a key: the lowest or highest few notes one hand, each note's hand dealt by its rank as it starts and kept; rank over fill, the pedal, a repeated key, the count of one to six (the owner's), and the additive fields that need no decode pass. Built 16 Nov |
| `docs/midi-and-the-audio-path.md` | the design note underneath it: MIDI in, a real audio path for the generator, the picture's transforms shaping the sound, two visualisers at once |
| `docs/scan-experiment/` | P2 of the plan: the phosphor recorded from six presets, scanned along four paths at three softnesses, rendered and measured, with the scripts that do it. Softness makes the tables warm; a centred path plays a symmetric figure out of tune, an off-centre one mostly not. Run; the go or no-go waits on listening |
| `docs/z-axis-lane.md` | brightness as a third axis: written for the retired desktop build, kept as an idea for the plugin |
| `../DESIGN.md` | how the instrument looks, sorted into the brand it shares with the jazz and guitar apps and the decisions that are the oscilloscope's own, with where the page departs from the brand today. `tests/designtest.py` holds its colour tables to the page |

Band-limiting is built: the core's oscillator takes a `step` - how much of a
cycle one sample covers - and corrects the square, the saw and the pulse with
polyBLEP and the triangle with polyBLAMP (`../core/include/scope/wave.h`;
`REFERENCES.md`). It was first done in the page's own `waveAt` while the
generator was still silent, because that is when it could be checked: the
spectrum of a picture is measurable whether or not anyone can hear it. Since
stage 5 the floors are held on the core's samples by
`../core/tests/pieces/alias.py`; `tests/aliastest.py` keeps only the harmonics
pane, read over the instrument the site plays.

## Running the checks

```
python3 tests/run.py            # everything
python3 tests/run.py lag cap    # just those two
```

Needs Playwright with a Chromium, and node for `beam.test.mjs`. Set
`CHROME` if the default path is wrong. The audio the tests need is generated by
`tests/fixtures.py` on first run rather than committed.

The table is `tests/run.py`'s own list (`SUITES`), written here by
`python3 tools/write_suite_table.py`; run.py's `suites` fails when the two
differ, so a suite added to run.py needs that run before it lands. `runs` is
whether the suite runs alone (`serial`, with why) or three at a time
(`parallel`).

<!-- suites: written by web/tools/write_suite_table.py from tests/run.py's SUITES; do not edit by hand -->
| suite | file | runs | what it holds |
|---|---|---|---|
| `beam` | `beam.test.mjs` | parallel | the beam-intensity mapping, no browser |
| `runner` | `run.py` | parallel | this runner's own nulls: a suite that hangs stopped at its limit and failed, held or streamed, its browsers with it; a suite that passes passing |
| `compare` | `compare.py` | parallel | the NaN-honest comparisons the suites share: NaN against a number, and two lengths, infinitely apart; the old idiom shown passing both |
| `comparelint` | `comparelint.py` | parallel | every comparison in the suites that a NaN or a short answer could pass - a builtin max() or min() over differences, a zip() of two answers without strict, JavaScript's `if (d > worst) worst = d` - converted to compare.py or saying on its line why it is right; no browser |
| `tapload` | `taploadtest.py` | serial - it loads the machine to measure the speakers' tap under load | the speakers' tap on the audio thread: a steady sine recorded whole under load, no step past its own and no gap; the old ScriptProcessor tap beside it inventing a click (the null) |
| `suites` | `write_suite_table.py` | parallel | web/README.md's table of suites is this list, written by web/tools/write_suite_table.py: every suite once, in this order, with its file, how it runs and its line; a suite left out and a row reworded as its nulls; no browser |
| `design` | `designtest.py` | parallel | DESIGN.md's colours against the page: every token sorted into brand or product, at its value; every var() defined, no loose rgba(), the house's radii; no browser |
| `lag` | `lagtest.py` | parallel | lag X-Y: geometry, the lock, exclusivity |
| `cap` | `captest.py` | parallel | what capture asks a source for |
| `live` | `livetest.py` | parallel | live input: shared stream, wiring, crossovers |
| `bench` | `benchtest.py` | parallel | the Bench, the one face: one node per control, on the face and through Enlarge |
| `mod` | `modtest.py` | serial - the octave sweep over real time; flaked under load | the modulation matrix, and the enum it replaces |
| `midi` | `miditest.py` | parallel | the keyboard: notes, the dyad, controllers |
| `alias` | `aliastest.py` | parallel | band-limiting: what folds back, and what does not |
| `rotate` | `rotatetest.py` | parallel | rotation as a signal transform, and the measurement tap |
| `ac` | `actest.py` | parallel | AC coupling: one blocker, the picture and the speakers |
| `trig` | `trigtest.py` | parallel | the trigger level as a fraction of full scale |
| `scale` | `scaletest.py` | parallel | full scale as decibels, and the nine detents |
| `rate` | `ratetest.py` | parallel | the sample-rate audit: 22k to 96k |
| `wasm` | `wasmtest.py` | parallel | the compiled core as the site carries it: the page's copy current, and a browser that cannot run it told so |
| `env` | `envtest.py` | serial - the gate held for measured milliseconds | the gate and the envelope on the site: a key on a keyboard reaching the instrument, the Envelope it reads back, the empty screen saying why (the renders are core/tests/pieces/env.py) |
| `patch` | `patchtest.py` | parallel | patching by pointer, keyboard and touch; and nothing on Play moving, to half a pixel, when a mode, two hands, a figure's choice, a subtab or the Envelope's editor is chosen, at six windows |
| `header` | `headertest.py` | serial - undo records a change once it has held still for 400 ms, which load can stretch | the header: the arrows in the browser's order and wrapping, the heading, Browse and Save, undo as one step a gesture and only after a hand, redo dropped by a new change, A and B and the views gone and one history, Ctrl+Z in a text field left to it |
| `eq` | `eqtest.py` | parallel | the EQ: second in the rack under every order, its switch a field (eqOn) that keeps the curve and starts flat, a version-11 code's rule, its octave laws against the engine's fields, a code there and back, each hand's own, the tab's line |
| `speakers` | `speakerstest.py` | parallel | Speakers get: Shaped and the lag's Heard hidden on the generator, where they measure nought, and shown with a live input; kept, not taken away; Lag X-Y still offered (the null) |
| `eqeditor` | `eqeditortest.py` | serial - the live spectrum's cost a frame in milliseconds, and undo's step after 400 ms held still | the EQ drawn (17 Nov): each point on the drawn curve within half a pixel, the curve the core's to 0.01 dB, a point dragged by a hand writing its knobs as one undo step, a hand on it while off switching it on, the keyboard, a point's menu and its Esc, double-click, the line's curve off, on and with both hands, the live spectrum only while open and its cost; each with its null |
| `rack` | `racktest.py` | parallel | the rack: the modules in the sound's order, a switch that moves the sound and puts back what it had, the Plane's shaping and B's turn, lines that follow a restore, one open at a time, off folds to its line, showControl into a module, the Reverb slot, Delay not Echo |
| `rackmade` | `rackmadetest.py` | parallel | the rack's modules made from their types (the free rack's R2): every id on one element, each module its template's with its instance's ids, no template holding an id, fxControl the first made, the morph's sliders from the rack whatever the order, and nothing naming a control that is not there; each with its null |
| `lfo` | `lfotest.py` | serial - a point pressed twice is two presses inside 320 ms, which load can stretch | the drawn LFOs (19 Nov): the page's maths the core's; the editor in one column at the six windows, the drawing by room, three routings and Add in sight; a drag adopting the twin as one undo step, the Grid and Shift, adding and removing by two presses, a bend, the arrows and Delete; a point's menu by right-click and Shift+F10, its law, a new level each pass, its reach, Esc; the seven shapes; the card's path and the dot; Phase, Tempo and Starts again stored only away from their defaults; LFO 1's Rate the last host parameter; nothing moves across the shapes, Hz and Tempo, the starts, Silence, a point, a note and LFO 1 against 2 at six windows; each with its null |
| `ring` | `ringtest.py` | serial - the ring's dot is read moving over real time, and the long press is a timer | modulation on a knob (G5b): the selected source's ring and its direction, the others' ticks, the dot as the sum; Alt-drag and Shift+Alt, the ring's handle; the editor named for the knob, its bar's bands, a typed depth; the right-click menu with and without sources and on a menu, Reset, Type a value, Copy to the other hand, What is this?, Esc, a click away, the arrows, Shift+F10, a long press, the browser's menu prevented; the info line's right-click; the silence stored and restored |
| `knob` | `knobtest.py` | parallel | the knobs: which rows, the face at both ends and the middle and from nought, a value from code, drag, fine, two taps, the arrows, a finger does not scroll, the lit name, the lane ring |
| `lane` | `lanetest.py` | parallel | the modulation lane: does it draw the real law |
| `filter` | `filtertest.py` | serial - the capture's cost per frame in milliseconds | the picture-path filter on the site: the capture's cost, the speakers' chain, its taps and glides, the limiter (its law: core/tests/pieces/filter.py) |
| `tap` | `taptest.py` | parallel | the two taps, and the block they straddle |
| `comb` | `combtest.py` | parallel | the lag, heard, and where its comb is deepest |
| `contract` | `contracttest.py` | parallel | the lane contract, and a lane with no audio |
| `keys` | `keystest.py` | parallel | the keyboard on the screen, and the letters |
| `poly` | `polytest.py` | parallel | every held note sounding, and which are drawn |
| `layer` | `layertest.py` | parallel | a split or a layer: two sets of voices from one keyboard |
| `strip` | `striptest.py` | parallel | the Keyboard's band: the strip sets the hands the instrument plays, and M; the band one height and Two hands in its heading, at six windows |
| `shortcut` | `shortcuttest.py` | serial - undo records a turned knob once it has held still for 400 ms, which load can stretch | who has the keyboard: Ctrl+Z, S, the digits and / after a knob is turned; a key a widget has used (the right-click menu's arrows, the rack handle's, the envelope handle's Space, ? over a control) not a shortcut as well; with the on-screen keys open the note letters, Z, X and Space over a focused menu, which keeps its arrows |
| `mseg` | `msegtest.py` | serial - a drag is one undo step once it has held still for 400 ms, which load can stretch | the drawn envelopes (18 Nov) on Play's figures: the page's maths against the core's, the subtabs' summaries, the figures' fit and the Envelope's editor at six windows, the knobs in their views, showControl, Wave across every shape, a point writing its knob by the square-root scale in one undo step, a point added that changes nothing, the menu's sustain, one-shot and loop, the bends and Delay and Hold, the knobs' laws, the hands, the Envelope following until edited, and a drawn shape reaching the instrument |
| `paste` | `pastetest.py` | parallel | a pasted setup code that is not one: a number, true, an empty array or not base64 changes nothing and says it could not be read, with no error thrown; a code from a newer page is refused and says so; a good code still loads |
| `focus` | `focustest.py` | parallel | focus you can see and Tab that stays: a knob's and a right-click menu item's focus ringed in the accent, read as pixels; every overlay a named dialog or menu, modal, with Tab and Shift+Tab kept inside past its last stop, and a null without the trap; <html lang>; the help's opening lines with their keys inline |
| `device` | `devicetest.py` | parallel | the microphone menu from a device list with markup and quotes in a name: the name its text and the id its value to the character, no element made and nothing run, a plain name as the null |
| `frame` | `frametest.py` | parallel | what a frame may not do again when nothing has changed: the Picture's readings written only when their words differ, no page-wide :has() in the stylesheet and the elements restyled a frame counted with a note held, the classes knobs are laid out by held to the truth in every tab, editor, rack and preset at two windows, and the cycles' tables made once and right; each with its null |
| `workletcost` | `workletcosttest.py` | serial - allocations and calls counted a second | what playing costs: the instrument's worklet module run in Node with a chord held, under its lines for heap bytes, typed arrays' bytes and views a second (a page that never hands lanes back the null); the node made with this page's compiled module and playing from it; the speakers' chain scheduling nothing over a still second and scheduling as a control moves |
| `follow` | `followtest.py` | serial - undo records a change once it has held still for 400 ms | the page's own tools reaching the instrument: Follow's timebase and Autoset's timebase, scales and level sent as a hand's and taken by a second instrument; Autoset one undo step and Follow none; in a four-lane split only the scales and offsets the instrument takes offered |
| `dead` | `deadtest.py` | parallel | every top-level function in the page named somewhere besides its definition (the page, a suite, the plugin, the core's tools), with a planted orphan as the null; no browser |
| `into` | `intotest.py` | serial - undo records a press once it has held still for 400 ms, which load can stretch | Load into Lower and Upper and each hand's eye (7 Dec, web/docs/lead-over-bed.md): the hand given the sound whole field by field, the other hand and what they share left, bPlane on so the rack's upper fields are read, Into Lower pinning the upper, a sound's routings on its hand and the line that says the LFOs are shared, offered for a one-hand sound only, one undo step by real keys; the eye only with two hands, read off the values, a press taking that hand's Scan and Picture amount to nought and back or to Scan 40, the instrument told as a hand tells it, nothing on the face moving; each with its null |
| `hands` | `handstest.py` | parallel | the hands (G6): the header's Editing, a link on each section, linked editing both hands and unlinked one, unlinking copying, codes from before loading each hand its own, the Picture's Amount and Strike per hand, routings that follow the link, the tab cards' differences |
| `output` | `outputtest.py` | serial - undo's step is judged after a change holds still for 400 ms, which load can stretch | Level in the Generator and the master Output (G7): where each is, Level on the Generator's link, the Output's law and reading, no setup's (a preset, a code, undo with real keys, the morph), this browser's storage and the page with it refused, the picture the same to the bit and the heard pair a quarter on the compiled instrument and the page's generator, the meter, the site's instrument told; each with its null |
| `width` | `widthtest.py` | serial - undo's step is judged after a change holds still for 400 ms, and the Key's release is heard at the speakers in real time | The master Width (12 Nov): where it is, its law and reading, no setup's (a preset, a code, New, undo with real keys, the morph), this browser's storage and the page with it refused, mono to the bit at nought and glided there, half the side at fifty, the drawn pair to the bit at a hundred, the picture the same to the bit, on the compiled instrument and the page's generator, the site's instrument told; and the Key held through a note's release on the page and at the speakers; each with its null |
| `face` | `facetest.py` | parallel | the face reads the instrument (5b): the Picture section's reads, the photocell's card and reticle, the readout's verdict and the screen's turn are what the instrument posts, and the page steps no picture of its own, each against a value only the page's brain would hold |
| `harmony` | `harmonytest.py` | parallel | harmony as geometry: a chord built a note at a time draws the struck chord's figure, and the readout names the outline and how fast it turns |
| `layerpicture` | `layerpicturetest.py` | serial - per-layer motion over real frames; flaked under load (P7b core) | each layer's picture, and whose sound it moves: own, the other's or both, averaged, a crossed pair held |
| `layout` | `layouttest.py` | parallel | the modulation cards and their editor, reaching any control, and search |
| `pedal` | `pedaltest.py` | parallel | the sustain pedal: holding notes, and a source |
| `drawbar` | `drawbartest.py` | parallel | the saw on the menu, and the drawbars: footages, Nyquist, the level law, layers |
| `morph` | `morphtest.py` | parallel | the morph on the face: its row and reading, a routing on it, the hands, setups (its sound: core/tests/pieces/morph.py) |
| `key` | `keytest.py` | parallel | the page's key and the quantiser: only the key's notes, no chatter, the rate limit, chords |
| `clock` | `clocktest.py` | serial - the tempo and the bar against the wall clock | the clock: locked oscillators, tap tempo, MIDI clock, Start and Continue; the bar, Stop and Start, the score on it, a MIDI clock counted in ticks |
| `pitch` | `pitchtest.py` | serial - the tuner's cost in milliseconds | the pitch estimator: rich registrations, the range, two periods or nothing, noise, the readout and Autoset |
| `schema` | `schematest.py` | parallel | the setup's table of fields: snapshot and the table key for key, every menu and range its control's, every default its own rule's, the readers and restore through them, each with its null |
| `plane` | `planetest.py` | parallel | the plane on the face: its panel, units, codes and the version-4 pass (its arithmetic, aliasing, cost and sound: core/tests/pieces/plane.py) |
| `layerplane` | `layerplanetest.py` | parallel | layer B's own plane and turn: its picture and its share of the sound, the panel, the screen's rotation, setup codes, the instrument |
| `drive` | `drivetest.py` | serial - under half of real time | shaping inside the voice: the drive's curve, the fold's Bessel harmonics, each voice on its own, before the envelope, crush, layers, the cost |
| `vcf` | `vcftest.py` | parallel | the voice filter: Web Audio's biquad to 0.01 dB, swept at audio rate, key tracking, its envelope per note; its sweep drawn and said at the last note's velocity, and where half of it is gone held to the core's envelope (23 Nov) |
| `diag` | `diagtest.py` | serial - it reads the worklet's block times over real seconds | the diagnostic report (24 Nov): every line read back, the worklet's block times its own and still counting, the deadline the block's at the context's rate, the setup code the sound, nothing sent, the budget line under a heavy chord; refused without its setup line and before a block is timed (the nulls) |
| `unisoncut` | `unisoncuttest.py` | parallel | the governor's word on the unison (24 Nov): under the owner's setup and a chord of three a hand, the box over Unison's name says the instrument's own count, two and three of seven, its title and the info line in full; nothing in the row moves; let go it goes; a light sound shows nothing (the null) |
| `space` | `spacetest.py` | parallel | Space (30 Nov): after the Plane and before the EQ; its switch a view over its four values with Width 130 to start; its line's comb and mono-safety words and its drawing; Spin in and the whole rotation sent; nothing moves when chosen; a code, each hand's own, its Turn a destination, and the Plane's older moves shown for the owner's code |
| `delaymodes` | `delaymodestest.py` | parallel | The Delay's fade and shift and the Chorus's Drift (1 Dec): Chorus · Drift and Even · Phosphor drive their menus, the setup and the instrument, a step of undo each; each mode's controls shown for it alone; nothing on the Chorus's line moves when Drift is chosen; the lines say Phosphor, the shift and not mono-safe from 75%; a code, an old code, each hand's own and the morph |
| `planemode` | `planemodetest.py` | parallel | the Plane's Chord · Each note and Soft (30 Nov): the switch drives its menu, the setup and the instrument; a code, undo and each hand's own; nothing moves when chosen; faint in Dyad and Mono; the governor's step down said on the line from a real chord, with Chord as the null; Soft walked by the morph and the mode kept |
| `scanstring` | `scanstringtest.py` | parallel | Scan String on the face (4 Dec): String and Pace as knobs in What Scan reads, faint while they do nothing, their readings by the core's law, sent, stored with an older code's defaults, each hand's own, walked by the morph |
| `mute` | `mutetest.py` | serial - a muted hand is listened for at the speakers over real time | a hand muted (23 Nov): only with two hands, sent to the instrument, nothing stored or in undo, seen on the name and the keys, silent at the speakers with its null, Alt for a hand alone, a preset, a code and one hand unmuting; Retrigger shown in Dyad and Mono, the setup's and told; the upper hand's own response saying when it acts |
| `voicefx` | `voicefxtest.py` | parallel | inside the voice: FM against Bessel, ring, sync band-limited and corrected once, the sub, unison, layers, setup codes |
| `reach` | `reachtest.py` | parallel | every info line holds to what web/tools/reach_audit.py measured: a control that reaches the sound through the picture says so; no browser |
| `words` | `wordstest.py` | serial - the line waits a third of a second of real time, and a sweep has to beat it | the info line: the words are the doc's, every control has its line, a sweep leaves it and a rest changes it, touching takes it at once, More and ? open the card, the switch, the compact face's Picture section; and no word the page shows names a retired tab, view or drawer |
| `paintcost` | `paintcosttest.py` | serial - the compiled core's milliseconds a block, trace against painting, and the face's a frame | painting's cost on the site: the core in WebAssembly painting a chord of eight against the trace, under half a millisecond more a block, its null the trace twice and a doubled trace the null's own, each in quarter-second slices taken in turn; and the face's time a frame painting the look |
| `webkit` | `webkittest.py` | parallel | the page in WebKit (WebKitGTK, Safari's engine; Playwright's WebKit cannot be fetched here): no error or warning, the sound starting on a real click in the AudioWorklet's core and not before, a dyad reaching the lanes and the trace, no tab or panel scrolling at 1400x900 and 1100x680 on the root, and Paint painting on testing; each with its null |
| `readout` | `readouttest.py` | parallel | the line under the screen (22 Nov): in Enlarge and on the face at the six windows and 960x600, the screen's box the same to the pixel with the line short, the longest the page makes and longer, the line keeping its height, the cut words whole in the titles; its null the old wrapping row, which moves the enlarged screen |
| `zoom` | `zoomtest.py` | parallel | the zoom on the screen's toolbar and only the look (22 Nov): after Clear at the six windows and 960x600 taking no room and moving nothing when turned, in Enlarge, out of Scope & measure, found by showControl and the search, the photocell's reticle placed through the magnification; each with its null (the core's side is pieces/zoom.py) |
| `release` | `releasetest.py` | parallel | the release switch (22 Nov): the stable site, served at the root, has no Paint - no button, nothing on the face or in the cheat sheet, the info line or the search says paint or brush - and a paint code lands on the trace there, the instrument told trace, while the setup kept still says paint; testing, the file and ?site=testing show Paint and paint the same code; each with its null |
| `paint` | `painttest.py` | parallel | painting on the page (step 2): Trace and Paint reaching the core, the painting's own Persistence on the one knob and the trace's untouched, both back out of a code, the page and the instrument reading the knob alike, the look the core's map, the plain drawing without the graphics card and the instrument playing on, Clear, Mono painting, Which hands hidden in Paint; each with its null |
| `enlarge` | `enlargetest.py` | serial - the Trail is read over real frames of fading | Enlarge: opened and closed by the button and Esc, Picture only hiding every overlay and the readouts, nothing sent to the instrument by it or by Which hands, the Trail fading the canvas and not the grid, the light kept as it opens, the panes beside it, the plugin's minimum, no undo step; and the header one row before a sound |
| `wash` | `washtest.py` | serial - waits on real seconds of fading at the frame rate | the screen fades to the paper at 0.0255 and 0.12, read off the canvas's pixels, and no axis name or time mark stays under the next one; Crossed hands stays the paper on an accelerated canvas |
| `overlay` | `overlaytest.py` | serial - a frame's cost in milliseconds, and the read-head over real seconds | the loop on the screen: off by default and never in a setup, the ring at the reader's circle and the circle at the figure, the read-head a stroboscope of the voice's phase, the newest table, the readout's verdict, over the trace and not into it, a split's and crossed hands' rings, Y-T and the spectrogram, a phone's width and a frame's cost |
| `phaser` | `phasertest.py` | serial - reads the site's instrument in real time | the phaser: four all-passes against their formula, a line opened into a loop and kept a line at no range, nought to the bit, the resonance held and bounded, nothing added and a silence ended, a routing, layer B's own, Memory on it, the panel, setup codes, the site's instrument |
| `wheel` | `wheeltest.py` | parallel | the mod wheel on the Picture amount: past nought and back with no step in the instrument's sound, against the stages switched straight; each step sent once, as the port's bytes, and a hand still sent |
| `bend` | `bendtest.py` | parallel | the Bend: off at nought to the bit, FM at one to one, the pinch where Bend at says, brighter, band-limited, chords, the dyad, layer B, sources, setup codes |
| `note` | `notetest.py` | parallel | a note's first 20 ms with no step where a route on its FM depth catches up, on the Bass under the tine piano's two hands and the sine with Velocity on FM, each against the step at the block's top as it was; and no lag past the block |
| `soundstart` | `soundstarttest.py` | parallel | the first press starts the sound with the browser's rule on: nothing before it, a finger's tap on the site's instrument, a click |
| `scan` | `scantest.py` | serial - held still versus moving, over real seconds; flaked under load (P7b core) | Scan: the reading's tables and band-limit, the off-centre path against P2's centred one, softness, the tick to the sample at three rates, the crossfade, nought to the bit, the note's pitch, the fifth kept, the hold, the bend, layer B, setup codes, the freeze, the first minute moving and held still |
| `drawgone` | `drawgonetest.py` | parallel | the constellation prototype removed (stage 5, step 4): a setup code made while it drew loads and comes back unchanged, its address opens on the one figure on both brains, and no Draw way, option or name of it remains |
| `strike` | `striketest.py` | serial - a strike's fade over real frames | notes strike the screen and each hand reads the other's picture: nought lays nothing, velocity times Strike, where Scan reads, each note its place, a hard note moves the timbre further, the phosphor's fade, the meters, a split's own layer, cross-scan and its holds, the loops that keep going |
| `hand` | `handtest.py` | parallel | bend the figure by hand: the grabbed moment is the point's, the figure follows the pointer, only near the figure, double-click off, the reticle and cursors keep their drags, a split's own layer, a finger does not scroll, the site's instrument draws it |
| `time` | `timetest.py` | parallel | delay and chorus: repeats to the sample, ping-pong, feedback held, the tempo, sidebands, every pair once |
| `livefx` | `livefxtest.py` | parallel | the site's microphone through the instrument's effects, mirrored, and what each source's effects act on (the arithmetic is core/tests/pieces/livefx.py's since stage 5's batch 5) |
| `hearing` | `hearingtest.py` | serial - reads the sound's continuity over live frames | the sound as sources: pitch, brightness, bands, width, flux, their continuity, and the loop |
| `onset` | `onsettest.py` | serial - onsets counted against performance.now, a gap of real milliseconds | Onset and the events it fires, against stand-in destinations since G2 took the drawings' Swing again and Kick: events only to what is struck, one attack one onset, the gap, firing once a count |
| `input` | `inputtest.py` | parallel | live audio into the generator on the site: the input opened, the instrument's figure riding on it, the code (off is off, FM, the ride and the clock are core/tests/pieces/input.py's) |
| `score` | `scoretest.py` | serial - the transport against performance.now | the picture as a score, and MIDI out: rows to notes, the playhead at the tempo, the voice heard and not drawn, channels, all-notes-off, the rate limit |
| `arp` | `arptest.py` | parallel | the arpeggiator: the orders, struck steps, the hands kept, the tempo, the dyad's intervals, letting go |
| `cycle` | `cycletest.py` | parallel | the drawn cycle: tables band-limited by numpy's FFT, scaled alike, no step at a hand-over, drawn with the mouse, played, in codes |
| `pulse` | `pulsetest.py` | parallel | the pulse: a pulse's harmonics at a quarter, a third and a tenth, the square at a half, no DC or clip, the width read, patched, per layer, synced, in codes |
| `menv` | `menvtest.py` | serial - a held note's envelope read at moments of real time | the Envelope's own: its controls moved into its editor and home, one of each id; the switch and knobs by hand into the generator; the source reading its own slow attack, not Play's quick one; what it is routed to following it; codes, and an old one following the amp envelope |
| `reverb` | `reverbtest.py` | parallel | the reverb: Spread nought identical to the bit on one asymmetric burst into both channels and different at full, Size's T60 by its law, Mix's tail exactly in proportion, Tone darkening the tail, Pre-delay to the sample, Mix nought the plain sound, the switch, the readings, destinations, the host knob, last in the rack whatever the order, codes and B's own |
| `delay` | `delaytest.py` | parallel | the delay's tone, low cut, width and wow: each pass of a burst round the loop losing the one-pole's gain, width nought on the diagonal and two twice one, wow's swing by its law, the knobs into the generator with their readings, codes and B's own |
| `ink` | `inktest.py` | parallel | the inks: A's and B's figures drawn in the inks chosen, read off the screen's pixels; the overlay's rings in their figure's; one frame in two inks laying the same light in the grid Scan reads; codes, a nonsense ink and an old code; the swatches by mouse and arrow keys |
| `inkfig` | `inkfigtest.py` | parallel | Ink's figures: the oscillator's and the shaper's drawings against the core itself (inkcore.cpp), a knob turned by the mouse redrawn as the channel at its new value, the subtabs and Wave - Figure by the mouse, the fit and nothing moving at six windows, Wave - Figure only a look and remembered by the browser, and nothing redrawn by itself (null: a clock put back), the drift only while held |
| `window` | `windowtest.py` | serial - a module switched on by a value is waited for through the rack's repaint, a few times a second | the window (F8): Size pressed and remembered, Auto at the plugin's sizes and either side of the thresholds, the compact face from the window in the page's pixels, a resize in place, the verdict under the screen on the Bench and back on Scope, the rack folding only when the tab would scroll, Browse in the header at every fittest window on the site and in the plugin, and the plugin's Settings without what the host owns |
| `fit` | `fittest.py` | parallel | no Bench tab scrolls: every tab on the tone and the band split, keyboard and Photocell on and off, every kind, and thirty learned controllers; each section dealt at the height it measured; the modulation row in place, cards or chips; and Play's figures at six windows, one hand and two |
| `modrow` | `modrowtest.py` | serial - the dots move over real time, and the photocell's graph is four real seconds | the modulation row (G5a): four cards across the window under the screen and the tabs, each drawing its source with a dot that moves; the Photocell routed from its card by a drag, switched on by it, turning the screen; each editor's drawing read off its canvas - the LFO's wave, the Envelope's curve following Play and its own and its dot along a note, the photocell's crop and its four seconds; Routings by source and by destination, a silence that stops a control and keeps its routing, the fade from its new home; chips under 900 tall; the Envelope's corner word whole on its card and chip at the five windows fittest.py measures |
| `host` | `hosttest.py` | serial - the readout's frame rate and fetch count | inside the plugin: the page finds JUCE's bridge, draws the plugin's frames at the plugin's rate, one fetch at a time, and reports how the picture gets through; without the bridge it is the website |
| `brain` | `braintest.py` | serial - gate phases read against performance.now | ?brain=core: the page as the face of the instrument compiled whole and playing in a worklet, as it is the plugin's - notes, hands, presets and a port's bytes reaching it, its clock at each tick's own time so a synced delay holds still, its MIDI out leaving by the page's port, the generator's panel kept, and nothing played before the first press |
| `setupmorph` | `setupmorphtest.py` | parallel | the morph between sliders: a geometric pitch, menus and the scope's view left alone and the tempo walked, the hand respected, a source on the fader, codes; and the macros gone, an old code's routes to them dropped |
| `fade` | `fadetest.py` | serial - routings fading in and out in real time; flaked under load | routings fading in and out on the sound, the picture and the picture's own sources, ghosts heard and never saved, and a sound loaded landing at once - every way one is loaded, every preset, and heard on the instrument |
| `picturepresets` | `picturepresettest.py` | parallel | the picture playing itself: every preset turns the photocell on and routes the picture, and presets that use several sources (each loop run is core/tests/pieces/picturepresets.py's) |
| `budget` | `budgettest.py` | serial - the readout is read after a chord played for real seconds | S10 on the site: the readout's words, and a dear chord played through the controls saying what the instrument's budget gave up and a cheap one nothing (the governor, its costs and every preset: core/tests/pieces/budget.py) |
| `wavetable` | `wavetabletest.py` | parallel | the wavetable: each slot the drawn cycle's read exactly, the mix between, the default bank's harmonics, the position patched and per layer, the pane and Grab on the slot chosen, codes, a generator built from the panel |
| `noise` | `noisetest.py` | parallel | the noises: white flat, pink -3 and brown -6 dB an octave, their levels, each channel its own, sample and hold held, pitched and band-limited, the chord's path and layer B |
| `grab` | `grabtest.py` | serial - capture paced by performance.now | grab a cycle: a known lane's cycle point for point with its note held, worse with the wrong note, measured without one, averaged on noise, the right lane, refusals, no scroll |
| `photo` | `phototest.py` | serial - a fade rate over real frames; flaked under load (P7a) | the photocell: the phosphor grid, the reticle, the loop |
| `shape` | `shapetest.py` | serial - the readout read after six and a half real seconds of the loop | what the picture says: its sources on the photocell and the readout (the measures and the survey are core/tests/pieces/shape.py's) |
| `loop` | `looptest.py` | serial - the speakers' limiter read over real milliseconds | the speakers' chain on the site: its limiter read and its clamp holding (the loop's bounds and stability runs are core/tests/pieces/loop.py's) |
| `response` | `responsetest.py` | parallel | how the picture responds (11 Nov): the owner's sequence through the compiled core offline - Change's fast run swelling as the study's option 3, its soft notes no more than from a fresh start; a held chord not swelling by itself with Swell off, split and unsplit, and breathing at the Persistence's period with it on; Level holding a run up, Both a base and a flare, Motion on a fixed scale; each with its null |
| `stage` | `stagetest.py` | serial - the first minute, timed from opening | the picture stage: a chord held on the site as it opens, moved by its picture within ten seconds |
| `preset` | `presettest.py` | parallel | the preset library and its browser: every preset what it says, the bank's two headings, menus, search, keys, saved, where it lands |
| `latch` | `latchtest.py` | serial - what is heard after the keys come up, over real seconds | the latch, gone (P8h): its switch, an old code losing it through the compiled codec, and the pedal holding a chord instead |
| `honesty` | `honestytest.py` | parallel | every preset does what its heading says, measured on the sound: Settled comes to rest, Breathing moves while held and stops when let go; none is still, and none does another heading's; at the reverb's fullest a Settled note moves no more than 0.10 late, and a chorus at full fails that bound (its null, rendered); none strains the limiter; a figure that only turns reads as still |
| `perform` | `performtest.py` | parallel | the presets for playing: what the sections are (played, both layers sounding, and the microphone through the effects are core/tests/pieces/perform.py's) |
| `uireview` | `uireviewtest.py` | parallel | the UI review's three builds (20 Nov): Scope & measure by subject - every id kept, its fourteen ranges knobs, one box that moves nothing across subtabs and values, above the strip at six windows, short labels, showControl's subtab, the drawings reading the values; the Picture strip the window's width, its reads as rows, nothing moving; Perform named, the arpeggiator's order drawn, the clock a sentence whose button stays put; each with its null |
| `regress` | `regress.py` | parallel | presets, displays, source switching |
| `sources` | `sources.py` | parallel | Tone, over a tone, and a denied mic |
<!-- /suites -->

**One brain, the instrument's.** The site plays through the instrument
(`plugin/PLAN.md`, stage 5m): the plugin's brain and sound, compiled, in a
worklet, with the page as its face, which reads everything it shows from what
the instrument serves and steps nothing of its own. Until stage 5's step 6
the page carried a brain and engine of its own in JavaScript, which the core
was held to sample for sample; step 6 deleted them, and the core is held to
what they answered, recorded (`core/tests/golden/`), by
`core/tests/core_tests.py`. A suite that reaches into the page by hand
(`state.something =`, `genSet`, a routing list assigned) reads an instrument
that never heard it: use the controls, or `hostRoutings()` and
`hostSendSetup()`. A suite that renders the generator in the page to measure
it renders the compiled core, through `tests/compiled_core.js` (an init
script: `page.add_init_script(path=COMPILED_CORE)`, then
`compiledGenerator(rate, GEN_SLOTS, lfos)`, with the interface the page's own
generator had).

## Two things worth knowing before changing it

**`getLatestWindow` zero-pads rather than refusing.** Ask a source for more
samples than it holds and you get silence at the front of the window, not an
error. Every buffer size in `capture()` is clamped against `source.capacity` for
that reason, and `captest.py` exists to keep it that way.

**The Bench moves things, it does not copy them.** `setView` puts the same
`.menu-group` elements in their homes - Settings' columns, the panels, `#benchBody`
and `#benchSide` - and `setEnlarged` moves the screen: `#traceSheet` goes between
`#benchScope` and Enlarge's `.panes`, with its toolbar and the dock, so there is
exactly one `#trace` canvas and every cursor handler, resize path and
persistence buffer travels with it. Anything that builds a second copy of a
control gives two elements one id, and `getElementById` returns the first —
which is how the dock's readout line came to display nothing for weeks.
`benchtest.py` asserts there are no duplicate ids on the face, enlarged, or
after a round trip. (Until G4 the round trip was the Scope view and back.)

`SIDE_GROUPS` names the groups that live in the side column instead of taking a
turn in the rail. The oscillators are there because a control you cannot see
while patching is one you set by opening a panel — which is the popover the
Bench exists to replace.

**Web Audio reads `Q` in decibels for lowpass and highpass, and linearly for
everything else.** Putting the linear Butterworth value 0.707 into the decibel
parameter is a decibel of peaking, not a maximally flat response — it shipped
that way in the band crossovers for weeks. `biquadCoefficients` encodes the
distinction and `filtertest.py` checks every type against
`getFrequencyResponse`.

**A `DynamicsCompressorNode` is not a brickwall.** It has no lookahead, so a
transient is past before the gain reduction arrives — one set to −3 dB and 20:1
still passed a resonant peak at 1.10. The monitor chain ends with a shaper
whose curve cannot exceed its own table, and that shaper runs at
`oversample: "none"` on purpose: at `2x` the resampling filter rings past the
curve, which is the one thing a clamp must not do.

**A patched control draws its destination's law, not a fraction of its
slider.** The lane ends where the modulation actually reaches: full depth on
`gen.freq` is an octave, so 220 Hz puts it at 440 and not at the end of a
30–4000 Hz track. Each generator destination writes that law out as `reach`; a
visual one declares a `span` in its own units and `destReach` derives it,
because a visual destination's slider covers exactly `min..max`.

Only the forward law is ever written. Dragging a lane asks the opposite
question — what depth puts the reach *here* — and `amountForReach` answers it by
bisecting `destReach`, which is monotonic in the depth. A hand-written inverse
would be a second formula obliged to agree with the first forever, and
`lanetest.py` round-trips all six to 6e-8 precisely so that stays one formula.

**A control's appearance must not depend on how many sources are on it.**
Three designs have now been tried here and the first two failed on this. A
split thumb whose lower half was the depth could state one attachment and not
two: with two it had to show a *sum*, a sum cannot be dragged, and the control
fell back to a stack of rows that grew the panel by a line per attachment. The
lane that replaced it could state any number, and was horrible to aim.
`patchtest.py` measures the row's height and the control's box with nought,
one, two and three sources on it and requires all four to be identical.

**The way in is a button, not a gesture.** Both earlier designs made a *drag*
the only way to patch anything, onto a target a few pixels tall that did not
exist until a source had been picked up first. Every destination now carries a
`.mod-open` button — a hollow ring when empty, the inks of what is on it
otherwise — and pressing it opens `openModEditor`: a row per source with an
ordinary `input[type=range]` for the depth. A real input means the keyboard,
the screen reader and the touch target come for free rather than being built
three times.

**The lane reads and does not write.** It draws one source — `focusSource` if
it is on the control, else the first that is — because a sum cannot be shown as
a range honestly. `focusSource` is view state only: there is no mode to enter
or to remember to leave.

**The lane is drawn in the control's existing container.** `ensureLane` marks
the input's parent `.mod-lane-host` and positions absolutely-placed spans
against `input.offsetLeft/offsetTop`. It does not wrap the input: a wrapper
would become the flex item in its place, and every width on the page was
measured against the input being that item. The pips live in that same strip,
right-aligned — in the label they wrapped a fixed 96px column and grew the row
by a line the first time anything was patched.

**The bench body uses real columns, not CSS ones.** `columns: 2` re-balances
the whole flow whenever any section's height changes, and a section's height
changes whenever a fold opens or a generator mode swaps its rows in. The first
drag of that build proved it: the control under the pointer jumped 350px into
the next column mid-drag. `layoutBenchBody` deals the groups into `.bench-col`
elements once per view, so a height change reflows one column and moves nothing.

The exception is when a height change makes the body **overflow**, which is the
one thing this view must not do: a `ResizeObserver` then re-deals, once,
debounced, guarded by a `dealing` flag so it cannot watch its own work and loop.
Wireframe mode is what forced it — it brings six rows with it and took the
Generator column 106px past the window.

**Neither panel may scroll, and that is a test.** `patchtest.py` sweeps the four
generator modes plus filter-and-lag and requires `scrollHeight <= clientHeight`
for the body and the side column in each. What bought the room was moving the
prose behind each section's `⋯`: measured, the notes were 1010px of a 2148px
stack. `.bench-body .menu-note` and `.bench-body [data-more]` are hidden, and
`openGroupDetail` moves them into an overlay that is outside `.bench-body`, so
the rule stops applying the moment they are moved.

**`scope.html` carries its own viewport meta.** The artifact host wraps the file
in a `<head>` of its own, which is why the file went a long time without one and
nobody noticed. Served on its own — from Pages, or from disk — a page with no
viewport meta renders on a phone at 980 CSS pixels and scales down, so every
media query below the 760px breakpoint stops matching and the narrow layout is
never reached.

**A modulation destination needs a base as well as a depth.** `gen.tumble`
applied `3^depth` to nothing for two releases: the Spin rate slider moved, wrote
nowhere, and the lane drew a reach the generator was never going to honour. A
control that is a destination but not also a base is the shape of that bug, and
`modtest.py` now sweeps every generator mode moving every modulatable slider and
requires each one to change some state.

**An offset nothing reads is not a feature.** `trig.position` wrote
`state.positionMod` while `capture()` went on using `state.position` raw, so the
destination moved a number and not the picture — shipped, because the test
asserted the offset was *set* rather than that the window moved. It asserts
`frame.pre` now. Both of these came in through the same door: a patch script
that does several replacements and writes at the end loses all of them when one
anchor fails to match, and the failure looks like success because the earlier
replacements printed "ok".

**Test-only code does not live in the app.** `biquadMagnitude` and `cutoffStep`
sat in `scope.html` because `filtertest.py` called them, which told a reader the
page computed frequency responses somewhere. They are injected by the test now,
and `cutoffStep` finds its answer by bisecting the app's own `cutoffHz` rather
than restating the formula, so it cannot drift from it.

**The tone source is a ring buffer filled from the frame loop.** A `capture()`
taken in the same tick as a preset is applied reads the *previous* signal. Any
test that changes the source has to let it turn over first; two separate
measurements in this project have been wrong for exactly that reason.

**Patching happens on `pointerdown`, not `click`.** A control row's control is
usually a slider, and a browser treats a touch on a range input as a drag of
it — the touch is consumed and no click is ever synthesized, so a click
listener never ran on a phone at all. The handler catches the press in the
capture phase and stops it before the slider sees it.

**`data-more` on a title would hide the title.** The attribute means
"secondary content": the body hides it and `groupExtras` collects it into the
overlay. Using the same name as the "already decorated" flag on a section title
hid every decorated title and would have dragged each one into its own
overlay. The flag is `data-dots`.

**`hidden`, `data-off` and `.folded` are three different questions.**
`data-off` means the group does not apply to the loaded source at all (the
generator, with a microphone plugged in). `.folded` is the bench's own, set on
the three set-once sections and toggled by their titles; the rule that acts on
it is scoped to `.bench-body`, so it is inert in the popover and is therefore
*not* stripped on the way there — stripping it is what made every fold spring
open after a trip to Scope and back. `hidden` is now used by neither, since the
bench shows every section at once.

**A destination that does not apply greys out; it is never removed.** The
modulation group used to be switched off whole on anything but the test tone,
which was right while every destination was a generator parameter. It is wrong
now — an LFO on the filter cutoff is the same patch on a microphone — so what
withdraws is the generator half of `destOptions`, per entry, against
`shownKind` rather than `state.source.kind` so it agrees with the rows beside
it while a source is still being opened.

**One microphone can arrive under two names.** A browser hands out device ids
only after permission is granted, so the first open is anonymous (`""`) and
every one after it names the device — the same microphone in two cache entries,
which is two streams and two prompts. `openLiveStream` files each entry under
both and releases all of its names at once.

**Clock drift between a live input and a file is a known limit, not a bug.**
The converter counts samples at its own rate and the page counts at its own, so
a play-along alignment walks over a long session. It is measurable (the
cross-lane correlation peak moves) and therefore correctable later by
re-measuring, but nothing does that today.

**A live band split reports itself as a microphone.** `makeLiveBandSource` returns
`kind: "mic"` with a `lanes` array, because it *is* a live input and the four
lanes are an implementation detail. Anything asking "has this several signals?"
must test `source.lanes`, not the kind — asking the kind is how a preset once
truncated a four-lane source to two and crashed the draw loop.

**The square's polyBLEP correction is added and the saw's subtracted.** The
step at the top of a square's cycle goes *up* where the saw's goes down, so the
two corrections have opposite signs and the one half a cycle later flips again.
With the signs the other way round the correction doubles the error instead of
cancelling it — measured, 4 dB *worse* than no correction at all, which is the
sort of wrong that looks like working code. `aliastest.py` has a control: the
same loop with `step` at nought, which is the function as it was.

**The triangle was the dirtiest waveform, not the cleanest.** It was nearly
left alone on the usual reasoning — a corner is a break in the slope rather
than the value, so its harmonics fall away as 1/n² and what folds back is
quieter. Measured at the top of the generator's range the naive triangle put
−38.6 dB into the audible band, which is *louder* than the corrected square's
−46.2. PolyBLAMP is ten lines and takes it to −65.2. The scaling, 4, is the
triangle's own slope, and it was picked by sweeping 2, 4, 6, 8 and 12 against
the spectrum rather than read off a paper: 4 wins at every frequency tried, by
up to 30 dB.

**Full scale is decibels, and the knob keeps its nine detents.** It was a
position in a table of nine, which made the trigger fraction built to track it
a promise about nine discrete jumps rather than about a gain. `fsDb` is the
stored value, `fsMod` is what the matrix adds, `fullScaleDb` sums and clamps
them to the range the knob covers, and `gainOf` reads that. The control still
offers the same nine positions writing the same nine numbers — a scope's
volts-per-division switch has always had detents, and they are what anyone
reading a graticule works in.

The conversion is exact by construction and checked in isolation before
anything else: the nine table values give the nine gains they always gave, to
zero difference, because it is the same expression fed the same number. That
check comes first in `scaletest.py` on purpose — everything downstream is
compared against that baseline, and a baseline that moved would make every
later comparison a comparison with a moving target.

**Full scale is a modulation destination, one per lane.** `view.scale1` …
`view.scaleN`, registered as lanes appear and dropped as they go, the way a
learned controller is registered when it first moves. Twelve decibels at full
depth. This is what the trigger work was for: with an oscillator on it the
threshold fires at 0.2506, 0.1256 and 0.5000 as the gain swings, and sits at
exactly 0.500 of the screen every time.

**Setup codes are version 3, and both migrations run in one ordered pass.**
1 → 2 converts the trigger level from an amplitude to a fraction, reading the
stored full scale *as a table position* because that is what it was; 2 → 3 then
turns that position into decibels. Run the other way round, the first step
reads a decibel value as an index and the level conversion silently does
nothing — which is what the mutation run shows, and why the two live in one
function with the order written down rather than in two passes kept in step.

**The trigger level is a fraction of full scale, not an amplitude.** A bench
scope taps its trigger after the vertical amplifier, so the front-panel level
really is a volts-per-division quantity: set the line halfway up the screen and
it stays halfway up when volts per division changes. This page compared an
absolute amplitude, so the line moved when full scale did. `state.level` is a
fraction now, `capture` converts it with `gainOf(trigSource)`, and the drawn
line is placed at the fraction directly — no gain, which is the same arithmetic
seen from the other end.

**Converted per capture, and that is the load-bearing part.** Full scale is
about to be something a source can modulate; a threshold cached from the last
time a human moved a control would then be one block stale against the gain it
is meant to track. `frame.levelAt` is what it came to for that block, and it is
the only number anything downstream should read. The hysteresis is converted
with it, because that band is two per cent of the screen rather than of a
converter.

**Autoset had to be resequenced, not just converted.** It chooses the level
*and* the full scales; the level is expressed in terms of those scales, so
setting it first states a fraction of a number that is about to change. It is
set last now. No test caught that until one was written for it — the other four
mutations in this area all failed loudly and this one passed silently.

**Setup codes are version 2, and version 1 is migrated on the way in.** The
stored level was an amplitude; the fraction is that amplitude times the gain of
the lane the trigger was watching — which is to say, where it sat on the
graticule. Only lanes one and two have a stored full scale, so a setup whose
trigger watched a rack lane keeps its number. Every built-in preset is
unaffected: exactly one sets a level and none sets a scale.

**What this does not do is scale the captured lanes.** Putting full scale
inside the block changes what `dBFS` means, what the clipping verdict is about
(clipping is a property of the input, not of where the graticule is) and what
`env.live` follows — the same measurement-honesty question rotation is held on.
The trigger needed the fraction, not the scaling, and the two separate cleanly:
when the measurements get their own tap, moving full scale in is a no-op for
the trigger, because the level is already a fraction. `trigtest.py` asserts the
lanes are untouched, so widening it without the tap fails there.

**A trigger level of 2 is no longer out of reach.** Tests used that to suppress
triggering; a fraction of two at −30 dBFS is 0.06 of an amplitude, which a
signal crosses easily. `rotatetest.py` still uses it safely at 0 dBFS, and
`trigtest.py` watches a lane the trigger is not reading instead.

**A window mean and a one-pole are not two implementations of AC coupling.**
They are two operations. Mean subtraction is non-causal and whole-block — it
needs every sample before it can say what to subtract, and what it removes
depends on how long the fetch is; a one-pole high pass is causal and
per-sample. No tolerance was ever going to close that, because a longer fetch
changes one and does nothing to the other. The design note planned to pair them
and state a tolerance, which could not have worked. Same shape as the
Q-in-decibels bug: two algorithms asked to agree instead of one algorithm used
twice. Both sides run the blocker now and agree *exactly* — worst difference 0,
not 0.0001 dB, because it is the same difference equation with the same
coefficients.

**A DC blocker is a biquad, which is why the priming came free.**
`y[n] = x[n] − x[n−1] + R·y[n−1]` is `b = [1, −1, 0]`, `a = [1, −R, 0]`, so
`filterInPlace` runs it — and its priming, which sets the history to the steady
state for a constant `x[0]`, is exactly right here because a blocker's gain at
DC is zero. A one-pole is *not* too simple to need that: run cold on every
captured window, a DC offset arrives as a step and the left edge of the screen
shows the filter settling rather than the signal, which persistence would then
smear behind it. Unprimed, the first sample sits a whole offset away from where
the filter ends up; primed, it starts there. The runway is the same one the
biquad gets — the whole fetch is filtered and only the tail is drawn.

**The corner is one number both sides read.** Identical algorithms are not
enough for exact agreement; identical *coefficients* are, and two corner
settings that matched today would part the first time one of them moved.
`state.acHz` is that number, selectable from 0.5 to 20 Hz (ten is where a bench
scope sits), and it is in the setup code. Worth knowing how nearly this was
missed: every agreement check built its own node from the coefficients, so a
`tuneMonitorAC` that quietly asked for its own ten hertz would have passed all
of them. The check that catches it renders the *chain's own* blocker at 3 Hz.

**What the change costs, measured.** At the default corner the reported peak
moves by −1.7% to +3.3% on ordinary signals and −6.3% on a 40 Hz sine, which is
near the corner and therefore genuinely attenuated; RMS moves by at most 1.2%.
At 1 Hz an asymmetric signal is where the two part company: a half-wave
rectified tone reads 36% higher at the peak and 19% higher in RMS, because a
pole that slow has not finished removing the offset inside the window. That is
what AC coupling at 1 Hz means rather than an error — but it is large enough
that the readout now names the corner while AC is on, the way it already says
"post-filter".

**Comparing a primed filter against a cold one looks exactly like a precision
bug.** The first agreement test failed by 0.19 at 0.5 Hz, 0.012 at 10 Hz and
3e-6 at 20 Hz — a tidy pattern that reads as float32 error accumulating in a
marginally stable filter. It was the priming: an `IIRFilterNode` always starts
from zero, `filterInPlace` starts from the steady state for `x[0]`, and that
difference decays with the pole's own time constant — 28,000 samples at half a
hertz. The probe starts at nought now, so both histories are the same one.

**Rotation exists twice now, from one set of numbers.** `turnOf` feeds the
picture's X–Y pass and four `GainNode`s between a splitter and a merger in the
monitor chain, so the stereo image turns when the figure does — on a line
input, a file or a rack. That is the filter's discipline applied to the second
transform that wants to live in two places, and `rotatetest.py` renders the
real chain and checks it against the arithmetic to 4e-8, which is float32's
rounding and not the matrix's.

It sits *after* the wet/dry crossfade, where at rest it is the identity exactly
(cosine one, sine nought) and therefore not there at all; it is zeroed when the
speakers are on the input side, because "input" has to mean the input; and it
is before the limiter and the clamp, which stay last. A turn can put 41% more
into one channel than either started with, so that ordering is load-bearing —
put the rotation after the clamp and the worst-case check fails by name.

**The test taps the merger, not the destination, and that is on purpose.** What
follows the rotation is Chrome's own limiter, and measuring the destination
would be measuring the limiter. Two things were found by doing that wrong
first, and both are now recorded as checks of their own: the chain runs **264
samples — 6 ms — behind its input**, which is the compressor's lookahead and is
now part of the latency the panel reports; and it applies a **makeup gain of
about 1.5 dB whatever the level**, so monitoring is slightly louder than the
signal being monitored.

**Measuring a delay against a periodic signal answers the period, not the
delay.** The first attempt correlated the chain's output against a 220 Hz sine
and got 264, 465 or 665 samples depending on where the search started — one
period apart each time, each of them a plausible-looking number. The delay is
measured with an impulse now.

**Mid/side is rotation at 45°, with the gain and the flip kept out in the
open.** `turnOf` is the one matrix, and the goniometer pane had already been
drawing M/S that way since it was written. Two constants survive the merge
rather than being folded in: `MID_SIDE_GAIN` is a half against the rotation's
1/√2 — fold it in and every preset using mid/side draws a figure 41% bigger —
and `MID_SIDE_FLIP` is there because the M/S matrix as everyone writes it is a
*reflection*, determinant −1. Side is L−R and the rotation gives R−L, so
adopting the rotation's sign silently would mirror every saved figure. There is
no "rotation and mid/side are mutually exclusive" rule in this page to retire,
by the way: the exclusivity that exists is with *lag*, because both rewrite
lane two.

**The X–Y figure is turned before each lane is placed.** Full scale and offset
say where a lane goes on the screen; rotation says what the pair is. Rotating a
pair that has already been nudged apart turns the nudge with it, so a figure
separated for legibility comes back as a diagonal. The cost, stated: with
different full scales on X and Y, a turned figure is now a circle stretched
after turning rather than an ellipse turned. No preset can see it — all 39 set
both lanes alike and turn by nothing, which `rotatetest.py` checks one by one
rather than assuming.

**Rotation reaches the X–Y figure and nothing else, and that is a decision.**
Not Y-T, not the trigger, not one number in the readout. A rotated lane in Y-T
is a blend of two signals with no picture to justify it, and the frequency,
dBFS and THD readings taken off it would still be labelled as though they
described the input — the same dishonesty the filter's `analyseAt` tap solved
once by marking readouts post-filter. Zoom was scoped out of the shared
transforms for a related reason (D6). Widening rotation into the capture block
means giving the per-lane measurements their own pre-rotation tap first;
`rotatetest.py` fails with exactly that list when someone tries it without.

**A microphone is never monitored; a declared line input may be.** The old
rule — nothing live reaches the destination — was written against an acoustic
path back into the input, and a keyboard on a line input has none. So an input
carries a *kind* the player asserts, and `makeMicSource.setMonitor` re-checks
it rather than trusting the toggle: the UI says what is wanted, the source says
what it did, and `applyMonitor` records the source's answer. That write-back is
the whole enforcement — a separate guard in `setLiveKind` was written first and
removed, because no test could tell it from its absence.

Neither the kind nor the monitor toggle is in a setup code or survives a
reload. They are a claim about the room, and the cost of being wrong about
someone else's room is a feedback loop in it.

**Dropping a monitor chain now disconnects it.** `dropMonitorChain` only
removed the chain from the set, which was enough while a chain lived and died
with its context. Monitoring can be switched off with the context still open,
and a forgotten chain still ends at the destination — nothing feeds it, so
nothing is heard, but the page's one guarantee about the destination is that
the clamp is the last node before it, and a path nobody is tracking is not a
guarantee.

**The drawn generators need no oversampling, and that was measured rather
than assumed.** A figure, a solid and a harmonograph are parametric paths whose
discontinuities are at no phase anything knows in advance, so polyBLEP cannot
reach them; the plan's choice was between rendering them at 4× and decimating,
or leaving them and stating the limit. Measured: every figure is at −75 dB or
quieter (the worst is a star traced 200 times a second), a tumbling wireframe
is around −47 dB, and the harmonograph puts nothing at all above a kilohertz.
The worst of them is no worse than the corrected square, which is the floor
this page has settled for — so nothing was built, and `aliastest.py` keeps the
statement true if someone adds a figure with a jump in it.

**The harmonograph's restart is a step, and it will click.** When the pendulums
have run down the envelope is set back to 1 and the phases to nought in one
sample — an amplitude jump of about half full scale. Silent, it is a figure
being redrawn; audible, it is a click every few seconds. Nothing to do about it
until the generator has an envelope, which is Stage B4, but it is a known thing
rather than a surprise waiting there.

**`waveAt` with no `step` is the function as it was, to the bit.** That is the
contract the LFOs rely on: an oscillator at 0.2 Hz has no aliasing to correct,
and a correction applied to it would be a dent in the shape it exists to draw.
`polyBlep` and `polyBlamp` both return nought for a step of nought, and the
test asserts a square LFO still steps between exactly ±0.9.

**The harmonics pane walks a grid of bins from the fundamental's bin.** At
2048 points and 44.1 kHz that grid is 21.5 Hz, and it searches two bins either
side of each multiple — so for a fundamental that does not land on a bin, the
seventh harmonic can sit outside the window and read about 3 dB low. 431 Hz is
twenty bins exactly, which is why `aliastest.py` uses it and not 440. The
pane's resolution, not the generator's.

**A note is not an estimate, and that is the point of the keyboard.** Every
pitch on this page is otherwise inferred: the automatic lag sits behind a
confidence gate and a second of slow approach precisely because
`estimatePeriod` jitters. When a MIDI note is held, `lagLockUpdate` returns a
quarter of its period and returns immediately — no gate, no lock-in — and the
estimator becomes the fallback. The same note drives the timebase and gives the
tuner something to read against, which for an organ is a real measurement:
tonewheel tuning is not equal temperament, so the key and the air disagree by a
number worth seeing.

**A dyad wider than an octave needed a second number, not a second tuning.**
`intervalRatio` has read the Just / Equal switch since the interval menu
landed, so a played interval is `intervalRatio(semis % 12, just)` times
`2^octaves` and nothing else. `tone.octaves` carries that count, the keyboard
is the only thing that writes it, and `beatRate` takes it as an argument
because a dyad an octave and a fifth wide is 3:1 against 2 and beats at a
different rate than 3:2 does. Inventing a separate ratio for the dyad would
have left the interval menu, the credit line and the beat readout all
describing a figure that was not on the screen.

**`midi` was very nearly a MIDI note number.** `noteFor` and `drawTuner` both
had a local `const midi = 69 + 12 * Math.log2(...)`, which after this work
shadows the object holding the keyboard. Legal, silent, and in `drawTuner`
exactly wrong — it reads `midi.truth` two lines later. Both are `heard` now.

**A main-thread source can reach the generator, and is held across the block.**
`compileRoutes` used to drop any routing whose source had no `index`, which
meant `env.live` — and now a drawbar — could point at the filter and not at the
frequency: the routing existed, the editor drew it, and nothing happened. Those
sources are read once per `fill` block and held, rather than stepped per
sample, because they are written on the main thread at frame rate and there is
nothing between two samples of them to interpolate. It is also what the worklet
will have to do when that loop moves off the main thread.

**Controllers are learned, and so is `midi.key`.** Registering 127 CCs would
bury the chip rail; registering one dead `Key` chip costs a row of a column
that has about twenty pixels to spare. Both appear when the keyboard is
connected and a controller has moved. A routing pointing at a source that is
not registered yet is *skipped, not dropped* — the rule a preset carrying
routings for another generator mode already depends on — so a setup code
restores a patch for a drawbar that has not been touched yet, and `midiForget`
can unregister one without losing what it was patched to.

**A setup carries the controllers' names, never the set of them.** `restore`
merges: it renames what the code mentions and leaves everything else learned.
Loading someone else's figure is no reason to forget the instrument in the
room. (Learning went in F4b, and the chip rail below with it in F4; the
principle stands for anything a setup names that belongs to the room.)

**The chip rail is the one list on the bench allowed to scroll.** Every other
section's height was decided here; the number of chips is however many
controllers you have moved. So the chips wrap rather than stacking — a chip is
two words wide and the column is 318, so a row holds two or three — and
`.chip-rail` bounds what is left and scrolls it. The row per learned
controller in the Keyboard section is marked `data-more` so the bench body
hides it and the section's `⋯` shows it — nine drawbars put the body 117px past
the window before that.

**Web MIDI is a reason for the Pages copy to exist.** It needs a secure
context, and in a cross-origin iframe it needs the embedder to grant `midi` in
its permissions policy. The published artifact does not, so `requestMIDIAccess`
rejects there exactly as a denied permission does — which is why the status
line says "not allowed on this page" rather than "denied", a word that sends
people looking for a browser setting. Safari has no Web MIDI at all and the
feature detect says so.

**The test tone was silent, and is now silent by default.** `makeToneSource`
had no `AudioContext` at all — a per-sample ring buffer feeding the screen and
nothing else — so everything built on the audio graph reached the microphone,
file and rack sources and could not reach the generator. *Hear the generator*
is what changed that: switched on, the loop moves into an `AudioWorkletNode`
and out through the ordinary monitor chain. Switched off, which is how the page
opens, it is exactly the ring buffer it was. The entries below are the things
that went wrong on the way.

**Rotation is a signal transform on a stereo pair and a display knob on
everything else.** `rotatesSignal` decides, and both halves of the instrument
read it: `capture` turns the lanes before the trigger sees them, and
`syncMonitor` turns the speakers, so a pair cannot have a figure at one angle
and an image at another. A rack of stems, a band split, a mono input and the
lag lane's delayed copy of one signal are none of them a stereo image, so
there rotation stays what it was — `drawXY` turns the figure and nothing else
moves. One consequence, written where it will surprise someone: a mono input
no longer pans when it is monitored on the shaped side. Turning the vector
(l, 0) is a real operation and it used to happen, but there was no figure
turning on the screen to have asked for it.

**The measurements have their own tap, and its default is the signal.** Peak,
RMS, Vpp, frequency, THD, the tuner and the correlation bar read
`frame.measured`, which is the block before rotation unless *Numbers read* is
set to *Turned*. The level meter and the *Clipping* verdict read
`frame.signal` whatever that switch says — the first because a modulation
source that moved when a display knob moved would come back through the matrix
and change the picture, the second because clipping is a claim about the
input. At rest all three are the same arrays, not three copies: turning
nothing costs nothing and reads bit-identically.

**The window the trigger picks is allowed to move; what is in it is not.**
The trigger reads the drawn lanes — that is what made its level a fraction of
the screen — so turning a pair can put the edge on a different sample, and the
measurements are then over a different slice of the same signal.

No hardware precedent is being claimed for that, and an earlier draft of this
paragraph claimed one. An analogue bench scope does not trigger in X–Y at all:
X–Y disables the time base, and the trigger circuit exists to align a sweep
there is no longer any of. So there is no instrument to point at that had
rotation ahead of a trigger and behaved this way. It is this page's own logic
followed through — the level is a fraction of the screen, and the screen
includes the rotation — and it is worth labelling as that rather than
borrowing authority it has not got.

What it costs is a guarantee that has two tiers, and they are worth keeping
apart. With **nothing turning**, which is the default configuration, all three
views are the same arrays and every number is bit-identical to what the code
produced before any of this existed — armed or free running, no exceptions.
With the knob **actually turned**, "the numbers do not move" is bit-exact only
when the trigger is free running, because then both captures fall back to the
same offset; that is how `rotatetest.py` makes the array comparison. Once the
trigger is armed, which is what most people are looking at, the honest
statement is the algebraic one the suite asserts instead: whatever window came
back, turning the measured pair by the angle in force reproduces the drawn
pair. Different slice of the same signal, not a different signal.

**Full scale is not in the block, and that row of the plan was withdrawn
rather than deferred.** Anything inside the tapped block is by definition
something `monitorAt: post` can send to the speakers, and full scale is a
display magnification — putting it in would make the monitoring level follow a
knob whose job is how big the trace is. What it actually needed was to be
continuous, modulatable and tracked by the trigger, and it got all three
without moving. This is the same reason zoom was scoped out (D6).

**A stopped scope says "held" before it has looked at a sample.** The first
version of the clipping checks in `rotatetest.py` set `state.running = false`
so two captures would read the same buffer, then called `writeReadout` and
asserted the verdict was not "Clipping". It never can be: the stopped branch
comes first. Every one of those assertions passed no matter what the code did,
and the mutation that should have broken them — reading the drawn lanes
instead of the input — broke nothing. They now run the scope, and there is a
control that drives the amplitude past full scale and requires the verdict to
say "clipping", because three checks that something does not happen are worth
nothing without one that says it can.

**A circle is the one figure a rotation leaves every statistic of alone.** The
harmonic-tone preset with phase at 90 draws one, and peak, RMS and correlation
all come back identical before and after a turn — so it cannot witness the tap
*moving* the numbers when it is pointed at the turned signal, only that it
does not move them when it is not. That check uses two copies of one signal
instead, where 45 degrees really is 41 per cent taller.

**Turning the figure twice was invisible to everything else.** Rotation moving
into `capture` means `drawXY` must not do it again, and the gate is
`frame.turned`. Removing that gate leaves the captured lanes right, the
speakers right and every number right, with the picture at twice the angle the
knob says — and until `rotatetest.py` gained a check comparing the drawn
polyline against the shape of `frame.channels`, nothing failed. A circle
cannot see that either, so the check uses the phase-0 line.

**Full scale is multiplied in at draw time, and that is what makes the Numbers
switch safe.** `gainOf` appears inside `capture` exactly once, dividing the
trigger threshold, and never multiplying a sample; every use that scales
samples is in the draw code — the trace, the reference, the trigger line and
the X–Y figure. So `frame.channels` is rotated but not magnified, and pointing
the measurements at it reports an amplitude rather than an amplitude times a
display knob. This is now pinned, because it is exactly the class of
dishonesty the tap exists to prevent and it would arrive silently.

**Comparing `channels`, `signal` and `measured` against each other proves
almost nothing.** They are the same arrays whenever nothing is turning, so a
magnification applied where `drawn` is built lands on all three at once and
the comparison passes. The first draft of the check above did exactly that,
and the mutation that should have broken it — full scale multiplied in inside
`capture` — left it green while four other checks went red. It asks the
stronger question now: with rotation engaged and lane two thirty decibels
down, is `channels` still the plain rotation of `signal`, with no gain
anywhere in it?

**`rotatesSignal` is a question asked per capture, not an answer stored when a
source was chosen.** A stereo input that drops to one channel mid-session, or
a lane appearing in a rack, moves the predicate while the page keeps running —
and a predicate that was right when it was set and wrong four frames later is
a shape of bug this page has shipped before, in who owns an LFO and in a stale
full scale. `capture` and `syncMonitor` both call it fresh, and a check swaps
a stand-in source's channel count between two captures to say so; caching the
answer fails four checks by name.

**A fourth test that measured its own arithmetic.** `modtest.py`'s "a rotation
really turns the figure" took the captured lanes, turned them by
`state.rotate` *itself*, and compared the axis before and against after. That
answers 45 degrees for any two arrays whatsoever — it never read the app's
rotation at all, so it would have passed a `capture` that ignored the knob
entirely, and it did not need the ring buffer to hold the signal it named.
Moving the rotation into `capture` broke it loudly (90 degrees, because it was
now turning twice), which is the only reason it was found. It reads the lanes
as they come now, waits for the buffer to hold a line rather than the circle
the preset starts from, and freezes the source so the two captures differ only
in the angle. It reports 45.0 from 45.0 to 90.0 — the numbers the geometry
predicts — and a `capture` that turns nothing fails it.

**The page asks the machine what rate it runs at.** `deviceRate()` opens a
context, reads `sampleRate`, closes it, and memoises the answer; the generator
is built at that rate rather than at 44100. Constructing an `AudioContext`
makes no sound and needs no gesture — only starting one does. Every source
that opens a real context calls `noteDeviceRate`, so the guess is corrected by
the thing it was guessing at, and the colophon says `(assumed)` when nothing
ever measured it rather than printing a number that looks like a measurement.
A generator already running keeps its rate if the machine's changes, which is
honest: its ring buffer was sized in samples.

**Two durations had been written as sample counts, and both changed meaning
off 44.1 kHz.** The trigger's minimum search room was 512 samples — 11.6 ms at
44.1 kHz, 5.3 at 96 — so the rule that drops the lag lane got twice as
permissive on a faster converter. It is `SEARCH_SECONDS / 4` now, 12.5 ms,
551 samples at 44.1 kHz against the old 512: the lag goes a shade sooner on a
cramped buffer, which errs toward a stable trigger. The automatic lock's probe
was 8192 samples, 186 ms at 44.1 kHz but 85 at 96; it is four periods of 20 Hz
now, the lowest pitch `lagLockUpdate` will believe.

**That probe change was justified by measurement, and my first reasoning about
it was wrong.** I wrote a check asserting the old 8192-sample probe would fail
at 96 kHz on a 30 Hz tone. It does not: 85 ms is two and a half periods, which
on a clean sine gives three crossings, two gaps and a jitter of exactly
nought. Sweeping downward found the real boundary — from 21 to 25 Hz at
96 kHz the old probe gets one gap and `estimatePeriod` reports infinite
jitter, which is the honest answer and which the lock rejects, while the same
pitches lock cleanly at 44.1 kHz. The check stands at 25 Hz.

**An AnalyserNode's 32768 frames are a length of time that halves when the
converter doubles.** 1486 ms at 22.05 kHz, 743 at 44.1, 683 at 48, 341 at 96 —
and the slowest timebase asks for 500, so 96 kHz cannot serve the bottom two
sweeps at all. `fftSize` may not go above 32768, so this is a Web Audio
ceiling rather than a choice. It was already reported, as a short trace with
`buffer short by 158 ms` underneath; `timebaseCeiling` now says it on the
control before the knob is turned, which is what a rate audit is for.

**The invariant `capture` keeps is not "never over-ask".** The window is the
picture and never shrinks, so at 96 kHz and 50 ms/div it genuinely asks the
buffer for 48000 samples out of 32768. What holds is the give-way order: as
long as the window itself fits, the search span and the lag lead give way
until the whole fetch fits; and once the window alone is too big, nothing is
left to give, the over-ask is exactly the window's own shortfall, and that is
what `state.starved` reports. The first draft of the rate test asserted the
simpler, wronger thing and failed on the case the design handles deliberately.

**The limiter's lookahead is a time, not a block of frames** — 132 samples at
22.05 kHz, 264 at 44.1, 288 at 48, 576 at 96, which is 5.99 ms at the two
rates that do not divide evenly and 6.00 at the two that do. So the six
milliseconds the latency figure quotes is right at every rate. Worth
rendering rather than assuming: 264 samples at 44.1 kHz is equally consistent
with a fixed block of 256 and a rounding error, and only a second rate tells
them apart.

**The spectrum gets coarser on a faster converter, and that is not a bug.**
`FFT_SIZE` is a count of samples, so the bin width is the rate over it: 10.8
Hz at 22.05 kHz, 21.5 at 44.1, 46.9 at 96. A pure 220 Hz sine reads 0.001%
distortion at 44.1 kHz and 0.504% at 96 — still clean, but five hundred times
further from nought, because the wider bins smear the line. The local-maximum
guard is six bins either side, which is a leakage property and correctly
counted in bins rather than hertz; the same tone is put through at all four
rates and the answers have to agree, which is how that would be caught if it
were wrong.

**A worklet module cannot be a Blob URL from `file://`.** The plan said blob,
and blob is what a served copy wants — it loads the same and puts a file name
in a stack trace instead of forty kilobytes of `data:`. Opened from a file the
page's origin is opaque, the URL comes out `blob:null/…`, and `addModule`
refuses it with "Unable to load a worklet's module". A data URL is fetched
rather than looked up in an origin's blob store, and it loads. So the loader
tries the blob and falls back, `worklettest.py` tries both and records which
worked, and anybody reading this on an https copy will never see the second
branch run — which is exactly why it is written down.

**`String(fn)` does not carry a name.** The module is built by stringifying a
list of functions, and half of them are `function foo()` while `cycleOf` is
`const cycleOf = (phase) =>`. Stringifying that arrow gives
`(phase) => { … }` — a valid expression statement bound to nothing. The module
then *loaded*, registered its processor, constructed the node, and threw
`cycleOf is not defined` on the first sample inside `process`, where nothing on
the main thread can see it: the switch said yes, the panel said yes, and no
sample ever arrived. Every part is bound to its name explicitly now, so the
declaration style stops mattering.

**A `Map` does not survive `JSON.stringify`.** `MODEL_BY_NAME` came out `{}`,
`wire.set` found nothing, and — because it keeps the model it has when the
name is not found — every solid quietly drew the cube. It is rebuilt in the
module from the same expression as the main thread rather than serialised.

**A harness that drives only the obvious branch is worth less than it looks.**
The first version of `workletharness.mjs` drove the four generator modes with
`{mode}` alone and passed while the real thing threw in its constructor:
`set("model", …)` is the only caller of `wire.set`, which is the only caller
of `MODEL_BY_NAME`. It sets every field a panel could produce now, and walks
every shape, every solid and every figure. And the solids are compared by
*fingerprint* rather than by "is it finite and not silent" — three cubes pass
that, which is precisely what the bug produced.

**A worklet that throws dies silently.** The browser removes the processor and
all the main thread gets is `onprocessorerror`, which carries no message by
specification. `process` is wrapped: the first throw is posted back, the node
stops, the switch comes back unticked and the panel says what went wrong.

**Two windows of a periodic tone, a whole number of cycles apart, are the same
window.** A check meant to prove the ring was being rewritten by the worklet
compared it against a snapshot taken before the switch and required a
difference. The default tone is 220 Hz and the wait was 600 ms — 132 cycles
exactly — so the difference was nothing and the check was measuring the
calendar. Provenance is counted now: while the generator sounds, `absorb` is
the only thing that writes the ring, so the number of blocks it took is the
answer. This is the fourth test in this repository to have compared two
renderings that agreed for a reason of their own.

**The generator's loop runs in exactly one place, and the rule is checked
rather than remembered.** `lfoDriver()` is derived, not stored — "main" while
the per-frame path is all there is, "fill" while the loop runs on this thread,
"worklet" once it does not — and both advance paths call `assertLfoDriver`,
which throws. Removing the `fill`-side call alone is not observable, because
the early return in `tick` already prevents that path from running while the
worklet produces; it is a tripwire for a future edit. What *is* observable is
the real failure: make the per-frame path step them unconditionally and three
suites fail naming the driver.

**The generator is silent until you ask.** A measuring instrument that made a
noise when it was opened would be wrong in the way a scope is not allowed to
be wrong, and the live input already works this way. What the switch buys
besides sound is that the worklet becomes the only thing generating samples —
so the trace is the waveform that went to the speakers, sample for sample,
rather than a second run of the same arithmetic agreeing with it in character
and not in phase. It goes out through the ordinary monitor chain, which is
what gives the generator the filter, the AC coupling, the rotation and the
limiter that Stage C built and had nothing to point at.

**The envelope is a multiply by one until something gates it.** `setGated` is
off unless a keyboard is actually driving the generator, and off means the
amplitude is the slider and nothing else — which every preset here and every
test that predates a keyboard depends on. It is checked as the old arithmetic
rather than as nearly it: the first sample and the last of an ungated core are
both exactly the amplitude. (Since 10 Nov the page gates its generator from the
first frame, keyboard or none; a core made outside the page is still ungated.)

**Only the waveform is gated, and that is a decision.** In `wave` a note has a
pitch, a beginning and an end, and an envelope is what makes it a note rather
than a drone. In the drawn modes a note is a *ratio* applied to the trace rate
— the harmonograph's pendulums swing at a couple of hertz, the figure is a
continuous drawing — so gating them would mean the screen went blank the moment
a keyboard was plugged in and nobody was playing. The note still reaches them
exactly as it did; what it no longer does is switch them off between phrases.

**A gate held open with nothing played is the one state where a blank screen is
correct, so the readout says `gated · no note held`.** Silence with no note is
right, and a scope that simply went dark would send somebody to the amplitude
slider.

**An ADSR slider that names a time constant is lying by about 80%.** A one-pole
aimed at its own target never arrives, so the usual trick is to aim past it —
but how far past, in time constants, depends on the stage and on the sustain
level: 1.79 of them from nought to one, 1.25 from a half down to nothing. Each
stage works out its own span when it is entered, from where the envelope
actually is, so "50 ms" is fifty milliseconds whether the note began in silence
or on top of a release that had not finished. The *duration* is still read per
sample, so a slider moved mid-note takes effect mid-note; only the shape is
fixed at the edge. Measured: attack peaks 47 ms after the gate, sustain is
reached at 147, silence 200 ms after the release.

**The glide shared the envelope's pole, and a mutation that looked redundant is
what found it.** `poleFor` was one function; making it divide by the current
stage's span meant the portamento time quietly scaled with whichever stage the
envelope was in. Removing an apparently-dead line in `set` survived the test
suite, which was the clue: it survived because `glide` at zero already arrives
in one sample, and *that* was true because the glide was reading a span it had
no business reading. There are two pole functions now, and a check measures the
same glide with the gate open and shut.

**The harmonograph's restart is a fade.** The pendulums run down and the loop
lets them go again so the screen is never a dot waiting to be noticed, and that
used to put the envelope back to one in a single sample — invisible on a screen,
a click the moment there is an output. B1 turned it up and flagged it for B4.
Ten milliseconds of raised cosine now: the measured worst step across a second
of restarts is 0.0024, against 0.2709 with the fade removed. It costs the first
ten milliseconds of each swing, drawn a little short — two per cent of a period
at 2.1 Hz.

**A message posted to a worklet before `startRendering` is never delivered.**
The render runs to completion and the port is drained afterwards, so the first
version of the envelope test measured a whole second of silence and four of its
checks passed on the zeros. A message posted from inside a `suspend(when)`
callback *does* arrive, at exactly the frame the suspend named, and that is the
only way to time an event inside an offline render. Both gate edges are placed
that way, on 128-frame boundaries, because a suspend between two render quanta
is not a thing that can happen.

**`env.note` and `env.live` mean opposite halves of one word.** `env.live` is a
measurement — how loud the thing being drawn actually is, and it answers to a
microphone or a file. `env.note` is a control signal: where the generator's own
ADSR has got to, which is only ever about a key being held. It reads the core's
value rather than running a second copy, because a second envelope on the frame
clock would be a staircase of a different shape and it would be the one the
picture answered to.

**The readout line is written at `READOUT_MS`, not every frame.** A check that
changed a setting, slept 120 ms and read `#readoutDetail` failed about one run
in three — words are rewritten every 200 ms on purpose, because they are read
rather than watched. It polls for the text it is asserting about now, with a
generous ceiling, rather than sleeping for a number that happened to work.

**The two taps now straddle the same block.** `Screen reads` used to take out
the filter and nothing else, while `Speakers get` took out the filter, the AC
coupling *and* the rotation — so *Input* meant one thing to the eyes and
another to the ears, on a page whose whole argument is that they are the same
block. Both straddle all three now, in the pinned order. Only the `pre` setting
changes meaning: it used to show an AC-coupled, rotated, unfiltered trace and
now shows the signal as it arrived. The lag is deliberately still outside,
because the speakers have no lag to bypass — that is C1's last unbuilt row.

**The readout names what is in force, not which switch is thrown.** It used to
say `post-filter` whenever the screen was on the shaped side and the filter was
on, which is a claim about a stage rather than about the signal; with nothing
switched on it now says nothing, and with the screen on the input it says
`screen on the input` rather than leaving a flat trace under a filtered sound
as a mystery.

**`frames / 2` is not an array index.** A monitor-chain check compared rendered
output from `frames / 2` onward — 5512.5, so every read was `undefined`, every
difference `NaN`, and `Math.max` carried the NaN to the end. All four
combinations reported "something else" while the graph was behaving perfectly.
The loop floors its start now and the checks require the result to be finite,
because otherwise "not turned" and "the arithmetic went wrong" are the same
answer.

**A suite that never draws cannot test the drawing.** Three of the four
mutations against the widened tap failed loudly; the fourth — draw-time
rotation ignoring the switch — survived, because `taptest.py` only captured.
It draws an X–Y figure now and compares the polyline against the block it came
from, using a diagonal line rather than the quadrature pair the rest of the
suite uses: a circle is the one figure whose angle a rotation leaves alone.

**A note that fires in one direction only is half a note.** The readout said
`screen on the input` — a flat trace under a filtered sound — and said nothing
about the mirror, which is the same confusion the other way round: a dramatic
sweep on the graticule over a plain, unfiltered tone. Two switches make four
corners and a note on one of them is not a note about the mismatch. It says
`speakers on the input` as well now, and neither fires when there is nothing
switched on for them to differ about, nor the speakers' one when no monitor
chain exists — the screen is always there, the speakers are not.

**On a scope a filter that is switched on is almost never inert, because phase
counts.** The readout now names a stage only when that stage measurably changed
the trace — a stricter standard than reading the switch, and the one the rest of
Stage C is held to. Finding an example of an inert filter took two wrong
guesses. A narrow notch parked at 1 kHz, where the test signal has no energy,
still moves the trace by 5.9e-3 — four times the floor, about a pixel and a
half — because a notch is unity gain away from its own frequency in *magnitude*
and not in phase, and a scope draws phase. Swept across the whole range the one
place the two standards part is a stage parked at the edge of its travel: a
notch at 20 kHz comes to 2.5e-4. So the stricter test is right, cheap, and
rarely changes the answer for a filter.

**For the AC coupling the two standards never part, and two guesses at an inert
case were both wrong.** With an offset the blocker removes it. Without one it is
still *settling*: half a hertz is a third of a second of time constant and the
whole fetch at any timebase this page offers is shorter than that, so what a
difference measurement sees is the transient. Swept over four corners, three
timebases and two offsets, the smallest difference is 0.010 — ten times the
floor. `taptest.py` holds that sweep so nobody guesses a third time.

**One place the difference standard cannot be met, and it is structural.** With
the screen on the input the filter and the coupling were never run — that is the
switch's whole point — so there is nothing to measure and no way to know what
they would have done. Running them to decide whether to print a caption would
be paying for the most expensive thing in `capture` to write eighteen
characters. That branch is setting-based on purpose: it says a stage is switched
on and the screen is bypassing it, which is the useful sentence either way.

**A lane is three functions now, and `scratch` is a local.** `read(n)`,
`frames` and `setMix(value)` are the lane contract; everything that reads a lane
goes through them. Feeding one is deliberately outside the contract, because
what goes *into* a lane is specific to what is behind it in a way that reading
it is not. Moving `scratch` from a property to a closure variable is what makes
this enforcement rather than convention — going round the contract is now a
`ReferenceError` instead of a habit.

**The audit found more than `makeLane`.** Three near-identical `getLatestWindow`
bodies, three `lanes[0].scratch.length` capacity expressions, and `laneMixer`
reaching into `lane.gain.gain.value`. And the duplication was a latent bug, not
only repetition: `applyAlignment` writes `delay` on every lane of any source
that has lanes, and only one of the three readers honoured it — so the day a
band split or a file wanted alignment it would have done nothing and looked like
a broken control. Unreachable today because only a rack reports `hasLive`, which
is what shows the control. One implementation cannot have that bug.

**A test that dies with a stack trace is worse than one that fails.** The
synthetic-lane check wrapped only its first `laneMixer` call; with the mixer
reaching for a gain node again, the second call threw out of the whole
`evaluate`, killed the suite and read as a broken test rather than a broken
page. Every call is wrapped now and the mutation produces a named failure. The
same rule as "if it does not name the fault, it is not testing it", one level
out: if it cannot report the fault, it is not reporting it.

**The generator can be a lane, and it is one lane — its left channel.** A lane
is one signal and the generator makes two, so the right is computed and thrown
away (the core produces the pair together; half of it is not cheaper). Stage D's
own verification asks for exactly this — "X–Y can pair generator-L against
Nord-L" — and the cost is that the generator's own figure, its left against its
right, is not available while it is a lane. Put it back on its own to see that.

**A generator lane was silent, and is heard now through the tone source's own
voice.** The worklet wiring — context, module, node, the ramp in, the samples
posted back, the per-frame message — was factored out of the tone source into
`makeGeneratorVoice`, and a lane calls the same function on the rack's context.
What differs is passed in: where the context comes from, where the output goes
(a lane sends only its left channel, into its own gain on the rack's mix), and
where the samples land. `monitored` is now whether it is sounding, which is
what the mixer means by it. A keyboard is still not gated into a lane (D10): a
note sets the pitch without starting or stopping it, so heard, a lane drones.

**`state.source.kind === "tone"` was asked in thirty places, and it was the
wrong question.** It is a statement about what the generator *was* — a source or
nothing — and it stops being answerable the moment the generator can be one lane
of a rack. `genSettings()`, `genSet()` and `genReswing()` are the question
re-asked: where do the generator's controls write, and is there a generator at
all. A tone source answers for itself, a rack answers through its synth lane,
nothing else answers. `genSet` returns false rather than throwing, because a
control moved with no generator loaded has always been a no-op.

**Only one generator lane per rack, and the first one survives.** Two would both
step the shared oscillators once a sample and every modulation rate would run at
double — which `assertLfoDriver` catches on the first block, but the rack is
where the answer is knowable rather than where the symptom appears. The
de-duplication swept backwards and kept the *last*, so the comment beside it and
the code disagreed; a test caught them at it.

**The lane budget is said before anything is decoded.** The generator takes one
of the six before any file does, so the file list is cut to what is left rather
than to six, and the reading beside the checkbox says `3 of 6 lanes` or
`7 lanes wanted, 6 is the most`. A mutation that stopped reserving the lane
survived every rack in the suite, because they all fit comfortably — the check
that catches it chooses six files with the generator on, and requires the one
dropped to be a file.

**A rack's capacity is its shortest lane, not its first.** They were all
analysers holding 32768 frames, so `lanes[0]` was representative by accident of
how they were built rather than by decision.

**Ticking the box rebuilds what is loaded.** `setMicShape` set the precedent: a
switch that describes what the source *is* reads as broken if the source does
not change. The File objects are held for it, which costs nothing — a File is a
reference and the bytes are read on demand.

**A generator lane loses two capabilities, and both are now said where they are
met.** The keyboard panel gains a live note whenever the generator is a lane. A
lane is one signal, so only its left channel is drawn — which means the *dyad
figure is not available*: dyad still sets the interval, but the second axis it
would be plotted against is not on the screen. And a note sets the lane's pitch
without starting or stopping it, because the envelope belongs to the generator
as a source. Both are real consequences of "a lane is one signal", and this page
marks a reading `post-filter` rather than letting it go quietly wrong; a
capability should disappear the same way.

**A generator lane is a drone that follows pitch, and that is a decision.** A
lane in a rack is expected to be producing signal the way a live input always
is — solo, mute and the mixer all assume there is something there — so a lane
that went silent between phrases would be a lane the rest of the rack had to be
told about. Playing the generator on its own is the version with an envelope.
The alternative reading ("you can still play it, just as part of a bigger mix")
is coherent too; it was not chosen, and the note in the keyboard panel says
which way it went.

**`state.genSound` survived the source it was about.** Adopting a rack stops the
generator that was sounding — `stop` hushes the worklet — but the flag stayed
true, so the checkbox claimed a sound that had no worklet behind it. It reads
back from `source.audible()` now rather than being trusted, which is the same
lesson as `lfoDriver` and `rotatesSignal` in a third place. Found by asking who
was driving the oscillators after the swap, which is a different question that
happened to walk past this one.

**Two per-sample loops cannot coexist today, and that is checked rather than
assumed.** `lfoDriver` used to ask whether the source was a tone; it now asks
whether anything runs a per-sample loop, and the hazard the ownership rule was
written for is a generator sounding as the source while a generator lane also
exists. `state.source` is one thing and adopting a rack stops what it replaces,
so they cannot — but `contracttest.py` switches each way, runs a second of real
audio at each end, and asks who is driving, rather than inheriting the
protection along with the name.

**A hidden element holding stale text is one stray `hidden = false` from lying.**
The lane note is cleared when it is hidden, not just hidden.

**Stage D's headline case was not reachable.** "Generator plus Nord, overlaid"
needs a live lane in a rack, and the only thing that made one was *Play along*,
which always pairs the input with a backing track. So generator + live input
with nothing between them could not be built at all. A second checkbox — *Add
the live input as a lane* — is what makes the rack's membership actually
choosable, and it is worth more than re-skinning the selector, which was the
piece the plan named next.

**A rack can now have nothing to play, and three things assumed otherwise.**
`playable()` was `kind === "file" || kind === "rack"`, so a rack of the
generator and an input showed a transport over nothing. `describe()` named the
rack by which of two shapes it was — files, or a track and you — and reported
"a track and you · 0:00" for a rack with neither; it names what is in it now.
And `adoptRack` played it unconditionally, which turned out to be harmless:
`play` maps over the lanes that have a buffer and there are none, and the
transport it labels is hidden. That guard was indistinguishable from its
absence under mutation — the same test `setLiveKind`'s dead guard failed — so
it went rather than staying as decoration.

**A rack of nothing but the generator used to throw "nothing to decode".**
Unreachable, and therefore harmless, until the two checkboxes made it reachable
by unticking the other one — at which point the last rack stayed on screen
under an error about decoding. It is allowed now, because it is a real picture
rather than a duplicate of the tone source: a lane is one signal, so it is the
generator's left channel alone in mono, where the tone source is the pair. The
rack note says so and points at *Tone* rather than the page pretending the two
are the same.

**A `MediaStreamAudioDestinationNode` is a microphone you can test with.** There
is no input device in the container, so `contracttest.py` makes one: an
oscillator into a destination node hands back a real `MediaStream` with a real
audio track, and everything downstream — `getUserMedia`, `createMediaStreamSource`,
the analyser, the lane — is the genuine article. `liveStreams.clear()` first,
because the cache is keyed by device id.

**The lag's comb is deepest in headphones at half mix, not at full.** The plan
assumed more of the delayed copy meant more comb. With mix *m* the right
channel is (1 − *m*) of the signal plus *m* of the copy, and its notch has depth
|1 − 2*m*|: a total null at ½, and none at 1, which is a pure Haas delay. The
mono sum is the one that is total at the top. So the first draft's ceiling of
0.5 was exactly the worst setting for anyone in headphones, and nobody would
have found it by reasoning from the plan; `combtest.py` found it by rendering a
sine at the notch through the real chain across seven mixes. The ceiling is 0.4
now, and the test asserts that neither null is reachable rather than any
particular number, because both numbers are waiting to be tuned by ear.
They since have been, to a default of 0.2 and a ceiling of exactly 0.5: the
headphone null at the top of the slider is deliberate now, and the test asserts
that it is never passed rather than never reached.

**A fresh `DelayNode` sits at nought, and an undelayed copy mixed with the
signal is the signal.** So "with the lag off, the stage is the identity" passed
whether or not switching the lag off took the copy out of the mix — any split
of wet and dry sums back to the input when the delay is zero. The mutation that
left the mix up with the lag off survived until the fixture gave the delay the
tau it would still be holding after the lag had been on, which is the real case.

**The on-screen keyboard is a second way into the note stack, and keeps
nothing else.** Every key calls `midiNoteOn` and `midiNoteOff` exactly as a byte
from a port does, so the dyad, the gate, the lag's truth and a generator lane
all see one stack. What it remembers is only which note each holder started —
a pointer, a typed key, a latch — so a finger lifted after an octave shift
releases the note it pressed rather than whatever that key means now, and a
note held both by a finger and a letter survives either one lifting. Whether a
key is *lit* is never stored: it is painted from `midi.notes` whenever the
stack changes, so a note from a real keyboard lights it and a panic darkens it
without either knowing the screen's keys exist. The one piece of its own state
a panic has to clear is the latch, and it clears it before the early return
for an empty stack — otherwise the next tap on a key the stack had already
lost would "release" it and play nothing.

**With the keys open, A, S, C and B play notes.** Musical typing is the layout
music software uses — home row white, the row above black — and it covers four
of the shortcut letters. The alternative was a layout that dodged them, which
is a layout nobody's hands already know. So the letters are captured at the
window ahead of the shortcut handler only while the keys are open; the arrows,
digits, `?` and the zoom keys are off the playing rows and keep working, and
closing the keys gives every shortcut back. By `event.code`, so an AZERTY
keyboard gets a piano shape rather than a scattering. Text fields are left
alone, but checkboxes and sliders are not treated as typing — after touching
*Latch* the focus is on one, and the shortcut handler's broader rule would
have silently stopped the letters playing.

**`midi.access !== null` was asking whether a keyboard could play, not whether
a port was open.** The gate shuts the generator between notes only while
something could play one, and the screen's keys are something. It is
`keyboardPresent()` now, and the Playing line uses it too. (Since 10 Nov only
the Playing line does: the gate shuts with no keyboard too.)

**Five places still asked `state.source.kind === "tone"` after the generator
could be a lane, and the panel said the opposite of what they did.** The note
path (`midiDrivesGenerator`, `midiApplyNotes`, `midiUndrive`), the *Notes play
this generator* box and the *Kind* menu. A note played into a rack with a
generator lane reached nothing, while the keyboard panel beside it said the
lane was a drone that followed pitch. `contracttest.py` had checked that the
generator's controls reach a lane by calling `genSet` itself, which proves
`genSet` works and nothing about whether the controls call it. Found by
playing, which the on-screen keyboard made possible without a keyboard in the
room. What is left of that question is legitimate, and each one is about the
source as such: the envelope and the gate (a lane is not gated, by D10), the
worklet driver, the source selector's own state, and the readout's "gated"
line.

**A hidden control's bounding box is all noughts.** `keystest.py` first checked
that opening the keys moved no control by measuring the lag's mix slider,
which lives in the closed Settings panel — `[0, 0]` open and shut, so the check
could not fail. It measures the trace and the timebase now, and asserts they
have a size, which is the part that would have said so.

**A note-off does not know which hand held the note.** The screen's latch
first kept its own record of what it had latched, so a port releasing the same
key left the latch claiming a note the stack had lost: the next tap "released"
it and played nothing, and turning latch off later cut a C3 the port had
started since. `midiNoteOff` now ends the latch's claim whoever sends it, which
keeps the latch a subset of the stack. Found by a mutation that survived — the
panic's clearing of the latch had been moved ahead of its early return for this
case, and no check reached it, because every panic in the suite arrived with
the latched note still on the stack. The first version of the new latch-off
check was then carried by the state its neighbour left behind, and caught the
mutation only after it was made to start from a clean slate.

**A new lane was built from the core's defaults, not the panel.** Choosing Tone
wrote fourteen fields and the envelope from the panel into the new generator;
building a rack with the generator in it wrote nothing. So the first rebuild of
a rack — adding a file, ticking the live input — put the lane back to 220 Hz
while the panel still said what you had played. Silent, nobody could hear it;
`voicetest.py` found it the first time it rebuilt a rack around a lane that was
sounding. Both paths call `generatorFromPanel` now.

**The periodic-tone trap, a third time, and caught by its own symptom.** A check
that a lane is still drawn after its sound is switched off compared two windows
300 ms apart, and reported the ring frozen. It was moving. At 44.1 kHz a
220 Hz tone repeats exactly every 2205 samples — eleven cycles in 50 ms — and
300 ms is six of those, so the two windows were identical by construction. The
tell was that the "moved by" figure came out identical to ten digits across
separate runs, which a real measurement of a moving ring does not do. The check
now uses 223.7 Hz and three different waits; the neighbouring check, which
waited 350 ms (seven repeats) and passed only on the worklet's block timing,
was moved off 220 Hz too. **Before reading two windows of a steady tone a time
apart, work out whether the tone repeats in that time — at 220 Hz and 44.1 kHz
it repeats every 50 ms.**

**The page's pitch estimator cannot see a pair's slower period.** The first
version of `voicetest.py` told "left channel only" from "both channels" by
pitch: 220 Hz on the left, 330 Hz on the right, and the pair repeats only every
1/110 s. True of the waveform, and invisible to `estimateFrequency`, which counts
rising zero crossings — the sum of those two crosses upward twice per 110 Hz
period and reads as 220, exactly like the left alone. The mutation that sent
both channels to the mix survived. The check measures energy at 330 Hz now,
which the left channel alone does not have. A property of the signal is not a
property of the instrument measuring it; the null test is what tells them apart.

**Two mutations of the voice are equivalent, and are left in the record rather
than chased.** Dropping the `return` after a sounding lane's per-frame message
changes nothing, because the line before it resets the fill clock and the next
line returns on a reset clock; dropping the reset as well is caught at once, by
`assertLfoDriver` throwing. And `toTone` clearing `state.genSound` is redundant
since `syncGeneratorSound` reads the answer back from the source — the line
predates the read-back and costs nothing.

**Poly is the first time the generator's picture is not the whole of its
sound, and the core says so in its signature.** `block(outL, outR, n, heardL,
heardR)`: the first pair is the picture, the second, when given, is what goes to
the speakers. They are the same samples in every mode but poly, where a note
the draw rule leaves out is in the heard pair only. The worklet passes its
output as the heard pair and posts the picture back — so "the trace is what the
speakers got" is still true of every drawn note, and the readout says how many
are not drawn. The heard pair is also the one place the core does not clamp:
a chord is louder than a note on purpose, and the limiter catches it.

**The envelope was lifted out of the core rather than written again for the
voices.** `makeEnvelope` is the same ADSR, the same one-pole-past-the-target
trick and the same legato rule, now made once per voice as well as once for the
mono path. It is bound into the worklet module by name like everything else the
core reaches for; `worklettest.py` would name it if it were missing.

**A fixture for a draw rule has to make the rules disagree.** Five notes pressed
in their pitch order would make *highest* and *most recent* the same answer, so
a mutation swapping them would pass. `polytest.py` presses the top note first,
so bass-and-melody, lowest, highest and most recent all pick different pairs.

**A role change is a gain glide, not an assignment.** Adding a note above the
melody moves the old melody out of the picture, and a gain that stepped would
be a click on the speakers and a jump on the screen. Checked with a square wave,
whose value is near full scale at every instant — with a sine the switch could
land near a zero crossing and a step would pass for a glide.

**A third button on a switch is a second line in the Bench.** Spaced capitals
are wide: *Dyad / Mono / Poly* is 190 px, and beside the 96 px label column the
Bench's 255 px column had 147 left, so the switch wrapped, the row doubled, and
the panel that must never scroll did — by twelve pixels, caught by `patchtest`.
The row lost its visible label rather than the switch losing its letter-spacing,
which would have fitted by three pixels in one font and not in the fallback.
Then the new Draw row made it scroll again in *wireframe*, where poly does
nothing at all, so the row now shows only where a chord can play and `patchtest`
measures poly on the waveform. **Before adding a row or a button to the
Bench, run `patch`: the columns have tens of pixels to spare, not hundreds.**

**A chord was panned like a dyad, and played, it came apart.** The first poly
heard each drawn note on its own side — bass left, melody right — because in a
dyad the two notes *are* the two channels and the sound has always been the
picture. With a chord that put the root alone in one ear and every other note
in the other, which nobody would call a chord. Every poly voice is heard in both
ears now; only the picture puts them on axes. `polytest.py` had asserted the
panning, faithfully, which is the reminder that a test written from the design
checks the design and not whether the design was wanted.

**Adding inner notes turns the melody down, and that is the limiter, not the
picture.** Measured with a low and a high note held and middle notes added: the
picture's Y channel has exactly none of the middle notes in it — summing voices
is linear, so no overtone crosses from one voice to another. What moves is the
sound after the limiter: a chord is louder than a note (D14), the limiter
brings the whole mix down to meet it, and the melody drops with everything else
— 1.6 dB at five notes. Said here because it sounds like the notes interfering
with each other, and it is a gain applied to all of them at once.

**Just intonation, applied to a chord by default, moved the melody.** Reported as
the melody's waveform changing shape when notes were added under it — differently
for every note, and never the lowest note. It was tuning, not mixing: poly
followed the dyad's Just switch, which is on by default, and just intonation
tunes every note to the lowest one sounding. Hold a high C, add an A below it,
and the A becomes the reference and the C moves to a just minor third above it,
16 cents sharp; add an E flat instead and the C sits a just major sixth above
that, 16 cents flat. The lowest note never moves because it is the reference,
which is exactly what was seen. Chords are equal-tempered by default now, and
*Tune a chord to its lowest note* is a choice of its own. Worth knowing before
the next "the waveform changed": a pitch that moves by a few cents looks like a
shape that changes, on a timebase that shows a few cycles.

**The phosphor grid keeps the brighter pass, never the sum.** It is the canvas's
`darken` compositing written as arithmetic, for the renderer's own reason: a
figure is redrawn many times a frame at a long timebase, and a sum would
saturate every cell it touched. It fades in `clearOrFade`, beside the canvas,
so the two cannot disagree about how much of a stroke is left — measured, the
grid loses 0.8800 of itself a frame at medium persistence and the canvas
0.8794. Only the beam is deposited: the trigger line, the reference trace, the
cursors and the graticule are not the beam, and the first version of the
agreement check counted the dashed trigger line as trace and failed the grid
for leaving it out.

**One loud sample could stop the page, and the grid now cuts a long segment
before walking it.** `phosphorSegment` samples every half cell of the whole
segment, not of the part on the screen, so a sample a million times full scale -
a source gone wrong, a filter run away - was a hundred million steps for one
stroke, every frame, and an infinite one never finished at all. Nothing
measured it because nothing fed it one; the plugin's port of the walk, which
cannot be allowed to stop a host, went looking. A segment longer than two grid
widths is cut to the grid's square (Liang and Barsky), and the walk takes only
the samples it always took that fall on the cut part, and two either side. The
cells lit are exactly the whole walk's; only the time changes. A first version
walked the cut part afresh from its ends, which samples at another phase, and
the picture tests' own corner-to-corner stroke - 135 cells long, not a strange
picture - lit different cells. Parity could not see that, because the page and
the core had changed together, so a check now runs every picture run through a
copy of the page with the cut taken out and requires the same output to the
last bit. (Past 2^40 steps a step cannot be counted in a double, and the cut
part is walked afresh; nothing that long was a picture.) A point that is not a
number, or is infinite, lays nothing. Zoomed far into an X-Y figure most
segments are long, and walking them had been most of the frame. The checks are
in `core/tests/parity.py` (the picture's sources, *cut*, and the beam's walk,
*loud*): without the cut, the loud run does not finish in twenty seconds, and
with it, it takes a fifth of one.

**"Picture-only" stopped being the safe category when Stage C shipped.** The
plan listed rotation and the lag as destinations a photocell could reach
without the loop touching audio; C had since put both in the speakers. The
property that makes a loop safe is whether a destination can add energy, and
`routingAllowed` asks that. The photocell's reach is half any other source's,
enforced where the amount is used — a check writes an amount of 1 straight into
the routing, round every setter, and sees half of it applied.

**A reading that jumps is a loop defence defeated before it starts.** The
reticle reads five bilinear samples rather than the nearest cell, because a
nearest-cell reading jumps as the reticle crosses a cell edge, and a source that
jumps injects exactly the instability the slew limit and the ceiling are there
to prevent. `phototest.py` walks the reticle across a stroke in tenths of a cell
and bounds the biggest step.

**Roundness had to be measured three ways before one was right.** From the
capture window a circle at 1 ms/div read 0.94: the window was 2.2 cycles and a
part-cycle skews second moments, so roundness was a function of the timebase.
From the phosphor grid's cells, the same 2:1 ellipse read 0.557 upright and
0.610 turned: a rasterised line lights more cells per unit length along an axis
than across one, so the measure turned with the figure — exactly what a loop
through rotation would amplify. From the beam's path — each segment's exact,
length-weighted moments, fading with the grid — it is the same at every angle to
the sixth decimal. Its own bias is that a retraced stroke counts twice; that one
holds still, and it is written down where the choice is made.

**A fixture for continuity has to sit where the discontinuity would be.** A
thresholded coverage flips one cell at a time as the picture moves, and one cell
is a thousandth of the screen: perturbing a normal figure, it passes. The check
that tells a soft sum from a count is a faded figure with every lit cell at 0.49,
nudged to 0.51 — the one place a threshold moves the whole figure at once.

**"Wandering" is one function, asked by the readout and by the tests.**
`makePictureMeter` takes grids and gives a verdict. The page feeds it the
phosphor; `shapetest.py` feeds it a frozen picture, a dot going round, a dot
spiralling out and never coming back, and a screen full of ink, and requires
each fixture to get its own verdict and no other's.

**The loop's bound is on the total, and for the generator that means combining
before the thread boundary.** Three picture sources each inside their reach can
add up past it, so a destination has one total for everything the picture pushes
into it. For a picture destination that is a sum and a clamp. For a generator
parameter the sum happens in the per-sample loop, in the worklet, where nothing
can be clamped by the page — so the loop's routes into one parameter are
combined on this side into a single held value, already bounded, and cross as
one route. `looptest.py` checks it by the pitch the generator plays: three
sources at full on pitch put all their energy at 220 × 2^0.5 and none at the
2^1.5 three unbounded routes would reach.

**A stability test has to show the loop moved.** Every bound in the stability
run is guaranteed by a clamp somewhere, so a run in which the loop did nothing
at all would pass every one of them. The run also records the range each
destination covered and fails if the resonance and the pitch did not move —
the difference between a loop that held and a loop that was never closed.

**Boredom waits for history before it can call anything stuck.** The meter has
no past for its first couple of seconds and calls everything new, so boredom
reads almost nothing at two seconds whatever its rate is. The first check of
its rate read the value at two seconds and could not fail; it reads the steepest
climb over any quarter second now.


**Combining the routes has to keep each destination's law.** The combined route
into a generator parameter crosses as `unipolar: false`, because it carries the
total with each part's law already applied. On amplitude that law is the
duck-only one, and the first version of the tests never put a picture source
on amplitude, so a total that forgot it survived the mutation pass. It would have
played full volume with the photocell in the dark and silence with it in the
light. `looptest.py` now puts two sources on amplitude at full and at nought and
reads the held value and the level heard.

**A quiet limiter reads nought, and so does a broken one.** The check that the
page could read its limiters asserted the reading was nought or negative, which
a `monitorLimiting` that never looked would pass. It now feeds a chain a tone at
twelve times full scale and requires more than six decibels of reduction — the
chain reads about 23.

**A second layer is a second voice pool, not a second generator.** Two cores
would each step the modulation oscillators once a sample, and every rate would
run at double with a split on. So layer B lives inside the one core. It is a
second list of voices with a tone of six fields (shape, level and the four
envelope times), rendered in the same per-sample loop after the one step of the
oscillators. Six fields because in a chord the pitch comes from the keys, and
the phase and the ratio are not applied, so nothing else would do anything.
`layertest.py` checks the step by how far a 1 Hz oscillator turns in a quarter
of a second with both layers sounding: a quarter of a turn, never a half.

**One set of controls, two layers: keep A's values aside while B is shown.**
The panel is layer A's source of truth, and it is also what a new generator is
built from (`generatorFromPanel`) and what a setup code is read from
(`snapshot`). Once *Edit B* puts B's level and envelope on the same sliders,
both of those would quietly take B's values for A's. So showing B keeps A's six
values aside, and `generatorFromPanel`, `snapshot` and `restore` read or restore
them from there rather than from whatever the controls show.

**A setup code's envelope never reached the generator.** `restore` wrote the
four envelope sliders and the glide, then dispatched input events for every
generator slider *except* those five. So the panel showed the code's release
while the notes kept whatever they had before. Nothing checked it, because
nothing had read the envelope back from the generator after a restore. It
turned up when the layer tests checked that a code from before layers gives
layer B layer A's envelope: B got A's, and A's was not the code's.

**A rack of only the generator, in X–Y, threw on every frame.** The readout
asked for the ratio of lanes 0 and 1 in a rack with one lane. The one-lane rack
had been allowed for a stage, and no test had shown it in X–Y. The layer
tests' `no page errors` check caught it, and the rack check does exactly that.

**When a source asks for figures, the lag still wins.** With the lag on, the
screen draws the signal against its delayed self on two lanes. The first version
drew the layers' two figures over lanes the lag had taken away, and threw.
`sourceFigures` answers "which figures" in one place, and gives nothing while
the lag is on or while the lanes it names do not exist yet. The two guards
look redundant, and a mutation pass said so at first. Turning the lag on by its
checkbox rebuilds the lanes, so the lanes guard alone refused the figures.
But a modulation source on the lag time switches it on by its offset and
rebuilds nothing, so four lanes still exist. The check does it that way now.

**A fallback is invisible when the fixture uses the defaults.** "A code from
before layers gives layer B layer A's sound" was first checked by restoring
the defaults, and A's default envelope is the same as the core's. So B falling
back to A and B keeping its own defaults gave the same 180 ms, and the mutation
pass left it standing. The fixture now restores a code with a 900 ms release
and a level of 0.3.

**Beam shading adapts, so compare pictures with it off.** The check that layer
B's figure is really drawn compares the phosphor with two layouts of the same
notes. Shaded, the one-layer layout lit nothing at all. The beam's brightness
reference is kept per figure and adapts slowly, and after the switch it was
still tuned to the dot that figure had been drawing. The check turns shading
off, and both layouts light 4.2 per cent of the screen.

**The Bench can overflow sideways, and the no-scroll check cannot see it.** A
row wider than its column scrolls nothing: it runs over the next column. The
Draw row's two menus did, by 89 px over the Trigger heading, from the day poly
landed. The layer rows went in beside them, and a screenshot showed it. The
menus now shrink (`flex` with `min-width: 0`), and `patchtest.py` measures
every control in the keyboard section against the column's right edge. One
overflow outside that section is still there and is older: a modulation dot on
the frequency or phase row sits 23 px past the generator column in wave and
harmonograph. It is left alone, because it may be placed in the gutter
deliberately.

**A rack is a membership, built one way.** The generator box, the live-input
box and a list of files are the whole of what a rack is. The boxes, *Add
files*, a lane's × button, *Play along* and *Lanes* coming back all change
that membership and then call the one `toRack`. The lanes always come in one
order: the generator, the files, then you. *Play along* used to build a rack of
its own kind that the boxes could not see. Ticking the live input over it did
nothing, and no lane could be taken out of it. It is now the track as the one
file with the live input ticked, and the alignment suggestion is taken whenever
a rack becomes one you play along to.

**Builds overlap, so the latest request has to win, not the last to finish.**
A build decodes files and may open the microphone, so *Lanes* bringing a rack
back and a file being added to it can both be in flight. So can a build and a
click on *Tone*. `rackBuild` counts requests: a build that finishes after a
newer one, or after another source was chosen, stops what it made and leaves
the screen alone.

**The Bench had never fitted a rack.** The rule is that neither Bench panel
scrolls, and `patchtest.py` holds it for every generator mode, all of them
with the tone loaded. With a rack of just the generator and the live input, the
committed page scrolled by 52 px at 1400×900. The Input section carried a Pause
and a Position with nothing to play, an Alignment with nothing to align, and a
lane count that wrapped the live-input label onto a second line. The X–Y menus
ran 119 px into the next column with any rack at all. Those are gone, and the
lane list, layout and X–Y pair are a *Lanes* section of their own so the Bench
can deal them into a different column. The two-lane rack now fits.

**A known limit, since resolved: a rack with files scrolled the Bench at 1400×900.**
The layout revamp's tabs fixed it: one task's sections at a time fits a rack of
six, and `racktest.py` now requires it on every tab. What follows is why it
could not be fixed before. A
file brings the transport back, and every lane is a row. Three lanes are about
50 px over and six about 190 px, against three columns that together hold
roughly 1,350 px. Dealing whole sections cannot fix that. It would take folding
more sections in rack mode, or letting a rack scroll the Bench by design, and
that is a decision rather than a fix. `racktest.py` holds what does fit (the
two-lane rack, and no control running out of its column with six lanes), so
the limit cannot quietly get worse.

**A refused microphone always said the test tone still worked.** It said it
over a rack or a file too. It only showed once *Lanes* could bring a rack back,
so the mic was refused over a rack rather than over the tone. The credit now
says what is still playing.

**Every section has a home, and a test cannot assume the popover.** Thirteen
suites opened Settings and clicked a control in it, because Settings used to
hold every section. Since the revamp, Settings holds MIDI, Audio, Presets and
Beam, and everything else is on a Bench tab. So `showControl(id)` opens
whichever is right and brings the tab forward. The search uses it to jump,
and tests should use it rather than open Settings and hope.

**Lanes is on Picture because Play did not fit.** The plan put the lane list on
Play beside the rack's membership. Measured with a rack of six, Play had four
sections for three columns, and Generator plus Keyboard in one column was
488 px of a 426 px column. No dealing can fix four indivisible sections in
three columns. Lanes moved to Picture, where most of what it holds belongs
anyway: which lanes are shown, stacked or overlaid, which pair is the X–Y.

**The Sources tab's grid went stale.** The grid was first rebuilt only when the
routings repainted. Learning a controller or turning on the photocell called
the chip builder, as every such change always has, but not the grid, so the
tab kept listing sources that had gone. The grid is now rebuilt with the chips,
and so is the detail panel if its source has gone. `layouttest.py` found both.

**Two copies of the depth row made test selectors ambiguous.** The Sources
tab's destination rows are the same `.mod-edit` rows as a control's
modulation editor, built by one `depthRowHTML`. The detail panel is always in
the document, even on another tab, so `document.querySelector('.mod-edit')`
now finds it first. Tests that mean the editor say `.over .mod-edit`.

**The search index is read, not kept.** It is a few hundred rows, read from the
page when a search starts. A row's words include its menus' choices, so
"notch" finds the filter's type. The first version left them out, because
counted they made "cutoff" land on every destination menu. But those menus live
in the Sources panel now, which search skips, and a mutation pass showed the
exclusion guarding nothing.

**The Bench stops at 1420 px.** It took the whole window while every section
had to be on show at once, and with tabs it only holds one task, so on a
1920 px screen the three columns were stretched into long sliders with most
of the Bench empty. 1420 is the rail, three columns at about 250 px and the side
column. Narrower would drop to two columns, and Play with a rack of six does not
fit in two, so a narrower cap would bring back the scroll the tabs removed. The
screen in the side column grew into the room: it was capped at 158 px so the
oscillators could sit under it, and they have the Sources tab now.
`benchtest.py` checks at 1920×1080 that the Bench is 1420 px and centred, that
every tab is still three columns that fit, and that the screen fills its column.

**The sustain pedal keeps notes in the stack rather than holding the voices.**
A released key under the pedal simply stays in `midi.notes`, and is recorded in
`midi.sustained`. Everything downstream (the dyad, poly's draw rule, the layers,
the envelope, the sources that count notes) sees a held note and needs no pedal
logic of its own. The alternative, holding the voices' envelopes open in the core,
would have been one change in the worklet and a dozen in the picture, which
would still have dropped the note. Two details matter. A key struck again
under the pedal leaves `sustained`, because a finger now holds it, so lifting
the pedal must not take it away. The obvious version, which only remembers
"released while the pedal was down", gets that wrong, and `pedaltest.py` keeps
that key down through the lift. The second is that the pedal is two things at two speeds. The hold is
an unsmoothed switch at 64 of 127, the MIDI specification's point for a switch,
and the *Sustain* source is the smoothed value, so a pedal on the level swells
rather than clicks. CC 64 goes to the pedal before controller learning sees it.
Otherwise it would appear a second time as a *CC 64* chip, and patching that chip
would be patching the pedal under another name.

**The screen's pedal is a toggle; the space bar is the one you hold.** A mouse
is one finger and cannot hold a pedal and play at once. Space is run and stop
everywhere else, so it is the pedal only while the keys are open, as the letters
are, and the keydown handler stops it there. Closing the keys lifts the screen's
pedal when no port is connected. A keyboard's own pedal belongs to the keyboard,
and lifting it from the screen would contradict the foot still on it.

**The saw was built, tested and unreachable for three stages.** `waveAt` had a
band-limited ramp, `aliastest.py` measured it, and the LFOs offered it, but the
generator's Shape menu listed five shapes and not that one. It needed one
`<option>`. `drawbartest.py` checks that choosing it plays a saw by listening
for its second harmonic, half the fundamental and 6 dB down. None of the other
shapes has one.

**The drawbars' weights sum to at most one, which the organ's do not.** On a
tonewheel organ every bar you pull out is louder. Here, one bar at eight is a
full-scale sine, and beyond that more bars change the colour and not the level.
Full scale is the edge of the screen, and a registration that clipped would
draw the clamp rather than the partials. The cost is that a full registration
is no louder than one bar. A bar pulled out alone still gets louder as it comes,
because the total only starts dividing once it passes one. The levels follow the
organ's law of about 3 dB a step, not a straight line from nought to eight, so
the low settings are quiet rather than nearly silent. The weights are recomputed
only when a level moves. That costs nine compares a sample, not nine powers.

**A phase that wraps once a cycle turns the 16' bar into a rectified sine.** The
16' and 5⅓' bars are below the note, so the sound repeats every two of the
note's cycles. With the phase wrapped at 2π, `sin(phase / 2)` has the same value
either side of the wrap but its slope flips, which makes it |sin|. That is a
different sound an octave up, with a row of harmonics. The core now wraps every
phase at two cycles (`PHASE_WRAP`), which every other shape cannot tell apart.
The check is that 16' alone is 110 Hz with nothing at 220.

**The default registration is not 88 8000 000, because the frequency readout
counts crossings.** `estimatePeriod` counts mean-crossings with hysteresis. That
is accurate on anything with one crossing a cycle, and not otherwise. Measured on
a 220 Hz note:

- **88 8000 000** reads 110 Hz at 2 ms/div (right about the sound, an octave
  under the key). It wanders to 216–249 Hz at 5 and 10 ms/div, and reads nothing
  at 1.
- **00 8888 000** reads 430–534 Hz.
- **00 8740 000** reads 220.0 Hz at every timebase, so it is the default.

This is a known limitation of the readout, not of the drawbars. A Nord through
the line input shows the same thing on the same registrations. The tuner can take
the key as read instead. The real fix is an autocorrelation or YIN estimator.
`estimatePeriod` also feeds the automatic lag, so that change is not a small one.

*Since fixed:* the estimator is YIN now (see *The pitch is YIN's* below), and
00 8888 000 reads 220 and 88 8000 000 reads 110 at every timebase that holds two
of their periods. The default registration stayed. A default that changes moves
every setup code written without the field.

**Layer B is seven fields now, and the drawbars are one of them.** A
registration is what a layer is made of, and the organ this is played from has a
set of bars per manual. The nine sliders appear in `LAYER_CONTROLS` as one
control, `el.bars`, whose value is the nine-digit registration. The table that
moves a layer's controls on and off the panel then carries it the way it carries
the shape. The bars live on the Shape tab and follow the layer there.

**A junk registration left layer B where it was.** A setup code whose
registration was not nine digits set layer A to the default and did not write B
at all, so B kept whatever it had been playing. The check for this passed at
first, because the restore before it had already left the default in place. With
a code that set 88 8000 000 in front of it, it failed on the real code. B now
falls back to A's registration after A's has been made sane.

**The registration has a row of its own.** Beside the Shape menu it pushed the
menu down to 45 px, too narrow to say "Drawbars". It shows only with the drawbars
chosen. `patchtest.py` checks that Play still fits with it showing, on both
layers, with the keys open. The status line on the Shape tab, saying why the bars
are greyed, is deliberately not a `.menu-row`. As one, it was the first thing a
search for "hammond" found.

**Spectra have to land on a bin.** At 32768 samples a 220 Hz partial is half a
bin off. Its own main lobe then spilled past the window's edge at −55 dB, which
read as a bar sounding something it did not. The saw's second harmonic read
0.6 dB low from scalloping. `drawbartest.py` uses one-second windows, where every
whole-hertz partial is on a bin, and the "nothing else" floor is −166 dB.

**The worklet harness judged each shape on the previous one's samples.** It
reused one output block for every shape and never cleared it. A shape whose
branch threw wrote nothing, and was judged on the samples before it. With
`DRAWBAR_HARMONICS` left out of the module, the drawbars passed as a saw. The
block is now cleared per shape, and both of that mutation's forms are caught.

**The morph's saw is the menu's saw half a cycle later.** The menu's saw rises
from −1 at the top of the cycle, so its fundamental is the sine's upside down.
The triangle's, the square's and the sine's are all the right way up. A plain
crossfade from the triangle to that saw cancelled the note. Half-way, the
fundamental measured 0.09 of the sine's, the note all but gone into its own
harmonics. With the saw turned round it measures 0.72, and it goes smoothly from
one station to the next along the whole range. The lowest point is the saw's own
0.64. The cost is that "saw" on the morph and Saw on the menu draw the same wave
half a cycle apart. `morphtest.py` measures the fundamental at every quarter
station.

**Velocity in the core is a fraction.** Two tests handed voices `velocity: 127`,
as MIDI would, where the keyboard code hands over 0 to 1. Both layers were
driven into the picture's clamp, and a sine came out a square. The drawbars'
layer check passed anyway, because it only asked where the loudest partial was,
and a square keeps its fundamental. It now also requires nothing else in either
layer's picture, and fails on the old fixture.

**A reading beside a slider has about 55 px.** The morph's first reading was
"tri→saw 50%". In a Bench column it was cut off at "5", because a range input
will not shrink below 80 px and the reading is what gives. It now names the
pair, "tri→saw", and leaves how far across to the slider. The morph's slider may
shrink to 64 px, so "saw→sqr" fits. `morphtest.py` checks every reading against
the right edge of its row, at every station and half-station.

**The quantiser snaps the pitch after modulation, not the modulation.** It
takes base, glide and every routing on the frequency together to the nearest
note of the key, as a quantiser after a mixer of control voltages would. That
is what makes a photocell on the pitch play a melody in the key. The cost is
that a key you hold outside the scale is moved too. Quantising only the
modulation was the alternative, but it needs a note to count scale steps from,
and the base pitch is not the key's root unless someone has made it so. It is
applied in the waveform only, to the dyad's pitch and to every poly voice in
both layers, and not to the harmonograph, whose two hertz are a pendulum's. The
right channel keeps its interval over a moved left.

**The quantiser's hysteresis was half what its comment said.** The rule
compares the distances to the two notes, so a margin of 0.1 between them is
only a twentieth of a semitone past half-way. A vibrato of a twentieth resting
on the line flicked between two notes nineteen times in two seconds. The margin
is 0.2 now, a tenth of a semitone. `keytest.py` checks both sides: a twentieth
does not step, and three twentieths does, on every swing. That second check is
there because a quantiser that never moved would pass the first.

**A tie in floating point is noise unless you say what a tie is.** C sharp in C
major is exactly between C and D. It arrives as 60.999999999 or 61.000000001
depending on how its hertz were rounded. The chord check used 277.18 Hz, a hair
flat of C sharp, so it was nearer C whichever way ties went, and the tie rule
was never tested. Distances within a billionth of a semitone are now a tie,
which the lower note wins. The check computes C sharp exactly.

**The clock must not write the rate of an oscillator it is not locking.** The
first `clockStep` set every oscillator's rate each frame, from the slider for an
unlocked one. So anything else that set a rate had it put back sixty times a
second. `worklettest.py`'s "a 2 Hz oscillator goes round twice a second" found
it, because it sets the rate directly. Now the clock writes only locked rates.
`free` holds the slider's rate while an oscillator is locked, and goes back when
it is let go. A setup code saves that rate, not the locked one, so a code opened
at another tempo still says where the slider was.

**A restart reaches the worklet as a count, not a flag.** The worklet steps its
own copies of the oscillators, and the one message that already goes every frame
carries their settings. A restart from Start or a tap increments `epoch`, and
the worklet resets a phase when the count it is sent differs from its own. A
flag would be lost if a frame was, and would restart on every frame that
repeated it.

**MIDI real-time bytes can arrive inside another message, and the parser said
it handled that and did not.** It skipped a real-time byte where a status was
expected. But it took a note's two data bytes blindly, so a clock tick between a
note and its velocity became a velocity of 248, the tick was lost, and the real
velocity was dropped as stray data. `clocktest.py`'s check for it was written
for the clock and found the note. The data bytes are now read past real-time
bytes, each taken as its own message.

**The tempo from MIDI clock is a mean over two dozen ticks.** USB delivers them
in bunches, and a tempo read from the last gap jumped by a tenth. The clock is
taken as stopped half a second after its last tick, which hands the tempo back
to the slider. Start restarts the locked oscillators and Continue does not.
There was no internal start and stop at first, and Tap restarted the locked
oscillators instead; see *One bar for the page* below for the start and stop.

**Crossings are lines, not points, which the plan asked for and could not have
kept its promise with.** The plan put a crossing where the beam passes within a
radius of a point, and said two of them on a 3:2 Lissajous would fire three
against two. They do not in general. How often a figure passes a point depends
on where the point sits, and on a 3:2 figure it is three against two only for
points that happen to be placed for it. A line at X = c is crossed going right exactly once per
cycle of X, wherever the figure is. So the X line keeps X's time, the Y line
keeps Y's, and the interval is the rhythm by construction. `crosstest.py`
checks it to the block:
- a just fifth at 2 Hz fires twenty against thirty in ten seconds, every gap
  the same;
- the equal-tempered one lags the just grid by 11.8 ms after ten seconds,
  against a predicted 11.6, steadily later with every crossing.

The crossings are read from the beam's samples in the core, as they are made,
not from the phosphor grid, which is looked at sixty times a second. The notes
go to the heard pair only. Drawn into the picture, they would be a buzz across
the figure they are playing.

**A 1 px line is not in the column you think.** The first check for the lines
on the screen read one pixel column at the line's position and found nothing.
The line at 515.7 is anti-aliased across two columns at half strength each, and
the probe was scaled by the canvas's width over its CSS width (846/844), which
moved it a pixel over. It now reads three columns and keeps the strongest,
through the context's own transform. The check is zoomed to 1.41, because at
1x a line placed without the zoom lands in the same place and the mutation pass
found the check could not tell.

**The pitch is YIN's, not a count of crossings.** One estimator feeds the
readout, the tuner, the X–Y ratio, Autoset and the automatic lag. It used to
count mean-crossings, which is exact on a wave that crosses once a cycle and
wrong on anything else. Most drawbar registrations were wrong, and so was any
rich live input. YIN asks at what lag the signal nearly repeats, which is the
figure's own question. The differences at every lag come from one
autocorrelation through the FFT, and a 16384-sample window costs about 5 ms,
paid each frame the tuner is open. Several things were got wrong on the way, and
each is now a check in `pitchtest.py`:

- **The threshold.** At 0.15, a dip of 0.11 where the 1′ bar nearly repeats came
  before the real period, and 00 8000 008 read 250.9 Hz. At 0.1, the paper's
  value, it reads 220. Every true period measured is under 0.01.
- **Precision.** A 4 kHz tone is eleven samples a period, and one dip alone read
  0.4 per cent high. The period is refined at two, four, eight periods and so on.
  Jumping straight to the furthest, 200 × 10.97 landed on the 199th dip and read
  4020. Doubling keeps each step's estimate good enough to find the right dip.
  The worst error from 30 Hz to 4 kHz is now 0.0003 per cent.
- **Summing over a shrinking overlap.** The difference at each lag was a sum
  over the samples that overlap, and there are fewer of them the further out the
  lag goes. So every long lag looked like a better match than it was, and a
  147 Hz tone under noise read 10.5 Hz, then 49 once the fallback preferred the
  earliest good dip. Each lag's difference is a mean now, as YIN's fixed
  integration window would make it, and the same tone reads 147.08.
- **The edge of the range.** A pitch needs two periods on screen. A bottom at
  the end of the lag range is a period longer than that, and no answer, whether
  it is reached as the deepest point or by walking down from a dip. The first
  version checked only the first, and a 191.7 Hz tone in 441 samples read 200.5.
- **Slow signals.** A window over 16384 samples is looked at twice: the latest
  16384 at full rate, and only if that finds nothing, the whole window thinned
  to 16384. That is how a harmonograph at 2.1 Hz on a two-second window reads
  2.10.

The confidence changed with it. The automatic lag gated on the crossing
count's `jitter`, the spread of the gaps, at 0.08. It gates on YIN's
aperiodicity now, at 0.15, under the new name `LAG_APERIODIC_MAX`. The meaning
changed, so the name did. One behaviour crossed the line: a chord in equal
temperament reads as periodic (0.008) at the long period its notes share, where
the crossing count's ragged gaps used to refuse it.

`ratetest.py`'s lag-probe check stood at 25 Hz, where the crossing count needed
more than 8192 samples at 96 kHz. YIN reads 25 Hz from 8192 at every rate, so
the check could not fail. It moved to 21 Hz, whose period at 96 kHz is more than
half of 8192. Run against the committed page, the new suite failed on every
registration the crossing count misread and on Autoset, and passed where the
old estimator was already right. So the checks that pass are there to hold the
new estimator to the old one's standard. A mutant that keeps the mean survives,
and is equivalent: the difference at each lag is blind to an offset, and the
mean comes off only so that an input with nothing but an offset counts as
silence.

**The drawings play at the note's pitch through one switch per kind.** J2's
pitched harmonograph and S8's *Play the figure* are the same idea: a note sets
the drawing's own rate to its pitch. So they are one box in the Keyboard
section. Its words are the kind's own, and its answer is kept per kind in
`midi.play`, as `midi.drive` keeps whether notes play the kind at all. A pitched
harmonograph nobody can strike is a note played once at load, so it is pitched
only while notes play the harmonograph.

**The pitched harmonograph has a ring time, not its decay.** The drawing's
*Decay* is a rate from 0.02 to 0.6 a second, a run-down of 1.7 to 50 seconds. A
pluck needs a hundredth of that. Rather than one field read two ways by mode,
it has `ringMs`, a time constant from 20 ms to 4 s, and the panel shows *Ring*
in place of *Swing* and *Decay* while it is pitched. It does not let itself go
again once it has run down, as the drawing does, because a plucked note that
restarted itself would be a drone.

**A strike glides the gain back up, and leaves the phases alone.** The drawing's
restart fades in from nothing, which is right after it has run down. Struck
while a note still sounds, fading from nothing cuts the old note off at
whatever it was, which is a click. So a strike glides the gain from where it is
to full over the same ten milliseconds, and the pendulums keep swinging, so the
wave has no step. `playtest.py` checks the largest step near a strike against
the tone's own largest step. It took three fixtures to make that check able to
fail. At 150 ms a strike that reset the phases changed nothing, because 150 ms
is a whole 33 cycles of 220 Hz. At 151.1 ms, by chance, it changed the wave by
0.02. At half a cycle, where the pendulums are at −1 and a reset would land on
+1, it doubles the level, and the mutation pass catches it.

**An RMS over a part-cycle is a few per cent off.** The strike's "back to full"
check read 0.377 against a predicted 0.385 on 441-sample windows, which are 2.2
cycles of 220 Hz. On 20 ms windows it is within 1 per cent. The same slip read
the star's partials: at 2 Hz bins, the Blackman-Harris main lobe spreads 8 Hz
either side of 440. Read to 1 per cent of a multiple of the note, 436 and 444
looked like partials that were not there.

**The plane's operations run inside an oversampler, only while they are on.**
Mirror (x to |x|) is full-wave rectification, and the radial clip,
r tanh(|v| / r) on the pair's length, is a clipper that keeps the image's
direction. Both are non-linear, so both put energy above Nyquist. S2 runs them
at 2x or 4x, between a windowed-sinc lowpass up (polyphase) and down,
Blackman-Harris with 32 taps per step of the factor. Measured below 10 kHz,
dB under the loudest:

| | 1x | 2x | 4x |
|---|---|---|---|
| mirror, 2 kHz | −50.2 | −64.0 | −76.7 |
| mirror, 4 kHz | −39.9 | −52.0 | −64.9 |
| clip, 2 kHz | −50.6 | −103.0 | −155.6 |
| clip, 4 kHz | −26.7 | −55.3 | −107.7 |

The page already lives with the band-limited square's floor, −58.5 at 2 kHz
and −46.2 at 4. So 2x, which clears it for both, is the default, as the plan
asked: measure 2x first. The mirror gains about 12 dB a doubling, because a
rectified sine's harmonics fall as 1/n²; the clip's fall faster. Sixteen voices
over two layers with both operations at 4x cost 191 ms per second of audio.

The oversampler delays the pair by (n − factor)/factor base samples, 31 at
either factor, which is 0.7 ms. The code's first comment said 31.5 and 31.75.
That counts two filters of (n − 1)/2, and forgets that the decimator reads its
newest oversampled sample, factor − 1 steps ahead of the input's own place.
`planetest.py` measured 31.00 at both. Off, the pair goes straight through, so
switching an operation on moves the picture by that much.

**The plane applies to every pair the generator makes, once each.** Those are
layer A's picture, layer B's picture, and the heard pair (the plan's I0).
Outside poly the heard pair is the picture pair, and is not done twice. In poly
the heard pair is nearly mono, and a mirror or a clip still does to it what it
is named for. The crossings' notes are added after. A mutant that clips before
mirroring survives, and is equivalent: the clip scales a pair by a function of
its length, and a fold never changes a length.

**The clip's radius is shown only with the clip on.** At first it was always
on show, and moved nothing while the clip was off. `modtest.py` moves every
visible destination's own control and requires the output to change, and it
failed there, correctly: a slider that does nothing looks broken. It now appears
with the clip, as the morph's row appears with the morph.

**The rest of the plane: the matrix outside the oversampler, the rest inside,
in a fixed order.** Scale X, scale Y and shear are linear, so they cannot alias
and are done exactly at the base rate, before S2, adding no delay. The rest
run inside S2 in this order: mirror, twist, kaleidoscope, the radial limit
(clip or fold), then snap. The snap is last so that the grid is what comes
out. `planetest.py` checks each one point by point on the 3:2 figure, and all
five together against a model written in that order.

The radial clip became one of three states: *Off*, *Clip* or *Fold*. A code
from before version 4 stored a checkbox, `planeClip`, and a radius. The v4
decode pass turns a ticked box into `planeLimit: 1` and drops the field.

**The output's clamp is part of the arithmetic, and it sits outside the
oversampler.** Two measurements went wrong on it before the code did:

- The kaleidoscope's point-by-point check missed by 0.05. The figure reaches
  1.08, and turned onto the X axis that is past full scale, so the clamp at 1
  acted. The expected value now includes the clamp.
- Twist and kaleidoscope measured −55 dB of aliasing at 1x, 2x and 4x alike, as
  if the oversampling did nothing. A pair of 0.8s turned off the diagonal is
  past full scale on one axis, and the clamp runs at the base rate. At 0.6:

| | 1x | 2x | 4x |
|---|---|---|---|
| twist, 2 kHz | −62.2 | −82.4 | −101.5 |
| twist, 4 kHz | −41.7 | −64.8 | −83.7 |
| kaleidoscope, 2 kHz | −50.2 | −64.0 | −76.7 |
| kaleidoscope, 4 kHz | −39.9 | −52.0 | −64.9 |
| fold, 2 kHz | −31.5 | −41.1 | −53.0 |
| fold, 4 kHz | −19.3 | −35.7 | −41.1 |
| snap, 2 kHz | −43.7 | −44.3 | −50.6 |
| snap, 4 kHz | −40.9 | −44.7 | −45.4 |

The kaleidoscope matches the mirror to the decimal. On a diagonal it is
piecewise linear, with one corner at nought, and that corner is all a mirror
is.

The fold and the snap do not clear the square's floor at 2x, and are pinned
where they measured rather than held to it:

- The fold's reflections are corners in the wave. Its harmonics fall as 1/n²,
  and a figure folded twice has two corners every half-cycle.
- The snap is a quantiser, with a step at every level it crosses, and
  oversampling is worth almost nothing to it.

That edge is what a wavefolder and a bitcrusher are bought for.

**A switch computed from the slider misses the modulation.** The plane stage
switches itself on only when some operation is on, so that a page with none
pays nothing. The first version asked only whether the twist *slider* was away
from nought. A controller patched onto Twist, with the slider at nought, then
did nothing at all. The routing was summed and the twist computed, but inside
a stage that never ran. The switch now also asks whether any routing is on the
twist's slot. The radius needs no such rule: it only matters with a limit on,
and a limit is a menu, not a destination. `planetest.py` holds it with the
slider at nought and a controller at full: the diagonal goes from exactly x = y
to 0.82 apart.

**Delay and chorus live in the core, one line of each per pair, made the first
time they are wanted.** Two seconds of delay is 350 KB a pair, and there are
three pairs: layer A's picture, layer B's, and the heard pair.

- *Feedback.* Clamped at 0.9 in the core, whatever is asked for, and neither
  feedback is a destination (S4). `timetest.py` asks for 5 and reads 0.9 as
  the ratio of two repeats.
- *The delay time.* The read position glides over 50 ms when the time changes,
  on a tempo change for instance. A jump would land mid-wave and click.
- *The chorus.* Its two taps move in quadrature, one on a sine and the other on
  its cosine, so a diagonal comes out with its channels apart. The gap swings
  between nought and the whole wet half at the rate.
- *The sidebands.* The chorus's sidebands are checked against Bessel's
  function, J1(0.691)/2 = 0.1627, read as 0.1627. A delay that did not move,
  or a chorus that wobbled the level instead, could not produce that number.

**A lag found by correlation is biased towards whole samples.** The 375 ms
default is 16537.5 samples, so it is read by interpolation. The first check
found the lag by sliding the burst against the repeat, and read 16537.0.
Interpolating a repeat that is already interpolated smooths it a second time
and costs it energy, so the whole-sample lag won. The delay was right. The
model is exact, so the check now compares exactly: each sample of the repeat
against the mean of two neighbours of the burst.

**A fixture whose answer is the value already there cannot fail.** The
setup-code check restored a delay synced to an eighth, and expected 300 ms at
100 BPM. It read 250, which looked like a bug. It was not: a code carries its
tempo, which is 120 unless it says, and an eighth at 120 is 250. But 250 was
also the free time the previous step had left, so the check could not tell a
synced delay from one that ignored the sync. It uses a quarter triplet now,
333 ms, which nothing before it has set.

**The worklet harness is one long sequence, and its sections inherit each
other's state.** The new section ran a diagonal, and the diagonal wasn't
there. An earlier section had set `octaves: 1` and left the two oscillators'
phases apart. Setting the octave back was not enough; the phases needed a
reswing too. The section now resets both and requires the plain run to be an
exact diagonal before reading anything else. Without that baseline, a "twist
takes the figure off the diagonal" check would have passed on the figure
alone.

**No control may run past its section's edge, on any tab.** `patchtest.py`
checked width only in the keyboard section. Widened to every section on every
tab, it found three overruns:

- the Drawbars section's *Use drawbars*, on top of the Plane's Mirror label
  since the day drawbars landed;
- the lag's Delay row, 115 px into the Display column with the lag on;
- the Interval menu's patch ring, 23 px out of its column.

All three had the same cause. A flex item will not shrink below its own
intrinsic width unless told, and a select is as wide as its longest option.
The fix: `min-width: 0` on a row's selects and sliders, and wrapping for the
two rows that are more than one line.

Wrapping has a cost in height. With the drawbars' note on a line of its own, a
rack of six went 3 px over the Shape tab (`racktest.py` now names the worst
tab). So the note was shortened instead, from "Heard when the shape is
Drawbars." to "Not playing.", which shares a line with its button. The wrap is
left in for screens narrower than this one.

**I2 does not apply to what is built, and it went that way on purpose.** The
plan put the plane between the analyser and monitor taps, so that *screen dry,
speakers shaped* would work for every operation. These operations are in the
generator's core instead, as S1's review asked: new processing goes to the
core first, where seen-is-heard is free. They are upstream of both taps, so
the screen and the speakers get the same folded figure, and neither can have
it without the other. That is the cost. A live input has it too, since S1:
see *The plane and the delay on a live input* below.

**The voice's oscillator is one function for every voice, and is not there
until something in it is on.** H1 (FM, ring, sync, sub, unison) is one
function, `oscStep`, used by:

- each channel of the dyad;
- every poly voice;
- each layer, with the layer's own settings, like its shape.

A single copy runs on the phase the caller already keeps, so the dyad's two
channels stay locked as they always were.

With nothing on the old line runs, and `voicefxtest.py` proves that stays true
at the other side of the switch. It turns the new path on with a routing
whose value is nought, and requires the plain wave to the last bit, for a
dyad and for a chord. The null test is a value of 0.02.

That null test first used a 1:1 modulator, and on the square it moved the wave
by 8e-6, near enough nothing. At 1:1 the modulator's sine is nought at both of
the square's edges, which is the only place a square can change. The fixture
had to be able to show the effect, again, and at 3:2 it can.

**FM is phase modulation, band-limited where FM has taken the note.** At index
1.5 and 3:2, every sideband of a sine carrier reads Bessel's J_k to 0.000 per
cent. Every one of them is a harmonic of half the note, with nothing between
them at −170 dB: a 3:2 modulator makes a harmonic sound for the same reason a
3:2 figure closes.

A saw under FM asks `waveAt` about its instantaneous frequency, the note plus
what the modulator is doing to it this sample. At 1.5 kHz, index 1, 1:1, that
folds back at −44.8 dB. Corrected at the note's own frequency it measured
−25.8. Sidebands past Nyquist still fold, as on every digital FM synthesiser.

**Hard sync's reset is a jump between samples, band-limited like a saw's
corner.** It uses a two-sample polyBLEP of the jump's own height, taken from
the unbanded wave on each side of the reset. Half of that correction belongs
to the sample before the reset, which has already been made, so while sync is
on the voice runs one sample late and pays it back. Folded back, for a saw at
1 kHz:

| ratio | naive reset | band-limited |
|---|---|---|
| 2.5 | −32.7 | −45.2 |
| 2.0 | −34.6 | −51.9 |
| 3.7 | −31.0 | −47.2 |

Two faults, each caught by one exact check. At ratio one the reset and the
slave's own wrap are the same event, so the voice must be the plain
band-limited wave one sample late, to float precision.

- **A double correction, found by reading.** `waveAt` already smooths the
  slave's wrap from both sides. At every whole ratio the wrap coincides with
  the reset, and adding the reset's correction on top corrected twice, at
  exactly the ratios people use most. The core now keeps the wrap's half on
  each sample and swaps it for the reset's.
- **One sample early instead of late, found by the check.** The slave is
  advanced before it is read, and it had been started at the master's
  already-advanced phase, so it led by a step. The check first read 0.67 of
  difference at every reset; started a step back, it reads 0.0.

**Unison is not panned, against the plan's text.** In the dyad and in the
picture the two channels are the figure's axes. Copies spread across left and
right would smear one axis into the other, and the figure would become a cloud
around the diagonal instead of itself thickened. Each copy of Y stays at 3:2 of
its copy of X, to 1e-3.

The copies are mixed, not summed, and the sub is mixed with them, so seven
copies are never louder than one. That is the drawbars' rule, for the
drawbars' reason.

**Between two bins an FFT reads a few per cent low.** The first unison check
read a copy at −20 cents as 0.323 of a third, and the dyad's copies as 6 per
cent apart. Neither was wrong in the core: that was the window's scalloping,
with lines that fall between bins. The checks now take the transform at each
line's exact frequency, and read a third to 1e-4.

**Shaping is in each voice, before its envelope, and both of those are checked
rather than assumed.**

- *Each voice.* Two notes a major third apart, each driven hard, show no
  difference tones at all: −132 dB. The same two notes driven as one sum,
  worked out in the test as its null, have them at −10 dB. A check that could
  not tell the two apart would pass whichever way the code went.
- *Before the envelope.* A note's third harmonic stands at 0.3240 of its
  fundamental while held, and at 0.3240 while it fades to 0.29 of its level.
  Shaped after the envelope, the drive would ease off as the note died.

**The curves are checked against their own mathematics.**

- *Drive* is tanh(g x) / tanh(g), so full scale stays full scale. As g falls
  towards nought the curve tends to a straight line, so the travel starts from
  no change rather than from a step. A driven sine's odd harmonics match a
  transform of the curve itself to 0.000 per cent.
- *Fold* is sin(g x). On a sine its harmonics are exactly 2 J(2k+1)(g), and
  they read Bessel's to 0.0000 of full scale, folded or gently curved.

**Oversampling is worth what the shape needs, and a fixture has to reach where
it is needed.** The first fixture, a fold of 0.3 at 2 kHz, measured −163.5 dB
folded back. That was true, and useless: its Bessel terms die long before any
could fold back under 10 kHz, so it could not show what the oversampling buys.
At full fold they reach 40 kHz:

| | none | 2x | 4x |
|---|---|---|---|
| full fold, 2 kHz | −4.1 | −97.5 | |
| drive 0.8, 4 kHz | −19.8 | −30.4 | −46.3 |

A hard drive is a square, whose harmonics fall only as 1/k. So 2x, the
default, leaves it well short of the page's band-limited square (−46.2 at
4 kHz), and 4x reaches it. Four times costs 700 ms a second for sixteen shaped
voices over two layers, against 410 at twice, which is most of a core. So 4x is
a page-wide choice behind the Shaping section's ⋯, for a few voices. The crusher
is not oversampled: its steps are what it is for.

The dyad's two channels and a chord's voices have separate shapers, and every
aliasing check was first written against the dyad. A mutation that shaped a
chord's voices at the base rate passed all of them, so a single poly voice is
now held to the same −95 dB.

**Shaped, the voice can pass its amplitude by the overshoot a band-limited
square has.** The worklet check was first written as "inside its amplitude",
which is true of the oscillator and was not of the shaper. Band-limiting a
driven sine's squared-off corners overshoots by about 9 per cent (Gibbs), and a
crusher's step can round that up again: 0.5625 of 0.5, measured. The output's
clamp at full scale still holds the picture. The check now says what is true
of each.

**The voice filter is Web Audio's biquad at a fixed cutoff, and a
state-variable filter when it moves.** It uses Simper's topology-preserving
form, for two reasons:

- *Stable when it moves.* It stays stable with the cutoff changing every
  sample. A biquad whose coefficients are recomputed each sample does not,
  because its state is in the wrong units for the new ones.
- *Identical when it doesn't.* At a fixed cutoff it is the bilinear
  transform of the cookbook's prototype, and it matches the browser's
  `BiquadFilterNode` to 0.00013 dB: 36 settings, 40 frequencies each.

The comparison minds one trap in the spec: a low or high pass takes its Q in
decibels, and a band pass or notch as a ratio. Its null test hands the low
pass its Q as a ratio and must miss, and it misses by 10 dB, so the
comparison can see Q.

Swept from 50 Hz to 18 kHz three thousand times a second at Q 20, it stays
finite and under 11. Key tracking is checked harmonic by harmonic, a saw's
filtered level over its unfiltered, against the cookbook response at the
cutoff the note should have moved it to. It agrees to 0.0001 dB.

**The filter's envelope is a second `makeEnvelope`, reading the layer's four
filter times through a view with the names it asks for.** Each note of a chord
has its own, from its own start, and releases with its own key. The dyad has
one, gated with the amplifier's. Layer B's runs on B's times.

**The coefficient is cached, which is exactly what could go stale.** A
tangent and two powers per voice per sample were a quarter of what sixteen
voices on two layers cost. So each filter keeps its coefficient and works it
out again only when something it depends on has moved.

- *The risk.* A cutoff moved during a sustained note, with nothing else
  moving, would be ignored if the cache missed that input.
- *The check.* `vcftest.py` moves it there and requires the new cutoff's
  response to 1e-3.

The shaper's oversampler was rewritten for cost in the same pass. Both of its
histories are now rings written twice, and the way down uses the filter's
symmetry, for half the multiplies. Everything on, over sixteen voices and two
layers: 404 ms a second at 2x (best of three) and 682 at 4x.

**A check has to be able to see the case it is named for.** The panel check
that switching to layer B shows B's filter rows first ran with layer A's
filter on as well. The rows showed whether the switch looked again or not. It
now switches from A with the filter off to B with it on, and back.

**The trace's filter moved to the Picture tab.** With the voice filter, Shape
had five sections, and a rack of six put it 6 px over. The trace's filter is
the measuring one, for looking, and the voice filter is the instrument's: they
are different jobs, and Picture is where the other looking controls are.
Shape is now what the voice is made of and nothing else.

Three more checks passed mutants the same way, each written against a case
that could not show the fault:

- *Key tracking* was checked at nought and at one. A mutant that tracks all the
  way whenever tracking is on agrees with the real law at both. It is now
  checked half-way too.
- *The cached coefficient* was checked with the note's filter envelope still
  decaying. Its level changed every sample and refreshed the cache regardless.
  The envelope now settles before the cutoff moves.
- *The worklet* was asked only for a finite, audible voice through the filter,
  and passed with the filter missing from the worklet altogether: its fallback
  plays the plain sine, at exactly 0.5. It now has to show the resonance's
  lift, 0.546.

**The presets are a library in a browser, not a list in a select.** There
are 152 of them in twenty-three sections, from *Start here* and *Organ* through
*Keys and leads*, *Poly keys*, *Split and layer*, *Hands on the sound*,
*Bells and metal*, *Grit*, *The plane* and *Echoes* to *Rhythm and key*,
*Live*, *Live effects*, *Listening* and *Analysis*.

- *The browser.* The strip's Preset button opens a dialog with the sections
  down the side and a card for each preset. Each card has a line on what to
  listen for and what to look at.
- *Choosing.* A card loads its preset and leaves the browser open, so they
  can be listened through. Enter or a double-click loads and closes.
- *Moving and finding.* The arrows move by the grid's own rows and columns,
  and a search looks across every section, every word required.
- *Saved setups.* They are a section of their own. Saving and sharing stay
  where they were, under Settings → Presets.

The old names are all still there, in the sections they fit, because tests
and people find presets by name.

A preset still never switches the source. A section says what it plays on,
the generator or the display. When a generator section is opened with
nothing playing that has a generator, the browser says so and offers the
test tone: one click, and never behind your back.

**The first check on the library found four bugs in it.** Every field a
preset names has to come back out of `snapshot()` at the value it names. A
misspelt key is not in the snapshot, and a value past its control's end
comes back clamped. Each of these loaded without complaint and was quietly
not what its description said:

- a chorus rate of 6.5 Hz, where the slider stops at 5;
- a 300 ms attack, where the slider stops at 200;
- two bell decays of 2 and 3 seconds, where the slider stops at 1.

The check's null feeds it a misspelt key and an out-of-range value, and
both are caught.

It found a fifth that is not a bug: *Bands, low against high* names the band
split's third lane, and the tone has two. That preset is for the band split,
and falls back correctly on anything else. So the check skips a lane choice
only when the source has not got that lane, and says why.

**The plane and the delay on a live input.** A microphone, a line input and a
file now go through an *effects insert* before anything listens to them. That
means the analysers the picture is drawn from and the monitor chain the
speakers are fed from, so what is drawn and what is heard are one set of
samples, as they are for the generator.

- *One copy of the arithmetic.* The insert's worklet runs the generator's own
  core through a method, `effect`, that takes a pair in. It shares
  `planeSetup`, `planeTick` and `planeStep` with the generator's block. A
  second implementation would agree with the first the day it was written and
  drift from then on.
- *An exact copy while nothing is on.* The insert is two gain nodes of one
  until an effect is wanted, and goes back to that when none is. A mono input
  is one lane until then and two while an effect is on.
- *Not on a rack or a band split,* whose two lanes are not one stereo signal.
  The Plane and Time sections have a line saying where the effects are
  working, and why not when they are not.
- *The cost.* "Screen reads the input" means before the filter, the AC
  coupling, the rotation and the lag, but after the effects. There is no
  *screen dry, speakers shaped* for any of the plane.

**The first version of its test read a silent microphone and blamed the
twist.** The fixture opens a fresh stub stream for each microphone, and to
stop the page handing it the previous one it cleared the page's stream cache
by hand. The page then stopped the old microphone, and its release looked the
stream up by its key, `""` - and found the *new* one, filed under the same key
a moment before. The holder count went to nought and the new stream's tracks
were stopped.

So every microphone after the first was silent. The check on a twist routing
read nought and failed. Its other half, "the diagonal has not moved before the
routing", passed, because silence has not moved either.

- *The fix.* The fixture leaves the old microphone by way of the tone, so its
  release finds its own entry.
- *The check.* It now requires a level before it believes a stillness.
- *Why the page is fine.* In the page there is never a second entry under one
  key: a second open of the same device joins the first entry, and the count
  goes to two.

The general point: a test fixture that reaches into the page's caches can
break the page's own bookkeeping, and the result looks like the code under
test.

**Two of the insert's mutants survived a passing test, for reasons worth
knowing.**

- *Settings sent while it runs.* With the post from the Plane section taken
  out, the kaleidoscope check still passed. It turned the mirror off and the
  kaleidoscope on, and the first of those dropped the node, whose rebuild was
  handed the new settings at construction. So a change was never sent to a
  running node at all. The check that holds it now changes the mirror from
  both axes to X alone, which keeps the node up throughout.
- *The mono lanes.* With the refit taken out, the lane check still passed. It
  read the source's `channels`, a getter over the insert that is right by
  construction; the refit exists for the lane rows under *Lanes*, which
  nothing read. `state.channels` could not show it either, because the page
  keeps at least two channel records whatever the source. The check counts
  the rows now.

Both are the same mistake: a check that reads the thing the code is *given*
rather than the thing the code *makes*.

**The worklet harness kept the last processor a module registered.** That
was the generator until S1 put the effects processor in the same module,
after it. From then on the harness built the effects processor, handed it
the generator's settings, and every generator check in `worklettest.py` read
silence. It was caught only because those checks were already written
against silence. The harness keeps them by name now, runs the generator as
before, and gives the effects processor checks of its own: an exact copy with
nothing on, a mono input as two identical halves, a mirror that is |x| sample
for sample, and silence in when nothing is connected.

**Presets for playing, and presets for what you play.** Four sections were
added once live inputs could take effects (S1), because most of the library
was about the generator on its own. *Poly keys*, *Split and layer* and
*Hands on the sound* each route something a keyboard does onto the voice:
how hard a key is struck, how many notes are held, how far apart and how
high, the envelope, the mod wheel, the pedal. *Live effects* puts the plane
and the echoes on a microphone, a line input or a file.

- *Why a routing the page cannot resolve is a risk here.* The matrix keeps a
  routing whose source is not registered, so a preset loaded before the
  keyboard comes alive when it does. The same rule keeps a misspelt source
  forever, silently. `performtest.py` plays a wide chord, struck hard, under
  the pedal with the wheel up, and requires every routing in these sections
  to compile, to be at rest before and to move when played. Its null is a
  misspelt source put through the same measurement.
- *What the first draft got wrong.* Four of the five split and layer presets
  routed nothing a hand moves; each has a routing now. Layer B cannot draw
  fewer than two notes, so a draw count of one came back as two; that preset
  draws B's top two. And *Ghost echoes* promised figures mirrored across the
  diagonal, which a mono input cannot give: ping-pong swaps the sides, and a
  mono input's sides are the same. Its line now says so.
- *The echo's level and time became destinations afterwards*, below, and
  *Pedal echoes*, *Stretched echoes*, *Echoes that come and go* and *Tape
  wobble* use them.

**The echo's level and time are destinations; its feedback is not.** A
routing on the level, `gen.echo`, is half the slider's travel either way, and
it turns the delay on with the slider at nought, as a routing on the twist
does. A routing on the time, `gen.echoTime`, is an octave either way at full
depth: half and double, which on a synced delay is the note value below and
above. The read position still glides over 50 ms, so a slow source bends
the repeats' pitch like tape and a fast one is smoothed to the glide.

- *The line keeps running while a routing holds the level at nought.* A delay
  that stopped writing at nought would, when a pedal brought the level back
  up, repeat whatever it held when it last stopped. `timetest.py` holds the
  level at nought through a burst, brings it up after, and requires the
  repeat of the burst.
- *Each is checked against its slider, sample for sample.* A held source at
  full depth on the level is the slider at 0.5, and on the time 100 ms
  becomes exactly 200 and 50. The difference is nought, not small.
- *A routing on the level counts as wanting the live insert*, as one on the
  twist does, and the worklet harness requires an impulse to repeat from a
  routing alone.
- *The slider shows the synced time while the delay is synced.* It used to
  keep showing the free time under it, which did not matter until a lane was
  drawn from it: a lane around 375 ms on a delay using 500 would have been a
  picture of nothing.

`timetest.py` had a check that no delay, chorus or feedback setting was a
destination, and it failed the moment these existed. That check went further
than the decision it cited: S4 keeps *feedback* off the matrix, because a
coefficient a source could hold near one is a loop inside the loop, and says
nothing against the level or the time. It now requires the echo's level and
time to be the only time destinations, so feedback or the chorus arriving
there would still fail it.

**The sound as sources (J1).** Eight sources in a *Hearing* family: Pitch,
Brightness, the four bands of the band split, Width and Flux. They read the
signal, as Level does, over a 93 ms window of their own; on a timebase of a
millisecond a division the frame itself is 441 samples, which holds no bass
at all. Each is checked in `hearingtest.py` against a fixture with a known
answer: 440 and 110 Hz read their octaves to a hundredth of a semitone, a
60 Hz sine fills the Bass band at its own level and leaves the rest empty,
width reads one, minus one and nought for mono, inverted and a fifth apart.

- *A note that stops dead read half a semitone flat on its way out.* For a
  few frames the window is half tone and half silence, and the estimator read
  that off-pitch while passing its own confidence gate. Pitch is now measured
  only when both halves of the window carry energy within a factor of two of
  each other; otherwise it holds. The attack of a note is the same problem
  the other way round and is held the same way.
- *Flux counts rising energy only*, so a note ending is not an event. The
  first check of that failed at 0.30, and the page was right: the fixture
  cut its tone off in one sample, which is a click, broadband and a genuine
  rise. With an 80 ms release, which is how notes end, it peaks at 0.07.
- *Hearing the generator is a loop.* They take the picture's reach and join
  `LOOP_TOTAL`. The answer is a getter, not a copy, because it depends on what
  is playing now, and the page recompiles the routes when it flips.
  `Object.assign` of a getter copies its value once, which would have frozen
  the answer at load. The Level source predates this and is not treated so.
  In a rack, the lane that counts is the trigger lane, the one these read;
  see J2 below for why the first version, which counted any rack with a
  generator in it, was wrong.
- *A reach that varies must not be clamped in storage.* The page stores a
  routing's amount clamped to its source's reach, so the depth control shows
  what happens. For these that lost the amount for good: `presettest.py`
  loads every preset on the tone, where *Brightness swirls it* is a loop, and
  its 0.6 was stored as 0.5, and stayed 0.5 on the microphone it was written
  for. Sources marked `reachVaries` keep what was asked and are clamped only
  where applied, and the depth control shows the applied amount instead of
  the stored one, which comes to the same thing for every other source.
- *The Sources tab had no room for them.* Eight more chips made it scroll,
  41 px on the tone and 73 with a rack of six, where the Bench is shorter. The
  tab's chips are now tighter than the rail's, which are dragged and keep
  their size; the empty families' hints are one line each; the note under the
  grid is two lines. With a rack of six it fits with nothing to spare, so the
  next family added here will need another answer, probably a second column.

**Events, and the sound striking the drawings (S3 and J2).** Some sources are
moments, not values: *Onset* fires when a note or a hit begins. An event
source reaches only a destination that is struck - *Swing again* on the
harmonograph, *Kick* on a solid - and no value reaches those. `routingAllowed`
says so in one place, so the editor never offers the pairing and a dropped
chip makes no routing. A routing fires once per new count its source
reaches, never on the count it found when it was made: loading a preset is
not a hit.

- *Every staccato note was two onsets.* Eight strikes counted sixteen. Each
  note was cut off in one sample, and a cut-off is a click: broadband, a real
  rise in flux, and past the threshold. Onset now also requires the energy to
  be rising, the newer half of the window louder than the older, which a
  cut-off never is. The same rule would have been wrong for flux, which is
  a measure, not an event, and it was left alone there.
- *The gap could not be tested by playing.* Struck every 40 ms, hysteresis
  smeared the strikes into two onsets in two seconds, so a check against the
  80 ms gap passed whatever the gap was. The check feeds the detector a flux
  that flickers every millisecond instead, and requires at least four
  onsets, so a detector that never fired cannot pass it either.
- *Hysteresis survived the first mutation pass for the same reason.* Played
  notes let the flux fall fast enough that the gap alone gave one onset an
  attack. It matters on a swell, a flux held high for longer than the gap,
  so the check holds one high for 400 ms and requires one onset, then a
  second once it has fallen below the re-arming level and risen again.
- *An onset hearing the generator it would strike is refused.* The strike
  is heard as the next onset, and the gap would only set how fast it
  stuttered; a continuous loop has `LOOP_TOTAL`, an event loop has nothing.
  Which lane counts is the trigger lane. J1 first counted any rack with a
  generator in it as hearing the generator, which would have refused an
  onset from a microphone lane playing beside the generator - the one case
  J2 exists for.
- *Energy in keeps the closed form for its absence.* With no drive the
  harmonograph's envelope is `exp(-decay t)` as it always was; with one, it
  is integrated, and `swing` is kept equal to the time the plain decay would
  have taken to reach it, so a drive that stops hands back without a step.
  The first draft of that check wanted 0.52 and the clock alone gave 0.14.
- *The Sources tab again.* Onset's chip wrapped a row and put a rack of six
  11 px over. The gaps between families went from ten pixels to eight, and
  the names' from six to four. It fits with nothing to spare.

**Live audio into the generator (J3).** The generator's worklet now has an
input, fed from the live device. *FM* makes the input a factor on the trace's
rate, *Ride* scales the pair by it, and *Clock* takes the trace to the input's
own phase. Each is held exactly in `inputtest.py`: a steady quarter at full
depth draws what twice the rate draws, a ride is the plain output times
1 + 2 depth x to float precision, and a 40 Hz figure clocked by 100 Hz
repeats every 441 samples to nought.

- *Why the tone and not a rack.* A rack would have put the input and the
  generator in one context for free, but a rack's generator lane is one
  channel, and a figure needs two: the figure the input was meant to move
  would not be there. The tone source opens the live stream in its own
  context instead, sharing it with any microphone source by the same count.
- *Why only while heard.* The input reaches the core a block at a time, in
  the worklet. The core on the main thread has no audio to be handed, so
  with the generator silent the section says so and opens nothing.
- *A clock that repeats is not a clock that restarts.* Fed a steady 100 Hz,
  a clocked waveform repeats every 441 samples whether or not each of the
  input's crossings restarts its cycle, since its frequency is the input's
  exactly. What the restart buys is alignment, so the check is that a
  clocked sine rises through nought where the input does, to a sample.
- *The stream cache's size is not a count of streams.* One stream is filed
  under the empty key and under the name the browser gives the device, so
  `liveStreams.size` reads two for one open stream. The checks count
  distinct entries.
- *The hearing sources were too expensive on a slower machine.* On a
  container about 1.7 times slower they cost 2.0 to 2.6 ms a frame, and four
  fifths of it was the pitch estimator. It now runs every other frame and
  sets a target, and the slew moves toward it every frame. The first try
  moved the value itself every other frame, twice as far each time: the same
  glide on average, and a thirty-hertz staircase that the continuity check
  read as a slope of eight a second against a limit of four. It costs 1.3 to
  1.4 ms now.
- *The photocell grid's cost check fails on that machine too*, at a median
  of 1.0 to 1.1 ms against a limit of "under one", and it fails the same way
  on the commit before any of this. It is left as it is: it is that
  feature's budget, and the reading is at the clock's 0.1 ms resolution.

**The picture as a score, and MIDI out (K3, K4).** The phosphor grid the
photocell reads is also a graphical score: a playhead crosses its columns at
the tempo and plays the brightest rows as notes of the page's key. The notes
are struck in a voice of their own, heard and never drawn, and go out as MIDI
with the crossings' notes if a port is chosen.

- *A pure function for the column.* `scoreColumn(grid, n, col, pitches,
  voices)` takes a grid it is handed, so `scoretest.py` checks it on grids
  made to answer: a single lit row is one note, a diagonal climbs every note
  of the range in order, and in D dorian nothing outside D dorian.
- *The playhead is ticked with times, not frames.* `scoreTick(now)` is called
  each frame with the clock, and the test calls it with a second of
  synthetic times, synchronously, so no real frame can step it in between:
  nine steps at 120 BPM in semiquavers, five at 60. A separate check ticks
  the box on the page and lets real frames play it.
- *Only the newest step due is played.* A slow frame could owe two steps;
  playing both would be a flam, a note a frame late is only late.
- *A note-off is never rate-limited.* Note-ons past forty a second are
  dropped. Dropping a note-off would leave a note sounding on the synth until
  someone found its panic button.
- *A crossing is a count that went up.* The crossings' counts reset to
  nought with a new generator, and "changed" would have sent a note for it.
- *The first check of the note order was wrong, not the page.* Two identical
  note-on messages made `list.index` find the first for both, so the test
  said the note-off came after the second note-on when it came before. It
  compares the whole sequence now.
- *Two checks passed a mutant because they agreed with themselves.* The D
  dorian check compared the score's notes with a list the same function had
  made, so a key that was ignored matched itself; it compares with the
  scale written out now. And a single lit row plays the same note every
  step, where a note-on for a note already sounding ends it first anyway, so
  nothing needed the step's own note-off; a check of two alternating rows,
  whose notes differ, does.

**The arpeggiator, and thresholds (K5, K1).** Hold a chord and the arpeggiator
plays it a note at a time at the tempo; a Threshold turns any value into an
event that can strike *Swing again*, *Kick* or the new *Pluck*.

- *The generator is shown the step; the stack stays your hands.* Everything
  that reads the held notes - the notes sources, the pedal, the keys on the
  screen - still reads the chord. `arpApply` swaps the step in for as long as
  it takes to apply it and puts the stack back, and the chord's own
  bookkeeping (`midiApplyPoly`, reached from `syncPoly`) is routed through
  the arpeggiator too, or a mode change would hand the generator the whole
  chord between steps. That route survived the first mutation pass, because
  no check changed the layers or the mode mid-arpeggio; one does now.
- *The first step waits for the chord.* Struck on the first key down, C E G
  played "down" came out C, E, C, G: G landed eight milliseconds after C and
  the first step had gone. It waits 25 ms, and a timer strikes it rather than
  the next frame.
- *A 120 BPM check cannot see a tempo that is ignored*, since 120 is also
  the page's default; the arpeggiator is checked at 90 as well.
- *A synthetic clock left in the page is a trap for the next check.* The
  threshold's gap was checked on times a million milliseconds on, and the
  check after it, on the real clock, saw nothing fire for a thousand
  seconds. It resets the time of the last firing first.
- *The Sources tab held its ninth chip in a row by seven pixels.* The
  Threshold wrapped Level, Envelope and itself onto two rows, and a rack of
  six went sixteen pixels over; the tab's chips now have seven pixels a side,
  not nine, and the note under the grid moved to the detail column.
- *Pluck sounds only where the generator is.* On a microphone alone there is
  no score voice to strike, and a pluck is MIDI out only.

**Record (Stage L).** A clip of the screen and what it sounds like: Record
along the top, and the finished clip under a Clip button beside it, with a
preview, Save and Discard. *Cut in P5 of making-it-one-instrument.md*, with
`recordtest.py` and every source's `unheard`: in a music program the host
records. What follows is the history of how it worked.

- *The picture is one canvas, and that is why this was simple.* The
  graticule, the trace, the phosphor and the score's playhead are all
  painted into `#trace`, so its `captureStream` is the screen, persistence
  included. The panes beside it and the photocell's reticle, which is laid
  over the canvas rather than painted into it, are not in the clip.
- *The sound is what the speakers play, plus a live input they do not.* This
  could have gone the other way. A microphone is drawn and never heard, so a
  clip of the speakers alone would be a clip of somebody playing with no
  sound; each source that draws an input and sends it nowhere says so with
  `unheard`, and the recorder takes that too. Monitored, it is taken once,
  through the speakers. The cost: a microphone in a room where the speakers
  play a backing track records that track a second time, late. Headphones
  avoid it. A silent generator is not recorded, because its sound is a
  switch the player has left off, and the clip's note says what puts it in.
- *Mixed in the recorder's own context.* The speakers are fed from a context
  per source - the tone keeps one, each file or rack makes its own - and the
  source can change while the clip runs. Each tap crosses over as a
  `MediaStream`, which costs a few tens of milliseconds, so the sound in a
  clip trails its picture by that much. The taps follow what is sounding
  once a frame, by node rather than by chain, so a chain rebuilt in the same
  context is a new tap and not a stale one.
- *Chrome's webm has no length.* A recorder writes the header before it
  knows, so the file says nothing, and a player shows no duration and will
  not seek - most of what anyone does with a clip they have been sent.
  `webmWithDuration` finds the Segment's Info and rebuilds it with a Duration
  after what it held. It refuses, rather than handles, the two cases where
  something else would move: a Segment of known size, and a SeekHead. Chrome
  writes neither while it streams.
- *The first picture check could not tell the screen from its mirror image.*
  A mean difference over every pixel came out 4.3 against 6.8, because the
  graticule and the paper are their own mirror images and there is far more
  of them than of trace. It judges only the pixels where the screen and its
  mirror disagree now. And even then a running scope read 78 per cent,
  because the trace moved between the clip's last frame and the moment the
  canvas was read; the check records a stopped scope.
- *The monitored input is louder in the clip than the unmonitored one*, 0.63
  against 0.50: the speakers' limiter is a `DynamicsCompressor`, and Chrome
  gives it make-up gain. The check that it is taken once, not twice, is
  drawn between those and the 1.1 that twice would be.
- *The mutation pass found one tap nobody checked the removal of.* Leaving
  a no-longer-wanted tap in place changed nothing any check could hear,
  because a dropped chain or a closed context goes silent by itself. The
  one tap that keeps sounding is a microphone's own when monitoring is
  switched on mid-clip: kept, the second half carries the input twice, 1.0
  against 0.61. A check does that now; 18 of 18 mutants are killed.

**Macros and the morph (Stage L).** Four knobs of your own, each a source you
can name and point at as many controls as you like; and a fader between two
stored sets of sliders, which is itself a destination, so a macro or an
oscillator can move the whole sound.

- *The morph's ends are the sliders, not setups.* The plan said two setup
  codes and a crossfader, and loading a setup is `restore`: it rebuilds
  panels, restarts the harmonograph's swing and re-applies the notes under
  your hands. Sixty of those a second under a modulated fader would be a
  stutter. A slider already has a path built to be driven at pointer rate -
  its own input handler - so the fader writes the blend into each slider that
  differs and fires that. The costs, each said where a reader meets it: menus
  and switches are not morphed; a slider moved by hand keeps its value until
  the fader moves again; with layer B on the panel, the voice's sliders are
  B's.
- *Only when the fader moves.* Applied every frame, a morph at rest would
  take back every slider the hand touched; it compares where it stands with
  where it last applied.
- *Storing an end puts the fader at that end.* Otherwise storing B with the
  fader at nought would put every slider back to A on the next frame.
- *Frequency is blended geometrically.* The slider is in hertz; halfway
  between 220 and 880 is 440, an octave from each, and a straight line would
  have said 550. Everything else is already in the units its law wants.
- *Some sliders are never stored.* Where a file is up to, the macro knobs (a
  macro on the fader and the fader on the macro would be a loop), the fader
  itself, the on-screen keys' strike, and the rack's alignment, which is a
  measurement of your equipment rather than part of a sound.
- *A code stores differences.* Both ends in full came to 2.9 KB for a morph
  of two sliders. A is stored against each slider's value in the page as
  written, which nothing at run time changes, and B against A: 656
  characters, and nothing lost. A leading `=` marks an end as stored, since an
  A with every slider at its default differs from nothing.
- *Where they live, and what moved for them.* Play was the first home, and
  put a harmonograph 6 px over, a wireframe 30 and a rack of six 49. Sources
  is where a macro is patched, so they went there - and a row of four macro
  chips in its grid put a rack of six 21 px over, so the Macros section is
  their chips instead: touching a knob or a name chooses that macro.
  Crossings made the room by moving off Sources. Picture, beside the Score,
  was tried first and fitted a rack of six by nought to four pixels depending
  on where the section sat in the page, which the next section would break;
  it is on Effects, which has forty to spare.
- *A check that could not fail.* "The generator hears it" first compared the
  amplitude with itself times nought; it compares with 0.78 now.
- *The mutation pass found a fixture that could not show a wrong reference.*
  Storing B against the defaults and reading it back against A came out
  the same, because every slider A had moved, B had moved too. What tells
  them apart is a slider A moved off its default and B left on it; the check
  stores the phase at 45 in A and 90 in B now. 20 of 20 killed.
- *The first draft of this test overwrote another.* It was written as
  `morphtest.py`, which is the shape morph's - sine through square - and the
  write replaced it without a word, leaving `run.py` running the new one
  twice under the same name and the shape morph not at all. It is
  `macrotest.py`. Before writing a test file, look for one by that name.
- *The fader's position is `state.morphPos`.* It began on the morph's own
  object, and `modtest.py`'s check that every destination's control drives
  something - which looks for a change in `state` - found it inert. It was
  not wired wrongly, but its base was the one destination base kept
  outside `state`, where the others (`state.rotate`, `state.lagMs`) live.

**More figures and solids (Stage L).** A polygon and Temple Fay's butterfly
among the figures; the dodecahedron, the icosahedron, a torus and a
Lissajous knot among the solids.

- *The routes are built now, not written out.* The first three solids'
  routes were tables, and the comment above them promised a rewrite if the
  list grew. `eulerRoute` pairs the odd corners along single edges, doubles
  those edges and walks the result with Hierholzer's algorithm. That is not
  the general T-join, which may double a path between a pair; it is optimal
  wherever a perfect matching of the odd corners exists among the edges,
  since no closed route can retrace fewer edges than half the odd corners,
  and it throws where there is none rather than drawing a solid short of an
  edge. The dodecahedron doubles ten edges and the icosahedron six; the
  torus, all of whose corners meet four edges, and the knot, one closed
  line, double none.
- *The knot is a solid.* The plan put it with the figures, but a knot is
  three-dimensional, and a figure is x and y alone; as a solid it turns, and
  the perspective shows which strand passes over which.
- *The butterfly closes exactly.* Its last term is sin(th / 12) to the
  fifth, nought at both ends of twelve half-turns. It is scaled by its
  measured extent, and the first divisor, 2.906, left its widest point a
  ten-thousandth past full scale; it is 2.907, and the check requires every
  point inside.
- *A figure check that could not see a misspelling.* The worklet harness
  checked each figure was finite and loud, and every figure peaks at the same
  amplitude - while a name `figureAt` does not know falls through to the
  circle. Figures carry a fingerprint now, as the solids already did.
- *And the same mistake again, on the page.* The first check that each new
  solid draws its own picture compared windows of a spinning solid, so two
  looks at the cube differed as much as two solids did, and a misspelt solid
  that kept the cube passed. The solid is held still and measured over
  exactly four laps, and the cube measured twice must agree with itself.
- *Aliasing, measured.* The butterfly at 200 Hz is -96.7 dB, a smooth curve
  with nothing to fold; the torus and the knot at 40 Hz are about -52.5,
  better than the cube's corners. Each is held to its kind's existing floor.
- *The mutation pass found the knot was any knot.* A knot of other
  frequencies was still a closed loop of 210 edges with a picture of its
  own; the check computes the (3, 2, 7) curve independently now and holds
  every point to it. 14 of 14 killed.

**Text and imported drawings (Stage L).** Two more figures: *Text*, a word
of up to twenty-four characters in single strokes, and *SVG path*, a
path's `d` pasted in or read from a file.

- *A font drawn for the page, not Hershey's.* The plan named Hershey's
  single-stroke fonts, and their data was not to hand; this is one in their
  spirit, every glyph a few strokes on a grid four wide and six tall, round
  letters as octagons. Capitals, digits and a little punctuation; lower case
  is drawn as capitals, anything else as a space.
- *The beam travels between strokes; it does not jump.* A pen lifts and a
  beam cannot, so between strokes it moves at eight times its drawing speed
  and back to the start at the end of the lap. A jump would be a step in
  the signal every lap. The cost is that the travel is drawn, faintly, and
  builds into lines between letters at long persistence; a real scope would
  blank the beam, and a pair of audio channels has no third to blank with.
  Measured, it costs little: a word at 40 Hz is -89 dB, and at 200 -62,
  which is held to the solids' floor because a word turns forty corners a
  lap to a star's five.
- *The points travel as plain arrays.* The worklet's first settings are
  copied through JSON, which turns a typed array into an object of numbered
  keys, so the compiled drawing is `{ xy, at }` of ordinary arrays - which
  survive both that and `postMessage`.
- *The path reader is a cursor over the text, not a split.* The grammar
  allows "1.5.5" for two numbers and an arc's two flags written "011", and
  a split on spaces reads each as one number. Every command is read, arcs by
  the specification's own endpoint-to-centre conversion; what cannot be read
  is refused with the reason, and the last drawing stays.
- *A file is read by the browser's parser and never shown.* An SVG can carry
  script; `DOMParser` never runs it and nothing puts the file into the page.
  Only `path` elements are read, all of them, as one drawing.
- *The first checks of the traversal had my arithmetic wrong, not the
  page's.* The expected lap fractions used a travel of the square root of
  two where the travel back was a unit; the arc's middle was asked to stand
  past 0.5 when a half circle scaled to fit stands at exactly 0.475; and a
  path's point count was remembered from another path. Each is written out
  from the geometry now, and the arc's check also says which side a sweep of
  one takes.
- *The mutation pass left six of twenty-six, and three were fixtures that
  could not show the effect* - the rule this file keeps relearning. A cubic
  whose first control point sat at x = 0, so a wrong coefficient on it
  multiplied nothing; a smooth quadratic checked for symmetry, which
  survives re-centring whether or not the second hump is right; and a
  relative `v` taken at y = 0, where relative and absolute are the same
  point. Each is now a fixture off zero held to exact values. The other
  three were untested paths - a relative move's further pairs, radii too
  small to reach their end, and a new generator built from the panel - and
  have checks of their own. 26 of 26.
- *A number after a Z hung the page, and every check passed.* Z takes no
  numbers, so the reader left the cursor where it was and read the same
  number as another Z, for ever: "M0 0 L1 1 Z 5" froze the tab, whether
  pasted or in a setup code someone shared. Found by reading the reader
  while porting it to the C++ core, not by any check - none had a number
  after a Z, because the paths written for the checks were well formed and a
  path that is not is what a reader is for. A Z with a number after it is
  refused now, and the check runs the reader in a worker with a time limit,
  so a reader that hangs again fails the check instead of hanging the
  suite. The rule for a cursor over text: every way round the loop moves the
  cursor, or ends it.

**Your drawing (Stage L).** A figure drawn with the pointer on the X–Y
screen: press *On the screen* under Draw and draw; each lift starts
another stroke, and the beam retraces the lot.

- *It lands where it was drawn.* Each point goes back through the
  screen's own mapping - zoom, full scale, offset, the rotation - and is
  divided by the generator's amplitude, so the drawing is kept in the
  figure's units and the beam retraces it under the pointer; the check
  sends every stored point forward again and finds it within half a
  pixel, turned and zoomed as well as plain. What is not undone: the
  plane and the echo, which act on the figure after it is drawn.
- *While drawing, the pointer draws.* A capture-phase handler on the
  screen takes the pointer before the measuring cursors' own, which wait;
  drawing is only on while the figure is Your drawing and the screen is
  X–Y, and choosing another figure turns it off.
- *A pen with a step and a limit.* A move shorter than a hundredth of the
  figure's half-width adds nothing, so a steady hand does not become
  thousands of points; a tap is not a stroke; and three thousand points is
  the most. One short of it, a drawing stays one short: no stroke fits in
  one point.
- *A fix that was not one.* The first check of the limit expected a
  drawing one point short to reach it, failed, and I changed the page so a
  stroke would not start without room for two. The mutation pass then
  showed the old line surviving: both end one short and say they are full,
  because nothing can reach the limit from there. The change was reverted
  and the check corrected; the bug was in my expectation.
- *The landing checks were blind at the identity, three times over.* At an
  amplitude of one, an offset of nought and a full scale of nought
  decibels, a mapping that forgot any of them lands under the pointer all
  the same, and the mutation pass showed the offset and the gain surviving
  just so. The checks run at 0.8 and 1.2, with offsets and full scales off
  nought in the turned case.
- *One equivalent mutant.* Drawing stops the pointer twice - its press, so
  the measuring cursors never take it, and every move, so they could not
  move if they had. Either alone holds the cursors still, so removing the
  first changes nothing a test can see; both stay, since a future press on
  the screen would need the first. Of eighteen mutants, one became the
  page's own code when the limit change was reverted, and one is that
  equivalent; the other sixteen are killed.
- *Points are kept to a ten-thousandth.* A thousandth made shorter codes
  and was a pixel and more once the screen was zoomed in at a low full
  scale, some 1700 pixels to the unit; the turned check found a drawing
  0.9 px off its line, against a limit of one. It is 0.1 now.

**A second generator (Stage L).** The plan's "second generator lane": a
figure beside the first, drawn on lanes three and four, that can modulate
the first at audio rate. Under Input into the generator, *From: A second
generator*, with its figure and its rate.

- *Built on two things already here.* The tone source has kept four
  channels since Stage F, and offers three and four as a second figure
  when layer B is drawn; and J3 made the generator take an input, a sample
  at a time, through FM, Ride and Clock. The second generator writes its
  pair where layer B's picture goes and its X where the live input's
  samples go, so the modulation is J3's and needed nothing new.
- *What it is not, said where you meet it.* It modulates the first and not
  the other way round; it is drawn and heard only in what it does to the
  first; a split or layered keyboard takes lanes three and four when it
  plays, and the note under the title says so; and it is on the test tone
  only, since a rack's generator lane is one channel - off the tone its
  rows are hidden. It needs no device and no worklet, so unlike a live
  input it works whether or not the generator is heard.
- *No size control, for room.* With its rows open the Input section put the
  Effects tab 12 px over; shortening the note was not enough, and the size
  row went - Depth already sets how hard it pushes, so its size only set how
  big it was drawn, and it is drawn at a half. The tab has 17 px to spare
  with the rows open, and the Bench is shorter then, since four lanes need
  more room above it.
- *The checks are against references built in the test,* not against the
  page: the second generator is its figure sample for sample, FM runs the
  first's trace at its rate times (1 + 4 depth x), a ride scales each sample
  by (1 + 2 depth x), and a clock holds the first still every 441 samples at
  100 Hz. The first check of the layers set their switch on a figure with no
  keyboard - where the layers are rightly off, and the second generator
  rightly kept its lanes; it sets up real layers now.
- *The mutation pass left three of sixteen,* all paths nothing tried: a
  device opened while heard, a new generator built from the panel, and the
  rate slider reaching the core. Each has a check seen to fail on its
  mutant; 16 of 16.

**A drawn cycle (G2).** *Drawn cycle* on the Shape menu: one period drawn
with the pointer in a pane on the Shape tab, played as a wave and shown as
the trace.

- *256 points, not the plan's 2048.* A pane some 250 pixels wide cannot
  draw more, and 2048 points of a 256-point drawing are its 256 with
  interpolation between. So it holds 127 harmonics: a sharp drawing is
  rounded at the bottom of the keyboard, and at 110 Hz its top harmonic is
  14 kHz. The tables it plays from are 2048 points each, so reading between
  their points is inaudible.
- *Band-limited by resynthesis, not by correction.* The drawing's harmonics
  are measured once, when a stroke ends, and eight tables are built - all
  the harmonics, then half, a quarter, down to the fundamental. The note
  reads the richest with nothing over Nyquist and crossfades towards the
  next as it climbs, moving over entirely by the time its top harmonic
  would reach Nyquist, so a slide has no step. Measured, a drawn square
  folds back at -99 dB at 440, 2000 and 4000 Hz, against -17 to -37 for the
  richest table read everywhere; that is better than the corrected square,
  because nothing is left to correct. Every table is scaled by the richest
  one's peak, so a note keeps its level as it climbs into sparser ones.
- *Built on the main thread and sent.* A few milliseconds of building in a
  worklet whose block is three would be a gap in the sound; so the tables
  travel, as plain arrays for the worklet's JSON-copied first settings.
- *One drawn cycle for the page.* Layer B plays layer A's.
- *The pane only when chosen.* The Shape tab has a dozen pixels to spare
  with a rack of six, and a pane nobody was using would take more; with it
  showing, the tallest column is 410 of 427.
- *The worklet's shape check could not see a missing branch.* It asked
  each shape to be finite and loud, and a drawn cycle falling through to
  the default is a sine at the same peak; the shapes carry a fingerprint
  now.
- *A threshold I guessed.* Smooth was first held to cutting the largest
  step below six tenths, and a drawn edge the mouse had already put a point
  in the middle of fell only to 0.62. It is held to its rule instead: each
  point becomes (left + 2 itself + right) / 4.
- *The mutation pass left two of sixteen,* both untested paths: layer B's
  drawn cycle and a new generator built from the panel. A third was killed
  only by a crash - a code that decoded to nothing threw inside the check -
  which now fails by name. 16 of 16.

**Grab a cycle (G2).** *Grab* on the drawn cycle's pane: one cycle of what is
playing becomes the drawn cycle, to play under the keyboard or to edit.

- *The period is the held note's.* With a key held it is known, not
  estimated; without one the scope's measured pitch stands in, and the
  reading beside the button says which - *220.0 Hz, key held* or *220.0 Hz,
  measured*. The test holds B flat over an A and gets a visibly worse cycle,
  which is how it knows the note is what is used, and not a measure that
  happened to agree.
- *Which lane.* The trigger lane - except in a rack whose trigger is on the
  generator, which is where a rack's trigger starts: pressing Grab there
  first took the generator's own output back into itself. It now looks past
  the generator to the first other lane with sound in it. With the tone
  alone there is no other lane, and Grab takes the generator's own output,
  effects and all, which is resampling and worth having.
- *A reading, not a note.* The first version said what it had done in a
  `.menu-note`, and notes are hidden on the Bench by design, so it never
  showed. A few words beside the button, the sentence in its tooltip.
- *The crossing is found in the average, and in its first eight harmonics.*
  Taken from the raw input, a third of grabs of a noisy lane came back half a
  cycle out, since noise puts little upward crossings wherever the wave
  passes near nought. Taken as the steepest crossing of the four-cycle
  average, one grab in twelve still did: noise left in the average is rough
  from point to point, and a wiggle can be steeper than the real crossing.
  The steepest crossing of eight harmonics has no wiggles; the average's own
  crossing nearest to it is where the cycle starts, and a second pass
  averages from that exact place in the input rather than turning the 256
  points, which would smooth them. Turning a cycle does not change its
  sound, so none of this was audible - only drawn wrong.
- *A fixture has to be able to show each step.* A clean tone of three
  harmonics could not show the averaging (one cycle of it is as good as
  four), nor the step from eight harmonics to the wave's own crossing (eight
  harmonics were the whole wave). So a noisy copy, judged on its mean error
  over twelve grabs - 0.026 against one cycle's 0.056 - and a twelfth
  harmonic, which moves the eight's crossing 0.8 of a point off the wave's.
  And the silent lane sits between the generator and the tone, or looking
  past the generator without asking whether a lane had sound passed too.
- *Checked against a comparison that could not see the start.* The first
  version of the test turned the expected cycle through its 256 points and
  kept the best; the true start falls between points, which alone was 0.0125
  of error - more than Grab got wrong - and hid where it started. The
  expected cycle now starts at its own crossing, found by bisection, and is
  compared point for point: 0.0014.
- *A threshold held by a fixture that could not reach it.* The flat refusal
  is a ten-thousandth, not exactly nought, and a steady level averaged to
  exactly nought, so the mutation pass could not tell them apart. The level
  lane has a ripple of two bits now, which exactly-nought would blow up to
  full scale.
- *Grab reads the scope's quarter-second.* So it will not grab below about
  8 Hz, and says *too low*.
- *The mutation pass left three of thirty-two.* The flat threshold, above;
  and two in choosing the crossing that timed grabs could not reach - the
  file's eight harmonics cross upward once, so *first* passed for
  *steepest*, and a crossing straddling the end of the table comes up about
  one grab in a hundred, so a distance that did not wrap round passed too.
  The choice is its own function now, `cycleCrossing`, handed a cycle that
  crosses twice and one that crosses at the end of the table. 32 of 32.

**Pulse (G1).** *Pulse* on the Shape menu, with a *Width* row shown only
while it is chosen, 5 to 95 per cent, and a *Pulse width* destination - an
oscillator on it is pulse-width modulation.

- *Its middle taken out, and scaled to the larger excursion.* A pulse with its
  DC left in holds the trace off the middle of the screen and the speaker
  cone off its rest, and one scaled to keep its step at the square's 1.8
  clips once it is narrower than a half. So the larger of its two excursions
  is the square's 0.9, and a half is the square to the last bit, band-limiting
  included. What that costs: a narrow pulse is up to 5.6 dB quieter than one
  with its DC in, so a swept width breathes in level a little as well as in
  colour.
- *The shape's own number, not a sixth argument.* `waveAt`'s fifth argument
  was the morph's position and nothing else read it; it is now the shape's
  amount, the morph's position or the pulse's width, and `shapeAmount` in the
  core says which a layer's shape wants. The two stay separate fields in the
  tone, each answering one question, and nothing through the voice's
  oscillators had to grow an argument only one shape reads.
- *Checked against the formula, not against itself.* A pulse of width w has
  its n-th harmonic in proportion to |sin(pi n w)| / n, so a quarter has no
  fourth, eighth or twelfth and a third no third or sixth; the generator's
  harmonics are held to that to 0.3 dB, and they meet it to 0.1. A square
  passes none of it at a quarter.
- *Hard sync needs the pulse's own jump.* At the wrap it rises by its step,
  which is 1.8 only at a half; given the square's, the reset was corrected
  by the wrong amount, and sync at ratio one stopped being the plain wave.
- *Layer B took a code's numbers raw.* A code with a width of 400 left A at
  95 per cent - A's values go in through the sliders, which clamp - and B at
  a width of four, since B's went straight to the generator. The check
  looked at A alone, and the fault was in the printed detail beside a pass.
  Every one of B's sliders is now held to that slider's own range, which
  fixes the morph, the envelope and the rest the same way.
- *The mutation pass left two of twenty-five.* A clamp on the pushed width
  in the core was a third clamp after `waveAt`'s and `wrapJump`'s, and it has
  gone; and the core's own starting width is only seen by a core built bare,
  as the worklet and the checks build one, so that has a check. 25 of 25.

**The noises (G1).** *White*, *Pink* and *Brown noise*, and *Stepped (S&H)*,
on the Shape menu. The supersaw the plan listed beside them is the voice's
unison on the saw, which is what a supersaw is, and is the *Supersaw* preset
rather than a second unison.

- *Made beside the voice, not in `waveAt`.* A filter and a held level have a
  memory, and `waveAt` has none; so they are made in the core, a state for
  each voice and each channel, where white noise already was. Like white
  noise they go round the voice's oscillator - FM, sync and unison mean
  nothing to them - and through its shaping and filter.
- *Pink is Kellet's filter; brown is a leaky sum with its corner at 14 Hz.*
  The usual leak, 0.98, puts the corner at 140 Hz, where half the bass
  keyboard would have heard pink. Both at an RMS of 0.28, worked out rather
  than tuned: Kellet's sum measured at 1.77 over two million samples, and a
  leaky sum's variance is g^2 (1/3) / (1 - a^2).
- *Stepped is clocked by the note.* A new level each cycle, held, so its
  spectrum has a hole at the note and every harmonic - the test's handle on
  it, since they move when the note does. Each step has the square's
  correction, which needs the step before it happens, so the next level is
  drawn a cycle early. At 4 kHz the holes stay at -59 to -73 dB; uncorrected,
  what folds back fills them to -34.
- *A check on a noise has to allow for how little of it there is.* Brown is
  nearly all below 30 Hz, so ten seconds of it are a few hundred independent
  samples, and left against right correlated at -0.07 by chance; the check
  correlates first differences, which are white. And the colours were first
  judged octave by octave to 0.4 dB, where each step is two band levels'
  difference: pink's lowest came out at -3.46 on a mutation run that had not
  touched it. They are judged by the line through all the octaves now, to
  0.2, over twenty seconds, with each octave held loosely to catch a bend.
- *Two survivors were fixtures that could not show the effect.* A right
  channel clocked by the left steps with it at a unison whatever it reads,
  so the right is a fifth up now; and at 220 Hz one uncorrected step is
  inaudible to the holes, so the chord's path is checked at 4 kHz as the
  dyad's is. 12 of 12.
- *A wait by the clock is not a wait by the follower.* The full suite with
  these checks in it failed the hearing test's band check once: a 60 Hz sine
  read 0.06 in the next band up. The followers advance by the frame's time,
  capped at 250 ms a frame, and under the suite's load frames came further
  apart than that, so the test's 1.2 s were 0.65 s of the follower's and the
  tone before had not died away. It now reads until nothing moves, and passes
  beside two other heavy checks running at once.
- *Two reads of a lane are not one instant.* The next full run failed the
  contract test's alignment check instead: a band lane shifted by the delay
  came out 0.19 off where it is exact. Those lanes read an AnalyserNode,
  which the audio thread refills on its own schedule rather than between the
  page's tasks, so two reads in one function can straddle a block - more
  often the slower the machine. The check now suspends the audio for the two
  reads. The page never needs two reads to agree, so nothing in it changed.
- *And the run after that, a third.* The live-effects check waited a fixed
  400 ms for a routing turned to nought to stop swirling the input; the page
  tells the worklet once a frame, and loaded, it was still swirling at 1.2.
  It reads until it stops now, up to four seconds - a worklet that never
  heard still fails it, which was run to be sure. Three runs, three checks,
  one cause: a wait by the wall clock for something that moves by frames. The
  wavetable's full run found a fourth, the flux's release check, which waited
  a fixed 1.2 s for the strikes before it to die away; it now waits at least
  that and then until the flux is under a hundredth, and reads the release
  at 0.04 to 0.05 alone, as before, and 0.08 loaded.

**The wavetable (G1).** *Wavetable* on the Shape menu: the drawn cycle's
bank of four, scanned by *Position*, with a slot switch on the pane.

- *A field that stopped having one answer.* The drawn cycle was one set of
  points and one set of tables; with a wavetable it is four, so it became a
  bank, with `points` now the slot being drawn - which is why drawing, Sine,
  Smooth and Grab needed no change to act on the slot chosen. Slot one is
  the drawn cycle's own, and the setup field `cycle` still means it: slots
  two to four are a new field, `cycles`, each empty while it is its default,
  so the migration is none. With the drawn cycle chosen the pane always
  draws slot one, whatever the switch was left on, since drawing a slot the
  shape does not play would change nothing you can hear.
- *The default bank is not the morph's.* Slot one's sine, then an organ's
  three partials, a saw and a pulse of a quarter: a path from pure to
  hollow. The organ and the saw share a second and a third, so the check
  tells them apart by the fourth.
- *The drawn cycle's reading lifted out.* `cycleRead` is the drawn cycle's
  table reading as a function of its own, bound into the worklet beside
  `waveAt`, and the wavetable reads two of them and mixes, as the morph mixes
  two stations. At a whole position it is that slot to the last bit.
- *Found on the way, in my own edit:* the section title holds its dots
  button, and setting the title's text for *Wavetable* took the button
  away. The words are a span of their own now. And cycletest compared
  against the old `drawnCycle.tables`, which no longer exists - the expected
  wave fell back to a sine and read 0.91; it reads the bank's slot one now.
- *A built generator has to be handed the bank.* A rack's lane or a new tone
  is built from the panel, and without the bank it plays a sine until
  someone draws; the check reads the lane's bank as well as its position,
  which is set off its default first so the default could not pass for it.

**The rest of J2.** A dyad closes a rose, a solid's three spins are
destinations, and the drawings are sources.

- *The rose never precessed.* Its comment said a fractional k made it
  precess, and its angle was taken from the figure's phase, which goes back
  to nought every turn - so a rose of k = 3/2 drew half of itself and jumped.
  The core keeps whole turns for the rose now, wrapped at 10080, a multiple
  of every just ratio's denominator including the tritone's 32, so a just
  rose closes where it should and never meets the wrap; a tempered one jumps
  once in that many turns, four minutes at 40 Hz. With that, a dyad's p/q is
  the rose's k and consonance closes it, as it closes a Lissajous: the ratio
  is `intervalRatio`, the same number the X-Y figure is drawn at.
- *Bands onto the spins is a routing.* The plan asked for the bands on the
  three spin axes; the three axes became destinations and the bands - or an
  oscillator, or the pedal - reach them by the matrix, rather than a mode
  that hard-wired one pairing.
- *The drawings' readings come back with the samples,* as the envelope's
  do: the worklet posts them with each batch, and the page's core answers
  while the generator is not heard. The turns are the sine of each angle,
  since an angle wraps from a full turn to nought in one step; facing is
  cos x cos y, where the solid's forward axis points after its rotations.
  From the tone or a rack's generator lane - unlike the envelope, which is
  the tone's alone.
- *Where they sit decided what they are called.* In the signal family they
  wrapped it onto a third line and put the Sources tab over with a rack of
  six; with a keyboard as well, a fourth. Under *Picture* they take the line
  the Photocell's hint uses while it is off, which is what they are - the
  picture's own properties - and *Tilt*, *Turn* and *Roll* rather than *Turn
  X*, *Y* and *Z* keep four chips on one line.
- *Two layouts that were already over.* A rack of six put the Play tab 30 px
  over with a solid and 6 with a harmonograph before any of this: the rack's
  layout check only ever used a waveform. Frequency and Phase were shown
  where they moved nothing - Shape and Interval had been hidden for a figure
  and a solid for exactly that reason, and these two missed - and hiding them
  there made room for the spins' modulation lanes as well. The check now
  measures Play in every kind with a rack of six.
- *A limit found here, since fixed:* with a keyboard showing, a rack of six
  and the Photocell on, the Sources tab was 47 px over with a waveform. See
  *Every tab, in every combination* below.
- *And a readout that crashed.* In X-Y the readout named the drawing from
  the source's own settings, which only the tone has, so a rack whose lane
  drew a solid threw on every frame; it asks `genSettings()` now.

**Every tab, in every combination.** *No Bench tab may scroll* was measured
tab by tab, as each changed, in whatever state that change's own test set
up. A tab's height also depends on things set elsewhere - the kind of
generator, a rack or the tone, a keyboard showing, the Photocell on, knobs
learned - and nothing measured them together. `fittest.py` does now: every
tab, on the tone and on a rack of six, with and without the keyboard's and
the Photocell's sources, for each of the four kinds, and the worst of those
with a Nord's ten controllers learned - 102 cases each. It found:

- *The dealer measured every section three times too wide.* It stacks the
  sections in the first column to measure them, on the understanding that an
  empty column still takes its share; and `.bench-col:empty` was `display:
  none`, so the first column was the whole Bench, 822 px where it would be
  251. Everything that wraps measured short - the Sources grid 175 px tall
  where it was 229 dealt - and the dealer paired sections that could not fit
  together. The empty columns are kept while it measures, and the check holds
  each section's measured height to its dealt one.
- *The Sources tab did not fit a rack of six with the Photocell on* - 18 px
  over, 74 with a keyboard and a solid. The source grid was one section, 483
  px of a 427 px column at worst, and no dealing of whole sections fits one
  taller than a column; so it is two, split by what grows: the oscillators,
  the signal, the hearing and the keyboard, of known size, and *Controllers
  and picture*, which grow with every knob learned and the Photocell on, and
  have a column to themselves. That holds about twenty learned controllers
  in the worst state.
- *And the tab held more than three columns.* With the grid in two, its five
  sections could not be dealt into three columns of 427 px in any order, and
  Measure had one column in use. So *Key and tempo* and *Macros* are on
  Measure. What that costs: the tempo is a tab away from the oscillators it
  locks, and in a performance the macro knobs are a tab away from the other
  sources - Macros had already moved once for room, from Play, and it is the
  move most worth reconsidering if the Sources tab ever gains a column.

**What the voices cost (S10).** Every feature of the voice had a cost check of
its own, and each passed it: sixteen voices driven, or filtered, or through
the plane at four times, each in under half of real time. Nothing measured
them together. With everything on at once - sixteen held notes over two
layers, seven copies each, FM, sync and a sub, drive and fold at four times,
the crusher and the filter - one second of sound took 1.7 seconds of work,
which is a glitch on any machine; and a chord struck over the releases of the
last could double the voices. The plan's S10 asked for a budget "stated and
measured" and for the page to thin the unison before it drops a voice.
`budgettest.py` holds what was built:

- *A cost model, in the core.* Each voice is costed from its layer's settings,
  in units of about a millisecond of work a second of sound on the test
  container, and fitted to sixteen-voice runs of each feature alone and in
  combination. It is held there relatively: each case's measured cost over
  its modelled cost, against the median of all of them, which is the
  machine's speed and divides out. The fit came in at 0.8 to 1.2 of the
  median; the check allows half to 1.6, lopsided on purpose, because a
  feature costed dearer than it is only gives up a copy early and one costed
  cheaper is a glitch.
- *The budget is 350*, a third of real time where it was measured, and the
  worst case governed measures about 300 ms a second. It is a guess at a
  mid-range laptop rather than a measurement on one, and it is the one number
  to change if a real machine says otherwise.
- *The order things are given up in*: drive and fold's four times, for twice
  (the menu always said four was for few voices); unison, a copy at a time
  from whichever layer has more; releases in flight, oldest first; and held
  notes nobody can see - the undrawn inner voices - before drawn ones. Never
  the last voice. A note let go fades over ten milliseconds and is silent
  until its key comes up, and the readout says *voice budget:* and what it
  took.
- *No preset is touched.* Every one, under a chord of eight on each layer it
  plays, fits: the dearest, *Reese*, is 238. The budget bites extreme hand-made
  patches and chords struck over long releases, not ordinary playing.

Found on the way:

- *The caps come down on their own and go back up only when asked.* A copy
  taken away re-phases the voice's copies, which is heard as the chorus
  closing up and spreading again, so a cap that rose each time a release
  died away would re-phase a held chord for no reason anyone could hear. The
  caps rise when the chord changes or the settings asked for change, and the
  check holds both halves.
- *Reported is not the same as done.* The first test read the budget's own
  report of what it had given up. A core that reported twice and ran four
  would have passed, and the timing check could not see it - it is 13 ms a
  voice. So a chord of driven voices on one 4 kHz note, all in step, is
  measured for what it aliases to: two voices keep four times and read the
  -46 dB `drivetest.py` measures there, twelve are governed to twice and read
  its -30.
- *The crusher worked out a power a voice a sample* for a depth that never
  moves within a block; it is worked out once a block now.
- *The first preset scan passed while reading nothing.* It loaded each preset
  by its bare name, `applyPreset` wants the `b:` in front, and it measured
  the default tone 169 times - no preset governed, whatever the budget. It
  was caught by printing the dearest, which were all the same number; the
  check now also requires the scan to have seen more than six shapes.
- *A release let go is gone before it can be counted.* Counted after a whole
  block, the fade had finished and the voice had been taken out of the pool,
  so the fade check saw nothing let go and would have passed a hard cut. It
  counts inside the fade now.

**One bar for the page (S6's start and stop).** The clock had a tempo and no
place. The score counted its columns from when it was switched on, the locked
oscillators from the last tap or MIDI Start, and the arpeggiator from the
first key, so a synced sweep and the score's bars began wherever each
happened to begin, and nothing could bring them together again. A MIDI clock
set the tempo and nothing else: a sequencer's Stop was ignored, and its place
in the music was never read. There is now one bar. The score reads its
columns from it, so column nought is always a downbeat. *Start* puts the bar
back to the one and restarts the locked oscillators with it, and *Stop* holds
the bar and silences the score. A device's Start, Stop and Continue work the
same bar. `clocktest.py` holds all of it.

- *The bar is a function of the time, not a count kept by the frames.* It is
  `base` beats at `baseAt`, moving at the tempo from there, and it is
  re-based whenever the tempo changes, so it never jumps. Nothing adds up a
  frame at a time, so nothing drifts, and a check can ask where the bar is
  at any millisecond without waiting for one. A second at 120 is exactly two
  beats.
- *Under a clock it counts ticks.* Each tick is a twenty-fourth of a beat
  exactly, so 48 ticks jittered by 4 ms are still two beats; counted in time,
  the jitter would be in the position. Between ticks the bar guesses ahead
  at the clock's tempo but never past the next tick, so it cannot run ahead
  of the device and have to step back.
- *A MIDI Start waits for the first tick*, which is where MIDI puts the
  device's one: the bar is held a tick short of nought, and the first tick
  is the downbeat. A Continue goes on from where the bar stood, at the next
  tick, and restarts nothing.
- *Found while writing the checks: a clock that stops let the bar fall
  behind for good.* The first version handed a stopped clock's bar back to
  the slider from where it stood, which is at most a tick past the last one,
  so pulling the cable out left the bar half a second behind the music.
  Worse, a Start that no clock followed held the bar a tick short of the one
  forever. A bar waiting on a clock that has been silent for the timeout now
  carries on from the last tick to where the clock would have had it.
- *A tap is the one*, while the bar runs; stopped, taps set the tempo and
  start nothing.
- *The score's meaning changed*, and `scoretest.py` with it. Its checks
  restarted the score by clearing the score's own start; they now start the
  bar at their synthetic origin, and afterwards put it back on the page's
  own time, or the page's frames find a bar started a hundred seconds from
  now, which stands still until then.

What does not follow the bar, on purpose:
- *The arpeggiator* starts from your hands. Locked to the bar, its first
  note could wait most of a step, which a player hears as lag.
- *The locked oscillators* are started on the bar and run at its tempo, but
  they are not read back from it. Over a long run they can drift by as much
  as the audio clock and the page's clock disagree, which is milliseconds
  over minutes.
- *A device's song position* is not read, so a Continue from the middle of a
  song carries on from wherever this page's bar stood.
- *Setups* do not carry the transport: loading one leaves the bar playing or
  stopped as it was.
- *Nothing sends clock out.* The Nord does not follow the page's Start.

**The Sources tab, one family at a time.** The tab showed every source at
once, as a grid of chips in two sections split by what grows: about forty
chips of one weight, the family names small captions between them, and
nothing to say which of them was doing anything or on anything. Asked to look
at it, the verdict was *overwhelming*, and it was. It is three columns now,
one per section:

- *The families*, with *In use* first: every source on something now,
  whatever its family, which is what coming back to a setup asks first. The
  tab opens there when anything is patched, and on the chosen source's family
  otherwise. A family with nothing in it now is still listed, quieter, with a
  count of nought, and says how to get something when it is chosen.
- *The chosen family's sources*, as rows, each with a meter of what it is
  doing this frame and an arrow counting its destinations, so which band is
  moving or which knob is up is read at a glance.
- *The chosen source*, as before.

Choosing a family chooses its first source, so the detail is always of
something in the list beside it rather than of whatever was chosen three
families ago. A source chosen from anywhere else - a search, a chip beside
the screen - brings its family with it. The macros are a family again, as
well as knobs on Measure: there is room now.

- *The list has one height whatever the family*, 330 px, and scrolls inside
  itself past a dozen rows. With a height of its own it changed under the
  dealer every time a family was chosen, which `fittest.py`'s measured-height
  check caught; re-dealing on each click would have taken the focus off the
  button just pressed. It also means nothing on the tab jumps while you
  browse. Thirty learned controllers are thirty rows in a list that scrolls,
  and no tab does.
- *`fittest.py` measures the tab with each family on show*, since the family
  decides its height now: 221 cases each for the tone and a rack of six. Its
  dealt-height check is held to the moment of the deal - the source's detail
  changes height with the source chosen, always did, and has a column to
  itself; whether that puts the tab over is the overflow check's question,
  asked for every family.
- *The strip beside the screen listed a drawing's sources under a
  waveform* - Swing, Pendulum and the three turns, reading nought - which
  the tab had always hidden. It follows the same rule now, except for one
  still on something, which has to stay in reach to be taken off.
- *hearingtest's held-tone flux read 0.246 once*, after the fit suite, against
  0.001 on every other run. Reading a source has no side effects, so the
  tab's new meters were not it; the reading was taken after a fixed 1.5 s,
  which is less of the follower's own time - it advances by the frame - when
  frames are slow. It now waits for the flux to fall, as the release reading
  already did, never less than the 1.5 s and never more than 8.

**The preset library in three menus, and eighty more presets.** The browser
was a rail of twenty-four sections in one list and a grid of cards at their
full length, and it read as a wall. What it lacked was not presets but order,
and it mixed presets that need nothing from you with ones that are nothing
without you. The top level is now three menus, by how much your playing has
to do with a preset, and Saved:

- *Pictures and sounds*: nothing you play changes them. The shapes,
  Lissajous, drawings, solids, motion, the plane, echoes, rhythm and key,
  analysis.
- *Answering your playing*: lightly played. What a microphone or a file
  draws and does to the effects, the drawings that answer it, and the
  drawings struck from the keyboard - the plucked harmonograph, the chord's
  rose and *Play the figure* - in a *Drawings you play* section of their own.
- *Playing live*: instruments. The voices (organ, keys and leads, bass, pads,
  bells, grit), then poly keys, chords drawn, arpeggios, split, layer, hands
  on the sound, and macros.

The voices went under *Playing live* rather than *Pictures and sounds* by
choice: they sound on the test tone without a key, but they are made to be
played. *Split and layer* became *Split* and *Layer*.

- *The rail is the open menu's sections*, ten or so rather than twenty-four,
  and a menu goes back to the section it was left on.
- *A card shows two lines*, and the strip under the grid shows the whole of
  what the card under the pointer or the focus says, and which menu and
  section it lives in - a search's heading can be off the top. Cards that
  grew on hover moved the grid under the pointer, which is why it is a strip.
- *`presettest.py` requires every section to be in exactly one menu.* A new
  section left out of `PRESET_MENUS` would load, be searched and never be
  shown in the rail; the check fails on it instead.

The eighty-one new presets are mostly for playing, as asked: eight more
splits and eight more layers (organ bass under a lead, acid under strings,
bells over a pad, piano with strings, brass in two voices, two figures on
every key), four more poly keys and four more for the hands (the wheel on the
morph and the wavetable, the pedal on the pulse width, the envelope on the
sync), an *Arpeggios* section of seven, *Chords drawn* - six ways of choosing
which of the notes you hold are drawn, one of them a chord tuned to itself
so a triad's figure locks - and *Macros*, six sets of four named knobs each
already on several controls. The voices, the live effects, the listening and
the drawings gained a few each.

- *The round trip caught ten of them.* The envelope's attack stops at 200 ms
  and its decay at 1000; eight pads and splits asked for more, and would have
  loaded quietly at the ceiling. The crusher has no five-bit setting. And a
  new Kalimba's blurb said *tine*, which is the word the search check uses to
  find the FM piano alone.
- *Every playing preset has to be played.* `performtest.py` strikes one chord
  with the pedal down and the wheel up, and every routing in *Poly keys*,
  *Chords drawn*, *Arpeggios*, *Split*, *Layer* and *Hands on the sound* has
  to be still before it and move past 0.3 during it; every split and layer
  has to sound both layers from it. That rules out the macros and an
  expression pedal as sources there, and is why the macro presets have a
  section outside the check.

**The picture plays itself: presets for the loop, and presets with many
sources.** No preset used the photocell or any of the picture's own sources,
which is the one thing this instrument has that others do not; and every
preset outside Macros and Motion used one source. So there is a section,
*The picture plays itself*, second in *Pictures and sounds*, of fifteen loops
in which what the beam draws alters what it draws and how it sounds; *Played
with the picture*, four more with your hands on top; and *Many sources*, ten
presets each with three to five of your hands' sources on different controls.
The library now has 31 presets with two or more sources, 17 with three or
more, and the most in one is four sources - *Everything the hands do* has
velocity, the wheel, the pedal and the spread of your hands on four controls,
and *Wheel and pedal, two jobs each* puts three sources on five;
`picturepresettest.py` holds all of it.

What it took to make a loop that is alive, found by measuring candidates
headless for the photocell's range and the meter's verdict rather than by
guessing:

- *A loop needs the reticle on the trace of the figure at rest.* Three of the
  first section's presets loaded dead, reading nought for ever: the reticle
  had been placed while the loop was already running, on a figure the loop
  had made, and at rest - the loop's routings not yet having moved anything -
  it sat in the dark. Dark reads nought, nought moves nothing, and nothing
  moving leaves it dark: a fixed point. Every reticle is now placed on the
  resting figure.
- *The routing has to change what is under the reticle.* Pitch through a
  Lissajous figure does nothing to its shape, so a loop onto the frequency
  there is a constant; a rotation can come to rest at an angle where the
  reading stops changing, and did, one run in three. The loops that live
  reshape the figure: its ratio, phase, petals, spin, FM, fold.
- *A closed figure can be too still to loop through.* A just fifth moved by
  the drawbars barely changed, and the organ presets sat still; an equal
  fifth turns by itself, the light at the reticle rises and falls as it turns,
  and the bars follow. The same cure made the FM figure and *Your hands and
  the light* reliable. And a just fifth never bored the meter at all: a star
  does, which is what *Never still for long* is drawn on now.
- *A resonant filter on the photocell ran away*, and is not a preset.
- *The wandering preset the plan asked for exists.* The plan's open list had
  "a wandering preset - found by playing, not designed, and then pinned by the
  classifier's test". Found by a search over loops rather than by playing:
  *The organ registers itself*, a turning fifth whose picture pulls out its
  own drawbars. The test pins it causally - wandering most with its loop, and
  cycling without it. The first pin was on a harmonograph named *The
  wandering loop*, and its null test survived: with the loop replaced by
  nothing it still wandered, because pendulums that run down and start again
  wander on their own. It is *Pendulums bent by the light* now, and makes no
  claim about the readout.
- *A source that moves is not a loop.* The first check asked only that each
  picture source move, which a figure turning by itself satisfies whatever
  its routing does. Each loop in the section is now also run without its
  picture routings, and has to show its hand against itself: the meter's
  verdicts differ by a quarter of the readings, or the photocell's reading
  moves a fifth more than it does without the loop. A slowly turning solid
  is under the meter's floor for change and plain on the reading.
- *The first comparison was unfair, and flattered.* The meter keeps fifteen
  seconds of pictures, and loading a preset does not clear it, so the run
  without the loop began with the looped run still in its history - the
  organ read as wandering without its loop on what the loop had drawn. The
  test clears the meter before every run now. Fairly compared, seven of the
  fifteen showed nothing, because each moved by itself anyway: an equal fifth
  turning, a solid spinning, pendulums restarting. Five were rebuilt by
  taking that motion away - the fifths made just, so they stand still until
  the light moves them; the solids given no spin of their own, so they turn
  only when lit - and pass. The two harmonographs cannot be rebuilt that way:
  pendulums that run down and start again wander with or without the light's
  hand, which neither the verdict nor the reading can separate, so the test
  names them and holds them only to their sources moving. Loading a preset
  still leaves the meter's history as it was, so the readout's verdict takes
  up to fifteen seconds to be about the new one; that is how it was, and it
  is worth changing if it misleads.

`picturepresettest.py` runs every preset in the two picture sections for
eight seconds and requires each routed picture source to move - a loop that
did nothing would pass any bound, as looptest says of its own run - and none
to end running away. Its null tests: a preset with the photocell left off, a
reticle moved back into the dark, the wandering loop tamed, and the runaway
filter put in the section, each caught by the check written for it.

**Fading a routing, and gliding into a preset.** A routing was all or
nothing: patched, and its whole depth was on the sound the same frame; taken
off, or a preset loaded, and it was gone the same frame - on a big depth a
jump in the sound and a snap in the picture. *Fade*, under the families on the
Sources tab, eases a routing in when it is patched, out when it is taken off,
or both, over a time from a tenth of a second to ten. With it on, loading a
preset also glided every slider from where it was to the preset's value, so
the picture morphed into the new one - until 11 Nov, when the owner had it
taken out (*A sound loaded lands at once*, below): the bullets about the glide
are kept for what they found. `fadetest.py` holds it.

- *A fade on one path is a sound that fades on the tone and not in a rack.*
  The depth reaches a picture destination through the matrix, and the
  generator through `genRoutes` - sent on from three places, which each
  repeated the compile and the held reads. They are one function now,
  `stepRoutes`, and the fade is in it. A picture source into the sound is
  folded into one bounded route whose parts live in a closure, and each part
  is faded there, or the photocell would have been the one source that
  snapped.
- *An unseen pair counts as nought.* A routing made between two frames is
  compiled before the fade has seen it; counted whole until then, it was
  heard at full depth for one block before fading in, which is the click the
  fade exists to stop.
- *The gain is per source-and-destination pair, not per routing object.*
  Loading replaces every object, so keyed on the object a pair in both
  presets would dip to nought and back on every load.
- *A routing fading out is a ghost:* its last object, heard and drawn, not in
  `state.modRoutings`, so never saved and never shown as patched. Put back
  half-way, it carries on from where it had got to. The live effects count
  ghosts too, or a microphone's picture would stop swirling at once when a
  routing on the twist was taken off.
- *It is a preference, not a sound.* It was nearly a setup field, which would
  have undone itself: every preset load is a `restore`, and `restore` would
  have put the fade back to off before the preset's routings could fade. It
  is kept in this browser, like the preset section.
- *A disabled slider is not a value.* The glide drives sliders through their
  own input handlers, as the morph fader does, and the first version landed
  *Pianist's piano* as something else: its echo is locked to the tempo, so
  the echo-time slider is disabled and shows the locked time, and driving it
  wrote that time back as the free one. Disabled sliders are left out of the
  glide, and the test glides into every preset in the library in turn and
  requires each to end as itself. The morph fader has the same exposure and
  has not been changed.
- *The first version faded the wrong half.* It faded a routing arriving and
  leaving, which a player does now and then, and not the source's own steps,
  which happen at every note: with velocity on the drive, each strike still
  put the whole velocity on the drive in a frame and each release took it
  off, patched or not. It was reported by playing, not found by the test,
  whose checks all used a routing being made or taken off. So the sources
  that move in steps - velocity, the pedal, how many notes, their spread,
  the melody, the inner voices - are marked `stepped`, and `sourceNow` walks
  each step over the fade time: a note from silence takes the drive from its
  rest up to the velocity's worth, and under *In and out* a release walks it
  back. A step during a ramp, or a note under a held chord, goes from where
  the drive has got to rather than back to rest, which would be the jump
  again. Continuous sources are left alone - easing an oscillator over two
  seconds flattens it into a different one - and so are the controllers,
  because a knob is a hand and a switch on one cannot be told from a knob
  turned fast. The live tick on each control shows the eased value, so the
  fade can be watched on the slider it moves.
- What it does not fade: an event routing, which fires or does not; a depth
  you drag, which should answer the hand; a knob or macro; and, since 11 Nov,
  a sound loaded, which lands.
- *The fade is an envelope you can see and take hold of.* One time for both
  halves and an S-curve nobody could see was the first version: a velocity
  that should bloom slowly and let go at once could not be had, and there was
  no way to tell what the fade was doing except by listening. Under the
  families now is a drawing: a rise, a hold and a fall, with the peak and the
  end as the two times and the middle of each slope as its shape. A dot rides
  it with whatever fade started last - a note or a routing (a preset too,
  until the glide went) - and waits on the hold while the note is held.
  Everything that fades moves along one ramp (`rampTo`, `rampAt`) on the half
  it is on, so routings and stepped sources answer the same drawing.
- *The shape is stored as the handle.* A shape is how far a fade has got
  half-way through its time, which is exactly where the handle on the slope
  sits, so what is dragged and what is stored are one number; the curve is
  the power of time that passes through it. Pulling either slope's middle
  towards where it is going - up on the rise, down on the fall - makes it
  quick to start. The test drags each handle with the mouse and moves one by
  keyboard, and checks the curve drawn passes through its handle.
- *The time scale is a square root.* Each half's width is the square root of
  its time over ten seconds; on a straight scale the whole of the first
  second was four pixels, and the times anyone would reach for could not be
  set by hand.
- *The default is a straight line now,* not the S. It is the one a reader of
  the drawing reads without help. It cost the preset sweep a race it had
  been winning by luck: it waited a fixed 150 ms for a 100 ms glide, and the
  S, flat at its end, hid a late frame that a straight line does not. It
  waited until the glide said it had landed, and since the glide went it
  reads each preset a frame after it loads.
- A stored fade from before the envelope - one time - comes back as that
  time for both halves.

**A sound loaded lands at once (11 Nov).** The owner, with the fade on:
changing sounds "gradually shifts all of the settings to the correct ones
instead of snapping there, so playing right after a switch got you a wrong
sound and kept you guessing when you were actually in the next preset". The
glide had two halves and both went. The sliders: `applyPreset` captured the
sliders, loaded, put them back and walked them over the fade's attack
(`glideFrom`, `glideStep`, gone). The routings: `restore` replaces every
routing, and `fadeStep` saw each new pair as arriving and faded it in, and
each dropped one as a ghost fading out - on the page and in the instrument,
which keeps its own fades. A sound loaded now lands whole whatever the fade:
`restore` calls `fadeLand`, setFade's start from where things are without its
forgetting the stepped sources (a note held through a load keeps its place on
its envelope), and the core's `Matrix::load` calls `land()` likewise, so a
preset, New, a pasted code, a saved sound, undo and redo, the header's arrows,
the plugin's state and its program change all land the same way, being all
`restore`. The fade still eases a routing patched or taken off by hand and
each step of the stepped sources, which is what it was for; the morph fader is
the way to slide between two sounds. What it cost: the picture no longer
morphs into a preset under the fade, which was the glide's point when it was
asked for. `fadetest.py` holds it every way a sound is loaded, a frame after
the load, sliders and routings, with the glide put back in the test as the
null; and heard, on both brains, as a tremolo whole within two seconds of the load
(it was heard at 0.4 to 0.7 s) where a hand's routing is still fading in; parity's `preset` run holds
the core to the page, with an edit, which fades, as its null. Two things
found on the way. A restore costs a few hundred milliseconds of the page's own
time on the test machine (335 ms a preset on the instrument's brain and 750 on
the page's own, with parity running beside it), during which the last sound
goes on: that is the load's latency, not a glide, and it is why the heard
check waits for the tremolo rather than reading at a fixed moment, which
failed at 250 ms under load. And the old library's sweep still needs a
guard against passing on loads that changed nothing: two in three move a
slider (200 of 277).

**Five sources and more.** Four presets with five or more sources, two of
them the picture's among many others. *Eight things your hands do* (Many
sources) has every hand source there is, each on its own control; *Split,
six hands* puts six on a split. *The light and both hands* (Played with the
picture) is four picture sources under five of your hands'. *The whole
picture, listening to itself* (The picture plays itself) is nine sources and
nothing played: six the picture's, its own brightness and two slow
oscillators. Built on a closed fifth that stands still until the light moves
it, and with the oscillators only on the drive and the echo's time, it reads
wandering for the whole run with its loop and settled for the whole run
without - as causal as anything in the section. Its brightness closes its
filter rather than opening it, so the sound steadies itself instead of
running up. `picturepresettest.py` counts picture sources and the rest
separately, and its null - the two mixed presets with their other sources
taken off - fails it, because six picture sources alone are not "the picture
and many other sources".

**The fade as a modulation envelope, and one per layer.** Two times and two
shapes were asked to do more: a vibrato that arrives after the note has
spoken, FM that barks on the strike and settles, a pulse on every held note.
So the envelope has a *delay* before anything moves, the *attack*, a *decay*
to a *sustain* level, and the *release*, each with its shape; *Restart* runs
it again on every note struck, and *Loop* sends the attack and decay round
again for as long as a note is held. The drawing has seven handles - the
end of the wait, the peak, the corner where the decay meets the sustain
(sideways for its time, up and down for the level), the end of the release,
and the middle of each slope - and the dot's height is the level now, so a
release that begins above the sustain is seen beginning there.

- *A note's envelope is a gate, worked out rather than stepped.* Opened when
  a stepped source leaves nought and closed when it returns, its level is
  computed from when it opened and the level it opened from, so every reader
  in a frame agrees and a slow frame is not a slow envelope. The source's
  value is held at what it was while the gate closes, since the source itself
  is nought by then; a step between two held values moves the value along
  the attack or the release without touching the gate.
- *A routing being patched keeps only the attack and the release.* A routing
  arriving is not a note and has nothing to hold a sustain for; applying the
  sustain to it would have left every patched depth short of what its
  control says.
- *A second envelope needed a second set of pushes in the core.* The core
  summed every routing into one array that both layers read, so layer B's
  drive was layer A's whatever the page asked. There is `genModB` now, and a
  route carries `amountB` and `heldB`; a route that does not - the effects
  worklet, every test written before - means the same on both layers, so
  nothing earlier sums differently. Only the voice's parameters read it
  (pitch, level, shape, FM, sync, drive, fold, filter, bars); the plane, the
  echo, the figure and the spin belong to the picture and follow layer A.
  The test checks it in the core itself - a route up an octave on A and not
  B moves A's pitch and not B's, the drive gives A a third harmonic and not
  B, the level ducks A and not B - with the null of the same routes sent
  without a layer-B depth moving both.
- *Split, a strike restarts its own layer.* Notes are counted per layer by
  where they fall on the keyboard, so a bass note under a held chord
  restarts the bass's envelope and not the lead's. The sources themselves
  are still the keyboard's, not a layer's: a note from silence in either
  hand opens both layers' gates. Per-layer sources would be the next step.
- *Two drawings did not fit.* One above the other cost the Sources tab its
  height with a rack of six, and no tab may scroll. Layered, an A and a B
  choose which envelope is drawn and taken hold of, and the other is drawn
  faint behind it; unlayered they are not shown and B is not used.
- *The first draw waits for the whole script.* The fade is declared above
  the keyboard's state in the page, and drawing now asks whether the
  keyboard is layered; reading that state before its declaration throws, so
  the first draw is queued until the script has run.
- A fade stored before either change - one time, or in and out with their
  shapes - comes back as the attack and release on both layers.

**Inside the plugin, the page draws the plugin's output.** The page is the
plugin's UI (plugin/PLAN.md), and the first thing it has to do there is stop
being an instrument of its own. JUCE puts `window.__JUCE__` on the page before
its script runs; finding it, the page asks the plugin what it is through the
native function `scopeHost` - its rate, how many frames it hands over, and the
URL to fetch them from, named by the plugin because JUCE's resource root is a
different scheme on each platform - stops its own generator, and switches to
`makeHostSource`, which fetches the plugin's last frames once a frame and is
drawn like any other source. Every three seconds it tells the plugin how that
is going (`scopeReport`), which is how the spike was measured. JUCE ships a
module for its bridge; the page imports nothing, so the dozen lines it needs
are inline in `scopeHost`.

- *One fetch in flight, skipped past rather than queued.* A slow fetch makes
  the picture late by one fetch, never by a backlog. `hosttest.py` first
  could not tell: its fake answered in 8 ms, under a frame, so fetches never
  overlapped either way. It answers in 40 ms now and a page that does not
  wait has four in flight.
- *The rate is the plugin's.* The fake serves 441 Hz at 44.1 kHz, so the dock
  reads 441 only if the source reports the plugin's rate; the page's own
  48 kHz guess reads 480.
- *What goes the other way (stage 3).* A slider moved on the page is sent to
  the plugin as it moves (`scopeSlider`), and the plugin does what this
  page's handler for it does - that handler is ported and held to this one.
  A setup loaded here, a preset or a code, is sent whole (`scopeSetup`). The
  plugin's state comes back four times a second (`scopeState`), a setup code
  with the sliders moved since it was loaded, and a count of the changes that
  came from the host; the page applies a state only when that count moves,
  so its own drag is never handed back to it, and applies it without sending
  anything. A load on the page is quiet while it restores - restoring fires
  every slider's handler, and each would otherwise have been sent ahead of
  the setup they belong to, two dozen of them.
- *Why not send the whole setup on every change.* It would have been one
  message for everything. But restoring even the setup already playing moves
  the sound at that sample - by as much as the sound itself, on five presets
  of seven tried - where turning one control does not. So each control has
  its own handler in the core, ported and held to the page's.
- *Menus, switches, buttons and the routings.* A menu, a switch or a text box
  in `HOST_CONTROLS` is sent as it changes (`scopeControl`, a switch's value
  as true or false), a button in `HOST_CLICKS` as it is pressed
  (`scopeClick`), and the routings whole after any edit (`scopeRoutings`),
  each depth to its last digit - a setup code's three places would have moved
  a depth dragged to 0.4567 to 0.457 in the plugin and left it at 0.4567
  here. Two document-level listeners do it, in the capture phase, so no
  control's own handler had to learn about the plugin. What is left out is
  listed with `HOST_CONTROLS`, each with its reason: the view's menus, the
  fade's (kept in this page's storage, not in a setup), layer B's editing
  (with the layers on, a menu turned while B is on the panel reaches the
  plugin as A's), the MIDI out's port, and LFO 2's rate, which is made when
  LFO 2 is chosen and so is not one of the sliders the core knows. Since
  then (3c) layer B's editing, LFO 2's rate and the fade reach it too: the
  fade, kept in this page's storage, is sent whole whenever it is saved,
  and put back from the plugin's state - or reset to its defaults when the
  plugin has none, since in the plugin the project's fade is the one that
  counts.
- *And the view, since 4d.* The plugin draws its own picture for the
  photocell and the picture's sources, so the view's controls are sent too:
  the display, the trigger's edge, lane and mode, each lane's switches, mid
  and side, the lag, the filter, the taps, the layout, the beam,
  persistence, the X-Y pair, the photocell's and the Clear buttons, and the
  reticle as it moves (`photoReticle`, "u,v", which has no control of its own
  and is put back by `movePhoto`). Three things set the view without a hand
  on a control, and so would have been silent: the keys 1, 2 and 3, which
  called `setDisplay`, and the keys + and - and the wheel, which called
  `setZoom`. They press the display buttons and step the zoom slider now
  (`nudgeZoom`), which is what they meant. The trigger's lane buttons, built
  per lane, have ids for the same reason. What is still left out of the view
  is what no grid shows: the cursors, the panes, the spectrogram's span.
- *The plugin's state carries every hand.* `pluginHands`, a list of
  [kind, id, value] in the order they happened, replaced 3a's `pluginSliders`;
  the page puts them back the way it would have done them, choosing an LFO
  or the threshold for a moment when the menu is only there while its source
  is shown. A state saved with the old list still loads.
- *`hostSync` is declared near the top, not with the rest of this.*
  `touchRoutings` sends the routings, and it runs while the page is still
  starting, long before the script reaches the host's section. A `const`
  read before its line throws even under `typeof`, and declared where it
  was first written it would have stopped the script at its first routing.

**A preset loaded with layer B on the panel went half into B.** `restore`
put the panel on layer A at its start and left it to the keyboard after
that; halfway through, the second generator's rows ask the keyboard to work
the layers out again, and the keyboard still said what the old setup said -
layers on, B being edited - so B came back on the panel mid-load. The
preset's shape, drawbars and level had already gone into A's controls by
then and were kept as A's; everything after them went into B, and A was left
with B's drawbars. The panel is now held on A for the whole of a restore and
handed back to the keyboard at the end. Found by the plugin's port, which
held the panel on A and so disagreed with the page (plugin/PLAN.md, 3c); the
parity run that found it loads a preset with B chosen and asks that both
layers are the preset's.

**Two bugs the port found in the page's sources.** Porting the learned
controllers, the level and the threshold to the C++ core (plugin/PLAN.md, 2e)
held each against the page line for line, and twice the page was the one
that was wrong.

- *A routing from a controller that had not moved yet was never heard.* A
  preset's "cc.1>gen.vcf" loaded before the wheel moved was compiled without
  it - there was no such source, and a routing without its source is skipped,
  not dropped - and learning the controller registered the source without
  asking for a compile. Nothing else asks while a patch is left alone, so the
  wheel was learned, its chip lit up, and the filter never moved. The key's
  strength had the same gap from before a keyboard was plugged in, though the
  comment above it said the routing "picks it up on connect". Both now touch
  the routings when they register. `miditest.py` had a check that forgetting
  a controller "keeps its patch", which asserted the routing was still
  listed and routed it to a picture destination - summed every frame, never
  compiled - so it could not see this. The new checks read the routes the
  generator is handed.
- *The threshold watching itself overflowed the stack.* Whether the
  threshold is a loop is a getter that asks the source it watches; watching
  itself, it asked itself for ever. The menu offers no event source, but a
  setup code may name anything, and restore takes it. An event source is never
  watched (the step disarms on one), so it now makes no loop either.
  `thresholdtest.py` loads such a code and routes from it. The core had copied
  the recursion, and its random runs found it when one watched "threshold".

**The compiled core rides in the page, and has to be built again when the
core changes.** Stage 5 (plugin/PLAN.md) puts the C++ core's generator in the
worklets as WebAssembly - the generator's and the effects' - and since 5b it
is what they run unless the address says `?core=js`. So every web check that
sounds the generator or puts an effect on a live input is now a check of the
compiled core. A worklet cannot fetch from
`file://`, and the page is opened from the disk as often as it is served, so
the module goes inside the page: about 187 KB, 249 KB as base64, written
between `WASM_CORE_BEGIN` and `WASM_CORE_END` by `python3 core/wasm/build.py`.
That is the cost of one file: a quarter of a megabyte that is generated, and
stale the moment `core/include` changes under it. (That was at 5b. On 16 Dec,
with the instrument whole in it, the module is 1.41 MB, 1.89 MB as base64, of a
page of 4.08 MB and 36,885 lines.) `build.py --check` builds it
again and compares, since the build is deterministic; `wasmtest.py` runs that
when clang's wasm32 target is installed (Ubuntu: `wasi-libc
libc++-18-dev-wasm32 libc++abi-18-dev-wasm32 libclang-rt-18-dev-wasm32`) and
says SKIP when it is not, and `core/tests/parity.py` always runs it. The
module imports nothing but the three WASI calls the C library's abort path
needs, which the page stubs; there is no Emscripten runtime.

- *A getter named for what it says, not `core`.* The worklet now tells the
  page which generator it made, and the first name for the reading was
  `core` - which the rack's generator lane already uses for the generator
  itself, so in that object literal the later getter would have replaced
  `lane.core.tone` for every caller. It is `coreKind`.
- *A comparison that skipped NaN.* The parity harness's `worst` took the
  largest difference with Python's `max`, which never picks a NaN after a
  number. A drawn path in its fixtures had a time more than it had points,
  so the page drew NaN for the last stretch and the core read past the end
  of a vector, and both passed as the same to 1e-12 until the WebAssembly
  build read different memory there. NaN against a number counts as
  infinitely far now, with a check that says so; the core reads a missing
  point as NaN, as the page does; and the fixture has its point.

- *A worklet that cannot make the compiled core makes the other.* A browser
  without WebAssembly gets the JavaScript core from the start; one that has it
  and refuses the module - a version it does not know, memory it will not
  give - would otherwise be a worklet that failed to construct, which is
  silence. `makeWorkletCore` catches that and makes `makeGeneratorCore`, and
  the worklet says which it made and why (`coreKind`, `coreWhy` on the tone,
  the rack's lane and a live input's effects insert). `wasmtest.py` hands the
  page a module with a version nobody has written, and requires the sound to
  go on.
- *A typed array over the module's memory has to be made after the call that
  might grow it.* `new Float64Array(x.memory.buffer, x.scope_numbers(n), n)`
  reads the buffer first, as JavaScript evaluates arguments left to right;
  `scope_numbers` can grow the memory to make room, which detaches the buffer
  just read, and the view throws "detached ArrayBuffer". It did, the first
  time a preset sent a wavetable bank to the main thread's core. The call
  goes first and the buffer is read after it, everywhere in
  `makeWasmCore`, including the state read-back, which had the same shape
  since 5a and had only ever been lucky that the heap had room.
- *Big settings go as numbers, not JSON.* The page sends the drawn cycle,
  the wavetable bank and a figure's path with every preset, and as JSON a
  bank is over a megabyte: applying a preset went from 125 to 285 ms when
  the main thread's core became the compiled one. They go through
  `scope_tables` as counted runs of numbers now, and a preset costs what it
  did. The small settings stay JSON, which the core parses itself.
- *The main thread's core keeps its settings on this side.* The page reads
  the generator's settings back - the panel, `genSettings`, what a worklet is
  sent - and the compiled core has no way to hand them over, so its wrapper
  keeps `tone` and `toneB` itself, by `storeGeneratorSetting`, the rules the
  JavaScript core now also stores by, from `generatorSettings`, the one set
  of defaults. Nothing writes the settings except through `set` (checked:
  the core itself never does), so the mirror cannot fall behind.
  `wasmtest.py` applies every preset on a page of each kind and requires the
  settings read back to be the same, character for character.

**The picture's own sources run in an engine, and the page's objects stay
where they were.** Stage 5d put the phosphor grid, the photocell, the picture
meter, roundness and boredom behind one interface in two builds:
`makePictureEngine`, the page's JavaScript gathered up, and
`makeWasmPictureEngine`, the compiled core's. `pictureEngine` is whichever the
switch chose. The tests reach into these objects more than into anything
else - they set cells, read `photo.value`, ask `pictureMeter` for its
verdict - so `phosphor.grid` is the engine's own cells (over the compiled core,
a view into its memory, made fresh on every read, which a test's write lands
in), and `photo` and `picture` stay plain objects that each step reads and
writes back, the page's truth as a worklet's oscillators are the worklet's.
The two are held to each other by recording the page's own calls to its
engine over real frames and replaying them into a fresh engine of each kind,
comparing after every call (`wasmtest.py`), and through the parity harness's
picture runs, where the compiled engine's output is the page's to the
character.

- *A figure with a mirror in it cannot show which way it was turned.* The
  drawn pair's shape is turned before its edge contact is measured, and a
  mutation that turned it the wrong way lived through a 3:2 figure turned and
  clipped: a Lissajous figure is its own mirror image, so turned a tenth of a
  turn either way it clips the screen by the same amount. A word does not.
  And with the generator as the source the turn is applied to the signal, so
  the pair arrives turned and its own turn is nought - it is only with the
  lag on, a signal against its own past, that the screen turns the pair, and
  the scenario that catches a backwards turn is the lag's figure, turned and
  zoomed into the edge.
- *A replay of a second and a half sees no verdict.* The meter says
  "listening" for four seconds, so the first replays compared only the one
  verdict. A still picture made by repeating one step with nothing laid is
  "settled" every time; the long scenario with the limiters held down is
  "running away"; and the photocell switched off and on after five seconds
  shows a reset.

**Setup codes are the compiled core's too, and the module paid for them.**
Stage 5e made `encodeSetup` and `decodeSetup` call `setupCodec`, the core's
`scope/setup.h` compiled, with the page's own (`encodeSetupHere`,
`decodeSetupHere`) kept as the fallback and the reference. The module grew
from 211 KB to 371 KB doing it - the setup code brings the defaults, the
migration and the JSON writer that has to match V8's to the character - so
the page is 213 KB of base64 larger. Text crosses as UTF-16 code units, the
strings as JavaScript holds them, so a name with a lone surrogate in it makes
the same code both ways.

- *The page's decoder trims inside its try.* A code that is not a string -
  a number, say - reads as nothing in the page's own, because `code.trim()`
  throws inside the `try` that turns every failure into `null`. The compiled
  codec first trimmed outside one and threw instead; an awkward case added
  after the mutation pass found it. Its encoder likewise hands anything but a
  plain object to the page's own, because the core reads an array as an array
  where the page's loop takes its indices as keys - unreachable from
  `snapshot()`, and not worth a second answer.


**`?brain=core` is the page as the instrument's face, and it is the plugin's
code.** Stage 5f lifted the plugin's processor, less JUCE, into
`scope::Instrument`, compiled it into the module beside the rest, and gave the
site a second arrangement: with `?brain=core` the whole instrument - brain and
engine - plays in a worklet (`brainProcessor`), and `scopeHost`, the page's
bridge to the plugin, is answered by that worklet (`makeBrainHost`) instead of
by JUCE. Everything the page sends and applies is the hosted page's existing
code, call for call, which is why it is held by the same tests that hold the
plugin's face, plus `braintest.py` for what is the site's own: notes, MIDI
out, the sound switch and the press it waits for. The module grew from 371 KB
to 764 KB; it is one module rather than two because a second would carry the
generator twice.

- *A hosted page had no generator.* `genSettings` and `genSet` asked whether
  the source was a tone, and a hosted source never is, so inside the plugin
  the generator's whole section was missing from the panel - no kind, no
  frequency, no shape - and nobody had noticed, because the plugin's tests
  sent hands from code rather than looking for the controls. A hosted source
  now carries a mirror of the generator's settings (`makeGeneratorMirror`),
  kept by the page's handlers and restored from the instrument's state like
  everything else, and the two functions ask whether the source carries
  settings, not what kind it is. `hosttest.py` looks for the panel now.
- *A browser runs no blocks until it has been pressed.* A plugin always has a
  host running it; a page's audio context starts suspended, and the worklet's
  `process` is not called until something on the page is pressed. The
  processor is still built, and posts its state from its constructor so the
  page shows the instrument at once; the credit line says it is waiting; the
  first press anywhere starts it. Closing the help sheet counts as a press -
  which is how the first version of the check for this passed on a page that
  had already been pressed.
- *A port's bytes go over once.* The page's keyboard keeps its own stack for
  the keys on the screen and the readout, and passes on each note, pedal and
  panic it takes. A port's message is passed on as it came, and what the page
  makes of it is not sent again - `midiBytes` sets `midiFromPort` while it
  works, so its `midiNoteOn` does not send the same note a second time.
- *Nine digits, two ways.* The parity harness writes floats with `%.9g`
  natively and `toPrecision(9)` in JavaScript. A float that is a tie at nine
  digits (0.1376953125) comes out `...312` from the C library, which breaks
  ties to even, and `...313` from JavaScript, which breaks them upwards; the
  first comparison called that a difference of 1e-9 in two runs of seven.
  Read back as floats, the compiled instrument is the native one exactly.
- *A heard pair is usually the picture pair.* The null that hands the heard
  pair back as the picture pair could not fail on any run but the preset
  sweep: on a plain wave, a harmonograph or the photocell's pendulums the two
  are the same signal to the bit. 265 of the 281 presets are not.
- *A golden file must write the same bytes twice, or git churns.* The golden
  files (stage 5, step 2, `core/tests/golden/`) are regenerated from scenarios
  seeded by fixed random seeds, so the same code writes the same numbers; but
  gzip stamps the mtime and the source filename into its header, so two
  identical payloads still differed in eight bytes and every regeneration was a
  diff. `GzipFile(mtime=0, filename="")` fixes it; `--write-golden` also leaves
  a section's file untouched when its runs have not moved, so an unrelated
  change does not rewrite all fourteen.
- *A sketch of a render can be fooled by a cancelling pair, so keep the small
  ones whole.* The golden files store a large render as per-block sums (the
  text, and per 64 numbers the sum, the weighted sum and the largest), which
  names a moved value and its position but is blind to two values moved within
  one block so both sums cancel - opposite signs in the ratio of their
  positions. That is invisible to a port fault, which moves a whole render, but
  a deliberate one could hide in it, so only runs too large to keep whole are
  sketched; the decision and what the sketch can and cannot see are in
  `core/tests/golden/README.md`.

**The instrument's input, and the two sources.** Stage 5g gave the
instrument an input pair and made the page's Tone and Mic buttons a hand on
it when hosted: Mic draws the input through the plane, Tone draws the
generator, which takes the input for its live-input modes. Two things worth
knowing:

- *The source is not in the setup, so it rides beside it.* A setup has never
  said which source is playing, and presets land on whatever is - so the
  choice is not a hand on the setup (a preset would clear it) but a field of
  the plugin's state, `pluginInput`, written beside the setup and read back
  only from a state. A page preset says nothing about it and changes nothing.
- *Parity cannot see what both sides get wrong.* The compiled instrument and
  the native one agreeing to the bit says nothing if both ignored the input,
  so the parity runs that feed one also read the samples back against what
  was fed: drawn with nothing on the plane, the output is the input exactly.
  The input is a saw and a triangle made by arithmetic alone, so the two
  harnesses make it to the bit without a sine whose last place could differ
  between V8 and the C library.

**A file in `?brain=core` is just the instrument's input.** Stage 5h plays
a file into the worklet's input from the instrument's own audio context, and
the instrument draws its input as it does a microphone's - nothing in the
core changed. The transport that the file source had written into itself is
`makeBufferPlayer` now, used by the file source and the instrument's file
alike. The band split still has its own copy, wired into four lanes, which
is a known duplication rather than an oversight: lifting it means touching
the lanes' mixer, and it can wait for lanes in the instrument.

**A rack in `?brain=core` is tapped, not rebuilt.** Stage 5i gave the
instrument lanes, and the page's rack - its decoding, its scheduled start,
its mixer, its live lane - builds in the instrument's own audio context and
taps each lane into the worklet's input. The tap is one connection from each
lane's analyser, which passes its input through, so nothing about how any
kind of lane is built had to change. Two things learnt:

- *A lane count that arrives late draws one count against another's
  settings.* The brain source first reported its lanes from the chunks the
  worklet posts back, which come after the rack is made; for a frame or two
  the page drew three lanes over settings for two, and threw every frame,
  which stopped the stems starting. The count is now the rack's own, the
  moment it exists, and lanes not yet posted read as silence.
- *The alignment for playing along cannot reach a tapped lane.* It reads a
  lane further back on the page; the instrument takes each lane as it plays.
  So the row is hidden in `?brain=core`, rather than being a slider that
  moves nothing the instrument sees.
- *A menu whose options are built from the lanes has to be built in the
  core too.* The core's panel checks a menu's value against its options,
  as the browser does, and it held the X-Y pair's two menus to the options
  they have on the page before a rack - "0" and "1". On the page,
  `buildLaneRows` builds them again with an option a lane. So in a rack, a
  pair chosen on the third lane or later became lane 0 inside the
  instrument, and the width it heard was read from the wrong lane. Parity
  could not see it: its rack run set the pair on lane 3, but the compiled
  and the native instrument both made the same mistake. The shell test
  found it by reading the width. The lane menus now take a lane count,
  which a rack sets. Any other menu the page builds from what is drawn
  needs the same treatment.
- *Two guards that cover each other can each be deleted unseen.* Entering
  a rack cleared "draws the input", and the state also refused to say
  input while a rack was up. Each mutant lived, because the other guard did
  its job. The second guard is gone. The first is held by a check that goes
  from Mic into a rack and back out, and finds the generator.

**The band split in the instrument is the browser's own filters, to the
bit.** Stage 5j moved the page's band split into the core, for the site in
`?brain=core` and for the plugin's host input. It had to be the
BiquadFilterNodes' arithmetic, not the page's JavaScript biquad's, because
the page's band split is made of the nodes. The cookbook formulas in doubles
came within 2.5e-6 of Chromium's output, not to the bit, and the gap was
largest on the 120 Hz highpass. The cause was found by trying each possible
float rounding in the coefficient arithmetic against the browser's own
output, one at a time and then together. Two match exactly: Q is an
AudioParam, so it is a float, and the browser works the resonance
(10^(Q/20)) out of it as a float too. With both, braintest.py's offline
render of the page's BANDS and the compiled instrument agree to zero on
every lane and on what is heard. `biquadNodeCoefficients` in `capture.h`
holds those roundings. The picture-path filter keeps
`biquadCoefficients`, which is held to the page's JavaScript biquad.

Two more things learnt on the way:

- *The bands do not add back up, by about 3 dB.* The page said the
  difference was small. The shell test checks that what the plugin plays is
  the four served bands summed, to 1.5e-8, and the same run measured the
  level: 0.207 RMS from an input of 0.3. Neighbouring second-order
  Butterworth bands partly cancel. The comment at `BANDS` now gives the
  number, and names Linkwitz-Riley crossovers as the fix if it matters.
- *laneMixer sets the lanes one at a time.* A band split whose gains live in
  the instrument was first sent three mixes for one solo, two of them
  half-finished. They were harmless only while all three arrived before the
  same block. The four are now sent together, once the mixer has set them
  all, and only when they changed.
- *A file still decoding when another source is chosen.* Under
  `?brain=core`, Tone and Mic returned before marking a build in flight as
  stale. A file decoding when Tone was pressed was therefore played, and
  drawn, over the generator once it had decoded. This happened to 5h's
  file and to 5j's file split. `playFile` now asks once the decode is done
  whether it is still wanted. braintest.py presses Tone, and Mic, while a
  file is decoding.

**The alignment is the instrument's in `?brain=core`, and a rebuilt
play-along keeps it.** Stage 5k gave the instrument a delay line per rack
lane, written every sample whatever its delay. Moving the alignment
therefore reads further back at once, as the page's analysers let it. The
page's `applyAlignment` still decides which lanes are held back and by how
many samples, and the instrument is told (`laneDelay`). As on the page,
only the picture moves: what is heard is not held back. Two things learnt:

- *A play-along built again lost its alignment, on the page as well.*
  Ticking the generator or another file into a play-along makes new lanes,
  which start held back by nothing. The alignment was applied only when the
  context's guess was taken, so the slider went on reading 40 ms over lanes
  at 0. `alignRack` now takes the guess only the first time and applies the
  alignment every time. alongtest.py checks the generator ticked in over
  70 ms. It used 40 ms at first, which this browser happens to guess
  itself, so a rebuild that took the guess again could not fail it.
- *A new rack in the instrument starts at nought.* The page sends a lane
  delay only when it changes. The instrument's new rack is not held back,
  so the page's record of what it last sent starts again with each rack;
  otherwise an unchanged alignment would never be resent.

**A clip's codec takes the DC away, so read a fold by its pitch.** Stage
5l's check that a clip in `?brain=core` takes the input after the plane
first folded the input onto its positive half and read the clip's lowest
sample. That sample came out at -0.31, which looked like no fold. Opus
removes DC as it encodes, and a folded sine of 0.5 has a mean of 0.32, so
the fold was there and had been moved down. The check now folds both
channels, an octave up, and reads the pitch, which the codec cannot hide.
The same applies to any clip check: what survives a codec is pitch and
level, not the absolute value of a sample.

**Read a clip's pitch from the median interval, not a count.**
recordtest.py counted upward crossings over a window and divided by its
length. In a full run beside parity, a dropout took a few cycles out and
read a 440 Hz input as 430, just outside the check's 10 Hz. The median
time between crossings is not moved by a gap. A loaded machine drops
samples. A count-based estimator turns each dropout into a pitch error,
and the median interval does not.

**A rule that holds in the plugin need not hold on the site.** The
instrument gated its generator from the start, because the plugin's host
is always a keyboard. On the site that meant a blank screen until a note,
which is the very thing the page's own `keyboardPresent` rule exists to
prevent. Every `?brain=core` check had been written with a note played
first, so none could see it. A probe of the page opened and left alone
found it. When moving a rule from one host to another, check its
assumptions about the host: here the page now tells the instrument
whether a keyboard is there. And look at the screen before anything is
pressed, because that is the first thing a visitor sees. (Undone 10 Nov, the
other way: the site waits for a note as the plugin does, and the empty screen
says how to play one. See *Silent until a note* below.)

**Moving the default does not retire the reference.** `parity.py` lifts
the page's JavaScript functions out of `scope.html` by name and holds the
C++ core to them, so the JavaScript brain is what the core is a port of,
not a fallback to delete. Of the checks that failed with `?brain=core`
the default, about half were tests reaching into that brain's objects:
the generator worklet's driver, `reswing`, the gate flag. Those test the
reference and belong on `?brain=js`. The rest were things you would see,
and those are the instrument's to fix before the default moves.

**A field that answers "which kind" stops answering once a source can be
anything.** With the instrument the default, `state.source.kind` is `"host"`
whatever it draws. Every question asked of the kind was then asked of the
wrong thing: "is the generator what is playing", "is this a rack", "is it a
file". So the head read *Instrument*, the rack's note said the screen was
showing "the file" when it was the generator, a rack's transport never
appeared, the crossings' lines were never drawn, and the preset browser never
said that nothing playing had a generator. `playingKind()` answers the
question being asked, and the instrument's source is asked what it draws. It
is the third time this page has learned it (see CLAUDE.md); the tell was the
same, a condition on the kind with no branch for a new kind.

**A test that calls a function the panel would have called skips the
forwarding.** The instrument hears only what reaches it: a slider moved, a
menu changed, a button pressed, a preset or code loaded, a note through
`midiBytes`. A test that calls `setMidiMode`, `midiControl`, `genSet` or
`restore()` directly changes the page and leaves the instrument as it was,
and then reads a sound the change never reached. Such a test is about the
page's own brain, and runs on `?brain=js`. A check meant for the instrument
clicks the button (`el.midiPoly.click()`, not `setMidiMode('poly')`).

**A drawing is neither a slider nor a preset.** The drawn cycles and a
figure drawn on the screen reached the page's own generator by `genSet`,
and so reached the instrument by no path at all: on the site and in the
plugin, a cycle drawn on the panel was drawn and never heard. They now go as
the setup's own fields in one control (`drawn`), and the instrument keeps
them in the setup its state is made from, so a reopened project draws them
again.

**What a host takes back at connect has to be what the host owns.** In the
plugin the page takes the plugin's state when it connects, because a
reopened project is the plugin's. The site's instrument was made from the
page's own setup, so taking its first state back gave the page nothing new,
and it reset the fade to off on every load. The fade lives in the page's
own storage, not in a setup, and the instrument had never been told it.

**A browser runs no audio until the visitor presses something, and a test
browser hides it.** The tests launch Chromium with
`--autoplay-policy=no-user-gesture-required`, and this headless build
ignored the opposite flag too. So the default's first visit, a scope blank
until a click, showed only when the context was held suspended by hand
(braintest's last section does this). The instrument now draws on the
page's own thread until the worklet's first block arrives.


**A page function that starts calling a new helper breaks the parity
harnesses that lift it.** `core/tests/tools/*_js.mjs` lift the page's
functions by name into a sandbox, each with a list of the names it needs.
When `playingKind()` arrived, four harnesses lifted a function that now called it,
and each stopped with a `ReferenceError` until the helper joined its list.
That failure is loud, which is the right way round. Before adding a helper
to a function the core is held to, grep the harnesses for that function.

**The native and compiled instruments agree exactly until a run calls the
maths library.** Every instrument run in `parity.py` matched the compiled
one sample for sample, and stage 5m's drawn-cycle runs did not: 1.9e-17
apart. A drawn cycle's tables are built with `sin` and `cos`, which the C
library and the WebAssembly one may round differently in the last place.
Those runs are held to the file's 1e-12, with the reason beside them. Any
other run that drifts from exact is a real difference, and should be read
as one. The picture stage put nine runs that far apart at once (2.8e-17 at
most): its Memory pushes the plane's twist, a `cos` and a `sin` of an angle,
in runs where nothing had routed the twist before. A source on in every run
reaches code no run used to reach. Rather than hold every run to the
tolerance, the runs take the stage out and are exact again, and two staged
runs of their own are held to it, each checked to be apart from its
unstaged twin.

**To show something used to be wrong, run the old code, not a guess at it.**
Checking that stage 5n's oscillators were in step, the "before" was first
made by reverting one line. It read as in step too, r = 0.93, which seemed
to show there had been nothing to fix. The other half of the change was
still copying the instrument's values in. Loading the committed page
(`git show HEAD:web/scope.html`) gave the real before: r = 0.10. Partial
reverts are mutations, and they answer a different question.

**A test of a copy inherits whatever the original was left holding.** Layer
B's own plane starts as a copy of A's, and the check that the screen's
rotation leaves B's figure a diagonal failed at first: an earlier block of
the same test had left A's plane with a kaleidoscope and a twist, B copied
them, and its "diagonal" was a wedge. The feature was right and the fixture
was not what it claimed to be. A block that tests a copy sets the original
to a known state first.

**Two layers bent apart do not sound like two layers bent together.** A
mirror or a fold on the sum of two chords also makes every difference tone
between them; on each chord alone it does not. So giving layer B a plane of
its own changes the sound the moment it is switched on, even though B's
plane starts as a copy of A's and the picture does not move. That is what
the honest sound of two planes is, and the cheat sheet says so. A test of
"switching it on changes nothing" would have to be a test of the picture
only.

**An echo on a steady tone shows only at the right lateness.** A delay is
linear and time-invariant, so on a sine it changes only the amplitude and
the phase, and by how much depends on where the lateness falls in the
tone's period. Picked at random, B's echo might have moved B's peak by a
few per cent, an amount easy to lose among other effects. So the fixture
sets it: half a period of B's note late, at half level and with no
feedback, the echo cancels half the note, and B's peak reads 0.500 against
1.000 dry. On the instrument the panel's shortest time is 10 ms, so the
test picks 21 ms, ten periods and a fiftieth of B's 523 Hz note, and reads
the opposite: half as big again. Before writing a check on a linear
effect, work out what it does to the fixture, and choose the fixture so
the answer is large.

**A constant with a comment after it can swallow the next definition.** The
parity harnesses lift the page's code by name, and a one-line `const` was
taken to its next `;` followed by a newline. `const LAG_LOCK_SECONDS = 1;`
with a comment after it has no such ending, so the lift ran on into the
next definition, and asking for that one too declared it twice: a
`SyntaxError` in the harness, not the page. `clock_js.mjs` had already met
this and ends a one-line constant at its line; `pageScopeWith` in
`js_core.mjs` does the same now, and `pageScope` still does not, which is
why the lag's harness uses the former. The failure is loud. What would not
be is a lifted constant that happened to swallow one the harness never asks
for, so when a lift reads oddly, print what it lifted.

**A token nobody defined fails without a sound.** `.drop-hint` paints its
background with `var(--wash-strong)`, the brand's selection wash, and the
page has never defined it. A `var()` of an undefined custom property with no
fallback is not a parse error; the declaration becomes invalid at computed
time and the property falls back to its initial value, so the overlay that
should tint the page while a file is dragged over it is transparent, with
only its dashed border showing. No console line, no failing check, and the
border makes it look finished. The token is defined now, and
`tests/designtest.py` fails on any `var()` in the stylesheet that nothing
defines. It reads the stylesheet only: the script builds `var(--ch' + n + ')`
by concatenation, which a pattern over the whole file takes for a token
called `--ch`.

**A suite that prints FAIL and exits 0 has not failed.** `sources.py` and
`regress.py` were the two of seventy that printed their own ` FAIL ` and
ended without an exit code, so `run.py` said *everything passes* over them
and a count of `PASS` lines never saw them either. From 5m, when the
instrument became the site's default, to 5v, both failed on every run and
nobody knew. Most of what they caught was a probe asking the wrong question
- `state.source.kind`, which is `"host"` for the instrument whatever it
draws, where `playingKind()` asks what is playing on either brain - but
under it were three real faults on the live site: a refused microphone left
the instrument drawing an input it never got, with the rack or tone it
replaced let go; a rack let go for the tone left its legend naming the
rack's lanes; and the generator's section sat over a rack of stems,
steering a generator nobody could hear. Both scripts now print in the
shared format and raise `SystemExit(1)` on a failure, and `run.py` counts a
printed `FAIL` as a failure whatever the exit code, so a third cannot hide
the same way.

**A new machine is a new measurement, and three checks were written for one
machine.** A fresh container brought a newer Chromium and a newer C library,
and the suites failed in five places where nothing in the instrument had
changed. Two were the layout: the newer browser draws form controls taller,
so the Sources tab with a rack of six came out 21 px over the Bench (the
family rows are now 4 px tighter for a mouse, giving 32 px back), and a
control's modulation overlay, placed once when it opened, grew past the foot
of the window as sources were added until a click on its last row timed out
(it is now moved up as it grows; `patchtest.py` measures it rather than
waiting for the timeout). One was a check that counted a 2 Hz oscillator's
cycles over fifty 40 ms polls and assumed they took two seconds; loaded, they
took three, and it counted six (`modtest.py` now counts against the seconds
that passed). And one was parity's random setup 578, an SVG arc whose radii
had to grow: the radicand is nought by construction there, and the square
root of its rounding noise turned a last-place difference in the maths
library into one part in a billion, over parity's tolerance (both sides now
take nought when the radii grew). And one was the plugin's shell test, which
estimated the period of the last 9,600 frames of a picture that holds 8,192:
the start wrapped round below the buffer, and what the estimator read there
was sound on one build and garbage on the next (it reads what there is now).
The general rule: a layout that fits by
3 px, a timing that assumes the machine is idle, and a formula that takes the
square root of a cancellation all pass until the machine changes. Leave
margin, measure elapsed time, and make what is exact by construction exact
in the code.

**Since the picture stage, nothing is still by default, and a check that
needs stillness has to say so.** The stage moves the fold, the echo, the
twist and the phase from the picture in everything played, so a test that
held the plugin to the bare generator, waited for a silence, wanted a stuck
picture, or passed an input through untouched found the picture in its
sound: fifteen of the shell test's checks, seven of parity's on the
compiled instrument, and looptest's boredom, which never rose because the
stage exists to unstick exactly that picture - and thirty of the
page's suites, which measure the generator, the scope or the photocell's own
loops. Each now sets the Picture slider to nought, with the reason
(`unstaged` in `ShellTest.cpp`, the instrument runs in `parity.py`, and
`?picture=0` on the page's address in the suites), as it would take out any
routing its reference does not make; the stage has its own checks with it
on. What made that one token rather than a line after every preset load:
the amount is the player's, like the pedal it is meant for, so a setup that
does not name it - every preset - leaves it alone. Do not set it to nought
anywhere else to make a check pass: that is the picture stage switched off
in the one place it is being looked at.

**The first-minute test is the only check that hears what a visitor hears,
and the first version of the stage failed it with every other check green.**
Parity held the page and the core together to the last bit, the reads were
seen to rescale, and looptest held every bound, while the default sound was a
bright tone that never moved: the coverage climbing as a chord struck kept
Glow's range open for eleven seconds at the first relax rate, pinning the
fold at its top. Only `stagetest.py`, which opens the site as it opens for
anyone, holds a chord and measures whether the timbre moves, could see that
nothing was moving. Keep a test at that level for anything whose point is
how it feels to play.

**A source registered for one job turns up in every list of sources.** The
picture stage registers its three reads as sources so the matrix can route
them under the loop's rules, and kept them out of the Sources tab by giving
them a family the tab does not list. They appeared anyway as three inkless
chips beside the screen, in every control's patch editor and in the search,
because each of those builds its own list from `MOD_SOURCES` - and the first
half of the stage shipped with them there, since the chips are only seen with
the matrix open and no check counted them. A source that is not for patching
says so (`byHand: false`), and every list asks `byHand`. When adding a source
with a narrow job, grep for `MOD_SOURCES.values()`: each hit is a place it
will show up.

**Arithmetic done in the glue between two tested pieces is tested by
neither.** The picture stage's hold - how much of each read reaches the
matrix while the loop runs away - was applied in the core inside the source
object that hands a read to the matrix (`StageSource`, in `screen.h`).
Parity's picture runs compare `PictureStage`; the matrix runs drive stand-in
sources; the shell test never runs a loop away. So a core that worked the
hold out and never applied it passed everything, and only a mutant showed
it. The multiplication now lives in `PictureStage` (and the page's
`stagePush`), where parity prints and compares it. When a number is worked
out in one place and applied in another, put the application where a
harness reads it.

**Parity run beside a browser suite can die with no traceback.** Twice in
this container a full parity run stopped at the start of a section that
compiles a tool, exit status 1 and nothing on stderr, while a page suite was
running in another shell; once clang itself died of a bus error. Run alone,
the same tree passed every time. Run parity and the page's suites one after
the other.

**A test that reads one pair beside another can be asserting the gap between
them.** Before P4 the generator had two pairs, the picture and what was heard,
and the suites had grown checks for every way they differed: an undrawn voice
in one and not the other, the crossings' notes heard and not seen, the score
untouched in the picture, the picture clamped at full scale while the sound
was not. Making them one pair failed fourteen checks across six suites, every
one of them correct about the old design. Each was rewritten to assert the
new one - heard equals the lanes summed, sample for sample, with the sides
crossed as its null - and none was deleted. When a design change fails many
checks at once, read each as a statement of the old design before reading it
as a regression; but read the ones that do not mention the change (the
budget's model, here) as possible regressions first.

**The constants the parity harness lifts out of the generator are named in a
list.** `functions_js.mjs` hands `coreScope` the names it needs, and a new
constant one of them reads - `POLY_LEAN`, under `ROLES` - is a
`ReferenceError` in a harness that otherwise looks unchanged. Add the name
there with the code.

**A source that arrives late is not read by the code that runs when the page
opens.** Taking away *Hear the generator* meant asking for the generator's
sound wherever the panel read the generator back (`showGenerator`), and on
`?brain=js` that worked. On the site it never asked: the compiled instrument
becomes the source after the page's last `showGenerator`, so nothing heard
it until somebody touched a control. A suite that asked for the sound itself
- every one did, through the switch - could not see it. The asking now lives
in `showSource`, which every source change passes, and `braintest.py` checks
the instrument is heard without being asked. When something has to happen
"whenever there is a generator", put it where sources change, not where the
generator's panel is drawn.

**A loop that cannot run away in level can still run away in coverage.**
P4 drew the score's voice, and its comment said the loop it closed was safe
because the voice has two notes at a fixed level. True, and beside the
point: a note alone is drawn as a diagonal through the middle of the screen,
the score reads every row that diagonal crosses as a note, and so each step
played its full chord and redrew the diagonal. The level stayed bounded and
the picture filled - 1,489 cells lit where the rose alone lit 140. It did not
show until the generator was always heard, because the page's own thread,
which the suites had been drawing on, lit hardly any of it. When reasoning
about a feedback loop's bound, ask what it saturates, not only how loud it
gets; and run the loop on the path users hear.

**A median of per-frame values measures the delivery as much as the
picture.** The picture meter called a picture *settled* when the median change
from one frame to the next was under 0.02. On the page's own thread every
frame brings a frame's worth of samples; heard, the audio thread posts them in
bursts, so most frames bring nothing new and a few bring several frames'
worth. The median of that is near nought for a picture going visibly round,
and the site - whose compiled instrument has always drawn this way - said
"loop settled" over moving pictures; no suite saw it, because they drew on the
page's own thread until the generator was always heard. Change is now judged as
a rate: its sum over a stretch of time, per sixtieth of a second, which does not
care how it was split between frames. The fixture that shows it has to overlap
itself from frame to frame, as a real figure does: a dot jumping round a circle
saturates the distance at one a step, so three steps in one frame read as one,
and a rate could not be seen on it.

**On the site's instrument, `restore()` alone is not a preset.** A probe that
called `restore(setup)` and then measured the rose found the photocell at 0.05
and the screen dark, and looked like a broken loop. `restore` moves the page's
controls, and with the compiled instrument as the source only the slider moves
reach it; `applyPreset` and Load also send the whole setup (`hostSendSetup`).
Every path a person can reach sends it, so it is a trap only for tests and
probes: on the default page, follow a `restore` with `hostSendSetup()`, or use
`applyPreset`.

**Cutting a source or a destination needs a decode pass even though nothing
reads it.** The routing list keeps ids it does not know, on purpose: a code
from a build with a source this one lacks should not lose that routing on the
way through. So when the threshold and Pluck went (P5), a route from the one
or to the other would have loaded without error and then ridden along in every
code saved afterwards, inert and invisible, for ever. Version 5's pass drops
those routes, as well as the cut features' own fields, and it filters the
routing text part by part so every other route keeps its spelling exactly; the
core's pass does the same. `modtest.py` loads a version-4 code through the page
and finds the routes gone, and the same code marked version 5 is the null: it
keeps them, so the check can fail. The cut features' own fields are a
different case: `restore` reads only what it knows and `snapshot` writes only
what the page has, so they could never have survived a save. They are deleted
anyway, so that a migrated setup - the core reads them too - says only what
this build means, and the check reads them off the decoded setup rather than a
snapshot, which could not have shown them.

**Tone over a tone builds nothing.** `toTone` finds a tone already playing and
only puts its panel back, so a check of "a generator built later takes the
panel's settings" has to drop the source first (`state.source.stop();
state.source = null; toTone()`). Four suites (`keytest`, `morphtest`,
`pulsetest`, `drawbartest`) asked the question as "build the rack's generator
lane, let it go, then `toTone()`", and their tone half was a real rebuild only
because the rack had gone before it; with the rack cut in P5 the same lines
would have read the old tone back and passed whatever `generatorFromPanel`
did.

**Chromium's fake microphone is a beep a second, not a signal.** With
`--use-fake-device-for-media-stream` alone, most of what the page hears is
silence, and a check that a capture has no flat run at its left edge reads
21,189 samples of nought and fails for a reason of its own. `captest.py` feeds
it the fifth from `fixtures/` with `--use-file-for-fake-audio-capture`; a check
that wants a known signal on the microphone should do the same, or hand over
an oscillator's stream where the page asks for one, as `livefxtest.py` and
`braintest.py` do.

**"A figure each" is not only a split.** Each layer's picture (P6) turns on
while the source lays out two figures - but the second generator, with no
split at all, lays out a figure each too, its figure in layer B's lanes. A
condition that asked only for two figures would have given the second
generator a layer's screen and split its push from the generator's; a mutant
that dropped the split from `layerPicturesOn` lived until a check drew the
second generator unsplit. Ask whether there are layers, not how many figures.
And a still layer's screen is nearly empty: its change, being relative to its
own small energy, reads large from the tail of notes just let go, so the
layer checks judge activity - coverage times change - not change alone.

**The compiled codec writes what it does not know.** A setup field added on the
page alone - built there first, as the plan's page stages are - is written into
every code the site copies, even at its default: the core's codec leaves out a
key that equals *its* default, and has none for a key it has never heard of.
Nothing breaks, since the page reads the field back as its default, but the
codes stop being the page's own and `wasmtest.py`'s preset comparison goes red
on all of them. Put such a field on `SETUP_AHEAD_OF_CORE`, which takes it out at
its default before the core encodes; a value off the default still goes through,
and the core writes it as read. The list empties when the core learns the field,
and a check fails while a learnt name stays on it.

**A page stage can break parity without touching the core.** The parity
harnesses lift the page's functions by name, with stand-ins for what each one
reads, so a page stage that makes a lifted function read something new breaks
the harness that lifts it, though no line of C++ changed: P6's page stage made
`sourceNow` read `layerPictures`, `phosphorFade` call `layerPicturesFade` and
`makeWasmSetupCodec` read `SETUP_AHEAD_OF_CORE`, and the matrix, beam and setup
harnesses all threw until the core stage gave them stand-ins. The setup one is
the quiet kind - the codec's wrapper caught the `ReferenceError` and reported
"throws" for every code. Run `core/tests/parity.py` after a page stage too. And a
one-line function lifted by `definition()` runs to the next closing brace on a
line of its own, which is the end of the function after it: `stagePush` carried
the page's `layerPicturesOn` into the picture harness, over the harness's own,
until the stand-in was put after the lifted code.

**A wrapped phase cannot be scaled.** The voices' phase wraps at two cycles,
which is a whole number of cycles of the voice and nothing else, so P6's
joining note - born at the lowest held voice's phase times the ratio of their
pitches - cannot be worked out from it: four-thirds of a phase that has wrapped
is not four-thirds of the phase. The voices carry `span`, the phase since birth,
unwrapped, for it. And the core's `voices` getter hands out copies, so a test
that sets a voice's phase through it to prove a check can fail changes nothing
and reads nought; the nulls in `harmonytest.py` compare out of step instead.

**An alias test at a note that divides the rate cannot fail.** `bendtest.py`
first measured the bend's folding at 2205 Hz, a twentieth of 44.1 kHz, and read
-99 dB for every shape - including a warp with no correction at all. At a
note that divides the rate, every harmonic past Nyquist folds back onto
another harmonic, so a test that calls anything off the harmonics an alias
sees nothing. At 2345.6 Hz the same three warps read about -45, -30 and -22 dB.
The null beside the floor - the uncorrected warp must fail it - is what caught
it; pick a note whose harmonics do not land on each other's folds, as
`voicefxtest.py`'s 1.5 kHz does.

**Parity's generator runs are built with 32 slots, and a destination past
them is read as nought on both sides.** That is how a core built with fewer
slots is meant to behave - the `|| 0` beside every push - and it made the
bend's first parity runs blind: its two slots are 33 and 34, so a routing on
either did nothing in the page and nothing in the core, and a wrong push or a
wrong clamp passed. A run for a new destination past the 32nd needs
`slots=` as many as `GEN_DESTS` has (35 since the bend), and a mutation of
its push to prove it.

**A phase change cannot move a figure past its own edges, and a null at a
symmetric point is the right answer.** Two things `handtest.py` learned the
hard way. The bend moves each lane in time, so a circle's four extremes - where
one lane is at its peak - cannot be pulled outward by any Bend at all: the
first pulls were made there and read nought, correctly. The pulls are made on
the diagonals, and a pull at an extreme is kept as a check that must do
nothing. And on those diagonals X equals Y, so the first null for the grabbed
moment - the angle measured as atan2(Y, X) instead of atan2(X, Y) - gave the
same number as the right answer on two of the four and could not fail there;
the angle counted the other way round is the null now. Two more, for whoever
next reads the X-Y window: it is only as long as the timebase makes it, 441
samples at the default, so a chord's common period often does not fit and a
pitch tracker run on its lanes finds nothing, and one frequency's sum over
the window lets the other notes in - the held voices' frequencies, fitted to
the lane together, say where each is; and the cursors were catching presses in X-Y along
lines that are only drawn in Y-T, which went unnoticed until a press there
had something else to do.

**Every suite switched off the rule a phone plays by, so the site was never
heard on one.** The suites launch Chromium with
`--autoplay-policy=no-user-gesture-required`, and the owner found what that hid
with a keyboard plugged into an iPhone: the figure followed every key, the
readout named every note, and nothing came out, on a tap of the on-screen keys
as well. Two faults, each enough. The ask made as the page opened awaited
`resume()`, which a browser that wants a press holds rather than refuses, and
since `applyGeneratorSound` lets every later ask join the one in flight, no
press could start the sound - while the stand-in brain went on drawing, which
is why nothing looked wrong. And the presses listened for were `pointerdown`
and `keydown`, where the rule browsers follow counts a pointerdown only from a
mouse; a finger counts at its pointerup or touchend. Now resume is asked and
never awaited, the context's `statechange` to running asks for the sound again,
and `SOUND_PRESSES` names the ends of presses too. `soundstarttest.py` runs
with the rule on and fails on the old page for a tap, a click and the page's
own brain. What it cannot do: Chromium is more forgiving than WebKit - it lets
a resume asked at a touch's start succeed once the touch ends - so with only
the `statechange` in place it passes, and the other two halves are there for
WebKit by the rule rather than by a measurement here. No WebKit is installed
here; the owner confirmed the fix on an iPhone, through a Web MIDI browser,
where sound came out after one tap. Any new place that
opens an `AudioContext` and waits on its `resume()` will hang the same way.

**A picture that stands still open-loop does not stand still under Scan, and
the null for "a still picture is an ordinary tone" is a still screen.** P2
scanned recorded grids with the loop open and found a still picture gives a
still table. With Scan in the voice the wave it reads is the wave it draws, so
the just fifth - the stillest figure there is - wanders: with the picture stage
at nought its brightness swings by a sixth of itself, the turning fifth's by
about as much, and the fifth without Scan by a three-hundredth. The null first
planned for `scantest.py`, the just fifth, measured as moving as the check it
was meant to fail. Stopping the screen holds the picture for real (the held frame is
redrawn, so the grid stands), and there the brightness stands too. Two
smaller ones from the same suite: where a sixtieth of a second is not a whole
number of samples (22.05 kHz, 367.5) a tick lands part-way through one, so the
crossfade has already begun at the tick's own sample, and a check that two
renders part one sample after the tick is right at 44.1 and 48 kHz only; and a
table evened to its peak is evened to the peak its 512 points reach, which for
a cosine at an arbitrary phase is a little under one, so the reference has to
be evened the same way or it disagrees by 1e-7 for no reason.
And a constant bound into the generator's worklet must not carry a comment
after it on its line: `core/tests/tools/generator_js.mjs` lifts each bound
name to the first semicolon followed by a newline, so `const SCAN_RATE = 60;
// tables a second` was lifted with everything down to some later line, and
parity died with a syntax error at line 2919 of a function it had built.

**A control the page has and the core has not yet is a hole in the core's
panel, not a missing feature.** The core's panel looked a slider up and used
what it found, so the first hand on one of Scan's sliders after P7a's page
stage - parity's morph runs pick sliders from the page's own list - read
through a null and crashed `restore_cpp`, and every check after it went with
it. The panel refuses an id it has not got now, and parity holds that a
stranger moves nothing. Two more from the same port, for whoever adds the
next control: Persistence's menu has a sixth, hidden option whose value is
whatever time between the five was last shown, and which keeps that value
when hidden again, so a menu written that value later still finds it - the
core's panel keeps the option's value (`setCustomOption`) rather than
checking against the five; and the instrument's picture frame lands on a
block boundary while the generator's tick lands on a sample, both a sixtieth
of a second of audio apart, so the table read at a frame is played from the
next tick after it - the same in every render, but not in lockstep, and a
harness that wanted the page's frames and the instrument's to agree sample
for sample would be asking for something neither promises. Parity feeds both
the same grids instead (`core/tests/tools/scan_js.mjs`).

**A strike changes the picture that answers it, so measure a strike where
nothing can answer.** Three of `striketest.py`'s first checks were wrong in
ways worth knowing. The meter's coverage under fast hard strikes on a running
loop read *lower* than with Strike at nought, 0.58 against 0.95: the strikes
changed the wave, the wave drew a thinner figure, and the figure outweighed
the light the strikes laid. So what the meter sees of a strike is measured on
a screen with a silent generator, where only the strike can light anything.
"A harder note is a brighter tone" was measured on three presets and went up
on one, down on another and either way on the third - a plateau on the read
adds harmonics where the circle was dark and smooths them away where it
crossed bright lines - so the check is how far the table moves, which holds on
every picture, and the comment and the cheat sheet no longer promise
brightness. And where on the circle a strike lands is read unblurred and as
the circular mean of the reading's rise: at Softness's three cells a one-cell
arc reads at an eighth of its light, which hides it under the blur, and an
unblurred arc is a plateau whose highest point is anywhere along it, so its
argmax put C ten points from where it was laid.

**A typed array does not survive JSON, and a voice rebuilt with Scan on was
built from JSON.** The page's own generator hands its worklet the settings as
`JSON.parse(JSON.stringify(core.tone))`. Scan's table is levels of
`Float64Array`, which JSON writes as an object of numbered keys with no
length, so a voice rebuilt while a table was set - hushed and heard again,
through `toTone` - read its first table as NaN, and the NaN went into the
filters and stayed: the whole generator, silent for good. P7a's suites never
rebuilt a voice with Scan on; P7b's looptest did on its second run, where the
first had hushed the voice, and read an output peak of infinity. The clone now
writes typed arrays as plain ones (`plainArrays`). Whether the stale table is
heard is a race - a fresh one from the page usually lands before the first
tick - so a check on the sound passed on the broken page twice, once alone and
once only inside the full suite. The check that holds catches the
`AudioWorkletNode` as the voice is rebuilt and reads the table it was handed:
every level an array of its full length, which does not depend on who wins.

**A preset must not name the Picture amount.** The amount is the player's:
a setup that names it sets it, and a preset, which by convention does not,
leaves it where the hand put it. So a preset that names it leaves it named
for every preset loaded after - P7b's first *Scan remembers* set it to the
top, and `wasmtest.py`, which loads every preset in turn and then puts a
microphone through the effect, found the mirror pushed off its axis by a
picture stage nobody had asked for. `presettest.py` now refuses a preset that
names it.

**A fix that lets a phone start the sound let parity's page harness start it
too, and the oscillators ran between batches.** `core/tests/tools/restore_page.py`
holds the page's clock paused so nothing steps between one batch of fifty lines
and the next, and it relied on the page's sound never starting: no press, no
worklet. Since the page asks for its sound again on a `click` as well as a
pointerdown (`SOUND_PRESSES`), a button the harness clicks from code is a press
to that listener, and Chromium lets a `file://` page's context start without a
gesture; the worklet then ran on the audio thread's clock, which no pause
reaches, and posted its oscillators back, so parity read the two LFOs' phases
wrong at setups 100 and 150 of five hand runs. It hid behind P7b's page stage,
whose new setup field failed those runs at setup 0 first; a slider added to the
random stream then moved an op onto a batch boundary. The harness now stands the
page's ask down, since nothing it does is a press. Two things for next time: a
phase that differs between two runs of the same lines is time leaking in, not a
port that is wrong; and a launch flag cannot hold the context back here, since
`--autoplay-policy=user-gesture-required` starts a `file://` page's sound with
no press at all.

**A menu the core has learnt is not heard on the site until it is in
`HOST_CONTROLS`.** Sliders reach the instrument by type, every range at once;
menus and switches only by name. P7b's page stage added the two *Reads* menus
before the core knew them, so they stayed off the list, and parity cannot see
it, since its hand runs drive the core by id. So `striketest.py` sets B's Reads
on the site by its menu, as a hand does, and with the names taken off the list
it fails: the crossing never arrives, and B's strikes stay in B's picture. On
the site the strike is laid on the instrument's own grid, which the page never
draws, so the test reads it through the per-layer readings the instrument hands
back - which exist only while a split draws two figures, which needs a keyboard
present (`keyboardPresent`; the screen's will do; since 10 Nov, no keyboard at
all) and a waveform the keys drive.

**The suites run in two groups, and the ones that measure time go first.**
`run.py` used to run every suite one after another, 42.6 minutes on the
four-core container. Each suite now says in `SUITES` whether it may share the
machine: 25 are `serial - why`, because they judge real seconds of motion, a
cost in milliseconds, a fade over frames or a rate, or have flaked under load
before; 53 are `parallel`, because they judge values, and run three at a time
with their output held and printed whole. A full run is now 36 to 37 minutes.
(Those counts and minutes are of that day. On 16 Dec `run.py` held 132 suites, 45
serial and 87 parallel, and a full run took about 50 to 55 minutes; it prints its
own split and minutes, which are the numbers to trust.)
The saving is smaller than the 20 minutes the parallel suites took serially
suggests, for two reasons that are the machine's: the pool is bound by the
processor, each suite running about 1.8 times slower beside two others, so it
takes 12 minutes rather than 7; and the serial group, 22 to 25 minutes, is a
floor nothing here lowers. The serial group runs first because the container
is slower after sustained load: run last, after the pool, `phototest.py`'s
reading 900 ms after a move came in at exactly its threshold in two runs of
two, and passed every time on a rested machine. Over five pool runs nothing in
the parallel group failed. The serial-class suites flaked alone about as often
as before - `mod`'s octave sweep and `strike`'s weak signal on the site's
instrument, one each, in three runs, and `scan` and `loop` in the one-at-a-time
baseline - which is their own load sensitivity and not the pool's. Peak memory
was 6.6 of 15 GB with 37 Chromium processes. `-j1` gives the old order and
streaming; a name that is not a suite is now an error, where it used to run
nothing and say "everything passes".

**Drawing a voice into the lanes a figure is in smears the figure, and a
governor that passes by silence is not a pass.** P7c drew the score's voice
again under the loop defences P4 lacked, against criteria written first (in
`making-it-one-instrument.md`), and every design failed coverage. The reason
was not the one P4 gave. P4 blamed the feedback - the score reading the
diagonal its own note drew - but replaying the undrawn score's own strikes
into the drawn page, with the score's reading off so nothing could feed back,
still lit 1.7 to 4 times the cells: the score's voice is one signal added to
both lanes, so it moves the whole figure along the diagonal by its waveform
rather than laying a line beside it. Before attributing a picture's fill to a
loop, open the loop and measure again. And the one design that looked like
four passes - struck in proportion to how dark the screen is - passed by
striking at velocity nought, because the presets' own pictures were already
past its threshold; the criteria said nothing about the score still being
heard, and should have. A check on what a defence lets through needs a check
beside it that the thing it defends still happens. Two smaller ones from the
same measurement: the rose alone lit about 140 cells under P4 and about 1,270
now (counted over 0.05), so a number from an old entry is not a null, and the
picture meter's *settled* is not P4's symptom any more - drawn, the star read
settled less, not more. The harnesses are not in the repository; the numbers
are in the plan, and the method (variant pages of the block, the page's own
brain with the JavaScript generator, twenty seconds, the first quarter
dropped) is quick to rebuild.

**Moving a section between tabs moves the nulls that leaned on where it was.**
P8b put the Bench in the loop's order - Play, Ink, Space & Memory, Picture,
and the drawer's Sources, Inputs, Measure and Perform - and the layout itself
was the easy part: one `data-tab` per section and the tab list. What broke
were checks whose null depended on a section's old home. `benchtest.py`
proved "a search opens the drawer only for what is in it" with the tempo as
the thing that does not, and Key and tempo is in the drawer now, so the null
became the attack and the tempo a check of its own. Before moving a section,
grep the suites for its controls as well as for the tab's name. Two other
things a reader would otherwise rediscover: a tab name is remembered per
viewer in `scope.benchTab`, so a renamed tab needs `BENCH_TAB_RENAMED` or a
returning visitor lands on Play; and how full a tab is can be read in a
second from the columns the dealer builds (each column's sections' heights
over the body's `clientHeight`), which is how the owner's question "are we
still tight on space?" was answered with numbers before anything moved -
worst case, at 1400x900 with a split and the keys, the old five were 49, 54,
77, 57 and 31 per cent full.

**A knob's face has to follow a value nobody announced, and a knob is not
smaller than a slider just because it is round.** P8c put a face over every
Bench range input. Two things it learned. First, every preset, morph, restore,
host move and test writes `input.value` with no event, so a face painted from
`input` events alone points at the last value a hand set; rather than find
every writer, each dressed input gets its own `value` property that calls the
native setter and repaints, the one place they all pass - `knobtest.py`'s
"a value written from code" check is the null for it, and fails with the
setter taken out. Second, a knob cell (setting, face, name, read down) is 64
pixels tall where a slider row was 38, so a section that alternates a knob with
a menu got taller: the first cut made Space & Memory 62 per cent full against
54 with sliders. A knob alone among menu rows is now one line (name, face,
reading), and knobs only become cells where two or more come together. The
modulation lane is angles round the face (`--lane-a`, `--lane-b`, `--cap`,
`--now`, all in degrees out of 270), so `lanetest.py` reads angles where it
read pixels; and `patchtest.py`'s "nought to three sources measure the same"
now measures the cell and the face, since the hidden input is one pixel wide
and out of the flow and would pass whatever the cell did. That check's null is
an opener whose pips widen the cell; an opener merely put back into the flow
does not fail it, because a cell is wider than three pips.

**A test that opens on a preset by name opens on the boot preset when the
name has gone, silently, and goes on passing.** P8d cut the Macros preset
section, and "Brighten, grit, space, swirl" was the sound the plugin's shell
test automated its knobs over: by its missing name the processor opened on
"Harmonic tone", whose voice filter is off, and the cutoff's check failed for
want of anything to filter. Looking for the others turned up one that had not
failed: "Hits restart the pendulums", cut in P5, had left its check comparing
the boot tone with itself since, where a routing that is not there is the
same as one refused. The shell test now requires every preset it names to be
in the library, and writes out the setups of the two that went. And
`decodeSetup` on the site is the compiled core's codec, so a check of the
page's own `migrateSetup` through it never runs the page's pass:
`setupmorphtest.py` reads old codes through `decodeSetupHere` as well, which
its first version did not, and passed with the page's pass taken out.

**A phaser alike on both channels does nothing to a line, and that decides
how it is built.** P8e's phaser is four all-passes a channel, and the first
thing to ask of it, by the fixtures rule, was what it leaves alone: the same
all-passes on X and Y turn both channels by the same phase at every
frequency, so a pair that was one signal in both - a diagonal line - comes
out one signal in both, the line sliding along itself however the sweep
moves. So the two channels sweep in quadrature, as the chorus does, and
`phasertest.py` holds the line opening with the range above nought and
staying a line, to the bit, at nought, where the two are alike again. Two
smaller things from the same work. The phaser's parity harness lifts the
generator's functions by name (`coreScope` in `js_core.mjs`), so a free
variable they read - the first version kept whether a routing reaches the
phaser in a closure `let` - is undefined there and throws; it is a
parameter of `planeSetup` now, as the echo's is, and the core's `setup`
takes it the same way. And its states are flushed to nought below 1e-30 on
both sides: V8 does not slow down on denormals and a native core does, so
the page does it only to stay equal to the core to the bit.

**A read-head that turns at the voice's own rate cannot be drawn, so the
overlay samples it where the tables change.** The loop overlay (P8f) wanted
a moving read-head on Scan's ring, and the honest one - the voice's phase,
a table's index being its reading's angle - goes round 220 times a second,
which at sixty frames is a random dot. Read once a frame off the instrument's
readings it is worse: the readings arrive a block or a chunk late, so the
same dot jitters by most of a turn. So both generators record the phase at
each Scan tick (`scanHeadOf`, held by parity), and the overlay is a
stroboscope: still on a note at a multiple of 60 Hz, turning at the
difference otherwise. `overlaytest.py` proves it the way a stroboscope is
proved - 240 Hz stands, 250 Hz turns - which a head pinned to nought or to the
frame clock fails one way or the other. Two things for whoever adds to the
instrument's readings: `brain_readings` is read at a fixed length in
`makeWasmBrain` (52 now), and a table's points travel only when a stamp says
the table changed, because `readings()` is called once a chunk and 128 points
a chunk is most of the message; a second caller of `readings()` would eat the
stamp and the overlay would never see the table move. And the generator's
tail in parity grew by the two heads, so the sources' indices there moved
from 20 to 22 - a check that indexes the tail from its start needs moving
with it, which is how "the runs can show the sources" failed first time.

**A chord's own beating hides the loop, so a preset is judged on one held
note.** P8g rebuilt the bank under four headings by what the loop does with
a held chord, and the first measure of "does the loop move this sound" was
the spectrum's movement on a held triad. A saw triad with the loop switched
off moved 0.15 a reading - its partials beat against each other - and the
glass keys, the organ and the pad moved no more with the loop than without
it. One note held has no beating: the same saw with the loop off moves
exactly nought, so whatever moves is the loop. Unison and chorus move a
sound on their own just as a chord does, and a pad built on them hid the
loop entirely, which is why none of the bank uses them. Three more things
the measuring found. Calling `restore()` from a probe changes the page's
controls and never reaches the compiled instrument on the site; a preset is
loaded as `hostQuietly(() => restore(setup)); hostSendSetup()`, and a probe
that skips the second half measures the old sound under new labels. With
nothing keyboard-like open the generator drones on after a note-off, so a
measure of what happens after letting go needs `setScreenKeys(true)` first
(until 10 Nov; it falls silent with nothing open now too).
And in a split the site hands back four lanes, a pair a layer: reading
`getLatestWindow()[0]` reads only the left hand, and the right hand looked
silent. `honestytest.py` judges each hand of a split on its own, since in
a mix the quieter hand's movement is lost under the louder hand's energy.

**The picture meter reads the picture, not the sound.** The handoff proposed
an honesty test from the meter's verdict - settled, cycling, wandering - and
the meter said "settled" over the crossed pair while its sound moved as much
as anything in the bank, and "cycling" over nearly everything with the stage
on. The headings are judged on the sound instead, and the draft's Breathing
("moves between notes, settles while held") went: by number it was Settled
with a longer tail. The picture stage at any amount above nought keeps a
held sound stirring, because its reads are rescaled to their own recent
range, so a Settled preset has the Picture amount at nought and its movement
comes from Strike's light fading out of what Scan reads.

**A bank that is tuned by ear cannot be a corpus.** Until P8g the 268 presets
were also the widest set of real setups the tests had: parity restored all of
them on both sides and played a note through each, and a dozen suites walked
the library to ask the budget, the routings and the compiled site about every
one. Cutting the bank to eleven would have cut all of that to eleven without
a single check failing. The old library is kept whole in
`core/tests/scenarios/library-p8f.json`, ahead of the bank in parity's list
so every index into it means what it meant, and `web/tests/corpus.py` and the
shell test's `corpusSetup` open it; a check that wants a known sound opens it
there, and the bank is free to change between one listening round and the
next.
Two more from moving the suites onto that corpus. A check that every routing
in a set of presets is alive passes when there are no routings at all, and
performtest's did, with nothing loaded; it now also requires every preset it
plays to have some. And a check about `applyPreset`'s own behaviour - landing
under the fade, the preset marking itself in use - cannot load from the corpus,
since `loadCorpus` restores and sends the setup and does neither; fadetest puts
the old library at the front of `PRESETS` for its turn and takes it out again
in a `finally`.

**A boot sound that equals the defaults hides every fault in how the site
opens.** Until P8h the page opened on Harmonic tone, which is the generator's
defaults with a timebase. P8h opened it on a plain sine instead, and on the
site the sine lasted a tenth of a second: the compiled instrument's source
takes over after the page has loaded its opening setup, and showing a new
source writes its generator's defaults onto the panel - the harmonic tone
again, with the strip saying Custom. Nobody had seen it because the default
was also the opening sound. `toHost` now takes the page's setup before the
source changes and gives it back to the instrument once connected, and
stagetest.py checks the page is on the base a moment after it opens. The same
round found the setup codes leaving out a value equal to its default, which
the instrument read as "not said" for the Picture amount; anything that is
both a default and "leave it where it is" is ambiguous in a code that drops
defaults, and the encoder now always writes that one.

**An automatic latch cannot tell an arpeggiated chord from a melody.** P8g
built one - a chord let go sounds on until the next replaces it - and the
owner found it unplayable with a root held under changing chords. A second
rule (a struck key lets go of what the latch holds) fixes that case and
breaks the arpeggio; a third (latch only when the last key comes up) breaks
a chord released unevenly unless it guesses a time window. Every rule is a
guess about which notes belong together, and the sustain pedal is told. It
went a day after it was built, with a version-7 decode pass for codes saved
in between; latchtest.py now holds its absence and the pedal doing its job.

**What a check reads out of a buffer the page reuses has to end where the
page's own count does.** rotatetest read the X-Y polyline out of `beamX` and
`beamY` up to the first (0, 0), and the pass writes only as many points as
this frame's window and leaves the rest. When P8h's opening change put a
20 ms preset before its circle, the 10 ms circle was read with the tail of
the 20 ms figure behind it, and its stretch came out 0.33 where it is 0.25 -
which looked like the window not shrinking on a restore, and cost an
afternoon proving it did. The suites that read it now clear both arrays
first. looptest had the same shape of fault in time rather than space: each
seed opened on the screen the one before left, and a seed that opened with
the pitch total already at its bound could not be seen to move it; each seed
now starts from a dark screen.

**A value written straight into the page's state is the page's alone.** The
site's instrument hears a setting from a setup, a slider's input event or a
host knob, and modtest's sweep set `lfos[0].rate = 0.5` by assignment: the
page's LFO went at 0.5 Hz and the one playing stayed at the setup's 0.2, so
the reads timed for a two-second cycle covered half of a five-second one and
found the trough or not by luck. The page's own read-back (`lfos[0].value`)
comes from the instrument, so it showed the slow one, which is how it was
found. A test that sets something by assignment and then listens has to send
it (`hostSendSetup()`, or the control's event); the Rate slider itself does.
The same check also read its first window across the seam of the load, a
jump of nearly the whole amplitude between two samples, and took the
estimator's subharmonic there for the trough; it waits for the load to leave
the window now.

**A value worked out from an estimate needs slack before it drives a glide.**
Under a MIDI clock the tempo is the mean tick over the last beat, and it
moves with every tick's jitter; a synced delay re-sent its time whenever the
tempo moved at all, and each new time glided the read head, so the head
never stopped and every repeat was pitch-bent - Sync sounded flangery and
Free did not, and on the internal tempo, where the first look was, nothing
was wrong. The delay now waits for the tempo to move it 2 per cent, and for a
beat of ticks. The rest of what follows the clock (the locked LFOs, the bar)
still takes the estimate as it comes; a steadier estimate is the real answer.
The quarter turn had the other half of the same lesson: state kept only
while it is in use (the voice's ring, written only while turned) is stale the
next time it is needed, and the pop came exactly then.

**A fixture for "the effect changed it" has to be an effect that changes it
a lot.** When the kaleidoscope was cut (7 November), its place in the checks
that only ask whether the plane touched a signal - the instrument's input
drawn through the plane, the shell test's reopened state - went first to the
snap at 6 bits, the nearest effect left, and parity went red: 6 bits moves a
signal by at most half of 1/32, about 0.016, under the check's 0.1. Those
checks now use the mirror on both axes, which folds half of every cycle. A
removal is a good moment to look at what each user of the removed thing was
using it *for*: here it was "something large and plainly non-linear", which
the snap never was.

**A setup's field is one row of `SETUP_FIELDS`, and the core reads it from
there.** Until 7 November every menu and range a setup is read by was
written twice, once in the page's restore and once in the core's, and held
together only by parity's random setups: when the kaleidoscope went, layer
B's snap still offered 1 to 4 bits in the core, and setup 754 of 829 was the
one that happened to ask. Now the table holds each field's default and its
rule - a menu, a range, a switch, layer B's twin of an A field (read by A's
rule, and A's value where it has none) - `DEFAULTS` is derived from it, both
restores read through `setupField` and `setupOwn`, and
`core/include/scope/schema.h` is the table written out by
`core/tests/tools/write_schema.py`, which parity holds to the page
character for character. `schematest.py` holds every menu and range to the
control that shows it, so a menu changed on the page and not in the table
fails on the first run rather than by luck - it caught the table's own first
draft, whose scale menu stopped at eight of thirteen.

What it does not do: most of restore is still written per field, because
most fields are read by their setter or have a reading of their own (the
split point must be a whole number, the photocell's position carries a NaN
to its default, a ring time of nought is the default). Those rows have a
default and no rule, and say so; giving them one means changing how an
old code reads, in both engines, which is a decision per field rather than a
tidy-up. One reading did change: layer B's own delay sync, named but not
on the menu, is A's like every other field of B's, where it used to be Free.

**A count that says "something changed" has to say what, once something
changes often.** The plugin's page applied its state whenever the host's
count moved, and the count moved for a load and for a knob alike: under
automation every poll was a full `restore`, four times a second, clearing the
spectrogram and rebuilding the panel - and putting back any hand of the
page's own that the plugin had not yet heard, so automating the cutoff undid
a drag on the amplitude (`hosttest.py` found both, 7 Nov). The state now
carries how many of its changes were loads and which sliders the host has
moved since the last (`hostLoads`, `hostMoved`): no new load, and the page
moves those knobs and nothing else. A state without the two fields - the
site's, which no host moves - is applied whole, as before.

**Moving a slider in the markup changes what a setup code means, a little.**
The morph stores its ends in the order the page finds its sliders
(`MORPH_IDS`), which is document order, and the core holds that order
(`kMorphIds` in `core/include/scope/panel_controls.h`) so that a code's ends
read the same on both sides. The face's stages move sliders - F1 put the
trigger level ahead of the position, F2 took Scan's four and the Picture
amount to the bottom of the page - and each time parity's morph checks went
red over nothing but layout. After moving a slider, take the page's order
from `core/tests/tools/restore_page.py --controls` (its `morph` list) and
write it into `kMorphIds`; parity says when it is needed.

**Size a square from its box with container units, not with flex and
`aspect-ratio`.** F3 wanted the Bench's screen as large as the window
allows and square, with the drawer's chips sometimes taking height under it.
An `aspect-ratio` item in a flex column is either stretched oblong or
overflows when a sibling needs room, depending on which axis wins; the
`benchtest.py` square check read 469 x 352. Making the box a size container
(`container-type: size`) and the sheet `min(100cqw, 100cqh)` on both sides
gives the largest square in whatever the box has, with no script and no
resize handler. The cost: a size container has no content size, so on a
phone, where the page scrolls and the wrap's height is its content's, the
rule has to be switched off (`container-type: normal`) or the column has no
height to measure. The same F3 change collapsed the right-hand column to
nothing on a phone, because its `flex: 1 1 0` in a column stack meant a
basis of nought; `knobtest.py`'s touch check found it, by landing a finger
on the Picture's title instead of a knob.

**A summary read off the page reads values, not readings.** The tab cards'
lines first read the FM knob's printed reading, which only an input event
writes, so FM set from code - the host's knob, a setup - showed "FM 0.0".
The check in `benchtest.py` writes values with no event, which is how it
caught it; a check that dispatched `input` would have passed.

**A tab that is not there is a silent no-op, so taking one away hides its
callers.** `setBenchTab` returns without a word for a name it does not know.
When F4 took the Sources tab away, three suites (`lanetest`, `modtest`,
`clocktest`) went on calling `setBenchTab('sources')` and passing, because
the source's panel is built whether or not it is on show and they read it
there. Nothing they asserted was wrong, but none of them was any longer
doing what a hand does. After removing a tab, a menu or a view, grep the
tests for its name as well as the page.

**A list that scrolls inside itself makes "the panel does not scroll"
unfalsifiable.** The modulation editor's destination list scrolls past about
a dozen, which means the panel around it can never be over, so `fittest.py`'s
check on the panel would pass whatever the rows did. It holds the list too:
a dozen destinations must fit in it without scrolling. A mutation that let
the names wrap again failed only that half.

**Playwright counts an element at opacity nought as visible.** An unpatched
control's hollow ring is transparent at rest since F4, rather than gone, so
it keeps its place. A test that clicks it passes whether or not anyone could
see it, so `benchtest.py` reads its computed opacity at rest and again under
a real hover, and requires the two to differ.

**A source a test can hold has to be one the core has too.** Five suites
moved a learned controller to hold a routing at full depth and listened to
the result. When F4b cut learning, a source registered by the test on the
page would have been no stand-in: the sound is the core's, in the worklet,
and the core would never have heard of it. So they strike a key as hard as a
key goes and route Key, velocity, which both sides have and which reads one
while the key is held - and take the depth to nought, the key still down,
for the controller let go. Where a held note changes the picture (the plane
suite's diagonal), the sustain goes to full and the quarter turn off, so the
note draws what the panel drew without it.


**An unclosed tag in the markup is a control search cannot find, and nothing
says so.** Building the rack, the Plane's Oversampling row lost its closing
`</div>`, so Scale X, Scale Y and Shear were parsed as rows inside it. The
page drew them, a hair out of place; but search skips a row inside a row (so
a menu's inner rows are not listed twice), and Shear quietly left the index.
Only `layouttest.py`'s jump to Shear noticed. After moving markup, ask the
page rather than the file: `document.querySelectorAll('.menu-row .menu-row')`
should list only the rows meant to nest.

**A title that claims an order needs a check against the engine's.** The
rack's says its modules are in the order the sound goes through them, and the
first build listed Delay, Chorus, Phaser - the old section's name - while the
core runs the phaser first, so the chorus and the delay copy the phased pair.
The cheat sheet said so, three screens down. `racktest.py` now reads the
order off the page, holds it against the old one as a null, and checks the
core's comment that says the phaser comes first, so moving the stage in
`plane.h` without moving the module fails here.

**A switch that is a view over values is only as honest as what it
restores.** The rack's switches are not fields: off takes a module's Mix to
nought and keeps what it had, on puts that back. A test that switches a
module on from its default could not tell "put back what it had" from "put
back the default", so `racktest.py` sets 45 where the default is 30, and
reads what the engine reads (`echo.chorus`) as well as the knob.

**Moving an element takes it out of the page for a moment, and a pointer it
captured goes with it.** The rack's first drag ended on its first pixel: the
module was re-inserted where it already was, its handle lost the pointer it
had captured, and every later move and the release went to whatever was
underneath, so the order never changed and nothing said so. The drag now
follows the pointer from the document while it lasts, which is what holds
it, and moves only the other modules around the one held, which keeps the
capture (and the cursor) as well. `racktest.py` drags with the real mouse
for this reason; a synthetic event on the handle would have passed.

**A handle pressed with the pointer is not given the focus, so its own
keydown never hears Escape.** The drag's Escape listens on the document.

**A thumbnail of a sound should be the instrument's drawing of it.** The
preset browser's figures (F6) could have been drawn from a second reading of
each setup - shape, ratio, interval - in a few lines of JavaScript, and would
have been a picture of what the page thinks a preset sounds like, drifting
from the sound the first time a preset was tuned by ear. They are drawn by
`core/tests/tools/write_figures.py`, which plays each preset with the note
`honestytest.py` probes it with and keeps the pair it drew, and each carries
a hash of its setup that `presettest.py` checks, so a preset changed without
its figure fails. The first window kept 2048 samples, which on a moving
sound is many periods laid over each other, and every thumbnail was a
scribble; two periods of the lowest note held is a figure that closes on
itself, as the screen's does.

**A screenshot script writes where it is run from.** A probe saving
`br1400.png` by a bare name, run from the repository's root, left two images
in the working tree; give such scripts absolute paths into the scratchpad.

**A test of "only what a hand did" has to use a hand, and the right one.**
Undo (F7) counts a change only after a trusted event, so `headertest.py`
turns knobs with Playwright's keyboard and mouse; a value written and an
event dispatched is, rightly, no step, and is that rule's null. And which
hand matters: a knob's face writes its input by code, so its input events
are untrusted, while a native range slider's are the browser's own. A
mutation that let a paused drag become a step survived every knob test,
because the knob's second half was absorbed as code; it took a drawbar,
dragged and held still half way, to show the drag split in two.

**Spacing in a timing test decides what it can tell apart.** Five presses
90 ms apart could not separate "a step once a change has held still for 400
ms" from "a step once a change is seen twice": both made one step. At 250 ms
apart, between two looks at the history but inside the settle time, only the
first does.

**A panel hung from a button follows the button, wherever a wrap puts it.**
Settings hung from its button's right edge, which was the window's right
until F7a's header wrapped at 960 wide and put the button at the left of the
second row; the panel then opened 79 px off the left of the window, and no
test looked at Settings at that width. Since F7b it is placed against the
window under the header (`placeSettings`), and `headertest.py` holds it
inside the window at 1400x900 and 960x600, with 960x480 as the null.

**Something inside a hidden panel has no extras, as far as `groupExtras`
knows.** It skips any note inside a `[hidden]` ancestor, which is right for
a block a mode has switched off and wrong for a panel that is merely shut:
decorating Settings' sections at load gave none of them dots, since the
panel was hidden. They are decorated as it opens.

**An overlay shrinks nothing under it.** The first try at fitting 960x600
shortened the on-screen keys, and `fittest.py` did not move: the keys are a
fixed overlay along the foot of the window, not a row in the tabs' flow, so
they took no height from the tab. The room that mattered was the dock's band
across the window (73 px), which went under the screen on the Bench, and the
tab lines and header's second row, which the compact face drops. Measure what
a change gives the thing that overflows before making it. The shorter keys
were kept for what they do do - at full height, at 960x600, they covered the
modulation cards - and since the fit cannot see that, the mutation pass found
the rule unheld until `windowtest.py` measured what the keys cover.

**A threshold for a compact face is set by its worst case, not its default.**
Compact below 1100 by 760 fitted every tone case at 1100x760, and the full
face's rack - two layers, every effect on, the Plane open - scrolled at
1100x800. The threshold went to 860 tall, and the rack's fold became a
measurement of room (`fitRack`) rather than a rule for every window, so the
sizes between are right without being listed.

**A null for "it does not fit" has to take the help away.** `benchtest.py`'s
null - a 960x480 window must scroll somewhere - passed silently once Auto
existed, because Auto zoomed that window to 90 and it fitted. The null now
sets Size to 100 first. Any check that a size fails has to say which Size it
was at, or a later rescue makes it pass for the wrong reason.

**`layersOn()` needs a running source and a keyboard.** A test that sets
`midiLayers` to split before the sound has been started (or, until 10 Nov,
with no keyboard present) gets the one-layer face and passes as if it were two. `windowtest.py`
reads the Layers rows back before believing a layered case; it caught exactly
this the first time it ran.

**Wait on the samples, not the clock, and give a null something to change.**
F8's full run failed two suites that pass alone, neither touching the
window. `playtest.py` read a struck note's pitch 60 ms of wall clock after
the key; under load the audio arrived late, the window held less of the note
and the estimate left the strings' spread. It now waits until the note is
60 ms old in the samples. `wasmtest.py`'s "every deposit a step brighter"
null bent the first recorded log with any deposit, and under load that log's
deposits were all at the top, where a step brighter is no change: the null
read nought. It now takes the first log holding a deposit the bend can move.

**Two layers' figures can be one figure.** The first ink test held a note in
each hand of a split, and A's ink never showed: a lone note is the same circle
in either layer, so B drew over A exactly. A test that reads a figure's ink
off the screen needs the two figures to differ - a fifth in one hand, one note
in the other. And Scan depth is a layer's own (`bScan`), so a test wanting
both layers' rings sets it with each layer on the panel; set once, only A
reads and only A's ring is drawn.

**A swing slower than the window cannot be read as max less min.** The delay's
wow is half a hertz, a two-second period, and a repeat can be read alone for
less than two seconds since the line is two seconds long. The first check took
max less min of the pitch over 0.9 s and found 5.4 Hz of a 6.3 Hz swing. A
sinusoid at the known rate, fitted to the pitch by least squares, gives the
amplitude from any part of a cycle: 6.28 Hz, the law to the hundredth.

**A page test cannot see the page's own generator change.** The site plays
through the compiled core in its worklet, so a mutation to the JavaScript
generator (the Envelope's own, never stepped) leaves every browser suite
passing: what they hear is the C++. The JavaScript generator is held by
parity, which runs it beside the core, and its mutants are judged there - run
by run through `generator_js.mjs` against the compiled harness, seconds a
mutant, rather than a browser suite that could never fail.

**The gate cannot say a key went down.** It is sent on every note event, and
lifting one of two held keys sends it still open, so "every note" could not be
read from it: a restrike on every open gate would have restarted the envelope
when a key came up. A key gone down is a note held now that was not held when
the generator was last given notes (`midiNotesBefore`, the core's
`notesBefore_`), reckoned where the notes are applied, so the arpeggiator's
steps count too; the generator is told `noteDown`. Both keyboard harnesses log
it, so parity holds where it is sent, not only what it does.

**A browser suite plays the core's keyboard, not the page's.** On the site's
default brain the notes go to the compiled core, whose own keyboard restrikes
the envelope, so a page whose `midiApplyNotesTo` counted a lifted key as struck,
or whose source never posted `noteDown` to the worklet, passed every check in
`menvtest.py`, and the first version of its Every note check read the page's
main-thread copy of the core, which no message has to reach. Both paths are
measured now, sounding, on the default brain and on `?brain=js` (with the
screen's keys on, since the page's keyboard gates only with a keyboard to
play it), and parity's keyboard comparison counts the `noteDown`s. A change
to the page's keyboard is judged there and on `?brain=js`, never by a suite
on the default brain alone.

**A just interval's figure stands still, so whether it lights a stored cell is
chance.** `picturepresettest.py` failed once in a full run on The fifth detunes
itself: its photocell read 3e-9 for the whole listen, and passed alone. Loaded
once on a fresh page it stayed dark for 45 seconds; loaded after other presets
it was sometimes lit, sometimes not. A just fifth's figure does not drift, so
whether its line crosses the preset's stored cell depends on the phase the two
notes inherit from whatever played before, and a preset's placement is never
moved on a restore (rightly: it is the preset's). The suite now presses the
reticle onto the figure, as a player would, for a cell under a thousandth after
a second and a half, and fails if more than two presets need it. Pressing by
`landPhoto`'s own rule (a quarter of the brightest) moved fourteen of the
twenty-one cells, which is why the threshold is darkness and not dimness.

**A blocker on the bend's difference, not on the voice.** The obvious DC
blocker, a high-pass on each voice while it is bent, also takes off whatever
offset the shape has of its own, so switching the bend on from nought would
have slid that offset away over 32 ms - a thump made by the cure. The one-pole
runs on the bent wave less the same wave unbent (a second `waveAt` per copy,
only while bent and only off the sine), so a wave never bent is the same to
the bit and only the bend's share goes. It still costs a 5 Hz one-pole's
phase at the note - 0.65 degrees at 440 Hz - which is why `bendtest.py`'s
"the bend is FM at one to one" now runs the blocker by hand on FM's
difference rather than comparing the two raw. And the oscillator is held on
for a second after a bend goes, or the voice would step back to the plain
path with the offset still taken off.

**The reverb's taps are read after the damping, and Spread rotates between
two sets of them.** The first build read each line's output before its tone
one-pole, as a textbook network does, and Tone barely darkened the tail -
0.115 of brightness at a dark setting against 0.171 open, since the taps
heard each line's first pass undamped and only the recirculation was
dark. Read after the one-pole, dark is 0.036. Spread is not a width that mixes
the two channels: it would make Y a blend of X, which a Lissajous reads as a
squashed figure, not as space. The second channel is the same network, fed
the same way, read through a second set of signs (`REVERB_ROW_B`), turned
towards it by Spread's quarter circle; so at nought it is the first set and
the channels agree to the bit, and at full the two sets are orthogonal. That
gives a tail correlation of about 0.5 rather than nought: the eight lines are
the same eight in both, so the tails share their modes, and a fuller
decorrelation would need different networks, which is what nought would then
cost. `reverbtest.py` feeds one asymmetric burst into both channels - a ramp,
not a sine, since a symmetric fixture hides which channel is which - and
requires identical outputs at nought and different ones at full.

**A loud reverb keeps a Settled sound moving, and that is accepted, as it is
for the Delay.** With the reverb at full Mix, Spread and Size, four of the
five Settled probes went on moving while held (late 0.03 to 0.06 against
Settled's 0.015; only the Drawbar organ settled), and the Delay at full Mix,
already shipped, does the same to two of five (Tine piano 0.030, the split's
right hand 0.017); the chorus and the phaser at full move everything, by
design. It is the loop: with Scan at nought the same full reverb settled four
of five. It is the Mix that decides it, not the length - Mix 0.15 settled all
five even at full Size, a nine-second tail, while Mix 0.4 with a short one
moved one - so the switch gives 0.15 (at the quarter it was built with, the
Tine piano read 0.013 to 0.019, on the edge) and the module's line says *keeps
a held chord moving* past a Mix of a fifth. The owner's reasoning for not
defending against it: a defence that turned Scan down under a tail would make
Scan's knob lie, the loop's defences are for safety and this is not a
runaway (`looptest.py` holds every bound at the reverb's fullest), and the
Delay ships without one. `honestytest.py` requires the switch to leave every
preset under its heading and bounds the full setting's lates under 0.10.
Watch two things measuring it. The one probe still moving with Scan at nought
is the split's right hand, and it is not the screen - Picture is at nought, so
Glow and Motion move nothing - but the tine's own tail: the strike rings on in
the network's modes and beats against the held note inside the measure's
bands, 0.040 late with Tone open and 0.006 with it dark. And `oscScan` set
from code is the edited layer's Scan only: the first "Scan at nought" run left
the split's layer B at its own 45 and blamed the reverb's loop for it.

**A fixture of `Math.random` noise is a test that fails one run in three
hundred.** `pitchtest.py` read the aperiodicity of a fresh buffer of noise
every run, and about one buffer in three hundred has its deepest dip at the
range's edge, where `estimatePeriod` rightly answers null rather than a
reading; the test threw on a full run that changed nothing near it. Noise in a
test is seeded now, so it is the same buffer every time and its reading is
known (0.995 for seed 1).

**An 8-bit fade toward the paper stops short of it.** The screen forgets by
laying the paper over itself at the persistence's alpha, and a pixel within
`0.5 / persistence` levels of the paper is moved by less than half a level a
frame, which rounds to nothing: on a bare canvas, rose, slate and grey strokes
all stopped at grey 220 at 0.0255 (Crossed hands) and never moved again, and
at 0.12 left 248, 248, 240 against the paper's 255, 252, 247. It was the
owner's "wash" over the whole screen, and the axis names, written into the same
canvas, stained the same way, Left staying under Mid. Scan never saw it — the
phosphor grid fades in floating point — so the screen showed a picture Scan was
not reading. `clearOrFade` now adds a level of light now and then and lays the
paper back under `darken`, at twice the persistence in levels a frame (never
under 0.06), and `wipeOutside`
clears everything outside the plot each frame, since only words live there.
`washtest.py` reads the canvas's own pixels against a cleared screen — not the
bare paper, which the ruling, redrawn every frame, would fail — and its first
version did exactly that, counting the graticule's lines as a stain. The
nudge's first rate, six times the persistence, cleared the stain in two seconds
and failed `phototest.py`'s check that the screen fades at the grid's rate: a
constant step is small beside a full-ink stroke's but large in the last stretch
of a fade, where that check measures (95 levels down to 8 at Short), and the
canvas fell to 0.848 a frame against the grid's 0.880. At twice the persistence
it is 0.870, inside the check's 0.02, and the cost moved to the long end: at
0.0255 the last faint twenty levels take five or six seconds to go.

**A low-alpha fill on a GPU canvas is not the software canvas's (11 Nov).**
The owner found Crossed hands' screen pink again after G1 had fixed the wash,
"playing or not". Every suite was green, and every suite's canvas is the
software one, which rounds the paper laid over itself at 0.0255 back to the
paper exactly. A canvas the GPU draws - every browser on a real machine, and
the plugin's window - quantises a fill at that alpha short of its colour: the
paper over the paper came back a level darker in green and blue every frame,
and red, at 255, stayed. So the whole screen, where the beam had been and
where it never went, slid a level a frame towards pink, and G1's nudge, a
level every seventeen frames, held it at (255, 236, 236). It is seen here with
the 2D canvas accelerated on SwiftShader (`--enable-gpu-rasterization
--enable-accelerated-2d-canvas --ignore-gpu-blocklist --use-gl=angle
--use-angle=swiftshader --enable-unsafe-swiftshader`), where the page runs at
a few frames a second, and only if the canvas is not read back: Chrome takes a
canvas that is read often enough off the GPU, after which the drift stops and
the probe is reading the software canvas again. A screenshot reads what is
shown without touching the canvas. `clearOrFade` now fades the ink's distance
from the paper instead: `difference` against the paper, `multiply` by the
grey of what the frame keeps (carried from frame to frame, so 0.9745 is right
on average), `difference` back. Each is exact on whole levels, and a multiply
by less than one cannot come out larger than it went in however it rounds,
so the screen can only fade towards the paper on any canvas. Three passes a
frame where there was one; `phototest.py`'s check of the canvas's rate
against the grid's still reads 0.884 against 0.88. `washtest.py` loads Crossed
hands in an accelerated browser and requires the screen's median colour to be
the paper, with the old fade put back as its null, which reads exactly the
owner's (255, 236, 236). Whether a real GPU drifts the same way, or another
way, could not be tried here; the new fade does not depend on which.

**A control's words are a doc's, written in.** What each control says on the
info line is `web/docs/what-each-control-says.md`, one row a control, and the
page carries it as `CONTROL_WORDS`, which `web/tools/write_words.py` writes
and nothing else should: the owner changes wording while testing, and a table
kept in the page by hand would drift from the one the owner reads. `wordstest.py`
compares the two, and also requires a row for every control on the face, so
a control added without words fails the suite rather than showing nothing.
It found one the first time it ran: the line's own switch in Settings. A
control with no id is keyed by `SAY_KEYS` (the rack's switches, arrows and
handles, the cards, the tabs), and a card's editor numbers its controls by
the card (`lfoShape1` is LFO 2's), so a key ending in a number falls back to
the one ending in nought. The line is in the Picture section's free middle
rather than along the foot where it was drawn: the foot cost 26 px, and that
made a Space & Memory tab scroll at 1100x860.

**Moving a slider in the markup is a change to the core.** The morph walks
its sliders in the order the page's script finds them (`MORPH_IDS`), and a
setup code writes each end in that order; the core holds the same list as
`kMorphIds` in `core/include/scope/panel_controls.h`, and parity compares
the two. G3 moved Frequency, Phase, the amplifier's envelope and Glide to
other sections, which changed the order and nothing else, and parity failed
three ways on setups that differed only in it. Run parity after moving any
range input, and copy the page's order into the core when it moves.

**Parity's harnesses read functions out of the page by name.** The beam
harness lifts `clearOrFade` and its neighbours, and when the wash fix gave
`clearOrFade` a variable and a helper of its own (`fadeNudge`,
`wipeOutside`) the harness threw on the first frame. The web suite passed
throughout, because it runs the page whole. A new top-level name used by a
lifted function goes into the harness's list too (`LIFTED` in
`core/tests/tools/beam_js.mjs`, the `coreScope` lists in
`functions_js.mjs`).

**Glide in Poly comes from the last note, out of silence too.** A poly voice
is made for each note and dropped when its release is over, so there is no
"this voice's previous note" to slide from, as there is in a synth with a
fixed set of voices. A new note starts at the pitch the newest voice had got
to, or, with none left, the layer's last note (`glideFrom`), which is what
Dyad's and Mono's single pitch has always done. It is assigned, not stepped,
while Glide is off, so a setup without it is the same to the bit. The cost:
a note joining a chord normally starts in step with it, so the chord's
figure holds still; a sliding note cannot, and its figure turns a little
before it settles.

**The drawings went in G2, and four things they left behind are on purpose.**
The harmonograph, the figures, the solids and the second generator were cut on
9 Nov (version 10's decode pass drops their fields and routings, on the page
and in the core alike). What a reader would otherwise trip over:

- *The slots are not closed up.* Slots 4 to 6, 26 and 29 to 31 were the
  drawings' and are unused; Width is still 27, Table 28 and Turn 32, because the
  core's `slot::` table and the worklets' arrays share the numbers. So the
  accumulator is sized by `GEN_SLOTS` (one past the last slot), never by
  `GEN_DESTS.length`, which is now seven short of it: a core made with that
  many has no slots for the reverb's three, and `|| 0` hides it.
- *`reswing` stays, as a restart.* `restore` calls `genReswing`, and on the
  waveform it always put both phases and the voice's copies back to nought, so
  a setup loads in step; what went is only the pendulums' part. It keeps its
  name because the compiled core answers to it (`scope_reswing`).
- *The compiled core's readings keep their places.* `scope_state` and
  `brain_readings` still have the drawings' slots, written as noughts, and the
  page reads the pitch and the oscillators at the indices it always did.
  Closing them up on one side is the budget read as the pitch.
- *Notes always play the waveform.* `midiDrive` was the only way to have a
  note and the signal disagree, and two suites leaned on it (the lag's ground
  truth in `miditest.py`, the gate's handover in `envtest.py`). A note now sets
  the pitch; to have them disagree, strike in Dyad and move the slider after,
  and to hand the gate over, take `midi.access` away and give it back, which is
  what `keyboardPresent` reads (since 10 Nov, draw an input and choose the
  generator again with a key down: the gate no longer asks). In Poly the voices keep their notes' pitches
  whatever the slider says.

One gap is left open, on both sides alike: a code from before the matrix
names its oscillators' destination with the old enum (`l0d`), and
`LEGACY_DESTS` still turns *detail*, *tumble* and *depth* into routings to
`gen.detail`, `gen.tumble` and `gen.depth`. Version 10's pass reads only `mod`,
so those routings load, are skipped as any unknown destination is, and are
saved again; the corpus's *Wobbling* is one. Mapping the three words to
nothing would end it, and has to be done in the core's restore too or parity
parts on that preset.

**One face since G4, and `setView` kept its name.** The Scope view and the
versions A and B went (`the-face-second-pass.md`); the Bench is the face, and
Enlarge took the Scope view's frame (`main.screen`, now `#screenFrame`) and its
panes, which show nowhere else. `setView` still lays the face out and still
takes an argument it ignores, because thirty suites call `setView('bench')` to
put the face back as it opens; renaming it would have changed every one of
them to say the same thing. A suite that called `setView('scope')` meant the
old view and was changed. What used to ask "is the Bench the view" asks
`faceLaidOut` (has the face been laid out yet), because the Scope view also
answered no to it at boot. The browser's old `scope.view` key is removed at
boot, and the B key, which switched views, is left free. Undo's history is one
(`undoHistory`), where it was one per version; it is not called `history`,
which is the window's.

**Enlarge changes nothing heard, and three things keep it so.** Scan, the
picture's reads and the photocell read the phosphor grid, not the canvas, so
what Picture only hides and what the Trail fades are the canvas's alone. But:

- *Hiding is drawing at nought, not skipping.* Which hands draws the other
  hand's figure at an alpha of nought rather than leaving it out, because
  `strokeBeam` is what works out each segment's level (`beamStepOf`), and the
  deposit that follows reads it; a figure skipped would deposit nothing, or
  the last figure's levels. `enlargetest.py` compares the grids to the bit,
  shared and each hand's, and the mutation that skips the figure fails it.
- *The grid fades by the Persistence, the canvas by `displayFade`.* The Trail
  shortens only the canvas's fade, and only while Enlarge is open; `phosphorFade`
  never asks it. Half is the square of the heard keep a frame, half the
  half-life; Short is the Persistence menu's Short, 0.3. Half of an infinite
  Persistence is Long's fade, since half of never has no number.
- *Opening keeps the grid.* Opening and closing resize the canvas, and a
  resized canvas has always wiped the grid with it, so the canvas and the grid
  could not disagree. For a look-only button that was a moment of darkness for
  Scan to read, so a resize within 600 ms of the button (`keepGridUntil`) wipes
  the canvas and not the grid, and the screen fills in from the next strokes.
  Any other resize wipes both, as before. The comparison is `>=`, not `>`: the
  parity harness stubs `performance.now` to nought, and with `>` its resizes
  stopped wiping.

Two things learned measuring it. The beam's shading follows a median of the
strokes over time, so two frames of one held figure lay levels that differ by
an eighth (0.125) of their own accord: a comparison to the bit turns the beam
off (`beam: 'off'`), or it can never pass. And a canvas's fade is read slow in
eight bits: at 0.04 a frame the deep pixels of a fading figure keep 0.965 a
frame where the arithmetic says 0.96, since each step of four hundredths of a
pixel's distance from the paper is rounded. The figure is taken off the
screen by offsetting both lanes fifty full scales rather than by turning the
level down, because a figure shrinking to the middle inks part of what is
being read on its way (that read 0.008 slow on its own).

**The parity harness lifts the drawing by name, and Enlarge added names to
it.** `core/tests/tools/beam_js.mjs` lifts `clearOrFade`, `wipeOutside`,
`drawMain` and `drawXY` out of the page, and since G4 they call `displayFade`,
`bareScreen`, `handHidden` and `laneHandHidden`, which read `enlarge`,
`enlargedHands`, `keepGridUntil`, `TRAIL_SHORT` and `TRAIL_HALF_OF_INFINITE`
(declared on one line with `TRAIL_SHORT`, so lifting `TRAIL_SHORT` lifts both).
Each goes into `LIFTED` there, or the harness throws on the first frame while
the web suite, which runs the page whole, stays green - the lesson the wash fix
taught once already.

**The header is one row above a phone's width.** Before any sound the line
under the title ends "... press anything to hear it", and with A and B and the
views beside it that put help and Settings on a second row at 1920x1080. Taking
those out made room at every window the suites measure; `.head` and the preset's
row are also `nowrap` above 760 px, so the title block's line gives way to an
ellipsis inside its 260 px first. Below 760 the header still wraps, since there
a row that cannot wrap is a page that scrolls sideways.

**A routing held aside, not a matrix taught a silence (G5a).** Routings' switch
per source silences its routings without losing them. The obvious way was a
filter in `routingsHeard`, `fadeStep`, `setFade` and `fireEvents`, and it
worked on the page - and would have broken parity, which lifts those four into
its harness by name (`core/tests/tools/matrix_js.mjs`, `LIFTED`), where a new
name the page calls is a throw on the first frame while the web suite stays
green. So the silence takes the source's routings out of `state.modRoutings`
into `held`, each with where it stood, and the matrix's functions read what
they always read: the routings heard. The setup writes `routingsKept()`, the
two put back in order, so a silence is no change to the code and no step in
undo; `restore` forgets it. Before giving a lifted function a new name to
call, grep `core/tests/tools/*.mjs` for the function's name in quotes.

**The modulation row comes out of the tabs.** The cards were in the screen's
column from F4, which had height to spare; across the window under the screen
and the tabs (G5a) their 87 px came out of every tab, and at 1100x860 Ink was
22 px over in its plainest state and Space & Memory 36 with two layers and the
delay open. They fold to chips (36 px) on any window under 900 tall
(`CHIPS_H`, `body[data-chips]`), not only on the compact face, and the compact
face gave back 26 px of padding and two pixels a rack line. Two things moved
that suites had pinned: the rack folds at 1400x900 with two layers now (41 px
over unfolded; one layer still keeps its knobs), and the on-screen keys at
960x600 cover the row, as they cover the Picture section, rather than stopping
under the cards. `fittest.py` reads the row back as there in every sweep, with
the null that the cards' row in place of the chips puts Ink over at 1100x860.

**A card's editor covers the tab cards, so the tab is no longer the way out.**
Since G5a an editor and Routings lie over the whole of the tabs' column, rail
included, as the second pass draws them, so a test that clicked a tab to put
the editor away times out on the click. Pressing the card again puts it away
(`openModCard` toggles), as do Close and Esc; going to a tab from code
(`setBenchTab`, a search) still does. And the cards are built again whenever
a routing or a source changes (`buildSourceChips`), as are the editor's
drawings: a test holding a card's canvas across a photocell switched on is
holding a detached one, and reads its last drawing for ever.

**A silence is stored as the sources silenced, beside every routing (G5b).**
G5a held a silenced source's routings out of `state.modRoutings` and told the
instrument the routings heard, so the plugin saved a project without them. The
owner chose to store it: `modSilent`, the silenced sources' ids joined by
commas, beside `mod`, which still has every routing. A list of sources rather
than a mark on each routing, because a silence is a source's (its switch is in
Routings' heading for the source, and patching the source lifts it), and
because `mod` keeps its grammar: an older page or plugin reading a newer code
plays the silenced routings rather than dropping them, which a routing with a
mark it could not parse would have been. Additive, so no version bump. Read by
the same rules on both sides: falsy is none, the text split at commas with
nothing trimmed, an empty part naming nothing, a source named twice silenced
once, one with no routing not silenced at all (`silentIds`,
`scope::Matrix::silentIds` and `keep`). The instrument behind the page is told
every routing and, after a bar, the silence (`hostRoutingsText`,
`kept|lfo1`), which `Instrument::route` splits, and the plugin's hand keeps the
text whole, so a project reopened has the routings and the silence; a text
with no bar is one from before, every routing heard. The matrix's own
functions still read only what is heard, on both sides, so parity's lifted
functions need nothing new. What it costs: a silence is now a change to the
sound, and a step in undo.

**The right-click menu names its Reset without moving the control.** A
reading is written by each slider's own handler; nothing outside it knows how
to format a value. Working out the Reset's reading by moving the control and
reading it back would change the sound while the menu is merely open. So the
page keeps a note of every reading a range has shown for a value
(`seenReadings`: the markup's own readings at load, and every reading after an
`input` event, read from a listener on the document that bubbles, so after the
control's handler has written it), and Reset names the default from that, or
nothing if the control has never shown it. *Type a value*, once chosen, does
move the control: by halves across its range, reading back each time, to the
value whose reading is nearest what was typed, in the reading's own terms
(`readingNumber`: *2k* and *2 kHz* are 2000, seconds against milliseconds,
*off* nought). A reading that does not rise or fall steadily with its control
lands near, not nearest; a reading that is not a number (a shape's name) takes
the typed number as the control's own.

**The ring's handle finds a depth by trying each one.** Pointed at, the end of
a knob's ring is a handle (`wireRingHandle`). Where the pointer is round the
face is a value of the control; the depth is the whole percent whose reach is
nearest it, found by trying all of them (`depthForValue`), because some
destinations' laws have no inverse to write and an octave law's does not read
well. Ties go to the smaller depth, so dragging past the end of the range asks
for no more than it takes to get there. The handle is the one part of the ring
that takes the pointer; everything else on it is `pointer-events: none`, or a
press on the ring would stop turning the knob.

**The plugin's face was its "no web view" message on Linux and macOS.** The
editor asked JUCE for WebView2 on every platform, which the component ignores
outside Windows, but since 6439001 it also asked `areOptionsSupported`, which
on Linux and macOS says yes only to the default backend: every face there was
the message, and the shell test, which built editors only to measure their
size, passed. Found in G5b, when the shell test first opened the face under a
virtual display to right-click a knob in it; the backend is WebView2 on
Windows alone now. The shell test's check runs the page in the plugin's own
WebKitGTK (`xvfb-run -a`), and what it cannot do is press the X server's right
button: the web view is a child process's window, beyond JUCE, and the
container has no XTest tool, so it dispatches the contextmenu event WebKit
itself would at the knob's centre and reads whether the page prevents it.

**A linked section is one value held twice.** The hands (G6) did not give the
generator a "linked" switch: layer B keeps every field it had, and a linked
section is one whose B values are kept equal to A's - every hand on a linked
control writes both layers (`handSet`), the rack's linked modules are copied
into B's on every sync, and a setup without a section's B fields loads B as A.
Two things followed that were nearly missed. While B is on the panel, layer
A's control values are kept aside (`panelKeptA`) and put back when A is shown;
a both-hands write has to update that copy too, or showing A again puts back
the value from before the write, and the generator and the panel disagree.
And the rack's modules each have a link, but B's time stage was one object:
with the delay B's own and the chorus shared, B's stage would have swept its
chorus from wherever it last stopped, not with A's. So a shared module in B's
stage is A's to the sample, copied after each tick (`timeShare`, page and
core), and parity holds a shared module beside an own one to Together's sound
exactly. The link itself is not stored: it is read off which B fields a setup
has (`linksOfSetup`, `scope::restoreSetup`), and then settled on the values
loaded (`linksSettle`, the owner's call): a section with B fields is the hand's
own only where one of B's values differs from A's, or a routing on it has its
own upper-hand depth. Read off the fields alone, every code saved before G6 -
which wrote every B field whatever it held - loaded every section as the
hand's own, and Crossed hands, whose hands are one but for what each reads,
showed *Upper's own* on three sections with nothing different in them.

**A routing's depth on one hand is a second depth, not a second routing.** On a
section each hand has its own of, a routing has the lower hand's depth in
`amount` and the upper's in `amountB`, and a hand without it has nought there.
Two routings of one pair would each have a fade and a key (`routeKey`), so a
hand's depth changed would have faded a new routing in. The upper's depths are
stored beside `mod` as `modB`, in `mod`'s grammar, as `modSilent` is, so `mod`
keeps its grammar and an older reader plays every routing at the lower's
depth. The stage's routes take the same shape: at two Picture amounts the
upper hand's push is its own depth, and the loop's combined route asks B's
value of its parts whenever any part has one (`perHand`), with or without a
layer fade or pictures of their own - and asks it of the shared picture
unless those pictures are live, which the first version did not, and the
fuzzed matrix runs found.

**Parity reads the page while it runs.** `core/tests/parity.py` lifts functions
out of `web/scope.html` each time a harness starts, over ten minutes and more,
so a page edited while it runs can fail a harness halfway with an error that is
not the core's. Run it once the page is still.

**A fix held to parity alone can miss the site's bridge.** A synced delay
warbled under a MIDI clock, and the 6 Nov fix (`DELAY_SYNC_SLACK`, a time sent
again only past two per cent) was checked by parity, which hands the core
each tick at its exact time. The site never did: the worklet can only give the
core a message at the top of a block, so the core's clock timed every tick by
the block it arrived in, and a browser hands messages over in bunches. The
tempo read from those times swung by several per cent, past the slack, and
each new time glided the read head - 450 to 630 cents of warble on the
default brain, none on `?brain=js`, whose clock reads the port's own
timestamps. Each port message now goes over with its time on the audio
context's clock (the context's `getOutputTimestamp` pair maps the page's
clock onto it), the worklet tells the bridge each block's time, and the
bridge works out how early each message came, less the least seen lately so
that the output's latency does not push the bar back (`Instrument::Event`'s
`earlyMs`, nought in the plugin, whose host places each message at its own
sample). `braintest.py` hands exact ticks over 40 ms at a time and holds the
repeats' pitch still, with the times withheld as its null; it is the first
check of the clock through the bridge rather than beside it. The general
lesson: where the page and the plugin reach the core by different roads, a
parity pass covers the road parity drives, and the other wants its own check.

**Silent until a note, on the site as in the plugin (10 Nov).** On the site
the generator used to sound with no note while nothing was plugged in
(`keyboardPresent()`: a port, or the screen's keys), so a visitor heard a
steady drone from the first press, before a MIDI port had had the time to
connect. The owner's call: the site waits for a note as the plugin does. The
gate, the chord (`polyWanted`) and so the layers no longer ask whether there
is a keyboard; the page no longer sends the instrument `keyboardPresent`, so
the instrument, told nothing, is the plugin's; and `keyboardPresent()` is left
answering one question, whether the Playing line has anything to show. What
5m-i was guarding against, a blank screen with nothing to explain it, is now a
line on the empty screen until the first note (`syncPlayHint`): an element over
the trace, never drawn into it, since the phosphor grid, the photocell and Scan
would read a sentence drawn there; on the site only, as the plugin's notes come
from the host; not over a microphone; and gone for the visit once a note has
played, so it never sits over a release's fade. `soundstarttest.py` holds it on
both brains, reading the silence after a press that is not a note, since the
press is where the drone used to begin.

Some thirty-five suites had leaned on the drone for something on the screen, and
moving them to a held note (`corpus.held_tone`, or a `midiNoteOn` where one
note will do) turned up four things worth knowing:

- *Some were reading less than they said.* `noisetest.py` called pink noise
  heard because the screen had a level, but it loaded the setup with
  `restore()` alone, which never reaches the site's instrument: the level was
  the instrument's own sine. It loads as a preset is loaded now and counts the
  noise's crossings, with the sine's as the null. Several readout checks
  (`actest`, `taptest`, `harmonytest`) need a signal for the line to name a
  stage at all, and a just fifth read *settled* on silence as well as on the
  fifth. In `washtest.py` only the nulls went red on the empty screen: every
  fade passes when there is nothing to fade.
- *A note is not the drone.* Its level is the Level times the amp envelope's
  sustain (0.7 by default), and a note takes its sustain as it starts, so a
  check on an absolute level sets the sustain and strikes again, or raises the
  Level. Its pitch is the key's in Poly, which the page opens in, whatever the
  slider says, and a setup loaded over a held note in Dyad makes it a unison:
  `held_tone` presses Mono, by its button, since `setMidiMode` from a probe
  never reaches the instrument. With a note held the note is the truth, so the
  lag's lock reads the key, not the signal (`lagtest.py` turns *Note as truth*
  off to test the estimator).
- *Settings copied from the page carry the keyboard.* With the chord no longer
  asking for a keyboard, the base (in Poly) hands over an empty chord
  (`voices: []`), and a core made from `genSettings()` in a test plays nothing
  under its own gate; `envtest.py` and `wasmtest.py` give their own cores
  `voices: null`, one voice, which is what they handed over before. The same
  in parity: its restore harness modelled the page with no keyboard, and so
  with no layers, and a split preset now lays out four lanes on the page, so
  the harness's keyboard is present and it lays out a layout's lanes as the
  instrument's `layOutPicture` does (the X-Y menus had offered the page a
  lane the harness refused).
- *A worklet that came up shut under a key.* On `?brain=js` a key struck
  while the generator had no worklet (the sound off and the panel shown
  again, which lets the old one go) was a message to nothing, and the
  worklet made when the sound came on started gated and shut, so the key
  stayed silent until the next. The drone hid it. `looptest.py`'s stability
  runs read nought at the speakers for four of seven seeds and passed every
  bound, since a run that hears nothing never passes one; the worklet is now
  handed the key's velocity as it starts (`heldAtStart`), and each run checks
  that the speakers heard something, which fails without it.
- *An arpeggiator left behind.* On the site's instrument, a preset with the
  arpeggiator on loaded over a held key, and then one with it off, leaves the
  generator at a tenth of its level or silent until the next key; on
  `?brain=js` the held key sounds at once, so the instrument and the page it
  is a port of differ here, on a path parity does not drive (loads over a held
  key). `rotatetest.py` walks every preset and found it; it strikes again
  after the walk. Not fixed here, and not new: the drone hid it. (Fixed 11
  Nov, and the page was wrong too: see *A key held through the arpeggiator*.)

**Output is on the heard pair, after the sum, and nowhere else (G7).** The
picture and the sound are one pair (P4): the heard pair is the lanes summed,
plus the score's voice. So a monitor's volume has exactly one place - the
last line of the generator's block, after that sum (`makeGeneratorCore`,
`scope::Generator`) - and anywhere earlier is on the lanes, which are the
screen, Scan, the photocell and the loop. The instrument hears an input as a
copy of its picture, so it puts the same stage on that copy (`Generator::hear`)
and never on what it draws; and in the band split it no longer asks the
generator for a heard pair it throws away, since that would have stepped the
Output's glide twice a sample. Two things made "the picture the same to the
bit" checkable rather than nearly so. A gain of 0.25 (the knob at 50) is a
power of two, so a float scaled by it is exact: once landed the turned-down
heard pair is a quarter of unity's to the bit, with no tolerance for a change
elsewhere to hide in. And the glide lands: within a millionth it is snapped to
where it was put, which takes 13.5 time constants from unity to a quarter -
270 ms at 20 ms each, 101 blocks of 128 at 48 kHz, not the "a few time
constants" a first draft of the check assumed, which read a gain still 0.0002
away. Reading a glide off two runs'
ratio, skip the samples too small to divide by, and divide each step by the
gap it spans: a gap of four samples looked like a zipper three times over.

**The Output is no part of a setup, and three places keep it instead.** The
owner's recommendation, taken: a preset or a code loaded must not change how
loud you listen, and a field in `SETUP_FIELDS` would be laid back to unity by
every load (`Object.assign` over the defaults). So the site's browser keeps it
(`scope.output`, read once at boot and wrapped against storage refused, as the
Size is; not read in the plugin, where the project's must win), the plugin's
state carries it beside the setup (`pluginOutput`: the instrument writes it
where it is not unity and reads it in `load`, never as a hand, since a load
clears the hands; the plugin's own save writes it always, so a project saved at
unity reopens at unity in an instance someone had turned down), and the page
learns it from the instrument's state (`hostOutput`) rather than from a hand.
On the site the instrument in its worklet is told the remembered value as the
page connects; without that it played at unity while the knob said otherwise.
The mirror of the hosted generator on the page needed telling too: it is made
after the knob is read at boot. MORPH_SKIP holds it out of the morph, and undo
never sees it because undo records the setup. A slider whose start is its top
also broke parity's allocation walk, which judged "moved" by where the walk
ended against where it began: it walks down from the top for that one.

**The Key is the note's, through its release (12 Nov).** The owner, on the
tine piano: a note is wide in both ears while held, and let go "the
duplication stops instantly", as if it left one ear. Measured at the
speakers (the monitor chain's clamp tapped with a script processor), the
heard pair's side over its middle was +9.9 dB held and 0 dB 33 ms after the
key came up, while the release had 450 ms to go; the base sine and every
preset without the Key on FM kept theirs. The cause was the Key (`midi.key`,
Expression's *Velocity* on FM): "nought when nothing is held", so the bark
the velocity put on the note went the moment the hand lifted and the rest
of the release was a bare sine. A sine whose right channel is the left a
quarter-period late (the quarter turn, `polyRound`) is a tone with a 90
degree difference between the ears, which is heard in the leading ear: hence
one ear. Rich, the same quarter-period is a different phase for every
harmonic and is heard as wide. So the Key as a routing hears it is now held
through the release at the last held key's velocity while the Envelope
(`env.note`) is above nought, and nought once it is not (`keyHeard`, and
`Keyboard::heard` in the core, which reads the envelope through
`NoteTarget::envelope`); `midi.key` itself stays the gate, which the
keyboard's checks read. What it costs: a routing from the Key onto the
picture holds through the release too, and drops when the Envelope does, a
step the fade eases. Two traps on the way. A compiled brain played on the
test's thread with no frames cannot show this at all: the tine piano's bark
is half its wave read off its own figure by Scan, and without frames there is
no figure, so the held note was within half a decibel of mono either way;
`widthtest.py` measures it at the speakers instead, and is serial for it.
And parity's keyboard harness reads the Key through the page's source, so a
source whose value became a function had to be lifted (`keyHeard`) and given
a stand-in Envelope, on both sides, or the harness would have thrown.

**The Width is the Output's twin (12 Nov).** The owner asked for a listening
width on top of that fix, and it is built exactly as the Output is: on the
heard pair and nothing else (`makeGeneratorCore`, `scope::Generator::widen`,
and `hear` for the instrument's input), no setup's (the browser keeps
`scope.width`, the plugin's state `pluginWidth`, the instrument writes it
where it is not a hundred and the plugin's own save always), a host
parameter after the Output in `kKnobs` (version 6), out of the morph and
undo. Three choices. It is on the sum before the Output's gain, so the Output
is still the last multiply and its quarter is a quarter at any width. At a
hundred the pair is passed as it is, not rebuilt from its middle and side:
(l + r) / 2 + (l - r) / 2 is not l to the bit, and a hundred has to be the
sound as it was; it lands there because it glides on the Output's one-pole
and snap. And nothing above a hundred: the tine piano's side is already ten
decibels over its middle, and widening past the figure would hand the
limiter the work. Its id is `stereoWidth`, since `width` was the pulse's.

**Every note in both ears, and the Width each note's own (16 Nov).** The
owner heard a second note move the first between the ears, in Dyad (the
right channel became the upper note) and in Poly (the outer notes lean 6 dB),
and asked why the sound could not just reach both ears
(`web/docs/both-ears.md`, which was never committed: the question and its answer are this
entry and the 16 Nov change in `docs/making-it-one-instrument.md`'s P4). The rule that made it was the heard pair being the
figure. What is heard is now a second mix of the same voices
(`scope::sound`'s `c.heard`, and the Dyad's `heardDyad_`): each voice in both
ears at full, its left behind its right by the Width's fraction of a quarter
of its own cycle, read from the ring the quarter turn already kept. Through a
plane of its own (`planeH_`), set and ticked as the picture's, so the rack
acts on both; the governor counts the second pass (and in Dyad the three heard
voices). Things learned on the way, each of which would otherwise be found again:

- *The picture stays the same to the bit only if nothing heard feeds back.*
  The limiter's reduction is handed to the picture meter, whose running-away
  verdict holds the stage's push; every note in both ears is up to 2.5 dB
  louder on a held chord, and on Bass under the pad a loud chord tripped the
  verdict where it had not. So the meter reads a limiter of its own on the
  drawn pair as it used to be heard (`Instrument::limiting`, `meterLimiter_`),
  never heard. With that, the drawn lanes, the grid and every reading are the
  same to the bit at any Width, across the bank (`core/tests/pieces/ears.py`).
- *A voice's ring outlives it on the left.* A voice dropped - its release
  over, or the governor's fade done - used to take its last quarter-period
  from the left in one sample, which for a low note cut by the governor is
  most of its level (`budget.py`'s step check went to 0.82). Its ring is heard
  out apart from the pools (`RingTail`), and summed among the voices in the
  order they were born, with its quarter frozen once it falls silent: a voice
  moves from the pool to the tails at the end of a block, and any difference
  in where it was summed was a bit of rounding that the reverb carried, so
  `render.py`'s "reading moves nothing" failed until the order was the same.
- *Effects ticked from `effect()` (the input drawn through the plane) must not
  tick the heard plane*, which only `block()` sets up: it crashed on a null
  pointer the first time.
- *A ring is no fixture for a turn.* With the quarter turn always on, a lone
  note in Poly is a ring, and a ring turned is the same ring:
  `layerplane.py`'s B note is on X alone now (the `xonly` role), and its
  screen-rotation check holds a fifth.
- *In Dyad the interval and the pitch can move in the same sample, and a note
  can change places.* Let go of the C2 under a held E4 and the pitch becomes
  the E's while the interval becomes a unison: option A's fading old right was
  advanced at the new pitch times the old ratio, so the E faded out five times
  too high (the owner heard it pop), and the lower place switched from the C2
  to the E at full over the E it was taking from. The old right now keeps its
  own pitch, and a note that goes on through the change - the upper let go of
  its lower note, or a lone note with one added under it - is handed over: its
  phase carried into its new place and the lower place's leaving and arriving
  notes crossfaded in a straight line, since two copies of one note sum to it
  where equal power swells it 3 dB (`handX_`). `ears.py` reads it both ways
  round at three Widths and in Mono, against a step fed in, and was red on the
  core before the fix; its lone pop was the low release, the high was fine.
- *A dyad's change of interval now starts the two phases in step* (option A of
  `one-to-two-notes.md`), the old right crossfaded out over 30 ms at equal
  power, before the voice chain; the heard upper note crossfades with it. So a
  dyad reached two ways draws one figure, and the lower note comes back as the
  ring it left as.

What it costs: the speakers are not the screen any more - a real oscilloscope
on the output draws each note's ring summed, not the figure; the heard limiter
works harder on chords; and the second plane, with all four time modules on,
takes the generator from 17 to 28 ms a second of audio natively (31 to 55 with
the plane's 4x shaping too). The Quarter turn's switch went with it: always
on, and an old code's `polyRound` is read by nothing (codes are keyed, so no
decode pass). The Width no longer touches an input drawn: it has no notes.

**A module switched on starts from silence (11 Nov).** The delay's lines, the
chorus's, the phaser's states and the reverb's network are written only while
their module runs, so a module switched off kept what it held, and switched on
again - by its switch, a Mix brought up from nought, a preset, the layers coming
back - played it: the delay the moment it was switched off, with its feedback
going round, and the reverb a tail of up to nine seconds. The owner's call: on
is from silence. Each pair's modules note which of them ran in a block
(`timeRuns`, `ran` and `was` on `makeTimeFx`, and `TimeFx` in the core), and one
that ran in neither this block nor the last is emptied before it runs
(`timeFresh`), lines, tone and cut memories, the glide's `dNow` and the wow's
phase - so a switch-on is the first time over again. It is asked as the pair is
stepped rather than worked out in `planeSetup`, because only the block knows
whether B's pair is stepped at all, and a B that was not stepped while the
layers were off comes back emptied the same way. The sweeps are not emptied:
they are not sound, and a shared module's sweep is A's (`timeShare`). The
rejected way was to write the lines while off, so a Mix brought up from nought
echoes the last few notes, as a hardware delay does; that is a delay and a
reverb run every sample while off. What it costs: two seconds of delay line a
channel cleared in the block a delay comes on, about 0.7 MB at 48 kHz, on the
audio thread with nothing allocated. `delaytest.py` holds it on every module and
every way a hand has one, `parity.py` on the page's runs and the core's, each
with a null that keeps the line.

**What a switch kept belongs to the sound it was kept from (11 Nov).** The
rack's switch keeps a module's Mix (the Plane's shaping and its turn) to put
back, and kept it for the visit: switch the delay off, load another preset,
switch it on, and the first preset's Mix came back; with two hands, what the
upper hand's own delay kept came back on the lower's. It is kept per hand now
(`fxKept[hand]`, `fxHand`), and anything that goes through `restore` forgets it
(`fxForget`): a preset, New, a code, the plugin's state taken back. Undo's steps
carry it (`undoNow`, `putBack`), so a step put back puts back what its switches
had, rather than forgetting it as a load does. The switch is the page's alone:
the core and the plugin's panel have only the Mix, which the switch moves.

**A key held through the arpeggiator (11 Nov).** Found on the site's instrument
by `rotatetest.py`'s walk, and taken there for the core and the page differing:
on the instrument, a key held through an arpeggiated preset and into one
without played at the first preset's sustain until the next key, and on
`?brain=js` at its own level. They did not differ. The arpeggiator steps on the
audio's clock in the instrument and on the page's timers on `?brain=js`, and the
walk loads every preset in one synchronous evaluate, so the page's never
stepped while the instrument's did. Given the time - loads a frame or more
apart, as a player's are - both left the key on the last step's envelope: the
step struck it under the arpeggiated sound's envelope, a setup restores the
arpeggiator after the envelope, and switched off with keys down it gave the
generator the keys with the gate already open, which a note's envelope takes as
nothing new. So the page was the wrong one too. Both now strike what is held
when the arpeggiator is switched off after a step (`arpSet`, `Keyboard::setArp`),
the gate closed and opened as a step does, and not when it is switched off
inside the gather, before a step, when the keys were never taken from the
generator. Two lessons. A probe that does everything in one evaluate sees a
page whose timers never fire, so a difference between the brains found that way
wants the same probe with time between before it is called a port's. And a
setup loaded over a held key still leaves the key's envelope where it was
struck (*A note is not the drone*, above): fixing the arpeggiator does not
change that, so `rotatetest.py` still strikes again after its walk. That is
the owner's call (11 Nov), not an oversight: a setup loaded over a held key
does not strike it again, so a held note keeps the envelope it was struck
under until it is played again. `arptest.py`
holds the strike on the page's lines and the level on both brains, with a key
struck under a lower sustain as the null; parity's `arp-off-held` holds the
core to it, with a page that does not strike as its null.

**The morph and the glide walk one list, and the view is out of it (G8, 11
Nov).** The owner's call: a slide between two sounds leaves the timebase, the
zoom and the trigger's level, position and holdoff where the player set them
(`MORPH_VIEW` in `MORPH_SKIP`, and `kMorphIds` without them), and the tempo
stays in, since it is heard. Where the line falls is a judgement, said at
`MORPH_SKIP`: the zoom and the timebase do reach what Scan reads, but they
frame the signal; the trace filter, the AC corner and the lag change it, and
stay. Three things followed that a reader would otherwise find the slow way.
The preset glide (`glideFrom`) walked `MORPH_IDS` too, so a preset's view
landed at once rather than gliding - one list on purpose, since two notions of
which sliders are the sound would drift. (The glide went on 11 Nov: a preset
lands whole now.) Parity's made-to-be-read morph lines
used the trigger level as its slider two thousand steps wide and the timebase
as the one found out of layout order; taken out of the walk, those lines walk
nothing, and page and core agree on nothing perfectly well, so only the
explicit value checks after them would say so (they use the modulation envelope's
attack and the voice filter's cutoff now). And a timebase fixture over 8 on the
test tone is put back to 8, the buffer having no room for it, which reads at
first exactly like a morph that moved it: `setupmorphtest.py` keeps its
timebases at 8 or under.

**The Envelope's dot is told where it is, not left to guess (11 Nov).** The
owner saw the dot on the Envelope's card "jump across the view with no
apparent reason". A trace of it every frame, on both brains, in Mono and Poly,
found four reasons, each in the guess it made of the stage from which way the
level moved. The level is the curve times the note's velocity, so at velocity
100 the attack stopped at 0.79 of its stretch and the decay began half-way
along its own. `gated`, taken for a key held, says whether the envelope is in
force at all - always, since the site waits for a note - so a release was
never recognised: it fell as "held" at the hold's middle and jumped home at
rest. The level reaches the page a batch at a time, and the frames between two
batches saw it still and called it held, so on the page's own brain the dot
flicked from the attack to the hold and back several times a note. And in
Poly the level is the loudest voice's, which no direction of travel can
place. The generator now sends back, with the level, the stage and the
velocity of the envelope it reads (`envelopeLeading`, page and core; the
worklet's message, `scope_state`'s places 10 and 11 and `brain_readings`' 11
and 12, which were noughts kept since G2), and the card places the dot by the
stage, draws the curve at that note's velocity, so the dot - the level itself,
which is what a routing from it is given - sits on the line, and waits at the
end of the release at rest, so the only jump back is a note struck. A release
from above the sustain comes down to the line. Parity holds the stage and the
velocity to the core's in every generator run. `modrowtest.py` reads the dot
every frame and requires the stages in order, only forwards, on the curve, on
both brains, Mono and Poly, following Play and its own; and over notes in a
row, back only into an attack. Its null is the old guess put back in the
page, which fails both. In the plugin the page was sent none of these, so its
dot never moved there until 12 Nov: the four (level, gate, stage, velocity)
now follow the oscillators in `lfos.bin`, and the shell test watches the dot
go round a note on the plugin's own face (`plugin/PLAN.md`, which also lists
the readings the plugin's page still never gets).

**Switching the photocell on is not patching it.** `setPhoto(true)` registers
the source and leaves the reticle where it was, by default in the dark, so a
probe that switches it on that way and routes it reads nought, moves nothing,
and concludes the photocell is not heard. The card's path, `routeFromCard`,
presses its switch, which lands the reticle on the figure (`landPhoto`); that
is what a player does, and through it a photocell on the frequency takes a held
220 Hz to 280 on the site's compiled instrument. Probe through the player's
path, or call `landPhoto` too.

**A probe for words must read the page's text whole, not its text nodes.** "the
<i>Picture</i> tab" is three text nodes, and a line break inside a sentence is
a newline and indentation, so `wordstest.py`'s check for retired places takes
the body's `textContent` with scripts and styles removed, collapses the
whitespace, and matches globally, so a failure names every stale line rather
than the first. Its first null plants a sentence with the tab's name in a tag of
its own and across a line break for exactly this reason. Run against the page
before G8 it found six, all of them lines a player reads.

**Counting allocations on the audio thread: wait for the meter (G8).** The
second review measured 32 allocations a block; counted after twenty seconds
of play it was 42 to 98. The picture's meter answers only once its fifteen
seconds of history are full, and from then its medians made a list each
frame, so a count taken in the first seconds misses a third of the cost.
`block_alloc_cpp` plays twenty seconds before it counts. Four things that
allocate without looking as if they do: a `std::string` past fifteen
characters (the rack's four sides joined were nineteen; a `std::u16string`'s
own buffer holds seven), `std::stable_sort` (it asks for a buffer: the
arpeggio and the score sort by insertion now, which is as stable), a vector
of lanes resized down (the lanes it drops are freed, and the next frame that
wants them makes them again, so a lane count is changed only by a hand), and
`std::function` handing back a vector (the capture's source writes into
lanes it is given instead). A check that counts after a warm-up cannot see a
reservation taken away when the warm-up fills it anyway; those mutants are
equivalent for a steady block and are said to be in `plugin/PLAN.md`. A
block in which the host moves a parameter still allocates, for the hand and
the state the page reads, and is the counter's null. And memory handed on
has to be checked for what it still holds: a retired voice's quarter-turn
ring and shaper go to the next voice born, which nothing compared with the
page, because the page never hands anything on; `block_alloc_cpp reuse`
holds that voice to one that made its own, to the bit.

**The program's number is where the sound came from, not what it is (G8).**
The plugin keeps it beside the setup (`pluginProgram`) and shows it again on
reopening without loading it, since the setup is what sounds. Only the
host's list and a bank sound or the plain sine loaded on the page move it;
the page names which as the second argument of `scopeSetup` (the preset
menu's value), and the site's instrument ignores it. An edit, a code pasted,
a saved sound and undo leave it: the host's list cannot say "edited" or
"none", and a host that sends the saved program back as a project opens must
find it unchanged, or it loads the bank's version over the project - which
is what a missing number did. The page's header saying Custom is the honest
place for an edited sound. A known limitation: a project reopened in the
plugin says Custom there even when it is the program untouched, because the
number does not say whether a code was loaded after it; the host's list is
where the number shows.

**A hand on a host's parameter is a change gesture, and its value goes from the
message thread (11 Nov).** A host records touch and latch automation by the
gestures round a parameter's moves, and the face sent only values. Now every
move the player makes of one of `HOST_PARAMS` is inside one (`hostGestures`,
`scopeGesture`, `ScopeProcessor::pageGesture`): a press on the knob or slider
begins it and the release ends it, a key or the wheel begins it at the first
step that moves it and ends it 400 ms after the last, and Type a value and Reset
are one each. Five things a reader would otherwise find the slow way:
- *JUCE's VST3 wrapper takes a gesture only on the message thread*, and a value
  set from the audio thread goes to the host through the audio's own changes,
  on another clock, so a gesture's end could reach the host before its last
  value. The page's move of a host parameter used to reach the parameter from
  the audio thread (the instrument's `sliderMoved`, as the queued slider was
  applied); it is set in `pageSlider` now, on the message thread, between the
  begin and the end, and the audio thread knows it for the page's own by
  `pageSet_` rather than taking it for automation and sending it back.
- *The release's end waits a turn* (`setTimeout`), because the knob's own
  pointerup handler still sends a value - two taps put it back - and a window
  capture listener runs before it. Ended at once, the reset value came after
  the end.
- *A gesture begins at the press, not the first move*, as a host's touch
  holds the value from then; a press with no move is a begin and an end with
  nothing between, as JUCE's own sliders send. A value sent while a hand is
  still on the control and no gesture is open (after a load ended it) opens
  one: `hostSlider` asks `gestureHeld`.
- *Type a value probed the whole range through the instrument*: it finds the
  value whose reading is nearest by moving the control and reading it back,
  and every probe was sent. It probes quietly now (`hostQuietly`) and sends
  where it lands, once, so a host recording touch does not get a sweep of the
  range in a few milliseconds.
- *What is not a gesture*: the host's own automation (applied while
  `hostSync.applying`), a load and the preset glide. A load ends what is open
  before the setup is sent; the window losing focus or being hidden ends it and
  lets every hand go; the plugin ends what a closed window left open. The
  plugin's count means a page that sends a begin twice or an end unbegun cannot
  nest or orphan one at the host.
`hosttest.py` holds the page with a real mouse and keys against the fake
bridge's log; the shell test drags, keys and types on the real face in the
plugin's web view and reads what a host hears through an
`AudioProcessorListener`. A known gap: the hidden page's end
(`visibilitychange`) is not driven by either, as no test can hide the page.

**The level and the cutoff glide a sample at a time, and a host's move of them
is not walked (11 Nov).** Each hand's Level and voice-filter cutoff glide on a
20 ms one-pole a sample at a time, as the Output has since G7 (`levelsStep`,
page and core), the cutoff in its logarithm so an octave takes as long
anywhere. The instrument used to walk a host's move across the 128-sample steps
its block held (`rampTo`), which is a walk at a block of 512 and none at 128;
for the three that glide in the generator (`amp`, `vcfCut`, `output`) it no
longer walks, or the sound would depend on the host's buffer again - the shell
test holds it the same to the bit at 32, 64, 128 and 512. Only the slider's
value glides: what modulates either rides on top unsmoothed, so an LFO on the
cutoff sounds as it did. Three things to know. A voice reads its hand's
glided values off the hand's `VoiceFx` (`vx.level`, `vx.cut`), so a harness
that drives `sound` or `vcfCoef` alone must hand them the slider's
(`functions_js.mjs` and `functions_cpp.cpp` do). The filter's coefficient cache
must be keyed on the glided cutoff, not the slider's: keyed on the slider it is
worked out once at the move and held at the old cutoff for good wherever
nothing else moves the coefficient, which is the ungated dyad - and in a chord
the filter envelope moves it every sample anyway, so a run of chords alone
could not see it (parity's `level-dyad` is for that). And a glide checked
against "the pole's share of what was left" must allow the snap, the last step
of up to a millionth that lands it exactly where it was put. A Level put to
nought no longer silences a tone in a sample: it takes about 0.27 s to land,
so a check that stops a tone that way to hear what follows it must wait for
that, or read the difference from the same stop without the thing it is
listening for - `workletharness.mjs`'s delay check heard the tone's own tail
as the repeat until it did the second.

**A routing that switches a stage on switches a delay in (11 Nov).** The owner
gave the mod wheel to the Picture amount, and moving it under a held note
broke the sound up. Measured before anything was changed, on the site's
instrument and in the core alike: a sweep that stayed above nought stepped
the heard sound no further than the note alone (0.035 from one sample to the
next on Harmonic tone, either way), and one that reached nought stepped it by
0.5, at the sample the amount arrived at nought and again where it left. The
stage's five routes are dropped at nought and made again as it leaves, and a
routing on the fold or the twist switches the voice's shaper and the plane's
non-linear stage on with their knobs at rest. Both run oversampled, and an
oversampler is a filter about 32 samples long, so switched straight in or out
it moved the whole wave by that much in one sample. It was not zipper, which
the depths stepping at the picture's frame rate could have been: no step rose
above what the stage's own reads already step by. It was not a recompile
losing state either. The allocation was real (fifteen a picture frame while
the wheel moved), but on the site it lands in the module's own memory with no
lock to wait on, and nothing heard came of it.

The stages now crossfade over the tone's `switchMs`, ten milliseconds, a layer
or a pair at a time (`shapeFade` and the pair's `nlIn`, page and core), their
histories emptied as they come in, since what they held is from the last time
they ran, and then run unheard for 64 samples while they fill. That second
part was found by the first version's own check: an emptied filter fed a
wave that is already there makes an onset of its own, and heard at even a
sixteenth of the crossfade it stepped the dyad by 0.056 against the note's
0.032, at the 31st sample after the switch. At rest, in or out, they are what they were to the bit, and a
core's first block starts them where they are asked, so a render with the
drive already up is not a fade from dry. It mends every switch of the two,
not only the wheel's: a routing made by hand on the twist, the drive leaving
nought, the pedal on the amount. Parity holds the page's generator to the
core's through switches mid-sound and one reversed mid-fade, the step held to
what the note alone steps by, with `switchMs` at nought (the switch as it
was) as the null; the instrument's `wheel picture` runs and `wheeltest.py`
hold it through the wheel itself. Two more were found on the way. The site's
page sent each wheel step twice, as the port's bytes and again as a hand on
the slider they moved, so the instrument kept a hand and published its whole
state at every step: `hostSlider` now sends no slider that a port's bytes
moved. And the matrix made the stage's routes afresh for every step of the
amount, which it now moves in place (`setStageAmount`), held to the page's
freshly made routes by parity's `wheel` runs. The lesson: a routing at a
depth of nought changes nothing only on a stage with no latency. Bendtest's
"switched on at nought is the plain wave to the bit" is true of the bend; the
shaper and the plane were never such stages, and drivetest says so, "the
voice 31 samples late". Three checks read across a switch and moved with
it, each for a reason of its own: worklettest's mirror was read in the
block after it was asked for, and is read once the crossover is through;
its filter was read in the block that switched the shaper out, so that run
switches straight (`switchMs` nought) - and its 0.546 is not a sine's, as
its comment says, but the FM'd saw the run before it left playing; and
`block_alloc_cpp reuse` struck its note at once after turning the drive on
in one history and not the other, so it lets the shaper cross in during a
block of silence first.

**A route held across a block is a staircase, and on the FM depth every stair
clicks (12 Nov).** The owner, on the site, on the Bass under the tine piano:
"when I play a note it clips or something at the start of every sound, very
similar to how something sounds when it's getting hung up on the audio
thread." It sounded like an overrun and was not one: recorded after the
worklet at real time, the frames came without a gap, and the blocks the
worklet took 2 ms or more over (by its own clock, which counts whole
milliseconds) were as many on the commit before, 320, as on the live one,
349, in the same run of notes. Nor was it a regression. Offline, on
the compiled core, the bass's E2 stepped by 0.78 from one sample to the next
at sample 128 against 0.012 when steady, the same to the last digit on the live commit,
on the one before it and on f8cad3a, which made the preset on 8 Nov. The
cause was the routes. A route from a source that is not an oscillator - the
Envelope, the Key, a controller - is a value the matrix works out at a
block's top (the core's step, the worklet's block), and the generator held
it flat across the block. A note struck in a block plays that block with
the routes as they were before it, the Envelope and the Key at nought, and
at the next top the tine's two routes, `env.note` and `midi.key` onto
`gen.fm`, put the depth up by about three at once - on the bass too, which
has no FM of its own, since a routing reaches both hands unless it says. On
phase modulation a step of the index is a step of the wave: +0.42 to -0.35
in one sample, every note. Play's Velocity on FM does the same to the plain
sine. The 20 ms glide the picture's pushes have was not the answer, since
the page had said why a route by hand steps rather than lags: it would have
softened the tine's bark. So each slot's held routes are walked in a straight line to where a
block puts them over that block's 128 samples (`heldAim`, the tone's
`heldRamp`, page and core), arriving at its last sample: at every block's
end the note is what it was with the step, to the bit, and between it is
the line. The bass's onset is 0.017 against its steady 0.013, the tine's
corner 3.3 times its steady note's where it was 11. `notetest.py` holds
both hands and the velocity FM, each against the step at the block's top
as it was (`heldRamp` nought) as its null. The tine is held by its corner
(the second difference), not its step, because its bark steps by three
times its steady note with the walk or without. The lesson: a value that
moves once a block is a staircase whatever reads it, and only what reads it
decides whether the stairs are heard. A cutoff or a level hides them; a
phase or an FM index does not.

**The hearing runs only while something hears it (second review, part 2).**
The parked hearing family - pitch, brightness, the four bands, width, flux
and the onset - analysed a 4096-sample window every frame on the page and
every block in the plugin whether or not any routing read it. On the plain
sine at 48 kHz the instrument took 3.8 per cent of a core with it and 0.64
without (two notes held, 5.0 and 1.0), and on the page it was 0.36 ms of
every frame on a fast machine, about 2 on the reviewer's. It now runs while a routing
heard comes from a `hear.` source - in the setup, fading out, or the
stage's - and a source silenced in Routings is not heard (`routedFrom`,
`Matrix::routedFrom`, which asks at the step's own time rather than the
matrix's last frame, because a fade's end can fall between them). Nothing
on the face reads the readings but a routing: the meter reads the page's own
level, and the lag's lock and the readouts run the estimator on their own
windows. Two things worth knowing. A first window after a rest is taken as
it stands - the bands, brightness, width and pitch go straight to what it
reads, the flux is nought and the estimator is asked at once - because a
follower that had been running on a steady sound would be there, and
gliding from wherever the hearing was left would be a sweep nobody played;
what it cannot know is a sound that was changing while it rested. And a
stopped scope is not a rest: stopped and started, the readings run on from
where they were, as they always have. `hearingtest.py` counts the windows
analysed (`hearing.runs`) against the frame's own calls, so a stalled page
cannot pass the unrouted check by doing nothing; parity's `hear-rest` and
`hear-heard` hold the page and the core to each other, and the instrument's
own count is held natively.

**Dead code is found by what reads it, not by what names it (second
review).** The sweep that took out the page's dead fetches, rules and
helpers found three ways a name looks unread and is not: `el[id + "Value"]`
(the envelope table reads `glideValue` so), `el[group.dataset.place]` (a
section's `data-place` names the column it is put in - `settingsLeft`,
`measureSide`, `pictureLook` and others are read only so), and a class built
from pieces (`"env-handle env-" + kind` styles `.env-corner`, `.env-time`
and `.env-bend`). And a name a test reads by `el.` is still read, if only by
the test: those stayed fetched - `oscGroup` among them, which the sweep took
out on a grep that printed only each name's first three readers and put back
when `voicefxtest.py` and `bendtest.py` threw. A comment is not a reader: the scan that
found the dead rules strips comments first, or `.colophon` is kept alive by
a sentence that mentions a colophon.

The crossfade has a price, and the plugin's shell test found it. Bridging a
stage's latency is a slide or a step, nothing else: the 63 samples of the
shaper's and the plane's oversamplers, crossed in 10 ms, bend a held 220 Hz
note's pitch for two periods and dip it 1.7 dB, where the straight switch
was a step of half the scale ringing at the top of the band. The stage's own
echo replays that onset 375 ms later at a sixtieth, and the shell test's
"the wheel half way shakes nothing", which read the second half of 0.64 s
of a held note for under 2 cents peak to peak, read it: one period 0.19 of a
sample short and the next long, 3.09 cents. The echoed click had moved no
upward crossing, so the old instrument read 0.00025 at every timing tried.
It is the stage, not the wheel: with the echo's route taken out it is gone
at twelve timings of note and wheel, with the amount set by hand at the
same moment it is the same to the period, and its size, 1 to 5 cents, is
where the echo's opening falls. The check now holds the wheel to the amount
set by hand, period for period, with the wheel half way on the vibrato as
its null (16.8 cents apart). A latency that does not change - the plain
path always delayed by the stages' 63 samples - would remove the slide too,
at the price of every sound being later than it is, and was not done.

**To end a burst in a sample, route the amplitude to nought; the Level
glides (11 Nov).** Four suites made a burst, or silence, by putting the Level
to nought, and once it glided (above) each read the burst's own 0.27 s tail as
what followed it: `timetest.py`'s repeats were 3.3e-2 off for 1.5e-8,
`reverbtest.py`'s Mix of one 1.76 times a half for 2.000000, `delaytest.py`
heard every module replaying over a silence that was still a tenth of the note,
and `phasertest.py`'s "the resonance rings" read the sine itself at 0.89 and
passed with the phaser's Mix at nought. A routing on the amplitude (`gen.amp`,
held at -1, full depth, unipolar, B's half too) rides on the Level unsmoothed and
only ever ducks, so it is nought from the next sample, as nought on the Level
used to be; each suite's `STOP` is that, and they read again exactly what they
read before the glide. Two other ways were tried and are worse here. The
difference from the same run with the module's Mix at nought takes the tail
out but not the module's repeats of it: with a 150 ms delay and a 100 ms burst
whose tail lasts 270 ms, the second repeat's window held the first repeat of
the tail, and the delay's tone read 0.6028 for 0.5938, further off than
before. And a reference run in which the module never heard the note cannot
stand in for a module switched on again, because the chorus's and the
phaser's sweeps advance only while they are on, so the two come back at
different points of the sweep. A harness that can only send the worklet a tone,
as `workletharness.mjs` does, has to wait out the 0.27 s before it calls
anything silence, and read the difference before that.

**A check that fails now and then is measuring something that moves (12 Nov).**
Four of them, each found by reading what varied between runs rather than by
running them again, and each mended in what is measured rather than in the
bound:

- *A fifth in equal temperament is a different figure every second.* G2
  against D3 turns through its shapes at 3f1 - 2f2, a third of a hertz, and
  twice a turn closes onto itself at half its length: one run laid 79 to 218
  pixels of A's ink a frame. `inktest.py` read the most over half a second
  against a bar inside that range; it reads over a whole turn, worked out
  from the notes. Its pixel counter also gave charcoal's anti-aliased edge,
  (66,62,59), to olive, 30 away against charcoal's 52; a pixel nearer some
  ink's half-tone than its nearest ink is nobody's now.
- *A timer is not a clock.* `honestytest.py` read movement as this window
  against the one the last `setTimeout(250)` took, and those came 252 to
  340 ms apart, so the reading grew with the machine's load. Two windows a
  quarter second of samples apart, taken together from the ring, read the
  sound and not the scheduler. What is left on the reverb's check is the
  sound's own run-to-run spread, which the commit that made the change
  gives in numbers.
- *A steep edge makes correlation a phase meter.* Half a sample of phase on
  a 220 Hz ramp costs 0.007 of correlation, so "correlates past 0.99 at the
  phase found" was a test of the estimator's sub-sample accuracy, which
  varies with where the note falls against the samples. `handtest.py` finds
  the best-fitting phase and holds the phase found to it.
- *A pitch over a whole span counts a gap as cycles.* Three render quanta of
  silence in 8192 samples read 441 Hz as 421. `braintest.py` takes the mean
  of single periods near their median, and says how many it left out.

**A read that moves its own push needs a scale that cannot run away (11 Nov).**
The picture stage's swell was a hand's Glow on the fold, and its
inconsistency was the loop through the hand's own picture: the fold enlarges
the figure, which raises the coverage, which raised Glow against a range whose
top followed at once - so a held chord swelled and collapsed every four to
eight seconds with nothing played (`the-picture-amount.md`). A slow, wide range
alone left that loop swelling; what stops it is a read whose gain, against the
push it makes, stays under one. The fold multiplies a figure's coverage, by at
most about 0.12 of a log unit a point of fold on the steep part of the curve
(measured on the owner's chord, from 0.41 lit at no fold to 0.98 at 15), so
the level is read on a log scale (`stageLevel`): there the most a full push
can add is a bounded share of the scale whatever the figure's size, and at the
routes' top the loop's gain is about a half. A linear scale out of the same
quarter screen had a gain near two on the steep part, and a held chord jumped
to a swollen state it then kept or left by chance - bistable, which is the
same inconsistency in another form. `responsetest.py` holds a held chord to
rising under 1.5 dB from six seconds on, split at 75 and unsplit at 100;
today's stage rose 5.1 and 6.7 there. Three more were found on the way. The
reads used to take the slewed coverage, and the slew's two swings a second
was a Rise no Rise could beat, so they take the raw reads and the Rise and
Fall are the smoothing. Motion over the light present made any soft note a
full Motion, so it is the changed light itself, on a fixed scale; a small
figure moving is a small Motion now, which parity's "a moving picture" check
had to be told. And the breath was first added on top of the push, which a
Level near one clipped flat; it is a crossfade towards the wave instead, so it
rises from a settled Change and dips under a Level, and never leaves the
push's range. The suite renders the owner's sequence through the compiled
core offline rather than on the page in real time: parity holds the page to
the core, and offline the swell of one run against another at Picture nought
is the same every time.

**The picture's pushes glide at the destination (11 Nov).** The loop's
combined route into a generator slot is a held value, stepped once a picture
frame, so the fold and the echo's level stepped sixty times a second under
whatever the stage meant. Each slot's push now glides on a 20 ms one-pole a
sample at a time in the generator (`LOOP_GLIDE_MS`, `loopGlideStart`, page and
core), as the level and the cutoff do; a route says it is the loop's
(`loop`, a second bit of the wasm route's flags), and only the loop's glide,
since an envelope or a held note's velocity routed by hand is meant to step.
A slot no push reaches forgets where it had got to, so the wheel taking the
amount to nought and back starts the push where it is asked, as the stages
the push switches in start where they are asked - the wheel's crossover is
the shaper's and the plane's, and the glide does not move it.

**The constellation is drawn on the main thread, and only the page's brain
hears it (12 Nov, ways-to-draw step 2).** The prototype draws each held note's
figure at its own place instead of the one figure. The obvious home was the
generator, a figure a voice, but on `?brain=js` the generator runs in a worklet
and is the compiled core unless the address also says `?core=js`, so a voice's
own samples never reach the page; reaching for them is a change to the core.
So `drawConstellation` makes each figure from what the page knows - the voice
lists it sends, an envelope a note run here against the hand's times, the
hand's shape and Level - and the voice's chain after the oscillator (the
filter, the drive, Scan itself) does not reshape a figure. On the site's
default brain the instrument draws and reads its own screen in the core, which
nothing drawn here reaches: a constellation there would be seen and not heard,
so the choice there links to `?brain=js&draw=constellation` instead.

**It hides the one figure through the source, because `drawXY` and
`sourceFigures` are lifted.** `core/tests/tools/beam_js.mjs` lifts both into the
parity harness by name, where a new name either calls throws on the first frame
while the web suite stays green. So nothing in them changed: the tone source's
`figures()` (not lifted) answers an empty list while the constellation is live,
`drawXY` draws the graticule and no figure, and the frame loop calls
`drawConstellation` after `drawMain`. An empty list is not null, so the layer
pictures (each hand's own grid, the picture stage's) are off while it draws,
and both hands' Scan read the one screen.

**Scan's circle follows the picture, so nothing can be placed on it.** The
path is the grid's centre of light and its spread, read off-centre by
(0.35, 0.2) of the radius at 0.8 of it (`scanRead`). Figures laid on the circle
Scan is reading move the centre of light to the circle's centre, which moves
the circle by the offset again: the path walks away a radius a second. The
Clock place is a ring of 0.4 with figures large enough (0.32 held) that the
circle Scan then finds crosses every note, found by simulating the follow and
the read on the 64-cell grid, and `constellationtest.py` holds it on the page.

**A figure clear of Scan's circle is not silent.** By Pitch a middle triad sits
clear of the circle and Scan reads a tenth of the light it reads on the Clock,
but taking one of its figures out still changes the table by up to 0.25 against
0.33 on the Clock: `scanTables` evens every table to a peak of one, so the
blur's faint tails are played as a shape as loud as a figure across the
circle. The suite asserts the light and prints the table's change; whether
"clear" should mean silent (a darkness floor above the tails) is the owner's to
hear.

**On a 64-cell grid a small figure is a blob, and neighbours run together.**
Pitch's figures were 0.12 of the half-width at first; a chromatic run's figures
are a quarter apart on the middle ring, and at that size they touched and the
grid held four patches of light for twelve notes. At 0.09 they are twelve.
Counting the trail by patches of light needs the figures apart on the grid, not
only on the canvas, which draws them sharp at any size.

**To compare a frame drawn two ways, forget the beam's anchor between them.**
The X-Y beam shades a segment by its speed against a smoothed anchor kept per
display (`beamRefs`), so the same frame drawn after a different history lays
different light, and an "off is the same as absent" check comparing two runs
compares their histories. `constellationtest.py` stops the scope, takes
nothing held so the frame loop draws nothing, and before each condition clears
`beamRefs`, wipes the grid and draws the one frame thirty times.

**A menu only the page has cannot have an id.** Parity's `restore_page.py
--controls` reads every `select[id]` on the page and holds it to the core's
panel, range and options and all, so the constellation's three menus, which
the core has no place for, failed it the first time round. They have no ids:
the script finds them by `data-draw` into `el`, and the info line by
`SAY_KEYS`. Buttons and links are not read, so *Reseed* keeps its id.

**The constellation was removed on 14 Nov (stage 5, step 4), and the four
entries above are its record, not the page.** The owner's call (12 Nov): drawn
from a description of each note rather than its sound, it comes back after stage
5 drawn from each voice's real cycle sent from the core (`docs/ways-to-draw.md`,
"Removed, 14 Nov"). Two things worth knowing for whoever takes out the next
page-only feature. First, it stored nothing, so there was no decode pass to
write: a setup code made while it drew is an ordinary code, and the address it
handed out, `?draw=constellation`, is simply not read now. Before deciding a
removal needs no migration, make a code with the feature on and look inside it
(it is base64 JSON): this one held `v`, the shape, display, persistence,
timebase, poly, the quarter turn and the Picture amount, and nothing of the
prototype's. `drawgonetest.py` keeps that code as a literal and loads it. Second,
the check that nothing of it remains reads the page for the names it defined
(`constellation`, `drawConstellation`, `constellationLive`, `paintDraw`) as
well as its menus and options, and was run against the page before the removal
to see it go red on all three, because a check that only looks for the menus
would pass a page whose markup was taken out and whose frame loop still drew.

**A swell measured against nought can hide that the playing no longer makes
it (12 Nov).** The owner, on Crossed hands after the picture's response was
built: the swell they played for had gone. `responsetest.py` had passed it,
because it measured the fast run's level against the same playing at Picture
nought, and the left hand's chord was still flaring from its own strike when
the run began - so the run read as swollen when it added nothing. Measured as
the ear hears it, the run against the held passage just before it, the stage
as it was gave +4.1 dB at the owner's 47 and the new one -0.1 (and -1.5 at
75). Three things, in order of size. The left hand's own picture hardly
changes when the right hand plays (its level 0.84 to 0.85 over the run), and
the old relative read had blown that hundredth up to full scale, so read
honestly the loud hand had nothing to swell on: only the right hand's picture
knows the run, so Crossed hands crosses its Pictures as well as its Scan. The
soft notes before the run already lifted Change's push, and the run settled
while it went on: a dead zone of 0.1 on the level (`STAGE_CHANGE_DEAD`) and a
base that settles at a tenth a second fixed both, +4.1 dB again with the grace
notes at -0.4. And the weights' change to their reaches had made every stored
amount five eighths as strong without anyone moving it, which version 11's
decode pass puts back (`PICTURE_AMOUNT_V11`, page and core; parity holds the
two). The lesson for a check of a swell: compare the passage with what came
just before it, not only with the same passage at nought.

**A counter in the page's brain is a call parity lifts too (13 Nov).** Stage
5's inventory (`plugin/STAGE5-INVENTORY.md`) counts each per-frame step of the
page's brain, and the first version called `brainCount` directly wherever the
code was thought to be the page's alone - `applyModMatrix` among them, which
no harness lifts by name. The web suite passed all 97 suites over it.
Parity's matrix runner lifts the visual loop *out of* `applyModMatrix` as a
span, and threw. So anything added inside the page's brain, however small,
has to be callable from text evaluated with none of the page around it: the
counters are `globalThis.__brainCount?.(...)` for that reason, and run
`core/tests/tools/matrix_js.mjs` (seconds) before the whole of parity. The
counters themselves, per suite: `python3 tests/run.py --brain-counts DIR`,
then `python3 tests/braincounts.py --sum DIR` - until stage 5's step 6, which
deleted the steps they counted and the counters with them.

**A check that fails only in full runs is usually reading the machine (13
Nov).** Four checks did, and each was found by asking what besides the code
could move its number. `worklettest.py` judged the worklet producing by the
ring moving over a 350 ms timer, and the worklet's 1764-sample batches are 8.8
periods of the held A3, so every fifth batch is exactly 44 periods: a timer
stretched to 400 ms left the ring the same to the bit (it reads "moved by
0.000" on five batches now, passing). It counts batches now. `budgettest.py`
timed every case on one page, and a cheap case's cost was the JIT's, trained by
whatever ran before: alone the sine read 1.00 of the median, in full runs 1.67,
and timed in rounds across the cases 1.5 to 1.66 every time. A page a case
gives each the history a setup played for a while has. `benchtest.py` asked
a parallel suite for a frame rate; what it meant was that the loop draws, so
it counts frames. Two others are not fixed, because what varies is the sound.
`honestytest.py`'s reverb pass: rendered offline by `core/tests/tools/
honesty_cpp.cpp` with the key at a stated sample, the Bass under the tine
piano's upper hand reads 0.0093 to 0.0191 late depending only on where in
0.55 s the key lands, either side of Settled's 0.015 - the page's spread is
the sound's own, not the timer's. `looptest.py`'s fold: the crossed split and
the reverb at full pass only through the saturated exemption, at 0.032 to
0.043 under the 0.05 they would otherwise need. Both are bounds, and the
owner's. And striketest's null at Strike nought, which once read 0.00073 ->
0.00098, reads exactly that with the generator left audible at 0.3: in that
run the generator was not silent when it should have been, and why is not
yet known.

**A check moved off `?brain=js` that passes unchanged has to be read again
(13 Nov).** Stage 5's first batch dropped `&brain=js` from ten suites and
found all but three checks still green - and the green was not all earned.
Called directly, `toMic()` swaps the default page's source for the page's own
Mic, the very source `?brain=js` read, so a capture suite passed unchanged
and tested nothing of the site; the Mic button keeps the instrument
(`hostToMic`). `state.source.settings` on the default is the page's mirror of
the setup, which the page's own MIDI apply writes when a key goes down, so a
check of "the generator plays E3" passed on the page's arithmetic; the pitch
is read off the lanes the instrument drew now. `workletRoutes()` and
`phosphor.grid` both still answer on the default, and neither is what the
instrument plays or Scan reads. Two ways to catch it: print every check's
details on both brains and read the diff (`cap` drew from a 32768-sample
buffer on "the default" - the page's Mic, not the instrument's two-second
ring), and for each reading ask what writes it on the default. The batch's
list is section 6 of `plugin/STAGE5-INVENTORY.md`.

**`restore()` is unheard too, and a route's held value needs no render (13
Nov).** Stage 5's second batch moved nine suites' numbers into
`core/tests/pieces/`, assertions on the core's own output through parity's
tools, run alone with `python3 core/tests/pieces/run.py [name]` and by parity
as its last section; `PIECES_INCLUDE=<copy>/include` builds them against a
scratch copy of the core, which is how to mutate a header without leaving a
diff. Three things a later batch would otherwise find again. `restore()`
called directly changes only the face on the default: only `loadCode` and a
preset's load send the instrument the setup, so a fixture that restores a
code by hand tests the page's mirror (layerpicture's did, until its null went
red). A check over a list - `all(...)` of the partials the pane found - passes
on an empty list, so a null that removes the signal (the note let go) is the
one that shows whether the check reads anything (alias's two did not). And
`generator_cpp` takes a route with its held value put in (`routes
-1/held/heldB/slot/amount/amountB/flags`), so "a source held at a value",
which batch 1 left for `render_cpp`, is often already reachable there.
`plugin/STAGE5-INVENTORY.md` section 7 has the rest, and two site defects the
batch found and did not fix: Learn's split point moves the face's point and
not the instrument's, and a MIDI clock byte inside a port's note-on loses the
note.

**Mutate the core, and the pieces find what the page's checks could not (13
Nov).** Stage 5's third batch moved Scan's and the strike's numbers, and the
rows batch 1 left for "a source held at a value", into `core/tests/pieces/`
(`scan`, `strike`, `lane`, `mod`, `photo`, `loop`). A held value is
`matrix_cpp`'s scripted source (`value ID V`, with `picture` and
`reach=photo` or `reach=bored` for the core's own reaches), its `screen`
command puts the instrument's own visual destinations on the matrix (the
zoom, the trigger position, the rotation, with screen.h's spans and not a
copy), and `lroutes` hands the generator its routes with the loop's flag.
The mutation pass on each piece found four checks the page had carried for
months that could not fail on the fault they were near, each worth knowing
before writing the next: a table is evened to its peak, so no reading of
its shape sees the blur's kernel summing to two (only a figure at the edge
of darkness does); a table with nothing past the 32nd harmonic reads the
same from every level, so the bend's check could not see a voice ignoring
the step; the photocell's reach and the loop's total are both a half, so a
source held at one cannot tell a ceiling of three quarters from the total
(hold it at a half); and a level found by reading the code under test
moves with a mutant of that code (the dim figure's level is a number now).
The general rule: a fixture at a corner where two bounds meet tests
neither. And one behaviour the move found that only the page's brain has:
Stop holds the face's screen and not the instrument's, so Scan keeps
moving under a stopped screen on the site (`web/docs/after-stage-5.md`).
`plugin/STAGE5-INVENTORY.md` section 8 has the rest.

**The page's arpeggiator, a registry and a hook can all pass on the
default for the page's reason (13 Nov).** Stage 5's fourth batch moved
fifteen suites' rows to `core/tests/pieces/` (env, filter, plane, morph,
midi, arp, harmony, onset, perform) or the default page. Three new ways a
moved check passes without reading the instrument, worth knowing before the
next: the page's `arpTick` still steps on the default, so an arpeggio's order
read off the page's notes is the page's arpeggio, not the one heard (the
core's keyboard has it, `keyboard_cpp`, and `instrument_cpp`'s `out` lines
are its MIDI on the audio clock); a registry question asked of a source the
registry offers nothing (the onset hearing the generator) reads an empty
list, which "makes no routing" passes; and a hook on Web Audio installed
after load misses the chain the instrument built as the page started, so put
it in with `add_init_script`. `instrument_cpp` gained `tone` (the
generator's pitch fields, the held notes, each layer's voices), `meter` and
`routed`, native only, which carry most "what does the instrument play"
questions without `render_cpp`. And a moved check's band deserves reading:
envtest's velocity was "between 0.5 and 0.85", which a key at full (0.8)
passed. `plugin/STAGE5-INVENTORY.md` section 9 has the rest.

**Offline, a loop is the same every run; and a moved check can pass on its
own harness's garbage (13 Nov).** Stage 5's fifth batch built `render_cpp`
(the instrument rendered offline from a setup code, the hands, MIDI at its
sample and an input, read at an interval of audio) and moved the loop's
stability runs, shape's survey, the picture presets' runs, input, livefx and
perform's microphone rows onto it, into `core/tests/pieces/`. The page's
versions were the flakiest rows in the suite, and offline every seed holds
every bound with room and the same numbers each run - the fold moved by
0.30 to 0.50 where the page's crossed and reverb runs passed only by their
"saturated" exemption. Three things worth knowing before the next such
move. A recorded file read at the wrong width still passes most checks:
the ring is six lanes (`kMaxLanes`), read as eight the mirror and angle
checks passed on interleaved samples and only a delay's timing caught it -
check one reading against an independent number (a gap in samples) before
trusting the rest. A check that asked whether the page's insert *was there*
becomes, on samples, a question of *when*: an echo on an oscillator at a
tenth of a hertz is away five seconds in ten, so hold for the slowest
oscillator's period. And Scan at its top moves its own table with nothing
routed, since it reads a screen its own wave draws: a still screen for a
Scan null is Stop's (step 5), or a depth of one. The instrument has no
limiter (the face's chain limits on the site); the plugin hands a host up to
3.2 times full scale (`web/docs/after-stage-5.md`). `plugin/STAGE5-INVENTORY.md`
section 10 has the rest.

**On the site the speakers are one chain behind a level, and a click is
not a stream (14 Nov).** Stage 5's sixth batch, the last of step 3, moved
livetest whole, the rest of modtest and phototest's `?brain=js` leg to the
default page, and their numbers to `core/tests/pieces/` (live, mod, photo).
Four things worth knowing before writing a live-input or photocell check on
the site. The page's own microphone built a monitor chain only when one was
wanted, so "nothing reaches the speakers" was "no node connected to the
destination"; the instrument's chain is built at boot and always connected,
and what keeps a microphone or a band split off the speakers is the level in
front of it (`state.source.gain`), which is what to read - with a line input
monitored as the null, where the same reading opens. The browser's fake
microphone is not a steady signal but a click about twice a second, so one
read of the lanes proves nothing either way; read until a click arrives, and
make the null a disabled track (`track.enabled = false`) rather than
`setInput(null)`, which the page hands straight back. `corpus.held_tone`
puts the Frequency slider back in the same tick as its note-on, and on the
site the slider lands first, so the instrument plays the note's 220 Hz under
a face that says 440: move the slider again once the note has landed. And in
a piece, never format a numpy float with `%r` into a hand: numpy 2 writes
`np.float64(0.5)`, which the core reads as no number - a photocell placed so
read NaN, and its slewed value climbed past one, which is itself a core
corner the page does not share (`web/docs/after-stage-5.md`, with the band
split that keeps its wish to monitor). The voices' budget moved too, once
the page's governor and the core's were seen to give up the same voices to
the bit on every setup there is; what did not carry over is the cost fit,
made in JavaScript milliseconds (`web/docs/budget-on-the-core.md`) - so a
port held to the bit can still rest on numbers measured on the other side.
`plugin/STAGE5-INVENTORY.md` section 11 has the rest.

**A browser node can be ported to the bit, and a verdict should not read the
frame (14 Nov).** Stage 5's step 5a put the page's limiter and clamp into the
instrument (`core/include/scope/limiter.h`). They are the browser's own
`DynamicsCompressorNode` and `WaveShaperNode`, not JavaScript, so the port is
of Chromium's source at the release Playwright runs, in floats operation for
operation, and parity renders the page's own `makeMonitorChain` in an
`OfflineAudioContext` and holds the two to the bit - which they are, every
sample of the loop's worst renders. Three things nobody should rediscover.
The C library is part of the node: Chromium takes `log10f` and `powf` from
the system's, and WebAssembly's (wasi-libc) gives another `log10f` for 3 per
cent of floats, so the core carries glibc's two, ported, and the compiled and
native instruments stay equal; a double function rounded to a float at once
(`sin`, `exp`) agreed in both on every float tried. The node is not neutral
in series: it has a make-up gain of 1.7 dB at the page's settings, so a
second limiter after the instrument's makes everything louder and was not
an option - the instrument's chain on the site has none, and a backstop where
its clamp was, the identity up to 0.995, which moves a tenth of the samples
by one float step at full scale (the README's older paragraph says the node
has no lookahead; it has 6 ms, it is its 3 ms attack updated every 32 frames
that lets a transient through). And the picture meter's "cycling" for a
still figure was not the grid: each frame is one trigger-placed window, so a
figure with detail lands in it a little differently every frame (0.027 a
frame on a held fifth with no persistence, on the page's grid as on the
core's), and a verdict that reads frame against frame reads that as motion.
It reads change against the grid of 45 ms ago now (`METER_EYE`), where the
jitter does not add up and motion does; a tenth of a second aliased a third
turning at 8.7 Hz, and averaging the grid over the eye's time blurred real
motion with the jitter. When two tests disagree about a meter, compare their
setups before their code: the piece had loaded no persistence where the page
had the old library's 0.12, and that alone was most of the difference.
`plugin/STAGE5-INVENTORY.md` section 12 has the rest.

**A face that reads two brains passes on the one it should not (14 Nov).**
Stage 5's step 5b, first half, pointed the face at the instrument: the
Picture section's reads, the photocell, the loop's verdict, the screen's own
destinations, the clock's and the score's panels, on the site and in the
plugin, from one block the instrument posts (`Instrument::faceServed`, read
by `servedReadings` on both faces). Three things worth knowing before the
second half. A face reading copied into the page's own objects as the
readings arrive (`takeFace`, as the oscillators always were) keeps every
reader of those objects working, but it means a check that compares the
face with the instrument passes just as well when the page's own brain still
steps and happens to agree - on a held fifth the page's photocell and the
instrument's read the same 0.1125 - so every such check needs a null that
tells the two apart: a value left in the page's object by hand, which a face
still stepping its own slews from instead of dropping, or something told to
the page alone (a tempo by `setTempo`, a routing pushed without
`touchRoutings`), which a face still reading the page's follows. A panel
refreshed only when its text changes misses a number that is not in its
text: the clock row's refresh keyed on the bar and the tempo, so a lock let
go - a rate and nothing else - showed the locked rate until the next beat.
And moving a face onto the instrument finds every control that only ever
reached the page: the Bar row's Start and Stop and a tapped tempo had never
reached the instrument, which nobody saw while the panel read the page's
clock (`web/docs/after-stage-5.md`). And the visual loop in `applyModMatrix`
is still lifted alone by parity's matrix harness (`matrix_js.mjs`, from
`routingsHeard()` to the morph's comment): a name declared above that span is
a ReferenceError there, which the web suite, running the page whole, never
sees - so the offsets are asked for inside it. `plugin/STAGE5-INVENTORY.md`
section 14 has the rest.

**A face that reads the instrument holds a reference the instrument replaces
(14 Nov).** Stage 5's step 5b, second half, took the page's brain away: the
grid, the fade, the hearing, the arpeggio, the voices and the figures are the
instrument's, posted with its readings, and the page waits for it rather than
playing a tone of its own at boot. Four things that cost time. A reading
that arrives as a new array each time breaks every reader that held the old
one - `const g = phosphor.grid` at the top of a test read a grid frozen at
that moment, so a fade measured nothing and Clear wiped nothing - so the
source copies each into one array it keeps. A suite that sets state on the
page alone (`state.persistence`, `state.beamXY`, `setMidiMode` without its
button, a routing list assigned) now reads an instrument that never heard
it; the controls themselves, or `hostRoutings()` and `hostSendSetup()`, are
what reach it. A page waiting for something that only arrives when it is
asked must go on asking: the plugin's source fetches its face as it is
ticked, and a frame loop that skipped the tick while it waited waited
forever. And look before taking a step away: the morph's walk looked like a
second brain beside the core's own, and was the only morph there is, since
its ends are stored only in the face. `plugin/STAGE5-INVENTORY.md` section 15
has the rest.

**Deleting dead code is found by reading what is still alive (14 Nov).**
Stage 5's step 6 deleted the page's brain and engine, about 6,000 lines, by
cutting at the gates - the page-brain flag, the per-frame steps that did
nothing once the instrument had served a face, the tone source at boot -
and then deleting whatever a call graph of the script said nothing live
reached any more, a pass at a time. Three things that cost time. A function
deleted by name, because it was the engine's, was still called from code
that stayed: `phosphorSegment` was a no-op on the default page and still
called from the Y-T trace, and only a page error in the next suite said so
- so after every pass, list the free names the script uses (anything
referenced and declared nowhere) as well as the dead ones. A graph that
treats every `const` as alive keeps alive everything a dead table points to,
so the constants nothing reads are a pass of their own. And the inventory
of what leaned on the engine had looked only at the suites that opened
`?brain=js`: eighteen more built the page's own generator inside a default
page and read its numbers, which no counter saw because the generator was
built by the test, not stepped by the page. They render the compiled core
now, through `tests/compiled_core.js` - the bridge the page's worklets drove
it by, moved there whole - and `core_tests.py` holds that bridge to the
native core run for run, so a check that passed on the page's engine passes
on the core for the same reason.

The full run found one more kind of check that leaned on the engine: one
that tests a *part* the page built and still builds. ratetest and
rotatetest rendered `makeMonitorChain(ctx)` itself and read off its
limiter's lookahead and make-up gain. The function survived step 6 because
the instrument plays through it, but its default had been the limited chain,
which only the page's brain was heard through. With that chain gone, both
read nought. Nothing on the page was wrong, and both checks were about a
limiter that is the instrument's now. So when a builder survives a deletion
with a narrower job, look for the suites that build it themselves. They now
test what the part does in its new job (here: nothing, no delay and unity
after the instrument), and what it used to do goes to the core
(`core/tests/pieces/lookahead.py`, the instrument's limiter at four rates).

**What the face knows and the instrument does not (14 Nov, the fixes after stage 5).**
Five of the eight fixes were the same shape: the face did something the page's own brain
had heard, and since stage 5 nothing told the instrument. A split point learned, the
morph's two ends stored, a band split's refusal to be monitored - each lived in the face
and passed every check that read the face. Four things that cost time. A value with no
control of its own (the learned split, like the photocell's reticle) is sent as a
`scopeControl` by a name the core's `controlChange` knows, and comes back from a
project's hands through a special case in `hostHand`, since there is no element to
write. A store that captures the panel is not a hand to replay: a press replayed after
the hands captures the sliders as they ended, so `keepMorph` writes the ends into the
setup the state is made from instead, as a drawing's cycles are. The site's module
empties its list of what the instrument sent to a MIDI port at each block's top, so
anything sent from a control's handler, between blocks, never arrives - a Stop's panic
is owed to the next step for that reason (`stopOut_`). And a port's bytes are handed to
the instrument as whole messages (`midiPieces`): the core reads up to three bytes at a
time, and a cut at every status byte and every third byte lost a note to a clock tick
and the third note of a running status, while the face, parsing the bytes whole, held
them all. The face's morph walk survives as a view, run inside `hostSync.applying` so
that nothing it moves is sent: a walk that sent its sliders as well would be a second
morph, heard on top of the instrument's.

**What a hand sends happens between blocks, and so does what the face cannot hear (15 Nov,
the second batch after stage 5).** Three things a later reader would otherwise find again.
A list the module fills during a block and the worklet reads after it must be emptied for
what the worklet *read*, not at the next block's top: anything a control's handler sends
lands between the two, and emptying at the top lost it - a Stop's panic, and, found only
once that was fixed, the arpeggiator's last note ended when its menu goes off or a setup
loads over it, which hung on an external synth. The native tool the comparison runs had
emptied its list before each block too, so it agreed with the module about losing them:
when two sides are compared, check that both can see the thing at all. In the plugin the
same sends had a different fault, a sample position left over from the last block's last
step; a hand now sends at the next block's first sample (`Instrument::apply`). Second, a
face that learns from what it hears cannot learn in the plugin, where a host's notes go
to the instrument and never past the face: Learn is told to the instrument as a state
(`splitLearn`), the instrument learns, and the point comes back as the face's own hand,
counted as the host's move so the face's poll applies it. Third, a null that looks
obvious can be wrong: lane one's full scale was to be the null for lane three's, and it
moves the upper hand's figure too, because lane one is the trigger's lane and its scale
moves where every lane's window is cut - the null became the core as it was, built inside
the piece (`core/tests/pieces/lanescale.py`).

**Two comparisons that read a mirror, and a window the page cannot see into (15 Nov, the
owner's list).** Three things worth knowing. First, a check against a mirror needs a
statistic the mirror moves: Poly's quarter turn put a lone note's right channel a quarter
*late* while Dyad's Phase puts it a quarter *ahead*, and every reading the earlier checks
took of it - each channel's level, the two channels' correlation, the spectrum - is the
same for a circle and its mirror, so the two modes agreed on every number and still
sounded on different sides and fed Scan a different wave. The signed area of the figure
(which way round it goes) and the lag at which the right best matches the left are what
see it (`core/tests/pieces/modes.py`), and Scan, which reads the figure at the voice's
phase, is the one part of the sound that hears it. Second, "has the sound been changed"
was asked of a setup the hands also write: in Dyad and Mono a note is the Frequency knob,
so a compare that is right for a knob is wrong for a note - and two places asked it, the
header and undo, so a fix in one would have left the other. Both now go through one
helper (`asPlayed`); a third place that asks the question should too. Third, an open
`<select>` is the browser's own window: it takes the key and pointer releases made while it
is open, and the page hears nothing when it closes - in headless Chromium as on the
desktop, so this one can be reproduced with real key presses rather than a stand-in. The
answer is to ask again once the page is seen to have its events back, with a key's own
auto-repeat as the only evidence it is still down (`screenRecheck`).

**A hand that is not a function of the pitch has to be kept on the note (16 Nov, the split
by notes).** By key, a note's hand was worked out from its pitch wherever it was asked -
the layers' chords, the strike counters, the picture's strike - and so every place asked
the same question and got the same answer. By notes the answer depends on what was held
when the note began, which no later reading can work out again, so the hand is dealt once
and carried on the note (`Held::hand`, and `hand` on the face's `midi.notes`). Two places
copied notes and dropped it without complaint, because a field with a default compiles and
runs: the arpeggiator's steps, which are held notes a few octaves up and were built from
the note and its velocity alone, and the face's `arpFollow`, which builds the steps it
shows from the instrument's numbers. Both now carry it, and pieces/splitnotes.py's
arpeggio row is what caught the first - with the hand dropped, every step plays in the
lower hand, and a step from a note dealt low (the obvious fixture) cannot tell. Second, a
row that fits is not the only way to fit a control: the Split row of its own put Play 11 px
over at 1400x900, and the answer was two rows that had room to spare across them (the
Layers menu's and the pairing menu's), not a smaller control. Third, a test of which hand
a note is in can be made from sound alone: give one hand no level (`bAmp` nought) and read
each note's bin in the output - which is how the plugin's shell test holds a host's chord to
the site's hands without any way into the instrument's layers.

**A recording handed on is the recording, and "at once" is a window (16 Nov, the gather and
`--write-golden`).** Two things a later reader would otherwise find again. First, a
writer that answers a recorded run with the thing being recorded changes what every
check downstream reads: under `--write-golden` the tests were handed the core's text in
place of the JavaScript's recording, and six checks that read that text - a substring
such as `"set freq 4000.0"`, which the core spells `4000` - failed on an unchanged core
and refused their sections, while every file whose digits differed below the tolerance
was rewritten. A writer has to judge "moved" by the same rule the plain run uses, and keep
what has not moved exactly as it was (`golden_runs.py`, `kept`). Second, every rule that
asks which notes are held "now" has to say what now is: struck at once, a chord's notes
arrive a millisecond or two apart in no fixed order, so the split by notes deals the
notes that arrive within a window of a gather's first as one chord (10 ms since the
look-ahead, the entry after this). Tests that struck notes one after another at the same
instant were testing that window, not the rule they were written for, and now strike them
40 ms apart (`pieces/splitnotes.py`'s `APART`); layertest's 30 ms between notes was too
close to the window's edge on a loaded machine and is 60. And deciding a note's hand late
has a sound: a note moved by its gather is released in the first hand, and a release
rings, which is why how it should sound went to the owner, who chose the look-ahead.

**A delay that keeps the playing's shape, and the three things that broke "to the sample"
(16 Nov, the split by notes' look-ahead).** Split by notes every note, release and the
pedal wait the Chord window, 10 ms unless set (0 to 15; at 0 nothing waits), from their own arrival, so a chord is dealt
before any of it sounds and nothing moves once it does; the owner's choice over holding a
gather and letting it go as a block, which would have made every roll and grace note a
chord. The check that settles it compares the instrument to itself to the bit - a chord
split by notes against the key split with every note 10 ms later, on every bank preset -
and getting it there found three things worth knowing before anyone writes a check of that
kind again. First, the instrument turns a wake's time into a sample with `ceil`, and its
clock is milliseconds summed block by block, so a wake due exactly on a sample comes out a
hair past it (a sample late) or a hair before a block's end (played before the block's step,
where a message on that sample plays after it); a wake within a millionth of a sample of a
whole sample is now placed on it (`placed`, `Instrument::play`). The arpeggiator's first
step is served the same way. Second, `render_cpp` starts a new host block at every `to`,
and the generator retires a finished voice at the end of a block, so two runs whose stops
differ differ where a released voice ends, by a few samples; give both runs the same stops
(a message the keyboard ignores - polyphonic pressure - where the other has a note).
Third, on the site, the worklet is a thread of its own that takes each message as it is
posted, so three notes the page plays in one turn reached the instrument as far apart as
the page's work on each took - over 10 ms on a cold page, the look-ahead's whole window,
and layertest's chord struck at once was dealt a note at a time twice in a dozen pages. What
one turn sends the worklet now goes together as the turn ends (`send` in the site's host;
the main-thread stand-in is still told at once). A known limit, said where a reader will hit
it: notes from a Web MIDI port each arrive in an event of their own, and a page busy for
more than 10 ms between two notes of a chord still hands them over that far apart; their
timestamps cannot help, since the keyboard cannot deal a note it has not yet been given.
The plugin is not affected (a host places each note at its sample) and does not report the
10 ms to the host as latency, since a host would then play every note in every mode early
(`PluginProcessor.h`).

**The Keyboard as a band over Play's columns, and four things it found (17 Nov,
`docs/play-redesign.md`).** The Keyboard is a section marked `data-band`, which
`layoutBenchBody` puts in a row of its own over the columns (`.bench-band`, the body
wrapping) and does not deal; the columns get the body's height less the band's. Four
things worth knowing before the next section that spans the Bench:
First, a section's title has to stay its direct child (`:scope > .menu-title` finds it
for the dots, the folds and the search), so the band's grid places a direct-child title
rather than nesting it, and the Two hands pill sits inside the title, which is named by
its first text node. Its rows have to be `.menu-row`s with a `.menu-label` too, or the
search does not see them: the strip's box is a row with a name only the search reads.
Second, the strip repainted on every note, and reading its size laid the page out each
time, so three notes sent in one turn reached the face's own gather more than the Chord
window apart and the face dealt a chord the instrument dealt as one (layertest's G3 E3 C3);
the drawing waits for the next frame now, once for any number of notes. Third, the dealer
read the body's height while every section was stacked in the first column to be
measured, and that is not always the height it has once they are dealt (587 against 572 px
at 1100x860); and building the tab cards deals again by itself, through the rack's fold
(`fitRack`), so a check of the body's height round `buildBenchRail` saw no change while the
deal inside it had used the wrong one. So a tab with the band is checked once dealt and
dealt again into the height the body really has, and `setBenchTab` compares with the last
deal's height (`benchDealtIn`), wherever that deal came from. Fourth, the room for a
column has to count the last section's own bottom margin, which the body scrolls to show:
counting only the margins between sections put Play 12 px over. At the short windows
(680 tall, and the plugin's 960x600) the four sections cannot stay as drawn under the
band, so they are shared as at two columns, Expression alone in the first while that
fits; the knob cells there go down to 48 px, four to a compact column, where at 56 the
Amp envelope's Release and the Voice filter's Envelope wrapped to a second row.

## A stacked switch, and the boxes that shrink with it (17 Nov)

What the Width applies to is a switch stacked in a column, so it takes no more of the
Picture section's row than a knob does, and `lagtest.py`'s check that every switch fits its
buttons (which sums the buttons' widths) failed on it at once: 174 px wanted in 89. Reading
a column by its widest button instead passed, and still passed with the switch squeezed to
30 px on purpose. A column stretches its buttons to its own width, so their boxes shrink
with it and the words overflow inside them; a box's width is no reading of what a stretched
item needs. The check now reads a stacked switch by each button's `scrollWidth`, the width of
its words, and goes red at 30 against 51. The same blind spot waits for any check that judges
a fit from the rectangles of items a flex column or a grid stretches.

## The view reaches the sound, and a control's words must say so (17 Nov)

Scan and the three reads take in the grid the screen deposits, so a control that only
decides how the figure is drawn decides what Scan reads. The owner heard it in the Zoom;
`web/tools/reach_audit.py` measured it for every control on the face (the table is
`web/docs/what-reaches-the-sound.md`): forty-five view and look controls reach the sound,
the display and the run by up to 0.9 of the spectrum, the zoom and full scale 0.6, the turn
and the timebase 0.36, the beam 0.22. Thirty-eight of their info lines said nothing of it, or
the opposite (the Turn's said the sound turned only on *Shaped*), and `reachtest.py` holds
the words to the table now. Three things learned on the way. A control's handler can be
measured whole without a browser for the sound: catch what the page posts to the instrument
(`MessagePort.prototype.postMessage`) and replay it into `render_cpp`, which the plugin's
editor would have sent too. A view control behind its own switch (the trace filter's cutoff,
the lag's delay, the AC corner) reads nought with the switch off, which is a fact about the
switch: measure it with the switch on. And a radio button already on in every figure was
never moved, so it reads nought unless it is given its group's reading. Follow and Autoset
move the page's timebase, full scale and level and tell the instrument nothing, which the
audit found by playing a note in the browser and watching the messages; they are listed for
the owner, not changed. (Changed the same day, below.)

## Who has the keyboard, and keys a widget has used (17 Nov)

Four handlers each asked "is the user typing" their own way, and three took any focused
INPUT for a text field. Turning a knob focuses its range input, so after a turn Ctrl+Z, S,
A, the digits and / did nothing until something else was clicked, and nobody could see why.
There is one rule now, `takesText`: a field that takes text keeps every key, and nothing
else does. A menu (SELECT) is not one: with the on-screen keys open the note letters, Z, X
and Space reach the keys over it, where it used to swallow them (S picked Square off the
Shape menu). The other half is `widgetOwnsKey`: the shortcuts also return on
`event.defaultPrevented`, which catches a handler that used the key (the right-click menu's
arrows, the rack handle's), but a native widget's own use of a key prevents nothing - a range
stepping, a menu choosing - so the keys such widgets and anything with a slider, menu item,
option or tab role use are named as well. A handler that acts on a key and does not call
`preventDefault` will be followed by a shortcut. `shortcuttest.py`.

## A mask clips its own element's outline (17 Nov)

The knob's focus ring was on `.knob-face::before`, which also carries the mask that cuts the
ring out of a disc. A mask applies to the whole element, outline included, so the rule was
there and not one pixel showed; the ring is on the face now. `focustest.py` reads focus
rings as pixels of the accent, focused against not, because a computed style says an
outline is set whether or not anything is drawn.

## Measuring what the audio thread allocates (17 Nov)

`workletalloc.mjs` runs the page's worklet module in Node and reads the collector
(`v8.GCProfiler`): the heap before each collection less the heap after the one before.
That figure did not move when the lanes stopped being recycled, and the null caught it: a
typed array's bytes are off the heap, so a 2 KB lane or a 16 KB grid made a chunk is nearly
invisible to it. The harness counts typed arrays as they are made instead (subclasses on
the globals, so a `subarray` is counted by its species). And deliver the page's answers
between blocks synchronously: an `await` a block costs the harness more than the worklet
now allocates. The instrument's published state (`scopeState`) is no reading of what the
page has sent it either: it carries what the host changed, and stays put while the page's
sliders move; `followtest.py` hands the page's messages to a second instrument instead.

## A pasted code is untrusted (17 Nov)

The core's codec throws on a code that decodes to a number or `true`, and hands back an
array for `W10`, which restored as an empty setup and reset every control. `loadCode`
catches, requires a plain object, and refuses a version newer than `SETUP_VERSION` (a code
from the testing site), saying which in the browser's footer. `pastetest.py`.

## The EQ, the Plane's start, and three traps on the way (17 Nov)

The rack has an EQ after the Plane: three of Web Audio's own bands (a low shelf, a peaking
mid and a high shelf), the same on both channels, its gains on its line and where each acts
under its arrow; its switch is a view over the three gains, as the Plane's is over its
shaping. The Plane's switch, with nothing kept, now gives a Twist of 15 rather than opening
the module, chosen by measuring three starts offline over the bank
(`web/docs/listening/plane-start/`). Three things found on the way:

**A test harness that names no field reads nought, and nought can be a silencer.** The EQ's
piece (`core/tests/pieces/eq.py`) drove `planeRun` with only the fields it cared about,
and `planeRun` reads every field it knows, so `planeScaleX` and `planeScaleY` came in at
nought and the plane silenced both channels. Every check of the EQ passed - nought against
nought is equal to the bit - and every null beside them failed, which is the only reason it
was seen. The piece now names every field at the plane's defaults, as `core_tests.py`'s
`PLANE_DEFAULTS` does. A check written without its null would have shipped green.

**A recording whose page is gone is worth more than a tidy diff.** The EQ's seven sliders
joined the panel, and `restore_cpp` prints every slider and every field of the generator,
so all 48 restore runs recorded from the page's old JavaScript differed from the core by
the new keys alone, and the random-hand scenarios that draw from the slider list became
new scenarios with no recording at all. `--write-golden` would have passed by rewriting
them from the core - handing the core its own answers where the page's had been. Instead
`restore_cpp` prints the EQ only with `--eq`, the scenarios draw from the list without the
EQ's sliders, and the old recordings hold as they did. What holds the EQ's restore is a
section of `core_tests.py` that runs the same hands on the page as it is now, in a browser,
and through `restore_cpp --eq`, and compares the two. Only the setup recordings were
rewritten, since the page's defaults and schema really did grow.

**The tallest Space & Memory had 10 px to spare, and a sixth line is 40.** With two hands,
every effect on and the Plane open, the tab fitted at 960x600 with nothing over; the EQ's
folded line put it 24 px over, and the Plane open with one hand (which `fittest.py` did not
open until now) 44. While one module is open and the tab is short of room, the folded lines
are now 28 px tall with 3 px between (`fitRack`'s `data-tight`), which gives back 45 px over
five lines; at rest the rack is as drawn. `fittest.py` opens the EQ with the rest.

## Before main: the rack's words, two presets, the budget, and checks on every push (17 Nov)

**A switch can say "Off" over a sound you can hear.** The Picture amount's fixed pushes
(Motion onto the delay's mix, Memory onto the phaser's and the Plane's twist) are added on
top of a knob a switch has taken to nought, so a switched-off delay comes back in from the
picture - the owner keeps that (`web/docs/listening/off-means-off/`). A tag by every switch
now names the connection: *Picture · Memory* on the Phaser and the Plane, *Picture · Motion*
on the Delay, *Picture ·* alone where nothing reaches; faint at an Amount of nought, lit
above it, on or off. It is on every module, always, and every tag is one width
(`fxPictureWidth`, the widest any module could carry, measured once in the rack's own font),
so a line is laid out the same whatever reaches it - the knob rule, for the rack. It is read from
`STAGE_BUNDLES` (`fxPictureReads`), since a later picture matrix will decide which modules a
read reaches, and it is steady: a first build said *Off – the Picture brings it in* while the
push passed 0.02 of the range, held 1.5 s to stop it flickering with the reads, and the owner
chose the connection over the warning before it shipped. Beside the name is a bar a read,
the Picture section's bars drawn small, filled to the push on the module's control as a
share of the most that read can push it (`fxPictureShares`: the read held back with the
loop, at the hand's depth, over the bundle's weight). `racktest.py` holds the tag at Amount
100 with every module off and with two on, and at nought on every module, faint; each tag's box the same in size and in its place from the switch, its null the boxes with no width kept; and each bar to
the read the core serves (`instrumentFace().stage`) at that depth, painted and read in one
go so both are of the same moment. The core serves the stage's reads to the face but not the
offset on a generator control such as the delay's mix, so that is what "the push the core
reports" can be held to without widening the served frame.

**A compiled core can be stale without a compiler to say so.** `core/wasm/build.py --check`
builds the module and compares bytes, which needs clang's wasm32 target; the publishing
workflow's runner has none. So the build records a sha256 of what it was built from (every
file under `core/include`, the bridge, the flags) as `/* WASM_CORE_SOURCES ... */` beside
the module, and `--sources` compares that with the tree in Python alone. `--check` holds
the record too, so a page built by hand without it fails where the toolchain is. The
`checks` job in `.github/workflows/pages.yml` runs it with the syntax check, the schema's
and the words' `--check` and `designtest.py`, in well under a minute, and the site is not
published unless they pass. Each was seen red on a copy broken on purpose.

**A preset answers to its heading as shipped, and to nothing else** (17 Nov, the owner's
rule). honestytest pressed the reverb's switch and the Plane's on every preset and required
each to keep its heading, and `starts.py` required the Plane's and the EQ's starts to keep
the Settled presets Settled; the Tine piano's reverb run had failed that for days, and the
fix on the table was to darken a reverb the preset does not have. A change a preset does not
contain may take it under the other heading, and that is not a fault, so those passes went,
and the reverbTone that existed only for them was not shipped. What stays: every preset
under its own heading as shipped, the base still, and the reverb at its fullest bounded at
0.10 late as a bound on the reverb, not on a heading.

## The EQ drawn, its switch a field, and four traps on the way (17 Nov)

The owner's mockup (`web/docs/mockups/eq/`, chosen layout A) is built: the EQ's line draws its
curve with three points in place of its gain knobs, and the curve, its arrow or its switch
opens an editor over the tabs where a card's editor opens. The seven knobs are still the
values. They live in `#eqStore` inside the module, in the markup's order (which is the
morph's and the core's `kMorphIds`), and are moved into the editor by band while it is open
and back after; a point writes them with `setControl`, the path a hand on a knob takes, so
undo makes one step on release, the host and the core hear a knob, and nothing new is stored.
Each point sits on the drawn total curve at its band's frequency, and the sum is drawn
through each band's frequency (`eqWithBands`) so a point is on a vertex of the path and not
between two: `eqeditortest.py` holds every point within half a pixel of the path at both
windows, and the page's curve to the core's own (`core/tests/tools/eq_response_cpp.cpp`,
`Plane::eqBand`) to 0.01 dB.

**The EQ's switch is a field, the rack's only one** (`eqOn`, `bEqOn`; the owner's): a flat
EQ that is on is ready to shape, and one switched off keeps its curve, and a view over three
gains can say neither. So `EQ_START`'s smile went, and a code from before the field is read
by a version-12 pass in `migrateSetup` - on where a gain was off nought - rather than by a
default read two ways. That would have been wrong: `encodeSetup` writes only what differs
from the defaults, so a code made since with its EQ off and its curve kept has no `eqOn` at
all, and "no eqOn, a gain off nought" means on only in an old code.

**A hand moving the EQ switches it on; code moving it does not.** The rule is the page's
(`eqHand`), and it took two tries. A capture listener that set a flag from `event.isTrusted`
on every input event cleared it on the knob's own synthetic `input`, which is dispatched
inside the trusted pointermove and reaches the capture listener before the handler that
asks: so only a trusted event may set or clear it, from its capture to its bubble on the
document, and only one whose target is the EQ's line, its editor or a menu over them - a
crossfader dragged by a hand writes the EQ's knobs too, and that is not moving them. The
core does not apply the rule: the page sends the switch as its own change, so the face and
the core agree control for control.

**`syncEchoPanel` paints the EQ, and can run before the editor's code has.** A `const`
read in its temporal dead zone throws even under `typeof`; `eqEd` is a `var` so the first
paint finds nothing and draws nothing.

**An edit script's "already done" test must look for the new text, not the old's absence.**
The helper used for this work skipped a replacement when the old text was gone; an insertion
keeps the old text (it is the anchor), so a re-run after a failed assertion inserted the
EQ's checkbox twice - two elements with one id, the thing CLAUDE.md warns of - and an id
twice in the `el` list. It is caught here by `grep -c 'id="eqOn"'`; the helper now asks
whether the new text is there.

**An undo check that runs after code has moved the setup** must rebase undo first
(`undoRebase(); undoHanded = false`): a trusted click earlier in the run (closing the help)
leaves `undoHanded` set, so the code's own change became a step the moment the test's mouse
went down, and a drag that moved nothing looked like one step.

The live spectrum behind the curve is the Spect view's `computeSpectrum`, asked every frame
while the editor is open (and only then), smoothed over about four frames; measured with a
note held at 1400x900, the transform and the drawing cost 0.18 ms a frame on average and
0.5 ms at most, against the frame's 16.7.

Also in this batch, the owner's: the Width (the player's and the sound's own) defaults to
fifty, in the page's markup, `SETUP_FIELDS`, the core's generator and panel, and so the
plugin's parameter; and *Speakers get* and the lag's *Heard*, which measure nought on the
generator, are shown only while a live input plays (`speakerstest.py`).

## Envelopes taken hold of, and the Envelope following until edited (17 Nov)

**One drawing for every envelope.** The fade's envelope in Routings was the one drawing
with handles; the amp envelope's curve on Play and the Envelope card's in its editor were
pictures, one an SVG stretched to fill its width and one a canvas. Since 17 Nov all of them
are `envelopeDrawing`, the fade's code made general: a frame (where it is drawn) and a spec
(what it reads, what a handle writes). The knobs' three are `knobEnvelope` over it, writing
their knobs as a hand on the knob does - the value, an input event as it moves, a change
event as it lets go - so the host, the morph, a hand's link and undo hear nothing new, and
undo makes one step of a drag because it waits for the pointer to lift. `dragenvtest.py`.

Three things that were wrong on the way, each worth knowing:

- **A drawing stretched to fill its width cannot be held.** The amp's curve scaled its
  stretches by their sum, so dragging the attack moved every other corner, and a handle ran
  away from the pointer. The knobs' drawings use the fade's rule - each stretch the square
  root of its time over its knob's range - and start the release at one place whatever the
  attack and decay, the hold taking the slack (`holdAt`), so the release's handle stays put
  while the corner moves. The cost is a curve that sits to the left at short times.
- **`preserveAspectRatio="none"` makes handles ovals.** The knobs' drawings set their
  viewBox to their own size in pixels on every paint (`envPixelFrame`), which keeps a circle
  a circle at any column width, and repaint when the size changes, not only the values.
- **Two document Escape listeners run in the order they were added.** The voice filter's
  drawing is not an overlay (a handle's right-click menu is one, and opening an overlay
  shuts the last), so it has its own Esc; added earlier in the script than the overlay's,
  it ran first and shut itself with the menu still open over it. It now stands aside while
  an overlay is open.

**The voice filter's drawing opens from its heading.** A drawing in the section did not fit
Play at every window: at 1100x860 the filter shares a column with the amp envelope, with 27
px to spare, and the drawing is 40. So *Its envelope* is a button with a small copy of the
curve, opening the drawing over the section's top, above the heading so the four knobs stay
in sight.

**Following is shown, not stored.** The Envelope follows the amp envelope until it is
edited. Following, its knobs hold the stored four (a setup's `menvAtk`..`menvRel`, which a
code carries whether it follows or not) and show the amp's through `knobShows`, which
`knobValue` reads for the face and the drag's start. Writing the amp's into them instead
would have changed every code saved while following, and a preset's round trip. The first
edit - the knob turned (`beforeTurn` in `dressKnob`), an arrow on it, a value typed, a
handle - copies the amp's four in, applies the edit, and sets `menvOwn` (`menvAdopt`);
Reset, two presses, and *Follow* set it back (`menvFollowAmp`, `knobReset`). `setControl`,
which suites use, is no hand and adopts nothing: a suite that wants it its own sets the
checkbox.

## Envelopes as drawn shapes, and seven traps on the way (18 Nov)

The amp's, the filter's and the Envelope card's envelopes are multi-segment
shapes (`mseg-design.md`, *As built*), each a string field the core parses
(`scope/mseg_shape.h`) and plays by one law (`scope/mseg.h`), opened from a
small block into a popover beside it. `msegtest.py`; it replaced
`dragenvtest.py`, which dragged the three handles of a drawing that is gone.

- **A new field named for what it is, not for where it lives, collides.** The
  envelope's delay was first `delayMs`, which is the echo's: the upper hand's
  echo went silent, since B's twin overwrote it. Envelope fields are
  `envDelayMs`, `envHoldMs`, `fDelayMs`, `menvDelayMs` and so on. The schema
  would not catch it: both are numbers.
- **Wire a plot's listeners once.** The popover reuses one svg for the amp's
  and the filter's shape; wiring on every open added another set each time,
  and a double press added a point four times. The plot keeps its state on the
  svg (`svg._plot`) and is wired the first time only.
- **A drawing refitted while a point is held moves it away.** The vertical
  scale fits the shape with headroom (`room`, 0.15), and the scale is held for
  the length of a drag (`plot.k`); refitted on every move, a point dragged up
  raised the ceiling and slid down under the pointer. A test reading the
  value after the release read a refitted drawing, so `msegtest.py` reads it
  while the pointer is down.
- **Repainting on focus takes the focus.** A focusin handler that redrew the
  handles replaced the focused one, so Shift+F10 opened its menu on nothing.
  Focus only toggles `.is-sel`.
- **A ring drawn over a point takes its presses.** The hold's gold ring sat on
  the peak at Hold nought; it is drawn under the points, with a smaller hit
  area, and kept `MSEG_HOLD_AWAY` pixels off, the offset taken out of its drag.
- **An id is one element.** The card's *Hold a note* button was first
  `menvHold`, the Envelope's Hold knob, and the page failed to load. It is
  `menvHoldNote`.
- **A press outside a popover includes the line that explains it.** The info
  line's *More* closed the filter's popover, which moved its knobs back to the
  store, so the card it opened had no next control to step to. `#infoMore` is
  inside, for that.

The plugin serves the drawn envelopes' places (the dot on each drawing) after
everything else in `lfos.bin`, five values, so no reading before them moved;
the shell test reads them in their place, with the bytes at rest as its null.

## The core paints, and two traps on the way (18 Nov)

Painting's step 1 is in the core only (`core/include/scope/paint.h`, held by
`core/tests/pieces/painting.py`, heard on `web/docs/listening/painting-step1/`). The page
is untouched and the switch is internal (`Instrument::setPainting`), so nothing here
changes until step 2. Two things learned building it:

- **A mutant that does not compile is not a mutant that survived.** The pieces'
  `PIECES_INCLUDE` builds every tool with `-Werror`, so a mutation that leaves a variable
  unused (here, reading every note's ring at 220 Hz, which left `hz` unread) fails to build,
  and a harness that only greps the output for `FAIL` reports it green. Read the exit code,
  or make the mutation keep the variable in use (`220 + 0 * hz`), before believing a
  survivor.
- **The study's dry-brush rule swallows picked-up paint.** A bristle group under half a
  load lays only where the paint stands above the brush's mean, so a nearly empty brush
  that picked wet paint up could never put it down on bare canvas: the pick-up, restored,
  did nothing measurable. What a brush picks up is kept apart, on the tips (`carry`), and
  smears on wherever they touch, while the brush's own load keeps the dry-brush rule.

## Painting live, and three traps on the way (18 Nov)

Step 2 of painting (`web/docs/painting-design.md`): Trace · Paint on the screen's toolbar,
the painting's own Persistence on the one knob, the look painted on the graphics card from
the core's strokes (`paintView`), held by `painttest.py` and `paintcosttest.py`.

- **A knob that means two values needs two hands.** The instrument keeps a slider moved as
  a hand keyed by the slider's id, and a later hand on the same key replaces the earlier
  one. So the Persistence knob moved in Paint and then in Trace kept only the trace's, and
  a reopened state lost the painting's half-life. In Paint the knob's hand is kept as a
  control of its own, `paintPersistence`, with the value in seconds.
- **Fading a whole float canvas every frame is a software renderer's undoing.** SwiftShader
  (a headless browser, a machine whose drivers it stands in for) managed about five frames
  a second at 768 square with a pass over every pixel. The fade is a gain instead: paint
  stored grown by the half-life and read over it, so a frame touches only its stamps' box.
- **A canvas asked for WebGL 2 cannot then give a 2D context**, even when WebGL 2 was
  refused a float target: the plain drawing replaces the canvas with a fresh one.


## Play with its figures, and five traps on the way (18 Nov)

Play as `web/docs/play-figures.md` draws it: the band, a settings row, and a figure area
with Amp, Filter and Wave, nothing dealt into columns (`layoutBenchBody`'s `play` branch,
`setFigSub`, `paintFigs`, `fitFilter`, `paintCycle`); the small blocks and the popover went.
`patchtest.py` holds every box on Play still to half a pixel across what can be chosen
(`playfigs.py` is the measure, shared with `msegtest.py`, `fittest.py` and `striptest.py`).

- **A wrapping flex row stretches its lines.** With `align-content: normal` the spare height
  under the columns was shared between the band's line and theirs, so the band had half of
  it under it: 124 px at 1660x1050, growing with the window. `align-content: flex-start` on
  the body; `web/docs/mockups/play-figures/checks/gap_cause.py` is the proof against the old page.
- **A fixed column in a narrow box widens the page, and a finger's drag becomes a scroll.**
  The info line's menu note and More were given a 132 px column of their own so the line's
  words cannot move them; on a phone the line is 82 px wide, the column overflowed, the page
  grew wider than the window, and `knobtest.py`'s finger stopped turning a knob on Ink. The
  column is `minmax(0, 132px)`, with the line's overflow hidden.
- **Hidden rows move what is beside them.** The filter's envelope's rows were `hidden` while
  the filter was off, which in the popover's store cost nothing; in the figure they took the
  knob row away, the drawing grew into the room and everything in the header moved. Greyed and
  disabled, not hidden. The same for a pressed link button, whose thicker rule grew it a pixel
  (a fixed height), and the link pills, whose words are different widths (one width).
- **A grid row with a spanning item gets the item's spare height.** The band's strip spans its
  two rows; in Dyad the left column is shorter, so the strip's height went to the heading's row
  and the mode switch moved down 8 px. `grid-template-rows: auto minmax(0, 1fr)` gives it to
  the second row.
- **A tab dealt into more columns than it has sections measures them wrong.** Ink kept two
  sections when the Drawn cycle and the Drawbars went to Wave; dealt into three, the empty
  third folded away and the two stood wider and shorter than they were measured at
  (`fittest.py`'s 315 against 247). `wantColumns` never asks for more columns than sections.

By notes the octave buttons give way to *low* and *high*; at first the keys moved 20 px with them,
and the owner's rule has no exceptions, so each keeps its place unseen while the other shows
(`.kb-ends[hidden]`, `.kb-oct[hidden]`, visibility rather than display), at the cost of 40 px of keys
in every split; `patchtest.py` holds Notes, its count and its counted end, with the old way as its
null. Measured and left: Wave's drawing at 960x600 is 121 px, a pixel over the rule, where the
mockup had 124.

## Paint width, and three traps on the way (18 Nov)

Three base brush widths for the owner to choose between (`PaintParams::width`, internal; the
page `web/docs/listening/paint-width/`), the beads in a run, and the look drawn on the core's
own footprint (`painting-design.md`, *What paint width built*).

- **The beads were the brushwork, not the frame rate.** The core lays its stamps at sixty a
  second of audio time whatever the face does, so the face's frame rate only batches them;
  a phrase's stamps painted at 60 and at 4 frames a second are the same picture. Look at the
  stamps (`render.cpp` there writes every one) before blaming the renderer. A run was beads
  because each short note was a brush of its own; a melody is one stroke now (`join`) while
  the last note still sounds at the strike, by its own envelope, or under the pedal. The
  first rule was 0.45 s by the clock, the study's, and it was the wrong question: a pad's
  slow melody split and a quick pluck's joined. Ask the sound. Under the pedal the brush it
  takes up may already have lifted, so the hand's last stroke is kept as it lifts
  (`lifted_`), and goes on from its pitch where the turn is now, not from where it stopped -
  from there it would draw a chord across the canvas.
- **A check calibrated at one width fails at another for reasons of its own.** Mono's and
  Dyad's checks count the paint within a cell and a half of a ring, and E4's ring is three
  cells from A3's: at width 2 a brush reaches across both. They run at width 1
  (`setPaintWidth`), since where a line paints is the question, not how wide. The page's
  `painttest.py` fell into it three more times when medium became the default (19 Nov): Mono's
  band of 1.5 cells caught 70 per cent of a stroke twice as wide (it is 3 now, with a null an
  octave up); the run's null, one stamp in eight, drew a whole stroke with a brush whose
  stamps overlap that far (one in 24 now); and the run's arc ran to its last stamp, so the
  last note's release, tapering to nothing as a sound does, read as a break (it ends at the
  last note's let-go). When a width changes, rerun every check that counts cells.
- **A look that draws its own footprint is a look that lies.** The face computed the stamp's
  tip from its pixels (`max(1.2, 0.15 w)`) while the core's is `max(0.75 cells, 0.15 w)`: a
  shorter tip with the core's deposit per length laid about half the paint, which was the
  faint wires. The shader now takes the core's half width and tip in its cells (`uCell`), and
  `painttest.py` holds the look's stroke to the map's width, with the null drawn twice as wide.
- **A test that records what the face is served must not record its own replay.**
  `painttest.py` wraps `paintView.take` to keep the strokes, then paints them again through
  `take`: the first version replayed through the wrapper, so the second replay painted the
  first's stamps too and the 4 fps picture had twice the 60's. It replays through the
  original now. And a run timed by the page's `setTimeout` under SwiftShader bunched its notes
  into chords; the run is played by a core of its own, block by block (`makeWasmBrain`).

## The Keyboard band with room, and the Generator as Wave's header (19 Nov)

`web/docs/play-band.md`, built from the mockup the owner approved. The band is a grid of two
columns and three rows at one height (140 px, 120 compact): the split row over the keys, the keys,
one line. Measured in the brand's webfonts, two hands by notes with a chord held: the keys 596x74 at
1400x900 and 1660x1050 (498x65 at 960x600, from testing's 44 and 36 tall); the split row's tightest
spare 9.6 px at 1100x860; the stacked filter's two drawings 128 px at 1660x1050, 8 over the floor.
What was learned on the way:

- **The mockup's words were mixed case and the page's switches were capitals.** The split row
  measured 13 px wider on the page than in the mockup, enough to cut it at 1100x860: `.caps`
  sets both the capitals and the weight. Key · Notes · Layer and Lowest · Highest are mixed case,
  as mocked, with the weight set on the row. Compare a mockup's widths with the page's before
  trusting its spare room.
- **A compact rule on `.grow` gave Expression's fields 90 px of height.** `[data-compact]
  .bench-body .menu-row .grow { flex-basis: 90px }` is a width in a row and a height in a column;
  in the new Expression row each field is a column, so the menus rose 50 px over the band's line.
  The play row's own rule says `flex: 0 0 auto` at a specificity that wins.
- **A flex column squeezes its children before it overflows.** The pairing menu's long names
  wrapped *Tune a chord* onto two lines in the 196 px compact column, and the column shrank the
  mode switch to fit. The menu says *each* and *A vs B* (the full names its options' titles, as
  the other shortened menus), and nothing in the band's left column shrinks, so what does not fit
  is seen to.
- **A section moved into a figure's view is still a section.** The Generator is moved into the
  Wave view as its header (`data-play="head"`, `data-fig="wave"`) rather than nested in the
  markup, so `benchGroupsAll`, the store and the morph's markup order are untouched, and
  `showControl` chooses Wave from the section's own `data-fig`. What the Wave figure's dots said
  went into the Generator's notes, since its dots are the ones at the header's end now.

By notes the keys stay and say which hand each note goes to: numbered on its own key from the
counted end, the ink the hand it was dealt to (`layerHandOf`, what plays), the number its pitch's
place (what will). The two can differ for a Chord window while a chord lands; that is accepted.
`patchtest.py` holds every box on Play across the band's states, and in each the line on one line,
the split row uncut and nothing over the keys, with testing's ways as its nulls; `striptest.py`
the places, the numbers on their keys and the rule.

## Three faults from a review of testing (19 Nov)

- **A rule rescoped is a rule some element lost.** On 17 Nov the fade's envelope rules went from
  `.fade-env …` to `.env-draw …` when the knobs' envelopes took them, and the three new drawings got
  the class; the fade's own `<svg>` in Routings did not. Its words stood at the page's 16 px
  ("held" and "out" ran together), its points were grey discs and its line had no stroke, and no
  check looked at it as drawn. It has the class; `fadetest.py` reads its rendered boxes (words
  small, apart and inside; points inside; the line stroked), with the class taken away as its null.
  When a selector's scope changes, grep for every element that matched the old one.
- **A name drawn beside a plot needs the room it takes.** The X-Y screen's vertical name was
  drawn 10 px left of a plot 16 px in, and 10 px tall, so 4 px of it were off the canvas at every
  window. The plot stays where it is (the picture and what Scan reads do not move for a label); the
  name comes in by its own glyphs' measure. `windowtest.py` reads the screen's pixels: ink beside
  the plot, none in the canvas's first two columns or last two rows, with the old place as its null.
- **An off module hid its arrow.** `.fx-module[data-on="0"] .fx-open { display: none }` folded the
  arrow with the knobs, so only the EQ (exempted) could be opened while off. The arrow fits the
  folded line without growing it, so showing it moves nothing; opening never switches a module on.
  `racktest.py` holds every arrow seen, on top and opening its module off, and the rack's boxes as
  they were with the arrows hidden.

## The LFOs drawn, and six traps on the way (19 Nov)

`web/docs/lfo-drawn.md`. An LFO's shape is one cycle of points (`scope/lfo_shape.h`), drawn in its
card's editor, which is one column now as the Envelope's is. Today's five shapes still take
`lfoStep`'s own path in the core, untouched while no shape is drawn, so every setup that exists
plays as it did; each has a drawn twin, and the first edit adopts it. The core's
`pieces/lfo_drawn.py` holds the twins to that path at three rates and two sample rates (the saws,
the square and Random to the bit; the sine 7e-16; the triangle 3e-11), and `lfotest.py` the
editor by real mouse, its fit at six windows and 43 boxes that must not move. What was learned on
the way:

- **Write the text before the shape.** The first edit writes the twin's text into the hidden
  `lfoDrawn<i>` box and then sets the shape menu to `drawn`, each by its change event, so the
  instrument has the points when it is told to play them. The other way round, the core is
  told to play a drawing it has not got, and plays its fallback, the sine, for a frame. The core's
  `restoreSetup` follows the same order for a setup.
- **A mutant that does not compile reads as no failures.** The piece's runner counts the lines
  that say FAIL; a mutation that left a parameter unused failed `-Werror` and printed none, which
  looked like a survivor. Mutate so the code still compiles (`fresh || true`), and read the
  return code as well as the count.
- **A check that never reaches the event it is about.** The adoption check swapped the twin in
  at 0.37 Hz after half a second, before Random had wrapped once, so it held nought on both sides
  and passed with the held level thrown away. It runs at 7.9 Hz now, a dozen levels in.
- **One Esc shut a point's menu and the editor under it.** The editor's Esc listener was added
  before the overlay's and did not ask whether a menu was open; it was so over the Envelope's
  editor too. Esc shuts a menu first now (`overlay`), the editor only when none is open.
- **Words that change width, and links that grow when pressed.** The shape's name (*Sine · as
  today*, *Drawn · 5 points, 1 random*) takes the room up to the Grid; the head's reading and an
  LFO card's are boxes of one width, the card's saying the note value's short name (*1/4t*); and
  *Hold a note* and *Silence* are held to one height pressed or not, as Play's figures' links are.

- **What the instrument serves is a frame behind an edit.** The drawing took every point's level
  from the levels the instrument serves, which after an edit are still the old shape's: a point
  just added was drawn where the old shape had a point at that index. The next frame hid it until
  the handles were drawn again only when what they show changes; then it stayed. Only a random
  point's level is the instrument's (`lfoShown`); the rest are the drawing's own.

The face draws a random point where the core says it will land: the instrument serves each
LFO's line and its points' levels this pass after the envelopes' places (`Instrument::lfoLevels`,
on the site in `brain_readings` and in the plugin's `lfos.bin`), so nothing before them moved.

## Ink with its figures, and four traps on the way (19 Nov)

`web/docs/ink-figures.md`, built from the owner's decisions on the mockup. Ink is a figure area
alone: Oscillator and Shaping as subtabs, the sections moved in as the views. The drawings are the
page's arithmetic over the hand's tone, the core's formulas line for line, and `inkfigtest.py` holds
them to the core itself, built from `core/include` (`inkcore.cpp`). Measured in the brand's
webfonts the sizes are the spec's table to the pixel: the wave 802x428 at 1400x900 and 688x343 at
960x600, Shaping's curve and cycle 329x305 and 459x305 at 1400x900, stacked only at 1660x1050.
What was learned on the way:

- **A label's flex basis is a height in a column.** The page's `.menu-label` has a basis of 96 px,
  its width beside a control; laid out as a column (a menu's name over it in the control row) it
  stood 96 px tall, and the row took 213 px of the drawing's height. Give a column's children
  `flex: 0 0 auto`. (The band met the same with `.grow`, above.)
- **A knob between two menus is the one-line knob.** `.knob-row:not(.knob-row + .knob-row)
  :not(.before-knob)` (until 27 Dec `:not(:has(+ .knob-row))`) is how a lone knob among menu rows lies on one line; Spread, between
  Unison's menu and the end of the row, matched it and lay down. The row's own rule makes it a cell.
- **A fit made before the tab cards are built is a fit for another height.** The chosen card
  stands taller, so Ink fitted under the old cards ran 9 px over until a resize observer's next
  frame - which every suite that measures straight after `setBenchTab` saw. `setBenchTab` fits Ink
  again after building them, as it asks the rack's fold again.
- **The fold's sine is two libraries' sine.** The shaper's curve is the core's to the bit for
  drive and bits; with fold in it, V8's `Math.sin` and the C library's differ by one in the last
  place now and then (1.1e-16 at fold 0.2), so the check is in ulps there. The page's compiled core
  would carry a third.

Ink draws the settings, still: the tab lines' few-times-a-second paint asks, and the drawings are
redrawn only when what they draw has changed (a key over the tone, the sizes, the subtab and the
drift). `inkfigtest.py`'s stillness check counts redraws over 1.5 s with Unison on, and its null is
a clock put back. Calling the core's own module for the drawings was weighed: it needs each unison
copy alone and the bend's settled offset, which the oscillator has no export for, and two seconds of
settling a redraw; the comparison against the core keeps the second copy of the formulas honest.
Wave · Figure is kept by the browser as `scope.inkDraws`, under the testing page's prefix there.

## The controllers on the brush, and three traps on the way (20 Nov)

Painting, step 3 (`web/docs/painting-design.md`): the pedal, the mod wheel, the bend, velocity's
spatter and aftertouch act on the brush in the core, so the look and the map are the same stamps.

- **A stamp's time was the paint's clock, for a day.** As first built the pedal stopped the
  drying clock and the stamps carried it; the owner heard that as untrue to a pluck, and the
  revision of 20 Nov took it out (`Painter::wetClock` went). A stamp's `t` is the performance's
  time again, pedal or not.
- **Spatter thrown in the canvas's own x and y broke the turned-layout check** (a second layout
  must move only where paint lands): drops fly in the layout's terms - along the time and across
  the pitch - and the layout says where that is. Anything new the brush lays off its own path
  wants the same. It happened twice: the revision's blot, a ragged drop, had its edge turned to
  the canvas's x, and the same check (tables apart 0.0105 against a bound of 0.01, 0.0038 as
  first built) found it; it is turned to the way the stroke goes now.
- **The pieces' kit appends a scenario file to every tool's arguments.** A `paint_cpp` command with
  an optional trailing number reads that path as one (`atof`, nought) when the check leaves the
  number out: the spatter check passed its nulls and failed its check for no reason until it
  passed `-1` explicitly. Give every optional argument a value from the piece.

## The controllers revised: drops, the pull and a wider stamp (20 Nov)

The owner listened to step 3 and asked for the pedal to stop holding the paint, a wheel that rests
at the bottom and loads the brush plainly, a bend that can be seen at two semitones, and spatter
that is drops of paint rather than small strokes. Three things the revision learned:

- **A stamp is twenty-three floats now** (`Instrument::kStampFloats`, `PAINT_STAMP`): its kind - a
  brush's, a drop, the bend's pull - and two numbers. Every place that cut the face's rows at a
  literal twenty went wrong silently: `painttest.py`'s capture and replay sliced rows at 20, so the
  replayed look was rows misaligned by three floats and painted nothing, which surfaced as "the
  run's look is one unbroken stroke" failing at 0 per cent. Read the width from `PAINT_STAMP`,
  never a literal; renders that write the old twenty (`paint-width`'s) are widened with noughts,
  which is a brush's kind.
- **The look draws what the core lays, so change both or the check goes red.** The pull was first
  built as paint lifted and set down further on; turned into a smear in the core (spread evenly
  over the distance, `kPullSamples`), the shader was left lifting it, and the look showed four
  times the map's pull past the stroke (0.63 per cent against 0.17). `painttest.py`'s look-equals-
  map checks for the pull and the drops are what found it; a new kind of stamp wants one.
- **The bend's knife, and what its pictures taught** (20 Nov). A displacement that tiles the stroke in
  strips has four ways to draw lines that are not there, each found on a picture before any check:
  straight strips on a curved stroke leave a wedge between each pair (they are polar about the
  ring's centre now); the brush's own stamps reach a cell and a half behind it, over a strip just
  levelled (the strip starts two cells back); a chord's brushes each cutting a swath overlap in
  staggered slices (one knife a hand); and a quantity worked out a frame at a time - the push -
  jitters with the MIDI messages' arrival, which the map's cells hide and the look's pixels draw
  as a saw (it is smoothed strip to strip). `pieces/painting.py`'s knife checks read the far
  edge's roughness and the plane's tone because of these; the unsmoothed push is their mutant.
- **A cell is not a pixel when the thing laid is narrower than the cell** (20 Nov). A knife strip
  is a frame's travel along the stroke, about 0.6 of a map cell, so the cells along every seam are
  shared by two strips or three. The core levelled a cell as though its paint were even across it,
  `thick * (1 - in * k)`, and so wiped the share of the last strip's fresh slab that sat in the
  cell, laying none of it back: the map kept about three quarters of what the strips laid past the
  stroke. The look cuts each pixel once and lost nothing, so it drew a third more paint past the
  band than the map held - the same look-against-map check at 1.34 to 1.38 against a bound of
  1.35, passing by lot. Found by replaying the core's own stamps a frame at a time beside its map
  written every frame, then one strip alone, then per pixel against the formula: the look was the
  formula to a millionth and the core was not. Now each run of the knife keeps, per cell, how much
  of the cell it has levelled and what it laid there, and a strip levels only the rest
  (`knifeLevelled_`, `knifeLaid_`). `pieces/painting.py` holds the map to what the strips' own
  stamps say they laid past the stroke, each faded by its age, to two per cent; the old formula
  reads 0.77. Anything else the core lays narrower than a cell at a time can fail the same way.
- **A loaded machine stretches a live case, and the look parts from the map on a second lap**
  (21 Nov). painttest's pull check failed only in the full run. Captured there - the worklet's
  MIDI logged with the block each message came in, and played again offline to the block, which
  gave the live map to the last digit - the quick bend's twenty messages had reached the core over
  ten seconds and the note was held thirteen and a half: each `p.evaluate` took a third of a second
  or more under that load, and a page's `setTimeout` stretches as well. Held that long, the brush
  laps its own stroke, and from the second lap the look holds more paint than the map, 1.38 times
  by the end of a 13 s note with no bend at all - the same on testing's core and page (step 2's,
  not the knife's; not yet explained, and it is the next thing to look at in the look). So the
  look-against-map half of the pull check is now played by a core of its own in the page
  (`PULL_RUN`, as `PLAY_RUN` is), the case to the block whatever the load, and the live figures
  are printed beside it, not judged; the live half, the map's pull as a port sends it, stays
  live, and since a stretched bend pushes less (0.22% in one full run), what it holds live is that
  a port's bend reaches the brush - knife strips served, none unbent - and the push itself, the
  same bound, is judged on `PULL_RUN`. The rule: a check that compares two things the instrument
  computes, or a quantity of a gesture, should not depend on how long the machine took to send the
  gesture; drive it by the core's clock. Also found:
  a six-second bend draws the stroke five to eight per cent heavier in the look than the map holds,
  since the knife lays the core's slab as an amount and the look levels its own slightly thinner
  paint to it (past the band they agree); the look faded at most a quarter of a second a frame, so a
  face drawing under four frames a second kept more paint than the map (it fades by the time since
  its last frame now, the clock reset on show and Clear); and the face counts the stamps it misses
  or lets go and the maps it is sent (`paintView.lost`, `mapsTaken`).
- **A held note's second lap, and two rules the look and the map kept differently** (21 Nov). The
  look's 1.38 times the map by the end of a 13 s note was the look's. It stored wetness as the time
  paint was laid, and over paint under a hundredth wet it set that time to the deposit's: a thin fresh
  coat on the first lap's dry stroke made the whole pixel fresh, so the brush's next stamps mixed into
  it rather than covering it, keeping the old paint under the new. The core keeps wetness by paint,
  (wet before * kept + laid) over all. The look now writes the laid time that gives the core's
  wetness (`laidFor`, the inverse of `wetOf`). Found by stepping one frame at a time from states the
  two agreed on (wetness 0.0039 against 0.0051, paint per cell 0.168 against 0.175): on the first lap
  both laid about 0.6 a frame, on the second the look 0.53 and the map 0.09. Then a second gap, a
  slow drift to 0.90 by the third turn, was the dry brush: a nearly empty bristle group catches only
  on high points, and the map took them from the dried paint and the look from the canvas's weave.
  Both take both now - the core each cell's pixels' weave (`paintWeave`, the look's WEAVE shader in
  C++), the mean of their catch, and the look the paint's height by its cell (nine of its pixels)
  against the core's `firmMean`, which brush stamps carry in their spare `a`. The look stands about
  0.955 of the map on every turn, the rest its shorter outer bristles. Two general lessons: a value
  stored in another form (a time for a wetness) has to be written so it reads back as the same value,
  not by a rule that is right at its ends; and a rule thresholded by a clamp gives a different mean
  read per pixel than per cell, so read it at the resolution the other side does. `painttest.py`
  holds two and a half turns, with the old figures as its null; mutants of each fix go red. The
  cell's firm paint is read once a batch, before the stamps' loop: inside it SwiftShader ran the
  eighteen reads for every stamp, dry or not, and the look's frame rate fell from about ten frames
  in paintcosttest's four seconds to seven. On 21 Nov that check's more than ten frames sat at the
  edge for testing's own head too (interleaved, 11, 11, 9, 9 there and 9, 11, 10, 8 here): the
  container was slower that day than on 20 Nov, when testing painted 17.
- **What the suites seen red only under load were waiting on** (21 Nov). Each was red in a full run and
  green alone; each was something real once looked at, and none needed a bound moved or a timeout raised:
  - `strike`: A's picture moved with nothing striking it because A breathes - its Scan at 100 read its
    own picture - and its fifth, tempered, beat once in three seconds, and the read 1.5 s in by the wall's
    clock was on the picture's rise. Strike at nought, A wandered 0.071 to 0.114. A's Scan at nought, an
    octave in A's half and three seconds heard: the nulls read 0.0001 to 0.0004, the strike 0.03.
  - `layerplane`: A's peak over 4096 samples wandered 2.1 per cent with nothing changed (a tempered
    fifth's beat), past the 2 asked; over 16384 it holds within 0.5, and the reads wait on what was heard.
  - `photo`: the grid fades on the instrument's frames and the canvas on the page's; both were divided by
    the page's count, and a loaded page draws fewer. The grid's rate is now by the instrument's frames.
  - `cap`: the microphone's ring was waited for until its oldest end was written, but a gap could stay
    anywhere in it (4394 and 11258 samples of zeros at the first look); now until no run of eight.
  - `scan` and `face` and `live`: reads by the wall's time, or before the lanes or the offset had come
    round. `waitHeard(ms)` (the page) resolves once the source has handed over `ms` of sound played after
    the call (`framesTaken`); `face` waits for the instrument's offset, `live` for all four lanes posted.
    Scan's held run hooks its stop into that script by a string, and the first version of this change took
    the string away, so the suite stopped at its own assertion in both full runs: the stop is now made at
    two seconds heard, in the reading loop, as the samples are taken.
  - `lfo`: a drag read 300 ms after the mouse came up; now waited for, the menu gone first. Not reproduced
    red under load, so the cause is likely rather than shown.
  - `clock`: not fixed. Its ticks, stamped with when they were due rather than when the timer let them go,
    still read 132 to 142 BPM under busy loops on either version; the core's lateness correction did not take
    them back, and why is not yet known. It is serial, and alone on 21 Nov's slow container read 133 once.
  - `paintcost`'s null (the trace twice within a fifth): fixed 22 Nov, and not by the instance. Red once
    in two full runs, alone, 0.4271 against 0.3392, and later red alone and on testing alike. Nothing
    differs instance to instance: the same instance, run ten times in a row, read 0.42 to 0.68 ms a block,
    and a fixed loop of plain JavaScript, timed ten times running on an empty page, read 20 to 39 ms - the
    shared container's own speed swings by a third from one second to the next. Each whole run measured its
    moment. Now the four instances (trace, painting, the trace again, and a trace doing each block twice)
    are run in quarter-second slices taken in turn, the best slice each: the two traces read within 0 to 3
    per cent in five runs alone, and the doubled trace 1.9 to 2.1 times the trace, which the fifth's band
    must see (its own null). Why the interleaving tried before did not settle it is not shown: the entry
    says each run was a new instance, and if each slice was, each paid its own warm-up and its own moment.
- **Paint a batch in tiles, each with the stamps that reach it** (21 Nov). The look painted a batch's
  whole box, every pixel running every stamp - for a chord round the ring a box of 450 pixels a side
  times up to 256 stamps, nearly all of which could not touch it, and SwiftShader skips no branch. Each
  batch is now 32-pixel tiles, each drawn with the stamps whose reach crosses it, in their order, all
  from the canvas as the batch found it and copied back after: the same stamps in the same order at
  every pixel, so the look is the same to the bit (three phrases' worth, compared pixel for pixel), and
  `paintcosttest.py` paints 24 to 26 frames in its four seconds where testing's head paints 9 to 11 on
  the same container. Smaller tiles cost the page more time than they save (16: 17 to 22 frames), larger
  ones save less (64: 12 or 13). What makes it exact: anything a stamp's shader reads by the batch -
  the dry brush's cell, read at the batch's first stamp's time - is a uniform (`uT0`), not the tile's
  first stamp.
- **SwiftShader runs the branch not taken** (20 Nov). The drops and the knife put two branches
  in the paint shader's loop over a batch's stamps, and every brush stamp paid for both: the
  look's frame rate halved and `paintcosttest.py` went red, two commits after the change that
  caused it (2326b26), because the suite was not run whole in between. A batch of brush stamps
  alone is painted by a program compiled with the brush's code only (`#define KIND 0`), which
  leaves the batches and so the look the same to the bit. Splitting batches by kind instead was
  faster still but moved the knife's reads a batch on, and changed the look. A real graphics card
  skips a branch every pixel agrees on; the software one in every cloud session and the plugin's
  tests does not, so cost a shader by what it holds, not by what it takes.
- **The splayed strike was tried three ways and parked** (20 Nov). The owner asked for a hard strike
  to look like a hard-pressed brush whose bristles splay. Three designs, each in the history: a fan
  of straight clumped fingers with the stroke after running as separate tracks (bb419d6: "the
  stroke after also doesn't look right ... the paint all joins up together and is seamless"); a
  flare closing seamlessly into the stroke (de8a11f: "The lines are far too straight, and it is
  too seamless, and it also doesn't look like paint ... the splaying should be out from where it
  lands, almost like its epicentre, then it gets dragged from there"); and a strike lab of knobs
  (web/docs/labs/strike-lab/), which did not find it either. The owner went back to the drops with
  teardrop tails ("the closest one we've had, and we can get this right later"), restored exactly
  as at b0c1db9, and nothing of the fan or the flare is left in the core or the shader. Resume in
  the lab: it paints with the face's own shader from stamps the core already lays.
- **A drop's shape is one function in two languages** (`paintDropCover` in `paint.h`, `dropCover` in the
  shader), the same hash, and the map samples each cell at the look's six by six pixel centres, so
  a drop lands the same paint in both. Keep them line for line.

## The suite's signal restored (20 Nov)

For days every full run was red in the same places, which teaches everyone to ignore red. Each
cause, and what it says about writing the next check:

- **A null that cannot go red is a check the machine changed under you.** `washtest.py`'s pink
  null puts the old fade back on an accelerated canvas and expects the screen to go pink; from 16
  Nov it stayed the paper on every run. The fade was not in question: the container's Chromium
  (153) starts through a wrapper that drops `--use-gl=angle` and `--use-angle=swiftshader` unless
  `CHROMIUM_KEEP_GL_SWITCHES=1` is set, and without them the 2D canvas is software whatever the
  other switches say, so the "accelerated" browser read the very canvas it was there to get away
  from. With the variable, the old fade turns the screen (255, 236, 236), the owner's pink. The
  section now asks `chrome://gpu` first whether its canvas is the GPU's, with the suites' own
  browser (software) as that check's null. Any suite that depends on a launch switch should
  check the switch took effect.
- **"The latest window" after a wall-clock wait is a window anywhere.** `braintest.py`'s clock
  checks and `layertest.py`'s ghost check slept for so many milliseconds after the key and read
  the ring's latest samples. Under load the sleep runs long and the window slides off the note,
  onto its release, or off the front of a short one. Recorded off the samples instead, every
  chunk the worklet hands back, tapped through `state.source.absorb` from just before the key, and
  read at a place in them found from the note's own onset, Free's "warble" turned out to be
  20.2 cents every time in one frame: the window began 0.4 s after the key, exactly where Free's
  400 ms repeat comes in, and that 20 ms holds its attack. The wall-clock window opened there
  only sometimes. A flake that measures the same thing every time once timing is removed was a
  fixture problem all along. And hold the note by its samples too: under load a headless
  browser's audio runs behind the wall clock, so a 2000 ms `setTimeout` is less than two seconds
  of note.
- **A once-a-frame value and a once-a-chunk value are not read together by a timer.** The trigger
  position an LFO moves is written in `applyModMatrix`, once a frame; the picture comes a chunk at
  a time. Read on a timer of the test's own, a busy page let chunks in between the two and r fell
  to 0.84. Read in a `requestAnimationFrame` callback, which runs straight after the page's own,
  both are what that frame drew from.
- **Time a slewed reading by the instrument's samples, not the page's frames.** `hearingtest.py`
  traced the pitch's glide once a frame at the frame's time; beside other suites only 20 frames
  came in 900 ms, and chunks arrive in bunches, so a frame's time is not the sound's. Traced per
  chunk at each chunk's sample position it reads the slew limit itself, 4.00 a second. Its other
  slewed readings (a held A4, the rotation routed from brightness) are asked until they arrive or
  five seconds pass, as its plain pitch already was; a reading that never arrives still fails.
- **One turn, one message.** The site's host gathered a turn's messages to the worklet so a chord
  played in one turn would be struck at once, then posted them one `postMessage` each. Each is a
  task on the worklet's thread, and a busy one can run blocks between them: once under load G3
  of G3 E3 C3 was dealt a hand by itself. A turn now goes as `{ batch }`, unpacked in one task;
  the suites that tap the port (`braintest`, `livetest`, `wheeltest`) unpack it too. This one
  would not come again on demand - sixty chords under load each landed in one block - so its
  evidence is the one failure's dealing, which only that ordering produces.
- **A native timing ratio is on the thread's clock.** `budget_cpp` timed each case on the wall
  clock, best of five; under sustained load every second was preempted somewhere, unevenly by
  case, and morph x7 read 1.54 of the median against 1.34 alone (bound 1.6). On
  `CLOCK_THREAD_CPUTIME_ID` the loaded run reads as alone.
- **A measurement against a reference is only as still as the reference.** `responsetest.py`'s
  Swell-off chord at Picture 100 rose 2.01 dB against nought - deterministic, offline - and the
  rise was the reference's dip: the owner's code the test plays carries a phaser, a delay at 47
  feedback and a reverb, whose LFO and feedback moved the nought reference 3.6 dB by themselves
  while the Picture's own level fell. It had crept past 1.5 over three sound changes from 13 Nov.
  It was first put down to the chord's equal-tempered beat, and that was wrong: just intonation and
  a single note swung the same, which a beat cannot do. The chords are now held dry (those three
  mixes at nought, which the Picture still reaches into), the reference is still (0.23 and 0.92
  dB), and the measure, window and bound are unchanged. Before subtracting a reference, measure
  the reference alone - and test a diagnosis with a fixture that cannot have the cause.
- **A verdict must not depend on where a note lands.** The Slow pad's late movement, rendered
  offline with the key at 0.9 to 2.0 s after the preset loads and nothing else changed, is 0.0195
  to 0.034: Breathing's 0.02 floor sits inside what the preset does as shipped, and on the page,
  where the key landed wherever the timing put it, the heading passed or failed by lot. Load only
  reshuffled the lot. `honestytest.py` now has the page load each preset and hand over its setup
  code, renders every probe offline at five key moments with `render_cpp`, and judges each by its
  worst moment (its null: every Settled preset judged as Breathing, red). It runs in three minutes
  and in the pool. The Slow pad fails as shipped; its re-voicing is the owner's, and two
  candidates are on `web/docs/listening/slow-pad/`. Before calling a check flaky, render it
  offline and move the one thing load moves.
- **Which suites take the GL switches, and what they get.** Only `washtest`, `painttest` and
  `paintcosttest` ask for them. The paint suites need WebGL 2, which Playwright's own
  `--use-angle=swiftshader-webgl` gives them whether or not the switches are kept; kept, the
  whole compositor goes onto SwiftShader, the face draws at 2 fps rather than 13 and
  `paintcosttest` fails on its frame count, while the core's own costs do not move (0.337 and
  0.339 ms a block). So `CHROMIUM_KEEP_GL_SWITCHES=1` is set on washtest's one accelerated
  browser, where the 2D canvas is the thing under test, and nowhere else; painttest requires the
  face to paint on the graphics card, and paintcosttest's cost now does too.
- **A batch has one receiver.** The outbox is the site host's (`makeBrainHost`), and only the
  worklet's port is sent `{ batch }`, which `BrainProcessor.hand` unpacks before the compiled core
  sees a message. The stand-in on the page's thread is told a message at a time, the plugin's
  bridge is JUCE's (an event a call), and core_tests drives `makeWasmBrain` directly, so none of
  them meets one. `braintest.py` holds a chord played in one turn to one post of three notes,
  with a turn between them (three posts) as its null; the page with the old post-each put back
  reads three posts, red.
- **Serial means alone on the machine.** Some of these flakes were serial suites run while
  another session's `core_tests.py` or a proof render loaded the container. `run.py` cannot see
  another process; don't start one beside it.

## The UI review's three builds, and nine traps on the way (20 Nov)

The owner reviewed three mockups (`web/docs/scope-measure.md`, `picture-strip.md`,
`perform.md`) and they are built: Scope & measure by subject, four subtabs in one box; the
Picture strip the window's width with the info line's whole sentence; Perform with every
control named, the arpeggiator drawn and the clock a sentence. `uireviewtest.py` holds all
three. What was learned:

- **The knob layout's parent rule outranks a one-class layout rule.** `.holds-knobs.holds-knobs`
  gives every other child of a parent of knobs a line of its own, and
  `.holds-knobs.holds-knobs > :not(.knob-row)` is three classes, as the `:has(> .menu-row.knob-row)`
  it replaced on 27 Dec was. A
  row of a switch and two knobs (`.perform-knobs`) laid out with one class wrapped the switch onto
  a line of its own and stretched it across the panel. The panels' rules are written under the
  panel's id or two classes deep; the Picture strip had already found this.
- **Under the page's zoom, a rectangle is the window's and a style is the page's.** At 960x600
  the page is zoomed to 90 per cent (F8), `getBoundingClientRect` answers in the window's pixels
  and `style.top` is read in the page's, so a panel placed from the toolbar's rectangle sat 10
  per cent off. `placeMeasure` divides by `pageZoom` before it compares a rectangle with a style.
  The other panels' placement was not changed; it is a candidate for the same fix.
- **A setter defined before the knobs' constant is in its dead zone.** The morph's reading
  follows its fader through the input's own `value` setter, as a knob's face does; written with
  the knobs' `RANGE_VALUE`, declared 22,000 lines further down, it threw at load. It takes the
  prototype's descriptor itself.
- **A line that may wrap must not set the height of the strip it is in.** Four lines of the info
  line are 86 px and the strip's content box is 68: in flow it made the strip 112 px at 1100x860.
  The line is laid over the strip's own height, reaching into its padding, so the strip is 90 px
  (80 compact) whatever it says, and the check is that every line in `CONTROL_WORDS` fits whole.
- **A null that cannot fail at a wide window.** The first null for "every line fits whole" was
  the old clamp of two lines; at 1660x1050 the full-width line fits every one of them in two, so
  the null passed nothing; three times over still fitted four lines there. It is each line said six times over now, which is cut everywhere.
- **A class name already taken.** The lane rows' name span was first `.lane-name`, which the
  Lanes rack's rows already style (`flex: 1 1 auto`, ellipsis); it is `.lane-word`. Grep the
  stylesheet for a class before giving it.
- **A control the instrument hears by its click stays a button.** The Width's switch became one
  checkbox, Draw width, at the owner's word. `widthHeard` and `widthDrawn` are what the core's
  restore and the plugin's panel post (`HOST_CLICKS`), so they are kept, out of sight, and the
  checkbox clicks the one it stands for; the setup, the plugin and the core hear what they
  heard, and `setWidthTo` ticks the box from whatever moved the value. Moving every reader to a
  new id would have meant a new host click in the core for a change of look.
- **Hidden moves its neighbours; a switch that is put away keeps its place.** Mid / side is
  hidden while the lag is on (they exclude each other) and on a band split, and in the Vertical
  view that slid the AC corner's knob 92 px left whenever the lag was switched. The switch keeps
  its `hidden` (regress.py reads it) and is drawn `visibility: hidden` - with `!important`, since
  the page's own `[hidden] { display: none !important }` outranks any rule without it.
- **A section split in the markup can reorder the morph.** `MORPH_IDS` is every range in the
  markup's order, and the core holds the same list (`kMorphIds`). Splitting the old Vertical
  section put the lag and its Heard after the AC corner, and `core_tests.py` caught the order
  (and the recorded morph and control runs, which are drawn from it) while every web suite was
  green - the page agrees with itself. The two new sections are written before the lanes in the
  markup and placed on Time by `data-place`, so the face is as built and the order is the old.
  Run the core's tests after moving any slider in the markup, even between hidden homes.

## The EQ's whole range, its deeper cut, and points kept in reach (22 Nov)

The owner tried the EQ and found three things: the cut stopped at -12 dB without saying so, a
point could be dragged where it could not be grabbed again, and the bands stopped short - the
high shelf would not go to the right. The gains go to -16 dB now (the boost stays +12); every
band's frequency runs 20 Hz to 20 kHz on the voice filter's cutoff law, a thousand places; and
the editor's plot is the gains' range exactly, with every point held inside it and a margin of
its whole reach round it.

**A stored number whose meaning changes gets a version, not a second reading.** Each band's
place had been a hundred over a span of its own (40 to 640 Hz, 125 Hz to 8 kHz, 1 to 16 kHz),
so a 50 was 160 Hz, 1 kHz or 4 kHz; on the new law it is 28 Hz. Setup version 14's pass
(`migrateSetup`, `eqPlaceOfOldSpan` in `scope/setup.h`) turns each old place into the hertz it
meant and that into the new place, unrounded, so an old code plays the same frequency to a part
in 10^15; and because the new defaults (301, 567, 767) miss the old middles by up to eight cents,
an old code with any EQ field has its missing bands' old middles written in. The gains' wider
range needed nothing of the kind: widening a clamp's floor moves no stored value. `eqtest.py`
sends every old place through the page's decode and restore to the engine, its null the same
places read without the pass (each misses by half or more); `core_tests.py` does 630 through
the core's codec.

**A point drawn past the plot's edge is a point lost.** The plot was +-12 dB and a point was
drawn up to 2 dB past it, which at 1400x900 put its centre 25 px under the foot, past the svg
and over the knobs, which took the press. A point is drawn on the total curve, and two bands
together can take the curve far past either end of one band's range, so the clamp is on the
drawing, at the plot's edge, and the plot keeps `EQ_HIT` (the point's reach, 16 px) on every
side a point can go. `eqeditortest.py` presses each point at its centre and round its rim with
`elementFromPoint` - what a hand would hit - at eight edge cases and six windows; the null is
the same point moved to where the old plot drew it, which nine of nine probes miss.

**A shelf at the top of the range does almost nothing, and that is the range's honest end.**
The core holds a band at 0.45 of the rate (19.8 kHz at 44.1 kHz), and a high shelf at 20 kHz
cuts only what is above it: on a 220 Hz tone, nothing measurable (`pieces/eq.py`). A low shelf
there is the whole sound - the way to turn everything down by the gain. The owner called the
high shelf "the lowpass"; a shelf flattens at its gain rather than falling away, so a real cut
would be a different filter (proposed, not built).

**The bands may cross.** Nothing pushes one band along by another: each is its own filter and
the response is their product whichever way round they stand, and a knob that moved its
neighbour would make the morph or a host's write to one band land on two.

**A number the codec stores must be computed the same to the last bit in every build.** The
first pass used `pow` and `log10`, and the site's compiled core and the native one wrote 18 of
630 migrated places a digit apart in the seventeenth figure - their maths libraries round
differently - which `core_tests.py`'s check of the compiled codec against the native caught
while every web suite was green. Then, with the logarithms as constants, GCC at
`-ffp-contract=fast` fused a multiply and an add from two statements into one rounding. The
pass now uses no library function but an explicit `std::fma`, which IEEE rounds once
everywhere; GCC and Clang at -O0 to -O3, with and without FMA, and the WebAssembly build agree
to the character. A value used only at run time (the hertz `eqHz` makes) can differ in its last
bit between builds; a value written into a code cannot.

## The EQ's five points: a low and a high cut beside the three bands (23 Nov)

The owner chose five points with fixed roles over a shelf that could become a cut: Low cut ·
Low shelf · Mid · High shelf · High cut. The cuts are Web Audio's highpass and lowpass, 12 dB an
octave, each with a place on the same 20 Hz to 20 kHz law and a plain Q (0.5 to 4, Butterworth's
0.71 to start); the node takes that Q in decibels, 20 log10 of it, which `pieces/eq.py` holds to
the node with its null the plain Q handed over as decibels. Additive fields (`eqCutLowFreq`,
`eqCutLowQ`, `eqCutHighFreq`, `eqCutHighQ` and their upper-hand twins), no version.

**A band that is at rest must be out, not nearly nothing.** A highpass at 20 Hz is not the
identity - it moves the phase of everything under a few hundred hertz - so "within a hair" would
have changed every setup with its EQ on. A cut at its end of the range is left out of the chain,
as a gain of nought is, by the hertz the knob's end makes (20 and 20000 exactly on the law), and
the pieces hold the cuts at their ends to the three bands to the bit, with a cut half a hertz in
as the null. The functions tool reads a cut only where a run names it: read as nought, as every
other field there is, a high cut would have sat at 10 Hz and silenced every run recorded before.

**A point at rest must not sit where a point at work can.** A cut that is out was first drawn on
the curve at its end, which put it over the mid's point taken to 20 kHz: the reach check found the
mid there missed by nine probes of nine. An out cut rests on the 0 dB line, dashed, where it is
not in the sum anyway.

**A drawing cached by a key goes stale when the key misses a field.** The editor redraws only when
`ECHO_EQ_KEYS` changes; the cuts' four were not in it, so a cut pulled in by code left its point
where it was, and the reach check caught a point at +12 dB drawn on the 0 dB line.

**Eleven knobs in the editor's row** left the old note beside them one word wide, which took the
plot's whole height at 960x600; the note went (its words are the heading's, each point's and the
cheat sheet's) and the row's gaps give, measured at all six windows with the old gaps as the null.
Screenshots of both cuts pulled in are in `web/docs/eq-five-points/`.

## The plugin's face: what the host owns, and Browse on the compact header (22 Nov)

The owner, in Logic: Settings showed the audio device, the MIDI ports and their note, none of
which mean anything inside a host, and the compact face (which the plugin opens on, at
1200x680) had no Browse, so the preset browser could not be found. In the plugin the
host-owned rows and sections are marked `data-host-owns` and hidden (`HOST_OWNS`); Browse is
on the header at every size, on the site too, since the compact header has 190 px to spare
at 960x600 with two hands. `windowtest.py` and the plugin's shell test hold both.

- **`hidden` does not keep a Settings section away.** Laying the face out (`setView`) sets
  `hidden = false` on every section it deals, so the Audio section, hidden at boot in the
  plugin, came back the moment the face was laid out, while the rows inside the MIDI section,
  which `setView` does not touch, stayed hidden. A section that must stay away in one context
  needs a rule: here `html[data-plugin] [data-host-owns] { display: none !important }`, the
  attribute set by the plugin's boot. The rows keep `hidden` as well, since the shell test
  reads `el.keysOpenRow.hidden`. The null in `windowtest.py` takes the mark off the page and
  must see the Audio section again.
- **The page knows it is in the plugin by `window.__JUCE__`** (`IN_PLUGIN`), so a site suite
  can be the plugin's face for a check of the face alone by defining `window.__JUCE__ = {}`
  before the page's script: with no `backend` the page still plays through its own worklet
  (`scopeHost` falls back), and everything that asks `IN_PLUGIN` answers as in the plugin.

## The first release for testers: Paint held back, headroom, and WebKit (22 Nov)

Three jobs before the owner sends the stable site to testers.

**Paint held back from the stable site.** The owner: "I'm going to remove the paint option from
the first deliverable until it is more complete." One switch decides it, `RELEASE` at the top of
the page's script, by the storage shim's own test: served over http or https at a path not
under `/testing/` is the stable site; a file from the disk (every other suite), the testing site
and the plugin (`window.__JUCE__`) are not. `?site=stable` and `?site=testing` override it from
anywhere. Held, `html[data-held-paint]` hides every `[data-paint-only]` (the display switch's
Paint button and the cheat sheet's two Paint entries), the info line takes the words doc's
`stable:` rows for the three controls whose line names Paint (the mod wheel, pressure and
Persistence), the search skips what is held, and a code naming `screenDraws: paint` is drawn and
read on the trace. `releasetest.py` holds it, each part with its null.

- **What is shown and what is kept are two fields.** `state.draws` is what the screen shows, as
  every reader of it already meant; `state.drawsKept` is the setup's word, which `snapshot()`
  saves, so a paint code loaded on the stable site and saved again still paints on testing. The
  instrument must hear what is shown, since Scan reads the painting in Paint: the two places a
  whole setup reaches it (the worklet's first code and `hostSendSetup`) go through
  `heardSetup()`, which puts `state.draws` back over the kept word. A third place sending
  `encodeSetup(snapshot())` to the instrument would paint underneath a trace, silently - the
  check reads the instrument's own `scopeState` for that reason, not the page's.
- **The plugin later.** It keeps Paint for now. To hold it back there, the plugin's boot (where
  it already passes `pictureUrl` and the rest) would pass its own word and `RELEASE` read it,
  rather than a third guess from the address; the core needs nothing, being told trace.

**Headroom.** A plain sine chord came out at the clamp: the owner's bounce of the base, six
notes, peaked at -0.1 dB and distorted a Mac mini's own speaker. Measured offline (render_cpp,
velocity 127, six, eight and sixteen keys), every bank sound but *Tines at the radius* sat at
-0.35 dBFS sample peak and up to -0.06 dBFS true peak (*Crossed hands*, sixteen keys): the
limiter's make-up gain (1.7 dB, Chromium's at -3 dB and 20:1) lifts what it holds back to its
ceiling, so a big chord on anything meets it. The instrument now puts the limiter's output
3.5 dB down (`Instrument::kHeadroom`), and the loudest is -3.55 dBTP.

- **Why after the limiter, and not its threshold or the voices.** A gain after it changes the
  level and nothing else: which notes are limited and by how much, the meter that reads it, the
  picture and so Scan are as they were, and the limiter stays Chromium's to the bit. A lower
  threshold would have pressed single notes of the base it leaves alone; the voices' gain would
  have moved the picture, which is drawn before the Output, and so the sound through Scan. The
  cost is that what was never limited is 3.5 dB quieter too (*Tines at the radius*, -12.3 to
  -15.8 dBTP). It is part of the limiter's stage, so a harness that turns the limiter off
  (`limiter`, "0") hears the pair exactly as before.
- **"Only the level" is a check, not a claim.** `core/tests/pieces/headroom.py` builds the core
  a second time with the trim at one and renders a Breathing preset and the base through both:
  the heard pair is the other's times the trim to 5e-8, the picture's lanes the same to the bit.
- **A true peak is read between the samples.** The piece reads it four times oversampled by the
  spectrum zero-padded, and its own null is a quarter-rate sine 45 degrees off its peaks, whose
  samples read 3 dB short of it. Four times still misses up to 0.17 dB on a tone at a quarter of
  the rate whose peak falls between the new points, which is every meter's error and why the line
  is held with half a decibel to spare.

**WebKit and Firefox.** Playwright's WebKit and Firefox could not be fetched: the pre-installed
Playwright (1.64.1) asks `cdn.playwright.dev` and `playwright.download.prss.microsoft.com`, and
the environment's network refuses both (`403 request blocked: no rule or allowlist entry allows
host`). No Firefox is installed either, so the page is untested in Gecko. WebKitGTK 2.52 is
installed for the plugin's web view, with GObject bindings for the system's python3.12, and it
is Safari's engine - WebKit, JavaScriptCore, its Web Audio and AudioWorklet - without Safari's
shell or the Mac's audio. `webkittest.py` drives it under `xvfb-run` (through
`webkit_page.py`) with autoplay refused as Safari refuses it, and a real click sent through GTK.
At 1400x900 and 1100x680 on the root, and 1400x900 on testing with Paint pressed: no error,
rejection or console warning; the sound starts on the click, in the AudioWorklet with the
compiled core (not the stand-in); a dyad reaches the lanes and the trace; no tab scrolls, nor
the page; Scope & measure, the browser and Settings open, neither panel scrolling; Paint paints.
Nothing had to be fixed. Its first null was red where it should not have been: a 3000 px block
put in the Bench to prove the fit check can see an overflow read nought, because the Bench is a
flex box and squeezed the block to 351 px - the null's block now refuses to shrink.

One difference the numbers do not see, from screenshots set side by side (`WEBKIT_SHOTS=dir`
keeps them): WebKitGTK draws a `<select>` with its GTK theme's own padding inside the box, so
the fixed-height ones - the figures' *Shape…* (22 px) - have their text clipped at the bottom,
and the Keyboard's Outline menu shows *bass + meloc*. Safari on a Mac draws a styled select with
its own metrics, not GTK's, so this does not say Safari clips them; it is item 9 of the list
below, for the owner's eye, rather than a change made blind - `appearance: none` on every menu
would change each one's box in Chromium too, which `patchtest.py` holds to half a pixel.

What it cannot see, and the owner's checklist for real Safari on the Mac, both sites:

1. Open the root. Nothing sounds until the first click; then press **M** and play A, S, D: the
   figure draws and you hear it. Safari's address bar shows no "autoplay blocked" mark after.
2. Develop > Show JavaScript Console (Settings > Advanced > *Show features for web developers*
   first): no red line from opening, through playing, to the end of this list.
3. Play a six-note chord with the on-screen keys at full Output: no crackle on the built-in
   speakers (the headroom above).
4. Play, Ink, Space & Memory: none scrolls. Scope & measure, Browse (load two presets and hear
   them change) and Settings each open and close. Enlarge, then Esc.
5. The display switch at the root has Y–T, X–Y and Spect and no Paint; under `/testing/` it has
   Paint, and pressing it paints.
6. Settings > This window > Size at 90 and 125 per cent, then a window about 1100 by 680: the
   face still fits (CSS `zoom`, which Safari has long had).
7. With a MIDI keyboard: Safari has no Web MIDI, so Settings' MIDI says there is none and the
   on-screen keys and the computer keyboard are the way to play. That is expected, not a fault.
8. Leave a chord held for a minute and switch to another tab and back: the sound and the trace
   carry on or resume (Safari suspends audio in hidden tabs more readily than Chromium).
9. On Play, the Amp figure's *Shape…* menu and the Keyboard's Outline menu (*bass + melody*):
   is the text whole, not clipped at the bottom or cut short at the arrow?

## Zoom only the look and on the toolbar, and a readout that never moves the screen (22 Nov)

Two more for the first release, from the owner.

**Zoom.** "I don't think zoom should affect the sound anymore. It feels wrong. And it should be
a setting that is always readily available." The beam laid the grid Scan reads magnified by the
zoom (`scope/beam.h`), so the zoom changed the sound - 0.646 of the spectrum's distance at its
worst in the reach audit. Now the beam lays the whole record and the figure at its own size at
any zoom, and the face magnifies its own drawing as before; `Screen::zoom` stays, as the look's
value the view's readings carry. `core/tests/pieces/zoom.py` holds the sound and the grid the same
to the bit at 4x, 16x and 64x in X–Y and Y–T, and under an LFO on the zoom, each against a copy
of the core with the old beam.

- **What is stored.** The zoom stays a setup field, as the display is: a look a code can carry,
  with no migration, since none of the bank's presets has a zoom or a routing on it. Of the old
  library's 267 setups (`core/tests/scenarios/library-p8f.json`, a test corpus, not shipped) one
  has a zoom, *Edge, magnified* at 16 (a display preset, magnified on purpose), and one routes an
  LFO to it, *Bass zooms in*; both now sound as they would at 1x, and look as they did.
- **On the toolbar, a knob alone.** Moved, never copied, from Scope & measure's Time to after
  *Clear*, so it goes into Enlarge with the screen. With its name and reading it took a row the
  toolbar has not got - at 1400x900 on testing there were 5 px to spare, at 960x600 4 - and moved
  the screen down by it; alone, with the toolbar's gap 12 px where it was 18 and the display
  switch's buttons 8 px each side where they were 11, every window keeps its rows. Its name and
  value are the info line's and the readout's ("2.0x zoom"). It is a knob by `knobInput`'s list
  (`.screen-zoom`), searched under *Screen*, and `showControl` finds it without a panel.
  `zoomtest.py` holds it at every window, its null the knob with its name and reading shown.
- **Two traps.** A knob alone among menu rows gets a 6 px top margin from the rule for that case,
  which made the toolbar's second row 2 px taller and moved the screen; the zoom's rule is by id
  to out-rank it. And the Bench's flex box squeezes a plain tall block to fit, so a fit check's
  null that appends one reads nought (webkittest's first try): a null's block must refuse to shrink.
- **The photocell on a magnified screen.** The grid it reads is unmagnified now, so its reticle
  is put where its cell is drawn - in X–Y scaled about the middle, in Y–T through the slice the
  screen shows (`gridToScreen`, `ytSlice`) - and a drag comes back the same way; a cell
  magnified off the screen hides the reticle until it is on it again.
- **The goldens.** The beam's recordings with a zoom moved, and so did two of restore's: those
  scenarios walk the page's sliders at random in the markup's order, and the zoom's slider moved,
  so the walks touched other view sliders; between the old and new recordings only the five view
  fields differ (level, position, timebase, holdoff, zoom), the instrument's state is the same.
  The beam's own null "against a zoom one step less" became a timebase one step shorter, beside
  a check that the Y–T run with every zoom put back to one lays the same grids.

**The line under the screen.** "In fullscreen mode and not Picture only, the information beneath
it ... sometimes causes the view to shift, because it gets too long and pushes everything up." The
readout was a wrapping flex row; a long detail (a chord's outline in both hands, the loop's
verdict) took a second line out of the enlarged screen's height. It is a grid of one-line boxes
now - the verdict, the detail, *Looking for* - each cut with an ellipsis and whole in its title; on
the face's narrow column the detail has a line of its own under the verdict. `readouttest.py`
holds the screen's box the same to the pixel with the line short, the longest the page makes and
a longer one, in Enlarge and on the face at every window; under the old row it moves at all six.

## The EQ's band strip: each band its own, and points under the hand (23 Nov)

The owner, after using the five-point EQ: a cut dragged to the right "eventually forces you to
follow the line and no longer follows the mouse", and "it is hard to tell which dot is which
filter, and what the filter curve actually is for that specific filter". The mockup
(`web/docs/mockups/eq-bands/`, with its own checks) was approved as it stood, and built:

- **A strip of the five bands** across the editor's top, in the range's order, each cell its
  band's ink, shape, name, lamp and values on one line (`buildEqStrip`, `paintEqStrip`). The lamp
  is the band's switch; pressing the cell chooses the band. Only the chosen band's knobs are in the
  foot (`eqShowKnobs`); the others wait in `#eqStore`, so every id still resolves for the plugin's
  panel, the morph and the host. The foot has room again for the line on what the point does.
- **Each band its own ink**, the lane inks (`EQ_INK`; DESIGN.md section 10), the same for its cell,
  point, own curve and knobs' rings, the sum still charcoal; the chosen band's curve stroked at 2
  and its area to nought washed in its ink. An off band draws no curve and its point is a dashed
  grey ring. No new token, so `designtest.py` had nothing to add.
- **Points on their own values** (`eqPointDb`): the mid at its gain, a shelf at half its gain (where
  the node's shelf is at its corner), a cut at 20 log10 Q - so each point is on its own coloured
  curve - and the pointer is the values straight (`eqFromPointer`), less where the hand took hold,
  held inside the plot. Until now the drag moved the values by how far the hand had gone and drew
  the point on the sum, so a cut taken right rode the high shelf's step away from the pointer. The
  rack line's small curve keeps its dots on the sum (`eqSumPointDb`): it is a reading, never dragged.
- **Each band's switch, stored** (`eqCutLowOn`, `eqLowOn`, `eqMidOn`, `eqHighOn`, `eqCutHighOn`, and
  `b` twins under the EQ's link). A band off is told to the chain as what it already leaves out - a
  gain of nought, a cut at its end - by the page's `eqFields` and the core's `eqSend` alike, so the
  plane's own skip is the switch and an off band is out to the bit, with no change to `plane.h`. A
  band moved by a hand while off switches on (`eqHand`), as the EQ does.
- **The cuts start off at 30 Hz and 18 kHz** (places 59 and 985), where switching one on acts at
  once; until now they started at their ends, out, where switching on would have done nothing.
  That changed a default, so it is setup version 15: the core's `migrateSetup` switches on a cut an
  old code had in, keeping its place, and takes one at its end, past it or unreadable to the new
  start, off. "In" is read by the chain's own test on the hertz, so a place a hair inside an end
  whose hertz rounds to it is out there as it was. `core_tests.py` feeds every kind of old cut
  through the pass and then holds what both layers' generators are told, before and after, to the
  bit; its null restores the same codes without the pass and loses every cut that was in.

Three traps on the way:

- **The repaint key did not know the switches.** `paintEqPlot` skips a paint whose key has not
  changed, and the key is `ECHO_EQ_KEYS`; a lamp pressed changed nothing in it, so the curve of a
  band switched off stayed drawn. The keys include the switches now.
- **Moving the chosen point to draw it on top re-ordered Tab.** Re-appending it made it the last
  point in the markup, so Shift+Tab from the mid went to the high cut, which then moved, and Tab
  left the plot. The points stay in the range's order; a `<use>` of the chosen one is drawn over
  them, taking no pointer and no focus.
- **A narrow mid's peak missed its own path by 3 px.** The bands' own paths were sampled on the 360
  log-spaced frequencies only; a 0.2-octave mid at 8 kHz peaks between two of them. They are
  sampled at the bands' own frequencies too, as the sum always was.

## The Picture's Advanced from its link, and Zoom a slider where there is room (23 Nov)

Two of the owner's, from testing the release (`web/docs/release-polish/`):

- **The Advanced panel rises from its link.** From F2 it was placed at the window's right, over the
  tabs, whatever opened it: "the advanced picture screen always appears in the bottom right-hand
  corner; that feels wrong". `placePicture` puts its left edge on the link's (a hand's pill before
  the link moves the link, and the panel with it) and its bottom 8 px above the Picture bar, so it
  never covers the link that closes it; the window's edge pushes it left only where it must. It now
  covers the screen while it is open, which F2's brief had avoided; the owner asked for this place.
  Standing on the bar cost 13 px at 960x600, where the panel was 525 tall and only 520 stand above
  the bar, so the Beam's four switches went two by two (ids and contents kept). The placement was
  also in mixed pixels until now - the window's and the bar's, which the Size zoom scales, beside the
  panel's own, which it does not - so at Auto's 90 per cent it was not where it was meant to be; the
  zoom is divided out, as `placeMeasure` does. `fittest.py` holds it at the six windows, its null the old placement.
- **A pressed link is a pixel taller.** `.link-btn[aria-expanded="true"]` draws a 2 px rule, so
  Advanced grew a pixel as its panel opened, and the new check that nothing on the face moves
  caught it. A pixel less padding fixed 100 per cent and not 90, where a border and padding round
  apart; the second pixel is a shadow now, outside the box. Other links that sit in a row fixed it
  with a height (`.fig-tools .link-btn`); this one sits alone, and a height is wrong at 90.
- **Zoom is a slider with its name and reading, placed by room** (`placeZoom`). On the toolbar after
  Clear if the toolbar does not grow a row for it; else laid over the slack under the screen
  (absolute, so it takes no height); else on the toolbar anyway, the screen giving up a row. The
  side column is the screen's width or the window's height less the toolbar, whichever is less, so
  where the toolbar is short of room the square is short of height and leaves slack: 1660x1050 and
  Enlarge at every size take the toolbar, the other five fittest windows the slack. The third case
  is the readouts switched on at 1400x900, which make the screen a square of what is left; they move
  the screen themselves. Shortening labels was rejected (Scope & measure's name is the owner's, and
  60 px saved was not the 112 needed at 1400x900), and a second toolbar row would have moved the
  screen. `zoomtest.py` holds the toolbar's box and the screen's at testing a79bc17's pixels, with the
  null of the slider forced onto the toolbar at 1400x900. Because it can be in the side column
  outside the toolbar, `showControl` and the search look for it by its own box, `el.screenZoom`, not
  inside `el.screenTools`: both lost it the first time.
- **Standing on the bar put its last rows under the on-screen keys** (fixed over the window's foot,
  z-index 80), and `inktest.py`, which presses the Graticule with the keys open, timed out on a
  click the keys took. The panel is over them now (85): one opened is the nearer thing.

## Each hand's ink a row of swatches (23 Nov)

The owner's: "why don't we just have two different colour choice arrays, one for each hand? Right
now the second hand's one is a dropdown menu instead." The Beam's second ink is a row of seven
swatches under the first hand's six, the same discs, with *Its lane's* first as the menu had it:
half a disc in the lane's ink, ringed in it, so it reads as an ink by reference rather than a
seventh colour; `paintInks` keeps it in whatever ink that lane is now and says which in its title.
The rows are named for the hands as the face names them (*Lower hand* and *Upper hand* on a split,
*Layer A* and *Layer B* layered, *Ink* and *Second hand* with one), in labels of a fixed width so a
name changing moves nothing; and the second row is dimmed, not hidden, while one figure is drawn,
since its choice is still kept and a hidden row would move the note under it. Dimmed, it is
still choosable (the owner's call: it changes nothing heard, and the choice is there when two hands
play), and each swatch's title, its aria-label and its info line say why it is dimmed, so the
dimming is not read as switched off.

- **`#bInk` stays, as a select out of sight** (`#bInkMenuRow hidden`), where it was in the markup,
  and the swatches drive it by its change event, as the keyboard band drives `midiLayers`. So the
  plugin's panel (`panel_controls.h` lists `bInk` as a menu), undo, the setup and every reader hear
  what they always did, and the core's control order did not move: no recording or `_face_*` shim
  was needed. The first hand's swatches still write `beamInk` directly, as before.
- **Selectors that named one swatch now name two.** `.ink-swatch[data-ink="ch5"]` was the first
  hand's Plum and is now either; Playwright's strict locator throws on it and `querySelector` takes
  the first silently. `inktest.py` scopes each to `#beamInk` or `#bInkSwatches`. The "exactly one
  swatch is marked" check counted two the first time, the second row's *Its lane's* being marked.
- **The info line keys its words by id**, so the second row's swatches have ids of their own
  (`bInkLane`, `bInkAccent`, `bInkCh1`..`bInkCh5`) and lines in `what-each-control-says.md`;
  `wordstest.py` finds any control without one.
- `inktest.py` presses all seven with the mouse and requires the state, the kept menu and the code
  to follow, a change event per press, the first hand's ink untouched, the figure's second hand
  drawn in it and *Its lane's* bringing the lane's ink back (counted on the screen), the keys, undo,
  the names and the dimming, and nothing in the panel or on the face moving, with a gap a pixel
  wider as that check's null. `fittest.py` requires both rows inside the panel on one line at the
  six windows, with the second squeezed until it wraps as the null. The swatch row is shorter than
  the menu row it replaced (22 px against 28 to 31), so the panel did not grow.

## The filter's sweep as played, Retrigger, and a hand muted (23 Nov)

The owner reported that the voice filter "doesn't ever open up": a saw at 2 kHz, +3.3 octaves, Attack
0, Decay 300 ms, Sustain 0. It did open, on the core offline and on the page played by hand: about
20 dB more above 5 kHz in the first 20 ms than half a second later. Three things hid it:

- **The sweep is the Amount times the velocity** (Mseg's level times vel/127, the filter's
  envelope as the amplifier's), and nothing on the face said so: the shaded band, "sweeps +3.3 oct"
  and the 100% peak were all at full velocity. At velocity 40 the cutoff got to 4 kHz, not 20.
  The filter's envelope has a **Velocity** knob now (`vcfVel`, `bVcfVel`, 0 to 100, default 100):
  how much of the sweep follows the key. At 100 it is the old product exactly - Mseg keeps
  `scale_ = velocity_` there, because `1 - (1 - v)` is not always `v` to the last bit and the
  recordings are - and at nought every note sweeps the whole Amount. The amplifier's envelope and
  the Envelope card keep `velAmount` 1. The face draws the sweep **at the last note's velocity**:
  the instrument serves each hand's (`Generator::struck`, `Instrument::envelopeStruck`, last in
  `brain_readings` and in the plugin's `lfos.bin`), and the band, the words ("+1.7 oct at velocity
  64", "at full velocity" before any note, no velocity named at nought) and the envelope's levels,
  in hertz now, follow it.
- **A 300 ms decay has done half its octaves in 90.** The decay's default bend falls fastest first,
  so the bright part is short however long Decay reads. The envelope marks where half the sweep is
  gone (`msegHalfway`, by the drawing's own `msegTravel`), held to the core's envelope sample by
  sample in `vcftest.py`. At 2 kHz the sweep only adds the quiet partials above the strong ones
  the filter already passes (about +6 dB above 2 kHz at the strike, against +15 at 1 kHz and +24 at
  500 Hz), which the owner found by ear.
- **In Dyad and Mono a note over a held one does not strike the envelopes again** (the legato
  rule), so only the first note of a phrase opened the filter. **Retrigger each note**
  (`midiRetrig`, in the band's left column where Poly's second row is, so the band keeps its
  height) strikes both the amp's and the filter's envelopes again, each from where it is
  (`Mseg::restrike`), as a mono synth's retrigger does. Both, not the filter's alone: a filter
  that opens on a note the amplifier glides through sounds like a wah pedal, not a new note.

**A hand muted** (`muteHandA`, `muteHandB`, a speaker after each hand's name in the header's
Editing; Alt for a hand alone). The instrument takes the hand's sound out before its plane
(`Generator::setMuted`, on the Output's 20 ms glide, untouched to the bit while unmuted), so a
muted hand is neither heard nor drawn and Scan reads nothing of it: the picture is the sound, and a
figure you cannot hear would move the other hand for no reason you could hear. Sent as
`handMute` (the lower hand's bit, the upper's), which `Instrument::control` answers before the
hands it keeps, so no state, project or undo has it; the face unmutes on a preset, a code and one
hand, and not on undo, which puts back the sound and not what you were listening to.

And a truth the review of B's fields found: **the upper hand's own "how the picture responds"
acts only while each hand draws its own figure** (X-Y with two hands; in Y-T both hands are moved
by the one shared picture at the lower hand's response). Its five lines say so while the upper
hand's own is being edited (`handOwnCaveat`). Every other upper-hand control was replayed through
the core as the face sends it and moved the upper hand alone, the lower bit-identical.

Two traps on the way:

- **`brain_readings` is read through a view of a fixed length.** The two new values were written
  past the end of `r` and read as `undefined`, so the face drew full velocity after every note. The
  view's length (`52 + SERVED_LENGTH + 5 + lfoLevels_`) had to grow with what was appended; the
  plugin's `lfos.bin` and `ShellTest`'s `kLfosBin` likewise.
- **`Keyboard::Settings` is built positionally.** A field added in the middle of the struct took
  the next initialiser's value; the new one goes at the end.

## Unison under Scan: the read made cheaper, and the governor told (24 Nov)

The owner's report: with unison at seven (and worse at every step up from off) the sound "almost
cuts out". There were two causes, and only one is fixed here.

**The cost.** The governor's model (`Generator::voiceCost`) had no term for Scan, which reads
two tables a sample in every copy. So unison 7 under Scan, with three notes a hand, was costed at
345 of 350 units. In the page's module that took 1.86 ms of a 2.67 ms block on average, with a
tenth of the blocks late. Two changes:

- The read is cheaper, to the bit (a hash of every sample is unchanged at unison 1, 3 and 7).
  `cycleRead` is now `cycleLevel` plus `cycleReadAt`. `scanMix` takes the place in the cycle
  once for both tables. The index wraps by a compare instead of `%` (two 64-bit divisions a read).
  Each copy keeps the level it chose last (`ScanLevelMemo` in `Osc`), keyed on its step and the
  table's shape. The same case is now 1.15 to 1.33 ms.
- The model has the term: `kScanCopyCost`, 3.5 a copy while the hand has a table and a depth.
  It was fitted by two new cases in `core/tests/pieces/budget.py`, "saw scan" and "sine x7 scan",
  which `budget_cpp`'s new `scan DEPTH` line makes by laying two tables in turn every sixtieth.
  That is the check that would have caught it. Without the term it reads 1.84 and 2.11 of the
  median against the 1.6 limit; with it, 1.05 and 0.85. What it costs: the owner's chord keeps
  two or three copies a hand where seven were asked.

Unison alone was never dear: with Scan off, unison 7 costs about what unison 1 does. The late
blocks that remain are Scan's frame work (the blur and the tables, once a picture frame). They
were there at unison 1 too, and are gone with Scan off.

**The level, not changed here.** Unison's copies are evenly spaced in cents and all start in
phase, so their sum realigns once every 1/Δf and cancels in between. One sine at C3, unison 7,
spread 50, peaks every 0.79 s and spends most of each period 20 to 27 dB down. More copies make
the peak narrower. On top of that the copies are averaged by n, not √n. This is the unison's
design, inherited from the page's JavaScript, and changing it changes every recording with a
unison, so it is the owner's call: phases spread at the start, uneven spacing, or √n.

**The owner's three, the same day.** After the report above the owner kept the budget at 350
with the Scan term, held the unison's redesign, and asked for three more:

- **The governor's word on the face.** While fewer copies play than the Unison menu asks, a box
  laid exactly over the menu's name says *3 of 7*, or *2 · 3 of 7* with two hands (lower first).
  Its title and the info line say it in full: *Lower 7 asked, 2 playing; Upper 7 asked, 3
  playing*. With nothing cut the name shows (`unisonCut`, `paintUnisonCut`, with the tab lines
  four times a second). The box is out of the flow and measured onto the name at every paint, so
  nothing in Ink's row moves (`unisoncuttest.py`, half a pixel, at 1400x900 and 960x600).
  It needed the name's line because the row ends 6 px under the menu. The site's readings
  always carried the budget; the plugin's `lfos.bin` now does too, last
  (`Instrument::budgetServed`), and the shell test holds a heavy chord's count there.
  Two traps:
  - The governor keeps its cap until a chord moves, so after a chord was let go the budget
    still said 2 and 3 playing over silence. The budget now reports a hand with no voices as
    playing what it asks. The cap itself is unchanged, so the sound is too.
  - The plugin's reader cut `lfos.bin` to `10 + SERVED_LENGTH + 5 + LFO_LEVELS` doubles, two
    short of the hands' velocities appended on 23 Nov. So the plugin's filter sweep has never
    had them. It reads to the end now.
- **Scan's frame work made cheaper, not spread.** Spreading it across a frame's blocks would
  have moved a table by a tick now and then, which changes the sound. Making it cheaper does not:
  - `ScanReader::read` blurs only the cells `scanRead`'s bilinear reads touch and the row sums
    those need (`scanBlurRead`, each cell `scanBlur`'s sum in `scanBlur`'s order).
  - `scanTables` writes every level in one pass, each a prefix of the richest's sum.
  - Natively the frame's Scan went from 330M to 113M instructions a second.
    `core/tests/pieces/scanread.py` holds both to the bit against the old ways, which
    `scanread_cpp` keeps word for word, and holds the cost to under half. Its nulls are a blur
    a millionth wider and the harmonics summed from the top.
  - `scanBlur` itself is kept: it is the page's and its recordings name it.
- **A diagnostic report.** *Copy diagnostic report* in Settings' This window copies the
  browser, the rate and latencies, the worklet's block times since it was made (mean, 99th
  percentile from a histogram in 0.05 ms bins, worst, late), the budget and the setup code. It
  is copied to the clipboard and sent nowhere (`diagtest.py`). The worklet times every block
  and posts a summary once a second, not per chunk. `diag.html`'s anchor, the first two lines
  of `process`, is kept exactly. Chromium's audio worklet has no `performance.now`, so there
  the times are whole milliseconds; the report says so, and its mean still holds over
  thousands of blocks.


## Clicks at a change of note, through a fold (24 Nov)

The owner, on Harmonic tone: "there is still a 'click' or 'scratch' when switching notes - not
every time, but prevalent when playing notes quickly and switching frequently". Harmonic tone
loads over the defaults, so it plays the harmonic shape in Dyad, and its Picture pushes the
voice's Fold to about 0.43. That is `sin()` with a gain of about eight near nought. The fold was
never what clicked. It made audible five things that stepped either the shaper's input or the
wave's slope at a change of note, and each of them had always been there.
`core/tests/pieces/clicks.py` counts them on fast passages through Harmonic tone and the whole
bank, and holds each fix with a copy of the core that has only that fix taken out.

- **The dyad's heard upper slots stopped dead and started stale.** The two heard copies of the
  upper note (`heardDyad_[1..2]`, 16 Nov) ran their shaper, crush and filter only while there
  was an upper note. When it went, the oversampler's last 30-odd samples were cut off. Those
  samples are the tail of a straight-line fade, and the fold multiplies it by eight. When the
  next upper note came, it resumed from the previous one's history. A slot now runs on, with
  nothing going in, for `kHeardTail` samples after its note goes, and starts from nought when
  it comes back.
- **A Poly voice born in step starts at a sample that is not nought.** It joins held notes in
  step with them (P6), so its fresh shaper saw a step from silence. The shaper is about 16
  samples late, so its ringing landed after the envelope had opened. The shaper is now run
  first over 64 samples of the voice's own past: the plain shape at the phases before, moved
  to meet the first sample, so the join has no step.
- **Past eight tails, the oldest were erased mid-release.** On fast chords that is a cut-off,
  which clicks on any sound, the plain sine included. Such tails now fade over the governor's
  10 ms cut. Only past twice that number, keys struck faster than a fade can finish, is one
  still erased. `kVoicesKept` grew by eight so that this never allocates.
- **A new note in Dyad or Mono stepped its pitch in one sample at full level.** The phase ran
  on, so the wave never stepped, but its slope did, by the ratio of the two pitches. With no
  Glide, a new note at the same interval now slides over `kNoteSlewMs`, 2 ms in a straight
  line. It does not slide from silence, and it lands at once if the interval changes mid-slide,
  because the dyad's crossfades find a note by its pitch jumping in the same sample as the
  interval. Nor under the key's quantiser, which owns the way between notes as Glide does: the
  first full web run found it, in `keytest.py`'s glide arriving 18 ms late. The slide crossed
  the semitones between the notes, and the quantiser, held to forty steps a second, played each
  one it met. **This changes the sound**: Dyad and Mono no longer jump in a single sample, though
  2 ms is under any glide anyone would hear as one. The first try was a one-pole with a
  1e-9 end. That ran for about 40 ms and slid the first note up from the idle 220 Hz, so a
  second key 5 to 20 ms after the first changed the interval mid-slide. The dyad then
  misread the half-slid pitch and stepped the plain sine by 0.26. A straight line ends when
  it says it does.
- **A change of the dyad landing inside the last one's crossfade.** A key let go 25 ms after
  the one over it went down (legato 1.3 at 180 bpm) hit three problems:
  - The handover set `dyadX_ = 1`, which cut off the right's unfinished crossfade at a
    quarter of its level.
  - An interval change started the old upper note's fade from full, where a handover had it
    at 0.83.
  - A handover on a handover reset `handX_`, which dropped the note the first one was taking
    out.

  Now a crossfade under way is let finish. A note whose crossfade is interrupted goes on as a
  *ghost* (up to four, `ghosts_`), fading from the gain it had. The note that was arriving
  leaves from the gain it had reached (`handScale_`, `oldScale_`, `oldGain_`). Where a
  handover moves the gain of the same note in the heard upper slots, the difference is a
  ghost of that note with a gain that may be negative, so the sum starts where it was. Across
  216 passages of Harmonic tone in Dyad and Mono, the count went from 1,607 to 25.

How a click was measured: a millisecond whose energy above 15 kHz is eight times the median of
the 80 ms around it, and over 5e-4 RMS (about -66 dBFS). The old build's clicks had a median of
7.4e-4, and 12,163 of its 18,642 across the bank cleared that floor. Measured that way, three
things are not clicks:
- A chord of three or more through Harmonic tone's fold aliases above 15 kHz whether or not
  anything changes. Held still for two seconds, it trips the measure a hundred times.
- Two notes two octaves apart crossfading into one fold make intermodulation for 30 ms. The
  crossfades sit before the shaper, which is the design.
- The Tine pianos' bark. The Envelope card's and the key's routes move every sounding voice's
  FM index at a chord. With those routes off, both Tine pianos are at nought.

**A known limitation: the output clamp bites on onset peaks (25 Nov, kept by the owner's
choice).** A handful of clicks, none over 1e-3, remain in Poly sounds with the Picture high and
in the two Tine pianos, about 16 ms after a note-on. They are not the Picture's frame. On
Harmonic tone in Poly (240 bpm, legato 1.0) they fall at 111, 45 and 39 samples into the
128-sample block and line up with no frame. The fold the Picture pushes glides smoothly through
them, and a fixed fold from 12 to 25 with the Picture at nought makes none. They are not in the
signal the limiter is given (`record prelimit`) and are in what it puts out. The limiter's
compressor (Chromium's, ported to the bit: -3 dB, 20:1, a 3 ms attack behind a 6 ms lookahead)
lets a note's onset peak through. The peak comes at the end of the attack, 6 ms of the note's
start plus 8 of the attack. The make-up gain then lifts it into the clamp's knee (0.85 to a 0.99
ceiling, a soft clip with no oversampling). The three clicks are three of the clamp's four
deepest bites in the run (0.025, 0.016 and 0.014 off peaks of 0.95 to 0.97). With the clamp
bypassed there are none. The Picture is why only loud sounds show it: its fold and echo pushes
make the onsets louder and brighter. The Tine pianos' last one is the same clamp, gone with it
bypassed. It is the instrument's own limiter, so the site and the plugin behave the same.

Each fix was rejected for a reason:
- *Oversampling the clamp* (tried offline at 4x on its real input) took Harmonic tone from
  three to one and left the Tine piano's. A soft clip on a bright onset makes real harmonics
  above 15 kHz, not only aliases. It would also have changed every loud passage bit for bit,
  ended the limiter's equality with Chromium's node (the reason it was ported), and added
  latency, or a fractional delay, to the plugin.
- *Keeping onsets off the clamp* - less make-up gain, another attack, a true-peak lookahead -
  changes the level or the dynamics of everything loud. That is the headroom decided on 22 Nov,
  not a click to fix.

So the clamp stays a safety device doing its job on overs. What it costs is under 1e-3 RMS above
15 kHz, about -60 dBFS in that band. `core/tests/pieces/clicks.py` holds those sounds to it:
nothing over 1e-3, and a tenth at most of what the core without the fixes makes.

Crossed hands has one more of its own, and it is not the clamp. It is a single click of 7e-4,
1 ms after an upper-hand key, on one of twelve passages, and it is already in the signal before
the limiter. It goes at Scan nought or Picture nought. Strike nought moves it to another note,
Strike 100 takes it away, and Softness 60 makes two. It rides on Scan reading a picture that
moves, at the measure's floor, and no single mechanism was isolated. This is not solved.

Two things worth knowing before measuring clicks here:
- The loop magnifies differences. With the Picture closed, a newborn voice primed instead of
  silent differs from the old core by 1.4e-3 at its onset, and by 0.17 a second later; with the
  loop open the two are identical to the bit. So "the change is limited to the transients" is
  shown with the loop open, and on the Settled presets, which are identical outside the 60 ms
  after each key.
- A bar measured with the clicks in it moves when they go. `responsetest.py` held Crossed
  hands' fast run to option 3's harshness, 5.4 per cent of its energy above 1 kHz. A point of
  that was the click at each voice born in step: the shaper's-past fix alone takes the run
  from 5.66 to 4.65, and Picture nought stays at 2.49 either way. The bar is now 4.4, with
  Picture nought as its null.
- A click detector needs to be able to see the click. A detector relative to the steady state
  cannot see one in a sound that is already noisy above its band, which is why the fixtures
  for Harmonic tone are lines and dyads.

## The filter envelope's Amount, ten octaves either way (29 Nov)

The owner: "I can't go higher than 4, so if I want the filter fully opened when I initially press
the key, it doesn't allow for that." Four octaves from 2 kHz pass 20 kHz, which is why the first
trial at 2 kHz seemed fine. From 200 Hz a full opening takes +6.6, and from 20 Hz +10. The Amount
now runs -100 to 100 tenths of an octave. It is stored as before, so a value inside the old four
means what it did: the change is additive and needs no version bump. The Amount is no modulation
destination, on the page (`MOD_DESTS`) or in the core (`matrix.h`), so no routing depth could
quietly grow 2.5 times; only the cutoff, `gen.vcf`, takes a source. The bank's one
Amount is 20 and the old library's 15 to 30, all inside the old four.

What had to move: the input's range, `SETUP_FIELDS`' `within` and so the schema, and the
panel's table. The drawing, the shaded sweep, its words and the envelope's levels in hertz were
already clamped to the filter's own ends, 10 Hz and 0.45 of the rate, so they needed nothing.

Worth knowing before trusting a check on where "fully open" is: the core holds the swept cutoff
twice. `vcfHz` clamps it at 0.45 of the rate, and `svfG` clamps it again at 0.49. Take out
the first and the filter still plays cleanly, only 2 kHz higher at the top. A check that only
asks for "clean, no blow-up" passes on that mutant, so `pieces/vcfrange.py` reads the top off
the render. Also, a mutant that leaves a parameter unused does not compile under the pieces'
`-Werror`. The piece then dies with a traceback and prints no FAIL line, which a grep for FAIL
reads as a pass.

The knob turns on a square-root law either side of nought (`VCF_AMT_LAW`, on `knobLaw` as the
envelope times are), not straight across. Straight across, ±10 octaves would put the first octave
in 9 px of a 180 px drag and a tenth under a pixel. At ±4 it had been 22 px. Along the law the
first octave is 28 px, a tenth is 9 px, the old four octaves are the inner 63 per cent of the
travel and the last six the rest. Shift is finer still near nought: two tenths take 60 px. The
arrows step a tenth near nought as the browser's own did, and more further out. `vcftest.py`
drags it with the real mouse and presses the real keys.

## Five starter presets into the bank, and what a new preset has to pass (30 Nov)

Felt piano, Plucked wire, Round bass and Velocity brass went under Settled and Tidal glass under
Breathing (the owner's five of six from `web/docs/listening/starter-presets/`). Each measured
under its own heading by `honestytest.py`, close to the study's figures. Three things were not
obvious from the steps CLAUDE.md lists:

- `presets.h` is one of the sources the page records for its compiled core. After
  `write_presets.py`, run `core/wasm/build.py`, even though the module comes out the same to the
  byte. Otherwise the wasm suite fails on a stale record.
- The heading is not the only measure a preset answers to. `core/tests/pieces/clicks.py` plays
  every bank preset through twelve passages, chords among them, and allows nothing over 1e-3 above
  15 kHz and no more than a tenth of what the core without its note-change fixes makes.
  Velocity brass, at the study's Resonance of 18, made 15 faint bursts on chords, the loudest
  0.0011. The unfixed core made the same 15, so a tenth was impossible. Resonance from 2 to 16 left
  one to thirteen with no steady edge, and the level at 35 left three. At nought there are none,
  so it shipped at nought, the one change from the study. Run the clicks piece on a candidate
  before the owner hears it.
- The restore goldens draw from the bank: every bank setup, and random setups and operations
  picked from the corpus and the bank. A preset added or changed moves nine of their runs, so
  they are rewritten with `--write-golden --because` naming the bank as what changed.

## The Plane's Chord · Each note and its Soft, and six traps on the way (30 Nov)

The owner's two from the Plane and Space study (`web/docs/listening/plane-space/` on
`claude/plane-space-study`): a switch on the Plane's line, Chord (as it always was) or Each
note (each Poly voice's heard pair bent before the sum), and a Soft knob in its rest. The bend
is a stage of its own now, `core/include/scope/bend.h`: settings, a point function and an
oversampler, all handed in or held per instance, so the free rack can lift it as it is. The
Plane runs its own `op` through the same oversampler. `core/tests/pieces/planemodes.py` and
`web/tests/planemodetest.py` hold it. What was not obvious:

- **A level match that follows too closely is a tremolo.** Each note is louder than Chord,
  by up to 4.9 dB on a triad through Clip or Fold (nothing squashes the sum). A fixed trim
  would be that wrong on one note or through Twist, so the hand is matched as it plays: its
  unbent sum through the same bend at the base rate, both powers followed, and the root of the
  ratio applied. With one 100 ms pole the ratio carried the chord's own beating, a few hertz to
  tens of hertz, and its sidebands read as chord grit. The sine's dyad through Mirror read
  -30 dB where the bend alone reads -60. Two 250 ms poles in a row read the same as no match
  on every sound the study measured, and still within 0.7 dB of Chord. The cost is a level
  that settles on a new chord over about half a second.
- **The governor's step down has to keep the latency.** At the base rate a bend has no delay,
  so a governed 1x would arrive 31 samples early and the host's latency would be wrong.
  `BendOversampler::stepLate` bends the input from 31 samples ago instead. Going back up, the
  high-rate ring is filled again from the base-rate history (`refill`), since a stale or empty
  ring reads as a dropout for 64 samples. Stepping down saves about four fifths, measured, not
  the nine tenths a bare bend would suggest: the voice's ring reads and the fade cost the same.
- **A child of a row of knobs that is not a knob takes the whole width.**
  `.holds-knobs.holds-knobs > :not(.knob-row)` gives it `flex: 1 1 100%`. The switch went
  on a line of its own over Twist and Turn, the Plane's line grew 26 px, and the tab scrolled
  at 960x600 with the Plane open. It is overridden for the Plane's line by an id selector,
  which outranks that rule.
- **The morph never moves a menu.** Only range inputs and the drawn shapes walk; the morph's
  note says "Menus, switches and the scope's view stay as they are". So Soft walks and the
  mode stays where it is set, like Mirror and Snap. Making this one menu snap at half-way
  would have been the first menu to, and the note would have been wrong.
- **A rack section is the upper hand's own only with `bPlane` true in the code.** Restore
  reads the rack's B fields only then (G6's rule, kept). A fixture that names `bPlaneSoft`
  without `bPlane` loads linked and plays the lower hand's Soft in both. The page's snapshot
  always writes it, so only hand-made codes and tests meet this.
- **A face control allocates when the instrument applies it, by design.** It remembers the
  hand (`Instrument::change`, `remember`), four allocations a press. The plugin applies the
  face's commands on the audio thread, so `block_alloc_cpp`'s `planemode` path counts the
  blocks after each switch, not the command. That is where a switch's engine work happens:
  the plane's fade, the voices' fade, every voice's oversampler emptied in place. The `host`
  path already shows the bookkeeping allocating.

Two smaller things. `planeMode` has to be in `HOST_CONTROLS`, or the page changes and the
instrument never hears it; the suite reads the call the face makes. And `bend_cpp` holds
`bendPoint` at Soft nought to a literal copy of the old `Plane::op`, bit for bit, over 864,000
points. The renders are held to hashes made by the core at `testing` 628ff6d
(`pieces/planemodes.json`), since no golden recording has a Plane scenario.

## The tine sounds out of the bank, and a split's bass that settled by its routings (30 Nov)

The owner took Tine piano, Tines at the radius and Bass under the tine piano out of the bank ("I
never really liked it"). Bass under the felt piano took the split's place under Settled, since
the bank's shape needs a split under each heading. Two things were not obvious:

- **The old split's bass settled because of the tine's FM routings, not its Scan.** The routings
  (`env.note>gen.fm@0.4;midi.key>gen.fm@0.3`) reach both hands. Swapping only the upper hand's
  tone for the Felt piano's, routings and all removed, left the sine bass reading 0.04 late:
  Breathing. Scan alone on a plain sine moves it about as much held as struck. At 20 it breathes,
  at 15 and 17 it fails both headings, and at 10 and 12 its strike is under Settled's floor of
  0.008. So the bass keeps both routings, with the upper hand's depths at nought in
  `modB`. The piano then plays as it does alone (its probe read the same to the digit with or
  without them), and the bass strikes at 0.05 and rests at 0.006. Before measuring a split built
  from an old one, check what the old one's routings did to the other hand.
- **Tests that wanted the tine's sound now carry it as a fixture.** No bank sound routes the Key
  or the Envelope onto FM any more. `widthtest.py`, `ears.py` and `clicks.py` were written
  against that routing, so each keeps the Tine piano's setup as a literal, the way `notetest.py`
  already kept the old split. Tests that only needed "some bank sound" now pick one by place or
  heading (`splitnotes.py`, the plugin's program and latency checks). The latency check loads the
  radial clip through `pageSetup`, as the page loads a code, since no program has one now.

## Space, and seven traps on the way (30 Nov)

Space is the rack's second module, after the Plane and before the EQ: Width, Turn, Swing and Offset,
each a linear move of the pair, on the drawn and the heard pair alike (`core/include/scope/space.h`,
a stage per instance for the free rack). `core/tests/pieces/space.py` and `web/tests/spacetest.py`
hold it. What was not obvious:

- **A turn slower than the window reads as new partials.** The study's measure of new partials
  (energy farther than 3 Hz from anything the source had) uses one-second windows. Inside one, a
  rotation at 0.5 Hz is not stationary, its sidebands leak past 3 Hz, and the whole rotation read
  -47.5 dB, over the -50 bound. Over windows of two and of four seconds it reads the floor, -90.
  The study's own -45.9 for the same rotation is the same leak. The piece measures over two seconds
  and says why.
- **Mono loss in windows of a tenth of a second cannot see the cancellation.** A rotation at 0.5 Hz
  sweeps 18 degrees in a tenth of a second, so it never sits at the angle that cancels: worst
  -14.9 dB. In windows of 5 ms, at 0.2 Hz, it reads -47.6. The swing's check uses the same 5 ms.
- **Nothing converts the Plane's old moves into Space.** The matrix after the bend moves a bent
  sound (the study: eight times its null on the owner's code), and the screen's rotation moved
  into Space would turn what is heard, which the screen's never did. So Scale X and Y, Shear, the
  screen's turn and the upper hand's own turn stay where they always acted, out of sight unless a
  setup has one away from rest (`#planeOld`), and there is no decode pass. The fields stay
  additive, and the version is still 15. `pieces/space.py` holds the owner's code, the corpus'
  "Wide and leaning" and every bank preset to the testing core's hashes.
- **The Width start tips "Tines at the radius" into Breathing at any width tried.** Its clipped
  figure under Scan moves with any change to the figure, even Width 110. Every candidate took
  something out (`web/docs/listening/space-start/render.py`), so Width 130 was chosen as the
  plainest: it leaves the mono sum alone and turns the first knob on the line.
- **A child of the rest's grid takes one column.** The rest is a three-column grid in the Bench.
  Space's drawing and options went into one column, their words wrapped onto four lines, and at
  960x600 the tab scrolled. `grid-column: 1 / -1` puts them across the row.
- **The rack folded only while a module was open.** A seventh line left every effect on with
  nothing open 22 px over at 1200x680, and `windowtest.py`'s check for that state asked only that
  the knobs showed, so it passed while the tab scrolled. `fitRack` folds by room with nothing open
  too, and the check now requires no scroll, with the fold taken off as its null.
- **Tests that drag onto a control hold its place.** `patchtest.py` and `modrowtest.py` dropped
  cards on the Plane's Turn, the screen's rotation, which is now out of sight under the Plane's
  older moves: a `None` box, not a failed check. They drop on Space's Turn now.

`honestytest.py` reads both of the picture's lanes since 30 Nov, their band powers added, so a turn
alone is not read as a sound that moves. Its new check holds that: a saw swung with no Picture reads
as still on both lanes and moving on the left alone. Added powers are blind to a turn held through the
window, not to one moving inside it: at 0.5 Hz the swing cost 0.015 within each 93 ms window, three
times Still's bound, and at 0.1 Hz it reads 0.0007 - the cost goes with the rate squared. Every preset
kept its heading under the change.

## Five checks that failed under load (1 Dec)

None was the instrument. Each was a check reading at the wrong moment.

- **The budget's timings, against a machine whose speed moves.** `core/tests/pieces/budget.py`
  timed each feature once, as the best of five seconds in a process of its own, and read it
  against the median of all of them. It failed about one run in two, on a different feature
  each time (morph 1.7, saw 2.0, sine 1.9 against 1.6), and once on its null. On the thread's
  own processor time and with nothing else running, the same saw chord pinned to one processor
  read 24 ms one second and 31 ms the next. The cloud machine has two speeds, each lasting
  seconds, and the best of five inside one process cannot leave a state that outlasts the
  process. So a case caught slow was read against a median taken mostly fast, and each case
  moved by 0.13 to 0.41 of the median from run to run. Now every case is timed once a round,
  in eleven rounds, each in a turned order, and read against its own round's median, and the
  ratio is the median of those. A case and the median it is judged by then share the machine's
  state, and a round the state changes in is outvoted. The null's worst case against one sine
  voice is timed the same way, side by side. Ten runs in a row: all passed, with the largest
  reading 1.47 and each case's spread 0.06 to 0.28 (before: three in six on testing, and 1.57
  on a passing run here). It costs 40 seconds more. The general rule: **a ratio between two
  timings is only a measure if both were taken in the same state of the machine.** Interleave
  them; do not take them minutes apart and trust the best of each. Min-of-N alone was not enough.
- **A fixed wait racing a settle that is checked on a tick.** `planemodetest.py` read the undo
  history 500 ms after a press, against `UNDO_SETTLE` of 400 ms. But `watchUndo` looks every
  120 ms: once to see the change, then again to see it has held. So the step lands 400 to
  640 ms after the press, and the read found none three runs in six. Wait for the history to
  gain its step (`wait_for_function`), with a generous timeout. Fixing it found a second fault
  that had been hiding. The Plane's switch, clicked 300 ms before the press, had always merged
  with the press into one step. So undo had switched the Plane off as well, and the null after
  it ("opening the module moves the line's boxes") had been red only because of that: an off
  module's line moves when it opens, an on one's does not. The test now waits for the switch's
  own step and switches the Plane off on purpose before that null. Undo is now checked as
  undoing exactly the press: one step, counted from before it. Its null is a dispatched,
  untrusted press, which reads nought steps.
- **A smoothing that settles by frames, waited for by the clock.** `eqtest.py` read the EQ
  editor's spectrum (`eqEd.spec`) 1200 ms after each change, to a hundredth of a decibel. That
  spectrum keeps a quarter of each new frame (`EQ_SPEC_SMOOTH`), so a 1 dB step is still 0.01 dB
  short after 16 frames. Alone, 1200 ms is 72 frames. Beside two suites and two busy loops it
  was 17 to 37, and in the full runs that failed it worked out at about 10: `ends`, a reading
  taken 0.96 dB above the one before it, was left 0.047 dB short (and 0.0115 dB on an earlier
  run). It never failed alone, so it looked like noise. It reproduces on demand with DevTools'
  CPU throttling on the page (`Emulation.setCPUThrottlingRate`): 4x read 0.0065, 8x 0.30 and
  16x 2.7. Every reading now waits the 1200 ms for the sound and then 48 frames of the
  spectrum, and records the frames it got, which a check holds at 48 or more. Throttled 4x, 8x
  and 16x it reads 0.0000. Its null, the frame wait cut short, reads 0 frames and 3.75 dB, and
  both checks go red. CPU throttling is the cheap way to make a load-only flake happen on
  demand. The general rule: **wait for whatever the reading depends on.** Here that is frames
  of the smoothing, not seconds.
- **A spread of twenty readings of a sound that bursts.** `scantest.py`'s "the turning fifth
  read back moves its timbre" asks the Scanned fifth's brightness to spread more than 0.004.
  Under load it read 0.0039 one run in eight, and 0.0036 once alone. The brightness is not a
  wobble round a mean. It sits near 0.04 and bursts to 0.06 or 0.07 for half a second about
  once a turn of the figure, and the figure turns once in 2.68 s (A3 against an equal fifth). The
  check took twenty readings, each the latest window when the page had waited a quarter second,
  over five seconds, which is under two turns. So the spread was mostly whether a reading landed
  in a burst. Under load the readings landed wherever the page was late, 0.3 to 0.8 s of sound
  apart at 8x throttling, and over 38 s of sound at 16x. On the same sounds alone, that estimator
  read 0.0035 to 0.0086 over twelve runs. Now every chunk the instrument posts is taped as the
  source takes it (the test wraps `absorb`). Once six turns have been heard, a window is read
  every twentieth of a second of the tape, each at its own place in the sound. A check holds
  the count of readings to the span's and nothing lost, and its null is three turns. Reading
  the two-second ring instead lost 122 of 160 windows at 16x, because the page fell two seconds
  behind between polls. Three turns read 0.0046 to 0.0085 alone, since the figure wanders and a
  turn's burst can be faint. Six read 0.0056 to 0.0075, for 22 seconds more. Ten runs of each,
  old reading against new, under CPU throttling or beside two busy loops:

  | load | old: 20 readings | new: six turns |
  |---|---|---|
  | 4x | 0.0039 to 0.0078, two under the bound | 0.0055 to 0.0072 |
  | 8x | 0.0047 to 0.0084 | 0.0060 to 0.0068 |
  | 16x | 0.0040 to 0.0083, one at it, read over 24 to 43 s of sound | 0.0061 to 0.0072 |
  | busy loops | 0.0043 to 0.0077 | 0.0049 to 0.0082 |

  All forty new runs passed, with none lost. The sound's own spread still varies from run to
  run, by how far the figure wanders, which is why the busy loops' lowest reading (0.0049) is
  under the throttled ones'. That margin is the sound's, and no wait can widen it. Cutting the wait to
  one second of sound read 19 readings and 0.0012, and both checks went red. Fixing it turned up
  one more trap. The held run splices its stop in before the loop's `await`, and an unbraced
  `while` took the stop as its whole body and spun the page for the three-minute cap. The suite
  now asserts the braces. The general rule: **a spread is a measure only over enough of the
  motion's own period, sampled where the motion is.** Read in the signal's time and over whole
  cycles, not by how often the page gets round to looking.
- **A read counted from the press, of chunks made before it.** `layerplanetest.py` pressed a
  hand's link, moved its Plane or its echo, and read B's lanes once half a second of sound had
  come in from the press (`waitHeard`, 21 Nov). But the page counts every chunk it takes in from
  then on, and a loaded page is behind: the chunks the worklet made before the press are still
  queued for it, and they count. In one full run, on the Plane's second batch, the echo's link read
  1.497 where 1.000 is right, B's lanes still holding the echo. The link had been heard later than
  the 0.16 s of slack that a 16384-sample window leaves in half a second. It never failed alone or
  beside two busy loops (16 runs, testing and the branch). Throttled 4x, the old test failed three
  runs in three, on the other two reads that follow a change: B's own mirror and B's own echo read
  as though neither had been made. Now each read waits until the instrument says it has taken the
  change, then for half a second of sound. The instrument's state lists the hands it has taken
  (`pluginHands`), and it is posted after the block that played them, so every chunk the page
  takes in after reading it is from after the change. Each wait names the hands it expects at the
  tail, never the tail before the press, and gives up after 20 s; a check holds all four waits to
  having been met. Its nulls: a hand never sent is never said to be taken, so the wait gives up;
  and the echo's link read with the wait cut to nothing reads 1.497, B's echo still in it.
  Throttled 4x the instrument took 120 to 820 ms to say so; beside two busy loops, 33 to 165 ms.
  Ten runs of each: all passed, every read 1.000. `braintest.py`'s read of the two hands' figures
  after the Generator's link waited 700 ms of the wall's time after the notes, the same class; it
  now waits for a chunk whose envelope says the notes are held (held at nought before them), then
  700 ms of sound. No other suite reads the instrument's sound after a link: the rest of the
  hands' checks (`handstest.py`, `planemodetest.py`, `msegtest.py` and others) read the page's
  own state, which a press changes at once. The general rule: **a wait counted in sound is only
  sound after the change if it starts when the instrument says it has the change**, not when the
  page sent it.

## The Plane's types, batch 1: the engine, Spin, Crush and Custom (1 Dec)

The owner's decision after the Plane prototypes' three listening rounds
(`web/docs/listening/plane-prototypes/` on `claude/plane-prototypes`): the Plane is one
type at a time over one engine. This batch builds the engine (`core/include/scope/analytic.h`:
the Hilbert pair, a double phasor, DC blockers), Spin (`scope/spin.h`), Crush, Custom and the
version-16 pass; Orbit and the open view's drawings are the second batch.
`core/tests/pieces/planetypes.py` holds it. What was not obvious:

- **The Picture pushes the old Twist on nearly every sound.** `kStageBundles` routes the
  Picture's Memory to `gen.twist` at 0.3, so any setup with a Picture amount runs the twist
  stage: the base sine at the default amount costs 135 units and is 62 samples late, at a
  Picture of nought 13.5 and none. A type that dropped the twist would have changed almost
  every saved sound, so the twist's *slot* - the Picture's push and any routing - acts before
  the type in all of them, and only the Twist knob is Custom's. The brief's "41 of 268 setups
  use the bends" counted the fields; by sound, 11 of the old library differ when forced to
  Spin, the rest only through the slot, which every type keeps.
- **A fresh setup is Spin, so a test that turns Mirror or Twist on a default page hears
  nothing.** The engine's own default stays Custom (a generator set field by field plays as it
  always did, and the generator-level recordings hold); the setup's is Spin. Every suite and
  harness that set Custom's controls on a default instrument now sets `planeType` to
  `custom` first, and says so.
- **Spin in hertz is the same on the sum as on each note.** A frequency shift is linear, so
  in hertz it runs once on the pair at the Plane's place; only a ratio of each note's pitch
  needs a Spin a voice. Mono and Dyad have no sum, so there it runs on the pair at the lower
  note's pitch.
- **Spin's dry is the allpassed signal, and off has to be no Spin at all.** At a Mix of
  nought the stage still turns the phase, so the switch is the Mix and the stage is skipped
  outright below it, faded in and out over the switch time like the bend.
- **The host's knob had to keep the old Twist's normalised law.** A project's automation of
  `twist` is stored normalised; the new Plane amount is 0 to 100 in halves, and in Custom
  writes `twist = 2a - 100`, which lands every old normalised value on the twist it wrote.
  Its default moved from the middle to the bottom: an old project that automated Twist with
  the Plane otherwise off now loads as Spin and moves Spin's Mix, which a lane at its old
  middle sets to 50.
- **Spin's allpass moves a chord's peaks, and the limiter answers.** At a rate of nought
  every partial is the dry's to 0.002 dB before the limiter, but the chord's phases are turned,
  its crest rises, and on the base triad the limiter takes 0.8 dB more after it. A lone note
  does not move. Read Spin's levels before the limiter (`prelimit`), or this looks like a fault.
- **The mutation pass found three checks missing.** Dry taken from the input rather than
  the allpassed branch, Radial leaking into Spin (only while the Picture pushes the twist, so
  a check at Picture nought cannot see it), and no fade at the pair in hertz all passed the
  first piece; each has a check now. The one that survives is the asked cost: Spin left out
  of what the governor compares to decide whether to ask again, which the units cannot show.
- **Every fit check measured height; the Plane's line ran over sideways.** With the Type and
  Chord · Each note side by side, Spin's Rate and the module's arrow sat past the line's right
  edge at 1100 and 960 wide (33 and 67 px) and the line's summary had no room even at
  1400x900, while fittest and patchtest passed. The two switches are stacked in one cell now,
  and racktest holds the line across in all three types at five windows, with a null.
- **Crush's grid is moved between the line and the rest.** It is Crush's main control and
  one of Custom's several, and controls are moved, never copied (`syncPlaneType`).
## The Plane's types, batch 2: Orbit and the drawings (1 Dec)

Orbit (`core/include/scope/orbit.h`) is a direction-aware resonator: Mathews and Smith's
complex one-pole, at a Pitch that is a share of each note, ringing only for a partial turning
its way. It runs on each Poly voice, or on the pair in Mono and Dyad. The Plane's rest draws the
type (`paintPlaneFigure`). `core/tests/pieces/planetypes.py` holds it. What was not obvious:

- **The base sound is a pure sine, and Orbit hearing counter-clockwise has nothing to ring
  in it.** At its full quarter turn a sine turns only clockwise. The strong setting read
  -38.8 dB from the dry on the base triad, which is right. The check plays a saw, whose
  harmonics turn both ways, and reads 7.9 dB (round 3 heard 4.9 to 7.1 on pads).
- **"The same harmonics at any Width" is a choice, not a level.** The ring is worked out
  from the voice at its full quarter turn, so it is identical at every Width. But it is added
  to the heard pair, whose left channel is later or earlier against it at another Width, so a
  partial's level moves by up to 1.6 dB. The check reads which harmonics rise past 3 dB.
- **A knob alone in a row is drawn as a line.** Custom's Twist followed Crush's grid cell, so
  it counted as alone and took a line's width. At 960x600 in Custom that ran 30 px past the
  edge. The grid's cell moved after the Twist; range inputs keep their order, so the morph's
  walk is unchanged.
- **Custom's place in the type switch is no longer kept.** With Orbit the switch had four
  places and the line's summary 2 px at 960x600. Custom only arrives with a setup and only
  leaves when another type is chosen, which replaces the line's knobs anyway. The switch's
  left edge, and everything before it, never moves.
- **Crush's real grid is under a pixel at 56 px.** The drawing is a magnified piece of the
  circle at 45 degrees, at the true step, not the grid drawn coarser than it is.
- **The governor's step down of the bank fades the upper four harmonics out over the switch
  time, then empties their rings.** Cutting them at once would be a step in the sound.
  Coming back, they ring up from silence. The face says "Orbit rings four harmonics of
  eight", from a new place in the budget the instrument serves (`orbitThin`, the 11th).

## The Delay's fade and shift, and the Chorus's Drift (1 Dec)

The owner's decisions after the Plane prototypes' rounds 2 and 3: Even · Phosphor and *Shift* on
the Delay, Chorus · Drift on the Chorus, in `core/include/scope/drift.h` on `analytic.h`'s engine.
`core/tests/pieces/delaymodes.py` and `delaymodestest.py` hold them. What was not obvious:

- **A phasor given a new rate every sample costs a sine and a cosine.** Drift's Wander moves each
  copy's shift every sample, and `Phasor::step` works out `std::polar` whenever its rate changes:
  six a sample, half of what Drift cost (40 units a pass at six copies). Each copy's rate is now set
  every 16 samples, a third of a millisecond, against a walk smoothed over a fifth of a second: 19
  units. Replacing `std::complex`'s product (which checks for infinities) and the line reads'
  modulo bought nothing measurable; the sine and cosine were all of it. Time before you guess.
- **A short burst is not one frequency.** The first check that a shift down never comes back
  through nought fed a 50 ms burst at 98 Hz and found the tail 22 dB under the unshifted repeats,
  which looked like a leak. A 50 ms burst is 20 Hz wide, so its lower edge reached nought a pass
  early. Held 0.4 s through a 600 ms Delay, each repeat is one line, and the repeat that would have
  gone through is 72 dB under. The band limits were made 24 dB an octave on the way (at 12, a
  repeat at 8 Hz under a shift of 30 loses only 16 dB before it turns through nought), but the
  check's fixture was the larger fault. For anything read in frequency, make the fixture as narrow
  as the claim.
- **A knob's cap is turned by its value, so its bounding box is too.** Measuring that nothing on
  the Chorus's line moves when Drift swaps Depth for Width in one place found the cap 26 px against
  18.5: a square rotated by 45 degrees more. A box measure over a knob whose value differs between
  the two readings leaves the cap out, and holds a label or a reading by its centre and height,
  since its text is a different word.
- **A rest that changes its number of cells changes its number of rows, and the rack refolds.**
  Drift's rest has one cell more than the Chorus's, so it wrapped to a second row, `fitRack`
  tightened the other lines and the Chorus's own line moved up 90 px. Each mode's switch and knobs
  are one row across the rest (`.fx-knobs-row`), whatever their number; the Delay's five knobs the
  same, which is also what made its rest fit at 960x600 with Shift added.

## Orbit's crackle and its two knobs (1 Dec)

The owner tried Orbit on testing and found three things: it was silent on a sine with every
setting maxed, "it produces a lot of cracking and audio blips", and its six controls often did
nothing. `core/tests/pieces/orbitknobs.py` holds what came of each.

**The crackle had four causes, found in this order by sample, not by guess.** Each fix has its
own null in the piece: a copy of the core with that fix taken out, on a passage it is for.

- **A voice's ring was cut when the voice was erased.** A Poly voice is erased when its
  release ends, and its Orbit ring went with it. Seconds of decay were cut in one sample, at
  full level, about two clicks a note: 921 over 24 passages on a sine, 730 on the pad, none dry.
  The ring now goes to a hand's tails (`OrbitTails` in `orbit.h`, a fixed array of sixteen), and
  rings on at the voice's last pitch with nothing going in until it is 100 dB down. Past eight,
  the oldest fades out over the governor's 10 ms cut. The governor counts each tail as a voice's
  Orbit and lets tails go first. The null, without the tails: 43 clicks.
- **A voice faded out was skipped for the rest of its block before its ring was handed on.**
  That fixed the sine, but the pad still clicked 16 ms after a note. Sample by sample the left
  channel dropped by 0.155 and came back 16 samples later. The old core showed the same drop
  without the return. A voice faded out by the governor or past `kPolyTails` is marked `gone` at
  the sample its fade ends, and `sound` skips it from then on, but it is erased only at the
  block's end. Its ring now goes to the tails in the sample it goes. The tails are stepped before
  the voices, so a ring handed over in a sample rings on from the next, never twice. The null:
  32 clicks.
- **In Mono and Dyad the one ring retuned to a new note in one sample.** A complex one-pole
  retuned keeps its level, but its slope steps by the ratio of the pitches. It is the fault the
  dry note's 2 ms slew fixed on 24 Nov. The ring's pitch now glides over 3 ms
  (`orbitHzGlide`). The null: 14 clicks on Dyad leaps.
- **The ring drove the limiter.** At Amount 3 the ring is twelve times a mode's unity gain.
  The crossed hands' pre-limiter peak was 1.64 against the dry's 0.6, and the limiter's gain
  moving on a low ring clicked on a 15 ms train, the low note's period. Before the limiter there
  was no click at all. The fix is the loudness trim below. The null, without it: 17 clicks over
  the crossed hands' 24 passages at Colour 0, and none on the other sounds.

Two candidates were checked and cleared. The Hand's weights never passed unity, being held to
one. The governor's thinning already faded the upper four out before emptying them.

**Round 3 was heard matched in loudness, the instrument is not.** `settle/study.py` scales every
clip to -20 dB RMS (`gain_for`), so the owner chose the strong setting without hearing that it
made a chord 4 to 12 dB louder: sine +9.5, felt piano +11.8, pad +4.2, crossed hands +6.3.
Orbit now trims the whole voice, dry and ring, by `1 / (1 + 4 A k)`. Here `k` is the weight a
note's loudness meets, each harmonic counted by 1/k⁴, times 0.7. Over the phrase (a chord
struck, held, let go and rung out, then a note), in dB against the dry:

| weighting | sine | saw | pad | felt piano |
|---|---|---|---|---|
| none (the old engine at round 3's Amount, Hand 0) | +9.5 | +9.0 | +4.2 | +11.8 |
| even over the eight harmonics, ×0.5 | +9.6 to −7.7 | +7.8 to −7.4 | +8.1 to −7.7 | +9.9 to −7.9 |
| 1/k², ×0.5 | +5.9 to −4.3 | +4.1 to −4.0 | +4.4 to −4.2 | +6.1 to −4.5 |
| 1/k⁴, ×0.7, the old lean | +3.0 to −4.5 | +1.6 to −4.1 | +2.0 to −4.4 | +3.5 to −4.7 |
| 1/k⁴, ×0.7, the lean as shipped | +2.8 to −4.4 | +1.2 to −4.2 | +2.1 to −4.3 | +3.3 to −4.6 |

Each range is at Colour 0, 50 and 100 and Ring 50 and 100. A static trim costs the attack: a
struck note starts under its dry level and the ring swells to it. That is what a strong
resonator sounds like at matched loudness, and what the owner heard. A follower would have
matched start and tail alike. It would also have ducked the ring as the note under it stopped,
which is the tail, so it was not tried.

**Two knobs, each a path on which every step changes something.** The owner's rule, now in
CLAUDE.md's house style: a control must change the sound at every step of its travel. *Ring*
moves the Amount (1.5 r^1.5) and the Decay (120 ms to 4 s, log) together. *Colour* moves a
bump of weight up the eight harmonics, a lean between the two ways that never reaches one
side, and a split near the top. The piece measures every 5 per cent of each on a sine, a saw,
the pad and the felt piano. Ring's steps are read against the dry, at Colour 0, 50 and 100.
Colour's are read against the ring itself, at Ring 10, 50 and 100, since at Ring 10 the whole
ring is faint. Least step: Ring −45.6 dB, the first at Colour 100 on a sine; Colour −33.2 dB,
at Ring 10 on a sine. The nulls hold a knob still past a point, and read −287 and −274 dB.
Three dead stretches were found on the way, all by the sine, whose one partial turns
clockwise at its full quarter turn:

- weighed as the old Hand was, 1 + h and 1 − h held to one, the clockwise modes sat at one for
  Colour's lower half, so a sine heard only a change of level there. The ways are now weighed
  0.75 ± h/2;
- centred on the fundamental at nought, the bump's flat top left the first steps at −51 dB
  once the level was matched out. Its centre now starts half an octave under the fundamental;
- the bump's floor of a fifth is what keeps the sine ringing at Colour's top.

The trim moves with the knobs, so "every step changes something" could have been met by
loudness alone. Ring's steps were checked with the level matched out too, and still read
−46 dB or more. Colour's are read against the ring, which a level change alone does not reach.

**Codes from Orbit's morning on testing.** The six fields (`orbitModes`, `orbitPitch`,
`orbitDecay`, `orbitSplit`, `orbitHand`, `orbitAmount`) are read by nothing now. A code with
them loads with Orbit chosen at Ring nought, which is off; switching it on gives the start, a
Ring of 60. No mapping from six to two would keep a sound: most of the six's settings are what
the owner found doing nothing. Orbit never reached main, so there is no decode pass and no
version bump.

**On a pure tone it can only swell and carry on.** A sine has one partial, so no setting of
anything can ring a second one. The rest says so in a line beside the spiral, and the info
line's card says it too.

**A `.menu-note` on the Bench is never shown.** `.bench-body .menu-note` hides them all. The
note in Orbit's rest has a class of its own (`.plane-note`); `racktest.py` reads it shown.

**The mutation pass found two holes, and a broken mutant that looked like a third.** Eight
mutants of the new code were run under the whole of `orbitknobs.py`. Six were caught at once:
the tails' cost uncounted, a tail dropped at −20 dB, a tail at 0 Hz, the floor taken out, the
dry left untrimmed, and a tail past the cap dropped rather than faded. The last of those first
read as missed. Its edit left a parameter unused, the pieces build with `-Werror`, and the
mutation script counted FAIL lines and never looked at the exit code. Count a mutant whose
build fails as unrun, not missed. Two were real misses:

- **The weights stepped rather than glided.** A step in the weights matters only while Colour
  moves under a sounding chord, and no check moved it there. Now each knob is turned in tenths,
  up and down, over a held chord. Unglided weights click 23 to 28 times on a sine, a filtered
  saw and the pad; the core does not click.
- **Ring's Decay held at 4 s.** Ring's Amount still moved, so no step went dead, and nothing
  checked that Ring lengthens the ring. Now the tail after a note is read for how long it takes
  to fall 60 dB. It reads 488, 1397 and 4000 ms at Ring 40, 70 and 100, which is what Ring asks,
  to the millisecond. The mutant reads 4000 for all three.

## What the worklet allocated, and why it moved with the load (1 Dec)

`workletcosttest.py`'s "under 600 KB a second allocated on the audio thread" read 553 to 600
alone and 636 in a full run, and failed. The figure was not a steady state. Counted exactly (a
young generation large enough that nothing is collected, the heap's growth read across a
known number of blocks), the old worklet allocated 2.2 KB a block in its first seconds, falling
to about 410 bytes after some forty seconds. The check's ten seconds were mostly the engine
warming up. In V8's lower tiers every number that is not a small integer is a heap object,
so code that moves doubles through JavaScript allocates until TurboFan has compiled it. TurboFan
compiles on another thread, later the busier the machine is. So the same code allocated more
under load, and that was the whole of the flake.

The fix is to keep numbers out of JavaScript on the audio thread, rather than to hope it
compiles sooner. What was allocating, by size:

- **The readings, read on the audio thread: about 290 KB a second.** Every chunk the brain's
  `readings()` read some two hundred of the core's numbers into an object of some thirty
  (`servedReadings` among it), 1.8 to 2.5 KB a reading while unoptimised. The brain now fills
  a packet (`packet()`): the raw readings copied with `Float64Array.set`, the grid, a Scan
  table only when its stamp moves, the fade's lines, the painting's stamps. The worklet
  posts that, and the page reads it with `brainReadingsFrom`, the same code moved out of
  `makeWasmBrain`, which the brain's `readings()` still uses for the stand-in and the tests.
  Played old and new from every bank preset and the base, each with Paint as well, with chords
  changing (25 setups, 19,000 chunks): every chunk's lanes the same to the bit and every
  reading the same value, -0, NaN and undefined told apart. A decoder with one field misread
  went red in all 25.
- **The posted lists emptied and pushed: about 40 KB a second.** `list.length = 0` lets go of
  the backing store, so every push after it made one again, every chunk. They are written by
  index now, and their length changes only with the lane count.
- **Smaller:** the picture's lanes copied into the chunk a sample at a time (now one `set` a
  lane a block), a `for...of` iterator for every recycled message, and an `Array.from` of the
  timing histogram once a second.

Tried and not kept: storing the block timer's state in a `Float64Array` made it worse (each
load from it is a heap number in the lower tiers too), and reading the clock inline rather
than through a closure saved nothing measurable (208 against 208).

Ten runs of the check each, alone and beside two suites looping (`racktest.py`, `lanetest.py`),
before and after interleaved so that each pair shared the machine's state:

| | alone | beside two suites |
|---|---|---|
| before (testing, 8c1e942) | 539 to 586 KB/s | 523 to 659 KB/s, four failed |
| after | 208 to 221 KB/s | 205 to 217 KB/s |

About 90 KB a second of what is left is the harness's own (its message objects, and the
global it writes the time into a block). In steady state the worklet itself allocates about
40 KB a second: a view for each lane handed back, and the clock's two numbers a block. The
bound is now 300 KB a second, 36 per cent above the highest reading. Its null, `READ_HERE`
in `workletalloc.mjs`, reads each packet on the audio thread again, as the worklet did until
now. It reads 384 to 409, alone and beside two suites, so it goes red.

The general rule: **an allocation measured over a JIT's warm-up is a measure of the
machine's load, not of the code.** Code that only stops allocating once it is compiled has to
be written so that it does not depend on that. Copy typed arrays with `set` rather than by
the element, and leave decoding to the thread that can afford it. For a reading of the code
alone, count after a long warm-up with collection held off, then profile what remains
(`HeapProfiler.startSampling` over an inspector session; `GCProfiler` only gives totals).

## The free rack's R1: instances underneath, the core's batch (1 Dec)

The rack became a list of instances (`web/docs/free-rack.md`, R1): a setup's `rack` names its
modules in order (`pl1 sp1 eq1 ph1 ch1 dl1 rv1` when it writes nothing), each instance's settings
are fields scoped by its id (`dl1.mix`, `dl1.mix.b`), and the core's version-17 pass
(`scope/setup.h`'s `migrateRack16`) renames every older code's by a frozen map, which the page's
`RACK_BINDINGS` is held to. The core's `Plane` is a `Rack` of stages run in that order. Nothing
heard changed: 1,630 setups (the corpus, the bank, the base, the owner's codes, every setup the
core's tests restore, and 42 made to reach each order, module, hand and destination), each played
as a Dyad and as a split, rendered by the core at 8c1e942 and by this one, agree to the bit
(`core/tests/proof/rack_proof.py`), and the goldens are not rewritten - their readers map the old
names once (`golden_runs.py`'s `reader`). One of the 1,630 crashes both builds alike:
`{"l0d": "freq", "l0a": "abc"}`, an old LFO destination with a depth that is not a number. That is
older than the rack, and was fixed after it (`pieces/badvalues.py`). What a future reader would
otherwise find again:

- **The page speaks version 17 itself since its own batch; the face is still today's names.**
  `snapshot()` reads the face out in today's names (`snapshotFace`) and writes it through
  `RACK_BINDINGS`, with the rack the last setup named held in `rackHeld` (the order's menu moves its
  phaser, chorus and delay where they stand, as the core's `rackReorder`); `restore()` reads a
  setup into the face through `faceSetupOf`. Both of the page's own (`rackSetupOf`, `faceSetupOf`,
  `rackEntriesOf`) are held to the core's by `core_tests.py` on 582 setups, character for
  character. `SETUP_FIELDS` is 17's, derived from the face's `FACE_FIELDS`, and `schema.h` is it;
  `setupField` and the rest read the face's. The codec no longer crosses anything
  (`scope_wasm.cpp` is as it was at 8c1e942).
- **No version means today's names.** A preset, a sound saved in this browser before 17 and every
  test's partial setup (`restore({ delayMix: 40 })`) carry none, so `restore` and `encodeSetup` put
  an unstamped setup through the page's pass, which leaves 17's names alone - so the page's own
  unstamped snapshot survives it too. A sound saved now is stamped 17, so whatever the next version
  reads an unstamped one as, it is not this. A suite that reads module fields off a snapshot or a
  code reads them through `faceSetupOf` (nine suites do, each saying so).
- **A rack the face cannot show is kept, not shown.** A code naming `pl1 dl1` plays two modules (the
  instrument restores from the code) while the face still draws all seven, the five it lacks at
  their starts, and the snapshot writes it back as read. R2 makes the face from the rack.
- A routings text the face sends naming `gen.echo` is renamed where the instrument takes it
  (`Instrument::route`), which also covers every plugin project whose hands kept one; `gen.echo`
  has never meant anything else, so no name is read two ways.
- **A test that reads `presets.h` reads version 17's names.** Five pieces took the bank out of the
  header and stamped it with a version - `planetypes.py` with 15, which ran the Plane's pass over it
  - and laid today's names over it. Read through `kit.bank_today`, which turns the header back into
  today's names with the core's own `faceSetupOf`; a stamp of 17 on today's names would have been
  read as written, every module at its start, and the 285 hashes would have moved for a reason that
  was the test's.
- **The old plane ran each hand in its own order.** The tone held `fxOrder` a hand, and the plane
  functions' recording has a run with B's own delay in another order than A's. Restore always gave
  both hands one order, and the rack is one list, so the harness (`functions_cpp`) plays that run on
  two racks, each stepping one pair through the order its hand ran, set and ticked alike - which is
  the old plane's state pair for pair.
- **A null for an allocation has to escape.** `pieces/rack.py`'s first null for the rack's order
  handed over through a local `std::vector`, and read nought: GCC elides a new and delete it can
  see paired. The mutant now keeps what it makes. And `block_alloc_cpp` never counts the command a
  hand on the face sends (the instrument records it, by design), only the blocks after, so the
  null has to be in the per-block path - a rack that makes something each block it is set up.
- **The page's own slot numbers are the core's.** `RADIUS_SLOT`, `ECHO_SLOT` and the rest drive the
  compiled generator in the phaser, delay and time suites, and they still named the old slots,
  which the core no longer reads: every routing there went silent. They name the instances' places
  now (`rackSlot`), as `slot::rack` does, and `GEN_SLOTS` is the core's `Used`. And `SETUP_VERSION`
  is 17 with the core's, since the page's codes are: at 16, a code made as "a version ahead" was
  today's, and the paste guard let it in.
- **`shape: "saw"` is not a shape.** An unknown name plays the harmonic tone, silently; the proof's
  own setups were written with it for an hour. The ramp is `"ramp"`.

## A lone note in Dyad and in Poly: where it starts (2 Dec)

The owner: "Harmonic tone still sounds different when playing a single note in Dyad vs in Poly,
why is that?" The first suspect was the Width: Poly's voices are heard a Width's fraction of a
quarter turn apart, an eighth at the default 50, and a lone Dyad note was thought to be a quarter.
It is not. Since ears.py (16 Nov) the dyad's heard right is turned by the Width times the Phase
knob, so at the default Phase both modes are heard an eighth apart (23 samples at C4) and drawn a
quarter apart (46), and a held note of Harmonic tone was already within half a per cent. What
differed, measured through the core over ten single notes from silence, as the RMS of the
difference on the ear neither mode turns (`core/tests/pieces/lonenote.py`):

- **The start, 92 per cent of it (1.276 to 0.108).** Dyad's and Mono's oscillator ran on between
  notes, so a note struck from silence began wherever it had got to; a Poly voice struck alone
  begins at nought. Through the Picture, and a fold multiplying the slope by eight, the start
  was what the ear caught. Now a note struck while the amp envelope is idle reswings the pair
  (`Generator::gate`), as a fresh voice starts; a saw at Picture nought is then the same to the
  bit in all three modes. A note struck over another or in its release keeps the phase running:
  Dyad and Mono have one voice, which the next note takes over, and the 24 Nov slide needs the
  phase to run on through it. **This changes the sound** of Harmonic tone, Round bass and the
  base, on notes from silence only: per note, the held level by -0.18 to +0.13 dB, the first
  eight harmonics by up to 2.4 per cent, the first 20 ms by -0.57 to +0.26 dB. No decode pass:
  the old start depended on how long ago the last note was, which no setup could rely on.
- **A tenth of a per cent:** a Poly voice glides its quarter turn in from a line over 4 ms at
  its birth, in the drawn pair. Left: changing it moves every Poly sound's onset drawing.
- **High notes only:** Poly's left is read from the quarter turn's ring by a straight line,
  which dulls its top - a C6 saw's 32nd harmonic 6.6 dB down in the left ear, a held C6 of
  Harmonic tone 4 per cent off Dyad's (1.1 with a four-point read). Left, the owner's call: a
  finer read brightens every Poly sound's left.
- **The rest, the loop parting.** Poly's left begins a quarter period after its right, Dyad's
  two together; through the Picture the difference at each onset grows over a phrase (0.6 per
  cent on the first note, 16 to 20 by the ninth), and with Scan reading an X-Y figure the two
  part within a third of a second (Slow pad's Scan tables 2 per cent apart at 0.3 s, unrelated
  by 0.5). No tolerance on samples can hold a Breathing sound across any change at all, so the
  piece holds those by level (within 1 dB) and harmonics (within a quarter) only.

Two traps in writing it. A note struck 0.2 s after the instrument is made lands on the idle
220 Hz oscillator's 44th whole cycle, so its start is nought by luck and the null with the reset
taken out reads nothing; the piece's onsets are off whole cycles (0.23 s, 0.2337 s), and 0.3 s
is 66 cycles, which caught the held note's null once. And the Width is the player's slider
(`["slider", "stereoWidth", ...]`), no setup's, so a `soundWidth` in the patch changed nothing
and its null read the real value.

The mutation pass (five copies of the core, the reset broken five ways) found the piece
blind twice. A reset of the two phases alone, not the oscillator's copies, passed: no fixture
had a copy to start afresh, so a saw with a sub and three unison copies is now held to the bit
too. And a reset on every note, legato included, passed: the check that a note in the release
"runs on" compared Dyad with Poly, whose old note rings on under the new one, so the two
differed either way. It now reads what running on is for, a sine struck in the release with no
step past its own slope (a reset there steps 2.56 times it), read over the 20 ms after the key,
since the key lands up to the chord window after it is sent. Its null splices half a period
out at a crest; a quarter, tried first, landed where the two sides met. One trap in the harness:
the piece's own null took the reset out by its exact text, so on every mutant it threw before a
check ran, and a pass counting FAIL lines read five survivors. Count a crash as a crash.

## The free rack's R2: the modules made from their types (2 Dec)

Each rack type's markup is a `<template data-fx-type>` before the script, and each instance's
module is made from it as the script starts (`makeRackModule`, the script's first block), its ids
the instance's: `dl1` the module, `dl1-mix` its Mix, `dl1-mixValue` its reading, `dl1-link` its
link. Still today's seven, one of each type, in today's order, so nothing seen or heard moved:
every box, reading and value on Play, Ink and Space & Memory - each module open in turn, and every
effect switched on - at patchtest's six windows, 222,423 of them, recorded at d5c9d19 and after,
are the same to half a pixel and the character, and the goldens are not rewritten. What a future
reader would otherwise find again:

- **A control is reached as `fxControl(type, name)`**, the first-made instance's id
  (`fxControl("delay", "mix")` is `"dl1-mix"`); it throws for a name the type has not got. The page's
  own script names the first instances' ids literally (`el["dl1-mix"]`), which R3 and R4 turn into
  per-instance code anyway; the suites go through `fxControl` in their JavaScript and name ids
  literally only on the Python side. No old id is kept beside the new (the design turned that down),
  so `#delayMix` is nothing now, and `rackmadetest.py` says so.
- **A setup's field and its control differ by one character**: `dl1.mix` is shown by `dl1-mix`. The
  face still reads a setup in today's names (`faceSetupOf`, `FACE_FIELDS`), one to one with the
  first instances while there is one of each; they go when a rack of two of a kind is shown.
- **The morph's ends name sliders, so they changed with them.** On the face an end is keyed by the
  control (`pl1-twist`); a setup writes the field (`pl1.twist`, `rackMorphFields` in the snapshot,
  `rackMorphField` in the core's `keepMorph`), and `faceSetupOf` turns it back - page and core alike,
  still held to each other character for character. `MORPH_IDS` takes the rack's sliders from the
  instances in the order made, never from where the order menu has moved a module; at R2 that is the
  list the markup gave, so a mutant reading the markup instead is equivalent until R3.
- **What a module holds that is not its own is carried, not templated.** The screen's turn from an
  older setup (`rotateRow`) sits in the Plane's rest but is the screen's: it waits in `#rackCarry`
  and is moved into the first Plane made, where its `<slot data-carry>` stands.
- **Arrays that were ids and keys at once split.** `EQ_ON_ID` was the controls' ids and a hand's
  state keys both (`eqBandOn` read `h[EQ_ON_ID[k]]`); the keys are `EQ_ON_KEY` now. Look for that
  shape before renaming anything else the rack names.
- **The core's panel is per type.** `panel_controls.h` holds each type's sliders and menus once
  (`kRackControls`), the panel the instances of `kPanelRack`, and `rangeSpec`/`selectSpec` find an
  instance's control in its type's table, making nothing. A plugin project saved before R2 keeps its
  hands by the old names; `kRackControlRenames`, frozen, reads them as the first instance's
  (`pieces/rackids.py`, heard to the bit, with an unknown name's hand dropped as the null).
- **The recorded runs keep their inputs.** A golden run is keyed by its input's hash, so the restore
  section's scenarios still name `delayMix`; `restore_cpp` reads them through the same frozen map,
  the section's reader maps the recordings' `ranges`, `menus` and morph ends, and the random runs
  draw from the page's controls under their old names (`_OLD_OF`) and look a range up by the new.
  The EQ's and the instrument's runs, which no recording keys, name the new ids.
- **Data the tests read was keyed by id**: `what-each-control-says.md` (write_words.py), and
  `what-reaches-the-sound.md` and its `.table.json` and `.rights.json`; renamed by id, nothing else.
- `web/diag.html` read the rack from `snapshot()`, version 17's since R1, and printed `undefined`
  for every module; it reads `faceSetupOf(snapshot())` now.

## A study's render hears Scan unread unless the instrument runs first (2 Dec)

The owner heard the start of Turning fifths as wrong in the loop study's blind sets 1 and 4
("the start of the other three really threw it off"). It was the renders, not the sound
(`web/docs/listening/turning-fifths-start/`). Every listening rig made a fresh instrument for
each clip and struck the first note 0.2 s later, before Scan had read the screen. A layer with
no table plays the plain shape (`osc.h`'s `scanMix`), so each scanned note began at full level
for 54 ms. Then the first table landed, read off the first frame of a half-drawn figure: the level
fell 9 dB inside 0.2 s and wobbled while the read circle followed the real figure over its one
second (`kScanFollow`). A player never hears that state, because the screen has been running.
So any study render must run the instrument before its first note. The loop study's, the Orbit
study's and the Plane prototypes' rigs now run it 2 s first (`lead_in` in each `common.py`). Each
checks that Scan has a table at Turning fifths' first note, and its null, a render made 0.2 s
before the note, finds none. The study's own matching was not to blame: set 1's four gains agreed
to 0.1 dB and its peak cap never acted. The tell that it was the renders: set 1's A, the one
clip the owner liked, was the same to the bit as C for its first four seconds.

The instrument had one way into the same state. A load holds Scan still for a quarter of a second
(`ScanReader::freeze`). Loading a scanned sound over one whose Scan was off, which is how the page
opens on the base sine, left the layer with no table for that time, so a chord struck within it
began with the same blip and gulp. Since 2 Dec the freeze holds only a layer that has a table to go
on playing. A layer with none reads at once: its first table came 4 ms after the load where it had
come at 254 ms (`core/tests/pieces/scanfreeze.py`; each threshold is the other case's null, and a
copy with the freeze for everyone, and one with no freeze, each fail it). It still cannot start
before there is a figure on the screen. The load that makes the instrument keeps the whole freeze
(`ScanReader::hasPlayed`): lifted there too, as first built, it moved every recorded render, all of
which start 0.1 to 0.2 s after `make` - four pieces' recordings, Scan's lone-note level across the
modes and a click in Orbit's crossed hands - for no player's benefit.

## Orbit's Mallet, and two things round 2 never played (2 Dec)

The Mallet is round 2's v60 (`claude/orbit-excite-study`, `round2.html`) made a knob on Orbit's line:
a burst of each note's own first eight harmonics into the modes, never the dry (`orbit.h`'s
`orbitStrike`). Built beside the prototype and played the same phrase, the core is the prototype
to the bit while each voice sounds. The rings let go differ by about 0.02 dB, because the trim
now counts the burst on the tails too, where the prototype trimmed only the voices. The trim's
count is folded into Orbit's own (`k + trimB m^2` is exactly the prototype's `trimBy`), so nothing
multiplies the voice a second time.

Round 2 calibrated its level on single notes and on chords that hide a burst (the felt piano).
A sine triad struck at velocity 100 found two faults it could not have heard. Voices struck
together from silence all start at phase nought, so a chord's three bursts peaked in one sample.
And the burst's ring is the modes at four times Orbit's Amount, which grows 2.5 times from Ring 55
to Ring 100 while the dry onset does not. Together they took that triad's onset 2.6 dB past
today's Orbit at Ring 85 (3.3 at Ring 100) and drove the limiter 1.4 dB. Now each voice struck
with others starts its pattern a golden angle on from the one before (a time shift: the same
spectrum), and the Amount is divided out of the burst, so its ring is Ring 55's at every Ring.
That makes Ring how much each note rings and the Mallet how hard it is struck. The first version
of the shift keyed it on the voice's birth count, which moved a lone note's pattern too, and some
shifts meet the 2 ms rise worse than none: round 2's one-note dynamics went 2.4 dB over. Only
notes struck in the same sample are shifted, the first not at all. Counted by the call that
births them, though, it still did nothing: a chord from MIDI arrives a note per call, so every
note was the first. The triad's checks passed regardless, on the Amount divided out alone, and
only the mutation pass (a shift of nought survived it) showed the code was dead. It now counts
the bursts struck and not yet sounded, and a check requires a chord's bursts not to be the sum
of its notes' struck alone, which the burst's linearity makes them when unshifted.

The limiter check reads the heard pair against the pre-limit pair. Below the threshold they
differ by one gain, 0.8137: the headroom times the compressor's own makeup gain, which is not 1.
Mind the 288 samples of look-ahead at 48 kHz. A velocity-100 sine triad is a loud fixture:
today's Orbit already limits it at Ring 55 (1.5 dB at Colour 50) and brings it to the
threshold elsewhere. So the onset the 2 dB rule allows moves the limiter there: Ring 55,
Colour 50, from 1.5 to 1.9 dB (2.3 with every burst in step). The check prints those numbers rather than holding them. It
holds the same triad at velocity 70, where the limiter never acts, Mallet or not. A known
limitation: the Mallet makes a chord that is already at the limiter's threshold limit harder.

Mono and Dyad strike at each start of the amp envelope's attack (`Mseg::starts`, a counter that a
reset leaves alone). That is the legato rule itself, so a legato note is not struck and Retrigger,
which restrikes the envelopes, strikes it. A dyad's second note did read as a strike in the first
check. It was the static trim's difference moving with the louder pair. So the burst is read
against a copy that strikes nothing but trims the same (`core/tests/pieces/orbitmallet.py`). And
a setup's `midiRetrig` is a flag: `1` was read as off. Mono's strike was first a quarter turn on
from the lower note, as a Poly voice is read; but a Poly voice's burst follows the voice's own
phase, whatever the Phase, and struck from silence Mono's burst read against Poly's at -0.13
with the turn and 0.78 without (a sample or so apart). It follows the note's own phase.

The Mallet was the first field an instance gained after version 17, and the merge with R3 showed
where such a field goes. Built before R3 landed, it had been added to the rack's two frozen maps -
`RACK_BINDINGS` on the page and `kRackRenames16` in the core, the 16 -> 17 pass's names, which
`core_tests.py` holds to 143 fields - and to `kRackControlRenames`, the plugin's old control names,
held to 84. None of them is the Mallet's: no code before 17 had it, and its control was never
named otherwise. But the same maps are also how the face reads an instance's fields
(`faceSetupOf`, `RACK_FACE_NAMES`, `faceRows`, the snapshot), so taking it out alone leaves the
face unable to read or write it. The maps are now two on each side: the frozen one, which the pass
reads alone, and the fields born since (`RACK_BINDINGS_SINCE`, `kRackFaceSince`), which the face
reads with it (`RACK_FACE_BINDINGS`, `forFaceRenames`). A new instance field goes in the second.
Two things follow. A setup written in today's names but stamped 16, as the pieces' bank is, must
name a post-17 field as the instance's (`pl1.orbitMallet`): its flat name is renamed by nothing,
and the face drops today's names in a 17 setup, so it would play at nought. And `racktest.py` now
sends the Mallet round a setup code and requires it stored as `pl1.orbitMallet`; with the field
left out of the face's map it is stored flat, which the check reads red.

## The free rack's R3: any module anywhere under the Plane (2 Dec)

Every module's handle but the Plane's drags it, or its arrow keys move it, anywhere under the
Planes, which are pinned at the top (decision 9 of `web/docs/free-rack.md`); the Reverb moves
too, and a module after it says *after the reverb: shapes its cloud* on its line. The order is
the setup's `rack`, written through a hidden text box, `#rack`, which replaced the menu of six
(`#fxOrder`). Nothing saved plays differently and no recording moved. What a future reader would
otherwise find again:

- **The document hears a change before the control does.** `hostControl` listens for `change` on
  the document in the capture phase, so it sends the box's text to the instrument before the
  box's own listener has read it by the `["rack"]` rule. The page cannot normalise what the
  instrument is sent; the instrument reads the text by the same rule itself (`rackMove`), and
  keeps its hand on the box as the rack it made, not the text it was sent. The first smoke run
  kept a refused text as the hand, and a project saved then would have reopened in today's order
  while it played another (`pieces/rackorder.py` holds the hand, with the text as sent as its null).
- **The box takes only an order of what the rack holds.** Which instances there are is R4's Add
  and Delete, which have to tell the matrix as well (`matrix.setRack`, made only when a setup is
  restored), so a text naming another set is refused, on the page (`rackMoveOf`) and in the core,
  and the rack stays as it was. A Plane named lower is read pinned back, as a code's is.
- **The stages chained are the order's own reference.** `tools/rack_order_cpp.cpp` runs a pair
  through the rack and through seven racks of one module each, chained in the same order, sample
  by sample: since each stage keeps its own state and reads only its input, the two are equal to
  the bit for every one of the 720 orders, which no table of expected hashes could have said. The
  null is a rack that runs its places in a fixed order whatever its list says: it parts from the
  chain by 0.115 and hears one order where there are 720.
- **A null has to be able to move the answer it is a null for.** The first null for Add's places
  ranked the Reverb with the phaser, chorus and delay and asked where a second Reverb goes - at
  the end either way, so it read the same as the real rule. A delay added to today's rack is what
  that mutant moves (after the Reverb, where the rule puts it before).
- **Two linear, still modules commute, so swapping them is no fixture.** The shell test's first
  version moved the Reverb above a delay and listened for the change: the box, the state and the
  hand all said the new order, and a held tone's bands moved -67 dB, as much as reading it twice.
  A delay and a reverb are both linear and time-invariant, so either order is the same sound. Ask
  what the swap leaves alone before choosing what to swap: Space turned and widened before and
  after a reverb whose two tails differ (Spread) is -10 dB (measured through the core first); a
  Phosphor delay, which is not linear, against a reverb only -51. Order checks that compare to the
  bit (rackorder.py, racktest.py) have a fold and a twist in the chain and see any order anyway.
- **A drag aimed at a module that is moving lands somewhere else.** The modules make room under
  the pointer as it goes, so aiming at Space's top while dragging the Reverb up put it after the
  EQ. Aim at the Plane: the drag is held under it, and that is the place wanted.
- **A load clears the instrument's hands.** Reading the state for the rack's hand after a saved
  sound was loaded found none; read it straight after the move.
- **`kit.render` splits a reading on white space**, so a reading that holds a rack's text (`rack`,
  added to `render_cpp`) is read raw (`rackorder.py`'s `read_rack`).
- **One mutant is equivalent, and says why the clamp is there twice.** `rackMoved` holds a module
  under the Planes, and so does the box's read (`rackEntriesOf` pins them); either alone keeps the
  arrow keys from putting Space above the Plane. The drag's own clamp (`fxDragTo`) is not
  equivalent: without it the modules would show the Reverb above the Plane mid-drag, which
  racktest sees.

## The Picture's Memory leaves the Plane alone (2 Dec)

The owner's decision: Memory pushes nothing on the Plane. `kStageBundles` had Memory on the
Plane's old Twist at 0.3, so every sound with a Picture amount ran the twist stage, oversampled
and 31 samples late, and since the Plane's types (1 Dec) in every type. The row went; Memory
keeps the right channel's phase and the phaser. `core/tests/pieces/memoryplane.py` holds it.
What was not obvious:

- **A Breathing sound is still 31 samples late, not nought.** Glow's push on the fold switches
  the voice's shaper in, which is oversampled too, so the stages a host is told went from 62 to
  31, not to nought, and a check that a Breathing preset is "as early as the base" fails on a
  core that is right. The piece compares each preset with itself at a Picture of nought with a
  routing on the fold alone - the shaper and nothing of the Plane's - and its null is the base
  with a routing on the twist's slot as well, 31 samples later.
- **The twist's slot stays every type's.** A routing on it is the player's, and an older setup
  that routes it plays as it did in any type; only the Picture's push went.
- **The page keeps the Plane in `FX_CONTROLS_PICTURED`.** The tag by each module's switch is read
  from the bundles, so the Plane now says "Picture ·" alone, as the chorus does, without a line
  of the page changing to say so.

## The free rack's R4: Add, Duplicate, Delete and the scroll (3 Dec)

What it is, and the decisions taken where the design left a choice, are in
`docs/free-rack.md`, "R4, as built". What was learned on the way:

- **Make the first-made of a type answer to today's names, and nothing else had to learn.**
  Giving every instance its own state would have meant teaching each of the page's and the
  core's callers of `echo`, `delayMix` and `gen.echo` which instance it meant. Keying "the type's" state to its first-made
  (the lowest number) and moving state across when it is deleted kept every older code path,
  and a rack of one of each the same to the bit, since that is what R1 to R3 already were.
- **An extra's controls are reached through one context switch** (`withInstance`), which swaps
  its state into the type's own, its `el` aliases and its links, runs the type's own code and
  swaps back. A listener wired by id reached only the first module; every listener on a rack
  control goes through `rackListen`, which wires each module of the type as it is made.
- **The matrix compiles at the next block unless told.** `block_alloc_cpp rackedit` first read
  750 bytes a block after an edit: the routings re-resolved for the new slots inside the audio
  thread. The edit now compiles them where it is handed over (`Matrix::compileNow`).
- **A ceiling test that fits by accident proves nothing.** The first fixture for "past the
  ceiling plays nothing" used four delays, which fit (three further at 168 of 175): it compared
  a rack with itself. Work the fixture out from the costs first; five delays are past it.
- **A suite's fixed selectors met a list that is not the group.** The rack's modules moved into
  `#rackList` (so the list scrolls and its head does not), and four suites that read
  `#rackGroup > .fx-module` found none and passed or failed for the wrong reason; they read
  `#rackList > .fx-module` now.
- **`fxControl` throws for a type the rack holds none of.** Since R4 a rack without Space has
  no Space module on the face, where until R3 the face kept every type's markup; a check that
  read Space's knob off a rack without one now fails loudly, as it should.
- **A list that scrolls inside a wrapping row does not, unless the row is one line.** The bench
  body is a wrapping flex row whose lines pack at its top, so a line is as tall as its content and
  the rack's column grew past the tab, carrying the list with it (sixteen modules: the body 159 to
  309 px over and the list never scrolling). On the Space & Memory tab the body is one line
  (`is-rack`: `flex-wrap: nowrap`, the column `max-height: 100%`) and the list has the scroll.
- **The compact face's rule gives every section a bottom margin, the rack's too**, and it outranks
  a rule of three classes written earlier; the rack, alone in its column, gives it to the list.
- **fitRack allowed a pixel the rule does not.** It folded only past `clientHeight + 1`, which was
  harmless while it measured the body; on the list a third of a pixel over at 960x600 (90 per
  cent) shows a scroll, so it folds at any overflow now.
- **A null that moves an element by a transform moves the scroll with it.** A module set two
  pixels lower by `translateY` grew the list's scrollable area by the same, and scrolled to the end
  it was whole in view, so the null could not see an unreachable module. The null reads the same line with the
  list at its top instead.

## The free rack's R5: up to four Planes, each on each note (3 Dec)

What it is, and the decisions taken where the design left a choice, are in
`docs/free-rack.md`, "R5, as built". What was learned on the way:

- **Prove a further module is the first by playing one in the other's place.** The engine has two
  paths for one Plane: the first's in fields on the voice and the rack, and a further one's in
  sets taken from spares. The check that holds them together is a rack with the first at rest
  and a second set to a type against the first set to it, to the bit, type by type
  (`pieces/noteplanes.py`). It found the one real difference at once: a Mallet that never struck.
- **Move state with the order, never at a block's start.** The further Planes' states follow their
  Planes when one changes unit (`planesFollow`). Asked at each block's start, it compared the
  units with what it had last seen and, on the first block after a load, emptied the sets of
  voices born between the load and that block: their Mallets never struck. It runs where the
  order is set now, which is also where anything moved by a deletion is.
- **A further Orbit has to hear what the first's hears.** The first Orbit rings the voice read at
  its full quarter turn, whatever the Width; a chain would naturally hand a further one the pair
  as heard, which at the default Width of 50 is another sound. A further Orbit reads the full
  quarter turn while no Plane before it has acted on the note, so a lone Orbit sounds the same in
  any place, and the pair as made after one has.
- **A carried control is not the module's to forget.** The first Plane carries the screen's Turn
  row (`data-carry`); deleting the first with another left dropped that row's `el` entries, and
  the screen's `rotate` inside it, so the next panel write threw. A module taken away keeps in
  `el` whatever it carries and everything inside it.
- **A load can change which Plane is first.** Restore writes the first-made's panel before the
  rack is laid out, through `el["pl1-..."]`, which then still named the old first's controls; the
  Planes' panels are written again once the rack is laid, as the echo modules' already were.
- **A mutation anchor is a contract.** `pieces/rackedit.py` breaks the governor's term by replacing
  one exact line; adding the further Planes' pass costs to the end of that line would have left
  the mutant unbuildable and its null unrun. They go before it, and the line stays as it was.

## Three checks that failed now and then, and none of them by time alone (3 Dec)

Each was believed to be a check racing a busy machine. One was, in a way nobody expected; one
was not about time at all; and the third never reproduced, so its fix closes a window rather
than mends a seen fault.

- **A MIDI clock stamped by the test's own late timer.** `clocktest.py` sent thirty ticks at
  120 BPM from a loop that waited for each one's moment and stamped it `performance.now()` as it
  woke. A real port stamps each message `event.timeStamp`, when it arrived, however late the page
  gets round to handling it. The loop did not: one timer 45 ms late stamped the late tick and the
  ticks queued behind it on the same moment, and the clock, which takes the tempo end to end over
  the last 25 ticks (`Clock::tick`), read the span 45 ms short. It failed 2 runs in 20 beside two
  heavy suites, with readings from 109 to 132 BPM, and each reading matched the tempo of the stamps
  the test had handed in to within 1.6 BPM. So the instrument read its input faithfully, and the
  input was wrong. The clock does not run fast after a late timer. It times each tick by its
  stamp, and a byte handled late keeps its honest time. Each tick is now stamped with the moment
  it was due, and is still handed over whenever the loop wakes, late or not: 0 in 20 under the
  same load, reading 119.97 to 121.56. The bound is unchanged. Its null, stamps spaced for 150,
  reads 150 and goes red. The general rule: **a stand-in for a device must stamp as the device
  does.** A timestamp taken when the page got round to it measures the page.
- **Two figures that were sometimes one.** `enlargetest.py`'s "Both draws both" counts pixels of
  each hand's ink on one frame of a split, and once found 9 of A's against about 1200. Sampling
  every frame for two seconds showed what neither load nor CPU throttling had: alone and idle,
  about one frame in ten had A at 0 to 30 pixels, while each of those frames handed `drawXY`
  A's lanes at full size. Both hands played an equal fifth at one level (48+55, 72+79), so both
  drew the same 3:2 figure, each drifting through its shapes as the tempered fifth beats. Whenever
  their phases met, B's figure (drawn second, and thick with its many cycles in the window) lay
  exactly over A's. The upper hand plays a major third now (72+76), a 5:4 figure that can cross
  the fifth's but never cover it: A's fewest pixels on any frame went from 0 to 474 over 360
  frames, against the unchanged bound of 200. Twenty runs of each suite under load, the old and
  the new alternating: the old failed 3 (A's ink at 0, 0 and 125), the new none. This is the rule under "Fixtures have to be able to
  show the effect" in CLAUDE.md, from the other side: **two things to be told apart on one screen
  must not be able to become the same picture.** And a reading of one frame is worth sampling
  over many, once, to see how it varies, before blaming the machine for it.
- **A null that waited for nothing.** `webkittest.py` added a 3000 px block to the Bench and
  read whether anything was over 100 ms later, to prove its no-scroll measure can read more than
  nought. It read nought once. Twenty runs under load (sixty readings, each with the block's place,
  its height, the body's sizes and the number of deals during the wait) never repeated it: the
  block was always in the body at 3000 px and nothing re-dealt the body. `over()` reads
  `scrollHeight`, which lays the page out on the spot, so the wait bought nothing. All it did was
  leave 100 ms for something else to change the body, and the page has such things
  (`benchOverflowed` and the window's resize timer both call `layoutBenchBody`, which empties the
  body). The overflow observer answers a resize of the body, and WebKitGTK's overlay scrollbars
  resize nothing, so it never fired in the runs above, even with the wait made 300 ms. The block is now read in the task that adds it, with nothing to wait for and
  so no timeout, and a new check holds that it was in the body at its full height when read, with
  the body's sizes in the detail. If it reads nought again, the detail will say which. The block
  taken out before the read turns both red. The general rule: **if the reading forces the layout
  it needs, do not wait for it; a wait is only a window for something else to happen.**

## Scan String built: placing a knob open loop does not place what the loop does (4 Dec)

Scan String (`core/include/scope/scanstring.h`, `web/docs/scan-string.md`) went in as round 3's law (f),
Drift, on two knobs, String and Pace. Three things a future reader would otherwise find again:

- **An even placement in the tables is not an even placement in the sound.** Round 2's method places a
  knob so that each twentieth moves a sound's tables the same distance, open loop, on its own recorded
  readings. On String's path the pull slowing from 60 Hz to Pace's rate is about two thirds of that
  distance, so placed that way the first two thirds of the knob are a firm lag, stiller than today,
  and the drift the owner asked for lives in the top third - closed loop, motion while held only rose
  over today's from about 60 (`web/docs/listening/scan-string/round4/travel4.py`). Each leg is now
  placed by the method within its own share of the knob, and the first leg is given half. Half is as
  short as it goes with every step still within 8 dB of the smallest, the bound the evenness was built
  to; 45% with a looser first leg reached 9 to 11 dB. So the bound and the owner's wish pull against
  each other, and the build sits on the bound. The general rule: **a placement measured open loop
  spaces what the tables see, not what the loop does with them; measure the closed loop too before
  saying where on a knob something happens.**
- **A knob on a step of one cannot be nudged a ten-thousandth.** The study's realisations moved its
  knob by 1e-4 to send the closed loop down another path. A setup's `scanString` is held to its
  slider's step, so 50.0001 is 50: the round-4 rig and the core's piece start the phrase a few
  milliseconds later instead (`NUDGES`), which the loop takes as another path just the same.
- **One realisation of a closed loop chooses nothing.** Pace's default was to be whichever Pace best
  matched round 3's (f) at full. With three realisations the distance from (f) went 4.4, 9.5, 7.7, 4.8
  and 6.5 across Pace 34 to 54, non-monotone; with six, Pace 44 and 49 tied at 4.2 and 44 is (f)'s own
  endpoint. Average enough renders that the loop's own wander is smaller than what is being chosen.
- **A string at rest cannot show what the dark does to it.** The check that a silence holds the string
  (it is not stepped on a dark reading, and its velocity is set to nought) passed a core whose dark
  kept the velocity, and one whose dark was never called. Its fixture seeded the string on one steady
  reading, and a string seeded at rest on a reading it keeps reading never moves, so there was no
  velocity to keep or lose. It swings between two readings now before the dark comes, and the check
  reads its velocity as well as its shape. Five more of the eighteen mutants survived the first
  pass the same way, each because nothing looked where it acted. The calm above 1.5 Hz is one: at
  Pace's default the slow pull keeps every strong mode under 1.5 Hz anyway, so the tremolo check is
  run at Pace's fast end too. Another is the wander: the spread alone met every bound, so the rate is
  now read directly. This is CLAUDE.md's "fixtures have to be able to show the effect" for state: **before trusting a check on
  what a step does to a moving thing, make sure the thing is moving.**

## The governor costs the rack by what it does (4 Dec)

Until today the governor costed the first-made module of each type as one lump of 5.3
a pass while any of them ran. R4 had measured one of each at about 90 a pass and left
the lump for the owner to hear; on 4 Dec the owner asked for it, after a heavy rack in
Logic dropped out. The terms are in `core/include/scope/rack_places.h`, with how each
was measured. Things a future reader would otherwise find again:

- **The rack's costs do not add.** Each type timed alone summed to 95 a pass; all six
  together were 48.8. The difference is a running cost the rack pays once while any
  module but a Plane runs. The singles and the six agree on it exactly (95 is six of
  it plus the shares, 48.8 is one of it plus the shares), so R4's single-module
  timings, used as each module's cost, counted it once per module.
- **Two hands are not twice one hand.** A module does part of its work once per rack
  per sample (`Rack::tick`: the phaser's two coefficients, the chorus's sine) and part
  once per pair (`Rack::step`). Two hands double only the pairs, so the governor asks
  ticks once per rack (drawn and heard) and steps once per pass. Costed per pass,
  every effect on in two hands asked 356 for a rack that measured 317, and the
  governor let go of 23 of 24 notes it didn't need to.
- **A further module is dearer than its type's share**, and a further reverb in two
  hands costs about four times its first's pair work (its networks, four pairs of
  them per reverb, most likely crowding the cache). Further modules have their own
  two tables.
- **`budget_cpp` never warmed the rack's store** until today, so a further module
  passed its pair straight through while the governor still costed it: any timing of
  further modules read nothing of them (168 measured for a heavy rack that is 305).
  `Rig::restore` warms it now, as the plugin's message thread does.
- **The budget reading is what the governor asks after it has stepped down.** An
  exact-sum check has to stay far under 350: rack.py's `FIG` asks 327 on three notes,
  so adding the upper hand's ticks made it give a voice back and the sum read
  unchanged. rackedit's sums play one note.
- **`chord()` in budget.py stops at eight notes.** A sweep to twelve needs its own
  chord, or "twelve" is eight.
- **A setup code's `.b` field alone did not make a hand's module its own** in
  `budget_cpp` or `render_cpp` (`dl1.mix.b`, or `bDelayMix` in today's names, with the
  layers on); pressing the link (`editHandB`, `dl1-link`) did. Not chased further.
- **One timing is not a measure.** On 4 Dec the owner's setup at one copy a hand read 276 against the
  governor's 343, and was reported as an over-ask; three later runs, eleven rounds each, read 328 to 337,
  and two and three copies 382 against 375. A single run's median moved by a fifth here. Before calling a
  term dear or cheap, time it again, and time the counts either side of it.
- **The ceiling (5 Dec) is what one of each leaves.** One of each at the worst passes asks 208, so the
  further modules' ceiling went from 175 to 132, leaving a plain note in each hand room under 350.
- **The timing checks move with this VM.** Of three runs of budget.py on 4 Dec, one
  read `space2` at 1.61 against a bound of 1.6, with that run's other one-hand cases at
  half and two-hand cases at twice their usual figures; the other two read 0.85.

## Load into a hand, the eye, and a preset over a bed (7 Dec)

The lead-over-bed study's options 1 and 2 and its preset (`web/docs/lead-over-bed.md`, the
owner's decisions of 7 Dec): *Load into Lower* and *Load into Upper* in the preset browser,
an eye after each hand's speaker in the header, and *Felt piano over the bed* under
Breathing, the bank's first Layer. `intotest.py` holds the first two. Things a future reader
would otherwise find again:

- **A rack module's `.b` fields are read only while `bPlane` is on**, in the page and the
  core alike, and nothing says so when they are not: the section loads linked and the hand
  plays the module as the other hand has it. The study found it in its first render; 4 Dec's
  entry above met it in `budget_cpp` and `render_cpp` and did not chase it; and *Bass under
  the felt piano* had shipped with it since 30 Nov - its piano's chorus and EQ named and never
  read. `presettest.py`'s check that every field a preset names comes back out of its setup
  let it off, because it excused any B field whose section loaded linked, which is exactly
  what an unread field does. It now excuses one only where A's value is the one it named,
  and its null is a two-hand preset with `bPlane` taken out. Anything that writes twins
  itself must set `bPlane`; *Load into* does.
- **Read a sound's values by loading it, not by reading its text.** A preset is a partial
  setup over the defaults, and what a field it leaves out comes to is restore's to say (the
  drawn envelope's shape from its knobs is the one that bites: a twin written from the text
  would carry the bed's shape under the piano's times). `loadPresetInto` restores the sound
  quietly, reads the face back, and restores the merged setup, inside one `hostQuietly`; the
  instrument hears only the last. What restore forgets in passing - the rack's switches' kept
  Mix (`fxKept`) and the eyes' kept values - is put back for the hand not loaded.
- **The face's one-hand fields have one table now**, `HAND_FIELD_PAIRS`: the voice's twins
  (`LAYER_KEYS`, with `envAttack` and the three others under their setup names `atk`...),
  the Picture's (`HAND_SECTIONS.picture`) and every `["twin"]` rule in `FACE_FIELDS`. A
  field given a twin in any of those is carried by *Load into* without a change here, and
  `presettest.py` reads it to know a twin's lower field.
- **Writing one hand on a shared section has to open its link first.** Written through the
  control while the Picture is linked, Scan goes to nought in both hands (the eye's null in
  `intotest.py`). The eye opens the link the way a hand does, by pressing it, so the plugin's
  core hears the same press; then puts the face on the hand and back as *Copy to the other
  hand* does, every step a click or a slider the instrument already takes.
- **The info line follows the last control written, a synthetic event included.** The eye's
  press wrote two sliders, and until the eye had words of its own the line ended on the
  Picture amount, its hand badge and all; with the eye in `what-each-control-says.md` the
  click's own `sayInfo` (on the next frame) says the eye. A control that writes others has to
  have its own words, or the line describes what it wrote.
- **"Nothing moves" has to let a reading change its own box.** Scan's reading is centred,
  so "48%" to "off" moves its left edge by four pixels, as turning the knob to nought by hand
  does. `intotest.py` holds every other element with an id to half a pixel, and lets an
  element whose words changed change its own box; its null widens one eye by six pixels.
- **The limiter reads 0.68 dB on any quiet sound.** On a four-note chord at velocity 110 its
  most reduction is -0.68 dB for Slow pad, Tidal glass and the layered pair at any level
  under about 30 and 37: it is a floor, not headroom left. The layered preset is set to
  reach it (28 and 35, the owner's 40 and 50 in ratio); at 40 and 50 it read -2.3 dB.
- **A Breathing preset breathes with its picture at work** (`memoryplane.py` requires every
  one to have a Picture amount above nought). The owner's bed moved by Scan alone at nought;
  the owner's answer was that the bed was a starter, so it ships at 80. Choose the amount on
  the bed's own pair (lanes 0 and 1), not on honestytest's sum: on the sum Scan and Space's
  swing swamp it, and frame-by-frame distances between two amounts read 0.7 at any amount
  above nought, which is the read figure drifting apart, not the push. The average spectrum
  over a held chord, measured from Picture 10 so the shaper switching on is not counted,
  moved 0.013 at 70 and 0.034 at 80.
- **A Picture amount on one hand changes the other's level.** With the bed's Picture above
  nought the piano, which reads nothing and takes no push, is 1.2 dB quieter, the same at 10
  as at 100, and the same with the bed silent; a routing on the fold at a thousandth does it
  too. It is the voice's shaper switching in, and it reached both hands. Fixed on 8 Dec (the
  playing fixes, below): each route says which hands it can reach, and `handshaper.py` holds
  the upper hand the same to the bit at the lower's Picture 0, 10 and 100.
- **The browser's preview column is 300 px**, so *Load into* is a quiet line beside *Load*
  ("or into Lower Upper", the footer's link style), which keeps *Load* the one strong button
  and wraps under it rather than past the column's edge where the words are longer.

## Scan String on one knob: what a knob's checks were holding besides the knob (7 Dec)

The owner took Pace off the face after round 4 (`web/docs/scan-string.md`, *One knob*): the law is String
with the pull fixed where Pace 44 stood. Three things found on the way:

- **A constant that replaces a knob is the double the knob gave, written out.** `0.25 * pow(4.8, 0.44)`
  computed in a struct's initialiser may be folded at compile time to a different last bit than the
  runtime `pow` gave, and the wasm's `pow` may differ again. `ScanStringLaw::pull` is the native core's
  value to seventeen digits, and the proof is a digest: testing's two-knob core at Pace 44 and today's
  core render Crossed hands at String 100 to the same bytes (`cc2a2ef2a7...`).
- **Taking a knob's checks out can take out a check of something else.** The tremolo check ran at Pace
  100 because the calm above 1.5 Hz only acts there (the 4 Dec mutation pass); with Pace gone nothing
  closed loop can see the calm, and a core without it would have passed everything left. It is held now
  by its own number (`pieces/scanstring.py`'s `calm`: at String 10 and 20 a turned reading is not
  overshot; without the calm, by 1 to 3 per cent). Before deleting a check, ask what its null was
  proving.
- **A check that something is gone has to do what would carry it.** "No Pace is ever sent" passed on
  testing's page, where Pace was very much there, because the test never turned it. It turns every
  range in What Scan reads now and reads what the instrument heard, which is red on the old page.
  `scanstringtest.py` was run against testing's page (`SCOPE_PAGE`) and every Pace check went red.

## Three playing bugs: velocity steps in Dyad and Mono, a latch under the pedal, one hand's Picture in the other (7 Dec)

The owner's: clicks in Dyad and Mono on Harmonic tone and Round bass but not in Poly; a key held by the
sustain pedal that could not be struck again; and, from the layering study, the upper hand 1.2 dB quieter
whenever the lower hand's Picture was above nought. Things a future reader would otherwise find again:

- **A check played at one velocity cannot hear a fault of velocity.** Every passage in `clicks.py` was
  struck at 100, and Dyad's and Mono's one envelope stepped its level by the change of velocity on every
  note struck over a running envelope (`Mseg::gate`, a release or a Retrigger). At a player's velocities
  (`PLAYED`) the plain sine clicked 384 times in Dyad on the old core. Poly never did because each voice
  starts from nought. When a fault is "in one mode and not another", look for what the other mode starts
  afresh.
- **Two ways of smoothing the step clicked in their own ways.** Carrying the level into the new scale
  left a softer note over the new peak, and its 2 ms attack brought it down: a click. Gliding the scale
  while the attack restarted made a softer Retrigger rise for 2 ms and fall for 10, a bump. What holds:
  under the new peak the attack climbs from the level heard; over it the envelope stands at the peak and
  the scale glides down (`kVelocityGlideMs`). One velocity is untouched to the bit.
- **The band under the cut is where a bass clicks, and where its notes start.** `low_clicks` reads 4 to
  15 kHz, where Round bass's velocity steps were twice as loud as above 15 kHz; below 4 kHz a bass's own
  harmonics and its filter opening are the band. A fast attack's start reads there too (Plucked wire's
  1 ms, 0.0109 in Poly), so the bank is held to Poly on the same passages - the owner's own reference -
  and only the two sounds named to a fixed bound.
- **A routed FM index barks in Dyad and Mono at every note.** Bass under the felt piano's key and
  Envelope card routes read 0.0031 in the low band at a change of velocity (0.0008 with either alone):
  the route steps the index of a voice that is still sounding, the Tine pianos' bark at a chord. It is
  the held routes' walk, not the envelope, and is left as it was; the check holds such a sound with its
  FM routes out and prints the figure with them. (Rounded since 8 Dec: the next section.)
- **A note is its key and its strike, not its pitch.** Under the pedal a key comes up and its note stays,
  so a key struck again was the pitch already held, in the keyboard (`applyNotesTo`) and in the voices
  (`reconcileVoices`). `Held::strike` counts each key's strikes; Poly strikes the same voice's envelopes
  again (`Mseg::restrike`) and its Mallet, Dyad and Mono strike theirs whatever Retrigger says. A second
  voice beside the first was tried first: in step with it, a sustained sound doubled for its release.
- **A stage switched in for "any route" is switched in for both hands.** The voice's shaper came in on
  any route to the drive or the fold, and the Picture's Memory pushes the fold, so one hand's Picture
  ran the other's shaper at nought - not the identity, since it is oversampled. Each route says which
  hands it can reach (`Route::reachA`, `reachB`), from its depths before the fade, and from the loop's
  parts each block because a move of the Picture amount rewrites them in place. `handshaper.py`.

## Clicks on a sounding voice, under 4 kHz and outside any band (8 Dec)

The owner, after the velocity's glide: "Round bass still makes a click, so does Harmonic tone and probably
others, once again still not on poly." `strikeover.py` (the core's pieces) is the check; what it found:

- **A band can miss a click that is not a burst of energy.** clicks.py reads 4 to 15 kHz and over 15 kHz,
  and a cutoff stepping on a sounding bass, a corner in its level or a pitch sliding through a fold is none
  of those. The measure that found them asks of each sample whether the sound on either side explains it:
  an order-32 predictor fitted on the 40 ms before and one on the 40 ms after, and a click where both miss
  (`both_ways`, `isolated`). A note starting beside another is explained by what follows; a step, a corner
  or a burst by neither. It was proved against the shipped core first - Round bass and Harmonic tone red,
  nine of the bank in all - and its null is that core rebuilt from the fixes taken out, which renders
  81fc882 to the bit (74 runs compared).
- **Hold Mono and Dyad to Poly's own figure, not to a number.** A fold's turning points and a saw's edge
  read on this measure in every mode, so a fixed bound fails good sounds; the rule is that the loudest
  isolated moment in Mono or Dyad is no louder than the loudest moment of any kind Poly makes on the same
  passage, which is the owner's reference.
- **What stepped, each with its null:** a 0 ms filter attack took the cutoff to its peak in one sample at
  the voice's full level (Round bass 0.0114 against Poly's 0.0018), and an attack begun over a release
  turned the level's slope in one sample, which a fold makes loud; both are smoothed where the envelope is
  read (`StrikeSmooth`, 4 ms), never inside it, so mseg.py's to-the-bit law stands. A leap past an octave
  slid 2 ms through the fold (Harmonic tone 0.131 against 0.042): now crossfaded beside the old note, with a
  keytracked cutoff carried across and the handover a smooth step, since a cutoff landing at once and a
  straight line's corners each read on their own. The held routes' walk had a corner at each end (the FM
  bark above): it is a smooth step over the block now, not a line. A 1 ms one-pole after the line was
  tried first and read as well, but it never arrived - a block on, a fold still put the sound 0.13 from the
  step's, where core_tests.py wants it to a millionth - and a smooth step lands where the line did. The
  dyad's upper slots stopped 2.7 ms after their note inside a resonant filter's ring. An LFO begun on each
  note jumped, in Poly too. And a lone note's leap is a crossfade on both lanes: its right faded on the
  equal-power curve while the heard right, the lower note turned, followed the handover's, so the figure
  was heard apart from its picture for 30 ms (core_tests.py's dyad-drawn); it is on the handover's line now.
- **A change that fixes one measure can trip another by a hair.** A 3 ms strike moved Round bass's bite,
  played detached in leaps in Dyad, from 0.0036 set aside as slow to 0.0030 counted as fast in clicks.py's
  low band, whose bound is 0.003; 1.5, 2, 4, 5 and 6 ms were clean, so it is 4. Run the old click suite
  after a smoothing change, not only the new one.
- **Left:** in the old library (every seventh sound), Acid's leaps through a resonance of 85, Plucked
  harmonograph's and Dub echo's are still over Poly's figure, as they were before, and smaller than they
  were but for Acid, where the crossfade's two saws in the resonance read as the slide did.

## A rotary speaker's study: the pair is a figure, and a mono test that averages (8 Dec)

`web/docs/rotary-speaker.md` and `web/docs/listening/rotary/`, a prototype only. Two things it found
that apply beyond it:

- **The instrument's heard pair does not sum to mono cleanly, by design.** It draws a figure, so its
  channels differ in phase: summed, the bank's sounds lose 6 to 10 dB in their worst third of an octave
  (the Drawbar organ's chord 10.4, Slow pad 7.9, Felt piano 8.2) and 0.7 to 1.4 LU. A module that
  sums its input, as a Leslie's single input does, colours every sound and flattens every figure into
  a line before it does anything. The prototype runs a cabinet a channel on one pair of rotors
  instead. Any future module that wants "the mono signal" should measure this first.
- **A mono test averaged over seconds and thirds of an octave misses a comb that moves.** The
  research's test (the worst band of (L + R) / 2 over 10 s) passed a spaced pair at 1.24 dB that,
  read every 85 ms, loses 2.78 dB at its 95th percentile. `measures.py`'s `windowed` reads both.


## The Rotary built: a type that is not today's, and a destination born after 17 (8 Dec)

`web/docs/rotary-speaker.md` (*As built*). Three things the next new rack type will meet:

- **`kRackPlaces` meant two things.** Arrays sized by it are "one per type"; a few loops and defaults
  over it meant "the rack a new sound starts with" (the Rack's first order, the brain's `rackCount`, the
  matrix's default instances). With a type that is not a default module those split: `kRackToday` is
  the second. And an array sized by `kRackPlaces` with seven initialisers compiles silently with an
  eighth of nought, which for `kSectionOfPlace` is the generator's section: every such table was edited
  by hand, not left to the compiler.
- **A first-made module's destination has a face name, and the map of them is frozen.** The face's
  rows say `gen.echo`, which `RACK_DEST_RENAMES` turns into `fx.dl1.mix`; that map is what the 16 -> 17
  pass reads, so a new name may not enter it. `RACK_DEST_SINCE` (and the core's `kRackDestSince`) is
  the one beside it, read by the face, the snapshot and the instrument's routings, never by the pass.
- **Readings appended to the instrument's must be appended on both paths and the LFOs' count
  adjusted.** `brainReadingsFrom` works the LFOs' levels out as what is left of the packet, so anything
  after them changes that subtraction, and the worklet's copy of the function needs every constant it
  names bound into its module (`generatorModuleSource`).
- **A new type is not one of each by right without checking the ceiling's arithmetic.** The ceiling
  (132, `kRackCeiling`) is what one of each of the seven leaves of the 350 at the worst passes with a
  plain note a hand. An eighth by right asked 260 there, 389 with the notes, and the governor stepped
  a copy down under the reading, so the check of the governor's terms read 4.5 short rather than red
  for the right reason. The Rotary is charged its further share wherever it stands
  (`rackByRight`, the page's `rackByRightOf`; the owner's call, 8 Dec, over a ceiling of 81).

## A note from silence in Dyad and Mono, through a fold (9 Dec)

The owner, on Harmonic tone as loaded: every note struck after a gap clicked in Dyad (and Mono); in a fast
run only the first did; Poly and Picture nought did not; the Delay repeated it. `fromsilence.py` (the core's
pieces) is the check. What it found:

- **A fix in one place can open a step in another it never touched.** 2 Dec's lone-note fix starts a note
  from silence at phase nought (`reswing`). Dyad's and Mono's shapers come *before* the amp envelope, so they
  run on through the silence with the old phase in their history; the restart stepped their input, and the
  step came out the shaper's latency later (31 samples, 0.65 ms), when the envelope had opened, where Glow's
  push on the fold (a gain of about eight) made it a click. Poly never did it because its voices are born
  with their shaper run over their own past (24 Nov); now Dyad's and Mono's, drawn and heard, are run over
  the new wave's past at the first sample after a reswing (`runOverPast`, one helper for both). Before: 17
  clicks above 15 kHz on eleven gapped notes, the both-ways figure 0.80 against Poly's 0.010; after: none,
  and within a quarter of Poly's figure.
- **Every passage the click suites played was too fast to find it.** A sixteenth at 240 bpm takes over a
  sounding note, which keeps the phase running; only a note struck after the release has finished starts it
  again. Fixtures for an onset need gaps longer than the release, and a check that each note is struck from
  silence (the piece reads the voice alone in the 5 ms before each).
- **The both-ways measure cannot see a click in a note from silence when nothing comes before it.** On the
  voice alone it read the click 0.0008, under its floor, because the 40 ms before the onset are silence and
  predict nothing; after the rack the Delay's tail gives it a past and it read 0.80. So the piece counts the
  voice alone above 15 kHz and holds the taps after the rack to Poly's figure.
- **A loudest moment can be a channel's, and Poly turns a lone note the other way.** The top note's onset
  reads 0.0105 on Dyad's right and 0.0103 on Poly's right (0.0054 on its left), so the rule is Poly's by a
  quarter, as clicks.py's low band holds the bank, not Poly's to the bit.

## Keys held under a fast overlapping arpeggio, in Dyad (10 Dec)

The owner, on Harmonic tone as loaded, after 9 Dec's fix: G3 and D3 held, then D4, F#4, B4 and A4 played
round very fast, clicked. `heldunder.py` (the core's pieces) is the check. What it found:

- **Dyad's pair is the two most recent keys, so held keys are not the bass.** Over held keys, a top key struck
  before the last is let go makes the pair the last key and the new one; letting the last go makes it the held
  key and the new one again. The lower note leaps about an octave twice a note, and the old upper note
  becomes the new lower note. Played detached or exactly legato the pair is always the held key and the top.
  Fixtures for Dyad need overlap, not only speed.
- **A ratio of 1 was asked to mean "it was the lower note".** Whether the right's leaving note was an upper
  note, heard in the heard dyad's upper slots, was read off its ratio to the new lower note
  (`oldUpper_ = oldRatio_ != 1`). When the old upper note is the new lower note that ratio is 1, and the upper
  slots dropped the note at full level in one sample: 48 clicks heard on four seconds of the owner's
  passage, and 16 on the voice even at Picture nought, so the fold only made it louder. It is asked of the
  old dyad now (`was != 1`).
- **Exactly 1 depends on the rounding, so the click came and went by key.** Of the owner's four keys only
  F#4 over D4 (D4 an octave over D3) hit it; a chromatic line over D3 hit it once in 24 keys, and over D2
  never. A sweep over keys, not one passage, is what showed it was rounding rather than an interval. Any test
  of a float for equality with 1 as a stand-in for "which case is this" is worth looking at twice.
- Mono and Poly never take this path and are the same to the bit with the fix; so are Dyad's detached and
  legato passages, where the old upper note never becomes the lower one.

## Space's link never reached the instrument (10 Dec)

From Space's arrival (30 Nov) to 10 Dec its hand link, `sp1-link`, was missing from `HOST_CLICKS`, the
presses the face passes to the instrument. Every other section's link was there; the core knew this one
(`handSections`, bit 32) and would have answered it. Pressed with two hands, the face parted the hands and
the instrument did not, so a Space knob moved on one hand moved both in what was heard and drawn, and
linking again left the instrument on whatever the last hand set. Measured on the shipped page (two hands
split, Space's Width at nought for a diagonal, the upper hand's own Turn of 40): the face said the lower
hand was at nought, but the instrument turned it to 0.087 left over right where it should be 1. A setup
code, undo (`putBack`) and a project reopened each send or replay the whole setup, so they agreed again:
only a live press was lost. `layerplanetest.py` holds it, with the shipped page as its null.

- **A new module's link is two lists, not one.** The core's `handSections` and the page's `HAND_SECTIONS`
  were both written for Space, and `HOST_CLICKS` was not. The check now reads every `.hand-link` on the face
  against `HOST_CLICKS` (via `rackHostId`), so the next module's link fails it on the day it is added.
- **The core's tests cannot see this kind of gap.** Its hand runs hand a press straight to the core's
  `controlClick` and to the page's recorded handlers, never through the bridge between them, so a press the
  page never sends is invisible there. Only a test in the page that reads the instrument back (its
  `pluginHands`, its lanes) can find it.
- **The sweep that looked for others.** Every button on the face pressed once with two hands, flagging
  any press that moved the face's setup while the instrument heard nothing: besides `sp1-link`, only the
  page's own by design - the beam's inks (`beamInk`, `bInk`: the view, left out of `HOST_CONTROLS` with its
  reason), *Speakers get* (`fHear`, the page's own monitoring of a live input, which the core has no handler
  for), and `linkGenWave`, the Generator's second pill, kept out of sight. A first read flagged `drawPaint`
  too, which the instrument does take; the sweep had read it 250 ms after the press, before the worklet
  posted it.

## The clicks left from 7 to 9 Dec, measured (10 Dec)

The two items 7 Dec's session left: the bass FM band, and clicks in the old library (`library-p8f.json`)
in Mono and Dyad. Every one of the library's 267 sounds and the base was played in Mono, Dyad and Poly on
`strikeover.py`'s five passages and read three ways (both-ways, above 15 kHz, 4 to 15 kHz): 4,020 runs, about
15 minutes on four cores. What it found:

- **One fault, in the handover up** (`ratiohandover.py`): a key struck under a lone note in Dyad crossfaded
  the lone note out of the left from the right's phase, which is the left's to the bit until a route moves
  the ratio. Four runs of 4,020 (Pendulums bent by the light 0.97, Tumbling 0.41, Jitter 0.37, The fifth
  detunes itself 0.15, against Poly's 0.0023 to 0.0075); fixed, they read 0.0005 to 0.0007 at the keys
  struck, and the other 4,016 runs are the same to the bit. **Two values that are equal "by construction"
  stop being equal the moment anything is routed onto one of them;** grep for the substitution before
  trusting it.
- **The bass FM band was already rounded on 8 Dec.** Bass under the felt piano reads 0.0004 on the both-ways
  measure in Mono and Dyad (0.0057 on the straight walk), under Poly's 0.0016. Left: one millisecond of
  0.0033 in 4 to 15 kHz, over that band's bound of 0.003, on one legato note whose velocity falls from 96 to
  50 - the Key route moving the FM index over one block while the level the velocity also moves glides over
  10 ms. A walk of four blocks takes it away, but slows every held route on every sound, the bark's own
  Envelope route included, so it waits for the owner.
- **Leaps and lines with an interval in Mono, through the Picture's fold.** Sounds with a fixed interval
  (Ringing, the harmonograph family, Ping-pong) read two or three times Poly's figure (0.005 to 0.013) on
  Mono lines, 1.5 to 3 ms into each 2 ms slide of the pitch; at Picture nought they read nothing (0.0006),
  and the timebase and just intonation change nothing. It is the slide through a fold that 8 Dec crossfaded
  for leaps past an octave only. An equal-power crossfade eased at its ends was tried for the leaps and is
  no better (worse on Dyad's overlapping lines, being steeper in its middle).
- **What the library reads that is the sound:** Sample and hold, Random sparkle and Jitter step by design;
  Eight-bit, Crushed saw, Pixels and Square lattice are crushed; Wavefolder, Velocity folds and the other
  fold-routed sounds' leaps are two notes crossfading inside one fold (`clicks.py`'s docstring); the split
  sounds forced into Mono are a state the face cannot make (Two hands is Poly's).

## The core's review, batch A1, the silent half: what a first use costs, and what two threads share (10 Dec)

The independent review of 10 Dec found ten faults in the core. This branch holds the seven whose fixes
change no stored recording (items 4 to 10); the three that change what is played - the arpeggio's steps
when the tempo changes, Mono's and Dyad's pitch past the Frequency knob's range, and Poly's stolen note -
wait for the owner's ear on `claude/review-a1-core`. Each fix has a check in `core/tests/pieces/` seen red
on a copy of the core from before (`PIECES_INCLUDE`). What is worth knowing beyond the fixes:

- **A port held to the original holds its quirks too.** The limiter opens as Chromium's node does -
  detector at nought, meter at one read as decibels - so it reads -14.3 dB at the first block. The
  picture's own copy of it, never heard, is settled (`Limiter::settle`), so the face no longer shows
  limiting nobody heard for two seconds. The review's fear that it held the picture's push was not so: the
  verdict waits 4 s and takes a median, and 0.3 s below -6 dB never turned it. Settling by setting the
  states does not reach where the node goes in floats (its detector sticks a step under one), so `settle`
  plays the limiter ten seconds of silence. `metering.py`.
- **Flushing a chain's answer does not flush its states.** The Hilbert pair flushed its last
  outputs; 32 of its 48 states sat subnormal after a silence, and ten seconds of silence after Spin
  cost 1.6 to 1.8 times the silence before (no flush-to-zero, as in the site's wasm). Each section
  is flushed now, and the Delay's one-poles. `subnormal.py`.
- **A mode skipped is a mode frozen.** Orbit's modes put past 0.49 of the rate kept their ring and
  rang it back, stale, when the note came down; they are emptied. `orbitskip.py`.
- **A store that stops at "have enough" is wrong with two owners.** The rack's banks were one store
  per process; two plugin instances each warming two Delays shared two, and the second's played
  nothing. Each instrument has its own now (`Instrument::warmRack`). A module left without a bank
  waits until its order is next set, not "a block later" as the comment had it. `rackstore.py`.
- **An acquire on the second look of a seqlock orders nothing before it.** The grid, paint map and
  fade copies needed an acquire fence before the reader's second load and a release fence after the
  writer's first increment, which ARM64 (the owner's M4) needs and x86 hides; the paint ring now claims
  its slots before it overwrites them. ThreadSanitizer cannot see fences but does see plain values: it
  found the picture ring's floats on the old build (`served.py`).
- **All Sound Off is not All Notes Off.** CC 120 now cuts the notes' releases and tails over 3 ms;
  CC 121 puts the bend, pedal, wheel and pressure back at rest, leaving CC 11, which here is the
  Picture amount. Open, for the owner: whether 120 should also empty the delay's and the reverb's
  tails, which ring on. `soundoff.py`.
- **A steady block twenty seconds in cannot see a first use.** `block_alloc_cpp` was right that a
  steady block allocates nothing; the arpeggio's lists and the MIDI out's grew on the first steps,
  12 to 15 allocations on the audio thread. `arpalloc.py` warms everything else with the arpeggio
  off and counts from its first step.
- **A null that cuts "the first line" is a promise about that line.** `lonenote.py` takes out the
  first line of `Generator::gate` as its reset; All Sound Off's line put there first made the null
  read nothing. The two share the line.

## The suites' safety net: a NaN, a short answer, a hang, a skip and a dropped block (B0, 10 to 15 Dec)

The review of 10 Dec found the web suites' weaknesses to be systemic rather than careless, and the owner
agreed. Batch B0 is the net under them, laid before any refactor.

- **A NaN passed about a third of the suites.** Python's `max()` keeps what it has when the next value is
  NaN (every comparison with NaN is false), so `worst = max(worst, abs(a - b))` over an all-NaN answer left
  `worst` at nought and `worst == 0` passed. `zip()` judged the shorter of two answers. JavaScript's
  `Math.max` and numpy's `max` are not affected; Python's builtins and the JavaScript idiom
  `if (d > worst) worst = d` are. `tests/compare.py` is the one comparison now (NaN against a number
  infinite, two lengths infinitely apart, a peak with a NaN in it NaN), and `tests/comparelint.py` finds
  every such site by the suites' syntax and fails the run on a new one. It found 123 sites in 45 files where
  the review, reading, had found 34; 21 are right as they stand and say why on their line (`# compare:`).
  mutetest had a second form of the same thing: an empty recording became `np.zeros(1)`, silence, and
  passed "the muted hand is silent".
- **A suite that could not run passed.** wasmtest printed SKIP without clang's wasm32 target and run.py
  counted only FAIL. A printed SKIP now fails the run unless `--allow-skip` is given (CI is, and says why).
- **A promise that never settled hung the whole run with nothing printed**, since a pooled suite's output is
  printed when it ends. Each suite is now stopped at three times its usual time (`USUAL` in run.py), its
  whole process group killed - a Chromium left behind holds the pipe open and the run hangs on reading it -
  and failed with what it had printed. `run.py --check-runner` is its null.
- **The ScriptProcessor tap invents clicks, loaded or not.** Its blocks are handed to the main thread and
  dropped when the thread is late. On a steady sine whose largest step is 0.016 it recorded a step of 0.14
  under load and 0.28 to 0.39 with nothing in its way. `tests/audiotap.py` records in an AudioWorklet, each
  quantum with its frame number, so a gap is counted, not mistaken for a click; `taploadtest.py` holds it to
  a sine under four spinning cores. mutetest and widthtest moved to it, and each checks its gaps are nought.
  widthtest now places the release by the context's clock instead of by how many blocks the main thread had
  been given when it let go.
- **honestytest's null touched no render.** `not within(0.4)` was a predicate on a literal. It now renders a
  Settled preset with the chorus at full Mix and Depth through the same measure and the bound fails it.
- **CI.** `.github/workflows/suites.yml` runs the core's pieces and `run.py --parallel` on pushes to `testing`
  and `claude/**`, reporting only: it is a separate workflow, so `pages.yml` publishes whatever it says.
  The pieces take about an hour there (61 min) and 89 min on a cloud container, not the twenty minutes
  once written down: the shorter runs had stopped at `eq.py` for want of `CHROME`. On GitHub's shared
  runner budget.py's governor check stepped down one note late (measure 6, governor 7) on 15 Dec; it is a
  timing check against a machine whose speed moves (above), and it passes here. It is reported, not loosened.

## The plugin's release blockers, batch A3: a newer project, and the state the page reads (16 Dec)

- **A project from a newer plugin is refused, and the face says so.** The plugin's state reply
  (`scopeState`) carries `refused`, the setup version of a project it keeps and does not play; `hostNewer`
  writes *Not played: a newer Scope's* where the sound's name is, with the version in its title, again on
  every poll (a preset browsed meanwhile writes its own name there), and once in the presets' note, as a
  newer code pasted is told (`loadCode`). The name the page had comes back when the plugin says it no
  longer stands. hosttest holds both, with a null that refuses nothing.
- **The site's state lags a block, and a check leans on it.** The worklet posts the state after each block
  that changed anything, and `scopeState` on the site answers with the last one posted. Answering on
  request instead - the page posting an ask, the worklet answering between blocks - was built for A3, to
  take the state's encoding out of `process()`, and turned layerplanetest's "had not before the press" red:
  its first read now saw the hands just pressed, which that check takes as the wait having been met early.
  Reverted; the encoding inside `process()` is reported, not fixed. Whoever takes it up has that check to
  talk to the owner about first.
- **A short string hid an allocation.** The plugin's new allocation checks sent the page's slider texts as
  whole numbers ("433"), which fit in a string's own room, so a command copied and freed on the audio
  thread cost nothing the counter saw. Sent as a fractional value can be ("433.0625"), the copy showed:
  the slider's text was read on the audio thread, and is now read where the command is made.

## Three timing checks that read the machine instead of the instrument (16 Dec)

Three checks failed now and then in full runs and passed alone. The owner agreed (16 Dec) that they should
measure against the machine's own speed without any bound widened. Each turned out to be reading something
other than what it was for.

- **modtest's oscillator rate counted wraps against the wall clock.** Fifty polls of 40 ms, the phase wraps
  counted and judged against the seconds that passed: a wrap just inside or outside the window is a whole
  cycle, and load stretches the polls, so a perfect 2 Hz read 7 wraps in 2.74 s and failed. It now catches
  every chunk the instrument posts back as the page absorbs it, counts its frames and unwraps the page's own
  LFO phase just set from it, and divides the phase turned by the audio rendered. It reads 2.000 and 4.000
  Hz exactly, loaded or not, and the bound is a tenth of a hertz where it was about half of one.
- **budget.py's heavy rack read its cost as the median of ratios with a small denominator.** Each round
  divided a case's time over the Plane's pass, a difference of two short times (about 20 against 16); a slow
  reading shrinks it and the ratio has no ceiling, so the rounds spread upward and the median with them
  (221.5, "measure 6, governor 7", on 15 Dec's full run; 225.6 with three processors held busy). It now takes
  each case at its best over the rounds and the ratio of those (205.7 alone, 207.8 loaded). The margin left
  is real: the governor asks 204 of that rack, this machine measures about 205 to 211 today and 181 on
  15 Dec, and the measure moves a note between 213 and 221.
- **livetest's band split judged the tail of a click.** The capture took any lane over 0.05 as the device's
  click; just after a click leaves the window, the Low mid's ringing is still over that while the two high
  bands, which do not ring, read nothing, and "audio arrives at every band" failed with the High at about
  nought. The capture now waits for the click in every band. Its null keeps the old trigger.

## The plugin's state folded into a plain setup (17 Dec)

- **A project saved by the plugin is a setup, not a setup and its hands.** The core writes the setup of
  everything playing (`core/include/scope/fold.h`), at full precision, and the plugin saves that; a project
  saved before keeps its hands, which are replayed on opening, as always. The face reads either: `hostApply`
  replays whatever hands there are.
- **Two things a setup cannot say travel beside it, and the face reads them first.** `pluginOwn`, the
  sections the upper hand has its own of, since restore links every section whose hands are equal
  (`linksSettle`) and a section unlinked and not yet moved came back linked; and `pluginMorphAt`, where the
  morph was last applied, since restore forgets it and this face's own walk (`morphStep`) then put every
  slider an end names back to the end's value, over a slider moved after the end was stored, while the
  instrument kept it. `hostOwnFrom` reads both after `restore` and before the hands, as
  `Instrument::load` does, so the face and the sound agree.
- **The page's snapshot is not the fold's grammar.** It writes routing depths to three places and module
  fields in whole percents, where the plugin keeps every digit. A test of the fold against the page's own
  code would have to know which fields those are.

## The worklet's state, only when the page asks (17 Dec)

- **The site's instrument encoded its whole state on the audio thread after
  every block that changed anything**, for a page that reads it four times a
  second: under a moving or automated knob, every block. The page now asks
  (`askState`, through the turn's batch, behind the hands sent before it), and
  the worklet answers after its next block, so the state still means *played*,
  which layerplanetest's waits rely on. A request made while the context is
  not running is answered at once, since no block will come, and one that
  waits past `STATE_WAIT_MS` (a context stopped between asking and a block)
  has the last state there was, as before. One answer settles every request up
  to its number.
- **A check that passed only by a lag.** layerplanetest's "which it had not
  before the press" read the state just after the press, and passed because
  the state the page held was a block behind. Answered on request the state is
  current, and the read said the press was taken before it was pressed. It
  reads before the press now, which is what it always said. The owner
  approved that change to how the check measures on 18 Dec, in the session
  that made it, having been told what the check is for, why it passed by the
  lag, and that it goes red against a worklet that never answers.
- **Counting at the port.** The page's code cannot see whether the worklet
  pushes states, so braintest wraps `AudioWorkletNode`'s port in an init
  script and counts the requests and the states. Its null is the page's own
  source with the push put back, written to a temporary file, so it is the
  page as it was and not a model of it.

## The core's review, batch A1, the half that changes the sound, and the owner's two answers (10 to 16 Dec)

The other half of A1 (the silent half is above): what changes what is played, each checked against the core
from before (`PIECES_INCLUDE`), and nothing of it landed until the owner has heard
`web/docs/listening/review-a1/`.

- **A count from the start assumes nothing it divides by ever changes.** The arpeggio's steps were
  `floor((now - first key) / step)`, which "cannot drift" only while the step is constant: a tempo halved
  after ten seconds put the next step 8.4 s away, a tempo raised played a step at once, a step lengthened
  played nothing for ten seconds, and under a MIDI clock with 1.5 ms of jitter, whose tempo is a running
  mean, steps landed 117 to 336 ms apart at a steady 120. Free, it is rebased where it stands when either
  changes (`arpPos`); with neither changed it counts to the bit as before. `arptempo.py`.
- **On a host's transport, the host's grid** (16 Dec, the owner's, for the loop rule's repeatable
  bounces): steps land on its note values at the sample each line falls on (`setBeat`, `arpPlan`); the
  chord's first step is still its gathering, and the next the first line at least half a step after, so a
  key struck just before a line does not flam. A jump in the song position plays at once only if it lands
  on a line, as a loop back to its bar does. Stopped, with no host, or under a MIDI clock, it runs free.
  `arphost.py` and the plugin's shell test.
- **A clamp for the knob is not a clamp for the note.** Mono and Dyad played a note clamped to the
  Frequency knob's 30 to 4000 Hz (A0 151 cents sharp); Poly never did. `notepitch.py`.
- **A window over "the newest eight" re-admits what fell out.** Poly's oldest of nine came back, in
  attack, when a newer key was let go; a stolen note is marked now (`Held::stolen`, `steal.py`).
- **The heard limiter opens settled** (15 Dec, the owner's), as Chromium's node stands after ten seconds
  of silence, which in floats is not where its states are heading: its detector sticks a step under one.
  `limiter_page.py` feeds the node that silence before comparing, so the port is still held to it sample
  for sample. A note at the first sample was 5.2 dB quiet for its first 45 ms; the stored renders, whose
  notes start at 0.1 s, moved by at most 0.012 dB.
- **A panic means silence** (16 Dec, the owner's). All Sound Off fades the rack's output with the notes'
  over its 3 ms and marks every module's lines to be emptied as they next run (`Rack::silence`), the
  Planes' rings with them; All Notes Off still lets the tails ring. What is heard is the limiter's 6 ms
  lookahead late, so "silent" is 12 ms after the controller, not a block. `soundoff.py`.

## The budget check inside a full core run (18 Dec)

`core/tests/pieces/budget.py` failed now and then inside full core runs ("pulse 1.63" and "measure 6,
governor 7" on 17 Dec) and passed alone, three runs in three. The full run turned out not to be the cause.
`core/tests/tools/budget_probe.py` logs every raw timing the piece takes, with the machine's steal, load
and busiest processes each second, under `run.py budget` or a whole `core_tests.py`; and
`core/tests/tools/budget_standin.py` repeats the piece's two timing measures as many times as asked.
Neither changes what the check does.

- **A full run and a run alone read the same.** A full run under the probe (3142 checks, all passing)
  read the heavy rack at 219.7 and pulse at 1.44, with the machine quiet throughout: load about one,
  under one per cent stolen, no other process busy. Ten runs of the same measures alone that
  afternoon read 208.6 to 219.0 and 1.33 to 1.52. That evening, alone, the check's own estimator read
  224.1, which is "measure 6, governor 7", in the first of three runs. The order of the pieces, what
  `core_tests.py` holds open and the hour and a half before it are not what moves the readings.
- **The machine's speed is a property of the moment, on every processor.** On the thread's own clock,
  with nothing else of ours running, the base case reads 14 ms a second or about 26, and stays in one
  state for a second or for fifteen. Pinned to each of the four processors in turn, every one of them
  moves between the two. Steal is under one per cent, and the kernel already leaves steal out of the
  thread's clock (`CONFIG_PARAVIRT_TIME_ACCOUNTING`). So it is another tenant on the core under ours,
  which no clock inside the machine can see, and the machine offers no hardware counters to count work
  instead (`perf_event_open` finds no PMU). When the machine slows, every case slows together, about
  twofold, so two cases timed in the same seconds keep their ratio. Two cases timed a minute apart do not.
- **The model against the machine was read against the wrong seconds.** Since 1 Dec each case is read
  against its round's median, on the reasoning that a round shares the machine's state. A round takes a
  minute and the states last seconds, so it does not. Timed instead in one process, a second of the case
  and then a second of a reference case (`budget_cpp --race`, since 20 Dec the check's way of timing them), the two live through the same seconds. Pulse
  then reads 1.38 to 1.43 over six runs, where it read 1.33 to 1.52. Cases taken together in one process
  read as they do alone, to the least millisecond, so sharing a process does not change what is measured.
  Turns of a tenth of a second do change it: the heavy rack read about 280 against about 215, every case
  coming to the processor's caches cold.
- **The heavy rack's measure moves by more than a note.** The governor asks 204 for the heavy rack, and
  the note at which the measure says the budget runs out changes at 198.8 (8 to 7) and at 220.4 (7 to 6).
  On this one machine, with nothing else running, the measure read 208.6 to 219.0 one afternoon, 213.5 to
  224.1 that evening, and 190.6 an hour later. About half of that spread is sampling: each case's best
  over eleven rounds comes from a different moment. The rest is the machine. Under a busier neighbour the
  rack, which reads and writes delay lines and a reverb, slows more than the Plane's pass, which only
  computes. Pairing the four cases in one process did not narrow it, because the scatter is in a
  difference of two small times. Resampling the rounds for a band, and holding the governor to the side
  the band is sure of, did steady the clause. But it let a governor one note late through, when the band
  read 196.0 to 214.9. And on the run that read 190.6, the check as it stands passed a governor that costs
  the rack a tenth cheaper and steps down a note late. So on this machine the clause cannot tell the
  governor to a note in either direction. Its lump null, many notes late, is the only null it reliably
  turns red. Fixing it is not a matter of how the check measures, and what to do is the owner's question.
- **A narrow band in a race did not hold either (20 Dec).** Raced against the Plane's pass in one process,
  the heavy rack's cost over what the governor asks read 0.918 to 0.988 at 04:43 and 1.014 to 1.190 at
  08:53: a third in four hours, where a band that catches the rack costed a tenth cheap or dear needs the
  readings within a tenth of each other. The rack's delay lines and reverb wait on memory, and the Plane's
  pass only computes, so a busy neighbour slows the first more. Racing shares the seconds; it cannot share
  the kind of work.
- **So the clause was split by what each part needs (the owner's call, 20 Dec).** In the core's tests the
  governor is held to its own costs, exactly: no later than they say the budget runs out, at most two notes
  early. A governor thinning against 372 rather than 350 steps down a note late and is refused. Its costs
  are held to the core by the 1.6 rule, as every other rack case's are. Whether 350 units is real time on a
  computer is measured where the computer's speed holds, by `core/tests/tools/budget_headroom.py`: one
  command that prints PASS or FAIL, step 10 of `plugin/MAC.md`'s Logic checklist. Here it passed the
  governor (this machine read the rack at 182, out at 8 notes, governor 7) and failed one thinning against
  400 (governor 10). The 372 one passed here, rightly: at 182 this machine's budget runs out at 8, where it
  steps down. What the cloud no longer checks is the rack's cost to within a tenth. The general lesson:
  **before choosing a band, measure the quantity's spread over hours, not minutes**. Six runs in ten minutes
  read within 1.08 of each other, and the day's twelve within 1.30.

## The Picture amount, graded, and safe to automate (18 Dec)

- **The review's "dead above 75" was the 11 Nov study's**, measured while the
  fold's and the echo's weights (0.8) were clamped by their reaches (0.5). Since
  12 Nov the weights are the reaches, and the top quarter moves every sound the
  most. What still failed the loop rule was the other half: the fold is a gentle
  saturation below a twelfth of its travel and a fold above it, so a push in
  proportion to the amount bunched the effect into the last fifth of the knob
  (Harmonic tone's last tenth moved a held chord nine times as far as its
  first). The fold's route now takes the square root of the amount (matrix.h's
  `stageDepth`, the page's alike); the other routes were left in proportion,
  since rooting them bent Slow pad, which Memory moves, the other way.
  `core/tests/pieces/picturegrade.py` holds it.
- **A square root, not a power.** `std::sqrt` and `Math.sqrt` are both exactly
  rounded and `pow` is not promised to be, so the page's copy of the routes
  stays the core's to the bit, as the wheel's parity runs require.
- **The glide smoothed the read, not the push.** The 20 ms glide was on the
  picture's read; the depth multiplied it as a step at each block's top, and at
  nought the stage's routes were made or dropped whole. Worse, the echo and the
  phaser the push ran at a Mix of nought stopped in the sample the routes went,
  their wet half cut off: a click at every crossing of nought on a held chord.
  The forcing of the shaper was not it (forced on, the clicks stayed). Now each
  slot's push glides as a whole, from nought when a route first asks for it and
  back to nought once none does, and a slot still gliding out keeps its module
  and its hand's shaper running until it has gone.
- **The echo's first repeat clicked after a crossing.** With the push smoothed,
  a held chord still clicked 375 ms after the amount left nought: the echo's line
  runs only while something pushes it, a module switched on starts from silence,
  and the line took the chord in at full in one sample, so its first repeat was a
  step. A line started after the rack's first block now fades its input in over
  5 ms (plane.h's `kDelayInMs`); in that first block nothing has played, so a
  sound that has its delay from the start is as it was. It was found by a lane
  stepped every block and judged by strikeover.py's both-ways measure, after
  clicks.py's measure above 15 kHz had passed it: it is a step in the wet half,
  under a held chord, so most of it sits below 15 kHz.
- **A floor for "moves the sound".** A loop that reads its own picture is partly
  chaotic, so a step is only a step if it moves the sound further than playing
  the same chord a block late does. On Slow pad, Turning fifths and Tidal glass
  some tenths do not clear that, under any curve: their whole span is about ten
  of their own floors. The owner settled it on 21 Dec: every step of 20 must
  clear the floor at either end, for every preset (`FLOOR_STEP`), with the
  tenths held only to the spread (2.5) and the straight line (15%).
- **A third of Memory's push was dead in Poly.** Slow pad's 40 to 60 step was
  under its floor, and taking Memory's route to the phase out changed Slow pad,
  Turning fifths and Tidal glass not at all, to the bit: the phase was read
  only on the dyad's path. Now the phase's push turns a Poly note's figure as
  it does a dyad's, a full turn, the same for both layers (`turnPush` in
  voices.h: the drawn quarter, the heard turn and the tails, held at nought
  or more). **A known limitation**: a player's deep route on the phase in Poly
  folds a pad 5 to 7 dB down in mono. At the presets' own amounts it is about
  0.4 dB more than before. Two bars it moved were settled by the owner on 27
  Dec: responsetest's harshness bar is 4.0, down from 4.4, and Slow pad has its
  Swell on, so it still clears Breathing's floor.
- **Default 36, setup version 18.** On the root curve, 60 folds deeper than it
  did, and pitch readings in midi, morph, keys and the split's figures read a
  harmonic. 36 gives the fold that 60 gave on the straight line (0.5 x sqrt 0.36
  = 0.3). A default under a version already shipped is frozen, so the move is
  version 18 (defaults_frozen.h). The plugin is 0.3.2, and host-face.txt is
  written again.
- **A frozen default must not fill a field that means "leave it".** The
  migration writes a version's defaults into an older code for every field it
  leaves out. That was right for every field until the Picture amount, which a
  setup sets only when it names it: a display preset lands on whatever is
  playing. 18 was the first version whose frozen default differed, and it
  wrote 60 into every old preset that left the amount out. Display presets
  folded a microphone, and an old Harmonic tone was read at its fifth harmonic.
  `fillFrozenDefaults` now skips the amount. Before freezing a default, ask
  whether its field being absent means "default" or "as it is".
- **Fading a push in moved the latency.** Fading a push from nought kept the
  shaper running while the fade went out, and the latency report counted it:
  62 samples where it was 31. It now counts only shaping a route asks for
  (`shapeAskedA_`), since a shaper running only for the fade is a crossfade's.
  The fade happens only while `switchMs` is above nought. At nought a push
  starts and stops where it is asked, which keeps the wheel's parity nulls.

## What a frame and a preset did again for nothing (27 Dec)

The page was profiled in Chromium in the cloud, with three notes held at 1400x900. Three pieces of
work were being done again with the same answer, and none of the fixes changes the picture or the
sound. `frametest.py` holds the page's two; the core's recordings hold the third's sound, not its cost.

- **Writing the same words is not free.** Setting `textContent` replaces the text node whether or not
  the words differ, and the Picture's readings were written every frame. `sayOnce` writes only a
  change, and a `hidden` set in a frame is compared first for the same reason. Anything new written
  from the frame loop does the same.
- **A `:has()` with no subject is asked of the whole page.** `:has(> .menu-row.knob-row)` and
  `:not(:has(+ .knob-row))` laid the knobs out, and with them in the stylesheet any node changed
  anywhere restyled about a thousand elements and laid them out. The two together were most of a
  frame. The knobs' parents and neighbours now carry classes, `holds-knobs` and `before-knob`, put on
  by `markKnobRows`. **What it costs: whatever adds, removes or moves a knob's row must call it**,
  where the stylesheet used to see for itself. `frametest.py` compares the marks with the old
  selectors' answer in every tab, editor, rack and preset. A `:has()` inside a class of its own is
  still fine.
- **A class that replaces a `:has()` needs its weight.** `:has()` counts as its argument, so the
  parent's rule weighed two classes. One class in its place moved 144 elements, which is why it is
  written `.holds-knobs.holds-knobs`.
- **A bank of cycles is the same few cycles.** Loading a preset made every slot's tables afresh, half
  of the freeze. `cycleTablesKept` keeps the last sixteen by their points. It stands beside
  `cycleTables` rather than in it, because the tests lift that function out of the page by name.
- **Orbit's mallet was summed every block, with Orbit off.** Its shape depends on nothing but the
  sample rate, so the Rack sums it once when it is made. Fourteen sounds rendered by the old core and
  the new are the same to the bit.

Measured, page against page: the main thread's work with notes held went from 834 ms a second to 438,
a preset from about 160 ms to about 43, and a second run that turned a knob from 42 frames a second to
60. The readings move with the machine, so the suite counts elements and writes, never milliseconds.
