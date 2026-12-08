"""The rotary speaker's clips: the instrument's own sounds, rendered by the core, then
through the prototype; matched in loudness, their mono folds and clicks read.

    python3 web/docs/listening/rotary/study.py      # audio/, clips.json

Every clip is matched to TARGET LUFS (integrated, BS.1770), and the gain it took is
kept, so the page can say how much louder or quieter the speaker made a sound before
matching. The mono fold of each is read as measures.py reads pink noise: the worst
third-octave band of (L + R) / 2 against the mean of L and R, over the clip.
"""
import json, os, sys
import numpy as np
import common as C

sys.path.insert(0, os.path.join(C.CORE, "tests"))
from pieces.clicks import clicks as count_clicks, low_clicks

FS = C.FS
AUDIO = os.path.join(C.HERE, "audio")
os.makedirs(AUDIO, exist_ok=True)
TARGET = -20.0

# ---------------------------------------------------------------- the sounds
ORGAN = C.preset("Drawbar organ")
PAD = C.preset("Slow pad")
PIANO = C.preset("Felt piano")

CHORD = [48, 55, 60, 64, 67]
CHORD_EV = C.held(CHORD, 0.1, 15.6)
TUNE = [67, 69, 71, 74, 76, 74, 71, 69, 67, None, 64, 67, 69, 71, 69, 67, 64, 62, 60, None, 62, 64, 67, 69, 71, 74, 76, 79, 76, 74, 71, 67]
LINE_EV = C.line(TUNE, 0.25, 0.1, 0.92) + C.held([48, 55], 0.1, 8.1, vel=70)
PAD_EV = C.held([45, 52, 57, 60, 64], 0.1, 9.6)
PIANO_EV = C.line([72, 76, 79, 84, 83, 79, 76, 74, 72, None, 71, 74, 79, 77, 74, 71, 72, None], 0.3, 0.1, 1.4) + C.held([48, 55, 64], 0.1, 5.5, vel=60)

SOURCES = {
    "chord": ("Drawbar organ, a C chord held", ORGAN, CHORD_EV, 16.6, "Settled: 888000000, the first three drawbars out, five notes held 15.5 s"),
    "line": ("Drawbar organ, a line over a fifth", ORGAN, LINE_EV, 8.6, "Settled: a tune in quavers at 120 over a held C and G"),
    "pad": ("Slow pad, a chord held", PAD, PAD_EV, 11.6, "Breathing: the low-passed saw with the picture at full, an A minor chord held 9.5 s"),
    "piano": ("Felt piano, a line", PIANO, PIANO_EV, 6.8, "Settled: a phrase over a held chord, for a sound that is not an organ"),
}

SWITCH = [(3.0, "speed", 1), (9.0, "speed", 0)]
BRAKE = [(0.0, "speed", 1), (5.0, "brake", 1), (10.0, "brake", 0)]
SWEEP = [(round(1.0 + k * 0.05, 3), "speed", round(k / 200, 4)) for k in range(201)]   # Speed from 0 to 1 over 10 s

LADDER = [
    ("rung1", "1. The horn's Doppler only", {"level": 0, "drum": 0, "reflections": 0}),
    ("rung2", "2. + its level and lowpass by angle", {"drum": 0, "reflections": 0}),
    ("rung3", "3. + the drum", {"reflections": 0}),
    ("rung4", "4. + the reflections (the whole speaker, Drive 0)", {}),
    ("rung5", "5. + the amp (Drive 0.6)", {"drive": 0.6, "amp": 1}),
]
MINUS = [
    ("minusDoppler", "Whole, less the Doppler", {"doppler": 0}),
    ("minusLevel", "Whole, less the level and lowpass", {"level": 0}),
    ("minusDrum", "Whole, less the drum", {"drum": 0}),
    ("minusRefl", "Whole, less the reflections", {"reflections": 0}),
]

# (id, source, title, settings, changes, group)
CLIPS = [("dry-chord", "chord", "The organ, dry", None, None, "speeds"),
         ("chorale-chord", "chord", "Chorale, held", {"speed": 0}, None, "speeds"),
         ("tremolo-chord", "chord", "Tremolo, held", {"speed": 1}, None, "speeds"),
         ("switch-chord", "chord", "Chorale, tremolo at 3 s, chorale at 9 s", {"speed": 0}, SWITCH, "speeds"),
         ("brake-chord", "chord", "Tremolo, the brake at 5 s, let off at 10 s", {"speed": 1}, BRAKE, "speeds"),
         ("sweep-chord", "chord", "Speed turned from 0 to 100 over 10 s, from 1 s", {"speed": 0}, SWEEP, "speeds")]
for cid, title, s in LADDER:
    CLIPS.append((cid, "line", title, dict(s, speed=1), None, "ladder"))
for cid, title, s in MINUS:
    CLIPS.append((cid, "line", title, dict(s, speed=1), None, "minus"))
CLIPS += [("dry-line", "line", "The organ line, dry", None, None, "ladder")]
for cid, title, s in (("co", "Coincident (the default)", {}), ("sp", "Spaced", {"spaced": 1}), ("one", "One input (the pair summed, as a Leslie has)", {"mono": 1})):
    CLIPS.append(("mics-%s" % cid, "chord", title, dict(s, speed=0), SWITCH, "mics"))
    CLIPS.append(("mics-%s-mono" % cid, "chord", title + ", folded to mono", dict(s, speed=0), SWITCH, "mics"))
CLIPS += [("dry-pad", "pad", "Slow pad, dry", None, None, "others"),
          ("chorale-pad", "pad", "Slow pad, chorale", {"speed": 0}, None, "others"),
          ("tremolo-pad", "pad", "Slow pad, tremolo", {"speed": 1}, None, "others"),
          ("dry-piano", "piano", "Felt piano, dry", None, None, "others"),
          ("chorale-piano", "piano", "Felt piano, chorale", {"speed": 0}, None, "others"),
          ("tremolo-piano", "piano", "Felt piano, tremolo", {"speed": 1}, None, "others"),
          ("amp3-chord", "chord", "The chord switched, Drive 0.3", {"speed": 0, "drive": 0.3, "amp": 1}, SWITCH, "amp"),
          ("amp6-chord", "chord", "The chord switched, Drive 0.6", {"speed": 0, "drive": 0.6, "amp": 1}, SWITCH, "amp"),
          ("amp10-chord", "chord", "The chord switched, Drive 1", {"speed": 0, "drive": 1.0, "amp": 1}, SWITCH, "amp"),
          ("amp10-line", "line", "The line at tremolo, Drive 1", {"speed": 1, "drive": 1.0, "amp": 1}, None, "amp")]

# The blind round: the switched chord four ways, one of them twice, under letters.
BLIND = [("whole", {"speed": 0}), ("noRefl", {"speed": 0, "reflections": 0}), ("noDrum", {"speed": 0, "drum": 0}),
         ("spaced", {"speed": 0, "spaced": 1}), ("whole", {"speed": 0})]
LETTERS = ["P", "Q", "R", "S", "T"]
ORDER = [2, 0, 3, 4, 1]   # which of BLIND each letter is: the whole model is Q and S


def mono_fold(y):
    return C.mono_deficit(y)[0]


def main():
    out = {"target": TARGET, "sources": {k: [v[0], v[4]] for k, v in SOURCES.items()}, "clips": [], "blind": []}
    src = {k: C.core_render(v[1], v[2], v[3]) for k, v in SOURCES.items()}
    for cid, sk, title, s, ch, group in CLIPS:
        x = src[sk]
        y = x if s is None else C.rotary(x, s, ch)
        mono = cid.endswith("-mono")
        if mono:
            m = (y[:, 0] + y[:, 1]) / 2
            y = np.stack([m, m], 1)
        lu = C.lufs(y)
        gain = 10 ** ((TARGET - lu) / 20)
        peak = float(np.abs(y * gain).max())
        if peak > 0.98:
            gain *= 0.98 / peak
        ev = SOURCES[sk][2]
        f32 = y.astype(np.float32)
        hi = len(count_clicks(f32, FS, events=ev))
        lo = len(low_clicks(f32, FS, ev))
        rec = {"id": cid, "source": sk, "title": title, "group": group, "settings": s, "changes": ch and (ch if len(ch) < 10 else "a sweep"),
               "lufs": lu, "gain_db": 20 * np.log10(gain), "matched": C.lufs(y * gain), "peak": float(np.abs(y * gain).max()),
               "mono": None if mono else mono_fold(y), "clicks": hi, "lowClicks": lo, "audio": "audio/%s.mp3" % cid,
               "dryLufs": C.lufs(x)}
        C.write_mp3(os.path.join(C.HERE, rec["audio"]), y, gain)
        out["clips"].append(rec)
        print("%-16s %6.1f LUFS, gain %+5.1f dB, peak %.2f, mono %s, clicks %d/%d" % (
            cid, lu, rec["gain_db"], rec["peak"], "-" if mono else "%.2f" % rec["mono"], hi, lo))
    for i, letter in enumerate(LETTERS):
        name, s = BLIND[ORDER[i]]
        y = C.rotary(src["chord"], s, SWITCH)
        lu = C.lufs(y)
        gain = 10 ** ((TARGET - lu) / 20)
        rec = {"letter": letter, "is": name, "audio": "audio/blind-%s.mp3" % letter, "lufs": lu, "gain_db": 20 * np.log10(gain),
               "mono": mono_fold(y), "clicks": len(count_clicks(y.astype(np.float32), FS, events=CHORD_EV))}
        C.write_mp3(os.path.join(C.HERE, rec["audio"]), y, gain)
        out["blind"].append(rec)
        print("blind %s = %s" % (letter, name))
    json.dump(out, open(os.path.join(C.HERE, "clips.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
