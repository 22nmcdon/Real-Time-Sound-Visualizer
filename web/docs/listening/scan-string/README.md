# Scan String: the design's listening study (3 Dec)

The listening page and the measures behind `web/docs/scan-string.md`. `index.html` is the page.

    python3 web/docs/listening/scan-string/study.py   # the clips, through build.py's patched copy of the core: results.json, audio/
    python3 web/docs/listening/scan-string/page.py    # index.html
    python3 web/docs/listening/scan-string/tools/tstats.py ring|even      # closed loop: the tables' colour at every twentieth
    python3 web/docs/listening/scan-string/tools/openloop.py ring even    # open loop: each step on each sound's recorded readings
    python3 web/docs/listening/scan-string/tools/arc.py                   # the even law's placement, u = S^0.3

`sstring.h` holds both engines - the loop study's ring to the line (`claude/loop-study`), and the
same string solved a harmonic at a time - and the law's settings from the environment; `laws.py`
names the laws tried (`ring`, the prototype; `tk16`, `prop` and `f60`, the first tries, kept for the
record; `even`, the proposal). `build.py` patches one line of a copy of `scan.h`; with the String at
nought the copy is the core to the bit. `tools/equiv.cpp` holds the modal string to the ring,
`tools/cost.cpp` measures both, `tools/slosh.cpp` is the harmonics' ringing check with its null.
`common.py`'s render, cache and two-second lead-in are the loop study's.
