// Open loop: the string driven by a sound's own recorded readings (the stock instrument's tables, every
// frame, resampled to Scan's 256 points), the same readings at every step of the knob, so the loop's
// own wandering is out of it. For each step, how far the tables it leaves move from the step before's,
// in dB of their power: a table normalised to its peak, as scanTables leaves it, compared harmonic by
// harmonic, 1 to 64.   ./openloop frames.f64 S0 S1 ...   (the law from the environment, sstring.h)
#include <cstdio>
#include <vector>
#include "sstring.h"
using namespace sstring;
static std::vector<std::array<double, 2 * K + 2>> run(const std::vector<std::array<double, N>>& frames, double S) {
  modals()[0] = ModalState();
  std::vector<std::array<double, 2 * K + 2>> out;
  for (const auto& f : frames) {
    const auto& o = S > 0 ? modal(0, f, 1000.0 / 60, S) : f;
    // Its harmonics, then normalised by the peak of their sum, as scanTables does.
    std::array<double, 2 * K + 2> h {};
    for (std::size_t k = 1; k <= K; k++) {
      double a = 0, b = 0;
      for (std::size_t i = 0; i < N; i++) { const double th = kTau * double(k * i % N) / N; a += o[i] * std::cos(th); b += o[i] * std::sin(th); }
      h[2 * k] = 2 * a / N; h[2 * k + 1] = 2 * b / N;
    }
    double peak = 0;
    for (std::size_t i = 0; i < N; i++) {
      double v = 0;
      for (std::size_t k = 1; k <= K; k++) { const double th = kTau * double(k * i % N) / N; v += h[2 * k] * std::cos(th) + h[2 * k + 1] * std::sin(th); }
      peak = std::fmax(peak, std::fabs(v));
    }
    if (peak > 0) for (auto& x : h) x /= peak;
    out.push_back(h);
  }
  return out;
}
int main(int argc, char** argv) {
  FILE* fp = std::fopen(argv[1], "rb");
  std::vector<std::array<double, N>> frames;
  std::array<double, N> f {};
  while (std::fread(f.data(), sizeof(double), N, fp) == N) frames.push_back(f);
  std::fclose(fp);
  std::vector<std::array<double, 2 * K + 2>> prev;
  for (int a = 2; a < argc; a++) {
    const double S = std::atof(argv[a]);
    auto cur = run(frames, S);
    if (!prev.empty()) {
      double d = 0, p = 0;
      for (std::size_t t = 0; t < cur.size(); t++)
        for (std::size_t j = 2; j < cur[t].size(); j++) { d += (cur[t][j] - prev[t][j]) * (cur[t][j] - prev[t][j]); p += cur[t][j] * cur[t][j]; }
      std::printf("%.4f %.1f %.6f\n", S, 10 * std::log10(d / p), std::sqrt(d / p));
    }
    prev = cur;
  }
}
