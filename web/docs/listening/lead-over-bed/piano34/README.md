# The piano, round 34: the per-key patches out, the structure one design (11 Dec)

    python3 web/docs/listening/lead-over-bed/piano26/build.py        # the engine (switches 44 to 51 are this round's; solo 7 a diagnosis)
    python3 web/docs/listening/lead-over-bed/piano34/hammer34.py      # the smooth hammer law: tables/hr_s34.txt, hammer34.json
    python3 web/docs/listening/lead-over-bed/piano34/tables34.py      # the smooth trims and voicing: tables/vt_s34.txt, tone_s34.txt, tables34.json
    python3 web/docs/listening/lead-over-bed/piano34/blind34.py       # the blind: piano26/audio/blind34-*.mp3, blind34.json

The owner, after round 33: take the bridge (x2) and the board (x3) into the base, and "go to round 34, where we remove the per note
patches before doing anything about" the low notes' knocks. The answers are in `../piano33/owner-answers.md`.

**The base** is now round 33's with the bridge and the board (24=2, 28=2, 39=2, 40=2).

**Round 34** is a ladder of switches on top of it, each off by default, so the base renders as before (parity holds to the bit). On the
page the ladder's six steps are one control, each adding to the one before. The blind is round 34 whole against the new base.

**The per-key patches are out of round 34.** With every step on, nothing that plays is per-key:
- no per-key gain, peak, fill or level;
- the hammer from one law;
- the trims and the voicing from smooth curves, with piano4's per-key trim off too.

The round 27-32 patch switches (11, 16-21, 25-27, 29, 30, 32-37) are off in the base. They stay in the engine as diagnoses, because
tests still hold them. The review's list of them is complete; piano4's per-key trim table (`trimDb`), which the review did not name, is
off with the smooth tables too.

## The steps, what each should sound like, and what was measured

| step | switch | what it is | should sound like | measured |
|---|---|---|---|---|
| 0 | | model tokens read whole, not by substring | nothing (the base to the bit) | parity to the bit on all six sequences |
| 1 | 44, 45 | the ring, halo and duplex driven by the board's motion, not by what the listener hears; the room fed the whole mix | the pedal's ring no longer changes level when you change the listening point (beyond each point's treble tilt) | ring alone, player against audience: 1.96 -> 0.51 dB (pedalled D2-D3-D4), 5.09 -> 3.64 (a C4-C5 figure); gains 0.70 and 1.84 keep the levels at the player |
| 2 | 46 | the dampers to G6, as the halo's own source (Haigh, Dunkerley and Rogers: G#6 to C8 undamped) has it, where `damped()` stopped at E6; round 31's taper moved up with them | F6 to G6 now stop when let go, gently (the taper gives them 1 to 1.5 s); the edge is at G6/G#6 | G6 falls 4.5 dB more in the 150 ms after a short note; G#6 unchanged |
| 3 | 47=2 | one listener to 2 kHz, where two models were stitched at 1.2 kHz through D6's fundamental; and a cheaper board, its modes over 2 kHz not run (about 140 of 256), the high band from the strings' drive at +18 dB | the treble's colour more even across C6-B6; the rest much as before | native cost idle 29.7 -> 20.8 % of a core, 16 voices 51.6 -> 39.9 % |
| 4 | 49 | one smooth hammer law (`hammer34.py`): effective contact, exponent, mass and strike ratio on smooth curves, the felt's hysteresis (alpha 5 us, every key), each key's K solved to the same rule; no topHard, topLight, round 29 splice or relevel | no timbre steps at G#1, C#3 or C6 | largest neighbour step in effective contact 76 -> 7 per cent; every key within 7.5 per cent of the curve; peak force C3 -> C#3 16.4 -> 21.1 N became 18.5 -> 19.7 |
| 5 | 50=3 | the bass's tuning: dispersion reaching its B (6 allpass stages at C3 to 24 at A0); the stretch tuners use (octaves matched 6:3 below C3, 4:2 to C4, on the strings' own B); the unisons' detuning from the research | the bass less "perfect": octaves that beat, a lowest octave more metallic and flatter | B at A0 4.1e-5 -> 1.8e-4 (the target 1.6e-4); A0 -2.4 -> -13.2 cents, C1 -8.3, C2 -4.5; bass octaves beat 0.1-0.4 Hz where they beat 0.00-0.03 |
| 6 | 51 | the trims and the voicing from smooth curves fitted on the new structure, piano4's per-key trim off | C5 in line with its neighbours; the keyboard more even in loudness | loudness spread (std, ISO 226 sones) 9.0 -> 4.6 at v40, 8.1 -> 3.9 at v80, 7.5 -> 3.7 at v110 |

## Where it fell short, and why

- **The cheaper board has 140 modes, not 64 to 96.** 64 to 96 modes reach only about 1 kHz, which would put the stitch back through
  C6 and D6. The brief also asked for one listener through D6, so the cut is at 2 kHz. It still saves a third of the idle cost.
- **The ±3 dB mark for the smooth tables is not met.** About 35 keys at each velocity stay 3 to 12 dB off even, and none was trimmed
  away. That would be fitting keys, which the owner's rule forbids. Two design causes, each measured:
  - **The path to one listening point:** the string solo has 45 keys past ±3. Round 30's listener averaged over a 10 cm ball changes
    nothing (std 3.9 -> 3.8), as the review predicted at these wavelengths.
  - **The strings themselves, in the treble:** the raw bridge force (solo 6) swings ±9 dB from C6 up (A6 -8.9, G#6 -7.7, F7 +7.5).
    It is the same on the base before round 34 (std 4.8) and with either unison setting (4.3, 4.5). The cause is not found.
  - These are the next places to look: the plate model's per-point notches (the review's 1b), and the treble's strings.
- **The hammer's first contact could not be the target.** A wave back from the agraffe re-strikes the hammer in the bass, so two
  contacts merge or part and the first contact's length jumps (A1 4.0 ms, G#1 2.3). The law follows the effective duration (impulse
  over peak force) instead, which is continuous.

## The low notes' knock, measured only

The owner asked for it not to be tuned this round. In loudness, the keybed knock's first 60 ms against the tone over 60-500 ms
(`knock34.json`), at v40 / 80 / 110 / 127:

| | A0 | C1 | E1 | A1 | C2 | E2 | A2 | C3 |
|---|---|---|---|---|---|---|---|---|
| new base | -1/-11/-10/-10 | -2/-11/-10/-11 | -6/-14/-12/-13 | -8/-16/-15/-15 | -9/-18/-16/-16 | -10/-17/-14/-14 | -5/-11/-7/-7 | -8/-15/-11/-11 |
| round 34 | -12/-19/-16/-16 | -10/-17/-14/-15 | -9/-16/-13/-13 | -7/-18/-17/-18 | -10/-20/-18/-19 | -3/-13/-10/-11 | -10/-17/-13/-14 | -7/-14/-9/-9 |

On round 34 the lowest octave's knock sits further under its tone, mostly because the smooth trims raise that octave's tone. It is left
for the owner to judge.

## Cost (native, per cent of one core here)

| | idle | 16 voices |
|---|---|---|
| the new base | 29.7-33.4 | 51.6-52.4 |
| round 34 whole | 22.9 | 40.2 |

On a Raspberry Pi 5, at the 3x slower per core assumed in round 33 (not measured), round 34 needs about 70 per cent of a core idle and
120 at 16 voices.

## Tests

`test26.py` gained round 34's fourteen checks, each with a null seen to fail, and solo 7 (the hammers' force) to read the hammer law
through the engine. Changed, because the page changed (not loosened), each stated at its site:
- **"the page sends the accepted base":** its expected line is now the base the owner accepted, with 39=2 and 40=2 in it.
- **"the page offers no switch outside this round's list":** its list is now round 34's ladder.
- **The page test's live switches:** it presses the ladder's last rung with a key held, where round 33's pressed the bridge and board
  cards, which are the base now.

The owner has not approved the list of tests to retire or rewrite (round 33's README, section 7), so none is deleted or loosened. No
patch removal made a check red. The round 27-32 checks hold their switches in the engine, where they still are.
