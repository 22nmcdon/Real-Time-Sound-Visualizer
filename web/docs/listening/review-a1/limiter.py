"""The heard limiter settled (15 Dec, the owner's), before and after, alone.

The core at b924034 (batch A1 without it) against this branch: every setup
planetypes.py holds to its stored hashes - the old library's 268, the bank,
the base, the owner's code and three Snaps - played its way (a triad struck at
0.1 s, the middle note let go at 1.0, the rest at 1.3, to 1.6). For each: the
same to the bit or not, the most the heard pair moves, when it last differs,
and the triad's first 50 ms in dB against before. The three loudest changes
are written as WAVs for the listening page.

    python3 web/docs/listening/review-a1/limiter.py   # writes limiter.json and wav/limiter-*.wav here
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
sys.path.insert(0, os.path.join(CORE, "tests"))
from pieces import planetypes as PT  # noqa: E402
import wave  # noqa: E402

WORK = os.path.join(CORE, "build", "listening-a1-limiter")
BEFORE = "b924034"
RATE = PT.RATE


def tree(rev):
    root = os.path.join(WORK, rev)
    if os.path.isdir(root): shutil.rmtree(root)
    os.makedirs(root)
    tar = subprocess.run(["git", "-C", ROOT, "archive", rev, "core/include"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", root], input=tar, check=True)
    return os.path.join(root, "core", "include")


def build(include, name):
    exe = os.path.join(WORK, name)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, os.path.join(CORE, "tests", "tools", "render_cpp.cpp"), "-o", exe],
                   check=True)
    return exe


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def heard(exe, tag, c):
    stem = os.path.join(WORK, tag)
    lines = [[w.format(h=stem + ".h", l=stem + ".l") if isinstance(w, str) else w for w in line] for line in PT.whole(c)]
    with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, stem + ".s"], check=True, capture_output=True)
    return np.fromfile(stem + ".h", dtype=np.float32).reshape(-1, 2).astype(float)


def main():
    os.makedirs(WORK, exist_ok=True)
    before, after = build(tree(BEFORE), "before"), build(os.path.join(CORE, "include"), "after")
    cases = PT.cases()

    def one(k):
        name, c = cases[k]
        a, b = heard(before, "b%d" % k, c), heard(after, "a%d" % k, c)
        d = np.abs(a - b).max(axis=1)
        if not d.any(): return name, None
        last = int(np.nonzero(d)[0][-1]) / RATE
        seg = slice(int(0.1 * RATE), int(0.15 * RATE))
        ra, rb = np.sqrt((a[seg] ** 2).mean()), np.sqrt((b[seg] ** 2).mean())
        first = 20 * np.log10(rb / ra) if ra > 0 and rb > 0 else 0.0
        return name, {"apart": float(d.max()), "last": last, "first50ms_db": float(first)}
    with ThreadPoolExecutor(4) as ex:
        res = dict(ex.map(one, range(len(cases))))
    moved = {k: v for k, v in res.items() if v}
    with open(os.path.join(HERE, "limiter.json"), "w") as f:
        json.dump({"cases": len(res), "moved": moved}, f, indent=1, sort_keys=True)
    print("%d of %d setups moved" % (len(moved), len(res)))
    for name, v in sorted(moved.items(), key=lambda kv: -abs(kv[1]["first50ms_db"]))[:12]:
        print("  %-40s first 50 ms %+.2f dB, largest %.4f, last differs at %.3f s" % (name, v["first50ms_db"], v["apart"], v["last"]))
    top = sorted(moved.items(), key=lambda kv: -abs(kv[1]["first50ms_db"]))[:3]
    os.makedirs(os.path.join(HERE, "wav"), exist_ok=True)
    named = dict(cases)
    for i, (name, _) in enumerate(top):
        write(os.path.join(HERE, "wav", "limiter-%d-before.wav" % i), heard(before, "wb%d" % i, named[name]))
        write(os.path.join(HERE, "wav", "limiter-%d-after.wav" % i), heard(after, "wa%d" % i, named[name]))
    with open(os.path.join(HERE, "limiter-top.json"), "w") as f: json.dump([n for n, _ in top], f)


if __name__ == "__main__":
    main()
