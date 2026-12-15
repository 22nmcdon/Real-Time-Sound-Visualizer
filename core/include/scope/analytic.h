// The complex plane's shared engine (1 Dec, the owner's, after three
// listening rounds: web/docs/listening/plane-prototypes/ and its musical/ and
// settle/). Each stereo sample is one point z = L + iR, and the Plane's types
// act on it over time rather than bending each point on its own, which can
// only add harmonics. What every type stands on:
//
//   Hilbert   a pair of allpass chains whose outputs are 90 degrees apart, so
//             plain + i late is analytic: every partial a positive frequency.
//             Olli Niemitalo's arrangement, each section y = c (x + y[n-2]) -
//             x[n-2] with c the SQUARE of the published coefficient (a public
//             version used them unsquared and leaked the wrong sideband at
//             about -20 dB), here with six sections a chain, refitted by
//             Laurent de Soras's HIIR halfband design at a transition of
//             0.0002 (the prototypes' hil.py). Niemitalo's own four hold the
//             quarter turn only above about 22 Hz at 48 kHz (the wrong sideband
//             -18.7 dB at 12 Hz, -36.9 at 20); the six hold it to -56.9 dB at
//             12 Hz for two units a voice more (bench.cpp there). Chosen over
//             a Low keep crossover in front of the four because a crossover
//             always acts - it turns the low band's phase whether the player
//             wants the bass kept or not - where the six cost only time; Low
//             keep stays a control of Spin's for the bass a player wants
//             unshifted, and is off at rest.
//   Phasor    a double-precision rotating pointer, a multiply a sample,
//             renormalised every 256 so its length never drifts.
//   DC        one-pole blockers at 5 Hz before anything is turned: a constant
//             turned at a rate is a tone at that rate.
//
// Each is a value an instance holds, with no globals and nothing true of the
// type that cannot be true of one instance, so the free rack
// (web/docs/free-rack.md) can lift them as they are. Nothing here allocates.

#pragma once

#include <array>
#include <cmath>
#include <complex>

#include "scope/wave.h"

namespace scope {

using Cplx = std::complex<double>;

/* The six-section refit's twelve coefficients, already squared, smallest
   first: the even places the plain chain's, the odd the late chain's. */
inline constexpr std::array<double, 12> kHilbertSix = {
  0.11335390662473935, 0.365788550635535, 0.6118488771204004, 0.7843750793552338,
  0.886558927350851, 0.9420160468675538, 0.9708042652610221, 0.9854237975775355,
  0.9927803791859683, 0.9964925978272133, 0.9984231204873986, 0.9995501698504603 };

struct Hilbert {
  static constexpr int kSections = 6;
  std::array<double, kSections> px1 {}, px2 {}, py1 {}, py2 {}, lx1 {}, lx2 {}, ly1 {}, ly2 {};
  double late = 0;
  void clear() { *this = Hilbert(); }
  /* One sample in, the analytic one out: the plain chain's answer as its
     real part (the allpassed signal a type's dry is taken from) and the late
     chain's, a sample later, as its imaginary part. */
  Cplx step(double x) {
    double a = x, b = x;
    for (int k = 0; k < kSections; k++) {
      const auto i = static_cast<std::size_t>(k);
      const double cp = kHilbertSix[2 * i], cl = kHilbertSix[2 * i + 1];
      /* Each section's answer held off the subnormals a long silence leaves
         (10 Dec): until then only the chains' last answers were, and a
         silence after any sound left most of the sections' states ringing
         down into subnormals and staying there - 10 s of it cost twenty
         times what it costs zeroed, without flush-to-zero, which the
         site's WebAssembly has not got. Flushed here, every state is a
         section's answer or the one before's, so all of them reach nought. */
      double y = cp * (a + py2[i]) - px2[i];
      if (std::fabs(y) < 1e-30) y = 0;
      px2[i] = px1[i]; px1[i] = a; py2[i] = py1[i]; py1[i] = y; a = y;
      double z = cl * (b + ly2[i]) - lx2[i];
      if (std::fabs(z) < 1e-30) z = 0;
      lx2[i] = lx1[i]; lx1[i] = b; ly2[i] = ly1[i]; ly1[i] = z; b = z;
    }
    const Cplx out(a, late);
    late = b;
    return out;
  }
};

// One pole at 5 Hz, `k` from dcPole.
struct DcBlock {
  double x1 = 0, y1 = 0;
  double step(double x, double k) {
    double y = x - x1 + k * y1;
    if (std::fabs(y) < 1e-30) y = 0;
    x1 = x; y1 = y;
    return y;
  }
};
inline double dcPole(double rate) { return std::exp(-kTwoPi * 5 / rate); }

// The rotating pointer: a multiply a sample, renormalised every 256, in double precision.
struct Phasor {
  Cplx z { 1, 0 }, w { 1, 0 };
  double inc = 0;
  int count = 0;
  Cplx step(double cyclesPerSample) {
    if (cyclesPerSample != inc) { inc = cyclesPerSample; w = std::polar(1.0, kTwoPi * inc); }
    const Cplx now = z;
    z *= w;
    if (++count == 256) { count = 0; z /= std::abs(z); }
    return now;
  }
};

/* A Linkwitz-Riley crossover of the fourth order, two Butterworth biquads a
   side, whose low and high add to an allpass: Spin's Low keep. Worked out
   only when its frequency moves. */
struct LrBiquad {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  double step(double x) {
    const double y = b0 * x + z1;
    z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y;
    if (std::fabs(z1) < 1e-30) z1 = 0;
    if (std::fabs(z2) < 1e-30) z2 = 0;
    return y;
  }
  void set(double fc, double rate, bool high) {
    const double w = kTwoPi * fc / rate, c = std::cos(w), s = std::sin(w), al = s / (2 * std::sqrt(0.5)), a0 = 1 + al;
    if (high) { b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = b0; }
    else { b0 = (1 - c) / 2 / a0; b1 = (1 - c) / a0; b2 = b0; }
    a1 = -2 * c / a0; a2 = (1 - al) / a0;
  }
};
struct Crossover {
  double fc = -1;
  LrBiquad lo1, lo2, hi1, hi2;
  void set(double f, double rate) {
    if (f == fc) return;
    fc = f;
    lo1.set(f, rate, false); lo2.set(f, rate, false);
    hi1.set(f, rate, true); hi2.set(f, rate, true);
  }
  void split(double x, double& lo, double& hi) { lo = lo2.step(lo1.step(x)); hi = hi2.step(hi1.step(x)); }
  void clear() { *this = Crossover(); }
};

}  // namespace scope
