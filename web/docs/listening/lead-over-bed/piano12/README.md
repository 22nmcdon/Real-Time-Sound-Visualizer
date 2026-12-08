# The piano, round 12: the treble at the bench, the lid, the knock by key (8 Dec)

The listening page and numbers behind "Round 12 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page;
`research-player.md` is the owner's research it starts from (with round 11's `research-lid.md` and `research-knock.md`).

    python3 web/docs/listening/lead-over-bed/piano12/diag12.py      # why the player was dark: diag12.json
    python3 web/docs/listening/lead-over-bed/piano12/lidfit12.py    # the closed lid's cavity fitted to BiVib's ratio: tables/lid12_*
    python3 web/docs/listening/lead-over-bed/piano12/study12.py     # voicings, clips, measures: results12.json
    python3 web/docs/listening/lead-over-bed/piano12/page12.py      # index.html (its words in words12.py)

`piano12_render.cpp` is round 11's renderer with round 12's options (`hb=`, `hbd=`, `occ`, `lid12=`, `kk=`, the `lidir` verb),
`piano12.h` holding the high band, the occlusion, the rebuilt lid and the knock by key; with none of them it plays round 11's
models to the bit (checked). Recordings were read only to measure (round 11's `lidrec11.py`): no recording, excerpt, impulse
response or curve from one is in this folder or the model; nine numbers were fitted to BiVib's closed-minus-open ratio.

Found on the way:

- **The board's power was right and its directivity wrong.** Its radiation efficiency is about one over 1.3 kHz; its smooth
  modes beam in narrow lobes, and round 11's per-band normalising over six microphones deepened the player's nulls.
- **A brick-wall band filter doubles a decay time.** The cavity's T60 measure read a 0.2 s decay as 0.38 s until its band
  was made Gaussian; its null caught it (round 8 met the same ringing).
- **A ratio of low band to everything is not monotonic in a broadband knock's level**: the knock by key adds energy over
  150 Hz too. Its level is matched on the knock alone's low band instead.
- **A knock calibrated alone is calibrated without its path into the board.** The knock by key was first matched on the
  knock alone and came out 20 dB over in the whole sound; it is matched on its contribution (the sound with it less the
  sound without it, exact because the knock never reaches the strings, `kkcal12.py`).
- **A knock's spectrum is a test, not a given.** With the tick in the treble only and the keybed's lowest modes at full,
  the knock alone fell 31 dB an octave over 800 Hz and stood 20 dB higher at 100 Hz than at 500: a thud. Keane's residual
  set the tick and the low modes.
- **A twelve-sine weight per voice per sample costs 15 per cent of a core**: the keybed's weights are made once a note.
