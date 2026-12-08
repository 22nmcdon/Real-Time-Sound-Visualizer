"""Round 15's share: round 14's common14.py and through it rounds 1 to 14, and piano15_render.

Models are written "r12+...", on round 12's base: round 11's best with the owner's answers - 6R's research hammer with 1b's
voicing at rank 24, the bass a third darker (hr=bs1), the knock at -20 dB, no key noise, the direct path at -25 dB high-passed at
500 Hz, the Suzuki and Giordano radiation, heard at the player with the lid open - voiced across touch by tables/vt_<name>.txt.
Tables named in a model are read from tables/ at run time and are part of the cache's key, as round 11's.
"""
import hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano11")); sys.path.insert(0, os.path.join(LOB, "piano12")); sys.path.insert(0, os.path.join(LOB, "piano13")); sys.path.insert(0, os.path.join(LOB, "piano14"))
import common12 as C12  # noqa: E402
import common13 as C13  # noqa: E402
import common14 as C14  # noqa: E402
C11 = C12.C11
C = C11.C
FS = C.FS
TABLES = os.path.join(HERE, "tables")
BUILD = os.path.join(C.CORE, "build", "piano15")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO, TABLES): os.makedirs(d, exist_ok=True)
DRY = "+dhp+dry=-30.39+bd=0.012"                       # round 11's direct path at -25 dB, the board made up
BASE12 = C11.BASE9 + "+hr=bs1+cs=s1+kn=-20" + DRY + "+rad=sg+mic=playerR+lid=open+kp"   # round 11's best, the owner's answers in it
BASE13 = BASE12.replace("+lid=open", "") + "+hb=1200+occ+lid12=open+kk=8.41"            # round 12's best (the denormal guard is the renderer's default)
BASE14 = BASE13 + "+offs=0.17+smooth+smband+aud6+img8+room=studio+hbw=0.6"              # round 13's best, the studio room (its voicing named: vt=g4)
BASE15 = BASE14.replace("+room=studio", "").replace("+hr=bs1", "+hr=lt14").replace("+hbw=0.6", "+hbw=0.3") + "+colo+tune14+tone=t14+room=studio14+rm14"   # round 14's best (its voicing: vt=b15, round 14's h3)

def build():
    src = os.path.join(HERE, "piano15_render.cpp")
    deps = [src, os.path.join(HERE, "piano15.h"), os.path.join(LOB, "piano14", "piano14.h"), os.path.join(LOB, "piano13", "piano13.h"), os.path.join(LOB, "piano12", "piano12.h"), os.path.join(HERE, "plate10_table.h"), os.path.join(LOB, "piano11", "piano11.h"),
            os.path.join(LOB, "piano9", "piano9.h"), os.path.join(LOB, "piano9", "voicing9.h"), os.path.join(LOB, "piano8", "piano8.h"),
            os.path.join(LOB, "piano7", "piano7.h"), os.path.join(LOB, "piano6", "piano6.h"), os.path.join(LOB, "piano5", "piano5.h"),
            os.path.join(LOB, "piano4", "piano4.h"), os.path.join(LOB, "piano3", "piano3.h"), os.path.join(LOB, "piano2", "piano2.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano15_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        inc = sum((["-I", os.path.join(LOB, d)] for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano3", "piano2")), [])
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", LOB, "-I", os.path.join(LOB, "piano12"), "-I", os.path.join(LOB, "piano13"), "-I", os.path.join(LOB, "piano14")] + inc + [src, "-o", out], check=True)
    return out

def full(model):
    """The renderer's model for "r12+...": round 12's base with the extras. "-x" in the extras takes "x" out of the base (so "-kp" is
    the knock not placed); a voicing, hammer or listening point named in the extras replaces the base's."""
    assert model.startswith("r15")
    base = BASE15; extra = ""
    for tok in model[3:].split("+")[1:]:
        if tok.startswith("-"):
            t = "+" + tok[1:]; assert t in base, t; base = base.replace(t, "")
        else: extra += "+" + tok
    for tag in ("hr=", "mic=", "lid12=", "lid=", "kn=", "kk=", "hb=", "room=", "hbw=", "offs=", "tone="):
        if tag in extra: base = re.sub(r"\+" + re.escape(tag) + r"[^+]+", "", base)
    return base + extra

def tables_of(m):
    out = []
    for tag, pre in (("vt=", "vt_"), ("cs=", "cs_"), ("hr=", "hr_"), ("mic=", "mic_"), ("tone=", "tone_")):
        g = re.search(re.escape(tag) + r"([^+]+)", m)
        if g: out.append(open(os.path.join(TABLES, pre + g.group(1) + ".txt")).read())
    if "lid=" in m: out.append(open(os.path.join(TABLES, "lid_params.txt")).read())
    if "lid12=" in m: out += [open(os.path.join(TABLES, f)).read() for f in ("lid12_params.txt", "lid12_res.txt")]
    g = re.search(r"room=([^+]+)", m)
    if g: out.append(open(os.path.join(TABLES, "room_%s.txt" % g.group(1))).read())
    return out

def env(): e = dict(os.environ); e["PIANO10_TABLES"] = TABLES; return e

def piano15(model, notes, seconds=C.PHRASE_S, pedals=()):
    exe = build(); m = full(model)
    src = "\n".join(["%r %r %d %d" % n for n in notes] + [(" ".join(str(q) for q in p) if isinstance(p[0], str) else "pedal %r %r" % p) for p in pedals]) + "\n"
    tag = hashlib.sha1(json.dumps([os.path.getmtime(exe), m, src, seconds, tables_of(m)]).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached).astype(np.float64)
    # per process, so two processes rendering the same note at once (parallel fits and prerenders) cannot remove each other's files
    out, script = os.path.join(BUILD, "o-%s-%d.f32" % (tag, os.getpid())), os.path.join(BUILD, "n-%s-%d.txt" % (tag, os.getpid()))
    open(script, "w").write(src)
    subprocess.run([exe, "render", m, str(FS), str(seconds), script, out], check=True, env=env())
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    # kept as 32-bit floats (the renderer's own output is 32-bit; a disk filled at 64): written whole or not at all
    if x.size == 0: raise RuntimeError("an empty render: " + m)
    tmp = cached + ".%d.npy" % os.getpid(); np.save(tmp, x.astype(np.float32)); os.replace(tmp, cached)
    return x

def info(verb, model):
    exe = build()
    return json.loads(subprocess.run([exe, verb, full(model), str(FS)], check=True, capture_output=True, text=True, env=env()).stdout)

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 15's by "r15..."; earlier rounds by their names, through round 14's."""
    if model.startswith("r15"): return piano15(model, notes, seconds, pedals)
    if model.startswith("r14"): return C14.piano14(model, notes, seconds, pedals)
    return C13.any_piano(model, notes, seconds, pedals)

def lidir(model):
    """The rebuilt lid's response at the model's point: 0.5 s after an impulse into one channel."""
    exe = build(); out = os.path.join(BUILD, "lidir.f32")
    subprocess.run([exe, "lidir", full(model), str(FS), "0.5", out], check=True, env=env())
    return np.fromfile(out, dtype=np.float32).astype(np.float64)

def probe2(model, key, vel):
    """Each string's force from the hammer and the voice's force on the bridge, a sample each, 0.4 s: (n, 3) and (n,)."""
    exe = build(); out = os.path.join(BUILD, "probe2-%d.f32" % os.getpid())
    r = json.loads(subprocess.run([exe, "probe2", full(model), str(FS), str(key), str(vel), out], check=True, capture_output=True, text=True, env=env()).stdout)
    a = np.fromfile(out, dtype=np.float32).astype(np.float64).reshape(-1, 4); os.remove(out); r["F"] = a[:, :3]; r["y"] = a[:, 3]; return r

def probe(model, key, vel):
    """One voice's hammer under `model`: its contacts (s) and its force (N, a sample each), round 15's renderer and tables."""
    exe = build(); out = os.path.join(BUILD, "probe-%d.f32" % os.getpid())
    r = json.loads(subprocess.run([exe, "probe", full(model), str(FS), str(key), str(vel), out], check=True, capture_output=True, text=True, env=env()).stdout)
    r["force"] = np.fromfile(out, dtype=np.float32); os.remove(out); return r

def roomir(model):
    """The listening point's lid and room, from an impulse in the board's sound: (n, 2), 0.6 s."""
    exe = build(); out = os.path.join(BUILD, "roomir-%d.f32" % os.getpid())
    subprocess.run([exe, "roomir", full(model), str(FS), "0.6", out], check=True, env=env())
    a = np.fromfile(out, dtype=np.float32).astype(np.float64).reshape(-1, 2); os.remove(out); return a
