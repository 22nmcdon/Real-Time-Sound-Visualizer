"""Any order (the free rack's R3, 2 Dec; web/docs/free-rack.md): every module
but the Plane goes anywhere in the rack, the Reverb too, through the face's
hidden `rack` text box, which the core's panel hears as text (restore.h's
rackMove). What would go wrong, and what is checked for it, each with its null:

- A rack that runs its list in some other order than it is given, or a stage
  that reads another's state. Every order the decisions allow - the Plane
  first, the six others in each of their 720 orders - run through the rack,
  against the same pair through seven racks of one module each, chained in
  that order, sample by sample (tools/rack_order_cpp.cpp): equal to the bit,
  and all 720 different, on a diagonal line through a fold, a twist, Space's
  turn and width, an EQ, a phaser, a chorus, a delay and a reverb - never a
  circle. The null: a rack that runs its modules in the fixed order of their
  places, whatever its list says, parts from the chain.
- The face's move not the order a code names. The instrument handed the box's
  text as a hand, for a spread of orders - each module moved to each place
  from today's, and the whole reversed under the Plane - plays what the same
  rack in a version-17 code plays, to the bit, and the face's text box and
  the generator's order say that rack. The null: the rack left alone is not.
- The pin. A text naming a Plane below other modules is read with it pinned
  back to the top (decision 9), from the box as from a code: it plays the
  order with the Plane first. The null: a core with the pin taken out plays
  it differently.
- A text the rack will not take. One naming any other set of instances than
  the rack holds - fewer, or as many with one of another number - which there are is R4's Add and Delete, which tell the
  matrix - is refused, the rack as it was. The null: the same rack in a code
  plays two modules, and differently.
- A project reopened in another order than it was left in. The hand the state
  keeps on the box is the rack the box made, not the text sent, so a refused
  or pinned text replays as what played. The null: the text as sent.
- An old project's hand on the order menu the box replaced (F5b to R2) still
  reorders the phaser, chorus and delay where they stand: rack.py holds it.
- Add's placement (R4's, written down here when the order stopped being a
  rule): each type where today's order would put it (setup.h's rackAddAt).
  The null: a core with the Reverb ranked with the three puts a phaser,
  chorus or delay added to today's rack after the Reverb.
- Real time: block_alloc_cpp's `rackmove` path moves a module through the box
  every eighth block for hundreds of blocks, and the blocks after allocate
  nothing on the audio thread (rack.py's null for the same counter stands).
"""
import json, os, shutil, subprocess

from pieces.kit import BUILD, CORE, INCLUDE
from pieces.rack import FIG, RATE, code, hash_of, v17

TODAY = ["pl1", "sp1", "eq1", "ph1", "ch1", "dl1", "rv1"]


def moved(module, to):
    rest = [x for x in TODAY if x != module]
    rest.insert(to, module)
    return " ".join(rest)


def mutant(name, header, old, new, tool):
    root = os.path.join(BUILD, "rackorder-mutant-" + name)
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


def read_rack(kit, lines):
    """render_cpp's `rack` reading after `lines`: the box, the generator's order and the hand kept, apart by |."""
    out = kit.render(lines + [["to", 0.01], ["read", "rack"]], raw=True)
    return [l[5:] for l in out.split("\n") if l.startswith("rack ")][-1]


def run(kit):
    check, null = kit.check, kit.null

    # Every order, against its stages chained.
    words = kit.run_args("rack_order_cpp").split()
    check("every order the decisions allow - the Plane first, the six others in each of their 720 orders - plays as its "
          "stages chained in that order, to the bit, and all 720 differ on the diagonal",
          words[1] == "720" and float(words[3]) == 0 and words[5] == "720", " ".join(words))
    fixed = mutant("fixed", "plane.h",
                   "    for (int k = 0; k < count_; k++) {\n      const auto at = static_cast<std::size_t>(order_[static_cast<std::size_t>(k)]);  // in the rack's order\n",
                   "    for (int k = 0; k < kRackSlots; k++) {\n      if (!in_[static_cast<std::size_t>(k)]) continue;\n"
                   "      const auto at = static_cast<std::size_t>(k);\n", "rack_order_cpp")
    w2 = subprocess.run([fixed], check=True, capture_output=True, text=True).stdout.split()
    null("a rack that runs its places in a fixed order, whatever its list, parts from the chain and hears one order",
         float(w2[3]) > 1e-3 and w2[5] == "1", " ".join(w2))

    # The box's move against the same rack in a code, in the instrument.
    exe = kit.build("render_cpp")
    base = code(v17(FIG), 17)
    orders = sorted({moved(m, to) for m in TODAY[1:] for to in range(1, 7)} | {"pl1 " + " ".join(reversed(TODAY[1:]))})
    orders = [o for o in orders if o != " ".join(TODAY)]
    bad, shown = [], []
    for o in orders:
        by_box = hash_of(exe, base, [["control", "rack", o]])
        by_code = hash_of(exe, code(v17(FIG, o), 17))
        if by_box != by_code: bad.append(o)
        read = read_rack(kit, [["make", RATE, base], ["control", "rack", o]])
        box, playing, hand = read.split("|")
        if not (box == o and playing == ",".join(x[:2] for x in o.split()) and hand == o): shown.append((o, read))
    check("the box moved to %d orders - each module to each place, and the six reversed - plays each as the same rack in "
          "a code, to the bit" % len(orders), not bad, repr(bad[:3]))
    check("and the box, the generator's order and the hand the state keeps all say that rack", not shown, repr(shown[:2]))
    loaded = "%s|%s|-" % (orders[0], ",".join(x[:2] for x in orders[0].split()))
    coded = read_rack(kit, [["make", RATE, code(v17(FIG, orders[0]), 17)]])
    check("a code's rack is what the box says once it is loaded, with no hand", coded == loaded, coded)
    null("the base's box does not say it", read_rack(kit, [["make", RATE, base]]) != loaded)
    still = hash_of(exe, base)
    null("the rack left alone is not those orders", all(still != hash_of(exe, code(v17(FIG, o), 17)) for o in orders[:4]))

    # The pin, from the box.
    late = "sp1 eq1 pl1 rv1 ph1 ch1 dl1"
    pinned = "pl1 sp1 eq1 rv1 ph1 ch1 dl1"
    want = hash_of(exe, code(v17(FIG, pinned), 17))
    check("a text naming the Plane lower is read with it pinned to the top: it plays the order with the Plane first",
          hash_of(exe, base, [["control", "rack", late]]) == want)
    read = read_rack(kit, [["make", RATE, base], ["control", "rack", late]])
    check("and the box and the hand kept say the pinned order, not the text sent", read == "%s|%s|%s" % (pinned, "pl,sp,eq,rv,ph,ch,dl", pinned),
          read)
    unpinned = mutant("unpinned", "setup.h",
                      "  const auto top = std::stable_partition(out.begin(), out.end(), [](const RackId& r) { return r.place == kRackPlane; });\n"
                      "  std::stable_sort(out.begin(), top, [](const RackId& a, const RackId& b) { return a.number < b.number; });\n",
                      "", "render_cpp")
    null("a core with the pin taken out plays the box's text otherwise", hash_of(unpinned, base, [["control", "rack", late]]) != want)

    # Another set of instances is refused.
    other = "pl1 dl1"
    moved_first = hash_of(exe, base, [["control", "rack", pinned]])
    check("a text naming another set of instances is refused: the rack plays on as it was",
          hash_of(exe, base, [["control", "rack", pinned], ["control", "rack", other]]) == moved_first)
    read = read_rack(kit, [["make", RATE, base], ["control", "rack", pinned], ["control", "rack", other]])
    check("and the box and the hand kept say the rack that plays, not the text refused",
          read == "%s|%s|%s" % (pinned, "pl,sp,eq,rv,ph,ch,dl", pinned), read)
    null("the same two modules in a code are heard, and differently", hash_of(exe, code(v17(FIG, other), 17)) != moved_first)
    # As many instances, one of them another (a second delay's number for the first's): refused too.
    swapped = "pl1 sp1 eq1 rv1 ph1 ch1 dl2"
    # Heard, a second delay's number plays the first's settings, the one delay the brain has (R4 makes them two), so
    # the refusal is read off the box and the hand kept: a mutation pass found the sound alone could not tell.
    swap = read_rack(kit, [["make", RATE, base], ["control", "rack", pinned], ["control", "rack", swapped]])
    check("a text naming as many instances, one of them not the rack's (dl2 for dl1), is refused as well: the box and the "
          "hand kept still name dl1", swap == "%s|%s|%s" % (pinned, "pl,sp,eq,rv,ph,ch,dl", pinned), swap)
    null("a text the rack does take moves that reading",
         read_rack(kit, [["make", RATE, base], ["control", "rack", pinned], ["control", "rack", orders[0]]])
         != "%s|%s|%s" % (pinned, "pl,sp,eq,rv,ph,ch,dl", pinned))
    # A project reopened: its hands replayed over its setup, as the plugin loads one.
    hands = {"pluginHands": [["c", "rack", pinned]]}
    check("a project kept with that hand reopens in the order it was left in",
          hash_of(exe, base, [["setup", code(dict(v17(FIG), **hands), 17)]]) == hash_of(exe, base, [["setup", code(v17(FIG, pinned), 17)]]))
    null("one kept with the refused text as sent would reopen in today's order",
         hash_of(exe, base, [["setup", code(dict(v17(FIG), pluginHands=[["c", "rack", other]]), 17)]]) == still != moved_first)

    # Add's placement.
    cases = [("pl1 sp1 eq1 ph1 ch1 dl1 rv1", ["pl", "sp", "eq", "ph", "ch", "dl", "rv"], [1, 2, 3, 6, 6, 6, 7]),
             ("pl1 rv1 dl1", ["ph", "rv", "sp", "pl"], [1, 3, 1, 1]),
             ("", ["pl", "dl", "rv"], [0, 0, 0]),
             ("pl1 dl1 eq1 rv1", ["eq", "sp"], [1, 1])]
    got = [[int(x) for x in kit.run_args("rack_order_cpp", "add", r, *types).split()] for r, types, _ in cases]
    check("Add's places: each type where today's order puts it - a Plane at the foot of the Planes, Space after them, "
          "the EQ before the three, those before the first Reverb, a Reverb at the end",
          got == [w for _, _, w in cases], repr(got))
    ranked = mutant("rank", "setup.h", "place == kRackReverb ? 4 : 3", "place == kRackReverb ? 3 : 3", "rack_order_cpp")
    g2 = [int(x) for x in subprocess.run([ranked, "add", cases[0][0], *cases[0][1]], check=True, capture_output=True,
                                         text=True).stdout.split()]
    null("a core with the Reverb ranked with the three puts a phaser, chorus or delay added after the Reverb",
         g2 != cases[0][2] and g2[3:6] == [7, 7, 7], repr(g2))

    # Real time.
    words = kit.run_args("block_alloc_cpp", "rackmove").split()
    check("a module moved through the box every eighth block: the rack follows, and the blocks after allocate nothing on "
          "the audio thread", words[1] == "0" and words[2] == "0" and float(words[3]) >= 6, " ".join(words))
