# The piano, round 31: D2 and the range C2 to C4, the dampers' edge at F6, the treble's levels, the moving room (11 Dec)

    python3 web/docs/listening/lead-over-bed/piano31/design31.py fill|refine     # the C2-C4 fill's filters from our own board model: fill31.json
    python3 web/docs/listening/lead-over-bed/piano31/sweep31.py                   # every key, the base and each switch: sweep31.json, flags31.json
    python3 web/docs/listening/lead-over-bed/piano31/page31.py                    # the sweep onto the playable page
    python3 web/docs/listening/lead-over-bed/piano31/blind31.py                   # the blind: piano26/audio/blind31-*.mp3, blind31.json

The owner, on the sweep's flagged keys:
> "D2 sticks out, C5 sticks out less then before, D2 honestly sticks out the most Ive seen yet. E6 sticks out in the reverse, its quieter
> then the average, B5 doesnt really stick out all that much any more. B6 still sticks out a little as far as I can tell (its really high so
> its harder to differentiate.) F7 honestly doesnt sound wrong. Higher notes do get quieter. The best range on the piano is typically
> C2-C4 in most contexts [...] F#6 is quieter that is noticable, but the biggest standout was actually somthing I hadn't noticed before.
> Starting at F6, every note has a semi-sustained sound, but the E before it and then going down the sound cuts off instantly, why is that?"

The ear confirmed D2 (the strongest yet), C5 (less than before), F#6 and B6 (a little), and heard E6 as quieter; it cleared B5 and F7.
Everything here was measured on our own model; nothing is fitted to any recording.

## 0. The sweep, corrected by the ear, and run with each switch

Round 30's sweep (`sweep31.py`) gains the **release**: the whole sound after key-up, no pedal, held 0.5 s. It is read as the time to
fall 20 dB and how far it has fallen 150 ms after. A line fitted to the decay, tried first, read the damper's landing (about 100 ms after
key-up) as part of a slow slope.

The rule changes in two ways:
- **The onset no longer flags a key alone:** F7, its one such flag, the ear heard as right.
- **The release joins the heard measures:** alone, and by its steps, which is how the damper's edge shows.

**B5 still flags.** The ear cleared it, but its numbers (board -2.3 and room -3.1 spreads, with more thud) are stronger than B6's, which
the ear kept. No threshold on these measures parts them, so it stays listed, and that is a known false alarm.

**Round 30's "decay" was wrong for damped keys.** Its notes were let go after 0.9 s, so for damped keys the fundamental's decay included
the damper. That is why it read C6 to E6 at 0.8-1.0 s against F6 up at 2.0 s. Held throughout, they decay alike. Its decay flags in the
bass (C1, C2, C#2) may be the same artefact. The decay now reads the same way and is kept for the figure.

**Against the ear, at the player, the base flags all five it confirmed:**
- **D2:** board -2.2 spreads, with more onset;
- **C5:** board -3.3;
- **E6:** the quickest release of the keyboard's top, -3.2 spreads; its loudness is +5.0, louder rather than quieter by the meter;
- **F#6:** loudness -10.7;
- **B6:** room -2.0.

F7 is no longer flagged, and **F6 is flagged as the damper's step** (+0.73 in log10 of the time to fall 20 dB). The player has 33 keys,
the audience 27.

**Each switch against the sweep** (keys flagged at the player, base 33):

| Switch on | Keys | Clears | Adds |
|---|---|---|---|
| C2-C4 fill, half | 34 | D2's board flag; loudness flags at C6, F#5, F#7, A#7 | D2 now loud, C#2, A1, E3 loud, A#4 and D4 board |
| C2-C4 fill, full | 35 | D2's and D3's board flags, C#2's room flag; the treble loudness flags | D2 loud and thuddy, A#0, C1, C2, C#2, F1 release or decay, ... |
| the break blended | 33 | D2's board flag, D#2's brightness | C#2 and E2 loudness, C2 and B4 thud, A#4 and D4 board |
| dampers tapered 0.6 s | 33 | none | none |
| dampers tapered 1.5 s | 34 | none | E6's release as a step, F1's release |
| dampers tapered 4 s | 35 | E6's release alone | A#0 and A1 decay, C2 and F1 release |
| F#6 trimmed (and with the fall eased) | 32 | F#6's loudness | none |
| the room moving | 29 | A4's room flag; loudness at C6, F#5, F#7, A#7, B7 | F1's release |

**Flags far from a switch's reach are not its doing.** Each measure's threshold is its spread over the whole keyboard, so a switch that
moves one register moves the threshold everywhere, and keys near it flip: A#0's decay under a damper change in the treble, A#4's and D4's
board under a fill at D2 and D3. The full lists are in `flags31.json`. At the audience (base 27) the fills add 5 to 8 keys, the blend
2, the tapers clear D6's and D#6's release flags, and F#6's trim is neutral there.

## 1. D2: the bass bridge's break

At the player, D2's fundamental (73.3 Hz) reaches you through the board at -41.6 and -49.1 dB (left, right), where D#2's (77.8 Hz)
comes at -13.6 and -14.8: about 30 dB apart, a semitone apart. C#2's is weak too (-36, -43). The trend line through twelve neighbours
reads D2 only 2.2 spreads under it, because the bass's path at the fundamental is lumpy everywhere (A1 -45, C2 -27, D#2 -14) - which is
why round 30's list ranked D2 low while the ear put it first.

**Whose is the dip: the frequency's or the place's?** The board driven from seven keys' places, each read at the fundamentals A1 to C#3
(both ears' power, dB):

| from the place of | A1 | A#1 | B1 | C2 | C#2 | **D2** | D#2 | E2 | F2 | F#2 | G2 | G#2 | A2 | A#2 | B2 | C3 | C#3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C2 | -43 | -42 | -37 | -28 | -39 | **-41** | -29 | -34 | -37 | -35 | -32 | -22 | -28 | -27 | -20 | -28 | -22 |
| C#2 | -42 | -40 | -36 | -26 | -38 | **-42** | -31 | -35 | -37 | -35 | -32 | -21 | -27 | -26 | -19 | -27 | -21 |
| D2 | -43 | -41 | -37 | -28 | -41 | **-44** | -35 | -38 | -38 | -35 | -32 | -21 | -28 | -27 | -20 | -28 | -22 |
| D#2 | -48 | -45 | -36 | -22 | -28 | **-27** | -14 | -21 | -30 | -33 | -32 | -28 | -38 | -39 | -42 | -35 | -33 |
| E2 | -48 | -44 | -34 | -21 | -27 | **-26** | -13 | -20 | -29 | -32 | -31 | -27 | -37 | -38 | -41 | -34 | -31 |
| D1 | -38 | -36 | -32 | -24 | -35 | **-31** | -17 | -24 | -35 | -40 | -39 | -35 | -38 | -38 | -36 | -38 | -33 |
| D3 | -51 | -47 | -38 | -24 | -31 | **-31** | -18 | -25 | -34 | -37 | -37 | -34 | -44 | -45 | -40 | -35 | -31 |

Both. From C2's, C#2's and D2's places every low frequency is 10 to 15 dB weaker than from D#2's or E2's; and D#2's and E2's places
put a strong mode right at D#2 (-14). In our model (`piano9/plate9.py`) A0 to D2 are on the bass bridge and D#2 up on the long one, so
**D2 is the last string before the break**, driving from the bass bridge's end, and D#2 the first after it, on a strong low mode. The
break between the bass and the tenor is where real pianos are hardest to make even (Conklin, in REFERENCES.md); ours is abrupt.

**Two fixes, each a switch:**

- **The C2-C4 fill** (switch 26), round 28's fill carried over the owner's range. Each key C2 to C4 whose fundamental lies more than
  3 dB under the line through its neighbours gets one peaking filter at its played fundamental, Q 17 (about a semitone wide), on the
  board's sound at the point; *Half* fills half of each shortfall (at most 6 dB), *Full* all of it (at most 12). One pass through the
  engine measured each lift and corrected for the filters' overlap; after it, each key's lift is within 0.9 dB of its target. At the
  player: D2 9.9 dB short (lifted 9.1), D3 10.3 (9.8), A2 6.7, A#2 3.8, B2 4.1, E3 5.5; at the audience its own: D2 3.5, G#2 4.8, A2
  5.7, A#2 3.7, F#3 8.4, A#3 4.2.
- **The break blended** (switch 27): C#2 to E2 drive the board partly from across the break - D2 and D#2 each 40 per cent from the
  other's place, C#2 and E2 20 per cent - so the change over the break is gradual. D2's fundamental then comes 8.8 and 12.9 dB
  stronger at the player (-32.8 and -36.2); D#2's peak is shared out. It is a change to the drive, like round 27's C5 from its
  neighbours' places: not a law of any piano, a way to make the break less abrupt.

**What each does at the player** (the board path at the fundamental, both ears' power, dB; loudness, LUFS; thud over body, string solo):

| | C#2 | D2 | D#2 | E2 | D3 | loudness C#2 | D2 | D#2 | D3 | thud D2 |
|---|---|---|---|---|---|---|---|---|---|---|
| base | -38 | **-44** | -14 | -20 | -46 | -24.6 | **-24.3** | -24.2 | -23.3 | 4 |
| fill, half | -37 | -39 | -13 | -19 | -41 | -23.4 | -21.8 | -23.3 | -22.6 | 1 |
| fill, full | -36 | -35 | -12 | -19 | -36 | -22.0 | **-17.7** | -22.1 | -20.7 | -4 |
| break blended | -36 | **-34** | -18 | -22 | -46 | -26.9 | -25.4 | -25.7 | -23.3 | -1 |

The fill lifts D2's fundamental, and with it **D2's loudness**: +2.5 dB at half and **+6.6 dB at full**. The sweep then flags D2 as
too loud, because a bass note's loudness is mostly its fundamental here. So the full fill is too much for D2 as a whole note; half, or
the fill with D2's trim taken down by what it adds, is the reasonable form. The break's blend lifts D2's fundamental 10 dB and leaves its
loudness near its neighbours' (-25.4 against -24.2 and -24.9). D2's thud over its body falls from 4 to -1. D#2's peak gives some of
itself up (-14 to -18), and C#2 ends 2.3 dB quieter. **On the numbers, the blend is the better of the two for D2; the fill is the one
for D3** (lifted 10 dB at full, its loudness +2.6). Each is in the blind, on low voicings through the break.

**The rest of C2 to C4** that the sweep flagged:

- **D3** is C5's kind: board -2.3 spreads, more onset. It is 10.3 dB short, and the fill lifts it 9.8.
- **A2, A#2, B2 and E3** are filled.
- **F#2 and C#3** are steps in the hammer's contact time (+14% and -17%), boundaries in the bass hammer table. **A1** has the largest
  step of all (+63%). These are the hammer, not the board, so the fills do not touch them; a smoother hammer table is the next thing to
  try there.
- **C#2, D#2 and E2** are peaks or steps of the path, the other side of C5's kind (a fuller, less thuddy note).
- **G#3 and A3** are the room's (B6's kind).

## 2. The dampers' edge at F6

Our dampers (`piano.h`): `damped(key)` is `key < 89`, so **E6 is the last damped string and F6 the first undamped**. `damperT60` gives
every damper from C4 up the same 0.12 s (it is longer only below C4). The damper lands about 100 ms after the key-up - Askenfelt's
figure is some 80 ms - and at E6 it takes 38 dB off in 20 ms. F6 has no damper, so it rings on.

**Released at the player, the string alone** (dB against its level 30 ms before the key-up, every 40 ms from then):

| | -30 | +10 | +50 | +90 | +130 | +170 | +210 | +250 ms |
|---|---|---|---|---|---|---|---|---|
| D6, as is | 0 | -3 | -6 | -22 | -36 | -36 | -37 | -41 |
| E6, as is | 0 | -3 | -7 | -24 | -39 | -44 | -45 | -47 |
| E6, held | 0 | -3 | -7 | -11 | -16 | -19 | -18 | -17 |
| E6, tapered 4 s | 0 | -3 | -7 | -12 | -18 | -21 | -22 | -21 |
| F6, released or held | 0 | +3 | +4 | +4 | +4 | +2 | +1 | -1 |

Held, E6 falls in two stages too, as every string here does: the undamped strings, held, behave much as E6 does. So the edge is the
dampers', not the strings', and real pianos have it in principle. What makes ours stand out is that the last damper stops its string as
hard as C4's: a real top damper is small, on lighter felt, and stops less. A first attempt took only the loop's gain towards a slower
decay and changed almost nothing, because the felt's own low pass (round 17's FIR, fitted to it) does most of the stopping at E6. So the
taper eases both, by the same share. Leaving round 17's FIR out as well (diagnosis rungs 4 and 5) changed little.

**The taper** (switch 28): from F5 up, each damper's T60 rises geometrically to E6's - nominally 0.6, 1.5 or 4 s, its felt's low pass
eased towards the undamped string's by the same share. The felt still takes more than the nominal figure. At 4 s, E6 released comes
within 3 to 4 dB of E6 held over the first 250 ms. E6 is still damped and F6 still not, but the edge becomes a slope over the top
damped octave.

**The release at the player, the whole sound** (time to fall 20 dB after key-up, s; fallen 150 ms after, dB):

| | C6 | C#6 | D6 | D#6 | E6 | **F6** | F#6 | G6 | G#6 |
|---|---|---|---|---|---|---|---|---|---|
| as is | 0.16 / 14 | 0.24 / 13 | 0.31 / 12 | 0.24 / 13 | **0.16 / 15** | **0.86 / 3** | 0.60 / 8 | 0.98 / -2 | 0.80 / 4 |
| taper 0.6 s | 0.24 / 13 | 0.24 / 12 | 0.31 / 12 | 0.31 / 10 | 0.16 / 15 | 0.86 / 3 | 0.60 / 8 | 0.98 / -2 | 0.80 / 4 |
| taper 1.5 s | 0.31 / 13 | 0.31 / 12 | 0.31 / 11 | 0.39 / 7 | 0.16 / 14 | 0.86 / 3 | 0.60 / 8 | 0.98 / -2 | 0.80 / 4 |
| taper 4 s | 0.38 / 12 | 0.39 / 10 | 0.39 / 11 | 0.47 / 6 | 0.31 / 14 | 0.86 / 3 | 0.60 / 8 | 0.98 / -2 | 0.80 / 4 |

The taper lengthens C6 to D#6's release step by step: D#6 falls 6 dB in 150 ms at 4 s, against 13 as is. **E6 resists.** Even
tapered to 4 s it falls 14 dB in 150 ms, because, held, E6 itself drops about 16 dB in that stretch: its strings' two-stage decay and
beating dip there, while F6's rise. So part of the edge between E6 and F6 is how their unisons happen to beat, not their dampers. A
tapered damper softens it; it cannot remove that part. The next thing to try there is E6's unison detuning, which this round did not
touch.

**E6 "quieter".** By loudness at mf, E6 is not quieter than its neighbours at the player: -28.2 LUFS against -29.4 (D#6) and -30.0
(F6). It is at the audience (-29.3 against -21.2 and -19.4), where every treble key's level swings by 6 dB or more. Played briefly, E6
ends at once while F6 rings on, so it sounds shorter, and shorter sounds quieter. My reading is that the damper edge, not a trim, is
what makes E6 sound quiet, and the taper is the test of that. No trim is proposed for E6.

## 3. The treble's levels

Loudness at mf, at the player, C5 to C8, with the trims as they are (LUFS, 0-0.8 s):

| C5 | D5 | E5 | F#5 | G#5 | A#5 | C6 | D6 | E6 | **F#6** | G#6 | A#6 | C7 | D7 | E7 | F#7 | G#7 | A#7 | C8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -28.1 | -28.0 | -28.4 | -28.0 | -29.1 | -30.2 | -31.2 | -29.8 | -28.2 | **-34.4** | -30.1 | -30.5 | -30.6 | -30.9 | -30.8 | -32.2 | -30.7 | -29.4 | -29.8 |

A line through C5 to C8 falls 0.7 dB an octave. Through C3 to B4 it falls 1.9 dB an octave, so by this meter the treble does not fall
faster than the middle. The ear hears the treble falling more steeply than that. The meter (K-weighted loudness over 0.8 s) may not
match a short treble note's loudness to the ear, and the treble's notes end sooner. So the ladder offers the fall eased, and the ear
decides.

**F#6** lies 4.2 dB under the mean of F6 and G6, the clearest treble standout. The trim (switch 29) brings it up 4.15 dB. One trim
serves both points, since a trim is the instrument's voicing, not where you stand. Rungs 2 and 3 also lift everything over C6 by 1 or
2 dB an octave (C8 +2 or +4 dB).

## 4. B6: the moving room

Round 30 found B6's fundamental in a notch of the room's tail at the player. The tail is a fixed 65 ms filter, so a held tone sits in
one notch, and a seed of its own only moved the notches elsewhere. **The moving room** (switch 30) runs a second draw of the tail (seed
3, from round 30's ten) beside the first. It crossfades the two at 0.4 Hz with power-complementary weights (cos and sin of a raised
cosine), as if the listener leaned a few centimetres. A note in one draw's notch is not in it for long, and its average is the two
draws' mean power. Its cost is a second room, about 1 per cent of a core.

**Against the sweep:** at the player it clears 5 loudness flags in the treble and A4's room flag, and adds F1's release (a threshold
flip). B6's onset over its tail falls from 9.1 to 8.6 dB (+1.0 to +0.7 spreads), a little. The room's path in the sweep is measured by
an impulse, which a moving room has no single answer to. So the sweep reuses the base's paths under this switch, and B6's room flag
stays by construction: its effect is read on the onset only. The ear is the judge of this one.

## 5. The page

- **The switches:** the C2-C4 fill (half, full), the break blended, the dampers' taper (0.6, 1.5, 4 s), the treble's levels (F#6
  trimmed; with the fall eased 1 or 2 dB an octave), and the moving room.
- **The sweep:** "Every key, swept (round 31)" replaces round 30's. It has the figure with the release added, the flagged keys and their
  likely causes, and each switch's flags cleared and added at both points.
- **The trill player:** C#2-D2, D2-D#2, D#6-E6, E6-F6, F6-F#6 and F#6-G6, and round 31's flagged keys.
- **The release player:** a note held for a set time (0.1 to 2 s) and let go, with 1.2 s to hear it end. It can play D#6, E6, F6, F#6 or
  G6 alone, D#6 to G6 or D6 to G#6 one after another, or E6 then F6; *Next* steps through them.
- **The blind:** each change against the base on a piece that has it, at both points:
  - the C2-C4 fill and the break blend on low ii-V-I voicings and a walking line through the break;
  - the taper on short notes through D#6 to G6;
  - F#6's trim, and the eased fall, on a treble tune;
  - the moving room on held notes around B6.

  One version is heard twice in each, at -23 LUFS, in orders that differ.

**The owner's open questions** (round 29's blind treble preference, and room seed 11 for B6) are still open. The moving room, if
liked, would make the seed question moot.

**Cost.** The first build of round 31's engine ran 4.5 per cent slower natively than round 30's on the same notes (60 notes, 16 s: 5.68
against 5.42 s), with every switch off. The room's per-sample lambda and the board's drive had each gained a branch for their new
switches ahead of the base's path. With the base's path first, the two are level: medians 5.86 and 5.87 s over six alternating runs,
and the output the same to the bit.

The browser's cost checks underran in this session for round 30's own page and engine as much as for round 31's (round 30's: idle
load 47%, 16 voices 141 underruns, against 34% and none when it passed this morning). The container had restarted slower; no bound
was changed.
