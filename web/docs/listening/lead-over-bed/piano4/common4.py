"""Round 4's share: round 3's common3.py (and through it rounds 1 and 2), and piano4_render.

piano4_render is built into core/build/piano4/ from piano4.h, round 3's piano3.h and round 2's piano2.h,
whose round-4 option (bensa) is off by default, so rounds 2 and 3 render as they did.
"""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano3"))
import common3 as C3  # noqa: E402
C2, C = C3.C2, C3.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano4")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)

def build():
    src = os.path.join(HERE, "piano4_render.cpp")
    deps = [src, os.path.join(HERE, "piano4.h"), os.path.join(HERE, "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"),
            os.path.join(LOB, "piano2", "piano2.h"), os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano4_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", os.path.join(LOB, "piano3"), "-I", os.path.join(LOB, "piano2"),
                        src, "-o", out], check=True)
    return out

PIANO4 = build()

def piano4(model, notes, seconds=C.PHRASE_S):
    """A round-4 variant playing `notes`: float64 (n, 2)."""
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
    """Felt piano, round 2's (fit, full-fit), round 3's ("fit+..."), or round 4's ("base...")."""
    if model.startswith("base"): return piano4(model, notes, seconds)
    return C3.any_piano(model, notes, seconds)

def velocity_of(mps):
    """The MIDI velocity that strikes the fitted hammer at `mps` m/s (piano2.h: 0.5 x 12^(v/127))."""
    import math
    return max(1, min(127, round(127 * math.log(mps / 0.5) / math.log(12))))
