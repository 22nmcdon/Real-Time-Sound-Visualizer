// Three modelled pianos for the lead-over-bed study (5 Dec). Study-only: not
// the core, not shipped, and nothing under core/include includes it. Each is a
// voice a note long, struck by a velocity and let go by a damper, so that the
// one that wins can be lifted into the core as a Shape whose voice keeps its
// own state (web/docs/lead-over-bed.md, part b, says how and what it costs).
//
// All three share the piano's measured laws, from the literature rather than
// from any recording (no sample is read here or anywhere in the study):
//
// - Inharmonicity: a stiff string's partials run sharp, f_n = n f0 sqrt(1 + B
//   n^2) / sqrt(1 + B), with B rising from about 1e-4 in the wound bass to 1e-2
//   at the top (Fletcher, Blackham and Stratton 1962; Fletcher and Rossing).
// - Hammer: a felt whose contact time shortens as it is struck harder and as
//   the strings get shorter, so a loud note is brighter (Hall 1986; Askenfelt
//   and Jansson 1990; Stulov 1995 for the felt's stiffening).
// - Strike point: the hammer at about an eighth of the string, so the eighth
//   harmonic and its multiples are weak (the comb sin(n pi beta)).
// - Two-stage decay: two or three unison strings slightly mistuned, whose
//   in-phase motion drives the bridge and dies fast (the prompt sound) and
//   whose out-of-phase motion lingers (the aftersound) (Weinreich 1977).
// - Loss: a partial's decay rate b1 + b3 w^2 (Bank 2000, after Chaigne and
//   Askenfelt 1994), so the top of a note dies first.
//
// Model "modal" is those laws and nothing else: a bank of decaying partials a
// note, the additive form of modal synthesis. Model "board" adds a soundboard
// (a bank of fixed resonances under every note) and the hammer's thump, and a
// third unison string above the bass. Model "guide" is a digital waveguide: two
// strings a note as delay loops with a dispersion filter for the stiffness and
// a loss filter, coupled through a shared bridge so the double decay is not
// written in but happens (Smith 1992; Van Duyne and Smith 1994; Bank,
// Valimaki, Sujbert and Karjalainen 2003), struck by a hammer pulse and heard
// through the same soundboard.
#pragma once
#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdint>
#include <vector>

namespace piano {

constexpr double kPi = 3.14159265358979323846;
using Cplx = std::complex<double>;
constexpr int kDisp = 6;   // first-order allpasses in a waveguide's dispersion filter
constexpr int kDispMax = 24;   // round 34: as many as a bass string may use (its count a parameter, kDisp unless given)

inline double hzOf(int key) { return 440.0 * std::pow(2.0, (key - 69) / 12.0); }

// B by key: flat in the wound bass, then rising two decades to the top.
inline double inharmonicity(int key) {
  return std::pow(10.0, -4.0 + 2.0 * std::max(0, key - 33) / 75.0);
}
// The aftersound's T60 for the fundamental, seconds: 35 s at C2, 15 at middle C, 6.8 at C6.
inline double afterT60(int key) { return 60.0 * std::pow(2.0, -(key - 21) / 20.0); }
// Where the hammer strikes, as a fraction of the string: an eighth in the middle, nearer the end above.
inline double strikeAt(int key) { return 0.122 - 0.05 * std::clamp(key - 21, 0, 87) / 87.0; }
// The felt's contact time, seconds: longer low and soft, shorter high and hard.
inline double contact(int key, double v) {
  return 1.0e-3 * std::pow(2.0, -(key - 60) / 30.0) * (2.0 - 1.25 * v);
}
// The hammer's spectrum at f: flat to 1 / contact, then 12 dB an octave.
inline double hammerAt(double f, double tau) {
  const double x = f * tau * 1.1;
  return 1.0 / std::sqrt(1.0 + x * x * x * x);
}
// How loud a velocity strikes: about 34 dB from 0.1 to 1.
inline double strikeGain(double v) { return std::pow(std::max(v, 0.02), 1.7); }
// The dampers stop above F6, as a real action's do. (Round 34: the last damped key is settable; its default, E6, is as it was. Haigh,
// Dunkerley and Rogers, the halo's own source in piano4.h, leave G#6 to C8 undamped, so their last damped key is G6: dampedTop 92.)
inline int dampedTop = 89;
inline bool damped(int key) { return key < dampedTop; }
inline double damperT60(int key) { return 0.12 + 0.25 * std::max(0, 60 - key) / 39.0; }

// A partial's decay rate (amplitude, 1/s) at w (rad/s) on a key whose fundamental decays at s1.
inline double lossAt(double s1, double w, double w1) { return s1 + 2e-8 * (w * w - w1 * w1); }

inline double panOf(int key) { return std::clamp((key - 60) / 48.0, -0.6, 0.6); }

// ---------------------------------------------------------------------------
// The soundboard: fixed resonances under every note, heard beside the dry.
struct Biquad {
  double b0 = 0, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  static Biquad band(double fs, double f, double q, double gain) {
    Biquad b; const double w = 2 * kPi * f / fs, al = std::sin(w) / (2 * q), a0 = 1 + al;
    b.b0 = gain * al / a0; b.b1 = 0; b.b2 = -gain * al / a0;
    b.a1 = -2 * std::cos(w) / a0; b.a2 = (1 - al) / a0;
    return b;
  }
  double step(double x) {
    const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y;
  }
};
struct Soundboard {
  std::vector<Biquad> modes;
  explicit Soundboard(double fs) {
    const double f[] = { 92, 138, 210, 318, 455, 640, 905, 1290, 1850, 2700 };
    const double g[] = { 0.9, 1.0, 0.8, 0.9, 0.7, 0.75, 0.6, 0.5, 0.4, 0.3 };
    for (int i = 0; i < 10; i++) modes.push_back(Biquad::band(fs, f[i], 7.0, g[i]));
  }
  double step(double x) { double y = 0; for (auto& m : modes) y += m.step(x); return y; }
};

// ---------------------------------------------------------------------------
// "modal" and "board": a bank of decaying partials a note.
struct Component { Cplx z, turn; double amp, s, w; };
struct ModalVoice {
  int key = 60; double v = 0.5, fs = 48000; bool board = false, released = false, done = false;
  std::vector<Component> comps;
  double t = 0, tau = 0.001, thumpEnv = 0, thumpLp1 = 0, thumpLp2 = 0; uint32_t seed = 1;

  void start(int k, double vel, double rate, bool withBoard) {
    key = k; v = vel; fs = rate; board = withBoard;
    const double f0 = hzOf(k), B = inharmonicity(k), beta = strikeAt(k);
    tau = contact(k, v);
    const double s1 = 6.91 / afterT60(k), w1 = 2 * kPi * f0;
    const int strings = board && k >= 36 ? 3 : 2;
    const double detune = 1.1e-3 * 0.5;                // about a cent between the outer strings
    for (int n = 1; ; n++) {
      const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B);
      if (fn > 15000 || n > 64) break;
      const double a = std::sin(n * kPi * beta) * hammerAt(fn, tau);
      if (std::fabs(a) < 1e-4) continue;
      const double wn = 2 * kPi * fn, slow = lossAt(s1, wn, w1);
      // The in-phase motion (prompt) carries most of the strike and dies about six times faster.
      const double fast = slow * 4.0;
      auto add = [&](double ratio, double share, double s) {
        Component c; c.z = Cplx(0, 0); c.amp = a * share;
        c.turn = std::polar(std::exp(-s / fs), 2 * kPi * fn * ratio / fs);
        c.z = Cplx(1, 0);
        c.s = s; c.w = wn;
        comps.push_back(c);
      };
      add(1.0 - detune, 0.65, fast);
      if (strings == 2) add(1 + detune, 0.35, slow);
      else { add(1 + detune, 0.2, slow); add(1 - detune * 2.4, 0.15, slow * 1.15); }
    }
    seed = 2166136261u ^ static_cast<uint32_t>(k * 977 + static_cast<int>(vel * 1000));
  }
  void release() {
    if (released || !damped(key)) { released = true; return; }
    released = true;
    const double sd = 6.91 / damperT60(key);
    for (auto& c : comps) {
      const double s = c.s + sd * (1 + c.w / (2 * kPi * 2000));
      c.turn = std::polar(std::exp(-s / fs), std::arg(c.turn));
    }
  }
  double noise() { seed = seed * 1664525u + 1013904223u; return (static_cast<int32_t>(seed) / 2147483648.0); }
  double step() {
    double y = 0;
    // The rotation written out: std::complex's operator* checks for infinities at every multiply
    // without -ffast-math (__muldc3), which made this loop eight times slower than its arithmetic.
    for (auto& c : comps) {
      const double zr = c.z.real(), zi = c.z.imag(), tr = c.turn.real(), ti = c.turn.imag();
      y += c.amp * zi;
      c.z = Cplx(zr * tr - zi * ti, zr * ti + zi * tr);
    }
    // The felt's contact rounds the first moment: the partials' sum rises over the contact time.
    const double rise = t < tau ? 0.5 - 0.5 * std::cos(kPi * t / tau) : 1.0;
    y *= rise;
    if (board) {
      // The hammer's thump on the board: low noise, by velocity squared, gone in about 40 ms.
      const double env = t < 0.002 ? t / 0.002 : std::exp(-(t - 0.002) / 0.012);
      const double a = std::exp(-2 * kPi * 420 / fs);
      thumpLp1 = (1 - a) * noise() + a * thumpLp1; thumpLp2 = (1 - a) * thumpLp1 + a * thumpLp2;
      y += 1.6 * v * env * thumpLp2 * std::pow(2.0, -(key - 48) / 36.0);
    }
    t += 1 / fs;
    // Every block, a partial 140 dB down is let go: left to decay it reaches the denormals, where the
    // arithmetic is a hundred times slower (in the core, a voice's bank would be a fixed array and a
    // partial so quiet skipped rather than erased).
    if ((static_cast<int>(t * fs) & 1023) == 0) {
      comps.erase(std::remove_if(comps.begin(), comps.end(), [](const Component& c) { return std::fabs(c.amp) * std::abs(c.z) < 1e-7; }), comps.end());
      if (comps.empty() && t > 0.1) done = true;
    }
    return y * strikeGain(v);
  }
};

// ---------------------------------------------------------------------------
// "guide": two strings a note as waveguides, coupled through the bridge.
struct Allpass1 {
  double a = 0, x1 = 0, y1 = 0;
  double step(double x) { const double y = a * x + x1 - a * y1; x1 = x; y1 = y; return y; }
};
// The phase delay, in samples, of a first-order allpass (a + z^-1)/(1 + a z^-1) at w rad/sample.
inline double apDelay(double a, double w) {
  const Cplx z = std::polar(1.0, -w), h = (a + z) / (1.0 + a * z);
  return -std::arg(h) / w;
}
inline double lpDelay(double a, double w) {      // y = (1-a) x + a y1
  const Cplx z = std::polar(1.0, -w), h = (1 - a) / (1.0 - a * z);
  return -std::arg(h) / w;
}
inline double lpMag(double a, double w) { const Cplx z = std::polar(1.0, -w); return std::abs((1 - a) / (1.0 - a * z)); }

struct GuideString {
  std::vector<double> line; int at = 0, n = 0; Allpass1 frac; Allpass1 disp[kDisp]; double lpA = 0, lpY = 0, g = 1;
  double out = 0;
  // Read the loop's end and run it through the filters; the input is added by the caller.
  double tap() {
    int r = at - n; if (r < 0) r += static_cast<int>(line.size());
    double x = line[static_cast<std::size_t>(r)];
    x = frac.step(x);
    for (auto& d : disp) x = d.step(x);
    lpY = (1 - lpA) * x + lpA * lpY;
    return g * lpY;
  }
  void write(double x) { line[static_cast<std::size_t>(at)] = x; at = (at + 1) % static_cast<int>(line.size()); }
};

struct GuideVoice {
  int key = 60; double v = 0.5, fs = 48000; bool released = false, done = false;
  GuideString s[2]; double kappa = 0, t = 0, tau = 0.001, peak = 0; int combN = 0;
  std::vector<double> pulse; std::size_t pAt = 0; std::vector<double> past; int pastAt = 0;

  // The loop's total phase delay in samples at w, for a dispersion coefficient and a fractional allpass.
  static double loopDelay(int n, double fa, double da, double la, double w, int nd = kDisp) {
    return n + apDelay(fa, w) + nd * apDelay(da, w) + lpDelay(la, w);
  }
  // The loop's m-th resonance, rad/sample: where its phase delay times w is 2 pi m.
  static double resonance(int n, double fa, double da, double la, int m, double guess, int nd = kDisp) {
    double lo = guess * 0.8, hi = guess * 1.25;
    auto F = [&](double w) { return w * loopDelay(n, fa, da, la, w, nd) - 2 * kPi * m; };
    for (int i = 0; i < 60; i++) { const double mid = 0.5 * (lo + hi); (F(mid) > 0 ? hi : lo) = mid; }
    return 0.5 * (lo + hi);
  }
  // Tune a string to f (Hz): integer length and the fractional allpass for a dispersion and loss filter.
  static void tune(double f, double fs, double da, double la, int& n, double& fa, int nd = kDisp) {
    const double w = 2 * kPi * f / fs, want = fs / f;
    const double rest = nd * apDelay(da, w) + lpDelay(la, w);
    double d = want - rest; n = static_cast<int>(std::floor(d - 0.5)); double fr = d - n;   // fr in [0.5, 1.5)
    fa = (1 - fr) / (1 + fr);
    for (int i = 0; i < 4; i++) {          // the allpass's delay is fr only at dc: correct at f
      const double got = n + apDelay(fa, w) + rest; fr += want - got; fa = (1 - fr) / (1 + fr);
    }
  }

  void start(int k, double vel, double rate) {
    key = k; v = vel; fs = rate;
    const double f0 = hzOf(k), B = inharmonicity(k), w0 = 2 * kPi * f0 / fs;
    tau = contact(k, v);
    // The loss filter: the fundamental decays at the aftersound's rate, partial 8 (or 4 kHz) by b3.
    const double s1 = 6.91 / afterT60(k);
    const double fHi = std::min(4000.0, 8 * f0), sHi = lossAt(s1, 2 * kPi * fHi, 2 * kPi * f0);
    // per pass the gain is exp(-s / f0); the lowpass's fall from f0 to fHi has to be exp(-(sHi - s1)/f0).
    const double wantFall = std::exp(-(sHi - s1) / f0);
    double lo = 0, hi = 0.99;
    for (int i = 0; i < 50; i++) {
      const double a = 0.5 * (lo + hi), fall = lpMag(a, 2 * kPi * fHi / fs) / lpMag(a, w0);
      (fall < wantFall ? hi : lo) = a;
    }
    const double la = 0.5 * (lo + hi);
    // The dispersion: the coefficient whose resonances best fit the stiff string's first six partials.
    double bestA = 0, bestE = 1e30;
    for (double da = 0; da >= -0.92; da -= 0.02) {
      int n; double fa; tune(f0, fs, da, la, n, fa);
      if (n < 4) break;
      double e = 0;
      for (int m = 2; m <= 6; m++) {
        const double target = m * f0 * std::sqrt(1 + B * m * m) / std::sqrt(1 + B);
        if (target > fs * 0.45) break;
        const double got = resonance(n, fa, da, la, m, 2 * kPi * target / fs) * fs / (2 * kPi);
        const double c = 1200 * std::log2(got / target); e += c * c;
      }
      if (e < bestE) { bestE = e; bestA = da; }
    }
    const double detune[2] = { 1.0, 1.0 + 6.0e-4 };       // about a cent apart
    for (int i = 0; i < 2; i++) {
      int n; double fa; tune(f0 * detune[i], fs, bestA, la, n, fa);
      auto& st = s[i];
      st.n = n; st.line.assign(static_cast<std::size_t>(n + 8), 0.0); st.at = 0;
      st.frac.a = fa; for (auto& d : st.disp) d.a = bestA; st.lpA = la;
      st.g = std::exp(-s1 / f0) / lpMag(la, w0);
    }
    // The bridge: the strings' in-phase motion loses three times the aftersound's rate more, so it
    // dies four times as fast, as the modal model's prompt does.
    kappa = std::min(0.2, 3.0 * s1 / f0);
    // The hammer: a raised-cosine pulse of the contact time, put in at the strike point (a comb).
    // A raised cosine's first null is at twice the inverse of its length: shorter than the contact,
    // so its spectrum falls about where the modal model's hammer does rather than an octave lower.
    const int m = std::max(2, static_cast<int>(0.8 * tau * fs));
    pulse.resize(static_cast<std::size_t>(m));
    double sum = 0;
    for (int i = 0; i < m; i++) { pulse[static_cast<std::size_t>(i)] = 0.5 - 0.5 * std::cos(2 * kPi * (i + 0.5) / m); sum += pulse[static_cast<std::size_t>(i)]; }
    for (auto& p : pulse) p /= sum;
    combN = std::max(1, static_cast<int>(std::lround(2 * strikeAt(k) * s[0].n)));
    past.assign(static_cast<std::size_t>(combN + 1), 0.0); pastAt = 0;
  }
  void release() {
    if (released) return;
    released = true;
    if (!damped(key)) return;
    const double f0 = hzOf(key), sd = 6.91 / damperT60(key);
    for (auto& st : s) st.g *= std::exp(-sd / f0);
  }
  double step() {
    double p = pAt < pulse.size() ? pulse[pAt++] : 0.0;
    // The strike point's comb: the pulse less itself a round trip from the strike point later.
    const double old = past[static_cast<std::size_t>(pastAt)];
    past[static_cast<std::size_t>(pastAt)] = p; pastAt = (pastAt + 1) % static_cast<int>(past.size());
    const double exc = (p - old) * 0.5;
    const double a = s[0].tap(), b = s[1].tap();
    const double bridge = kappa * 0.5 * (a + b);
    // The hammer meets the unison unevenly (it is never level with every string), which is what puts
    // energy into the strings' out-of-phase motion, the aftersound, from the first moment.
    s[0].write(a - bridge + exc); s[1].write(b - bridge + 0.4 * exc);
    t += 1 / fs;
    // Gone once a whole block has stayed quiet: the two strings cross nought together, so one sample says nothing.
    peak = std::max(peak, std::fabs(a) + std::fabs(b));
    if ((static_cast<int>(t * fs) & 1023) == 0) { if (t > 0.05 && peak < 1e-10) done = true; peak = 0; }
    // What the board hears is the force at the bridge: the strings' sum.
    return (a + b) * strikeGain(v) * 18.0;
  }
};

}  // namespace piano
