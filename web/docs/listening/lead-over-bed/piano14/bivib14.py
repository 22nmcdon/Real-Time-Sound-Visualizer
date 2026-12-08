"""Round 14's additions A, C and D: BiVib's grand (CC BY-NC-SA 4.0; Papetti, Avanzini and Fontana, DAFx-18, Zenodo 2573232) measured,
numbers only. The recordings are read in the scratchpad a block at a time and deleted; nothing of them is kept here but these numbers.

    python3 bivib14.py DIR      # measures every .wav under DIR into bivib14.json (merged with what is there)

Each file is one key at one velocity (BiVib's ten, 12 to 111), binaural at the bench. Resampled to 48 kHz, from its onset: its peak
over 0.5 s and its RMS over the first 50 ms (dB, for loudness growth), its loudness over 1 s (LUFS, the house meter), the share above
2 kHz from 40 ms for 300 ms (round 13's measure) and from onset for 300 ms (the neighbour measure), the mono loss and the correlation
over 2 s, and third octaves over the first 300 ms.
"""
import json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
import lidrec11 as LR
import measures4 as M4
import study13 as S13
FS = 48000; OUT = os.path.join(HERE, "bivib14.json")
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def midi(name):
    m = re.match(r"([A-G]#?)(\d)", name); return 12 * (int(m.group(2)) + 1) + NAMES.index(m.group(1))
def to48(x, fs):
    if fs == FS: return x
    n = len(x); m = int(round(n * FS / fs)); X = np.fft.rfft(x, axis=0); Y = X[:m // 2 + 1] * (m / n); return np.fft.irfft(Y, m, axis=0)
def measure(x):
    i = LR.onset(x, FS); seg = x[max(0, i - int(0.01 * FS)):]
    return {"peak_db": 20 * math.log10(np.abs(x[i:i + int(0.5 * FS)]).max()), "attack_db": 10 * math.log10(np.mean(x[i:i + int(0.05 * FS)] ** 2)),
            "lufs": M4.C.lufs(seg[:FS]), "share40": S13.share40(x), "share0": LR.bright(x, FS)[0],
            "mono_loss": M4.mono_loss(seg[:2 * FS]), "corr": M4.corr(seg[:2 * FS]), "thirds": [float(v) for v in LR.thirds(x, FS, 0.3)]}
# the nulls: a tone the same in both ears loses nothing in mono; a 3 kHz tone is all over 2 kHz; the resampler keeps a 1 kHz tone's level
_t = np.arange(2 * FS) / FS; _x = np.stack([0.1 * np.sin(2 * np.pi * 440 * _t)] * 2, 1); _x[:200] = 0
assert abs(M4.mono_loss(_x)) < 0.01 and S13.share40(np.stack([np.sin(2 * np.pi * 3000 * _t)] * 2, 1)) > -0.1
_r = to48(np.sin(2 * np.pi * 1000 * np.arange(96000) / 96000)[:, None], 96000); assert abs(np.sqrt(np.mean(_r[1000:-1000] ** 2)) - 0.7071) < 0.005

def main(root):
    R = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for dp, _, fs_ in os.walk(root):
        for f in sorted(fs_):
            if not f.endswith(".wav"): continue
            lid = os.path.basename(dp).replace("grand-", ""); name = f[:-4]; key = midi(name); vel = int(name.split("_")[1])
            x, fs = LR.read(os.path.join(dp, f)); x = to48(x, fs)
            R.setdefault(lid, {})["%d %d" % (key, vel)] = measure(x)
    json.dump(R, open(OUT, "w"), indent=0)
    print("bivib14:", {k: len(v) for k, v in R.items()}, flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
