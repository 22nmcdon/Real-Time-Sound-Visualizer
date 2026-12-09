# The piano, round 17: the squeak stilled, the felt as the brightness (9 Dec)

The listening page and numbers behind "Round 17 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page; `research.md`
is the round's brief (with `glide.py` and `hammer.py`, its derivations).

    python3 web/docs/listening/lead-over-bed/piano17/study17.py     # clips and measures: results17.json (about an hour)
    python3 web/docs/listening/lead-over-bed/piano17/page17.py      # index.html

`piano17_render.cpp` is round 16's renderer with round 17's options: `fir17` (the damper as a symmetric five-tap FIR, piano17.h, with
its hook in piano2.h's `Unit`, off by default so every earlier round plays to the bit), the diagnoses `lpfix17` and `gfix17` (the
damper moving the gain only, or the low pass only) and `feltk=` (every hammer's stiffness scaled: the brightness control). "r17" plays
round 16's best to the bit. `squeak17.py` tracks each partial's pitch through a release; `legato17.py` reads each released note at its
own partials under the sounding one. No recording, excerpt or curve from one is in this folder or the model.

**After the owner listened (9 Dec): the squeak is still there, "exactly the same".** The glide this round measured and removed was real, but it is
not the sound the owner hears. The check agreed with the ear on where (high keys, at the release, moved by the pedal) and not on what. A check that the owner's problem passes
is not proof that the owner's problem is gone. Round 18 looks for the sound by taking parts out one at a time, by ear and by measure, before fixing anything.

Found on the way:

- **The squeak was the damper's loop filter moving the pitch**, as the brief predicted: through the damped decay the fundamental fell
  30 cents at G5, 38 at C6 (the brief's 35) and 52 at E6, and held within a few cents with the low pass frozen. Freezing the gain
  instead changed nothing.
- **A tracker's maximum reads a unison's beat nulls as glides** (hundreds of cents): the measure is the power-weighted mean frequency,
  and even then a beating pair with no glide reads 28 cents frame by frame - so the check averages 30 to 150 ms after the release.
- **The tracker loses E6's second partial and most third partials** as they die, in the frozen null as much as the model: the check
  holds partials 1 and 2 to C6 and the fundamental to E6, and says so.
- **A five-tap FIR fitted only below 12 kHz rose to 1.5 to 3.3 above it**, which would make the loop gain over one: it is fitted over the
  whole band, and its darkening high up is gentler than the one-pole's.
- **The model damps to E6**, inside the brief's last-damped D#6 to G6: no key above a real grand's dampers is damped, and that was not the squeak.
- **The legato line's overlap was right all along** by its own number (a released note under the pedal within 2 dB of its key held);
  the first version of the pedal-change measure counted the bar's last note, which the line lets go 50 ms after the change.
