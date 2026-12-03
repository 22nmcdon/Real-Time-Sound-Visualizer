"""Scan String's listening page: the clips and their numbers, into audio/ and results.json.

    python3 web/docs/listening/scan-string/study.py   # renders through build.py's patched copy of the core
    python3 web/docs/listening/scan-string/page.py    # index.html

Four sounds, each at nought (the core as it is), at four points of the proposed travel and at full,
played through the whole instrument with the instrument running two seconds before the first note
(common.py's lead-in), and matched in loudness. Crossed hands is also played through the loop study's
prototype at its 20 and at full, beside the proposal's, so the two engines and the two laws can be
heard side by side.
"""
import json, os, shutil, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C, measures as M, laws

AUDIO = os.path.join(HERE, "audio")
FS = C.FS
POINTS = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
LISTEN = ["crossed", "pad", "fifths", "saw"]
LAW = "even"

def fifths():
    """Turning fifths' own line: play fifths. A fifth held three seconds, a fourth higher, then lower."""
    seq = [[45, 52, 57, 64], [50, 57, 62, 69], [43, 50, 55, 62]]
    ev = []
    for i, ch in enumerate(seq):
        ev += [(0.2 + 3.2 * i, 0.2 + 3.2 * i + 3.0, n, 85) for n in ch]
    return ev, 0.2 + 3.2 * 3

def script(sound):
    if sound != "fifths": return C.script(sound)
    ev, end = fifths()
    L = [["make", FS, C.code_of(dict(C.SOUND[sound][1]))], ["record", "prelimit", None]]
    msgs = [(a, 1, (0x90, n, v)) for a, b, n, v in ev] + [(b, 0, (0x80, n, 0)) for a, b, n, v in ev]
    for t, _, m in sorted(msgs, key=lambda e: (e[0], e[1])): L += [["to", round(t, 4)], ["midi", *m]]
    L += [["to", end + C.TAIL], ["record", "prelimit"]]
    return L, end + C.TAIL

CLIPS = [(s, LAW, x) for s in LISTEN for x in POINTS] + [("crossed", "ring", 0.2), ("crossed", "ring", 1.0)]

def cid(sound, law, x): return "%s-%s-%03d" % (sound, law if x > 0 else "today", round(x * 100))

def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "s-" + name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio/%s.mp3" % name

def loud(x, t0, t1): return C.db(np.mean(x[int(t0 * FS):int(t1 * FS)] ** 2))

def job(c):
    sound, law, x = c
    L, end = script(sound)
    env = laws.env(law, x)
    y = C.render(L, "proto" if env else "stock", env)
    dry = C.render(L, "stock", None)
    lv = loud(y, 0.2, end)
    g = 10 ** ((-20 - lv) / 20)
    pk = np.abs(y * g).max()
    if pk > 0.89: g *= 0.89 / pk
    st = M.stats(y, 0.2, end)
    return {"id": cid(*c), "sound": sound, "law": law, "x": x, "audio": write_mp3(cid(*c), y * g),
            "level": round(lv, 1), "vs_today": round(lv - loud(dry, 0.2, end), 1), "gain_db": round(20 * np.log10(g), 1),
            "colour": None if x == 0 else M.colour_dist(y, dry, 0.2, end), **st}

def at_rest():
    """The patched copy at nought is the core to the bit, on every sound; and its null, a ten-thousandth, is not."""
    out = []
    for s in LISTEN + ["sine"]:
        L, _ = script(s)
        stock = C.raw_bytes(L, "stock")
        out.append({"sound": C.SOUND[s][0], "at_nought": C.raw_bytes(L, "proto", laws.LAWS[LAW](0)) == stock,
                    "null_differs": C.raw_bytes(L, "proto", laws.LAWS[LAW](1e-4)) != stock})
    assert all(r["at_nought"] and r["null_differs"] for r in out), out
    return out

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    with Pool(4) as p: clips = p.map(job, CLIPS)
    rest = at_rest()
    print("at rest", rest)
    res = {"at_rest": rest, "clips": clips, "points": POINTS, "law": LAW, "sounds": {k: [C.SOUND[k][0], C.SOUND[k][2]] for k in LISTEN}}
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    for c in clips: print(c["id"], c["level"], c["vs_today"], c["colour"])

if __name__ == "__main__":
    main()
