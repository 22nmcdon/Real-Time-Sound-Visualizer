"""Round 12's share: round 11's common11.py and through it rounds 1 to 11, and piano12_render.

Models are written "r12+...", on round 12's base: round 11's best with the owner's answers - 6R's research hammer with 1b's
voicing at rank 24, the bass a third darker (hr=bs1), the knock at -20 dB, no key noise, the direct path at -25 dB high-passed at
500 Hz, the Suzuki and Giordano radiation, heard at the player with the lid open - voiced across touch by tables/vt_<name>.txt.
Tables named in a model are read from tables/ at run time and are part of the cache's key, as round 11's.
"""
import hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano11"))
import common11 as C11  # noqa: E402
C = C11.C
FS = C.FS
TABLES = os.path.join(HERE, "tables")
BUILD = os.path.join(C.CORE, "build", "piano12")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO, TABLES): os.makedirs(d, exist_ok=True)
DRY = "+dhp+dry=-30.39+bd=0.012"                       # round 11's direct path at -25 dB, the board made up
BASE12 = C11.BASE9 + "+hr=bs1+cs=s1+kn=-20" + DRY + "+rad=sg+mic=playerR+lid=open+kp"   # round 11's best, the owner's answers in it

def build():
    src = os.path.join(HERE, "piano12_render.cpp")
    deps = [src, os.path.join(HERE, "piano12.h"), os.path.join(HERE, "plate10_table.h"), os.path.join(LOB, "piano11", "piano11.h"),
            os.path.join(LOB, "piano9", "piano9.h"), os.path.join(LOB, "piano9", "voicing9.h"), os.path.join(LOB, "piano8", "piano8.h"),
            os.path.join(LOB, "piano7", "piano7.h"), os.path.join(LOB, "piano6", "piano6.h"), os.path.join(LOB, "piano5", "piano5.h"),
            os.path.join(LOB, "piano4", "piano4.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano12_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        inc = sum((["-I", os.path.join(LOB, d)] for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano3", "piano2")), [])
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", LOB] + inc + [src, "-o", out], check=True)
    return out

def full(model):
    """The renderer's model for "r12+...": round 12's base with the extras. "-x" in the extras takes "x" out of the base (so "-kp" is
    the knock not placed); a voicing, hammer or listening point named in the extras replaces the base's."""
    assert model.startswith("r12")
    base = BASE12; extra = ""
    for tok in model[3:].split("+")[1:]:
        if tok.startswith("-"):
            t = "+" + tok[1:]; assert t in base, t; base = base.replace(t, "")
        else: extra += "+" + tok
    if "lid12=" in extra: base = base.replace("+lid=open", "")     # the rebuilt lid in place of round 11's
    for tag in ("hr=", "mic=", "lid=", "kn="):
        if tag in extra: base = re.sub(r"\+" + re.escape(tag) + r"[^+]+", "", base)
    return base + extra

def tables_of(m):
    out = []
    for tag, pre in (("vt=", "vt_"), ("cs=", "cs_"), ("hr=", "hr_"), ("mic=", "mic_")):
        g = re.search(re.escape(tag) + r"([^+]+)", m)
        if g: out.append(open(os.path.join(TABLES, pre + g.group(1) + ".txt")).read())
    if "lid=" in m: out.append(open(os.path.join(TABLES, "lid_params.txt")).read())
    if "lid12=" in m: out += [open(os.path.join(TABLES, f)).read() for f in ("lid12_params.txt", "lid12_res.txt")]
    return out

def env(): e = dict(os.environ); e["PIANO10_TABLES"] = TABLES; return e

def piano12(model, notes, seconds=C.PHRASE_S, pedals=()):
    exe = build(); m = full(model)
    src = "\n".join(["%r %r %d %d" % n for n in notes] + ["pedal %r %d" % p for p in pedals]) + "\n"
    tag = hashlib.sha1(json.dumps([os.path.getmtime(exe), m, src, seconds, tables_of(m)]).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    # per process, so two processes rendering the same note at once (parallel fits and prerenders) cannot remove each other's files
    out, script = os.path.join(BUILD, "o-%s-%d.f32" % (tag, os.getpid())), os.path.join(BUILD, "n-%s-%d.txt" % (tag, os.getpid()))
    open(script, "w").write(src)
    subprocess.run([exe, "render", m, str(FS), str(seconds), script, out], check=True, env=env())
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    tmp = cached + ".%d.npy" % os.getpid(); np.save(tmp, x); os.replace(tmp, cached)
    return x

def info(verb, model):
    exe = build()
    return json.loads(subprocess.run([exe, verb, full(model), str(FS)], check=True, capture_output=True, text=True, env=env()).stdout)

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 12's by "r12..."; earlier rounds by their names, through round 11's."""
    if model.startswith("r12"): return piano12(model, notes, seconds, pedals)
    return C11.any_piano(model, notes, seconds, pedals)

def lidir(model):
    """The rebuilt lid's response at the model's point: 0.5 s after an impulse into one channel."""
    exe = build(); out = os.path.join(BUILD, "lidir.f32")
    subprocess.run([exe, "lidir", full(model), str(FS), "0.5", out], check=True, env=env())
    return np.fromfile(out, dtype=np.float32).astype(np.float64)
