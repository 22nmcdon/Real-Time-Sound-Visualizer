"""Round 24's diagnosis (the owner's addendum, 9 Dec): our onset against a real piano's, by measures that depend little on where a
microphone sits - for diagnosis only. Nothing in the model, the page or the repository is derived from the recordings: no impulse
response, wavetable, filter, spectrum or envelope is taken from them as a target, none of their audio is on the page, and they are
read from a folder outside the repository and deleted when the round is done. The numbers below say which part of ours to look at;
any change is set by the model's physics and the published research (research.md).

    python3 web/docs/listening/lead-over-bed/piano24/diag24.py IOWA_DIR     # diag24.json

The reference is the University of Iowa Musical Instrument Samples' Steinway model B (Lawrence Fritts, Electronic Music Studios, 2001):
every note at pp, mf and ff, two Neumann KM 84s 8 inches over the bass and treble strings, in a room. Ours is each note alone at 35, 70
and 110, at the player and at the audience. Neither microphone stands where ours do, so only readings within a note are compared - each
note against its own body - since a microphone's place moves a note's level and its colour a great deal but moves its onset and its body
alike (both pass through the same path). Read:

  - the onset (its first 10 and 30 ms) against its body (0.2 to 0.4 s), in three bands: under 0.7 f0 (where the thump is), 0.7 f0 to
    2 kHz (the string's own partials) and over 2 kHz (the hammer's and the string's bite); each band's power per second, noise subtracted;
  - the onset's timing in its first 50 ms: when each band reaches its loudest, from the note's start;
  - how each trends from G3 to C7, note to note.

A note's start is found the same way in both: the first millisecond within 20 dB of the note's loudest, then back while the level stays
10 dB over the floor before it and within 45 dB of the loudest. The nulls: ours read against its own known key-down (0.1 s) must find the start
at one latency within a few ms for every note (the render's sound reaches its points about 10 ms after the key); a recording delayed by 50 ms must read the same; and a thump added under 0.7 f0 must move the low band's onset and nothing else.
"""
import json, os, struct, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common24 as C24
FS = 44100; KEYS = list(range(55, 97)); VELS = {"pp": 35, "mf": 70, "ff": 110}; AUD = "+mic=audR"
FL = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
def read_aiff(path):
    b = open(path, "rb").read(); assert b[:4] == b"FORM" and b[8:12] == b"AIFF"; i = 12; ch = bits = None; data = None
    while i < len(b) - 8:
        cid, n = b[i:i + 4], struct.unpack(">I", b[i + 4:i + 8])[0]; body = b[i + 8:i + 8 + n]
        if cid == b"COMM":
            ch, frames, bits = struct.unpack(">hIh", body[:8]); e = struct.unpack(">H", body[8:10])[0]; m = struct.unpack(">Q", body[10:18])[0]
            rate = m * 2.0 ** (e - 16383 - 63); assert abs(rate - FS) < 1, rate
        elif cid == b"SSND": off = struct.unpack(">I", body[:4])[0]; data = body[8 + off:]
        i += 8 + n + (n & 1)
    assert bits == 16; x = np.frombuffer(data, dtype=">i2").astype(np.float64) / 32768; return x.reshape(-1, ch)
def env_ms(y): n = FS // 1000; m = len(y) // n; return 10 * np.log10(np.mean(y[:m * n].reshape(m, n) ** 2, 1) + 1e-20)
def start_of(y):
    """The first millisecond within 20 dB of the loudest, then back while the level stays 10 dB over the floor before it and within 45 dB of
    the loudest: so a recording's noise, or silence put before it, moves the start no more than its own level does."""
    e = env_ms(y); pk = int(np.argmax(e)); c = int(np.argmax(e > e[pk] - 20))
    pre = e[max(0, c - 230):max(0, c - 30)]; floor = float(np.median(pre)) if len(pre) > 50 else -200.0
    thr = max(floor + 10, e[pk] - 45); s = c
    while s > 0 and e[s - 1] > thr: s -= 1
    return s * (FS // 1000), float(e[pk] - floor)
def bands(k): f0 = 440 * 2 ** ((k - 69) / 12); return [(0, 0.7 * f0), (0.7 * f0, 2000), (2000, 16000)]
def bandpow(y, lo, hi):
    if len(y) < 16: return 0.0
    w = np.hanning(len(y)); P = np.abs(np.fft.rfft(y * w, 1 << 16)) ** 2 / np.sum(w ** 2); f = np.fft.rfftfreq(1 << 16, 1 / FS)
    return float(np.sum(P[(f >= lo) & (f < hi)]))
def bandenv(y, lo, hi, n=2):   # a band's level over 2 ms frames, by the FFT of each frame (no filter's own delay)
    m = len(y) // (n * FS // 1000); L = n * FS // 1000
    return np.array([bandpow(y[i * L:(i + 1) * L], lo, hi) for i in range(m)])
def timing(y, s, lo, hi):
    """A band's envelope over the first 50 ms: the note from 20 ms before its start to 120 ms after, band-passed in the frequency domain (no
    filter's delay; its ringing is about 1/bandwidth, 3 ms for the band under C5's 0.7 f0), then 2 ms frames. When the band first comes within
    6 dB of its loudest in those 50 ms, when it is loudest (3-frame mean), and its energy's centre in time, each from the note's start, ms."""
    a = max(0, s - int(0.02 * FS)); seg = y[a:s + int(0.12 * FS)]; n = 1 << int(np.ceil(np.log2(len(seg) * 2)))
    F = np.fft.rfft(seg, n); f = np.fft.rfftfreq(n, 1 / FS); F[(f < lo) | (f >= hi)] = 0; z = np.fft.irfft(F, n)[:len(seg)][s - a:s - a + int(0.05 * FS)]
    L = 2 * FS // 1000; m = len(z) // L; p = np.mean(z[:m * L].reshape(m, L) ** 2, 1); ps = np.convolve(p, np.ones(3) / 3, "same"); db = 10 * np.log10(ps + 1e-30)
    t = np.arange(m) * 2 + 1.0; return {"rise_ms": float(t[np.argmax(db > db.max() - 6)]), "max_ms": float(t[np.argmax(db)]), "centre_ms": float(np.sum(t * p) / (np.sum(p) + 1e-30)), "env_db": [float(v - db.max()) for v in db]}
def read_note(x, k, noise_floor_seconds=None):
    y = x.mean(1); s, snr = start_of(y)
    pre = y[max(0, s - int(0.25 * FS)):max(0, s - int(0.02 * FS))]   # the floor: before the note (empty for ours)
    out = {"start_s": s / FS, "snr_db": snr, "bands": []}
    for lo, hi in bands(k):
        nz = bandpow(pre, lo, hi) / max(len(pre), 1) if len(pre) > FS // 100 else 0.0
        def pw(a, b): seg = y[s + int(a * FS):s + int(b * FS)]; return max(bandpow(seg, lo, hi) / len(seg) - nz, 1e-30)
        body = pw(0.2, 0.4); e = bandenv(y[s:s + int(0.05 * FS)], lo, hi)
        out["bands"].append({"p10_db": 10 * np.log10(pw(0, 0.01)), "p30_db": 10 * np.log10(pw(0, 0.03)), "body_db": 10 * np.log10(body), "timing": timing(y, s, lo, hi),
                             "o10_vs_body": 10 * np.log10(pw(0, 0.01) / body), "o30_vs_body": 10 * np.log10(pw(0, 0.03) / body),
                             "body_over_noise": 10 * np.log10((body + nz) / (nz + 1e-30)) if nz > 0 else 200.0, "peak_ms": float(np.argmax(e) * 2 + 1)})
    return out
def _ours(a):
    mic, k, v = a; x = C24.any_piano("r24" + mic, [(0.1, 1.2, k, v)], 1.6); r = read_note(x, k); r["start_err_ms"] = (r["start_s"] - 0.1) * 1000; return a, r
def _real(a):
    d, k, v = a; f = os.path.join(IOWA, "Piano.%s.%s%d.aiff" % (v, FL[k % 12], k // 12 - 1)); x = read_aiff(f); return a, read_note(x[:int(min(len(x), FS * 30))], k)
IOWA = None
def main():
    global IOWA; IOWA = sys.argv[1]; out = {"keys": KEYS, "real": {}, "ours": {}}
    with ProcessPoolExecutor(4) as E:
        for (d, k, v), r in E.map(_real, [(None, k, v) for k in KEYS for v in VELS]): out["real"]["%d|%s" % (k, v)] = r
        for (mic, k, v), r in E.map(_ours, [(mic, k, v) for mic in ("", AUD) for k in KEYS for v in VELS.values()]): out["ours"]["%s|%d|%d" % ("au" if mic else "pl", k, v)] = r
    # the nulls
    er = [r["start_err_ms"] for r in out["ours"].values()]
    nl = {"ours: the start found after the known key-down, ms (least, median, most)": [min(er), float(np.median(er)), max(er)]}
    x = read_aiff(os.path.join(IOWA, "Piano.mf.C5.aiff"))[:30 * FS]; a = read_note(x, 72); b = read_note(np.vstack([np.zeros((int(0.05 * FS), 2)), x]), 72)
    nl["the recording delayed 50 ms: the readings moved, worst dB"] = max(abs(p["o30_vs_body"] - q["o30_vs_body"]) for p, q in zip(a["bands"], b["bands"]))
    y = C24.any_piano("r24", [(0.1, 1.2, 72, 70)], 1.6); t = np.arange(len(y)) / FS; f0 = 440 * 2 ** (3 / 12)
    th = np.zeros(len(t)); i0, n = start_of(y.mean(1))[0], int(0.03 * FS); th[i0:i0 + n] = 0.05 * np.sin(2 * np.pi * 0.35 * f0 * t[:n]) * np.hanning(n)
    a, b = read_note(y, 72), read_note(y + th[:, None], 72)
    nl["a thump added under 0.7 f0 (C5): each band's 30 ms onset moved, dB"] = [q["o30_vs_body"] - p["o30_vs_body"] for p, q in zip(a["bands"], b["bands"])]
    for side in ("real", "ours"):   # the frame-by-frame envelopes stay out of what is kept: only the readings above are a diagnosis's to keep
        for r in out[side].values():
            for b in r["bands"]: b["timing"].pop("env_db", None)
    out["nulls"] = nl; json.dump(out, open(os.path.join(HERE, "diag24.json"), "w"), indent=1, default=float); print(json.dumps(nl))
if __name__ == "__main__": main()
