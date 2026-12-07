# The piano, round 5: the centre and the top (7 Dec)

The listening page and numbers behind "Round 5 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano5/fit_bensa.py    # t3's share of Bensa's losses by key: bensa_table.h
    python3 web/docs/listening/lead-over-bed/piano5/measures5.py    # the centre by band, the top, the clicks: measures5.json
    python3 web/docs/listening/lead-over-bed/piano5/study5.py       # the clips and the costs: audio/, results5.json
    python3 web/docs/listening/lead-over-bed/piano5/page5.py        # index.html

`piano5_render.cpp` plays round 4's best as "base" (to the bit, checked) and round 5's changes named in the model
("base+e1+t2"; the scripts write it "r5+..."). `piano5.h` holds the side's per-band bound and the halo that knows its
keys; round 4's board, frame and halo are used as they are. No piano recording was read, fitted to or shipped.

Found on the way:

- **Read a band with a band pass, not a split.** A band made as one low pass less the one under it passes a partial
  an octave away at about -20 dB, and C7's fundamental stands 45 dB over the board's 1 kHz: the bound read the mid
  8 dB over the side where it was 4.7, and did nothing.
- **Bound in thirds, not octaves**, and **apply the gain to the modes, not through a split**: in octaves the side's
  excess hid beside the mid's power elsewhere in the octave; through a split, unequal gains broke the cancellation
  between neighbours and raised the side by a decibel.
- **Find each mode's band once.** A logarithm per mode per sample made e1 cost 13.5 per cent of a core; 1.6 after.
- **Fade what is left out.** The halo's struck strings cut in one sample clicked as a note began.
- **A count's floor is relative.** t2's two clicks are a hard C6's own onset above 15 kHz at 6e-4 RMS; the base's halo
  filled the 80 ms around it, and with that halo gone the same onset stood eight times over its context.
