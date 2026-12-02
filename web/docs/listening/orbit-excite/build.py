"""The Orbit exciter study's two renderers (2 Dec): the core as it is, and a copy that hears excite.h.

    python3 web/docs/listening/orbit-excite/build.py     build both (study.py does it too)

The copy is core/include copied to core/build/orbitexcite/include-proto with
voices.h changed in four places, each an exact replacement whose anchor must
be found once, the file written after every one (CLAUDE.md). Nothing under
core/include is touched. The method is the Plane prototypes' (claude/plane-prototypes,
web/docs/listening/plane-prototypes/build.py).

- the header included beside Orbit's;
- each voice an exciter's state beside its Orbit;
- a voice's birth starts its burst, with the note's velocity and a seed of its own;
- where the voice's pair at its full quarter turn is handed to orbitRing, the
  burst is added to it - to what the modes hear, never to the dry.

With no PROTO_ variable set the hook returns its input untouched, and study.py
holds the copy to the core to the bit.
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "orbitexcite")
INC = os.path.join(BUILD, "include-proto")

PATCHES = {
    "voices.h": [
        ('#include "scope/orbit.h"\n', '#include "scope/orbit.h"\n#include "excite.h"\n'),
        ("  double orbitHz = 0;  // the pitch its ring last rang at, which its tail keeps (OrbitTails)\n",
         "  double orbitHz = 0;  // the pitch its ring last rang at, which its tail keeps (OrbitTails)\n"
         "  excite::State exc;  // the study's burst into the modes, this voice's\n"),
        ("      voice->bendMode = 0;\n",
         "      voice->bendMode = 0;\n"
         "      voice->exc.age = 0; voice->exc.vel = want.velocity; voice->exc.seed = static_cast<std::uint32_t>(voice->born) * 7919u + 13u;\n"),
        ("orbitRing(*c.orbit, voice.orbit, voice.orbitHz, c.rate, Cplx(lateBy(heardQuarter), a));",
         "orbitRing(*c.orbit, voice.orbit, voice.orbitHz, c.rate,\n"
         "              excite::feed(voice.exc, Cplx(lateBy(heardQuarter), a), c.orbit->decayMs, c.rate, heardQuarter, voice.phase, std::fabs(f)));"),
    ],
}

def newest(d):
    return max(os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs)

def patched_include():
    stamp = os.path.join(INC, ".stamp")
    srcs = max(newest(os.path.join(CORE, "include")), os.path.getmtime(__file__), os.path.getmtime(os.path.join(HERE, "excite.h")))
    if os.path.exists(stamp) and os.path.getmtime(stamp) >= srcs: return INC
    shutil.rmtree(INC, ignore_errors=True)
    shutil.copytree(os.path.join(CORE, "include"), INC)
    for name, edits in PATCHES.items():
        path = os.path.join(INC, "scope", name)
        s = open(path).read()
        for old, new in edits:
            assert s.count(old) == 1, (name, s.count(old), old[:70])
            s = s.replace(old, new)
            open(path, "w").write(s)   # after every replacement (CLAUDE.md)
    open(stamp, "w").write("")
    return INC

def build_one(out, include):
    src = os.path.join(CORE, "tests", "tools", "render_cpp.cpp")
    deps = max(os.path.getmtime(src), newest(include), os.path.getmtime(os.path.join(HERE, "excite.h")))
    if not os.path.exists(out) or os.path.getmtime(out) < deps:
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, "-I", HERE, src, "-o", out], check=True)
    return out

def build():
    os.makedirs(BUILD, exist_ok=True)
    stock = build_one(os.path.join(BUILD, "render_stock"), os.path.join(CORE, "include"))
    proto = build_one(os.path.join(BUILD, "render_proto"), patched_include())
    return {"stock": stock, "proto": proto}

if __name__ == "__main__":
    print(build())
