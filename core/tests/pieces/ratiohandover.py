"""A key struck under a lone note in Dyad, with the interval modulated (10
Dec, found measuring the old library for the clicks left from 7 to 9 Dec).

In Dyad a key struck under a lone note moves the lone note from the lower
place to the upper (the handover up, generator.h), and the lower place
crossfades it out. It crossfaded it from the right's phase, which for a lone
note is the left's to the bit - until the ratio is routed: an LFO or the
photocell on gen.ratio runs the right at its own pitch and phase (the ratio
is the interval plus half the route), and the left jumped to the right's
phase at full level on every key struck under a lone note. It leaves from
the left's own phase now.

Measured on the old library (core/tests/scenarios/library-p8f.json, every
sound in Mono, Dyad and Poly on strikeover.py's five passages), it was four
runs of 4,020: the overlapping line in Dyad of the four sounds that route the
ratio, Pendulums bent by the light 0.97 on the both-ways measure, Tumbling
0.41, Jitter 0.37 and The fifth detunes itself 0.15, against Poly's 0.0023
to 0.0075. With the fix they read 0.0006 to 0.0030, and the other 4,016 runs
are the same to the bit. Here: those four, and a plain sine with an LFO on
the ratio, each held to Poly's figure on the same passage (strikeover.py's
rule), with the core without the fix as the null; and sounds that route no
ratio, the same with the fix as without it, to the bit.

Each moment is read against the key that made it, the last key struck or let
go before it (a key's moment comes the instrument's latency after it, under
the 25 ms between a key struck and the last let go in this passage). The
fault is at the keys struck. What is left at the keys let go, the handover
down, is the route's own law: the ratio is the interval plus the route, so
when the lower note goes and the upper note becomes the lone note, the route
puts it at another pitch - a change of slope, not of value. Jitter, whose
route is a random LFO at 300 a minute, reads 0.0030 there against Poly's
0.0023; it is printed, not held, since taking it away would change what the
route means.
"""
import base64, json, os

import numpy as np

from pieces.clicks import broken, passage, render
from pieces.strikeover import FLOOR, both_ways, figures, isolated

UNFIX = [("generator.h", "              handPhase_ = phaseL_; handRatio_ = intervalRatio(a_.interval, a_.just) * octave;",
          "              handPhase_ = phaseR_; handRatio_ = intervalRatio(a_.interval, a_.just) * octave;")]
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTED = ("Pendulums bent by the light", "Tumbling", "Jitter", "The fifth detunes itself")
PLAIN = ("Perfect fifth, equal", "Harmonic tone", "Dub echo")   # no route on the ratio
OVER = (180, 1.3, "line", True)     # overlapping: each key struck under or over a lone note
LEGATO = (180, 1.0, "line", True)   # never two keys at once: no handover


def library():
    with open(os.path.join(HERE, "..", "scenarios", "library-p8f.json"), encoding="utf-8") as f:
        return {e[0]: e[1] for sec in json.load(f) for e in sec[1]}


def heard(exe, setup, run):
    ev, end = passage(*run[:3], played=run[3])
    return render(exe, setup, 7, ev, end, 48000)


def by_key(exe, setup, run):
    """The loudest isolated moment after a key struck, and after a key let go: each moment is the last key's."""
    ev, end = passage(*run[:3], played=run[3])
    x = render(exe, setup, 7, ev, end, 48000)
    keys = sorted((t, m[0] == 0x90) for t, m in ev)
    out = {True: 0.0, False: 0.0}
    for ch in (0, 1):
        for t, a in isolated(both_ways(x[:, ch], 48000), 48000):
            last = [k for k in keys if k[0] <= t - 0.002]
            if last: out[last[-1][1]] = max(out[last[-1][1]], a)
    return out[True], out[False]


def run(kit):
    check, null = kit.check, kit.null
    lib = library()
    exe = kit.build("render_cpp")
    unfixed = broken(kit, "ratiohandover", UNFIX)
    # A plain sine with a slow LFO on the ratio, the fixture with nothing else in it.
    lib["a sine, its ratio on an LFO"] = {"shape": "sine", "timebase": 4, "l0d": "ratio", "l0r": 13, "l0a": 30}
    cases = list(ROUTED) + ["a sine, its ratio on an LFO"]

    for name in cases:
        s = dict(lib[name], midiMode="dyad")
        poly = figures(heard(exe, dict(s, midiMode="poly"), OVER))[1]
        (was, _), (now, off) = by_key(unfixed, s, OVER), by_key(exe, s, OVER)
        bound = max(FLOOR, poly)
        null("without the fix, %s in Dyad, overlapping, stands over Poly's loudest at the keys struck" % name, was > bound,
             "%.4f against %.4f" % (was, poly))
        check("and with it, not", now <= bound,
              "%.4f against %.4f (%.4f without); at the keys let go, the route's law, %.4f" % (now, poly, was, off))
        # Played legato there is never a lone note with a key struck under it: the same either way.
        check("and played legato, the same with the fix as without it, to the bit",
              np.array_equal(heard(unfixed, s, LEGATO), heard(exe, s, LEGATO)))

    # The fix acts only where the right runs apart from the left: with no route on the ratio, nothing moves.
    for name in PLAIN:
        s = dict(lib[name], midiMode="dyad")
        check("%s, overlapping in Dyad, routes no ratio: the same with the fix as without it, to the bit" % name,
              np.array_equal(heard(unfixed, s, OVER), heard(exe, s, OVER)))
    s = dict(lib["Tumbling"], midiMode="dyad", l1d="none", l1a=0)
    check("and Tumbling with its route on the ratio taken out, the same", np.array_equal(heard(unfixed, s, OVER), heard(exe, s, OVER)))
    s = dict(lib["Tumbling"], midiMode="dyad")
    null("which with it the fix moves", not np.array_equal(heard(unfixed, s, OVER), heard(exe, s, OVER)))
