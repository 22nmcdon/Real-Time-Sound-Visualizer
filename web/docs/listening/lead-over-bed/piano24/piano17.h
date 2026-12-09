// Round 17 of the piano (web/docs/lead-over-bed.md): what round 17 adds over round 16's piano16.h.
#pragma once
#include <cmath>
#include "piano16.h"
namespace piano17 {
// 1. The damper without the squeak. Round 15's continuous damper moved each string's loop low pass toward the damped one (piano2.h's
//    lpD) as it landed and rubbed; a one-pole's phase delay grows with its pole, so the loop lengthened and the pitch fell - measured on
//    round 16's best, the fundamental 30 cents down at G5, 38 at C6, 52 at E6 through the damped decay, and nought with the low pass
//    held (squeak17.py). Here the low pass stays where it was struck and the damper crossfades a symmetric five-tap FIR in, its delay
//    two samples at every frequency whatever the crossfade (Smith's linear-phase loop filter; Erkut et al. 2000 move the gain only).
//    The FIR is the least-squares fit, over the whole band, of the damped one-pole's magnitude with its gain at DC one: never over one
//    (so the loop stays passive), gentler than the one-pole high up (at 5 kHz 0.82 a pass against 0.71 for a pole of 0.525).
inline void fitFir(double p, double& a0, double& a1, double& a2) {
  // H(w) = 1 + a1 (2 cos w - 2) + a2 (2 cos 2w - 2): the two free taps by least squares on 64 points over (0, pi]
  double s11 = 0, s12 = 0, s22 = 0, r1 = 0, r2 = 0;
  for (int i = 0; i < 64; i++) {
    const double w = 0.01 + (piano::kPi - 0.01) * i / 63.0;
    const double M = (1 - p) / std::sqrt(1 - 2 * p * std::cos(w) + p * p), u = 2 * std::cos(w) - 2, v = 2 * std::cos(2 * w) - 2, y = M - 1;
    s11 += u * u; s12 += u * v; s22 += v * v; r1 += u * y; r2 += v * y;
  }
  const double det = s11 * s22 - s12 * s12; a1 = (r1 * s22 - r2 * s12) / det; a2 = (r2 * s11 - r1 * s12) / det; a0 = 1 - 2 * a1 - 2 * a2;
}
// Switch a voice's strings to it (after start): the FIR fitted to each string's damped pole, its two samples taken from Bf.
inline void firDamper(piano2::Voice& v) {
  for (auto& st : v.u) {
    if (st.nBf < 4) continue;   // (no damped key's run to the bridge is this short; left on the one-pole if one were)
    fitFir(st.lpD, st.fa0, st.fa1, st.fa2); st.fq = 0; st.nBf -= 2;
  }
}
}  // namespace piano17
