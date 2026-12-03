// What the string costs a layer a picture frame: the prototype's ring (48 substeps over 256 masses),
// the modal string's step alone (its 64 harmonics, the coefficients made once for a still knob), the
// same with the coefficients made every frame (a knob under a hand or the morph), and, for scale,
// scanTables, which every scanned frame already runs.  g++ -O2 -std=c++17 -I.. -I../../../../../core/include cost.cpp
#include <chrono>
#include <cstdio>
#include "sstring.h"
#include "scope/scan.h"
using namespace sstring;
using Clock = std::chrono::steady_clock;
template <class F> double ns(F&& f, int reps) {
  const auto t = Clock::now();
  for (int i = 0; i < reps; i++) f(i);
  return std::chrono::duration<double, std::nano>(Clock::now() - t).count() / reps;
}
int main() {
  std::array<double, N> pts {};
  for (std::size_t i = 0; i < N; i++) pts[i] = 1 + 0.5 * std::cos(kTau * i / N) + 0.2 * std::cos(3 * kTau * i / N + 1);
  volatile double sink = 0;
  const int R = 20000;
  const double ring_ns = ns([&](int i) { pts[i % N] += 1e-9; sink = sink + ring(0, pts, 1000.0 / 60, 1.0)[5]; }, R);
  // The modal step alone, as the build would run it inside scanTables, which already has the harmonics.
  std::array<double, K + 1> pa {}, pb {}, xa {}, xb {}, va {}, vb {};
  std::array<Coeffs, K + 1> co {};
  const auto make = [&](double S) {
    const double w = kTau * 10 * std::pow(0.1, S), a = 0.7 * std::pow(0.12, S) * w, dt = 1.0 / 60;
    const double kc = 16 * std::pow(0.25, S), T = 1 / (kc * kc);
    for (std::size_t h = 1; h <= K; h++) {
      const double kk = (N / kTau) * (N / kTau) * (2 - 2 * std::cos(kTau * h / N));
      Coeffs& c = co[h];
      c.W2 = w * w * (1 + T * kk); c.a = a; c.wd = std::sqrt(c.W2 - a * a);
      c.e = std::exp(-a * dt); c.c = std::cos(c.wd * dt); c.s = std::sin(c.wd * dt); c.gain = 1 / (1 + T * kk);
    }
  };
  for (std::size_t h = 1; h <= K; h++) { pa[h] = 1.0 / h; pb[h] = 0.5 / h; }
  const auto step = [&]() {
    for (std::size_t h = 1; h <= K; h++) {
      const Coeffs& c = co[h];
      const auto one = [&](double p, double& x, double& v) {
        const double y0 = x - p * c.gain, v0 = v;
        x = p * c.gain + c.e * (y0 * c.c + (v0 + c.a * y0) / c.wd * c.s);
        v = c.e * (v0 * c.c - (c.W2 * y0 + c.a * v0) / c.wd * c.s);
      };
      one(pa[h], xa[h], va[h]); one(pb[h], xb[h], vb[h]);
    }
    sink = sink + xa[3];
  };
  make(1.0);
  const double modal_ns = ns([&](int i) { pa[1 + i % K] += 1e-9; step(); }, R * 10);
  const double modal_make_ns = ns([&](int i) { make(0.5 + 1e-6 * (i % 100)); step(); }, R);
  scope::CycleTables t = scope::scanTableSet();
  const double tables_ns = ns([&](int i) { pts[i % N] += 1e-9; scope::scanTables(pts, t); sink = sink + t.levels[0][3]; }, R / 10);
  std::printf("a layer a frame: ring %.0f ns, modal step %.0f ns, modal with its coefficients made %.0f ns, scanTables %.0f ns\n",
              ring_ns, modal_ns, modal_make_ns, tables_ns);
  std::printf("at 60 frames a second and two layers, of one core's second: ring %.3f%%, modal %.4f%%, modal remade %.3f%%, scanTables %.3f%%\n",
              ring_ns * 120 / 1e7, modal_ns * 120 / 1e7, modal_make_ns * 120 / 1e7, tables_ns * 120 / 1e7);
}
