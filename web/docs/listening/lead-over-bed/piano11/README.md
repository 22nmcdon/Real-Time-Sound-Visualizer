# The piano, round 11: the knock, and how the sound reaches you (8 Dec)

The listening page and numbers behind "Round 11 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page;
`research-radiation.md` is the owner's research it follows.

    python3 web/docs/listening/lead-over-bed/piano11/plate11.py     # the listening points' microphone weights: tables/mic_*.txt
    python3 web/docs/listening/lead-over-bed/piano11/study11.py     # voicings, clips, measures: results11.json
    python3 web/docs/listening/lead-over-bed/piano11/bass11.py      # the darker bass hammers: tables/hr_bs1.txt, hr_bs2.txt, bass11.json
    python3 web/docs/listening/lead-over-bed/piano11/study11b.py    # their voicings and clips, and the muffle check, into results11.json
    python3 web/docs/listening/lead-over-bed/piano11/study11c.py    # the thump's diagnosis and ladder, and the changes as a ladder
    python3 web/docs/listening/lead-over-bed/piano11/page11.py      # index.html (its words in words11.py)

`piano11_render.cpp` is round 10's renderer with round 11's options (`kn=`, `solo=knock`, `dhp`, `rad=sg`, `mic=`, `lid=`,
`kp`), the microphones and the lid's parameters read from `tables/` at run time; with none of them it plays round 10's
models to the bit. `piano11.h` holds the radiation curve and the lid. No piano recording was read, fitted to or shipped.

Found on the way:

- **Coherence cannot see a phase.** A held chord has a partial or two in a band, and one sinusoid in two channels is fully
  coherent whatever the phase between them. DPA's figure is a correlation; the measure is the zero-lag correlation of
  band-passed channels.
- **A lid tap combs single keys.** At -9 dB, and at the audience level with the direct sound, a few partials meeting the
  comb's peaks or notches moved single keys by up to 6.7 dB. Weaker where the lid is not the main path, and dominant over a
  rim-shadowed direct sound where it is, the comb is under 2 dB but at the audience.
- **Turning the lid on turned round 7's reflections off**, so the first measure of the lid's comb measured both; `lid=bare`
  is the same path with no lid, against which the lid alone is measured.
- **The research's own lid numbers conflict:** a closed lid's cavity boost of up to 5 dB would fail its test of 1.5 dB under
  250 Hz at the audience, so the boost there is 1.5 dB.
- **With the direct path demoted, the treble at two ears is wide.** The direct path, the same in both channels, had hidden
  how differently two points 18 cm apart hear the board above 2 kHz.
- **The evenness measure could not hear a muffled piano.** It reads loudness, and round 10's 1 and 1b were voiced to the
  same loudness, though 1 had 10 to 25 dB less above 2 kHz in the middle. The muffle check (`study11b.py`) reads the share
  above 2 kHz and the centroid there by touch.
- **A bisection's direction is worth a null.** `bass11.py`'s first run narrowed the wrong way and settled on its bounds,
  one step at the old felt and one at 6R; the result read as two steps until set beside their targets.
- **A low band has to clear the notes' fundamentals.** The thump was first read in 30 to 200 Hz with a fourth-order edge,
  which let A3's 220 Hz through and gave every part a thump; at 150 Hz with a steep edge (A3 27 dB down, a null in
  `study11c.py`) the knock was nearly all of it.
- **A cut that leaves a part still too loud reads as no change.** Round 11's knock at -9 dB was still short of Askenfelt's
  40 dB on most keys, and the owner heard it as untouched.
