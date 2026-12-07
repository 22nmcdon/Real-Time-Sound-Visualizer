// Round 4 of the lead-over-bed study's piano (7 Dec): what reaches the listener. Study-only; nothing
// under core/ includes it. The voice is round 2's (../piano2/piano2.h, round 4's option `bensa`); the
// board is round 3's (../piano3/piano3.h) with its outputs weighted as round 4 asks; the frame and the
// undamped treble's halo are new, and like the board each runs once for the instrument.
#pragma once
#include "../piano3/piano3.h"

namespace piano4 {

using piano::kPi;

// A complex one-pole bank: z <- p z + x, read as Im z, each mode with a weight (or two). The board, the
// frame and the halo are all one of these; the arithmetic is Orbit's in the core.
struct Modes {
  std::vector<double> pr, pi, zr, zi, f;
  void add(double hz, double sigma, double fs) {
    const double r = std::exp(-sigma / fs), w = 2 * kPi * hz / fs;
    pr.push_back(r * std::cos(w)); pi.push_back(r * std::sin(w)); zr.push_back(0); zi.push_back(0); f.push_back(hz);
  }
  std::size_t size() const { return pr.size(); }
  void step(double x) {
    for (std::size_t i = 0; i < pr.size(); i++) {
      const double a = pr[i] * zr[i] - pi[i] * zi[i] + x, b = pr[i] * zi[i] + pi[i] * zr[i];
      zr[i] = a; zi[i] = b;
    }
  }
  // White noise's power through mode i, read through weight g: g^2 / (2 (1 - r^2)) for Im z.
  double whiteGain(std::size_t i, double g) const { const double r2 = pr[i] * pr[i] + pi[i] * pi[i]; return g * g / (2 * (1 - r2)); }
};

// Round 3's dense board, rebuilt so its outputs can be weighted: the same 256 modes, the same draws.
// Three ways out:
//   stereo (round 3's): each mode heard left and right with its own weight and sign, the base;
//   radiation (round 4, a): every weight times sqrt(sigma(f)), sigma = 1 / (1 + (fc / f)^n), fc 150 Hz,
//     n 4 - the board's radiation efficiency, "very low below 80 Hz" (Suzuki 1986): the acoustic short
//     circuit between its faces, applied between the board's velocity and the pressure, where it belongs;
//   mid/side (round 4, e): M a weight per mode, S a second, zero-mean set, nought below 150 Hz and whole
//     from 400, scaled so S is 6 dB under M; L = M + S and R = M - S, so the mono fold is M exactly.
struct Board4 {
  Modes m; std::vector<double> gl, gr, gm, gs; double scale = 1, sScale = 1;
  bool radiation = false, midSide = false;
  static double sigmaRad(double f) { return 1 / (1 + std::pow(kRadFc / f, kRadN)); }
  // fc and n at the steep end of the research's range (100 to 150 Hz, 2 to 4): at 120 Hz cubed a board mode at
  // 54.5 Hz still carried A1's fundamental level with its strongest partial; here it is 17 dB under.
  static inline double kRadFc = 150, kRadN = 4, kSide = 1.0;
  Board4(double fs, bool rad, bool ms) : radiation(rad), midSide(ms) {
    piano3::DenseBoard d(fs);   // round 3's modes and weights, drawn as they were
    for (int i = 0; i < piano3::DenseBoard::N; i++) {
      // The poles copied, not recomputed, so the base is round 3's board to the bit.
      m.pr.push_back(d.pr[i]); m.pi.push_back(d.pi[i]); m.zr.push_back(0); m.zi.push_back(0);
      m.f.push_back(std::atan2(d.pi[i], d.pr[i]) * fs / (2 * kPi));
      const double s = rad ? std::sqrt(sigmaRad(m.f.back())) : 1.0;
      gl.push_back(d.gl[i] * s); gr.push_back(d.gr[i] * s); gm.push_back(d.gl[i] * s);
    }
    // S: its own signs (a second draw), the size of M's weight, ramped in from 150 to 400 Hz, then
    // the mean taken out so that a sound driving every mode alike leaves no S.
    uint32_t h = 0x2545f491u; double sum = 0, n = 0;
    for (std::size_t i = 0; i < m.size(); i++) {
      h ^= h << 13; h ^= h >> 17; h ^= h << 5;
      const double ramp = std::clamp((m.f[i] - 150) / 250, 0.0, 1.0);
      gs.push_back(ramp * std::fabs(gm[i]) * ((h & 1) ? 1 : -1)); sum += gs.back(); if (ramp > 0) n++;
    }
    for (std::size_t i = 0; i < m.size(); i++) if (gs[i] != 0) gs[i] -= sum / n;
    // Levels: round 3 set its board's white-noise power to one (both channels together); kept, so the
    // base is round 3's to the bit. M is set the same way, and S 6 dB under M.
    double e = 0, eM = 0, eS = 0;
    for (std::size_t i = 0; i < m.size(); i++) { e += 0.5 * (m.whiteGain(i, d.gl[i]) + m.whiteGain(i, d.gr[i])); eM += m.whiteGain(i, gm[i]); eS += m.whiteGain(i, gs[i]); }
    scale = 1 / std::sqrt(e);   // round 3's bScale
    if (midSide) { scale = 1 / std::sqrt(eM); sScale = kSide * 0.5 * std::sqrt(eM / eS) * scale; }
  }
  void step(double x, double& L, double& R) {
    m.step(x + 1e-18);
    double a = 0, b = 0;
    if (midSide) { for (std::size_t i = 0; i < m.size(); i++) { a += gm[i] * m.zi[i]; b += gs[i] * m.zi[i]; }
      L = scale * a + sScale * b; R = scale * a - sScale * b; }
    else { for (std::size_t i = 0; i < m.size(); i++) { a += gl[i] * m.zi[i]; b += gr[i] * m.zi[i]; }
      L = scale * a; R = scale * b; }
  }
};

// The frame and the keybed (round 4, c): Askenfelt's structural "thump", whose resonances he measured
// near 95 Hz (keybed), 100 Hz (board) and 330 Hz (keybed), and a few plate modes of the iron frame
// above, each ringing a few tens of milliseconds. Driven by the hammers' force; heard in the middle.
struct Frame {
  Modes m; std::vector<double> g;
  explicit Frame(double fs) {
    const double hz[] = { 95, 100, 330, 180, 520, 760, 1100, 1600 };
    const double t60[] = { 0.08, 0.06, 0.05, 0.05, 0.04, 0.035, 0.03, 0.025 };
    const double gain[] = { 1.0, 0.8, 0.9, 0.5, 0.45, 0.35, 0.3, 0.25 };
    for (int i = 0; i < 8; i++) { m.add(hz[i], 6.91 / t60[i], fs); g.push_back(gain[i]); }
  }
  // The board's floor: between blows the frame rang out into the denormals and cost five per cent of a core.
  double step(double x) { m.step(x + 1e-18); double y = 0; for (std::size_t i = 0; i < m.size(); i++) y += g[i] * m.zi[i]; return y; }
};

// The undamped treble's halo (round 4, d): G#6 to C8, the seventeen notes a Steinway D leaves without
// dampers (Haigh, Dunkerley and Rogers), three partials each, two strings a partial half a cent apart,
// each partial's loss Bensa et al.'s. Driven by the board, heard beside it: round 2's sympathetic
// strings were per hand and plain loops; these are a modal bank of 102 resonators for the instrument.
struct Halo {
  Modes m; double gain = 1;
  explicit Halo(double fs) {
    for (int k = 92; k <= 108; k++) {
      const double f0 = piano::hzOf(k), B = std::exp(0.0926 * k - 13.64), Ls = piano2::lengthOf(k);
      const double b1 = 4.4e-3 * f0 - 0.04, b2 = 1.0e-6 * f0 + 1.1e-5;
      for (int n = 1; n <= 3; n++) {
        const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B);
        if (fn > 0.45 * fs) break;
        const double sg = b1 + b2 * (n * kPi / Ls) * (n * kPi / Ls);
        for (int s = -1; s <= 1; s += 2) m.add(fn * std::pow(2.0, s * 0.25 / 1200), sg, fs);
      }
    }
  }
  double step(double x) { m.step(x + 1e-18); double y = 0; for (std::size_t i = 0; i < m.size(); i++) y += m.zi[i]; return gain * y; }
};

}  // namespace piano4
