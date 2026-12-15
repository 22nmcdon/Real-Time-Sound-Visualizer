"""The picture's meter opens settled (10 Dec, the review's A1).

The limiter is Chromium's DynamicsCompressorNode ported (limiter.h), and the
node opens with its detector at nought and its meter at one: at its first
sample it pulls its gain down as if limiting hard and reports -14.3 dB,
coming back over two seconds. The picture reads its own copy of the limiter,
never heard (Instrument::limiting, meterLimiter_), and so read the loop as
limiting harder than -6 dB - the verdict's "running away" line - for the
first third of a second after every prepare, and the face showed limiting
nobody heard for two. (The verdict itself waits four seconds and takes a
median, so it never turned; its push was not held.) That copy is settled now
(Limiter::settle). The heard limiter keeps the node's opening, which
core_tests.py holds it to sample for sample.

Read off the instrument whole, with a quiet note from the start: the
picture's reading over the first two seconds. The null is the old build
(PIECES_INCLUDE at a copy of core/include from before the fix), which reads
-11.6 dB at 0.1 s; and a literal beside it here.
"""
from pieces.pulse import setup_code


def run(kit):
    check, null = kit.check, kit.null
    code = setup_code({"shape": "sine", "pictureAmount": 0, "amp": 20})
    rows = kit.render([["make", 48000, code], ["every", 0.1, "limiter"], ["midi", 0x90, 57, 60], ["to", 2.0]])
    read = [float(r["limiter"][1]) for r in rows]
    # Settled as the node stands after a silence, which in floats is a hair under nought dB, not nought.
    check("a quiet note from the start: the picture's meter reads no limiting at any tenth of the first two seconds, "
          "within a hundredth of a decibel", len(read) >= 19 and all(v >= -0.01 for v in read), "worst %.2g dB" % min(read))
    null("the node's opening, -11.6 dB at 0.1 s, is limiting", not (-11.6 == 0))

