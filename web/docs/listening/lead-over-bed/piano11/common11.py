"""Round 11's share: round 10's common10.py (and through it rounds 1 to 9), and piano11_render.

Models are written "r11+...", on round 11's base: round 10's 6R at rank 24 (the research hammer, the bridge share, voiced
across touch by tables/vt_b11.txt). A table named in a model
("vt=v1", "hm=h1", "cs=s1", "hr=rr") is read by the renderer from tables/ at run time, and its contents are part of the cache's
key, so a refitted table renders afresh without rebuilding the renderer or losing any other render.
"""
import hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano10"))
import common10 as C10  # noqa: E402
C9 = C10.C9
C8, C7 = C9.C8, C9.C7
C = C9.C
FS = C.FS
TABLES = os.path.join(HERE, "tables")
BUILD = os.path.join(C.CORE, "build", "piano11")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO, TABLES): os.makedirs(d, exist_ok=True)
BASE9 = C9.BASE8 + "+eta2+alloc+plate=24+voiced"     # round 9's change 4
BASE11 = BASE9 + "+hr=rr0b+cs=s1+vt=b11"             # round 11's base

def build():
    src = os.path.join(HERE, "piano11_render.cpp")
    deps = [src, os.path.join(HERE, "plate10_table.h"), os.path.join(HERE, "piano11.h"), os.path.join(LOB, "piano9", "piano9.h"), os.path.join(LOB, "piano9", "voicing9.h"),
            os.path.join(LOB, "piano8", "piano8.h"), os.path.join(LOB, "piano7", "piano7.h"), os.path.join(LOB, "piano6", "piano6.h"),
            os.path.join(LOB, "piano5", "piano5.h"), os.path.join(LOB, "piano5", "bensa_table.h"), os.path.join(LOB, "piano4", "piano4.h"),
            os.path.join(LOB, "piano4", "trim_table.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"),
            os.path.join(LOB, "piano2", "fit_table.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano11_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        inc = sum((["-I", os.path.join(LOB, d)] for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano3", "piano2")), [])
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE] + inc + [src, "-o", out], check=True)
    return out

def full(model):
    """The renderer's model for "r11+...": round 11's base with the extras; a voicing named in the extras replaces the base's,
    and "r10..." names are round 10's (its base, round 9's change 4)."""
    if model.startswith("r10"):
        extra = model[3:]; base = BASE9
        if "plate=" in extra: base = base.replace("+plate=24", "")
        return base + extra
    assert model.startswith("r11")
    extra = model[3:]; base = BASE11
    if "vt=" in extra: base = base.replace("+vt=b11", "")
    if "hr=" in extra: base = base.replace("+hr=rr0b", "")
    return base + extra

def tables_of(m):
    """The contents of the tables a model names, for the cache's key."""
    out = []
    for tag, pre in (("vt=", "vt_"), ("hm=", "hm_"), ("cs=", "cs_"), ("hr=", "hr_"), ("mic=", "mic_")):
        g = re.search(re.escape(tag) + r"([^+]+)", m)
        if g: out.append(open(os.path.join(TABLES, pre + g.group(1) + ".txt")).read())
    if "lid=" in m: out.append(open(os.path.join(TABLES, "lid_params.txt")).read())
    return out

def env(): e = dict(os.environ); e["PIANO10_TABLES"] = TABLES; return e

def piano11(model, notes, seconds=C.PHRASE_S, pedals=()):
    exe = build(); m = full(model)
    src = "\n".join(["%r %r %d %d" % n for n in notes] + ["pedal %r %d" % p for p in pedals]) + "\n"
    tag = hashlib.sha1(json.dumps([os.path.getmtime(exe), m, src, seconds, tables_of(m)]).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    out, script = os.path.join(BUILD, "o-%s.f32" % tag), os.path.join(BUILD, "n-%s.txt" % tag)
    open(script, "w").write(src)
    subprocess.run([exe, "render", m, str(FS), str(seconds), script, out], check=True, env=env())
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    np.save(cached, x)
    return x

def probe(model, key, vel):
    """One voice's hammer under `model`: its contacts (s) and its force (N, a sample each)."""
    exe = build(); out = os.path.join(BUILD, "probe.f32")
    r = json.loads(subprocess.run([exe, "probe", full(model), str(FS), str(key), str(vel), out], check=True, capture_output=True, text=True, env=env()).stdout)
    r["force"] = np.fromfile(out, dtype=np.float32); return r

def info(verb, model):
    exe = build()
    return json.loads(subprocess.run([exe, verb, full(model), str(FS)], check=True, capture_output=True, text=True, env=env()).stdout)

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 11's by "r11..." and "r10..." (this renderer plays round 10's models to the bit); earlier rounds by their names."""
    if model.startswith("r11") or model.startswith("r10"): return piano11(model, notes, seconds, pedals)
    return C9.any_piano(model, notes, seconds, pedals)

velocity_of = C9.velocity_of
