# Handover: the piano study, after round 32 (11 Dec)

This is for a session that has seen none of the earlier conversations. Each round's own write-up is `piano<N>/README.md`, and the round's
summary is a section of `web/docs/lead-over-bed.md`. This file says where things stand. Where a line is my reading rather than a
measurement, it says so ("reading"). Numbers come from the scripts named beside them, and each script writes a JSON file you can check.

## 0d. Since round 37 (read this first)

- **Every card is checked end to end through the page** (`piano36/e2e36.js`, `test26.py`'s `e2e37`): the card and Hear pressed through
  their labels, a key played on the page's keys, the worklet's output recorded. Round 36's floor reached the engine and was still not
  heard: measure what the owner hears, not only what is cleanest to read.
- **New diagnoses**, off by default: **57** the halo times the value; **58** the board's modes at 536.2 and 560.2 Hz moved by the value
  per cent (names two modes: a test, not a design).
- **Found:** C5 alone of its neighbours wobbles at the beat with the 536 Hz mode (8-25 Hz share -7.6 dB) and loses 12 dB in 0.3 s;
  moving the mode takes both away. The halo's lines and the room are the candidates for the ring heard only in Whole. The board's 66 Hz
  mode sits 22-24 dB under every treble note's fundamental, from the thump, ring and room (the boxy lead). The unisons at 0.5-0.8 keep
  the decay.

## 0c. Since round 36 (read this first)

- **New switches**, off by default, the base to the bit: **54** a floor on the board's loss factor (per cent; power kept; at once);
  **55** the unisons' spread times the value (1 as ever; 0 in tune, a test); **56** the reactive bridge (its imaginary part at f0 the
  value times its real part; the strings retuned for it; from the next note). All three are statics or switch fields read as
  `piano26/api.cpp` says; 55 and 56 are `piano2::Voice` statics.
- **Found:** the ring on B4 and C5 is the board's least-damped modes (593.2 Hz at 1.01 per cent loss, 536.2 at 1.19); the floor at 2 per
  cent takes it 16 to 17 dB down against the keys' own notes, the treble's brightness unmoved. The phasey pedalled tail is the
  unisons beating into two ears; the reactive bridge (x3) all but stills it, at the cost of a weaker prompt drop and longer sustain.
- **The page** has Hold (a latch) and chord figures; round 35's cards went from it.

## 0b. Since round 35 (read this first)

- **Loudness is `piano35/meter35.py` now, not `piano33/measure33.py`'s `loudness`.** The old one summed sones over third octaves and
  counted a tone at a band's edge nearly twice (a sweep across 2245 Hz moves it 11.4 sone dB). Scripts use the new one by putting it in
  measure33's place (`M.loudness = meter35.loudness`); `meter35.OLD_LOUDNESS` keeps the old for its null. Round 34's own test of its
  trims still reads the old meter, as that is what it claimed. Any number from rounds 33 and 34 that is a loudness is on the old meter.
- **New switches**, off by default, the base to the bit:
  - **51=2:** round 35's trims (`piano35/tables/vt_s35.txt`), fitted on the base to the string alone (solo 1) on meter35.
  - **52:** where the hammer strikes: 1 its ratio of the whole loop, rounded; 2 to a fraction of a sample (an allpass on the short
    side, the long side shortened by as much). From the next note.
  - **53:** the board's drive evened from 350 Hz, not 1.1 kHz (`piano15.h`'s `SmoothDrive15`). At once.
  - **Solo 8:** a diagnosis, where each sounding voice is struck, as a fraction of its loop.
- **The ring's and room's gains by loudness** (meter35): 44 at 0.535, 45 at 1.826 (`piano35/calibrate35.json`).
- **Found:** round 34's thin treble is its step 6 (trims, +8.9 sone dB in the treble) and step 3 (the bare string 6 dB nearer); C5's
  string and hammer are even, and the board's per-key drive below 1.1 kHz makes C5 and C#5 quiet.
- **Open:** the raw string's treble swing from F6 to G#7 (the lead: contact as long as the period there); F#4, F#5 and C#6 at the
  player (the lead: the listening point's mode weights); the room's balance by register (`piano35/room35.json`); a 66 Hz line every key shares in Whole (`piano35/boom35.py`), a lead for
  "boxy": find its source and its level beside each key's fundamental.
- **Tables** from `piano35/tables` are embedded by `make_engine.py` too (`vt_s35`).

## 0a. Since round 34 (read this first)

- **The base** is 24=2, 28=2, 39=2, 40=2: round 33's bridge and board are in it (the owner's word).
- **Round 34** (`piano34/README.md`) is a ladder of switches over the base, each off by default; parity with the offline renderer holds
  for the base, to the bit:
  - **44:** the ring, halo and duplex from the board's motion; the value is its gain, 0.70.
  - **45:** the room fed the whole mix; gain 1.84.
  - **46:** the dampers to G6.
  - **47:** 1, one listener to 2 kHz; 2, that and the cheaper board.
  - **48:** a diagnosis, rung 2's drive gain.
  - **49:** the smooth hammer law (table `piano34/tables/hr_s34.txt`).
  - **50:** the bass's tuning: 1 the dispersion stages, 2 and the tuners' stretch, 3 and the unisons from the research.
  - **51:** the smooth trims and voicing (`vt_s34`, `tone_s34`), piano4's per-key trim off.
  - **Solo 7:** a diagnosis, the hammers' force.
- **Round 34 whole** is `24=2,28=2,39=2,40=2,44=0.70,45=1.84,46=1,47=2,49=1,50=3,51=1`. Whether it becomes the base waits on the owner.
- **The model string is read by whole token** now, in the engine; the offline renderer still reads by substring. Parity holds.
- **Open, and measured:** about 35 keys stay 3 to 12 dB off even loudness under the smooth tables, from two design causes:
  - the path to one listening point;
  - the treble's strings themselves (the raw bridge force swings ±9 dB from C6 up; cause not found).
- **The tables** a round derives are embedded by `make_engine.py` from `piano34/tables` (`hr_s34`, `vt_s34`, `tone_s34`): rebuild after
  rewriting one.

## 0. Since round 33 (read this first; sections 1 to 6 are as round 32 left them, corrected where marked)

- **The review.** An independent review of the model is in `review33/REVIEW.md`, with its scripts. Its plan for rounds 33 to 35 is the
  owner's. The owner's answers on round 32 are in `piano32/owner-answers.md`: none of round 32's candidates was accepted, and B6 was B5.
- **The base is unchanged** (24=2, 28=2).
- **The engine's new switches** (`api.cpp`):
  - **38:** the listening point as a second ear. 0 is the point the engine was made at, 1 the other, crossfaded.
  - **39:** the bass's bridge, rungs 1-3.
  - **40:** the board's low modes, x2 / x3 / x5 their loss.
  - **41:** a diagnosis, the new bridge's corner.
  - **Solo 6:** a diagnosis, the voices' raw bridge force (the review's voice dump, through the engine).
- **The page** makes its engine at the player always and sends 38 for the point. Its worklet adds headroom (a half, then a limiter at
  -1 dBFS, 63 samples late). A job or option with `raw` gets the engine's own output.
- **Timed switches.** The native CLI's notes file and the worklet's scripted sequence take `switch TIME ID VALUE`.
- **The measures** are `piano33/measure33.py`:
  - loudness by ISO 226 contours at a stated level;
  - the knock split into thud, boom and bright attack;
  - decay early and late from solo 6;
  - the cluster, the hum, the native cost.
  - Use these, not K-weighted loudness over 0.8 s or thud over body alone (the review's reasons).
- **scipy** is needed by the decay measures (pip install scipy).
- **test26.py takes about 15 minutes** in this container, not 40 (corrected).
- **The browser's cost checks** at 8 and 16 voices fail here on a quiet machine too (load average under 1). It is not only a slowed
  machine (corrected).

- **Future ideas** (not for now; each is one control acting on the whole design, never per note):
  - **A "condition" or "tuning" choice:** a well-kept against a lived-in piano's tuning (the stretch, the unisons' spread, the beating).
    The owner, round 33: the low notes sound "perfect", "hardly any piano has low notes that sound that perfectly in tune".
    `piano33/README.md`, section 10, has what the model does there now.

## 1. The base, exactly as it is now

The instrument is **round 25's piano** (`piano25/piano25_render.cpp`, the model string `common25.full("r25")`, at the player:
`mic=playerR`). It is played as a block engine in the browser (round 26, `piano26/`), with two accepted changes. Every other engine
switch (`piano26/make_engine.py`'s `struct Sw`, set through `api.cpp`'s `setSwitch(id, v)`) is at its default, which is round 25's sound
to the bit.

| Switch | Setting | What it is | Round | Why |
|---|---|---|---|---|
| 24 `hammer29` | **2** | The hammer's felt from C6 up, carried on from B5's and crossfaded back into round 15's table by G6. Round 15 had spliced a felt ten times softer onto C6, so C6 to E6 were struck by a blow 50% longer (1.12 ms against B5's 0.75) and had "0 knock whatsoever". The trims are re-levelled (`piano29/relevel29.json`). | 29 | Owner, round 30: "C6 to E6 don't stick out that much anymore"; accepted. Their blind treble preference was never stated. |
| 28 `damper31` | **2** | The top damped octave's dampers less effective, F5 to E6. The T60 rises geometrically from 0.12 s to a nominal 1.5 s at E6, and the felt's low-pass eases by the same share (`gD`, `lpD` before round 17's FIR is fitted). E6 is still the last damped key and F6 the first undamped. | 31 | Owner, round 32: "I think maybe taper at 1.5s sounds best". |

On the page the base is `BASE_SW = [[24, 2], [28, 2]]` (`piano26/index.html`), sent with every engine. test26.py checks that line. In
native runs, pass `24=2,28=2`.

**Not in the base:**
- **Round 31's D2 fixes** (switches 26 and 27). The owner meant A2: "D2 sounded fine".
- **Every candidate after them:** the C5 fix, the A2 fix, the treble trims and the moving room.

## 2. The owner's standing rules for the study

- **Recordings are for research and diagnosis only.** Never match or fit to them, and never put one on a page or in the repository.
  The University of Iowa MIS Steinway B samples (Lawrence Fritts) are approved for diagnosis: download them outside the repository and
  delete them after. Nothing is derived from them, not even a target curve. They were last used in round 24.
- **Present a change as a ladder** (as is, then rungs) wherever it can be graded.
- **A blind section whenever the base would change:**
  - loudness-matched to -23 LUFS;
  - lettered;
  - one version heard twice;
  - orders differing between groups and points;
  - the key in a closed `<details>`.
- **Don't start a round until everything in the last one is answered** (the orchestrating session relays the owner's answers).
- **The page holds only the current round's switches** (round 32). Earlier switches stay in the engine and the tests.
- **No test bound or check is loosened** without the owner's word in the session. A check this round wrote may be corrected before it
  has run, with the reason.
- **No per-key patching** (the owner's, 10 Dec, round 33): "We should definitly be getting rid of per note patching, that is a bad
  idea. If we have an issue that arises on a single note, its most likely an issue from the full design since everything is dervied
  together (not always, somtimes it could be a single note issue if we messed up somewhere), so it will most likely be a full build
  issue."
  - No new per-key gains, EQ peaks, fills, levels or splices.
  - A problem heard on one key is first investigated as a fault in the shared design: the board, the bridge, the hammer law, the
    listener, the tables' smoothness.
  - A genuinely single-key fault, such as a data error in one table entry, is fixed at its source, and the write-up says so.
- **Credit research in `REFERENCES.md`,** under the round, one line on what it gave.
- **Nothing under `core/` or `web/scope.html` moves** in this study.
- **Pages:** no scripts or URLs from outside, and every audio reference present on disk.
- **Every new check is null-tested,** fed a known-wrong value on purpose.
- **Writing:** British spelling, comments in prose, and commit subjects that are imperative sentences.
- **Git:** push only to `claude/piano-c-round2`, and open no pull requests.
- **The playable artifact** is https://claude.ai/artifact/3TG5WqYtckr39YP2XdCFTZ. Republish it from `piano26/index.html`, with changed
  files passed as `files` with absolute `from` paths.

## 3. What has been tried, and what ruled it out

**The knock, rounds 19 to 32** (mostly C5 and C#5 in the string solo, at the player):

| Tried | Round | Result, and the evidence |
|---|---|---|
| Moving C5's and C#5's trim onto the fundamental | 19, 27 | Fixes the ratio, but C5 sounds like an EP (the EP test, f0 over partials 2 to 4, went to 34.7) and the trill jumps 4.4 dB. Owner: "more like an EP ... they jump in dB a lot". |
| Taking parts out one at a time (felt, hammer table, duplex, room, tilt, trims flat, voicing, knock and thump, direct sound, halo) | 20, 21 | No measure ranked the clips as the owner did (rank correlation about 0.5). No fix. |
| A smooth thump level; the treble voicing without its floor | 22 | The owner could not tell them from the base blind. Dropped. |
| Swapping the onsets between C5 and D5; filling the hollow; smoothing the voicing | 23 | Moved level mostly. No fix. |
| Every onset lower; knock and thump into the published ranges | 24 | Owner: D5 and the whole of A4 to D5 knock too, so it is how the register starts. Against Iowa (diagnosis only), our start is 14 dB too heavy in G4 to E5. |
| The thump rebuilt as the structure's resonances | 25 | The knock stayed at every rung. |
| Trims flat, voicing flat | 27 addendum | Owner: no change. Measured: a trim is one gain on the thud and the body alike, so the thud over the body cannot move. |
| C5's and C#5's drive from their neighbours' places | 27, 28 | Helps part way (rung 1). It has no physical basis as a fix. |
| Round 28's dip fill at the point (one peak at about 515 Hz) | 28 | C5's thud over body goes from 31 to 24. Not enough ("still knock more but it is closer"). |
| The board's loss near 500 to 600 Hz, times 3 or 6 | 29 | C5 gets worse (31 to 34 at x6), since the dip is a cancellation that broader modes deepen. C#5 30 to 23. Not proposed. |
| The listener averaged over a ball 10 or 20 cm across | 30 | No key's loudness moves by more than 1 dB. C5's dip is at the source. No help at the player. |
| The drive spread over the unison and the bridge's width | 32 | Each key's row changes by -45 or -28 dB, and C5's thud over body by under 0.1. At 523 Hz a unison is a point. |
| The room's seed (switch 25) | 30 | It moves the notches. Of ten seeds, the shipped one is the most even (local spread 2.97 dB against 3.2 to 3.8). |
| D2: the C2-C4 fill, and a blend across the bass bridge's break | 31 | Both work by the measure, but the owner meant A2. Dropped. |
| Every attack at the smooth trim, in both directions (32=4) | 32 | Fixes A2's attack, but B4 and D5 (trimmed far under the line) then attack hard: B4's thud over body goes from 15.5 to 24.3, and it gets 3 dB louder. It would need a refit of every trim. |
| The trim's excess above 0.6 f0 (a crossover, 32=1) | 32 | Only 5 dB off the thud, because C5's thud sits at 300 to 366 Hz, under the voice's own split. Loudness drops 2 dB. |

**C5's mechanism, as measured in round 32** (`piano32/study32.py`):
- **The thud:** in the string solo, C5's first 40 ms under 0.7 f0 is -11.1 dB, 16 dB over B4's and 20 over D5's. Its body is ordinary
  (-42.3, against B4's -42.8).
- **The board:** the response to an impulse at each key's place is the same from A4 to E5 within 2 dB at 40 to 450 Hz.
- **The trims:** C5 +7.3 dB and C#5 +5.2, against B4's -13.5 and D5's -8.0 (round 27's `dump27.cpp`).
- **Reading:** the trim makes up the board's dip at C5's fundamental and lifts the broadband blow with it. I have not proved the dip is
  the only reason for the trim; the trims come from an older loudness fit (`vt_n5`).

## 4. What is open

- **C5 and C#5.** Candidate: the page's "C5 fix" (`piano32/c5fix32.json`), not yet heard. At the player it does three things:
  - every key trimmed over the smooth trim line plays its first 15 ms at that line, and has its own trim by 30 ms (32=3);
  - round 28's fill (19=8.174, 20=515.09, 21=9.798);
  - C5's and C#5's plain levels (17=-4.685, 18=2.653).

  It takes C5's thud over body from 31 to 19 and C#5's from 30 to 16. The EP test stays within the neighbours' range, the loudness
  matches, and the trill steps are 1.5 dB at most. At the audience it is 32=3 alone. It is in the blind against the base.
- **A2.** Candidate: the page's "A2 fix" (`piano32/a2fix32.json`), not yet heard.
  - **What it does:** the board's peak at 219.9 Hz is cut (33=-12 at the player, -5 at the audience; Q 25), and A2 and A3 are
    re-levelled (36, 37), so their attacks come back. A2's onset over its tail goes from -8.8 to +3.1 dB.
  - **Costs:** trill steps at A2 near 4 dB (the base reads 2.9 and 0.7), and the neighbours 1.2 dB quieter.
  - **The sweep missed A2:** it never flagged A2 on the base.
  - **It overshoots:** in test26.py A2's onset ends 3.5 dB over its neighbours' mean, past the 3 dB bound the check set before it
    ran. That check fails, and is left failing; the bound was not changed. A smaller re-level, or Q, might land it.
- **B6.** At the player its fundamental sits in a notch of the room's short, fixed tail (11 dB left, 7 dB right; round 30). The board
  costs it 4 dB at the left. The moving room (switch 30) helps the measure only a little (onset over tail 9.1 to 8.6). The owner hasn't
  heard it; it is on the page.
- **The damper edge.** The 1.5 s taper is in the base. E6 still falls 14 dB in the first 150 ms after release even at 4 s. Held, E6
  falls about 16 dB over the same stretch while F6 rises (round 31). **Reading:** part of the edge is E6's and F6's unisons beating
  differently, not the dampers. E6's unison detuning (`st.offset`) is untried.
- **The treble's levels.**
  - **F#6:** 4.2 dB under F6 and G6 by loudness at the player. The trim is switch 29=1, on the page and unheard.
  - **The fall:** the owner hears the treble fall too steeply, but by K-weighted loudness over 0.8 s it falls 0.7 dB an octave from C5
    to C8, against 1.9 from C3 to B4. The fall eased 1 dB an octave is 29=2, on the page and unheard.
  - **E6:** heard as quieter, but it is not quieter by the meter at the player. **Reading:** its instant cut-off makes it sound shorter.
- **Unanswered by the owner:** round 29's blind treble preference, and room seed 11 for B6 (moot if the moving room is liked).
- **Also untried:**
  - A1's hammer contact step (+63%, 2.50 to 4.08 ms), and the steps at F#2, C#3 and A#5.
  - A refit of the trims with the attack at the smooth line (the honest form of 32=4).

## 5. The tools

- **The renderer:** `piano25/piano25_render.cpp`. Switches are substrings of the model string; `has()` is a substring search, so
  `+nolow16` also triggers `+nolow`. A confound like that happened once (round 25).
- **The engine:**
  - `piano26/make_engine.py` turns the renderer's text into `engine.cpp` by exact string replacements, each asserted to match once. A
    replacement aimed at text an earlier replacement changed must match the changed text.
  - It also embeds `tables.inc` and, from JSON, round 31's fill banks (`piano31/fill31.json`).
  - `piano26/api.cpp` maps switch ids 0 to 37.
- **The build:** `python3 piano26/build.py` writes `piano26/piano.wasm` (clang `--target=wasm32-wasi`, C++20, reactor) and
  `core/build/piano26/api`, the native CLI:

  ```
  api MODEL RATE SECS NOTES OUT [BLOCK [SWITCHES id=v,...]]
  ```

  NOTES holds lines of `on len key vel` and `pedal t v`; OUT is interleaved float32.
- **The page:** `piano26/index.html`, its AudioWorklet `piano26/worklet.js`, and the clips in `piano26/audio/`.
- **test26.py:** run it as `CHROME=/opt/pw-browsers/chromium python3 piano26/test26.py`, about 40 minutes and 150 checks or so, each
  nulled. It holds:
  - **parity:** native against the offline renderer to the bit; the worklet within a float32 step at peak;
  - **every switch moving the sound,** and the solos summing to the whole;
  - **each round's measures:** C5's thud standing out as built, the trill, round 30's B6 room notch, round 31's switches, round 32's
    fixes;
  - **the page:** only this round's switches, this round's trill pairs, the script parsing, every audio reference present;
  - **the cost:** underruns at 0, 8 and 16 voices.

  **The cost checks are machine-sensitive.** They failed in rounds 30 to 32 when the container had slowed: round 30's own build failed
  them in the same session, at an idle load of 47 to 54% against 34% when it had passed. Rerun them on a quiet machine before believing
  a failure.
- **The measures:**
  - `piano27/measure27.py`: `render`, `read`, and `lowband`, the thud (the first 40 ms under 0.7 f0, in dB).
  - `piano28/study28.py`: the trill (6 notes a second, the mean |step| in dB), the EP test, and `solve_level`, which solves C5's and
    C#5's plain gains to B4's and D5's loudness.
- **The sweep:** `piano30/sweep30.py`, `piano31/sweep31.py` and `piano32/sweep32.py`. All 88 keys at both points:
  - thud over body (string and whole);
  - onset over tail;
  - loudness;
  - brightness;
  - decay;
  - the board's path at f0, the 2nd and the 3rd from the key's own place;
  - the room's path at f0;
  - hammer contact (round 15's probe);
  - from round 31, the release (time to fall 20 dB).

  **The flags.** Each measure gets a deviation from a line through 12 neighbours, in robust spreads (1.4826 × MAD), plus steps. A key is
  listed for:
  - **cause and effect:** path at f0 over 2 spreads off its line, or a step, with thud or onset moved the matching way by over 0.5;
  - **heard alone:** over 3 spreads;
  - **the hammer:** a contact step over 5%;
  - **the damper:** a release step.

  **Its known weaknesses:**
  - **The thresholds:** they were lowered until four known keys flagged (C5, C#5, D5, B6). That is a fit, and B6 sits on its edge.
  - **False alarm:** B5 is one (the owner cleared it). Its numbers are stronger than B6's.
  - **Missed:** A2.
  - **Threshold flips:** a switch acting in one register flips keys elsewhere, because each threshold is a spread over the whole
    keyboard.
  - **Round 30's decay:** it was read from a note released at 0.9 s, so it included the damper for damped keys.
- **The fill and design scripts:**
  - `piano28/fill28.py`: round 28's fill.
  - `piano31/design31.py`: the C2-C4 fill, then `refine`. The engine reads `fill31.json` at build, so rebuild after a redesign, and
    use `refine --check` to verify without writing.
  - `piano32/a2fix32.py` and the C5 levels in `piano32/c5fix32.json`.
- **The blinds:** `piano29/blind29.py`, `piano31/blind31.py` and `piano32/blind32.py`, rendered with `study7.clip` and `safe` at -23
  LUFS. Check that the orders differ between points; one round needed a seed changed for it.
- **The board model:** `piano9/plate9.py`, generative mode shapes; `piano10/plate10.py` writes the rank-24 table the engine uses.
  `piano30/plate30.py` is the averaged listener (Rayleigh, round 11); `piano32/unison32.py` the spread drive. Each has a null that
  reproduces the shipped table.
- **Publishing:** the Artifact tool, publishing `piano26/index.html` to the URL above, passing `piano.wasm` and any new clips under
  `files` with absolute paths. Files left out are kept on the server.

## 6. Things that surprised me, or that I would distrust

- **The ear and the measures disagreed several times.**
  - **D2 and A2:** the sweep ranked D2 low and the ear seemed to put it first; it turned out to mean A2, which the sweep never flagged.
  - **B5:** the ear cleared it, but it measures stronger than B6, which the ear kept.
  - **E6:** heard quieter, but not quieter by the meter.
  - **The treble:** heard falling steeply, but it measures gently.

  **Reading:** the measures read level and onset ratios over fixed windows, and the ear also hears length, masking and attack quality.
- **C5, round 27 against round 32.** Round 27 concluded that a quiet body under a normal thud caused it. Round 32 measured the body
  ordinary and the thud 16 to 20 dB too loud. Both are true of the ratio, since the trim lifts both. Which framing helps depends on the
  fix.
- **The trims,** `vt_n5`, swing by about 20 dB between neighbours (B4 -13.5, C5 +7.3). They are an old loudness fit that makes up the
  path's dips and peaks with one broadband gain. **Reading:** that is the root of both C5 (over-trimmed, a loud attack) and A2
  (under-trimmed, a weak attack). A refit that applies the trim only to the sustained tone is the principled fix, and it is not done.
- **The room's tail** is a fixed 65 ms velvet filter, so every held partial meets a random gain. Seven keys at each point sit more
  than 10 dB down. Some (G#3, D2/D3) recur under every seed: they are the board's own output feeding the room, not the tail.
- **Dampers.** From C4 up, every damper stops its string in the same 0.12 s (`piano.h`: `damperT60`, `damped(key) = key < 89`), which
  no source supports. The taper's shape is my own, not measured. I found no published damper-by-key data.
- **A2's trill steps** stay near 4 dB whatever the level solve (over 0.8 s or on short notes). I can't explain why the trill measure
  reads the bass so unevenly (G#2-A2 is 2.9 on the base too).
- **A cost regression in my own work.** The first build of round 31 cost 4.5% more natively with every switch off: new branches sat
  ahead of the base's path. It was fixed, and the output is round 30's to the bit, but the browser's cost checks could not show it on
  the slowed machine.
- **Parity broke once in round 32.** One multiplication on the board's drive was regrouped (`0.7071 * (g * rest)` against `(0.7071 * g) *
  rest`), and the audience moved by 3.6e-12. The fix keeps the renderer's own grouping whenever the switch is off. Parity is to the bit,
  so any regrouping shows.
- **The engine's parity** with the renderer holds only with every new switch at its default. Each new switch is applied at a block's
  start or at the next note-on, as its comment says.
