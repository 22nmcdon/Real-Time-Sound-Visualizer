"""Scan String (4 Dec, web/docs/scan-string.md; scope/scanstring.h): a string
between what Scan reads and the wave it becomes, on two knobs - String, how
much it moves, and Pace, how fast and how evenly - the law the owner chose by
ear in round 3, (f) Drift. What would go wrong, and what is checked for it,
each with its null seen red (a copy of the core with one thing changed, as
clicks.py's nulls are, where the wrong thing is the core's):

- Nought not today. String absent, at nought, and at nought with Pace at its
  far end, on the four sounds, a sine and every Breathing preset: the same to
  the bit as a core with the string taken out. Null: the string forced on at
  a ten-thousandth differs, on every one with Scan on (Harmonic tone has none,
  so no reading for a string to move).
- A dead or uneven step, open loop. Each sound's own readings (the core's own
  tables at nought, every frame) through the string at every twentieth, at
  Pace's start: each step moves the tables by at least -40 dB, and on each
  sound the largest within 8 dB of the smallest (round 2's bound, which the
  placement was measured to). Null: the same law placed by u = S^0.3, round
  1's placement, fails the spread.
- A dead step, closed loop. Every twentieth on each sound renders other than
  the one before, and the tables' colour (their harmonics' centroid) at 25, 50
  and 100 stands outside the loop's own wander from nought's, six renders
  started a few milliseconds apart. Null: a law stopped at 50 renders 55 as 50.
- The tremolo (round 2). Each sound's chord held 20 s: the tremolo band of the
  tables' harmonic levels (2 to 8 Hz) while held, at every 5%, no more than
  3 dB over today's, at Pace 44 and at Pace 100. Nulls: round 1's law, the one
  the owner heard pulse, is over by more on each sound; and at Pace 100 a core
  without the calm above 1.5 Hz is over on some sound (at Pace 44 it is not:
  the slow pull keeps every strong mode under 1.5 Hz).
- The wander (round 3). At full, six realisations a sound (three left the
  regularity within its own noise of the bound): motion within
  3 dB of round 1's, at least 85% of it under 2 Hz, and a regularity no more
  than today's plus 0.1. Nulls: round 1's share fails on the saw, and (c),
  round 3's one slow string, fails the regularity on Crossed hands.
- Pace. At String 50 and 100, every 5% of Pace moves each sound's tables open
  loop by at least -40 dB, String's own floor (null: a Pace stopped at 50
  reads its dead stretch; the sine at String 50 sits at the floor, -40.0, the
  smallest step there is, since the first leg's damping is still 0.6); and at
  String 100 the slow end is less regular than the fast by more than 0.05,
  averaged over the sounds and three realisations (null: a Pace that does
  nothing reads its ends as one. A Pace whose rate does not wander was tried
  as the null first and still read the slow end less regular, 0.47 against
  0.60: the slow rate does most of it, the wander the rest).
- No clicks at full or at 50 beyond today's, on fast chords and lines (clicks.py's
  measure). Null: the voice's crossfade between tables taken out trips it.
- Seeded at rest at a load: a string sloshing, forgotten and handed a reading
  leaves that reading at rest to the bit, worked out here from the springs
  (null: the reading itself, as the prototype seeded, is 12 dB away), and
  so does a String turned to nought and up again; and the
  instrument forgets at a load and steps nothing while frozen (null: a freeze
  that does not forget seeds nothing new).
- Held in the dark: a string swinging as the dark comes is left by two
  seconds of dark readings where it was, to the bit, and its modes still
  (nulls: the prototype's stepping on the dark moves it, and leaves them
  moving; a dark that kept the velocity passed on a string that had never
  moved, so it swings first).
- The wander: on a reading whose brightness drifts, the rate spans at least
  80% of Pace's octaves either way, most at the slow end (null: a still
  picture, which must not wander at all).
- Each hand's own: String on the upper hand alone, split, leaves the lower
  hand's tables as they were to the bit and moves the upper's (null: the
  lower's compared with itself does not read as moved); and the two hands'
  strings on one reading swing apart (null: two of one hand swing alike).
- Paint: every tenth of String changes a voice's painted table (null: the law
  stopped at 50), and a voice born into a slot another voice left starts at
  rest on its own first reading, exactly (null: a slot that keeps the last
  voice's string); and in Mono a load makes the line's string seed again
  (null: a Paint that does not forget at a load; Poly's voices forget theirs as
  the painter passes them frozen, so it is Mono that shows it).
- Nothing allocated on the audio thread at full, in the trace and in Paint
  (block_alloc_cpp's `string` and `stringpaint`).

SCANSTRING_PARTS=open,unit,... runs only those parts, for the mutation pass;
core_tests.py runs them all.

The study's own measures are round 3's (web/docs/listening/scan-string/round3/
long3.py), written again here so the piece stands without the study.
"""
import hashlib, json, math, os, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from pieces import clicks as K
from pieces.headroom import code
from pieces.kit import BUILD, HERE, INCLUDE, bank_today

RATE = 48000
FPS = 60.0
VERSION = 16
LEAD = 2.0                       # the instrument runs two seconds before the first note, as the study's renders did
ON1, OFF1, ON2, OFF2 = 0.2, 20.2, 20.2, 30.2
END = OFF2 + 1.5
HOLD1 = (ON1 + 2.0, OFF1)        # the first chord held, from 2 s after it struck
CHORDS = {"default": ([45, 57, 64, 69, 72], [41, 53, 60, 65, 69]), "fifths": ([45, 52, 57, 64], [50, 57, 62, 69])}
NUDGES = [0.0, 0.007, 0.013]
SIX = NUDGES + [0.019, 0.026, 0.031]
STEPS = list(range(0, 101, 5))


def sounds(lib, base):
    """The design study's five (web/docs/listening/scan-string/common.py's SOUND): each over the bank's base, as a
    preset lands, so the open loop's readings are the ones the placement was measured on."""
    preset = {e[0]: e[1] for sec in lib for e in sec[1]}
    plain = dict(base, display="xy", persistence="0.12", timebase=3, oscScan=60)
    return {"crossed": dict(base, **preset["Crossed hands"]), "pad": dict(base, **preset["Slow pad"]),
            "fifths": dict(base, **preset["Turning fifths"]), "saw": dict(plain, shape="ramp"), "sine": plain}


# ---------------------------------------------------------------- copies of the core
def copy_core(name, edits):
    """core/include copied with exact replacements, each asserted to land once; its root."""
    root = os.path.join(BUILD, "scanstring-" + name)
    stamp = os.path.join(root, ".edits")
    # Every header's contents, not only the string's two: a copy kept by those alone outlived a merge that changed
    # the governor (5 Dec), and the null compared today's core with yesterday's, failing on a preset the string never touched.
    heads = hashlib.sha1()
    for dirpath, dirs, files in sorted(os.walk(INCLUDE)):
        dirs.sort()
        for fn in sorted(files):
            heads.update(fn.encode()); heads.update(open(os.path.join(dirpath, fn), "rb").read())
    want = json.dumps([INCLUDE, heads.hexdigest(), edits])
    if os.path.exists(stamp) and open(stamp).read() == want: return root
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for rel, old, new in edits:
        path = os.path.join(root, "include", "scope", rel)
        text = open(path, encoding="utf-8").read()
        assert text.count(old) == 1, "%s: the null's edit is not where it expects (%r)" % (rel, old[:70])
        open(path, "w", encoding="utf-8").write(text.replace(old, new))
    open(stamp, "w").write(want)
    return root


def tool(root, name):
    exe = os.path.join(root, name)
    src = os.path.join(HERE, "tools", name + ".cpp")
    # Built again when the tool is newer than the copy's build (a copy's headers are made anew when they change).
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                        os.path.join(HERE, "tools", name + ".cpp"), "-o", exe], check=True)
    return exe


LAW_BLOCK = """    double f, z, kc;
    if (u <= law.leg) {
      const double s = law.leg > 0 ? u / law.leg : 1;
      f = law.pullFrom * std::pow(paceHz / law.pullFrom, s);
      z = law.dampFrom * std::pow(law.dampLeg / law.dampFrom, s);
      kc = law.springsFrom;
    } else {
      const double s = (u - law.leg) / (1 - law.leg);
      f = paceHz;
      z = law.dampLeg * std::pow(law.dampTo / law.dampLeg, s);
      kc = law.springsFrom * std::pow(law.springsTo / law.springsFrom, s);
    }"""
DAMPING = "      const double ad = std::exp(std::log(z * W) + r * (std::log(std::max(z * W, W)) - std::log(z * W)));"
CALM = "      const double r = std::clamp(std::log2(W / calm) + 1, 0.0, 1.0);"
PLACED = "  return law.place[i] + (x - static_cast<double>(i)) * (law.place[i + 1] - law.place[i]);"
S03 = "  return std::pow(std::clamp(amount, 0.0, 1.0), 0.3);"
NO_SPREAD = ("  double spread = 1.5;", "  double spread = 0;")
NO_WANDER = ("  double wanderAt = 1, wanderRef = 0.5, wanderSlope = 0.5;", "  double wanderAt = 0, wanderRef = 0.5, wanderSlope = 0;")
# Round 1's law (round 2's "even"): one path, the pull 60 Hz to 1 Hz, its damping 0.7 to 0.084 of the pull's critical
# shared by every harmonic, the springs' cutoff the 64th to the 4th, placed u = S^0.3; no calm, spread or wander.
ROUND1 = [("scanstring.h", LAW_BLOCK, """    const double f = law.pullFrom * std::pow(1.0 / law.pullFrom, u), z = 0.7 * std::pow(0.084 / 0.7, u),
                 kc = 64 * std::pow(4.0 / 64, u);
    (void)paceHz;"""), ("scanstring.h", DAMPING, "      const double ad = z * w; (void)r;"),
          ("scanstring.h", PLACED, S03), ("scanstring.h",) + NO_SPREAD, ("scanstring.h",) + NO_WANDER]
# Round 3's (c), one slow string: the pull to 0.55 Hz, the cutoff to the 8th, each mode at 0.7 to 0.1 of its own critical,
# calm above 1.5 Hz, placed u = S^0.3; no spread or wander.
SLOW = [("scanstring.h", LAW_BLOCK, """    const double f = law.pullFrom * std::pow(0.55 / law.pullFrom, u), z = 0.7 * std::pow(0.1 / 0.7, u),
                 kc = 64 * std::pow(8.0 / 64, u);
    (void)paceHz;"""), ("scanstring.h", PLACED, S03), ("scanstring.h",) + NO_SPREAD, ("scanstring.h",) + NO_WANDER]
STOP50 = [("scanstring.h", "  const double x = std::clamp(amount, 0.0, 1.0) * 20;", "  const double x = std::clamp(amount, 0.0, 0.5) * 20;")]


# ---------------------------------------------------------------- renders and their measures
def script(setup, sound, nudge=0.0, every=True, record=None):
    """Round 2's phrase - a chord held 20 s, a change, 10 s more - or, for `short`, each chord held 2 s."""
    a, b = CHORDS.get(sound, CHORDS["default"])
    if sound == "short":
        ev = [(ON1, 2.2, n) for n in a] + [(2.2, 4.2, n) for n in b]
        end = 5.0
    else:
        ev = [(ON1 + nudge, OFF1 + nudge, n) for n in a] + [(ON2 + nudge, OFF2 + nudge, n) for n in b]
        end = END
    lines = [["make", RATE, code(setup, VERSION)], ["to", LEAD]]
    if record: lines.append(["record", "prelimit", record])
    if every: lines.append(["every", 1 / FPS, "table"])
    msgs = sorted([(t0, 1, (0x90, n, 85)) for t0, t1, n in ev] + [(t1, 0, (0x80, n, 0)) for t0, t1, n in ev])
    for t, _, m in msgs: lines += [["to", round(LEAD + t, 4)], ["midi", *m]]
    lines += [["to", LEAD + end + nudge]]
    if record: lines.append(["record", "prelimit"])
    return lines


def render(exe, setup, sound, nudge=0.0):
    """Each layer's harmonic levels 1 to 64, frame by frame from the phrase's start, and a digest of the audio."""
    tag = hashlib.sha1(json.dumps([exe, setup, sound, nudge], sort_keys=True).encode()).hexdigest()[:16]
    path, audio = (os.path.join(BUILD, "scanstring-%s-%d.%s" % (tag, os.getpid(), x)) for x in ("txt", "f32"))
    with open(path, "w") as f: f.write("\n".join(json.dumps(l) for l in script(setup, sound, nudge, record=audio)) + "\n")
    out = subprocess.run([exe, path], check=True, capture_output=True, text=True).stdout
    digest = hashlib.sha1(open(audio, "rb").read()).hexdigest()
    os.remove(path); os.remove(audio)
    H, t = {"A": [], "B": []}, None
    for line in out.split("\n"):
        w = line.split()
        if not w: continue
        if w[0] == "at": t = float(w[1])
        elif w[0] == "table" and t is not None and t >= LEAD + nudge - 1e-9:
            if w[2] == "-": H[w[1]].append(np.zeros(64)); continue
            v = np.array([float(x) for x in w[3:]])
            H[w[1]].append(np.abs(np.fft.rfft(v))[1:65] * 2 / len(v))
    return {l: np.array(h) for l, h in H.items() if len(h) and np.any(h)}, digest


def band(x, a, b):
    X = np.fft.rfft(x - x.mean(0), axis=0)
    f = np.fft.rfftfreq(len(x), 1 / FPS)
    X[(f < a) | (f >= b)] = 0
    return np.fft.irfft(X, len(x), axis=0)


def measures(H):
    """Round 3's, while the first chord is held: swell (0.25-2 Hz) and tremolo (2-8 Hz) as powers over the table's,
    and the regularity - the motion's autocorrelation's first peak after it first falls through nought."""
    seg = H[int(HOLD1[0] * FPS):int(HOLD1[1] * FPS), :16]
    m = seg.mean(0); x = seg - m
    w = np.hanning(len(x))
    P = (np.abs(np.fft.rfft(x * w[:, None], axis=0)) ** 2).sum(1) * 2 / (w ** 2).sum() / len(x) / max((m ** 2).sum(), 1e-30)
    f = np.fft.rfftfreq(len(x), 1 / FPS)
    swell, trem = P[(f >= 0.25) & (f < 2)].sum(), P[(f >= 2) & (f < 8)].sum()
    y = band(seg, 0.25, 8.0); n = len(y)
    Y = np.fft.rfft(y, 2 * n, axis=0)
    r = np.fft.irfft((np.abs(Y) ** 2).sum(1), 2 * n)[:n]
    r = r / max(r[0], 1e-30) / (1 - np.arange(n) / n)
    lim = int(4 * FPS); z = int(np.argmax(r[1:lim] < 0)) + 1
    acf = 0.0 if r[z] >= 0 else max(0.0, float(np.max(r[z:lim])))
    return {"swell": swell, "trem": trem, "acf": acf}


def merged(Hs):
    """Both hands where there are two: the powers averaged, the regularity the more moving hand's."""
    ms = [measures(h) for h in Hs.values()]
    big = max(ms, key=lambda m: m["swell"] + m["trem"])
    return {"swell": np.mean([m["swell"] for m in ms]), "trem": np.mean([m["trem"] for m in ms]), "acf": big["acf"]}


def mean(ms):
    sw, tr = np.mean([m["swell"] for m in ms]), np.mean([m["trem"] for m in ms])
    return {"motion": 10 * np.log10(sw + tr), "trem": 10 * np.log10(tr), "share": 100 * sw / (sw + tr),
            "acf": float(np.mean([m["acf"] for m in ms]))}


def centroid(Hs):
    """The tables' colour over the phrase: their mean harmonic magnitudes' centroid, both hands together."""
    h = np.mean([H.mean(0) for H in Hs.values()], axis=0)
    return float((np.arange(1, 65) * h).sum() / h.sum())


def frames(exe, setup):
    """A sound's own readings for the open loop: its tables at nought, every frame of round 1's chords, at Scan's 256 points."""
    tag = hashlib.sha1(json.dumps([exe, setup]).encode()).hexdigest()[:16]
    path = os.path.join(BUILD, "scanstring-frames-%s.f64" % tag)
    if os.path.exists(path): return path
    seq = [[45, 57, 64, 69, 72], [41, 53, 60, 65, 69], [48, 55, 64, 67, 72]]
    lines = [["make", RATE, code(setup, VERSION)], ["to", LEAD], ["every", 1 / FPS, "table"]]
    msgs = sorted([(0.2 + 3.2 * i, 1, (0x90, n, 85)) for i, ch in enumerate(seq) for n in ch] +
                  [(0.2 + 3.2 * i + 3.0, 0, (0x80, n, 0)) for i, ch in enumerate(seq) for n in ch])
    for t, _, m in msgs: lines += [["to", round(LEAD + t, 4)], ["midi", *m]]
    lines += [["to", LEAD + 11.1]]
    script_ = path + ".txt"
    with open(script_, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    out = subprocess.run([exe, script_], check=True, capture_output=True, text=True).stdout
    rows = [np.array([float(x) for x in l.split()[3:]])[::2] for l in out.split("\n") if l.startswith("table A") and l.split()[2] != "-"]
    np.array(rows, dtype=np.float64).tofile(path)
    os.remove(script_)
    return path


def run(kit):
    check, null = kit.check, kit.null
    lib, base = bank_today(INCLUDE)
    S = sounds(lib, base)
    four = ["crossed", "pad", "fifths", "saw"]
    exe = kit.build("render_cpp")
    tool_ = kit.build("scanstring_cpp")
    pool = ThreadPoolExecutor(4)
    # SCANSTRING_PARTS=open,unit,... runs only those parts (the mutation pass's; core_tests.py runs every one).
    only = [x for x in os.environ.get("SCANSTRING_PARTS", "").split(",") if x]
    part = lambda name: not only or name in only

    def many(jobs):
        return list(pool.map(lambda j: render(*j), jobs))

    # ---------------------------------------------------------------- nought is today
    if part("nought"):
        breathing = [e for sec in lib if sec[0] == "Breathing" for e in sec[1]]
        cases = [(n, S[n]) for n in four + ["sine"]] + [(e[0], dict(base, **e[1])) for e in breathing]
        gone = tool(copy_core("gone", [("scan.h", "  const bool strung = string.string && string.amount > 0;",
                                        "  const bool strung = false;")]), "render_cpp")
        tiny = tool(copy_core("tiny", [("instrument.h", "      in.string[l] = brain_->pictureHands[l].string / 100;",
                                        "      in.string[l] = brain_->pictureHands[l].string / 100 + 1e-4;")]), "render_cpp")

        def digest(e, setup, snd):
            # The short phrase, the audio's digest.
            return render(e, setup, "short")[1]

        def five(case):
            name, setup = case
            want = digest(gone, setup, None)
            got = [digest(exe, setup, None), digest(exe, dict(setup, scanString=0), None),
                   digest(exe, dict(setup, scanString=0, scanPace=100), None)]
            # The null only where Scan is on: with Scan at nought there is no reading for a string to move (Harmonic tone).
            scanned = (setup.get("oscScan") or 0) > 0 or (setup.get("bScan") or 0) > 0
            return name, all(g == want for g in got), (digest(tiny, setup, None) != want) if scanned else None
        res = list(pool.map(five, cases))
        same = [(nm, ok) for nm, ok, _ in res]
        differ = [(nm, d) for nm, _, d in res if d is not None]
        check("String absent, at nought, and at nought with Pace at its top is a core without the string, to the bit, on the "
              "four sounds, a sine and every Breathing preset", all(ok for _, ok in same),
              ", ".join(n for n, ok in same if not ok) or "%d of %d" % (len(same), len(same)))
        null("the string forced on at a ten-thousandth differs from that core on every one with Scan on", all(ok for _, ok in differ),
             ", ".join(n for n, ok in differ if not ok) or "%d of %d" % (len(differ), len(differ)))

    # ---------------------------------------------------------------- every step, open loop
    if part("open"):
        fix = {n: frames(exe, S[n]) for n in ["sine", "saw", "pad", "crossed"]}
        xs = ["%.2f" % (k / 20) for k in range(21)]

        def ladder(t, frame, fixed=0.44, cmd="openloop"):
            return [float(v) for v in subprocess.run([t, cmd, frame, str(fixed)] + xs, check=True, capture_output=True,
                                                     text=True).stdout.split()]

        L = {n: ladder(tool_, p) for n, p in fix.items()}
        lo = min(min(r) for r in L.values())
        spread = {n: max(r) - min(r) for n, r in L.items()}
        check("open loop, every twentieth of String moves each sound's tables by at least -40 dB", lo >= -40,
              "; ".join("%s %.1f to %.1f dB" % (n, min(r), max(r)) for n, r in L.items()))
        check("open loop, on each sound the largest step is within 8 dB of the smallest (round 2's bound)",
              max(spread.values()) <= 8, ", ".join("%s %.1f" % kv for kv in spread.items()))
        s03 = tool(copy_core("s03", [("scanstring.h", PLACED, S03)]), "scanstring_cpp")
        spread03 = {n: max(r) - min(r) for n, r in ((n, ladder(s03, p)) for n, p in fix.items())}
        null("the same law placed u = S^0.3 (round 1's placement) spreads its steps by more than 8 dB",
             max(spread03.values()) > 8, ", ".join("%s %.1f" % kv for kv in spread03.items()))

    # ---------------------------------------------------------------- Pace, open loop
    if part("open"):
        pxs = ["%.2f" % (k / 20) for k in range(21)]

        def paces(t, frame, at):
            return [float(v) for v in subprocess.run([t, "openpace", frame, str(at)] + pxs, check=True, capture_output=True,
                                                     text=True).stdout.split()]

        P = {(n, at): paces(tool_, p, at) for n, p in fix.items() for at in (0.5, 1.0)}
        check("open loop, every 5% of Pace at String 50 and 100 moves each sound's tables by at least -40 dB",
              min(min(r) for r in P.values()) >= -40,
              "; ".join("%s at %d: %.1f to %.1f dB" % (n, at * 100, min(r), max(r)) for (n, at), r in P.items()))
        stuck = tool(copy_core("pace50", [("scanstring.h", "  const double p = std::clamp(pace, 0.0, 1.0);",
                                           "  const double p = std::clamp(pace, 0.0, 0.5);")]), "scanstring_cpp")
        dead = min(min(paces(stuck, fix["sine"], at)) for at in (0.5, 1.0))
        null("a Pace stopped at 50 reads its dead stretch", dead < -40, "%.1f dB" % dead)

    # ---------------------------------------------------------------- the travel, closed loop: steps, tremolo, colour
    if part("travel"):
        jobs = [(exe, dict(S[n], scanString=s), n) for n in four for s in STEPS]
        got = dict(zip([(n, s) for n in four for s in STEPS], many(jobs)))
        todays = {n: many([(exe, S[n], n, d) for d in SIX]) for n in four}
        moved = [(n, s) for n in four for s in STEPS[1:] if got[(n, s)][1] == got[(n, s - 5)][1]]
        check("closed loop, every twentieth of String renders other than the one before on each sound", not moved,
              ", ".join("%s at %d" % m for m in moved) or "%d steps" % (len(four) * 20))
        stop = tool(copy_core("stop50", STOP50), "render_cpp")
        a, b = many([(stop, dict(S["pad"], scanString=50), "pad"), (stop, dict(S["pad"], scanString=55), "pad")])
        null("a law stopped at 50 renders 55 as 50", a[1] == b[1])
        far = []
        for n in four:
            c0 = [centroid(h) for h, _ in todays[n]]
            lo_, hi_ = min(c0), max(c0)
            for s in (25, 50, 100):
                c = centroid(got[(n, s)][0])
                far.append((n, s, c, lo_, hi_, not (lo_ <= c <= hi_)))
        check("the tables' colour at String 25, 50 and 100 stands outside the loop's own wander at nought (six renders)",
              all(x[-1] for x in far), "; ".join("%s %d: %.2f against %.2f-%.2f" % x[:5] for x in far if not x[-1]) or
              "; ".join("%s %d %.2f (nought %.2f-%.2f)" % x[:5] for x in far if x[1] == 50))

        today = {n: mean([merged(h) for h, _ in todays[n]]) for n in four}
        over = {n: max(10 * np.log10(merged(got[(n, s)][0])["trem"]) - today[n]["trem"] for s in STEPS[1:]) for n in four}
        check("held 20 s, the tremolo band at every 5% of String is no more than 3 dB over today's", max(over.values()) <= 3,
              ", ".join("%s %+.1f" % kv for kv in over.items()))
        # And at Pace's fast end (1.2 Hz), where a tremolo would come back first: the calm above 1.5 Hz is what holds
        # it there, and at Pace 44 a core without it passed (the mutation pass, 4 Dec).
        fast = dict(zip([(n, s) for n in four for s in STEPS[1:]],
                        many([(exe, dict(S[n], scanString=s, scanPace=100), n) for n in four for s in STEPS[1:]])))
        overf = {n: max(10 * np.log10(merged(fast[(n, s)][0])["trem"]) - today[n]["trem"] for s in STEPS[1:]) for n in four}
        check("and at Pace 100, at every 5% of String, no more than 3 dB over today's", max(overf.values()) <= 3,
              ", ".join("%s %+.1f" % kv for kv in overf.items()))
        calmless = tool(copy_core("calmless", [("scanstring.h", CALM, "      const double r = 0; (void)calm;")]), "render_cpp")
        loose = {n: max(10 * np.log10(merged(h)["trem"]) - today[n]["trem"]
                        for h, _ in many([(calmless, dict(S[n], scanString=s, scanPace=100), n) for s in (80, 90, 100)])) for n in four}
        null("without the calm above 1.5 Hz, Pace 100 is over by more than 3 dB on some sound", max(loose.values()) > 3,
             ", ".join("%s %+.1f" % kv for kv in loose.items()))
        round1 = tool(copy_core("round1", ROUND1), "render_cpp")
        r1 = {n: many([(round1, dict(S[n], scanString=s), n) for s in (50, 70)]) for n in four}
        r1over = {n: max(10 * np.log10(merged(h)["trem"]) - today[n]["trem"] for h, _ in r1[n]) for n in four}
        null("round 1's law, at 50 or 70, is over by more than 3 dB on each sound", min(r1over.values()) > 3,
             ", ".join("%s %+.1f" % kv for kv in r1over.items()))

    # ---------------------------------------------------------------- the wander, at full
    if part("wander"):
        if not part("travel"):
            todays = {n: many([(exe, S[n], n, d) for d in SIX]) for n in four}
            today = {n: mean([merged(h) for h, _ in todays[n]]) for n in four}
            round1 = tool(copy_core("round1", ROUND1), "render_cpp")
        full = {n: mean([merged(h) for h, _ in many([(exe, dict(S[n], scanString=100), n, d) for d in SIX])]) for n in four}
        r1full = {n: mean([merged(h) for h, _ in many([(round1, dict(S[n], scanString=100), n, d) for d in NUDGES])]) for n in four}
        say = lambda d: ", ".join("%s %.1f dB, %d%%, %.2f" % (n, m["motion"], m["share"], m["acf"]) for n, m in d.items())
        check("at full, the motion while held is within 3 dB of round 1's", all(abs(full[n]["motion"] - r1full[n]["motion"]) <= 3 for n in four),
              "here " + say(full) + "; round 1 " + say(r1full))
        check("at full, at least 85% of it is under 2 Hz", all(full[n]["share"] >= 85 for n in four), say(full))
        null("round 1's share fails it on the saw", r1full["saw"]["share"] < 85, "%d%%" % r1full["saw"]["share"])
        check("at full, its regularity is no more than today's plus 0.1", all(full[n]["acf"] <= today[n]["acf"] + 0.1 for n in four),
              ", ".join("%s %.2f (today %.2f)" % (n, full[n]["acf"], today[n]["acf"]) for n in four))
        slow = tool(copy_core("slow", SLOW), "render_cpp")
        c_cross = mean([merged(h) for h, _ in many([(slow, dict(S["crossed"], scanString=100), "crossed", d) for d in NUDGES])])
        null("round 3's (c), one slow string, fails the regularity on Crossed hands", c_cross["acf"] > today["crossed"]["acf"] + 0.1,
             "%.2f against today's %.2f" % (c_cross["acf"], today["crossed"]["acf"]))

    # ---------------------------------------------------------------- Pace's ends, closed loop
    if part("ends"):
        def ends(e):
            return {p: np.mean([mean([merged(h) for h, _ in many([(e, dict(S[n], scanString=100, scanPace=p), n, d) for d in NUDGES])])["acf"]
                                for n in four]) for p in (0, 100)}
        E = ends(exe)
        check("at String 100 Pace's slow end is less regular than its fast end, over the four sounds", E[0] < E[100] - 0.05,
              "%.2f against %.2f" % (E[0], E[100]))
        # Without the wander the slow end is still the less regular (measured 4 Dec, 0.47 against 0.60): the slow rate
        # itself does most of it. The null is a Pace that does nothing, which must read its two ends as one.
        stuck_r = tool(copy_core("pacedead", [("scanstring.h", "  const double p = std::clamp(pace, 0.0, 1.0);",
                                             "  const double p = std::clamp(pace, 0.5, 0.5);")]), "render_cpp")
        E0 = ends(stuck_r)
        null("a Pace that does nothing does not read its slow end as less regular", not (E0[0] < E0[100] - 0.05),
             "%.2f against %.2f" % (E0[0], E0[100]))

    # ---------------------------------------------------------------- clicks
    if part("clicks"):
        runs = K.grid([150, 240], [0.9], ["line", "chords"])
        clean = {n: K.count(exe, S[n], VERSION, runs)[0] for n in four}
        loud = {(n, s): K.count(exe, dict(S[n], scanString=s), VERSION, runs)[0] for n in four for s in (50, 100)}
        check("no more clicks at String 50 or 100 than at nought, on fast lines and chords",
              all(loud[(n, s)] <= clean[n] for n in four for s in (50, 100)),
              ", ".join("%s %d/%d/%d" % (n, clean[n], loud[(n, 50)], loud[(n, 100)]) for n in four))
        unfaded = tool(copy_core("unfaded", [("generator.h", "    vxA_.scanX = vxB_.scanX = scanClock_ / scanPer_;",
                                              "    vxA_.scanX = vxB_.scanX = 1;")]), "render_cpp")
        tripped = sum(K.count(unfaded, dict(S[n], scanString=100), VERSION, runs)[0] - clean[n] for n in ("pad", "fifths"))
        null("each table swapped in one sample, the crossfade taken out, adds clicks", tripped > 0, "%d more" % tripped)

    # ---------------------------------------------------------------- seeded at rest, held in the dark, the freeze
    if part("unit"):
        w = [float(v) for v in kit.run_args("scanstring_cpp", "seed", "1", "0.44").split()]
        check("a string forgotten and handed a reading leaves it at rest, to the bit", w[0] < -200 and w[1] < -200,
              "%.0f dB from the reading at rest, %.0f from a fresh string's" % (w[0], w[1]))
        null("the reading itself, as the prototype seeded, is not at rest", w[2] > -60, "%.1f dB away" % w[2])
        w0 = [float(v) for v in kit.run_args("scanstring_cpp", "seed", "1", "0.44", "nought").split()]
        check("and so does String turned to nought and up again", w0[0] < -200, "%.0f dB from the reading at rest" % w0[0])
        held, still, swinging = [float(v) for v in kit.run_args("scanstring_cpp", "dark", "1", "0.44").split()]
        stepped, moving, _ = [float(v) for v in kit.run_args("scanstring_cpp", "dark", "1", "0.44", "step").split()]
        check("two seconds of dark readings leave the string's shape where it was, to the bit", held < -200, "%.0f dB" % held)
        null("stepping on the dark, as the prototype did, moves it", stepped > -20, "%.1f dB" % stepped)
        # Its velocity too (the mutation pass, 4 Dec: a dark that kept the velocity left the level alone and passed).
        check("and leave it at rest there, its modes still, where they were swinging as the dark came", still == 0 and swinging > 1e-6,
              "%.3g after, %.3g before" % (still, swinging))
        null("stepped on the dark, the modes are still moving", moving > 1e-6, "%.3g" % moving)
        # The wander itself (the mutation pass: a core without it met every bound above, the spread alone being enough).
        spans = {p: [float(v) for v in kit.run_args("scanstring_cpp", "wander", "1", str(p)).split()] for p in (0, 0.44, 1)}
        law = {0: 1.5, 0.44: 1.0, 1: 1 + 0.5 * math.log2(0.5 / 1.2)}
        check("the rate wanders with the picture's brightness, by at least 80% of Pace's octaves either way, most at the slow end",
              all(spans[p][0] >= 0.8 * 2 * law[p] for p in spans) and spans[0][0] > spans[0.44][0] > spans[1][0],
              "; ".join("Pace %d: %.2f octaves (the law's %.2f)" % (p * 100, spans[p][0], 2 * law[p]) for p in spans))
        null("on a still picture it does not wander", all(spans[p][1] < 0.01 for p in spans),
             ", ".join("%.3f" % spans[p][1] for p in spans))
        seeds, steps, during, seeds2, steps2 = [int(v) for v in kit.run_args("scanstring_cpp", "freeze", "100").split()]
        check("a load forgets the string and steps nothing while frozen; the first reading after seeds it",
              during == steps and seeds2 == seeds + 1 and steps2 > steps, "seeds %d to %d, steps %d, %d frozen, %d" % (seeds, seeds2, steps, during, steps2))
        kept = tool(copy_core("kept", [("scan.h", "    for (auto& s : strings_) s.unseat();\n  }", "  }")]), "scanstring_cpp")
        k = [int(v) for v in subprocess.run([kept, "freeze", "100"], check=True, capture_output=True, text=True).stdout.split()]
        null("a freeze that does not forget seeds nothing new", k[3] == k[0], "seeds %d to %d" % (k[0], k[3]))

    # ---------------------------------------------------------------- each hand's own
    if part("hands"):
        hands = {"shape": "sine", "bShape": "ramp", "midiMode": "poly", "layers": "split", "splitAt": 60, "layerPair": "each",
                 "display": "xy", "persistence": "0.12", "timebase": 3, "oscScan": 60, "bScan": 60, "pictureAmount": 60}
        (h0, _), (h1, _) = many([(exe, hands, "default"), (exe, dict(hands, bScanString=100), "default")])
        lower = float(np.abs(h0["A"] - h1["A"]).max())
        upper = float(np.abs(h0["B"] - h1["B"]).max())
        check("String on the upper hand alone leaves the lower hand's tables as they were, to the bit", lower == 0, "%.3g" % lower)
        check("and moves the upper hand's", upper > 1e-3, "%.3g" % upper)
        null("the lower hand's tables against themselves do not read as moved", not (float(np.abs(h0["A"] - h0["A"]).max()) > 1e-3))
        # The hands' strings are spread differently (the mutation pass, 4 Dec: nothing held it), so they never swing alike.
        apart = float(kit.run_args("scanstring_cpp", "hands"))
        alike = float(kit.run_args("scanstring_cpp", "hands", "same"))
        check("the two hands' strings on one reading swing apart", apart > 1e-3, "%.3g" % apart)
        null("two strings of one hand on it swing alike", alike == 0, "%.3g" % alike)

    # ---------------------------------------------------------------- Paint
    if part("paint"):
        d = [float(v) for v in kit.run_args("scanstring_cpp", "paintsteps", "10").split()]
        check("in Paint every tenth of String changes a voice's painted table", min(d) > 1e-6, " ".join("%.3g" % v for v in d))
        stop_t = tool(copy_core("stop50", STOP50), "scanstring_cpp")
        d0 = [float(v) for v in subprocess.run([stop_t, "paintsteps", "10"], check=True, capture_output=True, text=True).stdout.split()]
        null("a law stopped at 50 leaves the painted tables still above it", min(d0[5:]) < 1e-9, " ".join("%.3g" % v for v in d0))
        # A load forgets Mono's line string too (the mutation pass: nothing held it), which seeds again after the freeze.
        before, after, held = [int(v) for v in kit.run_args("scanstring_cpp", "paintfreeze").split()]
        check("in Paint, in Mono, a load forgets the line's string, which seeds again after the freeze", held == 1 and after >= before + 1,
              "seeds %d to %d" % (before, after))
        keeps = tool(copy_core("paintkeeps", [("instrument.h", "    if (frozen) painter_->forgetStrings();\n", "")]), "scanstring_cpp")
        b2, a2, h2 = [int(v) for v in subprocess.run([keeps, "paintfreeze"], check=True, capture_output=True, text=True).stdout.split()]
        null("a Paint that does not forget at a load seeds nothing new", a2 < b2 + 1, "seeds %d to %d" % (b2, a2))
        found, err = kit.run_args("scanstring_cpp", "paintborn", "100").split()
        check("a voice born into a slot another voice left starts at rest on its own first reading", int(found) >= 2 and float(err) == 0,
              "%s voices, %s off" % (found, err))
        keep = tool(copy_core("slotkept", [("paint.h", "    slots_[slot].string.unseat();\n", "")]), "scanstring_cpp")
        f2, e2 = subprocess.run([keep, "paintborn", "100"], check=True, capture_output=True, text=True).stdout.split()
        null("a slot that keeps the last voice's string starts its new voice elsewhere", float(e2) > 1e-6, "%s off" % e2)

    # ---------------------------------------------------------------- real time
    if part("alloc"):
        for path in ("string", "stringpaint"):
            words = kit.run_args("block_alloc_cpp", path).split()
            check("nothing allocates on the audio thread at full String (%s)" % path, words[1] == "0" and int(words[3]) > 0,
                  " ".join(words))
        made = kit.run_args("block_alloc_cpp", "made", "plain").split()
        null("the same counter counts the making, which allocates", int(made[1]) > 0, " ".join(made))
        ns = kit.run_args("scanstring_cpp", "cost").split()
        print("  (a string's step, its coefficients remade, %s ns)" % ns[0])
    pool.shutdown()
