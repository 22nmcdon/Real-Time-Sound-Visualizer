"""The loop study's two renderers (2 Dec): the core as it is, and a copy that hears proto.h.

    python3 web/docs/listening/loop-study/build.py     build both (study.py does it too)

The copy is core/include copied to core/build/loopstudy/include-proto with
five headers changed, each an exact replacement whose anchor must be found
once, the file written after every one (CLAUDE.md). Nothing under core/include
is touched. The method is the Plane prototypes' and the Orbit exciter study's
(claude/plane-prototypes, claude/orbit-excite-study).

- plane.h: the twist slot's push (the Picture's Memory, kStageBundles) handed
  to proto::memTwist, which keeps it or diverts it; the twist stage not run
  for it while diverted; the type's own amount nudged by it in shapeSet; and
  at the Plane's place on a pair, proto::sumStep (Memory's swing, Beam and
  Gravity on the sum).
- picture.h: the phosphor's fade through proto::kineticFade while Kinetics is on.
- scan.h: each layer's reading through proto::stringed before its table is made.
- voices.h and generator.h: Beam and Gravity on each Poly voice's heard pair,
  which the screen then draws, as Each note does.

With no PROTO_ variable set every hook is idle, and study.py holds the copy
to the core to the bit.
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "loopstudy")
INC = os.path.join(BUILD, "include-proto")

TWIST_A = "    shapeA_.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (shapeA_.type == kPlaneCustom ? t.planeTwist : 0) + a.twist * kPi));\n"
PATCHES = {
    "plane.h": [
        ('#include "scope/spin.h"\n', '#include "scope/spin.h"\n#include "proto.h"\n'),
        (TWIST_A, "    protoT_ += dt;\n    proto::memTwist(1, a.twist);\n" + TWIST_A.replace("a.twist * kPi", "proto::memTwist(0, a.twist) * kPi")),
        ("(shapeB_.type == kPlaneCustom ? b->planeTwist : 0) + pb.twist * kPi));",
         "(shapeB_.type == kPlaneCustom ? b->planeTwist : 0) + proto::memTwist(1, pb.twist) * kPi));"),
        ("shapeSet(shapeA_, t, routed.twist, 0, polyA);", "shapeSet(shapeA_, t, routed.twist && !proto::memDiverted(), 0, polyA);"),
        ("shapeSet(shapeB_, *b, routed.twist, turnB, polyB);", "shapeSet(shapeB_, *b, routed.twist && !proto::memDiverted(), turnB, polyB);"),
        ("    return linearOn_ || nonlinearOn_ || timeOn_ || spinOn_ || orbitOn_;\n",
         "    return linearOn_ || nonlinearOn_ || timeOn_ || spinOn_ || orbitOn_ || proto::sumActive() || (routed.twist && proto::memDiverted());\n"),
        ("        case kRackPlane: planeStep(pair, s, x, y); break;",
         "        case kRackPlane: planeStep(pair, s, x, y); if (proto::sumActive()) proto::sumStep(pst_[pair], pair, protoT_, rate_, x, y); break;"),
        ("  double x = 0, y = 0;\n\n  // Whether layer B's own rack",
         "  double x = 0, y = 0;\n  std::array<proto::SumState, 2> pst_ {};  // the loop study's, a pair's\n  double protoT_ = 0;\n\n  // Whether layer B's own rack"),
        ("    s.spin.glide = spinGlide(rate_);\n",
         "    s.spin.glide = spinGlide(rate_);\n    const int protoPair = &s == &shapeB_ ? 1 : 0;\n"
         "    if (s.spins) s.spin.ratio = std::fmax(-4.0, std::fmin(4.0, s.spin.ratio + 0.25 * proto::typePush(protoPair)));\n"),
        ("    s.orbit = orbitFrom(t.orbitRing, t.orbitColour);",
         "    s.orbit = orbitFrom(t.orbitRing + (s.orbits ? 0.4 * proto::typePush(protoPair) : 0), t.orbitColour);"),
        ("    s.snap = (custom || crush) && t.planeSnap > 0 ? 2 / std::pow(2.0, t.planeSnap) : 0;",
         "    s.snap = (custom || crush) && t.planeSnap > 0 ? 2 / std::pow(2.0, t.planeSnap - (crush ? 3 * proto::typePush(protoPair) : 0)) : 0;"),
    ],
    "picture.h": [
        ('#include "scope/wave.h"  // jsHypot, as V8 computes it\n', '#include "scope/wave.h"  // jsHypot, as V8 computes it\n#include "proto.h"\n'),
        ("    for (auto& c : grid_) c = static_cast<float>(c * keep);",
         "    if (proto::kinetics() > 0) proto::kineticFade(grid_.data(), grid_.size(), keep);\n    else for (auto& c : grid_) c = static_cast<float>(c * keep);"),
    ],
    "scan.h": [
        ("if (into && scanTables(*points, *into)) core.setScanTable(into, layer);",
         "if (into && scanTables(proto::stringed(l, *points, elapsedMs), *into)) core.setScanTable(into, layer);"),
    ],
    "voices.h": [
        ('#include "scope/wave.h"\n', '#include "scope/wave.h"\n#include "proto.h"\n'),
        ("  int bendMode = 0;\n", "  int bendMode = 0;\n  proto::FxState pfx;  // the loop study's Beam or Gravity, this voice's\n"),
        ("      voice->bendMode = 0;\n", "      voice->bendMode = 0;\n      voice->pfx = proto::FxState();\n"),
        ("        double hx = lateBy(width * heardQuarter), hy = a;\n",
         "        double hx = lateBy(width * heardQuarter), hy = a;\n        if (proto::perVoice()) proto::voiceStep(voice.pfx, c.rate, hx, hy);\n"),
    ],
    "generator.h": [
        ("    const bool drawA = drawnToo || eachLiveA || spinLiveA || orbitLiveA, drawB = drawnToo || eachLiveB || spinLiveB || orbitLiveB;\n",
         "    const bool drawA = drawnToo || eachLiveA || spinLiveA || orbitLiveA || (poly && proto::perVoice()),"
         " drawB = drawnToo || eachLiveB || spinLiveB || orbitLiveB || (layered && proto::perVoice());\n"),
        ("    const bool mixing = heard || drawnToo || eachLiveA || eachLiveB || spinLiveA || spinLiveB || orbitLiveA || orbitLiveB;\n",
         "    const bool mixing = heard || drawnToo || eachLiveA || eachLiveB || spinLiveA || spinLiveB || orbitLiveA || orbitLiveB || (poly && proto::perVoice());\n"),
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

def build_one(out, include):
    src = os.path.join(CORE, "tests", "tools", "render_cpp.cpp")
    deps = max(os.path.getmtime(src), newest(include), os.path.getmtime(os.path.join(HERE, "proto.h")))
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
