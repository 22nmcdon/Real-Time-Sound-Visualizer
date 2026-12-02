"""A pasted code or an old plugin project must never crash the host (2 Dec).
An old setup's LFO depth that does not read as a number (`l0a: "abc"` beside
an old destination, `l0d: "freq"`) was pushed as a NaN routing depth, and a
NaN that reached the output limiter was made into an array index there
(limiter.h's shapeBy), which read anywhere in memory: the instrument crashed.
A non-numeric LFO rate routed onto the frequency crashed the same way. Now
the old routing with no readable depth is dropped, as Matrix::decode drops a
routing whose depth is not a number, and a NaN sample shapes to silence. What
is checked, each with its null:

- Each crash plays: the bad depth, and the bad rate routed on the frequency
  and on the amplitude, render to the end with every sample finite. The null:
  a core with both fixes taken out crashes on the first of them.
- The bad depth is dropped, not read as something: it plays the plain setup
  to the bit. The null: the same destination at a depth that reads (50) is
  heard.
- Nothing that played changes: a bad rate routed onto the echo, which played
  with the echo pushed to full (the clamp swallows the NaN), plays as before;
  and every finite sample through the limiter is shaped as before, which the
  core's limiter recordings and the render proof hold.

The bad rate's own meaning - read as its default, or nought - is left as it
was on purpose: that would change the echo case's sound, which is the
owner's to decide.
"""
import base64, hashlib, json, os, shutil, subprocess

import numpy as np

from pieces.kit import BUILD, CORE, INCLUDE

RATE = 48000


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 16}, **setup)).encode()).decode().rstrip("=")


def play(exe, setup):
    """(exit code, the heard pair as floats or None)."""
    stem = os.path.join(BUILD, "badvalues-" + hashlib.md5(json.dumps(setup, sort_keys=True).encode()).hexdigest()[:10])
    lines = [["make", RATE, code(setup)], ["record", "heard", stem + ".h"], ["midi", 0x90, 57, 100], ["to", 0.5], ["record", "heard"]]
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    r = subprocess.run([exe, stem + ".s"], capture_output=True)
    if r.returncode != 0: return r.returncode, None
    return 0, np.fromfile(stem + ".h", dtype=np.float32)


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    crashes = {"depth abc on freq": {"l0d": "freq", "l0a": "abc"}, "rate abc, freq routed": {"mod": "lfo1>gen.freq@0.5", "l0r": "abc"},
               "rate abc, amp routed": {"mod": "lfo1>gen.amp@0.5", "l0r": "abc"}}
    got = {k: play(exe, s) for k, s in crashes.items()}
    check("each value that crashed the instrument now plays to the end, every sample finite",
          all(rc == 0 and x is not None and len(x) > 1000 and np.isfinite(x).all() for rc, x in got.values()),
          repr({k: rc for k, (rc, _) in got.items()}))
    root = os.path.join(BUILD, "badvalues-unfixed")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for header, old, new in (("limiter.h", "  if (x != x) return 0.0f;\n", ""),
                             ("restore.h", "if (name == word && std::isfinite(depth))", "if (name == word)")):
        path = os.path.join(root, "include", "scope", header)
        text = open(path).read()
        assert text.count(old) == 1, old
        open(path, "w").write(text.replace(old, new))
    unfixed = os.path.join(root, "render_cpp")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(CORE, "tests", "tools", "render_cpp.cpp"), "-o", unfixed], check=True)
    rc, _ = play(unfixed, crashes["depth abc on freq"])
    null("a core with both fixes taken out crashes on the bad depth", rc != 0, "exit %d" % rc)
    plain = play(exe, {})[1]
    check("the bad depth's routing is dropped: it plays the plain setup to the bit",
          np.array_equal(got["depth abc on freq"][1], plain))
    null("the same destination at a depth that reads is heard", not np.array_equal(play(exe, {"l0d": "freq", "l0a": 50})[1], plain))
    # The heard pair's hash as the core at 8c1e942 made it, the same script: a bad rate on the echo, which played.
    echo = play(exe, {"mod": "lfo1>gen.echo@0.5", "l0r": "abc", "delayMix": 30})[1]
    check("a bad rate routed onto the echo, which played, plays as the core at 8c1e942 played it",
          echo is not None and hashlib.sha1(echo.tobytes()).hexdigest().startswith("b7ee2dc7ea"))
    null("and that sound is not the plain one (the hash can see the echo)",
         not hashlib.sha1(plain.tobytes()).hexdigest().startswith("b7ee2dc7ea"))
