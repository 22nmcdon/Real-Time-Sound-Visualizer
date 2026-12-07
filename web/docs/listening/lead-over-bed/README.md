# A lead over a bed: the design's listening study (5 Dec)

The listening page and the numbers behind `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/layer_check.py   # today's Layer proved: each hand alone is its one-hand sound to the bit
    python3 web/docs/listening/lead-over-bed/measures.py      # each piano on single notes: measures.json
    python3 web/docs/listening/lead-over-bed/study.py         # the clips and the picture's part: audio/, results.json
    python3 web/docs/listening/lead-over-bed/page.py          # index.html

`common.py` builds the core's renderer (`core/tests/tools/render_cpp.cpp` over `core/include`, untouched)
and `piano_render` into `core/build/leadoverbed/`, and holds the owner's bed, the phrase, loudness
(BS.1770's K weighting, ungated) and the mp3 writer. `piano.h` is the three modelled pianos and nothing
else - study-only, included by nothing under `core/`; `piano_render.cpp` plays a note list through one.
`page_css.txt` is the scan-string page's stylesheet, so the listening pages look alike.

No sampled piano is in this directory or was used: the Salamander reference the study meant to hold
beside the prototypes could not be fetched in the session (the network refused it), and nothing from
the owner's jazz app is used.

Two things found on the way, kept here for whoever builds it:

- A rack module's upper-hand fields (`dl1.mix.b`) are read only while `bPlane` is on (`restore.h`,
  `rackOwn`). Without it the study's first layered render played the bed's ambience on the piano.
- Partials of a decaying modal bank left to decay reach the denormals, and `std::complex`'s multiply
  checks for infinities at -O2 without `-ffast-math`: together they made prototype A sixty times slower
  than its arithmetic (12 per cent of a core a voice, against 0.18).
