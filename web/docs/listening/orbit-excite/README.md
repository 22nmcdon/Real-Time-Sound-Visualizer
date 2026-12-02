# Orbit's mallet (2 Dec)

A listening study: which burst into Orbit's modes at a note's start, if any, belongs. `index.html` is the page.

    python3 web/docs/listening/orbit-excite/study.py   # renders through build.py's patched copy of the core: results.json, audio/
    python3 web/docs/listening/orbit-excite/page.py    # index.html

`excite.h` is the prototype exciter; `build.py` patches a copy of the core in `core/build/orbitexcite/` to call it.
Nothing under `core/include` is changed. `pagebits.py` is the Plane prototypes' (claude/plane-prototypes).

## Round 2 (2 Dec)

`round2.html`: what round 1's "cuts and peaks" were, round 1's bursts with those faults fixed, and gentle tuned bursts held to the onset.

    python3 web/docs/listening/orbit-excite/diag.py          # round 1's onsets: diag.json
    python3 web/docs/listening/orbit-excite/study2.py        # round 2's clips through build2.py's copy of the core: results2.json, audio2/
    python3 web/docs/listening/orbit-excite/diag.py round2   # round 2 through the output limiter, into diag.json
    python3 web/docs/listening/orbit-excite/page2.py         # round2.html

`excite2.h` is round 2's prototype (it says what changed from round 1's and why); `build2.py` patches a third copy of the
core, `core/build/orbitexcite/include-proto2`, in five places. Round 1's `excite.h` and `build.py` are untouched.
