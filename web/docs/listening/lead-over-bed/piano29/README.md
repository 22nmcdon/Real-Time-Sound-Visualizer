# The piano, round 29: the board's loss near 500-600 Hz, and the hammer splice at C6 (10 Dec)

    python3 web/docs/listening/lead-over-bed/piano29/study29.py      # every change read by round 28's tables: study29.json
    python3 web/docs/listening/lead-over-bed/piano29/blind29.py      # the blind: piano26/audio/blind29-*.mp3

The owner, on round 28:
> "Yeah we should, they both still knock more but it is closer now. Another thing I notice here, C6-E6 all have 0 knock whatsoever so
> they stick out quite a bit"

## 1. The board's loss near 500-600 Hz: it does not fix C5, and helps C#5 only part way

The change, switch 23: every mode of the board between 380 and 760 Hz is given more loss, by a factor that is full from 460 to 640 Hz with
a raised-cosine taper to either end. Each mode's power is kept: its pole moves in, and all its output weights (the board's own and the
listening points') rise by sqrt((1 - r'^2) / (1 - r^2)). The same for every key, and nothing from any recording.

**The gain at each key's own fundamental, from its own place, at the player** (dB against the median, impulse drive, string solo):

| Loss | F#4 | G4 | G#4 | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 | F5 | F#5 | G5 | G#5 | Spread |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| x1 (base) | +15 | +16 | 0 | +4 | -4 | -4 | **-12** | **-6** | +7 | +1 | -1 | +6 | +7 | -4 | -12 | 8.1 |
| x3 | +15 | +15 | +2 | 0 | -4 | -6 | **-21** | **-8** | +5 | +2 | -2 | +3 | +5 | -3 | -12 | 9.1 |
| x6 | +16 | +16 | +5 | -3 | -4 | -6 | **-15** | **-5** | +3 | +2 | 0 | +1 | +5 | -2 | -10 | 8.2 |

C5's dip is not a gap between modes that more overlap would fill. It is a cancellation between neighbouring modes of opposite sign, at
C5's place on the bridge and the player's ears; broader modes cancel more, so it deepens. It is in both ears (left -7, right -18 dB).
More modes, the other way to raise the overlap, would need the board's drive table (built for its 256 modes) made again. That was not
attempted.

**Round 28's tables, A4 to E5:**

Thud over its own body, string solo, player:

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 18 | 24 | 16 | 31 | 30 | 8 | 19 | 25 |
| board loss x3 | 20 | 23 | 15 | 38 | 28 | 8 | 15 | 20 |
| board loss x6 | 24 | 24 | 15 | 34 | 23 | 10 | 13 | 16 |

Thud over its own body, whole sound, player:

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 34 | 38 | 43 | 38 | 36 | 33 | 37 | 43 |
| board loss x3 | 34 | 39 | 43 | 42 | 40 | 32 | 34 | 41 |
| board loss x6 | 37 | 40 | 44 | 44 | 33 | 34 | 33 | 38 |

Thud over its own body, string solo, audience:

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 21 | 16 | 16 | 18 | 27 | 21 | -3 | 2 |
| board loss x3 | 21 | 16 | 16 | 19 | 22 | 11 | -1 | -0 |
| board loss x6 | 21 | 16 | 16 | 19 | 17 | 9 | 1 | -1 |

The trill (mean level step, dB, player) and the EP test (fundamental over partials 2-4, dB, player):

| | B4-C5 | C5-D5 | C#5-D5 | C#5-C5 | EP C5 | EP C#5 |
|---|---|---|---|---|---|---|
| base | 0.3 | 0.6 | 0.6 | 0.2 | 6.6 | 9.7 |
| board loss x3 | 0.7 | 1.6 | 1.8 | 0.4 | -1.2 | 4.4 |
| board loss x6 | 0.5 | 0.4 | 0.7 | 0.9 | -6.1 | 12.6 |

**The rest of the register** (loss x6 against the base, every key A0 to C8): the level and the centroid are unchanged (within 0.5 dB and 3
per cent) everywhere but A0 (-0.0 dB, +4%), A#0 (+0.3 dB, +4%), B0 (+0.1 dB, +6%), C1 (+0.1 dB, +5%), D3 (-0.4 dB, -9%), G3 (+1.0 dB, +15%), A3 (+0.0 dB, +5%), A#3 (+1.6 dB, +14%), B3 (+2.8 dB, +2%), C4 (+0.1 dB, +6%), C#4 (+1.1 dB, +4%), D4 (+2.5 dB, +11%), D#4 (+2.1 dB, +4%), E4 (+1.7 dB, -2%), F4 (+1.5 dB, -9%), F#4 (+0.1 dB, -11%), G4 (+1.9 dB, -2%), G#4 (+2.2 dB, -22%), A4 (-2.4 dB, +8%), A#4 (-1.1 dB, +19%), C5 (-1.0 dB, +30%), C#5 (+1.8 dB, -4%), D#5 (+3.1 dB, -3%), E5 (+0.6 dB, -8%), F5 (-4.9 dB, +25%), G5 (+1.8 dB, -13%), G#5 (-0.8 dB, +5%), C6 (-1.0 dB, -6%), D6 (+0.6 dB, +3%) - the keys whose partials fall in the window.

**What it says.**
- The loss helps C#5 part way (30.1 to 23.4 at x6, string solo, player) and makes C5 worse (31.2 to 34.4).
- It thins C5's fundamental (the EP test: 6.6 to -6.1).
- With round 28's dip fill as well, C5 28.7 and C#5 20.8, but trill steps of 2 to 2.4 dB.
- **Rung 2's fill does not become unnecessary: the loss does not do its job.** The board change is on the page as a switch (x3, x6) to
  hear, not proposed.

**The non-key-specific way left** is the listener, not the board. Round 11's listening points are two points in space, and a zero at a
point is sharp. A receiver averaged over a small area - the ear and head are not points - would smooth the cancellations that the
Rayleigh integral (`piano11/plate11.py`) puts at single points, for every key alike. It would mean new weights from that integral. It is
not attempted until the owner has heard this round.

## 2. C6 to E6: round 15's hammer splice at C6

**What drops out at C6.** Round 27's thud over body shows no dead run there (the tables below), and nor do the keybed knock (19 to 24 dB
under the note from G5 to C#7) or the thump. The candidates the brief named:

| Candidate | At the boundary |
|---|---|
| Damper | `damped()` stops at F6 (key 89), not C6 |
| Halo | starts at G#6 |
| Thump crossover | 0.7 f0 at every key, smooth |
| Board's drive | the smooth drive's 1.1 kHz crossover, which C6's fundamental (1047 Hz) crosses |
| Voicing table | ends at C6, on its +20 dB ceiling, with C6's trim at -22 dB to match |
| **Hammer table** (`hr_lt15`) | **a step exactly at C6** |

The hammer table holds the step:

| | G5 | G#5 | A5 | A#5 | B5 | **C6** | C#6 | D6 | D#6 | E6 | F6 | F#6 | G6 | G#6 | A6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Felt K (1e9) | 17 | 21 | 25 | 34 | 45 | **4.5** | 5.2 | 6.1 | 7.1 | 8.0 | 9.0 | 10 | 12 | 15 | |
| Contact at mf, as built (ms) | 0.98 | 0.90 | 0.88 | 0.77 | 0.75 | **1.12** | 1.02 | 0.98 | 0.96 | 0.92 | 0.90 | 0.85 | 0.77 | 0.73 | 0.69 |
| Brightness (centroid over f0) | 1.4 | 1.3 | 1.4 | 1.5 | 1.5 | **0.8** | 0.9 | 0.9 | 1.0 | 0.9 | 1.0 | 0.9 | 1.0 | 1.0 | |

Round 15 (`piano15/extend15.py`) carried the lighter research hammer on from C6. It solved each key's felt so the contact time matched
the old, twice-as-heavy fitted hammer's. A lighter hammer with that contact needs a felt ten times softer. So C6 to E6 are struck by a
blow half as long again as B5's, softer and darker. The contact comes back under B5's only at G6, which is exactly the run the owner
heard as having no knock. **It is a splice fault, not a voicing choice.**

**The fix, a change to the boundary** (switch 24), as a ladder:
1. **Carried on:** the felt from C6 up continues B5's, at the research hammer's own slope from C5 to B5 (round 15's starting point before
   its refit). Contacts B5 0.75, C6 0.71, C#6 0.62, and on down to 0.38 ms at C7 (as built 0.60): the whole top harder.
2. **Crossfaded (proposed):** that, blended in log into round 15's own felt by G6. Contacts B5 0.75, C6 0.71, 0.67, 0.69, 0.71, 0.73,
   F6 0.77, G6 0.77; the largest step 0.04 ms against the splice's +0.37 at C6. From G6 up, nothing changes.

Each re-levels the trims of C6 to C8 by the loudness change it measures (`relevel29.json`, at mf), so each key keeps its loudness. Every
earlier change of hammer had its trims refit. The fix itself is the hammer's boundary, not a trim.

Thud over its own body, C5 to A6 (string solo and whole, player; whole, audience):

| | G5 | G#5 | A5 | A#5 | B5 | C6 | C#6 | D6 | D#6 | E6 | F6 | F#6 | G6 | G#6 | A6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base, solo, player | 21 | 26 | 15 | 15 | 28 | 16 | 31 | 21 | 22 | 11 | 19 | 13 | 16 | 15 | 23 |
| base, full, player | 39 | 41 | 40 | 42 | 48 | 44 | 40 | 45 | 36 | 41 | 44 | 42 | 37 | 38 | 39 |
| base, full, audience | 24 | 26 | 28 | 31 | 25 | 35 | 17 | 34 | 27 | 35 | 24 | 32 | 29 | 43 | 19 |
| hammer carried on from B5, solo, player | 21 | 26 | 15 | 15 | 28 | 13 | 27 | 17 | 18 | 8 | 16 | 10 | 14 | 12 | 20 |
| hammer carried on from B5, full, player | 39 | 41 | 40 | 42 | 48 | 46 | 44 | 48 | 38 | 39 | 44 | 41 | 38 | 37 | 41 |
| hammer carried on from B5, full, audience | 24 | 26 | 28 | 31 | 25 | 33 | 23 | 36 | 28 | 34 | 23 | 30 | 29 | 43 | 20 |
| hammer crossfaded into round 15's by G6, solo, player | 21 | 26 | 15 | 15 | 28 | 13 | 27 | 18 | 19 | 10 | 18 | 12 | 16 | 15 | 23 |
| hammer crossfaded into round 15's by G6, full, player | 39 | 41 | 40 | 42 | 48 | 46 | 44 | 47 | 37 | 40 | 43 | 42 | 37 | 38 | 39 |
| hammer crossfaded into round 15's by G6, full, audience | 24 | 26 | 28 | 31 | 25 | 33 | 23 | 36 | 27 | 34 | 23 | 32 | 29 | 43 | 19 |

The thud measure does not see the boundary: it reads the low end, and the hammer changes the attack's edge. With either rung, re-levelled,
C6 to D6 are brighter: centroid +45 to +90 per cent, back toward B5's (1.5 times f0). The level is within 0.3 to 2 dB of the base. The
crossfade leaves G6 up unchanged; carried-on brightens the whole top a little. The owner's ear, and the contact time's continuity, are the
tests here.

## On the page, the blind, the tests

**On the page:** "Board: more loss near 500-600 Hz" (as is, x3, x6) and "Hammer from C6 up" (as is, carried on, crossfaded). The trill
player now has B5-C6 and E6-F6.

**The blind, by what each change reaches.** The phrase and the chords stay under C6, so:
- the board's loss is heard against the base on the phrase and the four chords;
- the hammer rungs on a treble line, G5 up to A6 and down.
One version twice in each, -23 LUFS, the orders differing, the key in a closed details element.

**`test26.py`** has 84 checks; each new switch moves the sound. In the last run two failed, each a single underrun: one with the engine
idle, one at 16 voices. This machine was about 30 per cent slower than yesterday's (round 28's build idles at a median 0.88 ms here against
0.67 then; round 29's 0.89). In the same run round 28's build had 11 over-budget blocks idle to round 29's none, so the changes add no
cost. They are reported as they are; no bound was loosened.

No external recordings were used, and nothing was fitted to the Iowa samples.
