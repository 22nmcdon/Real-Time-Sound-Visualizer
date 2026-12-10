// Orbit's modes above 0.49 of the rate (10 Dec, the review's A1): a mode a
// note's pitch puts out of reach is not run, and until then its ring was left
// as it stood, so a note bent or glided back down under the limit rang it on
// from the moment it was skipped. Now it is emptied.
//
//   orbitskip_cpp
//
// A ring at 2 kHz, every mode running, struck with noise and left
// to ring; then the note leapt to 6 kHz for a block, which puts the fourth
// harmonic and above out of reach at 48 kHz; then back to 2 kHz, struck by
// nothing. Printed: how loud the skipped modes' states are while out of reach
// (the largest), and the ring's first sample back at 2 kHz against the same
// ring that went to 6 kHz with nothing in its upper modes to begin with -
// which is what an emptied mode is - as the largest difference over a block.
#include <cmath>
#include <cstdio>

#include "scope/orbit.h"

int main() {
  const double rate = 48000;
  scope::OrbitSettings s = scope::orbitFrom(1.0, 0.6);
  s.glide = 1; s.hzGlide = 1;
  scope::OrbitState st;
  // Struck with noise, so every mode rings, the upper ones among them.
  unsigned seed = 1;
  const auto noise = [&] { seed = seed * 1664525u + 1013904223u; return (static_cast<double>(seed >> 8) / 16777216.0 - 0.5) * 0.6; };
  for (int i = 0; i < 4800; i++) { const double x = noise(), y = noise(); scope::orbitRing(s, st, 2000, rate, scope::Cplx(x, y)); }
  for (int i = 0; i < 2400; i++) scope::orbitRing(s, st, 2000, rate, 0);
  // Its twin: the same ring with the upper modes (fourth and above) emptied by hand, as they should be once out of reach.
  scope::OrbitState twin = st;
  for (int j = 2 * 3; j < 2 * scope::kOrbitModes; j++) twin.y[static_cast<std::size_t>(j)] = 0;
  double held = 0;
  for (int i = 0; i < 256; i++) {
    scope::orbitRing(s, st, 6000, rate, 0);
    scope::orbitRing(s, twin, 6000, rate, 0);
  }
  for (int j = 2 * 3; j < 2 * scope::kOrbitModes; j++) held = std::fmax(held, std::abs(st.y[static_cast<std::size_t>(j)]));
  double apart = 0, back = 0;
  for (int i = 0; i < 256; i++) {
    const scope::Cplx a = scope::orbitRing(s, st, 2000, rate, 0), b = scope::orbitRing(s, twin, 2000, rate, 0);
    apart = std::fmax(apart, std::abs(a - b));
    back = std::fmax(back, std::abs(a));
  }
  std::printf("%.9g %.9g %.9g\n", held, apart, back);
  return 0;
}
