"""The voices' budget, on the core: budgettest.py's numbers rows.

These were budgettest.py's on `?brain=js` until stage 5, step 3, batch 6 (14
Nov): the page's own `makeGeneratorCore` built in the browser, set by hand
(`core.set`, `core.set('voices', ...)`), its `core.budget` and its voices'
`cut` read back, and its blocks timed with `performance.now()` - the page's
JavaScript engine throughout. Here the core's own generator through
core/tests/tools/budget_cpp.cpp, which drives it the same way - a block of
any length, the voices laid on directly, the budget and each voice read back,
and a second of it timed natively - and the old library and the bank
restored into it by the core's own restoreSetup.

Before anything moved, the two governors were run side by side on the same
scripts (14 Nov): every row's case, budgettest's sweep of one to eight notes a
layer with everything on, the chords over releases, the caps, the 4 kHz drive
and the fade, and all 277 setups of the old library and the bank under a chord
of eight a layer and under a chord over five-second releases. The page's model
and the core's thinned the same voices in the same order at every load,
exactly: the same units to the last bit, the same copies, factor and held
notes let go, and the same voices cut, voice for voice. So the order and the
caps are the core's to hold now, and they are held here, each with its null.

What did not move cleanly is the model's fit. Its costs were fitted to the
page's JavaScript in milliseconds, and natively the core spends them
differently: the noise and the filter cost well under half of what the model
says (0.35 to 0.42 of the median), everything else 0.6 to 1.5. Both are on the
safe side - a feature costed dearer than it is gives up a copy early, one
costed cheaper is a glitch - so the check below holds the side that matters
(nothing cheaper in the model than on the machine, past 1.6 of the median)
and names the two it no longer holds on the other. Nothing was refitted then:
a refit changes what the instrument gives up under load, which is the owner's
to hear (web/docs/budget-on-the-core.md). On 17 Nov the owner heard it
(web/docs/listening/, "B") and four terms were refitted to the core as
WebAssembly, timed outside the pieces in node: the drawbars dearer, pink noise
and the filter cheaper. The pieces still time natively, the nearest they can;
the terms are held below by what the governor reads, and the cost of the
refit, a drawbar chord keeping fewer copies, by a chord.

The timing checks are the only ones in the pieces that read a clock - the
thread's own processor time since 20 Nov, not the wall, so another process
running meanwhile no longer counts as the instrument's cost. Since 1 Dec
each case is timed in rounds, since the machine's own speed moves with
nothing else running, and since 18 Dec each feature's case in turn with a
reference case in one process, so the two share the machine's seconds (the
model against the machine, below); the bounds are
wide (half of real time for a governed worst case that takes about a sixth);
on the wall clock a loaded machine moved the ratios by a tenth or two (morph
x7 1.54 of the median beside six busy loops, 1.34 alone, against 1.6), and on
the thread's own it reads as it does alone (README).
"""
import hashlib, json, math, os, re, subprocess

import numpy as np

from pieces.kit import INCLUDE
from pieces.rack import mutant

RATE = 44100
BH = (0.35875, 0.48829, 0.14128, 0.01168)
HERE = os.path.dirname(os.path.abspath(__file__))
LIBRARY = os.path.join(os.path.dirname(HERE), "scenarios", "library-p8f.json")
# How many rounds each timing is taken in; the timing checks read the median round.
ROUNDS = 11
# The case every feature's case is timed beside, in the same process and the same seconds (18 Dec).
REFERENCE = "sine"

# Everything on: the case that measured 1.7 seconds a second, on the page, ungoverned.
ALL = {"shape": "drawbars", "unison": 7, "fmIndex": 2, "syncRatio": 1.5, "subLevel": 0.5, "drive": 0.5,
       "fold": 0.3, "vcfType": 1, "vcfEnv": 2, "vcfTrack": 1, "crushBits": 6, "shapeOS": 4}

CASES = {
    "saw": {"shape": "ramp"}, "sine": {"shape": "sine"}, "pulse": {"shape": "pulse"},
    "morph": {"shape": "morph", "morph": 1.5}, "drawbars": {"shape": "drawbars"},
    "wavetable": {"shape": "wavetable"}, "drawn": {"shape": "drawn"}, "pink": {"shape": "pink"},
    "saw x7": {"shape": "ramp", "unison": 7}, "morph x7": {"shape": "morph", "morph": 1.5, "unison": 7},
    "drawbars x7": {"shape": "drawbars", "unison": 7}, "pulse x7": {"shape": "pulse", "unison": 7},
    "saw x7 fm": {"shape": "ramp", "unison": 7, "fmIndex": 2},
    "saw x7 sync": {"shape": "ramp", "unison": 7, "syncRatio": 1.5},
    "saw x7 ring sub": {"shape": "ramp", "unison": 7, "ringMix": 0.5, "subLevel": 0.5},
    "drive 2x": {"shape": "ramp", "drive": 0.5}, "drive 4x": {"shape": "ramp", "drive": 0.5, "shapeOS": 4},
    "filter": {"shape": "ramp", "vcfType": 1, "vcfEnv": 2},
    # Scan reading two tables a sample in every copy (24 Nov): `_scan` is budget_cpp's `scan` line.
    "saw scan": {"shape": "ramp", "_scan": 0.77}, "sine x7 scan": {"shape": "sine", "unison": 7, "_scan": 0.77},
    "plane 4x": {"shape": "ramp", "planeMirror": 3,
    "planeLimit": 1, "planeRadius": 0.3, "planeOS": 4},
    # Each note (30 Nov): the Plane's bend on every voice before the sum, at 2x and at 4x.
    "each 2x": {"shape": "ramp", "planeMirror": 3, "planeLimit": 2, "planeRadius": 0.3, "planeEach": 1},
    "each 4x": {"shape": "ramp", "planeMirror": 3, "planeLimit": 2, "planeRadius": 0.3, "planeEach": 1, "planeOS": 4},
    "everything": ALL,
}


def chord(base, hz=None, n=8, roles=None):
    """budgettest's chord: eight notes a minor third apart, the lowest drawn on
    X and the highest on Y, the rest inner - or the roles given."""
    out = []
    for k in range(8):
        f = hz * (1 + k / 8) if hz else 440 * 2 ** ((base + k * 3 - 69) / 12)
        role = roles[k] if roles else "x" if k == 0 else "y" if k == 7 else "u"
        out.append("%d/%r/1/%s" % (base + k * 3, f, role))
    return "+".join(out[:n])


def setall(cfg, layers=(0, 1)):
    lines = ["set %s %s %d" % (k, v, l) for l in layers for k, v in cfg.items() if not k.startswith("_")]
    return lines + (["scan %s" % cfg["_scan"]] if "_scan" in cfg else [])


class Read:
    """budget_cpp's lines: each `budget` as a dict, each `pool` as voices, each `heard` as samples."""
    def __init__(self, text):
        self.budgets, self.pools, self.heard, self.times, self.words = [], [], [], [], {}
        for line in text.split("\n"):
            w = line.split()
            if not w: continue
            if w[0] == "budget":
                v = [float(x) for x in w[1:]]
                self.budgets.append({"units": v[0], "asked": [int(v[1]), int(v[2])], "unison": [int(v[3]), int(v[4])],
                                     "askedFactor": int(v[5]), "factor": int(v[6]), "silenced": int(v[7]),
                                     "voices": [int(v[8]), int(v[9])],
                                     "eachAsked": len(v) > 10 and v[10] == 1, "eachLate": len(v) > 11 and v[11] == 1,
                                     "orbitThin": len(v) > 12 and v[12] == 1})
            elif w[0] == "pool":
                self.pools.append([dict(zip(("layer", "note", "held", "cut"), map(int, x.split(":")))) for x in w[1:]])
            elif w[0] == "heard": self.heard.append(np.array([float(x) for x in w[1:]]))
            elif w[0] == "time": self.times.append(float(w[1]))
            else: self.words[w[0]] = w[1:]


def off_grid(x, f0, top=10000):
    """The loudest thing off the harmonics of f0 below `top`, in dB under the
    loudest thing of all: what drive aliases back to. As drivetest.py and
    budgettest.py measured it."""
    x = np.asarray(x, dtype=float)
    i = np.arange(len(x))
    w = (BH[0] - BH[1] * np.cos(2 * np.pi * i / len(x)) + BH[2] * np.cos(4 * np.pi * i / len(x))
         - BH[3] * np.cos(6 * np.pi * i / len(x)))
    spec = np.abs(np.fft.rfft(x * w))
    hz = np.arange(len(spec)) * RATE / len(x)
    grid = np.zeros(len(spec), dtype=bool)
    grid[:6] = True
    k = 1
    while k * f0 < RATE / 2:
        grid |= np.abs(hz - k * f0) < 4 * RATE / len(x)
        k += 1
    return 20 * math.log10(max(spec[~grid & (hz < top)].max(), 1e-15) / spec.max())


def thinned(b, layered=True):
    return b["unison"][0] < b["asked"][0] or (layered and b["unison"][1] < b["asked"][1]) \
        or b["factor"] < b["askedFactor"] or b["silenced"] > 0


def script_file(kit, lines):
    """A budget_cpp script as a file of its own in the build directory, for --race."""
    text = "\n".join(lines) + "\n"
    path = os.path.join(os.path.dirname(kit.build("budget_cpp")), "race-%s.txt" % hashlib.sha1(text.encode()).hexdigest()[:12])
    with open(path, "w") as f: f.write(text)
    return path


def race(kit, paths, seconds):
    """Each script's case timed in turn in one process, a second each, for SECONDS
    each (budget_cpp --race): their processor milliseconds, in the order given."""
    out = subprocess.run([kit.build("budget_cpp"), "--race", "44100", str(seconds)] + paths,
                         check=True, capture_output=True, text=True).stdout
    return [float(x) for x in out.strip().split("\n")[-1].split()[1:]]


def run(kit):
    check, null = kit.check, kit.null
    go = lambda lines: Read(kit.run("budget_cpp", "\n".join(lines)))

    # --- the worst case, governed ---
    # A chord let go into long releases, and a second chord over them: thirty-two voices asked for.
    worst_lines = ["gen 44100"] + setall(ALL) + ["set releaseMs 5000 0", "set releaseMs 5000 1",
                   "voices 0 " + chord(36), "voices 1 " + chord(36), "run 4410",
                   "voices 0 " + chord(60), "voices 1 " + chord(60), "run 4410", "budget"]
    one_lines = ["gen 44100", "set shape sine", "voices 0 " + chord(48, n=1), "run 4410"]
    wb = go(worst_lines).budgets[0]
    # Timed in rounds, the two side by side in each, and judged by the median
    # of the rounds' ratios: see the model against the machine, below, for why
    # one timing of each, seconds apart, is not a measure.
    pairs = [(go(worst_lines + ["time 2"]).times[0], go(one_lines + ["time 2"]).times[0]) for _ in range(ROUNDS)]
    wms, one = min(w for w, _ in pairs), min(o for _, o in pairs)
    work = sorted(w / o for w, o in pairs)[len(pairs) // 2]
    print("    one second of it natively: %.1f ms (one sine voice %.2f ms, %.1f times, the median of %d rounds), the model's %.1f of 350; %s"
          % (wms, one, work, ROUNDS, wb["units"], wb))
    # On ?brain=js, the page's JavaScript under half of real time; here the
    # core natively. The site runs it as WebAssembly, slower than this, which
    # the pieces do not time.
    check("sixteen held notes and sixteen releasing, everything on, run in under half of real time",
          wms < 500, "%.1f ms" % wms)
    null("the clock reads the work: the worst case costs more than ten single sine voices", work > 10,
         "%.1f times, the median of %d rounds" % (work, ROUNDS))
    check("and the model says the budget holds", wb["units"] <= 350, str(wb["units"]))
    null("and the governor fills it: the same bound at half the budget goes red", not wb["units"] <= 175, str(wb["units"]))

    # --- the model against the machine ---
    def per_layer(cfg, k):
        b = go(["gen 44100"] + setall(cfg) + ["voices 0 " + chord(48, n=k), "voices 1 " + chord(48, n=k), "run 128", "budget"]).budgets[0]
        return b, not thinned(b)
    model, edges, scripts = {}, {}, {}
    for name, cfg in CASES.items():
        # As many voices a layer as the model leaves whole, so what is timed is what was asked.
        per = 1
        for k in range(1, 9):
            if not per_layer(cfg, k)[1]: edges[name] = k; break
            per = k
        scripts[name] = ["gen 44100"] + setall(cfg) + ["voices 0 " + chord(48, n=per), "voices 1 " + chord(48, n=per), "run 4410"]
        b = go(scripts[name] + ["budget"]).budgets[0]
        model[name] = {"per": per, "units": b["units"], "whole": not thinned(b), "rounds": []}
    # Timed in rounds, every case once a round in an order turned each round,
    # each case's time over its round's median: the ratio is the median of
    # those over the rounds. Until 1 Dec each case was timed once, the best of
    # five seconds in a process of its own, and about half of all runs put some
    # case past 1.6, a different one each time, because this machine's speed is
    # not one speed. Rounds outvoted that, but a round takes a minute, and the
    # speed's states last seconds (18 Dec): a processor runs at its speed or
    # about half of it, for a second or for fifteen, whatever runs on it, as
    # another tenant takes the core under it, which no clock inside the machine
    # can leave out. So a case and the median it was read against were timed in
    # different states, and the more of a run's seconds were slow, the further
    # the readings moved: pulse read 1.33 to 1.52 over ten runs alone, and 1.63
    # once in a full run on 17 Dec. Now each case is timed in turn with
    # REFERENCE in one process, a second of each and then another
    # (budget_cpp --race), so the two live through the same seconds and the
    # case's time over the reference's is the ratio of their work whatever the
    # state; the rounds' median is then taken of those. Pulse reads 1.38 to
    # 1.43 over six runs. Taken together in one process the cases read as
    # alone, to the least millisecond (web/README.md, "The budget check inside
    # a full core run").
    names = list(CASES)
    paths = {name: script_file(kit, scripts[name]) for name in names}
    for r in range(ROUNDS):
        turn = names[r % len(names):] + names[:r % len(names)]
        per_unit = {}
        for name in (turn if r % 2 == 0 else turn[::-1]):
            mine, ref = race(kit, [paths[name], paths[REFERENCE]], 2)
            per_unit[name] = mine / ref / model[name]["units"]
            model[name]["ms"] = min(model[name].get("ms", 1e300), mine / 2)
        mid_r = sorted(per_unit.values())[len(per_unit) // 2]
        for name in names:
            model[name]["rounds"].append(per_unit[name] / mid_r)
    ratios = {k: sorted(v["rounds"])[len(v["rounds"]) // 2] for k, v in model.items()}
    mid = sorted(v["ms"] / v["units"] for v in model.values())[len(model) // 2]
    for k, v in model.items():
        print("    %-16s %d a layer  %7.2f ms  model %6.1f   %.2f of the median (rounds %.2f to %.2f)"
              % (k, v["per"], v["ms"], v["units"], ratios[k], min(v["rounds"]), max(v["rounds"])))
    print("    a unit is %.3f ms of work a second, natively (the median case, a second's average beside %s)" % (mid, REFERENCE))
    check("every case was measured as asked, the governor leaving it whole", all(v["whole"] for v in model.values()),
          str([k for k, v in model.items() if not v["whole"]]))
    # Its null: a voice more than the probe kept, where it stopped short of
    # eight, is thinned - so the probe found the edge rather than a case that
    # never thins.
    over = {k: per_layer(CASES[k], e)[1] for k, e in edges.items()}
    null("a voice a layer past where the probe stopped is thinned", len(over) >= 3 and not any(over.values()),
         "%d cases stopped short of eight: %s" % (len(over), sorted(over)))
    # On ?brain=js both sides, from half to 1.6 times the median, on the
    # page's JavaScript milliseconds. Natively the noise and the filter read
    # 0.35 to 0.42, costed dearer than they are: the safe side, which only
    # gives up a copy early. The side that glitches is held; the other is
    # named and recorded, not refitted (web/docs/budget-on-the-core.md).
    cheap = {k: round(r, 2) for k, r in ratios.items() if r > 1.6}
    dear = {k: round(r, 2) for k, r in ratios.items() if r < 0.5}
    print("    costed dearer than the core spends, under half the median: %s" % dear)
    check("no feature is costed cheaper than the core spends on it, past 1.6 times the median", cheap == {}, str(cheap))
    wrong = ratios["morph"] * model["morph"]["units"] / model["saw"]["units"]
    null("the same rule goes red on a model that costs the morph as a saw", wrong > 1.6, "%.2f of the median" % wrong)

    # --- the four terms refitted to the core as WebAssembly (17 Nov) ---
    # The owner's call from the listening page (web/docs/budget-on-the-core.md):
    # one drawbar copy 5.5 to 9.8, each of seven 5.3 to 7.8, pink noise 3 to
    # 1.9 and the voice filter 4 to 1.4, read here off the governor's own
    # units for the cases above (a voice's units, the base of 2.5 with them),
    # so a term moved back, or moved again without this, fails by name. Each
    # null is the term the model had before, which the same reading refuses.
    unit = lambda k: model[k]["units"] / (2 * model[k]["per"])
    terms = {"drawbars, one copy": unit("drawbars") - 2.5, "drawbars, each of seven": (unit("drawbars x7") - 2.5 - 2.3) / 7,
             "pink noise": unit("pink") - 2.5, "the voice filter": unit("filter") - unit("saw")}
    fitted = {"drawbars, one copy": 9.8, "drawbars, each of seven": 7.8, "pink noise": 1.9, "the voice filter": 1.4}
    before = {"drawbars, one copy": 5.5, "drawbars, each of seven": 5.3, "pink noise": 3, "the voice filter": 4}
    near = lambda a, b: abs(a - b) < 1e-6
    print("    the refitted terms, read off the governor: %s" % {k: round(v, 3) for k, v in terms.items()})
    check("the governor costs the four refitted terms as fitted to the core in WebAssembly",
          all(near(terms[k], fitted[k]) for k in fitted), str(terms))
    null("the same reading refuses the terms as they were fitted to the page's JavaScript",
         not any(near(terms[k], before[k]) for k in before), str(before))
    # What it costs, as the owner heard it: a drawbar chord with seven copies,
    # four notes a hand, keeps four or five copies a hand where it kept seven.
    keys = lambda ns: "+".join("%d/%r/1/%s" % (n, 440 * 2 ** ((n - 69) / 12), "x" if i == 0 else "y" if i == len(ns) - 1 else "u")
                               for i, n in enumerate(ns))
    organ = go(["gen 44100"] + setall({"shape": "drawbars", "unison": 7}) + ["voices 0 " + keys([48, 52, 55, 59]),
               "voices 1 " + keys([64, 67, 71, 74]), "run 128", "budget"]).budgets[0]
    print("    a drawbar chord of four a hand with seven copies: %s" % organ)
    check("a drawbar chord of four a hand at seven copies keeps four or five a hand, and no note goes",
          all(4 <= u <= 5 for u in organ["unison"]) and organ["silenced"] == 0, str(organ))
    null("under the model as it was it kept all seven, which the same bound refuses",
         not all(4 <= u <= 5 for u in [7, 7]))

    # --- what is given up, and in what order ---
    order = []
    for k in range(1, 9):
        r = go(["gen 44100"] + setall(ALL) + ["voices 0 " + chord(48, n=k), "voices 1 " + chord(60, n=k), "run 128", "budget", "pool"])
        order.append(dict(r.budgets[0], k=k, pool=r.pools[0]))
    for o in order:
        print("    %d a layer: %dx, unison %s, %d held let go" % (o["k"], o["factor"], o["unison"], o["silenced"]))
    check("one note a layer, everything on, gives up nothing",
          order[0]["factor"] == 4 and order[0]["unison"] == [7, 7] and order[0]["silenced"] == 0, str(order[0]))
    null("and two a layer do give something up", thinned(order[1]), str(order[1]))
    check("unison is only thinned once the four times has gone",
          all(o["factor"] == 2 for o in order if o["unison"] != [7, 7]), str([(o["k"], o["factor"], o["unison"]) for o in order]))
    null("the same rule goes red on the sweep read with the four times kept where unison thinned",
         not all(4 == 2 for o in order if o["unison"] != [7, 7]))
    check("a held note is only let go once unison is down to one on both layers",
          all(o["unison"] == [1, 1] for o in order if o["silenced"] > 0), str([(o["k"], o["unison"], o["silenced"]) for o in order]))
    null("the same rule goes red on the sweep read with the copies as asked where notes were let go",
         not all(o["asked"] == [1, 1] for o in order if o["silenced"] > 0))
    # The oldest of a rank goes first. The voices are born in the order they
    # are laid on, A's chord and then B's, which is the order budget_cpp
    # lists them in, so the inner voices let go are the first of the inner
    # voices listed and none kept comes before one let go.
    full = order[-1]["pool"]
    inner8 = [v["cut"] for v in full if not ((v["layer"] == 0 and v["note"] in (48, 69)) or (v["layer"] == 1 and v["note"] in (60, 81)))]
    first = lambda cuts: 0 < sum(cuts) < len(cuts) and cuts == sorted(cuts, reverse=True)
    check("of the inner notes, the oldest are let go first", first(inner8), str(inner8))
    null("the same rule on the newest first goes red", not first(inner8[::-1]))
    check("each stage is reached somewhere between one note a layer and eight",
          any(o["factor"] == 2 for o in order) and any(o["unison"] != [7, 7] for o in order)
          and any(o["silenced"] > 0 for o in order), str(order[-1]))

    # An outline note only once every inner one has gone. On ?brain=js this
    # was "a drawn note only once every undrawn one has gone", read as a voice
    # with both gains at nought - which no voice has had since P4 drew the
    # inner voices too, so it held of nothing (all() over no undrawn voice).
    # Here the governor's own rule, inner before outline, on a chord with
    # more outline voices than budgettest's had, so that some outline does go.
    roles = ["x", "y", "x", "u", "y", "x", "u", "y"]
    inner = {(0, 48 + 3 * k) for k in range(8) if roles[k] == "u"} | {(1, 60 + 3 * k) for k in range(8) if roles[k] == "u"}
    r = go(["gen 44100"] + setall(ALL) + ["voices 0 " + chord(48, roles=roles), "voices 1 " + chord(60, roles=roles), "run 128", "pool"])
    pool = r.pools[0]
    outline_cut = [v for v in pool if v["cut"] and (v["layer"], v["note"]) not in inner]
    inner_left = [v for v in pool if not v["cut"] and (v["layer"], v["note"]) in inner]
    print("    with four inner notes in sixteen: %d outline let go, %d inner left" % (len(outline_cut), len(inner_left)))
    check("and an outline note only once every inner one has gone", outline_cut != [] and inner_left == [],
          "%d outline cut, %d inner left" % (len(outline_cut), len(inner_left)))
    null("the same rule with inner and outline swapped goes red",
         not ([v for v in pool if v["cut"] and (v["layer"], v["note"]) in inner] != [] and [v for v in pool if not v["cut"] and (v["layer"], v["note"]) not in inner] == []))

    # Two chords over releases: one layer without the shaper, where letting
    # some releases go is enough, and both with everything, where every
    # release goes and held notes after them.
    tails = []
    for both in (False, True):
        cfg = dict(ALL) if both else dict(ALL, drive=0, fold=0)
        r = go(["gen 44100"] + setall(cfg) + ["set releaseMs 5000", "voices 0 " + chord(36), "run 2205", "voices 0 " + chord(60)]
               + (["voices 1 " + chord(48)] if both else []) + ["run 64", "pool", "budget"])
        v = r.pools[0]
        tails.append({"released": sum(1 for x in v if not x["held"]), "releasedCut": sum(1 for x in v if not x["held"] and x["cut"]),
                      "heldCut": sum(1 for x in v if x["held"] and x["cut"]), "silenced": r.budgets[0]["silenced"]})
    print("    a chord over the releases of the last, on one layer and on two: %s" % tails)
    check("releases in flight go first: with some let go, no held note is",
          tails[0]["released"] == 8 and 0 < tails[0]["releasedCut"] < 8 and tails[0]["heldCut"] == 0, str(tails[0]))
    check("and a held note goes only once every release has",
          tails[1]["releasedCut"] == tails[1]["released"] == 8 and tails[1]["heldCut"] > 0, str(tails[1]))
    # What the readout calls "held notes let go" is the budget's count, so
    # releases cut must not be in it: a player told a held note went when
    # only tails had would go looking for a fault.
    check("and the budget counts only held notes as let go, not the releases it cut",
          tails[0]["silenced"] == 0 and tails[1]["silenced"] == tails[1]["heldCut"], str(tails))
    null("a count of every voice cut would say so on the first run", tails[0]["releasedCut"] > 0)
    null("the first rule goes red on the second run, where held notes do go",
         not (tails[1]["released"] == 8 and 0 < tails[1]["releasedCut"] < 8 and tails[1]["heldCut"] == 0))

    # Given up means given up, not only reported: a hard drive on a 4 kHz
    # note, as a chord of voices all on it and all in step. Two keep the four
    # times and alias at drivetest's -46 dB; twelve are over the budget and
    # have to be at twice, -30. A core that reported twice and ran four would
    # read -46 both times.
    drive = {}
    for count in (2, 12):
        v = "+".join("%d/4000/1/u" % (40 + k) for k in range(count))
        r = go(["gen 44100", "set shape sine", "set drive 0.8", "set shapeOS 4", "set amp 0.05", "voices 0 " + v, "run 4410", "heard 44100", "budget"])
        drive[count] = (off_grid(r.heard[0], 4000), r.budgets[0])
    few, many = drive[2][0], drive[12][0]
    print("    two driven voices at 4 kHz: %dx, %.1f dB; twelve: %dx, %.1f dB" % (drive[2][1]["factor"], few, drive[12][1]["factor"], many))
    check("two voices keep the four times and alias as it does, under -44 dB", drive[2][1]["factor"] == 4 and few < -44, "%.1f dB" % few)
    check("twelve are held to twice, and alias as twice does - the governor's choice is the one that runs",
          drive[12][1]["factor"] == 2 and drive[12][1]["silenced"] == 0 and -36 < many < -26, "%.1f dB" % many)
    null("the two measures are told apart: twelve at twice do not pass two's -44 dB", not many < -44, "%.1f dB" % many)

    # --- the caps come down on their own and go up only when asked ---
    r = go(["gen 44100"] + setall({"shape": "ramp", "unison": 7, "fmIndex": 2, "syncRatio": 1.5})
           + ["set releaseMs 150", "voices 0 " + chord(36), "run 2205", "voices 0 " + chord(60), "run 128", "budget",
              # The releases die away over the next half second; the chord is
              # the same. Then one block more, since the budget is asked once
              # a block: read straight after, a cap that rose the moment they
              # went passed.
              "run 22050", "run 128", "budget",
              # The same chord, struck again: a chord change, so the caps are free.
              "voices 0 " + chord(60), "run 128", "budget",
              # And a setting moved, down and back up, with the chord held.
              "voices 0 " + chord(36), "run 128", "voices 0 " + chord(60), "run 128", "budget",
              "run 22050", "set unison 5", "run 128", "set unison 7", "run 128", "budget"])
    crowded, after, struck, again, moved = r.budgets
    print("    crowded %d, after %d (%d voices), struck %d, crowded again %d, moved %d"
          % (crowded["unison"][0], after["unison"][0], after["voices"][0], struck["unison"][0], again["unison"][0], moved["unison"][0]))
    check("with releases in flight, the chord has fewer copies than it asked for", crowded["unison"][0] < 7, str(crowded))
    check("and keeps them as the releases die away under the same chord",
          after["voices"][0] == 8 and after["unison"][0] == crowded["unison"][0], str(after))
    null("the releases had gone, so the cap could have crept back", after["voices"][0] < crowded["voices"][0], str(crowded["voices"]))
    check("striking the chord again gives them back", struck["unison"][0] > crowded["unison"][0], str(struck))
    check("and so does moving the unison asked for", again["unison"][0] < moved["unison"][0], str((again, moved)))

    # --- a note let go fades ---
    # Sines at one to two hertz barely move from one sample to the next, so
    # a step is plain. Folded at four times with seven copies and FM, it is
    # dear enough that a chord over releases has some let go.
    cfg = {"shape": "sine", "unison": 7, "fmIndex": 1, "fold": 0.3, "shapeOS": 4, "vcfType": 1, "vcfCutoff": 2000,
           "releaseMs": 10000, "attackMs": 200}
    r = go(["gen 44100"] + ["set %s %s" % kv for kv in cfg.items()]
           + ["voices 0 " + chord(36, 1), "run 13230", "voices 0 " + chord(60, 1.3), "heard 64", "pool", "heard 2141", "heard 2205"])
    cut = sum(1 for v in r.pools[0] if v["cut"])
    heard = np.concatenate(r.heard[:2])
    most, steady = float(np.max(np.abs(np.diff(heard)))), float(np.max(np.abs(np.diff(r.heard[2]))))
    print("    %d let go; largest move a sample %.4f, then %.4f" % (cut, most, steady))
    check("a chord over releases has some let go", cut > 0, str(cut))
    # Faded over ten milliseconds, the voices move the sum by 0.002 a sample
    # at most; cut in one sample, by what they were worth, 0.3 or more.
    check("and the sum never steps as they go: its largest move a sample stays under 0.01", most < 0.01, "%.4f" % most)
    # The null: the same voices cut in one sample, by what the fade removed -
    # the largest the let-go voices together were worth in a sample.
    gone = go(["gen 44100"] + ["set %s %s" % kv for kv in cfg.items()]
              + ["voices 0 " + chord(36, 1), "run 13230", "heard 1"]).heard[0]
    null("a cut in one sample would step by what the voices were worth, far past 0.01", float(np.max(np.abs(gone))) > 0.01,
         "%.3f" % float(np.max(np.abs(gone))))

    # --- ordinary playing ---
    # The old library, from before P8g, and then the bank: the old one is the
    # widest set of real setups there is, and the bank is what is played now,
    # each restored by the core's own restoreSetup. On ?brain=js each was
    # loaded on the page and its genSettings copied into a fresh page core;
    # here the setup goes into the core whole. The page's scan copied the
    # generator's fields and no routings, so a routing onto FM, sync or the
    # shaper, which the model costs, was never counted; that check is kept as
    # it was, and a second, with each setup's routings from the core's own
    # matrix, holds the bank, which is what is played now. With routings one
    # setup of the old library does give something up (Glass pad: its
    # env.note>gen.fm makes both hands' five copies four), which the page's
    # brain did too and the page's scan could not see.
    with open(LIBRARY, encoding="utf-8") as f:
        library = json.load(f)
    loads = [("c:" + name, "setup " + json.dumps(setup)) for _, entries, _ in library for name, setup, *_ in entries]
    bank = int(subprocess.run([kit.build("budget_cpp"), "--bank"], check=True, capture_output=True, text=True).stdout)
    loads += [("b:%d" % k, "preset %d" % k) for k in range(bank)]
    seen, shapes, governed, routed, dearest, four = 0, set(), [], [], (0, ""), []
    for name, load in loads:
        info = go([load, "shape", "layered"])
        if "shape" not in info.words: continue
        layered = info.words["layered"] == ["1"]
        played = ["voices 0 " + chord(48)] + (["voices 1 " + chord(60)] if layered else []) + ["run 128", "budget"]
        b = go([load] + played).budgets[0]
        if thinned(go([load, "routes"] + played).budgets[0], layered): routed.append(name)
        seen += 1; shapes.add(info.words["shape"][0])
        if b["units"] > dearest[0]: dearest = (b["units"], name)
        if thinned(b, layered): governed.append(name)
        # Four notes in one hand, the routings counted (4 Dec): the least a player asks of a sound.
        if thinned(go([load, "routes", "voices 0 " + chord(48, n=4), "run 128", "budget"]).budgets[0], False): four.append(name)
    print("    %d setups, %d shapes among them; the dearest %s at %.1f" % (seen, len(shapes), dearest[1], dearest[0]))
    # The shapes counted because the first version of this scan, on the
    # page, loaded each preset by its bare name, found none of them, and
    # measured the default tone 169 times - passing, whatever the budget was.
    check("the scan read the presets it names: more than a hundred, in more than six shapes",
          seen > 100 and len(shapes) > 6, "%d, %d shapes" % (seen, len(shapes)))
    check("no preset gives anything up under a chord of eight on each layer it plays", governed == [], str(governed[:6]))
    check("no preset, of the bank or the old library, gives anything up at four notes in one hand, its routings counted",
          four == [], str(four[:6]))
    print("    with their routings: %s give something up" % routed)
    check("and the bank gives nothing up with its routings counted too", [n for n in routed if n.startswith("b:")] == [], str(routed))
    null("with its routings counted, the old library's Glass pad does give something up, so the count can see one",
         "c:Glass pad" in routed, str(routed))
    # Its null: the dearest preset, with two copies more a layer than it asks,
    # is given up on - so the scan's chord is near enough the budget to fail.
    dear_load = dict(loads)[dearest[1]]
    r = go([dear_load, "layered", "voices 0 " + chord(48), "voices 1 " + chord(60), "set unison 7", "set unison 7 1",
            "set drive 0.5", "set drive 0.5 1", "run 128", "budget"])
    null("the dearest preset with seven copies and drive on both layers is thinned", thinned(r.budgets[0]), str(r.budgets[0]))

    # The rack's costs (R4, 3 Dec; refitted 4 Dec, rack_places.h): each type's module timed alone in its plain
    # mode on a held chord, in one hand and in two, and all six on in one and in two, each beside the same
    # hands with nothing in the rack on and the Plane's own pass at 2x, which the governor costs 30 a pass - so
    # a case's cost in the governor's units is 60 times its time over the Plane's (whose rig, the drawn pair and
    # the heard, is two passes). Read inside a round, as above, so a round and the times it is judged by share
    # the machine's state. What the governor asks of each case is read off it, the case's units over the same
    # hands bare. Held to the side every other term is held to - nothing cheaper in the model than on the
    # machine, past 1.6 of what is measured - and, for the whole rack, to its measure: one of each asks the
    # governor what one of each costs, within 0.8 to 1.5, where the lump of 5.3 it asked until 4 Dec was a tenth.
    EQ = {"eqOn": True, "eqLow": 30, "eqMid": 30, "eqHigh": 30}
    parts = {"space": {"spaceWidth": 130}, "eq": EQ, "phaser": {"phaserMix": 50}, "chorus": {"chorusMix": 50},
             "delay": {"delayMix": 50}, "reverb": {"reverbMix": 50}}
    six = {}
    for v in parts.values(): six.update(v)
    # The heavy rack (4 Dec): every effect on and a further delay, a three-copy saw in Poly, in two hands.
    heavy = {"v": 17, "shape": "ramp", "midiMode": "poly", "oscUnison": 3, "rack": "pl1 sp1 eq1 ph1 ch1 dl1 dl2 rv1",
             "sp1.width": 130, "eq1.on": True, "eq1.low": 30, "eq1.mid": 30, "eq1.high": 30, "ph1.mix": 50, "ch1.mix": 50,
             "dl1.mix": 40, "dl2.mix": 30, "dl2.ms": 500, "rv1.mix": 30}
    bare = {k: v for k, v in heavy.items() if not k.startswith(("sp1", "eq1", "ph1", "ch1", "dl", "rv"))}
    bare["rack"] = "pl1 sp1 eq1 ph1 ch1 dl1 rv1"
    bare.update({"dl1.mix": 0, "rv1.mix": 0, "ph1.mix": 0, "ch1.mix": 0})
    # A chord of up to twelve a hand, minor thirds up (chord() stops at eight), the outer two drawn.
    wide = lambda base, n: "+".join("%d/%r/1/%s" % (base + 3 * k, 440 * 2 ** ((base + 3 * k - 69) / 12), "x" if k == 0 else "y" if k == n - 1 else "u")
                                    for k in range(n))
    hands = lambda n, two: ["voices 0 " + wide(36, n)] + (["voices 1 " + wide(60, n)] if two else [])
    rack_cases = {"base": ("setup", {}, 1), "plane2x": ("setup", {"planeMirror": 1, "planeOS": 2}, 1), "base2": ("setup", {}, 2)}
    for k, f in parts.items(): rack_cases[k] = ("setup", f, 1); rack_cases[k + "2"] = ("setup", f, 2)
    rack_cases["six"] = ("setup", six, 1); rack_cases["six2"] = ("setup", six, 2)
    rack_cases["heavybare"] = ("code", bare, 2); rack_cases["heavy"] = ("code", heavy, 2)
    # A further reverb beside its first in two hands: the dearest further module measured (rack_places.h).
    rv = lambda r: {"v": 17, "shape": "sine", "midiMode": "poly", "rack": r, "rv1.mix": 50, "rv2.mix": 50}
    rack_cases["rvone"] = ("code", rv("pl1 rv1"), 2); rack_cases["rvfurther"] = ("code", rv("pl1 rv1 rv2"), 2)
    def rack_script(case, tail):
        how, f, n = case
        body = dict({"shape": "sine"}, **f) if how == "setup" else f
        return [how + " " + json.dumps(body)] + (["voices 0 " + chord(48, n=3)] + (["voices 1 " + chord(60, n=3)] if n == 2 else [])
                                                 if how == "setup" or f.get("shape") == "sine" else hands(1, True)) + ["run 512", "budget"] + tail
    against = lambda n: "heavybare" if n == "heavy" else "rvone" if n == "rvfurther" else "base2" if n.endswith("2") else "base"
    asked = {}
    for n, case in rack_cases.items():
        asked[n] = go(rack_script(case, [])).budgets[0]["units"]
    rack_names = list(rack_cases)
    rack_rounds = {n: [] for n in rack_names if n not in ("base", "plane2x", "base2", "heavybare", "rvone")}
    best = {}
    for r in range(ROUNDS):
        turn = rack_names[r % len(rack_names):] + rack_names[:r % len(rack_names)]
        t = {n: go(rack_script(rack_cases[n], ["time 3"])).times[0] for n in (turn if r % 2 == 0 else turn[::-1])}
        for n in rack_rounds: rack_rounds[n].append(60 * (t[n] - t[against(n)]) / max(1e-9, t["plane2x"] - t["base"]))
        for n in t: best[n] = min(best.get(n, 1e300), t[n])
    # The measure is each case at its best over the rounds, against the Plane's pass at its best (16 Dec), not
    # the median of the rounds' own ratios. A round's ratio divides by a difference of two short times, the
    # Plane at 2x less the base, about 20 against 16; one slow reading of either under load shrinks or swells
    # it, and the ratio grows without bound as it shrinks, so the rounds' spread is lopsided upward and their
    # median with it. On a busy machine (three of four processors held by busy loops) the median read the heavy
    # rack at 226 where it reads 206 to 213 alone, with single rounds at 440 to 1455, and put the measure a note
    # early: "measure 6, governor 7", the failure of 15 Dec's full run, with no change to the governor. A load
    # only ever adds time, so the least each case took is the reading nearest the machine unloaded, and every
    # case's best comes from the same fast state, which the reason for rounds (above) wants. The same three runs
    # read 205.7, 205.7 and, loaded, 207.8. The rounds' own ratios are still printed, as their spread.
    rack_med = {n: 60 * (best[n] - best[against(n)]) / max(1e-9, best["plane2x"] - best["base"]) for n in rack_rounds}
    model = {n: asked[n] - asked[against(n)] for n in rack_rounds}
    for n, v in rack_rounds.items():
        print("    rack %-9s %6.1f measured at its best (rounds %.1f to %.1f), %6.1f asked of the governor, %.2f of it"
              % (n, rack_med[n], min(v), max(v), model[n], rack_med[n] / model[n]))
    rack_cheap = {n: round(rack_med[n] / model[n], 2) for n in rack_med if rack_med[n] > 1.6 * model[n]}
    check("no rack case is costed cheaper than the core spends on it, past 1.6 times what is measured: each type alone, all six, "
          "one hand and two, a further reverb, and the heavy rack", rack_cheap == {}, str(rack_cheap))
    rack_quarter = {n: rack_med[n] / (model[n] / 4) for n in rack_med}
    null("the same rule goes red on a model a quarter of what the governor asks", any(v > 1.6 for v in rack_quarter.values()),
         str({n: round(v, 2) for n, v in rack_quarter.items()}))
    check("and every case measured costs something, so the times read the modules", all(v > 1 for v in rack_med.values()), str(rack_med))
    whole = {n: model[n] / rack_med[n] for n in ("six", "six2")}
    check("one of each asks the governor what one of each costs, one hand and two: within 0.8 to 1.5 of the measure",
          all(0.8 <= v <= 1.5 for v in whole.values()), str({n: round(v, 2) for n, v in whole.items()}))
    lump = {"six": 2 * 5.3 / rack_med["six"], "six2": 4 * 5.3 / rack_med["six2"]}
    null("the lump of 5.3 a pass the governor asked until 4 Dec is read far under it", not any(0.8 <= v <= 1.5 for v in lump.values()),
         str({n: round(v, 2) for n, v in lump.items()}))

    # Where the heavy rack gives way (4 Dec): in two hands, the chord grown a note a hand at a time, the governor's
    # first step down. Until 20 Dec it was held against where a measure said the budget ran out - the heavy rack's
    # best time over the rounds, in the Plane's units, added to what the governor asks of the voices. That measure
    # moved from 176.9 to 224.4 on one cloud machine with nothing else running, and raced against a reference by a
    # third in four hours, as the rack's memory slows more than the Plane's arithmetic under a busy neighbour
    # (web/README.md, "The budget check inside a full core run"): across the notes it decides between, so it failed
    # a governor that was right and passed one a tenth cheap. The owner's call (20 Dec): here the governor is held
    # to its own costs, exactly - no later than they say the budget runs out, and at most two notes early - which a
    # governor thinning out of step with its costs fails; its costs are held to the core by the 1.6 rule above;
    # and whether 350 units is real time is measured where a computer's speed holds, by
    # core/tests/tools/budget_headroom.py, step 10 of plugin/MAC.md's Logic checklist. What this machine cannot
    # see: the rack's cost wrong by less than the 1.6 rule allows, and the budget's headroom on any computer.
    def first_given(exe_):
        for n in range(1, 13):
            b = Read(subprocess.run([exe_, kit_script(["code " + json.dumps(heavy)] + hands(n, True) + ["run 128"] * 4 + ["budget"])],
                                    check=True, capture_output=True, text=True).stdout).budgets[0]
            if thinned(b): return n
        return 13
    def kit_script(lines):
        path = os.path.join(os.path.dirname(kit.build("budget_cpp")), "heavy-%s.txt" % abs(hash(tuple(lines))))
        with open(path, "w") as f: f.write("\n".join(lines) + "\n")
        return path
    voices = [go(["code " + json.dumps(bare)] + hands(n, True) + ["run 128"] * 4 + ["budget"]).budgets[0]["units"] for n in range(1, 13)]
    says = next((n for n in range(1, 13) if voices[n - 1] + model["heavy"] > 350), 13)
    gov = first_given(kit.build("budget_cpp"))
    print("    the heavy rack in two hands: the governor asks %.1f for it, so by its own costs the budget runs out at %d notes a hand; "
          "it first steps down at %d" % (model["heavy"], says, gov))
    follows = lambda g: says - 2 <= g <= says
    check("the heavy rack in two hands: the governor steps down no later than its own costs say the budget runs out, and at most two notes a hand early",
          follows(gov), "its costs %d, governor %d" % (says, gov))
    null("a governor one note a hand later is refused by the same clause", not follows(gov + 1), "its costs %d, governor %d" % (says, gov + 1))
    # And a real one: the same costs, thinned against a budget of 372 rather than 350.
    loose = mutant(kit, "budget-372", "generator.h", "kVoiceBudget = 350;", "kVoiceBudget = 372;", "budget_cpp")
    late = first_given(loose)
    null("a governor that thins against 372 rather than its 350 steps down a note late, which the clause refuses (%d)" % late,
         late == gov + 1 and not follows(late), str(late))
