"""A lone note the same in Dyad and Poly (2 Dec, the owner's: "Harmonic tone
still sounds different when playing a single note in Dyad vs in Poly").

modes.py (15 Nov) matched which way round a lone note goes; ears.py (16 Nov)
put every note in both ears at the Width, the dyad's lone note included, so
at the default Width of 50 both modes are heard an eighth of the period apart
and drawn a quarter apart. What was left, measured through the core on
Harmonic tone, ten single notes from silence, the ear neither mode turns
(Dyad's left against Poly's right), as the RMS of the difference over the
note's:

- 1.276 to 0.108, 92 per cent of it: the start. Dyad's and Mono's
  oscillator ran on between notes, so a note struck from silence began
  wherever it had got to, while a Poly voice struck alone begins at nought.
  A note from silence now starts at nought in Dyad and Mono too
  (Generator::gate); a saw at Picture nought becomes the same to the bit.
- 0.108 to 0.107: a Poly voice gliding its quarter turn in from a line over
  4 ms at its birth, in the drawn pair only. Left as it is: changing it moves
  the onset of every Poly sound's drawing for a tenth of a per cent.
- None in the phrase, but 4 per cent on a held C6 (1.1 with a four-point
  read): Poly's left is read from the quarter turn's ring by a straight line,
  which dulls its top (a C6 saw's 32nd harmonic 6.6 dB down, in the left ear
  only). Left as it is, the owner's call: a finer read brightens every Poly
  sound's left.
- The rest, 0.107: the loop parting. Poly's left begins a quarter period
  after its right, where Dyad's two begin together, and through the Picture
  that small difference at each onset grows over a phrase (0.6 per cent on
  the first note, 16 to 20 by the ninth). With Scan reading an X-Y figure it
  parts within a third of a second, so a Breathing sound is held here by its
  level and its harmonics, never sample by sample.

Kept different, by design: a note struck over another or in its release.
Dyad and Mono have one voice, which the new note takes over with its phase
running on (the 24 Nov slide needs it), where Poly lets the old note ring out
under the new one; and what modes.py lists (the Phase knob, Mono's Interval,
Dyad's Hold).

Poly's pair is Dyad's an eighth of a period later, all of it (Dyad turns its
right on by an eighth, Poly holds its left back by one), so the comparisons
of whole pairs delay Dyad's by that eighth first.
"""
import os, shutil, subprocess, json

import numpy as np

from pieces.kit import BUILD, HERE, INCLUDE
from pieces.pulse import setup_code

RATE = 48000
SAW = {"shape": "ramp", "pictureAmount": 0}
# And through the oscillator, a sub and three unison copies: a fresh voice's copies start
# afresh, so the reset has to start Dyad's too, not only its two phases.
SAW_OSC = dict(SAW, oscSub=50, oscUnison=3)
# Onsets off the idle oscillator's whole cycles (220 Hz until the first note,
# so 0.2 s would be 44 of them and the start nought by luck: the null below
# would read nothing).
PHRASE = [(60, 0.23), (64, 1.13), (67, 2.03), (72, 2.93), (55, 3.83), (48, 4.73), (36, 5.63)]
HELD = 0.2337   # off the idle 220 Hz's whole cycles too


def unreset():
    """render_cpp against a copy of the core with the reset taken out."""
    root = os.path.join(BUILD, "lonenote-unreset")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    path = os.path.join(root, "include", "scope", "generator.h")
    text = open(path, encoding="utf-8").read()
    # The line that opens Generator::gate, whatever it says, so a mutation
    # pass that rewrites the reset still has its null (it read the line's
    # exact text until a pass found every mutant crashing here unseen).
    head = "  void gate(bool open, double velocity) {\n"
    assert text.count(head) == 1, "Generator::gate is not where the null expects"
    at = text.index(head) + len(head)
    line = text[at:text.index("\n", at) + 1]
    assert line.startswith("    if ("), "the reset the null takes out is not gate's first line: %r" % line
    open(path, "w", encoding="utf-8").write(text[:at] + text[at + len(line):])
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def run(kit):
    check, null = kit.check, kit.null
    out = os.path.join(BUILD, "lonenote-heard.f32")
    exe = kit.build("render_cpp")
    broken = unreset()
    codes = kit.preset_codes()

    def render(code, mode, notes, end, tool=exe, width=None):
        """The heard pair, notes as (note, on, off)."""
        lines = [["make", RATE, code, {"midiMode": mode}], ["record", "heard", out]]
        if width is not None: lines.insert(1, ["slider", "stereoWidth", str(width)])  # the player's, no setup's
        ev = sorted([(on, [0x90, n, 100]) for n, on, off in notes] + [(off, [0x80, n, 0]) for n, on, off in notes])
        for t, m in ev: lines += [["to", t], ["midi", *m]]
        lines += [["to", end], ["record", "heard"]]
        script = os.path.join(BUILD, "lonenote.txt")
        with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        subprocess.run([tool, script], check=True, capture_output=True)
        return np.fromfile(out, dtype="<f4").reshape(-1, 2).astype(float)

    def rel(a, b):
        return float(np.sqrt(np.mean((a - b) ** 2)) / np.sqrt(np.mean(a ** 2)))

    def later(x, d):
        """Each lane delayed by d samples, a fraction allowed."""
        k = np.fft.rfftfreq(len(x))
        return np.stack([np.fft.irfft(np.fft.rfft(x[:, c]) * np.exp(-2j * np.pi * k * d), len(x)) for c in (0, 1)], 1)

    def eighth(note):
        return RATE / (8 * 440 * 2 ** ((note - 69) / 12))

    # 1. A saw at Picture nought, seven notes each struck from silence: the
    # ear neither mode turns the same to the bit in Dyad, Mono and Poly.
    notes = [(n, on, on + 0.4) for n, on in PHRASE]
    end = PHRASE[-1][1] + 1.0
    code = setup_code(SAW)
    poly, dyad, mono = (render(code, m, notes, end) for m in ("poly", "dyad", "mono"))
    worst = max(float(np.max(np.abs(dyad[:, 0] - poly[:, 1]))), float(np.max(np.abs(mono[:, 0] - poly[:, 1]))))
    check("a saw's notes, each from silence, the same to the bit in Dyad and Mono as in Poly (the ear neither turns)",
          worst == 0 and np.max(np.abs(poly)) > 0.1, "largest difference %.3g" % worst)
    oc = setup_code(SAW_OSC)
    po, do = render(oc, "poly", notes, end), render(oc, "dyad", notes, end)
    wo = float(np.max(np.abs(do[:, 0] - po[:, 1])))
    check("and with a sub and three unison copies, the same to the bit", wo == 0 and np.max(np.abs(po)) > 0.1,
          "largest difference %.3g" % wo)
    old = render(code, "dyad", notes, end, tool=broken)
    null("with the reset taken out, Dyad's notes start wherever the oscillator had got to",
         rel(old[:, 0], poly[:, 1]) > 0.5, "relative difference %.3f" % rel(old[:, 0], poly[:, 1]))
    # A note in the last one's release keeps its phase running: Dyad's one
    # voice taken over, by design, so its waveform is not Poly's fresh one.
    close = [(60, 0.23, 0.63), (64, 0.70, 1.10)]
    a, b = render(code, "dyad", close, 1.6), render(code, "poly", close, 1.6)
    s = slice(int(0.75 * RATE), int(1.05 * RATE))
    check("but a note struck in the last one's release runs on in Dyad, not from nought",
          rel(a[s, 0], b[s, 1]) > 0.3, "relative difference %.3f" % rel(a[s, 0], b[s, 1]))
    # And what running on is for: a sine struck in the last one's release does
    # not step. A reset there would jump the wave by up to its level in one
    # sample; running on, no step is larger than the sine's own slope at the
    # level around it. Read on the ear neither mode turns over the 20 ms after
    # the key, which lands up to the chord window (10 ms) after it is sent.
    sine = setup_code({"shape": "sine", "pictureAmount": 0})
    x = render(sine, "dyad", close, 1.2)[:, 0]
    at, per = int(0.70 * RATE), int(RATE / (440 * 2 ** ((60 - 69) / 12))) + 1
    w = 2 * np.pi * 440 * 2 ** ((64 - 69) / 12) / RATE   # the higher note's, the steeper
    def steepest(y):
        """The largest one-sample step over the sine's slope at the level within a period of it."""
        return max(abs(y[n + 1] - y[n]) / (w * max(np.max(np.abs(y[n - per:n + per])), 1e-9))
                   for n in range(at, at + int(0.02 * RATE)))
    st = steepest(x)
    check("a sine struck in the last one's release does not step in Dyad: no step past its slope",
          st <= 1.05 and np.max(np.abs(x[at:at + 960])) > 0.05, "steepest %.3f of the slope" % st)
    # The null: half a period cut out at a crest after the key, the jump a reset
    # can make (a quarter, tried first, landed where the two sides met).
    crest = at + 300 + int(np.argmax(np.abs(x[at + 300:at + 300 + per])))
    half = int(round(4 * eighth(64)))
    sj = steepest(np.concatenate([x[:crest], x[crest + half:]]))
    null("with half a period cut out at a crest after the key, it steps", sj > 1.05, "steepest %.3f of the slope" % sj)

    # 2. Harmonic tone and the base, a held C4: the whole pair within one per
    # cent, Dyad's delayed by the eighth Poly's is late.
    span = slice(int((HELD + 0.3) * RATE), int((HELD + 1.8) * RATE))
    held = [(60, HELD, HELD + 2.0)]
    for name, code in (("Harmonic tone", codes["Harmonic tone"]), ("the base", setup_code({}))):
        d, p = render(code, "dyad", held, HELD + 2.5), render(code, "poly", held, HELD + 2.5)
        r = rel(later(d, eighth(60))[span], p[span])
        check("%s held at C4 in Dyad within one per cent of Poly" % name, r < 0.01, "%.4f" % r)
        if name == "Harmonic tone":
            w = render(code, "poly", held, HELD + 2.5, width=100)
            rw = rel(later(d, eighth(60))[span], w[span])
            null("and against Poly at Width 100, a quarter apart, it is not", rw > 0.05, "%.4f" % rw)
            o = render(code, "dyad", held, HELD + 2.5, tool=broken)
            ro = rel(later(o, eighth(60))[span], p[span])
            null("nor with the reset taken out", ro > 0.05, "%.4f" % ro)

    # 3. Breathing sounds, whose loop parts the two within a third of a second:
    # each held C4's level, and its first eight harmonics in each ear, read
    # over 1.5 s. Measured 2 Dec at 0.00 dB and 0.002 (Harmonic tone), 0.22 dB and
    # 0.12 (Slow pad), 0.51 dB and 0.096 (Tidal glass) at the largest over two onsets;
    # the loop's own spread, not a fault, so the bounds stand well over them.
    f0 = 440 * 2 ** ((60 - 69) / 12)
    t = np.arange(span.stop - span.start) / RATE
    def harms(x):
        return np.array([[abs(np.mean(x[span, c] * np.exp(-2j * np.pi * f0 * h * t))) for h in range(1, 9)] for c in (0, 1)])
    def level(x):
        return 20 * np.log10(np.sqrt(np.mean(x[span] ** 2)))
    breathing = [n for n in ("Harmonic tone", "Slow pad", "Tidal glass") if n in codes]
    for name in breathing:
        d, p = render(codes[name], "dyad", held, HELD + 2.5), render(codes[name], "poly", held, HELD + 2.5)
        dl, hd = level(d) - level(p), harms(d) - harms(p)
        hr = float(np.linalg.norm(hd) / np.linalg.norm(harms(p)))
        check("%s held at C4: Dyad's level within 1 dB of Poly's and its harmonics within a quarter" % name,
              abs(dl) < 1 and hr < 0.25, "level %+.2f dB, harmonics %.3f" % (dl, hr))
    # The null: the same reading of Poly a semitone up, which the harmonics of
    # C4 cannot be read off, so the check can see a different sound.
    d = render(codes[breathing[0]], "dyad", held, HELD + 2.5)
    q = render(codes[breathing[0]], "poly", [(61, HELD, HELD + 2.0)], HELD + 2.5)
    hq = float(np.linalg.norm(harms(d) - harms(q)) / np.linalg.norm(harms(q)))
    null("against Poly a semitone up, the harmonics are not within a quarter", hq > 0.25, "%.3f" % hq)
