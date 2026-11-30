// Space (30 Nov, the owner's, after the Plane and Space study,
// web/docs/listening/plane-space/): where the sound sits, as a stage of its
// own - Width, Turn, Swing and Offset, each a linear move of the stereo pair,
// so none adds a partial. Its settings are handed in and its state is an
// instance held by whoever runs it (no globals, and nothing true of the type
// that cannot be true of one instance), so the free rack's first stage can
// lift it as it is (web/docs/free-rack.md, section 5). On today's fixed rack
// the Plane runs it, after the bend and the upper hand's own turn and before
// the EQ, on the drawn pair and the heard pair alike: the picture shows where
// the sound is, and Scan reads it.
//
// In this order (the study's):
//
// Width   the side, (L - R) / 2, times `width`; the mid kept. Nought is mono,
//         one as it was, 1.5 wider. The mid never changes, so neither does
//         the mono sum.
// Turn    the pair turned by an angle, X the left and Y the right as the screen
//         draws them. Held within plus or minus 45 degrees, where a turn of a
//         mono line is a constant-power pan, -3 dB in mono at either end; past
//         that a line turns towards the side and cancels in mono (-90 dB at
//         90 degrees, the study's).
// Swing   the turn swung by a sine at a rate: within plus or minus 45 degrees,
//         about the Turn, as far as the Turn leaves room for - so the angle
//         has no corner and the swing makes no sidebands past its rate (a
//         first reading that folded the angle in a triangle sprayed them, the
//         study found). With `full`, behind a switch that says it is not
//         mono-safe, a steady rotation instead, through the angles that cancel.
// Offset  the right channel later by up to 20 ms, read between samples: a line
//         opens into an ellipse, and the mono sum is a comb whose first notch
//         is at 1 / (2 offset). The one move that colours the mono sum.
//
// Each setting glides to where it is asked (20 ms for the width and the turn,
// 50 ms for the offset, as the delay's time does), so a knob turned is not a
// step; and a stage at rest is skipped altogether, so Space off is the pair
// as it came, to the bit.

#pragma once

#include <array>
#include <cmath>
#include <vector>

#include "scope/wave.h"

namespace scope {

struct SpaceSettings {
  double width = 1;      // the side's gain, nought to 1.5
  double turn = 0;       // radians, held to plus or minus a quarter of pi
  double swingHz = 0;     // the swing's rate, nought still
  double offsetMs = 0;   // the right channel's lateness, nought to 20
  bool full = false;     // the swing a whole rotation rather than a swing: not mono-safe
  bool asked() const { return width != 1 || turn != 0 || swingHz > 0 || offsetMs > 0; }
};

inline constexpr double kSpaceQuarter = kPi / 4;
inline constexpr double kSpaceOffsetMostMs = 20;

/* One instance's state: where its glides have got to and the swing's phase,
   which the instance ticks once a sample; and the right channel's history, a
   line a pair, which the instance's pairs step. Made with the instance, at
   the rate, so nothing is allocated on the audio thread. */
struct SpaceState {
  double width = 1, turn = 0, offset = 0;  // glided; offset in samples
  double phase = 0;                         // the swing, in turns
  double angle = 0;                         // this sample's, worked out by spaceTick
  double c = 1, s = 0;
  bool moving = false;                      // anything to do this sample
  double glide = 1, offsetGlide = 1;
};

struct SpaceLine {
  std::vector<double> line;
  int w = 0;
  void make(double rate) { line.assign(static_cast<std::size_t>(std::ceil(kSpaceOffsetMostMs * rate / 1000)) + 4, 0.0); w = 0; }
  void clear() { std::fill(line.begin(), line.end(), 0.0); w = 0; }
};

inline void spaceMake(SpaceState& st, double rate) {
  st.glide = 1 - std::exp(-1 / std::fmax(1.0, 0.020 * rate));
  st.offsetGlide = 1 - std::exp(-1 / std::fmax(1.0, 0.050 * rate));
}

/* A sample's settings, worked out once for every pair the instance steps:
   the glides walked, the swing advanced, the angle and its sine and cosine.
   `push` is a routing on the Turn, in quarters of pi. A glide within a
   millionth of where it is going lands there, so a stage brought back to rest
   is skipped again. */
inline void spaceTick(const SpaceSettings& p, SpaceState& st, double rate, double push = 0) {
  const double width = std::fmax(0.0, std::fmin(1.5, std::isfinite(p.width) ? p.width : 1));
  const double turn = std::fmax(-kSpaceQuarter, std::fmin(kSpaceQuarter, (std::isfinite(p.turn) ? p.turn : 0) + push * kSpaceQuarter));
  const double offset = std::fmax(0.0, std::fmin(kSpaceOffsetMostMs, std::isfinite(p.offsetMs) ? p.offsetMs : 0)) * rate / 1000;
  const auto walk = [](double& at, double to, double k) { at += (to - at) * k; if (std::fabs(to - at) < 1e-9) at = to; };
  walk(st.width, width, st.glide);
  walk(st.turn, turn, st.glide);
  walk(st.offset, offset, st.offsetGlide);
  const bool swinging = p.swingHz > 0 && std::isfinite(p.swingHz);
  if (swinging) { st.phase += p.swingHz / rate; st.phase -= std::floor(st.phase); }
  double angle = st.turn;
  if (swinging) {
    if (p.full) angle += 2 * kPi * st.phase;
    else angle += (kSpaceQuarter - std::fabs(st.turn)) * std::sin(2 * kPi * st.phase);
  }
  st.angle = angle;
  st.c = std::cos(angle); st.s = std::sin(angle);
  st.moving = st.width != 1 || angle != 0 || st.offset != 0;
}

// The pair through the instance, in place. Skipped at rest, to the bit.
inline void spaceStep(const SpaceState& st, SpaceLine& l, double& x, double& y) {
  if (st.width != 1) {
    const double m = (x + y) / 2, sd = (x - y) / 2 * st.width;
    x = m + sd; y = m - sd;
  }
  if (st.angle != 0) {
    const double tx = x * st.c - y * st.s;
    y = x * st.s + y * st.c; x = tx;
  }
  if (l.line.empty()) return;
  const int n = static_cast<int>(l.line.size());
  l.line[static_cast<std::size_t>(l.w)] = y;
  if (st.offset > 0) {
    double at = l.w - st.offset;
    while (at < 0) at += n;
    const int i = static_cast<int>(at), j = i + 1 == n ? 0 : i + 1;
    const double f = at - i;
    y = l.line[static_cast<std::size_t>(i)] * (1 - f) + l.line[static_cast<std::size_t>(j)] * f;
  }
  l.w = l.w + 1 == n ? 0 : l.w + 1;
}

}  // namespace scope
