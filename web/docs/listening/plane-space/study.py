"""The Plane and Space study (30 Nov): render and measure everything the page shows.

    python3 web/docs/listening/plane-space/validate.py   the measures' checks and nulls, first
    python3 web/docs/listening/plane-space/study.py      render, measure: results.json, audio/
    python3 web/docs/listening/plane-space/page.py       the page, index.html, from results.json

Everything is rendered by the core offline (core/tests/tools/render_cpp.cpp),
built twice by build.py: the core as it is ("stock") and the copy that hears
proto.h ("proto"). Each part below is a function writing its piece of
results.json. Nothing in the instrument changes.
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
A3, F0 = 57, 220.0
DYAD, TRIAD = [57, 61], [57, 61, 64]
# the chord's candidate tunings, just and equal; the measure takes whichever holds more of the energy
TUNE = {1: [()], 2: [(275.0,), (F0 * 2 ** (4 / 12),)], 3: [(275.0, 330.0), (F0 * 2 ** (4 / 12), F0 * 2 ** (7 / 12))]}

SOURCES = {
    "sine": ("The base (a sine)", dict(C.BASE)),
    "saw": ("The base with Saw", dict(C.BASE, shape="ramp")),
    "brass": ("Velocity brass (bank)", dict(C.PRESET["Velocity brass"])),
}
STAGES = ["mirror", "clip", "fold", "twist", "snap"]
STAGE_NAME = {"mirror": "Mirror (Both)", "clip": "Clip", "fold": "Fold", "twist": "Twist 50", "snap": "Snap 5"}
NOTES = {"note": [A3], "dyad": DYAD, "triad": TRIAD}

def radius_for(src):
    """Half the single note's reach (the 95th percentile of its distance from the centre), as a
    knob position: so Clip and Fold act on one note, and more on a chord, whatever its size."""
    y = C.render(C.held_lines(SOURCES[src][1], {}, [A3]), "stock")
    seg = y[int(1.0 * FS):int(3.2 * FS)]
    return max(2, int(round(50 * np.percentile(np.hypot(seg[:, 0], seg[:, 1]), 95))))

def stage_patch(stage, src):
    r = RADIUS[src]
    return {"mirror": {"planeMirror": 3}, "clip": {"planeLimit": 1, "planeRadius": r}, "fold": {"planeLimit": 2, "planeRadius": r},
            "twist": {"planeTwist": 50}, "snap": {"planeSnap": 5}}[stage]

RADIUS = {}

def env_of(mode, soft=0, extra=None):
    e = {"PROTO_MODE": mode}
    if soft: e["PROTO_SOFT"] = soft
    e.update(extra or {})
    return e

# ---------------------------------------------------------------- measuring one render

def measures(x, n_notes):
    p = C.spectrum(x)
    out = {"loud": round(C.loud(x), 2), "above": round(C.above(x, p=p), 2)}
    if n_notes == 1:
        out["alias"] = round(C.alias1(x, F0, p=p), 2)
        out.update({k: round(v, 2) for k, v in C.richness(x, F0, p=p).items()})
    else:
        out["grit"] = round(C.chord(x, F0, TUNE[n_notes], p=p), 2)
    out["stair"] = round(C.stair(x, F0)["stair"], 2) if n_notes == 1 else None
    return out

def job(args):
    setup, patch, notes, env, renderer = args
    x = C.render(C.held_lines(setup, patch, notes), renderer, env)
    return measures(x, len(notes))

def renderer_of(move):
    return "swing" if move.endswith("swing") else "proto"

def drawn(setup, patch, notes, env, renderer="proto"):
    """The figure the screen draws: the picture's first two lanes (layer A's pair after the plane),
    not the heard pair, which the Width makes from the same voices apart from it."""
    lines = C.held_lines(setup, patch, notes, what="lanes")
    lanes = C.render(lines, renderer, env, record_lanes=True)
    return lanes[:, 0:2] + lanes[:, 2:4]

def figure(x, t=2.0, ms=36, points=700):
    """The X-Y figure of `ms` from `t`: the left across, the right up, as the screen draws them."""
    seg = x[int(t * FS):int((t + ms / 1000) * FS)]
    step = max(1, len(seg) // points)
    seg = seg[::step]
    return [[round(float(a), 4), round(float(b), 4)] for a, b in seg]

def clip_file(name, x):
    """A clip, matched in loudness (the held stretch at -20 dB RMS), 64 kbps MP3 as the audit's."""
    y = C.normalise(x)[:int(3.6 * FS)]
    wav = os.path.join(C.BUILD, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

# ---------------------------------------------------------------- 0. the prototype at rest is the Plane

def at_rest():
    """Chord at Soft 0 against the core as it is, byte for byte, on every stage, source and chord;
    and Each note on one note against Chord, where the two should be one voice through one bend."""
    rows = []
    for src in SOURCES:
        for stage in STAGES + ["owner"]:
            if stage == "owner" and src != "sine": continue
            for nn, notes in NOTES.items():
                setup = OWNER if stage == "owner" else SOURCES[src][1]
                patch = {} if stage == "owner" else stage_patch(stage, src)
                ns = ([45, 69, 73] if nn != "note" else [45]) if stage == "owner" else notes
                l = C.held_lines(setup, patch, ns)
                a = C.raw_bytes(l, "stock"); b = C.raw_bytes(l, "proto", {"PROTO_MODE": "chord", "PROTO_SOFT": 0})
                row = {"src": "owner" if stage == "owner" else src, "stage": stage, "notes": nn, "identical": a == b}
                if nn == "note" and stage != "owner":
                    e = C.raw_bytes(l, "proto", {"PROTO_MODE": "each"})
                    xa = np.frombuffer(a, np.float32).reshape(-1, 2).astype(float)
                    xe = np.frombuffer(e, np.float32).reshape(-1, 2).astype(float)
                    d = np.abs(xa - xe).max(axis=1)
                    differ = np.nonzero(d)[0]
                    row["each_identical"] = a == e
                    row["each_samples_differ"] = int(len(differ))
                    row["each_first_differs_s"] = round(float(differ[0] / FS), 4) if len(differ) else None
                    row["each_max_db"] = round(20 * np.log10(max(d.max(), 1e-30) / max(np.abs(xa).max(), 1e-30)), 1) if len(differ) else None
                rows.append(row)
    return rows

# ---------------------------------------------------------------- 1. Chord against Each note

def part1(pool):
    keys, jobs = [], []
    for src, (_, setup) in SOURCES.items():
        for nn, notes in NOTES.items():
            keys.append((src, "off", nn, "chord")); jobs.append((setup, {}, notes, env_of("chord"), "proto"))
            for stage in STAGES:
                for mode in ("chord", "each"):
                    if nn == "note" and mode == "each": continue  # one voice: the same (at_rest holds it)
                    keys.append((src, stage, nn, mode)); jobs.append((setup, stage_patch(stage, src), notes, env_of(mode), "proto"))
    got = pool.map(job, jobs)
    res = {"|".join(k): v for k, v in zip(keys, got)}
    # pictures and clips: the dyad's figure and the triad's sound, each source, stage and mode
    pics, clips = {}, {}
    for src, (_, setup) in SOURCES.items():
        for stage in ["off"] + STAGES:
            for mode in (("chord",) if stage == "off" else ("chord", "each")):
                patch = {} if stage == "off" else stage_patch(stage, src)
                pics["%s|%s|%s" % (src, stage, mode)] = figure(drawn(setup, patch, DYAD, env_of(mode)))
                t = C.render(C.held_lines(setup, patch, TRIAD), "proto", env_of(mode))
                clips["%s|%s|%s" % (src, stage, mode)] = clip_file("p1-%s-%s-%s" % (src, stage, mode), t)
            if stage != "off":
                pics["%s|%s|note" % (src, stage)] = figure(drawn(setup, stage_patch(stage, src), [A3], env_of("chord")), ms=12)
        pics["%s|off|note" % src] = figure(drawn(setup, {}, [A3], env_of("chord")), ms=12)
    return {"measures": res, "pictures": pics, "clips": clips, "radius": RADIUS}

def cost():
    """bench.cpp on this machine: the Plane's step and one voice's bend, ns a sample."""
    out = os.path.join(C.BUILD, "bench")
    subprocess.run(["g++", "-std=c++20", "-O2", "-I", os.path.join(C.CORE, "include"), "-I", HERE,
                    os.path.join(HERE, "bench.cpp"), "-o", out], check=True)
    runs = []
    for _ in range(3):  # the median of three, since the machine is shared
        lines = subprocess.run([out], check=True, capture_output=True, text=True).stdout.split("\n")
        runs.append({(int(l.split()[0]), l.split()[1]): [float(v) for v in l.split()[2:]] for l in lines if l.strip()})
    rows = []
    for k in runs[0]:
        v = np.median([r[k] for r in runs], axis=0)
        rows.append({"factor": k[0], "stage": k[1], "plane_ns": round(v[0], 1), "voice_ns": round(v[1], 1), "voice_soft_ns": round(v[2], 1)})
    return rows

# ---------------------------------------------------------------- 2. Soft

SOFTS = [0, 0.3, 0.6, 1.0]

def part2(pool):
    keys, jobs = [], []
    for src, (_, setup) in SOURCES.items():
        for stage in STAGES:
            for s in SOFTS:
                keys.append((src, stage, s, "note", "chord", 2)); jobs.append((setup, stage_patch(stage, src), [A3], env_of("chord", s), "proto"))
                for mode in ("chord", "each"):
                    keys.append((src, stage, s, "dyad", mode, 2)); jobs.append((setup, stage_patch(stage, src), DYAD, env_of(mode, s), "proto"))
                    if src == "saw":
                        # at 1x, no oversampling: whether Soft could pay for Each note's cost
                        keys.append((src, stage, s, "dyad", mode, 1))
                        jobs.append((setup, dict(stage_patch(stage, src), planeOS=1), DYAD, env_of(mode, s), "proto"))
                if src == "saw":
                    keys.append((src, stage, s, "note", "chord", 1))
                    jobs.append((setup, dict(stage_patch(stage, src), planeOS=1), [A3], env_of("chord", s), "proto"))
    got = pool.map(job, jobs)
    res = {"|".join(str(v) for v in k): r for k, r in zip(keys, got)}
    pics, clips = {}, {}
    for stage in STAGES:
        for s in SOFTS:
            for mode in ("chord", "each"):
                x = C.render(C.held_lines(SOURCES["saw"][1], stage_patch(stage, "saw"), DYAD), "proto", env_of(mode, s))
                pics["saw|%s|%s|%s" % (stage, s, mode)] = figure(drawn(SOURCES["saw"][1], stage_patch(stage, "saw"), DYAD, env_of(mode, s)))
                clips["saw|%s|%s|%s" % (stage, s, mode)] = clip_file("p2-saw-%s-%d-%s" % (stage, int(s * 100), mode), x)
    return {"measures": res, "pictures": pics, "clips": clips, "curves": curves()}

def curves():
    """Each stage's curve at each Soft, drawn on one axis, by proto.h's own arithmetic (a tiny
    program over bendPoint, so the drawing is the function heard, not a copy of it)."""
    src = os.path.join(C.BUILD, "curves.cpp")
    open(src, "w").write(r'''#include <cstdio>
#include "proto.h"
int main() {
  const double softs[] = { 0, 0.3, 0.6, 1.0 };
  for (int st = 0; st < 5; st++) for (double s : softs) {
    std::printf("%d %g", st, s);
    for (int i = 0; i <= 200; i++) {
      const double v = -1 + 2.0 * i / 200;
      proto::Bend b; b.soft = s; b.radius = 0.4;
      double x = v, y = 0;
      if (st == 0) b.mirror = 1;
      if (st == 1) b.limit = 1;
      if (st == 2) b.limit = 2;
      if (st == 3) { b.twist = 3.14159265358979; x = v; y = 0.0; }
      if (st == 4) b.snap = 2.0 / 32 * 4;   // Snap's step drawn four times larger, so the steps can be seen
      proto::bendPoint(b, x, y);
      std::printf(" %.5f", st == 3 ? std::atan2(y, x) / 3.14159265358979 : x);
    }
    std::printf("\n");
  }
}
''')
    out = os.path.join(C.BUILD, "curves")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", HERE, src, "-o", out], check=True)
    rows = {}
    for l in subprocess.run([out], check=True, capture_output=True, text=True).stdout.split("\n"):
        if not l.strip(): continue
        v = l.split()
        rows["%s|%s" % (STAGES[int(v[0])], float(v[1]))] = [float(a) for a in v[2:]]
    return rows

# ---------------------------------------------------------------- 3. Space

def space_env(width=1, turn=0, spin=0, offset=0, cross=0, safe=0, spread=None):
    e = {"PROTO_SPACE": "%g,%g,%g,%g,%g,%g" % (width, turn, spin, offset, cross, safe)}
    return e

MOVES = [
    ("none", "As it is", {}),
    ("turn22", "Turn 22.5", dict(turn=22.5)), ("turn45", "Turn 45", dict(turn=45)), ("turn90", "Turn 90", dict(turn=90)),
    ("turn45safe", "Turn 45, mono-safe", dict(turn=45, safe=1)), ("turn90safe", "Turn 90, mono-safe", dict(turn=90, safe=1)),
    ("spin01", "Spin 0.1 Hz", dict(spin=0.1)), ("spin05", "Spin a bar at 120 (0.5 Hz)", dict(spin=0.5)),
    ("spin05safe", "Spin 0.5 Hz, mono-safe", dict(spin=0.5, safe=1)),
    # the safe reading recommended, on its own renderer (proto.h's PROTO_SAFE_SWING): Turn held within +-45, Spin a sine swing
    ("turn45swing", "Turn 45, held", dict(turn=45, safe=1)), ("turn90swing", "Turn 90, held at 45", dict(turn=90, safe=1)),
    ("spin05swing", "Spin 0.5 Hz, a swing", dict(spin=0.5, safe=1)),
    ("width0", "Width 0", dict(width=0)), ("width50", "Width 50", dict(width=0.5)), ("width150", "Width 150", dict(width=1.5)),
    ("crossplain", "Crossfeed 50, plain (no filter, no delay)", None),
    ("cross50", "Crossfeed 50, headphone (700 Hz, 0.3 ms)", dict(cross=0.5)),
    ("offset05", "Offset 0.5 ms", dict(offset=0.5)), ("offset2", "Offset 2 ms", dict(offset=2)), ("offset10", "Offset 10 ms", dict(offset=10)),
]
SPACE_SOURCES = {
    "saw": ("Saw, one note", SOURCES["saw"][1], [A3]),
    "brass": ("Velocity brass, one note", SOURCES["brass"][1], [A3]),
    "chord": ("Saw, A3 and its third", SOURCES["saw"][1], DYAD),
    # Width 0 by the setup needs Draw width on: the heard Width is otherwise the player's, no setup's
    "mono": ("Saw at Width 0 (a line: both ears one signal)", dict(SOURCES["saw"][1], widthDrawn=True, soundWidth=0), [A3]),
}

def plain_cross(x, c=0.5):
    """A crossfeed of the plain other channel, worked here from the render: L + cR, R + cL, over 1 + c."""
    return np.stack([(x[:, 0] + c * x[:, 1]) / (1 + c), (x[:, 1] + c * x[:, 0]) / (1 + c)], 1)

def part3():
    res, pics, clips = {}, {}, {}
    for sk, (_, setup, notes) in SPACE_SOURCES.items():
        ref = C.render(C.held_lines(setup, {}, notes), "proto", {"PROTO_MODE": "chord"})
        for mk, _, args in MOVES:
            if args is None: x = plain_cross(ref)
            elif not args: x = ref
            else: x = C.render(C.held_lines(setup, {}, notes), renderer_of(mk), dict(space_env(**args), PROTO_MODE="chord"))
            mono_ref = np.stack([ref.sum(1), ref.sum(1)], 1); mono_x = np.stack([x.sum(1), x.sum(1)], 1)
            res["%s|%s" % (sk, mk)] = {
                "mono": round(C.mono_loss(x), 2), "mono_moved": round(C.mono_loss(x, ref), 2),
                "corr": round(C.correlation(x), 3), "loud": round(C.loud(x) - C.loud(ref), 2),
                "added": round(C.added(x, ref), 1),
                "comb": round(C.comb_change(x, ref, [F0] if len(notes) == 1 else [F0, 275.0, F0 * 2 ** (4 / 12)]), 1),
                "grit": round(C.chord(x, F0, TUNE[len(notes)]), 1),
            }
            if sk in ("saw", "chord", "mono") and args is not None:
                envm = dict(space_env(**args), PROTO_MODE="chord") if args else {"PROTO_MODE": "chord"}
                pics["%s|%s" % (sk, mk)] = figure(drawn(setup, {}, notes, envm, renderer_of(mk)), ms=12 if len(notes) == 1 else 36)
            if sk == "chord" and mk in ("none", "turn45", "turn90", "spin05", "spin05swing", "width0", "width150", "cross50", "offset2", "offset10"):
                clips["%s|%s" % (sk, mk)] = clip_file("p3-%s-%s" % (sk, mk), x)
            if sk == "mono" and mk in ("none", "turn90", "turn90swing", "spin05", "spin05swing", "offset2", "offset10"):
                clips["%s|%s" % (sk, mk)] = clip_file("p3-%s-%s" % (sk, mk), x)
                m = np.stack([x.sum(1), x.sum(1)], 1) / 2
                clips["%s|%s|mono" % (sk, mk)] = clip_file("p3-%s-%s-mono" % (sk, mk), m)
    # spread by pitch: what it would be, as one number the page states (no render: it is a gain a voice)
    return {"measures": res, "pictures": pics, "clips": clips}

# ---------------------------------------------------------------- 4. Space and the loop

RATE, N, GAP = 48000, 4096, 12000
HOLD, AFTER = 10.0, 4.5
MOMENTS = (1.0, 1.5)
_f = np.arange(N // 2) * 44100 / N
BAND = np.full(N // 2, -1)
BAND[1:] = np.where(_f[1:] >= 40, np.minimum(47, np.floor(np.log2(np.maximum(_f[1:], 1e-9) / 40) * 5)), -1)
HANN = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / (N - 1))

def hspec(p):
    """honestytest.py's spectrum (forty-eight fifth-octave bands from 40 Hz, each band's share as an
    amplitude), of a power spectrum already summed over whatever channels are read."""
    bands = np.bincount(BAND[BAND >= 0].astype(int), weights=p[BAND >= 0], minlength=48)
    total = bands.sum()
    return np.sqrt(bands / total) if total > 0 else bands

def pw(x): return np.abs(np.fft.fft(x * HANN)[:N // 2]) ** 2

def moving(sig_fn, n_samples, on):
    """Every quarter second from the key, the distance between a window and the one GAP before."""
    out = []
    for k in range(1, int(RATE * (HOLD + AFTER)) // GAP + 1):
        end, t = on + k * GAP, k * GAP / RATE
        if end > n_samples: break
        a, b = sig_fn(end - N - GAP, end - GAP), sig_fn(end - N, end)
        move = 0.0 if k == 1 else float(np.sqrt(((b - a) ** 2).sum()))
        out.append({"t": t, "phase": "held" if t <= HOLD else "after", "move": move})
    return out

def summary(out):
    held = [s["move"] for s in out if s["phase"] == "held"]
    ts = [s["t"] for s in out if s["phase"] == "held"]
    early = [m for m, t in zip(held, ts) if 0.3 <= t < 2.0]
    late = [m for m, t in zip(held, ts) if t >= HOLD - 3.0]
    return {"early": float(np.mean(early)) if early else 0.0, "late": float(np.mean(late)) if late else 0.0,
            "most": max([m for m, t in zip(held, ts) if t >= 0.5] or [0.0])}

def loop_run(setup, notes, env, at, renderer="proto"):
    lines = [["make", RATE, C.code_of(setup), {}], ["record", "lanes", None], ["to", at]] + [["midi", 0x90, n, 100] for n in notes] \
        + [["to", at + HOLD]] + [["midi", 0x80, n, 0] for n in notes] + [["to", at + HOLD + AFTER + 0.1], ["record", "lanes"]]
    lanes = C.render(lines, renderer, env, record_lanes=True)
    heard_lines = [l if l[0] != "record" else (["record", "heard", None] if len(l) == 3 else ["record", "heard"]) for l in lines]
    heard = C.render(heard_lines, renderer, env)
    on = int(round(at * RATE))
    left = lanes[:, 0] + lanes[:, 2]                     # the suite's probe: the picture's left lane, a split's two summed
    both = (lanes[:, 0] + lanes[:, 2], lanes[:, 1] + lanes[:, 3])
    return {
        "suite": summary(moving(lambda a, b: hspec(pw(left[a:b])), len(left), on)),
        # the picture's two lanes, their powers added: a turn of the pair leaves this alone, so what it reads is the sound changing
        "picture": summary(moving(lambda a, b: hspec(pw(both[0][a:b]) + pw(both[1][a:b])), len(left), on)),
        # and what is heard, both ears' powers added: the claim a heading makes
        "heard": summary(moving(lambda a, b: hspec(pw(heard[a:b, 0]) + pw(heard[a:b, 1])), len(heard), on)),
    }

def verdict(m):
    if m["most"] < 0.005: return "Still"
    if m["early"] >= 0.008 and m["late"] <= 0.015 and m["late"] <= m["early"] / 2: return "Settled"
    if m["late"] >= 0.019: return "Breathing"
    return "between"

LOOP_SETUPS = {
    "loop": ("The base with Scan 60 and Picture 80", dict(C.BASE, oscScan=60, pictureAmount=80), [60]),
    "brass": ("Velocity brass as shipped (Settled: Scan 20, Picture 0)", dict(C.PRESET["Velocity brass"]), [60]),
    "open": ("The base, loop open (Scan 0, Picture 0): the null", dict(C.BASE), [60]),
}
LOOP_MOVES = [("none", {}), ("spin01", dict(spin=0.1)), ("spin05", dict(spin=0.5)), ("spin05safe", dict(spin=0.5, safe=1)), ("spin05swing", dict(spin=0.5, safe=1)),
              ("turn45", dict(turn=45)), ("offset2", dict(offset=2)), ("offset10", dict(offset=10)), ("width150", dict(width=1.5))]

def loop_job(args):
    sk, mk = args
    _, setup, notes = LOOP_SETUPS[sk]
    mv = dict(LOOP_MOVES)[mk]
    env = dict(space_env(**mv), PROTO_MODE="chord") if mv else {"PROTO_MODE": "chord"}
    runs = [loop_run(setup, notes, env, at, renderer_of(mk)) for at in MOMENTS]
    out = {}
    for what in ("suite", "picture", "heard"):
        ms = [r[what] for r in runs]
        out[what] = {"early": round(max(m["early"] for m in ms), 4), "late": round(max(m["late"] for m in ms), 4),
                     "most": round(max(m["most"] for m in ms), 4), "verdicts": [verdict(m) for m in ms]}
    return out

def turn_job(args):
    """Today's Turn (the screen's rotate, -50 to 50 for a whole turn either way): does it reach what
    Scan reads? The heard pair at rotate 0 against rotate R, over the held note: how far apart their
    spectra are (honestytest's distance, between the two renders at the same moment) and the most
    sample difference. Nought to the bit means the Turn never reached the sound."""
    sk, rot = args
    _, setup, notes = LOOP_SETUPS[sk]
    lines = lambda r: [["make", RATE, C.code_of(dict(setup, rotate=r)), {}], ["record", "heard", None], ["to", 1.0]] \
        + [["midi", 0x90, n, 100] for n in notes] + [["to", 6.0]] + [["midi", 0x80, n, 0] for n in notes] + [["to", 6.5], ["record", "heard"]]
    a = C.render(lines(0), "stock"); b = C.render(lines(rot), "stock")
    on = int(1.0 * RATE)
    d = []
    for k in range(2, 20):
        e = on + k * GAP
        sa = hspec(pw(a[e - N:e, 0]) + pw(a[e - N:e, 1])); sb = hspec(pw(b[e - N:e, 0]) + pw(b[e - N:e, 1]))
        d.append(float(np.sqrt(((sa - sb) ** 2).sum())))
    return {"identical": bool(np.array_equal(a, b)), "max_diff": float(np.abs(a - b).max()), "spectral": round(float(np.mean(d)), 4),
            "loud_a": round(C.loud(a, 2, 6), 2), "loud_b": round(C.loud(b, 2, 6), 2)}

def part4(pool):
    keys = [(s, m) for s in LOOP_SETUPS for m, _ in LOOP_MOVES]
    got = pool.map(loop_job, keys)
    tk = [(s, r) for s in ("loop", "brass", "open") for r in (12.5, 25, -25)]
    tg = pool.map(turn_job, tk)
    # the loop's own chaos for the same sounds: the key 3 ms later, aligned, as the Turn's null
    null = {sk: land_null(sk) for sk in ("loop", "brass")}
    # the owner's own code: the Turn there, with its Scan of 100 and Picture 96
    return {"moves": {"%s|%s" % k: v for k, v in zip(keys, got)}, "turn": {"%s|%s" % k: v for k, v in zip(tk, tg)},
            "turn_null_land3ms": null}

def land_null(sk):
    _, setup, notes = LOOP_SETUPS[sk]
    lines = lambda at: [["make", RATE, C.code_of(dict(setup, rotate=0)), {}], ["record", "heard", None], ["to", at]] \
        + [["midi", 0x90, n, 100] for n in notes] + [["to", at + 5.0]] + [["midi", 0x80, n, 0] for n in notes] + [["to", at + 5.5], ["record", "heard"]]
    a = C.render(lines(1.0), "stock"); b = C.render(lines(1.003), "stock")[144:]
    on, d = int(1.0 * RATE), []
    for k in range(2, 20):
        e = on + k * GAP
        sa = hspec(pw(a[e - N:e, 0]) + pw(a[e - N:e, 1])); sb = hspec(pw(b[e - N:e, 0]) + pw(b[e - N:e, 1]))
        d.append(float(np.sqrt(((sa - sb) ** 2).sum())))
    return round(float(np.mean(d)), 4)

# ---------------------------------------------------------------- 5. what the changes would do to existing setups

OWNER = None   # read from owner-code.txt, which the parent session handed over (not in the bank)

PLANE_FIELDS = ["planeMirror", "planeLimit", "planeRadius", "planeTwist", "planeSnap", "planeScaleX", "planeScaleY", "planeShear",
                "planeOS", "bPlane", "planeTurn", "rotate", "widthDrawn", "soundWidth"]
DEFAULTS = {"planeMirror": 0, "planeLimit": 0, "planeRadius": 40, "planeTwist": 0, "planeSnap": 0, "planeScaleX": 100,
            "planeScaleY": 100, "planeShear": 0, "planeOS": 2, "bPlane": False, "planeTurn": 0, "rotate": 0, "widthDrawn": False, "soundWidth": 50}

def census():
    """Which setups use which of the Plane's fields away from their defaults: the bank, the old
    library kept as a corpus, and the owner's code."""
    lib = json.load(open(os.path.join(C.CORE, "tests", "scenarios", "library-p8f.json")))
    corpus = [(sec[0], e[0], e[1]) for sec in lib for e in sec[1]]
    def uses(setup):
        return {k: setup[k] for k in PLANE_FIELDS if k in setup and setup[k] != DEFAULTS[k]
                and not (k == "planeRadius" and not setup.get("planeLimit")) and not (k == "planeOS" and not any(setup.get(f) for f in ("planeMirror", "planeLimit", "planeTwist", "planeSnap")))
                and not (k == "soundWidth" and not setup.get("widthDrawn"))}
    out = {"bank": [], "corpus": [], "owner": uses(OWNER), "bank_n": len(C.PRESETS), "corpus_n": len(corpus)}
    for _, name, setup in C.PRESETS:
        u = uses(setup)
        if u: out["bank"].append({"name": name, "uses": u})
    for _, name, setup in corpus:
        u = uses(setup)
        if u: out["corpus"].append({"name": name, "uses": u})
    return out

def distance(a, b, t0=1.2, t1=3.2):
    """How far two renders of the same playing are apart: honestytest's spectral distance between
    them, window by window at the same moments, the mean; and their loudness, dB."""
    d = []
    for e in range(int(t0 * RATE) + N, int(t1 * RATE), GAP):
        sa = hspec(pw(a[e - N:e, 0]) + pw(a[e - N:e, 1])); sb = hspec(pw(b[e - N:e, 0]) + pw(b[e - N:e, 1]))
        d.append(float(np.sqrt(((sa - sb) ** 2).sum())))
    return round(float(np.mean(d)), 4), round(C.loud(b, t0, t1) - C.loud(a, t0, t1), 2)

def part5():
    out = {"census": census(), "owner": {}}
    notes = [45, 69, 73, 76]                       # a bass in the lower hand and a triad in the upper
    lines = C.held_lines(OWNER, {}, notes)
    today = C.render(lines, "stock")
    out["owner"]["today_bytes_equal_chord"] = C.raw_bytes(lines, "stock") == C.raw_bytes(lines, "proto", {"PROTO_MODE": "chord"})
    variants = {
        "chord": {"PROTO_MODE": "chord"},
        "linear_after": {"PROTO_MODE": "chord", "PROTO_LINEAR_AFTER": 1},
        "each": {"PROTO_MODE": "each"},
        "each_soft30": {"PROTO_MODE": "each", "PROTO_SOFT": 0.3},
        "chord_soft30": {"PROTO_MODE": "chord", "PROTO_SOFT": 0.3},
    }
    # the nulls: today against itself a moment later (the loop's own chaos) and a different chord
    late = C.render(C.held_lines(OWNER, {}, notes, on=C.HELD_ON + 0.003), "stock")
    out["owner"]["null_land3ms"] = distance(today, late)
    out["owner"]["null_other_chord"] = distance(today, C.render(C.held_lines(OWNER, {}, [45, 69, 72, 76]), "stock"))
    out["owner"]["today_grit"] = round(C.chord(today, 110.0, [(220 * 2 ** (12 / 12), 220 * 2 ** (16 / 12), 220 * 2 ** (19 / 12)),
                                                          (440.0, 550.0, 660.0)]), 1)
    clips = {"today": clip_file("p5-owner-today", today)}
    for k, env in variants.items():
        x = C.render(lines, "proto", env)
        out["owner"][k] = {"distance": distance(today, x),
                           "grit": round(C.chord(x, 110.0, [(440 * 2 ** (0 / 12), 440 * 2 ** (4 / 12), 440 * 2 ** (7 / 12)), (440.0, 550.0, 660.0)]), 1)}
        if k in ("linear_after", "each", "each_soft30"): clips[k] = clip_file("p5-owner-" + k, x)
    out["owner"]["clips"] = clips
    # the same comparisons with the loop open (Scan 0, Picture 0), where the loop's chaos is not there
    # to hide a change: what each change does to the Plane's own part of the sound
    still = dict(OWNER, oscScan=0, pictureAmount=0)
    sl = C.held_lines(still, {}, notes)
    base = C.render(sl, "stock")
    out["owner"]["open_null_land3ms"] = distance(base, C.render(C.held_lines(still, {}, notes, on=C.HELD_ON + 0.003), "stock"))
    out["owner"]["open"] = {k: distance(base, C.render(sl, "proto", env)) for k, env in variants.items()}
    out["owner"]["pictures"] = {"today": figure(drawn(OWNER, {}, notes, {"PROTO_MODE": "chord"}), ms=40),
                                "each": figure(drawn(OWNER, {}, notes, variants["each"]), ms=40)}
    return out

# ---------------------------------------------------------------- run

def main():
    global OWNER
    OWNER = C.decode(open(os.path.join(HERE, "owner-code.txt")).read().strip())
    for src in SOURCES: RADIUS[src] = radius_for(src)
    results = {"radius": RADIUS}
    results["at_rest"] = at_rest(); print("at rest", sum(r["identical"] for r in results["at_rest"]), "/", len(results["at_rest"]))
    with Pool(3) as pool:
        results["part1"] = part1(pool); print("part 1")
        results["cost"] = cost(); print("cost")
        results["part2"] = part2(pool); print("part 2")
        results["part3"] = part3(); print("part 3")
        results["part4"] = part4(pool); print("part 4")
    results["part5"] = part5(); print("part 5")
    json.dump(results, open(os.path.join(HERE, "results.json"), "w"), separators=(",", ":"))

if __name__ == "__main__":
    main()
