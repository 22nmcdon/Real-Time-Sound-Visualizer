# The piano, round 37: the sympathetic ring, C5's boom and the tail, each as a test (21 Dec)

    python3 web/docs/listening/lead-over-bed/piano26/build.py        # the engine (switches 57 and 58 are this round's diagnoses)
    python3 web/docs/listening/lead-over-bed/piano37/boom37.py       # the boom (modes moved) and the ring (the halo): boom37.json
    python3 web/docs/listening/lead-over-bed/piano37/unisons37.py    # the unisons at 0.8, 0.65 and 0.5: the tail and the decay
    python3 web/docs/listening/lead-over-bed/piano37/low37.py        # the board's 66 and 79 Hz lines beside each key: the boxy lead
    python3 web/docs/listening/lead-over-bed/piano37/contacts37.py   # every hammer contact, every key, three velocities
    python3 web/docs/listening/lead-over-bed/piano37/knock37.py      # the board modes' part of C5's attack, by subtraction
    python3 web/docs/listening/lead-over-bed/piano37/knockmap37.py   # a first map across C3-C7 (too blunt; see below)

The owner, after round 36: the loss floor changed nothing they could hear; String only never had the sympathetic ring, only Whole did,
and both have the boom; the unisons closer (0.5) were the best of the tail's cards, still somewhat phasey but still a piano with its
fall-off. Round 36 then proved the cards reach the engine the page plays (`e2e36.js`), so what was measured was not what is heard. The
plan the owner took: test the halo and the room for the ring, move the board mode beside C5 for the boom (its place, not its
damping), offer the unisons at three values, measure the 66/79 Hz lead for boxy, and check every card end to end.

**The base is unchanged**, nothing is proposed into it, so there is no blind. The new switches are off by default and the base renders
to the bit as before (the parity checks).

## The boom is in the attack (the owner's description, after the write-up)

The owner: "it happens like maybe 1 millisecond after the initial sound ... and it almost sounds like a hollow wood block getting hit".
An attack event, and every measure until now began at 0.13 s or later, when it is over - which is why round 36's floor cut a sustained
line 16 dB and was not heard.

- **Not the hammer** (`contacts37.json`): every key from D3 up makes one smooth contact at v40, v80 and v110, C5 included (1.19 ms at
  v80, between B4's 1.21 and C#5's 1.12); no rebound, no second contact anywhere there.
- **A spectrum cannot separate it in time**: a 5 ms window cannot tell a 536 Hz burst from C5's own 523 Hz fundamental (the first try,
  an off-partial band, read a pure tone at +20 dB and failed its null; it was dropped). So the board modes' part is taken by subtraction
  (`knock37.py`): C5 as it is, less C5 with the modes at 536.2 and 560.2 Hz moved 6 per cent, leaves exactly what those modes give; its
  power in 2 ms windows against the note's own (dB; the null, a note less itself, reads -300):

| String only, v80 | 0 ms | 1 | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|---|---|
| C5 | -40 | -30 | -21 | -14 | **-6** | **-4** | -12 | -8 |
| B4 | -39 | -30 | -22 | -18 | -12 | -16 | -37 | -31 |
| C#5 | -43 | -34 | -27 | -17 | -15 | -6 | +5 | +3 |
| D5 | -58 | -51 | -46 | -39 | -47 | -32 | -29 | -29 |

  In C5's attack the mode beside it rises to within 4 to 6 dB of the whole note by 8 to 16 ms after the strike - a pitched burst under
  the note's onset, the same at v110. B4 has a smaller one (-12 at 8 ms), D5 none. (For C#5 the 560 mode is its fundamental's
  neighbour later on, beyond 30 ms.) Round 36's floor, against the same note, moves it by only -14 to -20 dB at every time - it changes
  how long the mode rings, not how hard the strike drives it. That fits a "wood block" heard just after the strike in C5 and B4 and not
  D5, and it is what switch 58's card moves: its text now says to listen to the attack. Whether it is the boom is the owner's to hear.
- **Through the page** (`test26.py`'s `e2e37`): the page's own takes are the same sample for sample, so one less another is exact; C5
  with the card less C5 without reads -5.2 dB at 8-16 ms against the note (two untouched takes, -159 dB).
- **A first map across the keyboard** (`knockmap37.py`, C3 to C7, v80, String only: every board mode within 6 per cent of the key's
  fundamental moved 6 per cent away, switch 59 giving the centre) is too blunt to settle it: moving every mode that near also moves
  those on the fundamental itself, so the note's sustained level changes as much as its attack (C5 +4.9 dB early and +3.2 late). It
  flags 13 keys whose early difference stands 4 to 7 dB over their late one (E3, A#3, E4, F#4, A4, A#4, D#5, F5, G5, C#6, A6, A#6,
  B6) - candidates, not findings. The clean test is still C5's two named modes, by ear. If the owner hears the boom go with them, the
  map is redone mode by mode (each mode alone moved, its knock read on the keys beside it) so the design question - how the board's
  lightly damped modes sit beside the keys' fundamentals - is answered with numbers.

## The sympathetic ring (Whole only): two tests

What Whole adds to String only on B4, C5 and D5 (round 36): the board's 66 and 79 Hz modes on every key, the halo's lines at 1668 and
1873 Hz (the undamped strings G#6 and A#6 ringing in sympathy) 10 dB stronger on B4 and C5 than on D5, and in the room C5's 536 Hz
board line. **Switch 57** scales the halo (1, 0.5, 0, at once): off, its lines go from -48 to -95 dB against B4's and C5's own notes
(`boom37.json`). **The room** has its own switch (5): off, the two ears' difference on C5 falls 4.3 dB (side against mid, -7.0 to
-11.3) and the 536 Hz line in Whole 6 dB. Both are on the page as tests: the owner's ear says whether the ring is either.

## C5's boom (both): the board mode beside it

The board has a mode at 536.2 Hz, 42 cents above C5's fundamental (523.3), and one at 560.2 beside C#5. Round 36's floor changed the
536 mode's damping and was not heard, so **switch 58** moves both modes instead (per cent, damping, drive and radiation kept, at once).
For each key, String only, v80 (`boom37.json`; the wobble is the share of the fundamental's envelope variation, 0.05-0.6 s after the
strike, between 8 and 25 Hz - a 13 Hz beat reads here, and its null, a decaying tone with a tone 13 Hz above it at -10 dB, reads 50 dB
over the pure tone):

| | wobble 8-25 Hz | fall in the first 0.3 s | loudness |
|---|---|---|---|
| C5, base | **-7.6 dB** | **11.8 dB** | 27.3 |
| C5, the modes moved 3% / 6% | -17.3 / -18.0 | 8.8 / 8.5 | 27.8 / 28.0 |
| C5, moved -3% / -6% | -13.2 / -23.0 | 10.4 / 8.5 | 28.2 / 32.7 |
| C#5, base / moved 3% | -18.6 / -21.4 | 19.0 / 14.7 | 23.7 / 25.5 |
| B4, base / moved 6% | -13.8 / -13.9 | 11.0 / 11.4 | 27.2 / 27.1 |
| D5, base / moved 6% | -20.3 / -19.5 | 11.9 / 12.0 | 25.3 / 25.2 |

C5 alone of its neighbours wobbles at the beat between its fundamental and the mode, and loses its first energy faster; moving the mode
takes both away and leaves B4 and D5 as they were. The wobble is small in absolute terms (the envelope's variation is 0.4 dB), so
whether this is the boom is the owner's to hear: on the page as a test, String only. If it is, the design question is how the board's
modes fall beside the keys' fundamentals, and a mode that lightly damped sitting 40 cents from a fundamental - not a key to patch.

## The tail: the unisons closer, in three steps

`unisons37.json`, the loud pedalled chord's tail (round 35's measure) and each note's decay (round 36's fit):

| 55 | tail, mono | tail, between the ears | C2 prompt / after, fallen | C3 |
|---|---|---|---|---|
| 1 (base) | 0.47 | 1.46 | -7.5 / -2.2, 20.3 dB | -11.0 / -3.1, 20.5 |
| 0.8 | 0.42 | 1.17 | -7.5 / -2.2, 20.1 | -10.9 / -3.1, 20.3 |
| 0.65 | 0.40 | 1.07 | -7.5 / -2.2, 20.0 | -10.9 / -3.1, 20.2 |
| 0.5 | 0.41 | 0.96 | -7.5 / -2.2, 20.0 | -10.9 / -3.1, 20.1 |

The two-line fit fails on C4 and C5, where the unisons' beats dominate the envelope, so their level is read at fixed times instead (the
raw string, against 0.3 s): C4 at 1 s -16.3 / -15.2 / -14.3 / -13.5 dB and at 6 s -46.4 / -49.0 / -52.2 / -49.8; C5 at 1 s -20.7 /
-18.7 / -17.6 / -16.6 and at 6 s -52.6 / -55.7 / -54.2 / -54.7. The fall-off is kept to about 3 dB at 1 and 6 s; between them, at 2 s,
the beats fall at other times and C5 differs by up to 11 dB. That is what closer unisons are.

## Boxy: the board's 66 Hz mode under every treble note

`low37.json`: the level at 65.6 and 78.9 Hz (the board's two lowest modes there) against each key's fundamental, in Whole and each part:

- from A5 up, **the 66 Hz line is 22 to 24 dB under the note's fundamental** in Whole, and over it at A7 (+24); the thump, the ring and
  the room each carry it at about -34, the knock at -45, the string through the board not at all (-115 and below);
- in the middle (D#3 to D#5) it is 34 to 50 dB under; in the bass the lines are the notes' own partials (D#1, D#2 marked).

A 66 Hz hum under a treble note is far down the ear's sensitivity, but at -23 dB it is there on every one, from parts every version
shares: the lead for "boxy" when it is taken up.

## On the page

- Four cards, each alone over the base, combinable: the halo (half, off: a test); the room off (a test); the board modes beside C5 moved
  3 or 6 per cent (a test for the boom: listen with String only); the unisons at 0.8, 0.65 and 0.5.
- Round 36's floor and reactive bridge came off the page; they stay in the engine.
- Hold and the chord figures stay.

## Tests

`test26.py`'s `e2e37` checks every card end to end through the page (`e2e36.js` drives it): the halo off takes C5's 1668 Hz line down
43 dB in what the page plays; the room off takes its side against its mid down 4.3 dB; the modes moved take its wobble down 9.8 dB; the
unisons at 0.5 move its envelope 3.2 dB where a second take at the base moves it 0.00; the null, two takes at the base, agrees to within
0.6 dB on each reading, and a card put back gives the base again. (The room's first reading - what C5 leaves after its key - moved 1 dB,
on the page and natively alike, and was replaced by the side against the mid, which the room is most of.) Round 36's `e2e36` read its
floor card, which is no longer on the page; the same path is now `e2e37`'s. Full suite: 248 checks, 1 failed - the A2 fix's onset check, by design as in every round since; every cost check passed this time.

## What is next

- The owner's answers: is the ring the halo or the room; is the boom the mode beside C5 (and is it a thud, a hum or a wobble); which
  unisons value.
- If the mode beside C5 is the boom: the board's mode spacing against the keys' fundamentals, as a design.
- The 66 Hz line under the treble, for boxy.
