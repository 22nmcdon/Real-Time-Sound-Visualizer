// Open loop, round 2: the string driven by a sound's recorded readings (frames.py), and each frame's
// harmonic magnitudes 1 to 64 written out, normalised to the table's peak as scanTables leaves it, so
// openmod.py can take their modulation spectrum without the loop.   ./openmod frames.f64 S > out.f64
// The law from the environment (sstring.h). No note is struck, so (b) is as it is while a chord is held.
#include <cstdio>
#include <vector>
#include "sstring.h"
using namespace sstring;
int main(int argc, char** argv) {
  FILE* fp = std::fopen(argv[1], "rb");
  const double S = std::atof(argv[2]);
  std::array<double, N> f {};
  static double cs[K + 1][N], sn[K + 1][N];
  for (std::size_t k = 1; k <= K; k++) for (std::size_t i = 0; i < N; i++) { const double th = kTau * double(k * i % N) / N; cs[k][i] = std::cos(th); sn[k][i] = std::sin(th); }
  while (std::fread(f.data(), sizeof(double), N, fp) == N) {
    bool flat = true; for (double v : f) flat = flat && v == 0;
    const auto& o = (S > 0 && !flat) ? modal(0, f, 1000.0 / 60, S) : f;
    double a[K + 1], b[K + 1], m[K];
    for (std::size_t k = 1; k <= K; k++) { a[k] = b[k] = 0; for (std::size_t i = 0; i < N; i++) { a[k] += o[i] * cs[k][i]; b[k] += o[i] * sn[k][i]; } a[k] *= 2.0 / N; b[k] *= 2.0 / N; }
    double peak = 0;
    for (std::size_t i = 0; i < N; i++) { double v = 0; for (std::size_t k = 1; k <= K; k++) v += a[k] * cs[k][i] + b[k] * sn[k][i]; peak = std::fmax(peak, std::fabs(v)); }
    for (std::size_t k = 1; k <= K; k++) m[k - 1] = peak > 0 ? std::sqrt(a[k] * a[k] + b[k] * b[k]) / peak : 0;
    std::fwrite(m, sizeof(double), K, stdout);
  }
  std::fclose(fp);
}
