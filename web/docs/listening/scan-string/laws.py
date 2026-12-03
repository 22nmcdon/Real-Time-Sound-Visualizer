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
