# The piano, round 10: even at every touch, and the bass (7 Dec)

The listening page and numbers behind "Round 10 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page.

    python3 web/docs/listening/lead-over-bed/piano10/plate10.py                      # round 9's plate table at ranks 16, 24, 32, 88
    python3 web/docs/listening/lead-over-bed/piano10/hammer10.py 2.3 0.9 1e-5 pub    # change 2's bass hammer: tables/hm_pub.txt
    python3 -c "import fit10; fit10.fit_share('r10', 's1')"                           # change 3's bridge share: tables/cs_s1.txt
    python3 web/docs/listening/lead-over-bed/piano10/study10.py                      # the voicings, clips, measures: results10.json
    python3 web/docs/listening/lead-over-bed/piano10/hammerR.py                      # the research's hammer: tables/hr_*.txt, hammerR.json
    python3 web/docs/listening/lead-over-bed/piano10/study10b.py                     # its voicings, clips and measures, into results10.json
    python3 web/docs/listening/lead-over-bed/piano10/page10.py                       # index.html (its words in words10.py)

`piano10_render.cpp` is round 9's renderer with round 10's options, each read from a table in `tables/` at run time
(`vt=`, `hm=`, `cs=`), so a refit table renders afresh without rebuilding the renderer or losing the cache; with none,
"r10" renders round 9's change 4 to the bit. `piano2.h` gained `hP`, `hEps`, `hTau`, `coupleScale` and the research hammer's `hK3`, `hAlpha3`, `hMass`, `strikeOverride` and `recontactHold`, inert unless set
(every earlier round checked to the bit). No piano recording was read, fitted to or shipped.

Found on the way:

- **A ratio can be right while the level is wrong.** Round 2's bass hammer brightened by Russell and Rossing's ratio, so this
  round first called it right; fitted to a 4 ms contact, it was two to three times too dark. Fitted to their f_max
  (hammerR.py, from the owner's research), A0 widens from 14 partials within 40 dB to 61.
- **Hysteresis and a published exponent can disagree.** With Stulov's alpha, the exponent that meets Russell and Rossing's
  f_max is under 2, and its onsets step into clicks; without, it is their p_eff, and clean.
- **The board's mean response falls about 7 dB an octave.** Round 3's weights and losses; round 9 kept the balance. A
  point-driven plate below coincidence radiates a power independent of frequency. Flattening it (2b) brightens the
  instrument but barely widens the bass.
- **The prompt stage is most of the bass partials' excess fall.** At 5 per cent of it the upper partials fall 1.0 to 1.8
  times Bensa's at A0 to G2, from 3.2 to 6.7.
- **The direct path carries little of the phrase's loudness:** 6 or 12 dB down, the board needs about nothing to make it up.
- **A solo path does not see a scaling applied after it.** The board's share under the direct-sound study is computed from
  the base's and the scaling, not read from the solos.
