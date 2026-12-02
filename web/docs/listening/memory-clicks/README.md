# Crossed hands' bright starts (2 Dec)

The owner took the Picture's Memory push on the Plane's old Twist out
(`core/include/scope/matrix.h`, `kStageBundles`). After it,
`core/tests/pieces/clicks.py` counts ten clicks on Crossed hands over its twelve
passages with chords, the loudest 0.0043 RMS above 15 kHz against its bound of
1e-3, where the core before counted one at 0.0007. Its "shaper's past" null also
finds one click on Harmonic tone in Poly with the fix in, where it needs none.
This folder is what they are, measured, and a page for the owner's ear
(`index.html`, made by `render.py`). Nothing in the bank or the check has been
changed for them.

## What they are not

- **Not a step in a Picture route.** The Picture's pushes reach their controls
  glided a sample at a time (a 20 ms one-pole, `kLoopGlideMs`, in the
  generator's `sumRoutes`), and Glow's push on the fold moves smoothly through
  the bursts: 0.207, 0.216, 0.223 across 0.45 to 0.47 s on the new core, and
  0.197, 0.207, 0.216 with the Plane's stage running.
- **Not something the Plane's stage filtered.** A routing at depth nought on the
  twist runs the stage and its oversampler with nothing bent: on a plain saw it
  moves the spectrum 0.0 dB up to 19 kHz, -0.1 dB from 19 to 21 kHz and -2.5 dB
  above.
- **Not a discontinuity.** The samples through the loudest burst run smoothly,
  and the largest second difference within 50 ms of it is under the passage's
  own largest.

## What they are

A high note's bright start. Crossed hands' hands read their waves off the
screen (Scan at 100), and Strike makes that reading harder as a key goes down.
Glow's fold is pushed about 0.2 to 0.3, and it folds the start's top
harmonics up. The burst after the leap to G5 at 0.45 s rises from about 2 ms
after the onset to its top at about 20 ms, and is gone by about 35 ms. 92 per
cent of its power above 15 kHz lies within 30 Hz of the sounding notes'
harmonics, where those windows cover 46 to 62 per cent of the band. Its top is at
16480 Hz, G5's 21st harmonic. A click would spread over the band and be over
in a millisecond or two.

One candidate off at a time, both hands, over clicks.py's twelve passages
(`cause.py`). "Onset" is the most and the mean energy above 15 kHz in the 40 ms
after each high onset (C5 up); "sustain" is the median of the 40 ms after that:

| Core | Variant | Clicks | Loudest | Onset max | Onset mean | Sustain |
|---|---|---|---|---|---|---|
| before | as shipped | 1 | 0.0007 | 0.0070 | 0.0004 | 0.0002 |
| before | Strike off | 1 | 0.0006 | 0.0014 | 0.0003 | 0.0001 |
| before | Glow by level, not change | 0 | 0 | 0.0019 | 0.0002 | 0.0001 |
| before | Glow's rise slow (2 s) | 1 | 0.0007 | 0.0070 | 0.0004 | 0.0002 |
| before | amp attack 60 ms | 0 | 0 | 0.0027 | 0.0003 | 0.0002 |
| before | Scan off | 0 | 0 | 0.0005 | 0.0000 | 0.0000 |
| after | as shipped | 10 | 0.0043 | 0.0043 | 0.0005 | 0.0002 |
| after | Strike off | 1 | 0.0007 | 0.0023 | 0.0003 | 0.0001 |
| after | Glow by level, not change | 0 | 0 | 0.0024 | 0.0003 | 0.0001 |
| after | Glow's rise slow (2 s) | 10 | 0.0043 | 0.0043 | 0.0005 | 0.0002 |
| after | amp attack 60 ms | 0 | 0 | 0.0008 | 0.0002 | 0.0002 |
| after | Scan off | 0 | 0 | 0.0004 | 0.0000 | 0.0000 |

With Glow's push on the fold taken out of a copy of either core, no variant
counts a click, and the onsets fall to 0.0010 at most (0.0000 with Scan off).
So the parts are:

- **Scan** makes everything up there. Without it there is no energy above
  15 kHz at all, fold or no fold.
- **Strike and the 8 ms attack** make the start brighter than the sustain.
- **Glow's fold** raises it past the measure's floor. Glow responding to
  Change, which flares at a new gesture, puts more fold on the start than
  responding to Level does.

How quickly Glow rises (its Rise) changes nothing. Each part is doing what it was made to do: the
Strike is meant to make the strike move the sound, the fold to fold it.

**The core before makes the same starts**, some louder: 0.0070 after the leap
at 0.62 s, where the new core's loudest is 0.0043. The check counts a
millisecond only when it stands eight times over the median of the 80 ms
around it, and the Picture's loop is chaotic: the twist steered it, so
removing it (or only the stage's 31 samples of latency, a twist routed at
nought) changes which starts stand out. On the page, with the instrument
running 2 s before the first note, the same passages count none on either
core.

## The shaper's-past null's one click

Harmonic tone in Poly, 180 bpm, legato 1.3, a line: one click at 0.969 s on the
right channel, 0.0005, 19 ms after the note at 0.95 s. Strike, Glow's response
and Scan do not move it; a 60 ms attack or Glow's fold taken out does. It is a
single millisecond in an otherwise empty band, spread over it (49 per cent
on harmonics, where they cover 49 per cent), with a second difference nine
times the median at sample 46527. The samples there run -0.5952, -0.6194,
-0.5985: no jump. It is the folded wave's sharp peak, at the moment the note's
rising level carries it over one of the fold's turning points. The core before
has it too, split over two milliseconds (0.0004 and 0.0003), so it was not
counted. It is the fold's own shape, not a fault in the voice.

## The files

- `render.py`: the page and its audio. It builds the core before from git
  (testing 8ad59f5) and this checkout's, renders Crossed hands on each, and
  counts clicks() on the very renders heard.
- `cause.py`: the table above.
- `results.json`: every count, by onset.
