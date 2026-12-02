"""A patched copy of core/include under core/build/tfstart/include-patch, for diagnosis only: every hook is
read from the environment and idle without it, and nothing under core/include is touched. Exact anchors,
each found once, the file written after every replacement (CLAUDE.md)."""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
INC = os.path.join(B.BUILD, "include-patch")
PATCHES = {
  "scan.h": [
    ("#include <vector>\n\n#include \"scope/picture.h\"", "#include <vector>\n#include <cstdlib>\n\n#include \"scope/picture.h\""),
    ("  const double k = 1 - std::exp(-jsMax(0.0, dt) / kScanFollow);",
     "  static const double follow = std::getenv(\"PATCH_FOLLOW\") ? std::atof(std::getenv(\"PATCH_FOLLOW\")) : kScanFollow;\n"
     "  const double k = 1 - std::exp(-jsMax(0.0, dt) / follow);"),
    ("  if (!path) return g;\n  static const double follow",
     "  if (!path) return g;\n"
     "  static const double snap = std::getenv(\"PATCH_SNAP\") ? std::atof(std::getenv(\"PATCH_SNAP\")) : 0;\n"
     "  if (snap > 0) {\n"
     "    const double moved = std::hypot(g->cx - path->cx, g->cy - path->cy) / jsMax(g->r, 1e-9);\n"
     "    const double grown = std::fabs(std::log(jsMax(g->r, 1e-9) / jsMax(path->r, 1e-9)));\n"
     "    if (moved > snap || grown > std::log(1 + snap)) return g;\n"
     "  }\n  static const double follow"),
  ],
}
def patched():
    shutil.rmtree(INC, ignore_errors=True)
    shutil.copytree(os.path.join(B.CORE, "include"), INC)
    for name, edits in PATCHES.items():
        p = os.path.join(INC, "scope", name); s = open(p).read()
        for old, new in edits:
            assert s.count(old) == 1, (name, s.count(old), old[:60])
            s = s.replace(old, new); open(p, "w").write(s)
    return B.build_one(os.path.join(B.BUILD, "render_patch"), INC)
if __name__ == "__main__": print(patched())
