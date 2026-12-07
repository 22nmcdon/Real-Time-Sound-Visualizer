# The piano, round 8: the regions balanced, the taper heard (7 Dec)

The listening page and numbers behind "Round 8 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano8/bass8.py [model]   # the bass table, printed (r8 the base)
    python3 web/docs/listening/lead-over-bed/piano8/study8.py         # the clips, the taper's pairs, the measures, the costs: audio/, results8.json
    python3 web/docs/listening/lead-over-bed/piano8/page8.py          # index.html
    python3 web/docs/listening/lead-over-bed/piano8/seeds8.py         # round 7's regions under other phase draws: seeds8.json
    python3 web/docs/listening/lead-over-bed/piano8/behind8.py        # what regions add behind the top notes: audio/behind-*, behind8.json
    python3 web/docs/listening/lead-over-bed/piano8/zones.py          # which keys drive which of the board's six points

`piano8_render.cpp` is round 7's renderer with one more change, `balanced` (`piano8.h`); the scripts write round 7's best
as "r8" (`common8.py`'s `BASE8`), which renders to the bit as round 7's best. No piano recording was read, fitted to or shipped.

Found on the way:

- **A partial in the strike's notch has no fall.** Round 7 read G2's tenth partial at 0.1 times Bensa's fall, which looked
  like change d overshooting; the partial starts 85 to 100 dB under the second, and its band held the floor. The upper
  partials' fall is now read only from those that stand (within 50 dB of the strongest), the median of partials 8 to 12.
- **A brick-wall band rings in time.** Zeroing a band of the whole note's spectrum left its envelope a floor about 40 dB
  under its start, so a partial falling faster than about 20 dB a second read slow - a twelfth partial at under 0.6 of
  its fall, on a test tone. `bass8.py` takes the band by a Gaussian.
- **The bass's upper partials beat.** At G2 and C3 they dip to a null near a second and return, so a line through 0.5
  to 2.5 s reads anything; the fall is read over the first stage, 0.1 to 0.8 s.
- **Signs alone do not balance a board.** Every mode at the base's strength, only its sign changed per point, still
  swung a bass key's fundamental against its partials by up to 17 dB: where few modes overlap, their signs decide
  whether they add or cancel between peaks. Balanced keeps the base's drive under 300 Hz.
