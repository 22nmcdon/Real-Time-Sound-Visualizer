// The Delay's and the Chorus's second ways (1 Dec, the owner's, after the
// Plane prototypes' rounds 2 and 3: web/docs/listening/plane-prototypes/
// musical/ and settle/ on claude/plane-prototypes). Both stand on
// analytic.h's engine - its six-section Hilbert pair, its phasor and its DC
// blocker - and neither builds one of its own.
//
//   RepeatShift  the Delay's "Shift each repeat": what comes back from the
//                line is made analytic and turned by a number of hertz
//                before it is heard and fed back, so the k-th repeat is k
//                times that far from the note, a spiral up or down.
//   Drift        the Chorus's second mode: a frequency-shift ensemble of
//                three to six copies, each its own delay and its own slow,
//                unrelated shift, so every partial beats at the same rate
//                and nothing wobbles in pitch.
//
// Each is a value an instance holds, its lines made with the plane and
// emptied in place, so nothing here allocates on the audio thread.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

#include "scope/analytic.h"

namespace scope {

/* ---------------------------------------------------------------- Shift each repeat

   Inside the delay's loop, so three things keep it safe however long it
   runs. The loop's gain is under one (the Feedback stops at 0.9, and the
   shift is a turn, which changes no partial's level). Nothing constant
   reaches the turn: a constant turned at a rate is a tone at that rate, and
   in a loop it would be one more each pass, so the high pass below, at
   20 Hz at the least, is the DC blocker (analytic.h's one-pole at 5 Hz was
   in front of it too, until the mutation pass found it could change nothing
   the high pass had not already taken). And the band each pass is limited
   to: shifted up, a partial within the shift of the top would wrap past
   it and come back as a low one, so a low pass at the top less the shift;
   shifted down, one under the shift would go through nought and come back
   up as its mirror, so a high pass at the shift and 20 Hz more. Each is
   24 dB an octave, two Butterworth sections: at 12 a repeat that had fallen
   to 8 Hz under a shift of 30 lost only 16 dB before it went through
   nought, and came back 24 dB under the repeats (the core's
   pieces/delaymodes.py); at 24 it loses 64. Each pass goes through both
   again, so what climbs is taken out at the top, and what falls at the
   bottom, rather than folded back into the middle.

   At nought hertz it is not run at all, so a Delay that never shifts is the
   old Delay to the bit; it fades in and out over the plane's switch time
   (`step` a sample), since the Hilbert's dry is the allpassed signal and a
   sudden change from the plain repeat to it is a step. */
struct RepeatShift {
  Hilbert hl, hr;
  Phasor ph;
  std::array<LrBiquad, 2> lpl, lpr, hpl, hpr;  // each two Butterworth sections, 24 dB an octave
  double in = 0;      // the shifted repeat's share, walking to one while asked and to nought after
  double hz = 0;      // the shift last asked away from nought, which a fade out goes on turning by
  double at = NAN;    // the shift the filters were last worked out for
  void clear() { *this = RepeatShift(); }
  bool live() const { return in > 0; }
  void step(double asked, double rate, double fade, double& L, double& R) {
    const bool on = asked != 0;
    if (!on && in == 0) return;
    if (on && in == 0) clear();  // starts from an empty engine, as a module switched on does
    if (on) hz = asked;
    in = on ? std::fmin(1.0, in + fade) : std::fmax(0.0, in - fade);
    if (!(hz == at)) {
      at = hz;
      const double top = std::fmin(0.45 * rate, 0.48 * rate - std::fmax(0.0, hz));
      const double bottom = 20 + std::fmax(0.0, -hz);
      for (auto* f : { &lpl, &lpr }) for (auto& b : *f) b.set(std::fmax(40.0, top), rate, false);
      for (auto* f : { &hpl, &hpr }) for (auto& b : *f) b.set(std::fmin(bottom, 0.4 * rate), rate, true);
    }
    const auto band = [](std::array<LrBiquad, 2>& lp, std::array<LrBiquad, 2>& hp, double v) {
      return hp[1].step(hp[0].step(lp[1].step(lp[0].step(v))));
    };
    const double l = band(lpl, hpl, L), r = band(lpr, hpr, R);
    const Cplx e = ph.step(hz / rate);
    const Cplx al = hl.step(l), ar = hr.step(r);
    const double sl = al.real() * e.real() - al.imag() * e.imag(), sr = ar.real() * e.real() - ar.imag() * e.imag();
    L = L + in * (sl - L);
    R = R + in * (sr - R);
  }
};

/* ---------------------------------------------------------------- the Phosphor fade

   A phosphor does not fade at a fixed rate: bright light fades fast and dim
   light lingers (the hyperbolic, second-order decay of a phosphor's
   luminescence, I = I0 / (1 + k I0 t)), so a loud stroke and a soft one end
   in the same faint ghost. The Delay's Phosphor fade gives each pass the
   Feedback divided by 1 + 20 k times how loud what is coming back is (its
   radius, followed 5 ms up and 60 ms down): a loud repeat is cut back hard
   and a faint one barely at all. k is fixed at one, the law round 3 of the
   prototypes measured the loud and soft trails level at (the soft note's
   third repeat 8.7 dB under the loud one's with Even); round 2 had 0.7 and
   a Kinetics knob, which the owner's face has no room for and no reason to
   want - the Feedback already says how long a trail is, and Phosphor only
   how a loud one and a soft one compare. */
inline constexpr double kPhosphorKinetics = 1;
struct PhosphorFade {
  double env = 0;
  double rateAt = 0, up = 0, down = 0;  // the follower's two coefficients, worked out once a rate
  double feedback(double fb, double echoL, double echoR, double rate) {
    if (rate != rateAt) { rateAt = rate; up = 1 - std::exp(-1 / (0.005 * rate)); down = 1 - std::exp(-1 / (0.06 * rate)); }
    const double m = std::sqrt(echoL * echoL + echoR * echoR);
    env += (m - env) * (m > env ? up : down);
    if (env < 1e-30) env = 0;
    return fb / (1 + 20 * kPhosphorKinetics * env);
  }
};

/* ---------------------------------------------------------------- Drift

   A frequency-shift ensemble (the prototypes' round 1 to 3, proposed in the
   research as "Shimmer", which collides with the shimmer reverb): three to
   six copies of the sound, each its own delay spread over 5 ms to the
   Chorus's Time, and its own slow shift, the Rate times 0.61, -0.83, 1.00,
   -1.17, 1.37 and -1.53 hertz, numbers chosen to share no small ratio, so
   the copies never line up again. A shift moves every partial by the same
   hertz, so each beats against the dry at that rate and nothing wobbles in
   pitch: motion without vibrato. Wander walks each shift on its own
   (smoothed noise), about the Rate wide at the most. The copies are high
   passed at 150 Hz, so the bass stays dry and in the middle.

   Width puts the copies to alternate sides: copy i is heard (1 + p) times
   in the left and (1 - p) in the right, p = +-2 Width by turns, on round 3's
   rescaled law. At nought every copy is in both ears alike, which moves the
   sound and does not widen it. At half (p = 1, round 2's 100) each copy is
   in one ear, about as wide as the Chorus. At the top (p = 2) each copy is
   pushed past its side and taken out of the other ear as well, so the two
   ears hear unrelated copies; that is why round 2's Drift sounded narrower
   than its number said - the dry, in both ears alike, was most of what was
   heard. The mono sum of the copies, (1 + p) + (1 - p), is the same at every
   Width, so in mono what the Width adds to the sides is lost: the wet's
   share of the stereo power grows as 1 + p squared and its mono share does
   not, about 7 dB of the wet at the top, which the line says. */
struct CplxLine {
  std::vector<Cplx> buf;
  int w = 0;
  void make(int n) { buf.assign(static_cast<std::size_t>(std::max(4, n)), Cplx(0, 0)); w = 0; }
  void clear() { std::fill(buf.begin(), buf.end(), Cplx(0, 0)); w = 0; }
  void push(Cplx v) { buf[static_cast<std::size_t>(w)] = v; w = w + 1 == static_cast<int>(buf.size()) ? 0 : w + 1; }
  // `back` samples behind the newest pushed, read between samples (linearly; every read moves slowly).
  Cplx read(double back) const {
    const int n = static_cast<int>(buf.size());
    back = std::fmin(n - 3.0, std::fmax(0.0, back));
    const int i = static_cast<int>(back);
    const double f = back - i;
    // `back` is under n - 2, so one wrap each: a modulo a read cost Drift a third of its time.
    int a = w - 1 - i;
    if (a < 0) a += n;
    const int b = a == 0 ? n - 1 : a - 1;
    return buf[static_cast<std::size_t>(a)] * (1 - f) + buf[static_cast<std::size_t>(b)] * f;
  }
};

inline constexpr int kDriftMaxCopies = 6;
inline constexpr std::array<double, kDriftMaxCopies> kDriftRates = { 0.61, -0.83, 1.00, -1.17, 1.37, -1.53 };

struct DriftSettings {
  int copies = 4;
  double delayMs = 12, rateHz = 0.6, wander = 0, width = 0.5, mix = 0;
};

struct DriftState {
  Hilbert hl, hr;
  Crossover xl, xr;
  CplxLine line, lineR;
  std::array<Phasor, kDriftMaxCopies> ph {};
  std::array<double, kDriftMaxCopies> walk {}, walkV {}, hz {};
  unsigned seed = 12345;
  int tick = 0;  // samples to the next setting of each copy's rate
  // Its lines, a tenth of a second each, made with the plane and never on the audio thread.
  void make(double rate) { line.make(static_cast<int>(rate * 0.1)); lineR.make(static_cast<int>(rate * 0.1)); }
  // Emptied in place: a Drift switched on starts from silence and the same walk.
  void clear() {
    hl.clear(); hr.clear(); xl.clear(); xr.clear(); line.clear(); lineR.clear();
    ph = {}; walk = {}; walkV = {}; hz = {}; seed = 12345; tick = 0;
  }
};

inline double driftNoise(unsigned& s) { s = s * 1664525u + 1013904223u; return (s >> 8) / 8388608.0 - 1; }

inline void driftStep(const DriftSettings& s, DriftState& st, double rate, double& x, double& y) {
  const int n = std::max(3, std::min(kDriftMaxCopies, s.copies));
  const double delay = std::fmax(5.0, std::fmin(30.0, s.delayMs));
  const double p = 2 * std::fmax(0.0, std::fmin(1.0, s.width)), mix = std::fmax(0.0, std::fmin(1.0, s.mix));
  double lowL, lowR, hiL, hiR;
  st.xl.set(150, rate); st.xr.set(150, rate);
  st.xl.split(x, lowL, hiL); st.xr.split(y, lowR, hiR);
  st.line.push(st.hl.step(hiL));
  st.lineR.push(st.hr.step(hiR));
  double wl = 0, wr = 0;
  /* Each copy's rate is set every 16 samples, not every one: under Wander it
     moves every sample, and a phasor given a new rate works out a sine and a
     cosine, six a sample, which was half of what Drift cost. The walk is
     smoothed over a fifth of a second, so a third of a millisecond between
     settings is far under anything it can do. */
  const bool set = st.tick == 0;
  st.tick = set ? 15 : st.tick - 1;
  const double smooth = 1 / (0.2 * rate), pace = 40 / rate, hold = 1 - 0.3 / rate;
  for (int i = 0; i < n; i++) {
    const auto k = static_cast<std::size_t>(i);
    const double d = static_cast<double>(i) / (n - 1) * (delay - 5) + 5;
    // Wander: a random walk on the shift, smoothed, held near nought.
    st.walkV[k] += (driftNoise(st.seed) - st.walkV[k]) * smooth;
    st.walk[k] += st.walkV[k] * pace;
    st.walk[k] *= hold;
    if (set) st.hz[k] = s.rateHz * (kDriftRates[k] + s.wander * st.walk[k]);
    const Cplx e = st.ph[k].step(st.hz[k] / rate);
    const double back = d * rate / 1000;
    const double pan = (i % 2 == 0 ? 1 : -1) * p;
    // The real part of each turned copy, written out: std::complex's product checks for infinities on every call.
    const Cplx a = st.line.read(back), b = st.lineR.read(back);
    wl += (1 + pan) * (a.real() * e.real() - a.imag() * e.imag());
    wr += (1 - pan) * (b.real() * e.real() - b.imag() * e.imag());
  }
  const double sc = 1 / std::sqrt(static_cast<double>(n));
  x = lowL + (1 - mix * 0.5) * hiL + mix * sc * wl;
  y = lowR + (1 - mix * 0.5) * hiR + mix * sc * wr;
}

}  // namespace scope
