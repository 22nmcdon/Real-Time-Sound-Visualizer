"""Mono's and Dyad's notes at their own pitch (10 Dec, the review's A1).

Until then the keyboard clamped a Mono or Dyad note to the Frequency knob's
range, 30 to 4000 Hz, so the knob and the signal agreed: A0 played 151 cents
sharp, C8 79 cents flat and note 127 nearly twenty semitones flat, where Poly
played each exactly. Now the note is played at its own pitch, held only to
the audio range, and the knob shows the nearest it can.

Checked on the keyboard (the pitch it hands the generator) and on the
instrument whole (the pitch heard, measured off the sound), each against
MIDI's own pitch to a cent; the null is the old build (PIECES_INCLUDE at a
copy of core/include from before the fix), and the knob's end beside it here.
"""
import math

import numpy as np

from pieces.pulse import setup_code


def cents(a, b):
    return 1200 * math.log2(a / b)


def midi_hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def run(kit):
    check, null = kit.check, kit.null

    def handed(mode, notes):
        """The last pitch the keyboard set on the generator, and the knob's reading after."""
        out = kit.run("keyboard_cpp", "run\nmode %s\n%s\nend" % (mode, "\n".join("on %d 100" % n for n in notes)))
        hz = None
        for c in out.replace(" | ", " :: ").split(" :: "):
            w = c.split()
            if w[:2] == ["set", "freq"]: hz = float(w[2])
        state = out.strip().split("\n")[-1].split(" | ")[1].split()
        return hz, float(state[state.index("panel") + 2])

    for mode in ("mono", "dyad"):
        for note, name in ((21, "A0"), (108, "C8"), (127, "note 127")):
            hz, knob = handed(mode, [note])
            off = cents(hz, midi_hz(note))
            check("%s, %s handed to the generator at its own pitch, %.2f Hz, to a cent" % (mode, name, midi_hz(note)),
                  abs(off) < 1, "%.3f Hz, %+.2f cents; the knob reads %g" % (hz, off, knob))
    hz, knob = handed("mono", [21])
    check("and the Frequency knob still reads within its own range, at its end (30) for A0", knob == 30, str(knob))
    null("the knob's end, 30 Hz, is not A0 to a cent", abs(cents(30, 27.5)) > 1)
    hz, _ = handed("dyad", [21, 28])
    check("Dyad with two notes plays the lower at its own pitch too", abs(cents(hz, midi_hz(21))) < 1, "%.3f Hz" % hz)

    # --- heard ---
    rate = 48000

    def heard_pitch(mode, note, seconds=3.0):
        code = setup_code({"midiMode": mode, "shape": "sine", "pictureAmount": 0, "atk": 1, "sus": 100})
        path = kit.build("render_cpp") + ".pitch-%s-%d.f32" % (mode, note)
        kit.render([["make", rate, code], ["record", "heard", path], ["midi", 0x90, note, 100], ["to", seconds], ["record", "heard"]],
                   raw=True)
        x = np.fromfile(path, dtype=np.float32).reshape(-1, 2)[int(0.5 * rate):, 0].astype(float)
        # Rising zero crossings, placed between samples, and the period their spacing gives.
        i = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
        at = i + x[i] / (x[i] - x[i + 1])
        period = np.polyfit(np.arange(len(at)), at, 1)[0]
        return rate / period

    for mode in ("mono", "dyad"):
        got = heard_pitch(mode, 21)
        check("%s: A0 heard at 27.5 Hz to a cent" % mode, abs(cents(got, 27.5)) < 1, "%.4f Hz, %+.2f cents" % (got, cents(got, 27.5)))
    got = heard_pitch("poly", 21)
    check("and Poly, which was always exact, the same", abs(cents(got, 27.5)) < 1, "%.4f Hz" % got)
