// Round 18 of the piano (web/docs/lead-over-bed.md): what round 18 adds over round 17's piano17.h.
#pragma once
#include <cmath>
#include "piano17.h"
namespace piano18 {
using piano::kPi;
// The diagnosis "bankfull18": round 16's bank (pairs) run at a rate of the renderer's own divided by `dec` (4, round 15's quarter rate,
// is Bank16 to the bit; 1 is the full rate). Bank15's step and Bank16's make with the divisor a member.
struct Bank18 : piano16::Bank16 {
  int dec = kDec;
  void make18(double fs, bool stretch, bool pairs) {
    const double fd = fs / dec;
    for (int k = 21; k <= 91; k++) {
      const double f0 = piano::hzOf(k) * (stretch ? std::pow(2.0, piano6::stretchCents(k) / 1200) : 1.0);
      const double B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k), Ls = piano2::lengthOf(k);
      const double b1 = std::max(0.25, 4.4e-3 * f0 - 0.04), b2 = 1.0e-6 * f0 + 1.1e-5;
      const double c = 0.3 + (cMax - 0.3) * std::fabs(piano2::scatter(k, 41)), cg = std::pow(10.0, spreadDb * piano2::scatter(k, 43) / 20);
      for (int nn = 1; nn <= 8; nn++) {
        const double fn = nn * f0 * std::sqrt(1 + B * nn * nn) / std::sqrt(1 + B);
        if (fn > 4000) break;
        if (pairs) for (double s : { -0.5, 0.5 }) { m.add(fn * std::pow(2.0, s * c / 1200), lossScale * (b1 + b2 * (nn * kPi / Ls) * (nn * kPi / Ls)), fd); key.push_back(k); fr.push_back(fn); cpl.push_back(cg); }
        else { m.add(fn, lossScale * (b1 + b2 * (nn * kPi / Ls) * (nn * kPi / Ls)), fd); key.push_back(k); fr.push_back(fn); cpl.push_back(1.0); }
      }
    }
    const double half = pairs ? 0.5 : 1.0;
    for (std::size_t i = 0; i < m.size(); i++) norm.push_back(half * cpl[i] * (1 - std::sqrt(m.pr[i] * m.pr[i] + m.pi[i] * m.pi[i])) * (fc > 0 ? 1 / (1 + std::pow(fr[i] / fc, 2)) : 1.0));
    w.assign(m.size(), 0.0); open.assign(m.size(), 0.0);
    damp = std::exp(-6.91 / (0.5 * fd)); aLag = std::exp(-1 / (0.015 * fd));
    inLp.make(fs, dec == 1 ? 20000 : 4500, false); outLp.make(fs, dec == 1 ? 20000 : 4500, false);
  }
  double step(double x) {
    const double xin = inLp.step(x);
    if (++ph == dec) {
      ph = 0; double y = 0; const double xi = xin + 1e-30;
      for (std::size_t i = 0; i < m.size(); i++) {
        w[i] = aLag * w[i] + (1 - aLag) * open[i];
        const double a = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + w[i] * norm[i] * xi, b = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
        const double d = w[i] > 0.999 ? 1.0 : w[i] < 0.001 ? damp : std::pow(damp, 1 - w[i]);
        m.zr[i] = a * d; m.zi[i] = b * d; y += m.zi[i];
      }
      if ((++n & 63) == 0) for (std::size_t i = 0; i < m.size(); i++) { if (std::fabs(m.zr[i]) < 1e-25) m.zr[i] = 0; if (std::fabs(m.zi[i]) < 1e-25) m.zi[i] = 0; if (w[i] < 1e-20) w[i] = 0; }
      prev = cur; cur = y;
    }
    return gain * outLp.step(prev + (ph + 1.0) / dec * (cur - prev));
  }
};
}  // namespace piano18
