"""Add, Delete and Duplicate (the free rack's R4, 3 Dec; web/docs/free-rack.md):
the rack holds more than one module of a type, each a further module in a slot
of its own after the types' seven (rack_places.h), with its own tone and its
own bank from a store warmed off the audio thread. What would go wrong, and
what is checked for it, each with its null:

- Two of a type that are not two modules: a second delay that shares the
  first's state or tone. Two delays in one rack, the second a further module,
  against two racks of one delay each, chained (tools/rack_order_cpp.cpp
  `twice`): the same to the bit, on the diagonal fixture. The null: the
  chained second at another time parts.
- An edit that is not the setup it makes. The instrument handed a rack edit
  (`rackEdit`, the face's Add, Duplicate and Delete) plays what the same rack
  written as a version-17 code plays, to the bit: a delay added at its start
  is today's sound; a duplicate is the code with the copy's fields; the first
  delay deleted with a copy left is the code with the copy alone; a deleted
  module is never having had it. Each with its null: a copy at Mix 0.01 off,
  a module left at Mix 0.01.
- The Picture's push left behind. It lands on the first-made delay (decision
  4), so with the first deleted it moves to the next: the rack with the first
  delay deleted under a Picture amount plays the code with the second alone.
  The null: a core whose push stays on the instance it named.
- A state that does not reopen what played. After a duplicate and a hand on
  the copy, the state a host saves (Instrument::stateCode), loaded afresh,
  plays the same to the bit. The null: the state from before the hand.
- The ceiling (decision 7): further modules past half the voice budget at the
  worst passes play nothing, from the end of the chain, as setup.h's rackOver
  says - checked against this file's own sum of the costs; and a rack of them
  plays the same rack without them. The null: a core with no ceiling plays
  them.
- The governor not told: each further module on asks its type's cost
  (kRackCost) on top of what one of each asked, and one off asks nothing. The
  null: a governor that costs only the lump.
- The tail a host is told forgetting a further delay: a second adds its own
  repeats, read off its own tone.
- Real time: block_alloc_cpp's `rackedit` edits the rack every eighth block,
  as the plugin does, the banks warmed beforehand: the blocks allocate nothing
  and the edits make nothing a module's size; its null, `rackeditcold`, warms
  nothing first, and the same count reads the banks made in the edits.
"""
import base64, hashlib, json, math, os, re, subprocess

from pieces.kit import CORE, INCLUDE, BUILD
from pieces.rack import FIG, RATE, code, v17, mutant, script

R = "pl1 sp1 eq1 ph1 ch1 dl1 dl2 rv1"


def render(exe, c, extra=(), read_state=False):
    stem = os.path.join(os.path.dirname(exe), "rackedit-" + hashlib.md5((c + json.dumps(extra) + str(read_state)).encode()).hexdigest()[:12])
    lines = script(c, stem, extra)
    if read_state: lines.insert(len(extra) + 3, ["read", "statecode"])
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    out = subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout
    data = open(stem + ".h", "rb").read() + open(stem + ".l", "rb").read()
    assert len(data) > 100000, "nothing rendered"
    m = re.search(r"statecode (\S+)", out)
    return hashlib.sha1(data).hexdigest()[:16], (m.group(1) if m else None)


def costs():
    text = open(os.path.join(INCLUDE, "scope", "rack_places.h"), encoding="utf-8").read()
    cost = [float(v) for v in re.search(r"kRackCost\[kRackPlaces\] = \{([^}]*)\}", text).group(1).split(",")]
    ceiling = float(re.search(r"kRackCeiling = ([0-9.]+)", text).group(1))
    passes = int(re.search(r"kRackWorstPasses = ([0-9]+)", text).group(1))
    return dict(zip(["pl", "sp", "eq", "ph", "ch", "dl", "rv"], cost)), ceiling, passes


def over_of(ids):
    """The ceiling, by this file's own sum: the further modules (not their type's lowest number) from the chain's end."""
    cost, ceiling, passes = costs()
    first = lambda i: not any(e[:2] == i[:2] and int(e[2:]) < int(i[2:]) for e in ids)
    total = sum(passes * cost[i[:2]] for i in ids if not first(i))
    over = [False] * len(ids)
    for k in range(len(ids) - 1, -1, -1):
        if total <= ceiling: break
        if first(ids[k]): continue
        over[k] = True
        total -= passes * cost[ids[k][:2]]
    return over


def run(kit):
    check, null = kit.check, kit.null

    # Two delays, as two delays chained.
    w = kit.run_args("rack_order_cpp", "twice", "9").split()
    w2 = kit.run_args("rack_order_cpp", "twice", "9", "10").split()
    check("two delays in one rack, the second a further module in its own slot, are two racks of one delay chained, to the bit",
          float(w[1]) == 0 and float(w[2]) > 0.1, " ".join(w))
    null("the chained second at 10 ms where the rack's is at 9 parts from it", float(w2[1]) > 1e-3, " ".join(w2))

    exe = kit.build("render_cpp")
    base17 = v17(FIG)
    c = code(base17, 17)
    h0, _ = render(exe, c)
    two = dict(base17, rack=R)
    for k, v in list(base17.items()):
        if k.startswith("dl1."): two["dl2." + k[4:]] = v
    added, _ = render(exe, c, [["control", "rackEdit", R]])
    check("a delay added at its start, Mix nought, is today's sound to the bit", added == h0, added + " " + h0)
    dup, _ = render(exe, c, [["control", "rackEdit", R + "|dl2=dl1"]])
    coded, _ = render(exe, code(two, 17))
    check("a duplicate plays the code with the copy's fields, to the bit, and is not today's sound", dup == coded and dup != h0, dup + " " + coded)
    nudged, _ = render(exe, code(dict(two, **{"dl2.mix": two["dl1.mix"] + 1}), 17))
    null("the same code with the copy's Mix a hundredth up plays otherwise", nudged != dup)
    only2 = {k: v for k, v in two.items() if not k.startswith("dl1.")}
    only2["rack"] = "pl1 sp1 eq1 ph1 ch1 dl2 rv1"
    gone, _ = render(exe, c, [["control", "rackEdit", R + "|dl2=dl1"], ["control", "rackEdit", only2["rack"]]])
    check("the first delay deleted with its copy left plays the code with the copy alone, which is today's sound", gone == render(exe, code(only2, 17))[0] == h0, gone)
    nodl = dict({k: v for k, v in base17.items() if not k.startswith("dl1.")}, rack="pl1 sp1 eq1 ph1 ch1 rv1")
    deleted, _ = render(exe, c, [["control", "rackEdit", nodl["rack"]]])
    check("a deleted module is the same to the bit as never having had it", deleted == render(exe, code(nodl, 17))[0])
    kept, _ = render(exe, code(dict(nodl, rack="pl1 sp1 eq1 ph1 ch1 dl1 rv1", **{"dl1.mix": 1}), 17))
    null("one left in at Mix 0.01 plays otherwise", kept != deleted)

    # The Picture's push moves to the next first-made.
    pic = dict(FIG, pictureAmount=80, delayMix=0)
    p17 = v17(pic)
    p2 = dict(p17, rack=R, **{"dl2.mix": 45, "dl2.ms": 120, "dl2.feedback": 55})
    alone = dict({k: v for k, v in p2.items() if not k.startswith("dl1.")}, rack="pl1 sp1 eq1 ph1 ch1 dl2 rv1")
    moved, _ = render(exe, code(p2, 17), [["control", "rackEdit", alone["rack"]]])
    want, _ = render(exe, code(alone, 17))
    check("with the first delay deleted under a Picture amount, the push moves to the next: the code with the second alone",
          moved == want, moved + " " + want)
    stuck = mutant(kit, "pushstuck", "matrix.h", "if (code == kRackCodes[in.place] && (first == 0 || in.number < first))",
                   "if (code == kRackCodes[in.place] && in.number == 1)", "render_cpp")
    m1, _ = render(stuck, code(p2, 17), [["control", "rackEdit", alone["rack"]]])
    null("a core whose push stays on the instance it named (dl1) plays it otherwise", m1 != moved, m1)

    # The state a host saves reopens what played.
    hands = [["control", "rackEdit", R + "|dl2=dl1"], ["slider", "dl2-mix", "70"], ["slider", "dl2-feedback", "20"]]
    played, state = render(exe, c, hands, read_state=True)
    reopened, _ = render(exe, state)
    check("after a duplicate and hands on the copy, the state a host saves, loaded afresh, plays the same to the bit",
          reopened == played, reopened + " " + played)
    _, early = render(exe, c, hands[:1], read_state=True)
    null("the state from before the hands plays otherwise", render(exe, early)[0] != played)

    # The ceiling.
    racks = ["pl1 sp1 eq1 ph1 ch1 dl1 dl2 dl3 rv1", "pl1 dl1 dl2 dl3 dl4", "pl1 rv1 rv2 rv3", "pl1 sp1 sp2 sp3 sp4 eq1 eq2",
             "pl1 dl1 rv1 dl2 rv2 dl3", "pl1 sp1 eq1 ph1 ch1 dl1 rv1"]
    seen = []
    for r in racks:
        ids = r.split()
        stem = os.path.join(BUILD, "rackedit-over-" + hashlib.md5(r.encode()).hexdigest()[:8])
        with open(stem + ".s", "w") as f:
            f.write(json.dumps(["make", RATE, code(dict(base17, rack=r), 17)]) + "\n" + json.dumps(["read", "rack"]) + "\n")
        line = subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout.strip().split("\n")[-1]
        playing = line.split("|")[1].split(",")
        want_n = sum(1 for o in over_of(ids) if not o)
        seen.append((r, len(playing), want_n))
    check("the ceiling: each rack plays the modules this file's own sum of the costs leaves under it, the further ones from the end going first",
          all(n == w for _, n, w in seen) and any(n < len(r.split()) for r, n, _ in seen), str(seen))
    full = dict(base17, rack="pl1 dl1 dl2 dl3 dl4 dl5", **{"dl5.mix": 50, "dl5.ms": 300})
    under = dict(base17, rack="pl1 dl1 dl2 dl3 dl4")
    check("a rack past the ceiling plays the same rack without the modules over it: a fifth delay, the last, plays nothing",
          over_of(full["rack"].split()) == [False] * 5 + [True] and render(exe, code(full, 17))[0] == render(exe, code(under, 17))[0])
    open_ = mutant(kit, "noceiling", "setup.h", "for (std::size_t k = entries.size(); k-- > 0 && cost > kRackCeiling;) {",
                   "for (std::size_t k = entries.size(); k-- > 0 && cost > 1e9;) {", "render_cpp")
    null("a core with no ceiling plays them", render(open_, code(full, 17))[0] != render(exe, code(under, 17))[0])

    # The governor's sum by type: each further module on asks its type's cost, the first-made of each type the lump as before.
    def units(r, extra_fields):
        stem = os.path.join(BUILD, "rackedit-units-" + hashlib.md5((r + json.dumps(extra_fields)).encode()).hexdigest()[:8])
        lines = [["make", RATE, code(dict(base17, rack=r, **extra_fields), 17)]] + [["midi", 0x90, n, 100] for n in (45, 57, 64)] \
                + [["to", 0.3], ["read", "budget"]]
        with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        out = subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout
        return float(re.search(r"budget (\S+)", out).group(1))
    cost, _, _ = costs()
    on = {"dl1.mix": 30, "dl2.mix": 30, "dl3.mix": 30, "rv2.mix": 20, "sp2.width": 130}
    u1 = units("pl1 dl1 rv1", on)
    sums = {"dl2": units("pl1 dl1 dl2 rv1", on) - u1, "dl2 dl3": units("pl1 dl1 dl2 dl3 rv1", on) - u1,
            "rv2": units("pl1 dl1 rv1 rv2", on) - u1, "sp2": units("pl1 sp1 sp2 dl1 rv1", on) - units("pl1 sp1 dl1 rv1", on)}
    # A pass's cost, as every fixed cost the governor asks, times the passes it runs: two here, the drawn and the heard.
    want = {"dl2": 2 * cost["dl"], "dl2 dl3": 4 * cost["dl"], "rv2": 2 * cost["rv"], "sp2": 2 * cost["sp"]}
    check("the governor asks each further module its type's cost a pass while it runs, on top of what one of each asked",
          all(abs(sums[k] - want[k]) < 1e-9 for k in want), str({k: (round(sums[k], 6), want[k]) for k in want}))
    off = units("pl1 dl1 dl2 rv1", dict(on, **{"dl2.mix": 0})) - u1
    check("and a further module switched off asks nothing", abs(off) < 1e-9, str(off))
    lump = mutant(kit, "nosum", "generator.h", "+ (plane_.orbitOn() ? kOrbitBankCost : 0) + rackExtraCost()))",
                  "+ (plane_.orbitOn() ? kOrbitBankCost : 0)))", "render_cpp")
    stem = os.path.join(BUILD, "rackedit-units-null")
    with open(stem + ".s", "w") as f:
        f.write("\n".join(json.dumps(l) for l in [["make", RATE, code(dict(base17, rack="pl1 dl1 dl2 rv1", **on), 17)]]
                          + [["midi", 0x90, n, 100] for n in (45, 57, 64)] + [["to", 0.3], ["read", "budget"]]) + "\n")
    ul = float(re.search(r"budget (\S+)", subprocess.run([lump, stem + ".s"], check=True, capture_output=True, text=True).stdout).group(1))
    null("a governor that costs only the lump asks a second delay nothing", abs(ul - u1) < 1e-9, "%s %s" % (ul, u1))

    # The tail a host is told counts a further delay's repeats, on its own tone.
    tail = lambda c: float(kit.render([["make", RATE, c], ["read", "tail"]])[-1]["tail"][0])
    t1 = tail(code(dict(base17, rack="pl1 dl1 rv1", **{"dl1.ms": 200, "dl1.feedback": 50}), 17))
    t2 = tail(code(dict(base17, rack="pl1 dl1 dl2 rv1", **{"dl1.ms": 200, "dl1.feedback": 50, "dl2.mix": 30, "dl2.ms": 500, "dl2.feedback": 50}), 17))
    reps = math.log(0.001) / math.log(0.5) + 1
    check("a second delay adds its own repeats to the tail a host is told: 0.5 s x %.2f more" % reps,
          abs((t2 - t1) - 0.5 * reps) < 1e-6, "%.4f %.4f" % (t1, t2))
    null("and the reading sees the first delay's own tone otherwise", abs((t2 - t1) - 0.2 * reps) > 0.1)

    # Real time.
    words = kit.run_args("block_alloc_cpp", "rackedit").split()
    cold = kit.run_args("block_alloc_cpp", "rackeditcold").split()
    check("the rack edited every eighth block, its banks warmed beforehand as the plugin warms them: the blocks allocate nothing, "
          "every edit is taken whole, and the edits make nothing a module's size", words[1] == "0" and int(words[3]) > 200 and words[4] == "0",
          " ".join(words))
    null("the same edits with nothing warmed first: the module-sized allocations in them are read by the same counter",
         int(cold[4]) > 0 and int(cold[3]) > 200, " ".join(cold))
