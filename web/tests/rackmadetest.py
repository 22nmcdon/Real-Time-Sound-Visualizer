"""The rack's modules made from their types (the free rack's R2, 2 Dec;
web/docs/free-rack.md, The markup).

Each type's markup is a <template>, and each instance's module is made from
it as the page starts, its ids the instance's ("dl1-mix"). What would go
wrong, and what is checked for it, each check seen red first on a page made
wrong on purpose (the nulls):

- an id on two elements: a module copied rather than made, or a control kept
  under its old id beside the instance's, is a control answering to two
  places ("Controls are moved, never copied", CLAUDE.md). Every id on the
  page is counted; the null puts a second element under one module's id;
- a module that is not its type's, made: every id in it the instance's
  (but what is carried into it, the screen's turn), every label and every
  modulation row naming a control of its own module, and its elements those
  the template makes, in order. The null is a module copied from another
  instance's, as a duplicate made by copying would be, and judged as a third;
- a template that holds an instance's id, so making two of a type would
  make an id twice; the null is a fragment with a real id in it;
- fxControl naming anything but the first-made instance's control, or
  answering for a name the type has not got;
- the morph's sliders read from where the modules stand, which the order
  menu moves, rather than from the rack: MORPH_IDS against the instances'
  own sliders, with the order moved; the null reads them off the page after
  the move, which differs;
- a name left behind: the host's knobs, the info line's words, the hands'
  sections, the modulation rows and every label naming a control that is not
  there. The null is an old name, "delayMix", which names nothing now.
"""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")
COMPILED_CORE = os.path.join(HERE, "compiled_core.js")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

def null(name, red, detail=""):
    check("null: " + name, red, detail)

# Every id on the page, and those on more than one element.
TWICE = """() => {
  const seen = new Map();
  for (const n of document.querySelectorAll('[id]')) seen.set(n.id, (seen.get(n.id) || 0) + 1);
  return { count: seen.size, twice: [...seen].filter(([, k]) => k > 1).map(([id]) => id) };
}"""

# A module judged as made from its type's template for instance `inst`: every
# id its instance's but the carried ones; every label's `for` and modulation
# row's control inside it; and its elements, in order, the template's made
# with the instance's ids (written here again, not by makeRackModule, so the
# judge does not read the maker it judges).
JUDGE = """([root, inst, carried]) => {
  const type = root.dataset.fx;
  const tpl = document.querySelector('template[data-fx-type="' + type + '"]').content.firstElementChild;
  const own = (id) => id === inst || id.startsWith(inst + '-');
  const nodes = [root, ...root.querySelectorAll('*')];
  const foreign = nodes.filter((n) => n.id && !own(n.id) && !carried.includes(n.id)).map((n) => n.id);
  const inside = (id) => nodes.some((n) => n.id === id);
  const astray = [...root.querySelectorAll('label[for], [data-mod-control]')]
    .map((n) => n.getAttribute('for') || n.dataset.modControl).filter((id) => !inside(id));
  /* The template made by hand: its named elements, "$" the instance, in order, against the module's
     named elements but what was carried in. Named ones only: the knobs build their faces over the
     range inputs as the page starts, which the template has not got. */
  const made = [tpl, ...tpl.querySelectorAll('[id]')].map((n) => n.tagName + '#' + n.getAttribute('id').replace(/^\\$/, inst));
  const shown = nodes.filter((n) => n.id && !carried.includes(n.id)).map((n) => n.tagName + '#' + n.id);
  const differ = made.length !== shown.length ? [made.length, shown.length] : made.map((m, i) => [m, shown[i]]).filter(([a, b]) => a !== b).slice(0, 2);
  return { foreign, astray, differ, ok: !foreign.length && !astray.length && !differ.length };
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME)
    p = b.new_page(viewport={"width": 1400, "height": 900})
    bad = []
    p.on("pageerror", lambda e: bad.append("pageerror: " + str(e)))
    p.add_init_script(path=COMPILED_CORE)
    p.goto(f"file://{ART}/scope.html"); p.wait_for_timeout(800)
    if p.locator("#helpClose").is_visible(): p.locator("#helpClose").click()
    p.evaluate("() => { setView('bench'); setBenchTab('space'); }"); p.wait_for_timeout(300)

    print("\n--- one element an id ---")
    once = p.evaluate(TWICE)
    print("    %d ids" % once["count"])
    check("every id on the page is on one element, the rack's %d modules made from their types among them"
          % p.evaluate("() => rackModules.length"), once["twice"] == [] and once["count"] > 800, str(once["twice"][:5]))
    twice = p.evaluate("() => { const c = document.createElement('input'); c.id = fxControl('delay', 'mix'); c.className = 'twin'; "
                       "document.body.appendChild(c); return null; }")
    nulled = p.evaluate(TWICE)
    p.evaluate("() => document.querySelector('input.twin').remove()")
    null("a second element under the Delay's Mix's id is caught", nulled["twice"] == ["dl1-mix"], str(nulled["twice"]))
    old = p.evaluate("() => ['planeGroup', 'timeGroup', 'delayMix', 'reverbMix', 'eqLow', 'linkDelay', 'planeAmount'].filter((id) => document.getElementById(id))")
    check("and no control is kept under its old name beside its instance's", old == [], str(old))

    print("\n--- each module made from its type ---")
    made = p.evaluate("""(judge) => {
      const f = eval(judge);
      return rackModules.map((m) => [m.inst, m.type, f([m.root, m.inst, m === rackFirst.plane ? ['rotateRow', 'rotate', 'rotateValue'] : []])]);
    }""", JUDGE)
    print("    %s" % [(i, t, r["ok"]) for i, t, r in made])
    check("today's seven, one of each type in today's order", [(i, t) for i, t, _ in made] ==
          [("pl1", "plane"), ("sp1", "space"), ("eq1", "eq"), ("ph1", "phaser"), ("ch1", "chorus"), ("dl1", "delay"), ("rv1", "reverb")],
          str([(i, t) for i, t, _ in made]))
    # Since the Rotary (8 Dec) there is a type the rack does not start with, so "every first is in the rack" no longer
    # holds; it became two clauses that together say more. A type the rack holds has as its first the module made
    # first of it, shown; a type it does not hold has its stand-in - numbered 0, never entered, never shown - so the
    # face's code that writes a type's first-made has somewhere to write that nobody sees.
    FIRSTS = """(swap) => {
      const firsts = Object.assign({}, rackFirst, swap ? swap() : {});
      const shown = new Set(Array.from(document.querySelectorAll('#rackList > .fx-module')));
      const held = [], absent = [];
      for (const type of Object.keys(RACK_CODE)) {
        const mine = rackModules.filter((m) => m.type === type)
          .sort((a, b) => Number(a.inst.slice(2)) - Number(b.inst.slice(2)));
        const f = firsts[type];
        if (mine.length) { if (!(f === mine[0] && shown.has(f.root))) held.push(type); }
        else if (!(f && f === rackStandIn[type] && f.standIn && f.inst === RACK_CODE[type] + '0'
                   && !rackModules.includes(f) && !rackMade[f.inst] && !shown.has(f.root) && !f.root.isConnected
                   && !(f.root.offsetParent))) absent.push(type);
      }
      return { held, absent, types: Object.keys(RACK_CODE).filter((t) => !rackModules.some((m) => m.type === t)) };
    }"""
    firsts = p.evaluate("(src) => eval(src)(null)", FIRSTS)
    check("every type the rack holds has the module made first of it as its first, shown in the rack", firsts["held"] == [], str(firsts))
    check("every type it does not hold has its stand-in as its first, numbered 0 and not in the visible rack",
          firsts["absent"] == [] and firsts["types"] == ["rotary"], str(firsts))
    held_null = p.evaluate("""(src) => eval(src)(() => ({ delay: { inst: 'dl0', type: 'delay', standIn: true,
      root: document.createElement('div') } }))""", FIRSTS)
    null("a held type answered by a stand-in instead of its module is caught", held_null["held"] == ["delay"], str(held_null))
    absent_null = p.evaluate("(src) => eval(src)(() => ({ rotary: rackFirst.delay }))", FIRSTS)
    null("a type not held answered by a module in the rack is caught", absent_null["absent"] == ["rotary"], str(absent_null))
    shown_null = p.evaluate("""(src) => { const s = rackStandIn.rotary.root, list = document.getElementById('rackList');
      list.appendChild(s); const out = eval(src)(null); s.remove(); return out; }""", FIRSTS)
    null("and a stand-in put into the visible rack is caught", shown_null["absent"] == ["rotary"], str(shown_null))
    check("each module's ids its instance's, its labels and rows naming its own controls, its elements its template's in order",
          all(r["ok"] for _, _, r in made), str([(i, r) for i, _, r in made if not r["ok"]][:2]))
    copied = p.evaluate("""(judge) => {
      const f = eval(judge);
      const copy = rackFirst.delay.root.cloneNode(true);
      copy.dataset.inst = 'dl2';
      return f([copy, 'dl2', []]);
    }""", JUDGE)
    null("a second Delay copied from the first, not made, is told apart: its ids the first's", not copied["ok"]
         and "dl1-mix" in copied["foreign"], str({k: v[:3] for k, v in copied.items() if k != "ok"}))
    short = p.evaluate("""(judge) => {
      const f = eval(judge);
      // The Delay with its Wow taken out, as a maker that dropped a control would leave it; put back after.
      const wow = el[fxControl('delay', 'wow')].closest('.menu-row'), at = wow.nextSibling, parent = wow.parentNode;
      wow.remove();
      const out = f([rackFirst.delay.root, 'dl1', []]);
      parent.insertBefore(wow, at);
      return out;
    }""", JUDGE)
    null("a module missing one of its template's controls is told apart", not short["ok"] and short["foreign"] == [], str(short["differ"]))
    stray = p.evaluate("""(judge) => {
      const f = eval(judge);
      // The Plane judged without the carried turn named: the screen's rotate is not its own.
      return f([rackFirst.plane.root, 'pl1', []]);
    }""", JUDGE)
    null("and the screen's turn, carried into the first Plane, is seen to be carried, not the Plane's", "rotate" in stray["foreign"], str(stray["foreign"]))
    tpl = p.evaluate("""() => [...document.querySelectorAll('template[data-fx-type]')]
      .flatMap((t) => [...t.content.querySelectorAll('[id]')].map((n) => n.id)).filter((id) => !/^\\$(-|$)/.test(id))""")
    check("no template holds an id of its own: each is \"$\" or \"$-\" and its name", tpl == [], str(tpl[:5]))
    tnull = p.evaluate("""() => { const t = document.createElement('template'); t.innerHTML = '<div id="$"><input id="dl1-mix"></div>';
      return [...t.content.querySelectorAll('[id]')].map((n) => n.id).filter((id) => !/^\\$(-|$)/.test(id)); }""")
    null("a template with a real id in it is caught", tnull == ["dl1-mix"], str(tnull))
    carried = p.evaluate("() => [document.getElementById('rackCarry'), document.querySelectorAll('slot[data-carry]').length, "
                         "rackFirst.plane.root.contains(document.getElementById('rotateRow'))]")
    check("what a module carries is moved into the first Plane: the carrier gone, no slot left, the screen's turn in it",
          carried == [None, 0, True], str(carried))

    print("\n--- fxControl, the first made of a type ---")
    fx = p.evaluate("""() => {
      const named = Object.keys(rackFirst).filter((t) => !rackFirst[t].standIn).map((t) => [t, fxControl(t, ''), fxControl(t, 'link')]);
      // Refused in its own words, naming what it has not got - not by a TypeError on the way to a name it never had.
      const throws = (t, n) => { try { fxControl(t, n); return false; } catch (e) { return /^(no |the )/.test(e.message) && e.message.includes(n && t !== 'flanger' ? n : t); } };
      return { named, mix: fxControl('delay', 'mix'), inFirst: rackFirst.delay.root.contains(el[fxControl('delay', 'mix')]),
               wrongName: throws('delay', 'mixx'), wrongType: throws('flanger', 'mix'), absent: (() => { try { fxControl('rotary', 'mix'); return false; } catch (e) { return e.message === 'no rotary in the rack'; } })(), rightName: throws('delay', 'mix') };
    }""")
    print("    %s" % fx)
    check("each type's id and link name its first-made instance", fx["named"] == [[t, i, i + "-link"] for t, i in
          [("plane", "pl1"), ("space", "sp1"), ("eq", "eq1"), ("phaser", "ph1"), ("chorus", "ch1"), ("delay", "dl1"), ("reverb", "rv1")]]
          and fx["mix"] == "dl1-mix" and fx["inFirst"], str(fx["named"]))
    check("and a name or a type it has not got throws, rather than naming nothing, a type the rack does not hold (the Rotary) included",
          fx["wrongName"] and fx["wrongType"] and fx["absent"])
    null("a name it has got does not throw", not fx["rightName"])

    print("\n--- the morph's sliders from the rack ---")
    morph = p.evaluate("""async () => {
      const fromRack = rackModules.flatMap((m) => [...m.root.querySelectorAll('input[type="range"][id]')].map((r) => r.id))
        .filter((id) => !MORPH_SKIP.has(id));
      const rackPart = MORPH_IDS.filter((id) => rackModules.some((m) => m.root.contains(el[id])));
      setRack(['pl1', 'rv1', 'sp1', 'eq1', 'dl1', 'ch1', 'ph1']); await new Promise((r) => setTimeout(r, 100));
      const fromPage = [...document.querySelectorAll('#rackGroup input[type="range"][id]')].map((r) => r.id).filter((id) => !MORPH_SKIP.has(id));
      const rackAfter = MORPH_IDS.filter((id) => rackModules.some((m) => m.root.contains(el[id])));
      setRack(rackEntriesOf(RACK_DEFAULT));
      return { fromRack, rackPart, rackAfter, fromPage, contiguous: MORPH_IDS.indexOf(rackPart[0]) + rackPart.length - 1 === MORPH_IDS.indexOf(rackPart[rackPart.length - 1]) };
    }""")
    check("the morph walks each instance's own sliders, in the order the instances were made, together where the rack stands (%d)" % len(morph["rackPart"]),
          morph["rackPart"] == morph["fromRack"] and morph["rackAfter"] == morph["fromRack"] and morph["contiguous"] and len(morph["fromRack"]) > 50,
          str(morph["rackPart"][:4]))
    null("read off the page with the order moved, the sliders stand in another order", morph["fromPage"] != morph["fromRack"],
         str(morph["fromPage"][:4]))

    print("\n--- a morph's end writes the rack's sliders as their fields ---")
    ends = p.evaluate("""() => {
      setControl(fxControl('delay', 'mix'), 20); morphStore('a');
      setControl(fxControl('delay', 'mix'), 70); morphStore('b');
      const s = snapshot(), face = encodeMorphEnd(morph.b, (id) => (morph.a ? morph.a[id] : morphHome(id)));
      const back = (restore(s), [morph.a[fxControl('delay', 'mix')], morph.b[fxControl('delay', 'mix')]]);
      return { a: s.morphA, b: s.morphB, face, back };
    }""")
    print("    %s" % ends)
    check("an end in a setup names the Delay's Mix as its field, dl1.mix, and a restore puts it back on its control",
          "dl1.mix:" in ends["b"] and "dl1-mix" not in ends["b"] + ends["a"] and ends["back"] == [20, 70], str(ends))
    null("the face's own end, before the snapshot writes it, names the control, dl1-mix", "dl1-mix:" in ends["face"], ends["face"])

    print("\n--- nothing names a control that is not there ---")
    names = p.evaluate("""() => {
      // `bars`, the drawbars' registration, is a value over nine sliders (el.bars), not an element.
      // Since the Rotary (8 Dec) a type can be absent from the rack, and then the first-made's names - the hands',
      // the words' - answer to its stand-in, which is never shown: such a name is there when `el` gives it the
      // stand-in's own control and the page has no element by it. Any other name must be an element on the page.
      const rackish = (id) => /^(pl|sp|eq|ph|ch|dl|rv|ro)[0-9]+(-|$)/.test(id);
      const absent = (id) => { const t = rackish(id) && RACK_TYPE_OF[id.slice(0, 2)];
        return t && !rackModules.some((m) => m.type === t) ? t : null; };
      const here = (id) => { const t = absent(id);
        if (!t) return !!document.getElementById(id);
        const stand = rackStandIn[t], name = id.slice(id.indexOf('-') + 1);
        return !!stand && id.startsWith(RACK_CODE[t] + '1-') && !!stand.controls[name] && el[id] === stand.controls[name]
          && !document.getElementById(id); };
      const gone = (ids) => ids.filter((id) => !here(id) && id !== 'bars');
      const handIds = () => Object.values(HAND_SECTIONS).flatMap((s) => s.controls);
      // The nulls, each put back: an absent type's name given something that is not its stand-in's control, and a
      // held type's control taken off the page.
      const kept = el['ro1-mix'];
      el['ro1-mix'] = document.body; const wrongStand = gone(handIds()); el['ro1-mix'] = kept;
      const mix = document.getElementById('dl1-mix'), at = mix.nextSibling, parent = mix.parentNode;
      mix.remove(); const offPage = gone(handIds()); parent.insertBefore(mix, at);
      return {
        viaStand: [...handIds(), ...Object.keys(CONTROL_WORDS)].filter((id) => absent(id) && here(id)),
        wrongStand, offPage,
        host: gone(HOST_PARAMS), hostRack: HOST_PARAMS.filter(rackish),
        words: gone(Object.keys(CONTROL_WORDS).filter(rackish)), wordsRack: Object.keys(CONTROL_WORDS).filter(rackish).length,
        hands: gone(handIds()),
        links: Object.keys(HAND_SECTIONS).filter((s) => !linkButton(s)),
        rows: gone([...document.querySelectorAll('[data-mod-control]')].map((n) => n.dataset.modControl)),
        labels: gone([...document.querySelectorAll('#rackGroup label[for]')].map((n) => n.htmlFor)),
        old: gone(['delayMix']),
      };
    }""")
    print("    %s" % {k: v for k, v in names.items()})
    check("the host's knobs name controls that are there, the rack's four the first instances'",
          names["host"] == [] and names["hostRack"] == ["pl1-amount", "dl1-mix", "ph1-mix", "rv1-mix"], str(names["hostRack"]))
    check("the info line's words name the rack's controls by their instances' ids, %d of them, each there" % names["wordsRack"],
          names["words"] == [] and names["wordsRack"] > 80, str(names["words"][:5]))
    check("the hands' sections and their links, the modulation rows and the rack's labels all name controls that are there",
          names["hands"] == [] and names["links"] == [] and names["rows"] == [] and names["labels"] == [],
          str({k: names[k] for k in ("hands", "links", "rows", "labels")}))
    null("an old name, the Delay's Mix before R2, names nothing", names["old"] == ["delayMix"])
    check("a type the rack does not hold (the Rotary) is named through its stand-in: the hands' four and its words, each the stand-in's own control",
          sorted(set(names["viaStand"])) == ["ro1-brake", "ro1-link", "ro1-mix", "ro1-speed", "ro1-width"], str(names["viaStand"]))
    null("an absent type's name given anything but its stand-in's control is caught", names["wrongStand"] == ["ro1-mix"], str(names["wrongStand"]))
    null("a held type's control taken off the page is caught", names["offPage"] == ["dl1-mix"], str(names["offPage"]))

    check("no page errors", not bad, "; ".join(bad[:3]))
    b.close()

print("\n" + ("all passed" if not fails else "FAILED: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
