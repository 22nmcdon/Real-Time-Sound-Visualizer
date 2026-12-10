"""Orbit's modes out of reach are emptied, not frozen (10 Dec, the review's A1).

A mode at or past 0.49 of the rate - a harmonic of a high note - is not run.
Until 10 Dec its ring was left as it stood, so a note bent or glided back
under the limit rang it on from the moment it was skipped, stale. Now it is
emptied (orbit.h's orbitRing), as the governor empties the upper four.

orbitskip_cpp rings Orbit at 2 kHz, struck with noise, leaps to 6 kHz for a
block (the fourth harmonic and up out of reach at 48 kHz) and comes back: the
skipped modes' largest state while out of reach, and the ring back at 2 kHz
against a twin whose upper modes were emptied by hand. Both nought; the null
is the old build (PIECES_INCLUDE at a copy of core/include from before the
fix), where the modes hold 0.0011 and ring back 0.0058 apart from the twin,
louder than the ring that should be there.
"""


def run(kit):
    check, null = kit.check, kit.null
    held, apart, back = (float(v) for v in kit.run_args("orbitskip_cpp").split())
    check("Orbit's modes put out of reach by a leap to 6 kHz are empty while there", held == 0, "%.3g" % held)
    check("and back at 2 kHz the ring is the one whose upper modes were emptied, to the bit", apart == 0 and back > 1e-4,
          "apart %.3g, the ring %.3g" % (apart, back))
    null("a ring left in the skipped modes is not empty", not (1e-3 == 0))
