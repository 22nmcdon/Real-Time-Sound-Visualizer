"""What the rotary speaker's study shares: the two programs, the sounds, and the readings.

The source sounds are the instrument's own, rendered by the core (render_cpp, as
built, nothing patched) and recorded before the limiter, which is where a rack
module hears them; then they go through the prototype (rotary.h, by rotary_cli).
The render's lead-in is the loop study's, as every study since has used it
(web/docs/listening/scan-string/common.py): the instrument runs two seconds before
the first note so a note meets a drawn screen.
"""
import base64, hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "rotary")
CACHE = os.path.join(BUILD, "cache")
os.makedirs(CACHE, exist_ok=True)
FS = 48000
VERSION = 17
LEAD_S = 2.0


def newest(*paths):
    return max(os.path.getmtime(p) for p in paths)


def build():
    """Both programs, rebuilt when their sources are newer."""
    out = {}
    render = os.path.join(BUILD, "render_cpp")
    src = os.path.join(CORE, "tests", "tools", "render_cpp.cpp")
    inc = os.path.join(CORE, "include", "scope")
    deps = max(newest(src), max(newest(os.path.join(inc, f)) for f in os.listdir(inc)))
    if not os.path.exists(render) or os.path.getmtime(render) < deps:
        subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(CORE, "include"), src, "-o", render], check=True)
    out["render"] = render
    cli = os.path.join(BUILD, "rotary_cli")
    deps = newest(os.path.join(HERE, "rotary.h"), os.path.join(HERE, "rotary_cli.cpp"))
    if not os.path.exists(cli) or os.path.getmtime(cli) < deps:
        subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-include", "algorithm",
                        os.path.join(HERE, "rotary_cli.cpp"), "-o", cli], check=True)
    out["cli"] = cli
    return out


EXE = build()


def code_of(fields):
    return base64.b64encode(json.dumps(dict(fields, v=VERSION), separators=(",", ":")).encode()).decode().rstrip("=")


def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return {e[0]: e[1] for sec in lib for e in sec[1]}, base


PRESET, BASE = bank()


def preset(name, **over):
    return {**BASE, **PRESET[name], **over}


# ---------------------------------------------------------------- the core's renders
def core_render(setup, events, end):
    """The instrument playing `events` ((seconds, [midi bytes]) from the first note's
    moment), recorded before its limiter, as float64 (n, 2) from that moment. Cached."""
    key = json.dumps([os.path.getmtime(EXE["render"]), setup, events, end], sort_keys=True)
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, "core-" + tag + ".npy")
    if os.path.exists(cached):
        return np.load(cached)
    audio, script = (os.path.join(BUILD, "%s-%s.%s" % (p, tag, x)) for p, x in (("a", "f32"), ("s", "txt")))
    L = [["make", FS, code_of(setup)], ["to", LEAD_S], ["record", "prelimit", audio]]
    for t, m in sorted(events, key=lambda e: (e[0], e[1][0] == 0x90)):
        L += [["to", round(LEAD_S + t, 5)], ["midi", *m]]
    L += [["to", LEAD_S + end], ["record", "prelimit"]]
    with open(script, "w") as f:
        f.write("\n".join(json.dumps(l) for l in L) + "\n")
    subprocess.run([EXE["render"], script], check=True, capture_output=True)
    x = np.fromfile(audio, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    for p in (audio, script):
        os.remove(p)
    np.save(cached, x)
    return x


def held(notes, on=0.1, off=None, vel=96):
    return [(on, [0x90, n, vel]) for n in notes] + ([(off, [0x80, n, 0]) for n in notes] if off else [])


def line(notes, step, start=0.1, legato=0.95, vel=96):
    ev = []
    for i, n in enumerate(notes):
        if n is None:
            continue
        t = start + i * step
        ev += [(t, [0x90, n, vel]), (t + step * legato, [0x80, n, 0])]
    return ev


# ---------------------------------------------------------------- the prototype
def rotary(x, settings=None, changes=None):
    """A pair through the prototype: `settings` a dict of Settings' fields, `changes`
    a list of (seconds, field, value) applied at those moments."""
    args = ["%s=%s" % (k, float(v)) for k, v in (settings or {}).items()]
    args += ["@%s:%s=%s" % (t, k, float(v)) for t, k, v in (changes or [])]
    tag = hashlib.sha1((json.dumps(args) + str(x.shape) + hashlib.sha1(np.ascontiguousarray(x).tobytes()).hexdigest()
                        + str(newest(EXE["cli"]))).encode()).hexdigest()[:20]
    cached = os.path.join(CACHE, "rot-" + tag + ".npy")
    if os.path.exists(cached):
        return np.load(cached)
    a, b = (os.path.join(BUILD, "%s-%s.f32" % (p, tag)) for p in ("i", "o"))
    x.astype(np.float32).tofile(a)
    subprocess.run([EXE["cli"], a, b] + args, check=True)
    y = np.fromfile(b, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    for p in (a, b):
        os.remove(p)
    np.save(cached, y)
    return y


def stereo(m):
    return np.stack([m, m], axis=1)


def sine(hz, seconds, amp=0.3):
    t = np.arange(int(seconds * FS)) / FS
    return amp * np.sin(2 * np.pi * hz * t)


def pink(seconds, seed=1, amp=0.1):
    """Pink noise by shaping white in the frequency domain: power falling 3 dB an octave."""
    n = int(seconds * FS)
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / FS)
    spec[1:] /= np.sqrt(f[1:])
    spec[0] = 0
    y = np.fft.irfft(spec, n)
    return amp * y / np.sqrt((y ** 2).mean())


# ---------------------------------------------------------------- readings
def analytic(x):
    n = len(x)
    X = np.fft.fft(x)
    h = np.zeros(n)
    h[0] = 1
    if n % 2 == 0:
        h[n // 2] = 1
        h[1:n // 2] = 2
    else:
        h[1:(n + 1) // 2] = 2
    return np.fft.ifft(X * h)


def smooth(x, hz):
    """A zero-phase lowpass by the FFT, a raised-cosine edge an octave wide at hz."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / FS)
    w = np.clip((np.log2(2 * hz / np.maximum(f, 1e-9))), 0, 1)
    w = 0.5 - 0.5 * np.cos(np.pi * w)
    w[0] = 1
    return np.fft.irfft(X * w, n)


def envelope(x, hz=60):
    return smooth(np.abs(analytic(x)), hz)


def inst_freq(x, hz=60):
    """The instantaneous frequency of a tone, smoothed to `hz`."""
    a = analytic(x)
    ph = np.unwrap(np.angle(a))
    f = np.gradient(ph) * FS / (2 * np.pi)
    return smooth(f, hz)


def biquad_response(b, a, f):
    z = np.exp(-2j * np.pi * f / FS)
    return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)


K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
K2 = ([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621])


def lufs(y):
    """Integrated loudness, ITU-R BS.1770-4: K-weighted (here through the filters'
    response in the frequency domain), 400 ms blocks at 75 per cent overlap, gated
    at -70 LUFS and then 10 LU under the ungated mean."""
    n = len(y)
    f = np.fft.rfftfreq(n, 1 / FS)
    H = biquad_response(*K1, f) * biquad_response(*K2, f)
    z = [np.fft.irfft(np.fft.rfft(y[:, c]) * H, n) for c in range(y.shape[1])]
    blk, hop = int(0.4 * FS), int(0.1 * FS)
    ms = []
    for s in range(0, n - blk + 1, hop):
        ms.append(sum((zc[s:s + blk] ** 2).mean() for zc in z))
    ms = np.array(ms)
    L = -0.691 + 10 * np.log10(np.maximum(ms, 1e-20))
    g = ms[L > -70]
    if not len(g):
        return -100.0
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = ms[(L > -70) & (L > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean()))


THIRDS = 1000 * 2 ** (np.arange(-15, 13) / 3)   # 31.5 Hz to 16 kHz


def third_octaves(x, nfft=8192):
    """Welch's power, half-overlapped Hann windows, summed in third-octave bands."""
    w = np.hanning(nfft)
    segs = [x[s:s + nfft] * w for s in range(0, len(x) - nfft + 1, nfft // 2)]
    p = np.mean([np.abs(np.fft.rfft(s)) ** 2 for s in segs], axis=0)
    f = np.fft.rfftfreq(nfft, 1 / FS)
    out = []
    for fc in THIRDS:
        lo, hi = fc / 2 ** (1 / 6), fc * 2 ** (1 / 6)
        out.append(p[(f >= lo) & (f < hi)].sum())
    return np.array(out)


def mono_deficit(y):
    """The mono test (the research's 1(d)): over the run, each third-octave band's
    power of (L + R) / 2 against the mean of L's and R's, in dB; the worst band's
    deficit (positive: the mono fold is quieter there) and every band's."""
    pm = third_octaves((y[:, 0] + y[:, 1]) / 2)
    ps = (third_octaves(y[:, 0]) + third_octaves(y[:, 1])) / 2
    d = 10 * np.log10(ps / np.maximum(pm, 1e-30))
    return float(d.max()), d


# The honesty measure (web/tests/honestytest.py), as it reads a held sound: both
# channels' last 4096 samples, Hann-windowed, in forty-eight fifth-of-an-octave bands
# from 40 Hz labelled at 44.1 kHz, the powers added, each band's share as an
# amplitude; the movement is the distance between a window and the one a quarter
# second before it.
HN = 4096
HGAP = 12000
_hann = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(HN) / (HN - 1))
_f = np.arange(HN // 2) * 44100 / HN
_band = np.full(HN // 2, -1)
_band[1:] = np.where(_f[1:] >= 40, np.minimum(47, np.floor(np.log2(np.maximum(_f[1:], 1e-9) / 40) * 5)), -1)


def _spec(x, y):
    p = np.abs(np.fft.fft(x * _hann)[:HN // 2]) ** 2 + np.abs(np.fft.fft(y * _hann)[:HN // 2]) ** 2
    bands = np.bincount(_band[_band >= 0].astype(int), weights=p[_band >= 0], minlength=48)
    t = bands.sum()
    return np.sqrt(bands / t) if t > 0 else bands


def movement(y, start, end):
    """The mean of honestytest's movement readings every quarter second between
    `start` and `end` seconds."""
    out = []
    k = int(start * FS) + HN + HGAP
    while k <= int(end * FS):
        w, v = y[k - HN - HGAP:k, 0], y[k - HN - HGAP:k, 1]
        out.append(float(np.sqrt(((_spec(w[HGAP:], v[HGAP:]) - _spec(w[:HN], v[:HN])) ** 2).sum())))
        k += HGAP
    return float(np.mean(out)) if out else 0.0


def tilt(y, win=0.01):
    """The figure's principal axis on the X-Y screen, in degrees from the diagonal,
    each `win` seconds: the angle of the larger eigenvector of the pair's covariance."""
    n = int(win * FS)
    out = []
    for s in range(0, len(y) - n + 1, n):
        a, b = y[s:s + n, 0], y[s:s + n, 1]
        cxx, cyy, cxy = (a * a).mean(), (b * b).mean(), (a * b).mean()
        ang = 0.5 * np.degrees(np.arctan2(2 * cxy, cxx - cyy))
        out.append(ang - 45)
    return np.array(out)


def write_mp3(path, y, gain=1.0):
    raw = path + ".f32"
    (np.clip(y * gain, -1, 1)).astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(FS), "-ac", "2", "-i", raw,
                    "-codec:a", "libmp3lame", "-b:a", "160k", path], check=True)
    os.remove(raw)
