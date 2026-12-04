"""Round 4's clips, from the built instrument (4 Dec): round 2's phrase (a chord held 20 s, a change, another
held 10 s, the 2 s lead-in) on the four sounds - today, and String at 40, 70 and 100 with Pace at its slow end
(0), its default (44) and its fast end (100) - level-matched as round 3's were, each with its three measures
and the line of its motion. And the travel: the measures at every tenth of String at Pace 44, one render each.

    python3 web/docs/listening/scan-string/round4/study4.py   # ../audio4/ and results4.json
    python3 web/docs/listening/scan-string/round4/page4.py    # ../round4.html

Rendered by the core as it is built (common.py's `stock`, core/include), through r4.py's phrase: no law from
the environment, nothing patched.
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r4, common as C, long as LG, long3 as L3

AUDIO = os.path.join(HERE, "..", "audio4")
SOUNDS = r4.SOUNDS
CLIPS = [(s, 0, 44) for s in SOUNDS] + [(s, x, p) for s in SOUNDS for p in (0, 44, 100) for x in (40, 70, 100)]

def cid(sound, x, p): return "%s-s%03d-p%03d" % (sound, x, p)

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "r4-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(C.FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "48k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio4/%s.mp3" % name

def rendered(sound, x, p):
    y, out = C.readings(r4.script(sound, x if x else None, p if x else None), "stock", None)
    H = {l: LG.levels(out, l) for l in "AB"}
    return y, {l: h for l, h in H.items() if len(h) and h.any()}

def job(c):
    sound, x, p = c
    y, H = rendered(sound, x, p)
    lv = C.db(np.mean(y[int(LG.ON1 * C.FS):int(LG.OFF2 * C.FS)] ** 2))
    g = 10 ** ((-20 - lv) / 20)
    pk = np.abs(y * g).max()
    if pk > 0.89: g *= 0.89 / pk
    hs = sorted(H.values(), key=lambda h: -L3.measures(h, *L3.HOLD1)["motion"])
    sw, tr = L3.trace(hs[0])
    return {"id": cid(*c), "sound": sound, "x": x, "pace": p, "audio": write_mp3(cid(*c), y * g), "level": round(lv, 1),
            "hold1": L3.merged([L3.measures(h, *L3.HOLD1) for h in H.values()]),
            "swell": [round(float(v), 4) for v in sw[::3]], "trem": [round(float(v), 4) for v in tr[::3]]}

def travel(job_):
    sound, x = job_
    _, H = rendered(sound, x, 44)
    return sound, x, L3.merged([L3.measures(h, *L3.HOLD1) for h in H.values()])

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    with Pool(4) as pool:
        clips = pool.map(job, CLIPS)
        tr = pool.map(travel, [(s, x) for s in SOUNDS for x in range(0, 101, 10)])
    today = {c["sound"]: c["level"] for c in clips if c["x"] == 0}
    for c in clips: c["vs_today"] = round(c["level"] - today[c["sound"]], 1)
    T = {}
    for s, x, m in tr: T.setdefault(s, {})[x] = m
    json.dump({"clips": clips, "travel": T, "sounds": {k: [C.SOUND[k][0], C.SOUND[k][2]] for k in SOUNDS},
               "phrase": {"on1": LG.ON1, "off1": LG.OFF1, "off2": LG.OFF2, "end": LG.END, "lead": C.LEAD_S, "fps": 10}},
              open(os.path.join(HERE, "results4.json"), "w"), default=float)
    for c in clips: print(c["id"], c["vs_today"], c["hold1"]["motion"], c["hold1"]["share"], c["hold1"]["acf"], flush=True)

if __name__ == "__main__":
    main()
