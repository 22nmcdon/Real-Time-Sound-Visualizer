// Orbit (1 Dec, the owner's, after the Plane prototypes' three rounds): a
// resonator that knows which way the figure turns, on analytic.h's engine.
// A stage of its own, its settings handed in and its state an instance held
// by whoever runs it - each Poly voice its own, following its note, or a pair
// at the Plane's place in Mono and Dyad - so the free rack
// (web/docs/free-rack.md) can lift it as it is.
//
// A mode is a complex one-pole, y = (1 - r) z + r e^{iw} y, the phasor filter
// of Mathews and Smith: it rings only for a partial turning its way at its
// frequency, has unity gain there at any tuning, and is stable however fast
// its frequency moves. Orbit is a bank of them, a pair at each of the first
// eight harmonics of the note: one turning counter-clockwise at the harmonic
// plus a split, one turning clockwise at it less the split - a spring with a
// sideways force, whose one resonance splits by direction - each weighed by
// how much that harmonic and that way ring (orbitFrom). Draw a circle one way
// and only that way's modes ring.
//
// Round 3 (settle/) found where its value is: strong, the bank at a decay of
// four seconds and an Amount of 1.5, a ring over every chord that thickens it
// and carries one chord into the next - 4.9 to 7.1 dB of difference from the
// dry, where round 2's setting differed by -18.8 dB on a pedalled piano.
//
// What it reads is each voice at its full quarter turn, whatever the
// player's Width (the owner's decision): the Width decides which way each
// harmonic of a voice turns - at 100 they alternate, 1, 5 and 9 one way and
// 3, 7 and 11 the other; at 50, the default, the pattern repeats every eight
// and the odd ones are lopsided ellipses - so read at the heard Width a
// direction would choose different harmonics at different Widths. The ring
// is worked out from the full quarter turn and added to what is heard.
//
// Two knobs (1 Dec, the owner's, after trying it on testing): it was six -
// Amount, Pitch, Modes, Decay, Hand and Split - and at many of their settings
// it did nothing at all. Round 3's strong setting at Hand +1 was silent on a
// sine, whose fundamental at its full quarter turn turns clockwise; a Pitch
// between harmonics rang nothing on any sound. The owner's rule: a control
// must change the sound at every step of its travel. So the face has two,
// each a path through the old six chosen so that every point rings something
// on any pitched sound, a sine included (orbitFrom says how, and
// core/tests/pieces/orbitknobs.py holds every 5 per cent of each):
//
// - Ring, how much and how long: the Amount and the Decay together, from
//   nought (off, the dry to the bit) through a short faint ring to round 3's
//   strong one, the bank at four seconds and an Amount of 1.5.
// - Colour, where it rings: the bank always, its weight moving from the low
//   harmonics to the high ones, the direction leaning from clockwise to
//   counter-clockwise but never all the way (the side it leans from keeps
//   half), and a split of up to 2 Hz over the last fifth, for motion.
//
// What it can do on a pure tone is limited by what a pure tone is: one
// partial, so a ring can only swell under it and carry it on after it stops.
//
// The modes' rings are added to the dry at four times a mode's unity gain,
// times the Amount, so nothing in it is late in time and there is no latency
// to tell a host. The whole voice, dry and ring, is then trimmed by
// 1 / (1 + 4 A k), where k is how much of a note the Colour's weights ring
// (orbitFrom): at round 3's strong setting a sine came out 9.5 dB louder and
// a felt piano 11.8, and the limiter's work on a low ring clicked. Round 3
// was heard with every clip matched in loudness to the dry (settle/study.py's
// gain_for), so the trim is what the owner chose it by. It costs the attack:
// a struck note starts under its dry level and the ring swells to it, which
// is what a strong resonator sounds like heard at the same loudness. A fade
// (`highW`) takes the bank's upper four out and back in, for the governor's
// step down. Every derived setting glides over 20 ms in the instance, so a
// knob turned never steps a ring.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>

#include "scope/analytic.h"

namespace scope {

inline constexpr int kOrbitModes = 8;

struct OrbitSettings {
  double amount = 0;     // nought off; 1.5 round 3's strong
  double decayMs = 2000; // to 60 dB down
  double splitHz = 0;    // the two directions' tunings pulled apart
  double trimK = 0;      // the trim's k: how much of a note the weights ring (orbitFrom)
  // Each mode's weight, counter-clockwise then clockwise for each harmonic: the Colour's emphasis and lean.
  std::array<double, 2 * kOrbitModes> w {};
  double glide = 1;      // how far the settings glide a sample (orbitGlide)
  double hzGlide = 1;    // how far the pitch it rings at glides a sample (orbitHzGlide)
  double highW = 1;      // the bank's upper four, faded out by the governor's step down
  /* The Mallet (2 Dec), nought to one, nought none: how hard each note's
     start strikes the modes (orbitStrike). Its burst's rise and fall in
     samples, and the sum of its shape over them, are the rate's
     (orbitMalletShape), so a mode is struck to the same amplitude at any
     rate. */
  double mallet = 0;
  double malletScale = 1;  // the burst's strength against Ring 55's, so its ring is Ring 55's at any Ring (orbitFrom)
  double malletRiseN = 0, malletFallN = 0, malletSum = 1;
};

inline double orbitGlide(double rate) { return 1 - std::exp(-1 / std::fmax(1.0, 0.020 * rate)); }
/* The pitch the modes ring at glides to a new note over 3 ms rather than
   stepping (1 Dec): a ring retuned in one sample keeps its level but its slope
   steps by the ratio of the pitches, a click on every leap in Mono and Dyad,
   where one ring follows every note - the same fault the dry note's 2 ms slew
   took out on 24 Nov (generator.h, kNoteSlewMs). */
inline double orbitHzGlide(double rate) { return 1 - std::exp(-1 / std::fmax(1.0, 0.003 * rate)); }

/* The two knobs' paths, each nought to one (1 Dec; every number here was
   measured by core/tests/pieces/orbitknobs.py's phrase - a chord struck,
   held, let go and rung out, then a note - on a sine, a saw, the pad and the
   felt piano, and web/README.md has the tables).

   Ring: the Amount 1.5 r^1.5, so the first steps are faint, and the Decay
   from 120 ms to 4 s on a log scale, so each step lengthens it by the same
   ratio. Every 5 per cent moves the phrase by -46 dB of the dry or more.

   Colour: the weight of harmonic k is a bump in log2 k, 0.8 of an octave
   wide over a floor of a fifth, centred from half an octave under the
   fundamental at nought to half an octave over the eighth at one; each
   direction is weighed 0.75 + h/2 and 0.75 - h/2, the lean h from -0.5 to
   +0.5; and the split rises from nothing at 0.8 to 2 Hz at one, on a square
   law. Every 5 per cent moves the ring by -33 dB of itself or more. Three
   things here were found by a sine, which has one partial turning one way,
   so only the fundamental's clockwise mode can ring on it: the floor, so it
   still rings at the high end; the bump's centre starting under the
   fundamental, since centred on it the weight sat on the bump's flat top for
   the first steps (-51 dB once the level was matched out); and the lean's
   weights moving at every step, since weighed as the old Hand was - 1 + h
   and 1 - h held to one - the clockwise modes sat at one for the knob's
   lower half and only the level moved. It never leans all the way, so
   something always rings: the side leaned from keeps half.

   The trim's k is the weight a note's loudness meets, a direction's average,
   each harmonic counted by 1/k^4, times 0.7: tried against 1/k^2 and 1/k^3
   and 0.35 to 1, at Colour's ends and middle and Ring 50 and 100. An even
   count over the eight left the low end 11 dB louder than the dry and the
   high end 10 quieter; this one keeps all four sounds within +3.3 and -4.6
   dB. A static trim cannot match a swell's start and its tail at once, so
   that spread is what is left; a follower would have matched them, and
   ducked the ring as the note under it stopped, which is the tail. */
inline constexpr double kOrbitTopAmount = 1.5, kOrbitDecayLow = 120, kOrbitDecayTop = 4000;
inline constexpr double kOrbitFloor = 0.2, kOrbitWidth = 0.8, kOrbitLean = 0.5, kOrbitSplitTop = 2, kOrbitSplitFrom = 0.8;
inline constexpr double kOrbitTrim = 0.7;
/* The Mallet's numbers (2 Dec), round 2's v60 as the owner chose it
   (web/docs/listening/orbit-excite/round2.html on claude/orbit-excite-study,
   study2.py): its level at full, the largest that kept every note's first
   50 ms within 2 dB of today's Orbit in peak and in crest on the calibration
   phrases; the trim's count of it at full, fitted so those phrases are as
   loud as today's Orbit, and growing as the level squared since the burst's
   power does; a rise of 2 ms, so nothing starts in one sample; a fall of
   60 ms, the falls having sounded alike; and the velocity's power. */
inline constexpr double kOrbitMalletLevel = 0.11404, kOrbitMalletTrim = 0.001901;
inline constexpr double kOrbitMalletRiseMs = 2, kOrbitMalletFallMs = 60, kOrbitMalletVel = 2;
/* Each Poly voice struck in the same sample as others starts its pattern a
   golden angle of its period on from the one before (`OrbitMallet::shift`):
   a linear phase, so the same spectrum, the pattern only moved in time.
   Voices struck together from silence all start at phase nought, so without
   it a chord's bursts peaked in the same sample - a sine triad's onset 2.6
   dB over today's Orbit at Ring 85 and 3.3 at Ring 100, driving the
   limiter, where a lone note stayed within 1.7. Round 2 tried no chord on a
   sine. The first of them, and so every note struck alone, keeps round 2's
   pattern unshifted: shifted by its birth count, as first built, a lone
   note's peak met the 2 ms rise differently and one-note phrases went 2.4
   dB over. "Together" is counted by the bursts struck and not yet sounded
   (age nought), not by the call: a chord from MIDI arrives a note per
   call, and counted by the call the shift never acted. */
inline constexpr double kOrbitMalletRing = 0.55;  // the Ring round 2 calibrated the Mallet at
inline constexpr double kOrbitMalletTurn = 2.399963229728653;
inline OrbitSettings orbitFrom(double ring, double colour, double mallet = 0) {
  OrbitSettings s;
  const double r = std::isfinite(ring) ? std::fmax(0.0, std::fmin(1.0, ring)) : 0;
  const double c = std::isfinite(colour) ? std::fmax(0.0, std::fmin(1.0, colour)) : 0.5;
  s.amount = kOrbitTopAmount * r * std::sqrt(r);
  s.decayMs = kOrbitDecayLow * std::pow(kOrbitDecayTop / kOrbitDecayLow, r);
  const double h = kOrbitLean * (2 * c - 1);
  const double wc = 0.75 + h / 2, ww = 0.75 - h / 2;
  const double centre = 4 * c - 0.5;
  double sum = 0, of = 0;
  for (int k = 1; k <= kOrbitModes; k++) {
    const double d = std::log2(static_cast<double>(k)) - centre;
    const double wk = kOrbitFloor + (1 - kOrbitFloor) * std::exp(-d * d / (2 * kOrbitWidth * kOrbitWidth));
    s.w[static_cast<std::size_t>(2 * k - 2)] = wk * wc;
    s.w[static_cast<std::size_t>(2 * k - 1)] = wk * ww;
    const double power = 1.0 / (k * k * k * k);
    sum += power * wk * (wc + ww) / 2;
    of += power;
  }
  const double split = c <= kOrbitSplitFrom ? 0 : (c - kOrbitSplitFrom) / (1 - kOrbitSplitFrom);
  s.splitHz = kOrbitSplitTop * split * split;
  s.trimK = kOrbitTrim * sum / of;
  /* The Mallet's count in the trim: k + trimB m^2 is exactly round 2's
     trimBy, (1 + 4 A k) / (1 + 4 A (k + trimB)) on the whole trimmed voice,
     folded into the one trim. At nought it adds nought, today's to the bit. */
  const double m = std::isfinite(mallet) ? std::fmax(0.0, std::fmin(1.0, mallet)) : 0;
  s.mallet = m;
  /* The Mallet's ring held to Ring 55's at every Ring, where round 2 fixed its
     level: a ring is the modes at four times the Amount, so a burst struck at
     one strength rang 2.5 times as loud at Ring 100 as at 55 over a dry onset
     that does not grow, and a sine triad's onset went 2 dB past today's Orbit
     and drove the limiter. Divided by the Amount, the burst's share of the
     onset is the same at any Ring: Ring is how much each note rings, the
     Mallet how hard it is struck. The trim's count follows it, so its 4 A
     trimB is Ring 55's too. Ring 55 is round 2's v60 to the bit. */
  if (m > 0 && s.amount > 0) {
    const double at55 = kOrbitTopAmount * kOrbitMalletRing * std::sqrt(kOrbitMalletRing);
    s.malletScale = at55 / s.amount;
    s.trimK += kOrbitMalletTrim * m * m * s.malletScale;
  }
  return s;
}

/* The burst's shape at sample n (2 Dec): a raised-cosine rise over `riseN`,
   then an exponential fall to 60 dB down over `fallN`, and nothing after. */
inline double orbitMalletAt(double n, double riseN, double fallN) {
  if (n < 0) return 0;
  if (n < riseN) return 0.5 - 0.5 * std::cos(kPi * (n + 0.5) / riseN);
  const double m = n - riseN;
  return m >= fallN ? 0 : std::exp(-6.907755 * m / fallN);
}
// The Mallet's lengths and its shape's sum at a rate, into the settings: a few thousand terms, so once a rack (plane.h).
inline void orbitMalletShape(OrbitSettings& s, double rate) {
  s.malletRiseN = kOrbitMalletRiseMs * 0.001 * rate;
  s.malletFallN = kOrbitMalletFallMs * 0.001 * rate;
  double sum = 0;
  for (long n = 0; n < s.malletRiseN + s.malletFallN; n++) sum += orbitMalletAt(static_cast<double>(n), s.malletRiseN, s.malletFallN);
  s.malletSum = sum > 0 ? sum : 1;
}

/* The Mallet (2 Dec, the owner's, after two blind rounds on
   claude/orbit-excite-study): a burst at each note's start, fed into the
   modes and never into the dry, so it is heard only as what it sets
   ringing. Noise in every form was out (even softened it "feels broken"); the
   Strike was kept: the note's own first eight harmonics, with Schroeder's
   phases (the same spectrum at a low crest; all in phase, round 1's, rang the
   bank as a pulse train, 12 dB of crest at the onset), turned as the voice
   turns - the left a quarter of each harmonic's period behind, as the modes
   read the voice - so on a sine, which rings only its fundamental's
   clockwise mode, it sets every harmonic ringing. On the felt piano, whose
   own partials already ring them, it could not be told from none, which is
   fine.

   Its level follows the voice as it stands, sample by sample: the level and
   the amp envelope (`amp`), so a pad that swells in over 600 ms is barely
   struck (intended: its first 60 ms are near silence), and the velocity
   squared, fixed at the strike. Every mode a burst reaches is struck to
   about the Mallet's level times what a held partial of the voice sustains
   it at, whatever the Decay (the mode's input gain is 1 - r, divided out).
   The Mallet scales the level and nothing else, so turning it up makes it
   louder only, linear in level. Round 2 tried three falls (25, 60, 150 ms)
   with and without velocity and they sounded alike; 60 ms by velocity was
   the recommendation.

   When it strikes: a Poly voice at its birth; in Mono and Dyad, where Orbit
   runs once at the Plane's place, whenever the amp envelope starts its
   attack (Mseg::starts) - a note from silence, or over one in its release,
   and a key over a held one only under Retrigger, which strikes the
   envelopes again. A legato note is not struck: the envelope's legato rule
   says the note goes on, and so does the ring. */
struct OrbitMallet {
  long age = -1;       // samples since the strike; below nought, none sounding
  double vel = 1;      // the velocity it was struck at, nought to one
  double a0 = 0;       // its strength before the voice's amp and the knob, set at its first sample
  double level = 0;    // the knob, glided as Orbit's settings are
  double shift = 0;    // where in its period this strike's pattern starts, radians of the fundamental
  std::array<Cplx, kOrbitModes> rotX {}, rotY {};
  void strike(double velocity, double at = 0) { *this = OrbitMallet(); age = 0; vel = velocity; shift = at; }
};

/* `z`, what the modes hear, with the burst added: `z` itself, to the bit,
   while none is sounding or the Mallet is at nought. `phase` is the voice's
   (its fundamental's, the right's), `hz` its pitch, `amp` its level and amp
   envelope now. A burst's age runs whether or not the Mallet is up, so a
   knob turned up after a note never strikes it late. */
inline Cplx orbitStrike(const OrbitSettings& s, OrbitMallet& m, double rate, double phase, double hz, double amp, Cplx z) {
  if (m.age < 0) return z;
  const long n = m.age++;
  if (n >= s.malletRiseN + s.malletFallN) { m.age = -1; return z; }
  if (n == 0) {
    const double r = std::exp(-6.907755 / (std::fmax(1.0, s.decayMs) * 0.001 * rate)), g = 1 - r;
    const double v = std::pow(std::fmax(0.0, std::fmin(1.0, m.vel)), kOrbitMalletVel);
    m.a0 = kOrbitMalletLevel * s.malletScale * v / g / s.malletSum;
    m.level = s.mallet;
    const double nyq = 0.49 * rate;
    for (int k = 1; k <= kOrbitModes; k++) {
      // Schroeder's phases for eight harmonics, pi k (k - 1) / 8; the left's a quarter of each one's period later.
      const double ph = kPi * k * (k - 1) / kOrbitModes + k * m.shift, on = k * hz < nyq ? 1.0 : 0.0;
      m.rotX[static_cast<std::size_t>(k - 1)] = std::polar(on, ph - k * kPi / 2);
      m.rotY[static_cast<std::size_t>(k - 1)] = std::polar(on, ph);
    }
  } else {
    m.level += (s.mallet - m.level) * s.glide;
  }
  if (m.level <= 0) return z;
  const double e = orbitMalletAt(static_cast<double>(n), s.malletRiseN, s.malletFallN) * m.a0 * m.level * amp;
  // Harmonic k is the real part of e^{ik phase} turned by its constant: one sincos and a few products a sample.
  const Cplx w1 = std::polar(1.0, phase);
  Cplx wk = 1;
  double x = 0, y = 0;
  for (std::size_t k = 0; k < static_cast<std::size_t>(kOrbitModes); k++) {
    wk *= w1;
    x += (wk * m.rotX[k]).real();
    y += (wk * m.rotY[k]).real();
  }
  return z + Cplx(x, y) * e;
}

struct OrbitState {
  std::array<Cplx, 2 * kOrbitModes> y {};
  double amount = -1;  // where the amount has glided to; below nought until the first sample
  double hz = -1;      // and the note's pitch, likewise
  double trimK = 0;
  std::array<double, 2 * kOrbitModes> w {};
  double trim = 1;     // what the dry is trimmed by this sample: the caller's to read
  void clear() { *this = OrbitState(); }
  // The upper four's rings, emptied once the governor has faded them out, so they come back from silence.
  void clearHigh() { for (int k = 2 * 4; k < 2 * kOrbitModes; k++) y[static_cast<std::size_t>(k)] = 0; }
};

/* The ring of one input point `z` (each voice's pair at its full quarter
   turn), at a note's pitch, its state an instance's: what is added to the
   heard pair, already at the Amount and trimmed. The dry is the caller's to
   trim, by `st.trim`.

   Where the Mallet feeds in (2 Dec): `z` is all the modes hear, so its
   burst (orbitStrike) is added to `z` by the caller - voices.h, where the
   voice's pair is read, and plane.h's pair in Mono and Dyad - before this
   call, beside the voice's own pair and never into the dry. Each mode's
   input gain is g = 1 - r, which the burst divides out, so it is heard at
   the same level at any Decay. */
inline Cplx orbitRing(const OrbitSettings& s, OrbitState& st, double noteHz, double rate, Cplx z) {
  const double r = std::exp(-6.907755 / (std::fmax(1.0, s.decayMs) * 0.001 * rate)), g = 1 - r;
  const double nyq = 0.49 * rate;
  const auto pole = [&](double f) { return std::polar(r, kTwoPi * std::fmin(nyq, std::fmax(0.0, f)) / rate); };
  if (st.amount < 0) {
    st.amount = s.amount; st.hz = noteHz; st.trimK = s.trimK; st.w = s.w;
  } else {
    st.amount += (s.amount - st.amount) * s.glide;
    st.hz += (noteHz - st.hz) * s.hzGlide;
    st.trimK += (s.trimK - st.trimK) * s.glide;
    for (std::size_t m = 0; m < st.w.size(); m++) st.w[m] += (s.w[m] - st.w[m]) * s.glide;
  }
  const double f0 = st.hz;
  Cplx wet = 0;
  for (int k = 1; k <= kOrbitModes; k++) {
    const double high = k > 4 ? s.highW : 1;
    /* A mode at or past 0.49 of the rate, or one of the upper four the
       governor has taken out, is not run - and its ring emptied (10 Dec),
       with every mode above it: until then it was left as it stood, and a
       note bent or glided back down under the limit, or the upper four given
       back, rang it on from the moment it was skipped. */
    if (k * f0 >= nyq || high <= 0) {
      for (int j = 2 * k - 2; j < 2 * kOrbitModes; j++) st.y[static_cast<std::size_t>(j)] = 0;
      break;
    }
    Cplx& a = st.y[static_cast<std::size_t>(2 * k - 2)];
    Cplx& b = st.y[static_cast<std::size_t>(2 * k - 1)];
    a = g * z + pole(k * f0 + s.splitHz) * a;
    b = g * z + std::conj(pole(k * f0 - s.splitHz)) * b;
    wet += high * (st.w[static_cast<std::size_t>(2 * k - 2)] * a + st.w[static_cast<std::size_t>(2 * k - 1)] * b);
  }
  for (auto& v : st.y) {
    if (std::fabs(v.real()) < 1e-30) v.real(0);
    if (std::fabs(v.imag()) < 1e-30) v.imag(0);
  }
  st.trim = 1 / (1 + 4 * st.amount * st.trimK);
  return st.trim * st.amount * 4.0 * wet;
}

/* A ring let go (1 Dec, the owner's "a lot of cracking and audio blips"):
   when a Poly voice's release ends, the voice is erased, and until this its
   Orbit ring went with it - in one sample, at whatever level four seconds'
   decay had left it, about two clicks a note on a sine and on the pad
   (core/tests/pieces/orbitclicks.py). Now the ring is handed to a tail that
   rings on at the voice's last pitch with nothing more going in, under the
   hand's settings as they move, until it is 100 dB under full scale, when
   it goes (a step of 1e-5, under anything the clicks measure counts). Past
   kOrbitTails the oldest, which is the quietest since all decay alike, is
   faded over the governor's cut (10 ms) rather than dropped; only past twice
   that, rings let go faster than a fade can finish, is the oldest dropped
   whole. The governor counts each tail as a voice's Orbit and lets them go
   first. Held in a fixed array: nothing is made on the audio thread. */
inline constexpr int kOrbitTails = 8;
struct OrbitTail {
  OrbitState st;
  double hz = 0, gain = 1, fadeStep = 0;
  int born = 0, check = 0;
};
struct OrbitTails {
  std::array<OrbitTail, 2 * kOrbitTails> at {};
  int n = 0;
  void clear() { n = 0; }
  // How many are ringing, not counting those fading out.
  int ringing() const { int k = 0; for (int i = 0; i < n; i++) if (at[static_cast<std::size_t>(i)].fadeStep == 0) k++; return k; }
  void drop(int i) {
    for (int k = i; k + 1 < n; k++) at[static_cast<std::size_t>(k)] = at[static_cast<std::size_t>(k + 1)];
    n--;
  }
  // The oldest still ringing fades out over `cut` samples.
  void fadeOldest(int cut) {
    for (int i = 0; i < n; i++) {
      auto& t = at[static_cast<std::size_t>(i)];
      if (t.fadeStep == 0) { t.fadeStep = 1.0 / std::max(1, cut); return; }
    }
  }
  // A voice's ring, kept ringing; in order of birth, so the oldest is first.
  void keep(const OrbitState& st, double hz, int born, int cut) {
    if (n == static_cast<int>(at.size())) drop(0);
    if (ringing() >= kOrbitTails) fadeOldest(cut);
    int i = n;
    while (i > 0 && at[static_cast<std::size_t>(i - 1)].born > born) i--;
    for (int k = n; k > i; k--) at[static_cast<std::size_t>(k)] = at[static_cast<std::size_t>(k - 1)];
    auto& t = at[static_cast<std::size_t>(i)];
    t.st = st; t.hz = hz; t.gain = 1; t.fadeStep = 0; t.born = born; t.check = 0;
    n++;
  }
};

// How loud a ring's state can be heard, at most: every mode at its weight's
// most, at four times unity and the Amount it has glided to.
inline double orbitLoudest(const OrbitState& st) {
  double sum = 0;
  for (const auto& v : st.y) sum += std::fabs(v.real()) + std::fabs(v.imag());
  return 4 * std::fabs(st.amount) * sum;
}

/* One sample of a hand's tails: their rings, summed, with nothing going in.
   `highOut` empties the bank's upper four, as the voices' are. */
inline Cplx orbitTailsStep(const OrbitSettings& s, OrbitTails& tails, double rate, bool highOut) {
  Cplx sum = 0;
  for (int i = 0; i < tails.n; i++) {
    auto& t = tails.at[static_cast<std::size_t>(i)];
    if (highOut) t.st.clearHigh();
    sum += t.gain * orbitRing(s, t.st, t.hz, rate, Cplx(0, 0));
    bool gone = false;
    if (t.fadeStep > 0) { t.gain -= t.fadeStep; gone = t.gain <= 0; }
    if (!gone && ++t.check >= 64) { t.check = 0; gone = orbitLoudest(t.st) < 1e-5; }
    if (gone) { tails.drop(i); i--; }
  }
  return sum;
}

}  // namespace scope
