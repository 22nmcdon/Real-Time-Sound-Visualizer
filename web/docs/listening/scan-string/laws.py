"""The laws the study tries, each a map from the knob to sstring.h's environment. Nought is no
environment at all - the stock core - wherever a law is asked for it."""
LAWS = {
    # The loop study's prototype to the line.
    "ring": lambda s: {"SS_LAW": "ring", "SS_S": s},
    # The same string solved exactly a harmonic at a time: the same law.
    "modal": lambda s: {"SS_LAW": "modal", "SS_S": s},
}
def env(law, s):
    return None if s <= 0 else LAWS[law](s)

# The proposal: one path through the string's three settings. The neighbours' springs rise with the knob
# - the cutoff harmonic 1/sqrt(T) from the 16th at nought to the prototype's 4th at full, on a log scale -
# so the table darkens a little more at every step instead of all at once at the first; the pull slows
# and the damping falls as the prototype's do. At full it is the prototype's string.
LAWS["tk16"] = lambda s: {"SS_LAW": "modal", "SS_S": s, "SS_TK": 16, "SS_DARK": "hold"}
# It still jumped at the first step (a sine's table centroid 1.88 to 1.50): not the springs but the pull.
# At 10 Hz the pull already smooths away the frame-to-frame flutter that is most of a reading's upper
# harmonics. So the pull starts at 60 Hz - a frame, which leaves the reading within a per cent - and
# slows from there to the prototype's 1 Hz; its 10 Hz falls at 44 per cent. The springs' cutoff moves
# from the 64th harmonic (the table's last, nothing) to the 4th, on the same log scale.
LAWS["prop"] = lambda s: {"SS_LAW": "modal", "SS_S": s, "SS_F0": 60, "SS_TK": 64, "SS_DARK": "hold"}
LAWS["f60"] = lambda s: {"SS_LAW": "modal", "SS_S": s, "SS_F0": 60, "SS_TK": 16, "SS_DARK": "hold"}

# The even law (tools/arc.py): the same path, from a 60 Hz pull to the prototype's full string, with the
# knob placed so every twentieth moves each sound's tables (open loop, on its own recorded readings) by
# the same distance, averaged over the four sounds. The placement arc.py found is u = S^0.3 to within
# 0.02 at every twentieth.
LAWS["even"] = lambda s: {"SS_LAW": "modal", "SS_S": s, "SS_F0": 60, "SS_TK": 64, "SS_UP": 0.3, "SS_DARK": "hold"}

# Round 2 (round2/): the owner heard a tremolo in the middle of the even law's travel.
# (a) Calm in the middle: the even law's pull and springs, every harmonic held at critical damping up to
# u = 0.8 (S = 0.48), where the pull is 2.3 Hz; from there the damping falls on a log scale to round 1's
# at full, so the string swings only where its rates are under about 2 Hz.
LAWS["calm1"] = lambda s: dict(LAWS["even"](s), SS_ZC=1.0, SS_ZU=0.8)
# Its first try (calm1) was calm to 85 per cent and then, past a step, round 1's tremolo at 90 and full:
# the loop sustains a swing of its own once the damping falls somewhere below 0.2 of critical, which makes
# its own 2-8 Hz energy, so the damping at full stops at 0.2 (round2/variants.py tried 0.2 and 0.35).
LAWS["calm-path"] = lambda s: dict(LAWS["even"](s), SS_ZC=1.0, SS_ZU=0.8, SS_Z1=0.2)
# (b) Swing on a note: the even law's string, swinging with round 1's damping just after a note and
# calming to critical while the chord is held, over two of the pull's periods.
LAWS["swing2"] = lambda s: dict(LAWS["even"](s), SS_ZC=1.0, SS_SWING="1", SS_SWT=2)
# Two periods (swing2) calmed it before a Breathing sound's new figure had arrived (Scan's follow takes
# about a second), so the change barely swung on the pad: four.
LAWS["swing-path"] = lambda s: dict(LAWS["even"](s), SS_ZC=1.0, SS_SWING="1", SS_SWT=4)

# Placed along those paths (round2/arc2.py, round 1's method): S^0.3 was round 1's placement, and with the
# middle calm the open-loop steps there shrank to -39 dB, so each law's knob is placed afresh, u at every
# twentieth from arc2.json, so every 5 per cent walks the same distance in the tables.
import json as _json, os as _os
_ARC = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "round2", "arc2.json")
def _placed(name):
    def law(s):
        u = _json.load(open(_ARC))[name]
        e = dict(LAWS[name + "-path"](s), SS_UMAP=",".join("%.4f" % x for x in u))
        e.pop("SS_UP", None)
        return e
    return law
LAWS["calm"], LAWS["swing"] = _placed("calm"), _placed("swing")
# (a2) Calm above 2 Hz: round 1's string, but a harmonic may swing only if it swings slower than about
# 2 Hz; faster ones are held at critical (between 2 and 4 Hz the damping moves with the octave). So the
# middle of the travel, where every harmonic is faster, is calm, and at the top only the low harmonics,
# at 1 to 1.4 Hz, slosh; the upper ones, which rang at 2 to 4 Hz there, no longer do.
LAWS["calmhz"] = lambda s: dict(LAWS["even"](s), SS_ZC=1.0, SS_ZF=2.0)

# Round 3 (round3/): the owner heard (a) and (b) as too still once held, and round 1's motion as too quick
# and regular. Every round-3 law shares one frame: round 1's path from a 60 Hz pull, placed u = S^0.3, but
# slower at full (about 0.5 Hz, under the 0.6 Hz above which the string's own pulse was heard), each
# harmonic damped at a tenth of its own critical (a constant Q, so no mode rings longer than its
# neighbours), and any mode faster than 1.5 Hz held at critical, so the travel's middle cannot swing at
# tremolo rates (round 2's lesson). They differ in what keeps the slow swing from settling into one tempo.
_R3 = lambda s: {"SS_LAW": "modal", "SS_S": s, "SS_F0": 60, "SS_TK": 64, "SS_UP": 0.3, "SS_DARK": "hold",
                 "SS_Z1": 0.1, "SS_ZOWN": "1", "SS_ZC": 1, "SS_ZHZ": 1.5}
# (c) Slow string: round 1's string, slower - the pull to 0.55 Hz at full (0.4 Hz sat on the chords' own
# 0.37 Hz beat and doubled it) and the neighbours' springs softened to a cutoff at the 8th harmonic, so
# the upper harmonics stay under 0.8 Hz and do not climb back into tremolo.
LAWS["slow"] = lambda s: dict(_R3(s), SS_F1=0.55, SS_T1=1 / 64)
# (d) Spread rates: each harmonic's rate moved by up to three quarters of an octave either way along the
# golden ratio's sequence, so no two modes sit at a simple ratio and their swings never fall into one beat;
# the two hands' strings differ.
LAWS["spread"] = lambda s: dict(_R3(s), SS_F1=0.5, SS_SPREAD=1.5)
# (e) Wandering rate: the whole string's rate drifts up to an octave and a half either way, following
# how the picture's brightness drifts (sstring.h's SS_WANDER), so the swing's tempo never settles.
LAWS["wander"] = lambda s: dict(_R3(s), SS_F1=0.5, SS_WANDER=1.5)
# (f) Drift: (d) and (e) together, the wander an octave either way.
LAWS["drift"] = lambda s: dict(_R3(s), SS_F1=0.5, SS_SPREAD=1.5, SS_WANDER=1.0)
# Each round-3 law placed u = S^0.15 instead: tried for the middle of the travel (round3/evenness3.txt).
for _n in ("slow", "spread", "wander", "drift"):
    LAWS[_n + "15"] = (lambda n: lambda s: dict(LAWS[n](s), SS_UP=0.15))(_n)
