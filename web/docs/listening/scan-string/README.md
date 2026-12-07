# Scan String: the design's listening study (3 Dec)

The listening page and the measures behind `web/docs/scan-string.md`. `index.html` is the page.

    python3 web/docs/listening/scan-string/study.py   # the clips, through build.py's patched copy of the core: results.json, audio/
    python3 web/docs/listening/scan-string/page.py    # index.html
    python3 web/docs/listening/scan-string/tools/tstats.py ring|even      # closed loop: the tables' colour at every twentieth
    python3 web/docs/listening/scan-string/tools/openloop.py ring even    # open loop: each step on each sound's recorded readings
    python3 web/docs/listening/scan-string/tools/arc.py                   # the even law's placement, u = S^0.3

`sstring.h` holds both engines - the loop study's ring to the line (`claude/loop-study`), and the
same string solved a harmonic at a time - and the law's settings from the environment; `laws.py`
names the laws tried (`ring`, the prototype; `tk16`, `prop` and `f60`, the first tries, kept for the
record; `even`, the proposal). `build.py` patches one line of a copy of `scan.h`; with the String at
nought the copy is the core to the bit. `tools/equiv.cpp` holds the modal string to the ring,
`tools/cost.cpp` measures both, `tools/slosh.cpp` is the harmonics' ringing check with its null.
`common.py`'s render, cache and two-second lead-in are the loop study's.

## Round 2 (3 Dec): the tremolo

The owner heard round 1's middle as a tremolo. `round2.html` is the page; `round2/` holds what made it.

    python3 web/docs/listening/scan-string/round2/measure.py LAW 0.05   # the tremolo band at every 5%: m-LAW.json
    python3 web/docs/listening/scan-string/round2/openmod.py LAW ...    # the same, open loop: openmod.json
    python3 web/docs/listening/scan-string/round2/arc2.py calm swing    # each law's knob placed: arc2.json
    python3 web/docs/listening/scan-string/round2/evenness.py LAW ...   # round 1's step check: openloop2.json
    python3 web/docs/listening/scan-string/round2/clicks2.py            # the click count and its null: clicks2.json
    python3 web/docs/listening/scan-string/round2/rest2.py              # nought to the bit, and its null: rest2.json
    python3 web/docs/listening/scan-string/round2/study2.py             # the long clips: audio2/, results2.json
    python3 web/docs/listening/scan-string/round2/page2.py              # round2.html

`long.py` is the phrase (a chord held 20 s, a change, another 10 s) and the measure: the modulation
spectrum of each table's harmonics 1 to 16, frame by frame, as swell (0.25-2 Hz), tremolo (2-8 Hz) and
flutter (8-30 Hz). `laws.py` gains `calm` (a) and `swing` (b), each placed along its path by `arc2.json`,
and the tries kept for the record (`calm1`, `calmhz`, `swing2`; `variants.py` the others). `sstring.h`
gains each harmonic's own damping, (a)'s and (b)'s laws, the placement table and the click null's kick;
`build.py` also counts note-ons for (b), which changes no sound (`rest2.py`).

## Round 3 (4 Dec): moving while held, without a pulse

The owner heard (a) and (b) as too still once held and round 1's motion as too quick and regular.
`round3.html` is the page; `round3/` holds what made it.

    python3 web/docs/listening/scan-string/round3/long3.py               # the three measures' nulls
    python3 web/docs/listening/scan-string/round3/explore.py today drift:1 '{"NAME":..,"SS_..":..}'   # the search: explore.json
    python3 web/docs/listening/scan-string/round3/avg.py today even slow spread wander drift calm swing   # three realisations each: avg.json
    python3 web/docs/listening/scan-string/round3/travel3.py even slow spread wander drift            # every 5%: travel3.json
    python3 web/docs/listening/scan-string/round3/evenness3.py           # the open-loop steps: openloop3.json
    python3 web/docs/listening/scan-string/round3/rest3.py               # nought to the bit, and its null: rest3.json
    python3 web/docs/listening/scan-string/round3/clicks3.py             # round 2's click count: clicks3.json
    python3 web/docs/listening/scan-string/round3/runaway3.py            # 90 s held, and its null: runaway3.json
    python3 web/docs/listening/scan-string/round3/study3.py              # the clips: audio3/, results3.json
    python3 web/docs/listening/scan-string/round3/page3.py               # round3.html

`long3.py` adds to round 2's bands the motion (0.25-8 Hz), its share under 2 Hz, and its regularity (the
autocorrelation's first peak), with synthetic nulls. Today's own motion pulses at 0.39 Hz: the chords'
equal-tempered fifths beating against their roots' third harmonics (330 - 329.63 Hz). `laws.py` gains
(c) `slow`, (d) `spread`, (e) `wander` and (f) `drift`, and each placed S^0.15 (`*15`), tried and dropped;
`sstring.h` gains each harmonic's own constant-Q damping (`SS_ZOWN`), the calm above a rate on the mode's
own frequency (`SS_ZHZ`), the spread (`SS_SPREAD`) and the picture-led drift of the rate (`SS_WANDER`,
`SS_WTAU`). All are off unless set, so rounds 1 and 2 render as they did.

## Round 4 (4 Dec): the built instrument, on two knobs

The owner chose (f) Drift. It is built (`core/include/scope/scanstring.h`) as String and Pace; `round4.html` is
the page, rendered from the core as built. `round4/` holds what made it.

    python3 web/docs/listening/scan-string/round4/arc4.py n1=10                    # String placed, the built law: arc4.json
    python3 web/docs/listening/scan-string/round4/travel4.py 44 [SL_...]   # String's travel closed loop, at a Pace
    python3 web/docs/listening/scan-string/round4/pace4.py                 # Pace's default against (f) at 100: pace4.json
    python3 web/docs/listening/scan-string/round4/study4.py                # the clips: audio4/, results4.json
    python3 web/docs/listening/scan-string/round4/page4.py                 # round4.html

`build4.py` builds a copy of the core whose `scanStringLaw()` reads its constants from `SL_` variables (used to
try laws before one was built; nothing set is the core to the bit), and `openloop4.cpp` the open-loop ladder
through the core's own string. `r4.py` is the phrase and round 3's measures, with realisations made by starting
the phrase a few milliseconds later, since a knob on a step of one cannot be nudged a ten-thousandth. The
`arc4.json` keys before the built one (`SL_springsU0=0.3 SL_springsU1=1 SL_dampLeg=0.6 n1=10`) are the tries
along the way; the core's law has since dropped the fields they named for the springs (`springsU0`, `springsU1`)
and kept the springs on the second leg. The checks are `core/tests/pieces/scanstring.py` and
`web/tests/scanstringtest.py`.

**One knob, 7 Dec.** The owner chose String alone, with Pace fixed at 44 (`web/docs/scan-string.md`, *One
knob*). The core no longer has Pace, so round 4's tools that set it (`build4.py`'s `SL_paceSlow` and
`SL_paceFast`, `openloop4.cpp`'s and `pace4.py`'s Pace, `travel4.py`'s argument) build against the core as it
was at `14e0023` (`git worktree add ... 14e0023`), where they were run; `round4.html` and its numbers are that
core's, and String at Pace 44 there is today's String to the bit.
