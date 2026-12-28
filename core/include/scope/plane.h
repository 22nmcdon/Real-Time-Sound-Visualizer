// The rack (until the free rack's R1, 1 Dec, the plane), ported from inside `makeGeneratorCore` in web/scope.html:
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
#include <atomic>
#include <cmath>
#include <memory>
#include <vector>

#include "scope/bend.h"
#include "scope/drift.h"
#include "scope/rotary.h"
#include "scope/space.h"
#include "scope/orbit.h"
#include "scope/rack_places.h"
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
  /* Orbit (1 Dec, orbit.h): its two knobs, Ring (nought off) and Colour,
     each nought to one; orbitFrom makes the rest of them. And its Mallet
     (2 Dec), nought to one, nought none. */
  double orbitRing = 0, orbitColour = 0.5, orbitMallet = 0;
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
  /* The Rotary (8 Dec, rotary.h): its Mix, Speed (nought chorale to one
     tremolo) and Width as shares, and the brake. At a Mix of nought, still, it
     is not run at all. */
  double rotaryMix = 0, rotarySpeed = 0, rotaryWidth = 0.75;
  bool rotaryBrake = false;
  RotarySettings rotary() const { return { rotaryMix, rotarySpeed, rotaryWidth, rotaryBrake }; }
};

/* The orders the phaser (p), the chorus (c) and the delay (d) could run in
   before the free rack: the first is the order they always had. Since R1 the
   engine runs the setup's `rack` instead, and since R3 the face moves any
   module anywhere through it. This table is kept only for what still names
   the six: setup.h's version-17 pass, which writes an older code's
   `fxOrder` into `rack`; the recorded runs' old order call (Generator's
   setFxOrder); and a hand on the old menu in a plugin project saved before
   R3 (restore.h's rackReorder). */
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
  double rotaryMix = 0, rotarySpeed = 0;  // the Rotary's Mix (half its travel a unit) and Speed (its whole travel a unit)
};

/* What routings reach the rack this block (the generator works it out from
   its routes): each runs its module where its own setting would not - a
   routing on the echo's level keeps the line running at a Mix of nought. */
struct RackRouted {
  bool twist = false, echo = false, turn = false, phaser = false, reverb = false, space = false, rotary = false;
  /* And since R4 each slot's first param - a further delay's level, phaser's
     amount, reverb's mix or Space's Turn - which runs its module at rest as
     the named ones run the first-made's. The named ones stand for the types'
     own slots, which this is not read for. */
  std::array<bool, kRackSlots> slot0 {};
  // And (R5) a further Plane's twist, its slot's second param, which runs its bend as the first's `twist` does.
  std::array<bool, kRackSlots> slotTwist {};
};

/* The rack (free-rack R1, 1 Dec; web/docs/free-rack.md): the modules as
   stages, each the arithmetic of its branch of the old `Plane::step` moved
   as it was, with its own state for each pair it runs on and its own fresh
   start, run in the rack's order. The order of the floating-point
   operations along a pair is the order of the list, so today's seven in
   today's order are the old sum to the bit (core/tests/pieces/rack.py, and
   the before-and-after render proof). One rack for three pairs: layer A's
   picture, layer B's, and (as a second Rack, the generator's planeH_) the
   heard pairs. Layer B can have a module of its own (the upper hand's own,
   by place: 1 << place), and then its pair goes through B's own state for it.

   Two decisions that differ from the page, neither audible (from the old
   Plane, and still true):

   - The page makes a pair's delay lines the first time they are wanted, two
     seconds of them, and keeps them. Here they are made with the rack, since
     allocating on the audio thread is how a plugin glitches. A line made early
     holds noughts until it is first written, which is what a line made late
     starts with, so nothing it plays differs.
   - The page makes new oversamplers when the factor changes, and the change
     empties their histories. Here they are emptied in place, at the largest
     size, for the same reason.

   The delay lines are Float32Arrays in the page, so they are `float` here: a
   line of doubles would play back values the page never stored. */
class Rack {
 public:
  // A pair a layer: since P4 the heard pair is the layers' pictures summed.
  enum Pair { A = 0, B = 1 };
  // The banks warmed for one instrument's racks (the store, below): public, so an instrument can hold them.
  struct Stores;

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
  /* And a hand's state of the time modules: the page's `timeOf`. Each
     stage's own part is marked; they share a struct because a hand with any
     module of its own runs every time stage from it (`step`), the shared
     ones copied from A's (`timeShare`), as the old Plane did. */
  struct Time {
    const PlaneTimeTone* t = nullptr;
    bool on = false;
    // The delay's: on, its level and time, the repeats' one-poles (nought skipped), the tone last worked out.
    bool delayOn = false;
    double echo = 0, echoMs = 375, toneA = 0, cutA = 0, toneAt = NAN;
    // The chorus's: on (a Mix away from nought), and its sweep.
    bool chOn = false;
    double phase = 0, sin = 0, cos = 1;
    // The phaser's: on, its amount, sweep, and each channel's coefficient.
    bool phOn = false;
    double ph = 0, phPhase = 0, aL = 0, aR = 0;
    // P9, the reverb's: on, its mix this sample, the size and tone last worked
    // out, each line's gain, the input's scale, the tone's one-pole, the
    // pre-delay in samples and Y's taps turned by the spread.
    bool revOn = false;
    double rev = 0, revSizeAt = NAN, revToneAt = NAN;
    std::array<double, 8> revG {};
    double revIn = 0, revDampA = 0, revC = 1, revS = 0;
    int revPre = 0;
    /* The EQ's (17 Nov): which bands are in (1 the low shelf, 2 the mid, 4 the
       high shelf, and since 23 Nov 8 the low cut and 16 the high cut; a band
       at nought dB, or a cut at its end, is left out, so it is exact), and
       each band's coefficients, b0 b1 b2 a1 a2 over a0, worked out only when
       what they are made from moves. */
    int eqBands = 0;
    std::array<std::array<double, 5>, 5> eqC {};
    std::array<std::array<double, 2>, 5> eqAt { { { NAN, NAN }, { NAN, NAN }, { NAN, NAN }, { NAN, NAN }, { NAN, NAN } } };
    double eqWidthAt = NAN;
    /* Space's (30 Nov): asked this block (a setting away from rest, or a
       routing on its Turn), its instance's state, and whether it runs this
       sample - asked, or still gliding back to rest. */
    bool spAsked = false, spLive = false;
    SpaceState sp;
    /* The Rotary's (8 Dec): asked this block (a Mix, or a routing on it), its
       instance's rotors and where they are read, and whether it runs this
       sample - asked, or its Mix still gliding to nought. */
    bool roAsked = false, roLive = false;
    RotaryState ro;
  };

  explicit Rack(double rate)
      : rate_(rate), reverbPreMax_(static_cast<int>(std::ceil(0.1 * rate)) + 4),
        delayMax_(static_cast<int>(std::ceil(2 * rate)) + 4),
        chorusMax_(static_cast<int>(std::ceil(0.05 * rate)) + 4),
        delayGlide_(1 - std::exp(-1 / std::fmax(1.0, 50 * rate / 1000))), phaserTop_(0.45 * rate),
        taps2_(lowpassTaps(2)), taps4_(lowpassTaps(4)), rotaryConst_(rotaryConst(rate)) {
    orbitMalletShape(malletAtRate_, rate);
    for (auto& T : timeA_) spaceMake(T.sp, rate);
    for (auto& T : timeB_) spaceMake(T.sp, rate);
    for (int i = 0; i < kReverbLines; i++) reverbLen_[i] = reverbLineLen(i, rate);
    for (int k = 0; k < kReverbDiffusers; k++) reverbDiffuseLen_[k] = reverbDiffuseLen(k, rate);
    kindAt_.fill(-1);
    /* The types' own banks, each layer's lines, made here and not on the
       audio thread, as they always were; every further module's comes from
       the store warmed off it (warm, below). */
    space_.adopt(makeSpaceBank(rate)); eq_.adopt(makeEqBank(rate)); phaser_.adopt(makePhaserBank(rate));
    chorus_.adopt(makeChorusBank(rate)); delay_.adopt(makeDelayBank(rate)); reverb_.adopt(makeReverbBank(rate));
    rotary_.adopt(makeRotaryBank(rate));
    // Today's seven; the Rotary is not a new sound's (rack_places.h's kRackToday).
    std::array<Entry, kRackToday> today {};
    for (int p = 0; p < kRackToday; p++) today[static_cast<std::size_t>(p)] = { p, p, 1 };
    setOrder(today.data(), kRackToday);
  }

  /* A module's place in the rack's order (R4): its slot, its type and its
     number, which together say which instance it is - so a module whose
     slot changes (the first-made deleted, the next taking its type's place)
     keeps its lines, its sweep and its glides, and one new to the rack
     starts from silence. */
  struct Entry { int slot = 0, kind = 0, number = 1; };

  /* The rack's order, by slot: each slot at most once, set between blocks
     (restore.h reads it from the setup's `rack`). A slot left out is not in
     the chain at all - not stepped, not ticked, not costed, its routings
     reaching nothing. A type's own slot holds only that type, and a slot
     after them any type, up to four Planes in all (R5: one in R4) - each
     further Plane's state its unit's (setUnits). Fixed arrays, so a new order allocates nothing: a module
     new to the rack takes a bank this rack holds spare, or one the store has
     warmed (warm), and with neither it waits, playing nothing, until one is
     warmed (wanting) - never made here. */
  void setOrder(const Entry* entries, int n) {
    const std::array<int, kRackSlots> oldKind = kindAt_, oldNumber = numberAt_;
    const auto oldSpace = spaceAt_; const auto oldEq = eqAt_; const auto oldPhaser = phaserAt_;
    const auto oldChorus = chorusAt_; const auto oldDelay = delayAt_; const auto oldReverb = reverbAt_; const auto oldRotary = rotaryAt_;
    scratchA_ = timeA_; scratchB_ = timeB_;
    scratchUnits_ = units_;
    std::array<bool, kRackSlots> kept {};
    count_ = 0;
    int planes = 0;
    in_.fill(false); kindAt_.fill(-1); numberAt_.fill(0);
    spaceAt_.fill(nullptr); eqAt_.fill(nullptr); phaserAt_.fill(nullptr); chorusAt_.fill(nullptr);
    delayAt_.fill(nullptr); reverbAt_.fill(nullptr); rotaryAt_.fill(nullptr);
    for (int k = 0; k < n && count_ < kRackCap; k++) {
      const int s = entries[k].slot, kind = entries[k].kind, number = entries[k].number;
      if (s < 0 || s >= kRackSlots || kind < 0 || kind >= kRackPlaces || in_[static_cast<std::size_t>(s)]) continue;
      if (s < kRackPlaces && s != kind) continue;
      // Up to four Planes (R5): the first-made in the Plane's place, the rest in slots after the seven.
      if (kind == kRackPlane && planes == kRackPlanes) continue;
      if (kind == kRackPlane) planes++;
      const auto at = static_cast<std::size_t>(s);
      in_[at] = true;
      order_[static_cast<std::size_t>(count_++)] = s;
      kindAt_[at] = kind; numberAt_[at] = number;
      int from = -1;
      for (int o = 0; o < kRackSlots; o++)
        if (oldKind[static_cast<std::size_t>(o)] == kind && oldNumber[static_cast<std::size_t>(o)] == number && !kept[static_cast<std::size_t>(o)]) { from = o; break; }
      if (from >= 0) {
        const auto f = static_cast<std::size_t>(from);
        kept[f] = true;
        spaceAt_[at] = oldSpace[f]; eqAt_[at] = oldEq[f]; phaserAt_[at] = oldPhaser[f];
        chorusAt_[at] = oldChorus[f]; delayAt_[at] = oldDelay[f]; reverbAt_[at] = oldReverb[f]; rotaryAt_[at] = oldRotary[f];
        timeA_[at] = scratchA_[f]; timeB_[at] = scratchB_[f];
      } else {
        timeA_[at] = Time {}; spaceMake(timeA_[at].sp, rate_);
        timeB_[at] = Time {}; spaceMake(timeB_[at].sp, rate_);
      }
    }
    // The banks of modules gone from the rack go spare, to start from silence when next taken.
    for (std::size_t o = 0; o < static_cast<std::size_t>(kRackSlots); o++) {
      if (kept[o]) continue;
      space_.release(oldSpace[o]); eq_.release(oldEq[o]); phaser_.release(oldPhaser[o]);
      chorus_.release(oldChorus[o]); delay_.release(oldDelay[o]); reverb_.release(oldReverb[o]); rotary_.release(oldRotary[o]);
    }
    setUnits();
    wanting_.fill(0);
    for (int k = 0; k < count_; k++) {
      const auto at = static_cast<std::size_t>(order_[static_cast<std::size_t>(k)]);
      switch (kindAt_[at]) {
        case kRackSpace: if (!spaceAt_[at] && !(spaceAt_[at] = space_.take(rate_, stores_ ? &stores_->space : nullptr))) wanting_[kRackSpace]++; break;
        case kRackEq: if (!eqAt_[at] && !(eqAt_[at] = eq_.take(rate_, stores_ ? &stores_->eq : nullptr))) wanting_[kRackEq]++; break;
        case kRackPhaser: if (!phaserAt_[at] && !(phaserAt_[at] = phaser_.take(rate_, stores_ ? &stores_->phaser : nullptr))) wanting_[kRackPhaser]++; break;
        case kRackChorus: if (!chorusAt_[at] && !(chorusAt_[at] = chorus_.take(rate_, stores_ ? &stores_->chorus : nullptr))) wanting_[kRackChorus]++; break;
        case kRackDelay: if (!delayAt_[at] && !(delayAt_[at] = delay_.take(rate_, stores_ ? &stores_->delay : nullptr))) wanting_[kRackDelay]++; break;
        case kRackReverb: if (!reverbAt_[at] && !(reverbAt_[at] = reverb_.take(rate_, stores_ ? &stores_->reverb : nullptr))) wanting_[kRackReverb]++; break;
        case kRackRotary: if (!rotaryAt_[at] && !(rotaryAt_[at] = rotary_.take(rate_, stores_ ? &stores_->rotary : nullptr))) wanting_[kRackRotary]++; break;
        default: break;
      }
    }
  }
  /* The Planes' units for the order just set (R5): the first-made's unit 0,
     the further ones 1 to 3 in the rack's order, each taking the state its
     Plane had by its number, wherever that was - so the first-made deleted,
     the next keeps its rings and oversampler in the first's place - and one
     new to the rack starting from silence. A unit no Plane stands in is
     emptied. Plain copies: nothing allocated. */
  void setUnits() {
    unitCount_ = 0;
    unitAt_.fill(0);
    int next = 1;
    std::array<int, kRackPlanes> slotOf {}, numberOf {};
    slotOf.fill(-1);
    for (int k = 0; k < count_; k++) {
      const int s = order_[static_cast<std::size_t>(k)];
      if (kindAt_[static_cast<std::size_t>(s)] != kRackPlane) continue;
      const int u = s == kRackPlane ? 0 : next++;
      if (u >= kRackPlanes) continue;
      slotOf[static_cast<std::size_t>(u)] = s;
      numberOf[static_cast<std::size_t>(u)] = numberAt_[static_cast<std::size_t>(s)];
      unitAt_[static_cast<std::size_t>(s)] = u;
      unitOrder_[static_cast<std::size_t>(unitCount_++)] = u;
    }
    std::array<bool, kRackPlanes> taken {};
    for (int u = 0; u < kRackPlanes; u++) {
      auto& unit = units_[static_cast<std::size_t>(u)];
      int from = -1;
      if (slotOf[static_cast<std::size_t>(u)] >= 0)
        for (int o = 0; o < kRackPlanes; o++)
          if (!taken[static_cast<std::size_t>(o)] && scratchUnits_[static_cast<std::size_t>(o)].slot >= 0
              && scratchUnits_[static_cast<std::size_t>(o)].number == numberOf[static_cast<std::size_t>(u)]) { from = o; break; }
      unitFrom_[static_cast<std::size_t>(u)] = from;
      if (from >= 0) {
        taken[static_cast<std::size_t>(from)] = true;
        if (from != u) unit = scratchUnits_[static_cast<std::size_t>(from)];
      } else if (u == 0 && slotOf[0] < 0) {
        // No Plane: the first's unit keeps its shape, which the generator still reads, and stands empty.
      } else {
        unit = PlaneUnit {};
        if (factor_ > 0) for (auto& os : unit.os) os.reset(factor_, factor_ == 4 ? taps4_ : taps2_);
      }
      unit.slot = slotOf[static_cast<std::size_t>(u)];
      unit.number = numberOf[static_cast<std::size_t>(u)];
    }
  }
  // The same by place, one of each type and each the first made: R1's order, which the recorded runs and the pieces still give.
  void setOrder(const int* places, int n) {
    std::array<Entry, kRackCap> entries {};
    int m = 0;
    for (int k = 0; k < n && m < kRackCap; k++)
      if (places[k] >= 0 && places[k] < kRackPlaces) entries[static_cast<std::size_t>(m++)] = { places[k], places[k], 1 };
    setOrder(entries.data(), m);
  }
  // Whether a type's own slot is in the rack: its first-made instance.
  bool has(int place) const { return in_[static_cast<std::size_t>(place)]; }
  int count() const { return count_; }
  // The k-th in the order: its slot, and the type and number of what stands there.
  int at(int k) const { return order_[static_cast<std::size_t>(k)]; }
  int kindOf(int slot) const { return slot >= 0 && slot < kRackSlots ? kindAt_[static_cast<std::size_t>(slot)] : -1; }
  int numberOf(int slot) const { return slot >= 0 && slot < kRackSlots ? numberAt_[static_cast<std::size_t>(slot)] : 0; }
  /* How many modules of a type wait for a bank the store has not got: each
     plays nothing until one is warmed and the order set again. Asked by
     whoever warms (the instrument's owner), never answered here. */
  int wanting(int kind) const { return kind >= 0 && kind < kRackPlaces ? wanting_[static_cast<std::size_t>(kind)] : 0; }
  /* The tones of the modules after the types' own slots (R4): two arrays of
     kRackSlots, A's and B's, which the generator keeps and both its racks
     read; a slot's is read only while a module stands there. */
  void setExtraTones(const PlaneLayerTone* a, const PlaneLayerTone* b) { extraA_ = a; extraB_ = b; }

  // What the rack does this block; true if it does anything. `b` is layer
  // B's tone when it has anything of its own in force (the page's `withB`),
  // `own` which of its modules are its own, by place (1 << place: the Plane
  // 1, Space 2, the EQ 4, the phaser 8, the chorus 16, the delay 32, the
  // reverb 64; since R4 each further module by its slot's bit too), with
  // `turnB` its turn in radians.
  bool setup(const PlaneTone& t, const RackRouted& routed, const PlaneLayerTone* b = nullptr, double turnB = 0,
             int own = (1 << kRackSlots) - 1, bool polyA = false, bool polyB = false) {
    if (blocks_ < 2) blocks_++;  // whether anything can have played before this block (delayStep)
    phaserRouted_ = routed.phaser;
    reverbRouted_ = routed.reverb;
    spaceRouted_ = routed.space;
    const int want = t.planeOS == 4 ? 4 : t.planeOS == 1 ? 1 : 2;
    if (want != factor_) {
      factor_ = want;
      for (auto& u : units_) for (auto& os : u.os) os.reset(want, want == 4 ? taps4_ : taps2_);
    }
    PlaneUnit& u0 = units_[0];
    shapeSet(u0.A, t, routed.twist, 0, polyA);
    u0.ownB = b != nullptr && (own & (1 << kRackPlane));
    // B's own time modules: its bits but the Planes' (a further Plane's own is its unit's, below).
    int planeBits = 1 << kRackPlane;
    for (int k = 1; k < unitCount_; k++) planeBits |= 1 << units_[static_cast<std::size_t>(unitOrder_[static_cast<std::size_t>(k)])].slot;
    timeOwnB_ = b != nullptr ? own & ~planeBits & ((1 << kRackSlots) - 1) : 0;
    if (u0.ownB) shapeSet(u0.B, *b, routed.twist, turnB, polyB);
    turnRoutedB_ = routed.turn;  // read only where B has its own
    turnB_ = turnB;
    const bool plane = has(kRackPlane);
    linearOn_ = plane && (u0.A.linear || (u0.ownB && (u0.B.linear || u0.B.turn != 0 || turnRoutedB_)));
    // Or a pair's stage still fading out, which has to be stepped to get there.
    nonlinearOn_ = plane && (u0.A.nonlinear || (u0.ownB && u0.B.nonlinear) || u0.nlIn[0] > 0 || u0.nlIn[1] > 0);
    // Spin on the pair, or still fading out of it (1 Dec).
    spinOn_ = plane && (u0.A.spinSum || (u0.ownB && u0.B.spinSum) || u0.spIn[0] > 0 || u0.spIn[1] > 0);
    orbitOn_ = plane && (u0.A.orbitSum || (u0.ownB && u0.B.orbitSum) || u0.obIn[0] > 0 || u0.obIn[1] > 0);
    /* The further Planes (R5), each from its slot's tone, its own twist routed
       by its slot's second param; no matrix and no turn, which were the
       first's by history. What runs on the pairs is costed apiece. */
    bool extraPlanes = false;
    extraPlaneBend_ = extraPlaneSpin_ = extraPlaneOrbit_ = 0;
    ownB_ = u0.ownB || timeOwnB_ != 0;
    for (int k = 0; k < unitCount_; k++) {
      PlaneUnit& u = units_[static_cast<std::size_t>(unitOrder_[static_cast<std::size_t>(k)])];
      if (&u == &u0) continue;
      const auto at = static_cast<std::size_t>(u.slot);
      shapeSet(u.A, extraShapeTone(extraA_, u.slot), routed.slotTwist[at], 0, polyA, false);
      u.ownB = b != nullptr && (own & (1 << u.slot));
      if (u.ownB) shapeSet(u.B, extraShapeTone(extraB_, u.slot), routed.slotTwist[at], 0, polyB, false);
      ownB_ = ownB_ || u.ownB;
      const bool bend = u.A.nonlinear || (u.ownB && u.B.nonlinear) || u.nlIn[0] > 0 || u.nlIn[1] > 0;
      const bool spin = u.A.spinSum || (u.ownB && u.B.spinSum) || u.spIn[0] > 0 || u.spIn[1] > 0;
      const bool orbit = u.A.orbitSum || (u.ownB && u.B.orbitSum) || u.obIn[0] > 0 || u.obIn[1] > 0;
      extraPlaneBend_ += bend; extraPlaneSpin_ += spin; extraPlaneOrbit_ += orbit;
      extraPlanes = extraPlanes || bend || spin || orbit;
    }
    /* Each module's state this block, from its own tone: a type's own slot
       from the hand's (`t`, `b`), a further module's from the generator's
       (setExtraTones); and run at rest by a routing on its first param, the
       type's own by the named flags, as before R4. */
    timeOn_ = driftOn_ = shiftOn_ = phosphorOn_ = false;
    ownUnits_.fill(0);
    extraUnits_.fill(0);
    extraDrift_ = extraShift_ = extraPhosphor_ = 0;
    for (int k = 0; k < count_; k++) {
      const int s = order_[static_cast<std::size_t>(k)], kind = kindAt_[static_cast<std::size_t>(s)];
      if (kind == kRackPlane) continue;
      const auto at = static_cast<std::size_t>(s);
      const bool own = s < kRackPlaces;
      const bool routedHere = !own ? routed.slot0[at]
                            : kind == kRackDelay ? routed.echo : kind == kRackPhaser ? routed.phaser
                            : kind == kRackReverb ? routed.reverb : kind == kRackSpace ? routed.space
                            : kind == kRackRotary ? routed.rotary : false;
      const PlaneTimeTone& ta = own ? static_cast<const PlaneTimeTone&>(t) : extraTone(extraA_, s);
      timeSet(timeA_[at], ta, kind, routedHere);
      if (timeOwnB_ != 0) timeSet(timeB_[at], own ? static_cast<const PlaneTimeTone&>(*b) : extraTone(extraB_, s), kind, routedHere);
      const Time &A = timeA_[at], &B = timeB_[at];
      if (own) {
        /* The types' own: whether the rack runs at all, and since 4 Dec what
           the governor costs each by, its type's cost while it runs in either
           hand (ownUnits), as a further module's is. */
        if (A.on || (timeOwnB_ != 0 && B.on)) timeOn_ = true, ownUnits_[static_cast<std::size_t>(kind)] = 1;
        // Space counts as a time module for what the rack costs and whether it runs at all.
        if (kind == kRackSpace && (A.spAsked || A.spLive || (ownsB(s) && (B.spAsked || B.spLive))))
          timeOn_ = true, ownUnits_[static_cast<std::size_t>(kind)] = 1;
        // And the Rotary, while it is asked or its Mix glides to nought.
        if (kind == kRackRotary && (A.roAsked || A.roLive || (ownsB(s) && (B.roAsked || B.roLive))))
          timeOn_ = true, ownUnits_[static_cast<std::size_t>(kind)] = 1;
        // Drift and the repeats' shift (1 Dec), what the governor costs a pass of each by: on, or a shift still fading out.
        if (kind == kRackChorus) driftOn_ = timeDrifts(A) || (ownsB(s) && timeDrifts(B));
        if (kind == kRackDelay) {
          shiftOn_ = timeShifts(A, s, 0) || (ownsB(s) && timeShifts(B, s, 1));
          phosphorOn_ = (A.delayOn && t.delayPhosphor) || (ownsB(s) && B.delayOn && b != nullptr && b->delayPhosphor);
        }
      } else {
        /* A further module (R4) is costed by its type, once a pass while it
           runs in either hand, and its Drift, shift and Phosphor as the
           first-made's are (the governor's extraUnits). */
        const bool on = A.on || A.spAsked || A.spLive || A.roAsked || A.roLive
                        || (ownsB(s) && (B.on || B.spAsked || B.spLive || B.roAsked || B.roLive));
        if (!on) continue;
        extraUnits_[static_cast<std::size_t>(kind)]++;
        if (kind == kRackChorus && (timeDrifts(A) || (ownsB(s) && timeDrifts(B)))) extraDrift_++;
        if (kind == kRackDelay) {
          if (timeShifts(A, s, 0) || (ownsB(s) && timeShifts(B, s, 1))) extraShift_++;
          if ((A.delayOn && ta.delayPhosphor) || (ownsB(s) && B.delayOn && extraTone(extraB_, s).delayPhosphor)) extraPhosphor_++;
        }
      }
    }
    extrasOn_ = false;
    for (const int u : extraUnits_) if (u > 0) extrasOn_ = true;
    // A new block for the pairs' modules, as the page's planeSetup: asked of each pair as it is stepped.
    const auto newBlock = [](auto* bank) { if (bank) for (auto& p : *bank) { p.was = p.ran; p.ran = false; } };
    for (int k = 0; k < count_; k++) {
      const auto at = static_cast<std::size_t>(order_[static_cast<std::size_t>(k)]);
      newBlock(spaceAt_[at]); newBlock(eqAt_[at]); newBlock(phaserAt_[at]);
      newBlock(chorusAt_[at]); newBlock(delayAt_[at]); newBlock(reverbAt_[at]); newBlock(rotaryAt_[at]);
    }
    return linearOn_ || nonlinearOn_ || timeOn_ || spinOn_ || orbitOn_ || extrasOn_ || extraPlanes;
  }

  // This sample's radius, twist and echo from their pushes, and the chorus's
  // sweep; layer B's own from B's pushes, through B's fade. A further module
  // (R4) from its slot's pushes, `extraA` and `extraB` by slot, where given.
  void tick(const PlaneTone& t, const PlanePushes& a, double dt, const PlaneLayerTone* b = nullptr,
            const PlanePushes& pb = {}, const PlanePushes* extraA = nullptr, const PlanePushes* extraB = nullptr) {
    Shape &shapeA = units_[0].A, &shapeB = units_[0].B;
    shapeA.radius = std::fmax(0.02, std::fmin(1.0, t.planeRadius + a.radius * 0.5));
    // The Twist knob is Custom's alone (1 Dec); its slot's pushes act in every type (shapeSet says why).
    shapeA.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (shapeA.type == kPlaneCustom ? t.planeTwist : 0) + a.twist * kPi));
    if (units_[0].ownB && b) {
      shapeB.radius = std::fmax(0.02, std::fmin(1.0, b->planeRadius + pb.radius * 0.5));
      shapeB.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (shapeB.type == kPlaneCustom ? b->planeTwist : 0) + pb.twist * kPi));
      // B's turn under a routing, a sample at a time.
      if (turnRoutedB_) {
        const double turn = turnB_ + pb.turn * kPi;
        shapeB.turn = turn; shapeB.tc = std::cos(turn); shapeB.ts = std::sin(turn);
      }
    }
    // A further Plane's (R5), from its slot's tone and pushes, as the first's from the hands'.
    for (int k = 1; k < unitCount_; k++) {
      PlaneUnit& u = units_[static_cast<std::size_t>(unitOrder_[static_cast<std::size_t>(k)])];
      const auto at = static_cast<std::size_t>(u.slot);
      const PlaneShapeTone& ta = extraShapeTone(extraA_, u.slot);
      const PlanePushes& qa = extraA ? extraA[at] : a;
      u.A.radius = std::fmax(0.02, std::fmin(1.0, ta.planeRadius + qa.radius * 0.5));
      u.A.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (u.A.type == kPlaneCustom ? ta.planeTwist : 0) + qa.twist * kPi));
      if (u.ownB) {
        const PlaneShapeTone& tb = extraShapeTone(extraB_, u.slot);
        const PlanePushes& qb = extraB ? extraB[at] : pb;
        u.B.radius = std::fmax(0.02, std::fmin(1.0, tb.planeRadius + qb.radius * 0.5));
        u.B.twist = std::fmax(-kTwoPi, std::fmin(kTwoPi, (u.B.type == kPlaneCustom ? tb.planeTwist : 0) + qb.twist * kPi));
      }
    }
    for (int k = 0; k < count_; k++) {
      const int s = order_[static_cast<std::size_t>(k)];
      if (kindAt_[static_cast<std::size_t>(s)] == kRackPlane) continue;
      timeTick(timeA_[static_cast<std::size_t>(s)], s < kRackPlaces || !extraA ? a : extraA[s], dt);
    }
    if (timeOwnB_ != 0 && b) {
      for (int k = 0; k < count_; k++) {
        const int s = order_[static_cast<std::size_t>(k)], kind = kindAt_[static_cast<std::size_t>(s)];
        if (kind == kRackPlane) continue;
        const auto at = static_cast<std::size_t>(s);
        timeTick(timeB_[at], s < kRackPlaces || !extraB ? pb : extraB[s], dt);
        if (!(timeOwnB_ & (1 << s))) timeShare(timeB_[at], timeA_[at], kind);
      }
    }
  }

  // A pair through the rack, in its order. Through layer B's own when
  // `layerB` and B has its own, A's otherwise. The answer is `x`, `y`.
  void step(Pair pair, double x, double y, bool layerB = false) {
    const bool ownB = layerB && timeOwnB_ != 0;
    for (int k = 0; k < count_; k++) {
      const auto at = static_cast<std::size_t>(order_[static_cast<std::size_t>(k)]);  // in the rack's order
      const Time& T = ownB ? timeB_[at] : timeA_[at];
      // A module waiting for its bank (wanting) passes the pair as it is.
      switch (kindAt_[at]) {
        case kRackPlane: {
          PlaneUnit& u = units_[static_cast<std::size_t>(unitAt_[at])];
          planeStep(pair, u, layerB && u.ownB ? u.B : u.A, x, y);
          break;
        }
        // Space (30 Nov), after the bend and the turn and before the EQ in today's order.
        case kRackSpace:
          if (T.spLive && spaceAt_[at]) {
            SpacePass& p = (*spaceAt_[at])[pair];
            runs(p, [&] { p.spl.clear(); });
            spaceStep(T.sp, p.spl, x, y);
          }
          break;
        case kRackEq: if (T.eqBands != 0 && eqAt_[at]) eqStep((*eqAt_[at])[pair], T, x, y); break;
        case kRackPhaser: if (T.phOn && phaserAt_[at]) phaserStep((*phaserAt_[at])[pair], T, x, y); break;
        case kRackChorus: if (T.chOn && chorusAt_[at]) chorusStep((*chorusAt_[at])[pair], T, x, y); break;
        case kRackDelay: if (T.delayOn && delayAt_[at]) delayStep((*delayAt_[at])[pair], T, x, y); break;
        case kRackReverb: if (T.revOn && reverbAt_[at]) reverbStep((*reverbAt_[at])[pair], T, x, y); break;
        // The Rotary (8 Dec): each pair's two cabinets, where the instance's tick left its rotors.
        case kRackRotary:
          if (T.roLive && rotaryAt_[at]) {
            RotaryPass& p = (*rotaryAt_[at])[pair];
            runs(p, [&] { p.rc.clear(); });
            rotaryStep(T.ro, rotaryConst_, p.rc, x, y);
          }
          break;
        default: break;
      }
    }
    this->x = x; this->y = y;
  }

  double x = 0, y = 0;

  // Whether layer B's own rack is in force this block.
  bool ownB() const { return ownB_; }
  const Shape& shapeB() const { return units_[0].B; }
  const Shape& shapeA() const { return units_[0].A; }
  // The shape a layer's pair goes through: B's own while it has one, A's otherwise.
  const Shape& shapeOf(bool layerB) const { return layerB && units_[0].ownB ? units_[0].B : units_[0].A; }
  /* The Planes (R5): how many stand in the rack, the unit of the k-th in its
     order (the first-made's is 0), a unit's shape for a hand, which Plane
     stands in it by number, and where its state came from at the last order
     (its old unit, or -1 for a Plane new to the rack) - what the generator
     moves the voices' own states by. */
  int planeCount() const { return unitCount_; }
  int planeUnit(int k) const { return unitOrder_[static_cast<std::size_t>(k)]; }
  const Shape& unitShape(int u, bool layerB) const {
    const PlaneUnit& p = units_[static_cast<std::size_t>(u)];
    return layerB && p.ownB ? p.B : p.A;
  }
  int unitNumber(int u) const { return units_[static_cast<std::size_t>(u)].number; }
  int unitFrom(int u) const { return unitFrom_[static_cast<std::size_t>(u)]; }
  // What the further Planes run on the pairs this block, for the governor.
  int extraPlaneBends() const { return extraPlaneBend_; }
  int extraPlaneSpins() const { return extraPlaneSpin_; }
  int extraPlaneOrbits() const { return extraPlaneOrbit_; }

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
    /* Each further Plane's bend (R5) is as late again, wherever it acts, so
       the latency is the sum along the stack. */
    int n = 0;
    for (int k = 0; k < unitCount_; k++) {
      const PlaneUnit& u = units_[static_cast<std::size_t>(unitOrder_[static_cast<std::size_t>(k)])];
      if (u.A.bends || (u.ownB && u.B.bends)) n++;
    }
    return n > 0 && factor_ > 1 ? n * ((32 * factor_ - factor_) / factor_) : 0;
  }
  bool spaceRouted() const { return spaceRouted_; }
  // Where layer A's Space is this sample, for the face (its drawing) and a harness.
  const SpaceState& spaceA() const { return timeA_[kRackSpace].sp; }
  // And the first-made Rotary's rotors (8 Dec), for the face's drawing and its line: none while the rack holds no Rotary.
  const RotaryState* rotaryA() const { return in_[kRackRotary] ? &timeA_[kRackRotary].ro : nullptr; }
  // A sample's walk of the non-linear stage's crossfade, set each block.
  void setSwitchStep(double step, int prime) { switchStep_ = step; switchPrime_ = prime; }
  // Each pair's share where `setup` asks it, with no crossfade: the generator's first block.
  void settleSwitch() {
    for (auto& u : units_) {
      u.nlIn[0] = u.A.nonlinear ? 1 : 0;
      u.nlIn[1] = (u.ownB ? u.B : u.A).nonlinear ? 1 : 0;
      u.nlWait = { 0, 0 };
      u.spIn[0] = u.A.spinSum ? 1 : 0;
      u.spIn[1] = (u.ownB ? u.B : u.A).spinSum ? 1 : 0;
      u.spWait = { 0, 0 };
      u.obIn[0] = u.A.orbitSum ? 1 : 0;
      u.obIn[1] = (u.ownB ? u.B : u.A).orbitSum ? 1 : 0;
    }
  }
  bool timeOn() const { return timeOn_; }
  /* Whether any module but a Plane runs this block, the types' own or a
     further one: what the governor asks the rack's running cost by
     (kRackRunCost, 4 Dec). */
  bool rackRuns() const { return timeOn_ || extrasOn_; }
  /* Whether the upper hand's modules tick apart from the lower's this block:
     with any of the rack its own, every module ticks once a hand (tick). */
  bool ticksTwice() const { return timeOwnB_ != 0; }
  /* The types' own modules running this block (4 Dec), one or none of each:
     what the governor costs each by, its type's cost, as a further module's. */
  int ownUnits(int kind) const { return kind >= 0 && kind < kRackPlaces ? ownUnits_[static_cast<std::size_t>(kind)] : 0; }
  /* The further modules running this block (R4), by type, and how many of
     them drift, shift their repeats or fade by Phosphor: what the governor
     adds for them, a type's cost each, as for the types' own. */
  int extraUnits(int kind) const { return kind >= 0 && kind < kRackPlaces ? extraUnits_[static_cast<std::size_t>(kind)] : 0; }
  int extraDrift() const { return extraDrift_; }
  int extraShift() const { return extraShift_; }
  int extraPhosphor() const { return extraPhosphor_; }
  // The Chorus in Drift, and the Delay shifting its repeats (1 Dec), on either pair: what the governor counts.
  bool driftOn() const { return driftOn_; }
  bool shiftOn() const { return shiftOn_; }
  bool phosphorOn() const { return phosphorOn_; }
  // Spin on a pair here, or fading out of it (1 Dec): what the governor costs a pass of it by.
  bool spinOn() const { return spinOn_; }
  // And Orbit, and whether its bank's eight are asked there.
  bool orbitOn() const { return orbitOn_; }
  // The note a pair's Spin follows by ratio where it runs here (Mono and Dyad: the lower note), in hertz.
  void setNoteHz(Pair pair, double hz) { noteHz_[pair] = hz; }
  /* Where Orbit runs on a pair here (Mono and Dyad), what its Mallet strikes
     with (2 Dec): the note's phase, its right's at a quarter turn, and its
     level and amp envelope now, each sample; and a strike, at each start of
     the amp envelope's attack (orbit.h says when). */
  void setNoteStrike(Pair pair, double phase, double amp) { notePhase_[pair] = phase; noteAmp_[pair] = amp; }
  void strike(Pair pair, double velocity) { for (auto& u : units_) u.mallet[pair].strike(velocity); }
  // The reverb's decay to 60 dB down at a size, in seconds, as timeTick sets its gains: the tail a host is told.
  static double reverbT60(double size) { return kReverbT60Low * std::pow(kReverbT60Span, size); }

 private:
  bool ownsB(int slot) const { return (timeOwnB_ & (1 << slot)) != 0; }
  static bool timeDrifts(const Time& T) { return T.chOn && T.t->chorusDrift; }
  bool timeShifts(const Time& T, int slot, int pair) const {
    const DelayBank* bank = delayAt_[static_cast<std::size_t>(slot)];
    return T.delayOn && (T.t->delayShiftHz != 0 || (bank && (*bank)[static_cast<std::size_t>(pair)].rs.live()));
  }
  // A further module's tone, or the defaults where the generator has given none (a rack on its own, in a harness).
  static const PlaneTimeTone& extraTone(const PlaneLayerTone* tones, int slot) {
    static const PlaneLayerTone rest {};
    return tones ? tones[slot] : rest;
  }
  // And a further Plane's shape (R5), likewise.
  static const PlaneShapeTone& extraShapeTone(const PlaneLayerTone* tones, int slot) {
    static const PlaneLayerTone rest {};
    return tones ? tones[slot] : rest;
  }
  /* A module's state from its tone, its type's part only: a routing on its
     first param (`routed`: the echo's level, the phaser's amount, the
     reverb's mix, Space's Turn) runs it at rest. Each slot is one type, so
     the rest of its Time stays off - and an EQ's bands are worked out only
     in an EQ's slot, since every hand's tone carries the first-made EQ's
     fields whatever stands in the slot. */
  void timeSet(Time& T, const PlaneTimeTone& t, int kind, bool routed) const {
    T.t = &t;
    T.delayOn = kind == kRackDelay && (t.delayMix > 0 || routed);
    // F5c: the page's laws - 500 Hz to 20 kHz for the tone, 20 Hz to 1 kHz for the cut.
    T.cutA = t.delayLowCut > 0 ? 1 - std::exp(-kTwoPi * 20 * std::pow(50.0, std::fmin(1.0, t.delayLowCut)) / rate_) : 0;
    T.chOn = kind == kRackChorus && t.chorusMix > 0;
    T.phOn = kind == kRackPhaser && (t.phaserMix > 0 || routed);
    // The reverb, on its mix or a routing on it, as the echo is.
    T.revOn = kind == kRackReverb && (t.reverbMix > 0 || routed);
    T.revPre = static_cast<int>(std::fmax(0.0, std::fmin(static_cast<double>(reverbPreMax_ - 1),
                                                         jsRound(std::fmax(0.0, t.reverbPreMs) * rate_ / 1000))));
    const double spread = std::fmax(0.0, std::fmin(1.0, t.reverbSpread)) * kPi / 2;
    T.revC = std::cos(spread); T.revS = std::sin(spread);
    if (kind == kRackEq) eqSet(T, t); else T.eqBands = 0;
    T.on = T.delayOn || T.chOn || T.phOn || T.revOn || T.eqBands != 0;
    T.spAsked = kind == kRackSpace && (t.space().asked() || routed);
    T.roAsked = kind == kRackRotary && (t.rotary().asked() || routed);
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
     moves as one chorus, as it did while B had no effects of its own. By
     place since R1 (`own`'s bits), and by slot since R4: the caller asks
     for each module the upper hand has not got of its own. */
  static void timeShare(Time& T, const Time& A, int kind) {
    if (kind == kRackPhaser) { T.ph = A.ph; T.phPhase = A.phPhase; T.aL = A.aL; T.aR = A.aR; }
    if (kind == kRackChorus) { T.phase = A.phase; T.sin = A.sin; T.cos = A.cos; }
    if (kind == kRackDelay) { T.echo = A.echo; T.echoMs = A.echoMs; T.toneA = A.toneA; T.toneAt = A.toneAt; }
    if (kind == kRackReverb) {
      T.rev = A.rev; T.revIn = A.revIn; T.revDampA = A.revDampA; T.revSizeAt = A.revSizeAt; T.revToneAt = A.revToneAt;
      T.revG = A.revG;
    }
    if (kind == kRackEq) { T.eqBands = A.eqBands; T.eqC = A.eqC; T.eqAt = A.eqAt; T.eqWidthAt = A.eqWidthAt; }
    if (kind == kRackSpace) { T.spAsked = A.spAsked; T.spLive = A.spLive; T.sp = A.sp; }
    if (kind == kRackRotary) { T.roAsked = A.roAsked; T.roLive = A.roLive; T.ro = A.ro; }
  }
  void timeTick(Time& T, const PlanePushes& p, double dt) {
    const PlaneTimeTone& t = *T.t;
    // Space: ticked while asked, and on while it glides back to rest, then skipped.
    if (T.spAsked || T.sp.moving) { spaceTick(t.space(), T.sp, rate_, p.spaceTurn); T.spLive = T.sp.moving || T.spAsked; }
    else T.spLive = false;
    // The Rotary: ticked while asked or gliding out, then skipped, its rotors where they stopped.
    if (T.roAsked || T.roLive) { rotaryTick(t.rotary(), T.ro, rotaryConst_, p.rotarySpeed, p.rotaryMix * 0.5); T.roLive = T.ro.live; }
    else T.roLive = false;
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
    if (T.chOn) {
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

  void shapeSet(Shape& s, const PlaneShapeTone& t, bool twistRouted, double turn, bool poly, bool first = true) const {
    // The matrix (from an older setup) is the first-made Plane's alone (R5): a further one has none.
    s.linear = first && (t.planeScaleX != 1 || t.planeScaleY != 1 || t.planeShear != 0);
    /* The type (1 Dec): Custom bends as it always did; Crush is the Snap
       alone, whatever Mirror, Radial and Twist an edit in Custom left behind;
       Spin and Orbit bend nothing of their own. What every type keeps is the
       twist's slot, for a routing on it, which is the player's: it acts in
       all four, before the type, and only the Twist knob is Custom's. Until
       2 Dec the Picture's Memory pushed it on every sound with a Picture
       amount (matrix.h's kStageBundles says why it no longer does), which
       was why the slot could not leave the other types without changing
       nearly every sound there was. Where it acts is Custom's and Crush's switch; Spin and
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
    s.orbits = s.type == kPlaneOrbit && std::isfinite(t.orbitRing) && t.orbitRing > 0;
    s.orbitEach = s.orbits && poly;
    s.orbitSum = s.orbits && !poly;
    s.orbit = orbitFrom(t.orbitRing, t.orbitColour, t.orbitMallet);
    /* The rate's, summed as the rack was made (27 Dec): until then the sum's few thousand terms were
       worked out here, every block, for every Plane, Orbit or not - a fifth of a plain sine's cost. */
    s.orbit.malletRiseN = malletAtRate_.malletRiseN;
    s.orbit.malletFallN = malletAtRate_.malletFallN;
    s.orbit.malletSum = malletAtRate_.malletSum;
    s.orbit.glide = orbitGlide(rate_);
    s.orbit.hzGlide = orbitHzGlide(rate_);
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

  struct PlaneUnit {
    Shape A, B;
    bool ownB = false;  // B's own Plane in force
    std::array<Oversampler, 2> os;
    std::array<double, 2> nlIn {};  // each pair's share of the non-linear stage, the page's fx.nlIn
    std::array<int, 2> nlWait {};   // and its samples still to prime, plus one, the page's fx.nlWait
    std::array<SpinState, 2> spin {};
    std::array<double, 2> spIn {};
    std::array<int, 2> spWait {};
    std::array<OrbitState, 2> orbit {};
    std::array<double, 2> obIn {};
    std::array<OrbitMallet, 2> mallet {};
    int slot = -1, number = 0;  // which Plane stands in it; -1 none
  };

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


  /* Each stage's state for one pair (a pass), its own since R1 where the old
     Plane kept one TimeFx for all of them: what an instance of the stage
     owns. `ran` and `was`: whether it ran this block and the last. */
  struct Fresh { bool ran = false, was = false; };
  struct SpacePass : Fresh { SpaceLine spl; };  // Space's right channel's history (30 Nov)
  struct EqPass : Fresh {
    // Each band's two states a channel (transposed direct form II), and the bands it last ran.
    std::array<std::array<double, 2>, 5> eqL {}, eqR {};
    int eqWas = 0;
  };
  struct PhaserPass : Fresh {
    std::array<double, 4 * kPhaserStages> ps {};  // the all-pass states, left then right
    double pl = 0, pr = 0;                        // and what each channel's chain last gave, fed back
  };
  struct ChorusPass : Fresh {
    std::vector<float> cl, cr;
    int cw = 0;
    DriftState drift;  // Drift (1 Dec, drift.h), with the mode it last ran in
    bool chDrift = false;
  };
  struct DelayPass : Fresh {
    std::vector<float> dl, dr;
    int dw = 0;
    double dNow = -1;
    double tl = 0, tr = 0, hl = 0, hr = 0, wph = 0;  // F5c: the tone's and cut's memories, the wow's phase
    RepeatShift rs;  // the shift and Phosphor fade (1 Dec, drift.h)
    PhosphorFade pf;
    double in = 1;  // how far what the line writes has faded in since it started (delayStep says why)
  };
  struct ReverbPass : Fresh { ReverbChannel rvx, rvy; };
  struct RotaryPass : Fresh { RotaryCabinets rc; };  // the Rotary's two cabinets (8 Dec)

  /* A module's banks (R4): its state for both pairs, which an instance owns
     while it is in the rack. Made off the audio thread - the types' own with
     the rack, every further one by the store (warm) - and taken, moved and
     given back here without anything allocated. */
  using SpaceBank = std::array<SpacePass, 2>;
  using EqBank = std::array<EqPass, 2>;
  using PhaserBank = std::array<PhaserPass, 2>;
  using ChorusBank = std::array<ChorusPass, 2>;
  using DelayBank = std::array<DelayPass, 2>;
  using ReverbBank = std::array<ReverbPass, 2>;
  using RotaryBank = std::array<RotaryPass, 2>;

  // The lengths a rate gives each line, the same whoever makes the bank.
  static int delayMaxOf(double rate) { return static_cast<int>(std::ceil(2 * rate)) + 4; }
  static int chorusMaxOf(double rate) { return static_cast<int>(std::ceil(0.05 * rate)) + 4; }
  static int reverbPreMaxOf(double rate) { return static_cast<int>(std::ceil(0.1 * rate)) + 4; }
  static int reverbLineLen(int i, double rate) { return std::max(1, static_cast<int>(jsRound(kReverbLineMs[i] * rate / 1000))); }
  static int reverbDiffuseLen(int k, double rate) { return std::max(1, static_cast<int>(jsRound(kReverbDiffuseMs[k] * rate / 1000))); }

  static std::unique_ptr<SpaceBank> makeSpaceBank(double rate) {
    auto b = std::make_unique<SpaceBank>();
    for (auto& p : *b) p.spl.make(rate);
    return b;
  }
  static std::unique_ptr<EqBank> makeEqBank(double) { return std::make_unique<EqBank>(); }
  static std::unique_ptr<RotaryBank> makeRotaryBank(double rate) {
    auto b = std::make_unique<RotaryBank>();
    for (auto& p : *b) p.rc.make(rate);
    return b;
  }
  static std::unique_ptr<PhaserBank> makePhaserBank(double) { return std::make_unique<PhaserBank>(); }
  static std::unique_ptr<ChorusBank> makeChorusBank(double rate) {
    auto b = std::make_unique<ChorusBank>();
    const auto n = static_cast<std::size_t>(chorusMaxOf(rate));
    for (auto& p : *b) {
      p.cl.assign(n, 0.0f); p.cr.assign(n, 0.0f);
      p.drift.make(rate);  // Drift's lines (1 Dec), here and not on the audio thread
    }
    return b;
  }
  static std::unique_ptr<DelayBank> makeDelayBank(double rate) {
    auto b = std::make_unique<DelayBank>();
    const auto n = static_cast<std::size_t>(delayMaxOf(rate));
    for (auto& p : *b) { p.dl.assign(n, 0.0f); p.dr.assign(n, 0.0f); }
    return b;
  }
  static std::unique_ptr<ReverbBank> makeReverbBank(double rate) {
    auto b = std::make_unique<ReverbBank>();
    for (auto& p : *b) {
      for (auto* c : { &p.rvx, &p.rvy }) {
        c->pre.assign(static_cast<std::size_t>(reverbPreMaxOf(rate)), 0.0);
        for (int k = 0; k < kReverbDiffusers; k++) c->ap[k].assign(static_cast<std::size_t>(reverbDiffuseLen(k, rate)), 0.0);
        for (int i = 0; i < kReverbLines; i++) c->lines[i].assign(static_cast<std::size_t>(reverbLineLen(i, rate)), 0.0);
      }
    }
    return b;
  }

  /* The store (R4, the design's warmed pool): banks made off the audio
     thread for the rate they are for, a store a type, guarded by a flag the
     audio thread only tries - so an order set while it is busy takes nothing,
     rather than waiting, and the module plays nothing until its order is set
     again (wanting): a setup or a rack edit, which warms first. Made where
     `warm` is called: the plugin's message thread before a setup or a rack
     edit is queued, the worklet's message handler before it hands one over,
     a harness before it plays.

     Each instrument's own since 10 Dec (`Stores`, Instrument's rackStores_):
     until then there was one a type for every rack in the process, and
     warming stopped once it held as many as asked, so two plugin instances
     each warming two Delays shared two banks between them - the one that
     took second played its further Delays not at all. The process's store
     is kept for a rack with none of its own - a harness making a Rack
     alone, or a lone instrument warmed by the free `warmRack` - and a rack
     takes from its own first. */
  template <class Bank> struct Store {
    std::atomic_flag busy = ATOMIC_FLAG_INIT;
    struct Shelf { double rate = 0; std::vector<std::unique_ptr<Bank>> banks; };
    std::vector<Shelf> shelves;
  };
  template <class Bank> static Store<Bank>& store() { static Store<Bank> s; return s; }
 public:
  struct Stores {
    Store<SpaceBank> space; Store<EqBank> eq; Store<PhaserBank> phaser; Store<ChorusBank> chorus;
    Store<DelayBank> delay; Store<ReverbBank> reverb; Store<RotaryBank> rotary;
  };

 private:
  template <class Bank, class Make> static void warmStore(Store<Bank>& s, double rate, int count, Make make) {
    for (;;) {
      while (s.busy.test_and_set(std::memory_order_acquire)) {}
      std::size_t have = 0;
      for (const auto& shelf : s.shelves) if (shelf.rate == rate) have = shelf.banks.size();
      s.busy.clear(std::memory_order_release);
      if (have >= static_cast<std::size_t>(std::max(0, count))) return;
      auto bank = make(rate);  // made with the flag down, so the audio thread is never kept waiting for it
      while (s.busy.test_and_set(std::memory_order_acquire)) {}
      typename Store<Bank>::Shelf* shelf = nullptr;
      for (auto& sh : s.shelves) if (sh.rate == rate) shelf = &sh;
      if (!shelf) { s.shelves.push_back({ rate, {} }); shelf = &s.shelves.back(); }
      shelf->banks.push_back(std::move(bank));
      s.busy.clear(std::memory_order_release);
    }
  }
  template <class Bank> static std::unique_ptr<Bank> fromStore(Store<Bank>& s, double rate) {
    if (s.busy.test_and_set(std::memory_order_acquire)) return nullptr;
    std::unique_ptr<Bank> out;
    for (auto& shelf : s.shelves)
      if (shelf.rate == rate && !shelf.banks.empty()) { out = std::move(shelf.banks.back()); shelf.banks.pop_back(); break; }
    s.busy.clear(std::memory_order_release);
    return out;
  }
  /* The banks a rack owns of a type, each standing in a slot or spare: a
     fixed array, since a rack never holds more of a type than it may hold
     modules. A bank given back is marked to start from silence when next
     taken (`runs` empties it then, in place). */
  template <class Bank> struct Holding {
    std::array<std::unique_ptr<Bank>, kRackCap> banks;
    std::array<bool, kRackCap> used {};
    int n = 0;
    void adopt(std::unique_ptr<Bank> b) {
      if (!b || n == kRackCap) return;
      banks[static_cast<std::size_t>(n)] = std::move(b);
      used[static_cast<std::size_t>(n++)] = false;
    }
    Bank* take(double rate, Store<Bank>* own) {
      for (int k = 0; k < n; k++)
        if (!used[static_cast<std::size_t>(k)]) { used[static_cast<std::size_t>(k)] = true; return banks[static_cast<std::size_t>(k)].get(); }
      if (n == kRackCap) return nullptr;
      auto b = own ? fromStore<Bank>(*own, rate) : nullptr;
      if (!b) b = fromStore<Bank>(store<Bank>(), rate);
      if (!b) return nullptr;
      Bank* raw = b.get();
      adopt(std::move(b));
      used[static_cast<std::size_t>(n - 1)] = true;
      return raw;
    }
    void release(Bank* b) {
      if (!b) return;
      for (int k = 0; k < n; k++) {
        if (banks[static_cast<std::size_t>(k)].get() != b) continue;
        used[static_cast<std::size_t>(k)] = false;
        for (auto& p : *b) { p.ran = false; p.was = false; }
      }
    }
  };

 public:
  /* Banks for `count` more modules of a type at a rate, made now, on the
     calling thread, which must not be the audio thread's: the store keeps
     them until a rack takes one. A rack takes one for each pair it runs, and
     the generator has two racks (the picture's and the heard pair's), so a
     module wants two. The Plane has none to make. Into `into`, an
     instrument's own stores, or the process's with none. */
  static void warm(double rate, int kind, int count, Stores* into = nullptr) {
    switch (kind) {
      case kRackSpace: warmStore(into ? into->space : store<SpaceBank>(), rate, count, makeSpaceBank); break;
      case kRackEq: warmStore(into ? into->eq : store<EqBank>(), rate, count, makeEqBank); break;
      case kRackPhaser: warmStore(into ? into->phaser : store<PhaserBank>(), rate, count, makePhaserBank); break;
      case kRackChorus: warmStore(into ? into->chorus : store<ChorusBank>(), rate, count, makeChorusBank); break;
      case kRackDelay: warmStore(into ? into->delay : store<DelayBank>(), rate, count, makeDelayBank); break;
      case kRackReverb: warmStore(into ? into->reverb : store<ReverbBank>(), rate, count, makeReverbBank); break;
      case kRackRotary: warmStore(into ? into->rotary : store<RotaryBank>(), rate, count, makeRotaryBank); break;
      default: break;
    }
  }
  // The stores this rack takes from first (an instrument's own), set before its first order is.
  void useStores(Stores* stores) { stores_ = stores; }
  /* All Sound Off (16 Dec, the owner's: a panic means silence): every time
     module's lines and memories marked to be emptied before they next run -
     the delay's repeats, the reverb's tail, the chorus's and phaser's lines,
     Space's, the EQ's, the Rotary's - and the Planes' rings on the pair
     (Orbit's and Spin's, which ring on in Mono and Dyad) emptied now.
     Marked rather than filled here, which would be the delay's 0.7 MB in
     one call: a pass that ran in neither this block nor the last is emptied
     in place as it next runs (`runs`), as a module switched on is. The
     generator has faded what the rack put out to nought first (soundOff). */
  void silence() {
    const auto mark = [](auto& holding) {
      for (int k = 0; k < holding.n; k++) for (auto& p : *holding.banks[static_cast<std::size_t>(k)]) { p.ran = false; p.was = false; }
    };
    mark(space_); mark(eq_); mark(phaser_); mark(chorus_); mark(delay_); mark(reverb_); mark(rotary_);
    for (auto& u : units_) {
      for (auto& o : u.orbit) o.clear();
      for (auto& sp : u.spin) sp.clear();
    }
  }

 private:

  /* A module switched on starts from silence (11 Nov), as the page's
     timeFresh: a stage that ran in neither this block nor the last has its
     lines and memories emptied (`fresh`) before it runs. The page says why,
     and what was rejected. Filled in place, so nothing is allocated here: the
     delay's two lines are the most of it, about 0.7 MB at 48 kHz, once a
     switch-on. */
  template <class Fn>
  static void runs(Fresh& p, Fn fresh) {
    if (p.ran) return;
    if (!p.was) fresh();
    p.ran = true;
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


  /* The Plane's stage: the matrix, the non-linear stage inside the
     oversampling, Spin and Orbit on the pair, and layer B's turn. Each
     Plane's (R5) with its own unit's state; only the first-made's shape has
     a matrix or a turn (shapeSet). */
  void planeStep(int pair, PlaneUnit& u, const Shape& s, double& x, double& y) {
    if (s.linear) {
      const double sheared = x + s.shear * y;
      x = s.sx * sheared; y = s.sy * y;
    }
    /* Crossfaded in and out over the switch time, a pair at a time, as
       the voice's shaper is: the oversampler is a delay of its own, so a
       stage switched straight in or out - a routing on the twist arriving,
       the Picture amount crossing nought - was a step (the page's
       planeStep says why). Its history is emptied as it comes in. */
    double& in = u.nlIn[static_cast<std::size_t>(pair)];
    int& wait = u.nlWait[static_cast<std::size_t>(pair)];
    if (!s.nonlinear) wait = 0;
    if (s.nonlinear || in > 0) {
      // Emptied as it comes in, then run unheard while it fills (kSwitchPrime), then crossfaded.
      bool priming = false;
      if (s.nonlinear && in == 0) {
        if (wait == 0) { wait = switchPrime_ + 1; if (factor_ != 1) u.os[static_cast<std::size_t>(pair)].clear(); }
        priming = --wait > 0;
      }
      if (!priming) in = s.nonlinear ? std::fmin(1.0, in + switchStep_) : std::fmax(0.0, in - switchStep_);
      if (priming || in > 0) {
        cur_ = &s;
        double nx, ny;
        if (factor_ == 1) { op(x, y); nx = this->x; ny = this->y; }
        else {
          auto& os = u.os[static_cast<std::size_t>(pair)];
          os.step(x, y, [this](double& px, double& py) { op(px, py); px = this->x; py = this->y; });
          nx = os.outX; ny = os.outY;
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
      double& sin_ = u.spIn[static_cast<std::size_t>(pair)];
      int& swait = u.spWait[static_cast<std::size_t>(pair)];
      if (!s.spinSum) swait = 0;
      if (s.spinSum || sin_ > 0) {
        bool priming = false;
        if (s.spinSum && sin_ == 0) {
          if (swait == 0) { swait = switchPrime_ + 1; u.spin[static_cast<std::size_t>(pair)].clear(); }
          priming = --swait > 0;
        }
        if (!priming) sin_ = s.spinSum ? std::fmin(1.0, sin_ + switchStep_) : std::fmax(0.0, sin_ - switchStep_);
        if (priming || sin_ > 0) {
          double nx = x, ny = y;
          spinStep(s.spin, u.spin[static_cast<std::size_t>(pair)], noteHz_[static_cast<std::size_t>(pair)], rate_, nx, ny);
          x = switchBlend(x, nx, sin_);
          y = switchBlend(y, ny, sin_);
        }
      }
    }
    /* Orbit on the pair (1 Dec), in Mono and Dyad, after Spin's place: its
       ring added at the note's pitch, faded in and out as Spin is. The pair
       here is whatever this rack is given - the drawn pair, the heard one -
       so in Dyad its directions are the Phase's and the Width's, which a
       voice's full quarter turn is not: Poly's voices read that. */
    {
      double& oin = u.obIn[static_cast<std::size_t>(pair)];
      auto& ob = u.orbit[static_cast<std::size_t>(pair)];
      if (!s.orbitSum && oin == 0) u.mallet[static_cast<std::size_t>(pair)].age = -1;  // never struck late, as a voice is not
      if (s.orbitSum || oin > 0) {
        if (s.orbitSum && oin == 0) ob.clear();
        oin = s.orbitSum ? std::fmin(1.0, oin + switchStep_) : std::fmax(0.0, oin - switchStep_);
        if (oin > 0) {
          const auto p = static_cast<std::size_t>(pair);
          const Cplx z = orbitStrike(s.orbit, u.mallet[p], rate_, notePhase_[p], noteHz_[p], noteAmp_[p], Cplx(x, y));
          const Cplx ring = orbitRing(s.orbit, ob, noteHz_[p], rate_, z);
          const double dry = 1 - oin * (1 - ob.trim);
          x = dry * x + oin * ring.real(); y = dry * y + oin * ring.imag();
        }
      }
    }
    if (s.turn != 0) {
      const double tx = x * s.tc - y * s.ts;
      y = x * s.ts + y * s.tc; x = tx;
    }
  }

  /* The EQ (17 Nov): the same three bands on both channels, so a line stays
     a line: an EQ alike on X and Y changes the figure's size along its length
     with frequency and never opens it. A band at nought is skipped, so an EQ
     switched off is not in the sum at all; a band coming back in starts from
     silence, as a module switched on does. */
  static void eqStep(EqPass& p, const Time& T, double& x, double& y) {
    runs(p, [&] { for (auto& st : p.eqL) st.fill(0); for (auto& st : p.eqR) st.fill(0); p.eqWas = 0; });
    if (const int fresh = T.eqBands & ~p.eqWas) {
      for (std::size_t k = 0; k < 5; k++)
        if (fresh & (1 << k)) { p.eqL[k].fill(0); p.eqR[k].fill(0); }
    }
    p.eqWas = T.eqBands;
    // The three bands in the order they always ran, then the two cuts (23 Nov), so the three alone are the old sum to the bit.
    for (std::size_t k = 0; k < 5; k++) {
      if (!(T.eqBands & (1 << k))) continue;
      x = eqBiquad(T.eqC[k], p.eqL[k], x);
      y = eqBiquad(T.eqC[k], p.eqR[k], y);
    }
  }

  static void phaserStep(PhaserPass& p, const Time& T, double& x, double& y) {
    const PlaneTimeTone& t = *T.t;
    runs(p, [&] { p.ps.fill(0); p.pl = 0; p.pr = 0; });
    const double fb = std::fmax(0.0, std::fmin(kPhaserFeedbackMax, t.phaserFeedback));
    const double wl = allpassChain(p.ps, 0, T.aL, x + fb * p.pl);
    const double wr = allpassChain(p.ps, 2 * kPhaserStages, T.aR, y + fb * p.pr);
    p.pl = wl; p.pr = wr;
    const double m = T.ph;
    x = x * (1 - m / 2) + wl * m / 2; y = y * (1 - m / 2) + wr * m / 2;
  }

  void chorusStep(ChorusPass& p, const Time& T, double& x, double& y) {
    const PlaneTimeTone& t = *T.t;
    runs(p, [&] { std::fill(p.cl.begin(), p.cl.end(), 0.0f); std::fill(p.cr.begin(), p.cr.end(), 0.0f); p.drift.clear(); });
    /* The mode changed while the module runs (1 Dec): the one coming in
       starts from silence, as a module switched on does, rather than
       from what its lines held when it was last chosen. */
    if (t.chorusDrift != p.chDrift) {
      p.chDrift = t.chorusDrift;
      if (p.chDrift) p.drift.clear();
      else { std::fill(p.cl.begin(), p.cl.end(), 0.0f); std::fill(p.cr.begin(), p.cr.end(), 0.0f); }
    }
    if (p.chDrift) { driftStep(t.drift(), p.drift, rate_, x, y); return; }
    const double base = t.chorusMs * rate_ / 1000, depth = t.chorusDepthMs * rate_ / 1000;
    const double lim = chorusMax_ - 3;
    const double wl = readLine(p.cl, p.cw, std::fmax(1.0, std::fmin(lim, base + depth * T.sin)), chorusMax_);
    const double wr = readLine(p.cr, p.cw, std::fmax(1.0, std::fmin(lim, base + depth * T.cos)), chorusMax_);
    const double fb = std::fmax(0.0, std::fmin(0.9, t.chorusFeedback));
    p.cl[static_cast<std::size_t>(p.cw)] = static_cast<float>(x + fb * wl);
    p.cr[static_cast<std::size_t>(p.cw)] = static_cast<float>(y + fb * wr);
    p.cw = p.cw + 1 == chorusMax_ ? 0 : p.cw + 1;
    const double m = t.chorusMix;
    x = x * (1 - m / 2) + wl * m / 2; y = y * (1 - m / 2) + wr * m / 2;
  }

  static constexpr double kDelayInMs = 5;  // how long a restarted line's input takes to fade in
  void delayStep(DelayPass& p, const Time& T, double& x, double& y) {
    const PlaneTimeTone& t = *T.t;
    runs(p, [&] {
      std::fill(p.dl.begin(), p.dl.end(), 0.0f); std::fill(p.dr.begin(), p.dr.end(), 0.0f);
      p.dNow = -1; p.tl = 0; p.tr = 0; p.hl = 0; p.hr = 0; p.wph = 0;
      p.rs.clear(); p.pf = PhosphorFade();
      /* Switched on again under a sound already playing (18 Dec), the line
         started from silence took the sound in at full in one sample, and its
         first repeat was that step, heard a delay later: the Picture amount
         leaving nought switched the echo on, and 375 ms on a held chord
         clicked (core/tests/pieces/picturegrade.py). So a line started after
         the rack's first block fades what it writes in over kDelayInMs. Not
         in that first block, before which nothing played, so a
         sound that has its delay from the beginning is as it was to the bit. */
      p.in = blocks_ > 1 ? 0 : 1;
    });
    const double want = std::fmax(1.0, std::fmin(static_cast<double>(delayMax_ - 3), T.echoMs * rate_ / 1000));
    p.dNow = p.dNow < 0 ? want : p.dNow + (want - p.dNow) * delayGlide_;
    // Wow: half a hertz, two milliseconds either side at the most, as the page's.
    double at = p.dNow;
    if (t.delayWow > 0) {
      p.wph += kTwoPi * 0.5 / rate_;
      if (p.wph >= kTwoPi) p.wph -= kTwoPi;
      at = std::fmax(1.0, std::fmin(static_cast<double>(delayMax_ - 3),
                                    at + std::fmin(1.0, t.delayWow) * (0.002 * rate_) * std::sin(p.wph)));
    }
    double echoL = readLine(p.dl, p.dw, at, delayMax_);
    double echoR = readLine(p.dr, p.dw, at, delayMax_);
    // Tone and low cut in the loop, skipped open and off, as the page's.
    if (T.toneA > 0) { p.tl += T.toneA * (echoL - p.tl); p.tr += T.toneA * (echoR - p.tr); echoL = p.tl; echoR = p.tr; }
    if (T.cutA > 0) { p.hl += T.cutA * (echoL - p.hl); p.hr += T.cutA * (echoR - p.hr); echoL -= p.hl; echoR -= p.hr; }
    // Their states held off the subnormals a silence would decay them through (10 Dec), as every other one-pole here is.
    for (double* v : { &p.tl, &p.tr, &p.hl, &p.hr }) if (std::fabs(*v) < 1e-30) *v = 0;
    /* Shift each repeat (1 Dec), before it is heard and fed back; not run
       at all at nought and faded out, so the old Delay is the same to the bit. */
    p.rs.step(t.delayShiftHz, rate_, switchStep_, echoL, echoR);
    double fb = std::fmax(0.0, std::fmin(0.9, t.delayFeedback));
    // Phosphor (1 Dec): a loud repeat's feedback cut back hard, a faint one's barely; Even is the Feedback as it was.
    if (t.delayPhosphor) fb = p.pf.feedback(fb, echoL, echoR, rate_);
    else p.pf.env = 0;
    const auto w = static_cast<std::size_t>(p.dw);
    double inX = x, inY = y;
    if (p.in < 1) { p.in = std::fmin(1.0, p.in + 1000 / (kDelayInMs * rate_)); inX *= p.in; inY *= p.in; }
    if (t.delayPingPong) { p.dl[w] = static_cast<float>(inX + fb * echoR); p.dr[w] = static_cast<float>(inY + fb * echoL); }
    else { p.dl[w] = static_cast<float>(inX + fb * echoL); p.dr[w] = static_cast<float>(inY + fb * echoR); }
    p.dw = p.dw + 1 == delayMax_ ? 0 : p.dw + 1;
    // Width on what is heard and drawn only; one skipped, as the page's.
    const double wide = std::fmax(0.0, std::fmin(2.0, t.delayWidth));
    if (wide != 1) {
      const double mid = (echoL + echoR) / 2, side = (echoL - echoR) / 2 * wide;
      echoL = mid + side; echoR = mid - side;
    }
    x += T.echo * echoL; y += T.echo * echoR;
  }

  void reverbStep(ReverbPass& p, const Time& T, double& x, double& y) {
    runs(p, [&] {
      for (auto* c : { &p.rvx, &p.rvy }) {
        std::fill(c->pre.begin(), c->pre.end(), 0.0);
        for (auto& buf : c->ap) std::fill(buf.begin(), buf.end(), 0.0);
        for (auto& line : c->lines) std::fill(line.begin(), line.end(), 0.0);
        c->damp.fill(0);
      }
    });
    reverbChannel(p.rvx, T, x);
    reverbChannel(p.rvy, T, y);
    double wx = 0, wy = 0;
    for (std::size_t i = 0; i < kReverbLines; i++) {
      wx += kReverbRowA[i] * p.rvx.outs[i];
      wy += (T.revC * kReverbRowA[i] + T.revS * kReverbRowB[i]) * p.rvy.outs[i];
    }
    const double out = T.rev / std::sqrt(static_cast<double>(kReverbLines));
    x = x + out * wx; y = y + out * wy;
  }

  double rate_;
  OrbitSettings malletAtRate_;  // the Mallet's lengths and sum at that rate, and nothing else of it read (shapeSet)
  int reverbPreMax_;
  std::array<int, kReverbLines> reverbLen_ {};
  std::array<int, kReverbDiffusers> reverbDiffuseLen_ {};
  bool reverbRouted_ = false;
  int delayMax_, chorusMax_;
  double delayGlide_, phaserTop_;
  bool phaserRouted_ = false;  // a routing on the phaser's amount runs it at nought, as the echo's does
  int blocks_ = 0;  // the blocks set up, counted to two: one is the first, before which nothing played
  bool spaceRouted_ = false;   // and one on Space's Turn runs Space at rest
  std::vector<double> taps2_, taps4_;
  // The order, by place, and which places are in it.
  // The order by slot, which slots are in it, and what stands in each (R4).
  std::array<int, kRackSlots> order_ {};
  int count_ = 0;
  std::array<bool, kRackSlots> in_ {};
  std::array<int, kRackSlots> kindAt_ {}, numberAt_ {};
  std::array<int, kRackPlaces> wanting_ {};
  int factor_ = 0;
  double switchStep_ = 1;
  int switchPrime_ = 0;
  // Each time stage's state for each pair: an instance's (R1, one a type).
  // Each type's banks, and the one standing in each slot (none for a slot of another type, or one waiting).
  Stores* stores_ = nullptr;
  Holding<SpaceBank> space_;
  Holding<EqBank> eq_;
  Holding<PhaserBank> phaser_;
  Holding<ChorusBank> chorus_;
  Holding<DelayBank> delay_;
  Holding<ReverbBank> reverb_;
  Holding<RotaryBank> rotary_;
  std::array<SpaceBank*, kRackSlots> spaceAt_ {};
  std::array<EqBank*, kRackSlots> eqAt_ {};
  std::array<PhaserBank*, kRackSlots> phaserAt_ {};
  std::array<ChorusBank*, kRackSlots> chorusAt_ {};
  std::array<DelayBank*, kRackSlots> delayAt_ {};
  std::array<ReverbBank*, kRackSlots> reverbAt_ {};
  std::array<RotaryBank*, kRackSlots> rotaryAt_ {};
  RotaryConst rotaryConst_;  // the Rotary's constants at the rack's rate, every instance's
  const PlaneLayerTone* extraA_ = nullptr;
  const PlaneLayerTone* extraB_ = nullptr;
  bool driftOn_ = false, shiftOn_ = false, phosphorOn_ = false;
  std::array<int, kRackPlaces> extraUnits_ {}, ownUnits_ {};
  int extraDrift_ = 0, extraShift_ = 0, extraPhosphor_ = 0;
  bool extrasOn_ = false;
  bool linearOn_ = false, nonlinearOn_ = false, timeOn_ = false, ownB_ = false, turnRoutedB_ = false, spinOn_ = false;
  // The note Spin follows on each pair here (1 Dec), one for every Plane.
  std::array<double, 2> noteHz_ { 220, 220 };
  bool orbitOn_ = false;
  // And the note's phase and level an Orbit's Mallet follows on each pair (setNoteStrike).
  std::array<double, 2> notePhase_ {}, noteAmp_ {};
  int timeOwnB_ = 0;        // B's own time modules in force, by place
  double turnB_ = 0;
  /* Each Plane's own (R5, 3 Dec): its shape for each hand and whether B has
     its own, and its state on each pair - the non-linear stage's oversampler
     and crossfade, Spin's and Orbit's instances, their fades and the Mallet.
     Until R5 the one Plane's were the rack's own members; the first-made's
     are unit 0 now, field for field, so its arithmetic is what it was. A
     further Plane's unit is one of the three after it, given by setOrder as
     a module's bank is, and its state moved with it by its type and number.
     Fixed arrays of plain values, so a new order allocates nothing. */
  std::array<PlaneUnit, kRackPlanes> units_, scratchUnits_;
  std::array<int, kRackSlots> unitAt_ {};     // a Plane's slot's unit
  std::array<int, kRackPlanes> unitFrom_ {};  // where each unit's state came from at the last order: its old unit, or -1 new
  std::array<int, kRackPlanes> unitOrder_ {}; // the units in the rack's order, and how many
  int unitCount_ = 0;
  // What the further Planes on the pairs cost the governor (R5): how many run the bend, Spin and Orbit here.
  int extraPlaneBend_ = 0, extraPlaneSpin_ = 0, extraPlaneOrbit_ = 0;
  const Shape* cur_ = &units_[0].A;
  // Each slot's state of its module, each hand's; and room to move them in when the order is set, kept so nothing is allocated then.
  std::array<Time, kRackSlots> timeA_, timeB_, scratchA_, scratchB_;
};

}  // namespace scope
