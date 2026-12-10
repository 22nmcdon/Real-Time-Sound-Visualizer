# The piano, round 33: headroom, the page, the bass's bridge and the board's low modes (11 Dec)

    python3 web/docs/listening/lead-over-bed/piano26/build.py           # the engine (switches 38 to 41 are this round's)
    python3 web/docs/listening/lead-over-bed/piano33/measure33.py nulls # the measures' nulls
    python3 web/docs/listening/lead-over-bed/piano33/measure33.py       # every measure, base against candidates: measure33.json
    python3 web/docs/listening/lead-over-bed/piano33/measure33.py cost  # the native cost
    python3 web/docs/listening/lead-over-bed/piano33/blind33.py         # the blind: piano26/audio/blind33-*.mp3, blind33.json

This round follows an independent review (`../review33/REVIEW.md`), whose plan for rounds 33 to 35 the owner approved, with one rule of
their own now standing: no per-key patching (`../HANDOVER.md`). Nothing below is a per-key gain, peak, fill, level or splice. The base is
unchanged: every change is a switch, off by default, and the blind is of the two that would change it.

## 1. Headroom

**The problem.** The engine had no output stage, and the page wrote its output straight to the speakers. Measured natively, ten notes
at v127 under the pedal peak at:
- +10.8 dBFS at the player;
- +17.8 dBFS at the audience.

**What the worklet does now** (`worklet.js`'s `Headroom`):
- **A fixed half, -6 dB.** It is a power of two, so it is exact and parity can still be to the bit.
- **Then a peak limiter at -1 dBFS.** It looks 64 samples ahead, is let back up over 150 ms, and is smoothed by a 64-sample mean, so
  the ceiling holds at every peak with no step in the gain.

Where nothing needs limiting, the page plays the engine times a half, 63 samples (1.4 ms) late. That holds to a float32 step:
`test26.py` checks it on the page's own path.

A larger fixed cut was the alternative, rejected: one big enough for the worst chord would have left a single mf note near -35 dBFS.

## 2. The page, so the ear can do its job

- **Every key, A0 to C8.**
  - The on-screen keys scroll in their own strip on a narrow window (the page itself never scrolls sideways).
  - The computer keys' octave runs from C0 (N is A0) to C7 (Q is C8). MIDI is blocked inside the artifact viewer.
- **The listening point changes while notes sound.**
  - The point was part of the model, so changing it made a new engine and cut every note. Now the engine builds both points' ears
    (`make_engine.py`'s round 33 block, from the renderer's own setup text with its names renamed), and switch 38 picks one.
  - Steady on either ear, the engine is that point's own engine to the bit, checked on all three parity sequences both ways.
  - A change crossfades the two ears over 0.3 s, both running only then.
  - The ring banks and the duplex are shared, fed the crossfaded signal, so a pedalled chord rings on through the change.
  - The listener EQs of rounds 28, 31 and 32, round 30's room seed and round 31's moving room follow only the point the engine was made
    at. None of them is in the base or on this page.
- **Live A/B.** This round's switches act on held notes, and the page test presses them with a key held. The exception is the bridge's
  horizontal polarisations, which come with the next note; the switch's text says so.
- **Figures.** A player for the review's listening list:
  - held C2, C3 and G3;
  - a voicing over C3 to A3;
  - staccato C1, D#1 and C2;
  - C5 among B4 and D5;
  - a loud pedalled chord, for the headroom.

## 3. The bass's bridge (switch 39), and where I part from the review

**What the review found.** Round 10 cut the bass's bridge coupling to a twentieth (`cs_s1`'s floor, A0 to C3). It did so to keep the
upper partials to Bensa's fall, since a resistive bridge takes the same loss a second from every partial. The bass lost its prompt stage:
- one slope, with early decay about equal to late;
- a step in rate across C#3 to G3, where the floor ramps up.

The review proposed a frequency-dependent bridge.

**What I measured.** A frequency-dependent bridge alone does not give two stages in this model, and neither does an unequal strike:
- **The bridge alone:** a one-pole low pass on the bridge force, cornered at 2, 3 or 5 times the fundamental, at one coupling for every
  key. The bass decays three to four times faster, in one slope (C2: -6.5 dB/s early, -6.7 late).
- **An unequal strike:** each string's felt stiffness spread by up to +-90 per cent. C2's late decay is unmoved.

The reason is Weinreich's own. A unison's out-of-phase motion puts no force on the bridge, so it is heard only as mistuning turns it
in-phase. A bass unison is mistuned by hundredths of a hertz, so that takes tens of seconds.

**What gives two stages:**
- **The string's horizontal polarisation,** given to every string, lone strings included. It is heard and coupled at half its string's
  weight, struck at 0.4 of its string's force, and tuned 0.3 cents off it.
- **On the bridge's other direction.** The twins meet the bridge on a coordinate of their own, where they lose a twentieth of what the
  vertical strings lose as a group. Joined to the vertical's one bridge point instead, they only joined the in-phase motion and sped the
  one slope up (measured).
- **Range.** Twins are full to C5 and fade out by C6; there are none above, for the treble's own decay and for the cost.

The rungs set the prompt stage at 1, 2 or 3 times the usual coupling. Rung 2 is the candidate.

| from the voice's raw bridge force (solo 6) | base | rung 1 | **rung 2** | rung 3 |
|---|---|---|---|---|
| keys A0-C4 where early is not 1.5 x late | 33 of 40 | 39 | **0** | 0 |
| C2, early / late, dB/s | -2.1 / -2.1 | -5.6 / -4.6 | **-9.2 / -3.8** | -12.7 / -2.3 |
| held decay C3 to A3, dB/s (0.3-1.5 s) | -3.2 ... -18.0 | -8.1 ... -12.3 | **-11.2 ... -14.7** | -11.7 ... -12.9 |
| largest neighbour step across C3-A3 | 1.42 | | **1.11** | |
| upper partials' fall over the base's (median, A0-C3) | 1 | 1.00 | **1.03** | |

The null for the upper partials is the same bridge without its fall in frequency (switch 41, a diagnosis, moves the corner). That is
the resistive bridge round 10 rejected, and it falls 2.5 times faster.

The coupling acts at once on held notes; the polarisations need the next note.

**Cost:** about 3 points of one core at 16 voices, from the twins.

## 4. The board's low modes (switch 40), and where the figure comes from

**The figure.** The review proposed a Q of about 10 to 30 below 400 Hz, a loss factor of 3 to 10 per cent, "as in an assembled
instrument", without a source. The published numbers:
- **The model already uses** 1 to 3 per cent, Ege, Boutillon and Rébillat's mean for an assembled upright (2013).
- **They find more** only at the lowest few resonances, probably from losses at the rim.
- **Suzuki (1986),** as reported by Miranda Valiente, Squicciarini and Thompson, gives 0.032 for the first mode and 0.01 to 0.015 above.
- **Miranda Valiente's range** for a finished board in a piano is 0.007 to 0.047.

So the switch is a ladder: the modes under 350 Hz (fading out by 500) get 2, 3 or 5 times their loss.
- **x2** is inside the published spread.
- **x3** is the review's figure.
- **x5** goes past what has been measured.

**Gains left as they were,** unlike round 29's power-keeping. A mode's drive and radiation do not change with its loss, so a lossier
mode rings less and radiates less in all. Power-keeping (tried first) only spread the cluster's energy wider and earlier: C5's thud
rose 4 dB.

| at the player | base | x2 | **x3** | x5 |
|---|---|---|---|---|
| cluster 220 / 245 / 258 Hz over the 100-600 Hz median, dB | +18.5 / +19.7 / +17.2 | +15.1 / +17.5 / +14.4 | **+12.8 / +16.1 / +13.0** | +10.9 / +15.0 / +12.5 |
| C5, string solo: thud / boom / bright, dB over the body | -6.8 / -27.3 / +5.4 | -9.5 / -42.6 / +5.5 | **-11.9 / -53.7 / +5.5** | -16.3 / -65.2 / +5.5 |
| B4 / D5 thud | -23.6 / -29.5 | -26.4 / -31.8 | **-28.9 / -33.8** | -33.4 / -37.0 |
| hum after staccato C1 / D#1 / C2 / D#2, dB under the note | -10 / -12 / -23 / -10 | -17 / -23 / -30 / -22 | **-23 / -33 / -37 / -32** | -33 / -47 / -48 / -49 |

The review's target, the cluster no more than 6 to 8 dB over its band, is not reached even at x5. Most of the cluster's height is the
modes' strength at the player, how hard they are driven and heard there, not their Q. That points to round 34's listener work.

**The knock.** It loses its boom (the ringing) at every rung, and its thud falls with every key's. C5 still stands about 17 dB over B4
and D5: that is its trim (+13.9 dB), round 35's refit, as the brief said it would be. C5's trim is untouched.

**Costs:**
- **The keys trimmed against the cluster come out quieter.** At x3, 0.8 s level: A2 -9 dB, A3 -8, C4 -5. The trims were set to make
  up for these modes. The page's switch says so, and the refit is round 35's.
- **The treble loses about 2.5 dB** of what the meter called loudness: the boom the review found in the treble's sound, which the board
  held.
- **Nothing in compute.**

## 5. Loudness, by a measure that can show it

The review showed K-weighted loudness over 0.8 s misjudging the low keys and the treble. `measure33.py` reads:
- **ISO 226:2003's contours** at a stated playback level (-20 dBFS RMS heard at 75 dB SPL), a third-octave band at a time, in sones,
  summed.
- **Over 30 to 500 ms of a note held 1 s.**

It is not Zwicker's model: it has no masking between bands. ISO 532-1's library could not be installed here.

With the bridge at x2 and the board at x3 (the board measured here is rung 2 of switch 40, x3), against the base:
- **At the player,** a median of -2.1 on a scale where +10 is twice as loud. A2 is -6, which puts it about 8 under its neighbours against
  4.5 before. E6 to G6 are -3 to -5.
- **At the audience,** a median of -1.7.

## 6. Cost, natively, against a Raspberry Pi 5

The engine's own time over the audio's, natively in this container (two runs agreed within 2 points):

| | idle | 16 voices struck under the pedal |
|---|---|---|
| base | 26-28 % of a core | 45-46 % |
| bridge x2 + board x3 | 27 % | 48-49 % |

**The Pi 5.** I assume its Cortex-A76 at 2.4 GHz runs this single-threaded engine three times slower than one core here (a typical
single-thread ratio; not measured). On that assumption:
- the base idles at about 80 per cent of a Pi 5 core, and needs about 135 per cent at 16 voices;
- the candidate needs about 145 per cent at 16 voices.

It does not fit on one Pi 5 core today, with or without this round. As the review said, the fixed banks cost the most (the 256-mode
board heard twice, the pedal bank, the keybed, the halo and the room); round 34 makes the board smaller. No bound is set.

**The browser's cost checks** failed at 8 and 16 voices on a quiet machine in this session too (the handover blamed a slowed machine).
They are the same as round 32's.

## 7. Tests

`test26.py` gained:
- **The headroom:** a ff pedalled ten-note chord under 0 dBFS at both points on the page's path, and the exact half where nothing is
  limited.
- **The two ears:**
  - each, steady, to the bit;
  - a held chord through two changes at each point's own level;
  - no gap in either crossfade;
  - the worklet with a scripted change.
- **The page:**
  - A0 and C8 from the computer's and the screen's keys;
  - a point change with a key held starting no engine;
  - this round's two switches pressed with a key held.
- **The bridge:**
  - two stages at every key A0 to C4;
  - no step C3 to A3;
  - the upper partials' fall kept.
- **The board:** C5's boom down with its bright attack unmoved, and the hum after four staccato low notes down.
- **measure33's nulls.**

Each has its null, and each null was seen to fail: round 32's page, the base, the resistive bridge, 250 Hz laid on the base, a held
note, and synthetic one- and two-stage envelopes. The cluster and the native cost are reported, not held.

The page check's lists (this round's switches, this round's trill pairs) are round 33's now; their nulls are as they were.

Earlier parity jobs ask the worklet for its raw path, so they still hold the engine itself.

**Tests I would retire or rewrite** (none touched; the owner's word first):
1. **Retire with round 32's switches,** which the owner did not accept: "the A2 fix brings A2's onset within 3 dB" (left failing by
   design) and "the C5 fix: ..." (judged by the measure it was tuned on).
2. **Rewrite as reported diagnostics, not held.** These assert that a defect exists, and fail when it is fixed: "C5's thud stands out as
   built", "trill under 1 dB as built", "B6's fundamental in a notch of the room" (B6 was the wrong key), "as is F#6 lies over 3 dB
   under", and "the A2 fix check's null: the base's is over 5 dB under".
3. **Retire:** "sweep flags C5 / C#5 / D5 / B6 at the player", the sweep's null, the C6 splice, round 31's five flags and F7's two.
   They read JSON written in earlier rounds (flags30.json, flags31.json), by thresholds fitted to make those keys flag, one of them the
   wrong key.
4. **Rewrite:** "averaged table check's null: the point's own table against itself", whose null cannot fail (b - b == 0). Its null
   should be a perturbed table.
5. **Rewrite to run on the page's base too** (24=2, 28=2, which have no offline counterpart): "every switch moves the sound". It now
   proves only that the output differs by more than -100 dB. Each switch should be checked for what it says.
6. **Rewrite to read what the page sends** (the page test now records every message): "the page sends the accepted base", a text
   match.
7. **Rewrite against a stated budget,** natively, once the owner sets one: the browser's "no underrun" checks, which pass or fail with
   the container.

## 8. What to listen for

In the live page, holding notes and flipping the switches:
- **The bass's bridge, x2** (try x1 and x3): held C2, C3 and G3, and the voicing over C3 to A3.
  - The bass should fall noticeably in its first second, then hold a quieter tail, instead of sustaining like an organ.
  - The voicing's lower and upper notes should fade together, without the bass holding on while the top dies.
- **The board's low modes, x3** (try x2, the top of what has been measured, and x5):
  - C5 in the string solo: the knock should lose its ringing boom. Whatever thud remains is C5's level, round 35's.
  - Staccato C1 and C2, on headphones: the low hum after the key is up should go.
  - A2, A3 and C4 will sound quieter. That is expected (section 4), not the change working wrongly.
- **The listening point,** switched while a pedalled low chord rings: the review's question is whether the ring changes level with the
  point.
- **The lowest octave,** A0 to B1 played slowly (the review's hammer question, round 34's).
- **A loud chord** (the figure, or your own): no crackle.

The blind has both changes against the base, at both points.

## 9. After the owner's answers: C5, part by part

The owner, with the board at x3 in the string solo: "the C5 boom is not gone, still there". In the blind: "the C5 is still very prominent
in all of them". measure33's boom (under 0.7 f0, 40-300 ms) fell 26 dB, so what the owner hears is not what it reads.

`c5parts.py` plays B4, C5 and D5 at mf at the player in seventeen configurations: each part alone, each part taken out, the trims from
one smooth curve, the audience. It reads C5's loudness over its neighbours' mean, by measure33's ISO 226 sones, where +10 is twice as
loud.

| | C5 over B4/D5 |
|---|---|
| the whole sound | +2.8 |
| the string alone, before its trim, the board and the listener (solo 6) | +0.3 |
| string only (through the board, to the player) | +2.2 |
| without the thump, the knock, the ring, the room or the duplex | +1.9 to +3.4 |
| the board's low modes x3 | +3.2 |
| at the audience | -1.4 |
| the trims from one smooth curve (switch 42) | -12.1 |
| the trims from one smooth curve and the voicing smoothed (42 and 10=2) | -2.6 |

**The parts are not it.** Taking out the thump, the knock, the ring, the room or the duplex leaves C5 where it stands, and so does the
board. The string alone is level with its neighbours: in the raw bridge force, B4, C5, C#5 and D5 have the same balance of partials to
a dB.

**The path is not it either.** From C5's place the path to the player is no weaker at C5's partials than from B4's or D5's (f0 -8.3 dB,
against -11.1 and -7.6), and the same across 300-500 Hz.

**What C5 has that its neighbours do not are its per-key tables:**
- its loudness trim, +13.9 dB at v80, where B4's is -7.5;
- its treble voicing at the table's limit, -15 dB, two shelves over 1.2 kHz.

So C5's low end (the hammer's blow at 300-500 Hz and its 523 Hz fundamental) stands about 14 dB up, while its upper partials sit near
level. In the string solo's first 40 ms, C5's strongest content under its fundamental is 4 to 6 dB under the fundamental itself, against
17 under for B4 and 30 for D5. The board's change sits under 500 Hz and after 40 ms, so it cannot reach this.

That is also why round 27 found that flattening the trims, or the voicing, alone moved nothing: the measure then was thud over body,
both under 1.2 kHz, which neither table changes the ratio of.

**With both tables from smooth curves,** A4 to E5 come into line: loudness 39.8, 39.6, 36.8, 39.9, 39.2, 35.7. C5's early low content
is no longer the odd one (-8.4 dB of its total, against B4's -7.2 and A4's -11.4). The trims alone from the curve leave C5 12 under
its neighbours: they need the voicing with them.

**My reading:** what the owner hears on C5 is the two per-key tables together, so round 35's refit should come forward, of the trims and
the voicing together.

**On the page:**
- **"C5: the per-key tables",** a diagnosis, not a fix: as is, the trims from one smooth curve, and the trims and the voicing both smooth.
  It acts from the next note.
- **"C5, part by part",** a labelled listening ladder of fifteen clips (`c5ladder.py`): B4-C5-D5 phrases, each matched to -23 LUFS so
  C5 stands within each as that version has it.

## 10. After the owner's answers: the "perfect" low notes

The owner: the lowest octave "sounds pretty good", but the low notes sound too "perfect", "hardly any piano has low notes that sound that
perfectly in tune". `bass_tuning.py` reads the strings themselves (solo 6), A0 to C3, at v80, held 5 s:

- **The stretch is nearly none:** f1 is -1 to -2.3 cents against equal temperament from A0 to C3. The model tunes each octave so the
  lower note's second partial meets the upper note's fundamental, 2:1 with its own small B (`piano6::stretchCents`).
  - A grand tuned by ear is usually far flatter in the bass, tens of cents at A0 (the Railsback curve; general knowledge, my reading).
    Tuners match the octaves on higher partials (4:2, 6:3), which the bass's audible partials make the ones heard.
- **The octaves are pure:**
  - up to E2, an octave's second partial meets the fundamental above to 0.00-0.02 Hz, so a bass octave does not beat at all;
  - from F2 to C3, 0.1 to 0.25 Hz.
- **The unisons barely beat below D2:**
  - the fundamental's envelope swings 2 dB at most from A0 to C#2, and its fourth partial's barely at all (0.1 to 1.9 dB to A#1);
  - from D2 up the fourth partial swings 12 to 24 dB;
  - the lone strings (A0 to F#1) have a second polarisation only 0.35-0.5 cents off.
- **The lowest octave is less inharmonic than intended:**
  - fitted to its first sixteen partials (each within 0.3 to 1.4 cents of the fit), B is about 4e-5 at A0, 7e-5 at C1 and 1e-4 at A1;
  - the code's target, from Galembo and Askenfelt via the research, is 1.6e-4 at A0, falling to 1e-4 near C3;
  - so A0's partials sit about a quarter as far sharp as intended;
  - medium confidence: a fit over 24 partials failed (my peak-picking, not the model), so the top of the octave's spectrum is unread.

**My reading:** the "perfect" sound is the model missing physics, not a piano's character:
- too little stretch, and octaves tuned to 2:1;
- too little inharmonicity at the very bottom;
- unisons that barely beat below D2.

These are round 34 items: the stretch from the partials tuners match; the dispersion reaching its B in the lowest octave; the unisons'
detuning and the lone strings' second polarisation, sized from the research.

A "condition" or "tuning" choice (a lived-in piano against a well-kept one) is a future idea, one control on the whole design; it is in
`../HANDOVER.md`'s list.

## 11. After the owner's answers: the knock against the tone, by velocity

The owner: with the velocity up, "the lower notes' knocks get much louder, more noticeable than the actual sound". `knock_velocity.py`
reads, A0 to C3 at the player, at v40, v80, v110 and v127, each part alone: the keybed knock, the thump, the string's attack and its
tone.

- **The knock grows with the tone, not faster.** From v40 to v127:
  - the keybed knock grows 22.4 to 23.0 dB at every key;
  - the tone grows 23.4 dB at A0, 23.1 at C1, 20.2 at C2 and 19.9 at C3.
  - So the knock over the tone moves by under 3 dB: -10.2 to -11.1 at A0, -18.3 to -15.6 at C2.
- **The attack's top doesn't grow with velocity.** The 2-8 kHz in the first 40 ms against the tone's stays at or under the tone's from
  v80 up.
  - At v40, from A0 to A1, the attack is brighter than at v80 (+15 to +19 dB against -0.5 to -5). I can't yet explain it.
- **The knock is about the same at every key; the lowest octave's tone is weaker.** In loudness the keybed knock is 1.6 to 8 steps under
  the tone from A0 to C1 at every velocity, against 10 to 11 under from E1 up. Measured as level: at v127, A0's tone is -22.4 dB, against
  -17 to -19 from E1 to E2.

**My reading:** by these measures the model doesn't show the knock outgrowing the tone. What the owner hears may be the lowest octave's
knock standing near its weak tone, made easier to hear by playing louder. It goes to round 34's hammer law with the rest:
- one smooth law;
- the felt's hysteresis (alpha is 0 today);
- the knock's level by key and velocity, against the tone it sits under.
