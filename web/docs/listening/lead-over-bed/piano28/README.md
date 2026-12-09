# The piano, round 28: fixing C5's and C#5's knock in the board's path (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano28/fill28.py     # the dip fill, from our own board model: fill28.json
    python3 web/docs/listening/lead-over-bed/piano28/study28.py    # every rung read three ways: study28.json
    python3 web/docs/listening/lead-over-bed/piano28/blind28.py    # the blind (rungs 2 and 3 change every key): piano26/audio/blind28-*.mp3

The owner, on round 27's two switches:
> "lifting the fundamental did fix it in that it removed the knock, but now those keys sound different then the other ones, more like an
> EP, and if you play them and a surrounding note in a trill they jump in dB a lot. The trims from the neighbours also removed it as well,
> but it makes them too quiet."

## A note on the brief before the results

The brief built rung 1 on the reading that the owner found "the neighbours' places" switch removed the knock. The owner's words name the
**trims** from the neighbours. Their own earlier test (round 27's addendum) showed a trim cannot change the knock as the ear judges it, the
thud over the note's own body. Trimming the notes down made them quiet enough that the knock is less heard, nothing more.

The places switch had measured no better: C5 33.6, C#5 24.0, against 31.2 and 30.1. Rung 1 was built as asked all the same, and it reads
as that predicted.

## The ladder

On the playable page as "C5 and C#5: board fix (round 28)":

- **Rung 1.** C5 and C#5 drive the board from B4's and D5's places on the bridge, each with a plain level gain that brings its loudness
  level with B4's and D5's mean. The gains are solved by the loudness measure at mf: player C5 +0.2, C#5 +4.8 dB; audience +0.6 and -3.7.
- **Rung 2.** The dip in the board's response at the listening point, gently filled for every key, with no change to the drive points.
  It is derived from our own board model (`fill28.py`), nothing from any recording:
  - The engine's diagnosis switch makes each voice a unit impulse into the board at its key's place. The string solo, averaged over the
    eight places of A4 to E5, is the board's response at the point.
  - The fill is that response's shortfall (smoothed over a sixth of an octave) under its trend (an octave), between 430 and 650 Hz. Its
    largest value is the gain, where it falls is the centre, and its width at half gain sets the Q, for one peaking EQ (Bristow-Johnson's).
  - Player: +8.2 dB at 515 Hz, Q 9.8 (53 Hz wide). Audience: +7.8 dB at 464 Hz, Q 5.7.
  - The dip is narrow at the player, so the fill is too, though it is the gentlest single filter that fills it.
- **Rung 3.** Both, the levels solved again with the fill on: player C5 -3.9, C#5 +3.8 dB.

### Thud over its own body, string solo, at the player (dB; round 27's table)

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 17.5 | 23.9 | 15.5 | 31.2 | 30.1 | 8.5 | 18.7 | 25.4 |
| lift the fundamental (round 27) | 17.5 | 23.9 | 15.5 | 14.3 | 16.3 | 8.5 | 18.7 | 25.4 |
| trims from the neighbours (round 27) | 17.5 | 23.9 | 15.5 | 31.2 | 30.1 | 8.5 | 18.7 | 25.4 |
| rung 1: neighbours' places + level | 17.5 | 23.9 | 15.5 | 33.6 | 24.0 | 8.5 | 18.7 | 25.4 |
| rung 2: the dip fill | 16.7 | 22.3 | 14.1 | 24.0 | 27.9 | 7.5 | 18.8 | 25.7 |
| rung 3: both | 16.7 | 22.3 | 14.1 | 27.6 | 21.4 | 7.5 | 18.8 | 25.7 |

### Thud over its own body, whole sound, at the player (dB; round 27's table)

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 34.4 | 37.7 | 43.4 | 38.0 | 36.0 | 33.4 | 36.5 | 42.5 |
| lift the fundamental (round 27) | 34.4 | 37.7 | 43.4 | 28.7 | 32.3 | 33.4 | 36.5 | 42.5 |
| trims from the neighbours (round 27) | 28.9 | 31.1 | 39.0 | 43.9 | 43.6 | 29.7 | 32.4 | 41.2 |
| rung 1: neighbours' places + level | 34.4 | 37.7 | 43.4 | 38.4 | 41.8 | 33.4 | 36.5 | 42.5 |
| rung 2: the dip fill | 34.0 | 38.0 | 43.0 | 31.7 | 36.3 | 32.8 | 36.9 | 42.0 |
| rung 3: both | 34.0 | 38.0 | 43.0 | 35.3 | 42.5 | 32.8 | 36.9 | 42.0 |

### Thud over its own body, string solo, at the audience (dB; round 27's table)

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 20.7 | 16.0 | 16.3 | 18.3 | 27.4 | 20.7 | -2.9 | 2.1 |
| lift the fundamental (round 27) | 20.7 | 16.0 | 16.3 | 1.3 | 15.4 | 20.7 | -2.9 | 2.1 |
| trims from the neighbours (round 27) | 20.7 | 16.0 | 16.3 | 18.3 | 27.4 | 20.7 | -2.9 | 2.1 |
| rung 1: neighbours' places + level | 20.7 | 16.0 | 16.3 | 19.6 | 23.3 | 20.7 | -2.9 | 2.1 |
| rung 2: the dip fill | 19.6 | 12.9 | 13.6 | 16.0 | 27.0 | 20.9 | -1.4 | 5.5 |
| rung 3: both | 19.6 | 12.9 | 13.6 | 17.3 | 22.5 | 20.9 | -1.4 | 5.5 |

### Thud over its own body, whole sound, at the audience (dB; round 27's table)

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 28.7 | 21.9 | 26.8 | 37.4 | 26.3 | 32.5 | 21.1 | 29.3 |
| lift the fundamental (round 27) | 28.7 | 21.9 | 26.8 | 32.5 | 27.1 | 32.5 | 21.1 | 29.3 |
| trims from the neighbours (round 27) | 25.2 | 15.3 | 22.0 | 41.0 | 35.2 | 29.6 | 16.6 | 27.1 |
| rung 1: neighbours' places + level | 28.7 | 21.9 | 26.8 | 37.3 | 28.9 | 32.5 | 21.1 | 29.3 |
| rung 2: the dip fill | 28.9 | 22.6 | 27.4 | 39.0 | 26.4 | 32.7 | 21.1 | 28.7 |
| rung 3: both | 28.9 | 22.6 | 27.4 | 39.2 | 29.1 | 32.7 | 21.1 | 28.7 |

### The trill: the mean level step at each change of note (dB, the whole sound; 6 notes a second at mf)

| | Player B4-C5 | C5-D5 | C#5-D5 | C#5-C5 | Audience B4-C5 | C5-D5 | C#5-D5 | C#5-C5 |
|---|---|---|---|---|---|---|---|---|
| base | 0.3 | 0.6 | 0.6 | 0.2 | 1.0 | 2.2 | 4.2 | 2.9 |
| lift the fundamental (round 27) | 4.5 | 4.4 | 4.3 | 1.3 | 4.6 | 6.0 | 7.0 | 2.8 |
| trims from the neighbours (round 27) | 4.2 | 5.9 | 5.7 | 0.7 | 3.8 | 5.5 | 3.4 | 2.5 |
| rung 1: neighbours' places + level | 0.6 | 0.2 | 2.0 | 1.6 | 1.0 | 2.3 | 3.8 | 2.4 |
| rung 2: the dip fill | 1.9 | 1.2 | 0.6 | 1.4 | 0.9 | 2.3 | 4.2 | 2.9 |
| rung 3: both | 1.5 | 1.0 | 1.4 | 1.8 | 0.9 | 2.5 | 3.7 | 2.2 |

### The "EP" test: the fundamental over partials 2 to 4 in the body (dB, the whole sound at the player)

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 |
|---|---|---|---|---|---|---|---|---|
| base | 13.7 | 8.4 | 1.8 | 6.6 | 9.7 | 22.2 | 19.4 | 0.9 |
| lift the fundamental (round 27) | 13.7 | 8.4 | 1.8 | 34.7 | 28.1 | 22.2 | 19.4 | 0.9 |
| trims from the neighbours (round 27) | 14.9 | 8.4 | 1.2 | 12.9 | 12.2 | 21.8 | 20.0 | -0.5 |
| rung 1: neighbours' places + level | 13.7 | 8.4 | 1.8 | 1.8 | -1.0 | 22.2 | 19.4 | 0.9 |
| rung 2: the dip fill | 14.0 | 8.2 | 3.2 | 13.5 | 9.5 | 22.8 | 19.0 | 1.8 |
| rung 3: both | 14.0 | 8.2 | 3.2 | 10.7 | -0.6 | 22.8 | 19.0 | 1.8 |

## What it says

- **The measures hear what the owner heard.**
  - Lift-the-fundamental puts C5's fundamental 34.7 dB over its next partials, against 1.8 at B4 and 22.2 at D5: the EP.
  - It makes C5 7 dB louder and C#5 3 dB, so the trill steps go from 0.3 to 0.6 dB in the base to about 4.4.
  - The neighbours' trims leave the thud over the body as it was and make the notes 13 dB quiet.
- **No rung removes the knock by this measure.**
  - **Rung 2** (the dip fill) does the most for C5. In the string solo C5 falls from 31.2 to 24.0, within the rest of A4 to E5 (at most
    25.4), with its fundamental moved toward its neighbours', not past them (13.5). But C#5 only falls from 30.1 to 27.9. Its dip is at
    554 Hz at its own place on the bridge, which the average over eight places does not show, so a fill that is not key-specific does not
    reach it.
  - **Rungs 1 and 3** keep the notes level (trill steps of 0.2 to 2.0 dB) but thin C#5's fundamental (-1.0 and -0.6). They leave C5's
    thud over its body at 33.6 and 27.6.
  - In the whole sound at the player, the base reads C5 38.0 and C#5 36.0. Rung 2 reads 31.7 and 36.3.
- **So the fix belongs in the board, but one filter at the point cannot make it.** Each key's own drive into the board meets its own
  modal cancellations at the player: C5's sits near 515 Hz in the average, C#5's at 554 Hz only from its own place. A fix that is not
  key-specific has to make the board's response less ragged there. For example, more modes near 500 to 600 Hz or a higher loss there, so
  that no drive point falls in a narrow notch: a change to the board model, measured by this round's tables. That is not attempted until
  the owner has heard these rungs.

## On the page

- The ladder switch "C5 and C#5: board fix (round 28)" carries the rung parameters for each listening point.
- The trill player: pairs B4-C5, C5-D5, C#5-D5, C#5-C5, and A4-B4 as a pair with no suspect; 2 to 14 notes a second; the velocity slider's.
- The blind section: the base, rung 2 and rung 3, on the phrase and the four pedalled chords, at both points.

`test26.py` holds 80 checks, all passing in the last run. The new ones:
- each new switch moves the sound;
- the trill's step under 1 dB as built at the player, and over 3 dB with lift-the-fundamental (the null: the jump the owner heard).
The rungs' own figures are reported, not held: the ear decides.

**The idle dropout** of round 27's last run was one underrun in 30 s in `test26.py`'s cost test, with the engine running in the worklet
and nothing played. It is in the audio path (the worklet calling the engine), not the page's own code, which renders no sound. The engine's
arithmetic is not the cause: idle, it does the same work every block (in Node, a median 0.67 ms of the 2.9 ms block, 0.95 ms at the 99.9th
percentile, no allocation). But even there 2 blocks in 30 s ran over (at most 4.0 ms), so the host stalls the thread now and then. In
Chromium on this 4-CPU machine such a stall shows as a rare underrun. This round's run had none.
