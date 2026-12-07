# The piano, round 6: the small things (7 Dec)

The listening page and numbers behind "Round 6 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano6/study6.py      # the clips, the diagnostics, the measures, the costs: audio/, results6.json
    python3 web/docs/listening/lead-over-bed/piano6/page6.py       # index.html

`piano6_render.cpp` plays round 5's best as "base" (to the bit, checked) with round 6's changes named in the model
("base+k1+p"; the scripts write it "r6+..."), and the diagnostic solos ("base+solo=dry", "solo=board", "solo=halo").
Round 2's `piano2.h` gained one option, `bensaHeard` (p), off by default. The measures are round 4's and 5's, imported
with their nulls; the clicks are `core/tests/pieces/clicks.py`'s. No piano recording was read, fitted to or shipped.

Found on the way:

- **A sparse clip peaks.** The top alone and the strikes alone at -23 LUFS, and a held C6 at -29, peaked over full scale;
  each diagnostic set is matched at its target or lower, as a set, so that nothing in it peaks over -1 dBFS.
- **A shared loss flattens ratios.** The bridge's prompt stage adds one loss a pass to every partial; that, not the loss
  filter's shape, held the top's heard partial ratios near one.
- **The timer reads the machine.** The same voice timed 0.41 per cent of a core in round 5 and 0.97 here.

Section C, after the owner's third research (`research.md`, kept as received):

    python3 web/docs/listening/lead-over-bed/piano6/study6b.py     # the pedal, the velocity map, re-striking, tuning: audio/, results6b.json

`piano6.h` holds the pedal's string register (`PedalBank`) and the concert stretch from the model's own B
(`stretchCents`). `piano6_render` takes `pedal time 0|1` lines and the changes `s`, `v`, `re` and `st`; round 2's
`piano2.h` gained `speedOverride`, `tuneCents` and `restrike()`, each inert unless asked for.

Found on the way:

- **Normalise a long resonator's input.** A bass partial ringing 27 s has a gain near 1e5 at its own frequency; the
  first pedal bank read the same T60 at couplings 40 times apart, its own decay having buried the note.
- **A null caught the residual.** Unwindowed, with bands at 0.4 per cent about unstretched partials, a pure tone read
  -12 dB of residual; windowed, with bands following the model's stretch, it reads -70.
- **Measure a re-strike by its partials.** The level's wander after the second strike read the same both ways (the
  unison's own beating dominates it); the second strike's spectrum against a strike from rest tells them apart.
- **No power in a closed damper's loop.** Computed for every closed string every sample it cost 14 per cent of a core.
