"""The filter envelope's Amount, ten octaves either way (29 Nov, the owner's):
"I can't go higher than 4, so if I want the filter fully opened when I
initially press the key, it doesn't allow for that." From 2 kHz four octaves
reach past 20 kHz, which is why the first trial at 2 kHz seemed fine; from
200 Hz a full opening takes +6.6, and from 20 Hz +10. The Amount is stored as
it was, in tenths of an octave, so a value inside the old four means what it
did and nothing is migrated: only the range a setup's value is held to grew
(SETUP_FIELDS' `within`, and so the core's schema). What would go wrong, and
what is checked for it:

- the core still holding the Amount to four: a lowpass at 200 Hz with +6.6,
  Attack 0, Velocity nought and Sustain 100 (so the strike's level is held
  long enough to measure) must have its -3 dB point within a few per cent of
  20 kHz, read off the rendered noise against the same noise unfiltered;
  the null is the old cap, +4, which stops near 3.2 kHz;
- a sweep past what the filter can do blowing up or clicking: the swept
  cutoff is held between 10 Hz and 0.45 of the rate (voice.h's `vcfHz`; the
  top read off the render, since svfG's guard at 0.49 behind it would keep
  a lost one clean and only move where fully open is), so
  +10 from 20 kHz plays to the bit what +1 does (both past the top) and -10
  from 20 Hz what -1 does (exactly the floor), both finite and no louder than
  the noise unfiltered; the nulls are a step inside each end, which differ;
- an old code moved: a code with the Amount at 33 and a routing on the
  filter's cutoff (the Amount itself is no destination, page or core) plays
  as the core did before the range grew, held to that core's own fingerprint
  of the render (recorded from c4a2e7b with PIECES_INCLUDE, the figures
  below) and to an Amount of 34, its null, which does not.
"""
import base64, json, os
import numpy as np

RATE = 48000
NOISE = {"shape": "noise", "midiMode": "poly", "pictureAmount": 0, "atk": 0, "sus": 100, "rel": 1, "vcfType": 1,
         "vcfTrack": 0, "vcfAtk": 0, "vcfDec": 300, "vcfSus": 100, "vcfRel": 1, "vcfVel": 0}
# A saw through a swept lowpass, with LFO 1 on the cutoff: what an old code with a sweep and a routing plays.
OLD = {"shape": "ramp", "midiMode": "poly", "pictureAmount": 0, "vcfType": 1, "vcfCut": 500, "vcfTrack": 0,
       "vcfEnvAmt": 33, "vcfAtk": 0, "vcfDec": 300, "vcfSus": 20, "vcfRel": 200, "mod": "lfo1>gen.vcf@0.400", "l0r": 30}
# The core at c4a2e7b's render of OLD (this file's `fingerprint`): before the range grew.
OLD_PRINT = [-2.1396130725597686, -0.40586662667936313, 0.23384757339954376]


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 13}, **setup)).encode()).decode().rstrip("=")


def fingerprint(x):
    """The render's sum, its sum weighted by position, and its largest size: the golden files' sketch."""
    v = x.astype(np.float64).ravel()
    return [float(v.sum()), float((v * np.arange(1, len(v) + 1)).sum() / len(v)), float(np.abs(v).max())]


def run(kit):
    check, null = kit.check, kit.null
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "vcfrange.heard")

    def heard(setup, note=48, vel=64, until=0.9):
        kit.render([["make", RATE, code(setup)], ["record", "heard", where], ["to", 0.2], ["midi", 0x90, note, vel],
                    ["to", until], ["midi", 0x80, note, 0], ["to", until + 0.1], ["record", "heard"]], raw=True)
        return np.fromfile(where, dtype=np.float32).reshape(-1, 2)

    def opened(cut, amt):
        """The -3 dB point of the filtered noise against the same noise unfiltered, held at the strike's level."""
        wet = heard(dict(NOISE, vcfCut=cut, vcfEnvAmt=amt))[int(0.3 * RATE):int(0.9 * RATE), 0].astype(float)
        dry = heard(dict(NOISE, vcfCut=cut, vcfEnvAmt=amt, vcfType=0))[int(0.3 * RATE):int(0.9 * RATE), 0].astype(float)
        n, hop, w = 4096, 2048, np.hanning(4096)
        def psd(x):
            return sum(np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2 for i in range(0, len(x) - n, hop))
        f = np.fft.rfftfreq(n, 1 / RATE)
        gain = 10 * np.log10(psd(wet) / np.maximum(psd(dry), 1e-30))
        # Smoothed over a third of an octave's bins, then the first place it is 3 dB down.
        gain = np.convolve(gain, np.ones(9) / 9, mode="same")
        below = np.nonzero((f > 50) & (gain < -3))[0]
        return float(f[below[0]]) if len(below) else float(f[-1])

    # 200 Hz on the cutoff's thousand steps: 20 * 1000^(333/1000) is 199.5 Hz, and +6.6 is 19.4 kHz.
    full = opened(333, 66)
    check("a lowpass at 200 Hz with +6.6 octaves, Attack 0 and Velocity nought opens to within 5 per cent of 20 kHz on the strike",
          abs(full - 20000) < 1000, "-3 dB at %.0f Hz" % full)
    capped = opened(333, 40)
    null("at the old cap, +4, it stops near 3.2 kHz: the reading sees how far the sweep went",
         abs(capped - 20000) >= 1000 and 2500 < capped < 4000, "-3 dB at %.0f Hz" % capped)

    # Fully open is the filter's own top, 0.45 of the rate (vcfHz), not svfG's guard at 0.49 behind it.
    top = opened(1000, 100)
    check("+10 from 20 kHz opens to the filter's top, 0.45 of the rate, 21.6 kHz, to 2 per cent", abs(top - 0.45 * RATE) < 0.02 * 0.45 * RATE,
          "-3 dB at %.0f Hz" % top)
    null("and the reading can tell it from 0.49 of the rate, svfG's", abs(top - 0.49 * RATE) > 0.02 * 0.45 * RATE)
    # While the key is held: let go, the envelope's millisecond of release crosses the end sooner from +1 than from +10.
    held = slice(int(0.2 * RATE), int(0.9 * RATE))
    rms = lambda x: float(np.sqrt(np.mean(x.astype(float) ** 2)))
    dry = rms(heard(dict(NOISE, vcfCut=1000, vcfType=0))[held])
    for name, cut, far, edge, inside in (("+10 from 20 kHz", 1000, 100, 10, 1), ("-10 from 20 Hz", 0, -100, -10, -5)):
        a, b, c = (heard(dict(NOISE, vcfCut=cut, vcfEnvAmt=v)) for v in (far, edge, inside))
        a, b, c = a[held], b[held], c[held]
        same = float(np.abs(a - b).max())
        check("%s is held at the filter's end while the key is: the same to the bit as %+.1f, finite and no louder than the noise unfiltered"
              % (name, edge / 10), same == 0 and np.isfinite(a).all() and rms(a) <= dry * 1.001,
              "largest difference %g, RMS %.4f against %.4f" % (same, rms(a), dry))
        moved = float(np.abs(c - b).max())
        null("and %+.1f, inside the end, is not, so the comparison sees the clamp" % (inside / 10), moved > 1e-6,
             "largest difference %g" % moved)

    # The strike swept the whole way at once, from the floor to the top: no step bigger than the sound's own.
    saw = dict(NOISE, shape="ramp", vcfCut=0, vcfDec=40, vcfSus=0)
    x = heard(dict(saw, vcfEnvAmt=100))[:, 0].astype(float)
    open_ = heard(dict(saw, vcfType=0))[:, 0].astype(float)
    jump, own = float(np.abs(np.diff(x)).max()), float(np.abs(np.diff(open_)).max())
    check("a saw swept the whole ten octaves in 40 ms moves no further in a sample than the saw unfiltered does",
          np.isfinite(x).all() and jump <= own * 1.05, "largest step %.4f against %.4f" % (jump, own))

    print_ = fingerprint(heard(OLD))
    if os.environ.get("VCFRANGE_PRINT"):
        print("    fingerprint %r" % (print_,))
    agree = OLD_PRINT is not None and all(abs(a - b) <= 1e-9 * max(1, abs(b)) for a, b in zip(print_, OLD_PRINT))
    check("an old code, the Amount at 33 with LFO 1 on the cutoff, plays as the core did before the range grew",
          agree, "%r against %r" % (print_, OLD_PRINT))
    other = fingerprint(heard(dict(OLD, vcfEnvAmt=34)))
    null("and at 34 it does not: the fingerprint sees a tenth of an octave",
         OLD_PRINT is not None and any(abs(a - b) > 1e-6 * max(1, abs(b)) for a, b in zip(other, OLD_PRINT)),
         "%r" % (other,))
