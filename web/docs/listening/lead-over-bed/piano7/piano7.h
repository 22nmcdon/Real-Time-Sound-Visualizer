// Round 7 of the lead-over-bed study's piano (7 Dec): the bass. Study-only; nothing under core/ includes it.
#pragma once
#include "../piano6/piano6.h"

namespace piano7 {

using piano::kPi;

// Board regions (round 7, change 2). Every key used to drive all 256 board modes alike, one point for the whole
// keyboard. A grand's strings cross two bridges - the bass bridge (here A0 to F#2) near the board's edge, the long
// bridge for the rest - and each key presses its bridge at its own place, where each mode has its own amplitude
// and sign. Here six drive points, two along the bass bridge and four along the long bridge, and each key between
// its two nearest; each mode takes each point with the weight cos(2 pi (s_k u + phi_k)), its spatial rate s_k
// rising with the square root of its frequency (a plate's modes get finer as they rise), a mode's phase drawn per
// bridge. Each point's weights carry unit mean power, so the board's level stays the base's on average.
struct Regions {
  static constexpr int kPoints = 6;
  std::vector<double> c[kPoints];   // per point, a weight per mode
  explicit Regions(const piano4::Board4& bd) {
    uint32_t h = 0x7f4a7c15u;
    auto u01 = [&]() { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h & 0xffffff) / 16777215.0; };
    const double pos[kPoints] = { 0.2, 0.8, 0.1, 0.37, 0.63, 0.9 };   // along each bridge, 0 to 1
    std::vector<double> sk, phB, phL;
    for (double f : bd.m.f) { sk.push_back(0.6 * std::sqrt(f / 100.0)); phB.push_back(u01()); phL.push_back(u01()); }
    for (int p = 0; p < kPoints; p++) {
      for (std::size_t i = 0; i < bd.m.size(); i++)
        c[p].push_back(std::sqrt(2.0) * std::cos(2 * kPi * (sk[i] * pos[p] + (p < 2 ? phB[i] : phL[i]))));
    }
  }
  // Where key k drives: its two nearest points and the share of the second.
  static void place(int k, int& a, int& b, double& t) {
    if (k <= 42) { const double u = std::clamp((k - 21) / 21.0, 0.0, 1.0) * 1.2 - 0.1; a = 0; b = 1; t = std::clamp((u - 0.2) / 0.6, 0.0, 1.0); return; }
    const double u = (k - 43) / 65.0, at[] = { 0.1, 0.37, 0.63, 0.9 };
    int j = 0; while (j < 2 && u > at[j + 1]) j++;
    a = 2 + j; b = 3 + j; t = std::clamp((u - at[j]) / (at[j + 1] - at[j]), 0.0, 1.0);
  }
};

// The board stepped with a drive point per region (Board4's arithmetic, but each mode its own input).
inline void stepRegions(piano4::Board4& bd, const Regions& rg, const double* x, double& L, double& R) {
  auto& m = bd.m; double a = 0, b = 0;
  for (std::size_t i = 0; i < m.size(); i++) {
    double in = 1e-18;
    for (int p = 0; p < Regions::kPoints; p++) in += rg.c[p][i] * x[p];
    const double zr = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + in, zi = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
    m.zr[i] = zr; m.zi[i] = zi; a += bd.gm[i] * zi; b += bd.gs[i] * zi;
  }
  L = bd.scale * a + bd.sScale * b; R = bd.scale * a - bd.sScale * b;
}

// Duplex and aliquot lengths (round 7, change 4): the strings' lengths behind the bridges, which no damper holds.
// Under C3 a rear length is a tenth or so of the speaking length and untuned (two resonators a key, at 9.5 and 11
// times its fundamental); from C3 up the duplex scale is tuned, to two and three octaves and a fifth over
// (resonators at 4 and 6 times). Each rings about 1.5 s, driven by the board, input scaled by 1 - r as the pedal's
// bank is, heard in the mid. Undamped, so always open. About 140 resonators for the instrument.
struct Duplex {
  piano4::Modes m; std::vector<double> norm; double gain = 1;
  explicit Duplex(double fs) {
    for (int k = 21; k <= 100; k++) {
      const double f0 = piano::hzOf(k);
      const double r1 = k < 48 ? 9.5 : 4.0, r2 = k < 48 ? 11.0 : 6.0;
      for (double r : { r1, r2 }) { const double f = f0 * r; if (f < 0.42 * fs && f < 9000) m.add(f, 6.91 / 1.5, fs); }
    }
    for (std::size_t i = 0; i < m.size(); i++) norm.push_back(1 - std::sqrt(m.pr[i] * m.pr[i] + m.pi[i] * m.pi[i]));
  }
  double step(double x) {
    x += 1e-18; double y = 0;
    for (std::size_t i = 0; i < m.size(); i++) {
      const double a = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + norm[i] * x, b = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
      m.zr[i] = a; m.zi[i] = b; y += b;
    }
    return gain * y;
  }
};

// The instrument's own early reflections (round 7, change 5): the lid (1.6 ms, -10 dB, its top dulled), the rim
// (2.9 ms, -15 dB) and the floor (4.7 ms, -12 dB, low-passed at 3 kHz), each a delayed copy of the mid. At -5, -9 and
// -7 dB, first tried, their comb notched the mid (the lid's 1.6 ms at 312 Hz, 937, ...) until the side stood 1.8 dB
// under it in one band; at these the phrase's worst band is -4.0, against the base's -4.5. The side gets
// three hundredths of the lid's less the floor's - two paths arriving apart, so different at the two ears. A tenth
// put the phrase's side 1.7 dB under the mid in one band, past e1's bound; at three hundredths the measure reads it
// back under the base's own worst band.
struct Reflections {
  std::vector<double> buf; int w = 0, dLid, dRim, dFloor; double lpL = 0, lpF = 0, aL, aF;
  explicit Reflections(double fs) : buf(static_cast<std::size_t>(0.01 * fs) + 2, 0.0) {
    dLid = static_cast<int>(0.0016 * fs); dRim = static_cast<int>(0.0029 * fs); dFloor = static_cast<int>(0.0047 * fs);
    aL = std::exp(-2 * kPi * 6000 / fs); aF = std::exp(-2 * kPi * 3000 / fs);
  }
  double at(int d) const { int r = w - d; if (r < 0) r += static_cast<int>(buf.size()); return buf[static_cast<std::size_t>(r)]; }
  void step(double& M, double& S) {
    buf[static_cast<std::size_t>(w)] = M; if (++w == static_cast<int>(buf.size())) w = 0;
    lpL = (1 - aL) * at(dLid) + aL * lpL; lpF = (1 - aF) * at(dFloor) + aF * lpF;
    const double lid = 0.3 * lpL, rim = 0.18 * at(dRim), floor = 0.25 * lpF;
    M += lid + rim + floor; S += 0.03 * (lid - floor);
  }
};

}  // namespace piano7
