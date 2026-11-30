// The Plane's bend as a stage of its own (30 Nov, after the Plane and Space
// study, web/docs/listening/plane-space/): its settings, the point function,
// and the oversampler that runs it, each a value handed in or an instance
// held by whoever runs it - no globals, and nothing true of the type that
// cannot be true of one instance - so the free rack's first stage
// (web/docs/free-rack.md, section 5) can lift it as it is.
//
// Two places run it: the Plane, on the pair after the voices are summed
// (Chord, as it always did), and since 30 Nov each voice of a Poly hand on
// its own heard pair before the sum (Each note), one oversampler a voice.
//
// Soft (30 Nov) rounds the corners of Mirror, Fold and Snap, with the study's
// curves (proto.h there). At nought every branch is the Plane's own
// arithmetic, line for line and in the same order, so a setup without Soft
// plays to the bit as it did; core/tests/pieces/planemodes.py holds that.
// Clip and Twist take no Soft: Clip is a tanh already, with no corner to
// round, and Twist's only corner, the point of its cone at the centre, moved
// no reading by as much as a decibel in the study.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

#include "scope/wave.h"

namespace scope {

// What one bend does: the Plane's non-linear stages, in Plane::op's order.
struct BendSettings {
  int mirror = 0;       // a bitmask: 1 folds X onto its positive half, 2 folds Y
  int limit = 0;        // 0 nothing, 1 the clip, 2 the fold, at `radius`
  double radius = 0.4;
  double twist = 0;     // radians a unit of distance from the centre
  double snap = 0;      // the grid's step, nought for none
  double soft = 0;      // nought to one
  bool nonlinear() const { return mirror != 0 || limit != 0 || twist != 0 || snap > 0; }
};

/* Snap's rounded riser: each step's middle flat and its riser
   n + 1/2 sign(u) |2u|^p, u the distance from the step's middle, p = 1 + 1/s.
   At Soft 1, p = 2: no corner anywhere and a slope of 2 on the riser; the
   hard step as s goes to nought. */
inline double bendSoftStep(double v, double s) {
  const double n = jsRound(v), u = v - n, p = 1 + 1 / s;
  return n + 0.5 * (u < 0 ? -1 : 1) * std::pow(std::fabs(2 * u), p);
}

/* One point through the bend, in place. Soft s, nought to one:

   Mirror  |x| becomes x tanh(x / e), e = 0.1 s of full scale: the fold line a
           bend as wide as e, the same as |x| a few e away.
   Fold    the triangle of the distance (peaks at r, a bounce off the centre
           at 2r) becomes the smooth triangle asin(a sin p) / asin(a), p =
           pi m / 2r, a = 1 - s, and the bounce a pass through the centre,
           |g| to g by s. At Soft 1 it is r sin(pi m / 2r), the sine folder,
           which lifts a figure smaller than r by up to pi/2: Soft makes Fold
           act sooner, alive below the radius where the hard fold is not.
   Snap    bendSoftStep's risers.

   Clip and Twist are the Plane's whatever the Soft. */
inline void bendPoint(const BendSettings& b, double& x, double& y) {
  const double s = b.soft;
  if (s > 0) {
    const double e = 0.1 * s;
    if (b.mirror & 1) x = x * std::tanh(x / e);
    if (b.mirror & 2) y = y * std::tanh(y / e);
  } else {
    if (b.mirror & 1) x = std::fabs(x);
    if (b.mirror & 2) y = std::fabs(y);
  }
  if (b.twist != 0) {
    const double a = b.twist * std::sqrt(x * x + y * y), c = std::cos(a), sn = std::sin(a);
    const double tx = x * c - y * sn;
    y = x * sn + y * c; x = tx;
  }
  if (b.limit != 0) {
    const double m = std::sqrt(x * x + y * y);
    if (m > 0) {
      const double r = b.radius;
      double to;
      if (b.limit == 1) to = r * std::tanh(m / r);
      else if (s > 0) {
        const double a = std::fmax(1 - s, 1e-4), p = kPi * m / (2 * r);
        const double g = std::asin(a * std::sin(p)) / std::asin(a);
        to = r * ((1 - s) * std::fabs(g) + s * g);
      } else { const double t = std::fmod(m, 2 * r); to = t <= r ? t : 2 * r - t; }
      const double k = to / m; x *= k; y *= k;
    }
  }
  if (b.snap > 0) {
    if (s > 0) { x = bendSoftStep(x / b.snap, s) * b.snap; y = bendSoftStep(y / b.snap, s) * b.snap; }
    else { x = jsRound(x / b.snap) * b.snap; y = jsRound(y / b.snap) * b.snap; }
  }
}

/* The oversampler the bend runs in: the base-rate history shifted along, the
   oversampled one a ring, as the page's makeOversampler. Fixed arrays at the
   largest factor, so an instance is made once and nothing is allocated when
   its factor changes. `op` is what runs at the high rate, a callable taking
   a point in place, so the Plane runs its own `op` through it and a voice
   runs `bendPoint` - one arithmetic for both. It puts the pair
   (32f - f) / f base samples late: 31 at 2x or 4x.

   `stepLate` is the governor's 1x (Each note stepped down): the bend at the
   base rate on the input 31 samples ago, so the pair is as late as it was at
   2x and nothing moves in time, and the host's latency stays as it was told.
   The base-rate history is shifted as at 2x, so going back up has the right
   input to hand; the high-rate ring is refilled from it then (`refill`), so
   the first samples back are not read from a ring left stale or empty. */
struct BendOversampler {
  static constexpr int kPer = 32;
  static constexpr int kLate = kPer - 1;
  int factor = 2, n = 64, at = 0;
  const std::vector<double>* h = nullptr;
  std::array<double, kPer> inX {}, inY {};
  std::array<double, 128> upX {}, upY {};
  double outX = 0, outY = 0;
  void reset(int f, const std::vector<double>& taps) {
    factor = f; n = 32 * f; at = 0; h = &taps;
    inX.fill(0); inY.fill(0); upX.fill(0); upY.fill(0);
  }
  // Its histories emptied, its factor kept: a stage coming back in.
  void clear() { at = 0; inX.fill(0); inY.fill(0); upX.fill(0); upY.fill(0); }
  template <class Op> void step(double x, double y, Op&& op) {
    const auto& c = *h;
    for (int k = kPer - 1; k > 0; k--) { inX[k] = inX[k - 1]; inY[k] = inY[k - 1]; }
    inX[0] = x; inY[0] = y;
    for (int p = 0; p < factor; p++) {
      double ux = 0, uy = 0;
      for (int k = 0; k < kPer; k++) {
        const double tap = c[static_cast<std::size_t>(p + k * factor)];
        ux += tap * inX[k]; uy += tap * inY[k];
      }
      double ox = ux * factor, oy = uy * factor;
      op(ox, oy);
      upX[at] = ox; upY[at] = oy;
      at = at + 1 == n ? 0 : at + 1;
    }
    double dx = 0, dy = 0;
    int j = at;
    for (int k = 0; k < n; k++) {
      j = j == 0 ? n - 1 : j - 1;
      dx += c[static_cast<std::size_t>(k)] * upX[j]; dy += c[static_cast<std::size_t>(k)] * upY[j];
    }
    outX = dx; outY = dy;
  }
  template <class Op> void stepLate(double x, double y, Op&& op) {
    for (int k = kPer - 1; k > 0; k--) { inX[k] = inX[k - 1]; inY[k] = inY[k - 1]; }
    inX[0] = x; inY[0] = y;
    double ox = inX[kLate], oy = inY[kLate];
    op(ox, oy);
    outX = ox; outY = oy;
  }
  /* Back up from `stepLate`: the high-rate ring written as the base-rate
     history would have written it - each base sample bent and held for the
     factor's steps, the newest last, at the half of the latency the
     upsampler accounts for - so the downsampler reads the right signal, a
     little duller, rather than silence. Once, at the change. */
  template <class Op> void refill(Op&& op) {
    at = 0;
    const int base = n / factor;
    for (int q = 0; q < base; q++) {
      const int k = std::min(kPer - 1, base - 1 - q + kLate / 2);
      double ox = inX[k], oy = inY[k];
      op(ox, oy);
      for (int p = 0; p < factor; p++) { upX[at] = ox; upY[at] = oy; at = at + 1 == n ? 0 : at + 1; }
    }
  }
};

}  // namespace scope
