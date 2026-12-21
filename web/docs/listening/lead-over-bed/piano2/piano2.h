// Round 2 of the lead-over-bed study's piano (7 Dec): round 1's C, the
// waveguide strings, struck by a hammer rather than a pulse, with the strings a
// piano has. Study-only, like ../piano.h, whose laws (stretch, decay, strike
// point, the dispersion fit) it reuses unchanged so that the only differences
// from round 1 are the ones named here. Nothing under core/ includes it.
//
// What changed from round 1, in the owner's order:
//
// 1. A hammer, not a pulse. Round 1 added a fixed raised cosine at an eighth
//    of the string: whatever the string did, the same force went in, which is
//    what a pluck is. Here the hammer is a mass on a felt spring, moving, and
//    the force at every sample is solved from how far the felt is squeezed
//    between the hammer and the string as the string moves under it (Chaigne
//    and Askenfelt 1994; Van Duyne, Pierce and Smith's wave digital hammer
//    1994; Bank 2000). So the string pushes back: contact shortens as the
//    hammer is faster and the felt stiffer, the waves reflected from the
//    agraffe come back while the felt is still on the string (the comb is
//    shaped by the contact, not fixed), and the hammer leaves when the string
//    throws it off - and can come back. Three felt laws, one at a time:
//      power   F = K d^p                          (Chaigne and Askenfelt)
//      hc      F = K d^p (1 + mu d')               (Hunt and Crossley 1975)
//      stulov  F = Q0 [d^p - eps/tau0 int d^p e^-(t-s)/tau0 ds]   (Stulov 1995)
//    and, to tell the hammer from the strings, "pulse": round 1's pulse into
//    round 2's strings.
// 2. Strings as a piano has them: one in the lowest ten notes (A0 to F#1),
//    two in the next eighteen (G1 to C3), three from C#3 up (the count
//    HyperPhysics gives for a grand; makes vary). Each a little out of tune
//    with its neighbours, all ending on one bridge whose motion they share, so
//    the in-phase motion pushes the bridge and dies fast and the rest lingers
//    (Weinreich 1977). A single string has two polarisations, the vertical one
//    the hammer drives and a horizontal one it barely touches, which is a
//    lone bass string's double decay (Weinreich again). The hammer is never
//    level with all three strings: each meets the felt a few hundredths of a
//    millimetre apart, which starts the unison's out-of-phase motion.
// 3. The rest of the piano ("full", on the hammer chosen): the strings not
//    damped ring in sympathy with the bridge (above F6 always, all of them
//    with the pedal down), the bass's longitudinal "phantom" partials, the
//    damper's landing, and a soundboard of 32 resonances in place of ten.
#pragma once
#include "../piano.h"
#include <array>
#include <map>
#include "fit_table.h"

namespace piano2 {

using piano::kPi;
using piano::hzOf;

// Fit is Stulov's law on the owner's research's numbers (piano2/research.md, 7 Dec): the hammer
// masses PASP quotes from Stulov, a speed range of 0.5 to 6 m/s, and the felt's stiffness fitted
// key by key (fit_table.h, fit_hammer.py) to Askenfelt and Jansson's contact times.
enum class Hammer { Pulse, Power, HC, Stulov, Fit };

// ---------------------------------------------------------------------------
// The piano's dimensions by key. Speaking lengths after the usual scaling (a
// shade under an octave's halving per octave in the treble, much slower in the
// wound bass, where a case limits them); tension about 750 N in the treble,
// more in the bass. The string's mass follows from its pitch, and its wave
// impedance R = T / (2 L f0) is what the hammer and the bridge push against.
inline int stringsOf(int key) { return key <= 30 ? 1 : key <= 48 ? 2 : 3; }
inline double lengthOf(int key) {
  const double l48 = 0.62 * std::pow(2.0, 12 * 0.88 / 12.0);
  return key >= 48 ? 0.62 * std::pow(2.0, -(key - 60) * 0.88 / 12.0) : l48 * std::pow(2.0, (48 - key) * 0.35 / 12.0);
}
inline double tensionOf(int key) { return key >= 48 ? 750.0 : 750.0 + 650.0 * (48 - key) / 27.0; }
inline double impedanceOf(int key) { return tensionOf(key) / (2 * lengthOf(key) * hzOf(key)); }

// The hammer by key: piecewise in log through the values Chaigne and Askenfelt (1994, part II)
// list for C2, C4 and C7 - mass 4.9, 2.97 and 2.2 g; felt K 4.0e8, 4.5e9 and 1.0e12 N/m^p; p 2.3,
// 2.5 and 3.0 - carried on at the ends. (Their paper could not be fetched in this session; the
// values are as Bank's thesis and the waveguide literature quote them.)
inline double interp(int key, const double* k, const double* v, int n) {
  if (key <= k[0]) return v[0] + (v[1] - v[0]) * (key - k[0]) / (k[1] - k[0]);
  for (int i = 1; i < n; i++) if (key <= k[i]) return v[i - 1] + (v[i] - v[i - 1]) * (key - k[i - 1]) / (k[i] - k[i - 1]);
  return v[n - 1] + (v[n - 1] - v[n - 2]) * (key - k[n - 1]) / (k[n - 1] - k[n - 2]);
}
inline double hammerMass(int key) {
  const double k[] = { 36, 60, 96 }, v[] = { 4.9e-3, 2.97e-3, 2.2e-3 };
  return std::clamp(interp(key, k, v, 3), 2.0e-3, 7.0e-3);
}
inline double feltK(int key) { const double k[] = { 36, 60, 96 }, v[] = { 8.60, 9.653, 12.0 }; return std::pow(10.0, interp(key, k, v, 3)); }
inline double feltP(int key) { const double k[] = { 36, 60, 96 }, v[] = { 2.3, 2.5, 3.0 }; return std::clamp(interp(key, k, v, 3), 2.2, 3.2); }
// The hammer's speed at the string from a MIDI velocity: 0.3 m/s at the softest, 5.4 at the
// hardest, a ratio per step (the range Askenfelt and Jansson measured from pp to ff).
inline double hammerSpeed(double v01) { return 0.3 * std::pow(18.0, std::clamp(v01, 0.0, 1.0)); }
// The fitted hammer's: 0.5 to 6 m/s, as the research advises.
inline double hammerSpeedFit(double v01) { return 0.5 * std::pow(12.0, std::clamp(v01, 0.0, 1.0)); }
// PASP's hammer mass by key number n (1 to 88), after Stulov: about 11 g in the bass and 5 at the top.
// Two to three times Chaigne and Askenfelt's at C4: a head's equivalent mass against its weighed one.
inline double hammerMassFit(int key) { const double n = key - 20; return (11.074 - 0.074 * n + 0.0001 * n * n) * 1e-3; }
// The contact times the fit aims at, struck at 100: about 4 ms in the bass, 2 at middle C forte and
// 0.7 at the top (Askenfelt and Jansson: "from about 4 ms in the bass to less than 1 ms in the highest
// treble"), log-linear by key between.
inline double contactTarget(int key) {
  if (key <= 36) return 4.0;
  return key <= 60 ? 4.0 * std::pow(0.5, (key - 36) / 24.0) : 2.0 * std::pow(0.35, (key - 60) / 48.0);
}
inline double fitLog(int key) {
  if (kFitN == 1) return kFitLog[0];
  if (key <= kFitKeys[0]) return kFitLog[0];
  for (int i = 1; i < kFitN; i++) if (key <= kFitKeys[i])
    return kFitLog[i - 1] + (kFitLog[i] - kFitLog[i - 1]) * (key - kFitKeys[i - 1]) / (kFitKeys[i] - kFitKeys[i - 1]);
  return kFitLog[kFitN - 1];
}
// Hunt and Crossley's damping, s/m: enough to lose about a fifth of the hammer's speed to the felt
// at a mezzo-forte strike (their restitution law, e = 1 - (2/3) mu v).
constexpr double kHCMu = 0.2;
// Stulov's hereditary felt: eps of the felt's force relaxes away over tau0. His fits put eps near
// 0.9 and tau0 at microseconds; we take 0.8 and 10 us, and set Q0 so that the slowly-loaded felt
// is Chaigne and Askenfelt's (Q0 (1 - eps) = K): a fast strike then meets a stiffer felt.
inline double kSpread = 1.0;   // how the felt's stiffness divides over the unison (Voice::start); 0.5 and 0 were tried, 7 Dec: the top's darkness is the strings' loss, not this
constexpr double kStulovEps = 0.8, kStulovTau = 1.0e-5;

// The unison's mistuning, cents, a fixed scatter by key within about a cent (Weinreich's tuners).
inline double scatter(int key, int i) {
  uint32_t h = 2166136261u ^ static_cast<uint32_t>(key * 7919 + i * 104729);
  h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
  return (h & 0xffff) / 65535.0 * 2 - 1;
}

// ---------------------------------------------------------------------------
// A delay line read d samples after it was written.
struct Line {
  std::vector<double> b; int w = 0;
  void make(int n) { b.assign(static_cast<std::size_t>(n + 2), 0.0); w = 0; }
  double read(int d) const { int r = w - d; if (r < 0) r += static_cast<int>(b.size()); return b[static_cast<std::size_t>(r)]; }
  void write(double x) { b[static_cast<std::size_t>(w)] = x; if (++w == static_cast<int>(b.size())) w = 0; }
};

// One string, or one polarisation of a lone string: velocity waves on two
// stretches, the hammer between them. A is the short side, the hammer to the
// agraffe and back (it reflects inverted); Bf runs from the hammer to the
// bridge and Bb back. The stiffness, the loss and the fraction of a sample
// that tunes it all sit where Bf meets the bridge, as in round 1.
struct Unit {
  Line A, Bf, Bb; int nA = 1, nBf = 1, nBb = 1;
  piano::Allpass1 fracA; bool hasA = false;   // round 35: the short side's fraction of a sample (strike35 2), lossless, so the strike sits where it is meant to
  piano::Allpass1 frac, disp[piano::kDispMax]; int nDisp = piano::kDisp; double lpA = 0, lpY = 0, g = 1;   // round 34: as many stages as the string uses
  double w = 1;          // how much of its motion the bridge feels (1 vertical, less horizontal)
  double share = 1;      // how much of the hammer it takes (the horizontal polarisation very little)
  double offset = 0;     // where its top sits against the felt, metres
  double y = 0;          // its displacement at the hammer
  double gD = 1, lpD = 0; // the damper's targets once released
  double g0 = 1, lp0 = 0;  // its undamped loop gain and low pass, for a re-strike after the damper began
  double vin = 0;        // what arrived at the bridge this sample
  double kf = 1;         // round 33: this string's share of the felt's stiffness (1 unless the unison is struck unequally)
  int of = 0;            // round 33: a horizontal polarisation's string (whose force it takes a share of; 0, the first, as before)
  double G = 0, uPrev = 0, dPrev = 0;   // its felt's memory (Stulov) and last squeeze (Hunt and Crossley)
  // Round 17's damper (study-only; off, fq < 0, every earlier round plays to the bit): a symmetric five-tap FIR after the low pass, its
  // delay two samples at every frequency and every setting, crossfaded from a pure delay (fq 0) to the damped string's (fq 1), so the
  // damper darkens the loop without moving its phase. Its two samples are taken from Bf when it is switched on (piano17.h).
  double fq = -1, fa0 = 1, fa1 = 0, fa2 = 0, fx[5] = {};
  double bridgeIn() {
    double x = Bf.read(nBf);
    x = frac.step(x);
    for (int j = 0; j < nDisp; j++) x = disp[j].step(x);
    lpY = (1 - lpA) * x + lpA * lpY;
    if (fq < 0) { vin = g * lpY; return vin; }
    fx[4] = fx[3]; fx[3] = fx[2]; fx[2] = fx[1]; fx[1] = fx[0]; fx[0] = lpY;
    vin = g * ((1 - fq) * fx[2] + fq * (fa0 * fx[2] + fa1 * (fx[1] + fx[3]) + fa2 * (fx[0] + fx[4])));
    return vin;
  }
};

struct Felt {
  Hammer law = Hammer::Power; double K = 0, p = 2.5, M = 3e-3;
};

struct Probe {             // what a strike did, for measures.py: contact, force, rebound
  std::vector<float> force; std::vector<std::pair<double, double>> contacts;
  double peak = 0, vIn = 0, vOut = 0, maxSqueeze = 0;
};

struct Voice {
  int key = 60; double v = 0.5, fs = 48000; Hammer law = Hammer::Power;
  std::vector<Unit> u; int strings = 3; double R = 2, gB = 0;
  // the hammer
  Felt felt; double yh = 0, vh = 0, Fprev = 0, t = 0; bool hammerOn = true; std::vector<double> Fi;
  // round 1's pulse, for Hammer::Pulse
  std::vector<double> pulse; std::size_t pAt = 0;
  // the damper
  bool released = false, done = false; double relT = 0, peak = 0;
  // phantom partials (bass), and the damper's thud
  bool full = false; double phantomK = 0, dcX = 0, dcY = 0; piano::Biquad lres; double thud = 0, thLp = 0; uint32_t seed = 1;
  double kLp1 = 0, kLp2 = 0, vh0 = 0;   // the knock's filter and the hammer's speed at the string
  double bridgeForce = 0;   // what this voice pushes the bridge with, for the sympathetic strings
  Probe* probe = nullptr; bool inContact = false; double contactStart = 0;

  bool noPhantom = false;   // the study's switch for measuring the phantoms by what they add
  // Round 3's options (piano3/), each off by default, so round 2 renders to the bit as it did:
  double topT60 = 0;        // > 0: the aftersound's T60 falls above C5 to this at C7 (log by key)
  bool unisonWide = false;  // the unison's mistuning drawn from 0.3 to 2 cents a key (the research)
  bool bensaHeard = false; // round 6's p (above)
  bool phantomOnly = false; // round 7: the bass's phantom partials without the rest of round 2's Full
  double noiseScale = 1;    // round 7: Full's key and damper noise, scaled (the optional noise study)
  bool bassB = false;       // round 7: the bass's B as published, the dispersion fitted over 20 partials (above)
  bool bassBensa = false;   // round 7: the bass's upper partials lose as Bensa's do (below)
  double speedOverride = -1; // round 6's v: the hammer's speed, m/s, given by the renderer (the SE map)
  double tuneCents = 0;      // round 6's tuning: the fundamental this many cents off equal temperament
  bool bensa = false;       // round 4: the top's losses per partial from Bensa et al. (above)
  double bensaShare = 0.8;  // how much of their loss the string takes; the bridge's prompt stage the rest
  double topLight = 0;      // 0..1: the treble hammer's mass towards Chaigne and Askenfelt's above C5 (round 3)
  double topHard = 0;       // the top's felt voiced harder: K times 10^(topHard (k - 72) / 36) above C5 (round 3)
  bool rigaudB = false;     // the top's stretch by Rigaud's law (round 3)
  bool quiet = false;       // Full without its laid-on knock and damper noise (round 3's first change)
  double hammerF = 0;       // this sample's force on the strings, for round 3's knock through the board
  double fitOverride = -99;  // fit_hammer.py's: log10 of the felt's factor, in place of the table's
  // Round 10's bass hammer and bridge (piano10/), each inert unless set, so every earlier round renders to the bit:
  double hP = 0;            // > 0: the felt's exponent, in place of feltP's
  double hEps = -1, hTau = -1;   // >= 0 / > 0: Stulov's eps and tau0, in place of kStulovEps and kStulovTau
  double coupleScale = 1;   // the bridge's prompt stage, as a factor on its usual coupling (round 10's fitted bass share)
  // Round 35 (switch 52): where the hammer meets the string. Until now the short side was the strike ratio of the loop's whole samples
  // (n), not of the loop: in the treble the dispersion's stages, the loss filter and the tuning fraction carry much of the loop's delay
  // (C8's n is 4 of 11.5 samples), and the hammer side was then rounded to a sample - G6 struck at a third of where it is meant, C#6 at
  // four fifths, the top at up to three and a half times (measured, piano35/where35.py). 1 the short side the ratio of the whole loop
  // (fs / f), rounded; 2 that to a fraction of a sample, by a first-order allpass on the short side and the long side shortened by as
  // much, so the string's tuning is the same. Below a sample and a half the short side stays one sample, the junction's least.
  int strike35 = 0; double strikeAt35 = 0;   // ... and where the first string is struck, as a fraction of its loop (for solo 8, a diagnosis)
  int disp34 = piano::kDisp;   // round 34: the dispersion's allpass stages (6, as ever, unless given: the bass needs more to reach its B)
  // Round 33's bridge (inert unless bridgeAlt is set, so every earlier round renders to the bit): the bridge's conductance falling with
  // frequency - a one-pole low pass on the force the bridge moves by, its corner bridgeN33 times the string's fundamental - at the usual
  // coupling (coupleScale 1) at every key. A resistive bridge takes the same loss a second from every partial, so round 10 could keep the
  // bass's upper partials to Bensa's fall only by cutting the whole prompt stage to its floor (cs_s1, 0.05 from A0 to C3), and the bass
  // lost its two-stage decay. Falling with frequency, the bridge takes the prompt stage's loss from the low partials, where Weinreich's
  // two stages are heard, and little from the upper ones. A one-pole's real part is positive at every frequency, so the bridge stays
  // passive; its phase moves the partials a little, as a real bridge's mass and spring do. gBalt and bA are made in start() whatever
  // bridgeAlt is, so the switch can move a sounding voice.
  static inline double bridgeN33 = 3.0, bridgeCs33 = 1.0;
  // ... and with it the unison struck unequally (Weinreich 1977: the hammer's face meets a unison's strings unevenly, which with their
  // mistuning puts energy into the motions the bridge barely damps - the aftersound). Each string's felt stiffness spread by +-strike33
  // around the unison's mean (two strings +, -; three 0, +, -), the same at every key. Without it the strike is nearly symmetric (the
  // strings' 20-30 um offsets) and a bass unison, detuned by hundredths of a hertz, keeps almost all its energy in the in-phase motion:
  // one slope, however the bridge is made (measured, round 33).
  static inline double strike33 = 0.0;
  // ... and each string of a bichord or trichord given its horizontal polarisation, as a lone string already has (Weinreich 1977: the
  // second stage comes from motions the bridge barely damps; a unison's out-of-phase motion is one, but a bass unison is mistuned by
  // hundredths of a hertz, so it turns in-phase, and is heard, only over tens of seconds - measured, an unequal strike of +-90 per cent
  // left C2's late decay unmoved). The twin is heard and coupled at pol33W of its string (so it loses pol33W^2 of the vertical's bridge
  // loss), struck at pol33Share of its string's force, pol33Cents off it; pol33W full to C5 and falling to nought at C6, with no twin
  // above (the treble's decay is its strings' own; and the cost). The vertical's prompt stage keeps its strength (normalised by the
  // vertical strings alone).
  // The twins meet the bridge in its other direction, a coordinate of its own with its own (smaller) conductance: pol33G of the vertical
  // strings' loss to it as a group. (Joined to the vertical's one bridge point, they only joined the in-phase motion it damps, and the
  // decay grew faster in one slope - measured.)
  static inline double pol33W = 0.5, pol33Share = 0.4, pol33Cents = 0.3, pol33G = 0.05;
  // Round 36's diagnosis (switch 55): every unison's mistuning, and its twins' offsets, times this (1 as ever; 0 a note's strings in
  // tune), from the next note - to find how much of a pedalled chord's moving tail the unisons make.
  static inline double detune36 = 1.0;
  // Round 36 (switch 56): the bridge given a reactive part. Round 33's bridge is a conductance through a one-pole low pass at 3 f0,
  // nearly resistive at the fundamental (its imaginary part a third of its real, and of the mass-like sign), and resistive coupling
  // gives the two-stage decay but cannot hold a unison's strings together: mistuned by more than the coupling, they beat freely, and
  // each ear hears the beats through its own board weights (round 36's measure: the pedalled chord's moving tail is the unisons').
  // Weinreich (1977): the bridge's admittance has an imaginary part, and where it exceeds the mistuning the strings' normal modes
  // lock. Here the bridge's motion is a passive mass-spring-dashpot's, Y(s) = s / (m s^2 + r s + k), resonant at 3 f0 (where the low
  // pass had its corner), spring-like below it, scaled so its real part at f0 is the low pass's (the prompt sound's decay kept) and
  // its imaginary part at f0 react36 times that real part; made by the bilinear transform warped at f0, so it stays passive and exact
  // there. 0 is round 33's bridge to the bit. From the next note.
  static inline double react36 = 0.0;
  // The reactive bridge's scale: the unison's in-phase motion is reflected at the bridge by R = c H - 1, and loses 1 - |R|^2 of its
  // power a pass, so the scale g is the one at which |c g H - 1| is round 33's |c L - 1| at f0 - the prompt sound decaying as fast as it
  // did. (Matching only the real part, the first try, left |R| nearer one, since the imaginary part adds to it: C5's prompt fell 20 dB
  // a second where it fell 30.) The smaller root of the quadratic; the real part's match if there is none.
  static double react36Scale(double c, piano::Cplx H, piano::Cplx L) {
    const double T = std::norm(c * L - 1.0), a = c * c * std::norm(H), b = -2 * c * H.real(), d = b * b - 4 * a * (1 - T);
    if (c <= 0 || a <= 0 || d < 0) return L.real() / H.real();
    return (-b - std::sqrt(d)) / (2 * a);
  }
  double rb0 = 0, rb1 = 0, rb2 = 0, ra1 = 0, ra2 = 0, rx1 = 0, rx2 = 0, ry1 = 0, ry2 = 0; bool react = false;
  std::size_t nV33 = 0; double gH33 = 0;
  double bridgeK = 1;   // round 33: the prompt stage's strength, a factor on the usual coupling (switch 39's rung), set while the voice sounds
  bool bridgeAlt = false; double gBalt = 0, bA = 0, bY = 0;
  double epsS = kStulovEps, tauS = kStulovTau;   // what the felt uses, set in start()
  // Round 10's research hammer (piano10/research-hammers.md), inert unless hK3 > 0: Stulov's three-parameter felt,
  // F = K (u^p + alpha d(u^p)/dt), its K (N/m^p, against each string: the hammer's mass is whole and drives every string,
  // which is Stulov's mass divided by the strings with each string's own felt), p (hP), alpha (s) and mass (kg); the strike
  // ratio; and contact kept live for two round trips to the agraffe after a separation, so the bass can strike again.
  double hK3 = 0, hAlpha3 = 0, hMass = 0, strikeOverride = -1; bool recontactHold = false;
  double lastSep = -1; bool wasOn = false;
  double tStrike = 0, tKnock = 0;   // when the hammer meets the string and the key the keybed, from the voice's start
  double fitB = 0, fitLa = 0, fitA = 0, fitErr = 0, fitF0 = 0; int fitTo_ = 0;   // round 27: what start() fitted, for the per-key dump (nothing reads them)
  static inline bool fitCache = false;   // round 26: keep the dispersion fit's answers (start(), below)
  static std::map<std::array<double, 6>, double>& fitMemo() { static std::map<std::array<double, 6>, double> m; return m; }
  void start(int k, double vel, double rate, Hammer h, bool withRest, Probe* pr = nullptr) {
    key = k; v = vel; fs = rate; law = h; full = withRest; probe = pr;
    // Round 3's stretch option: Rigaud, David and Daudet's treble law, B = exp(0.0926 m - 13.64), from
    // middle C up, where round 1's law gave about half of it at C7.
    const double f0 = hzOf(k) * std::pow(2.0, tuneCents / 1200), w0 = 2 * kPi * f0 / fs;
    // Round 7's i: the bass's B as published for a concert grand - 1.6e-4 at A0 (Galembo and Askenfelt, via the
    // research), falling to the minimum of about 1e-4 at the wound-to-plain break near C3 - where round 1's law held
    // 1e-4 flat; and the dispersion fitted over the first twenty partials, not six, which left the measured B at a
    // half to a third of even the law's.
    const double Bbass = 1.6e-4 * std::pow(1.0e-4 / 1.6e-4, std::clamp((k - 21) / 27.0, 0.0, 1.0));
    const double B = rigaudB && k >= 60 ? std::exp(0.0926 * k - 13.64) : bassB && k < 48 ? std::max(Bbass, piano::inharmonicity(k)) : piano::inharmonicity(k);
    const int fitTo = bassB && k < 60 ? 20 : 6;
    strings = stringsOf(k); R = impedanceOf(k);
    // The loss and dispersion filters, designed exactly as round 1's (piano::GuideVoice::start).
    // Round 3's top: from C5 (72) the aftersound's T60 falls log-linearly to topT60 at C7 (96), where
    // round 1's law kept 10 s at C5 and 4.5 s at C7 (Bensa et al.'s C7 is 0.75 s, single-stage).
    const double t60 = topT60 > 0 && k > 72
      ? piano::afterT60(72) * std::pow(topT60 / piano::afterT60(72), (k - 72) / 24.0) : piano::afterT60(k);
    double s1 = 6.91 / std::min(t60, piano::afterT60(k));
    // The loss filter is fitted at f0 and at fHi. Round 1 capped fHi at 4 kHz, which above C6 is under
    // the second partial, so the one-pole fell no further there and the top's upper partials outlived
    // its fundamental, a tine (round 3, measured). With topT60 on, fHi is the eighth partial or 0.42 fs.
    double fHi = topT60 > 0 ? std::min(8 * f0, 0.42 * fs) : std::min(4000.0, 8 * f0), sHi = piano::lossAt(s1, 2 * kPi * fHi, 2 * kPi * f0);
    // Round 7's d: under middle C, the loss filter's upper point from Bensa et al.'s Eq. 37 in proportion to the
    // fundamental's, sigma_n / sigma_1 = (b1 + b2 (n pi / L)^2) / (b1 + b2 (pi / L)^2). Round 1's b3 w^2 lost a C2's
    // tenth partial about twice as fast as Bensa's string and its twentieth three times, so the bass went pure.
    if (bassBensa && k < 60) {
      const double Ls = lengthOf(k), b1 = std::max(0.05, 4.4e-3 * f0 - 0.04), b2 = 1.0e-6 * f0 + 1.1e-5;
      auto sg = [&](double n) { return b1 + b2 * (n * kPi / Ls) * (n * kPi / Ls); };
      sHi = s1 * sg(fHi / f0) / sg(1);
    }
    // Round 4's top: each partial's loss from Bensa, Bilbao, Kronland-Martinet and Smith's fit across
    // the keyboard (their Eq. 37: b1 = 4.4e-3 f0 - 0.04, b2 = 1.0e-6 f0 + 1.1e-5, sigma_n = b1 + b2 (n pi / L)^2,
    // which gives their Table I's C7, b1 9.17). Theirs are a whole note's equivalent losses, coupling
    // and all, so the string here is given bensaShare of them and the bridge's prompt stage only a half
    // of its usual three, which together read as theirs on the fundamental (measures4.py). The loss
    // filter is fitted at the fundamental and the fourth partial. Blended in from C5 to C6, whole above.
    double coupleFactor = strings == 1 ? 5.0 : 3.0;
    if (bensa && k > 72) {
      const double w = std::min(1.0, (k - 72) / 12.0), Ls = lengthOf(k);
      const double b1 = 4.4e-3 * f0 - 0.04, b2 = 1.0e-6 * f0 + 1.1e-5;
      auto sigma = [&](double n) { return b1 + b2 * (n * kPi / Ls) * (n * kPi / Ls); };
      const double fB = std::min(4 * f0, 0.42 * fs), s1B = bensaShare * sigma(1);
      double sHB = bensaShare * sigma(fB / f0);
      // Round 6's p: the bridge's prompt stage adds the same loss a pass to every partial (about half the
      // string's fundamental rate here), which pulled the heard ratios of partials 2-4 to the fundamental
      // down to 0.4-1.3 at C7 where Bensa's are 1.5, 2.5 and 3.8. With bensaHeard the fourth partial's
      // string loss is set so that, with that stage added, the heard ratio is Bensa's. The stage is counted as 1.5
      // of the string's fundamental rate, not its nominal 0.5: measured, 0.5 left C7 at 1.0 / 1.3 / 2.7, 1.5 reads
      // 1.2 / 2.3 / 4.0 and 3.0 overshoots (3.0 / 3.8 / 3.5).
      if (bensaHeard) sHB = s1B * ((sigma(fB / f0) / sigma(1)) * (1 + 1.5) - 1.5);
      const double sHold = piano::lossAt(s1, 2 * kPi * fB, 2 * kPi * f0);
      sHi = std::exp((1 - w) * std::log(sHold) + w * std::log(sHB));
      s1 = std::exp((1 - w) * std::log(s1) + w * std::log(s1B));
      fHi = fB; coupleFactor = (1 - w) * coupleFactor + w * 0.5;
    }
    const double wantFall = std::exp(-(sHi - s1) / f0);
    double lo = 0, hi = 0.99;
    for (int i = 0; i < 50; i++) {
      const double a = 0.5 * (lo + hi), fall = piano::lpMag(a, 2 * kPi * fHi / fs) / piano::lpMag(a, w0);
      (fall < wantFall ? hi : lo) = a;
    }
    const double la = 0.5 * (lo + hi);
    double bestA = 0, bestE = 1e30;
    // Round 26 (the playable study piano): the dispersion fit below is a pure function of these five numbers, and the costliest part of
    // a voice's start (about 2 ms natively), so a real-time engine keeps its answers, per key, made once as it starts ("fitCache", off by
    // default: every earlier round runs the search as it did). A kept answer is the search's own, so a voice is the same to the bit.
    const int nd = std::clamp(disp34, 1, piano::kDispMax);
    const std::array<double, 6> fitKey{ f0, fs, la, B, static_cast<double>(fitTo), static_cast<double>(nd) };
    const auto cached = fitCache ? fitMemo().find(fitKey) : fitMemo().end();
    if (cached != fitMemo().end()) { bestA = cached->second; bestE = -1; }
    if (bestE > 0) for (double da = 0; da >= -0.92; da -= 0.02) {
      int n; double fa; piano::GuideVoice::tune(f0, fs, da, la, n, fa, nd);
      if (n < 4) break;
      double e = 0;
      for (int m = 2; m <= fitTo; m++) {
        const double target = m * f0 * std::sqrt(1 + B * m * m) / std::sqrt(1 + B);
        if (target > fs * 0.45) break;
        const double got = piano::GuideVoice::resonance(n, fa, da, la, m, 2 * kPi * target / fs, nd) * fs / (2 * kPi);
        const double c = 1200 * std::log2(got / target); e += c * c;
      }
      if (e < bestE) { bestE = e; bestA = da; }
    }
    if (fitCache && bestE >= 0) fitMemo()[fitKey] = bestA;
    fitB = B; fitLa = la; fitA = bestA; fitErr = bestE; fitTo_ = fitTo; fitF0 = f0;   // round 27: kept for the per-key dump (read only)
    // The units: a lone string's two polarisations, or two or three strings.
    // Round 36: the reactive bridge's extra delay at f0 against round 33's low pass, in samples, taken off each vertical string's loop
    // so the note keeps its pitch. A unison's in-phase motion meets the bridge as a reflection R = c H - 1 (c the coupling, H the
    // bridge's response, as the step below makes them); the pitch moves by the change in R's phase at f0, which this undoes exactly.
    double dTau36 = 0;
    if (bridgeAlt && react36 > 0 && bridgeN33 * f0 < 0.4 * fs) {
      const double w0 = 2 * kPi * f0, wb = bridgeN33 * w0, aL = std::exp(-2 * kPi * std::min(bridgeN33 * f0, 0.45 * fs) / fs);
      const double Q = react36 / ((wb / w0) * (1 - (w0 / wb) * (w0 / wb))), m = 1 / (wb * wb), r = 1 / (wb * Q), K = w0 / std::tan(w0 / (2 * fs));
      const double a0 = m * K * K + r * K + 1, a1 = (2 - 2 * m * K * K) / a0, a2 = (m * K * K - r * K + 1) / a0, b0 = K / a0;
      const piano::Cplx z1 = std::polar(1.0, -w0 / fs), z2 = z1 * z1;
      const piano::Cplx L = (1 - aL) / (1.0 - aL * z1); piano::Cplx H = (b0 - b0 * z2) / (1.0 + a1 * z1 + a2 * z2);
      const double c0 = bridgeK * std::min(0.2, bridgeCs33 * coupleFactor * s1 / f0);   // as gBalt is made below
      H *= react36Scale(c0, H, L);
      dTau36 = -(std::arg(c0 * H - 1.0) - std::arg(c0 * L - 1.0)) / (w0 / fs);
    }
    struct Spec { double cents, w, share, offset; };
    std::vector<Spec> specs;
    // A lone string's second polarisation: the hammer gives it half the vertical's swing and the bridge
    // feels 0.6 of it, so it is heard 10 dB under and loses a third of the vertical's to the bridge.
    if (strings == 1 && bridgeAlt) specs = { { 0.0, 1.0, 1.0, 0.0 } };   // round 33: its horizontal is the twin below, on the bridge's other direction
    else if (strings == 1) specs = { { 0.0, 1.0, 1.0, 0.0 }, { 0.35 + 0.15 * scatter(k, 9), 0.6, 0.5, 0.0 } };
    else if (unisonWide) {
      // The research: 0.3 to 2 cents, drawn per key, and each string's share of it drawn too.
      const double d = 0.3 + 1.7 * std::fabs(scatter(k, 31)), a = 0.4 + 0.6 * std::fabs(scatter(k, 32));
      if (strings == 2) specs = { { -d / 2, 1, 1, 0.0 }, { d / 2, 1, 1, 3.0e-5 } };
      else specs = { { 0.0, 1, 1, 0.0 }, { d * a, 1, 1, 3.0e-5 }, { -d * (1 - a), 1, 1, -2.0e-5 } };
    }
    else if (strings == 2) { const double d = 0.5 + 0.4 * std::fabs(scatter(k, 1));
      specs = { { -d / 2, 1, 1, 0.0 }, { d / 2, 1, 1, 3.0e-5 } }; }
    else { const double d = 0.5 + 0.5 * std::fabs(scatter(k, 1));
      specs = { { 0.0, 1, 1, 0.0 }, { d, 1, 1, 3.0e-5 }, { -0.7 * d, 1, 1, -2.0e-5 } }; }
    if (detune36 != 1.0) for (auto& sp : specs) sp.cents *= detune36;   // round 36's diagnosis (above)
    const std::size_t nV = specs.size();   // round 33: the horizontal twins after the strings, each its string's
    { const double wh = bridgeAlt ? pol33W * std::clamp((84 - k) / 12.0, 0.0, 1.0) : 0.0;
      if (wh > 0) for (std::size_t j = 0; j < nV; j++) specs.push_back({ specs[j].cents + detune36 * (j % 2 ? -pol33Cents : pol33Cents), wh, pol33Share, specs[j].offset }); }
    u.assign(specs.size(), Unit());
    for (std::size_t i = nV; i < u.size(); i++) u[i].of = static_cast<int>(i - nV);
    int nAcommon = -1; double sumW2 = 0;
    for (std::size_t i = 0; i < specs.size(); i++) {
      auto& st = u[i]; const auto& sp = specs[i];
      const double fi0 = f0 * std::pow(2.0, sp.cents / 1200.0), fi = dTau36 != 0 && i < nV ? fs / (fs / fi0 - dTau36) : fi0;   // round 36 (above)
      int n; double fa; piano::GuideVoice::tune(fi, fs, bestA, la, n, fa, nd);
      n = std::max(n, 3);
      const double beta35 = strikeOverride > 0 ? strikeOverride : piano::strikeAt(k);
      if (nAcommon < 0) nAcommon = std::clamp(static_cast<int>(std::lround(beta35 * (strike35 >= 1 ? fs / fi : n))), 1, n - 2);
      st.nA = nAcommon; st.hasA = false;
      if (strike35 >= 2) {   // round 35: the short side to a fraction of a sample, the long side and its tuning fraction shortened by as much
        const double w = 2 * piano::kPi * fi / fs, want = fs / fi, target = beta35 * want;
        const double rest = nd * piano::apDelay(bestA, w) + piano::lpDelay(la, w);
        int nAi = std::max(1, static_cast<int>(std::floor(target - 0.5))); double dA = target - nAi;
        if (target < 1.5) { nAi = 1; dA = 0; }
        st.hasA = dA > 0; if (st.hasA) st.fracA.a = (1 - dA) / (1 + dA);
        const double gotA = nAi + (st.hasA ? piano::apDelay(st.fracA.a, w) : 0.0);
        double dB = want - rest - gotA; int nB = std::max(2, static_cast<int>(std::floor(dB - 0.5))); double fr = dB - nB;
        fa = (1 - fr) / (1 + fr);
        for (int it = 0; it < 4; it++) { const double got = gotA + nB + piano::apDelay(fa, w) + rest; fr += want - got; fa = (1 - fr) / (1 + fr); }
        st.nA = nAi; n = nAi + nB;
      }
      if (i == 0) strikeAt35 = (st.hasA ? st.nA + (1 - st.fracA.a) / (1 + st.fracA.a) : st.nA) * fi / fs;
      st.nBf = std::max(1, (n - st.nA) / 2); st.nBb = std::max(1, n - st.nA - st.nBf);
      st.A.make(st.nA); st.Bf.make(st.nBf); st.Bb.make(st.nBb);
      st.frac.a = fa; for (auto& d : st.disp) d.a = bestA; st.nDisp = nd; st.lpA = la;
      // The loss filter passes more below the fundamental than at it, so the gain that sets the
      // fundamental's decay would grow a wave at DC: held under one, which costs the lowest keys'
      // fundamentals a hair of their tail.
      st.g = std::min(0.99995, std::exp(-s1 / f0) / piano::lpMag(la, w0));
      st.w = sp.w; st.share = sp.share; st.offset = sp.offset;
      sumW2 += sp.w * sp.w;
      // The damper: the loop loses 140 dB in damperT60 and the felt takes the top first.
      st.gD = st.g * std::exp(-6.91 / piano::damperT60(k) / f0); st.lpD = std::min(0.95, la + 0.5 * (1 - la));
      st.g0 = st.g; st.lp0 = st.lpA;
    }
    // The bridge: its admittance set so the unison's in-phase motion loses what round 1's did,
    // three times the aftersound's rate more (its kappa), now shared by however many strings.
    // A lone string's vertical motion is all the bridge's, so it loses five times the aftersound's
    // rate more rather than three: with three its knee came after the eighth second (measures2.py),
    // where Weinreich's lone strings show theirs in the first few.
    const double c = std::min(0.2, coupleScale * coupleFactor * s1 / f0);
    gB = c / (2 * R * sumW2);
    for (std::size_t i = 0; i < u.size(); i++) u[i].kf = bridgeAlt && strings > 1 ? 1 + strike33 * (strings == 2 ? (i == 0 ? 1.0 : -1.0) : (i == 0 ? 0.0 : i == 1 ? 1.0 : -1.0)) : 1.0;   // round 33
    double sumW2v = 0, sumW2h = 0; for (std::size_t i = 0; i < specs.size(); i++) (i < nV ? sumW2v : sumW2h) += specs[i].w * specs[i].w;
    nV33 = nV;
    gBalt = std::min(0.2, bridgeCs33 * coupleFactor * s1 / f0) / (2 * R * (nV < specs.size() ? sumW2v : sumW2));
    gH33 = sumW2h > 0 ? pol33G * gBalt * sumW2v / sumW2h : 0.0; bA = std::exp(-2 * kPi * std::min(bridgeN33 * f0, 0.45 * fs) / fs); bY = 0;   // round 33
    react = bridgeAlt && react36 > 0 && bridgeN33 * f0 < 0.4 * fs; rx1 = rx2 = ry1 = ry2 = 0;
    if (react) {   // round 36: the reactive bridge (above): its biquad, warped at f0, scaled so the unison's reflection loses as much there
      const double w0 = 2 * kPi * f0, wb = bridgeN33 * w0, rho = react36;
      const double Q = rho / ((wb / w0) * (1 - (w0 / wb) * (w0 / wb))), m = 1 / (wb * wb), r = 1 / (wb * Q);   // k = 1
      const double K = w0 / std::tan(w0 / (2 * fs));   // s = K (1 - z^-1) / (1 + z^-1)
      const double a0 = m * K * K + r * K + 1, a1 = 2 - 2 * m * K * K, a2 = m * K * K - r * K + 1;
      rb0 = K / a0; rb1 = 0; rb2 = -K / a0; ra1 = a1 / a0; ra2 = a2 / a0;
      const piano::Cplx z1 = std::polar(1.0, -w0 / fs), z2 = z1 * z1;
      const piano::Cplx H = (rb0 + rb1 * z1 + rb2 * z2) / (1.0 + ra1 * z1 + ra2 * z2), L = (1 - bA) / (1.0 - bA * z1);
      const double g = react36Scale(bridgeK * std::min(0.2, bridgeCs33 * coupleFactor * s1 / f0), H, L); rb0 *= g; rb1 *= g; rb2 *= g; }
    // The hammer.
    const bool fit = h == Hammer::Fit;
    if (fit) h = Hammer::Stulov;
    felt.law = h; felt.M = fit ? hammerMassFit(k) : hammerMass(k); felt.p = hP > 0 ? hP : feltP(k);
    epsS = hEps >= 0 ? hEps : kStulovEps; tauS = hTau > 0 ? hTau : kStulovTau;
    // The fitted felt keeps Chaigne and Askenfelt's exponents. coopiano's steeper ones (2.85 at A0 to
    // 3.7 at C8), refitted to the same contact times, were tried on 7 Dec: middle C's third partial
    // came up 7 dB, but its contact swung +39 / -18 per cent around mezzo, past Askenfelt and
    // Jansson's +/-20, and C6 went darker.
    // K is the felt against one string; the hammer's face spreads across the unison, so each string
    // meets a strip of it, a third (or a half) of the felt's stiffness. Without this the contact was
    // half what Askenfelt and Jansson measured at middle C.
    felt.K = (h == Hammer::Stulov ? feltK(k) / (1 - epsS) : feltK(k)) / std::pow(strings, kSpread);
    if (fit) felt.K *= std::pow(10.0, fitOverride > -90 ? fitOverride : fitLog(k));
    if (hK3 > 0) { felt.K = hK3; if (hMass > 0) felt.M = hMass; }
    // Voicing (round 3): a technician hardens the treble's felt, as coopiano's law does (by 10^4 over
    // its top three octaves); here by topHard decades an octave and a half from C5.
    if (fit && topHard > 0 && k > 72) felt.K *= std::pow(10.0, topHard * (k - 72) / 36.0);
    // ... and a lighter treble hammer (round 3): PASP's equivalent mass falls only to 5 g at the top,
    // two and a half times Chaigne and Askenfelt's 2.2 g at C7; topLight blends towards theirs above C5.
    if (fit && topLight > 0 && k > 72) {
      const double x = std::min(1.0, (k - 72) / 24.0) * topLight;
      felt.M = felt.M * (1 - x) + hammerMass(k) * x;
    }
    yh = 0; vh = speedOverride > 0 ? speedOverride : fit ? hammerSpeedFit(v) : hammerSpeed(v); vh0 = vh;
    // The key meets the keybed 12 ms after the hammer meets the string at 1 m/s and 3 ms before it at
    // 5 m/s (Goebl, Bresin and Galembo, via the research), linear in the speed between: so at forte
    // the knock comes first, and the voice holds the strike back by as much.
    { const double off = std::clamp(12.0 - 15.0 * (vh - 1.0) / 4.0, -3.0, 14.0) * 1e-3;
      tStrike = full && off < 0 ? -off : 0; tKnock = full ? std::max(0.0, off) : 0; } Fprev = 0; t = 0; hammerOn = true; Fi.assign(u.size(), 0.0);
    if (probe) probe->vIn = vh;
    if (h == Hammer::Pulse) {
      // Round 1's pulse (a raised cosine 0.8 of round 1's contact time long), scaled so that it
      // gives the string the momentum a hammer of this mass and speed would, bouncing at 0.6.
      const double tau = piano::contact(k, v);
      const int m = std::max(2, static_cast<int>(0.8 * tau * fs));
      pulse.resize(static_cast<std::size_t>(m));
      for (int i = 0; i < m; i++) pulse[static_cast<std::size_t>(i)] = 0.5 - 0.5 * std::cos(2 * kPi * (i + 0.5) / m);
      const double area = 0.5 * m / fs, impulse = 1.6 * felt.M * vh;
      for (auto& p : pulse) p *= impulse / area;
      hammerOn = false;
    }
    // Phantom partials: the bass only, fading out by middle C, quadratic in the bridge force, so
    // about 16 dB under it at the hardest strike and 20 dB further under at a mezzo-forte. Through a
    // resonance at the longitudinal fundamental (about sixteen times the transverse, Conklin) as
    // well as flat.
    // Below G#3 only, as coopiano runs them (the research), fading in over the octave under it.
    phantomK = (full || phantomOnly) && !noPhantom ? 0.15 / (2 * R * 4.0) * std::clamp((56 - k) / 12.0, 0.0, 1.0) : 0.0;
    lres = piano::Biquad::band(fs, std::min(16 * f0, 0.4 * fs), 25.0, 1.0);
    seed = 2166136261u ^ static_cast<uint32_t>(k * 977 + static_cast<int>(vel * 1000));
  }

  // The felt's force on one unit given its compression d (metres), the compression a sample ago,
  // and, for Stulov, the memory; and the solve that makes the force and the string's answer agree.
  double feltForce(double d, Unit& st, bool commit) {
    if (d <= 0) {
      if (commit && hK3 > 0) st.uPrev = 0;
      else if (commit && felt.law == Hammer::Stulov) stulovAdvance(st, 0);
      return 0;
    }
    const double up = std::pow(d, felt.p);
    if (hK3 > 0) {   // round 10's three-parameter felt
      const double F = felt.K * st.kf * (up + hAlpha3 * (up - st.uPrev) * fs);
      if (commit) st.uPrev = up;
      return std::max(0.0, F);
    }
    switch (felt.law) {
      case Hammer::HC: return std::max(0.0, felt.K * up * (1 + kHCMu * (d - st.dPrev) * fs));
      case Hammer::Stulov: {
        const double E = std::exp(-1 / (fs * tauS)), I0 = tauS * (1 - E);
        const double I1 = tauS * (1 - tauS * fs * (1 - E));
        const double G = E * st.G + st.uPrev * (I0 - I1) + up * I1;
        const double F = felt.K * (up - epsS / tauS * G);
        if (commit) { st.G = G; st.uPrev = up; }
        return std::max(0.0, F);
      }
      default: return felt.K * up;
    }
  }
  void stulovAdvance(Unit& st, double up) {
    const double E = std::exp(-1 / (fs * tauS)), I0 = tauS * (1 - E);
    const double I1 = tauS * (1 - tauS * fs * (1 - E));
    st.G = E * st.G + st.uPrev * (I0 - I1) + up * I1; st.uPrev = up;
  }

  void release() { if (!released) { released = true; relT = t; } }

  // Round 6's re-strike: the hammer again on the strings already moving, as Chaigne and Askenfelt do (the
  // hammer put back at rest, the strings kept), so the contact is with the strings' own motion and the unison's
  // beating carries on. The damper lifts again if it had begun to fall; the felt's memory starts afresh.
  void restrike(double vel, double speed) {
    // The hammer starts just under where the strings now are: their displacement at the strike point is
    // integrated from velocity waves and can carry a small offset, against which a hammer put back at nought
    // could start in contact or far off.
    double lowest = 1e30; for (auto& st : u) if (st.share >= 0.5) lowest = std::min(lowest, st.y - st.offset);
    v = vel; yh = lowest - 1e-7; vh = speed; vh0 = vh; Fprev = 0; hammerOn = true; tStrike = t; released = false; done = false;
    for (auto& st : u) { st.g = st.g0; st.lpA = st.lp0; st.G = st.uPrev = st.dPrev = 0; }
    std::fill(Fi.begin(), Fi.end(), 0.0);
  }

  double noise() { seed = seed * 1664525u + 1013904223u; return static_cast<int32_t>(seed) / 2147483648.0; }

  // One sample: returns the force on the bridge (newtons, the voice's sound before the board).
  double step() {
    const double dt = 1 / fs;
    // The waves arriving at the hammer's point.
    double aIn[3 * 2], bIn[3 * 2];
    for (std::size_t i = 0; i < u.size(); i++) { const double a0 = u[i].A.read(u[i].nA); aIn[i] = -(u[i].hasA ? u[i].fracA.step(a0) : a0); bIn[i] = u[i].Bb.read(u[i].nBb); }
    double Ftot = 0;
    if (hammerOn && t >= tStrike) {
      // The hammer moves under last sample's force (symplectic Euler); each string's force is then
      // solved implicitly against that position, since the string answers a force at once.
      vh -= Fprev / felt.M * dt; yh += vh * dt;
      double Fsum = 0, worst = -1;
      for (std::size_t i = 0; i < u.size(); i++) {
        auto& st = u[i];
        if (st.share < 0.5) { Fi[i] = 0; continue; }
        const double c = dt / (2 * R);
        const double d0 = yh - st.offset - (st.y + (aIn[i] + bIn[i]) * dt);   // the squeeze if no force
        worst = std::max(worst, d0);
        double d = d0, F = 0;
        if (d0 > 0) {
          // Newton on h(d) = d + c F(d) - d0, from d0 downwards: h is increasing and convex for
          // every law here, so the iterates approach the root from above and never cross nought.
          for (int it = 0; it < 12; it++) {
            const double f = feltForce(d, st, false), h = d + c * f - d0;
            const double e = std::max(d * 1e-6, 1e-12), f2 = feltForce(d + e, st, false);
            const double dh = 1 + c * (f2 - f) / e;
            const double nd = std::max(d * 0.05, d - h / dh);
            if (std::fabs(nd - d) < 1e-13) { d = nd; break; }
            d = nd;
          }
          F = feltForce(d, st, true);
        } else feltForce(0, st, true);
        st.dPrev = d0 > 0 ? d : 0.0;
        Fi[i] = F; Fsum += F;
        if (probe) probe->maxSqueeze = std::max(probe->maxSqueeze, d0 > 0 ? d : 0.0);
      }
      // The horizontal polarisation of a lone string takes a little of the vertical's force.
      for (std::size_t i = 0; i < u.size(); i++) if (u[i].share < 0.5) Fi[i] = u[i].share * Fi[u[i].of];
      Ftot = Fsum; Fprev = Fsum; hammerF = Fsum;
      if (probe) {
        probe->force.push_back(static_cast<float>(Fsum)); probe->peak = std::max(probe->peak, Fsum);
        if (Fsum > 0 && !inContact) { inContact = true; contactStart = t; }
        if (Fsum <= 0 && inContact) { inContact = false; probe->contacts.push_back({ contactStart, t }); if (probe->contacts.size() == 1) probe->vOut = vh; }
      }
      // Done once it is well clear and going away, or after 60 ms whatever it is doing.
      if (recontactHold) { if (Fsum > 0) wasOn = true; else if (wasOn) { wasOn = false; lastSep = t; } }
      const double twoTrips = 2 * (strikeOverride > 0 ? strikeOverride : piano::strikeAt(key)) / hzOf(key);   // a round trip is beta / f0
      if ((vh < 0 && worst < -2e-3 && (!recontactHold || (lastSep >= 0 && t - lastSep > twoTrips))) || t - tStrike > 0.06) {
        hammerOn = false; Fprev = 0; hammerF = 0;
        if (probe && inContact) { inContact = false; probe->contacts.push_back({ contactStart, t }); }
        std::fill(Fi.begin(), Fi.end(), 0.0);
      }
    } else if (pAt < pulse.size()) {
      const double F = pulse[pAt++];
      for (std::size_t i = 0; i < u.size(); i++) Fi[i] = F / static_cast<double>(u.size()) * (u[i].share < 0.5 ? u[i].share : 1);
      Ftot = F; hammerF = F;
      if (probe) { probe->force.push_back(static_cast<float>(F)); probe->peak = std::max(probe->peak, F); }
    } else { std::fill(Fi.begin(), Fi.end(), 0.0); hammerF = 0; }
    (void)Ftot;
    // The damper lands over about 40 ms: the loop's gain and its low pass move to the damped ones.
    if (released && piano::damped(key)) {
      const double a = std::exp(-dt / 0.012);
      for (auto& st : u) { st.g = st.gD + (st.g - st.gD) * a; st.lpA = st.lpD + (st.lpA - st.lpD) * a; }
      if (full && t - relT < dt * 1.5) thud = 0.02 * std::pow(v, 1.2);
    }
    // The bridge.
    double Fb = 0;
    if (bridgeAlt && nV33 > 0 && nV33 < u.size()) {   // round 33: the strings on the bridge's vertical, their twins on its other direction
      double Fv = 0, Fh = 0; for (std::size_t i = 0; i < u.size(); i++) (i < nV33 ? Fv : Fh) += 2 * R * u[i].w * u[i].bridgeIn();
      if (react) { const double yv = rb0 * Fv + rb1 * rx1 + rb2 * rx2 - ra1 * ry1 - ra2 * ry2; rx2 = rx1; rx1 = Fv; ry2 = ry1; ry1 = yv; bY = yv; }   // round 36
      else bY = (1 - bA) * Fv + bA * bY;
      const double vv = bridgeK * gBalt * bY, vh2 = gH33 * Fh; Fb = Fv + Fh;
      for (std::size_t i = 0; i < u.size(); i++) u[i].Bb.write(u[i].w * (i < nV33 ? vv : vh2) - u[i].vin);
    } else {
    for (auto& st : u) Fb += 2 * R * st.w * st.bridgeIn();
    if (bridgeAlt && react) { const double yv = rb0 * Fb + rb1 * rx1 + rb2 * rx2 - ra1 * ry1 - ra2 * ry2; rx2 = rx1; rx1 = Fb; ry2 = ry1; ry1 = yv; bY = yv; }   // round 36
    else if (bridgeAlt) bY = (1 - bA) * Fb + bA * bY;
    const double vb = bridgeAlt ? bridgeK * gBalt * bY : gB * Fb;   // round 33's bridge, or the resistive one
    for (auto& st : u) st.Bb.write(st.w * vb - st.vin);
    }
    // Scatter at the hammer: each way out is what came in from the other side, plus the force's share.
    // After the bridge has read Bf, so that each stretch is exactly its length (written first, the
    // read came a sample early and round 2's first renders ran 9.5 cents sharp at middle C).
    for (std::size_t i = 0; i < u.size(); i++) {
      auto& st = u[i]; const double add = Fi[i] / (2 * R);
      st.A.write(bIn[i] + add); st.Bf.write(aIn[i] + add);
      st.y += (aIn[i] + bIn[i] + add) * dt;
    }
    double y = Fb;
    if (full || phantomOnly) {
      if (phantomK > 0) {
        const double q = phantomK * Fb * Fb;
        dcY = q - dcX + 0.9995 * dcY; dcX = q;               // no DC: the tension's mean is not heard
        y += 0.5 * dcY + 0.5 * lres.step(dcY);
      }
      if (full && !quiet && t >= tKnock && t < tKnock + 0.06) {
        const double tk = t - tKnock;
        // The knock: the key meeting the keybed and the hammer's blow reaching the board through the
        // frame, a short low noise by the hammer's speed, louder in the bass (round 1's B; Askenfelt's
        // transient components). Scaled to the bridge force a mezzo-forte strike makes.
        const double env = tk < 0.002 ? tk / 0.002 : std::exp(-(tk - 0.002) / 0.012);
        const double a = std::exp(-2 * kPi * 420 / fs);
        kLp1 = (1 - a) * noise() + a * kLp1; kLp2 = (1 - a) * kLp1 + a * kLp2;
        y += noiseScale * 2.0 * felt.M * 1000 * vh0 * vh0 * env * kLp2 * std::pow(2.0, -(key - 48) / 36.0);
      }
      if (full && !quiet && thud > 1e-6) {                                     // the damper felt landing: a soft low knock
        const double a = std::exp(-2 * kPi * 300 / fs);
        thLp = (1 - a) * noise() + a * thLp; y += noiseScale * thud * thLp * 2 * R; thud *= std::exp(-dt / 0.015);
      }
    }
    bridgeForce = Fb;
    t += dt;
    peak = std::max(peak, std::fabs(Fb));
    if ((static_cast<int>(t * fs) & 1023) == 0) { if (t > 0.1 && peak < 1e-9 && !hammerOn) done = true; peak = 0; }
    return y;
  }
};

// ---------------------------------------------------------------------------
// The strings nobody is playing. One string a key, a plain loop (its loss and a
// fractional allpass, no stiffness: they are heard only as a quiet halo), driven
// by the force on the bridge from every voice and heard through the bridge.
// One-way: what they ring does not go back into the voices (it would be a few
// per cent at most, and one-way cannot run away). A string is computed only
// while it is undamped: above F6 always, and every key with the pedal down,
// less the keys whose own voice is sounding.
struct Sympathy {
  struct S { Line L; int n = 1; piano::Allpass1 frac; double lpA = 0, lpY = 0, g = 1, R = 1, x = 0; double energy = 0; };
  std::array<S, 88> s; double fs = 48000, couple = 0;
  void make(double rate) {
    fs = rate;
    for (int k = 21; k <= 108; k++) {
      auto& st = s[static_cast<std::size_t>(k - 21)];
      const double f0 = hzOf(k), s1 = 6.91 / piano::afterT60(k), w0 = 2 * kPi * f0 / fs;
      const double la = 0.25;
      int n; double fa; piano::GuideVoice::tune(f0, fs, 0.0, la, n, fa);
      st.n = std::max(2, n); st.L.make(st.n); st.frac.a = fa; st.lpA = la;
      st.g = std::min(0.99995, std::exp(-s1 / f0) / piano::lpMag(la, w0)); st.R = impedanceOf(k);
    }
    // Set by ear's proxy: a damped chord's undamped strings ring about 40 dB under its strike (at
    // 2e-3, the first try, 29 dB under, which a held-and-damped chord does not leave on a real piano).
    couple = 6.3e-4;
  }
  // free[k] says whether key k's sympathetic string is undamped and not already a voice.
  double step(double bridge, const std::array<bool, 88>& free) {
    double out = 0;
    for (std::size_t i = 0; i < 88; i++) {
      if (!free[i]) continue;
      auto& st = s[i];
      double x = st.frac.step(st.L.read(st.n));
      st.lpY = (1 - st.lpA) * x + st.lpA * st.lpY;
      // A floor of 1e-18 keeps a string left ringing out of the denormals, where the arithmetic is a
      // hundred times slower (round 1's lesson; here it made twenty quiet strings cost a whole voice's
      // worth four times over). The DC it leaves, about 1e-15, is 300 dB under anything heard.
      const double back = st.g * st.lpY + couple * bridge / (2 * st.R) + 1e-18;
      st.L.write(back);
      out += 2 * st.R * st.g * st.lpY;
    }
    return out;
  }
  void damp(std::size_t i) { auto& st = s[i]; std::fill(st.L.b.begin(), st.L.b.end(), 0.0); st.lpY = 0; st.frac.x1 = st.frac.y1 = 0; }
};

// A soundboard of 32 resonances, from 70 Hz to about 4.5 kHz, a ratio of about an eighth of an
// octave apart with a fixed scatter, their Q falling from 12 to 5 and their weight to the top
// with the board's falling mobility. The low ten sit where round 1's did.
struct Board {
  std::vector<piano::Biquad> m;
  explicit Board(double fs) {
    const double low[] = { 92, 138, 210, 318, 455, 640, 905, 1290, 1850, 2700 };
    for (int i = 0; i < 32; i++) {
      double f = i < 10 ? low[i] * (1 + 0.04 * scatter(500, i)) : 70 * std::pow(2.0, i * 0.19) * (1 + 0.08 * scatter(501, i));
      if (i >= 10 && f < 300) f *= 1.7;
      const double q = 12 - 7 * std::min(1.0, std::log2(f / 70) / 6), gain = 0.9 / (1 + f / 1500);
      m.push_back(piano::Biquad::band(fs, f, q, gain * (i < 10 ? 1.0 : 0.55)));
    }
  }
  // The same floor as the strings': a board left to ring out after the last note otherwise ran thirty
  // times slower in the denormals.
  double step(double x) { double y = 0; x += 1e-18; for (auto& b : m) y += b.step(x); return y; }
};

}  // namespace piano2
