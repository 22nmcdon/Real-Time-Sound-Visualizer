"""The loop study (2 Dec): ways the picture could act back on the sound, round 1.

    python3 web/docs/listening/loop-study/study.py    render, measure: results.json, audio/
    python3 web/docs/listening/loop-study/page.py     the page, index.html

Four questions, each heard in the whole instrument through build.py's patched
copy of the core (proto.h says what each prototype is), today's sound through
the core as it is:

  memory    what the Picture's Memory should push: the old Twist (today), nothing,
            the Plane type's own amount, or a swing of the pair's angle (Space's Swing)
  kinetics  the phosphor's fade law, heard back through Scan and the picture stage
  string    Scan String: Scan's reading drives a slow ring of masses, and the table is the ring
  touch     Beam (a speed limit) and Gravity (a well at the centre) in every mode

Every clip is matched in loudness (-20 dB RMS over its phrase, the Orbit study's
rule), so a candidate is chosen by what it does, not by its level.
"""
import json, os, shutil, subprocess, sys, time, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

AUDIO = os.path.join(HERE, "audio")
FS = C.FS
P, BASE = C.PRESET, C.BASE
TAIL = 2.0

# ---------------------------------------------------------------- sounds, by what each question needs
def preset(name, **over): return {**BASE, **P[name], **over}
SOUND = {
    "fifths": ("Turning fifths", preset("Turning fifths"), "Breathing: a sine, Scan 60, Picture 48"),
    "harmonic": ("Harmonic tone", preset("Harmonic tone"), "Breathing: the base sine at Picture 96 with Swell"),
    "tidal": ("Tidal glass", preset("Tidal glass"), "Breathing: a wavetable through phaser and reverb, Scan 55, Picture 80"),
    "crossed": ("Crossed hands", preset("Crossed hands"), "Breathing: two sines, each hand's Scan reading the other's picture"),
    "slowpad": ("Slow pad", preset("Slow pad"), "Breathing: a filtered ramp, Scan 60, Picture 100"),
    "basspad": ("Bass under the pad", preset("Bass under the pad"), "Breathing: a split, ramps both"),
    "felt": ("Felt piano", preset("Felt piano"), "Settled: a filtered triangle, Scan 22, Picture 0"),
    "organ": ("Drawbar organ", preset("Drawbar organ"), "Settled: drawbars, Scan 14, Picture 0"),
    "felt60": ("Felt piano at Picture 60", preset("Felt piano", pictureAmount=60), "the Settled piano with the Picture turned up to its slider's start"),
    "organ60": ("Drawbar organ at Picture 60", preset("Drawbar organ", pictureAmount=60), "the organ with the Picture turned up to its slider's start"),
    "sine": ("A sine", dict(BASE), "the base: the plain sine, Poly, Scan off, Picture 0"),
    "sinescan": ("A sine with Scan", dict(BASE, oscScan=60, pictureAmount=50), "the base sine with Scan 60 and Picture 50, so the loop runs on a sine"),
}
BREATHING = ["fifths", "harmonic", "tidal", "crossed", "slowpad", "basspad"]

# ---------------------------------------------------------------- phrases: (on, off, note, velocity), pedal moves, the end
def held():
    return [(0.2, 11.5, n, 85) for n in (57, 64, 69, 72)], [], 11.5
def pedal():
    ev, ped = [], [(0.1, 127), (5.9, 0), (6.0, 127), (11.6, 0)]
    for i, n in enumerate((57, 60, 64, 67, 72)): ev.append((0.3 + i * 0.45, 0.3 + i * 0.45 + 0.3, n, 70 + 8 * i))
    for i, n in enumerate((53, 57, 60, 65, 69)): ev.append((6.1 + i * 0.45, 6.1 + i * 0.45 + 0.3, n, 70 + 8 * i))
    return ev, ped, 11.6
def phrase():
    """Am, F, C, G twice, a chord every 1.4 s: repeating, so Memory gathers as it would on a loop."""
    chords = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]] * 2
    return [(0.2 + i * 1.4, 0.2 + (i + 1) * 1.4 - 0.1, n, 80) for i, ch in enumerate(chords) for n in ch], [], 0.2 + 8 * 1.4
def short():
    """The ladders': a chord struck and held, let go."""
    return [(0.2, 3.2, n, 90) for n in (57, 64, 69)], [], 3.2
def lone():
    return [(0.2, 3.2, 69, 90)], [], 3.2
def touch():
    """The Touch family's: a chord soft, middling and hard, then a tune of single notes soft to hard."""
    ev, t = [], 0.2
    for v in (40, 80, 120):
        ev += [(t, t + 1.1, n, v) for n in (57, 64, 69)]; t += 1.3
    for n, v in ((69, 40), (72, 60), (76, 80), (74, 100), (72, 120), (69, 127)):
        ev.append((t, t + 0.45, n, v)); t += 0.5
    return ev, [], t
def dynamics():
    ev, t = [], 0.2
    for v in (30, 60, 90, 127):
        ev.append((t, t + 0.8, 69, v)); t += 1.0
    return ev, [], t
PHRASE = {"held": held, "pedal": pedal, "phrase": phrase, "short": short, "lone": lone, "touch": touch, "dynamics": dynamics}
PHRASE_NAME = {"held": "an A minor chord held eleven seconds", "pedal": "a sustain-pedal passage: A minor then F, broken under the pedal",
               "phrase": "Am, F, C, G twice, a chord every 1.4 s", "short": "a chord struck, held three seconds, let go",
               "lone": "one A held three seconds", "touch": "a chord soft, middling and hard, then a tune soft to hard",
               "dynamics": "one A four times, soft to hard"}

def script(sound, phrase, mode=None, reads=None, every=None):
    ev, ped, end = PHRASE[phrase]()
    setup = dict(SOUND[sound][1])
    if mode: setup["midiMode"] = mode
    L = [["make", FS, C.code_of(setup)], ["record", "prelimit", None]]
    if every: L.append(["every", every[0]] + every[1])
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev] + \
           [(t, 2, (0xB0, 64, v)) for t, v in ped]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", end + TAIL]]
    if reads: L.append(["read"] + reads)
    L.append(["record", "prelimit"])
    return L, end + TAIL

def render(sound, phrase, env=None, mode=None):
    L, end = script(sound, phrase, mode)
    return C.render(L, "proto" if env else "stock", env or None), end

# ---------------------------------------------------------------- measures
def bands(x, t0, t1):
    """Third-octave band energies, 100 Hz to 12 kHz, over a stretch, both ears: the phrase's colour."""
    seg = x[int(t0 * FS):int(t1 * FS)]
    n = 8192
    acc = 0
    for i in range(0, max(1, len(seg) - n), n // 2):
        w = np.hanning(n)
        acc = acc + sum(np.abs(np.fft.rfft(seg[i:i + n, c] * w)) ** 2 for c in range(2))
    fr = np.fft.rfftfreq(n, 1 / FS)
    edges = 100 * 2 ** (np.arange(0, 21) / 3)
    return np.array([acc[(fr >= a) & (fr < b)].sum() for a, b in zip(edges[:-1], edges[1:])])

def colour_dist(a, b, t0, t1):
    """How much of the power moved between third-octave bands from one render to the other, in dB of
    the whole: each render's bands taken against its own total (so a level change alone moves nothing),
    and half the summed absolute difference of the shares - nought dB is all of it, -20 dB a hundredth.
    Phase-blind, so a loop that diverges in detail but not in colour reads low where a sample difference
    would read as everything; and a band far under the rest counts only by its power, so a partial
    appearing 50 dB down reads -50 dB, not as fifty decibels of colour."""
    A, B = bands(a, t0, t1), bands(b, t0, t1)
    A, B = A / A.sum(), B / B.sum()
    return C.db(np.abs(A - B).sum() / 2, 1e-12)

def diff_db(a, b, ref, t0, t1, lag=0):
    i0, i1 = int(t0 * FS), int(t1 * FS)
    d = a[i0:i1] - b[i0 + lag:i1 + lag]
    return round(C.db(np.mean(d ** 2) / max(np.mean(ref[i0:i1] ** 2), 1e-30), 1e-15), 1)

def aligned(a, b, t0, t1, most=80):
    """The difference with b moved by the lag that makes it least, and that lag: a latency taken out."""
    best = None
    for lag in range(-most, most + 1):
        d = diff_db(a, b, a, t0, t1, lag)
        if best is None or d < best[0]: best = (d, lag)
    return best

def place_range(x, t0, t1, win=0.25):
    """How far the sound's place moves over a stretch: the angle atan2(right, left) of each quarter
    second's RMS, in degrees (45 the middle), its least and greatest. A swing reads as a range."""
    a = []
    for t in np.arange(t0, t1 - win, win):
        seg = x[int(t * FS):int((t + win) * FS)]
        l, r = np.sqrt(np.mean(seg[:, 0] ** 2)), np.sqrt(np.mean(seg[:, 1] ** 2))
        a.append(float(np.degrees(np.arctan2(r, l))))
    return [round(min(a), 1), round(max(a), 1)]

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "s-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "48k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def gain_for(x, end):
    g = 10 ** ((-20 - C.loud(x, 0.2, end)) / 20)
    pk = np.abs(x * g).max()
    return g * (0.89 / pk if pk > 0.89 else 1)

def hz(n): return 440 * 2 ** ((n - 69) / 12)

def off_harmonic(x, notes, t0, t1, keep=40):
    """The share of a stretch's power that lies on no harmonic of the notes sounding, in dB: on a chord,
    what a bend of the sum adds between the notes (intermodulation, the grit)."""
    seg = x[int(t0 * FS):int(t1 * FS)]
    w = np.hanning(len(seg))
    p = sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(2))
    fr = np.fft.rfftfreq(len(seg), 1 / FS)
    on = np.zeros_like(p, dtype=bool)
    for n in notes:
        f0 = hz(n)
        for k in range(1, keep + 1):
            on |= np.abs(fr - k * f0) < 4
    return C.db(p[~on].sum() / max(p.sum(), 1e-30), 1e-12)

def harmonics_added(x, dry, note, t0, t1):
    """On a lone note, the power above its fundamental, against the dry's, in dB of the whole."""
    out = []
    for y in (x, dry):
        seg = y[int(t0 * FS):int(t1 * FS)]
        w = np.hanning(len(seg))
        p = sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(2))
        fr = np.fft.rfftfreq(len(seg), 1 / FS)
        fund = p[np.abs(fr - hz(note)) < 6].sum()
        out.append(C.db((p.sum() - fund) / max(p.sum(), 1e-30), 1e-12))
    return round(out[0], 1), round(out[1], 1)

# ---------------------------------------------------------------- the candidates
MEM = {"keep": ("Twist (today)", "Memory pushes the old Plane Twist, as it has since P3"),
       "nothing": ("Nothing", "Memory pushes no Plane control; its pushes on the phase and the phaser stay"),
       "type": ("The type's own amount", "Memory pushes the Plane type's amount where the type is on: Spin's rate, Orbit's Ring, Crush's bits"),
       "swing": ("Space's Swing", "Memory swings the pair's angle at 0.2 Hz, its depth the push, up to 45 degrees at full")}
def mem_env(c): return None if c == "keep" else {"PROTO_MEM": c}
def kin_env(k): return {"PROTO_KIN": k} if k > 0 else None
def str_env(s): return {"PROTO_STRING": s} if s > 0 else None
def fx_env(fx, amt, where="sum"): return {"PROTO_FX": fx, "PROTO_AMT": amt, "PROTO_WHERE": where} if amt > 0 else None
TYPES = {"spin": ("Spin at Mix 50", {"pl1.type": "spin", "pl1.spinMix": 50}),
         "orbit": ("Orbit at Ring 60", {"pl1.type": "orbit", "pl1.orbitRing": 60}),
         "crush": ("Crush at 6 bits", {"pl1.type": "crush", "pl1.snap": 6})}
for k, (label, fields) in TYPES.items():
    SOUND["fifths-" + k] = ("Turning fifths, " + label, dict(SOUND["fifths"][1], **fields), "the Breathing sine with the Plane's " + label)
MODES = {"mono": ("Mono", "mono", "sum"), "dyad": ("Dyad", "dyad", "sum"), "chord": ("Poly, the Plane at Chord", "poly", "sum"),
         "each": ("Poly, the Plane at Each note", "poly", "each")}
FX = {"beam": ("Beam", "the beam's speed limit"), "gravity": ("Gravity", "a well at the centre pulling a beam with mass")}
TOUCH_AT = {"beam": 0.2, "gravity": 0.5}

# ---------------------------------------------------------------- the clips
CLIPS = []
def clip(cid, sound, phrase, env, section, label, mode=None, **meta):
    CLIPS.append(dict(id=cid, sound=sound, phrase=phrase, env=env, section=section, label=label, mode=mode, **meta))

def blind_set(rng, key, sound, phrase, cands, mode=None):
    order = list(rng.permutation(len(cands)))
    out = []
    for j, k in enumerate(order):
        letter = "ABCDEF"[j]
        name, env = cands[k]
        clip("blind-%s-%s" % (key, letter.lower()), sound, phrase, env, "blind", name, mode, blind=key, letter=letter)
        out.append((letter, name))
    return out

def build_clips():
    rng = np.random.default_rng(20261202)
    letters = {}
    memc = [(MEM[c][0], mem_env(c)) for c in ("keep", "nothing", "type", "swing")]
    letters["mem1"] = blind_set(rng, "mem1", "fifths", "held", memc)
    letters["mem2"] = blind_set(rng, "mem2", "tidal", "pedal", memc)
    letters["mem3"] = blind_set(rng, "mem3", "harmonic", "phrase", memc)
    letters["kin"] = blind_set(rng, "kin", "fifths", "phrase", [("Today's fade", None), ("Kinetics 50", kin_env(0.5)), ("Kinetics 100", kin_env(1))])
    letters["str"] = blind_set(rng, "str", "crossed", "held", [("Scan as it is", None), ("Scan String 50", str_env(0.5)), ("Scan String 100", str_env(1))])
    letters["touch"] = blind_set(rng, "touch", "felt", "touch", [("Dry", None), ("Beam, Each note", fx_env("beam", TOUCH_AT["beam"], "each")),
                                 ("Beam, Chord", fx_env("beam", TOUCH_AT["beam"])), ("Gravity, Each note", fx_env("gravity", TOUCH_AT["gravity"], "each")),
                                 ("Gravity, Chord", fx_env("gravity", TOUCH_AT["gravity"]))], mode="poly")
    # 1. Memory: every Breathing preset under today's, nothing and the swing; the type's amount with each type on; two Settled.
    for s in BREATHING:
        for c in ("keep", "nothing", "swing"):
            clip("mem-%s-%s" % (s, c), s, "held", mem_env(c), "mem", MEM[c][0])
    for t in TYPES:
        for c in ("keep", "type"):
            clip("memtype-%s-%s" % (t, c), "fifths-" + t, "held", mem_env(c), "memtype", MEM[c][0])
    for s in ("felt60", "organ60"):
        for c in ("keep", "nothing", "swing"):
            clip("mem-%s-%s" % (s, c), s, "phrase", mem_env(c), "memsettled", MEM[c][0])
    # 2. Kinetics: off and full on four Breathing sounds and a Settled one with Scan.
    for s, ph in (("harmonic", "held"), ("tidal", "pedal"), ("crossed", "held"), ("felt", "phrase"), ("sinescan", "pedal")):
        for k in (0, 1):
            clip("kin-%s-%d" % (s, k * 100), s, ph, kin_env(k), "kin", "Kinetics %d" % (k * 100) if k else "Today's fade")
    # 3. Scan String: off, 40 and 100.
    for s, ph in (("fifths", "pedal"), ("tidal", "phrase"), ("harmonic", "held"), ("felt", "phrase"), ("sinescan", "pedal")):
        for v in (0, 0.4, 1):
            clip("str-%s-%d" % (s, v * 100), s, ph, str_env(v), "str", "Scan String %d" % (v * 100) if v else "Scan as it is")
    # 4. The Touch family in every mode, on the sine and the felt piano.
    for s in ("sine", "felt"):
        for m, (mname, mm, where) in MODES.items():
            if m in ("chord",):
                clip("touch-%s-%s-dry" % (s, m), s, "touch", None, "touch", "Dry", mm, tmode=m, fx="dry")
            elif m in ("mono", "dyad"):
                clip("touch-%s-%s-dry" % (s, m), s, "touch", None, "touch", "Dry", mm, tmode=m, fx="dry")
            for fx in FX:
                clip("touch-%s-%s-%s" % (s, m, fx), s, "touch", fx_env(fx, TOUCH_AT[fx], where), "touch", FX[fx][0], mm, tmode=m, fx=fx)
    # The ladders' audio: six steps of each knob.
    for knob, (s, ph, mk) in LADDER_AUDIO.items():
        for x in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
            clip("ladder-%s-%03d" % (knob, x * 100), s, ph, mk(x), "ladder", "%s %d" % (KNOB[knob], x * 100), knob=knob, x=x)
    return letters

KNOB = {"kin": "Kinetics", "str": "Scan String", "beam": "Beam", "gravity": "Gravity"}
LADDER_AUDIO = {"kin": ("sinescan", "short", kin_env), "str": ("sinescan", "short", str_env),
                "beam": ("sine", "short", lambda x: fx_env("beam", x)), "gravity": ("sine", "short", lambda x: fx_env("gravity", x))}

def job(c):
    x, end = render(c["sound"], c["phrase"], c["env"], c.get("mode"))
    out = {k: v for k, v in c.items() if k != "env"}
    out["audio"] = write_mp3(c["id"], x * gain_for(x, end))
    out["peak"] = round(float(np.abs(x).max()), 3)
    out["finite"] = bool(np.isfinite(x).all())
    if c["env"]:
        ref, _ = render(c["sound"], c["phrase"], None, c.get("mode"))
        out["vs_ref_loud"] = round(C.loud(x, 0.2, end) - C.loud(ref, 0.2, end), 1)
        out["colour"] = round(colour_dist(x, ref, 0.2, end), 1)
    return out

# ---------------------------------------------------------------- Memory's numbers
def memory_numbers(sound, phrase):
    """For one sound: how Memory rose (the stage's reading), and each candidate against today's -
    the stage delay a host is told, the difference with the latency taken out, the colour."""
    L, end = script(sound, phrase, every=(0.5, ["stage"]), reads=["stagedelay"])
    out = {}
    ref = None
    for c in ("keep", "nothing", "type", "swing"):
        x, text = C.readings(L, "proto" if mem_env(c) else "stock", mem_env(c))
        mems = [float(l.split()[4]) for l in text.splitlines() if l.startswith("stage ")]
        delay = [int(l.split()[1]) for l in text.splitlines() if l.startswith("stagedelay")][0]
        row = {"delay": delay, "memory_peak": round(max(mems), 2), "memory_at": [round(m, 2) for m in mems[::2]]}
        row["place"] = place_range(x, end / 2, end - TAIL)
        if c == "keep": ref = x
        else:
            row["raw"] = diff_db(x, ref, ref, 0.2, end)
            d, lag = aligned(ref, x, 4, end - 0.5)
            row["aligned"], row["lag"] = round(d, 1), lag
            row["colour_late"] = round(colour_dist(x, ref, end / 2, end - TAIL), 1)
            row["colour_early"] = round(colour_dist(x, ref, 0.2, 2.5), 1)
            # What today's push adds that the candidate has not, by band, in the held chord's second half.
            A, B = bands(ref, end / 2, end - TAIL), bands(x, end / 2, end - TAIL)
            row["bands_keep"] = [round(C.db(v / A.sum(), 1e-15), 1) for v in A]
            row["bands_cand"] = [round(C.db(v / B.sum(), 1e-15), 1) for v in B]
            row["identical"] = C.raw_bytes(L[:1] + L[1:2] + L[3:-2] + L[-1:], "proto", mem_env(c)) == \
                C.raw_bytes(L[:1] + L[1:2] + L[3:-2] + L[-1:], "stock")
        out[c] = row
    return out

# ---------------------------------------------------------------- ladders
def ladder(sound, phrase, mk, xs, mode=None, floor_x=None):
    """Every step of a knob against the one before: the difference's power against the phrase's (dB), and
    the colour distance (dB). With `floor_x`, how far the loop alone moves the same measures when the knob
    moves by a ten-thousandth there - the floor a chaotic loop puts under any change."""
    dry, end = render(sound, phrase, None, mode)
    rows, prev = [], None
    for x in xs:
        y, _ = render(sound, phrase, mk(x), mode)
        if prev is not None:
            rows.append({"x": x, "diff": diff_db(y, prev, dry, 0.2, end), "colour": round(colour_dist(y, prev, 0.2, end), 1)})
        prev = y
    out = {"rows": rows}
    if floor_x is not None:
        a, _ = render(sound, phrase, mk(floor_x), mode)
        b, _ = render(sound, phrase, mk(floor_x + 1e-4), mode)
        out["floor"] = {"diff": diff_db(a, b, dry, 0.2, end), "colour": round(colour_dist(a, b, 0.2, end), 1)}
    # And the whole travel: the knob at full against nought.
    z, _ = render(sound, phrase, mk(1.0), mode)
    out["whole"] = {"diff": diff_db(z, dry, dry, 0.2, end), "colour": round(colour_dist(z, dry, 0.2, end), 1)}
    return out

XS = [round(k / 20, 2) for k in range(21)]
def ladders():
    L = {}
    jobs = {
        "kin sine": ("sinescan", "short", kin_env, None, 0.5), "kin fifths": ("fifths", "short", kin_env, None, 0.5),
        "kin tidal": ("tidal", "short", kin_env, None, 0.5), "kin felt": ("felt", "short", kin_env, None, 0.5),
        "str sine": ("sinescan", "short", str_env, None, 0.5), "str fifths": ("fifths", "short", str_env, None, 0.5),
        "str felt": ("felt", "short", str_env, None, 0.5),
        "beam sine": ("sine", "lone", None, None, None), "beam sine chord": ("sine", "short", None, None, None),
        "beam felt": ("felt", "short", None, None, None),
        "gravity sine": ("sine", "lone", None, None, None), "gravity sine chord": ("sine", "short", None, None, None),
        "gravity felt": ("felt", "short", None, None, None),
    }
    jobs["null: Kinetics stopping at 50"] = ("sinescan", "short", "kin-null", None, None)
    jobs["null: Beam stopping at 50"] = ("sine", "lone", "beam-null", None, None)
    with Pool(4) as pool:
        got = pool.starmap(ladder_job, [(name, j) for name, j in jobs.items()])
    return dict(zip(jobs, got))

def ladder_job(name, j):
    s, ph, mk, mode, fl = j
    if mk == "kin-null": mk = lambda x: kin_env(min(x, 0.5))
    elif mk == "beam-null": mk = lambda x: fx_env("beam", min(x, 0.5))
    elif name.startswith("beam"): mk = lambda x: fx_env("beam", x)
    elif name.startswith("gravity"): mk = lambda x: fx_env("gravity", x)
    return ladder(s, ph, mk, XS, mode, fl)

# ---------------------------------------------------------------- the Touch family's mode table
def touch_table():
    """Each of Beam and Gravity at 50 in each mode, on the sine and the felt piano: what it does to the
    soft chord and the hard one, what it adds between a chord's notes, and to a lone note."""
    ev, _, end = touch()
    soft, hard = (0.25, 1.25), (2.85, 3.85)   # the chord at 40 and at 120, after their onsets
    lone_at = (4.15, 4.6)                     # the first note of the tune, an A at 40
    rows = []
    for s in ("sine", "felt"):
        for m, (mname, mm, where) in MODES.items():
            dry, _ = render(s, "touch", None, mm)
            # What sounds, read off the dry render rather than assumed: Dyad plays the two highest keys
            # (E and A), Mono the highest (A), Poly all three.
            notes = (57, 64, 69) if mm == "poly" else (64, 69) if mm == "dyad" else (69,)
            for fx in FX:
                x, _ = render(s, "touch", fx_env(fx, TOUCH_AT[fx], where), mm)
                r = {"sound": s, "mode": m, "fx": fx, "finite": bool(np.isfinite(x).all()), "peak": round(float(np.abs(x).max()), 3)}
                # the effect's size against each chord's own level, not the phrase's
                for key, (t0, t1) in (("soft", soft), ("hard", hard)):
                    i0, i1 = int(t0 * FS), int(t1 * FS)
                    r[key] = round(C.db(np.mean((x - dry)[i0:i1] ** 2) / np.mean(dry[i0:i1] ** 2), 1e-15), 1)
                r["between_soft"] = round(off_harmonic(x, notes, *soft) - off_harmonic(dry, notes, *soft), 1)
                r["between_hard"] = round(off_harmonic(x, notes, *hard) - off_harmonic(dry, notes, *hard), 1)
                r["between_hard_abs"] = round(off_harmonic(x, notes, *hard), 1)
                r["between_soft_abs"] = round(off_harmonic(x, notes, *soft), 1)
                r["between_dry_abs"] = round(off_harmonic(dry, notes, *hard), 1)
                r["lone"] = harmonics_added(x, dry, 69, *lone_at)
                r["colour"] = round(colour_dist(x, dry, 0.2, end), 1)
                rows.append(r)
    return rows

# ---------------------------------------------------------------- cost
def cost():
    """CPU: six-note chords for 30 s of sound, best of five, seconds, the stock core and each prototype."""
    ev = []
    chords = [[57, 60, 64, 69, 72, 76], [53, 57, 60, 65, 69, 72]]
    for bar in range(14):
        ev += [(0.2 + bar * 2, 0.2 + bar * 2 + 1.9, n, 90) for n in chords[bar % 2]]
    def run(sound, renderer, env, mode=None):
        setup = dict(SOUND[sound][1])
        if mode: setup["midiMode"] = mode
        L = [["make", FS, C.code_of(setup)], ["record", "prelimit", None]]
        for t, a, n, v in sorted([(a, 0x90, n, v) for a, b, n, v in ev] + [(b, 0x80, n, 0) for a, b, n, v in ev]):
            L += [["to", round(t, 4)], ["midi", a, n, v]]
        L += [["to", 30], ["record", "prelimit"]]
        ts = []
        for _ in range(5):
            t = time.perf_counter(); C.raw_bytes(L, renderer, env); ts.append(time.perf_counter() - t)
        return round(min(ts), 3)
    return {
        "seconds_of_sound": 30,
        "tidal": {"stock": run("tidal", "stock", None), "idle": run("tidal", "proto", None),
                  "nothing": run("tidal", "proto", mem_env("nothing")), "swing": run("tidal", "proto", mem_env("swing")),
                  "kin": run("tidal", "proto", kin_env(1)), "str": run("tidal", "proto", str_env(1))},
        "sine": {"stock": run("sine", "stock", None), "beam_chord": run("sine", "proto", fx_env("beam", 0.2)),
                 "beam_each": run("sine", "proto", fx_env("beam", 0.2, "each")), "gravity_chord": run("sine", "proto", fx_env("gravity", 0.5)),
                 "gravity_each": run("sine", "proto", fx_env("gravity", 0.5, "each"))},
    }

def at_rest():
    """The copy is the core to the bit with every prototype idle, on sounds that run each hook's path."""
    out = []
    for s, ph, m in (("fifths", "phrase", None), ("tidal", "pedal", None), ("crossed", "held", None), ("felt", "touch", "poly"),
                     ("sine", "touch", "mono"), ("sine", "touch", "dyad"), ("basspad", "phrase", None)):
        L, _ = script(s, ph, m)
        out.append({"what": "%s, %s%s" % (SOUND[s][0], PHRASE_NAME[ph], ", " + m if m else ""),
                    "identical": C.raw_bytes(L, "stock") == C.raw_bytes(L, "proto")})
    # And the Settled sounds at Picture nought are the same under every Memory candidate: nothing pushes.
    for s in ("felt", "organ"):
        L, _ = script(s, "phrase")
        a = C.raw_bytes(L, "stock")
        out.append({"what": "%s at Picture 0 under every Memory candidate" % SOUND[s][0],
                    "identical": all(C.raw_bytes(L, "proto", mem_env(c)) == a for c in ("nothing", "type", "swing"))})
    # The type's amount on the bank (Spin at Mix 0 everywhere) is nothing, to the bit.
    for s in ("fifths", "tidal"):
        L, _ = script(s, "held")
        out.append({"what": "%s: the type's amount against nothing" % SOUND[s][0],
                    "identical": C.raw_bytes(L, "proto", mem_env("type")) == C.raw_bytes(L, "proto", mem_env("nothing"))})
    return out

def main():
    t0 = time.time()
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    rest = at_rest()
    print("at rest", rest, round(time.time() - t0))
    letters = build_clips()
    with Pool(4) as pool:
        clips = pool.map(job, CLIPS)
        mem = dict(zip(BREATHING + ["felt60", "organ60"] + ["fifths-" + t for t in TYPES],
                       pool.starmap(memory_numbers, [(s, "held") for s in BREATHING] + [(s, "phrase") for s in ("felt60", "organ60")] +
                                    [("fifths-" + t, "held") for t in TYPES])))
    print("clips", len(clips), round(time.time() - t0))
    lad = ladders()
    print("ladders", round(time.time() - t0))
    tt = touch_table()
    print("touch", round(time.time() - t0))
    res = {"at_rest": rest, "letters": letters, "clips": clips, "memory": mem, "ladder": lad, "ladder_x": XS,
           "touch": tt, "cost": cost(), "sounds": {k: [v[0], v[2]] for k, v in SOUND.items()}, "phrases": PHRASE_NAME,
           "mem": MEM, "modes": {k: v[0] for k, v in MODES.items()}, "fx": FX, "touch_at": TOUCH_AT}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=0, separators=(",", ":"))
    print("done", round(time.time() - t0))

if __name__ == "__main__":
    main()
