# The piano, round 4: what reaches the listener (7 Dec)

The listening page and numbers behind "Round 4 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page;
`research.md` is the owner's second research, kept as received.

    python3 web/docs/listening/lead-over-bed/piano4/fit_trim.py     # the per-key level trim: trim_table.h
    python3 web/docs/listening/lead-over-bed/piano4/measures4.py    # the research's measures and the clicks: measures4.json
    python3 web/docs/listening/lead-over-bed/piano4/study4.py       # the clips and the costs: audio/, results4.json
    python3 web/docs/listening/lead-over-bed/piano4/page4.py        # index.html

`piano4_render.cpp` plays round 2's voice with round 3's best (centred) as "base", and round 4's changes named in the
model ("base+rad+ms"). `piano4.h` holds the board rebuilt from round 3's draws (the same poles, copied, so the base is
round 3's best to the bit at middle C), its radiation weighting and mid/side, the frame bank and the halo. Round 2's
`piano2.h` gained one option, `bensa`, off by default; round 2's Fitted renders to the bit as it did, checked against
the header as committed before. The click count is `core/tests/pieces/clicks.py`'s `clicks()`, imported unchanged.

No recording of a piano was read, fitted to or shipped.

Found on the way:

- **Two filterings of one signal are fully coherent.** The research's third-octave coherence reads near 1 for every
  variant here, including round 3's board, whose L and R anticorrelate and fold to mono 4 dB down: it cannot see a
  modal model's width. Its null passed because independent noise reads nought; the model never makes independent
  noise. Correlation, mono loss and the out-of-phase count are the measures that see it.
- **The band filter's floor reads as a slow tail.** C6's and C7's fundamental band stopped falling 40 dB down, which
  looked like an aftersound; the audio's own spectrum has the fundamental 70 dB down by 1.2 s. The fall is fitted only
  until a band has dropped 40 dB, which the ratios' null (partials at 1.5, 2.5 and 3.8 times) required.
- **The frame and the halo rang out into the denormals** between blows, at five per cent of a core; the board's floor
  of 1e-18 fixed it, as it had the board in round 2.
- **Trim the strings, not the blow.** The first trim scaled the hammer's force with the voice, which boosted the top's
  knock with its strings by up to 21 dB; the trim is the strings' radiated level only. The cost is that in the best
  the top's knock is 17 dB weaker against its strings than in *c* alone.
