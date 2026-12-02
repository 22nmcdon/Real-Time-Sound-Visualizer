// The Orbit exciter study's round 2 prototype (2 Dec): a burst at each Poly
// voice's note-on, fed into Orbit's modes and never into the dry, built on
// what the owner liked in round 1 (the Strike; a burst quiet on most notes)
// and on what round 1's diagnosis found (round2.html, 1). Only build.py's
// second patched copy of the core includes this; nothing under core/include
// does. Round 1's excite.h is kept as it was, so its clips can be remade.
//
// What changed from round 1, each for a fault the diagnosis measured:
//   - The burst follows the voice: it is scaled, sample by sample, by the
//     voice's own level and amp envelope as they stand (`amp`), so a pad that
//     swells over 600 ms is not struck at full level out of silence, and a
//     sound's own loudness sets its burst's. Round 1's was absolute.
//   - Nothing starts in one sample: every burst rises over at least 2 ms (a
//     raised cosine) before it falls. Round 1's click and Strike started each
//     mode in one sample, a step in its output, which is broadband: a tick.
//   - The Strike's eight harmonics have Schroeder's phases (low crest, the
//     same spectrum, REFERENCES.md) rather than all in phase, which rang the
//     bank as a pulse train, 12 dB of crest at the onset.
//   - Orbit's trim counts the burst (`trimBy`): the voice, dry and ring, is
//     trimmed a little more while the exciter is on, so a build is not
//     louder than today's Orbit. Like Orbit's own trim it is static.
//
// Kinds, from PROTO2_EXC (unset: none, and the copy is the core to the bit):
//   strike - the note's own first eight harmonics, flat, turned as the voice
//            turns: rising over PROTO2_RISE ms, falling over PROTO2_FALL ms
//   soft   - noise drawn as the voice draws itself (round 1's `turn`), but
//            band-limited to the modes' region (0.7 to 8.5 times the note)
//            and rising over PROTO2_RISE ms: noise without its suddenness
//   click, noise, turn - round 1's, with the faults above fixed and nothing
//            else changed (the diagnosis's "fixed" clips)
// PROTO2_LEVEL is the level: each mode a burst reaches is struck to about that
// fraction of what a held partial of the same voice sustains it at. PROTO2_VEL
// a power of the note's velocity (1 at 127) that scales it. PROTO2_KNOB, if
// set, is the one-knob ladder: the level times the knob, nought off, so each
// step adds the same strike (a 1.5th-power law left the first steps 50 to 70 dB
// under Orbit's ring on a sine).
// PROTO2_TRIMB the trim's count of the burst at full level (study2.py fits it).

#pragma once

#include <array>
#include <cmath>
#include <complex>
#include <cstdint>
#include <cstdlib>
#include <cstring>

namespace excite2 {

struct Cfg {
  int kind = 0;  // 0 none, 1 strike, 2 soft, 3 click, 4 noise, 5 turn
  double level = 0, rise = 2, fall = 25, vel = 0, trimB = 0;
  bool aligned = false;  // the Strike's harmonics all in phase, as round 1's
};

inline double envOr(const char* k, double d) { const char* v = std::getenv(k); return v ? std::atof(v) : d; }

inline const Cfg& cfg() {
  static const Cfg c = [] {
    Cfg c;
    const char* k = std::getenv("PROTO2_EXC");
    if (!k) return c;
    const char* names[] = {"", "strike", "soft", "click", "noise", "turn"};
    for (int i = 1; i < 6; i++) if (!std::strcmp(k, names[i])) c.kind = i;
    c.level = envOr("PROTO2_LEVEL", 0);
    c.rise = std::fmax(2.0, envOr("PROTO2_RISE", 2));
    c.fall = envOr("PROTO2_FALL", 25);
    c.vel = envOr("PROTO2_VEL", 0);
    c.trimB = envOr("PROTO2_TRIMB", 0);
    c.aligned = envOr("PROTO2_ALIGNED", 0) != 0;
    if (std::getenv("PROTO2_KNOB")) {
      const double x = std::fmax(0.0, std::fmin(1.0, envOr("PROTO2_KNOB", 0)));
      c.level *= x;
      c.trimB *= x * x;  // the burst's power goes as its level squared
    }
    if (c.level <= 0) c.kind = 0;
    return c;
  }();
  return c;
}

inline bool on() { return cfg().kind != 0; }

constexpr int kHist = 4096;
struct State {
  long age = -1;
  double vel = 1;
  std::uint32_t seed = 0;
  // worked out once at the note's start: the burst's strength (before the voice's amp), lengths, filters
  double A0 = 0, riseN = 0, fallN = 0, total = 0, ah = 0, al = 0;
  std::complex<double> rotX[8], rotY[8];
  // the soft noise's filters and its past, for the quarter-period-late read
  double hp = 0, hpIn = 0, lp1 = 0, lp2 = 0;
  std::array<float, kHist> past {};
};

inline double hash(std::uint32_t seed, long n) {
  std::uint32_t x = seed * 0x9E3779B9u ^ static_cast<std::uint32_t>(n) * 2654435761u;
  x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16;
  return x / 2147483647.5 - 1;
}
inline double noiseAt(std::uint32_t seed, double t) {
  const double w = std::floor(t), p = t - w;
  return hash(seed, static_cast<long>(w)) * (1 - p) + hash(seed, static_cast<long>(w) + 1) * p;
}

// The burst's shape at sample n: a raised-cosine rise, then an exponential fall to 60 dB down.
inline double shape(double n, double riseN, double fallN) {
  if (n < 0) return 0;
  if (n < riseN) return 0.5 - 0.5 * std::cos(3.141592653589793 * (n + 0.5) / riseN);
  const double m = n - riseN;
  return m >= fallN ? 0 : std::exp(-6.907755 * m / fallN);
}
// Its sum, so that a mode is struck to the same amplitude whatever the lengths.
inline double shapeSum(double riseN, double fallN) {
  double s = 0;
  for (long n = 0; n < riseN + fallN; n++) s += shape(static_cast<double>(n), riseN, fallN);
  return s;
}

/* `z` with this voice's burst added: unchanged while the exciter is off or
   the burst is over. `amp` is the voice's level and amp envelope now. */
inline std::complex<double> feed(State& s, std::complex<double> z, double decayMs, double rate, double quarter,
                                 double phase, double hz, double amp) {
  const Cfg& c = cfg();
  if (c.kind == 0 || s.age < 0) return z;
  const long n = s.age++;
  if (n == 0) {
    s.riseN = c.rise * 0.001 * rate; s.fallN = c.fall * 0.001 * rate;
    if (c.kind == 3) { s.riseN = 0.001 * rate; s.fallN = 0.001 * rate; }   // the click: 2 ms, 1 up and 1 down
    if (c.kind == 4 || c.kind == 5) { s.riseN = 0.002 * rate; s.fallN = 0.002 * rate; }  // round 1's 4 ms
    s.total = s.riseN + s.fallN + (c.kind == 2 || c.kind == 5 ? quarter + 2 : 0);
    const double r = std::exp(-6.907755 / (std::fmax(1.0, decayMs) * 0.001 * rate)), g = 1 - r;
    const double v = c.vel > 0 ? std::pow(std::fmax(0.0, std::fmin(1.0, s.vel)), c.vel) : 1;
    s.A0 = c.level * v / g / shapeSum(s.riseN, s.fallN);
    s.ah = std::exp(-6.283185307179586 * 0.7 * hz / rate);
    s.al = std::exp(-6.283185307179586 * std::fmin(8.5 * hz, 0.45 * rate) / rate);
    // The Strike's harmonic k: cos(k (phase - pi/2) + p_k) and cos(k phase + p_k), as the real part of
    // e^{ik phase} turned by a constant, so a sample is one sincos and a few complex products.
    for (int k = 1; k <= 8; k++) {
      const double ph = c.aligned ? 0 : 3.141592653589793 * k * (k - 1) / 8;  // Schroeder's, for 8
      s.rotX[k - 1] = std::polar(k * hz < 0.49 * rate ? 1.0 : 0.0, ph - k * 1.5707963267948966);
      s.rotY[k - 1] = std::polar(k * hz < 0.49 * rate ? 1.0 : 0.0, ph);
    }
  }
  if (n >= s.total) { s.age = -1; return z; }
  const double riseN = s.riseN, fallN = s.fallN;
  const double A = s.A0 * amp;
  const double e0 = shape(static_cast<double>(n), riseN, fallN) * A;
  std::complex<double> e = 0;
  if (c.kind == 1) {
    const std::complex<double> w1 = std::polar(1.0, phase);
    std::complex<double> wk = 1;
    double x = 0, y = 0;
    for (int k = 0; k < 8; k++) {
      wk *= w1;
      x += (wk * s.rotX[k]).real();
      y += (wk * s.rotY[k]).real();
    }
    e = std::complex<double>(x, y) * e0;
  } else if (c.kind == 3) {
    e = std::complex<double>(1, 1) * e0 * 4.0;
  } else if (c.kind == 4) {
    e = std::complex<double>(hash(s.seed, n), hash(s.seed + 77u, n)) * e0 * 4.0;
  } else if (c.kind == 5) {
    const double late = n - quarter;
    e = std::complex<double>(noiseAt(s.seed, late) * shape(late, riseN, fallN), hash(s.seed, n) * shape(static_cast<double>(n), riseN, fallN))
        * A * 4.0;
  } else {
    // soft: noise through a one-pole high-pass at 0.7 times the note and two one-pole low-passes at 8.5 times,
    // drawn on the right and read a quarter period late on the left.
    const double w = hash(s.seed, n);
    const double ah = s.ah, al = s.al;
    s.hp = ah * (s.hp + w - s.hpIn); s.hpIn = w;
    s.lp1 = (1 - al) * s.hp + al * s.lp1;
    s.lp2 = (1 - al) * s.lp1 + al * s.lp2;
    s.past[static_cast<std::size_t>(n % kHist)] = static_cast<float>(s.lp2);
    const double late = n - quarter;
    double left = 0;
    if (late >= 0) {
      const long i = static_cast<long>(std::floor(late));
      const double p = late - i;
      const double a0 = s.past[static_cast<std::size_t>(i % kHist)], a1 = i + 1 <= n ? s.past[static_cast<std::size_t>((i + 1) % kHist)] : a0;
      left = (a0 * (1 - p) + a1 * p) * shape(late, riseN, fallN);
    }
    e = std::complex<double>(left, s.lp2 * shape(static_cast<double>(n), riseN, fallN)) * A * 8.0;
  }
  return z + e;
}

/* The trim counting the burst, a factor on the whole voice: Orbit's trim is
   1 / (1 + 4 A k); with the exciter on, k is k + trimB. One while off. */
inline double trimBy(double amount, double trimK) {
  const Cfg& c = cfg();
  if (c.kind == 0 || c.trimB <= 0) return 1;
  return (1 + 4 * amount * trimK) / (1 + 4 * amount * (trimK + c.trimB));
}

}  // namespace excite2
