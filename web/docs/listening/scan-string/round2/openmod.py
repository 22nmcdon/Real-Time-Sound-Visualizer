"""Is the tremolo the string's own ringing, re-struck by a picture that never stops, or the loop itself
oscillating through the string's lag? Open loop answers it: each sound's recorded readings (the stock
instrument's, frames.py) through the string, no loop, and the same tremolo band measured.
    python3 round2/openmod.py LAW ...   -> round2/openmod.json"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import common as C, laws, long as LG, frames as FR

BIN = os.path.join(C.BUILD, "openmod")
src = os.path.join(HERE, "openmod.cpp")
if not os.path.exists(BIN) or os.path.getmtime(BIN) < max(os.path.getmtime(src), os.path.getmtime(os.path.join(C.HERE, "sstring.h"))):
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", C.HERE, src, "-o", BIN], check=True)

def held(sound, law, x):
    env = dict(os.environ); env.update({k: str(v) for k, v in (laws.LAWS[law](x) if x > 0 else {}).items()})
    out = subprocess.run([BIN, FR.frames(sound), str(x)], check=True, capture_output=True, env=env).stdout
    H = np.frombuffer(out, dtype=np.float64).reshape(-1, 64)
    return LG.bands(H, *LG.HOLD1)

if __name__ == "__main__":
    res = {}
    for law in sys.argv[1:]:
        for s in ["crossed", "pad", "fifths", "saw"]:
            row = [held(s, law, round(k / 10, 2))["tremolo"] for k in range(11)]
            res.setdefault(law, {})[s] = row
            print(law.ljust(7), s.ljust(8), " ".join("%6.1f" % v for v in row), flush=True)
    path = os.path.join(HERE, "openmod.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(res); json.dump(old, open(path, "w"))
