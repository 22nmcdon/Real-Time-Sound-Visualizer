// Round 5 of the lead-over-bed study's piano (7 Dec): round 4's best, and the centre and the top.
// Study-only; nothing under core/ includes it. Round 4's parts (../piano4/piano4.h) are used as they
// are; what is new is the side's per-band bound and a halo that knows its keys.
#pragma once
#include "../piano4/piano4.h"

namespace piano5 {

using piano::kPi;

// A third-octave band pass for reading a band's level: three second-order sections (RBJ, Q 4.32) in
// series, about 48 dB down an octave off. A band split's own bands (a low pass less the one under it,
// tried first) let a partial an octave away through at about -20 dB, and at C7 the fundamental stands
// 45 dB over the board's 1 kHz, so read that way the mid looked 8 dB over the side where it was 4.7.
struct BP2 { double b0 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  void make(double fs, double f, double q) { const double w = 2 * kPi * f / fs, al = std::sin(w) / (2 * q), a0 = 1 + al;
    b0 = al / a0; b2 = -al / a0; a1 = -2 * std::cos(w) / a0; a2 = (1 - al) / a0; }
  double step(double x) { const double y = b0 * x + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };
struct Reader { BP2 s[3]; void make(double fs, double f) { for (auto& x : s) x.make(fs, f, 4.32); }
  double step(double x) { return s[2].step(s[1].step(s[0].step(x))); } };

// The side, held under the mid by `boundDb` in every band (round 5, e1 and e2). Each third octave's mid
// and side power is read through a sharp band pass (Reader) and followed over 5 ms; where the side
// would stand nearer the mid than the bound, that band's gain comes down, smoothly (1 ms down, 50 back),
// and never above one. The gain is applied to the board's modes in that band, in S's weights: S is a
// weighted sum of modes, so this is exact. (Applied through a band split instead, unequal gains broke
// the split's cancellation between neighbours, and the phrase's 1 kHz side rose by a decibel.) The mid is
// never touched, so the mono fold is round 4's to the bit.
struct SideBound {
  static constexpr int kBands = 21;
  // Followed over 5 ms and brought down in 1: at 20 and 5 the bound came too late for the knock's first
  // ten milliseconds, where a top note's side lives (C7's 1 kHz side moved from -4.7 to -5.0 dB only).
  static constexpr double kFollow = 0.005, kDown = 0.001;
  Reader rm[kBands], rs[kBands];
  double pm[kBands] = {}, ps[kBands] = {}, g[kBands];
  double aP, aDown, aUp, limit;
  static int bandOf(double f) { return std::clamp(static_cast<int>(std::floor(3 * std::log2(f / 141.0))) + 1, 0, kBands - 1); }
  SideBound(double fs, double boundDb) {
    for (int b = 0; b < kBands; b++) {
      const double fc = 141.0 * std::pow(2.0, (b - 0.5) / 3.0);
      rm[b].make(fs, std::min(fc, 0.45 * fs)); rs[b].make(fs, std::min(fc, 0.45 * fs)); g[b] = 1;
    }
    aP = std::exp(-1 / (kFollow * fs)); aDown = std::exp(-1 / (kDown * fs)); aUp = std::exp(-1 / (0.050 * fs));
    limit = std::pow(10.0, -boundDb / 20);
  }
  // Read the mid and the unbounded side, and move each band's gain.
  void read(double m, double s) {
    for (int b = 0; b < kBands; b++) {
      const double xm = rm[b].step(m), xs = rs[b].step(s);
      pm[b] = aP * pm[b] + (1 - aP) * xm * xm; ps[b] = aP * ps[b] + (1 - aP) * xs * xs;
      const double want = ps[b] > 1e-30 ? std::min(1.0, limit * std::sqrt(pm[b] / ps[b])) : 1.0;
      g[b] = want < g[b] ? aDown * g[b] + (1 - aDown) * want : aUp * g[b] + (1 - aUp) * want;
    }
  }
  // The board's S with each mode's weight times its band's gain.
  // Each mode's band is found once (it was found by a logarithm per mode per sample, which made e1
  // cost thirteen per cent of a core).
  std::vector<int> modeBand;
  double side(const piano4::Board4& bd) {
    if (modeBand.size() != bd.m.size()) { modeBand.clear(); for (double f : bd.m.f) modeBand.push_back(bandOf(f)); }
    double y = 0;
    for (std::size_t i = 0; i < bd.m.size(); i++) y += g[modeBand[i]] * bd.gs[i] * bd.m.zi[i];
    return bd.sScale * y;
  }
};

// Round 4's halo, each resonator knowing its key and frequency, so that the strings a sounding note
// would hold are left out while it sounds (round 5, t2): the struck key's own, and any within a few
// cents of one of the note's first three partials. A piano's undamped neighbours ring; the struck
// string is the struck string.
struct HaloKeyed {
  piano4::Modes m; std::vector<int> key; std::vector<char> muted; std::vector<double> w; double gain = 0.005, aFade = 0.995;
  explicit HaloKeyed(double fs) {
    for (int k = 92; k <= 108; k++) {
      const double f0 = piano::hzOf(k), B = std::exp(0.0926 * k - 13.64), Ls = piano2::lengthOf(k);
      const double b1 = 4.4e-3 * f0 - 0.04, b2 = 1.0e-6 * f0 + 1.1e-5;
      for (int n = 1; n <= 3; n++) {
        const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B);
        if (fn > 0.45 * fs) break;
        const double sg = b1 + b2 * (n * kPi / Ls) * (n * kPi / Ls);
        for (int s = -1; s <= 1; s += 2) { m.add(fn * std::pow(2.0, s * 0.25 / 1200), sg, fs); key.push_back(k); }
      }
    }
    muted.assign(m.size(), 0); w.assign(m.size(), 1.0);
    aFade = std::exp(-1 / (0.004 * fs));
  }
  // Which resonators to leave out, given the keys sounding (B by Rigaud above middle C, as the voices').
  void mute(const std::vector<int>& sounding, double cents = 5) {
    std::fill(muted.begin(), muted.end(), 0);
    for (int k : sounding) {
      const double f0 = piano::hzOf(k), B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k);
      for (std::size_t i = 0; i < m.size(); i++) {
        if (key[i] == k) { muted[i] = 1; continue; }
        for (int n = 1; n <= 3; n++) {
          const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B);
          if (std::fabs(1200 * std::log2(m.f[i] / fn)) < cents) muted[i] = 1;
        }
      }
    }
  }
  // A string left out fades from the input and the output over about 4 ms, and back the same way: cut in
  // one sample, its ringing stopped dead as a note began, which the core's click count read twice in the
  // top alone.
  double step(double x) {
    x += 1e-18; double y = 0;
    for (std::size_t i = 0; i < m.size(); i++) {
      w[i] = aFade * w[i] + (1 - aFade) * (muted[i] ? 0.0 : 1.0);
      const double a = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + w[i] * x, b = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
      m.zr[i] = a; m.zi[i] = b; y += w[i] * b;
    }
    return gain * y;
  }
};

}  // namespace piano5
