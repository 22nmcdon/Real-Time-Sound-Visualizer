"""The Plane and Space study's two renderers (30 Nov): the core as it is, and a copy that hears proto.h.

    python3 web/docs/listening/plane-space/build.py      build both (study.py does it too)

The copy is core/include copied to core/build/planespace/include-proto with
three headers changed, each change an exact replacement whose anchor must be
found once (CLAUDE.md: an anchor found twice, or not at all, is how an edit is
lost while it looks applied). Nothing under core/include is touched.

- plane.h: the bend's Soft (Plane::op runs proto::bendPoint when Soft is over
  nought, its own arithmetic otherwise); a switch that leaves the bend and the
  matrix out of the plane for Each note; Scale and Shear moved after the bend
  on request; and Space, after the bend and the turn, before the EQ and the
  time modules - where it would sit as a rack module.
- voices.h: Each note. Every voice's drawn pair and heard pair through a
  proto::BendOS of its own, on the plane's current shape, before the sum.
- generator.h: the plane's settings handed to the voices each sample, and the
  harness's question (proto::config) handed to both planes each block.

Each note applies to the poly voices only. In Dyad and Mono the generator
draws its two lanes without the voices' sum, so there is no sum to go before:
the copy leaves the Plane where it is there, and so would the instrument (one
voice, or a dyad's two notes in two channels, are what the Chord mode sees).
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "planespace")
INC = os.path.join(BUILD, "include-proto")

PATCHES = {
    "plane.h": [
        ('#include "scope/wave.h"\n', '#include "scope/wave.h"\n#include "proto.h"\n'),
        ("    return linearOn_ || nonlinearOn_ || timeOn_;\n  }",
         "    return linearOn_ || nonlinearOn_ || timeOn_ || space.on();\n  }"),
        ("    if (s.linear) {\n      const double sheared = x + s.shear * y;",
         "    if (s.linear && !skipBend && !linearAfter) {\n      const double sheared = x + s.shear * y;"),
        ("    if (s.nonlinear || in > 0) {\n", "    if (!skipBend && (s.nonlinear || in > 0)) {\n"),
        ("    if (s.turn != 0) {\n      const double tx = x * s.tc - y * s.ts;",
         "    if (s.linear && !skipBend && linearAfter) {\n      const double sheared = x + s.shear * y;\n"
         "      x = s.sx * sheared; y = s.sy * y;\n    }\n"
         "    if (s.turn != 0) {\n      const double tx = x * s.tc - y * s.ts;"),
        ("    if (T.on) { timeStep(fx_[pair], T, x, y); x = this->x; y = this->y; }\n    this->x = x; this->y = y;\n  }",
         "    if (space.on()) proto::spaceStep(space, spaceSt_[pair], rate_, x, y);\n"
         "    if (T.on) { timeStep(fx_[pair], T, x, y); x = this->x; y = this->y; }\n    this->x = x; this->y = y;\n  }"),
        ("  double x = 0, y = 0;\n\n  // Whether layer B's own plane",
         "  double x = 0, y = 0;\n  // The study's: Soft, Each note's switch, the matrix's place, Space and its state a pair.\n"
         "  bool skipBend = false, linearAfter = false;\n  double soft = 0;\n  proto::SpaceSettings space;\n"
         "  std::array<proto::SpaceState, 2> spaceSt_ {};\n  const Shape& shapeAOf() const { return shapeA_; }\n\n"
         "  // Whether layer B's own plane"),
        ("    const int mirror_ = cur_->mirror, limit_ = cur_->limit;\n",
         "    if (soft > 0) {\n      proto::Bend b;\n      b.mirror = cur_->mirror; b.limit = cur_->limit; b.radius = cur_->radius;\n"
         "      b.twist = cur_->twist; b.snap = cur_->snap; b.soft = soft;\n"
         "      proto::bendPoint(b, x, y);\n      this->x = x; this->y = y;\n      return;\n    }\n"
         "    const int mirror_ = cur_->mirror, limit_ = cur_->limit;\n"),
    ],
    "voices.h": [
        ('#include "scope/noise.h"\n', '#include "scope/noise.h"\n#include "proto.h"\n'),
        ("  Crush cr;\n  VcfState vcf;\n  /* Painting", "  Crush cr;\n  VcfState vcf;\n  proto::BendOS pbDrawn, pbHeard;  // the study's Each note\n  /* Painting"),
        ("  std::array<double, 2> heard {};\n",
         "  std::array<double, 2> heard {};\n  const proto::Bend* each = nullptr;  // the study's Each note: the bend a voice\n  int eachFactor = 2;\n"),
        ("      voice->born = ++c.births;\n", "      voice->born = ++c.births;\n      voice->pbDrawn.clear(); voice->pbHeard.clear();\n"),
        ("        c.heard[0] += lateBy(width * heardQuarter);\n        c.heard[1] += a;\n",
         "        double hx = lateBy(width * heardQuarter), hy = a;\n"
         "        if (c.each) eachStep(*c.each, voice.pbHeard, c, hx, hy);\n"
         "        c.heard[0] += hx; c.heard[1] += hy;\n"),
        ("    c.mix[0] += left * g[0]; c.mix[1] += a * g[1];\n",
         "    double dx = left * g[0], dy = a * g[1];\n    if (c.each) eachStep(*c.each, voice.pbDrawn, c, dx, dy);\n"
         "    c.mix[0] += dx; c.mix[1] += dy;\n"),
        ("inline void sound(std::vector<Voice>& voices,",
         "// The study's Each note: a voice's pair through the plane's matrix and bend, in the plane's order.\n"
         "inline void eachStep(const proto::Bend& b, proto::BendOS& os, const VoiceContext& c, double& x, double& y) {\n"
         "  if (!b.linearAfter) proto::linearPoint(b, x, y);\n"
         "  if (b.nonlinear()) { os.setFactor(c.eachFactor); os.step(b, c.eachFactor == 4 ? c.taps4 : c.taps2, x, y); }\n"
         "  if (b.linearAfter) proto::linearPoint(b, x, y);\n}\n\n"
         "inline void sound(std::vector<Voice>& voices,"),
    ],
    "generator.h": [
        ("    plane_.setSwitchStep(switchStep, switchPrime);\n    const bool planeOn = plane_.setup(",
         "    {\n      const auto& pc = proto::config();\n      for (Plane* p : { &plane_, &planeH_ }) {\n"
         "        p->soft = pc.soft; p->skipBend = pc.each && poly; p->linearAfter = pc.linearAfter; p->space = pc.space;\n      }\n    }\n"
         "    plane_.setSwitchStep(switchStep, switchPrime);\n    const bool planeOn = plane_.setup("),
        ("      const double width = widthNow_;\n\n      if (poly) {\n",
         "      const double width = widthNow_;\n\n"
         "      ctx_.each = nullptr;\n"
         "      if (poly && proto::config().each) {\n        const auto& sh = plane_.shapeAOf();\n"
         "        eachBend_.mirror = sh.mirror; eachBend_.limit = sh.limit; eachBend_.radius = sh.radius; eachBend_.twist = sh.twist;\n"
         "        eachBend_.snap = sh.snap; eachBend_.soft = proto::config().soft; eachBend_.linear = sh.linear;\n"
         "        eachBend_.linearAfter = proto::config().linearAfter; eachBend_.sx = sh.sx; eachBend_.sy = sh.sy; eachBend_.shear = sh.shear;\n"
         "        if (sh.nonlinear || sh.linear) { ctx_.each = &eachBend_; ctx_.eachFactor = plane_.factor(); }\n      }\n"
         "      if (poly) {\n"),
        ("  Plane planeH_;  // what is heard", "  proto::Bend eachBend_;  // the study's Each note\n  Plane planeH_;  // what is heard"),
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
    # the mono-safe Turn and Spin as recommended (proto.h's PROTO_SAFE_SWING); otherwise the same
    swing = build_one(os.path.join(BUILD, "render_swing"), patched_include(), ("-DPROTO_SAFE_SWING",))
    return {"stock": stock, "proto": proto, "swing": swing}

if __name__ == "__main__":
    print(build())
