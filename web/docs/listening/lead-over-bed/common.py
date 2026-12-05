"""What the lead-over-bed study shares: the core's render, the phrase, loudness and the mp3s.

The render is the instrument as the plugin and the site play it
(core/tests/tools/render_cpp.cpp, built here from core/include untouched), with
the two-second lead-in of the loop study's common.py so the bed meets its first
note with the screen drawn and Scan's table read. The piano prototypes are not
the core: piano_render.cpp renders them from piano.h, a study-only header.
"""
import base64, hashlib, json, math, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "leadoverbed")
CACHE = os.path.join(BUILD, "cache")
AUDIO = os.path.join(HERE, "audio")
for d in (BUILD, CACHE, AUDIO): os.makedirs(d, exist_ok=True)
FS = 48000
VERSION = 17
LEAD_S = 2.0

def newest(d):
    return max(os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs)

def build_one(out, src, include, extra=()):
    deps = max([os.path.getmtime(src), newest(include)] + [os.path.getmtime(e) for e in extra])
    if not os.path.exists(out) or os.path.getmtime(out) < deps:
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, "-I", HERE, src, "-o", out], check=True)
    return out

RENDER = build_one(os.path.join(BUILD, "render_stock"), os.path.join(CORE, "tests", "tools", "render_cpp.cpp"),
                   os.path.join(CORE, "include"))
PIANO = build_one(os.path.join(BUILD, "piano_render"), os.path.join(HERE, "piano_render.cpp"),
                  os.path.join(CORE, "include"), [os.path.join(HERE, "piano.h")])

def code_of(fields):
    return base64.b64encode(json.dumps(dict(fields, v=VERSION), separators=(",", ":")).encode()).decode().rstrip("=")

def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return {e[0]: e[1] for sec in lib for e in sec[1]}, base

PRESET, BASE = bank()

# The owner's bed, as they sent it (5 Dec), less the version, which code_of adds.
BED = {"shape": "sine", "oscScan": 60, "amp": 40, "cycles": "", "atk": 30, "dec": 600, "sus": 80, "rel": 800,
       "display": "xy", "persistence": "0.12", "timebase": 3, "midiMode": "poly", "soundWidth": 100,
       "pictureAmount": 0, "dl1.mix": 35, "ch1.mix": 30, "ph1.mix": 44, "rv1.mix": 15, "sp1.width": 150,
       "sp1.turn": 45, "sp1.swing": 200, "sp1.offset": 200}

# The phrase: a ii-V-I-VI in C, rootless left-hand voicings under a bass note, with a short line
# over the top, as a player comping would. (onset s, length s, key, velocity 0..127)
def phrase():
    n = []
    chords = [  # bass, then the voicing
        (0.0, [38], [53, 57, 60, 64], 72),        # Dm9: D2, F3 A3 C4 E4
        (2.0, [43], [53, 59, 64, 69], 78),        # G13: G2, F3 B3 E4 A4
        (4.0, [36], [52, 55, 59, 62], 66),        # Cmaj9: C2, E3 G3 B3 D4
        (6.0, [45], [55, 61, 65, 70], 84),        # A7alt: A2, G3 C#4 F4 Bb4
    ]
    for t, bass, v, vel in chords:
        for k in bass: n.append((t, 1.85, k, vel - 6))
        for i, k in enumerate(v): n.append((t + 0.012 * i, 1.8, k, vel - 4 * i % 9))
    line = [(0.75, 0.4, 76, 70), (1.25, 0.6, 74, 64), (2.75, 0.4, 77, 80), (3.25, 0.6, 76, 70),
            (4.75, 0.3, 74, 60), (5.1, 0.85, 71, 66), (6.5, 0.4, 73, 88), (7.0, 1.4, 74, 76)]
    n += line
    return sorted(n)

PHRASE_S = 10.0

def midi_lines(notes):
    ev = []
    for t, d, k, v in notes:
        ev.append((t, 1, k, v)); ev.append((t + d, 0, k, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    lines = []
    for t, on, k, v in ev:
        lines.append(["to", LEAD_S + t])
        lines.append(["midi", 0x90 if on else 0x80, k, v])
    return lines

def render(fields, notes, patch_lines=(), seconds=PHRASE_S, what="heard"):
    """The instrument on a setup, playing `notes`, recorded from the end of the lead-in: float64 (n, 2).
    `what` is "heard", or "prelimit" for the pair before the output limiter (the sums below are linear only there)."""
    lines = [["make", FS, code_of(fields)]] + [list(l) for l in patch_lines] + [["to", LEAD_S]]
    key = json.dumps([os.path.getmtime(RENDER), lines, notes, seconds, what])
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    audio = os.path.join(BUILD, "a-%s.f32" % tag); script = os.path.join(BUILD, "s-%s.txt" % tag)
    lines.append(["record", what, audio])
    lines += midi_lines(notes)
    lines.append(["to", LEAD_S + seconds])
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([RENDER, script], check=True, capture_output=True)
    x = np.fromfile(audio, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(audio); os.remove(script)
    np.save(cached, x)
    return x

def piano(model, notes, seconds=PHRASE_S, params=""):
    """A study prototype (piano.h) playing `notes`: float64 (n, 2)."""
    src = "\n".join("%r %r %d %d" % (t, d, k, v) for t, d, k, v in notes)
    key = json.dumps([os.path.getmtime(PIANO), model, src, seconds, params])
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, "p" + tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    out = os.path.join(BUILD, "p-%s.f32" % tag); script = os.path.join(BUILD, "p-%s.txt" % tag)
    with open(script, "w") as f: f.write(src + "\n")
    subprocess.run([PIANO, model, str(FS), str(seconds), script, out] + ([params] if params else []), check=True)
    x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    os.remove(out); os.remove(script)
    np.save(cached, x)
    return x

# Loudness: BS.1770's K weighting applied to the power spectrum (the two filters' magnitude, as the
# standard gives them at 48 kHz), both channels summed, ungated - the clips are a phrase long with no
# silence to gate out. A clip that is darker is not quietened for it, as a plain RMS would.
def _k_weight(f):
    def biquad_mag2(b, a, f):
        z = np.exp(-2j * np.pi * f / FS)
        return np.abs((b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)) ** 2
    shelf = biquad_mag2([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], f)
    hp = biquad_mag2([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621], f)
    return shelf * hp

def lufs(x):
    n = len(x); f = np.fft.rfftfreq(n, 1 / FS); w = _k_weight(f)
    p = 0.0
    for c in range(x.shape[1]):
        X = np.fft.rfft(x[:, c]); p += np.sum(w * np.abs(X) ** 2) * 2 / n / n
    return -0.691 + 10 * math.log10(max(p, 1e-30))

def match(x, target):
    return x * 10 ** ((target - lufs(x)) / 20)

def peak_db(x): return 20 * math.log10(max(np.max(np.abs(x)), 1e-12))

def write_mp3(name, y, fade=0.05):
    y = y.copy(); m = int(fade * FS); y[-m:] *= np.linspace(1, 0, m)[:, None]
    assert np.all(np.isfinite(y)), name
    pk = np.max(np.abs(y)); assert pk < 1.0, "%s clips at %.2f" % (name, pk)
    wav = os.path.join(BUILD, name + ".wav")
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "128k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name
