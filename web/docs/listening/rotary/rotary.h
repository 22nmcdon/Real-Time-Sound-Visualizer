// The rotary speaker's prototype (8 Dec, a design study, web/docs/rotary-speaker.md).
// Not the core: written in the shape of the core's rack stages (scope/space.h) - its
// settings handed in, its state an instance held by whoever runs it, one tick a
// sample for what the rotors do and one step a pair for the sound - so that it can
// become a module of the free rack without being rewritten. Nothing here is read
// from a recording: every number is the research's (web/docs/research/rotary-and-
// organ.md), a factory figure, an enthusiast's, or a model choice, and the design
// says which.
//
// In the order the sound goes through it, as a Leslie's does:
//
// The pair  each channel through a cabinet of its own on one pair of rotors, the
//           left heard by the left microphone and the right by the right: two
//           Leslies on one motor. A Leslie has one input, and summing the pair into
//           it was tried first; but the instrument's pair draws a figure, and the
//           bank's sounds lose 6 to 10 dB in some third-octave bands summed
//           (rotary-speaker.md), so a single input coloured every sound and flattened
//           every figure to a line before the rotors turned it. `mono` keeps that
//           way, for the study.
// Amp       a power stage driven into a soft clip (tanh with a small bias for a
//           push-pull pair's mismatch, so a little second harmonic appears), at
//           twice the rate. Before the crossover, where the Leslie's amplifier is:
//           a chord's intermodulation, and a low note's harmonics sent up into the
//           horn and spun there. At Drive nought it is straight, but still run.
// Crossover 800 Hz, second order each way (Linkwitz-Riley, the horn's side turned
//           over), which is the passive network's 12 dB an octave and sums to an
//           allpass.
// Horn      a delay line read where the geometry says: the horn's mouth on a circle
//           of radius r about the rotor, each microphone's distance from it divided
//           by the speed of sound, so the Doppler shift is r w / c by construction.
//           Three image sources (the back wall and the two sides) each read the
//           same line at their own distances, so each reflection has its own
//           Doppler phase. Each path's level and brightness follow the angle
//           between where the horn points and the microphone (a floor of level and
//           a one-pole lowpass from 16 kHz on axis to 2.5 kHz behind), and fall
//           with distance.
// Drum      the band under the crossover split again at 200 Hz (fourth order, so
//           the two halves are in phase): under it nothing moves, as a woofer's
//           long waves go round the rotor; over it a level swing with the drum's
//           angle and a delay that moves by 0.08 ms at most, almost no Doppler.
//           One reflection off the back wall, half a turn out of phase.
// Rotors    two, each a speed that approaches its target exponentially with its
//           own time constant up and another down, the drum's four times the
//           horn's, so a change of speed is heard as the horn arriving and the
//           drum still on its way.
// Mics      two, at plus and minus (Width x 60) degrees round the cabinet (45 to
//           start), 1 m out. Coincident (the default): both read at the front microphone's
//           distances - one Doppler for both channels, so their sum has no moving
//           comb - and each weighted by the horn's directivity towards its own
//           side. Spaced: each at its own distances, which is a real pair's, and
//           not mono-safe.
//
// Everything geometric is worked out every kControl samples and walked between,
// which at 48 kHz is two thirds of a millisecond, 1.6 degrees of the horn at full
// speed (the research's 16 to 32 samples).

#pragma once

#include <array>
#include <cmath>
#include <vector>

namespace rotary {

inline constexpr double kPi = 3.14159265358979323846;
inline constexpr double kSound = 343.0;  // m/s, air at 20 C
inline constexpr int kControl = 32;   // 0.67 ms at 48 kHz: 1.6 degrees of the horn at full speed
inline constexpr int kFaceTable = 64;
inline constexpr int kPaths = 4;         // the direct path and three image sources
inline constexpr int kHalfTaps = 27;     // the amp's half-band filter (31 differed only over 18 kHz)
/* The microphones' widest: plus and minus 60 degrees round the cabinet, the most the
   mono test passes coincident (rotary-speaker.md: 90 lost 3.1 dB in mono, 67 2.1). */
inline constexpr double kWidest = kPi / 3;

struct Settings {
  // The face's.
  double mix = 1;           // the dry pair against the speaker, nought to one
  double speed = 0;         // nought chorale, one tremolo, between on a log scale of rate
  double speedPush = 0;     // a routing's push on the speed, added before the clamp
  bool brake = false;       // both rotors' target nought: they coast down and stop where they are
  double width = 0.75;      // the microphones at plus and minus width x kWidest: 45 degrees
  bool spaced = false;
  double drive = 0;         // the amp, nought (not run) to one
  double driveCurve = 0.75; // the gain as Drive to this power: so every 5 per cent changes a quiet sine (measures.py)
  double driveTop = 3;      // the amp's gain at Drive one: the most the click rule holds on the bank's loudest chord (rotary-speaker.md)

  // The model's: what the design names, kept settable so the study can try them and
  // the measures can feed each one a known-wrong value.
  double hornSlow = 0.80, hornFast = 6.70;  // Hz (Fisher's measured 147: 48 and 400 rpm)
  double drumSlow = 0.67, drumFast = 5.70;  // Hz (the same: 40 and 342 rpm)
  double hornRise = 0.60, hornFall = 0.40;  // s, time constants
  double drumRise = 2.40, drumFall = 1.50;
  double hornR = 0.20;                      // m, the mouth's radius: a model choice
  double micD = 1.0;                        // m
  double xover = 800, split = 200;          // Hz
  double drumMs = 0.08;                     // the drum's delay excursion, ms
  double hornFloor = 0.5, drumFloor = 0.25;
  double reflect = 0.45, drumReflect = 0.15;
  double back = 0.25, side = 0.38;          // m, the cabinet's walls from the horn's axis

  // The ladder's parts.
  bool doppler = true, level = true, drum = true, reflections = true;
  bool horn = true;          // off: the horn's band silent, for the drum's own measures
  // Known-wrong cases for the measures' nulls.
  bool pointInward = false;  // the horn pointing at the rotor's axis: level a half turn out
  bool noSplit = false;      // the drum's swing over its whole band, 200 Hz split gone
  bool mono = false;         // the pair summed into one cabinet, as a Leslie's single input
  bool amp = false;          // on: the amp, for the study; off (the module the design recommends): none, and no latency
};

// A biquad, transposed direct form II.
struct Biquad {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  double step(double x) { const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; }
  static Biquad lowpass(double f, double q, double rate) {
    const double w = 2 * kPi * f / rate, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al;
    Biquad b; b.b0 = (1 - c) / 2 / a0; b.b1 = (1 - c) / a0; b.b2 = b.b0; b.a1 = -2 * c / a0; b.a2 = (1 - al) / a0; return b;
  }
  // The second-order allpass a fourth-order Linkwitz-Riley pair sums to.
  static Biquad allpass(double f, double q, double rate) {
    const double w = 2 * kPi * f / rate, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al;
    Biquad b; b.b0 = (1 - al) / a0; b.b1 = -2 * c / a0; b.b2 = 1; b.a1 = b.b1; b.a2 = b.b0; return b;
  }
  static Biquad highpass(double f, double q, double rate) {
    const double w = 2 * kPi * f / rate, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al;
    Biquad b; b.b0 = (1 + c) / 2 / a0; b.b1 = -(1 + c) / a0; b.b2 = b.b0; b.a1 = -2 * c / a0; b.a2 = (1 - al) / a0; return b;
  }
};

// A first-order section by the bilinear transform: lowpass or highpass at f.
struct OnePole {
  double b0 = 1, b1 = 0, a1 = 0, z = 0;
  double step(double x) { const double y = b0 * x + z; z = b1 * x - a1 * y; return y; }
  static OnePole make(double f, double rate, bool high) {
    const double k = std::tan(kPi * f / rate);
    OnePole p; p.a1 = (k - 1) / (k + 1);
    if (high) { p.b0 = 1 / (k + 1); p.b1 = -p.b0; } else { p.b0 = k / (k + 1); p.b1 = p.b0; }
    return p;
  }
};

struct Line {
  std::vector<double> x;
  int w = 0, mask = 0;
  void make(int atLeast) { int n = 1; while (n < atLeast) n <<= 1; x.assign(static_cast<std::size_t>(n), 0.0); mask = n - 1; w = 0; }
  void push(double v) { x[static_cast<std::size_t>(w)] = v; w = (w + 1) & mask; }
  // d samples ago (the newest pushed is one ago), by four-point Lagrange over the
  // samples d - 1 to d + 2 ago, so d is held to two at least.
  // The four Lagrange weights for a delay, worked out once and used on as many lines.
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
  // d samples ago, between two samples in a straight line: for the drum, whose band
  // ends at 800 Hz, where a straight line between samples at 48 kHz loses 0.01 dB.
  double readLinear(double d) const {
    if (d < 1) d = 1;
    const int i = static_cast<int>(d);
    const double f = d - i;
    const double a = x[static_cast<std::size_t>((w - i) & mask)], b = x[static_cast<std::size_t>((w - i - 1) & mask)];
    return a + f * (b - a);
  }
  double read(double d) const {
    if (d < 2) d = 2;
    const int i = static_cast<int>(d);
    const double f = d - i;
    const auto at = [&](int k) { return x[static_cast<std::size_t>((w - k) & mask)]; };
    const double ym1 = at(i - 1), y0 = at(i), y1 = at(i + 1), y2 = at(i + 2);
    const double c0 = -f * (f - 1) * (f - 2) / 6, c1 = (f + 1) * (f - 1) * (f - 2) / 2, c2 = -(f + 1) * f * (f - 2) / 2, c3 = (f + 1) * f * (f - 1) / 6;
    return c0 * ym1 + c1 * y0 + c2 * y1 + c3 * y2;
  }
};

/* A path's walk over a control block: where it starts, what it adds each sample. */
struct Ramp {
  double v = 0, dv = 0;
  void to(double target, bool snap) { if (snap) { v = target; dv = 0; } else dv = (target - v) / kControl; }
  double next() { v += dv; return v; }
};

/* One channel's cabinet: its amp, crossover, drum split and the two lines the rotors
   are read from. The rotors and where they are read are the Rotary's, shared. */
struct Cabinet {
  OnePole lpA, lpB, hpA, hpB;              // the crossover, two first-order sections each way (LR2)
  std::array<Biquad, 2> slp;               // the drum's 200 Hz split, LR4: the lowpass twice,
  Biquad sap;                              // and the allpass the two halves sum to, less it
  Line horn, drum;
  std::array<double, kPaths> lowpass{};    // the paths' one-poles
  // The amp's histories, each written twice over so a read never wraps.
  std::array<double, 2 * kHalfTaps> up{}, down{}, upB{};
  int upW = 0, downW = 0;
};

struct Rotary {
  double rate = 48000;
  // The rotors.
  double hornHz = 0, drumHz = 0, hornAngle = 0, drumAngle = 0;
  // The sound: a cabinet a channel, and where the rotors are read.
  std::array<Cabinet, 2> cab;
  std::array<std::array<Ramp, 2>, kPaths> hDelay, hGain, hCoef;  // [path][mic]
  std::array<Ramp, 2> dDelay, dGain, dReflGain;
  double dReflDelay = 0;
  double base = 0, dBase = 0, hornNorm = 1, drumNorm = 1;
  int count = 0;
  bool fresh = true;
  // The glides.
  double mixAt = 1, widthAt = 0.75, driveAt = 0, glide = 0;
  // The amp's half-band filter, and its even taps, the only ones but the middle not nought.
  std::array<double, kHalfTaps> half{};
  std::array<double, kHalfTaps / 2 + 1> h2{};
  // The paths' lowpass coefficient by how far the horn faces the microphone, so the
  // block's work has no exp or pow in it.
  std::array<double, kFaceTable + 2> coefOf{};

  void make(double r, const Settings& s) {
    rate = r;
    // The farthest a path reaches: a side's image across the cabinet and back, with room.
    const double far = (s.micD + 2 * (s.back + s.side) + 2 * s.hornR + 0.5) / kSound * rate;
    for (auto& c : cab) {
      c = Cabinet();
      c.lpA = OnePole::make(s.xover, rate, false); c.lpB = c.lpA;
      c.hpA = OnePole::make(s.xover, rate, true); c.hpB = c.hpA;
      for (auto& b : c.slp) b = Biquad::lowpass(s.split, std::sqrt(0.5), rate);
      c.sap = Biquad::allpass(s.split, std::sqrt(0.5), rate);
      c.horn.make(static_cast<int>(far) + 8);
      c.drum.make(static_cast<int>((2 * s.back + 0.6) / kSound * rate + s.drumMs * rate / 1000 * 2) + 16);
    }
    base = (s.micD - s.hornR) / kSound * rate - 2;   // the nearest the direct path comes, less two samples
    dBase = 2 + s.drumMs * rate / 1000;
    dReflDelay = (2 * s.back) / kSound * rate;
    glide = 1 - std::exp(-1 / (0.020 * rate));
    mixAt = s.mix; widthAt = s.width; driveAt = s.drive;
    hornHz = s.brake ? 0 : hornTarget(s); drumHz = s.brake ? 0 : drumTarget(s);
    hornAngle = 0; drumAngle = kPi / 3;
    // The amp's half-band lowpass, a Blackman-windowed sinc at a quarter of the doubled rate.
    const int m = kHalfTaps / 2;
    double sum = 0;
    for (int k = 0; k < kHalfTaps; k++) {
      const int n = k - m;
      const double sinc = n == 0 ? 0.5 : std::sin(kPi * n / 2) / (kPi * n);
      const double win = 0.42 - 0.5 * std::cos(2 * kPi * k / (kHalfTaps - 1)) + 0.08 * std::cos(4 * kPi * k / (kHalfTaps - 1));
      half[static_cast<std::size_t>(k)] = sinc * win; sum += sinc * win;
    }
    for (auto& h : half) h /= sum;
    for (int j = 0; j <= kHalfTaps / 2; j++) h2[static_cast<std::size_t>(j)] = half[static_cast<std::size_t>(2 * j)];
    for (int k = 0; k <= kFaceTable + 1; k++) {
      const double face = std::fmin(1.0, static_cast<double>(k) / kFaceTable);
      const double fc = 2500 * std::pow(16000 / 2500.0, face);
      coefOf[static_cast<std::size_t>(k)] = 1 - std::exp(-2 * kPi * std::fmin(fc, 0.45 * rate) / rate);
    }
    norms(s);
    fresh = true;
    count = 0;
  }

  static double clamp01(double v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  double hornTarget(const Settings& s) const {
    const double u = clamp01(s.speed + s.speedPush);
    return s.hornSlow * std::pow(s.hornFast / s.hornSlow, u);
  }
  double drumTarget(const Settings& s) const {
    const double u = clamp01(s.speed + s.speedPush);
    return s.drumSlow * std::pow(s.drumFast / s.drumSlow, u);
  }

  // The horn's directivity towards a point: the floor, and a cardioid above it.
  static double facing(double ux, double uy, double dx, double dy) {
    const double n = std::sqrt(dx * dx + dy * dy);
    return 0.5 * (1 + (ux * dx + uy * dy) / n);
  }

  /* The paths' level at an angle over a turn: so the speaker is as loud as what went
     in, on the mean, whatever the floors and reflections. The horn's paths are
     summed as powers, since a few milliseconds apart they add as powers over the
     horn's band; the drum's single swing as a level. */
  void norms(const Settings& s) {
    double hs = 0, ds = 0;
    const int n = 360;
    for (int k = 0; k < n; k++) {
      const double th = 2 * kPi * k / n;
      std::array<double, kPaths> d{}, g{}, c{};
      pathsAt(s, th, 0, 0, d, g, c, true);
      double t = 0; for (int p = 0; p < kPaths; p++) t += g[static_cast<std::size_t>(p)] * g[static_cast<std::size_t>(p)];
      hs += t;
      ds += s.drumFloor + (1 - s.drumFloor) * 0.5 * (1 + std::cos(th));
    }
    hornNorm = std::sqrt(n / hs);
    drumNorm = n / ds;
  }

  /* Each path's delay (samples, before the base), level and lowpass coefficient, for a
     horn at angle th, heard by a microphone at angle mic for its level and at angle
     from for its distance (the same for a spaced pair, the front for a coincident one). */
  void pathsAt(const Settings& s, double th, double mic, double from, std::array<double, kPaths>& delay,
               std::array<double, kPaths>& gain, std::array<double, kPaths>& coef, bool unnormed = false) const {
    const double r = s.hornR, D = s.micD;
    const double px = r * std::cos(th), py = r * std::sin(th);
    double ux = std::cos(th), uy = std::sin(th);
    if (s.pointInward) { ux = -ux; uy = -uy; }
    const double mx = D * std::cos(mic), my = D * std::sin(mic);   // where the level is judged from
    const double fx = D * std::cos(from), fy = D * std::sin(from); // where the distance is
    struct Src { double x, y, ux, uy, k; };
    const auto images = [&](double ax, double ay, double bx, double by, Src* out) {
      out[0] = { ax, ay, bx, by, 1 };
      out[1] = { -2 * s.back - ax, ay, -bx, by, s.reflect };   // the back wall
      out[2] = { ax, 2 * s.side - ay, bx, -by, s.reflect };    // the left side
      out[3] = { ax, -2 * s.side - ay, bx, -by, s.reflect };   // the right side
    };
    Src src[kPaths], still[kPaths];
    images(px, py, ux, uy, src);
    // Without the Doppler each path's distance is its image of the rotor's axis: fixed.
    images(0, 0, ux, uy, still);
    for (int p = 0; p < kPaths; p++) {
      const Src& q = src[p];
      const Src& d0 = s.doppler ? q : still[p];
      const double dist = std::sqrt((fx - d0.x) * (fx - d0.x) + (fy - d0.y) * (fy - d0.y));
      const bool on = p == 0 || s.reflections;
      const double face = facing(q.ux, q.uy, mx - q.x, my - q.y);
      const double lev = s.level ? s.hornFloor + (1 - s.hornFloor) * face : 1;
      const double near = s.level ? D / std::sqrt((mx - q.x) * (mx - q.x) + (my - q.y) * (my - q.y)) : 1;
      delay[static_cast<std::size_t>(p)] = dist / kSound * rate;
      gain[static_cast<std::size_t>(p)] = on ? q.k * lev * near * (unnormed ? 1 : hornNorm) : 0;
      if (s.level) {
        const double at = face * kFaceTable;
        const int i = static_cast<int>(at);
        coef[static_cast<std::size_t>(p)] = coefOf[static_cast<std::size_t>(i)] + (at - i) * (coefOf[static_cast<std::size_t>(i + 1)] - coefOf[static_cast<std::size_t>(i)]);
      } else coef[static_cast<std::size_t>(p)] = 1;
    }
  }

  // The rotors and the geometry, once every kControl samples.
  void control(const Settings& s) {
    const double dt = kControl / rate;
    const double ht = s.brake ? 0 : hornTarget(s), dtg = s.brake ? 0 : drumTarget(s);
    const auto chase = [&](double& hz, double to, double rise, double fall) {
      const double tau = to > hz ? rise : fall;
      hz += (to - hz) * (1 - std::exp(-dt / tau));
      if (std::fabs(to - hz) < 1e-9) hz = to;
    };
    chase(hornHz, ht, s.hornRise, s.hornFall);
    chase(drumHz, dtg, s.drumRise, s.drumFall);
    hornAngle += 2 * kPi * hornHz * dt; hornAngle -= 2 * kPi * std::floor(hornAngle / (2 * kPi));
    drumAngle += 2 * kPi * drumHz * dt; drumAngle -= 2 * kPi * std::floor(drumAngle / (2 * kPi));
    const double half = widthAt * kWidest;
    const double mics[2] = { half, -half };
    for (int m = 0; m < 2; m++) {
      std::array<double, kPaths> d{}, g{}, c{};
      pathsAt(s, hornAngle, mics[m], s.spaced ? mics[m] : 0, d, g, c);
      for (int p = 0; p < kPaths; p++) {
        hDelay[p][m].to(d[static_cast<std::size_t>(p)] - base, fresh);
        hGain[p][m].to(g[static_cast<std::size_t>(p)], fresh);
        hCoef[p][m].to(c[static_cast<std::size_t>(p)], fresh);
      }
      // The drum: its swing towards this microphone, and where its delay is.
      const double rel = drumAngle - mics[m];
      const double from = s.spaced ? mics[m] : 0;
      const double lev = s.drumFloor + (1 - s.drumFloor) * 0.5 * (1 + std::cos(rel));
      dGain[m].to(lev * drumNorm, fresh);
      const double lev2 = s.drumFloor + (1 - s.drumFloor) * 0.5 * (1 + std::cos(rel + kPi));
      dReflGain[m].to(s.reflections ? s.drumReflect * lev2 * drumNorm : 0, fresh);
      dDelay[m].to(dBase + (s.doppler ? s.drumMs * rate / 1000 * std::sin(drumAngle - from) : 0), fresh);
    }
    fresh = false;
  }

  /* tanh by its [7/6] Pade approximant, held to one past where that reaches it
     (|x| about 4.97): within 1e-6 of std::tanh below 3 and 1e-4 above, and a third
     of the cost. A cubic soft clip (no division) was tried and cost 6 ns a sample
     less, but it is too straight at low Drive for every 5 per cent to change a sine
     (-52 dB), and its harder knee broke the click rule at a top of 4 where tanh's
     holds at 3. */
  static double fastTanh(double x) {
    if (x > 4.97) return 1;
    if (x < -4.97) return -1;
    const double x2 = x * x;
    const double v = x * (135135 + x2 * (17325 + x2 * (378 + x2))) / (135135 + x2 * (62370 + x2 * (3150 + 28 * x2)));
    return v > 1 ? 1 : v < -1 ? -1 : v;
  }
  // The curve's level held so a kRef peak comes out at kRef; a small bias for a
  // push-pull pair's mismatch, so a little second harmonic appears.
  static constexpr double kBias = 0.05, kRef = 0.3;
  static constexpr double kTanhBias = 0.04995837495787998;   // tanh(kBias)
  // n is the curve's level, (tanh(g kRef + kBias) - tanh(kBias)) / kRef, worked out as Drive moves.
  static double ampCurve(double u, double g, double n) {
    if (g < 1e-6) return u;   // the curve's own limit at nought: straight
    return (fastTanh(g * u + kBias) - kTanhBias) / n;
  }
  /* At twice the rate by the half-band's two phases: every other tap is nought but
     the middle one, which is a half, so going up one phase is the input delayed and
     the other fourteen taps, and coming down the same: 29 multiplies and two curves
     a channel, and 12.5 samples late, which is the speaker's latency. */
  static constexpr int kHalfMid = kHalfTaps / 2;   // 13, odd, so the phases split as below
  static constexpr int kUpLen = kHalfTaps / 2 + 1; // 14 input samples cover the taps
  // The gain and the curve's level, worked out again only while Drive moves.
  void driveNow(const Settings& s) {
    if (driveAt == gFor) return;
    gFor = driveAt;
    gNow = driveAt > 1e-9 ? s.driveTop * std::pow(driveAt, s.driveCurve) : 0;
    nNow = gNow < 1e-6 ? 1 : (fastTanh(gNow * kRef + kBias) - kTanhBias) / kRef;
  }
  double amp(Cabinet& c, double x) const {
    const double g = gNow, n = nNow;
    auto& up = c.up; auto& down = c.down; auto& upB = c.upB; int& upW = c.upW; int& downW = c.downW;
    // Up: the newest input at up[upW] and up[upW + kUpLen] (the history written twice).
    upW = (upW + kUpLen - 1) % kUpLen;
    up[static_cast<std::size_t>(upW)] = up[static_cast<std::size_t>(upW + kUpLen)] = x;
    const double* u = &up[static_cast<std::size_t>(upW)];
    // Two sums a loop, so the additions do not wait on each other.
    double a0 = 0, a1 = 0;                              // the phase on the input's own instants
    for (int j = 0; j < kUpLen; j += 2) { a0 += h2[static_cast<std::size_t>(j)] * u[j]; a1 += h2[static_cast<std::size_t>(j + 1)] * u[j + 1]; }
    const double a = 2 * (a0 + a1);
    const double b = u[(kHalfMid - 1) / 2];             // the phase after them: the input, six samples late
    // Down: the two shaped samples into a history at the doubled rate, kept as two
    // phases; the output is the middle tap on one and the fourteen on the other.
    downW = (downW + kUpLen - 1) % kUpLen;
    down[static_cast<std::size_t>(downW)] = down[static_cast<std::size_t>(downW + kUpLen)] = ampCurve(b, g, n);
    upB[static_cast<std::size_t>(downW)] = upB[static_cast<std::size_t>(downW + kUpLen)] = ampCurve(a, g, n);
    const double* d = &down[static_cast<std::size_t>(downW)];
    double y0 = 0, y1 = 0;
    for (int j = 0; j < kUpLen; j += 2) { y0 += h2[static_cast<std::size_t>(j)] * d[j]; y1 += h2[static_cast<std::size_t>(j + 1)] * d[j + 1]; }
    return y0 + y1 + 0.5 * upB[static_cast<std::size_t>(downW + (kHalfMid - 1) / 2)];
  }
  double gFor = -1, gNow = 0, nNow = 1;

  // A pair through the speaker, in place.
  void step(const Settings& s, double& L, double& R) {
    const auto walk = [&](double& at, double to) { at += (to - at) * glide; if (std::fabs(to - at) < 1e-9) at = to; };
    walk(mixAt, s.mix); walk(widthAt, s.width); walk(driveAt, s.drive);
    if (count == 0) control(s);
    count = (count + 1) % kControl;
    driveNow(s);
    double in[2] = { L, R };
    if (s.mono) in[0] = in[1] = 0.5 * (L + R);
    double out[2] = { 0, 0 };
    /* The amp runs whenever the speaker does, straight at Drive nought: skipped at
       nought, its 12.5 samples of latency came and went as Drive left and reached
       nought, which clicked (measures.py's "mix and width turned"). Then the
       crossover: LR2, the horn's side turned over so the two sum to an allpass. */
    double lo[2];
    for (int k = 0; k < 2; k++) {
      Cabinet& c = cab[static_cast<std::size_t>(k)];
      const double m = s.amp ? amp(c, in[k]) : in[k];
      lo[k] = c.lpB.step(c.lpA.step(m));
      c.horn.push(-c.hpB.step(c.hpA.step(m)));
    }
    // The horn's paths. Coincident, both channels are read at one delay, so its weights
    // are worked out once.
    for (int p = 0; p < kPaths; p++) {
      Line::Tap t[2];
      t[0] = Line::tap(hDelay[p][0].next());
      const double d1 = hDelay[p][1].next();
      t[1] = s.spaced ? Line::tap(d1) : t[0];
      for (int k = 0; k < 2; k++) {
        Cabinet& c = cab[static_cast<std::size_t>(k)];
        const double y = c.horn.read(t[k]);
        const double g = hGain[p][k].next(), co = hCoef[p][k].next();
        double& z = c.lowpass[static_cast<std::size_t>(p)];
        z += co * (y - z);
        if (s.horn) out[k] += g * z;
      }
    }
    // The drum.
    for (int k = 0; k < 2; k++) {
      Cabinet& c = cab[static_cast<std::size_t>(k)];
      const double d = dDelay[k].next(), g = dGain[k].next(), gr = dReflGain[k].next();
      if (!s.drum) { out[k] += lo[k]; continue; }
      double under, over;
      if (s.noSplit) { under = 0; over = lo[k]; }
      // The upper half as the allpass less the lower, which is the fourth-order
      // highpass to rounding and one biquad cheaper than running it.
      else { under = c.slp[1].step(c.slp[0].step(lo[k])); over = c.sap.step(lo[k]) - under; }
      c.drum.push(over);
      out[k] += under + g * c.drum.readLinear(d) + (gr != 0 ? gr * c.drum.readLinear(d + dReflDelay) : 0);
    }
    L = (1 - mixAt) * L + mixAt * out[0];
    R = (1 - mixAt) * R + mixAt * out[1];
  }
};

}  // namespace rotary
