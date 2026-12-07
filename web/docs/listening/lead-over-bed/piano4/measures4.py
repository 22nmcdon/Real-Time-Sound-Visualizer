"""Round 4's measures, the research's own (piano4/research.md 1.4, 2.4 and 3.5), and the clicks.

    python3 web/docs/listening/lead-over-bed/piano4/measures4.py      # measures4.json

Each measure is held to a known-wrong input before it is believed (CLAUDE.md's null tests); the nulls
are the asserts under "the nulls". The click count is core/tests/pieces/clicks.py's own `clicks()`,
imported and run unchanged (a millisecond whose energy above 15 kHz is eight times the median of the
80 ms around it and over 5e-4 RMS), on clips matched to -23 LUFS; its null is round 2's Full, whose
laid-on knock the owner heard as clicks.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common4 as C4
C = C4.C
FS = C4.FS
sys.path.insert(0, os.path.join(C.CORE, "tests"))
from pieces.clicks import clicks  # noqa: E402

BEST = "base+rad+bensa+frame+halo+ms"
BASS_KEYS = [21, 28, 33, 40, 45, 48]          # A0, E1, A1, E2, A2, C3
SPEEDS = [0.5, 1.0, 2.2, 4.0]                  # m/s: about pp, mp, mf, ff
TOP_KEYS = [84, 96, 108]                       # C6, C7, C8
def hz(k): return 440 * 2 ** ((k - 69) / 12)
def bass_B(k): return 10 ** (-4 + 2 * max(0, k - 33) / 75)
def top_B(k): return math.exp(0.0926 * k - 13.64)
def mono(x): return x.sum(axis=1)

# ---------------- the bass (1.4) ----------------
def partial_levels(y, f0, B, n=10, t=0.3):
    """Levels of partials 1..n over the first `t` s, dB, each the strongest bin within 3% of where it sits."""
    seg = y[: int(t * FS)] * np.hanning(int(t * FS)); N = 1 << 20
    X = np.abs(np.fft.rfft(seg, N)); f = np.fft.rfftfreq(N, 1 / FS); out = []
    for m in range(1, n + 1):
        fm = m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B)
        sel = (f > fm * 0.97) & (f < fm * 1.03)
        out.append(20 * math.log10(X[sel].max() + 1e-30))
    return out

def l1_less_max(y, f0, B):
    L = partial_levels(y, f0, B); return L[0] - max(L[1:])

def centroid(y, t=0.3):
    seg = y[: int(t * FS)] * np.hanning(int(t * FS)); X = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS)
    return float((f * X).sum() / X.sum())

def peak_db(y, win=0.01):
    n = int(win * FS); m = len(y) // n; r = np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1)); return 20 * math.log10(r.max() + 1e-30)

def two_slope(y, hop=0.05):
    """The first 10 dB of the note's fall against the next 20, dB/s each (research 1.4 d)."""
    n = int(hop * FS); m = len(y) // n; r = np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-30
    d = 20 * np.log10(r / r.max()); i0 = int(np.argmax(d)); t = np.arange(m) * hop
    def cross(level):
        idx = np.nonzero(d[i0:] <= level)[0]; return i0 + idx[0] if len(idx) else None
    a, b = cross(-10), cross(-30)
    if a is None or b is None or a <= i0: return None, None
    return 10 / (t[a] - t[i0]), 20 / (t[b] - t[a])

# ---------------- the top (2.4) ----------------
def band(y, f, w=0.015):
    Y = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / FS); Y[(fr < f * (1 - w)) | (fr > f * (1 + w))] = 0
    return np.fft.irfft(Y, len(y))

def env(y, hop=0.01):
    n = int(hop * FS); m = len(y) // n; return 20 * np.log10(np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-30)

def rate(y, a=0.02, b=0.3, hop=0.01, span=40):
    """dB/s fitted from `a` to `b`, or to where the band has fallen `span` dB from its level at `a`, if sooner:
    a partial that dies at 300 dB/s is at the band filter's floor long before 300 ms (the ratios' null found it)."""
    e = env(y, hop); t = np.arange(len(e)) * hop; i0 = int(round(a / hop))
    under = np.nonzero(e[i0:] < e[i0] - span)[0]
    end = min(b, t[i0 + under[0]] if len(under) else b)
    m = (t >= a) & (t <= max(end, a + 3 * hop)); return -float(np.polyfit(t[m], e[m], 1)[0])

def top_rates(y, f0, B):
    """The fundamental's fall, dB/s over 20-300 ms, and partials 2-4's as ratios to it (those within 50 dB)."""
    L = partial_levels(y, f0, B, 4, 0.1)
    at = lambda m: m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B)
    r1 = rate(band(y, at(1)))
    ratios = [rate(band(y, at(m))) / r1 if L[m - 1] > L[0] - 50 and at(m) < 0.45 * FS else None for m in (2, 3, 4)]
    return r1, ratios

def below_f0(y, f0, t=0.1):
    """Energy below 0.8 f0 in the first 100 ms against the energy within 3% of f0, dB (research 2.4 c)."""
    seg = y[: int(t * FS)] * np.hanning(int(t * FS)); X = np.abs(np.fft.rfft(seg, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / FS)
    lo = X[(f > 20) & (f < 0.8 * f0)].sum(); at = X[(f > 0.97 * f0) & (f < 1.03 * f0)].sum()
    return 10 * math.log10(lo / at + 1e-30)

def centroid_path(y):
    """The centroid over 0-10, 40-50 and 90-100 ms, Hz (research 2.4 e): a knock starts high and falls."""
    out = []
    for a in (0.0, 0.04, 0.09):
        seg = y[int(a * FS): int((a + 0.01) * FS)] * np.hanning(int(0.01 * FS)); X = np.abs(np.fft.rfft(seg, 8192)) ** 2
        f = np.fft.rfftfreq(8192, 1 / FS); out.append(float((f * X).sum() / X.sum()))
    return out

# ---------------- stereo (3.5) ----------------
def thirds(): return [1000 * 2 ** (i / 3) for i in range(-12, 13)]   # 63 Hz to 16 kHz

def coherence(x, nseg=4096):
    """Magnitude-squared coherence of L and R, Welch's (Hann, half overlap), averaged in third octaves."""
    L, R = x[:, 0], x[:, 1]; w = np.hanning(nseg); hop = nseg // 2
    Sll = Srr = 0; Slr = 0
    for i in range(0, len(L) - nseg, hop):
        a, b = np.fft.rfft(L[i:i + nseg] * w), np.fft.rfft(R[i:i + nseg] * w)
        Sll = Sll + np.abs(a) ** 2; Srr = Srr + np.abs(b) ** 2; Slr = Slr + a * np.conj(b)
    f = np.fft.rfftfreq(nseg, 1 / FS); g = np.abs(Slr) ** 2 / (Sll * Srr + 1e-60)
    out = {}
    for fc in thirds():
        sel = (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
        if sel.any(): out["%.0f" % fc] = float(np.average(g[sel], weights=(Sll * Srr)[sel] ** 0.5 + 1e-30))
    return out

def mono_loss(x):
    """(L + R) / 2's loudness against the mean of L's and R's, dB (research 3.5 b): positive is lost."""
    l = C.lufs(x[:, :1]); r = C.lufs(x[:, 1:]); m = C.lufs(((x[:, 0] + x[:, 1]) / 2)[:, None])
    return (l + r) / 2 - m

def corr(x):
    L, R = x[:, 0] - x[:, 0].mean(), x[:, 1] - x[:, 1].mean(); return float((L * R).sum() / math.sqrt((L * L).sum() * (R * R).sum() + 1e-60))

# ---------------- the nulls ----------------
_t = np.arange(int(1.0 * FS)) / FS
_fl = [-23, -29, -9, -19, 0, -3, -15, -28, -22, -12]   # Fletcher, Blackham and Stratton's A0 (Table I)
_a0 = sum(10 ** (db / 20) * np.sin(2 * np.pi * m * 27.5 * _t) for m, db in enumerate(_fl, 1))
assert abs(l1_less_max(_a0, 27.5, 0) + 23) < 1.0, ("L1's null: Fletcher's A0 must read -23", l1_less_max(_a0, 27.5, 0))
assert abs(l1_less_max(sum(np.sin(2 * np.pi * m * 110 * _t) for m in range(1, 11)), 110, 0)) < 0.5, "L1's null: a flat sum reads 0"
_dec = np.exp(-_t * 90 / 8.686) * np.sin(2 * np.pi * 2093 * _t)
assert abs(rate(band(_dec, 2093)) - 90) < 3, ("the fall's null: 90 dB/s must read 90", rate(band(_dec, 2093)))
_four = sum(np.exp(-_t * 90 * q / 8.686) * np.sin(2 * np.pi * m * 1046.5 * _t) for m, q in zip((1, 2, 3, 4), (1, 1.5, 2.5, 3.8)))
_r1, _rs = top_rates(_four, 1046.5, 0)
assert all(abs(a / b - 1) < 0.06 for a, b in zip(_rs, (1.5, 2.5, 3.8))), ("the ratios' null, within 6 per cent", _rs)
assert below_f0(np.sin(2 * np.pi * 2093 * _t), 2093) < -60, "below f0's null: a sine has nothing under it"
_knocky = np.sin(2 * np.pi * 2093 * _t) + 3 * np.exp(-_t / 0.008) * np.random.default_rng(1).standard_normal(len(_t))
assert centroid_path(np.sin(2 * np.pi * 2093 * _t))[0] / centroid_path(np.sin(2 * np.pi * 2093 * _t))[2] < 1.05 and \
       centroid_path(_knocky)[0] > 2 * centroid_path(_knocky)[2], "the centroid path's null"
_n = np.random.default_rng(2).standard_normal((FS, 2))
assert min(coherence(np.stack([_n[:, 0], _n[:, 0]], 1)).values()) > 0.99 and max(coherence(_n).values()) < 0.1, "coherence's null"
assert abs(mono_loss(np.stack([_n[:, 0], _n[:, 0]], 1))) < 0.01 and mono_loss(np.stack([_n[:, 0], -_n[:, 0]], 1)) > 60, "mono loss's null"
assert corr(np.stack([_n[:, 0], -_n[:, 0]], 1)) < -0.99, "the out-of-phase null"
_t3 = np.arange(int(4.0 * FS)) / FS
_e1 = np.exp(-_t3 * 3) * np.sin(2 * np.pi * 110 * _t3); _e2 = (0.9 * np.exp(-_t3 * 12) + 0.1 * np.exp(-_t3 * 1)) * np.sin(2 * np.pi * 110 * _t3)
_s1, _s2 = two_slope(_e1), two_slope(_e2)
assert abs(_s1[0] / _s1[1] - 1) < 0.2 and _s2[0] > 2 * _s2[1], ("two-slope's null", _s1, _s2)

# ---------------- the measures ----------------
def bass(model):
    out = {}
    for k in BASS_KEYS + [60]:
        row = {}
        for s in SPEEDS:
            y = mono(C4.any_piano(model, [(0.0, 3.0, k, C4.velocity_of(s))], 3.0))
            e, l = two_slope(y)
            row["%.1f" % s] = {"l1_less_max_db": l1_less_max(y, hz(k), bass_B(k)), "centroid_hz": centroid(y), "peak_db": peak_db(y),
                               "early_db_per_s": e, "late_db_per_s": l}
        c = [row["%.1f" % s]["centroid_hz"] for s in SPEEDS]
        row["centroid_slope"] = float(np.polyfit(np.log(SPEEDS), np.log(c), 1)[0])
        out[str(k)] = row
    for s in SPEEDS:
        out["below_c4_at_%.1f" % s] = all(out[str(k)]["%.1f" % s]["peak_db"] < out["60"]["%.1f" % s]["peak_db"] for k in BASS_KEYS)
    return out

def top(model):
    out = {}
    for k in TOP_KEYS:
        for s in (1.0, 4.0):
            y = mono(C4.any_piano(model, [(0.0, 1.5, k, C4.velocity_of(s))], 1.5))
            r1, ratios = top_rates(y, hz(k), top_B(k) if model != "fit" else 10 ** (-4 + 2 * (k - 33) / 75))
            out["%d@%.0f" % (k, s)] = {"fund_db_per_s": r1, "ratios": ratios, "below_f0_db": below_f0(y, hz(k)), "centroid_path_hz": centroid_path(y)}
    return out

def stereo(model):
    ph = C4.any_piano(model, C.phrase())
    notes = {}
    for k in range(21, 109, 3):
        x = C4.any_piano(model, [(0.0, 1.0, k, 80)], 1.2)
        notes[str(k)] = {"mono_loss_db": mono_loss(x), "corr": corr(x)}
    return {"coherence": coherence(ph), "phrase_corr": corr(ph), "phrase_mono_loss_db": mono_loss(ph), "notes": notes,
            "out_of_phase": sum(1 for v in notes.values() if v["corr"] < 0),
            "worst_mono_loss_db": max(v["mono_loss_db"] for v in notes.values())}

def click_count(model, notes, seconds):
    """Two counts: every candidate (the measure as it was before 3 Dec), and those the core's own test calls
    fast and broadband given the notes (the ones it holds the bank to); the rest it sets aside as bright starts."""
    x = C.match(C4.any_piano(model, notes, seconds), -23)
    ev = [(t, (0x90, k, v)) for t, d, k, v in notes] + [(t + d, (0x80, k, 0)) for t, d, k, v in notes]
    aside = []
    return {"every": len(clicks(x, FS)), "fast_broadband": len(clicks(x, FS, events=ev, aside=aside)), "bright_starts": len(aside)}

def measure(variants, best=BEST):
    import study4
    res = {"bass": {}, "top": {}, "stereo": {}, "clicks": {}}
    for m in ["fit", "base", "base+rad", best]: res["bass"][m] = bass(m); print("bass", m, flush=True)
    for m in ["fit", "base", "base+bensa", "base+frame", "base+halo", best]: res["top"][m] = top(m); print("top", m, flush=True)
    for m in ["base", "base+ms", best]: res["stereo"][m] = stereo(m); print("stereo", m, flush=True)
    top_notes, top_s = study4.top_demo()
    for m in ["full-fit", "full-fit-quiet", "base", "base+frame", best]:
        res["clicks"][m] = {"phrase": click_count(m, C.phrase(), C.PHRASE_S), "top": click_count(m, top_notes, top_s)}
        print("clicks", m, res["clicks"][m], flush=True)
    assert res["clicks"]["full-fit"]["top"]["every"] > 0, "the click count's null: round 2's Full must count"
    return res

if __name__ == "__main__":
    json.dump(measure(None), open(os.path.join(HERE, "measures4.json"), "w"), indent=1, default=float)
