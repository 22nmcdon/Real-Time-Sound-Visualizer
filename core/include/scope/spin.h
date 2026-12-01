// Spin (1 Dec, the owner's, after the Plane prototypes' three rounds): the
// Plane's frequency shifter, on analytic.h's engine. A stage of its own, its
// settings handed in and its state an instance held by whoever runs it - each
// Poly voice its own, or a pair at the Plane's place - so the free rack
// (web/docs/free-rack.md) can lift it as it is.
//
// Each channel is made analytic, aL and aR; then the figure is split by the
// direction it turns:
//
//   P = (aL + i aR) / 2           every partial of the figure turning counter-clockwise
//   N = (conj aL + i conj aR) / 2 every partial turning clockwise
//
// with P + N the figure itself, allpassed. Turning the whole figure by an
// angle t is P e^{it} + N e^{it}: what turns one way goes up by the rate, what
// turns the other goes down, and a line (equal parts of both) is ring
// modulated - Raw. Shifting each channel up cleanly is P e^{it} + N e^{-it}:
// both directions go up - Clean, which is mono-safe and adds no partial.
// The Hand runs between them by the factor P is turned at, e^{i(2h-1)t}: at
// nought the two turn together (Raw), at one oppositely (Clean).
//
// The rate's sign is chosen so that a positive rate moves the voice's
// fundamental up in every mode: on this instrument each voice's left is its
// right a quarter of its period late, which draws the fundamental clockwise as
// the screen shows it (L across, R up) - an N partial. So Raw turns the figure
// clockwise, with the fundamental; and at the default Width of 50, where the
// fundamental is an ellipse with a smaller part turning the other way, Raw at
// half the note moves that part down to half of it: the sub-octave the owner
// heard under a lead and a bass (round 2, blind pair A). At Width 100 the
// fundamental is a pure circle, and there is none.
//
// Rate is a ratio of the note's own pitch by default, so a chord keeps its
// intervals, or in hertz, the same for every note. Mix is against the
// allpassed figure, so a rate of nought adds no phasing at any Mix. Low keep
// leaves what is under a crossover unshifted.
//
// Nothing in it is late in time: the chains are allpass, and the late chain's
// sample is inside the quarter turn it makes, so there is no latency to tell a
// host.
//
// Vortex, the shifter inside a feedback delay, is not here: the owner moved
// shift-each-repeat to the Delay, for a later batch.

#pragma once

#include <cmath>

#include "scope/analytic.h"

namespace scope {

struct SpinSettings {
  bool byNote = true;    // the rate a ratio of the note (`ratio`), or hertz (`hz`)
  double ratio = 0.5;
  double hz = 0;
  double hand = 1;       // nought Raw, one Clean
  double mix = 0;        // nought to one
  double lowKeepHz = 0;  // nought for none
  // How far the mix glides a sample (spinGlide), so a knob turned is not a step.
  double glide = 1;
  // The shift this sample, in hertz, at a note's pitch.
  double shiftAt(double noteHz) const { return byNote ? ratio * noteHz : hz; }
};

inline double spinGlide(double rate) { return 1 - std::exp(-1 / std::fmax(1.0, 0.020 * rate)); }

struct SpinState {
  Hilbert hl, hr;
  DcBlock dl, dr;
  Crossover xl, xr;
  Phasor ph, phP;
  double mix = -1;  // where the mix has glided to; below nought until the first sample
  void clear() { *this = SpinState(); }
};

/* One pair through Spin, in place, at a note's pitch in hertz (any, in hertz
   mode). Its state an instance's. */
inline void spinStep(const SpinSettings& s, SpinState& st, double noteHz, double rate, double& x, double& y) {
  const double k = dcPole(rate);
  double l = st.dl.step(x, k), r = st.dr.step(y, k);
  double lowL = 0, lowR = 0;
  if (s.lowKeepHz > 0) {
    st.xl.set(s.lowKeepHz, rate); st.xr.set(s.lowKeepHz, rate);
    double hl, hr;
    st.xl.split(l, lowL, hl); st.xr.split(r, lowR, hr);
    l = hl; r = hr;
  }
  const double shift = s.shiftAt(noteHz);
  const Cplx aL = st.hl.step(l), aR = st.hr.step(r);
  const Cplx I(0, 1);
  const Cplx P = (aL + I * aR) * 0.5;
  const Cplx N = (std::conj(aL) + I * std::conj(aR)) * 0.5;
  // N turned clockwise at the rate (up), P at (2h - 1) times it.
  const Cplx eN = std::conj(st.ph.step(shift / rate));
  const Cplx eP = st.phP.step((2 * s.hand - 1) * shift / rate);
  const Cplx wet = P * eP + N * eN;
  if (st.mix < 0) st.mix = s.mix;
  else st.mix += (s.mix - st.mix) * s.glide;
  const double m = st.mix;
  x = (1 - m) * aL.real() + m * wet.real() + lowL;
  y = (1 - m) * aR.real() + m * wet.imag() + lowR;
}

}  // namespace scope
