// Round 3 of the lead-over-bed study's piano (7 Dec): round 2's Fitted, one change at a time.
// Study-only; nothing under core/ includes it. The voice is round 2's (../piano2/piano2.h), with
// its round-3 options (topT60, unisonWide, hammerF); what is new here is the instrument's shared
// soundboard, which runs once for every voice.
#pragma once
#include "../piano2/piano2.h"

namespace piano3 {

using piano::kPi;

// A dense soundboard: 256 modes, shared by every voice, heard in stereo. Synthesised from laws,
// never from a recording. A plate's modes are about evenly spaced in frequency (its modal density
// is nearly constant), so above 300 Hz the modes are drawn evenly from 300 Hz to 12 kHz; below,
// 32 sparser ones from 45 to 300 Hz, log-spaced and jittered, as a ribbed board's lowest are. Each
// mode's loss factor rises with frequency, 0.015 + 0.02 sqrt(f / 1 kHz) (a few hundredths, the
// range measured on boards), so a low mode rings about a second and one at 8 kHz four
// milliseconds. Each is heard on the left and right with its own weight and sign: the board's
// radiation is different in every direction, which is what spreads one note across a pair of
// microphones. Weights fall as 1 / sqrt(f / 300) with the board's falling mobility.
// Every mode is a complex one-pole, z <- p z + x, read as its imaginary part: two multiplies a
// real input and four for the rotation, the same arithmetic Orbit's modes use in the core.
struct DenseBoard {
  static constexpr int N = 256;
  alignas(32) double pr[N], pi[N], zr[N], zi[N], gl[N], gr[N];
  double floorIn = 1e-18;
  explicit DenseBoard(double fs) {
    uint32_t h = 0x9e3779b9u;
    auto u01 = [&]() { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h & 0xffffff) / 16777215.0; };
    for (int i = 0; i < N; i++) {
      double f;
      if (i < 32) f = 45 * std::pow(300.0 / 45, (i + 0.5) / 32) * (1 + 0.06 * (u01() - 0.5));
      else f = 300 + (12000 - 300) * (i - 32 + u01()) / (N - 32);
      const double eta = 0.015 + 0.02 * std::sqrt(f / 1000), sigma = kPi * f * eta;
      const double r = std::exp(-sigma / fs), w = 2 * kPi * f / fs;
      pr[i] = r * std::cos(w); pi[i] = r * std::sin(w); zr[i] = zi[i] = 0;
      const double g = 1 / std::sqrt(std::max(f, 45.0) / 300);
      gl[i] = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1);
      gr[i] = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1);
    }
  }
  void step(double x, double& L, double& R) {
    x += floorIn;   // round 2's lesson: a board left ringing out falls into the denormals
    double l = 0, r = 0;
    for (int i = 0; i < N; i++) {
      const double a = pr[i] * zr[i] - pi[i] * zi[i] + x, b = pr[i] * zi[i] + pi[i] * zr[i];
      zr[i] = a; zi[i] = b; l += gl[i] * b; r += gr[i] * b;
    }
    L = l; R = r;
  }
};

}  // namespace piano3
