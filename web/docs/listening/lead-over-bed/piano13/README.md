# The piano, round 13: brightness with touch, an even board, the audience and the room (8 Dec)

The listening page and numbers behind "Round 13 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page;
`research-room.md` is the owner's research for the room (with round 12's `research-brightness.md` and `research-player.md`).

    python3 web/docs/listening/lead-over-bed/piano13/hysfit13.py    # Stulov's hysteretic felt, K solved key by key (tried, not taken)
    python3 web/docs/listening/lead-over-bed/piano13/room13.py      # the three rooms' geometry: tables/room_*
    python3 web/docs/listening/lead-over-bed/piano13/roomfit13.py   # each tail's level fitted to the research's early energy: roomfit13.json
    python3 web/docs/listening/lead-over-bed/piano13/study13.py     # voicings, clips, measures: results13.json
    python3 web/docs/listening/lead-over-bed/piano13/page13.py      # index.html (its words in words13.py)

`piano13_render.cpp` is round 12's renderer with round 13's options (`offs=`, `nooff`, `smooth`/`smband`, `aud6`, `img8`,
`hbw=`, `room=`, the `probe2` and `roomir` verbs, the denormal guard on unless `nodn`); `piano13.h` holds the evened drive
(`SmoothDrive`) and the near-field room (`Room13`). With none of them it plays round 12's models (the guard aside). No
recording, excerpt, impulse response or curve from one is in this folder or the model: BiVib (CC BY-NC-SA) was read only to
measure its brightness growth from 40 ms after onset.

Found on the way:

- **The touch-blind loss was the unison's offsets.** The three strings sat 0, +30 and -20 micrometres from the felt, so the
  hammer met them in turn by a time that shrank with speed, and the bridge's sum fell up to 5.6 dB short of the force's growth
  at the 11th partial. Mated (a sixth of the offsets) it follows within 1.4 dB. It was not the brightness gap: the share above
  2 kHz is set near 2 to 3 kHz, where the offsets cost little.
- **The model's brightness saturates.** Over 0.42 to 7 m/s C4's share grows only 17 dB, and stops growing over about 3.5 m/s;
  BiVib grows 18 dB between v45 and v100 alone. Stulov's hysteresis moves the contact ratio (1.27 to about 1.4, towards 1.5)
  but adds no growth, and with K lowered to hold contact times darkens the middle 6 dB.
- **The evened drive widens the treble.** It halves the board's median neighbour step (6.3 to 3.0 dB) but leaves a 95th
  percentile of 16, and lifts the top passage's mono loss; narrowing the high band's side to 0.6 brings it back to 2.1 dB,
  not the 1.7 asked (about 0.45 would).
- **The room as written costs 3.8 per cent of a core**, against the research's under 1: the velvet tail's sparse sums and five
  filtered feeds are plain loops. Its tail coherence is right in the living room and studio, too high over 1 kHz in the
  recital hall (0.3); its audience response folds to mono by up to 4 dB; its ceiling, fed by the lid's upward send, is too
  strong against the shadowed direct sound; and a room that ends at 80 ms leaves the lid's early decay where it was (2.98 s
  in all four states, against BiVib's 4.8, 2.9 and 3.7), which is the late hall's, the rack Reverb's.
- **The disk filled with render caches** and the study read empty renders as a ZeroDivision; the cache stores float32 now and
  refuses an empty render.
