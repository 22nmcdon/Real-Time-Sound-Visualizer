"""A Poly note stolen stays stolen (10 Dec, the review's A1).

Poly sounds a layer's eight newest held notes. Hold nine and the oldest is
stolen - its voice let go - and until 10 Dec, letting go of any newer one put
the oldest back among the eight, and a fresh voice was born for it, in its
attack, while its key had been down all along. Now a note pushed out is
marked (keyboard.h's Held::stolen, `steal`) and stays out until its key is
struck again.

Read on the keyboard: the notes it hands the generator (`set voices`). The
null is the old build (PIECES_INCLUDE at a copy of core/include from before
the fix), where the oldest comes back; and the same phrase with nothing let
go beside it here.
"""
from pieces.arp import parse, voices


def run(kit):
    check, null = kit.check, kit.null

    def kb(cmds):
        return parse(kit.run("keyboard_cpp", "run\n" + "\n".join(cmds) + "\nend"))

    nine = list(range(50, 59))
    rows = kb(["mode poly"] + ["on %d 100" % n for n in nine])
    full = voices(rows[-1][1])
    check("nine held in Poly: the eight newest sound, the oldest (50) stolen", sorted(full) == nine[1:], str(full))

    rows = kb(["mode poly"] + ["on %d 100" % n for n in nine] + ["off 58"])
    after = voices(rows[-1][1])
    check("a newer note let go (58): the stolen 50 does not come back - seven sound, and no voice is born for it",
          sorted(after) == nine[1:-1], str(after))
    null("the old way, 50 back among the eight, is not that", sorted(nine[:-1]) != sorted(after))
    state = rows[-1][2]
    held = state[state.index("notes") + 1].split("+")
    check("and it is still held: the hands, the pedal and the arpeggio count it", len(held) == 8 and held[0].startswith("50/"),
          "+".join(held))

    rows = kb(["mode poly"] + ["on %d 100" % n for n in nine] + ["off 58", "off 50", "on 50 100"])
    again = voices(rows[-1][1])
    check("its key let go and struck again: it sounds, as a new note", 50 in again and len(again) == 8, str(again))

    # Split at 60: nine in the lower hand steal there only; the upper hand's notes are their own eight.
    rows = kb(["mode poly", "layers split"] + ["on %d 100" % n for n in nine] + ["on 72 100", "on 76 100", "off 58"])
    lower, upper = voices(rows[-1][1], 0), voices(rows[-1][1], 1)
    if lower is None or upper is None:  # the last call may not have named both layers: read back through the rows
        for r in rows[::-1]:
            lower = lower if lower is not None else voices(r[1], 0)
            upper = upper if upper is not None else voices(r[1], 1)
    check("split: the lower hand's ninth stole its own oldest and it stays out; the upper hand keeps its two",
          sorted(lower or []) == nine[1:-1] and sorted(upper or []) == [72, 76], "lower %s, upper %s" % (lower, upper))
