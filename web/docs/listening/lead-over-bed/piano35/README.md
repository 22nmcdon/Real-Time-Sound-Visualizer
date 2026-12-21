# The piano, round 35: each of round 34's steps alone, a meter that hears a tone once, and C5 found (21 Dec)

    python3 web/docs/listening/lead-over-bed/piano26/build.py        # the engine (switches 52 and 53 are this round's; solo 8 a diagnosis)
    python3 web/docs/listening/lead-over-bed/piano35/meter35.py      # the new loudness meter's nulls, and the old one's fault beside them
    python3 web/docs/listening/lead-over-bed/piano35/calibrate35.py  # the ring's and the room's gains by loudness: calibrate35.json
    python3 web/docs/listening/lead-over-bed/piano35/steps35b.py     # each step alone, and round 34 less each step: steps35b.json
    python3 web/docs/listening/lead-over-bed/piano35/where35.py      # where the string's key-to-key unevenness is made: where35.json
    python3 web/docs/listening/lead-over-bed/piano35/after35.py      # which part after the string makes it: after35.json
    python3 web/docs/listening/lead-over-bed/piano35/strike35.py     # the strike point placed on the whole string: strike35.json
    python3 web/docs/listening/lead-over-bed/piano35/tables35.py     # round 35's trims, fitted on the base to the string alone: tables/vt_s35.txt
    python3 web/docs/listening/lead-over-bed/piano35/room35.py       # the room by register: room35.json
    python3 web/docs/listening/lead-over-bed/piano35/boom35.py       # C5's boom: what String only is, and what in it booms
    python3 web/docs/listening/lead-over-bed/piano35/ring35.py       # the ring on B4 and C5: the board's modes at 560 and 593 Hz
    python3 web/docs/listening/lead-over-bed/piano35/tail35.py       # the pedalled chord's tail: what moves in it

The owner, after round 34 (`../piano34/owner-answers.md`): round 34's treble thin and metallic, its lowest notes synthetic but
better; C5 still wrong; the whole "boxy" and "too dull". The plan they took: keep the base; try each of round 34's steps on the base
alone, not stacked; bring the room down by loudness, not energy; hunt C5 in the string and the hammer, level-matched; look for boxy and
dull in what every version shares; fit any loudness curve to the string's own sound.

**The base is unchanged** (24=2, 28=2, 39=2, 40=2), and nothing here is proposed into it yet, so there is no blind this round. Every new
switch is off by default and the base renders to the bit as before (the parity checks).

## First: the loudness meter counted some notes twice

Every loudness in rounds 33 and 34 came from `measure33.py`: ISO 226 phons per third octave, made sones band by band, and summed. A
tone near a band's edge puts its power into two bands, each about 3 dB down, and two bands at 37 phon make nearly twice the sones of
one band at 40. A tone swept from 2150 to 2350 Hz at one level moves that meter by 11.4 sone dB (more than twice as loud); C#7, whose
stretched fundamental sits on the 2 kHz band's edge, read 8.6 louder than C7 at the same level. The ear hears no such thing.

`meter35.py` replaces it with Moore and Glasberg's model in its simplest steady form: the spectrum through the outer and middle ear,
spread over ERB-wide roex filters every quarter ERB, each made specific loudness by their compressive law, summed over the ERB scale.
Its nulls: 1 kHz at 40 dB is 1.00 sone and at 50 dB 2.02; the same sweep moves it 0.00 (with the ear's own slope taken out); 10 dB
louder reads +9.1; a three-string unison reads as one tone of its power. Its simplification is said in the file: one filter shape at
every level, and the low bass's threshold rise taken whole as transfer.

What it changes:
- **Round 34's trims (step 6) were fitted to the meter's band edges** as well as to the whole sound with the room in it. Round 35's
  (51=2) are fitted again, on the base, to the string alone (solo 1), on meter35: the string's loudness spread over the keyboard at
  v80 falls from 11.0 (the base's per-key tables) to 4.5, at v40 15.3 to 6.6, at v110 9.5 to 3.7.
- **The room is not too loud.** By loudness on meter35, the room fed the whole sound needs a gain of 1.83 to match the base's room on
  the two fixtures - round 34's own 1.84. (On measure33 it read 1.62, which is where round 35's plan to bring it down came from.) The
  ring from the board needs 0.535 (round 34's 0.70 was set by RMS and is 3.3 sone dB loud on the C4-C5 figure). The page uses both.
- **Some of the "unevenness" round 34 could not explain was the meter**: C#6 and C#7 in the raw string came from +6 and +8 to -1.

## Which step made round 34's treble thin and metallic

Each step alone on the base, and round 34 whole less each step (`steps35b.json`), at the player, v80, register means. Loudness in sone
dB (meter35, +10 twice as loud); "string out" is the string alone's loudness less the whole's (nearer nought, the bare string more
of what you hear); "body" the share under 500 Hz; "off-peak" the share of 0.4-1.2 s away from the string's own partials (a halo or a
ring the string does not have).

| treble C6-C8 | loudness | body (dB) | 4-16 kHz (dB) | string out | off-peak (dB) |
|---|---|---|---|---|---|
| base | 20.4 | -17.9 | -39.5 | -14.2 | -18.5 |
| 1 ring and room alone | 24.5 | -19.7 | -34.0 | -18.2 | -16.0 |
| 2 dampers alone | 20.4 | -17.9 | -39.5 | -14.2 | -18.5 |
| 3 listener and board alone | 19.2 | -15.4 | -38.3 | **-8.5** | -18.3 |
| 4 hammer alone | 21.1 | -19.1 | -37.8 | -13.9 | -19.3 |
| 5 bass tuning alone | 21.3 | -18.6 | -39.2 | -12.9 | -18.7 |
| 6 round 34's trims alone | **29.3** | -18.7 | -40.2 | -13.8 | -19.5 |
| round 34 whole | 29.5 | -18.7 | -38.3 | -7.0 | -20.9 |
| round 34 less 3 | 35.1 | -22.4 | -32.1 | -16.7 | -15.6 |
| round 34 less 6 | **20.6** | -18.5 | -38.3 | -6.6 | -20.6 |

Two steps, together:
- **Step 6, round 34's trims, makes the treble nearly twice as loud** (+8.9 sone dB alone); round 34 without it is back at the base's
  level (20.6). They were fitted to the whole sound on the old meter, with the room too loud by that meter, and turned the treble's
  strings up to meet a total in which the room's share was wrong. Round 35's trims (51=2) are fitted to the string itself.
- **Step 3, one listener and the cheaper board, puts the bare string forward**: alone, the string stands 6 dB nearer the whole (-14.2
  to -8.5) - the high band, which comes from the strings' drive in the cheaper board, carries more of the string and less of the board.
  Round 34 less step 3 has the string back under the board (-16.7).
- Step 1 alone adds air and off-peak energy to the treble (the ring and halo from the board's motion), the nearest thing here to
  "metallic"; in round 34 whole it is masked (less 1, the treble barely moves).
A louder treble with less board under it is what "thin and metallic" would be. The page has each step as a card of its own to try.

The low register (A0-C2): step 6 alone +1.9, step 4 (hammer) +0.9, step 5 (tuning) +0.7; step 1 alone -2.0. Which of these is "better
in the lowest notes" is the owner's to hear: steps 4 and 5 are the candidates, on their own cards.

## C5: its string and hammer are even; the board's drive is not

Level-matched throughout (each key's loudness off a smooth line over the keyboard, so a quieter result cannot pass for a fix;
`where35.json`, meter35):
- **The hammer and the string are not it.** The raw bridge force (solo 6, before any trim, board or listener) is within 2.5 dB of a
  smooth line at every key from A0 to B5; C5 -0.3, C#5 -1.
- **What comes after the string makes C5 and C#5 7 to 9 dB quiet** at the player (string only, round 35's smooth trims), with F#4 and
  F#5 7 dB loud and C#6 14 quiet: blocks of a few keys, not one.
- **Which part** (`after35.json`; each variant's residual correlated with the base's): the lid, the early reflections, the room, the
  bank, the board's loss, the board's mode density (four times as dense), fir17 and occ each leave the blocks where they are
  (correlation 0.92 to 1.00). Moving the listening point changes them partly (0.47), but C5 and C#5 stay 6 and 11 under at the audience. The
  plate's whole table in place of its rank-24 reduction leaves them. What moves them is **the board's drive**: each key drives the
  board's modes through its own point on the bridge (round 9's plate table), and round 13 evened that drive only above 1.1 kHz, where a
  real bridge averages it over its length. Evened from 350 Hz (switch 53), C5 goes from -8.4 to -2.8 and C#5 from -9.5 to -1.7; F#5,
  above 350 Hz too, stays loud, so it is not the whole story (the listening point is the next place: it is what moved F#5 at the
  audience).
- Switch 53 is a design change at every key, not a patch on C5: the frequency below which a key drives the board at its own point.
  It acts at once, keeping the board's state, so it can be pressed with a note held.

## C5's boom: the same cause, heard another way (asked after the write-up)

The owner heard C5 boom with Hear set to String only, which a key 8 dB quiet does not explain. Two answers (`boom35.py`, B4 to E5, v80,
held 2 s, 0.13-2 s):
- **String only (solo 1) is not the bare string.** It is the string's drive through the board's modes and the listener, with the knock,
  the thump, the ring and the room out (`make_engine.py`'s `gStr26`). The bare string is solo 6.
- **The boom is not a level.** In String only, C5 and C#5 carry far more energy under their fundamental and between their partials than
  their neighbours - board modes that their point on the bridge drives, ringing at their own frequencies (the loudest near 593 Hz,
  between C5's first and second partials). The bare string has none of it. Switch 53 takes it into line:

| dB of the total | B4 | C5 | C#5 | D5 |
|---|---|---|---|---|
| bare string (solo 6): under 0.8 f0 / between partials | -118 / -72 | -118 / -72 | -118 / -72 | -119 / -61 |
| String only: under 0.8 f0 / between partials | -73 / -54 | **-67 / -45** | **-62 / -41** | -79 / -60 |
| String only with 53: under 0.8 f0 / between partials | -74 / -54 | -77 / -51 | -79 / -52 | -81 / -59 |
| Whole: under 0.8 f0 | -31 | -27 | -27 | -37 |
| Whole with 53: under 0.8 f0 | -31 | -31 | -31 | -36 |

  No hump in the fundamental's envelope and no extra beating at C5 in any of them (ripple 3.8-4.0 dB, its neighbours 4.3-6.0). The
  drive point that leaves C5 quiet at its partials drives other modes hard: one cause, heard as quiet in a level and as boom by ear.
- **To hear switch 53 on C5, use String only.** In Whole a 66 Hz line that every key shares (the keybed's) sits over it; the page's card
  says so.

## The ring on B4 and C5, and the phasey tail (the owner's first listening)

The owner: the trims make the big change and reduce the boom, but "a sympathetic ring when it is played ... almost like it is still
trying to have that boom sound but only part of it is there", on C5 and B4 and not on D5; and the loud pedalled chord's tail "feels
phasey".

**The ring is two of the board's modes**, at 560.2 and 593.2 Hz (`piano9.h`'s allocation), rung in the attack through the board by
each key's drive (`ring35.py`). They are in the string's path through the board, the ring's and the room's alike, and not in the bare
string; the pedal does not change them, and the sympathetic bank and the duplex are not them (each off, the same). The 593.2 Hz mode
has the lowest loss of its neighbours (1.01 per cent, the floor of the 1 to 3 per cent drawn per mode; Q 99, T60 0.37 s, where the
modes about it are Q 35 to 59) - the one that rings on. Against each key's own fundamental, over 0.15-0.45 s at v80:

| | A#4 | B4 | C5 | E5 |
|---|---|---|---|---|
| 593 Hz, base | -49 | -44 | -36 | -37 |
| 593 Hz, round 35's trims (51=2) | -47 | -46 | -39 | -37 |
| 593 Hz, board drive from 350 Hz (53) | -47 | -43 | -40 | -40 |
| the key's fundamental, round 35's trims against the base | -12.1 dB | -5.1 | -13.6 | -4.1 |

C#5 (554 Hz) and D5 (587 Hz) sit on the modes, so the ring merges into their own fundamentals; that is why D5 has none. **The trims
hide it rather than remove it**: they turn C5 down 13.6 dB, and the ring with it, so it is quieter beside the keys around it, but
against C5 itself it moves 3 dB. The board drive (53) takes 4 dB off it. The fix belongs in the board, not in a key: a mode with the
least loss in its neighbourhood rings on whatever plays near it - the floor of the loss factor's spread, or that mode's weight.

**The tail moves most with round 34's bass tuning** (`tail35.py`: how much the pedalled chord's spectrum moves over 1.0-3.2 s, beats
and moving notches, after a smooth decay is taken out; its null, the same sound through a moving comb, reads 4.36 against 0.47):

| | mono | left | side (L - R) |
|---|---|---|---|
| base | 0.47 | 0.52 | 1.46 |
| room off / ring off / duplex off / bank off | 0.39 / 0.48 / 0.47 / 0.47 | | 1.27 / 1.46 / 1.46 / 1.46 |
| at the audience (the other ear) | 0.47 | 0.55 | 2.34 |
| ring and room from the board (44, 45) | 0.28 | 0.32 | 1.54 |
| bass tuning: dispersion (50=1) | 0.67 | 0.70 | 1.32 |
| and the stretch (50=2) | 0.90 | 0.93 | 2.33 |
| and the research's unisons (50=3) | **2.25** | 2.16 | 2.03 |

The owner's answers: both trims reduce the boom and neither removes it or the ring; the board drive card made no difference they
heard; the phasey tail is there "pretty much always", worst with hammer, dispersion, stretch, unisons, round 34's trims, strike exact
and String only. With String only (`tail35b.py`), the base 0.39 mono and 1.16 side; each card alone: hammer 0.40 / 1.25, dispersion
0.68 / 1.05, stretch 0.80 / **2.63**, unisons **2.20** / 1.35, round 34's trims 0.37 / **2.50**, strike exact 0.36 / 0.94; the whole set
2.91 / 1.38. The unisons make the beating (mono); the stretch and round 34's trims make the two ears move apart (side). In the base the
mono tail is steady and the side moves (1.46; 1.16 of it with String only, so most of it is in the string's path through the board
and the listener, not the room): the next to find.

With the tuning card at "And unisons" the tail moves nearly five times as much as the base's: the unisons beat (0.3 to 2 cents apart
by the research, where the base's are tighter). Without it, the base's tail is steady in mono; what moves is the side channel (L - R,
1.46, and 2.34 at the audience) - the two ears differ, which is heard as width. Which the owner heard waits on which cards were on.

## The strike point was in the wrong place in the treble

`where35.py` also found the raw string swinging from C6 up, and the voice's own numbers showed one cause: the hammer's side of the
string was the strike ratio of the loop's whole samples, not of the string. In the treble the dispersion's allpass stages, the loss
filter and the tuning fraction carry much of the loop's delay (C8's loop is 11.5 samples, of which 4 are whole samples), and the
hammer's side was then rounded to a sample. Read through solo 8 (a diagnosis: where each voice is struck), the base strikes C6 24 per
cent nearer the end than meant, D#6 38, G6 60, D7 37, and C8 23 per cent further. Switch 52 places it on the whole string, rounded (1)
or to a fraction of a sample by a first-order allpass on the hammer's side with the long side shortened by as much (2): at 2, every key
within half a per cent but C8, held at one sample, the junction's least; the tuning kept (within 0.03 cents at v20; at v80 the
strike's own dynamics move a few keys 1 to 3 cents, as the base's pitch moves between v20 and v80).
Over C5 to C8 (`strike35.json`, meter35), it evens the raw string a little - its spread off a smooth line 4.3 -> 3.7 dB, the string
at the player 5.4 -> 5.0 - and leaves the largest neighbour step (8.4 dB) where it was: the strike was wrong, but it is not what makes
the treble swing. It is on the page as a correction to hear, not as a cure.

## Boxy and dull

Measured, not yet acted on (`room35.json`: single notes at v80, at the player, meter35; the room alone is solo 5):

| | low A0-B2 | middle C3-B5 | treble C6-C8 |
|---|---|---|---|
| the base's room: its loudness (sone dB) | 11.7 | 19.2 | 3.2 |
| the whole over the room | 11.9 | 8.3 | **1.4** |
| the room fed the whole sound (45 at 1.826): loudness | 19.0 | 21.1 | -7.2 |
| the whole over that room | 7.2 | 9.0 | 11.6 |
| its share under 300 Hz in the treble (dB) | | | -12.0 (the base's -25.6) |

Two readings, each a lead and neither a finding yet:
- **In every version that has the base's room, a treble note is mostly room**: the whole is only 1.4 sone dB louder than the room alone
  from C6 up (8 to 12 lower down). The room's tail is low-passed (9.5 kHz in and out) and its taps shelved, so a treble heard mostly
  through it is duller than its string. That is shared by every version the owner has heard, and fits "too dull".
- **The room fed the whole sound** (round 34's step 1) is as loud overall but moves the room's weight down the keyboard: 7.3 louder
  in the bass, 10.4 quieter in the treble, and under treble notes it carries the keybed's and the hammer's low thump (its share under
  300 Hz -12 dB, against -25.6). A room heavy in the bass and in thumps is what "boxy" would be; it is on its card to hear alone.

## On the page

Each card acts alone, over the base, and they combine: the ring and room (round 34's step 1, at the gains by loudness), the dampers,
the listener and board, the hammer law, the bass tuning, the trims (the base's, round 34's or round 35's), where the hammer strikes,
and the board's drive from 350 Hz. "Hear" has the string alone, where C5 is plainest. The listening point is the second ear, as before.

## What is next

- The treble's raw string still swings: F6 to A6 5 to 9 dB under a smooth line, D7 to G#7 5 to 7 over, on meter35, with the strike
  in place. Where the hammer's contact is as long as the string's period (f0 times contact 0.9 to 1.1, F6 to A6), the wave back from
  the bridge meets the hammer still on the string; that is the lead.
- F#4, F#5 and C#6 at the player: the listening point's per-mode weights.
- A 66 Hz line every key shares in Whole, loud enough to cover C5's boom (`boom35.py`): a board, lid or room mode excited by
  every note, and a lead for "boxy". Next: where it comes from, and how loud it is beside each key's fundamental.
- Round 34's test of its own trims (`test26.py`'s round34) still reads on measure33, since that is what it claimed; it is not loosened.
