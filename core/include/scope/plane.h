// The plane, ported from inside `makeGeneratorCore` in web/scope.html:
// `planeOp` (mirror, twist, the clip or fold at a radius, the
// snap), the echo and chorus (`makeTimeFx`, `readLine`, `timeStep`), the
// non-linear stage's oversampler (`makeOversampler`), and the three calls the
// block makes of it - `planeSetup`, `planeTick` and `planeStep`. One plane for
// three pairs: layer A's picture, layer B's, and the heard pair, each with its
// own oversampler and its own delay lines. Layer B can have a shape and a time
// stage of its own (the page's `shapeOfB` and `timeOfB`), and then its share
// of the heard pair goes through a fourth oversampler and fourth lines, and
// is added to A's.
//
// Two decisions that differ from the page, neither audible:
//
// - The page makes a pair's delay lines the first time they are wanted, two
//   seconds of them, and keeps them. Here they are made with the plane, since
//   allocating on the audio thread is how a plugin glitches. A line made early
//   holds noughts until it is first written, which is what a line made late
//   starts with, so nothing it plays differs.
// - The page makes new oversamplers when the factor changes, and the change
//   empties their histories. Here they are emptied in place, at the largest
//   size, for the same reason.
//
// The delay lines are Float32Arrays in the page, so they are `float` here: a
// line of doubles would play back values the page never stored.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

#include "scope/bend.h"
#include "scope/drift.h"
#include "scope/space.h"
#include "scope/orbit.h"
#include "scope/spin.h"
#include "scope/voice.h"
#include "scope/wave.h"

namespace scope {

/* The Plane's type (1 Dec, the owner's, after the Plane prototypes): one at a
   time, over analytic.h's engine. Custom is today's bend, every stage of it as
   it was (Mirror, Radial, Twist, Snap, Soft and where they act), which an
   older setup that uses them loads as (setup.h's version-16 pass), and the
   engine's own default, so a generator set field by field plays as it always
   did; a setup's default is Spin, at a Mix of nought, which is no Plane.
   Crush is today's Snap alone, with its Soft and where it acts. */
enum PlaneType { kPlaneCustom = 0, kPlaneSpin = 1, kPlaneOrbit = 2, kPlaneCrush = 3 };

// The fields of a layer's tone that bend its pair, which layer B has its own
// of; the page's defaults.
struct PlaneShapeTone {
  int planeMirror = 0;  // a bitmask: 1 folds X onto its positive half, 2 folds Y
  double planeRadius = 0.4;
  int planeLimit = 0;  // 0 nothing, 1 the clip, 2 the fold
  double planeScaleX = 1, planeScaleY = 1, planeShear = 0;
  double planeTwist = 0, planeSnap = 0;
  /* The bend's Soft, nought to one (30 Nov, bend.h says what it does), and
     where the bend acts: on the chord, after the voices are summed (false,
     as it always did), or on each note before the sum (true). Each note acts
     only on a Poly hand's voices; the generator says which hands are. */
  double planeSoft = 0;
  bool planeEach = false;
  int planeType = kPlaneCustom;
  /* Spin (1 Dec, spin.h): the rate a ratio of each note (`spinByNote`) or in
     hertz, the hand from nought (Raw) to one (Clean), the mix, and Low keep in
     hertz, nought for none. */
  bool spinByNote = true;
  double spinRatio = 0.5, spinHz = 0, spinHand = 1, spinMix = 0, spinLowKeep = 0;
  /* Orbit (1 Dec, orbit.h): the bank of eight or the one pair, the pitch as a
     ratio of the note, the decay in milliseconds, the split in hertz, the
     hand from -1 to 1 and the amount, nought off. */
  bool orbitBank = true;
  double orbitPitch = 1, orbitDecayMs = 2000, orbitSplit = 0, orbitHand = 1, orbitAmount = 0;
};

// And its echo and chorus, which layer B has its own of too.
struct PlaneTimeTone {
  double delayMix = 0, delayMs = 375, delayFeedback = 0.35;
  bool delayPingPong = false;
  // F5c: the repeats' tone (1 open), low cut (0 off), width (1 as it was) and wow (0 still).
  double delayTone = 1, delayLowCut = 0, delayWidth = 1, delayWow = 0;
  /* The Delay's fade and its shift (1 Dec, drift.h): Phosphor in place of
     Even (false, as it always was), and each repeat turned by this many
     hertz, nought for none. */
  bool delayPhosphor = false;
  double delayShiftHz = 0;
  double chorusMix = 0, chorusRate = 0.6, chorusDepthMs = 3, chorusMs = 12, chorusFeedback = 0;
  /* The Chorus's mode (1 Dec, drift.h): Drift in place of the Chorus (false,
     as it always was), its copies, its Wander and its Width (nought to one,
     a half about the Chorus's own). It shares the Chorus's Mix, Rate and Time. */
  bool chorusDrift = false;
  int driftCopies = 4;
  double driftWander = 0, driftWidth = 0.5;
  DriftSettings drift() const { return { driftCopies, chorusMs, chorusRate, driftWander, driftWidth, chorusMix }; }
  // P8e, the phaser: amount, sweep in hertz, range (0 to 1 of its octaves), resonance.
  double phaserMix = 0, phaserRate = 0.3, phaserDepth = 0.7, phaserFeedback = 0.3;
  // F5b: which order the three run in after the plane, an index into kFxOrders.
  int fxOrder = 0;
  // P9, the reverb: its mix, size (0 to 1 of a log law of decay times), tone
  // (one open), pre-delay in milliseconds and spread (nought keeps the figure).
  double reverbMix = 0, reverbSize = 0.4, reverbTone = 0.6, reverbPreMs = 10, reverbSpread = 0;
  // The EQ (17 Nov): each band's gain in dB, nought for none, and where it
  // acts in hertz; the mid's width in octaves.
  double eqLow = 0, eqLowHz = 160, eqMid = 0, eqMidHz = 1000, eqMidWidth = 1, eqHigh = 0, eqHighHz = 4000;
  /* Its two cuts (23 Nov, the owner's five points): a low cut, Web Audio's
     highpass, and a high cut, its lowpass, each 12 dB an octave, where it
     acts in hertz and its resonance as a plain Q (the node takes it in
     decibels, 20 log10 of this). A cut at its end of the range - the low at
     20 Hz, the high at 20 kHz, where the knobs start - is out, as a gain of
     nought is, so an EQ with its cuts at their ends is the three bands to
     the bit. */
  double eqCutLowHz = 20, eqCutLowQ = 0.71, eqCutHighHz = 20000, eqCutHighQ = 0.71;
  /* Whether the EQ is in at all (17 Nov, the owner's): its switch is a field,
     the one rack module whose is, so an EQ switched off keeps its curve and a
     flat one switched on is ready to shape. Off, no band runs, whatever the
     gains: the same to the bit as no EQ. */
  bool eqOn = false;
  /* Space (30 Nov, space.h): the width, the turn in radians, the swing's rate
     in hertz (worked out from its sync and the tempo where it has one), the
     right channel's offset in ms, and whether the turn and swing have the
     whole circle. At rest it is not run at all. */
  double spaceWidth = 1, spaceTurn = 0, spaceSwingHz = 0, spaceOffsetMs = 0;
  bool spaceFull = false;
  SpaceSettings space() const { return { spaceWidth, spaceTurn, spaceSwingHz, spaceOffsetMs, spaceFull }; }
};

/* The orders the phaser (p), the chorus (c) and the delay (d) can run in, as
   the page's FX_ORDER_STAGES: the first is the order they always had. A setup
   names its order by these letters (fxOrder) and the engine is given the
   index, which is never stored, so this table can grow without a saved code
   changing what it means. The plane is always first: its turn is the screen's
   rotation, which the trigger and the lanes see before anything copies it. */
inline constexpr const char* kFxOrders[] = { "pcd", "pdc", "cpd", "cdp", "dpc", "dcp" };
inline constexpr int kFxOrderCount = 6;

// What a layer has of the plane: layer B's own is this.
struct PlaneLayerTone : PlaneShapeTone, PlaneTimeTone {};

// The fields of layer A's tone the plane reads: its own, and the
// oversampling, which is one for the page.
struct PlaneTone : PlaneLayerTone {
  double planeOS = 2;
};

// A sample's pushes from the routings onto a layer's plane, as the page's
// accumulator holds them.
struct PlanePushes {
  double radius = 0, twist = 0, echo = 0, echoTime = 0, turn = 0, phaser = 0, delayTone = 0;
  double reverb = 0, reverbSize = 0, reverbTone = 0;  // P9
  double spaceTurn = 0;  // Space's Turn (30 Nov), in quarters of pi
};

class Plane {
 public:
  // A pair a layer: since P4 the heard pair is the layers' pictures summed,
  // and no longer goes through the plane apart from them.
  enum Pair { A = 0, B = 1 };

  // A layer's shape as `setup` and `tick` work it out: the page's `planeOf`.
  struct Shape {
    bool linear = false, nonlinear = false;
    int mirror = 0, limit = 0;
    double snap = 0, radius = 0, twist = 0, sx = 1, sy = 1, shear = 0, turn = 0, tc = 1, ts = 0;
    double soft = 0;
    /* Each note (30 Nov): the bend is the voices', so the plane leaves it out
       (`nonlinear` false, and its crossfade takes it out over the switch
       time); `bends` is whether a bend is asked at all, in either place. */
    bool each = false, bends = false;
    BendSettings bend() const { return { mirror, limit, radius, twist, snap, soft }; }
    /* The type (1 Dec), and Spin: on (`spins`, a Mix away from nought), and
       where - on each Poly voice by its own pitch (`spinEach`, the generator
       runs it), or on the pair here (`spinSum`: in hertz, which is the same
       arithmetic on the sum as on each note, the shift being linear; or in a
       hand with no sum, Mono and Dyad, at its lower note's pitch). */
    int type = kPlaneCustom;
    bool spins = false, spinEach = false, spinSum = false;
    SpinSettings spin;
    /* Orbit (1 Dec): on (an Amount away from nought), on each Poly voice by
       its pitch (`orbitEach`), or on the pair here in Mono and Dyad. */
    bool orbits = false, orbitEach = false, orbitSum = false;
    OrbitSettings orbit;
  };
  // And its time stage: the page's `timeOf`.
  struct Time {
    const PlaneTimeTone* t = nullptr;
    bool on = false, delayOn = false, phOn = false;
    double echo = 0, echoMs = 375, phase = 0, sin = 0, cos = 1;
    double ph = 0, phPhase = 0, aL = 0, aR = 0;  // the phaser's amount, sweep, and each channel's coefficient
    double toneA = 0, cutA = 0;                     // F5c: the repeats' one-poles, nought skipped
    double toneAt = NAN;                            // the tone the coefficient was last worked out for
    // P9, the reverb: on, its mix this sample, the size and tone last worked
    // out, each line's gain, the input's scale, the tone's one-pole, the
    // pre-delay in samples and Y's taps turned by the spread.
    bool revOn = false;
    double rev = 0, revSizeAt = NAN, revToneAt = NAN;
    std::array<double, 8> revG {};
    double revIn = 0, revDampA = 0, revC = 1, revS = 0;
    int revPre = 0;
    /* The EQ (17 Nov): which bands are in (1 the low shelf, 2 the mid, 4 the
       high shelf, and since 23 Nov 8 the low cut and 16 the high cut; a band
       at nought dB, or a cut at its end, is left out, so it is exact), and
       each band's coefficients, b0 b1 b2 a1 a2 over a0, worked out only when
       what they are made from moves. */
    int eqBands = 0;
    std::array<std::array<double, 5>, 5> eqC {};
    std::array<std::array<double, 2>, 5> eqAt { { { NAN, NAN }, { NAN, NAN }, { NAN, NAN }, { NAN, NAN }, { NAN, NAN } } };
    double eqWidthAt = NAN;
    /* Space (30 Nov): asked this block (a setting away from rest, or a
       routing on its Turn), its instance's state, and whether it runs this
       sample - asked, or still gliding back to rest. */
    bool spAsked = false, spLive = false;
    SpaceState sp;
  };

  explicit Plane(double rate)
      : rate_(rate), reverbPreMax_(static_cast<int>(std::ceil(0.1 * rate)) + 4),
        delayMax_(static_cast<int>(std::ceil(2 * rate)) + 4),
        chorusMax_(static_cast<int>(std::ceil(0.05 * rate)) + 4),
        delayGlide_(1 - std::exp(-1 / std::fmax(1.0, 50 * rate / 1000))), phaserTop_(0.45 * rate),
        taps2_(lowpassTaps(2)), taps4_(lowpassTaps(4)) {
    spaceMake(timeA_.sp, rate); spaceMake(timeB_.sp, rate);
    for (auto& fx : fx_) {
      fx.spl.make(rate);
      fx.dl.assign(static_cast<std::size_t>(delayMax_), 0.0f);
      fx.dr.assign(static_cast<std::size_t>(delayMax_), 0.0f);
      fx.cl.assign(static_cast<std::size_t>(chorusMax_), 0.0f);
      fx.cr.assign(static_cast<std::size_t>(chorusMax_), 0.0f);
      fx.drift.make(rate);  // Drift's lines (1 Dec), here and not on the audio thread
    }
    // The reverb's lines, each layer's two channels, made here and not on the audio thread.
    for (int i = 0; i < kReverbLines; i++) reverbLen_[i] = std::max(1, static_cast<int>(jsRound(kReverbLineMs[i] * rate / 1000)));
    for (int k = 0; k < kReverbDiffusers; k++)
      reverbDiffuseLen_[k] = std::max(1, static_cast<int>(jsRound(kReverbDiffuseMs[k] * rate / 1000)));
    for (auto& fx : fx_) {
      for (auto* c : { &fx.rvx, &fx.rvy }) {
        c->pre.assign(static_cast<std::size_t>(reverbPreMax_), 0.0);
        for (int k = 0; k < kReverbDiffusers; k++) c->ap[k].assign(static_cast<std::size_t>(reverbDiffuseLen_[k]), 0.0);
        for (int i = 0; i < kReverbLines; i++) c->lines[i].assign(static_cast<std::size_t>(reverbLen_[i]), 0.0);
      }
    }
  }

  // What the plane does this block; true if it does anything. `b` is layer
  // B's tone when it has anything of its own in force (the page's `withB`),
  // `shapeOwn` whether that is its plane (`planeOwn`), with `turnB` its turn
  // in radians, and `timeOwn` which of its time modules (G6: 1 the phaser, 2
  // the chorus, 4 the delay, 8 the reverb; 16 the EQ since 17 Nov, 32 Space
  // since 30 Nov). A `b` alone is all of them, as it was while B's own
  // effects were one switch.
  bool setup(const PlaneTone& t, bool twistRouted, bool echoRouted, const PlaneLayerTone* b = nullptr,
             double turnB = 0, bool turnRouted = false, bool phaserRouted = false, bool reverbRouted = false,
             bool shapeOwn = true, int timeOwn = 63, bool polyA = false, bool polyB = false) {
    phaserRouted_ = phaserRouted;
    reverbRouted_ = reverbRouted;
    const int want = t.planeOS == 4 ? 4 : t.planeOS == 1 ? 1 : 2;
    if (want != factor_) {
      factor_ = want;
      for (auto& os : os_) os.reset(want, want == 4 ? taps4_ : taps2_);
    }
    shapeSet(shapeA_, t, twistRouted, 0, polyA);
    shapeOwnB_ = b != nullptr && shapeOwn;
    timeOwnB_ = b != nullptr ? timeOwn & 63 : 0;
    ownB_ = shapeOwnB_ || timeOwnB_ != 0;
    if (shapeOwnB_) shapeSet(shapeB_, *b, twistRouted, turnB, polyB);
    turnRoutedB_ = turnRouted;  // read only where B has its own
    turnB_ = turnB;
    linearOn_ = shapeA_.linear || (shapeOwnB_ && (shapeB_.linear || shapeB_.turn != 0 || turnRoutedB_));
    // Or a pair's stage still fading out, which has to be stepped to get there.
    nonlinearOn_ = shapeA_.nonlinear || (shapeOwnB_ && shapeB_.nonlinear) || nlIn_[0] > 0 || nlIn_[1] > 0;
    // Spin on the pair, or still fading out of it (1 Dec).
    spinOn_ = shapeA_.spinSum || (shapeOwnB_ && shapeB_.spinSum) || spIn_[0] > 0 || spIn_[1] > 0;
    orbitOn_ = shapeA_.orbitSum || (shapeOwnB_ && shapeB_.orbitSum) || obIn_[0] > 0 || obIn_[1] > 0;
    timeSet(timeA_, t, echoRouted);
    if (timeOwnB_ != 0) timeSet(timeB_, *b, echoRouted);
    timeOn_ = timeA_.on || (timeOwnB_ != 0 && timeB_.on);
    // Drift and the repeats' shift (1 Dec), what the governor costs a pass of each by: on, or a shift still fading out.
    driftOn_ = timeDrifts(timeA_) || ((timeOwnB_ & 2) && timeDrifts(timeB_));
    shiftOn_ = timeShifts(timeA_, 0) || ((timeOwnB_ & 4) && timeShifts(timeB_, 1));
    phosphorOn_ = (timeA_.delayOn && t.delayPhosphor) || ((timeOwnB_ & 4) && timeB_.delayOn && b != nullptr && b->delayPhosphor);
    // Space counts as a time module for what the plane costs and whether it runs at all.
    if (timeA_.spAsked || timeA_.spLive || ((timeOwnB_ & 32) && (timeB_.spAsked || timeB_.spLive))) timeOn_ = true;
    // A new block for the pairs' modules, as the page's planeSetup: asked of each pair as it is stepped.
    for (auto& fx : fx_) { fx.was = fx.ran; fx.ran = 0; }
    return linearOn_ || nonlinearOn_ || timeOn_ || spinOn_ || orbitOn_;
  }

  // This sample's radius, twist and echo from their pushes, and the chorus's
  // sweep; layer B's own from B's pushes, through B's fade.
  void tick(const PlaneTone& t, const PlanePushes& a, double dt, const PlaneLayerTone* b = nullptr,
            const PlanePushes& pb = {}) {
    shapeA_.radius = std::fmax(0.02, std::fmin(1.0, t.planeRadius + a.radius * 0.5));
    // The Twist knob is Custom's alone (1 Dec); its slot's pushes act in every type (shapeSet says why).
    shapeA_.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (shapeA_.type == kPlaneCustom ? t.planeTwist : 0) + a.twist * kPi));
    if (shapeOwnB_ && b) {
      shapeB_.radius = std::fmax(0.02, std::fmin(1.0, b->planeRadius + pb.radius * 0.5));
      shapeB_.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (shapeB_.type == kPlaneCustom ? b->planeTwist : 0) + pb.twist * kPi));
      // B's turn under a routing, a sample at a time.
      if (turnRoutedB_) {
        const double turn = turnB_ + pb.turn * kPi;
        shapeB_.turn = turn; shapeB_.tc = std::cos(turn); shapeB_.ts = std::sin(turn);
      }
    }
    timeTick(timeA_, a, dt);
    if (timeOwnB_ != 0 && b) { timeTick(timeB_, pb, dt); timeShare(timeB_, timeA_, timeOwnB_); }
  }

  // A pair through the whole of it: the matrix, the non-linear stage inside
  // the oversampling, layer B's turn, then the chorus and the delay. Through
  // layer B's own when `layerB` and B has its own, A's otherwise. The
  // answer is `x`, `y`.
  void step(Pair pair, double x, double y, bool layerB = false) {
    const Shape& s = layerB && shapeOwnB_ ? shapeB_ : shapeA_;
    const Time& T = layerB && timeOwnB_ != 0 ? timeB_ : timeA_;
    if (s.linear) {
      const double sheared = x + s.shear * y;
      x = s.sx * sheared; y = s.sy * y;
    }
    /* Crossfaded in and out over the switch time, a pair at a time, as
       the voice's shaper is: the oversampler is a delay of its own, so a
       stage switched straight in or out - a routing on the twist arriving,
       the Picture amount crossing nought - was a step (the page's
       planeStep says why). Its history is emptied as it comes in. */
    double& in = nlIn_[pair];
    int& wait = nlWait_[pair];
    if (!s.nonlinear) wait = 0;
    if (s.nonlinear || in > 0) {
      // Emptied as it comes in, then run unheard while it fills (kSwitchPrime), then crossfaded.
      bool priming = false;
      if (s.nonlinear && in == 0) {
        if (wait == 0) { wait = switchPrime_ + 1; if (factor_ != 1) os_[pair].clear(); }
        priming = --wait > 0;
      }
      if (!priming) in = s.nonlinear ? std::fmin(1.0, in + switchStep_) : std::fmax(0.0, in - switchStep_);
      if (priming || in > 0) {
        cur_ = &s;
        double nx, ny;
        if (factor_ == 1) { op(x, y); nx = this->x; ny = this->y; }
        else {
          os_[pair].step(x, y, [this](double& px, double& py) { op(px, py); px = this->x; py = this->y; });
          nx = os_[pair].outX; ny = os_[pair].outY;
        }
        x = switchBlend(x, nx, in);
        y = switchBlend(y, ny, in);
      }
    }
    /* Spin on the pair (1 Dec), where the bend is: faded in and out over the
       switch time as the bend is, its state emptied as it comes in, then run
       unheard while the chains fill. At a note's pitch in Mono and Dyad
       (setNoteHz), any in hertz. */
    {
      double& sin_ = spIn_[pair];
      int& swait = spWait_[pair];
      if (!s.spinSum) swait = 0;
      if (s.spinSum || sin_ > 0) {
        bool priming = false;
        if (s.spinSum && sin_ == 0) {
          if (swait == 0) { swait = switchPrime_ + 1; spin_[pair].clear(); }
          priming = --swait > 0;
        }
        if (!priming) sin_ = s.spinSum ? std::fmin(1.0, sin_ + switchStep_) : std::fmax(0.0, sin_ - switchStep_);
        if (priming || sin_ > 0) {
          double nx = x, ny = y;
          spinStep(s.spin, spin_[pair], noteHz_[pair], rate_, nx, ny);
          x = switchBlend(x, nx, sin_);
          y = switchBlend(y, ny, sin_);
        }
      }
    }
    /* Orbit on the pair (1 Dec), in Mono and Dyad, after Spin's place: its
       ring added at the note's pitch, faded in and out as Spin is. The pair
       here is whatever this plane is given - the drawn pair, the heard one -
       so in Dyad its directions are the Phase's and the Width's, which a
       voice's full quarter turn is not: Poly's voices read that. */
    {
      double& oin = obIn_[pair];
      if (s.orbitSum || oin > 0) {
        if (s.orbitSum && oin == 0) orbit_[pair].clear();
        oin = s.orbitSum ? std::fmin(1.0, oin + switchStep_) : std::fmax(0.0, oin - switchStep_);
        if (oin > 0) {
          const Cplx ring = orbitRing(s.orbit, orbit_[pair], noteHz_[pair], rate_, Cplx(x, y));
          x += oin * ring.real(); y += oin * ring.imag();
        }
      }
    }
    if (s.turn != 0) {
      const double tx = x * s.tc - y * s.ts;
      y = x * s.ts + y * s.tc; x = tx;
    }
    // Space (30 Nov), after the bend and the turn and before the EQ: its place is fixed, as the EQ's is.
    if (T.spLive) { timeRuns(fx_[pair], 32); spaceStep(T.sp, fx_[pair].spl, x, y); }
    if (T.on) { timeStep(fx_[pair], T, x, y); x = this->x; y = this->y; }
    this->x = x; this->y = y;
  }

  double x = 0, y = 0;

  // Whether layer B's own plane is in force this block.
  bool ownB() const { return ownB_; }
  const Shape& shapeB() const { return shapeB_; }
  const Shape& shapeA() const { return shapeA_; }
  // The shape a layer's pair goes through: B's own while it has one, A's otherwise.
  const Shape& shapeOf(bool layerB) const { return layerB && shapeOwnB_ ? shapeB_ : shapeA_; }
  const Time& timeB() const { return timeB_; }

  // What the governor costs it by: the factor, and which stages are on.
  int factor() const { return factor_; }
  bool nonlinearOn() const { return nonlinearOn_; }
  /* How late the non-linear stage puts the pair, in base samples, as the
     settings ask for it rather than where its crossfade has got to: an
     oversampler of 32 taps a step delays by (32f - f) / f, 31 at either
     factor (planetest.py measured 31.00 at both), and nothing at 1x or off. */
  int nonlinearDelay() const {
    /* A bend asked of the voices (Each note) is as late, at the same factor,
       and stays so when the governor steps it down (BendOversampler's
       stepLate), so the latency a host is told does not move with the mode. */
    const bool wanted = shapeA_.bends || (shapeOwnB_ && shapeB_.bends);
    return wanted && factor_ > 1 ? (32 * factor_ - factor_) / factor_ : 0;
  }
  // A routing on Space's Turn, which runs it at rest as the echo's routing runs the delay; set before `setup`.
  void setSpaceRouted(bool on) { spaceRouted_ = on; }
  // Where layer A's Space is this sample, for the face (its drawing) and a harness.
  const SpaceState& spaceA() const { return timeA_.sp; }
  // A sample's walk of the non-linear stage's crossfade, set each block.
  void setSwitchStep(double step, int prime) { switchStep_ = step; switchPrime_ = prime; }
  // Each pair's share where `setup` asks it, with no crossfade: the generator's first block.
  void settleSwitch() {
    nlIn_[0] = shapeA_.nonlinear ? 1 : 0;
    nlIn_[1] = (shapeOwnB_ ? shapeB_ : shapeA_).nonlinear ? 1 : 0;
    nlWait_ = { 0, 0 };
    spIn_[0] = shapeA_.spinSum ? 1 : 0;
    spIn_[1] = (shapeOwnB_ ? shapeB_ : shapeA_).spinSum ? 1 : 0;
    spWait_ = { 0, 0 };
    obIn_[0] = shapeA_.orbitSum ? 1 : 0;
    obIn_[1] = (shapeOwnB_ ? shapeB_ : shapeA_).orbitSum ? 1 : 0;
  }
  bool timeOn() const { return timeOn_; }
  // The Chorus in Drift, and the Delay shifting its repeats (1 Dec), on either pair: what the governor counts.
  bool driftOn() const { return driftOn_; }
  bool shiftOn() const { return shiftOn_; }
  bool phosphorOn() const { return phosphorOn_; }
  // Spin on a pair here, or fading out of it (1 Dec): what the governor costs a pass of it by.
  bool spinOn() const { return spinOn_; }
  // And Orbit, and whether its bank's eight are asked there.
  bool orbitOn() const { return orbitOn_; }
  bool orbitBankOn() const { return shapeA_.orbit.bank || (shapeOwnB_ && shapeB_.orbit.bank); }
  // The note a pair's Spin follows by ratio where it runs here (Mono and Dyad: the lower note), in hertz.
  void setNoteHz(Pair pair, double hz) { noteHz_[pair] = hz; }
  // The reverb's decay to 60 dB down at a size, in seconds, as timeTick sets its gains: the tail a host is told.
  static double reverbT60(double size) { return kReverbT60Low * std::pow(kReverbT60Span, size); }

 private:
  static bool timeDrifts(const Time& T) { return T.t != nullptr && T.t->chorusMix > 0 && T.t->chorusDrift; }
  bool timeShifts(const Time& T, int pair) const {
    return T.delayOn && (T.t->delayShiftHz != 0 || fx_[static_cast<std::size_t>(pair)].rs.live());
  }
  // A routing on the echo's level keeps the line running at nought.
  void timeSet(Time& T, const PlaneTimeTone& t, bool echoRouted) const {
    T.t = &t;
    T.delayOn = t.delayMix > 0 || echoRouted;
    // F5c: the page's laws - 500 Hz to 20 kHz for the tone, 20 Hz to 1 kHz for the cut.
    T.cutA = t.delayLowCut > 0 ? 1 - std::exp(-kTwoPi * 20 * std::pow(50.0, std::fmin(1.0, t.delayLowCut)) / rate_) : 0;
    T.phOn = t.phaserMix > 0 || phaserRouted_;
    // The reverb, on its mix or a routing on it, as the echo is.
    T.revOn = t.reverbMix > 0 || reverbRouted_;
    T.revPre = static_cast<int>(std::fmax(0.0, std::fmin(static_cast<double>(reverbPreMax_ - 1),
                                                         jsRound(std::fmax(0.0, t.reverbPreMs) * rate_ / 1000))));
    const double spread = std::fmax(0.0, std::fmin(1.0, t.reverbSpread)) * kPi / 2;
    T.revC = std::cos(spread); T.revS = std::sin(spread);
    eqSet(T, t);
    T.on = T.delayOn || t.chorusMix > 0 || T.phOn || T.revOn || T.eqBands != 0;
    T.spAsked = t.space().asked() || spaceRouted_;
  }
  /* The EQ's three bands as Web Audio's BiquadFilterNode makes them (the
     Audio EQ Cookbook, with the shelves' slope at one, as the node has
     them), so the node's getFrequencyResponse is the reference the core's
     response is held to (core/tests/pieces/eq.py). Each frequency is held
     under 0.45 of the rate, where the phaser's sweep is, so a high shelf
     set at 16 kHz on a 22 kHz render is a shelf and not a fold. The mid's
     width is in octaves, turned into the node's Q by the analog relation.
     Bands 3 and 4 (23 Nov) are the cuts, the node's highpass and lowpass,
     whose Q is the plain one here (`widthOct` carries it) and 20 log10 of
     it on the node; `db` is not read for them. */
  static std::array<double, 5> eqCoefficients(int band, double db, double hz, double widthOct, double rate) {
    const double f = std::fmin(hz, 0.45 * rate);
    const double w0 = kTwoPi * f / rate, c = std::cos(w0), sn = std::sin(w0);
    const double A = std::pow(10.0, db / 40);
    double b0, b1, b2, a0, a1, a2;
    if (band >= 3) {
      const double alpha = sn / (2 * std::fmax(0.1, widthOct));
      if (band == 3) { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = (1 + c) / 2; }
      else { b0 = (1 - c) / 2; b1 = 1 - c; b2 = (1 - c) / 2; }
      a0 = 1 + alpha; a1 = -2 * c; a2 = 1 - alpha;
    } else if (band == 1) {
      const double q = eqWidthQ(widthOct), alpha = sn / (2 * q);
      b0 = 1 + alpha * A; b1 = -2 * c; b2 = 1 - alpha * A;
      a0 = 1 + alpha / A; a1 = -2 * c; a2 = 1 - alpha / A;
    } else {
      const double alpha = sn / 2 * std::sqrt(2.0), k = 2 * std::sqrt(A) * alpha;
      if (band == 0) {
        b0 = A * ((A + 1) - (A - 1) * c + k); b1 = 2 * A * ((A - 1) - (A + 1) * c); b2 = A * ((A + 1) - (A - 1) * c - k);
        a0 = (A + 1) + (A - 1) * c + k; a1 = -2 * ((A - 1) + (A + 1) * c); a2 = (A + 1) + (A - 1) * c - k;
      } else {
        b0 = A * ((A + 1) + (A - 1) * c + k); b1 = -2 * A * ((A - 1) + (A + 1) * c); b2 = A * ((A + 1) + (A - 1) * c - k);
        a0 = (A + 1) - (A - 1) * c + k; a1 = 2 * ((A - 1) - (A + 1) * c); a2 = (A + 1) - (A - 1) * c - k;
      }
    }
    return { b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0 };
  }
 public:
  // The mid's Q for a width in octaves; public so the tests can ask the node for the same filter.
  static double eqWidthQ(double widthOct) {
    const double w = std::fmax(0.05, widthOct), p = std::pow(2.0, w);
    return std::sqrt(p) / (p - 1);
  }
  // A band's coefficients, b0 b1 b2 a1 a2 (a0 one): the tests' way to the filter itself.
  static std::array<double, 5> eqBand(int band, double db, double hz, double widthOct, double rate) {
    return eqCoefficients(band, db, hz, widthOct, rate);
  }
 private:
  void eqSet(Time& T, const PlaneTimeTone& t) const {
    const double gains[3] = { t.eqLow, t.eqMid, t.eqHigh }, freqs[3] = { t.eqLowHz, t.eqMidHz, t.eqHighHz };
    T.eqBands = 0;
    if (!t.eqOn) return;
    for (int k = 0; k < 3; k++) {
      const double g = std::isfinite(gains[k]) ? std::fmax(-24.0, std::fmin(24.0, gains[k])) : 0;
      if (g == 0) continue;
      T.eqBands |= 1 << k;
      const double f = std::isfinite(freqs[k]) ? std::fmax(10.0, freqs[k]) : 1000;
      auto& at = T.eqAt[static_cast<std::size_t>(k)];
      const bool widthMoved = k == 1 && !(t.eqMidWidth == T.eqWidthAt);
      if (at[0] == g && at[1] == f && !widthMoved) continue;
      at = { g, f };
      if (k == 1) T.eqWidthAt = t.eqMidWidth;
      T.eqC[static_cast<std::size_t>(k)] = eqCoefficients(k, g, f, t.eqMidWidth, rate_);
    }
    // The cuts: in unless at their ends (20 Hz, 20 kHz, the knobs' ends exactly), whatever the gains.
    const double cutHz[2] = { t.eqCutLowHz, t.eqCutHighHz }, cutQ[2] = { t.eqCutLowQ, t.eqCutHighQ };
    for (int j = 0; j < 2; j++) {
      const int k = 3 + j;
      if (!std::isfinite(cutHz[j]) || (j == 0 ? !(cutHz[j] > 20) : !(cutHz[j] < 20000))) continue;
      T.eqBands |= 1 << k;
      const double f = std::fmax(10.0, cutHz[j]), q = std::isfinite(cutQ[j]) ? std::fmax(0.5, std::fmin(4.0, cutQ[j])) : 0.71;
      auto& at = T.eqAt[static_cast<std::size_t>(k)];
      if (at[0] == q && at[1] == f) continue;
      at = { q, f };
      T.eqC[static_cast<std::size_t>(k)] = eqCoefficients(k, 0, f, q, rate_);
    }
  }
  /* A module the hands share while another is B's own (G6) is layer A's to
     the sample, as the page's timeShare: its sweep, its level under A's
     routings and every coefficient worked out from them, so a shared chorus
     moves as one chorus, as it did while B had no effects of its own. */
  static void timeShare(Time& T, const Time& A, int own) {
    if (!(own & 1)) { T.ph = A.ph; T.phPhase = A.phPhase; T.aL = A.aL; T.aR = A.aR; }
    if (!(own & 2)) { T.phase = A.phase; T.sin = A.sin; T.cos = A.cos; }
    if (!(own & 4)) { T.echo = A.echo; T.echoMs = A.echoMs; T.toneA = A.toneA; T.toneAt = A.toneAt; }
    if (!(own & 8)) {
      T.rev = A.rev; T.revIn = A.revIn; T.revDampA = A.revDampA; T.revSizeAt = A.revSizeAt; T.revToneAt = A.revToneAt;
      T.revG = A.revG;
    }
    if (!(own & 16)) { T.eqBands = A.eqBands; T.eqC = A.eqC; T.eqAt = A.eqAt; T.eqWidthAt = A.eqWidthAt; }
    if (!(own & 32)) { T.spAsked = A.spAsked; T.spLive = A.spLive; T.sp = A.sp; }
  }
  void timeTick(Time& T, const PlanePushes& p, double dt) {
    const PlaneTimeTone& t = *T.t;
    // Space: ticked while asked, and on while it glides back to rest, then skipped.
    if (T.spAsked || T.sp.moving) { spaceTick(t.space(), T.sp, rate_, p.spaceTurn); T.spLive = T.sp.moving || T.spAsked; }
    else T.spLive = false;
    if (T.delayOn) {
      T.echo = std::fmax(0.0, std::fmin(1.0, t.delayMix + p.echo * 0.5));
      T.echoMs = p.echoTime == 0 ? t.delayMs : t.delayMs * std::pow(2.0, p.echoTime);
      // The tone from its knob and its push, worked out again only when it moves, as the page's.
      const double tone = std::fmax(0.0, std::fmin(1.0, t.delayTone + p.delayTone * 0.5));
      if (!(tone == T.toneAt)) {
        T.toneAt = tone;
        T.toneA = tone < 1 ? 1 - std::exp(-kTwoPi * 500 * std::pow(40.0, tone) / rate_) : 0;
      }
    }
    if (t.chorusMix > 0) {
      T.phase += kTwoPi * t.chorusRate * dt;
      if (T.phase >= kTwoPi) T.phase -= kTwoPi;
      T.sin = std::sin(T.phase); T.cos = std::cos(T.phase);
    }
    if (T.phOn) {
      T.ph = std::fmax(0.0, std::fmin(1.0, t.phaserMix + p.phaser * 0.5));
      T.phPhase += kTwoPi * t.phaserRate * dt;
      if (T.phPhase >= kTwoPi) T.phPhase -= kTwoPi;
      const double span = kPhaserOctaves * t.phaserDepth;
      T.aL = allpassCoef(kPhaserCentre * std::pow(2.0, span * std::sin(T.phPhase)));
      T.aR = allpassCoef(kPhaserCentre * std::pow(2.0, span * std::cos(T.phPhase)));
    }
    if (T.revOn) {
      T.rev = std::fmax(0.0, std::fmin(1.0, t.reverbMix + p.reverb * 0.5));
      // The gains and the tone worked out again only when they move, as the page's.
      const double size = std::fmax(0.0, std::fmin(1.0, t.reverbSize + p.reverbSize * 0.5));
      if (!(size == T.revSizeAt)) {
        T.revSizeAt = size;
        const double t60 = kReverbT60Low * std::pow(kReverbT60Span, size);
        double sq = 0;
        for (int i = 0; i < kReverbLines; i++) {
          T.revG[static_cast<std::size_t>(i)] = std::pow(10.0, -3 * reverbLen_[i] / (t60 * rate_));
          sq += T.revG[static_cast<std::size_t>(i)] * T.revG[static_cast<std::size_t>(i)];
        }
        T.revIn = std::sqrt(1 - sq / kReverbLines);
      }
      const double rtone = std::fmax(0.0, std::fmin(1.0, t.reverbTone + p.reverbTone * 0.5));
      if (!(rtone == T.revToneAt)) {
        T.revToneAt = rtone;
        T.revDampA = rtone < 1 ? 1 - std::exp(-kTwoPi * kReverbToneLow * std::pow(kReverbToneSpan, rtone) / rate_) : 0;
      }
    }
  }

  /* P8e, the phaser, as the page's: four first-order all-passes a channel,
     swept together in quadrature, fed back for the resonance and mixed with
     the dry pair at most half and half. The page's comment (makeTimeFx) has
     the reasons: four for two notches, quadrature because a phaser alike on
     both channels leaves a diagonal line a line. States below 1e-30 are
     flushed to nought, on both sides, so a silence never decays into
     denormals - which a native core pays for dearly and V8 does not, so the
     page does it only to stay equal to this. Fixed arrays, so nothing is
     allocated on the audio thread. */
  static constexpr int kPhaserStages = 4;
  static constexpr double kPhaserCentre = 700, kPhaserOctaves = 2.5, kPhaserFeedbackMax = 0.75;
  double allpassCoef(double hz) const {
    const double t = std::tan(kPi * std::fmin(hz, phaserTop_) / rate_);
    return (t - 1) / (t + 1);
  }
  // A channel's four in series: `s` holds each one's last input at o + k and last output at o + 4 + k.
  static double allpassChain(std::array<double, 4 * kPhaserStages>& s, int o, double a, double v) {
    for (int k = 0; k < kPhaserStages; k++) {
      const auto in = static_cast<std::size_t>(o + k), out = static_cast<std::size_t>(o + kPhaserStages + k);
      double y = a * v + s[in] - a * s[out];
      if (std::fabs(y) < 1e-30) y = 0;
      s[in] = v;
      s[out] = y;
      v = y;
    }
    return v;
  }

  void shapeSet(Shape& s, const PlaneShapeTone& t, bool twistRouted, double turn, bool poly) const {
    s.linear = t.planeScaleX != 1 || t.planeScaleY != 1 || t.planeShear != 0;
    /* The type (1 Dec): Custom bends as it always did; Crush is the Snap
       alone, whatever Mirror, Radial and Twist an edit in Custom left behind;
       Spin and Orbit bend nothing of their own. What every type keeps is the
       twist's slot: the Picture's Memory pushes it on every sound with a
       Picture amount (matrix.h's kStageBundles), so the base sine has always
       run the twist stage, and a routing on it is the player's. Taken out of
       the other types, that push would have changed nearly every sound there
       is; so it acts in all four, before the type, and only the Twist knob
       is Custom's. Where it acts is Custom's and Crush's switch; Spin and
       Orbit leave it on the chord, as the default always had it. */
    s.type = t.planeType == kPlaneSpin || t.planeType == kPlaneOrbit || t.planeType == kPlaneCrush ? t.planeType : kPlaneCustom;
    const bool custom = s.type == kPlaneCustom, crush = s.type == kPlaneCrush;
    s.bends = custom ? t.planeMirror != 0 || t.planeLimit != 0 || t.planeTwist != 0 || twistRouted || t.planeSnap > 0
                     : twistRouted || (crush && t.planeSnap > 0);
    s.each = poly && t.planeEach && (custom || crush);
    s.nonlinear = s.bends && !s.each;
    s.soft = std::isfinite(t.planeSoft) ? std::fmax(0.0, std::fmin(1.0, t.planeSoft)) : 0;
    s.mirror = custom ? t.planeMirror : 0;
    s.limit = custom ? t.planeLimit : 0;
    s.spins = s.type == kPlaneSpin && t.spinMix > 0;
    s.spinEach = s.spins && poly && t.spinByNote;
    s.spinSum = s.spins && !s.spinEach;
    s.spin.byNote = t.spinByNote;
    s.spin.ratio = std::isfinite(t.spinRatio) ? std::fmax(-4.0, std::fmin(4.0, t.spinRatio)) : 0;
    s.spin.hz = std::isfinite(t.spinHz) ? std::fmax(-2000.0, std::fmin(2000.0, t.spinHz)) : 0;
    s.spin.hand = std::isfinite(t.spinHand) ? std::fmax(0.0, std::fmin(1.0, t.spinHand)) : 1;
    s.spin.mix = std::isfinite(t.spinMix) ? std::fmax(0.0, std::fmin(1.0, t.spinMix)) : 0;
    s.spin.lowKeepHz = std::isfinite(t.spinLowKeep) ? std::fmax(0.0, std::fmin(0.45 * rate_, t.spinLowKeep)) : 0;
    s.spin.glide = spinGlide(rate_);
    s.orbits = s.type == kPlaneOrbit && t.orbitAmount > 0;
    s.orbitEach = s.orbits && poly;
    s.orbitSum = s.orbits && !poly;
    s.orbit.bank = t.orbitBank;
    s.orbit.pitch = std::isfinite(t.orbitPitch) ? std::fmax(0.0, std::fmin(16.0, t.orbitPitch)) : 1;
    s.orbit.decayMs = std::isfinite(t.orbitDecayMs) ? std::fmax(1.0, std::fmin(20000.0, t.orbitDecayMs)) : 2000;
    s.orbit.splitHz = std::isfinite(t.orbitSplit) ? std::fmax(0.0, std::fmin(100.0, t.orbitSplit)) : 0;
    s.orbit.hand = std::isfinite(t.orbitHand) ? std::fmax(-1.0, std::fmin(1.0, t.orbitHand)) : 1;
    s.orbit.amount = std::isfinite(t.orbitAmount) ? std::fmax(0.0, std::fmin(3.0, t.orbitAmount)) : 0;
    s.orbit.glide = orbitGlide(rate_);
    s.snap = (custom || crush) && t.planeSnap > 0 ? 2 / std::pow(2.0, t.planeSnap) : 0;
    s.sx = t.planeScaleX; s.sy = t.planeScaleY; s.shear = t.planeShear;
    s.turn = turn; s.tc = std::cos(turn); s.ts = std::sin(turn);
  }

  // Leaves its answer in `x`, `y`, where the oversampler reads it. Applies
  // `cur_`, the shape `step` was given.
  /* Since 30 Nov the bend is bend.h's, which at Soft nought is this
     function's old arithmetic line for line. (The kaleidoscope was here, cut
     on 7 Nov: the page's planeOp says why.) */
  void op(double x, double y) {
    bendPoint(cur_->bend(), x, y);
    this->x = x; this->y = y;
  }

  // The page's oversampler, bend.h's since 30 Nov, running this plane's `op`.
  using Oversampler = BendOversampler;

  /* P9, the reverb, as the page's (reverbStep says why): a channel each, no
     cross-feed, a pre-delay, four all-passes, eight lines through a
     Householder matrix with a one-pole each, Y's taps turned by the spread. */
  static constexpr int kReverbLines = 8, kReverbDiffusers = 4;
  static constexpr double kReverbLineMs[kReverbLines] = { 31.3, 37.9, 41.7, 47.3, 53.1, 59.9, 67.1, 73.7 };
  static constexpr double kReverbDiffuseMs[kReverbDiffusers] = { 4.7, 3.6, 12.7, 9.3 };
  static constexpr double kReverbDiffuseG = 0.6, kReverbT60Low = 0.3, kReverbT60Span = 30;
  static constexpr double kReverbToneLow = 500, kReverbToneSpan = 40;
  static constexpr int kReverbRowA[kReverbLines] = { 1, -1, 1, -1, 1, -1, 1, -1 };
  static constexpr int kReverbRowB[kReverbLines] = { 1, 1, -1, -1, 1, 1, -1, -1 };
  struct ReverbChannel {
    std::vector<double> pre;
    int pw = 0;
    std::array<std::vector<double>, kReverbDiffusers> ap;
    std::array<int, kReverbDiffusers> apw {};
    std::array<std::vector<double>, kReverbLines> lines;
    std::array<int, kReverbLines> lw {};
    std::array<double, kReverbLines> damp {}, outs {}, back {};
  };

  struct TimeFx {
    ReverbChannel rvx, rvy;
    std::vector<float> dl, dr, cl, cr;
    int dw = 0, cw = 0;
    double dNow = -1;
    std::array<double, 4 * kPhaserStages> ps {};  // the phaser's all-pass states, left then right
    double pl = 0, pr = 0;                        // and what each channel's chain last gave, fed back
    double tl = 0, tr = 0, hl = 0, hr = 0, wph = 0;  // F5c: the tone's and cut's memories, the wow's phase
    int ran = 0, was = 0;  // the modules that ran this block and the last, by timeOwn's bits
    // The EQ's: each band's two states a channel (transposed direct form II), and the bands it last ran.
    std::array<std::array<double, 2>, 5> eqL {}, eqR {};
    int eqWas = 0;
    SpaceLine spl;  // Space's right channel's history (30 Nov)
    // The Delay's shift and Phosphor fade, and the Chorus's Drift with the mode it last ran in (1 Dec, drift.h).
    RepeatShift rs;
    PhosphorFade pf;
    DriftState drift;
    bool chDrift = false;
  };

  /* A module switched on starts from silence (11 Nov), as the page's
     timeFresh: a module that ran in neither this block nor the last has its
     lines and memories emptied before it runs. The page says why, and what
     was rejected. Filled in place, so nothing is allocated here: the delay's
     two lines are the most of it, about 0.7 MB at 48 kHz, once a switch-on. */
  static void timeFresh(TimeFx& fx, int bit) {
    if (bit == 32) { fx.spl.clear(); return; }
    if (bit == 16) { for (auto& st : fx.eqL) st.fill(0); for (auto& st : fx.eqR) st.fill(0); fx.eqWas = 0; return; }
    if (bit == 1) { fx.ps.fill(0); fx.pl = 0; fx.pr = 0; }
    else if (bit == 2) { std::fill(fx.cl.begin(), fx.cl.end(), 0.0f); std::fill(fx.cr.begin(), fx.cr.end(), 0.0f); fx.drift.clear(); }
    else if (bit == 4) {
      std::fill(fx.dl.begin(), fx.dl.end(), 0.0f); std::fill(fx.dr.begin(), fx.dr.end(), 0.0f);
      fx.dNow = -1; fx.tl = 0; fx.tr = 0; fx.hl = 0; fx.hr = 0; fx.wph = 0;
      fx.rs.clear(); fx.pf = PhosphorFade();
    } else {
      for (auto* c : { &fx.rvx, &fx.rvy }) {
        std::fill(c->pre.begin(), c->pre.end(), 0.0);
        for (auto& buf : c->ap) std::fill(buf.begin(), buf.end(), 0.0);
        for (auto& line : c->lines) std::fill(line.begin(), line.end(), 0.0);
        c->damp.fill(0);
      }
    }
  }
  static void timeRuns(TimeFx& fx, int bit) {
    if (fx.ran & bit) return;
    if (!(fx.was & bit)) timeFresh(fx, bit);
    fx.ran |= bit;
  }

  static double readLine(const std::vector<float>& buf, int w, double d, int size) {
    double at = w - d;
    while (at < 0) at += size;
    const double i = std::floor(at), f = at - i;
    const int k = static_cast<int>(i), j = k + 1 == size ? 0 : k + 1;
    const double a = buf[static_cast<std::size_t>(k)], b = buf[static_cast<std::size_t>(j)];
    return a + (b - a) * f;
  }

  // One channel a sample, as the page's reverbChannel.
  void reverbChannel(ReverbChannel& c, const Time& T, double v) const {
    c.pre[static_cast<std::size_t>(c.pw)] = v;
    int read = c.pw - T.revPre;
    if (read < 0) read += reverbPreMax_;
    double u = c.pre[static_cast<std::size_t>(read)];
    c.pw = c.pw + 1 == reverbPreMax_ ? 0 : c.pw + 1;
    for (int k = 0; k < kReverbDiffusers; k++) {
      auto& buf = c.ap[static_cast<std::size_t>(k)];
      const int w = c.apw[static_cast<std::size_t>(k)];
      const double d = buf[static_cast<std::size_t>(w)];
      double y = -kReverbDiffuseG * u + d;
      if (std::fabs(y) < 1e-30) y = 0;
      buf[static_cast<std::size_t>(w)] = u + kReverbDiffuseG * y;
      c.apw[static_cast<std::size_t>(k)] = w + 1 == static_cast<int>(buf.size()) ? 0 : w + 1;
      u = y;
    }
    double sum = 0;
    for (std::size_t i = 0; i < kReverbLines; i++) {
      double o = c.lines[i][static_cast<std::size_t>(c.lw[i])];
      if (T.revDampA > 0) {
        double d = c.damp[i] + T.revDampA * (o - c.damp[i]);
        if (std::fabs(d) < 1e-30) d = 0;
        c.damp[i] = d; o = d;
      }
      c.outs[i] = o;  // after the tone, as the page's
      o *= T.revG[i];
      c.back[i] = o;
      sum += o;
    }
    const double s = sum * 2 / kReverbLines, inj = u * T.revIn;
    for (std::size_t i = 0; i < kReverbLines; i++) {
      const int w = c.lw[i];
      double next = c.back[i] - s + inj;
      if (std::fabs(next) < 1e-30) next = 0;
      c.lines[i][static_cast<std::size_t>(w)] = next;
      c.lw[i] = w + 1 == static_cast<int>(c.lines[i].size()) ? 0 : w + 1;
    }
  }

  // One band of the EQ, a channel, in transposed direct form II.
  static double eqBiquad(const std::array<double, 5>& c, std::array<double, 2>& z, double v) {
    const double out = c[0] * v + z[0];
    double z0 = c[1] * v - c[3] * out + z[1], z1 = c[2] * v - c[4] * out;
    if (std::fabs(z0) < 1e-30) z0 = 0;
    if (std::fabs(z1) < 1e-30) z1 = 0;
    z[0] = z0; z[1] = z1;
    return out;
  }

  void timeStep(TimeFx& fx, const Time& T, double x, double y) {
    const PlaneTimeTone& t = *T.t;
    /* The EQ (17 Nov) first, straight after the plane and before the three
       the setup orders, so the chorus and the delay repeat the equalised
       pair; its place is fixed, as the Plane's and the Reverb's are. The
       same three bands on both channels, so a line stays a line: an EQ alike
       on X and Y changes the figure's size along its length with frequency
       and never opens it. A band at nought is skipped, so an EQ switched off
       is not in the sum at all; a band coming back in starts from silence,
       as a module switched on does. */
    if (T.eqBands != 0) {
      timeRuns(fx, 16);
      if (const int fresh = T.eqBands & ~fx.eqWas) {
        for (std::size_t k = 0; k < 5; k++)
          if (fresh & (1 << k)) { fx.eqL[k].fill(0); fx.eqR[k].fill(0); }
      }
      fx.eqWas = T.eqBands;
      // The three bands in the order they always ran, then the two cuts (23 Nov), so the three alone are the old sum to the bit.
      for (std::size_t k = 0; k < 5; k++) {
        if (!(T.eqBands & (1 << k))) continue;
        x = eqBiquad(T.eqC[k], fx.eqL[k], x);
        y = eqBiquad(T.eqC[k], fx.eqR[k], y);
      }
    }
    /* In the setup's order (F5b): by default the phaser first, so the chorus and
       the echoes are of the phased pair. Each stage's arithmetic is as it was,
       so the default order is the old sum to the bit. */
    const char* order = kFxOrders[t.fxOrder >= 0 && t.fxOrder < kFxOrderCount ? t.fxOrder : 0];
    for (int k = 0; k < 3; k++) {
      const char stage = order[k];
      if (stage == 'p') {
        if (T.phOn) {
          timeRuns(fx, 1);
          const double fb = std::fmax(0.0, std::fmin(kPhaserFeedbackMax, t.phaserFeedback));
          const double wl = allpassChain(fx.ps, 0, T.aL, x + fb * fx.pl);
          const double wr = allpassChain(fx.ps, 2 * kPhaserStages, T.aR, y + fb * fx.pr);
          fx.pl = wl; fx.pr = wr;
          const double m = T.ph;
          x = x * (1 - m / 2) + wl * m / 2; y = y * (1 - m / 2) + wr * m / 2;
        }
      } else if (stage == 'c') {
        if (t.chorusMix > 0) {
          timeRuns(fx, 2);
          /* The mode changed while the module runs (1 Dec): the one coming in
             starts from silence, as a module switched on does, rather than
             from what its lines held when it was last chosen. */
          if (t.chorusDrift != fx.chDrift) {
            fx.chDrift = t.chorusDrift;
            if (fx.chDrift) fx.drift.clear();
            else { std::fill(fx.cl.begin(), fx.cl.end(), 0.0f); std::fill(fx.cr.begin(), fx.cr.end(), 0.0f); }
          }
          if (fx.chDrift) { driftStep(t.drift(), fx.drift, rate_, x, y); continue; }
          const double base = t.chorusMs * rate_ / 1000, depth = t.chorusDepthMs * rate_ / 1000;
          const double lim = chorusMax_ - 3;
          const double wl = readLine(fx.cl, fx.cw, std::fmax(1.0, std::fmin(lim, base + depth * T.sin)), chorusMax_);
          const double wr = readLine(fx.cr, fx.cw, std::fmax(1.0, std::fmin(lim, base + depth * T.cos)), chorusMax_);
          const double fb = std::fmax(0.0, std::fmin(0.9, t.chorusFeedback));
          fx.cl[static_cast<std::size_t>(fx.cw)] = static_cast<float>(x + fb * wl);
          fx.cr[static_cast<std::size_t>(fx.cw)] = static_cast<float>(y + fb * wr);
          fx.cw = fx.cw + 1 == chorusMax_ ? 0 : fx.cw + 1;
          const double m = t.chorusMix;
          x = x * (1 - m / 2) + wl * m / 2; y = y * (1 - m / 2) + wr * m / 2;
        }
      } else {
        if (T.delayOn) {
          timeRuns(fx, 4);
          const double want = std::fmax(1.0, std::fmin(static_cast<double>(delayMax_ - 3), T.echoMs * rate_ / 1000));
          fx.dNow = fx.dNow < 0 ? want : fx.dNow + (want - fx.dNow) * delayGlide_;
          // Wow: half a hertz, two milliseconds either side at the most, as the page's.
          double at = fx.dNow;
          if (t.delayWow > 0) {
            fx.wph += kTwoPi * 0.5 / rate_;
            if (fx.wph >= kTwoPi) fx.wph -= kTwoPi;
            at = std::fmax(1.0, std::fmin(static_cast<double>(delayMax_ - 3),
                                          at + std::fmin(1.0, t.delayWow) * (0.002 * rate_) * std::sin(fx.wph)));
          }
          double echoL = readLine(fx.dl, fx.dw, at, delayMax_);
          double echoR = readLine(fx.dr, fx.dw, at, delayMax_);
          // Tone and low cut in the loop, skipped open and off, as the page's.
          if (T.toneA > 0) { fx.tl += T.toneA * (echoL - fx.tl); fx.tr += T.toneA * (echoR - fx.tr); echoL = fx.tl; echoR = fx.tr; }
          if (T.cutA > 0) { fx.hl += T.cutA * (echoL - fx.hl); fx.hr += T.cutA * (echoR - fx.hr); echoL -= fx.hl; echoR -= fx.hr; }
          /* Shift each repeat (1 Dec), before it is heard and fed back; not run
             at all at nought and faded out, so the old Delay is the same to the bit. */
          fx.rs.step(t.delayShiftHz, rate_, switchStep_, echoL, echoR);
          double fb = std::fmax(0.0, std::fmin(0.9, t.delayFeedback));
          // Phosphor (1 Dec): a loud repeat's feedback cut back hard, a faint one's barely; Even is the Feedback as it was.
          if (t.delayPhosphor) fb = fx.pf.feedback(fb, echoL, echoR, rate_);
          else fx.pf.env = 0;
          const auto w = static_cast<std::size_t>(fx.dw);
          if (t.delayPingPong) { fx.dl[w] = static_cast<float>(x + fb * echoR); fx.dr[w] = static_cast<float>(y + fb * echoL); }
          else { fx.dl[w] = static_cast<float>(x + fb * echoL); fx.dr[w] = static_cast<float>(y + fb * echoR); }
          fx.dw = fx.dw + 1 == delayMax_ ? 0 : fx.dw + 1;
          // Width on what is heard and drawn only; one skipped, as the page's.
          const double wide = std::fmax(0.0, std::fmin(2.0, t.delayWidth));
          if (wide != 1) {
            const double mid = (echoL + echoR) / 2, side = (echoL - echoR) / 2 * wide;
            echoL = mid + side; echoR = mid - side;
          }
          x += T.echo * echoL; y += T.echo * echoR;
        }
      }
    }
    // The reverb last, after the three in their order, as the page's.
    if (T.revOn) {
      timeRuns(fx, 8);
      reverbChannel(fx.rvx, T, x);
      reverbChannel(fx.rvy, T, y);
      double wx = 0, wy = 0;
      for (std::size_t i = 0; i < kReverbLines; i++) {
        wx += kReverbRowA[i] * fx.rvx.outs[i];
        wy += (T.revC * kReverbRowA[i] + T.revS * kReverbRowB[i]) * fx.rvy.outs[i];
      }
      const double out = T.rev / std::sqrt(static_cast<double>(kReverbLines));
      x = x + out * wx; y = y + out * wy;
    }
    this->x = x; this->y = y;
  }

  double rate_;
  int reverbPreMax_;
  std::array<int, kReverbLines> reverbLen_ {};
  std::array<int, kReverbDiffusers> reverbDiffuseLen_ {};
  bool reverbRouted_ = false;
  int delayMax_, chorusMax_;
  double delayGlide_, phaserTop_;
  bool phaserRouted_ = false;  // a routing on the phaser's amount runs it at nought, as the echo's does
  bool spaceRouted_ = false;   // and one on Space's Turn runs Space at rest
  std::vector<double> taps2_, taps4_;
  int factor_ = 0;
  std::array<Oversampler, 2> os_;
  std::array<double, 2> nlIn_ {};  // each pair's share of the non-linear stage, the page's fx.nlIn
  std::array<int, 2> nlWait_ {};   // and its samples still to prime, plus one, the page's fx.nlWait
  double switchStep_ = 1;
  int switchPrime_ = 0;
  std::array<TimeFx, 2> fx_;
  bool driftOn_ = false, shiftOn_ = false, phosphorOn_ = false;
  bool linearOn_ = false, nonlinearOn_ = false, timeOn_ = false, ownB_ = false, turnRoutedB_ = false, spinOn_ = false;
  // Spin on each pair here (1 Dec): its instance, its fade in and priming, and the note it follows.
  std::array<SpinState, 2> spin_ {};
  std::array<double, 2> spIn_ {};
  std::array<int, 2> spWait_ {};
  std::array<double, 2> noteHz_ { 220, 220 };
  // Orbit on each pair here (1 Dec): its instance and its fade.
  bool orbitOn_ = false;
  std::array<OrbitState, 2> orbit_ {};
  std::array<double, 2> obIn_ {};
  bool shapeOwnB_ = false;  // B's own plane in force (planeOwn)
  int timeOwnB_ = 0;        // B's own time modules in force (timeOwn's bits)
  double turnB_ = 0;
  Shape shapeA_, shapeB_;
  const Shape* cur_ = &shapeA_;
  Time timeA_, timeB_;
};

}  // namespace scope
