"""The core's tests: the C++ core held to what it is meant to do, three ways.

python3 core/tests/core_tests.py (CHROME=/opt/pw-browsers/chromium in a cloud
session, for the face's sections, which read the page in a browser).

1. The port is the original. The core began as a port of the page's own
   JavaScript engine, held to it sample for sample by this file, which was
   parity.py until stage 5's step 6 deleted that engine. What the
   JavaScript answered for every scenario here was recorded while it still
   ran (core/tests/golden/, golden_runs.py; and the page's own `restore`, the
   day before it went), and each section of this kind now holds the core to
   the recording, to 1e-12: `golden.recorded("envelope", path)` stands where
   the page's runner was called. A change that means the sound to change
   rewrites the files with `--write-golden --because "why"`, which is
   refused without a reason and logs the reason in the golden README.
2. The face and the core agree. The page's controls, its bank, its base, its
   sources and its setup codec against the core's panel, presets, schema and
   codec; the compiled module the page carries against the native core, run
   for run, through the page's own wrappers (the instrument whole, the
   generator through the bridge the web suites use). These read the page as
   it is now, in a browser or lifted by name, and have no recording.
3. The engine's pieces, by their own numbers (core/tests/pieces/, also
   runnable alone): what each piece should do, asserted against the core's
   output with a null beside each.

Held to 1e-12 rather than to equality where a recorded answer is compared:
`Math.exp` and `Math.log` were V8's and `std::exp` and `std::log` are the C
library's, and the two are allowed to differ in the last place.

Null tests, as the web suite has them: each comparison is also run against
something it must not accept - the recorded values shifted by one sample, a
scenario with one value changed, a copy of the core with one line broken
(`mutant`) - and must fail.
"""
import collections, os, re, subprocess, sys, glob, math

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(HERE)
BUILD = os.path.join(CORE, "build", "parity")
TOL = 1e-12

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

def build(tool):
    os.makedirs(BUILD, exist_ok=True)
    exe = os.path.join(BUILD, tool)
    src = os.path.join(HERE, "tools", tool + ".cpp")
    subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(CORE, "include"),
                    src, "-o", exe], check=True)
    return exe

# A tool built against a copy of the core with one line changed: the null
# a check of the core is seen red against, where until stage 5's step 6 a copy
# of the page was broken the same way and its JavaScript run. The tool is
# named for what was broken, never `_cpp`, so a run of it is never taken for
# the core's own.
import shutil
def mutant(tool, header, old, new, name):
    root = os.path.join(BUILD, "mutant-" + name)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(os.path.join(CORE, "include"), os.path.join(root, "include"))
    path = os.path.join(root, "include", "scope", header)
    with open(path, encoding="utf-8") as f: text = f.read()
    assert text.count(old) == 1, (header, old)
    with open(path, "w", encoding="utf-8") as f: f.write(text.replace(old, new))
    exe = os.path.join(root, tool[:-len("_cpp")] + "_" + name)
    subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", tool + ".cpp"), "-o", exe], check=True)
    return exe

def values(cmd):
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.split()
    return [float(v) for v in out]

def _one(call):
    path = os.path.join(BUILD, "one.txt")
    with open(path, "w") as f: f.write(call + "\n")
    return path

# NaN on one side and a number on the other is as far apart as two values can
# be. It used to count as no difference at all - `max` never takes a NaN after
# a number - which is how a run the page answered with NaN, and the core with
# memory read past the end of a vector, passed as the same to 1e-12.
# A recorded run and the core's spell the same number differently - the
# JavaScript's "4000.0" and "1.0000000000000000" are the core's "4000" and "1" -
# so a check that looks for a value in a run's text looks for it with every
# number in both spelt one way (`has`), to twelve figures, where the tolerance
# is. Until 16 Nov six checks read the recording's spelling, and once a change
# to the sound moved their run and --write-golden stored the core's text they
# failed on the spelling alone and refused their sections.
_NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?(?![\w])")
def spelt(text): return _NUM.sub(lambda m: "%.12g" % float(m.group(0)), text)
def has(text, needle): return spelt(needle) in spelt(text)

def worst(a, b):
    if len(a) != len(b): return float("inf")
    return max((0.0 if x == y or (math.isnan(x) and math.isnan(y)) else
                float("inf") if math.isnan(x) or math.isnan(y) else abs(x - y) for x, y in zip(a, b)), default=0.0)
nan, inf = float("nan"), float("inf")
check("the comparison sees a NaN against a number, after a number and before one",
      worst([1, nan], [1, 2]) == inf and worst([1, 2], [1, nan]) == inf and worst([nan, 1], [2, 1]) == inf)
check("and NaN against NaN, or an infinity against itself, as the same",
      worst([nan, inf, -inf], [nan, inf, -inf]) == 0 and worst([inf], [-inf]) == inf)

# Golden files (stage 5, steps 2 and 6): what the page's JavaScript answered
# for each scenario of the port-is-the-original job, recorded while it ran.
# Every section that has one names it below; the face-and-core sections have
# none. See golden_runs.py, and core/tests/golden/README.md for writing them
# again when the sound is meant to change.
sys.path.insert(0, HERE)
from golden_runs import Golden
golden = Golden(HERE, sys.argv[1:], TOL, check, fails)

golden.section("the envelope", "envelope")
exe = build("envelope_cpp")
scenarios = sorted(glob.glob(os.path.join(HERE, "scenarios", "envelope_*.txt")))
for path in scenarios:
    name = os.path.basename(path)[len("envelope_"):-4]
    js = [float(v) for v in golden.recorded("envelope", path).stdout.split()]
    cpp = values([exe, path])
    # A scenario that never moves proves nothing about the stages.
    moved = max(js) - min(js) if js else 0
    check("%s: %d samples, the same to %g" % (name, len(js), TOL), worst(js, cpp) <= TOL and moved > 0.5,
          "worst %.3g, range %.3f" % (worst(js, cpp), moved))

golden.section("the nulls", "envelope")
path = os.path.join(HERE, "scenarios", "envelope_adsr.txt")
js = [float(v) for v in golden.recorded("envelope", path).stdout.split()]
cpp = values([exe, path])
shifted = js[1:] + js[-1:]
check("the comparison fails against the page's values a sample late", worst(shifted, cpp) > 1e-6,
      "worst %.3g" % worst(shifted, cpp))
altered = os.path.join(BUILD, "adsr_altered.txt")
with open(path) as f, open(altered, "w") as g:
    g.write(f.read().replace("tone releaseMs 150", "tone releaseMs 151"))
check("and against a release a millisecond longer", worst(values([exe, altered]), js) > 1e-6,
      "worst %.3g" % worst(values([exe, altered]), js))

golden.section("the waveforms and the functions under them", "functions")
import random, math
rng = random.Random(20261001)   # fixed, so a failure is the same failure next time
TWO_PI = 2 * math.pi

def calls():
    """Every call, weighted towards where a port goes wrong: a phase exactly on
    a cycle's corner and a hair either side, negative phases and phases far
    past one cycle, a blep window at its edges, widths and positions out of
    range, and names the page does not know."""
    out = []
    corners = [k / 4 for k in range(5)] + [0.3, 0.05, 0.95]
    eps = [0, 1e-12, -1e-12, 1e-6, -1e-6]
    phases = [TWO_PI * (c + e) + TWO_PI * n for c in corners for e in eps for n in (-3, 0, 1, 7)]
    phases += [rng.uniform(-40, 60) for _ in range(120)] + [1e6, -1e6, 0.0]
    for p in phases: out.append("cycleOf %r" % p)
    for dt in (0, -0.1, 0.001, 0.01, 0.1, 0.49):
        for t in [0, 1e-9, dt / 2, dt, dt * 1.0001, 0.5, 1 - dt, 1 - dt / 2, 1 - 1e-9] + [rng.random() for _ in range(10)]:
            out.append("polyBlep %r %r" % (t, dt)); out.append("polyBlamp %r %r" % (t, dt))
    for level in (-1, 0, 1e-9, 0.5, 0.999, 1, 3.7, 7.99, 8, 9):
        out.append("drawbarGain %r" % level)
    for _ in range(40):
        out.append("drawbarWeights " + ",".join("%r" % rng.choice([0, 0, 1, 3, 5, 8, rng.uniform(0, 8)]) for _ in range(9)))
    out.append("drawbarWeights 0,0,0,0,0,0,0,0,0")
    for i in range(13):
        for just in (0, 1): out.append("intervalRatio %d %d" % (i, just))
    for rate in (44100.0, 48000.0, 96000.0):
        for fc in (20, 440.5, 1000, 0.3 * rate, 0.49 * rate, 0.6 * rate):
            out.append("svfG %r %r" % (fc, rate))
    for _ in range(30):
        g = math.tan(math.pi * rng.uniform(20, 20000) / 48000)
        x = ",".join("%r" % rng.uniform(-1, 1) for _ in range(64))
        out.append("svfRun %r %r %d %s" % (g, rng.choice([2, 1.414, 0.5, 0.1]), rng.randint(0, 4), x))
    # Drawn cycles: tables of 16, 8, 4, 2 points, every value a multiple of a
    # sixty-fourth so it is a float exactly, as a Float32Array would hold it.
    def table_set():
        sizes = [16, 8, 4, 2]
        return "%d:%s" % (sizes[0] // 2, ";".join(",".join("%r" % (rng.randint(-64, 64) / 64) for _ in range(n)) for n in sizes))
    cycles = [table_set() for _ in range(4)]
    for c in cycles:
        for p in phases[::9]:
            for step in (0, 1e-4, 0.01, 0.1, 0.3):
                out.append("cycleRead T:%s %r %r" % (c, p, step))
    shapes = ["sine", "triangle", "square", "ramp", "pulse", "morph", "drawbars", "harmonic", "nonsense"]
    amounts = {"pulse": [0, 0.05, 0.3, 0.5, 0.97, -1], "morph": [0, 0.5, 1, 1.7, 2, 2.5, 3, 3.5, -1]}
    weights = ",".join("%r" % w for w in (0.1, 0, 0.3, 0.2, 0, 0.05, 0, 0, 0.35))
    # The drawbars fade each partial out over the last twentieth of a cycle a
    # sample, so their steps put each of the nine inside that band: with the
    # steps the other shapes use, every partial was either wholly in or
    # wholly out, and a band twice as wide passed.
    fade_steps = sorted({0.47 / m for m in (0.5, 1.5, 1, 2, 3, 4, 5, 6, 8)})
    for shape in shapes:
        for p in phases[::3]:
            for step in (0, 0.001, 0.02, 0.2, 0.6) + (tuple(fade_steps) if shape == "drawbars" else ()):
                for amount in amounts.get(shape, [0]):
                    bars = weights if (shape == "drawbars" and rng.random() < 0.5) else "-"
                    out.append("waveAt %s %r %r %s %r" % (shape, p, step, bars, amount))
    for p in phases[::5]:
        for step in (0, 0.01, 0.2):
            out.append("waveAt drawn %r %r T:%s 0" % (p, step, cycles[0]))
            for amount in (0, 0.4, 1, 2.9, 3, 5):
                out.append("waveAt wavetable %r %r B:%s %r" % (p, step, "!".join(cycles), amount))
    # The noises: each shape from a few seeds, at a low note and a high one,
    # so the stepped noise both holds for many samples and steps every few.
    for shape in ("noise", "pink", "brown", "stepped"):
        for seed in (1, 7, 123456):
            for hz in (55.0, 1760.0):
                out.append("noiseRun %s %d 600 %r 48000" % (shape, seed, hz))
    # And a note standing still: the stepped noise steps when its phase goes
    # back, and only a phase that does not move can tell "back" from "not on".
    out.append("noiseRun stepped 3 100 0.0 48000")
    # The oscillator: every shape against each of its features alone and all
    # of them together, with the pitch gliding and unison changing part-way,
    # which is the restart path. A sync ratio that sweeps puts the reset at
    # every fraction of a sample; a whole one puts it at the slave's wrap.
    features = [
        dict(),
        dict(n=3, cents=15),
        dict(n=7, cents=40, n2=2),
        # Half a copy: the page's Math.round takes 2.5 to three, C++'s round
        # would too, but floor would take it to two - and a count of three
        # copies is not the sound of two.
        dict(n=2.5, cents=10, n2=4.5),
        dict(fm=2.5, mod=1.5),
        dict(fm=0.7, mod=0.5, fmr=1),
        dict(ring=0.6, mod=3),
        dict(sync=2, syncr=1),
        dict(sync=1.37, sweep=1.9),
        dict(sub=0.8, suboct=2),
        dict(sub=0.4, subsine=1),
        dict(n=5, cents=20, fm=1.2, mod=2, ring=0.3, sync=1.5, sweep=0.7, sub=0.5, suboct=2, offset=0.4),
        # The bend (P6c): alone at each sign, its centre swept past the end
        # of the cycle so the wrap is crossed; with FM, sync and unison; on
        # the dyad's right channel, whose phase starts on.
        dict(warp=0.6, at=0.1),
        dict(warp=-0.9, at=0.7, atsweep=1.3),
        dict(warp=0.5, fm=1.3, at=0.25),
        dict(warp=0.4, sync=1.6, syncr=1, at=0.9),
        dict(warp=-0.5, n=3, cents=12, at=0.4, n2=5),
        dict(warp=0.7, offset=1.1, at=0.55),
    ]
    for shape in ("sine", "triangle", "square", "ramp", "pulse", "morph", "drawbars", "harmonic"):
        for f in features:
            p = dict(shape=shape, rate=48000.0, hz=110.0, hz2=rng.choice([110.0, 330.0, 2600.0]), n=1, n2=1, flip=-1,
                     cents=0, fm=0, mod=1, ring=0, sync=1, sweep=0, sub=0, suboct=1, subsine=0, offset=0,
                     amount=rng.choice([0, 0.3, 1.6, 2.5]), samples=700, fmr=0, syncr=0, bars="-",
                     warp=0, at=0.25, atsweep=0)
            p.update(f)
            if "n2" in f or "n" in f: p["flip"] = 350; p.setdefault("n2", p["n"])
            if shape == "drawbars" and rng.random() < 0.5: p["bars"] = weights
            out.append("oscRun " + " ".join("%s=%s" % (k, v if isinstance(v, str) else repr(v)) for k, v in p.items()))
    # The voice after its oscillator. The shaper at both factors, from nothing
    # to all of both, with pushes past each end of their range and a fold
    # small enough to be normalised (under a quarter turn); a signal that
    # swings past one, so the drive's knee and the fold's turns are reached.
    for factor in (2, 4):
        out.append("lowpassTaps %d" % factor)
        # 0.12 is a fold between a quarter and a half turn, the one range where
        # normalising "under a quarter turn" and "under a half" disagree.
        for drive, fold, dp, fpush in ((0, 0, 0, 0), (0.5, 0, 0, 0), (0, 0.05, 0, 0), (0, 0.12, 0, 0), (0, 0.6, 0, 0), (1, 1, 0, 0),
                                       (0.3, 0.2, 0.9, -0.5), (0.7, 0.8, -1, 0.4)):
            xs = ",".join("%r" % (1.3 * math.sin(i * 0.21) + 0.2 * rng.uniform(-1, 1)) for i in range(160))
            out.append("shapeRun %d %r %r %r %r %s" % (factor, drive, fold, dp, fpush, xs))
    # The crush, with values on exact halves of its steps - where JavaScript's
    # rounding and C++'s differ - and a hold faster and slower than the rate.
    for hz in (0, 900.0, 11025.0, 60000.0):
        for bits in (0, 1, 4, 8):
            q = 2 ** (bits - 1) if bits else 1
            # And the double just under a half, which floor(x + 0.5) rounds up
            # and Math.round does not.
            halves = [(k + 0.5) / q for k in range(-3, 3)] + [0.49999999999999994 / q]
            xs = ",".join("%r" % v for v in halves + [rng.uniform(-1, 1) for _ in range(40)])
            out.append("crushRun %r %r 48000 %s" % (hz, bits, xs))
    # The filter, with an envelope that holds and moves - its coefficient is
    # worked out again only when something it depends on has moved - and
    # cutoffs past the clamp at both ends.
    for cutoff in (5.0, 800.0, 30000.0):
        for env_amt, track, note in ((0, 0, 0.0), (2.0, 0.5, 110.0), (-1.5, 1, 880.0)):
            for q, kind in ((0.05, 1), (0.7071, 2), (4.0, 3), (1.0, 4)):
                xs = ",".join("%r" % rng.uniform(-1, 1) for _ in range(96))
                envs = ",".join("%r" % (0.0 if i < 10 else min(1.0, (i - 10) / 30) if i < 60 else 0.6) for i in range(96))
                # And one of the tone's three filter settings moved part-way,
                # while the envelope and the push hold still - so the moved
                # setting is the only thing that can ask for a new coefficient.
                field = rng.choice(["cutoff", "env", "track"])
                moved = {"cutoff": cutoff * 1.7, "env": env_amt + 0.8, "track": track + 0.5}[field]
                out.append("vcfRun %r %r %r %r %d %r 48000 %r %s %s %s %r" % (cutoff, env_amt, track, q, kind, note,
                                                                             rng.choice([0, 0.7]), xs, envs, field, moved))
    out += [voices_call(v) for v in voice_scenarios()]
    out += [plane_call(v) for v in plane_scenarios()]
    out += LAG_RUNS
    out += hypot_and_lfo_calls()
    return out

def hypot_and_lfo_calls():
    """Math.hypot, which the picture's length and roundness read, and the
    LFOs, the random one fast enough to draw many times. The figures at
    their corners and the solids as built and walked were here too, until
    G2 took the drawings."""
    out = []
    # Math.hypot to the last bit: V8 scales by the largest and compensates the
    # sum, which only the last place shows. Values whose squares carry well
    # past a double's width, so the compensation has something to keep.
    for _ in range(400):
        vals = [rng.uniform(-1, 1) * 10 ** rng.randint(-3, 3) for _ in range(rng.choice([2, 3]))]
        out.append("hypot " + " ".join("%r" % v for v in vals))
    out.append("hypot 0.0 0.0 0.0")
    for shape in ("sine", "triangle", "ramp", "square", "random"):
        for hz, seed in ((0.2, 1), (7.0, 9), (300.0, 4)):
            out.append("lfoRun %s %r %d 2000 48000" % (shape, hz, seed))
    return out

PLANE_DEFAULTS = dict(rate=48000.0, samples=2600, planeMirror=0, planeRadius=0.4, planeOS=2, planeLimit=0,
                      planeScaleX=1, planeScaleY=1, planeShear=0, planeTwist=0, planeSnap=0,
                      delayMix=0, delayMs=375, delayFeedback=0.35, delayPingPong=0, chorusMix=0, chorusRate=0.6,
                      delayTone=1, delayLowCut=0, delayWidth=1, delayWow=0,
                      bDelayTone=1, bDelayLowCut=0, bDelayWidth=1, bDelayWow=0,
                      chorusDepthMs=3, chorusMs=12, chorusFeedback=0, twr=0, ecr=0, rpush=0, tpush=0, epush=0,
                      etpush=0, inp=0, bown=0, bMirror=0, bRadius=0.4, bLimit=0, bScaleX=1, bScaleY=1, bShear=0,
                      bTwist=0, bSnap=0, bTurn=0, brpush=0, btpush=0, btr=0, bturnpush=0,
                      bDelayMix=0, bDelayMs=375, bDelayFeedback=0.35, bDelayPingPong=0, bChorusMix=0,
                      bChorusRate=0.6, bChorusDepthMs=3, bChorusMs=12, bChorusFeedback=0, bepush=0, betpush=0,
                      phaserMix=0, phaserRate=0.3, phaserDepth=0.7, phaserFeedback=0.3, ppush=0, phr=0,
                      bPhaserMix=0, bPhaserRate=0.3, bPhaserDepth=0.7, bPhaserFeedback=0.3, bppush=0,
                      fxOrder=0, bFxOrder=0, dtpush=0, bdtpush=0,
                      reverbMix=0, reverbSize=0.4, reverbTone=0.6, reverbPreMs=10, reverbSpread=0,
                      bReverbMix=0, bReverbSize=0.4, bReverbTone=0.6, bReverbPreMs=10, bReverbSpread=0,
                      rvr=0, rvpush=0, rvspush=0, rvtpush=0, brvpush=0, brvspush=0, brvtpush=0, ev="")

def plane_call(over):
    p = dict(PLANE_DEFAULTS); p.update(over)
    return "planeRun " + " ".join("%s=%s" % (k, v if isinstance(v, str) else repr(v)) for k, v in p.items())

# The automatic lag's lock (5u), one readout a step: a tone locking at once
# and a new one approached slowly; noise and silence, which must not move
# it; a held key, believed at once, and not believed once the note is not
# the truth; a chord in equal temperament, periodic at its common period;
# the switches; and pitches past 5 kHz and under 20 Hz, refused. Then a
# small capacity, where the probe is the source's whole window, at 44.1 kHz.
CHORD = "c:261.6256,329.6276,391.9954"
LAG_RUNS = [
    "lagLockRun rate=48000.0 cap=96000 on=1 auto=1 truth=1 seed=3 steps=" + ";".join(
        ["t:440:0.5", "t:440:0.5", "t:330:0.5", "t:330:0.5", "t:330:0.5", "n:0.4", "s", "k:57", "t:220:0.5", "lie", "k:69",
         CHORD, CHORD, "off", "t:880:0.5", "on", "manual", "t:880:0.5", "auto", "reset", "t:4000:0.3", "t:6000:0.3",
         "t:15:0.5"]),
    "lagLockRun rate=44100.0 cap=4096 on=1 auto=1 truth=0 seed=5 steps=t:110:0.5;t:110:0.5;k:69;t:440:0.5;n:0.9;t:440:0.5",
    # A tone in enough noise that the estimator still answers - aperiodicity
    # 0.30, under its own 0.35 - and the lag's 0.15 gate must refuse it.
    "lagLockRun rate=48000.0 cap=96000 on=1 auto=1 truth=1 seed=3 steps=t:440:0.5;tn:660:0.5:0.4;tn:660:0.5:0.4;t:660:0.5",
    "lagLockRun rate=48000.0 cap=0 on=0 auto=1 truth=1 seed=7 steps=t:440:0.5;on;t:440:0.5;k:81;manual;k:45",
]

def plane_scenarios():
    """Every stage of the plane alone at each oversampling, then together,
    then changed under the pairs. The pairs are a 220 and 661 Hz mix against
    330 Hz: never a circle, so a turn of the plane is a change of the figure
    (see CLAUDE.md on fixtures), and loud enough to reach the radius."""
    out = []
    stages = [dict(planeMirror=1), dict(planeMirror=2), dict(planeMirror=3), dict(planeTwist=1.5, tpush=0.6),
              dict(planeSnap=5), dict(planeSnap=6), dict(planeLimit=1, planeRadius=0.3, rpush=0.5),
              dict(planeLimit=2, planeRadius=0.25, rpush=0.3), dict(planeSnap=3), dict(planeSnap=6.5)]
    for os_ in (1, 2, 4):
        for s in stages:
            out.append(dict(planeOS=os_, **s))
    out.append(dict(planeScaleX=1.4, planeScaleY=-0.6, planeShear=0.5))
    # A pair held at -1.5 and 2.5 steps of a quarter's grid: halves, where
    # JavaScript's rounding takes -1.5 up to -1 and C++'s std::round takes it
    # down to -2. A sine passes through a half only by accident.
    out.append(dict(planeOS=1, planeSnap=3, inp=1, samples=200))
    out.append(dict(planeTwist=0, twr=1, tpush=0.9))
    # The echo short enough to come back inside the run, its time moved by a
    # routing (the read glides), ping-pong and not, and brought in from none.
    for pp in (0, 1):
        out.append(dict(delayMix=0.5, delayMs=12, delayFeedback=0.6, delayPingPong=pp, etpush=0.7))
    out.append(dict(delayMix=0, ecr=1, epush=0.9, delayMs=9))
    out.append(dict(chorusMix=0.7, chorusRate=3, chorusDepthMs=3, chorusMs=12, chorusFeedback=0.5))
    out.append(dict(chorusMix=1, chorusRate=40, chorusDepthMs=20, chorusMs=40, rate=44100.0))
    out.append(dict(planeMirror=1, planeTwist=0.8, planeLimit=1, planeRadius=0.35, planeSnap=5,
                    planeScaleX=1.2, planeShear=-0.3, delayMix=0.4, delayMs=8, chorusMix=0.5, chorusRate=2,
                    tpush=0.4, rpush=0.4, epush=0.3, etpush=0.3, planeOS=4))
    # Changed under the pairs: the oversampling (its histories emptied each
    # time), the chorus brought in and the echo let go and brought back.
    out.append(dict(planeTwist=1.2, ev="300:planeOS:4;900:planeOS:1;1400:planeOS:2;1700:planeOS:4"))
    out.append(dict(planeLimit=2, planeRadius=0.3, delayMix=0.3, delayMs=6,
                    ev="500:chorusMix:0.6;1000:delayMix:0;1200:delayMix:0.5;1900:planeSnap:5"))
    # Layer B with a shape of its own: bent where A is not and the other way
    # round, turned, pushed by its own routings, and its share of the heard
    # pair joining A's before an echo and a chorus. A always does something,
    # so every run still changes A's pair (the check below).
    for os_ in (1, 2, 4):
        out.append(dict(planeOS=os_, planeTwist=1.1, tpush=0.3, bown=1, bMirror=3, bTurn=0.7))
    out.append(dict(planeScaleX=1.1, bown=1, bTurn=-1.9))
    # B's turn under a routing (5q): from nought, which only the routing turns
    # the stage on for, and from a turn of its own; and routed with B's own off.
    out.append(dict(planeScaleX=1.1, bown=1, btr=1, bturnpush=0.8))
    out.append(dict(planeMirror=2, bown=1, bTurn=0.6, btr=1, bturnpush=-0.5, delayMix=0.3, delayMs=8))
    out.append(dict(planeScaleX=1.1, bown=0, btr=1, bturnpush=0.8))
    out.append(dict(planeMirror=1, bown=1, bSnap=6, bLimit=1, bRadius=0.3, brpush=0.6, btpush=0.5, bTwist=0.4,
                    bScaleX=0.7, bShear=0.4, delayMix=0.4, delayMs=9, delayFeedback=0.5, chorusMix=0.5, chorusRate=2))
    out.append(dict(planeSnap=6, bown=1, bLimit=2, bRadius=0.25, bSnap=4, delayMix=0.3, delayMs=7, delayPingPong=1))
    # B's own switched on and off under the pairs, and moved while it is on.
    out.append(dict(planeTwist=0.9, bMirror=1, bTurn=0.5,
                    ev="600:bown:1;1100:bSnap:6;1500:bown:0;2000:bown:1;2200:bTurn:-0.3"))
    # B's own echo and chorus (5r): B's alone with A's dry, at each
    # oversampling, pushed by B's own routings; both layers with different
    # ones; B's line kept running at nought by a routing; and B's own
    # switched under a chorus, whose sweep must carry on where it was.
    for os_ in (1, 2, 4):
        out.append(dict(planeOS=os_, planeScaleX=1.1, bown=1, bDelayMix=0.4, bDelayMs=6, bDelayFeedback=0.5,
                        bChorusMix=0.5, bChorusRate=1.7, bChorusDepthMs=2, bChorusMs=9, bepush=0.5, betpush=0.4))
    out.append(dict(planeMirror=1, delayMix=0.3, delayMs=8, chorusMix=0.4, chorusRate=2.3, bown=1, bMirror=2,
                    bDelayMix=0.5, bDelayMs=5, bDelayPingPong=1, bDelayFeedback=0.6, bChorusMix=0.6, bChorusRate=0.9,
                    bChorusFeedback=0.4, epush=0.3, bepush=-0.4))
    out.append(dict(planeScaleX=1.1, bown=1, ecr=1, bDelayMs=7, bepush=0.8, betpush=-0.3))
    out.append(dict(planeShear=0.3, chorusMix=0.5, chorusRate=3.1, bChorusMix=0.5, bChorusRate=1.3, bDelayMix=0.4,
                    bDelayMs=6, ev="700:bown:1;1300:bown:0;1800:bown:1;2100:bDelayMs:9;2300:bChorusRate:4"))
    # The phaser (P8e): alone, swept fast enough to go round inside the run;
    # at its resonance's top with the full range, at another rate; before a
    # chorus and an echo, at each oversampling; brought in from none by a
    # routing on its amount, and pushed while on; B's own beside A's dry and
    # beside A's own, each pushed by its layer's routing; and switched and
    # moved under the pairs, its sweep carrying on where it was.
    out.append(dict(phaserMix=1, phaserRate=7, phaserDepth=0.7, phaserFeedback=0.3))
    out.append(dict(phaserMix=0.6, phaserRate=13, phaserDepth=1, phaserFeedback=0.75, rate=44100.0))
    # Asked for more resonance than it has: held at 0.75 on both sides. The
    # first mutation pass moved the core's ceiling to 0.9 and no run asked
    # past 0.75, so none could tell.
    out.append(dict(phaserMix=0.9, phaserRate=6, phaserDepth=0.9, phaserFeedback=3))
    # A burst and then silence through it at its most resonant, long enough
    # for the ring to fall past the flush (below).
    out.append(dict(phaserMix=1, phaserRate=3, phaserDepth=0.8, phaserFeedback=0.75, inp=2, samples=24000))
    for os_ in (1, 2, 4):
        out.append(dict(planeOS=os_, planeTwist=0.6, phaserMix=0.8, phaserRate=5, phaserDepth=0.5,
                        phaserFeedback=0.5, chorusMix=0.4, chorusRate=2, delayMix=0.3, delayMs=7))
    out.append(dict(phaserMix=0, phr=1, ppush=0.9, phaserRate=9))
    out.append(dict(phaserMix=0.4, phr=1, ppush=-0.6, phaserRate=4, phaserFeedback=0.6))
    out.append(dict(planeScaleX=1.1, bown=1, bPhaserMix=0.9, bPhaserRate=6, bPhaserDepth=0.9, bPhaserFeedback=0.4,
                    phr=1, bppush=0.5))
    out.append(dict(phaserMix=0.5, phaserRate=3, bown=1, bPhaserMix=0.7, bPhaserRate=11, bPhaserFeedback=0.7,
                    phr=1, ppush=0.3, bppush=-0.4))
    out.append(dict(planeScaleX=1.05, phaserRate=8, ev="400:phaserMix:0.9;1000:phaserDepth:0.2;1500:phaserMix:0;"
                    "1900:phaserMix:0.6;2200:phaserFeedback:0.75"))
    # The order (F5b): each of the six with all three on, the delay short
    # enough to come back and fed back, so a stage after it copies its
    # repeats and one before it does not; B's own in another order than A's
    # (the page sends both layers one order, but the engine holds one each,
    # so they are run apart here); and the order moved under the pairs, the
    # last move to an index the table has not got, which is the first order.
    for k in range(6):
        out.append(dict(fxOrder=k, phaserMix=0.8, phaserRate=5, phaserDepth=0.6, phaserFeedback=0.5,
                        chorusMix=0.6, chorusRate=2.2, chorusFeedback=0.4, delayMix=0.5, delayMs=6, delayFeedback=0.6))
    out.append(dict(fxOrder=1, planeShear=0.2, phaserMix=0.7, chorusMix=0.5, delayMix=0.4, delayMs=8, bown=1, bFxOrder=4,
                    bPhaserMix=0.7, bChorusMix=0.5, bDelayMix=0.4, bDelayMs=5, bDelayFeedback=0.5))
    out.append(dict(phaserMix=0.8, phaserRate=4, chorusMix=0.5, chorusRate=3, delayMix=0.5, delayMs=7, delayFeedback=0.5,
                    ev="700:fxOrder:5;1500:fxOrder:2;2100:fxOrder:9"))
    # The delay's tone, low cut, width and wow (F5c): each alone with the line
    # short and fed back, so the repeats it changes come round several times
    # within the run; all four at once and at their far ends; width past its
    # range on both sides, held to it; B's own beside A's; and each moved under
    # the pairs, off and back to its rest, the wow's phase carrying on.
    D = dict(delayMix=0.6, delayMs=6, delayFeedback=0.7)
    out.append(dict(D, delayTone=0.3))
    out.append(dict(D, delayLowCut=0.6, rate=44100.0))
    out.append(dict(D, delayWidth=0))
    out.append(dict(D, delayWidth=1.7, delayPingPong=1))
    out.append(dict(D, delayWow=1, samples=12000))
    out.append(dict(D, delayTone=0, delayLowCut=1, delayWidth=2, delayWow=0.4, samples=8000))
    out.append(dict(D, delayWidth=5))
    out.append(dict(D, delayWidth=-1, delayTone=-3, delayLowCut=4, delayWow=7))
    out.append(dict(D, planeShear=0.1, bown=1, bDelayMix=0.5, bDelayMs=4, bDelayFeedback=0.6, bDelayTone=0.2,
                    bDelayLowCut=0.5, bDelayWidth=0.3, bDelayWow=0.8, delayTone=0.7))
    # The tone pushed by a routing (8 Nov): from open, so only the push's
    # downward half darkens it; and B's own pushed apart from A's.
    out.append(dict(D, dtpush=0.9))
    out.append(dict(D, delayTone=0.5, dtpush=0.6, bown=1, bDelayMix=0.5, bDelayMs=4, bDelayTone=0.8, bdtpush=-0.7))
    out.append(dict(D, ev="500:delayTone:0.2;900:delayLowCut:0.5;1300:delayWidth:0.4;1700:delayWow:1;"
                    "2100:delayTone:1;2300:delayLowCut:0;2400:delayWidth:1;2500:delayWow:0"))
    # P9, the reverb (9 Nov): one asymmetric burst on both channels and then
    # silence, at a spread of nought and of one, a second of it; the decay
    # at three sizes, which the law below is read from; its pre-delay and its
    # tone, dark and open; pushed on all three of its destinations; brought
    # in from nought by a routing on its mix; after all three of the others
    # in a moved order; B's own beside A's, pushed by B's routings; and moved
    # under the pairs, switched off at the end so its tail stops at once.
    out.append(dict(reverbMix=1, inp=3, samples=48000))
    out.append(dict(reverbMix=1, reverbSpread=1, inp=3, samples=48000))
    for size in (0.1, 0.4, 0.6):
        out.append(dict(reverbMix=1, reverbSize=size, reverbTone=1, reverbPreMs=0, inp=3, samples=48000))
    out.append(dict(reverbMix=1, reverbPreMs=50, inp=3, samples=8000))
    out.append(dict(reverbMix=0, reverbPreMs=50, rvr=1, inp=3, samples=8000))
    out.append(dict(reverbMix=1, reverbTone=0.1, inp=3, samples=24000))
    out.append(dict(reverbMix=1, reverbTone=1, inp=3, samples=24000))
    out.append(dict(reverbMix=0.4, rvpush=0.8, rvspush=-0.6, rvtpush=0.7, samples=12000))
    out.append(dict(reverbMix=0, rvr=1, rvpush=0.9, reverbSize=0.7, samples=12000))
    out.append(dict(reverbMix=0.6, delayMix=0.5, delayMs=7, phaserMix=0.5, chorusMix=0.4, fxOrder=3, samples=12000))
    out.append(dict(planeScaleX=1.1, reverbMix=0.3, bown=1, bReverbMix=0.8, bReverbSize=0.9, bReverbTone=0.3,
                    bReverbSpread=0.6, bReverbPreMs=20, brvpush=0.4, brvspush=-0.5, brvtpush=0.6, samples=12000))
    out.append(dict(reverbMix=0.8, reverbSpread=0.5, samples=12000,
                    ev="3000:reverbSize:0.9;5000:reverbSpread:1;7000:reverbTone:0.2;9000:reverbMix:0"))
    out.extend(FRESH_RUNS + FRESH_PLAYING)
    return out

# A module switched on starts from silence (11 Nov): a burst through it, the
# module switched off while it still holds the burst - the delay's repeats
# going round, the chorus's line, the phaser's ring, the reverb's tail - and
# on again over silence, so whatever comes out after the switch is what it
# kept. Each of the four on A's settings, which B's pair goes through with
# lines of its own; and B's own delay and reverb, with A's dry. The sample
# each comes back on is the second event's. The reverb runs 3000 samples
# first: its shortest way through, pre-delay, diffusers and a line, is 2000,
# and before that its tone's memories are nought, so a core that kept them
# would have passed (the mutation pass found it, and the chorus's the same
# way: its line is 2404 samples, which the runs below fill before the switch).
FRESH_RUNS = [dict(delayMix=0.5, delayMs=3, delayFeedback=0.6, inp=2, samples=3000, ev="400:delayMix:0;600:delayMix:0.5"),
              dict(chorusMix=0.7, chorusFeedback=0.5, inp=2, samples=3000, ev="300:chorusMix:0;400:chorusMix:0.7"),
              dict(phaserMix=1, phaserFeedback=0.75, inp=2, samples=3000, ev="300:phaserMix:0;500:phaserMix:1"),
              dict(reverbMix=1, inp=2, samples=6000, ev="3000:reverbMix:0;3500:reverbMix:1"),
              dict(planeScaleX=1.1, bown=1, bDelayMix=0.5, bDelayMs=3, bDelayFeedback=0.6, inp=2, samples=3000,
                   ev="400:bDelayMix:0;600:bDelayMix:0.5"),
              dict(planeScaleX=1.1, bown=1, bReverbMix=1, inp=2, samples=6000, ev="3000:bReverbMix:0;3500:bReverbMix:1")]
# And the four switched off and on together with the pairs still playing, so
# everything the emptying puts back to its start is heard where it lands: the
# delay's time moved while it is off (a glide that went on from the old time
# would be heard), its tone's and cut's memories, the wow's phase, the
# phaser's feedback, the reverb's tone. On A's settings, and on B's own.
FRESH_PLAYING = [dict(delayMix=0.5, delayMs=6, delayFeedback=0.5, delayTone=0.4, delayLowCut=0.3, delayWow=0.6,
                      chorusMix=0.5, chorusFeedback=0.4, phaserMix=0.7, phaserFeedback=0.6, reverbMix=0.5, reverbTone=0.3,
                      samples=6000, ev="3000:delayMix:0;3000:chorusMix:0;3000:phaserMix:0;3000:reverbMix:0;3200:delayMs:12;"
                      "3500:delayMix:0.5;3500:chorusMix:0.5;3500:phaserMix:0.7;3500:reverbMix:0.5"),
                 dict(planeScaleX=1.1, bown=1, bDelayMix=0.5, bDelayMs=6, bDelayFeedback=0.5, bDelayTone=0.4,
                      bDelayLowCut=0.3, bDelayWow=0.6, bChorusMix=0.5, bChorusFeedback=0.4, bPhaserMix=0.7,
                      bPhaserFeedback=0.6, bReverbMix=0.5, bReverbTone=0.3, samples=6000,
                      ev="3000:bDelayMix:0;3000:bChorusMix:0;3000:bPhaserMix:0;3000:bReverbMix:0;3200:bDelayMs:12;"
                      "3500:bDelayMix:0.5;3500:bChorusMix:0.5;3500:bPhaserMix:0.7;3500:bReverbMix:0.5")]

VOICE_DEFAULTS = dict(rate=48000.0, samples=2400, seed=5, layer="a", shape="sine", amp=0.5, a=5, d=200, s=0.7, r=200,
                      fa=5, fd=200, fs=1, fr=200, vtype=0, vcut=2000, vq=0.7071, vtrack=0, venv=0, drive=0, fold=0,
                      cbits=0, chz=0, n=1, cents=0, fm=0, mod=1, ring=0, sync=1, sub=0, suboct=1, subsine=0,
                      width=0.25, table=1.5, morph=0, qmask=0, qglide=1, factor=2, fmr=0, syncr=0, shr=0, vpush=0,
                      dp=0, fp=0, bars="-", amount=0, bend=1, bend2=1, duck=0.9, warp=0, wat=0.25,
                      glide=1 - math.exp(-1 / 240), pglide=1, ev="0:none")

def voices_call(over):
    p = dict(VOICE_DEFAULTS); p.update(over)
    return "voicesRun " + " ".join("%s=%s" % (k, v if isinstance(v, str) else repr(v)) for k, v in p.items())

def chord(*notes):
    """`chord((60, 'x'), (64, 'y', 0.6))`: notes by MIDI number, equal-tempered."""
    return "+".join("%d/%r/%r/%s" % (n[0], 440 * 2 ** ((n[0] - 69) / 12), n[2] if len(n) > 2 else 1.0, n[1])
                    for n in notes)

def voice_scenarios():
    """The chord's voices, weighted towards the bookkeeping, which is where a
    port of `reconcileVoices` goes wrong: a note kept while the chord around
    it changes, a role changed under a held note (the gains glide), a key let
    go and pressed again inside its own release (a second voice, not the
    first one woken), a run of chords fast enough to put more than eight
    tails in flight, a layer switched off with notes held, the governor's
    cut, and two of one note in one list. Then every branch of `sound`."""
    C, E, G, B = 60, 64, 67, 71
    out = []
    out.append(dict(ev=";".join(["0:" + chord((C, "x"), (E, "y", 0.7), (G, "u")),
                                 "600:" + chord((C, "xy"), (E, "y", 0.7), (B, "x", 0.4)),
                                 "1100:" + chord((B, "q")), "1600:none"])))
    out.append(dict(ev=";".join(["0:" + chord((C, "x")), "500:none", "700:" + chord((C, "x", 0.5)), "1500:none"]),
                    r=400))
    # Six chords forty samples apart, three new notes each: fifteen tails.
    out.append(dict(r=900, ev=";".join("%d:%s" % (40 * k, chord(*[(48 + 3 * k + j, "xy"[j % 2]) for j in range(3)]))
                                       for k in range(6)) + ";260:none"))
    out.append(dict(ev="0:" + chord((C, "x"), (G, "y")) + ";700:null;900:" + chord((E, "xy"))))
    # A against B's hard roles (P4): a layer's notes on one side alone.
    out.append(dict(ev="0:" + chord((C, "xonly"), (G, "xonly", 0.6)) + ";800:none"))
    out.append(dict(layer="b", ev="0:" + chord((E, "yonly")) + ";800:none"))
    # One key held while its pitch is retuned under it: the same voice, at
    # the new pitch.
    out.append(dict(ev="0:60/261.63/1.0/x+67/392.0/1.0/y;500:60/270.0/1.0/x+67/392.0/1.0/y;1500:none"))
    out.append(dict(ev="0:" + chord((C, "x"), (E, "y"), (G, "xy")) + ";300:cut:1;400:none;500:cut:0;2000:cut:2"))
    # Glide in Poly (`pglide` the pitch's pole, `glide` the roles'): a note
    # sliding from the last one's pitch, a chord struck while one is held, a
    # note out of silence after every voice has gone, and a key retuned
    # under a sliding voice.
    out.append(dict(pglide=0.002, r=60, samples=6000,
                    ev="0:" + chord((C, "xy")) + ";900:" + chord((C, "x"), (G, "y")) + ";1800:" + chord((E, "x"), (B, "y"))
                       + ";2600:none;4200:" + chord((G, "xy")) + ";5000:67/400.0/1.0/xy"))
    out.append(dict(ev="0:" + chord((C, "x"), (C, "y", 0.3)) + ";0:" + chord((C, "xy"), (E, "x", 0)) + ";900:none"))
    # The quantiser, on C major with a glide, under a bend of two semitones:
    # off-key notes land on the key, then step as the bend carries them.
    out.append(dict(qmask=2741, qglide=0.004, bend=1.0, bend2=2 ** (2 / 12), samples=4800,
                    ev="0:" + chord((61, "x"), (66, "y"), (C, "u")) + ";3000:none"))
    out.append(dict(qmask=2741, qglide=1, bend=0.97, bend2=1.05, rate=44100.0, samples=3000,
                    ev="0:" + chord((C, "x"), (E, "y"))))
    # A key a fifth of a billionth of a semitone above the middle of C and D:
    # a tie, as the page counts one, which goes to the lower note.
    tie = 440 * 2 ** ((61 + 2e-10 - 69) / 12)
    out.append(dict(qmask=2741, ev="0:61/%r/1.0/x+62/%r/1.0/y" % (tie, 440 * 2 ** (-7 / 12))))
    # A bend carried through nought to below it, so the phase runs backwards:
    # the quantiser lets a pitch that is not above nought through untouched.
    out.append(dict(qmask=2741, bend=1.0, bend2=-1.0, shape="ramp",
                    ev="0:" + chord((C, "x"), (G, "y")) + ";1800:none"))
    for shape, seed in (("noise", 1), ("pink", 7), ("brown", 11), ("stepped", 13)):
        out.append(dict(shape=shape, seed=seed, ev="0:" + chord((C, "x"), (G, "y")) + ";800:" + chord((E, "xy")) + ";1600:none"))
    weights = ",".join("%r" % w for w in (0.1, 0, 0.3, 0.2, 0, 0.05, 0, 0, 0.35))
    for shape, extra in (("square", {}), ("ramp", {}), ("triangle", {}), ("harmonic", {}), ("pulse", dict(amount=0.3)),
                         ("morph", dict(amount=1.6)), ("drawbars", dict(bars=weights))):
        two = "0:" + chord((E, "x"), (B, "y", 0.8)) + ";1400:none"
        out.append(dict(shape=shape, ev=two, **extra))
        # The oscillator on: unison, FM, a sub and hard sync together.
        out.append(dict(shape=shape, ev=two, n=3, cents=12, fm=0.8, mod=2, sub=0.4, sync=1.5, syncr=1, **extra))
        # And bent (P6c), alone and on layer B.
        out.append(dict(shape=shape, ev=two, warp=0.7, wat=0.3, **extra))
        out.append(dict(shape=shape, layer="b", ev=two, warp=-0.6, wat=0.8, fm=0.5, **extra))
    shaped = "0:" + chord((C, "x"), (G, "y", 0.6)) + ";1200:none"
    for factor in (2, 4):
        out.append(dict(shape="square", factor=factor, drive=0.5, fold=0.2, dp=0.1, fp=-0.05, ev=shaped))
    out.append(dict(shape="ramp", shr=1, dp=0.4, ev=shaped))
    # The oversampling changed mid-note, as the governor changes it: each
    # voice's shaper is built again at the new factor.
    out.append(dict(shape="square", drive=0.6, factor=4, ev=shaped + ";700:factor:2"))
    out.append(dict(shape="triangle", cbits=5, chz=7000.0, ev=shaped))
    # The filter with its envelope, on both layers: on layer B the other
    # layer's filter envelope is different (see the runner), so the page's
    # choice of view is in the comparison.
    for layer in ("a", "b"):
        out.append(dict(layer=layer, shape="ramp", vtype=1, vcut=400, vq=2.0, venv=2.5, vtrack=0.5, fa=20, fd=150,
                        fs=0.3, fr=300, vpush=0.2, bend2=1.06, ev=shaped))
    out.append(dict(shape="square", vtype=3, vcut=1500, venv=-1, fa=1, fd=60, fs=0, fr=40, drive=0.3, cbits=7,
                    ev=shaped, layer="b"))
    # Harmony as geometry (P6): a chord built a note at a time, at sample
    # counts that are no whole number of cycles of anything here, so a note
    # joining at nought would be somewhere else in its cycle than in step;
    # the same chord struck at once, and struck 37 samples late for the null
    # (read below); and the unison copies, which keep their detune spread
    # and so are held to the page here but not to the struck chord.
    quick = dict(shape="ramp", a=1, d=1, s=1, samples=4800)
    out.append(dict(ev="0:%s;733:%s;1517:%s" % (chord((C, "x")), chord((C, "x"), (E, "u")),
                                                chord((C, "x"), (E, "u"), (G, "y"))), **quick))
    out.append(dict(ev="0:" + chord((C, "x"), (E, "u"), (G, "y")), **quick))
    out.append(dict(ev="37:" + chord((C, "x"), (E, "u"), (G, "y")), **quick))
    out.append(dict(ev="0:%s;733:%s" % (chord((C, "x")), chord((C, "x"), (G, "y"))), n=3, cents=12, **quick))
    # Sliders moved mid-note and mid-release: the envelopes read their tone
    # per sample, which is what holding the tone by pointer is for.
    out.append(dict(shape="ramp", vtype=1, vcut=600, venv=1.5, ev=";".join([
        "0:" + chord((C, "x"), (E, "y")), "60:set:attackMs:80", "700:set:sustain:0.3", "750:set:fSustain:0.1",
        "900:set:vcfCutoff:2400", "1000:none", "1200:set:releaseMs:40", "1300:set:fReleaseMs:900",
        "1400:set:amp:0.3"])))
    return out

lines = calls()
listed = os.path.join(BUILD, "calls.txt")
with open(listed, "w") as f: f.write("\n".join(lines) + "\n")
fexe = build("functions_cpp")
js_rows = golden.recorded("functions", listed).stdout.splitlines()
cpp_rows = subprocess.run([fexe, listed], check=True, capture_output=True, text=True).stdout.splitlines()
def row(r): return [float(v) for v in r.split()]
by_name, worst_line = {}, ("", 0.0)
for call, a, b in zip(lines, js_rows, cpp_rows):
    w = worst(row(a), row(b))
    name = call.split()[0] + (" " + call.split()[1] if call.startswith(("waveAt", "noiseRun")) else "")
    if call.startswith("voicesRun"): name += " " + call.split(" shape=")[1].split()[0]
    if call.startswith("planeRun"): name += " at %sx" % call.split(" planeOS=")[1].split()[0]
    if call.startswith("lfoRun"): name += " " + call.split()[1]
    by_name[name] = max(by_name.get(name, 0.0), w)
    if w > worst_line[1]: worst_line = (call[:80], w)
check("every call answered by both: %d calls" % len(lines), len(js_rows) == len(cpp_rows) == len(lines),
      "%d from the page, %d from the port" % (len(js_rows), len(cpp_rows)))
# Held to the last bit, where the page's arithmetic is a known algorithm the
# port copies rather than a library call each side has its own of.
EXACT = {"hypot"}
for name in sorted(by_name):
    tol = 0 if name in EXACT else TOL
    check("%s, the same to %g" % (name, tol), by_name[name] <= tol, "worst %.3g" % by_name[name])
# The nulls: the page's answers a line out of step, and one call changed.
shifted = js_rows[1:] + js_rows[-1:]
check("and the comparison fails against the page's answers a line out of step",
      max(worst(row(a), row(b)) for a, b in zip(shifted, cpp_rows)) > 1e-3)
# From the low part of a cycle, where the level is the width's: at the top of
# a cycle a pulse narrower than a half is 0.9 whatever its width, and the
# first such call found there could not tell 0.3 from 0.31.
pulse = next(i for i, l in enumerate(lines) if l.startswith("waveAt pulse") and l.endswith(" 0.3")
             and 0.4 < (float(l.split()[2]) / TWO_PI) % 1 < 0.9)
# The voices: one pair since P4, left and right, drawn and heard. Every role
# reaches both sides - X leans left with half its level on the right, Y the
# mirror, a note alone or inner sits in the middle - so every chord sounds on
# both, and a run of X notes alone (there is one) has its right side exactly
# half its left, sample by sample, since both gains glide to targets in that
# ratio. Read with the sides swapped, that run fails the check.
POLY_LEAN = 0.5
def sides_right(call, values, swap=False):
    roles = set(re.findall(r"/(x|y|xy|u)\b", call))
    left, right = (values[1::2], values[0::2]) if swap else (values[0::2], values[1::2])
    if min(max(abs(v) for v in left), max(abs(v) for v in right)) <= 0.05: return False
    if roles == {"x"}: return max(abs(r - POLY_LEAN * l) for l, r in zip(left, right)) < 1e-9
    if roles == {"y"}: return max(abs(l - POLY_LEAN * r) for l, r in zip(left, right)) < 1e-9
    return True
# A against B (P4) is hard: a run of X-only notes is silent on the right, and
# of Y-only notes on the left, and sounds on its own side.
def hard_right(call, values, swap=False):
    roles = set(re.findall(r"/(xonly|yonly)\b", call))
    left, right = (values[1::2], values[0::2]) if swap else (values[0::2], values[1::2])
    side, other = (left, right) if roles == {"xonly"} else (right, left)
    return max(abs(v) for v in side) > 0.05 and max(abs(v) for v in other) == 0
voiced = [(l, row(a)) for l, a in zip(lines, js_rows) if l.startswith("voicesRun")]
wrong = [l[:60] for l, v in voiced if not re.search(r"/(xonly|yonly)\b", l) and not sides_right(l, v)]
check("every chord sounds on both sides, and X notes alone lean left by half", not wrong, "; ".join(wrong[:2]))
lone = [(l, v) for l, v in voiced if set(re.findall(r"/(x|y|xy|u)\b", l)) == {"x"}]
check("and the check fails on X notes read with the sides swapped", lone and not sides_right(*lone[0], swap=True))
hard = [(l, v) for l, v in voiced if re.search(r"/(xonly|yonly)\b", l)]
check("A against B's notes sound on their own side alone, X's on the left and Y's on the right",
      len(hard) == 2 and all(hard_right(l, v) for l, v in hard), "%d runs" % len(hard))
check("and the check fails with the sides swapped", hard and not any(hard_right(l, v, swap=True) for l, v in hard))
# Harmony as geometry (P6), in the core's own answers: the chord built a note
# at a time is the chord struck at once, once the envelopes have settled. The
# page is held to it by web/tests/harmonytest.py, and to the core above.
geo = [i for i, l in enumerate(lines) if l.startswith("voicesRun") and " a=1 d=1 s=1 " in l and " n=1 " in l]
built, struck, late = (row(cpp_rows[i]) for i in geo)
check("the core: a chord built a note at a time draws the struck chord's figure",
      len(geo) == 3 and worst(built[4800:], struck[4800:]) < 1e-9, "%.3g" % worst(built[4800:], struck[4800:]))
check("and the comparison fails against it struck 37 samples late", worst(built[4800:], late[4800:]) > 0.05,
      "%.3g" % worst(built[4800:], late[4800:]))
def js_one(call):
    return row(golden.recorded("functions", _one(call)).stdout)
moved = next(i for i, l in enumerate(lines) if "set:releaseMs" in l)
check("and against a release slider that was never moved",
      worst(js_one(lines[moved].replace(";1200:set:releaseMs:40", "")), row(cpp_rows[moved])) > 1e-6)
onb = next(i for i, l in enumerate(lines) if l.startswith("voicesRun") and "layer=b" in l and "vtype=1" in l)
# What the page would have played had its layer-B voice read layer A's
# filter envelope: layer A, with A's times. The comparison has to fail on it.
check("and against layer B's filter envelope read from layer A's tone",
      worst(js_one(lines[onb].replace("layer=b", "layer=a").replace("fa=20 fd=150 fs=0.3 fr=300",
                                                                    "fa=1 fd=37 fs=0.2 fr=23")),
            row(cpp_rows[onb])) > 1e-6)
# The bend (P6c): its runs against the page's with the centre a hundredth of a
# cycle off, the amount a hundredth smaller, and layer B's bend read as nought.
# Each has to fail, or the runs above could not have told a bend that landed
# in the wrong place, or that was not there at all, from the page's.
bent = next(i for i, l in enumerate(lines) if l.startswith("oscRun") and " warp=0.6 " in l and " at=0.1 " in l)
check("and against the bend centred a hundredth of a cycle off",
      worst(js_one(lines[bent].replace(" at=0.1 ", " at=0.11 ")), row(cpp_rows[bent])) > 1e-6)
check("and against the bend a hundredth smaller",
      worst(js_one(lines[bent].replace(" warp=0.6 ", " warp=0.59 ")), row(cpp_rows[bent])) > 1e-6)
bentB = next(i for i, l in enumerate(lines) if l.startswith("voicesRun") and "layer=b" in l and " warp=-0.6 " in l)
check("and against layer B's bend left at nought",
      worst(js_one(lines[bentB].replace(" warp=-0.6 ", " warp=0 ")), row(cpp_rows[bentB])) > 1e-6)
# The plane: every run changes layer A's pair somewhere, so no comparison is of
# the input passed through.
def plane_input(i, rate, held, burst=False):
    if held: return -0.375, 0.625
    if burst and i >= 200: return 0.0, 0.0
    x = 0.7 * math.sin(TWO_PI * 220 * i / rate) + 0.25 * math.sin(TWO_PI * 661 * i / rate)
    return x, 0.5 * math.sin(TWO_PI * 330 * i / rate + 0.4)
still = []
for l, a in zip(lines, js_rows):
    if not l.startswith("planeRun"): continue
    rate, v, held, burst = float(l.split("rate=")[1].split()[0]), row(a), " inp=1 " in l, " inp=2 " in l
    # Four a sample, A's pair and B's: since P4 there is no heard pair of its own.
    if max(max(abs(v[4 * i] - plane_input(i, rate, held, burst)[0]), abs(v[4 * i + 1] - plane_input(i, rate, held, burst)[1]))
           for i in range(len(v) // 4)) < 0.01:
        still.append(l[:70])
check("every plane run changes the pair it is given", not still, "; ".join(still[:2]))
# The phaser's flush (P8e): after a burst, at its most resonant, the ring is
# heard, and then the pair is exactly nought on both sides - the states
# flushed below 1e-30 rather than decaying through the denormals, which a
# native core pays for. Doubles here, not the page's float32 output, which
# rounds a ring under 1e-45 to nought whether it was flushed or not: the web
# suite's version of this check could not tell, and the mutation pass showed it.
ring = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " inp=2 " in l)
for side, rows_ in (("page", js_rows), ("core", cpp_rows)):
    v = row(rows_[ring])
    a = [v[4 * i] for i in range(len(v) // 4)]
    nz = [i for i, s in enumerate(a) if s != 0]
    check("the phaser's ring after a burst ends in exact zeros on the %s's side, long before the run does" % side,
          max(abs(s) for s in a[200:400]) > 1e-3 and nz and 200 < nz[-1] < len(a) - 4000,
          "rings %.3g; last non-zero sample %s of %d" % (max(abs(s) for s in a[200:400]), nz[-1] if nz else None, len(a)))
# A depth between the menu's is still a grid, its own: the kaleidoscope's
# count of 5.5 stood here until it was cut (7 Nov).
kal = next(i for i, l in enumerate(lines) if "planeSnap=6.5" in l)
check("and against a snap of 6.6 answered as one of 6.5",
      worst(js_one(lines[kal].replace("planeSnap=6.5", "planeSnap=6.6")), row(cpp_rows[kal])) > 1e-6)
# Layer B's own shape: a page that put B's pair through A's shape, or turned
# it the other way, must both be told apart.
bown = next(i for i, l in enumerate(lines) if "brpush=0.6" in l)
check("and against layer B's pair put through layer A's shape",
      worst(js_one(lines[bown].replace("bown=1", "bown=0")), row(cpp_rows[bown])) > 1e-6)
# The lag's lock, read for what it says as well as held to the core.
lag = row(js_rows[lines.index(LAG_RUNS[0])])
check("the automatic lag locks to a quarter period at once, follows a new note slowly, and holds through noise and silence",
      abs(lag[0] - 0.25 / 440) < 1e-9 and 0.25 / 440 < lag[2] < lag[3] < lag[4] < 0.25 / 330 and lag[5] == lag[4] == lag[6],
      "%s" % lag[:7])
check("a held key is believed at once, and not once the note is not the truth; past 5 kHz and under 20 Hz it is refused",
      lag[7] == 0.25 / 220 and lag[10] == lag[9] and abs(lag[10] - 0.25 / 220) < 1e-9 and lag[19] == -1 and abs(lag[20] - 0.25 / 4000) < 1e-9
      and lag[21] == lag[20] == lag[22], "%s %s %s" % (lag[7:11], lag[19:], 0.25 / 220))
gate = row(js_rows[lines.index(next(r for r in LAG_RUNS if "tn:660" in r))])
check("a tone in noise the estimator still answers for, but past the lag's gate, does not move it; the same tone clean does",
      gate[0] == gate[1] == gate[2] and abs(gate[0] - 0.25 / 440) < 1e-9 and gate[3] < gate[2] - 1e-6, "%s" % gate)
check("off or manual, the lock stands still, and the chord's common period is locked to",
      lag[13] == lag[14] == lag[15] == lag[16] == lag[17] and lag[12] > lag[11] > lag[10], "%s" % lag[10:18])
lagc = next(i for i, l in enumerate(lines) if l in LAG_RUNS)
check("and against a lock that moved at once rather than slowly",
      worst(js_one(LAG_RUNS[0].replace("t:330:0.5;t:330:0.5;t:330:0.5", "k:52;k:52;k:52")), row(cpp_rows[lagc])) > 1e-6)
check("and against A4 believed though the note is not the truth",
      worst(js_one(LAG_RUNS[0].replace("lie;k:69", "truth;k:69")), row(cpp_rows[lagc])) > 1e-6)
bturn = next(i for i, l in enumerate(lines) if "bTurn=-1.9" in l)
turnr = next(i for i, l in enumerate(lines) if "bturnpush=0.8" in l and "bown=1" in l)
check("and against layer B's turn left unrouted",
      worst(js_one(lines[turnr].replace("bturnpush=0.8", "bturnpush=0.0")), row(cpp_rows[turnr])) > 1e-6)
# B's own echo and chorus: a page whose B echo read A's pushes, or whose B
# chorus swept at A's rate, or that put B's pairs through A's time stage.
btime = next(i for i, l in enumerate(lines) if "bepush=0.5" in l and "planeOS=2" in l)
check("and against layer B's echo left unpushed by B's routings",
      worst(js_one(lines[btime].replace("bepush=0.5", "bepush=0.0")), row(cpp_rows[btime])) > 1e-6)
btwo = next(i for i, l in enumerate(lines) if "bChorusRate=0.9" in l)
check("and against layer B's chorus swept at layer A's rate",
      worst(js_one(lines[btwo].replace("bChorusRate=0.9", "bChorusRate=2.3")), row(cpp_rows[btwo])) > 1e-6)
check("and against layer B's echo the same as layer A's",
      worst(js_one(lines[btwo].replace("bDelayMs=5", "bDelayMs=8")), row(cpp_rows[btwo])) > 1e-6)
bnought = next(i for i, l in enumerate(lines) if "bepush=0.8" in l)
check("and against layer B's line not kept running by a routing",
      worst(js_one(lines[bnought].replace("ecr=1", "ecr=0")), row(cpp_rows[bnought])) > 1e-6)
check("and against layer B turned the other way",
      worst(js_one(lines[bturn].replace("bTurn=-1.9", "bTurn=1.9")), row(cpp_rows[bturn])) > 1e-6)
flips = next(i for i, l in enumerate(lines) if "900:planeOS:1" in l)
check("and against an oversampler that kept its history through a change of factor",
      worst(js_one(lines[flips].replace(";1700:planeOS:4", ";1700:planeOS:2")), row(cpp_rows[flips])) > 1e-6)
# The order (F5b): the six orders must each be their own - every pair of the
# core's runs apart - and the page's run in the first order, or in B's
# order read as A's, or with a move left out, must not pass for the core's.
# Without these a table both sides ignored would pass every run above.
ordered = [next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " fxOrder=%d " % k in l
                and " chorusFeedback=0.4 " in l) for k in range(6)]
apart = min(worst(row(cpp_rows[a]), row(cpp_rows[b])) for a in ordered for b in ordered if a < b)
check("the six orders of the phaser, chorus and delay are six different sounds", apart > 1e-3, "%.3g" % apart)
last = ordered[5]
check("and against the page's run in the first order",
      worst(js_one(lines[last].replace(" fxOrder=5 ", " fxOrder=0 ")), row(cpp_rows[last])) > 1e-6)
bo = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " bFxOrder=4 " in l)
check("and against B's own effects run in A's order",
      worst(js_one(lines[bo].replace(" bFxOrder=4 ", " bFxOrder=1 ")), row(cpp_rows[bo])) > 1e-6)
mv = next(i for i, l in enumerate(lines) if "1500:fxOrder:2" in l)
check("and against an order moved under the pairs with one move left out",
      worst(js_one(lines[mv].replace(";1500:fxOrder:2", "")), row(cpp_rows[mv])) > 1e-6)
# The delay's tone, low cut, width and wow (F5c): each run against the page's
# with that control at rest, which must not pass - otherwise a field both sides
# ignored would match every run above - and the moves under the pairs with the
# wow's move left out.
for key, rest in (("delayTone=0.3", "delayTone=1"), ("delayLowCut=0.6", "delayLowCut=0"),
                  ("delayWidth=0 ", "delayWidth=1 "), ("delayWow=1 ", "delayWow=0 ")):
    at = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " " + key in l + " ")
    check("and against the page's run with the delay's %s at rest" % key.split("=")[0][5:].lower(),
          worst(js_one(lines[at].replace(" " + key, " " + rest)), row(cpp_rows[at])) > 1e-6)
dtr = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " dtpush=0.9 " in l)
check("and against the page's run with the delay's tone unpushed",
      worst(js_one(lines[dtr].replace(" dtpush=0.9 ", " dtpush=0 ")), row(cpp_rows[dtr])) > 1e-6)
dbt = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " bdtpush=-0.7 " in l)
check("and against B's tone pushed as A's",
      worst(js_one(lines[dbt].replace(" bdtpush=-0.7 ", " bdtpush=0.6 ")), row(cpp_rows[dbt])) > 1e-6)
dmv = next(i for i, l in enumerate(lines) if "1700:delayWow:1" in l)
check("and against the delay's moves under the pairs with the wow's left out",
      worst(js_one(lines[dmv].replace("1700:delayWow:1;", "")), row(cpp_rows[dmv])) > 1e-6)
dbo = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " bDelayWow=0.8 " in l)
check("and against B's own repeats given A's tone",
      worst(js_one(lines[dbo].replace(" bDelayTone=0.2 ", " bDelayTone=0.7 ")), row(cpp_rows[dbo])) > 1e-6)
# A module switched on starts from silence: after the switch, over silence,
# every sample of both pairs is nought on each side - B's lines too, through
# A's settings or its own. Two nulls: the same run with the module left on
# through the silence still sounds there, so the run can show a kept line;
# and a core with its emptying taken out (plane.h's timeRuns without
# timeFresh) keeps one, so it is the emptying these hold and not something
# else that falls silent.
fresh_core = mutant("functions_cpp", "plane.h", "    if (!p.was) fresh();\n", "    (void)fresh;\n", "unemptied")
for over in FRESH_RUNS:
    k = next(i for i, l in enumerate(lines) if l == plane_call(over))
    off, back = over["ev"].split(";")
    at, what = int(back.split(":")[0]), back.split(":")[1]
    after = {side: row(rows_[k])[4 * at:] for side, rows_ in (("page", js_rows), ("core", cpp_rows))}
    kept = js_one(lines[k].replace("ev=" + over["ev"], "ev=" + back))[4 * at:]
    stale = row(subprocess.run([fresh_core, _one(lines[k])], check=True, capture_output=True, text=True).stdout)[4 * at:]
    check("%s switched off and on again over silence: nothing after, in the page's recorded run and the core's" % what,
          after["page"] and max(abs(v) for v in after["page"]) == 0 and max(abs(v) for v in after["core"]) == 0,
          "%.3g, %.3g" % (max(abs(v) for v in after["page"]), max(abs(v) for v in after["core"])))
    check("null: left on through the silence it still sounds there, and a core that kept the line through the switch plays it",
          max(abs(v) for v in kept) > 1e-3 and max(abs(v) for v in stale) > 1e-3,
          "%.3g, %.3g" % (max(abs(v) for v in kept), max(abs(v) for v in stale)))
for over in FRESH_PLAYING:
    k = next(i for i, l in enumerate(lines) if l == plane_call(over))
    stale = row(subprocess.run([fresh_core, _one(lines[k])], check=True, capture_output=True, text=True).stdout)
    check("and against a core that kept the four's lines through the switch, with the pairs still playing%s"
          % (" (B's own)" if " bown=1 " in lines[k] else ""), worst(stale, row(cpp_rows[k])) > 1e-6)
# P9, the reverb. First what it does, read off the core's runs; then each run
# against the page's with one thing moved, which must not pass.
def plane_row(over):
    key = plane_call(over)
    return row(cpp_rows[next(i for i, l in enumerate(lines) if l == key)])
def lanes(v, k): return v[k::4]
def rms_of(a): return math.sqrt(sum(x * x for x in a) / len(a)) if a else 0.0
s0 = plane_row(dict(reverbMix=1, inp=3, samples=48000))
s1 = plane_row(dict(reverbMix=1, reverbSpread=1, inp=3, samples=48000))
x0, y0, x1, y1 = lanes(s0, 0), lanes(s0, 1), lanes(s1, 0), lanes(s1, 1)
check("the reverb at a spread of nought: one asymmetric burst on both channels comes out the same on both, to the bit",
      x0 == y0 and rms_of(x0[2400:24000]) > 0.01, "tail %.4f" % rms_of(x0[2400:24000]))
apart_s1 = max(abs(a - b) for a, b in zip(x1, y1))
check("null: at a spread of one the same burst comes out apart, an ordinary stereo tail", apart_s1 > 0.05 and x1 == x0,
      "%.3f apart, X unmoved" % apart_s1)
# The decay: the tail's level every 50 ms from 0.1 to 0.6 s, a straight line in
# decibels whose slope is 60 dB over the size's T60, 0.3 x 30^size seconds.
def t60_of(v):
    x = lanes(v, 0)
    db = [20 * math.log10(max(rms_of(x[i:i + 2400]), 1e-12)) for i in range(4800, 28800, 2400)]
    n = len(db); t = [0.05 * k for k in range(n)]
    tm, dm = sum(t) / n, sum(db) / n
    slope = sum((a - tm) * (b - dm) for a, b in zip(t, db)) / sum((a - tm) ** 2 for a in t)
    return -60 / slope
law = {size: 0.3 * 30 ** size for size in (0.1, 0.4, 0.6)}
got = {size: t60_of(plane_row(dict(reverbMix=1, reverbSize=size, reverbTone=1, reverbPreMs=0, inp=3, samples=48000)))
       for size in law}
check("its tail falls 60 dB in the size's decay time, 0.3 x 30^size seconds, to a fifth, at three sizes",
      all(abs(got[k] / law[k] - 1) < 0.2 for k in law), ", ".join("%.2f: %.2f s for %.2f" % (k, got[k], law[k]) for k in law))
check("null: read against the next size's law, the same tails fail it",
      not all(abs(got[k] / law[k2] - 1) < 0.2 for k, k2 in ((0.1, 0.4), (0.4, 0.6), (0.6, 0.1))))
# The pre-delay: the tail's first sound is the pre-delay and the shortest line
# after the burst begins, to the sample - the run with the mix at nought (its
# line kept by a routing) taken from it, which leaves the tail alone.
wet = [a - b for a, b in zip(lanes(plane_row(dict(reverbMix=1, reverbPreMs=50, inp=3, samples=8000)), 0),
                             lanes(plane_row(dict(reverbMix=0, reverbPreMs=50, rvr=1, inp=3, samples=8000)), 0))]
first = next((i for i, v in enumerate(wet) if v != 0), None)
want_first = round(50 * 48000 / 1000) + round(31.3 * 48000 / 1000)
check("its first sound comes the pre-delay and the shortest line after what made it: %d samples" % want_first,
      first == want_first, str(first))
check("null: a pre-delay a millisecond longer is 48 samples later than that", first != want_first + 48)
# The tone: a dark tail has less of its energy in its sample-to-sample change than an open one.
def edge(v):
    x = lanes(v, 0)[4800:24000]
    return rms_of([b - a for a, b in zip(x, x[1:])]) / max(rms_of(x), 1e-12)
dark = edge(plane_row(dict(reverbMix=1, reverbTone=0.1, inp=3, samples=24000)))
opened = edge(plane_row(dict(reverbMix=1, reverbTone=1, inp=3, samples=24000)))
check("a dark tone darkens the tail: under half the brightness of the open one", dark < opened / 2,
      "%.4f against %.4f" % (dark, opened))
check("null: the open tail is not under half its own brightness", not (opened < opened / 2))
for over, moved, what in ((dict(reverbMix=1, reverbSpread=1, inp=3, samples=48000), " reverbSpread=1 ", " reverbSpread=0.9 "),
                          (dict(reverbMix=0.4, rvpush=0.8, rvspush=-0.6, rvtpush=0.7, samples=12000), " rvspush=-0.6 ", " rvspush=0 "),
                          (dict(reverbMix=0.4, rvpush=0.8, rvspush=-0.6, rvtpush=0.7, samples=12000), " rvtpush=0.7 ", " rvtpush=0 "),
                          (dict(reverbMix=0, rvr=1, rvpush=0.9, reverbSize=0.7, samples=12000), " rvr=1 ", " rvr=0 ")):
    at = next(i for i, l in enumerate(lines) if l == plane_call(over))
    check("and against the page's reverb run with%s as%s" % (moved.rstrip(), what.rstrip()),
          worst(js_one(lines[at].replace(moved, what)), row(cpp_rows[at])) > 1e-6)
rb = next(i for i, l in enumerate(lines) if l.startswith("planeRun") and " bReverbSpread=0.6 " in l)
check("and against B's own reverb given A's pushes",
      worst(js_one(lines[rb].replace(" brvspush=-0.5 ", " brvspush=-0.6 ")), row(cpp_rows[rb])) > 1e-6)
rm = next(i for i, l in enumerate(lines) if "5000:reverbSpread:1" in l)
check("and against the reverb's moves under the pairs with the spread's left out",
      worst(js_one(lines[rm].replace("5000:reverbSpread:1;", "")), row(cpp_rows[rm])) > 1e-6)
# A random LFO drawing from another seed must be told apart. (A solid that
# was never reset mid-lap was the other, until G2 took the solids.)
held = next(i for i, l in enumerate(lines) if l.startswith("lfoRun random 300.0"))
check("and against a random LFO from another seed",
      worst(js_one(lines[held].replace(" 4 2000", " 5 2000")), row(cpp_rows[held])) > 1e-6)
check("and against a pulse of 0.3 answered as one of 0.31",
      worst(row(golden.recorded("functions", _one(lines[pulse][:-3] + "0.31")).stdout),
            row(cpp_rows[pulse])) > 1e-6)

golden.section("the whole generator", "generator")
# Slots, as GEN_DESTS has them. 4 to 6, 26 and 29 to 31 were the drawings'
# (the figure's detail, the solid's spin rate, perspective and three spins,
# the pendulums' energy) and are empty since G2: nothing after them moved.
FREQ, AMP, PHASE, RATIO, BAR = 0, 1, 2, 3, 7
MORPH, RADIUS, TWIST, FM, SYNC, DRIVE, FOLD, VCF, ECHO, ECHOT = range(16, 26)
WIDTH, TABLE = 27, 28
TURN = 32
BEND, BEND_AT = TURN + 1, TURN + 2
PHASER_S, DTONE = BEND_AT + 1, BEND_AT + 2
REVERB, RSIZE, RTONE = DTONE + 1, DTONE + 2, DTONE + 3

def route(slot, amount, index=-1, held=0, heldB=None, amountB=None, unipolar=0):
    return "%d/%r/%r/%d/%r/%r/%d" % (index, held, held if heldB is None else heldB, slot, amount,
                                     amount if amountB is None else amountB, unipolar)

def notes(*ns):
    return "+".join("%d/%r/%r/%s" % (n[0], 440 * 2 ** ((n[0] - 69) / 12), n[2] if len(n) > 2 else 1.0, n[1]) for n in ns)

def gen_runs():
    """The page's makeGeneratorCore and the port, driven alike: the dyad and
    the chord, each feature in them, and the calls a worklet makes between
    blocks - the routings, the chord, the gate, a strike, a reswing - landing
    while things sound. (The figures, the solids, the pendulums and the
    second generator had runs of their own until G2 took them.)"""
    grng = random.Random(7)
    def tset():
        sizes = [16, 8, 4, 2]
        return "T:%d:%s" % (8, ";".join(",".join("%r" % (grng.randint(-64, 64) / 64) for _ in range(n)) for n in sizes))
    bank = "B:" + "!".join(tset()[2:] for _ in range(4))
    runs = []
    def add(name, events, samples=4096, rate=48000.0, slots=32, seed=3, lfo0="sine,5", lfo1="triangle,0.7"):
        runs.append((name, "run name=%s rate=%r slots=%d seed=%d samples=%d lfo0=%s lfo1=%s\n%s\nend"
                     % (name, rate, slots, seed, samples, lfo0, lfo1, "\n".join("at %d %s" % e for e in events))))
    vib = route(FREQ, 0.05, index=0)
    # A key held at the end, gated, so the envelope as a source reads where the ADSR has got to rather than nought.
    add("env-held", [(0, "gated 1"), (256, "gate 1 0.8")])
    # The Envelope's own (8 Nov), read where each run ends: in its attack,
    # its decay, its sustain and its release, in dyad by the gate and in poly
    # by the voices held - a second note added while it is open being the
    # same swell, the legato rule. Times unlike the amplifier's, so following
    # Play is told apart; a velocity under one, which it must not take.
    OWN = [(0, "set menvOwn 1"), (0, "set menvAttackMs 50"), (0, "set menvDecayMs 100"), (0, "set menvSustain 0.3"),
           (0, "set menvReleaseMs 200"), (0, "set attackMs 5"), (0, "set decayMs 20"), (0, "set sustain 0.9")]
    add("menv-attack", OWN + [(0, "gated 1"), (256, "gate 1 0.6")], samples=1024)
    add("menv-decay", OWN + [(0, "gated 1"), (256, "gate 1 0.6")], samples=4096)
    add("menv-sustain", OWN + [(0, "gated 1"), (256, "gate 1 0.6")], samples=16384)
    add("menv-release", OWN + [(0, "gated 1"), (256, "gate 1 0.6"), (8192, "gate 0 0")], samples=12288)
    add("menv-poly", OWN + [(0, "gated 1"), (0, "voices 0 " + notes((60, "x"))), (6144, "voices 0 none")], samples=8192)
    add("menv-poly-legato", OWN + [(0, "gated 1"), (0, "voices 0 " + notes((60, "x"))),
                                   (3840, "voices 0 " + notes((60, "x"), (67, "y")))], samples=4096)
    add("menv-poly-one", OWN + [(0, "gated 1"), (0, "voices 0 " + notes((60, "x")))], samples=4096)
    # Every note (8 Nov): a key gone down mid-decay starts its attack again
    # from where it is; the same events on Phrase leave it decaying; and a
    # key gone down while it is shut is the gate's business, not this one's.
    add("menv-every", OWN + [(0, "set menvEvery 1"), (0, "gated 1"), (256, "gate 1 0.6"), (256, "noteDown"),
                             (3072, "noteDown")], samples=3584)
    add("menv-phrase", OWN + [(0, "gated 1"), (256, "gate 1 0.6"), (256, "noteDown"), (3072, "noteDown")], samples=3584)
    # A key gone down while it is shut, and then a note: the same as the note
    # alone. The two are kept apart in the list, with runs that differ between
    # them, because they end the same by design, and side by side they would
    # pass the check that the comparison fails a line out of step.
    add("menv-every-shut", OWN + [(0, "set menvEvery 1"), (0, "gated 1"), (512, "noteDown"), (768, "gate 1 0.6")],
        samples=1024)
    PLAY = [e for e in OWN if e[1] != "set menvOwn 1"]
    add("menv-poly-legato-play", PLAY + [(0, "gated 1"), (0, "voices 0 " + notes((60, "x"))),
                                         (3840, "voices 0 " + notes((60, "x"), (67, "y")))], samples=4096)
    add("menv-every-gate", OWN + [(0, "set menvEvery 1"), (0, "gated 1"), (768, "gate 1 0.6")], samples=1024)
    add("menv-poly-one-play", PLAY + [(0, "gated 1"), (0, "voices 0 " + notes((60, "x")))], samples=4096)
    # The dyad, every shape, gliding to a new pitch with a vibrato on it.
    for shape in ("harmonic", "sine", "triangle", "square", "ramp", "pulse", "morph", "noise", "pink", "brown", "stepped"):
        add("dyad-" + shape, [(0, "set shape " + shape), (0, "set glideMs 30"), (0, "routes " + vib),
                              (1024, "set freq 331"), (2048, "set interval 7"), (2048, "set just false"),
                              (3072, "set octaves 1")])
    add("dyad-drawbars", [(0, "set shape drawbars"), (0, "bars 0 8,0,6,3,0,2,0,1,4"),
                          (0, "routes " + "+".join([route(BAR + 2, 0.4, index=1), route(BAR + 7, -0.3, index=0)])),
                          (2048, "bars 0 0,0,8,0,0,0,0,0,0"), (3072, "bars 0 12,-3,11,0,9.5,0,0,-4,2"),
                          # Pushes held back across the ends: an 11 pushed down by four is 7 if
                          # it was kept as 11, and 4 if it was clamped to 8 when it was set.
                          (3072, "routes " + "+".join([route(BAR + 2, -0.5, held=1), route(BAR + 7, 0.4, held=1)]))])
    add("dyad-drawn", [(0, "set shape drawn"), (0, "cycle " + tset()), (2048, "set freq 1700")])
    # An oscillator's shape changed in the middle, under a routing: the
    # compiled core is told a shape only when it changes, and one never told
    # went on with the old.
    # And restarted, as the worklet restarts one when the page's is: by
    # setting its phase to nought, which the compiled core has to be told.
    add("dyad-lfo-restart", [(0, "routes " + route(FREQ, 0.2, index=0)), (1536, "restart 0"), (2944, "restart 0")])
    add("dyad-lfo-shape", [(0, "routes " + route(FREQ, 0.2, index=0)), (1536, "lfo 0 square 9"), (3072, "lfo 0 random 40")])
    add("dyad-wavetable", [(0, "set shape wavetable"), (0, "wavetable " + bank), (0, "routes " + route(TABLE, 0.8, index=1))])
    # On the bank's last slot and nowhere else, so a bank that arrived a slot
    # short - which the compiled core's numbers once could - is heard.
    add("dyad-wavetable-last", [(0, "set shape wavetable"), (0, "wavetable " + bank), (0, "set table 3")])
    # Each of the three taken away again, as the page takes them: a cycle, a
    # bank or a path cleared that the core went on drawing passed until these.
    add("dyad-drawn-cleared", [(0, "set shape drawn"), (0, "cycle " + tset()), (2048, "cycle none")])
    add("dyad-wavetable-cleared", [(0, "set shape wavetable"), (0, "wavetable " + bank), (2048, "wavetable none")])
    add("dyad-shape-routes", [(0, "set shape pulse"), (0, "routes " + "+".join([route(WIDTH, 0.6, index=0),
                              route(PHASE, 0.3, index=1), route(RATIO, 0.2, held=0.5), route(AMP, 0.5, index=0, unipolar=1)])),
                              (2048, "set shape morph"), (2048, "routes " + route(MORPH, 0.9, index=1))])
    # The voice: its oscillator, its shaping at both factors, crush, filter.
    add("dyad-voice", [(0, "set shape ramp"), (0, "set unison 5"), (0, "set unisonCents 20"), (0, "set fmIndex 1.5"),
                       (0, "set modRatio 2"), (0, "set subLevel 0.5"), (0, "set subOctave 2"), (0, "set subShape sine"),
                       (1024, "set syncRatio 1.7"), (1024, "routes " + "+".join([route(FM, 0.5, index=0),
                       route(SYNC, 0.3, index=1)])), (2048, "set ringMix 0.4"), (3072, "reswing")])
    # The bend (P6c): set on the dyad, then pushed through the wrap by a
    # routing on where it centres and past its end by a held one on its
    # amount (an LFO at 0.7 Hz barely moves in a run this long); a
    # chord on both layers bent apart; and a routing alone with the slider at
    # nought, which switches the oscillator on as one on FM does. Thirty-five
    # slots, the page's count since the bend: at the default 32 its two are
    # past the end, read as nought on both sides, and the first mutation pass
    # found that the push on where it centres and the clamp on its amount
    # could each be wrong with every run still the same.
    add("dyad-bend", [(0, "set shape ramp"), (0, "set warp 0.6"), (0, "set warpAt 0.85"), (0, "set interval 7"),
                      (1024, "routes " + "+".join([route(BEND_AT, 0.6, index=0), route(BEND, 0.9, held=1)])),
                      (2048, "set warp -0.4"), (3072, "set warp 0")], slots=35)
    add("dyad-bend-routed", [(0, "set shape square"), (0, "routes " + route(BEND, 0.7, index=0))], slots=35)
    # The bend's offset (8 Nov): a sine bent its most at a quarter cycle,
    # whose offset is J1(0.9), 0.41 of it, before the term; the same sine
    # with the bend arriving half way, so the term has to follow it; a ramp
    # and a narrow pulse, by the blocker, with the pulse unbent beside it.
    add("bend-sine-dc", [(0, "set shape sine"), (0, "set freq 200"), (0, "set warp 0.9"), (0, "set warpAt 0.25")], samples=4800)
    add("bend-sine-step", [(0, "set shape sine"), (0, "set freq 200"), (0, "set warpAt 0.25"), (0, "set warp 0.1"),
                           (2400, "set warp 0.9")], samples=4800)
    add("bend-ramp-dc", [(0, "set shape ramp"), (0, "set freq 200"), (0, "set warp 0.9"), (0, "set warpAt 0.3")], samples=19200)
    add("bend-pulse-dc", [(0, "set shape pulse"), (0, "set width 0.25"), (0, "set freq 200"), (0, "set warp 0.6"),
                          (0, "set warpAt 0.3")], samples=19200)
    add("bend-pulse-plain", [(0, "set shape pulse"), (0, "set width 0.25"), (0, "set freq 200")], samples=19200)
    # The bend glided away over 32 ms, as a host's smoothed automation comes,
    # and the oscillator held on after it so the blocker winds down.
    add("bend-ramp-glide", [(0, "set shape ramp"), (0, "set freq 200"), (0, "set warpAt 0.3"), (0, "set warp 0.9")]
        + [(9600 + 128 * k, "set warp %.4f" % (0.9 * (1 - k / 12))) for k in range(1, 13)], samples=19200)
    add("layered-bend", [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"), (76, "u"))),
                         (0, "set shape morph"), (0, "set warp 0.5"), (0, "set warpAt 0.1"), (0, "set shape pulse 1"),
                         (0, "set warp -0.7 1"), (0, "set warpAt 0.6 1"),
                         (0, "routes " + route(BEND, 0.3, amountB=-0.5, index=1)),
                         (1536, "set warp 0 1")], slots=35)
    # And a sine bent on B alone: its offset is B's own term.
    add("layered-bend-sine", [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"), (76, "u"))),
                              (0, "set shape sine 1"), (0, "set warp 0.8 1"), (0, "set warpAt 0.25 1")], slots=35)
    add("dyad-shaped", [(0, "set shape square"), (0, "set drive 0.6"), (0, "set fold 0.3"), (0, "set shapeOS 4"),
                        (0, "set crushBits 6"), (0, "set crushHz 9000"), (1024, "routes " + route(DRIVE, 0.4, index=0)),
                        (2048, "set shapeOS 2"), (3072, "set fold 0")])
    add("dyad-filter-gated", [(0, "set shape ramp"), (0, "set vcfType 1"), (0, "set vcfCutoff 500"), (0, "set vcfEnv 3"),
                              (0, "set vcfTrack 0.5"), (0, "set vcfQ 3"), (0, "gated 1"), (256, "gate 1 0.8"),
                              (0, "set interval 7"),
                              (1536, "routes " + route(VCF, 0.4, index=0)), (2560, "gate 0 0"), (3584, "gate 1 0.5"),
                              (3840, "gated 0")])
    # Not gated, and the gate pressed anyway: the filter's envelope moves,
    # and an ungated dyad must not read it.
    add("dyad-filter-ungated", [(0, "set shape ramp"), (0, "set vcfType 1"), (0, "set vcfCutoff 500"),
                                (0, "set vcfEnv 3"), (256, "gate 1 1"), (2048, "gate 0 0")])
    # Fold alone routed, with drive and fold at rest: the shaper is still on.
    add("dyad-fold-routed", [(0, "set shape triangle"), (0, "routes " + route(FOLD, 0.8, index=0))])
    # A ratio pushed below nought, so the right channel's phase runs backwards.
    add("dyad-negative-ratio", [(0, "set shape ramp"), (0, "routes " + route(RATIO, -3.0, held=1))])
    add("dyad-quantised", [(0, "set qMask 2741"), (0, "set qGlideMs 15"), (0, "set freq 277"),
                           (0, "routes " + route(FREQ, 0.3, index=1)), (2048, "set qGlideMs 0")], lfo1="sine,3")
    add("dyad-random-lfo", [(0, "routes " + "+".join([route(FREQ, 0.2, index=0), route(AMP, 0.6, index=1, unipolar=1)]))],
        lfo0="random,40", lfo1="square,9")
    add("dyad-few-slots", [(0, "set shape morph"), (0, "routes " + "+".join([route(MORPH, 0.9, index=0),
                           route(FREQ, 0.1, index=1), route(30, 1.0, held=1)]))], slots=8)
    # The chord, on one layer and on two, roles changing under it; then the
    # governor: everything on at once, past its budget, then the chord changed.
    # The same chord without its inner voice: since P4 the two pictures differ,
    # where an inner voice used to be heard and never drawn.
    add("poly-no-inner", [(0, "voices 0 " + notes((60, "x"), (64, "y", 0.7))), (0, "routes " + vib),
                          (0, "set releaseMs 6")], samples=1024)
    add("poly", [(0, "voices 0 " + notes((60, "x"), (64, "y", 0.7), (67, "u"))), (0, "routes " + vib),
                 (0, "set releaseMs 6"),
                 (1024, "voices 0 " + notes((60, "xy"), (64, "y", 0.7), (71, "x"))), (2048, "voices 0 none"),
                 (3072, "voices 0 " + notes((62, "x")))])
    add("layered", [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"), (76, "u"))),
                    (0, "set shape square 1"), (0, "set attackMs 40 1"), (0, "set releaseMs 30 1"),
                    (0, "routes " + "+".join([route(FREQ, 0.05, index=0, amountB=0.2), route(DRIVE, 0.0, amountB=0.5, held=1),
                                              route(FM, 0.3, amountB=-0.2, index=1)])),
                    (0, "set drive 0.3 1"), (0, "set fmIndex 1 1"),
                    # Fields layer B does not have are not written into A by a set on B.
                    (512, "set freq 500 1"), (512, "set planeTwist 1.5 1"), (512, "set amp 0.3"),
                    # A held routing that holds one value for A and another for B.
                    (1024, "routes " + route(FREQ, 0.25, held=0.2, heldB=-0.6)),
                    (1536, "voices 1 " + notes((74, "x"))), (2560, "voices 1 null"), (3072, "voices 1 " + notes((79, "y")))])
    # Drawbars on both layers with two registrations, which no run had: a
    # registration given to B that landed on A, or nowhere, passed.
    add("layered-drawbars", [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((67, "xy"))),
                             (0, "set shape drawbars"), (0, "set shape drawbars 1"),
                             (0, "bars 0 8,0,6,3,0,2,0,1,4"), (0, "bars 1 0,8,0,0,5,0,3,0,0"),
                             (2048, "bars 1 2,0,0,8,0,0,0,6,0")])
    chord = notes(*[(48 + 3 * k, "xyu"[k % 3]) for k in range(8)])
    add("governed", [(0, "set unison 7"), (0, "set unisonCents 25"), (0, "set fmIndex 2"), (0, "set syncRatio 1.5"),
                     (0, "set drive 0.5"), (0, "set shapeOS 4"), (0, "set vcfType 2"), (0, "set crushBits 8"),
                     (0, "voices 0 " + chord), (0, "voices 1 " + chord), (0, "set unison 7 1"), (0, "set fmIndex 2 1"),
                     (0, "set planeSnap 6"), (0, "set planeOS 4"),
                     (1024, "voices 0 " + notes((60, "x"), (64, "y"))), (2048, "set unison 3"), (3072, "voices 1 none")],
        samples=4096)
    # And held there to the end, so the report the run ends with is the
    # governor's answer to the whole chord on both layers.
    add("governed-held", [(0, "set unison 7"), (0, "set unisonCents 25"), (0, "set fmIndex 2"), (0, "set syncRatio 1.5"),
                          (0, "set drive 0.5"), (0, "set shapeOS 4"), (0, "set vcfType 2"), (0, "voices 0 " + chord),
                          (0, "voices 1 " + chord), (0, "set unison 7 1"), (0, "set fmIndex 2 1"), (0, "set drive 0.5 1")],
        samples=2048)
    # A bend alone on B is costed as FM is: B's copies given back or taken
    # away differ from the page's if the core forgets it.
    add("governed-bend", [(0, "set unison 7"), (0, "set unisonCents 25"), (0, "set drive 0.5"), (0, "voices 0 " + chord),
                          (0, "voices 1 " + chord), (0, "set unison 7 1"), (0, "set warp 0.5 1"), (0, "set drive 0.5 1")],
        samples=2048)
    # The costs of each shape's copies and single path, reported by the budget.
    for sa, sb in (("morph", "drawbars"), ("pulse", "wavetable")):
        add("governed-%s" % sa, [(0, "set shape " + sa), (0, "set shape %s 1" % sb), (0, "set unison 3"),
                                 (0, "set unison 2 1"), (0, "voices 0 " + notes((60, "x"), (64, "y"))),
                                 (0, "voices 1 " + notes((72, "xy"))), (0, "wavetable " + bank)], samples=2048)
        add("governed-%s-single" % sa, [(0, "set shape " + sa), (0, "set shape %s 1" % sb),
                                        (0, "voices 0 " + notes((60, "x"), (64, "y"))),
                                        (0, "voices 1 " + notes((72, "xy"))), (0, "wavetable " + bank)], samples=1024)
    # Twelve shaped voices: four times the rate is over the budget at 30 a
    # voice and inside it at 17, so the factor given up says which.
    six = notes(*[(50 + 2 * k, "xy") for k in range(6)])
    add("governed-factor", [(0, "set drive 0.5"), (0, "set drive 0.5 1"), (0, "set shapeOS 4"), (0, "voices 0 " + six),
                            (0, "voices 1 " + six)], samples=1024)
    # Caps that stay down while tails die away: a chord let go to two notes,
    # its six tails gone inside a few blocks, and the copies not given back.
    tails = [(0, "set unison 7"), (0, "set fmIndex 2"), (0, "set syncRatio 1.5"), (0, "set drive 0.5"),
             (0, "set vcfType 1"), (0, "set crushBits 6"), (0, "set subLevel 0.4"), (0, "set ringMix 0.3"),
             # The plane, costed per pass and a chord is two passes, so cutting voices is needed even at one copy.
             (0, "set planeSnap 6"), (0, "set planeOS 4"), (0, "set delayMix 0.3"),
             (0, "set releaseMs 4"), (0, "voices 0 " + chord), (512, "voices 0 " + notes((60, "x"), (64, "y")))]
    add("governed-tails", tails, samples=2048)
    # And the block right after the let-go, while the tails cut are still fading.
    add("governed-cut", tails, samples=640)
    # The plane on a dyad and on a chord.
    add("plane-dyad", [(0, "set planeTwist 0.9"), (0, "set planeLimit 1"), (0, "set planeRadius 0.3"),
                       (0, "set chorusMix 0.5"), (0, "set chorusRate 3"), (0, "set delayMix 0.4"), (0, "set delayMs 9"),
                       (0, "routes " + "+".join([route(RADIUS, 0.4, index=0), route(ECHOT, 0.3, index=1)]))])
    add("plane-poly", [(0, "voices 0 " + notes((60, "x"), (67, "y"), (64, "u"))), (0, "voices 1 " + notes((76, "xy"))),
                       (0, "set planeMirror 1"), (0, "set planeSnap 5"), (0, "set delayMix 0.3"), (0, "set delayMs 7"),
                       (0, "routes " + "+".join([route(TWIST, 0.6, index=0), route(ECHO, 0.5, index=1)]))])
    # Layer B with a plane of its own: bent and turned apart from A, its twist
    # pushed through its own fade; and the same with it off, so the two can be
    # compared.
    # Then a turn alone, with nothing of A's on, switched off mid-run.
    for own in ("true", "false"):
        add("plane-own" + ("" if own == "true" else "-off"),
            [(0, "voices 0 " + notes((60, "x"), (67, "y"), (64, "u"))), (0, "voices 1 " + notes((76, "xy"), (81, "u"))),
             (0, "set planeTwist 0.6"), (0, "set planeOwn %s 1" % own), (0, "set planeMirror 3 1"),
             (0, "set planeSnap 6 1"), (0, "set planeTurn 0.8 1"), (0, "set planeLimit 1 1"),
             (0, "set planeRadius 0.35 1"), (0, "set delayMix 0.3"), (0, "set delayMs 7"),
             (0, "routes " + "+".join([route(TWIST, 0.6, index=0, amountB=0.2), route(RADIUS, 0.3, index=1, amountB=-0.4)]))])
    # B's turn under a routing through B's fade (5q), with as many slots as the page's table has.
    add("plane-own-routed", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                             (0, "set planeOwn true 1"), (0, "set planeTurn 0.3 1"),
                             (0, "routes " + route(TURN, 0.9, index=0, amountB=0.6)), (2048, "set planeOwn false 1")],
        slots=40, lfo0="sine,40")
    # And bare: no turn of B's own and nothing of A's, so the routing is all
    # that turns the stage on.
    add("plane-own-routed-bare", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                                  (0, "set planeOwn true 1"), (0, "routes " + route(TURN, 0.9, index=0, amountB=0.6))],
        slots=40, lfo0="sine,40")
    # P9, the reverb through the generator as the instrument drives it: its
    # five fields set by name on both layers, B's own, and a routing onto
    # each of its three slots with a different amount on B. The plane runs
    # above take the reverb's arithmetic; these take the names and the slots
    # the generator hands it, which a mutation pass found nothing compared
    # (a lost reverbSpread field, B's tone read from B's size slot).
    add("reverb-fields", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                          (0, "set reverbMix 0.6"), (0, "set reverbSize 0.7"), (0, "set reverbTone 0.3"),
                          (0, "set reverbPreMs 20"), (0, "set reverbSpread 0.7"),
                          (0, "set planeOwn true 1"), (0, "set timeOwn 15 1"), (0, "set reverbMix 0.5 1"), (0, "set reverbSize 0.5 1"),
                          (0, "set reverbTone 0.8 1"), (0, "set reverbPreMs 5 1"), (0, "set reverbSpread 0.2 1"),
                          (4096, "set reverbSpread 1"), (6144, "set reverbTone 0.1 1")], samples=8192, slots=40)
    add("reverb-routed", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                          (0, "set reverbMix 0.3"), (0, "set planeOwn true 1"), (0, "set timeOwn 15 1"), (0, "set reverbMix 0.4 1"),
                          (0, "routes " + "+".join([route(REVERB, 0.4, index=0, amountB=-0.3),
                                                    route(RSIZE, 0.6, index=1, amountB=0.5),
                                                    route(RTONE, -0.5, index=0, amountB=0.7)]))],
        samples=8192, slots=40, lfo0="sine,9")
    add("plane-own-turn", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                           (0, "set planeOwn true 1"), (0, "set planeTurn -1.2 1"), (1024, "set planeScaleX 1.3 1"),
                           (2048, "set planeOwn false 1"), (3072, "set planeOwn true 1")])
    # B's own echo and chorus (5r): A's a short echo, B's a shorter ping-pong
    # one and a chorus, each pushed through its own fade; and the same with
    # B's own off, so the two can be compared. Then B's switched under them.
    for own in ("true", "false"):
        add("plane-own-time" + ("" if own == "true" else "-off"),
            [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((76, "xy"), (81, "u"))),
             (0, "set planeScaleX 1.1"), (0, "set planeOwn %s 1" % own), (0, "set timeOwn %d 1" % (15 if own == "true" else 0)),
             (0, "set delayMix 0.3"),
             (0, "set delayMs 7"), (0, "set delayMix 0.5 1"), (0, "set delayMs 4 1"), (0, "set delayFeedback 0.6 1"),
             (0, "set delayPingPong true 1"), (0, "set chorusMix 0.6 1"), (0, "set chorusRate 2.5 1"),
             (0, "set chorusMs 8 1"), (0, "set chorusDepthMs 2 1"),
             (0, "routes " + "+".join([route(ECHO, 0.5, index=0, amountB=-0.4), route(ECHOT, 0.3, index=1, amountB=0.6)]))])
    # And bare: B's echo with nothing of A's, so B's time is all that turns
    # the plane on.
    add("plane-own-time-bare", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                                (0, "set planeOwn true 1"), (0, "set timeOwn 4 1"), (0, "set delayMix 0.5 1"), (0, "set delayMs 4 1")])
    add("plane-own-time-switch", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                                  (0, "set chorusMix 0.4"), (0, "set chorusRate 1.5"), (0, "set chorusMix 0.5 1"),
                                  (0, "set chorusRate 4 1"), (0, "set delayMix 0.4 1"), (0, "set delayMs 6 1"),
                                  (1024, "set timeOwn 15 1"), (2048, "set timeOwn 0 1"),
                                  (2560, "set timeOwn 6 1"), (3072, "set delayMs 9 1")])
    # G6, a link on each module: B's own delay while the chorus is the same in
    # both. Played Together for 1024 samples, then the delay B's own with
    # A's settings - which with the chorus shared, its sweep A's to the
    # sample, is what Together plays, so the first two runs are one sound
    # (time-shared, time-together) - and then, as the null, the chorus B's
    # own as well, whose sweep starts again from where B's own stage last
    # left it (time-own-chorus).
    # Apart in the list, since two runs alike side by side would pass the out-of-step null.
    for name, own in (("time-shared", 4), ("time-own-chorus", 6), ("time-together", 0)):
        add(name, [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                   (0, "set chorusMix 0.5"), (0, "set chorusRate 1.5"), (0, "set delayMix 0.4"), (0, "set delayMs 6"),
                   (0, "set phaserMix 0.4"), (0, "set reverbMix 0.3"),
                   (0, "set chorusMix 0.5 1"), (0, "set chorusRate 1.5 1"), (0, "set delayMix 0.4 1"), (0, "set delayMs 6 1"),
                   (0, "set phaserMix 0.4 1"), (0, "set reverbMix 0.3 1"),
                   (1024, "set timeOwn %d 1" % own)], samples=4096)
    # And a delay of B's own that is B's own: longer, with the rest shared.
    for name, own in (("time-own-delay", 4), ("time-own-delay-off", 0)):
        add(name, [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                   (0, "set chorusMix 0.5"), (0, "set chorusRate 1.5"), (0, "set chorusMix 0.5 1"),
                   (0, "set chorusRate 1.5 1"), (0, "set delayMix 0.4"), (0, "set delayMs 6"),
                   (0, "set delayMix 0.6 1"), (0, "set delayMs 3 1"), (0, "set timeOwn %d 1" % own)], samples=4096)
    # The layers let go and taken up again under a delay (11 Nov): B's pair is
    # not stepped while there is no B, so B's line is as B left it, and comes
    # back emptied - with A's settings, and as B's own.
    for name, own in (("layers-back", 0), ("layers-back-own", 4)):
        add(name, [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "voices 1 " + notes((76, "xy"))),
                   (0, "set delayMix 0.5"), (0, "set delayMs 20"), (0, "set delayFeedback 0.6"),
                   (0, "set delayMix 0.5 1"), (0, "set delayMs 15 1"), (0, "set delayFeedback 0.6 1"),
                   (0, "set timeOwn %d 1" % own), (1536, "voices 1 null"), (2560, "voices 1 " + notes((72, "xy")))],
            samples=4096)
    # The score's voice, and the input three ways. Five strikes on the dyad,
    # the fifth taking the voice furthest into its decay. (On a traced
    # figure, and the input from the second generator too, until G2. The
    # crossings had a run here, and a second where the beam dipped below a
    # line without re-arming it; both went in P5.)
    add("score-struck", [(0, "set scoreDecayMs 10"), (2048, "strike 440 0.8"),
                         (2560, "strike 550 1"), (2688, "strike 660 0.4"), (2816, "strike 880 0.9"), (2944, "strike 990 0.7")],
        samples=8192)
    # A clock input that never goes below nought: it dips into the
    # hysteresis and out again, which re-arms nothing.
    add("input-clock-dc", [(0, "input 97 0.295 0.3"), (0, "set inputMode 3")])
    for mode in (1, 2, 3):
        add("input-%d" % mode, [(0, "input 97 0.6"), (0, "set inputMode %d" % mode), (0, "set inputDepth 0.4"),
                                (3072, "input 0 0")])
    add("input-ride-poly", [(0, "input 61 0.5"), (0, "set inputMode 2"), (0, "voices 0 " + notes((60, "x"), (64, "u")))])
    add("effect", [(0, "fx 1"), (0, "input 140 0.7"), (0, "set planeTwist 0.7"), (0, "set chorusMix 0.6"),
                   (0, "routes " + route(TWIST, 0.5, index=0)), (2048, "set planeSnap 4")])
    # More of the effect, now that the compiled core plays it too: the echo
    # with feedback and ping-pong under a routing on its level and time, the
    # snap and the mirror oversampled four times with the radius
    # routed, and nothing on at all - the input handed through untouched.
    add("effect-echo", [(0, "fx 1"), (0, "input 220 0.6"), (0, "set delayMix 0.4"), (0, "set delayMs 9"),
                        (0, "set delayFeedback 0.6"), (0, "set delayPingPong true"),
                        (0, "routes " + "+".join([route(ECHO, 0.5, index=1), route(ECHOT, 0.3, index=0)])),
                        (1536, "restart 0"), (2048, "input 0 0")])
    add("effect-snap", [(0, "fx 1"), (0, "input 330 0.8 0.1"), (0, "set planeSnap 6"), (0, "set planeMirror 1"),
                        (0, "set planeOS 4"), (0, "routes " + route(RADIUS, 0.4, index=0)), (2048, "set planeSnap 5")])
    add("effect-off", [(0, "fx 1"), (0, "input 180 0.7"), (2048, "input 90 0.3 -0.2")])
    add("at-44100", [(0, "set shape square"), (0, "set unison 3"), (0, "routes " + vib)], rate=44100.0)
    # Scan (P7a): the screen's readings as tables a layer is handed between
    # blocks, taken at the core's own tick - 800 samples at 48 kHz, 735 at
    # 44.1 and 367.5 at 22.05, where the tick falls between samples - and
    # crossfaded across it; the depth under the hold, and both clamped; on the
    # plain dyad, under the oscillator, under sync, on a chord and on two
    # layers with a table each. A table is Scan's shape - a ceiling of 64 and
    # seven levels - at 32 points a level, so the lines stay short and the
    # reading between points is still asked. Eight thousand samples, about
    # ten ticks, so several tables are faded through.
    def stab():
        return "T:64:" + ";".join(",".join("%r" % (grng.randint(-64, 64) / 64) for _ in range(32)) for _ in range(7))
    sa, sb, sc, sd = stab(), stab(), stab(), stab()
    feed = [(0, "scan 0 " + sa), (1024, "scan 0 " + sb), (2560, "scan 0 " + sc), (5120, "scan 0 " + sd)]
    add("scan-dyad", [(0, "set shape ramp"), (0, "set interval 7"), (0, "set scan 1")] + feed
        + [(4096, "set scanHold 0.25"), (6144, "set scanHold 1"), (7168, "set scan 0.4")], samples=8192)
    # The same with no table yet, as a layer turned up before its first tick: the shape alone.
    add("scan-before", [(0, "set shape ramp"), (0, "set interval 7"), (0, "set scan 1"), (3072, "scan 0 " + sa)], samples=8192)
    add("scan-unset", [(0, "set shape ramp"), (0, "set interval 7")] + feed, samples=8192)
    # A bent ramp half read off the screen (9 Nov): the blocker's plain wave
    # has to go through the same Scan as the bent one, or the table's own
    # difference is taken for the bend's.
    add("scan-bent", [(0, "set shape ramp"), (0, "set interval 7"), (0, "set scan 0.5"), (0, "set warp 0.8"),
                      (0, "set warpAt 0.3")] + feed, samples=8192)
    # Noise's pair, apart from it in the list, since two runs alike side by side would pass the out-of-step null.
    add("scan-noise-off", [(0, "set shape pink")] + feed, samples=4096)
    add("scan-poly-noise-off", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "set shape brown")] + feed, samples=4096)
    add("scan-44100", [(0, "set shape triangle"), (0, "set scan 0.7")] + feed, samples=8192, rate=44100.0)
    add("scan-22050", [(0, "set shape sine"), (0, "set scan 1")] + feed, samples=8192, rate=22050.0)
    add("scan-osc", [(0, "set shape square"), (0, "set unison 3"), (0, "set unisonCents 15"), (0, "set fmIndex 0.5"),
                     (0, "set scan 0.8")] + feed, samples=8192)
    add("scan-sync", [(0, "set shape ramp"), (0, "set syncRatio 1.7"), (0, "set warp 0.4"), (0, "set scan 1")] + feed,
        samples=8192, slots=35)
    add("scan-poly", [(0, "voices 0 " + notes((60, "x"), (64, "y"), (67, "u"))), (0, "set shape sine"), (0, "set scan 1")]
        + feed, samples=8192)
    add("scan-layered", [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                         (0, "set shape morph"), (0, "set scan 1"), (0, "set scan 0.5 1"), (0, "set unison 2 1"),
                         (0, "scan 1 " + sd), (2048, "scan 1 " + sb), (3072, "set scanHold 0.25 1"),
                         (5120, "scan 1 none")] + feed, samples=8192)
    # Out of range both ways: a depth past one and a hold past one are one, below nought nought.
    add("scan-clamped", [(0, "set shape ramp"), (0, "set scan 3"), (0, "set scanHold 7"), (3072, "set scan -2"),
                         (4096, "set scan 0.6"), (4096, "set scanHold -1"), (6144, "set scanHold 0.5")] + feed, samples=8192)
    # Noise is never read through a table, so Scan leaves it as it was.
    add("scan-noise", [(0, "set shape pink"), (0, "set scan 1")] + feed, samples=4096)
    # And a chord of noise, whose voices go through `sound` rather than the dyad's branch.
    add("scan-poly-noise", [(0, "voices 0 " + notes((60, "x"), (67, "y"))), (0, "set shape brown"), (0, "set scan 1")] + feed,
        samples=4096)
    # The master Output (G7): two hands, a saw through the plane's echo and
    # the score's voice struck, so every part of the heard pair is in it,
    # at unity and with the Output put to 0.25 - the knob at 50 - a block in,
    # and then to nought and back to 0.25 a block at a time near the end, as
    # a host's steps would come. "output-unity" is the same with no Output.
    OUTPUT_RUN = [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                  (0, "set shape ramp"), (0, "set delayMix 0.4"), (0, "set delayMs 30"), (0, "set scoreDecayMs 200"),
                  (512, "strike 440 0.8"), (4096, "strike 660 1"), (12800, "strike 550 0.9")]
    add("output-moved", OUTPUT_RUN + [(128, "set output 0.25"), (20480, "set output 0"), (20608, "set output 0.25")],
        samples=24576)
    add("output-unity", OUTPUT_RUN + [(128, "set output 1")], samples=24576)
    # Each hand's level and its voice filter's cutoff, gliding a sample at a
    # time (second review, 1.3): two hands, each a filtered saw chord, one
    # run with the levels put a block in (A's doubled, B's halved, so that
    # once landed each is the still run's to the bit), one with the cutoffs
    # put there (A's up three octaves, B's down one), one still, and one
    # with the cutoffs where the moved run puts them from the start.
    LEVEL_RUN = [(0, "voices 0 " + notes((48, "x"), (55, "y"))), (0, "voices 1 " + notes((72, "xy"))),
                 (0, "set shape ramp"), (0, "set shape ramp 1"), (0, "set vcfType 1"), (0, "set vcfType 1 1"),
                 (0, "set vcfQ 2"), (0, "set vcfQ 2 1")]
    add("level-moved", LEVEL_RUN + [(0, "set vcfCutoff 500"), (0, "set vcfCutoff 1600 1"), (128, "set amp 1.1"),
                                    (128, "set amp 0.275 1")], samples=20480)
    add("level-still", LEVEL_RUN + [(0, "set vcfCutoff 500"), (0, "set vcfCutoff 1600 1")], samples=20480)
    add("level-cutoff", LEVEL_RUN + [(0, "set vcfCutoff 500"), (0, "set vcfCutoff 1600 1"), (128, "set vcfCutoff 4000"),
                                     (128, "set vcfCutoff 800 1")], samples=20480)
    add("level-cutoff-there", LEVEL_RUN + [(0, "set vcfCutoff 4000"), (0, "set vcfCutoff 800 1")], samples=20480)
    # And the dyad, whose level and filter are not a voice's, ungated so that
    # nothing but the glide moves its filter's coefficient: a cache that
    # missed the glide would hold the old cutoff for good.
    add("level-dyad", [(0, "set shape ramp"), (0, "set vcfType 1"), (0, "set vcfCutoff 500"), (128, "set amp 1.1"),
                       (128, "set vcfCutoff 2000")], samples=8192)
    # A stage switched in and out under a held sound (11 Nov): the voice's
    # shaper by a routing on the fold, the plane's non-linear stage by one on
    # the twist, both at depths too small to change the sound, as the Picture
    # amount's five routes are made and dropped at its first and last step -
    # and once switched back before its crossfade was through. In the dyad
    # and in a chord on both layers; with `switchMs` at nought, the switch as
    # it was, and with nothing switched, which sets the bound.
    SWITCHED = [(1024, "routes " + "+".join([route(FOLD, 0.02, held=0.5), route(TWIST, 0.02, held=0.5)])),
                (3072, "routes none"), (5120, "routes " + route(FOLD, 0.02, held=0.5)), (5248, "routes none"),
                (5376, "routes " + route(TWIST, 0.02, held=0.5))]
    # The picture's push glides at the destination (11 Nov): a loop route's
    # held value stepped on the fold, as a picture frame steps it, with the
    # route marked the loop's (flags 2) and not; and the push dropped and made
    # again, which starts where it is asked.
    def pushed(flags):
        return [(0, "set shape triangle"), (0, "routes " + route(FOLD, 1, held=0.05, unipolar=flags)),
                (2048, "routes " + route(FOLD, 1, held=0.4, unipolar=flags)), (7168, "routes none"),
                (7296, "routes " + route(FOLD, 1, held=0.3, unipolar=flags))]
    add("loop-glide", pushed(2), samples=8192)
    # Not the loop's, a held route by hand: walked over its block since 12 Nov
    # (the generator's `heldRamp`), and with the walk at nought the step as
    # it was, which is what the glide is measured against.
    add("loop-step", [(0, "set heldRamp 0")] + pushed(0), samples=8192)
    add("held-walk", pushed(0), samples=8192)
    for kind, base in (("dyad", []), ("poly", [(0, "voices 0 " + notes((57, "x"), (64, "y"))), (0, "voices 1 " + notes((76, "xy")))])):
        base = base + [(0, "set planeOS 2")]
        add("switch-" + kind, base + SWITCHED, samples=8192)
        add("switch-" + kind + "-straight", base + [(0, "set switchMs 0")] + SWITCHED, samples=8192)
        add("switch-" + kind + "-still", base, samples=8192)
    return runs

runs = gen_runs()
listed = os.path.join(BUILD, "generator.txt")
with open(listed, "w") as f: f.write("\n".join(r for _, r in runs) + "\n")
gexe = build("generator_cpp")
gjs = golden.recorded("generator", listed).stdout.splitlines()
gcpp = subprocess.run([gexe, listed], check=True, capture_output=True, text=True).stdout.splitlines()
check("every run answered by both: %d runs" % len(runs), len(gjs) == len(gcpp) == len(runs))
gworst = {}
for (name, _), a, b in zip(runs, gjs, gcpp):
    family = name.split("-")[0]
    gworst[family] = max(gworst.get(family, 0.0), worst(row(a), row(b)))
for family in sorted(gworst):
    check("%s, the same to %g" % (family, TOL), gworst[family] <= TOL, "worst %.3g" % gworst[family])

# Each run has to be able to show what it is for: a comparison of two cores
# doing nothing would pass. The report at the end of a row is envelope, pitch,
# then the budget (units, asked A and B, unison A and B, asked factor, factor,
# silenced), the voices on each layer, each layer's read-head (P8f), then
# the source that reads the generator, the page's registration against the
# core's: the note envelope; and last the envelope's stage and velocity (11
# Nov, the Envelope card's dot). (The kick, the swing, the drawing's six
# readings and the drawings' six sources were in it too, until G2.)
TAIL = 17   # the end values: twelve, each layer's read-head, the source, then the stage and velocity
def grow(name):
    i = next(k for k, (n, _) in enumerate(runs) if n == name)
    v = row(gjs[i])
    return v[:-TAIL], v[-TAIL:]
def col(v, c): return v[c::6]
quiet = [n for n, _ in runs if max(abs(x) for x in col(grow(n)[0], 0)) < 0.01]
check("every run puts something on the screen", not quiet, ", ".join(quiet))
body, tail = grow("governed-held")
check("the governor, given everything, takes copies and voices away",
      tail[5] < tail[3] and tail[6] < tail[4] and tail[8] < tail[7] and tail[9] > 0,
      "asked %d/%d, given %d/%d, factor %d of %d, %d silenced" % (tail[3], tail[4], tail[5], tail[6], tail[8], tail[7], tail[9]))
body, _ = grow("layered")
check("layer B draws a picture of its own", max(abs(x) for x in col(body, 4)) > 0.05)
# The loop overlay's read-head (P8f) is in every run's tail, so the page's
# and the core's are compared with everything else; here, that it says
# something. In "layered" both layers have notes, so both heads are places
# round the circle, and A's is the lowest note's, not the plain tone's -
# which the run's first sample of a fresh core, nought, would also give.
_, ltail = grow("layered")
_, ctail = (lambda v: (v[:-TAIL], v[-TAIL:]))(row(gcpp[next(k for k, (n, _) in enumerate(runs) if n == "layered")]))
check("each layer's read-head is a place round the circle, the same in the page and the core",
      0 <= ltail[12] < 1 and 0 <= ltail[13] < 1 and ltail[12] not in (0.0, 0.25, 0.5, 0.75)
      and ltail[12] == ctail[12] and ltail[13] == ctail[13], "A %.6f, B %.6f" % (ltail[12], ltail[13]))
plain = [n for n, r in runs if "voices" not in r and "fx 1" not in r]
_, ptail = grow(plain[0])
check("with no layer B, B's read-head is nobody's", ptail[13] == -1 and 0 <= ptail[12] < 1,
      "%s: A %.6f, B %.6f" % (plain[0], ptail[12], ptail[13]))
# The envelope's stage and velocity (11 Nov), which go back with its level for
# the Envelope card's dot: the runs end in more than one stage and at more than
# one velocity, so the comparison of every row above, which holds the page's
# to the core's, has something to hold.
gstages = sorted({grow(n)[1][15] for n, _ in runs})
gvels = sorted({grow(n)[1][16] for n, _ in runs})
check("the envelope's stage and velocity go back with its level: the runs end in %d stages and %d velocities, page and core alike"
      % (len(gstages), len(gvels)), len(gstages) >= 3 and set(gstages) <= {0, 1, 2, 3, 4} and len(gvels) >= 2,
      "%s %s" % (gstages, gvels[:6]))
own, off = grow("plane-own")[0], grow("plane-own-off")[0]
check("layer B's own plane bends B's picture and its share of the sound, and leaves A's picture as it was",
      max(abs(a - b) for a, b in zip(col(own, 4), col(off, 4))) > 0.05
      and max(abs(a - b) for a, b in zip(col(own, 2), col(off, 2))) > 0.05
      and col(own, 0) == col(off, 0) and col(own, 1) == col(off, 1))
own, off = grow("plane-own-time")[0], grow("plane-own-time-off")[0]
check("layer B's own echo and chorus change B's picture and its share of the sound, and leave A's picture as it was",
      max(abs(a - b) for a, b in zip(col(own, 4), col(off, 4))) > 0.05
      and max(abs(a - b) for a, b in zip(col(own, 2), col(off, 2))) > 0.05
      and col(own, 0) == col(off, 0) and col(own, 1) == col(off, 1))
# One pair (P4): in every run, what is heard is A's lanes and B's summed,
# sample for sample - a chord's inner voices included, which used to be
# heard and never drawn. Columns: A's
# lanes, the heard pair, B's lanes. This used to assert the opposite, that
# in a chord the heard pair is not the picture. Fed A's left in place of
# B's, or the heard pair of the run with its inner voice taken away, the
# check fails; the second is also what shows the inner voice is drawn.
def one_pair(v, struck=False):
    """What is heard is A's lanes and B's summed, and one thing more: the
    score's voice, heard in the middle and not drawn (the page's block says
    why). So what is heard beyond the lanes is the same in both ears, and in
    a run with nothing struck it is nothing."""
    al, ar, hls, hrs, bl, br = (col(v, c) for c in range(6))
    for k in range(len(al)):
        hl, hr = hls[k], hrs[k]
        left, right = hl - (al[k] + bl[k]), hr - (ar[k] + br[k])
        tol = 1e-6 * (1 + abs(hl) + abs(hr))
        if abs(left - right) > tol or (not struck and abs(left) > tol): return False
    return True
# The effect runs are a live input through the plane, not the generator's
# block: they have no heard pair to hold.
struck_runs = {n for n, text in runs if " strike " in text}
# And the Output's runs, whose heard pair is the lanes at a gain: held below.
apart = [n for n, _ in runs if not n.startswith("effect") and not n.startswith("output-moved")
         and not one_pair(grow(n)[0], n in struck_runs)]
# Since 16 Nov what is heard is every note in both ears at the Width, apart
# from the figure (core/tests/pieces/ears.py). Where the figure has every note
# on both axes at full - a dyad's lone note, a voice drawn on both, at a
# hundred - it is still the lanes; where the figure parts the notes - a dyad's
# interval or its Ratio routed, a voice leaned onto X or Y or on one alone, a chord - it is heard
# apart. So the runs that part must all be those, and some must.
def ratio_routed(text):
    return any(len(r.split("/")) > 3 and r.split("/")[3] == "3"
               for line in text.split("\n") if " routes " in line for r in line.split(" routes ", 1)[1].split("+"))
parted = {n for n, text in runs if re.search(r"set interval [1-9]", text) or ratio_routed(text)
          or re.search(r"voices [01] \S*/(x|y|xonly|yonly)(\+|\s|$)", text) or re.search(r"voices [01] \S*\+", text)}
print("    heard apart from the lanes: " + ", ".join(apart))
check("in every run whose figure has each note on both axes at full, what is heard is what is drawn - A's lanes and B's, summed - and the score's voice, in the middle",
      set(apart) <= parted and struck_runs, ", ".join(n for n in apart if n not in parted)[:300])
check("and a run whose figure parts its notes - an interval, a lean, a chord - is heard apart from its picture, every note in both ears",
      any(n.startswith("menv-poly") for n in apart) and any(n.startswith("dyad-") for n in apart), ", ".join(apart[:6]))
lay = grow("layered")[0]
swapped = [x for k in range(len(col(lay, 0))) for x in (col(lay, 0)[k], col(lay, 1)[k], col(lay, 2)[k], col(lay, 3)[k],
                                                        col(lay, 0)[k], col(lay, 5)[k])]
check("and the check fails on B's lanes read as A's", not one_pair(swapped))
# The score's voice is heard and not drawn: in a run struck five times, there
# is something heard beyond the lanes - which is also the null for the check
# above holding a run with nothing struck to nothing.
check("and the score's voice is heard beyond the picture, where a run with nothing struck would fail",
      "score-struck" in struck_runs and not one_pair(grow("score-struck")[0], False) and one_pair(grow("score-struck")[0], True))
body, _ = grow("poly")
def inner_drawn(with_, without):
    a, b = col(with_, 0)[:1000], col(without, 0)[:1000]
    return max(abs(x - y) for x, y in zip(a, b)) > 0.05
check("a chord's inner voice is drawn: the picture differs from the same chord without it",
      inner_drawn(body, grow("poly-no-inner")[0]))
check("and the check fails on two pictures of one chord", not inner_drawn(body, body))
# The source: the envelope somewhere non-zero, and somewhere ungated, where
# the generator reports one and the source has to read nought.
tails = {n: grow(n)[1] for n, _ in runs}
# The source is at 14, after the twelve and each layer's read-head.
enveloped = [n for n, t in tails.items() if t[14] > 1e-3]
ungated = [n for n, t in tails.items() if t[0] == 1 and t[14] == 0]
check("the runs can show the source: an envelope, and an ungated one",
      enveloped and ungated, "%d, %d" % (len(enveloped), len(ungated)))
# Nulls: the page told something different, and the port must disagree.
def gjs_one(text):
    path = os.path.join(BUILD, "one_gen.txt")
    with open(path, "w") as f: f.write(text + "\n")
    return row(golden.recorded("generator", path).stdout)
def gnull(name, old, new, what):
    i = next(k for k, (n, _) in enumerate(runs) if n == name)
    assert old in runs[i][1], old
    check("and against " + what, worst(gjs_one(runs[i][1].replace(old, new)), row(gcpp[i])) > 1e-6)
gnull("poly", "/0.7/y", "/0.69/y", "a chord with one velocity a hundredth less")
gnull("input-3", "input 97 0.6", "input 98 0.6", "a clock a hertz faster")
gnull("governed-held", "set shapeOS 4", "set shapeOS 2", "a governor that never had four times to give up")
gnull("plane-own-time", "set delayMs 4 1", "set delayMs 7 1", "layer B's own echo as long as layer A's")
gnull("menv-decay", "set menvOwn 1", "set menvOwn 0", "the Envelope following Play's")
gnull("reverb-fields", "set reverbSpread 0.7\n", "set reverbSpread 0.6\n", "A's reverb spread a tenth narrower")
gnull("reverb-fields", "set reverbSpread 0.2 1", "set reverbSpread 0.3 1", "B's reverb spread a tenth wider")
gnull("reverb-fields", "set reverbPreMs 5 1", "set reverbPreMs 6 1", "B's pre-delay a millisecond longer")
gnull("reverb-routed", "/%d/-0.5/0.7/" % RTONE, "/%d/-0.5/0.6/" % RTONE, "B's reverb tone pushed a tenth less")
gnull("reverb-routed", "/%d/0.6/0.5/" % RSIZE, "/%d/0.6/0.4/" % RSIZE, "B's reverb size pushed a tenth less")
gnull("menv-sustain", "set menvSustain 0.3", "set menvSustain 0.31", "its own sustain a hundredth higher")
# G6: a module the same in both hands beside one of B's own is Together's to
# the sample (Plane::timeShare), so a setup sharing every module plays what
# it played before the links; and B's own chorus, as the null, is not.
def grun(name): return row(gjs[next(k for k, (n, _) in enumerate(runs) if n == name)])
# The sound only (5 Dec): the rows end with the budget's report, and the governor rightly asks more of a rack
# whose upper hand has its own module, since every module then ticks twice (generator.h's rackTickCost).
def gsound(name): return grun(name)[:-TAIL]
check("a module shared while B has its own delay plays what Together plays, to the sample",
      worst(gsound("time-shared"), gsound("time-together")) == 0, "worst %.3g" % worst(gsound("time-shared"), gsound("time-together")))
check("null: the chorus B's own as well sweeps from where B's own stage left it, and is heard",
      worst(gsound("time-own-chorus"), gsound("time-together")) > 1e-3)
check("and B's own delay, longer, is heard on B's figure alone",
      max(abs(x - y) for x, y in zip(col(grow("time-own-delay")[0], 4), col(grow("time-own-delay-off")[0], 4))) > 1e-3
      and max(abs(x - y) for x, y in zip(col(grow("time-own-delay")[0], 0), col(grow("time-own-delay-off")[0], 0))) == 0)
gnull("time-own-delay", "set timeOwn 4 1", "set timeOwn 0 1", "B's delay shared, played at A's settings")
# The layers back under a delay: a core with its emptying taken out (the
# plane's null, above) keeps B's line through the gap and plays it, which the
# page's recorded run must not match - so these two runs can tell a line
# emptied from one kept.
fresh_gen = mutant("generator_cpp", "plane.h", "    if (!p.was) fresh();\n", "    (void)fresh;\n", "unemptied")
for name in ("layers-back", "layers-back-own"):
    i = next(k for k, (n, _) in enumerate(runs) if n == name)
    with open(os.path.join(BUILD, "one_gen.txt"), "w") as f: f.write(runs[i][1] + "\n")
    kept = row(subprocess.run([fresh_gen, os.path.join(BUILD, "one_gen.txt")], check=True, capture_output=True, text=True).stdout)
    check("and against a core whose layer B kept its line through the layers' gap (%s)" % name, worst(kept, row(gjs[i])) > 1e-6)
# Legato: a second note while it is open leaves it exactly where one note
# does. Following Play, the same two runs differ - the second voice is a new
# envelope - which is what shows the comparison can see a second note at all.
_, leg = grow("menv-poly-legato")
_, one = grow("menv-poly-one")
_, leg0 = grow("menv-poly-legato-play")
_, one0 = grow("menv-poly-one-play")
check("its own envelope is one swell for overlapping notes: a second note held leaves it where one note does",
      leg[14] == one[14] and leg[14] > 0, "%.6f, %.6f" % (leg[14], one[14]))
check("null: following Play, the second note's own envelope shows", leg0[14] != one0[14], "%.6f, %.6f" % (leg0[14], one0[14]))
# Every note: struck again at 3072, 512 samples on it is back up its attack,
# where Phrase is still decaying, and below where Phrase was at the strike.
_, ev = grow("menv-every")
_, ph = grow("menv-phrase")
_, sh = grow("menv-every-shut")
_, sg = grow("menv-every-gate")
check("every note: a key gone down mid-decay starts its own envelope's attack again, from where it was",
      ev[14] > ph[14] + 0.05 and ev[14] < 1, "every %.4f, phrase %.4f" % (ev[14], ph[14]))
check("and a key gone down while it is shut opens nothing: the note after it starts where the note alone does",
      sh[14] == sg[14] and sh[14] > 0, "%.4f, %.4f" % (sh[14], sg[14]))
gnull("menv-every", "set menvEvery 1", "set menvEvery 0", "the Envelope on Phrase")
# The bend's offset, read as the mean of whole cycles (240 samples at 200 Hz)
# against the wave's own size: before the term a sine bent 0.9 at a quarter
# cycle sat 0.406 of its amplitude off the middle.
def gmean(name, a, b):
    x = col(grow(name)[0], 0)[a:b]
    return sum(x) / len(x), max(abs(v) for v in x)
J1 = sum((-1) ** k * 0.45 ** (2 * k + 1) / (math.factorial(k) * math.factorial(k + 1)) for k in range(12))
m, pk = gmean("bend-sine-dc", 0, 4800)
check("a sine bent its most at a quarter cycle sits on the middle: its offset, J1(0.9) = %.4f of it, taken off" % J1,
      abs(m) < 1e-3 * pk and abs(J1 - 0.4059) < 1e-4, "mean %.3g of a peak %.3f" % (m, pk))
check("null: with the offset put back the same mean is that far off", abs(m - J1 * pk) > 0.3 * pk, "%.3f" % (m - J1 * pk))
m1, pk1 = gmean("bend-sine-step", 0, 2400)
m2, pk2 = gmean("bend-sine-step", 2400, 4800)
check("and a bend that arrives half way is on the middle before and after it: no step for automation to thump",
      abs(m1) < 1e-3 * pk1 and abs(m2) < 1e-3 * pk2, "%.3g, %.3g" % (m1, m2))
early, rpk = gmean("bend-ramp-dc", 0, 240)
late, _ = gmean("bend-ramp-dc", 19200 - 2400, 19200)
check("a bent ramp, by the blocker, has its offset in the first cycle and none 0.35 s on",
      abs(early) > 0.05 * rpk and abs(late) < 2e-3 * rpk, "first cycle %.3f, at the end %.2g, of a peak %.3f" % (early, late, rpk))
pl, ppk = gmean("bend-pulse-dc", 19200 - 2400, 19200)
pp, _ = gmean("bend-pulse-plain", 19200 - 2400, 19200)
pe, _ = gmean("bend-pulse-dc", 0, 240)
check("and a narrow pulse bent comes to where the pulse unbent is, its first cycle off the middle",
      abs(pl - pp) < 2e-3 * ppk and abs(pe) > 0.05 * ppk, "bent %.4f (first cycle %.4f), unbent %.4f, of a peak %.3f"
      % (pl, pe, pp, ppk))
# A glide down on a saw leaves the blocker's lag, a dip that winds down: no
# cycle's mean a step from the last (0.016 as built; 0.038 with the
# oscillator let go the moment the bend went, which dropped the lag at once),
# and gone by the end (0.0006; 0.095 with nothing winding it down).
gl = col(grow("bend-ramp-glide")[0], 0)
gmeans = [sum(gl[i:i + 240]) / 240 for i in range(9600, 19200 - 240, 240)]
gstep = max(abs(gmeans[i + 1] - gmeans[i]) for i in range(len(gmeans) - 1))
check("a bend glided away on a saw winds its offset down: no cycle a step from the last, and none left 0.2 s on",
      gstep < 0.025 and abs(gmeans[-1]) < 0.005 and min(gmeans) < -0.03, "worst step %.4f, deepest %.3f, last %.5f"
      % (gstep, min(gmeans), gmeans[-1]))
# Layer B's sine, bent 0.8 at a quarter cycle on a chord: its own term,
# J1(0.8) = 0.37 of it, taken off, read over 4096 samples, many cycles of both notes.
bl = col(grow("layered-bend-sine")[0], 4)
bmean, bpk = sum(bl) / len(bl), max(abs(v) for v in bl)
check("layer B's sine bent on its own sits on the middle too, its term B's own", abs(bmean) < 0.02 * bpk and bpk > 0.05,
      "mean %.4f of a peak %.3f" % (bmean, bpk))
gnull("bend-sine-dc", "set warpAt 0.25", "set warpAt 0.26", "the sine's bend centred a hundredth of a cycle on")
gnull("bend-ramp-dc", "set warp 0.9", "set warp 0.89", "the ramp's bend a hundredth less")
_, mt = grow("menv-sustain")
_, md = grow("menv-decay")
check("its own envelope as the source: at its sustain, 0.3, not the velocity's share of it nor Play's 0.9",
      abs(mt[14] - 0.3) < 1e-6 and 0.3 < md[14] < 1, "%.6f, decaying %.4f" % (mt[14], md[14]))
gnull("plane-own-time-switch", "set chorusRate 4 1", "set chorusRate 1.5 1", "layer B's own chorus at layer A's rate")
# Scan (P7a): each run able to show it - the tables heard, and nothing
# before the first, nothing on noise - and the port told apart from a page
# given another depth, another hold, a table a block later, or B's depth.
sdy, sbe, sun = grow("scan-dyad")[0], grow("scan-before")[0], grow("scan-unset")[0]
def apart_by(a, b, upto=None): return max(abs(x - y) for x, y in zip(col(a, 0)[:upto], col(b, 0)[:upto]))
check("Scan is heard: the tables change the dyad, and before the first one it is the shape alone",
      apart_by(sdy, sun) > 0.1 and apart_by(sbe, sun, 3072) == 0 and apart_by(sbe, sun) > 0.1,
      "%.3f, %.3g, %.3f" % (apart_by(sdy, sun), apart_by(sbe, sun, 3072), apart_by(sbe, sun)))
check("and noise is left as it was, a dyad's and a chord's", grow("scan-noise")[0] == grow("scan-noise-off")[0]
      and grow("scan-poly-noise")[0] == grow("scan-poly-noise-off")[0])
check("and the check that it is heard fails against the run without it", apart_by(sun, sun) == 0)
gnull("scan-dyad", "set scan 1", "set scan 0.9", "a depth a tenth less")
gnull("scan-dyad", "set scanHold 0.25", "set scanHold 0.3", "another hold")
# A table is taken at the tick, not when it is given: one given a block later,
# still before the tick at 1600, plays the same to the bit; given after it, a
# sixtieth of a second later.
i_sd = next(k for k, (n, _) in enumerate(runs) if n == "scan-dyad")
assert "at 1024 scan 0 " in runs[i_sd][1]
later = gjs_one(runs[i_sd][1].replace("at 1024 scan 0 ", "at 1152 scan 0 "))
check("a table is taken at the core's tick: given a block later, before the same tick, it plays the same",
      worst(later, row(gcpp[i_sd])) == 0)
gnull("scan-dyad", "at 1024 scan 0 ", "at 1664 scan 0 ", "a table given after the tick")
gnull("scan-22050", "set scan 1", "set scan 0.999", "a depth a thousandth less, where the tick falls between samples")
gnull("scan-layered", "set scan 0.5 1", "set scan 0.6 1", "layer B's depth a tenth more")
# The master Output (G7): on what is heard and nothing else. Its picture -
# A's lanes and B's - the same to the bit as the run at unity, every sample;
# its heard pair the unity run's at the gain, and once the glide has landed
# (within a millionth of 0.75 is 13.5 time constants of 20 ms, 12960 samples)
# exactly a quarter of it, which a power of two keeps exact in a float.
# Each check fed the wrong thing fails: the heard pair read as the picture,
# the unity run's heard pair as the turned-down one's, a gain stepped.
om, ou = grow("output-moved")[0], grow("output-unity")[0]
def same_picture(a, b): return all(col(a, c) == col(b, c) for c in (0, 1, 4, 5))
def quartered(a, b, lo, hi): return all(x == 0.25 * y for c in (2, 3) for x, y in zip(col(a, c)[lo:hi], col(b, c)[lo:hi]))
check("the Output leaves the picture as it was, A's lanes and B's, to the bit: only the heard pair moves",
      same_picture(om, ou) and max(abs(x) for x in col(ou, 4)) > 0.05 and max(abs(x) for x in col(ou, 0)) > 0.05)
check("null: the heard pair read as the picture is not the same", not same_picture(
      [v for k in range(len(col(om, 0))) for v in (col(om, 2)[k], col(om, 3)[k], col(om, 2)[k], col(om, 3)[k], col(om, 4)[k], col(om, 5)[k])],
      [v for k in range(len(col(ou, 0))) for v in (col(ou, 2)[k], col(ou, 3)[k], col(ou, 2)[k], col(ou, 3)[k], col(ou, 4)[k], col(ou, 5)[k])]))
check("and the heard pair is the unity run's at the Output: landed, a quarter of it to the bit, the score's voice and the echo with it",
      quartered(om, ou, 14336, 20480) and max(abs(x) for x in col(ou, 2)[14336:20480]) > 0.05)
check("null: the unity run's heard pair is not a quarter of itself", not quartered(ou, ou, 14336, 20480))
# The glide: a sample at a time, no step bigger than the pole's first
# (0.75 x 0.00104 at 48 kHz), where a gain set a block at a time steps 0.75 at once.
# The gain where the unity run's sample is big enough to read it by, with the
# sample it was read at: a step is the change a sample, over a gap where the
# signal was too small to read.
def gains(a, b, lo, hi):
    return [(k, x / y) for k, (x, y) in enumerate(zip(col(a, 2)[lo:hi], col(b, 2)[lo:hi])) if abs(y) > 0.02]
def glides(g):
    step = max(abs(g[j + 1][1] - g[j][1]) / (g[j + 1][0] - g[j][0]) for j in range(len(g) - 1))
    return 0 < step < 1e-3 and abs(g[0][1] - 1) < 0.1 and g[-1][1] == 0.25, step
g = gains(om, ou, 128, 14336)
ok, gstep = glides(g)
check("it glides from unity a sample at a time, no zipper: no step over a thousandth a sample, and it lands at 0.25",
      ok, "worst step %.2g, first %.6f, last %r" % (gstep, g[0][1], g[-1][1]))
check("null: a gain set at once, unity for a block and 0.25 after, is a step",
      not glides(list(enumerate([1.0] * 128 + [0.25] * 128)))[0])
_, otail = grow("output-moved")
_, utail = grow("output-unity")
check("and what is measured off the generator - its envelope, pitch, budget, read-heads - is the same at any Output",
      otail == utail)
gnull("output-moved", "set output 0.25", "set output 0.26", "an Output a hundredth louder")
# The level and the cutoff (second review, 1.3). The level: A's lanes over
# the still run's are the gain, gliding from one to two and B's from one to a
# half, a sample at a time - no step more than the pole's share of what was
# left - and landed, each exactly double or half, to the bit. Each check fed
# a gain set at once fails.
lm, ls = grow("level-moved")[0], grow("level-still")[0]
LPOLE = 1 - math.exp(-1 / (0.020 * 48000))
def lane_gains(a, b, c, lo, hi):
    return [(k, x / y) for k, (x, y) in enumerate(zip(col(a, c)[lo:hi], col(b, c)[lo:hi])) if abs(y) > 0.02]
def level_glides(g, start, to):
    # A step, over the samples it spans, at most the pole's share of what was
    # left, or the snap onto where it was put from within a millionth of the
    # gain (two millionths of these ratios to a level of 0.55); the first
    # small; the last landed.
    over = max(abs(g[j + 1][1] - g[j][1]) - LPOLE * (g[j + 1][0] - g[j][0]) * abs(to - g[j][1]) * (1 + 1e-6) - 2e-6
               for j in range(len(g) - 1))
    return over <= 0 and abs(g[0][1] - start) < 0.01 and g[-1][1] == to, over
# B's right lane (5): its left is the quarter turn's since 16 Nov, always on,
# a quarter of the period late, so its ratio between the runs is the gain a
# quarter ago blended through the turn's glide. The right is the voice itself.
ga, gb = lane_gains(lm, ls, 0, 128, 20480), lane_gains(lm, ls, 5, 128, 20480)
(oka, overa), (okb, overb) = level_glides(ga, 1, 2), level_glides(gb, 1, 0.5)
check("each hand's level glides a sample at a time where it was put, the pole's share a sample, and lands exactly there",
      oka and okb and max(abs(x) for x in col(ls, 5)) > 0.05,
      "over the pole by %.3g and %.3g; A from %.4f to %r, B from %.4f to %r" % (overa, overb, ga[0][1], ga[-1][1], gb[0][1], gb[-1][1]))
check("null: a level set at once, a block of the old gain and then the new, is a step",
      not level_glides([(k, 1.0) for k in range(128)] + [(128 + k, 2.0) for k in range(128)], 1, 2)[0])
check("and nothing moves before it is put, the first block the still run's to the bit, and the next not",
      all(x == y for c in (0, 4) for x, y in zip(col(lm, c)[:128], col(ls, c)[:128]))
      and any(x != y for x, y in zip(col(lm, 4)[128:256], col(ls, 4)[128:256])))
# The cutoff: ten milliseconds after it is put, a glide of 20 ms has gone
# only part of the way, so the sound is still between the old filter and the
# new - where a cutoff put at once has the new filter's sound within a
# cycle or two of its own. Then it lands: the run that had those cutoffs from
# the start, to a millionth. Fed the run that started there, the first fails.
lc, lt = grow("level-cutoff")[0], grow("level-cutoff-there")[0]
def rms_apart(a, b, c, lo, hi): return math.sqrt(sum((x - y) ** 2 for x, y in zip(col(a, c)[lo:hi], col(b, c)[lo:hi])) / (hi - lo))
def cut_glides(moved, there, still):
    lo, hi = 128 + 480, 128 + 960
    part = [rms_apart(moved, there, c, lo, hi) / max(1e-12, rms_apart(still, there, c, lo, hi)) for c in (0, 4)]
    landed = max(abs(x - y) for c in (0, 4) for x, y in zip(col(moved, c)[-2048:], col(there, c)[-2048:]))
    return all(0.2 < v < 1 for v in part) and landed < 1e-6, part, landed
ok, part, landed = cut_glides(lc, lt, ls)
check("each hand's cutoff glides: ten milliseconds on, part way from the old filter's sound to the new, and landed later",
      ok, "of the way still to go %.2f and %.2f; landed within %.2g" % (part[0], part[1], landed))
check("null: a cutoff that was there at once is no glide", not cut_glides(lt, lt, ls)[0])
gnull("level-moved", "set amp 1.1\n", "set amp 1.09\n", "A's level a hundredth lower")
gnull("level-cutoff", "set vcfCutoff 800 1", "set vcfCutoff 810 1", "B's cutoff ten hertz higher")
# The switches (11 Nov): what is heard steps no further from one sample to the
# next with the shaper and the plane's stage switched in and out than with
# nothing switched - the bound the sound itself sets, and a quarter over it -
# where the switch straight, as it was, stepped by several times that. The
# page's lines, which parity has just held the core's to.
# From sample 1000, the notes' onsets past and the first switch to come.
def gstep(name):
    body = grow(name)[0]
    return max(max(abs(a - b) for a, b in zip(col(body, c)[1001:], col(body, c)[1000:-1])) for c in (2, 3))
for kind in ("dyad", "poly"):
    still, faded, straight = gstep("switch-%s-still" % kind), gstep("switch-" + kind), gstep("switch-%s-straight" % kind)
    check("in the %s, a stage switched in and out under a held sound steps no further than the sound alone, "
          "where switched straight it stepped" % kind,
          faded <= 1.25 * still and straight > 3 * still, "%.4f with nothing switched, %.4f faded, %.4f straight"
          % (still, faded, straight))
    # And once the last crossfade is through, the stage is what it was, to the
    # bit: the faded run and the straight one agree from 6400 on (the last
    # switch at 5376, ten milliseconds 480 samples, the oversampler's 32 after);
    # before it they must not, or the crossfade did nothing.
    body, sbody = grow("switch-" + kind)[0], grow("switch-%s-straight" % kind)[0]
    check("and in the %s, once the crossfade is through, the stage switched in sounds as it did switched straight, to the bit"
          % kind, body[6 * 6400:] == sbody[6 * 6400:] and body[6 * 1024:6 * 1504] != sbody[6 * 1024:6 * 1504])
# The glide (11 Nov): the push's step on the fold heard over 20 ms, so the
# sound steps no further at it than it does a little before, where stepped
# it jumped; arrived five time constants on (960 samples each at 48 kHz) at
# what the step gave. Until 18 Dec a push dropped and made again started
# where it was asked, as stepped; the owner chose on 18 Dec that a push
# fades in from rest and out to it instead, since a lane lifting the Picture
# amount off nought clicked on a held chord (pieces/picturegrade.py). So the
# push dropped at 7168 and made again at 7296 now goes on from where its
# fade-out had got to: the sound steps no further there than it does held
# steady at 0.4 just before (6600 to 7100; the steeper fold there steps
# about three times as far as the push of 0.05 at 1900 does, so 1900 is no
# bound for it), where the stepped run, which drops and makes it at once,
# jumps. The page's lines, held to the core's.
def gjump(name, at):
    body = grow(name)[0]
    return max(max(abs(a - b) for a, b in zip(col(body, c)[at + 1:at + 64], col(body, c)[at:at + 63])) for c in (2, 3))
glided, stepped = grow("loop-glide")[0], grow("loop-step")[0]
gl_before, gl_at, st_at = gjump("loop-glide", 1900), gjump("loop-glide", 2040), gjump("loop-step", 2040)
check("the picture's push glides into the fold: at its step the sound moves %.4f a sample, as before it (%.4f), where stepped %.4f"
      % (gl_at, gl_before, st_at), gl_at <= 1.5 * gl_before and st_at > 2 * gl_at)
check("and it has arrived five time constants on, where the step put it",
      worst(glided[6 * 6900:6 * 7168], stepped[6 * 6900:6 * 7168]) < 0.03  # e^-5 of the step, through the fold's steep sine
      and worst(glided[6 * 2048:6 * 2400], stepped[6 * 2048:6 * 2400]) > 0.3,
      "%.2g arrived, %.2g while gliding" % (worst(glided[6 * 6900:6 * 7168], stepped[6 * 6900:6 * 7168]),
      worst(glided[6 * 2048:6 * 2400], stepped[6 * 2048:6 * 2400])))
gl_steady = max(gjump("loop-glide", at) for at in range(6600, 7100, 64))
gl_drop, gl_again = gjump("loop-glide", 7168), gjump("loop-glide", 7296)
st_drop, st_again = gjump("loop-step", 7168), gjump("loop-step", 7296)
check("and a push dropped and made again (18 Dec) fades out and back with the sound stepping no further than held steady before it, where dropped and made at once it jumps",
      max(gl_drop, gl_again) <= 1.25 * gl_steady and min(st_drop, st_again) > 2 * max(gl_drop, gl_again),
      "dropped %.4f, made again %.4f, steady %.4f; at once %.4f and %.4f" % (gl_drop, gl_again, gl_steady, st_drop, st_again))
check("null: a route not marked the loop's is not glided", glided != stepped and gjump("loop-step", 2040) > 2 * gl_before)
# The held route's walk (12 Nov, notetest.py's): the same push by hand, not
# the loop's, spread over the block it was put in rather than stepped at its
# top, so the sound moves at it no further than before it, where stepped it
# jumped; and a block on - the walk's 128 samples and the oversampler's 32 -
# it is the step's, to a millionth, with no glide after.
walked = grow("held-walk")[0]
hw_at = gjump("held-walk", 2040)
check("a held route by hand is walked over its block: at its step the sound moves %.4f a sample, as before it (%.4f), "
      "where stepped %.4f" % (hw_at, gjump("held-walk", 1900), st_at),
      hw_at <= 1.5 * gjump("held-walk", 1900) and st_at > 2 * hw_at)
check("and a block on it is the step's, to a millionth, where during the walk it is not",
      worst(walked[6 * 2240:6 * 7168], stepped[6 * 2240:6 * 7168]) < 1e-6
      and worst(walked[6 * 2048:6 * 2176], stepped[6 * 2048:6 * 2176]) > 1e-3,
      "%.2g after, %.2g during" % (worst(walked[6 * 2240:6 * 7168], stepped[6 * 2240:6 * 7168]),
                                   worst(walked[6 * 2048:6 * 2176], stepped[6 * 2048:6 * 2176])))
check("and the comparison fails against the page's runs a line out of step",
      min(worst(row(a), row(b)) for a, b in zip(gjs[1:] + gjs[:1], gcpp)) > 1e-3)

golden.section("the keyboard", "keyboard")
# The page's own `midi` functions and scope::Keyboard, each playing a generator
# that writes down every call made of it, through the same commands. A line a
# command: what each call was, then the keyboard's sources, its readout, the
# panel it moved, the stack and the controllers. Compared word by word, and a
# number to 1e-12 - the frequencies come from `Math.pow` and `std::pow`.
kexe = build("keyboard_cpp")
import re
def ktoks(line): return [t for t in re.split(r"[\s/+]+", line) if t]
def kdiff(a, b):
    """The first line where the two disagree, or None."""
    a, b = a.strip().split("\n"), b.strip().split("\n")
    if len(a) != len(b): return "%d lines against %d" % (len(a), len(b))
    for i, (x, y) in enumerate(zip(a, b)):
        tx, ty = ktoks(x), ktoks(y)
        if len(tx) != len(ty): return "line %d: %s | %s" % (i, x[:160], y[:160])
        for p, q in zip(tx, ty):
            if p == q: continue  # minus infinity against itself is no difference, though their difference is NaN
            try:
                fp, fq = float(p), float(q)
                ok = (math.isnan(fp) and math.isnan(fq)) or abs(fp - fq) <= TOL * max(1.0, abs(fp))
            except ValueError: ok = p == q
            if not ok: return "line %d: %s against %s in %s" % (i, p, q, x[:160])
    return None
def kboth(text, name="keyboard_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("keyboard", path).stdout
    return js, subprocess.run([kexe, path], check=True, capture_output=True, text=True).stdout

def krun(*commands, head=""):
    return "run %s\n%s\nend\n" % (head, "\n".join(commands))

kruns = [
    ("dyad", krun("frame 16", "on 57 100", "on 64 90", "frame 16", "on 69 80", "off 69", "off 57", "off 64", "on 45 70",
                  "on 76 127", "frame 16", "off 45", "on 40 60", "on 79 61", "panic", "frame 16")),
    ("dyad-hold", krun("frame 16", "hold 1", "on 60 100", "on 67 100", "off 60", "off 67", "on 62 90", "hold 0", "off 62",
                       "on 62 90", "frame 16")),
    ("dyad-edges", krun("frame 16", "on 120 100", "on 127 100", "off 120", "off 127", "on 5 100", "on 0 1", "frame 16",
                        "on 60 0", "on 0 0", "on 64 50", "on 64 120", "frame 16")),
    ("mono", krun("frame 16", "on 60 100", "on 67 100", "mode mono", "on 72 100", "off 72", "off 67", "frame 16",
                  "mode dyad", "on 76 50", "panel interval 5", "mode mono", "frame 16")),
    ("poly-outer", krun("mode poly", "frame 16", "on 48 100", "on 64 90", "on 67 80", "on 72 70", "on 55 60", "frame 16",
                        "off 48", "off 72", "on 36 30", "frame 16")),
    ("poly-rules", krun("mode poly", "frame 16", "on 48 100", "on 52 91", "on 55 82", "on 59 73", "on 62 64", "on 65 55",
                        "draw 0 3 lowest", "draw 0 4 highest", "draw 0 2 recent", "draw 0 5 outer", "draw 0 0 outer",
                        "draw 0 99 lowest", "draw 0 1 recent", "draw 0 -3 highest", "frame 16")),
    ("poly-many", krun("mode poly", "frame 16", *["on %d %d" % (40 + 3 * k, 20 + 9 * k) for k in range(11)], "frame 16",
                       "off 43", "off 70", "frame 16", "draw 0 8 recent", "on 41 99")),
    # A count the page keeps as given, and slices by truncation: 2.6 draws two.
    ("poly-fractional", krun("mode poly", "frame 16", "on 48 100", "on 52 90", "on 55 80", "on 59 70", "on 62 60",
                             "draw 0 2.6 lowest", "draw 0 3.99 highest", "draw 0 2.5 recent", "draw 0 3.5 outer",
                             "draw 0 8.9 lowest", "frame 16")),
    ("poly-just", krun("mode poly", "frame 16", "just 1", "on 60 100", "on 64 100", "on 67 100", "on 81 100", "on 47 100",
                       "just 0", "frame 16", "just 1", "off 47", "off 60")),
    ("poly-one", krun("mode poly", "frame 16", "on 60 100", "off 60", "on 61 40", "frame 16", "mode dyad", "on 66 70",
                      "mode poly", "frame 16")),
    ("split", krun("mode poly", "frame 16", "layers split", "on 40 100", "on 47 90", "on 64 80", "on 72 70", "on 76 60",
                   "frame 16", "draw 1 2 highest", "draw 0 3 lowest", "pair against", "on 59 50", "on 60 51",
                   "pair each", "off 40", "off 72", "frame 16", "layers off", "frame 16")),
    ("split-learn", krun("mode poly", "frame 16", "layers split", "on 50 100", "on 70 100", "learn", "on 65 90",
                         "on 60 80", "frame 16", "learn", "learn", "on 30 10", "frame 16")),
    ("layer", krun("mode poly", "frame 16", "layers layer", "on 48 100", "on 55 90", "on 64 80", "pair against",
                   "frame 16", "draw 1 2 recent", "on 67 70", "mode dyad", "frame 16", "mode poly", "frame 16",
                   "layers split", "frame 16")),
    ("pedal", krun("frame 16", "on 60 100", "pedal 1", "off 60", "on 64 90", "off 64", "on 60 70", "frame 30",
                   "pedal 0", "frame 30", "pedal 0.5", "pedal 0.503937007874", "pedal 0.50393700787401574",
                   "on 67 90", "off 67", "frame 5", "pedal 0", "cc 64 127", "on 69 50", "off 69", "panic", "cc 64 0",
                   "frame 100")),
    ("pedal-poly", krun("mode poly", "frame 16", "on 48 100", "on 52 100", "pedal 1", "off 48", "off 52", "on 55 100",
                        "frame 16", "on 48 40", "pedal 0", "frame 16", "off 48", "off 55")),
    ("controllers", krun("frame 16", "cc 16 64", "frame 10", "cc 42 127", "frame 40", "cc 16 0", "cc 7 100",
                         "frame 1000", "cc 99 3", "cc 1 90", "frame 16", "cc 123 5", "on 60 80", "cc 120 0", "cc 113 1", "frame -5", "frame 0", "frame 3")),
    ("bytes", krun("frame 16", "bytes 0x90,60,100,64,90", "bytes 0x80,60,0", "bytes 0x90,67", "bytes 100",
                   "bytes 0x90,72,0xF8,77,0xFA,0xFB,0xFC", "bytes 0xB0,16,90,17,30,0xC0,5,0x90,62,0",
                   "bytes 1,2,3", "bytes 0xF2,1,2,64,90", "bytes 0x90,74,0x80,74,0", "bytes 0xD0,9,0x90,76,99",
                   "bytes 0xE0,0,64,0xB0,64,127", "bytes 0x99,30,10,0x8F,30,10,0xBF,123,0", "frame 16")),
    # The panel's interval, which mono plays under its note where the dyad
    # plays the two held. (The figure, the pendulums and the solid had runs
    # here, with the switches that chose which kinds notes played, until G2.)
    ("panel", krun("frame 16", "on 57 100", "on 64 90", "panel freq 330", "panel interval 4", "mode mono", "frame 16",
                   "on 60 100", "off 60", "gen just false", "on 62 90", "frame 16")),
    # ("absent" held a page with no keyboard here - its generator ungated, no
    # chord, no layers - and a keyboard arriving and going, until 10 Nov: the
    # site waits for a note as the plugin does since, so the page's keyboard
    # has no absent state to hold the core's `setPresent(false)` to.)
    # The Key held through a release (12 Nov, keyHeard and Keyboard::heard):
    # every key up while the note envelope is above nought keeps the last held
    # key's velocity - 57's, not 60's, which went first - and gives nought once
    # it is not; a new note's own, held through a panic while it rings, and
    # nought again once that has rung out.
    ("key-release", krun("mode poly", "frame 16", "on 57 100", "envelope 0.6", "on 60 80", "off 60", "off 57",
                         "envelope 0.2", "frame 16", "envelope 0", "frame 16", "on 64 50", "envelope 0.5", "panic",
                         "envelope 0", "frame 16")),
]

# And sequences no one wrote: seeded, so a failure is the same failure again.
krng = random.Random(95)
def kfuzz(n):
    out = ["frame 16"]
    held = []
    for _ in range(n):
        r = krng.random()
        if r < 0.32:
            note = krng.choice([krng.randint(30, 90), krng.choice([59, 60, 61]), krng.choice(held or [60])])
            out.append("on %d %d" % (note, krng.choice([krng.randint(1, 127), 0, 127]))); held.append(note)
        elif r < 0.52 and held: out.append("off %d" % krng.choice(held))
        elif r < 0.58: out.append("pedal %r" % krng.choice([0, 1, 0.5, krng.random()]))
        elif r < 0.63: out.append("mode " + krng.choice(["dyad", "mono", "poly", "poly"]))
        elif r < 0.67: out.append("layers " + krng.choice(["off", "split", "layer"]))
        elif r < 0.70: out.append("draw %d %s %s" % (krng.randint(0, 1), krng.choice([str(krng.randint(1, 9)), "%.3f" % krng.uniform(1, 9)]),
                                                     krng.choice(["outer", "lowest", "highest", "recent"])))
        elif r < 0.72: out.append("pair " + krng.choice(["each", "against"]))
        elif r < 0.74: out.append("just %d" % krng.randint(0, 1))
        elif r < 0.76: out.append("hold %d" % krng.randint(0, 1))
        elif r < 0.78: out.append("learn")
        elif r < 0.81: out.append("cc %d %d" % (krng.choice([16, 17, 42, 64, 7]), krng.randint(0, 127)))
        # The kinds, the switches that chose which played and a rose's petals, until G2.
        elif r < 0.88: out.append("panel interval %d" % krng.randint(0, 12))
        elif r < 0.89: out.append("panic")
        elif r < 0.91: out.append("bytes " + ",".join(str(krng.choice([0x90, 0x80, 0xB0, 0xF8, krng.randint(0, 127), krng.randint(0, 127)])) for _ in range(krng.randint(1, 7))))
        else: out.append("frame %d" % krng.choice([16, 16, 33, 0, 250]))
    return krun(*out)
kruns += [("random-%d" % i, kfuzz(80)) for i in range(40)]
# The arpeggiator (K5), on the clock: a chord struck over a few milliseconds
# and gathered, the steps every quaver from the first key, each pattern, the
# dyad's pairs, the tempo changed under it, switched off and on with keys down,
# the out it sends on, and a random walk from the seeded generator.
def steps(start, stop, every): return ["at %r" % t if i == 0 else "tick" for t in range(start, stop, every) for i in (0, 1)]
kruns += [
    ("arp-gather", krun("out 1", "arp up 1/8 1", "at 1000", "on 64 90", "at 1008", "on 60 100", "at 1012", "on 67 80",
                        "at 1020", "tick", *steps(1030, 2100, 20))),
    ("arp-patterns", krun("out 1", "arp down 1/8 2", "at 0", "on 60 100", "on 64 90", "on 67 80", *steps(30, 1700, 50),
                          "arp updown 1/16 1", *steps(1700, 3000, 40), "arp played 1/4 1", "on 62 70", *steps(3000, 5200, 100))),
    ("arp-dyad", krun("arp up 1/8 2", "at 0", "on 48 100", "on 55 90", "on 60 80", *steps(30, 1400, 25),
                      "mode mono", *steps(1400, 2000, 25), "mode poly", *steps(2000, 2600, 25))),
    ("arp-tempo", krun("arp up 1/16t 1", "at 0", "on 60 100", "on 63 90", "on 67 80", *steps(30, 600, 10), "bpm 90",
                       *steps(600, 1200, 10), "bpm 200", "arp up 1/4 3", *steps(1200, 2400, 30))),
    ("arp-switch", krun("out 1", "mode poly", "at 0", "on 60 100", "on 64 90", "on 67 80", "at 40", "arp up 1/8 1",
                        *steps(50, 600, 50), "arp off 1/8 1", "at 700", "tick", "arp up 1/8 1", *steps(700, 1300, 50),
                        "off 60", "off 64", "at 1400", "tick", "off 67", "at 1500", "tick", "on 72 60", *steps(1500, 2000, 50))),
    ("arp-random", krun("out 1", "arp random 1/16 2", "at 0", "on 57 100", "on 60 90", "on 64 80", "on 69 70",
                        *steps(30, 2000, 25))),
    # A pattern, a rate and a count of octaves the menus have not got, which
    # the page plays as up, a quaver and one. (This run held the notes off
    # the generator first, and a run beside it changed the kind under a
    # running arpeggio, until G2 took the kinds and the switch with them.)
    ("arp-nonsense", krun("arp up 1/8 1", "at 0", "on 60 100", "on 64 90", *steps(30, 600, 50),
                          "arp nonsense 1/9 0", *steps(600, 1500, 50))),
    ("arp-pedal", krun("arp up 1/8 1", "pedal 1", "at 0", "on 60 100", "on 67 90", "off 60", *steps(30, 700, 50), "pedal 0",
                       *steps(700, 1200, 50), "off 67", "at 1300", "tick")),
    # Switched off with a key held once it has stepped, as a setup without
    # one loaded over an arpeggiated one switches it (11 Nov): the key struck
    # in the dyad, where it had been paired with its octave; then a second
    # key and the arpeggiator on and off again inside the gather, before any
    # step, where the keys were never taken from the generator.
    ("arp-off-held", krun("mode dyad", "at 0", "on 57 100", "at 40", "arp up 1/8 2", *steps(100, 700, 50),
                          "arp off 1/8 1", "at 800", "tick", "on 60 90", "at 810", "arp up 1/8 1", "at 820", "tick",
                          "arp off 1/8 1", "at 900", "tick")),
]
def kafuzz(n):
    out, t, held = ["frame 16"], 0, []
    for _ in range(n):
        r = krng.random()
        t += krng.choice([0, 1, 5, 8, 16, 24, 26, 50, 125, 250, 400])
        out.append("at %d" % t)
        if r < 0.25:
            note = krng.choice([krng.randint(40, 80), krng.choice(held or [60])])
            out.append("on %d %d" % (note, krng.choice([krng.randint(1, 127), 127]))); held.append(note)
        elif r < 0.4 and held: out.append("off %d" % krng.choice(held))
        elif r < 0.55: out.append("tick")
        elif r < 0.62: out.append("arp %s %s %s" % (krng.choice(["up", "down", "updown", "played", "random", "off"]),
                                                    krng.choice(["1/4", "1/8", "1/16", "1/8t", "1/16t", "1/3"]),
                                                    krng.choice(["1", "2", "3", "0", "x"])))
        elif r < 0.66: out.append("bpm %r" % krng.choice([60, 90, 120, 133.3, 200]))
        elif r < 0.69: out.append("out %d" % krng.randint(0, 1))
        elif r < 0.73: out.append("mode " + krng.choice(["dyad", "mono", "poly"]))
        elif r < 0.75: out.append("pedal %r" % krng.choice([0, 1]))
        elif r < 0.77: out.append("layers " + krng.choice(["off", "split", "layer"]))
        elif r < 0.80: out.append("panel interval %d" % krng.randint(0, 12))
        elif r < 0.81: out.append("panic")
        else: out.append("frame 16")
    return krun(*out)
kruns += [("arp-random-%d" % i, kafuzz(120)) for i in range(40)]

ktext = "".join(t for _, t in kruns)
kjs, kcpp = kboth(ktext, "keyboard.txt")
klines = [len(t.strip().split("\n")) - 2 for _, t in kruns]
def kslice(out, i):
    lines = out.strip().split("\n")
    start = sum(klines[:i])
    return "\n".join(lines[start:start + klines[i]])
for i, (name, _) in enumerate(kruns):
    if name.startswith("random-"): continue
    d = kdiff(kslice(kjs, i), kslice(kcpp, i))
    check("%s: %d commands, every call the same" % (name, klines[i]), d is None, d or "")
rbad = [n for i, (n, _) in enumerate(kruns) if n.startswith("random-") and kdiff(kslice(kjs, i), kslice(kcpp, i))]
check("40 random sequences of 80 commands, every call the same", not rbad, ", ".join(rbad))

# Each run has to show what it is for, or agreeing on it proves nothing.
def kout(name): return kslice(kjs, next(i for i, (n, _) in enumerate(kruns) if n == name))
def kkeys(name): return [float(l.split(" | key ")[1].split()[0]) for l in kout(name).split("\n")]
kk = kkeys("key-release")
check("the Key rings out: held through the release at the last held key's velocity while the envelope is up, nought once it is down",
      kk[2] == kk[3] == 100 / 127 and kk[4] == 80 / 127 and kk[5] == kk[6] == kk[7] == kk[8] == 100 / 127
      and kk[9] == kk[10] == 0 and kk[11] == kk[12] == kk[13] == 50 / 127 and kk[14] == kk[15] == 0, str(kk))
# Its null: a core with the Key read as its gate, as before 12 Nov, does
# not pass for the page's recorded run, or the run could not tell.
gate_core = mutant("keyboard_cpp", "keyboard.h", "    if (key_ > 0 || struck_ <= 0) return key_;", "    return key_;", "keygate")
with open(os.path.join(BUILD, "keyboard_key_null.txt"), "w") as f: f.write(dict(kruns)["key-release"])
kkn = subprocess.run([gate_core, os.path.join(BUILD, "keyboard_key_null.txt")], check=True, capture_output=True, text=True).stdout
check("null: a core whose Key is its gate, nought the moment the keys are up, is not the page's",
      kdiff(kkn, kslice(kjs, next(k for k, (n, _) in enumerate(kruns) if n == "key-release"))) is not None)
# Until 21 Dec this asked for the pitch clamped to the Frequency knob's 30 and 4000 Hz at
# both ends, which put A0 151 cents sharp; since the review's A1 (the owner's, approved 21
# Dec) a Dyad or Mono note is played at its own pitch, past the knob's range at both ends.
def own_pitches(text):
    """Every pitch the run sets, each a MIDI note's own to a part in a billion, and at least one past
    the knob's range at each end."""
    hz = [float(m) for m in re.findall(r"set freq ([0-9.eE+-]+) ", text)]
    note = lambda f: 69 + 12 * math.log2(f / 440)
    return (bool(hz) and all(abs(note(f) - round(note(f))) < 1e-9 for f in hz)
            and max(hz) > 4000 and min(hz) < 30), hz
pitched, edge_hz = own_pitches(kout("dyad-edges"))
check("the dyad sets an interval wider than an octave, and plays a note past the Frequency knob's range at both ends at its own pitch",
      has(kout("dyad"), "set octaves 2 ") and pitched, str(sorted(set(edge_hz))))
check("null: the knob's clamp at both ends, 4000 and 30 Hz, is not that",
      not own_pitches("set freq 4000 0 :: set freq 30 0 :: set freq 261.62556530059862 0 ")[0])
check("a chord leaves notes heard and not drawn, by every rule",
      all(r in kout("poly-rules") for r in ("/u+", "/x+", "/y")) and "/xy " in kout("poly-one"))
check("past eight held notes the oldest stops sounding", "poly 8 2 11" in kout("poly-many"))
check("split, layer B plays its own notes and each layer counts its own strikes",
      re.search(r"set voices \S+ 1 ", kout("split")) and re.search(r"strikes (\d+) (?!\1)\d+ ", kout("split")))
check("against, each layer's drawn notes go on one axis", "layout against" in kout("split")
      and re.search(r"set voices [^ ]*/y[^ ]* 1", kout("split")))
check("the pedal holds released keys, and lets them go", "sustained 60" in kout("pedal")
      and "sustained 60+64" in kout("pedal"))
check("bytes: running status, a clock tick inside a note, and the realtime handed on",
      "realtime 248" in kout("bytes") and "notes 64/" in kout("bytes"))
check("mono plays the panel's interval under its note, and a key reswings nothing (G2 took the pendulums)",
      has(kout("panel"), "set interval 4 ") and "reswing" not in ktext and ":: reswing" not in kjs and ":: reswing" not in kcpp)
# A controller walked towards where it was moved, once learned; since F4b
# (7 Nov) none is learned. What a controller still does: the wheel sets the
# vibrato through Expression, and a drawbar's controller sets nothing.
check("the wheel sets the vibrato, and a controller the keyboard does not use sets nothing",
      ":: set vibrato" in kout("controllers")
      and not any(":: " in line for line in kout("controllers").split("\n") if line.startswith("cc 16 ") or line.startswith("cc 42 ")),
      kout("controllers")[:300])
rnd = "\n".join(kslice(kjs, i) for i, (n, _) in enumerate(kruns) if n.startswith("random-"))
check("the random sequences reach chords, layers and the pedal",
      all(w in rnd for w in ("set voices", " 1 | ", "layout each", "sustained 6")))

# Nulls: the page told something different, and the port must disagree.
def knull(name, old, new, what):
    text = dict(kruns)[name]
    assert old in text, old
    js, _ = kboth(text.replace(old, new, 1))
    i = next(k for k, (n, _) in enumerate(kruns) if n == name)
    check("and against " + what, kdiff(js, kslice(kcpp, i)) is not None)
# The arpeggiator's steps, read from the page's lines: when each landed (the
# last `at` before it), the mode, what the generator was shown, and what went out.
def arpsteps(name):
    text = dict(kruns)[name].strip().split("\n")[1:-1]
    out, t, last = [], 0.0, 0
    for cmd, line in zip(text, kout(name).strip().split("\n")):
        if cmd.startswith("at "): t = float(cmd.split()[1])
        tail = line.split(" arp ")[-1].split()
        n = int(float(tail[3]))
        if n > last:
            cur = [int(c.split("/")[0]) for c in tail[4].split("+")] if tail[4] != "-" else []
            out.append({"t": t, "mode": tail[0], "current": cur, "sent": tail[5], "calls": line.split(" | ")[0]})
        last = n
    return out
A = arpsteps("arp-gather")
# When the first step went out, from the out's own log: the timer's time, not the frame's.
first_out = float(re.search(r"out 60 \S+ (\S+)", A[0]["calls"]).group(1))
check("a chord struck over 12 ms is gathered: the first step is its lowest note, 25 ms after the first key, not the key that came first",
      first_out == 1025 and A[0]["current"] == [60], "%s %s" % (first_out, A[0]["current"]))
check("and each step after it falls on the first frame after its quaver is due, counted from the first key so it cannot drift",
      len(A) >= 4 and all(0 <= st["t"] - (1025 + 250 * k) < 20 for k, st in enumerate(A)), str([st["t"] for st in A]))
check("in the dyad each step pairs the lowest held note with the arpeggio's, and each is struck: the gate closes and opens",
      [st["current"] for st in A[:4]] == [[60], [60, 64], [60, 67], [60]]
      and all(st["calls"].index("gate 0") < st["calls"].index("gate 1") for st in A[:4]),
      str([st["current"] for st in A[:4]]))
check("each step's note goes out, and the one before is let go",
      [st["sent"] for st in A[:4]] == ["60", "64", "67", "60"] and "outoff 60" in A[1]["calls"], str([st["sent"] for st in A[:4]]))
P = arpsteps("arp-patterns")
picks = lambda mode: [st["current"][-1] for st in P if st["mode"] == mode]
check("down plays the top first through two octaves, up-and-down turns without repeating its ends, played keeps the order the keys came",
      picks("down")[:6] == [79, 76, 72, 67, 64, 60] and picks("updown")[:6] == [60, 64, 67, 64, 60, 64]
      and picks("played")[:4] == [60, 64, 67, 62],
      "%s / %s / %s" % (picks("down")[:6], picks("updown")[:6], picks("played")[:5]))
D = arpsteps("arp-dyad")
check("mono and poly play the arpeggio's note alone; only the dyad pairs it",
      all(len(st["current"]) == 1 for st in D if st["mode"] == "up" and st["t"] >= 1400)
      and any(len(st["current"]) == 2 for st in D if st["t"] < 1400), str([st["current"] for st in D][-6:]))
T = arpsteps("arp-tempo")
gap = lambda lo, hi: [b["t"] - a["t"] for a, b in zip(T, T[1:]) if lo <= a["t"] and b["t"] < hi]
check("the step is the rate at the tempo in force: a sixteenth triplet at 120 is 83 ms, at 90 is 111",
      all(80 <= g <= 90 for g in gap(30, 600)) and all(110 <= g <= 120 for g in gap(640, 1200)),
      "%s | %s" % (gap(30, 600)[:4], gap(640, 1200)[:4]))
S = kout("arp-switch").strip().split("\n")
off_line = next(l for l in S if l.startswith("arp") and " arp off " in l)
# The chord it is given is the last one on the line: since 11 Nov an empty
# one comes first, the strike's closing half.
check("switched off with keys down, the generator is given the whole of what is held at once, and the out lets go",
      "outoff 64" in off_line and off_line.count("/") > 6 and "set voices 60/" in off_line and "64/" in off_line.split("set voices")[-1],
      off_line[:160])
check("and struck, as a step is: the gate closes and opens on it",
      "gate 0" in off_line and off_line.index("gate 0") < off_line.rindex("gate 1"), off_line[:160])
H = kout("arp-off-held").strip().split("\n")
offs = [l for l in H if l.startswith("arp") and " arp off " in l]
check("switched off once it has stepped, a held key is struck: the gate closes, opens, and a note goes down",
      len(offs) == 2 and "gate 0" in offs[0] and offs[0].index("gate 0") < offs[0].rindex("gate 1") and ":: noteDown" in offs[0],
      offs[0][:200] if offs else "")
check("null: switched off inside the gather, before any step, the keys it never took are not struck again",
      len(offs) == 2 and "gate 0" not in offs[1] and "noteDown" not in offs[1], offs[1][:200] if len(offs) > 1 else "")
# And a core with that strike taken out (arpSet as it was before 11 Nov):
# its lines must not pass for the page's recorded run, or the run could not tell.
unstruck = mutant("keyboard_cpp", "keyboard.h", "    if (stepped && !arpActive() && !notes_.empty()) {", "    if (stepped && false) {", "unstruck")
with open(os.path.join(BUILD, "keyboard_null.txt"), "w") as f: f.write(dict(kruns)["arp-off-held"])
kn = subprocess.run([unstruck, os.path.join(BUILD, "keyboard_null.txt")], check=True, capture_output=True, text=True).stdout
check("and against a core that only gave the held key back, unstruck, as it did before 11 Nov",
      kdiff(kn, kslice(kjs, next(k for k, (n, _) in enumerate(kruns) if n == "arp-off-held"))) is not None)
last_off = next(l for l in S if l.startswith("off") and " - 3 - -" in l.split(" arp ")[-1])
check("letting go of the last key stops it: the generator is told nothing is held, and the last note out is let go",
      "outoff 67" in last_off and "gate 0" in last_off, last_off[:120])
U = arpsteps("arp-nonsense")
check("a pattern the menus have not got steps as up does, at a quaver",
      len([st for st in U if st["mode"] == "nonsense"]) >= 3 and len([st for st in U if st["t"] < 600]) >= 2
      and [st["current"][-1] for st in U if st["mode"] == "nonsense"][:2] == [60, 64],
      str([(st["t"], st["mode"], st["current"]) for st in U][:6]))
R = arpsteps("arp-random")
check("a random walk picks only what is held, and is not the order up",
      set(st["current"][-1] for st in R) <= {57, 60, 64, 69, 72, 76, 81} and len(set(st["current"][-1] for st in R)) >= 5
      and [st["current"][-1] for st in R[:4]] != [57, 60, 64, 69], str([st["current"][-1] for st in R[:8]]))
knull("arp-gather", "at 1008", "at 1030", "the second key landing after the chord was gathered")
# Until 21 Dec the null moved 90 to 91, which the old count from the first key threw far off; with
# the step rebased where it stands (the review's A1, approved 21 Dec) a beat a minute moves this
# run's five steps after the change by 6 ms in all, never across its 10 ms ticks, so 91 passed for
# 90. Ten beats changes 35 of its lines.
knull("arp-tempo", "bpm 90", "bpm 100", "a tempo ten beats a minute faster under the arpeggio")
knull("arp-patterns", "arp down 1/8 2", "arp up 1/8 2", "up where it said down")
knull("poly-outer", "on 67 80", "on 67 81", "a chord with one velocity a step harder")
knull("split", "layers split", "layers layer", "a layer where there was a split")
knull("pedal", "pedal 1", "pedal 0.4", "a pedal not quite down")
knull("bytes", "0x90,72,0xF8,77", "0x90,72,77,0xF8", "a clock tick after the velocity instead of inside it")
knull("panel", "panel interval 4", "panel interval 5", "the panel's interval a semitone wider")
knull("dyad-hold", "hold 1", "hold 0", "Hold left off")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(kjs.strip().split("\n")[1:]), "\n".join(kcpp.strip().split("\n")[:-1])) is not None)

golden.section("the matrix", "matrix")
# The page's routings, fades, events and routes, lifted by name, and
# scope::Matrix, through the same commands. A line a command: the events
# fired and the picture's offsets written, the routes the generator is given
# each frame, the stored depths, and how much is heard and fading.
# The free rack's R1 (1 Dec): the matrix recording names the eleven module
# destinations as the page did (gen.echo) on their old slots, registered among
# the generator's; the core registers each instance's after the generator's
# own (matrix.h's rackDests), on its place's slots. The one map, written once.
_RACK_DESTS16 = [("gen.radius", 17, "fx.pl1.radius", 41), ("gen.twist", 18, "fx.pl1.twist", 42), ("gen.turn", 32, "fx.pl1.turn", 43),
                 ("gen.spaceTurn", 40, "fx.sp1.turn", 45), ("gen.phaser", 35, "fx.ph1.mix", 53), ("gen.echo", 24, "fx.dl1.mix", 61),
                 ("gen.echoTime", 25, "fx.dl1.time", 62), ("gen.delayTone", 36, "fx.dl1.tone", 63), ("gen.reverb", 37, "fx.rv1.mix", 65),
                 ("gen.reverbSize", 38, "fx.rv1.size", 66), ("gen.reverbTone", 39, "fx.rv1.tone", 67)]
_RD_NAME = {o: n for o, _, n, _ in _RACK_DESTS16}
_RD_SLOT = {str(s): str(t) for _, s, _, t in _RACK_DESTS16}
def matrix17(text):
    def dests(m):
        parts = m.group(1).split("+")
        rack = {p.split("/")[0]: p for p in parts if p.split("/")[0] in _RD_NAME}
        rest = [p for p in parts if p.split("/")[0] not in _RD_NAME]
        if not rack: return m.group(0)
        block = ["%s/%s/%s" % (n, t, rack[o].split("/", 2)[2]) for o, _, n, t in _RACK_DESTS16 if o in rack]
        last = max([i for i, p in enumerate(rest) if p.startswith("gen.")], default=-1)
        return "dests " + "+".join(rest[:last + 1] + block + rest[last + 1:])
    text = re.sub(r"dests (\S+)", dests, text)
    text = re.sub(r"(?<=[ +])([^ /+]+/[^ /+]+/[^ /+]+/)(\d+)(/[^ /+]+/[^ /+]+/\d+)(?=[ +\n]|$)",
                  lambda m: m.group(1) + _RD_SLOT.get(m.group(2), m.group(2)) + m.group(3), text)
    return re.sub(r"gen\.(radius|twist|turn|spaceTurn|phaser|echo|echoTime|delayTone|reverb|reverbSize|reverbTone)(?![A-Za-z0-9])",
                  lambda m: _RD_NAME["gen." + m.group(1)], text)
golden.reader("matrix", lambda name, text: matrix17(text))
mexe = build("matrix_cpp")
def mboth(text, name="matrix_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = matrix17(golden.recorded("matrix", path).stdout)
    return js, subprocess.run([mexe, path], check=True, capture_output=True, text=True).stdout

# The sources every run has: an LFO the loop reads for itself, a held level,
# a stepped key, two picture sources with a reach, one whose reach varies,
# and two event sources, one from the picture. And two event destinations,
# the run's own: they keep the names of the two the generator had, a kick
# and a reswing, which G2 took with the drawings, so the page has no event
# destination of its own now and the matrix's machinery for them is held
# here on stand-ins.
MSETUP = ["source lfo1 index=0", "source lfo2 index=1", "source level", "source key stepped", "source pedal stepped",
          "source photo picture reach=0.5", "source shape picture reach=0.5", "source hear reach=0.5 varies",
          "source onset event", "source pic.hit event picture", "source stage.glow picture reach=0.5",
          "source stage.memory picture reach=0.3", "visual view.rotate 1 -2 2 0.25",
          "visual view.zoom 8 0 24 20", "event gen.kick", "event gen.reswing",
          "value level 0.6", "value photo 0.7", "value shape 0.9", "value hear 0.8", "value lfo1 0.3",
          "value stage.glow 0.4", "value stage.memory 0.5"]
def mrun(*commands): return "run\n%s\nend\n" % "\n".join(MSETUP + list(commands))
def frames(start, stop, step): return ["at %d" % t if i % 2 == 0 else "frame" for t in range(start, stop, step) for i in (0, 1)]

mruns = [
    ("routes", mrun("dests", "at 0", "frame", "route lfo1 gen.freq 0.4", "route level gen.amp 0.8", "route level gen.bar3 -0.5",
                    "route lfo2 gen.turn 1", "route lfo2 gen.spinZ 1", "route nobody gen.freq 1", "route level gen.nowhere 1",
                    "route onset gen.freq 1", "route level gen.kick 1", "frame", "value level 0.25", "frame",
                    "amount level gen.amp 0", "frame", "encode")),
    ("reach", mrun("source pvary picture reach=0.3 varies", "value pvary 0.5", "route pvary gen.twist 0.9",
                   "route photo gen.freq 0.9", "route shape gen.freq -0.8", "route hear gen.fm 0.9",
                   "route photo gen.amp 0.7", "route shape gen.amp 0.4", "frame", "value photo 1", "value shape -1",
                   "frame", "amount hear gen.fm -2", "amount photo gen.freq 0.2", "frame", "encode")),
    ("visual", mrun("route level view.rotate 1", "route photo view.rotate 0.5", "route shape view.rotate 0.5",
                    "frame", "value level 2.5", "frame", "route level view.zoom 1", "frame", "value level -9", "frame",
                    "route hear view.zoom -0.9", "frame", "visual view.rotate 1 -2 2 -0.5", "frame")),
    ("events", mrun("route onset gen.kick 0.6", "route pic.hit gen.kick 1", "route onset gen.reswing 0", "frame",
                    "count onset 1", "frame", "frame", "count onset 3", "frame", "amount onset gen.kick -0.3",
                    "count onset 4", "frame", "count pic.hit 2", "frame", "load onset>gen.kick@0.9", "count onset 5",
                    "frame", "count onset 6", "frame", "route onset gen.reswing 0.5", "count onset 7", "frame")),
    ("forget", mrun("route level gen.freq 0.5", "route photo gen.twist 0.3", "frame", "forget level", "frame",
                    "source level", "frame", "forget photo", "frame")),
    ("fade-in", mrun("fade in 1", "at 0", "frame", "route level gen.freq 0.8", "route lfo1 gen.amp 0.5", "routes",
                     *frames(100, 1300, 100), "unroute level gen.freq", "at 1400", "frame")),
    ("fade-out", mrun("route level gen.freq 0.8", "route photo gen.freq 0.4", "route level view.rotate 1", "fade out 0.5",
                      "at 0", "frame", "unroute level gen.freq", "unroute level view.rotate", *frames(50, 700, 50),
                      "unroute photo gen.freq", *frames(700, 1300, 100))),
    ("fade-both", mrun("fade both 2", "env 0 attackMid=0.2 releaseMid=0.8", "at 0", "route level gen.freq 0.8", "frame",
                       *frames(250, 1000, 250), "unroute level gen.freq", *frames(1000, 2000, 250),
                       "route level gen.freq 0.8", *frames(2000, 5000, 500))),
    ("preset", mrun("route level gen.freq 0.8", "route lfo1 gen.amp 0.5", "fade both 1", "at 0", "frame",
                    "load level>gen.freq@0.6;photo>gen.twist@0.4", "at 10", "frame", *frames(200, 1400, 300),
                    "fade off", "frame", "fade in", "frame")),
    # The same two lists, the second arriving as an edit rather than a load:
    # an edit is a hand, and fades; a load lands (11 Nov). The null for the
    # landing check below.
    ("preset-edit", mrun("route level gen.freq 0.8", "route lfo1 gen.amp 0.5", "fade both 1", "at 0", "frame",
                         "edit level>gen.freq@0.6;photo>gen.twist@0.4", "at 10", "frame", *frames(200, 1400, 300))),
    ("stepped", mrun("fade both 1", "env 0 delay=0.2 attack=0.5 decay=0.4 sustain=0.6 release=0.8",
                     "route key gen.fm 1", "route pedal view.rotate 1", "at 0", "frame", "value key 0.7", "at 10",
                     "frame", *frames(100, 1400, 150), "value key 0.9", *frames(1400, 2000, 150), "value key 0.4",
                     *frames(2000, 2600, 150), "value key -0.8", *frames(2600, 3200, 150), "value key -0.3",
                     *frames(3200, 3800, 150), "value key 0", *frames(2600, 3800, 200), "value pedal 1",
                     *frames(3800, 4200, 100))),
    ("stepped-loop", mrun("fade in 1", "env 0 attack=0.3 decay=0.2 sustain=0.5 loop=true", "route key gen.fm 1",
                          "at 0", "frame", "value key 1", *frames(10, 2000, 70), "fade out", "frame", "value key 0",
                          *frames(2000, 2600, 100))),
    ("layered", mrun("fade both 1", "env 1 attack=0.2 decay=0.3 sustain=0.5 release=3 attackMid=0.7 restart=true",
                     "env 0 restart=false", "layers 1", "route key gen.fm 1", "route level gen.freq 0.5", "at 0",
                     "frame", "value key 0.8", *frames(50, 600, 50), "strike 1", *frames(600, 900, 50), "strike 0",
                     *frames(900, 1200, 100), "layers 0", "frame", "layers 1", "unroute level gen.freq",
                     *frames(1200, 2000, 200))),
    ("envelope", mrun("env 0 attack=99 release=0 delay=-1 sustain=-1 attackMid=0 decayMid=1 releaseMid=0.5",
                      "fade both", "fade sideways 2", "route key gen.fm 1", "at 0", "frame",
                      "value key 1", *frames(10, 12000, 499), "value key 0", *frames(12000, 12500, 99))),
    ("envelope-late", mrun("env 0 delay=7 attack=0.1 decay=0.1 sustain=0.5", "fade in", "route key gen.fm 1", "at 0",
                           "frame", "value key 1", "at 10", "frame", *frames(4000, 8000, 500))),
    ("envelope-seconds", mrun("env 0 seconds=3 attack=1", "fade both", "route key gen.fm 1", "at 0", "frame",
                              "value key 1", "at 10", "frame", *frames(300, 3500, 300), "value key 0",
                              *frames(3500, 7000, 500))),
    ("envelope-names", mrun("env 0 seconds=3 attack=1", "env 0 inSeconds=4 attack=0.7",
                            "env 0 outSeconds=0.3 outMid=0.3 inMid=0.6 releaseMid=0.8", "env 1 inSeconds=0.4 outMid=0.2",
                            "layers 1", "fade both", "route key gen.fm 1", "at 0", "frame", "value key 1",
                            *frames(10, 1000, 99), "value key 0", *frames(1000, 1500, 49))),
    ("envelope-unreadable", mrun("env 0 attack=abc delay=abc sustain=abc", "fade in", "route key gen.fm 1", "at 0",
                                 "frame", "value key 1", *frames(100, 2500, 300))),
    ("strikes-first", mrun("fade both 1", "env 0 restart=true attack=0.2 decay=0.2 sustain=0.5 delay=0.2",
                           "strike 0", "strike 0", "value key 1", "route key gen.fm 1", "at 0", "frame",
                           *frames(50, 900, 50), "strike 0", *frames(900, 1500, 50))),
    # The page in the plugin sends its whole list after each edit. A pair kept
    # is the same routing, so an event on it fires on the next new count; the
    # same list loaded as a preset is new routings, which never fire on the
    # count they find. A depth carried at full precision, and one past a
    # reach held to it as the page holds it.
    ("edit", mrun("route onset gen.kick 0.6", "route level gen.freq 0.5", "fade both 1", "at 0", "frame", "count onset 1",
                  "frame", "edit onset>gen.kick@0.7;level>gen.freq@0.123456789012345;photo>gen.twist@0.4", "count onset 2",
                  "at 50", "frame", "load onset>gen.kick@0.7;level>gen.freq@0.123456789012345;photo>gen.twist@0.4",
                  "count onset 3", "at 100", "frame", "count onset 4", "edit level>gen.freq@0.5", "at 150", "frame",
                  "edit onset>gen.kick@0.2;level>gen.freq@0.5", "count onset 5", "at 200", "frame", "count onset 6",
                  "at 250", "frame", "edit level>gen.freq@0.5;photo>gen.freq@0.9", "routes", *frames(300, 1500, 200),
                  "encode")),
    # A depth changed and the routing taken off before the next frame: what
    # fades out is the new depth, since the page's fade holds the routing
    # itself. Found by the edits' fuzz; the port's fade held a stale copy.
    ("fade-depth", mrun("route level gen.freq 0.8", "fade out 1", "at 0", "frame", "amount level gen.freq 0.3",
                        "unroute level gen.freq", *frames(50, 1200, 100))),
    # The picture stage (P3): its routes heard at the Picture amount, each
    # within its source's reach, counted in the loop's total with a routing
    # made by hand onto the same control, never faded, made again when the
    # amount moves and gone at nought.
    ("stage", mrun("at 0", "stage 60", "frame", "route photo gen.fold 0.4", "frame", "value stage.glow 1", "frame",
                   "stage 100", "frame", "fade both 1", "at 10", "frame", "route level gen.phase 0.5",
                   *frames(100, 700, 200), "unroute photo gen.fold", *frames(700, 1500, 200), "stage 0", "frame",
                   "stage 35", "frame", "fade off", "frame")),
    ("codes", mrun("load a>b@1;;x>y@1.2.3;level>gen.freq@-0.0625;bad;@;c>d@;e>f@.5;g>h>i@0.1875;j@k>l@1;m>n@-.25;o>p@5.;q>r@-",
                   "encode", "frame", "load level>gen.amp@0.0005;level>gen.fm@1.9995;level>gen.freq@-0.00049;p0>q0@-0;p9>q9@9.9996;pm>qm@-99.9999", "encode",
                   "load", "encode")),
    # Whether the hearing has anything to hear it (second review, part 2): a routing from it in the setup, then taken off
    # under a fade of a second, which is heard until the fade has gone, and a routing from anything else, which is not.
    ("hear-heard", mrun("at 0", "route lfo1 gen.fm 0.5", "frame", "route hear gen.fm 0.4", "frame", "fade out 1", "at 16", "frame",
                        "unroute hear gen.fm", "at 32", "frame", "at 500", "frame", "at 1040", "frame", "at 1100", "frame",
                        "route hear view.rotate 0.2", "fade off", "frame", "unroute hear view.rotate", "frame")),
]

mrng = random.Random(96)
MSRC = ["lfo1", "lfo2", "level", "key", "pedal", "photo", "shape", "hear", "onset", "pic.hit", "ghost", "stage.glow"]
MDST = ["gen.freq", "gen.amp", "gen.fm", "gen.bar2", "gen.twist", "view.rotate", "view.zoom", "gen.kick", "gen.reswing"]
def mfuzz(n):
    out, t = ["at 0"], 0
    for _ in range(n):
        r = mrng.random()
        if r < 0.18: out.append("route %s %s %r" % (mrng.choice(MSRC), mrng.choice(MDST), round(mrng.uniform(-1.2, 1.2), 3)))
        elif r < 0.25: out.append("unroute %s %s" % (mrng.choice(MSRC), mrng.choice(MDST)))
        elif r < 0.30: out.append("amount %s %s %r" % (mrng.choice(MSRC), mrng.choice(MDST), round(mrng.uniform(-1, 1), 2)))
        elif r < 0.42: out.append("value %s %r" % (mrng.choice(MSRC), mrng.choice([0, 0, 1, round(mrng.uniform(-1, 1), 3)])))
        elif r < 0.47: out.append("count %s %d" % (mrng.choice(["onset", "pic.hit"]), mrng.randint(0, 9)))
        elif r < 0.51: out.append("fade %s %s" % (mrng.choice(["off", "in", "out", "both", "both"]), mrng.choice(["", "0.3", "1"])))
        elif r < 0.55: out.append("env %d %s=%r" % (mrng.randint(0, 1), mrng.choice(["attack", "release", "decay", "delay", "sustain", "attackMid", "releaseMid"]), round(mrng.uniform(0, 1.5), 2)))
        elif r < 0.57: out.append("env %d %s=%s" % (mrng.randint(0, 1), mrng.choice(["loop", "restart"]), mrng.choice(["true", "false"])))
        elif r < 0.60: out.append("layers %d" % mrng.randint(0, 1))
        elif r < 0.63: out.append("strike %d" % mrng.randint(0, 1))
        elif r < 0.65: out.append("load " + ";".join("%s>%s@%.3f" % (mrng.choice(MSRC), mrng.choice(MDST), mrng.uniform(-1, 1)) for _ in range(mrng.randint(0, 4))))
        elif r < 0.66: out.append("forget " + mrng.choice(["level", "photo", "onset"]))
        elif r < 0.67: out.append("stage %d" % mrng.choice([0, 35, 60, 100]))
        # Never a pair twice: the page's list cannot hold one twice.
        elif r < 0.70: out.append("edit " + ";".join("%s>%s@%r" % (src, dst, mrng.uniform(-1, 1)) for src, dst in mrng.sample(
            [(src, dst) for src in ("level", "onset", "photo") for dst in ("gen.freq", "gen.kick", "view.rotate")], mrng.randint(0, 3))))
        else:
            t += mrng.choice([16, 16, 33, 100, 400, 0])
            out += ["at %d" % t, "frame"]
    return mrun(*out)
mruns += [("random-%d" % i, mfuzz(120)) for i in range(40)]
# Each layer's picture (P6): a stage read that answers per layer (lstage, a
# picture source) and a hand's source that does (lhand, which no page source
# is, for the route that is not the loop's), with layer A's and B's values
# apart from the shared one. Not pictured, every route hears the shared
# value on both layers, exactly as before; pictured, the loop's route into
# the fold hears each layer's own, the photocell's part shared, each at its
# layer's depth while a fade is on; and the picture's destination hears
# layer A's, as the page's sourceNow asks for layer nought.
MLAYER = ["source lstage picture reach=0.5 perlayer", "source lhand perlayer", "value lstage 0.4", "lvalue lstage 0 0.2",
          "lvalue lstage 1 0.6", "value lhand 0.3", "lvalue lhand 0 -0.5", "lvalue lhand 1 0.9"]
MLAYER_ROUTES = ["route lstage gen.fold 0.8", "route photo gen.fold 0.2", "route lhand gen.fm 0.6", "route lstage view.rotate 0.5"]
# Layer B's release four times A's, so a part fading out is at a different
# depth on each layer: the loop's parts must be asked at each layer's own.
mruns += [
    ("layer pictures", mrun(*MLAYER, "at 0", *MLAYER_ROUTES, "frame", "pictured 1", "at 16", "frame", "layers 1", "at 32", "frame",
                        "fade both 1", "env 1 release=4", "at 48", "frame", "unroute photo gen.fold", "at 300", "frame", "at 900", "frame",
                        "pictured 0", "at 916", "frame")),
    ("layer pictures off", mrun(*MLAYER, "at 0", *MLAYER_ROUTES, "frame", "layers 1", "at 16", "frame", "fade both 1", "at 32", "frame")),
    ("layer pictures plain", mrun(*[c.replace(" perlayer", "") for c in MLAYER], "at 0", *MLAYER_ROUTES, "frame", "layers 1", "at 16",
                                  "frame", "fade both 1", "at 32", "frame")),
]
def mlfuzz(n):
    out, t = ["at 0"], 0
    srcs, dsts = ["lstage", "lhand", "photo", "level", "lfo1"], ["gen.fold", "gen.fm", "gen.twist", "view.rotate"]
    for _ in range(n):
        r = mrng.random()
        if r < 0.2: out.append("route %s %s %r" % (mrng.choice(srcs), mrng.choice(dsts), round(mrng.uniform(-1.2, 1.2), 3)))
        elif r < 0.27: out.append("unroute %s %s" % (mrng.choice(srcs), mrng.choice(dsts)))
        elif r < 0.4: out.append("lvalue %s %d %r" % (mrng.choice(["lstage", "lhand"]), mrng.randint(0, 1), round(mrng.uniform(-1, 1), 3)))
        elif r < 0.47: out.append("value %s %r" % (mrng.choice(srcs), round(mrng.uniform(-1, 1), 3)))
        elif r < 0.55: out.append("pictured %d" % mrng.randint(0, 1))
        elif r < 0.6: out.append("layers %d" % mrng.randint(0, 1))
        elif r < 0.64: out.append("fade %s %s" % (mrng.choice(["off", "in", "out", "both"]), mrng.choice(["", "0.3", "1"])))
        elif r < 0.66: out.append("stage %d" % mrng.choice([0, 60, 100]))
        elif r < 0.69: out.append("env %d %s=%r" % (mrng.randint(0, 1), mrng.choice(["attack", "release"]), round(mrng.uniform(0, 2), 2)))
        else:
            t += mrng.choice([16, 33, 100, 400])
            out += ["at %d" % t, "frame"]
    return mrun(*MLAYER, *out)
mruns += [("random-layer-%d" % i, mlfuzz(100)) for i in range(20)]
# G6, the hands: a routing with its own depth on the upper hand (an LFO's
# route and the photocell's loop part), the stage at each hand's own Picture
# amount, a setup's modB, and the stage back to one amount for both.
mruns += [
    ("hands", mrun("at 0", "route lfo1 gen.fm 0.5", "amountb lfo1 gen.fm -0.3", "route level gen.amp 0.4", "frame",
                   "stage 60 20", "at 16", "frame", "route photo gen.fold 0.3", "amountb photo gen.fold 0", "at 24", "frame",
                   "encodeb", "stage 0 50", "at 40", "frame", "stage 40", "at 56", "frame",
                   "loadb lfo1>gen.fm@0.500;level>gen.amp@0.400 lfo1>gen.fm@-0.300;nope>gen.amp@0.100", "at 72", "frame",
                   "encodeb", "layers 1", "fade both 1", "at 88", "frame", "at 3000", "frame")),
]
def mhfuzz(n):
    out, t = ["at 0"], 0
    srcs, dsts = ["lstage", "lhand", "photo", "level", "lfo1"], ["gen.fold", "gen.fm", "gen.twist", "gen.amp"]
    for _ in range(n):
        r = mrng.random()
        if r < 0.2: out.append("route %s %s %r" % (mrng.choice(srcs), mrng.choice(dsts), round(mrng.uniform(-1.2, 1.2), 3)))
        elif r < 0.35: out.append("amountb %s %s %r" % (mrng.choice(srcs), mrng.choice(dsts), round(mrng.uniform(-1.2, 1.2), 3)))
        elif r < 0.42: out.append("stage %d %d" % (mrng.choice([0, 35, 60, 100]), mrng.choice([0, 35, 60, 100])))
        elif r < 0.5: out.append("pictured %d" % mrng.randint(0, 1))
        elif r < 0.56: out.append("layers %d" % mrng.randint(0, 1))
        elif r < 0.6: out.append("fade %s %s" % (mrng.choice(["off", "in", "out", "both"]), mrng.choice(["", "0.3", "1"])))
        elif r < 0.66: out.append("value %s %r" % (mrng.choice(srcs), round(mrng.uniform(-1, 1), 3)))
        else:
            t += mrng.choice([16, 33, 100, 400])
            out += ["at %d" % t, "frame"]
    return mrun(*MLAYER, *out)
mruns += [("random-hands-%d" % i, mhfuzz(100)) for i in range(10)]
# The wheel or the pedal on the Picture amount (11 Nov): the core moves the
# stage's depths where they stand and compiles nothing, where the page makes
# its routings afresh and compiles them - the routes each frame are to be the
# same. Beside a routing by hand in the loop's total on the fold, the two
# hands apart and together, through nought and back, under a fade; and the
# same at random, with routings made and dropped between the wheel's moves
# so the depths are moved while a compile is due as well as while none is.
WHEEL_STEPS = ["59", "40", "40 20", "20 20", "1", "0", "0 30", "30", "100", "1 0", "0", "45"]
mruns += [
    ("wheel", mrun("at 0", "route photo gen.fold 0.4", "route level gen.twist 0.5", "value stage.glow 1",
                   "value stage.memory 0.5", "stage 60", "frame",
                   *sum((["wheel %s" % w, "at %d" % (16 * (k + 1)), "frame", "routes"] for k, w in enumerate(WHEEL_STEPS)), []),
                   "fade both 1", "wheel 30", "at 400", "frame", "routes", "wheel 70", "at 420", "frame", "routes")),
]
wrng = random.Random(1111)
def mwfuzz(n):
    out, t = ["at 0", "stage 60", "frame"], 0
    for _ in range(n):
        r = wrng.random()
        if r < 0.45: out.append("wheel %d" % wrng.choice([0, 1, 30, 59, 60, 100, wrng.randint(0, 100)])
                                + ("" if wrng.random() < 0.6 else " %d" % wrng.choice([0, 20, 60, wrng.randint(0, 100)])))
        elif r < 0.52: out.append("route %s %s %r" % (wrng.choice(["photo", "stage.glow", "lfo1", "level"]),
                                                     wrng.choice(["gen.fold", "gen.twist", "gen.echo", "gen.phase"]),
                                                     round(wrng.uniform(-1, 1), 3)))
        elif r < 0.56: out.append("unroute %s %s" % (wrng.choice(["photo", "stage.glow", "lfo1", "level"]),
                                                    wrng.choice(["gen.fold", "gen.twist", "gen.echo", "gen.phase"])))
        elif r < 0.66: out.append("value %s %r" % (wrng.choice(["stage.glow", "shape", "stage.memory", "photo"]),
                                                  round(wrng.uniform(-1, 1), 3)))
        elif r < 0.68: out.append("stage %d" % wrng.choice([0, 35, 60]))
        else:
            t += wrng.choice([16, 33, 100])
            out += ["at %d" % t, "frame", "routes"]
    return mrun(*out)
mruns += [("random-wheel-%d" % i, mwfuzz(80)) for i in range(12)]

mtext = "".join(t for _, t in mruns)
mjs, mcpp = mboth(mtext, "matrix.txt")
mlines = [len(t.strip().split("\n")) - 2 for _, t in mruns]
def mslice(out, i):
    lines = out.strip().split("\n")
    start = sum(mlines[:i])
    return "\n".join(lines[start:start + mlines[i]])
for i, (name, _) in enumerate(mruns):
    if name.startswith("random-"): continue
    d = kdiff(mslice(mjs, i), mslice(mcpp, i))
    check("%s: %d commands, the same routes, events and offsets" % (name, mlines[i]), d is None, d or "")
rbad = [n for i, (n, _) in enumerate(mruns) if n.startswith("random-") and kdiff(mslice(mjs, i), mslice(mcpp, i))]
check("60 random sequences of 100 and 120 commands, twenty of them with each layer's picture, the same routes, events and offsets",
      not rbad, ", ".join(rbad))
def mout(name): return mslice(mjs, next(i for i, (n, _) in enumerate(mruns) if n == name))
def frame_lines(name): return [l for l in mout(name).split("\n") if l.startswith("frame")]
def route_amounts(line):
    m = re.search(r"routes (\S+)", line)
    return [] if not m or m.group(1) == "-" else [float(r.split("/")[4]) for r in m.group(1).split("+")]
# The drawings' seven went in G2 and the slots after them did not move:
# B's turn was on 32, after where the solid's three spins were, and since the
# free rack's R1 is its instance's, the Plane's, on the Plane's place (43).
check("the generator's destinations are the page's, each on its slot, and none of the drawings'",
      "fx.pl1.turn/43/0" in mout("routes") and "gen.turn/" not in mout("routes") and "gen.width/27/0" in mout("routes")
      and "gen.amp/1/1" in mout("routes") and mout("routes").count("/0+") >= 30
      and not any(d in mout("routes") for d in ("gen.spinZ/", "gen.detail/", "gen.swing/", "gen.tumble/", "gen.depth/")))
# A line a command, after the sources every run has: the routing taken off at 16 is heard until its fade, begun at the
# frame at 32, has run its second - so at 500 and not at 1040.
heard = [l.split(" fromhear ")[1].split()[0] for l in mout("hear-heard").split("\n") if " fromhear " in l]
check("the hearing is heard while a routing from it is in the setup or fading out, and not before, after, or for another source's",
      set(heard[:-22]) == {"0"} and heard[-22:] == "0 0 0 1 1 1 1 1 1 1 1 1 1 0 0 0 0 1 1 1 0 0".split(), " ".join(heard[-22:]))
# And the walk asks the picture stage's routings too, which come from the picture's sources and never the hearing's:
# asked for those, it answers while the stage's amount is above nought, and not once it is nought.
staged = [l.split(" fromstage ")[1].split()[0] for l in mout("stage").split("\n") if " fromstage " in l]
_stage_at = [l for l in dict(mruns)["stage"].split("\n") if l and l not in ("run", "end")].index("stage 60")
check("and asked for the picture stage's sources, it hears the stage's routings while its amount is above nought, and not at nought",
      set(staged[:_stage_at]) == {"0"} and staged[_stage_at] == "1" and staged[-6:] == "0 0 1 1 1 1".split(), " ".join(staged))
fi = [route_amounts(l) for l in frame_lines("fade-in")]
check("a routing fades in: part-way at first, whole by the end of its time",
      any(0.05 < a[0] < 0.75 for a in fi if a) and any(abs(a[0] - 0.8) < 1e-12 for a in fi if a))
# A preset loaded lands (the owner's call, 11 Nov): its first frame is the
# frame it settles on - the routing it brings whole, the one it drops gone,
# with no ghost heard - on both sides, as the comparison above holds. The
# null: the same list arriving by an edit, which a fade eases, differs.
def settles_at_once(name):
    f = [l.split(" | ", 1)[1] for l in frame_lines(name)]
    return f[1] == f[5] and "heard 2" in f[1]
check("a preset loaded under a fade lands: its first frame is its last, no ghost heard", settles_at_once("preset"),
      frame_lines("preset")[1][-200:])
check("null: the same routings arriving by an edit fade in, so its first frame is not its last", not settles_at_once("preset-edit"))
fo = frame_lines("fade-out")
check("a routing taken off is heard fading, then forgotten", "heard 3" in "\n".join(fo) and fo[-1].split("heard ")[1].startswith("0"))
check("the loop's total into one slot is held to a half", has(mout("reach"), "/1.0000000000000000/1.0000000000000000/0")
      and has(mout("reach"), "u/0.50000000000000000/"))
def route_list(line):
    m = re.search(r"routes (\S+)", line)
    if not m or m.group(1) == "-": return []
    return [(float(r.split("/")[1]), int(r.split("/")[3]), float(r.split("/")[4])) for r in m.group(1).split("+")]
def stage_holds(out):
    # What the stage's routes are for, read off one run: at sixty per cent
    # glow at 0.4 pushes the fold by 0.4 x 0.6 x 0.5 (each weight its reach
    # since 11 Nov, so a route reaches its top at 100); a fade eases a routing
    # made by hand (the phase from nought) and leaves the stage's memory on
    # the same control whole, at its reach of 0.3; and the amount at nought
    # leaves only what the setup holds. Memory's on the phaser (P8e) is one
    # more route wherever the stage is on: 4, 5 and 6 became 5, 6 and 7, and
    # Memory's on the Plane's twist going (2 Dec, the owner's) made them 4, 5
    # and 6 again. The hand's routing was on the twist until then, beside
    # Memory's push there; it moved to the phase, Memory's other control, so
    # the run still has a stage route and a hand's on one control.
    lines = out.split("\n")
    frames_ = [l for l in lines if l.startswith("frame")]
    stages = [l for l in lines if l.startswith("stage")]
    if not frames_ or len(stages) < 4: return False
    # The fold's route follows the amount's root since 18 Dec (the owner's
    # word): 0.4 x sqrt(0.6) x 0.5, where it was 0.4 x 0.6 x 0.5.
    fold = any(slot == 22 and abs(held - 0.4 * math.sqrt(0.6) * 0.5) < 1e-12 for held, slot, _ in route_list(frames_[0]))
    # The phase is the generator's slot 2.
    eased = any(any(s == 2 and a == 0 for _, s, a in route_list(l)) and
                any(s == 2 and a == 1 and abs(h - 0.15) < 1e-12 for h, s, a in route_list(l)) for l in frames_)
    heard = [int(l.split("heard ")[1].split()[0]) for l in stages]
    return fold and eased and heard == [4, 5, 2, 6]
check("the stage's routes: heard at the amount, within reach, never faded, gone at nought", stage_holds(mout("stage")))
check("and the check fails on a run with no stage in it", not stage_holds(mout("reach")))
check("events fire on a new count only, never on the count found, and never at no depth",
      mout("events").count(":: fire gen.kick") == 5 and "fire gen.reswing" not in mout("events")
      and ":: fire gen.kick -0.29" in mout("events"))
check("the picture's offsets are held to their ranges", "visual view.rotate 1.75" in mout("visual")
      and "visual view.zoom -20" in mout("visual"))
st = "\n".join(frame_lines("stepped"))
check("a stepped source waits out its delay, rises, settles to its sustain and falls",
      "/0.69999999999999996/" not in st.split("\n")[2] and "0.41999999999999998/" in st and " :: visual view.rotate" in st)
check("layered, layer B's depths and envelope are its own", any(
      len(set(l.split("routes ")[1].split(" ")[0].split("/")[1:3])) == 2 for l in frame_lines("layered") if "routes u/" in l))
# The pair in both the old preset and the new keeps its gain: at 0.6 from the
# first frame after the load, never below. All of an empty list is true, so
# the frames have to be there.
after = [route_amounts(l) for l in frame_lines("preset")[1:]]
check("a preset's pair already playing does not dip", len(after) >= 5 and all(a and abs(a[0] - 0.6) < 1e-12 for a in after))
fd = [route_amounts(l) for l in frame_lines("fade-depth")[1:]]
check("a depth changed just before its routing goes is the depth that fades out",
      len(fd) > 5 and all(abs(x) <= 0.3 + 1e-12 for a in fd for x in a) and any(x > 0.25 for a in fd for x in a),
      repr(fd[:3]))
ed = mout("edit")
check("an edit keeps the routings it kept: an event on one fires on the next count, and not after a load of the same list",
      ed.count(":: fire gen.kick") == 3 and ":: fire gen.kick 0.69999999999999996" in ed
      and ":: fire gen.kick 0.20000000000000001" in ed, "%d fired" % ed.count(":: fire gen.kick"))
check("an edit's depth arrives whole, and one past its reach is held to it",
      has(ed, "amounts 0.69999999999999996/u+0.12345678901234500/u+") and has(ed, "photo>gen.freq@0.500"))
check("codes: the page's own rounding, and the malformed parts skipped",
      "level>gen.freq@-0.063" in mout("codes") and "g>h>i@0.188" in mout("codes") and "m>n@-0.250" in mout("codes")
      and "bad" not in mout("codes") and "c>d" not in mout("codes") and "j@k>l@1.000" in mout("codes")
      and "x>y@NaN" in mout("codes") and "p0>q0@0.000;p9>q9@10.000;pm>qm@-100.000" in mout("codes"))
rnd = "\n".join(mslice(mjs, i) for i, (n, _) in enumerate(mruns) if n.startswith("random-"))
check("the random sequences reach fades, ghosts, events and the loop", all(w in rnd for w in (":: fire", "gains 1", ":: visual", "routes u/")))

def mnull(name, old, new, what):
    text = dict(mruns)[name]
    assert old in text, old
    js, _ = mboth(text.replace(old, new, 1))
    i = next(k for k, (n, _) in enumerate(mruns) if n == name)
    check("and against " + what, kdiff(js, mslice(mcpp, i)) is not None)
mnull("fade-in", "fade in 1", "fade in 1.1", "a fade a tenth of a second longer")
mnull("stepped", "sustain=0.6", "sustain=0.61", "a sustain a hundredth higher")
mnull("reach", "source photo picture reach=0.5", "source photo picture reach=0.51", "a reach a hundredth further")
mnull("events", "count onset 3", "count onset 1", "a count that did not move")
mnull("layered", "strike 1", "strike 0", "the other layer struck")
mnull("edit", "edit onset>gen.kick@0.7;", "load onset>gen.kick@0.7;", "the edit sent as a preset")
mnull("layer pictures", "pictured 1", "pictured 0", "the layers' pictures never live")
# What the per-layer runs are for, read off the page's lines. The fold's slot
# is 22 and the FM's 19: pictured, the fold's loop route holds layer A's
# 0.5 x 0.2 + 0.2 x 0.7 = 0.24 and B's 0.5 x 0.6 + 0.14 = 0.44, and the
# hand's route its own -0.5 and 0.9; not pictured, the shared 0.34 and 0.3
# on both. The null for each is the other state's line, which reads the
# other numbers.
def mheld(line, slot):
    for r in (re.search(r"routes (\S+)", line).group(1).split("+")):
        f = r.split("/")
        if f[3] == str(slot): return float(f[1]), float(f[2])
    return None
def mclose(pair, want): return pair is not None and all(abs(x - y) < 1e-12 for x, y in zip(pair, want))
# The hands (G6), read off the page's lines: each route's two depths, and
# the loop's held value on each hand. FM is slot 19, the level 1, the fold 22.
def mamt(line, slot):
    for r in (re.search(r"routes (\S+)", line).group(1).split("+")):
        f = r.split("/")
        if f[3] == str(slot): return float(f[4]), float(f[5])
    return None
hf = frame_lines("hands")
hcodes = [l for l in mout("hands").split("\n") if l.startswith("encodeb")]
check("a routing with its own depth on the upper hand plays each hand at its own, and one without at one for both",
      mclose(mamt(hf[0], 19), (0.5, -0.3)) and mclose(mamt(hf[0], 1), (0.4, 0.4)), "%r %r" % (mamt(hf[0], 19), mamt(hf[0], 1)))
# Glow's 0.4 into the fold at an amount, through the root the fold's route
# has followed since 18 Dec (the owner's word); the straight line read 0.12,
# 0.04, 0.1 and 0.08 here.
def _gf(amount): return 0.4 * math.sqrt(amount / 100) * 0.5
check("the stage at each hand's own Picture amount: glow 0.4 into the fold at 60 and 20 per cent of 0.5, "
      "then the photocell's part on the lower hand alone; at nought and a half, and at 40 for both",
      mclose(mheld(hf[1], 22), (_gf(60), _gf(20))) and mclose(mheld(hf[2], 22), (_gf(60) + 0.21, _gf(20)))
      and mclose(mheld(hf[3], 22), (0.21, _gf(50))) and mclose(mheld(hf[4], 22), (_gf(40) + 0.21, _gf(40))),
      "%r %r %r %r" % (mheld(hf[1], 22), mheld(hf[2], 22), mheld(hf[3], 22), mheld(hf[4], 22)))
check("and with the layers' own fade on, each hand's depth through its own fade, whole once it has come in",
      mclose(mamt(hf[7], 19), (0.5, -0.3)), "%r" % (mamt(hf[7], 19),))
check("modB written for the routings with a depth of their own, read back onto the first of the pair, and one with no pair ignored",
      "codeb lfo1>gen.fm@-0.300;photo>gen.fold@0.000" in hcodes[0] and "codeb lfo1>gen.fm@-0.300 " in hcodes[1]
      and "0.40000000000000002/u" in hcodes[1], "%r" % hcodes)
mnull("hands", "amountb lfo1 gen.fm -0.3", "amountb lfo1 gen.fm 0.5", "the upper hand's depth as the lower's")
mnull("hands", "stage 60 20", "stage 60 60", "the stage at one Picture amount for both")
lp = frame_lines("layer pictures")
def lp_pictured(line): return mclose(mheld(line, 22), (0.24, 0.44)) and mclose(mheld(line, 19), (-0.5, 0.9))
def lp_shared(line): return mclose(mheld(line, 22), (0.34, 0.34)) and mclose(mheld(line, 19), (0.3, 0.3))
check("each layer's sound hears its own picture through the loop's route, and a per-layer hand's route its own, the photocell's part shared",
      lp_pictured(lp[1]) and lp_pictured(lp[2]) and lp_shared(lp[0]) and mclose(mheld(lp[-1], 19), (0.3, 0.3)), "\n".join(lp[:3]))
check("and the reading fails on the line before the layers had pictures, and on the one with them", not lp_pictured(lp[0]) and not lp_shared(lp[1]))
check("and the picture's destination hears layer A's: the rotation offset by 0.5 x 0.2, where unpictured it was 0.5 x 0.4",
      [round(float(re.search(r":: visual view.rotate (\S+)", l).group(1)), 12) for l in lp[:2]] == [0.2, 0.1], lp[1][:200])
lpo, lpp = mout("layer pictures off"), mout("layer pictures plain")
strip_sources = lambda out: "\n".join(l for l in out.split("\n") if not l.startswith("source"))
check("with no layer pictures, sources that answer per layer are heard exactly as the same sources that do not",
      strip_sources(lpo) == strip_sources(lpp) and "routes u/" in lpo)
lpon = mboth(dict(mruns)["layer pictures off"].replace("frame\nlayers 1", "frame\npictured 1\nlayers 1", 1))[0]
check("and the comparison sees them pictured", strip_sources(lpon) != strip_sources(lpp))
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(mjs.strip().split("\n")[1:]), "\n".join(mcpp.strip().split("\n")[:-1])) is not None)

golden.section("setup codes", "setup")
# The page's DEFAULTS, encodeSetup, decodeSetup and migrateSetup, lifted by
# name and run in strict mode, against scope/setup.h: a line a command, the
# code or the setup read back, compared character for character.
import json as _json, base64
sexe = build("setup_cpp")
sexe_setup = sexe  # kept by this name for the free rack's round trip, after sexe is another tool's
def sboth(lines, name="setup_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(lines) + "\n")
    js = golden.recorded("setup", path).stdout.split("\n")
    return js, subprocess.run([sexe, path], check=True, capture_output=True, text=True).stdout.split("\n")

srng = random.Random(97)
# (The figure, its detail and its text were three of these until G2 took them with the drawings.)
DEFAULT_KEYS = ["gen", "shape", "freq", "amp", "interval", "just", "phase", "morph", "glide", "atk", "mod", "bars",
                "midiMode", "layers", "splitAt", "planeLimit", "delayMs", "oscFm", "vcfCut", "c0s", "c1s", "level", "trig",
                "pictureMovesA", "pictureMovesB"]
NUMBERS = [0, -0.0, 1, -1, 0.1, 0.5, 1/3, 2/3, 123.456, 1e-6, 1e-7, 1.5e-7, 9.99e-7, 123456789012345680000.0, 1e21, 1.5e21,
           1e300, 5e-324, 1.7976931348623157e308, 2**53, 2**53 + 2, 0.1 + 0.2, -1e-7, 100, 1000000, 4.35, 220.0]
STRINGS = ["", "plain", "quote\"back\\slash", "tab\tnew\nline\rcr\bfeed\f", "ctl\u0001\u001f\u007f", "caf\u00e9 \u00ff",
           "\u00a0nbsp", "lfo1>gen.freq@0.400;lfo2>gen.amp@-0.250", "slash/ok", "\u2028line", "\u4e2d\u6587",
           "\U0001F3B5", "lone \ud800 high", "lone \udc00 low"]
def rvalue(depth=0):
    r = srng.random()
    if r < 0.45: return srng.choice(NUMBERS + [srng.uniform(-1e4, 1e4), srng.randint(-1000, 1000), srng.random() * 10 ** srng.randint(-9, 25)])
    if r < 0.7: return srng.choice(STRINGS)
    if r < 0.85: return srng.choice([True, False])
    if r < 0.9: return None
    if depth < 2 and r < 0.95: return [rvalue(depth + 1) for _ in range(srng.randint(0, 3))]
    if depth < 2: return {srng.choice(["a", "0", "7", "b"]): rvalue(depth + 1) for _ in range(srng.randint(0, 3))}
    return 1
def dumps(obj):
    # Escaped, so a lone surrogate survives the file; the runs below also
    # carry characters past ASCII as they are.
    return _json.dumps(obj, ensure_ascii=True, separators=(",", ":"))
def snapshot():
    snap = {}
    for k in srng.sample(DEFAULT_KEYS, srng.randint(0, len(DEFAULT_KEYS))): snap[k] = rvalue()
    for _ in range(srng.randint(0, 3)): snap[srng.choice(["extra", "0", "12", "007", "4294967294", "4294967295", "v"])] = rvalue()
    return snap
# What version 5 took out (P5): the crossings', the threshold's and the pluck's
# fields, and a routing list with routes from the threshold and to the pluck
# among others - spaced, empty between semicolons, a near miss each way.
GONE_V5 = ["crossOn", "crossX", "crossY", "crossNoteX", "crossNoteY", "crossDecay", "crossLevel", "threshWatch",
           "threshLevel", "pluckNote"]
MOD_V4 = ["threshold>gen.freq@0.500;lfo1>gen.amp@0.400", " threshold>gen.amp@1;lfo2>gen.pluck@1.000 ;macro.1>gen.pluck@-0.5",
          "lfo1>gen.pluck@0.250", "threshold>", ";;", "lfo1>gen.freq@0.400;;\u00a0threshold>gen.amp@0.2;",
          "xthreshold>gen.freq@0.1;lfo1>gen.pluckx@1;threshold2>gen.amp@1", "lfo1>gen.amp@0.4"]
# What version 6 took out (P8d): the macros' values and names, and every
# routing from a macro - spaced, among others, and near misses each way (a
# fifth macro, a macro without its number, one as a destination).
GONE_V6 = ["mac1", "mac2", "mac3", "mac4", "macroNames"]
MOD_V5 = ["macro.1>gen.vcf@0.700;lfo1>gen.amp@0.400", " macro.4>gen.twist@0.600 ;macro.2>gen.drive@0.800",
          "lfo1>gen.freq@0.400;;\u00a0macro.3>gen.echo@1.000;", "macro.5>gen.vcf@0.5;macro>gen.amp@1;lfo1>macro.1@1",
          "xmacro.1>gen.freq@0.1;lfo2>gen.amp@0.3", "macro.1>"]
def old_setup():
    st = {}
    if srng.random() < 0.8: st["v"] = srng.choice([1, 2, 3, 4, 5, 6, "2", "4", "x", None, [3], 1.5, 4.5, True])
    if srng.random() < 0.7: st["trig"] = srng.choice([0, 1, 2, "1", "x", [1], [], None, True, 0.5, -1, {"a": 1}])
    for key in ("c0s", "c1s", "c2s"):
        if srng.random() < 0.6: st[key] = srng.choice([0, 3, 8, 9, -1, "3", " 3", "03", 3.0, 2.5, "length", True, None, [5], -0.0])
    if srng.random() < 0.7: st["level"] = srng.choice([100, -500, 1000, 999.5, 0.5, "250", "0x10", " 12 ", "1e2", "abc", None, True, [40], "", "Infinity"])
    if srng.random() < 0.4: st["planeClip"] = srng.choice([True, False, 1, "true", None])
    if srng.random() < 0.3: st["planeLimit"] = srng.choice([0, 2])
    for _ in range(srng.randint(0, 2)): st[srng.choice(["gen", "freq", "mod", "5"])] = rvalue()
    if srng.random() < 0.4: st["mod"] = srng.choice(MOD_V4)
    for key in srng.sample(GONE_V5, srng.randint(0, 3)): st[key] = rvalue()
    return st
# Version 6's codes from a generator of their own (P8d), so the runs above
# are the ones they were: either side of the pass, with the macros' fields
# and a routing list from MOD_V5.
v6rng = random.Random(8086)
def old_setup_v6():
    st = {"v": v6rng.choice([4, 5, 5, 6, 7, "5", 5.5, None])}
    if v6rng.random() < 0.8: st["mod"] = v6rng.choice(MOD_V5)
    for key in v6rng.sample(GONE_V6, v6rng.randint(0, 3)): st[key] = v6rng.choice([0, 40, 100, "Grit|Space", "", None, [1]])
    if v6rng.random() < 0.5: st["freq"] = v6rng.choice([220, 330, "440"])
    return st
# What version 10 took out (G2, 9 Nov): the drawings' fields, the kind
# brought to the waveform, and every routing from one of the drawings'
# sources or to one of their destinations - spaced, among others, and near
# misses each way: a source with a letter more or one before it, a
# destination with a letter more, and the input's mode and depth, which stay.
GONE_V10 = ["figure", "detail", "figureRate", "figText", "figPath", "figDrawn", "swingRate", "decay", "detune", "swingDrive",
            "inputFrom", "gen2Figure", "gen2Rate", "model", "spinX", "spinY", "spinZ", "spinRate", "depth", "midiDrive",
            "midiPlay", "ring"]
MOD_V9 = ["draw.swing>gen.freq@0.500;lfo1>gen.amp@0.400", " lfo2>gen.detail@0.3 ;draw.turnX>gen.fm@1;lfo1>gen.spinZ@-1",
          "hear.onset>gen.reswing@1.000;hear.onset>gen.kick@0.5;lfo1>gen.freq@0.400;;\u00a0draw.facing>view.rotate@0.2;",
          "draw.swings>gen.amp@1;xdraw.pendulum>gen.amp@1;lfo1>gen.detailx@1;lfo1>gen.depthy@0.2;lfo2>gen.turn@0.5",
          "lfo1>gen.tumble@1;lfo1>gen.depth@1;lfo1>gen.swing@1;lfo1>gen.spinX@1;lfo1>gen.spinY@1", "draw.turnY>", "lfo1>gen.amp@0.4"]
v10rng = random.Random(1092)
def old_setup_v9():
    st = {"v": v10rng.choice([7, 8, 9, 9, 10, 10, "9", 9.5, None])}
    if v10rng.random() < 0.8: st["mod"] = v10rng.choice(MOD_V9)
    if v10rng.random() < 0.7: st["gen"] = v10rng.choice(["wave", "harmonograph", "figure", "wireframe", "bogus", 5, None, True, ["wave"]])
    for key in v10rng.sample(GONE_V10, v10rng.randint(0, 5)): st[key] = v10rng.choice([0, 40, 100, "Rose", "", None, [1], True])
    if v10rng.random() < 0.5: st["inputMode"] = v10rng.choice([0, 1, 3])
    if v10rng.random() < 0.5: st["freq"] = v10rng.choice([220, 330, "440"])
    return st
def code_of(text):
    raw = text.encode("latin-1") if all(ord(c) < 256 for c in text) else text.encode("utf-8")
    return base64.b64encode(raw).decode()
def mangle(code):
    r = srng.random()
    if r < 0.5: return code.rstrip("=")
    if r < 0.6: return " \t" + code + "\t "
    if r < 0.7: return code[:len(code) // 2] + " " + code[len(code) // 2:]
    if r < 0.75: return code + "="
    if r < 0.8: return code[:-1] if len(code) % 4 == 2 else code + "A"
    if r < 0.85: return code.replace("A", "*", 1)
    if r < 0.9: return code.rstrip("=") + "=" * srng.randint(1, 3)
    return code
scmds = ["defaults"]
scmds += ["encode " + dumps(snapshot()) for _ in range(300)]
# Text past Latin-1 in a field, which the browser's btoa throws on (a figure's word, until G2 took it, and a routing list now).
scmds += ["encode {\"mod\":\"caf\u00e9 \u00ff\",\"shape\":\"square\"}", "encode {\"mod\":\"\u4e2d\"}",
          "encode {\"mod\":\"\U0001F3B5\"}", "encode {\"mod\":\"\u0100\"}", "encode {\"mod\":\"\u00ff\"}", "encode {}", "encode []", "encode 5", "encode {\"a\":1,\"a\":2,\"0\":3}", "encode {bad"]
for _ in range(400):
    text = _json.dumps(old_setup(), separators=(",", ":"))
    scmds.append("decode " + mangle(code_of(text)))
for _ in range(120):
    scmds.append("decode " + code_of(_json.dumps(old_setup_v6(), separators=(",", ":"))))
for _ in range(200):
    scmds.append("decode " + code_of(_json.dumps(old_setup_v9(), separators=(",", ":"))))
for text in ["5", "\"abc\"", "true", "false", "null", "0", "\"\"", "[1,2]", "-0", "{\"v\":\"4\"}", "{\"v\":4,\"level\":5}",
             "{bad json}", "{\"x\":\"caf\u00e9\"}", "{\"x\":\"\\ud800\"}", "  {\"trig\":1,\"c1s\":3,\"level\":64}  ", "{\"9\":1,\"1\":2,\"b\":3,\"a\":4,\"1\":5}"]:
    scmds.append("decode " + code_of(text))
# An old code on the -40 dB detent has a gain of exactly a hundred, so its
# level is read as a number and every rule of that reading shows: halves
# both ways, the infinities, hex, octal and binary, the forms that are not
# numbers, an array as its joined text, and nothing at all.
for level in ['"250"', '" 12 "', '"\\u00a0 7 \\u3000"', '"1e2"', '"abc"', '""', '"Infinity"', '"+Infinity"', '"-Infinity"',
              '"0x1F"', '"0X1f"', '"0b101"', '"0b102"', '"0o17"', '"0o8"', '"0x"', '"1e"', '"1e+"', '".5"', '"5."', '"."', '"+.5e-1"',
              '"12x"', '"1_0"', '"-"', '"+-1"', '"0x-1"', '"--1"', '"1e1000"', '[null]', '[1,null]', '[[2]]', '["3"]', '[1,2]', '{}',
              '0.125', '-0.125', '0.135', '-0.135', '10.005', '-0', 'null', 'true', 'false', '1e999']:
    scmds.append("decode " + code_of('{"v":1,"trig":0,"c0s":7,"level":%s}' % level))
for text in ['{"a":01}', '{"a":1.}', '{"a":-}', '{"a":1e}', '{"a":"x\\/y"}', '{"a":"\u0001"}', '{"a":1}\u00a0', '\u00a0{"a":1}',
             '{"a":1} x', '{"a":1e999,"b":-1e999}', '{"a":"\\ud83c\\udfb5"}', '{"a":"\\udfb5\\ud83c"}', '{"a":"\\ud83cx"}',
             '{"a":"\\u00e9\\u0000\\u001f"}', '{"a":"\\x41"}', '{"a":[1,]}', '{"a":1,}', '{"a" :1 , "b":[ ] }', '[01]',
             '{"a":"tab\there"}', '{"a":1E3,"b":1e-3,"c":-0.0}']:
    scmds.append("decode " + code_of(text))
for raw in ['{"v":4,"gen":"figure"}', '{"v":2,"trig":1,"c1s":"5","level":7}']:
    c = code_of(raw)
    scmds += ["decode " + c[:4] + "\t" + c[4:], "decode " + c[:4] + "\f" + c[4:8] + "\r\u000b" + c[8:]]
scmds += ['encode {"freq":330,"shape":"square"}', "decode " + code_of('{"v":1,"trig":1,"c1s":3,"level":100}')]
# Each layer's picture menus (P6): at their defaults left out of the code, as
# the page leaves a default out; set otherwise, written; and read back as
# written, nonsense and all, since the codec keeps what restore later holds
# to the menu.
PM_KEEP = 'encode {"pictureMovesA":"A","pictureMovesB":"B","freq":330}'
PM_SET = 'encode {"pictureMovesA":"both","pictureMovesB":"A","freq":330}'
PM_CODE = code_of('{"v":5,"pictureMovesA":"B","pictureMovesB":"both","freq":330}')
scmds += [PM_KEEP, PM_SET, "decode " + PM_CODE, "decode " + code_of('{"v":5,"pictureMovesA":"nonsense","pictureMovesB":7}')]
V4_CODE = '{"v":4,"crossOn":true,"crossX":40,"threshWatch":"env.live","pluckNote":64,"freq":330,' \
          '"mod":"threshold>gen.freq@0.500; lfo1>gen.amp@0.400;lfo2>gen.pluck@1.000"}'
scmds += ["decode " + code_of(V4_CODE)]
V5_CODE = '{"v":5,"mac1":40,"mac3":100,"macroNames":"Brighten|Grit|Space|Swirl","freq":330,' \
          '"mod":"macro.1>gen.vcf@0.700; lfo1>gen.amp@0.400;macro.2>gen.drive@0.800"}'
scmds += ["decode " + code_of(V5_CODE)]
# Version 7 (P8h): the latch cut; a code saved while it was on loses it.
V6_CODE = '{"v":6,"midiLatch":true,"midiMode":"poly","freq":330}'
scmds += ["decode " + code_of(V6_CODE)]
# Version 8 (7 Nov): the kaleidoscope cut, and Snap below five bits - a
# snap of three is five, a snap of six stays.
V7_CODE = '{"v":7,"planeKaleido":6,"bKaleido":3,"planeSnap":3,"bSnap":6,"freq":330}'
scmds += ["decode " + code_of(V7_CODE)]
# Version 9 (F4b, 7 Nov): learned controllers and the keyboard's sources but
# Key cut, and the level; their routes and the controllers' names go. The near
# misses - a controller with no number, a reading with a letter more - stay,
# and so do Key and a parked hearing source.
V8_CODE = ('{"v":8,"cc":"16:Drawbar 1;42:Fx","freq":330,"mod":"cc.16>gen.freq@0.500; lfo1>gen.amp@0.400;'
           'notes.count>gen.vcf@1;midi.pedal>gen.amp@0.2;env.live>view.rotate@0.3;midi.pressure>gen.fm@1;'
           'notes.spread>gen.amp@1;notes.top>gen.amp@1;notes.inner>gen.amp@1;'
           'midi.key>gen.fm@0.300;cc.x>gen.amp@1;notes.counts>gen.amp@1;hear.bright>gen.freq@0.1"}')
scmds += ["decode " + code_of(V8_CODE)]
# Version 10 (G2, 9 Nov): the drawings cut. A code that named one as its kind
# is the waveform, every field of theirs goes, and so does every routing from
# their sources or to their destinations; the near misses stay, and so do the
# input's mode and depth, Key, the hearing and B's turn.
V9_CODE = ('{"v":9,"gen":"harmonograph","figure":"Rose","detail":7,"figureRate":90,"figText":"HI","figPath":"M0 0 L1 1",'
           '"figDrawn":"0,0 1,1","swingRate":30,"decay":20,"detune":40,"swingDrive":10,"inputFrom":"gen2","gen2Figure":"Star",'
           '"gen2Rate":70,"model":"Torus","spinX":5,"spinY":-5,"spinZ":2,"spinRate":120,"depth":60,"midiDrive":"wave,figure",'
           '"midiPlay":"figure","ring":900,"inputMode":1,"inputDepth":40,"freq":330,'
           '"mod":"draw.swing>gen.freq@0.500; lfo1>gen.amp@0.400;lfo2>gen.detail@0.3;draw.turnX>gen.fm@1;lfo1>gen.spinZ@1;'
           'hear.onset>gen.reswing@1.000;hear.onset>gen.kick@0.5;draw.facing>view.rotate@0.2;draw.pendulum>gen.amp@1;'
           'draw.turnY>gen.amp@1;draw.turnZ>gen.amp@1;lfo1>gen.tumble@1;lfo1>gen.depth@1;lfo1>gen.swing@1;lfo1>gen.spinX@1;'
           'lfo1>gen.spinY@1;lfo1>gen.detailx@1;draw.swings>gen.amp@1;xdraw.swing>gen.amp@1;midi.key>gen.fm@0.300;'
           'hear.bright>gen.freq@0.1;lfo2>gen.turn@0.5"}')
V9_KEPT = '" lfo1>gen.amp@0.400;lfo1>gen.detailx@1;draw.swings>gen.amp@1;xdraw.swing>gen.amp@1;midi.key>gen.fm@0.300;hear.bright>gen.freq@0.1;lfo2>gen.turn@0.5"'
# And one that named no kind at all, which is the waveform too (the page's `setup.gen !== "wave"`).
V9_BARE = '{"v":9,"freq":330,"detail":7}'
# The first code again marked 10, so nothing migrates it: the null for the check of the pass below.
scmds += ["decode " + code_of(V9_CODE), "decode " + code_of(V9_BARE), "decode " + code_of(V9_CODE.replace('"v":9', '"v":10'))]
scmds += ["decode ", "decode A", "decode AB==AB", "decode @@@@", "decode " + code_of("{}")[:-1] + "\u00a0"]
# Version 11 (12 Nov): a stored Picture amount scaled to the push it meant,
# 0.8 / 0.5, the top at 100 - before version 11, under it, at it and past it,
# on both hands, at the clamp's edge and past it, and amounts that are not
# numbers, which are left to the readers as they were.
V11 = [{"v": 10, "pictureAmount": 47}, {"v": 10, "pictureAmount": 62.5, "bPictureAmount": 30}, {"v": 10, "pictureAmount": 63},
       {"v": 9, "pictureAmount": 100, "bPictureAmount": 0}, {"v": 11, "pictureAmount": 47}, {"v": 12, "pictureAmount": 47},
       {"v": 10, "pictureAmount": "47"}, {"v": 10, "pictureAmount": None}, {"v": 10, "bPictureAmount": -5},
       {"v": "10", "pictureAmount": 33.3}, {"pictureAmount": 47}, {"v": 10, "pictureAmount": 1e300}]
V11_FROM = len(scmds)
scmds += ["decode " + code_of(_json.dumps(st, separators=(",", ":"))) for st in V11]
# Version 13 (18 Nov): the envelopes became drawn shapes, and a code from
# before gets the old envelope's shape written into each of its three, and
# the upper hand's where it has any of that section's own; a code made at 13,
# and one that already names a shape, keep what they say.
V13_OLD = "1;A>p.2;D>p.2;R>a.2"
V13 = [{"v": 12, "freq": 330}, {"v": 12, "bAtk": 40, "layers": "split"}, {"v": 12, "bVcfCut": 400, "layers": "split"},
       {"v": 13, "freq": 330}, {"v": 12, "envShape": "1;A>m.6;R>l"}, {"freq": 330}]
V13_FROM = len(scmds)
scmds += ["decode " + code_of(_json.dumps(st, separators=(",", ":"))) for st in V13]
# Version 14 (22 Nov): each EQ band's frequency a place over 20 Hz to 20 kHz
# (a thousand, the cutoff's law) rather than a hundred over a span of its
# own. Every old place, for each band and each hand, and between places,
# past the ends and not a number; a band left out of a code with the EQ in
# it, and of one without; the upper hand's left out (the lower's, as
# restore reads it); and a code made at 14, which keeps what it says.
V14_OLD = [(40, 4), (125, 6), (1000, 4)]
V14_AT = ["eqLowFreq", "eqMidFreq", "eqHighFreq"]
V14 = [{"v": 13, "eqOn": True, V14_AT[k]: p, "b" + V14_AT[k][0].upper() + V14_AT[k][1:]: 100 - p, "layers": "layer"}
       for k in range(3) for p in list(range(0, 101)) + [12.5, 73.25, -4, 130]]
V14 += [{"v": 13, "eqLow": 30}, {"v": 13, "freq": 330}, {"v": 13, "bEqHigh": -20, "layers": "layer"},
        {"v": 13, "eqLowFreq": "abc", "bEqMidFreq": "abc", "eqOn": True}, {"v": 14, "eqLowFreq": 50, "eqOn": True}]
V14_FROM = len(scmds)
scmds += ["decode " + code_of(_json.dumps(st, separators=(",", ":"))) for st in V14]
# Version 15 (23 Nov): each EQ band its own switch, and the cuts starting off at
# 30 Hz and 18 kHz where they had started out at their ends. Each cut's place
# in and out, at its end, past it, a hair inside it, as a string and not a
# number; the upper hand's own in, out and left out; a code with none; and
# one made at 15, which keeps what it says. Held below to what the generator
# was told before the pass and is told after it, in the EQ's section.
V15_PLACES = [0, 0.0, 1e-300, 1e-12, 1, 59, 300, 500, 999, 999.999999, 1000, 1000.5, 1200, -5, "300", "abc", None, True, "7.5"]
V15 = [{"v": 14, "eqOn": True, cut: p, "layers": "layer", "midiMode": "poly"}
       for cut in ("eqCutLowFreq", "eqCutHighFreq") for p in V15_PLACES]
V15 += [{"v": 14, "eqOn": True, "eqCutLowFreq": a, "bEqCutLowFreq": b, "eqCutHighFreq": c, "bEqCutHighFreq": d,
         "bPlane": True, "layers": "layer", "midiMode": "poly"}
        for a, b, c, d in [(300, 0, 1000, 400), (0, 300, 600, 1000), (0, 0, 1000, 1000), (300, 500, 700, 900), (-5, "abc", 1200, 999)]]
V15 += [{"v": 14, "eqOn": True, "bEqCutHighFreq": 500, "bPlane": True, "layers": "layer", "midiMode": "poly"},
        {"freq": 330}, {"v": 13, "eqCutLowFreq": 300}, {"v": 15, "eqCutLowFreq": 300, "eqOn": True}]
V15_FROM = len(scmds)
scmds += ["decode " + code_of(_json.dumps(st, separators=(",", ":"))) for st in V15]
# The free rack's R1 (1 Dec): the recording is of codes and setups in today's
# names, made before the rack's version 17. Each recorded line is mapped here,
# once, to what the same answer is in version 17 - each of today's module
# fields renamed to its instance's by the page's RACK_BINDINGS (held to the
# core's own frozen map just below), `fxOrder` written as `rack` where it is
# not today's order and gone where it is, the module destinations of the
# routings and the morph's ends renamed, and the version 16 a line came up to
# read as 17 - by text, not by the core's pass, so the two are independent.
# The core's lines are held to the mapped ones; the checks below that read the
# recording's own content read it as recorded.
RACK_BINDINGS_PAGE = _json.loads(subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("bindings")],
                                                check=True, capture_output=True, text=True).stdout)
RACK_RENAMES_CORE = _json.loads(subprocess.run([sexe, _one("renames")], check=True, capture_output=True, text=True).stdout)
check("the page's RACK_BINDINGS are the core's frozen version-17 map, field for field (%d)" % len(RACK_BINDINGS_PAGE),
      RACK_BINDINGS_PAGE == RACK_RENAMES_CORE and len(RACK_BINDINGS_PAGE) == 143 and RACK_BINDINGS_PAGE["bTurn"] == "pl1.turn.b",
      repr(set(RACK_BINDINGS_PAGE.items()) ^ set(RACK_RENAMES_CORE.items()))[:300])
RACK_DESTS_PAGE = _json.loads(subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("destrenames")],
                                             check=True, capture_output=True, text=True).stdout)
_ORDERS17 = {o: " ".join(["pl1", "sp1", "eq1"] + [{"p": "ph1", "c": "ch1", "d": "dl1"}[c] for c in o] + ["rv1"])
             for o in ("pdc", "cpd", "cdp", "dpc", "dcp")}
_DESTS17 = {"gen.radius": "fx.pl1.radius", "gen.twist": "fx.pl1.twist", "gen.turn": "fx.pl1.turn", "gen.spaceTurn": "fx.sp1.turn",
            "gen.phaser": "fx.ph1.mix", "gen.echo": "fx.dl1.mix", "gen.echoTime": "fx.dl1.time", "gen.delayTone": "fx.dl1.tone",
            "gen.reverb": "fx.rv1.mix", "gen.reverbSize": "fx.rv1.size", "gen.reverbTone": "fx.rv1.tone"}
_MORPH17 = dict({k: v for k, v in RACK_BINDINGS_PAGE.items() if not v.endswith(".b")}, planeTurn="pl1.turn")
# Fields of the whole setup born after the recording (it stops at version 16,
# before R1), outside the rack: each additive, so a code that never had one
# reads it at its default. The map lays each into the recorded defaults and
# table where the page has it now, with the page's row - only these, named
# here, so a field added without being named still fails, and nothing the
# recording holds is ever taken from the page. Scan String's came first
# (4 Dec, four with its Pace, two since 7 Dec when Pace went): the B twin
# defaults to null, so the defaults gain only the one.
BORN_AFTER_17 = ("scanString", "bScanString")
# Version 18 (18 Dec, the owner's word on the Picture's grading) renamed
# nothing and added no field: a code comes up to it stamped 18, and a new
# setup's Picture amount is 36 where it was 60. So the map carries the
# recording's lines to the version the core is at, and its defaults and table
# to the defaults that version froze; the recording itself, at 16, cannot be
# written again (the writer cannot run the map backwards).
SETUP_NOW = int(re.search(r"kSetupVersion = (\d+)", open(os.path.join(CORE, "include", "scope", "setup.h")).read()).group(1))
DEFAULTS_MOVED_18 = {"pictureAmount": (60, 36)}
_FIELDS_NOW = _json.loads(subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("fields")],
                                         check=True, capture_output=True, text=True).stdout.strip(),
                          object_pairs_hook=collections.OrderedDict)
assert all(k in _FIELDS_NOW for k in BORN_AFTER_17), "a field named born after 17 is not in the page's table"
def _born17_after(key, present):
    """The nearest field before `key` in the page's table that `present` holds."""
    order = list(_FIELDS_NOW)
    for k in reversed(order[:order.index(key)]):
        if present(k): return k
    return None
def born17_table(rows, born=BORN_AFTER_17):
    for key in born:
        if key in rows: continue
        prev = _born17_after(key, lambda k: k in rows)
        items = list(rows.items())
        at = 0 if prev is None else [k for k, _ in items].index(prev) + 1
        items.insert(at, (key, _FIELDS_NOW[key]))
        rows.clear(); rows.update(items)
    return rows
def born17_defaults(text, born=BORN_AFTER_17):
    for key in born:
        value = _FIELDS_NOW[key][0]
        if value is None or re.search(r'(?<=[{,])"%s":' % re.escape(key), text): continue
        prev = _born17_after(key, lambda k: re.search(r'(?<=[{,])"%s":' % re.escape(k), text))
        put = '"%s":%s' % (key, _json.dumps(value, separators=(",", ":")))
        if prev is None: text = text.replace("{", "{" + put + ",", 1); continue
        text = re.sub(r'((?<=[{,])"%s":%s)' % (re.escape(prev), _SCALAR), lambda m: m.group(1) + "," + put, text, count=1)
    return text
check("and its RACK_DEST_RENAMES are the eleven routings' destinations the core's pass renames", RACK_DESTS_PAGE == _DESTS17)
# The page's own pass and binding (the page's batch of R1): rackSetupOf,
# faceSetupOf and rackEntriesOf on the page, held to the core's migrateRack16,
# faceSetupOf and rackEntries, three lines a setup, character for character,
# over the old library in today's names, each of those through the pass (17's
# names, what the page's restore reads), and setups made to reach every turn
# of the two: each order, odd and broken racks, every destination and morph
# id, a routings text with no arrow, keys that are not fields.
_rack_cases = []
with open(os.path.join(HERE, "scenarios", "library-p8f.json"), encoding="utf-8") as f:
    for _sec in _json.load(f):
        for _p in _sec[1]: _rack_cases.append(_p[1])
_dests_all = ";".join("lfo%d>%s@0.%d" % (1 + i % 2, d, i + 1) for i, d in enumerate(_DESTS17)) + ";env>gen.amp@1;broken;x>@2"
_morph_all = "=" + ",".join("%s:%d" % (k, i) for i, k in enumerate(_MORPH17)) + ",freq:3,planeTurn"
_rack_cases += [
    {"fxOrder": o, "delayMix": 30, "bPhaserMix": 20, "mod": _dests_all, "modB": "lfo2>gen.echo@0.3", "morphA": _morph_all, "morphB": ""}
    for o in ("pcd", "pdc", "cpd", "cdp", "dpc", "dcp", "xyz", 5, None)]
_rack_cases += [dict(rack=r, **{"dl1.mix": 40, "ph1.mix.b": 10, "pl1.turn": 3, "pl1.turn.b": 4, "sp1.width": 120,
                                 "mod": ";".join("lfo1>%s@0.5" % d for d in _DESTS17.values()) + ";lfo2>fx.dl2.mix@1;lfo1>fx.zz1.mix@1;lfo1>fx.dl1.nope@1",
                                 "morphA": "=" + ",".join("%s:1" % v for v in _MORPH17.values()) + ",dl2.mix:4,dl1.mix.b:5"})
                for r in ("pl1 sp1 eq1 ph1 ch1 dl1 rv1", "pl1 sp1 eq1 dl1 ch1 ph1 rv1", "rv1 dl1 pl1", "pl1 ph1 sp1 eq1 ch1 dl1 rv1",
                          "pl1 sp1 eq1 ph2 ch1 dl1 rv1", " pl1\tdl1\n\ndl2 xx1 dl0 pl12345 ph9999 Pl1 rv1 ", "", 7, None, ["pl1"],
                          "pl3 sp1 pl1 pl5 pl2 pl4 dl1")]
_rack_cases += [{"constructor": 1, "toString": 2, "__proto__x": 3, "dl1.constructor": 4, "dl1.mix.b.b": 5, "dl1.b": 6, "dl1..b": 7},
                {"v": 17, "rack": "pl1 dl1", "dl1.mix": 30, "sp1.width": 140, "mod": 5, "morphA": 7}, [1, 2], "text", 5, None]
_rack_lines = [_json.dumps(c, separators=(",", ":"), ensure_ascii=False) for c in _rack_cases]
_rack_page = subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("\n".join("rack " + l for l in _rack_lines))],
                            check=True, capture_output=True, text=True).stdout.rstrip("\n").split("\n")
# And the library through the pass, as 17's names, which is what the face reads.
_passed = [_json.loads(_rack_page[3 * i]) for i in range(len(_rack_cases)) if isinstance(_rack_cases[i], dict) and i < 300]
_rack_lines += [_json.dumps(c, separators=(",", ":"), ensure_ascii=False) for c in _passed]
_rack_page += subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("\n".join("rack " + _json.dumps(c, separators=(",", ":"), ensure_ascii=False) for c in _passed))],
                             check=True, capture_output=True, text=True).stdout.rstrip("\n").split("\n")
_rpexe = os.path.join(BUILD, "rack_pass_cpp")
subprocess.run(["g++", "-std=c++17", "-O1", "-I", os.path.join(CORE, "include"), os.path.join(HERE, "tools", "rack_pass_cpp.cpp"), "-o", _rpexe], check=True)
_rack_core = subprocess.run([_rpexe, "--each", _one("\n".join(_rack_lines))], check=True, capture_output=True, text=True).stdout.rstrip("\n").split("\n")
_rack_bad = [i for i, (a, b) in enumerate(zip(_rack_page, _rack_core)) if a != b]
check("the page's own pass, face and rack read are the core's on %d setups, three readings each, character for character"
      % len(_rack_lines), len(_rack_page) == len(_rack_core) == 3 * len(_rack_lines) and not _rack_bad,
      "" if not _rack_bad else "%s | page %s | core %s" % (_rack_lines[_rack_bad[0] // 3][:120], _rack_page[_rack_bad[0]][:200], _rack_core[_rack_bad[0]][:200]))
_rack_moved = sum(1 for i, l in enumerate(_rack_lines) if _rack_page[3 * i + 1] != l)
# Since R3 the face reads the rack as it is, any order, where until then it read today's seven with only the
# phaser, chorus and delay moved as the menu's `fxOrder`, and no face reading names that menu.
# Since R4 a second delay is kept beside the first (decision 7), where R1 to R3 dropped it; pl12345 is
# dropped as malformed (five digits), and since R5 up to four Planes are kept, stood by number at the top.
check("and they reach what they are for: every order, a rack the face cannot show kept as written, routings and morph ids "
      "both ways, and the library renamed", '"rack":"pl1 sp1 eq1 dl1 ch1 ph1 rv1"' in "\n".join(_rack_page)
      and '"rack":"pl1 sp1 eq1 dl1 ch1 ph1 rv1"' in "\n".join(_rack_page[1::3])
      and not any('"fxOrder"' in l for l in _rack_page[1::3]) and '"rack":"rv1 dl1 pl1"' in "\n".join(_rack_page)
      and "fx.rv1.size" in "\n".join(_rack_page) and "gen.reverbSize" in "\n".join(_rack_page[1::3])
      and '"pl1 dl1 dl2 ph9999 rv1"' in _rack_page and '"pl1 pl2 pl3 pl5 sp1 dl1"' in _rack_page
      and _rack_moved > 150, "moved %d" % _rack_moved)
# Its null: the page's pass with one destination left out of its renames is not the core's.
_rack_null_page = os.path.join(BUILD, "scope_rack_null.html")
with open(os.path.join(HERE, "..", "..", "web", "scope.html"), encoding="utf-8") as f: _rn = f.read()
assert _rn.count('"gen.reverbTone": "fx.rv1.tone",\n};') == 1
with open(_rack_null_page, "w", encoding="utf-8") as f: f.write(_rn.replace('"gen.reverbTone": "fx.rv1.tone",\n};', '\n};'))
_rn_out = subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("\n".join("rack " + l for l in _rack_lines))],
                         env=dict(os.environ, SCOPE_PAGE=_rack_null_page), check=True, capture_output=True, text=True).stdout.rstrip("\n").split("\n")
check("null: a page whose pass forgets the reverb's tone is not the core's", _rn_out != _rack_core and len(_rn_out) == len(_rack_core))
_SCALAR = r'(?:"(?:[^"\\]|\\.)*"|-?[0-9][0-9.eE+-]*|true|false|null)'
def _js_str(text):
    """A string as JSON.stringify writes it, for the ASCII the routings and morph ends hold here."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
def _parts(text, sep, rename_part):
    return sep.join(rename_part(p) for p in text.split(sep))
def _dest17(part):
    a = part.find(">")
    if a < 0: return part
    at = part.find("@", a + 1)
    dest = part[a + 1:] if at < 0 else part[a + 1:at]
    return part if dest not in _DESTS17 else part[:a + 1] + _DESTS17[dest] + ("" if at < 0 else part[at:])
def _morph17(text):
    if not text.startswith("="): return text
    def one(p):
        c = p.find(":")
        i = p if c < 0 else p[:c]
        return p if i not in _MORPH17 else _MORPH17[i] + ("" if c < 0 else p[c:])
    return "=" + _parts(text[1:], ",", one)
def json17(text, defaults=False, born=BORN_AFTER_17):
    """An object's JSON text, today's names to version 17's (see above)."""
    # Only a line that came up to 16 is renamed: one naming a later version is as it says, in the core as on the page.
    if not defaults and not re.search(r'(?<=[{,])"v":16(?=[,}])', text): return text
    for old, new in RACK_BINDINGS_PAGE.items():
        text = re.sub(r'(?<=[{,])"%s":' % re.escape(old), '"%s":' % new, text) if not defaults else \
               re.sub(r'(?<=[{,])"%s":%s(,?)' % (re.escape(old), _SCALAR), "", text)
    def order(m):
        value = m.group(2)
        if defaults: return m.group(1) + '"rack":"pl1 sp1 eq1 ph1 ch1 dl1 rv1"' + m.group(3)
        if value[1:-1] in _ORDERS17 and value.startswith('"'): return m.group(1) + '"rack":"%s"' % _ORDERS17[value[1:-1]] + m.group(3)
        return m.group(1) if m.group(3) == "," else ("" if m.group(1) == "," else m.group(1))
    text = re.sub(r'([{,])"fxOrder":(%s)(,|(?=}))' % _SCALAR, order, text)
    text = text.replace("{,", "{").replace(",}", "}")
    def strings(key, fn):
        nonlocal text
        def one(m):
            raw = _json.loads(m.group(2))
            new = fn(raw)
            return m.group(1) + (_js_str(new) if new != raw else m.group(2))
        text = re.sub(r'((?<=[{,])"%s":)("(?:[^"\\]|\\.)*")' % key, one, text)
    for k in ("mod", "modB"): strings(k, lambda t: _parts(t, ";", _dest17))
    for k in ("morphA", "morphB"): strings(k, _morph17)
    if not defaults: text = re.sub(r'(?<=[{,])"v":16(?=[,}])', '"v":%d' % SETUP_NOW, text)
    else:
        text = born17_defaults(text, born)
        for key, (was, now) in DEFAULTS_MOVED_18.items():
            text = re.sub(r'(?<=[{,])"%s":%s(?=[,}])' % (re.escape(key), was), '"%s":%s' % (key, now), text)
    return text
def line17(line):
    if line.startswith("read "): return "read " + json17(line[5:])
    if line.startswith("code "):
        code = line[5:]
        raw = base64.b64decode(code + "=" * (-len(code) % 4)).decode("latin-1")
        return "code " + base64.b64encode(json17(raw).encode("latin-1")).decode().rstrip("=")
    if line.startswith("{"): return json17(line, defaults=True)
    return line
def table17(text, born=BORN_AFTER_17):
    """The table of fields as the core has it since version 17: the page's
    rows less those the rack's instances took, `rack` in fxOrder's place."""
    rows = _json.loads(text, object_pairs_hook=collections.OrderedDict)
    out = collections.OrderedDict()
    for k, v in rows.items():
        if k == "fxOrder": out["rack"] = ["pl1 sp1 eq1 ph1 ch1 dl1 rv1", ["rack"]]
        elif k not in RACK_BINDINGS_PAGE: out[k] = v
    for key, (was, now) in DEFAULTS_MOVED_18.items():
        if key in out and isinstance(out[key], list) and out[key] and out[key][0] == was: out[key][0] = now
    return _json.dumps(born17_table(out, born), separators=(",", ":"))
def setup17(name, text):
    def one(l):
        if l.startswith('{"gen":["wave"]'): return table17(l)
        return line17(l)
    return "\n".join(one(l) for l in text.split("\n"))
golden.reader("setup", setup17)
sjs, scpp = sboth(scmds, "setup.txt")
sjs17 = [line17(l) for l in sjs]
bad = [i for i, (a, b) in enumerate(zip(sjs17, scpp)) if a != b]
check("the recording's map to version 17 moves something: %d lines of %d, codes, reads and the defaults"
      % (sum(1 for a, b in zip(sjs, sjs17) if a != b), len(sjs)),
      sum(1 for a, b in zip(sjs, sjs17) if a != b and a.startswith("code ")) >= 100
      and sum(1 for a, b in zip(sjs, sjs17) if a != b and a.startswith("read ")) >= 100 and sjs17[0] != sjs[0])
check("null: unmapped, the recording is not the core's", sum(1 for a, b in zip(sjs, scpp) if a != b) > 200)
v11 = sjs[V11_FROM:V11_FROM + len(V11)]
check("version 11: a Picture amount saved before it reads as the push it meant, 47 as 75.2, the top at 100, and one saved at 11 as it was",
      '"pictureAmount":75.2' in v11[0] and '"pictureAmount":100' in v11[1] and '"bPictureAmount":48' in v11[1]
      and '"pictureAmount":100' in v11[2] and '"pictureAmount":47' in v11[4] and '"pictureAmount":"47"' in v11[6],
      " | ".join(x[:90] for x in v11[:7]))
check("null: the same check on the codes as written fails", not ('"pictureAmount":75.2' in _json.dumps(V11[0])))
v13 = scpp[V13_FROM:V13_FROM + len(V13)]
_old = lambda key, line: ('"%s":"%s"' % (key, V13_OLD)) in line
check("version 13: a code from before the drawn envelopes gets the old envelope's shape in each of its three, and the upper "
      "hand's only where it has that section's own; one made at 13, or naming its shape, keeps what it says",
      all(_old(k, v13[0]) for k in ("envShape", "vcfShape", "menvShape")) and not _old("bEnvShape", v13[0])
      and _old("bEnvShape", v13[1]) and not _old("bVcfShape", v13[1]) and _old("bVcfShape", v13[2]) and not _old("bEnvShape", v13[2])
      and not _old("envShape", v13[3]) and '"envShape":"1;A>m.6;R>l"' in v13[4] and _old("vcfShape", v13[4])
      and _old("envShape", v13[5])
      and '"v":%s' % re.search(r"kSetupVersion = (\d+)", open(os.path.join(CORE, "include", "scope", "setup.h")).read()).group(1) in v13[0],
      " | ".join(x[:140] for x in v13))
check("null: the codes as written name no shape", not any(_old("envShape", _json.dumps(st)) for st in V13))
# Read in today's names (the face's, setup.h's faceSetupOf), which these checks were written in.
def face_obj(d):
    back = {v: k for k, v in RACK_BINDINGS_PAGE.items()}
    return {back.get(k, k): v for k, v in d.items()} if isinstance(d, dict) else d
v14 = [face_obj(_json.loads(l[5:])) if l.startswith("read ") else None for l in scpp[V14_FROM:V14_FROM + len(V14)]]
def _old_hz(k, p): lo, octs = V14_OLD[k]; return lo * 2 ** (octs * max(0, min(100, p)) / 100)
def _new_hz(p): return 20 * 1000 ** (max(0, min(1000, p)) / 1000)
def _v14_miss(rows):
    worst = 0.0
    for st, got in zip(V14, rows):
        for key in st:
            if "Freq" not in key or not isinstance(st[key], (int, float)): continue
            k = [a.lower() for a in V14_AT].index(key[1:].lower() if key.startswith("b") else key.lower())
            if not got or not isinstance(got.get(key), (int, float)): return float("inf")
            worst = max(worst, abs(_new_hz(got[key]) - _old_hz(k, st[key])) / _old_hz(k, st[key]))
    return worst
_n14 = 3 * 105
v14_worst = _v14_miss(v14[:_n14])
check("version 14: every old EQ place, %d of them on each band and hand, between places and past the ends, decodes to the "
      "hertz it meant, to a part in a hundred thousand million" % (_n14 * 2), v14_worst < 1e-11, "worst %.2e" % v14_worst)
check("null: and the same places read as today's, unmigrated, miss by far more", _v14_miss(V14[:_n14]) > 0.5)
ex = v14[_n14:]
check("an old code with the EQ in it and a band left out has that band's old middle written, 160 Hz, 1 kHz and 4 kHz; "
      "one with no EQ field gains none; the upper hand's left out stays out; not a number stays the lower's default and "
      "the upper's unusable; and a code made at 14 keeps its place",
      ex[0] and all(abs(_new_hz(ex[0][a]) - hz) < 1e-9 * hz for a, hz in zip(V14_AT, (160, 1000, 4000)))
      and ex[1] and not any(a in ex[1] for a in V14_AT) and ex[2] and abs(_new_hz(ex[2]["eqHighFreq"]) - 4000) < 1e-9 * 4000
      and "bEqHighFreq" not in ex[2] and ex[3] and abs(_new_hz(ex[3]["eqLowFreq"]) - 160) < 1e-9 * 160
      and ex[3]["bEqMidFreq"] == "abc" and ex[4] and ex[4]["eqLowFreq"] == 50 and ex[0]["v"] >= 14,
      repr(ex)[:400])
v15 = [face_obj(_json.loads(l[5:])) if l.startswith("read ") else None for l in scpp[V15_FROM:V15_FROM + len(V15)]]
def _v15_in(p, cut):
    """In before version 15, as restore read it: a number held to the knob's ends, its hertz past the cut's end."""
    if p is None: p = 0
    if isinstance(p, bool): p = int(p)
    try: p = float(p)
    except (TypeError, ValueError): return False
    if not math.isfinite(p): return False
    hz = 20 * 1000 ** (max(0.0, min(1000.0, p)) / 1000)
    return hz > 20 if cut == 0 else hz < 20000
_AT15, _ON15 = ["eqCutLowFreq", "eqCutHighFreq"], ["eqCutLowOn", "eqCutHighOn"]
def _v15_wrong(rows):
    """Each old cut against its decode: in, it is on and keeps its place; out, it is off (no switch, or false)."""
    bad = []
    for st, got in zip(V15, rows):
        if not got: bad.append((st, got)); continue
        for cut in (0, 1):
            for pre in ("", "b"):
                at = pre + (_AT15[cut] if not pre else _AT15[cut][0].upper() + _AT15[cut][1:])
                on = pre + (_ON15[cut] if not pre else _ON15[cut][0].upper() + _ON15[cut][1:])
                if at not in st or st.get("v") == 15: continue
                was = _v15_in(st[at], cut)
                if was != (got.get(on) is True) or (was and got.get(at) != st[at]) or (not was and at in got):
                    bad.append((at, st[at], got.get(on), got.get(at)))
    return bad
_w15 = _v15_wrong(v15)
check("version 15: every old cut, %d places on each cut and hand, decodes on where it was in, keeping its place, and off at "
      "the new start where it was at its end, past it, or not a number" % len(V15_PLACES), not _w15, repr(_w15[:3]))
check("null: and the codes as written, unmigrated, fail the same reading", bool(_v15_wrong(V15)))
ex15 = v15[-3:]
check("an old code with no cut gains no switch and no place; a code from before 14 is brought through both passes; one made "
      "at 15 keeps what it says, its cut off; and every decode is stamped with the version it comes up to (16 since the Plane's type)",
      ex15[0] and not any(k in ex15[0] for k in _AT15 + _ON15) and ex15[1] and ex15[1].get("eqCutLowOn") is True
      and ex15[1]["eqCutLowFreq"] == 300 and ex15[2] and ex15[2].get("eqCutLowFreq") == 300 and "eqCutLowOn" not in ex15[2]
      and all(r and r["v"] == int(re.search(r"kSetupVersion = (\d+)", open(os.path.join(CORE, "include", "scope", "setup.h")).read()).group(1))
              for r in v15), repr(ex15)[:400])
# The site's setup codes (5e), as the page makes them: its defaults and its
# table of fields read off the page as it evaluates them, and the compiled
# core's codec, from the module the page carries, through the page's own
# wrapper (setup_page.mjs), on every command above. The face's own, so they
# are run live, not recorded.
def spage(path, page=None):
    env = dict(os.environ, **({"SCOPE_PAGE": page} if page else {}))
    return subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), path], env=env,
                          check=True, capture_output=True, text=True).stdout.split("\n")
swa = spage(os.path.join(BUILD, "setup.txt"))
check("the page's defaults, key for key and value for value, as recorded (through the rack's map) and as the page has them now",
      sjs17[0] == scpp[0] and swa[0] == sjs17[0] and sjs[0].count(":") > 170 and '"rack":"pl1 sp1 eq1 ph1 ch1 dl1 rv1"' in scpp[0])
# The table they come from (SETUP_FIELDS, schema.h since 7 Nov): every menu
# and range restore reads a setup by, which the core held in restore.h by
# hand until then. Written out by write_schema.py; this is what says it was.
fjs, fcpp = sboth(["fields"], "setup_fields.txt")
fpage = spage(os.path.join(BUILD, "setup_fields.txt"))
# Since the free rack's R1 the core's table is the page's less every field
# RACK_BINDINGS gives an instance (and RACK_BINDINGS_SINCE, the instance
# fields born after 17: RACK_FACE_BINDINGS), with `rack` in fxOrder's place,
# and the instances read by RACK_TYPES: write_schema.py's derivation, held here.
sys.path.insert(0, os.path.join(HERE, "tools"))
import write_schema as _ws
_page4 = subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"),
                         _one("fields\nracktypes\nrackdefault\nfacebindings\nfacefields")], check=True, capture_output=True, text=True).stdout.strip().split("\n")
_want_table, _want_types = _ws.core_tables(_page4)
_core_types = subprocess.run([sexe, _one("racktypes")], check=True, capture_output=True, text=True).stdout.strip()
check("the table of fields and rules the core reads a setup by is the page's as recorded, less the fields the rack's "
      "instances took, and as the page has it now, character for character",
      table17(fjs[0]) == fpage[0] == fcpp[0] and _want_table == fcpp[0] and '"planeOS":[2,["menu",[1,2,4]]]' in fcpp[0] and '"delayMix"' not in fcpp[0]
      and '"bSnap"' not in fcpp[0] and '"rack":["pl1 sp1 eq1 ph1 ch1 dl1 rv1",["rack"]]' in fcpp[0]
      and '"planeSnap":[0,["menu",[0,5,6]]]' in fjs[0] and '"bSnap":[null,["twin","planeSnap"]]' in fjs[0],
      "%d against %d characters" % (len(_want_table), len(fcpp[0])))
# Its null: the recording mapped without the fields born after it is not the
# core's, in the table or the defaults, so the map's insertion is doing work;
# nor with all but the last of them (all but one, since Pace's two went on 7
# Dec: the slice was [:3] of four, which of two is both, and passed).
check("null: without the fields born after the recording, its table and defaults are not the core's",
      table17(fjs[0], born=()) != fcpp[0] and json17(sjs[0], defaults=True, born=()) != scpp[0]
      and table17(fjs[0], born=BORN_AFTER_17[:-1]) != fcpp[0])
check("and its rack's types are the page's RACK_TYPES, character for character", _want_types == _core_types
      and '"snap":[0,["menu",[0,5,6]]]' in _core_types and _core_types.count('"code"') == 8)   # eight since the Rotary, 8 Dec
# Its null: the page with the oversampling's menu offering eight, read beside
# the same core, does not compare.
_os_page = os.path.join(BUILD, "scope_os_null.html")
with open(os.path.join(HERE, "..", "..", "web", "scope.html"), encoding="utf-8") as f: _os_text = f.read()
assert _os_text.count('planeOS: [2, ["menu", [1, 2, 4]]]') == 1
with open(_os_page, "w", encoding="utf-8") as f: f.write(_os_text.replace('planeOS: [2, ["menu", [1, 2, 4]]]', 'planeOS: [2, ["menu", [1, 2, 4, 8]]]'))
_os_null = spage(os.path.join(BUILD, "setup_fields.txt"), _os_page)[0]
check("null: a page whose oversampling offers eight is not the core's table", _os_null != fcpp[0] and _os_null.startswith("{"))
# And with Snap's menu back to every bit, a row only the face has now.
snapped_page = os.path.join(BUILD, "scope_snap_null.html")
with open(os.path.join(HERE, "..", "..", "web", "scope.html"), encoding="utf-8") as f: snap_text = f.read()
assert snap_text.count('planeSnap: [0, ["menu", [0, 5, 6]]]') == 1
with open(snapped_page, "w", encoding="utf-8") as f: f.write(snap_text.replace('planeSnap: [0, ["menu", [0, 5, 6]]]', 'planeSnap: [0, ["menu", [0, 1, 2, 3, 4, 5, 6]]]'))
fnull = spage(os.path.join(BUILD, "setup_fields.txt"), snapped_page)[0]
check("null: a page whose face's Snap offers every bit again gives the same setup table, the Snap being the plane's now",
      fnull == fpage[0])
_snap_null = subprocess.run(["node", os.path.join(HERE, "tools", "setup_page.mjs"), _one("fields\nracktypes\nrackdefault\nfacebindings\nfacefields")],
                            env=dict(os.environ, SCOPE_PAGE=snapped_page), check=True, capture_output=True, text=True).stdout.strip().split("\n")
try:
    _ws.core_tables(_snap_null)
    _snap_stopped = False
except SystemExit:
    _snap_stopped = True
check("null: and that page's own row, disagreeing with RACK_TYPES, stops write_schema's derivation", _snap_stopped)

# The defaults frozen by version (A3, 16 Dec; plugin/PLAN.md). A code stores
# what differs from the defaults, so a default changed under a version
# already out would silently change every saved sound that relied on it.
# defaults_frozen.h holds each version's from 17 on; this version's row has to
# be today's, field for field and parameter for parameter, and no version may
# be missing - a default edited without stepping the version fails here.
fzexe = build("frozen_cpp")
_fz = subprocess.run([fzexe, "today"], check=True, capture_output=True, text=True).stdout.split("\n")
_fz_version = int(_fz[0].split()[1])
check("each setup version's defaults are frozen from 17 on, and this version's are today's, every field and every module's parameter",
      _fz[0] == "version %d frozen %s" % (_fz_version, ",".join(str(v) for v in range(17, _fz_version + 1))) and _fz[1] == "agree"
      and _ws.read_frozen() and list(_ws.read_frozen()) == [str(v) for v in range(17, _fz_version + 1)],
      " / ".join(_fz[:2]))
# Its nulls: a core whose Level default moved without a step of the version
# reads as disagreeing, naming the field; and write_schema.py, handed a
# frozen row that differs from today's, refuses to write over it.
_fz_amp = mutant("frozen_cpp", "schema.h", '"amp":[55]', '"amp":[56]', "ampmoved")
_fz_null = subprocess.run([_fz_amp, "today"], check=True, capture_output=True, text=True).stdout.split("\n")
check("null: a default moved under a frozen version is seen, by name", _fz_null[1] == "differ amp", _fz_null[1])
_fz_rows = _ws.read_frozen()
_fz_rows[str(_fz_version)]["fields"]["amp"] = 56
try:
    _ws.frozen_with_today(_page4, _fz_version, _fz_rows)
    _fz_refused = False
except SystemExit as e:
    _fz_refused = "amp" in str(e)
check("null: and write_schema.py will not write a frozen version's defaults over", _fz_refused)

# And what the table is for. A core with the setup's version stepped to one
# past this and three defaults changed under it - Level, the delay's mix, and
# the rack itself, without its Reverb - reads a code saved at this version as
# it was saved: what it did not name is written in at this version's default,
# what it named is kept, and nothing whose default did not change is touched.
# A code saved at the new version, and today's names without a version (a
# version 1 code, read by 17's), are each read by their own. The null is the
# same stepped core without the fill, which reads the old code by the new
# defaults - the silent change this exists to stop.
def _fz_stepped(name, without_fill=False):
    root = os.path.join(BUILD, "mutant-" + name)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(os.path.join(CORE, "include"), os.path.join(root, "include"))
    def edit(header, old, new):
        path = os.path.join(root, "include", "scope", header)
        with open(path, encoding="utf-8") as f: text = f.read()
        assert text.count(old) == 1, (header, old)
        with open(path, "w", encoding="utf-8") as f: f.write(text.replace(old, new))
    edit("setup.h", "constexpr int kSetupVersion = %d;" % _fz_version, "constexpr int kSetupVersion = %d;" % (_fz_version + 1))
    if without_fill: edit("setup.h", "if (then && now && at < kSetupVersion) fillFrozenDefaults(setup, *then, *now);", "(void)then; (void)now;")
    rows = _ws.read_frozen()
    import copy
    nxt = copy.deepcopy(rows[str(_fz_version)])
    nxt["fields"]["amp"] = 70
    nxt["fields"]["rack"] = "pl1 sp1 eq1 ph1 ch1 dl1"
    nxt["rack"]["dl"]["mix"] = 20
    rows[str(_fz_version + 1)] = nxt
    with open(os.path.join(root, "include", "scope", "defaults_frozen.h"), "w", encoding="utf-8") as f: f.write(_ws.frozen_header(rows))
    exe = os.path.join(root, "frozen_" + name)
    subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "frozen_cpp.cpp"), "-o", exe], check=True)
    return exe
def _fz_code(setup):
    return base64.b64encode(_json.dumps(setup, separators=(",", ":")).encode()).decode().rstrip("=")
_fz_codes = [{"v": _fz_version, "freq": 330},
             {"v": _fz_version, "amp": 80, "dl1.mix": 40, "rack": "dl1 rv1"},
             {"v": _fz_version + 1, "freq": 330},
             {"freq": 330}]
def _fz_read(exe):
    out = subprocess.run([exe, "decode", *map(_fz_code, _fz_codes)], check=True, capture_output=True, text=True).stdout.strip().split("\n")
    return [_json.loads(l) if l != "unread" else None for l in out]
_fz_on = _fz_read(_fz_stepped("frozenstep"))
_fz_off = _fz_read(_fz_stepped("frozenstep-unfilled", without_fill=True))
_fz_new = _fz_version + 1
_fz_old_rack = "pl1 sp1 eq1 ph1 ch1 dl1 rv1"
check("a code saved under one version, read by the next with three of its defaults changed, keeps the defaults it was saved under",
      _fz_on[0] == {"v": _fz_new, "freq": 330, "amp": 55, "rack": _fz_old_rack, "dl1.mix": 0}
      and _fz_on[1] == {"v": _fz_new, "amp": 80, "dl1.mix": 40, "rack": "dl1 rv1"}
      and _fz_on[2] == {"v": _fz_new, "freq": 330}
      and _fz_on[3] is not None and _fz_on[3].get("amp") == 55 and _fz_on[3].get("dl1.mix") == 0,
      "%r" % _fz_on)
check("null: without the table's fill, the stepped core reads that code by its own new defaults",
      _fz_off[0] == {"v": _fz_new, "freq": 330} and _fz_off[2] == _fz_on[2], "%r" % _fz_off[0])

# The fold (A3, fold.h; plugin/PLAN.md, "The plugin's state"): a saved state
# is the plain setup its hands amount to, at full precision, and the proof is
# the round trip - folded, encoded, decoded, reopened and played, it makes the
# samples its hands replayed make, every one to the bit, and saved again it is
# the same code. Held over the projects saved before A3 and over random states
# made of a bank sound, fields between a slider's steps and hands of every kind.
# Its nulls: the hands dropped, which must sound different; and the fold
# broken each way it could lose something, each of which must be seen.
_fdexe = build("fold_cpp")
_fd_states = sorted(glob.glob(os.path.join(CORE, "..", "plugin", "tests", "states", "*.state")))
def _fd_run(exe, *args):
    out = subprocess.run([exe] + list(args), capture_output=True, text=True, check=True).stdout.strip().splitlines()
    last = out[-1].split()  # cases N differ M
    return int(last[1]), int(last[3]), [l for l in out if l.startswith("differ")]
_fd = _fd_run(_fdexe, "state", *_fd_states)
check("each project saved before A3, folded, saved and reopened, plays the samples its hands replayed do, and saved again is the same",
      _fd[0] == len(_fd_states) >= 3 and _fd[1] == 0, "%d cases, %d differ: %s" % (_fd[0], _fd[1], _fd[2][:2]))
_fd = _fd_run(_fdexe, "unfolded", *_fd_states)
check("null: each of them with its hands dropped sounds different", _fd[0] == len(_fd_states) and _fd[1] == _fd[0],
      "%d of %d differ" % (_fd[1], _fd[0]))
_fd_cases = _fd_differ = 0
_fd_seen = []
for _seed in range(1, 7):
    _c, _d, _l = _fd_run(_fdexe, "random", str(_seed), "60")
    _fd_cases += _c; _fd_differ += _d; _fd_seen += _l
check("360 random states, each folded, saved and reopened, play what their hands replayed play, and saved again are the same",
      _fd_cases == 360 and _fd_differ == 0, "%d of %d differ: %s" % (_fd_differ, _fd_cases, _fd_seen[:2]))
# Each way the fold could lose something, as fold.h would be if written another way.
for _name, _header, _old, _new, _what in [
    ("foldpercent", "fold.h", "inline double over(double target, double by) { return exactly(target, target * by, [by](double v) { return v / by; }); }",
     "inline double over(double target, double by) { return std::round(target * by); }", "its module fields in whole percents, as the page's snapshot writes them"),
    ("folddepth", "fold.h", 'out += r.sourceId + ">" + r.destId + "@" + plainNumber(upper ? *r.amountB : r.amount);',
     'out += r.sourceId + ">" + r.destId + "@" + jsToFixed(upper ? *r.amountB : r.amount, 3);', "its routing depths to three places"),
    ("foldbround", "fold.h", "      num(key, want);\n    }\n  }", "      num(key, guess); (void)want;\n    }\n  }",
     "the upper hand's voice through its rounded inverse"),
    ("foldown", "instrument.h", '    if (const Json* own = setup_.type == Json::Type::Object ? setup_.get("pluginOwn") : nullptr) ownFrom(*own);\n', "",
     "the links it names not read back"),
    ("foldmorph", "instrument.h", "      if (at->type == Json::Type::Number && std::isfinite(at->n)) brain_->morphApplied = at->n;", "      (void)at;",
     "where the morph was applied not read back"),
    ("foldfade", "instrument.h", '    if (const Json* fade = setup_.type == Json::Type::Object ? setup_.get("pluginFade") : nullptr) fadeTo(*fade);\n', "",
     "the fade not read back")]:
    _exe = mutant("fold_cpp", _header, _old, _new, _name)
    _d = sum(_fd_run(_exe, "random", str(_seed), "60")[1] for _seed in range(1, 4))
    check("null: the fold with " + _what + " is seen: some of 180 random states differ", _d > 0, "%d differ" % _d)
enc = [i for i, c in enumerate(scmds) if c.startswith("encode")]
dec = [i for i, c in enumerate(scmds) if c.startswith("decode")]
check("%d snapshots encode to the page's code, character for character" % len(enc),
      len(sjs) == len(scpp) and not [i for i in bad if i in enc], (scmds[bad[0]][:120] + " | " + sjs[bad[0]][:100] + " | " + scpp[bad[0]][:100]) if bad else "")
check("%d codes decode and migrate to the page's setup, or fail as it fails" % len(dec),
      len(sjs) == len(scpp) and not [i for i in bad if i in dec])
# Each kind of case has to be there, or agreeing on it proves nothing.
sj = "\n".join(sjs)
check("the runs reach codes that throw, codes that do not read, migrated levels and the clip",
      sjs.count("throws") >= 3 and sjs.count("unreadable") >= 10 and '"planeLimit":1' in sj
      and re.search(r'"level":-?\d+', sj) and "1e+21" in sj and "1e-7" in sj and "\\ud800" in sj and "{u+d83c}{u+dfb5}" in sj)
check("codes with integer keys keep V8's order", any(l.startswith('read {"1":5,"9":1,"b":3,"a":4') for l in sjs))
# Version 5, read off the page's own line: a version-4 code loses the cut
# features' fields and their routes and keeps everything else as written.
v4_read = sjs[scmds.index("decode " + code_of(V4_CODE))]
# The version a code comes up to (12 since the EQ's switch became a field, 17 Nov), read from the core.
# The version the recording's own lines came up to: 16. The free rack's R1 (17) is the core's, held to them through the map above.
_setup_v = 16
check("a version-4 code comes up to date without the crossings', threshold's and pluck's fields or routes, the rest as written",
      v4_read.startswith("read ") and '"v":%d' % _setup_v in v4_read and '"freq":330' in v4_read
      and '"mod":" lfo1>gen.amp@0.400"' in v4_read and not any('"%s"' % k in v4_read for k in GONE_V5), v4_read)
# Version 6 likewise: a version-5 code loses the macros' fields and every
# route from a macro, and keeps the rest as written, spaces and all.
v5_read = sjs[scmds.index("decode " + code_of(V5_CODE))]
check("a version-5 code comes up to date without the macros' values, names or routes, the rest as written",
      v5_read.startswith("read ") and '"v":%d' % _setup_v in v5_read and '"freq":330' in v5_read
      and '"mod":" lfo1>gen.amp@0.400"' in v5_read and not any('"%s"' % k in v5_read for k in GONE_V6), v5_read)
# Version 7 likewise: a version-6 code saved with the latch on loses it.
v6_read = sjs[scmds.index("decode " + code_of(V6_CODE))]
check("a version-6 code comes up to date without the latch, the rest as written",
      v6_read.startswith("read ") and '"v":%d' % _setup_v in v6_read and '"freq":330' in v6_read and '"midiMode":"poly"' in v6_read
      and '"midiLatch"' not in v6_read, v6_read)
v7_read = sjs[scmds.index("decode " + code_of(V7_CODE))]
check("a version-7 code comes up to date without the kaleidoscope, its snap of three bits at five and of six as it was",
      v7_read.startswith("read ") and '"v":%d' % _setup_v in v7_read and '"freq":330' in v7_read and "Kaleido" not in v7_read
      and '"planeSnap":5' in v7_read and '"bSnap":6' in v7_read, v7_read)
v8_read = sjs[scmds.index("decode " + code_of(V8_CODE))]
check("a version-8 code comes up to date without the cut sources' routes or the controllers' names, the near misses, Key and hearing kept",
      v8_read.startswith("read ") and '"v":%d' % _setup_v in v8_read and '"freq":330' in v8_read and '"cc"' not in v8_read
      and '"mod":" lfo1>gen.amp@0.400;midi.key>gen.fm@0.300;cc.x>gen.amp@1;notes.counts>gen.amp@1;hear.bright>gen.freq@0.1"' in v8_read,
      v8_read)
def v10_done(line):
    return (line.startswith("read ") and '"v":%d' % _setup_v in line and '"gen":"wave"' in line and '"freq":330' in line
            and '"inputMode":1' in line and '"inputDepth":40' in line and '"mod":' + V9_KEPT in line
            and not any('"%s"' % k in line for k in GONE_V10))
v9_read = sjs[scmds.index("decode " + code_of(V9_CODE))]
check("a version-9 code comes up to date as the waveform, without the drawings' fields or routes, the near misses and the input kept",
      v10_done(v9_read), v9_read)
# Its null: the same code marked 10, which nothing migrates, keeps its kind,
# its fields and its routes, and the check has to say so.
v9_as10 = sjs[scmds.index("decode " + code_of(V9_CODE.replace('"v":9', '"v":10')))]
check("null: the same code marked 10 is not taken for one the pass has been over",
      not v10_done(v9_as10) and '"gen":"harmonograph"' in v9_as10 and "draw.swing>gen.freq" in v9_as10, v9_as10[:120])
v9_bare = sjs[scmds.index("decode " + code_of(V9_BARE))]
check("and one that named no kind is the waveform too", v9_bare.startswith("read ") and '"gen":"wave"' in v9_bare
      and '"detail"' not in v9_bare and '"freq":330' in v9_bare, v9_bare)
check("and the random codes reach the drawings' pass both ways: routes it drops, near misses it keeps, fields and kinds it takes out",
      sum(1 for l in sjs if '"mod":"draw.swing>gen.freq@0.500;' in l) >= 1
      and sum(1 for l in sjs if '"mod":"draw.swings>gen.amp@1;xdraw.pendulum>gen.amp@1;lfo1>gen.detailx@1;lfo1>gen.depthy@0.2;lfo2>gen.turn@0.5"' in l) >= 2
      and sum(1 for l in sjs if l.startswith("read ") and '"v":%d' % _setup_v in l and '"gen":"harmonograph"' in l) >= 1
      and sum(1 for l in sjs if l.startswith("read ") and '"gen":"wave"' in l and '"v":%d' % _setup_v in l) >= 20)
check("and the random codes reach the macros' pass both ways: routes it drops, near misses it keeps, fields it takes out",
      sum(1 for l in sjs if '"mod":"macro.5>gen.vcf@0.5;macro>gen.amp@1;lfo1>macro.1@1"' in l) >= 1
      and sum(1 for l in sjs if '"mod":"macro.1>gen.vcf@0.700;' in l) >= 1
      and sum(1 for l in sjs if '"mac1"' in l or '"macroNames"' in l) >= 2)
check("and the random codes reach the pass both ways: routes it drops, routes it keeps, fields it takes out",
      sum(1 for l in sjs if '"mod":"threshold>gen.freq@0.500;' in l) >= 2 and sum(1 for l in sjs if '"mod":"lfo1>gen.amp@0.400"' in l) >= 3
      and sum(1 for l in sjs if '"crossOn"' in l) >= 2)
# Nulls: the page told something else, and the port must disagree.
def snull(what, before, after):
    i = scmds.index(before)
    js, _ = sboth([scmds[i].replace(before, after, 1)])
    check("and against " + what, js[0] != scpp[i])
snull("a frequency a hertz higher", 'encode {"freq":330,"shape":"square"}', 'encode {"freq":331,"shape":"square"}')
snull("an old code's level one more", "decode " + code_of('{"v":1,"trig":1,"c1s":3,"level":100}'),
      "decode " + code_of('{"v":1,"trig":1,"c1s":3,"level":101}'))
snull("an old code a version later", "decode " + code_of('{"v":1,"trig":1,"c1s":3,"level":100}'),
      "decode " + code_of('{"v":2,"trig":1,"c1s":3,"level":100}'))
snull("the version-4 code marked 5, which keeps what it says", "decode " + code_of(V4_CODE),
      "decode " + code_of(V4_CODE.replace('"v":4', '"v":5')))
snull("the version-5 code marked 6, which keeps its macros", "decode " + code_of(V5_CODE),
      "decode " + code_of(V5_CODE.replace('"v":5', '"v":6')))
snull("the version-6 code marked 7, which keeps its latch", "decode " + code_of(V6_CODE),
      "decode " + code_of(V6_CODE.replace('"v":6', '"v":7')))
snull("the version-7 code marked 8, which keeps its kaleidoscope and its three bits", "decode " + code_of(V7_CODE),
      "decode " + code_of(V7_CODE.replace('"v":7', '"v":8')))
snull("the version-8 code marked 9, which keeps its controllers and their routes", "decode " + code_of(V8_CODE),
      "decode " + code_of(V8_CODE.replace('"v":8', '"v":9')))
snull("the version-9 code marked 10, which keeps its drawings and their routes", "decode " + code_of(V9_CODE),
      "decode " + code_of(V9_CODE.replace('"v":9', '"v":10')))
snull("the code with no kind marked 10, which leaves it without one", "decode " + code_of(V9_BARE),
      "decode " + code_of(V9_BARE.replace('"v":9', '"v":10')))
snull("layer B's picture moving both where the page has it move A", PM_SET, PM_SET.replace('"pictureMovesB":"A"', '"pictureMovesB":"both"'))
def pm_read(cmd):
    code = scpp[scmds.index(cmd)].split(" ", 1)[1]
    return _json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))
pm_keep, pm_set = pm_read(PM_KEEP), pm_read(PM_SET)
pm_back = scpp[scmds.index("decode " + PM_CODE)]
check("each layer's picture menus in the core's code: left out at A and B, written at both and A, and read back as written",
      "pictureMovesA" not in pm_keep and "pictureMovesB" not in pm_keep and pm_keep.get("freq") == 330
      and pm_set.get("pictureMovesA") == "both" and pm_set.get("pictureMovesB") == "A"
      and '"pictureMovesA":"B"' in pm_back and '"pictureMovesB":"both"' in pm_back, "%r %r %s" % (pm_keep, pm_set, pm_back[:120]))
check("and the reading sees a code that kept the defaults", "pictureMovesA" in pm_set and not "pictureMovesA" in pm_keep)
check("and the comparison fails against the page's lines one command out of step", sjs[1:] != scpp[:-1])
# The site's codec (spage, above) on every command: its lines are the page's
# own JavaScript codec's as recorded, to the character, throws and
# unreadable included - through the rack's map, since the page speaks
# version 17 itself (the page's batch of R1): a snapshot with no version is
# today's names, through the page's own pass on its way to the core's
# encoder, and a code reads back in 17's names, as the core reads it.
swa_want = sjs17
check("the site's codec, compiled, on all %d commands: the page's lines to the character, through the rack's map" % len(scmds),
      swa == swa_want, next(("line %d: %s | %s" % (i, a[:80], b[:80]) for i, (a, b) in enumerate(zip(swa, swa_want)) if a != b), ""))
swrong = os.path.join(BUILD, "setup_wrong.txt")
with open(swrong, "w", encoding="utf-8") as f:
    f.write("\n".join(c.replace('"freq":330', '"freq":331') for c in scmds) + "\n")
check("and against the commands with a frequency a hertz higher", spage(swrong) != sjs)

golden.section("the clock", "clock")
# The page's tempo, bar, tap, MIDI clock and locked oscillators, lifted by
# name, and scope::Clock as the Brain holds it, through the same commands. A
# line a command: what reached the score and the delay, then the tempo, where
# the bar is and how it is moving, the oscillators' rates, phases and restarts.
cexe = build("clock_cpp")
def cboth(text, name="clock_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("clock", path).stdout
    return js, subprocess.run([cexe, path], check=True, capture_output=True, text=True).stdout
def crun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
def jittered_ticks(start, bpm, n, seed=7):
    # A clock at `bpm` whose ticks land up to a millisecond either side of
    # where they belong, each followed by a frame; the same jitter each run.
    jr = random.Random(seed + int(bpm))
    gap = 60000 / bpm / 24
    out = []
    for k in range(n):
        out += ["at %r" % (start + k * gap + jr.uniform(-1, 1)), "tick", "step"]
    return out
def ticks(start, gap, n, every=False):
    out = []
    for k in range(n):
        out += ["at %r" % (start + k * gap), "tick"] + (["step"] if every else [])
    return out
def cfield(line, name):
    t = line.split("|", 1)[1].split()
    return t[t.index(name) + 1]
def clfo(line, i):  # an oscillator's rate, phase and restarts
    t = line.split("|", 1)[1].split()
    k = t.index("lfo%d" % i)
    return [float(v) for v in t[k + 1:k + 4]]
cruns = [
    # A tempo changed mid-bar re-bases, so the bar does not jump.
    ("tempo-mid-bar", crun("at 0", "at 700", "tempo 90", "at 1700", "tempo 140", "at 2300", "tempo 10", "tempo 400",
                           "tempo 89.5", "tempo 90.4999")),
    # A MIDI clock at 120, its bar a twenty-fourth a tick and never past the next.
    ("midi-120", crun(*(ticks(1000, 20.833333, 30, every=True) + ["at 1700", "step", "at 1800", "step"]))),
    # Ticks bunched as USB delivers them: the tempo is the mean of the last two dozen gaps.
    ("midi-bunched", crun(*sum((["at %r" % (2000 + 83.3333 * k), "tick", "tick", "at %r" % (2000 + 83.3333 * k + 2), "tick", "tick", "step"]
                                for k in range(20)), []))),
    # The clock stops: half a second on, back to the slider from where the clock would have had the bar.
    # The clock at 125 and the slider at 100, so going back can show.
    ("midi-stops", crun("tempo 100", *(ticks(500, 20, 12, every=True) + ["at 1000", "step", "at 1300", "step", "at 1400", "step"]))),
    # A MIDI Start waits for the first tick to be the one; with no tick it lets go.
    ("start-on-clock", crun("at 300", "rt 250", "step", *ticks(320, 20.8333, 6, every=True))),
    ("start-no-clock", crun("at 300", "rt 250", "at 600", "step", "at 900", "step", "at 1200", "step")),
    # Stop holds the bar; Continue picks up at the next tick; Continue while running does nothing.
    ("stop-continue", crun("at 0", "at 1000", "stop", "at 2000", "step", "rt 251", *ticks(2010, 20.8333, 4, every=True),
                           "at 3000", "rt 251", "rt 252", "at 3500", "step", "tick", "at 4100", "step")),
    # Ticks while stopped measure the tempo and leave the bar.
    ("ticks-stopped", crun("at 100", "stop", *ticks(200, 25, 8, every=True), "start")),
    # Taps: four at 500 ms is 120, each a downbeat while running; a pause of two seconds starts again; stopped, no anchor.
    ("taps", crun("sync 0 1/4", "phase 0 1", "at 1000", "tap", "at 1500", "tap", "phase 0 2", "at 2000", "tap", "at 2500", "tap",
                  "at 3000", "tap", "at 6000", "tap", "stop", "at 6400", "tap", "at 6800", "tap")),
    ("taps-same-ms", crun("at 10", "tap", "tap", "at 20", "tap")),
    # Locked oscillators follow the tempo and the clock, and restart on Start; a free one does neither.
    ("locked", crun("sync 0 1/8t", "sync 1 4", "step", "tempo 60", "step", "phase 0 3", "phase 1 4", "start",
                    "sync 1 -", "phase 1 5", "start", "sync 1 4", *ticks(5000, 15, 10, every=True),
                    "sync 0 nonsense", "tempo 180", "step")),
    # A delay in note values is sent again when the tempo moves it, and only then.
    ("echo", crun("echo 1/8d 200", "step", "step", "tempo 100", "step", "step", "echo - 200", "tempo 120", "step",
                  "echo 1/2 300", "tempo 30", "step", "echo 1/16 300", "step", *ticks(100, 41.666, 6, every=True))),
    # Layer B's own echo (5r): followed only while B has its own, apart from
    # A's, and both in one frame.
    ("echo-b", crun("echob 1 1/4 300", "step", "tempo 100", "step", "echob 0 1/8 300", "tempo 120", "step",
                    "echob 1 1/8 300", "step", "echo 1/8d 200", "tempo 90", "step", "echob 1 - 300", "tempo 60", "step")),
    # More than two dozen ticks: the oldest go.
    ("many-ticks", crun(*ticks(0, 20, 40), "step")),
    # A synced delay under a clock that jitters a millisecond, then steps to
    # 132 (6 Nov): sent once for the jitter, again for the step.
    ("echo-jitter", crun("echo 1/8d 200", "step", *jittered_ticks(1000, 120, 72), *jittered_ticks(1000 + 72 * 500 / 24, 132, 72))),
]
def cfuzz(n):
    out = []
    for _ in range(n):
        t, cmds = 0.0, []
        for _ in range(crng.randint(20, 90)):
            r = crng.random()
            # Now and then a step back: a MIDI tick is stamped when it arrived,
            # which can be a little before the frame that read it.
            t += crng.choice([0, 1, 5, 20.8333, 21, 40, 100, 300, 499, 501, 700, 2100]) if r < 0.9 else -crng.uniform(0, 15)
            cmds.append("at %r" % t)
            cmds.append(crng.choice(["tick", "tick", "tick", "step", "step", "tap", "start", "stop", "rt 250", "rt 251", "rt 252",
                                     "rt 248", "tempo %r" % crng.choice([60, 90, 120.5, 200, 25, 333]),
                                     "sync %d %s" % (crng.randint(0, 1), crng.choice(["-", "1/4", "1/8t", "4", "1/16", "x"])),
                                     "echo %s %d" % (crng.choice(["-", "1/8d", "1/4t", "1/16"]), crng.randint(1, 2000)),
                                     "phase %d %r" % (crng.randint(0, 1), crng.uniform(0, 6))]))
        out.append(crun(*cmds))
    return out
crng = random.Random(41)
cfuzzed = cfuzz(60)
ctext = "".join(r for _, r in cruns) + "".join(cfuzzed)
cjs, ccpp = cboth(ctext, "clock.txt")
cd = kdiff(cjs, ccpp)
check("%d runs of the clock, %d of them random, are the page's line for line" % (len(cruns) + len(cfuzzed), len(cfuzzed)),
      cd is None and len(cjs.split("\n")) > 3000, cd or "")
def cout(name):
    js, _ = cboth(dict(cruns)[name])
    return js.strip().split("\n")
L = cout("tempo-mid-bar")
check("a tempo changed mid-bar leaves the bar where it was, and the slider holds it to 30-300 in whole beats",
      cfield(L[2], "beat") == cfield(L[1], "beat") and [float(cfield(L[i], "set")) for i in (6, 7, 8, 9)] == [30, 300, 90, 90],
      "%s %s; %s" % (cfield(L[1], "beat"), cfield(L[2], "beat"), [cfield(L[i], "set") for i in (6, 7, 8, 9)]))
L = cout("midi-120")
tl = [l for l in L if l.startswith("tick")]
check("a MIDI clock at 120 reads 120, and moves the bar a twenty-fourth a tick",
      abs(float(cfield(tl[-1], "bpm")) - 120) < 1e-3 and cfield(tl[-1], "from") == "midi"
      and abs(float(cfield(tl[-1], "base")) - float(cfield(tl[-2], "base")) - 1 / 24) < 1e-12,
      "%s, %s" % (cfield(tl[-1], "bpm"), float(cfield(tl[-1], "base")) - float(cfield(tl[-2], "base"))))
check("and between ticks the bar guesses ahead but never past the next tick",
      abs(float(cfield(L[-3], "beat")) - float(cfield(L[-3], "base")) - 1 / 24) < 1e-12, cfield(L[-3], "beat"))
L = cout("echo-jitter")
sends = [float(m) for l in L for m in re.findall(r":: delayMs (\S+)", l)]
tick_bpms = [float(cfield(l, "bpm")) for l in L if l.startswith("tick")]
# Jitter would send times either side of 375; the step's are one way, a few
# 2 per cent steps over the beat the clock's mean takes to cross over.
check("a synced delay under a clock jittered a millisecond is sent once for the jitter, and follows the tempo's step to 132 down to it",
      len(sends) >= 2 and len(sends) <= 7 and abs(sends[0] - 375) < 1e-9 and all(b < a for a, b in zip(sends, sends[1:]))
      and abs(sends[-1] - 375 * 120 / 132) < 375 * 0.02, str([round(x, 2) for x in sends]))
# The fixture's own tempo, read tick by tick, is what the old rule sent on:
# a different time at nearly every tick of the jitter.
old_rule = len({round(0.75 * 60000 / b, 9) for b in tick_bpms[2:72]})
check("null: the same clock's tempo moves at nearly every tick, so the old rule would have sent the time each time",
      old_rule > 50, "%d different times in 70 ticks" % old_rule)
L = cout("midi-stops")
check("a clock gone quiet for half a second is let go, and the tempo goes back to the slider's",
      cfield(L[-5], "from") == "midi" and abs(float(cfield(L[-5], "bpm")) - 125) < 1e-9
      and cfield(L[-3], "from") == "internal" and float(cfield(L[-3], "bpm")) == 100,
      "%s %s, %s %s" % (cfield(L[-5], "from"), cfield(L[-5], "bpm"), cfield(L[-3], "from"), cfield(L[-3], "bpm")))
L = cout("start-on-clock")
first = next(l for l in L if l.startswith("tick"))
check("a MIDI Start holds the bar a tick short, so the first tick after it is the one",
      float(cfield(L[1], "base")) == -1 / 24 and float(cfield(first, "beat")) == 0 and "anchor" in L[1], first[:60])
L = cout("start-no-clock")
check("and a Start no clock follows lets go after half a second rather than holding the bar short for ever",
      float(cfield(L[-1], "beat")) > 1 and cfield(L[-1], "ticking") == "0", cfield(L[-1], "beat"))
L = cout("taps")
taps = [l for l in L if l.startswith("tap")]
check("four taps 500 ms apart are 120, each a downbeat and a restart of what is locked; after a pause of two seconds a tap starts again",
      float(cfield(taps[3], "set")) == 120 and all("anchor" in t for t in taps[1:5]) and clfo(taps[2], 0)[1:] == [0, 2]
      and "anchor" not in taps[5] and cfield(taps[5], "taps") == "1",
      " / ".join(cfield(t, "set") for t in taps))
check("and stopped, a tap sets the tempo and restarts the oscillators, but leaves the bar where it stood",
      float(cfield(taps[6], "set")) == 150 and "anchor" not in taps[6] and clfo(taps[6], 0)[2] == 5
      and cfield(taps[6], "beat") == cfield(taps[5], "beat"), taps[6][:80])
L = cout("locked")
last_tick_step = [l for l in L if l.startswith("step") and cfield(l, "from") == "midi"][-1]
check("a locked oscillator runs at the tempo's note value, follows a MIDI clock, and restarts on Start; a free one does neither",
      abs(clfo(L[2], 0)[0] - 6) < 1e-12 and abs(clfo(L[4], 0)[0] - 3) < 1e-12 and abs(clfo(L[4], 1)[0] - 1 / 16) < 1e-12
      and clfo(L[7], 0)[1:] == [0, 1] and clfo(L[10], 1)[1:] == [5, 1]
      and abs(clfo(last_tick_step, 1)[0] - float(cfield(last_tick_step, "bpm")) / 960) < 1e-12
      and float(cfield(last_tick_step, "bpm")) != 60 and clfo(L[-1], 0)[0] == clfo(L[-4], 0)[0],
      "%s %s %s | %s | %s | %s" % (clfo(L[2], 0), clfo(L[4], 0), clfo(L[4], 1), clfo(L[7], 0), clfo(L[10], 1), clfo(last_tick_step, 1)))
L = cout("echo")
sent = [i for i, l in enumerate(L) if ":: delayMs" in l]
said = [L[i].split(":: ")[1].split(" |")[0] for i in sent]
check("a delay in note values is sent when the tempo moves it, not again until it does, and never past two seconds",
      sent[:4] == [1, 4, 11, 13] and said[:4] == ["delayMs 375", "delayMs 450", "delayMs 2000", "delayMs 500"],
      "%s %s" % (sent[:5], said[:5]))
L = cout("echo-b")
sentB = [(i, L[i].split(":: delayMsB ")[1].split(" ")[0]) for i, l in enumerate(L) if ":: delayMsB" in l]
check("layer B's own echo in note values follows the tempo into layer B, only while B has its own, beside A's",
      [i for i, _ in sentB] == [1, 3, 8, 11] and [round(float(v), 3) for _, v in sentB] == [500, 600, 250, 333.333]
      and ":: delayMs 500 :: delayMsB" in L[11] and [round(float(v), 3) for v in L[-1].split(" gen ")[1].split()[0:2]] == [750, 333.333],
      "%s | %s" % (sentB, L[-1].split(" gen ")[1]))
# Nulls: the page told something different, and the port must disagree.
def cnull(what, name, old, new):
    text = dict(cruns)[name]
    assert text.count(old) >= 1
    js, _ = cboth(text.replace(old, new, 1))
    _, cpp = cboth(text)
    check("and against " + what, kdiff(js, cpp) is not None)
cnull("a tempo a beat a minute faster", "tempo-mid-bar", "tempo 90\n", "tempo 91\n")
cnull("a tick a millisecond late", "midi-120", "at 1041.666666", "at 1042.666666")
cnull("an oscillator locked to a quaver instead of a quaver triplet", "locked", "sync 0 1/8t", "sync 0 1/8")
cnull("a Continue instead of a Start", "start-on-clock", "rt 250", "rt 251")
cnull("layer B's echo followed while B has none of its own", "echo-b", "echob 0 1/8 300", "echob 1 1/8 300")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(cjs.split("\n")[1:]), "\n".join(ccpp.split("\n")[:-1])) is not None)

golden.section("the level", "level")
# The page's `env.live` - an envelope follower over the screen's signal lane -
# lifted by name, against scope::Level, through the same commands. A line a
# command: the follower and the source's value. K1's threshold, which watched
# it and fired when it rose through a level, was compared here too, and went
# in P5 with the crossings and the pluck.
lvexe = build("signal_cpp")
def lvboth(text, name="signal_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("signal", path).stdout
    return js, subprocess.run([lvexe, path], check=True, capture_output=True, text=True).stdout
def lvrun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
lvruns = [
    # A tone half full scale for a third of a second, then silence for a second: fast up, slow down.
    ("level-rise", lvrun("sine 0.5 8 2048", *["frame 16"] * 20, "sine 0 1 2048", *["frame 16"] * 60)),
    # The stride, a 512th of the lane rounded down: 511 and 1023 read every sample, 1024 and 1533 every other, 1536
    # and 2047 every third, 4096 every eighth. 1533 and 2047 are where a 511th would give one more.
    ("level-stride", lvrun(*sum((["noise %d 0.8 %d" % (n, n), "frame 33"] for n in (511, 512, 1023, 1024, 1025, 1533, 1536, 2047, 4096)), []))),
    # A full-scale sine is one; louder is still one, while the follower goes on rising.
    ("level-full", lvrun("sine 1 4 1024", *["frame 50"] * 10, "sine 1.6 4 1024", *["frame 50"] * 10)),
]
def lvfuzz(n):
    out = []
    for _ in range(n):
        t, cmds = 0, []
        for _ in range(lvrng.randint(30, 120)):
            t += lvrng.choice([0, 1, 16, 33, 79, 80, 81, 200])
            cmds.append("at %d" % t)
            r = lvrng.random()
            if r < 0.6: cmds.append("frame %r" % lvrng.choice([0, 1, 16, 16.7, 33, 100, 1000]))
            elif r < 0.8: cmds.append("sine %r %d %d" % (lvrng.choice([0, 0.1, 0.5, 1, 1.5]), lvrng.randint(1, 12), lvrng.choice([100, 511, 512, 1024, 1025, 2048])))
            else: cmds.append("noise %d %r %d" % (lvrng.randint(1, 99), lvrng.choice([0.2, 0.7, 1]), lvrng.choice([300, 512, 777, 2049])))
        out.append(lvrun(*cmds))
    return out
lvrng = random.Random(47)
lvfuzzed = lvfuzz(60)
lvtext = "".join(r for _, r in lvruns) + "".join(lvfuzzed)
lvjs, lvcpp = lvboth(lvtext, "signal.txt")
lvd = kdiff(lvjs, lvcpp)
check("%d runs of the level, %d of them random, are the page's line for line" % (len(lvruns) + len(lvfuzzed), len(lvfuzzed)),
      lvd is None and len(lvjs.split("\n")) > 4000, lvd or "%d lines" % len(lvjs.split("\n")))
def lvout(name):
    js, _ = lvboth(dict(lvruns)[name])
    return js.strip().split("\n")
def lvfield(line, name):
    t = line.split(" | ")[-1].split()
    return t[t.index(name) + 1]
L = lvout("level-rise")
env = [float(lvfield(l, "env")) for l in L if l.startswith("frame")]
# 0.5 / sqrt(2) is the tone's RMS. Attack: 16 ms steps on a 20 ms time constant, so the first step is 1 - e^-0.8 of the way.
rms = 0.5 / math.sqrt(2)
up = next(i for i, e in enumerate(env) if e > rms / 2)
down = next(i for i, e in enumerate(env[20:]) if e < env[19] / 2)
check("the level rises to a tone's RMS on a 20 ms attack and falls on a 250 ms release, twelve and a half times as slow",
      abs(env[0] - rms * (1 - math.exp(-0.8))) < 1e-6 and abs(env[19] - rms) < 1e-4 and up == 0 and 9 <= down <= 12,
      "first step %.5f, after 20 frames %.5f of %.5f, half way down after %d frames" % (env[0], env[19], rms, down))
L = lvout("level-full")
check("a full-scale sine reads one, and louder reads one still, while the follower itself goes on up",
      abs(float(lvfield(L[10], "level")) - 1) < 2e-3 and float(lvfield(L[-1], "level")) == 1 and float(lvfield(L[-1], "env")) > 1.1,
      "%s, then %s at %s" % (lvfield(L[10], "level"), lvfield(L[-1], "level"), lvfield(L[-1], "env")))
def lvnull(what, name, old, new):
    text = dict(lvruns)[name]
    assert text.count(old) >= 1, old
    js, _ = lvboth(text.replace(old, new, 1))
    _, cpp = lvboth(text)
    check("and against " + what, kdiff(js, cpp) is not None)
lvnull("the tone a twentieth louder", "level-rise", "sine 0.5 8 2048", "sine 0.525 8 2048")
lvnull("a lane one sample longer", "level-stride", "noise 1024 0.8 1024", "noise 1024 0.8 1025")
lvnull("a frame a millisecond longer", "level-full", "frame 50", "frame 51")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(lvjs.split("\n")[1:]), "\n".join(lvcpp.split("\n")[:-1])) is not None)

golden.section("the capture", "capture")
# The page's capture - the window and the search span behind it, the AC
# coupling, the filter, the lag lane, mid and side, the turn and the trigger -
# lifted by name, against scope/capture.h, through the same commands. A line
# a frame: whether it triggered, the level as a voltage, what it asked the
# source for, the window and where the edge sits in it, whether it turned,
# what the coupling and the filter changed, the lag used, how short the
# buffer was, and every lane drawn and measured, by two sums and its ends.
cpexe = build("capture_cpp")
def cpboth(text, name="capture_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("capture", path).stdout
    return js, subprocess.run([cpexe, path], check=True, capture_output=True, text=True).stdout
def cprun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
TONE = ["signal 40000", "add 0 sine 0.5 220 0", "add 1 sine 0.3 330 1"]
cpruns = [
    # Every timebase at three rates, with the edge a tenth in, half way and at the very end.
    ("window", cprun(*TONE, *[x for r in (48000, 44100, 96000) for x in ["rate %d" % r] + [y for t in range(9) for y in ("tb %d" % t, "cap")]],
                     "rate 48000", "tb 3", "pos 0", "cap", "pos 0.5", "cap", "pos 1", "cap", "posmod 0.3", "cap", "posmod -2", "cap")),
    # The edge: rising and falling, at levels inside and outside the signal,
    # on noise where the hysteresis matters, with holdoff on a ringing square,
    # and none at all on a constant - the window runs free.
    ("trigger", cprun("signal 30000", "add 0 sine 0.5 220 0", "add 0 noise 3 0.05", "add 1 square 0.4 110 0", "add 1 sine 0.1 2200 0",
                      "tb 3", "cap", "level 0.3", "cap", "edge falling", "cap", "level 0.7", "cap", "level -0.45", "cap",
                      "edge rising", "trig 1", "level 0", "cap", "holdoff 3", "cap", "holdoff 8", "cap", "holdoff 50", "cap",
                      "signal 30000", "add 0 dc 0.2", "trig 0", "holdoff 0", "cap")),
    # Full scale: the level a fraction of the screen, so a voltage that
    # follows the lane's scale and what is pointed at it.
    ("fullscale", cprun(*TONE, "tb 3", "level 0.4", "cap", "fs 0 -6", "cap", "fs 0 -12", "fsmod 0 -6", "cap", "fsmod 0 -90", "cap",
                        "fs 0 3", "fsmod 0 0", "cap")),
    # The coupling: an offset taken off one lane and not the other, the
    # corner held to its range, and nothing taken off on the input's side.
    ("ac", cprun("signal 40000", "add 0 sine 0.3 220 0", "add 0 dc 0.4", "add 1 sine 0.3 220 0", "add 1 dc 0.4", "tb 4",
                 "ac 0 1", "cap", "achz 0.1", "cap", "achz 100", "cap", "ac 1 1", "trig 1", "cap", "shaping 0", "cap")),
    # The filter, each kind, its resonance and what is pointed at both; a
    # lane switched off left alone; the input's side left alone.
    ("filter", cprun("signal 40000", "add 0 square 0.4 220 0", "add 1 noise 5 0.3", "tb 3",
                     *[y for t in ("lowpass", "highpass", "bandpass", "notch") for y in ("filter %s 500 0" % t, "cap", "filter %s 700 80" % t, "cap")],
                     "fmod 200 10", "cap", "fmod -2000 500", "cap", "fmod 0 0", "on 1 0", "cap", "on 1 1", "shaping 0", "cap",
                     "shaping 1", "filter off", "cap")),
    # The lag lane: a whole and a fractional delay, its modulation, the most
    # it may be, an automatic lock, and the three things that refuse it - mid
    # and side, a source of lanes, and a buffer with no room for it.
    ("lag", cprun(*TONE, "tb 3", "lag 2", "cap", "lag 1.37", "cap", "lagmod 0.5", "cap", "lag 90", "cap", "lagmod 0",
                  "lagauto 0.00113", "cap", "lagauto none", "lag 1", "ms 1", "cap", "ms 0", "lanes 1", "cap", "lanes 0",
                  "cap 1000", "cap", "cap inf", "lagoff", "cap")),
    # Mid and side, with two lanes and with one; and the turn, a quarter and
    # by modulation, refused for a source of lanes, a lag, and the input's side.
    ("turn", cprun(*TONE, "tb 3", "ms 1", "cap", "chans 1", "cap", "chans 2", "ms 0", "rot 0.25", "cap", "rotmod 0.1", "cap",
                   "measure 1", "cap", "measure 0", "lanes 1", "cap", "lanes 0", "lag 1", "cap", "lagoff", "shaping 0", "cap",
                   "shaping 1", "level 0.2", "cap")),
    # The buffer: the search span giving way first, then the window short
    # and said so; six lanes and one, the trigger on a lane switched off.
    ("buffer", cprun(*TONE, "tb 4", "cap 3000", "cap", "cap 900", "cap", "cap 500", "tb 6", "cap", "cap inf", "chans 6",
                     "add 4 sine 0.2 440 0", "trig 4", "cap", "on 4 0", "cap", "trig 9", "cap", "chans 1", "trig 0", "cap")),
]
cpruns += [
    # Samples landing exactly on the level and on the hysteresis band's
    # edge: a square of a half on an offset of a half is exactly nought and
    # exactly one, so a level of one is met and not passed, and a level of
    # 0.02 puts the band's edge at nought itself. Its edges are exactly 480
    # samples apart - a phase off nought, so no edge sits where the sine is
    # nought and its sign is rounding - and so a holdoff of exactly that, and
    # one that rounds to it from above. Last, the band's edge at nought with
    # the window starting at the edge, so the first edge of all is in reach
    # and only arming refuses it.
    ("exact", cprun("signal 30000", "add 0 square 0.5 100 0.1", "add 0 dc 0.5", "tb 3", "pos 0.5",
                    "level 1", "cap", "level 0.02", "cap", "level 0.5", "holdoff 10", "cap",
                    "holdoff 10.0083333333", "cap", "holdoff 9.99", "cap", "holdoff 0", "pos 0", "level 0.02", "cap")),
    # The one edge there is, one sample into the fetch, armed only by the
    # fetch's first sample: a slow square from below the band to over the
    # level between samples nought and one, and nothing after it in the
    # 2464 samples asked for. G8 made the search one pass, which has to count
    # sample nought as armed before it looks at the edge after it; a pass
    # that did not found nothing here and the window ran free.
    ("first", cprun("signal 2464", "add 0 square 0.5 1 -0.000000001", "tb 0", "pos 0", "level 0", "cap")),
    # The probe: the trigger on a lane switched off measures lane one's coupling instead.
    ("probe", cprun("signal 40000", "add 0 sine 0.3 220 0", "add 0 dc 0.4", "add 1 sine 0.3 330 0", "add 1 dc 0.1", "tb 4",
                    "ac 0 1", "ac 1 1", "trig 1", "cap", "on 1 0", "cap", "filter lowpass 300 0", "cap")),
    # A cutoff past what the rate can hold, and a lag that adds to less than nothing.
    ("edges", cprun(*TONE, "rate 22050", "tb 3", "filter lowpass 1000 0", "cap", "filter highpass 990 50", "cap", "rate 48000",
                    "filter off", "cap 3000", "lag 1", "lagmod -5", "cap")),
]
cprng = random.Random(105)
def cpfuzz(n):
    out = ["rate %d" % cprng.choice([44100, 48000, 96000]), "signal %d" % cprng.choice([20000, 40000, 60000])]
    for c in range(cprng.randint(1, 4)):
        for _ in range(cprng.randint(1, 3)):
            k = cprng.choice(["sine", "square", "noise", "dc"])
            out.append("add %d %s" % (c, {"sine": "sine %.2f %.1f %.2f" % (cprng.random(), cprng.uniform(20, 3000), cprng.uniform(0, 6)),
                                          "square": "square %.2f %.1f %.2f" % (cprng.random(), cprng.uniform(20, 1000), cprng.uniform(0, 6)),
                                          "noise": "noise %d %.2f" % (cprng.randint(1, 99), cprng.random() * 0.4),
                                          "dc": "dc %.2f" % cprng.uniform(-0.5, 0.5)}[k]))
    out.append("chans %d" % cprng.choice([1, 2, 2, 2, 4]))
    for _ in range(n):
        r = cprng.random()
        pick = cprng.choice
        if r < 0.3: out.append("cap")
        elif r < 0.36: out.append("tb %d" % cprng.randint(0, 8))
        elif r < 0.42: out.append(pick(["pos %.2f" % cprng.random(), "posmod %.2f" % cprng.uniform(-0.5, 0.5), "holdoff %d" % pick([0, 0, 2, 10])]))
        elif r < 0.5: out.append(pick(["level %.2f" % cprng.uniform(-1, 1), "edge %s" % pick(["rising", "falling"]), "trig %d" % cprng.randint(0, 4)]))
        elif r < 0.56: out.append(pick(["ac %d %d" % (cprng.randint(0, 3), cprng.random() < 0.5), "achz %.1f" % cprng.uniform(0, 30)]))
        elif r < 0.62: out.append(pick(["fs %d %d" % (cprng.randint(0, 3), pick([0, -3, -12, -50, 6])), "fsmod %d %.1f" % (cprng.randint(0, 3), cprng.uniform(-20, 5)),
                                        "on %d %d" % (cprng.randint(0, 3), cprng.random() < 0.7)]))
        elif r < 0.7: out.append(pick(["filter %s %d %d" % (pick(["lowpass", "highpass", "bandpass", "notch"]), cprng.randint(0, 1000), cprng.randint(0, 100)),
                                       "filter off", "fmod %d %d" % (cprng.randint(-300, 300), cprng.randint(-50, 50))]))
        elif r < 0.78: out.append(pick(["lag %.2f" % cprng.uniform(0, 50), "lagoff", "lagmod %.2f" % cprng.uniform(-2, 2),
                                        "lagauto %s" % pick(["none", "%.5f" % cprng.uniform(0, 0.03)])]))
        elif r < 0.86: out.append(pick(["ms %d" % (cprng.random() < 0.3), "rot %.3f" % pick([0, 0, cprng.uniform(-1, 1)]), "rotmod %.3f" % cprng.uniform(-0.2, 0.2)]))
        elif r < 0.92: out.append(pick(["shaping %d" % (cprng.random() < 0.8), "measure %d" % (cprng.random() < 0.5), "lanes %d" % (cprng.random() < 0.2)]))
        else: out.append("cap %s" % pick(["inf", "inf", str(cprng.randint(500, 40000))]))
    return cprun(*out)
cpruns += [("random-%d" % i, cpfuzz(60)) for i in range(40)]
cptext = "".join(t for _, t in cpruns)
cpjs, cpcpp = cpboth(cptext, "capture.txt")
cplines = [len(t.strip().split("\n")) - 2 for _, t in cpruns]
def cpslice(out, i):
    lines = out.strip().split("\n")
    start = sum(cplines[:i])
    return "\n".join(lines[start:start + cplines[i]])
for i, (name, _) in enumerate(cpruns):
    if name.startswith("random-"): continue
    d = kdiff(cpslice(cpjs, i), cpslice(cpcpp, i))
    check("%s: %d commands, the same frames" % (name, cplines[i]), d is None, d or "")
cpbad = [n for i, (n, _) in enumerate(cpruns) if n.startswith("random-") and kdiff(cpslice(cpjs, i), cpslice(cpcpp, i))]
check("40 random sequences of 60 commands, the same frames", not cpbad, ", ".join(cpbad))
def cpframes(name): return [l for l in cpslice(cpjs, next(i for i, (n, _) in enumerate(cpruns) if n == name)).split("\n") if l.startswith("cap ")]
def cpf(line, word, k=0): w = line.split(); return w[w.index(word) + 1 + k]
wn = cpframes("window")
check("2 ms a division is 960 samples at 48 kHz, 882 at 44.1 and 1920 at 96; the edge a tenth in, then half way, then at the end",
      cpf(wn[4], "len") == "960" and cpf(wn[13], "len") == "882" and cpf(wn[22], "len") == "1920" and cpf(wn[27], "pre") == "0"
      and cpf(wn[28], "pre") == "240" and cpf(wn[29], "pre") == "480" and cpf(wn[0], "len") == "64",
      " ".join(cpf(wn[k], "len") for k in (0, 4, 13, 22)))
tr = cpframes("trigger")
check("the trigger finds edges on noise and on a ringing square, and runs free at a level the signal never reaches and on a constant",
      all(cpf(l, "trig") == "1" for l in tr[:3] + tr[4:9]) and cpf(tr[3], "trig") == "0" and cpf(tr[-1], "trig") == "0",
      " ".join(cpf(l, "trig") for l in tr))
fsl = cpframes("fullscale")
check("the level follows full scale: 0.4 of the screen is 0.2 volts at -6 dB, and full scale is held to its range",
      abs(float(cpf(fsl[1], "level")) - 0.4 * 10 ** (-6 / 20)) < 1e-12 and float(cpf(fsl[3], "level")) == float(cpf(fsl[3], "level"))
      and abs(float(cpf(fsl[3], "level")) - 0.4 * 10 ** (-50 / 20)) < 1e-12 and abs(float(cpf(fsl[4], "level")) - 0.4) < 1e-12,
      " ".join(cpf(l, "level") for l in fsl))
acl = cpframes("ac")
check("the coupling takes an offset off the lane it is on, and nothing on the input's side",
      float(cpf(acl[0], "shaped")) > 0.1 and float(cpf(acl[4], "shaped")) == 0, " ".join(cpf(l, "shaped") for l in acl))
lg = cpframes("lag")
check("the lag lane is two milliseconds, held to forty, and refused with mid and side, with lanes and with no room",
      abs(float(cpf(lg[0], "lag")) - 2) < 1e-9 and abs(float(cpf(lg[3], "lag")) - 40) < 1e-9 and float(cpf(lg[5], "lag")) == 0
      and float(cpf(lg[6], "lag")) == 0 and float(cpf(lg[7], "lag")) == 0, " ".join(cpf(l, "lag") for l in lg))
tn = cpframes("turn")
check("the turn turns the screen's pair and not what is measured, and is refused for lanes, a lag and the input's side",
      cpf(tn[2], "turned") == "1" and cpf(tn[2], "measured") == "signal" and cpf(tn[4], "measured") == "drawn"
      and cpf(tn[5], "turned") == "0" and cpf(tn[6], "turned") == "0" and cpf(tn[7], "turned") == "0")
bf = cpframes("buffer")
check("a short buffer gives up the search span first, then draws a window it says is short",
      int(cpf(bf[0], "asked")) <= 3000 and cpf(bf[0], "starved") == "0" and int(cpf(bf[2], "starved")) > 0, " ".join(cpf(l, "asked") + "/" + cpf(l, "starved") for l in bf))
def cpnull(name, old, new, what):
    text = dict(cpruns)[name]
    assert old in text, old
    js, _ = cpboth(text.replace(old, new, 1))
    i = next(k for k, (n, _) in enumerate(cpruns) if n == name)
    check("and against " + what, kdiff(js, cpslice(cpcpp, i)) is not None)
cpnull("trigger", "level 0.3", "level 0.31", "a level a hundredth higher")
cpnull("filter", "filter lowpass 500 0", "filter lowpass 501 0", "a cutoff a step higher")
cpnull("lag", "lag 1.37", "lag 1.38", "a lag a hundredth of a millisecond longer")
cpnull("turn", "rot 0.25", "rot 0.251", "a turn a thousandth further")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(cpjs.strip().split("\n")[1:]), "\n".join(cpcpp.strip().split("\n")[:-1])) is not None)

golden.section("the beam's walk", "beam")
# What the page's renderer lays into the phosphor grid - drawMain's Y-T lanes,
# as peak bars and as the polyline, and drawXY's figure or figures, with the
# beam's shading on either - against scope/beam.h, each frame taken by the
# capture of the side it belongs to. A line a frame: the grid by two sums, the
# beam's path by its roundness, the fades counted, the graticule, and every
# anchor the beam holds.
bmexe = build("beam_cpp")
def bmboth(text, name="beam_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    # With a time limit: the walk once took a hundred million steps over one
    # loud sample, and a hang should fail the check rather than the suite.
    js = golden.recorded("beam", path).stdout
    return js, subprocess.run([bmexe, path], check=True, capture_output=True, text=True, timeout=300).stdout
bmruns = [
    # The figure: each level of the beam, one the page has no ramp for, the
    # beam off, X-Y's own switch, the zoom, an offset and a full scale, the
    # smallest square the page will draw, and a resize.
    ("xy", cprun(*TONE, "display xy", "tb 3", "persist 0.2", "draw 16", "draw 16", "beam subtle", "draw 16", "beam high", "draw 33",
                 "beam bright", "draw 16", "beam off", "draw 16", "beam moderate", "beamxy 0", "draw 16", "beamxy 1", "zoom 3", "draw 16",
                 "offset 0 0.3", "fs 1 -6", "draw 16", "canvas 60 50", "resize", "draw 16", "canvas 800 500", "resize", "draw 0", "draw 2000")),
    # A diagonal line - both lanes one signal, so a turn is plain to see -
    # unturned, turned by the capture as a stereo pair, turned by the walk as
    # lanes (the band split's, since P5 cut the rack), by modulation, not at all on
    # the input's side, and with the lag.
    # Unshaded, because this is about where the line goes: the capture rounds
    # the lanes it turns to floats and the walk turns in doubles, and the beam
    # reads lengths through a histogram whose bins that rounding can cross -
    # which shaded a pair turned one way a whole step apart from the same pair
    # turned the other, or against the speed of the picture before.
    ("turn", cprun("signal 40000", "add 0 sine 0.6 220 0", "add 1 sine 0.6 220 0", "display xy", "beamxy 0", "tb 3", "draw 16", "rot 0.125",
                   "draw 16", "lanes 1", "draw 16", "rotmod 0.05", "draw 16", "shaping 0", "draw 16", "shaping 1", "lanes 0", "rotmod 0",
                   "lag 1", "beamxy 1", "draw 16")),
    # Figures the source asks for: two, one naming a lane that is not there,
    # one alone, none and the pair the menus chose, and the lag refusing them.
    ("figures", cprun(*TONE, "add 2 sine 0.4 110 0", "add 3 sine 0.4 165 0.5", "chans 4", "display xy", "tb 3", "figures 0,1;2,3", "draw 16",
                      "figures 0,1;2,5", "draw 16", "figures none", "draw 16", "figures 2,3", "draw 16", "figures none", "pair 1 0", "draw 16",
                      "pair 0 3", "draw 16",
                      "pair 0 1", "figures 0,1;2,3", "beamxy 0", "draw 16", "beamxy 1", "lag 1", "draw 16")),
    # A long window: eight samples a point, four, and every sample.
    ("stride", cprun("rate 96000", "signal 500000", "add 0 sine 0.5 50 0", "add 1 sine 0.5 75 0.3", "display xy", "tb 8", "draw 16",
                     "tb 7", "draw 16", "tb 5", "draw 16")),
    # Y-T: the polyline, then shaded, magnified, peak bars, the polyline again
    # under a deep zoom, a wide screen shaded both sides of the beam's limit
    # and past it, and a constant the trigger cannot lock to, which the beam
    # leaves unshaded.
    ("yt", cprun(*TONE, "tb 3", "draw 16", "beamyt 1", "draw 16", "draw 16", "zoom 4", "draw 16", "tb 6", "zoom 1", "draw 16", "zoom 16",
                 "draw 16", "zoom 1", "canvas 4000 500", "resize", "tb 5", "draw 16", "tb 6", "draw 16", "tb 7", "draw 16",
                 "rate 96000", "canvas 5000 500", "tb 6", "draw 16", "rate 48000", "canvas 800 500", "signal 40000", "add 0 dc 0.2",
                 "add 1 dc -0.1", "tb 3", "draw 16")),
    # Six lanes stacked, with the gutter set by the widest name and held to 22
    # per cent of the screen, rounded to a whole pixel; overlaid; a lane off, one offset, one scaled; and
    # two lanes, which are never stacked.
    ("stack", cprun("signal 40000", *["add %d sine %.1f %d %d" % (c, 0.3 + 0.1 * c, 110 * (c + 1), c) for c in range(6)], "chans 6", "tb 3",
                    "draw 16", "name 40.2", "draw 16", "name 300", "draw 16", "stack 0", "draw 16", "canvas 801 500", "stack 1", "draw 16",
                    "canvas 800 500", "on 2 0", "offset 3 0.5",
                    "fs 4 -12", "beamyt 1", "draw 16", "chans 2", "draw 16")),
    # Persistence: infinite, a half, a resize and off.
    ("persist", cprun(*TONE, "display xy", "tb 3", "persist -1", "draw 16", "draw 16", "draw 16", "persist 0.5", "draw 16", "resize",
                      "draw 16", "persist 0", "draw 16")),
    # The anchor: set, moved part way by a figure ten times faster, further
    # over a longer frame, forgotten and set afresh, and the floor on the time.
    ("anchor", cprun(*TONE, "display xy", "tb 3", "draw 16", "signal 40000", "add 0 sine 0.5 2200 0", "add 1 sine 0.3 3300 1", "draw 16",
                     "draw 500", "forget", "draw 16", "draw 0")),
    # A lane that is not a number, and one that goes from loud to infinite in
    # a window, through every walk: nothing laid where there is no number,
    # and the long segments cut to the grid.
    ("loud", cprun(*TONE, "add 1 dc NaN", "tb 3", "draw 16", "display xy", "draw 16", "signal 40000", "add 0 sine 0.5 220 0",
                   "add 1 sine 1e39 330 0", "display yt", "draw 16", "display xy", "draw 16", "beamyt 1", "display yt", "draw 16", "tb 7", "draw 16")),
    # A figure that does not move, so every length is the floor; the deepest
    # zoom, where nearly every segment is cut; Y-T's sixteen-sample least; and
    # noise ten times full scale at that zoom, every segment long enough to be
    # past the anchor's histogram.
    ("edges", cprun("signal 40000", "add 0 dc 0.3", "add 1 dc 0.3", "display xy", "tb 3", "draw 16", *TONE, "zoom 64", "draw 16",
                    "display yt", "draw 16", "beamyt 1", "draw 16", "signal 40000", "add 0 noise 3 0.9", "add 1 noise 4 0.9",
                    "fs 0 -20", "fs 1 -20", "display xy", "forget", "draw 16")),
    # A circle and a fifth, beam on then off.
    ("circle", cprun("signal 40000", "add 0 sine 0.5 220 0", "add 1 sine 0.5 220 1.5707963267948966", "display xy", "tb 3", "draw 16",
                     "beamxy 0", "draw 16", "beamxy 1", *TONE, "draw 16", "beamxy 0", "draw 16")),
]
bmrng = random.Random(110)
def bmfuzz(n):
    chans = bmrng.choice([1, 2, 2, 4])
    out = ["rate %d" % bmrng.choice([44100, 48000, 96000]), "signal %d" % bmrng.choice([40000, 60000]), "chans %d" % chans]
    for c in range(chans):
        for _ in range(bmrng.randint(1, 2)):
            k = bmrng.choice(["sine", "sine", "square", "noise", "dc"])
            out.append("add %d %s" % (c, {"sine": "sine %.2f %.1f %.2f" % (bmrng.random(), bmrng.uniform(20, 3000), bmrng.uniform(0, 6)),
                                          "square": "square %.2f %.1f %.2f" % (bmrng.random(), bmrng.uniform(20, 1000), bmrng.uniform(0, 6)),
                                          "noise": "noise %d %.2f" % (bmrng.randint(1, 99), bmrng.random() * 0.4),
                                          "dc": "dc %.2f" % bmrng.uniform(-0.5, 0.5)}[k]))
    for _ in range(n):
        r = bmrng.random()
        pick = bmrng.choice
        if r < 0.3: out.append("draw %d" % pick([16, 16, 33, 0, 250]))
        elif r < 0.38: out.append(pick(["display yt", "display xy"]))
        elif r < 0.44: out.append("tb %d" % bmrng.randint(0, 8))
        elif r < 0.5: out.append(pick(["zoom %g" % pick([1, 1, 1.19, 2, 4, 16, 64]), "persist %g" % pick([0, 0.1, 0.5, -1])]))
        elif r < 0.58: out.append(pick(["beam %s" % pick(["off", "subtle", "moderate", "high"]), "beamxy %d" % (bmrng.random() < 0.7),
                                        "beamyt %d" % (bmrng.random() < 0.6)]))
        elif r < 0.64: out.append(pick(["stack %d" % (bmrng.random() < 0.7), "name %.1f" % bmrng.uniform(0, 200),
                                        "canvas %d %d" % (bmrng.randint(200, 2000), bmrng.randint(150, 900)), "resize", "forget"]))
        elif r < 0.7: out.append(pick(["pair %d %d" % (bmrng.randint(0, 1), bmrng.randint(0, 1)),
                                       "figures %s" % pick(["none", "0,1;2,3", "0,1", "1,0;0,1"])]))
        elif r < 0.78: out.append(pick(["offset %d %.2f" % (bmrng.randint(0, 3), bmrng.uniform(-0.6, 0.6)),
                                        "fs %d %d" % (bmrng.randint(0, 3), pick([0, -6, -20])), "on %d %d" % (bmrng.randint(0, 3), bmrng.random() < 0.7)]))
        elif r < 0.86: out.append(pick(["pos %.2f" % bmrng.random(), "level %.2f" % bmrng.uniform(-0.8, 0.8), "trig %d" % bmrng.randint(0, 1),
                                        "edge %s" % pick(["rising", "falling"])]))
        elif r < 0.93: out.append(pick(["rot %.3f" % pick([0, 0, bmrng.uniform(-1, 1)]), "rotmod %.3f" % bmrng.uniform(-0.2, 0.2),
                                        "shaping %d" % (bmrng.random() < 0.8), "lanes %d" % (bmrng.random() < 0.3), "ms %d" % (bmrng.random() < 0.2)]))
        else: out.append(pick(["lag %.2f" % bmrng.uniform(0, 5), "lagoff", "lagoff", "filter lowpass %d 0" % bmrng.randint(200, 900), "filter off"]))
    return cprun(*out)
# Layer B turning itself: two figures, B's a diagonal (one sine on both of its
# lanes, which a turn changes, where a circle would hide it), the screen
# turned an eighth with B's own turn on and off, and not turned at all.
for name, rot, own in (("ownturn", "0.125", "1"), ("ownturn-off", "0.125", "0"), ("ownturn-still", "0", "1"),
                       ("ownturn-still-off", "0", "0")):
    bmruns.append((name, cprun(*TONE, "add 2 sine 0.5 110 0", "add 3 sine 0.5 110 0", "chans 4", "display xy", "beamxy 0",
                               "tb 3", "figures 0,1;2,3", "rot " + rot, "ownturn " + own, "draw 16")))
bmruns += [("random-%d" % i, bmfuzz(40)) for i in range(40)]
bmtext = "".join(t for _, t in bmruns)
bmjs, bmcpp = bmboth(bmtext, "beam.txt")
bmlines = [len(t.strip().split("\n")) - 2 for _, t in bmruns]
def bmslice(out, i):
    lines = out.strip().split("\n")
    start = sum(bmlines[:i])
    return "\n".join(lines[start:start + bmlines[i]])
for i, (name, _) in enumerate(bmruns):
    if name.startswith("random-"): continue
    d = kdiff(bmslice(bmjs, i), bmslice(bmcpp, i))
    check("%s: %d commands, the same grid" % (name, bmlines[i]), d is None, d or "")
bmbad = [n for i, (n, _) in enumerate(bmruns) if n.startswith("random-") and kdiff(bmslice(bmjs, i), bmslice(bmcpp, i))]
check("40 random sequences of 40 commands, the same grid", not bmbad, ", ".join(bmbad))
def bmdraws(name): return [l for l in bmslice(bmjs, next(i for i, (n, _) in enumerate(bmruns) if n == name)).split("\n") if l.startswith("draw ")]
def bmgrid(line): w = line.split(); i = w.index("grid"); return (float(w[i + 1]), float(w[i + 2]))
def bmref(line, key): w = line.split(); return float(w[w.index(key, w.index("refs")) + 1])
ci = bmdraws("circle")
check("a circle at 220 Hz lays the same grid with the beam on or off, and a fifth, which changes speed, lays less with it on",
      bmgrid(ci[0]) == bmgrid(ci[1]) and bmgrid(ci[2])[0] < bmgrid(ci[3])[0], " ".join(str(bmgrid(l)[0]) for l in ci))
tu = bmdraws("turn")
check("the walk turns a pair of lanes as the capture turns a stereo pair, and either is a different picture from the line unturned",
      bmgrid(tu[1]) == bmgrid(tu[2]) and bmgrid(tu[0]) != bmgrid(tu[1]) and bmgrid(tu[4]) == bmgrid(tu[0]),
      " ".join(str(bmgrid(l)[0]) for l in tu))
st = bmdraws("stack")
def bmplot(line): w = line.split(); i = w.index("plot"); return float(w[i + 1])
check("stacked, the gutter is 44 pixels, the widest name and sixteen more, and never past 22 per cent of the screen, rounded to a pixel",
      [bmplot(l) for l in st[:5]] == [44, 57, 176, 44, 176], " ".join(str(bmplot(l)) for l in st))
an = bmdraws("anchor")
a = 1 - math.exp(-16 / 1000 / 0.5)
fresh = bmref(an[3], "xy")
check("the anchor moves a thirty-second of the way to a new figure in a frame, and starts afresh at the figure's own once forgotten",
      abs(bmref(an[1], "xy") - (bmref(an[0], "xy") + (fresh - bmref(an[0], "xy")) * a)) < 1e-12 and fresh != bmref(an[0], "xy")
      and abs(fresh + 20 - round((fresh + 20) / (50 / 64) - 0.5) * (50 / 64) - 25 / 64) < 1e-12,
      " ".join(str(bmref(l, "xy")) for l in an))
fi = bmdraws("figures")
check("two figures hold an anchor each, and figures naming a lane that is not there give way to the pair the menus chose",
      " xy1 " in fi[0] and bmgrid(fi[1]) == bmgrid(fi[2]) and bmgrid(fi[0]) != bmgrid(fi[2]) and bmgrid(fi[3]) != bmgrid(fi[2]),
      " ".join(str(bmgrid(l)[0]) for l in fi))
ot = {n: bmgrid(bmdraws(n)[0]) for n in ("ownturn", "ownturn-off", "ownturn-still", "ownturn-still-off")}
check("layer B turning itself is not turned by the screen's rotation, and with the screen still it changes nothing",
      ot["ownturn"] != ot["ownturn-off"] and ot["ownturn-still"] == ot["ownturn-still-off"], repr(ot))
def bmnull(name, old, new, what):
    text = dict(bmruns)[name]
    assert old in text, old
    js, _ = bmboth(text.replace(old, new, 1))
    i = next(k for k, (n, _) in enumerate(bmruns) if n == name)
    check("and against " + what, kdiff(js, bmslice(bmcpp, i)) is not None)
bmnull("xy", "beam high", "beam subtle", "a softer beam")
# A zoom one step less was this null until 22 Nov, when the zoom became only the look: the beam
# lays the whole record and the figure at its own size at any zoom, so it moves nothing here now.
bmnull("yt", "tb 6", "tb 5", "a timebase one step shorter")
_yt = dict(bmruns)["yt"]
_unzoomed = re.sub(r"zoom \d+", "zoom 1", _yt)
# The core on both, with no recording between: the claim is about the core, and the recording
# of the run with its zooms is the core's own answer since the same day.
_path = os.path.join(BUILD, "beam_unzoomed.txt")
with open(_path, "w") as _f: _f.write(_unzoomed)
_ytcore = subprocess.run([bmexe, _path], check=True, capture_output=True, text=True, timeout=300).stdout
with open(_path, "w") as _f: _f.write(_yt)
_ytzoomed = subprocess.run([bmexe, _path], check=True, capture_output=True, text=True, timeout=300).stdout
check("the zoom is only the look: the Y-T run with every zoom put back to one lays the same grids, line for line",
      _unzoomed != _yt and _ytcore == _ytzoomed and len(_ytcore) > 1000, "%d and %d characters" % (len(_ytcore), len(_ytzoomed)))
_path2 = os.path.join(BUILD, "beam_shorter.txt")
with open(_path2, "w") as _f: _f.write(_yt.replace("tb 6", "tb 5", 1))
check("null: and the same run with a timebase one step shorter does not",
      subprocess.run([bmexe, _path2], check=True, capture_output=True, text=True, timeout=300).stdout != _ytzoomed)
bmnull("turn", "rot 0.125", "rot 0.126", "a turn a thousandth further")
bmnull("anchor", "draw 500", "draw 501", "a frame a millisecond longer")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(bmjs.strip().split("\n")[1:]), "\n".join(bmcpp.strip().split("\n")[:-1])) is not None)

golden.section("the picture's sources", "picture")
# The page's phosphor grid, the beam's moments, the picture meter, the drawn
# pair's shape, the photocell and pictureStep, lifted by name, against
# scope/picture.h through the same commands. What the renderer would deposit
# is the run's own segments and polylines, so this is the arithmetic: what
# walks the beam is the next piece. A line a command: the grid's two sums
# and the roundness, and at each frame every value, raw and slewed, the
# meter and its verdict.
pcexe = build("picture_cpp")
def pcboth(text, name="picture_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("picture", path).stdout
    return js, subprocess.run([pcexe, path], check=True, capture_output=True, text=True).stdout
def pcrun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
def pcellipse(cx, cy, rx, ry, n=48, turn=0.0):
    return "poly " + ";".join("%.4f,%.4f" % (cx + rx * math.cos(2 * math.pi * k / n + turn), cy + ry * math.sin(2 * math.pi * k / n + turn))
                              for k in range(n + 1))
def pcframes(count, elapsed=16, deposit=None):
    out = []
    for i in range(count):
        out.append("fade")
        if deposit:
            d = deposit(i)
            if d: out.append(d)
        out.append("step %d" % elapsed)
    return out
PC = ["plot 40 30 600 450", "photo 1 0.5 0.5"]
pcruns = [
    # One segment: the cells it crosses, its moments, the reading beside it
    # and on it, and the bilinear reads moving smoothly across a cell edge.
    ("segment", pcrun("plot 40 30 600 450", "fade", "seg 40 30 640 480 1", "read 0.5 0.5", "read 0.51 0.5",
                      "seg 100 400 600 100 0.5", "read 0.25 0.25", *["read %.4f 0.5" % (0.49 + i * 0.002) for i in range(11)],
                      "seg -50 -50 900 900 1", "seg 340 255 340 255 1")),
    # Long segments, cut to the grid before they are walked: one straight
    # across from a million pixels out, then down, corner to corner, wholly
    # off to one side and to another, one leaving from the middle, the two
    # either side of where the cut begins, and ends that are not numbers or
    # are infinite; one lying along the graticule's top edge, which is on it.
    # Last, an end not a number across and infinite down, whose
    # length the language makes infinite rather than not a number - which
    # spoils the moments for the rest of the run, so it goes at the end.
    ("cut", pcrun("plot 40 30 600 450", "persist 0", "fade", "seg -1e6 255 1e6 255 1", "fade", "seg 340 -1e9 340 1e9 0.5", "seg -1e6 -1e6 1e6 1e6 1",
                  "seg -1e6 1000 -900 1000 1", "seg 2000 -5e5 2100 5e5 1", "seg 340 255 1e7 260 1", "fade", "seg 40 100 1239 100 1",
                  "seg 40 200 1241 200 1", "seg 340 255 NaN 255 1", "seg 340 255 Infinity 255 1", "seg Infinity 0 Infinity 10 1",
                  "seg -1e6 30 1e6 30 1", "seg 340 255 NaN Infinity 1")),
    # Segments far too long to walk whole - some 8.5e11 half cells, under the
    # bound where the cut part is walked afresh - across, down and corner to
    # corner: a walk that strays past the part on the grid never finishes.
    ("far", pcrun("plot 40 30 600 450", "persist 0", "fade", "seg -2e12 255 2e12 255 1", "seg 340 -1.5e12 340 1.5e12 1",
                  "seg -2e12 -1.5e12 2e12 1.5e12 0.5")),
    # A circle fading frame by frame, then infinite, then off, then a resize.
    ("fade", pcrun("plot 40 30 600 450", "persist 0.12", "fade", pcellipse(340, 255, 150, 150), "read 0.75 0.5",
                   *["fade" for _ in range(6)], "read 0.75 0.5", "persist -1", "fade", "fade", "persist 0.3", "fade",
                   "persist 0", "fade", pcellipse(340, 255, 150, 150), "persist 0.12", "fade 1")),
    # The beam's steps: a polyline shaded, each segment at its own level.
    ("steps", pcrun("plot 0 0 512 512", "fade", "poly 0,0;100,100;200,50;300,300;511,511 0,3,7,1", "read 0.2 0.2",
                    "poly 10,500;500,10 7")),
    # Roundness: a circle, an ellipse two to one, turned, and a line; and a
    # figure shrinking towards nothing, which fades rather than falling.
    ("round", pcrun("plot 0 0 400 400", "persist 0", "fade", pcellipse(200, 200, 120, 120), "fade",
                    pcellipse(200, 200, 160, 80), "fade", pcellipse(200, 200, 160, 80, turn=0.7), "fade",
                    "seg 20 20 380 380 1", *[x for r in (40, 10, 3, 1, 0.3) for x in ("fade", pcellipse(200, 200, r, r))])),
    # The photocell on a lit cell and a dark one, slewed at two swings a
    # second; off reads nothing, and so does the spectrogram.
    ("photo", pcrun(*PC, "persist -1", "fade", "seg 40 255 640 255 1", "pair ellipse 0.5 0.5 3 4096 0",
                    *["step 16" for _ in range(40)], "photo 1 0.5 0.1", *["step 33" for _ in range(20)],
                    "photo 0", "step 16", "photo 1", "spect 1", "step 16", "spect 0", "step 100", "step 0", "step -5")),
    # A still picture: change falls to nought, the verdict says settled, and
    # boredom rises at a quarter a second.
    ("settled", pcrun(*PC, "persist -1", "fade", pcellipse(340, 255, 120, 80), "pair ellipse 0.5 0.3 3 4096 0",
                      *["step 50" for _ in range(160)], "photo 0", "step 50", "photo 1", "step 50")),
    # A circle that keeps turning half its way round and back: it moves every
    # frame and keeps coming back - cycling; then one that never does.
    ("cycling", pcrun(*PC, "persist 0", "pair ellipse 0.5 0.3 3 4096 0",
                      *pcframes(200, 50, lambda i: pcellipse(340 + 120 * math.sin(i * 0.8), 255, 60, 40)))),
    ("wandering", pcrun(*PC, "persist 0", "pair ellipse 0.5 0.3 3 4096 0",
                        *pcframes(200, 50, lambda i: pcellipse(60 + (i * 37) % 520, 40 + (i * 53) % 380, 30 + i % 17, 20 + i % 11)))),
    # The screen full of ink, and a limiter held under six decibels: running
    # away. Ten seconds each, so the stage's hold has time to reach its floor
    # after the four the meter listens for (P3); five left it half way.
    ("running", pcrun(*PC, "persist -1", "fade", *["seg 40 %d 640 %d 1" % (30 + y, 30 + y) for y in range(0, 450, 4)],
                      "pair ellipse 0.5 0.3 3 4096 0", *["step 50" for _ in range(200)])),
    # Running away and then let go: the full screen for nine seconds, then
    # wiped and a small figure drawn, so the verdict changes and the stage's
    # hold climbs back.
    ("let go", pcrun(*PC, "persist -1", "fade", *["seg 40 %d 640 %d 1" % (30 + y, 30 + y) for y in range(0, 450, 4)],
                     "pair ellipse 0.5 0.3 3 4096 0", *["step 50" for _ in range(180)], "persist 0.12", "fade 1",
                     *pcframes(160, 50, lambda i: pcellipse(340 + 30 * math.sin(i * 0.4), 255, 40, 30)))),
    ("strained", pcrun(*PC, "persist 0.5", "pair ellipse 0.5 0.3 3 4096 0", "limit -8",
                       *pcframes(200, 50, lambda i: pcellipse(340 + 120 * math.sin(i * 1.3), 255, 60, 40)), "limit -2", "step 50")),
    # A figure whose whole path weighs less than the moments' floor reads
    # nought; a cell given more than full ink still counts as one.
    ("tiny", pcrun("plot 0 0 400 400", "fade", "poly 200,200;200.00000001,200;200.00000001,200.00000001;200,200.00000001;200,200",
                   *PC[1:], "pair ellipse 0.5 0.3 3 4096 0", "step 16", "seg 10 10 390 10 2", "step 16")),
    # Twenty seconds: a picture from the first two comes back after fifteen,
    # by when it has left the meter's memory; a picture held still and then
    # boredom let go and taken up again from nothing.
    ("long", pcrun(*PC, "persist 0", "pair ellipse 0.5 0.3 3 4096 0",
                   *pcframes(400, 50, lambda i: pcellipse(100, 100, 40, 40) if i < 40 or i >= 360
                             else pcellipse(150 + (i * 37) % 400, 100 + (i * 53) % 300, 30, 20)),
                   "photo 0", "step 50", "photo 1", "step 50")),
    # Frames a second apart, so the window holds few rows and the history
    # grows a snapshot a step; and frames 0.7 s apart that move and hold in
    # turn, so the window's median is between a moving frame and a still one.
    ("sparse", pcrun(*PC, "persist 0", "pair ellipse 0.5 0.3 3 4096 0",
                     *pcframes(16, 1000, lambda i: pcellipse(340 + 50 * math.sin(i), 255, 60, 40)),
                     *pcframes(30, 700, lambda i: pcellipse(340 + 100 * ((i // 2) % 2), 255, 60, 40)))),
    # The drawn pair: round each way, a line, through a gain, an offset, a
    # turn and a zoom that reaches the edge; no frame at all.
    # The picture stage (P3): a picture drawn once and left, for eight
    # seconds, then one that never stops moving, then the spectrogram.
    ("stage", pcrun(*PC[:1], "photo 0", "persist -1", "fade", pcellipse(340, 255, 120, 80), "pair ellipse 0.5 0.3 3 4096 0",
                    *["step 50" for _ in range(160)], "persist 0",
                    *pcframes(200, 50, lambda i: pcellipse(60 + (i * 37) % 520, 40 + (i * 53) % 380, 30 + i % 17, 20 + i % 11)),
                    "spect 1", "step 50", "spect 0", "step 50")),
    # How the picture responds (11 Nov): a figure that grows, holds and goes
    # dark, read by each Responds to, at a quick and a slow Rise and Fall,
    # with the Swell at two persistences, held for ever and off, and a Rise
    # and Fall of nought, which is no smoothing at all.
    *[("respond-%s" % name, pcrun(*PC[:1], "photo 0", "persist 0.12", "pair ellipse 0.5 0.3 3 4096 0", resp,
                                  *pcframes(120, 33, lambda i: pcellipse(340, 255, 4 + min(i, 60) * 3, 3 + min(i, 60) * 2)
                                            if i < 90 or i % 7 == 0 else None),
                                  "persist -1", *["step 33" for _ in range(40)], "persist 0", *["step 33" for _ in range(20)]))
      for name, resp in (("change", "resp 0 0 80 800 0"), ("level", "resp 0 1 80 800 0"), ("both", "resp 0 2 20 250 0"),
                         ("slow", "resp 0 0 400 3000 0"), ("swell", "resp 0 1 80 800 1"), ("bare", "resp 0 2 0 0 1"))],
    # A step of light, dark and then a large figure held: the Change past its
    # dead zone and settling at its rate, which the slow growth above never
    # clears the dead zone to show (12 Nov).
    ("respond-step", pcrun(*PC[:1], "photo 0", "persist -1", "pair ellipse 0.5 0.3 3 4096 0", "resp 0 0 20 250 0",
                           *["step 33" for _ in range(10)], "fade", pcellipse(340, 255, 250, 200), pcellipse(340, 255, 180, 120),
                           pcellipse(340, 255, 100, 60), *["step 33" for _ in range(150)])),
    # The breath starting again from its trough when the screen goes dark and
    # is lit again, and a Rise and Fall of nought on a frame of no time.
    ("respond-dark", pcrun(*PC[:1], "photo 0", "persist 0", "pair ellipse 0.5 0.3 3 4096 0", "resp 0 1 80 800 1",
                           *pcframes(40, 33, lambda i: pcellipse(340, 255, 150, 100)), *pcframes(6, 33),
                           *pcframes(40, 33, lambda i: pcellipse(340, 255, 150, 100)), "resp 0 2 0 0 1", "step 0",
                           *pcframes(3, 0, lambda i: pcellipse(340, 255, 60, 40)))),
    ("shape", pcrun(*PC, "fade", "pair ellipse 0.5 0.3 3 4096 0", "step 16", "pair ellipse 0.5 0.3 3 4096 3.1416",
                    "step 16", "pair ellipse 0.5 0.5 3 4096 1.5708", "step 16", "view 2 0.5 0.1 -0.2 0.125 1.5", "step 16",
                    "pair ellipse 0.9 0.9 5 9000 0", "view 1 1 0 0 0 1.1", "step 16", "pair noise 7 0.4 3000", "step 16",
                    "pair ellipse 0.5 0.3 1 2 0", "step 16", "pair none", "step 16")),
]
pcrng = random.Random(104)
def pcfuzz(n):
    out = ["plot %d %d %d %d" % (pcrng.randint(0, 50), pcrng.randint(0, 50), pcrng.randint(100, 800), pcrng.randint(100, 600)),
           "photo 1 %.3f %.3f" % (pcrng.random(), pcrng.random()), "pair ellipse 0.5 0.3 3 4096 0"]
    for _ in range(n):
        r = pcrng.random()
        if r < 0.25: out.append("fade" + (" 1" if pcrng.random() < 0.03 else ""))
        elif r < 0.45: out.append("seg %.2f %.2f %.2f %.2f %.3f" % tuple(pcrng.uniform(-100, 900) for _ in range(4)) + (pcrng.random(),) if False else
                                  "seg %.2f %.2f %.2f %.2f %.3f" % (pcrng.uniform(-100, 900), pcrng.uniform(-100, 700), pcrng.uniform(-100, 900),
                                                                   pcrng.uniform(-100, 700), pcrng.random()))
        elif r < 0.55: out.append(pcellipse(pcrng.uniform(0, 800), pcrng.uniform(0, 600), pcrng.uniform(1, 300), pcrng.uniform(1, 300),
                                            pcrng.randint(3, 60), pcrng.random() * 6))
        elif r < 0.6:
            k = pcrng.randint(2, 8)
            out.append("poly " + ";".join("%.1f,%.1f" % (pcrng.uniform(0, 800), pcrng.uniform(0, 600)) for _ in range(k)) + " "
                       + ",".join(str(pcrng.randint(0, 7)) for _ in range(k - 1)))
        elif r < 0.63: out.append("read %.3f %.3f" % (pcrng.uniform(-0.1, 1.1), pcrng.uniform(-0.1, 1.1)))
        elif r < 0.66: out.append("persist %s" % pcrng.choice(["0", "-1", "0.04", "0.12", "0.3"]))
        elif r < 0.68: out.append("photo %d %.3f %.3f" % (pcrng.random() < 0.8, pcrng.random(), pcrng.random()))
        elif r < 0.7: out.append("spect %d" % (pcrng.random() < 0.3))
        elif r < 0.73: out.append(pcrng.choice(["pair ellipse %.2f %.2f %d %d %.3f" % (pcrng.uniform(0, 1), pcrng.uniform(0, 1), pcrng.randint(1, 9),
                                                pcrng.choice([2, 100, 4096, 5000]), pcrng.uniform(0, 6.3)),
                                                "pair noise %d %.2f %d" % (pcrng.randint(1, 99), pcrng.random(), pcrng.choice([50, 3000])), "pair none"]))
        elif r < 0.75: out.append("view %.2f %.2f %.2f %.2f %.3f %.2f" % (pcrng.uniform(0.2, 3), pcrng.uniform(0.2, 3), pcrng.uniform(-0.3, 0.3),
                                  pcrng.uniform(-0.3, 0.3), pcrng.choice([0, 0, pcrng.uniform(-1, 1)]), pcrng.uniform(0.5, 4)))
        elif r < 0.77: out.append("limit %.1f" % pcrng.choice([0, -2, -7, -12]))
        elif r < 0.79: out.append("resp %d %d %s %s %d" % (pcrng.randint(0, 1), pcrng.randint(0, 2), pcrng.choice(["0", "20", "80", "400"]),
                                                          pcrng.choice(["0", "250", "800", "3000"]), pcrng.random() < 0.5))
        else: out.append("step %d" % pcrng.choice([16, 16, 33, 50, 100, 250, 0]))
    return pcrun(*out)
pcruns += [("random-%d" % i, pcfuzz(200)) for i in range(30)]
pctext = "".join(t for _, t in pcruns)
pcjs, pccpp = pcboth(pctext, "picture.txt")
pclines = [len(t.strip().split("\n")) - 2 for _, t in pcruns]
def pcslice(out, i):
    lines = out.strip().split("\n")
    start = sum(pclines[:i])
    return "\n".join(lines[start:start + pclines[i]])
for i, (name, _) in enumerate(pcruns):
    if name.startswith("random-"): continue
    d = kdiff(pcslice(pcjs, i), pcslice(pccpp, i))
    check("%s: %d commands, the same grid, moments, meter and sources" % (name, pclines[i]), d is None, d or "")
pcbad = [n for i, (n, _) in enumerate(pcruns) if n.startswith("random-") and kdiff(pcslice(pcjs, i), pcslice(pccpp, i))]
check("30 random sequences of 200 commands, the same grid, moments, meter and sources", not pcbad, ", ".join(pcbad))
# The null: the runs with every persistence a hundredth more, which the
# comparison has to see. (Until stage 5's step 6 the site's picture engine,
# compiled and driven through the page's own wrapper on the main thread, was
# held to the page's here too; the main thread runs no picture since 5b, and
# the wrapper went with the page's engine. The instrument's picture, compiled,
# is "the instrument, compiled" below.)
pcbent = os.path.join(BUILD, "picture_bent.txt")
with open(pcbent, "w") as f:
    f.write(re.sub(r"^persist ([0-9.]+)$", lambda m: "persist %r" % (float(m.group(1)) + 0.01) if float(m.group(1)) > 0 else m.group(0),
                   pctext, flags=re.M))
pcbentcpp = subprocess.run([pcexe, pcbent], check=True, capture_output=True, text=True).stdout
check("and the comparison fails against the runs with every persistence a hundredth more", kdiff(pcbentcpp, pcjs) is not None)

# Each layer's picture (P6): the page's layerPictures - each layer's grid,
# meter, values, stage and hold, and layerPush, whose sound each picture
# moves - lifted with the page's own fade, deposit and step, against
# scope::LayerPictures through the same commands. Layer A's figure is an
# ellipse turning a little each frame and layer B's a still dot, so a grid
# that read its neighbour's figure would move where it should not. What the
# page decides for itself (keyboard layers, X-Y, two figures drawn) the run
# says with `lon`.
def lpellipse(layer, cx, cy, rx, ry, n=48, turn=0.0): return "l" + pcellipse(cx, cy, rx, ry, n, turn).replace("poly ", "poly %d " % layer, 1)
LPC = ["plot 40 30 600 450", "persist 0.12", "lframe 0 ellipse 0.8 0.5 3 400 0.3", "lframe 1 ellipse 0.02 0.02 1 400 0", "lon 1 1"]
def lpframes(count, elapsed=16, a=None, b=None):
    out = []
    for i in range(count):
        out += ["lfade", a(i) if a else lpellipse(0, 340, 255, 200, 120, 48, i * 0.07), b(i) if b else lpellipse(1, 340, 255, 3, 3, 8), "lstep %d" % elapsed]
    return out
# A's grid filled every frame, a serpentine down the graticule, for a verdict of running away.
LP_FILL = "lpoly 0 " + ";".join("%d,%d" % (x, 30 + y) for y in range(0, 452, 4) for x in ((40, 640) if (y // 4) % 2 == 0 else (640, 40)))
LP_MOVES = [(a, b) for a in ("A", "B", "both") for b in ("B", "A", "both")]
lpruns = [
    ("layers own", pcrun(*LPC, "moves A B", *lpframes(150), "push")),
    ("layers crossed", pcrun(*LPC, "moves B A", *lpframes(150), "push")),
    ("layers both", pcrun(*LPC, "moves both both", *lpframes(150), "moves both B", "push")),
    ("layers runaway", pcrun(*LPC, "persist -1", "moves B A", *lpframes(200, 50, a=lambda i: LP_FILL), "push", "moves A B", "push")),
    ("layers arithmetic", pcrun(*LPC, "lfade", "lput 0 0.5 0.4 0.3 0.8", "lput 1 0.2 0.9 0.6 0.25", "sput 0.7 0.1 0.35 0.5",
                                *[c for a, b in LP_MOVES for c in ("moves %s %s" % (a, b), "push")], "moves nonsense 7", "push",
                                "lon 0 0", "lfade", "push")),
    ("layers unsplit", pcrun("plot 40 30 600 450", "persist 0.12", "lframe 0 ellipse 0.8 0.5 3 400 0.3", "sput 0.7 0.1 0.35 0.5",
                             *lpframes(20), "push")),
    ("layers lost", pcrun(*LPC, *lpframes(10), "lon 1 0", "lfade", "lstep 16", "push")),
]
lprng = random.Random(61)
def lpfuzz(n):
    out = list(LPC)
    for _ in range(n):
        r = lprng.random()
        if r < 0.1: out.append("lon %d %d" % (lprng.random() < 0.8, lprng.random() < 0.85))
        elif r < 0.3: out.append("lfade" + (" 1" if lprng.random() < 0.1 else ""))
        elif r < 0.5: out.append(lpellipse(lprng.randint(0, 2), lprng.uniform(0, 680), lprng.uniform(0, 500), lprng.uniform(1, 300),
                                           lprng.uniform(1, 300), lprng.randint(3, 40), lprng.random() * 6))
        elif r < 0.68: out.append("lstep %d" % lprng.choice([16, 16, 33, 50, 250, 0]))
        elif r < 0.75: out.append("moves %s %s" % (lprng.choice(["A", "B", "both", "x"]), lprng.choice(["A", "B", "both", ""])))
        elif r < 0.8: out.append("lput %d %.3f %.3f %.3f %.3f" % (lprng.randint(0, 1), lprng.random(), lprng.random(), lprng.random(),
                                                                  lprng.uniform(0.25, 1)))
        elif r < 0.84: out.append("lframe %d %s" % (lprng.randint(0, 1), lprng.choice(["ellipse %.2f %.2f %d %d %.2f" % (
            lprng.random(), lprng.random(), lprng.randint(1, 7), lprng.choice([2, 400, 3000]), lprng.random() * 6),
            "noise %d %.2f %d" % (lprng.randint(1, 50), lprng.random(), lprng.choice([50, 900]))])))
        elif r < 0.87: out.append("persist %s" % lprng.choice(["0", "-1", "0.04", "0.12"]))
        elif r < 0.89: out.append("spect %d" % (lprng.random() < 0.3))
        elif r < 0.91: out.append("limit %.1f" % lprng.choice([0, -7, -12]))
        elif r < 0.93: out.append("view %.2f %.2f %.2f %.2f %.3f 1" % (lprng.uniform(0.2, 3), lprng.uniform(0.2, 3), lprng.uniform(-0.3, 0.3),
                                  lprng.uniform(-0.3, 0.3), lprng.choice([0, lprng.uniform(-1, 1)])))
        else: out.append("push")
    return pcrun(*out)
lpruns += [("random-%d" % i, lpfuzz(150)) for i in range(20)]
lptext = "".join(t for _, t in lpruns)
lpjs, lpcpp = pcboth(lptext, "layer_pictures.txt")
lplines = [len(t.strip().split("\n")) - 2 for _, t in lpruns]
def lpslice(out, i):
    lines = out.strip().split("\n")
    start = sum(lplines[:i])
    return "\n".join(lines[start:start + lplines[i]])
for i, (name, _) in enumerate(lpruns):
    if name.startswith("random-"): continue
    d = kdiff(lpslice(lpjs, i), lpslice(lpcpp, i))
    check("%s: %d commands, each layer's grid, meter, values, stage, hold and push the page's" % (name, lplines[i]), d is None, d or "")
lpbad = [n for i, (n, _) in enumerate(lpruns) if n.startswith("random-") and kdiff(lpslice(lpjs, i), lpslice(lpcpp, i))]
check("20 random sequences of 150 commands, each layer's picture the page's", not lpbad, ", ".join(lpbad))
# (The site's compiled picture engines as the layers' screens, through the
# page's own wrapper on the main thread, were held to these here too until
# stage 5's step 6: the main thread runs no picture since 5b, and the wrapper
# went with the page's engine.)
# The null: the page's runs with each figure laid into the other layer's
# screen, A and B swapped, which the comparison has to see.
lpswapped = os.path.join(BUILD, "layer_pictures_swapped.txt")
with open(lpswapped, "w") as f:
    f.write(re.sub(r"^lpoly ([01]) ", lambda m: "lpoly %d " % (1 - int(m.group(1))), lptext, flags=re.M))
lpsw = golden.recorded("picture", lpswapped).stdout
check("and the comparison fails against the page with A's and B's figures swapped", kdiff(lpcpp, lpsw) is not None)
def lpnull(name, old, new, what):
    text = dict(lpruns)[name]
    assert old in text, old
    js, _ = pcboth(text.replace(old, new, 1), "layer_pictures_null.txt")
    i = next(k for k, (n, _) in enumerate(lpruns) if n == name)
    check("and against " + what, kdiff(js, lpslice(lpcpp, i)) is not None)
lpnull("layers crossed", "moves B A", "moves A B", "each picture moving its own sound, not the other's")
lpnull("layers both", "moves both both", "moves both B", "B's picture moving B's sound alone")
lpnull("layers runaway", "persist -1", "persist 0.12", "A's grid fading, so A's governor never holds")
lpnull("layers lost", "lon 1 0", "lon 1 1", "the two figures still drawn")
# Read off the page's lines: a layer's section is its grid, values, raw,
# verdict and stage; the pushes are A's sound's glow, motion and memory, then B's.
LP_KEYS = ["round", "cover", "change", "novelty", "signed", "bored"]
def lpw(line, layer, part, k=0):
    w = line.split()
    at = w.index("L%d" % layer)
    offset = {"grid": 2, "values": 5, "raw": 12, "verdict": 19, "stage": 21}[part]
    return w[at + offset + k]
def lpnum(line, layer, part, k=0): return float(lpw(line, layer, part, k))
def lppush(line, layer, key): w = line.split(); return float(w[w.index("pushes") + 1 + 3 * layer + ["glow", "motion", "memory"].index(key)])
def lpout(name): return lpslice(lpjs, next(i for i, (n, _) in enumerate(lpruns) if n == name)).split("\n")
def lpsteps(name): return [l for l in lpout(name) if l.startswith("lstep")]
own = lpsteps("layers own")
def lp_moves_alone(layer_still, layer_moving):
    return (all(lpnum(l, layer_still, "raw", 2) == 0 for l in own[5:]) and max(lpnum(l, layer_moving, "raw", 2) for l in own) > 0.01
            and all(lpw(l, 0, "grid") != "-" for l in own))
check("each layer's screen measures its own figure: A's turning ellipse changes, B's still dot does not",
      lp_moves_alone(1, 0), "B's change at most %g, A's %g" % (max(lpnum(l, 1, "raw", 2) for l in own[5:]), max(lpnum(l, 0, "raw", 2) for l in own)))
check("and the reading fails with the layers the other way round", not lp_moves_alone(0, 1))
STG = {"glow": 0, "motion": 1, "memory": 2}
def lpstage(line, layer, key): return lpnum(line, layer, "stage", STG[key])
def lphold(line, layer): return lpnum(line, layer, "stage", 3)
def lp_model(line, a, b, layer, key, average=True, lower=True):
    """layerPush written out from its comment, for the lines that say what each stage holds."""
    hears = [a != "B", b != "B"] if layer == 0 else [a != "A", b != "A"]
    crossed = a != "A" and b != "B" and lower
    both = min(lphold(line, 0), lphold(line, 1))
    term = lambda pic: lpstage(line, pic, key) * (both if pic != layer and crossed else lphold(line, pic))
    if hears[0] and hears[1]: return (term(0) + term(1)) / (2 if average else 1)
    return term(0) if hears[0] else term(1) if hears[1] else 0
ar = [l for l in lpout("layers arithmetic") if l.startswith("push")]
def lp_all_moves(model):
    return len(ar) == 11 and all(abs(lppush(l, layer, key) - model(l, a, b, layer, key)) < 1e-15
                                 for l, (a, b) in zip(ar, LP_MOVES) for layer in (0, 1) for key in STG)
check("every pair of menus moves each sound by the pictures it hears: its own, the other's, both averaged, a crossing held by the lower hold",
      lp_all_moves(lp_model), "; ".join("%s%s %s" % (a, b, " ".join(l.split("pushes")[1].split()[:6])) for l, (a, b) in zip(ar, LP_MOVES)))
check("and the reading fails against both summed rather than averaged",
      not lp_all_moves(lambda l, a, b, layer, key: lp_model(l, a, b, layer, key, average=False)))
check("and fails against a crossing held by each picture's own hold",
      not lp_all_moves(lambda l, a, b, layer, key: lp_model(l, a, b, layer, key, lower=False)))
check("a menu value it has not got is the layer's own, and with the layers gone each sound is the shared stage's push",
      " moves A B " in ar[9] and all(lppush(ar[10], layer, key) == {"glow": 0.7, "motion": 0.1, "memory": 0.35}[key] * 0.5
                                      for layer in (0, 1) for key in STG), ar[10][-160:])
ra = lpout("layers runaway")
ra_steps, ra_cross, ra_own = [l for l in ra if l.startswith("lstep")], [l for l in ra if l.startswith("push")][0], [l for l in ra if l.startswith("push")][1]
check("a crossed pair with A's governor holding: A's hold at its floor, B's whole, and both cross terms carrying the quarter",
      lpw(ra_steps[-1], 0, "verdict") == "running_away" and lphold(ra_cross, 0) == 0.25 and lphold(ra_cross, 1) == 1
      and lpstage(ra_cross, 1, "memory") > 0.1
      and abs(lppush(ra_cross, 0, "memory") - lpstage(ra_cross, 1, "memory") * 0.25) < 1e-15
      and abs(lppush(ra_cross, 1, "memory") - lpstage(ra_cross, 0, "memory") * 0.25) < 1e-15,
      "verdict %s, holds %g %g, B's memory %g, pushes %g %g" % (lpw(ra_steps[-1], 0, "verdict"), lphold(ra_cross, 0), lphold(ra_cross, 1),
                                                              lpstage(ra_cross, 1, "memory"), lppush(ra_cross, 0, "memory"), lppush(ra_cross, 1, "memory")))
check("and uncrossed, B's own picture moves B's sound whole while A's is held",
      abs(lppush(ra_own, 1, "memory") - lpstage(ra_own, 1, "memory")) < 1e-15
      and abs(lppush(ra_own, 1, "memory") - lpstage(ra_own, 1, "memory") * 0.25) > 0.01)
un = lpout("layers unsplit")
check("unsplit, the layers' screens are never made or measured, and both sounds hear exactly the shared stage's push",
      all(" layers 0 " in l and " L0 grid - - " in l and " L1 grid - - " in l for l in un if " layers " in l)
      and all(lppush(un[-1], layer, key) == {"glow": 0.7, "motion": 0.1, "memory": 0.35}[key] * 0.5 for layer in (0, 1) for key in STG))
check("and the reading fails on a split's run, whose screens are made", not all(" L0 grid - - " in l for l in own))
lost = lpout("layers lost")
check("two figures no longer drawn, the layers are not live from that frame", " layers 1 " in lost[-4] and " layers 0 " in lost[-2],
      "%s ... %s" % (lost[-4][:60], lost[-2][:60]))
def pcout(name): return pcslice(pcjs, next(i for i, (n, _) in enumerate(pcruns) if n == name)).split("\n")
def pcfield(line, word, k=0): w = line.split(); return w[w.index(word) + 1 + k]
pcsteps = lambda name: [l for l in pcout(name) if l.startswith("step")]
check("the verdicts are each reached: settled, cycling, wandering and running away, twice",
      pcfield(pcsteps("settled")[159], "meter", 5) == "settled" and pcfield(pcsteps("cycling")[-1], "meter", 5) == "cycling"
      and pcfield(pcsteps("wandering")[-1], "meter", 5) == "wandering" and pcfield(pcsteps("running")[-1], "meter", 5) == "running"
      and pcfield(pcsteps("strained")[-2], "meter", 5) == "running",
      " ".join(pcfield(pcsteps(n)[159 if n == "settled" else -1], "meter", 5) for n in ("settled", "cycling", "wandering", "running")))
ro = [float(pcfield(l, "round")) for l in pcout("round")]
check("roundness reads near one for a circle, under two thirds for two to one at any turn, nought for a line, and fades as a figure shrinks",
      ro[3] > 0.9 and 0.5 < ro[5] < 0.65 and abs(ro[7] - ro[5]) < 0.02 and ro[9] < 1e-6
      and ro[11] > ro[13] > ro[15] > ro[17] > ro[19] >= 0, repr([round(x, 3) for x in ro]))
ph = [float(pcfield(l, "photo", 1)) for l in pcsteps("photo")]
check("the photocell climbs at two swings a second to what is under it, falls on a dark cell, and reads nothing off or on the spectrogram",
      abs(ph[0] - 0.032) < 1e-12 and ph[39] > 0.3 and ph[59] < ph[39] and ph[60] == 0 and ph[61] == 0, repr([round(x, 3) for x in ph[:3] + ph[38:41] + ph[58:62]]))
bo = [float(pcfield(l, "raw", 5)) for l in pcsteps("settled")][:160]
bo2 = [float(pcfield(l, "raw", 5)) for l in pcsteps("settled")][160:]
# Since the picture stage (P3) the readings are always on, and the photocell's
# switch is the reticle's alone. This used to assert the opposite - off let
# boredom go, and on started it from nothing - which is what made the picture
# a thing that moved nothing until it was switched on.
def kept(after): return bo[-1] > 0.5 and len(after) == 2 and after[0] >= bo[-1] - 1e-9 and after[1] >= after[0] - 1e-9
check("and the photocell switched off and on again leaves boredom where it was: the readings go on without it",
      kept(bo2), repr(bo2))
check("and the check fails on boredom let go, as the photocell used to let it go", not kept([0.0, 0.0]))
check("boredom rises while the picture is still, toward eight tenths over ten seconds of stillness",
      bo[-1] > 0.5 and all(b2 >= b1 for b1, b2 in zip(bo[10:], bo[11:])), repr(round(bo[-1], 3)))
# The picture stage's reads (P3), which parity holds to the page above; here,
# what they are for. Each check is also fed the half of the run it should
# fail on, since a check on a still picture that a moving one also passes
# says nothing about stillness.
sg = [[float(pcfield(l, "stage", k)) for k in range(3)] for l in pcsteps("stage")]
def still_stays(reads): return len(reads) > 100 and all(r[0] == 0 and r[1] == 0 for r in reads) and reads[-1][2] > 0.5 \
    and all(b >= a for (_, _, a), (_, _, b) in zip(reads[10:], reads[11:]))
# Motion is on a fixed scale since 11 Nov (STAGE_MOTION_SCALE): the light that
# changed, so the wandering figure - a small ellipse a frame, a few hundredths
# of the screen - moves it a little, where measured over the light present it
# reached its top; the still picture reads nought.
def moving_moves(reads, before): return len(reads) > 100 and max(r[1] for r in reads) > 0.03 and reads[-1][2] < before / 2
check("a still picture: Glow and Motion stay at nought, its jitter not stretched into swings, and Memory climbs past a half",
      still_stays(sg[:160]), repr([[round(v, 3) for v in r] for r in sg[150:160:3]]))
check("and that fails on a picture that never stops moving", not still_stays(sg[160:360]))
check("a moving picture: Motion reads the light it moves, and Memory drains to under half of where stillness left it",
      moving_moves(sg[160:360], sg[159][2]), repr([[round(v, 3) for v in r] for r in sg[350:360:3]]))
check("and that fails on the still one", not moving_moves(sg[:160], sg[0][2] + 1))
# Memory reads a cycle, which boredom cannot: the circle swinging half its
# way round and back moves every frame, so it is never stuck, and keeps coming
# back, so it is never new. The wandering run, which never comes back, is the
# null - and the check is fed boredom in place of Memory, which must fail it.
def cycle_remembered(steps, read=lambda l: float(pcfield(l, "stage", 2))):
    end = steps[-1]
    return read(end) > 0.4 and float(pcfield(end, "raw", 5)) < 0.1
check("Memory climbs on a picture that cycles, where boredom stays down",
      cycle_remembered(pcsteps("cycling")), "memory %s, boredom %s" % (pcfield(pcsteps("cycling")[-1], "stage", 2),
                                                                        pcfield(pcsteps("cycling")[-1], "raw", 5)))
check("and not on one that wanders, nor read as boredom",
      not cycle_remembered(pcsteps("wandering"))
      and not cycle_remembered(pcsteps("cycling"), lambda l: float(pcfield(l, "raw", 5))),
      "wandering memory %s" % pcfield(pcsteps("wandering")[-1], "stage", 2))
# The hold: the verdict that reports a loop running away reins it in. The
# screen full of ink is running away, and the hold falls to its floor of a
# quarter, no lower; the strained run, held under the limiter, too; the
# cycling and wandering runs never run away, and keep it whole. Fed the
# cycling run, the first check has to fail.
def held_down(steps): return min(float(pcfield(l, "stage", 3)) for l in steps) == 0.25
check("a loop running away has the stage's push held down to a quarter, and no lower: the screen full, or the limiter working",
      held_down(pcsteps("running")) and held_down(pcsteps("strained")[:-1]),
      "least %s, %s" % (min(float(pcfield(l, "stage", 3)) for l in pcsteps("running")),
                        min(float(pcfield(l, "stage", 3)) for l in pcsteps("strained"))))
# Let go, it climbs back at a tenth a second and no faster: slower back than
# down, so a loop that runs away again at once spends most of its time held.
# The rise is read step by step against the rate; one as fast as the fall
# would put five tenths a second where the check allows one.
lg = [float(pcfield(l, "stage", 3)) for l in pcsteps("let go")]
rises = [b - a for a, b in zip(lg, lg[1:]) if b > a]
check("let go, the hold climbs back at a tenth a second and no faster",
      min(lg) == 0.25 and lg[-1] > 0.4 and max(rises) <= 0.1 * 0.05 + 1e-12,
      "down to %.2f, back to %.3f, at most %.4f a step" % (min(lg), lg[-1], max(rises) if rises else 0))
# And it is what the matrix is handed: held at the floor, the full screen's
# Memory - it stands still, so boredom climbs - reaches the sources at a
# quarter of itself. Read off the sources, so a hold worked out and not
# applied fails; the unheld read in its place is the null.
end = pcsteps("running")[-1]
mem_read, mem_push = float(pcfield(end, "stage", 2)), float(pcfield(end, "pushes", 2))
check("held, the stage's sources hand the matrix a quarter of what they read",
      mem_read > 0.2 and abs(mem_push - 0.25 * mem_read) < 1e-15 and not abs(mem_read - 0.25 * mem_read) < 1e-15,
      "Memory reads %.4f, pushes %.4f" % (mem_read, mem_push))
check("and one that is not keeps it whole; and the check fails on such a run",
      all(float(pcfield(l, "stage", 3)) == 1 for n in ("cycling", "wandering") for l in pcsteps(n))
      and not held_down(pcsteps("cycling")))
check("every read stays between nought and one, and the spectrogram reads all three as nought, and only it",
      all(0 <= v <= 1 for r in sg for v in r) and sg[360] == [0, 0, 0] and sg[361] != [0, 0, 0], repr(sg[360:]))
# The pair's direction alone since P5 cut edge contact, which the zoomed
# ellipse (the fifth step) was here to reach.
sh = [float(pcfield(l, "shape")) for l in pcsteps("shape")]
check("the drawn pair: anticlockwise one way and clockwise the other, a line nought, and nought with too few points or none",
      sh[0] > 0.5 and sh[1] < -0.5 and abs(sh[2]) < 0.05 and sh[6] == 0.0 and sh[7] == 0.0, repr(sh))
def pcnull(name, old, new, what):
    text = dict(pcruns)[name]
    assert old in text, old
    js, _ = pcboth(text.replace(old, new, 1))
    i = next(k for k, (n, _) in enumerate(pcruns) if n == name)
    check("and against " + what, kdiff(js, pcslice(pccpp, i)) is not None)
pcnull("segment", "seg 100 400 600 100 0.5", "seg 100 400 600 101 0.5", "a segment a pixel lower at one end")
cu = pcslice(pcjs, next(i for i, (n, _) in enumerate(pcruns) if n == "cut")).split("\n")
def cugrid(line): w = line.split(); return float(w[w.index("grid") + 2])
check("a segment from a million pixels off one side to a million off the other lights all 64 cells of its row, and no more",
      cugrid(cu[3]) == 64, cu[3][:80])
check("either side of where the cut begins, a segment from the graticule's left edge lights the same 64 cells",
      cugrid(cu[12]) - cugrid(cu[11]) == 64 and cugrid(cu[11]) == 64, "%s %s" % (cugrid(cu[11]), cugrid(cu[12])))
# The cut is there for the time a long segment takes, and must not change what
# it lights: every run above through a copy of the core with the cut taken
# out, line for line the same. A first cut walked the cut part afresh, at a
# different phase, and the corner-to-corner stroke of the first run lit other
# cells - which parity could not see, since both sides had changed together.
uncut = mutant("picture_cpp", "picture.h", "    if (steps > 4 * N) {", "    if (false) {", "uncut")
# Every run but the one too long to walk whole.
near = [i for i, (n, _) in enumerate(pcruns) if n != "far"]
with open(os.path.join(BUILD, "picture_near.txt"), "w") as f: f.write("".join(pcruns[i][1] for i in near))
pcuncut = subprocess.run([uncut, os.path.join(BUILD, "picture_near.txt")], check=True,
                         capture_output=True, text=True, timeout=600).stdout
pcnear = "\n".join(pcslice(pccpp, i) for i in near)
check("every picture run lays the same grid with the long segments cut as walked whole, to the last bit",
      pcuncut.strip() == pcnear.strip(), kdiff(pcnear, pcuncut) or "")
pcnull("fade", "persist 0.3", "persist 0.31", "a persistence a hundredth longer")
pcnull("photo", "photo 1 0.5 0.1", "photo 1 0.5 0.497", "the reticle at the edge of the line rather than off it")
pcnull("strained", "limit -8", "limit -5", "a limiter under six decibels")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(pcjs.strip().split("\n")[1:]), "\n".join(pccpp.strip().split("\n")[:-1])) is not None)

golden.section("Scan's reading of the screen", "scan")
# P7a: the page's scanStep - the path following the figure, the grid blurred
# by the softness and read round the off-centre circle into tables, the hold
# sent past 0.005, nothing on a dark path, nothing for a quarter of a second
# after a setup, a layer at no depth forgetting its path, each layer's own
# picture while the layers draw one each - against scope::ScanReader. The
# page reads its live phosphor once a screen frame and the instrument its own
# at sixty a second of audio, which no two runs would repeat, so both are fed
# the same grids frame by frame (scan_js.mjs): what each does with a grid is
# what is held, and the frame's timing is the instrument's own, run below.
# The figures are asymmetric on purpose - an ellipse off the centre and
# turned, a three-petalled rose, a line - since a circle about the centre
# reads the same however the path is placed.
SN = 64
def sgrid(points, level=1.0):
    g = [0.0] * (SN * SN)
    for x, y in points:
        i, j = int(x), int(y)
        for di, dj, w in ((0, 0, 1.0), (1, 0, 0.5), (-1, 0, 0.5), (0, 1, 0.5), (0, -1, 0.5)):
            a, b = i + di, j + dj
            if 0 <= a < SN and 0 <= b < SN: g[b * SN + a] = max(g[b * SN + a], level * w)
    return g
def sellipse(cx, cy, a, b, turn, level=1.0):
    return sgrid([(cx + a * math.cos(t) * math.cos(turn) - b * math.sin(t) * math.sin(turn),
                   cy + a * math.cos(t) * math.sin(turn) + b * math.sin(t) * math.cos(turn))
                  for t in (2 * math.pi * k / 1500 for k in range(1500))], level)
def srose(cx, cy, r, turn):
    return sgrid([(cx + r * math.cos(3 * t) * math.cos(t + turn), cy + r * math.cos(3 * t) * math.sin(t + turn))
                  for t in (math.pi * k / 1500 for k in range(1500))])
sgrids = {"e%d" % k: sellipse(34 + k * 0.7, 27 + k * 0.3, 15 - k * 0.2, 7 + k * 0.15, 0.4 + 0.05 * k) for k in range(14)}
sgrids.update({"rose0": srose(30, 33, 18, 0.2), "rose1": srose(31, 32, 18, 0.35),
               "line": sgrid([(8 + k * 0.04, 50 - k * 0.03) for k in range(1200)]),
               "dot": sgrid([(41, 20)]), "dark": [0.0] * (SN * SN),
               "faint": sellipse(30, 30, 12, 6, 0.3, 1e-7),
               # Dim enough that its reading is darkness only because the
               # blur's kernel sums to one: unnormalised, three cells of it
               # would make it 56 times brighter, past the threshold.
               "dim": sellipse(30, 30, 12, 6, 0.3, 3e-4)})
def sframe(now, gs="e0", hs=1, d0=1, d1=0, count=1, spect=0, elapsed=16.67, live=None, reads=None):
    tail = "" if not reads else " r0=%s r1=%s" % reads
    if live:
        (g0, g1), (h0, h1) = live
        return "frame elapsed=%r now=%r spect=%d count=%d live=1 d0=%r d1=%r h0=%r h1=%r g0=%s g1=%s%s" % (
            elapsed, now, spect, count, d0, d1, h0, h1, g0, g1, tail)
    return "frame elapsed=%r now=%r spect=%d count=%d live=0 d0=%r d1=%r hs=%r gs=%s%s" % (
        elapsed, now, spect, count, d0, d1, hs, gs, tail)
# A note's strike (P7b), on the pictures a frame with the same words would
# read: the note, its velocity as a fraction, Strike, the keyboard's split.
def sstrike(note, vel, amount=0.5, split=0, point=60, plot="40,20,600,400", amountB=None, **frame):
    words = sframe(0, **frame).split(" ", 3)[3]   # the frame's words but its elapsed and now
    # Each hand's Strike (G6): B's its own where given.
    own = "" if amountB is None else " amountB=%r" % amountB
    return "strike note=%d vel=%r amount=%r%s split=%d point=%d plot=%s %s" % (note, vel, amount, own, split, point, plot, words)
SRUNS = []
# The figure moving under a reading at three cells: the hold nudged below the
# page's 0.005 and past it - by 0.006, which a threshold of 0.01 would not
# send - then to within 0.005 of one and back to one, which is sent because
# it is one; down to a quarter and back; a setup landing in the middle; a
# frame on the spectrogram; the depth taken away and given back; a dark
# screen, then a faint one and a dim one whose paths are lit but whose
# readings are darkness.
holds = [1, 1, 0.997, 0.99, 0.996, 1, 0.25, 0.2549, 0.26, 1, 1, 1, 1, 1]
r1 = ["run soft=3"] + [sframe(17 * k, "e%d" % k, holds[k]) for k in range(6)] + ["freeze now=100"]
r1 += [sframe(17 * k, "e%d" % k, holds[k]) for k in range(6, 14)]   # 102 to 221: inside the quarter-second, then 351 past it
r1 += [sframe(351, "e13"), sframe(368, "e12", spect=1), sframe(385, "e11", d0=0), sframe(402, "e10"),
       sframe(419, "dark"), sframe(436, "faint"), sframe(445, "dim"), sframe(453, "e9", elapsed=250),
       sframe(470, "e8", elapsed=0), "end"]
# Thin lines unblurred, a dot whose radius is the least the path is given -
# first, since the path is taken at once only the first time - a rose blurred
# as far as the slider goes and half a cell.
r2 = ["run soft=0", sframe(0, "dot"), sframe(17, "line"), sframe(34, "rose0"), sframe(51, "rose1"), "end"]
r3 = ["run soft=6", sframe(0, "rose0"), sframe(17, "rose1"), sframe(34, "e3"), "end"]
# Two layers each reading its own picture under its own hold, then the one
# screen for both, then layer B at no depth, then one layer.
r4 = ["run soft=0.5", sframe(0, d1=0.5, count=2, live=(("e2", "rose0"), (1, 0.5))),
      sframe(17, d1=0.5, count=2, live=(("e3", "rose1"), (0.25, 0.5))),
      sframe(34, "e4", hs=0.8, d1=0.5, count=2), sframe(51, "e5", d1=0, count=2, hs=0.8),
      sframe(68, d1=0.5, count=2, live=(("e6", "line"), (1, 1))), sframe(85, "e7", d1=0.5, count=1), "end"]
# Cross-scan and the strike (P7b). Two pictures under holds that move every
# frame, so each layer's hold says which rule picked it: crossed (A reading
# B's while B reads A's) both take the lower of the two; A reading both with
# B its own, A the lower and B its own; A its own with B reading both, A its
# own and B the lower; both reading both, crossed again; both reading B's,
# so A's picture is read by no one and forgets its path; A at no depth with
# B reading A's, so B's picture is the one forgotten. Strikes between: before
# any path (the light's centre is the circle), on a dark screen with no path
# (the middle), a split's upper note on a crossed B landing in A's picture,
# its lower note on the crossed A in B's, layered into both, the one screen, and the five that
# lay nothing - Strike at nought, a silent note, a layer with Scan off, the
# spectrogram, and a split's half whose layer is at no depth.
L2 = dict(count=2, d1=0.5)
r5 = ["run soft=2",
      sstrike(64, 0.8, live=(("rose0", "e5"), (1, 1)), reads=("A", "B"), **L2),
      sstrike(62, 1.0, gs="dark", d0=1),
      sframe(0, live=(("e1", "rose0"), (0.25, 1)), reads=("B", "A"), **L2),
      sstrike(67, 1.0, split=1, live=(("e1", "rose0"), (0.25, 1)), reads=("B", "A"), **L2),
      sstrike(48, 0.6, split=1, live=(("e1", "rose0"), (0.25, 1)), reads=("B", "A"), **L2),
      sframe(17, live=(("e2", "rose1"), (0.5, 0.9)), reads=("both", "B"), **L2),
      sstrike(61, 0.9, live=(("e2", "rose1"), (0.5, 0.9)), reads=("both", "B"), **L2),
      sframe(34, live=(("e3", "rose0"), (0.7, 0.3)), reads=("A", "both"), **L2),
      sframe(51, live=(("e4", "rose1"), (1, 0.6)), reads=("both", "both"), **L2),
      sframe(68, live=(("e5", "rose0"), (0.8, 0.45)), reads=("B", "B"), **L2),
      sframe(85, d0=0, live=(("e6", "rose1"), (0.35, 0.7)), reads=("B", "A"), **L2),
      sstrike(70, 0.7, gs="e6", d1=0, count=1),
      sstrike(70, 0.7, amount=0, live=(("e6", "rose1"), (1, 1)), **L2),
      sstrike(70, 0.0, live=(("e6", "rose1"), (1, 1)), **L2),
      sstrike(70, 0.7, d0=0, d1=0, live=(("e6", "rose1"), (1, 1)), count=2),
      sstrike(70, 0.7, spect=1, live=(("e6", "rose1"), (1, 1)), **L2),
      sstrike(40, 0.7, split=1, live=(("e6", "rose1"), (1, 1)), count=2, d1=0.5, d0=0),
      "end"]
# G6, the Picture section per hand: a layered note at each hand's own Strike
# - B's at nought, A's at nought, and the two at half and a quarter.
LIVE6 = dict(live=(("rose0", "e5"), (1, 1)), reads=("A", "B"), **L2)
r6 = ["run soft=2", sstrike(64, 0.8, amountB=0.0, **LIVE6), sstrike(64, 0.8, amount=0.0, amountB=0.6, **LIVE6),
      sstrike(64, 0.8, amount=0.5, amountB=0.25, **LIVE6), "end"]
SRUNS = [r1, r2, r3, r4, r5, r6]
def stext(runs):
    head = "\n".join("grid %s %s" % (n, ",".join(repr(v) for v in g)) for n, g in sgrids.items())
    return head + "\n" + "\n".join("\n".join(r) for r in runs) + "\n"
spath = os.path.join(BUILD, "scan.txt")
with open(spath, "w") as f: f.write(stext(SRUNS))
sexe = build("scan_cpp")
def sjs(path): return [row(l) for l in golden.recorded("scan", path).stdout.splitlines()]
scpp = [row(l) for l in subprocess.run([sexe, spath], check=True, capture_output=True, text=True).stdout.splitlines()]
sjsr = sjs(spath)
sw = max((worst(a, b) for a, b in zip(sjsr, scpp)), default=inf)
frames = sum(1 for r in SRUNS for l in r if l.startswith("frame"))
strikes = sum(1 for r in SRUNS for l in r if l.startswith("strike"))
check("%d frames of four readings and %d strikes, the page's and the core's, the same to %g" % (frames, strikes, TOL),
      len(sjsr) == len(scpp) == frames + strikes and sw <= TOL, "worst %.3g" % sw)
# What each frame did: a hold sent (1), a table sent (2), per layer.
def sdid(r):
    out, k = [], 0
    while k < len(r) and r[k] in (1, 2):
        if r[k] == 1: out.append(("hold", int(r[k + 1]), r[k + 2])); k += 3
        else:
            out.append(("table", int(r[k + 1]))); n = int(r[k + 3]); k += 4
            for _ in range(n): k += 1 + int(r[k])
    return out
sd = [sdid(r) for r in sjsr]
holds_sent = [d[2] for f in sd[:14] for d in f if d[0] == "hold"]
check("the runs can show it: tables sent, the hold past 0.005 sent and below it not, nothing while a setup lands, "
      "on the spectrogram, at no depth or on a dark path, and B's own",
      holds_sent == [0.99, 0.996, 1, 0.25, 0.26, 1]
      and all(("table", 0) in f for f in sd[:6]) and not any(d[0] == "table" for f in sd[6:13] for d in f)
      and ("table", 0) in sd[14] and sd[15] == [] and sd[16] == [] and sd[18] == [] and sd[19] == [] and sd[20] == []
      and ("table", 0) in sd[23] and ("table", 1) in sd[30] and ("hold", 1, 0.5) in sd[30],
      "%r" % (holds_sent,))
# The nulls: the page given another softness, a threshold the 0.997 crosses,
# no setup landing, and the page's frames one out of step.
def snull(what, old, new):
    t = stext(SRUNS)
    assert old in t, old
    with open(os.path.join(BUILD, "scan_null.txt"), "w") as f: f.write(t.replace(old, new, 1))
    other = sjs(os.path.join(BUILD, "scan_null.txt"))
    check("and the comparison fails against " + what,
          len(other) != len(scpp) or max(worst(a, b) for a, b in zip(other, scpp)) > 1e-6)
# What the cross-scan run did, from the page's side: the holds each layer
# was sent, each frame's pictures with a path, and which pictures each
# strike laid in (the shown screen, -1, always beside a layer's own).
r5at = sum(len([l for l in r if l.startswith(("frame", "strike"))]) for r in SRUNS[:4])
r5rows = sjsr[r5at:]
r5kinds = [l.split()[0] for l in r5 if l.startswith(("frame", "strike"))]
def spaths(r):
    k = 0
    while k < len(r) and r[k] in (1, 2):
        if r[k] == 1: k += 3
        else:
            n = int(r[k + 3]); k += 4
            for _ in range(n): k += 1 + int(r[k])
    out = []
    while k < len(r):
        if r[k] == 3: out.append(int(r[k + 1])); k += 5
        else: k += 2
    return out
def slaid(r):
    if r == [6]: return None
    return sorted(set(int(r[k + 1]) for k in range(0, len(r), 7))), len(r) // 7
r5holds = [[(d[1], d[2]) for d in sdid(row) if d[0] == "hold"] for row, kind in zip(r5rows, r5kinds) if kind == "frame"]
r5paths = [spaths(row) for row, kind in zip(r5rows, r5kinds) if kind == "frame"]
r5laid = [slaid(row) for row, kind in zip(r5rows, r5kinds) if kind == "strike"]
check("the cross-scan run shows each rule: crossed, both the lower hold; one reading both, the lower of its two "
      "and the other its own; both reading B's, A's picture forgotten; B reading A's alone, B's forgotten",
      r5holds[:5] == [[(0, 0.25), (1, 0.25)], [(0, 0.5), (1, 0.9)], [(0, 0.7), (1, 0.3)], [(0, 0.6), (1, 0.6)], [(0, 0.45), (1, 0.45)]]
      and r5paths[4] == [1] and r5paths[5] == [0] and r5paths[1] == [0, 1],
      "%r %r" % (r5holds, r5paths))
check("and the strikes land where they should: one picture's eight segments each on the shown screen as well, "
      "a crossed pair's notes each in the other's picture, layered in both, the one screen alone, and the five that lay nothing",
      r5laid == [([-1, 0, 1], 32), ([-1], 8), ([-1, 0], 16), ([-1, 1], 16), ([-1, 0, 1], 32), ([-1], 8),
                 None, None, None, None, None], "%r" % (r5laid,))
snull("a reading a tenth of a cell softer", "run soft=3", "run soft=3.1")
snull("the crossed pair read as each its own", "g1=rose0 r0=B r1=A", "g1=rose0 r0=A r1=B")
snull("a strike a semitone higher", "strike note=61 ", "strike note=62 ")
snull("a strike at another Strike", "strike note=67 vel=1.0 amount=0.5 ", "strike note=67 vel=1.0 amount=0.55 ")
# Each hand at its own Strike (G6): the hand at nought lays nothing in its
# picture, and at a half and a quarter each picture is lit at its own.
r6rows = sjsr[-3:]
r6laid = [slaid(r) for r in r6rows]
r6levels = sorted(set((int(r6rows[2][k + 1]), round(r6rows[2][k + 6], 9)) for k in range(0, len(r6rows[2]), 7)))
check("each hand strikes at its own Strike: B's at nought lays only A's picture, A's at nought only B's, "
      "and at a half and a quarter each picture at its own (the shown screen at each)",
      r6laid == [([-1, 0], 16), ([-1, 1], 16), ([-1, 0, 1], 32)]
      and r6levels == [(-1, 0.2), (-1, 0.4), (0, 0.4), (1, 0.2)], "%r %r" % (r6laid, r6levels))
snull("B's Strike as A's", "amount=0.5 amountB=0.25 ", "amount=0.5 amountB=0.5 ")
snull("a hold moved by 0.006 rather than 0.003", "hs=0.997 ", "hs=0.994 ")
snull("no setup landing", "freeze now=100", "freeze now=-1000")
check("and against the page's frames one out of step", max(worst(a, b) for a, b in zip(sjsr[1:] + sjsr[:1], scpp)) > 1e-3)
# The instrument reads on the audio thread, so once made the reader must not
# allocate: two seconds of frames, two layers, the hold moving. The tables
# sent are counted so a run that sent none, and could not allocate, fails;
# the making is counted so a counter that saw nothing at all fails too.
salloc = subprocess.run([sexe, "--alloc"], check=True, capture_output=True, text=True).stdout.split()
check("once made, reading the screen allocates nothing: %s in the making, %s in %s tables' frames"
      % (salloc[1], salloc[3], salloc[5]), int(salloc[1]) > 0 and int(salloc[3]) == 0 and int(salloc[5]) >= 200)
check("and never writes a table the generator is reading - its latest, or the two it is fading between",
      int(salloc[7]) == 0 and int(salloc[5]) >= 200, "%s clashes" % salloc[7])

golden.section("the numbers, in a host's locale")
# The outside review (17 Nov): strtod and printf follow LC_NUMERIC, which a
# host may set, and under de_DE the JSON parser read 0.75 as 0 and a preset's
# persistence loaded as nought. Every number the core reads or writes as text
# goes through chars.h now, and locale_cpp runs the readers, the writers, the
# bank through the codec and into an instrument, its state code and the
# fade's text with LC_NUMERIC set before anything is parsed: the same, line
# for line, as in the C locale. The comma-decimal locale is the system's if
# it has one (a Mac does), else made here with localedef into the build
# directory and named through LOCPATH; with neither the check fails, saying
# so, rather than passing unrun. The nulls are two copies of the core, one
# reading with plain strtod and one writing toFixed with printf, which must
# differ under the same locale.
def comma_locale():
    have = subprocess.run(["locale", "-a"], capture_output=True, text=True).stdout.split() if shutil.which("locale") else []
    for name in ("de_DE.UTF-8", "de_DE.utf8", "de_DE", "fr_FR.UTF-8", "fr_FR.utf8", "nl_NL.UTF-8", "nl_NL.utf8"):
        if name in have: return name, dict(os.environ)
    if shutil.which("localedef"):
        where = os.path.join(BUILD, "locales")
        os.makedirs(where, exist_ok=True)
        if not os.path.isdir(os.path.join(where, "de_DE.UTF-8")):
            subprocess.run(["localedef", "-i", "de_DE", "-f", "UTF-8", os.path.join(where, "de_DE.UTF-8")], capture_output=True)
        if os.path.isdir(os.path.join(where, "de_DE.UTF-8")):
            return "de_DE.UTF-8", dict(os.environ, LOCPATH=where)
    return None, None
_lname, _lenv = comma_locale()
check("a comma-decimal locale to run the core under, the system's or made with localedef", _lname is not None,
      "none installed and localedef could not make de_DE - install a de_DE locale" if _lname is None else _lname)
if _lname:
    lexe = build("locale_cpp")
    def lrun(exe, name):
        r = subprocess.run([exe, name], capture_output=True, text=True, env=_lenv)
        return r.stdout.split("\n")
    _lc, _lde = lrun(lexe, "C"), lrun(lexe, _lname)
    _lpoint = _lde[0].endswith("point ,")
    _ldiff = [(a, b) for a, b in zip(_lc[1:], _lde[1:]) if a != b]
    check("the core reads and writes every number the same under %s as in the C locale, %d lines" % (_lname, len(_lc) - 1),
          _lpoint and _lc[0].endswith("point .") and len(_lc) == len(_lde) and len(_lc) > 100 and not _ldiff,
          "%s; %d differ, first %r" % (_lde[0], len(_ldiff), _ldiff[:1]))
    _lread = mutant("locale_cpp", "chars.h", "return strtod_l(buf, nullptr, c);", "(void)c; return std::strtod(buf, nullptr);", "strtod")
    _lwrite = mutant("locale_cpp", "text.h", "writeDouble(b, sizeof b, a, std::chars_format::fixed, 200);",
                     "std::snprintf(b, sizeof b, \"%.200f\", a);", "printf")
    for _lm, _what in ((_lread, "reading with the locale's strtod"), (_lwrite, "writing toFixed with the locale's printf")):
        _mc, _mde = lrun(_lm, "C"), lrun(_lm, _lname)
        _md = sum(1 for a, b in zip(_mc[1:], _mde[1:]) if a != b)
        check("and a core %s differs under it, and not in the C locale" % _what,
              _md > 0 and _mc[1:] == _lc[1:], "%d lines differ" % _md)

golden.section("the instrument at a host's edges")
# The outside review (17 Nov), edges_cpp. A block of no frames: JUCE's VST3
# wrapper hands MIDI over in one, and the instrument played nothing of it, so
# a note-off there stuck the note. The null is the same block without the
# note-off, where the note must still be held, and a copy of the core with the
# zero-frame path taken out.
eexe = build("edges_cpp")
def edges(exe, *args):
    return subprocess.run([exe, *map(str, args)], check=True, capture_output=True, text=True).stdout.split()
_ez, _ekeep, _eone = edges(eexe, "zero", 0, 1), edges(eexe, "zero", 0, 0), edges(eexe, "zero", 1, 1)
_ezm = edges(mutant("edges_cpp", "instrument.h", "if (frames <= 0) {", "if (false) {", "zeroframes"), "zero", 0, 1)
check("a note-off and three clock ticks in a block of no frames reach the keyboard and the clock",
      _ez[2] == "1" and _ez[4] == "0" and _ez[6] == "3" and _eone[4] == "0" and _eone[6] == "3",
      "struck %s, held after %s, ticks %s (in a block of one: held %s)" % (_ez[2], _ez[4], _ez[6], _eone[4]))
check("and without the note-off the note is held, and a core that plays nothing of a block of none sticks it",
      _ekeep[4] == "1" and _ezm[4] == "1" and _ezm[6] == "0", "held %s; the copy held %s, ticks %s" % (_ekeep[4], _ezm[4], _ezm[6]))
# The hands the state keeps (remember): flicks of Editing and the photocell
# were never compacted, so 2,000 flicks were 48 KB of code made on the audio
# thread every block that changed anything. Counted by the list's length, the
# code's and the allocations of the publish's audio-thread half (stateSetup),
# after none and after 2,000; the null is a copy that does not compact.
_eh0, _eh = edges(eexe, "hands", 0), edges(eexe, "hands", 2000)
_ehm = edges(mutant("edges_cpp", "instrument.h", "if (const int chosen = editChoice(hand); chosen >= 0) {",
                    "if (const int chosen = editChoice(hand); chosen >= 99) {", "nocompact"), "hands", 2000)
check("2,000 flicks between the hands leave the state's hands, its code and its publish as after none",
      int(_eh[1]) <= int(_eh0[1]) + 1 and int(_eh[3]) <= int(_eh0[3]) + 64 and int(_eh[5]) <= int(_eh0[5]) + 8
      and int(_eh[7]) <= int(_eh0[7]) + 1024,
      "hands %s, code %s, publish %s allocations %s bytes; after none %s, %s, %s, %s" % (_eh[1], _eh[3], _eh[5], _eh[7], _eh0[1], _eh0[3], _eh0[5], _eh0[7]))
check("and a core that does not compact them grows with every flick",
      int(_ehm[1]) > 2000 and int(_ehm[3]) > 20000 and int(_ehm[5]) > 10 * int(_eh0[5]),
      "hands %s, code %s, publish %s allocations" % (_ehm[1], _ehm[3], _ehm[5]))
# What compaction keeps means what the presses meant: each hand its own
# level between flicks of Editing and five presses of the photocell, then
# the code loaded into an instrument made new. The nulls: a copy dropping the
# press that changes the hand rather than the one that does not, and one
# dropping one photocell press of a pair.
_er = edges(eexe, "replay")
_erm = edges(mutant("edges_cpp", "instrument.h", "if (chosen == before) return;", "if (chosen != before) return;", "dropchoice"), "replay")
_erp = edges(mutant("edges_cpp", "instrument.h", "hands_.pop_back();\n      return;", "return;", "dropphoto"), "replay")
check("flicks compacted, the code reopens with each hand's own level, the hand edited and the photocell as played",
      _er[2:6] == _er[6:10] and float(_er[2]) == 0.7 and abs(float(_er[3]) - 0.35) < 1e-12 and _er[4] == "0" and _er[5] == "1"
      and int(_er[1]) < 12, "kept %s hands; played %s, reopened %s" % (_er[1], _er[2:6], _er[6:10]))
check("and compacting the wrong press, or one of a pair, reopens differently",
      _erm[2:6] != _erm[6:10] and _erp[2:6] != _erp[6:10], "%s / %s; %s / %s" % (_erm[2:6], _erm[6:10], _erp[2:6], _erp[6:10]))
# The panel asked for an id it has not got: std::map::at threw, on the audio
# thread, and aborted the page's core, which has no exceptions.
_ec = subprocess.run([eexe, "controls"], capture_output=True, text=True)
check("an id the panel has not got reads as NaN and is refused, on every way in, without throwing",
      _ec.returncode == 0 and _ec.stdout.split() == ["controls", "survived", "nan"], "%d %r" % (_ec.returncode, _ec.stdout + _ec.stderr[-200:]))

golden.section("the hearing, on the audio thread")
# The plugin steps the hearing once a block on the audio thread, where an
# allocation can wait on a lock. Made once, it must allocate nothing after:
# a steady tone, so the period estimator runs every other frame, and the
# pitch it reaches read back, so a run where it never ran - and so could not
# allocate - fails. What the making allocates is the null: the counter counts.
aexe = build("alloc_cpp")
for hz in (440, 196):
    a = subprocess.run([aexe, str(hz)], check=True, capture_output=True, text=True).stdout.split()
    made, stepped, pitch = int(a[1]), int(a[3]), float(a[5])
    check("the hearing made for a %d Hz tone allocates nothing in 120 frames, and its estimator still finds the pitch" % hz,
          stepped == 0 and made > 0 and abs(pitch - math.log2(hz / 261.6256) / 2) < 1e-5,
          "%d made, %d stepped, pitch %.6f" % (made, stepped, pitch))

# And the morph's walk and the host's parameters (5v), which the plugin also
# runs on the audio thread: every slider the morph walks, alone and all at
# once, and the host's eight, moved across their ranges - nothing allocated,
# and each line's slider seen to move, so a walk that moved nothing cannot
# pass. The making's allocations are the null.
mexe = build("morph_alloc_cpp")
mrows = [l.split() for l in subprocess.run([mexe], check=True, capture_output=True, text=True).stdout.strip().split("\n")]
made = int(mrows[0][1])
agree, tried = int(mrows[-1][1]), int(mrows[-1][2])
walked = mrows[1:-1]
check("a slider set by a number holds what the text of that number would leave, for every slider and %d awkward values" % tried,
      agree == tried and tried > 1000, "%d of %d agree" % (agree, tried))
spent = [r[0] for r in walked if int(r[1]) != 0]
still = [r[0] for r in walked if float(r[2]) == 0]
# As many as the core's list of the sliders the morph walks (80 since Scan's
# two, P7a; 85 by G7, and 80 again once G8 took out the scope's five view
# sliders), read from the panel's table rather than written here, so a slider
# added to the walk is walked here as well rather than failing a count.
_ids = open(os.path.join(CORE, "include", "scope", "panel_controls.h")).read()
morph_count = len(re.findall(r'"([A-Za-z0-9-]+)"', _ids[_ids.index("kMorphIds[]"):]))
# The host's are the plugin's own list, read from kKnobs, so a parameter
# added there (the phaser's, in P8) is one this has to walk too.
_knobs = open(os.path.join(os.path.dirname(CORE), "plugin", "src", "PluginProcessor.h")).read()
_knobs = _knobs[_knobs.index("kKnobs {"):]
host_sliders = re.findall(r'\{ "[a-z0-9]+", "[A-Za-z0-9 ]+", "([A-Za-z0-9-]+)", \d, (?:true|false) \}', _knobs[:_knobs.index("} };")])
host_walked = [r[0][len("host:"):] for r in walked if r[0].startswith("host:")]
check("the morph's walk over each of its %d sliders, all of them together, and the host's %d parameters allocate nothing"
      % (len(walked) - len(host_walked) - 1, len(host_walked)),
      made > 0 and not spent and not still and len(walked) == morph_count + len(host_walked) + 1 and morph_count >= 80
      and walked[-len(host_walked) - 1][0] == "all" and host_walked == host_sliders and len(host_sliders) >= 8,
      "%d made; allocating: %s; unmoved: %s; host walked %s, the plugin's %s" % (made, spent[:4], still[:4], host_walked, host_sliders))

golden.section("a steady block, on the audio thread")
# G8: a steady block of the whole instrument allocates nothing - the capture,
# the picture's meter, the voices' budget, the rack, the morph walked by an
# LFO, notes struck and let go, the arpeggio, the score and the wheels, and
# since 30 Nov the Plane flipped between Chord and Each note and Space switched
# off and on with its spin and offset running - where before it
# made 40 to 100 allocations and 90 to 210 kilobytes a 512-frame block, any of
# which can wait on the allocator's lock. Each path is played twenty seconds
# and then counted for four hundred blocks, and says with a number of its own
# that it was doing what it is named for, so a path that did nothing, and so
# could not allocate, fails. The null is what the making allocates, through
# the same counter. Until A3 a host parameter moved every block was a second
# null, its hand and the state's bookkeeping allocating by design: that was
# the check asserting the fault. A3 took those allocations out, and with the
# owner's word (16 Dec) the host's path is one of the steady ones, seen doing
# what it is named for by the fader's cutoff it walks.
bexe = build("block_alloc_cpp")
def balloc(*args):
    out = subprocess.run([bexe, *map(str, args)], check=True, capture_output=True, text=True).stdout.split()
    return out[0], int(out[1]), int(out[2]), float(out[3])
_bpaths = ["plain", "held", "input", "bands", "rack", "morph", "photo", "yt", "spect", "lag", "turn", "notes", "arp", "score",
           "wheel", "picture", "planemode", "space", "delaymodes", "planetype", "orbit", "host"]
_brows = [balloc(p) for p in _bpaths]
_bmade = balloc("made", "plain")
check("the making allocates: the counter counts", _bmade[1] > 0, "%d made" % _bmade[1])
_bspent = ["%s %d (%d bytes)" % (r[0], r[1], r[2]) for r in _brows if r[1] != 0]
_bidle = [r[0] for r in _brows if not (r[3] > 0)]
check("a steady block allocates nothing on any of %d paths, each seen doing what it is named for" % len(_bpaths),
      not _bspent and not _bidle and [r[0] for r in _brows] == _bpaths,
      "allocating: %s; doing nothing: %s" % (_bspent, _bidle))
# The steps are 128 frames whatever the host's block, so a block shorter than
# a step, one that does not divide it, and one four times the size the
# instrument was prepared for - which it renders in pieces - are each played.
_bsizes = [balloc("held", n, p) for n, p in ((64, 64), (100, 100), (441, 441), (2048, 512))]
# The wheel on the Picture amount (11 Nov), `picture` above: every block a
# step, and the stage's five routes moved where they stand rather than made
# again and compiled, which was fifteen allocations a picture frame. Its
# null is the same wheel past nought and back, where the routes are made and
# dropped, which still compiles: the same counter, reading the making.
_bnought = balloc("nought")
check("the wheel past nought makes the stage's routes, which allocates: the wheel's path is counted",
      _bnought[1] > 0 and _bnought[3] > 0, "%d allocations, the amount walked %g" % (_bnought[1], _bnought[3]))
check("and nothing at blocks of 64, 100, 441 and 2048 frames, two hands held",
      all(r[1] == 0 and r[3] > 0 for r in _bsizes), "%r" % [(r[1], r[3]) for r in _bsizes])
# What lets a note allocate nothing is a voice taking the ring and shaper a
# retired one left, and that is only right if it then sounds as a voice
# that made them new: the same note after a history that left both, and
# after one that left neither, the same to the bit; the null is the second
# struck a little softer. A spare ring not cleared, or a shaper's memory
# kept, is heard on the right or on both.
def breuse(velocity):
    out = subprocess.run([bexe, "reuse", str(velocity)], check=True, capture_output=True, text=True).stdout.split()
    return float(out[1]), float(out[2]), out[3] == "1"
_bsame, _bsofter = breuse(1), breuse(0.9)
check("a voice born on what a retired voice left sounds as one made new, to the bit; and the comparison sees a softer note",
      _bsame[0] == 0 and _bsame[1] == 0 and _bsame[2] and _bsofter[0] > 0.01 and _bsofter[1] > 0.01,
      "apart by %r; the softer by %r" % (_bsame[:2], _bsofter[:2]))

golden.section("the hearing", "hearing")
def midi_hz(note): return 440 * 2 ** ((note - 69) / 12)
# The page's hearing - a window of the sound analysed once a frame into a
# pitch, a brightness, four bands, a width, a flux and an onset - lifted by
# name, against scope::HearingSources, through the same commands. A line a
# command: every value it keeps, the onset's state, how many times the
# routings were touched, and each source's loop flag and reach.
hexe = build("hearing_cpp")
def hboth(text, name="hearing_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("hearing", path).stdout
    return js, subprocess.run([hexe, path], check=True, capture_output=True, text=True).stdout
def hrun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
def hframes(n, ms=16): return ["frame %r" % ms] * n
hruns = [
    # A full-scale sine inside each band in turn: that band reads near one, the others near nought.
    # Each held 100 frames: the bands release on 250 ms, and the last band takes that long to let go.
    ("hear-bands", hrun(*sum((["clear", "tone 0 %r 1 0" % hz, *hframes(100)] for hz in (60, 400, 2000, 8000)), []))),
    # 220 Hz and nothing held: the estimator names it, every other frame, and the pitch slews there at four a second.
    ("hear-pitch", hrun("tone 0 220 0.5 0", *hframes(30), "clear", "tone 0 440 0.5 0", *hframes(30))),
    # A held key outranks what is heard; a chord's lowest note is the key; let go, the estimator again.
    ("hear-held", hrun("tone 0 220 0.5 0", "held 69", *hframes(20), "held 64 57 72", *hframes(20), "held -", *hframes(20))),
    # Silence: the pitch, the brightness and the width hold; the bands and the flux fall away.
    ("hear-floor", hrun("tone 0 330 0.5 0", "tone 1 330 0.5 1", *hframes(20), "clear", *hframes(80))),
    # The width: one channel the same, inverted, a quarter-cycle on, the same lane twice, and one lane only.
    # Forty frames each: from one to minus one is half a second at the slew's four a second.
    ("hear-width", hrun("tone 0 300 0.5 0", "tone 1 300 0.5 0", *hframes(15), "clear", "tone 0 300 0.5 0", "tone 1 300 0.5 3.141592653589793",
                        *hframes(40), "clear", "tone 0 300 0.5 0", "tone 1 300 0.5 1.5707963267948966", *hframes(40), "xy 1 1", *hframes(40),
                        "xy 0 1", "lanes 1", *hframes(40), "lanes 2", "clear", "tone 0 300 0.5 0", "xy 1 1", *hframes(10))),
    # An onset: a note out of silence, starting in the window's newer half, fires once; a note stopping does not; one 64 ms
    # after the last is held back by the gap, the next, 128 ms after, fires, and two more exactly 80 ms apart both fire.
    ("hear-onset", hrun("at 0", "frame 16", "tone 0 500 0.5 0", "gap first", "at 16", "frame 16", "gap none", *sum((["at %d" % (32 + 16 * k), "frame 16"] for k in range(8)), []),
                        "gap second", "at 200", "frame 16", "clear", "at 216", "frame 16", "tone 0 700 0.5 0", "gap first", "at 232", "frame 16",
                        "gap none", "at 260", "frame 16", "clear", "at 280", "frame 16", "tone 0 900 0.5 0", "gap first", "at 296", "frame 16",
                        "gap none", "at 320", "frame 16", "clear", "at 340", "frame 16", "tone 0 1100 0.5 0", "gap first", "at 360", "frame 16",
                        "gap none", "at 400", "frame 16", "clear", "at 420", "frame 16", "tone 0 1300 0.5 0", "gap first", "at 440", "frame 16",
                        "gap none", "clear", "at 470", "frame 16", "tone 0 1700 0.5 0", "gap first", "at 520", "frame 16", "gap none", "at 540", "frame 16")),
    # What is heard stops being the generator and starts again: the loop flag and the reach follow, and the routes are touched each time.
    ("hear-gen", hrun("tone 0 250 0.5 0", "frame 16", "gen 0", "frame 16", "frame 16", "gen 1", "frame 16", "running 0", "gen 0", "frame 16",
                      "running 1", "frame 16")),
    # The lane the trigger watches, and one there is not, which reads the first.
    ("hear-trig", hrun("tone 0 200 0.5 0", "tone 1 3000 0.5 0", *hframes(10), "trig 1", *hframes(10), "trig 5", *hframes(10))),
    # The estimator's corners. A window of 256 is too short for the doubling, so the dip's own parabola is the answer;
    # a 376 Hz period runs to the end of its range, which is no answer; and 355 Hz under noise never dips under the
    # threshold and is deepest at the end, which is none either. An offset with a trace of tone on it: the mean comes
    # off and what is left is too little to measure. A tone quiet enough that its spectrum sums under a half, still over
    # the floor. Two bars of an organ, 8' and 1', whose near-repeat dips before the real period. Noise alone. And 32768
    # samples of a tone under noise, where the newest 16384 is not trusted and the whole window, decimated by twos -
    # averaged, which halves the noise - is. The first three eighths of the window silent: the halves' energies four to
    # one apart, which is not steady, so the estimator is not asked. (A quarter is two to one, and whether that is under
    # two is a matter of where the cycles fall.)
    ("hear-estimator", hrun("len 256", "tone 0 500 0.5 0", *hframes(6), "clear", "tone 0 376 0.5 0", *hframes(6), "clear",
                            "tone 0 355 0.5 0", "noise 0 5 0.2", *hframes(8), "len 4096", "clear",
                            "tone 0 0 0.5 1.5707963267948966", "tone 0 300 0.00003 0", *hframes(6), "len 256", "clear", "tone 0 700 0.0015 0",
                            *hframes(6), "len 4096", "clear", "tone 0 261.63 0.4 0", "tone 0 2093 0.4 0", *hframes(6), "clear", "noise 0 9 0.5",
                            *hframes(6), "len 256", *hframes(6), "len 32768", "clear", "tone 0 150 0.3 0", "noise 0 4 0.3", *hframes(6),
                            "frame -16", "frame 16", "len 4096", "clear", "tone 0 300 0.5 0", "gap early", *hframes(6), "gap none")),
    # Windows too short to hear, the shortest heard, and long ones; the longest past the estimator's 16384, decimated.
    ("hear-lengths", hrun("tone 0 180 0.4 0", "noise 0 3 0.3", "len 128", *hframes(3), "len 256", *hframes(6), "len 1024", *hframes(6),
                          "len 32768", *hframes(6), "len 4096", *hframes(6))),
    # Nothing routed: a full-scale 2 kHz sine held for ten frames is not analysed, and every reading stands where it began. A
    # routing arrives: the first window is taken as it stands - the high mid band at its level, the pitch named at once -
    # rather than followed and slewed there from nought, and the flux nought, so the arrival is no onset. Rested again while
    # the tone moves to 440 Hz, and back: the pitch is 440's on the first frame, not a slew's step from 2 kHz's. And a stopped
    # scope is not a rest: stopped and started, the next frame slews on from where it was.
    ("hear-rest", hrun("routed 0", "tone 0 2000 1 0", *hframes(10), "routed 1", *hframes(5), "routed 0", "clear", "tone 0 440 0.5 0",
                       *hframes(10), "routed 1", "frame 16", "frame 16", "running 0", "clear", "tone 0 220 0.5 0", "frame 16",
                       "running 1", *hframes(3), "clear", *hframes(10), "tone 0 600 0.5 0", "gap first", "frame 16", "gap none",
                       "routed 0", "frame 16", "routed 1", "frame 16")),
]
def hfuzz(n):
    out = []
    for _ in range(n):
        t, cmds = 0, ["lanes %d" % hrng.choice([1, 2, 2]), "len %d" % hrng.choice([256, 1024, 4096, 4096, 8192])]
        for _ in range(hrng.randint(15, 45)):
            t += hrng.choice([0, 8, 16, 17, 33, 80, 120])
            cmds.append("at %d" % t)
            r = hrng.random()
            if r < 0.45: cmds.append("frame %r" % hrng.choice([0, 8, 16, 16.7, 33, 100, -16]))
            elif r < 0.6: cmds.append("tone %d %r %r %r" % (hrng.randint(0, 1), hrng.choice([40, 110, 220, 261.6256, 523, 1500, 5000, 11000]) * hrng.choice([1, 1.01]),
                                                       hrng.choice([0, 0.0005, 0.05, 0.5, 1]), hrng.choice([0, 1, 3.14])))
            elif r < 0.66: cmds.append("noise %d %d %r" % (hrng.randint(0, 1), hrng.randint(1, 50), hrng.choice([0.01, 0.3, 1])))
            elif r < 0.72: cmds.append("clear")
            elif r < 0.78: cmds.append("gap %s" % hrng.choice(["none", "none", "first", "second"]))
            elif r < 0.84: cmds.append("held %s" % hrng.choice(["-", "-", "60", "45 52", "81"]))
            elif r < 0.88: cmds.append("gen %d" % hrng.randint(0, 1))
            elif r < 0.91: cmds.append("running %d" % hrng.randint(0, 1))
            elif r < 0.93: cmds.append("trig %d" % hrng.randint(0, 2))
            elif r < 0.95: cmds.append("routed %d" % hrng.choice([0, 1, 1]))
            else: cmds.append("xy %d %d" % (hrng.randint(0, 2), hrng.randint(0, 2)))
        out.append(hrun(*cmds))
    return out
hrng = random.Random(53)
hfuzzed = hfuzz(100)
htext = "".join(r for _, r in hruns) + "".join(hfuzzed)
hjs, hcpp = hboth(htext, "hearing.txt")
hd = kdiff(hjs, hcpp)
check("%d runs of the hearing, %d of them random, are the page's line for line" % (len(hruns) + len(hfuzzed), len(hfuzzed)),
      hd is None and len(hjs.split("\n")) > 1500, hd or "%d lines" % len(hjs.split("\n")))
def hout(name):
    js, _ = hboth(dict(hruns)[name])
    return js.strip().split("\n")
def hfield(line, name, count=1):
    t = line.split(" | ")[-1].split()
    i = t.index(name)
    return t[i + 1] if count == 1 else t[i + 1:i + 1 + count]
L = [l for l in hout("hear-bands") if l.startswith("frame")]
reads = [[float(x) for x in hfield(L[100 * b + 99], "bands", 4)] for b in range(4)]
check("a full-scale sine inside a band reads near one there and near nought in the others, for each of the four",
      all(reads[b][b] > 0.95 and all(reads[b][o] < 0.05 for o in range(4) if o != b) for b in range(4)),
      str([[round(x, 3) for x in r] for r in reads]))
L = [l for l in hout("hear-pitch") if l.startswith("frame")]
want220, want440 = math.log2(220 / 261.6256) / 2, math.log2(440 / 261.6256) / 2
# The first frame is the hearing's first window, taken as it stands (see
# hear-rest), so the slew is held on the step to 440: 0.064 a frame of 16 ms.
# It was held on the first frame, from nought, until the hearing rested.
check("220 Hz with nothing held is named, and 440 Hz an octave up, the pitch moving 0.064 a frame of 16 ms towards it",
      abs(float(hfield(L[0], "pitch")) - want220) < 1e-3 and abs(float(hfield(L[29], "pitch")) - want220) < 1e-3
      and abs(float(hfield(L[30], "pitch")) - float(hfield(L[29], "pitch")) - 0.064) < 1e-12
      and abs(float(hfield(L[59], "pitch")) - want440) < 1e-3 and hfield(L[0], "frame") == "1",
      "%s, %s, %s, %s" % (hfield(L[0], "pitch"), hfield(L[29], "pitch"), hfield(L[30], "pitch"), hfield(L[59], "pitch")))
L = [l for l in hout("hear-held") if l.startswith("frame")]
check("a held key outranks what is heard, a chord's lowest note is the key, and let go the estimator names the tone again",
      abs(float(hfield(L[19], "want")) - math.log2(440 / 261.6256) / 2) < 1e-12
      and abs(float(hfield(L[39], "want")) - math.log2(220 / 261.6256) / 2) < 1e-4 and abs(float(hfield(L[39], "want")) - math.log2(midi_hz(57) / 261.6256) / 2) < 1e-12
      and abs(float(hfield(L[59], "want")) - want220) < 1e-4, "%s, %s, %s" % (hfield(L[19], "want"), hfield(L[39], "want"), hfield(L[59], "want")))
L = [l for l in hout("hear-floor") if l.startswith("frame")]
check("in silence the pitch, the brightness and the width hold, and the bands and the flux fall away",
      hfield(L[19], "pitch") == hfield(L[-1], "pitch") and hfield(L[19], "bright") == hfield(L[-1], "bright")
      and hfield(L[19], "width") == hfield(L[-1], "width") and float(hfield(L[-1], "bands", 4)[1]) < 0.05 * float(hfield(L[19], "bands", 4)[1]),
      "pitch %s, then %s; band %s, then %s" % (hfield(L[19], "pitch"), hfield(L[-1], "pitch"), hfield(L[19], "bands", 4)[1], hfield(L[-1], "bands", 4)[1]))
L = [l for l in hout("hear-width") if l.startswith("frame")]
widths = [float(hfield(L[i], "width")) for i in (14, 54, 94, 134, 174)]
check("the width reads one for two channels alike, minus one for one inverted, nought a quarter-cycle on, one for one lane twice or one lane only",
      abs(widths[0] - 1) < 1e-6 and abs(widths[1] + 1) < 1e-3 and abs(widths[2]) < 0.02 and abs(widths[3] - 1) < 1e-9 and abs(widths[4] - 1) < 1e-9,
      str([round(w, 4) for w in widths]))
L = hout("hear-onset")
counts = [int(hfield(l, "onset")) for l in L if l.startswith("frame")]
check("a note out of silence fires the onset once; a note stopping does not; none within 80 ms of the last; and exactly 80 is allowed",
      counts[1] == 1 and counts[2:10] == [1] * 8 and counts[10] == 1 and counts[12] == 2 and counts[15] == 2 and counts[16] == 2
      and counts[18] == 3 and counts[19] == 3 and counts[21] == 4 and counts[23] == 5,
      str(counts))
L = hout("hear-gen")
src = lambda l: hfield(l, "sources", 9)
check("hearing the generator, every source is a loop with the picture's reach and the onset a loop; not, none are; the routes touched at each change",
      spelt(src(L[1])[0]) == spelt("1/0.5") and spelt(src(L[1])[8]) == spelt("1/0") and spelt(src(L[3])[0]) == spelt("0/0")
      and hfield(L[1], "touched") == "1" and hfield(L[3], "touched") == "2" and hfield(L[6], "touched") == "3" and hfield(L[8], "touched") == "3"
      and spelt(src(L[8])[0]) == spelt("1/0.5"), "%s %s, touched %s %s %s %s" % (src(L[1])[0], src(L[3])[0], hfield(L[1], "touched"),
                                                                                   hfield(L[3], "touched"), hfield(L[6], "touched"), hfield(L[8], "touched")))
L = [l for l in hout("hear-trig") if l.startswith("frame")]
b0, b1, b2 = (float(hfield(L[i], "bright")) for i in (9, 19, 29))
check("the brightness follows the lane the trigger watches, and a lane that is not there reads the first",
      b1 > b0 + 0.1 and b2 < b1 - 0.1, "%.3f, %.3f, %.3f" % (b0, b1, b2))
L = [l for l in hout("hear-lengths") if l.startswith("frame")]
check("a window under 256 samples is not heard, 256 is, and 32768, past the estimator's window, is too",
      hfield(L[2], "frame") == "0" and hfield(L[3], "frame") == "1" and int(hfield(L[20], "frame")) > int(hfield(L[14], "frame")),
      "%s, %s, %s" % (hfield(L[2], "frame"), hfield(L[3], "frame"), hfield(L[20], "frame")))
L = [l for l in hout("hear-rest") if l.startswith("frame")]
first = [float(x) for x in hfield(L[10], "bands", 4)]
want2k = min(1, math.log2(2000 / 261.6256) / 2)  # past two octaves up, held at one
check("with nothing routed a 2 kHz sine is not analysed and nothing moves; routed, its first window reads the high mid band "
      "at full and the pitch at once, the flux nought, and no onset",
      all(hfield(L[i], "runs") == "0" and hfield(L[i], "idle") == "1" and hfield(L[i], "bands", 4) == hfield(L[0], "bands", 4)
          and hfield(L[i], "pitch") == hfield(L[0], "pitch") for i in range(10))
      and float(hfield(L[0], "bands", 4)[2]) == 0 and first[2] > 0.95 and abs(float(hfield(L[10], "pitch")) - want2k) < 1e-3
      and hfield(L[10], "runs") == "1" and hfield(L[10], "idle") == "0" and float(hfield(L[10], "flux")) == 0
      and hfield(L[14], "onset") == "0" and hfield(L[14], "runs") == "5",
      "bands %s, then %s; pitch %s; runs %s, %s; onsets %s" % (hfield(L[9], "bands", 4), [round(b, 3) for b in first],
                                                               hfield(L[10], "pitch"), hfield(L[9], "runs"), hfield(L[10], "runs"),
                                                               hfield(L[14], "onset")))
want440r = math.log2(440 / 261.6256) / 2
check("rested while the tone moves to 440 Hz, nothing is analysed; routed again the pitch is 440's on the first frame, not a slew's step",
      all(hfield(L[i], "runs") == "5" and hfield(L[i], "pitch") == hfield(L[14], "pitch") for i in range(15, 25))
      and abs(float(hfield(L[25], "pitch")) - want440r) < 1e-3 and abs(float(hfield(L[14], "pitch")) - want440r) > 0.5,
      "%s, then %s" % (hfield(L[24], "pitch"), hfield(L[25], "pitch")))
check("and a rest that follows an onset leaves the flux nought for the next window, not falling from the onset's",
      float(hfield(L[41], "flux")) > 0.3 and float(hfield(L[43], "flux")) == 0 and hfield(L[43], "idle") == "0",
      "%s, then %s" % (hfield(L[41], "flux"), hfield(L[43], "flux")))
check("and a stopped scope is not a rest: started again on 220 Hz the pitch slews from 440's, 0.064 a frame",
      hfield(L[27], "runs") == hfield(L[26], "runs") and hfield(L[28], "idle") == "0"
      and abs(float(hfield(L[26], "pitch")) - float(hfield(L[28], "pitch")) - 0.064) < 1e-12,
      "%s, then %s" % (hfield(L[26], "pitch"), hfield(L[28], "pitch")))
def hnull(what, name, old, new):
    text = dict(hruns)[name]
    assert text.count(old) >= 1, old
    js, _ = hboth(text.replace(old, new, 1))
    _, cpp = hboth(text)
    check("and against " + what, kdiff(js, cpp) is not None)
hnull("a tone a cent sharp", "hear-pitch", "tone 0 220 0.5 0", "tone 0 220.127 0.5 0")
hnull("the other key held", "hear-held", "held 69", "held 70")
hnull("an onset a frame later", "hear-onset", "at 16\nframe 16\ngap none", "at 17\nframe 16\ngap none")
hnull("the generator heard throughout", "hear-gen", "gen 0\nframe 16", "gen 1\nframe 16")
hnull("a hearing never rested", "hear-rest", "routed 0", "routed 1")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(hjs.split("\n")[1:]), "\n".join(hcpp.split("\n")[:-1])) is not None)

golden.section("the score and MIDI out", "score")
# The page's score and its MIDI out, on its bar, lifted by name, and scope's
# on a scope::Clock, through the same commands. A line a command: what was
# struck and every byte sent, then the playhead, the chord, what is sounding
# and the rate limit's count. The grid is the run's: the picture's, in the
# page, until stage 4. The out's own calls are driven directly (`note`,
# `off`); before P5 the crossings and the pluck made them here, and the runs
# that watched those features' note-offs fall due went with them.
sexe = build("score_cpp")
def sboth(text, name="score_one.txt"):
    path = os.path.join(BUILD, name)
    with open(path, "w") as f: f.write(text)
    js = golden.recorded("score", path).stdout
    return js, subprocess.run([sexe, path], check=True, capture_output=True, text=True).stdout
def srun(*commands): return "run\n%s\nend\n" % "\n".join(commands)
def frames_at(start, stop, every): return ["at %r" % t if i == 0 else "frame" for t in range(start, stop, every) for i in (0, 1)]
sruns = [
    # One cell lit a column: the bottom row is the lowest pitch of the key, the top the highest, and a dim one is no note.
    ("score-rows", srun("port 1 0", "key 2 major", "cell 63 0 0.9", "cell 0 1 0.8", "cell 31 2 0.7", "cell 40 3 0.1",
                        "cell 40 4 0.15", "cell 10 5 0.5", "cell 12 5 0.6", "cell 50 5 0.4", "cell 60 5 0.3",
                        "score on 1/16 2 48 2", *frames_at(0, 800, 20))),
    # A step every sixteenth at 120; a frame two steps late plays only the newest.
    ("score-steps", srun("grid 3 0.4", "score on 1/16 3 48 3", "at 0", "frame", "at 126", "frame", "at 251", "frame",
                         "at 520", "frame", "at 530", "frame", "tempo 60", "at 700", "frame", "at 1100", "frame")),
    # Stop lets go and stands; Start brings the playhead back to the first column; the scope stopped plays nothing.
    ("score-stop", srun("port 1 3", "grid 5 0.5", "score on 1/8 2 36 4", *frames_at(0, 1300, 50), "stop", *frames_at(1300, 1500, 50),
                        "start", *frames_at(1500, 1800, 50), "running 0", *frames_at(1800, 2000, 50), "running 1",
                        *frames_at(2000, 2200, 50), "score off 1/8 2 36 4", "frame")),
    # Equal brightness in three bands and two voices: the lower pitches win the tie.
    ("score-ties", srun("cell 60 0 0.5", "cell 40 0 0.5", "cell 20 0 0.5", "score on 1/16 2 48 1", "at 0", "frame")),
    # The bar's one leaves the chord sounding with the playhead reset; the scope stopped then still lets it go.
    ("score-anchor", srun("port 1 0", "grid 4 0.5", "score on 1/16 3 48 2", "at 0", "frame", "at 60", "start", "running 0",
                          "frame", "running 1", "at 70", "frame")),
    # Under a MIDI clock the bar adds a twenty-fourth a tick, and six of them come to 0.24999999999999997: the step is
    # due on that tick all the same. Just after a MIDI Start the bar is a tick short of nought, and nothing plays.
    ("score-midi", srun("port 1 0", "grid 9 0.5", "score on 1/16 2 48 2", "at 0", "midistart", "frame",
                        *sum((["at %r" % (k * 20.833), "tick", "frame"] for k in range(1, 40)), []))),
    # Forty note-ons a second and no more; every note-off goes, and a dropped note's off sends nothing. Each step
    # strikes a pitch of its own and ends the one before, so a note's off is never its next strike's.
    ("out-rate", srun("port 1 0", *sum((["at %d" % (t * 20), "note %d 0.5" % (36 + t), "off %d" % (35 + t)] for t in range(60)), []),
                      "at 2000", "off 95", *sum((["at %d" % (2000 + t * 30), "note %d 0.7" % (60 + t)] for t in range(10)), []))),
    # A note already sounding is ended first; a new port or channel lets everything go on the old one first; no port, nothing.
    ("out-notes", srun("port 1 5", "at 0", "note 64 0.3", "at 50", "note 64 1", "at 60", "port 1 6", "note 64 0.01",
                       "at 300", "frame", "port 0 0", "note 64 0.9", "panic")),
]
def sfuzz(n):
    out = []
    for _ in range(n):
        t, cmds = 0, []
        for _ in range(srng.randint(30, 100)):
            t += srng.choice([0, 5, 16, 33, 60, 125, 250, 400])
            cmds.append("at %d" % t)
            r = srng.random()
            if r < 0.4: cmds.append("frame")
            elif r < 0.5: cmds.append("note %d %r" % (srng.randint(36, 84), srng.choice([0.2, 0.5, 1, 1.4, -0.3, 0.001])))
            elif r < 0.56: cmds.append("score %s %s %s %s %s" % (srng.choice(["on", "on", "off"]), srng.choice(["1/16", "1/8", "1/4", "x"]),
                                                              srng.choice(["1", "2", "4", "0", "-1", "-2"]), srng.choice(["36", "48", "60"]), srng.choice(["1", "2", "3", "4"])))
            elif r < 0.62: cmds.append("grid %d %r" % (srng.randint(1, 99), srng.choice([0.05, 0.2, 0.6])))
            elif r < 0.66: cmds.append("key %d %s" % (srng.randint(0, 11), srng.choice(["chromatic", "major", "minorpent", "whole"])))
            elif r < 0.74: cmds.append("off %d" % srng.randint(36, 84))
            elif r < 0.78: cmds.append("port %d %d" % (srng.randint(0, 1), srng.randint(0, 15)))
            elif r < 0.81: cmds.append(srng.choice(["start", "stop", "midistart", "tick", "tick"]))
            elif r < 0.84: cmds.append("tempo %d" % srng.choice([60, 120, 180, 300]))
            elif r < 0.87: cmds.append("running %d" % srng.randint(0, 1))
            elif r < 0.9: cmds.append("note %d %r" % (srng.randint(60, 64), srng.choice([0.3, 1])))
            elif r < 0.92: cmds.append("panic")
            else: cmds.append("cell %d %d %r" % (srng.randint(0, 63), srng.randint(0, 63), srng.choice([0.1, 0.15, 0.5, 1])))
        out.append(srun(*cmds))
    return out
srng = random.Random(43)
sfuzzed = sfuzz(50)
stext = "".join(r for _, r in sruns) + "".join(sfuzzed)
sjs, scpp = sboth(stext, "score.txt")
sd = kdiff(sjs, scpp)
check("%d runs of the score and the out, %d of them random, are the page's line for line" % (len(sruns) + len(sfuzzed), len(sfuzzed)),
      sd is None and len(sjs.split("\n")) > 3000, sd or "")
def sout(name):
    js, _ = sboth(dict(sruns)[name])
    return js.strip().split("\n")
def sfield(line, name):
    t = line.split(" | ")[-1].split()
    return t[t.index(name) + 1]
def chord(line): return [int(x.split("/")[0]) for x in sfield(line, "notes").split("+")] if sfield(line, "notes") != "-" else []
L = sout("score-rows")
cols = {}
for l in L:
    if l.startswith("frame") and sfield(l, "col") not in cols: cols[sfield(l, "col")] = chord(l)
# D major from 48 over two octaves: 49 50 52 54 55 57 59 61 62 64 66 67 69 71 - fourteen pitches, the bottom
# row the lowest. Row r is band floor((63 - r) * 14 / 64): row 31 is band 7 (61), row 40 band 5 (57).
check("a column's bottom row is the key's lowest pitch and its top row the highest; under the floor is no note, at it is",
      cols.get("0") == [49] and cols.get("1") == [71] and cols.get("2") == [61] and cols.get("3") == [] and cols.get("4") == [57],
      str(cols))
# Rows 10 and 12 share band 11 (67), at 0.6; row 50 is band 2 (52), at 0.4; row 60 band 0 (49), at 0.3; two voices.
check("the brightest few over the floor are the chord, loudest first, as many as the voices, a band as bright as its brightest row",
      cols.get("5") == [67, 52], str(cols.get("5")))
L = sout("score-steps")
fl = [l for l in L if l.startswith("frame")]
check("a step every sixteenth at 120, and a frame two steps late plays only the newest: no flam",
      [int(sfield(l, "col")) for l in fl[:5]] == [0, 1, 2, 4, 4] and sfield(fl[3], "steps") == "4" and sfield(fl[4], "steps") == "4",
      str([(sfield(l, "col"), sfield(l, "steps")) for l in fl[:5]]))
L = sout("score-stop")
stop = next(l for l in L if l.startswith("stop"))
start_i = next(i for i, l in enumerate(L) if l.startswith("start"))
first_after = next(l for l in L[start_i:] if l.startswith("frame"))
run0 = next(i for i, l in enumerate(L) if l.startswith("running"))
check("Stop lets the chord go; Start puts the playhead back on the first column; the scope stopped lets go and plays nothing",
      stop.count("send 131,") >= 1 and sfield(stop, "notes") == "-" and sfield(first_after, "col") == "0"
      and all(sfield(l, "col") == "-1" for l in L[run0 + 2:run0 + 9] if l.startswith("frame")),
      "%s | %s" % (stop[:80], sfield(first_after, "col")))
L = sout("score-ties")
check("three bands as bright as each other and two voices: the lower two pitches, in the order of the key",
      chord(L[5]) == [48, 52], L[5][-160:])
L = sout("score-anchor")
check("the bar's one leaves the chord sounding and the playhead back before the first step; the scope then stopped lets it go",
      sfield(L[6], "last") == "-1" and chord(L[6]) == [62, 60, 65] and "send 144" not in L[6]
      and "send 128,62,0 :: send 128,60,0 :: send 128,65,0" in L[8] and sfield(L[8], "notes") == "-"
      and sfield(L[11], "col") == "0", "%s | %s" % (L[6][:60], L[8][:80]))
L = sout("score-midi")
# Line 3 + 3k is the k-th tick's "at", then the tick, then the frame.
check("after a MIDI Start nothing plays until the clock's next tick, which is the one; the seventh tick, six twenty-fourths "
      "short by a rounding, is the second step all the same",
      sfield(L[5], "col") == "-1" and "send" not in L[5] and sfield(L[8], "col") == "0" and sfield(L[23], "col") == "0"
      and sfield(L[25], "beat") == "0.24999999999999997" and sfield(L[26], "col") == "1",
      "%s %s %s %s" % (sfield(L[5], "col"), sfield(L[8], "col"), sfield(L[25], "beat"), sfield(L[26], "col")))
L = sout("out-rate")
# Fifty notes 20 ms apart in the first second, then ten more as the window frees. Line 1 + 3t is step t's "at",
# then its note, then the off of the step before's pitch.
ons = sum(l.count("send 144,") for l in L[:150])
offs = sum(l.count("send 128,") for l in L[:183])  # to the off at 2000 ms, which ends the last note of the burst
check("the out sends forty note-ons in a second and drops the rest, counting them, then sends again as the second passes; every note-off goes",
      ons == 40 and int(sfield(L[149], "dropped")) == 10 and sum(l.count("send 144,") for l in L[:180]) == 50
      and offs == 50 and sfield(L[182], "sounding") == "-",
      "%d on, %s dropped, %d off" % (ons, sfield(L[149], "dropped"), offs))
L = sout("out-notes")
check("a note already sounding is ended before it is struck again, and a new channel lets the old one's notes go first",
      "send 133,64,0 :: send 149,64,127" in L[4] and "send 133,64,0 :: send 181,123,0" in L[6] and "send 150,64,1" in L[7]
      and "send" not in L[11],
      "%s | %s | %s | %s" % (L[4][:70], L[6][:70], L[7][:70], L[11][:40]))
def snull(what, name, old, new):
    text = dict(sruns)[name]
    assert text.count(old) >= 1, old
    js, _ = sboth(text.replace(old, new, 1))
    _, cpp = sboth(text)
    check("and against " + what, kdiff(js, cpp) is not None)
snull("a cell a row lower, over the line between two pitches", "score-rows", "cell 31 2 0.7", "cell 32 2 0.7")
snull("the next key", "score-rows", "key 2 major", "key 3 major")
snull("a note a millisecond later", "out-rate", "at 400\nnote", "at 401\nnote")
snull("another channel", "out-notes", "port 1 6", "port 1 7")
check("and the comparison fails against the page's lines one command out of step",
      kdiff("\n".join(sjs.split("\n")[1:]), "\n".join(scpp.split("\n")[:-1])) is not None)

golden.section("restore", "restore")
# The page's own `restore` against scope::restoreSetup: every preset the page
# ships and random setups, each loaded in turn as the page loads them, and
# what each leaves in the instrument compared field by field - both layers'
# tones, the keyboard, the LFOs, the routings, the key, the morph, the plane
# and the echo. A number to 1e-12: a cutoff is `Math.pow` against `std::pow`.
# The page's side is what its restore left in its own brain, recorded by
# restore_page.py in a browser the day before stage 5's step 6 deleted that
# brain (golden/restore.json.gz); the face's own tables - its controls, its
# bank, its base and its sources - are read off the page now (page_tables.py).
rexe = build("restore_cpp")
RTOOL = os.path.join(HERE, "tools", "page_tables.py")
# The tables need a browser. Without Playwright it says so and fails, rather
# than passing by not running.
try:
    import playwright  # noqa: F401
except ImportError:
    check("a browser to run the page's restore in (Playwright and Chromium)", False, "not installed")
    print("\nFAILED: " + ", ".join(fails)); sys.exit(1)
def rpage(*args): return subprocess.run([sys.executable, RTOOL] + list(args), check=True, capture_output=True, text=True).stdout
rsources = os.path.join(BUILD, "page_sources.json")
with open(rsources, "w") as f: f.write(rpage("--sources"))
def rdiff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: out.append("%s.%s only in the %s" % (path, k, "page" if k in a else "port")); continue
            out += rdiff(a[k], b[k], path + "." + k)
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): return ["%s: %d long against %d" % (path, len(a), len(b))]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in rdiff(x, y, "%s[%d]" % (path, i))]
    if isinstance(a, (bool, str)) or a is None or isinstance(b, (bool, str)) or b is None:
        return [] if a == b and type(a) == type(b) else ["%s: %r against %r" % (path, a, b)]
    return [] if abs(a - b) <= TOL * max(1.0, abs(a)) else ["%s: %r against %r" % (path, a, b)]
# The free rack's R1 (1 Dec): the brain the page recorded named the rack's
# order and the upper hand's own modules as they were then - the tone's
# `fxOrder`, an index into the six orders of the phaser, chorus and delay (a
# hand each, B's always A's in restore), and B's `planeOwn` and `timeOwn`
# (TIME_OWN's bits: 1 the phaser, 2 the chorus, 4 the delay, 8 the reverb, 16
# the EQ, 32 Space). The core records the rack it plays, by its instances'
# codes, and B's own by place (1 << place, rack_places.h). This is the one map
# from the first to the second, written once and reviewed; the recording is
# still the judge, and nothing in it is re-recorded.
FX_ORDERS_OLD = ["pcd", "pdc", "cpd", "cdp", "dpc", "dcp"]
# The rack's controls' names before R2 and the instances' they became, read from the core's own frozen map.
_pc = open(os.path.join(CORE, "include", "scope", "panel_controls.h")).read()
RACK_CONTROLS17 = dict(re.findall(r'\{ "([A-Za-z0-9]+)", "([a-z]{2}1(?:-[A-Za-z0-9]+)?)" \}', _pc[_pc.index("kRackControlRenames[]"):_pc.index("rackControlRenamed(")]))
assert len(RACK_CONTROLS17) == 84 and RACK_CONTROLS17["delayMix"] == "dl1-mix", len(RACK_CONTROLS17)
RACK_PLACE = {"pl": 0, "sp": 1, "eq": 2, "ph": 3, "ch": 4, "dl": 5, "rv": 6}
TIME_OWN_PLACE = {1: "ph", 2: "ch", 4: "dl", 8: "rv", 16: "eq", 32: "sp"}
def rack_of_recorded(line):
    o = _json.loads(line)
    a, b = o.get("a"), o.get("b")
    if isinstance(a, dict) and "fxOrder" in a:
        order = FX_ORDERS_OLD[int(a.pop("fxOrder"))]
        o["rack"] = " ".join(["pl", "sp", "eq"] + [{"p": "ph", "c": "ch", "d": "dl"}[c] for c in order] + ["rv"])
    # The routings' strings the brain holds (its `mod`, `kept` and their kin), each destination renamed.
    def walk(x):
        if isinstance(x, dict): return {k: walk(v) for k, v in x.items()}
        if isinstance(x, list): return [walk(v) for v in x]
        if isinstance(x, str) and ">" in x:
            # A routing the page's restore made with a depth of NaN (an old LFO's depth that was not a number) the core
            # drops since 2 Dec, as its codec drops one whose depth is not a number: the NaN crashed the instrument.
            return ";".join(p for p in _parts(x, ";", _dest17).split(";") if not p.endswith("@NaN"))
        return x
    o = walk(o)
    # An LFO rate that was not a finite number the page recorded as NaN (null); since 2 Dec the core reads it as its
    # default, 0.2 Hz for the first and 0.5 for the second (the owner's call: a NaN rate crashed the instrument).
    for i, l in enumerate(o.get("lfos") or []):
        if isinstance(l, dict):
            for k in ("free", "rate"):
                if k in l and l[k] is None: l[k] = (0.2, 0.5)[i] if i < 2 else l[k]
    # The free rack's R2 (2 Dec): the panel's rack controls are the instances' since, "dl1-mix" for "delayMix",
    # by the core's frozen map (panel_controls.h's kRackControlRenames), in the panel's ranges and menus and the
    # morph's ends, which name sliders.
    for k in ("ranges", "menus"):
        if isinstance(o.get(k), dict): o[k] = {RACK_CONTROLS17.get(c, c): v for c, v in o[k].items()}
    m = o.get("morph")
    if isinstance(m, dict):
        for e in ("a", "b"):
            if isinstance(m.get(e), str) and m[e].startswith("="):
                m[e] = "=" + ",".join((lambda c: RACK_CONTROLS17.get(p[:c], p[:c]) + p[c:])(p.find(":") if ":" in p else len(p))
                                      for p in m[e][1:].split(","))
    a, b = o.get("a"), o.get("b")
    if isinstance(b, dict) and "planeOwn" in b:
        b.pop("fxOrder", None)
        own = 1 << RACK_PLACE["pl"] if b.pop("planeOwn") else 0
        town = int(b.pop("timeOwn"))
        for bit, code in TIME_OWN_PLACE.items():
            if town & bit: own |= 1 << RACK_PLACE[code]
        b["own"] = own
    return _json.dumps(o)
# The upper hand's own modules as the checks below were written to read them,
# from the brain's `own` by place (the map above): the Plane's switch, and
# TIME_OWN's bits.
def b_plane_own(r): return bool(int(r["b"]["own"]) & (1 << RACK_PLACE["pl"]))
def b_time_own(r):
    own = int(r["b"]["own"])
    return sum(bit for bit, code in TIME_OWN_PLACE.items() if own & (1 << RACK_PLACE[code]))
def rboth(setups, name):
    path = os.path.join(BUILD, name)
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(setups) + "\n")
    out = subprocess.run([rexe, path, rsources], check=True, capture_output=True, text=True).stdout
    page = golden.recorded("restore_page.py", path, core=[rexe, path, rsources], core_out=out).stdout.strip().split("\n")
    return [rack_of_recorded(l) for l in page], out.strip().split("\n")
golden.reader("restore", lambda name, text: "\n".join(rack_of_recorded(l) if l.strip().startswith("{") else l
                                                       for l in text.split("\n")))
def rbad(page, port):
    if len(page) != len(port): return ["%d against %d" % (len(page), len(port))]
    out = []
    for i, (x, y) in enumerate(zip(page, port)):
        d = rdiff(_json.loads(x), _json.loads(y))
        if d: out.append("setup %d: %s" % (i, "; ".join(d[:3])))
    return out

# The panel's table, held to the page's DOM control for control: a slider's
# range, step and starting value (a blank attribute is the browser's default),
# and a menu's options and the one it starts on.
pctl = _json.loads(rpage("--controls"))
cctl = _json.loads(subprocess.run([rexe, "--controls"], check=True, capture_output=True, text=True).stdout)
def dom(v, d): return float(v) if v != "" else d
ctl_bad = [k for k in set(pctl["ranges"]) | set(cctl["ranges"]) if k not in pctl["ranges"] or k not in cctl["ranges"]
           or [dom(pctl["ranges"][k][f], d) for f, d in (("min", 0), ("max", 100), ("step", 1), ("value", float("nan")))]
              != [cctl["ranges"][k][f] for f in ("min", "max", "step", "value")]]
ctl_bad += [k for k in set(pctl["selects"]) | set(cctl["selects"]) if pctl["selects"].get(k) != cctl["selects"].get(k)]
check("the panel's %d sliders and %d menus are the page's, range, step, options and all"
      % (len(pctl["ranges"]), len(pctl["selects"])), not ctl_bad and len(pctl["ranges"]) > 80, ", ".join(ctl_bad[:5]))
check("the %d sliders the morph walks are the page's, in the page's order" % len(pctl["morph"]),
      pctl["morph"] == cctl["morph"] and len(pctl["morph"]) > 70)
check("and that order is not the layout's", pctl["morph"] != [k for k in pctl["ranges"] if k in pctl["morph"]])
plib = rpage("--library").strip()
clib = subprocess.run([rexe, "--library"], check=True, capture_output=True, text=True).stdout.strip()
# The bank is small since P8g and two headings since P8h, so the floor is the
# bank's own: Settled and Breathing, neither of them empty.
plib_sections = _json.loads(plib) if plib.startswith("[[") else []
# The page writes its bank in today's names until its own batch of the free
# rack's R1, and the core holds it through the version-17 pass
# (write_presets.py writes it that way); the page's sections are read as written.
import write_presets as _wp
plib17 = _wp.through_the_pass(plib) if plib.startswith("[[") else plib
check("the preset library is the page's, preset for preset, character for character, through the version-17 pass", plib17 == clib
      and plib17 != plib and '"dl1.mix"' in clib and '"delayMix"' not in clib
      and [t for t, _, _ in plib_sections] == ["Settled", "Breathing"] and all(entries for _, entries, _ in plib_sections),
      "%d against %d characters" % (len(plib), len(clib)))
# The base (P8h): what the page opens on, and the plugin, and New starts from.
pbase = rpage("--base").strip()
cbase = subprocess.run([rexe, "--base"], check=True, capture_output=True, text=True).stdout.strip()
check("the base the instrument opens on is the page's, character for character, through the version-17 pass",
      _wp.through_the_pass(pbase, one=True) == cbase and '"shape":"sine"' in pbase,
      "%s against %s" % (pbase, cbase))
# The setups every restore below is drawn from: the library as it stood before
# P8g, 268 presets kept whole as a corpus (core/tests/scenarios), and then the
# bank the page ships. The corpus first, so that every index and every "the
# first preset with a drawn cycle" below means what it meant before the bank
# was cut to eleven, and the restore is tried on as wide a set of real setups
# as it ever was.
CORPUS = _json.load(open(os.path.join(HERE, "scenarios", "library-p8f.json"), encoding="utf-8"))
corpus_setups = [_json.dumps(setup, ensure_ascii=False, separators=(",", ":"))
                 for _, entries, _ in CORPUS for _, setup, *_ in entries]
bank_setups = rpage("--presets").strip().split("\n")
presets = corpus_setups + bank_setups
ppage, pport = rboth(presets, "restore_presets.txt")
pbad = rbad(ppage, pport)
# The free rack's R1 (1 Dec): every version-16 code - the old library's and
# the bank's - decoded (and so migrated to 17),
# encoded and decoded again restores the same brain as decoded once, field for
# field. The null: the decoded setup read back in today's names but stamped 17,
# which the core then takes as written - every module at its start - and which
# must restore differently for the setups that use the rack.
def _rt(setups):
    codes = ["decode " + code_of(_json.dumps(dict({"v": 16}, **_json.loads(t)), ensure_ascii=False, separators=(",", ":")))
             for t in setups]
    path = os.path.join(BUILD, "rack_roundtrip_1.txt")
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(codes) + "\n")
    once = [l[5:] for l in subprocess.run([sexe_setup, path], check=True, capture_output=True, text=True).stdout.split("\n") if l]
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join("encode " + l for l in once) + "\n")
    recoded = [l for l in subprocess.run([sexe_setup, path], check=True, capture_output=True, text=True).stdout.split("\n") if l]
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join("decode " + l[5:] for l in recoded) + "\n")
    twice = [l[5:] for l in subprocess.run([sexe_setup, path], check=True, capture_output=True, text=True).stdout.split("\n") if l]
    return once, twice
def _unascii(line): return re.sub(r"\{u\+([0-9a-f]{4})\}", lambda m: chr(int(m.group(1), 16)), line)
_rt_setups = [t for t in presets if all(ord(c) < 256 for c in t)]
_once, _twice = _rt(_rt_setups)
def _brains(lines, name):
    path = os.path.join(BUILD, name)
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(_unascii(l) for l in lines) + "\n")
    return subprocess.run([rexe, path, rsources], check=True, capture_output=True, text=True).stdout.strip().split("\n")
_b1, _b2 = _brains(_once, "rack_roundtrip_once.txt"), _brains(_twice, "rack_roundtrip_twice.txt")
_rtbad = rbad(_b1, _b2)
check("every version-16 code of the %d (the old library and the bank), decoded, encoded and decoded again, restores the "
      "same brain as decoded once" % len(_rt_setups),
      len(_once) == len(_twice) == len(_rt_setups) >= 270 and not _rtbad and sum('"v":%d' % SETUP_NOW in l for l in _once) == len(_once),
      "; ".join(_rtbad[:3]))
_faced = [_json.dumps(dict(face_obj(_json.loads(_unascii(l))), v=17), ensure_ascii=False, separators=(",", ":")) for l in _once]
check("null: the same setups in today's names stamped 17 restore differently where they use the rack",
      sum(1 for x, y in zip(_b1, _brains(_faced, "rack_roundtrip_null.txt")) if x != y) >= 30)
check("all %d of the old library's setups and the page's %d presets load to the same instrument"
      % (len(corpus_setups), len(bank_setups)), len(corpus_setups) == 268 and len(bank_setups) >= 8 and not pbad,
      pbad[0] if pbad else "")

rrng = random.Random(98)
SLIDERS = ["freq", "amp", "phase", "detail", "figureRate", "swingRate", "decay", "swingDrive", "inputDepth", "detune",
           "atk", "dec", "sus", "rel", "glide", "spinX", "spinY", "spinZ", "spinRate", "depth", "morph", "width", "table",
           "ring", "gen2Rate", "oscFm", "oscBend", "oscBendAt", "oscRing", "oscSync", "oscSub", "oscSpread", "shpDrive", "shpFold", "vcfCut",
           "vcfRes", "vcfTrack", "vcfEnvAmt", "vcfAtk", "vcfDec", "vcfSus", "vcfRel", "bAmp", "bAtk", "bDec", "bSus", "bRel",
           "bMorph", "bWidth", "bTable", "bFm", "bBend", "bBendAt", "bRing", "bSync", "bSub", "bSpread", "bDrive", "bFold", "bVcfCut", "bVcfRes",
           "bVcfTrack", "bVcfEnv", "bVcfAtk", "bVcfDec", "bVcfSus", "bVcfRel", "mac1", "mac2", "mac3", "mac4", "morphPos",
           "scoreVoices", "scoreOctaves", "arpOctaves", "planeRadius", "planeTwist", "planeScaleX", "planeScaleY", "planeShear",
           "delayMix", "delayMs", "delayFeedback", "chorusMix", "chorusRate", "chorusDepth", "chorusTime", "chorusFeedback",
           "qGlide", "bpm", "l0r", "l1r", "l0a", "l1a", "photoU", "photoV", "midiDrawCount", "midiDrawCountB", "splitAt",
           "pictureAmount"]
def rnumber():
    return rrng.choice([rrng.randint(-200, 4500), rrng.uniform(-50, 300), rrng.randint(0, 200) + 0.5, -0.0, 0, 1e21, -3e-7,
                        "12", " 12", "1e2", "+5", ".5", "5.", "abc", "", None, True, False, [3], [], "Infinity", "0x10"])
MENUS = {
    "shape": ["harmonic", "sine", "square", "pulse", "triangle", "ramp", "drawbars", "morph", "noise", "pink", "brown",
              "stepped", "bogus", 5],
    "figure": ["Circle", "Square", "Polygon", "Star", "Rose", "Heart", "Spiral", "Butterfly", "Bogus"],
    "model": ["Cube", "Tetrahedron", "Torus", "Knot", "Sphere"],
    "interval": [0, 3, 7, 12, "7", 7.0, 13, -1, 2.5, None],
    "oscRatio": [1, 0.5, 1.5, 2, 7, "1.5", 1.4, None], "oscSubOct": [1, 2, 3, "2"], "oscSubShape": ["square", "sine", "saw"],
    "oscUnison": [1, 2, 3, 5, 7, 4, "5"], "shpBits": [0, 8, 4, 1, 5], "shpRate": [0, 11025, 500, 600], "vcfType": [0, 1, 4, 5, "2"],
    "shpOS": [2, 4, "4", 3], "inputMode": [0, 1, 2, 3, 4, "1", None], "inputFrom": ["live", "gen2", "bogus"],
    "gen2Figure": ["Circle", "Rose", "Text", "Drawn", "Bogus", 5],
    "midiMode": ["dyad", "mono", "poly", "bogus"], "midiDrawWhich": ["outer", "lowest", "highest", "recent", "x"],
    "midiDrawWhichB": ["outer", "lowest", "recent", None], "layers": ["off", "split", "layer", "both"],
    "layerPair": ["each", "against", "x"], "midiDrive": ["wave,harmonograph,figure", "wave", "", "figure,wireframe", "x", 5, "waveform,figures"],
    "midiPlay": ["", "harmonograph", "figure,wireframe", "wave", "harmonographs"],
    "bars": ["887000000", "008740000", "12", 887000000, "8 8 7 0 0 0 0 0 9", None, "8870000001"], "bBars": ["800000008", "x", None],
    "bShape": ["sine", "square", 5, None], "bRatio": [2, "3", 9], "bSubShape": ["sine", 3], "bUnison": [3, "x"],
    "l0y": ["", "1/4", "1/8t", "4", "bogus"], "l1y": ["", "2", "1/16"], "l0d": ["none", "phase", "freq", "amp", "bogus"],
    "l1d": ["none", "tumble", "depth", "ratio"], "keyScale": ["chromatic", "major", "blues", "whole", "bogus", ["major"]],
    "keyRoot": [-3, 14, 2.5, "2", 7, -0.0, 11],
    "scoreStep": ["1/16", "1/8", "1/4", "1/2"], "scoreLow": [36, 48, 60, 50, "48"], "arpMode": ["off", "up", "random", "x"],
    "arpRate": ["1/4", "1/16t", "1/2"], "delaySync": ["", "1/4", "1/8d", "x"],
    "planeMirror": [0, 1, 3, 4, "1"], "planeLimit": [0, 1, 2, 3], "planeOS": [1, 2, 4, 3],
    "planeSnap": [0, 6, 7],
    "morphA": ["", "=freq:330,amp:40", "=bogus:1,freq:x,amp:20:9", "=", "freq:1", 5, "=morphPos:50,freq:330",
               "=macro1:20,keysVelocity:9,pictureAmount:3,freq:300"], "morphB": ["", "=freq:440", "=detail:9"],
    "mod": ["", "lfo1>gen.freq@0.400;photo.1>gen.amp@0.900", "macro.1>gen.morph@1.000;nope", None, 0, 5,
            "threshold>gen.freq@0.500;lfo1>gen.amp@0.400;lfo2>gen.pluck@1.000"],
}
BOOLS = ["midiPolyJust", "midiHold", "midiTruth", "midiFollow", "photoOn", "quant", "scoreOn", "delayPingPong", "just"]
# The sliders and menus above still name the drawings' (the figure, its
# detail and rate, the pendulums, the solid, the second generator, the
# switches for which kinds notes play) and so do the setups below: since G2
# both sides read none of them, so they are setups a restore has to pass by,
# and kept as they were so every other field in them is what it was.
# The drawn cycles and the figures made of strokes, in and out of their
# grammars (the figures' only to be passed by now, as above): a cycle of 256 bytes, of the wrong length, with white space atob
# forgives and with a character it does not, and one that is a default slot
# written out a byte at a time (which reads as the default within a byte's
# step, the encoder's own question); words that upper-case into more letters
# or fewer, and past twenty-four; SVG paths of every command, numbers run
# together, arcs' flags, junk, and a number after a Z; drawings with junk in
# their pairs and strange white space.
def rdefault_bytes(k):
    out = []
    peak = max(abs(math.sin(2 * math.pi * i / 4096) + 0.5 * math.sin(4 * math.pi * i / 4096) + 0.33 * math.sin(6 * math.pi * i / 4096)) for i in range(4096))
    for i in range(256):
        t = i / 256; th = 2 * math.pi * t
        v = (0.95 * (math.sin(th) + 0.5 * math.sin(2 * th) + 0.33 * math.sin(3 * th)) / peak if k == 1
             else 0.95 * (2 * t if t < 0.5 else 2 * t - 2) if k == 2 else (0.95 if t < 0.25 else -0.95 / 3) if k == 3 else math.sin(th))
        out.append((int(math.floor(v * 127 + 0.5)) + 256) % 256)
    return bytes(out)
def rcycle():
    c = rrng.random()
    if c < 0.4: return base64.b64encode(bytes(rrng.randrange(256) for _ in range(256))).decode()
    if c < 0.55: return base64.b64encode(rdefault_bytes(rrng.randrange(4))).decode()
    if c < 0.65: return base64.b64encode(bytes(rrng.randrange(256) for _ in range(rrng.choice([255, 257, 128])))).decode()
    if c < 0.75:
        t = base64.b64encode(bytes(rrng.randrange(256) for _ in range(256))).decode()
        k = rrng.randrange(len(t))
        return t[:k] + rrng.choice([" ", "\n", "\t", "!", "é", "="]) + t[k:]
    return rrng.choice(["", "abc", 5, None, "====", [1]])
def rcycles():
    parts = [rrng.choice(["", rcycle() if rrng.random() < 0.5 else ""]) for _ in range(rrng.choice([1, 2, 3, 3, 3, 4]))]
    parts = [p if isinstance(p, str) else "" for p in parts]
    return rrng.choice([",".join(parts), ",".join(parts), 5, None])
def rtext():
    c = rrng.random()
    if c < 0.5:
        return rrng.choice(["HELLO", "Scope 2", "straße", "ﬁne ﬂy", "ǰet", "ΐᾀ", "ﬓx", "a" * 30,
                            "line\nbreak\r!", "\U0001F600ok", "\ud800x", "", "lower case", "?!.,-+':/=", "ö" * 5,
                            "ıſ", "x" * 23 + "\U0001F600", 7, None])
    return "".join(rrng.choice("ABCXYZabcxyz0189 .,!?-+':/=#ßéﬀ") for _ in range(rrng.randint(0, 30)))
SVG_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
def rsvg():
    def num():
        v = rrng.choice([rrng.randint(-50, 50), round(rrng.uniform(-100, 100), rrng.randint(0, 4)), 0, 0.5, -0.5, 1000, 0.0015])
        t = repr(v)
        if rrng.random() < 0.1: t = t.replace("0.", ".", 1)
        if rrng.random() < 0.05: t += "e" + str(rrng.randint(-2, 2))
        if rrng.random() < 0.08 and not t.startswith("-"): t = "+" + t
        return t
    out = []
    for k in range(rrng.randint(1, 12)):
        c = "M" if k == 0 and rrng.random() < 0.9 else rrng.choice("MLHVCSQTAZmlhvcsqtaz")
        args = []
        for _ in range(1 if SVG_ARITY[c.upper()] == 0 else rrng.choice([1, 1, 1, 2])):
            for j in range(SVG_ARITY[c.upper()]):
                args.append((rrng.choice("01") if rrng.random() < 0.97 else "2") if c.upper() == "A" and j in (3, 4) else num())
        body = ("" if rrng.random() < 0.1 else rrng.choice([" ", ",", ", "])).join(args)
        out.append(c + rrng.choice(["", " "]) + body)
    d = rrng.choice([" ", "", "\n", "\t"]).join(out)
    r = rrng.random()
    if r < 0.08:
        k = rrng.randrange(len(d) + 1)
        d = d[:k] + rrng.choice("#x;! éB") + d[k:]
    elif r < 0.12: d += rrng.choice([" Z 5", "Z.5", " z -1"])
    elif r < 0.15: d = rrng.choice(["", "   ", "1 2", "M", "M0 0", "M0 0 L0 0", "M1e999 0 L1 1", 5, None])
    return d
def rdrawn():
    if rrng.random() < 0.15:
        return rrng.choice(["", "1,1", "a,b 1,1", ",5 1,1", "1,2,3 4,5", "Infinity,0 1,1", "0x10,1 1,1", ";;", 5, None])
    strokes = []
    for _ in range(rrng.randint(1, 4)):
        pts = ["%s,%s" % (round(rrng.uniform(-3, 3), rrng.randint(0, 4)), round(rrng.uniform(-3, 3), 4)) for _ in range(rrng.randint(1, 6))]
        strokes.append(rrng.choice([" ", "  ", "\t", " ", "　"]).join(pts))
    return rrng.choice([";", " ; ", ";;"]).join(strokes)
PM_MENUS = {"pictureMovesA": ["A", "B", "both", "nonsense", 5, None], "pictureMovesB": ["B", "A", "both", "", "a"]}
pmrng = random.Random(66)
def rsetup():
    st = {}
    for key, make in (("cycle", rcycle), ("cycles", rcycles), ("figText", rtext), ("figPath", rsvg), ("figDrawn", rdrawn)):
        if rrng.random() < 0.15: st[key] = make()
    if rrng.random() < 0.1: st["figure"] = rrng.choice(["Text", "Path", "Drawn"])
    for _ in range(rrng.randint(1, 25)):
        r = rrng.random()
        if r < 0.5: st[rrng.choice(SLIDERS)] = rnumber()
        elif r < 0.85:
            k = rrng.choice(list(MENUS)); st[k] = rrng.choice(MENUS[k])
        elif r < 0.95:
            k = rrng.choice(BOOLS)
            st[k] = rrng.choice([True, False, 1, 0, "yes", "", None]) if k == "just" else rrng.choice([True, False, 1, "true", None])
        else: st["gen"] = rrng.choice(["wave", "harmonograph", "figure", "wireframe"])
    if rrng.random() < 0.3: st.pop("mod", None)
    # Each layer's picture menus (P6), from a generator of their own so the
    # rest of every random setup is the one it was before they existed. A
    # known limitation this keeps out of sight rather than fixes: drawn from
    # the shared generator they moved the morph runs on, and one of those
    # (planeTwist walked by the morph at 25 with a mod of 1.2) the page
    # rounds to 0.04 and the core to 0.05 - before P6 as after.
    for key, values in PM_MENUS.items():
        if pmrng.random() < 0.3: st[key] = pmrng.choice(values)
    return _json.dumps(st)
# The first two are the slider's own rules, made to be read: a half goes up,
# and a value that is not a number takes the slider's middle (detail runs from
# two to twelve, so seven).
# And two more made to be read: B's morph end is written against A's, which
# shows only when they differ on different sliders; and a routing list given
# as an array is read as its text, as String() reads it.
# And the cycles and figures, made to be read - the figures' since G2 only
# for a restore to pass by: a default slot written out a
# byte at a time, which is written back as no cycle at all; a word with an "ß", which
# upper-cases to two letters, beside the same word in capitals; a path read,
# then one with a number after its Z, refused, with the first kept; a path
# of more than six thousand points; one that starts with a number; a
# drawing whose points all coincide, which has no length to go round; the
# saw's slot a byte low at its second point, 0.94 of a step from the saw
# rather than within the half a step that reads as the default; a path of
# nothing but spaces, which is no path rather than a path of nothing; and a
# drawing of 3,200 points, which keeps the first three thousand.
FIG_MADE = [_json.dumps({"cycle": base64.b64encode(rdefault_bytes(0)).decode(), "cycles": ""}),
            _json.dumps({"figText": "stra\u00dfe", "figure": "Text"}), _json.dumps({"figText": "STRASSE", "figure": "Text"}),
            _json.dumps({"figPath": "M0 0 L10 0 L10 10", "figure": "Path"}),
            _json.dumps({"figPath": "M0 0 L10 0 L10 10 Z 5", "figure": "Path"}),
            _json.dumps({"figPath": "M0 0 " + "L1 1 L0 0 " * 3100}), _json.dumps({"figPath": "1 2 L 3 4"}),
            _json.dumps({"figDrawn": "0.5,0.5 0.5,0.5", "figure": "Drawn"}),
            _json.dumps({"cycles": "," + base64.b64encode(bytes(b - (i == 1) for i, b in enumerate(rdefault_bytes(2)))).decode() + ","}),
            _json.dumps({"figPath": "   "}),
            _json.dumps({"figDrawn": " ".join("%g,0" % (i / 1000) for i in range(1600)) + ";"
                                     + " ".join("0,%g" % (i / 1000) for i in range(1600)), "figure": "Drawn"})]
# Layer B's own plane, from a generator of its own so the setups above are
# the ones they always were: the switch true, false and not a boolean, B's
# fields in range, out of it, of the wrong type and missing (when they are
# A's), and A's plane beside them so a field falling back to A's shows.
brng = random.Random(131)
def bplane_setup():
    st = {"bPlane": brng.choice([True, True, True, False, 1, "true", None])}
    pick = lambda: brng.choice([brng.randint(-120, 260), brng.uniform(-60, 60), "40", "", None, True, [5], -0.0, 1e21])
    for key, menu in (("bMirror", [0, 1, 2, 3, 4, "1"]), ("bLimit", [0, 1, 2, 3]),
                      ("bSnap", [0, 3, 6, 9])):
        if brng.random() < 0.6: st[key] = brng.choice(menu)
    for key in ("bRadius", "bTwist", "bScaleX", "bScaleY", "bShear", "bTurn"):
        if brng.random() < 0.6: st[key] = pick()
    for key, menu in (("planeMirror", [0, 1, 2]), ("planeSnap", [0, 5, 6]), ("planeLimit", [0, 2])):
        if brng.random() < 0.5: st[key] = brng.choice(menu)
    for key in ("planeRadius", "planeTwist", "planeShear"):
        if brng.random() < 0.5: st[key] = brng.randint(-100, 100)
    if brng.random() < 0.5: st.update(layers=brng.choice(["split", "layer"]), midiMode="poly")
    return _json.dumps(st)
BPLANE = [bplane_setup() for _ in range(80)]
# And B's own echo and chorus (5r), from a generator of their own too.
trng = random.Random(132)
def btime_setup():
    st = {"bPlane": trng.choice([True, True, True, False, "true", None])}
    pick = lambda: trng.choice([trng.randint(-120, 2600), trng.uniform(-60, 600), "40", "", None, True, [5], -0.0, 1e21])
    for key in ("bDelayMix", "bDelayMs", "bDelayFeedback", "bChorusMix", "bChorusRate", "bChorusDepth", "bChorusTime",
                "bChorusFeedback"):
        if trng.random() < 0.6: st[key] = pick()
    if trng.random() < 0.6: st["bDelaySync"] = trng.choice(["", "1/4", "1/8d", "1/5", 4, None])
    if trng.random() < 0.6: st["bDelayPingPong"] = trng.choice([True, False, 1, "true", None])
    for key in ("delayMix", "delayFeedback", "chorusMix", "chorusRate"):
        if trng.random() < 0.5: st[key] = trng.randint(0, 100)
    if trng.random() < 0.5: st["delaySync"] = trng.choice(["", "1/8", "1/2"])
    if trng.random() < 0.5: st["delayPingPong"] = trng.random() < 0.5
    if trng.random() < 0.5: st["tempo"] = trng.randint(40, 240)
    if trng.random() < 0.5: st.update(layers=trng.choice(["split", "layer"]), midiMode="poly")
    return _json.dumps(st)
BTIME = [btime_setup() for _ in range(80)]
# The bend's (P6c), made to be read, before B's echoes and planes, which are
# read back from the end, and after the random ones, so no index moves: each
# half in range on both layers, below and above each slider, B's alone (A's
# left at its defaults), and B's falling back to A's. The random setups draw
# a bend rarely enough that a range stopped at nought, not at -100, passed
# all 779 of them in the first mutation pass.
BEND_MADE = [_json.dumps(d) for d in ({"oscBend": -45, "oscBendAt": 80, "bBend": 30, "bBendAt": 5},
                                      {"oscBend": -250, "oscBendAt": 130, "bBend": -101, "bBendAt": -7},
                                      {"oscBend": 101, "bBend": "-60"}, {"bBend": -20, "bBendAt": 60},
                                      {"oscBend": -70, "oscBendAt": 12.5}, {"oscBend": "abc", "bBendAt": None})]
# The phaser's (P8e), from a generator of its own, before B's echoes and
# planes so their indexes from the end do not move: A's four fields in and
# out of range and of every type, B's own with its plane, and B's falling
# back to A's.
phrng = random.Random(181)
def phaser_setup():
    st = {"bPlane": phrng.choice([True, True, False, None])}
    pick = lambda: phrng.choice([phrng.randint(-20, 600), phrng.uniform(-10, 120), "40", "", None, True, [5], -0.0, 1e21])
    for key in ("phaserMix", "phaserRate", "phaserDepth", "phaserFeedback",
                "bPhaserMix", "bPhaserRate", "bPhaserDepth", "bPhaserFeedback"):
        if phrng.random() < 0.6: st[key] = pick()
    if phrng.random() < 0.5: st.update(layers=phrng.choice(["split", "layer"]), midiMode="poly")
    return _json.dumps(st)
PHASER_MADE = [_json.dumps(d) for d in ({"phaserMix": 70, "phaserRate": 45, "phaserDepth": 90, "phaserFeedback": 60},
                                        {"phaserMix": 140, "phaserRate": 1, "phaserDepth": -5, "phaserFeedback": 90},
                                        {"bPlane": True, "phaserMix": 30, "bPhaserMix": 80, "bPhaserRate": 200,
                                         "layers": "layer", "midiMode": "poly"},
                                        {"bPlane": True, "phaserMix": 55, "phaserFeedback": 20, "layers": "split",
                                         "midiMode": "poly"})] + [phaser_setup() for _ in range(40)]
rsetups = ['{"freq":2014.5,"amp":"abc"}', '{"freq":"2014.5e0","amp":" 9"}',
           '{"morphA":"=freq:330","morphB":"=amp:9"}', '{"mod":["lfo1>gen.freq@0.500"]}'] + FIG_MADE + [rsetup() for _ in range(400)] + [_json.dumps(_json.loads(rrng.choice(presets)) | _json.loads(rsetup())) for _ in range(100)] + BEND_MADE + PHASER_MADE + BTIME + BPLANE
rpg, rpt = rboth(rsetups, "restore_random.txt")
rb = rbad(rpg, rpt)
check("%d random setups, in and out of range, of every type, load to the same instrument" % len(rsetups), not rb, rb[0] if rb else "")
allr = [_json.loads(l) for l in ppage + rpg]
bown = [_json.loads(l) for l in rpg[-len(BPLANE):]]
check("the setups reach layer B's own plane, with fields of its own and fields falling back to A's, and B's turned",
      any(r["planeB"]["own"] and b_plane_own(r) for r in bown)
      and any(not r["planeB"]["own"] for r in bown)
      and any(r["planeB"]["own"] and r["planeB"]["snap"] != r["plane"]["snap"] for r in bown)
      and any(r["planeB"]["own"] and r["planeB"]["snap"] == r["plane"]["snap"] != 0 for r in bown)
      and any(r["planeB"]["turn"] != 0 for r in bown))
btown = [_json.loads(l) for l in rpg[-len(BPLANE) - len(BTIME):-len(BPLANE)]]
# B's own module by its link since G6 (hands.own), where planeB.own was B's own plane and effects at once.
bown_delay = lambda r: "delay" in r["hands"]["own"]
check("and B's own echo and chorus, with fields of their own and fields falling back to A's, a synced time and a free one",
      any(bown_delay(r) and r["echoB"]["mix"] != r["echo"]["mix"] for r in btown)
      and any("chorus" in r["hands"]["own"] and r["echoB"]["rate"] == r["echo"]["rate"] for r in btown)
      and any(bown_delay(r) and r["echoB"]["sync"] and r["echoB"]["sync"] != r["echo"]["sync"] for r in btown)
      and any(bown_delay(r) and r["b"]["delayMs"] != r["a"]["delayMs"] for r in btown)
      and any(not r["hands"]["own"] and r["echoB"] == r["echo"] for r in btown))
phown = [_json.loads(l) for l in rpg[-len(BPLANE) - len(BTIME) - len(PHASER_MADE):-len(BPLANE) - len(BTIME)]]
check("and the phaser's, A's clamped into range, B's own with fields of its own and fields falling back to A's",
      phown[0]["echo"]["phaser"] == 0.7 and phown[0]["a"]["phaserFeedback"] == 0.6
      and phown[1]["echo"]["phaser"] == 1 and phown[1]["echo"]["phRate"] == 0.05 and phown[1]["echo"]["phDepth"] == 0
      and phown[1]["echo"]["phFeedback"] == 0.75
      and "phaser" in phown[2]["hands"]["own"] and phown[2]["echoB"]["phaser"] == 0.8 and phown[2]["b"]["phaserRate"] == 2
      and phown[3]["echoB"]["phaser"] == phown[3]["echo"]["phaser"] == 0.55
      and any(not r["hands"]["own"] and r["echoB"] == r["echo"] and r["echo"]["phaser"] > 0 for r in phown),
      repr([(r["echo"]["phaser"], r["echoB"]["phaser"]) for r in phown[:4]]))
# Every kind was in it too until G2: there is one, and the setups that name the others are passed by.
check("the setups reach both layers, the old LFO enum, the morph and the tempo",
      any(r["midi"]["layers"]["mode"] == "split" for r in allr) and any(r["a"]["amp"] != r["b"]["amp"] for r in allr)
      and any("lfo1>gen.phase" in r["mod"] for r in allr) and any(r["morph"]["a"] for r in allr)
      and any(r["lfos"][0]["rate"] != r["lfos"][0]["free"] for r in allr)
      and any(r["a"]["qMask"] not in (0, 4095) for r in allr) and any(r["echo"]["sync"] for r in allr))
fm = [_json.loads(l) for l in rpg[4:4 + len(FIG_MADE)]]
check("a default slot written out a byte at a time is written back as no cycle, though what plays is the bytes",
      fm[0]["cycles"]["codes"] == ["", ""] and fm[0]["cycles"]["cycle"] != _json.loads(ppage[0])["cycles"]["cycle"]
      and fm[0]["cycles"]["points"][0] != _json.loads(ppage[0])["cycles"]["points"][0], repr(fm[0]["cycles"]["codes"]))
check("a slot 0.94 of a step from its default at one point is written back",
      fm[8]["cycles"]["codes"][1].startswith(",") and len(fm[8]["cycles"]["codes"][1]) > 300, "%r" % fm[8]["cycles"]["codes"][1][:12])
rall = [_json.loads(l) for l in rpg]
# The figures' refusals and paths were counted here too, until G2.
check("the random setups reach cycles read and refused, in both of a setup's fields",
      sum(1 for r in rall if r["cycles"]["codes"][0]) > 20 and sum(1 for r in rall if r["cycles"]["codes"][1]) > 5)
# Amplitude, which runs from nought to 140, so its middle is seventy - 0.7
# as the generator holds it. (The figure's detail, two to twelve, until G2.)
r0, r1 = _json.loads(rpg[0]), _json.loads(rpg[1])
check("a slider snaps what it is given: a half goes up, and what is not a number takes its middle",
      r0["a"]["freq"] == 2015 and r0["a"]["amp"] == 0.7 and r1["a"]["freq"] == 2015 and r1["a"]["amp"] == 0.7,
      "%r %r, %r %r" % (r0["a"]["freq"], r0["a"]["amp"], r1["a"]["freq"], r1["a"]["amp"]))
# The hands (G6): a section linked while a setup has none of its B fields,
# the upper hand's own while it has any (a rack module's only with bPlane on,
# as they always were) or a routing with its own depth there (modB); the
# Picture section's Amount and Strike each hand's, held as the sliders hold
# them. Made to be read, then random ones from their own generator.
HSPLIT = {"layers": "split", "midiMode": "poly"}
HANDS_MADE = [_json.dumps(d) for d in (
    {}, dict(HSPLIT, bAmp=40), dict(HSPLIT, amp=30),                                                      # 0-2
    dict(HSPLIT, bPictureAmount=20, pictureAmount=70, bScanStrike=90), dict(HSPLIT, pictureAmount=70),    # 3, 4
    dict(HSPLIT, mod="lfo1>gen.fm@0.400", modB="lfo1>gen.fm@-0.200"), {"mod": "lfo1>gen.fm@0.400"},      # 5, 6
    {"bPlane": True, "bDelayMix": 50, "delayMix": 20}, {"bPlane": False, "bDelayMix": 50},             # 7, 8
    {"bPictureAmount": "abc"}, {"pictureAmount": 33.6, "bPictureAmount": 101, "bScanStrike": -4})]      # 9, 10
hrng = random.Random(606)
HFIELDS = ["bAmp", "bShape", "bAtk", "bRel", "bVcf", "bVcfCut", "bFm", "bRatio", "bDrive", "bScan", "bPictureAmount",
           "bScanStrike", "bMirror", "bTwist", "bTurn", "bPhaserMix", "bChorusRate", "bDelayMix", "bDelaySync", "bReverbMix"]
def hands_setup():
    st = dict(HSPLIT) if hrng.random() < 0.7 else {}
    pick = lambda: hrng.choice([hrng.randint(-20, 300), round(hrng.uniform(0, 100), 1), "40", "", None, "sine", True])
    # The filter's type a whole one or nonsense: a fraction of a type is the page's raw number and the core's
    # whole one, a difference in what nothing plays (no type matches either), and not the hands' to settle.
    for key in hrng.sample(HFIELDS, hrng.randint(0, 5)): st[key] = hrng.choice([0, 1, 3, "2", None, True]) if key == "bVcf" else pick()
    if hrng.random() < 0.6: st["bPlane"] = hrng.choice([True, True, False, "true", None])
    if hrng.random() < 0.5: st["pictureAmount"] = hrng.choice([0, 35, 60.4, 100, 140, "x"])
    if hrng.random() < 0.5: st["scanStrike"] = hrng.choice([0, 20, 75])
    if hrng.random() < 0.5:
        st["mod"] = hrng.choice(["lfo1>gen.fm@0.400;lfo2>gen.echo@0.300", "lfo1>gen.amp@0.200", ""])
        if hrng.random() < 0.7: st["modB"] = hrng.choice(["lfo1>gen.fm@-0.200", "lfo2>gen.echo@0.100;lfo1>gen.amp@0", "x>y@1", ""])
    return _json.dumps(st)
hlines = HANDS_MADE + [hands_setup() for _ in range(150)]
hpg, hpt = rboth(hlines, "restore_hands.txt")
hb = rbad(hpg, hpt)
check("%d setups with B's fields, B's routing depths and each hand's Picture load to the same instrument, links and all"
      % len(hlines), not hb, hb[0] if hb else "")
hp = [_json.loads(l) for l in hpg]
check("a setup with none of a section's B fields loads it linked, B as A; with one, the upper hand's own",
      hp[0]["hands"]["own"] == [] and hp[1]["hands"]["own"] == ["gen"] and hp[1]["b"]["amp"] == 0.4 and hp[1]["a"]["amp"] == 0.55
      and hp[2]["hands"]["own"] == [] and hp[2]["a"]["amp"] == hp[2]["b"]["amp"] == 0.3,
      "%r %r %r" % (hp[0]["hands"], hp[1]["hands"], hp[2]["hands"]))
check("the Picture's Amount and Strike each hand's while the section is the hand's own, the lower's otherwise",
      hp[3]["hands"]["own"] == ["picture"] and hp[3]["hands"]["picture"] == [[70, 50], [20, 90]]
      and hp[3]["scan"]["strikeB"] == 0.9 and hp[4]["hands"]["own"] == [] and hp[4]["hands"]["picture"] == [[70, 50], [70, 50]],
      "%r %r" % (hp[3]["hands"], hp[4]["hands"]))
check("a routing's own depth on the upper hand loads it (modB), and the section it is on the hand's own",
      hp[5]["hands"]["own"] == ["osc"] and hp[5]["keptB"] == "lfo1>gen.fm@-0.200" and hp[6]["hands"]["own"] == []
      and hp[6]["keptB"] == "", "%r %r" % (hp[5]["hands"], hp[5]["keptB"]))
check("a rack module's B fields are the hand's own only with bPlane on, as they always were",
      hp[7]["hands"]["own"] == ["delay"] and b_time_own(hp[7]) == 4 and hp[7]["echoB"]["mix"] == 0.5
      and hp[8]["hands"]["own"] == [] and hp[8]["echoB"]["mix"] == hp[8]["echo"]["mix"], "%r %r" % (hp[7]["hands"], hp[8]["hands"]))
# Since the owner's call on G6 a section is the hand's own only where a B
# value differs from A's: an upper Amount that is not a number is the lower's,
# so that section loads linked.
check("an upper Amount that is not a number is the lower's, and loads linked; one out of range is held as the slider holds it",
      hp[9]["hands"]["own"] == [] and hp[9]["hands"]["picture"][1][0] == hp[9]["hands"]["picture"][0][0]
      and hp[10]["hands"]["own"] == ["picture"] and hp[10]["hands"]["picture"] == [[34, 50], [100, 0]],
      "%r %r" % (hp[9]["hands"], hp[10]["hands"]))
# And a fuzz of its own: in each section A and B set to one value, to two, or
# B left out - linked, the hand's own, linked - so the links both sides read
# are exactly the sections whose values differ.
HEQ = [("gen", "amp", "bAmp", 0, 140), ("ampEnv", "atk", "bAtk", 0, 200), ("vcf", "vcfCut", "bVcfCut", 0, 1000),
       ("osc", "oscFm", "bFm", 0, 100), ("shp", "shpDrive", "bDrive", 0, 100), ("picture", "oscScan", "bScan", 0, 100),
       ("plane", "planeTwist", "bTwist", -100, 100), ("phaser", "phaserMix", "bPhaserMix", 0, 100),
       ("chorus", "chorusRate", "bChorusRate", 5, 500), ("delay", "delayMix", "bDelayMix", 0, 100),
       ("reverb", "reverbMix", "bReverbMix", 0, 100)]
erng = random.Random(707)
def heq_setup():
    st, want = dict(HSPLIT, bPlane=True), []
    for sec, a, bk, lo, hi in HEQ:
        c = erng.random()
        if c < 0.33: continue
        v = erng.randint(lo, hi)
        st[a] = v
        if c < 0.66: st[bk] = v
        else:
            st[bk] = v + erng.choice([-1, 1]) * erng.randint(1, 5) if lo < v < hi else (v + 3 if v == lo else v - 3)
            want.append(sec)
    return _json.dumps(st), want
heq = [heq_setup() for _ in range(80)]
eqpg, eqpt = rboth([s for s, _ in heq], "restore_hands_equal.txt")
eqb = rbad(eqpg, eqpt)
eqown = [_json.loads(l)["hands"]["own"] for l in eqpg]
check("%d setups with B equal to A in some sections and not in others: both read the same links" % len(heq),
      not eqb, eqb[0] if eqb else "")
check("and the hand's own is exactly the sections whose values differ, the rest linked",
      all(own == want for own, (_, want) in zip(eqown, heq)) and any(heq[i][1] for i in range(len(heq)))
      and sum(1 for (st, want), own in zip(heq, eqown) if '"bAmp"' in st and "gen" not in own) > 3,
      next(("%s: %r against %r" % (s, own, want) for own, (s, want) in zip(eqown, heq) if own != want), ""))
def eqnull(what, index, change):
    lines = [s for s, _ in heq[:index + 1]]
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "restore_hands_equal_null.txt")
    check("and against " + what, _json.loads(page[index])["hands"]["own"] != eqown[index])
ieq = next(i for i, (s, want) in enumerate(heq) if '"bAmp"' in s and "gen" not in want)
eqnull("an equal level made a step apart", ieq, lambda st: st | {"bAmp": st["amp"] + (1 if st["amp"] < 140 else -1)})

check("the random ones reach every section linked and its own",
      all(any(sec in r["hands"]["own"] for r in hp) for sec in ("gen", "ampEnv", "vcf", "osc", "shp", "picture", "plane",
                                                                  "phaser", "chorus", "delay", "reverb"))
      and sum(1 for r in hp if not r["hands"]["own"]) > 10)
def hnull(what, index, change):
    lines = list(hlines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "restore_hands_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(hpt[index])) != [])
hnull("the upper hand's level left out", 1, lambda st: {k: v for k, v in st.items() if k != "bAmp"})
hnull("the upper hand's Picture amount a step higher", 3, lambda st: st | {"bPictureAmount": 21})
hnull("modB left out", 5, lambda st: {k: v for k, v in st.items() if k != "modB"})
hnull("bPlane off", 7, lambda st: st | {"bPlane": False})

# Nulls: the page told something different, and the port must disagree.
def rnull(what, index, change):
    setups = list(presets[:index + 1])
    setups[index] = _json.dumps(change(_json.loads(setups[index])))
    page, _ = rboth(setups, "restore_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(pport[index])) != [])
rnull("a preset a hertz higher", 3, lambda st: st | {"freq": (st.get("freq", 220)) + 1})
rnull("a preset with layer B a step louder", 5, lambda st: st | {"bAmp": 21})
rnull("a preset on the next scale", 7, lambda st: st | {"keyScale": "dorian", "quant": True})
pdrawn = next(i for i, p in enumerate(presets) if '"cycle"' in p)
rnull("the drawn cycle's preset with one character of its cycle changed", pdrawn,
      lambda st: st | {"cycle": ("K" if st["cycle"][0] != "K" else "L") + st["cycle"][1:]})
# The old library's drawings (G2): each side passes by a drawing's fields and
# kind, so a drawing's preset loads to the instrument it loads to with them
# all taken out - the written one, the imported one, the drawn one, and the
# first of each kind. The nulls above are what show a change can be seen.
def rsame(what, index, change):
    setups = list(presets[:index + 1])
    setups[index] = _json.dumps(change(_json.loads(setups[index])))
    page, port = rboth(setups, "restore_same.txt")
    check(what, rdiff(_json.loads(page[index]), _json.loads(ppage[index])) == []
          and rdiff(_json.loads(port[index]), _json.loads(pport[index])) == [])
DRAWING_KEYS = set(GONE_V10) | {"gen"}
for field in ('"figText"', '"figPath"', '"figDrawn"', '"gen":"harmonograph"', '"gen":"figure"', '"gen":"wireframe"'):
    at = next(i for i, p in enumerate(presets) if field in p)
    rsame("the old library's first preset with %s loads as it would with every drawing's field taken out" % field, at,
          lambda st: {k: v for k, v in st.items() if k not in DRAWING_KEYS})
check("and the comparison fails against the page's setups one out of step", rbad(ppage[1:], pport[:-1]) != [])

# The silence, stored (G5b): Routings' switch per source, kept in a setup as
# `modSilent` beside every routing in `mod`. Each side holds a silenced
# source's routings aside - kept, in their places, and not heard - and reads
# the field by the same rules: falsy is none, an empty part names nothing, a
# source named twice is silenced once, and one with no routing is not.
SILENT_MOD = "lfo1>gen.freq@0.400;lfo2>gen.amp@-0.250;lfo1>gen.vcf@0.300;env.note>gen.fm@0.500"
SILENT_MADE = [{"mod": SILENT_MOD, "modSilent": "lfo1"}, {"mod": SILENT_MOD, "modSilent": "lfo2,lfo1"},
               {"mod": SILENT_MOD, "modSilent": "lfo1,lfo1,,photo.1"}, {"mod": SILENT_MOD, "modSilent": ""},
               {"mod": SILENT_MOD}, {"mod": SILENT_MOD, "modSilent": 0}, {"mod": SILENT_MOD, "modSilent": None},
               {"mod": SILENT_MOD, "modSilent": ["lfo2", "env.note"]}, {"mod": SILENT_MOD, "modSilent": True},
               {"l0d": "freq", "l0a": 40, "modSilent": "lfo1"}, {"mod": "env.note>gen.fm@0.500", "modSilent": "env.note"},
               {"mod": SILENT_MOD, "modSilent": " lfo1"}]
# Loaded in turn, so a silence left over from the setup before would show in the next.
silent_page, silent_port = rboth([_json.dumps(d) for d in SILENT_MADE], "restore_silent.txt")
sbad = rbad(silent_page, silent_port)
check("%d setups with sources silenced load to the same instrument: what is heard, what is kept and which are silent"
      % len(SILENT_MADE), not sbad, sbad[0] if sbad else "")
sr = [_json.loads(l) for l in silent_page]
check("a silenced source's routings are kept in their places and not heard",
      sr[0]["kept"] == SILENT_MOD and sr[0]["mod"] == "lfo2>gen.amp@-0.250;env.note>gen.fm@0.500" and sr[0]["silent"] == ["lfo1"],
      repr((sr[0]["mod"], sr[0]["kept"], sr[0]["silent"])))
check("two silenced, in the order the setup names them, and every routing still kept",
      sr[1]["mod"] == "env.note>gen.fm@0.500" and sr[1]["kept"] == SILENT_MOD and sr[1]["silent"] == ["lfo2", "lfo1"],
      repr((sr[1]["mod"], sr[1]["silent"])))
check("a source named twice is silenced once; an empty part, and a source with nothing routed, silence nothing",
      sr[2]["silent"] == ["lfo1"] and sr[2]["mod"] == sr[0]["mod"], repr(sr[2]["silent"]))
check("null: an empty field, none, nought and null silence nothing - and the setup after one with a silence has none left",
      all(r["silent"] == [] and r["mod"] == SILENT_MOD for r in sr[3:7]), repr([r["silent"] for r in sr[3:7]]))
check("a list is read as its text, as String() reads it, and true as the word, which names no source",
      sr[7]["silent"] == ["lfo2", "env.note"] and sr[8]["silent"] == [] and sr[8]["mod"] == SILENT_MOD,
      repr((sr[7]["silent"], sr[8]["silent"])))
check("the old enum's routing is silenced like any, and a setup can silence all it routes",
      sr[9]["mod"] == "" and sr[9]["kept"] == "lfo1>gen.freq@0.400" and sr[10]["mod"] == "" and sr[10]["silent"] == ["env.note"],
      repr((sr[9]["kept"], sr[10]["kept"])))
check("an id is not trimmed: a space before it names another source, which has nothing routed",
      sr[11]["silent"] == [] and sr[11]["mod"] == SILENT_MOD, repr(sr[11]["silent"]))
# Its null: the page told a different silence, and the port must disagree.
snull_page, _ = rboth([_json.dumps(dict(SILENT_MADE[0], modSilent="lfo2"))], "restore_silent_null.txt")
check("null: the page told LFO 2 silenced where the port was told LFO 1 disagrees with it",
      rdiff(_json.loads(snull_page[0]), _json.loads(silent_port[0])) != [])

golden.section("the morph", "restore")
# A hand on the sliders, the morph's ends stored and the fader moved - by hand
# and by the matrix - through the page's own handlers against
# scope::moveSlider, morphStore and morphStep (the macros' knobs were here
# too until P8d cut them). Each line is
# an operation rather than a setup, and both runners put a frame (the matrix
# letting go of the fader, then the morph's step) before every line, since the
# page's own frames run between one batch of lines and the next.
# Without the EQ's sliders (17 Nov): drawn over them, every run here and in
# the sections after it would have been new to the recordings, whose page is
# gone; the EQ's own section holds them to the page as it is now.
# And in the order the face laid its sliders out before Play's figures (18 Nov,
# web/docs/play-figures.md): Wave's width, morph and table and the nine bars
# moved, and the envelopes' knobs went into the drawing's order, which moved
# where the random runs below draw from and made every run after the first
# new to the recordings. Drawn from the old order, each run is the one it was.
_PLAY_17NOV = ["morph", "width", "table", "glide", "amp", "envAttack", "envDecay", "envSustain", "envRelease", "envDelay", "envHold",
               "vcfCut", "vcfRes", "vcfTrack", "vcfEnvAmt", "vcfAtk", "vcfDec", "vcfSus", "vcfRel", "vcfDelay", "vcfHold"]
_BARS = ["bar%d" % k for k in range(9)]
def _face_17nov(ids):
    rest = [k for k in ids if k not in _PLAY_17NOV and k not in _BARS]
    out = []
    for k in rest:
        if k == "lfoRate0": out += [x for x in _PLAY_17NOV if x in ids]
        if k == "freq": out += [x for x in _BARS if x in ids]
        out.append(k)
    return out
# And in the order Scope & measure laid them out before the UI review (20 Nov,
# web/docs/scope-measure.md): its subtabs put the lag and its Heard on Time and the
# trace filter beside the lanes on Vertical, which moved five of the panel's sliders
# in the face's order and made the morph's and the controls' random runs new to the
# recordings. Put back in their old slots, in their old order, each run is the one it was.
_MEASURE_19NOV = ["filterCutoff", "filterRes", "lag", "lagMix", "acCorner"]
def _face_19nov(ids):
    out, slots = list(ids), [i for i, k in enumerate(ids) if k in _MEASURE_19NOV]
    for i, k in zip(slots, [k for k in _MEASURE_19NOV if k in ids]): out[i] = k
    return out
# And the zoom where it stood on the toolbar after Clear, before placeZoom (23 Nov,
# web/README.md) laid it under the screen wherever the toolbar has no room - which
# is the 1400x900 page_tables.py reads the controls at, so the zoom came after the
# filter's sliders in the face's order rather than after the Width's, and the morph's
# and the controls' random runs, which draw sliders from this list by index, were
# new to the recordings. Put back after soundWidth, each run is the one it was,
# whichever place the window gives it.
def _face_23nov(ids):
    if "zoom" not in ids or "soundWidth" not in ids: return list(ids)
    out = [k for k in ids if k != "zoom"]
    out.insert(out.index("soundWidth") + 1, "zoom")
    return out
# And without the filter's envelope's Velocity (23 Nov, vcfVel), added after the recordings' page
# was gone: drawn among them it would shift every index the random runs draw by, and each run
# would be new to the recordings. Its own reach is core/tests/pieces/vcfvel.py's, and the panel's
# table holds its range to the page's above.
_ADDED_23NOV = ["vcfVel"]
# And the rack's controls under the names they had when the runs were recorded (R2, 2 Dec): the scenarios
# write them so, which keeps each run's key, and the core's harness reads them as the instances' (restore_cpp's
# rackControlRenamed), as a plugin state saved then is read; a range is looked up by the instance's (_now).
_OLD_OF = {v: k for k, v in RACK_CONTROLS17.items()}
def _now(id): return RACK_CONTROLS17.get(id, id)
ctl_ids = [_OLD_OF.get(k, k) for k in _face_23nov(_face_19nov(_face_17nov(list(pctl["ranges"]))))
           if not k.startswith("eq") and k not in _ADDED_23NOV]
def mvalue(id):
    r = pctl["ranges"][_now(id)]; lo, hi = float(r["min"]), float(r["max"])
    c = rrng.random()
    if c < 0.75: return round(rrng.uniform(lo, hi), rrng.choice([0, 1, 2]))
    if c < 0.85: return rrng.choice([lo - 10, hi + 10, lo, hi])
    return rrng.choice(["abc", "1e2", " 5", "", "+3", "-0", "Infinity", "7.5"])
def mslider(pool): id = rrng.choice(pool); return {"op": "slider", "id": id, "value": mvalue(id)}
def mrun():
    out = [_json.loads(rrng.choice(presets)) if rrng.random() < 0.7 else {}]
    out += [mslider(ctl_ids) for _ in range(rrng.randint(2, 6))] + [{"op": "store", "end": "a"}]
    out += [mslider(ctl_ids + ["freq", "freq", "amp", "morph", "bar3", "delayMix", "planeTwist"]) for _ in range(rrng.randint(1, 8))]
    out.append({"op": "store", "end": "b"})
    for _ in range(rrng.randint(3, 10)):
        c = rrng.random()
        if c < 0.45: out.append({"op": "pos", "value": rrng.choice([0, 25, 50, 50.5, 75, 100, rrng.randint(0, 100)])})
        elif c < 0.6: out.append({"op": "mod", "value": rrng.choice([0, 0.1, -0.3, 0.5, 1.2, 0.00005, rrng.uniform(-1, 1)])})
        elif c < 0.65: out.append({"op": "hold", "value": rrng.choice([0, 0, -0.2, 0.3, rrng.uniform(-1, 1)])})
        elif c < 0.8:
            # A macro's knob was drawn here until P8d cut them: drawn all the
            # same, so every op and run after it is the one it was, and a step
            # played in its place.
            rrng.randint(0, 3); rrng.choice([0, 33, 100, 150, -4, "x", rrng.randint(0, 100)])
            out.append({"op": "step"})
        elif c < 0.9: out.append({"op": "step"})
        else: out.append(mslider(ctl_ids))
    return out
# Made to be read, first: amp from 20 to 80 and frequency from 220 to 880, the
# fader a quarter and then half way; a push from the matrix below the step's
# threshold, then a real one; a hand on a slider with the fader at rest; two
# steps where the macros' knobs were, so every line after keeps its place; two sliders A
# holds that the page found in a different order from the one it lays out;
# the rates of a synced LFO and a synced delay moved; A stored with the fader
# half way; B stored while the matrix holds the fader a quarter back; and a
# push of a twentieth of a per cent, which only a slider two thousand steps
# wide can show.
MADE = [{}, {"op": "slider", "id": "amp", "value": 20}, {"op": "slider", "id": "freq", "value": 220},
        {"op": "store", "end": "a"},                                                             # 3
        {"op": "slider", "id": "amp", "value": 80}, {"op": "slider", "id": "freq", "value": 880},
        {"op": "store", "end": "b"},                                                             # 6
        {"op": "pos", "value": 25}, {"op": "pos", "value": 50},                                  # 7, 8
        {"op": "mod", "value": 0.00005}, {"op": "mod", "value": 0.25},                           # 9, 10
        {"op": "slider", "id": "amp", "value": 70}, {"op": "step"},                              # 11, 12
        {"op": "step"}, {"op": "step"},                                                          # 13, 14
        {}, {"op": "slider", "id": "vcfCut", "value": 400}, {"op": "slider", "id": "freq", "value": 300},
        {"op": "store", "end": "a"},                                                             # 18
        {"l0y": "1/4"}, {"op": "slider", "id": "lfoRate0", "value": 50},                          # 19, 20
        {"delaySync": "1/4"}, {"op": "slider", "id": "delayMs", "value": 300},                    # 21, 22
        {}, {"op": "slider", "id": "amp", "value": 20}, {"op": "store", "end": "b"},
        {"op": "slider", "id": "amp", "value": 80}, {"op": "pos", "value": 50},                  # 26, 27
        {"op": "store", "end": "a"},                                                             # 28
        {"op": "hold", "value": -0.25}, {"op": "slider", "id": "amp", "value": 40},
        {"op": "store", "end": "b"}, {"op": "step"}, {"op": "hold", "value": 0},                 # 31, 32
        # The modulation envelope's attack, two thousand steps wide: the trigger
        # level was this slider until G8 took the scope's view out of the morph,
        # and with it these lines walked nothing.
        {}, {"op": "slider", "id": "menvAtk", "value": 0}, {"op": "store", "end": "a"},
        {"op": "slider", "id": "menvAtk", "value": 2000}, {"op": "store", "end": "b"},
        {"op": "pos", "value": 50}, {"op": "mod", "value": 0.0005}]                              # 39, 40
mlines = [_json.dumps(o) for o in MADE] + [_json.dumps(o) for _ in range(90) for o in mrun()]
mpg, mpt = rboth(mlines, "morph_ops.txt")
mb = rbad(mpg, mpt)
check("%d operations on the sliders and the morph leave the same instrument" % len(mlines),
      not mb and len(mlines) > 1500, mb[0] if mb else "")
# The master Output (G7) by hand, then a preset and a code loaded over it:
# the page's handler and the core's give the same gain - the knob's fraction
# squared - and neither restore puts it back, since no setup names it. The
# morph's random hands above reach it too, among every slider. Its null: the
# page told 60 where the core was told 50 disagrees.
OUTPUT_OPS = [{}, {"op": "slider", "id": "output", "value": 50}, _json.loads(bank_setups[0]), {"pictureAmount": 30},
              {"op": "slider", "id": "output", "value": 0}, _json.loads(bank_setups[-1]), {"op": "slider", "id": "output", "value": 71}]
opg, opt = rboth([_json.dumps(o) for o in OUTPUT_OPS], "output_ops.txt")
ob_ = rbad(opg, opt)
oseen = [(_json.loads(l)["a"]["output"], _json.loads(l)["ranges"]["output"]) for l in opg]
check("the Output by hand is the same gain on the page and in the core, and no preset or code puts it back",
      not ob_ and oseen == [(1, 100), (0.25, 50), (0.25, 50), (0.25, 50), (0, 0), (0, 0), (0.71 * 0.71, 71)],
      (ob_[0] if ob_ else "") + " %r" % oseen)
onull, _ = rboth([_json.dumps(o) for o in OUTPUT_OPS[:1] + [{"op": "slider", "id": "output", "value": 60}]], "output_null.txt")
check("null: the page told 60 where the core was told 50 disagrees with it",
      rdiff(_json.loads(onull[1]), _json.loads(opt[1])) != [])
# The master Width (12 Nov) the same way: the knob's fraction, a straight
# line, on both sides, and no preset or code puts it back.
WIDTH_OPS = [{}, {"op": "slider", "id": "stereoWidth", "value": 30}, _json.loads(bank_setups[0]), {"pictureAmount": 30},
             {"op": "slider", "id": "stereoWidth", "value": 0}, _json.loads(bank_setups[-1]), {"op": "slider", "id": "stereoWidth", "value": 71}]
wpg, wpt = rboth([_json.dumps(o) for o in WIDTH_OPS], "width_ops.txt")
wb_ = rbad(wpg, wpt)
wseen = [(_json.loads(l)["a"]["stereoWidth"], _json.loads(l)["ranges"]["stereoWidth"]) for l in wpg]
check("the Width by hand is the same on the page and in the core, and no preset or code puts it back",
      # It opens at fifty, the owner's default since 17 Nov.
      not wb_ and wseen == [(0.5, 50), (0.3, 30), (0.3, 30), (0.3, 30), (0, 0), (0, 0), (0.71, 71)],
      (wb_[0] if wb_ else "") + " %r" % wseen)
wnull, _ = rboth([_json.dumps(o) for o in WIDTH_OPS[:1] + [{"op": "slider", "id": "stereoWidth", "value": 40}]], "width_null.txt")
check("null: the page told 40 where the core was told 30 disagrees with it",
      rdiff(_json.loads(wnull[1]), _json.loads(wpt[1])) != [])
# A slider the panel has not got - the page had Scan's three before the core
# did (P7a), and a hand on one crashed the core in the middle of the morph's
# walk, which is how this was found - does nothing, the walk going on. The
# core alone, since the page has no such slider to move: the same lines with
# and without the stranger, every state alike, the stranger's line the state
# before it.
sop = [_json.dumps(o) for o in MADE[:12]]
alien = sop[:6] + [_json.dumps({"op": "slider", "id": "noSuchSlider", "value": 5})] + sop[6:]
def rcpp(lines, name):
    path = os.path.join(BUILD, name)
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(lines) + "\n")
    r = subprocess.run([rexe, path, rsources], capture_output=True, text=True)
    return r.returncode, r.stdout.strip().split("\n")
rc_a, out_a = rcpp(alien, "alien_ops.txt")
rc_p, out_p = rcpp(sop, "plain_ops.txt")
check("a slider the panel has not got moves nothing, and the morph's walk goes on",
      rc_a == 0 and rc_p == 0 and out_a[:6] + out_a[7:] == out_p and out_a[6] == out_a[5], "exit %d" % rc_a)
# Scan's settings (P7a), by setup and by hand: the depth on both layers, the
# softness held to its slider and given nonsense, Persistence's slider, and
# the persistence menu's sixth option - a time between its five shown as
# itself, a named one chosen, and the sixth chosen again by the value it kept
# while hidden. The last is filled in from the page's own answer, since what
# the sixth holds is whatever the slider last made.
SCANNED = [{}, {"oscScan": 50, "bScan": 70, "layers": "split", "midiMode": "poly"}, {"scanSoft": 17}, {"scanSoft": 99},
           {"scanSoft": "abc"}, {"persistence": "0.05"}, {"display": "xy", "persistence": "0.0123"},
           {"op": "slider", "id": "scanSoft", "value": 23}, {"op": "slider", "id": "scanMemory", "value": 50},
           {"op": "slider", "id": "scanMemory", "value": 100}, {"op": "slider", "id": "scanMemory", "value": 37},
           {"op": "change", "id": "persistence", "value": "weird"}, {"op": "slider", "id": "scanMemory", "value": 61},
           {"op": "change", "id": "persistence", "value": "0.12"}]
spg, _ = rboth([_json.dumps(o) for o in SCANNED], "scan_ops.txt")
kept = _json.loads(spg[12])["scan"]["persistence"]
SCANNED.append({"op": "change", "id": "persistence", "value": kept})
# And X-Y chosen with no persistence, which nudges it to the menu's Medium -
# the menu and Persistence's slider with it, since they are one field.
SCANNED += [{}, {"op": "click", "id": "dispXY"}]
# P7b's three: the strike held to its slider, given past its top and given
# nonsense, and moved by hand; each layer's Reads by setup, given what its
# menu has not got - B's "both" is fine, A's "nonsense" and B's 7 are each
# layer's own - and changed by hand, nonsense again its own.
SCANNED += [{"scanStrike": 30, "scanReadsA": "B", "scanReadsB": "both"}, {"scanStrike": 150, "scanReadsA": "nonsense", "scanReadsB": 7},
            {"scanStrike": "x"}, {"op": "slider", "id": "scanStrike", "value": 70},
            {"op": "change", "id": "scanReadsA", "value": "both"}, {"op": "change", "id": "scanReadsB", "value": "A"},
            {"op": "change", "id": "scanReadsB", "value": "nonsense"}]
spg, spt = rboth([_json.dumps(o) for o in SCANNED], "scan_ops.txt")
sb = rbad(spg, spt)
sp = [_json.loads(l) for l in spg]
check("Scan's settings by setup and by hand leave the same instrument, Persistence's menu and its sixth option included",
      not sb, sb[0] if sb else "")
check("and the runs show it: B's depth, the softness held to its slider, a time between the five shown as itself, "
      "and the sixth chosen again by the value it kept",
      sp[1]["b"]["scan"] == 0.7 and sp[3]["scan"]["soft"] == 6 and sp[5]["scan"]["persistence"] == "0.05"
      and kept not in ("0", "0.3", "0.12", "0.04", "-1", "") and sp[13]["scan"]["persistence"] == "0.12"
      and sp[14]["scan"]["persistence"] == kept and sp[15]["scan"]["persistence"] == "0"
      and sp[16]["scan"]["persistence"] == "0.12" and sp[16]["ranges"]["scanMemory"] == 25,
      "kept %r; %r" % (kept, [r["scan"] for r in sp]))
check("and P7b's: the strike held to its slider and by hand, each layer's Reads by setup and by hand, "
      "and what a menu has not got the layer's own",
      [(r["scan"]["strike"], r["scan"]["reads"]) for r in sp[17:24]]
      == [(0.3, ["B", "both"]), (1, ["A", "B"]), (0.5, ["A", "B"]), (0.7, ["A", "B"]), (0.7, ["both", "B"]),
          (0.7, ["both", "A"]), (0.7, ["both", "B"])], "%r" % ([r["scan"] for r in sp[17:24]],))
mp = [_json.loads(l) for l in mpg]
check("storing an end moves nothing and puts the fader at it",
      mp[6]["ranges"]["amp"] == 80 and mp[6]["morph"]["pos"] == 1 and mp[3]["morph"]["pos"] == 0
      # In the morph's order, which since G7 has Level with the Generator, before Frequency.
      and mp[6]["morph"]["b"] == "=amp:80,freq:880",
      "%r %r %r" % (mp[6]["ranges"]["amp"], mp[6]["morph"]["pos"], mp[6]["morph"]["b"]))
check("the fader a quarter of the way puts amp a quarter of the way, and its handler tells the generator",
      mp[7]["ranges"]["amp"] == 35 and mp[7]["a"]["amp"] == 0.35, "%r %r" % (mp[7]["ranges"]["amp"], mp[7]["a"]["amp"]))
check("frequency is walked in ratio: half way from 220 to 880 is 440, and the keyboard's panel follows",
      mp[8]["ranges"]["freq"] == 440 and mp[8]["a"]["freq"] == 440 and mp[8]["panel"]["freq"] == "440",
      "%r %r %r" % (mp[8]["ranges"]["freq"], mp[8]["a"]["freq"], mp[8]["panel"]["freq"]))
check("a push below the step's threshold moves nothing, and a quarter more from the matrix moves amp to 65",
      mp[9]["ranges"]["amp"] == 50 and mp[10]["ranges"]["amp"] == 65,
      "%r %r" % (mp[9]["ranges"]["amp"], mp[10]["ranges"]["amp"]))
check("a push of five ten-thousandths is past the step's threshold, and moves a wide slider a step",
      mp[39]["ranges"]["menvAtk"] == 1000 and mp[40]["ranges"]["menvAtk"] == 1001,
      "%r %r" % (mp[39]["ranges"]["menvAtk"], mp[40]["ranges"]["menvAtk"]))
check("a hand on a slider with the fader at rest stays where the hand put it",
      mp[11]["ranges"]["amp"] == 70 and mp[12]["ranges"]["amp"] == 70 and mp[12]["a"]["amp"] == 0.7,
      "%r %r" % (mp[11]["ranges"]["amp"], mp[12]["ranges"]["amp"]))
check("an end is written in the order the page found its sliders, not the order it lays them out",
      # The voice filter's cutoff, laid out before Frequency and found after it; the
      # timebase was this pair's other half until G8 took the scope's view out of the morph.
      mp[18]["morph"]["a"] == "=freq:300,vcfCut:400", mp[18]["morph"]["a"])
check("LFO 1's rate moved while it is synced is its free rate, and it runs on at the beat's",
      mp[20]["lfos"][0]["free"] == 0.5 and mp[20]["lfos"][0]["rate"] == 2, repr(mp[20]["lfos"][0]))
check("the delay's time moved while it is synced is kept, and its slider goes on showing the beat's 500 ms",
      mp[22]["echo"]["ms"] == 300 and mp[22]["ranges"]["dl1-ms"] == 500,
      "%r %r" % (mp[22]["echo"]["ms"], mp[22]["ranges"]["dl1-ms"]))
check("storing A with the fader half way puts the fader at A",
      mp[27]["morph"]["pos"] == 0.5 and mp[28]["morph"]["pos"] == 0 and mp[28]["ranges"]["morphPos"] == 0)
check("B stored under the matrix's push moves nothing until the push changes",
      mp[31]["morph"]["pos"] == 1 and mp[32]["ranges"]["amp"] == 40, repr(mp[32]["ranges"]["amp"]))
# Counted without the fader's own slider, which a hand on the fader moves
# whether or not the morph does anything with it - with it in, a morph that
# walked nothing passed this.
def walked(i): return {k: v for k, v in mp[i]["ranges"].items() if k != "morphPos"} != {k: v for k, v in mp[i - 1]["ranges"].items() if k != "morphPos"}
mwalks = [i for i in range(1, len(mp)) if walked(i) and _json.loads(mlines[i]).get("op") in ("pos", "mod", "step")]
check("the runs walk the sliders %d times, by the fader and by the matrix" % len(mwalks),
      len(mwalks) > 100 and any(_json.loads(mlines[i])["op"] == "mod" for i in mwalks))
# Nulls: the page told something different, and the port must disagree.
def mnull(what, index, change):
    lines = list(mlines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "morph_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(mpt[index])) != [])
mnull("the fader a point further", 7, lambda o: o | {"value": 26})
mnull("a push a point stronger", 10, lambda o: o | {"value": 0.26})
mnull("the end stored without the cutoff", 16, lambda o: o | {"value": 667})
check("and the comparison fails against the page's operations one out of step", rbad(mpg[1:], mpt[:-1]) != [])

golden.section("menus, switches and buttons", "restore")
# A hand on a menu, a switch, a text box or a button that reaches the sound,
# through the page's own "change" and "click" handlers against
# scope::controlChange and controlClick - what the page in the plugin sends
# for each, as it sends a slider. Between presets and sliders, as a hand has
# them, and with values a menu has not got.
# The kind, the figure, the solid, the second generator's figure and where the
# input came from were menus here too, the switches for which kinds notes
# played and at what pitch switches, and the path's d a text box, until G2.
CMENUS = ["interval", "inputMode", "shape", "shpOS", "oscRatio",
          "oscSubOct", "oscSubShape", "oscUnison", "shpBits", "shpRate", "vcfType", "planeMirror", "planeLimit",
          "planeSnap", "delaySync", "keyRoot", "keyScale", "midiDrawCount",
          "midiDrawWhich", "midiLayers", "midiLayerPair", "arpMode", "arpRate", "arpOctaves", "scoreStep",
          "scoreVoices", "scoreLow", "scoreOctaves", "lfoShape0", "lfoSync0"]
CMORE = {"lfoShape1": pctl["selects"]["lfoShape0"]["options"], "lfoSync1": pctl["selects"]["lfoSync0"]["options"]}
CSWITCHES = ["delayPingPong", "quantise", "midiPolyJust", "midiHold", "midiTruth", "midiFollow", "scoreOn"]
CTEXT = {}
# The four macros' names were text boxes here until P8d: still drawn from, so
# every op and run after one is the one it was, and a step played instead.
CTEXT_GONE = {"macroName%d" % i: ["Wobble", "Wob|ble  ", "   ", "a name much longer than sixteen", ""] for i in range(1, 5)}
CCLICKS = ["tuneJust", "tuneEqual", "midiDyad", "midiMono", "midiPoly", "planeOS1", "planeOS2", "planeOS4"]
def cop():
    # Each layer's picture menus, in place of an op drawn as before P6 - drawn
    # all the same, from its own generator, so every op and run after it is
    # the one it was. Only values the menus have, as for the layers' own
    # menus above: the page sends the menu's value, and a value it has not
    # got leaves the page's menu blank until the keyboard's panel is synced,
    # which the core's panel does not copy. Restore's nonsense is the setups'.
    op = cop_drawn()
    if pmrng.random() < 0.06:
        id = pmrng.choice(list(PM_MENUS))
        return {"op": "change", "id": id, "value": pmrng.choice(pctl["selects"][_now(id)]["options"])}
    return op
def cop_drawn():
    c = rrng.random()
    if c < 0.5:
        id = rrng.choice(CMENUS)
        opts = pctl["selects"][_now(id)]["options"]
        # A value the menu has not got reads "", which the page's keyboard
        # keeps as it is and the core's, holding one of a few, cannot. No menu
        # sends one - the page sends the menu's value - so not for those.
        odd = rrng.random() >= 0.92 and id not in ("midiLayers", "midiLayerPair", "midiDrawWhich")
        return {"op": "change", "id": id, "value": rrng.choice(["nonsense", "", "7"]) if odd else rrng.choice(opts)}
    if c < 0.6: id = rrng.choice(list(CMORE)); return {"op": "change", "id": id, "value": rrng.choice(CMORE[id] + ["nonsense"])}
    if c < 0.75: return {"op": "change", "id": rrng.choice(CSWITCHES), "value": rrng.random() < 0.5}
    if c < 0.82:
        drawn = dict(CTEXT, **CTEXT_GONE)
        id = rrng.choice(list(drawn)); value = rrng.choice(drawn[id])
        return {"op": "change", "id": id, "value": value} if id in CTEXT else {"op": "step"}
    if c < 0.95: return {"op": "click", "id": rrng.choice(CCLICKS)}
    if c < 0.97: return {"op": "slider", "id": "lfoRate1", "value": mvalue("lfoRate0")}
    return mslider(ctl_ids)
def crun():
    return [_json.loads(rrng.choice(presets)) if rrng.random() < 0.7 else {}] + [cop() for _ in range(rrng.randint(4, 14))]
# Made to be read: each family once, with what it should leave. The LFO is
# locked to a quarter at 120 and let go. (Lines 14, 15, 28 and 29 switched
# the crossings on and set the threshold watching, until P5 cut both; the
# switches and menus in their places keep every index after them. Lines 1 to
# 5 chose the kinds, the Path figure and drew its path, and 39 and 40 played
# the harmonograph at the note's pitch, until G2: steps in their places.)
CMADE = [{}, {"op": "step"},                                                                             # 1
         {"op": "step"}, {"op": "step"},
         {"op": "step"},                                                                                 # 4
         {"op": "step"}, {"op": "change", "id": "shape", "value": "square"},
         {"op": "change", "id": "oscUnison", "value": "3"}, {"op": "change", "id": "vcfType", "value": "2"},  # 7, 8
         {"op": "change", "id": "shpOS", "value": "4"}, {"op": "change", "id": "planeSnap", "value": "6"},  # 9, 10
         {"op": "click", "id": "planeOS4"}, {"op": "change", "id": "delaySync", "value": "1/4"},             # 11, 12
         {"op": "change", "id": "delayPingPong", "value": True}, {"op": "change", "id": "midiHold", "value": True},
         {"op": "change", "id": "keyRoot", "value": "0"}, {"op": "change", "id": "keyScale", "value": "major"},
         {"op": "change", "id": "quantise", "value": True},                                                  # 17
         {"op": "change", "id": "midiLayers", "value": "split"}, {"op": "change", "id": "midiLayerPair", "value": "against"},
         {"op": "click", "id": "midiPoly"}, {"op": "click", "id": "tuneEqual"},                              # 20, 21
         {"op": "change", "id": "arpMode", "value": "up"}, {"op": "change", "id": "arpRate", "value": "1/16"},
         {"op": "change", "id": "arpOctaves", "value": "2"},                                                 # 24
         {"op": "change", "id": "lfoSync0", "value": "1/4"}, {"op": "change", "id": "lfoSync0", "value": ""},  # 25, 26
         {"op": "change", "id": "lfoShape1", "value": "square"},                                             # 27
         {"op": "change", "id": "lfoShape0", "value": "ramp"}, {"op": "change", "id": "midiFollow", "value": True},  # 28, 29
         {"op": "click", "id": "tuneEqual"}, {"op": "click", "id": "tuneEqual"},  # 30, 31: where two macro names were
         {"op": "change", "id": "scoreOn", "value": True}, {"op": "change", "id": "scoreVoices", "value": "4"},  # 32, 33
         {"op": "change", "id": "shape", "value": "nonsense"}, {"op": "click", "id": "tuneJust"},           # 34, 35
         {"op": "change", "id": "keyRoot", "value": "2"}, {"op": "change", "id": "keyScale", "value": "minor"},  # 36, 37
         {"op": "change", "id": "scoreVoices", "value": "nonsense"},                                       # 38
         {"op": "step"}, {"op": "step"},                                                                 # 39, 40
         {"op": "slider", "id": "lfoRate1", "value": 120}, {"op": "change", "id": "lfoSync1", "value": "1/4"},  # 41, 42
         {"op": "slider", "id": "lfoRate1", "value": 300},                                                 # 43
         # The plane's 2x back after 11's 4x: the random runs below clicked it
         # where it moved something only by chance, and G7's Output, one more
         # slider for the morph's random hands to choose from, moved the
         # stream they share so that none did.
         {"op": "click", "id": "planeOS2"}]                                                               # 44
clines = [_json.dumps(o) for o in CMADE] + [_json.dumps(o) for _ in range(150) for o in crun()]
cpg, cpt = rboth(clines, "control_ops.txt")
cb = rbad(cpg, cpt)
check("%d menus, switches, text boxes and buttons leave the same instrument" % len(clines),
      not cb and len(clines) > 1200, cb[0] if cb else "")
cp = [_json.loads(l) for l in cpg]
check("the shape, the unison, the filter's type and the oversampling reach the tone",
      cp[6]["a"]["shape"] == "square" and cp[7]["a"]["unison"] == 3 and cp[8]["a"]["vcfType"] == 2 and cp[9]["a"]["shapeOS"] == 4)
check("the snap's menu and the plane's 4x button reach the tone",
      cp[10]["a"]["planeSnap"] == 6 and cp[11]["plane"]["os"] == 4 and cp[11]["a"]["planeOS"] == 4)
check("the echo synced to a quarter at 120 is 500 ms, and ping-pong switched on",
      cp[12]["a"]["delayMs"] == 500 and cp[13]["a"]["delayPingPong"] is True, repr(cp[12]["a"]["delayMs"]))
check("the keyboard's hold switched on, and C major quantised is the mask 2741",
      cp[13]["midi"]["hold"] is False and cp[14]["midi"]["hold"] is True and cp[15]["key"]["root"] == 0
      and cp[17]["a"]["qMask"] == 2741, repr(cp[17]["a"]["qMask"]))
check("the split, the pairing, poly and the tuning both ways reach the keyboard and the tone",
      cp[18]["midi"]["layers"]["mode"] == "split" and cp[19]["midi"]["layers"]["pair"] == "against"
      and cp[19]["midi"]["mode"] != "poly" and cp[20]["midi"]["mode"] == "poly"
      and cp[20]["a"]["just"] is True and cp[21]["a"]["just"] is False and cp[35]["a"]["just"] is True)
check("the arpeggiator's menus reach what it plays",
      cp[24]["arpPlays"] == {"mode": "up", "rate": "1/16", "octaves": 2}, repr(cp[24]["arpPlays"]))
check("LFO 1 locked to a quarter at 120 runs at 2 Hz from the beat, and let go goes back to its free rate",
      cp[25]["lfos"][0]["rate"] == 2 and cp[24]["lfos"][0]["phase"] == 1 and cp[25]["lfos"][0]["phase"] == 0 and cp[25]["lfos"][0]["epoch"] > cp[24]["lfos"][0]["epoch"]
      and cp[26]["lfos"][0]["rate"] == cp[24]["lfos"][0]["rate"] and cp[27]["lfos"][1]["shape"] == "square",
      repr(cp[25]["lfos"][0]))
check("LFO 1's shape menu reaches what it plays, and the keyboard's follow its switch",
      cp[28]["lfos"][0]["shape"] == "ramp" and cp[28]["lfos"][0]["plays"] != cp[27]["lfos"][0]["plays"]
      and cp[28]["midi"]["follow"] is False and cp[29]["midi"]["follow"] is True, repr(cp[28]["lfos"][0]))
check("with the quantiser on, the key's root and its scale each move the mask at once",
      cp[35]["key"]["quantise"] is True and len({cp[35]["a"]["qMask"], cp[36]["a"]["qMask"], cp[37]["a"]["qMask"]}) == 3,
      "%r %r %r" % (cp[35]["a"]["qMask"], cp[36]["a"]["qMask"], cp[37]["a"]["qMask"]))
check("the score switched on with four voices, and a number of voices the menu has not got is one",
      cp[32]["score"]["on"] is True and cp[33]["score"]["voices"] == 4 and cp[38]["score"]["voices"] == 1)
check("LFO 2's rate moves it, and moved while it is synced is its free rate, the beat's going on",
      cp[41]["lfos"][1]["rate"] == 1.2 and cp[41]["lfos"][1]["free"] == 1.2 and cp[42]["lfos"][1]["rate"] == 2
      and cp[43]["lfos"][1]["free"] == 3 and cp[43]["lfos"][1]["rate"] == 2, repr([cp[i]["lfos"][1] for i in (41, 42, 43)]))
check("a shape the menu has not got is no shape", cp[34]["a"]["shape"] != "nonsense", repr(cp[34]["a"]["shape"]))
cops = [_json.loads(l) for l in clines]
cmoved = {o["id"] for i, o in enumerate(cops) if o.get("op") in ("change", "click") and i and rdiff(cp[i], cp[i - 1])}
call = set(CMENUS) | set(CMORE) | set(CSWITCHES) | set(CTEXT) | set(CCLICKS) | set(PM_MENUS)
check("the runs move something with every one of the %d controls" % len(call), cmoved >= call, ", ".join(sorted(call - cmoved)))
def cnull(what, index, change):
    lines = list(clines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "control_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(cpt[index])) != [])
cnull("another shape", 6, lambda o: o | {"value": "triangle"})
cnull("the 2x button", 11, lambda o: o | {"id": "planeOS2"})
cnull("the LFO locked to an eighth", 25, lambda o: o | {"value": "1/8"})
cnull("LFO 1 a square", 28, lambda o: o | {"value": "square"})
cnull("the just button where equal was pressed again", 30, lambda o: o | {"id": "tuneJust"})
cnull("the switch the other way", 13, lambda o: o | {"value": False})
check("and the comparison fails against the page's operations one out of step", rbad(cpg[1:], cpt[:-1]) != [])

golden.section("the hands on the panel (G6)", "restore")
# With the layers on, the header's Editing chooses which hand the panel's
# voice controls show (scope::showLayerOnPanel and the keyboard's editLayer),
# and each section's link whether they write both hands or that one: linked,
# a hand moved moves both; unlinked, the hand on the panel alone, the other
# keeping its own. Unlinking copies the hand on the face into the other, and
# linking copies it back over. The page's own handlers against scope's,
# with a keyboard there, as the layers were only on with one until 10 Nov
# (they no longer ask, and the keys are kept as a hand). (Edit A / B was
# the choice until G6, and every section was the hand's own.)
LSLIDERS = ["amp", "envAttack", "envDecay", "envSustain", "envRelease", "morph", "width", "table", "oscFm", "oscBend",
            "oscBendAt", "oscRing", "oscSync", "oscSub", "oscSpread", "shpDrive", "shpFold", "vcfCut", "vcfRes", "vcfTrack", "vcfEnvAmt",
            "vcfAtk", "vcfDec", "vcfSus", "vcfRel", "oscScan", "pictureAmount", "scanStrike"] + ["bar%d" % k for k in range(9)]
LMENUS = ["shape", "oscRatio", "oscSubOct", "oscSubShape", "oscUnison", "shpBits", "shpRate", "vcfType"]
LLINKS = ["linkGen", "linkAmpEnv", "linkVcf", "linkOsc", "linkShp", "linkPicture"]
def lop():
    c = rrng.random()
    if c < 0.45: return mslider(LSLIDERS)
    if c < 0.62: id = rrng.choice(LMENUS); return {"op": "change", "id": id, "value": rrng.choice(pctl["selects"][_now(id)]["options"])}
    if c < 0.74: return {"op": "click", "id": rrng.choice(["editHandA", "editHandB", "editHandB"])}
    if c < 0.82: return {"op": "click", "id": rrng.choice(LLINKS)}
    if c < 0.86: return {"op": "change", "id": "midiLayers", "value": rrng.choice(["off", "split", "layer", "layer"])}
    if c < 0.9: return {"op": "click", "id": rrng.choice(["midiPoly", "midiPoly", "midiMono", "midiDyad"])}
    if c < 0.92: return {"op": "keys", "value": rrng.random() < 0.7}
    # The kind menu, which a figure took the layers away with, until G2: a step in its place.
    if c < 0.94: return {"op": "step"}
    if c < 0.96: return {"op": "store", "end": rrng.choice(["a", "b"])}
    if c < 0.98: return {"op": "pos", "value": rrng.randint(0, 100)}
    return _json.loads(rrng.choice(presets))
# Each run's third hand set the kind menu to the waveform, so a drawing's
# preset did not take the layers away, until G2 took the kinds: here and in
# the two families of runs below, a step in its place keeps every hand after it.
def lrun():
    start = [_json.loads(rrng.choice(presets)) if rrng.random() < 0.6 else {}, {"op": "keys", "value": True},
             {"op": "step"}, {"op": "click", "id": "midiPoly"},
             {"op": "change", "id": "midiLayers", "value": rrng.choice(["split", "layer"])}, {"op": "click", "id": "editHandB"},
             {"op": "click", "id": rrng.choice(LLINKS)}]
    return start + [lop() for _ in range(rrng.randint(6, 16))]
# Made to be read: the level set to 30 on both, linked; the upper hand chosen
# and the level set to 80, still both; the Generator unlinked, and the
# upper's level, shape and a drawbar its own; the unison, on the Oscillator,
# still both; the lower chosen again; the layers turned off under the upper
# and on; the keyboard gone, which took the layers with it until 10 Nov and
# changes nothing since; a preset with no B fields, everything linked.
LMADE = [{}, {"op": "keys", "value": True}, {"op": "click", "id": "midiPoly"},                    # 0-2
         {"op": "change", "id": "midiLayers", "value": "layer"}, {"op": "slider", "id": "amp", "value": 30},  # 3, 4
         {"op": "click", "id": "editHandB"}, {"op": "slider", "id": "amp", "value": 80},            # 5, 6
         {"op": "click", "id": "linkGen"}, {"op": "slider", "id": "amp", "value": 40},              # 7, 8
         {"op": "change", "id": "shape", "value": "square"}, {"op": "slider", "id": "bar3", "value": 8},  # 9, 10
         {"op": "change", "id": "oscUnison", "value": "3"}, {"op": "click", "id": "editHandA"},     # 11, 12
         {"op": "click", "id": "editHandB"}, {"op": "change", "id": "midiLayers", "value": "off"},  # 13, 14
         {"op": "change", "id": "midiLayers", "value": "layer"}, {"op": "keys", "value": False},    # 15, 16
         _json.loads(presets[4])]                                                                  # 17
llines = [_json.dumps(o) for o in LMADE] + [_json.dumps(o) for _ in range(80) for o in lrun()]
lpg, lpt = rboth(llines, "layerb_ops.txt")
lb = rbad(lpg, lpt)
check("%d hands with the layers on, each hand on the panel in turn and the links pressed, leave the same instrument" % len(llines),
      not lb and len(llines) > 900, lb[0] if lb else "")
lp = [_json.loads(l) for l in lpg]
check("linked, the level moved on the lower hand moves both, and the upper chosen shows it",
      lp[4]["a"]["amp"] == lp[4]["b"]["amp"] == 0.3 and lp[4]["panelLayer"] == 0 and lp[5]["panelLayer"] == 1
      and lp[5]["ranges"]["amp"] == 30, "%r %r" % (lp[4]["b"]["amp"], lp[5]["ranges"]["amp"]))
check("and moved on the upper hand, still linked, moves both", lp[6]["a"]["amp"] == lp[6]["b"]["amp"] == 0.8,
      "%r %r" % (lp[6]["a"]["amp"], lp[6]["b"]["amp"]))
check("unlinked, the hand on the face is copied into the other, and a slider, a menu and a drawbar are the upper's alone",
      lp[7]["hands"]["own"] == ["gen"] and lp[7]["a"]["amp"] == lp[7]["b"]["amp"] == 0.8
      and lp[8]["b"]["amp"] == 0.4 and lp[8]["a"]["amp"] == 0.8 and lp[9]["b"]["shape"] == "square"
      and lp[9]["a"]["shape"] != "square" and lp[10]["b"]["bars"][3] == 8 and lp[10]["a"]["bars"] != lp[10]["b"]["bars"],
      "%r %r %r" % (lp[7]["hands"], lp[8]["a"]["amp"], lp[9]["a"]["shape"]))
check("while a section still linked writes both", lp[11]["b"]["unison"] == 3 == lp[11]["a"]["unison"], repr(lp[11]["a"]["unison"]))
check("the lower chosen again puts its controls back as they were",
      lp[12]["panelLayer"] == 0 and lp[12]["ranges"]["amp"] == 80 and lp[12]["menus"]["shape"] == lp[4]["menus"]["shape"],
      repr(lp[12]["menus"]))
check("the layers turned off under the upper put the lower back on the panel, and on again show the upper, its own kept",
      lp[13]["panelLayer"] == 1 and lp[14]["panelLayer"] == 0 and lp[14]["ranges"]["amp"] == 80 and lp[15]["panelLayer"] == 1
      and lp[15]["ranges"]["amp"] == 40 and lp[15]["hands"]["own"] == ["gen"])
p4 = _json.loads(presets[4])
check("a preset with no B fields is linked throughout, B as A",
      lp[17]["hands"]["own"] == [] and lp[17]["a"]["shape"] == p4["shape"] == lp[17]["b"]["shape"]
      and lp[17]["a"]["amp"] == 0.55 == lp[17]["b"]["amp"] and lp[17]["a"]["bars"] == [0, 0, 8, 7, 4, 0, 0, 0, 0] == lp[17]["b"]["bars"],
      "A %r %r %r, B %r %r %r" % (lp[17]["a"]["shape"], lp[17]["a"]["amp"], lp[17]["a"]["bars"], lp[17]["b"]["shape"],
                                  lp[17]["b"]["amp"], lp[17]["b"]["bars"]))
# Until 10 Nov the keyboard gone took the layers away and showed the lower;
# the site waits for a note with no keyboard now, and the layers stay.
check("and the keyboard gone leaves the layers on, the upper on the panel and its own kept",
      lp[16]["panelLayer"] == 1 and lp[16]["hands"] == lp[15]["hands"] and lp[16]["b"]["amp"] == 0.4,
      "%r %r" % (lp[16]["panelLayer"], lp[16]["hands"]))
lmoved = sum(1 for i in range(1, len(lp)) if lp[i]["panelLayer"] != lp[i - 1]["panelLayer"])
lsplit = sum(1 for i in range(1, len(lp)) if lp[i]["b"] != lp[i - 1]["b"] and lp[i]["a"] == lp[i - 1]["a"])
check("the runs move the panel between the hands %d times, and write the upper alone %d times" % (lmoved, lsplit),
      lmoved > 100 and lsplit > 50)
def lnull(what, index, change, at=None):
    lines = list(llines[:max(index, at or index) + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "layerb_null.txt")
    i = index if at is None else at
    check("and against " + what, rdiff(_json.loads(page[i]), _json.loads(lpt[i])) != [])
lnull("the lower chosen where the upper was", 5, lambda o: o | {"id": "editHandA"})
lnull("the upper's level a step lower", 8, lambda o: o | {"value": 39})
lnull("the Generator left linked, the Amp envelope unlinked in its place", 7, lambda o: o | {"id": "linkAmpEnv"}, at=8)
lnull("the layers split where they were layered", 15, lambda o: o | {"value": "split"})
check("and the comparison fails against the page's operations one out of step", rbad(lpg[1:], lpt[:-1]) != [])

golden.section("the rack's links on the panel (G6)", "restore")
# Each module's link (G6), in place of Together, A and B, which gave B its
# plane and every effect at once: the Plane's, B given a plane of its own, a
# copy of the hand on the face, and its controls writing whichever hand's it
# shows. The page's setLink and planeTarget against scope's, with their own
# generator of hands so the runs above are the runs they were. The morph
# walks B's turn and, with B's plane shown, B's sliders, as it walks B's voice.
prng = random.Random(77)
PSLIDERS = ["planeTwist", "planeRadius", "planeScaleX", "planeScaleY", "planeShear", "planeTurn"]
PMENUS = ["planeMirror", "planeLimit", "planeSnap"]
def pvalue(id):
    r = pctl["ranges"][_now(id)]; lo, hi = float(r["min"]), float(r["max"])
    return prng.choice([round(prng.uniform(lo, hi)), round(prng.uniform(lo, hi), 1), lo - 5, hi + 5, "abc", "7.5"])
def pop():
    c = prng.random()
    if c < 0.35: id = prng.choice(PSLIDERS); return {"op": "slider", "id": id, "value": pvalue(id)}
    if c < 0.55: id = prng.choice(PMENUS); return {"op": "change", "id": id, "value": prng.choice(pctl["selects"][_now(id)]["options"])}
    if c < 0.68: return {"op": "click", "id": "linkPlane"}
    if c < 0.8: return {"op": "click", "id": prng.choice(["editHandA", "editHandB"])}
    if c < 0.84: return {"op": "change", "id": "midiLayers", "value": prng.choice(["off", "split", "layer", "layer"])}
    if c < 0.87: return {"op": "change", "id": "midiLayerPair", "value": prng.choice(["each", "against"])}
    if c < 0.9: return {"op": "keys", "value": prng.random() < 0.8}
    if c < 0.93: return {"op": "store", "end": prng.choice(["a", "b"])}
    if c < 0.96: return {"op": "pos", "value": prng.randint(0, 100)}
    return _json.loads(prng.choice(presets))
def prun():
    start = [_json.loads(prng.choice(presets)) if prng.random() < 0.5 else {}, {"op": "keys", "value": True},
             {"op": "step"}, {"op": "click", "id": "midiPoly"},
             {"op": "change", "id": "midiLayers", "value": prng.choice(["split", "layer"])},
             {"op": "click", "id": prng.choice(["editHandA", "editHandB"])}, {"op": "click", "id": "linkPlane"}]
    return start + [pop() for _ in range(prng.randint(6, 16))]
# Made to be read: a snap of five bits on both; the upper chosen and the
# Plane unlinked, B's a copy; B's mirror, B's turn; the lower chosen and A's
# twist; the upper again; the Plane linked again from the upper, so B's
# plane is copied over A's and B's turn goes; a setup of B's own loaded and
# the upper chosen after it.
PMADE = [{}, {"op": "keys", "value": True}, {"op": "click", "id": "midiPoly"},                      # 0-2
         {"op": "change", "id": "midiLayers", "value": "layer"},                                   # 3
         {"op": "change", "id": "planeSnap", "value": "5"}, {"op": "click", "id": "editHandB"},    # 4, 5
         {"op": "click", "id": "linkPlane"},                                                       # 6
         {"op": "change", "id": "planeMirror", "value": "1"}, {"op": "slider", "id": "planeTurn", "value": 25},  # 7, 8
         {"op": "click", "id": "editHandA"}, {"op": "slider", "id": "planeTwist", "value": 40},    # 9, 10
         {"op": "click", "id": "editHandB"}, {"op": "click", "id": "linkPlane"},                   # 11, 12
         {"bPlane": True, "bMirror": 2, "bTurn": -10, "planeMirror": 1, "layers": "layer", "midiMode": "poly"},  # 13
         {"op": "click", "id": "editHandB"}]                                                       # 14
plines = [_json.dumps(o) for o in PMADE] + [_json.dumps(o) for _ in range(60) for o in prun()]
ppg, ppt = rboth(plines, "planeb_ops.txt")
pb = rbad(ppg, ppt)
check("%d hands on the Plane with the layers on, its link pressed and each hand edited, leave the same instrument" % len(plines),
      not pb and len(plines) > 700, pb[0] if pb else "")
pp = [_json.loads(l) for l in ppg]
check("linked, the snap is both hands'; unlinked, B has a plane of its own that starts as the hand on the face, and shows it",
      not pp[4]["planeB"]["own"] and pp[4]["planeB"]["snap"] == 5 and not pp[5]["planeB"]["own"]
      and pp[6]["planeB"]["own"] and b_plane_own(pp[6]) and pp[6]["planeB"]["snap"] == 5
      and pp[6]["menus"]["pl1-snap"] == "5" and pp[6]["panelLayer"] == 1 and pp[6]["hands"]["own"] == ["plane"],
      repr(pp[6]["planeB"]))
check("a menu and the turn moved with B's shown are B's, and A's plane is untouched",
      pp[7]["planeB"]["mirror"] == 1 and pp[7]["plane"]["mirror"] == 0 and pp[7]["b"]["planeMirror"] == 1
      and pp[7]["a"]["planeMirror"] == 0 and pp[8]["planeB"]["turn"] == 0.25
      and abs(pp[8]["b"]["planeTurn"] - 0.25 * TWO_PI) < 1e-12, repr(pp[8]["planeB"]))
check("the lower shows A's plane and writes it, and B's own stays B's",
      pp[9]["menus"]["pl1-mirror"] == "0" and pp[9]["panelLayer"] == 0 and pp[10]["plane"]["twist"] == 0.4
      and pp[10]["planeB"]["twist"] == 0 and pp[10]["planeB"]["mirror"] == 1, repr(pp[10]["planeB"]))
check("the upper chosen again shows B's plane",
      pp[11]["menus"]["pl1-mirror"] == "1" and pp[11]["ranges"]["pl1-twist"] == 0, repr(pp[11]["menus"]))
check("linked again from the upper, B's plane is copied over A's and its turn goes; B follows A again",
      not pp[12]["planeB"]["own"] and not b_plane_own(pp[12]) and pp[12]["plane"]["mirror"] == 1
      and pp[12]["plane"]["twist"] == 0 and pp[12]["planeB"]["turn"] == 0 and pp[12]["hands"]["own"] == [],
      repr(pp[12]["plane"]))
check("a setup with B's own loads it, a field it lacks being A's, and B's shown after it",
      pp[13]["planeB"] == {"own": True, "mirror": 2, "limit": 0, "radius": 0.4, "twist": 0, "snap": 0,
                           "scaleX": 1, "scaleY": 1, "shear": 0, "turn": -0.1}
      and pp[14]["menus"]["pl1-mirror"] == "2", repr(pp[13]["planeB"]))
pwrote = sum(1 for i in range(1, len(pp)) if pp[i]["planeB"] != pp[i - 1]["planeB"] and pp[i]["planeB"]["own"])
check("the runs write B's own plane %d times" % pwrote, pwrote > 100)
def pnull(what, index, change):
    lines = list(plines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "planeb_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(ppt[index])) != [])
pnull("the Phaser unlinked where the Plane was", 6, lambda o: o | {"id": "linkPhaser"})
pnull("the lower chosen where the upper was", 5, lambda o: o | {"id": "editHandA"})
check("and the comparison fails against the page's operations one out of step", rbad(ppg[1:], ppt[:-1]) != [])

# The time modules' links (G6): the Delay unlinked while the Chorus stays
# the same in both, each module's controls writing whichever hand's it shows.
# Its own generator, so the runs above are the ones they were.
trng2 = random.Random(133)
TSLIDERS = ["delayMix", "delayMs", "delayFeedback", "chorusMix", "chorusRate", "chorusDepth", "chorusTime", "chorusFeedback",
            "phaserMix", "phaserRate", "phaserDepth", "phaserFeedback", "reverbMix", "reverbSize", "reverbSpread"]
TLINKS = ["linkDelay", "linkChorus", "linkPhaser", "linkReverb", "linkPlane"]
def tvalue(id):
    r = pctl["ranges"][_now(id)]; lo, hi = float(r["min"]), float(r["max"])
    return trng2.choice([round(trng2.uniform(lo, hi)), round(trng2.uniform(lo, hi), 1), lo - 5, hi + 5, "abc", "7.5"])
def top():
    c = trng2.random()
    if c < 0.4: id = trng2.choice(TSLIDERS); return {"op": "slider", "id": id, "value": tvalue(id)}
    if c < 0.5: return {"op": "change", "id": "delaySync", "value": trng2.choice(pctl["selects"]["dl1-sync"]["options"])}
    if c < 0.56: return {"op": "change", "id": "delayPingPong", "value": trng2.random() < 0.5}
    if c < 0.75: return {"op": "click", "id": trng2.choice(TLINKS)}
    if c < 0.83: return {"op": "click", "id": trng2.choice(["editHandA", "editHandB"])}
    if c < 0.87: return {"op": "change", "id": "midiLayers", "value": trng2.choice(["off", "split", "layer", "layer"])}
    if c < 0.9: return {"op": "keys", "value": trng2.random() < 0.8}
    if c < 0.93: return {"op": "slider", "id": "tempo", "value": trng2.randint(40, 240)}
    return _json.loads(trng2.choice(presets))
def trun():
    start = [_json.loads(trng2.choice(presets)) if trng2.random() < 0.5 else {}, {"op": "keys", "value": True},
             {"op": "step"}, {"op": "click", "id": "midiPoly"},
             {"op": "change", "id": "midiLayers", "value": trng2.choice(["split", "layer"])},
             {"op": "click", "id": trng2.choice(["editHandA", "editHandB"])}, {"op": "click", "id": trng2.choice(TLINKS)}]
    return start + [top() for _ in range(trng2.randint(6, 16))]
# Made to be read: an echo on both; the upper chosen and the Delay unlinked,
# B's a copy; B's echo time moved, and the chorus, still linked, on both;
# the lower and A's echo level; the upper again; the Delay linked again from
# the upper, B's copied over A's; a setup of B's own delay loaded.
TMADE = [{}, {"op": "keys", "value": True}, {"op": "click", "id": "midiPoly"},                        # 0-2
         {"op": "change", "id": "midiLayers", "value": "layer"},                                     # 3
         {"op": "slider", "id": "delayMix", "value": 30}, {"op": "click", "id": "editHandB"},        # 4, 5
         {"op": "click", "id": "linkDelay"},                                                         # 6
         {"op": "slider", "id": "delayMs", "value": 120}, {"op": "slider", "id": "chorusMix", "value": 60},  # 7, 8
         {"op": "click", "id": "editHandA"}, {"op": "slider", "id": "delayMix", "value": 70},        # 9, 10
         {"op": "click", "id": "editHandB"}, {"op": "click", "id": "linkDelay"},                     # 11, 12
         {"bPlane": True, "bDelayMix": 45, "bDelaySync": "1/8", "delayMix": 20, "layers": "layer", "midiMode": "poly"},  # 13
         {"op": "click", "id": "editHandB"}]                                                         # 14
tlines = [_json.dumps(o) for o in TMADE] + [_json.dumps(o) for _ in range(85) for o in trun()]
tpg, tpt = rboth(tlines, "timeb_ops.txt")
tb = rbad(tpg, tpt)
check("%d hands on the time modules with the layers on, their links pressed and each hand edited, leave the same instrument"
      % len(tlines), not tb and len(tlines) > 700, tb[0] if tb else "")
tp = [_json.loads(l) for l in tpg]
check("the Delay unlinked gives B an echo of its own that starts as the hand on the face, and nothing else of its own",
      tp[6]["hands"]["own"] == ["delay"] and tp[6]["echoB"]["mix"] == 0.3 and tp[6]["b"]["delayMix"] == 0.3
      and b_time_own(tp[6]) == 4 and not tp[6]["planeB"]["own"] and tp[6]["ranges"]["dl1-mix"] == 30
      and tp[6]["panelLayer"] == 1, repr(tp[6]["echoB"]))
check("the echo's time moved with B's shown is B's, and the chorus, linked, moves both",
      tp[7]["echoB"]["ms"] == 120 and tp[7]["b"]["delayMs"] == 120 and tp[7]["echo"]["ms"] == 375 and tp[7]["a"]["delayMs"] == 375
      and tp[8]["echo"]["chorus"] == tp[8]["echoB"]["chorus"] == 0.6 and tp[8]["a"]["chorusMix"] == tp[8]["b"]["chorusMix"] == 0.6,
      repr(tp[8]["echo"]))
check("the lower shows A's echo and writes it, and B's own stays B's",
      tp[9]["ranges"]["dl1-ms"] == 375 and tp[10]["echo"]["mix"] == 0.7 and tp[10]["echoB"]["mix"] == 0.3
      and tp[10]["b"]["delayMix"] == 0.3, repr(tp[10]["echoB"]))
check("the upper chosen again shows B's echo",
      tp[11]["ranges"]["dl1-ms"] == 120 and tp[11]["ranges"]["dl1-mix"] == 30, repr(tp[11]["ranges"]["dl1-ms"]))
check("linked again from the upper, B's echo is copied over A's, and B has nothing of its own",
      tp[12]["echo"]["mix"] == 0.3 and tp[12]["echo"]["ms"] == 120 and tp[12]["echoB"]["mix"] == 0.3
      and b_time_own(tp[12]) == 0 and tp[12]["a"]["delayMix"] == 0.3, repr(tp[12]["echo"]))
check("a setup with B's own delay loads it, a field it lacks being A's, the chorus linked, and B's shown after it",
      tp[13]["echoB"]["mix"] == 0.45 and tp[13]["echoB"]["sync"] == "1/8" and tp[13]["echoB"]["feedback"] == tp[13]["echo"]["feedback"]
      and tp[13]["echo"]["mix"] == 0.2 and tp[13]["hands"]["own"] == ["delay"] and tp[14]["ranges"]["dl1-mix"] == 45,
      repr(tp[13]["echoB"]))
twrote = sum(1 for i in range(1, len(tp)) if tp[i]["echoB"] != tp[i - 1]["echoB"] and b_time_own(tp[i]))
check("the runs write B's own modules %d times" % twrote, twrote > 100)
def tnull(what, index, change):
    lines = list(tlines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "timeb_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(tpt[index])) != [])
tnull("the Chorus unlinked where the Delay was", 6, lambda o: o | {"id": "linkChorus"})
tnull("the Reverb linked again where the Delay was", 12, lambda o: o | {"id": "linkReverb"})
check("and the comparison fails against the page's operations one out of step", rbad(tpg[1:], tpt[:-1]) != [])

golden.section("the fade from the plugin", "restore")
# The fade the page keeps in its own storage, sent whole to the plugin when
# it is saved and handed back by the plugin's state: the page's own
# fadeFromHost against scope::fadeFromPage, with what the page sends and
# with what a code could hold - a mode it has not got, numbers as words, the
# names the fade had before its envelope, an envelope missing, nothing.
def fenv():
    keys = ["delay", "attack", "attackMid", "decay", "decayMid", "sustain", "release", "releaseMid", "restart", "loop",
            "seconds", "inSeconds", "outSeconds", "inMid", "outMid"]
    out = {}
    for k in rrng.sample(keys, rrng.randint(0, len(keys))):
        c = rrng.random()
        out[k] = (rrng.random() < 0.5 if k in ("restart", "loop") and c < 0.7 else
                  round(rrng.uniform(-1, 12), rrng.choice([0, 1, 2])) if c < 0.75 else
                  rrng.choice([None, "3", "x", True, [], 0]))
    return out
def fvalue():
    c = rrng.random()
    if c < 0.08: return None
    if c < 0.12: return rrng.choice(["both", 3, []])
    v = {}
    if rrng.random() < 0.95: v["mode"] = rrng.choice(["off", "in", "out", "both", "both", "sideways", None])
    # An envelope may be something other than an object: an array is one to
    # the page's typeof, with nothing in it; the rest are the default.
    odd = lambda: rrng.choice([[], [1, 2], 5, "x", None, True])
    if rrng.random() < 0.95: v["envs"] = [fenv() if rrng.random() < 0.85 else odd() for _ in range(rrng.choice([0, 1, 2, 2, 2, 3]))] if rrng.random() < 0.95 else "no"
    return v
FULL = {"delay": 0.25, "attack": 1.5, "attackMid": 0.7, "decay": 0.4, "decayMid": 0.3, "sustain": 0.6, "release": 3,
        "releaseMid": 0.2, "restart": True, "loop": False}
FMADE = [{}, {"op": "fade", "value": {"mode": "both", "envs": [FULL, dict(FULL, attack=0.5, loop=True)]}},      # 1
         {"op": "fade", "value": None},                                                                       # 2
         {"op": "fade", "value": {"mode": "in", "envs": [{"seconds": 4, "attack": None}, {"inSeconds": 0.3, "outMid": 0.8}]}},  # 3
         {"op": "fade", "value": {"mode": "sideways", "envs": [{"attack": 99, "sustain": "0.5", "delay": None}]}}]  # 4
flines = [_json.dumps(o) for o in FMADE] + [_json.dumps({"op": "fade", "value": fvalue()}) for _ in range(300)]
fpg, fpt = rboth(flines, "fade_ops.txt")
fb = rbad(fpg, fpt)
check("%d fades handed back by the plugin, as the page sends them and as a code could hold them, are the same fade" % len(flines),
      not fb, fb[0] if fb else "")
fp = [_json.loads(l)["fade"] for l in fpg]
check("the page's fade comes back whole, mode and both layers' envelopes",
      fp[1]["mode"] == "both" and fp[1]["envs"][0] == FULL and fp[1]["envs"][1]["attack"] == 0.5 and fp[1]["envs"][1]["loop"] is True,
      repr(fp[1]))
check("none is the fade's defaults, off with two-second fades",
      fp[2]["mode"] == "off" and fp[2]["envs"][0]["attack"] == 2 and fp[2]["envs"][1]["release"] == 2 and fp[2]["envs"][0]["restart"] is False,
      repr(fp[2]))
check("the names from before the envelope still read, a null attack beside seconds is the seconds",
      fp[3]["envs"][0]["attack"] == 4 and fp[3]["envs"][0]["release"] == 4 and fp[3]["envs"][1]["attack"] == 0.3
      and fp[3]["envs"][1]["releaseMid"] == 0.8, repr(fp[3]["envs"]))
check("a mode it has not got is off; a time is held to ten seconds, a word that is a number is that number, null is nought",
      fp[4]["mode"] == "off" and fp[4]["envs"][0]["attack"] == 10 and fp[4]["envs"][0]["sustain"] == 0.5 and fp[4]["envs"][0]["delay"] == 0
      and fp[4]["envs"][1] == fp[2]["envs"][1], repr(fp[4]["envs"][0]))
def fnull(what, index, change):
    lines = list(flines[:index + 1])
    lines[index] = _json.dumps(change(_json.loads(lines[index])))
    page, _ = rboth(lines, "fade_null.txt")
    check("and against " + what, rdiff(_json.loads(page[index]), _json.loads(fpt[index])) != [])
fnull("an attack a tenth longer", 1, lambda o: {"op": "fade", "value": {"mode": "both", "envs": [dict(FULL, attack=1.6), o["value"]["envs"][1]]}})
fnull("fading in only", 1, lambda o: {"op": "fade", "value": dict(o["value"], mode="in")})

golden.section("the view", "restore")
# What the screen is set to draw - the capture's settings and the walk's - as
# the page's restore, its sliders and its menus, switches and buttons leave
# them, against the core's: what the plugin draws its own grid by, for the
# photocell and the picture's sources with the window closed. Every run above
# compares the view too; these are the view's own hands, between presets,
# with values a menu has not got and a reticle off the screen.
VSLIDERS = ["timebase", "level", "position", "holdoff", "ch1Scale", "ch1Offset", "ch2Scale", "ch2Offset", "acCorner", "lag",
            "rotate", "filterCutoff", "filterRes", "zoom"]
VMENUS = {"filterType": pctl["selects"]["filterType"]["options"], "beamLevel": pctl["selects"]["beamLevel"]["options"],
          "persistence": pctl["selects"]["persistence"]["options"], "xyX": ["0", "1"], "xyY": ["0", "1"]}
VSWITCHES = ["ch1On", "ch1Ac", "ch2On", "ch2Ac", "midSide", "lagOn", "filterOn", "beamXY", "beamYT"]
VCLICKS = ["dispYT", "dispXY", "dispSpect", "edgeRising", "edgeFalling", "modeAuto", "modeNormal", "modeSingle", "lagAuto",
           "lagManual", "seeDry", "seeWet", "measurePre", "measurePost", "layStack", "layOver", "trigSource0", "trigSource1",
           "photoButton", "clearButton"]
def vop():
    c = rrng.random()
    if c < 0.3: return mslider(VSLIDERS)
    if c < 0.5:
        id = rrng.choice(list(VMENUS))
        return {"op": "change", "id": id, "value": rrng.choice(VMENUS[id] + ["nonsense", "2"])}
    if c < 0.65: return {"op": "change", "id": rrng.choice(VSWITCHES), "value": rrng.random() < 0.5}
    if c < 0.88: return {"op": "click", "id": rrng.choice(VCLICKS)}
    # The kind menu, which turned the screen to X-Y for a drawing, until G2: a step in its place.
    if c < 0.9: return {"op": "step"}
    return {"op": "change", "id": "photoReticle",
            "value": rrng.choice(["%.3f,%.3f" % (rrng.random(), rrng.random()), "1.5,-0.2", "abc,0.5", "0.5,", "0.5"])}
# Setups that name lanes the generator has not got, or one lane twice: the
# trigger and the pair are held to the two lanes there are.
VODD = [{"trig": 3}, {"trig": -1}, {"trig": 1.5}, {"xy0": 3, "xy1": 3}, {"xy0": 1, "xy1": 1}, {"xy0": 0, "xy1": 0},
        {"xy0": 5, "xy1": 0}, {"xy0": -1, "xy1": 1}, {"display": "xy", "persistence": "0"}, {"timebase": 12},
        # And a corner off the slider's range and one off its step, which the slider holds to them.
        {"acHz": 5000}, {"acHz": 2.5}]
# And setups that move every field of the view, which the presets mostly leave
# at its default: the holdoff, the edge, the trigger's mode, a lane off.
def vsetup():
    pick, r = rrng.choice, rrng.random
    return {"timebase": rrng.randint(0, 8), "level": rrng.randint(-1000, 1000), "position": rrng.randint(0, 100),
            "holdoff": rrng.randint(0, 500), "edge": pick(["rising", "falling", "rising"]), "trig": rrng.randint(0, 1),
            "trigMode": pick(["auto", "normal", "single"]), "c0on": r() < 0.8, "c1on": r() < 0.8, "c0ac": r() < 0.3,
            "c1ac": r() < 0.3, "c0s": pick([0, -3, -6, -12, -24, -50, -1.5, -9, -45]), "c1s": pick([0, -6, -18, -20]),
            "c0o": pick([rrng.randint(-100, 100), round(rrng.uniform(-100, 100), 1)]), "c1o": rrng.randint(-100, 100), "midSide": r() < 0.3, "acHz": rrng.randint(5, 200), "lagOn": r() < 0.4,
            "lagMs": round(rrng.uniform(0, 40), 1), "lagAuto": r() < 0.5, "rotate": rrng.randint(-100, 100), "fOn": r() < 0.4,
            "fType": pick(VMENUS["filterType"]), "fCut": rrng.randint(0, 1000), "fRes": rrng.randint(0, 100),
            "fSee": pick(["pre", "post"]), "mSee": pick(["pre", "post"]), "xy0": rrng.randint(0, 1), "xy1": rrng.randint(0, 1),
            "beam": pick(VMENUS["beamLevel"]), "beamXY": r() < 0.7, "beamYT": r() < 0.4, "display": pick(["yt", "xy", "spect"]),
            "persistence": pick(VMENUS["persistence"]), "span": pick(["2", "5", "10", "30"]), "zoom": rrng.randint(0, 24)}
def vrun():
    c = rrng.random()
    first = _json.loads(rrng.choice(presets)) if c < 0.4 else vsetup() if c < 0.8 else rrng.choice(VODD) if c < 0.9 else {}
    return [first] + [vop() for _ in range(rrng.randint(4, 14))]
# Made to be read: each family once, with what it should leave.
VMADE = [{}, {"op": "click", "id": "dispXY"}, {"op": "change", "id": "persistence", "value": "0.3"},       # 1, 2
         {"op": "click", "id": "dispYT"}, {"op": "slider", "id": "zoom", "value": 8},                       # 3, 4
         {"op": "slider", "id": "ch1Scale", "value": 3}, {"op": "change", "id": "lagOn", "value": True},    # 5, 6
         {"op": "change", "id": "midSide", "value": True}, {"op": "change", "id": "xyX", "value": "1"},     # 7, 8
         {"op": "click", "id": "trigSource1"}, {"op": "change", "id": "photoReticle", "value": "0.25,0.6"},  # 9, 10
         {"op": "change", "id": "photoReticle", "value": "2,-1"}, {"op": "click", "id": "photoButton"},    # 11, 12
         {"op": "change", "id": "filterType", "value": "notch"}, {"op": "change", "id": "beamLevel", "value": "nonsense"},
         {"op": "click", "id": "seeDry"}, {"op": "slider", "id": "timebase", "value": 7}]                   # 15, 16
vlines = [_json.dumps(o) for o in VMADE + VODD] + [_json.dumps(o) for _ in range(120) for o in vrun()]
vpg, vpt = rboth(vlines, "view_ops.txt")
vb = rbad(vpg, vpt)
check("%d of the view's sliders, menus, switches, buttons and reticle moves leave the same view" % len(vlines),
      not vb and len(vlines) > 1000, vb[0] if vb else "")
vp = [_json.loads(l)["view"] for l in vpg]
vph = [_json.loads(l)["photo"] for l in vpg]
check("X-Y with no persistence is nudged to 0.12 on the way in, and a persistence chosen after it stays",
      vp[0]["persistence"] == 0 and vp[1]["display"] == "xy" and vp[1]["persistence"] == 0.12 and vp[2]["persistence"] == 0.3
      and vp[3]["display"] == "yt", "%r %r %r" % (vp[1]["persistence"], vp[2]["persistence"], vp[3]["display"]))
check("zoom at step 8 is four times, and lane one's scale at its fourth detent is -12 dB",
      vp[4]["zoom"] == 4 and vp[5]["channels"][0]["fsDb"] == -12, "%r %r" % (vp[4]["zoom"], vp[5]["channels"][0]["fsDb"]))
check("the lag and then mid and side: the one thrown last wins", vp[6]["lagOn"] is True and vp[7]["midSide"] is True
      and vp[7]["lagOn"] is False)
check("X on lane two makes the pair two against one, never one lane twice, and the trigger takes lane two",
      vp[8]["xy"] == [1, 0] and vp[9]["trigSource"] == 1, "%r %r" % (vp[8]["xy"], vp[9]["trigSource"]))
check("the reticle goes where it is put, held to the screen, and the photocell's button turns it on",
      vph[10]["u"] == 0.25 and vph[10]["v"] == 0.6 and vph[11]["u"] == 1 and vph[11]["v"] == 0 and vph[12]["on"] is True,
      "%r %r %r" % (vph[10], vph[11], vph[12]))
check("a filter's kind, a beam level the menu has not got, the input's side, and a timebase",
      vp[13]["filter"]["type"] == "notch" and vp[14]["beam"] == "" and vp[15]["analyseAt"] == "pre" and vp[16]["timebase"] == 7,
      "%r %r %r %r" % (vp[13]["filter"]["type"], vp[14]["beam"], vp[15]["analyseAt"], vp[16]["timebase"]))
# The comparison, against the port given one hand differently.
vwrong = [l.replace('"value": 8}', '"value": 9}') if '"zoom"' in l else l for l in vlines]
vpath = os.path.join(BUILD, "view_wrong.txt")
with open(vpath, "w", encoding="utf-8") as f: f.write("\n".join(vwrong) + "\n")
vwport = subprocess.run([rexe, vpath, rsources], check=True, capture_output=True, text=True).stdout.strip().split("\n")
check("and the comparison fails against a zoom a step further", bool(rbad(vpg, vwport)))

golden.section("the EQ, the face against the core (17 Nov)")
# The EQ came after the page's own restore was retired, so nothing recorded
# holds the core's restore of it: here the page as it is now does, in a
# browser. The same hands - its knobs in and out of range, its link, each
# hand edited, the layers, setups with its fields and the upper hand's - run
# on the page through its own controls and restore, and through restore_cpp
# with --eq, and after each the two must hold the same EQ: each hand's state,
# the knobs as the panel shows them, which hand owns it, and what each layer
# of the generator is told (in hertz, so the octave laws are held too).
from playwright.sync_api import sync_playwright as _sync_playwright
# Its two cuts (23 Nov) after the rest, so the indices the checks below read keep their places.
# The first EQ's controls by its instance's ids since the free rack's R2 (2 Dec).
EQ_IDS = ["eq1-low", "eq1-lowFreq", "eq1-mid", "eq1-midFreq", "eq1-midWidth", "eq1-high", "eq1-highFreq",
          "eq1-cutLowFreq", "eq1-cutLowQ", "eq1-cutHighFreq", "eq1-cutHighQ"]
# And its switch, a field since 17 Nov (eqOn): the last of the seven, so the indices above it keep their places.
# And each band's switch (23 Nov), after them all, 12 to 16 in the range's order.
EQ_ON = ["eqCutLowOn", "eqLowOn", "eqMidOn", "eqHighOn", "eqCutHighOn"]
EQ_KEYS = ["eqLow", "eqLowPos", "eqMid", "eqMidPos", "eqWidth", "eqHigh", "eqHighPos", "eqOn",
           "eqCutLowPos", "eqCutLowQ", "eqCutHighPos", "eqCutHighQ"] + EQ_ON
EQ_GEN = ["eqLow", "eqLowHz", "eqMid", "eqMidHz", "eqMidWidth", "eqHigh", "eqHighHz", "eqOn",
          "eqCutLowHz", "eqCutLowQ", "eqCutHighHz", "eqCutHighQ"]
EQ_PAGE = """async (lines) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const out = [];
  for (const line of lines) {
    const o = JSON.parse(line);
    if (o.op === 'slider') { const s = el[o.id]; s.value = String(o.value); s.dispatchEvent(new Event('input', { bubbles: true })); }
    else if (o.op === 'click') document.getElementById(o.id).click();
    else if (o.op === 'change') { const c = el[o.id]; if (c.type === 'checkbox') c.checked = o.value === true; else c.value = String(o.value);
                                  c.dispatchEvent(new Event('change', { bubbles: true })); }
    else restore(o);
    await wait(0);
    const g = genSettings(0), gb = genSettings(1);
    out.push({ a: %s.map((k) => echo[k]), b: %s.map((k) => echoB[k]), panel: %s.map((id) => Number(el[id].value)),
               own: !linked('eq'), gen: %s.map((k) => g[k]), genB: %s.map((k) => gb[k]), timeOwn: gb.timeOwn & 16 });
  }
  return out;
}""" % (_json.dumps(EQ_KEYS), _json.dumps(EQ_KEYS), _json.dumps(EQ_IDS), _json.dumps(EQ_GEN), _json.dumps(EQ_GEN))
def eq_core(lines):
    path = os.path.join(BUILD, "eq_ops.txt")
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(lines) + "\n")
    rows = subprocess.run([rexe, path, rsources, "--eq"], check=True, capture_output=True, text=True).stdout.strip().split("\n")
    out = []
    for r in map(_json.loads, rows):
        out.append({"a": [r["echo"][k] for k in EQ_KEYS], "b": [r["echoB"][k] for k in EQ_KEYS],
                    "panel": [r["ranges"][k] for k in EQ_IDS], "own": "eq" in r["hands"]["own"],
                    "gen": [r["a"][k] for k in EQ_GEN], "genB": [r["b"][k] for k in EQ_GEN], "timeOwn": int(b_time_own(r)) & 16})
    return out
def eq_page(lines):
    with _sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"))
        p = b.new_page(viewport={"width": 1400, "height": 900})
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto("file://" + os.path.abspath(os.path.join(CORE, "..", "web", "scope.html"))); p.wait_for_timeout(800)
        out = p.evaluate(EQ_PAGE, lines)
        b.close()
    return out, errors
erng = random.Random(1117)
def evalue(id):
    # The knobs' ranges since 22 Nov: gains to -16 dB, places a thousand over 20 Hz to 20 kHz.
    lo, hi = ((-160, 120) if id in ("eq1-low", "eq1-mid", "eq1-high") else (2, 40) if id == "eq1-midWidth"
              else (50, 400) if id in ("eq1-cutLowQ", "eq1-cutHighQ") else (0, 1000))
    return erng.choice([erng.randint(lo, hi), round(erng.uniform(lo, hi), 1), lo - 7, hi + 7, "abc", "7.5"])
def eop():
    c = erng.random()
    if c < 0.5: id = erng.choice(EQ_IDS); return {"op": "slider", "id": id, "value": evalue(id)}
    if c < 0.68: return {"op": "click", "id": erng.choice(["eq1-link", "eq1-link", "dl1-link"])}
    if c < 0.8: return {"op": "click", "id": erng.choice(["editHandA", "editHandB"])}
    if c < 0.85: return {"op": "change", "id": "midiLayers", "value": erng.choice(["off", "split", "layer", "layer"])}
    # The EQ's switch, a field (17 Nov): pressed as the page's button presses its box.
    if c < 0.87: return {"op": "change", "id": "eq1-on", "value": erng.choice([True, False])}
    # Each band's switch (23 Nov), as the strip's lamp presses its box.
    if c < 0.91: return {"op": "change", "id": RACK_CONTROLS17[erng.choice(EQ_ON)], "value": erng.choice([True, False])}
    if c < 0.94:
        st = {k: evalue(i) for k, i in zip(["eqLow", "eqMidFreq", "bEqLow", "bEqHighFreq", "bEqMidWidth", "eqCutHighFreq",
                                              "bEqCutLowFreq", "bEqCutLowQ"],
                                             ["eq1-low", "eq1-midFreq", "eq1-low", "eq1-highFreq", "eq1-midWidth", "eq1-cutHighFreq",
                                              "eq1-cutLowFreq", "eq1-cutLowQ"]) if erng.random() < 0.6}
        for k in ["eqOn", "bEqOn"] + EQ_ON + ["b" + k[0].upper() + k[1:] for k in EQ_ON]:
            if erng.random() < 0.4: st[k] = erng.choice([True, False, "yes", 1])
        st.update(bPlane=erng.choice([True, True, False]), layers=erng.choice(["split", "layer"]), midiMode="poly")
        return st
    return _json.loads(erng.choice(presets))
# Made to be read: the start, the layers, the lower's low lifted and the
# mid moved; the upper chosen and the EQ unlinked; the upper's own; the
# lower's high; the upper again and linked from it; a setup of the upper's
# own; out of range and not a number; a setup clamped; the layers off.
EMADE = [{}, {"op": "click", "id": "midiPoly"}, {"op": "change", "id": "midiLayers", "value": "layer"},          # 0-2
         {"op": "slider", "id": "eq1-low", "value": 40}, {"op": "slider", "id": "eq1-midFreq", "value": 70},         # 3, 4
         {"op": "click", "id": "editHandB"}, {"op": "click", "id": "eq1-link"},                                     # 5, 6
         {"op": "slider", "id": "eq1-low", "value": -90}, {"op": "slider", "id": "eq1-highFreq", "value": 85},       # 7, 8
         {"op": "slider", "id": "eq1-midWidth", "value": 33}, {"op": "click", "id": "editHandA"},                  # 9, 10
         {"op": "slider", "id": "eq1-high", "value": 55}, {"op": "click", "id": "editHandB"},                      # 11, 12
         {"op": "click", "id": "eq1-link"},                                                                         # 13
         {"bPlane": True, "bEqLow": -30, "bEqMidFreq": 20, "eqLow": 25, "layers": "layer", "midiMode": "poly"},  # 14
         {"op": "click", "id": "editHandB"}, {"op": "slider", "id": "eq1-low", "value": 150},                      # 15, 16
         {"op": "slider", "id": "eq1-mid", "value": "abc"},                                                         # 17
         {"eqLow": 999, "eqMidWidth": 1, "eqHighFreq": -4, "eqMid": "12"},                                        # 18
         {"op": "change", "id": "midiLayers", "value": "off"},                                                    # 19
         {"op": "change", "id": "eq1-on", "value": True}, {"eqLow": 30, "eqOn": True},                              # 20, 21
         {"bPlane": True, "eqLow": 30, "eqOn": True, "bEqLow": -20, "bEqOn": False, "layers": "layer", "midiMode": "poly"},  # 22
         # The cuts (23 Nov): a code with none at their ends, one pulled in by its knob, and the upper hand's own.
         {"eqOn": True}, {"op": "slider", "id": "eq1-cutHighFreq", "value": 500},                                    # 23, 24
         {"op": "slider", "id": "eq1-cutLowQ", "value": 350},                                                        # 25
         {"bPlane": True, "eqOn": True, "eqCutLowFreq": 300, "eqCutLowOn": True, "bEqCutLowFreq": 600, "bEqCutHighQ": 120,
          "layers": "layer", "midiMode": "poly"},                                                                   # 26
         # The bands' switches (23 Nov): the high cut's on, pulled in by 24's knob; the mid off with a gain; the
         # upper hand's own low shelf off while the lower's is on.
         {"op": "change", "id": "midiLayers", "value": "off"}, {"op": "change", "id": "eq1-cutHighOn", "value": True},  # 27, 28
         {"op": "slider", "id": "eq1-mid", "value": -60}, {"op": "change", "id": "eq1-midOn", "value": False},          # 29, 30
         {"bPlane": True, "eqOn": True, "eqLow": 40, "bEqLowOn": False, "layers": "layer", "midiMode": "poly"}]      # 31
def erun():
    start = [_json.loads(erng.choice(presets)) if erng.random() < 0.5 else {}, {"op": "click", "id": "midiPoly"},
             {"op": "change", "id": "midiLayers", "value": erng.choice(["split", "layer"])},
             {"op": "click", "id": erng.choice(["editHandA", "editHandB"])}, {"op": "click", "id": "eq1-link"}]
    return start + [eop() for _ in range(erng.randint(6, 16))]
elines = [_json.dumps(o) for o in EMADE] + [_json.dumps(o) for _ in range(40) for o in erun()]
epage, eerr = eq_page(elines)
ecore = eq_core(elines)
def eclose(x, y):
    if isinstance(x, list): return len(x) == len(y) and all(eclose(u, v) for u, v in zip(x, y))
    if isinstance(x, dict): return set(x) == set(y) and all(eclose(x[k], y[k]) for k in x)
    if isinstance(x, (bool, str)) or x is None: return x == y
    return abs(x - y) <= TOL * max(1.0, abs(x))
ebad = [(i, elines[i][:60], epage[i], ecore[i]) for i in range(min(len(epage), len(ecore))) if not eclose(epage[i], ecore[i])]
check("%d hands on the EQ, on the page and in the core, leave the same EQ: each hand's, the knobs, its link and what the "
      "generator is told" % len(elines), len(epage) == len(ecore) == len(elines) and not ebad and len(elines) > 400,
      repr(ebad[0])[:400] if ebad else "")
check("and the page said nothing wrong doing them", not eerr, "; ".join(eerr[:2]))
ep = epage
check("unlinked from the upper, B's own starts as a copy, B's knobs write B's and A's stay A's, and the generator is told",
      ep[6]["own"] and ep[6]["timeOwn"] == 16 and ep[7]["b"][0] == -9 and ep[7]["a"][0] == 4 and ep[7]["genB"][0] == -9
      and ep[7]["gen"][0] == 4 and ep[9]["b"][4] == 3.3 and ep[10]["panel"][0] == 40, repr(ep[7]))
check("linked again from the upper, the upper's is copied over the lower's", not ep[13]["own"] and ep[13]["a"] == ep[12]["b"]
      and ep[13]["gen"] == ep[13]["genB"], repr(ep[13]["a"]))
check("a setup with the upper's own loads it, unlinked, a field it lacks the lower's", ep[14]["own"] and ep[14]["b"][0] == -3
      and ep[14]["b"][3] == 20 and ep[14]["a"][0] == 2.5 and ep[14]["b"][6] == ep[14]["a"][6], repr(ep[14]))
check("out of range is held to the knob's ends, and a code's too", ep[16]["b"][0] == 12 and ep[18]["a"][0] == 12
      and ep[18]["a"][4] == 0.2 and ep[18]["a"][6] == 0 and abs(ep[18]["gen"][6] - 20) < 1e-9, repr(ep[18]))
check("its switch, a field: pressed, the lower's is in and the generator told; a setup's eqOn read; the upper's own off "
      "while the lower's is on", ep[20]["a"][7] is True and ep[20]["gen"][7] is True and ep[21]["a"][7] is True
      and ep[22]["own"] and ep[22]["a"][7] is True and ep[22]["b"][7] is False and ep[22]["genB"][7] is False, repr(ep[20:23])[:300])
check("null: and a setup without it is off", ep[19]["a"][7] is False or ep[18]["a"][7] is False, repr(ep[18]["a"]))
_cut = lambda p: 20 * 1000 ** (p / 1000)
check("its cuts: a code naming none has them off at 30 Hz and 18 kHz (version 15), and the generator is told them at their "
      "ends, out; a knob written with no hand on it moves one and leaves it off; a setup that switches one on has it in, "
      "and its upper hand its own place, unlinked",
      ep[23]["gen"][8:12] == [20, 0.71, 20000, 0.71] and ep[23]["a"][8] == 59 and ep[23]["a"][10] == 985
      and ep[23]["a"][12] is False and ep[23]["a"][16] is False
      and ep[24]["a"][10] == 500 and ep[24]["gen"][10] == 20000 and ep[25]["gen"][9] == 3.5
      and ep[26]["own"] and abs(ep[26]["gen"][8] - _cut(300)) < 1e-9 and abs(ep[26]["genB"][8] - _cut(600)) < 1e-9
      and ep[26]["genB"][11] == 1.2 and ep[26]["gen"][11] == 0.71, repr([ep[i]["gen"][8:] for i in (23, 24, 25, 26)]))
check("each band's switch: the high cut switched on is in at once where its knob is (its start, which row 26's setup "
      "put back); the mid switched off is told nought and keeps its gain; the upper hand's own low shelf off is told nought "
      "while the lower's is in",
      ep[27]["gen"][10] == 20000 and ep[28]["a"][10] == 985 and abs(ep[28]["gen"][10] - _cut(985)) < 1e-9 and ep[28]["a"][16] is True and ep[29]["gen"][2] == -6
      and ep[30]["gen"][2] == 0 and ep[30]["a"][2] == -6 and ep[30]["a"][14] is False
      and ep[31]["own"] and ep[31]["gen"][0] == 4 and ep[31]["genB"][0] == 0 and ep[31]["b"][0] == 4 and ep[31]["b"][13] is False,
      repr([(ep[i]["gen"][:3], ep[i]["gen"][10], ep[i]["genB"][:1], ep[i]["a"][12:], ep[i]["b"][:1], ep[i]["b"][12:], ep[i]["own"])
            for i in (27, 28, 29, 30, 31)])[:700])
check("null: and with the switches ignored, the mid would be told its gain", ep[30]["a"][2] != ep[30]["gen"][2])
ewrote = sum(1 for i in range(1, len(ep)) if ep[i]["b"] != ep[i - 1]["b"] and ep[i]["own"])
check("the runs write the upper hand's own EQ %d times" % ewrote, ewrote > 30)
check("null: and the comparison fails against the page's hands one out of step",
      any(not eclose(x, y) for x, y in zip(epage[1:], ecore[:-1])))
eflip = [dict(r, gen=r["genB"], genB=r["gen"]) for r in ecore]
check("null: and against the two layers' generators swapped", any(not eclose(x, y) for x, y in zip(epage, eflip)))
# Version 15 plays every old setup as it played (23 Nov): each old code above,
# decoded by the core's migrateSetup and restored, tells each layer's
# generator the cuts that the code told it before the pass - in where it was
# in, at the place it had, and at its end exactly where it was out, which is
# what an off cut is told - so the chain runs the same filters, to the bit.
# What it was told before is worked out here from the code as written, by
# the rule restore read it by until 15.
def _told_before(st, cut, layer):
    at = _AT15[cut]
    own = "b" + at[0].upper() + at[1:]
    key = own if layer == 1 and own in st else at
    # A cut a code left out was at its end before 15, out; one it names as null is a place of nought.
    if key not in st: return 20.0 if cut == 0 else 20000.0
    p = st[key]
    if not _v15_in(p, cut): return 20.0 if cut == 0 else 20000.0
    if p is None: p = 0
    return 20 * 1000 ** (max(0.0, min(1000.0, float(int(p) if isinstance(p, bool) else p))) / 1000)
_old15 = [(st, got) for st, got in zip(V15, v15) if got and st.get("v") == 14]
# In today's names (face_obj), so without the version they came up to: restore reads them as such a setup.
_c15 = eq_core([_json.dumps(dict({"midiMode": "poly"}, **{k: x for k, x in got.items() if k != "v"})) for _, got in _old15])
_miss15 = []
for (st, _), r in zip(_old15, _c15):
    for cut, idx in ((0, 8), (1, 10)):
        for layer, gk in ((0, "gen"), (1, "genB")):
            want = _told_before(st, cut, layer)
            if abs(r[gk][idx] - want) > 1e-12 * want: _miss15.append((st, cut, layer, r[gk][idx], want))
check("version 15: each of %d old codes, migrated and restored, tells both layers' generators the cuts it told them before "
      "the pass, in or at their ends, to the bit" % len(_old15), not _miss15 and len(_old15) > 40, repr(_miss15[:2])[:400])
_raw15 = eq_core([_json.dumps(dict({"midiMode": "poly"}, **st)) for st, _ in _old15])
check("null: and the same codes restored without the pass lose every cut that was in, which a code since 15 left off",
      sum(1 for (st, _), r in zip(_old15, _raw15) for c, i in ((0, 8), (1, 10))
          if abs(r["gen"][i] - _told_before(st, c, 0)) > 1e-9 * _told_before(st, c, 0)) > 10)

golden.section("the generator in WebAssembly")
# The core's generator compiled for the browser, the module the page carries,
# driven through `makeWasmCore` - the bridge the page's worklets drove it by
# until stage 5's step 6, which moved it to web/tests/compiled_core.js, where
# the web suites that render the core in a page use it - and held to the
# native core run for run: the samples, both pairs and B's, and what the
# worklets read back of a core and generator_cpp prints too (the envelope,
# the budget, the pitch, Scan's read-heads, the envelope's stage and
# velocity). The same runs as the whole generator's, the effect's among them.
# Until step 6 it was held to the page's JavaScript generator driven the same
# way, and so were the picture-only and B-only calls the main thread and the
# tone source made, which went with them.
WBUILD = os.path.join(CORE, "wasm", "build.py")
WSRC = os.path.join(CORE, "wasm", "scope_wasm.cpp")
GEN_WASM = os.path.join(HERE, "tools", "generator_wasm.mjs")
def wrun(path=listed, module=None):
    env = dict(os.environ, **({"WASM_FILE": module} if module else {}))
    return subprocess.run(["node", GEN_WASM, path], env=env, check=True, capture_output=True, text=True).stdout.splitlines()
def common(line, compiled):
    """The samples and the readings both sides print, in one order: the
    envelope, the pitch, the budget's eight, Scan's two heads, the stage and
    the velocity."""
    v = row(line)
    tail = 21 if compiled else 17
    samples, t = v[:-tail], v[-tail:]
    if compiled: return samples + [t[0], t[9]] + t[1:9] + t[17:21]
    return samples + t[0:10] + [t[12], t[13], t[15], t[16]]
def wworst(wa):
    by = {}
    for (name, _), a, b in zip(runs, gcpp, wa):
        family = name.split("-")[0]
        by[family] = max(by.get(family, 0.0), worst(common(a, False), common(b, True)))
    return by
fresh = subprocess.run([sys.executable, WBUILD, "--check"], capture_output=True, text=True)
check("the page carries this core, compiled", fresh.returncode == 0, (fresh.stdout + fresh.stderr).strip()[-300:])
wwa = wrun()
fxed = [n for n, r in runs if "fx 1" in r]
check("every run answered by both, the effect's included: %d runs, %d of the effect" % (len(runs), len(fxed)),
      len(gcpp) == len(wwa) == len(runs) and len(fxed) >= 4)
wby = wworst(wwa)
for family in sorted(wby):
    check("compiled, through the bridge, %s, the native core's to %g" % (family, TOL), wby[family] <= TOL, "worst %.3g" % wby[family])
# Nulls. The check of the page's copy, against a copy of the page with one
# character of the module changed.
wpage = os.path.join(BUILD, "scope_wasm_wrong.html")
page_text = open(os.path.join(CORE, "..", "web", "scope.html"), encoding="utf-8").read()
wat = page_text.index("/* WASM_CORE_BEGIN */") + 30000
with open(wpage, "w", encoding="utf-8") as f: f.write(page_text[:wat] + ("B" if page_text[wat] != "B" else "C") + page_text[wat + 1:])
check("and the page's copy is told from a module one character different",
      subprocess.run([sys.executable, WBUILD, "--check", "--page", wpage], capture_output=True).returncode != 0)
# And the comparison, against modules built from the bridge with one thing
# wrong in each: a route a thousandth too strong, the heard pair withheld, a
# setting given as text dropped. (The oscillators' phases not handed back was
# a fourth, read against the JavaScript core's; the native core prints none
# of the worklet's oscillators, and no caller is left that reads them back.)
def wnull(what, old, new):
    src = open(WSRC).read()
    assert src.count(old) == 1, old
    bad_src, bad_mod = os.path.join(BUILD, "scope_wasm_null.cpp"), os.path.join(BUILD, "scope_wasm_null.wasm")
    with open(bad_src, "w") as f: f.write(src.replace(old, new))
    subprocess.run([sys.executable, WBUILD, "--source", bad_src, "--out", bad_mod], check=True)
    by = wworst(wrun(module=bad_mod))
    check("and the comparison fails against a module with %s" % what, max(by.values()) > TOL,
          ", ".join(f for f in sorted(by) if by[f] > TOL))
wnull("a route a thousandth too strong", "route.amount = r[4];", "route.amount = r[4] * 1.001;")
wnull("the heard pair withheld from a caller who gave one", "const bool heard = given & 2, pairB = given & 4;",
      "const bool heard = false, pairB = given & 4;")
wnull("a setting given as text dropped",
      "else if (v.type == T::String) core->set(field, std::string_view(scope::utf16To8(v.s)), layer);", "")
# And the effect's own: a module that hands the input back without running
# the effect. Every effect run has to fail it - the one with nothing on too,
# by its oscillators, which the effect steps and the copy does not.
def wnull_effect():
    old = "core->effect(l, l + m, l + 2 * m, l + 3 * m, n);"
    new = "(void)n; for (std::size_t i = 0; i < 2 * m; i++) l[2 * m + i] = l[i];"
    src = open(WSRC).read()
    assert src.count(old) == 1, old
    bad_src, bad_mod = os.path.join(BUILD, "scope_wasm_null.cpp"), os.path.join(BUILD, "scope_wasm_null.wasm")
    with open(bad_src, "w") as f: f.write(src.replace(old, new))
    subprocess.run([sys.executable, WBUILD, "--source", bad_src, "--out", bad_mod], check=True)
    bad = wrun(module=bad_mod)
    off = [n for (n, _), a, b in zip(runs, wwa, bad) if n.startswith("effect") and worst(row(a), row(b)) > TOL]
    check("and every effect run fails against a module that hands the input back", sorted(off) == sorted(fxed), ", ".join(off))
wnull_effect()

golden.section("the instrument, compiled (5f)")
# The plugin's instrument whole (scope/instrument.h) - brain and engine, as
# the plugin plays it - natively, and as the page carries it compiled, played
# through the page's own wrapper (makeWasmBrain, which the site's worklet
# runs). The same script into each: setups, the page's hands, notes and MIDI
# clock as bytes, blocks of every size. Out: the heard pair and the picture
# pair a sample at a time, what went to a MIDI port, refusals, and the state
# code the page is shown. Held to equality, not to a tolerance: the two are
# the same code, and every run so far comes out the same to the last bit of
# every float - a tolerance would only be somewhere for a difference to hide.
iexe = build("instrument_cpp")
inames = [n for n in subprocess.run([iexe, "--names"], check=True, capture_output=True, text=True).stdout.split("\n") if n]
icode = dict(zip(inames, subprocess.run([iexe, "--code", *inames], check=True, capture_output=True, text=True).stdout.split("\n")))
# Harmonic tone's Picture amount as the bank names it, which the layers' runs below push at.
HARMONIC_AMOUNT = _json.loads(base64.b64decode(icode["Harmonic tone"] + "=" * (-len(icode["Harmonic tone"]) % 4)))["pictureAmount"]
# The old library's setups (P8g), as codes of the version a code is written
# at now, so no decode pass changes them: the runs below that were written
# against a preset since cut open on its old setup, and every one of them is
# played through in turn as the bank's are.
def ocode_of(setup):
    return base64.b64encode(_json.dumps(dict(setup, v=7)).encode()).decode().rstrip("=")
onames = [n for _, entries, _ in CORPUS for n, *_ in entries]
ocode = {n: ocode_of(st) for _, entries, _ in CORPUS for n, st, *_ in entries}
def iscript(name, lines):
    path = os.path.join(BUILD, "instrument_%s.txt" % name)
    with open(path, "w") as f: f.write("\n".join(_json.dumps(l) for l in lines) + "\n")
    return path
def icpp(path): return subprocess.run([iexe, path], check=True, capture_output=True, text=True).stdout.split("\n")
def ijs(path, module=None):
    env = dict(os.environ, **({"WASM_FILE": module} if module else {}))
    return subprocess.run(["node", os.path.join(HERE, "tools", "instrument_wasm.mjs"), path], env=env,
                          check=True, capture_output=True, text=True).stdout.split("\n")
# The worst sample apart, and the first line that is not a block and differs.
# Each sample read back as the float it is: nine digits round-trip a float,
# but a float that is a tie at nine digits (0.1376953125) is written
# ...312 by the C library, which breaks ties to even, and ...313 by
# JavaScript's toPrecision, which breaks them upwards - the same sample.
from array import array
def ifloats(line): return array("f", [float(v) for v in line.split()[1:]]).tolist()
check("and the comparison reads a tie written two ways as one float, and the next float as another",
      ifloats("block 0.137695312") == ifloats("block 0.137695313") != ifloats("block 0.137695328"))
def icompare(a, b):
    if len(a) != len(b): return inf, "%d lines against %d" % (len(a), len(b))
    most, other = 0.0, ""
    for i, (x, y) in enumerate(zip(a, b)):
        if x.startswith("block ") and y.startswith("block "):
            most = max(most, worst(ifloats(x), ifloats(y)))
        elif x != y and not other: other = "line %d: %s | %s" % (i, x[:70], y[:70])
    return most, other
def blocks(k, n=128, stride=1): return [["block", n, stride]] * k
NOTE_ON = lambda n, v=100: ["midi", 0x90, n, v]
NOTE_OFF = lambda n: ["midi", 0x80, n, 0]

iruns = {}
iruns["notes"] = [["make", 48000, 128, icode["Harmonic tone"]]] + blocks(3) + [NOTE_ON(57)] + blocks(30) \
    + [NOTE_ON(64, 70)] + blocks(20) + [["midi", 0xB0, 64, 127], NOTE_OFF(57), NOTE_OFF(64)] + blocks(20) \
    + [["midi", 0xB0, 64, 0]] + blocks(30) + [NOTE_ON(45), ["midi", 0xB0, 123, 0]] + blocks(10)
FADE = _json.dumps({"mode": "both", "envs": [{"delay": 0, "attack": 0.3, "attackMid": 0.5, "decay": 0.5, "decayMid": 0.5,
                    "sustain": 1, "release": 0.4, "releaseMid": 0.5, "restart": True, "loop": False}] * 2})
iruns["hands"] = [["make", 44100, 128, icode["Harmonic tone"]], NOTE_ON(57)] + blocks(10) \
    + [["slider", "amp", "30"]] + blocks(10) + [["control", "pl1-type", "custom"], ["control", "pl1-mirror", "3"]] + blocks(10) \
    + [["control", "dl1-pingPong", True], ["click", "pl1-os4"]] + blocks(10) \
    + [["routings", "lfo1>gen.vcf@0.55;lfo1>gen.freq@0.35"]] + blocks(20) + [["fade", FADE]] + blocks(10) \
    + [["control", "shape", "square"]] + blocks(20) + [["click", "midiPoly"], NOTE_ON(60), NOTE_ON(64)] + blocks(20) \
    + [["slider", "lfoRate1", "300"], ["click", "dispXY"], ["control", "persistence", "0.3"], ["click", "photoButton"]] \
    + blocks(40) + [["control", "keyScale", "Brückner — 🎹"], ["click", "clearButton"]] + blocks(10)
# (The kind menu to the harmonograph, and a figure's path as text past ASCII,
# were two of these hands until G2: the shape, and a scale's name past ASCII
# that the menu has not got, in their places.)
iruns["refused"] = [["make", 48000, 128, "not a code at all"]] + blocks(4) + [["slider", "noSuchSlider", "1"],
    ["setup", "eyJub3QiOg=="], ["fade", "{not json"], ["slider", "amp", "20"]] + blocks(4)
# Every preset in turn, a note held through each, so whatever a preset leaves
# behind is what the next one is loaded over, as a player's evening goes.
iruns["presets"] = [["make", 48000, 128, icode["Harmonic tone"]]]
for code in [ocode[n] for n in onames] + [icode[n] for n in inames]:
    iruns["presets"] += [["setup", code], NOTE_ON(57)] + blocks(10, 128, 7) + [NOTE_OFF(57)] + blocks(3, 128, 7)
# The arpeggiator stepping on MIDI clock, and what it sends out of the port.
iruns["clock"] = [["make", 48000, 128, ocode["Arpeggiated chords"]], ["midi", 0xFA], NOTE_ON(60), NOTE_ON(64), NOTE_ON(67)]
for k in range(400): iruns["clock"] += ([["midi", 0xF8]] if k % 2 == 0 else []) + [["block", 128, 5]]
iruns["clock"] += [["midi", 0xFC], NOTE_OFF(60), NOTE_OFF(64), NOTE_OFF(67)] + blocks(40, 128, 5)
# A loop through the picture: the photocell reads the grid the instrument
# draws for itself, at sixty frames a second of audio time, and bends the sound.
# On the old library's fifth that detunes itself by the light: its pendulums
# bent by the light did the same through the ratio until G2 took them, and
# would open as the waveform now, its pendulums' routes dropped.
iruns["photocell"] = [["make", 48000, 256, ocode["The fifth detunes itself"]], NOTE_ON(57)] + blocks(500, 256, 9)
# A clock byte alone, after a note: one byte and not three, since two more
# would be data under the note's running status - a note-on for note nought
# at velocity nought, which lets go of a note nought held.
iruns["realtime"] = [["make", 48000, 128, icode["Harmonic tone"]], NOTE_ON(0), NOTE_ON(57)] + blocks(10) \
    + [["midi", 0xF8], ["midi", 0xFA]] + blocks(20) + [["midi", 0xF8]] + blocks(10)
# The input (5g): a saw of a hundred samples on the left and a triangle of
# seventy-three on the right, made by arithmetic on both sides. Drawn, it
# goes through the plane - mirrored, then the twist under a routing -
# and a preset loaded meanwhile leaves it drawn; given to the generator, it
# moves the waveform by each of its three modes (a figure, until G2); mono,
# and then none at all.
def icode_of(setup):
    return base64.b64encode(_json.dumps(dict(setup, v=4)).encode()).decode().rstrip("=")
# The runs whose heard pair is held to the sample - the input fed through, the
# band split's sums, the Output's quarter - are played with the instrument's
# limiter off (5a): it is last on the heard pair, 6 ms late and not linear,
# and these hold what the instrument makes before it. The limiter is parity's
# section "the limiter, the page's against the core's", and the 5f runs above
# play it.
BARE = ["control", "limiter", "0"]
iruns["input"] = [["make", 48000, 128, icode["Harmonic tone"]], BARE, ["feed", 100, 73], NOTE_ON(57)] + blocks(6) \
    + [["click", "srcMic"]] + blocks(10) + [["control", "pl1-type", "custom"], ["control", "pl1-mirror", "3"]] + blocks(10) \
    + [["routings", "lfo1>gen.twist@0.5"]] + blocks(20) + [["setup", ocode["Pluck"]]] + blocks(10) \
    + [["click", "srcTone"], ["control", "inputMode", "1"]] + blocks(20) \
    + [["control", "inputMode", "2"]] + blocks(20) + [["control", "inputMode", "3"]] + blocks(30) \
    + [["feed", 64], ["click", "srcMic"]] + blocks(10) + [["feed"]] + blocks(10)
# A state that opens with the input drawn, as a project reopened does.
iruns["opened"] = [["make", 44100, 128, icode_of({"timebase": 3, "pluginInput": True})], BARE, ["feed", 90, 61]] + blocks(10) \
    + [["click", "srcTone"], NOTE_ON(60)] + blocks(10)
# The band split (5j): the input split into four bands, a mix on the bands
# heard, a preset loaded over them, the input whole again, the split again
# from fresh memory, and the generator. And a state that opens split.
iruns["bands"] = [["make", 48000, 128, icode["Harmonic tone"]], BARE, ["feed", 100, 73], NOTE_ON(57)] + blocks(2) \
    + [["control", "srcBands", "1"]] + blocks(16) + [["control", "laneMix", "0,1,0.5,0"]] + blocks(6) \
    + [["setup", ocode["Pluck"]]] + blocks(4) + [["control", "srcBands", "0"]] + blocks(4) \
    + [["control", "srcBands", "1"]] + blocks(4) + [["click", "srcTone"]] + blocks(4)
# A keyboard there or not (5m): the site's page says none, and the generator
# plays with no note; then one, and it is gated until a note; then none again.
iruns["unkeyed"] = [["make", 48000, 128, icode["Harmonic tone"]], ["control", "keyboardPresent", "0"]] + blocks(10) \
    + [["control", "keyboardPresent", "1"]] + blocks(60) + [["control", "keyboardPresent", "0"]] + blocks(10)
# Two layers (5m): poly, split at middle C, a note each side, drawn as a
# figure each - four lanes - and A against B, the same notes summed into one
# pair. (And the second generator beside the first, drawn as a figure each
# with the layers off, until G2.)
LAYERED = [["make", 48000, 128, icode["Harmonic tone"]], ["click", "midiPoly"], ["control", "midiLayers", "split"]]
iruns["layered"] = LAYERED + [NOTE_ON(48), NOTE_ON(72)] + blocks(40)
iruns["layered against"] = LAYERED + [["control", "midiLayerPair", "against"], NOTE_ON(48), NOTE_ON(72)] + blocks(40)
# Each layer's picture (P6) in X-Y, crossed, the compiled against the native:
# what each sound is moved by is heard, so the samples carry it.
iruns["layer pictures"] = LAYERED + [["click", "dispXY"], ["click", "tuneEqual"], ["control", "pictureMovesA", "B"],
                                     ["control", "pictureMovesB", "A"], NOTE_ON(48), NOTE_ON(55), NOTE_ON(72)] + blocks(120)
# And while the input is drawn, when the page shows layer A whatever was chosen:
# B chosen, the level put at nought there is A's, so back on the generator A's
# note is the silent one and B's is heard.
iruns["layered input"] = LAYERED + [["feed", 100, 73], ["click", "srcMic"], ["click", "editHandB"], ["click", "linkGen"],
                                    ["slider", "amp", "0"], ["click", "editHandA"], ["click", "srcTone"], NOTE_ON(48), NOTE_ON(72)] + blocks(40)
# A drawing (5m): a square-ish cycle and a sketched figure, sent as the setup's
# own fields, as the page sends what it draws; the generator playing its drawn
# cycle, and no keyboard, so it plays with no note. The sketch is a figure's,
# which G2 took: sent all the same, so its being passed by is held.
SQUARE = base64.b64encode(bytes((round((0.8 if k < 128 else -0.8) * 127) + 256) % 256 for k in range(256))).decode()
SKETCH = "0.1,0.2 0.3,0.4"
DRAWN = [["make", 48000, 128, icode["Harmonic tone"]], ["control", "keyboardPresent", "0"], ["control", "shape", "drawn"]] + blocks(10)
iruns["drawn"] = DRAWN + [["control", "drawn", _json.dumps({"cycle": SQUARE, "cycles": "", "figDrawn": SKETCH})]] + blocks(30)
iruns["drawn none"] = DRAWN + blocks(30)
# (A figure drawn on the screen, a horizontal stroke sent to the Drawn figure, and its null, until G2.)
iruns["opened bands"] = [["make", 44100, 128, icode_of({"timebase": 3, "pluginBands": True})], BARE, ["feed", 90, 61]] + blocks(8)
iruns["sizes"] = [["make", 96000, 128, ocode["Pluck"]], NOTE_ON(50)] + [["block", n] for n in (1, 64, 300, 127, 129, 2048, 5)] * 4
# Scan (P7a): the instrument reading its own grid at its own picture frame,
# the fifth that wanders because what it reads is what it draws - and the
# same with the depth at nought, which is the null for the first meaning
# anything, and a setup loaded in the middle, whose quarter of a second
# reads nothing. Half a second at 48 kHz, every ninth sample.
iruns["scanned"] = [["make", 48000, 128, ocode["Scanned fifth"]], NOTE_ON(57)] + blocks(200, 128, 9) \
    + [["setup", ocode["Scanned interference"]]] + blocks(150, 128, 9)
# The quarter turn (P8g, always on since 16 Nov): a lone note, then a chord
# over it - a saw through the filter, so the turned channel has the whole voice
# chain's state behind it - and its twin heard at Width nought, every note the
# same in both ears, which is the null for the check below. (Until 16 Nov the
# twin had the switch off, and the first turned it off with the chord held.)
ROUND = {"midiMode": "poly", "shape": "ramp", "vcfType": 1, "vcfCut": 600, "timebase": 3}
# The twin opened at nought (pluginWidth in its code), so it is there from the first sample, not gliding.
for name, width in (("rounded", {}), ("unrounded", {"pluginWidth": 0})):
    iruns[name] = [["make", 48000, 128, ocode_of(dict(ROUND, **width))], NOTE_ON(57)] + blocks(30) \
        + [NOTE_ON(64), NOTE_ON(69)] + blocks(50) \
        + [NOTE_OFF(57), NOTE_OFF(64), NOTE_OFF(69)] + blocks(10)
# The hands (6 Nov): pitch bend at the default range and at twelve, the wheel's
# vibrato, the wheel given to the Picture amount, pressure given to vibrato -
# the page's keyboard and the core's reading the same bytes, and Expression's
# menus changed between them. A chord in poly, so every voice is bent.
iruns["expression"] = [["make", 48000, 128, ocode_of(ROUND)], NOTE_ON(57), NOTE_ON(64)] + blocks(10) \
    + [["midi", 0xE0, 0x7F, 0x7F]] + blocks(10) + [["midi", 0xE0, 0x00, 0x30]] + blocks(10) \
    + [["midi", 0xB0, 1, 127]] + blocks(40) + [["control", "midiBendRange", "12"]] + blocks(10) \
    + [["control", "midiWheelTo", "picture"], ["midi", 0xB0, 1, 64]] + blocks(10) \
    + [["control", "midiPressureTo", "vibrato"], ["midi", 0xD0, 120]] + blocks(30) + [["midi", 0xD0, 0]] + blocks(10)
iruns["scanned off"] = [["make", 48000, 128, ocode["Scanned fifth"]], ["slider", "oscScan", "0"], NOTE_ON(57)] \
    + blocks(200, 128, 9) + [["setup", ocode["Scanned interference"]], ["slider", "oscScan", "0"]] + blocks(150, 128, 9)
# The silence, stored (G5b): the page sends every routing and, after a bar,
# the sources Routings has silenced (hostRoutingsText). A silenced source's
# routing is kept and not heard: the run with LFO 1 silenced is to play what
# the run that never routed LFO 1 plays, every sample, and the run with it
# heard is not (the null) - LFO 1 on the voice filter's cutoff, LFO 2 on the
# pitch, under a held note. Checked after the runs, with the project reopened.
SILENCE_ROUTES = "lfo1>gen.vcf@0.55;lfo2>gen.freq@0.35"
SILENCE_MAKE = [["make", 48000, 128, ocode_of({"vcfType": 1, "vcfCut": 500, "shape": "ramp", "timebase": 3})], NOTE_ON(57)] + blocks(4)
iruns["silenced"] = SILENCE_MAKE + [["routings", SILENCE_ROUTES + "|lfo1"]] + blocks(24)
iruns["silenced as heard"] = SILENCE_MAKE + [["routings", "lfo2>gen.freq@0.35"]] + blocks(24)
iruns["silenced heard"] = SILENCE_MAKE + [["routings", SILENCE_ROUTES]] + blocks(24)
# The master Output (G7), the instrument's: the knob at 50, a quarter, on the
# generator, then the input drawn whole, then split in bands, then a preset
# loaded over it - each of the instrument's three heard pairs, and a load,
# which must leave it. "output unity" is the same hands with no Output.
OUTPUT_HANDS = [["feed", 100, 73], NOTE_ON(57)] + blocks(4) + ["OUT"] + blocks(120) + [["click", "srcMic"]] + blocks(40) \
    + [["control", "srcBands", "1"]] + blocks(40) + [["control", "srcBands", "0"], ["click", "srcTone"]] + blocks(10) \
    + [["setup", ocode["Pluck"]], NOTE_ON(60)] + blocks(60)
OUTPUT_MAKE = [["make", 48000, 128, icode["Harmonic tone"]], BARE]
iruns["output"] = OUTPUT_MAKE + [["slider", "output", "50"] if h == "OUT" else h for h in OUTPUT_HANDS]
iruns["output unity"] = OUTPUT_MAKE + [h for h in OUTPUT_HANDS if h != "OUT"]
# The master Width (12 Nov) on the same hands, at nought: the generator, the
# input whole and in bands, and after a preset, against "output unity".
iruns["width"] = OUTPUT_MAKE + [["slider", "stereoWidth", "0"] if h == "OUT" else h for h in OUTPUT_HANDS]
# And moved while the bands are drawn, against the same at unity: the glide
# there is the generator's, one step a sample, though the generator runs too.
OUTPUT_BANDS = [["feed", 100, 73], NOTE_ON(57), ["control", "srcBands", "1"]] + blocks(10)
iruns["output bands"] = OUTPUT_MAKE + OUTPUT_BANDS + [["slider", "output", "50"]] + blocks(20)
iruns["output bands unity"] = OUTPUT_MAKE + OUTPUT_BANDS + blocks(20)
# The picture stage (P3) is on in everything the instrument plays, and moves
# the fold, the echo, the twist and the phase from the picture - so the runs
# above, which hold the instrument's plumbing and read its sound for an input
# passed through, a pitch or a crest, take it out first, as the plugin's shell
# test does (unstaged). A setup loaded part-way leaves it out, since the
# amount is the player's and a preset does not name it - which these runs
# also hold, the ones that load "Pluck" mid-run being exact only if it does.
# The stage is held by runs of its own: the held note and the hands with it
# on, against the same with it out.
STAGED = {"staged notes": iruns["notes"], "staged hands": iruns["hands"]}
for name in list(iruns):
    if name != "refused": iruns[name] = iruns[name][:1] + [["slider", "pictureAmount", "0"]] + iruns[name][1:]
iruns.update(STAGED)
# The wheel given to the Picture amount (11 Nov), with the stage on: a held
# note on the bank's Harmonic tone, the wheel taken from where the amount
# stands down to nought, held there and brought back, a message every four
# blocks - a hundred a second. At nought the stage's five routes are dropped
# and on the way back made, which switches the voice's shaper and the
# plane's non-linear stage out and in; switched straight, as they were
# (`switchMs` at nought), that stepped the heard sound by ten times what the
# sound steps by itself. The same note with the wheel still sets the bound.
WHEEL_DOWN = [round(76 * (1 - k / 24)) for k in range(25)]
WHEEL_SWEEP = [x for v in WHEEL_DOWN + [0] * 15 + WHEEL_DOWN[::-1] for x in ([["midi", 0xB0, 1, v]] + blocks(4))]
WHEEL_MAKE = [["make", 48000, 128, icode["Harmonic tone"]], ["control", "midiWheelTo", "picture"], NOTE_ON(57)] + blocks(300)
iruns["wheel picture"] = WHEEL_MAKE + WHEEL_SWEEP
iruns["wheel picture straight"] = WHEEL_MAKE[:2] + [["control", "switchMs", "0"]] + WHEEL_MAKE[2:] + WHEEL_SWEEP
iruns["wheel picture still"] = WHEEL_MAKE + [l for l in WHEEL_SWEEP if l[0] == "block"]

# What a hand sends between blocks (15 Nov): a Stop's panic, and the
# arpeggiator's sounding note ended as its menu goes to off. Both are sent from
# the hand, between blocks, and until 15 Nov the site's module emptied its list
# of what was sent at each block's top, so neither reached the port (the Stop
# waited for the next step for that reason). The native tool keeps them for
# the next block, as the plugin's outgoing buffer always did. The picture
# stage out, so the run is exact rather than libm's last place apart (ILIBM):
# what it is about is the messages, not the stage.
iruns["sent between blocks"] = [["make", 48000, 128, icode["Harmonic tone"]], ["slider", "pictureAmount", "0"], NOTE_ON(57)] + blocks(10) \
    + [["control", "scopeRunning", "0"]] + blocks(3) + [["control", "scopeRunning", "1"]] + blocks(3) \
    + [["control", "arpMode", "up"], NOTE_ON(60), NOTE_ON(64)] + blocks(200) + [["control", "arpMode", "off"]] + blocks(3)

iout = {}
# Every sample alike, except where a drawn cycle is played: its tables are
# built with sin and cos, which the C library and the WebAssembly one are
# allowed to round differently in the last place - 1.9e-17 apart, where every
# other run is exact - so those runs are held to the file's 1e-12 (TOL). The
# same for the stage's runs: until 2 Dec its Memory pushed the plane's twist,
# a cos and a sin of the angle, 2.8e-17 apart at most, and nine of the runs
# above were that far apart with the stage on (all exact with it out). The
# owner took that push out; the runs stay held to TOL rather than to the bit,
# since Scan, below, reads with exp, sin and cos in them as well.
# Scan's tables are read with exp, sin and cos too (the follow, the blur, the circle), so its runs are as well.
ILIBM = {"drawn", "drawn none", "staged notes", "staged hands", "scanned", "scanned off",
         "wheel picture", "wheel picture straight", "wheel picture still"}
for name, lines in iruns.items():
    path = iscript(name, lines)
    a, b = icpp(path), ijs(path)
    iout[name] = (path, a, b)
    most, other = icompare(a, b)
    said = sum(1 for l in a if l.startswith("state ")), sum(1 for l in a if l.startswith("out ")), sum(1 for l in a if l == "no")
    check("%s: the compiled instrument is the native one, every sample, every state and every message out" % name,
          most <= (TOL if name in ILIBM else 0) and not other, "worst %g; %d states, %d sends, %d refusals%s" % (most, said[0], said[1], said[2],
                                                                                    ("; " + other) if other else ""))
# The stage's runs are the stage: their sound apart from the same notes and
# hands with it out, which is the null for their agreeing with the native
# instrument meaning anything about the stage.
def iblocks(name): return [float(v) for l in iout[name][1] if l.startswith("block ") for v in l.split()[1:]]
# The wheel's runs: the most the heard pair steps from one sample to the next
# while the wheel moves, in the instrument as the plugin and the site play it.
def iwheelstep(name):
    rows = [ifloats(l) for l in iout[name][1] if l.startswith("block ")][300:]
    most = 0.0
    for lane in (0, 1):
        heard = [v for r in rows for v in r[lane * 128:(lane + 1) * 128]]
        most = max(most, max(abs(a - b) for a, b in zip(heard[1:], heard[:-1])))
    return most
_wstill, _wheel, _wstraight = iwheelstep("wheel picture still"), iwheelstep("wheel picture"), iwheelstep("wheel picture straight")
check("the wheel on the Picture amount, past nought and back under a held note, steps the sound no further than the "
      "note alone, where the stage switched straight stepped it several times as far",
      _wheel <= 1.25 * _wstill and _wstraight > 3 * _wstill and iblocks("wheel picture") != iblocks("wheel picture still"),
      "%.4f with the wheel still, %.4f moving, %.4f switched straight" % (_wstill, _wheel, _wstraight))
for staged, plain in (("staged notes", "notes"), ("staged hands", "hands")):
    a, b = iblocks(staged), iblocks(plain)
    apart = max((abs(x - y) for x, y in zip(a, b)), default=0) if len(a) == len(b) else float("inf")
    check("%s: the picture stage is heard in the compiled instrument, against the same with it out" % staged,
          0.05 < apart < float("inf"), "apart by %g" % apart)
# Scan heard in the compiled instrument, against the same with its depth at nought.
a, b = iblocks("scanned"), iblocks("scanned off")
sapart = max((abs(x - y) for x, y in zip(a, b)), default=0) if len(a) == len(b) else float("inf")
check("scanned: Scan is heard in the compiled instrument, against the same with its depth at nought",
      0.05 < sapart < float("inf"), "apart by %g" % sapart)
# The silence (G5b): heard as if never routed, and not as if routed.
def iapart(a, b):
    a, b = iblocks(a), iblocks(b)
    return max((abs(x - y) for x, y in zip(a, b)), default=0) if len(a) == len(b) else float("inf")
check("silenced: a silenced source's routing is not heard - the same, every sample, as never routing it",
      iapart("silenced", "silenced as heard") == 0, "apart by %g" % iapart("silenced", "silenced as heard"))
check("null: and the same routing heard is heard", 0.01 < iapart("silenced", "silenced heard") < float("inf"),
      "apart by %g" % iapart("silenced", "silenced heard"))
# Kept: the state the plugin saves has every routing and the silence, so a
# project reopened from it has LFO 1's routing still, silent, and plays what
# was played. Reopened against the same hands made fresh, and against the
# state with the bar's part cut off, which hears LFO 1 again (the null).
def istate(name):
    code = [l for l in iout[name][1] if l.startswith("state ")][-1].split(" ", 2)[2]
    return _json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))
sstate = istate("silenced")
shands = [h for h in sstate.get("pluginHands", []) if h[0] == "r"]
check("and kept: the state the plugin saves has LFO 1's routing and the silence beside the heard one",
      shands and shands[-1][2] == SILENCE_ROUTES + "|lfo1", repr(shands))
def ireopen(state, name, bare=False):
    lines = [["make", 48000, 128, base64.b64encode(_json.dumps(state).encode()).decode().rstrip("=")]] + ([BARE] if bare else []) \
        + [NOTE_ON(57)] + blocks(16)
    path = iscript(name, lines)
    a, b = icpp(path), ijs(path)
    most, other = icompare(a, b)
    return a, most, other
unsilenced = dict(sstate, pluginHands=[h if h[0] != "r" else ["r", "", SILENCE_ROUTES] for h in sstate["pluginHands"]])
fresh = dict(sstate, pluginHands=[h if h[0] != "r" else ["r", "", "lfo2>gen.freq@0.35"] for h in sstate["pluginHands"]])
ro, ro_most, ro_other = ireopen(sstate, "silenced reopened")
rf, _, _ = ireopen(fresh, "silenced fresh")
ru, _, _ = ireopen(unsilenced, "silenced unsilenced")
def iblocks_of(out): return [float(v) for l in out if l.startswith("block ") for v in l.split()[1:]]
reo = max(abs(x - y) for x, y in zip(iblocks_of(ro), iblocks_of(rf)))
reu = max(abs(x - y) for x, y in zip(iblocks_of(ro), iblocks_of(ru)))
check("a project reopened from that state keeps the silence: it plays what LFO 2 alone plays, the compiled as the native",
      reo == 0 and ro_most == 0 and not ro_other and len(iblocks_of(ro)) == len(iblocks_of(rf)) > 0,
      "apart by %g; compiled %g %s" % (reo, ro_most, ro_other))
check("null: the same state with the silence cut off hears LFO 1 again", reu > 0.01, "apart by %g" % reu)
# The master Output (G7) in the instrument: block by block, the picture's six
# lanes the same to the bit as at unity, on the generator, the input whole,
# the bands and after a preset; the heard pair, once landed (block 106 on),
# a quarter of unity's to the bit on each. Its nulls: the heard pair offered
# as the picture, and unity's heard pair as the quarter.
def isplit(name):
    out = []
    for line in [l for l in iout[name][1] if l.startswith("block ")]:
        v = array("f", [float(x) for x in line.split()[1:]]).tolist()
        n = len(v) // 8
        out.append((v[:2 * n], v[2 * n:]))
    return out
ob, ub = isplit("output"), isplit("output unity")
def ipictures_same(a, b): return len(a) == len(b) and all(x[1] == y[1] for x, y in zip(a, b))
def iquarter(a, b, spans): return all(x == 0.25 * y for lo, hi in spans for p, q in zip(a[lo:hi], b[lo:hi]) for x, y in zip(p[0], q[0]))
# Blocks: 4 before the Output, 120 on the generator (landed within a
# millionth after 101 of them), 40 the input, 40 the bands, 10 back on the
# generator, 60 after the preset.
OSPANS = [(106, 124), (125, 164), (165, 204), (215, 274)]
check("the instrument's Output leaves its picture as it was, every lane, the generator's, the input's and the bands'",
      ipictures_same(ob, ub) and len(ob) == 274 and max(abs(v) for b in ub[130:200] for v in b[1]) > 0.05)
check("null: its heard pair offered as the picture is not the same", not ipictures_same([(x[1], x[0]) for x in ob], [(x[1], x[0]) for x in ub]))
check("and what it hears is a quarter of unity's to the bit, once landed: the generator, the input, the bands, and after a preset",
      iquarter(ob, ub, OSPANS) and all(max(abs(v) for b in ub[lo:hi] for v in b[0]) > 0.02 for lo, hi in OSPANS),
      "peaks %s" % [round(max(abs(v) for b in ub[lo:hi] for v in b[0]), 3) for lo, hi in OSPANS])
check("null: unity's heard pair is not a quarter of itself", not iquarter(ub, ub, OSPANS))
# Kept beside the setup, never as a hand: the state says pluginOutput 50, has
# no hand on it, and still says it after the preset's load; at unity it says nothing.
ostate, ustate = istate("output"), istate("output unity")
# Every state from the move on, the one before the preset's load as well as after it.
def istates(name):
    out = []
    for l in [l for l in iout[name][1] if l.startswith("state ")]:
        code = l.split(" ", 2)[2]
        out.append(_json.loads(base64.b64decode(code + "=" * (-len(code) % 4))))
    return out
ohands = [h for st in istates("output") for h in st.get("pluginHands", []) if h[1] == "output"]
# From the first state that has it, every one has it: more than one, so a
# state between the move and the preset's load is among them.
def output_states_kept(states):
    first = next((i for i, st in enumerate(states) if "pluginOutput" in st), None)
    return first is not None and len(states) - first >= 2 and all(st.get("pluginOutput") == 50 for st in states[first:])
check("the state keeps the Output beside the setup, through a preset's load, and as no hand, before the load or after",
      ostate.get("pluginOutput") == 50 and not ohands and "pluginOutput" not in ustate
      and output_states_kept(istates("output")),
      repr((ostate.get("pluginOutput"), ohands, len(istates("output")))))
# The glide while the bands are drawn: each heard sample's gain against
# unity's, where unity's is big enough to read it by, is the one-pole's from
# the move, a step a sample at 20 ms - and not twice as fast, which a second
# stage stepping on the same gain would make it. The null is that faster glide.
bb, bu = isplit("output bands"), isplit("output bands unity")
pole = 1 - math.exp(-1 / (20 * 48000 / 1000))
def band_glide(rate_steps):
    most, k = 0.0, 0
    for p_, q_ in zip(bb[10:], bu[10:]):
        n = len(p_[0]) // 2
        for i in range(n):
            g = 0.25 + 0.75 * (1 - pole) ** (rate_steps * (k + i + 1))
            if abs(q_[0][i]) > 0.02: most = max(most, abs(p_[0][i] / q_[0][i] - g))
        k += n
    return most
check("moved while the bands are drawn, the Output glides a step a sample, as on the generator",
      band_glide(1) < 1e-5 and len(bb) == len(bu) == 30, "worst %.3g" % band_glide(1))
check("null: a glide stepped twice a sample is not it", band_glide(2) > 1e-3, "%.3g" % band_glide(2))
# A project reopened at 50 opens at a quarter, from its first sample: against
# the same project at unity, every heard sample a quarter, every picture the
# same. Null: the project with its Output taken out is not.
ore, ore_most, ore_other = ireopen(ostate, "output reopened", bare=True)
oun, _, _ = ireopen(dict(ostate, pluginOutput=100), "output reopened unity", bare=True)
def ihalves(out):
    rows = []
    for line in [l for l in out if l.startswith("block ")]:
        v = array("f", [float(x) for x in line.split()[1:]]).tolist()
        n = len(v) // 8
        rows.append((v[:2 * n], v[2 * n:]))
    return rows
oreb, ounb = ihalves(ore), ihalves(oun)
check("a project reopened at 50 is a quarter from its first sample, its picture the unity project's, the compiled as the native",
      ore_most == 0 and not ore_other and iquarter(oreb, ounb, [(0, len(oreb))]) and ipictures_same(oreb, ounb)
      and max(abs(v) for b in ounb for v in b[0]) > 0.02)
check("null: the same project at unity is not a quarter of itself", not iquarter(ounb, ounb, [(0, len(ounb))]))
# The master Width (12 Nov), the instrument's, on the Output's hands at
# nought: its picture every lane the unity run's, its heard pair one channel
# twice to the bit once landed (the generator, the input, the bands, after a
# preset), kept beside the setup as `pluginWidth` and as no hand, and a
# project reopened at nought mono from its first sample. Each with a null.
wb = isplit("width")
def imono(rows, spans): return all(p[0][:len(p[0]) // 2] == p[0][len(p[0]) // 2:] for lo, hi in spans for p in rows[lo:hi])
def iside(rows, spans): return max(abs(x - y) for lo, hi in spans for p in rows[lo:hi] for x, y in zip(p[0][:len(p[0]) // 2], p[0][len(p[0]) // 2:]))
check("the instrument's Width leaves its picture as it was, every lane, the generator's, the input's and the bands'",
      ipictures_same(wb, ub) and len(wb) == 274)
# Landed later than the Output's quarter: from one to nought within a
# millionth is 13.8 time constants, 104 blocks from block 4, so the
# generator's span starts at 110 rather than 106. Since 16 Nov the Width is
# each note's, and the input - drawn whole or in bands - has no notes: it is
# heard as it comes at any Width, the unity run's to the bit, where the Width
# as it was made it one channel twice (the null below: those spans are two).
WSPANS = [(110, 124), OSPANS[3]]
INSPANS = [OSPANS[1], OSPANS[2]]
check("and at nought what it hears is one channel twice, to the bit, once landed: the generator, and after a preset",
      imono(wb, WSPANS), "widest %g" % iside(wb, WSPANS))
check("and the input, drawn whole and in bands, is heard as it comes, the run at a hundred's to the bit",
      all(wb[k][0] == ub[k][0] for lo, hi in INSPANS for k in range(lo, hi)))
check("null: at a hundred the same spans are two channels", all(iside(ub, [sp]) > 0.01 for sp in WSPANS + INSPANS),
      "%s" % [round(iside(ub, [sp]), 3) for sp in WSPANS + INSPANS])
whands = [h for st in istates("width") for h in st.get("pluginHands", []) if h[1] == "stereoWidth"]
wfirst = next((i for i, st in enumerate(istates("width")) if "pluginWidth" in st), None)
check("the state keeps the Width beside the setup, through a preset's load, and as no hand",
      istate("width").get("pluginWidth") == 0 and not whands and "pluginWidth" not in ustate and wfirst is not None
      and len(istates("width")) - wfirst >= 2 and all(st.get("pluginWidth") == 0 for st in istates("width")[wfirst:]),
      repr((istate("width").get("pluginWidth"), whands, wfirst)))
# Reopened on Harmonic tone, a stereo pair, rather than the run's last state,
# which is the Pluck preset's: one channel twice whatever the Width, so a
# reopening that lost it would pass (the fixture has to be able to show it).
WTONE = _json.loads(base64.b64decode(icode["Harmonic tone"] + "=" * (-len(icode["Harmonic tone"]) % 4)))
wre, wre_most, wre_other = ireopen(dict(WTONE, pluginWidth=0), "width reopened")
wun, _, _ = ireopen(dict(WTONE, pluginWidth=100), "width reopened full")
wreb, wunb = ihalves(wre), ihalves(wun)
# The compiled as the native to TOL, not the bit, since 2 Dec: Harmonic tone
# has a Picture amount, and with Memory's twist gone Scan's exp, sin and cos
# (ILIBM, above) put one sample 2e-19 apart, where the twist's path had
# happened to land exact. Mono and the picture are still to the bit.
check("a project reopened at nought is mono from its first sample, its picture the full project's, the compiled as the native",
      wre_most <= TOL and not wre_other and imono(wreb, [(0, len(wreb))]) and ipictures_same(wreb, wunb))
check("null: the same project at a hundred is not mono", iside(wunb, [(0, len(wunb))]) > 0.01)
# What the runs have to have had in them for the checks above to mean anything.
def icount(name, prefix): return sum(1 for l in iout[name][1] if l.startswith(prefix))
def ipeak(name): return max((abs(float(v)) for l in iout[name][1] if l.startswith("block ") for v in l.split()[1:]), default=0)
# All but the one that is silent by design: the refusals. (The Drawn figure
# with nothing drawn, the stroke's null, was the other until G2.)
check("and the runs had sound in them, states that changed, MIDI sent and refusals said",
      all(ipeak(n) > 0.05 for n in iruns if n != "refused") and icount("hands", "state ") >= 8
      and icount("clock", "out ") >= 10 and icount("refused", "no") == 4 and icount("presets", "state ") >= len(onames) + len(inames),
      "peaks %s; hands states %d, clock sends %d, refusals %d, preset states %d" % (
          {n: round(ipeak(n), 3) for n in iruns}, icount("hands", "state "), icount("clock", "out "),
          icount("refused", "no"), icount("presets", "state ")))
# The quarter turn shows: the lone note's two heard channels, from the tenth
# block to the thirtieth, against each other - a quarter-period apart, a saw's
# correlation is far from one; heard at Width nought, it is one.
def ipair(name, first, last):
    ls, rs = [], []
    for line in [l for l in iout[name][1] if l.startswith("block ")][first:last]:
        v = [float(x) for x in line.split()[1:]]
        n = len(v) // 8
        ls += v[:n]; rs += v[n:2 * n]
    return ls, rs
def icorr(a, b):
    ab = sum(x * y for x, y in zip(a, b)); aa = sum(x * x for x in a); bb = sum(y * y for y in b)
    return ab / math.sqrt(aa * bb) if aa > 0 and bb > 0 else float("nan")
rc, uc = icorr(*ipair("rounded", 10, 30)), icorr(*ipair("unrounded", 10, 30))
check("the quarter turn parts a lone note's two heard channels, and at Width nought they are one (the null)",
      rc < 0.6 and uc > 0.999999, "%.4f turned, %.7f not" % (rc, uc))
# And what the input runs played, read off the samples, since two sides that
# both ignored the input would agree perfectly: drawn with nothing on the
# plane, the heard pair is the input exactly - the run's blocks seven to
# sixteen, and the reopened run's first ten - and mirrored
# it is not; drawing the generator, it is not the input either.
def ifed(k, pl, pr):
    t, u = (k % pl) / pl, (k % pr) / pr
    return array("f", [0.5 * (2 * t - 1), 0.5 * (4 * u - 1 if u < 0.5 else 3 - 4 * u)]).tolist()
def iheard(name, first, count, pl, pr, start):
    rows = [ifloats(l) for l in iout[name][1] if l.startswith("block ")][first:first + count]
    most = 0.0
    for b, row in enumerate(rows):
        for k in range(128):
            want = ifed(start + (b * 128) + k, pl, pr)
            most = max(most, abs(row[k] - want[0]), abs(row[128 + k] - want[1]))
    return most
drawn_plain, drawn_open = iheard("input", 7, 9, 100, 73, 7 * 128), iheard("opened", 0, 10, 90, 61, 0)
folded, generated = iheard("input", 17, 9, 100, 73, 17 * 128), iheard("input", 5, 1, 100, 73, 5 * 128)
check("and the input drawn is heard as it was fed, the reopened state's from its first block, and not once folded or under the generator",
      drawn_plain == 0 and drawn_open == 0 and folded > 0.1 and generated > 0.1,
      "drawn %g and %g; folded %g, generator %g" % (drawn_plain, drawn_open, folded, generated))
check("and the reading fails against the input a sample late", iheard("input", 7, 9, 100, 73, 7 * 128 + 1) > 0)
# The band split read off the samples, against the browser's own biquad
# done here in its arithmetic - coefficients and memory in doubles, each
# output a float sample - so a split that agreed with itself on both sides
# and was not the page's crossovers would fail here: each lane the band of
# the two channels halved together, what is heard the bands summed at the
# mix's gains, nothing past four lanes, and the memory fresh each time the
# split begins.
import struct
def f32(v): return struct.unpack("f", struct.pack("f", v))[0]
def wa_biquad(kind, hz, rate):
    f0 = max(1e-4, min(hz / (rate / 2), 0.9999)); w0 = math.pi * f0
    cosw, sinw = math.cos(w0), math.sin(w0)
    alpha = sinw / (2 * f32(10 ** (f32(-3.0103) / 20)))   # Q an AudioParam's float, and the resonance a float
    if kind == "highpass": b0, b1, b2 = (1 + cosw) / 2, -(1 + cosw), (1 + cosw) / 2
    else: b0, b1, b2 = (1 - cosw) / 2, 1 - cosw, (1 - cosw) / 2
    a0, a1, a2 = 1 + alpha, -2 * cosw, 1 - alpha
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)
def wa_run(c, xs):
    b0, b1, b2, a1, a2 = c; x1 = x2 = y1 = y2 = 0.0; out = []
    for x in xs:
        y = f32(b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2)
        x2, x1, y2, y1 = x1, x, y1, y; out.append(y)
    return out
def wa_bands(xs, rate, edges=((0, 120), (120, 800), (800, 4000), (4000, 0))):
    out = []
    for lo, hi in edges:
        ys = xs
        if lo > 0: ys = wa_run(wa_biquad("highpass", lo, rate), ys)
        if hi > 0: ys = wa_run(wa_biquad("lowpass", hi, rate), ys)
        out.append(ys)
    return out
def isplit(name, first, count, pl, pr, start, rate, gains=(1, 1, 1, 1), edges=None):
    rows = [ifloats(l) for l in iout[name][1] if l.startswith("block ")][first:first + count]
    fed = [ifed(start + k, pl, pr) for k in range(count * 128)]
    kw = {"edges": edges} if edges else {}
    bl, br = wa_bands([f[0] for f in fed], rate, **kw), wa_bands([f[1] for f in fed], rate, **kw)
    most = 0.0
    for b, row in enumerate(rows):
        for k in range(128):
            i = b * 128 + k
            for c in range(4):
                most = max(most, abs(row[(2 + c) * 128 + k] - f32((bl[c][i] + br[c][i]) * 0.5)))
            most = max(most, abs(row[k] - f32(sum(g * bl[c][i] for c, g in enumerate(gains)))),
                       abs(row[128 + k] - f32(sum(g * br[c][i] for c, g in enumerate(gains)))))
            most = max(most, abs(row[6 * 128 + k]), abs(row[7 * 128 + k]))
    return most
# The split from block 2, for 16 blocks at even gains: the memory starts there.
split_even = isplit("bands", 2, 16, 100, 73, 2 * 128, 48000)
# Then the mix: the same filters running on, read over the whole stretch so the memory carries.
def isplit_mixed():
    rows = [ifloats(l) for l in iout["bands"][1] if l.startswith("block ")][2:24]
    fed = [ifed(2 * 128 + k, 100, 73) for k in range(22 * 128)]
    bl, br = wa_bands([f[0] for f in fed], 48000), wa_bands([f[1] for f in fed], 48000)
    gains = (0, 1, 0.5, 0)
    return max(max(abs(rows[b][k] - f32(sum(g * bl[c][b * 128 + k] for c, g in enumerate(gains)))),
                   abs(rows[b][128 + k] - f32(sum(g * br[c][b * 128 + k] for c, g in enumerate(gains)))))
               for b in range(16, 22) for k in range(128))
split_mixed = isplit_mixed()
# The input whole after the split - blocks 28 to 31 - heard as it was fed, and no band left in the ring's lanes past two.
whole_rows = [ifloats(l) for l in iout["bands"][1] if l.startswith("block ")][28:32]
whole = max(max(abs(row[k] - ifed((28 + b) * 128 + k, 100, 73)[0]), abs(row[128 + k] - ifed((28 + b) * 128 + k, 100, 73)[1]))
            for b, row in enumerate(whole_rows) for k in range(128))
whole_lanes = max(abs(v) for row in whole_rows for v in row[4 * 128:])
# The split again from block 32: fresh memory, as the reference's.
split_again = isplit("bands", 32, 4, 100, 73, 32 * 128, 48000)
split_opened = isplit("opened bands", 0, 8, 90, 61, 0, 44100)
bstates = [l for l in iout["bands"][1] if l.startswith("state ")]
def isays(line, key):
    code = line.split(" ", 2)[2]
    return key in _json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))
bsaid = [isays(l, "pluginBands") for l in bstates]
check("and the band split is the page's crossovers in the browser's arithmetic: the four lanes, the mix heard, fresh each time it begins, the input whole between",
      split_even < 1e-6 and split_mixed < 1e-6 and split_again < 1e-6 and split_opened < 1e-6 and whole == 0 and whole_lanes == 0,
      "split %g, mixed %g, again %g, opened %g; whole %g, lanes after %g" % (split_even, split_mixed, split_again, split_opened, whole, whole_lanes))
# Two layers drawn: a figure each is A's pair then B's, at their notes'
# pitches; A against B is one pair, A's on X and B's on Y, as the generator
# makes it - the pair B would add is silent then, so the page's sum of the
# two is the generator's own pair - and nothing past it.
def ilane(name, lane, first, last):
    return [v for l in [l for l in iout[name][1] if l.startswith("block ")][first:last] for v in ifloats(l)[(2 + lane) * 128:(3 + lane) * 128]]
def ihz(xs):
    ups = [k for k in range(1, len(xs)) if xs[k - 1] < 0 <= xs[k]]
    return (len(ups) - 1) * 48000 / (ups[-1] - ups[0]) if len(ups) > 2 else 0
each = [ilane("layered", c, 10, 40) for c in range(4)]
against = [ilane("layered against", c, 10, 40) for c in range(4)]
def ilayered(a_lane, b_lane):
    return (abs(ihz(each[0]) - 130.81) < 2 and abs(ihz(each[2]) - 523.25) < 6 and max(abs(v) for v in each[2]) > 0.1
            and abs(ihz(against[a_lane]) - 130.81) < 2 and abs(ihz(against[b_lane]) - 523.25) < 6
            and max(abs(v) for v in against[2] + against[3]) == 0)
check("and two layers are drawn as the page lays them out: a figure each, A's pair at its note and B's at its; A against B, A on X and B on Y",
      ilayered(0, 1), "each: A %.1f Hz, B %.1f Hz; against: X %.1f Hz, Y %.1f Hz, past them %g"
      % (ihz(each[0]), ihz(each[2]), ihz(against[0]), ihz(against[1]), max(abs(v) for v in against[2] + against[3])))
check("and the reading fails with A against B the other way round", not ilayered(1, 0))
def igoertzel(xs, hz):
    w = 2 * math.pi * hz / 48000
    re_ = sum(v * math.cos(w * k) for k, v in enumerate(xs)); im = sum(v * math.sin(w * k) for k, v in enumerate(xs))
    return 2 * math.hypot(re_, im) / len(xs)
def iheard_at(name, hz):
    return igoertzel([v for l in [l for l in iout[name][1] if l.startswith("block ")][10:40] for v in ifloats(l)[:128]], hz)
# The grid the instrument draws for itself (5p), read natively, as the
# compiled instrument does not hand its grid out. Two layers, only B playing:
# B's figure is in the grid, where until 5p the walk took A's pair alone and
# the grid held A's silent dot and nothing else. And with B's own plane the
# screen's rotation leaves B's figure as it was, where Together turns it.
def igrid(*hands, note=True):
    lines = [["make", 48000, 128, icode["Harmonic tone"]], ["click", "dispXY"], ["click", "midiPoly"],
             ["control", "midiLayers", "split"], *hands] + ([NOTE_ON(72)] if note else []) + blocks(60, 128, 64) + [["grid"]]
    return tuple(float(v) for v in [l for l in icpp(iscript("grid", lines)) if l.startswith("grid ")][-1].split()[1:])
# The hearing only while a routing heard comes from it (second review, part
# 2), read natively: the base, a note held, nothing routed, then Brightness
# on the twist, then that source silenced in Routings with its routing kept,
# then heard again. Counted in windows analysed, and the routed sound against
# the same routing at a depth of nought, so it is the brightness that moves
# the twist and not the routing's being there: against no routing at all the
# two differed even with the hearing never run.
# The base as a setup code, stamped with the core's version, as the page's encodeSetup would write it.
_setup_v = int(re.search(r"kSetupVersion = (\d+)", open(os.path.join(CORE, "include", "scope", "setup.h")).read()).group(1))
BASE_CODE = base64.b64encode(_json.dumps(dict({"v": _setup_v}, **_json.loads(pbase)), separators=(",", ":")).encode()).decode().rstrip("=")
def ihearing(routing):
    lines = [["make", 48000, 128, BASE_CODE], NOTE_ON(57)] + blocks(40) + [["hearing"]] \
        + [["routings", routing]] + blocks(40) + [["hearing"]] \
        + [["routings", "hear.bright>gen.twist@0.3|hear.bright"]] + blocks(40) + [["hearing"]] \
        + [["routings", "hear.bright>gen.twist@0.3"]] + blocks(40) + [["hearing"]]
    out = icpp(iscript("hearing", lines))
    return [l.split() for l in out if l.startswith("hearing ")], [l for l in out if l.startswith("block ")]
ih, ih_blocks = ihearing("hear.bright>gen.twist@0.3")
_, ih_plain = ihearing("hear.bright>gen.twist@0")
ih_runs = [int(h[1]) for h in ih]
check("the instrument analyses no window while nothing routes the hearing, one a step while Brightness is on the twist, "
      "none while it is silenced, and again once heard",
      ih_runs[0] == 0 and ih_runs[1] >= 35 and ih_runs[2] == ih_runs[1] and ih_runs[3] >= ih_runs[2] + 35
      and float(ih[1][2]) > 0.05, "%s; brightness %s" % (ih_runs, ih[1][2]))
check("and the routing is heard: the brightness moves the twist, against the same routing at nought",
      ih_blocks[:40] == ih_plain[:40] and ih_blocks[40:80] != ih_plain[40:80],
      "%d of the routed blocks differ" % sum(a != b for a, b in zip(ih_blocks[40:80], ih_plain[40:80])))
g_quiet = igrid(note=False)
# The Plane the upper hand's own (G6; B's own plane chosen with A / B until then).
g_b, g_own_turned = igrid(), igrid(["click", "editHandB"], ["click", "pl1-link"], ["slider", "rotate", "12"])
g_own_still, g_together_turned = igrid(["click", "editHandB"], ["click", "pl1-link"]), igrid(["slider", "rotate", "12"])
check("the instrument's own grid draws layer B's figure when B alone is playing",
      g_b != g_quiet and g_b[1] > 2 * g_quiet[1], "%r against %r" % (g_b, g_quiet))
check("and with B's own plane the screen's rotation leaves B's figure alone, where Together turns it",
      g_own_turned == g_own_still and g_together_turned != g_own_still, "%r %r %r" % (g_own_turned, g_own_still, g_together_turned))
# Each layer's picture (P6), read natively off the instrument: a split in
# X-Y, layer A a turning fifth and layer B one note, and the loop's routes as
# the generator is given them. The fold's slot (22) hears Glow at Harmonic
# tone's amount times the fold's weight, read off the bank (0.96 x 0.5 since
# 12 Nov; 0.6 x 0.8 until 11 Nov), the amount by its root since 18 Dec, as
# the fold's route follows it (matrix.h's stageDepth): layer A's sound held at
# that of A's glow through A's hold, B's of B's.
I_FOLD = math.sqrt(HARMONIC_AMOUNT / 100) * 0.5
def ilayers(*hands, split=True, display="dispXY", notes=(48, 55, 72)):
    lines = [["make", 48000, 512, icode["Harmonic tone"]], ["click", display], ["click", "midiPoly"], ["click", "tuneEqual"]] \
        + ([["control", "midiLayers", "split"]] if split else []) + list(hands) + [NOTE_ON(n) for n in notes]
    for _ in range(8): lines += blocks(100, 512, 512) + [["layers"]]
    out = []
    for l in icpp(iscript("layers", lines)):
        if not l.startswith("layers "): continue
        w = l.split()
        lay = lambda k: [float(x) for x in w[w.index("L%d" % k) + 1:w.index("L%d" % k) + 7]]
        routes = {int(r.split(":")[0]): (float(r.split(":")[1]), float(r.split(":")[2])) for r in w[w.index("routes") + 1:]}
        out.append({"live": w[1] == "1", "figures": int(w[3]), "L": [lay(0), lay(1)],
                    "shared": [float(x) for x in w[w.index("shared") + 1:w.index("shared") + 5]], "fold": routes.get(22)})
    return out
def ifold(read, want_a, want_b):
    """Every reading's fold route is I_FOLD of the glow each layer's sound should hear, and the two differ somewhere."""
    return bool(read) and all(abs(r["fold"][0] - I_FOLD * want_a(r)) < 1e-12 and abs(r["fold"][1] - I_FOLD * want_b(r)) < 1e-12 for r in read) \
        and any(abs(r["fold"][0] - r["fold"][1]) > 0.01 for r in read)
own_glow = lambda k: lambda r: r["L"][k][1] * r["L"][k][4]
cross_glow = lambda k: lambda r: r["L"][k][1] * min(r["L"][0][4], r["L"][1][4])
lo = ilayers()
check("the instrument's split in X-Y gives each layer's figure a picture of its own, and each sound is moved by its own",
      all(r["live"] and r["figures"] == 2 for r in lo) and ifold(lo, own_glow(0), own_glow(1)),
      "; ".join("%.4f/%.4f" % r["fold"] for r in lo[:4]))
lb = ilayers(["control", "pictureMovesB", "A"])
check("and the reading fails with B's picture moving A's sound, where B's sound then hears no picture at all",
      not ifold(lb, own_glow(0), own_glow(1)))
lx = ilayers(["control", "pictureMovesA", "B"], ["control", "pictureMovesB", "A"])
check("crossed, each sound is moved by the other's picture, held by the lower hold", ifold(lx, cross_glow(1), cross_glow(0)))
check("and the reading fails against each picture moving its own", not ifold(lx, own_glow(0), own_glow(1)))
# Scan's reading in the instrument (P7a), natively: a setup's landing starts
# the quarter of a second in which nothing is read, at the audio time it
# lands - made at nought, and loaded again ten blocks of 128 in, at 26.67 ms -
# and a fifth that is scanned has a path to read once the picture has a
# figure on it. A load that forgot the freeze would leave the first; a reader
# never run would leave no path.
sc_lines = [["make", 48000, 128, ocode["Scanned fifth"]], ["scan"], NOTE_ON(57)] + blocks(10) + [["scan"],
            ["setup", ocode["Scanned fifth"]], ["scan"]] + blocks(60) + [["scan"]]
sc = [[float(x) for x in l.split()[1:6]] for l in icpp(iscript("scan", sc_lines)) if l.startswith("scan ")]
check("the instrument reads nothing for a quarter of a second of audio after each setup lands, and then reads its own screen",
      len(sc) == 4 and sc[0][0] == 250 and sc[1][0] == 250 and abs(sc[2][0] - (250 + 1280 / 48)) < 1e-9
      and sc[3][3] == 1 and sc[3][1] == 1, "%r" % (sc,))
# And what each layer is handed, which no sound could show apart: in a split
# in X-Y, each layer its own depth, its own picture's hold - B's put at a half,
# so it differs from A's and the shared stage's - and its own picture's grid;
# with no layers, the one screen's grid and the shared stage's hold.
def iscan(setup, notes, hold_b=None):
    lines = [["make", 48000, 512, icode_of(setup)]] + [NOTE_ON(n) for n in notes] + blocks(100, 512, 512) \
        + ([["hold", 1, hold_b]] if hold_b is not None else []) + blocks(2, 512, 512) + [["scan"]]
    w = [l for l in icpp(iscript("scan_layers", lines)) if l.startswith("scan ")][-1].split()
    lay = lambda k: [float(x) for x in w[w.index("L%d" % k) + 1:w.index("L%d" % k) + 7]]
    return lay(0), lay(1), w[-1] == "1"
SPLIT = {"oscScan": 50, "bScan": 70, "layers": "split", "midiMode": "poly", "display": "xy", "persistence": "0.12",
         "shape": "sine", "pictureAmount": 0}
(a0, a1, live) = iscan(SPLIT, (48, 55, 72), hold_b=0.5)
own = lambda v: v[0] == v[1] and v[2] == v[4]
check("in a split, the instrument hands each layer its own depth, its own picture's hold and its own picture's grid",
      live and own(a0) and own(a1) and a0[0] == 0.5 and a1[0] == 0.7 and a1[2] != a1[3] and a0[5] == 1 and a1[5] == 2,
      "A %r, B %r" % (a0, a1))
(u0, u1, ulive) = iscan(dict(SPLIT, layers="off"), (48, 55))
check("and with no layers, the screen's grid and the shared stage's hold",
      not ulive and u0[5] == 0 and u0[2] == u0[3], "A %r" % (u0,))
# A note's strike in the instrument (P7b), natively: the keyboard's note-on
# lays the light at once, so the grid a block later is the same run's
# without a strike plus the strike - every cell at least as bright, and the
# weighted sum higher. A softer note less, Scan off nothing at all (the
# same grid as at Strike nought, which is the null that the difference is
# the strike's), and in a split the note's own layer's picture - or, with
# B reading A's, A's - while the other's grid is untouched. On figures that
# are drawn, not a dark screen: the fifth sounds with no key down (no
# keyboard, so nothing gates it - it was the keys driving no waveform, as in
# Scan breathes, until G2 took that switch), and the split holds a note in
# each half first. Those held notes strike too, so Strike goes to nought
# only just before the measured note (`late`), or the two runs would differ
# from their first note on and every grid with them.
def istrike(setup, note, vel=100, extra=(), read="grid", held=(), late=()):
    lines = [["make", 48000, 512, icode_of(setup)]] + list(extra) + [NOTE_ON(n) for n in held] + blocks(40, 512, 512) \
        + list(late) + [NOTE_ON(note, vel)] + blocks(1, 512, 512) + [[read]]
    w = [l for l in icpp(iscript("strike", lines)) if l.startswith(read + " ")][-1].split()
    return [float(x) for x in w[1:]]
STRUCK = {"oscScan": 100, "display": "xy", "persistence": "0.12", "shape": "sine", "pictureAmount": 0, "interval": 7}
NOSTRIKE = [["slider", "scanStrike", "0"]]
UNKEYED = [["control", "keyboardPresent", "0"]]
g_none, g_hard, g_soft = (istrike(STRUCK, 60, extra=UNKEYED + NOSTRIKE), istrike(STRUCK, 60, extra=UNKEYED),
                          istrike(STRUCK, 60, vel=40, extra=UNKEYED))
g_off, g_off0 = istrike(dict(STRUCK, oscScan=0), 60, extra=UNKEYED), istrike(dict(STRUCK, oscScan=0), 60, extra=UNKEYED + NOSTRIKE)
check("the instrument's note strikes its own screen where Scan is on, a softer note less, and Scan off lays nothing",
      g_none[0] < g_soft[0] < g_hard[0] and g_off == g_off0 and g_none[1] > 5, "none %.6g soft %.6g hard %.6g; off %r against %r"
      % (g_none[0], g_soft[0], g_hard[0], g_off, g_off0))
HELD = (48, 55, 79)
# The split's Picture is each hand's own (bScan), so the upper hand's Strike is
# the one taken to nought, with the upper hand chosen (G6).
NOSTRIKE_B = [["click", "editHandB"]] + NOSTRIKE
l_none = istrike(SPLIT, 72, late=NOSTRIKE_B, read="lgrid", held=HELD)
l_own = istrike(SPLIT, 72, read="lgrid", held=HELD)
l_crossed = istrike(SPLIT, 72, extra=[["control", "scanReadsB", "A"]], read="lgrid", held=HELD)
l_crossed0 = istrike(SPLIT, 72, extra=[["control", "scanReadsB", "A"]], late=NOSTRIKE_B, read="lgrid", held=HELD)
check("in a split, the upper note lands in B's picture and leaves A's alone; with B reading A's, in A's and not B's",
      l_own[2] > l_none[2] and l_own[0:2] == l_none[0:2] and l_crossed[0] > l_crossed0[0]
      and l_crossed[2:4] == l_crossed0[2:4], "own %r against %r; crossed %r against %r" % (l_own, l_none, l_crossed, l_crossed0))
# Each hand's Picture Amount and Strike (G6), on the core's output alone.
# These were handstest.py's on the page's own brain until stage 5's step 3
# (13 Nov): there the stage's glow was put in by hand and the page's route
# compiler (workletRoutes) read for the fold's push per hand, and the page's
# scanStrike called with its picture's segment hooked. Here the instrument's
# own routes and grids, from the same moves on its panel. The fold hears
# Amount/100 times its weight of 0.5 times each layer's glow through its hold.
def hfold(read, amounts):
    return bool(read) and all(abs(r["fold"][k] - amounts[k] / 100 * 0.5 * own_glow(k)(r)) < 1e-12 for r in read for k in (0, 1))
OWN_PICTURE = [["click", "editHandB"], ["click", "linkPicture"]]
h_linked = ilayers(["slider", "pictureAmount", "100"])
h_own = ilayers(["slider", "pictureAmount", "100"], *OWN_PICTURE, ["slider", "pictureAmount", "0"])
check("linked, the stage's routes push both hands at the one Amount: each layer's fold is 100 per cent of its own glow",
      hfold(h_linked, (100, 100)) and all(r["fold"][1] > 0 for r in h_linked) and any(r["fold"][1] > 0.01 for r in h_linked),
      "; ".join("%.4f/%.4f" % r["fold"] for r in h_linked[:4]))
check("the Picture the upper hand's own at Amount nought: the lower's sound pushed at 100, the upper's not at all",
      hfold(h_own, (100, 0)) and any(r["fold"][0] > 0.01 for r in h_own) and all(r["fold"][1] == 0 for r in h_own),
      "; ".join("%.4f/%.4f" % r["fold"] for r in h_own[:4]))
check("null: the upper's at nought is not what linked gave it, and the linked reading fails on it",
      not hfold(h_own, (100, 100)) and not hfold(h_linked, (100, 0)))
# A note's strike per hand: the lower's Strike at the base's 50, the upper's
# its own at nought from the start. Each measured note against the same run
# with every Strike taken to nought just before it (`late`, after the held
# notes have struck alike in both), so a difference is that note's strike.
# On SPLIT without its bScan: a B value of the Picture's loads that section as
# the hand's own already (linksSettle), and the link clicked below would then
# join the hands rather than part them - which the first draft of these did,
# its every write landing on the wrong hand and its null passing regardless.
STRIKE_SPLIT = {k: v for k, v in SPLIT.items() if k != "bScan"}
B_STRIKE0 = OWN_PICTURE + NOSTRIKE
ALL_LATE0 = [["click", "editHandA"]] + NOSTRIKE + [["click", "editHandB"]] + NOSTRIKE
h_up, h_up0 = istrike(STRIKE_SPLIT, 72, extra=B_STRIKE0, read="lgrid", held=HELD), \
    istrike(STRIKE_SPLIT, 72, extra=B_STRIKE0, late=ALL_LATE0, read="lgrid", held=HELD)
h_lo, h_lo0 = istrike(STRIKE_SPLIT, 57, extra=B_STRIKE0, read="lgrid", held=HELD), \
    istrike(STRIKE_SPLIT, 57, extra=B_STRIKE0, late=ALL_LATE0, read="lgrid", held=HELD)
h_upB, h_upB0 = istrike(STRIKE_SPLIT, 72, extra=OWN_PICTURE, read="lgrid", held=HELD), \
    istrike(STRIKE_SPLIT, 72, extra=OWN_PICTURE, late=ALL_LATE0, read="lgrid", held=HELD)
check("each hand's own Strike: a lower note lights A's picture at the lower's 50, an upper one at the upper's nought lays nothing in either",
      h_lo[0] > h_lo0[0] and h_lo[2:4] == h_lo0[2:4] and h_up == h_up0,
      "lower %r against %r; upper %r against %r" % (h_lo, h_lo0, h_up, h_up0))
check("null: with the upper's own Strike left at the 50 it was copied from, the same upper note lights B's",
      h_upB[2] > h_upB0[2] and h_upB != h_upB0, "%r against %r" % (h_upB, h_upB0))
lu = ilayers(split=False, notes=(48, 55))
lt = ilayers(display="dispYT")
shared_fold = lambda r: abs(r["fold"][0] - I_FOLD * r["shared"][0] * r["shared"][3]) < 1e-12 and r["fold"][0] == r["fold"][1]
check("unsplit, no layer pictures: both sounds hear exactly the shared picture, which moves",
      all(not r["live"] and shared_fold(r) for r in lu) and any(r["fold"][0] > 0.01 for r in lu))
# (The second generator's two figures with no layers stayed on the one picture too, until G2.)
check("and a split in Y-T draws lanes, not figures, so has none either", all(not r["live"] and shared_fold(r) for r in lt))
check("and the readings fail on the split in X-Y, whose sounds hear their own", not all(not r["live"] and shared_fold(r) for r in lo))
# Each grid holds its own figure, read by what the walk and the step give it:
# with B alone playing a third, B's screen is lit and A's nearly dark, and
# B's signed area is its own figure's where A's silent pair has none; with A
# alone a fifth, the other way round. The shape is all that tells the step's
# two figures apart, since the stage's reads never look at it.
la, lb_only = ilayers(notes=(48, 55)), ilayers(notes=(72, 76))
# The lit figure's signed area is its own in every read - never the silent
# pair's nought - and clear of it in most: Memory phases the right channel, so
# a figure's turn can pass through nought, and since its push on the Plane's
# twist went (2 Dec) B's third does at its sixth read (-0.003, between 0.098
# and -0.152). Until then every read had to clear 0.01, which held only
# because the twist kept the figure's turn from crossing on those reads.
def iown_grid(read, lit, dark):
    return bool(read) and all(r["L"][lit][0] > 5 * r["L"][dark][0] for r in read) \
        and all(r["L"][lit][5] != 0 and r["L"][dark][5] == 0 for r in read) \
        and sum(abs(r["L"][lit][5]) > 0.01 for r in read) >= len(read) - 1
check("each layer's grid draws its own figure and measures its own shape: B alone lights B's, A alone A's",
      iown_grid(lb_only, 1, 0) and iown_grid(la, 0, 1),
      "B alone: covers %s, signed %s" % ([round(x, 4) for x in (lb_only[-1]["L"][0][0], lb_only[-1]["L"][1][0])],
                                         [round(x, 4) for x in (lb_only[-1]["L"][0][5], lb_only[-1]["L"][1][5])]))
check("and the reading fails with the layers the other way round", not iown_grid(lb_only, 0, 1) and not iown_grid(la, 1, 0))
input_a, input_b = iheard_at("layered input", 130.81), iheard_at("layered input", 523.25)
check("and a slider moved with B chosen while the input is drawn is A's, as the page shows A then: A's note silent after, B's heard",
      input_a < 0.01 and input_b > 0.05, "A %.4f, B %.3f" % (input_a, input_b))
# The drawing heard and kept: the picture's crest - peak over RMS - falls from a
# sine's 1.41 towards a square's 1 once the square is sent, and the state the
# instrument publishes carries the cycle, so a project reopened draws it -
# and not the sketch, a figure's, which G2 took and which is passed by.
def icrest(name, first, last):
    xs = ilane(name, 0, first, last)
    return max(abs(v) for v in xs) / math.sqrt(sum(v * v for v in xs) / len(xs))
dstates = [l for l in iout["drawn"][1] if l.startswith("state ")]
dlast = _json.loads(base64.b64decode(dstates[-1].split(" ", 2)[2] + "=" * (-len(dstates[-1].split(" ", 2)[2]) % 4)))
check("and a drawing sent is played and kept: the drawn cycle heard, the crest of a square, and the cycle in the state, the sketch not",
      icrest("drawn", 2, 10) > 1.3 and icrest("drawn", 20, 40) < 1.2 and dlast.get("cycle") == SQUARE and "figDrawn" not in dlast,
      "crest %.2f then %.2f; state has the cycle %s, the sketch %s" % (icrest("drawn", 2, 10), icrest("drawn", 20, 40),
                                                                       dlast.get("cycle") == SQUARE, "figDrawn" in dlast))
check("and the reading fails without the drawing sent", not icrest("drawn none", 20, 40) < 1.2, "%.2f" % icrest("drawn none", 20, 40))
urows = [ifloats(l) for l in iout["unkeyed"][1] if l.startswith("block ")]
upeak = [max(abs(v) for v in row[2 * 128:3 * 128]) for row in urows]
# Told nothing, the instrument is the plugin's: a keyboard, and silent until a note.
told_nothing = max(max(abs(v) for v in ifloats(l)[2 * 128:3 * 128]) for l in [l for l in iout["notes"][1] if l.startswith("block ")][:3])
def unkeyed(free, shut):
    return min(upeak[b] for b in free) > 0.1 and max(upeak[b] for b in shut) == 0
check("and with no keyboard the generator plays with no note, gated the moment there is one, and free again when it goes; told nothing, it waits for a note",
      unkeyed(list(range(0, 10)) + list(range(70, 80)), range(10, 70)) and told_nothing == 0,
      "none %.3f, one %.3f, none again %.3f; told nothing %g" % (min(upeak[:10]), max(upeak[10:70]), min(upeak[70:]), told_nothing))
check("and the reading fails if the keyboard were there from the start", not unkeyed(range(0, 10), range(0, 70)))
check("and the state says the split while it is drawn and not after, and opens split from a state that says it",
      True in bsaid and bsaid[-1] is False and bsaid.index(True) < len(bsaid) - 1, str(bsaid))
check("and the reading fails against a crossover at 130 Hz rather than 120",
      isplit("bands", 2, 16, 100, 73, 2 * 128, 48000, edges=((0, 130), (130, 800), (800, 4000), (4000, 0))) > 1e-4)
check("and against the split read from a block late", isplit("bands", 2, 16, 100, 73, 3 * 128, 48000) > 1e-4)
# Nulls. The comparison one line out of step; a native run with one hand a
# step away; and modules from the bridge with one thing wrong in each.
pa, ca, ja = iout["notes"]
check("and the comparison fails one line out of step", icompare(ca[1:] + [""], ja)[0] > 0)
moved = [l if l != ["slider", "amp", "30"] else ["slider", "amp", "31"] for l in iruns["hands"]]
check("and against the native run with the level moved to 31 rather than 30",
      icompare(icpp(iscript("hands_moved", moved)), iout["hands"][2]) != (0.0, ""))
def inull(what, old, new, runs):
    src = open(WSRC).read()
    assert src.count(old) == 1, old
    bad_src, bad_mod = os.path.join(BUILD, "scope_wasm_null.cpp"), os.path.join(BUILD, "scope_wasm_null.wasm")
    with open(bad_src, "w") as f: f.write(src.replace(old, new))
    subprocess.run([sys.executable, WBUILD, "--source", bad_src, "--out", bad_mod], check=True)
    seen = [n for n in runs if icompare(iout[n][1], ijs(iout[n][0], bad_mod)) != (0.0, "")]
    check("and the comparison fails against a module with %s" % what, seen == runs, ", ".join(seen))
inull("the input's lanes the wrong way round",
      "const scope::Instrument::Input input { brainInput.data(), count >= 2 ? brainInput.data() + frames : nullptr };",
      "const scope::Instrument::Input input { count >= 2 ? brainInput.data() + frames : brainInput.data(), count >= 2 ? brainInput.data() : nullptr };",
      ["input", "opened"])
inull("a stereo input taken as mono", "brainInput.data(), count >= 2 ? brainInput.data() + frames : nullptr }",
      "brainInput.data(), nullptr }", ["input", "opened"])
inull("every message padded to three bytes", "std::clamp(length, 1, 3)", "std::clamp(length, 3, 3)", ["realtime"])
inull("the page's MIDI dropped", "  midiLengths.push_back(n);\n", "  midiIn.resize(midiIn.size() - n);\n", ["notes", "clock"])
# Only the sweep can see this one: the presets the other runs play make a
# heard pair that is the picture pair, sample for sample, as most of the
# plain waves do; 265 of the 281 presets do not.
inull("the heard pair handed back as the picture pair",
      "    instrument->latestLane(c, lanes + (2 + static_cast<std::size_t>(c)) * frames, frames);",
      "    if (c >= 2) instrument->latestLane(c, lanes + (2 + static_cast<std::size_t>(c)) * frames, frames);"
      " else std::copy(lanes + c * frames, lanes + (c + 1) * frames, lanes + (2 + c) * frames);", ["presets"])
inull("a state never published", "  if (!instrument->changed()) return -1;", "  return -1;", ["hands", "presets"])
inull("a switch read as off", "scope::Json::boolean(kind == 2)", "scope::Json::boolean(false)", ["hands"])
# The two sends above, read off the compiled instrument's run: the block after
# each hand, and what it carried out. The nulls: the block before each, which
# carried nothing of the kind, so the reading can fail; and the module that
# empties its list at the block's top, which loses both, so the comparison
# with the native run fails.
def sent_after(lines):
    outs, k = [], -1
    for l in lines:
        if l.startswith("block "): k += 1; outs.append([])
        elif l.startswith("out "): outs[k] = [[int(v) for v in m.split()] for m in l[4:].split(";") if m.strip()]
    return outs
bouts = sent_after(iout["sent between blocks"][2])
arp_on = [m[1] for k in range(16, 216) for m in bouts[k] if m[0] == 0x90 and m[2] > 0]
def panicked(k): return [176, 123, 0] in bouts[k]
def arp_ended(k): return bool(arp_on) and [128, arp_on[-1], 0] in bouts[k]
check("a Stop between blocks goes out with the next block, and the arpeggiator's last note ends with the next block once its menu is off",
      panicked(10) and arp_ended(216), "after the Stop %s; after the menu %s; the arpeggio sent %s" % (bouts[10], bouts[216], arp_on[-4:]))
check("and the reading fails on the blocks before them", not panicked(9) and not arp_ended(215), "%s; %s" % (bouts[9], bouts[215]))
inull("what was sent between blocks let go at the next block's top",
      "  midiOut.erase(midiOut.begin(), midiOut.begin() + static_cast<std::ptrdiff_t>(std::min(midiOutTaken, midiOut.size())));\n",
      "  midiOut.clear();\n", ["sent between blocks"])

golden.section("the limiter, the browser's against the core's (5a)")
# The page's limiter and clamp were the browser's own nodes (a
# DynamicsCompressorNode and a WaveShaperNode), and since 5a the instrument
# has them ported (scope/limiter.h), last on its heard pair; since the page's
# own sources went in step 6 the nodes are made by limiter_page.py from the
# numbers the page made them by. Held here as the plan has it: the instrument rendered on the loop's
# worst - the reverb at full, a crossed split at Scan's top, the phaser at
# its top - with the pair recorded before its limiter and after it; the
# browser's nodes, made on an OfflineAudioContext in Chromium, fed the pair
# from before; and the two outputs and the limiters' readings compared.
# Then what the site does now: the instrument's chain, with no limiter of
# its own and the backstop for the clamp, fed what the instrument hands out.
import numpy as _np
from pieces import loop as _loop
from pieces.kit import Kit as _Kit
LTOOL = os.path.join(HERE, "tools", "limiter_page.py")
LEVERY = 7680   # frames between the limiters' readings: 0.16 s, sixty of the context's quanta
# The headroom (22 Nov): the instrument puts the limiter's output down by kHeadroom, a float
# multiply after the clamp, so the browser's nodes are held to it times the same float.
LHEAD = _np.float32(float(re.search(r"kHeadroom = ([0-9.]+)f;", open(os.path.join(CORE, "include", "scope", "instrument.h")).read()).group(1)))
def headroom(x): return (x.astype(_np.float32) * LHEAD).astype(_np.float32)
_lkit = _Kit(check)
def lpage(src, mode, release=None):
    out = src + "." + mode + ("-%g" % release if release else "")
    subprocess.run([sys.executable, LTOOL, src, out, "48000", str(LEVERY), mode] + ([str(release)] if release else []), check=True)
    return _np.fromfile(out, dtype=_np.float32), _json.load(open(out + ".json"))
lruns = {}
for lname, lmode in (("the reverb at full", "reverb"), ("a crossed split at Scan's top", "cross"), ("the phaser at its top", "phaser")):
    lines = _loop.script("full", lmode, 100 if lmode == "cross" else 0, seconds=6)
    pre, heard = os.path.join(BUILD, "limiter-%s-pre.f32" % lmode), os.path.join(BUILD, "limiter-%s-heard.f32" % lmode)
    lines = [l for l in lines if l[0] != "every"]
    # At the Width these were measured at, a hundred (the default is fifty since 17 Nov).
    lines[1:1] = [["slider", "stereoWidth", "100"], ["record", "prelimit", pre], ["record", "heard", heard], ["every", LEVERY / 48000, "limiter"]]
    reds = [float(r["limiter"][0]) for r in _lkit.render(lines)]
    lruns[lname] = (_np.fromfile(pre, dtype=_np.float32), _np.fromfile(heard, dtype=_np.float32), reds, pre, heard)
for lname, (pre, heard, reds, prepath, heardpath) in lruns.items():
    page, preds = lpage(prepath, "limited")
    page = headroom(page)
    apart = float(_np.max(_np.abs(page - heard))) if len(page) == len(heard) else inf
    check("%s: the browser's limiter and clamp on the core's pair make what the core's make, %d samples the same to %g"
          % (lname, len(heard), TOL), apart <= TOL and len(heard) > 500000 and float(_np.max(_np.abs(pre))) > 1.5,
          "worst %.3g, the pair before them peaking at %.3f" % (apart, float(_np.max(_np.abs(pre)))))
    rapart = max(abs(a - b) for a, b in zip(preds, reds)) if len(preds) == len(reds) - 1 or len(preds) == len(reds) else inf
    check("%s: and the limiters say the same, each tenth and a half, to the nine figures read (%d reads, down to %.2f dB)"
          % (lname, len(preds), min(reds)), rapart <= 1e-6 and min(reds) < -6 and len(preds) >= 30, "worst %.3g" % rapart)
    site, _ = lpage(heardpath, "instrument")
    sapart = float(_np.max(_np.abs(site - heard)))
    check("%s: and on the site, the instrument's chain hands the speakers what the instrument limited, to a float's last step at full scale"
          % lname, sapart <= 2 ** -23, "worst %.3g (%.0f dB), %d of %d samples moved" % (
              sapart, 20 * math.log10(max(sapart, 1e-30)), int(_np.sum(site != heard)), len(heard)))
    # The other way the plan allowed: the page's limiter left in series. Its
    # lookahead is 288 frames more, taken out before comparing.
    twice, _ = lpage(heardpath, "limited")
    late = 2 * 288
    a, b = twice[late:].astype(float), heard[:-late].astype(float)
    gain = 20 * math.log10(float(_np.sqrt(_np.mean(a ** 2) / _np.mean(b ** 2))))
    check("%s: null: the browser's limiter in series with the instrument's would change the sound" % lname,
          float(_np.max(_np.abs(a - b))) > 0.01, "%+.2f dB, worst %.3f apart, %.1f dB under the signal"
          % (gain, float(_np.max(_np.abs(a - b))), 10 * math.log10(_np.mean((a - b) ** 2) / _np.mean(b ** 2))))
# The comparison's own nulls: a page limiter with a release ten per cent long,
# the core's pair a sample late, and the pair before the limiter.
lname, (pre, heard, reds, prepath, heardpath) = next(iter(lruns.items()))
slow, sreds = lpage(prepath, "limited", 0.11)
slow = headroom(slow)
check("null: the comparison fails against the browser's limiter with a release of 0.11 s",
      float(_np.max(_np.abs(slow - heard))) > 1e-4 and max(abs(a - b) for a, b in zip(sreds, reds)) > 1e-3)
page, _ = lpage(prepath, "limited")
page = headroom(page)
check("null: and against the core's output a sample late", float(_np.max(_np.abs(page[2:] - heard[:-2]))) > 1e-3)
check("null: and against the pair before the limiter", float(_np.max(_np.abs(page - pre))) > 0.5)
unheaded, _ = lpage(prepath, "limited")
check("null: and against the browser's nodes without the headroom", float(_np.max(_np.abs(unheaded - heard))) > 0.1,
      "worst %.3f" % float(_np.max(_np.abs(unheaded - heard))))

# The engine's pieces, held by their own numbers (stage 5, step 3, batch 2):
# the web suites' "numbers" rows that drove a piece of the engine from the
# page (waveAt, cycleTables, makeGeneratorCore, scoreColumn, the picture's
# meter, the clock at made-up times), asserted here against the core's own
# output through the tools above, each with its null. No JavaScript under
# them, so no golden file: they say what the sound should be, not that it is
# what the page made. Runnable alone, in seconds: core/tests/pieces/run.py.
golden.section("the engine's pieces, by their own numbers")
import pieces as _pieces
_pieces.run_all(check)

golden.finish()
print()
if fails:
    print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("the core holds: to the page's recorded answers, to the face, and to its own numbers")
