# The piano, round 3: the strings and the top (7 Dec)

The listening page and numbers behind "Round 3 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano3/measures3.py   # the top measured, each variant: measures3.json
    python3 web/docs/listening/lead-over-bed/piano3/study3.py      # the clips and the costs: audio/, results3.json
    python3 web/docs/listening/lead-over-bed/piano3/page3.py       # index.html

`piano3_render.cpp` plays round 2's voice (`../piano2/piano2.h`) with round 3's options named in the model ("fit+board+wide"),
and `piano3.h` holds the dense shared board. Round 3's options in `piano2.h` are all off by default, so round 2's renders are
unchanged to the bit (checked by rendering Fitted before and after). `room.cpp` runs a stereo file through the
instrument's own Reverb, `scope::Rack` from `core/include/scope/plane.h`, untouched: set up once, ticked a block at a
time as the instrument does. `common3.py` builds both into `core/build/piano3/`.

No recording of a piano was read, fitted to or shipped.

Found on the way:

- **A partial 70 dB down cannot be timed.** The first tine measure read C7's third and fourth partials "decaying" at
  13 dB/s in every variant: the band's floor. Only partials within 50 dB of the fundamental are read now.
- **A Hann window's sidelobes are a knock.** Over 30 ms a pure harmonic sum read -28 dB of energy off its partials;
  Blackman-Harris (sidelobes 92 dB down) reads it under -40, which is the knock measure's null.
- **A stretched partial walks out of a fixed band.** With Rigaud's B, C7's fourth partial sits 6.5 per cent sharp,
  outside a +5 per cent window, and read -108 dB; the attack measure now looks where the stretch puts it.
- **The knock's gain was set twice.** At 0.1 of the hammer's force, with the dense board, C7's attack was all knock
  (1.4 dB from it), as loud as round 2's burst; 0.03 is about 10 dB under.
