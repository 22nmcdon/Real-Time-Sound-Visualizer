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
  them. The Rotary, first-made or not, is charged as a further module (8 Dec):
  a first-made Rotary after a further reverb plays nothing. The null: the
  rule that kept it by right plays it.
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
    return dict(zip(["pl", "sp", "eq", "ph", "ch", "dl", "rv", "ro"], cost)), ceiling, passes


def over_of(ids, rotary_by_right=False):
    """The ceiling, by this file's own sum: the further modules (not their type's lowest number) from the chain's end,
    and the Rotary whatever its number (8 Dec); rotary_by_right is the rule before, for the null."""
    cost, ceiling, passes = costs()
    first = lambda i: (rotary_by_right or i[:2] != "ro") and not any(e[:2] == i[:2] and int(e[2:]) < int(i[2:]) for e in ids)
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
    kept, _ = render(exe, code(dict(nodl, rack="pl1 sp1 eq1 ph1 ch1 dl1 ro1 rv1", **{"dl1.mix": 1}), 17))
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
             "pl1 dl1 rv1 dl2 rv2 dl3", "pl1 sp1 eq1 ph1 ch1 dl1 rv1", "pl1 rv1 rv2 rv3 rv4 rv5",
             "pl1 eq1 dl1 dl2 dl3 dl4 dl5 dl6 dl7 dl8 dl9 rv1 rv2", "pl1 ro1 rv1 rv2", "pl1 rv1 rv2 ro1",
             "pl1 dl1 dl2 dl3 dl4 ro1", "pl1 sp1 eq1 ph1 ch1 dl1 ro1 rv1"]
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
    # The Rotary charged as a further module (8 Dec): first-made after a further reverb, it is the one over, and plays nothing.
    lateRo = [n for r, n, _ in seen if r == "pl1 rv1 rv2 ro1"][0]
    check("a first-made Rotary after a further reverb is over the ceiling and plays nothing: the rack plays three", lateRo == 3, str(lateRo))
    null("the rule that kept the Rotary by right would play all four", sum(1 for o in over_of("pl1 rv1 rv2 ro1".split(), True) if not o) == 4)
    # As many further delays as the ceiling holds, by this file's own sum (seven since 4 Dec, three in R4), and one more.
    cost, ceiling, passes = costs()
    fit = int(ceiling // (passes * cost["dl"]))
    last = "dl%d" % (fit + 2)
    full = dict(base17, rack=" ".join(["pl1"] + ["dl%d" % k for k in range(1, fit + 3)]), **{last + ".mix": 50, last + ".ms": 300})
    under = dict(base17, rack=" ".join(["pl1"] + ["dl%d" % k for k in range(1, fit + 2)]))
    check("a rack past the ceiling plays the same rack without the modules over it: the delay one past what fits, the last, plays nothing",
          over_of(full["rack"].split()) == [False] * (fit + 2) + [True] and render(exe, code(full, 17))[0] == render(exe, code(under, 17))[0],
          full["rack"])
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
    lump = mutant(kit, "nosum", "generator.h", "c += plane_.ownUnits(k) * kRackPair[k] + plane_.extraUnits(k) * kRackFurtherPair[k];",
                  "c += plane_.ownUnits(k) * kRackPair[k];", "render_cpp")
    stem = os.path.join(BUILD, "rackedit-units-null")
    with open(stem + ".s", "w") as f:
        f.write("\n".join(json.dumps(l) for l in [["make", RATE, code(dict(base17, rack="pl1 dl1 dl2 rv1", **on), 17)]]
                          + [["midi", 0x90, n, 100] for n in (45, 57, 64)] + [["to", 0.3], ["read", "budget"]]) + "\n")
    ul = float(re.search(r"budget (\S+)", subprocess.run([lump, stem + ".s"], check=True, capture_output=True, text=True).stdout).group(1))
    null("a governor that leaves a further module's work on the pairs uncounted asks a second delay less than its type's cost",
         ul - u1 < 2 * cost["dl"] - 1e-9, "%s %s" % (ul, u1))

    # One of each (4 Dec): the governor costs the first-made of each type as it costs a further one, by the
    # measured terms - the rack's running cost once a rack and once a pair, each module's tick once a rack and
    # its step once a pair (rack_places.h) - not the lump of 5.3 a pass it asked until then. Read off the
    # governor as one of each on over the same rack off, in one hand (two racks, two pairs) and in two (two
    # racks, four pairs); the sum is this file's, from the header's numbers.
    text = open(os.path.join(INCLUDE, "scope", "rack_places.h"), encoding="utf-8").read()
    table = lambda name: [float(v) for v in re.search(name + r"\[kRackPlaces\] = \{([^}]*)\}", text).group(1).split(",")]
    run_rack = float(re.search(r"kRackRunCost = ([0-9.]+)", text).group(1))
    run_pair = float(re.search(r"kRackRunPairCost = ([0-9.]+)", text).group(1))
    ticks, pairs = sum(table("kRackTick")), sum(table("kRackPair"))
    # One of each is eight types since the Rotary (8 Dec): its terms in rack_places.h were measured with budget_cpp
    # as the other types' were (the comment over kRackRunCost), and the sums below are read from the header, not typed.
    every = {"sp1.width": 130, "eq1.on": True, "eq1.low": 30, "ph1.mix": 50, "ch1.mix": 50, "dl1.mix": 30, "ro1.mix": 100, "rv1.mix": 20}
    rest = {"sp1.width": 100, "sp1.turn": 0, "eq1.on": False, "ph1.mix": 0, "ch1.mix": 0, "dl1.mix": 0, "ro1.mix": 0, "rv1.mix": 0}
    def asked(exe_, fields, two, hands=()):
        stem = os.path.join(BUILD, "rackedit-each-" + hashlib.md5((exe_ + json.dumps(fields) + str(two) + json.dumps(hands)).encode()).hexdigest()[:8])
        lines = [["make", RATE, code(dict(base17, rack="pl1 sp1 eq1 ph1 ch1 dl1 ro1 rv1", **dict(fields, **({"layers": "layer"} if two else {}))), 17)]] \
                + list(hands) + [["midi", 0x90, 45, 100], ["to", 0.3], ["read", "budget"]]
        with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        out = subprocess.run([exe_, stem + ".s"], check=True, capture_output=True, text=True).stdout
        return float(re.search(r"budget (\S+)", out).group(1))
    # One note: the budget reads what the governor asks after it steps down, so the readings stay far under it.
    sum1 = asked(exe, every, False) - asked(exe, rest, False)
    sum2 = asked(exe, every, True) - asked(exe, rest, True)
    want1, want2 = 2 * (run_rack + ticks) + 2 * (run_pair + pairs), 2 * (run_rack + ticks) + 4 * (run_pair + pairs)
    print("    one of each asks the governor %.1f in one hand (want %.1f), %.1f in two (want %.1f)" % (sum1, want1, sum2, want2))
    check("one of each asks the governor the measured types' terms, one hand and two: %.0f and %.0f" % (want1, want2),
          abs(sum1 - want1) < 1e-9 and abs(sum2 - want2) < 1e-9, "%s %s" % (sum1, sum2))
    # A further delay running with its first-made off still runs the rack, so it asks the running cost with its own terms.
    ftick, fpair = table("kRackFurtherTick"), table("kRackFurtherPair")
    lone = {"sp1.turn": 0, "sp1.width": 100, "eq1.on": False, "ph1.mix": 0, "ch1.mix": 0, "rv1.mix": 0, "dl1.mix": 0}
    def asked_rack(r, fields):
        stem = os.path.join(BUILD, "rackedit-lone-" + hashlib.md5((r + json.dumps(fields)).encode()).hexdigest()[:8])
        with open(stem + ".s", "w") as f:
            f.write("\n".join(json.dumps(l) for l in [["make", RATE, code(dict(base17, rack=r, **fields), 17)], ["midi", 0x90, 45, 100],
                                                     ["to", 0.3], ["read", "budget"]]) + "\n")
        return float(re.search(r"budget (\S+)", subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout).group(1))
    sum4 = asked_rack("pl1 dl1 dl2", dict(lone, **{"dl2.mix": 30})) - asked_rack("pl1 dl1 dl2", lone)
    want4 = 2 * (run_rack + ftick[5]) + 2 * (run_pair + fpair[5])
    check("a further delay alone, its first-made off, asks the rack's running cost and its own terms: %.0f" % want4,
          abs(sum4 - want4) < 1e-9, str(sum4))
    null("without the running cost it would ask %.0f, which the same reading tells apart" % (want4 - 2 * (run_rack + run_pair)),
         abs(sum4 - (want4 - 2 * (run_rack + run_pair))) > 1)
    # A module switched off while a note plays stops being asked for at the next block: the phaser's terms go.
    stem = os.path.join(BUILD, "rackedit-switchoff")
    with open(stem + ".s", "w") as f:
        f.write("\n".join(json.dumps(l) for l in [["make", RATE, code(dict(base17, rack="pl1 sp1 eq1 ph1 ch1 dl1 ro1 rv1", **every), 17)],
                                                 ["midi", 0x90, 45, 100], ["to", 0.3], ["read", "budget"], ["slider", "ph1-mix", "0"],
                                                 ["to", 0.6], ["read", "budget"]]) + "\n")
    was, now = [float(v) for v in re.findall(r"budget (\S+)", subprocess.run([exe, stem + ".s"], check=True, capture_output=True, text=True).stdout)]
    gone = 2 * (table("kRackTick")[3] + table("kRackPair")[3])
    check("the phaser switched off while a note plays is no longer asked for: %.0f less" % gone, abs((was - now) - gone) < 1e-9, "%s %s" % (was, now))
    null("a governor still asking for it would read as it did, which the same reading refuses", abs((was - was) - gone) > 1)
    # The null is the governor as it was: the rack's two terms put back to the lump, a pass, while any first-made ran.
    # With the upper hand's own delay, every module ticks once a hand (Rack::tick's second loop), so the ticks are asked twice.
    # The upper hand's own delay as a hand makes it: its link pressed, and its Mix moved off the lower's.
    own = (["click", "editHandB"], ["click", "dl1-link"], ["slider", "dl1-mix", "20"])
    # One of each by right is the seven types (8 Dec): the Rotary is charged against the ceiling as a further module
    # (setup.h's rackByRight), so here it is off, and its own share is read below. With it on, one of each at the
    # worst passes asked 389 of the 350 with a note a hand, and the governor stepped a copy down under the reading.
    seven = dict(every, **{"ro1.mix": 0})
    ticks7, pairs7 = sum(table("kRackTick")[:7]), sum(table("kRackPair")[:7])
    sum3 = asked(exe, seven, True, own) - asked(exe, rest, True)
    want3 = 2 * (run_rack + 2 * ticks7) + 4 * (run_pair + pairs7)
    check("and with the upper hand's own delay, every module's tick of the seven asked once a hand: %.0f" % want3, abs(sum3 - want3) < 1e-9, str(sum3))
    null("the same reading with the ticks asked once tells the two apart", abs(sum3 - (2 * (run_rack + ticks7) + 4 * (run_pair + pairs7))) > 1,
         "%s %s" % (sum3, 2 * (run_rack + ticks7) + 4 * (run_pair + pairs7)))
    # The Rotary at the worst passes, as the governor asks it: its tick twice and its step on four pairs, over the same
    # two hands with the upper's own delay (so the rack already runs), which the ceiling's charge has to cover.
    roRest = dict(rest, **{"ro1.mix": 100})
    roWorst = asked(exe, roRest, True, own) - asked(exe, rest, True, own)
    roWant = 2 * 2 * table("kRackTick")[7] + 4 * table("kRackPair")[7]
    _, ceiling_now, passes_now = costs()
    roCharged = passes_now * costs()[0]["ro"]
    check("the Rotary at the worst passes asks %.0f, within the %.0f the ceiling charges it" % (roWant, roCharged),
          abs(roWorst - roWant) < 1e-9 and roWorst <= roCharged, "%s" % roWorst)
    null("by right it would be charged nothing, which does not cover it", roWorst > 0)
    # The ceiling (5 Dec): one of each at the worst passes - two hands, the upper with its own, as just read off the
    # governor - and the further modules up to the ceiling leave a plain note in each hand room under the budget.
    plain = 2 * 4.5   # a plain sine voice a hand, as the governor costs it (generator.h's voiceCost: 2.5 and a copy's 2)
    check("one of each at the worst passes (%.0f) and the ceiling's further modules (%.0f) leave a plain note a hand room under 350"
          % (sum3, ceiling_now), sum3 + ceiling_now + plain <= 350, "%.1f" % (sum3 + ceiling_now + plain))
    null("half the budget, the ceiling until 5 Dec, does not", sum3 + 175 + plain > 350, "%.1f" % (sum3 + 175 + plain))
    null("nor the Rotary as an eighth by right, its share on top of the seven's", sum3 + roWorst + ceiling_now + plain > 350,
         "%.1f" % (sum3 + roWorst + ceiling_now + plain))
    old = mutant(kit, "lump", "generator.h", "rackPairCost())\n                                       + (twoPlanes ? 2 : 1) * rackTickCost())",
                 "(plane_.timeOn() ? 5.3 : 0)))", "render_cpp")
    lumped = asked(old, every, False) - asked(old, rest, False)
    null("the lump of 5.3 a pass the first-made were asked until 4 Dec fails the same reading", abs(lumped - want1) > 1, "%.1f" % lumped)

    # The page's ceiling is the core's: scope.html's RACK_COST is kRackCost, type for type.
    page = open(os.path.join(CORE, "..", "web", "scope.html"), encoding="utf-8").read()
    rc = re.search(r"const RACK_COST = \{([^}]*)\}", page).group(1)
    page_cost = {k.strip(): float(v) for k, v in (p.split(":") for p in rc.split(","))}
    names = ["plane", "space", "eq", "phaser", "chorus", "delay", "reverb", "rotary"]
    core_cost = dict(zip(names, table("kRackCost")))
    check("the page's RACK_COST is the core's kRackCost, so Add greys a type where the core would put it over", page_cost == core_cost,
          "%s %s" % (page_cost, core_cost))
    null("R4's table, which the page held until 4 Dec, fails the same comparison",
         dict(zip(names, [0, 14, 12, 20, 13, 14, 21, core_cost["rotary"]])) != core_cost)
    # The Rotary given its own cost there, so the null fails on R4's seven alone and not on a missing eighth.
    page_ceiling = float(re.search(r"const RACK_CEILING = ([0-9.]+)", page).group(1))
    check("and the page's RACK_CEILING is the core's kRackCeiling", page_ceiling == ceiling_now, "%s %s" % (page_ceiling, ceiling_now))
    null("the 175 both held until 5 Dec fails it", 175 != ceiling_now)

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
