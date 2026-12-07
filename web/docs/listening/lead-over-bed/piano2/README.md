# The piano, round 2: hammered (7 Dec)

The listening page and numbers behind "Round 2 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano2/fit_hammer.py  # the fitted hammer's felt, key by key, to the contact times: fit_table.h
    python3 web/docs/listening/lead-over-bed/piano2/measures2.py   # each piano held to the piano's laws: measures2.json
    python3 web/docs/listening/lead-over-bed/piano2/study2.py      # the clips, the hammers' force and the costs: audio/, results2.json
    python3 web/docs/listening/lead-over-bed/piano2/page2.py       # index.html

`piano2.h` is round 2's piano and nothing else - study-only, included by nothing under `core/`. It includes round 1's
`../piano.h` and reuses its laws (stretch, decay, strike point, the loss and dispersion fits) unchanged, so that what
differs from round 1's C is only what round 2 changed: the hammer, the strings a note, and in *Full* the rest of the
piano. `research.md` is the owner's research as received; the fitted hammer and *Full*'s knock timing and phantom
range come from it. `piano2_render.cpp` renders a note list (and the sustain pedal), probes one strike's hammer, or times a render.
`common2.py` is round 1's `common.py` (the core's render, the bed, the phrase, loudness, the mp3 writer) plus the
round-2 renderer, built into `core/build/piano2/`.

No sampled piano is in this directory or was used to fit anything. Every value is a law or a number from the literature
(REFERENCES.md, "A modelled piano"). Chaigne and Askenfelt's paper could not be fetched in this session (the network
refused its host), so their hammer values are as the literature quotes them.

Found on the way, kept for whoever builds it:

- **Write a stretch of string after the bridge has read it.** The first renders wrote the hammer's outgoing wave into
  the line before the bridge read the same line in the same sample, which made every loop one sample short: 9.5 cents
  sharp at middle C and 37 at C6. Each stretch is now exactly its length.
- **A loop's DC gain.** The loss filter passes more below the fundamental than at it, so the gain that sets the
  fundamental's decay can exceed one at DC; it is held under one (`0.99995`).
- **Denormals again** (round 1 found them in the modal bank): a sympathetic string barely excited, and the board after
  the last note, ran thirty to a hundred times slower. A floor of 1e-18 into each keeps them out; the core would need
  the same in any loop that is left to ring.
- **A 10 ms envelope cannot read the bass.** At A0 a period is 36 ms, and round 1's 10 ms RMS swung by 20 dB within a
  period; the decays here are read on 50 ms.
- **A three-string note beats.** On the fundamental's band alone the late decay read anywhere from 0.1 to 8 dB/s as the
  unison's beat (a cent apart is a beat every seven seconds at middle C) passed through the window; the two-stage
  measure reads the whole note.
- **A fitted table must be a build dependency.** The first run after `fit_hammer.py` wrote `fit_table.h` played the old
  table: `common2.py` rebuilt only on `piano2.h`. It now lists the table too.
