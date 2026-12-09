"""Round 24's (2): our onset taken apart into the parts the model has, G4 to E5 at pp, mf and ff, at both points.

    python3 web/docs/listening/lead-over-bed/piano24/measure24.py        # measure24.json

The paths are linear (round 16), so three renders of a note give its parts exactly: the keybed knock is the render less the same without it
("noknock16"), the thump the render without the knock less the same without the thump too ("nolow16": the voice's part under 0.7 of its
fundamental), and the string what is left - the voice over 0.7 f0, through the board and the room, as every part is. The board in this model
is a path and not a source: the hammer's impact reaches it only as the thump (and the knock's own share), so it has no line of its own.

Each part is read against the string's own onset: its level (its energy over the first 100 ms, and its loudest 5 ms) against the string's,
its spectrum (centroid, and the octave band holding most of its energy) and its timing (where it first comes within 20 dB of its own loudest
5 ms, against where the string does). The nulls: the same reading with the thump 6 dB up and with the knock 6 dB up must move that part's
level by 6 dB and leave the others; a part switched off must read as nothing.
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common24 as C24
FS = C24.FS; OUT = os.path.join(HERE, "measure24.json"); AUD = "+mic=audR"; ON = 0.1
KEYS = list(range(67, 77)); VELS = {"pp": 35, "mf": 70, "ff": 110}
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
def render(m, k, v): return C24.any_piano(m, [(ON, 1.0, k, v)], 1.3).mean(1)
def frames(x, w=0.005):
    n = int(w * FS); i0 = int(ON * FS); y = x[i0:i0 + int(0.2 * FS)]; m = len(y) // n
    return 10 * np.log10(np.mean(y[:m * n].reshape(m, n) ** 2, 1) + 1e-30)
def e100(x): i0 = int(ON * FS); return 10 * np.log10(np.mean(x[i0:i0 + int(0.1 * FS)] ** 2) + 1e-30)
def spec(x):
    i0 = int(ON * FS); y = x[i0:i0 + int(0.1 * FS)] * np.hanning(int(0.1 * FS)); P = np.abs(np.fft.rfft(y, 1 << 14)) ** 2; f = np.fft.rfftfreq(1 << 14, 1 / FS)
    cent = float(np.sum(f * P) / (np.sum(P) + 1e-30)); edges = 31.25 * 2.0 ** np.arange(0, 10)
    bands = [float(np.sum(P[(f >= a) & (f < 2 * a)])) for a in edges]; return cent, float(edges[int(np.argmax(bands))]), [10 * np.log10(b / (max(bands) + 1e-30) + 1e-30) for b in bands]
def onset_ms(x):
    fr = frames(x); pk = fr.max(); return float(np.argmax(fr > pk - 20) * 5.0), float(np.argmax(fr) * 5.0), float(pk)
def parts(m, k, v):
    full, nk, nkl = render(m, k, v), render(m + "+noknock16", k, v), render(m + "+noknock16+nolow16", k, v)
    return {"knock": full - nk, "thump": nk - nkl, "string": nkl}
def read(m, k, v):
    p = parts(m, k, v); s = p["string"]; s100, (s_on, s_pk, s_peak) = e100(s), onset_ms(s); out = {}
    for name, x in p.items():
        on, pk, peak = onset_ms(x); c, band, bands = spec(x)
        out[name] = {"e100_vs_string": e100(x) - s100, "peak5_vs_string": peak - s_peak, "first_ms": on, "peak_ms": pk, "first_vs_string_ms": on - s_on,
                     "centroid_hz": c, "band_hz": band, "bands_db": bands}
    out["string"]["e100_db"] = s100; return out
def _job(a):
    m, k, v = a; return a, read(m, k, v)
def main():
    C24.build(); R = {}
    jobs = [("r24" + mic, k, v) for mic in ("", AUD) for k in KEYS for v in VELS.values()]
    jobs += [("r24" + ex + mic, k, 70) for ex in ("+thumpdb22=6", "+kk=14.43") for mic in ("", AUD) for k in (67, 72, 76)]
    with ProcessPoolExecutor(4) as E:
        for (m, k, v), r in E.map(_job, jobs): R["%s|%d|%d" % (m, k, v)] = r
    # the nulls: a doubled thump, a doubled knock, and a part switched off
    nulls = {}
    for ex, part in (("+thumpdb22=6", "thump"), ("+kk=14.43", "knock")):
        for mic in ("", AUD):
            for k in (67, 72, 76):
                a, b = R["r24%s|%d|70" % (mic, k)], R["r24%s%s|%d|70" % (ex, mic, k)]
                nulls["%s up 6 dB, %s, %s" % (part, "audience" if mic else "player", nm(k))] = {q: b[q]["e100_vs_string"] - a[q]["e100_vs_string"] for q in ("knock", "thump")}
    off = parts("r24+noknock16+nolow16", 72, 70)
    nulls["switched off (C5, mf, player): knock and thump energy, dB"] = [e100(off["knock"]), e100(off["thump"])]
    json.dump({"keys": KEYS, "vels": VELS, "reads": R, "nulls": nulls}, open(OUT, "w"), indent=1, default=float); print("measure24.json")
if __name__ == "__main__": main()
