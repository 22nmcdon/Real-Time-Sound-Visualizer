"""Round 2's renderer (2 Dec): a third copy of the core, hearing excite2.h.

    python3 web/docs/listening/orbit-excite/build2.py

build.py's method and its two renderers, untouched; this adds a copy of
core/include at core/build/orbitexcite/include-proto2 with voices.h changed
in five places, each an exact replacement whose anchor must be found once,
the file written after every one (CLAUDE.md):

- excite2.h included beside Orbit;
- each voice an exciter's state beside its Orbit;
- a voice's birth starts its burst, with the note's velocity and a seed;
- the voice's level and amp envelope kept by name (`excAmp`) as it is
  multiplied in, in the same order, so the product is the same to the bit;
- the burst added to what the modes hear, and the voice trimmed by
  excite2::trimBy after Orbit's own trim, only while the exciter is on.

With no PROTO2_ variable set the copy is the core to the bit (study2.py holds it).
"""
import os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B

INC2 = os.path.join(B.BUILD, "include-proto2")
ORBIT_OLD = ("          const Cplx ring = orbitRing(*c.orbit, voice.orbit, voice.orbitHz, c.rate, Cplx(lateBy(heardQuarter), a));\n"
             "          const double dry = 1 - c.orbitW * (1 - voice.orbit.trim);\n"
             "          hx = dry * hx + c.orbitW * ring.real(); hy = dry * hy + c.orbitW * ring.imag();\n")
ORBIT_NEW = ("          const Cplx ring = orbitRing(*c.orbit, voice.orbit, voice.orbitHz, c.rate,\n"
             "              excite2::feed(voice.exc2, Cplx(lateBy(heardQuarter), a), c.orbit->decayMs, c.rate, heardQuarter, voice.phase, std::fabs(f), excAmp));\n"
             "          const double dry = 1 - c.orbitW * (1 - voice.orbit.trim);\n"
             "          hx = dry * hx + c.orbitW * ring.real(); hy = dry * hy + c.orbitW * ring.imag();\n"
             "          if (excite2::on()) { const double tb = excite2::trimBy(voice.orbit.amount, voice.orbit.trimK); hx *= tb; hy *= tb; }\n")
PATCHES = [
    ('#include "scope/orbit.h"\n', '#include "scope/orbit.h"\n#include "excite2.h"\n'),
    ("  double orbitHz = 0;  // the pitch its ring last rang at, which its tail keeps (OrbitTails)\n",
     "  double orbitHz = 0;  // the pitch its ring last rang at, which its tail keeps (OrbitTails)\n"
     "  excite2::State exc2;  // round 2's burst into the modes, this voice's\n"),
    ("      voice->bendMode = 0;\n",
     "      voice->bendMode = 0;\n"
     "      voice->exc2 = excite2::State(); voice->exc2.age = 0; voice->exc2.vel = want.velocity; voice->exc2.seed = static_cast<std::uint32_t>(voice->born) * 7919u + 13u;\n"),
    ("    double a = vx.level * duck * voice.env.step() * w;\n",
     "    const double excAmp = vx.level * duck * voice.env.step();\n    double a = excAmp * w;\n"),
    (ORBIT_OLD, ORBIT_NEW),
]

def patched_include():
    stamp = os.path.join(INC2, ".stamp")
    srcs = max(B.newest(os.path.join(B.CORE, "include")), os.path.getmtime(__file__), os.path.getmtime(os.path.join(HERE, "excite2.h")))
    if os.path.exists(stamp) and os.path.getmtime(stamp) >= srcs: return INC2
    shutil.rmtree(INC2, ignore_errors=True)
    shutil.copytree(os.path.join(B.CORE, "include"), INC2)
    path = os.path.join(INC2, "scope", "voices.h")
    s = open(path).read()
    for old, new in PATCHES:
        assert s.count(old) == 1, (s.count(old), old[:70])
        s = s.replace(old, new)
        open(path, "w").write(s)   # after every replacement (CLAUDE.md)
    open(stamp, "w").write("")
    return INC2

def build():
    r = B.build()
    inc = patched_include()
    out = os.path.join(B.BUILD, "render_proto2")
    src = os.path.join(B.CORE, "tests", "tools", "render_cpp.cpp")
    deps = max(os.path.getmtime(src), B.newest(inc), os.path.getmtime(os.path.join(HERE, "excite2.h")))
    if not os.path.exists(out) or os.path.getmtime(out) < deps:
        import subprocess
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", inc, "-I", HERE, src, "-o", out], check=True)
    r["proto2"] = out
    return r

if __name__ == "__main__":
    print(build())
