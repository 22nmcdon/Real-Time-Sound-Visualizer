"""The Turning fifths start (2 Dec): clips that isolate what the owner heard at the start of the loop
study's sets 1 and 4, each row at one gain so matching cannot invent a difference between its clips.

    python3 web/docs/listening/turning-fifths-start/clips.py    renders, audio/, clips.json

Every clip is the pair before the limiter, as the loop study recorded it. `stock` is the core as it is;
`patch` is patch.py's copy, which with no PATCH_ variable is the core to the bit (checked here)."""
import json, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C, patch as PT
C.RENDER["patch"] = PT.patched()
FS = C.FS
AUDIO = os.path.join(HERE, "audio")
TF = {**C.BASE, **C.PRESET["Turning fifths"]}
SNAP = {"PATCH_SNAP": 0.25}
AM = (57, 64, 69, 72)
SET4 = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]

def script(ev, end, first=None, then=None):
    """`first` the setup made, `then` (at, setup) one loaded later, the page's preset browser's Load."""
    L = [["make", FS, C.code_of(first or TF)], ["record", "prelimit", None]]
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev]
    if then: msgs.append((then[0], 0.5, None))
    for t, k, m in sorted(msgs, key=lambda e: (e[0], e[1])):
        L.append(["to", round(t, 4)])
        L.append(["setup", C.code_of(then[1])] if m is None else ["midi", *m])
    return L + [["to", end], ["record", "prelimit"]]

def held(at, end): return [(at, end, n, 85) for n in AM]
def phrase(at, n=3): return [(at + i * 1.4, at + (i + 1) * 1.4 - 0.1, k, 80) for i, ch in enumerate(SET4[:n]) for k in ch]

# Each clip: (id, label, what it is, script, renderer, env, from, to)
LEAD = 4.0
ROWS = [
  ("held", "Set 1's chord: A minor held", [
    ("held-study", "Today, as the study rendered it", "the instrument made 0.2 s before the chord, so Scan has no table yet: set 1's C and D start like this, and A, whose first four seconds are the same to the bit",
     script(held(0.2, 11.5), 11.7), "stock", None, 0.2, 3.2),
    ("held-running", "Today, with the screen running first", "the same chord after the instrument has run 4 s, as it does before anyone plays: Scan starts from the resting screen's table",
     script(held(LEAD + 0.2, LEAD + 11.5), LEAD + 11.7), "stock", None, LEAD + 0.2, LEAD + 3.2),
    ("held-snap", "Screen running, the path snapping", "a patched copy: Scan's path jumps to a new figure when the figure has moved far from it, instead of following over a second",
     script(held(LEAD + 0.2, LEAD + 11.5), LEAD + 11.7), "patch", SNAP, LEAD + 0.2, LEAD + 3.2),
    ("held-later", "Today, later in the same note", "the screen-running render from 5 to 8 s into the chord: what the held sound settles to",
     script(held(LEAD + 0.2, LEAD + 11.5), LEAD + 11.7), "stock", None, LEAD + 5.2, LEAD + 8.2),
  ]),
  ("phrase", "Set 4's opening: Am, F, C", [
    ("phrase-study", "Today, as the study rendered it", "the instrument made 0.2 s before the first chord: set 4's B starts like this",
     script(phrase(0.2), 4.6), "stock", None, 0.2, 4.4),
    ("phrase-running", "Today, with the screen running first", "the same three chords after the instrument has run 4 s",
     script(phrase(LEAD + 0.2), LEAD + 4.6), "stock", None, LEAD + 0.2, LEAD + 4.4),
    ("phrase-snap", "Screen running, the path snapping", "the patched copy, as above",
     script(phrase(LEAD + 0.2), LEAD + 4.6), "patch", SNAP, LEAD + 0.2, LEAD + 4.4),
  ]),
  ("load", "In the instrument: a chord just after loading the preset", [
    ("load-soon", "Chord 0.1 s after Load", "the page opens on the base sine, whose Scan is off; Turning fifths loaded at 3 s and the chord played at 3.1 s, inside the quarter second a load holds Scan still",
     script(held(3.1, 6.2), 6.4, C.BASE, (3.0, TF)), "stock", None, 3.1, 6.1),
    ("load-later", "Chord 1 s after Load", "the same, the chord at 4.0 s, after Scan has read the new screen",
     script(held(4.0, 7.1), 7.3, C.BASE, (3.0, TF)), "stock", None, 4.0, 7.0),
  ]),
]

def level_db(x, w=0.02):
    n = int(w * FS); m = len(x) // n
    return [round(float(10 * np.log10((x[:m * n].reshape(m, n, 2)[k] ** 2).mean() + 1e-20)), 1) for k in range(m)]

def write_mp3(name, y):
    y = y.copy(); f = int(0.03 * FS); y[-f:] *= np.linspace(1, 0, f)[:, None]   # a fade at the end only: the start is the point
    wav = os.path.join(C.BUILD, "tfs-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "128k", os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def main():
    os.makedirs(AUDIO, exist_ok=True)
    # The patched copy at rest is the core, to the bit, on this preset's two phrases.
    idle = all(C.raw_bytes(s, "stock") == C.raw_bytes(s, "patch") for s in (ROWS[0][2][1][3], ROWS[1][2][1][3]))
    assert idle, "the patched copy at rest is not the core"
    out = {"idle_is_core": idle, "rows": []}
    for key, title, clips in ROWS:
        cut = []
        for cid, label, what, L, r, env, t0, t1 in clips:
            x = C.render(L, r, env)
            cut.append(x[int(t0 * FS):int(t1 * FS)])
        # One gain for the row: its first clip to -20 dB RMS, then the whole row held under -1 dB peak.
        ref = cut[0]
        g = 10 ** ((-20 - C.db(np.mean(ref ** 2))) / 20)
        pk = max(np.abs(y).max() for y in cut) * g
        if pk > 0.89: g *= 0.89 / pk
        row = {"key": key, "title": title, "gain_db": round(20 * np.log10(g), 2), "clips": []}
        for (cid, label, what, L, r, env, t0, t1), y in zip(clips, cut):
            row["clips"].append({"id": cid, "label": label, "what": what, "audio": write_mp3(cid, y * g), "level": level_db(y),
                                 "first60": round(C.db(np.mean(y[:int(0.06 * FS)] ** 2)), 1),
                                 "body": round(C.db(np.mean(y[int(0.1 * FS):int(0.7 * FS)] ** 2)), 1),
                                 "settled": round(C.db(np.mean(y[int(1.5 * FS):] ** 2)), 1)})
        out["rows"].append(row)
        print(key, row["gain_db"], [(c["id"], c["first60"], c["body"], c["settled"]) for c in row["clips"]])
    json.dump(out, open(os.path.join(HERE, "clips.json"), "w"), indent=0, separators=(",", ":"))

if __name__ == "__main__":
    main()
