// Orbit (1 Dec, the owner's, after the Plane prototypes' three rounds): a
// resonator that knows which way the figure turns, on analytic.h's engine.
// A stage of its own, its settings handed in and its state an instance held
// by whoever runs it - each Poly voice its own, following its note, or a pair
// at the Plane's place in Mono and Dyad - so the free rack
// (web/docs/free-rack.md) can lift it as it is.
//
// A mode is a complex one-pole, y = (1 - r) z + r e^{iw} y, the phasor filter
// of Mathews and Smith: it rings only for a partial turning its way at its
// frequency, has unity gain there at any tuning, and is stable however fast
// its frequency moves. Orbit is a mode at the Pitch (a ratio of the note)
// plus Split turning counter-clockwise, and one at the Pitch less it turning
// clockwise: a spring with a sideways force, whose one resonance splits by
// direction. The Hand weighs them (1 + h and 1 - h, each held to one): at
// nought both, a plain resonator on each channel alike; at one only what
// turns counter-clockwise rings, at minus one only what turns clockwise. The
// bank is a mode each way at each of the first eight harmonics of the Pitch,
// each weighed by the Hand: draw a circle one way and only one set rings.
//
// Round 3 (settle/) found where its value is: strong, the bank at a decay of
// four seconds and an Amount of 1.5, a ring over every chord that thickens it
// and carries one chord into the next - 4.9 to 7.1 dB of difference from the
// dry, where round 2's setting differed by -18.8 dB on a pedalled piano.
//
// What it reads is each voice at its full quarter turn, whatever the
// player's Width (the owner's decision): the Width decides which way each
// harmonic of a voice turns - at 100 they alternate, 1, 5 and 9 one way and
// 3, 7 and 11 the other; at 50, the default, the pattern repeats every eight
// and the odd ones are lopsided ellipses - so read at the heard Width a
// direction would choose different harmonics at different Widths. The ring
// is worked out from the full quarter turn and added to what is heard.
//
// The modes' rings are added to the dry at four times a mode's unity gain,
// times the Amount, so nothing in it is late in time and there is no latency
// to tell a host. A fade (`highW`) takes the bank's upper four out and back
// in, for the governor's step down.

#pragma once

#include <array>
#include <cmath>

#include "scope/analytic.h"

namespace scope {

struct OrbitSettings {
  bool bank = true;      // the eight harmonics each way, or the one pair
  double pitch = 1;      // a ratio of the note's pitch
  double decayMs = 2000; // to 60 dB down
  double splitHz = 0;    // the two directions' tunings pulled apart
  double hand = 1;       // -1 clockwise only, 0 both, +1 counter-clockwise only
  double amount = 0;     // nought off; 1.5 round 3's strong
  double glide = 1;      // how far the amount glides a sample (orbitGlide)
  double highW = 1;      // the bank's upper four, faded out by the governor's step down
};

inline double orbitGlide(double rate) { return 1 - std::exp(-1 / std::fmax(1.0, 0.020 * rate)); }

inline constexpr int kOrbitModes = 8;

struct OrbitState {
  std::array<Cplx, 2 * kOrbitModes> y {};
  double amount = -1;  // where the amount has glided to; below nought until the first sample
  void clear() { *this = OrbitState(); }
  // The upper four's rings, emptied once the governor has faded them out, so they come back from silence.
  void clearHigh() { for (int k = 2 * 4; k < 2 * kOrbitModes; k++) y[static_cast<std::size_t>(k)] = 0; }
};

/* The ring of one input point `z` (each voice's pair at its full quarter
   turn), at a note's pitch, its state an instance's: what is added to the
   heard pair, already at the Amount. */
inline Cplx orbitRing(const OrbitSettings& s, OrbitState& st, double noteHz, double rate, Cplx z) {
  const double r = std::exp(-6.907755 / (std::fmax(1.0, s.decayMs) * 0.001 * rate)), g = 1 - r;
  const double nyq = 0.49 * rate;
  const auto pole = [&](double f) { return std::polar(r, kTwoPi * std::fmin(nyq, std::fmax(0.0, f)) / rate); };
  const double h = std::fmax(-1.0, std::fmin(1.0, s.hand));
  const double wc = std::fmin(1.0, 1 + h), ww = std::fmin(1.0, 1 - h);
  const double f0 = std::fmax(0.0, s.pitch) * noteHz;
  Cplx wet = 0;
  if (!s.bank) {
    Cplx& a = st.y[0];
    Cplx& b = st.y[1];
    a = g * z + pole(f0 + s.splitHz) * a;
    b = g * z + std::conj(pole(f0 - s.splitHz)) * b;
    wet = wc * a + ww * b;
  } else {
    for (int k = 1; k <= kOrbitModes; k++) {
      if (k * f0 >= nyq) break;
      const double w = k > 4 ? s.highW : 1;
      if (w <= 0) break;
      Cplx& a = st.y[static_cast<std::size_t>(2 * k - 2)];
      Cplx& b = st.y[static_cast<std::size_t>(2 * k - 1)];
      a = g * z + pole(k * f0 + s.splitHz) * a;
      b = g * z + std::conj(pole(k * f0 - s.splitHz)) * b;
      wet += w * (wc * a + ww * b);
    }
  }
  for (auto& v : st.y) {
    if (std::fabs(v.real()) < 1e-30) v.real(0);
    if (std::fabs(v.imag()) < 1e-30) v.imag(0);
  }
  if (st.amount < 0) st.amount = s.amount;
  else st.amount += (s.amount - st.amount) * s.glide;
  return st.amount * 4.0 * wet;
}

}  // namespace scope
