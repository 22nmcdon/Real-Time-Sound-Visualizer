"""Round 26: the study piano's WebAssembly, as core/wasm/build.py builds the core (clang's wasm32 target against WASI's libc and libc++).

    python3 web/docs/listening/lead-over-bed/piano26/build.py           # make_engine.py, then piano.wasm beside this file, and the native build for parity.py

The page's worklet gives the module stand-ins for the few WASI calls the C library links (the clock, writing to a file, the environment and
exit); none is reached while it plays, since the engine reads no file and prints nothing unless a table is missing.
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
INC = sum((["-I", os.path.join(LOB, d)] for d in ("piano25", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8",
                                                  "piano7", "piano6", "piano5", "piano4", "piano3", "piano2")), ["-I", HERE, "-I", LOB])
WASM = ["clang++", "--target=wasm32-wasi", "--sysroot=/usr", "-std=c++20", "-O2", "-fno-exceptions", "-fno-rtti", "-mexec-model=reactor",
        "-Wl,--strip-all", "-Wl,-z,stack-size=1048576"]
NATIVE = os.path.join(LOB, "..", "..", "..", "..", "core", "build", "piano26", "api")
def main():
    subprocess.run([sys.executable, os.path.join(HERE, "make_engine.py")], check=True)
    out = os.path.join(HERE, "piano.wasm")
    subprocess.run([*WASM, *INC, os.path.join(HERE, "api.cpp"), "-lc++abi", "-o", out], check=True)
    os.makedirs(os.path.dirname(os.path.abspath(NATIVE)), exist_ok=True)
    subprocess.run(["g++", "-std=c++20", "-O2", *INC, os.path.join(HERE, "api.cpp"), "-o", os.path.abspath(NATIVE)], check=True)
    print(out, os.path.getsize(out), os.path.abspath(NATIVE))
if __name__ == "__main__": main()
