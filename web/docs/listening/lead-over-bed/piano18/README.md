# The piano, round 18: finding the squeak (9 Dec)

A diagnosis round. Round 17 stilled a pitch glide at the damper's landing; the owner heard no difference. The glide was real, but it was
not the sound: the check agreed with the ear on where (high keys, at the release, moved by the pedal), not on what. **A check that the
owner's problem passes is not proof that the owner's problem is gone.** So this round looks before it fixes, by ear (one part taken out at
a time, the owner choosing) and by a measure written without a guess at the cause.

    python3 web/docs/listening/lead-over-bed/piano18/study18.py     # the measure, the ablations, the candidate fix, the brightness: results18.json
    python3 web/docs/listening/lead-over-bed/piano18/c5_18.py       # C5: when, its onset, its ablations in the figures
    python3 web/docs/listening/lead-over-bed/piano18/page18.py      # index.html

`piano18_render.cpp` is round 17's renderer with round 18's diagnoses, each off by default ("r18" plays round 17's best to the bit):
`nodamper18`, `nobounce18` (piano15.h's `Damper::noBounce`, off), `qsm18=s` (the damper's contact smoothed), `bankfull18` (piano18.h's
`Bank18`, the bank at the full rate), `rmdec=1` (the room's tail at the full rate), and, for one key alone with `only18=K`, those and
`trimnb16`, `noknock16`, `hamnb18` (its hammer as its neighbours'), `tonenb18` (its treble voicing at their line), `atkhb18=dB` (its
attack's high band). `release18.py` measures what a release adds between the sounding partials.

Found:

- **Every release since round 15 adds treble between the partials** - the four chords at the audience, no pedal: 3.2 to 6.4 kHz, 10 to 45 dB
  over the held chords, peaks near 2.5, 3.75, 4.0 and 4.4 kHz, the loudest 35 to 40 dB under the chord's peak. Round 14's adds nothing
  measurable. It goes with no damper, with the damper's gain held, with its contact smoothed over 3 ms, and (most of it) with no bounce; the
  bank, the duplex, the knock, the voice limit and the rates leave it, and the room and the audience's tilt only scale it. The candidate
  fix (smoothed and no bounce) is round 18's best, offered blind; whether it is the owner's sound is the owner's to say.
- **Pedalled, this measure sees nothing either way**: each landing comes with the next chord's strike, whose onset fills the window.
- **C5's onset is louder and darker than its neighbours'** in its first 10 ms at every velocity (2 dB at the player, 5 to 7 at the
  audience), level with them by 60 ms - its +6 dB trim lifting a start the board's dip at the player has not yet shaped. Round 16's four C5s,
  each matched alone, could not show the trim; here C5 is changed in the figure and the clip matched whole.
- **The felt alone zigzags at pp** below the default (darker at x0.16 and x0.4 than around them): the dark end adds round 16's shelf.
- The candidate fix changes part-pedalling at G2 (pedal 0.35: the first fall 43 dB/s against 15) and costs 4.6 per cent of a core over 16
  held voices, most of it an exponential the study code computes every sample.
