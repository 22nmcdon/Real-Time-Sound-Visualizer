"""The arpeggio on a host's beat (16 Dec, the owner's decision).

While a host's transport plays, the arpeggio's steps land on the host's grid
of note values, at the sample each line falls on, so every playback and
bounce of a region plays the same steps (web/docs/decisions/loop-rule.md);
stopped, or with no host, it runs free on the audio clock as before
(keyboard.h's setBeat). The chord's first step still plays when it has
gathered, 25 ms after the first key; the next is the first line at least half
a step after it.

Played on the instrument whole through instrument_cpp's `host`, a stand-in
playhead carried on block by block, each note-on the arpeggio sends read at
its sample and turned into the host's position:

- at 120 and then at 90, every step after the first on a quaver line, to the
  sample (never before it), and a quaver of the tempo in force apart;
- the song position jumped to an off-grid place: the next step on the new
  position's next line, nothing played at the jump; jumped onto a line (a
  loop back to the bar), a step there at once;
- the transport stopped mid-run: the steps carry on, a quaver of the
  slider's tempo apart, with neither a gap nor a burst;
- the null, the same performance with no host: the steps are a quaver apart
  from the chord, which here is not on the grid. The old build (before 16
  Dec, PIECES_INCLUDE) is the other: it never reads the host's position.
"""
import json

from pieces.pulse import setup_code

RATE, B = 48000, 256
C, E, G = 60, 64, 67


def run(kit):
    check, null = kit.check, kit.null
    code = setup_code({"midiMode": "poly", "arpMode": "up", "arpRate": "1/8", "arpOctaves": 1, "bpm": 120})

    def play(events, blocks=600, hosted=True, start=(120.0, 0.0)):
        """`events` by block: ("tempo", bpm) | ("jump", ppq) | ("stop",). The note-ons, as (block, sample,
        the host's position at that sample or None with no host or stopped)."""
        bpm, ppq, playing = start[0], start[1], hosted
        lines = [["make", RATE, B, code]] + ([["host", bpm, ppq, True]] if hosted else [["host"]])
        where = []
        for k in range(blocks):
            for e in events.get(k, []):
                if e[0] == "keys": lines += [["midi", 0x90, n, 100] for n in (C, E, G)]
                elif e[0] == "tempo": bpm = e[1]; lines.append(["host", bpm, ppq, True])
                elif e[0] == "jump": ppq = e[1]; lines.append(["host", bpm, ppq, True])
                elif e[0] == "stop": playing = False; lines.append(["host", bpm, ppq, False])
            lines.append(["block", B, 100000])
            where.append((ppq, bpm, playing and hosted))
            if playing and hosted: ppq += B / RATE * bpm / 60
        out = kit.instrument(lines)
        ons, k = [], -1
        for i, l in enumerate(out):
            if l.startswith("block"): k += 1
            elif l.startswith("out "):
                msgs = [m.split() for m in l[4:].split(";") if m.split()]
                at = out[i + 1].split()[1:] if i + 1 < len(out) and out[i + 1].startswith("outat") else ["0"] * len(msgs)
                for m, s in zip(msgs, at):
                    if int(m[0]) == 0x90 and int(m[2]) > 0:
                        p0, bp, on = where[k]
                        ons.append((k, int(s), p0 + int(s) / RATE * bp / 60 if on else None))
        return ons

    # On a quaver line to the sample: the first sample on or after it, never early (a line between samples
    # plays at the next, up to a sample late in the host's beats at 120, the faster of the two tempos here).
    sample = 120 / 60 / RATE
    on_line = lambda p, step=0.5: -1e-9 <= p - step * round(p / step) <= sample + 1e-12 or abs(p / step - round(p / step)) < 1e-9

    # --- two tempos ---
    ons = play({40: [("keys",)], 300: [("tempo", 90)]})
    first, rest = ons[0], ons[1:]
    check("the chord's first step at its gathering, 25 ms after the keys, wherever that falls",
          abs((first[0] * B + first[1]) / RATE - (40 * B / RATE + 0.025)) < 1 / RATE, "%.4f s" % ((first[0] * B + first[1]) / RATE))
    check("on a host at 120 and then 90, every later step on a quaver line of the host's bar, to the sample",
          len(rest) >= 8 and all(on_line(p) for _, _, p in rest), str([round(p, 6) for _, _, p in rest]))
    gaps = [b[2] - a[2] for a, b in zip(rest, rest[1:])]
    check("and a quaver apart in the host's beats at either tempo, so 250 ms at 120 and 333 at 90", all(abs(g - 0.5) <= sample + 1e-12 for g in gaps),
          str([round(g, 4) for g in gaps]))
    check("the line just after the first step, closer than half a step, is skipped rather than flammed",
          rest[0][2] - first[2] >= 0.25, "%.4f then %.4f" % (first[2], rest[0][2]))

    # --- jumps ---
    off = play({40: [("keys",)], 200: [("jump", 64.25)]})
    after = [p for k, _, p in off if k >= 200]
    check("the song position jumped to beat 64.25: nothing played at the jump, the next step on the new position's next line",
          after and -1e-9 <= after[0] - 64.5 <= sample + 1e-12 and all(on_line(p) for p in after), str([round(p, 4) for p in after[:4]]))
    loop = play({40: [("keys",)], 200: [("jump", 64.0)]})
    after = [p for k, _, p in loop if k >= 200]
    check("jumped onto a line, as a loop back to its bar does: a step there at once",
          after and -1e-9 <= after[0] - 64.0 <= sample + 1e-12 and all(on_line(p) for p in after), str([round(p, 4) for p in after[:4]]))

    # --- stopped ---
    stop = play({40: [("keys",)], 200: [("stop",)]})
    t = [(k * B + s) / RATE for k, s, _ in stop]
    later = [b - a for a, b in zip(t, t[1:]) if a >= 200 * B / RATE - 0.3]
    check("the transport stopped mid-run: the steps carry on free, a quaver of the slider's 120 apart, no gap and no burst",
          len(later) >= 4 and all(0.125 - 1e-3 <= g <= 0.25 + 1e-3 for g in later[:1]) and all(abs(g - 0.25) < 0.003 for g in later[1:]),
          str([round(g, 4) for g in later[:6]]))

    # --- the null: no host ---
    free = play({40: [("keys",)]}, hosted=False)
    ft = [(k * B + s) / RATE for k, s, _ in free]
    # Free, a step lands on the instrument's step of 128 frames on or after its time: a quaver from the chord to 2.7 ms.
    apart = [b - a for a, b in zip(ft, ft[1:])]
    lines = sum(abs(x * 2 - round(x * 2)) < 1e-4 for x in ft[1:])
    null("with no host the steps are a quaver from the chord, to a step of the instrument's, and off the grid a host would give",
         len(apart) >= 8 and all(abs(g - 0.25) < 0.003 for g in apart) and lines == 0, str([round(x, 4) for x in ft[:5]]))
