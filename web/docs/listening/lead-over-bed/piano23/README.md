# The piano, round 23: the onset or the body? (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano23/smooth23.py    # (3): tables/tone_s23.txt, vt_s23.txt (refit), vt_s23m.txt (trims smoothed), smooth23.json
    python3 web/docs/listening/lead-over-bed/piano23/study23.py     # results23.json and audio/
    python3 web/docs/listening/lead-over-bed/piano23/page23.py      # index.html, its words from words23.json

The base ("r23") is round 22's to the bit. Two new switches, both off by default:

- `keyas23=K:J` strikes key K with key J's settings: its hammer, treble voicing, loudness trims, thump level and keybed knock. K keeps its own strings and pitch.
- `body23=K,K:dB` raises those keys' voices from 30 ms, ramped over 10 ms.

Checked: with `keyas23=72:74`, the mid figure is the same to the sample until C5 goes down. With `body23=72,73:6`, it is the same until C5's 30 ms.

Found:

- **The onset swap is mostly a level swap.** With D5's settings, C5's first 30 ms is 8.6 dB quieter. With C5's, D5's is 11.8 dB louder (alone, at the player). Most of that is the two trims, +7 and -8.
  The graft is an equal-power crossfade from 26 to 34 ms between two whole renders. Round 7's click detector finds no click in any of the 24 clips. Its null, a hard splice of the same renders, is found in every case.
- **The body raise** is +2.6, +5.4 and +8.2 dB heard over 50 ms to 1 s for +3, +6 and +9. It acts on the voice only, not on the board's and room's share that is already sounding. The first 30 ms is the same to the bit.
- **The smoothed voicing** (a seven-key median, then a cubic over C2 to C6) moved the treble voicing 7.1 dB per key on average. The most: C6 -26, C5 +21, C#5 +20.
  Refitted, the loudness leaves at most 0.3 dB, where the base's leaves 1.6. C5's trim falls from +7.3 to -0.2 dB at velocity 80: with a smooth treble it needs no large lift.
- **Smoothing the trims as well breaks the loudness, by up to 10.4 dB.** The trims correct a jagged instrument, so smoothing them takes the correction away. Offered as asked, labelled so.
