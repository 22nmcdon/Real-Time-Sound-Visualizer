# The piano, round 14: touch diagnosed, the worst neighbours, one studio (8 Dec)

The listening page and numbers behind "Round 14 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page; the owner's
research behind it is round 12's `research-brightness.md` and round 13's `research-room.md`.

    python3 web/docs/listening/lead-over-bed/piano14/diag14.py      # why brightness stopped growing with touch: diag14.json
    python3 web/docs/listening/lead-over-bed/piano14/lighter14.py 0.89 0.71 0.52 lt14   # the lighter hammer, felt solved: tables/hr_lt14.txt
    python3 web/docs/listening/lead-over-bed/piano14/tone14.py      # each key's treble voiced at the player: tables/tone_t14.txt
    python3 web/docs/listening/lead-over-bed/piano14/room14.py      # the studio, the floor from the upper face: tables/room_studio14.txt
    python3 web/docs/listening/lead-over-bed/piano14/study14.py     # voicings, clips, measures: results14.json
    python3 web/docs/listening/lead-over-bed/piano14/extras14.py    # the reviews' additions A2, A3, B, D and E, measure only: extras14.json
    python3 web/docs/listening/lead-over-bed/piano14/bivib14.py DIR # BiVib's files under DIR measured: bivib14.json (numbers only)
    python3 web/docs/listening/lead-over-bed/piano14/recs14.py PLATH_DIR   # A1, C and D against the recordings: recs14.json
    python3 web/docs/listening/lead-over-bed/piano14/page14.py      # index.html (its words in words14.py)

BiVib was read a solid block of its archive at a time (Zenodo 2573232, by HTTP range, the owner's allowed host), every open-lid file of
every key at its ten velocities measured and deleted before the next block: 880 files, nothing of them kept but `bivib14.json`'s numbers.

`piano14_render.cpp` is round 13's renderer with round 14's options: `spd=` (every note at one hammer speed, for the diagnosis),
`colo` (the board heard near the bridge over 1.5 kHz), `tune14` (the keyboard and the undamped strings stretched as a tuner tunes,
with the halo's denormals flushed), `tone=` (each key's treble voiced), `rm14` (the studio rebuilt; `ceil=`, `flx=`, `itds=`,
`tailx=`, `tlp=` and the measuring switches `rmcls=`, `rmnotail`, `rmnotaps`) and `nohalo` (a diagnosis). `piano14.h` holds
`NearBridge`, the halo's tuning and flush, and `Room14`. With none of them it plays round 13's best to the bit (checked on C4).
No recording, excerpt or curve from one is in this folder or the model: BiVib (CC BY-NC-SA) is only round 13's six numbers.

Found on the way:

- **The map was never short.** The base plays `vrange` (0.25 x 28^(v/127) m/s, since round 9), not `piano2.h`'s fit: 45 to
  100 is 4.2 times the speed. The loss was the hammer's own force, whose contact the strings end at a hard blow.
- **This round's first diagnosis read the hammer's pulse through a Hann window,** which is nought where the pulse is (at the
  start), and found the strings losing half the growth. Windowed flat from the start (the window now held to a null: it must read
  a 2 ms half-sine as no window does), the strings pass the growth within about 2 dB.
- **The neighbours' steps were not the board's drive** (round 13 evened that): they were the random-sign sum heard from it, the
  halo's tuning, and loudness voicing against the low modes - three causes, each under the last.
- **A muted halo string's fade weight goes denormal** about 3 s after it is muted; with the keyboard stretched, more strings are
  muted, and the halo cost 2 to 5 per cent of a core more until it was flushed. Round 5's halo has the same latent cost.
- **A first-order shelf at 1.5 kHz moves the share over 2 kHz by a third of its gain**; the voicing is two of them at 1.2 kHz.
- **A shelf made by adding a high pass to the signal attenuates badly near its corner** (its phase): the room's sends are true
  shelves.
- **The map, matched on loudness to BiVib's ten velocities, is the base's own** (45 at 0.77 to 0.89 m/s, 100 at 3.0 to 3.5): the
  Disklavier's unknown curve was never the gap.
- **BiVib's own neighbouring steps have a 95th percentile of 10 dB** and a single note there loses 1.6 dB in mono at the median:
  the literature's 6 to 8 and 1.7 are stricter than the recordings. The best sits inside BiVib's spread for both.
- **Two click candidates at the best** on a fortissimo C7-C8 chord, under the core's floor, which its bright-start test cannot
  judge for the top octave: it reads the notes' power at equal-tempered harmonics, and these partials stand 600 Hz and more away.
- **The room's third-rate tail fails section F's colour** (cut over 5.5 kHz), and the proper shelves took its cost from 0.9 to 1.2
  per cent: over the research's 1.
- **This round's own room check first compared against a "lid alone" response that still had round 13's room in it** (the
  base's `room=` is kept unless the extras name one); it read the lid as folding to -3 dB at the audience. The lid alone folds to
  nothing; the fold was all the room's.
