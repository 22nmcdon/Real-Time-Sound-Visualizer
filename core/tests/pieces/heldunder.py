"""Keys held under a fast overlapping arpeggio, in Dyad (10 Dec, the owner's, on
Harmonic tone as loaded, after fromsilence.py's fix): "I held two notes in the
bottom (G3 and D3) then I quickly switched between notes in the top (D4, F#4,
B4 and A4, playing arpeggios but very fast). That caused more clicking."

Dyad plays the two most recent keys (keyboard.h, midiPair). Over held keys, a
top key struck before the last is let go makes the pair the last key and the
new one, so the old upper note becomes the new lower note, and letting the
last go makes it the held D3 and the new key again: the lower note leaps
about an octave twice a note. The leaps were crossfaded (clicks.py), but
whether the right's leaving note had been an upper note, heard in the heard
dyad's upper slots, was asked of its ratio to the new lower note
(`oldUpper_ = oldRatio_ != 1`). When the old upper note is the new lower note
that ratio is 1, so the upper slots dropped it in one sample, at full level.
Only where the rounding of the two pitches made it exactly 1, which is why
not every note did: of the owner's four keys, F#4 struck over D4, an octave
over D3; of a chromatic line over D3, D#4 over D4 alone, and over D2 none
(the heard pair repeats each in the Delay, which reads as more). Not the fold: at Picture nought it is still there, half as
loud. Now it is asked of the old dyad (`was != 1`).

The fixtures: the owner's passage - G3 and D3 held, then D4, F#4, B4, A4
round and round - at 8 to 20 notes a second, detached (0.9 of a step),
legato (1.0) and overlapping (1.2), at a player's velocities; and a chromatic
line over two octaves overlapping over D3 and G3, over D3 alone and over D2
and A2. Read three ways, as fromsilence.py reads them: the voice alone, before
the limiter and heard. Counted by clicks.py's measure above 15 kHz. The null
is the core with only this fix taken out, which clicks on every overlapping
passage over D3 at every tap, on the voice only where the old upper note is the new
lower note, and on no detached or legato one, where the pair never takes the
last key as its lower note. Mono and Poly never take this path and read the
same with the fix as without it, to the bit, as do Dyad's detached and legato
passages.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from pieces.clicks import PLAYED, broken, clicks
from pieces.fromsilence import render
from pieces.headroom import bank

RATE = 48000
UNFIX = [("generator.h", "oldUpper_ = was != 1;", "oldUpper_ = oldRatio_ != 1;")]
UNDER = (55, 50)            # G3, then D3, held
TOP = (62, 66, 71, 69)      # D4, F#4, B4, A4
SPEEDS = (8, 12, 16, 20)    # notes a second
LEGATOS = (0.9, 1.0, 1.2)   # of a step: detached, legato, overlapping


def arpeggio(keys, nps, legato, under=UNDER, start=0.2, hold=0.4):
    """`under` struck and held, then `keys` in turn at `nps` notes a second, each held `legato` of a step,
    at a player's velocities; all let go at the end. Returns (events, end, the top notes' onsets)."""
    ev = [(start + 0.03 * j, [0x90, k, 90 - 6 * j]) for j, k in enumerate(under)]
    step, t0 = 1 / nps, start + hold
    ons = []
    for i, k in enumerate(keys):
        t = t0 + i * step
        ons.append((t, k))
        ev += [(t, [0x90, k, PLAYED[i % len(PLAYED)]]), (t + step * legato, [0x80, k, 0])]
    stop = t0 + len(keys) * step + 0.3
    ev += [(stop, [0x80, k, 0]) for k in under]
    ev.sort(key=lambda e: (e[0], e[1][0] == 0x90))
    return ev, stop + 0.6, ons


def owner(nps, legato):
    return arpeggio([TOP[i % len(TOP)] for i in range(int(nps * 2.5))], nps, legato)


LINE = list(range(51, 75))  # D#3 to D5
LINES = (("over D3 and G3", UNDER), ("over D3", (50,)), ("over D2 and A2", (45, 38)))


def passages():
    out = [("owner %d/s legato %.1f" % (s, l), owner(s, l), l > 1) for s in SPEEDS for l in LEGATOS]
    out += [("line " + name, arpeggio(LINE, 12, 1.2, under), True) for name, under in LINES]
    return out


def _read(job):
    """Per tap (the voice alone, before the limiter, heard): the clicks, and the heard pair's samples."""
    exe, setup, version, name = job
    ev, end, _ = dict((p[0], p[1]) for p in passages())[name]
    heard, pre = render(exe, setup, version, ev, end)
    _, alone = render(exe, dict(setup, rack="pl1"), version, ev, end)
    return {tap: clicks(x, RATE, events=ev) for tap, x in (("voice", alone), ("prelimit", pre), ("heard", heard))}, heard


def read(jobs):
    with ProcessPoolExecutor(max(1, min(4, os.cpu_count() or 1))) as pool:
        return list(pool.map(_read, jobs))


TAPS = ("voice", "prelimit", "heard")


def run(kit):
    check, null = kit.check, kit.null
    sounds, version = bank()
    ht = dict(sounds)["Harmonic tone"]
    exe = kit.build("render_cpp")
    unfixed = broken(kit, "heldunder", UNFIX)
    ps = passages()

    # The passage is what the owner played: D3 and G3 sounding under every top note.
    ev, end, ons = owner(12, 1.2)
    _, pre = render(exe, dict(ht, rack="pl1"), version, ev, end)
    held = min(float(np.abs(pre[int(t * RATE) - 240:int(t * RATE)]).max()) for t, _ in ons)
    check("the owner's passage: the held keys sounding before every top note (the voice alone over 0.01 in the 5 ms before)",
          held > 0.01, "at least %.3f" % held)

    jobs = [(e, ht, version, p[0]) for e in (unfixed, exe) for p in ps]
    got = read(jobs)
    k = len(ps)
    table = {(side, p[0]): got[i + (k if side == "with" else 0)] for side in ("without", "with") for i, p in enumerate(ps)}
    n = lambda side, name, tap: len(table[side, name][0][tap])
    say = lambda side, names, tap: sum(n(side, x, tap) for x in names)
    over = [p[0] for p in ps if p[2] and p[0] != "line over D2 and A2"]
    apart = [p[0] for p in ps if not p[2]]

    # Without the fix, the owner's ear: every overlapping passage clicks, at every tap; detached and legato do not.
    null("without the fix, Harmonic tone in Dyad clicks on every overlapping passage at every tap (%d passages: %s)" % (
         len(over), "; ".join("%s %d" % (tap, say("without", over, tap)) for tap in TAPS)),
         all(n("without", p, tap) > 0 for p in over for tap in TAPS),
         ", ".join("%s %d" % (p, n("without", p, "heard")) for p in over))
    check("and on no detached or legato one, where the last key never becomes the lower note, with the fix or without it",
          all(n(side, p, tap) == 0 for side in ("without", "with") for p in apart for tap in TAPS),
          "; ".join("%s %s %d" % (side, tap, say(side, apart, tap)) for side in ("without", "with") for tap in TAPS))
    # On the voice, without the fix, each click is a top note's onset where the last key, which becomes the
    # lower note, was an upper note an octave over the held D3: the old upper note becoming the new lower one.
    # (Heard, the Delay repeats each 375 ms on, which can land near another key's onset: C5's, on the line.)
    for name in over:
        _, _, ons = dict((p[0], p[1]) for p in ps)[name]
        at = [t for _, t, _ in table["without", name][0]["voice"]]
        near = [min(ons, key=lambda o: abs(o[0] - t)) for t in at]
        ok = all(abs(o[0] - t) < 0.0015 for o, t in zip(near, at))
        if not ok: break
    check("and on the voice each is at a top note's onset, within 1.5 ms", ok, " ".join("%.4f" % t for t in at))
    struck = sorted(set(o[1] for p in over for o in [min(dict((q[0], q[1]) for q in ps)[p][2], key=lambda o: abs(o[0] - t))
                                                     for _, t, _ in table["without", p][0]["voice"]]))
    check("and of the owner's four keys only F#4 (66), struck over D4, an octave over D3; of the line D#4 (63) alone, over D4",
          struck == [63, 66], str(struck))
    check("and over D2 and A2 the line does not click at all, with or without the fix (the rounding), and is the same to the bit",
          all(n(side, "line over D2 and A2", tap) == 0 for side in ("without", "with") for tap in TAPS)
          and np.array_equal(table["without", "line over D2 and A2"][1], table["with", "line over D2 and A2"][1]))

    # With it: none, at any tap, on any passage.
    check("with it, Harmonic tone in Dyad clicks on none of the %d passages at any tap: %s" % (
          len(ps), "; ".join("%s %d" % (tap, say("with", [p[0] for p in ps], tap)) for tap in TAPS)),
          all(n("with", p[0], tap) == 0 for p in ps for tap in TAPS))
    # And at Picture nought, where nothing folds: the step was in the wave, not made by the fold.
    pic0 = [(e, dict(ht, pictureAmount=0), version, "owner 12/s legato 1.2") for e in (unfixed, exe)]
    (w0, _), (w1, _) = read(pic0)
    null("at Picture nought too, without the fix, on the voice alone", len(w0["voice"]) > 0, "%d" % len(w0["voice"]))
    check("and with it none there", all(len(w1[tap]) == 0 for tap in TAPS), str({t: len(w1[t]) for t in TAPS}))

    # The fix acts only where the dyad's lower note was its upper: Dyad's detached and legato passages, and
    # Mono and Poly on every passage, are the same to the bit with it as without it.
    same = all(np.array_equal(table["without", p][1], table["with", p][1]) for p in apart)
    check("Dyad's detached and legato passages: the same with the fix as without it, to the bit", same)
    moved = [p for p in over if not np.array_equal(table["without", p][1], table["with", p][1])]
    null("which the overlapping ones are not", len(moved) == len(over), "%d of %d moved" % (len(moved), len(over)))
    some = [p[0] for p in ps if p[0] in ("owner 12/s legato 1.2", "owner 20/s legato 1.2", "line over D3 and G3")]
    for mode in ("mono", "poly"):
        got = read([(e, dict(ht, midiMode=mode), version, p) for e in (unfixed, exe) for p in some])
        h = len(some)
        check("%s: the same with the fix as without it, to the bit, on %d overlapping passages" % (mode.title(), h),
              all(np.array_equal(got[i][1], got[h + i][1]) for i in range(h)))
        if mode == "mono":
            check("and Mono clicks on none of them", all(len(got[h + i][0][tap]) == 0 for i in range(h) for tap in TAPS))
