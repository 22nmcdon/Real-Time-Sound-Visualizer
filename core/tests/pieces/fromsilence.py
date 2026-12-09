"""A note from silence in Dyad and Mono, through the fold the Picture pushes
(9 Dec, the owner's, on Harmonic tone as loaded, on the testing site at
5778478): "every note struck after any gap clicks; in a really fast run only
the first note clicks". Poly: no click. Picture amount nought: no click.
Strike nought or the Swell off: no change. The Delay repeats it, so it is in
the voice before the rack, not the output clamp after it (web/README.md's
known limitation, 25 Nov).

clicks.py and strikeover.py play fast passages, where a note nearly always
takes over a sounding one; neither had a note struck after its last had
finished releasing, which is the only place this happened. Since 2 Dec a note
from silence starts its phase at nought (Generator::reswing, lonenote.py),
but Dyad's and Mono's shapers run on through the silence - they come before
the amp envelope - with the old phase in their history. Beginning the phase
again stepped the wave going into them, and the step came out the shaper's
latency later, 31 samples (about 0.65 ms at 48 kHz), when the envelope had
already opened, where Glow's push on the fold (a gain of about eight near
nought) made it a click. A Poly voice is born with its shaper run over its
own past (voices.h, 24 Nov), so Poly never did it; at Picture nought nothing
pushes the fold and Harmonic tone has no shaper at all. Now Dyad's and
Mono's shapers, drawn and heard, are run over the new wave's past at the
first sample after a reswing (runOverPast, the one Poly's uses).

The fixtures: notes of 300 ms with 300 ms gaps over four octaves at a
player's velocities, and fast runs (sixteenths at 240 bpm) with a gap between
them, where only each run's first note starts from silence. Read three ways:
the voice alone (the rack emptied to its Plane, which does nothing at
Harmonic tone's settings), before the limiter (`record prelimit`) and as
heard. Counted by clicks.py's measure above 15 kHz (a burst eight times its
80 ms, fast and broadband given the notes), and held by strikeover.py's
both-ways measure to Poly's own figure on the same passage. Each with its
null: the core with only this fix taken out counts the clicks in Dyad and
Mono, and none in Poly or at Picture nought, which is the owner's ear.
"""
import json, os, subprocess
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from pieces.clicks import PLAYED, broken, clicks
from pieces.headroom import bank, code
from pieces.kit import BUILD
from pieces.strikeover import FLOOR, both_ways, isolated

RATE = 48000
UNFIX = [("generator.h", "    pastDue_ = true;\n", "")]


def gapped(on=0.3, gap=0.3, start=0.2):
    """Single notes, each struck after the last has released (Harmonic tone's release is 180 ms), over four octaves."""
    keys = [36, 43, 48, 55, 60, 64, 67, 72, 76, 79, 84]
    ev, t = [], start
    for i, k in enumerate(keys):
        ev += [(t, [0x90, k, PLAYED[i % len(PLAYED)]]), (t + on, [0x80, k, 0])]
        t += on + gap
    return ev, t + 0.6


def runs(bpm=240, n=6, gap=0.6, start=0.2):
    """Fast lines of n sixteenths, legato, with a gap after each: only each line's first note is from silence."""
    step = 60 / bpm / 4
    lines = [[60, 62, 64, 65, 67, 65], [48, 52, 55, 60, 55, 52], [72, 71, 69, 67, 65, 64]]
    ev, t, firsts = [], start, []
    for j, line in enumerate(lines):
        firsts.append(t)
        for i, k in enumerate(line[:n]):
            ev += [(t, [0x90, k, PLAYED[(i + j) % len(PLAYED)]]), (t + step, [0x80, k, 0])]
            t += step
        t += gap
    ev.sort(key=lambda e: (e[0], e[1][0] == 0x90))
    return ev, t + 0.6, firsts


def render(exe, setup, version, events, end):
    """(heard, prelimit), each frames x 2."""
    tag = "%d-%d" % (os.getpid(), abs(hash((exe, str(sorted(setup.items())), str(events)))) % 10**9)
    paths = {w: os.path.join(BUILD, "fromsilence-%s.%s" % (tag, w)) for w in ("heard", "prelimit")}
    script = os.path.join(BUILD, "fromsilence-%s.txt" % tag)
    lines = [["make", RATE, code(setup, version)]] + [["record", w, p] for w, p in paths.items()]
    for t, m in events: lines += [["to", t], ["midi", *m]]
    lines += [["to", end]] + [["record", w] for w in paths]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    out = tuple(np.fromfile(paths[w], dtype=np.float32).reshape(-1, 2) for w in ("heard", "prelimit"))
    for p in list(paths.values()) + [script]: os.remove(p)
    return out


def _read(job):
    """For one passage: per tap (the voice alone, before the limiter, heard) the clicks above 15 kHz,
    the loudest isolated moment on the both-ways measure and the loudest moment of any kind."""
    exe, setup, version, which = job
    ev, end = gapped() if which == "gapped" else runs()[:2]
    heard, pre = render(exe, setup, version, ev, end)
    _, alone = render(exe, dict(setup, rack="pl1"), version, ev, end)
    out = {}
    for tap, x in (("voice", alone), ("prelimit", pre), ("heard", heard)):
        c = clicks(x, RATE, events=ev)
        F = P = 0.0
        for ch in (0, 1):
            b = both_ways(x[:, ch], RATE)
            P = max(P, float(b.max()))
            F = max([F] + [a for _, a in isolated(b, RATE)])
        out[tap] = (c, F, P)
    return out


def read(jobs):
    with ProcessPoolExecutor(max(1, min(4, os.cpu_count() or 1))) as pool:
        return list(pool.map(_read, jobs))


TAPS = ("voice", "prelimit", "heard")
BY = 1.25  # how much louder than Poly's loudest moment Dyad's or Mono's may be, on the same passage
PASSAGES = ("gapped", "runs")


def run(kit):
    check, null = kit.check, kit.null
    sounds, version = bank()
    ht = dict(sounds)["Harmonic tone"]
    exe = kit.build("render_cpp")
    unfixed = broken(kit, "fromsilence", UNFIX)

    # The passages are what they say: every gapped note struck after the last has gone quiet (the
    # voice alone reads silence just before each), and in the runs only each line's first.
    ev, end = gapped()
    _, pre = render(exe, dict(ht, rack="pl1"), version, ev, end)
    ons = [t for t, m in ev if m[0] == 0x90]
    quiet = [float(np.abs(pre[int((t - 0.005) * RATE):int(t * RATE)]).max()) for t in ons]
    check("the gapped passage: each of its %d notes struck from silence (the voice alone under 1e-6 in the 5 ms before)" % len(ons),
          max(quiet) < 1e-6, " ".join("%.1e" % q for q in quiet))
    ev, end, firsts = runs()
    _, pre = render(exe, dict(ht, rack="pl1"), version, ev, end)
    ons = [t for t, m in ev if m[0] == 0x90]
    before = {round(t, 4): float(np.abs(pre[int((t - 0.005) * RATE):int(t * RATE)]).max()) for t in ons}
    first = [before[round(t, 4)] for t in firsts]
    rest = [v for t, v in before.items() if all(abs(t - f) > 1e-3 for f in firsts)]
    check("and the runs: each line's first note from silence, every other over a sounding one",
          max(first) < 1e-6 and min(rest) > 1e-3, "first %s; the rest at least %.4f" % (first, min(rest)))

    modes = [("Dyad", dict(ht)), ("Mono", dict(ht, midiMode="mono")), ("Poly", dict(ht, midiMode="poly")),
             ("Dyad at Picture nought", dict(ht, pictureAmount=0)), ("Mono at Picture nought", dict(ht, midiMode="mono", pictureAmount=0))]
    jobs = [(e, s, version, p) for e in (unfixed, exe) for _, s in modes for p in PASSAGES]
    got = read(jobs)
    k = len(modes) * len(PASSAGES)
    table = {}
    for side, part in (("without", got[:k]), ("with", got[k:])):
        for j, (name, _) in enumerate(modes):
            for q, p in enumerate(PASSAGES):
                table[side, name, p] = part[j * len(PASSAGES) + q]
    n = lambda side, name, p, tap: len(table[side, name, p][tap][0])
    say = lambda side, name, tap: ", ".join("%s %d" % (p, n(side, name, p, tap)) for p in PASSAGES)

    # The owner's ear, on the core without this fix: Dyad and Mono click at every tap, Poly and Picture nought at none.
    for name in ("Dyad", "Mono"):
        null("without the fix, Harmonic tone in %s clicks on notes from silence, at every tap: %s" % (
             name, "; ".join("%s %s" % (tap, say("without", name, tap)) for tap in TAPS)),
             all(n("without", name, p, tap) > 0 for p in PASSAGES for tap in TAPS))
    for name in ("Poly", "Dyad at Picture nought", "Mono at Picture nought"):
        check("and in %s, as the owner hears, not at any tap, with the fix or without it" % name,
              all(n(side, name, p, tap) == 0 for side in ("without", "with") for p in PASSAGES for tap in TAPS),
              "; ".join("%s %s %s" % (side, tap, say(side, name, tap)) for side in ("without", "with") for tap in TAPS))
    # In the runs, without the fix, the voice's clicks are each line's first note's, 31 samples on (the
    # shaper's latency), and no other note's. After the rack the Delay repeats them 375 ms on, as the
    # owner heard, so this reads the voice alone.
    _, _, firsts = runs()
    at = [t for _, t, _ in table["without", "Dyad", "runs"]["voice"][0]]
    late = lambda t: min(abs(t - f - 31 / RATE) for f in firsts)
    check("and in the runs the voice's clicks are each line's first note's, at the shaper's latency after it",
          at and max(late(t) for t in at) < 0.0015, " ".join("%.3f" % t for t in at))

    # With it: none in Dyad or Mono at any tap, and nothing louder than Poly's own figure on the same passage
    # (strikeover.py's rule) after the rack - before it, from silence, the both-ways measure has nothing before
    # each onset to predict from, and reads the click at 0.0008 without the fix, under its floor. By a quarter
    # (BY), as clicks.py's low band holds the bank to Poly: the loudest moment on the gapped passage in either
    # mode is the top note's own onset (key 84, over the Delay's tail), which Dyad reads 0.0105 on its right
    # and Poly 0.0103 on its right, Poly's lone note being turned the other way.
    after = ("prelimit", "heard")
    for name in ("Dyad", "Mono"):
        check("with it, Harmonic tone in %s clicks on no note from silence at any tap: %s" % (
              name, "; ".join("%s %s" % (tap, say("with", name, tap)) for tap in TAPS)),
              all(n("with", name, p, tap) == 0 for p in PASSAGES for tap in TAPS))
        for p in PASSAGES:
            rows = [(tap, table["with", name, p][tap][1], table["with", "Poly", p][tap][2]) for tap in after]
            rows0 = [(tap, table["without", name, p][tap][1], table["without", "Poly", p][tap][2]) for tap in after]
            check("and on the %s passage, before the limiter and heard, no moment louder than Poly's loudest by a quarter" % p,
                  all(f <= max(FLOOR, BY * q) for _, f, q in rows), "; ".join("%s %.4f, Poly %.4f" % r for r in rows))
            null("which without the fix it was, at both", all(f > max(FLOOR, BY * q) for _, f, q in rows0),
                 "; ".join("%s %.4f, Poly %.4f" % r for r in rows0))

    # Mono and Dyad play a lone note the same, so their readings agree to the bit; and Poly's are the
    # fix's own reference, untouched by it (the fix acts only where the phase begins again, which Poly never does).
    same = all(table["with", "Dyad", p][tap][1] == table["with", "Mono", p][tap][1] for p in PASSAGES for tap in TAPS)
    check("a lone note in Dyad reads as in Mono, every passage and tap", same)
    untouched = all(table["with", "Poly", p][tap][2] == table["without", "Poly", p][tap][2] for p in PASSAGES for tap in TAPS)
    check("and Poly reads the same with the fix as without it", untouched)
