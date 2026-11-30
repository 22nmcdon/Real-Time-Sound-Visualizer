"""The simple Plane study's two renderers (30 Nov): the core as it is, and a copy that hears proto.h.

    python3 web/docs/listening/simple-plane/build.py      build both (study.py does it too)

The copy is core/include copied to core/build/simpleplane/include-proto with
two headers changed, each change an exact replacement whose anchor must be
found once, the file written after every one (CLAUDE.md). Nothing under
core/include is touched.

- bend.h: bendPoint runs proto::typePoint instead whenever the harness asks
  for a type, so the Plane (Chord), each voice (Each note) and Each note's
  level match all hear it; and each BendOversampler keeps a proto::Follow,
  the running size, updated at the base rate on its input before the bend.
- generator.h: Each note's level match, which bends the hand's unbent sum at
  the base rate outside any oversampler, gets a follower of its own a hand.

A render turns the Plane on with Snap 5 in its setup, so the core's own
switches (s.bends, the fade in, the governor's costing) see a bend; the type
asked for replaces what that Snap would have done.
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "simpleplane")
INC = os.path.join(BUILD, "include-proto")

FOLLOW = "fol.update(x, y, proto::config().rate); proto::cur() = &fol;\n"
PATCHES = {
    "bend.h": [
        ('#include "scope/wave.h"\n', '#include "scope/wave.h"\n#include "proto.h"\n'),
        ("inline void bendPoint(const BendSettings& b, double& x, double& y) {\n",
         "inline void bendPoint(const BendSettings& b, double& x, double& y) {\n"
         "  if (proto::on()) { proto::typePoint(x, y); return; }\n"),
        ("  double outX = 0, outY = 0;\n  void reset(int f, const std::vector<double>& taps) {\n    factor = f; n = 32 * f; at = 0; h = &taps;\n",
         "  double outX = 0, outY = 0;\n  proto::Follow fol;  // the study's running size\n"
         "  void reset(int f, const std::vector<double>& taps) {\n    factor = f; n = 32 * f; at = 0; h = &taps; fol = {};\n"),
        ("  void clear() { at = 0; ", "  void clear() { fol = {}; at = 0; "),
        ("  template <class Op> void step(double x, double y, Op&& op) {\n    const auto& c = *h;\n",
         "  template <class Op> void step(double x, double y, Op&& op) {\n    " + FOLLOW + "    const auto& c = *h;\n"),
        ("  template <class Op> void stepLate(double x, double y, Op&& op) {\n",
         "  template <class Op> void stepLate(double x, double y, Op&& op) {\n    " + FOLLOW),
    ],
    "generator.h": [
        ("    bendPoint(eachBend_[k], rx, ry);\n",
         "    eachFol_[k].update(rx, ry, proto::config().rate); proto::cur() = &eachFol_[k];\n"
         "    bendPoint(eachBend_[k], rx, ry);\n"),
        ("  std::array<BendSettings, 2> eachBend_ {};\n",
         "  std::array<BendSettings, 2> eachBend_ {};\n  std::array<proto::Follow, 2> eachFol_ {};  // the study's\n"),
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
