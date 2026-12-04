"""Scan String's design study (3 Dec): the core as it is, and a copy that hears sstring.h.

    python3 web/docs/listening/scan-string/build.py

The copy is core/include copied to core/build/scanstring/include-proto with one
line of scan.h changed - each layer's reading handed to sstring::stringed
before its table is made, where the loop study's prototype put it
(claude/loop-study, web/docs/listening/loop-study/build.py). Nothing under
core/include is touched; with SS_S unset or nought the copy is the core to the
bit (study.py's `at_rest`).
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "scanstring")
INC = os.path.join(BUILD, "include-proto")

PATCHES = {
    "scan.h": [
        ('#include "scope/wave.h"\n', '#include "scope/wave.h"\n#include "sstring.h"\n'),
        # Since the build (4 Dec) scanTables takes the core's own string too; at its nought it is not run.
        ("if (into && scanTables(*points, *into, string)) core.setScanTable(into, layer);",
         "if (into && scanTables(sstring::stringed(l, *points, elapsedMs), *into, string)) core.setScanTable(into, layer);"),
    ],
    # Round 2's (b) swings on a note: each note-on is counted for it. Counting changes no sound.
    "keyboard.h": [
        ("  void noteOn(int note, double velocity) {\n    if (velocity == 0) { noteOff(note); return; }\n",
         "  void noteOn(int note, double velocity) {\n    if (velocity == 0) { noteOff(note); return; }\n    sstring::struck();\n"),
    ],
}

def newest(d):
    return max(os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs)

def patched_include():
    stamp = os.path.join(INC, ".stamp")
    srcs = max(newest(os.path.join(CORE, "include")), os.path.getmtime(__file__))
    if os.path.exists(stamp) and os.path.getmtime(stamp) >= srcs: return INC
    shutil.rmtree(INC, ignore_errors=True)
    shutil.copytree(os.path.join(CORE, "include"), INC)
    for name, edits in PATCHES.items():
        path = os.path.join(INC, "scope", name)
        s = open(path).read()
        if name != "scan.h": s = '#include "sstring.h"\n' + s
        for old, new in edits:
            assert s.count(old) == 1, (name, s.count(old), old[:70])
            s = s.replace(old, new)
            open(path, "w").write(s)   # after every replacement (CLAUDE.md)
    open(stamp, "w").write("")
    return INC

def build_one(out, include):
    src = os.path.join(CORE, "tests", "tools", "render_cpp.cpp")
    deps = max(os.path.getmtime(src), newest(include), os.path.getmtime(os.path.join(HERE, "sstring.h")))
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
