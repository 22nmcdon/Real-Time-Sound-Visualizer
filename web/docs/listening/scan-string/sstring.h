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
#pragma once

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
};

inline const Config& config() {
  static const Config c = [] {
    Config k;
    const auto num = [](const char* name, double& into) { if (const char* s = std::getenv(name)) into = std::atof(s); };
    if (const char* s = std::getenv("SS_LAW")) k.law = s;
    num("SS_S", k.S); num("SS_F0", k.f0); num("SS_F1", k.f1); num("SS_Z0", k.z0); num("SS_Z1", k.z1);
    num("SS_T1", k.t1); num("SS_UP", k.up); num("SS_TP", k.tp); num("SS_TK", k.tk);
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
struct ModalState {
  std::array<double, K + 1> xa {}, xb {}, va {}, vb {};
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
  const double S = std::pow(knob, k.up);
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
  const double fk = k.f0 * std::pow(k.f1 / k.f0, S), z = k.z0 * std::pow(k.z1 / k.z0, S), T = knobT(k, S);
  const double w = kTau * fk, a = z * w, dt = std::fmax(0.0, elapsedMs) / 1000;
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
    const double W2 = w * w * (1 + T * kk), wd = std::sqrt(std::fmax(1e-12, W2 - a * a));
    const double e = std::exp(-a * dt), c = std::cos(wd * dt), s = std::sin(wd * dt);
    const double gain = 1 / (1 + T * kk);
    const auto step = [&](double p, double& x, double& v) {
      const double y0 = x - p * gain, v0 = v;
      x = p * gain + e * (y0 * c + (v0 + a * y0) / wd * s);
      v = e * (v0 * c - (W2 * y0 + a * v0) / wd * s);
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
  return st.out;
}

// How many readings the hook has stepped on, and how long it took: the cost.
struct Count { long frames = 0; double ns = 0; };
inline Count& count() { static Count c; return c; }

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
