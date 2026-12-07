"""Round 5's share: round 4's common4.py (and through it rounds 1 to 3), and piano5_render."""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano4"))
import common4 as C4  # noqa: E402
C3, C2, C = C4.C3, C4.C2, C4.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano5")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)
R4BEST = "base+rad+bensa+frame+halo+ms"

def build():
    src = os.path.join(HERE, "piano5_render.cpp")
    deps = [src, os.path.join(HERE, "piano5.h"), os.path.join(HERE, "bensa_table.h"), os.path.join(LOB, "piano4", "piano4.h"),
            os.path.join(LOB, "piano4", "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"),
            os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano5_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", os.path.join(LOB, "piano4"), "-I", os.path.join(LOB, "piano3"),
                        "-I", os.path.join(LOB, "piano2"), src, "-o", out], check=True)
    return out

def piano5(model, notes, seconds=C.PHRASE_S):
    exe = build()
    src = "\n".join("%r %r %d %d" % n for n in notes) + "\n"
    tag = hashlib.sha1(json.dumps([os.path.getmtime(exe), model, src, seconds]).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    out, script = os.path.join(BUILD, "o-%s.f32" % tag), os.path.join(BUILD, "n-%s.txt" % tag)
    open(script, "w").write(src)
    subprocess.run([exe, "render", model, str(FS), str(seconds), script, out], check=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    np.save(cached, x)
    return x

def any_piano(model, notes, seconds=C.PHRASE_S):
    """Felt piano and rounds 2 to 4 by their names; round 5's start "r5" ("r5", "r5+e1", ...)."""
    if model.startswith("r5"): return piano5(model.replace("r5", "base", 1), notes, seconds)
    return C4.any_piano(model, notes, seconds)

velocity_of = C4.velocity_of
