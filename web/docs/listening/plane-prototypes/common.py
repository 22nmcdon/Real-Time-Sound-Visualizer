"""What every part of the Plane prototypes study shares: the renders and the measures.

Copied from the Plane and Space study (claude/plane-space-study, web/docs/listening/plane-space/common.py),
which copied the sound audit's; this study's own measures are at the end.

The measures are the sound audit's (web/docs/listening/sound-audit/, the
claude/sound-audit branch at 254c025), copied here line for line rather than
imported, since that branch is not this one's and its render.py builds its own
renderers on import: `power`, `spectra_1hz` and `db` from render.py, `stair`,
`comb` and `chord` from follow.py. Where this study adds a measure it is below
them, with what it reads; validate.py null-tests every one.
"""
import base64, hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B

ROOT, CORE, BUILD = B.ROOT, B.CORE, B.BUILD
RENDER = B.build()
FS = 48000
HELD_ON, HELD_OFF, HELD_END = 0.2, 3.2, 4.2
CACHE_DIR = os.path.join(BUILD, "cache-lead")
os.makedirs(CACHE_DIR, exist_ok=True)

# ---------------------------------------------------------------- the sounds

def code_of(fields):
    return base64.b64encode(json.dumps(dict({"v": 15}, **fields), separators=(",", ":")).encode()).decode().rstrip("=")

def decode(code):
    return json.loads(base64.b64decode(code + "=" * (-len(code) % 4)))

def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return [(sec[0], e[0], e[1]) for sec in lib for e in sec[1]], base

PRESETS, BASE = bank()
PRESET = {name: setup for _, name, setup in PRESETS}

# ---------------------------------------------------------------- the lead-in (2 Dec, claude/turning-fifths-start)
# Every script runs the instrument LEAD_S seconds before its first moment, recording from there, so a
# note meets the instrument as a player's does: with the screen drawn and Scan's table read. Made 0.2 s
# before its first note, a render played each note's first 54 ms as the plain shape at full level and then
# Scan's first table, read off a half-drawn figure: a blip and a gulp the instrument rarely plays
# (web/docs/listening/turning-fifths-start/ on that branch). Only "to" moves; a reading's "at" is LEAD_S late.
LEAD_S = 2.0

def lead_in(lines):
    out = [list(lines[0]), ["to", LEAD_S]]
    for l in lines[1:]:
        out.append(["to", LEAD_S + l[1]] if l[0] == "to" else list(l))
    return out

def _scan_read_by(lead):
    """Whether Scan has a table at Turning fifths' first note, the instrument made `lead` s before 0.2 s."""
    path = os.path.join(BUILD, "lead-check-%d.txt" % os.getpid())
    L = [["make", FS, code_of(dict(BASE, **PRESET["Turning fifths"]))], ["to", lead + 0.2], ["read", "table"]]
    with open(path, "w") as f: f.write("\n".join(json.dumps(l) for l in L) + "\n")
    out = subprocess.run([RENDER["stock"], path], check=True, capture_output=True).stdout.decode()
    os.remove(path)
    return any(l.startswith("table A") and l.split()[2] != "-" for l in out.splitlines())

# The check, and its null: with the lead the table is there; without it, it is not.
assert _scan_read_by(LEAD_S), "the lead-in leaves Scan unread at the first note"
assert not _scan_read_by(0), "the lead-in's null: a render made 0.2 s before its note should find Scan unread"

# ---------------------------------------------------------------- rendering

def held_lines(setup, patch, notes, on=HELD_ON, off=HELD_OFF, end=HELD_END, what="prelimit"):
    return [["make", FS, code_of(setup), patch], ["record", what, None], ["to", on]] \
        + [["midi", 0x90, n, 100] for n in notes] + [["to", off]] + [["midi", 0x80, n, 0] for n in notes] \
        + [["to", end], ["record", what]]

def render(lines, renderer="proto", env=None, record_lanes=False):
    """One render: the script's recorded pair as float64 (n, 2), cached on disk by everything that
    decides it - the renderer's binary, the script and the prototype's environment."""
    env = {k: str(v) for k, v in (env or {}).items()}
    binary = RENDER[renderer]
    key = json.dumps([os.path.getmtime(binary), lines, sorted(env.items()), record_lanes])
    tag = hashlib.sha1(key.encode()).hexdigest()[:20]
    cached = os.path.join(CACHE_DIR, tag + ".npy")
    if os.path.exists(cached): return np.load(cached)
    # the process in the names: two workers asked the same render must not share (or delete) one file
    script, audio = os.path.join(BUILD, "s-%s-%d.txt" % (tag, os.getpid())), os.path.join(BUILD, "a-%s-%d.f32" % (tag, os.getpid()))
    out = []
    for l in lead_in(lines):
        l = list(l)
        if l[0] == "record" and len(l) == 3: l[2] = audio
        out.append(l)
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in out) + "\n")
    full = dict(os.environ); [full.pop(k, None) for k in list(full) if k.startswith("PROTO_")]
    full.update(env)
    subprocess.run([binary, script], check=True, capture_output=True, env=full)
    width = 6 if record_lanes else 2
    x = np.fromfile(audio, dtype=np.float32).reshape(-1, width).astype(np.float64)
    os.remove(script); os.remove(audio)
    np.save(cached + ".%d.npy" % os.getpid(), x); os.replace(cached + ".%d.npy" % os.getpid(), cached)
    return x

def raw_bytes(lines, renderer, env=None, what="prelimit"):
    """The recorded file's bytes, uncached: the to-the-bit comparisons read these."""
    tag = hashlib.sha1((renderer + json.dumps(lines) + json.dumps(env)).encode()).hexdigest()[:20]
    script, audio = os.path.join(BUILD, "b-%s.txt" % tag), os.path.join(BUILD, "b-%s.f32" % tag)
    with open(script, "w") as f:
        f.write("\n".join(json.dumps([l[0], l[1], audio] if l[0] == "record" and len(l) == 3 else l) for l in lead_in(lines)) + "\n")
    full = dict(os.environ); [full.pop(k, None) for k in list(full) if k.startswith("PROTO_")]
    full.update({k: str(v) for k, v in (env or {}).items()})
    subprocess.run([RENDER[renderer], script], check=True, capture_output=True, env=full)
    b = open(audio, "rb").read()
    os.remove(script); os.remove(audio)
    return b

# ---------------------------------------------------------------- the audit's measures, copied

def db(x, floor=1e-7): return float(10 * np.log10(max(x, floor)))

def power(seg, nfft=None):
    w = np.hanning(len(seg))
    return sum(np.abs(np.fft.rfft(seg[:, c] * w, nfft)) ** 2 for c in range(seg.shape[1]))

def spectra_1hz(x, rate, t0, t1):
    n = int(rate)
    out = []
    s = int(t0 * rate)
    while s + n <= int(t1 * rate):
        out.append(power(x[s:s + n]))
        s += n // 2
    return out

NULL = False      # validate.py's nulls set these, as follow.py's --null and --null-high did
NULL_HIGH = False
def jump_k(): return 1e9 if NULL else 0 if NULL_HIGH else 3

def stair(x, f0, t0=HELD_ON + 0.7, t1=HELD_OFF):
    best = None
    for c in range(x.shape[1]):
        got = stair_one(x[int(t0 * FS):int(t1 * FS), c], f0)
        if got and (best is None or got["stair"] > best["stair"]): best = got
    return best or {"stair": -60.0, "flatrun": 0.0, "jumps": 0.0}

def stair_one(s, f0):
    a = np.abs(np.diff(s))
    n = len(a)
    if n < 64: return None
    pad = np.pad(a, 8, mode="edge")
    k = np.zeros(17); k[0:6] = 1; k[11:17] = 1
    ctx = np.convolve(pad, k / 12, "valid")
    peak = np.ones(n, bool)
    for d in (1, 2):
        peak &= a >= np.concatenate([a[d:], np.zeros(d)])
        peak &= a >= np.concatenate([np.zeros(d), a[:-d]])
    size = np.convolve(np.pad(a, 2), np.ones(5), "valid")
    jump = peak & (a >= jump_k() * ctx + 1e-12)
    # The nulls made outright here, where the audit's set the threshold to 1e9: on an exact
    # staircase the context three to eight samples away is nought, so 1e9 times it still let
    # every jump through, and the 8-level sine read -28 under its own null (validate.py found it).
    if NULL: jump[:] = False
    if NULL_HIGH: jump = peak.copy()
    P = FS / f0
    out_s, out_f, out_j = [], [], []
    k0 = 0
    while (k0 + 1) * P <= n:
        lo, hi = int(round(k0 * P)), int(round((k0 + 1) * P))
        k0 += 1
        seg = s[lo:hi + 1]
        p2p = seg.max() - seg.min()
        tv = a[lo:hi].sum()
        if p2p < 1e-4 or tv <= 0: continue
        at = np.nonzero(jump[lo:hi] & (size[lo:hi] >= 0.01 * p2p))[0]
        js = size[lo:hi][at]
        if len(at) > 2:
            run = np.diff(np.concatenate([at, [at[0] + (hi - lo)]]))
            keep = np.argsort(js)[::-1][2:]
            e2 = (js[keep] ** 2 * run[keep]).sum() / (12 * (hi - lo))
            out_s.append(20 * np.log10(max(np.sqrt(e2) / p2p, 1e-3)))
        else:
            out_s.append(-60.0)
        out_f.append(float(np.mean(a[lo:hi] < 0.1 * tv / (hi - lo))))
        out_j.append(len(js))
    if not out_s: return {"stair": -60.0, "flatrun": 0.0, "jumps": 0.0}
    return {"stair": float(np.median(out_s)), "flatrun": float(np.median(out_f)), "jumps": float(np.median(out_j))}

def comb(n, fs, skirt=False):
    on = np.zeros(n, bool)
    for f in fs:
        for k in range(1, int(20000 / f) + 1):
            c = k * f
            w = min(26, max(8, 0.012 * c)) if skirt else 3
            on[max(0, int(round(c - w))):int(round(c + w)) + 1] = True
    return on

def chord(x, f1, f2s, t0=HELD_ON + 0.7, t1=HELD_OFF, p=None):
    """The audit's Chord grit: the share of a held chord's energy off every note's harmonics, dB.
    Generalised from the audit's two notes to any number (`f2s` a list of candidate tunings, each a
    tuple of the notes over the first), which at two notes is the audit's function exactly."""
    if p is None: p = np.mean(spectra_1hz(x, FS, t0, t1), axis=0)
    fr = np.arange(len(p))
    band = (fr >= 20) & (fr <= 20000)
    tot = p[band].sum()
    if tot <= 1e-20: return -60.0
    cands = [c if isinstance(c, tuple) else (c,) for c in f2s]
    f2 = max(cands, key=lambda c: p[band & comb(len(p), (f1,) + c)].sum())
    off = band & ~comb(len(p), (f1,) + f2, skirt=True)
    if NULL: off[:] = False
    if NULL_HIGH: off = band
    return db(p[off].sum() / tot, 1e-6)

# ---------------------------------------------------------------- this study's own

def spectrum(x, t0=HELD_ON + 0.7, t1=HELD_OFF):
    return np.mean(spectra_1hz(x, FS, t0, t1), axis=0)

def above(x, hz=10000, t0=HELD_ON + 0.7, t1=HELD_OFF, p=None):
    """The share of the held sound's energy above `hz` (both ears' powers, as the audit's
    spectra), in dB: where a corner's harmonics are, and the first thing Soft should take."""
    if p is None: p = spectrum(x, t0, t1)
    fr = np.arange(len(p)); band = (fr >= 20) & (fr <= 20000)
    tot = p[band].sum()
    if NULL: return -60.0
    if NULL_HIGH: return 0.0
    return db(p[band & (fr >= hz)].sum() / max(tot, 1e-30), 1e-6)

def alias1(x, f0, t0=HELD_ON + 0.7, t1=HELD_OFF, p=None):
    """Aliasing on one held note: the share off the note's own harmonic comb (the audit's chord
    measure with one note). A stage that is a function of the figure turns a figure that repeats
    into one that repeats, so all it makes is the note's harmonics - except what folds back past
    the oversampler's Nyquist, which lands between them (96 kHz is not a multiple of 220 Hz).
    The loop's own movement smears the harmonics, and the comb's skirt allows it."""
    return chord(x, f0, [()], t0, t1, p)

def richness(x, f0, t0=HELD_ON + 0.7, t1=HELD_OFF, p=None):
    """How rich one held note is: its harmonics' energy over the fundamental's, in dB (a sine
    about -60 or less, a saw about +2.1), and its spectral centroid in harmonics."""
    if p is None: p = spectrum(x, t0, t1)
    fr = np.arange(len(p))
    def at(k): return p[max(0, int(round(k * f0)) - 3):int(round(k * f0)) + 4].sum()
    h1 = at(1); rest = sum(at(k) for k in range(2, int(20000 / f0) + 1))
    band = (fr >= 20) & (fr <= 20000)
    cen = (fr[band] * p[band]).sum() / max(p[band].sum(), 1e-30) / f0
    return {"rich": db(rest / max(h1, 1e-30), 1e-6), "centroid": float(cen)}

def loud(x, t0=HELD_ON + 0.7, t1=HELD_OFF):
    seg = x[int(t0 * FS):int(t1 * FS)]
    return db(np.mean(seg ** 2), 1e-12)

def mono_loss(x, ref=None, t0=HELD_ON + 0.7, t1=HELD_OFF):
    """What the mono sum loses: the sum's level against the two ears' powers added, in dB
    (nought for a mono signal; -3 for two unrelated channels; -inf for opposite ones), and,
    given the source before the move, how far this move moved that."""
    seg = x[int(t0 * FS):int(t1 * FS)]
    m = (seg[:, 0] + seg[:, 1]) ** 2
    own = db(np.mean(m) / max(2 * np.mean(seg[:, 0] ** 2 + seg[:, 1] ** 2), 1e-30), 1e-9)
    if ref is None: return own
    return own - mono_loss(ref, None, t0, t1)

def correlation(x, t0=HELD_ON + 0.7, t1=HELD_OFF):
    seg = x[int(t0 * FS):int(t1 * FS)]
    a, b = seg[:, 0] - seg[:, 0].mean(), seg[:, 1] - seg[:, 1].mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0

def added(x, ref, t0=HELD_ON + 0.7, t1=HELD_OFF):
    """New partials: the energy the moved sound has farther than 3 Hz from anything the source had
    (a bin within 60 dB of the source's loudest), as a share of the whole, in dB (the floor -90).
    A linear time-invariant move can make a partial louder or quieter, in one ear or both, but
    cannot put energy where there was none; a non-linear stage does, and a move that varies in
    time puts sidebands round each partial at its own rate - inside 3 Hz for anything slower than
    a Spin of 1.5 Hz, which `added` therefore does not count, and the page says so. (Until 30 Nov
    this counted any bin 1 dB louder, which read Width 150's louder side as an addition.)"""
    p = spectrum(x, t0, t1); q = spectrum(ref, t0, t1)
    fr = np.arange(len(p)); band = (fr >= 20) & (fr <= 20000)
    had = q > 1e-6 * q[band].max()
    near = np.convolve(had.astype(float), np.ones(7), "same") > 0
    new = band & ~near
    if NULL: new[:] = False
    if NULL_HIGH: new = band.copy()
    return db(p[new].sum() / max(p[band].sum(), 1e-30), 1e-9)

def comb_change(x, ref, f0s, t0=HELD_ON + 0.7, t1=HELD_OFF):
    """How far the mono sum's partials move: the mono sum's power at every harmonic of the notes
    within 40 dB of the loudest, moved against the source's, and the largest change in dB (a
    notch a Haas offset cuts, a harmonic a turn cancels). Nought for a move the mono sum cannot hear."""
    m = lambda y: np.stack([y.sum(1), y.sum(1)], 1)
    p = spectrum(m(x), t0, t1); q = spectrum(m(ref), t0, t1)
    def at(s, f): return s[max(0, int(round(f)) - 3):int(round(f)) + 4].sum()
    hs = sorted({round(k * f, 3) for f in f0s for k in range(1, int(20000 / f) + 1)})
    top = max(at(q, h) for h in hs)
    worst = 0.0
    for h in hs:
        a, b = at(q, h), at(p, h)
        if a < 1e-4 * top: continue
        d = 10 * np.log10(max(b, 1e-30) / a)
        if NULL: d = 0.0
        if abs(d) > abs(worst): worst = d
    return float(max(-60.0, worst)) if not NULL_HIGH else -60.0

def normalise(x, to=-20.0, t0=HELD_ON + 0.7, t1=HELD_OFF):
    """Matched in loudness for listening: the held stretch's RMS at `to` dBFS, peaks under -1."""
    g = 10 ** ((to - loud(x, t0, t1)) / 20)
    y = x * g
    pk = np.abs(y).max()
    if pk > 0.89: y *= 0.89 / pk
    return y
