"""The owner's "perfect" low notes (round 33): what the model does in the bass's tuning, from the strings themselves (solo 6, the voices'
raw bridge force), A0 to C3 at v80 held 5 s:
  - f1 against equal temperament (cents), and the stretch the model's tuning gives (piano6::stretchCents, 2:1 octaves);
  - B, fitted to the first eight partials' frequencies (f_n = n f0 sqrt(1 + B n^2));
  - the unison's beating: the fundamental's and the fourth partial's envelope, its swing in dB (95th over 5th percentile) over 0.5-4 s,
    the decay taken out;
  - the octave's beat: the lower note's second partial against the upper's fundamental, in Hz.
    python3 web/docs/listening/lead-over-bed/piano33/bass_tuning.py     # bass_tuning.json
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import measure33 as M
def raw(k): return M.voice(k, M.BASE)
def peaks(y, k, n=8):
    seg = y[int(0.6 * M.FS):int(4.6 * M.FS)]; S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 21)); f = np.fft.rfftfreq(1 << 21, 1 / M.FS); f0 = M.hz(k); out = []
    for m in range(1, n + 1):
        c = m * f0 * np.sqrt(1 + 1.5e-4 * m * m); w = (f > c * 0.985) & (f < c * 1.015); i = np.argmax(S[w]); j = np.nonzero(w)[0][i]
        a, b, cc = np.log(S[j - 1] + 1e-30), np.log(S[j] + 1e-30), np.log(S[j + 1] + 1e-30); d = 0.5 * (a - cc) / (a - 2 * b + cc); out.append(f[j] + d * (f[1] - f[0]))
    return np.array(out)
def fitB(fr):
    m = np.arange(1, len(fr) + 1); best = None
    for B in np.linspace(0, 8e-4, 1601):
        f0 = np.median(fr / (m * np.sqrt(1 + B * m * m))); e = np.sum((fr - m * f0 * np.sqrt(1 + B * m * m)) ** 2)
        if best is None or e < best[0]: best = (e, B, f0)
    return best[1], best[2]
def swing(y, k, m):
    from scipy.signal import butter, sosfiltfilt
    c = m * M.hz(k); bb = sosfiltfilt(butter(2, [c / 1.03, c * 1.03], btype="band", fs=M.FS, output="sos"), y)
    n = int(0.02 * M.FS); e = 20 * np.log10(np.sqrt(np.convolve(bb ** 2, np.ones(n) / n, "same")) + 1e-30)
    i, j = int(0.6 * M.FS), int(4.1 * M.FS); t = np.arange(i, j) / M.FS; r = e[i:j] - np.polyval(np.polyfit(t, e[i:j], 1), t)
    return float(np.percentile(r, 95) - np.percentile(r, 5))
if __name__ == "__main__":
    keys = list(range(21, 49)); out = {}
    from multiprocessing import Pool
    with Pool(4) as p: Y = dict(zip(keys + [k + 12 for k in keys], p.map(raw, keys + [k + 12 for k in keys])))
    for k in keys:
        fr = peaks(Y[k], k); B, f0 = fitB(fr); up = peaks(Y[k + 12], k + 12, 1)[0]
        out[M.nm(k)] = {"f1 cents vs ET": float(1200 * np.log2(fr[0] / M.hz(k))), "B": float(B), "octave beat Hz (2nd partial vs octave's 1st)": float(fr[1] - up),
                        "unison swing p1 dB": swing(Y[k], k, 1), "unison swing p4 dB": swing(Y[k], k, 4)}
        r = out[M.nm(k)]; print("%-4s f1 %+5.1f c  B %.2e  octave beat %+.2f Hz  swing p1 %4.1f dB p4 %4.1f dB" % (M.nm(k), r["f1 cents vs ET"], r["B"], r["octave beat Hz (2nd partial vs octave's 1st)"], r["unison swing p1 dB"], r["unison swing p4 dB"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "bass_tuning.json"), "w"), indent=1)
