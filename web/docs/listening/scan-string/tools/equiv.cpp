// The modal string against the prototype's ring, open loop: the same readings
// handed to both, frame by frame, and the harmonics each leaves compared. The
// ring's modes above 64 never reach a table, so the two should differ only by
// the ring's Euler substeps.  g++ -O2 -std=c++17 -I.. equiv.cpp
#include <cstdio>
#include <random>
#include "sstring.h"
using namespace sstring;
int main(int argc, char** argv) {
  const double S = argc > 1 ? std::atof(argv[1]) : 1;
  std::mt19937 rng(7);
  std::normal_distribution<double> g(0, 1);
  std::array<double, N> target {}, reading {};
  double worst = 0, sumd = 0, sump = 0;
  for (int f = 0; f < 60 * 12; f++) {
    if (f % 30 == 0) {  // a new figure every half second: a few harmonics falling as 1/k
      std::array<double, 9> amp {}, ph {};
      for (int h = 1; h <= 8; h++) { amp[h] = g(rng) / h; ph[h] = g(rng); }
      for (std::size_t i = 0; i < N; i++) {
        double v = 1;
        for (int h = 1; h <= 8; h++) v += amp[h] * std::cos(kTau * h * i / N + ph[h]);
        target[i] = v;
      }
    }
    for (std::size_t i = 0; i < N; i++) reading[i] = target[i] + 0.02 * g(rng);
    const auto& r = ring(0, reading, 1000.0 / 60, S);
    const auto& m = modal(0, reading, 1000.0 / 60, S);
    // Only what a table keeps: harmonics 1 to 64, compared as complex amplitudes.
    double d = 0, p = 0;
    for (std::size_t h = 1; h <= K; h++) {
      double ar = 0, br = 0, am = 0, bm = 0;
      for (std::size_t i = 0; i < N; i++) {
        const double th = kTau * double(h * i % N) / N;
        ar += r[i] * std::cos(th); br += r[i] * std::sin(th); am += m[i] * std::cos(th); bm += m[i] * std::sin(th);
      }
      d += (ar - am) * (ar - am) + (br - bm) * (br - bm); p += ar * ar + br * br;
    }
    sumd += d; sump += p;
    if (p > 0) worst = std::fmax(worst, d / p);
  }
  std::printf("S %.2f  modal against ring: %.1f dB over the run, worst frame %.1f dB\n", S, 10 * std::log10(sumd / sump), 10 * std::log10(worst));
}
