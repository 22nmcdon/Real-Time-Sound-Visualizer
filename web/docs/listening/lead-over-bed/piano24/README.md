# The piano, round 24: the knock in every note's onset (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano24/measure24.py   # (2): our onset's parts, G4 to E5, pp mf ff, both points: measure24.json
    python3 web/docs/listening/lead-over-bed/piano24/split24.py     # (2): the thump part split at 0.7 f0: split24.json
    python3 web/docs/listening/lead-over-bed/piano24/cands24.py     # (3b): the candidates, read again: cands24.json, cands24_reads.json
    python3 web/docs/listening/lead-over-bed/piano24/study24.py     # results24.json and audio/
    python3 web/docs/listening/lead-over-bed/piano24/page24.py      # index.html, its words from words24.json

The owner found in round 23 that every note in this register knocks; C5 is only the most prominent. The base ("r24") is round 23's to the bit.
New switches, all off by default:

- `onset24=dB`: every key's first 30 ms (its voice and its keybed knock) by dB, back by 40 ms.
- `kkt24`: the keybed knock at Askenfelt and Jansson's timing.
- `thumplp24=Hz`: the thump low-passed again.

`research.md` is the literature, with the caveat that the primary pages were not reachable from the session. Every number is labelled by how it was reached.

Found:

- **C5 is the most prominent because its string onset is the quietest at the player** (29.6 dB down at mf against 21.5 to 26.2 for G4 to E5). Its thump under 0.7 f0 stands 2.4 dB under it, against 18.5 at G4. At the audience C5 is not special.
- **No transient's level against the tone is published.** The one level is relative: the touch-dependent noises are about 25 dB under the string precursor. Ours stands 13.9 to 24 dB under the string's loudest 5 ms, so the knock candidate cuts 11.1 dB.
- **The knock's timing** is our own law, about 4 ms after the string at mf, where the published one gives about 10.
- **The thump** reaches 0.7 f0 (275 to 460 Hz here) and some of the fundamental, where the structure's published resonances are 95 to 330 Hz.
- **The hammer's contact time** is in range at mf (1.1 to 1.6 ms) and about 30 per cent long at pp, against a published span of about 20. That affects brightness, not offered.
- **The touch precursor** (struck touch, 20 to 30 ms before the tone) is missing from the model. Its spectrum is not published, so it is not invented.
- **The nulls:** the thump 6 dB up reads 5.0 to 5.9, through the player's level-dependent occlusion stage. The knock 6 dB up reads 6.02. Each switched off reads nothing. The 0.7 f0 split is tested with sines on either side.

## The diagnosis against a real piano (the owner's addendum)

    python3 web/docs/listening/lead-over-bed/piano24/diag24.py IOWA_DIR     # diag24.json

The owner allowed a real piano to be measured for diagnosis. The set is the University of Iowa Musical Instrument Samples' Steinway model B (Lawrence Fritts, Electronic Music Studios, 2001), G3 to C7 at pp, mf and ff. It was downloaded to a scratch folder outside the repository and deleted when the round was done.

**The Iowa recordings were used for diagnosis only.** Nothing was derived from them: no candidate, filter, spectrum or envelope. None of their audio is on the page or in the repository. `diag24.json` keeps only summary readings per note, no envelopes. The candidates were set before the recordings were read, and none changed after.

Compared only within each note, since the microphones stand in different places: the first 30 ms against the body (0.2 to 0.4 s), band against band (under 0.7 f0, 0.7 f0 to 2 kHz, over 2 kHz), and each band's arrival in the first 50 ms.

The nulls:
- Our start is found 8.8 to 11.7 ms after the key-down: one latency.
- A recording with 50 ms of silence before it reads within 0.26 dB.
- An added thump moves only the low band.

They caught two faults on the way:
- A start found against the floor moved with silence put before it, by 26 dB.
- 2 ms frames could not separate the fundamental from the band under it, so timing is read by a band-pass in the frequency domain.

Found, G4 to E5 at mf:
- **Our start is 14 dB too heavy under the note at the player** (9 at the audience): the low band against the partials is -8 dB in ours, -22 in the real one. This is the thump.
- **The thump's timing matches the real one**: within 6 dB of its loudest in 1 to 3 ms, its energy's centre at 19 to 20 ms in both.
- **The excess is a register effect.** The real one rises about 7 dB an octave; ours is nearly flat. So the excess is about 10 dB in G3 to F#4, 14 in G4 to E5, 10 in F5 to C6, and none above C#6.
- **Our start is 5 to 7 dB too light in its partials** (14 and 12 dB over the body, against 19).
- **Over 2 kHz it is 8 dB too strong against a duller body, and it arrives late**: 9 ms to come within 6 dB of its loudest, against 2 to 3, and up to 30 at E5. Taken apart, that swell is in the string voice, not the room, the duplex, the board's high band or the treble voicing.
