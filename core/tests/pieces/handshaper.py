"""Each hand's shaper is its own (7 Dec, the owner's, from the layering study on
claude/layering-load-into): with two hands, any Picture amount above nought on
the lower hand (the bed) made the upper hand (a piano) 1.2 dB quieter, the same
at 10 as at 100 and with the bed silent, and a routing on the fold at a
thousandth did it too.

It was a switch read across hands. The generator switched a hand's voice
shaper in when the hand had a drive or a fold of its own or when *any* route
reached the drive or the fold slot - and the Picture's Memory pushes the fold,
so one hand's push switched in both hands' shapers. The shaper the upper hand
was given ran at nought drive and nought fold, which is the identity on paper,
but it is oversampled: its filters delay and colour the voice, so the sound
moved by up to 0.86 of full scale sample for sample here (and 1.2 dB on the
study's felt piano, whose top its filters took). Now each route says which
hands it can reach (`Route::reachA`, `reachB`: a depth on it, or on one of the
loop's parts, that is not nought for that hand), and each hand's shaper comes
in only on its own.

The check is the owner's, against the failure: the upper hand's output the
same to the bit whatever the lower hand's Picture amount, with the lower hand
silent, so what is heard is the upper hand alone; and the same for a routing
on the fold at the lower hand's depth alone, and the other way round. The
fixture is a saw, whose top the shaper's filters reach; a sine at a low pitch
would pass much of it untouched. Its nulls: the core with the fix taken out
(both hands switched by any route, as before) fails every one, and the upper
hand's own Picture does move the upper hand, so the comparison can see a
change where there is one.
"""
import json, os, shutil, subprocess

import numpy as np

from pieces.headroom import code
from pieces.kit import BUILD, HERE, INCLUDE

# Both hands play every note (a Layer), the lower silent at a level of nought.
BASE = {"shape": "sine", "freq": 220, "midiMode": "poly", "layers": "layer", "amp": 0, "bAmp": 40,
        "bShape": "ramp", "oscScan": 60, "bScan": 0, "pictureAmount": 0, "bPictureAmount": 0,
        "atk": 5, "bAtk": 5, "display": "xy"}
# And the other way round: the upper silent, the lower a saw.
OTHER = dict(BASE, shape="ramp", amp=40, bAmp=0, bShape="sine", oscScan=0, bScan=60)

UNFIX = [("generator.h", "        shapeRouted = shapeRouted || r.reachA;\n        shapeRoutedB = shapeRoutedB || r.reachB;",
          "        shapeRouted = true;\n        shapeRoutedB = true;")]


def unfixed():
    root = os.path.join(BUILD, "handshaper-unfixed")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for rel, old, new in UNFIX:
        path = os.path.join(root, "include", "scope", rel)
        text = open(path, encoding="utf-8").read()
        assert text.count(old) == 1, "%s: the fix the null takes out is not where it expects" % rel
        open(path, "w", encoding="utf-8").write(text.replace(old, new))
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def render(exe, setup):
    """A chord of three held for a second and a half, and let go: the heard pair."""
    tag = "%d-%d" % (os.getpid(), abs(hash((exe, json.dumps(setup, sort_keys=True)))) % 10**9)
    heard, script = (os.path.join(BUILD, "handshaper-%s.%s" % (tag, x)) for x in ("heard", "txt"))
    lines = [["make", 48000, code(setup, 16)], ["record", "heard", heard]]
    lines += [["midi", 0x90, k, 100] for k in (48, 60, 64, 67)]
    lines += [["to", 1.5]] + [["midi", 0x80, k, 0] for k in (48, 60, 64, 67)] + [["to", 2.0], ["record", "heard"]]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    x = np.fromfile(heard, dtype=np.float32).reshape(-1, 2)
    for p in (heard, script): os.remove(p)
    return x


def cases():
    """(what, the setup the silent hand's change is measured against, the changed one)."""
    out = []
    for pa in (10, 100):
        out.append(("the upper hand, the lower hand's Picture at %d" % pa, BASE, dict(BASE, pictureAmount=pa)))
    out.append(("the upper hand, a routing on the fold at the lower hand's depth alone (0.001)", BASE,
                dict(BASE, mod="lfo1>gen.fold@0.001", modB="lfo1>gen.fold@0")))
    out.append(("the upper hand, a routing on the drive at the lower hand's depth alone (0.001)", BASE,
                dict(BASE, mod="lfo1>gen.drive@0.001", modB="lfo1>gen.drive@0")))
    out.append(("the lower hand, the upper hand's Picture at 100", OTHER, dict(OTHER, bPictureAmount=100)))
    out.append(("the lower hand, a routing on the fold at the upper hand's depth alone", OTHER,
                dict(OTHER, mod="lfo1>gen.fold@0", modB="lfo1>gen.fold@0.001")))
    return out


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    for what, a, b in cases():
        x, y = render(exe, a), render(exe, b)
        check("%s: the same to the bit as at nought, the other hand silent" % what,
              np.array_equal(x, y) and np.abs(x).max() > 0.01,
              "most apart %.6f, the loudest %.3f" % (float(np.abs(x - y).max()), float(np.abs(x).max())))

    # The comparison can see a change: the upper hand's own Picture moves the upper hand.
    x, y = render(exe, BASE), render(exe, dict(BASE, bPictureAmount=100, bScan=60))
    null("the upper hand's own Picture at 100 moves the upper hand", float(np.abs(x - y).max()) > 1e-3,
         "most apart %.6f" % float(np.abs(x - y).max()))

    # Each fails on the core with the fix taken out: any route switching in both hands' shapers.
    broken = unfixed()
    for what, a, b in cases():
        x, y = render(broken, a), render(broken, b)
        null("without the fix, %s moves it" % what, float(np.abs(x - y).max()) > 1e-3,
             "most apart %.6f" % float(np.abs(x - y).max()))
