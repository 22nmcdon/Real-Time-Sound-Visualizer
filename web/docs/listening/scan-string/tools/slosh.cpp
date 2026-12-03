// Harmonics slosh faster than the fundamental: the reading jumps from one figure to another and is
// held; each harmonic of what the string leaves rings about its new rest, and its ringing frequency is
// read off the string's output by the time between its crossings of that rest. With its null: the
// neighbours' springs taken out (SS_T1 tiny), every harmonic rings at the pull's one frequency.
//   g++ -O2 -std=c++17 -I.. slosh.cpp && SS_S=1 SS_F0=60 SS_TK=64 ./a.out
#include <cstdio>
#include "sstring.h"
using namespace sstring;
int main() {
  std::array<double, N> a {}, b {};
  for (std::size_t i = 0; i < N; i++) {
    double va = 1, vb = 1;
    for (int h = 1; h <= 8; h++) { va += 0.3 / h * std::cos(kTau * h * i / N); vb += 0.3 / h * std::cos(kTau * h * i / N + 2.0); }
    a[i] = va; b[i] = vb;
  }
  const double dt = 1000.0 / 60;
  for (int f = 0; f < 120; f++) modal(0, a, dt, config().S);  // at rest on the first
  std::array<std::array<double, 9>, 600> track {};
  for (int f = 0; f < 600; f++) {
    const auto& o = modal(0, b, dt, config().S);
    for (int h = 1; h <= 8; h++) {
      double c = 0;
      for (std::size_t i = 0; i < N; i++) c += (o[i] - 1) * std::cos(kTau * h * i / N);
      track[f][h] = 2 * c / N;
    }
  }
  std::printf("S %.2f:", config().S);
  for (int h = 1; h <= 8; h++) {
    const double rest = track[599][h];
    int first = -1, last = -1, n = 0;
    for (int f = 1; f < 600; f++)
      if ((track[f - 1][h] - rest) * (track[f][h] - rest) < 0) { if (first < 0) first = f; last = f; n++; }
    const double hz = n > 1 ? (n - 1) / 2.0 / ((last - first) / 60.0) : 0;
    std::printf("  h%d %.2f Hz", h, hz);
  }
  std::printf("\n");
}
