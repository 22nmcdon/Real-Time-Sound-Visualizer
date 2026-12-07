"""Round 5's measures: the centre by band, the top by the research's 2.4, and the clicks.

    python3 web/docs/listening/lead-over-bed/piano5/measures5.py      # measures5.json

New this round, each held to a known-wrong input first (CLAUDE.md's null tests):

- side_ratio: S's energy against M's in each third octave, dB (S = (L - R) / 2, M = (L + R) / 2). Round 4's
  phrase correlation (0.82) was carried by the bass, where S is nought, and its coherence reads one for any
  two filterings of one source, so S against M was never read where position is heard. Nulls: M alone
  reads under -100 dB in every band; an S equal to M reads 0.
- band_corr: L against R's correlation in each third octave. Nulls: M alone reads 1; S equal to M (all
  in L) reads 0.
- residual: the share of the first 50 ms and of 50 to 300 ms that is off the partials, dB (research 2.4 d),
  with round 3's Blackman-Harris bands. Null: a pure harmonic sum reads under -40 in both.
The rest are round 4's (measures4.py), with its nulls, and the clicks are core/tests/pieces/clicks.py's.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano4"))
import common5 as C5
import measures4 as M4    # its nulls run as it is imported
C = C5.C
FS = C5.FS
BANDS = [1000 * 2 ** (i / 3) for i in range(-9, 13)]   # 125 Hz to 16 kHz

def split(x):
    return (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2

def band_spectra(x):
    L, R = x[:, 0], x[:, 1]; f = np.fft.rfftfreq(len(L), 1 / FS)
    return f, np.fft.rfft(L), np.fft.rfft(R)

def side_ratio(x):
    f, FL, FR = band_spectra(x); FM, FS_ = (FL + FR) / 2, (FL - FR) / 2; out = {}
    for fc in BANDS:
        sel = (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
        out["%.0f" % fc] = 10 * math.log10((np.abs(FS_[sel]) ** 2).sum() / ((np.abs(FM[sel]) ** 2).sum() + 1e-60) + 1e-30)
    return out

def band_corr(x):
    f, FL, FR = band_spectra(x); out = {}
    for fc in BANDS:
        sel = (f >= fc / 2 ** (1 / 6)) & (f < fc * 2 ** (1 / 6))
        num = np.real((FL[sel] * np.conj(FR[sel])).sum()); den = math.sqrt((np.abs(FL[sel]) ** 2).sum() * (np.abs(FR[sel]) ** 2).sum()) + 1e-60
        out["%.0f" % fc] = float(num / den)
    return out

def residual(y, f0, B):
    """Off-partial share, dB, over 0-50 ms and 50-300 ms (Blackman-Harris, bands 140 Hz or 2 per cent about each partial)."""
    out = []
    for a, b in ((0.0, 0.05), (0.05, 0.3)):
        n = int((b - a) * FS); k = np.arange(n) / (n - 1)
        w = 0.35875 - 0.48829 * np.cos(2 * np.pi * k) + 0.14128 * np.cos(4 * np.pi * k) - 0.01168 * np.cos(6 * np.pi * k)
        X = np.abs(np.fft.rfft(y[int(a * FS): int(a * FS) + n] * w, 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / FS)
        on = np.zeros_like(f, bool)
        for m in range(1, 80):
            fm = m * f0 * math.sqrt(1 + B * m * m) / math.sqrt(1 + B)
            on |= (f > fm - max(140, 0.02 * fm)) & (f < fm + max(140, 0.02 * fm))
        out.append(10 * math.log10(X[~on].sum() / X.sum() + 1e-30))
    return out

# ---- the nulls ----
_n = np.random.default_rng(3).standard_normal(FS)
_m_only = np.stack([_n, _n], 1); _s_eq = np.stack([2 * _n, 0 * _n], 1)
assert max(side_ratio(_m_only).values()) < -100 and abs(np.mean(list(side_ratio(_s_eq).values()))) < 0.01, "side ratio's null"
assert min(band_corr(_m_only).values()) > 0.999 and max(abs(v) for v in band_corr(_s_eq).values()) < 0.01, "band correlation's null"
_t = np.arange(int(0.4 * FS)) / FS
assert max(residual(sum(np.sin(2 * np.pi * m * 1046.5 * _t) / m for m in range(1, 8)), 1046.5, 0.0)) < -40, "residual's null"

def stereo(model):
    ph = C5.any_piano(model, C.phrase()); notes = {}
    for k in range(48, 109, 6):
        x = C5.any_piano(model, [(0.0, 1.0, k, 80)], 1.2)
        notes[str(k)] = {"side_ratio": side_ratio(x), "corr": M4.corr(x), "mono_loss_db": M4.mono_loss(x)}
    worst = {b: max(v["side_ratio"][b] for v in notes.values()) for b in notes["60"]["side_ratio"]}
    return {"phrase_side_ratio": side_ratio(ph), "phrase_band_corr": band_corr(ph), "phrase_corr": M4.corr(ph),
            "phrase_mono_loss_db": M4.mono_loss(ph), "notes": notes, "notes_worst_side_ratio": worst,
            "out_of_phase": sum(1 for v in notes.values() if v["corr"] < 0)}

def top(model):
    out = {}
    for k in (84, 96, 108):
        for s in (1.0, 4.0):
            y = M4.mono(C5.any_piano(model, [(0.0, 1.5, k, C5.velocity_of(s))], 1.5))
            r1, ratios = M4.top_rates(y, M4.hz(k), M4.top_B(k))
            out["%d@%.0f" % (k, s)] = {"fund_db_per_s": r1, "ratios": ratios, "below_f0_db": M4.below_f0(y, M4.hz(k)),
                                      "centroid_path_hz": M4.centroid_path(y), "residual_db": residual(y, M4.hz(k), M4.top_B(k))}
    return out

def clicks_of(model):
    import study5
    out = {}
    for name, (notes, secs) in (("phrase", (C.phrase(), C.PHRASE_S)), ("top", study5.top_demo())):
        x = C.match(C5.any_piano(model, notes, secs), -23)
        ev = [(t, (0x90, k, v)) for t, d, k, v in notes] + [(t + d, (0x80, k, 0)) for t, d, k, v in notes]
        out[name] = {"every": len(M4.clicks(x, FS)), "fast_broadband": len(M4.clicks(x, FS, events=ev))}
    return out

def measure():
    import study5
    res = {"stereo": {}, "top": {}, "clicks": {}}
    for m in study5.STEREO_SET: res["stereo"][m] = stereo(m); print("stereo", m, flush=True)
    for m in study5.TOP_SET: res["top"][m] = top(m); print("top", m, flush=True)
    for m in study5.TOP_SET + ["full-fit"]: res["clicks"][m] = clicks_of(m); print("clicks", m, res["clicks"][m], flush=True)
    assert res["clicks"]["full-fit"]["top"]["every"] > 0, "the click count's null: round 2's Full must count"
    return res

if __name__ == "__main__":
    json.dump(measure(), open(os.path.join(HERE, "measures5.json"), "w"), indent=1, default=float)
