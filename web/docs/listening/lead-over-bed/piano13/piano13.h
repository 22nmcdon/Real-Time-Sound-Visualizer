// Round 13 of the piano (web/docs/lead-over-bed.md, "Round 13 of the piano"): a study, not the core.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "piano.h"
#include "piano4.h"
#include "piano9.h"

namespace piano13 {
using piano::kPi;
// 2. The board's drive weights evened along the bridge over 1.1 kHz (research-brightness.md, Part B): each key drives each mode
//    through round 9's plate table at rank 24, exact at the bridge points, so over the ribs' 1.1 kHz a key at a mode's node drives it
//    20 to 40 dB less than its neighbour, where a real board's bridge averages the drive over its length. Each mode's input is
//    crossfaded, at constant power, from the keys' own drive to the mode's mean drive (its RMS weight over the keys, the same for
//    every key) times the sum of what all the keys put in: a nought at 1.1 kHz to one at 3 kHz, linear in log frequency. Two
//    multiplies a mode a sample and one bus.
struct SmoothDrive {
  piano9::PlateDrive* plate = nullptr; std::vector<double> a, m; double sumX = 0;
  void make(piano9::PlateDrive& p, const piano4::Board4& bd, double lo = 1100, double hi = 3000, bool band = false) {
    plate = &p; const std::size_t n = bd.m.size(); a.assign(n, 0.0); m.assign(n, 0.0);
    for (std::size_t i = 0; i < n; i++) {
      const double f = bd.m.f[i]; a[i] = std::clamp(std::log(f / lo) / std::log(hi / lo), 0.0, 1.0);
      double e = 0; for (int key = 21; key <= 108; key++) { double w = 0; for (int k = 0; k < p.K; k++) w += p.U[(key - 21) * p.K + k] * p.B[i * p.K + k]; e += w * w; }
      m[i] = std::sqrt(e / 88.0);
    }
    if (band) {   // the mean-value drive: each mode's mean weight smoothed over the modes within a third of an octave (its RMS)
      std::vector<double> sm(n, 0.0);
      for (std::size_t i = 0; i < n; i++) { double e = 0; int c = 0; for (std::size_t j = 0; j < n; j++) if (std::fabs(std::log2(bd.m.f[j] / bd.m.f[i])) < 1.0 / 6) { e += m[j] * m[j]; c++; } sm[i] = std::sqrt(e / std::max(1, c)); }
      m = sm;
    }
  }
  void add(int key, double x) { plate->add(key, x); sumX += x; }
  void step(piano4::Board4& bd, double& L, double& R) {
    auto& md = bd.m; auto& pl = *plate; double A = 0, B = 0;
    for (std::size_t i = 0; i < md.size(); i++) {
      const double* r = pl.B + i * static_cast<std::size_t>(pl.K);
      double in = 0; for (int k = 0; k < pl.K; k++) in += r[k] * pl.bus[static_cast<std::size_t>(k)];
      in = 1e-18 + std::sqrt(1 - a[i]) * in + std::sqrt(a[i]) * m[i] * sumX;
      const double zr = md.pr[i] * md.zr[i] - md.pi[i] * md.zi[i] + in, zi = md.pr[i] * md.zi[i] + md.pi[i] * md.zr[i];
      md.zr[i] = zr; md.zi[i] = zi; A += bd.gm[i] * zi; B += bd.gs[i] * zi;
    }
    L = bd.scale * A + bd.sScale * B; R = bd.scale * A - bd.sScale * B;
    std::fill(pl.bus.begin(), pl.bus.end(), 0.0); sumX = 0;
  }
};

// 3. The piano's near-field room (research-room.md): per listening point, the floor as three smeared sub-taps fed by the board's
//    lower face (its own output in antiphase) through a floor-material low pass, five first-order taps (the ceiling and four walls)
//    each fed by the board's radiated output shaped by the lid's room send in its direction (the research's table E: a high shelf
//    at 1 kHz and a low one at 250 Hz by tap class and lid state), each placed by its own level difference and delay between the
//    ears, and an early tail of velvet noise from 15 to 80 ms - 1500 impulses a second, independent per ear over 300 Hz and shared
//    under, decaying at the room's T and faded out by 80 ms, where the rack's Reverb takes the hall. The geometry is the room table's
//    (room13.py: image sources, model not measurement), the tail's level fitted to the research's D/R. No recirculation, so nothing
//    to ring.
struct Room13 {
  enum Cls { Floor = 0, Ceiling = 1, AudWall = 2, Rear = 3, Front = 4 };
  struct Tap { int cls = 0; double d = 0, g = 1, lpHz = 20000, ild = 0, itd = 0, spread = 0; double aLp = 0, lpL = 0, lpR = 0; };
  std::vector<Tap> taps; double T = 0.5, tailDb = -20, t0 = 0.015, t1 = 0.08, fs = 48000;
  // the lid's room send by class (high shelf at 1 kHz, low shelf at 250 Hz, dB) and the tail's (total power, dB)
  double hfDb[5] = {}, lfDb[5] = {}, tailLid = 0;
  std::vector<double> feed[5], tailBuf; int w = 0, n = 0;
  double sp1[5] = {}, sp2[5] = {}, a1k = 0, a250 = 0, a300 = 0, lpTail = 0;
  struct Imp { int at; double g; };
  std::vector<Imp> seqLow, seqL, seqR; std::vector<double> lowBuf;
  static void lidSend(int state, double hf[5], double lf[5], double& tail) {
    // full stick (state 0) against the omni average; the others as table E's deltas on it
    const double fH[5] = { 0, 4.5, 3, -3, 0 }, fL[5] = { 0, 0, 0, 3, 0 };
    const double dH[4][5] = { { 0, 0, 0, 0, 0 }, { 0, -3, -2, 0, 0 }, { 0, -8, -6, 1.5, 0 }, { 0, 3, -3, 2, 0 } };
    const double dL[4][5] = { { 0, 0, 0, 0, 0 }, { 0, 0, 0, 0, 0 }, { 0, 0.5, 0.5, 0.5, 0 }, { 0, -2.5, -2.5, -2.5, 0 } };
    const double dT[4] = { 0, -0.75, -1.5, -1 };
    for (int c = 0; c < 5; c++) { hf[c] = fH[c] + dH[state][c]; lf[c] = fL[c] + dL[state][c]; }
    tail = dT[state];
  }
  void make(double rate, int lidState, uint32_t seed) {
    fs = rate; lidSend(lidState, hfDb, lfDb, tailLid);
    n = static_cast<int>(0.2 * fs); for (auto& f : feed) f.assign(static_cast<std::size_t>(n), 0.0); tailBuf.assign(static_cast<std::size_t>(n), 0.0); lowBuf.assign(static_cast<std::size_t>(n), 0.0);
    a1k = std::exp(-2 * kPi * 1000 / fs); a250 = std::exp(-2 * kPi * 250 / fs); a300 = std::exp(-2 * kPi * 300 / fs);
    for (auto& t : taps) t.aLp = std::exp(-2 * kPi * std::min(t.lpHz, 0.45 * fs) / fs);
    // velvet noise: one impulse a 1/1500 s cell, a random place in it and a random sign, its weight the envelope there
    auto rnd = [&]() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216.0; };
    auto make1 = [&](std::vector<Imp>& q) {
      q.clear(); const double cell = fs / 1500.0; const double gTail = std::pow(10.0, (tailDb + tailLid) / 20);
      for (double c = t0 * fs; c < t1 * fs; c += cell) {
        const int at = static_cast<int>(c + rnd() * cell); const double t = at / fs;
        double env = std::exp(-6.91 * t / T);
        if (t < t0 + 0.003) env *= (t - t0) / 0.003;                     // a 3 ms fade in
        if (t > t1 - 0.015) env *= std::max(0.0, (t1 - t) / 0.015);      // and 15 ms out, where the hall module takes over
        q.push_back({ at, gTail * env * (rnd() < 0.5 ? -1 : 1) * std::sqrt(cell / 32.0) });
      }
    };
    make1(seqLow); make1(seqL); make1(seqR);
  }
  double at(const std::vector<double>& b, double d) const {
    const double pos = w - d * fs; int i0 = static_cast<int>(std::floor(pos)); const double fr = pos - i0;
    auto get = [&](int i) { i %= n; if (i < 0) i += n; return b[static_cast<std::size_t>(i)]; };
    return (1 - fr) * get(i0) + fr * get(i0 + 1);
  }
  // own: the board's radiated output (mono) this sample; L, R: the point's direct sound (after the lid), to which the room is added
  void step(double own, double& L, double& R) {
    for (int c = 0; c < 5; c++) {
      const double x = c == Floor ? -own : own;                            // the lower face, in antiphase, feeds the floor
      sp1[c] = (1 - a250) * x + a250 * sp1[c]; const double lo = sp1[c];
      sp2[c] = (1 - a1k) * x + a1k * sp2[c]; const double hi = x - sp2[c], mid = x - lo - hi;
      feed[static_cast<std::size_t>(c)][static_cast<std::size_t>(w)] = std::pow(10.0, lfDb[c] / 20) * lo + mid + std::pow(10.0, hfDb[c] / 20) * hi;
    }
    const double tl = (1 - a300) * own + a300 * lpTail; lpTail = tl;
    lowBuf[static_cast<std::size_t>(w)] = tl; tailBuf[static_cast<std::size_t>(w)] = own - tl;
    double oL = 0, oR = 0;
    for (auto& t : taps) {
      const auto& b = feed[static_cast<std::size_t>(t.cls)];
      double xl, xr;
      if (t.cls == Floor && t.spread > 0) { xl = (at(b, t.d - t.spread) + at(b, t.d) + at(b, t.d + t.spread)) / 3; xr = xl; }
      else { xl = at(b, t.d + std::max(0.0, -t.itd)); xr = at(b, t.d + std::max(0.0, t.itd)); }
      t.lpL = (1 - t.aLp) * xl + t.aLp * t.lpL; t.lpR = (1 - t.aLp) * xr + t.aLp * t.lpR;
      const double gl = t.g * std::pow(10.0, t.ild / 40), gr = t.g * std::pow(10.0, -t.ild / 40);
      oL += gl * t.lpL; oR += gr * t.lpR;
    }
    double low = 0, hl = 0, hr = 0;
    for (const auto& q : seqLow) low += q.g * lowBuf[static_cast<std::size_t>((w - q.at + n) % n)];
    for (const auto& q : seqL) hl += q.g * tailBuf[static_cast<std::size_t>((w - q.at + n) % n)];
    for (const auto& q : seqR) hr += q.g * tailBuf[static_cast<std::size_t>((w - q.at + n) % n)];
    L += oL + low + hl; R += oR + low + hr;
    if (++w == n) w = 0;
  }
};

}  // namespace piano13
