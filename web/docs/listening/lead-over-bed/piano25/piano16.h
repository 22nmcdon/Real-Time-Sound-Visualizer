// Round 16 of the piano (web/docs/lead-over-bed.md): what round 16 adds over round 15's piano15.h.
#pragma once
#include <cmath>
#include "piano15.h"
namespace piano16 {
using piano::kPi;

// 2. The pedal's bank with each string a pair ("bankpair"): Bank15's strings, each partial two modes a fraction of a cent apart (a
//    fixed scatter by key, 0.3 to 1.5 cents, Weinreich's tuners as round 2's unisons have them), each taking half the input. One mode a
//    string decays smoothly; Lehtonen et al. 2007's listeners caught their synthetic pedal in the middle register by its "regular and
//    metallic" decay, and found the real pedal's beating "slightly increased" - two modes a string beat, as the struck unisons do.
//    Twice the bank's modes: its cost doubles (at a quarter of the rate, about 1.5 per cent of a core more).
struct Bank16 : piano15::Bank15 {
  static inline double cMax = 1.5, spreadDb = 0;   // the pairs' widest mistuning (cents); each string's coupling scattered over +-spreadDb
  std::vector<double> cpl;
  void make(double fs, bool stretch) {
    const double fd = fs / kDec;
    for (int k = 21; k <= 91; k++) {
      const double f0 = piano::hzOf(k) * (stretch ? std::pow(2.0, piano6::stretchCents(k) / 1200) : 1.0);
      const double B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k), Ls = piano2::lengthOf(k);
      const double b1 = std::max(0.25, 4.4e-3 * f0 - 0.04), b2 = 1.0e-6 * f0 + 1.1e-5;
      const double c = 0.3 + (cMax - 0.3) * std::fabs(piano2::scatter(k, 41));   // the pair's mistuning, cents
      const double cg = std::pow(10.0, spreadDb * piano2::scatter(k, 43) / 20);   // the string's coupling (Zambon et al. 2008: it differs string to string)
      for (int nn = 1; nn <= 8; nn++) {
        const double fn = nn * f0 * std::sqrt(1 + B * nn * nn) / std::sqrt(1 + B);
        if (fn > 4000) break;
        for (double s : { -0.5, 0.5 }) {
          m.add(fn * std::pow(2.0, s * c / 1200), lossScale * (b1 + b2 * (nn * kPi / Ls) * (nn * kPi / Ls)), fd); key.push_back(k); fr.push_back(fn); cpl.push_back(cg);
        }
      }
    }
    for (std::size_t i = 0; i < m.size(); i++) norm.push_back(0.5 * cpl[i] * (1 - std::sqrt(m.pr[i] * m.pr[i] + m.pi[i] * m.pi[i])) * (fc > 0 ? 1 / (1 + std::pow(fr[i] / fc, 2)) : 1.0));
    w.assign(m.size(), 0.0); open.assign(m.size(), 0.0);
    damp = std::exp(-6.91 / (0.5 * fd)); aLag = std::exp(-1 / (0.015 * fd));
    inLp.make(fs, 4500, false); outLp.make(fs, 4500, false);
  }
};
}  // namespace piano16
