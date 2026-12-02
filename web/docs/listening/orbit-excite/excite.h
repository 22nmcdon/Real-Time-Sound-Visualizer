// The Orbit exciter study's prototype (2 Dec): a burst at each Poly voice's
// note-on, fed into Orbit's modes and never into the dry. Only build.py's
// patched copy of the core includes this; nothing under core/include does.
//
// What it feeds is added to `z`, the voice's pair at its full quarter turn,
// where orbit.h's comment says an exciter would go. Each mode's input gain is
// g = 1 - r, so a burst is divided by g: a burst then starts every mode it
// reaches at about the same amplitude whatever the Decay (Ring) is, `level`
// times the mode's unity gain on a held partial, and Ring's Amount scales it
// on the way out as it scales the voice's own ring.
//
// Kinds, from PROTO_EXC (unset: none, and the copy is the core to the bit):
//   noise  - a few ms of noise, left and right unrelated, so both ways at
//            every harmonic alike (a brush, a breath)
//   click  - one sample, the same in both ears: every frequency, both ways,
//            flat (a hard mallet, a pluck's start)
//   strike - the note's own first eight harmonics, flat, turned as the voice
//            turns, falling away over `ms`, at velocity times the hand's
//            Strike (PROTO_STRIKE): the Picture's strike heard in the ring
//   turn   - noise drawn as the voice draws itself: one noise on the right,
//            the same a quarter of the note's period late on the left, so
//            each harmonic is struck the way that harmonic of the voice
//            turns and the rosette's sense is kept
//   ladder - `turn`, its level and hardness one knob (PROTO_KNOB, 0 to 1)
// PROTO_EXC_LEVEL the level, PROTO_EXC_MS the length, PROTO_EXC_VEL a power
// of the note's velocity (over 0.63, a velocity of 80) that scales the level,
// and shortens the burst by its square root: a harder note a harder mallet.

#pragma once

#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdlib>
#include <cstring>

namespace excite {

struct Cfg {
  int kind = 0;  // 0 none, 1 noise, 2 click, 3 strike, 4 turn
  double level = 1, ms = 4, vel = 0, strike = 1;
};

inline double envOr(const char* k, double d) { const char* v = std::getenv(k); return v ? std::atof(v) : d; }

inline const Cfg& cfg() {
  static const Cfg c = [] {
    Cfg c;
    const char* k = std::getenv("PROTO_EXC");
    if (k) {
      if (!std::strcmp(k, "noise")) c.kind = 1;
      else if (!std::strcmp(k, "click")) c.kind = 2;
      else if (!std::strcmp(k, "strike")) c.kind = 3;
      else if (!std::strcmp(k, "turn") || !std::strcmp(k, "ladder")) c.kind = 4;
      c.level = envOr("PROTO_EXC_LEVEL", 1);
      c.ms = envOr("PROTO_EXC_MS", 4);
      c.vel = envOr("PROTO_EXC_VEL", 0);
      c.strike = envOr("PROTO_STRIKE", 1);
      if (!std::strcmp(k, "ladder")) {
        // One knob: the level rising in proportion from nothing, the burst
        // shortening from 12 ms to 1.5 ms (a softer mallet to a harder one).
        const double x = std::fmax(0.0, std::fmin(1.0, envOr("PROTO_KNOB", 0)));
        c.level *= x;
        c.ms = 12 * std::pow(1.5 / 12, x);
        if (x <= 0) c.kind = 0;
      }
    }
    return c;
  }();
  return c;
}

struct State {
  long age = -1;
  double vel = 1;
  std::uint32_t seed = 0;
};

inline double hash(std::uint32_t seed, long n) {
  std::uint32_t x = seed * 0x9E3779B9u ^ static_cast<std::uint32_t>(n) * 2654435761u;
  x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16;
  return x / 2147483647.5 - 1;
}
// Noise between samples, for a read a fraction of a sample late.
inline double noiseAt(std::uint32_t seed, double t) {
  const double w = std::floor(t), p = t - w;
  return hash(seed, static_cast<long>(w)) * (1 - p) + hash(seed, static_cast<long>(w) + 1) * p;
}
inline double hann(double n, double len) { return n < 0 || n >= len ? 0 : 0.5 - 0.5 * std::cos(6.283185307179586 * (n + 0.5) / len); }

/* `z` with this voice's burst added: unchanged, not even by adding nought,
   while the exciter is off or the burst is over. `decayMs` is the bank's,
   `quarter` the voice's quarter period in samples, `phase` and `hz` its own. */
inline std::complex<double> feed(State& s, std::complex<double> z, double decayMs, double rate, double quarter,
                                 double phase, double hz) {
  const Cfg& c = cfg();
  if (c.kind == 0 || s.age < 0) return z;
  const long n = s.age++;
  double vel = 1, len = c.ms * 0.001 * rate;
  if (c.vel > 0) { const double v = s.vel / 0.63; vel = std::pow(v, c.vel); len /= std::sqrt(std::fmax(0.05, v)); }
  const double r = std::exp(-6.907755 / (std::fmax(1.0, decayMs) * 0.001 * rate)), g = 1 - r;
  const double A = c.level * vel / g;
  std::complex<double> e = 0;
  if (c.kind == 1) {
    if (n >= len) { s.age = -1; return z; }
    const double k = A * hann(static_cast<double>(n), len) / std::sqrt(len / 8.0 / 3.0) / std::sqrt(2.0);
    e = std::complex<double>(hash(s.seed, n), hash(s.seed + 77u, n)) * k;
  } else if (c.kind == 2) {
    s.age = -1;
    e = std::complex<double>(A / std::sqrt(2.0), A / std::sqrt(2.0));
  } else if (c.kind == 3) {
    // Falling away over `ms` to 60 dB down; each harmonic's directed mode reached at about `level`.
    const double tau = len / 6.9;
    if (n >= len) { s.age = -1; return z; }
    const double env = std::exp(-n / tau) * A * c.strike / tau;
    double x = 0, y = 0;
    for (int k = 1; k <= 8; k++) {
      if (k * hz >= 0.49 * rate) break;
      x += std::cos(k * (phase - 1.5707963267948966));
      y += std::cos(k * phase);
    }
    e = std::complex<double>(x, y) * env;
  } else {
    if (n >= len + quarter + 2) { s.age = -1; return z; }
    const double k = A / std::sqrt(len / 8.0 / 3.0) / std::sqrt(2.0);
    const double late = n - quarter;
    e = std::complex<double>(noiseAt(s.seed, late) * hann(late, len), hash(s.seed, n) * hann(static_cast<double>(n), len)) * k;
  }
  return z + e;
}

}  // namespace excite
