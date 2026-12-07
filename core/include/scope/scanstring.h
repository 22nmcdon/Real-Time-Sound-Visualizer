// Scan String (web/docs/scan-string.md, built 4 Dec): a string between what
// Scan reads and the wave it becomes. The reading pulls a ring of masses on
// springs and the wave is made from the ring, so the tone hangs from the
// picture: a change reaches it late, overshoots and drifts back, and a held
// chord keeps moving slowly. Scanned synthesis (Verplank, Mathews and Shaw;
// REFERENCES.md).
//
// The ring is shift-invariant, so its spatial harmonics are independent: the
// string is one damped oscillator a harmonic, driven by the reading's own
// harmonic, and since a table keeps harmonics 1 to 64 those 64 are the whole
// of what can be heard. Each is stepped once a picture frame by its exact
// solution with the reading held over the frame, so it is stable at any frame
// length, any rate and any damping (the design study's `sstring.h`, "modal",
// which matched the loop study's 256-mass ring to -50 dB at a 130th of its
// cost).
//
// The law is round 3's (f), Drift, which the owner chose on 4 Dec, on one
// knob since 7 Dec (the owner's, after round 4; the design's *One knob*):
//
//   String  how much it moves. Its path has two legs. On the first, String's
//           first half, the pull slows from 60 Hz (a frame: the reading
//           within a per cent of itself) to the law's `pull`, half a hertz,
//           while each mode's damping loosens from critical to 0.6 of it: a
//           firm lag, slowing.
//           On the second the neighbours' springs stiffen from nothing to a
//           cutoff at the 4th harmonic and the damping loosens on to a tenth,
//           so the string drifts. Each leg's twentieths are placed along it
//           so each moves the tables by the same distance open loop (round
//           2's method, `place`; web/docs/listening/scan-string/round4/arc4.py).
//           The first leg is given half the knob, not the share its distance
//           would take (about two thirds), so the drift starts sooner; half is
//           as short as it goes with every step still within 8 dB of the
//           smallest, the bound the evenness was built for (round4.html).
//
// The pull where the first leg ends was a second knob, Pace, from 4 to 7 Dec:
// 0.25 to 1.2 Hz on a log scale, with the wander an octave and a half either
// way at the slow end and a third of one at the fast. Round 4 found its fast
// end made String's top stiller and more regular than today's, one knob
// working against the other, so the owner took it off the face. It is fixed
// where its default stood, Pace 44, where String 100 is round 3's (f) at full:
// 0.4985 Hz, written out to the bit the knob gave so nothing heard moved, and
// the rate wanders about an octave either way.
//
// What keeps the drift from pulsing, each from a round that failed without
// it: every mode damped at its own critical's fraction (a constant Q, so no
// mode rings longer than its neighbours); any mode faster than 1.5 Hz held at
// critical (round 2: a string loose where it is fast, in a closed loop, is a
// tremolo); each harmonic's rate moved within three quarters of an octave
// along the golden ratio's sequence, the two hands' differently, so no two
// swing at a simple ratio; and the whole string's rate wandering with the
// picture's own brightness, smoothed over 1.5 s less the same over 6 s, so
// its tempo follows how the figure changes, never a clock.
//
// Nothing here allocates: four arrays of 65 a string, made with it.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>

namespace scope {

struct ScanStringLaw {
  double pullFrom = 60;                 // the pull at nought, Hz
  // The pull where the first leg ends, Hz: round 4's Pace 44, 0.25 * (1.2 / 0.25)^0.44, as that knob gave it.
  double pull = 0.49852409425497018;
  double wanderAt = 1, wanderRef = 0.5, wanderSlope = 0.5;  // octaves of wander: wanderAt at wanderRef Hz, more slower
  double springsFrom = 64, springsTo = 4;  // the springs' cutoff harmonic, 1 / sqrt(T), over the second leg
  double dampFrom = 1, dampLeg = 0.6, dampTo = 0.1;  // of each mode's own critical: at nought, the legs' meeting, full
  double leg = 0.3;                     // where on the path the first leg ends
  double calmHz = 1.5;                  // a mode faster than this is held at critical; at half of it, the law's
  double spread = 1.5;                  // octaves, the harmonics' rates spread across
  double wanderTau = 1.5;               // seconds, the brightness's quick smoothing (the slow is four times it)
  // u along the path at every twentieth of String (scanstring_arc.py), straight between.
  std::array<double, 21> place { { 0, 0.079, 0.115, 0.145, 0.170, 0.193, 0.214, 0.236, 0.260, 0.282, 0.300,
                                   0.395, 0.488, 0.583, 0.675, 0.760, 0.830, 0.885, 0.930, 0.967, 1 } };
};

inline const ScanStringLaw& scanStringLaw() {
  static const ScanStringLaw law;
  return law;
}

// How far the rate wanders at a pull, octaves either way: about one at the law's.
inline double scanStringWander(double hz, const ScanStringLaw& law = scanStringLaw()) {
  return std::max(0.0, law.wanderAt + law.wanderSlope * std::log2(law.wanderRef / hz));
}
// Where on the path a String (a fraction) stands.
inline double scanStringPath(double amount, const ScanStringLaw& law = scanStringLaw()) {
  const double x = std::clamp(amount, 0.0, 1.0) * 20;
  const std::size_t i = std::min<std::size_t>(19, static_cast<std::size_t>(x));
  return law.place[i] + (x - static_cast<double>(i)) * (law.place[i + 1] - law.place[i]);
}

class ScanString {
 public:
  static constexpr std::size_t kTop = 64;
  using Harmonics = std::array<double, kTop + 1>;

  // Forget the shape: the next reading seeds it at rest (a load, a String from nought, a voice new to its slot).
  void unseat() { seeded_ = false; }
  bool seeded() const { return seeded_; }
  // How many times it has seeded, and been stepped: a harness's proof it did its work.
  long seeds() const { return seeds_; }
  long steps() const { return steps_; }
  // The rate the last step ran at, over the law's (the wander), and how much the modes are moving: for a harness.
  double rate() const { return rate_; }
  double moving() const {
    double e = 0;
    for (std::size_t h = 1; h <= kTop; h++) e += va_[h] * va_[h] + vb_[h] * vb_[h];
    return e;
  }
  // A dark reading: the table is held, and so is the string, at rest where it was.
  void dark() { va_.fill(0); vb_.fill(0); }

  /* The reading's harmonics a, b (1 to kTop) moved to the string's over dt
     seconds, at String `amount` (a fraction). `hand` (0 or 1) sets the
     harmonics' spread, so the two hands' strings never swing alike. */
  void step(Harmonics& a, Harmonics& b, double amount, double dt, int hand,
            const ScanStringLaw& law = scanStringLaw()) {
    constexpr double tau = 6.283185307179586;
    dt = std::max(0.0, dt);
    const double u = scanStringPath(amount, law);
    const double pullTo = law.pull;
    // The picture's brightness: harmonics 1 to 16's centroid by power, and how it drifts.
    double num = 0, den = 0;
    for (std::size_t h = 1; h <= 16; h++) {
      const double p = a[h] * a[h] + b[h] * b[h];
      num += static_cast<double>(h) * p;
      den += p;
    }
    const double c = den > 1e-20 ? num / den : 1;
    if (!seeded_) { cFast_ = cSlow_ = c; cSize_ = 0.05; }
    cFast_ += (1 - std::exp(-dt / law.wanderTau)) * (c - cFast_);
    cSlow_ += (1 - std::exp(-dt / (4 * law.wanderTau))) * (cFast_ - cSlow_);
    const double dev = cFast_ - cSlow_;
    cSize_ += (1 - std::exp(-dt / (8 * law.wanderTau))) * (dev * dev - cSize_);
    const double drift = std::tanh(dev / std::sqrt(std::max(cSize_, 1e-6)));
    const double rate = std::exp2(scanStringWander(pullTo, law) * drift);
    rate_ = rate;
    // The path's two legs.
    double f, z, kc;
    if (u <= law.leg) {
      const double s = law.leg > 0 ? u / law.leg : 1;
      f = law.pullFrom * std::pow(pullTo / law.pullFrom, s);
      z = law.dampFrom * std::pow(law.dampLeg / law.dampFrom, s);
      kc = law.springsFrom;
    } else {
      const double s = (u - law.leg) / (1 - law.leg);
      f = pullTo;
      z = law.dampLeg * std::pow(law.dampTo / law.dampLeg, s);
      kc = law.springsFrom * std::pow(law.springsTo / law.springsFrom, s);
    }
    const double w = tau * f * rate, T = 1 / (kc * kc), calm = tau * law.calmHz;
    const auto& kk = ringTerms();
    if (!seeded_) {
      for (std::size_t h = 1; h <= kTop; h++) {
        const double g = 1 / (1 + T * kk[h]);
        xa_[h] = a[h] * g; xb_[h] = b[h] * g; va_[h] = vb_[h] = 0;
      }
      seeded_ = true;
      seeds_++;
    }
    steps_++;
    const double salt = hand == 1 ? 0.36787944117144233 : 0;
    for (std::size_t h = 1; h <= kTop; h++) {
      const double g = std::fmod(static_cast<double>(h) * 0.6180339887498949 + salt, 1.0);
      const double W2 = w * w * (1 + T * kk[h]) * std::exp2(2 * law.spread * (g - 0.5));
      const double W = std::sqrt(W2);
      // Each mode at z of its own critical, held at critical above calmHz, log between with the octave.
      const double r = std::clamp(std::log2(W / calm) + 1, 0.0, 1.0);
      const double ad = std::exp(std::log(z * W) + r * (std::log(std::max(z * W, W)) - std::log(z * W)));
      const double d2 = W2 - ad * ad;
      double cs, sn;
      if (d2 > 1e-9) { const double wd = std::sqrt(d2); cs = std::cos(wd * dt); sn = std::sin(wd * dt) / wd; }
      else if (d2 < -1e-9) { const double wh = std::sqrt(-d2); cs = std::cosh(wh * dt); sn = std::sinh(wh * dt) / wh; }
      else { cs = 1; sn = dt; }
      const double e = std::exp(-ad * dt), gain = 1 / (1 + T * kk[h]);
      const auto move = [&](double p, double& x, double& v) {
        const double y0 = x - p * gain, v0 = v;
        x = p * gain + e * (y0 * cs + (v0 + ad * y0) * sn);
        v = e * (v0 * cs - (W2 * y0 + ad * v0) * sn);
      };
      move(a[h], xa_[h], va_[h]);
      move(b[h], xb_[h], vb_[h]);
      a[h] = xa_[h];
      b[h] = xb_[h];
    }
  }

 private:
  // The ring's own k'^2, (N / 2 pi)^2 (2 - 2 cos(2 pi k / N)) for N = 256: k^2 within a per cent to the 64th.
  static const Harmonics& ringTerms() {
    static const Harmonics kk = [] {
      Harmonics t {};
      constexpr double n = 256, tau = 6.283185307179586;
      for (std::size_t h = 1; h <= kTop; h++) t[h] = (n / tau) * (n / tau) * (2 - 2 * std::cos(tau * static_cast<double>(h) / n));
      return t;
    }();
    return kk;
  }
  Harmonics xa_ {}, xb_ {}, va_ {}, vb_ {};
  double cFast_ = 0, cSlow_ = 0, cSize_ = 0.05;
  bool seeded_ = false;
  long seeds_ = 0, steps_ = 0;
  double rate_ = 1;
};

}  // namespace scope
