"""A pasted code or an old plugin project must never crash the host (2 Dec).
Two faults, both older than the free rack (the core at 8c1e942 crashed on
each), and one shape: a value that is not a finite number became an array
index. An old setup's LFO depth that does not read as a number (`l0a: "abc"`
beside an old destination, `l0d: "freq"`) was pushed as a NaN routing depth;
an LFO rate that is not one (`l0r`: text, an object, an infinity) made every
LFO sample NaN; and a NaN that reached the output limiter was an index into
its waveshaper (limiter.h's shapeBy). An extreme Persistence (1e308) under
Scan put a NaN on Scan's path, an index into the screen's grid (scan.h's
scanBilinear). Now the old routing with no readable depth is dropped, as
Matrix::decode drops a routing whose depth is not a number; a bad rate reads
as its default, as a shape that is not one reads as a sine (the owner's,
2 Dec); and neither the limiter nor Scan indexes by a NaN - a NaN sample
shapes to silence, a NaN coordinate reads as outside the grid. Every field a
setup has was tried with "abc", {}, "Infinity", "-Infinity" and 1e308 for
anything non-finite heard or drawn; these were all. Each with its null:

- Each crash plays: the bad depth on the frequency, a bad rate routed onto
  the frequency and the amplitude, and the extreme Persistence under Scan,
  render to the end with every sample finite. The null: a core with the fixes
  taken out crashes on the bad depth and on the Persistence.
- The bad depth is dropped, not read as something: it plays the plain setup
  to the bit. The null: the same destination at a depth that reads is heard.
- A bad rate is the default rate, to the bit, whatever made it bad (text, an
  object, an infinity), on the echo as on the frequency. The null: the echo
  as the NaN reading played it (its hash at 8c1e942), which is not that.
- Nothing finite moves: the limiter's and Scan's arithmetic for a finite
  value is as it was, which the core's recordings and the render proof hold.
"""
import base64, hashlib, json, os, shutil, subprocess

import numpy as np

from pieces.kit import BUILD, CORE, INCLUDE

RATE = 48000
SCANNED = {"midiMode": "poly", "pictureAmount": 80, "oscScan": 60, "display": "xy", "persistence": 1e308,
           "mod": "lfo1>gen.freq@0.3;lfo1>view.rotate@0.5"}


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 16}, **setup)).encode()).decode().rstrip("=")


def play(exe, setup, seconds=0.5):
    """(exit code, the heard pair as floats or None)."""
    stem = os.path.join(BUILD, "badvalues-" + hashlib.md5((exe + json.dumps(setup, sort_keys=True)).encode()).hexdigest()[:10])
    lines = [["make", RATE, code(setup)], ["record", "heard", stem + ".h"], ["midi", 0x90, 57, 100], ["to", seconds], ["record", "heard"]]
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    r = subprocess.run([exe, stem + ".s"], capture_output=True)
    if r.returncode != 0: return r.returncode, None
    return 0, np.fromfile(stem + ".h", dtype=np.float32)


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    crashes = {"depth abc on freq": {"l0d": "freq", "l0a": "abc"}, "rate abc, freq routed": {"mod": "lfo1>gen.freq@0.5", "l0r": "abc"},
               "rate abc, amp routed": {"mod": "lfo1>gen.amp@0.5", "l0r": "abc"}, "Persistence 1e308 under Scan": SCANNED}
    got = {k: play(exe, s, 1.0 if k.startswith("Persistence") else 0.5) for k, s in crashes.items()}
    check("each value that crashed the instrument now plays to the end, every sample finite",
          all(rc == 0 and x is not None and len(x) > 1000 and np.isfinite(x).all() for rc, x in got.values()),
          repr({k: rc for k, (rc, _) in got.items()}))
    root = os.path.join(BUILD, "badvalues-unfixed")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    for header, old, new in (("limiter.h", "  if (x != x) return 0.0f;\n", ""),
                             ("restore.h", "if (name == word && std::isfinite(depth))", "if (name == word)"),
                             ("scan.h", "return cx >= 0 && cy >= 0 && cx < n && cy < n ? g[static_cast<int>(cy) * n + static_cast<int>(cx)] : 0.0;",
                              "return cx < 0 || cy < 0 || cx >= n || cy >= n ? 0.0 : g[static_cast<int>(cy) * n + static_cast<int>(cx)];")):
        path = os.path.join(root, "include", "scope", header)
        text = open(path).read()
        assert text.count(old) == 1, old
        open(path, "w").write(text.replace(old, new))
    unfixed = os.path.join(root, "render_cpp")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(CORE, "tests", "tools", "render_cpp.cpp"), "-o", unfixed], check=True)
    rc1, _ = play(unfixed, crashes["depth abc on freq"])
    rc2, _ = play(unfixed, SCANNED, 1.0)
    null("a core with the fixes taken out crashes on the bad depth and on the Persistence", rc1 != 0 and rc2 != 0, "exit %d, %d" % (rc1, rc2))
    plain = play(exe, {})[1]
    check("the bad depth's routing is dropped: it plays the plain setup to the bit",
          np.array_equal(got["depth abc on freq"][1], plain))
    null("the same destination at a depth that reads is heard", not np.array_equal(play(exe, {"l0d": "freq", "l0a": 50})[1], plain))
    # A bad rate is the default rate, on each destination and whatever made it bad.
    same = []
    for dest in ("gen.freq", "gen.echo"):
        extra = {"delayMix": 30} if dest == "gen.echo" else {}
        default = play(exe, dict({"mod": "lfo1>%s@0.5" % dest}, **extra))[1]
        for bad in ("abc", {}, "Infinity", "-Infinity"):
            same.append((dest, bad, np.array_equal(play(exe, dict({"mod": "lfo1>%s@0.5" % dest, "l0r": bad}, **extra))[1], default)))
    check("a rate that is not a finite number - text, an object, either infinity - plays the default rate to the bit, on the "
          "frequency and on the echo", all(ok for _, _, ok in same), repr([s for s in same if not s[2]]))
    echo = play(exe, {"mod": "lfo1>gen.echo@0.5", "l0r": "abc", "delayMix": 30})[1]
    null("the echo as the NaN reading played it, its hash at 8c1e942, is not the default's",
         not hashlib.sha1(echo.tobytes()).hexdigest().startswith("b7ee2dc7ea"))
