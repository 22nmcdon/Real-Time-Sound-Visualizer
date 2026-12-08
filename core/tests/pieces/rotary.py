"""The Rotary (8 Dec, the owner's, after the rotary speaker's study:
web/docs/rotary-speaker.md, web/docs/listening/rotary/): scope/rotary.h, a
rack module, held by its own numbers. Each check has its null - a known-wrong
case fed to the same check and seen red - as CLAUDE.md asks.

The module alone (rotary_cpp, the study's prototype's command line):

- The port: the core's speaker is the study's prototype (rotary.h beside the
  page) to the bit, on noise and with the speed switched and the brake. The
  null is the core with its horn a centimetre longer, which must differ.
- The research's measures (rotary-and-organ.md, 1(d)), as the study held the
  prototype to them: the rotors' speeds within 3 per cent and their ramps in
  the measured and factory bands; the horn's Doppler r w / c within 10 per
  cent, sinusoidal at the rotor's rate, its level a quarter turn after its
  pitch; the drum's swing 10 dB smaller at 100 Hz than at 500 and its FM under
  a fifth of the horn's; the crossover 6 dB down at 800 Hz, 12 dB an octave
  each way, summing flat; and the mono fold under 2 dB at every Width. Each
  with the study's nulls.
- What it costs: under half a per cent of a core at 48 kHz, one pair; the
  null is the same reading held to a tenth of that.

In the instrument (render_cpp):

- Off is off: a rack holding the Rotary at a Mix of nought plays to the bit
  what the same rack without it plays. The null is a Mix of one per cent.
- Every 5 per cent of Mix, Speed and Width changes a sine and an organ chord
  by at least -50 dB of the dry (Orbit's rule, the owner's of 1 Dec). The null
  is a step to the same value, which changes nothing.
- No clicks by the core's rule (pieces/clicks.py, above 15 kHz and 4 to
  15 kHz) while the speed is switched, the brake is pressed and let off, and
  Mix and Width are turned over a held chord and a line. The null is a step
  laid into the output.
- The figure: a sine's line, drawn, turns through more than 20 degrees at
  chorale and at tremolo. The null is the brake.
- Scan reads the swing: with Scan reading the figure, the table it plays
  moves most at a rotor's rate, chorale and tremolo, and five times as much
  as braked. The null is the brake.
- The rotors as the face is told them (Instrument::rotorsServed) arrive at
  their speeds; a routing on Speed moves them; none is served for a rack
  without a Rotary.
- The hands: with the upper hand's own Rotary at tremolo and the lower's at
  chorale, each hand's figure swings at its own rate. The null is the hands
  linked, which swing alike.
- The headings: braked, the speaker is still - with the loop open (Scan at
  nought), no bank preset's held note moves more than it does without it, by
  honestytest.py's measure on the drawn pair. With Scan as shipped the loop
  can move one by itself (the Drawbar organ reads Breathing braked), which is
  reported and not held: the owner's rule of 17 Nov.
"""
import base64, hashlib, json, os, subprocess, sys
import numpy as np
from pieces.kit import BUILD, CORE, HERE, INCLUDE
from pieces.clicks import clicks as count_clicks, low_clicks

FS = 48000
ROOT = os.path.dirname(CORE)
STUDY = os.path.join(ROOT, "web", "docs", "listening", "rotary")


# ---------------------------------------------------------------- the module alone
def tool(kit):
    return kit.build("rotary_cpp")


def prototype():
    """The study's prototype, built once."""
    exe = os.path.join(BUILD, "rotary_prototype")
    src = os.path.join(STUDY, "rotary_cli.cpp")
    if not os.path.exists(exe) or os.path.getmtime(exe) < max(os.path.getmtime(src), os.path.getmtime(os.path.join(STUDY, "rotary.h"))):
        subprocess.run(["g++", "-std=c++17", "-O2", "-include", "algorithm", src, "-o", exe], check=True)
    return exe


def through(exe, x, settings=None, changes=None):
    args = ["%s=%s" % (k, float(v)) for k, v in (settings or {}).items()]
    args += ["@%s:%s=%s" % (t, k, float(v)) for t, k, v in (changes or [])]
    tag = hashlib.sha1((exe + json.dumps(args) + hashlib.sha1(np.ascontiguousarray(x).tobytes()).hexdigest()).encode()).hexdigest()[:16]
    a, b = (os.path.join(BUILD, "rotary-%s-%s.f32" % (p, tag)) for p in ("in", "out"))
    x.astype(np.float32).tofile(a)
    subprocess.run([exe, a, b] + args, check=True)
    y = np.fromfile(b, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    for p in (a, b): os.remove(p)
    return y


def stereo(m): return np.stack([m, m], axis=1)
def sine(hz, seconds, amp=0.3): return amp * np.sin(2 * np.pi * hz * np.arange(int(seconds * FS)) / FS)


def pink(seconds, seed=1, amp=0.1):
    n = int(seconds * FS)
    spec = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / FS)
    spec[1:] /= np.sqrt(f[1:]); spec[0] = 0
    y = np.fft.irfft(spec, n)
    return amp * y / np.sqrt((y ** 2).mean())


def analytic(x):
    n = len(x)
    h = np.zeros(n); h[0] = 1
    if n % 2 == 0: h[n // 2] = 1; h[1:n // 2] = 2
    else: h[1:(n + 1) // 2] = 2
    return np.fft.ifft(np.fft.fft(x) * h)


def smooth(x, hz):
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / FS)
    w = np.clip(np.log2(2 * hz / np.maximum(f, 1e-9)), 0, 1)
    w = 0.5 - 0.5 * np.cos(np.pi * w); w[0] = 1
    return np.fft.irfft(np.fft.rfft(x) * w, n)


def envelope(x, hz=60): return smooth(np.abs(analytic(x)), hz)
def inst_freq(x, hz=60): return smooth(np.gradient(np.unwrap(np.angle(analytic(x)))) * FS / (2 * np.pi), hz)


def rates(y, floor_hz=0.3):
    """The rotor's rate off the level's swing: a turn between upward crossings of the envelope less its own slow mean."""
    e = envelope(y[:, 0], 30)
    e = e - smooth(e, floor_hz)
    up = np.where((e[:-1] < 0) & (e[1:] >= 0))[0]
    t = (up + (-e[up]) / (e[up + 1] - e[up])) / FS
    keep = [t[0]] if len(t) else []
    for v in t[1:]:
        if v - keep[-1] > 0.05: keep.append(v)
    t = np.array(keep)
    return (t[1:] + t[:-1]) / 2, 1 / np.diff(t)


def steady(ts, rs, a, b):
    sel = (ts >= a) & (ts <= b)
    return float(np.median(rs[sel])) if sel.any() else float("nan")


def first_reach(ts, rs, start, test):
    for i in range(len(ts)):
        if ts[i] > start and test(rs[i]):
            if i == 0 or ts[i - 1] <= start: return ts[i] - start
            lo, hi = rs[i - 1], rs[i]
            for f in np.linspace(0, 1, 101):
                if test(lo + (hi - lo) * f): return ts[i - 1] + (ts[i] - ts[i - 1]) * f - start
    return float("inf")


def within(v, want, tol): return abs(v - want) <= tol * want


RAMP = [(6.0, "speed", 1), (18.0, "speed", 0)]


def ramp(exe, hz, base, over, slow, fast, floor_hz):
    s = dict(base); s.update(over or {})
    y = through(exe, stereo(sine(hz, 32)), s, RAMP)
    ts, rs = rates(y, floor_hz)
    return {"slow": steady(ts, rs, 2.5, 6), "fast": steady(ts, rs, 13, 18), "back": steady(ts, rs, 26, 32),
            "rise": first_reach(ts, rs, 6.0, lambda r: r >= slow + 0.9 * (fast - slow)),
            "fall": first_reach(ts, rs, 18.0, lambda r: r <= slow * 1.10)}


def horn_ok(h, fast=6.70, slow=0.80):
    return within(h["slow"], slow, 0.03) and within(h["fast"], fast, 0.03) and within(h["back"], slow, 0.03) and 1.0 <= h["rise"] <= 1.8


def drum_ok(d, fast=5.70, slow=0.67):
    return (within(d["slow"], slow, 0.03) and within(d["fast"], fast, 0.03) and within(d["back"], slow, 0.03)
            and 4.0 <= d["rise"] <= 7.0 and 5.0 <= d["fall"] <= 8.0)


def fit_at(x, hz):
    t = np.arange(len(x)) / FS
    A = np.stack([np.ones_like(t), np.cos(2 * np.pi * hz * t), np.sin(2 * np.pi * hz * t)], 1)
    c, *_ = np.linalg.lstsq(A, x, rcond=None)
    fit = A @ c
    return float(np.hypot(c[1], c[2])), float(np.degrees(np.arctan2(-c[2], c[1]))), float(1 - ((x - fit) ** 2).mean() / max(((x - x.mean()) ** 2).mean(), 1e-30))


def doppler(exe, over=None):
    s = dict(speed=1, drum=0, reflections=0); s.update(over or {})
    y = through(exe, stereo(sine(3000, 6)), s)
    m = (y[:, 0] + y[:, 1]) / 2
    seg = slice(2 * FS, 5 * FS)
    rate = float(np.median(rates(y[seg])[1]))
    famp, fph, share = fit_at(inst_freq(m, 80)[seg], rate)
    _, eph, _ = fit_at(envelope(m, 80)[seg], rate)
    return {"rate": rate, "dev": famp / 3000, "share": share, "lead": (fph - eph) % 360}


def doppler_ok(d, r=0.20):
    return within(d["dev"], r * 2 * np.pi * d["rate"] / 343.0, 0.10) and d["share"] >= 0.9 and 65 <= d["lead"] <= 115


def am_depth(y):
    e = envelope(y[:, 0], 40)[2 * FS:5 * FS]
    return float(20 * np.log10(e.max() / e.min()))


def drum_band(exe, over=None):
    s = dict(speed=1); s.update(over or {})
    a100 = am_depth(through(exe, stereo(sine(100, 6)), dict(s, horn=0)))
    a500 = am_depth(through(exe, stereo(sine(500, 6)), dict(s, horn=0)))
    y = through(exe, stereo(sine(400, 6)), dict(s, horn=0))
    seg = slice(2 * FS, 5 * FS)
    f = inst_freq((y[:, 0] + y[:, 1]) / 2, 40)[seg]
    fm = fit_at(f, float(np.median(rates(y[seg])[1])))[0] / 400
    return {"am100": a100, "am500": a500, "fm400": fm, "horn": doppler(exe, {k: v for k, v in s.items() if k != "speed"})["dev"]}


def band_ok(d): return d["am100"] <= d["am500"] - 10 and d["fm400"] < d["horn"] / 5


def crossover(exe, over=None):
    path = os.path.join(BUILD, "rotary-xover.f32")
    subprocess.run([exe, "--probe", "xover", path] + ["%s=%s" % kv for kv in (over or {}).items()], check=True)
    h = np.fromfile(path, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(path)
    f = np.fft.rfftfreq(len(h), 1 / FS)
    lo, hi = np.fft.rfft(h[:, 0]), np.fft.rfft(h[:, 1])
    db = lambda v: 20 * np.log10(np.abs(v) + 1e-30)
    at = lambda spec, hz: float(np.interp(hz, f, db(spec)))
    band = (f > 100) & (f < 5000)
    return {"lo6": float(np.interp(-6, db(lo)[band][::-1], f[band][::-1])), "hi6": float(np.interp(-6, db(hi)[band], f[band])),
            "loSlope": at(lo, 6400) - at(lo, 3200), "hiSlope": at(hi, 100) - at(hi, 50),
            "flat": float(np.max(np.abs(db(lo + hi)[(f > 20) & (f < 20000)])))}


def crossover_ok(x):
    return (within(x["lo6"], 800, 0.05) and within(x["hi6"], 800, 0.05) and abs(x["loSlope"] + 12) <= 1.5
            and abs(x["hiSlope"] - 12) <= 1.5 and x["flat"] < 0.1)


THIRDS = 1000 * 2 ** (np.arange(-15, 13) / 3)


def thirds(x, nfft=8192):
    w = np.hanning(nfft)
    p = np.mean([np.abs(np.fft.rfft(x[s:s + nfft] * w)) ** 2 for s in range(0, len(x) - nfft + 1, nfft // 2)], axis=0)
    f = np.fft.rfftfreq(nfft, 1 / FS)
    return np.array([p[(f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))].sum() for fc in THIRDS])


def mono_deficit(y):
    pm = thirds((y[:, 0] + y[:, 1]) / 2)
    ps = (thirds(y[:, 0]) + thirds(y[:, 1])) / 2
    return float((10 * np.log10(ps / np.maximum(pm, 1e-30))).max())


# ---------------------------------------------------------------- in the instrument
def code(setup):
    return base64.b64encode(json.dumps(dict(setup, v=17), separators=(",", ":")).encode()).decode().rstrip("=")


def presets():
    from pieces.kit import bank_today
    lib, base = bank_today(os.path.join(INCLUDE))
    return {e[0]: e[1] for sec in lib for e in sec[1]}, base


RACK = "pl1 sp1 eq1 ph1 ch1 dl1 ro1 rv1"


def render(kit, setup, events, end, record="prelimit", lead=1.0, more=None):
    """The instrument playing `events` (seconds from `lead`), recorded from `lead`: the heard pair before the limiter, or
    the picture's lanes. A setup in version 17's names."""
    tag = hashlib.sha1(json.dumps([setup, events, end, record, more], sort_keys=True).encode()).hexdigest()[:16]
    path = os.path.join(BUILD, "rotary-r-%s.f32" % tag)
    L = [["make", FS, code(setup)], ["to", lead], ["record", record, path]]
    for t, m in sorted(events, key=lambda e: (e[0], e[1][0] == 0x90)): L += [["to", round(lead + t, 5)], m if m[0] in ("slider", "control") else ["midi", *m]]
    for line in more or []: L.append(line)
    L += [["to", lead + end], ["record", record]]
    kit.render(L, raw=True)
    width = 6 if record == "lanes" else 2
    y = np.fromfile(path, dtype=np.float32).reshape(-1, width).astype(np.float64)
    os.remove(path)
    return y


def tilt_range(y):
    n = int(0.01 * FS)
    out = []
    for s in range(0, len(y) - n + 1, n):
        a, b = y[s:s + n, 0], y[s:s + n, 1]
        out.append(0.5 * np.degrees(np.arctan2(2 * (a * b).mean(), (a * a).mean() - (b * b).mean())))
    out = np.array(out)
    return float(np.percentile(out, 98) - np.percentile(out, 2))


def db_of(a, ref): return float(10 * np.log10(max((a ** 2).sum(), 1e-30) / max((ref ** 2).sum(), 1e-30)))


# honestytest's movement: 4096 samples, Hann, 48 fifth-octave bands from 40 Hz labelled at 44.1 kHz, the powers added.
HN, HGAP = 4096, 12000
_hann = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(HN) / (HN - 1))
_f = np.arange(HN // 2) * 44100 / HN
_band = np.full(HN // 2, -1)
_band[1:] = np.where(_f[1:] >= 40, np.minimum(47, np.floor(np.log2(np.maximum(_f[1:], 1e-9) / 40) * 5)), -1)


def _spec(x, y):
    p = np.abs(np.fft.fft(x * _hann)[:HN // 2]) ** 2 + np.abs(np.fft.fft(y * _hann)[:HN // 2]) ** 2
    b = np.bincount(_band[_band >= 0].astype(int), weights=p[_band >= 0], minlength=48)
    return np.sqrt(b / b.sum()) if b.sum() > 0 else b


def movement(l, r, a, b):
    out, k = [], int(a * FS) + HN + HGAP
    while k <= int(b * FS):
        w, v = l[k - HN - HGAP:k], r[k - HN - HGAP:k]
        out.append(float(np.sqrt(((_spec(w[HGAP:], v[HGAP:]) - _spec(w[:HN], v[:HN])) ** 2).sum())))
        k += HGAP
    return float(np.mean(out)) if out else 0.0


def heading(early, late):
    if early >= 0.008 and late <= 0.015 and late <= early / 2: return "Settled"
    if late >= 0.019: return "Breathing"
    return "neither"


def run(kit):
    check, null = kit.check, kit.null
    exe = tool(kit)

    # --- the port ---
    x = np.stack([pink(6), pink(6, seed=3)], 1)
    changes = [(1.5, "speed", 1), (3.0, "brake", 1), (4.5, "brake", 0)]
    core = through(exe, x, None, changes)
    proto = through(prototype(), x, None, changes)
    check("the core's Rotary is the study's prototype to the bit, the speed switched and the brake pressed and let off",
          np.array_equal(core.astype(np.float32), proto.astype(np.float32)), "largest difference %.3g" % np.abs(core - proto).max())
    other = through(exe, x, {"hornR": 0.21}, changes)
    null("a horn a centimetre longer differs", not np.array_equal(other.astype(np.float32), proto.astype(np.float32)),
         "largest difference %.3g" % np.abs(other - proto).max())

    # --- the research's measures ---
    h = ramp(exe, 4000, {"drum": 0, "reflections": 0}, None, 0.80, 6.70, 0.3)
    check("the horn at 0.80 and 6.70 Hz within 3 per cent, 90 per cent of tremolo in 1.0 to 1.8 s (at 4 kHz, the direct path)",
          horn_ok(h), ", ".join("%s %.3f" % kv for kv in h.items()))
    for over, what in (({"hornFast": 7.2}, "a horn at 7.2 Hz"), ({"hornRise": 1.2}, "a horn twice as slow to rise")):
        w = ramp(exe, 4000, {"drum": 0, "reflections": 0}, over, 0.80, 6.70, 0.3)
        null(what, not horn_ok(w), ", ".join("%s %.3f" % kv for kv in w.items()))
    d = ramp(exe, 400, {"horn": 0}, None, 0.67, 5.70, 0.25)
    check("the drum at 0.67 and 5.70 Hz within 3 per cent, up in 4 to 7 s, down to within 10 per cent of chorale in 5 to 8 s",
          drum_ok(d), ", ".join("%s %.3f" % kv for kv in d.items()))
    for over, what in (({"drumFall": 0.6}, "a drum that slows in a third of the time"), ({"drumRise": 0.9}, "a drum as quick as the horn")):
        w = ramp(exe, 400, {"horn": 0}, over, 0.67, 5.70, 0.25)
        null(what, not drum_ok(w), ", ".join("%s %.3f" % kv for kv in w.items()))
    dp = doppler(exe)
    check("the horn's Doppler at 3 kHz is r w / c within 10 per cent, sinusoidal at the rotor's rate, its level a quarter turn after its pitch",
          doppler_ok(dp), "%.3f%% against %.3f%%, %.0f%% at the rate, level %.0f degrees after" % (
              100 * dp["dev"], 100 * 0.2 * 2 * np.pi * dp["rate"] / 343, 100 * dp["share"], dp["lead"]))
    for over, what in (({"hornR": 0.26}, "a 0.26 m horn read against 0.20 m's law"), ({"pointInward": 1}, "a horn pointing at its axis"),
                       ({"doppler": 0}, "no Doppler")):
        w = doppler(exe, over)
        null(what, not doppler_ok(w), "%.3f%%, level %.0f degrees after" % (100 * w["dev"], w["lead"]))
    db = drum_band(exe)
    check("the drum's swing at 100 Hz 10 dB under 500 Hz's, its FM at 400 Hz under a fifth of the horn's at 3 kHz", band_ok(db),
          "%.1f and %.1f dB; %.3f%% against %.3f%%" % (db["am100"], db["am500"], 100 * db["fm400"], 100 * db["horn"]))
    for over, what in (({"noSplit": 1}, "the swing over the drum's whole band"), ({"drumMs": 0.6}, "a drum with a horn's Doppler")):
        w = drum_band(exe, over)
        null(what, not band_ok(w), "%.1f and %.1f dB; %.3f%%" % (w["am100"], w["am500"], 100 * w["fm400"]))
    xo = crossover(exe)
    check("the crossover 6 dB down at 800 Hz within 5 per cent each way, 12 dB an octave, summing flat", crossover_ok(xo),
          "%.0f and %.0f Hz, %.1f and %+.1f dB an octave, flat to %.4f dB" % (xo["lo6"], xo["hi6"], xo["loSlope"], xo["hiSlope"], xo["flat"]))
    w = crossover(exe, {"xover": 900})
    null("a crossover at 900 Hz", not crossover_ok(w), "%.0f and %.0f Hz" % (w["lo6"], w["hi6"]))
    folds = {wd: mono_deficit(through(exe, stereo(pink(12)), {"speed": 1, "width": wd})[FS:11 * FS]) for wd in (0.25, 0.5, 0.75, 1.0)}
    check("the mono fold on pink noise at tremolo: the worst third of an octave under 2 dB at every Width", max(folds.values()) < 2,
          "; ".join("Width %d %.2f dB" % (100 * k, v) for k, v in folds.items()))
    late = stereo(pink(12)); late[:, 1] = np.roll(late[:, 1], int(0.001 * FS))
    null("a pair with the right a millisecond late", mono_deficit(late[FS:11 * FS]) >= 2, "%.2f dB" % mono_deficit(late[FS:11 * FS]))
    reads = [float(subprocess.run([exe, "--bench", "3", "speed=1"], check=True, capture_output=True, text=True).stdout.split()[2]) for _ in range(5)]
    least = min(reads)
    check("the cost under half a per cent of a core at 48 kHz, one pair (the least of five reads, each the least of three one-second rounds)",
          least < 0.005, "%.3f%%" % (100 * least))
    null("the same reading held to a tenth of that", not least < 0.0005, "%.3f%%" % (100 * least))

    # --- in the instrument ---
    bank, base = presets()
    organ = dict(base, **bank["Drawbar organ"])
    chord_ev = [(0.0, [0x90, n, 100]) for n in (48, 55, 64, 67)]
    dry = render(kit, dict(organ, rack=RACK), chord_ev, 3.0)
    off = render(kit, dict(organ, rack=RACK, **{"ro1.mix": 0}), chord_ev, 3.0)
    plain = render(kit, dict(organ), chord_ev, 3.0)
    check("a rack holding the Rotary at a Mix of nought plays to the bit what the rack without it plays", np.array_equal(off, plain),
          "largest difference %.3g" % np.abs(off - plain).max())
    one = render(kit, dict(organ, rack=RACK, **{"ro1.mix": 1}), chord_ev, 3.0)
    null("a Mix of one per cent", not np.array_equal(one, plain), "largest difference %.3g" % np.abs(one - plain).max())
    del dry

    sine_setup = dict(base)
    worst = {}
    seg = slice(int(1.0 * FS), int(3.0 * FS))
    for snd, setup, ev in (("sine", sine_setup, [(0.0, [0x90, 57, 100])]), ("organ chord", organ, chord_ev)):
        plain = render(kit, setup, ev, 3.0)[seg]
        for knob, rest in (("mix", {"ro1.speed": 100}), ("speed", {"ro1.mix": 100}), ("width", {"ro1.mix": 100, "ro1.speed": 100})):
            ys = [render(kit, dict(setup, rack=RACK, **rest, **{"ro1." + knob: 5 * i}), ev, 3.0)[seg] for i in range(21)]
            if knob == "mix": ys[0] = plain
            steps = [db_of(ys[i] - ys[i - 1], plain) for i in range(1, 21)]
            worst["%s, %s" % (knob, snd)] = min(steps)
    check("every 5 per cent of Mix, Speed and Width changes a sine and an organ chord by at least -50 dB of the dry", min(worst.values()) > -50,
          "; ".join("%s %.1f dB" % kv for kv in worst.items()))
    same = render(kit, dict(organ, rack=RACK, **{"ro1.mix": 100, "ro1.width": 40}), chord_ev, 3.0)[seg]
    null("a step to the same value", db_of(same - same, same) <= -50, "%.1f dB" % db_of(same - same, same))

    # Clicks, by the core's rule, the controls moved as a hand moves them.
    line_ev = [(0.1 + 0.25 * i, [0x90, n, 100]) for i, n in enumerate([60, 62, 64, 67, 69, 67, 64, 62] * 3)]
    line_ev += [(0.1 + 0.25 * i + 0.23, [0x80, n, 0]) for i, n in enumerate([60, 62, 64, 67, 69, 67, 64, 62] * 3)]
    hands = [(0.6, ["slider", "ro1-speed", "100"]), (2.2, ["control", "ro1-brake", True]), (3.4, ["control", "ro1-brake", False]),
             (4.0, ["slider", "ro1-speed", "0"]), (4.6, ["slider", "ro1-mix", "30"]), (5.0, ["slider", "ro1-mix", "100"]),
             (5.4, ["slider", "ro1-width", "100"]), (5.8, ["slider", "ro1-width", "0"])]
    counts = {}
    for name, ev, end in (("an organ chord", chord_ev + [(6.3, [0x80, n, 0]) for n in (48, 55, 64, 67)], 6.6), ("an organ line", line_ev, 6.6)):
        y = render(kit, dict(organ, rack=RACK, **{"ro1.mix": 100}), ev + hands, end).astype(np.float32)
        notes = [(t, m) for t, m in ev]
        counts[name] = (len(count_clicks(y, FS, events=notes)), len(low_clicks(y, FS, notes)))
    check("no clicks by the core's rule while the speed is switched, the brake pressed and let off, and Mix and Width turned",
          all(a + b == 0 for a, b in counts.values()), "; ".join("%s %d and %d" % (k, a, b) for k, (a, b) in counts.items()))
    y = render(kit, dict(organ, rack=RACK, **{"ro1.mix": 100}), line_ev, 6.6).astype(np.float32).copy()
    y[int(2.13 * FS):, 0] += 0.02
    null("a step of 0.02 laid into the output", len(count_clicks(y, FS, events=line_ev)) > 0, "%d" % len(count_clicks(y, FS, events=line_ev)))

    # The figure, drawn: lanes 0 and 1 are the lower hand's picture pair.
    note = [(0.0, [0x90, 57, 100])]
    tilts = {}
    for name, s in (("chorale", {"ro1.speed": 0}), ("tremolo", {"ro1.speed": 100}), ("braked", {"ro1.brake": True})):
        lanes = render(kit, dict(base, rack=RACK, **{"ro1.mix": 100}, **s), note, 4.0, record="lanes")
        tilts[name] = tilt_range(lanes[int(2 * FS):, :2])
    check("the figure swings: a sine's line, drawn, turns through more than 20 degrees at chorale and at tremolo",
          tilts["chorale"] > 20 and tilts["tremolo"] > 20, "; ".join("%s %.1f" % kv for kv in tilts.items()))
    null("braked, the line stays where it is", not tilts["braked"] > 20, "%.1f degrees" % tilts["braked"])

    # Scan reads the swing.
    def scan_moves(s):
        setup = dict(base, oscScan=60, display="xy", persistence="0.12", rack=RACK, **{"ro1.mix": 100}, **s)
        out = kit.render([["make", FS, code(setup)], ["to", 2.0], ["midi", 0x90, 57, 100], ["to", 3.0], ["every", 0.01, "table", "rotors"],
                          ["to", 9.0]], raw=True)
        tabs, rot = [], None
        for line in out.split("\n"):
            w = line.split()
            if len(w) > 2 and w[0] == "table" and w[1] == "A" and w[2] != "-": tabs.append([float(v) for v in w[2:]])
            if w and w[0] == "rotors": rot = [float(v) for v in w[1:]]
        f = np.array([np.abs(np.fft.rfft(t))[1:4].sum() for t in tabs])
        f = f - f.mean()
        sp = np.abs(np.fft.rfft(f * np.hanning(len(f))))
        fr = np.fft.rfftfreq(len(f), 0.01)
        sel = (fr > 0.3) & (fr < 12)
        return float(fr[sel][np.argmax(sp[sel])]), float(f.std()), rot
    moves = {name: scan_moves(s) for name, s in (("chorale", {"ro1.speed": 0}), ("tremolo", {"ro1.speed": 100}), ("braked", {"ro1.brake": True}))}
    at_rate = lambda name: any(within(moves[name][0], r, 0.1) for r in moves[name][2][:2])
    check("Scan reads the swing: the table it plays moves most at a rotor's rate, chorale and tremolo, and five times as much as braked",
          at_rate("chorale") and at_rate("tremolo") and min(moves["chorale"][1], moves["tremolo"][1]) > 5 * moves["braked"][1],
          "; ".join("%s at %.2f Hz, %.1f (rotors %.2f, %.2f)" % (k, v[0], v[1], v[2][0], v[2][1]) for k, v in moves.items()))
    null("braked, the table moves less than a fifth as much", not moves["braked"][1] > min(moves["chorale"][1], moves["tremolo"][1]) / 5,
         "%.1f against %.1f" % (moves["braked"][1], min(moves["chorale"][1], moves["tremolo"][1])))

    # The rotors the face is told: arrived, routed, and none without a Rotary.
    def rotors(setup, at):
        out = kit.render([["make", FS, code(setup)], ["to", at], ["read", "rotors"]], raw=True)
        return [float(v) for v in [l for l in out.split("\n") if l.startswith("rotors")][0].split()[1:]]
    r = rotors(dict(base, rack=RACK, **{"ro1.mix": 100, "ro1.speed": 100}), 3.0)
    check("the face is told the rotors at their speeds: 6.70 and 5.70 Hz at tremolo", within(r[0], 6.70, 0.01) and within(r[1], 5.70, 0.01),
          "%.3f and %.3f Hz" % (r[0], r[1]))
    none = rotors(dict(base), 1.0)
    null("a rack without a Rotary is told none", none == [-1, -1, -1, -1], str(none))
    routed = dict(base, rack=RACK, mod="lfo1>fx.ro1.speed@1", **{"ro1.mix": 100, "ro1.speed": 0})
    seen = []
    for t in np.arange(1.0, 9.0, 0.5): seen.append(rotors(routed, float(t))[0])
    check("a routing on Speed moves the rotors", max(seen) - min(seen) > 1.0, "the horn from %.2f to %.2f Hz" % (min(seen), max(seen)))
    still = [rotors(dict(base, rack=RACK, **{"ro1.mix": 100}), float(t))[0] for t in (1.0, 5.0)]
    null("without the routing they stay at chorale", not (max(still) - min(still) > 1.0), "%.2f to %.2f Hz" % (min(still), max(still)))

    # The hands: a split, the upper hand's own Rotary at tremolo.
    split = dict(base, layers="split", splitAt=60, layerPair="each", bShape="sine", bPlane=True, rack=RACK,
                 **{"ro1.mix": 100, "ro1.speed": 0, "ro1.speed.b": 100})
    both = [(0.0, [0x90, 48, 100]), (0.0, [0x90, 72, 100])]
    lanes = render(kit, split, both, 4.0, record="lanes")
    def rate_of(pair):
        e = envelope(pair[:, 0], 30)[int(1.5 * FS):]
        e = e - e.mean()
        sp = np.abs(np.fft.rfft(e * np.hanning(len(e))))
        fr = np.fft.rfftfreq(len(e), 1 / FS)
        sel = (fr > 0.3) & (fr < 12)
        return float(fr[sel][np.argmax(sp[sel])])
    lower, upper = rate_of(lanes[:, 0:2]), rate_of(lanes[:, 2:4])
    check("each hand's own Rotary: the lower hand's figure swings at chorale, the upper's at tremolo", lower < 1.5 and upper > 4.5,
          "%.2f and %.2f Hz" % (lower, upper))
    linked = dict(split); linked.pop("ro1.speed.b")
    lanes = render(kit, linked, both, 4.0, record="lanes")
    l2, u2 = rate_of(lanes[:, 0:2]), rate_of(lanes[:, 2:4])
    null("linked, the hands swing alike", not (l2 < 1.5 and u2 > 4.5), "%.2f and %.2f Hz" % (l2, u2))

    # The headings. Braked, the speaker itself is still: with the loop open (Scan at nought), every bank preset's
    # held note moves no more than it does without the Rotary. With Scan as shipped the loop reads the figure the
    # braked cabinet colours, and that can move a held note by itself: found on the Drawbar organ (8 Dec), which
    # reads Breathing under the brake, the loop's doing and not the speaker's, under the owner's rule of 17 Nov that
    # a module a preset does not contain may take it under the other heading. Reported here, not held.
    still, read, moved = [], [], []
    for name, p in bank.items():
        notes = [48, 67] if name == "Crossed hands" else [48, 55] if name == "Turning fifths" else [60]
        ev = [(0.0, [0x90, n, 100]) for n in notes] + [(10.0, [0x80, n, 0]) for n in notes]
        # Open means both ways round the loop: Scan reading the figure and the Picture pushing from it. With Scan
        # alone at nought, Crossed hands' picture (96, each hand pushed by the other's figure) still closed it, and
        # the braked cabinet's colouring moved a held chord through the pushes - the loop again, not the speaker.
        open_ = dict(p, oscScan=0, bScan=0, pictureAmount=0, bPictureAmount=0)
        lates = []
        for s in (dict(base, **open_), dict(base, **open_, rack=RACK, **{"ro1.mix": 100, "ro1.brake": True})):
            lanes = render(kit, s, ev, 10.0, record="lanes")
            l, r = lanes[:, 0] + lanes[:, 2], lanes[:, 1] + lanes[:, 3]
            lates.append(movement(l, r, 7.0, 10.0))
        read.append("%s %.4f/%.4f" % (name, lates[0], lates[1]))
        if lates[1] > lates[0] + 0.002: still.append(name)
        heads = []
        for s in (dict(base, **p), dict(base, **p, rack=RACK, **{"ro1.mix": 100, "ro1.brake": True})):
            lanes = render(kit, s, ev, 10.0, record="lanes")
            l, r = lanes[:, 0] + lanes[:, 2], lanes[:, 1] + lanes[:, 3]
            heads.append(heading(movement(l, r, 0.3, 2.0), movement(l, r, 7.0, 10.0)))
        if heads[0] != heads[1]: moved.append("%s %s to %s" % (name, heads[0], heads[1]))
    check("braked, the speaker is still: with the loop open, no bank preset's held note moves more than without it (late, within 0.002)",
          not still, "; ".join(read))
    print("    braked with Scan as shipped, the loop moves: %s" % ("; ".join(moved) or "none"))
    spun = dict(base, **dict(bank["Drawbar organ"], oscScan=0, bScan=0, pictureAmount=0, bPictureAmount=0), rack=RACK, **{"ro1.mix": 100})
    lanes = render(kit, spun, [(0.0, [0x90, 60, 100]), (10.0, [0x80, 60, 0])], 10.0, record="lanes")
    late = movement(lanes[:, 0], lanes[:, 1], 7.0, 10.0)
    null("spinning at chorale, the same reading of an open-loop held note moves", late > 0.002 + 0.0011, "late %.4f" % late)
