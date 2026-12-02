"""The rack's controls by their instances' ids (the free rack's R2, 2 Dec), on
the core's whole instrument.

The page makes each module from its type's template, its controls the
instance's ("dl1-mix"), and the core's panel names them so: each type's
sliders and menus once (panel_controls.h's kRackControls), an instance's
control its id and the name. What would go wrong, and what is checked:

- a plugin project saved before R2 losing its hands on the rack: its state
  keeps each hand by the control's name then (`pluginHands`, and
  `pluginSliders` before that), "delayMix", which the panel no longer has.
  The frozen map (kRackControlRenames) reads them as the first instance's,
  so the hand lands, is heard and is kept under its new name. The null is a
  hand on a name the map has not got, which is dropped and heard as nothing;
- the panel answering for an instance it has not got, or a name its type
  has not got: "dl2-mix" and "dl1-mixx" are refused, as "nonsense" is;
- a renamed control that reaches nothing: each instance's Mix moved by its
  new id is heard, against the same setup unmoved (the null: identical).
"""
import base64, json, os
import numpy as np

RATE = 48000
TONE = {"shape": "ramp", "pictureAmount": 0, "midiMode": "dyad", "atk": 1, "dec": 100, "sus": 80, "rel": 50}


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 17}, **setup)).encode()).decode().rstrip("=")


def run(kit):
    check, null = kit.check, kit.null
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "rackids.heard")

    def heard(setup, after=()):
        kit.render([["make", RATE, code(setup)], *after, ["record", "heard", where], ["to", 0.1], ["midi", 0x90, 57, 100],
                    ["to", 0.6], ["midi", 0x80, 57, 0], ["to", 1.2], ["record", "heard"]], raw=True)
        return np.fromfile(where, dtype=np.float32).reshape(-1, 2)

    def state(setup):
        """The state the instrument would save after loading `setup`: its hands, as it keeps them."""
        out = kit.instrument([["make", RATE, 128, code(setup)], ["block", 128, 128]])
        line = [l for l in out if l.startswith("state ")]
        if not line: return None
        text = line[-1].split(" ", 2)[2]
        return json.loads(base64.b64decode(text + "=" * (-len(text) % 4)).decode("latin-1"))

    print("    a project's hands kept before R2, by the controls' old names")
    old = [["s", "delayMix", "60"], ["s", "delayFeedback", "50"], ["c", "delaySync", "1/8"], ["s", "reverbMix", "40"],
           ["c", "planeType", "crush"], ["c", "planeSnap", "5"], ["k", "planeOS4"]]
    kept = state(dict(TONE, pluginHands=old))
    hands = (kept or {}).get("pluginHands") or []
    names = sorted({h[1] for h in hands if len(h) > 1})
    check("an old project's hands land on the first instances' controls and are kept under their names now",
          names == sorted(["dl1-mix", "dl1-feedback", "dl1-sync", "rv1-mix", "pl1-type", "pl1-snap", "pl1-os4"]), str(names))
    check("with the values they had", ["s", "dl1-mix", "60"] in hands and ["c", "dl1-sync", "1/8"] in hands
          and ["c", "pl1-snap", "5"] in hands, str(hands))
    dropped = state(dict(TONE, pluginHands=[["s", "delayMixx", "60"], ["s", "dl2-mix", "60"], ["s", "dl1-mixx", "60"]]))
    null("a hand on a name the map has not got, an instance the panel has not got or a name its type has not got is dropped",
         not (dropped or {}).get("pluginHands"), str((dropped or {}).get("pluginHands")))

    plain = heard(TONE)
    by_old = heard(dict(TONE, pluginHands=[["s", "delayMix", "80"], ["s", "delayMs", "120"]]))
    by_new = heard(dict(TONE, pluginHands=[["s", "dl1-mix", "80"], ["s", "dl1-ms", "120"]]))
    unknown = heard(dict(TONE, pluginHands=[["s", "delayMixx", "80"], ["s", "delayMss", "120"]]))
    sliders = heard(dict(TONE, pluginSliders="delayMix=80;delayMs=120"))
    check("and is heard: the Delay a hand under its old name turned up plays as the same hand under its new one, to the bit",
          np.array_equal(by_old, by_new) and float(np.abs(by_old - plain).max()) > 0.05, "%g" % float(np.abs(by_old - plain).max()))
    check("so do the sliders a state kept before the hands (pluginSliders), by their old names", np.array_equal(sliders, by_new))
    null("hands on names nothing has are heard as nothing, to the bit", np.array_equal(unknown, plain))

    print("    the morph's ends the instrument keeps")
    out = kit.instrument([["make", RATE, 128, code(TONE)], ["slider", "dl1-mix", "20"], ["click", "morphStoreA"],
                          ["slider", "dl1-mix", "70"], ["click", "morphStoreB"], ["block", 128, 128]])
    line = [l for l in out if l.startswith("state ")]
    text = line[-1].split(" ", 2)[2] if line else ""
    st = json.loads(base64.b64decode(text + "=" * (-len(text) % 4)).decode("latin-1")) if text else {}
    ends = [st.get("morphA", ""), st.get("morphB", "")]
    check("a stored end is kept naming the Delay's Mix as its field, dl1.mix, as the page's snapshot writes it",
          "dl1.mix:20" in ends[0] and "dl1.mix:70" in ends[1], str(ends))
    null("and never as the face's control, dl1-mix, which a setup does not name", "dl1-mix" not in "".join(ends), str(ends))

    print("    each instance's Mix by its id, heard")
    for inst, extra in (("dl1", [["slider", "dl1-ms", "90"]]), ("rv1", []), ("ch1", []), ("ph1", [])):
        moved = heard(TONE, [["slider", inst + "-mix", "100"], *extra])
        again = heard(TONE, [["slider", inst + "-mixx", "100"], *extra])
        check("%s-mix moves the sound" % inst, float(np.abs(moved - plain).max()) > 0.01, "%g" % float(np.abs(moved - plain).max()))
        null("%s-mixx, a name the type has not got, moves nothing" % inst, np.array_equal(again, heard(TONE, extra)))
