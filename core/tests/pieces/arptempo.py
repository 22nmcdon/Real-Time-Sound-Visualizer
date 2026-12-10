"""The arpeggiator's steps when the tempo or the step changes mid-run (10 Dec,
the review's A1).

Until then the steps were counted from the first key at the tempo in force:
`floor((now - start) / step)`. A tempo halved after a while put the next step
as far ahead as the run had gone - the review held a chord at 120, dropped
the tempo to 66, and heard the next step 7.4 s later - and a tempo raised
played a step at once, early, the count having jumped past where it stood.
Now the arpeggio's place is rebased where it stands when either changes
(keyboard.h's arpPos), as the clock rebases its bar.

What is checked, each with the old build as the null it was seen red on
(PIECES_INCLUDE at a copy of core/include from before the fix) and a literal
beside it here:

- the tempo halved after ten seconds: the next step within one new step;
- the tempo raised: no step sooner than the new step after the one before,
  and none later than the old;
- the step's length changed, shorter and longer, the same two;
- on the instrument whole, under a MIDI clock with a millisecond and a half of
  jitter on every tick: the steps a quaver apart to within the clock's own
  wobble and a block, and the clock slowed from 120 to 66 mid-run, the gap
  across the change no longer than the longer step and a block.
"""
import random

from pieces.pulse import setup_code
from pieces.arp import parse, voices, arp_state

C, E, G = 60, 64, 67
TICK = 5   # ms between the frames' ticks here


def run(kit):
    check, null = kit.check, kit.null

    def steps_at(cmds_after, first_bpm=120, first_rate="1/8", until=20000, change_at=10000):
        """A chord held from nought, ticked every TICK ms; `cmds_after` sent at
        `change_at`. The times (ms from the first key) at which the step count rose."""
        cmds = ["mode poly", "bpm %r" % first_bpm, "arp up %s 1" % first_rate] + ["on %d 100" % k for k in (C, E, G)]
        for t in range(0, until + 1, TICK):
            if t == change_at: cmds += list(cmds_after)
            cmds += ["at %r" % t, "tick"]
        rows = parse(kit.run("keyboard_cpp", "run\n" + "\n".join(cmds) + "\nend"))
        # A row a command, in order: each step's time is the last `at` before the tick that took it.
        times, last, t = [], 0.0, 0.0
        for line, r in zip(cmds[3 + 3:], rows[3 + 3:]):
            w = line.split()
            if w[0] == "at": t = float(w[1])
            s = arp_state(r[2])["steps"]
            if s > last: times.append(t); last = s
        return times

    def gaps(times, after):
        """The gaps between steps, the first being the one across `after`."""
        i = next((k for k, t in enumerate(times) if t > after), None)
        if i is None: return [float("inf")]  # no step at all after the change: a stall longer than the run
        return [b - a for a, b in zip(times[i - 1:], times[i:])]

    quaver = lambda bpm: 0.5 * 60000 / bpm

    # --- the tempo halved (the review's 120 to 66) ---
    slow = steps_at(["bpm 66"])
    across = gaps(slow, 10000)
    want = quaver(66)
    check("the tempo dropped from 120 to 66 after ten seconds: the next step within one new step (%.0f ms) and a tick" % want,
          across[0] <= want + TICK and all(abs(g - want) <= TICK for g in across[1:6]),
          "across the change %.0f ms, then %s" % (across[0], [round(g) for g in across[1:6]]))
    null("the review's gap, 7.4 s, is not within one step", not (7400 <= want + TICK))

    # --- the tempo raised ---
    fast = steps_at(["bpm 120"], first_bpm=66)
    across = gaps(fast, 10000)
    lo, hi = quaver(120), quaver(66)
    check("the tempo raised from 66 to 120: the step across the change between the new step and the old (%.0f to %.0f ms), "
          "none sooner - no step played at once - and a quaver at 120 after" % (lo, hi),
          lo - TICK <= across[0] <= hi + TICK and all(abs(g - lo) <= TICK for g in across[1:6]),
          "across %.0f ms, then %s" % (across[0], [round(g) for g in across[1:6]]))
    null("a step played at once, a tick after the one before, is sooner than the new step", not (lo - TICK <= TICK))

    # --- the step's length changed ---
    for name, first, then in (("shorter, a quaver to a semiquaver", "1/8", "1/16"), ("longer, a semiquaver to a crotchet", "1/16", "1/4")):
        beats = {"1/4": 1, "1/8": 0.5, "1/16": 0.25}
        old, new = beats[first] * 500, beats[then] * 500
        times = steps_at(["rate " + then], first_rate=first)
        across = gaps(times, 10000)
        a, b = min(old, new), max(old, new)
        check("the step made %s at 120 mid-run: across the change between the two lengths, then the new length" % name,
              a - TICK <= across[0] <= b + TICK and all(abs(g - new) <= TICK for g in across[1:6]),
              "across %.0f ms, then %s" % (across[0], [round(g) for g in across[1:6]]))
    same = steps_at(["rate 1/8"])
    check("and the rate set to the one it has moves nothing: a quaver at 120 throughout",
          all(abs(g - 250) <= TICK for g in gaps(same, 10000)[:8]), str([round(g) for g in gaps(same, 10000)[:8]]))

    # --- under a MIDI clock with jitter, on the instrument whole ---
    rate, block = 48000, 128
    block_ms = 1000.0 * block / rate
    code = setup_code({"midiMode": "poly", "arpMode": "up", "arpRate": "1/8", "arpOctaves": 1, "bpm": 120})

    def clocked(change_at_s, to_bpm, seconds=16, seed=7):
        rnd = random.Random(seed)
        ticks, t, bpm = [], 0.0, 120.0
        while t < seconds * 1000:
            ticks.append(t + rnd.uniform(-1.5, 1.5))
            if t >= change_at_s * 1000: bpm = to_bpm
            t += 60000.0 / bpm / 24
        lines = [["make", rate, block, code]]
        k, blocks = 0, int(seconds * 1000 / block_ms)
        for b in range(blocks):
            while k < len(ticks) and ticks[k] < (b + 1) * block_ms:
                lines.append(["midi", 0xF8]); k += 1
            if b == int(1000 / block_ms):  # the chord a second in, once the clock has a tempo
                lines += [["midi", 0x90, C, 100], ["midi", 0x90, E, 100], ["midi", 0x90, G, 100]]
            lines.append(["block", block, 100000])
        out = kit.instrument(lines)
        ons, b = [], -1
        for l in out:
            if l.startswith("block"): b += 1
            elif l.startswith("out "):
                for m in l[4:].split(";"):
                    v = [int(x) for x in m.split()]
                    if v and v[0] == 0x90: ons.append(b * block_ms)
        return ons

    steady = clocked(100, 120)
    g = [b - a for a, b in zip(steady, steady[1:])]
    check("under a MIDI clock at 120 with 1.5 ms of jitter on every tick, the steps a quaver apart to within 5 ms and a block",
          len(g) > 40 and all(abs(x - 250) <= 5 + block_ms for x in g), "%d gaps, %.1f to %.1f ms" % (len(g), min(g), max(g)))
    slowed = clocked(8, 66)
    g = [b - a for a, b in zip(slowed, slowed[1:])]
    worst = max(g)
    check("and the clock slowed to 66 mid-run: no gap longer than the new step (%.0f ms) and a block - the steps follow the "
          "clock's tempo as it settles over its two dozen ticks, rather than stalling" % quaver(66),
          len(g) > 30 and worst <= quaver(66) + 2 * block_ms and min(g) >= 250 - 5 - block_ms,
          "%d gaps, %.1f to %.1f ms" % (len(g), min(g), worst))
    null("a stall of a second is longer than that", not (1000 <= quaver(66) + 2 * block_ms))
