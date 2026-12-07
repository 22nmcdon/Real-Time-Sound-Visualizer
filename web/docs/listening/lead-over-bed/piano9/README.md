# The piano, round 9: the board rebuilt from the research (7 Dec)

The listening page and numbers behind "Round 9 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page;
`research.md` is the owner's soundboard research it follows.

    python3 web/docs/listening/lead-over-bed/piano9/plate9.py     # the plate model's table (plate9_table.h) and validation: plate9.json
    python3 web/docs/listening/lead-over-bed/piano9/study9.py     # the voicing (voicing9.h), the clips, the measures: audio/, results9.json
    python3 web/docs/listening/lead-over-bed/piano9/page9.py      # index.html (its words in words9.py, their numbers read from the results)

`piano9_render.cpp` is round 8's renderer with the board's changes as tokens (`eta2`, `alloc`, `plate=K`, `voiced`); the
scripts write round 8's base as "r9", which renders to the bit as it, and round 8's regions likewise. `piano9.h` holds
the damping, the allocation, the band matching and the rank-K drive. No piano recording was read, fitted to or shipped.

Found on the way:

- **Matching a board's power band by band does not keep a note's loudness.** A note's partials sample the board at a
  few frequencies; on a new board C4's fundamental fell between modes and the note was 8 dB quieter, though every third
  of an octave held the base's power. Over the keyboard the mean held (within 0.7 dB) and the keys swung 4 to 5 dB RMS.
- **The base fails the evenness it is held to.** Its neighbouring keys step by a median 2.6 dB, up to 9. Voicing to the
  base copied that; the voicing is fitted to the base's register trend instead.
- **An SVD ignores small rows.** With the bass bridge's map 10 dB down, ranks 16 and 24 dropped bass keys whole; the
  table carries the drive as heard (the bass strings pushing 10 dB harder).
- **Drive-point mobility goes as the drive squared,** so a sign-only drive (round 8's balanced) reads as the base.
- **Localisation and overlap conflict at 256 modes.** Localised as the research says, a key sees an overlap of 0.18
  over f_g; spread until it sees 0.33, neighbours across a rib are 0.94 alike.
- **A treble halo is the fundamental through the whole note.** A measure against the whole strike read nothing on round
  8's regions, because above C5 the strike is mostly that fundamental; round 8's section 6 is corrected.
