"""The rack as a list of instances (the free rack's R1, 1 Dec;
web/docs/free-rack.md): `rack`, instance fields (`dl1.mix`, `dl1.mix.b`),
the version-17 pass that writes them, and the core's Plane split into stages
run in the rack's order. R1 changes no sound, so most of what is checked is
"the same to the bit", against hashes the core at testing 8c1e942 - the last
before the split - made of the same scripts (rack.json), all seven made again
21 Dec from the core with the heard limiter opened settled (the owner's, 15
Dec; metering.py), which moves every sound's first 0.35 s a little and no
order or default against another. What would go wrong,
and what is checked for it, each with its null:

- An old order no longer what it was. Each of the six orders of the phaser,
  chorus and delay (`fxOrder`), as a version-16 code and as the version-17
  setup with that `rack` string and instance fields, on an asymmetric
  figure - a diagonal line, both channels one signal, through a phaser in
  quadrature, a chorus, a delay, the Plane's twist and mirror and Space's
  turn, never a circle, which no reordering of linear stages could show -
  is the hash fxOrder's index made on the old build. The null: the six
  hashes all differ, so the reading can see an order.
- A rack with nothing changed not today's: the setup with no `rack`, and with
  RACK_DEFAULT written out, are the old default to the bit. The null: one
  module left out of the rack differs.
- A Plane not pinned at the top (decision 9): "sp1 eq1 pl1 ph1 ch1 dl1 rv1"
  plays as today's default. The null: a core with the pin taken out
  (setup.h's stable_partition) plays it differently.
- An instance's number not its name: `dl2` with its own fields is `dl1`
  with the same, to the bit; the null, `dl2.mix` beside a rack holding
  `dl1`, reaches nothing and differs. And a field of an instance the rack
  does not hold is ignored: the null, the same field with the instance in.
- A routing not landing on its instance: `fx.dl1.mix` in a version-17 setup,
  and a hand's routings text in today's names (`gen.echo`, as the face sends
  until its own batch and as an old project's hands keep it), are `gen.echo`
  in the version-16 code to the bit. The null: `fx.dl2.mix`, an instance the
  rack does not hold, reaches nothing.
- The face's order menu not the order it names: moved to "dcp" and "cpd",
  each is fxOrder's on the old build; the null, the menu left alone, is not.
- A second instance of a type not a module (since R4, when the rack holds
  more than one of a type): a routing on `dl2` beside `dl1` is heard; the
  null, a routing on `dl3`, which the rack does not hold, reaches nothing.
  (R1 to R3 dropped the second and held the opposite.)
- Today's names in a version-17 setup read as the module's settings (a
  name read two ways): the figure's fields under today's names, stamped 17,
  play the rack at rest; the null, the same as a version-16 code, is heard.
- The tail a host is told counting a module the rack does not hold: with no
  delay or reverb it is the release alone; the null, the same figure with
  them in, reads their repeats and decay.
- Real time: the face's order menu moved through all six orders, every
  eighth block for hundreds of blocks, reorders the rack, and the blocks
  that follow allocate nothing on the audio thread (block_alloc_cpp's
  rackorder path, which says how many orders it saw taken; the command
  itself is not counted, as no hand on the face is: the instrument records
  it, by design). The null: a rack that makes something each block it is
  set up, which the same counter reads. (The menu's reorder is in place
  anyway, restore.h's rackReorder.)

To record the hashes again, from render_cpp built from another core (its own
tools/render_cpp.cpp beside its include, since today's harness speaks to today's core):
    RACK_RECORD=<that render_cpp> python3 core/tests/pieces/run.py rack
"""
import base64, hashlib, json, os, shutil, subprocess

from pieces.kit import BUILD, CORE, INCLUDE

HERE = os.path.dirname(os.path.abspath(__file__))
RECORD = os.path.join(HERE, "rack.json")
RATE = 48000
ORDERS = ["pcd", "pdc", "cpd", "cdp", "dpc", "dcp"]
LETTER = {"p": "ph1", "c": "ch1", "d": "dl1"}
# The asymmetric figure: one signal on both channels (the Phase at nought), through every module.
FIG = {"shape": "ramp", "freq": 196, "phase": 0, "display": "xy", "midiMode": "poly", "pictureAmount": 0,
       "phaserMix": 60, "phaserRate": 70, "chorusMix": 50, "chorusTime": 90, "delayMix": 45, "delayMs": 120,
       "delayFeedback": 55, "reverbMix": 25, "eqOn": True, "eqLow": 40, "eqMid": -60, "spaceTurn": 20,
       "planeType": "custom", "planeTwist": 30, "planeMirror": 1}
# Today's names to the instances' (setup.h's frozen map; core_tests.py holds the page's RACK_BINDINGS to it).
V17 = {"phaserMix": "ph1.mix", "phaserRate": "ph1.rate", "chorusMix": "ch1.mix", "chorusTime": "ch1.time",
       "delayMix": "dl1.mix", "delayMs": "dl1.ms", "delayFeedback": "dl1.feedback", "reverbMix": "rv1.mix",
       "eqOn": "eq1.on", "eqLow": "eq1.low", "eqMid": "eq1.mid", "spaceTurn": "sp1.turn", "planeType": "pl1.type",
       "planeTwist": "pl1.twist", "planeMirror": "pl1.mirror"}


def code(setup, v):
    return base64.b64encode(json.dumps(dict({"v": v}, **setup), separators=(",", ":")).encode()).decode().rstrip("=")


def v17(setup, rack=None, number=None):
    out = {}
    for k, v in setup.items():
        key = V17.get(k, k)
        if number and key.startswith("dl1."): key = "dl%d." % number + key[4:]
        out[key] = v
    if rack is not None: out["rack"] = rack
    return out


def rack_of(order):
    return " ".join(["pl1", "sp1", "eq1"] + [LETTER[c] for c in order] + ["rv1"])


def script(c, stem, extra=()):
    return ([["make", RATE, c], ["record", "heard", stem + ".h"], ["record", "lanes", stem + ".l"]] + list(extra)
            + [["midi", 0x90, n, 100] for n in (45, 57, 64)] + [["to", 0.7]] + [["midi", 0x80, n, 0] for n in (45, 57, 64)]
            + [["to", 1.3], ["record", "heard"], ["record", "lanes"]])


def hash_of(exe, c, extra=()):
    stem = os.path.join(os.path.dirname(exe), "rack-" + hashlib.md5((c + json.dumps(extra)).encode()).hexdigest()[:12])
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in script(c, stem, extra)) + "\n")
    subprocess.run([exe, stem + ".s"], check=True, capture_output=True)
    data = open(stem + ".h", "rb").read() + open(stem + ".l", "rb").read()
    assert len(data) > 100000, "nothing rendered"
    return hashlib.sha1(data).hexdigest()[:16]


# What the old build is asked: version-16 codes only, which it reads as they are.
OLD_CASES = dict([("fxOrder " + o, code(dict(FIG, fxOrder=o), 16)) for o in ORDERS]
                 + [("routing gen.echo", code(dict(FIG, mod="lfo1>gen.echo@0.600", l0r=400), 16))])


def mutant(kit, name, header, old, new, tool):
    root = os.path.join(BUILD, "rack-mutant-" + name)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    path = os.path.join(root, "include", "scope", header)
    text = open(path, encoding="utf-8").read()
    assert text.count(old) == 1, (header, old)
    with open(path, "w", encoding="utf-8") as f: f.write(text.replace(old, new))
    exe = os.path.join(root, tool)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(CORE, "tests", "tools", tool + ".cpp"), "-o", exe], check=True)
    return exe


def run(kit):
    check, null = kit.check, kit.null
    if os.environ.get("RACK_RECORD"):
        exe = os.path.abspath(os.environ["RACK_RECORD"])
        with open(RECORD, "w") as f:
            json.dump({k: hash_of(exe, c) for k, c in OLD_CASES.items()}, f, indent=1, sort_keys=True)
            f.write("\n")
        check("recorded %d hashes into rack.json from %s" % (len(OLD_CASES), exe), True)
        return
    exe = kit.build("render_cpp")
    old = json.load(open(RECORD))
    h = lambda c, extra=(): hash_of(exe, c, extra)

    # The six orders, both ways.
    as16 = {o: h(code(dict(FIG, fxOrder=o), 16)) for o in ORDERS}
    as17 = {o: h(code(v17(FIG, rack_of(o)), 17)) for o in ORDERS}
    check("each of the six old orders is fxOrder's on the old build to the bit, as a version-16 code and as its `rack`",
          all(as16[o] == old["fxOrder " + o] == as17[o] for o in ORDERS),
          repr([(o, old["fxOrder " + o], as16[o], as17[o]) for o in ORDERS if not as16[o] == old["fxOrder " + o] == as17[o]]))
    null("the six orders' hashes all differ, so the figure can see an order", len(set(old["fxOrder " + o] for o in ORDERS)) == 6)

    # Nothing changed.
    none, written = h(code(v17(FIG), 17)), h(code(v17(FIG, "pl1 sp1 eq1 ph1 ch1 dl1 rv1"), 17))
    check("a rack with nothing changed - no `rack`, or RACK_DEFAULT written out - is today's to the bit",
          none == written == old["fxOrder pcd"])
    null("a rack with the phaser left out is not", h(code(v17(FIG, "pl1 sp1 eq1 ch1 dl1 rv1"), 17)) != old["fxOrder pcd"])

    # The pin.
    late = code(v17(FIG, "sp1 eq1 pl1 ph1 ch1 dl1 rv1"), 17)
    check("a Plane named after other modules is pinned to the top: plays as today's default", h(late) == old["fxOrder pcd"])
    unpinned = mutant(kit, "unpinned", "setup.h",
                      "  const auto top = std::stable_partition(out.begin(), out.end(), [](const RackId& r) { return r.place == kRackPlane; });\n"
                      "  std::stable_sort(out.begin(), top, [](const RackId& a, const RackId& b) { return a.number < b.number; });\n",
                      "", "render_cpp")
    null("a core with the pin taken out plays it after the EQ, and differently", hash_of(unpinned, late) != old["fxOrder pcd"])

    # An instance's number is its name.
    dl2 = h(code(v17(FIG, "pl1 sp1 eq1 ph1 ch1 dl2 rv1", number=2), 17))
    check("dl2 with its own fields is dl1 with the same, to the bit", dl2 == old["fxOrder pcd"])
    stray = h(code(v17(FIG, "pl1 sp1 eq1 ph1 ch1 dl1 rv1", number=2), 17))
    null("dl2's fields beside a rack holding dl1 reach nothing, and it differs", stray != old["fxOrder pcd"])
    gone = v17(dict(FIG, delayMix=0), "pl1 sp1 eq1 ph1 ch1 rv1")
    check("a field of an instance the rack does not hold is ignored",
          h(code(dict(gone, **{"dl1.mix": 45}), 17)) == h(code(gone, 17)))
    null("the same field with the instance in the rack is heard",
         h(code(dict(gone, **{"dl1.mix": 45, "rack": "pl1 sp1 eq1 ph1 ch1 dl1 rv1"}), 17)) != h(code(gone, 17)))

    # The face's order menu (restore.h's rackReorder), and a second of a type (dropped in R1 to R3, kept since R4).
    menu = {o: h(code(v17(FIG), 17), [["control", "fxOrder", o]]) for o in ("dcp", "cpd")}
    check("the face's order menu puts the phaser, chorus and delay in its order where they stand: fxOrder's on the old build",
          menu["dcp"] == old["fxOrder dcp"] and menu["cpd"] == old["fxOrder cpd"])
    null("the menu left alone is the default, not the order asked", h(code(v17(FIG), 17)) != old["fxOrder dcp"])
    two = v17(dict(FIG, l0r=400), "pl1 sp1 eq1 ph1 ch1 dl1 dl2 rv1")
    # Since R4 a second delay is a module of its own (pieces/rackedit.py): a routing on it is heard.
    check("a second delay is kept in the rack (R4): a routing on it is heard",
          h(code(dict(two, mod="lfo1>fx.dl2.mix@0.600", **{"dl2.mix": 30}), 17)) != h(code(dict(two, **{"dl2.mix": 30}), 17)))
    null("and a routing on a third the rack does not hold reaches nothing",
         h(code(dict(two, mod="lfo1>fx.dl3.mix@0.600", **{"dl2.mix": 30}), 17)) == h(code(dict(two, **{"dl2.mix": 30}), 17)))

    # Today's names in a version-17 setup mean nothing (setup.h's faceSetupOf drops them).
    check("today's names in a version-17 setup are not read: the figure's fields under them play the base's rack at rest",
          h(code(dict(FIG, rack="pl1 sp1 eq1 ph1 ch1 dl1 rv1"), 17)) == h(code({k: x for k, x in FIG.items() if k not in V17}, 17)))
    null("the same fields as a version-16 code are heard", h(code(FIG, 16)) != h(code({k: x for k, x in FIG.items() if k not in V17}, 17)))

    # The tail a host is told, over the rack's list (Instrument::tailSeconds).
    def tail(c):
        return float(kit.render([["make", RATE, c], ["read", "tail"]])[-1]["tail"][0])
    short = tail(code(v17(FIG, "pl1 sp1 eq1 ph1 ch1"), 17))
    check("a delay and a reverb the rack does not hold add nothing to the tail a host is told: the release alone, %.2f s" % short,
          abs(short - 0.18) < 1e-9)
    null("the same with them in the rack reads their repeats and decay too", tail(code(v17(FIG), 17)) > 1)

    # Routings on their instance.
    r16 = old["routing gen.echo"]
    r17 = h(code(v17(dict(FIG, mod="lfo1>fx.dl1.mix@0.600", l0r=400)), 17))
    hand = h(code(v17(dict(FIG, l0r=400)), 17), [["routings", "lfo1>gen.echo@0.600"]])
    hand17 = h(code(v17(dict(FIG, l0r=400)), 17), [["routings", "lfo1>fx.dl1.mix@0.600"]])
    check("a routing on fx.dl1.mix, and a hand's text naming gen.echo, are gen.echo's on the old build to the bit",
          r17 == r16 == hand == hand17, repr((r16, r17, hand, hand17)))
    null("a routing on fx.dl2.mix, an instance the rack does not hold, reaches nothing",
         h(code(v17(dict(FIG, mod="lfo1>fx.dl2.mix@0.600", l0r=400)), 17)) == old["fxOrder pcd"] != r16)

    # Real time.
    words = kit.run_args("block_alloc_cpp", "rackorder").split()
    check("the face's order menu moved through all six orders, every eighth block: the rack reorders, and the blocks after "
          "allocate nothing on the audio thread",
          words[1] == "0" and words[2] == "0" and float(words[3]) >= 6, " ".join(words))
    alloc = mutant(kit, "rackalloc", "plane.h",
                   "    phaserRouted_ = routed.phaser;\n",
                   "    phaserRouted_ = routed.phaser;\n    static std::vector<std::vector<int>> kept;  // kept, so it cannot be elided\n"
                   "    kept.emplace_back(kRackPlaces);\n", "block_alloc_cpp")
    w2 = subprocess.run([alloc, "rackorder"], check=True, capture_output=True, text=True).stdout.split()
    null("a rack that makes something each block it is set up allocates, read by the same counter", int(w2[1]) > 0, " ".join(w2))
