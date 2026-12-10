"""The arpeggio's first steps allocate nothing (10 Dec, the review's A1).

Its working lists - the held stack kept aside while a step plays, the
sequence it walks, the sort's copy, the step's notes and what went out - and
the MIDI out's two (its recent note-ons, what it has sounding) grew on their
first use, which is a step on the audio thread. block_alloc_cpp counts a
steady block twenty seconds in, by which time all of them had grown, so it
could not see it. Now each is reserved when it is made.

arpalloc_cpp plays a chord of six with the arpeggio off and lets it go, so
everything else the chord makes on its first use is made, uncounted; then
switches the arpeggio on and plays the chord again, counting every operator
new from its first block, through a dozen steps. The null is the old build
(PIECES_INCLUDE at a copy of core/include from before the fix): 12 to 15
allocations, by mode. The same blocks with the arpeggio off are the floor.
"""


def run(kit):
    check, null = kit.check, kit.null
    floor = [int(float(v)) for v in kit.run_args("arpalloc_cpp", "off", "1").split()]
    check("the chord's blocks with the arpeggio off, everything else made first: nothing allocated", floor[0] == 0,
          "%d" % floor[0])
    for mode, octaves in (("up", "1"), ("updown", "3"), ("random", "2"), ("played", "1")):
        n, steps = (int(float(v)) for v in kit.run_args("arpalloc_cpp", mode, octaves).split())
        check("the arpeggio %s over %s octave(s), from its first step: %d steps and nothing allocated" % (mode, octaves, steps),
              n == 0 and steps >= 10, "%d allocations" % n)
    null("the old build's twelve are not nothing", not (12 == 0))
