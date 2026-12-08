"""The prototype held to the research's measures (web/docs/research/rotary-and-organ.md,
1(d)), each with its null: a known-wrong case fed to the same check and seen red, as
CLAUDE.md asks before a check is believed. Then clicks by the core's rule, the cost,
every step of each knob, and what the speaker does to the picture.

    python3 web/docs/listening/rotary/measures.py          # results.json, and a line a check

Every reading is off the sound the prototype makes, never off its state.
"""
import json, os, subprocess, sys
import numpy as np
import common as C

FS = C.FS
OUT = {}
FAILS = []


def check(name, ok, detail):
    print("%s  %s: %s" % ("ok  " if ok else "FAIL", name, detail))
    OUT.setdefault("checks", []).append({"name": name, "ok": bool(ok), "detail": detail})
    if not ok:
        FAILS.append(name)


def null(name, red, detail):
    """A null passes when the check it stands for goes red on a known-wrong case."""
    print("%s  null, %s: %s" % ("ok  " if red else "FAIL", name, detail))
    OUT.setdefault("nulls", []).append({"name": name, "red": bool(red), "detail": detail})
    if not red:
        FAILS.append("null: " + name)


# ---------------------------------------------------------------- 1. speed and ramp
def rates(y, ch=0, floor_hz=0.3):
    """The rotor's rate through the run, off the level's swing: the envelope (smoothed
    to 30 Hz), less its own slow mean, crossing upwards once a turn. Each turn's rate
    at its middle: (times, rates)."""
    e = C.envelope(y[:, ch], 30)
    e = e - C.smooth(e, floor_hz)
    up = np.where((e[:-1] < 0) & (e[1:] >= 0))[0]
    # Each crossing to the sample's fraction.
    t = (up + (-e[up]) / (e[up + 1] - e[up])) / FS
    # Crossings closer than a third of the fastest turn are ripple, not turns.
    keep = [t[0]] if len(t) else []
    for v in t[1:]:
        if v - keep[-1] > 0.05:
            keep.append(v)
    t = np.array(keep)
    return (t[1:] + t[:-1]) / 2, 1 / np.diff(t)


def steady(ts, rs, a, b):
    sel = (ts >= a) & (ts <= b)
    return float(np.median(rs[sel])) if sel.any() else float("nan")


def first_reach(ts, rs, start, test):
    """The first moment after `start` that `test` holds of the rate, interpolated
    between the turns' middles."""
    for i in range(len(ts)):
        if ts[i] > start and test(rs[i]):
            if i == 0 or ts[i - 1] <= start:
                return ts[i] - start
            # Between this turn's middle and the last's, where the rate crossed.
            lo, hi = rs[i - 1], rs[i]
            for f in np.linspace(0, 1, 101):
                if test(lo + (hi - lo) * f):
                    return ts[i - 1] + (ts[i] - ts[i - 1]) * f - start
    return float("inf")


RAMP = [(6.0, "speed", 1), (18.0, "speed", 0)]  # chorale to 6 s, tremolo to 18 s, chorale to 32 s
RAMP_END = 32


def ramp_run(hz, over):
    x = C.stereo(C.sine(hz, RAMP_END))
    return C.rotary(x, dict(over), RAMP)


def horn_ramp(over=None):
    # The horn's direct path alone: its three reflections, each a lobe of its own,
    # put three or four bumps in a turn's envelope, which a turn's count cannot tell
    # from turns. The rotors are the same with them; `full_period` reads the whole.
    # At 4 kHz rather than the research's 2: at 2 kHz the crossover's drum side
    # passes 17 dB down, unmoving, and the Doppler'd horn beats against it, which at
    # chorale put a second bump in a turn (the count read 1.76 Hz for 0.80).
    y = ramp_run(4000, dict(dict(drum=0, reflections=0), **(over or {})))
    ts, rs = rates(y)
    s = dict(over or {})
    fast, slow = s.get("hornFast", 6.70), s.get("hornSlow", 0.80)
    return {
        "slow": steady(ts, rs, 2.5, 6), "fast": steady(ts, rs, 13, 18), "slowAgain": steady(ts, rs, 26, 32),
        "rise90": first_reach(ts, rs, 6.0, lambda r: r >= slow + 0.9 * (fast - slow)),
        "fallTo10": first_reach(ts, rs, 18.0, lambda r: r <= slow * 1.10),
    }


def drum_ramp(over=None):
    y = ramp_run(400, dict(dict(horn=0), **(over or {})))
    ts, rs = rates(y, floor_hz=0.25)
    s = dict(over or {})
    fast, slow = s.get("drumFast", 5.70), s.get("drumSlow", 0.67)
    return {
        "slow": steady(ts, rs, 2.5, 6), "fast": steady(ts, rs, 14, 18), "slowAgain": steady(ts, rs, 27, 32),
        "rise90": first_reach(ts, rs, 6.0, lambda r: r >= slow + 0.9 * (fast - slow)),
        "fallTo10": first_reach(ts, rs, 18.0, lambda r: r <= slow * 1.10),
    }


def within(v, want, tol):
    return abs(v - want) <= tol * want


def judge_horn(h, fast=6.70, slow=0.80):
    return (within(h["slow"], slow, 0.03) and within(h["fast"], fast, 0.03) and within(h["slowAgain"], slow, 0.03)
            and 1.0 <= h["rise90"] <= 1.8)


def judge_drum(d, fast=5.70, slow=0.67):
    return (within(d["slow"], slow, 0.03) and within(d["fast"], fast, 0.03) and within(d["slowAgain"], slow, 0.03)
            and 4.0 <= d["rise90"] <= 7.0 and 5.0 <= d["fallTo10"] <= 8.0)


def fmt(d):
    return ", ".join("%s %.3f" % (k, v) for k, v in d.items())


def full_period(over=None, hz=2000):
    """The whole speaker's turn at tremolo, reflections and all: the lag of the
    envelope's autocorrelation's highest peak between a tenth and a third of a
    second, over four seconds held."""
    s = dict(speed=1, drum=0)
    s.update(over or {})
    y = C.rotary(C.stereo(C.sine(hz, 7)), s)
    e = C.envelope(y[:, 0], 60)[2 * FS:6 * FS]
    e = e - e.mean()
    ac = np.fft.irfft(np.abs(np.fft.rfft(e, 2 * len(e))) ** 2)[:FS]
    lo, hi = int(0.1 * FS), int(0.33 * FS)
    k = lo + int(np.argmax(ac[lo:hi]))
    return FS / k


def speed_and_ramp():
    fp = full_period()
    OUT["fullPeriod"] = fp
    check("the whole horn, reflections and all, turns at 6.70 Hz within 3 per cent (its envelope's period)", within(fp, 6.70, 0.03), "%.3f Hz" % fp)
    fw = full_period({"hornFast": 7.2})
    null("the same reading of a horn at 7.2 Hz", not within(fw, 6.70, 0.03), "%.3f Hz" % fw)
    h, d = horn_ramp(), drum_ramp()
    OUT["ramp"] = {"horn": h, "drum": d}
    check("horn: chorale 0.80 Hz and tremolo 6.70 Hz within 3 per cent, 90 per cent of tremolo in 1.0 to 1.8 s",
          judge_horn(h), fmt(h))
    check("drum: chorale 0.67 Hz and tremolo 5.70 Hz within 3 per cent, up in 4 to 7 s, down to within 10 per cent of chorale in 5 to 8 s",
          judge_drum(d), fmt(d))
    # The nulls: the same checks on a prototype made wrong on purpose, each judged
    # against the targets the right one is held to.
    hw = horn_ramp({"hornFast": 7.2})
    null("a horn at 7.2 Hz is not tremolo's 6.70", not judge_horn(hw), fmt(hw))
    hw = horn_ramp({"hornRise": 1.2})
    null("a horn twice as slow to rise misses 1.0 to 1.8 s", not judge_horn(hw), fmt(hw))
    dw = drum_ramp({"drumFall": 0.6})
    null("a drum that slows in a third of the time misses 5 to 8 s", not judge_drum(dw), fmt(dw))
    dw = drum_ramp({"drumRise": 0.9})
    null("a drum as quick as the horn misses 4 to 7 s", not judge_drum(dw), fmt(dw))


# ---------------------------------------------------------------- 2. Doppler
def fit_at(x, hz):
    """The amplitude and phase (degrees) of x's component at hz, by least squares
    with a constant, and the share of x's variance it is."""
    t = np.arange(len(x)) / FS
    A = np.stack([np.ones_like(t), np.cos(2 * np.pi * hz * t), np.sin(2 * np.pi * hz * t)], 1)
    c, *_ = np.linalg.lstsq(A, x, rcond=None)
    fit = A @ c
    amp = float(np.hypot(c[1], c[2]))
    ph = float(np.degrees(np.arctan2(-c[2], c[1])))   # x ~ amp cos(w t + ph)
    share = float(1 - ((x - fit) ** 2).mean() / max(((x - x.mean()) ** 2).mean(), 1e-30))
    return amp, ph, share


def doppler_run(over=None, hz=3000):
    s = dict(speed=1, drum=0, reflections=0)
    s.update(over or {})
    y = C.rotary(C.stereo(C.sine(hz, 6)), s)
    m = (y[:, 0] + y[:, 1]) / 2
    seg = slice(2 * FS, 5 * FS)
    ts, rs = rates(y[seg])
    rate = float(np.median(rs))
    f = C.inst_freq(m, 80)[seg]
    e = C.envelope(m, 80)[seg]
    famp, fph, fshare = fit_at(f, rate)
    _, eph, _ = fit_at(e, rate)
    lead = (fph - eph) % 360         # how far the level's peak comes after the pitch's, in degrees of the turn
    return {"rate": rate, "dev": famp / hz, "share": fshare, "lead": lead}


def judge_doppler(d, r=0.20):
    want = r * 2 * np.pi * d["rate"] / C.__dict__.get("SOUND", 343.0)
    return within(d["dev"], want, 0.10) and d["share"] >= 0.9 and 65 <= d["lead"] <= 115, want


def doppler():
    d = doppler_run()
    ok, want = judge_doppler(d)
    OUT["doppler"] = dict(d, want=want)
    check("the horn's Doppler at 3 kHz is r w / c within 10 per cent, sinusoidal at the rotor's rate, its pitch a quarter turn before its level",
          ok, "deviation %.3f%% against %.3f%% (r 0.20 m at %.3f Hz), %.0f%% of the pitch's swing at the rotor's rate, level %.0f degrees after pitch"
          % (100 * d["dev"], 100 * want, d["rate"], 100 * d["share"], d["lead"]))
    y = C.rotary(C.stereo(C.sine(3000, 6)), {"speed": 1})
    f = C.inst_freq((y[:, 0] + y[:, 1]) / 2, 80)[2 * FS:5 * FS]
    OUT["dopplerFull"] = {"halfSwing": float((np.percentile(f, 99) - np.percentile(f, 1)) / 2 / 3000)}
    print("      with the reflections and the drum, each path its own Doppler: the pitch swings %.2f%% each way (1st to 99th percentile), no longer one sinusoid"
          % (100 * OUT["dopplerFull"]["halfSwing"]))
    w = doppler_run({"hornR": 0.26})
    null("a horn of 0.26 m read against 0.20 m's r w / c", not judge_doppler(w)[0], "deviation %.3f%%" % (100 * w["dev"]))
    w = doppler_run({"pointInward": 1})
    null("a horn pointing at its axis puts the level a half turn from where it belongs", not judge_doppler(w)[0],
         "level %.0f degrees after pitch" % w["lead"])
    w = doppler_run({"doppler": 0})
    null("no Doppler at all", not judge_doppler(w)[0], "deviation %.4f%%" % (100 * w["dev"]))


# ---------------------------------------------------------------- 3. the drum's band
def am_depth(y, hz, ch=0):
    seg = slice(2 * FS, 5 * FS)
    e = C.envelope(y[:, ch], 40)[seg]
    return float(20 * np.log10(e.max() / e.min()))


def fm_dev(y, hz):
    seg = slice(2 * FS, 5 * FS)
    m = (y[:, 0] + y[:, 1]) / 2
    f = C.inst_freq(m, 40)[seg]
    ts, rs = rates(y[seg])
    amp, _, _ = fit_at(f, float(np.median(rs)))
    return amp / hz


def drum_band(over=None):
    s = dict(speed=1)
    s.update(over or {})
    # The drum alone: with the horn, whose share at 500 Hz through the 12 dB crossover
    # is 11 dB down and Doppler-shifted, a single sine beats between the two and the
    # swing reads 20 dB and more (reported as `am500full`), which is the two rotors and
    # not the drum.
    a100 = am_depth(C.rotary(C.stereo(C.sine(100, 6)), dict(s, horn=0)), 100)
    a500 = am_depth(C.rotary(C.stereo(C.sine(500, 6)), dict(s, horn=0)), 500)
    a500full = am_depth(C.rotary(C.stereo(C.sine(500, 6)), s), 500)
    fm400 = fm_dev(C.rotary(C.stereo(C.sine(400, 6)), dict(s, horn=0)), 400)
    fm400full = fm_dev(C.rotary(C.stereo(C.sine(400, 6)), s), 400)
    horn3k = doppler_run({k: v for k, v in s.items() if k != "speed"})["dev"]
    return {"am100": a100, "am500": a500, "am500full": a500full, "fm400": fm400, "fm400full": fm400full, "horn3k": horn3k}


def judge_drum_band(d):
    return d["am100"] <= d["am500"] - 10 and d["fm400"] < d["horn3k"] / 5


def drum():
    d = drum_band()
    OUT["drumBand"] = d
    check("the drum: its swing at 100 Hz 10 dB under 500 Hz's, its FM at 400 Hz under a fifth of the horn's at 3 kHz",
          judge_drum_band(d), "AM %.1f dB at 100 Hz, %.1f dB at 500 Hz (the drum alone); FM %.3f%% at 400 Hz (the drum alone), %.3f%% at 3 kHz (the horn)"
          % (d["am100"], d["am500"], 100 * d["fm400"], 100 * d["horn3k"]))
    print("      the whole speaker at 400 Hz, the horn's share through the 12 dB crossover with it: FM %.3f%%, %.2f of the horn's"
          % (100 * d["fm400full"], d["fm400full"] / d["horn3k"]))
    w = drum_band({"noSplit": 1})
    null("the drum's swing over its whole band, no 200 Hz split", not judge_drum_band(w), "AM %.1f dB at 100 Hz, %.1f at 500" % (w["am100"], w["am500"]))
    w = drum_band({"drumMs": 0.6})
    null("a drum with a horn's Doppler (0.6 ms)", not judge_drum_band(w), "FM %.3f%% at 400 Hz" % (100 * w["fm400"]))


# ---------------------------------------------------------------- 4. the crossover
def crossover_probe(over=None):
    path = os.path.join(C.BUILD, "xover-%d.f32" % os.getpid())
    args = ["%s=%s" % kv for kv in (over or {}).items()]
    subprocess.run([C.EXE["cli"], "--probe", "xover", path] + args, check=True)
    h = np.fromfile(path, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(path)
    n = len(h)
    f = np.fft.rfftfreq(n, 1 / FS)
    lo, hi = np.fft.rfft(h[:, 0]), np.fft.rfft(h[:, 1])
    db = lambda v: 20 * np.log10(np.abs(v) + 1e-30)
    at = lambda spec, hz: float(np.interp(hz, f, db(spec)))
    # Where each branch is 6 dB down.
    lo6 = float(np.interp(-6, db(lo)[(f > 100) & (f < 5000)][::-1], f[(f > 100) & (f < 5000)][::-1]))
    hi6 = float(np.interp(-6, db(hi)[(f > 100) & (f < 5000)], f[(f > 100) & (f < 5000)]))
    return {"lo6": lo6, "hi6": hi6, "loSlope": at(lo, 6400) - at(lo, 3200), "hiSlope": at(hi, 100) - at(hi, 50),
            "sumFlat": float(np.max(np.abs(db(lo + hi)[(f > 20) & (f < 20000)])))}


def judge_xover(x):
    return (within(x["lo6"], 800, 0.05) and within(x["hi6"], 800, 0.05) and abs(x["loSlope"] + 12) <= 1.5
            and abs(x["hiSlope"] - 12) <= 1.5 and x["sumFlat"] < 0.1)


def crossover():
    x = crossover_probe()
    OUT["crossover"] = x
    # The slopes two and three octaves out: above that the bilinear transform's
    # cramping towards 24 kHz steepens the drum's side, a property of any digital
    # copy of the network rather than of the network.
    check("the crossover: each branch 6 dB down at 800 Hz within 5 per cent, 12 dB an octave each way (3.2 to 6.4 kHz, 50 to 100 Hz), summing flat",
          judge_xover(x), "%.0f and %.0f Hz; %.1f and %+.1f dB an octave; the sum within %.3f dB" % (x["lo6"], x["hi6"], x["loSlope"], x["hiSlope"], x["sumFlat"]))
    w = crossover_probe({"xover": 900})
    null("a crossover at 900 Hz", not judge_xover(w), "%.0f and %.0f Hz" % (w["lo6"], w["hi6"]))


# ---------------------------------------------------------------- 5. the mono fold
def windowed(y, n=4096):
    """The mono fold read every 85 ms rather than over ten seconds: each window's
    third-octave deficits from 200 Hz, all of them. A moving comb is a deficit that
    is somewhere at every moment and nowhere on the average; this sees it."""
    out = []
    w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / FS)
    P = lambda x: np.abs(np.fft.rfft(x * w)) ** 2
    for s in range(0, len(y) - n + 1, n):
        seg = y[s:s + n]
        pm, ps = P((seg[:, 0] + seg[:, 1]) / 2), (P(seg[:, 0]) + P(seg[:, 1])) / 2
        for fc in C.THIRDS[C.THIRDS >= 200]:
            sel = (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
            out.append(10 * np.log10(ps[sel].sum() / max(pm[sel].sum(), 1e-30)))
    return float(np.percentile(out, 95))


def mono_run(over):
    s = dict(speed=1)
    s.update(over)
    y = C.rotary(C.stereo(C.pink(12)), s)[FS:11 * FS]
    return C.mono_deficit(y)[0], windowed(y)


def mono():
    res = {}
    for w in (0.25, 0.5, 0.75, 1.0):
        res["coincident %.2f" % w] = mono_run({"width": w})
    for w in (0.25, 0.5, 1.0):
        res["spaced %.2f" % w] = mono_run({"width": w, "spaced": 1})
    for w in (0.5,):
        res["coincident %.2f, chorale" % w] = mono_run({"width": w, "speed": 0})
        res["coincident %.2f, amp 0.6" % w] = mono_run({"width": w, "drive": 0.6, "amp": 1})
    OUT["mono"] = {k: {"tenSeconds": v[0], "windowed95": v[1]} for k, v in res.items()}
    show = lambda pre: "; ".join("%s %.2f dB (%.2f windowed)" % (k, v[0], v[1]) for k, v in res.items() if k.startswith(pre))
    worst_co = max(v[0] for k, v in res.items() if k.startswith("coincident"))
    check("the mono fold, coincident: the worst third-octave deficit of (L + R) / 2 under 2 dB at every Width, fast, pink noise over 10 s",
          worst_co < 2, show("coincident"))
    null("the spaced pair at Width 0.25 and 0.5, which is not mono-safe",
         res["spaced 0.25"][0] >= 2 and res["spaced 0.50"][0] >= 2, show("spaced"))
    x = C.stereo(C.pink(12))
    x[:, 1] = np.roll(x[:, 1], int(0.001 * FS))
    syn = C.mono_deficit(x[FS:11 * FS])[0]
    null("a pair with the right a millisecond late", syn >= 2, "%.2f dB" % syn)


# ---------------------------------------------------------------- 6. clicks, by the core's rule
def clicks():
    sys.path.insert(0, os.path.join(C.CORE, "tests"))
    from pieces.clicks import clicks as count_clicks, low_clicks
    organ = C.preset("Drawbar organ")
    found = {}
    ev_chord = C.held([48, 55, 60, 64, 67], 0.1, 15.5)
    ev_line = C.line([60, 62, 64, 67, 69, 67, 64, 62, 60, 64, 67, 72, 71, 67, 64, 62] * 2, 0.25)
    srcs = {"organ chord": (C.core_render(organ, ev_chord, 16.5), ev_chord),
            "organ line": (C.core_render(organ, ev_line, 8.6), ev_line)}
    changes = [(3.0, "speed", 1), (8.0, "speed", 0), (10.0, "speed", 0.5), (12.0, "brake", 1), (14.5, "brake", 0)]
    shifted = lambda ev: [(t + 0.0, m) for t, m in ev]
    for name, (x, ev) in srcs.items():
        for label, s, ch in (("switched", {}, changes), ("tremolo", {"speed": 1}, None), ("spaced, switched", {"spaced": 1}, changes),
                             ("amp 0.6, switched", {"drive": 0.6, "amp": 1}, changes),
                             ("mix and width turned", {"speed": 1, "amp": 1}, [(2.0, "mix", 0.3), (2.5, "mix", 1), (3.0, "width", 1), (3.5, "width", 0), (4.0, "drive", 0.8), (4.5, "drive", 0)])):
            y = C.rotary(x, s, ch)
            hi = count_clicks(y.astype(np.float32), FS, events=shifted(ev))
            lo = low_clicks(y.astype(np.float32), FS, shifted(ev))
            dry_hi = count_clicks(x.astype(np.float32), FS, events=shifted(ev))
            found["%s, %s" % (name, label)] = {"above15k": len(hi), "low": len(lo), "dryAbove15k": len(dry_hi)}
    OUT["clicks"] = found
    total = sum(v["above15k"] + v["low"] for v in found.values())
    dry = sum(v["dryAbove15k"] for v in found.values())
    check("no clicks by the core's rule (pieces/clicks.py: above 15 kHz, and 4 to 15 kHz) through the switch, the brake and every knob turned",
          total == 0, "%d over %d runs (the dry sound itself %d)" % (total, len(found), dry))
    # The null: a one-sample step laid into the speaker's output between two notes is counted.
    x, ev = srcs["organ line"]
    y = C.rotary(x, {"speed": 1}).copy()
    k = int(2.13 * FS)
    y[k:, 0] += 0.02
    n = len(count_clicks(y.astype(np.float32), FS, events=shifted(ev)))
    null("a step of 0.02 laid into the speaker's output", n > 0, "%d counted" % n)


# ---------------------------------------------------------------- 7. what it costs
def cost():
    res = {}
    for label, args in (("coincident, chorale, no amp", ["speed=0"]), ("coincident, tremolo, no amp", ["speed=1"]),
                        ("spaced, tremolo, no amp", ["speed=1", "spaced=1"]),
                        ("coincident, tremolo, amp at nought", ["speed=1", "amp=1"]), ("coincident, tremolo, amp at Drive 0.5", ["speed=1", "amp=1", "drive=0.5"]),
                        ("spaced, tremolo, amp at Drive 0.5", ["speed=1", "spaced=1", "amp=1", "drive=0.5"])):
        reads = []
        for _ in range(5):
            out = subprocess.run([C.EXE["cli"], "--bench", "5"] + args, check=True, capture_output=True, text=True).stdout.split()
            reads.append(float(out[2]))
        res[label] = {"least": float(np.min(reads)), "median": float(np.median(reads)), "reads": reads}
    OUT["cost"] = res
    # Each read the least of five seconds' rounds in the process's own CPU time, and
    # the least of five reads: the speaker's own cost. This container's neighbours put
    # up to twice that on some reads (seen 8 Dec), which is theirs. Held for the
    # module the design recommends - coincident, no amp (the spaced pair fails the
    # mono test, and the amp is left to a module of its own); the rest reported.
    worst = max(v["least"] for k, v in res.items() if k.startswith("coincident") and k.endswith("no amp"))
    check("the cost under half a per cent of a core at 48 kHz, the module as recommended (coincident, no amp) (the least of five reads, each the least of five one-second rounds; the median beside it)",
          worst < 0.005, "; ".join("%s %.2f%% (%.2f%%)" % (k, 100 * v["least"], 100 * v["median"]) for k, v in res.items()))
    dear = res["spaced, tremolo, amp at Drive 0.5"]["least"]
    null("the same reading of the dearest way, spaced with the amp driven", dear >= 0.005, "%.2f%%" % (100 * dear))


# ---------------------------------------------------------------- 8. every step of each knob
def db(a, ref):
    return float(10 * np.log10(max((a ** 2).sum(), 1e-30) / max((ref ** 2).sum(), 1e-30)))


def steps(knob, base, x, law=None):
    """The output at every 5 per cent of a knob, two seconds after the knob is set (its
    glide long done); each step's change against the dry."""
    seg = slice(int(1.0 * FS), int(3.0 * FS))
    ys = []
    for i in range(21):
        v = i / 20 if law is None else law(i / 20)
        ys.append(C.rotary(x, dict(base, **{knob: v}))[seg])
    dry = x[seg]
    return [db(ys[i] - ys[i - 1], dry) for i in range(1, 21)]


def every_step():
    sine = C.stereo(C.sine(440, 3))
    organ = C.core_render(C.preset("Drawbar organ"), C.held([48, 55, 64, 67], 0.0, None), 3.0)
    res = {}
    for snd, x in (("sine", sine), ("organ chord", organ)):
        for knob, base in (("speed", {}), ("mix", {"speed": 1}), ("width", {"speed": 1}), ("drive", {"speed": 0, "amp": 1})):
            res["%s, %s" % (knob, snd)] = steps(knob, base, x)
    OUT["steps"] = res
    worst = {k: min(v) for k, v in res.items()}
    check("every 5 per cent of Speed, Mix, Width and Drive changes a sine and an organ chord by at least -50 dB of the dry (Orbit's rule)",
          all(v > -50 for v in worst.values()), "; ".join("%s %.1f dB" % kv for kv in worst.items()))
    # The null: a Drive law with a dead stretch (held at 0.5 past half way) reads it.
    dead = steps("drive", {"speed": 0, "amp": 1}, sine, law=lambda u: min(u, 0.5))
    null("a Drive held still past half way", min(dead) < -50, "%.1f dB at its least" % min(dead))


# ---------------------------------------------------------------- 9. the picture
def picture():
    """What it does to the X-Y figure: a mono sound is a line on the diagonal; the speaker
    swings it. The swing is the figure's axis, every 10 ms, its range over two seconds
    held; and honestytest's movement on the same output, held."""
    res = {}
    sine = C.stereo(C.sine(220, 7))
    for label, s in (("chorale", {"speed": 0}), ("tremolo", {"speed": 1}), ("tremolo, Width 0", {"speed": 1, "width": 0}),
                     ("tremolo, Width 0.25", {"speed": 1, "width": 0.25}), ("tremolo, Width 1", {"speed": 1, "width": 1}),
                     ("braked", {"brake": 1}), ("tremolo, spaced", {"speed": 1, "spaced": 1})):
        tl = C.tilt(C.rotary(sine, dict(s, width=s.get("width", 0.75)))[3 * FS:6 * FS])
        res["sine, " + label] = {"tiltRange": float(np.percentile(tl, 98) - np.percentile(tl, 2))}
    organ = C.core_render(C.preset("Drawbar organ"), C.held([57], 0.0, None), 12.0)
    pad = C.core_render(C.preset("Slow pad"), C.held([57], 0.0, None), 12.0)
    for label, s in (("off", None), ("chorale", {"speed": 0}), ("half", {"speed": 0.5}), ("tremolo", {"speed": 1}),
                     ("tremolo, Width 0", {"speed": 1, "width": 0}), ("tremolo, Width 1", {"speed": 1, "width": 1}),
                     ("braked", {"brake": 1}), ("tremolo, spaced", {"speed": 1, "spaced": 1})):
        y = organ if s is None else C.rotary(organ, s)
        res["organ, " + label] = {"late": C.movement(y, 7.0, 10.0), "early": C.movement(y, 0.3, 2.0)}
    y = C.rotary(pad, {"speed": 1})
    res["Slow pad, off"] = {"late": C.movement(pad, 7.0, 10.0), "early": C.movement(pad, 0.3, 2.0)}
    res["Slow pad, tremolo"] = {"late": C.movement(y, 7.0, 10.0), "early": C.movement(y, 0.3, 2.0)}
    OUT["picture"] = res
    check("the figure swings: a sine's line (the diagonal) turns through more than 20 degrees at chorale and tremolo, at Width 0.75",
          res["sine, tremolo"]["tiltRange"] > 20 and res["sine, chorale"]["tiltRange"] > 20,
          "; ".join("%s %.1f" % (k, v["tiltRange"]) for k, v in res.items() if "tiltRange" in v))
    null("Width 0 (both microphones in front) leaves the line where it was", res["sine, tremolo, Width 0"]["tiltRange"] <= 20,
         "%.2f degrees" % res["sine, tremolo, Width 0"]["tiltRange"])
    null("the braked speaker, stopped, leaves the line still", res["sine, braked"]["tiltRange"] <= 20, "%.2f degrees" % res["sine, braked"]["tiltRange"])
    print("      honestytest's movement, held (late, 7 to 10 s): " + "; ".join("%s %.4f" % (k, v["late"]) for k, v in res.items() if "late" in v))


# ---------------------------------------------------------------- 10. the headings
def honesty():
    """Each preset's held note (honestytest's probe: one note, a hand at a time in a
    split, fifths where its line asks) held ten seconds and let go, through the
    speaker braked, at chorale and at tremolo, read as honestytest reads it: early
    the mean movement 0.3 to 2 s after the key, late 7 to 10 s, and the RMS from 12.5
    to 14.5 s. The rules: Settled early at least 0.008 and late at most 0.015 and
    half of early; Breathing late at least 0.019 and silent after (RMS under 0.005)."""
    res = {}
    for name, setup in C.PRESET.items():
        full = C.preset(name)
        if name == "Crossed hands": probes = [[48, 67]]
        elif name == "Turning fifths": probes = [[48, 55]]
        elif full.get("layers") == "split": probes = [[36], [67]]
        else: probes = [[60]]
        for notes in probes:
            ev = [(0.0, [0x90, n, 100]) for n in notes] + [(10.0, [0x80, n, 0]) for n in notes]
            x = C.core_render(full, ev, 14.6)
            for label, st in (("dry", None), ("braked", {"brake": 1}), ("chorale", {"speed": 0}), ("tremolo", {"speed": 1})):
                y = x if st is None else C.rotary(x, st)
                after = y[int(12.5 * FS):int(14.5 * FS)]
                m = {"early": C.movement(y, 0.3, 2.0), "late": C.movement(y, 7.0, 10.0),
                     "afterRms": float(np.sqrt((after ** 2).mean()))}
                m["settled"] = m["early"] >= 0.008 and m["late"] <= 0.015 and m["late"] <= m["early"] / 2
                m["breathing"] = m["late"] >= 0.019 and m["afterRms"] < 0.005
                res["%s %s, %s" % (name, notes, label)] = m
    OUT["honesty"] = res
    spun = {k: v for k, v in res.items() if k.endswith("chorale") or k.endswith("tremolo")}
    check("a spinning speaker keeps every preset's held note moving (late at least 0.019) and adds nothing after the key (RMS under 0.005)",
          all(v["breathing"] for v in spun.values()),
          "late from %.3f to %.3f; after at most %.4f" % (min(v["late"] for v in spun.values()), max(v["late"] for v in spun.values()),
                                                          max(v["afterRms"] for v in spun.values())))
    braked = {k: v for k, v in res.items() if k.endswith("braked")}
    dry = {k: v for k, v in res.items() if k.endswith("dry")}
    same = [k for k in braked if braked[k]["settled"] != dry[k.replace("braked", "dry")]["settled"]]
    check("braked, the speaker leaves every preset under the heading it had dry", not same, "changed: %s" % (same or "none"))
    null("the dry Settled presets read as moving", not all(v["breathing"] for k, v in dry.items()),
         "%d of %d dry readings moving" % (sum(v["breathing"] for v in dry.values()), len(dry)))


if __name__ == "__main__":
    which = sys.argv[1:] or ["speed_and_ramp", "doppler", "drum", "crossover", "mono", "clicks", "every_step", "picture", "honesty", "cost"]
    for name in which:
        print("--", name)
        globals()[name]()
    path = os.path.join(C.HERE, "results.json")
    old = json.load(open(path)) if os.path.exists(path) and sys.argv[1:] else {}
    for k in ("checks", "nulls"):
        keep = [c for c in old.get(k, []) if c["name"] not in {d["name"] for d in OUT.get(k, [])}]
        OUT[k] = keep + OUT.get(k, [])
    old.update(OUT)
    json.dump(old, open(path, "w"), indent=1)
    print("%d failed: %s" % (len(FAILS), FAILS) if FAILS else "all held")
