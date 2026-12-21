# The piano, round 36: the ring on B4 and C5, and the phasey tail (21 Dec)

    python3 web/docs/listening/lead-over-bed/piano26/build.py        # the engine (switches 54, 55 and 56 are this round's)
    python3 web/docs/listening/lead-over-bed/piano36/ringmap36.py    # which board modes ring in every key's attack: ringmap36.json
    python3 web/docs/listening/lead-over-bed/piano36/ringmap36.py ,54=2   # the same with the loss floor: ringmap36-542.json
    python3 web/docs/listening/lead-over-bed/piano36/floor36.py      # the loss floor: the ring, and the treble's brightness: floor36.json
    python3 web/docs/listening/lead-over-bed/piano36/tail36.py       # the pedalled tail: the unisons, the reactive bridge, its cost: tail36.json

The owner, after round 35: the trims (either) reduce C5's boom but a "sympathetic ring" stays on C5 and B4, not on D5; the board drive
card did nothing they could hear; and a pedalled chord's tail is phasey "pretty much always", worse with some cards. They took the plan
of round 36: the 580-600 Hz ring and the phasey tail, numbers first, with Hold and chord figures on the page, since a QWERTY keyboard
cannot hold a chord and MIDI may not reach the page.

**The base is unchanged.** Every new switch is off by default and the base renders to the bit as before (the parity checks). Nothing is
proposed into the base yet, so there is no blind.

## The ring is the board's least-damped modes

Round 35 found the ring on B4 and C5 in two of the board's modes, 560.2 and 593.2 Hz, rung in the attack. Round 36 looked at every key
(`ringmap36.json`: the strongest line in each key's attack, String only, more than 2.5 per cent from all its partials, against its
own fundamental, beside the bare string's level there and the nearest board mode). From C5 to B5 the strongest is on the board's
least-damped modes, each a mode whose drawn loss is near the bottom of the board's 1 to 3 per cent:

| key | ring (dB re its fundamental) | mode | its loss |
|---|---|---|---|
| C5 | -32.0 | 536.2 Hz | 1.19% |
| C#5 | -32.2 | 593.2 Hz | 1.01% |
| D#5 | -40.7 | 651.7 Hz | 1.15% |
| G5, B5 | -46.8, -42.6 | 739.1 Hz | 1.31% |

D5 sits on 593 Hz and C#5 near 560, so there the ring merges with the note: as the owner heard. The keys around them ring the
better-damped modes 5 to 15 dB less. (Below C2 the strongest lines are board modes above weak fundamentals, +15 to +24 dB, which is the
bass's known balance, not a ring.)

**Switch 54, a floor on the board's loss factor** (per cent; 0 off): each mode under it is given it, with its output gains scaled so
its power is kept (round 29's way), so it rings shorter and no quieter. It composes with rounds 29 and 33's scales and acts at once.
Measured (`floor36.json`, the ring against each key's own fundamental, so a quieter key cannot pass for a fix):

| | B4 593 | C5 593 | C5 536 | C#5 593 | D#5 652 | B5 739 | treble 2-8 kHz | treble centroid | treble loudness |
|---|---|---|---|---|---|---|---|---|---|
| base | -44.0 | -36.0 | -29.9 | -34.6 | -35.4 | -46.5 | -6.9 dB | 1.04 f0 | 20.4 |
| floor 1.5% | -52.5 | -45.2 | -32.6 | -42.9 | -40.5 | -51.9 | -7.1 | 1.04 | 20.5 |
| floor 2% | -60.1 | -52.7 | -35.8 | -48.7 | -46.3 | -55.3 | -7.3 | 1.04 | 20.9 |

**The treble is not made duller**: its 2-8 kHz share moves 0.4 dB, its centroid not at all, and its loudness up 0.5; the middle's the
same. Mapped again at 2 per cent (`ringmap36-542.json`), C5's strongest ring falls 10 dB, B5's 11, C#5's 5, D#5's 4; the rest within 3.

Why round 35's board drive (53) did nothing to the ear: it took 4 dB off this ring. The trims took the whole of C5 down 13.6 dB with it.

## The phasey tail is the unisons, beating into two ears

`tail36.json`, the loud pedalled chord (C2 to E5 at v120), how much its tail moves over 1.0-3.2 s once a smooth decay is taken out, in
mono and between the ears (round 35's measure; its null, a moving comb on the base's, reads 4.36 against 0.47):

| | mono | between the ears |
|---|---|---|
| base | 0.47 | 1.46 |
| the unisons in tune (55=0, a test) | 0.44 | 0.84 |
| the unisons' spread halved (55=0.5) | 0.41 | 0.96 |
| the unisons' spread doubled (55=2) | 1.17 | 2.92 |
| round 34's unisons (50=3) | 2.25 | 2.03 |

So the base's tail moves between the ears, and that movement grows with the unisons' spread: each note's two or three strings, a cent or
so apart, beat, and each ear hears the beats through its own weights of the board's modes, so the beats arrive out of step at the two
ears. In tune, what is left (0.84) is the board and the room. Feeding one ear to both would hide it; that is a test, never the fix.

**Why the strings beat freely.** The model couples a note's strings: all drive one bridge, whose motion is fed back into each. But round
33's bridge is a conductance through a low pass at 3 f0, nearly resistive at the fundamental, and resistive coupling gives the two-stage
decay without holding the strings together. Weinreich (1977): it is the bridge admittance's imaginary part that locks a unison's normal
modes, where it exceeds the mistuning.

**Switch 56, a bridge that can hold them**: the bridge's motion a passive mass-spring-dashpot's, resonant at 3 f0, spring-like below it,
its imaginary part at f0 the value times its real part, made by the bilinear transform warped at f0. The strings are retuned by the
exact change in the bridge's reflection at f0, so each note keeps its pitch (A2, A3, E4, C5 within 2.4 cents at v20, early and late).
Its scale keeps the bridge's real part at f0 (matching the reflection's loss instead was the aim, but past about 0.6 the reactance makes
that loss unreachable). Measured:

| | mono | between the ears | String only (mono / between) | with round 34's unisons |
|---|---|---|---|---|
| base | 0.47 | 1.46 | 0.39 / 1.16 | 2.25 / 2.03 |
| x0.3 | 1.43 | 1.97 | 2.11 / 2.61 | 0.80 / 2.28 |
| x0.6 | 0.35 | 1.01 | 1.90 / 2.10 | 0.34 / 1.27 |
| x1 | 0.15 | 0.40 | 1.40 / 1.30 | 0.15 / 0.59 |
| x3 | **0.04** | **0.18** | 0.44 / 0.80 | 0.09 / 0.30 |

**Its cost**: the strings held together lose the quick first drop of the two-stage decay, and notes sustain longer. The raw string's
level 1 s after the strike (dB): C4 -56 / -48 / -47 (base, x1, x3), C5 -65 / -49 / -46, C6 -76 / -56 / -53; by 3 s C6 is 48 to 50 dB louder (from far under hearing).
That is a large change to how every note dies away, and could be heard as better (the owner has said "too dull") or worse. Small values
are not a gentler version of it: x0.3 makes the tail move more. On the page, x1 and x3; x3 first.

## The reactive bridge cannot keep the prompt drop (asked after the write-up)

`decay36.py`: each note's fundamental (the raw string, v80, held 8 s) fitted by two lines that meet - the prompt rate, the aftersound
rate, the knee and how far the note has fallen by it (its null: a made two-stage envelope, -20 then -3 dB/s with a knee at 1 s, found
within 0.5 dB/s and 50 ms). The fits are rough where unisons beat (C4's aftersound swings), but the pattern is plain:

| | base | 56=0.5 | 56=1 | 56=2 | 56=3 |
|---|---|---|---|---|---|
| C2: prompt / after (dB/s), fallen by the knee | -7.5 / -2.2, 20.3 dB | -6.8 / -0.8, 0.5 | -7.5 / -0.6, 1.0 | -7.4 / -0.6, 1.7 | -7.2 / -0.7, 2.6 |
| C3 | -11.0 / -3.1, 20.5 | -12.6 / -2.1, 11.6 | -12.5 / -1.9, 11.9 | -12.4 / -1.9, 11.7 | -12.3 / -2.0, 11.4 |
| C5 | -23.6 / -4.2, 39.2 | -16.0 / -2.9, 28.1 | -16.0 / -2.8, 30.0 | -11.2 / -5.1, 24.9 | -12.7 / -4.6, 26.2 |

The published figures the study credits: Weinreich's one tone, prompt about 8 dB/s and aftersound under 2 (KTH, 1990); the aftersound
the model is built to (Fletcher and Rossing, `piano.h`'s afterT60), 1.7 dB/s at C2 and 4.0 at C4. The base meets them (C2 7.5 and 2.2,
20 dB fallen before the slow stage). With the reactive bridge at any value tried, the prompt stage hardly drops (C2 0.5 to 2.6 dB, C3
12 instead of 20) and the aftersound is two to three times slower than published (C2 0.6 to 0.8 dB/s). Weinreich's account would have
the reactance move energy between the in-phase mode (prompt) and the out-of-phase ones (aftersound), not stop the prompt dying; my reading, not measured, is that here it
holds the strings in phase so firmly that too little energy reaches the fast-dying motion's partner and the note rings on as one slow
mode. So it is a different, more sustaining instrument, not the fix for the tail, and the card now says so first. **The unisons closer
(55=0.5) are the likely answer**: the tail's movement between the ears a third less, every note's decay as the base's.

## What the owner heard, and what the page plays (asked after the write-up)

The owner heard no change at all from the 2 per cent floor, in String only or Whole, and corrected the brief: String only never had
the sympathetic ring, only Whole did; the boom is in both.

**The page path is sound.** `e2e36.js` drives the real page in headless Chromium - String only and the floor card pressed through their
own labels, C5 played through the page's own keys, the worklet's output recorded where the page connects it to the speakers. The 593 Hz
line against C5's fundamental: String only -37.3 -> -47.1 dB, Whole -36.4 -> -53.0 (two takes with the card off, -37.3 and -37.3). So the
card reaches the engine the page runs, and what was measured is not what the owner hears. `test26.py`'s `e2e36` now holds it, with that
null, and every card from round 37 on gets the same end-to-end check.

**What Whole adds that String only does not** (`C5`, `B4` and `D5` at v80, the strongest lines off the key's partials over 0.15-1.3 s,
against its fundamental): every key carries the board's 66 and 79 Hz modes from the knock, the thump and the ring (round 35's 66 Hz
lead); and the ring path (the halo: the undamped strings from F6 up) carries lines at 1668 and 1873 Hz (G#6 and A#6) - in Whole -48 dB
on B4 and C5 and -58 on D5, in the ring alone -31, -42 and -50. In Whole the room also carries C5's 536 Hz board line (-20 dB in the
room alone). Those are the leads for the sympathetic ring, to be tested by ear and by measure in round 37.

## On the page

- **Three cards**, each alone over the base, combinable: the loss floor (1.5, 2 per cent), the unisons' spread (closer; in tune as a
  test), the reactive bridge (x1, x3). Listen to C5 and B4 with String only for the floor, and to a pedalled chord for the other two.
- **Hold**, beside the sustain pill: under it a key from the screen or the letters sounds until pressed again, or until Hold is let go,
  so a chord can be built key by key, with the pedal or without.
- **Chords**: bass (C2 E2 G2 C3), middle (C4 E4 G4 C5), treble (C6 E6 G6 C7) and full (C2 G2 E3 C4 G4 E5 C6), with the pedal or
  without, at 60 or 110; held 3 s, the pedal up at 6 s.
- The note says MIDI may not reach the page from inside its frame or in some browsers, so Hold and the chords are the way to hear chords.
- Round 35's cards went, as the study's rule is (only the round's own on the page); their switches stay in the engine.

## Tests

`test26.py`: 242 checks, 4 failed. The A2 fix's onset check fails by design, as in every round since. Three browser cost checks failed
(underruns at 8 and 16 voices). Round 35's engine and this one, built side by side and timed natively here, cost the same (idle 38
and 30 against 35 and 39 per cent of a core, 16 voices 65 and 69 against 59 and 67), both above what this container measured in round
34 (30 and 52), so the machine was slower, not the engine. Round 36's own checks, each with its null, all pass.

## What is next

- Whether the owner wants the strings held together (56), and its decay with it; if they want the steadier tail without it, the unisons
  closer (55=0.5) is the plain alternative, which moves the tail between the ears a third less.
- The remainder in tune (0.84 between the ears): the board's modes and the room, heard by two ears.
- The 66 Hz line every key shares (round 35's lead for "boxy").
