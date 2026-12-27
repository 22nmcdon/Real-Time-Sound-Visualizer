"""The limiters open settled (10 Dec, the review's A1; the heard one 15 Dec).

The limiter is Chromium's DynamicsCompressorNode ported (limiter.h), and the
node opens with its detector at nought and its meter at one: at its first
sample it pulls its gain down as if limiting hard and reports -14.3 dB,
coming back over two seconds. The picture reads its own copy of the limiter,
never heard (Instrument::limiting, meterLimiter_), and so read the loop as
limiting harder than -6 dB - the verdict's "running away" line - for the
first third of a second after every prepare, and the face showed limiting
nobody heard for two. (The verdict itself waits four seconds and takes a
median, so it never turned; its push was not held.) That copy is settled now
(Limiter::settle), and since 15 Dec the heard one too, the owner's: a note
struck straight after a prepare was up to 2.5 dB quiet for its first 50 ms.
core_tests.py holds the heard one to the node fed ten seconds of silence
first, sample for sample (limiter_page.py).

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

    # The heard limiter: ten notes, each 100 ms, struck from the first sample after the prepare, the
    # first against the tenth. Loud enough to touch the limiter's knee, as a played note does.
    import os
    import numpy as np
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "metering.heard")
    loud = setup_code({"shape": "sine", "pictureAmount": 0, "atk": 1, "sus": 100, "rel": 1, "midiMode": "mono"})
    lines = [["make", 48000, loud], ["record", "heard", where]]
    for k in range(10):
        lines += [["to", 0.2 * k], ["midi", 0x90, 57, 100], ["to", 0.2 * k + 0.1], ["midi", 0x80, 57, 0]]
    lines += [["to", 2.0], ["record", "heard"]]
    kit.render(lines, raw=True)
    x = np.fromfile(where, dtype=np.float32).reshape(-1, 2)[:, 0].astype(float)
    level = lambda k: float(np.sqrt((x[int((0.2 * k + 0.01) * 48000):int((0.2 * k + 0.1) * 48000)] ** 2).mean()))
    db = 20 * np.log10(level(0) / level(9))
    check("the heard limiter: a note struck at the first sample after a prepare is within 0.2 dB of the tenth",
          abs(db) <= 0.2 and level(9) > 0.05, "first %+.3f dB against the tenth" % db)
    null("the node's opening, 2.46 dB quiet, is not within it", not (2.46 <= 0.2))
