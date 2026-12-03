"""What Scan String's study shares: the renders, the sounds, the phrases and the measures.

The render, its cache and the two-second lead-in are the loop study's
(claude/loop-study, web/docs/listening/loop-study/common.py), which were the
Orbit exciter study's and the Plane prototypes'.
"""
import base64, hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B

ROOT, CORE, BUILD = B.ROOT, B.CORE, B.BUILD
RENDER = B.build()
FS = 48000
VERSION = 17
CACHE_DIR = os.path.join(BUILD, "cache")
os.makedirs(CACHE_DIR, exist_ok=True)

def code_of(fields):
    return base64.b64encode(json.dumps(dict(fields, v=VERSION), separators=(",", ":")).encode()).decode().rstrip("=")

def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return {e[0]: e[1] for sec in lib for e in sec[1]}, base

PRESET, BASE = bank()

# The lead-in (2 Dec, claude/turning-fifths-start): every script runs the instrument LEAD_S seconds
# before its first moment, recording from there, so a note meets the instrument with the screen drawn
# and Scan's table read. Without it the first note plays the plain shape for 54 ms and then Scan's
# first table off a half-drawn figure, which no player hears.
LEAD_S = 2.0

def lead_in(lines):
    out = [list(lines[0]), ["to", LEAD_S]]
    for l in lines[1:]:
        out.append(["to", LEAD_S + l[1]] if l[0] == "to" else list(l))
    return out

def _scan_read_by(lead):
    path = os.path.join(BUILD, "lead-check-%d.txt" % os.getpid())
    L = [["make", FS, code_of(dict(BASE, **PRESET["Turning fifths"]))], ["to", lead + 0.2], ["read", "table"]]
    with open(path, "w") as f: f.write("\n".join(json.dumps(l) for l in L) + "\n")
    out = subprocess.run([RENDER["stock"], path], check=True, capture_output=True).stdout.decode()
    os.remove(path)
    return any(l.startswith("table A") and l.split()[2] != "-" for l in out.splitlines())

# The check, and its null: with the lead the table is there; without it, it is not.
assert _scan_read_by(LEAD_S), "the lead-in leaves Scan unread at the first note"
assert not _scan_read_by(0), "the lead-in's null: a render made 0.2 s before its note should find Scan unread"

def _run(lines, renderer, env, tag, stdout=False):
    script, audio = (os.path.join(BUILD, "%s-%s-%d.%s" % (p, tag, os.getpid(), x)) for p, x in (("s", "txt"), ("a", "f32")))
    out = [[l[0], l[1], audio] if l[0] == "record" and len(l) == 3 else l for l in lead_in(lines)]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in out) + "\n")
    full = {k: v for k, v in os.environ.items() if not k.startswith("SS_")}
    full.update({k: str(v) for k, v in (env or {}).items()})
    p = subprocess.run([RENDER[renderer], script], check=True, capture_output=True, env=full)
    b = open(audio, "rb").read() if os.path.exists(audio) else b""
    os.remove(script)
    if os.path.exists(audio): os.remove(audio)
    return (b, p.stdout.decode()) if stdout else b

def render(lines, renderer="proto", env=None):
    """One render, the recorded pair as float64 (n, 2), cached by the binary, the script and the environment."""
    key = json.dumps([renderer, os.path.getmtime(RENDER[renderer]), lines, sorted((env or {}).items())], default=str)
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE_DIR, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    x = np.frombuffer(_run(lines, renderer, env, tag), dtype=np.float32).reshape(-1, 2).astype(np.float64)
    np.save(cached + ".%d.npy" % os.getpid(), x); os.replace(cached + ".%d.npy" % os.getpid(), cached)
    return x

def raw_bytes(lines, renderer, env=None):
    """The recorded file's bytes, uncached: the to-the-bit comparisons read these."""
    return _run(lines, renderer, env, hashlib.sha1((renderer + json.dumps(lines) + json.dumps(env, sort_keys=True)).encode()).hexdigest()[:12] + "b")

def readings(lines, renderer="proto", env=None):
    b, out = _run(lines, renderer, env, hashlib.sha1((renderer + json.dumps(lines) + json.dumps(env, sort_keys=True)).encode()).hexdigest()[:12] + "r", stdout=True)
    return np.frombuffer(b, dtype=np.float32).reshape(-1, 2).astype(np.float64), out

def db(x, floor=1e-12): return float(10 * np.log10(max(x, floor)))

# ---------------------------------------------------------------- the sounds
def preset(name, **over): return {**BASE, **PRESET[name], **over}
SOUND = {
    "crossed": ("Crossed hands", preset("Crossed hands"), "Breathing: two sines, each hand's Scan at 100 reading the other's picture"),
    "pad": ("Slow pad", preset("Slow pad"), "Breathing: a filtered saw, Scan 60, Picture 100"),
    "fifths": ("Turning fifths", preset("Turning fifths"), "Breathing: sines, Scan 60, Picture 48"),
    "saw": ("A saw with Scan", dict(BASE, shape="ramp", oscScan=60, display="xy", persistence="0.12", timebase=3),
            "the base with its shape a saw and Scan 60, the Picture at nought"),
    "sine": ("A sine with Scan", dict(BASE, oscScan=60, display="xy", persistence="0.12", timebase=3),
             "the base sine with Scan 60, the Picture at nought"),
}

# ---------------------------------------------------------------- the phrase: (on, off, note, velocity), the end
def chords():
    """A minor held three seconds, F, then C: the figure changes under the string twice, and each hold
    is long enough for the string at full to slosh and settle. Crossed hands is split at C4, so every
    chord has a note under it."""
    seq = [[45, 57, 64, 69, 72], [41, 53, 60, 65, 69], [48, 55, 64, 67, 72]]
    ev = []
    for i, ch in enumerate(seq):
        ev += [(0.2 + 3.2 * i, 0.2 + 3.2 * i + 3.0, n, 85) for n in ch]
    return ev, 0.2 + 3.2 * 3
TAIL = 1.5

def script(sound, mode=None, extra=None):
    ev, end = chords()
    setup = dict(SOUND[sound][1])
    L = [["make", FS, code_of(setup)], ["record", "prelimit", None]]
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", end + TAIL]]
    L.append(["record", "prelimit"])
    return L, end + TAIL
