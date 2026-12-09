"""Round 25's share: round 24's common24.py, and piano25_render.

Models are written "r25+...", on round 25's base: round 24's, unchanged. "-x" in the extras takes "x" out of the
base; a table, a level or a listening point named in the extras replaces the base's. Tables are read from tables/ at run time and are
part of the cache's key.
"""
import hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LOB = os.path.dirname(HERE)
for d in ("piano24", "piano23", "piano22", "piano21", "piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11"): sys.path.insert(0, os.path.join(LOB, d))
import common15 as C15  # noqa: E402
import common16 as C16  # noqa: E402
import common17 as C17  # noqa: E402
import common18 as C18  # noqa: E402
import common19 as C19  # noqa: E402
import common20 as C20  # noqa: E402
import common21 as C21  # noqa: E402
import common22 as C22  # noqa: E402
import common23 as C23  # noqa: E402
import common24 as C24  # noqa: E402
C = C15.C
FS = C.FS
TABLES = os.path.join(HERE, "tables")
BUILD = os.path.join(C.CORE, "build", "piano25")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO, TABLES): os.makedirs(d, exist_ok=True)
# round 15's best, as round 15 named it (its H1 to H5 and its voicing)
R15BEST = "r15+tone=t15+bright=9.766+warm=4.453+ptilt=-10+audg=-15.822+atilt=12+hr=lt15+lowmean+rmdec=2+ped15+bank15=2+bankl=0.25+bankfc=550+voices=64+vt=k5"
BASE16 = C15.full(R15BEST)
R16BEST = 'r16+land=0+bucz=0+dxg=-30+bankpair+bankc=3+tone=t16+bright=6.235+warm=7.475+vt=n5'   # round 16's best, as round 16 named it
BASE17 = C16.full(R16BEST)
R17BEST = "r17+fir17"   # round 17's best
BASE18 = C17.full(R17BEST)
R18BEST = "r18+qsm18=0.003+nobounce18"   # round 18's best
BASE19 = C18.full(R18BEST)
BASE20 = C19.full("r19")
BASE21 = C20.full("r20")
BASE22 = C21.full("r21")
BASE23 = C22.full("r22")
BASE24 = BASE23
BASE25 = BASE24
REPLACE = ("hr=", "mic=", "lid12=", "lid=", "kn=", "kk=", "hb=", "room=", "hbw=", "offs=", "tone=", "vt=", "bright=", "warm=", "audg=", "atilt=",
           "ptilt=", "bank15=", "bankl=", "bankfc=", "voices=", "land=", "bucz=", "dxg=", "bankc=", "feltk=", "rmdec=", "qsm18=", "dry=", "ptilt=", "rad=")

def build():
    src = os.path.join(HERE, "piano25_render.cpp")
    deps = [src, os.path.join(HERE, "piano16.h"), os.path.join(HERE, "piano17.h"), os.path.join(HERE, "piano18.h"), os.path.join(LOB, "piano15", "piano15.h"), os.path.join(LOB, "piano14", "piano14.h"), os.path.join(LOB, "piano13", "piano13.h"),
            os.path.join(LOB, "piano12", "piano12.h"), os.path.join(LOB, "piano15", "plate10_table.h"), os.path.join(LOB, "piano11", "piano11.h"),
            os.path.join(LOB, "piano9", "piano9.h"), os.path.join(LOB, "piano2", "piano2.h"), os.path.join(LOB, "piano.h")]
    out = os.path.join(BUILD, "piano25_render")
    if not os.path.exists(out) or os.path.getmtime(out) < max(map(os.path.getmtime, deps)):
        inc = sum((["-I", os.path.join(LOB, d)] for d in ("piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4", "piano3", "piano2")), [])
        tmp = out + ".%d" % os.getpid()
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, "-I", LOB] + inc + [src, "-o", tmp], check=True); os.replace(tmp, out)
    return out

def full(model):
    assert model.startswith("r25"), model
    base = BASE25; extra = ""
    for tok in model[3:].split("+")[1:]:
        if tok.startswith("-"):
            t = "+" + tok[1:]; assert t in base, t; base = base.replace(t, "")
        else: extra += "+" + tok
    for tag in REPLACE:
        if ("+" + tag) in extra: base = re.sub(r"\+" + re.escape(tag) + r"[^+]+", "", base)
    return base + extra

def tables_of(m):
    out = []
    for tag, pre in (("vt=", "vt_"), ("cs=", "cs_"), ("hr=", "hr_"), ("mic=", "mic_"), ("tone=", "tone_")):
        g = re.search(r"\+" + re.escape(tag) + r"([^+]+)", m)
        if g: out.append(open(os.path.join(TABLES, pre + g.group(1) + ".txt")).read())
    if "lid12=" in m: out += [open(os.path.join(TABLES, f)).read() for f in ("lid12_params.txt", "lid12_res.txt")]
    g = re.search(r"room=([^+]+)", m)
    if g: out.append(open(os.path.join(TABLES, "room_%s.txt" % g.group(1))).read())
    return out

def env(): e = dict(os.environ); e["PIANO10_TABLES"] = TABLES; return e

def _src(notes, pedals):
    return "\n".join(["%r %r %d %d" % tuple(n) for n in notes] + [(" ".join(str(q) for q in p) if isinstance(p[0], str) else "pedal %r %r" % tuple(p)) for p in pedals]) + "\n"

def piano25(model, notes, seconds=C.PHRASE_S, pedals=()):
    exe = build(); m = full(model); src = _src(notes, pedals)
    tag = hashlib.sha1(json.dumps([os.path.getmtime(exe), m, src, seconds, tables_of(m)]).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached).astype(np.float64)
    out, script = os.path.join(BUILD, "o-%s-%d.f32" % (tag, os.getpid())), os.path.join(BUILD, "n-%s-%d.txt" % (tag, os.getpid()))
    open(script, "w").write(src)
    subprocess.run([exe, "render", m, str(FS), str(seconds), script, out], check=True, env=env())
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    if x.size == 0: raise RuntimeError("an empty render: " + m)
    tmp = cached + ".%d.npy" % os.getpid(); np.save(tmp, x.astype(np.float32)); os.replace(tmp, cached)
    return x

def any_piano(model, notes, seconds=C.PHRASE_S, pedals=()):
    """Round 17's by "r17..."; earlier rounds by their names, through round 16's."""
    if model.startswith("r25"): return piano25(model, notes, seconds, pedals)
    return C24.any_piano(model, notes, seconds, pedals)

def cost(model, notes, secs, pedals=(), runs=3):
    """The renderer's own clock over the loop, the best of `runs`, as a share of a core (seconds of work a second of sound)."""
    exe = build(); path = os.path.join(BUILD, "cost-%d.txt" % os.getpid()); open(path, "w").write(_src(notes, pedals))
    w = min(json.loads(subprocess.run([exe, "cost", full(model), str(FS), str(secs), path], check=True, capture_output=True, text=True, env=env()).stdout)["work"] for _ in range(runs))
    os.remove(path); return w / secs
