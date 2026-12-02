// The loop study's prototypes (2 Dec): ways the picture could act back on the
// sound, heard in the whole instrument through a patched copy of the core
// (build.py), never in core/include.
//
//   Memory     what the Picture's Memory pushes. Today the old Plane Twist
//              (matrix.h's kStageBundles). PROTO_MEM diverts that push:
//              "nothing", "type" (the Plane type's own amount, where the type
//              is on: Spin's rate, Orbit's Ring, Crush's bits) or "swing" (a
//              swing of the pair's angle at Space's place, its depth the push).
//   Kinetics   the phosphor's fade law (picture.h's Phosphor::fade): bright
//              light fading fast and dim light lingering, as a real phosphor's
//              recombination does, heard back through Scan and the stage.
//   String     Scan String: what Scan reads drives a ring of masses on springs
//              that moves at a few hertz, and the table is the ring, not the
//              reading (scanned synthesis, Verplank, Mathews and Shaw).
//   Beam       the beam's speed limit: the drawn point cannot move faster than
//              a speed, in the plane, so a circle shrinks and a line bends.
//   Gravity    a well at the centre of the screen pulling a beam that has mass
//              and is tethered to the sound; what is heard is the sound plus
//              what the well adds, so at nought it is the sound to the bit.
//
// Each reads its settings from the environment once (a setup code has no field
// for a prototype). With no PROTO_ variable set every hook returns its input
// untouched, and study.py holds the copy to the core to the bit.
#pragma once

#include <array>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <string>

namespace proto {

constexpr double kPi = 3.14159265358979323846, kTau = 2 * kPi;

struct Config {
  std::string mem;          // "", "nothing", "type", "swing"
  double swingHz = 0.2;     // the swing's rate when Memory pushes its depth
  double kin = 0;           // Kinetics, nought to one
  double str = 0;           // Scan String, nought to one
  std::string fx;           // "", "beam", "gravity"
  double amt = 0;           // the Touch family's knob, nought to one
  bool each = false;        // on each Poly voice rather than on the pair
  double beamRef = 1600;    // the beam's speed at a knob of nought+, full scale a second
  double tetherHz = 900, tetherZeta = 0.2, wellR = 0.12, wellTop = 1.8;  // Gravity's
};

inline const Config& config() {
  static const Config c = [] {
    Config k;
    const auto num = [](const char* name, double& into) { if (const char* s = std::getenv(name)) into = std::atof(s); };
    if (const char* s = std::getenv("PROTO_MEM")) k.mem = s;
    num("PROTO_SWING_HZ", k.swingHz);
    num("PROTO_KIN", k.kin);
    num("PROTO_STRING", k.str);
    if (const char* s = std::getenv("PROTO_FX")) k.fx = s;
    num("PROTO_AMT", k.amt);
    if (const char* s = std::getenv("PROTO_WHERE")) k.each = std::strcmp(s, "each") == 0;
    num("PROTO_BEAM_REF", k.beamRef);
    num("PROTO_TETHER_HZ", k.tetherHz);
    num("PROTO_TETHER_ZETA", k.tetherZeta);
    num("PROTO_WELL_R", k.wellR);
    num("PROTO_WELL_TOP", k.wellTop);
    if (!(k.amt > 0)) k.fx.clear();
    return k;
  }();
  return c;
}

/* ---------------------------------------------------------------- Memory */

inline bool memDiverted() { return !config().mem.empty(); }
inline std::array<double, 2>& memNorm() { static std::array<double, 2> m { { 0, 0 } }; return m; }
// The twist slot's push as it arrives: kept as the memory's share (the push
// is the Picture amount times 0.3 times Memory, so a third of a tenth of it
// is the amount times Memory, nought to one), and what the twist itself gets.
inline double memTwist(int pair, double push) {
  if (!memDiverted()) return push;
  memNorm()[static_cast<std::size_t>(pair)] = std::fmax(0.0, std::fmin(1.0, push / 0.3));
  return 0;
}
inline double typePush(int pair) { return config().mem == "type" ? memNorm()[static_cast<std::size_t>(pair)] : 0; }

/* ---------------------------------------------------------------- Kinetics

   Today each cell is multiplied by keep = 1 - persistence a frame, so it
   halves every h = ln 2 / -ln keep frames whatever its brightness. A phosphor
   whose light comes from recombination fades as 1 / (1 + t / h) instead:
   bright light falls fast and dim light lingers, so a loud strike and a soft
   one end in the same faint ghost. Kinetics K blends the two, a frame being
   c <- c keep^(1-K) / (1 + K c / h): at one the hyperbola alone, which halves a
   full cell in the same h frames as today's law, and leaves a tenth halving
   in ten times that. */
inline double kinetics() { return config().kin; }
inline void kineticFade(float* cells, std::size_t n, double keep) {
  const double K = config().kin;
  const double h = keep > 0 && keep < 1 ? std::log(2.0) / -std::log(keep) : 1e9;
  const double lin = std::pow(keep, 1 - K);
  for (std::size_t i = 0; i < n; i++) {
    const double c = cells[i];
    cells[i] = static_cast<float>(c * lin / (1 + K * c / h));
  }
}

/* ---------------------------------------------------------------- Scan String

   Each layer's reading (256 points round Scan's circle) pulls a ring of 256
   masses towards it, each joined to its neighbours, and the table is made
   from the ring. The knob S loosens it: the pull's own frequency from 10 Hz
   to 1 Hz on a log scale and its damping from 0.7 of critical to 0.08, so at
   a little the ring follows a frame behind and at full it sloshes for a
   second or two after the picture moves. The neighbours' springs are a
   quarter of the pull's at the ring's lowest spatial harmonic, so harmonic n
   of the table sloshes at sqrt(1 + n^2 / 16) times the pull: the upper
   harmonics move faster than the fundamental, as a string's do. */
constexpr std::size_t kStringN = 256;
struct StringState {
  std::array<double, kStringN> x {}, v {}, out {};
  bool started = false;
};
inline std::array<StringState, 2>& strings() { static std::array<StringState, 2> s {}; return s; }
template <std::size_t N>
const std::array<double, N>& stringed(std::size_t layer, const std::array<double, N>& points, double elapsedMs) {
  static_assert(N == kStringN, "the ring has as many masses as Scan has points");
  const double S = config().str;
  if (!(S > 0)) return points;
  StringState& st = strings()[layer < 2 ? layer : 0];
  double mean = 0;
  for (double p : points) mean += p;
  mean /= N;
  if (!st.started) {
    for (std::size_t i = 0; i < N; i++) { st.x[i] = points[i] - mean; st.v[i] = 0; }
    st.started = true;
  }
  const double fk = 10 * std::pow(0.1, S), zeta = 0.7 * std::pow(0.12, S);
  const double wk = kTau * fk;
  const double wt = 0.25 * wk * N / kTau;  // the neighbours' springs: a quarter of the pull at harmonic one
  const double dtAll = std::fmin(0.25, std::fmax(0.0, elapsedMs) / 1000);
  const int sub = 48;
  const double dt = dtAll / sub;
  for (int k = 0; k < sub; k++) {
    for (std::size_t i = 0; i < N; i++) {
      const double left = st.x[(i + N - 1) % N], right = st.x[(i + 1) % N];
      const double a = wk * wk * (points[i] - mean - st.x[i]) + wt * wt * (left - 2 * st.x[i] + right) - 2 * zeta * wk * st.v[i];
      st.v[i] += a * dt;
    }
    for (std::size_t i = 0; i < N; i++) st.x[i] += st.v[i] * dt;
  }
  for (std::size_t i = 0; i < N; i++) st.out[i] = st.x[i] + mean;
  return st.out;
}

/* ---------------------------------------------------------------- Beam and Gravity

   Both act on a pair in the plane - the voice's own in Each note, the sum's
   (Mono, Dyad, or a Poly chord) where the Plane bends - four times a sample on
   the input interpolated, averaged back down, which is a crude oversampler
   whose cost and aliasing study.py measures.

   Beam: the drawn point chases the sound at no more than a speed. Knob x
   gives the speed beamRef (1/16)^x, full scale a second; at nought the beam
   is the sound. In the plane, so a circle faster than the limit is drawn
   smaller and round, and a line (both ears the same) is slewed to a triangle.

   Gravity: a beam of mass tethered to the sound by a spring at tetherHz,
   damped at tetherZeta, and pulled to the screen's centre by a softened
   inverse square of reach wellR. At the centre the well's stiffness is
   (wellTop x)^2 times the tether's. What is heard is the sound plus the
   difference between that beam and the same beam with no well, so the
   tether's own lag is never heard and at nought nothing is. */
struct FxState {
  double bx = 0, by = 0;              // the beam
  double px = 0, py = 0, pvx = 0, pvy = 0;  // Gravity's beam with the well
  double qx = 0, qy = 0, qvx = 0, qvy = 0;  // and without
  double lx = 0, ly = 0;              // the last input, for the interpolation
  bool started = false;
};
inline bool fxOn() { return !config().fx.empty(); }
inline bool perVoice() { return fxOn() && config().each; }
inline bool sumActive() { return (fxOn() && !config().each) || config().mem == "swing"; }

inline void fxStep(FxState& st, double rate, double& x, double& y) {
  const Config& k = config();
  if (!st.started) { st.bx = st.px = st.qx = st.lx = x; st.by = st.py = st.qy = st.ly = y; st.started = true; }
  constexpr int kOs = 4;
  const double dt = 1 / (rate * kOs);
  double ox = 0, oy = 0;
  if (k.fx == "beam") {
    const double most = k.beamRef * std::pow(1.0 / 16, k.amt) * dt;
    for (int s = 1; s <= kOs; s++) {
      const double ix = st.lx + (x - st.lx) * s / kOs, iy = st.ly + (y - st.ly) * s / kOs;
      const double dx = ix - st.bx, dy = iy - st.by, d = std::sqrt(dx * dx + dy * dy);
      if (d <= most) { st.bx = ix; st.by = iy; }
      else { st.bx += dx * most / d; st.by += dy * most / d; }
      ox += st.bx - ix; oy += st.by - iy;
    }
  } else {
    const double wc = kTau * k.tetherHz, z = k.tetherZeta;
    const double kw = std::pow(k.wellTop * k.amt * wc, 2);   // the well's stiffness at the centre
    const double e = k.wellR, G = kw * e * e * e;
    for (int s = 1; s <= kOs; s++) {
      const double ix = st.lx + (x - st.lx) * s / kOs, iy = st.ly + (y - st.ly) * s / kOs;
      const double r2 = st.px * st.px + st.py * st.py + e * e;
      const double pull = G / (r2 * std::sqrt(r2));
      st.pvx += (wc * wc * (ix - st.px) - 2 * z * wc * st.pvx - pull * st.px) * dt;
      st.pvy += (wc * wc * (iy - st.py) - 2 * z * wc * st.pvy - pull * st.py) * dt;
      st.px += st.pvx * dt; st.py += st.pvy * dt;
      st.qvx += (wc * wc * (ix - st.qx) - 2 * z * wc * st.qvx) * dt;
      st.qvy += (wc * wc * (iy - st.qy) - 2 * z * wc * st.qvy) * dt;
      st.qx += st.qvx * dt; st.qy += st.qvy * dt;
      ox += st.px - st.qx; oy += st.py - st.qy;
    }
  }
  st.lx = x; st.ly = y;
  // The sound itself plus what the beam or the well does to it, averaged
  // down: where neither does anything, the sound to the bit, not the
  // interpolation's half-sample lag.
  x += ox / kOs; y += oy / kOs;
}

// Each note: a Poly voice's heard pair.
inline void voiceStep(FxState& st, double rate, double& x, double& y) { fxStep(st, rate, x, y); }

// At the Plane's place on the pair: Memory's swing, then the Touch family on the sum.
struct SumState { FxState fx; };
inline void sumStep(SumState& st, int pair, double t, double rate, double& x, double& y) {
  const Config& k = config();
  if (k.mem == "swing") {
    const double angle = memNorm()[static_cast<std::size_t>(pair)] * kPi / 4 * std::sin(kTau * k.swingHz * t);
    if (angle != 0) {
      const double c = std::cos(angle), s = std::sin(angle);
      const double tx = x * c - y * s;
      y = x * s + y * c; x = tx;
    }
  }
  if (fxOn() && !k.each) fxStep(st.fx, rate, x, y);
}

}  // namespace proto
