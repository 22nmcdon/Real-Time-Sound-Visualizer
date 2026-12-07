// Round 6's addition (7 Dec, after the owner's third research, piano6/research.md): the sustain pedal's
// string register. Study-only; nothing under core/ includes it.
#pragma once
#include "../piano5/piano5.h"

namespace piano6 {

using piano::kPi;

// The strings the dampers hold, A0 to F#6 (G#6 up is round 4's halo, which has no dampers), as the research's
// second design: a bank of resonators at each string's partials under 4 kHz, up to eight, at its own inharmonic
// frequencies (round 3's B: Rigaud's from middle C, round 1's under it) and Bensa et al.'s losses (Eq. 37), each
// open to the board while its damper is up - the pedal down and its key not sounding (the struck string is a voice
// of its own) - through a 15 ms lag (the research's 10 to 20), and once its damper is down dying at a T60 of 0.5 s
// (Repp's post-release average). Driven by the board and by the blow on it (the knock reaches every free string,
// which is where the pedal's residual comes from), heard in the mid: one way, like the halo. About 450
// resonators for the instrument.
struct PedalBank {
  piano4::Modes m; std::vector<int> key; std::vector<double> w, norm; std::vector<char> open;
  double gain = 0, aLag = 0, damp = 0;
  explicit PedalBank(double fs) {
    for (int k = 21; k <= 91; k++) {
      const double f0 = piano::hzOf(k), B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k), Ls = piano2::lengthOf(k);
      // b1 held at C2's at least: Eq. 37 gives A0 to B1 losses of 0.08 to 0.25 (T60s of 27 to 86 s), whose tails
      // stretched the bass's own decay by a fifth, where the pedal barely touches it (Lehtonen et al.).
      const double b1 = std::max(0.25, 4.4e-3 * f0 - 0.04), b2 = 1.0e-6 * f0 + 1.1e-5;
      for (int n = 1; n <= 8; n++) {
        const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B);
        if (fn > 4000) break;
        m.add(fn, b1 + b2 * (n * kPi / Ls) * (n * kPi / Ls), fs); key.push_back(k);
      }
    }
    // Each string's input scaled by 1 - r, its pole's distance from the unit circle: a bass partial that rings
    // 27 s has a gain of about 1e5 at its own frequency, which at any coupling buried the struck note under the
    // register's own slow decay (the first calibration read the same T60 at gains 40 times apart).
    w.assign(m.size(), 0.0); open.assign(m.size(), 0);
    for (std::size_t i = 0; i < m.size(); i++) norm.push_back(1 - std::sqrt(m.pr[i] * m.pr[i] + m.pi[i] * m.pi[i]));
    aLag = std::exp(-1 / (0.015 * fs)); damp = std::exp(-6.91 / (0.5 * fs));
  }
  void set(bool pedal, const std::vector<int>& sounding) {
    for (std::size_t i = 0; i < m.size(); i++) {
      bool o = pedal;
      for (int k : sounding) if (k == key[i]) o = false;
      open[i] = o;
    }
  }
  double step(double x) {
    x += 1e-18; double y = 0;
    for (std::size_t i = 0; i < m.size(); i++) {
      w[i] = aLag * w[i] + (1 - aLag) * (open[i] ? 1.0 : 0.0);
      const double a = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + w[i] * norm[i] * x, b = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
      // The power only while a damper moves: computed for every closed string every sample, it cost 14 per cent of a core.
      const double d = w[i] > 0.999 ? 1.0 : w[i] < 0.001 ? damp : std::pow(damp, 1 - w[i]);
      m.zr[i] = a * d; m.zi[i] = b * d; y += m.zi[i];
    }
    return gain * y;
  }
};

// Concert stretch from the model's own B, by octave matching (2:1): the octave C4 to B4 equal-tempered, each note
// above tuned so its fundamental meets the second partial of the note an octave under, each note below so its
// second partial meets the fundamental of the note an octave over. Cents off equal temperament, by key.
inline double bOf(int k) { return k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k); }
inline double stretchCents(int k) {
  auto oct = [](int j) { const double B = bOf(j); return 1200 * std::log2(std::sqrt((1 + 4 * B) / (1 + B))); };
  if (k >= 60 && k <= 71) return 0;
  if (k > 71) return stretchCents(k - 12) + oct(k - 12);
  return stretchCents(k + 12) - oct(k);
}

}  // namespace piano6
