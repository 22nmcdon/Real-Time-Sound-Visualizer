"""Round 2's share of the study: round 1's common.py (the core's render, the bed, the phrase,
loudness, the mp3 writer) and piano2_render, built from piano2.h into core/build/piano2/.
"""
import hashlib, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402  round 1's

FS = C.FS
BUILD = os.path.join(C.CORE, "build", "piano2")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)

def _build():
    out, src = os.path.join(BUILD, "piano2_render"), os.path.join(HERE, "piano2_render.cpp")
    deps = [src, os.path.join(HERE, "piano2.h"), os.path.join(HERE, "fit_table.h"), os.path.join(C.HERE, "piano.h")]
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, src, "-o", out], check=True)
    return out

PIANO2 = _build()
NEW = ["pulse", "power", "hc", "stulov"]

def notes_text(notes, pedals=()):
    lines = ["%r %r %d %d" % n for n in notes] + ["pedal %r %d" % p for p in pedals]
    return "\n".join(lines) + "\n"

def piano2(model, notes, seconds=C.PHRASE_S, pedals=()):
    """A round-2 prototype playing `notes` (and the sustain pedal's (time, 0|1) events): float64 (n, 2)."""
    src = notes_text(notes, pedals)
    key = json.dumps([os.path.getmtime(PIANO2), model, src, seconds])
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    out, script = os.path.join(BUILD, "o-%s.f32" % tag), os.path.join(BUILD, "n-%s.txt" % tag)
    open(script, "w").write(src)
    subprocess.run([PIANO2, "render", model, str(FS), str(seconds), script, out], check=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    np.save(cached, x)
    return x

def probe(model, key, vel):
    """One strike's hammer: its contacts, peak force, speeds in and out, and the force itself."""
    out = os.path.join(BUILD, "force-%s-%d-%d.f32" % (model, key, vel))
    r = subprocess.run([PIANO2, "probe", model, str(FS), str(key), str(vel), out], check=True, capture_output=True, text=True)
    d = json.loads(r.stdout); d["force"] = np.fromfile(out, dtype=np.float32).astype(np.float64); os.remove(out)
    return d

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Felt piano (the core), round 1's C (guide), or a round-2 model."""
    if model == "felt":
        import layer_check as L
        return C.render(dict(C.BASE, **dict(L.FELT, oscScan=0)), notes, seconds=seconds)
    if model == "guide": return C.piano("guide", notes, seconds)
    return piano2(model, notes, seconds, pedals)
