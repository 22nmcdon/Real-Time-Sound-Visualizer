"""The Plane's two modes and its Soft (30 Nov, the owner's, after the Plane
and Space study, web/docs/listening/plane-space/ on claude/plane-space-study).

Chord bends the pair after the voices are summed, as the Plane always did;
Each note bends every Poly voice's heard pair before the sum, which is what
stops a chord through Mirror, Clip, Fold or Twist turning to grit. Soft rounds
Mirror's, Fold's and Snap's corners. What would go wrong, and what is checked
for it, each with its null:

- Chord no longer the Plane it was. Two ways: bend.h's point function at Soft
  nought against a literal copy of the old Plane::op (bend_cpp), over 864,000
  points and every setting, compared as bits, with Soft 0.001 as the null;
  and whole renders of the instrument with the bending stages on, hashed and
  held to the hashes the core at testing 628ff6d made of the same scripts
  (RECORDED). A change meant to move one of these sounds rewrites them with
  `PLANEMODES_RECORD=1 PIECES_INCLUDE=<that core's include> python3
  core/tests/pieces/run.py planemodes`, which writes planemodes.json and says
  so; the null is the same render in Each note, which must not match.
- Each note not reaching the chord: chord grit (the sound audit's measure,
  copied from the study) on A3's triad, from the base sine, the base with Saw
  and Velocity brass, through Mirror, Clip, Fold and Twist, within the study's
  8 dB of the sound's own clean chord - and its null, Chord, over -20 dB.
- Each note louder than Chord (the study's 4.9 dB): its level matched within
  a decibel on every one of those, where the null - each note bent alone and
  the renders summed, which is Each note with no match - is 2 dB or more
  louder through Mirror, Clip and Fold.
- Soft read and ignored, or reaching what it should not: at 100 Snap's stair
  at the floor where Soft nought's is a staircase; Fold alive below its
  radius (a figure smaller than the radius louder at Soft 100, the same at
  nought); Clip and Twist the same to the bit at any Soft, with Mirror's
  change as the null.
- Dyad and Mono, which have no sum to go before: Each note there is Chord to
  the bit, and the null is the same chord in Poly, which differs.
- The governor: Each note costed a voice (kEachCost2) and the step down to
  the base rate taken before a copy or a voice, with the face's word for it
  (eachLate); the null is the same chord in Chord, which steps nothing.
- Latency: the stage delay a host is told is the same in both modes and
  stepped down, and an edge through each comes out on the same sample; the
  null is the Plane at 1x, which is earlier.
- A switch of mode mid-chord that clicks: the largest sample-to-sample step
  around the switch no larger than the chord's own, with a cut of the
  crossfade (an instant switch, the switch time nought) as the null.
"""
import base64, hashlib, json, os, re, sys
import numpy as np

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(os.path.dirname(HERE))
A3, TRIAD = 57, [57, 61, 64]
HELD_ON, HELD_OFF, HELD_END = 0.2, 3.2, 3.6
TUNE = {2: [(275.0,), (220 * 2 ** (4 / 12),)], 3: [(275.0, 330.0), (220 * 2 ** (4 / 12), 220 * 2 ** (7 / 12))]}


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 15}, **setup), separators=(",", ":")).encode()).decode().rstrip("=")


def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return {e[0]: e[1] for sec in lib for e in sec[1]}, base


PRESET, BASE = bank()
SOURCES = {"sine": dict(BASE, midiMode="poly"), "saw": dict(BASE, shape="ramp", midiMode="poly"),
           "brass": dict(PRESET["Velocity brass"])}
# Clip and Fold at half the lone note's reach (the study's radius_for), so they act on one note and more on a chord.
RADIUS = {"sine": 20, "saw": 19, "brass": 10}


def stage(name, src):
    r = RADIUS[src]
    return {"mirror": {"planeMirror": 3}, "clip": {"planeLimit": 1, "planeRadius": r}, "fold": {"planeLimit": 2, "planeRadius": r},
            "twist": {"planeTwist": 50}, "snap": {"planeSnap": 5}, "off": {}}[name]


def script(setup, notes, what, path, on=HELD_ON, off=HELD_OFF, end=HELD_END, extra=()):
    return ([["make", RATE, code(setup)], ["record", what, path], ["to", on]] + [["midi", 0x90, n, 100] for n in notes]
            + list(extra) + [["to", off]] + [["midi", 0x80, n, 0] for n in notes] + [["to", end], ["record", what]])


# --- the measures: the sound audit's, as the study copied them (web/docs/listening/plane-space/common.py) ---

def spectrum(x, t0=HELD_ON + 0.7, t1=HELD_OFF):
    n, s, out = RATE, int(t0 * RATE), []
    while s + n <= int(t1 * RATE):
        seg = x[s:s + n]
        w = np.hanning(len(seg))
        out.append(sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(seg.shape[1])))
        s += n // 2
    return np.mean(out, axis=0)


def comb(n, fs, skirt=False):
    on = np.zeros(n, bool)
    for f in fs:
        for k in range(1, int(20000 / f) + 1):
            c = k * f
            w = min(26, max(8, 0.012 * c)) if skirt else 3
            on[max(0, int(round(c - w))):int(round(c + w)) + 1] = True
    return on


def grit(x, notes):
    """Chord grit: the share of a held chord's energy off every note's harmonics, dB, floored at -60."""
    p = spectrum(x)
    fr = np.arange(len(p))
    band = (fr >= 20) & (fr <= 20000)
    tot = p[band].sum()
    if tot <= 1e-20: return -60.0
    f2 = max(TUNE[len(notes)], key=lambda c: p[band & comb(len(p), (220.0,) + c)].sum())
    off = band & ~comb(len(p), (220.0,) + f2, skirt=True)
    return float(10 * np.log10(max(p[off].sum() / tot, 1e-6)))


def loud(x, t0=HELD_ON + 0.7, t1=HELD_OFF):
    seg = x[int(t0 * RATE):int(t1 * RATE)]
    return float(10 * np.log10(max(np.mean(seg ** 2), 1e-12)))


def stair(x, f0=220.0, t0=HELD_ON + 0.7, t1=HELD_OFF):
    """The audit's Stair, the steps in the waveform cycle by cycle, dB (-60 none); the worse channel."""
    best = -60.0
    for c in range(x.shape[1]):
        s = x[int(t0 * RATE):int(t1 * RATE), c]
        a = np.abs(np.diff(s))
        n = len(a)
        pad = np.pad(a, 8, mode="edge")
        k = np.zeros(17); k[0:6] = 1; k[11:17] = 1
        ctx = np.convolve(pad, k / 12, "valid")
        peak = np.ones(n, bool)
        for d in (1, 2):
            peak &= a >= np.concatenate([a[d:], np.zeros(d)])
            peak &= a >= np.concatenate([np.zeros(d), a[:-d]])
        size = np.convolve(np.pad(a, 2), np.ones(5), "valid")
        jump = peak & (a >= 3 * ctx + 1e-12)
        P, out, k0 = RATE / f0, [], 0
        while (k0 + 1) * P <= n:
            lo, hi = int(round(k0 * P)), int(round((k0 + 1) * P))
            k0 += 1
            seg = s[lo:hi + 1]
            p2p = seg.max() - seg.min()
            if p2p < 1e-4 or a[lo:hi].sum() <= 0: continue
            at = np.nonzero(jump[lo:hi] & (size[lo:hi] >= 0.01 * p2p))[0]
            js = size[lo:hi][at]
            if len(at) > 2:
                run = np.diff(np.concatenate([at, [at[0] + (hi - lo)]]))
                keep = np.argsort(js)[::-1][2:]
                e2 = (js[keep] ** 2 * run[keep]).sum() / (12 * (hi - lo))
                out.append(20 * np.log10(max(np.sqrt(e2) / p2p, 1e-3)))
            else: out.append(-60.0)
        if out: best = max(best, float(np.median(out)))
    return best


# --- Chord to the bit: what the core at testing 628ff6d made of these scripts (the docstring says how to rewrite) ---

# planemodes.json holds the hashes: 30 renders, made 30 Nov from core/include at 628ff6d.
RECORDED_GRID = [(src, st, what) for src in ("sine", "saw", "brass") for st in ("mirror", "clip", "fold", "twist", "snap")
                 for what in ("prelimit", "lanes")]


def bit_script(src, st, what, path, fields=None):
    return script(dict(SOURCES[src], **stage(st, src), **(fields or {})), TRIAD, what, path, off=1.2, end=1.5)


def onset(x):
    """The first sample past a twentieth of the render's loudest, both channels."""
    e = np.abs(x).sum(axis=1)
    return int(np.argmax(e > 0.05 * e.max()))


def run(kit):
    check, null = kit.check, kit.null
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "planemodes.f32")

    def raw(lines):
        kit.render(lines, raw=True)
        return open(where, "rb").read()

    def heard(setup, notes, **kw):
        return np.frombuffer(raw(script(setup, notes, "prelimit", where, **kw)), dtype=np.float32).reshape(-1, 2).astype(float)

    # Recording: against a copy of the core the sounds are meant to be held to (PIECES_INCLUDE), its renders hashed.
    if os.environ.get("PLANEMODES_RECORD"):
        got = {"|".join(k): hashlib.sha1(raw(bit_script(*k, where))).hexdigest()[:16] for k in RECORDED_GRID}
        json.dump(got, open(os.path.join(HERE, "planemodes.json"), "w"), indent=1)
        print("    wrote planemodes.json: %d renders from %s" % (len(got), os.environ.get("PIECES_INCLUDE", "core/include")))
        return

    # --- Chord at Soft nought is the Plane it was ---
    pts = kit.run_args("bend_cpp", "2000", "0").split()
    nul = kit.run_args("bend_cpp", "2000", "0.001").split()
    check("bend.h at Soft nought is the old Plane::op to the bit, every setting, %s points" % pts[3], pts[5] == "0", " ".join(pts))
    null("and at Soft 0.001 points differ, so the comparison can see a change", int(nul[5]) > 1000, " ".join(nul))

    rec = json.load(open(os.path.join(HERE, "planemodes.json")))
    hashes = {k: hashlib.sha1(raw(bit_script(*k.split("|"), where, {"planeMode": "chord", "planeSoft": 0}))).hexdigest()[:16]
              for k in rec}
    moved = [k for k in rec if hashes[k] != rec[k]]
    check("Chord at Soft nought, named, renders as the core at testing did: %d renders, heard and drawn, to the bit" % len(rec),
          not moved, str(moved))
    each = {k: hashlib.sha1(raw(bit_script(*k.split("|"), where, {"planeMode": "each"}))).hexdigest()[:16]
            for k in rec if k.endswith("prelimit")}
    null("and the same scripts in Each note do not match the recording", all(each[k] != rec[k] for k in each),
         str([k for k in each if each[k] == rec[k]]))

    # --- Each note on a chord: the grit goes, the level stays ---
    rows = []
    for src in SOURCES:
        clean = grit(heard(SOURCES[src], TRIAD), TRIAD)
        for st in ("mirror", "clip", "fold", "twist"):
            s = dict(SOURCES[src], **stage(st, src))
            c, e = heard(dict(s, planeMode="chord"), TRIAD), heard(dict(s, planeMode="each"), TRIAD)
            rows.append((src, st, clean, grit(c, TRIAD), grit(e, TRIAD), loud(c), loud(e)))
    for r in rows:
        print("    %-6s %-7s clean %6.1f  chord %6.1f  each %6.1f   loud chord %6.2f each %6.2f" % r)
    check("Each note's chord grit is within 8 dB of the sound's own clean chord, every sound and stage (the study's)",
          all(r[4] <= r[2] + 8 for r in rows), str([(r[0], r[1], round(r[4] - r[2], 1)) for r in rows if r[4] > r[2] + 8]))
    null("and Chord's is over -20 dB on every one: the crusher Each note answers", all(r[3] > -20 for r in rows),
         str([(r[0], r[1], round(r[3], 1)) for r in rows if r[3] <= -20]))
    check("Each note's level is Chord's within a decibel on every one (the level match)",
          all(abs(r[6] - r[5]) < 1 for r in rows), str([(r[0], r[1], round(r[6] - r[5], 2)) for r in rows]))
    # The null: Each note with no match, made as the voices make it - each note bent alone (where Each and
    # Chord are one bend) and the three summed. The base sine, which no picture reads, so the voices are apart.
    unmatched = []
    for st in ("mirror", "clip", "fold"):
        s = dict(SOURCES["sine"], **stage(st, "sine"), planeMode="each", pictureAmount=0)
        alone = sum(heard(s, [n]) for n in TRIAD)
        unmatched.append(loud(alone) - loud(heard(dict(s, planeMode="chord"), TRIAD)))
    null("each note bent alone and summed - Each note with no match - is 2 dB louder than Chord through Mirror, Clip and Fold",
         all(d >= 2 for d in unmatched), str([round(d, 2) for d in unmatched]))

    # --- Soft ---
    saw = SOURCES["saw"]
    st0, st100 = stair(heard(dict(saw, planeSnap=5), [A3])), stair(heard(dict(saw, planeSnap=5, planeSoft=100), [A3]))
    check("Snap at Soft 100 has no stair left (at the floor, -60)", st100 <= -59.9, "%.1f" % st100)
    null("and at Soft nought it is a staircase", st0 > -40, "%.1f" % st0)
    small = dict(SOURCES["sine"], planeLimit=2, planeRadius=100, pictureAmount=0)
    f0, f100 = loud(heard(small, [A3])), loud(heard(dict(small, planeSoft=100), [A3]))
    plain = loud(heard(dict(small, planeLimit=0), [A3]))
    check("Soft makes Fold act sooner: a note inside the radius is louder through it at Soft 100", f100 > f0 + 1,
          "%.2f dB against %.2f" % (f100, f0))
    null("where the hard fold leaves it as it was", abs(f0 - plain) < 0.01, "%.3f dB against %.3f" % (f0, plain))
    for name, st in (("Clip", "clip"), ("Twist", "twist")):
        s = dict(saw, **stage(st, "saw"))
        same = float(np.abs(heard(dict(s, planeSoft=100), TRIAD) - heard(s, TRIAD)).max())
        check("%s takes no Soft: the same to the bit at 100" % name, same == 0, "largest difference %g" % same)
    s = dict(saw, **stage("mirror", "saw"))
    moved = float(np.abs(heard(dict(s, planeSoft=100), TRIAD) - heard(s, TRIAD)).max())
    null("while Mirror at 100 differs, so the comparison sees Soft", moved > 1e-3, "largest difference %g" % moved)
    # `bPlane`, as the page writes it, says the upper hand has something of its own in the rack.
    b = dict(saw, planeMirror=3, planeSoft=40, planeMode="each", layers="split", splitAt=60, bShape="ramp", bPlane=True, bPlaneSoft=0)
    lowS, highS = heard(b, [48]), heard(b, [72])
    lowN, highN = heard(dict(b, planeSoft=0), [48]), heard(dict(b, planeSoft=0), [72])
    check("each hand its own Soft: the upper hand's nought leaves its note as Soft nought plays it",
          float(np.abs(highS - highN).max()) == 0, "%g" % float(np.abs(highS - highN).max()))
    null("while the lower hand's 40 moves its own", float(np.abs(lowS - lowN).max()) > 1e-3, "%g" % float(np.abs(lowS - lowN).max()))

    # --- Dyad and Mono: no sum to go before ---
    for mode in ("dyad", "mono"):
        s = dict(BASE, shape="ramp", midiMode=mode, planeMirror=3, planeLimit=2, planeRadius=19)
        notes = [57, 64] if mode == "dyad" else [57]
        d = float(np.abs(heard(dict(s, planeMode="each"), notes) - heard(dict(s, planeMode="chord"), notes)).max())
        check("in %s Each note is Chord to the bit" % mode.title(), d == 0, "largest difference %g" % d)
    s = dict(SOURCES["saw"], planeMirror=3, planeLimit=2, planeRadius=19)
    d = float(np.abs(heard(dict(s, planeMode="each"), [57, 64]) - heard(dict(s, planeMode="chord"), [57, 64])).max())
    null("while in Poly the same two notes differ", d > 1e-3, "largest difference %g" % d)

    # --- the governor ---
    from pieces import budget as B
    go = lambda lines: B.Read(kit.run("budget_cpp", "\n".join(lines)))
    bend = {"shape": "ramp", "planeMirror": 3, "planeLimit": 2, "planeRadius": 0.3}

    def ask(cfg, n, layers=(0,)):
        return go(["gen 44100"] + B.setall(cfg, layers) + ["voices %d " % l + B.chord(48, n=n) for l in layers]
                  + ["run 128", "budget"]).budgets[0]
    one, four = ask(dict(bend, planeEach=1), 1), ask(dict(bend, planeEach=1), 4)
    plain1, plain4 = ask({"shape": "ramp"}, 1), ask({"shape": "ramp"}, 4)
    per = ((four["units"] - plain4["units"]) - (one["units"] - plain1["units"])) / 3
    check("Each note is counted a voice: three more voices cost three of kEachCost2 (27) more", abs(per - 27) < 1e-9,
          "%.3f a voice" % per)
    chord4 = ask(dict(bend), 4)
    cper = ((chord4["units"] - plain4["units"]) - (ask(dict(bend), 1)["units"] - plain1["units"])) / 3
    null("where Chord's bend costs nothing more a voice", abs(cper) < 1e-9, "%.3f a voice" % cper)
    # Five notes a hand, three copies each: 378 units bent at 2x, 175 stepped down.
    seven = ask(dict(bend, planeEach=1, unison=3), 5, (0, 1))
    print("    five notes a hand, three copies, Each note: %s" % seven)
    check("over the budget, Each note steps down to the base rate first and nothing else goes",
          seven["eachLate"] and seven["unison"] == [3, 3] and seven["silenced"] == 0, str(seven))
    cseven = ask(dict(bend, unison=3), 5, (0, 1))
    null("the same chord in Chord steps nothing down", not cseven["eachLate"] and not B.thinned(cseven), str(cseven))
    eight = ask(dict(bend, planeEach=1, unison=7), 8, (0, 1))
    check("and further over, the copies thin only once it has stepped down", eight["eachLate"] and eight["unison"][0] < 7,
          str(eight))
    fewer = ask(dict(bend, planeEach=1), 3)
    null("a chord that fits is not stepped down", not fewer["eachLate"] and fewer["eachAsked"], str(fewer))

    # --- latency ---
    def delay(setup):
        # After a block, so the stages' settings have reached the generator.
        return int(kit.render([["make", RATE, code(setup)], ["to", 0.05], ["read", "stagedelay"]])[-1]["stagedelay"][0])
    lat = {m: delay(dict(SOURCES["saw"], planeMirror=3, planeMode=m)) for m in ("chord", "each")}
    one_x = delay(dict(SOURCES["saw"], planeMirror=3, planeOS=1, planeMode="each"))
    check("the latency a host is told is the same in Chord and Each note", lat["chord"] == lat["each"], str(lat))
    null("and the Plane at 1x tells less", one_x != lat["each"], "%s against %s" % (one_x, lat["each"]))

    s = dict(SOURCES["saw"], planeTwist=5, atk=0, pictureAmount=0)
    tc, te = onset(heard(dict(s, planeMode="chord"), [A3])), onset(heard(dict(s, planeMode="each"), [A3]))
    te1 = onset(heard(dict(s, planeMode="each", planeOS=1), [A3]))
    check("a note comes out on the same sample in Chord and in Each note", tc == te, "%d and %d" % (tc, te))
    null("and 31 samples sooner with the Plane at 1x", te - te1 == 31, "%d" % (te - te1))

    # --- stepped down and back up, in a render ---
    # Eight saws of seven copies through a slight Twist (so the two modes make nearly one waveform and
    # the onset compares their timing alone): over the budget in Each note, so the bend goes to the
    # base rate - as late as at 2x, so the chord starts on the sample Chord's does - and comes back up
    # once six are let go and a note is struck (the governor asks again when the chord moves, as it
    # does for the unison's copies), its high-rate ring filled again rather than read stale.
    big = dict(SOURCES["saw"], planeTwist=5, oscUnison=7, atk=0, rel=60, pictureAmount=0)
    eight = [48, 51, 55, 58, 62, 65, 69, 72]
    def governed(mode):
        lines = ([["make", RATE, code(dict(big, planeMode=mode))], ["record", "prelimit", where], ["to", 0.2]]
                 + [["midi", 0x90, n, 100] for n in eight] + [["to", 0.8], ["read", "budget"]]
                 + [["midi", 0x80, n, 0] for n in eight[2:]] + [["to", 1.1], ["midi", 0x90, 60, 1], ["to", 1.4], ["read", "budget"],
                    ["record", "prelimit"]])
        rows = kit.render(lines)
        x = np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)
        return x, rows
    xe, re_ = governed("each")
    xc, _ = governed("chord")
    print("    budget while eight are held, and after six are let go: %s / %s" % (re_[0].get("budget"), re_[1].get("budget")))
    check("the render did what it is for: stepped down while eight were held, back up after six were let go",
          re_[0]["budget"][2] == "1" and re_[1]["budget"][2] == "0", "%s / %s" % (re_[0]["budget"], re_[1]["budget"]))
    # Within a sample: the 2x path is 31.5 samples late (two filters of 64 taps at twice the rate) and the
    # step down 31, the latency a host is told, so half a sample either way is in it by design.
    check("stepped down, a chord still starts within a sample of Chord's", abs(onset(xe) - onset(xc)) <= 1,
          "%d and %d" % (onset(xe), onset(xc)))
    # Coming back up: the note that moves the chord is struck at velocity 1, so it adds next to nothing,
    # and the two held notes' level just after is read against just before. An empty high-rate ring there
    # would fade them in over 64 of its samples - smooth, so no step shows it, but a dip in the level does.
    rms = lambda x, a, b: float(np.sqrt(np.mean(x[int(a * RATE):int(b * RATE)] ** 2)))
    keep = lambda x: rms(x, 1.1, 1.106) / rms(x, 1.09, 1.096)
    check("and coming back up as a note is struck, the held notes keep their level as Chord's do, to a decibel",
          keep(xe) >= keep(xc) * 10 ** (-1 / 20), "%.3f against %.3f" % (keep(xe), keep(xc)))

    # The oversampler alone (bend_cpp refill): back up from the base rate, its first 64 samples at 2x against
    # one that stayed at 2x throughout. In a render the held notes keep their level either way - a stale ring
    # holds the same notes from a moment before - so only the waveform shows it, and this reads the waveform.
    rf = kit.run_args("bend_cpp", "refill").split()
    refilled, bare, peak = float(rf[1]), float(rf[3]), float(rf[5])
    check("coming back up, the refilled ring gives the signal within 5% of its peak", refilled < 0.05 * peak,
          "%.4f against a peak of %.2f" % (refilled, peak))
    null("left as it was, the ring gives a fifth of the peak or more wrong", bare > 0.2 * peak, "%.4f" % bare)

    # --- a switch of mode mid-chord ---
    def jumps(setup, at=1.0, control=("planeMode", "each")):
        extra = [["to", at], ["control", *control]] if control[0] != "planeRadius" else [["to", at], ["slider", *control]]
        lines = script(setup, TRIAD, "prelimit", where, off=1.6, end=1.8, extra=extra)
        x = np.frombuffer(raw(lines), dtype=np.float32).reshape(-1, 2).astype(float)
        d = np.abs(np.diff(x, axis=0)).max(axis=1)
        i = int(at * RATE)
        return float(d[i - 50:i + 2000].max()), float(d[int(0.6 * RATE):i - 500].max())
    # A sine, whose own steps are small and steady, so a click stands out (a saw's own wrap is as big as one).
    s = dict(SOURCES["sine"], planeLimit=2, planeRadius=20, pictureAmount=0)
    near, steady = jumps(s)
    check("switching to Each note mid-chord steps no further than the chord does on its own", near <= 1.2 * steady,
          "%.4f against %.4f" % (near, steady))
    # The null: the measure sees a step where there is one - the fold's radius moved at once, which nothing glides.
    jump_near, jump_steady = jumps(s, control=["planeRadius", "60"])
    null("a radius moved at once mid-chord reads as a step past the chord's own", jump_near > 1.2 * jump_steady,
         "%.4f against %.4f" % (jump_near, jump_steady))
