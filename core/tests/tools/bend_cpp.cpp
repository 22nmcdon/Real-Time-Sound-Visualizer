// The Plane's bend as a stage (scope/bend.h, 30 Nov) held to the arithmetic
// it replaced: a literal copy of Plane::op as it stood at testing 628ff6d,
// below, against bendPoint at Soft nought, over random points of every size
// and every setting of the stages.
//
//   bend_cpp N SOFT     N points a setting, through both; SOFT is what the
//                       new bend is given (nought is the claim; anything else
//                       is the null, and must differ)
//   bend_cpp refill     the oversampler stepped down to the base rate and back
//                       up (BendOversampler::stepLate, refill), against one
//                       that stayed at 2x: a pair of sines through Mirror, the
//                       largest error over the 64 samples after coming back up,
//                       refilled and with the ring left as it was, and the
//                       signal's peak. One line.
//
// One line: how many settings, how many points in all, and how many points
// came out different in either coordinate by any amount - compared as bits,
// so a difference in the last place counts.
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>

#include "scope/bend.h"
#include "scope/voice.h"

namespace {

// Plane::op before 30 Nov, line for line.
void oldOp(int mirror_, int limit_, double snap_, double radius_, double twist_, double& ox, double& oy) {
  double x = ox, y = oy;
  if (mirror_ & 1) x = std::fabs(x);
  if (mirror_ & 2) y = std::fabs(y);
  if (twist_ != 0) {
    const double a = twist_ * std::sqrt(x * x + y * y), c = std::cos(a), s = std::sin(a);
    const double tx = x * c - y * s;
    y = x * s + y * c; x = tx;
  }
  if (limit_ != 0) {
    const double m = std::sqrt(x * x + y * y);
    if (m > 0) {
      double to;
      if (limit_ == 1) to = radius_ * std::tanh(m / radius_);
      else { const double t = std::fmod(m, 2 * radius_); to = t <= radius_ ? t : 2 * radius_ - t; }
      const double k = to / m; x *= k; y *= k;
    }
  }
  if (snap_ > 0) { x = scope::jsRound(x / snap_) * snap_; y = scope::jsRound(y / snap_) * snap_; }
  ox = x; oy = y;
}

bool same(double a, double b) { std::uint64_t p, q; std::memcpy(&p, &a, 8); std::memcpy(&q, &b, 8); return p == q; }

}  // namespace

// The way back up from the base rate (30 Nov): refilled, the first samples at 2x are the signal a
// little duller; left as it was, they are read from a ring of what was there before the step down.
int refill() {
  const auto taps = scope::lowpassTaps(2);
  scope::BendOversampler kept, moved;
  kept.reset(2, taps); moved.reset(2, taps);
  scope::BendOversampler bare = moved;
  const scope::BendSettings b { 3, 0, 0.4, 0, 0, 0 };
  const auto op = [&b](double& x, double& y) { scope::bendPoint(b, x, y); };
  const auto at = [](int n, double& x, double& y) { x = 0.6 * std::sin(0.031 * n); y = 0.5 * std::sin(0.047 * n + 1); };
  double worst = 0, worstBare = 0, peak = 0;
  for (int n = 0; n < 2000; n++) {
    double x, y; at(n, x, y);
    kept.step(x, y, op);
    const bool late = n >= 600 && n < 1400;
    if (n == 1400) { moved.refill(op); bare.at = 0; }
    if (late) { moved.stepLate(x, y, op); bare.stepLate(x, y, op); }
    else { moved.step(x, y, op); bare.step(x, y, op); }
    peak = std::fmax(peak, std::fabs(kept.outX));
    if (n >= 1400 && n < 1464) {
      worst = std::fmax(worst, std::fmax(std::fabs(moved.outX - kept.outX), std::fabs(moved.outY - kept.outY)));
      worstBare = std::fmax(worstBare, std::fmax(std::fabs(bare.outX - kept.outX), std::fabs(bare.outY - kept.outY)));
    }
  }
  std::printf("refilled %.6g bare %.6g peak %.6g\n", worst, worstBare, peak);
  return 0;
}

int main(int argc, char** argv) {
  if (argc == 2 && std::strcmp(argv[1], "refill") == 0) return refill();
  if (argc < 3) { std::fprintf(stderr, "bend_cpp N SOFT | refill\n"); return 2; }
  const long n = std::strtol(argv[1], nullptr, 10);
  const double soft = std::strtod(argv[2], nullptr);
  std::mt19937_64 rng(30112026);
  std::uniform_real_distribution<double> unit(-1, 1), scale(-3, 1);
  long settings = 0, points = 0, differ = 0;
  for (int mirror = 0; mirror < 4; mirror++)
    for (int limit = 0; limit < 3; limit++)
      for (const double radius : { 0.02, 0.2, 0.4, 1.0 })
        for (const double twist : { 0.0, 1.3, -6.0 })
          for (const double snap : { 0.0, 2 / std::pow(2.0, 6), 2 / std::pow(2.0, 5) }) {
            settings++;
            const scope::BendSettings b { mirror, limit, radius, twist, snap, soft };
            for (long k = 0; k < n; k++) {
              // Points from a thousandth of full scale to ten times it, and the exact centre now and then.
              const double r = k % 97 == 0 ? 0 : std::pow(10.0, scale(rng));
              double x = unit(rng) * r, y = unit(rng) * r;
              double ax = x, ay = y, bx = x, by = y;
              oldOp(mirror, limit, snap, radius, twist, ax, ay);
              scope::bendPoint(b, bx, by);
              points++;
              if (!same(ax, bx) || !same(ay, by)) differ++;
            }
          }
  std::printf("settings %ld points %ld differ %ld\n", settings, points, differ);
  return 0;
}
