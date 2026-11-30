"""The Plane prototypes, round 2 (30 Nov): each effect on material and in a phrase it is made for.

    python3 web/docs/listening/plane-prototypes/musical/study.py   render, measure: results.json, audio/
    python3 web/docs/listening/plane-prototypes/musical/page.py    the page, index.html

The owner's verdict on round 1: the effects were heard on sounds that do not suit them, mostly a
raw saw held still. So here every clip is a short phrase - a chord progression, an arpeggio, a
melody, a bass line - on the instrument's own sounds, the dry phrase first and then the effect,
matched in loudness, with settings chosen to sound good rather than to show extremes. The engine
is round 1's (../proto.h, through the copy of the core ../build.py makes), with two additions the
owner asked for: Afterglow as a fade choice on the existing Delay, and Drift's copies spread
across the stereo field.
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
sys.path.insert(0, UP)
import common as C

AUDIO = os.path.join(HERE, "audio")
FS = C.FS

# ---------------------------------------------------------------- the phrases (A minor, about 120 bpm)

BAR = 2.0
PROG = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]          # Am  F  C  G, voice-led
BASSN = [45, 45, 41, 41, 48, 48, 43, 43]                                   # A2 F2 C3 G2, two a bar

def ev_prog(vel=80, start=0.2, gate=0.92):
    ev = []
    for i, ch in enumerate(PROG):
        t = start + i * BAR
        for n in ch: ev.append((t, t + BAR * gate, n, vel))
    return ev, start + len(PROG) * BAR

def ev_arp(vel_hi=110, vel_lo=70, start=0.2, step=0.25):
    ev = []
    t = start
    for ch in PROG:
        r, a, b = ch
        for k, n in enumerate([r, a, b, r + 12, b, a, r, b]):
            ev.append((t, t + 0.18, n, vel_hi if k == 0 else vel_lo)); t += step
    return ev, t

def ev_melody(start=0.2, octave=0):
    # A short line in A minor: quarter and half notes, legato.
    line = [(76, 1), (74, 0.5), (72, 0.5), (71, 1), (69, 1), (72, 0.5), (74, 0.5), (76, 1), (79, 1), (77, 1.5), (76, 0.5)]
    ev, t = [], start
    for n, d in line:
        d *= 0.75  # a beat is three quarters of a second
        ev.append((t, t + d * 0.95, n + octave, 90)); t += d
    return ev, t

def ev_bass(start=0.2):
    ev = []
    for i, n in enumerate(BASSN):
        t = start + i * BAR / 2
        ev.append((t, t + 0.7, n, 100))
    return ev, start + len(BASSN) * BAR / 2

def ev_stabs(start=0.2):
    ev = []
    for i, ch in enumerate(PROG):
        t = start + i * BAR
        for n in ch: ev.append((t, t + 0.16, n + 12, 110))
        for n in ch: ev.append((t + 1.25, t + 1.25 + 0.12, n + 12, 70))
    return ev, start + len(PROG) * BAR

PHRASES = {"prog": ev_prog, "arp": ev_arp, "melody": ev_melody, "bass": ev_bass, "stabs": ev_stabs,
           "lead": lambda: ev_melody(octave=-12)}
PHRASE_NAME = {"prog": "a chord progression (Am, F, C, G)", "arp": "an arpeggio over the progression", "melody": "a melody",
               "bass": "a bass line", "stabs": "chord stabs, one loud and one soft a bar", "lead": "a melody, an octave down"}
TAIL = 2.2

# ---------------------------------------------------------------- the sounds

P = C.PRESET
# Two simple patches of our own, for what the bank has no plain version of.
LEAD = {"shape": "triangle", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 50, "vcfType": 1, "vcfCut": 620, "vcfRes": 10,
        "atk": 8, "dec": 500, "sus": 70, "rel": 260, "display": "xy", "persistence": "0.3", "pictureAmount": 0}
MALLET = {"shape": "sine", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 55, "oscRatio": 4, "oscFm": 3,
          "mod": "env.note>gen.fm@0.500", "atk": 1, "dec": 700, "sus": 0, "rel": 600, "display": "xy", "persistence": "0.3",
          "pictureAmount": 0}
SOUND = {
    "felt": ("Felt piano", dict(P["Felt piano"]), "the bank's: a soft triangle piano with a touch of chorus"),
    "tine": ("Tine piano", dict(P["Tine piano"]), "the bank's: a sine electric piano that barks when struck"),
    "pluck": ("Plucked wire", dict(P["Plucked wire"], delayMix=0), "the bank's pluck, its own echo off so only the effect is heard"),
    "pluckdelay": ("Plucked wire", dict(P["Plucked wire"], delayMix=35, delayFeedback=60), "the bank's pluck with its own Delay, Mix 35, Feedback 60 (1/8 dotted, ping-pong)"),
    "feltdelay": ("Felt piano", dict(P["Felt piano"], delayMix=35, delayMs=375, delayFeedback=60, delayTone=60), "the bank's Felt piano through the Delay, 375 ms, Feedback 60, Tone 60"),
    "bass": ("Round bass", dict(P["Round bass"]), "the bank's mono bass"),
    "organ": ("Drawbar organ", dict(P["Drawbar organ"]), "the bank's three-drawbar organ"),
    "pad": ("Slow pad", dict(P["Slow pad"]), "the bank's low-passed saw pad, which keeps turning over under the picture"),
    "glass": ("Tidal glass", dict(P["Tidal glass"]), "the bank's wavetable pad, with its slow phaser and reverb"),
    "lead": ("Clean lead", LEAD, "ours: a triangle through a gentle low pass, a plain lead"),
    "mallet": ("Mallet", MALLET, "ours: a sine with a quick FM strike at four times the pitch, decaying like a struck bar"),
}

def script(sound, phrase, patch=None, what="prelimit"):
    setup = SOUND[sound][1]
    ev, end = PHRASES[phrase]()
    L = [["make", FS, C.code_of(setup), patch or {}], ["record", what, None]]
    msgs = [(t0, 0x90, n, v) for t0, t1, n, v in ev] + [(t1, 0x80, n, 0) for t0, t1, n, v in ev]
    msgs.sort(key=lambda e: (e[0], e[1] == 0x90))
    for t, a, b, c in msgs: L += [["to", round(t, 4)], ["midi", a, b, c]]
    L += [["to", end + TAIL], ["record", what]]
    return L, end + TAIL

def env_of(t=None, rack=None, t0=0.2, t1=8.2, **p):
    e = {"PROTO_T0": t0, "PROTO_T1": t1}
    if t: e["PROTO_TYPE"] = t
    if rack: e["PROTO_RACK"] = rack
    for k, v in p.items(): e["PROTO_" + k.upper()] = v
    return e

# ---------------------------------------------------------------- the clips: (id, sound, phrase, env, patch, label, settings)
CLIPS = []
def clip(cid, sound, phrase, label, settings="", env=None, patch=None, section=None):
    CLIPS.append(dict(id=cid, sound=sound, phrase=phrase, label=label, settings=settings, env=env or {}, patch=patch or {}, section=section))
def dry(cid, sound, phrase, section): clip(cid, sound, phrase, "Dry", "", section=section)

# Orbit
dry("orbit-tine-dry", "tine", "prog", "orbit")
clip("orbit-tine-ccw", "tine", "prog", "Orbit, counter-clockwise", "Pitch 3 times each note, Decay 900 ms, Handedness +1, Amount 0.35",
     env_of("orbit", pitch=3, decay=900, hand=1, amount=0.35), section="orbit")
clip("orbit-tine-cw", "tine", "prog", "Orbit, clockwise", "the same with Handedness -1", env_of("orbit", pitch=3, decay=900, hand=-1, amount=0.35), section="orbit")
dry("orbit-mallet-dry", "mallet", "melody", "orbit")
clip("orbit-mallet", "mallet", "melody", "Orbit, Pitch stepping over the phrase", "Pitch 1 for the first half, 3 for the second (the mallet has only odd harmonics), Decay 600 ms, Handedness -1 (clockwise, the fundamental's way), Amount 0.5",
     env_of("orbit", pitch="1|3", decay=600, hand=-1, amount=0.5), section="orbit")
clip("orbit-mallet-sweep", "mallet", "melody", "Orbit, Pitch gliding 1 to 3: the droplets", "Pitch gliding 1 to 3 times each note, otherwise as above: it rings only as it crosses a harmonic",
     env_of("orbit", pitch="1>>3", decay=600, hand=-1, amount=0.8), section="orbit")
dry("orbit-pluck-dry", "pluck", "arp", "orbit")
clip("orbit-pluck", "pluck", "arp", "Orbit, Handedness on a slow LFO", "Pitch 2, Decay 700 ms, Handedness -1 to +1 and back at 0.125 Hz, Amount 0.4",
     env_of("orbit", pitch=2, decay=700, hand="-1~1@0.125", amount=0.4), section="orbit")
dry("orbit-bass-dry", "bass", "bass", "orbit")
clip("orbit-bass", "bass", "bass", "Orbit on the bass", "Pitch 3 (a square has only odd harmonics), Decay 400 ms, Handedness +1, Amount 0.6", env_of("orbit", pitch=3, decay=400, hand=1, amount=0.6), section="orbit")
dry("orbit-glass-dry", "glass", "prog", "orbit")
clip("orbit-glass", "glass", "prog", "Orbit, the bank of eight harmonics", "the bank, Decay 1.2 s, Handedness +1, Amount 0.15",
     env_of("orbit", shape=2, pitch=1, decay=1200, hand=1, amount=0.15), section="orbit")

# Spin
dry("spin-lead-dry", "lead", "lead", "spin")
clip("spin-lead-raw", "lead", "lead", "Spin Raw, half of each note: the sub-octave", "Raw, Rate 0.5 times each note, Mix 50",
     env_of("spin", ratio=0.5, hand=0, mix=0.5), section="spin")
dry("spin-tine-dry", "tine", "prog", "spin")
clip("spin-tine-half", "tine", "prog", "Spin Clean, half of each note", "Clean, Rate 0.5 times each note, Mix 50", env_of("spin", ratio=0.5, hand=1, mix=0.5), section="spin")
clip("spin-tine-one", "tine", "prog", "Spin Clean, one times each note", "Clean, Rate 1 times each note, Mix 40", env_of("spin", ratio=1, hand=1, mix=0.4), section="spin")
dry("spin-pluck-dry", "pluck", "arp", "spin")
clip("spin-pluck-vortex", "pluck", "arp", "Vortex: spiral echoes", "Clean, Rate 6 Hz, Vortex Time 375 ms, Feedback 0.55, Twist 0, Mix 45",
     env_of("spin", rate=6, time=375, feedback=0.55, hand=1, mix=0.45), section="spin")
dry("spin-pad-dry", "pad", "prog", "spin")
clip("spin-pad-barber", "pad", "prog", "Slow barber pole", "Clean, Rate 0.15 Hz, Mix 50", env_of("spin", rate=0.15, hand=1, mix=0.5), section="spin")
dry("spin-bass-dry", "bass", "bass", "spin")
clip("spin-bass-raw", "bass", "bass", "Spin Raw on the bass, half of the note", "Raw, Rate 0.5 times the note, Mix 40", env_of("spin", ratio=0.5, hand=0, mix=0.4), section="spin")

# Rosette
dry("rosette-organ-dry", "organ", "prog", "rosette")
clip("rosette-organ", "organ", "prog", "Rosette, a petal count a chord", "Petals 2, 3, 4, 5 (one a chord), keeping the fundamental",
     env_of("rosette", petals="2|3|4|5", cls=-1), section="rosette")
dry("rosette-glass-dry", "glass", "prog", "rosette")
clip("rosette-glass", "glass", "prog", "Rosette, three petals", "Petals 3, keeping the fundamental", env_of("rosette", petals=3, cls=-1), section="rosette")

# Afterglow as the Delay's fade
dry("glow-pluck-even", "pluckdelay", "arp", "glow")
clip("glow-pluck-phosphor", "pluckdelay", "arp", "Delay, fade Phosphor", "Kinetics 0.7, every Delay setting as above",
     env_of(kinetics=0.7), section="glow")
clip("glow-pluck-sweep", "pluckdelay", "arp", "Delay, Kinetics swept 0 to 1 over the phrase", "Kinetics 0 to 1", env_of(kinetics="0>1"), section="glow")
dry("glow-felt-even", "feltdelay", "stabs", "glow")
clip("glow-felt-phosphor", "feltdelay", "stabs", "Delay, fade Phosphor", "Kinetics 0.7", env_of(kinetics=0.7), section="glow")
clip("glow-felt-follows", "feltdelay", "stabs", "Delay, Phosphor, and Follows persistence",
     "Kinetics 0.7, the feedback from the screen's half-life times 20 (Persistence 0.3: 0.64 s) in place of the Feedback knob",
     env_of(kinetics=0.7, half=0.64), section="glow")

# Drift, wider, against the Chorus
CH = {"chorusMix": 50}
for snd, phr in (("felt", "prog"), ("glass", "prog"), ("lead", "melody")):
    s0 = dict(SOUND[snd][1]); base = {"chorusMix": 0}
    dry("drift-%s-dry" % snd, snd, phr, "drift")
    clip("drift-%s-chorus" % snd, snd, phr, "The instrument's Chorus", "Chorus Mix 50, its other settings at their defaults", patch=CH, section="drift")
    for w in ((0, 0.5, 1) if snd == "felt" else (0.5, 1)):
        clip("drift-%s-w%d" % (snd, int(w * 100)), snd, phr, "Drift, Width %d" % int(w * 100),
             "four copies, Delay 15 ms, Rate 0.5, Mix 60, Width %d" % int(w * 100),
             env_of(rack="drift", copies=4, delay=15, rate=0.5, mix=0.6, width=w), patch=base, section="drift")

# ---------------------------------------------------------------- rendering

def render(c):
    lines, end = script(c["sound"], c["phrase"], c["patch"])
    return C.render(lines, "proto" if c["env"] else "stock", c["env"]), end

def drawn(c):
    lines, end = script(c["sound"], c["phrase"], c["patch"], what="lanes")
    lanes = C.render(lines, "proto" if c["env"] else "stock", c["env"], record_lanes=True)
    return lanes[:, 0:2] + lanes[:, 2:4]

def figure(x, t, ms=40, points=320):
    seg = x[int(t * FS):int((t + ms / 1000) * FS)]
    step = max(1, len(seg) // points)
    return [[round(float(a), 4), round(float(b), 4)] for a, b in seg[::step]]

def clip_file(name, x, end):
    y = C.normalise(x, -20.0, 0.2, end)
    wav = os.path.join(C.BUILD, "m-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def job(c):
    x, end = render(c)
    d = drawn(c)
    dry = next(k for k in CLIPS if k["section"] == c["section"] and k["sound"] == c["sound"] and k["phrase"] == c["phrase"] and not k["env"] and not k["patch"])
    xd, _ = render(dry)
    times = [1.0, 3.0, 5.0, 7.0]
    return {"id": c["id"], "sound": c["sound"], "phrase": c["phrase"], "label": c["label"], "settings": c["settings"], "section": c["section"],
            "audio": clip_file(c["id"], x, end), "figs": [figure(d, t) for t in times], "fig_t": times,
            "level": round(C.loud(x, 0.2, end) - C.loud(xd, 0.2, end), 1),
            "corr": round(C.correlation(x, 0.2, end), 2), "mono": round(C.mono_loss(x, None, 0.2, end), 1)}

def sub_octave(x, end, f0s):
    """How much of the sound sits an octave under the notes played: the power within
    3 Hz of half of each note's pitch, against the whole, in dB, averaged over the phrase."""
    p = C.spectrum(x, 0.4, end - TAIL)
    tot = p[20:20000].sum()
    hs = sorted({f / 2 for f in f0s})
    return C.db(sum(p[int(round(h)) - 3:int(round(h)) + 4].sum() for h in hs) / tot)

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    # At rest, still the core to the bit, with the Delay's fade hook in place.
    rest = []
    for snd, phr in (("feltdelay", "stabs"), ("pluckdelay", "arp"), ("tine", "prog"), ("bass", "bass")):
        l, _ = script(snd, phr)
        rest.append({"what": "%s, %s" % (SOUND[snd][0], phr), "identical": C.raw_bytes(l, "stock") == C.raw_bytes(l, "proto")})
    print("at rest", rest)
    with Pool(4) as pool:
        clips = pool.map(job, CLIPS)
    res = {"at_rest": rest, "clips": clips, "sounds": {k: [v[0], v[2]] for k, v in SOUND.items()}, "phrases": PHRASE_NAME}
    # The sub-octave Raw makes, on the lead: measured, as the owner heard it.
    midi = lambda n: 440 * 2 ** ((n - 69) / 12)
    lead_notes = [midi(n) for _, _, n, _ in ev_melody(octave=-12)[0]]
    by = {c["id"]: c for c in CLIPS}
    xs = {k: render(by[k]) for k in ("spin-lead-dry", "spin-lead-raw")}
    res["sub"] = {k: round(sub_octave(x, e, lead_notes), 1) for k, (x, e) in xs.items()}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), separators=(",", ":"))
    print("clips", len(clips), "files", len(os.listdir(AUDIO)), res["sub"])

if __name__ == "__main__":
    main()
