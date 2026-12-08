# A rotary speaker: the design's listening study (8 Dec)

The prototype, the measures and the listening page behind `web/docs/rotary-speaker.md`. `index.html`
is the page; the clips are in `audio/`. Nothing here is in the instrument: `web/scope.html`, `core/`
and `plugin/` are untouched, and the sources are rendered by the core as it is.

    python3 web/docs/listening/rotary/measures.py          # every check and its null: results.json (a name or two runs only those)
    python3 web/docs/listening/rotary/study.py             # the clips, through the core and then the prototype: audio/, clips.json
    python3 web/docs/listening/rotary/page.py              # index.html

`rotary.h` is the prototype, written in the shape of the core's rack stages (`scope/space.h`) so that it
can become one; `rotary_cli.cpp` runs it on a file of float32 pairs, with settings and timed changes on
its command line, and times it (`--bench`) and probes its crossover (`--probe xover`). `common.py`
builds both programs into `core/build/rotary/` (ignored), renders the sources with `render_cpp` (two
seconds of lead-in, recorded before the limiter) and caches every render there, and holds the
readings: the Hilbert envelope and frequency, BS.1770 loudness, the third-octave mono fold, the
figure's tilt and `honestytest.py`'s movement. The clicks are counted by the core's own rule,
imported from `core/tests/pieces/clicks.py`.

No recording was used for anything, as the owner's rule has it: every number is the research's
(`web/docs/research/rotary-and-organ.md`), a factory figure, an enthusiast's or a model choice, and the
design's first table says which.
