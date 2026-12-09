# The piano, round 19: C5, the key or the figure; the damper made cheap (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano19/c5_19.py       # C5 moved through the figures and contexts; each key's onset
    python3 web/docs/listening/lead-over-bed/piano19/study19.py     # the damper's checks, part-pedalling, C5's attack and body, costs: results19.json
    python3 web/docs/listening/lead-over-bed/piano19/page19.py      # index.html

The base ("r19") is round 18's best to the bit (the damper's contact smoothed over 3 ms, no bounce), its smoothing's coefficient computed
once rather than every sample. New in `piano19_render.cpp`: `rubd19=` (the rub's depth, tried and not kept) and `fund19=K,K` (a key's
loudness trim moved off its attack onto a peaking filter at its fundamental, piano19.h: the C5 ear test). `partped19.py` measures
part-pedalling's three stages.

Found:

- **The damper's cost was the study code's**: an exponential a sample. Computed once, 16 held voices cost 39.9 per cent of a core
  (round 17's 40.0, round 18's 44.3). Round 18's squeak checks still pass; with the bounce kept one release in four still adds a little treble.
- **Part-pedalling**: the smoothing carries G2's damping from 0.36 mm of damper height (round 17) to about 0.84 mm, bracketing Lehtonen et
  al.'s middle of 0.5 mm; G3 ends near 0.4 mm in both. A uniform rub depth scaled the damping without narrowing the range, so it was not kept.
- **C5's onset follows the key, and C#5 has it too**: moved up a semitone, C#5 in C5's place stands out more; up a tone, D5 does not; C5
  stands out wherever it falls in a scale. They are the two keys whose treble voicing hit the fit's -15 dB floor, so their +5 to +7 dB
  trims lift their attack with their body. At the audience C5's attack stands 7 to 8 dB over its neighbours' while its body stands 8 under,
  the gap a trim at its neighbours' leaves (why round 18's test changed nothing heard). Moving the trim onto the fundamental evens the
  attack at the player but leaves the audience's body 9 dB under: the audience's dip near 523 Hz is out of the voicing's reach. An ear test, not a fix.
