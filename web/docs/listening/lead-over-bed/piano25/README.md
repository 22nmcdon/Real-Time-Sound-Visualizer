# The piano, round 25: the thump rebuilt, and why the bite comes late (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano25/study25.py    # results25.json and audio/: the clips, the diagnosis readings, the nulls
    python3 web/docs/listening/lead-over-bed/piano25/bite25.py     # bite25.json: the bite, stage by stage
    python3 web/docs/listening/lead-over-bed/piano25/page25.py     # index.html, its words from words25.json

The base ("r25") is round 24's to the bit. New switches, all off by default:

- `thump25=G`: the thump as the structure's response. The hammer's contact force drives four resonators, whatever the key: 100 Hz (Q 43, the
  board's own loss here), 95 and 330 Hz (Q 15 and 12, the keybed bank's) and 250 Hz (Q 10, assumed). The voice's part under 0.7 f0 is dropped.
- `halo25=dB`: the undamped strings' sympathetic ring.
- `bite25=G`: the board's high band from the strings' drive instead of its modes (a diagnosis).

The ear and the measure agree on where and what: the knock is worst at A#4 to C5 in the scan, where round 24's diagnosis found ours furthest over the Steinway, 28 dB at B4.

Found:

- **The new thump.**
  - G4 to E5's low band goes from 8 to 16 dB under the partials at the player (the Steinway: 22); B4 goes from +3 to -13.
  - It still does not rise across the register as the Steinway's does: about 1 dB an octave against 7.
  - What is left in the band is mostly the keybed knock. With it 11 dB lower as well, G4 to E5 reads 20 dB under, and the worst excess is 14 dB (F#5).
  - Nulls: the bank at nought is the old thump at -400 dB to the bit; doubled, its part moves 6.02 dB; its peak is 102 Hz at C4 and at C6.
- **The bite is not a bug, and round 24 named the wrong part.**
  - The voice's bite is prompt (1 ms at every key).
  - The late energy over 2 kHz comes from two things together: the undamped strings' sympathetic ring, growing at its own pace, and the room's reflections at our points' distance. Both out, the bite is prompt: 1 ms, centred at 22 ms against the Steinway's 24.
  - The board's modes are not the cause.
  - The Iowa microphones, 8 inches over the strings, cannot judge our room.
- **An older confound.** The renderer finds switches by substring, so round 16's `nolow16` also set round 11's `+nolow`, which silences the board's modes under 150 Hz. Rounds 16 to 24's thump part held that share too: up to 1.6 dB at C5 at the player, under 1 dB elsewhere. No conclusion changes.

No Iowa recording was fetched this round; the diagnosis reads round 24's stored summary readings, and nothing is set from them. No check or bound changed.
