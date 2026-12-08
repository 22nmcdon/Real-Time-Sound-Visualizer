"""A new note on a voice still sounding, in Dyad and Mono, held to Poly's
figure (8 Dec, the owner's: "Round bass still makes a click, so does Harmonic
tone and probably others, once again still not on poly").

That came after 7 Dec's fix of the velocity's step (mseg.h, kVelocityGlideMs),
whose checks passed: clicks.py measures above 15 kHz and from 4 to 15 kHz, and
what was left is under 4 kHz or is not a burst of energy at all - a step in
the cutoff, a corner in the level, a pitch sliding through a fold. So this
measure is not a band. It asks of each sample whether the sound either side
of it explains it: an order-32 linear predictor fitted on the 40 ms before
predicts forward, one fitted on the 40 ms after predicts backward, and a
moment is a click where both miss (each error the largest within half a
millisecond, the smaller of the two). A note that starts beside another is
explained by what follows it; a step, a corner or a burst is explained by
neither. A click is such a moment standing eight times over the RMS of the
measure in the 40 ms around it (`isolated`). A Poly voice starts from nought
and the owner hears no click there, so the rule is the owner's own reference:
the loudest isolated moment Mono or Dyad makes on a passage is no louder than
the loudest moment of any kind Poly makes on the same passage (or FLOOR).

On the core as shipped (every fix below taken out, which renders 81fc882 to
the bit) Round bass reads 0.0084 to 0.0117 in Mono against Poly's 0.0016 to
0.0079, and Harmonic tone 0.0033 to 0.131 against 0.0049 to 0.0417; nine
of the bank's fourteen sounds fail. Six causes, each fixed in the core (the
page plays the core) and each with its null here, on the passage it is for:

- the filter envelope's attack of 0 ms, struck over a sounding voice, took
  the cutoff to its peak in one sample at the voice's full level, and the
  attack's start turned a falling level into a rising one in one sample
  (mseg.h, StrikeSmooth: what the envelope puts out carried into the strike
  over kStrikeMs, outside the envelope, so its own law is untouched);
- a new note further than an octave slid there in 2 ms through the fold
  (generator.h, kNoteLeapOctaves: crossfaded in beside the old as a change of
  interval is);
- and on that crossfade a keytracked cutoff jumped to the new note with the
  old one still at full in it (generator.h, the leap's `tracked` pitch), and
  the handover's straight line had a corner at each end (handCurve);
- a route's walk over a block had a corner at each end, which on the FM
  depth is heard where a new note's velocity or envelope moves it (generator.h,
  kHeldRoundMs) - the bark web/README.md left as a limitation on 7 Dec;
- the dyad's heard upper slots stopped 128 samples after their note, inside
  a resonant filter's ring (generator.h, kHeardRing);
- an LFO begun again on each note jumped from where it was (generator.h,
  lfoStrike) - Poly's sounding voices too.

Still a strike: Retrigger still bites, the filter's band rising over a
retriggered note where with it off it does not.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from pieces.clicks import broken, passage, render, PLAYED
from pieces.headroom import bank

FLOOR = 1e-3   # under this a moment is the measure's own noise on the plainest sound (the sine reads 0.0004)
ISOLATED = 8   # how many times the RMS of the measure around it a moment stands, to be a click


def _ar(seg, order):
    seg = seg * np.hanning(len(seg))
    f = np.fft.rfft(seg, 2 * len(seg))
    ac = np.fft.irfft(np.abs(f) ** 2)[:order + 1]
    if ac[0] <= 1e-14: return None
    ac[0] *= 1 + 1e-9
    return np.linalg.solve(ac[np.abs(np.subtract.outer(np.arange(order), np.arange(order)))], ac[1:order + 1])


def predicted(y, rate, order=32, blk_ms=5, win_ms=40):
    """The forward prediction error: each 5 ms block predicted from a fit on the 40 ms before it."""
    y = np.asarray(y, float)
    blk, w = int(blk_ms * rate / 1000), int(win_ms * rate / 1000)
    e = np.zeros(len(y))
    for s in range(w, len(y), blk):
        c = _ar(y[s - w:s], order)
        if c is None: continue
        hi = min(len(y), s + blk)
        e[s:hi] = np.convolve(y[s - order:hi], np.concatenate([[1], -c]))[order:hi - s + order]
    return e


def both_ways(y, rate):
    """What neither side explains: the forward and the backward error, each its largest within
    half a millisecond, the smaller of the two; nought over the first and last fit's width."""
    y = np.asarray(y, float)
    g = max(1, int(0.0005 * rate))
    from numpy.lib.stride_tricks import sliding_window_view as sw
    near = lambda e: sw(np.pad(np.abs(e), g, mode="edge"), 2 * g + 1).max(1)
    c = np.minimum(near(predicted(y, rate)), near(predicted(y[::-1], rate)[::-1]))
    edge = int(0.045 * rate)
    c[:edge] = 0; c[-edge:] = 0
    return c


def isolated(c, rate, ctx_ms=20, sep_ms=2):
    """Each moment standing ISOLATED times over the measure's RMS in the 40 ms around it (the 4 ms
    about it left out), as (seconds, size); the largest first, one per 4 ms."""
    n, s = int(ctx_ms * rate / 1000), int(sep_ms * rate / 1000)
    cs = np.concatenate([[0], np.cumsum(c * c)])
    taken = np.zeros(len(c), bool)
    out = []
    for i in np.argsort(-c):
        if c[i] <= 0 or len(out) > 100: break
        if taken[max(0, i - s):i + s].any(): continue
        lo, hi, a0, a1 = max(0, i - n), min(len(c), i + n), max(0, i - s), min(len(c), i + s)
        ref = np.sqrt(max(cs[hi] - cs[lo] - (cs[a1] - cs[a0]), 0) / max((hi - lo) - (a1 - a0), 1))
        taken[a0:a1] = True
        if c[i] > ISOLATED * ref: out.append((i / rate, float(c[i])))
    return out


def figures(x, rate=48000):
    """(F, P): the loudest isolated moment on either channel, and the loudest moment of any kind."""
    F = P = 0.0
    for ch in (0, 1):
        c = both_ways(x[:, ch], rate)
        P = max(P, float(c.max()))
        F = max([F] + [a for _, a in isolated(c, rate)])
    return F, P


def _one(job):
    exe, setup, version, run = job
    ev, end = passage(*run[:3], played=run[3])
    return figures(render(exe, setup, version, ev, end, 48000))


def measure(jobs):
    with ProcessPoolExecutor(max(1, min(4, os.cpu_count() or 1))) as pool:
        return list(pool.map(_one, jobs))


# The passages: a player's velocities, released then struck, legato, one key again, leaps, overlapping.
RUNS = [(180, 0.5, "line", True), (180, 1.0, "line", True), (240, 1.0, "same", True), (180, 1.0, "leaps", True),
        (180, 1.3, "line", True)]
MODES = ("mono", "dyad")


def held(exe, setup, version, runs=RUNS, modes=MODES, poly_exe=None):
    """Each passage in each mode against Poly's on the same passage: [(mode, run, F, P)]."""
    jobs = [(exe, dict(setup, midiMode=m), version, r) for m in modes for r in runs]
    jobs += [(poly_exe or exe, dict(setup, midiMode="poly"), version, r) for r in runs]
    got = measure(jobs)
    poly = got[len(modes) * len(runs):]
    return [(m, r, got[k * len(runs) + j][0], poly[j][1]) for k, m in enumerate(modes) for j, r in enumerate(runs)]


def over(rows):
    return [row for row in rows if row[2] > max(FLOOR, row[3])]


def say(rows):
    return "; ".join("%s %d %.1f %s: %.4f, Poly %.4f" % (m, r[0], r[1], r[2], f, p) for m, r, f, p in rows[:4])


# Each fix, taken out: the file, the text the fix is, and what stood there before it.
UNFIX = {
    "strike": [("generator.h", "    if (sounding && env_.starts() != was) envSmooth_.arm(rate_);\n"
                               "    if (sounding && fenv_.starts() != fwas) fenvSmooth_.arm(rate_);\n", ""),
               ("generator.h", "    envSmooth_.arm(rate_); fenvSmooth_.arm(rate_);\n", ""),
               ("voices.h", "      voice->envSmooth.arm(c.rate); voice->fenvSmooth.arm(c.rate);", "")],
    "leap": [("generator.h", "static constexpr double kNoteLeapOctaves = 1;", "static constexpr double kNoteLeapOctaves = 1e9;")],
    "leap's filter": [("generator.h", "            trackX_ = 0;\n", "            trackX_ = 1;\n")],
    "hand curve": [("generator.h", "static double handCurve(double x) { return x * x * (3 - 2 * x); }",
                    "static double handCurve(double x) { return x; }")],
    "held rounding": [("generator.h", "    heldRound_ = ramp > 0 && heldStarted_ ? poleFor(kHeldRoundMs, rate_) : 0;\n",
                       "    heldRound_ = 0;\n")],
    "heard ring": [("generator.h", "} else if (vxA_.filtering && std::fabs(h.vcf.ic1) + std::fabs(h.vcf.ic2) > kHeardRing) {",
                    "} else if (false) {")],
    "lfo ease": [("generator.h", "      if (k < lfoEase_.size()) lfoEase_[k].arm(rate_);\n", "")],
}


def band_rise(x, events, lo=800, hi=4000, rate=48000, late=0.006):
    """For each note struck after the first, the RMS of the left in lo..hi Hz over the 3 to 15 ms after
    it is heard (`late`, the instrument's latency) against the 10 ms before: the filter's bite."""
    y = x[:, 0].astype(float)
    spec = np.fft.rfft(y)
    f = np.fft.rfftfreq(len(y), 1 / rate)
    spec[(f < lo) | (f > hi)] = 0
    b = np.fft.irfft(spec, len(y))
    rms = lambda a, z: float(np.sqrt(np.mean(b[int(a * rate):int(z * rate)] ** 2)) + 1e-12)
    ons = sorted(t for t, m in events if m[0] == 0x90)[1:]
    return [rms(t + late + 0.003, t + late + 0.015) / rms(t + late - 0.010, t + late) for t in ons]


def run(kit):
    check, null = kit.check, kit.null
    sounds, version = bank()
    setups = dict(sounds)
    exe = kit.build("render_cpp")
    rate = 48000

    # --- the measure, both ways ---
    # The fixtures fade in and out along a smooth step, since a straight fade's corners are what it finds.
    t = np.arange(rate) / rate
    u = np.clip(np.minimum(t, t[::-1]) / 0.05, 0, 1)
    fade = u * u * (3 - 2 * u)
    sine = 0.3 * np.sin(2 * np.pi * 220 * t) * fade
    near = lambda found, when, w=0.002: [s for s in found if abs(s[0] - when) < w]
    stepped = sine.copy(); stepped[rate // 2:] += 0.002
    found = near(isolated(both_ways(stepped, rate), rate), 0.5)
    check("the measure finds a step of 0.002 in a 220 Hz sine, where it is", len(found) == 1 and found[0][1] > FLOOR, str(found))
    # A corner in the level: falling, then rising at 40 a second from 0.5 s - an attack begun over a release, as
    # Dyad's was - found where it turns; and the same turn begun along StrikeSmooth's step (kStrikeMs, 4 ms)
    # reads half of it at most. (Where the rise stops, 40 ms on, is a corner too, in both: Poly's attack has one.)
    g = np.minimum(np.where(t < 0.5, 0.3 + (0.5 - t), 0.3 + (t - 0.5) * 40), 1.9)
    w = np.clip((t - 0.5) / 0.004, 0, 1)
    gs = np.where(t < 0.5, g, 0.3 + (g - 0.3) * w * w * (3 - 2 * w))
    turned = near(isolated(both_ways(g * np.sin(2 * np.pi * 220 * t) * fade, rate), rate), 0.5, 0.005)
    smoothed = near(isolated(both_ways(gs * np.sin(2 * np.pi * 220 * t) * fade, rate), rate), 0.5, 0.005)
    check("and the corner where a falling level turns into a rising one, where it turns", len(turned) == 1, str(turned))
    check("and the same turn begun smoothly reads half of it at most there",
         turned and max([a for _, a in smoothed], default=0) <= turned[0][1] / 2, "%s against %s" % (smoothed, turned))
    bass = 0.3 * np.sin(2 * np.pi * 55 * t) * fade
    quiet = {hz: isolated(both_ways(y, rate), rate) for hz, y in ((220, sine), (55, bass))}
    check("and nothing at all in a clean sine at 220 Hz or at 55", not quiet[220] and not quiet[55], str(quiet))

    # --- the core as shipped: the owner's two fail, and on it the bank ---
    shipped = broken(kit, "strikeover-shipped", [e for edits in UNFIX.values() for e in edits])
    for name, mode in (("Round bass", "mono"), ("Round bass", "dyad"), ("Harmonic tone", "dyad"), ("Harmonic tone", "mono")):
        rows = held(shipped, setups[name], version, modes=(mode,))
        null("%s in %s on the core as shipped (every fix here taken out) is louder than Poly on the same passages" % (name, mode.title()),
             len(over(rows)) > 0, say(over(rows)))
        rows = held(exe, setups[name], version, modes=(mode,))
        check("and with them, %s in %s is no louder than Poly on any of %d passages" % (name, mode.title(), len(rows)),
              not over(rows), say(over(rows) or rows))

    # Harmonic tone's Picture moves its fold with the screen, which makes Poly's own figure loud and
    # chaotic, so on the core as shipped only its leaps stand over Poly's. With the fold held where the
    # Picture puts it (Picture nought, Fold 43, the 0.43 the 24 Nov docstring of clicks.py names), the
    # lines played detached, legato and on one key stand over it too - the attack begun over a release -
    # and with the fixes they read nothing.
    still = dict(setups["Harmonic tone"], pictureAmount=0, shpFold=43)
    rows = held(shipped, still, version, runs=RUNS[:3], modes=("mono",))
    null("Harmonic tone with its fold held still, its lines in Mono on the core as shipped: louder than Poly", len(over(rows)) > 0,
         say(over(rows) or rows))
    rows = held(exe, still, version, runs=RUNS[:3], modes=("mono", "dyad"))
    check("and with the fixes, nothing on them in Mono or Dyad", max(r[2] for r in rows) <= FLOOR, say(rows))

    # --- the bank, in Mono and Dyad, against Poly ---
    failing = []
    for name, setup in sounds:
        rows = held(exe, setup, version)
        bad = over(rows)
        check("%s in Mono and Dyad, %d passages at a player's velocities: no moment louder than Poly's loudest" % (name, len(rows)),
              not bad, say(bad))
        failing += [name] if over(held(shipped, setup, version, runs=RUNS[:4], modes=("mono",))) else []
    null("on the core as shipped the rule fails the owner's two and more of the bank: %d of %d" % (len(failing), len(sounds)),
         "Round bass" in failing and "Harmonic tone" in failing and len(failing) >= 4, ", ".join(failing))

    # --- each fix taken out, on a passage it is for: louder than Poly there, and with it, not ---
    lfo = dict(setups["the base (Plain sine)"], l0r=3, l0t="n", mod="lfo1>gen.amp@0.600;lfo1>gen.vcf@0.500", vcfType=1, vcfCut=500)
    nulls = {
        "strike": (setups["Round bass"], ("mono",), RUNS[:2]),
        "leap": (setups["Harmonic tone"], ("mono",), [RUNS[3]]),
        "leap's filter": (setups["Felt piano"], ("mono",), [RUNS[3]]),
        "hand curve": (setups["Harmonic tone"], ("mono",), [RUNS[3]]),
        "held rounding": (setups["Bass under the felt piano"], ("mono",), RUNS[:2]),
        "heard ring": (setups["Bass under the pad"], ("dyad",), [RUNS[4]]),
        "lfo ease": (lfo, ("mono",), RUNS[:2]),
    }
    for name, (setup, modes, runs) in nulls.items():
        unfixed = broken(kit, "strikeover-" + name.replace(" ", "-").replace("'", ""), UNFIX[name])
        rows = held(unfixed, setup, version, runs=runs, modes=modes)
        if name == "hand curve":
            # Its passage passes Poly's rule either way (Poly's leaps are loud through the fold), so the
            # curve is held to what it buys: the leap's crossfade without corners, under FLOOR.
            fixed = held(exe, setup, version, runs=runs, modes=modes)
            null("without the hand's curve, Harmonic tone's leaps in Mono stand over %.0e, and with it, not" % FLOOR,
                 max(r[2] for r in rows) > FLOOR and max(r[2] for r in fixed) <= FLOOR,
                 "%.4f without, %.4f with" % (max(r[2] for r in rows), max(r[2] for r in fixed)))
            continue
        if name == "lfo ease":
            # The restart stepped Poly's sounding voices as well, so Poly's figure carries it too and the
            # rule against Poly cannot see it: held to FLOOR instead, in Mono and in Poly, both ways.
            pu = measure([(unfixed, dict(setup, midiMode="poly"), version, r) for r in runs])
            fx = held(exe, setup, version, runs=runs, modes=modes)
            pf = measure([(exe, dict(setup, midiMode="poly"), version, r) for r in runs])
            null("without the LFO's ease, its restart stands over %.0e in Mono and in Poly, and with it, in neither" % FLOOR,
                 max(r[2] for r in rows) > FLOOR and max(f for f, _ in pu) > FLOOR
                 and max(r[2] for r in fx) <= FLOOR and max(f for f, _ in pf) <= FLOOR,
                 "without %.4f, Poly %.4f; with %.4f, Poly %.4f" % (max(r[2] for r in rows), max(f for f, _ in pu),
                                                                    max(r[2] for r in fx), max(f for f, _ in pf)))
            continue
        fixed = over(held(exe, setup, version, runs=runs, modes=modes))
        null("without the %s fix its passage is louder than Poly (and with it, not)" % name, len(over(rows)) > 0 and not fixed,
             "without: %s; with: %s" % (say(over(rows) or rows), say(fixed) or "none"))

    # --- still a strike: Retrigger bites; without it, a legato note does not ---
    # At one velocity: a softer note retriggered over a louder one's filter still open has its peak under
    # where the filter is, and rightly does not rise (the velocity's law, mseg.h).
    rb = dict(setups["Round bass"], midiMode="mono")
    ev, end = passage(180, 1.3, "line")
    on = band_rise(render(exe, rb, version, ev, end, rate), ev)
    off = band_rise(render(exe, dict(rb, midiRetrig=False), version, ev, end, rate), ev)
    check("Round bass's Retrigger still strikes: its filter's band rises on every retriggered note (by %.1f times at least)" % min(on),
          min(on) > 1.5, " ".join("%.2f" % v for v in on))
    null("and a legato note with Retrigger off does not (%.2f at most)" % max(off), max(off) < 1.5, " ".join("%.2f" % v for v in off))
