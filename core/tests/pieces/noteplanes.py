"""Each note (the free rack's R5, 3 Dec; web/docs/free-rack.md): up to four
Planes in the rack, stacked at the top in the order they were made, each
acting on each note - in the voice, before the sum - in Poly, and on the pair
in Mono and Dyad, as the first always has. A further Plane keeps its state on
each voice in a set taken from spares made with the generator, and the
governor costs it on each voice. What would go wrong, and what is checked for
it, each with its null:

- A further Plane that is not a Plane: one that runs other arithmetic than
  the first's. A rack with the first Plane at rest and a second set to a type
  plays what the first set to that type plays, to the bit, for Spin on each
  note, Orbit with its Mallet, Crush on each note (its level match too), Crush
  on the chord, and Spin in Mono (the pair's path). The null: the second a
  hundredth away.
- Two Planes that are one: the second ignored, or standing in the first's
  state. Spin then Orbit plays neither alone, and not Orbit then Spin.
- A Plane that moves and loses its state: with the first Plane at rest
  deleted under a held chord, the second takes the first's place and plays on
  to the bit as if nothing were deleted, in Poly (the voices' sets) and in
  Mono (the rack's unit). The null each time: a core that starts a moved
  Plane from silence.
- The governor not told: a second Spin on each note asks kSpinCost a voice,
  on top of the first's. The null: a governor that costs further Planes
  nothing.
- The rack read wrongly: a code naming five Planes out of order keeps the
  first four it names, stood at the top in the order they were made. The null: a rack
  of four is left whole.
- The state a host saves forgetting a further Plane: after one is added and
  set, the state reopened plays the same. The null: the state from before.
- Latency: two Crush bends at 2x are as late as two oversamplers, 62 samples.
- Real time: block_alloc_cpp's `noteplanes` plays four Planes on each note
  while voices are born and let go and the first Plane is deleted and remade
  every eighth block: nothing is allocated. Its null, a core that makes a
  voice's set at its birth, reads non-zero through the same counter.
"""
import hashlib, json, os, re, subprocess

from pieces.kit import BUILD, INCLUDE
from pieces.rack import RATE, code, mutant

RACK = "sp1 eq1 ph1 ch1 dl1 rv1"
BASE = {"shape": "saw", "freq": 196, "midiMode": "poly", "pictureAmount": 0, "rack": "pl1 " + RACK}
REST = {"pl1.type": "spin", "pl1.spinMix": 0}
TYPES = {
    "Spin on each note": {"type": "spin", "spinMix": 60, "spinRatio": 75},
    "Orbit with its Mallet": {"type": "orbit", "orbitRing": 70, "orbitColour": 35, "orbitMallet": 80},
    "Crush on each note": {"type": "crush", "snap": 6, "mode": "each", "soft": 30},
    "Crush on the chord": {"type": "crush", "snap": 5, "mode": "chord"},
}


def on(inst, fields):
    return {inst + "." + k: v for k, v in fields.items()}


def lines_of(c, stem, extra=(), mid=(), mode=None):
    """Notes held, a hand mid-way (`mid`, at 0.35 s), let go: the heard pair and the lanes recorded."""
    out = [["make", RATE, c], ["record", "heard", stem + ".h"], ["record", "lanes", stem + ".l"]] + list(extra)
    out += [["midi", 0x90, n, 100] for n in (45, 57, 64)] + [["to", 0.35]] + list(mid) + [["to", 0.7]]
    out += [["midi", 0x80, n, 0] for n in (45, 57, 64)] + [["to", 1.2], ["record", "heard"], ["record", "lanes"]]
    return out


def render(exe, c, extra=(), mid=()):
    key = hashlib.md5((exe + c + json.dumps(extra) + json.dumps(mid)).encode()).hexdigest()[:12]
    stem = os.path.join(BUILD, "noteplanes-" + key)
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines_of(c, stem, extra, mid)) + "\n")
    out = subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout
    data = open(stem + ".h", "rb").read() + open(stem + ".l", "rb").read()
    assert len(data) > 100000, "nothing rendered"
    return hashlib.sha1(data).hexdigest()[:16], out


def read(exe, c, names, extra=()):
    stem = os.path.join(BUILD, "noteplanes-read-" + hashlib.md5((exe + c + json.dumps(extra) + " ".join(names)).encode()).hexdigest()[:10])
    script = [["make", RATE, c]] + list(extra) + [["midi", 0x90, n, 100] for n in (45, 57, 64)] + [["to", 0.3], ["read"] + names]
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in script) + "\n")
    return subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")

    # A further Plane is the first's arithmetic, on each note and on the pair.
    two = dict(BASE, rack="pl1 pl2 " + RACK, **REST)
    cases = [(name, dict(BASE, **on("pl1", f)), dict(two, **on("pl2", f))) for name, f in TYPES.items()]
    mono = {"type": "spin", "spinMix": 60, "spinRatio": 75}
    cases.append(("Spin in Mono", dict(BASE, midiMode="mono", **on("pl1", mono)), dict(two, midiMode="mono", **on("pl2", mono))))
    bare = render(exe, code(BASE, 17))[0]
    for name, first, second in cases:
        a, b = render(exe, code(first, 17))[0], render(exe, code(second, 17))[0]
        check("a second Plane at %s plays what the first at it plays, to the bit, and is not the bare sound" % name,
              a == b and a != bare, "%s %s %s" % (a, b, bare))
    name, first, second = cases[0]
    off = dict(second, **{"pl2.spinMix": 61})
    null("the second Spin a hundredth up plays otherwise", render(exe, code(off, 17))[0] != render(exe, code(first, 17))[0])

    # Two Planes are two, in their order.
    spin, orbit = TYPES["Spin on each note"], TYPES["Orbit with its Mallet"]
    so = render(exe, code(dict(two, **on("pl1", spin), **on("pl2", orbit)), 17))[0]
    os_ = render(exe, code(dict(two, **on("pl1", orbit), **on("pl2", spin)), 17))[0]
    sa = render(exe, code(dict(BASE, **on("pl1", spin)), 17))[0]
    oa = render(exe, code(dict(BASE, **on("pl1", orbit)), 17))[0]
    check("Spin then Orbit plays neither alone, nor Orbit then Spin", len({so, os_, sa, oa}) == 4, " ".join([so, os_, sa, oa]))

    # The first deleted under a held chord: the second takes its place, its state with it.
    moving = dict(two, **on("pl2", spin))
    kept = render(exe, code(moving, 17))[0]
    gone = render(exe, code(moving, 17), mid=[["control", "rackEdit", "pl2 " + RACK]])[0]
    check("the first Plane, at rest, deleted under a held chord: the second takes its place and plays on to the bit",
          gone == kept, gone + " " + kept)
    fresh = mutant(kit, "noteplanes-fresh", "generator.h", "    if (!moved) return;\n    std::array<std::array<MoreHand, 2>, kRackPlanes> was = more_;",
                   "    if (true) return;\n    std::array<std::array<MoreHand, 2>, kRackPlanes> was = more_;", "render_cpp")
    null("a core that starts a moved Plane from silence plays it otherwise",
         render(fresh, code(moving, 17), mid=[["control", "rackEdit", "pl2 " + RACK]])[0] != kept)
    # And in Mono, where a Plane acts on the pair in the rack: its unit's state moves with it there.
    mono_moving = dict(moving, midiMode="mono")
    mkept = render(exe, code(mono_moving, 17))[0]
    mgone = render(exe, code(mono_moving, 17), mid=[["control", "rackEdit", "pl2 " + RACK]])[0]
    check("and in Mono, the Spin on the pair in the rack: the second takes the first's place and plays on to the bit",
          mgone == mkept and mkept != render(exe, code(dict(BASE, midiMode="mono"), 17))[0], mgone + " " + mkept)
    rfresh = mutant(kit, "noteplanes-rackfresh", "plane.h",
                    "              && scratchUnits_[static_cast<std::size_t>(o)].number == numberOf[static_cast<std::size_t>(u)]) { from = o; break; }",
                    "              && scratchUnits_[static_cast<std::size_t>(o)].number == -numberOf[static_cast<std::size_t>(u)]) { from = o; break; }",
                    "render_cpp")
    null("a rack that starts a moved Plane's unit from silence plays it otherwise",
         render(rfresh, code(mono_moving, 17), mid=[["control", "rackEdit", "pl2 " + RACK]])[0] != mkept)

    # The governor: a second Spin on each note asks its cost on each voice.
    units = lambda exe_, s: float(re.search(r"budget (\S+)", read(exe_, code(s, 17), ["budget"])).group(1))
    one = units(exe, dict(BASE, **on("pl1", spin)))
    both = units(exe, dict(two, **on("pl1", spin), **on("pl2", spin)))
    gen = open(os.path.join(INCLUDE, "scope", "generator.h")).read()
    k_spin = float(re.search(r"kSpinCost = ([0-9.]+)", gen).group(1))
    check("a second Spin on each note asks kSpinCost on each of the chord's three voices, on top of the first's",
          abs((both - one) - 3 * k_spin) < 1e-9, "%s %s" % (one, both))
    free = mutant(kit, "noteplanes-free", "generator.h", "      return each * eachCost(late) + spin * kSpinCost + orbit * orbitCost(2, thin);",
                  "      return 0 * (each * eachCost(late) + spin * kSpinCost + orbit * orbitCost(2, thin));", "render_cpp")
    null("a governor that costs further Planes nothing asks the second nothing",
         abs(units(free, dict(two, **on("pl1", spin), **on("pl2", spin))) - one) < 1e-9)

    # The rack read: four Planes at the most, in the order they were made, at the top.
    said = lambda r: re.search(r"rack ([^|]*)\|", read(exe, code(dict(BASE, rack=r), 17), ["rack"])).group(1)
    got = said("pl3 sp1 pl1 pl5 pl2 pl4 dl1")
    check("a code naming five Planes out of order keeps the first four it names (pl4, the fifth named, goes), "
          "then stands them by number at the top", got == "pl1 pl2 pl3 pl5 sp1 dl1", got)
    null("a rack of four Planes is left whole", said("pl1 pl2 pl3 pl4 sp1") == "pl1 pl2 pl3 pl4 sp1")

    # The state a host saves keeps a further Plane.
    hands = [["control", "rackEdit", "pl1 pl2 " + RACK], ["control", "pl2-type", "orbit"], ["slider", "pl2-orbitRing", "70"],
             ["slider", "pl2-orbitMallet", "50"]]
    stem = os.path.join(BUILD, "noteplanes-state")
    with open(stem + ".s", "w") as f:
        f.write("\n".join(json.dumps(l) for l in [["make", RATE, code(BASE, 17)]] + hands + [["read", "statecode"]]) + "\n")
    state = re.search(r"statecode (\S+)", subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout).group(1)
    played = render(exe, code(BASE, 17), extra=hands)[0]
    check("a further Plane added and set, the state a host saves reopened, plays the same to the bit, and not the bare sound",
          render(exe, state)[0] == played and played != bare)
    null("the state from before its settings plays otherwise", render(exe, code(BASE, 17), extra=hands[:1])[0] != played)

    # A duplicate of the first Plane is the first's fields under the copy's id.
    dup = render(exe, code(dict(BASE, **on("pl1", spin)), 17), extra=[["control", "rackEdit", "pl1 pl2 " + RACK + "|pl2=pl1"]])[0]
    coded = render(exe, code(dict(BASE, rack="pl1 pl2 " + RACK, **on("pl1", spin), **on("pl2", spin)), 17))[0]
    check("a duplicate of the first Plane plays the code with the copy's fields, and is not the first alone",
          dup == coded and dup != sa, dup + " " + coded)

    # Latency: each bend as late as its oversampler.
    delay = lambda s: int(re.search(r"stagedelay (\S+)", read(exe, code(s, 17), ["stagedelay"])).group(1))
    crush = TYPES["Crush on each note"]
    d1 = delay(dict(BASE, **on("pl1", crush)))
    d2 = delay(dict(two, **on("pl1", crush), **on("pl2", crush)))
    check("two Crush bends at 2x are as late as two oversamplers, 31 samples more than one", d2 - d1 == 31, "%d %d" % (d1, d2))
    null("and one bend is not as late as two", d1 != d2)

    # Real time.
    words = kit.run_args("block_alloc_cpp", "noteplanes").split()
    check("four Planes on each note, voices born and let go and the first Plane deleted and remade as the blocks go: "
          "nothing allocated, and every voice held the further Planes' sets", words[1] == "0" and float(words[3]) > 0, " ".join(words))
    made = mutant(kit, "noteplanes-made", "voices.h", "        voice->more = std::move(c.spareNotes.back());\n        c.spareNotes.pop_back();\n",
                  "        voice->more = std::make_unique<NoteStates>();\n", "block_alloc_cpp")
    w2 = subprocess.run([made, "noteplanes"], check=True, capture_output=True, text=True).stdout.split()
    null("a core that makes a voice's set at its birth allocates, read by the same counter", int(w2[1]) > 0, " ".join(w2))
