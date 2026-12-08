// Round 12 of the piano (web/docs/lead-over-bed.md, "Round 12 of the piano"): a study, not the core.
//
// 1. The board's high band. Round 11's listening points heard each of the 256 modes by a Rayleigh integral over smooth mode
//    shapes; diag12.py found the board's radiation efficiency near one over 1.3 kHz (its power is right) but its smooth modes
//    beaming in narrow lobes, the player 8 to 17 dB under the hemisphere's mean in every band over 1.6 kHz. Over the crossover
//    the points hear the board as a statistical radiator instead: the board's own output (its radiated power law, round 11's
//    radiation in it, its random-sign side), each point a broad directivity gain (the player's shallow elevation 6 dB under, after
//    Chaigne, Cotte et al.'s broadened cone), and the player an explicit occlusion for the desk and keyframe: a shelf over 2 kHz
//    of -3 dB for the bass to -8 dB for the treble, by how much of the board's treble each register is driving now.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "piano.h"

namespace piano12 {
using piano::kPi;

// A second-order Butterworth section, low or high pass (two of them: a Linkwitz-Riley fourth order, whose halves sum flat).
struct Section {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
  static Section make(double fs, double f, bool high) {
    Section s; const double w = 2 * kPi * f / fs, c = std::cos(w), al = std::sin(w) / std::sqrt(2.0), a0 = 1 + al;
    s.b0 = (high ? (1 + c) : (1 - c)) / 2 / a0; s.b1 = (high ? -(1 + c) : (1 - c)) / a0; s.b2 = s.b0;
    s.a1 = -2 * c / a0; s.a2 = (1 - al) / a0; return s;
  }
  double step(double x) { const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; }
};
struct LR4 {
  Section a, b;
  void make(double fs, double f, bool high) { a = Section::make(fs, f, high); b = Section::make(fs, f, high); }
  double step(double x) { return b.step(a.step(x)); }
};

// The player's occlusion: the share of the treble each register drives (three buses, high-passed at 2 kHz, their power smoothed
// over 20 ms) weights its shelf, so a treble run is shadowed most and a chord across the keyboard by its own mixture.
struct Occlusion {
  double dbBass = -3, dbMid = -5.5, dbTreble = -8;
  double fs = 48000, aHp = 0, aSm = 0, aShelf = 0; double hx[3] = {}, hy[3] = {}, pw[3] = {};
  double lpL = 0, lpR = 0;
  void make(double rate) { fs = rate; aHp = std::exp(-2 * kPi * 2000 / fs); aSm = std::exp(-1 / (0.02 * fs)); aShelf = aHp; }
  static int bus(int key) { return key < 48 ? 0 : key < 84 ? 1 : 2; }
  // The registers' drives this sample (each voice's string signal summed into its bus).
  double gain(const double drive[3]) {
    double num = 0, den = 1e-30; const double db[3] = { dbBass, dbMid, dbTreble };
    for (int i = 0; i < 3; i++) {
      hy[i] = aHp * (hy[i] + drive[i] - hx[i]); hx[i] = drive[i];
      pw[i] = (1 - aSm) * hy[i] * hy[i] + aSm * pw[i]; num += pw[i] * db[i]; den += pw[i];
    }
    return std::pow(10.0, num / den / 20);
  }
  void shelf(double& l, double& r, double g) {
    lpL = (1 - aShelf) * l + aShelf * lpL; lpR = (1 - aShelf) * r + aShelf * lpR;
    l = lpL + g * (l - lpL); r = lpR + g * (r - lpR);
  }
};

// 2. The lid, rebuilt from research-lid.md, by listening point (tables/lid12_params.txt, a row a point: 1 close, 2 player,
//    3 audience) and one cavity for all (tables/lid12_res.txt, the bank's seven gains, fitted to BiVib's closed minus open at the
//    bench by lidfit12.py). The board's upper face is what the listening points hear; its lower face reaches them by the floor, in
//    antiphase and low-passed (round 11's underside), and no lid state touches it.
//    - Open and half (the short stick): the rim's shadow on the direct sound above 300 Hz, the lid's image as three taps spread
//      across the board, high-passed at 130 Hz at 6 dB an octave (Rindel's limit), and a shadow edge: the image's highs over an
//      edge frequency down by an edge depth where the point is outside the lid's treble lobe. Half: the image 3 dB weaker, its
//      highs 3 dB down, and the wedge between board and lid a weak feedback comb (2d/c, g 0.3, low-passed).
//    - Closed: the upper face through the cavity - four lateral modes and a cross mode (90 to 236 Hz, Q 10) and two height modes
//      (650, 880 Hz, Q 4) - beside the leak, a shelf at 200 Hz (its lows and highs by point: the player near flat, by the desk's
//      opening, as BiVib heard it; the audience 10 dB down above 200 Hz and up below, as DPA's).
//    - Removed: no image; the faces' cancellation at the lowest notes, a share of a first-order low pass taken off.
struct Lid12 {
  enum State { Open, Half, Closed, Removed } state = Open;
  // by point
  int taps = 3;   // round 13 spreads the image over more taps (round 12's three, unchanged, by default)
  double imgLevel = -16, imgDelay = 0.0025, spread = 0.0006, shadowDb = 0, edgeHz = 2000, edgeDb = 0, leakLoDb = 0, leakHiDb = 0,
         remK = 0.5, remHz = 90, underDelay = 0.0006, underLevel = -16;
  // the cavity
  static constexpr int kRes = 7;
  double resF[kRes] = { 90, 118, 148, 180, 236, 650, 880 }, resQ[kRes] = { 10, 10, 10, 10, 10, 4, 4 }, resG[kRes] = {};
  piano::Biquad bank[kRes];
  double fs = 48000; std::vector<double> buf; int w = 0;
  double hpX = 0, hpY = 0, aHp = 0, lpS = 0, aS = 0, lpE = 0, aE = 0, lpU = 0, aU = 0, lpK = 0, aK = 0, lpLeak = 0, aLeak = 0, lpR = 0, aR = 0, lpH = 0, aH = 0;
  std::vector<double> comb; int cw = 0; int combN = 1;
  void make(double rate) {
    fs = rate; buf.assign(static_cast<std::size_t>(0.012 * fs) + 4, 0.0);
    aHp = std::exp(-2 * kPi * 130 / fs); aS = std::exp(-2 * kPi * 300 / fs); aE = std::exp(-2 * kPi * edgeHz / fs); aU = std::exp(-2 * kPi * 300 / fs);
    aLeak = std::exp(-2 * kPi * 200 / fs); aR = std::exp(-2 * kPi * remHz / fs); aK = std::exp(-2 * kPi * 3000 / fs); aH = std::exp(-2 * kPi * 2000 / fs);
    for (int i = 0; i < kRes; i++) bank[i] = piano::Biquad::band(fs, resF[i], resQ[i], resG[i]);
    combN = std::max(1, static_cast<int>(std::lround(0.0018 * fs))); comb.assign(static_cast<std::size_t>(combN), 0.0);
  }
  double at(double d) const {
    const double pos = w - d * fs; int i0 = static_cast<int>(std::floor(pos)); const double fr = pos - i0;
    auto get = [&](int i) { const int n = static_cast<int>(buf.size()); i %= n; if (i < 0) i += n; return buf[static_cast<std::size_t>(i)]; };
    return (1 - fr) * get(i0) + fr * get(i0 + 1);
  }
  double step(double x) {
    buf[static_cast<std::size_t>(w)] = x; if (++w == static_cast<int>(buf.size())) w = 0;
    double y = x;
    if (state == Open || state == Half) {
      if (shadowDb != 0) { lpS = (1 - aS) * x + aS * lpS; y = lpS + std::pow(10.0, shadowDb / 20) * (x - lpS); }
      const double g = std::pow(10.0, (imgLevel - (state == Half ? 3 : 0)) / 20) / 3;
      double s = 0;
      if (taps == 3) s = g * (at(imgDelay - spread) + at(imgDelay) + at(imgDelay + spread));
      else { const double gt = g * 3.0 / taps; for (int k = 0; k < taps; k++) s += gt * at(imgDelay - spread + 2 * spread * k / (taps - 1)); }   // round 13: more taps
      hpY = aHp * (hpY + s - hpX); hpX = s; s = hpY;                                  // Rindel's 130 Hz, 6 dB an octave
      lpE = (1 - aE) * s + aE * lpE; s = lpE + std::pow(10.0, edgeDb / 20) * (s - lpE);  // the shadow edge
      if (state == Half) {
        const double back = comb[static_cast<std::size_t>(cw)]; lpK = (1 - aK) * back + aK * lpK;
        const double v = s + 0.3 * lpK; comb[static_cast<std::size_t>(cw)] = v; cw = (cw + 1) % combN; s = v;
        lpH = (1 - aH) * s + aH * lpH; s = lpH + std::pow(10.0, -3 / 20.0) * (s - lpH);
      }
      y += s;
    } else if (state == Closed) {
      lpLeak = (1 - aLeak) * x + aLeak * lpLeak;
      double c = std::pow(10.0, leakLoDb / 20) * lpLeak + std::pow(10.0, leakHiDb / 20) * (x - lpLeak);
      for (int i = 0; i < kRes; i++) c += bank[i].step(x);
      y = c;
    } else {
      lpR = (1 - aR) * x + aR * lpR; y = x - remK * lpR;
    }
    const double u = at(underDelay); lpU = (1 - aU) * u + aU * lpU; y -= std::pow(10.0, underLevel / 20) * lpU;   // the lower face
    return y;
  }
};

// 3. The knock by key, from research-knock.md: in place of one knock board struck by the hammer's force (one 91 Hz tap on every
//    key), each voice's key meets the keybed in a half-sine pulse - 2 ms wide at p to 0.5 ms at ff, its height the key's speed
//    times the hammer's mass (Conklin's 11 g in the bass to 3.5 g in the treble) over its width - timed against the hammer's
//    contact by touch (Askenfelt and Jansson, Goebl et al.: about 20 ms after at p, with it at mf, before it at f; before is held
//    at with, since a live instrument has no look-ahead; and each key's own 1 to 2 ms of regulation). The pulse drives a shared
//    keybed and rim bank of twelve modes (60 to 1000 Hz, Askenfelt's keybed, board and rim and the key's resonances) through each
//    key's weights sin(m pi x / L) along the keybed, the board through the key's own bridge weights, and per voice the hammer
//    shank's 260 Hz from A4 up and a short treble tick. Its level is the same at every key; the strings mask it where they are
//    loud. Placed by key a little wider than the tone: up to 4 dB and 0.5 ms between the ears.
struct KnockKey {
  static inline double tickBase = 1.0;
  static inline bool noShank = false, noTick = false;
  // The cost study's denormal guard ("kkdn"): a resonator ringing down from a pulse reaches 1e-308 within milliseconds (a tick at Q
  // 0.7) to seconds (the keybed's 60 Hz), where the processor slows many times over; a constant 1e-30 at its input keeps it out.
  static inline double dn = 0.0;   // the cost study's switches (kknoshank, kknotick): the work skipped, not zeroed
  // per voice
  double t0 = 0, width = 0.001, amp = 0, gl = 1, gr = 1; int lag = 0; long n = 0; bool on = false; double w[12] = {};
  piano::Biquad shank, tick; double shankG = 0, tickG = 0;
  static double mass(int key) { return 0.011 - (0.011 - 0.0035) * (key - 21) / 87.0; }
  static double scatter(int key) { uint32_t h = static_cast<uint32_t>(key) * 2654435761u; h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; return ((h & 0xffff) / 65535.0 - 0.5) * 3e-3; }
  void start(int key, double speed, double fs) {
    const double s = std::clamp((speed - 0.5) / (4.0 - 0.5), 0.0, 1.0);          // 0.5 m/s p ... 4 m/s f
    width = 0.002 - 0.0015 * s;
    const double off = s < 0.4 ? 0.020 * (0.4 - s) / 0.4 : 0.0;                    // after at p, with it from mf (before held at with)
    t0 = std::max(0.0, off + scatter(key)); amp = speed * mass(key) / width / (1.5 * 0.0080 / 0.00125);   // mf C4 about one
    const double p = (key - 21) / 87.0 - 0.5; gl = std::pow(10.0, -4.0 * 2 * p / 20); gr = std::pow(10.0, 4.0 * 2 * p / 20);
    lag = static_cast<int>(std::lround(0.0005 * 2 * std::fabs(p) * fs));
    shank = piano::Biquad::band(fs, 260, 8, 1.0); shankG = std::clamp((key - 69) / 15.0, 0.0, 1.0);
    // the tick: the impact's own broadband through the keyframe, at every key (Keane's residual is flat to 800 Hz and falls
    // 12 dB an octave over, so the knock cannot stop at the keybed's 1 kHz), more of it in the treble where it is exposed
    tick = piano::Biquad::band(fs, 2200, 0.7, 1.0); tickG = tickBase + 0.5 * std::clamp((key - 60) / 48.0, 0.0, 1.0);
    for (int m = 0; m < 12; m++) w[m] = std::sin((m + 1) * kPi * (key - 21 + 0.5) / 88.0);   // the keybed's weights, once a note
    n = 0; on = true;
  }
  double pulse(long i, double fs) const {
    const double t = i / fs - t0; return (t < 0 || t > width) ? 0.0 : amp * std::sin(kPi * t / width);
  }
  // this sample's pulse into the near and far channel (the far one late), and the shank and tick, per channel
  void step(double fs, double& pl, double& pr, double& el, double& er) {
    if (!on) { pl = pr = el = er = 0; return; }
    const double a = pulse(n, fs), b = pulse(n - lag, fs);
    const bool leftNear = gl >= gr; const double x = leftNear ? a : b, y = leftNear ? b : a;
    pl = gl * x; pr = gr * y;
    const double sh = (noShank || shankG == 0 ? 0.0 : shankG * shank.step(a + dn)) + (noTick ? 0.0 : tickG * tick.step(a + dn));
    el = gl * sh; er = gr * sh;
    if (++n > static_cast<long>((t0 + width + 0.15) * fs)) on = false;
  }
};
struct KeybedBank {
  static constexpr int kModes = 12;
  double f[kModes] = { 60, 95, 100, 150, 250, 290, 330, 440, 600, 750, 900, 1000 }, q[kModes] = { 15, 15, 15, 15, 12, 12, 12, 10, 10, 10, 10, 10 };
  static inline double lowGain = 0.1;   // the four modes under 200 Hz (Keane: the residual flat to 800 Hz, not a thud)
  piano::Biquad l[kModes], r[kModes];
  void make(double fs) { for (int i = 0; i < kModes; i++) { l[i] = piano::Biquad::band(fs, f[i], q[i], f[i] < 200 ? lowGain : 1.0); r[i] = l[i]; } }
  static double weight(int key, int m) { const double x = (key - 21 + 0.5) / 88.0; return std::sin((m + 1) * kPi * x); }
  void step(const double inL[kModes], const double inR[kModes], double& outL, double& outR) {
    outL = outR = 0; const double d = KnockKey::dn; for (int i = 0; i < kModes; i++) { outL += l[i].step(inL[i] + d); outR += r[i].step(inR[i] + d); }
  }
};

// The cost study's candidate for the knock's way into the board: four shared modes (the board's low region, Q 8) driven through
// each key's weights along the bridge, in place of the 256-mode board's own per-key drive ("kkbm").
struct BoardFew {
  static constexpr int kModes = 4;
  double f[kModes] = { 110, 180, 260, 400 }; piano::Biquad l[kModes], r[kModes];
  void make(double fs) { for (int i = 0; i < kModes; i++) { l[i] = piano::Biquad::band(fs, f[i], 8, 1.0); r[i] = l[i]; } }
  static double weight(int key, int m) { const double x = 0.1 + 0.8 * (key - 21) / 87.0; return std::sin((m + 1) * kPi * x); }
  void step(const double inL[kModes], const double inR[kModes], double& outL, double& outR) {
    outL = outR = 0; const double d = KnockKey::dn; for (int i = 0; i < kModes; i++) { outL += l[i].step(inL[i] + d); outR += r[i].step(inR[i] + d); }
  }
};

}  // namespace piano12
