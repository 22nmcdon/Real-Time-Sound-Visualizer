// Round 8 of the lead-over-bed study's piano (7 Dec): the board regions balanced. Study-only; nothing under core/ includes it.
#pragma once
#include "../piano7/piano7.h"

namespace piano8 {

// Round 7's regions gave each mode at each drive point a weight sqrt2 cos(2 pi (s u + phi)): anywhere from nought to
// 1.41, at random. Where modes are dense (the treble) that averages out across a third of an octave; where they are
// sparse (the bass) a key's band hangs on two or three modes, so one point can all but miss the board's modes near C3's
// fundamental and another find them at full size - C3's fundamental stood 15 dB over its strongest partial. Balanced:
//  - each mode keeps only its sign at each point (+1 or -1, the side of its nodal line the point is on), so every key
//    drives every mode at the base's strength and the regions change only which modes push together and which against;
//  - under 300 Hz every point drives as the base's one point does, all +1. Signs alone still swung a bass key's
//    fundamental against its partials by up to 17 dB (D#1), since there a few modes overlap and their signs decide
//    whether they add or cancel between their peaks; the board's lowest modes are also the longest waves, the least
//    changed from one point to the next. With it the bass's fundamentals stay within a few dB of the base's (RMS 5.8
//    dB key to key, A0 to B4, against 7.4 for signs alone and 8.0 for round 7's regions);
//  - a key takes its nearest point whole, since a blend of two points of opposite sign is a node, a mode lost again.
struct BalancedRegions : piano7::Regions {
  explicit BalancedRegions(const piano4::Board4& bd, double lowSame = 300) : piano7::Regions(bd) {
    for (auto& w : c) for (std::size_t i = 0; i < w.size(); i++) w[i] = bd.m.f[i] < lowSame ? 1.0 : w[i] < 0 ? -1.0 : 1.0;
  }
  static void place(int k, int& a, int& b, double& t) { piano7::Regions::place(k, a, b, t); t = t < 0.5 ? 0.0 : 1.0; }
};

// Round 7's regions with another phase draw (the seed), to see whether C3's bump is the draw's or the regions'.
struct SeededRegions : piano7::Regions {
  SeededRegions(const piano4::Board4& bd, uint32_t seed) : piano7::Regions(bd) {
    uint32_t h = seed;
    auto u01 = [&]() { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h & 0xffffff) / 16777215.0; };
    const double pos[kPoints] = { 0.2, 0.8, 0.1, 0.37, 0.63, 0.9 };
    std::vector<double> sk, phB, phL;
    for (double f : bd.m.f) { sk.push_back(0.6 * std::sqrt(f / 100.0)); phB.push_back(u01()); phL.push_back(u01()); }
    for (int p = 0; p < kPoints; p++)
      for (std::size_t i = 0; i < bd.m.size(); i++)
        c[p][i] = std::sqrt(2.0) * std::cos(2 * piano::kPi * (sk[i] * pos[p] + (p < 2 ? phB[i] : phL[i])));
  }
};

// The board with its modes made denser above 300 Hz (the study's "What sits behind the top notes", a question only).
// DenseBoard spaces its modes about 52 Hz apart above 300 Hz, where their bandwidth eta f is 15 to 35 Hz at 500 Hz to
// 1 kHz: a modal overlap under one, separate resonances. Here the 32 modes under 300 Hz are kept as drawn, and the 224
// above are drawn again `density` times as many, with the same loss law and the same weight law over sqrt(density),
// so the board's white-noise power above 300 Hz is the same; then Board4's radiation, S and levels, as Board4 does them.
inline void densify(piano4::Board4& bd, int density, double fs) {
  if (density <= 1) return;
  piano4::Board4 old = bd;
  bd.m = piano4::Modes(); bd.gl.clear(); bd.gr.clear(); bd.gm.clear(); bd.gs.clear();
  uint32_t h = 0x51ed2701u;
  auto u01 = [&]() { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h & 0xffffff) / 16777215.0; };
  auto addMode = [&](double f, double gl, double gr) {
    const double eta = 0.015 + 0.02 * std::sqrt(f / 1000);
    bd.m.add(f, piano::kPi * f * eta, fs);
    const double s = bd.radiation ? std::sqrt(piano4::Board4::sigmaRad(f)) : 1.0;
    bd.gl.push_back(gl * s); bd.gr.push_back(gr * s); bd.gm.push_back(gl * s);
  };
  for (std::size_t i = 0; i < old.m.size(); i++) if (old.m.f[i] < 300) {
    bd.m.pr.push_back(old.m.pr[i]); bd.m.pi.push_back(old.m.pi[i]); bd.m.zr.push_back(0); bd.m.zi.push_back(0); bd.m.f.push_back(old.m.f[i]);
    bd.gl.push_back(old.gl[i]); bd.gr.push_back(old.gr[i]); bd.gm.push_back(old.gm[i]);
  }
  const int n = 224 * density;
  for (int i = 0; i < n; i++) {
    const double f = 300 + (12000 - 300) * (i + u01()) / n, g = 1 / std::sqrt(f / 300) / std::sqrt(static_cast<double>(density));
    const double gl = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1), gr = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1);
    addMode(f, gl, gr);
  }
  uint32_t hs = 0x2545f491u; double sum = 0, cnt = 0;
  for (std::size_t i = 0; i < bd.m.size(); i++) {
    hs ^= hs << 13; hs ^= hs >> 17; hs ^= hs << 5;
    const double ramp = std::clamp((bd.m.f[i] - 150) / 250, 0.0, 1.0);
    bd.gs.push_back(ramp * std::fabs(bd.gm[i]) * ((hs & 1) ? 1 : -1)); sum += bd.gs.back(); if (ramp > 0) cnt++;
  }
  for (std::size_t i = 0; i < bd.m.size(); i++) if (bd.gs[i] != 0) bd.gs[i] -= sum / cnt;
  double eM = 0, eS = 0;
  for (std::size_t i = 0; i < bd.m.size(); i++) { eM += bd.m.whiteGain(i, bd.gm[i]); eS += bd.m.whiteGain(i, bd.gs[i]); }
  bd.scale = 1 / std::sqrt(eM); bd.sScale = piano4::Board4::kSide * 0.5 * std::sqrt(eM / eS) * bd.scale;
}

}  // namespace piano8
