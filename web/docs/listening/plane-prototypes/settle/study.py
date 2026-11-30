"""The Plane prototypes, round 3 (30 Nov): settle what round 2 left open.

    python3 web/docs/listening/plane-prototypes/settle/study.py   render, measure: results.json, audio/
    python3 web/docs/listening/plane-prototypes/settle/page.py    the page, index.html

Five questions from the owner's verdicts on round 2: is Orbit too subtle or not useful (pushed as far
as it musically goes, in ambient settings); the Rosette on material rich enough to show it; the
Phosphor fade with loud and soft notes; Drift's width, explained and heard, and rescaled; and
Vortex as an option on the Delay. Every clip is dry first, matched in loudness, its settings under
it. The engine is ../proto.h through ../build.py's copy of the core. No Tine piano (the owner's).
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import common as C

AUDIO = os.path.join(HERE, "audio")
FS = C.FS
P = C.PRESET
PROG = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]   # Am F C G

# ---------------------------------------------------------------- sounds
DRONE = {"shape": "triangle", "freq": 110, "timebase": 4, "midiMode": "poly", "amp": 45, "vcfType": 1, "vcfCut": 450, "vcfRes": 10,
         "atk": 900, "dec": 1000, "sus": 90, "rel": 2000, "display": "xy", "persistence": "0.12", "pictureAmount": 0}
STRINGS = {"shape": "ramp", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 35, "vcfType": 1, "vcfCut": 520, "vcfRes": 5,
           "atk": 450, "dec": 900, "sus": 85, "rel": 1400, "chorusMix": 30, "reverbMix": 18, "reverbSize": 60,
           "display": "xy", "persistence": "0.12", "pictureAmount": 0}
SOFTPAD = {"shape": "triangle", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 40, "vcfType": 1, "vcfCut": 560,
           "atk": 600, "dec": 900, "sus": 85, "rel": 1500, "display": "xy", "persistence": "0.12", "pictureAmount": 0}
SOUND = {
    "pad": ("Slow pad", dict(P["Slow pad"]), "the bank's low-passed saw pad"),
    "pedal": ("Felt piano, sustain held, in reverb", dict(P["Felt piano"], reverbMix=30, reverbSize=70), "the bank's Felt piano with the sustain pedal down throughout and a reverb tail"),
    "drone": ("A drone", DRONE, "ours: a low triangle, filtered, slow to swell"),
    "organ": ("Drawbar organ, all nine drawbars", dict(P["Drawbar organ"], bars="888888888"), "the bank's organ with every drawbar out, the brightest registration"),
    "strings": ("A string pad", STRINGS, "ours: a slow saw with chorus and reverb, string-like"),
    "glass": ("Tidal glass", dict(P["Tidal glass"]), "the bank's wavetable pad"),
    "softpad": ("A soft pad", SOFTPAD, "ours: a filtered triangle, slow in and out"),
    "pluckdelay": ("Plucked wire, through the Delay", dict(P["Plucked wire"], delayMix=40, delayMs=375, delaySync="", delayFeedback=60, delayPingPong=False),
                   "the bank's pluck with the Delay at 375 ms, Feedback 60, Mix 40, not ping-pong"),
}

# ---------------------------------------------------------------- phrases: lists of (on, off, note, velocity), and the end
def prog(bar=3.0, start=0.2):
    ev = [(start + i * bar, start + (i + 1) * bar - 0.1, n, 80) for i, ch in enumerate(PROG) for n in ch]
    return ev, start + 4 * bar
def held(notes, dur=11.0, start=0.2): return [(start, start + dur, n, 80) for n in notes], start + dur
def arp(start=0.2, step=0.25):
    ev, t = [], start
    for ch in PROG:
        r, a, b = ch
        for k, n in enumerate([r, a, b, r + 12, b, a, r, b]):
            ev.append((t, t + 0.18, n, 110 if k == 0 else 70)); t += step
    return ev, t
def velocities(start=0.3):
    """Loud and soft alternating, a beat and a half apart so each one's repeats are heard alone; then a
    crescendo and one quiet note."""
    ev, t = [], start
    for v in (120, 35, 120, 35):
        ev.append((t, t + 0.15, 69, v)); t += 1.6
    for k, v in enumerate((30, 50, 70, 90, 110, 127)):
        ev.append((t, t + 0.15, [57, 60, 64, 67, 69, 72][k], v)); t += 0.4
    t += 1.2
    ev.append((t, t + 0.15, 69, 30))
    return ev, t + 0.2
PHRASE = {"prog": prog, "held": lambda: held([57, 60, 64]), "drone": lambda: held([45, 52, 57]), "note": lambda: held([57], 9.0),
          "arp": arp, "vel": velocities}
PHRASE_NAME = {"prog": "Am, F, C, G, three seconds a chord", "held": "an A minor chord held", "drone": "A2, E3, A3 held",
               "note": "one note held (A3)", "arp": "an arpeggio over Am, F, C, G", "vel": "loud and soft notes alternating, a crescendo, then one quiet note"}
TAIL = 2.5

def script(sound, phrase, patch=None, pedal=False, what="prelimit"):
    ev, end = PHRASE[phrase]()
    L = [["make", FS, C.code_of(SOUND[sound][1]), patch or {}], ["record", what, None]]
    msgs = [(a, 0x90, n, v) for a, b, n, v in ev] + [(b, 0x80, n, 0) for a, b, n, v in ev]
    if pedal: msgs += [(0.1, 0xB0, 64, 127), (end, 0xB0, 64, 0)]
    msgs.sort(key=lambda e: (e[0], e[1] == 0x90))
    for t, a, b, c in msgs: L += [["to", round(t, 4)], ["midi", a, b, c]]
    L += [["to", end + TAIL], ["record", what]]
    return L, end + TAIL

def env_of(t=None, rack=None, t0=0.2, t1=None, **p):
    e = {"PROTO_T0": t0}
    if t1: e["PROTO_T1"] = t1
    if t: e["PROTO_TYPE"] = t
    if rack: e["PROTO_RACK"] = rack
    for k, v in p.items(): e["PROTO_" + k.upper()] = v
    return e

CLIPS = []
def clip(cid, sound, phrase, label, settings="", env=None, patch=None, section=None, pedal=False, sides=None, dry=None):
    CLIPS.append(dict(id=cid, sound=sound, phrase=phrase, label=label, settings=settings, env=env or {}, patch=patch or {},
                      section=section, pedal=pedal, sides=sides, dry=dry))

# 1. Orbit, pushed
PLAIN = dict(pitch=3, decay=900, hand=1, amount=0.35)
STRONG = dict(shape=2, pitch=1, decay=4000, hand=1, amount=1.5)
for snd, phr, pedal in (("pad", "prog", False), ("pedal", "prog", True)):
    clip("orbit-%s-dry" % snd, snd, phr, "Dry", section="orbit", pedal=pedal)
    clip("orbit-%s-plain" % snd, snd, phr, "Orbit, round 2's setting", "Pitch 3, Decay 900 ms, Handedness +1, Amount 0.35",
         env_of("orbit", **PLAIN), section="orbit", pedal=pedal, dry="orbit-%s-dry" % snd)
    clip("orbit-%s-strong" % snd, snd, phr, "Orbit, as strong as it musically goes",
         "the bank of eight harmonics, Decay 4 s, Handedness +1, Amount 1.5", env_of("orbit", **STRONG), section="orbit", pedal=pedal, dry="orbit-%s-dry" % snd)
clip("orbit-drone-dry", "drone", "drone", "Dry", section="orbit")
clip("orbit-drone-strong", "drone", "drone", "Orbit, strong", "the bank, Decay 4 s, Handedness +1, Amount 1.5", env_of("orbit", **STRONG), section="orbit", dry="orbit-drone-dry")
clip("orbit-drone-sweep", "drone", "drone", "Orbit, Amount swept from nought to the most", "the bank, Decay 4 s, Handedness +1, Amount 0 to 3 over the chord",
     env_of("orbit", shape=2, pitch=1, decay=4000, hand=1, amount="0>3", t1=11), section="orbit", dry="orbit-drone-dry")

# 2. Rosette on rich material, a petal count held per chord
for snd in ("organ", "pad", "strings"):
    clip("rosette-%s-dry" % snd, snd, "prog", "Dry", section="rosette")
    clip("rosette-%s" % snd, snd, "prog", "Rosette, a petal count a chord", "Petals 2, 3, 4, 5, one a chord, three seconds each, keeping the fundamental",
         env_of("rosette", petals="2|3|4|5", cls=-1, t0=0.2, t1=12.2), section="rosette", dry="rosette-%s-dry" % snd)
clip("rosette-held", "glass", "held", "Rosette alone changing over a held chord",
     "Petals 1 (dry), 2, 3, 4, 5, 6, a little under two seconds each", env_of("rosette", petals="1|2|3|4|5|6", cls=-1, t0=0.2, t1=11.2),
     section="rosette")

# 3. Phosphor with loud and soft notes
clip("glow-even", "pluckdelay", "vel", "Delay, fade Even (as today)", "375 ms, Feedback 60, Mix 40", section="glow")
clip("glow-phosphor", "pluckdelay", "vel", "Delay, fade Phosphor", "the same Delay, Kinetics 1", env_of(kinetics=1), section="glow", dry="glow-even")

# 4. Drift's width
DR = dict(copies=4, delay=15, rate=0.5, mix=0.6)
NOCH = {"chorusMix": 0}
for snd, phr in (("softpad", "note"), ("glass", "prog")):
    clip("drift-%s-dry" % snd, snd, phr, "Dry", section="drift")
    clip("drift-%s-chorus" % snd, snd, phr, "The Chorus", "Chorus Mix 50", patch={"chorusMix": 50}, section="drift", dry="drift-%s-dry" % snd)
    for w, lab, kw in ((50, "Drift, Width 50", dict(width=0.5)), (100, "Drift, Width 100", dict(width=1)),
                       (200, "Drift, Width rescaled: 100 on a new scale", dict(width=2))):
        clip("drift-%s-w%d" % (snd, w), snd, phr, lab, "four copies, Delay 15 ms, Rate 0.5, Mix 60, " +
             ("Width 200 on the old scale: each copy pushed past its side, so it is also taken out of the other ear" if w == 200 else "Width %d" % w),
             env_of(rack="drift", **dict(DR, **kw)), patch=NOCH, section="drift", dry="drift-%s-dry" % snd)
for src, lab in (("drift-glass-chorus", "The Chorus"), ("drift-glass-w50", "Drift, Width 50"), ("drift-glass-w100", "Drift, Width 100"),
                 ("drift-glass-w200", "Drift, rescaled 100")):
    c = next(k for k in CLIPS if k["id"] == src)
    clip(src + "-sides", c["sound"], c["phrase"], lab + ": the sides only (headphones)", c["settings"], c["env"], c["patch"],
         section="sides", sides=src)

# 5. Vortex as a Delay option
clip("vortex-plain", "pluckdelay", "arp", "Delay, plain", "375 ms, Feedback 60, Mix 40", section="vortex")
clip("vortex-up", "pluckdelay", "arp", "Delay, shift each repeat up", "the same Delay, each repeat shifted 7 Hz further up", env_of(shift=7), section="vortex", dry="vortex-plain")
clip("vortex-down", "pluckdelay", "arp", "Delay, shift each repeat down", "each repeat shifted 7 Hz further down", env_of(shift=-7), section="vortex", dry="vortex-plain")

# ---------------------------------------------------------------- rendering

def render(c):
    lines, end = script(c["sound"], c["phrase"], c["patch"], c["pedal"])
    return C.render(lines, "proto" if c["env"] else "stock", c["env"]), end

def figure(x, t, ms=40, points=240):
    seg = x[int(t * FS):int((t + ms / 1000) * FS)]
    step = max(1, len(seg) // points)
    return [[round(float(a), 4), round(float(b), 4)] for a, b in seg[::step]]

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
    """The gain that matches a clip in loudness (-20 dB RMS over the phrase), peaks under -1 dB."""
    g = 10 ** ((-20 - C.loud(x, 0.2, end)) / 20)
    pk = np.abs(x * g).max()
    return g * (0.89 / pk if pk > 0.89 else 1)

def balance(x, end, win=0.05):
    """How far the sound moves between the ears: the left's level against the right's in 50 ms windows,
    in dB; its spread (the standard deviation over the phrase) and its range."""
    n = int(win * FS); seg = x[int(0.5 * FS):int(end * FS)]
    k = len(seg) // n
    L = np.sqrt(np.mean(seg[:k * n, 0].reshape(k, n) ** 2, 1)); R = np.sqrt(np.mean(seg[:k * n, 1].reshape(k, n) ** 2, 1))
    ok = (L > 1e-4) & (R > 1e-4)
    b = 20 * np.log10(L[ok] / R[ok])
    return {"sd": round(float(b.std()), 2), "range": round(float(np.percentile(b, 95) - np.percentile(b, 5)), 2)}

def job(c):
    if c["sides"]:
        src = next(k for k in CLIPS if k["id"] == c["sides"])
        x, end = render(src)
        g = gain_for(x, end)  # the full clip's gain, so the sides keep their level against each other
        s = (x[:, 0] - x[:, 1]) / 2
        y = np.stack([s, s], 1) * g
        return {"id": c["id"], "label": c["label"], "settings": c["settings"], "section": c["section"], "sound": c["sound"], "phrase": c["phrase"],
                "audio": write_mp3(c["id"], y), "figs": [], "side_db": round(C.db(np.mean(s[int(0.5 * FS):int(end * FS)] ** 2) / np.mean(x[int(0.5 * FS):int(end * FS)] ** 2)), 1)}
    x, end = render(c)
    lines, _ = script(c["sound"], c["phrase"], c["patch"], c["pedal"], what="lanes")
    lanes = C.render(lines, "proto" if c["env"] else "stock", c["env"], record_lanes=True)
    d = lanes[:, 0:2] + lanes[:, 2:4]
    times = [t for t in (1.5, 4.5, 7.5, 10.5) if t < end - 0.5]
    out = {"id": c["id"], "label": c["label"], "settings": c["settings"], "section": c["section"], "sound": c["sound"], "phrase": c["phrase"],
           "audio": write_mp3(c["id"], x * gain_for(x, end)), "figs": [figure(d, t) for t in times], "fig_t": times,
           "corr": round(C.correlation(x, 0.5, end), 2), "balance": balance(x, end)}
    if c["dry"]:
        xd, _ = render(next(k for k in CLIPS if k["id"] == c["dry"]))
        out["level"] = round(C.loud(x, 0.2, end) - C.loud(xd, 0.2, end), 1)
        # How different it is from the dry phrase: the difference's power against the dry's, in dB.
        out["diff"] = round(C.db(np.mean((x - xd) ** 2) / np.mean(xd ** 2)), 1)
    return out

def echo_levels(x, end, win=0.025):
    """The level over time, in dB, a value every 25 ms: the plot of the repeats."""
    n = int(win * FS); k = int(end * FS) // n
    r = np.sqrt(np.mean(x[:k * n].reshape(k, n, 2) ** 2, (1, 2)))
    return [round(C.db(v * v, 1e-9), 1) for v in r]

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    rest = []
    for snd, phr in (("pluckdelay", "vel"), ("pluckdelay", "arp"), ("glass", "prog")):
        l, _ = script(snd, phr)
        rest.append({"what": "%s, %s" % (SOUND[snd][0], phr), "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    print("at rest", rest)
    with Pool(4) as pool:
        clips = pool.map(job, CLIPS)
    by = {c["id"]: c for c in CLIPS}
    curves = {}
    for k in ("glow-even", "glow-phosphor"):
        x, end = render(by[k]); curves[k] = echo_levels(x, end)
    ev, _ = velocities()
    res = {"at_rest": rest, "clips": clips, "sounds": {k: [v[0], v[2]] for k, v in SOUND.items()}, "phrases": PHRASE_NAME,
           "curves": curves, "vel_events": [[a, v] for a, b, n, v in ev]}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), separators=(",", ":"))
    print("clips", len(clips), "files", len(os.listdir(AUDIO)))

if __name__ == "__main__":
    main()
