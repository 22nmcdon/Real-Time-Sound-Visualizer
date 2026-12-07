"""A key struck again under the sustain pedal strikes again (7 Dec, the owner's:
"You can't replay a note that is held down with a sustain pedal, its latched").

Under the pedal a key comes up and its note stays in the stack. Until 7 Dec a
note was its pitch: struck again, the keyboard found the pitch already held
(keyboard.h's applyNotesTo, `notesBefore_`, by pitch), so in Dyad and Mono no
key had gone down and nothing struck, and in Poly the voice already sounding
that pitch was found (voices.h's reconcileVoices) and went on as it was. A note
is now its key and which strike of that key it is (`Held::strike`, carried as
`NoteWant::strike` and `Voice::strike`): in Poly a key struck again strikes its
own voice's envelopes again from where they are (the Retrigger's restrike) and
its Mallet, and in Dyad and Mono it strikes the envelopes whether or not
Retrigger is on, since legato to the pitch already sounding is no change at
all. The strike count is what a voice that allocates by key and strikes its own
strings again (a piano) would want; no such voice is built.

The fixture has to be able to show it: a note held by the pedal at a sustain
of nought has died away by the time the key comes down again, so a strike is
the sound coming back and a latch is silence. At a sustain the re-strike may
do little (an organ held at full is the same struck again, as it should be),
so the bank is played with its amp envelopes made percussive and everything
else as shipped - its mode, its hands, its split and its Picture - in its own
mode and in Dyad and Mono. Its nulls: the core with the fix taken out (the
re-strike by pitch, as before) is silent where each check wants the note, and
the doubling check goes red on a doubled signal.
"""
import json, os, shutil, subprocess

import numpy as np

from pieces.headroom import bank, code
from pieces.kit import BUILD, HERE, INCLUDE

RATE = 48000
AGAIN = 1.2   # the moment the key comes down again, the pedal down since before the first strike
# Percussive in both hands: a sustain of nought, so a note the pedal holds has died away by AGAIN.
PERC = {"atk": 2, "dec": 150, "sus": 0, "rel": 300, "bAtk": 2, "bDec": 150, "bSus": 0, "bRel": 300}
SAW = {"shape": "ramp", "freq": 220, "display": "xy", **PERC}

UNFIX = [("voices.h", "    if (voice != nullptr && voice->strike != want.strike) {", "    if (false) {"),
         ("keyboard.h", "        same = same || b.second == n.strike;", "        same = true;")]


def unfixed():
    root = os.path.join(BUILD, "pedalstrike-unfixed")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for rel, old, new in UNFIX:
        path = os.path.join(root, "include", "scope", rel)
        text = open(path, encoding="utf-8").read()
        assert text.count(old) == 1, "%s: the fix the null takes out is not where it expects (%r)" % (rel, old[:50])
        open(path, "w", encoding="utf-8").write(text.replace(old, new))
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def render(exe, setup, again=True, key=60, pedal=True):
    """The pedal down, the key struck and let go, and at AGAIN struck again (or not): the heard pair."""
    tag = "%d-%d" % (os.getpid(), abs(hash((exe, json.dumps(setup, sort_keys=True), again, key, pedal))) % 10**9)
    heard, script = (os.path.join(BUILD, "pedalstrike-%s.%s" % (tag, x)) for x in ("heard", "txt"))
    lines = [["make", RATE, code(setup, 16)], ["record", "heard", heard]]
    if pedal: lines.append(["midi", 0xB0, 64, 127])
    lines += [["to", 0.1], ["midi", 0x90, key, 100], ["to", 0.3], ["midi", 0x80, key, 0], ["to", AGAIN]]
    if again: lines.append(["midi", 0x90, key, 100])
    lines += [["to", AGAIN + 0.4], ["record", "heard"]]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    x = np.fromfile(heard, dtype=np.float32).reshape(-1, 2)
    for p in (heard, script): os.remove(p)
    return x


def rms(x, a, b): return float(np.sqrt((x[int(a * RATE):int(b * RATE)].astype(float) ** 2).mean()))


def struck(x):
    """(before, after): the 50 ms before the key comes down again and the 100 ms from 20 ms after."""
    return rms(x, AGAIN - 0.05, AGAIN), rms(x, AGAIN + 0.02, AGAIN + 0.12)


# The quietest of the bank struck again (Tidal glass, through its filter and EQ) reads 0.019; a latch 0.0001.
def strikes(before, after): return after > 0.005 and after > 20 * before


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    broken = unfixed()

    # The fixture: a saw, in each mode, and Mono with Retrigger on, which struck nothing either.
    modes = [("Poly", {"midiMode": "poly"}), ("Dyad", {"midiMode": "dyad"}), ("Mono", {"midiMode": "mono"}),
             ("Mono with Retrigger", {"midiMode": "mono", "midiRetrig": True})]
    for name, over in modes:
        before, after = struck(render(exe, dict(SAW, **over)))
        check("%s: a key struck again under the pedal sounds again" % name, strikes(before, after),
              "%.4f before, %.4f after" % (before, after))
        b0, a0 = struck(render(broken, dict(SAW, **over)))
        null("%s: without the fix it is latched, the key struck again silent" % name, not strikes(b0, a0),
             "%.4f before, %.4f after" % (b0, a0))
        # And it is the strike that does it: not struck again, the pedal holds a silence.
        b1, a1 = struck(render(exe, dict(SAW, **over), again=False))
        null("%s: not struck again, nothing sounds" % name, not strikes(b1, a1), "%.4f after" % a1)

    # Held at full by the pedal, struck again it is not doubled: one voice struck again, not a second beside it.
    organ = dict(SAW, midiMode="poly", sus=100, rel=600)
    held = render(exe, organ, again=False)
    again = render(exe, organ)
    level, peak = rms(held, AGAIN - 0.1, AGAIN), float(np.abs(again[int(AGAIN * RATE):]).max())
    check("Poly, a note held at full struck again is no louder than it was (one voice, struck again)",
          peak <= 1.1 * float(np.abs(held[int((AGAIN - 0.1) * RATE):int(AGAIN * RATE)]).max()),
          "peak %.4f after, %.4f before; level %.4f" % (peak, float(np.abs(held[int((AGAIN - 0.1) * RATE):int(AGAIN * RATE)]).max()), level))
    doubled = again.copy(); doubled[int(AGAIN * RATE):] *= 2
    null("and the rule goes red on the same render doubled from the strike",
         not float(np.abs(doubled[int(AGAIN * RATE):]).max()) <= 1.1 * float(np.abs(held[int((AGAIN - 0.1) * RATE):int(AGAIN * RATE)]).max()))

    # Struck again, held by its finger when the pedal lifts, it goes on sounding (pedaltest.py's case, on the core).
    # And without the pedal, let go and struck again, it sounds as it always did.
    b2, a2 = struck(render(exe, dict(SAW, midiMode="poly"), pedal=False))
    check("without the pedal, a key let go and struck again sounds, as it always did", strikes(b2, a2),
          "%.4f before, %.4f after" % (b2, a2))

    # The bank, its envelopes made percussive and the rest as shipped, in its own mode and in Dyad and Mono:
    # a future sound that latches under the pedal fails here. Key 60 is in the upper hand of every split.
    sounds, _ = bank()
    for name, setup in sounds:
        for mode in (None, "dyad", "mono"):
            s = dict(setup, **PERC)
            if mode: s["midiMode"] = mode
            before, after = struck(render(exe, s))
            check("%s%s: a key struck again under the pedal sounds again" % (name, " in " + mode.title() if mode else ""),
                  strikes(before, after), "%.4f before, %.4f after" % (before, after))
    # The bank's check can fail: on the core without the fix the first sound latches in each mode.
    name, setup = sounds[1]
    for mode in (None, "dyad", "mono"):
        s = dict(setup, **PERC)
        if mode: s["midiMode"] = mode
        b3, a3 = struck(render(broken, s))
        null("%s%s, without the fix: latched" % (name, " in " + mode.title() if mode else ""), not strikes(b3, a3),
             "%.4f before, %.4f after" % (b3, a3))
