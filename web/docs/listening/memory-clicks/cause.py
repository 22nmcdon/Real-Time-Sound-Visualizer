"""Which part makes a high onset's burst above 15 kHz in Crossed hands (README.md beside this file).

One candidate off at a time, on the core before Memory left the Plane (testing
8ad59f5) and on this checkout's, each also with Glow's push on the fold taken
out of a copy of the core: over clicks.py's twelve passages with chords, the
clicks it counts, the loudest, and the most and the mean energy above 15 kHz in
the 40 ms after each high onset (a key from C5 up) against the median of the
40 ms after that, the note's sustain. Prints the table the README quotes.

    python3 web/docs/listening/memory-clicks/cause.py ["Crossed hands"]
"""
import sys, os, json, shutil, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, ROOT + "/core/tests")
from pieces import clicks as C
from pieces.headroom import bank
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R  # noqa: E402
S = R.BUILD
os.makedirs(S, exist_ok=True)
RATE = 48000

def build(include, tag):
    exe = os.path.join(S, "render-" + tag)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, ROOT + "/core/tests/tools/render_cpp.cpp", "-o", exe], check=True)
    return exe

def nofold(include, tag):
    root = os.path.join(S, "inc-" + tag)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(include, root + "/include")
    p = root + "/include/scope/matrix.h"; t = open(p).read()
    old = '  { "stage.glow", "gen.fold", 0.5 },'
    assert t.count(old) == 1; open(p, "w").write(t.replace(old, ""))
    return root + "/include"

NEW = ROOT + "/core/include"
OLD = R.old_include()
cores = {"old": build(OLD, "old"), "new": build(NEW, "new"),
         "old, no Glow fold": build(nofold(OLD, "old-nf"), "old-nf"), "new, no Glow fold": build(nofold(NEW, "new-nf"), "new-nf")}
sounds, version = bank()
CH = dict(sounds)[sys.argv[1] if len(sys.argv) > 1 else "Crossed hands"]
VARIANTS = [
    ("as shipped", {}),
    ("Strike off", {"scanStrike": 0, "bScanStrike": 0}),
    ("Glow by level, not change", {"pictureResponds": "level", "bPictureResponds": "level"}),
    ("Glow's rise slow (2 s)", {"pictureRise": 2000, "bPictureRise": 2000}),
    ("amp attack 60 ms", {"atk": 60, "bAtk": 60}),
    ("Scan off", {"oscScan": 0, "bScan": 0}),
]
RUNS = C.grid([180], [0.5, 1.0, 1.3], ["line", "same", "leaps", "chords"])

def hf(x, ch):
    y = x[:, ch].astype(float); spec = np.fft.rfft(y); spec[np.fft.rfftfreq(len(y), 1 / RATE) < 15000] = 0
    h = np.fft.irfft(spec, len(y)); n = 48
    return np.sqrt((h[:len(h) // n * n].reshape(-1, n) ** 2).mean(1))

def one(job):
    core, vname, extra, run = job
    ev, end = C.passage(*run)
    x = C.render(cores[core], dict(CH, **extra), version, ev, end, RATE)
    cl = C.clicks(x, RATE)
    onsets = sorted(set(t for t, m in ev if m[0] == 0x90 and m[1] >= 72))
    on, sus = [], []
    for ch in (0, 1):
        e = hf(x, ch)
        for t in onsets:
            i = int(round(t * 1000))
            on.append(e[i:i + 40].max()); sus.append(np.median(e[i + 40:i + 80]) if i + 80 < len(e) else np.nan)
    return core, vname, run, cl, on, sus

jobs = [(c, v, e, r) for c in cores for v, e in VARIANTS for r in RUNS]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, jobs))
table = {}
for core, v, run, cl, on, sus in res:
    d = table.setdefault((core, v), {"n": 0, "loud": 0, "on": [], "sus": []})
    d["n"] += len(cl); d["loud"] = max([d["loud"]] + [c[2] for c in cl]); d["on"] += on; d["sus"] += sus
print("%-20s %-28s %6s %8s %10s %10s %8s" % ("core", "variant", "clicks", "loudest", "onset max", "onset mean", "sustain"))
for (core, v), d in table.items():
    on, sus = np.array(d["on"]), np.array(d["sus"])
    print("%-20s %-28s %6d %8.4f %10.4f %10.4f %8.4f" % (core, v, d["n"], d["loud"], on.max(), on.mean(), np.nanmean(sus)))
