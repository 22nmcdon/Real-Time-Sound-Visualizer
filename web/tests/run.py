#!/usr/bin/env python3
"""Every check, in one go.

    python3 web/tests/run.py            all of them
    python3 web/tests/run.py lag cap    just those
    python3 web/tests/run.py -j1        one at a time, streamed, as it used to be
    python3 web/tests/run.py -j3 ...    at most three suites at once
    python3 web/tests/run.py --parallel the parallel group alone (what CI runs)
    python3 web/tests/run.py --allow-skip  a suite that prints SKIP is not failed (CI, for clang)
    python3 web/tests/run.py --check-runner   the runner's own nulls, seconds

Needs Playwright and a Chromium. Point CHROME at one if the default is wrong.

Each suite says whether it may share the machine. "serial - why" suites judge
time: real seconds of motion, a cost in milliseconds, a fade over frames, a
rate. Load changes those verdicts, and every one of the timing flakes this page
has had came from a busy machine, so they run first, one at a time, with
nothing beside them, their output streamed as before. First rather than last:
run after half an hour of the pool, the photocell's reading 900 ms after a move
came in at exactly its threshold in two runs of two, where it passes every time
on a rested machine - the container is slower after sustained load, so the
suites that measure time go while it is fresh (README). "parallel" suites judge
values - codes, layouts, the generator's arithmetic, a rendered block - and run
after, side by side in a pool, their output held and printed whole as each
finishes, so two suites never interleave. A new suite has to say which it is; when
in doubt it is serial, since a suite wrongly serial costs a minute and one
wrongly parallel costs a false red that someone then learns to ignore.
"""
import os, signal, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SUITES = [
    ("beam", ["node", "beam.test.mjs"], "parallel", "the beam-intensity mapping, no browser"),
    ("runner", [sys.executable, "run.py", "--check-runner"], "parallel", "this runner's own nulls: a suite that hangs stopped at its limit and failed, held or streamed, its browsers with it; a suite that passes passing"),
    ("compare", [sys.executable, "compare.py"], "parallel", "the NaN-honest comparisons the suites share: NaN against a number, and two lengths, infinitely apart; the old idiom shown passing both"),
    ("comparelint", [sys.executable, "comparelint.py"], "parallel", "every comparison in the suites that a NaN or a short answer could pass - a builtin max() or min() over differences, a zip() of two answers without strict, JavaScript's `if (d > worst) worst = d` - converted to compare.py or saying on its line why it is right; no browser"),
    ("tapload", [sys.executable, "taploadtest.py"], "serial - it loads the machine to measure the speakers' tap under load", "the speakers' tap on the audio thread: a steady sine recorded whole under load, no step past its own and no gap; the old ScriptProcessor tap beside it inventing a click (the null)"),
    ("suites", [sys.executable, os.path.join("..", "tools", "write_suite_table.py"), "--check"], "parallel", "web/README.md's table of suites is this list, written by web/tools/write_suite_table.py: every suite once, in this order, with its file, how it runs and its line; a suite left out and a row reworded as its nulls; no browser"),
    ("design", [sys.executable, "designtest.py"], "parallel", "DESIGN.md's colours against the page: every token sorted into brand or product, at its value; every var() defined, no loose rgba(), the house's radii; no browser"),
    ("lag", [sys.executable, "lagtest.py"], "parallel", "lag X-Y: geometry, the lock, exclusivity"),
    ("cap", [sys.executable, "captest.py"], "parallel", "what capture asks a source for"),
    ("live", [sys.executable, "livetest.py"], "parallel", "live input: shared stream, wiring, crossovers"),
    ("bench", [sys.executable, "benchtest.py"], "parallel", "the Bench, the one face: one node per control, on the face and through Enlarge"),
    ("mod", [sys.executable, "modtest.py"], "serial - the octave sweep over real time; flaked under load", "the modulation matrix, and the enum it replaces"),
    ("midi", [sys.executable, "miditest.py"], "parallel", "the keyboard: notes, the dyad, controllers"),
    ("alias", [sys.executable, "aliastest.py"], "parallel", "band-limiting: what folds back, and what does not"),
    ("rotate", [sys.executable, "rotatetest.py"], "parallel", "rotation as a signal transform, and the measurement tap"),
    ("ac", [sys.executable, "actest.py"], "parallel", "AC coupling: one blocker, the picture and the speakers"),
    ("trig", [sys.executable, "trigtest.py"], "parallel", "the trigger level as a fraction of full scale"),
    ("scale", [sys.executable, "scaletest.py"], "parallel", "full scale as decibels, and the nine detents"),
    ("rate", [sys.executable, "ratetest.py"], "parallel", "the sample-rate audit: 22k to 96k"),
    ("wasm", [sys.executable, "wasmtest.py"], "parallel", "the compiled core as the site carries it: the page's copy current, and a browser that cannot run it told so"),
    ("env", [sys.executable, "envtest.py"], "serial - the gate held for measured milliseconds", "the gate and the envelope on the site: a key on a keyboard reaching the instrument, the Envelope it reads back, the empty screen saying why (the renders are core/tests/pieces/env.py)"),
    ("patch", [sys.executable, "patchtest.py"], "parallel", "patching by pointer, keyboard and touch; and nothing on Play moving, to half a pixel, when a mode, two hands, a figure's choice, a subtab or the Envelope's editor is chosen, at six windows"),
    ("header", [sys.executable, "headertest.py"], "serial - undo records a change once it has held still for 400 ms, which load can stretch", "the header: the arrows in the browser's order and wrapping, the heading, Browse and Save, undo as one step a gesture and only after a hand, redo dropped by a new change, A and B and the views gone and one history, Ctrl+Z in a text field left to it"),
    ("eq", [sys.executable, "eqtest.py"], "parallel", "the EQ: second in the rack under every order, its switch a field (eqOn) that keeps the curve and starts flat, a version-11 code's rule, its octave laws against the engine's fields, a code there and back, each hand's own, the tab's line"),
    ("speakers", [sys.executable, "speakerstest.py"], "parallel", "Speakers get: Shaped and the lag's Heard hidden on the generator, where they measure nought, and shown with a live input; kept, not taken away; Lag X-Y still offered (the null)"),
    ("eqeditor", [sys.executable, "eqeditortest.py"], "serial - the live spectrum's cost a frame in milliseconds, and undo's step after 400 ms held still", "the EQ drawn (17 Nov): each point on the drawn curve within half a pixel, the curve the core's to 0.01 dB, a point dragged by a hand writing its knobs as one undo step, a hand on it while off switching it on, the keyboard, a point's menu and its Esc, double-click, the line's curve off, on and with both hands, the live spectrum only while open and its cost; each with its null"),
    ("rack", [sys.executable, "racktest.py"], "parallel", "the rack: the modules in the sound's order, a switch that moves the sound and puts back what it had, the Plane's shaping and B's turn, lines that follow a restore, one open at a time, off folds to its line, showControl into a module, the Reverb slot, Delay not Echo"),
    ("rackmade", [sys.executable, "rackmadetest.py"], "parallel", "the rack's modules made from their types (the free rack's R2): every id on one element, each module its template's with its instance's ids, no template holding an id, fxControl the first made, the morph's sliders from the rack whatever the order, and nothing naming a control that is not there; each with its null"),
    ("lfo", [sys.executable, "lfotest.py"], "serial - a point pressed twice is two presses inside 320 ms, which load can stretch", "the drawn LFOs (19 Nov): the page's maths the core's; the editor in one column at the six windows, the drawing by room, three routings and Add in sight; a drag adopting the twin as one undo step, the Grid and Shift, adding and removing by two presses, a bend, the arrows and Delete; a point's menu by right-click and Shift+F10, its law, a new level each pass, its reach, Esc; the seven shapes; the card's path and the dot; Phase, Tempo and Starts again stored only away from their defaults; LFO 1's Rate the last host parameter; nothing moves across the shapes, Hz and Tempo, the starts, Silence, a point, a note and LFO 1 against 2 at six windows; each with its null"),
    ("ring", [sys.executable, "ringtest.py"], "serial - the ring's dot is read moving over real time, and the long press is a timer", "modulation on a knob (G5b): the selected source's ring and its direction, the others' ticks, the dot as the sum; Alt-drag and Shift+Alt, the ring's handle; the editor named for the knob, its bar's bands, a typed depth; the right-click menu with and without sources and on a menu, Reset, Type a value, Copy to the other hand, What is this?, Esc, a click away, the arrows, Shift+F10, a long press, the browser's menu prevented; the info line's right-click; the silence stored and restored"),
    ("knob", [sys.executable, "knobtest.py"], "parallel", "the knobs: which rows, the face at both ends and the middle and from nought, a value from code, drag, fine, two taps, the arrows, a finger does not scroll, the lit name, the lane ring"),
    ("lane", [sys.executable, "lanetest.py"], "parallel", "the modulation lane: does it draw the real law"),
    ("filter", [sys.executable, "filtertest.py"], "serial - the capture's cost per frame in milliseconds", "the picture-path filter on the site: the capture's cost, the speakers' chain, its taps and glides, the limiter (its law: core/tests/pieces/filter.py)"),
    ("tap", [sys.executable, "taptest.py"], "parallel", "the two taps, and the block they straddle"),
    ("comb", [sys.executable, "combtest.py"], "parallel", "the lag, heard, and where its comb is deepest"),
    ("contract", [sys.executable, "contracttest.py"], "parallel", "the lane contract, and a lane with no audio"),
    ("keys", [sys.executable, "keystest.py"], "parallel", "the keyboard on the screen, and the letters"),
    ("poly", [sys.executable, "polytest.py"], "parallel", "every held note sounding, and which are drawn"),
    ("layer", [sys.executable, "layertest.py"], "parallel", "a split or a layer: two sets of voices from one keyboard"),
    ("strip", [sys.executable, "striptest.py"], "parallel", "the Keyboard's band: the strip sets the hands the instrument plays, and M; the band one height and Two hands in its heading, at six windows"),
    ("shortcut", [sys.executable, "shortcuttest.py"], "serial - undo records a turned knob once it has held still for 400 ms, which load can stretch", "who has the keyboard: Ctrl+Z, S, the digits and / after a knob is turned; a key a widget has used (the right-click menu's arrows, the rack handle's, the envelope handle's Space, ? over a control) not a shortcut as well; with the on-screen keys open the note letters, Z, X and Space over a focused menu, which keeps its arrows"),
    ("mseg", [sys.executable, "msegtest.py"], "serial - a drag is one undo step once it has held still for 400 ms, which load can stretch", "the drawn envelopes (18 Nov) on Play's figures: the page's maths against the core's, the subtabs' summaries, the figures' fit and the Envelope's editor at six windows, the knobs in their views, showControl, Wave across every shape, a point writing its knob by the square-root scale in one undo step, a point added that changes nothing, the menu's sustain, one-shot and loop, the bends and Delay and Hold, the knobs' laws, the hands, the Envelope following until edited, and a drawn shape reaching the instrument"),
    ("paste", [sys.executable, "pastetest.py"], "parallel", "a pasted setup code that is not one: a number, true, an empty array or not base64 changes nothing and says it could not be read, with no error thrown; a code from a newer page is refused and says so; a good code still loads"),
    ("focus", [sys.executable, "focustest.py"], "parallel", "focus you can see and Tab that stays: a knob's and a right-click menu item's focus ringed in the accent, read as pixels; every overlay a named dialog or menu, modal, with Tab and Shift+Tab kept inside past its last stop, and a null without the trap; <html lang>; the help's opening lines with their keys inline"),
    ("device", [sys.executable, "devicetest.py"], "parallel", "the microphone menu from a device list with markup and quotes in a name: the name its text and the id its value to the character, no element made and nothing run, a plain name as the null"),
    ("frame", [sys.executable, "frametest.py"], "parallel", "what a frame may not do again when nothing has changed: the Picture's readings written only when their words differ, no page-wide :has() in the stylesheet and the elements restyled a frame counted with a note held, the classes knobs are laid out by held to the truth in every tab, editor, rack and preset at two windows, and the cycles' tables made once and right; each with its null"),
    ("workletcost", [sys.executable, "workletcosttest.py"], "serial - allocations and calls counted a second", "what playing costs: the instrument's worklet module run in Node with a chord held, under its lines for heap bytes, typed arrays' bytes and views a second (a page that never hands lanes back the null); the node made with this page's compiled module and playing from it; the speakers' chain scheduling nothing over a still second and scheduling as a control moves"),
    ("follow", [sys.executable, "followtest.py"], "serial - undo records a change once it has held still for 400 ms", "the page's own tools reaching the instrument: Follow's timebase and Autoset's timebase, scales and level sent as a hand's and taken by a second instrument; Autoset one undo step and Follow none; in a four-lane split only the scales and offsets the instrument takes offered"),
    ("dead", [sys.executable, "deadtest.py"], "parallel", "every top-level function in the page named somewhere besides its definition (the page, a suite, the plugin, the core's tools), with a planted orphan as the null; no browser"),
    ("into", [sys.executable, "intotest.py"], "serial - undo records a press once it has held still for 400 ms, which load can stretch", "Load into Lower and Upper and each hand's eye (7 Dec, web/docs/lead-over-bed.md): the hand given the sound whole field by field, the other hand and what they share left, bPlane on so the rack's upper fields are read, Into Lower pinning the upper, a sound's routings on its hand and the line that says the LFOs are shared, offered for a one-hand sound only, one undo step by real keys; the eye only with two hands, read off the values, a press taking that hand's Scan and Picture amount to nought and back or to Scan 40, the instrument told as a hand tells it, nothing on the face moving; each with its null"),
    ("hands", [sys.executable, "handstest.py"], "parallel", "the hands (G6): the header's Editing, a link on each section, linked editing both hands and unlinked one, unlinking copying, codes from before loading each hand its own, the Picture's Amount and Strike per hand, routings that follow the link, the tab cards' differences"),
    ("output", [sys.executable, "outputtest.py"], "serial - undo's step is judged after a change holds still for 400 ms, which load can stretch", "Level in the Generator and the master Output (G7): where each is, Level on the Generator's link, the Output's law and reading, no setup's (a preset, a code, undo with real keys, the morph), this browser's storage and the page with it refused, the picture the same to the bit and the heard pair a quarter on the compiled instrument and the page's generator, the meter, the site's instrument told; each with its null"),
    ("width", [sys.executable, "widthtest.py"], "serial - undo's step is judged after a change holds still for 400 ms, and the Key's release is heard at the speakers in real time", "The master Width (12 Nov): where it is, its law and reading, no setup's (a preset, a code, New, undo with real keys, the morph), this browser's storage and the page with it refused, mono to the bit at nought and glided there, half the side at fifty, the drawn pair to the bit at a hundred, the picture the same to the bit, on the compiled instrument and the page's generator, the site's instrument told; and the Key held through a note's release on the page and at the speakers; each with its null"),
    ("face", [sys.executable, "facetest.py"], "parallel", "the face reads the instrument (5b): the Picture section's reads, the photocell's card and reticle, the readout's verdict and the screen's turn are what the instrument posts, and the page steps no picture of its own, each against a value only the page's brain would hold"),
    ("harmony", [sys.executable, "harmonytest.py"], "parallel", "harmony as geometry: a chord built a note at a time draws the struck chord's figure, and the readout names the outline and how fast it turns"),
    ("layerpicture", [sys.executable, "layerpicturetest.py"], "serial - per-layer motion over real frames; flaked under load (P7b core)", "each layer's picture, and whose sound it moves: own, the other's or both, averaged, a crossed pair held"),
    ("layout", [sys.executable, "layouttest.py"], "parallel", "the modulation cards and their editor, reaching any control, and search"),
    ("pedal", [sys.executable, "pedaltest.py"], "parallel", "the sustain pedal: holding notes, and a source"),
    ("drawbar", [sys.executable, "drawbartest.py"], "parallel", "the saw on the menu, and the drawbars: footages, Nyquist, the level law, layers"),
    ("morph", [sys.executable, "morphtest.py"], "parallel", "the morph on the face: its row and reading, a routing on it, the hands, setups (its sound: core/tests/pieces/morph.py)"),
    ("key", [sys.executable, "keytest.py"], "parallel", "the page's key and the quantiser: only the key's notes, no chatter, the rate limit, chords"),
    ("clock", [sys.executable, "clocktest.py"], "serial - the tempo and the bar against the wall clock", "the clock: locked oscillators, tap tempo, MIDI clock, Start and Continue; the bar, Stop and Start, the score on it, a MIDI clock counted in ticks"),
    ("pitch", [sys.executable, "pitchtest.py"], "serial - the tuner's cost in milliseconds", "the pitch estimator: rich registrations, the range, two periods or nothing, noise, the readout and Autoset"),
    ("schema", [sys.executable, "schematest.py"], "parallel", "the setup's table of fields: snapshot and the table key for key, every menu and range its control's, every default its own rule's, the readers and restore through them, each with its null"),
    ("plane", [sys.executable, "planetest.py"], "parallel", "the plane on the face: its panel, units, codes and the version-4 pass (its arithmetic, aliasing, cost and sound: core/tests/pieces/plane.py)"),
    ("layerplane", [sys.executable, "layerplanetest.py"], "parallel", "layer B's own plane and turn: its picture and its share of the sound, the panel, the screen's rotation, setup codes, the instrument"),
    ("drive", [sys.executable, "drivetest.py"], "serial - under half of real time", "shaping inside the voice: the drive's curve, the fold's Bessel harmonics, each voice on its own, before the envelope, crush, layers, the cost"),
    ("vcf", [sys.executable, "vcftest.py"], "parallel", "the voice filter: Web Audio's biquad to 0.01 dB, swept at audio rate, key tracking, its envelope per note; its sweep drawn and said at the last note's velocity, and where half of it is gone held to the core's envelope (23 Nov)"),
    ("diag", [sys.executable, "diagtest.py"], "serial - it reads the worklet's block times over real seconds", "the diagnostic report (24 Nov): every line read back, the worklet's block times its own and still counting, the deadline the block's at the context's rate, the setup code the sound, nothing sent, the budget line under a heavy chord; refused without its setup line and before a block is timed (the nulls)"),
    ("unisoncut", [sys.executable, "unisoncuttest.py"], "parallel", "the governor's word on the unison (24 Nov): under the owner's setup and a chord of three a hand, the box over Unison's name says the instrument's own count, two and three of seven, its title and the info line in full; nothing in the row moves; let go it goes; a light sound shows nothing (the null)"),
    ("space", [sys.executable, "spacetest.py"], "parallel", "Space (30 Nov): after the Plane and before the EQ; its switch a view over its four values with Width 130 to start; its line's comb and mono-safety words and its drawing; Spin in and the whole rotation sent; nothing moves when chosen; a code, each hand's own, its Turn a destination, and the Plane's older moves shown for the owner's code"),
    ("delaymodes", [sys.executable, "delaymodestest.py"], "parallel", "The Delay's fade and shift and the Chorus's Drift (1 Dec): Chorus · Drift and Even · Phosphor drive their menus, the setup and the instrument, a step of undo each; each mode's controls shown for it alone; nothing on the Chorus's line moves when Drift is chosen; the lines say Phosphor, the shift and not mono-safe from 75%; a code, an old code, each hand's own and the morph"),
    ("planemode", [sys.executable, "planemodetest.py"], "parallel", "the Plane's Chord · Each note and Soft (30 Nov): the switch drives its menu, the setup and the instrument; a code, undo and each hand's own; nothing moves when chosen; faint in Dyad and Mono; the governor's step down said on the line from a real chord, with Chord as the null; Soft walked by the morph and the mode kept"),
    ("scanstring", [sys.executable, "scanstringtest.py"], "parallel", "Scan String on the face (4 Dec): String and Pace as knobs in What Scan reads, faint while they do nothing, their readings by the core's law, sent, stored with an older code's defaults, each hand's own, walked by the morph"),
    ("mute", [sys.executable, "mutetest.py"], "serial - a muted hand is listened for at the speakers over real time", "a hand muted (23 Nov): only with two hands, sent to the instrument, nothing stored or in undo, seen on the name and the keys, silent at the speakers with its null, Alt for a hand alone, a preset, a code and one hand unmuting; Retrigger shown in Dyad and Mono, the setup's and told; the upper hand's own response saying when it acts"),
    ("voicefx", [sys.executable, "voicefxtest.py"], "parallel", "inside the voice: FM against Bessel, ring, sync band-limited and corrected once, the sub, unison, layers, setup codes"),
    ("reach", [sys.executable, "reachtest.py"], "parallel", "every info line holds to what web/tools/reach_audit.py measured: a control that reaches the sound through the picture says so; no browser"),
    ("words", [sys.executable, "wordstest.py"], "serial - the line waits a third of a second of real time, and a sweep has to beat it", "the info line: the words are the doc's, every control has its line, a sweep leaves it and a rest changes it, touching takes it at once, More and ? open the card, the switch, the compact face's Picture section; and no word the page shows names a retired tab, view or drawer"),
    ("paintcost", [sys.executable, "paintcosttest.py"], "serial - the compiled core's milliseconds a block, trace against painting, and the face's a frame", "painting's cost on the site: the core in WebAssembly painting a chord of eight against the trace, under half a millisecond more a block, its null the trace twice and a doubled trace the null's own, each in quarter-second slices taken in turn; and the face's time a frame painting the look"),
    ("webkit", [sys.executable, "webkittest.py"], "parallel", "the page in WebKit (WebKitGTK, Safari's engine; Playwright's WebKit cannot be fetched here): no error or warning, the sound starting on a real click in the AudioWorklet's core and not before, a dyad reaching the lanes and the trace, no tab or panel scrolling at 1400x900 and 1100x680 on the root, and Paint painting on testing; each with its null"),
    ("readout", [sys.executable, "readouttest.py"], "parallel", "the line under the screen (22 Nov): in Enlarge and on the face at the six windows and 960x600, the screen's box the same to the pixel with the line short, the longest the page makes and longer, the line keeping its height, the cut words whole in the titles; its null the old wrapping row, which moves the enlarged screen"),
    ("zoom", [sys.executable, "zoomtest.py"], "parallel", "the zoom on the screen's toolbar and only the look (22 Nov): after Clear at the six windows and 960x600 taking no room and moving nothing when turned, in Enlarge, out of Scope & measure, found by showControl and the search, the photocell's reticle placed through the magnification; each with its null (the core's side is pieces/zoom.py)"),
    ("release", [sys.executable, "releasetest.py"], "parallel", "the release switch (22 Nov): the stable site, served at the root, has no Paint - no button, nothing on the face or in the cheat sheet, the info line or the search says paint or brush - and a paint code lands on the trace there, the instrument told trace, while the setup kept still says paint; testing, the file and ?site=testing show Paint and paint the same code; each with its null"),
    ("paint", [sys.executable, "painttest.py"], "parallel", "painting on the page (step 2): Trace and Paint reaching the core, the painting's own Persistence on the one knob and the trace's untouched, both back out of a code, the page and the instrument reading the knob alike, the look the core's map, the plain drawing without the graphics card and the instrument playing on, Clear, Mono painting, Which hands hidden in Paint; each with its null"),
    ("enlarge", [sys.executable, "enlargetest.py"], "serial - the Trail is read over real frames of fading", "Enlarge: opened and closed by the button and Esc, Picture only hiding every overlay and the readouts, nothing sent to the instrument by it or by Which hands, the Trail fading the canvas and not the grid, the light kept as it opens, the panes beside it, the plugin's minimum, no undo step; and the header one row before a sound"),
    ("wash", [sys.executable, "washtest.py"], "serial - waits on real seconds of fading at the frame rate", "the screen fades to the paper at 0.0255 and 0.12, read off the canvas's pixels, and no axis name or time mark stays under the next one; Crossed hands stays the paper on an accelerated canvas"),
    ("overlay", [sys.executable, "overlaytest.py"], "serial - a frame's cost in milliseconds, and the read-head over real seconds", "the loop on the screen: off by default and never in a setup, the ring at the reader's circle and the circle at the figure, the read-head a stroboscope of the voice's phase, the newest table, the readout's verdict, over the trace and not into it, a split's and crossed hands' rings, Y-T and the spectrogram, a phone's width and a frame's cost"),
    ("phaser", [sys.executable, "phasertest.py"], "serial - reads the site's instrument in real time", "the phaser: four all-passes against their formula, a line opened into a loop and kept a line at no range, nought to the bit, the resonance held and bounded, nothing added and a silence ended, a routing, layer B's own, Memory on it, the panel, setup codes, the site's instrument"),
    ("wheel", [sys.executable, "wheeltest.py"], "parallel", "the mod wheel on the Picture amount: past nought and back with no step in the instrument's sound, against the stages switched straight; each step sent once, as the port's bytes, and a hand still sent"),
    ("bend", [sys.executable, "bendtest.py"], "parallel", "the Bend: off at nought to the bit, FM at one to one, the pinch where Bend at says, brighter, band-limited, chords, the dyad, layer B, sources, setup codes"),
    ("note", [sys.executable, "notetest.py"], "parallel", "a note's first 20 ms with no step where a route on its FM depth catches up, on the Bass under the tine piano's two hands and the sine with Velocity on FM, each against the step at the block's top as it was; and no lag past the block"),
    ("soundstart", [sys.executable, "soundstarttest.py"], "parallel", "the first press starts the sound with the browser's rule on: nothing before it, a finger's tap on the site's instrument, a click"),
    ("scan", [sys.executable, "scantest.py"], "serial - held still versus moving, over real seconds; flaked under load (P7b core)", "Scan: the reading's tables and band-limit, the off-centre path against P2's centred one, softness, the tick to the sample at three rates, the crossfade, nought to the bit, the note's pitch, the fifth kept, the hold, the bend, layer B, setup codes, the freeze, the first minute moving and held still"),
    ("drawgone", [sys.executable, "drawgonetest.py"], "parallel", "the constellation prototype removed (stage 5, step 4): a setup code made while it drew loads and comes back unchanged, its address opens on the one figure on both brains, and no Draw way, option or name of it remains"),
    ("strike", [sys.executable, "striketest.py"], "serial - a strike's fade over real frames", "notes strike the screen and each hand reads the other's picture: nought lays nothing, velocity times Strike, where Scan reads, each note its place, a hard note moves the timbre further, the phosphor's fade, the meters, a split's own layer, cross-scan and its holds, the loops that keep going"),
    ("hand", [sys.executable, "handtest.py"], "parallel", "bend the figure by hand: the grabbed moment is the point's, the figure follows the pointer, only near the figure, double-click off, the reticle and cursors keep their drags, a split's own layer, a finger does not scroll, the site's instrument draws it"),
    ("time", [sys.executable, "timetest.py"], "parallel", "delay and chorus: repeats to the sample, ping-pong, feedback held, the tempo, sidebands, every pair once"),
    ("livefx", [sys.executable, "livefxtest.py"], "parallel", "the site's microphone through the instrument's effects, mirrored, and what each source's effects act on (the arithmetic is core/tests/pieces/livefx.py's since stage 5's batch 5)"),
    ("hearing", [sys.executable, "hearingtest.py"], "serial - reads the sound's continuity over live frames", "the sound as sources: pitch, brightness, bands, width, flux, their continuity, and the loop"),
    ("onset", [sys.executable, "onsettest.py"], "serial - onsets counted against performance.now, a gap of real milliseconds", "Onset and the events it fires, against stand-in destinations since G2 took the drawings' Swing again and Kick: events only to what is struck, one attack one onset, the gap, firing once a count"),
    ("input", [sys.executable, "inputtest.py"], "parallel", "live audio into the generator on the site: the input opened, the instrument's figure riding on it, the code (off is off, FM, the ride and the clock are core/tests/pieces/input.py's)"),
    ("score", [sys.executable, "scoretest.py"], "serial - the transport against performance.now", "the picture as a score, and MIDI out: rows to notes, the playhead at the tempo, the voice heard and not drawn, channels, all-notes-off, the rate limit"),
    ("arp", [sys.executable, "arptest.py"], "parallel", "the arpeggiator: the orders, struck steps, the hands kept, the tempo, the dyad's intervals, letting go"),
    ("cycle", [sys.executable, "cycletest.py"], "parallel", "the drawn cycle: tables band-limited by numpy's FFT, scaled alike, no step at a hand-over, drawn with the mouse, played, in codes"),
    ("pulse", [sys.executable, "pulsetest.py"], "parallel", "the pulse: a pulse's harmonics at a quarter, a third and a tenth, the square at a half, no DC or clip, the width read, patched, per layer, synced, in codes"),
    ("menv", [sys.executable, "menvtest.py"], "serial - a held note's envelope read at moments of real time", "the Envelope's own: its controls moved into its editor and home, one of each id; the switch and knobs by hand into the generator; the source reading its own slow attack, not Play's quick one; what it is routed to following it; codes, and an old one following the amp envelope"),
    ("reverb", [sys.executable, "reverbtest.py"], "parallel", "the reverb: Spread nought identical to the bit on one asymmetric burst into both channels and different at full, Size's T60 by its law, Mix's tail exactly in proportion, Tone darkening the tail, Pre-delay to the sample, Mix nought the plain sound, the switch, the readings, destinations, the host knob, last in the rack whatever the order, codes and B's own"),
    ("delay", [sys.executable, "delaytest.py"], "parallel", "the delay's tone, low cut, width and wow: each pass of a burst round the loop losing the one-pole's gain, width nought on the diagonal and two twice one, wow's swing by its law, the knobs into the generator with their readings, codes and B's own"),
    ("ink", [sys.executable, "inktest.py"], "parallel", "the inks: A's and B's figures drawn in the inks chosen, read off the screen's pixels; the overlay's rings in their figure's; one frame in two inks laying the same light in the grid Scan reads; codes, a nonsense ink and an old code; the swatches by mouse and arrow keys"),
    ("inkfig", [sys.executable, "inkfigtest.py"], "parallel", "Ink's figures: the oscillator's and the shaper's drawings against the core itself (inkcore.cpp), a knob turned by the mouse redrawn as the channel at its new value, the subtabs and Wave - Figure by the mouse, the fit and nothing moving at six windows, Wave - Figure only a look and remembered by the browser, and nothing redrawn by itself (null: a clock put back), the drift only while held"),
    ("window", [sys.executable, "windowtest.py"], "serial - a module switched on by a value is waited for through the rack's repaint, a few times a second", "the window (F8): Size pressed and remembered, Auto at the plugin's sizes and either side of the thresholds, the compact face from the window in the page's pixels, a resize in place, the verdict under the screen on the Bench and back on Scope, the rack folding only when the tab would scroll, Browse in the header at every fittest window on the site and in the plugin, and the plugin's Settings without what the host owns"),
    ("fit", [sys.executable, "fittest.py"], "parallel", "no Bench tab scrolls: every tab on the tone and the band split, keyboard and Photocell on and off, every kind, and thirty learned controllers; each section dealt at the height it measured; the modulation row in place, cards or chips; and Play's figures at six windows, one hand and two"),
    ("modrow", [sys.executable, "modrowtest.py"], "serial - the dots move over real time, and the photocell's graph is four real seconds", "the modulation row (G5a): four cards across the window under the screen and the tabs, each drawing its source with a dot that moves; the Photocell routed from its card by a drag, switched on by it, turning the screen; each editor's drawing read off its canvas - the LFO's wave, the Envelope's curve following Play and its own and its dot along a note, the photocell's crop and its four seconds; Routings by source and by destination, a silence that stops a control and keeps its routing, the fade from its new home; chips under 900 tall; the Envelope's corner word whole on its card and chip at the five windows fittest.py measures"),
    ("host", [sys.executable, "hosttest.py"], "serial - the readout's frame rate and fetch count", "inside the plugin: the page finds JUCE's bridge, draws the plugin's frames at the plugin's rate, one fetch at a time, and reports how the picture gets through; without the bridge it is the website"),
    ("brain", [sys.executable, "braintest.py"], "serial - gate phases read against performance.now", "?brain=core: the page as the face of the instrument compiled whole and playing in a worklet, as it is the plugin's - notes, hands, presets and a port's bytes reaching it, its clock at each tick's own time so a synced delay holds still, its MIDI out leaving by the page's port, the generator's panel kept, and nothing played before the first press"),
    ("setupmorph", [sys.executable, "setupmorphtest.py"], "parallel", "the morph between sliders: a geometric pitch, menus and the scope's view left alone and the tempo walked, the hand respected, a source on the fader, codes; and the macros gone, an old code's routes to them dropped"),
    ("fade", [sys.executable, "fadetest.py"], "serial - routings fading in and out in real time; flaked under load", "routings fading in and out on the sound, the picture and the picture's own sources, ghosts heard and never saved, and a sound loaded landing at once - every way one is loaded, every preset, and heard on the instrument"),
    ("picturepresets", [sys.executable, "picturepresettest.py"], "parallel", "the picture playing itself: every preset turns the photocell on and routes the picture, and presets that use several sources (each loop run is core/tests/pieces/picturepresets.py's)"),
    ("budget", [sys.executable, "budgettest.py"], "serial - the readout is read after a chord played for real seconds", "S10 on the site: the readout's words, and a dear chord played through the controls saying what the instrument's budget gave up and a cheap one nothing (the governor, its costs and every preset: core/tests/pieces/budget.py)"),
    ("wavetable", [sys.executable, "wavetabletest.py"], "parallel", "the wavetable: each slot the drawn cycle's read exactly, the mix between, the default bank's harmonics, the position patched and per layer, the pane and Grab on the slot chosen, codes, a generator built from the panel"),
    ("noise", [sys.executable, "noisetest.py"], "parallel", "the noises: white flat, pink -3 and brown -6 dB an octave, their levels, each channel its own, sample and hold held, pitched and band-limited, the chord's path and layer B"),
    ("grab", [sys.executable, "grabtest.py"], "serial - capture paced by performance.now", "grab a cycle: a known lane's cycle point for point with its note held, worse with the wrong note, measured without one, averaged on noise, the right lane, refusals, no scroll"),
    ("photo", [sys.executable, "phototest.py"], "serial - a fade rate over real frames; flaked under load (P7a)", "the photocell: the phosphor grid, the reticle, the loop"),
    ("shape", [sys.executable, "shapetest.py"], "serial - the readout read after six and a half real seconds of the loop", "what the picture says: its sources on the photocell and the readout (the measures and the survey are core/tests/pieces/shape.py's)"),
    ("loop", [sys.executable, "looptest.py"], "serial - the speakers' limiter read over real milliseconds", "the speakers' chain on the site: its limiter read and its clamp holding (the loop's bounds and stability runs are core/tests/pieces/loop.py's)"),
    ("response", [sys.executable, "responsetest.py"], "parallel", "how the picture responds (11 Nov): the owner's sequence through the compiled core offline - Change's fast run swelling as the study's option 3, its soft notes no more than from a fresh start; a held chord not swelling by itself with Swell off, split and unsplit, and breathing at the Persistence's period with it on; Level holding a run up, Both a base and a flare, Motion on a fixed scale; each with its null"),
    ("stage", [sys.executable, "stagetest.py"], "serial - the first minute, timed from opening", "the picture stage: a chord held on the site as it opens, moved by its picture within ten seconds"),
    ("preset", [sys.executable, "presettest.py"], "parallel", "the preset library and its browser: every preset what it says, the bank's two headings, menus, search, keys, saved, where it lands"),
    ("latch", [sys.executable, "latchtest.py"], "serial - what is heard after the keys come up, over real seconds", "the latch, gone (P8h): its switch, an old code losing it through the compiled codec, and the pedal holding a chord instead"),
    ("honesty", [sys.executable, "honestytest.py"], "parallel", "every preset does what its heading says, measured on the sound: Settled comes to rest, Breathing moves while held and stops when let go; none is still, and none does another heading's; at the reverb's fullest a Settled note moves no more than 0.10 late, and a chorus at full fails that bound (its null, rendered); none strains the limiter; a figure that only turns reads as still"),
    ("perform", [sys.executable, "performtest.py"], "parallel", "the presets for playing: what the sections are (played, both layers sounding, and the microphone through the effects are core/tests/pieces/perform.py's)"),
    ("uireview", [sys.executable, "uireviewtest.py"], "parallel", "the UI review's three builds (20 Nov): Scope & measure by subject - every id kept, its fourteen ranges knobs, one box that moves nothing across subtabs and values, above the strip at six windows, short labels, showControl's subtab, the drawings reading the values; the Picture strip the window's width, its reads as rows, nothing moving; Perform named, the arpeggiator's order drawn, the clock a sentence whose button stays put; each with its null"),
    ("regress", [sys.executable, "regress.py"], "parallel", "presets, displays, source switching"),
    ("sources", [sys.executable, "sources.py"], "parallel", "Tone, over a tone, and a denied mic"),
]


for _name, _cmd, _kind, _blurb in SUITES:
    assert _kind == "parallel" or _kind.startswith("serial - "), (
        "%s: say 'parallel' or 'serial - why'" % _name)

# Chromium is the cost: each parallel suite holds one or two browsers and a
# worklet. On the four-core container, three at once ran each suite about 1.8
# times slower than alone and took the pool from 20 minutes to 12 - the pool
# is bound by the processor, so more workers would only slow each one, and one
# core is left for the browsers' own threads (README).
DEFAULT_JOBS = max(1, min(3, (os.cpu_count() or 2) - 1))


# Each suite's usual seconds on the four-core container, from the full run of
# 15 Dec (B0): a serial suite's alone, a parallel suite's in the pool beside
# two others, which is how each is run. A suite is stopped and failed at three
# times its usual time but never under TIMEOUT_FLOOR (a suite of a second
# would otherwise be stopped by a slow start of Python), and at
# TIMEOUT_DEFAULT if it has none here: before this a promise in
# the page that never settled hung the whole run with nothing printed, since a
# held suite's output is printed only when it ends. Three times, because a
# suite in the pool runs about 1.8 times slower beside two others (README) and
# the container slows after sustained load; a suite that has grown past its
# figure for good gets a new one here, not a longer multiple.
# eqeditor and inkfig crashed early in that run (this batch's own
# conversions), so theirs were timed afterwards: eqeditor alone, 151 s;
# inkfig alone 156 s, times the pool's 1.8.
USUAL = {
    "ac": 6, "alias": 8, "arp": 17, "beam": 0, "bench": 34, "bend": 49, "brain": 107, "budget": 7,
    "cap": 7, "clock": 19, "comb": 13, "compare": 0, "comparelint": 1, "contract": 8, "cycle": 9,
    "dead": 112, "delay": 22, "delaymodes": 30, "design": 0, "device": 3, "diag": 13, "drawbar": 8,
    "drawgone": 16, "drive": 21, "enlarge": 54, "env": 6, "eq": 68, "eqeditor": 151, "face": 17,
    "fade": 21, "filter": 10, "fit": 221, "focus": 68, "follow": 10, "frame": 35, "grab": 10, "hand": 69,
    "hands": 10, "harmony": 32, "header": 148, "hearing": 37, "honesty": 344, "host": 46, "ink": 43,
    "inkfig": 280, "input": 9, "into": 34, "key": 13, "keys": 123, "knob": 24, "lag": 16, "lane": 16,
    "latch": 9, "layer": 92, "layerpicture": 18, "layerplane": 19, "layout": 9, "lfo": 101,
    "live": 41, "livefx": 10, "loop": 8, "menv": 27, "midi": 25, "mod": 80, "modrow": 73,
    "morph": 8, "mseg": 78, "mute": 23, "noise": 161, "note": 10, "onset": 4, "output": 26,
    "overlay": 42, "paint": 267, "paintcost": 15, "paste": 13, "patch": 254, "pedal": 21,
    "perform": 3, "phaser": 37, "photo": 19, "picturepresets": 4, "pitch": 9, "plane": 5,
    "planemode": 26, "poly": 13, "preset": 28, "pulse": 9, "rack": 157, "rackmade": 6, "rate": 5,
    "reach": 0, "readout": 91, "regress": 84, "release": 33, "response": 177, "reverb": 23,
    "ring": 37, "rotate": 82, "runner": 4, "scale": 6, "scan": 79, "scanstring": 12, "schema": 9,
    "score": 25, "setupmorph": 28, "shape": 12, "shortcut": 20, "soundstart": 32, "sources": 8,
    "space": 19, "speakers": 11, "suites": 0, "stage": 71, "strike": 33, "strip": 88, "tap": 9, "tapload": 16,
    "time": 26, "trig": 6, "uireview": 21, "unisoncut": 29, "vcf": 44, "voicefx": 38, "wash": 77,
    "wasm": 40, "wavetable": 16, "webkit": 76, "wheel": 8, "width": 51, "window": 132, "words": 39,
    "workletcost": 10, "zoom": 38,
}
TIMEOUT_DEFAULT = 20 * 60
TIMEOUT_TIMES = 3
TIMEOUT_FLOOR = 120


def timeout_of(name):
    return max(TIMEOUT_FLOOR, TIMEOUT_TIMES * USUAL[name]) if name in USUAL else TIMEOUT_DEFAULT


def _stop(proc):
    # The suite and every browser it started: they share its process group,
    # and a Chromium left behind holds the pipe open, so the output is never
    # read to its end and the run hangs here instead.
    try: os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError: pass


def timed_out_line(name, limit):
    return "  FAIL  %s did not finish in %.0f s (three times its usual; run.py's USUAL) and was stopped\n" % (name, limit)


# A check that cannot run is not a pass (webkittest's rule, and the review's of
# 10 Dec): a printed SKIP fails the suite unless the run is given
# --allow-skip, which CI is, for wasmtest's clang (suites.yml says why). Until
# then wasmtest said SKIP where clang's wasm32 target was missing and the run
# said "everything passes" over a check that never ran.
ALLOW_SKIP = False


def skipped_in(line):
    return not ALLOW_SKIP and line.lstrip().startswith("SKIP ")


def failed_in(text):
    # A printed FAIL is a failure whatever the exit code. Two suites printed
    # theirs and exited 0, and this said "everything passes" over them for the
    # whole of 5m to 5v (README).
    return any(line.lstrip().startswith("FAIL ") or skipped_in(line) for line in text.splitlines())


def header(name, blurb):
    return "\n=== %s — %s ===" % (name, blurb)


def run_streamed(name, cmd, blurb, limit=None):
    print(header(name, blurb), flush=True)
    start = time.monotonic()
    limit = timeout_of(name) if limit is None else limit
    # Read as it streams, so a long suite still shows its progress.
    proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1, start_new_session=True)
    late = threading.Event()
    timer = threading.Timer(limit, lambda: (late.set(), _stop(proc)))
    timer.daemon = True
    timer.start()
    printed_fail = False
    for line in proc.stdout:
        sys.stdout.write(line)
        sys.stdout.flush()
        if line.lstrip().startswith("FAIL ") or skipped_in(line): printed_fail = True
    code = proc.wait()
    timer.cancel()
    if late.is_set():
        sys.stdout.write(timed_out_line(name, limit))
    bad = code != 0 or printed_fail or late.is_set()
    print("--- %s: %.0f s" % (name, time.monotonic() - start), flush=True)
    return bad


def run_held_one(cmd, limit):
    """Run a suite with its output held; (code, output, timed_out)."""
    proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, start_new_session=True)
    try:
        out, _ = proc.communicate(timeout=limit)
        return proc.returncode, out, False
    except subprocess.TimeoutExpired:
        _stop(proc)
        out, _ = proc.communicate()
        return proc.returncode, out or "", True


def parse(argv):
    jobs, want, args = DEFAULT_JOBS, [], list(argv[1:])
    global ALLOW_SKIP
    if "--allow-skip" in args:
        ALLOW_SKIP = True
        args.remove("--allow-skip")
    if "--parallel" in args:
        # The group that judges values, not time: what a shared CI runner can
        # judge fairly (.github/workflows/suites.yml).
        args.remove("--parallel")
        want = [name for name, _, kind, _ in SUITES if kind == "parallel"]
    while args:
        a = args.pop(0)
        if a.startswith("-j"):
            v = a[2:] or (args.pop(0) if args else "")
            jobs = max(1, int(v))
        elif a == "--jobs":
            jobs = max(1, int(args.pop(0)))
        else:
            want.append(a)
    unknown = set(want) - {name for name, *_ in SUITES}
    if unknown:
        raise SystemExit("no such suite: " + ", ".join(sorted(unknown)))
    return jobs, set(want)


def check_runner():
    """The runner's own nulls: a suite that hangs is stopped and failed, in
    both ways of running, with a grandchild holding its pipe as Chromium does;
    and a suite that passes still passes. Seconds, no browser."""
    py = sys.executable
    hang = [py, "-c", "import subprocess, time; print('started', flush=True); "
                      "subprocess.Popen(['sleep', '1000']); time.sleep(10 ** 6)"]
    fine = [py, "-c", "print('  PASS  fine')"]
    bad = []
    def want(what, ok):
        print(("  PASS  " if ok else "  FAIL  ") + what, flush=True)
        if not ok: bad.append(what)
    t = time.monotonic()
    code, out, late = run_held_one(hang, 2)
    want("a held suite that hangs is stopped at its limit and failed, its output kept",
         late and "started" in out and time.monotonic() - t < 10)
    # The streamed nulls' own lines are quoted, not printed: their FAIL is the
    # point, and printed bare it would fail the run that ran this.
    import contextlib, io
    def quiet(*a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): r = run_streamed(*a, **k)
        return r, buf.getvalue()
    t = time.monotonic()
    r, said = quiet("hang", hang, "the null", limit=2)
    want("a streamed suite that hangs is stopped at its limit and failed, and says so",
         r and "did not finish in 2 s" in said and time.monotonic() - t < 10)
    code, out, late = run_held_one(fine, 30)
    want("a held suite that passes passes", code == 0 and not late and not failed_in(out))
    global ALLOW_SKIP
    skip = [py, "-c", "print('  PASS  ran'); print('  SKIP  could not run: no tool here')"]
    was = ALLOW_SKIP
    try:
        ALLOW_SKIP = False
        code, out, late = run_held_one(skip, 30)
        held = failed_in(out)
        streamed = quiet("skip", skip, "the null", limit=30)[0]
        want("a suite that prints SKIP and exits 0 fails, held and streamed", held and streamed)
        ALLOW_SKIP = True
        want("and passes with --allow-skip", not failed_in(out) and not quiet("skip", skip, "the null", limit=30)[0])
    finally:
        ALLOW_SKIP = was
    want("a streamed suite that passes passes", not quiet("fine", fine, "the null", limit=30)[0])
    return 1 if bad else 0


def main(argv):
    if "--check-runner" in argv: return check_runner()
    jobs, want = parse(argv)
    # beam.test.mjs reads the shipped script, so it has to be extracted first.
    subprocess.run([sys.executable, "extract.py"], cwd=os.path.dirname(HERE), check=True)

    chosen = [s for s in SUITES if not want or s[0] in want]
    order = {s[0]: k for k, s in enumerate(SUITES)}
    began = time.monotonic()
    failed = []

    if jobs == 1:
        for name, cmd, kind, blurb in chosen:
            if run_streamed(name, cmd, blurb): failed.append(name)
    else:
        pool_suites = [s for s in chosen if s[2] == "parallel"]
        alone = [s for s in chosen if s[2] != "parallel"]
        lock = threading.Lock()

        def run_held(suite):
            name, cmd, kind, blurb = suite
            start = time.monotonic()
            limit = timeout_of(name)
            code, out, late = run_held_one(cmd, limit)
            bad = code != 0 or failed_in(out) or late
            # Whole, under a lock, so a suite's lines are never split by another's;
            # a suite stopped late prints what it held, which says where it hung.
            with lock:
                sys.stdout.write(header(name, blurb) + "\n" + out)
                if not out.endswith("\n"): sys.stdout.write("\n")
                if late: sys.stdout.write(timed_out_line(name, limit))
                sys.stdout.write("--- %s: %.0f s, beside up to %d others\n" % (name, time.monotonic() - start, jobs - 1))
                sys.stdout.flush()
                if bad: failed.append(name)

        print("\n%d suites alone, then %d side by side, %d at a time" % (len(alone), len(pool_suites), jobs), flush=True)
        # Nothing else is running yet: these judge time.
        for name, cmd, kind, blurb in alone:
            if run_streamed(name, cmd, blurb): failed.append(name)
        if pool_suites:
            with ThreadPoolExecutor(max_workers=jobs) as pool:
                list(pool.map(run_held, pool_suites))

    failed.sort(key=lambda n: order[n])
    print("\n%d suites in %.1f min" % (len(chosen), (time.monotonic() - began) / 60))
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("everything passes")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
