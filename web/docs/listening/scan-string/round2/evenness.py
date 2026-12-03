"""Round 2's evenness check, as round 1's (tools/openloop.py): each law's string driven open loop by each
sound's own recorded readings at every twentieth, and how far each step moves the tables, in dB.
Builds tools/openloop.cpp against sstring.h if it is missing or older.   -> round2/openloop2.json
Every law here holds a sound still between its notes, so (b) is measured as it is while a chord is held:
the open loop strikes no note."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import common as C
import openloop as OLP

src, hdr = os.path.join(C.HERE, "tools", "openloop.cpp"), os.path.join(C.HERE, "sstring.h")
if not os.path.exists(OLP.BIN) or os.path.getmtime(OLP.BIN) < max(os.path.getmtime(src), os.path.getmtime(hdr)):
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", C.HERE, src, "-o", OLP.BIN], check=True)

if __name__ == "__main__":
    res = {}
    for law in sys.argv[1:]:
        for snd in ["sine", "saw", "pad", "crossed"]:
            r = OLP.ladder(snd, law); res.setdefault(law, {})[snd] = r
            lo, hi = min(r), max(r)
            print(law.ljust(7), snd.ljust(8), "smallest %6.1f largest %6.1f spread %5.1f" % (lo, hi, hi - lo), " ".join("%5.1f" % v for v in r), flush=True)
    path = os.path.join(HERE, "openloop2.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(res)
    json.dump(old, open(path, "w"))
