"""Round 6's share: round 5's common5.py (and through it rounds 1 to 4), and piano6_render."""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano5"))
import common5 as C5  # noqa: E402
C4, C = C5.C4, C5.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano6")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)
R5BEST = "base+e1+e3+t1+t2+t3"

def build():
    src = os.path.join(HERE, "piano6_render.cpp")
    deps = [src, os.path.join(HERE, "piano6.h"), os.path.join(LOB, "piano5", "piano5.h"), os.path.join(LOB, "piano5", "bensa_table.h"), os.path.join(LOB, "piano4", "piano4.h"),
            os.path.join(LOB, "piano4", "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"),
            os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano6_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", os.path.join(LOB, "piano5"), "-I", os.path.join(LOB, "piano4"),
                        "-I", os.path.join(LOB, "piano3"), "-I", os.path.join(LOB, "piano2"), src, "-o", out], check=True)
    return out

def piano6(model, notes, seconds=C.PHRASE_S, pedals=()):
    """A round-6 variant playing `notes` and the sustain pedal's (time, 0|1) events: float64 (n, 2)."""
    exe = build()
    src = "\n".join(["%r %r %d %d" % n for n in notes] + ["pedal %r %d" % p for p in pedals]) + "\n"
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
    """Felt piano and rounds 2 to 5 by their names; round 6's start "r6" ("r6", "r6+k1", ...)."""
    if model.startswith("r6"): return piano6(model.replace("r6", "base", 1), notes, seconds)
    return C5.any_piano(model, notes, seconds)

velocity_of = C5.velocity_of
