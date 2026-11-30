"""The Plane prototypes' two renderers (30 Nov): the core as it is, and a copy that hears proto.h.

    python3 web/docs/listening/plane-prototypes/build.py      build both (study.py does it too)

The copy is core/include copied to core/build/planeproto/include-proto with
three headers changed, each change an exact replacement whose anchor must be
found once, the file written after every one (CLAUDE.md: an anchor found
twice, or not at all, is how an edit is lost while it looks applied). Nothing
under core/include is touched. The method is the Plane and Space study's
(claude/plane-space-study, web/docs/listening/plane-space/build.py).

- voices.h: each Poly voice's heard pair through the type (proto::typeStep)
  before the sum, as Each note bends it, at the voice's own pitch; its state
  a member of the voice, made new at its birth.
- generator.h: a hand with a type on each voice draws its heard mix, as Each
  note does, so Scan reads what is heard; the clock a sweep reads; and the
  note the Plane's place hears in Mono and Dyad.
- plane.h: at the Plane's place, after its own stages and before the time
  modules, the type on the sum (Mono and Dyad, or where asked) and then the
  rack candidates, Afterglow or Drift, where a rack module would sit.

With no PROTO_ variable set every hook is idle, and study.py holds the copy
to the core to the bit.
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "planeproto")
INC = os.path.join(BUILD, "include-proto")

PATCHES = {
    "voices.h": [
        ('#include "scope/noise.h"\n', '#include "scope/noise.h"\n#include "proto.h"\n'),
        ("  int bendMode = 0;\n", "  int bendMode = 0;\n  proto::TypeState pts;  // the prototypes' type, this voice's\n"),
        ("    voice->bendMode = 0;\n", "    voice->bendMode = 0;\n      voice->pts = proto::TypeState();\n"),
        ("        double hx = lateBy(width * heardQuarter), hy = a;\n",
         "        double hx = lateBy(width * heardQuarter), hy = a;\n"
         "        if (proto::perVoice()) proto::typeStep(voice.pts, std::fabs(f), c.rate, hx, hy);\n"),
    ],
    "generator.h": [
        ("    const bool drawA = drawnToo || eachLiveA, drawB = drawnToo || eachLiveB;\n",
         "    const bool drawA = drawnToo || eachLiveA || (poly && proto::perVoice()), drawB = drawnToo || eachLiveB || (poly && proto::perVoice());\n"),
        ("    const bool mixing = heard || drawnToo || eachLiveA || eachLiveB;\n",
         "    const bool mixing = heard || drawnToo || eachLiveA || eachLiveB || (poly && proto::perVoice());\n"),
        ("      if (mixing || asDrawnL) outputStep(outGlide);\n",
         "      proto::now() += 1.0 / rate_; proto::sumPoly() = poly;\n      if (mixing || asDrawnL) outputStep(outGlide);\n"),
        ("        lastHz_ = hz;\n", "        lastHz_ = hz;\n        proto::sumHz() = hz;\n"),
    ],
    "plane.h": [
        ('#include "scope/wave.h"\n', '#include "scope/wave.h"\n#include "proto.h"\n'),
        ("    return linearOn_ || nonlinearOn_ || timeOn_;\n  }",
         "    return linearOn_ || nonlinearOn_ || timeOn_ || proto::sumActive();\n  }"),
        ("    if (T.on) { timeStep(fx_[pair], T, x, y); x = this->x; y = this->y; }\n    this->x = x; this->y = y;\n  }",
         "    if (proto::sumActive()) proto::sumStep(pst_[pair], rate_, x, y);\n"
         "    if (T.on) { timeStep(fx_[pair], T, x, y); x = this->x; y = this->y; }\n    this->x = x; this->y = y;\n  }"),
        ("          const double fb = std::fmax(0.0, std::fmin(0.9, t.delayFeedback));\n",
         "          proto::delayShift(&fx, echoL, echoR, rate_);\n"
         "          const double fb = proto::delayFade(std::fmax(0.0, std::fmin(0.9, t.delayFeedback)), &fx, echoL, echoR, fx.dNow, rate_);\n"),
        ("  double x = 0, y = 0;\n\n  // Whether layer B's own plane",
         "  double x = 0, y = 0;\n  std::array<proto::SumState, 2> pst_ {};  // the prototypes' type on the sum and rack module, a pair's\n\n"
         "  // Whether layer B's own plane"),
    ],
}

def newest(d):
    return max(os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs)

def patched_include():
    stamp = os.path.join(INC, ".stamp")
    srcs = max(newest(os.path.join(CORE, "include")), os.path.getmtime(__file__), os.path.getmtime(os.path.join(HERE, "proto.h")))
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

def build_one(out, include, extra=()):
    src = os.path.join(CORE, "tests", "tools", "render_cpp.cpp")
    deps = max(os.path.getmtime(src), newest(include), os.path.getmtime(os.path.join(HERE, "proto.h")))
    if not os.path.exists(out) or os.path.getmtime(out) < deps:
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, "-I", HERE, *extra, src, "-o", out], check=True)
    return out

def build():
    os.makedirs(BUILD, exist_ok=True)
    stock = build_one(os.path.join(BUILD, "render_stock"), os.path.join(CORE, "include"))
    proto = build_one(os.path.join(BUILD, "render_proto"), patched_include())
    return {"stock": stock, "proto": proto}

if __name__ == "__main__":
    print(build())
