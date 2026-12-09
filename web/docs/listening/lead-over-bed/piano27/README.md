# The piano, round 27: what is different in C5's and C#5's string (9 Dec)

The owner, playing round 26's study piano: "I found the issue, its the string. The string on exactly C5 and Db5 have a much much louder
knock than anything else does. I have selected the string solo and that is what it is."

    (in piano27/) g++ -std=c++20 -O2 -I .. -I ../piano25 -I ../piano19 ... -I ../piano2 dump27.cpp -o dump27      # every per-key input of the string voice (the -I list: build.py's, piano26)
    ./dump27 KEY 70 ../piano25/tables/hr_lt15.txt
    python3 web/docs/listening/lead-over-bed/piano27/measure27.py               # measure27.json: the string solo's onset, thud and body, A4 to E5
    python3 web/docs/listening/lead-over-bed/piano27/fig27.py                   # onset27.svg

## 1. Every per-key input of the string voice, B4 to D5

From the voice as the render sets it up (`dump27.cpp`, round 25's `setup()` line for line), and from the render's own tables, at mf:

| | A#4 | B4 | **C5** | **C#5** | D5 | D#5 | What it does |
|---|---|---|---|---|---|---|---|
| Strings, and their detuning | 3 | 3 | 3 | 3 | 3 | 3 | the same law at every key |
| Inharmonicity B | 7.8e-4 | 8.5e-4 | 9.4e-4 | 1.03e-3 | 1.13e-3 | 1.24e-3 | smooth (Rigaud's law) |
| Dispersion fit: allpass coefficient (six first-order sections) | -0.46 | -0.46 | -0.44 | -0.44 | -0.44 | -0.42 | its 0.02 grid |
| Dispersion fit: error over partials 2-6 (cents²) | 2.9 | 0.8 | 8.4 | 1.1 | 9.6 | 2.2 | converged everywhere; high and low alternate up the keyboard, D5 the worst of the four |
| Loop low pass | 0.132 | 0.127 | 0.121 | 0.106 | 0.095 | 0.085 | Bensa's top law begins above C5: the step is at C#5 and goes on to D5 |
| Hammer felt K (N/m^p) | 4.24e9 | 4.69e9 | 5.20e9 | 6.59e9 | 8.36e9 | 1.06e10 | grows faster from C#5 (round 15's top hammer); goes on to D5 |
| Hammer mass (g), felt exponent | 4.17, 2.69 | 4.03, 2.70 | 3.90, 2.71 | 3.81, 2.72 | 3.73, 2.73 | 3.66, 2.74 | smooth |
| Strike point (of the length) | 0.1204 | 0.1202 | 0.1200 | 0.1171 | 0.1143 | 0.1116 | starts falling at C#5; goes on to D5 |
| Loop lengths (A / Bf / Bb samples) | 9/32/34 | 9/29/32 | 8/28/30 | 7/26/28 | 7/24/26 | 6/22/25 | smooth |
| Bensa share, impedance, the smooth trim table | | | | | | | smooth |
| **Loudness trim at mf (`vt_n5`, dB)** | -1.2 | **-13.5** | **+7.3** | **+5.2** | **-8.0** | -4.6 | **jumps: C5 and C#5 stand about 15 dB over B4 and D5** |
| **Treble voicing (`tone_t16`, dB)** | +4.6 | **+17.3** | **-15.0** | **-15.0** | **+3.2** | +6.8 | **jumps: C5 and C#5 on the fit's -15 dB floor** |
| Duplex, thump trim | | | | | | | the same law at every key; the thump is not in the string solo |

Only two inputs single out exactly C5 and C#5 against both B4 and D5: **the loudness trims and the treble voicing.** The
dispersion fit was checked first, as asked. It converged at every key and is not peaky there. The loop filter, the hammer's stiffness
and the strike point change from C#5 up, so they take in D5 too.

## 2. What it is: the blow's low thud, lifted 15 dB by the trims

The string solo at the player, each key alone at mf (`measure27.py`). The column "thud" is the first 40 ms under 0.7 f0. That is the
blow's own low end, which the string keeps through its split at 0.7 f0 (24 dB an octave). C5 and C#5 are read against B4's and D5's
mean:

| | C5 | C#5 |
|---|---|---|
| The thud, as built: player / audience | **+18.0 / +18.2 dB** | **+13.3 / +12.8 dB** |
| The onset's whole energy (40 ms), player | +2.3 | +2.5 |
| The body (0.2 to 0.4 s), player | -1.2 | -4.8 |

So the body is level and the onset only a little louder. **The thud is 13 to 18 dB louder.**

Why: the trims lift C5's and C#5's whole voice by about 15 dB over their neighbours. The loudness fit put that there to make up a dip
at their fundamentals at the player (round 19's finding). The thud is not in that dip, so it is lifted with everything. The treble
voicing's -15 dB floor cuts only over 1.2 kHz and leaves the thud alone. In `onset27.svg`, C5's and C#5's first 15 ms burst over the
note that follows, where B4's and D5's build steadily.

Each suspect taken from the neighbours (on the line from B4 to D5), the thud over B4/D5:

| | Player C5 / C#5 | Audience C5 / C#5 |
|---|---|---|
| As built | +18.0 / +13.3 | +18.2 / +12.8 |
| Trims from the neighbours | -0.3 / -1.5 | -0.1 / -2.0 |
| Voicing from the neighbours | +19.3 / +14.1 | +19.9 / +13.8 |
| Hammer from the neighbours | +18.1 / +13.3 | +18.4 / +12.8 |
| **Trim on the fundamental (the proposed fix)** | **+0.6 / -0.8** | **+1.3 / -1.2** |

The trims are the cause. Taking the voicing or the hammer from the neighbours moves nothing that matters. But the neighbours' trims
leave the notes about 19 dB quieter in body at the player, since their fundamentals fall in the dip. The proposed fix keeps the body
where it was (-1.6 / -5.1 dB, as built -1.2 / -4.8) and removes the thud's excess.

**The nulls.**
- B4 made 15 dB louder in the analysis reads +2.0 dB over its neighbours against its -13.0: the measure flags a known-wrong input.
- The suspects swapped from the neighbours stop standing out (the table).

## 3. It is a fault, not a voicing choice

The loudness fit corrects a narrow dip at the listening point with a broad gain on the whole voice. That fills the dip, but it also
lifts everything the dip did not take, at those two keys by 15 dB. The voicing's floor is the fit hitting its limit for the same reason.

**The proposed fix:** C5's and C#5's voice at the trim on their neighbours' line, and the rest of their own trim as a peak at the
fundamental (Q 4), as round 19's `fund19` did but to the neighbours' line rather than the seven keys' median, which sits 8 dB over it.

It is the playable page's switch "C5 and C#5: trim on the fundamental" → *Fixed*, beside the three suspects as switches of their own. It
is not in the base until the owner hears it. If they accept it, the same reasoning applies to any key whose trim stands far off its
neighbours'; this round looked only at the two they named.
