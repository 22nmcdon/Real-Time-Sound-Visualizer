"""The simple Plane study (30 Nov): render and measure everything the page shows.

    python3 web/docs/listening/simple-plane/validate.py   the measures' checks and nulls, first
    python3 web/docs/listening/simple-plane/study.py      render, measure: results.json, audio/
    python3 web/docs/listening/simple-plane/page.py       the page, index.html, from results.json

Everything is rendered by the core offline (core/tests/tools/render_cpp.cpp),
built twice by build.py: the core as it is ("stock") and the copy whose bend
hears proto.h ("proto"). Nothing in the instrument changes.
"""
import json, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

AUDIO = os.path.join(HERE, "audio")
os.makedirs(AUDIO, exist_ok=True)
FS = C.FS
TRIAD = [57, 61, 64]
TUNE3 = [(275.0, 330.0), (220 * 2 ** (4 / 12), 220 * 2 ** (7 / 12))]
OWNER = C.decode(open(os.path.join(HERE, "owner-code.txt")).read().strip())

SAW = dict(C.BASE, shape="ramp", midiMode="poly")
# name: (label, setup, notes, f0, modes). Round bass is Mono as shipped: one voice, no sum, so no Each note.
SOUNDS = {
    "saw1": ("Saw, one note", SAW, [57], 220.0, ("each", "chord")),
    "saw3": ("Saw, a triad", SAW, TRIAD, 220.0, ("each", "chord")),
    "pad3": ("Tidal glass, a triad", C.PRESET["Tidal glass"], TRIAD, 220.0, ("each", "chord")),
    "bass1": ("Round bass (Mono)", C.PRESET["Round bass"], [45], 110.0, ("chord",)),
    "brass3": ("Velocity brass, a triad", C.PRESET["Velocity brass"], TRIAD, 220.0, ("each", "chord")),
}
# name: (label, the prototype's environment)
VARIANTS = {
    "octy0": ("Octave (Y), crossfade", {"PROTO_TYPE": "octy", "PROTO_CURVE": 0}),
    "octy1": ("Octave (Y), moving fold line", {"PROTO_TYPE": "octy", "PROTO_CURVE": 1}),
    "octx0": ("Mirror X, crossfade", {"PROTO_TYPE": "octx", "PROTO_CURVE": 0}),
    "crush0": ("Crush, by bits, hard", {"PROTO_TYPE": "crush", "PROTO_CURVE": 0}),
    "crush1": ("Crush, even, hard", {"PROTO_TYPE": "crush", "PROTO_CURVE": 1}),
    "crushR": ("Crush, by bits, grid follows the note", {"PROTO_TYPE": "crush", "PROTO_CURVE": 0, "PROTO_REL": 1}),
    "crushS20": ("Crush, by bits, Soft 20", {"PROTO_TYPE": "crush", "PROTO_CURVE": 0, "PROTO_SOFT": 0.2}),
    "crushS40": ("Crush, by bits, Soft 40", {"PROTO_TYPE": "crush", "PROTO_CURVE": 0, "PROTO_SOFT": 0.4}),
    "fold": ("Fold (sine, follows the note)", {"PROTO_TYPE": "fold"}),
    "twist": ("Twist (follows the note)", {"PROTO_TYPE": "twist"}),
    "round": ("Round (new)", {"PROTO_TYPE": "round"}),
}
AMOUNTS = [0.15, 0.35, 0.6, 1.0]
MIX_AT = 0.35
MIXED = ["octy0", "octy1", "crush0", "crushR", "fold", "twist", "round"]
POWER = ["octy0", "crush0", "fold"]
ON = {"planeSnap": 5}   # turns the Plane on, so the core's switches see a bend; the type replaces Snap

def env_of(v, amount, mix=1.0, law="lin"):
    e = dict(VARIANTS[v][1]); e["PROTO_AMOUNT"] = amount
    if mix != 1: e["PROTO_MIX"] = mix; e["PROTO_LAW"] = law
    return e

def lines_of(sk, mode, plain=False, what="prelimit"):
    _, setup, notes, _, _ = SOUNDS[sk]
    patch = {} if plain else dict(ON, planeMode=mode)
    return C.held_lines(setup, patch, notes, what=what)

# ---------------------------------------------------------------- measuring

def measures(x, sk):
    f0, n = SOUNDS[sk][3], len(SOUNDS[sk][2])
    p = C.spectrum(x)
    out = {"loud": C.loud(x)}
    if n == 1:
        out["stair"] = C.stair(x, f0)["stair"]
        out.update(C.richness(x, f0, p=p))
    else:
        out["grit"] = C.chord(x, 220.0, TUNE3, p=p)
    return {k: round(v, 2) for k, v in out.items()}

def job(args):
    sk, mode, env = args
    x = C.render(lines_of(sk, mode, plain=env is None), "proto" if env else "stock", env)
    return measures(x, sk)

def plan():
    keys, jobs = [], []
    for sk, (_, _, _, _, modes) in SOUNDS.items():
        keys.append((sk, "plain", "-", 0, 1, "lin")); jobs.append((sk, "chord", None))
        for mode in modes:
            for v in VARIANTS:
                for a in AMOUNTS:
                    keys.append((sk, mode, v, a, 1, "lin")); jobs.append((sk, mode, env_of(v, a)))
            for v in MIXED:
                keys.append((sk, mode, v, MIX_AT, 0.5, "lin")); jobs.append((sk, mode, env_of(v, MIX_AT, 0.5)))
            for v in POWER:
                keys.append((sk, mode, v, MIX_AT, 0.5, "pow")); jobs.append((sk, mode, env_of(v, MIX_AT, 0.5, "pow")))
    return keys, jobs

def key_s(k): return "|".join(str(p) for p in k)

# ---------------------------------------------------------------- clips and figures

def drawn(sk, mode, env):
    """The figure the screen draws: the picture's first two lanes (layer A's pair after the plane;
    in Each note the hand's heard mix, which is what the screen draws there)."""
    lanes = C.render(lines_of(sk, mode, plain=env is None, what="lanes"), "proto" if env else "stock", env, record_lanes=True)
    return lanes[:, 0:2] + lanes[:, 2:4]

def figure(x, t=2.0, ms=12, points=180):
    seg = x[int(t * FS):int((t + ms / 1000) * FS)]
    seg = seg[::max(1, len(seg) // points)]
    return [[round(float(a), 3), round(float(b), 3)] for a, b in seg]

def clip_file(name, x):
    """A clip, matched in loudness (the held stretch at -20 dB RMS), 3.4 s, 64 kbps MP3."""
    y = C.normalise(x)[:int(3.4 * FS)]
    fade = int(0.03 * FS); y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    wav = os.path.join(C.BUILD, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def clip_plan():
    """Which renders get a clip and a figure (the rest are measured only), as (sound, mode, variant, amount, mix, law)."""
    want = []
    def main_mode(sk): return SOUNDS[sk][4][0]
    # the plain sound through the Plane at Amount 0 (an identity), so its figure is drawn as its row's are:
    # in Each note the screen draws the hand's heard mix, which without a bend it would not
    for sk in SOUNDS: want.append((sk, main_mode(sk), "zero", 0, 1, "lin"))
    for v in ["octy0", "octy1", "crush0", "crush1", "crushR", "fold", "twist", "round"]:
        for sk in SOUNDS:
            for a in AMOUNTS: want.append((sk, main_mode(sk), v, a, 1, "lin"))
    for v in ["octy0", "crush0", "fold", "twist", "round"]:
        for sk in ("saw3", "pad3", "brass3"):
            for a in (0.35, 1.0): want.append((sk, "chord", v, a, 1, "lin"))
    for v in ["crushS20", "crushS40"]:
        for sk in ("saw1", "saw3", "bass1", "brass3"):
            for a in (0.35, 0.6): want.append((sk, main_mode(sk), v, a, 1, "lin"))
        for a in (0.35, 0.6): want.append(("saw3", "chord", v, a, 1, "lin"))
    for a in (0.35, 0.6): want.append(("saw3", "chord", "crush0", a, 1, "lin"))
    for sk in SOUNDS:
        for a in (0.35, 1.0): want.append((sk, main_mode(sk), "octx0", a, 1, "lin"))
    for v in MIXED:
        for sk in ("saw3", "brass3"): want.append((sk, "each", v, MIX_AT, 0.5, "lin"))
    for v in POWER: want.append(("saw3", "each", v, MIX_AT, 0.5, "pow"))
    return list(dict.fromkeys(want))

def clip_job(k):
    sk, mode, v, a, mix, law = k
    env = None if v == "-" else {"PROTO_TYPE": "crush", "PROTO_AMOUNT": 0} if v == "zero" else env_of(v, a, mix, law)
    x = C.render(lines_of(sk, mode, plain=env is None), "proto" if env else "stock", env)
    name = "%s-%s-%s-%d-%d%s" % (sk, mode, v, round(a * 100), round(mix * 100), "p" if law == "pow" else "")
    one = len(SOUNDS[sk][2]) == 1
    return key_s(k), {"clip": clip_file(name, x), "fig": figure(drawn(sk, mode, env), ms=12 if one else 30)}

# ---------------------------------------------------------------- the Plane at rest, and Octave at 100 is today's Mirror Y

def checks():
    out = []
    for sk in ("saw1", "saw3", "brass3"):
        for mode in ("each", "chord"):
            l = C.held_lines(SOUNDS[sk][1], {"planeMirror": 2, "planeMode": mode}, SOUNDS[sk][2])
            today = C.raw_bytes(l, "stock")
            out.append({"what": "the copy with no type is the core: Mirror Y, %s, %s" % (SOUNDS[sk][0], mode),
                        "identical": today == C.raw_bytes(l, "proto")})
            lo = lines_of(sk, mode)
            for v in ("octy0", "octy1"):
                out.append({"what": "%s at Amount 100 is today's Mirror Y: %s, %s" % (VARIANTS[v][0], SOUNDS[sk][0], mode),
                            "identical": today == C.raw_bytes(lo, "proto", env_of(v, 1.0))})
    l = C.held_lines(OWNER, {}, [45, 69, 73])
    out.append({"what": "the copy with no type is the core: the owner's code, three notes",
                "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    return out

# ---------------------------------------------------------------- Custom (older sound): who would land there

DEFAULTS = {"planeMirror": 0, "planeLimit": 0, "planeRadius": 40, "planeTwist": 0, "planeSnap": 0, "planeSoft": 0}
TWINS = {"planeMirror": "bMirror", "planeLimit": "bLimit", "planeRadius": "bRadius", "planeTwist": "bTwist",
         "planeSnap": "bSnap", "planeSoft": "bPlaneSoft"}

def hand_uses(setup, b=False):
    get = (lambda k: setup.get(TWINS[k], setup.get(k, DEFAULTS[k]))) if b else (lambda k: setup.get(k, DEFAULTS[k]))
    u = {k: get(k) for k in DEFAULTS if get(k) not in (None, DEFAULTS[k])}
    if not u.get("planeLimit"): u.pop("planeRadius", None)
    mods = setup.get("modB" if b else "mod", "") or ""
    routed = sorted({d for d in ("gen.twist", "gen.radius") if d in mods})
    if routed: u["routed"] = routed
    return u

def lands(u):
    """Where a hand's Plane would load in the proposal: Off, a type exactly, or Custom."""
    if not u: return "Off"
    if u.get("routed") or u.get("planeSoft"): return "Custom"
    stages = [k for k in ("planeMirror", "planeLimit", "planeTwist", "planeSnap") if k in u]
    if len(stages) != 1: return "Custom"
    if stages == ["planeMirror"] and u["planeMirror"] == 2: return "Octave at 100"
    if stages == ["planeSnap"]: return "Crush at Snap %s's step" % u["planeSnap"]
    return "Custom"

def census():
    lib = json.load(open(os.path.join(C.CORE, "tests", "scenarios", "library-p8f.json")))
    sets = [("bank", n, s) for _, n, s in C.PRESETS] + [("bank", "the base", C.BASE)] \
        + [("corpus", e[0], e[1]) for sec in lib for e in sec[1]] + [("owner", "the owner's code", OWNER)]
    out = {"n": {"bank": len(C.PRESETS) + 1, "corpus": sum(len(sec[1]) for sec in lib), "owner": 1}, "rows": []}
    for where, name, s in sets:
        for b in (False, True):
            if b and not any(k in s for k in TWINS.values()) and not s.get("bPlane"): continue
            u = hand_uses(s, b)
            if not u: continue
            out["rows"].append({"where": where, "name": name + (" (B)" if b else ""), "uses": u, "lands": lands(u)})
    return out

# ---------------------------------------------------------------- cost

def cost():
    src = os.path.join(HERE, "bench.cpp"); exe = os.path.join(C.BUILD, "bench")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(C.CORE, "include"), "-I", HERE, src, "-o", exe], check=True)
    rows = {}
    for run in range(3):
        for t in ["", "octy", "crush", "fold", "twist", "round"]:
            env = dict(os.environ, PROTO_TYPE=t, PROTO_AMOUNT="0.35") if t else dict(os.environ)
            for line in subprocess.run([exe], env=env, capture_output=True, text=True, check=True).stdout.split("\n"):
                if line.strip():
                    name, ns = line.split()
                    rows.setdefault((t or "today") + ":" + name, []).append(float(ns))
    return {k: round(min(v), 2) for k, v in rows.items()}

def main():
    keys, jobs = plan()
    with Pool(4) as pool:
        res = pool.map(job, jobs)
        results = {key_s(k): r for k, r in zip(keys, res)}
        clips = dict(pool.map(clip_job, clip_plan()))
    out = {"sounds": {k: v[0] for k, v in SOUNDS.items()}, "variants": {k: v[0] for k, v in VARIANTS.items()},
           "amounts": AMOUNTS, "measures": results, "clips": clips, "checks": checks(), "census": census(), "cost": cost()}
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=0)
    print(len(results), "renders measured,", len(clips), "clips")

if __name__ == "__main__":
    main()
