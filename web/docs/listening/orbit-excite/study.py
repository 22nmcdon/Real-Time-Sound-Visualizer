"""The Orbit exciter study (2 Dec): which burst into Orbit's modes at a note's start, if any, belongs.

    python3 web/docs/listening/orbit-excite/study.py    render, measure: results.json, audio/
    python3 web/docs/listening/orbit-excite/page.py     the page, index.html

The owner liked the idea of an exciter: a burst at each Poly voice's note-on
fed into Orbit's bank (never the dry), so a sine, which feeds only its
fundamental's mode, sets every harmonic ringing - a mallet or a droplet.
The candidates are excite.h's, rendered through build.py's patched copy of the
core; today's Orbit through the core as it is. Every clip is matched in
loudness to the others (-20 dB RMS over its phrase, as the Plane prototypes'
settle/study.py did), so a candidate is chosen by its colour, not its level.

Each burst's level is calibrated, not guessed: on a sine chord at Ring 55 and
Colour 50, the ring the burst adds peaks at `ONSET` times the dry chord's own
peak (heard, and not a click: nothing of the burst reaches the output except
through the modes, which are narrow, so it cannot be broadband). One level per
kind, used at every Ring, Colour and sound, so Ring and Colour act on it as
they act on the voice's own ring.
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
ONSET = 0.7

# ---------------------------------------------------------------- sounds: Orbit's own (no lead, no bass, no Tine piano)
def poly(d): return dict(d, midiMode="poly")
SOFTPAD = {"shape": "triangle", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 40, "vcfType": 1, "vcfCut": 560,
           "atk": 600, "dec": 900, "sus": 85, "rel": 1500, "display": "xy", "persistence": "0.12", "pictureAmount": 0}
GLASS = {"shape": "sine", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 50, "atk": 1, "dec": 1400, "sus": 0,
         "rel": 900, "display": "xy", "persistence": "0.3", "pictureAmount": 0}
SOUND = {
    "sine": ("A sine", poly(BASE), "the base: the plain sine, Poly"),
    "harmonic": ("Harmonic tone", poly(dict(BASE, **P["Harmonic tone"])), "the bank's: a sine with a little of its third, the picture breathing"),
    "felt": ("Felt piano", dict(P["Felt piano"]), "the bank's"),
    "softpad": ("A soft pad", SOFTPAD, "ours, from round 3: a filtered triangle, slow in and out"),
    "glass": ("A glass pluck", GLASS, "ours: a sine that dies away in a second and a half, like a struck glass"),
}
STRIKE = {k: v[1].get("scanStrike", 50) / 100 for k, v in SOUND.items()}   # the hand's Strike: 50 where a sound names none

# ---------------------------------------------------------------- phrases: (on, off, note, velocity) and the end
AM_F_C_G = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]
def melody():
    notes = [(69, 1, 90), (72, 1, 70), (76, 1, 100), (74, 0.5, 60), (72, 0.5, 75), (71, 1, 85), (69, 2, 70)]
    ev, t = [], 0.2
    for n, beats, v in notes:
        d = beats * 0.5
        ev.append((t, t + d * 0.92, n, v)); t += d
    return ev, t
def chords(bar=2.2):
    return [(0.2 + i * bar, 0.2 + (i + 1) * bar - 0.12, n, 80) for i, ch in enumerate(AM_F_C_G) for n in ch], 0.2 + 4 * bar
def held(): return [(0.2, 6.2, n, 80) for n in (57, 60, 64)], 6.2
def repeated():
    ev = [(0.2 + k * 0.2, 0.2 + k * 0.2 + 0.12, 69, 70 + (k % 4) * 10) for k in range(10)]
    t = 0.2 + 10 * 0.2 + 0.2
    return ev + [(t, t + 2.5, n, 85) for n in (57, 64, 69)], t + 2.5
def dynamics():
    ev, t = [], 0.2
    for v in (30, 50, 70, 90, 110, 127):
        ev.append((t, t + 0.6, 64, v)); t += 0.8
    return ev, t
def struck():
    """The ladder's: a chord struck, held, let go; a note alone; its ring heard out (orbitknobs.py's)."""
    return [(0.1, 1.6, n, 100) for n in (57, 61, 64)] + [(2.2, 2.7, 52, 100)], 2.7
PHRASE = {"melody": melody, "chords": chords, "held": held, "repeated": repeated, "dynamics": dynamics, "struck": struck}
PHRASE_NAME = {"melody": "a short tune, its notes at different strengths", "chords": "Am, F, C, G, a chord every 2.2 s",
               "held": "an A minor chord held", "repeated": "one note repeated fast, then a chord",
               "dynamics": "one note six times, soft to loud", "struck": "a chord struck and let go, then a note"}
TAIL = 2.5

def script(sound, phrase, ring, colour, what="prelimit"):
    ev, end = PHRASE[phrase]()
    setup = dict(SOUND[sound][1])
    if ring > 0: setup.update({"pl1.type": "orbit", "pl1.orbitRing": ring, "pl1.orbitColour": colour})
    L = [["make", FS, C.code_of(setup)], ["record", what, None]]
    msgs = sorted([(a, 0x90, n, v) for a, b, n, v in ev] + [(b, 0x80, n, 0) for a, b, n, v in ev], key=lambda e: (e[0], e[1] == 0x90))
    for t, a, b, c in msgs: L += [["to", round(t, 4)], ["midi", a, b, c]]
    L += [["to", end + TAIL], ["record", what]]
    return L, end + TAIL

# ---------------------------------------------------------------- the candidates
KINDS = {
    "none": ("No exciter: Orbit as it is", "today's Orbit, the reference"),
    "noise": ("A breath of noise", "4 ms of noise, left and right unrelated, so every harmonic is struck both ways"),
    "click": ("A click", "one sample, the same in both ears: every harmonic, both ways, flat"),
    "strike": ("The Strike", "the note's own first eight harmonics, flat, turned as the voice turns, falling away over 25 ms, at the note's velocity times the hand's Strike"),
    "turn": ("Noise that turns with the note", "4 ms of noise drawn as the voice draws itself (the right, and the same a quarter period late on the left), so each harmonic is struck the way the voice's own turns"),
    "turnvel": ("Noise that turns with the note, by velocity", "the same, its level by the velocity squared and harder (shorter) for a harder note, equal to the plain one at a velocity of 80"),
    "noisevel": ("A breath of noise, by velocity", "the noise, its level by the velocity squared and shorter for a harder note"),
}
BASE_ENV = {"noise": dict(PROTO_EXC="noise", PROTO_EXC_MS=4), "click": dict(PROTO_EXC="click"),
            "strike": dict(PROTO_EXC="strike", PROTO_EXC_MS=25, PROTO_EXC_VEL=1, PROTO_STRIKE=1),
            "turn": dict(PROTO_EXC="turn", PROTO_EXC_MS=4)}
LEVEL = {}

def env_for(kind, sound):
    if kind == "none": return None
    base = kind[:-3] if kind.endswith("vel") else kind
    e = dict(BASE_ENV[base], PROTO_EXC_LEVEL=LEVEL[base])
    if kind.endswith("vel"): e["PROTO_EXC_VEL"] = 2
    if base == "strike": e["PROTO_STRIKE"] = STRIKE[sound]
    return e

def ladder_env(x):
    return None if x <= 0 else dict(PROTO_EXC="ladder", PROTO_KNOB=x, PROTO_EXC_LEVEL=LEVEL["ladder"])

def render(sound, phrase, ring, colour, env):
    L, end = script(sound, phrase, ring, colour)
    return C.render(L, "proto" if env else "stock", env or None), end

def calibrate():
    """Each kind's level: the ring its burst adds on a sine chord at Ring 55, Colour 50 peaks at ONSET
    times the dry chord's peak. The burst adds linearly, so one render at a level of one says it."""
    x0, end = render("sine", "struck", 55, 50, None)
    dry, _ = render("sine", "struck", 0, 50, None)
    target = ONSET * np.abs(dry[:int(1.6 * FS)]).max()
    out = {}
    for base, e in list(BASE_ENV.items()) + [("ladder", dict(PROTO_EXC="ladder", PROTO_KNOB=1))]:
        x, _ = render("sine", "struck", 55, 50, dict(e, PROTO_EXC_LEVEL=1))
        out[base] = round(float(target / np.abs((x - x0)[:int(1.6 * FS)]).max()), 6)
    return out

# ---------------------------------------------------------------- the clips
CLIPS = []
def clip(cid, sound, phrase, ring, colour, kind, section, label=None, ladder=None):
    CLIPS.append(dict(id=cid, sound=sound, phrase=phrase, ring=ring, colour=colour, kind=kind, section=section,
                      label=label or KINDS[kind][0], ladder=ladder))

BLIND = [("sine", "melody", 55, 50), ("felt", "chords", 55, 50), ("softpad", "held", 85, 75)]
BLIND_KINDS = ["none", "noise", "click", "strike", "turn", "turnvel"]
def build_clips():
    rng = np.random.default_rng(20261202)
    letters = {}
    for i, (snd, phr, ring, col) in enumerate(BLIND):
        order = list(rng.permutation(len(BLIND_KINDS)))
        for j, k in enumerate(order):
            letter = "ABCDEF"[j]
            letters.setdefault(i, []).append((letter, BLIND_KINDS[k]))
            clip("blind%d-%s" % (i + 1, letter.lower()), snd, phr, ring, col, BLIND_KINDS[k], "blind")
    # Every candidate on every sound, at Ring 55, Colour 50, on the phrase that sound suits.
    for snd, phr in (("sine", "melody"), ("harmonic", "held"), ("felt", "chords"), ("softpad", "held"), ("glass", "repeated")):
        for k in ("none", "noise", "click", "strike", "turn"):
            clip("each-%s-%s" % (snd, k), snd, phr, 55, 50, k, "each")
    # Velocity: the plain and the velocity-scaled, soft to loud.
    for snd in ("sine", "felt"):
        for k in ("none", "turn", "turnvel", "noise", "noisevel", "strike"):
            clip("vel-%s-%s" % (snd, k), snd, "dynamics", 55, 50, k, "vel")
    # Ring low, middle and high at two Colours, without and with the burst, on the sine and the felt piano.
    for snd, phr in (("sine", "chords"), ("felt", "melody"), ("glass", "melody")):
        for ring in (25, 55, 85):
            for col in (30, 75):
                for k in ("none", "turn"):
                    clip("grid-%s-r%d-c%d-%s" % (snd, ring, col, k), snd, phr, ring, col, k, "grid",
                         label="Ring %d, Colour %d, %s" % (ring, col, "no burst" if k == "none" else "the burst"))
    # The ladder: the proposed knob in tenths on a sine.
    for x in range(0, 101, 10):
        clip("ladder-%03d" % x, "sine", "struck", 55, 50, "ladder", "ladder", label="Mallet %d" % x, ladder=x / 100)
    return letters

# ---------------------------------------------------------------- measures

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "s-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def gain_for(x, end):
    """The gain that matches a clip in loudness (-20 dB RMS over the phrase), peaks under -1 dB (settle/study.py's)."""
    g = 10 ** ((-20 - C.loud(x, 0.2, end)) / 20)
    pk = np.abs(x * g).max()
    return g * (0.89 / pk if pk > 0.89 else 1)

def overtones(x, f0s, t0, t1):
    """How much of a stretch is not the notes' fundamentals, in dB: on a sine, all of it is the ring's harmonics."""
    seg = x[int(t0 * FS):int(t1 * FS)]
    w = np.hanning(len(seg))
    p = sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(2))
    fr = np.fft.rfftfreq(len(seg), 1 / FS)
    fund = sum(p[np.abs(fr - f) < 6].sum() for f in f0s)
    return C.db((p.sum() - fund) / max(p.sum(), 1e-30), 1e-9)

def hz(n): return 440 * 2 ** ((n - 69) / 12)

def job(c):
    env = ladder_env(c["ladder"]) if c["kind"] == "ladder" else env_for(c["kind"], c["sound"])
    x, end = render(c["sound"], c["phrase"], c["ring"], c["colour"], env)
    ref, _ = render(c["sound"], c["phrase"], c["ring"], c["colour"], None)
    dry, _ = render(c["sound"], c["phrase"], 0, 50, None)
    ev, _ = PHRASE[c["phrase"]]()
    first = [n for a, b, n, v in ev if a == ev[0][0]]
    t0 = ev[0][0]
    out = {k: c[k] for k in ("id", "sound", "phrase", "ring", "colour", "kind", "section", "label", "ladder")}
    out["audio"] = write_mp3(c["id"], x * gain_for(x, end))
    out["vs_orbit"] = round(C.loud(x, 0.2, end) - C.loud(ref, 0.2, end), 1)
    out["vs_dry"] = round(C.loud(x, 0.2, end) - C.loud(dry, 0.2, end), 1)
    # What the burst changes against today's Orbit: the difference's power against the phrase's, dB.
    out["diff"] = round(C.db(np.mean((x - ref) ** 2) / np.mean(ref ** 2), 1e-12), 1) if env else None
    # The first note's overtones over its first half second (on a sine, the ring's harmonics against the fundamental).
    out["over"] = round(overtones(x, [hz(n) for n in first], t0 + 0.02, t0 + 0.52), 1)
    return out

def steps(sound, ring, colour, xs):
    """The ladder's every step: each against the one before, the difference's power against the dry phrase, in dB."""
    dry, _ = render(sound, "struck", 0, 50, None)
    plain, _ = render(sound, "struck", ring, colour, None)
    prev = None
    of_dry, of_ring = [], []
    for x in xs:
        y, _ = render(sound, "struck", ring, colour, ladder_env(x))
        if prev is not None:
            d = np.mean((y - prev) ** 2)
            of_dry.append(round(C.db(d / np.mean(dry ** 2), 1e-15), 1))
            of_ring.append(round(C.db(d / np.mean((plain - dry) ** 2), 1e-15), 1))
        prev = y
    return {"dry": of_dry, "ring": of_ring}

def cost():
    """CPU: a phrase of chords, sixteen bars, rendered with and without the burst, best of three, in seconds."""
    ev = []
    for bar in range(16):
        for n in AM_F_C_G[bar % 4]: ev.append((0.2 + bar * 0.5, 0.2 + bar * 0.5 + 0.45, n, 90))
    setup = dict(SOUND["felt"][1], **{"pl1.type": "orbit", "pl1.orbitRing": 85, "pl1.orbitColour": 50})
    L = [["make", FS, C.code_of(setup)], ["record", "prelimit", None]]
    for t, a, n, v in sorted([(a, 0x90, n, v) for a, b, n, v in ev] + [(b, 0x80, n, 0) for a, b, n, v in ev]):
        L += [["to", round(t, 4)], ["midi", a, n, v]]
    L += [["to", 30], ["record", "prelimit"]]
    def best(renderer, env):
        ts = []
        for _ in range(3):
            t = time.perf_counter(); C.raw_bytes(L, renderer, env); ts.append(time.perf_counter() - t)
        return round(min(ts), 3)
    return {"stock": best("stock", None), "proto_idle": best("proto", None),
            "proto_burst": best("proto", dict(BASE_ENV["turn"], PROTO_EXC_LEVEL=LEVEL["turn"])), "seconds_of_sound": 30}

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    # The copy is the core to the bit with the exciter off, on every sound with Orbit on.
    rest = []
    for snd, phr in (("sine", "melody"), ("felt", "chords"), ("softpad", "held"), ("glass", "repeated")):
        L, _ = script(snd, phr, 85, 75)
        rest.append({"what": "%s, %s, Orbit Ring 85 Colour 75" % (SOUND[snd][0], PHRASE_NAME[phr]),
                     "identical": C.raw_bytes(L, "stock") == C.raw_bytes(L, "proto")})
    print("at rest", rest)
    LEVEL.update(calibrate())
    print("levels", LEVEL)
    letters = build_clips()
    with Pool(4) as pool:
        clips = pool.map(job, CLIPS)
    xs = [k / 20 for k in range(21)]
    ladder = {"%s r%d c%d" % (s, r, c): steps(s, r, c, xs) for s, r, c in
              (("sine", 55, 50), ("sine", 25, 50), ("sine", 85, 50), ("sine", 55, 0), ("sine", 55, 100), ("felt", 55, 50), ("softpad", 55, 50))}
    ladder["null: a knob that stops at 50"] = steps("sine", 55, 50, [min(x, 0.5) for x in xs])
    print("ladder worst", {k: (max(v["dry"]), min(v["dry"]), min(v["ring"])) for k, v in ladder.items()})
    res = {"at_rest": rest, "levels": LEVEL, "onset": ONSET, "clips": clips, "letters": {str(k): v for k, v in letters.items()},
           "blind": BLIND, "kinds": KINDS, "sounds": {k: [v[0], v[2]] for k, v in SOUND.items()}, "strike": STRIKE,
           "phrases": PHRASE_NAME, "ladder": ladder, "ladder_x": xs, "cost": cost()}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=0, separators=(",", ":"))
    print("clips", len(clips), "cost", res["cost"])

if __name__ == "__main__":
    main()
