# The piano, round 30: every key swept, B6's knock, the listener averaged over a small area (10 Dec)

    python3 web/docs/listening/lead-over-bed/piano30/plate30.py      # the averaged listening points' tables: tables/mic_*A5.txt, *A10.txt
    python3 web/docs/listening/lead-over-bed/piano30/study30.py      # sections 1 and 2: study30.json, about 40 minutes
    python3 web/docs/listening/lead-over-bed/piano30/sweep30.py      # section 0, the sweep: sweep30.json and flags30.json, about 25 minutes
    python3 web/docs/listening/lead-over-bed/piano30/page30.py       # the sweep onto the playable page

The owner, on round 29:
> "C6 to E6 don't stick out that much anymore, but now I realize that B6 has a similar issue to C5. and C#5"

**The base is now round 29's crossfaded hammer** (switch 24 = 2, the page's default; *As is* is still there). The owner's message
gave no preference between the versions in round 29's two blind treble sections, so which one they preferred is not known.
Above G6 the crossfade is complete, so every B6 reading is the same with either hammer.

## 0. Every key, swept: a list to confirm by ear

The owner asked for a sweep of all 88 keys for the causes behind C5, rather than finding them one at a time by ear. It is
`sweep30.py` (about 25 minutes on four cores; `--flags` redoes the flags without rendering). It is on the playable page as a figure
and a table, and the flagged keys are in the trill player, each against a neighbour.

**The measures.** Every key, at both points, with the crossfaded hammer:

- **thud:** round 27's thud over the note's own body, in the string solo and in the whole sound;
- **onset:** the onset over the tail, the measure that found B6;
- **loud:** the loudness;
- **thud, onset and loudness at three velocities:** p (40), mf (70) and f (110);
- **bright:** the brightness (the centroid over f0);
- **decay:** the fundamental's decay (T60 from the string solo's slope, 0.15 to 1.9 s);
- **board:** the gain at the played fundamental and its 2nd and 3rd partials, from the key's own drive place, through the board alone,
  at each ear;
- **room:** the same at the fundamental, through the room alone;
- **contact:** the hammer's contact time from round 15's probe, with the crossfade applied to its table as the engine applies it.

**The rule.** Each measure's deviation is how far a key lies off a straight line fitted to its twelve neighbours, in units of that
measure's own robust spread over the keyboard (1.4826 times the median absolute deviation, Hampel's). A step is flagged when it is
over 3 times the median of the twelve steps around it and over 2 robust spreads of all the steps. A key is listed for any of:

- **cause and effect:** its path at the fundamental (the board's or the room's, both ears' power) is over **2** spreads off its line, or
  steps, and its thud or onset moves the matching way by over **0.5** spread (a dip with more thud, a peak with less);
- **heard alone:** its loudness, brightness, decay, thud or onset is over **3** spreads off its line;
- **the hammer:** its contact time steps by over 5 per cent.

All of it is at mf.

**Getting there.** The first rule, 3 spreads on every measure with each velocity and each ear apart, flagged 69 of 88 keys. With about
ten measures, each two-sided, chance alone gives about 40. The paths at the 2nd and 3rd partials, the ears apart and the bass contact
times did most of the flagging. The bass hammer table is made in pieces, and its steps bend any line fitted across them. So those
measures are drawn but list nothing, contact time flags only on its steps, and the thresholds were lowered until the known keys flagged.

That is a fit to four keys. B6 sits exactly on it (room -2.0 spreads, onset +1.0), so the edge is soft and a key just under it is not
cleared.

**The checks.**

- **The four known keys flag:**
  - C5: board -3.3, with thud +2.3;
  - C#5: board -2.5, with thud +2.0;
  - D5: a 13.8 dB step up in the board path, with thud -1.9;
  - B6: room -2.0, with onset +1.0.
- **The null:** with the paths taken from the key an octave up, none of the four flags.
- **The splice:** C6 flags on the hammer as it was (a 50% contact step) and not with the crossfade.

Taking the *thud and onset* from an octave away still flags C5 and C#5. So what singles them out is the path, not the result. **C5 and
C#5 have the two deepest board dips of all 88 keys at the player.** The next three are D3 (-2.3), B5 (-2.3) and D2 (-2.2).

**Flagged at the player: 33 keys**, ranked here by what we would listen to first:

| Key | What flags it | Likely cause |
|---|---|---|
| **F#6** | loudness -10.7 spreads: **about 4.5 dB under its neighbours** | the voicing or the trims - the largest standout on the keyboard |
| **A1** | the hammer's contact steps **+63%** (2.50 to 4.08 ms) | a boundary in the bass hammer table - larger than C6's splice was |
| **C5, C#5** | board -3.3, -2.5, more thud | a cancellation in the board path at their drive place (known) |
| **B5** | board -2.3 and room -3.1, thud +1.9 and +2.2, onset +1.6 | C5's kind and B6's together: the likeliest new knock |
| **D3, D2** | board -2.3 and -2.2, onset +2.5 and +1.4 | C5's kind, in the bass |
| **G#3, A4** | room -3.7 and -2.3, a little more thud | B6's kind |
| **D5, G5** | the board path steps (+13.8, -11.5 dB) | D5 the thudless one beside C#5 (known); G5 its opposite |
| **F#2, C#3, A#5** | the hammer's contact steps +14%, -17%, -12% | boundaries in the hammer table |
| **C1, C2, C#2** | decay +6.8, +5.3, +4.6 spreads (longer) | the strings' own loss in the bass |
| **D#2, E2, A3, F#4, G4, F5, F#5, C2, D#6** | a peak in the board or room path, less thud or onset | the other side of C5: a thudless, fuller note |
| **C6, E6, A6, F#7, A#7, B7** | loudness off its line (-4.4 to +5.0 spreads, 1.3 to 2.1 dB) | the trims |
| **F7** | onset -3.1 | (unexplained) |

**At the audience: 24 keys.** C#5 flags there too (C5 does not), along with A4, D6 and A6 (C5's kind), and G#3, C3 and C4 (B6's
kind). The hammer's steps are the same at both points.

**The averaged listener against the sweep.** The same rule, on the measures that depend on where you stand:

| | Flags (base on the same measures) | Cleared | Added |
|---|---|---|---|
| player, 10 cm | 42 (44) | 2: A3's onset, F7's onset | 0 |
| player, 20 cm | 44 (44) | the same 2 | 2: B4's thud, C6's board |
| audience, 10 cm | 30 (29) | 3: A4, A6, D6 (board) | 4: A#3, A#6, A5, E5 (board) |
| audience, 20 cm | 31 (29) | 4: A4, A6, D6 (board), A6's thud | 6 |

It clears nothing of C5's kind at the player and moves the audience's flags about rather than removing them, so it is not proposed.

## 1. B6: mostly the room, a notch at its fundamental at the player

The same method as round 27. B6 does not knock the way C5 does. Its thud over its own body is no higher than its neighbours'
(string solo at the player: G6 16, G#6 15, A6 23, A#6 17, **B6 13**, C7 12, C#7 15, D7 3 dB). Its string is not quiet either: in
the string solo, B6's body is 8 dB louder than A#6's.

**Gain at each key's played fundamental from its own drive place**, through the board alone (string solo) and through the room
alone, each ear. Values are dB against the median of G6 to D7, at the player, measured with round 28's impulse.

| | G6 | G#6 | A6 | A#6 | B6 | C7 | C#7 | D7 |
|---|---|---|---|---|---|---|---|---|
| board, left | 0 | 0 | -4 | +1 | **-4** | +2 | -3 | +3 |
| board, right | 0 | +4 | -5 | -3 | **0** | -4 | +2 | +2 |
| room, left | -4 | +2 | -7 | +8 | **-11** | -2 | +4 | +6 |
| room, right | -3 | 0 | -2 | +6 | **-7** | 0 | +2 | +4 |

At the player, B6's fundamental (1984.8 Hz as played) falls in a notch of the room's response:

- about 20 dB deep and 20 Hz wide at the left ear (-38 dB at 1950 Hz, -60 at 1990);
- shallower at the right ear (-40 dB to -51 dB);
- present whichever key drives it, so it belongs to the room, not to B6's place on the bridge.

At the audience there is none: B6's room path there is +3 and +5 dB.

In the treble the room carries much of the sustain. With the room off, the onset over the tail rises by up to 6 dB: by 5 to 6 at A#6 and C7, but only 2.4 at B6, which had less room to lose. So a key
that loses its room bloom keeps its onset and loses part of its sustain, which is C5's shape (the attack standing over a thin
note) arrived at by another path.

Onset over tail (first 30 ms over 100-400 ms, dB, player, velocity 80), with each part of the sound left out:

| | F6 | F#6 | G6 | G#6 | A6 | A#6 | B6 | C7 | C#7 | D7 |
|---|---|---|---|---|---|---|---|---|---|---|
| whole | 8.9 | 5.9 | 10.9 | 6.7 | 8.2 | 7.1 | **9.1** | 6.3 | 9.2 | 6.4 |
| room off | 9.6 | 9.9 | 11.4 | 12.1 | 12.6 | 12.7 | **11.5** | 11.7 | 13.7 | 11.0 |
| tail off | 10.9 | 10.2 | 13.9 | 10.6 | 10.7 | 11.4 | **9.4** | 12.6 | 13.6 | 9.8 |
| thump off | 7.7 | 5.6 | 10.9 | 6.4 | 8.3 | 7.0 | 9.1 | 6.1 | 9.1 | 6.1 |
| knock off | 8.7 | 5.7 | 10.9 | 6.7 | 8.2 | 7.1 | 9.1 | 6.2 | 9.1 | 6.3 |

With the whole sound, B6 stands 2 to 3 dB over A#6 and C7. With the room off it sits below them; with the room's tail off it is
the lowest of the ten. The thump and the knock change nothing.

**The other suspects:**
- **The crossfade's end at G6:** above G6 both hammers are round 15's, and the readings are the same to the bit.
- **The halo from G#6:** B6's ring is no louder than A6's.
- **The damper boundary at F6:** two notes away. F6 itself does stand out (thud over body +4.7 against its six neighbours), which
  may be the next thing heard.

**Why the room has a notch there.** The room's tail is round 14's velvet noise from 15 to 80 ms, a fixed filter 65 ms long, summed
with the early reflections. Any such filter gives a held tone a gain of its own at each frequency, with notches about as narrow as
the inverse of its length. A real room's response is like that too (Schroeder's statistics, in REFERENCES.md); ours is short and
static, so the notches are wide enough to take a whole fundamental. Measured against each key's own third-octave level:

- at the player, B6 sits at -9.6 dB;
- 7 keys at the player and 7 at the audience sit more than 10 dB down, the deepest G#3 (-18.5);
- C5 is one of them at the player (-11.3), which adds to the board's dip there.

**Another seed only moves the notches (switch 25, on the page as a probe).** The tail drawn from sixty other seeds moves B6's and
C5's notches. Some recur whatever the seed: G#3 and D2/D3 come from the board's own output that feeds the room.

Onset over tail against the six neighbours, A0 to C8, player:

| Seed | Spread (sd, dB) | Keys over +3 dB | B6 | Treble (G5 up) spread |
|---|---|---|---|---|
| **0 (shipped)** | **2.97** | **10** | +2.2 | 2.41 |
| 1 | 3.78 | 12 | -3.5 | 4.68 |
| 3 | 3.26 | 10 | -1.7 | 2.20 |
| 9 | 3.49 | 14 | +1.0 | 2.97 |
| 11 | 3.39 | 14 | -0.3 | 3.48 |
| 24 | 3.45 | 11 | -2.3 | 3.79 |
| 41 | 3.36 | 14 | -2.9 | 3.45 |
| 46 | 3.69 | 16 | -3.5 | 3.51 |
| 50 | 3.75 | 16 | -6.3 | 4.30 |
| 52 | 3.22 | 16 | -3.4 | 2.99 |

The shipped draw is the most even of the ten across the keyboard. So no seed is proposed. Seeds 11 and 3 are on the page only to
ask the ear whether B6 is the room; *Room: Off* asks the same question more bluntly.

A fix would make the room's response to a held tone smoother rather than choose where its notches fall. One way is a longer, denser
tail. Another is a listener who moves a few millimetres, so a notch wanders instead of sitting on a note; that is section 2's
averaging done over the room rather than the board. Neither was built this round.

## 2. The listener averaged over a small area: no help at the player

`plate30.py` replays round 11's Rayleigh integral (`plate11.weights`). Each listening point becomes a ball of points on a cubic grid
(spacing half the radius, 33 points), and their complex pressures are added. The ball's radius is the ladder:

- **5 cm**: a ball 10 cm across;
- **10 cm**: a ball 20 cm across, about a head.

Its null: at a radius of nought it gives the shipped tables to the last digit. The page offers the four averaged points beside
Player and Audience.

**Thud over its own body** (dB), A4 to E5 and G6 to D7, string solo:

| | A4 | A#4 | B4 | C5 | C#5 | D5 | D#5 | E5 | G6 | G#6 | A6 | A#6 | B6 | C7 | C#7 | D7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| player | 18 | 24 | 16 | **31** | **30** | 8 | 19 | 25 | 16 | 15 | 23 | 17 | 13 | 12 | 15 | 3 |
| player, 10 cm | 18 | 24 | 16 | **31** | **30** | 8 | 19 | 25 | 16 | 15 | 22 | 16 | 13 | 12 | 15 | 3 |
| player, 20 cm | 18 | 24 | 16 | **30** | **31** | 8 | 19 | 24 | 16 | 15 | 22 | 16 | 13 | 12 | 15 | 3 |
| audience | 21 | 16 | 16 | 18 | **27** | 21 | -3 | 2 | 21 | 23 | 39 | 12 | 4 | 16 | 10 | 1 |
| audience, 10 cm | 21 | 16 | 17 | 19 | **27** | 22 | -3 | 2 | 21 | 23 | 38 | 13 | 4 | 17 | 11 | 2 |
| audience, 20 cm | 22 | 17 | 18 | 20 | **23** | 22 | -2 | 2 | 20 | 22 | 35 | 15 | 5 | 16 | 11 | 2 |

The whole sound's thud table moves by 1 dB at most at either point. The audience's C#5 standout halves at 20 cm, from +11.2 dB
over the rest to +5.1.

**The trill** (mean level step, dB) and the **EP test** (fundamental over partials 2-4, dB):

| | B4-C5 | C5-D5 | C#5-D5 | C#5-C5 | A#6-B6 | B6-C7 | EP C5 | EP C#5 |
|---|---|---|---|---|---|---|---|---|
| player | 0.3 | 0.6 | 0.6 | 0.2 | 1.2 | 0.2 | 6.6 | 9.7 |
| player, 10 cm | 0.5 | 0.5 | 0.7 | 0.4 | 1.2 | 0.1 | 6.9 | 9.6 |
| player, 20 cm | 0.5 | 0.6 | 0.9 | 0.4 | 1.5 | 0.1 | 9.3 | 9.8 |
| audience | 1.0 | 2.2 | 4.2 | 2.9 | 5.8 | 1.8 | -0.9 | 1.7 |
| audience, 20 cm | 1.1 | 2.3 | 4.3 | 2.9 | 5.7 | 1.7 | -3.3 | 1.0 |

**The register, A0 to C8, against the point's own base:**

| | Loudness, largest change | Centroid, largest change | Top octave: loudness, centroid |
|---|---|---|---|
| player, 10 cm | 0.3 dB | 1.8% | 0.0 dB, +0.3% |
| player, 20 cm | 1.0 dB | 5.6% | 0.0 dB, -1.0% |
| audience, 10 cm | 0.7 dB | 3.3% | 0.0 dB, -0.2% |
| audience, 20 cm | 0.5 dB | 4.5% | 0.0 dB, 0.0% |

The top octave does not darken.

**Why it does not reach C5.** Round 27 found C5's and C#5's dips in the board's drive: a cancellation between modes at their own
place on the bridge, the same in both ears. Moving the ear does not undo a cancellation made at the source. **Round 28's fill is
still needed**: at the player, C5's string-solo thud over body is 31 without it and 24 with it, with or without averaging.

## 3. The page

- The crossfaded hammer is the default.
- Four averaged listening points sit beside Player and Audience.
- *Room: its tail drawn again* is a probe, not a proposal.
- The trill player has A#6-B6 and B6-C7, and a group of the 33 flagged keys, each against a neighbour (its stop now lets go of
  every key any pair plays).
- *Every key, swept*: the figure (each measure's deviation per key, the flags in orange, each bar's number on hover) and the table of
  flagged keys with their likely causes.

**No blind this round.** Nothing new is proposed for the base. The crossfaded hammer was blinded in round 29's treble sections,
and its preference there is still to hear.

`test26.py` gained:
- **B6's notch:** at each ear the room is over 8 dB under A#6's and C7's, and over 5 dB deeper than the board's. Its null is the
  audience, which must not read as a notch.
- **The page's new options:** their null is an option the page lacks.
- **The averaged tables:** they differ from their point's own. Their null is a table against itself.
- **Switch 25 and the four points move the sound.**
- **The sweep:** the four known keys flag; with the paths taken an octave away none does (its null); the C6 splice flags on the
  hammer as it was and not crossfaded; the flagged list and the trill player's group agree.
- **The page's script parses** (`node --check`). This round's own edit had put a comment that swallowed the end of `stopTrill`, and
  nothing caught it. Its null: the script cut in half does not parse.
