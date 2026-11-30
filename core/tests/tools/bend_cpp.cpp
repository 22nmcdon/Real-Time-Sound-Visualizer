// The Plane's bend as a stage (scope/bend.h, 30 Nov) held to the arithmetic
// it replaced: a literal copy of Plane::op as it stood at testing 628ff6d,
// below, against bendPoint at Soft nought, over random points of every size
// and every setting of the stages.
//
//   bend_cpp N SOFT     N points a setting, through both; SOFT is what the
//                       new bend is given (nought is the claim; anything else
//                       is the null, and must differ)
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

int main(int argc, char** argv) {
  if (argc < 3) { std::fprintf(stderr, "bend_cpp N SOFT\n"); return 2; }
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
