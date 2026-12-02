# The loop study, round 1 (2 Dec)

A listening study: ways the picture could act back on the sound. `index.html` is the page.

    python3 web/docs/listening/loop-study/study.py   # renders through build.py's patched copy of the core: results.json, audio/
    python3 web/docs/listening/loop-study/page.py    # index.html, its words from words.py

`proto.h` holds the prototypes - what the Picture's Memory pushes, the phosphor's Kinetics, Scan
String, Beam and Gravity - and `build.py` patches a copy of the core in `core/build/loopstudy/` to
call them. Nothing under `core/include` is changed; with no `PROTO_` variable set the copy is the
core to the bit (`study.py`'s `at_rest`). `pagebits.py` is the Plane prototypes'
(claude/plane-prototypes), `common.py` the Orbit exciter study's (claude/orbit-excite-study).
