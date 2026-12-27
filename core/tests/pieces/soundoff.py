"""MIDI's All Sound Off and Reset All Controllers (10 Dec, the review's A1).

Until then CC 120, All Sound Off, did what CC 123, All Notes Off, does - let
every note go into its release - and CC 121, Reset All Controllers, did
nothing. Now 120 lets the notes go and cuts what is still sounding of them,
releases and tails, over a fade of 3 ms (generator.h's soundOff), and 121
puts the bend, the pedal, the wheel and pressure back at rest (keyboard.h's
resetControllers).

What is checked:

- 120 on a chord with a four-second release, in Poly and in Mono: silent
  10 ms on; the null is 123 at the same moment, ringing on, and the old build
  (PIECES_INCLUDE), where 120 is 123;
- the cut is a fade, not a step: no sample moves further than the chord's
  own steepest at full level;
- a note straight after 120 still sounds, at the level it would have alone;
- 121 after a bend, a pedal and the wheel: each told back to rest, where on
  the old build nothing is told;
- since 16 Dec (the owner's: a panic means silence) 120 empties the rack's
  tails too: a delay at high feedback and a large reverb, the note gone,
  silent 12 ms after 120 (the limiter's 6 ms lookahead, the 3 ms fade and a
  block) and faded rather than cut, where 123 leaves
  them ringing (the null, and the core before, where 120 left them); and a
  note after it echoes as from a rack never played.
"""
import os

import numpy as np

from pieces.arp import parse
from pieces.pulse import setup_code

RATE = 48000


def run(kit):
    check, null = kit.check, kit.null
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "soundoff.heard")

    def play(mode, cc, then=None):
        code = setup_code({"midiMode": mode, "shape": "sine", "pictureAmount": 0, "atk": 5, "sus": 100, "rel": 4000})
        lines = [["make", RATE, code], ["record", "heard", where], ["midi", 0x90, 57, 100], ["midi", 0x90, 64, 100],
                 ["to", 1.0]]
        if cc is not None: lines.append(["midi", 0xB0, cc, 0])
        if then: lines += [["to", 1.0005], ["midi", 0x90, then, 100]]
        lines += [["to", 1.4], ["record", "heard"]]
        kit.render(lines, raw=True)
        return np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)

    def rms(x, a, b):
        seg = x[int(a * RATE):int(b * RATE)]
        return float(np.sqrt((seg ** 2).mean()))

    for mode in ("poly", "mono"):
        off, notes_off = play(mode, 120), play(mode, 123)
        held = rms(off, 0.8, 0.99)
        cut, rings = rms(off, 1.01, 1.3), rms(notes_off, 1.01, 1.3)
        check("%s: All Sound Off (120) on a chord with a 4 s release - silent from 10 ms on" % mode,
              held > 0.05 and cut < 1e-6, "held %.3f, after %.2g" % (held, cut))
        null("%s: All Notes Off (123) at the same moment lets it ring on in its release" % mode, rings > 0.5 * held,
             "%.3f" % rings)
        steep = float(np.abs(np.diff(off[int(0.8 * RATE):int(0.99 * RATE)], axis=0)).max())
        jump = float(np.abs(np.diff(off[int(0.999 * RATE):int(1.02 * RATE)], axis=0)).max())
        check("%s: and the cut is a fade: no sample moves further than the chord's steepest while held" % mode,
              jump <= steep * 1.0001, "largest move %.4f, the chord's own %.4f" % (jump, steep))

    # --- the rack's tails (16 Dec, the owner's: a panic means silence) ---
    def tails(mode, cc):
        """A note through a long delay at high feedback and a large reverb, let go at 0.4 s, so at 1.0 s
        only the tails ring; then the controller."""
        code = setup_code({"midiMode": mode, "shape": "ramp", "pictureAmount": 0, "atk": 2, "sus": 100, "rel": 20,
                           "dl1.mix": 60, "dl1.ms": 330, "dl1.feedback": 85, "rv1.mix": 50, "rv1.size": 90})
        lines = [["make", RATE, code], ["record", "heard", where], ["midi", 0x90, 57, 110], ["to", 0.4],
                 ["midi", 0x80, 57, 0], ["to", 1.0]]
        if cc is not None: lines.append(["midi", 0xB0, cc, 0])
        lines += [["to", 1.5], ["record", "heard"]]
        kit.render(lines, raw=True)
        return np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)

    # What is heard is the limiter's lookahead late (6 ms); then the fade's 3 ms and a block's 2.7 at most.
    soon = 0.006 + 0.003 + 128 / RATE
    for mode in ("poly", "mono"):
        off, notes_off = tails(mode, 120), tails(mode, 123)
        ringing = rms(off, 0.9, 0.99)
        after = rms(off, 1.0 + soon, 1.4)
        kept = rms(notes_off, 1.0 + soon, 1.4)
        check("%s: All Sound Off with only a delay's repeats and a reverb's tail ringing - silent 12 ms on: the "
              "limiter's lookahead, the fade and a block"
              % mode, ringing > 0.02 and after < 1e-6, "ringing %.3f before, %.2g after" % (ringing, after))
        null("%s: All Notes Off at the same moment leaves the tails ringing" % mode, kept > 0.3 * ringing,
             "%.3f" % kept)
        steep = float(np.abs(np.diff(off[int(0.9 * RATE):int(0.999 * RATE)], axis=0)).max())
        jump = float(np.abs(np.diff(off[int(0.999 * RATE):int(1.02 * RATE)], axis=0)).max())
        check("%s: and the tails are faded out, not cut: no sample moves further than they did as they rang" % mode,
              jump <= steep * 1.0001, "largest move %.4f, the tails' own %.4f" % (jump, steep))
    code = setup_code({"midiMode": "poly", "shape": "ramp", "pictureAmount": 0, "atk": 2, "sus": 100, "rel": 20,
                       "dl1.mix": 60, "dl1.ms": 330, "dl1.feedback": 85, "rv1.mix": 50, "rv1.size": 90})
    kit.render([["make", RATE, code], ["record", "heard", where], ["midi", 0x90, 57, 110], ["to", 0.4],
                ["midi", 0x80, 57, 0], ["to", 1.0], ["midi", 0xB0, 120, 0], ["to", 1.1], ["midi", 0x90, 64, 110],
                ["to", 1.2], ["midi", 0x80, 64, 0], ["to", 1.5], ["record", "heard"]], raw=True)
    fresh = np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)
    kit.render([["make", RATE, code], ["record", "heard", where], ["to", 1.1], ["midi", 0x90, 64, 110],
                ["to", 1.2], ["midi", 0x80, 64, 0], ["to", 1.5], ["record", "heard"]], raw=True)
    clean = np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)
    n = min(len(fresh), len(clean))
    left = float(np.abs(fresh[int(1.1 * RATE):n] - clean[int(1.1 * RATE):n]).max())
    check("and a note after it echoes as it would from a rack never played: nothing of the old tails comes back",
          left < 1e-6 and rms(fresh, 1.1, 1.5) > 0.01, "largest difference %.2g" % left)

    alone = play("poly", None)
    after = play("poly", 120, then=69)
    single = rms(alone, 0.2, 0.4)  # two notes held: the level a note reaches alone is about half its square's
    note = rms(after, 1.1, 1.3)
    check("a note struck straight after All Sound Off sounds, at about a note's level of the chord before it",
          note > 0.4 * single, "%.3f after, the chord %.3f" % (note, single))

    # --- Reset All Controllers ---
    def kb(cmds):
        return parse(kit.run("keyboard_cpp", "run\n" + "\n".join(cmds) + "\nend"))

    rows = kb(["mode mono", "on 60 100", "bytes 0xE0,0,100", "cc 64 127", "cc 1 100", "cc 121 0"])
    calls, state = rows[-1][1], rows[-1][2]
    told = {c.split()[1]: float(c.split()[2]) for c in calls if c.startswith("set ")}
    check("121 after a bend, the pedal down and the wheel up: the bend back to its centre, the wheel's vibrato to nought, "
          "the pedal up",
          told.get("pitchBend") == 0 and told.get("vibrato") == 0 and state[state.index("sustain") + 1] == "0",
          "%s; sustain %s" % (calls, state[state.index("sustain") + 1]))
    before = kb(["mode mono", "on 60 100", "bytes 0xE0,0,100", "cc 64 127", "cc 1 100"])[-1][2]
    null("before it, the pedal is down", before[before.index("sustain") + 1] == "1")
    rest = kb(["mode mono", "on 60 100", "cc 121 0"])
    check("and 121 with everything at rest tells the generator nothing - a wheel never moved writes no control",
          not [c for c in rest[-1][1] if c.startswith("set ")], str(rest[-1][1]))
