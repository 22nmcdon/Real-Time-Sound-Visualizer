"""Round 9's share: round 8's common8.py (and through it rounds 1 to 7), and piano9_render."""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano8"))
import common8 as C8  # noqa: E402
C7 = C8.C7
C6 = C7.C6
C5 = C6.C5
C4, C = C5.C4, C5.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano9")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)


def build():
    src = os.path.join(HERE, "piano9_render.cpp")
    deps = [src, os.path.join(HERE, "piano9.h"), os.path.join(HERE, "plate9_table.h"), os.path.join(HERE, "voicing9.h"), os.path.join(LOB, "piano8", "piano8.h"), os.path.join(LOB, "piano7", "piano7.h"), os.path.join(LOB, "piano6", "piano6.h"), os.path.join(LOB, "piano5", "piano5.h"), os.path.join(LOB, "piano5", "bensa_table.h"), os.path.join(LOB, "piano4", "piano4.h"),
            os.path.join(LOB, "piano4", "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"),
            os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano9_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", os.path.join(LOB, "piano8"), "-I", os.path.join(LOB, "piano7"), "-I", os.path.join(LOB, "piano6"), "-I", os.path.join(LOB, "piano5"), "-I", os.path.join(LOB, "piano4"),
                        "-I", os.path.join(LOB, "piano3"), "-I", os.path.join(LOB, "piano2"), src, "-o", out], check=True)
    return out

def piano9(model, notes, seconds=C.PHRASE_S, pedals=()):
    """A round-9 variant playing `notes` and the sustain pedal's (time, 0|1) events: float64 (n, 2)."""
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

BASE8 = C8.BASE8   # round 8's base, round 7's best: one drive point

def info(verb, model):
    """The board's modes ("modes") or each key's drive ("phi") for a round-9 model, as the renderer builds them."""
    exe = build()
    return json.loads(subprocess.run([exe, verb, model.replace("r9", BASE8, 1), str(FS)], check=True, capture_output=True, text=True).stdout)

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 9's by "r9" ("r9", "r9+eta2", "r9+eta2+alloc+plate=24+voiced"), on round 8's base; earlier rounds by their names
    ("r8+regions" is played by this renderer too, to the bit as round 8's)."""
    if model.startswith("r9"): return piano9(model.replace("r9", BASE8, 1), notes, seconds, pedals)
    return C8.any_piano(model, notes, seconds, pedals)

velocity_of = C5.velocity_of
