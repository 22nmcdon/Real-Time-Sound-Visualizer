// Round 19 of the piano (web/docs/lead-over-bed.md): what round 19 adds over round 18's piano18.h.
#pragma once
#include <cmath>
#include "piano18.h"
namespace piano19 {
using piano::kPi;
// The diagnosis "fund19=K,K": a key's loudness trim moved off its attack onto its fundamental. Its voice takes its neighbours' trim (the
// median of the seven around it, as its thump already does), and the rest of its own trim goes to an RBJ peaking filter at its
// fundamental (Q 4): its body as loud as the voicing made it, its broadband attack as loud as its neighbours'. Round 19 found C5's and
// C#5's attack 6 to 12 dB over their neighbours' at the audience while their body stood 8 dB under - the trim lifting both.
struct Peak {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  void make(double fs, double f, double db, double q) {
    const double A = std::pow(10.0, db / 40), w = 2 * kPi * f / fs, al = std::sin(w) / (2 * q), c = std::cos(w), a0 = 1 + al / A;
    b0 = (1 + al * A) / a0; b1 = -2 * c / a0; b2 = (1 - al * A) / a0; a1 = -2 * c / a0; a2 = (1 - al / A) / a0;
  }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; }
};
}  // namespace piano19
