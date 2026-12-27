# The golden files

What the page's JavaScript answered for each scenario of the core's tests,
recorded while it still ran, so the core can be held to it now that the
JavaScript engine is gone (`plugin/STAGE5-PLAN.md`): one gzipped file a
section, fifteen in all, 6.5 MB. The thirteen of the port-is-the-original job
were written in stage 5's step 2, from the page's engine; `restore.json.gz`,
what the page's own `restore` left in its brain for every setup the restore,
morph, menus, hands, rack, fade and view sections load, was written in step 6,
the day before that brain was deleted. `core/tests/golden_runs.py` writes and
reads them, and the top of that file is the long version of what follows.

**Not every file is still the JavaScript's.** Each rewrite since step 6
(`--write-golden`, below) puts the core's own answer in for every run that moved,
so a file is the page's recording only where the sound has not been meant to
change since. Counted from the log at the end on 16 Dec: `restore` and `setup`
have been rewritten 22 times each, `generator` nine, `matrix` three, `beam`,
`functions` and `keyboard` once; `capture`, `clock`, `envelope`, `hearing`,
`level`, `picture`, `scan` and `score` are still what the JavaScript answered.
A rewritten run is held to the core's answer on the day it was written, which
the logged reason vouches for and nothing else does.

## Why they exist

The core began as a port of the page's own engine, and the test that mattered
was whether it was the SAME: a scenario through the page's `makeEnvelope` (and
the generator, keyboard, matrix, clock, level, capture, beam, picture sources,
Scan, hearing, score, setup codec and restore) and through the C++, compared
sample for sample. Once the page's engine went there was nothing to compare
against; these files are that comparison kept on disk - the JavaScript's
answer, proven against the live page on every run until the last, and now the
answer the core is held to. Where `core_tests.py` called the page's runner, it
now asks for the recording (`golden.recorded("envelope", path)`), and holds the
core's own run on the same scenario to it, to 1e-12.

The other two jobs of `core_tests.py` have no recording: the face and the core
agree (the page's controls, bank, sources and codec against the core's panel,
presets, schema and codec, read off the page as it is now), and the engine's
pieces hold by their own numbers (`core/tests/pieces/`).

## What is in a file

A list of runs in the order the tests made them. Each is `{tool, input, hash}`
with either

- `output` - the tool's text exactly, for a run short enough to keep whole
  (and every restore run, which is read field by field as JSON); or
- `sketch` and `chars` - for a long run (the generator's 130 runs alone are
  95 MB of digits). The sketch is, per line, the text with the numbers taken
  out, and per block of 64 numbers three figures: their sum, their sum weighted
  by position, and the largest in size. A number that is not finite is kept
  where it sits, so a NaN is never summed away.

A run is keyed by the tool that recorded it and a hash of the scenario's text
(the checkout's paths removed, so the hash is the same in any checkout), not by
the scenario's file name - the tests reuse names like `one.txt` for hundreds of
runs. The tools are named as they were when they recorded (`envelope_js.mjs`
and the rest, `restore_page.py`), though they were deleted in step 6: the files
did not have to be rewritten when the runners went.

**What the sketch can and cannot see.** One value moved by `g` moves the block
sum by `g`, held to the same `1e-12` tolerance the whole-text comparison uses;
and the weighted sum over the plain sum gives the position, so a mismatch names
the line, the block, the moved value and by how much, as the whole text does.
Two values swapped, or a run a sample late, leave the sum and move the weighted
sum. What it cannot see is two or more values moved within one block so that
both sums cancel - two changes of opposite sign in the ratio of their positions
- which no plausible port fault produces and a deliberate one could. Where a
mismatch has to be exact, the run is kept whole; the sketch is only for the
runs too large to keep whole, and those are bulk renders where a fault moves
thousands of samples, not two in a cancelling pair. A sketched run cannot be
handed to a section's own comparison as text, so there the core's answer is
held to the sketch directly and the section sees the core against itself: the
sketched sections rest wholly on that direct comparison, which is a check of
its own in every section and null-tested at the end of every run.

The NaN rule is the tests' `worst()`: a NaN anywhere is a failure, never
skipped, and the tolerance is `1e-12` relative to the larger of one and the value.

## Running against the files

```
CHROME=/opt/pw-browsers/chromium python3 core/tests/core_tests.py
```

Every section with a file holds the core to it, and closes with two checks of
its own: that the file holds no run the tests no longer ask for, and that the
core's runs against the file directly found nothing (and were made at all). A
scenario the file has no run for fails, naming it.

## Writing them again (when the sound is meant to change)

```
CHROME=/opt/pw-browsers/chromium python3 core/tests/core_tests.py --write-golden --because "what changed in the sound, and why"
```

Until step 6 a rewrite was refused unless the page's JavaScript and the core
agreed on the section, so a new file was never merely believed. With no page
left to confirm the core, the guard is the reason: `--write-golden` refuses to
run without `--because`, and every rewrite appends a line to the log below -
the date, the reason, and which files moved by how many runs - so a
regenerated file is never anonymous and its reason sits beside it in the same
commit. A section is still refused if any check of its own failed (with the
files out of the way, those are the checks of what the sound should be, and
their nulls: a change that breaks one is not the change that was meant). A
section whose runs did not move prints `KEPT` and rewrites nothing, so an
unrelated change leaves the files - and the git diff - alone; for each run that
moved, it prints where it first differs from the old file, since a gzipped
file is not readable as a diff.

"Moved" is the plain run's rule: past the tolerance. A run the core still
answers within it is kept as it was, byte for byte, and the section is handed
the recording, as the plain run hands it; only a run that moved takes the
core's text, and only a file with one is written (16 Nov). Before that the
core's text stood in for every recorded run under `--write-golden`, which
spells numbers its own way (`4000` for `4000.0`) and differs below the
tolerance: six checks that read the recorded text failed on an unchanged core
and refused keyboard, matrix, level and hearing, and functions, picture, scan,
score and restore were rewritten for nothing. Checks that look for a value in a
run's text look for it with every number spelt one way (`has`, `spelt` in
core_tests.py), so a run the core's text has replaced reads as the recording
did. Seen on 16 Nov: on an unchanged core the writer keeps all fifteen files
and refuses none, where the old one rewrote five and refused four; with the
level's attack moved by a millionth and the dyad's top clamp moved to 3999 Hz,
it wrote level alone (seven runs, by about 1.3e-7), logged the reason, refused
keyboard for its clamp check and kept the other thirteen.

Why a reason and not a bound: refusing a rewrite past some size of change
would stop the changes worth making and pass the small wrong ones. A reason
that has to be written down puts the judgement with whoever meant the change,
and leaves it on the record for whoever reads the diff.

The scenarios are built from fixed random seeds, so a rewrite with no change to
the sound writes identical bytes.

## The nulls

The comparison is null-tested every run, at the end: a value in a file moved by
a billionth, and a NaN put in its place, must each fail and name the line and
value, for a run kept whole and a run kept as a sketch; a NaN against a NaN is
no difference; and a value moved by a tenth of the tolerance is none either.
Beyond those, the nulls that broke a copy of the page and ran its JavaScript
(a page that kept a delay line through a switch, read the Key as its gate,
dropped the arpeggiator's strike, walked a long segment whole) break the same
line in a copy of the core now (`mutant` in `core_tests.py`), and the recorded
answer must be told from the broken core's. Step 2's three, seen red by hand as
the files were built: one value changed in a file (red, naming the scenario,
line, value and gap); the core mutated (red in the section's comparison and in
the direct one); and a NaN fed into a file (red, whole and sketch).

## Rendering the instrument offline (render_cpp)

The golden files hold the port to what the page's JavaScript answered. What a
sound *should* do is held by the core's own tests, `core/tests/pieces/`, and
the ones that need the whole instrument playing - a setup with the loop
closed for thirty seconds, a microphone through the effects, a preset held
under a note - render it offline with `core/tests/tools/render_cpp.cpp`
(stage 5, step 3, batch 5). In a piece:

```
rows = kit.render([["make", 48000, CODE, {"pictureAmount": 0}],   # a setup code, fields laid over it
                   ["midi", 0x90, 57, 127],                         # at the sample reached
                   ["every", 0.1, "heard", "stage", "meter"],       # readings each tenth of a second of audio
                   ["to", 30]])                                     # render to thirty seconds
```

Each row is a reading's moment (`t`) and its readings' words. The file's
header lists every command (the hands, an input from a file or a sine,
`record` for the heard pair, the lanes and the grid as float32) and every
reading. A run is the same to the bit every time, and reading does not move
what is rendered; `core/tests/pieces/render.py` proves both, with their
nulls, before anything else stands on it. It is native only, like
instrument_cpp's own readings, so nothing it prints is compared with the
page.

Since stage 5's step 5a the heard pair `record` writes is the limited one,
6 ms late (the limiter's lookahead) and bent at the top, as a host and the
speakers get it. A piece that holds the heard pair to the sample against
something the instrument made - an input passed through, the band split's
sum, the Output's quarter - records `prelimit` instead, the pair as it stood
before the limiter, or switches the limiter off with the harness's
`["control", "limiter", "0"]`. The first golden file regenerated for a
reason of its own was 5a's `picture.json.gz`: one run of eleven, thirty of
the meter's verdicts "wandering" become "settled" (the meter's verdict reads
change over the eye's time since 5a), every number in it unmoved.

## The log

Each rewrite of a file since stage 5's step 6, as `--write-golden --because` writes it.

- 2026-11-16: The split by notes adds three setup fields, splitBy, splitEnd and splitCount, whose defaults are the key split. Rewrote setup (2 of 13 runs: the codec's run, whose every decoded setup gains the three keys at their defaults, and the table of fields, which gains them with their rules; neither differs from its recording in anything else). The rewrite also offered functions, picture, scan, score and restore, which write mode stores afresh wherever the core's digits differ at all; they passed against their recordings to the tolerance before and after, so they were left as recorded.
- 2026-11-16: Every note heard in both ears at the Width, through a heard plane of its own (16 Nov, the owner's, after web/docs/both-ears.md); a dyad's change of interval starting the two phases in step with a 30 ms crossfade (option A of one-to-two-notes.md); and the quarter turn's switch, polyRound, gone (always on, so no setup, default or restored tone names it). Rewrote generator (26 of 26 runs new or changed, 0 dropped); setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 10 dropped).
- 2026-11-16: A note handed between the dyad's two places without a pop (16 Nov, the owner's): the old right keeps its own pitch through a change of interval, and a note that goes on through one carries its phase into its new place, crossfaded in a straight line. Rewrote generator (1 of 26 runs new or changed, 0 dropped).
- 2026-11-16: The split by notes' Chord window adds one setup field, splitWindow (0 to 15 ms, default 10), additive like the split's other three: the codec's decoded setups gain the key at its default and the table of fields gains it with its rule; nothing else in either differs from its recording. Rewrote setup (2 of 13 runs new or changed, 0 dropped).
- 2026-11-16: The merge of the Chord window (splitWindow) onto every note heard in both ears: the setup recording gains the union of both branches' fields. Rewrote setup (2 of 13 runs new or changed, 0 dropped).
- 2026-11-17: What the Width applies to (widthDrawn) and the sound's own Width (soundWidth), two additive setup fields (16 Nov, the owner's switch): the table of fields and the codec's defaults gain them, and every restored panel the sound's Width's range, which the morph walks. Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 2 dropped).
- 2026-11-17: The rack gained an EQ (17 Nov): its seven setup fields, their seven upper-hand twins and the schema's rules joined the page's defaults, so the codec's answers name them. Additive, nothing heard moves: every gain defaults to nought, which leaves the EQ out of the sum (pieces/eq.py holds that to the bit). Rewrote setup (2 of 13 runs new or changed, 0 dropped).
- 2026-11-17: The owner's picks from the Bass listening page and the voices' budget refit (17 Nov): the Bass under the pad's bass hand reads at Scan 30 rather than 25, which the restore runs drawn from the bank carry; and the governor's model refitted to the core in WebAssembly (drawbars dearer, pink noise and the filter cheaper), so the generator runs whose voices the governor thins give up copies at other loads. Rewrote generator (4 of 26 runs new or changed, 0 dropped); restore (3 of 53 runs new or changed, 3 dropped).
- 2026-11-17: the owner's Width default, 50 (17 Nov), the player's and the sound's own; with the EQ's switch made a field (eqOn) the same day. Rewrote restore (53 of 53 runs new or changed, 0 dropped).
- 2026-11-17: the setup codec at version 12: a version-11 code with a gain off nought comes up with eqOn, the EQ's switch made a field (17 Nov). Rewrote setup (13 of 13 runs new or changed, 0 dropped).
- 2026-11-18: Drawn envelopes (18 Nov, web/docs/mseg-design.md): the setup codec at version 13 with each envelope's delay, hold and shape fields, whose decode pass writes an old code's envelope as the shape that plays it to the bit; the panel's new controls (the envelopes' Delay and Hold, the Shape menus) and its times to 20 s; and the modulation fade's slopes on the drawn envelopes' one bend law, (1 - e^-kt) / (1 - e^-k) for the power of t it had, which moves a fade with a midpoint off a half and leaves one at a half where it was. The amp, filter and Envelope's own sound did not change: every envelope recording passed before the rewrite. Rewrote matrix (2 of 11 runs new or changed, 0 dropped); setup (13 of 13 runs new or changed, 1 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-11-18: Painting, step 2 (18 Nov, web/docs/painting-design.md): two additive setup fields, screenDraws (trace or paint, default trace) and paintPersistence (the painting's half-life in seconds, 1 to 120, default 16): the table of fields and the codec's defaults gain them. Nothing heard moves: a setup without them draws the trace, and painting runs nothing while the trace is drawn. Rewrote setup (2 of 13 runs new or changed, 0 dropped).
- 2026-11-19: The drawn LFOs (19 Nov, web/docs/lfo-drawn.md): three additive setup fields per LFO (l<i>m, l<i>p, l<i>t) at their defaults, and the panel's Phase slider, Starts menu and drawn Shape option; nothing heard moves, every old setup takes lfoStep's own path; old op lists reproduce the old recordings exactly (checked before the rewrite: all 53 restore runs matched with the old lists and lfoPhase0 left out of the dump, and the setup runs differ only by the six new keys). Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-11-22: The EQ's whole range (22 Nov): setup version 14 turns each band's old place, a hundred over a span of its own, into the same hertz as a place of a thousand over 20 Hz to 20 kHz (the cutoff's law), and the gains reach -16 dB. The setup codec's answers move by the version stamp, the table of fields' new EQ rules and defaults, and 630 new version-14 commands; nothing heard moves: every sound recording and restore were kept untouched on the runs before this one. Rewrote setup (13 of 13 runs new or changed, 1 dropped).
- 2026-11-23: The zoom is only the look (22 Nov, the owner's): the beam lays the grid Scan reads unmagnified at any zoom, so the beam's runs with a zoom other than one lay the whole record and the figure at its own size; and the zoom's slider moved from Scope & measure to the screen's toolbar, so restore's random walks over the page's sliders in markup order touch other view sliders - between old and new only level, position, timebase, holdoff and zoom differ. Rewrote beam (3 of 5 runs new or changed, 1 dropped); restore (2 of 53 runs new or changed, 2 dropped).
- 2026-11-23: The EQ's two cuts (23 Nov, the owner's five points): eight additive setup fields (eqCutLowFreq, eqCutLowQ, eqCutHighFreq, eqCutHighQ and their upper-hand twins) join the page's defaults and the table of fields, so the codec's answers name them. Nothing heard moves: a cut at its end, where every old setup has it, is out of the chain, which pieces/eq.py holds to the bit. Rewrote setup (2 of 13 runs new or changed, 0 dropped).
- 2026-11-23: setup version 15 (23 Nov, the owner's band strip): each EQ band has its own switch and the cuts start switched off at 30 Hz and 18 kHz, where they started out at their ends; codes are stamped 15 and the defaults and the panel's starting places for the cuts move, while every sound is meant to stay as it was. Rewrote setup (13 of 13 runs new or changed, 1 dropped).
- 2026-11-23: The filter's envelope's Velocity (vcfVel, and bVcfVel under the filter's link) and Dyad's and Mono's Retrigger (midiRetrig), three additive setup fields (23 Nov, the owner's): the page's defaults and the table of fields gain them with their rules, and every restored panel the Velocity slider's range. Nothing heard moves: Velocity at 100, the default, is the old product to the bit and Retrigger off is the legato it was (pieces/vcfvel.py and pieces/retrig.py hold both). Checked before keeping it: every rewritten run compared with its recording, the three keys taken out, and no other difference. Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 0 dropped).
- 2026-11-24: The voice budget's readings (24 Nov, the owner's unison report): the governor costs Scan's read at 3.5 units a copy (kScanCopyCost), so a run with Scan on reports more units, and a hand with no voices reports as playing the copies it asks, where it reported the cap the governor keeps for its next ask. Nothing heard is meant to move: the cap and every sample are as they were, and Scan's read and tables, made cheaper the same day, are held to the bit by pieces/scanread.py. Rewrote generator (7 of 26 runs new or changed, 0 dropped).
- 2026-11-24: Clicks at a change of note (24 Nov, the owner's, on Harmonic tone): a newborn voice's shaper primed with its own past, the dyad's heard upper slots run out and started clean, tails past eight faded rather than erased, a new note at the same interval with no Glide slid over 2 ms, and a dyad crossfade interrupted by the next change carried on as a ghost. Checked against the old core in full: generator's dyad runs differ only inside 30 ms crossfades (the heard pair no longer counts a gliding lone note's right twice) and, after a no-Glide note change, by the 2 ms slide's lasting phase offset; governed and switch-poly-straight and functions' voicesRun only at voices born with a shaper (60 to 740 samples). Held notes through every Settled preset are identical outside 60 ms after each key; core/tests/pieces/clicks.py holds the rest. Rewrote functions (1 of 40 runs new or changed, 0 dropped); generator (2 of 26 runs new or changed, 0 dropped).
- 2026-11-30: The filter envelope's Amount runs ten octaves either way (was four), at the owner's request: the schema's within for vcfEnvAmt is -100..100, so the setup-field table, out-of-range random setups (now held to 10 octaves, not 4) and the morph and layer-B restore scenarios drawn from the sliders' ranges change. A value inside the old four plays as before (pieces/vcfrange.py). Rewrote setup (1 of 13 runs new or changed, 0 dropped); restore (3 of 53 runs new or changed, 2 dropped).
- 2026-11-30: The bank grew by five presets (Felt piano, Plucked wire, Round bass and Velocity brass under Settled, Tidal glass under Breathing, from the starter study). The restore scenarios load the bank's setups, and draw random setups and operations from the corpus and the bank, so their texts and hashes moved with it; nothing in the core changed. Rewrote restore (9 of 53 runs new or changed, 9 dropped).
- 2026-11-30: The Plane's Chord · Each note and its Soft (30 Nov): two additive setup fields, planeMode and planeSoft, with their B twins, join the page's defaults and the table of fields, every restored panel gains Soft's range and the mode's menu, and the morph's sliders and the controls the scenarios walk gain Soft. No sound of an existing setup moves. Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 2 dropped).
- 2026-11-30: Space (30 Nov): six additive setup fields (spaceWidth, spaceTurn, spaceSwing, spaceSync, spaceOffset, spaceFull) and their B twins join the page's defaults and the table of fields; every restored panel gains Space's four ranges and its sync menu; the hands gain a thirteenth section; the matrix gains Space's Turn as a destination; and the morph's sliders and the controls the scenarios walk gain Space's four, and follow the Plane's older moves into its rest. No sound of an existing setup moves. Rewrote matrix (1 of 11 runs new or changed, 0 dropped); setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 2 dropped).
- 2026-11-30: Space's Spin renamed Swing (30 Nov, the owner's: Spin is kept for the Plane's planned frequency shifter): the unshipped fields spaceSpin and bSpaceSpin are spaceSwing and bSpaceSwing in the defaults, the table of fields and every restored panel. No sound moves. Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 1 dropped).
- 2026-12-01: The tine sounds left the bank (30 Nov, the owner's): Tine piano, Tines at the radius and Bass under the tine piano went, and Bass under the felt piano took the split's place under Settled. The restore scenarios load the bank's setups, and draw random setups and operations from the corpus and the bank, so their texts and hashes moved with it; nothing in the core changed. Rewrote restore (11 of 53 runs new or changed, 11 dropped).
- 2026-12-01: The Plane's type (1 Dec): planeType and Spin's six fields and their B twins in the setup, version 16, Spin's knobs and the hidden Plane amount on the panel, and the scenarios that walk them; no older sound moves (pieces/planetypes.py holds 285 renders to testing dc54959's). Rewrote setup (13 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-12-01: Orbit (1 Dec, the Plane's second batch): its six fields and their B twins in the setup, its knobs and menu on the panel, and the scenarios that walk them; no older sound moves (pieces/planetypes.py holds 285 renders to testing dc54959's). Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-12-01: The Delay's fade and shift and the Chorus's mode (1 Dec): delayFade, delayShift, chorusMode, driftCopies, driftWander and driftWidth and their B twins join the setup, additive with today's Delay and Chorus as the defaults; every restored panel gains the shift's and Drift's three ranges and the two menus, and the scenarios that walk the panel walk them; the morph's sliders gain the four knobs. No older sound moves (pieces/delaymodes.py holds 293 renders to testing 816cb57's). Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-12-01: Orbit's two knobs (1 Dec, the owner's), on top of the Delay's fade and the Chorus's Drift: orbitRing and orbitColour and their B twins replace its six fields and theirs in the setup, the panel and the scenarios that walk them, and Orbit's sound changes (its trim, its tails, its glides); no older sound moves (pieces/planetypes.py holds 285 renders to testing dc54959's). Rewrote setup (2 of 13 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 5 dropped).
- 2026-12-02: A note struck from silence in Dyad and Mono starts its phase at nought, as a lone Poly voice does (the owner's, 2 Dec, after Harmonic tone sounded different in Dyad and Poly). Only the generator's env-held run moves: its gate at sample 256 is a Dyad note from silence; the rest gate at nought, are Poly, or read only the envelope. Rewrote generator (4 of 26 runs new or changed, 0 dropped: env-held and its three single-run replays). The writer also rewrote matrix (5 of 11) and restore (53 of 53) and refused setup: not this change but the free rack's R1 renumbering of the rack's slots and its version-17 map, which the plain run applies to the recordings and the writer does not, so those two files were put back as they were.
- 2026-12-03: Orbit's Mallet (2 Dec, the owner's): pl1.orbitMallet and its B twin in the setup, its knob on the panel and the scenarios that walk it; at nought no older sound moves (pieces/orbitmallet.py holds 30 sounds to the bit against a core without it). Rewrote restore (53 of 53 runs new or changed, 2 dropped).
- 2026-12-03: Memory no longer pushes the Plane's old Twist (owner, 2 Dec): every sound with a Picture amount loses the twist stage and its 31 samples. Rewrote matrix (3 of 11 runs new or changed, 1 dropped).
- 2026-12-05: Scan String: scanString, scanPace and their B twins, additive; nothing heard moves at nought (pieces/scanstring.py). Rewrote restore (53 of 53 runs new or changed, 5 dropped). Setup was not rewritten: its recording stops at version 16, and the writer cannot apply the version-17 map the plain run does. The four fields are the first of the whole setup born after it, so the plain run's map now lays them into the recorded defaults and table where the page has them, from the page's own rows: only the fields named in core_tests.py's BORN_AFTER_17, never anything else the recording holds. A null holds the map to doing work. A later additive field of the whole setup goes into that list in the same way, not into a rewrite of setup.
- 2026-12-05: The governor costs the rack by what it does (4 Dec, the owner's call, rack_places.h): a running cost, each module's tick a rack and its step a pass, in place of one lump of 5.3 for the first-made. governed-cut and governed-tails, a unison-7 chord with everything on, the Plane at 4x and a Delay at 0.3 let go to two notes, now fade one more of the let-go chord's tails (seven voices kept become six), the delay asked 32 where it was 10.6; every other generator run with a rack on changes only in the budget's units report, its samples and every decision the same. Rewrote generator (10 of 26 runs new or changed, 0 dropped).
- 2026-12-07: Scan String on one knob (7 Dec, the owner's, after round 4): Pace and its B twin leave the setup's defaults and table of fields, every restored panel loses Pace's range, the Picture's link and the morph's sliders lose it. The law's pull is fixed where Pace 44 stood, to the bit, so no sound moves (pieces/scanstring.py). Rewrote restore (53 of 53 runs new or changed, 5 dropped).
- 2026-12-07: The bank gains Felt piano over the bed under Breathing (a Layer: the owner's bed at a Picture of 80 under Felt piano), and Bass under the felt piano loses upper-hand rack fields that were never read (the same sound); the restore scenarios load the bank, so their runs change. Rewritten over Scan String on one knob's recordings after merging testing. Nothing in the core's engine changed. Rewrote restore (10 of 53 runs new or changed, 10 dropped).
- 2026-12-08: Three playing fixes (7 Dec, the owner's). A key struck again while its note sounds - under the pedal, or a second note-on - strikes again: the keyboard compares notes by key and strike (Held::strike), so dyad-edges, pedal, pedal-poly and the random sequences gain the noteDown and the restrike their repeated keys now make. A note struck over a running envelope at another velocity carries the level heard into its own scale rather than stepping it (Mseg::gate): dyad-filter-gated, struck at 0.5 over the release of 0.8, moves. Each hand's shaper is switched by the routes that reach it (Route::reachA, reachB); no recorded run has one hand's route alone on the drive or fold. Rewrote generator (1 of 26 runs new or changed, 0 dropped); keyboard (1 of 10 runs new or changed, 0 dropped).
- 2026-12-08: 8 Dec, the owner's clicks in Dyad and Mono (strikeover.py): a strike over a sounding voice carried over 4 ms where the envelopes and an LFO begun again are read, a leap past an octave crossfaded on the handover's smooth step with its filter's pitch carried across, a lone note's right on the same line, the held routes walked on a smooth step in any mode, and the dyad's upper slots run on through a resonant filter's ring. Rewrote generator (1 of 26 runs new or changed, 0 dropped).
- 2026-12-21: The review's core batch A1 (10 to 16 Dec), heard and approved by the owner on 21 Dec (web/docs/listening/review-a1/): the arpeggio's place rebased where it stands when the tempo or its step changes, so it neither stalls nor bursts (arptempo.py); Mono and Dyad play a note at its own pitch, held only to the audio range, not the Frequency knob's 30 to 4000 Hz (notepitch.py); and a Poly note stolen from a layer's eight stays out until struck again (steal.py). Only the keyboard's recorded runs move, each where a run changes the tempo or rate under an arpeggio, strikes a note past the old clamp, or holds more than eight in Poly. Rewrote keyboard (3 of 10 runs new or changed, 1 dropped).
- 2026-12-27: The Picture amount graded (owner's word, 18 to 27 Dec): the fold's route follows the amount's root, a new setup's amount is 36 under setup version 18 (60 until now), a push glides in and out of nought while switchMs is above nought, a delay restarted after the first block fades its input in, and Memory's phase push turns a Poly note's figure as it does a dyad's. Merged with testing at 3cc6f90, whose own recordings were current. Rewrote functions (1 of 40 runs new or changed, 0 dropped); generator (2 of 26 runs new or changed, 0 dropped).
- 2026-12-27: The Picture amount graded (owner's word, 18 to 27 Dec): the fold's route follows the amount's root, a new setup's amount is 36 under setup version 18 (60 until now), a push glides in and out of nought while switchMs is above nought, a delay restarted after the first block fades its input in, and Memory's phase push turns a Poly note's figure as it does a dyad's. Merged with testing at 3cc6f90, whose own recordings were current. Second pass: the matrix and restore, refused on the first while their checks still read the straight line and the stamp 17; Slow pad struck at 60. Rewrote matrix (3 of 11 runs new or changed, 0 dropped); restore (53 of 53 runs new or changed, 2 dropped).
- 2026-12-27: The Picture amount graded (owner's word, 18 to 27 Dec): the fold's route follows the amount's root, a new setup's amount is 36 under setup version 18 (60 until now), a push glides in and out of nought while switchMs is above nought, a delay restarted after the first block fades its input in, and Memory's phase push turns a Poly note's figure as it does a dyad's. Merged with testing at 3cc6f90, whose own recordings were current. Second pass: the matrix and restore, refused on the first while their checks still read the straight line and the stamp 17; Slow pad struck at 60 and its filter at 500 Hz; third pass: the restored pages again for that preset. Rewrote restore (2 of 53 runs new or changed, 2 dropped).
