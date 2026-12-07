// Round 9 of the lead-over-bed study's piano (7 Dec): the board rebuilt from the owner's soundboard research
// (research.md). Study-only; nothing under core/ includes it.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <map>
#include <vector>
#include "../piano8/piano8.h"

namespace piano9 {

using piano::kPi;

// A third of an octave, as an index from 1 kHz: where a mode's power is counted when a rebuilt board is held to the
// base board's balance.
inline int thirdOf(double f) { return static_cast<int>(std::lround(3 * std::log2(f / 1000.0))); }

// Each third of an octave's white-noise power through M, the mode weights read through gm.
inline std::map<int, double> bandPower(const piano4::Board4& bd) {
  std::map<int, double> p;
  for (std::size_t i = 0; i < bd.m.size(); i++) p[thirdOf(bd.m.f[i])] += bd.m.whiteGain(i, bd.gm[i]);
  return p;
}

// Hold a rebuilt board to the base's power in every third of an octave, so that a change is in the board's structure -
// its damping, its spacing, which key drives which mode - and not in its tonal balance. A band the base had and the new
// board has no mode in (above 10 kHz, where the new allocation stops) is lost; the dry string carries that region.
inline void matchBands(piano4::Board4& bd, const std::map<int, double>& want) {
  const auto have = bandPower(bd);
  for (std::size_t i = 0; i < bd.m.size(); i++) {
    const int b = thirdOf(bd.m.f[i]);
    const auto w = want.find(b), h = have.find(b);
    if (w == want.end() || h == have.end() || h->second <= 0) continue;
    const double g = std::sqrt(w->second / h->second);
    bd.gl[i] *= g; bd.gr[i] *= g; bd.gm[i] *= g; bd.gs[i] *= g;
  }
}

// Change 1: the loss factor flat at 2 per cent, each mode's drawn from 1 to 3 (Ege, Boutillon and Rebillat's measured
// spread), where DenseBoard's rose from 2.1 per cent at 100 Hz to 3.5 at 1 kHz and 5.5 at 4 kHz.
inline double etaFlat(uint32_t& h) {
  h ^= h << 13; h ^= h >> 17; h ^= h << 5;
  return 0.02 + 0.01 * (2 * ((h & 0xffffff) / 16777215.0) - 1);
}
inline double etaOld(double f) { return 0.015 + 0.02 * std::sqrt(f / 1000); }

// Change 2: the research's allocation. 25 modes from 60 Hz (a concert grand's first, assembled: Conklin) to 400 Hz at
// a constant density, a plate's; 161 from 400 Hz to 10 kHz log-uniform, a modal overlap of one at a loss of 2 per cent
// (ln 25 / 0.02); and the remaining 70 log-uniform in the knock's band, 1 to 4 kHz. Each frequency jittered within its
// slot, so no spacing repeats.
inline std::vector<double> allocation() {
  std::vector<double> f; uint32_t h = 0x6a09e667u;
  auto u01 = [&]() { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h & 0xffffff) / 16777215.0; };
  for (int i = 0; i < 25; i++) f.push_back(60 + (400.0 - 60) * (i + 0.15 + 0.7 * u01()) / 25);
  for (int i = 0; i < 161; i++) f.push_back(400 * std::exp(std::log(25.0) * (i + 0.15 + 0.7 * u01()) / 161));
  for (int i = 0; i < 70; i++) f.push_back(1000 * std::exp(std::log(4.0) * (i + 0.15 + 0.7 * u01()) / 70));
  std::sort(f.begin(), f.end());
  return f;
}

// Rebuild the base's board with changes 1 and 2 as asked, then hold it to the base's band powers. The output weights
// are drawn as DenseBoard drew them (a magnitude falling as 1 / sqrt(f / 300), a random sign each side), the radiation
// and S made as Board4 makes them, so only the damping and the spacing differ from the base's construction.
inline void rebuild(piano4::Board4& bd, bool flat, bool alloc, double fs) {
  if (!flat && !alloc) return;
  const auto want = bandPower(bd);
  const double scale = bd.scale, sScale = bd.sScale;
  std::vector<double> fr = alloc ? allocation() : bd.m.f;
  std::vector<double> gl0 = bd.gl, gr0 = bd.gr, gm0 = bd.gm;
  bd.m = piano4::Modes(); bd.gl.clear(); bd.gr.clear(); bd.gm.clear(); bd.gs.clear();
  uint32_t he = 0x3c6ef372u, hw = 0xbb67ae85u;
  auto u01 = [&]() { hw ^= hw << 13; hw ^= hw >> 17; hw ^= hw << 5; return (hw & 0xffffff) / 16777215.0; };
  for (std::size_t i = 0; i < fr.size(); i++) {
    const double f = fr[i], eta = flat ? etaFlat(he) : etaOld(f);
    bd.m.add(f, kPi * f * eta, fs);
    if (alloc) {
      const double g = 1 / std::sqrt(std::max(f, 45.0) / 300), s = std::sqrt(piano4::Board4::sigmaRad(f));
      const double gl = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1), gr = g * (0.5 + 0.5 * u01()) * (u01() < 0.5 ? -1 : 1);
      bd.gl.push_back(gl * s); bd.gr.push_back(gr * s); bd.gm.push_back(gl * s);
    } else { bd.gl.push_back(gl0[i]); bd.gr.push_back(gr0[i]); bd.gm.push_back(gm0[i]); }
  }
  uint32_t hs = 0x2545f491u; double sum = 0, cnt = 0;
  for (std::size_t i = 0; i < bd.m.size(); i++) {
    hs ^= hs << 13; hs ^= hs >> 17; hs ^= hs << 5;
    const double ramp = std::clamp((bd.m.f[i] - 150) / 250, 0.0, 1.0);
    bd.gs.push_back(ramp * std::fabs(bd.gm[i]) * ((hs & 1) ? 1 : -1)); sum += bd.gs.back(); if (ramp > 0) cnt++;
  }
  for (std::size_t i = 0; i < bd.m.size(); i++) if (bd.gs[i] != 0) bd.gs[i] -= sum / cnt;
  matchBands(bd, want);
  bd.scale = scale; bd.sScale = sScale;
}

// Change 3: each key's drive, a row of the plate model's table (plate9.py), taken through rank K: the voices into K
// buses by U, the buses into the modes by B = (Sigma V^T)^T. The table is written for the board of changes 1 and 2,
// mode for mode.
struct PlateDrive {
  int K = 0; const double* U = nullptr; const double* B = nullptr;   // U: 88 x K, B: 256 x K
  std::vector<double> bus;
  void set(int k, const double* u, const double* b) { K = k; U = u; B = b; bus.assign(static_cast<std::size_t>(k), 0.0); }
  void add(int key, double x) {
    const double* r = U + static_cast<std::size_t>(key - 21) * K;
    for (int k = 0; k < K; k++) bus[static_cast<std::size_t>(k)] += r[k] * x;
  }
  void step(piano4::Board4& bd, double& L, double& R) {
    auto& m = bd.m; double a = 0, b = 0;
    for (std::size_t i = 0; i < m.size(); i++) {
      const double* r = B + i * static_cast<std::size_t>(K);
      double in = 1e-18;
      for (int k = 0; k < K; k++) in += r[k] * bus[static_cast<std::size_t>(k)];
      const double zr = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + in, zi = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
      m.zr[i] = zr; m.zi[i] = zi; a += bd.gm[i] * zi; b += bd.gs[i] * zi;
    }
    L = bd.scale * a + bd.sScale * b; R = bd.scale * a - bd.sScale * b;
    std::fill(bus.begin(), bus.end(), 0.0);
  }
};

}  // namespace piano9
