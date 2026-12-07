# The piano, round 7: the bass (7 Dec)

The listening page and numbers behind "Round 7 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano7/bass7.py [model]   # the bass diagnostic, printed (r7 the base)
    python3 web/docs/listening/lead-over-bed/piano7/study7.py         # the clips, the measures, the costs: audio/, results7.json
    python3 web/docs/listening/lead-over-bed/piano7/page7.py          # index.html

`piano7_render.cpp` plays round 6's base with p, the same strings struck again and the knock's taper as "base", and
round 7's changes named in the model ("base+i+d"; the scripts write it "r7+..."). `piano7.h` holds the board regions,
the duplex lengths and the reflections. Round 2's `piano2.h` gained `bassB` (i), `bassBensa` (d), `phantomOnly` and
`noiseScale`, each inert unless asked for; round 7's base with no taper is round 6's base with p and re-strike to the bit.
No piano recording was read, fitted to or shipped.

Found on the way:

- **A reflection is a comb.** At -5 dB the lid's 1.6 ms notched the mid at 312 Hz and up until the side stood 1.8 dB under
  it in a band; the side's share of the measure rises wherever the mid is notched, whatever the side does.
- **Six allpasses cannot make a bass string stiff.** Fitted over twenty partials, B at E1 to C3 reaches the published
  values; at A0 and C1 it stays at a third of them.
- **The bass's partials die by the bridge, not the loss filter.** Bensa's upper-partial losses (change d) moved a C2 tenth
  partial's fall from 3.4 to 2.4 times Bensa's; the rest is the prompt stage's share.
