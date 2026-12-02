# The start of Turning fifths (2 Dec)

An investigation of what the owner heard at the start of the loop study's blind sets 1 and 4
(`claude/loop-study`, `web/docs/listening/loop-study/`). The answer and the clips are in
`index.html`. Nothing under `core/include` is changed.

    python3 web/docs/listening/turning-fifths-start/clips.py   render the clips, audio/ and clips.json
    python3 web/docs/listening/turning-fifths-start/page.py    the page, index.html

- `build.py`, `common.py`, `proto.h`, `pagebits.py`: the loop study's render rig, copied, building into
  `core/build/tfstart`, so the prototypes the study heard can be rendered again here (`avsc.py`).
- `patch.py`: a copy of `core/include` with two diagnostic hooks in `scan.h`'s `scanFollow`, idle without
  their variables (and checked to be the core to the bit): `PATCH_FOLLOW`, the path's follow time in
  seconds in place of `kScanFollow`, and `PATCH_SNAP`, the path taken at once when the figure's centre
  has moved more than that many radii from it or its radius changed by more than that share.
- The measures, each printing what it found: `probe.py` (heard and pre-limit, the stage and the limiter),
  `split.py`, `onset.py` and `tables.py` (when Scan's first table lands, and how its fundamental's phase moves
  frame to frame), `variants.py`, `bank.py` (every preset's step as its first table lands, against the same
  preset with Scan off), `jitter.py`, `phrase.py`, `again.py`, `follow.py`, `snap.py`, `shape.py`,
  `preload.py` (a chord just after loading the preset), `limstart.py` (the limiter does not duck a quiet note at
  start-up: 1.79 dB, its clamp's, at every moment), `mp3check.py` (the study's matching and encoding),
  `avsc.py` (set 1's A against C), and `impact.py` (what a faster follow or the snap would move on the bank,
  `impact-follow.json` and `impact-snap.json`).
