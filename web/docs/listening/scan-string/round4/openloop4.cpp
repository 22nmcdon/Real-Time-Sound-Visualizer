// Open loop, as round 1's tools/openloop.cpp, through the core's own string and scanTables: a sound's own
// recorded readings (256 points a frame, float64) handed to the string at each String in turn, the same
// readings at every step, so the loop's wander is out of it. For each String after the first, how far the
// tables it leaves move from the step before's, in dB of their power (the richest level, as played).
//   ./openloop4 frames.f64 PACE S0 S1 ...      (fractions; the law from the environment, build4.py)
#include <cstdio>
#include <vector>
#include "scope/scan.h"
using namespace scope;
static std::vector<std::vector<double>> run(const std::vector<std::array<double, kScanPoints>>& frames, double S, double pace) {
  ScanString string;
  CycleTables t = scanTableSet();
  std::vector<std::vector<double>> out;
  for (const auto& f : frames) {
    const ScanStringIn in { &string, S, pace, 1.0 / 60, 0 };
    if (scanTables(f, t, in)) out.push_back(t.levels[0]);
    else out.push_back(out.empty() ? std::vector<double>(kScanTable, 0.0) : out.back());
  }
  return out;
}
int main(int argc, char** argv) {
  FILE* fp = std::fopen(argv[1], "rb");
  std::vector<std::array<double, kScanPoints>> frames;
  std::array<double, kScanPoints> f {};
  while (std::fread(f.data(), sizeof(double), kScanPoints, fp) == kScanPoints) frames.push_back(f);
  std::fclose(fp);
  const double pace = std::atof(argv[2]);
  std::vector<std::vector<double>> prev;
  for (int a = 3; a < argc; a++) {
    const double S = std::atof(argv[a]);
    auto cur = run(frames, S, pace);
    if (!prev.empty()) {
      double d = 0, p = 0;
      for (std::size_t t = 0; t < cur.size(); t++)
        for (std::size_t j = 0; j < cur[t].size(); j++) { d += (cur[t][j] - prev[t][j]) * (cur[t][j] - prev[t][j]); p += cur[t][j] * cur[t][j]; }
      std::printf("%.4f %.2f %.6f\n", S, 10 * std::log10(d / p), std::sqrt(d / p));
    }
    prev = cur;
  }
}
