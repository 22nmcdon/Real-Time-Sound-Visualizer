"""Round 16's measures, each held to a known-wrong input below (the nulls run on import).

The pedal: Lehtonen, Penttinen, Rauhala and Valimaki 2007 (JASA 122, 1787) - the residual (the tone with the struck key's partials
cancelled) on the Bark scale from a 1 s excerpt 110 ms after the strike, pedal down against up: +5 to +30 dB on Bark bands 1 to 14
(0 to 2.5 kHz), falling from about 1.5 kHz to about 0 dB near 2.5 kHz; C4 about 10 dB over (the 1 to 5 s interval). And the string
group damped under the pedal: the energy of 500 ms from 3 s against 500 ms from 0.2 s, about -30 dB for the lowest tones and -45 dB
for the highest.
"""
import math
import numpy as np

FS = 48000
BARK = [0, 100, 200, 300, 400, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150, 3700, 4400, 5300, 6400, 7700, 9500, 12000, 15500]

def hz(k): return 440.0 * 2 ** ((k - 69) / 12)

def partials(P, f, f0, fmax=12000):
    """The struck key's partials, found by peak picking near each expected one (its stretch and inharmonicity followed, the estimate of
    the spacing renewed at each partial found): a list of frequencies."""
    out = []; est = f0; m = 1
    while m * est < fmax and m < 120:
        c = m * est; lo, hi = c - 0.2 * f0, c + 0.2 * f0
        sel = (f > lo) & (f < hi)
        if not sel.any(): break
        i = np.argmax(np.where(sel, P, -1)); fm = f[i]; out.append(fm); est = fm / m; m += 1
    return out

def bh(n):
    """A four-term Blackman-Harris window: its sidelobes 92 dB down, so a partial does not leak into the residual's bins (a Hann's
    -31 dB first sidelobe read a test tone's leakage as a bed)."""
    t = 2 * np.pi * np.arange(n) / (n - 1); return 0.35875 - 0.48829 * np.cos(t) + 0.14128 * np.cos(2 * t) - 0.01168 * np.cos(3 * t)

def residual_bark(x, f0, refs=None, t0=0.11, dur=1.0, on=0.0):
    """The residual's energy per Bark band (dB) in `dur` s from `t0` after the strike at `on`: the struck key's partials (found in the
    first signal, or given in `refs`) cancelled as bins within 1.5 per cent (at least 6 Hz) of each. Returns (bands dB, the partials, the
    per-band floor - the median bin's level, dB)."""
    a = int((on + t0) * FS); seg = x[a:a + int(dur * FS)]; seg = seg.mean(1) if seg.ndim == 2 else seg; seg = seg - seg.mean()
    n = 1 << int(math.ceil(math.log2(len(seg)))) * 1; X = np.fft.rfft(seg * bh(len(seg)), n); P = np.abs(X) ** 2; f = np.fft.rfftfreq(n, 1 / FS)
    ps = refs if refs is not None else partials(P, f, f0)
    keep = np.ones_like(P, bool)
    for fm in ps: keep &= np.abs(f - fm) > max(6.0, 0.015 * fm)
    keep &= f > 20   # under 20 Hz the model's denormal guards leave an offset (no microphone of Lehtonen's would carry it)
    bands, floor = [], []
    for lo, hi in zip(BARK[:-1], BARK[1:]):
        s = keep & (f >= lo) & (f < hi)
        bands.append(10 * math.log10(P[s].sum() + 1e-30)); floor.append(10 * math.log10(np.median(P[s]) + 1e-30) if s.any() else -300)
    return np.array(bands), ps, np.array(floor)

def pedal_rise(up, down, key, on=0.0):
    """Lehtonen's difference: the residual pedal down less up, per Bark band (dB), the partials taken from the pedal-up tone; and the
    floor's rise (the median bin per band)."""
    bu, ps, fu = residual_bark(up, hz(key), on=on); bd, _, fd = residual_bark(down, hz(key), refs=ps, on=on)
    return bd - bu, fd - fu

def lev(x, a, b):
    s = x[int(a * FS):int(b * FS)]; s = s.mean(1) if s.ndim == 2 else s; return 10 * math.log10(np.mean(s ** 2) + 1e-30)

def damped_group(x, on=0.0):
    """Lehtonen's ratio: 500 ms from 3 s against 500 ms from 0.2 s after the strike (the struck strings damped between)."""
    return lev(x, on + 3.0, on + 3.5) - lev(x, on + 0.2, on + 0.7)

def release_gap(ped, dry, off):
    """A note let go at `off`: its level 0.5 s and 1 s after (100 ms windows), under the pedal less damped (dB)."""
    return [lev(ped, off + d - 0.05, off + d + 0.05) - lev(dry, off + d - 0.05, off + d + 0.05) for d in (0.5, 1.0)]

# ---- the nulls ----
_t = np.arange(2 * FS) / FS; _rng = np.random.default_rng(1)
_tone = sum(np.sin(2 * np.pi * m * 261.6 * _t) / m for m in range(1, 12)) * np.exp(-_t)
_bed = 0.01 * _rng.standard_normal(len(_t))
_r, _ = pedal_rise(_tone, _tone, 60); assert np.all(np.abs(_r) < 1e-9)                              # the same tone twice: no rise
_r, _ = pedal_rise(_tone + 0.1 * _bed, _tone + _bed, 60); assert np.all(np.abs(_r[:20] - 20) < 2), _r      # a bed 20 dB louder reads 20
_r, _ = pedal_rise(_tone, _tone * 10, 60); assert np.max(_r[:14]) < 21                              # the tone louder is not (much) residual:
assert np.median(_r[:14]) < 21                                                                       # (only its leakage, read as it is)
assert abs(release_gap(_tone, _tone, 0.5)[0]) < 1e-9 and abs(release_gap(_tone * 10, _tone, 0.5)[1] - 20) < 1e-6
_d = np.exp(-np.arange(4 * FS) / FS * 6.91 / 10.0); assert abs(damped_group(_d) + 6 * 2.8) < 0.2   # a 10 s decay: 16.8 dB down

def bed_roughness(x, key, refs=None, on=0.0, t0=0.3, t1=3.0, bands=range(3, 11)):
    """How irregular the residual's decay is: per Bark band (4 to 11, 300 Hz to 1.7 kHz), the band's energy in 50 ms frames from t0 to
    t1 s, its log about a quadratic fit, the standard deviation (dB); the median over the bands. A bed that decays smoothly (Lehtonen
    2007's "regular and metallic" synthetic pedal) reads near nought; one that beats reads more."""
    s = x.mean(1) if x.ndim == 2 else x
    a = int((on + 0.11) * FS); seg = s[a:a + FS]; n = 1 << 17
    P = np.abs(np.fft.rfft((seg - seg.mean()) * bh(len(seg)), n)) ** 2; f = np.fft.rfftfreq(n, 1 / FS)
    ps = refs if refs is not None else partials(P, f, hz(key))
    hop = int(0.05 * FS); fr = np.fft.rfftfreq(2 * hop, 1 / FS); keep = fr > 20
    for fm in ps: keep &= np.abs(fr - fm) > max(15.0, 0.015 * fm)   # frames of 0.1 s: bins 10 Hz apart, a partial's skirt wider
    E = []
    for i in range(int((on + t0) * FS), int((on + t1) * FS) - 2 * hop, hop):
        F = np.abs(np.fft.rfft(s[i:i + 2 * hop] * np.hanning(2 * hop))) ** 2; E.append([10 * math.log10(F[keep & (fr >= BARK[b]) & (fr < BARK[b + 1])].sum() + 1e-30) for b in bands])
    E = np.array(E); t = np.arange(len(E))
    return float(np.median([np.std(E[:, j] - np.polyval(np.polyfit(t, E[:, j], 2), t)) for j in range(E.shape[1])]))

_tt = np.arange(4 * FS) / FS; _sm = _rng.standard_normal(len(_tt)) * np.exp(-_tt)            # a noise decaying smoothly
_bt = _sm * (1 + 0.8 * np.sin(2 * np.pi * 1.3 * _tt))                                         # the same, beating at 1.3 Hz
assert bed_roughness(_sm, 60, refs=[]) < 2.5 and bed_roughness(_bt, 60, refs=[]) > 4.0   # a noise reads about 1.7 from its own frames, (bed_roughness(_sm, 60, refs=[]), bed_roughness(_bt, 60, refs=[]))

# ---- the knock as the ear hears it (round 16's 3) ----
# ISO 226:2003's equal-loudness contours (its Table 1: the exponent af, the magnitude Lu and the threshold Tf by frequency, and its
# formula), so a band's level becomes a loudness level in phons; Zwicker's sone from the phon (doubling every 10 phons over 40).
_F226 = [20, 25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500]
_AF = [0.532, 0.506, 0.480, 0.455, 0.432, 0.409, 0.387, 0.367, 0.349, 0.330, 0.315, 0.301, 0.288, 0.276, 0.267, 0.259, 0.253, 0.250, 0.246, 0.244, 0.243, 0.243, 0.243, 0.242, 0.242, 0.245, 0.254, 0.271, 0.301]
_LU = [-31.6, -27.2, -23.0, -19.1, -15.9, -13.0, -10.3, -8.1, -6.2, -4.5, -3.1, -2.0, -1.1, -0.4, 0.0, 0.3, 0.5, 0.0, -2.7, -4.1, -1.0, 1.7, 2.5, 1.2, -2.1, -7.1, -11.2, -10.7, -3.1]
_TF = [78.5, 68.7, 59.5, 51.1, 44.0, 37.5, 31.5, 26.5, 22.1, 17.9, 14.4, 11.4, 8.6, 6.2, 4.4, 3.0, 2.2, 2.4, 3.5, 1.7, -1.3, -4.2, -6.0, -5.4, -1.5, 6.0, 12.6, 13.9, 12.3]
def _p226(f):
    lf = math.log(min(max(f, 20.0), 12500.0)); x = np.log(_F226)
    return float(np.interp(lf, x, _AF)), float(np.interp(lf, x, _LU)), float(np.interp(lf, x, _TF))
def iso226_spl(phon, f):
    af, Lu, Tf = _p226(f); Af = 4.47e-3 * (10 ** (0.025 * phon) - 1.15) + (0.4 * 10 ** ((Tf + Lu) / 10 - 9)) ** af
    return 10 / af * math.log10(Af) - Lu + 94
def iso226_phon(spl, f):
    af, Lu, Tf = _p226(f); Af = 10 ** (af * (spl + Lu - 94) / 10); q = (Af - (0.4 * 10 ** ((Tf + Lu) / 10 - 9)) ** af) / 4.47e-3 + 1.15
    return 40 * math.log10(q) if q > 1 else 0.0
def sone(phon): return 2 ** ((phon - 40) / 10) if phon >= 40 else (max(phon, 0.0) / 40) ** 2.642
def bark(f): return 13 * math.atan(0.00076 * f) + 3.5 * math.atan((f / 7500) ** 2)

CAL = 0.0   # dB SPL at a digital mean square of one: set by calibrate() so that C4 at mf, held, reads 72 dB SPL over 50 to 300 ms

def knock_bands(x, key, kb, on=0.0, refs=None):
    """The attack's knock in three bands, as loudness (sones) with the tone's own masking: a 50 ms window (a Blackman-Harris) from 5 ms
    before the key meets the keybed (`kb`, s after the strike at `on`). Band 1, under min(150 Hz, 0.8 f0) (the keybed and the frame's
    thump); band 2, 150 Hz to 0.8 f0 (the knock under the note); band 3, between the partials from f0 to 5 kHz (the hammer's click and
    anything inharmonic; only from C4 up, where a 50 ms window parts the partials). The tone's partials (found in the held note, 0.3 to
    1.3 s) mask: each partial's level spread over the Bark scale (27 dB a Bark downward, 24 + 230/f - 0.2 L upward, Terhardt), the
    threshold 14.5 + z dB under it (a tone masking a noise, Johnston); a band's loudness is the sones its level makes over its masked
    (or quiet) threshold's, both through ISO 226 at the band's centre. Returns {band: sones}, the partials."""
    s = x.mean(1) if x.ndim == 2 else x; f0 = hz(key)
    if refs is None:
        a = int((on + 0.3) * FS); seg = s[a:a + FS]; n = 1 << 17
        P = np.abs(np.fft.rfft((seg - seg.mean()) * bh(len(seg)), n)) ** 2; f = np.fft.rfftfreq(n, 1 / FS); refs = partials(P, f, f0, 6000)
    i0 = int((on + kb - 0.005) * FS); L = int(0.05 * FS); seg = s[i0:i0 + L]; w = bh(L); n = 8192
    P = np.abs(np.fft.rfft(seg * w, n)) ** 2 * 2 / (L * (w ** 2).sum()); f = np.fft.rfftfreq(n, 1 / FS)   # each bin's mean square
    near = np.zeros_like(P, bool)
    for fm in refs: near |= np.abs(f - fm) < max(80.0, 0.03 * fm)
    z = np.array([bark(q) for q in f])
    # the masker: the tone's partials, each its bins' power at its frequency
    mk = []
    for fm in refs:
        sel = np.abs(f - fm) < max(80.0, 0.03 * fm); e = P[sel].sum()
        if e > 0: mk.append((bark(fm), 10 * math.log10(e) + CAL, fm))
    def masked(zb, fb):
        tot = 0.0
        for zm, Lm, fm in mk:
            d = zb - zm; spread = -27 * (-d) if d < 0 else -(24 + 230 / fm - 0.2 * Lm) * d
            tot += 10 ** ((Lm + spread - (14.5 + zb)) / 10)
        return max(10 * math.log10(tot + 1e-30), iso226_spl(0, fb))
    lim1 = min(150.0, 0.8 * f0)
    groups = {1: (f > 20) & (f < lim1), 2: (f >= 150) & (f < 0.8 * f0), 3: (~near) & (f >= f0) & (f < 5000) if key >= 60 else np.zeros_like(P, bool)}
    out = {}
    for g, sel in groups.items():
        N = 0.0
        for b in range(24):
            s2 = sel & (f >= BARK[b]) & (f < BARK[b + 1])
            if not s2.any(): continue
            fb = float(np.sqrt(max(BARK[b], 20) * BARK[b + 1])); Lb = 10 * math.log10(P[s2].sum() + 1e-30) + CAL; Tb = masked((bark(BARK[b]) + bark(BARK[b + 1])) / 2, fb)
            if Lb > Tb: N += sone(iso226_phon(Lb, fb)) - sone(iso226_phon(Tb, fb))
        out[g] = N
    return out, refs

def phon_of(N): return 40 + 10 * math.log2(max(N, 1e-3)) if N >= 1 else 40 * max(N, 1e-3) ** (1 / 2.642)

def over_neighbours(vals, keys, k, span=3):
    """A key's loudness level (phons) over the median of its neighbours' within `span` keys either side (itself left out)."""
    d = dict(zip(keys, vals)); nb = [phon_of(d[j]) for j in range(k - span, k + span + 1) if j != k and j in d]
    return phon_of(d[k]) - float(np.median(nb))

# the nulls: ISO 226 at 1 kHz is the phon; at 40 phons 100 Hz takes about 20 dB more and 400 Hz a few (the research's [M], checked by
# the standard's own formula here); the phon inverts the level
assert abs(iso226_spl(40, 1000) - 40) < 0.1 and 18 < iso226_spl(40, 100) - 40 < 26 and 1 < iso226_spl(40, 400) - 40 < 6
assert abs(iso226_phon(iso226_spl(60, 250), 250) - 60) < 0.01 and abs(sone(50) - 2) < 1e-9 and abs(sone(40) - 1) < 1e-9

# the knock's nulls: a C5-like tone alone has (nearly) no knock under 0.8 f0; a 100 Hz burst at the key's bottom is band 1's, a 300 Hz
# one band 2's; and a noise between the partials is masked more beside a loud partial than beside none
def _tone(f0, n=2 * FS, amp=0.05): t = np.arange(n) / FS; return sum(amp / m * np.sin(2 * np.pi * m * f0 * t) for m in range(1, 9)) * np.exp(-t / 3)
def _burst(fc, at, amp, n=2 * FS):
    t = np.arange(n) / FS - at; return np.where(t >= 0, amp * np.sin(2 * np.pi * fc * t) * np.exp(-np.maximum(t, 0) / 0.02), 0.0)
CAL = 100.0
_b0, _r = knock_bands(_tone(523.25), 72, 0.005)
_b1, _ = knock_bands(_tone(523.25) + _burst(100, 0.005, 0.05), 72, 0.005, refs=_r)
_b2, _ = knock_bands(_tone(523.25) + _burst(300, 0.005, 0.05), 72, 0.005, refs=_r)
assert _b0[1] < 0.05 and _b0[2] < 0.05, _b0
assert _b1[1] > 1 and _b1[1] > 5 * _b1[2], _b1
assert _b2[2] > 1 and _b2[2] > 5 * _b2[1], _b2
_nz = np.random.default_rng(3).standard_normal(2 * FS) * 0.002; _bp = np.fft.irfft(np.where(np.abs(np.fft.rfftfreq(2 * FS, 1 / FS) - 1300) < 60, np.fft.rfft(_nz), 0))
_q0, _ = knock_bands(_bp, 72, 0.005, refs=[523.25]); _q1, _ = knock_bands(_bp + _tone(523.25, amp=0.5), 72, 0.005, refs=[523.25 * m for m in range(1, 9)])
assert _q1[3] < 0.8 * _q0[3], (_q0, _q1)
CAL = 0.0

def knock_b(full, quiet, key, kb, on=0.0, refs=()):
    """Measure B: the knock as what the model's knock parts add - `full` less `quiet` (the same render without the keybed's knock and
    each voice's thump under 0.7 f0) - in the three bands of knock_bands, its loudness over the masking of everything else (`quiet`,
    every bin of it, spread over the Bark scale as knock_bands spreads the partials). The 50 ms window from 5 ms before the key-bottom."""
    s = full.mean(1) if full.ndim == 2 else full; q = quiet.mean(1) if quiet.ndim == 2 else quiet; f0 = hz(key)
    i0 = int((on + kb - 0.005) * FS); L = int(0.05 * FS); w = bh(L); n = 8192; f = np.fft.rfftfreq(n, 1 / FS)
    def spec(y): return np.abs(np.fft.rfft(y[i0:i0 + L] * w, n)) ** 2 * 2 / (L * (w ** 2).sum())
    Pk, Pq = spec(s - q), spec(q)
    zc = [(bark(BARK[b]) + bark(BARK[b + 1])) / 2 for b in range(24)]
    Lq = [10 * math.log10(Pq[(f >= BARK[b]) & (f < BARK[b + 1])].sum() + 1e-30) + CAL for b in range(24)]
    def masked(j):
        tot = 0.0
        for i in range(24):
            d = zc[j] - zc[i]; fm = math.sqrt(max(BARK[i], 20) * BARK[i + 1])
            spread = 27 * d if d < 0 else -(24 + 230 / fm - 0.2 * Lq[i]) * d
            tot += 10 ** ((Lq[i] + spread - (14.5 + zc[j])) / 10)
        return 10 * math.log10(tot + 1e-30)
    lim1 = min(150.0, 0.8 * f0)
    near = np.zeros_like(Pk, bool)
    for fm in refs: near |= np.abs(f - fm) < max(80.0, 0.03 * fm)   # band 3 is between the partials, as knock_bands' (the first run left them in)
    groups = {1: (f > 20) & (f < lim1), 2: (f >= 150) & (f < 0.8 * f0), 3: (~near) & (f >= f0) & (f < 5000) if key >= 60 else np.zeros_like(Pk, bool)}
    out = {}
    for g, sel in groups.items():
        N = 0.0
        for b in range(24):
            s2 = sel & (f >= BARK[b]) & (f < BARK[b + 1])
            if not s2.any(): continue
            fb = float(np.sqrt(max(BARK[b], 20) * BARK[b + 1])); Lb = 10 * math.log10(Pk[s2].sum() + 1e-30) + CAL; Tb = max(masked(b), iso226_spl(0, fb))
            if Lb > Tb: N += sone(iso226_phon(Lb, fb)) - sone(iso226_phon(Tb, fb))
        out[g] = N
    return out

CAL = 100.0   # B's nulls: no knock added reads nought; a 100 Hz knock added reads in band 1, and more of it alone than under a loud 100 Hz tone
_qt = _tone(523.25)
assert sum(knock_b(_qt, _qt, 72, 0.005).values()) == 0
_kb = knock_b(_qt + _burst(100, 0.005, 0.05), _qt, 72, 0.005); assert _kb[1] > 1 and _kb[1] > 5 * _kb[3], _kb
_lt = _qt + 0.5 * np.sin(2 * np.pi * 110 * np.arange(2 * FS) / FS); _km = knock_b(_lt + _burst(100, 0.005, 0.05), _lt, 72, 0.005); assert _km[1] < 0.8 * _kb[1], (_km, _kb)
CAL = 0.0
