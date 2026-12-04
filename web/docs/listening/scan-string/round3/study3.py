"""Round 3's clips: round 2's phrase (a chord held 20 s, a change, another held 10 s, the 2 s lead-in) on the
four sounds - today, round 1 at 70 and 100, each round-3 law at 40, 70 and 100 - level-matched, each with
its three measures and the line of its motion for the page.

    python3 web/docs/listening/scan-string/round3/study3.py   # ../audio3/ and results3.json
    python3 web/docs/listening/scan-string/round3/page3.py    # ../round3.html
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "round2"))
import common as C, laws, long as LG, long3 as L3

AUDIO = os.path.join(HERE, "..", "audio3")
SOUNDS = ["crossed", "pad", "fifths", "saw"]
NEW = ["slow", "spread", "wander", "drift"]
CLIPS = [(s, "today", 0) for s in SOUNDS] + [(s, "even", x) for s in SOUNDS for x in (0.7, 1.0)] + \
        [(s, l, x) for s in SOUNDS for l in NEW for x in (0.4, 0.7, 1.0)]

def cid(sound, law, x): return "%s-%s-%03d" % (sound, law, round(x * 100))

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "r3-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(C.FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "48k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio3/%s.mp3" % name

def loud(y): return C.db(np.mean(y[int(LG.ON1 * C.FS):int(LG.OFF2 * C.FS)] ** 2))

def job(c):
    sound, law, x = c
    env = laws.env(law, x) if law != "today" else None
    y, H = LG.run(sound, "proto" if env else "stock", env)
    lv = loud(y)
    g = 10 ** ((-20 - lv) / 20)                 # round 2's level match: -20 dB over the phrase, peaks under 0.89
    pk = np.abs(y * g).max()
    if pk > 0.89: g *= 0.89 / pk
    # The line: the hand that moves more (Crossed hands has two), its swell and tremolo along the phrase.
    hs = sorted(H.values(), key=lambda h: -L3.measures(h, *L3.HOLD1)["motion"])
    sw, tr = L3.trace(hs[0])
    return {"id": cid(*c), "sound": sound, "law": law, "x": x, "audio": write_mp3(cid(*c), y * g),
            "level": round(lv, 1), "gain_db": round(20 * np.log10(g), 1),
            "hold1": L3.merged([L3.measures(h, *L3.HOLD1) for h in H.values()]),
            "hold2": L3.merged([L3.measures(h, *L3.HOLD2) for h in H.values()]),
            "swell": [round(float(v), 4) for v in sw[::3]], "trem": [round(float(v), 4) for v in tr[::3]]}

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    with Pool(4) as p: clips = p.map(job, CLIPS)
    today = {c["sound"]: c["level"] for c in clips if c["law"] == "today"}
    for c in clips: c["vs_today"] = round(c["level"] - today[c["sound"]], 1)
    json.dump({"clips": clips, "laws": ["even"] + NEW, "sounds": {k: [C.SOUND[k][0], C.SOUND[k][2]] for k in SOUNDS},
               "phrase": {"on1": LG.ON1, "off1": LG.OFF1, "off2": LG.OFF2, "end": LG.END, "lead": C.LEAD_S, "fps": 10}},
              open(os.path.join(HERE, "results3.json"), "w"), default=float)
    for c in clips: print(c["id"], c["level"], c["vs_today"], c["hold1"]["motion"], c["hold1"]["share"], c["hold1"]["acf"], flush=True)

if __name__ == "__main__":
    main()
