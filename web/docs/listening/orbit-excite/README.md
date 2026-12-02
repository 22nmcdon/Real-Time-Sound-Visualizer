# Orbit's mallet (2 Dec)

A listening study: which burst into Orbit's modes at a note's start, if any, belongs. `index.html` is the page.

    python3 web/docs/listening/orbit-excite/study.py   # renders through build.py's patched copy of the core: results.json, audio/
    python3 web/docs/listening/orbit-excite/page.py    # index.html

`excite.h` is the prototype exciter; `build.py` patches a copy of the core in `core/build/orbitexcite/` to call it.
Nothing under `core/include` is changed. `pagebits.py` is the Plane prototypes' (claude/plane-prototypes).
