// Scan String, the design study's two engines (3 Dec), heard in the whole
// instrument through a patched copy of the core (build.py), never in
// core/include.
//
//   ring    the loop study's prototype to the line (claude/loop-study,
//           web/docs/listening/loop-study/proto.h): 256 masses on springs,
//           48 substeps of symplectic Euler a picture frame.
//   modal   the same ring solved exactly, one harmonic at a time. The ring is
//           shift-invariant, so its spatial harmonics are independent damped
//           oscillators, harmonic k driven by the reading's harmonic k; and
//           the table keeps only harmonics 1 to 64, so 64 oscillators a layer
//           are the whole of what can be heard. Each is stepped once a frame
//           by its exact solution with the reading held over the frame.
//
// The knob's law, for modal, from the environment:
//   SS_S             the knob, nought to one; nought returns the reading untouched
//   SS_F0, SS_F1     the pull's frequency at nought and at full, hertz, log between
//   SS_Z0, SS_Z1     its damping, of critical, at nought and at full, log between
//   SS_T1, SS_TP     the neighbours' springs: T(S) = T1 * S^TP, so harmonic k's
//                    own frequency is the pull's times sqrt(1 + T k^2) and it
//                    settles at 1 / (1 + T k^2) of the reading's. TP = 0 is the
//                    prototype's constant T1 = 1/16.
//   SS_TK            instead of TP: the cutoff harmonic 1/sqrt(T) moves on a log
//                    scale from SS_TK at nought to 1/sqrt(T1) at full
//   SS_UP            the knob bent before the law reads it: u = S^UP (1 leaves it)
//   SS_DARK          "step" (the prototype: the ring steps on a dark reading too,
//                    relaxing towards flat) or "hold" (it steps only on a reading
//                    scanTables would take, so it holds with the table)
//   SS_SEED          "reading" (the prototype: the ring starts at rest on the
//                    reading) or "rest" (at rest where the reading would leave it)
//
// Round 2 (3 Dec, round2/), after the owner heard a tremolo in the middle:
//   SS_ZC, SS_ZU     (a) calm in the middle: every harmonic at SS_ZC of its own
//                    critical damping for u up to SS_ZU, then the damping falls on
//                    a log scale to the law's SS_Z1 at full (the pull's, as round 1)
//   SS_SWING         (b) swing on a note: a struck note lets the string swing
//                    (the law's own damping, round 1's) and it calms (SS_ZC of each
//                    harmonic's critical) while the chord is held, over SS_SWT of
//                    the pull's periods. Continuous: the decay rate is blended on a
//                    log scale, the state never touched.
//   SS_SWT           (b)'s release, in periods of the pull (default 2; round 2 uses 4)
//   SS_UMAP          the knob placed along the path by a table: u at every
//                    twentieth, 21 values comma-separated, straight between
//                    (round2/arc2.py makes them; it replaces SS_UP)
//   SS_KICK          the click check's null: from this frame on, the table is
//                    stepped by a tenth of its peak at the third harmonic
//   SS_ZF            (a2) calm above a rate: a harmonic ringing slower than SS_ZF
//                    hertz keeps the law's damping (round 1's), one ringing faster
//                    than twice that is held at SS_ZC of its own critical, and
//                    between, the decay rate moves on a log scale with the octave
//
// Round 3 (4 Dec, round3/), after the owner heard (a) and (b) as too still once held and round 1's
// motion as too quick and regular:
//   SS_ZOWN          each harmonic damped at the law's z of its own critical (a = z W) rather than
//                    the pull's (z w): every mode as lightly damped as every other, a constant Q
//   SS_SPREAD        (d) spread rates: harmonic k's frequency is multiplied by 2^(SS_SPREAD (g_k - 1/2)),
//                    g_k = frac(k phi + layer / e), the golden ratio's sequence, so no two modes sit at
//                    a simple ratio and the two hands' strings differ; SS_SPREAD in octaves
//   SS_WANDER        (e) wandering rate: the whole string's rate is multiplied by 2^(SS_WANDER d), d the
//                    picture's own slow drift - the reading's brightness (its harmonics' centroid),
//                    smoothed over SS_WTAU s, less the same smoothed four times slower, over its own
//                    running size, through tanh - so the rate follows how the figure changes, never
//                    a clock or noise; SS_WANDER in octaves either way
//   SS_WTAU          (e)'s smoothing, seconds (default 1.5)
//   SS_ZHZ           above this rate (Hz) a harmonic is held at SS_ZC of its own critical, at half of
//                    it the law's, log between with the octave (round 2's SS_ZF, but on the mode's own
//                    frequency after spread and wander)
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <string>

namespace sstring {

constexpr double kPi = 3.14159265358979323846, kTau = 2 * kPi;
constexpr std::size_t N = 256, K = 64;

struct Config {
  std::string law = "modal";
  double S = 0;
  double f0 = 10, f1 = 1, z0 = 0.7, z1 = 0.084, t1 = 1.0 / 16, tp = 0, tk = 0, up = 1;
  bool darkHold = false, seedRest = false;
  double zc = 0, zu = 1, swt = 2, zf = 0, kick = 0;
  std::array<double, 21> umap {};
  bool mapped = false;
  bool swing = false;
  bool zown = false;
  double spread = 0, wander = 0, wtau = 1.5, zhz = 0;
};

inline const Config& config() {
  static const Config c = [] {
    Config k;
    const auto num = [](const char* name, double& into) { if (const char* s = std::getenv(name)) into = std::atof(s); };
    if (const char* s = std::getenv("SS_LAW")) k.law = s;
    num("SS_S", k.S); num("SS_F0", k.f0); num("SS_F1", k.f1); num("SS_Z0", k.z0); num("SS_Z1", k.z1);
    num("SS_T1", k.t1); num("SS_UP", k.up); num("SS_TP", k.tp); num("SS_TK", k.tk);
    num("SS_ZC", k.zc); num("SS_ZU", k.zu); num("SS_SWT", k.swt); num("SS_ZF", k.zf); num("SS_KICK", k.kick);
    if (const char* s = std::getenv("SS_UMAP")) {
      std::size_t i = 0; char* end = nullptr;
      for (const char* p = s; i < 21 && *p; p = (*end == ',') ? end + 1 : end) { k.umap[i++] = std::strtod(p, &end); if (end == p) break; }
      k.mapped = i == 21;
    }
    if (const char* s = std::getenv("SS_SWING")) k.swing = std::strcmp(s, "1") == 0;
    if (const char* s = std::getenv("SS_ZOWN")) k.zown = std::strcmp(s, "1") == 0;
    num("SS_SPREAD", k.spread); num("SS_WANDER", k.wander); num("SS_WTAU", k.wtau); num("SS_ZHZ", k.zhz);
    if (const char* s = std::getenv("SS_DARK")) k.darkHold = std::strcmp(s, "hold") == 0;
    if (const char* s = std::getenv("SS_SEED")) k.seedRest = std::strcmp(s, "rest") == 0;
    return k;
  }();
  return c;
}

/* ---------------------------------------------------------------- the prototype, to the line */
struct RingState {
  std::array<double, N> x {}, v {}, out {};
  bool started = false;
};
inline std::array<RingState, 2>& rings() { static std::array<RingState, 2> s {}; return s; }

inline const std::array<double, N>& ring(std::size_t layer, const std::array<double, N>& points, double elapsedMs, double S) {
  RingState& st = rings()[layer < 2 ? layer : 0];
  double mean = 0;
  for (double p : points) mean += p;
  mean /= N;
  if (!st.started) {
    for (std::size_t i = 0; i < N; i++) { st.x[i] = points[i] - mean; st.v[i] = 0; }
    st.started = true;
  }
  const double fk = 10 * std::pow(0.1, S), zeta = 0.7 * std::pow(0.12, S);
  const double wk = kTau * fk;
  const double wt = 0.25 * wk * N / kTau;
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

/* ---------------------------------------------------------------- the modal string

   Harmonic k's displacement x (cosine and sine parts alike, which never mix)
   obeys x'' = w^2 (p - x) - w^2 T k'^2 x - 2 z w x', where k'^2 is the ring's
   own (N / 2pi)^2 (2 - 2 cos(2 pi k / N)), k^2 to within a per cent up to the
   64th, so the modal string is the prototype's ring term for term. With the
   reading held over the frame it rests at x* = p / (1 + T k'^2) and leaves it
   as a damped cosine at wd = sqrt(W^2 - a^2), W^2 = w^2 (1 + T k'^2), a = z w:
   stepped exactly, so it is stable at any frame, any frequency and any damping
   under critical, and costs four multiplies and adds a harmonic a frame. */
struct Coeffs { double e = 0, c = 0, s = 0, W2 = 0, a = 0, wd = 1, gain = 1; };
// How many readings the hook has stepped on, and how long it took: the cost.
struct Count { long frames = 0; double ns = 0; };
inline Count& count() { static Count c; return c; }

// Notes struck since the start (keyboard.h's noteOn, patched by build.py): (b)'s gate.
inline long& strikes() { static long n = 0; return n; }
inline void struck() { strikes()++; }

struct ModalState {
  std::array<double, K + 1> xa {}, xb {}, va {}, vb {};
  long seen = 0;      // the strikes this string has answered
  double swing = 0;   // (b): one just after a note, falling towards nought while it is held
  double cFast = 0, cSlow = 0, cSize = 0;   // (e): the reading's brightness, smoothed twice, and its drift's size
  double drift = 0;                         // (e): the rate's drift, -1 to 1
  std::array<double, N> out {};
  bool started = false;
};
inline std::array<ModalState, 2>& modals() { static std::array<ModalState, 2> s {}; return s; }

inline double knobT(const Config& k, double S) {
  if (k.tk > 0) {
    const double kc1 = 1 / std::sqrt(k.t1), kc = k.tk * std::pow(kc1 / k.tk, S);
    return 1 / (kc * kc);
  }
  return k.tp > 0 ? k.t1 * std::pow(S, k.tp) : k.t1;
}

inline const std::array<double, N>& modal(std::size_t layer, const std::array<double, N>& points, double elapsedMs, double knob) {
  const Config& k = config();
  double S = std::pow(knob, k.up);
  if (k.mapped) {
    const double x = std::fmin(1.0, std::fmax(0.0, knob)) * 20;
    const std::size_t i = std::min<std::size_t>(19, static_cast<std::size_t>(x));
    S = k.umap[i] + (x - i) * (k.umap[i + 1] - k.umap[i]);
  }
  ModalState& st = modals()[layer < 2 ? layer : 0];
  double mean = 0;
  for (double p : points) mean += p;
  mean /= N;
  // The reading's harmonics, as scanTables takes them.
  std::array<double, K + 1> pa {}, pb {};
  for (std::size_t h = 1; h <= K; h++) {
    double sa = 0, sb = 0;
    for (std::size_t i = 0; i < N; i++) {
      const double th = kTau * static_cast<double>(h * i % N) / N;
      sa += (points[i] - mean) * std::cos(th);
      sb += (points[i] - mean) * std::sin(th);
    }
    pa[h] = 2 * sa / N; pb[h] = 2 * sb / N;
  }
  const double dt = std::fmax(0.0, elapsedMs) / 1000;
  // (e): the reading's brightness, its harmonics 1 to 16's centroid by power, and how it drifts: smoothed
  // over wtau less smoothed over four times that, over the drift's own running size.
  if (k.wander > 0) {
    double num = 0, den = 0;
    for (std::size_t h = 1; h <= 16; h++) { const double p = pa[h] * pa[h] + pb[h] * pb[h]; num += h * p; den += p; }
    const double c = den > 1e-20 ? num / den : 1;
    if (!st.started) { st.cFast = st.cSlow = c; st.cSize = 0.05; }
    const double a1 = 1 - std::exp(-dt / k.wtau), a2 = 1 - std::exp(-dt / (4 * k.wtau)), a3 = 1 - std::exp(-dt / (8 * k.wtau));
    st.cFast += a1 * (c - st.cFast);
    st.cSlow += a2 * (st.cFast - st.cSlow);
    const double dev = st.cFast - st.cSlow;
    st.cSize += a3 * (dev * dev - st.cSize);
    st.drift = std::tanh(dev / std::sqrt(std::fmax(st.cSize, 1e-6)));
  }
  const double rate = k.wander > 0 ? std::pow(2.0, k.wander * st.drift) : 1;
  const double fk = k.f0 * std::pow(k.f1 / k.f0, S) * rate, z = k.z0 * std::pow(k.z1 / k.z0, S), T = knobT(k, S);
  const double w = kTau * fk;
  // Round 2's decay rate for harmonic k, whose undamped frequency is W: round 1's is the pull's z w,
  // shared by every harmonic, so the upper ones, faster, are the less damped. (a) holds each at zc of its
  // own critical (zc W) up to zu and moves on a log scale to round 1's at full; (b) moves between the two
  // by the swing, one just after a note and falling over swt of the pull's periods.
  if (k.swing) {
    if (st.seen != strikes()) { st.seen = strikes(); st.swing = 1; }
    else st.swing *= std::exp(-dt * fk / k.swt);
  }
  const auto decay = [&](double W) {
    const double law = k.zown ? z * W : z * w;
    if (k.zhz > 0) {
      const double r = std::fmin(1.0, std::fmax(0.0, std::log2(W / (kTau * k.zhz)) + 1));
      return std::exp(std::log(law) + r * (std::log(std::fmax(law, k.zc * W)) - std::log(law)));
    }
    if (k.swing) return std::exp(std::log(k.zc * W) + st.swing * (std::log(law) - std::log(k.zc * W)));
    if (k.zf > 0) {
      const double r = std::fmin(1.0, std::fmax(0.0, std::log2(W / (kTau * k.zf))));
      return std::exp(std::log(law) + r * (std::log(std::fmax(law, k.zc * W)) - std::log(law)));
    }
    if (k.zc > 0) {
      const double r = k.zu >= 1 ? 0 : std::fmin(1.0, std::fmax(0.0, (S - k.zu) / (1 - k.zu)));
      const double zl = k.z0 * std::pow(k.z1 / k.z0, S);  // round 1's at this u
      return std::exp(std::log(k.zc * W) + r * (std::log(zl * w) - std::log(k.zc * W)));
    }
    return law;
  };
  if (!st.started) {
    for (std::size_t h = 1; h <= K; h++) {
      const double kk = (N / kTau) * (N / kTau) * (2 - 2 * std::cos(kTau * h / N));
      const double g = k.seedRest ? 1 / (1 + T * kk) : 1;
      st.xa[h] = pa[h] * g; st.xb[h] = pb[h] * g; st.va[h] = st.vb[h] = 0;
    }
    st.started = true;
  }
  for (std::size_t h = 1; h <= K; h++) {
    const double kk = (N / kTau) * (N / kTau) * (2 - 2 * std::cos(kTau * h / N));
    double W2 = w * w * (1 + T * kk);
    if (k.spread > 0) {
      const double g = std::fmod(h * 0.6180339887498949 + (layer < 2 ? layer : 0) * 0.36787944117144233, 1.0);
      W2 *= std::pow(2.0, 2 * k.spread * (g - 0.5));
    }
    const double a = decay(std::sqrt(W2)), d2 = W2 - a * a;
    // The exact step, under, at or over critical: c is cos(wd t) or cosh, sn is sin(wd t) / wd or sinh / wh.
    double c, sn;
    if (d2 > 1e-9) { const double wd = std::sqrt(d2); c = std::cos(wd * dt); sn = std::sin(wd * dt) / wd; }
    else if (d2 < -1e-9) { const double wh = std::sqrt(-d2); c = std::cosh(wh * dt); sn = std::sinh(wh * dt) / wh; }
    else { c = 1; sn = dt; }
    const double e = std::exp(-a * dt);
    const double gain = 1 / (1 + T * kk);
    const auto step = [&](double p, double& x, double& v) {
      const double y0 = x - p * gain, v0 = v;
      x = p * gain + e * (y0 * c + (v0 + a * y0) * sn);
      v = e * (v0 * c - (W2 * y0 + a * v0) * sn);
    };
    step(pa[h], st.xa[h], st.va[h]);
    step(pb[h], st.xb[h], st.vb[h]);
  }
  for (std::size_t i = 0; i < N; i++) {
    double v = mean;
    for (std::size_t h = 1; h <= K; h++) {
      const double th = kTau * static_cast<double>(h * i % N) / N;
      v += st.xa[h] * std::cos(th) + st.xb[h] * std::sin(th);
    }
    st.out[i] = v;
  }
  if (k.kick > 0 && count().frames >= static_cast<long>(k.kick)) {
    double peak = 0;
    for (double v : st.out) peak = std::fmax(peak, std::fabs(v - mean));
    for (std::size_t i = 0; i < N; i++) st.out[i] += 0.1 * peak * std::cos(kTau * static_cast<double>(3 * i % N) / N);
  }
  return st.out;
}


inline bool dark(const std::array<double, N>& points) {
  double mean = 0, power = 0;
  for (double p : points) mean += p;
  mean /= N;
  for (double p : points) power += (p - mean) * (p - mean);
  return !(std::sqrt(power / N) > 1e-4);  // scanTables' kScanDark
}

template <std::size_t M>
const std::array<double, M>& stringed(std::size_t layer, const std::array<double, M>& points, double elapsedMs) {
  static_assert(M == N, "the string has as many points as Scan reads");
  const Config& k = config();
  if (!(k.S > 0)) return points;
  if (k.darkHold && dark(points)) return points;  // the table is held; so is the string
  count().frames++;
  return k.law == "ring" ? ring(layer, points, elapsedMs, k.S) : modal(layer, points, elapsedMs, k.S);
}

}  // namespace sstring
