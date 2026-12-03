"""Round 2's clips: the long phrase (a chord held 20 s, a change, another held 10 s) on the four sounds,
today and under each law at 40, 70 and 100, level-matched, each with its tremolo measured.

    python3 web/docs/listening/scan-string/round2/study2.py   # audio2/ and results2.json
    python3 web/docs/listening/scan-string/round2/page2.py    # ../round2.html
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import common as C, laws, long as LG

AUDIO = os.path.join(HERE, "..", "audio2")
SOUNDS = ["crossed", "pad", "fifths", "saw"]
LAWS = ["even", "calm", "swing"]
POINTS = [0.4, 0.7, 1.0]
CLIPS = [(s, "today", 0) for s in SOUNDS] + [(s, l, x) for s in SOUNDS for l in LAWS for x in POINTS]

def cid(sound, law, x): return "%s-%s-%03d" % (sound, law, round(x * 100))

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "r2-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(C.FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "48k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio2/%s.mp3" % name

def loud(y): return C.db(np.mean(y[int(LG.ON1 * C.FS):int(LG.OFF2 * C.FS)] ** 2))

def merged(H, fn):
    """A measure over both hands where there are two (Crossed hands): their powers averaged."""
    vals = [fn(h) for h in H.values()]
    if isinstance(vals[0], dict): return {k: round(C.db(np.mean([10 ** (v[k] / 10) for v in vals])), 1) for k in vals[0]}
    if isinstance(vals[0], list): return [[a[0], round(C.db(np.mean([10 ** (v[i][1] / 10) for v in vals])), 1)] for i, a in enumerate(vals[0])]
    return vals[0]

def job(c):
    sound, law, x = c
    env = laws.env(law, x) if law != "today" else None
    y, H = LG.run(sound, "proto" if env else "stock", env)
    lv = loud(y)
    g = 10 ** ((-20 - lv) / 20)
    pk = np.abs(y * g).max()
    if pk > 0.89: g *= 0.89 / pk
    return {"id": cid(*c), "sound": sound, "law": law, "x": x, "audio": write_mp3(cid(*c), y * g),
            "level": round(lv, 1), "gain_db": round(20 * np.log10(g), 1),
            "hold1": merged(H, lambda h: LG.bands(h, *LG.HOLD1)), "hold2": merged(H, lambda h: LG.bands(h, *LG.HOLD2)),
            "after": merged(H, lambda h: LG.bands(h, LG.ON2, LG.ON2 + 3)),
            "course": merged(H, LG.course)}

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    with Pool(4) as p: clips = p.map(job, CLIPS)
    today = {c["sound"]: c["level"] for c in clips if c["law"] == "today"}
    for c in clips: c["vs_today"] = round(c["level"] - today[c["sound"]], 1)
    json.dump({"clips": clips, "laws": LAWS, "points": POINTS, "sounds": {k: [C.SOUND[k][0], C.SOUND[k][2]] for k in SOUNDS},
               "phrase": {"on1": LG.ON1, "off1": LG.OFF1, "off2": LG.OFF2, "end": LG.END, "lead": C.LEAD_S}},
              open(os.path.join(HERE, "results2.json"), "w"), indent=1)
    for c in clips: print(c["id"], c["level"], c["vs_today"], c["hold1"], c["hold2"])

if __name__ == "__main__":
    main()
