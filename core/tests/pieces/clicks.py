"""Clicks at a change of note (24 Nov, the owner's, on Harmonic tone): "a
'click' or 'scratch' when switching notes - not every time, but prevalent when
playing notes quickly and switching frequently".

Harmonic tone loads over the defaults - the harmonic shape, in Dyad - and its
Picture pushes the voice's Fold to about 0.43, a sin() folder whose gain is
about eight near nought. The fold was never what clicked; it made audible what
did, which was anything that stepped the shaper's input or the slope of the
wave at a change of note. Five of them, each fixed in the core and each with
its own null here (a copy of the core with that one fix taken out):

- the dyad's heard upper slots stopped dead when their note went and resumed
  from a stale history when the next came (generator.h, `kHeardTail`);
- a Poly voice born in step with held ones starts at a sample that is not
  nought, a step into its fresh shaper (voices.h, the shaper run over the
  wave's own past);
- past eight tails the oldest were erased mid-release (voices.h, faded over
  the governor's cut instead);
- a new note in Dyad or Mono stepped its pitch in one sample at full level,
  so the slope stepped by the ratio of the pitches (generator.h, `kNoteSlewMs`);
- a change of the dyad landing inside the last one's crossfade dropped the
  note that crossfade was taking out, or restarted the one it was bringing in
  from full (generator.h, the ghosts and the scales).

A click, as counted here: a millisecond whose energy above 15 kHz is eight
times the median of the 80 ms around it and over 2e-4 RMS - a burst against
the sound's own steady state, which a step in the wave or its slope makes and
a held tone does not. Two things it would also count are kept out of the
fixtures on purpose, and said here so nobody takes them for a pass. A chord of
three or more through Harmonic tone's fold aliases into a noise above 15 kHz
whether or not anything changes (held still for two seconds it trips this
measure a hundred times), so Harmonic tone is played in lines and dyads, and
its chords are left to the ear. And two notes two octaves apart crossfading
inside one fold make its intermodulation for the crossfade's 30 ms, about
-60 dB: the crossfades are before the shaper, which is the design, so
Harmonic tone's overlapping leaps are left out.

Zero is held where the owner heard it: Harmonic tone as it ships, at 44.1 and
48 kHz, and in Mono. Elsewhere a few remain, none over 1e-3 and each set at
most a tenth of what the core with every fix taken out makes on the same
passages (between 15 and 116 a set): in the Tine pianos, while the bank had
them, their bark - the Envelope card's and the key's routes moving every
sounding voice's FM index at a chord, walked over a block (web/README.md,
12 Nov) - and with those routes off they are at nought, which is still held
on the two kept here as fixtures since they left the bank (30 Nov); and in a
Poly sound with the Picture high, one or two a set a frame after a note,
whose cause was not found on 24 Nov. It was found on 2 Dec
(web/docs/listening/memory-clicks/): most are a bright start, not a
click. A hand that reads its wave off the screen (Scan) is struck harder as
the key goes down (Strike), and Glow's fold lifts the start's top
harmonics, so a high note starts brighter than it sustains for a few tens of
milliseconds. That is the design, and the owner heard no click in it (3 Dec).
The rule above counted them where one stood eight times over its 80 ms, and
the Picture's loop is chaotic, so which did moved with anything that moved
the loop: Crossed hands went from one to ten, none over 1e-3 before, when
Memory stopped pushing the Plane's twist.

So since 3 Dec a candidate is a click only if it is also fast and broadband,
given the passage's notes (`events`; without them every candidate counts, as
before). Fast: its energy above 15 kHz falls under half its peak somewhere in
the 3 ms before it or the 2 to 3 ms after (SLOW). Broadband: over the 40 ms
around it, the share of that power within 30 Hz of the sounding notes'
harmonics is less than 0.2 over the share of the band those windows cover
(HARMONIC). Both thresholds sit in the gaps the data left. Over every
passage here, the 621 candidates the cores with a fix taken out make - the
clicks this check is for - read at most 0.20 for the slower of their rise and
fall and 0.10 over their cover; Crossed hands' ten bright starts read at
least 0.75 and 0.28. A one-sample step and a three-sample burst the size of
the loudest of those starts, laid between the notes of Crossed hands and of
Harmonic tone, are still counted, and Crossed hands' starts read without the
test are over the bound: those are this test's nulls. Mutated, the test goes
red always harmonic, always broadband (what it set aside is required to be
both slow and harmonic) and with either threshold turned over; always fast
changes nothing here, since an event short enough to be fast is spread by
its shortness and cannot sit on harmonics over 40 ms, so the harmonic test
alone already sets aside exactly the bright starts. The slow test is kept as
the description of what a bright start is, not as a second line of defence. The rest above 1e-3's
floor in the bank (Plucked wire, Turning fifths, Harmonic tone in Poly) are
fast and broadband, and still counted.

One click the test does not set aside: the shaper's-past null's passage
(Harmonic tone in Poly, a line at legato 1.3) makes a single millisecond of
0.0005 with the fix in, 19 ms after a note, broadband and over in a
millisecond: the folded wave's peak as the rising note crosses one of the
fold's turning points. The core before the Plane's push went split it over
two milliseconds, under the count, only because the twist stage's 31
samples put it across a millisecond's edge. So that null holds the core to a
tenth at most of what it makes without the fix, as the bank's checks do,
rather than to nought (3 Dec, the owner's): 1 against 67.

A sixth, found 7 Dec (the owner's: "Harmonic tone, it still clicks in dyad
mode and mono mode, but doesn't in poly mode. Round bass also does this."):
a note struck over a running envelope in Dyad or Mono - over a release, or
struck again by Retrigger - took its velocity's scale at once while the level
ran on, a step of the level times the change of velocity on every note played
softer or harder than the last (mseg.h, Mseg::gate: the level carries over
into the new velocity now, climbing from where it is or, over the new peak,
glided down to it over `kVelocityGlideMs`). Dyad and Mono carry every note on one envelope; a Poly voice starts from
nought, so Poly never clicked. Every passage here was struck at 100, so the
check never heard it: at a player's velocities (PLAYED) the plain sine clicked
384 times on the old core in Dyad, and nought with the glide. So the playing
is wider: Harmonic tone and Round bass in Dyad and Mono, and every bank sound
in both, at a player's velocities, released then struck, legato, overlapping
and one key again. And a second measure, in the band under the cut (LOW, 4 to
15 kHz, `low_clicks`), where a bass's click is loudest: Round bass's velocity
steps read up to 0.0185 there against 0.0088 above 15 kHz. It is held both
ways - the step the 15 kHz measure finds, nothing in a clean sine at 220 or 55
Hz, red on Round bass without the glide and quiet with it, and a step laid
between Round bass's notes counted - and it is bounded over a note's own start
(LOW_LOUD) for the two the owner named, and for the bank no louder than Poly
on the same passages, since a fast attack's own start reads there in Poly as
in Mono. A note's start in that band is loud: under 4 kHz a bass's own harmonics
and its filter opening on each note are the band, and a burst there is the
note, not a click, so the measure stops at 4 kHz.
"""
import os, re, shutil, subprocess

import numpy as np

from pieces.headroom import bank, code
from pieces.kit import BUILD, HERE, INCLUDE

TAIL = 0.06  # seconds at a render's end left out: its edge is not a click
LOUD = 1e-3  # RMS above 15 kHz in a millisecond: about -60 dBFS, where the old clicks' median was 7e-4


# A player's velocities (7 Dec): never two alike in a row, soft after loud and loud after soft. Until
# then every passage was struck at 100, and in Dyad and Mono, whose one envelope carries every note, a
# note at a velocity other than the last's stepped the level - the owner's clicks there, which a
# passage at one velocity cannot make.
PLAYED = [100, 64, 118, 80, 96, 50, 110, 72]


def passage(bpm, legato, content, n=24, start=0.2, played=False):
    """Sixteenths: `content` a line, one key again and again, wide leaps or chords, each key held
    `legato` of a step (0.5 detached, 1 legato, over 1 overlapping), every key at 100 or, `played`,
    at a player's velocities (PLAYED, a chord's notes together)."""
    step = 60 / bpm / 4
    seq = {"line": [[60], [62], [64], [65], [67], [65], [64], [62]], "same": [[64]],
           "leaps": [[48], [72], [55], [79], [60], [84]],
           "chords": [[60, 64, 67], [62, 65, 69], [64, 67, 71], [60, 65, 69]]}[content]
    ev = []
    for i in range(n):
        t = start + i * step
        for k in seq[i % len(seq)]:
            ev.append((t, [0x90, k, PLAYED[i % len(PLAYED)] if played else 100]))
            ev.append((t + step * legato, [0x80, k, 0]))
    ev.sort(key=lambda e: (e[0], e[1][0] == 0x90))
    return ev, start + n * step + 0.6


def render(exe, setup, version, events, end, rate):
    tag = "%d-%d" % (os.getpid(), abs(hash((exe, str(sorted(setup.items())), str(events), rate))) % 10**9)
    heard, script = (os.path.join(BUILD, "clicks-%s.%s" % (tag, x)) for x in ("heard", "txt"))
    lines = [["make", rate, code(setup, version)], ["record", "heard", heard]]
    for t, m in events: lines += [["to", t], ["midi", *m]]
    lines += [["to", end], ["record", "heard"]]
    with open(script, "w") as f: f.write("\n".join(__import__("json").dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    x = np.fromfile(heard, dtype=np.float32).reshape(-1, 2)
    for p in (heard, script): os.remove(p)
    return x


SLOW = 0.5      # a candidate whose energy above the cut stays at least this share of its peak on both sides is a swell
HARMONIC = 0.2  # a candidate whose power above the cut sits this much more on the notes' harmonics than they cover is a bright start


def sounding(events, t, back=1.0):
    """The keys struck in the second before `t`, held or ringing out: the notes whose harmonics a bright start sits on."""
    return sorted(set(m[1] for at, m in events if m[0] == 0x90 and t - back <= at <= t + 0.0015))


def on_harmonics(y, rate, t, keys, cut, span=0.04, tol=30, top=23000):
    """How much more of the power above `cut` in the `span` around `t` lies within `tol` Hz of the keys'
    harmonics than those windows cover of the band: nought for a spread, broadband event."""
    a = int((t + 0.0005 - span / 2) * rate)
    seg = y[max(0, a):a + int(span * rate)].astype(float)
    if len(seg) < int(span * rate) or not keys: return 0.0
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 8192)) ** 2
    f = np.fft.rfftfreq(8192, 1 / rate)
    band = (f >= cut) & (f < min(top, rate / 2 - 1000))
    on = np.zeros_like(band)
    for key in keys:
        hz = 440 * 2 ** ((key - 69) / 12)
        on |= np.abs(f - np.round(f / hz) * hz) <= tol
    total = sp[band].sum()
    return float(sp[band & on].sum() / total - (band & on).sum() / band.sum()) if total > 0 else 0.0


def clicks(x, rate, k=8.0, floor=5e-4, cut=15000, win=0.001, ctx=0.04, events=None, aside=None, top=None):
    """Each click as (channel, seconds, RMS above `cut`). With the passage's `events`, a candidate is a
    click only if it is fast and broadband (the docstring at the top says why); each one set aside as a
    bright start goes into `aside`, if given, as (channel, seconds, RMS, rise, fall, excess). Without
    the events, every candidate counts, as before 3 Dec."""
    out = []
    for ch in (0, 1):
        pad = 4800
        y = np.concatenate([np.zeros(pad), x[:, ch].astype(float), np.zeros(pad)])
        spec = np.fft.rfft(y)
        f = np.fft.rfftfreq(len(y), 1 / rate)
        spec[f < cut] = 0
        if top is not None: spec[f >= top] = 0
        h = np.fft.irfft(spec, len(y))[pad:-pad]
        n = int(win * rate)
        m = len(h) // n
        e = np.sqrt((h[:m * n].reshape(m, n) ** 2).mean(1))
        c = int(ctx / win)
        for i in range(m - int(TAIL / win)):
            if e[i] < floor: continue
            ref = np.median(e[max(0, i - c):i + c + 1])
            if e[i] > k * ref and e[i] >= e[max(0, i - 1)] and e[i] >= e[min(m - 1, i + 1)]:
                t = i * n / rate
                if events is not None:
                    rise = float(e[max(0, i - 3):i].max() / e[i]) if i > 0 else 0.0
                    fall = float(e[i + 2:i + 4].max() / e[i]) if i + 4 <= m else 0.0
                    excess = on_harmonics(x[:, ch], rate, t, sounding(events, t), cut, top=top or 23000)
                    if min(rise, fall) >= SLOW or excess >= HARMONIC:
                        if aside is not None: aside.append((ch, t, float(e[i]), rise, fall, excess))
                        continue
                out.append((ch, t, float(e[i])))
    return out


def broken(kit, name, edits):
    """render_cpp against a copy of the core with one fix taken out: (file, old, new) exact replacements."""
    root = os.path.join(BUILD, "clicks-" + name)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for rel, old, new in edits:
        path = os.path.join(root, "include", "scope", rel)
        text = open(path, encoding="utf-8").read()
        assert text.count(old) == 1, "%s: the fix the null takes out is not where it expects (%r)" % (rel, old[:60])
        open(path, "w", encoding="utf-8").write(text.replace(old, new))
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def count(exe, setup, version, runs, rate=48000, low=False):
    """Clicks over several passages, with the first one found for the detail: above 15 kHz, or with
    `low` the low band's over LOW_LOUD (low_clicks). A run is (bpm, legato, content), and a fourth
    True plays it at a player's velocities."""
    total, first = 0, None
    for run in runs:
        bpm, legato, content = run[:3]
        ev, end = passage(bpm, legato, content, played=len(run) > 3 and run[3])
        x = render(exe, setup, version, ev, end, rate)
        c = low_clicks(x, rate, ev) if low else clicks(x, rate, events=ev)
        total += len(c)
        if c and first is None:
            first = "%d bpm, legato %.1f, %s%s: ch%d at %.3f s, %.4f" % ((bpm, legato, content, ", played" if len(run) > 3 and run[3] else "") + c[0])
    return total, first


def grid(bpms, legatos, contents, played=False):
    return [(b, l, c, True) if played else (b, l, c) for b in bpms for l in legatos for c in contents]


LOW = (4000, 15000)  # the low band: under the cut, where a bass's click is loudest and its own sound quiet
LOW_LOUD = 3e-3      # RMS in it in a millisecond: over the loudest onset a bank sound makes from silence


def low_clicks(x, rate, events):
    """Each click in the low band (LOW) louder than LOW_LOUD, as (channel, seconds, RMS): the same
    rule as above 15 kHz - a burst against the 80 ms around it, fast and broadband given the notes -
    in the band under the cut. Above 15 kHz a step's energy is least, and a bass, quiet there, can
    click under its floor; here a step is louder, but so is a note's own start, so the bound is not
    the floor but over the loudest start: Round bass's 2 ms attack, from silence or over a release at
    one velocity, reads up to 0.0022 in it on both cores, where a step of the velocity read 0.0185."""
    return [c for c in clicks(x, rate, cut=LOW[0], top=LOW[1], events=events) if c[2] > LOW_LOUD]


# Each fix, taken out: the file, the text the fix is, and what stood there before it.
UNFIX = {
    "heard slots": [("generator.h", "              if (run[s]) {\n                if (!h.ran)",
                     "              if (false) {\n                if (!h.ran)"),
                    ("generator.h", "              } else if (h.tail > 0) {", "              } else if (false) {")],
    # Since 9 Dec the past is run by runOverPast, which Dyad's and Mono's reswing uses too (fromsilence.py);
    # this takes out Poly's call of it alone, as before.
    "shaper's past": [("voices.h", "        if (tone.noise) voice.shp->prime(w, c.shaping);\n        else runOverPast(",
                       "        if (true) {} else runOverPast(")],
    "tails faded": [("voices.h", "    if (!v.held && !v.gone && v.fade == 0) { v.fade = c.cutSamples; tails--; }",
                     "    if (!v.held && !v.gone && v.fade == 0) { v.gone = true; tails--; }")],
    # The slew, and since 8 Dec the leap's crossfade with it: past an octave a new note no longer slides
    # but crosses over (generator.h, kNoteLeapOctaves), which covers the same fault - the slope stepping
    # by the ratio of the pitches - on every leap of this null's passage, so with the slew alone taken
    # out it read nought without the fix as with it. Taking both out puts back the step it was written for.
    "note's slew": [("generator.h", "static constexpr double kNoteSlewMs = 2;", "static constexpr double kNoteSlewMs = 0;"),
                    ("generator.h", "static constexpr double kNoteLeapOctaves = 1;", "static constexpr double kNoteLeapOctaves = 1e9;")],
    # The velocity's glide, and since 8 Dec the strike's smoothing with it: a note struck over a running
    # envelope is carried from the level heard over kStrikeMs (mseg.h, StrikeSmooth), which covers the
    # same fault - the level stepping by the change of velocity - so with the glide alone taken out the
    # three nulls below that use it read nought, or under Poly. Taking both out puts back 7 Dec's step.
    "velocity glide": [("mseg.h", "      if (heardAt > 0 && heardAt != scale_ && value_ != 0) {", "      if (false) {"),
                       ("generator.h", "    if (sounding && env_.starts() != was) envSmooth_.arm(rate_);\n"
                                       "    if (sounding && fenv_.starts() != fwas) fenvSmooth_.arm(rate_);\n", ""),
                       ("generator.h", "    envSmooth_.arm(rate_); fenvSmooth_.arm(rate_);\n", ""),
                       ("voices.h", "      voice->envSmooth.arm(c.rate); voice->fenvSmooth.arm(c.rate);", "")],
    "ghosts": [("generator.h", "    if (!(std::fabs(gain) > 1e-6)) return;", "    return;"),
               ("generator.h", "      handScale_ = handCurve(handX_);\n", "      handScale_ = 1;\n"),
               ("generator.h", "              oldScale_ = rightOnHand_ ? handCurve(dyadX_) : std::sin(kPi / 2 * dyadX_);", "              oldScale_ = 1;")],
}


def run(kit):
    check, null = kit.check, kit.null
    sounds, version = bank()
    setups = dict(sounds)
    ht = setups["Harmonic tone"]
    exe = kit.build("render_cpp")

    # The measure itself, first: a sine with one step in it, and the same sine without.
    rate = 48000
    t = np.arange(rate) / rate
    tone = 0.3 * np.sin(2 * np.pi * 220 * t) * np.minimum(1, np.minimum(t, t[::-1]) / 0.05)
    stepped = tone.copy()
    stepped[rate // 2:] += 0.02
    pair = lambda y: np.stack([y, y], 1)
    check("the measure finds a step of 0.02 in a 220 Hz sine, on both channels",
          len([c for c in clicks(pair(stepped), rate) if abs(c[1] - 0.5) < 0.002]) == 2, str(clicks(pair(stepped), rate)))
    check("and nothing in the sine without it", clicks(pair(tone), rate) == [], str(clicks(pair(tone), rate)))
    # The low band's, both ways (7 Dec): red on the step, quiet on a clean sine - at 220 Hz and at a bass's 55.
    # The band finds the same step (0.0014 there, twice what it reads above 15 kHz, under the bound); with
    # the bound, a step of 0.1 - a level of 0.2 struck again at half the velocity, a smaller step than
    # Round bass's (0.0185 in the band) - reads 0.0071 and is counted.
    band = clicks(pair(stepped), rate, cut=LOW[0], top=LOW[1])
    check("the low band finds the same step, on both channels", len([c for c in band if abs(c[1] - 0.5) < 0.002]) == 2, str(band))
    big = tone.copy(); big[rate // 2:] += 0.1
    low = low_clicks(pair(big), rate, None)
    check("and over its bound a step of 0.1, on both channels", len([c for c in low if abs(c[1] - 0.5) < 0.002]) == 2, str(low))
    bass = 0.3 * np.sin(2 * np.pi * 55 * t) * np.minimum(1, np.minimum(t, t[::-1]) / 0.05)
    check("and nothing in a clean sine at 220 Hz or at 55", low_clicks(pair(tone), rate, None) == [] and low_clicks(pair(bass), rate, None) == [],
          str((low_clicks(pair(tone), rate, None), low_clicks(pair(bass), rate, None))))

    # Harmonic tone as it ships (Dyad), at both rates: lines and one key again, every articulation and tempo.
    lines = grid([120, 180, 240], [0.5, 1.0, 1.3, 1.8], ["line", "same"]) + grid([120, 180, 240], [0.5, 1.0], ["leaps"])
    for rate in (44100, 48000):
        n, first = count(exe, ht, version, lines, rate)
        check("Harmonic tone as shipped, %d passages of sixteenths at %d Hz: no clicks" % (len(lines), rate), n == 0,
              "%d, first %s" % (n, first))
    n, first = count(exe, dict(ht, midiMode="mono"), version, lines)
    check("Harmonic tone in Mono, the same %d passages: no clicks" % len(lines), n == 0, "%d, first %s" % (n, first))

    # Dyad and Mono as a player plays them (7 Dec, the owner's: "Harmonic tone, it still clicks in dyad mode
    # and mono mode, but doesn't in poly mode. Round bass also does this."): every passage above at a
    # player's velocities - lines and one key again, detached (0.5, released then struck), legato and
    # overlapping (1.3, 1.8), fast repeats at 240 - and the leaps detached and legato (Harmonic tone's
    # overlapping leaps are its fold's intermodulation, above). Nought above 15 kHz and nought over the
    # low band's bound. The core without the velocity's glide clicks on them (below, with the nulls).
    played = grid([120, 180, 240], [0.5, 1.0, 1.3, 1.8], ["line", "same"], played=True) + grid([120, 240], [0.5, 1.0], ["leaps"], played=True)
    rb = setups["Round bass"]
    for name, setup in (("Harmonic tone", ht), ("Round bass", rb)):
        for mode in ("dyad", "mono"):
            n, first = count(exe, dict(setup, midiMode=mode), version, played)
            check("%s in %s, %d passages at a player's velocities: no clicks" % (name, mode.title(), len(played)), n == 0,
                  "%d, first %s" % (n, first))
            n, first = count(exe, dict(setup, midiMode=mode), version, played, low=True)
            check("and none in the low band (%d to %d Hz) over %.0e" % (LOW + (LOW_LOUD,)), n == 0, "%d, first %s" % (n, first))

    # Where zero is not held, nothing over LOUD and a tenth at most of what the core with every fix
    # taken out makes on the same passages - which is the failure, and so the null, side by side.
    unfixed = broken(kit, "all", [e for edits in UNFIX.values() for e in edits])
    poly_lines = [r for r in lines if r[1] <= 1.3]  # three overlapping through the fold are the chords' noise
    others = grid([180], [0.5, 1.0, 1.3], ["line", "same", "leaps", "chords"])
    cases = [("Harmonic tone in Poly", dict(ht, midiMode="poly"), poly_lines)]
    cases += [(name, setup, others) for name, setup in sounds if name != "Harmonic tone"]
    for name, setup, runs in cases:
        now = []
        for bpm, legato, content in runs:
            ev, end = passage(bpm, legato, content)
            now += clicks(render(exe, setup, version, ev, end, 48000), 48000, events=ev)
        before, _ = count(unfixed, setup, version, runs)
        loudest = max((c[2] for c in now), default=0)
        check("%s, %d passages%s: nothing over %.0e, and a tenth at most of the core without the fixes"
              % (name, len(runs), " with chords" if runs is others else "", LOUD),
              loudest <= LOUD and 10 * len(now) <= before,
              "%d clicks, the loudest %.4f; %d without the fixes" % (len(now), loudest, before))
    # And the bank in Dyad and Mono at a player's velocities (7 Dec), so a sound that clicks there fails
    # here, as the owner heard Harmonic tone and Round bass do: released then struck, legato and
    # overlapping, a line and one key again. Above 15 kHz the bank's rule. In the low band, the owner's
    # own reference: no louder than the sound plays the same passages in Poly, where it never clicked,
    # by a quarter, or LOW_LOUD where Poly makes less. Not LOW_LOUD alone: a sound with a fast attack
    # starts it on every note, which reads in that band in Poly as in Mono (Plucked wire's 1 ms, 0.0109
    # in Poly and 0.0106 in Mono), and is the sound, not this fault; a step of the velocity adds to it
    # (Plucked wire 0.0258 in Mono on the old core, the plain sine 0.0158 over Poly's nought).
    mono_runs = grid([180], [0.5, 1.0, 1.3], ["line", "same"], played=True)
    def low_band(exe_, setup, runs):
        out = []
        for bpm, legato, content, played_ in runs:
            ev, end = passage(bpm, legato, content, played=played_)
            out += clicks(render(exe_, setup, version, ev, end, 48000), 48000, cut=LOW[0], top=LOW[1], events=ev)
        return max((c[2] for c in out), default=0)
    adds = lambda played_, poly: played_ <= max(LOW_LOUD, 1.25 * poly)
    # A sound whose routes move the FM index (Bass under the felt piano's key and Envelope card) barks in
    # the low band at a change of velocity, as the Tine pianos did at a chord (above): the route steps
    # the index of a voice that is sounding, which in Dyad and Mono is every note, where Poly's new voice
    # starts from nought. With both its routes it read 0.0031 (old core 0.0119), with either or neither
    # 0.0008. That is the routes' walk, not the envelope this check is for, so as with the Tine pianos the
    # low band holds such a sound with its FM routes taken out, and prints what it reads with them.
    fm_routed = lambda setup: "gen.fm@" in (setup.get("mod", "") + setup.get("modB", ""))
    for name, setup in sounds:
        for mode in ("dyad", "mono"):
            s = dict(setup, midiMode=mode)
            now = []
            for bpm, legato, content, _ in mono_runs:
                ev, end = passage(bpm, legato, content, played=True)
                now += clicks(render(exe, s, version, ev, end, 48000), 48000, events=ev)
            before, _ = count(unfixed, s, version, mono_runs)
            loudest = max((c[2] for c in now), default=0)
            bare = dict(s, mod="", modB="") if fm_routed(setup) else s
            lp, le = low_band(exe, bare, mono_runs), low_band(exe, dict(bare, midiMode="poly"), mono_runs)
            routed = " (%.4f with its FM routes)" % low_band(exe, s, mono_runs) if fm_routed(setup) else ""
            check("%s in %s, %d passages at a player's velocities: nothing over %.0e and a tenth at most of the core without the fixes; in the low band, no louder than in Poly"
                  % (name, mode.title(), len(mono_runs), LOUD),
                  loudest <= LOUD and 10 * len(now) <= before and adds(lp, le),
                  "%d clicks, the loudest %.4f; %d without the fixes; the low band's loudest %.4f, %.4f in Poly%s"
                  % (len(now), loudest, before, lp, le, routed))
    # The low band's rule can fail: on the core without the velocity's glide (the step put back), the plain sine and Plucked wire in Mono.
    # Without the glide and, since 8 Dec, the strike's smoothing that covers the same step (UNFIX says why).
    glideless = broken(kit, "velocity-glide-bank", UNFIX["velocity glide"])
    for name in ("the base (Plain sine)", "Plucked wire"):
        s = dict(setups[name], midiMode="mono")
        lp, le = low_band(glideless, s, mono_runs), low_band(glideless, dict(setups[name], midiMode="poly"), mono_runs)
        null("%s in Mono without the velocity's glide: louder in the low band than in Poly" % name, not adds(lp, le),
             "%.4f, %.4f in Poly" % (lp, le))

    # The new test (3 Dec) sets aside only what it is for, and still counts a click wherever one is.
    # A one-sample step and a short broadband burst (three samples of fixed noise), each scaled so its
    # loudest millisecond above 15 kHz is Crossed hands' loudest bright start (0.0043), laid on one
    # channel of a passage at a moment between notes, must be counted there - in Crossed hands, where
    # the bright starts are, and in Harmonic tone. And Crossed hands' starts read without the test
    # (no events: every candidate counts, as before) are over the bound, so the test is what passes it.
    def injected(kind, a):
        y = np.zeros(4800)
        if kind == "step": y[2400:] = a
        else: y[2400:2403] = a * np.array([0.9, -1.0, 0.6])
        return y
    def hf_peak(y):
        spec = np.fft.rfft(y); spec[np.fft.rfftfreq(len(y), 1 / 48000) < 15000] = 0
        h = np.fft.irfft(spec, len(y))
        return float(np.sqrt((h[:len(h) // 48 * 48].reshape(-1, 48) ** 2).mean(1)).max())
    def lay(x, kind, at, size=0.0043):
        z = x.astype(float).copy(); y = injected(kind, 1.0); y *= size / hf_peak(y)
        i = int(at * 48000) - 2400
        z[i:i + len(y), 1] += y
        if kind == "step": z[i + len(y):, 1] += y[-1]
        return z
    crossed = setups["Crossed hands"]
    for name, setup, run, at in (("Crossed hands", crossed, (180, 1.0, "leaps"), 0.53), ("Harmonic tone", ht, (180, 1.0, "line"), 0.53)):
        ev, end = passage(*run)
        x = render(exe, setup, version, ev, end, 48000)
        for kind in ("step", "burst"):
            found = [c for c in clicks(lay(x, kind, at), 48000, events=ev) if abs(c[1] - at) < 0.003]
            null("%s, a one-%s click the size of the loudest bright start laid between its notes is counted"
                 % (name, "sample step" if kind == "step" else "millisecond broadband burst"), len(found) >= 1, str(found))
    raw, aside = [], []
    for bpm, legato, content in others:
        ev, end = passage(bpm, legato, content)
        x = render(exe, crossed, version, ev, end, 48000)
        raw += clicks(x, 48000)
        clicks(x, 48000, events=ev, aside=aside)
    null("Crossed hands' bright starts read as clicks, without the test, are over the bound: %d, the loudest %.4f"
         % (len(raw), max([c[2] for c in raw], default=0)), max([c[2] for c in raw], default=0) > LOUD)
    check("and what the test set aside there rises and falls over milliseconds on the notes' harmonics: %d, each slow (%.2f at least) and on them (%.2f at least)"
          % (len(aside), min([min(a[3], a[4]) for a in aside], default=0), min([a[5] for a in aside], default=0)),
          len(aside) > 0 and all(min(a[3], a[4]) >= SLOW and a[5] >= HARMONIC for a in aside),
          str([(a[0], round(a[1], 3), round(a[2], 4), round(a[3], 2), round(a[4], 2), round(a[5], 2)) for a in aside][:6]))

    # A sound whose routes move every sounding voice's FM index at a chord - the Envelope card's and
    # the key's, the Tine piano's bark (walked over a block since 12 Nov, web/README.md) - clicks a few
    # times, and without those routes its voices are held to nought. The Tine piano and its split as
    # the bank had them until 30 Nov, when the tine sound left it: no bank sound routes FM now, so
    # they are kept here as the fixtures for it.
    tine = {"shape": "sine", "freq": 220, "timebase": 3, "midiMode": "poly", "oscRatio": 1, "oscFm": 8,
            "vcfType": 1, "vcfCut": 700, "atk": 1, "dec": 1000, "sus": 25, "rel": 500,
            "mod": "env.note>gen.fm@0.400;midi.key>gen.fm@0.300", "display": "xy", "persistence": "0.3",
            "oscScan": 50, "scanStrike": 100, "pictureAmount": 0}
    split = {"shape": "sine", "freq": 110, "timebase": 6, "midiMode": "poly", "layers": "split", "splitAt": 55,
             "layerPair": "each", "atk": 2, "dec": 500, "sus": 70, "rel": 150, "bShape": "sine", "bRatio": 1, "bFm": 8,
             "bVcf": 1, "bVcfCut": 700, "bAtk": 1, "bDec": 1000, "bSus": 25, "bRel": 500,
             "mod": "env.note>gen.fm@0.400;midi.key>gen.fm@0.300", "display": "xy", "persistence": "0.3",
             "oscScan": 20, "bScan": 45, "scanStrike": 100, "pictureAmount": 0}
    for name, setup in (("Tine piano", tine), ("Bass under the tine piano", split)):
        n, first = count(exe, dict(setup, mod=""), version, others)
        check("%s with its routes taken out, %d passages with chords: no clicks" % (name, len(others)), n == 0,
              "%d, first %s" % (n, first))

    # Each fix taken out, on a passage it is for: the clicks come back.
    nulls = {
        "heard slots": (ht, grid([180], [1.3], ["line"])),
        "shaper's past": (dict(ht, midiMode="poly"), grid([180], [1.3], ["line"])),
        "tails faded": (dict(sounds[0][1], rel=600), grid([240], [0.5], ["chords"])),
        # Its core takes the leap's crossfade out too since 8 Dec, which covers the same step (UNFIX).
        "note's slew": (dict(ht, midiMode="mono"), grid([180], [1.0], ["leaps"])),
        "ghosts": (ht, grid([120, 240], [1.8], ["line"])),
        # And this one the strike's smoothing with the glide (UNFIX).
        "velocity glide": (dict(ht, midiMode="mono"), grid([180], [0.5, 1.0], ["line"], played=True)),
    }
    # The shaper's past is held as the bank is, a tenth at most of the core without its fix (3 Dec, the
    # owner's), rather than to nought. Its passage makes one millisecond of 0.00055 at 0.969 s with the
    # fix in: the sine fold's own turning point, the folded peak flattening as the rising note carries it
    # through - smooth (no corner in the samples or their slope) and band-limited (the shaper at 4x
    # renders it to 7e-7), broadband and over in a millisecond, so the bright-start test rightly counts
    # it. It was there before 2 Dec too, 31 samples later behind the twist stage, which split it over two
    # milliseconds of the measure, neither counted; without the push it falls in one. Nought would have
    # held the fixture to where a bin's edge happened to fall.
    TENTH = {"shaper's past"}
    within = lambda fixed, n: 10 * fixed <= n if fixed else True
    for name, (setup, runs) in nulls.items():
        n, first = count(broken(kit, name.replace(" ", "-").replace("'", ""), UNFIX[name]), setup, version, runs)
        fixed, _ = count(exe, setup, version, runs)
        if name in TENTH:
            null("without the %s fix, its passage clicks, and with it a tenth at most as often" % name,
                 n > 0 and within(fixed, n), "%d without, %d with; %s" % (n, fixed, first))
            null("and that rule fails a core that makes a fifth as many, or as many as without the fix",
                 not within(max(1, n // 5), n) and not within(n, n), "%d against %d" % (max(1, n // 5), n))
        else:
            null("without the %s fix, its passage clicks (and with it, not)" % name, n > 0 and fixed == 0,
                 "%d without, %d with; %s" % (n, fixed, first))

    # The low band's measure on the instrument, both ways (7 Dec): red on Round bass in Mono at a
    # player's velocities without the velocity's glide - where it clicks loudest, under the cut - and
    # quiet with it; and a step laid into the fixed render between its notes, the size of the
    # bounded measure's own (0.1, above), is counted there.
    rb_runs = grid([120, 240], [0.5, 1.0], ["line", "same"], played=True)
    rb_mono = dict(setups["Round bass"], midiMode="mono")
    # The glide and the strike's smoothing both taken out (8 Dec: either alone covers the step; UNFIX).
    n, first = count(broken(kit, "velocity-glide", UNFIX["velocity glide"]), rb_mono, version, rb_runs, low=True)
    fixed, _ = count(exe, rb_mono, version, rb_runs, low=True)
    null("without the velocity's glide Round bass in Mono clicks in the low band (and with it, not)", n > 0 and fixed == 0,
         "%d without, %d with; %s" % (n, fixed, first))
    ev, end = passage(120, 1.0, "line", played=True)
    x = render(exe, rb_mono, version, ev, end, 48000).astype(float)
    at = 0.2 + 0.125 * 4 + 0.06   # between the fifth note and the sixth
    x[int(at * 48000):, 1] += 0.1
    found = [c for c in low_clicks(x, 48000, ev) if abs(c[1] - at) < 0.003]
    null("a step of 0.1 laid into Round bass between its notes is counted in the low band", len(found) >= 1, str(found))
