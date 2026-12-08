// Round 11 of the lead-over-bed study's piano (7 Dec): how the sound reaches the listener, after the owner's radiation
// research (research-radiation.md). Study-only; nothing under core/ includes it.
#pragma once
#include <cmath>
#include <functional>
#include <vector>
#include "../piano9/piano9.h"

namespace piano11 {

using piano::kPi;

// Change 2: the board's mean response from the strings' force, shaped to a target in each third of an octave above 150 Hz.
// The target, after Suzuki (radiated "fairly efficiently" from 100 Hz to 1 kHz, "very efficiently above 1.4 kHz") and
// Giordano (p / v_b largest near 1 kHz, falling above about 5 kHz): level from 150 Hz to 1 kHz, rising 2 dB to 1.4 kHz,
// level to 5 kHz, then falling 6 dB an octave. Under 150 Hz the base's radiation weighting (Board4's sigmaRad) stays. The
// shape is relative to the 300 Hz band, so the board's level there is the base's.
inline double radiationTarget(double f) {
  if (f < 1000) return 0.0;
  if (f < 1400) return 2.0 * std::log2(f / 1000) / std::log2(1.4);
  if (f < 5000) return 2.0;
  return 2.0 - 6.0 * std::log2(f / 5000);
}
inline void shapeRadiation(piano4::Board4& bd, double fs, const std::function<double(double)>& target) {
  auto bandOf = [](double f) { return static_cast<int>(std::floor(3 * std::log2(f / 150.0))); };
  std::vector<double> p(40, 0.0), w(40, 0.0);
  for (std::size_t i = 0; i < bd.m.size(); i++) {
    const double f = bd.m.f[i]; if (f < 150) continue;
    const double r = std::sqrt(bd.m.pr[i] * bd.m.pr[i] + bd.m.pi[i] * bd.m.pi[i]), eta = -std::log(r) * fs / (kPi * f);
    const int b = std::min(39, bandOf(f)); p[b] += bd.gm[i] * bd.gm[i] / (2 * kPi * f * eta);
    w[b] = 150.0 * std::pow(2.0, (b + 1) / 3.0) - 150.0 * std::pow(2.0, b / 3.0);
  }
  const int ref = bandOf(300.0);
  const double pRef = p[ref] / w[ref];
  for (std::size_t i = 0; i < bd.m.size(); i++) {
    const double f = bd.m.f[i]; if (f < 300) continue;
    const int b = std::min(39, bandOf(f)); if (p[b] <= 0) continue;
    const double have = 10 * std::log10(p[b] / w[b] / pRef), want = target(150.0 * std::pow(2.0, (b + 0.5) / 3.0));
    const double g = std::pow(10.0, (want - have) / 20);
    bd.gm[i] *= g; bd.gs[i] *= g; bd.gl[i] *= g; bd.gr[i] *= g;
  }
}

// Change 4: the lid and the board's underside, in place of round 7's lid, rim and floor. All geometric or assumed (the
// research's section 4 says so of its own table): a lid tap spread over three sub-taps 0.4 ms apart (a wide reflector's
// shallow comb), high-passed at 200 Hz (a finite lid diffracts the lows away) with its highs 2 dB down over 5 kHz; and the
// underside by way of the floor, in antiphase, low-passed at 300 Hz. Closed, no lid tap, the cavity's low shelf up 4 dB
// under 200 Hz and the highs 5 dB down over 1.5 kHz; half stick, the lid tap 3 dB weaker and the highs 2 dB down over
// 2 kHz. The delays and levels by listening point are the research's geometry (lid 1.5-6 ms, underside 1.5-4 ms).
struct Lid {
  enum State { Open, Half, Closed } state = Open;
  double lidDelay = 0.0045, lidLevel = -9, underDelay = 0.003, underLevel = -12, cavityDb = 4;
  // Round 11's second pass, read from tables/lid_params.txt by listening point: the sub-taps' spread (s), the lid's high pass
  // (Hz, and 1 or 2 first-order stages), the direct sound's shadow by the rim above 300 Hz (dB, 0 for none), and the closed
  // lid's high shelf (dB, Hz).
  double spread = 0.0004, lidHpHz = 200, shadowDb = 0, hfClosedDb = -5, hfClosedHz = 1500; int lidHpOrder = 1;
  double hpX2 = 0, hpY2 = 0, lpS = 0, aS = 0;
  double fs = 48000; std::vector<double> buf; int w = 0;
  double hpX = 0, hpY = 0, aHp = 0, lpL = 0, aL = 0, lpU = 0, aU = 0, lp200 = 0, a200 = 0, lpHi = 0, aHi = 0, hiGain = 1, lowGain = 0;
  void make(double rate) {
    fs = rate; buf.assign(static_cast<std::size_t>(0.012 * fs) + 4, 0.0);
    aHp = std::exp(-2 * kPi * lidHpHz / fs); aS = std::exp(-2 * kPi * 300 / fs); aL = std::exp(-2 * kPi * 5000 / fs); aU = std::exp(-2 * kPi * 300 / fs);
    a200 = std::exp(-2 * kPi * 200 / fs);
    const double fHi = state == Closed ? hfClosedHz : 2000; aHi = std::exp(-2 * kPi * fHi / fs);
    hiGain = state == Closed ? std::pow(10.0, hfClosedDb / 20.0) : state == Half ? std::pow(10.0, -2 / 20.0) : 1.0;
    lowGain = state == Closed ? std::pow(10.0, cavityDb / 20.0) - 1 : 0.0;
  }
  double at(double d) const {
    const double pos = w - d * fs; int i0 = static_cast<int>(std::floor(pos)); const double fr = pos - i0;
    auto get = [&](int i) { const int n = static_cast<int>(buf.size()); i %= n; if (i < 0) i += n; return buf[static_cast<std::size_t>(i)]; };
    return (1 - fr) * get(i0) + fr * get(i0 + 1);
  }
  // One channel's sample: x in, x with its lid and underside out (two Lids, one a channel, run alike).
  double step(double x) {
    buf[static_cast<std::size_t>(w)] = x; if (++w == static_cast<int>(buf.size())) w = 0;
    double y = x;
    if (shadowDb != 0) { lpS = (1 - aS) * x + aS * lpS; y = lpS + std::pow(10.0, shadowDb / 20) * (x - lpS); }   // the rim's shadow
    if (state != Closed) {
      const double g = std::pow(10.0, (lidLevel - (state == Half ? 3 : 0)) / 20) / 3;
      const double s = g * (at(lidDelay - spread) + at(lidDelay) + at(lidDelay + spread));
      // the lid's high pass (one or two first-order stages), then its highs 2 dB down over 5 kHz
      hpY = aHp * (hpY + s - hpX); hpX = s;
      double hp = hpY;
      if (lidHpOrder > 1) { hpY2 = aHp * (hpY2 + hp - hpX2); hpX2 = hp; hp = hpY2; }
      lpL = (1 - aL) * hp + aL * lpL;
      y += lpL + std::pow(10.0, -2 / 20.0) * (hp - lpL);
    }
    const double u = at(underDelay);
    lpU = (1 - aU) * u + aU * lpU;
    y -= std::pow(10.0, underLevel / 20) * lpU;
    if (lowGain != 0) { lp200 = (1 - a200) * y + a200 * lp200; y += lowGain * lp200; }
    if (hiGain != 1) { lpHi = (1 - aHi) * y + aHi * lpHi; y = lpHi + hiGain * (y - lpHi); }
    return y;
  }
};

}  // namespace piano11
