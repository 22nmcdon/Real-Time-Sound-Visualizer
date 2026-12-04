"""Round 4's rig (4 Dec): the built core, and a copy of it whose Scan String law reads its constants from
the environment, so the law can be tried and placed without rebuilding the instrument each time.

    SL_<field>=value   any of ScanStringLaw's numbers (SL_leg, SL_dampTo, SL_paceSlow, ...)
    SL_place=a,b,...   the 21 places of the knob along the path

The copy is core/include with one function changed (scanStringLaw); with nothing in the environment it is
the core to the bit. Built here: render_law (render_cpp.cpp) and openloop4 (openloop4.cpp).
"""
import os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import build as B

INC = os.path.join(B.BUILD, "include-law")
FIELDS = ["dampLeg", "pullFrom", "paceSlow", "paceFast", "wanderAt", "wanderRef", "wanderSlope", "springsFrom", "springsTo",
          "dampFrom", "dampTo", "leg", "calmHz", "spread", "wanderTau"]

def law_include():
    stamp = os.path.join(INC, ".stamp")
    srcs = max(B.newest(os.path.join(B.CORE, "include")), os.path.getmtime(__file__))
    if os.path.exists(stamp) and os.path.getmtime(stamp) >= srcs: return INC
    shutil.rmtree(INC, ignore_errors=True)
    shutil.copytree(os.path.join(B.CORE, "include"), INC)
    path = os.path.join(INC, "scope", "scanstring.h")
    s = open(path).read()
    old = "inline const ScanStringLaw& scanStringLaw() {\n  static const ScanStringLaw law;\n  return law;\n}"
    assert s.count(old) == 1
    body = "".join('    if (const char* v = std::getenv("SL_%s")) k.%s = std::atof(v);\n' % (f, f) for f in FIELDS)
    new = ("inline const ScanStringLaw& scanStringLaw() {\n  static const ScanStringLaw law = [] {\n    ScanStringLaw k;\n" + body +
           '    if (const char* v = std::getenv("SL_place")) { char* end = nullptr; std::size_t i = 0;\n'
           '      for (const char* p = v; i < 21 && *p; p = (*end == \',\') ? end + 1 : end) { k.place[i++] = std::strtod(p, &end); if (end == p) break; } }\n'
           "    return k;\n  }();\n  return law;\n}")
    s = s.replace(old, new).replace("#include <cstddef>\n", "#include <cstddef>\n#include <cstdlib>\n")
    open(path, "w").write(s)
    open(stamp, "w").write("")
    return INC

def build():
    inc = law_include()
    out = {}
    for name, src in (("render_law", os.path.join(B.CORE, "tests", "tools", "render_cpp.cpp")), ("openloop4", os.path.join(HERE, "openloop4.cpp"))):
        exe = os.path.join(B.BUILD, name)
        deps = max(os.path.getmtime(src), B.newest(inc))
        if not os.path.exists(exe) or os.path.getmtime(exe) < deps:
            subprocess.run(["g++", "-std=c++17", "-O2", "-I", inc, src, "-o", exe], check=True)
        out[name] = exe
    return out

if __name__ == "__main__":
    print(build())
