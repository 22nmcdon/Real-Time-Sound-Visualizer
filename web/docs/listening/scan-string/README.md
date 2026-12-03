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

## Round 2 (3 Dec): the tremolo

The owner heard round 1's middle as a tremolo. `round2.html` is the page; `round2/` holds what made it.

    python3 web/docs/listening/scan-string/round2/measure.py LAW 0.05   # the tremolo band at every 5%: m-LAW.json
    python3 web/docs/listening/scan-string/round2/openmod.py LAW ...    # the same, open loop: openmod.json
    python3 web/docs/listening/scan-string/round2/arc2.py calm swing    # each law's knob placed: arc2.json
    python3 web/docs/listening/scan-string/round2/evenness.py LAW ...   # round 1's step check: openloop2.json
    python3 web/docs/listening/scan-string/round2/clicks2.py            # the click count and its null: clicks2.json
    python3 web/docs/listening/scan-string/round2/rest2.py              # nought to the bit, and its null: rest2.json
    python3 web/docs/listening/scan-string/round2/study2.py             # the long clips: audio2/, results2.json
    python3 web/docs/listening/scan-string/round2/page2.py              # round2.html

`long.py` is the phrase (a chord held 20 s, a change, another 10 s) and the measure: the modulation
spectrum of each table's harmonics 1 to 16, frame by frame, as swell (0.25-2 Hz), tremolo (2-8 Hz) and
flutter (8-30 Hz). `laws.py` gains `calm` (a) and `swing` (b), each placed along its path by `arc2.json`,
and the tries kept for the record (`calm1`, `calmhz`, `swing2`; `variants.py` the others). `sstring.h`
gains each harmonic's own damping, (a)'s and (b)'s laws, the placement table and the click null's kick;
`build.py` also counts note-ons for (b), which changes no sound (`rest2.py`).
