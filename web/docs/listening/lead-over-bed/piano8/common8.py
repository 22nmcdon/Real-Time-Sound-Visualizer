"""Round 8's share: round 7's common7.py (and through it rounds 1 to 6), and piano8_render."""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano7"))
import common7 as C7  # noqa: E402
C6 = C7.C6
C5 = C6.C5
C4, C = C5.C4, C5.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano8")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)


def build():
    src = os.path.join(HERE, "piano8_render.cpp")
    deps = [src, os.path.join(HERE, "piano8.h"), os.path.join(LOB, "piano7", "piano7.h"), os.path.join(LOB, "piano6", "piano6.h"), os.path.join(LOB, "piano5", "piano5.h"), os.path.join(LOB, "piano5", "bensa_table.h"), os.path.join(LOB, "piano4", "piano4.h"),
            os.path.join(LOB, "piano4", "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"),
            os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano8_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", os.path.join(LOB, "piano7"), "-I", os.path.join(LOB, "piano6"), "-I", os.path.join(LOB, "piano5"), "-I", os.path.join(LOB, "piano4"),
                        "-I", os.path.join(LOB, "piano3"), "-I", os.path.join(LOB, "piano2"), src, "-o", out], check=True)
    return out

def piano8(model, notes, seconds=C.PHRASE_S, pedals=()):
    """A round-8 variant playing `notes` and the sustain pedal's (time, 0|1) events: float64 (n, 2)."""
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

# Round 8's base: round 7's best (r7+phantom+duplex+refl+vrange+d+i), unchanged - the G2 overshoot was the measure's (bass8.py).
BASE8 = "base+phantom+duplex+refl+vrange+d+i"

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 8's by "r8" ("r8", "r8+regions", "r8+regions+balanced", "r8+notaper"); earlier rounds by their own names."""
    if model.startswith("r8"): return piano8(model.replace("r8", BASE8, 1), notes, seconds, pedals)
    return C7.any_piano(model, notes, seconds, pedals)

velocity_of = C5.velocity_of
