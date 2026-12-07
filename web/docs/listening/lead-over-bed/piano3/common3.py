"""Round 3's share: round 2's common2.py (and through it round 1's), piano3_render and the core's reverb.

piano3_render and room are built into core/build/piano3/ from piano3.h, round 2's piano2.h (whose
round-3 options are off by default, so round 2 renders as it did) and, for room, core/include untouched.
"""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano2"))
sys.path.insert(0, os.path.dirname(HERE))
import common2 as C2  # noqa: E402
C = C2.C
FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano3")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)
P2 = os.path.join(os.path.dirname(HERE), "piano2")

def _build(name, src, deps, inc):
    out = os.path.join(BUILD, name)
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, [src] + deps)):
        subprocess.run(["g++", "-std=c++17", "-O2"] + sum([["-I", i] for i in inc], []) + [src, "-o", out], check=True)
    return out

PIANO3 = _build("piano3_render", os.path.join(HERE, "piano3_render.cpp"),
                [os.path.join(HERE, "piano3.h"), os.path.join(P2, "piano2.h"), os.path.join(P2, "fit_table.h"),
                 os.path.join(C.HERE, "piano.h")], [HERE, P2])
ROOM = _build("room", os.path.join(HERE, "room.cpp"), [C.newest_file] if hasattr(C, "newest_file") else
              [os.path.join(C.CORE, "include", "scope", "plane.h")], [os.path.join(C.CORE, "include")])

def piano3(model, notes, seconds=C.PHRASE_S):
    """A round-3 variant playing `notes`: float64 (n, 2)."""
    src = "\n".join("%r %r %d %d" % n for n in notes) + "\n"
    key = json.dumps([os.path.getmtime(PIANO3), model, src, seconds])
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    out, script = os.path.join(BUILD, "o-%s.f32" % tag), os.path.join(BUILD, "n-%s.txt" % tag)
    open(script, "w").write(src)
    subprocess.run([PIANO3, "render", model, str(FS), str(seconds), script, out], check=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    np.save(cached, x)
    return x

def room(x, mix=0.15, tail=2.5):
    """x through the instrument's own Reverb (scope/plane.h's Rack) at a Mix of `mix`, with `tail` s after."""
    y = np.concatenate([x, np.zeros((int(tail * FS), 2))]).astype(np.float32)
    a, b = os.path.join(BUILD, "room-in.f32"), os.path.join(BUILD, "room-out.f32")
    y.tofile(a); subprocess.run([ROOM, a, b, str(FS), repr(mix)], check=True)
    return np.fromfile(b, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def any_piano(model, notes, seconds=C.PHRASE_S):
    """Felt piano, round 2's models (fit, full-fit, full-fit-quiet) or a round-3 one ("fit+...")."""
    if "+" in model: return piano3(model, notes, seconds)
    return C2.any_piano(model, notes, seconds)
