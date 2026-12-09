// The Rotary (8 Dec, the owner's, after the rotary speaker's study:
// web/docs/rotary-speaker.md, web/docs/listening/rotary/): a rotary speaker, a
// horn over 800 Hz and a drum under it, each spun by a rotor of its own, as a
// module of the free rack for any sound. Built from the study's prototype
// (web/docs/listening/rotary/rotary.h), its arithmetic in the same order, with
// what the owner did not take left out: no amp (a drive is a module of its own,
// a follow-up), no spaced microphones (they fail the mono test), and no single
// input (the pair is a figure; summed, the bank lost 6 to 10 dB in a third of an
// octave). As Space's (space.h): its settings handed in, its state an instance
// held by whoever runs it - the rotors and where they are read, ticked once a
// sample, and each pair's cabinets, stepped - and nothing allocated after it is
// made.
//
// In the order the sound goes through it:
//
// The pair   each channel into a cabinet of its own, both on one pair of rotors,
//            the left heard by the left microphone and the right by the right:
//            two cabinets on one motor.
// Crossover  800 Hz, second order each way (Linkwitz-Riley, the horn's side
//            turned over): the passive network's 12 dB an octave, summing to an
//            allpass (Henricksen, 1981).
// Horn       a line read where the geometry says - the horn's mouth on a circle
//            of 0.2 m about the rotor, each path's distance over 343 m/s, so the
//            Doppler is r w / c by construction (Smith, Serafin, Abel and Berners,
//            DAFx-02) - at the mouth and three images of it (the back wall and
//            the sides), each its own Doppler. Each path's level and brightness
//            follow the angle between where the horn points and the microphone: a
//            floor of half and a cardioid over it, a one-pole lowpass from 16 kHz
//            on axis to 2.5 kHz behind, and the fall with distance.
// Drum       the band under the crossover split again at 200 Hz (fourth order,
//            the two halves in phase): under it nothing moves; over it a swing
//            with the drum's angle (a floor of a quarter) and a delay moving by
//            0.08 ms, almost no Doppler; one reflection off the back wall, half a
//            turn out.
// Rotors     two, each a speed chasing its target exponentially, a time constant
//            up and another down, the drum's four times the horn's: the horn at a
//            new speed in about a second and a half, the drum five or six seconds
//            behind. The speeds are a measured Leslie 147's (0.80 and 6.70 Hz the
//            horn, 0.67 and 5.70 the drum); Speed between them on a log scale.
// Mics       at plus and minus Width x 60 degrees round the cabinet, 1 m out,
//            coincident: both channels read at the front microphone's distances,
//            so they carry one Doppler and their sum has no moving comb, each
//            weighted by the horn's directivity towards its own side.
//
// The geometry is worked out every kRotaryControl samples and walked between:
// two thirds of a millisecond at 48 kHz, 1.6 degrees of the horn at full speed.

#pragma once

#include <array>
#include <cmath>
#include <vector>

namespace scope {

inline constexpr double kRotaryPi = 3.14159265358979323846;
inline constexpr double kRotarySound = 343.0;  // m/s, air at 20 C
inline constexpr int kRotaryControl = 32;
inline constexpr int kRotaryFaceTable = 64;
inline constexpr int kRotaryPaths = 4;          // the mouth and three images
/* The microphones' widest: plus and minus 60 degrees round the cabinet, the most
   the mono test passes (the study: 90 degrees lost 3.1 dB in mono, 60 1.76). */
inline constexpr double kRotaryWidest = kRotaryPi / 3;

struct RotarySettings {
  double mix = 0;        // the dry pair against the speaker's, nought to one
  double speed = 0;      // nought chorale, one tremolo
  double width = 0.75;   // the microphones at plus and minus width x 60 degrees
  bool brake = false;    // both rotors' target nought: they coast down and stop where they are
  bool asked() const { return mix > 0; }
};

/* The model's numbers, kept apart from the face's so the measures can hand it a
   known-wrong one and see their check go red (core/tests/pieces/rotary.py); the
   instrument plays kRotaryModel. Each one's source is the design's first table. */
struct RotaryModel {
  double hornSlow = 0.80, hornFast = 6.70;  // Hz, measured (Fisher's 147: 48 and 400 rpm)
  double drumSlow = 0.67, drumFast = 5.70;  // Hz, the same (40 and 342 rpm)
  double hornRise = 0.60, hornFall = 0.40;  // s, time constants, fitted to the measured and factory ramps
  double drumRise = 2.40, drumFall = 1.50;
  double hornR = 0.20;                      // m, a model choice (none is published)
  double micD = 1.0;                        // m
  double xover = 800, split = 200;          // Hz
  double drumMs = 0.08;                     // the drum's delay excursion
  double hornFloor = 0.5, drumFloor = 0.25;
  double reflect = 0.45, drumReflect = 0.15;
  double back = 0.25, side = 0.38;          // m, the walls from the horn's axis
  // The parts, for the measures: each off is the study's ladder's rung without it.
  bool doppler = true, level = true, drum = true, reflections = true, horn = true;
  // Known-wrong, for the measures' nulls only.
  bool pointInward = false, noSplit = false;
};
inline const RotaryModel kRotaryModel {};

namespace rotary_detail {

struct Biquad {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  double step(double x) { const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; }
  void clear() { z1 = z2 = 0; }
  static Biquad lowpass(double f, double q, double rate) {
    const double w = 2 * kRotaryPi * f / rate, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al;
    Biquad b; b.b0 = (1 - c) / 2 / a0; b.b1 = (1 - c) / a0; b.b2 = b.b0; b.a1 = -2 * c / a0; b.a2 = (1 - al) / a0; return b;
  }
  // The second-order allpass a fourth-order Linkwitz-Riley pair sums to.
  static Biquad allpass(double f, double q, double rate) {
    const double w = 2 * kRotaryPi * f / rate, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al;
    Biquad b; b.b0 = (1 - al) / a0; b.b1 = -2 * c / a0; b.b2 = 1; b.a1 = b.b1; b.a2 = b.b0; return b;
  }
};

// A first-order section by the bilinear transform.
struct OnePole {
  double b0 = 1, b1 = 0, a1 = 0, z = 0;
  double step(double x) { const double y = b0 * x + z; z = b1 * x - a1 * y; return y; }
  static OnePole make(double f, double rate, bool high) {
    const double k = std::tan(kRotaryPi * f / rate);
    OnePole p; p.a1 = (k - 1) / (k + 1);
    if (high) { p.b0 = 1 / (k + 1); p.b1 = -p.b0; } else { p.b0 = k / (k + 1); p.b1 = p.b0; }
    return p;
  }
};

struct Line {
  std::vector<double> x;
  int w = 0, mask = 0;
  void make(int atLeast) { int n = 1; while (n < atLeast) n <<= 1; x.assign(static_cast<std::size_t>(n), 0.0); mask = n - 1; w = 0; }
  void clear() { std::fill(x.begin(), x.end(), 0.0); w = 0; }
  void push(double v) { x[static_cast<std::size_t>(w)] = v; w = (w + 1) & mask; }
  // The four Lagrange weights for a delay (the newest pushed is one ago), held to two at least.
  struct Tap { int i; double c0, c1, c2, c3; };
  static Tap tap(double d) {
    if (d < 2) d = 2;
    const int i = static_cast<int>(d);
    const double f = d - i;
    return { i, -f * (f - 1) * (f - 2) / 6, (f + 1) * (f - 1) * (f - 2) / 2, -(f + 1) * f * (f - 2) / 2, (f + 1) * f * (f - 1) / 6 };
  }
  double read(const Tap& t) const {
    const auto at = [&](int k) { return x[static_cast<std::size_t>((w - k) & mask)]; };
    return t.c0 * at(t.i - 1) + t.c1 * at(t.i) + t.c2 * at(t.i + 1) + t.c3 * at(t.i + 2);
  }
  // Between two samples in a straight line: for the drum, whose band ends at 800 Hz, where it loses 0.01 dB.
  double readLinear(double d) const {
    if (d < 1) d = 1;
    const int i = static_cast<int>(d);
    const double f = d - i;
    const double a = x[static_cast<std::size_t>((w - i) & mask)], b = x[static_cast<std::size_t>((w - i - 1) & mask)];
    return a + f * (b - a);
  }
};

// A value's walk over a control block: where it is, and what it adds each sample.
struct Ramp {
  double v = 0, dv = 0;
  void to(double target, bool snap) { if (snap) { v = target; dv = 0; } else dv = (target - v) / kRotaryControl; }
  void next() { v += dv; }
};

}  // namespace rotary_detail

/* What a rate and the model give every instance alike, made once by whoever
   runs them (a rack has one rate): the delays' bases, the levels' normal, the
   glide and the lowpass's table, so the block's work has no exp or pow in it
   and an instance's state is small enough to copy each sample. */
struct RotaryConst {
  double rate = 48000;
  double base = 0, dBase = 0, dReflDelay = 0, hornNorm = 1, drumNorm = 1, glide = 0;
  std::array<double, kRotaryFaceTable + 2> coefOf {};
};

/* An instance's rotors and where its cabinets are read: ticked once a sample,
   whatever pairs it is stepped on. Plain values, so a rack can copy it. */
struct RotaryState {
  double hornHz = 0, drumHz = 0, hornAngle = 0, drumAngle = kRotaryPi / 3;
  double mixAt = 0, widthAt = 0.75;
  int count = 0;
  bool fresh = true;     // the next tick lands the rotors at their speeds and the geometry where it is
  bool live = false;     // stepped this sample: asked, or its Mix still gliding to nought
  std::array<std::array<rotary_detail::Ramp, 2>, kRotaryPaths> hDelay {}, hGain {}, hCoef {};
  std::array<rotary_detail::Ramp, 2> dDelay {}, dGain {}, dReflGain {};
};

// One channel's cabinet: the crossover, the drum's split, and the two lines the rotors are read from.
struct RotaryCabinet {
  rotary_detail::OnePole lpA, lpB, hpA, hpB;
  std::array<rotary_detail::Biquad, 2> slp;
  rotary_detail::Biquad sap;
  rotary_detail::Line horn, drum;
  std::array<double, kRotaryPaths> lowpass {};
};
// A pair's: a cabinet a channel, made with the instance at the rate.
struct RotaryCabinets {
  std::array<RotaryCabinet, 2> cab;
  void make(double rate, const RotaryModel& m = kRotaryModel) {
    using namespace rotary_detail;
    const double far = (m.micD + 2 * (m.back + m.side) + 2 * m.hornR + 0.5) / kRotarySound * rate;
    for (auto& c : cab) {
      c = RotaryCabinet();
      c.lpA = OnePole::make(m.xover, rate, false); c.lpB = c.lpA;
      c.hpA = OnePole::make(m.xover, rate, true); c.hpB = c.hpA;
      for (auto& b : c.slp) b = rotary_detail::Biquad::lowpass(m.split, std::sqrt(0.5), rate);
      c.sap = rotary_detail::Biquad::allpass(m.split, std::sqrt(0.5), rate);
      c.horn.make(static_cast<int>(far) + 8);
      c.drum.make(static_cast<int>((2 * m.back + 0.6) / kRotarySound * rate + m.drumMs * rate / 1000 * 2) + 16);
    }
  }
  // From silence, in place.
  void clear() {
    for (auto& c : cab) {
      c.lpA.z = c.lpB.z = c.hpA.z = c.hpB.z = 0;
      for (auto& b : c.slp) b.clear();
      c.sap.clear();
      c.horn.clear(); c.drum.clear();
      c.lowpass.fill(0);
    }
  }
};

namespace rotary_detail {

inline double clamp01(double v) { return v < 0 ? 0 : v > 1 ? 1 : (std::isfinite(v) ? v : 0); }
inline double hornTarget(const RotaryModel& m, double u) { return m.hornSlow * std::pow(m.hornFast / m.hornSlow, u); }
inline double drumTarget(const RotaryModel& m, double u) { return m.drumSlow * std::pow(m.drumFast / m.drumSlow, u); }
// The horn's facing towards a point: nought behind, one on its axis.
inline double facing(double ux, double uy, double dx, double dy) {
  const double n = std::sqrt(dx * dx + dy * dy);
  return 0.5 * (1 + (ux * dx + uy * dy) / n);
}
/* Each path's delay (samples), level and lowpass coefficient, for the horn at th,
   judged from a microphone at angle mic and with its distance from the front one
   (the pair is coincident). `norm` the levels' normal, `coefOf` nullptr for the
   unnormed levels alone (rotaryMake's sum). */
inline void pathsAt(const RotaryModel& m, double rate, double th, double mic, double norm, const double* coefOf,
                    std::array<double, kRotaryPaths>& delay, std::array<double, kRotaryPaths>& gain, std::array<double, kRotaryPaths>& coef) {
  const double r = m.hornR, D = m.micD;
  const double px = r * std::cos(th), py = r * std::sin(th);
  double ux = std::cos(th), uy = std::sin(th);
  if (m.pointInward) { ux = -ux; uy = -uy; }
  const double mx = D * std::cos(mic), my = D * std::sin(mic);
  const double fx = D, fy = 0;
  struct Src { double x, y, ux, uy, k; };
  const auto images = [&](double ax, double ay, double bx, double by, Src* out) {
    out[0] = { ax, ay, bx, by, 1 };
    out[1] = { -2 * m.back - ax, ay, -bx, by, m.reflect };   // the back wall
    out[2] = { ax, 2 * m.side - ay, bx, -by, m.reflect };    // the left side
    out[3] = { ax, -2 * m.side - ay, bx, -by, m.reflect };   // the right side
  };
  Src src[kRotaryPaths], still[kRotaryPaths];
  images(px, py, ux, uy, src);
  images(0, 0, ux, uy, still);  // without the Doppler, each path's distance is its image of the axis
  for (int p = 0; p < kRotaryPaths; p++) {
    const Src& q = src[p];
    const Src& d0 = m.doppler ? q : still[p];
    const double dist = std::sqrt((fx - d0.x) * (fx - d0.x) + (fy - d0.y) * (fy - d0.y));
    const bool on = p == 0 || m.reflections;
    const double face = facing(q.ux, q.uy, mx - q.x, my - q.y);
    const double lev = m.level ? m.hornFloor + (1 - m.hornFloor) * face : 1;
    const double near = m.level ? D / std::sqrt((mx - q.x) * (mx - q.x) + (my - q.y) * (my - q.y)) : 1;
    const auto at = static_cast<std::size_t>(p);
    delay[at] = dist / kRotarySound * rate;
    gain[at] = on ? q.k * lev * near * norm : 0;
    if (m.level && coefOf) {
      const double f = face * kRotaryFaceTable;
      const int i = static_cast<int>(f);
      coef[at] = coefOf[i] + (f - i) * (coefOf[i + 1] - coefOf[i]);
    } else coef[at] = 1;
  }
}

}  // namespace rotary_detail

/* The constants at a rate: the lowpass's table, and the levels' normal over a
   turn, so the speaker is as loud as what went in, on the mean (the horn's paths
   summed as powers, a few milliseconds apart; the drum's one swing as a level). */
inline RotaryConst rotaryConst(double rate, const RotaryModel& m = kRotaryModel) {
  using namespace rotary_detail;
  RotaryConst st;
  st.rate = rate;
  st.base = (m.micD - m.hornR) / kRotarySound * rate - 2;   // the nearest the direct path comes, less two samples
  st.dBase = 2 + m.drumMs * rate / 1000;
  st.dReflDelay = (2 * m.back) / kRotarySound * rate;
  st.glide = 1 - std::exp(-1 / (0.020 * rate));
  for (int k = 0; k <= kRotaryFaceTable + 1; k++) {
    const double face = std::fmin(1.0, static_cast<double>(k) / kRotaryFaceTable);
    const double fc = 2500 * std::pow(16000 / 2500.0, face);
    st.coefOf[static_cast<std::size_t>(k)] = 1 - std::exp(-2 * kRotaryPi * std::fmin(fc, 0.45 * rate) / rate);
  }
  double hs = 0, ds = 0;
  const int n = 360;
  for (int k = 0; k < n; k++) {
    const double th = 2 * kRotaryPi * k / n;
    std::array<double, kRotaryPaths> d {}, g {}, c {};
    pathsAt(m, rate, th, 0, 1, nullptr, d, g, c);
    for (const double v : g) hs += v * v;
    ds += m.drumFloor + (1 - m.drumFloor) * 0.5 * (1 + std::cos(th));
  }
  st.hornNorm = std::sqrt(n / hs);
  st.drumNorm = n / ds;
  return st;
}

/* A sample of the instance: the glides walked, the rotors chased and turned, and
   every kRotaryControl samples the geometry worked out for both microphones and
   walked towards. `speedPush` is a routing on Speed in the knob's own units (one
   the whole travel), `mixPush` one on the Mix. A Mix at nought and still is not
   live: the rack skips the speaker, to the bit, and its rotors stop where they
   are until it is asked again. */
inline void rotaryTick(const RotarySettings& s, RotaryState& st, const RotaryConst& k0, double speedPush = 0, double mixPush = 0,
                       const RotaryModel& m = kRotaryModel) {
  using namespace rotary_detail;
  const double mix = clamp01(s.mix + mixPush);
  const double width = clamp01(s.width);
  if (st.fresh) { st.mixAt = mix; st.widthAt = width; }
  const auto walk = [&](double& at, double to) { at += (to - at) * k0.glide; if (std::fabs(to - at) < 1e-9) at = to; };
  walk(st.mixAt, mix); walk(st.widthAt, width);
  st.live = mix > 0 || st.mixAt > 0;
  if (!st.live) return;
  if (st.count == 0) {
    const double dt = kRotaryControl / k0.rate;
    const double u = clamp01(s.speed + speedPush);
    const double ht = s.brake ? 0 : hornTarget(m, u), dtg = s.brake ? 0 : drumTarget(m, u);
    if (st.fresh) { st.hornHz = ht; st.drumHz = dtg; }
    const auto chase = [&](double& hz, double to, double rise, double fall) {
      const double tau = to > hz ? rise : fall;
      hz += (to - hz) * (1 - std::exp(-dt / tau));
      if (std::fabs(to - hz) < 1e-9) hz = to;
    };
    chase(st.hornHz, ht, m.hornRise, m.hornFall);
    chase(st.drumHz, dtg, m.drumRise, m.drumFall);
    st.hornAngle += 2 * kRotaryPi * st.hornHz * dt; st.hornAngle -= 2 * kRotaryPi * std::floor(st.hornAngle / (2 * kRotaryPi));
    st.drumAngle += 2 * kRotaryPi * st.drumHz * dt; st.drumAngle -= 2 * kRotaryPi * std::floor(st.drumAngle / (2 * kRotaryPi));
    const double half = st.widthAt * kRotaryWidest;
    const double mics[2] = { half, -half };
    for (int k = 0; k < 2; k++) {
      std::array<double, kRotaryPaths> d {}, g {}, c {};
      pathsAt(m, k0.rate, st.hornAngle, mics[k], k0.hornNorm, k0.coefOf.data(), d, g, c);
      for (int p = 0; p < kRotaryPaths; p++) {
        const auto at = static_cast<std::size_t>(p);
        st.hDelay[at][static_cast<std::size_t>(k)].to(d[at] - k0.base, st.fresh);
        st.hGain[at][static_cast<std::size_t>(k)].to(g[at], st.fresh);
        st.hCoef[at][static_cast<std::size_t>(k)].to(c[at], st.fresh);
      }
      // The drum: its swing towards this microphone, and its delay, the front's.
      const double rel = st.drumAngle - mics[k];
      const double lev = m.drumFloor + (1 - m.drumFloor) * 0.5 * (1 + std::cos(rel));
      const double lev2 = m.drumFloor + (1 - m.drumFloor) * 0.5 * (1 + std::cos(rel + kRotaryPi));
      st.dGain[static_cast<std::size_t>(k)].to(lev * k0.drumNorm, st.fresh);
      st.dReflGain[static_cast<std::size_t>(k)].to(m.reflections ? m.drumReflect * lev2 * k0.drumNorm : 0, st.fresh);
      st.dDelay[static_cast<std::size_t>(k)].to(k0.dBase + (m.doppler ? m.drumMs * k0.rate / 1000 * std::sin(st.drumAngle) : 0), st.fresh);
    }
    st.fresh = false;
  }
  st.count = (st.count + 1) % kRotaryControl;
  for (auto& path : st.hDelay) for (auto& r : path) r.next();
  for (auto& path : st.hGain) for (auto& r : path) r.next();
  for (auto& path : st.hCoef) for (auto& r : path) r.next();
  for (int k = 0; k < 2; k++) {
    st.dDelay[static_cast<std::size_t>(k)].next(); st.dGain[static_cast<std::size_t>(k)].next(); st.dReflGain[static_cast<std::size_t>(k)].next();
  }
}

/* A pair through the speaker, in place, where the instance's tick left it. Each
   channel in its own cabinet; both read at one delay a path, so the Lagrange
   weights are worked out once. */
inline void rotaryStep(const RotaryState& st, const RotaryConst& k0, RotaryCabinets& p, double& x, double& y, const RotaryModel& m = kRotaryModel) {
  using namespace rotary_detail;
  const double in[2] = { x, y };
  double out[2] = { 0, 0 }, lo[2];
  for (int k = 0; k < 2; k++) {
    RotaryCabinet& c = p.cab[static_cast<std::size_t>(k)];
    lo[k] = c.lpB.step(c.lpA.step(in[k]));
    c.horn.push(-c.hpB.step(c.hpA.step(in[k])));
  }
  for (int q = 0; q < kRotaryPaths; q++) {
    const auto at = static_cast<std::size_t>(q);
    const Line::Tap t = Line::tap(st.hDelay[at][0].v);
    for (int k = 0; k < 2; k++) {
      RotaryCabinet& c = p.cab[static_cast<std::size_t>(k)];
      const double v = c.horn.read(t);
      double& z = c.lowpass[at];
      z += st.hCoef[at][static_cast<std::size_t>(k)].v * (v - z);
      if (m.horn) out[k] += st.hGain[at][static_cast<std::size_t>(k)].v * z;
    }
  }
  for (int k = 0; k < 2; k++) {
    RotaryCabinet& c = p.cab[static_cast<std::size_t>(k)];
    if (!m.drum) { out[k] += lo[k]; continue; }
    double under, over;
    if (m.noSplit) { under = 0; over = lo[k]; }
    // The upper half as the allpass less the lower: the fourth-order highpass to rounding, a biquad cheaper.
    else { under = c.slp[1].step(c.slp[0].step(lo[k])); over = c.sap.step(lo[k]) - under; }
    c.drum.push(over);
    const auto kk = static_cast<std::size_t>(k);
    const double d = st.dDelay[kk].v, gr = st.dReflGain[kk].v;
    out[k] += under + st.dGain[kk].v * c.drum.readLinear(d) + (gr != 0 ? gr * c.drum.readLinear(d + k0.dReflDelay) : 0);
  }
  x = (1 - st.mixAt) * x + st.mixAt * out[0];
  y = (1 - st.mixAt) * y + st.mixAt * out[1];
}

}  // namespace scope
