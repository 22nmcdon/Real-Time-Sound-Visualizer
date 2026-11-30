// The Plane prototypes (30 Nov): the complex plane as the owner asked for it.
// Each stereo sample is one point z = L + iR, and every type below acts on it
// over time - turning it, resonating it, echoing it - rather than bending each
// point on its own, which can only add harmonics. One shared engine:
//
//   Hilbert   Olli Niemitalo's pair of allpass chains (four sections each,
//             coefficients squared; or a six-section refit by Laurent de
//             Soras's HIIR design), which makes any real signal analytic.
//   Phasor    a double-precision rotating pointer, renormalised as it goes.
//   Limiter   a soft limit on the radius, inside every loop.
//   DC        one-pole blockers before every turn and inside every loop.
//
// and on it the types: Spin (a frequency shifter, with Vortex, its feedback
// loop), Orbit (a bank of complex one-poles: Orbit's two circular modes,
// Axis's two linear ones, a bank of harmonics), Rosette (the n-fold symmetry
// projector), Power (angle multiplication, for comparison) and two rack
// candidates, Afterglow and Drift. Crush is today's Snap and is the core's own.
//
// Nothing here is in the instrument. build.py copies core/include and patches
// voices.h, plane.h and generator.h to call these, so each type is heard in
// the whole instrument - the voices, Scan, the picture - and not in a model of
// it. Each function takes its settings and its state; the one global is the
// harness's question (`config()`), read from the environment once, because a
// setup code has no field for a prototype, and the clock a sweep reads.
#pragma once

#include <array>
#include <cmath>
#include <complex>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>

extern char** environ;

namespace proto {

using cd = std::complex<double>;
constexpr double kPi = 3.14159265358979323846, kTau = 2 * kPi;

/* ---------------------------------------------------------------- the clock and sweeps

   Every control can be a constant, a sweep over the window [t0, t1] of the
   render ("a>b" straight, "a>>b" by ratio), a slow LFO ("a~b@hz", starting at
   a), or steps ("a|b|c", the window divided evenly). `now()` is the render's
   time in seconds, moved on a sample at a time by the generator. */
inline double& now() { static double t = 0; return t; }

struct Param {
  int kind = 0;  // 0 constant, 1 straight, 2 by ratio, 3 lfo, 4 steps
  double a = 0, b = 0, hz = 0;
  std::vector<double> steps;
  double at(double t, double t0, double t1) const {
    if (kind == 0) return a;
    const double u = std::fmin(1.0, std::fmax(0.0, (t - t0) / std::fmax(1e-9, t1 - t0)));
    if (kind == 1) return a + (b - a) * u;
    if (kind == 2) return a * std::pow(b / a, u);
    if (kind == 3) return a + (b - a) * (0.5 - 0.5 * std::cos(kTau * hz * std::fmax(0.0, t - t0)));
    const std::size_t i = std::min(steps.size() - 1, static_cast<std::size_t>(u * static_cast<double>(steps.size())));
    return steps[i];
  }
  static Param parse(const std::string& s) {
    Param p;
    if (s.find('|') != std::string::npos) {
      p.kind = 4;
      std::size_t at = 0;
      while (true) {
        const std::size_t e = s.find('|', at);
        p.steps.push_back(std::atof(s.substr(at, e == std::string::npos ? std::string::npos : e - at).c_str()));
        if (e == std::string::npos) break;
        at = e + 1;
      }
    } else if (s.find('~') != std::string::npos) {
      p.kind = 3;
      const std::size_t t = s.find('~'), h = s.find('@');
      p.a = std::atof(s.substr(0, t).c_str()); p.b = std::atof(s.substr(t + 1, h - t - 1).c_str());
      p.hz = std::atof(s.substr(h + 1).c_str());
    } else if (s.find(">>") != std::string::npos) {
      p.kind = 2;
      const std::size_t t = s.find(">>");
      p.a = std::atof(s.substr(0, t).c_str()); p.b = std::atof(s.substr(t + 2).c_str());
    } else if (s.find('>') != std::string::npos) {
      p.kind = 1;
      const std::size_t t = s.find('>');
      p.a = std::atof(s.substr(0, t).c_str()); p.b = std::atof(s.substr(t + 1).c_str());
    } else {
      p.a = std::atof(s.c_str());
    }
    return p;
  }
};

/* ---------------------------------------------------------------- the harness's question

   PROTO_TYPE   spin | orbit | rosette | power | comb   (the Plane's type, or the comb reference)
   PROTO_WHERE  voice (each Poly voice's heard pair, before the sum; the default)
                | sum (after the voices, at the Plane's place; Mono and Dyad always)
   PROTO_RACK   afterglow | drift   (a rack module, after the Plane)
   PROTO_T0, PROTO_T1   the sweep window, seconds
   PROTO_<NAME>         a control, a constant or a sweep (Param) - the names are below */
struct Config {
  std::string type, rack;
  bool sum = false;
  double t0 = 0.5, t1 = 7.0;
  std::map<std::string, Param> p;
  double get(const std::string& k, double fallback) const {
    const auto it = p.find(k);
    return it == p.end() ? fallback : it->second.at(now(), t0, t1);
  }
  bool has(const std::string& k) const { return p.count(k) != 0; }
};

inline const Config& config() {
  static const Config c = [] {
    Config k;
    if (const char* s = std::getenv("PROTO_TYPE")) k.type = s;
    if (const char* s = std::getenv("PROTO_RACK")) k.rack = s;
    if (const char* s = std::getenv("PROTO_WHERE")) k.sum = std::strcmp(s, "sum") == 0;
    if (const char* s = std::getenv("PROTO_T0")) k.t0 = std::atof(s);
    if (const char* s = std::getenv("PROTO_T1")) k.t1 = std::atof(s);
    for (char** e = environ; *e; e++) {
      const std::string kv(*e);
      if (kv.rfind("PROTO_", 0) != 0) continue;
      const std::size_t eq = kv.find('=');
      const std::string name = kv.substr(6, eq - 6), val = kv.substr(eq + 1);
      if (name == "TYPE" || name == "RACK" || name == "WHERE" || name == "T0" || name == "T1") continue;
      k.p[name] = Param::parse(val);
    }
    return k;
  }();
  return c;
}
// Whether each Poly voice goes through a type before the sum, and whether the Plane's place runs one.
inline bool perVoice() { return !config().type.empty() && !config().sum; }
inline bool typeOnSum(bool poly) { return !config().type.empty() && (config().sum || !poly); }
inline bool sumActive() { return !config().type.empty() || !config().rack.empty(); }
// The note the Plane's place hears in Mono and Dyad (the lower note), set by the generator each sample.
inline double& sumHz() { static double h = 220; return h; }
inline bool& sumPoly() { static bool p = true; return p; }

/* ---------------------------------------------------------------- the shared engine

   The Hilbert pair. Each section is y[n] = c (x[n] + y[n-2]) - x[n-2], c the
   square of Niemitalo's coefficient (one public version used them unsquared
   and leaked the wrong sideband at about -20 dB). The chain holding the
   larger of the first two coefficients is delayed a sample; it lags the other
   by 90 degrees, so plain + i delayed is analytic: every partial a positive
   frequency. The plain chain is the allpassed signal the dry is taken from. */
constexpr std::array<double, 8> kNiemitalo = { 0.4021921162426, 0.6923878, 0.8561710882420, 0.9360654322959,
                                               0.9722909545651, 0.9882295226860, 0.9952884791278, 0.9987488452737 };
// HIIR's design for twelve coefficients at a transition of 0.0002 (hil.py): +-0.2 degrees from 11 Hz at 48 kHz.
constexpr std::array<double, 12> kSixSquared = { 0.11335390662473935, 0.365788550635535, 0.6118488771204004, 0.7843750793552338,
                                                 0.886558927350851, 0.9420160468675538, 0.9708042652610221, 0.9854237975775355,
                                                 0.9927803791859683, 0.9964925978272133, 0.9984231204873986, 0.9995501698504603 };

struct Hilbert {
  int n = 4;
  std::array<double, 6> cPlain {}, cLate {};
  std::array<double, 6> px1 {}, px2 {}, py1 {}, py2 {}, lx1 {}, lx2 {}, ly1 {}, ly2 {};
  double late = 0;
  void design(int sections) {
    n = sections;
    for (int k = 0; k < n; k++) {
      if (n == 4) { cPlain[k] = kNiemitalo[2 * k] * kNiemitalo[2 * k]; cLate[k] = kNiemitalo[2 * k + 1] * kNiemitalo[2 * k + 1]; }
      else { cPlain[k] = kSixSquared[2 * k]; cLate[k] = kSixSquared[2 * k + 1]; }
    }
  }
  Hilbert() { design(4); }
  cd step(double x) {
    double a = x, b = x;
    for (int k = 0; k < n; k++) {
      const double y = cPlain[k] * (a + py2[k]) - px2[k];
      px2[k] = px1[k]; px1[k] = a; py2[k] = py1[k]; py1[k] = y; a = y;
      const double z = cLate[k] * (b + ly2[k]) - lx2[k];
      lx2[k] = lx1[k]; lx1[k] = b; ly2[k] = ly1[k]; ly1[k] = z; b = z;
    }
    const cd out(a, late);
    late = b;
    return out;
  }
};

struct DcBlock {  // one pole, 5 Hz
  double x1 = 0, y1 = 0;
  double step(double x, double k) { const double y = x - x1 + k * y1; x1 = x; y1 = y; return y; }
};
struct DcBlockC {
  cd x1 = 0, y1 = 0;
  cd step(cd x, double k) { const cd y = x - x1 + k * y1; x1 = x; y1 = y; return y; }
};
inline double dcK(double rate) { return std::exp(-kTau * 5 / rate); }

// The rotating pointer: a multiply a sample, renormalised every 256, in double precision.
struct Phasor {
  cd z = 1, w = 1;
  double inc = 0;
  int count = 0;
  cd step(double cyclesPerSample) {
    if (cyclesPerSample != inc) { inc = cyclesPerSample; w = std::polar(1.0, kTau * inc); }
    const cd now = z;
    z *= w;
    if (++count == 256) { count = 0; z /= std::abs(z); }
    return now;
  }
};

// A soft limit on the radius: nothing under the knee, then a tanh to `top`.
inline cd limitRadius(cd z, double knee = 0.8, double top = 1.2) {
  const double m = std::abs(z);
  if (m <= knee) return z;
  return z * ((knee + (top - knee) * std::tanh((m - knee) / (top - knee))) / m);
}

// A complex delay line read between samples (linear; every line here is read at a slowly changing time).
struct LineC {
  std::vector<cd> buf;
  int w = 0;
  void size(int n) { if (static_cast<int>(buf.size()) != n) { buf.assign(static_cast<std::size_t>(n), 0); w = 0; } }
  void push(cd v) { buf[static_cast<std::size_t>(w)] = v; w = (w + 1) % static_cast<int>(buf.size()); }
  // `back` samples behind the newest pushed.
  cd read(double back) const {
    const int n = static_cast<int>(buf.size());
    back = std::fmin(n - 3.0, std::fmax(0.0, back));
    const int i = static_cast<int>(back);
    const double f = back - i;
    const auto at = [&](int k) { return buf[static_cast<std::size_t>(((w - 1 - k) % n + n) % n)]; };
    return at(i) * (1 - f) + at(i + 1) * f;
  }
  // Four-point (Catmull-Rom) read, for the period-locked copies, whose fraction moves every sample.
  cd read4(double back) const {
    const int n = static_cast<int>(buf.size());
    back = std::fmin(n - 4.0, std::fmax(1.0, back));
    const int i = static_cast<int>(back);
    const double t = back - i;
    const auto at = [&](int k) { return buf[static_cast<std::size_t>(((w - 1 - k) % n + n) % n)]; };
    const cd y0 = at(i - 1), y1 = at(i), y2 = at(i + 1), y3 = at(i + 2);
    return y1 + 0.5 * t * (y2 - y0 + t * (2.0 * y0 - 5.0 * y1 + 4.0 * y2 - y3 + t * (3.0 * (y1 - y2) + y3 - y0)));
  }
};

// A Linkwitz-Riley crossover of fourth order (two Butterworth biquads), low and high summing to an allpass.
struct Biquad {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  double step(double x) { const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; }
  void set(double fc, double rate, bool high) {
    const double w = kTau * fc / rate, c = std::cos(w), s = std::sin(w), al = s / (2 * std::sqrt(0.5)), a0 = 1 + al;
    if (high) { b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = b0; }
    else { b0 = (1 - c) / 2 / a0; b1 = (1 - c) / a0; b2 = b0; }
    a1 = -2 * c / a0; a2 = (1 - al) / a0;
  }
};
struct Crossover {
  double fc = -1;
  Biquad lo1, lo2, hi1, hi2;
  void set(double f, double rate) {
    if (f == fc) return;
    fc = f;
    for (Biquad* b : { &lo1, &lo2 }) b->set(f, rate, false);
    for (Biquad* b : { &hi1, &hi2 }) b->set(f, rate, true);
  }
  void split(double x, double& lo, double& hi) { lo = lo2.step(lo1.step(x)); hi = hi2.step(hi1.step(x)); }
};

/* ---------------------------------------------------------------- Spin

   Each channel made analytic, aL and aR; then the figure is split by the
   direction it turns:

     P = (aL + i aR) / 2    every partial of the figure turning counter-clockwise
     N = (conj aL + i conj aR) / 2    every partial turning clockwise

   with P + N the figure itself (allpassed). Turning the whole figure by an
   angle t is P e^{it} + N e^{it}: what turns one way goes up by the rate, what
   turns the other goes down, and a line (equal parts of both) is ring
   modulated - Raw, or Polar. Shifting each channel cleanly is P e^{it} + N
   e^{-it}: both directions go up - Clean, which is mono-safe. Handedness h
   runs between them by the factor P is turned at, e^{i(2h-1)t}: at nought the
   two hands turn together (Raw), at one oppositely (Clean), and at a half P
   stands still and only N moves.

   The rate's sign is chosen so that a positive rate moves the voice's
   fundamental up in every mode: on this instrument each voice's left is its
   right a quarter of its period late, which draws the fundamental clockwise
   as the screen shows it (L across, R up) - an N partial. So Raw turns the
   figure clockwise, with the fundamental.

   Vortex is the shifter inside a feedback delay, Echobode's way: each pass
   comes back turned by Twist and shifted again, so the k-th echo is k + 1
   times shifted; Feedback below one, the radius limited and DC blocked inside.

   Mid only: the middle (L + R)/2 made analytic and drawn as a circle turning
   with the fundamental, then turned; the side is dropped. Low keep: below a
   crossover nothing is shifted. Mix: against the allpassed figure, so it adds
   no phasing at a rate of nought. */
struct SpinSettings {
  double rateHz = 0;        // or, with ratio > 0, ratio times the voice's pitch
  double ratio = 0;
  double hand = 1;          // 0 Raw, 1 Clean
  bool mid = false;
  double mix = 1;
  double feedback = 0, twist = 0, timeMs = 0;  // Vortex
  double lowKeep = 0;       // Hz, nought for none
  int sections = 4;
};

struct SpinState {
  Hilbert hl, hr;
  DcBlock dl, dr;
  Crossover xl, xr;
  Phasor ph, phP;
  LineC lineP, lineN;
  DcBlockC dcP, dcN;
  bool made = false;
};

inline void spinStep(const SpinSettings& s, SpinState& st, double hz, double rate, double& x, double& y) {
  if (!st.made || st.hl.n != s.sections) { st.hl.design(s.sections); st.hr.design(s.sections); st.made = true; }
  const double k = dcK(rate);
  double l = st.dl.step(x, k), r = st.dr.step(y, k);
  double lowL = 0, lowR = 0;
  if (s.lowKeep > 0) {
    st.xl.set(s.lowKeep, rate); st.xr.set(s.lowKeep, rate);
    double hl, hr;
    st.xl.split(l, lowL, hl); st.xr.split(r, lowR, hr);
    l = hl; r = hr;
  }
  const double shift = s.ratio > 0 ? s.ratio * hz : s.rateHz;
  const cd aL = st.hl.step(l), aR = st.hr.step(r);
  const cd I(0, 1);
  const cd dry = cd(aL.real(), aR.real());
  cd P, N;
  if (s.mid) {
    const cd a = (aL + aR) * 0.5;       // the middle, analytic
    P = 0; N = I * std::conj(a);  // drawn as a circle turning with the fundamental
  } else {
    P = (aL + I * aR) * 0.5;
    N = (std::conj(aL) + I * std::conj(aR)) * 0.5;
  }
  const double hand = s.mid ? 1 : s.hand;
  // N turned clockwise at the rate (up), P at (2h - 1) times it: e^{-it} for N, e^{i(2h-1)t} for P.
  const cd eN = std::conj(st.ph.step(shift / rate));
  const cd eP = st.phP.step((2 * hand - 1) * shift / rate);
  cd wP, wN;
  if (s.feedback > 0 && s.timeMs > 0) {
    const int len = static_cast<int>(rate * 1.05) + 8;
    st.lineP.size(len); st.lineN.size(len);
    const double back = std::fmax(1.0, s.timeMs * rate / 1000) - 1;
    const cd tN = std::polar(s.feedback, -s.twist), tP = std::polar(s.feedback, (2 * hand - 1) * s.twist);
    const cd fP = st.dcP.step(limitRadius(st.lineP.read(back)), k), fN = st.dcN.step(limitRadius(st.lineN.read(back)), k);
    wP = (P + tP * fP) * eP;
    wN = (N + tN * fN) * eN;
    st.lineP.push(wP); st.lineN.push(wN);
  } else {
    wP = P * eP; wN = N * eN;
  }
  const cd wet = wP + wN;
  const cd out = (1 - s.mix) * dry + s.mix * wet;
  x = out.real() + lowL; y = out.imag() + lowR;
}

/* ---------------------------------------------------------------- Orbit: one engine of modes

   A mode is a complex one-pole, y = (1 - r) x + r e^{iw} y, the phasor filter
   of Mathews and Smith: it rings only for a partial turning its way at its
   frequency, has unity gain there at any tuning, and is stable however fast
   its frequency moves. Three kinds:

     ccw    the pole at +w on the figure: rings for what turns counter-clockwise
     cw     the pole at -w: rings for what turns clockwise
     line   a spring along an angle a: the figure projected onto that line, a
            real resonator (both poles), and put back along it

   Orbit is a ccw mode at the pitch plus Split and a cw mode at the pitch less
   it: a spring with a sideways force, whose one resonance splits by direction.
   Handedness weights them (1 + h and 1 - h, each held to one): at nought both,
   which with no Split is a plain resonator on each channel alike (the
   reference), at one only what turns counter-clockwise rings, at minus one
   only what turns clockwise. Axis is two line modes at Angle and Angle + 90
   degrees, Split apart: a spring stiffer one way than the other. The bank is
   a mode at each of the first eight harmonics of the pitch, each the one
   direction Handedness chooses. */
struct OrbitSettings {
  int shape = 0;            // 0 Orbit, 1 Axis, 2 the bank
  double pitch = 1;         // a ratio of the voice's pitch (or of `hz` on the sum)
  double decayMs = 300;     // T60
  double split = 0;         // Hz
  double hand = 0;          // -1 clockwise only, 0 both, +1 counter-clockwise only
  double angle = 0;         // degrees, Axis
  double amount = 1;        // the ringing added to the dry, at four times a mode's unity gain
};

struct OrbitState {
  std::array<cd, 16> y {};
};

inline void orbitStep(const OrbitSettings& s, OrbitState& st, double hz, double rate, double& x, double& y) {
  const cd z(x, y);
  const double r = std::exp(-6.907755 / (std::fmax(1.0, s.decayMs) * 0.001 * rate)), g = 1 - r;
  const double nyq = 0.49 * rate;
  const auto pole = [&](double f) { return std::polar(r, kTau * std::fmin(nyq, std::fmax(0.0, f)) / rate); };
  const double wc = std::fmin(1.0, 1 + s.hand), ww = std::fmin(1.0, 1 - s.hand);
  cd wet = 0;
  const double f0 = s.pitch * hz;
  if (s.shape == 0) {
    cd& a = st.y[0];
    cd& b = st.y[1];
    a = g * z + pole(f0 + s.split) * a;
    b = g * z + std::conj(pole(f0 - s.split)) * b;
    wet = wc * a + ww * b;
  } else if (s.shape == 1) {
    for (int m = 0; m < 2; m++) {
      const cd u = std::polar(1.0, (s.angle + 90.0 * m) * kPi / 180);
      const double proj = (std::conj(u) * z).real();
      cd& a = st.y[static_cast<std::size_t>(m)];
      a = g * proj + pole(f0 + (m == 0 ? 0.5 : -0.5) * s.split) * a;
      wet += u * (2 * a.real());
    }
  } else {
    for (int h = 1; h <= 8; h++) {
      if (h * f0 >= nyq) break;
      cd& a = st.y[static_cast<std::size_t>(2 * h - 2)];
      cd& b = st.y[static_cast<std::size_t>(2 * h - 1)];
      a = g * z + pole(h * f0) * a;
      b = g * z + std::conj(pole(h * f0)) * b;
      wet += wc * a + ww * b;
    }
  }
  const cd out = z + s.amount * 4.0 * wet;
  x = out.real(); y = out.imag();
}

/* ---------------------------------------------------------------- Rosette

   The sum of n copies of the voice's figure, each delayed by a further n-th
   of its period T and turned by a further n-th of a turn times the class c:

     out = (1/n) sum_k z(t - kT/n) e^{i 2 pi k c / n}

   A partial at harmonic m turning counter-clockwise survives when m = c
   (mod n), one turning clockwise when m = -c (mod n), and every other cancels.
   An ordinary comb with the same delays cannot tell the two directions apart,
   so it keeps m = c and m = -c both ways (`comb`, below, the reference). On
   this instrument's voices the odd harmonics alternate direction, so the
   Rosette can keep a set the comb cannot. The copies are read between samples
   at the voice's own period, which follows its glide. */
struct RosetteSettings {
  int petals = 3;
  double cls = -1;          // c: the class kept; -1 keeps the fundamental (it turns clockwise)
  bool comb = false;        // the reference: each channel its own real comb, the same delays and weights
};
struct RosetteState {
  LineC line;
};
inline void rosetteStep(const RosetteSettings& s, RosetteState& st, double hz, double rate, double& x, double& y) {
  st.line.size(8192);
  st.line.push(cd(x, y));
  if (hz <= 0) return;
  const double T = rate / hz;
  const int n = std::max(1, s.petals);
  cd acc = 0;
  double accL = 0, accR = 0;
  for (int k = 0; k < n; k++) {
    const cd v = k == 0 ? cd(x, y) : st.line.read4(k * T / n);
    const double ang = kTau * k * s.cls / n;
    if (s.comb) { const double c = std::cos(ang); accL += c * v.real(); accR += c * v.imag(); }
    else acc += v * std::polar(1.0, ang);
  }
  if (s.comb) {
    // A cosine-weighted comb passes m = c and m = -c at half each (one at full where c = -c, mod n): made whole.
    const double cc = std::fmod(std::fabs(2 * s.cls), static_cast<double>(n));
    const double gain = cc < 1e-9 || std::fabs(cc - n) < 1e-9 ? 1.0 : 2.0;
    x = gain * accL / n; y = gain * accR / n;
  } else {
    x = acc.real() / n; y = acc.imag() / n;
  }
}

/* ---------------------------------------------------------------- Power

   The angle multiplied: z becomes |z| (z/|z|)^p. A whole number of times, so
   the figure has no seam; on one voice a circle at the fundamental becomes one
   at p times it, which changes the register rather than the brightness. A
   point-by-point bend, so it adds harmonics: kept only to compare with the
   Rosette. */
inline void powerStep(int p, double& x, double& y) {
  const cd z(x, y);
  const double m = std::abs(z);
  if (m <= 0) return;
  const cd u = z / m;
  cd v = 1;
  for (int k = 0; k < p; k++) v *= u;
  x = m * v.real(); y = m * v.imag();
}

/* ---------------------------------------------------------------- the type, at a voice or at the sum */
struct TypeState {
  SpinState spin;
  OrbitState orbit;
  RosetteState ros;
};

inline SpinSettings spinNow() {
  const Config& c = config();
  SpinSettings s;
  s.rateHz = c.get("RATE", 0); s.ratio = c.get("RATIO", 0); s.hand = c.get("HAND", 1); s.mid = c.get("MID", 0) != 0;
  s.mix = c.get("MIX", 1); s.feedback = c.get("FEEDBACK", 0); s.twist = c.get("TWIST", 0) * kPi / 180;
  s.timeMs = c.get("TIME", 0); s.lowKeep = c.get("LOWKEEP", 0); s.sections = static_cast<int>(c.get("SECTIONS", 4));
  return s;
}
inline OrbitSettings orbitNow() {
  const Config& c = config();
  OrbitSettings s;
  s.shape = static_cast<int>(c.get("SHAPE", 0)); s.pitch = c.get("PITCH", 1); s.decayMs = c.get("DECAY", 300);
  s.split = c.get("SPLIT", 0); s.hand = c.get("HAND", 0); s.angle = c.get("ANGLE", 0); s.amount = c.get("AMOUNT", 1);
  return s;
}

inline void typeStep(TypeState& st, double hz, double rate, double& x, double& y) {
  const Config& c = config();
  const std::string& t = c.type;
  if (t == "spin") spinStep(spinNow(), st.spin, hz, rate, x, y);
  else if (t == "orbit") orbitStep(orbitNow(), st.orbit, hz, rate, x, y);
  else if (t == "rosette" || t == "comb") {
    RosetteSettings s;
    s.petals = static_cast<int>(std::lround(c.get("PETALS", 3))); s.cls = c.get("CLS", -1); s.comb = t == "comb";
    rosetteStep(s, st.ros, hz, rate, x, y);
  } else if (t == "power") {
    const double mix = c.get("MIX", 1);
    double px = x, py = y;
    powerStep(static_cast<int>(std::lround(c.get("POWER", 2))), px, py);
    x = (1 - mix) * x + mix * px; y = (1 - mix) * y + mix * py;
  }
}

/* ---------------------------------------------------------------- Afterglow

   An echo whose decay follows a phosphor's. Light from a phosphor does not
   fade at a fixed rate: bright light fades fast and dim light lingers (the
   Becquerel law, I = I0 / (1 + k I0 t)), so a loud hit and a soft one end in
   the same faint ghost. Here each pass's gain is the plain echo's divided by
   1 + 20 Kinetics times the figure's radius (followed, 5 ms up and 60 ms
   down): at Kinetics nought it is an ordinary feedback delay, exactly. The
   plain echo's gain is set by a half-life: the screen's Persistence's
   half-life times Glow, so the echo fades with the trace. Two-phosphor adds a
   second, slower tail fed from the first, darker (a low pass at 1.6 kHz) and
   four times as long. */
struct AfterglowState {
  LineC line, line2;
  double env = 0;
  double lp = 0, lp2 = 0;
  cd lpz = 0;
  DcBlockC dc, dc2;
};
inline void afterglowStep(AfterglowState& st, double rate, double& x, double& y) {
  const Config& c = config();
  const double timeMs = c.get("TIME", 250), half = c.get("HALF", 0.6), kin = c.get("KINETICS", 0);
  const double two = c.get("TWO", 0), mix = c.get("MIX", 0.35);
  st.line.size(static_cast<int>(rate * 2.1)); st.line2.size(static_cast<int>(rate * 2.1));
  const double D = timeMs * rate / 1000;
  const double gBase = std::pow(0.5, (timeMs / 1000) / std::fmax(0.01, half));
  const cd back = st.line.read(D - 1);
  const double m = std::abs(back);
  st.env += (m - st.env) * (m > st.env ? 1 - std::exp(-1 / (0.005 * rate)) : 1 - std::exp(-1 / (0.06 * rate)));
  const double g = gBase / (1 + 20 * kin * st.env);
  const cd in(x, y);
  const cd w = in + g * st.dc.step(limitRadius(back), dcK(rate));
  st.line.push(w);
  cd wet = w - in;  // the echoes, not the dry again
  if (two > 0) {
    const double D2 = D * 1.5, g2 = std::pow(0.5, (timeMs * 1.5 / 1000) / std::fmax(0.01, 4 * half));
    const cd b2 = st.line2.read(D2 - 1);
    const double a = 1 - std::exp(-kTau * 1600 / rate);
    st.lpz += a * (b2 - st.lpz);
    const cd w2 = two * wet + g2 * st.dc2.step(limitRadius(st.lpz), dcK(rate));
    st.line2.push(w2);
    wet += w2;
  }
  const cd out = in + mix * wet / 0.35;
  x = out.real(); y = out.imag();
}

/* ---------------------------------------------------------------- the Delay's fade (round 2)

   Afterglow as a choice on the Delay rather than a module of its own (the
   owner's question after round 1): the instrument's own Delay, every setting
   as it is, with the feedback a pass is given replaced. FADE=phosphor divides
   it by 1 + 20 Kinetics times what is coming back (its radius, followed 5 ms
   up and 60 ms down), as Afterglow did: bright echoes fall away fast, faint
   ones linger. HALF, in seconds, sets the feedback itself from a half-life
   instead of the Feedback knob ("Follows persistence": the screen's half-life
   times 20), so an echo halves in that time whatever the delay's time. With
   neither asked the Delay is the core's to the bit. State is kept a delay
   line's, by its address. */
inline double delayFade(double fb, const void* key, double echoL, double echoR, double delaySamples, double rate) {
  const Config& c = config();
  const bool phosphor = c.has("KINETICS"), follows = c.has("HALF");
  if (!phosphor && !follows) return fb;
  if (follows) fb = std::fmin(0.95, std::pow(0.5, delaySamples / rate / std::fmax(0.01, c.get("HALF", 0.6))));
  if (!phosphor) return fb;
  static std::map<const void*, double> envs;
  double& env = envs[key];
  const double m = std::sqrt(echoL * echoL + echoR * echoR);
  env += (m - env) * (m > env ? 1 - std::exp(-1 / (0.005 * rate)) : 1 - std::exp(-1 / (0.06 * rate)));
  return fb / (1 + 20 * c.get("KINETICS", 0) * env);
}

/* Vortex as a choice on the Delay (round 3): "shift each repeat". What comes
   back is shifted cleanly by SHIFT hertz (each channel made analytic and
   turned) before it is heard and fed back, so every pass is shifted again: the
   k-th repeat k times SHIFT away, a spiral. With SHIFT unset the Delay is the
   core's to the bit. */
struct DelayShiftState { Hilbert hl, hr; Phasor ph; };
inline void delayShift(const void* key, double& echoL, double& echoR, double rate) {
  const Config& c = config();
  if (!c.has("SHIFT")) return;
  static std::map<const void*, DelayShiftState> st;
  DelayShiftState& s = st[key];
  const cd e = s.ph.step(c.get("SHIFT", 0) / rate);
  echoL = (s.hl.step(echoL) * e).real();
  echoR = (s.hr.step(echoR) * e).real();
}

/* ---------------------------------------------------------------- Drift

   A frequency-shift ensemble: three to six copies of the sound, each its own
   delay (spread over Delay's 5 to 30 ms) and its own slow, unrelated shift
   (Rate times 0.61, -0.83, 1.00, -1.17, 1.37, -1.53 hertz), so every partial
   beats at the same rate and nothing wobbles in pitch: motion without vibrato.
   Wander walks each shift on its own (smoothed noise). The copies are high
   passed at 150 Hz so the bass stays dry and centred. WIDTH (round 2) puts the
   copies to alternate sides: copy i is heard (1 + p) times in the left and
   (1 - p) in the right, p = +-WIDTH by turns, so the two ears hear different
   copies. At nought every copy is in both ears alike, as in round 1, which
   added motion but no difference between the ears; the Chorus moves its two
   ears in opposite phase, which is why round 1's Drift sounded narrower
   beside it. Proposed in the research
   as "Shimmer", which collides with the shimmer reverb, so "Drift" here. */
struct DriftState {
  Hilbert hl, hr;
  Crossover xl, xr;
  LineC line, lineR;
  std::array<Phasor, 6> ph;
  std::array<double, 6> walk {}, walkV {};
  unsigned seed = 12345;
};
inline double driftNoise(unsigned& s) { s = s * 1664525u + 1013904223u; return (s >> 8) / 8388608.0 - 1; }
inline void driftStep(DriftState& st, double rate, double& x, double& y) {
  const Config& c = config();
  const int n = std::max(1, std::min(6, static_cast<int>(std::lround(c.get("COPIES", 4)))));
  const double delay = c.get("DELAY", 15), rateHz = c.get("RATE", 0.5), wander = c.get("WANDER", 0), mix = c.get("MIX", 0.5);
  const double width = c.get("WIDTH", 0);
  /* SPREAD (round 3, the rescaled Width's second half): the right ear's copies
     read the delays in the other order and shift the other way, so the two
     ears' copies are unrelated as well as apart. */
  const double spread = c.get("SPREAD", 0);
  st.line.size(static_cast<int>(rate * 0.1));
  double lowL, lowR, hiL, hiR;
  st.xl.set(150, rate); st.xr.set(150, rate);
  st.xl.split(x, lowL, hiL); st.xr.split(y, lowR, hiR);
  const cd aL = st.hl.step(hiL), aR = st.hr.step(hiR);
  st.line.push(aL);
  st.lineR.size(static_cast<int>(rate * 0.1));
  st.lineR.push(aR);
  constexpr std::array<double, 6> rates = { 0.61, -0.83, 1.00, -1.17, 1.37, -1.53 };
  double wl = 0, wr = 0;
  for (int i = 0; i < n; i++) {
    const double d = (n == 1 ? 0.5 : static_cast<double>(i) / (n - 1)) * (delay - 5) + 5;
    // Wander: a random walk on the shift, smoothed, about Rate wide.
    st.walkV[static_cast<std::size_t>(i)] += (driftNoise(st.seed) - st.walkV[static_cast<std::size_t>(i)]) * (1 / (0.2 * rate));
    st.walk[static_cast<std::size_t>(i)] += st.walkV[static_cast<std::size_t>(i)] * 40 / rate;
    st.walk[static_cast<std::size_t>(i)] *= 1 - 0.3 / rate;
    const double hz = rateHz * (rates[static_cast<std::size_t>(i)] + wander * st.walk[static_cast<std::size_t>(i)]);
    const cd e = st.ph[static_cast<std::size_t>(i)].step(hz / rate);
    const double back = d * rate / 1000;
    const double pan = (i % 2 == 0 ? 1 : -1) * width;
    wl += (1 + pan) * (st.line.read(back) * e).real();
    if (spread > 0) {
      // The mirror copy: the delay of copy n-1-i and the conjugate turn.
      const int j = n - 1 - i;
      const double dj = (n == 1 ? 0.5 : static_cast<double>(j) / (n - 1)) * (delay - 5) + 5;
      const double r1 = (st.lineR.read(back) * e).real(), r2 = (st.lineR.read(dj * rate / 1000) * std::conj(e)).real();
      wr += (1 - pan) * ((1 - spread) * r1 + spread * r2);
    } else {
      wr += (1 - pan) * (st.lineR.read(back) * e).real();
    }
  }
  const double sc = 1 / std::sqrt(static_cast<double>(n));
  x = lowL + (1 - mix * 0.5) * hiL + mix * sc * wl;
  y = lowR + (1 - mix * 0.5) * hiR + mix * sc * wr;
}

/* ---------------------------------------------------------------- at the Plane's place */
struct SumState {
  TypeState type;
  AfterglowState glow;
  DriftState drift;
};
inline void sumStep(SumState& st, double rate, double& x, double& y) {
  const Config& c = config();
  if (typeOnSum(sumPoly())) typeStep(st.type, sumHz(), rate, x, y);
  if (c.rack == "afterglow") afterglowStep(st.glow, rate, x, y);
  else if (c.rack == "drift") driftStep(st.drift, rate, x, y);
}

}  // namespace proto
