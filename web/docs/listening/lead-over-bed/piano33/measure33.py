"""Round 33's measures: each reads the study piano through its own engine (core/build/piano26/api, piano26/build.py), and each has a null in
nulls() that must fail on a known-wrong input.

    python3 web/docs/listening/lead-over-bed/piano33/measure33.py nulls     # the nulls, seconds
    python3 web/docs/listening/lead-over-bed/piano33/measure33.py           # every measure before and after: measure33.json, about 15 minutes
    python3 web/docs/listening/lead-over-bed/piano33/measure33.py cost      # the native cost, idle and at 16 voices

Loudness. The review showed K-weighted loudness over 0.8 s misjudging the low keys (it credits a 110 Hz fundamental the ear barely hears)
and the treble (it counts the board's boom as the note). ISO 532-1 (Zwicker) was wanted; its library could not be installed in this
session, so the loudness here is the next thing the brief allows: ISO 226:2003's equal-loudness contours at a stated playback level, a
third-octave band at a time, each band's loudness level made sones (2^((phon - 40) / 10)) and the bands summed (Stevens' sum, with no
masking between bands - Zwicker's model has it, this does not; a known limit). The playback level: a signal at -20 dBFS RMS heard at 75 dB
SPL (a stated assumption, near a quiet room's piano at mf). The window matches the note: 30 ms to 500 ms after the strike of a note held
1 s, so the boom after release is not counted, and a lone note is read as the trill and the phrase hear it.

The knock, split. Thud over body (round 27's) cannot tell a ringing boom from a dull thud, and is blind to the treble's knock (the bright
attack). Here, at the string solo (15=1), against the body (over 0.9 f0, 0.2-0.4 s): the thud (under 0.7 f0, 0-40 ms), the boom (under
0.7 f0, 40-300 ms) and the bright attack (over 1.5 f0, 0-40 ms).
"""
import json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano25"))
import common25 as C25
API = os.path.abspath(os.path.join(LOB, "..", "..", "..", "..", "core", "build", "piano26", "api")); FS = 48000
MODEL = C25.full("r25"); AUD = MODEL.replace("mic=playerR", "mic=audR"); BASE = "24=2,28=2"
TMP = os.path.join(C25.BUILD, "m33"); os.makedirs(TMP, exist_ok=True)
NAMES = "C C# D D# E F F# G G# A A# B".split()
def nm(k): return NAMES[k % 12] + str(k // 12 - 1)
def hz(k): return 440 * 2 ** ((k - 69) / 12)
def run(model, lines, secs, sw=BASE, fs=FS):
    tag = "%d-%d" % (os.getpid(), abs(hash((model, tuple(lines), secs, sw))) % 10 ** 8)
    n = os.path.join(TMP, "n%s.txt" % tag); o = os.path.join(TMP, "o%s.f32" % tag); open(n, "w").write("".join(lines))
    subprocess.run([API, model, str(fs), str(secs), n, o, "128", sw], check=True)
    x = np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64); os.remove(n); os.remove(o); return x

# --- loudness: ISO 226:2003's contours (its Table 1), third-octave bands, sones summed
ISO_F = np.array([20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500])
ISO_AF = np.array([0.532, 0.506, 0.480, 0.455, 0.432, 0.409, 0.387, 0.367, 0.349, 0.330, 0.315, 0.301, 0.288, 0.276, 0.267, 0.259, 0.253, 0.250, 0.246, 0.244, 0.243, 0.243, 0.243, 0.242, 0.242, 0.245, 0.254, 0.271, 0.301])
ISO_LU = np.array([-31.6, -27.2, -23.0, -19.1, -15.9, -13.0, -10.3, -8.1, -6.2, -4.5, -3.1, -2.0, -1.1, -0.4, 0.0, 0.3, 0.5, 0.0, -2.7, -4.1, -1.0, 1.7, 2.5, 1.2, -2.1, -7.1, -11.2, -10.7, -3.1])
ISO_TF = np.array([78.5, 68.7, 59.5, 51.1, 44.0, 37.5, 31.5, 26.5, 22.1, 17.9, 14.4, 11.4, 8.6, 6.2, 4.4, 3.0, 2.2, 2.4, 3.5, 1.7, -1.3, -4.2, -6.0, -5.4, -1.5, 6.0, 12.6, 13.9, 12.3])
SPL_AT_M20 = 75.0   # dB SPL for a signal at -20 dBFS RMS
def phon(spl, i):
    """ISO 226:2003's loudness level (phon) of a tone at ISO_F[i] and this SPL (its section 4.2's inverse)."""
    af, Lu, Tf = ISO_AF[i], ISO_LU[i], ISO_TF[i]
    Bf = (0.4 * 10 ** ((spl + Lu) / 10 - 9)) ** af - (0.4 * 10 ** ((Tf + Lu) / 10 - 9)) ** af + 0.005135
    return 40 * np.log10(max(Bf, 1e-12)) + 94
def loudness(x, a=0.03, b=0.5, on=0.1):
    """Sones of the mono signal over [on + a, on + b] s, as above."""
    m = x.mean(1) if x.ndim == 2 else x; seg = m[int((on + a) * FS):int((on + b) * FS)]
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS)
    P = P / (np.sum(np.hanning(len(seg)) ** 2) * len(seg) / 2)   # each bin's mean square, so the bands sum to the signal's power
    N = 0.0
    for i, fc in enumerate(ISO_F):
        band = P[(f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))].sum()
        if band <= 0: continue
        spl = 10 * np.log10(band) + 20 + SPL_AT_M20
        p = phon(spl, i)
        if p > 0: N += 2 ** ((p - 40) / 10)
    return N
def sone_db(N): return 10 * np.log2(max(N, 1e-9))   # sones on a scale where +10 is twice as loud (the phon's own step)

# --- the knock, split (string solo)
def knock(model, k, sw=BASE):
    x = run(model, ["0.1 1.0 %d 80\n" % k], 1.3, sw + ",15=1").mean(1); i0 = int(0.1 * FS); f0 = hz(k)
    def band(seg, lo, hi):
        P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16)) ** 2 / len(seg); f = np.fft.rfftfreq(1 << 16, 1 / FS); return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-30)
    body = band(x[i0 + int(0.2 * FS):i0 + int(0.4 * FS)], 0.9 * f0, 20000)
    on, late = x[i0:i0 + int(0.04 * FS)], x[i0 + int(0.04 * FS):i0 + int(0.3 * FS)]
    return {"thud": band(on, 20, 0.7 * f0) - body, "boom": band(late, 20, 0.7 * f0) - body, "bright": band(on, 1.5 * f0, 20000) - body}
# --- the board's cluster at the point (the review's: the path from C5's place, 22=1, its 220, 245 and 258 Hz peaks over the 100-600 Hz median)
def cluster(model, sw=BASE, key=72):
    h = run(model, ["0.1 1.0 %d 80\n" % key], 1.5, sw + ",22=1").mean(1); h = h[int(0.1 * FS) - 10:]
    H = 20 * np.log10(np.abs(np.fft.rfft(h, 1 << 18)) + 1e-30); f = np.fft.rfftfreq(1 << 18, 1 / FS); med = np.median(H[(f > 100) & (f < 600)])
    return [float(H[(f > c - 3) & (f < c + 3)].max() - med) for c in (220, 245, 258)]
# --- the hum after a staccato note: the ear 0.3-1.3 s after the key is up, against the note's first 100 ms
def hum(model, k, sw=BASE):
    x = run(model, ["0.1 0.12 %d 80\n" % k], 2.0, sw).mean(1); i0 = int(0.1 * FS); r = i0 + int(0.12 * FS)
    lv = lambda a, b: 10 * np.log10(np.mean(x[a:b] ** 2) + 1e-30)
    return lv(r + int(0.3 * FS), r + int(1.3 * FS)) - lv(i0, i0 + int(0.1 * FS))
# --- the voice's decay, by the engine's solo 6 (the voices' raw bridge force): the fundamental's band, early (0.05-0.5 s) and late (2-4 s)
def voice(k, sw=BASE, secs=5.0, vel=80):
    return run(MODEL, ["0.1 %r %d %d\n" % (secs - 0.15, k, vel)], secs, sw + ",15=6")[:, 0] / 0.004
def env_db(y, f0, on):
    from scipy.signal import butter, sosfiltfilt
    bb = sosfiltfilt(butter(2, [f0 / 1.1, min(f0 * 1.1, 23000)], btype="band", fs=FS, output="sos"), y)
    n = int(max(0.01, 4 / f0) * FS); return 20 * np.log10(np.sqrt(np.convolve(bb ** 2, np.ones(n) / n, "same")) + 1e-30)
def slope(e, on, a, b):
    i, j = on + int(a * FS), on + int(b * FS); return float(np.polyfit(np.arange(i, j) / FS, e[i:j], 1)[0])
def decay(k, sw=BASE, y=None):
    """The fundamental's decay in dB/s: early (0.05-0.5 s), late (2-4 s) and held (0.3-1.5 s, the review's window for the step)."""
    y = voice(k, sw) if y is None else y; on = int(0.1 * FS); e = env_db(y, hz(k), on)
    return {"early": slope(e, on, 0.05, 0.5), "late": slope(e, on, 2.0, 4.0), "held": slope(e, on, 0.3, 1.5)}
def upper(k, sw=BASE, y=None):
    """Round 10's measure (piano8/bass8.py's upper_fall): partials 8 to 12's fall against Bensa's, their median ratio."""
    for d in ("piano8", "piano7", "piano6", "piano5", "piano4", "piano3", "piano2"): sys.path.insert(0, os.path.join(LOB, d))
    sys.path.insert(0, LOB); import bass8 as B8
    y = voice(k, sw) if y is None else y
    try: return B8.upper_fall(y[int(0.1 * FS):], hz(k))[0]
    except Exception: return None

# --- the native cost: the engine's own time over the audio's, idle and with 16 voices struck again and again under the pedal
def cost(sw=BASE, voices=16, secs=20.0):
    lines = [] if voices == 0 else ["pedal 0.05 1\n"] + ["%r 0.12 %d %d\n" % (0.1 + 0.5 * r, 48 + round(i * 40 / 15), 70 + (r * voices + i) % 40) for r in range(int(secs / 0.5) - 1) for i in range(voices)]
    n = os.path.join(TMP, "cost%d.txt" % os.getpid()); open(n, "w").write("".join(lines)); o = os.path.join(TMP, "cost%d.f32" % os.getpid())
    t0 = time.perf_counter(); subprocess.run([API, MODEL, "44100", "1.0", os.path.join(TMP, "empty.txt") if open(os.path.join(TMP, "empty.txt"), "w") else "", o, "128", sw], check=True); setup = time.perf_counter() - t0
    t0 = time.perf_counter(); subprocess.run([API, MODEL, "44100", str(secs), n, o, "128", sw], check=True); t = time.perf_counter() - t0
    return 100 * (t - setup) / (secs - 1.0)

def _loud(args):
    model, k, sw = args; return sone_db(loudness(run(model, ["0.1 1.0 %d 80\n" % k], 1.2, sw)))
def nulls():
    """Each measure fed a known-wrong value must say so."""
    out = {}
    # ISO 226: at 1 kHz a tone's loudness level is its SPL; at 100 Hz, 40 phon is 62.1 dB SPL (the standard's own contour); and a
    # 100 Hz tone at 1 kHz's level must read quieter.
    i1, i100 = list(ISO_F).index(1000), list(ISO_F).index(100)
    def spl(ln, i):   # the standard's forward formula (its section 4.1): the SPL of a tone of loudness level ln
        Af = 4.47e-3 * (10 ** (0.025 * ln) - 1.15) + (0.4 * 10 ** ((ISO_TF[i] + ISO_LU[i]) / 10 - 9)) ** ISO_AF[i]
        return 10 / ISO_AF[i] * np.log10(Af) - ISO_LU[i] + 94
    out["iso226 1 kHz 60 dB"] = phon(60, i1); out["iso226 40 phon at 100 Hz (dB SPL)"] = spl(40, i100)
    out["iso226 round trip, 40 phon at 100 Hz"] = phon(spl(40, i100), i100)
    # 1 kHz is where phon and SPL agree; the inverse undoes the forward formula; and 40 phon at 100 Hz takes 20 to 30 dB more than at 1 kHz
    assert abs(out["iso226 1 kHz 60 dB"] - 60) < 0.5 and abs(out["iso226 round trip, 40 phon at 100 Hz"] - 40) < 0.1, out
    assert 20 < out["iso226 40 phon at 100 Hz (dB SPL)"] - spl(40, i1) < 30, out
    t = np.arange(int(1.0 * FS)) / FS
    a = loudness(0.1 * np.sin(2 * np.pi * 1000 * t), on=0); b = loudness(0.1 * np.sin(2 * np.pi * 100 * t), on=0)
    out["loudness 1 kHz, 100 Hz at the same level (sones)"] = [a, b]; assert b < 0.6 * a, out
    # the decay: a synthetic two-stage envelope must read early faster than late, and a one-slope one not
    f0 = 98.0; tt = np.arange(int(5.0 * FS)) / FS; on = int(0.1 * FS)
    two = np.zeros_like(tt); one = np.zeros_like(tt); s = tt[on:] - tt[on]
    two[on:] = (10 ** (-12 * s / 20) + 0.1 * 10 ** (-3 * s / 20)) * np.sin(2 * np.pi * f0 * s)
    one[on:] = 10 ** (-6 * s / 20) * np.sin(2 * np.pi * f0 * s)
    e2, e1 = env_db(two, f0, on), env_db(one, f0, on)
    out["decay two-stage synthetic (early, late)"] = [slope(e2, on, 0.05, 0.5), slope(e2, on, 2, 4)]
    out["decay one-slope synthetic (early, late)"] = [slope(e1, on, 0.05, 0.5), slope(e1, on, 2, 4)]
    assert out["decay two-stage synthetic (early, late)"][0] < 1.5 * out["decay two-stage synthetic (early, late)"][1], out
    assert not out["decay one-slope synthetic (early, late)"][0] < 1.5 * out["decay one-slope synthetic (early, late)"][1], out
    return out

if __name__ == "__main__":
    if sys.argv[1:] == ["nulls"]: print(json.dumps(nulls(), indent=1, default=float)); sys.exit()
    if sys.argv[1:] == ["cost"]:
        for sw in (BASE, BASE + ",39=2", BASE + ",40=2", BASE + ",39=2,40=2"):
            print(sw, "idle %.1f%%, 16 voices %.1f%%" % (cost(sw, 0), cost(sw, 16)), flush=True)
        sys.exit()
    from multiprocessing import Pool
    out = {"nulls": nulls()}
    BR = {"base": BASE, "bridge 1": BASE + ",39=1", "bridge 2": BASE + ",39=2", "bridge 3": BASE + ",39=3"}
    def dec(args):
        k, sw = args; y = voice(k, sw); d = decay(k, sw, y); d["upper"] = upper(k, sw, y); return d
    with Pool(4) as p:
        out["decay"] = {name: dict(zip(map(str, range(21, 61)), p.map(dec, [(k, sw) for k in range(21, 61)]))) for name, sw in BR.items()}
        print("decay done", flush=True)
        BD = {"base": BASE, "board 1": BASE + ",40=1", "board 2": BASE + ",40=2", "board 3": BASE + ",40=3", "bridge 2 + board 2": BASE + ",39=2,40=2"}
        out["cluster"] = {name: {"player": cluster(MODEL, sw), "audience": cluster(AUD, sw)} for name, sw in BD.items()}
        out["knock"] = {name: dict(zip(map(nm, (71, 72, 73, 74, 84, 86, 87)), p.starmap(knock, [(MODEL, k, sw) for k in (71, 72, 73, 74, 84, 86, 87)]))) for name, sw in BD.items()}
        out["hum"] = {name: dict(zip(map(nm, (24, 25, 27, 36, 39)), p.starmap(hum, [(MODEL, k, sw) for k in (24, 25, 27, 36, 39)]))) for name, sw in BD.items()}
        print("board done", flush=True)
        def loud_all(model, sw): return p.map(_loud, [(model, k, sw) for k in range(21, 109)])
        out["loudness"] = {"%s %s" % (name, pt): dict(zip(map(nm, range(21, 109)), loud_all(model, sw)))
                           for name, sw in (("base", BASE), ("bridge 2 + board 2", BASE + ",39=2,40=2")) for pt, model in (("player", MODEL), ("audience", AUD))}
    json.dump(out, open(os.path.join(HERE, "measure33.json"), "w"), indent=1, default=float)
    print("written measure33.json")
