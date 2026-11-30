// The Plane and Space study's prototypes (30 Nov): the Plane's bend with Soft,
// the oversampler that runs it, and Space, each a function of its input, its
// settings and a state handed to it - no globals, so any of them can be an
// instance of a rack module later, as many as a rack holds.
//
// Nothing here is in the instrument. study.py builds two copies of the core:
// the core as it is, and a copy (core/build/planespace/include-proto) whose
// plane.h, voices.h and generator.h call these, so the prototypes are heard in
// the whole instrument - the loop, Scan and the picture included - and not in
// a model of it. `config()` is the harness's one concession to a global: the
// render tool takes a setup code, which has no field for a prototype, so the
// copy reads what it is asked to prototype from the environment, once.
#pragma once

#include <array>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

namespace proto {

inline double jsRoundP(double x) { const double r = std::floor(x); return x - r >= 0.5 ? r + 1 : r; }

/* ---------------------------------------------------------------- the bend

   The Plane's non-linear stages as Plane::op runs them, in its order - Mirror,
   Twist, the radial Clip or Fold, Snap - with Soft. At Soft nought every
   branch is op's own arithmetic, line for line, so a prototype at rest is the
   Plane to the bit (study.py holds it so). Soft s runs from 0 to 1:

   Mirror  |x| becomes x tanh(x / e), e = 0.1 s of full scale: the fold line a
           bend as wide as e, the same as |x| a few e away.
   Twist   the angle is turned by the distance from the centre, whose cone has
           a point there; the distance becomes sqrt(m^2 + e^2) - e, e = 0.1 s.
   Clip    already tanh of the distance, so there is no corner to round: Soft
           crossfades it towards m / sqrt(1 + (m/r)^2), a gentler knee that
           reaches the radius later and makes less of the upper harmonics.
   Fold    the triangle of the distance (peaks at r, a bounce off the centre
           at 2r) becomes the smooth triangle asin(a sin p) / asin(a), p =
           pi m / 2r, a = 1 - s: a = 1 is the triangle, a near nought is the
           sine; and the bounce becomes a pass through the centre, |g| to g
           by s. At Soft 1 the fold is r sin(pi m / 2r), the sine folder, which
           lifts a figure smaller than r by up to pi/2 (3.9 dB): it is alive
           below the radius, where the hard fold is not.
   Snap    each step's riser n + 1/2 sign(u)|2u|^p, u the distance from the
           step's middle, p = 1 + 1/s: p = 2 at Soft 1 (flat in the middle of
           a step, a slope of 2 on the riser, no corner anywhere), the hard
           step as s goes to nought. */
struct Bend {
  int mirror = 0, limit = 0;
  double radius = 0.4, twist = 0, snap = 0, soft = 0;  // snap: the step, as Plane::Shape holds it
  bool linear = false, linearAfter = false;
  double sx = 1, sy = 1, shear = 0;                     // the matrix in front, as Plane::step has it
  bool nonlinear() const { return mirror != 0 || limit != 0 || twist != 0 || snap > 0; }
};

// The Plane's matrix, Scale X and Y and Shear, as Plane::step runs it in front of the bend.
inline void linearPoint(const Bend& b, double& x, double& y) {
  if (!b.linear) return;
  const double sheared = x + b.shear * y;
  x = b.sx * sheared; y = b.sy * y;
}

inline double softAbs(double x, double e) { return x * std::tanh(x / e); }
inline double softStep(double v, double s) {
  const double n = jsRoundP(v), u = v - n, p = 1 + 1 / s;
  return n + 0.5 * (u < 0 ? -1 : 1) * std::pow(std::fabs(2 * u), p);
}

inline void bendPoint(const Bend& b, double& x, double& y) {
  const double s = b.soft, e = 0.1 * s;
  if (b.mirror & 1) x = s > 0 ? softAbs(x, e) : std::fabs(x);
  if (b.mirror & 2) y = s > 0 ? softAbs(y, e) : std::fabs(y);
  if (b.twist != 0) {
    double m = std::sqrt(x * x + y * y);
    if (s > 0) m = std::sqrt(m * m + e * e) - e;
    const double a = b.twist * m, c = std::cos(a), sn = std::sin(a);
    const double tx = x * c - y * sn;
    y = x * sn + y * c; x = tx;
  }
  if (b.limit != 0) {
    const double m = std::sqrt(x * x + y * y);
    if (m > 0) {
      const double r = b.radius;
      double to;
      if (b.limit == 1) {
        to = r * std::tanh(m / r);
        if (s > 0) to = (1 - s) * to + s * m / std::sqrt(1 + (m / r) * (m / r));
      } else if (s <= 0) {
        const double t = std::fmod(m, 2 * r); to = t <= r ? t : 2 * r - t;
      } else {
        const double a = std::fmax(1 - s, 1e-4), p = 3.14159265358979323846 * m / (2 * r);
        const double g = std::asin(a * std::sin(p)) / std::asin(a);
        to = r * ((1 - s) * std::fabs(g) + s * g);
      }
      const double k = to / m; x *= k; y *= k;
    }
  }
  if (b.snap > 0) {
    if (s > 0) { x = softStep(x / b.snap, s) * b.snap; y = softStep(y / b.snap, s) * b.snap; }
    else { x = jsRoundP(x / b.snap) * b.snap; y = jsRoundP(y / b.snap) * b.snap; }
  }
}

/* The Plane's oversampler, Plane::Oversampler's arithmetic exactly, over a
   bend handed to each step rather than the plane's current shape: one of
   these a voice is Each note's whole cost. `taps` are the core's lowpassTaps
   for the factor, shared. */
struct BendOS {
  static constexpr int kPer = 32;
  int factor = 2, n = 64, at = 0;
  std::array<double, kPer> inX {}, inY {};
  std::array<double, 128> upX {}, upY {};
  void clear() { at = 0; inX.fill(0); inY.fill(0); upX.fill(0); upY.fill(0); }
  void setFactor(int f) { if (f != factor) { factor = f; n = 32 * f; clear(); } }
  void step(const Bend& b, const std::vector<double>& c, double& x, double& y) {
    if (factor == 1) { bendPoint(b, x, y); return; }
    for (int k = kPer - 1; k > 0; k--) { inX[k] = inX[k - 1]; inY[k] = inY[k - 1]; }
    inX[0] = x; inY[0] = y;
    for (int p = 0; p < factor; p++) {
      double ux = 0, uy = 0;
      for (int k = 0; k < kPer; k++) {
        const double tap = c[static_cast<std::size_t>(p + k * factor)];
        ux += tap * inX[k]; uy += tap * inY[k];
      }
      double ox = ux * factor, oy = uy * factor;
      bendPoint(b, ox, oy);
      upX[at] = ox; upY[at] = oy;
      at = at + 1 == n ? 0 : at + 1;
    }
    double dx = 0, dy = 0;
    int j = at;
    for (int k = 0; k < n; k++) {
      j = j == 0 ? n - 1 : j - 1;
      dx += c[static_cast<std::size_t>(k)] * upX[j]; dy += c[static_cast<std::size_t>(k)] * upY[j];
    }
    x = dx; y = dy;
  }
};

/* ---------------------------------------------------------------- Space

   The linear moves, done to the stereo pair (X the left, Y the right, as the
   screen draws them), in this order:

   Width      the side (L - R)/2 times `width`, the mid (L + R)/2 kept: 0 is
              mono, 1 as it was, 1.5 wider. The mid never changes, so the
              mono sum is the same at any width.
   Turn/Spin  the figure turned by `turn` radians plus `spinHz` turns a
              second (its phase kept in the state). A turn is orthogonal, so
              the two ears' powers added are the same at any angle; but the
              mono sum is sqrt(2) times the figure's reach along the diagonal,
              so a mono figure (a line on the diagonal) turned 90 degrees is all
              side, silent in mono. `safe` folds the angle into plus or minus 45
              degrees (a triangle of it): over that range a turn of a mono line
              is a constant-power pan, -3 dB in mono at its ends, and a Spin
              swings between the speakers rather than through the phase flip.
              (A first try turned the mid alone and kept the side; on a wide
              figure the mid and side are correlated, so it changed the
              both-ear power and moved a still sound: study.py's first run.)
   Offset     the right `offsetMs` later than the left, read between samples:
              a line opens into an ellipse (a Haas delay). The mono sum is a
              comb, its first notch at 1 / (2 offset).
   Crossfeed  each channel gets `cross` of the other, low-passed at 700 Hz and
              0.3 ms late, as headphone crossfeed is; the pair divided by
              1 + cross. (A crossfeed of the plain other channel is Width
              in another unit - L + cR, R + cL is the mid times 1 + c and the
              side times 1 - c - so it is not a move of its own; study.py
              shows it.) */
struct SpaceSettings {
  double width = 1, turn = 0, spinHz = 0, offsetMs = 0, cross = 0;
  bool safe = false;
  bool on() const { return width != 1 || turn != 0 || spinHz != 0 || offsetMs != 0 || cross != 0; }
};

struct SpaceState {
  static constexpr int kLine = 2048;  // 42 ms at 48 kHz: past the 20 ms an offset may take
  std::array<double, kLine> lineR {}, lineXL {}, lineXR {};
  int w = 0;
  double spin = 0, lpL = 0, lpR = 0;
};

inline double readBack(const std::array<double, SpaceState::kLine>& l, int w, double back) {
  const int i = static_cast<int>(std::floor(back));
  const double f = back - i;
  const auto at = [&](int k) { return l[static_cast<std::size_t>(((w - k) % SpaceState::kLine + SpaceState::kLine) % SpaceState::kLine)]; };
  return at(i) * (1 - f) + at(i + 1) * f;
}

inline void spaceStep(const SpaceSettings& p, SpaceState& st, double rate, double& x, double& y) {
  constexpr double kTwoPiP = 6.283185307179586;
  if (p.width != 1) { const double m = (x + y) / 2, s = (x - y) / 2 * p.width; x = m + s; y = m - s; }
  const double ang = p.turn + kTwoPiP * st.spin;
  if (p.spinHz != 0) { st.spin += p.spinHz / rate; st.spin -= std::floor(st.spin); }
  if (ang != 0) {
#ifdef PROTO_SAFE_SWING
    /* safe (the reading recommended): the Turn held within +-45 degrees, and a Spin a smooth swing of
       +-45 degrees at its rate, with no corner in the angle, so it makes no sidebands past its rate.
       Built as a renderer of its own (render_swing), so the first safe reading's renders stand. */
    constexpr double kQ = 3.14159265358979323846 / 4;
    const double a = !p.safe ? ang
        : std::fmax(-kQ, std::fmin(kQ, p.turn + (p.spinHz != 0 ? kQ * std::sin(kTwoPiP * st.spin) : 0)));
#else
    // safe, as first tried: the angle folded into +-45 degrees, a triangle of it (corners at the folds)
    const double a = p.safe ? std::asin(std::sin(2 * ang)) / 2 : ang;
#endif
    const double c = std::cos(a), sn = std::sin(a);
    const double tx = x * c - y * sn;
    y = x * sn + y * c; x = tx;
  }
  st.lineR[static_cast<std::size_t>(st.w)] = y;
  st.lineXL[static_cast<std::size_t>(st.w)] = x;
  if (p.offsetMs != 0) y = readBack(st.lineR, st.w, p.offsetMs * rate / 1000);
  st.lineXR[static_cast<std::size_t>(st.w)] = y;
  if (p.cross != 0) {
    const double a = 1 - std::exp(-kTwoPiP * 700 / rate), back = 0.3 * rate / 1000;
    st.lpL += a * (readBack(st.lineXL, st.w, back) - st.lpL);
    st.lpR += a * (readBack(st.lineXR, st.w, back) - st.lpR);
    const double nx = (x + p.cross * st.lpR) / (1 + p.cross), ny = (y + p.cross * st.lpL) / (1 + p.cross);
    x = nx; y = ny;
  }
  st.w = (st.w + 1) % SpaceState::kLine;
}

/* ---------------------------------------------------------------- the harness's question

   PROTO_MODE    chord (the default: the Plane after the voices, as today) or each
   PROTO_SOFT    0 to 1
   PROTO_SPACE   width,turn_degrees,spin_hz,offset_ms,cross,safe
   PROTO_LINEAR_AFTER  1: Scale and Shear after the bend rather than in front (where
                 they would go if they moved to Space), for what that does to old setups */
struct Config {
  bool each = false, linearAfter = false;
  double soft = 0;
  SpaceSettings space;
};
inline const Config& config() {
  static const Config c = [] {
    Config k;
    if (const char* m = std::getenv("PROTO_MODE")) k.each = std::strcmp(m, "each") == 0;
    if (const char* s = std::getenv("PROTO_SOFT")) k.soft = std::atof(s);
    if (const char* l = std::getenv("PROTO_LINEAR_AFTER")) k.linearAfter = std::atoi(l) != 0;
    if (const char* sp = std::getenv("PROTO_SPACE")) {
      double v[6] = { 1, 0, 0, 0, 0, 0 };
      std::string t(sp);
      std::size_t i = 0, at = 0;
      while (i < 6 && at <= t.size()) {
        const std::size_t e = t.find(',', at);
        v[i++] = std::atof(t.substr(at, e == std::string::npos ? std::string::npos : e - at).c_str());
        if (e == std::string::npos) break;
        at = e + 1;
      }
      k.space.width = v[0]; k.space.turn = v[1] * 3.14159265358979323846 / 180; k.space.spinHz = v[2];
      k.space.offsetMs = v[3]; k.space.cross = v[4]; k.space.safe = v[5] != 0;
    }
    return k;
  }();
  return c;
}

}  // namespace proto
