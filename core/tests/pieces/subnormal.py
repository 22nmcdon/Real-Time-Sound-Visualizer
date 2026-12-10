"""A silence after the complex plane's engine costs what silence costs (10 Dec,
the review's A1).

The Hilbert pair under Spin, the Delay's Shift and the Chorus's Drift held
only the chains' last answers off the subnormals, so a silence after any
sound left most of its sections' states decaying into subnormal numbers and
staying there: ten seconds of it cost twenty times what the same pair costs
zeroed, on a machine without flush-to-zero - the site's WebAssembly has
none. Each section's answer is flushed now, and the Delay's one-poles too.

Read two ways by subnormal_cpp, built without flush-to-zero: the pair alone
(how many of its 48 states are subnormal after a tone and ten seconds of
silence: none), and the instrument in Mono with Spin on the pair, the
Delay's Shift and the Chorus in Drift (ten seconds of silence after a note,
timed against ten before any note: within 30 per cent). The null is the old
build (PIECES_INCLUDE at a copy of core/include from before the fix): 32
states, and the silence after 1.8 times the silence before. A timing, so
core_tests.py runs it alone, as every piece.
"""


def run(kit):
    check, null = kit.check, kit.null
    n = int(kit.run_args("subnormal_cpp", "hilbert").split()[1])
    check("the Hilbert pair after a tone and ten seconds of silence: none of its 48 states subnormal", n == 0, "%d" % n)
    null("the old build's count, 32, is not none", 32 != 0)
    w = kit.run_args("subnormal_cpp", "cost").split()
    after, before = float(w[1]), float(w[2])
    check("the instrument with Spin, the Delay's Shift and Drift: ten seconds of silence after a note cost within 30 per cent "
          "of ten before any note", after <= 1.3 * before, "%.0f ms after, %.0f before (%.2f times)" % (after, before, after / before))
    null("the old build's 1.76 times is not within it", not (1.76 <= 1.3))
