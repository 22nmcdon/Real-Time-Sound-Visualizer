"""Measured from recordings, for round 12's study (8 Dec): BiVib's grand at the pianist's dummy head, lid closed, open and removed.

    python3 web/docs/listening/lead-over-bed/piano11/lidrec11.py /path/to/BiVib/wav [/path/to/Plath/csv]    # lidrec11.json

The recordings are read to measure and never kept here: only numbers measured from them are (the owner's rule; no recording,
excerpt, impulse response or curve from them enters the instrument). Source: S. Papetti, F. Avanzini and F. Fontana, BiVib, an
audio-tactile piano sample library (Zenodo 2573232, 2019), CC BY-NC-SA 4.0: a Yamaha Disklavier grand, each key at ten MIDI
velocities, binaural at a KEMAR 45BM with G.R.A.S. 40AP ear microphones at the pianist's seat, lids closed, open and removed. Only
the C keys at velocities 45 and 100 were fetched (six of the archive's seventeen solid blocks, by HTTP range).

Measured, each a mean over the two ears' powers:
- third-octave levels in a note's first 300 ms and in its first 2 s, by register, and the closed-minus-open and removed-minus-open
  ratios (dB);
- the share above 2 kHz in the first 300 ms and the spectral centroid, the brightness check's measure, at C3, C4 and C5 - set
  beside the model's base and at its player point. The KEMAR's ear canals lift 2 to 5 kHz by 10 to 15 dB at the eardrum
  microphone, which the model's points do not have, so the recordings' share above 2 kHz reads high by that much at most;
- the early decay time (the Schroeder integral from 0 to -10 dB, times six) broadband and by octave, closed against open.
"""
import json, math, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
LIDS = ("closed", "open", "removed"); KEYS = ("C1", "C2", "C3", "C4", "C5", "C6", "C7"); VELS = ("45_55", "100_110")
TH = [1000 * 2 ** (i / 3) for i in range(-15, 13)]          # 31.5 Hz to 16 kHz

def read(path):
    w = wave.open(path); n = w.getnframes(); fs = w.getframerate(); b = np.frombuffer(w.readframes(n), np.uint8).reshape(-1, 3)
    x = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)); x = np.where(x >= 1 << 23, x - (1 << 24), x)
    return x.reshape(-1, w.getnchannels()).astype(float) / (1 << 23), fs
def onset(x, fs):
    e = np.abs(x).max(1); return int(np.argmax(e > 0.1 * e.max()))
def thirds(x, fs, t):
    """Third-octave levels (dB, mean of the ears' powers) of the first t s from the onset."""
    i = onset(x, fs); seg = x[i:i + int(t * fs)]; n = len(seg); w = np.hanning(n)[:, None]
    P = (np.abs(np.fft.rfft(seg * w, axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(n, 1 / fs)
    return [10 * math.log10(P[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-30) for c in TH]
def bright(y, fs, t=0.3):
    i = onset(y if y.ndim == 2 else y[:, None], fs); seg = (y[i:i + int(t * fs)] if y.ndim == 2 else y[i:i + int(t * fs), None])
    n = len(seg); P = (np.abs(np.fft.rfft(seg * np.hanning(n)[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(n, 1 / fs)
    return 10 * math.log10(P[f > 2000].sum() / P.sum()), float((f * P).sum() / P.sum())
def plath(root):
    """Plath, Bader et al. (ISMA 2019, Zenodo 3271370, CC BY 4.0): a concert grand at the player in an anechoic room, an HSU 3.2
    dummy head, after its year in a hall (PROD08), two takes a key; the brightness check and third octaves of the first 300 ms."""
    out = {}
    for key, n in (("C1", 4), ("C2", 16), ("C3", 28), ("C4", 40), ("C5", 52), ("C6", 64), ("C7", 76)):
        for take in (0, 1):
            p = os.path.join(root, "D1_PROD08_%02d_0000_M%04d.csv" % (n, take))
            if not os.path.exists(p): continue
            a = np.loadtxt(p, delimiter=";", skiprows=1); fs = round(1 / (a[1, 0] - a[0, 0])); x = a[:, 3:5]
            out["%s %d" % (key, take)] = {"bright": bright(x, fs), "early": thirds(x, fs, 0.3), "peak_force_n": float(np.abs(a[:, 1]).max())}
    return out
def edt(x, fs, band=None):
    i = onset(x, fs); y = x[i:]
    if band:
        Y = np.fft.rfft(y, axis=0); f = np.fft.rfftfreq(len(y), 1 / fs); Y[(f < band / 2 ** 0.5) | (f >= band * 2 ** 0.5)] = 0; y = np.fft.irfft(Y, len(y), axis=0)
    e = (y ** 2).mean(1)[::-1].cumsum()[::-1]; d = 10 * np.log10(e / e[0] + 1e-30)
    j = int(np.argmax(d < -10)); v = 6 * j / fs if j else None
    return v if v is not None and v < 30 else None      # a band with nothing in it (under the fundamental) gives no decay

# ---- the nulls ----
_fs = 96000; _t = np.arange(_fs) / _fs
_x = np.stack([np.sin(2 * np.pi * 3000 * _t)] * 2, 1)
assert bright(_x, _fs)[0] > -0.1 and abs(bright(np.stack([np.sin(2 * np.pi * 500 * _t)] * 2, 1), _fs)[1] - 500) < 5
_d = np.stack([np.exp(-_t * 6.91 / 1.0) * np.sin(2 * np.pi * 440 * _t)] * 2, 1)       # T60 of 1 s: an EDT of 1 s
assert abs(edt(_d, _fs) - 1.0) < 0.03, edt(_d, _fs)

def model_bright():
    """The model's middle at the brightness check's touches, read the same way: the base (mono) and at the player."""
    for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
    sys.path.insert(0, HERE); import common11 as C11
    R = json.load(open(os.path.join(HERE, "results11.json"))); L = {nm: full for nm, full, _ in R["thump11"]["ladder"]}
    out = {}
    for nm, lab in (("n0", "the model's base"), ("n2", "+ the radiation"), ("n3", "at the player"), ("n6", "the best")):
        for key, k in (("C3", 48), ("C4", 60), ("C5", 72)):
            for vel, v in (("45_55", 45), ("100_110", 100)):
                out.setdefault(lab, {})["%s %s" % (key, vel)] = bright(C11.any_piano(L[nm], [(0.0, 1.5, k, v)], 1.5), C11.FS)
    return out

def main():
    root = sys.argv[1]; out = {"source": "BiVib (Papetti, Avanzini, Fontana; Zenodo 2573232), CC BY-NC-SA 4.0; KEMAR at the pianist's seat",
                               "thirds_hz": TH, "early": {}, "two_s": {}, "bright": {}, "edt": {}}
    for lid in LIDS:
        for key in KEYS:
            for vel in VELS:
                p = os.path.join(root, "Grand", "binaural samples", "grand-" + lid, "%s_%s.wav" % (key, vel))
                if not os.path.exists(p): continue
                x, fs = read(p); tag = "%s %s %s" % (lid, key, vel)
                out["early"][tag] = thirds(x, fs, 0.3); out["two_s"][tag] = thirds(x, fs, 2.0); out["bright"][tag] = bright(x, fs)
                out["edt"][tag] = {"all": edt(x, fs), **{str(b): edt(x, fs, b) for b in (125, 250, 500, 1000, 2000, 4000)}}
    if len(sys.argv) > 2: out["plath"] = plath(sys.argv[2])
    out["model"] = model_bright()
    json.dump(out, open(os.path.join(HERE, "lidrec11.json"), "w"), indent=1)
    print("lidrec11.json", len(out["early"]))

if __name__ == "__main__":
    main()
