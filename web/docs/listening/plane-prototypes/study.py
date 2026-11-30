"""The Plane prototypes (30 Nov): render and measure everything the page plays and shows.

    python3 web/docs/listening/plane-prototypes/validate.py   the measures' checks and nulls, first
    python3 web/docs/listening/plane-prototypes/study.py      render, measure: results.json, audio/
    python3 web/docs/listening/plane-prototypes/page.py       the page, index.html, from results.json

Everything is rendered by the core offline (core/tests/tools/render_cpp.cpp),
built twice by build.py: the core as it is ("stock") and the copy that hears
proto.h ("proto"). The owner's method (30 Nov): sweep, don't park - each
control swept over six and a half seconds of an eight-second clip, and once on
a slow LFO; parked settings only where two choices are compared. Four
materials, and the owner's own cross-reading preset. Nothing in the instrument
changes.
"""
import json, os, random, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

AUDIO = os.path.join(HERE, "audio")
FS = C.FS
A3, F0 = 57, 220.0
TRIAD = [57, 61, 64]
TUNE3 = [(275.0, 330.0), (F0 * 2 ** (4 / 12), F0 * 2 ** (7 / 12))]
T0, T1 = 0.6, 7.0          # the sweep window
ON, OFF, END = 0.2, 7.4, 8.0

def decode(code): return C.decode(code)
OWNER_RAW = decode(open(os.path.join(HERE, "owner-code.txt")).read().strip())
# The owner's cross-reading preset with today's bend (Twist 15, Snap 6) taken out, so a type replaces it.
# Scale X and Y stay: they are where a figure is put, which the research moves to Space, not a bend.
OWNER = {k: v for k, v in OWNER_RAW.items() if k not in ("v", "planeTwist", "planeSnap")}
OWNER_NOTES = [45, 69, 73]

SAW = dict(C.BASE, shape="ramp")
MAT = {
    "saw": ("a held saw note (A3)", SAW, "held", [A3]),
    "sine": ("the base: a held sine (A3)", dict(C.BASE), "held", [A3]),
    "pad": ("a saw triad held (A3, C#4, E4)", SAW, "held", TRIAD),
    "glass": ("Tidal glass, the triad held", dict(C.PRESET["Tidal glass"]), "held", TRIAD),
    "bass": ("Round bass, a line of eight notes", dict(C.PRESET["Round bass"]), "bass", None),
    "pluck": ("Plucked wire, an arpeggio", dict(C.PRESET["Plucked wire"]), "arp", None),
    "owner": ("your cross-reading preset (a chord, both hands)", OWNER, "held", OWNER_NOTES),
}

def script(mat, patch=None, width=None, what="prelimit", end=END):
    _, setup, kind, notes = MAT[mat]
    # The player's Width is no setup's: the plugin keeps it beside the setup as `pluginWidth`, which `make` reads.
    L = [["make", FS, C.code_of(setup), dict(patch or {}, **({"pluginWidth": width} if width is not None else {}))]]
    L.append(["record", what, None])
    ev = []
    if kind == "held":
        ev += [(ON, 0x90, n, 100) for n in notes] + [(OFF, 0x80, n, 0) for n in notes]
    elif kind == "bass":
        for i, n in enumerate([33, 40, 45, 43, 40, 36, 38, 33]):
            t = ON + 0.9 * i
            ev += [(t, 0x90, n, 100), (t + 0.75, 0x80, n, 0)]
    else:
        pat = [57, 61, 64, 69, 64, 61]
        t, i = ON, 0
        while t < OFF:
            n = pat[i % 6]
            ev += [(t, 0x90, n, 120 if i % 6 == 0 else 64), (t + 0.18, 0x80, n, 0)]
            t += 0.25; i += 1
    ev.sort(key=lambda e: (e[0], e[1] == 0x90))
    for t, a, b, c in ev:
        if t > end: break
        L += [["to", round(t, 4)], ["midi", a, b, c]]
    L += [["to", end], ["record", what]]
    return L

def env_of(t=None, rack=None, where=None, **p):
    e = {"PROTO_T0": T0, "PROTO_T1": T1}
    if t: e["PROTO_TYPE"] = t
    if rack: e["PROTO_RACK"] = rack
    if where: e["PROTO_WHERE"] = where
    for k, v in p.items(): e["PROTO_" + k.upper()] = v
    return e

# ---------------------------------------------------------------- the clips
# Each: id -> dict(mat, env, patch, width, what it is). `ref` names a numpy reference made from another render.

CLIPS = {}
def clip(cid, mat, label, env=None, patch=None, width=None, ref=None, group=None, sweep=True, fig_at=None):
    CLIPS[cid] = dict(mat=mat, label=label, env=env or {}, patch=patch or {}, width=width, ref=ref, group=group,
                      sweep=sweep, fig_at=fig_at)

# Plain materials, for reference
for m in MAT: clip("plain-" + m, m, "plain", group="plain", sweep=False)
clip("plain-owner-today", "owner", "your preset as it is (Twist 15, Snap 6)", patch={"planeTwist": 15, "planeSnap": 6}, group="plain", sweep=False)
clip("plain-saw-w100", "saw", "plain, Width 100", width=100, group="plain", sweep=False)

# ---- Orbit
O = dict(decay=400, amount=1)
clip("orbit-pitch-ccw", "saw", "Pitch 1 to 8 times the note, only what turns counter-clockwise rings", env_of("orbit", pitch="1>>8", hand=1, **O), width=100, group="orbit")
clip("orbit-pitch-cw", "saw", "Pitch 1 to 8, only what turns clockwise rings", env_of("orbit", pitch="1>>8", hand=-1, **O), width=100, group="orbit")
clip("orbit-pitch-ref", "saw", "Reference: a plain resonator, Pitch 1 to 8, both channels alike", env_of("orbit", pitch="1>>8", hand=0, **O), width=100, group="orbit")
clip("orbit-pitch-ccw-w50", "saw", "Pitch 1 to 8, counter-clockwise, at the default Width 50", env_of("orbit", pitch="1>>8", hand=1, **O), group="orbit")
clip("orbit-hand", "saw", "Handedness swept from clockwise only to counter-clockwise only, Pitch 3", env_of("orbit", pitch=3, hand="-1>1", **O), width=100, group="orbit")
clip("orbit-split", "saw", "Split 0 to 12 Hz at Pitch 2 (a line, so it precesses)", env_of("orbit", pitch=2, split="0>12", hand=0, decay=600, amount=1), width=100, group="orbit")
clip("orbit-hand-lfo", "pad", "Handedness on a slow LFO (0.2 Hz), Pitch 3, the saw triad", env_of("orbit", pitch=3, hand="-1~1@0.2", decay=600, amount=1), group="orbit")
clip("orbit-decay", "pluck", "Decay 50 ms to 2 s, Pitch 2, counter-clockwise", env_of("orbit", pitch=2, hand=1, decay="50>>2000", amount=1), group="orbit")
clip("orbit-axis", "saw", "Axis: two springs 30 Hz apart at Pitch 3, Angle 0 to 180 degrees", env_of("orbit", shape=1, pitch=3, split=30, angle="0>180", **O), width=100, group="orbit")
clip("orbit-bank", "glass", "The bank: eight harmonics, Handedness swept clockwise to counter-clockwise", env_of("orbit", shape=2, pitch=1, hand="-1>1", decay=600, amount=0.5), group="orbit")
for m, lab in (("sine", "Pitch 1, clockwise"), ("glass", "Pitch 3, counter-clockwise"), ("bass", "Pitch 3, counter-clockwise"),
               ("pluck", "Pitch 3, counter-clockwise"), ("owner", "Pitch 3, counter-clockwise")):
    h = -1 if m == "sine" else 1
    p = 1 if m == "sine" else 3
    clip("orbit-" + m, m, lab, env_of("orbit", pitch=p, hand=h, **O), group="orbit-mat", sweep=False)
    clip("orbit-ref-" + m, m, "plain resonator, Pitch %d" % p, env_of("orbit", pitch=p, hand=0, **O), group="orbit-mat", sweep=False)

# ---- Spin
clip("spin-ratio-clean", "saw", "Clean: Rate 0 to 1 times the note", env_of("spin", ratio="0.0001>1", hand=1), group="spin")
clip("spin-ratio-raw", "saw", "Raw: Rate 0 to 1 times the note", env_of("spin", ratio="0.0001>1", hand=0), group="spin")
clip("spin-hand", "saw", "Handedness Raw to Clean at Rate 0.5 times the note", env_of("spin", ratio=0.5, hand="0>1"), group="spin")
clip("spin-hand-w100", "saw", "Handedness Raw to Clean at 0.5, Width 100", env_of("spin", ratio=0.5, hand="0>1"), width=100, group="spin")
clip("spin-hz-chord", "pad", "Clean in hertz on a chord: 0 to 60 Hz, the same for every note", env_of("spin", rate="0>60", hand=1), group="spin")
clip("spin-ratio-chord", "pad", "Clean as a ratio on a chord: 0 to 0.27 times each note", env_of("spin", ratio="0.0001>0.2727", hand=1), group="spin")
clip("spin-ssb-chord", "pad", "Reference: a standard frequency shifter, 0 to 60 Hz", ref=("ssb", "plain-pad", "0>60"), group="spin")
clip("spin-mid", "sine", "Mid only, Rate 0 to 0.5 times the note", env_of("spin", ratio="0.0001>0.5", mid=1), group="spin")
clip("spin-slow-mix", "glass", "0.3 Hz, Mix 0 to 100 (half way, the barber pole)", env_of("spin", rate=0.3, mix="0>1"), group="spin")
clip("spin-lfo", "saw", "Rate on a slow LFO round half the note (0.45 to 0.55, 0.15 Hz), Raw", env_of("spin", ratio="0.45~0.55@0.15", hand=0), group="spin")
clip("vortex-feedback", "pluck", "Vortex: Feedback 0 to 0.9, 3 Hz, Time 120 ms", env_of("spin", rate=3, time=120, feedback="0>0.9", hand=1), group="vortex")
clip("vortex-feedback-raw", "pluck", "The same in Raw", env_of("spin", rate=3, time=120, feedback="0>0.9", hand=0), group="vortex")
clip("vortex-twist", "saw", "Vortex as a comb: Time one period, Feedback 0.8, Twist 0 to 360 degrees", env_of("spin", rate=0, time=1000 / 220, feedback=0.8, twist="0>360", hand=1, mix=0.7), group="vortex")
clip("vortex-time", "pluck", "Vortex: Time 20 to 300 ms, Feedback 0.7, 5 Hz", env_of("spin", rate=5, time="20>>300", feedback=0.7, hand=1, mix=0.7), group="vortex")
clip("vortex-drift", "glass", "Vortex: Twist drifting slowly (0.3 Hz), Time 8 ms, Feedback 0.7", env_of("spin", rate=0.3, time=8, feedback=0.7, hand=1, mix=0.6), group="vortex")
clip("spin-lowkeep", "bass", "Low keep 20 to 400 Hz under a Clean shift of 20 Hz", env_of("spin", rate=20, hand=1, lowkeep="20>>400"), group="spin")
clip("spin-slow-4", "bass", "Clean 1.5 Hz on the bass, Niemitalo's four sections", env_of("spin", rate=1.5, hand=1, mix=0.5, sections=4), group="spin-sections", sweep=False)
clip("spin-slow-6", "bass", "The same, six sections", env_of("spin", rate=1.5, hand=1, mix=0.5, sections=6), group="spin-sections", sweep=False)
for m, lab, kw in (("sine", "Clean, 0.5 times the note", dict(ratio=0.5, hand=1)), ("glass", "Clean, 0.25 times each note", dict(ratio=0.25, hand=1)),
                   ("bass", "Clean, 0.5 times the note", dict(ratio=0.5, hand=1)), ("pluck", "Clean, 1.5 times each note", dict(ratio=1.5, hand=1)),
                   ("owner", "Clean, 0.5 times each note", dict(ratio=0.5, hand=1))):
    clip("spin-" + m, m, lab, env_of("spin", **kw), group="spin-mat", sweep=False)

# ---- Rosette
clip("rosette-petals", "saw", "Petals 2, 3, 4, 5, 6, 7 (a second each), keeping the fundamental", env_of("rosette", petals="2|3|4|5|6|7", cls=-1), group="rosette")
clip("comb-petals", "saw", "Reference: an ordinary keytracked comb with the same delays", env_of("comb", petals="2|3|4|5|6|7", cls=-1), group="rosette")
clip("rosette-class", "saw", "Four petals, the turn swept from -2 to +2 quarter turns, Width 100", env_of("rosette", petals=4, cls="-2>2"), width=100, group="rosette")
clip("comb-class", "saw", "Reference comb, the same sweep, Width 100", env_of("comb", petals=4, cls="-2>2"), width=100, group="rosette")
clip("rosette-class-w50", "saw", "Four petals, the turn swept, at the default Width 50", env_of("rosette", petals=4, cls="-2>2"), group="rosette")
clip("rosette-pad", "pad", "Three petals on the triad, each note its own", env_of("rosette", petals=3, cls=-1), group="rosette-mat", sweep=False)
for m, n in (("sine", 3), ("glass", 3), ("bass", 2), ("pluck", 3), ("owner", 3)):
    clip("rosette-" + m, m, "%d petals" % n, env_of("rosette", petals=n, cls=-1), group="rosette-mat", sweep=False)
clip("power-steps", "saw", "Power 1, 2, 3, 4, 5 (the angle multiplied)", env_of("power", power="1|2|3|4|5"), group="power")
clip("power-pad", "pad", "Power 2 on the triad, each note its own", env_of("power", power=2), group="power", sweep=False)
clip("power-glass", "glass", "Power 2", env_of("power", power=2), group="power", sweep=False)
clip("power-owner", "owner", "Power 2", env_of("power", power=2), group="power", sweep=False)

# ---- Crush: today's Snap, each note
for m in ("saw", "pad", "glass", "bass", "pluck"):
    clip("crush-" + m, m, "Snap 5, each note", patch={"planeSnap": 5, "planeMode": "each"}, group="crush", sweep=False)
clip("crush-owner", "owner", "its own Snap 6, each note", patch={"planeSnap": 6, "planeMode": "each"}, group="crush", sweep=False)

# ---- Afterglow (the pluck's own delay off, so the only echo is the one under test)
NODLY = {"delayMix": 0}
clip("glow-kinetics", "pluck", "Kinetics 0 to 1: a plain echo becoming a phosphor's", env_of(rack="afterglow", time=300, half=0.9, kinetics="0>1"), patch=NODLY, group="glow")
clip("glow-plain", "pluck", "Reference: Kinetics 0, a plain feedback delay (300 ms, half-life 0.9 s)", env_of(rack="afterglow", time=300, half=0.9, kinetics=0), patch=NODLY, group="glow", sweep=False)
clip("glow-full", "pluck", "Kinetics 1", env_of(rack="afterglow", time=300, half=0.9, kinetics=1), patch=NODLY, group="glow", sweep=False)
clip("glow-two", "pluck", "Kinetics 0.6 with the second phosphor", env_of(rack="afterglow", time=300, half=0.9, kinetics=0.6, two=0.5), patch=NODLY, group="glow", sweep=False)
clip("glow-lfo", "glass", "Kinetics on a slow LFO (0.2 Hz), Time 400 ms", env_of(rack="afterglow", time=400, half=1.2, kinetics="0~1@0.2"), group="glow")
# Tied to the screen: the echo's half-life the trace's at each of its Persistence steps, times 20.
for p, half in (("0.3", 0.64), ("0.12", 1.85), ("0.04", 5.7)):
    clip("glow-persist-" + p, "pluck", "Persistence %s: half-life %.2f s, Kinetics 0.5" % (p, half),
         env_of(rack="afterglow", time=300, half=half, kinetics=0.5), patch=dict(NODLY, persistence=p), group="glow-persist", sweep=False)

# ---- Drift
clip("drift-delay", "glass", "Delay 0 to 30 ms, four copies, Rate 0.5", env_of(rack="drift", copies=4, delay="0>30", rate=0.5, mix=0.6), group="drift")
clip("drift-copies", "pad", "Copies 3, 4, 5, 6, Delay 15 ms", env_of(rack="drift", copies="3|4|5|6", delay=15, rate=0.5, mix=0.6), group="drift")
clip("drift-wander", "pad", "Wander 0 to 1, four copies", env_of(rack="drift", copies=4, delay=15, rate=0.5, wander="0>1", mix=0.6), group="drift")
clip("drift-pad", "pad", "Four copies, 15 ms, Rate 0.5", env_of(rack="drift", copies=4, delay=15, rate=0.5, mix=0.6), group="drift-mat", sweep=False)
clip("chorus-pad", "pad", "Reference: the instrument's own Chorus, Mix 50", patch={"chorusMix": 50}, group="drift-mat", sweep=False)
clip("drift-glass", "glass", "Four copies, 15 ms, Rate 0.5", env_of(rack="drift", copies=4, delay=15, rate=0.5, mix=0.6), group="drift-mat", sweep=False)
clip("chorus-glass", "glass", "Reference: the instrument's own Chorus, Mix 50", patch={"chorusMix": 50}, group="drift-mat", sweep=False)
clip("drift-owner", "owner", "Drift, four copies", env_of(rack="drift", copies=4, delay=15, rate=0.5, mix=0.6), group="drift-mat", sweep=False)
clip("glow-owner", "owner", "Afterglow, Kinetics 0.5", env_of(rack="afterglow", time=300, half=0.9, kinetics=0.5), group="glow", sweep=False)

# ---- the blind test: pairs and triples, by id, unlabelled on the page
BLIND = [
    ("A", ["spin-sine", "blind-spin-sine-raw"], "Spin at half the note on the sine: Clean, and Raw. On a near-circle they should be very close."),
    ("B", ["orbit-glass", "orbit-ref-glass"], "Orbit counter-clockwise, and the plain resonator, on Tidal glass."),
    ("C", ["blind-rosette4", "blind-comb4", "blind-rosette2"], "Four-petal Rosette, a four-copy comb, and a two-petal Rosette, on the saw at Width 50. The comb and the two-petal Rosette are the same sound to the bit (both keep every odd harmonic, whole): if you heard a difference between those two, it was not there. The four-petal Rosette keeps only the part of each odd harmonic turning its way."),
    ("D", ["glow-full", "glow-plain"], "Afterglow at Kinetics 1, and the plain delay."),
    ("E", ["drift-pad", "chorus-pad"], "Drift, and the instrument's Chorus, on the saw triad."),
    ("F", ["spin-hz-chord", "spin-ssb-chord"], "Spin Clean in hertz, and a standard frequency shifter, on the chord: they should be the same."),
]
clip("blind-spin-sine-raw", "sine", "Raw, 0.5 times the note", env_of("spin", ratio=0.5, hand=0), group="blind", sweep=False)
clip("blind-rosette4", "saw", "Rosette, four petals", env_of("rosette", petals=4, cls=-1), group="blind", sweep=False)
clip("blind-comb4", "saw", "comb, four copies", env_of("comb", petals=4, cls=-1), group="blind", sweep=False)
clip("blind-rosette2", "saw", "Rosette, two petals", env_of("rosette", petals=2, cls=-1), group="blind", sweep=False)

# The rose standing still: Raw on the saw at simple ratios, and just off one.
ROSES = [("0", "plain"), ("0.25", "a quarter"), ("0.5", "a half"), ("1", "one"), ("1.5", "one and a half"), ("0.51", "just off a half")]

# ---------------------------------------------------------------- rendering a clip

def ssb(x, hz_param, t0=T0, t1=T1):
    """A standard single-sideband shifter, offline: each channel made analytic by the FFT (an ideal
    Hilbert transform) and turned by the swept rate. The reference Spin is heard against."""
    n = len(x); t = np.arange(n) / FS
    a, b = [float(v) for v in hz_param.split(">")]
    u = np.clip((t - t0) / (t1 - t0), 0, 1)
    ph = 2 * np.pi * np.cumsum(a + (b - a) * u) / FS
    out = np.zeros_like(x)
    for c in range(2):
        X = np.fft.fft(x[:, c]); h = np.zeros(n); h[0] = 1; h[1:(n + 1) // 2] = 2
        if n % 2 == 0: h[n // 2] = 1
        an = np.fft.ifft(X * h)
        out[:, c] = (an * np.exp(1j * ph)).real
    return out

def render_clip(cid):
    c = CLIPS[cid]
    if c["ref"]:
        kind, src, par = c["ref"]
        return ssb(render_clip(src), par)
    renderer = "proto" if c["env"] else "stock"
    return C.render(script(c["mat"], c["patch"], c["width"]), renderer, c["env"])

def drawn(cid, end=END):
    c = CLIPS[cid]
    if c["ref"]:
        return render_clip(cid)   # a numpy reference has no screen: its heard pair, as the screen would draw it with the Width on
    lanes = C.render(script(c["mat"], c["patch"], c["width"], what="lanes"), "proto" if c["env"] else "stock", c["env"], record_lanes=True)
    return lanes[:, 0:2] + lanes[:, 2:4]

def figure(x, t, ms=30, points=700):
    seg = x[int(t * FS):int((t + ms / 1000) * FS)]
    step = max(1, len(seg) // points)
    return [[round(float(a), 4), round(float(b), 4)] for a, b in seg[::step]]

def clip_file(name, x, t0=0.5, t1=OFF):
    y = C.normalise(x, -20.0, t0, t1)[:int(END * FS)]
    wav = os.path.join(C.BUILD, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def job(cid):
    c = CLIPS[cid]
    x = render_clip(cid)
    d = drawn(cid)
    times = [1.5, 3.8, 6.2] if c["sweep"] else [3.0]
    pts = [figure(d, t, 30 if c["mat"] not in ("bass",) else 45) for t in times]
    plain = "plain-saw-w100" if c["width"] == 100 and c["mat"] == "saw" else "plain-" + c["mat"]
    ref = render_clip(plain) if not cid.startswith("plain-") else x
    out = {"id": cid, "mat": c["mat"], "label": c["label"], "group": c["group"], "sweep": c["sweep"], "audio": clip_file(cid, x),
           "figs": pts, "fig_t": times, "level": round(C.loud(x, 0.5, OFF) - C.loud(ref, 0.5, OFF), 1),
           "mono": round(C.mono_loss(x, None, 0.5, OFF), 1), "mono_ref": round(C.mono_loss(ref, None, 0.5, OFF), 1)}
    return out

# ---------------------------------------------------------------- the measures on parked settings

PARKED = {
    # name: (type env, what it is)
    "orbit ccw": env_of("orbit", pitch=3, hand=1, decay=400, amount=1),
    "orbit cw": env_of("orbit", pitch=3, hand=-1, decay=400, amount=1),
    "orbit, plain resonator": env_of("orbit", pitch=3, hand=0, decay=400, amount=1),
    "orbit split 6 Hz": env_of("orbit", pitch=2, hand=0, split=6, decay=600, amount=1),
    "axis 45 degrees": env_of("orbit", shape=1, pitch=3, split=30, angle=45, decay=400, amount=1),
    "orbit bank ccw": env_of("orbit", shape=2, pitch=1, hand=1, decay=600, amount=0.5),
    "spin clean 0.5x": env_of("spin", ratio=0.5, hand=1),
    "spin raw 0.5x": env_of("spin", ratio=0.5, hand=0),
    "spin handed 0.5x": env_of("spin", ratio=0.5, hand=0.5),
    "spin mid 0.5x": env_of("spin", ratio=0.5, mid=1),
    "spin clean 20 Hz": env_of("spin", rate=20, hand=1),
    "spin raw 20 Hz": env_of("spin", rate=20, hand=0),
    "spin clean 0.3 Hz mix 50": env_of("spin", rate=0.3, hand=1, mix=0.5),
    "vortex 3 Hz fb 0.7": env_of("spin", rate=3, time=120, feedback=0.7, hand=1),
    "rosette 3": env_of("rosette", petals=3, cls=-1),
    "rosette 4": env_of("rosette", petals=4, cls=-1),
    "rosette 4 against": env_of("rosette", petals=4, cls=1),
    "comb 4": env_of("comb", petals=4, cls=-1),
    "power 2": env_of("power", power=2),
    "power 3": env_of("power", power=3),
    "afterglow kin 1": env_of(rack="afterglow", time=300, half=0.9, kinetics=1),
    "drift 4": env_of(rack="drift", copies=4, delay=15, rate=0.5, mix=0.6),
}
# Where a clean shift puts each partial, for grit_shifted: Clean moves every partial of a note up by the rate.
SHIFTS = {"spin clean 0.5x": lambda f: 0.5 * f, "spin clean 20 Hz": lambda f: 20.0}
LINEAR_TIME_INVARIANT = {"orbit ccw", "orbit cw", "orbit, plain resonator", "axis 45 degrees", "orbit bank ccw", "rosette 3",
                         "rosette 4", "rosette 4 against", "comb 4", "afterglow kin 1"}

def measure(args):
    name, notes, width = args
    env = PARKED[name] if name != "dry" and name != "crush" else {}
    patch = {"planeSnap": 5, "planeMode": "each"} if name == "crush" else {}
    w = {"pluginWidth": width} if width else {}
    x = C.render(C.held_lines(SAW, dict(patch, **w), notes), "proto" if env else "stock", env)
    d = C.render(C.held_lines(SAW, w, notes), "stock")
    out = {"name": name, "notes": len(notes), "width": width or 50, "level": round(C.loud(x) - C.loud(d), 1),
           "mono": round(C.mono_loss(x), 1), "mono_dry": round(C.mono_loss(d), 1), "added": round(C.added(x, d), 1)}
    if len(notes) == 3:
        out["grit"] = round(C.chord(x, F0, TUNE3), 1); out["grit_dry"] = round(C.chord(d, F0, TUNE3), 1)
        if name in SHIFTS: out["grit_shifted"] = round(grit_shifted(x, SHIFTS[name]), 1)
    else:
        out["dirs"] = directions(x); out["dirs_dry"] = directions(d)
    return out

def directions(x, t0=1.0, t1=3.0, f0=F0, hs=9):
    """Each harmonic's power turning counter-clockwise and clockwise as the screen draws it (L across,
    R up), in dB under the whole: the figure as one complex signal z = L + iR, whose positive
    frequencies turn counter-clockwise."""
    seg = x[int(t0 * FS):int(t1 * FS)]
    z = seg[:, 0] + 1j * seg[:, 1]
    Z = np.abs(np.fft.fft(z * np.hanning(len(z)))) ** 2
    n = len(z); tot = Z.sum()
    if C.NULL: Z = Z[::-1].copy()   # the null: the two directions swapped, which every reading must notice
    def at(f): k = int(round(f * n / FS)); return Z[np.arange(k - 3, k + 4) % n].sum()
    return [[round(C.db(at(h * f0) / tot), 1), round(C.db(at(-h * f0) / tot), 1)] for h in range(1, hs + 1)]

def grit_shifted(x, shift, t0=C.HELD_ON + 0.7, t1=C.HELD_OFF):
    """Chord grit for a shifter: the share of the held triad's energy off the places a clean shift puts
    every partial (each note's harmonic k f moved to k f + shift(f)), in dB, with the audit's skirt -
    so what is counted is intermodulation and leakage, not the shift itself. The tuning (just or
    equal) is whichever of the two leaves less off."""
    p = C.spectrum(x, t0, t1)
    fr = np.arange(len(p)); band = (fr >= 20) & (fr <= 20000)
    tot = p[band].sum()
    best = 0.0
    for tun in TUNE3:
        on = np.zeros(len(p), bool)
        for f in (F0,) + tun:
            for k in range(1, int(20000 / f) + 1):
                c = k * f + shift(f)
                if c <= 0: continue
                w = min(26, max(8, 0.012 * c))
                on[max(0, int(round(c - w))):int(round(c + w)) + 1] = True
        off = band & ~on
        if C.NULL: off[:] = False
        if C.NULL_HIGH: off = band
        best = min(best, C.db(p[off].sum() / max(tot, 1e-30), 1e-6))
    return best

def roses():
    out = []
    for r, lab in ROSES:
        env = env_of("spin", ratio=r, hand=0) if r != "0" else {}
        lines = C.held_lines(SAW, {}, [A3], what="lanes")
        lanes = C.render(lines, "proto" if env else "stock", env, record_lanes=True)
        d = lanes[:, 0:2] + lanes[:, 2:4]
        out.append({"ratio": r, "label": lab, "a": figure(d, 2.0, 40, 900), "b": figure(d, 2.6, 40, 900)})
    return out

def at_rest():
    """With no prototype asked, the copy is the core to the bit, on every material and on the owner's preset."""
    rows = []
    for m in MAT:
        l = script(m)
        rows.append({"mat": m, "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    l = script("owner", {"planeTwist": 15, "planeSnap": 6})
    rows.append({"mat": "owner, as it is", "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    l = script("pad", {"planeSnap": 5, "planeMode": "each"})
    rows.append({"mat": "saw triad, Snap 5 each note", "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    return rows

def bench(what):
    """bench.cpp, built against the core as it is and proto.h: `cost` (each type's time a voice in the
    governor's units) or `image` (what each Hilbert pair leaves of the wrong sideband), or `null`."""
    out = os.path.join(C.BUILD, "bench")
    src = os.path.join(HERE, "bench.cpp")
    if not os.path.exists(out) or os.path.getmtime(out) < max(os.path.getmtime(src), os.path.getmtime(os.path.join(HERE, "proto.h"))):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(C.CORE, "include"), "-I", HERE, src, "-o", out], check=True)
    r = subprocess.run([out, what], check=True, capture_output=True, text=True).stdout
    return [l.split() for l in r.strip().splitlines()]

def hilbert_image():
    return [{"sections": int(a), "hz": float(b), "image": float(c)} for a, b, c in bench("image")]

def costs():
    """Timed three times; the dearest of each kept, as the governor's model is set at the dear end."""
    runs = [bench("cost") for _ in range(3)]
    return [{"name": r[0], "ns": max(float(x[i][1]) for x in runs), "units": max(float(x[i][2]) for x in runs)} for i, r in enumerate(runs[0])]

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    res = {"at_rest": at_rest()}
    print("at rest", res["at_rest"])
    with Pool(4) as pool:
        res["clips"] = pool.map(job, list(CLIPS))
        jobs = [(n, TRIAD, None) for n in ["dry", "crush"] + list(PARKED)] + [(n, [A3], None) for n in ["dry", "crush"] + list(PARKED)] \
            + [(n, [A3], 100) for n in ["dry", "orbit ccw", "orbit cw", "rosette 4", "rosette 4 against", "comb 4", "spin raw 0.5x", "spin clean 0.5x"]]
        res["measures"] = pool.map(measure, jobs)
    res["roses"] = roses()
    res["hilbert"] = hilbert_image()
    res["cost"] = costs()
    # the blind test's files: copies under names that do not give them away
    rnd = random.Random(30112026)
    blind = []
    for key, ids, answer in BLIND:
        order = ids[:]; rnd.shuffle(order)
        files = []
        for i, cid in enumerate(order):
            name = "blind-%s%d" % (key.lower(), i + 1)
            shutil.copy(os.path.join(AUDIO, cid + ".mp3"), os.path.join(AUDIO, name + ".mp3"))
            files.append({"file": "audio/%s.mp3" % name, "is": CLIPS[cid]["label"], "id": cid, "mat": CLIPS[cid]["mat"]})
        blind.append({"key": key, "files": files, "answer": answer})
    res["blind"] = blind
    res["linear"] = sorted(LINEAR_TIME_INVARIANT)
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), separators=(",", ":"))
    print("clips", len(res["clips"]), "files", len(os.listdir(AUDIO)))

if __name__ == "__main__":
    main()
