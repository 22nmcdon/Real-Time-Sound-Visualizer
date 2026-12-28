// The generator, ported from `makeGeneratorCore` in web/scope.html: the
// per-sample loop that makes the waveform's pair - the dyad, or the chord on
// one layer or two - through the routings, the governor, the plane and the
// score's voices, and the calls the worklet makes of it. (The drawings - the
// pendulums, the figures, the solids and the second generator - went in G2,
// 9 Nov: the owner did not miss them.) It is held to the page's own `makeGeneratorCore` whole,
// driven through the same calls, by core/tests/core_tests.py.
//
// The pieces it is made of are ported and held to the page one at a time in
// the headers it includes; this file is the order they are called in, which
// is the page's line for line. Where the JavaScript explains why, the
// explanation is there.
//
// What differs from the page, and why, so nobody goes looking:
//
// - The page's tone is a JavaScript object written by name, and holds whatever
//   it is handed. Here it is two structs and `set` is typed: a number, a word,
//   or one of the structured fields (the bars, the chord, a drawn cycle),
//   each with its own call. A field the page would take but
//   never reads is ignored rather than kept.
// - The routings' accumulator is a Float32Array in the page, so it is `float`
//   here and every sum into it is rounded as the page rounds it. It is made at
//   least as long as the slots the loop reads, so a core asked for fewer
//   slots than that reads nought from the ones it lacks, which is what the
//   page's `|| 0` gives for most of them; the page reads `undefined` from the
//   seven it does not guard, and no caller makes a core that small.
// - The outputs are float, as an AudioWorklet's are, and the loop reads its
//   own picture back from them as the page does - the heard pair sees the
//   picture as rounded, not as computed.

#pragma once

#include <array>
#include <cmath>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "scope/envelope.h"
#include "scope/lfo.h"
#include "scope/noise.h"
#include "scope/osc.h"
#include "scope/plane.h"
#include "scope/scan.h"
#include "scope/voice.h"
#include "scope/voices.h"
#include "scope/wave.h"

namespace scope {

// Where each destination sits in the routings' accumulator: GEN_DESTS's slots.
// The drawings' went in G2 and their slots are left empty rather than the
// rest renumbered: the page's GEN_DESTS and this share the numbers, and an
// off-by-one between them would be silent. Nothing writes or reads 4, 5, 6
// (the figure's detail, the solid's spin rate and perspective), 26 (the
// pendulums' energy) or 29 to 31 (the solid's three spins).
namespace slot {
constexpr int Freq = 0, Amp = 1, Phase = 2, Ratio = 3;
constexpr int Drawbar = 7, Morph = Drawbar + 9, Radius = Morph + 1, Twist = Radius + 1, Fm = Twist + 1, Sync = Fm + 1;
constexpr int Drive = Sync + 1, Fold = Drive + 1, Vcf = Fold + 1, Echo = Vcf + 1, EchoTime = Echo + 1;
constexpr int Width = EchoTime + 2, Table = Width + 1;
constexpr int Turn = Table + 4;  // layer B's turn, after the solid's three spins that were
constexpr int Bend = Turn + 1, BendAt = Bend + 1;  // the voice's bend and where it centres
constexpr int Phaser = BendAt + 1;  // the phaser's amount (P8e)
constexpr int DelayTone = Phaser + 1;  // the delay's tone (8 Nov)
constexpr int Reverb = DelayTone + 1, ReverbSize = Reverb + 1, ReverbTone = ReverbSize + 1;  // P9
constexpr int SpaceTurn = ReverbTone + 1;  // Space's Turn (30 Nov), both hands'
/* The rack's (free-rack R1, 1 Dec): four slots a place of the rack's
   instance table, after every slot there was, a routing's destination
   `fx.<instance>.<param>` landing in its instance's place (setup.h's
   kRackDestParams gives each param's slot within it). The eleven slots that
   were a module's - the radius, twist and B's turn, the echo, its time and
   tone, the phaser, the reverb's three and Space's turn - are left where
   they were, unnumbered rather than renumbered, as the drawings' were in G2:
   nothing writes or reads them now. Since R4 a place of the table is a
   slot (rack_places.h): the types' own seven first, so their slots are R1's,
   then one for every further module a rack may hold. */
constexpr int RackFirst = SpaceTurn + 1;
constexpr int Used = RackFirst + 4 * kRackSlots;  // the slots the loop reads
constexpr int rack(int place, int param) { return RackFirst + 4 * place + param; }
// Held where they were before G2 emptied the drawings' slots between them.
static_assert(Drawbar == 7 && EchoTime == 25 && Width == 27 && Table == 28 && Turn == 32 && SpaceTurn == 40 && RackFirst == 41,
              "a slot moved: the page's GEN_DESTS numbers them too");
}  // namespace slot

// A layer's own tone: the voice, its level and two envelopes, its bars and
// its chord. Layer B is one of these and nothing else.
struct LayerSettings : LayerTone {
  std::string shapeName = "harmonic";  // as the page names it, for the tables and the costs
  std::string subShapeName = "square";  // as given: a menu with nothing chosen gives ""
  std::array<double, 9> bars { 0, 0, 8, 7, 4, 0, 0, 0, 0 };
  std::optional<std::vector<NoteWant>> voices;  // none is no chord
  // The drawn envelopes' shapes as given (18 Nov): the face's text, which the tone's parsed shapes are.
  std::string envShapeText, fShapeText;
  LayerSettings() {
    envShapeText.reserve(600); fShapeText.reserve(600);
    amp = 0.55; unisonCents = 12; morph = 1.5;
    env = { 8, 120, 0.7, 180 };
    fenv = { 5, 300, 0.3, 300 };
  }
};

// Layer B's: the voice, and each rack module of its own in force while its
// place's bit is set in `own` (1 << place, rack_places.h: the Plane 1, Space 2,
// the EQ 4, the phaser 8, the chorus 16, the delay 32, the reverb 64, the
// Rotary 128), with
// `planeTurn` its turn in radians, B's alone. Until the free rack's R1 the
// Plane's was `planeOwn` and the others' bits of `timeOwn` (G6, the page's
// TIME_OWN), one switch with the plane's until each module had its own link.
struct LayerBSettings : LayerSettings, PlaneLayerTone {
  int own = 0;
  double planeTurn = 0;
};

// Layer A's tone, which is also the page's: everything but the voice.
struct Tone : LayerSettings, PlaneTone {
  double freq = 220;
  int interval = 0;
  double octaves = 0;
  bool just = true;
  double phase = kPi / 2;
  double pitchBend = 0, vibrato = 0;  // the keyboard's, in semitones (6 Nov): see the page's tone
  // The Envelope card's own (8 Nov), whether env.note reads it, and its four times.
  bool menvOwn = false;
  bool menvEvery = false;  // once a phrase, or again on every note, as the page's
  EnvelopeTone menv { 10, 300, 0.5, 400 };
  std::string menvShapeText;
  double inputMode = 0, inputDepth = 0.5;
  std::shared_ptr<const CycleTables> cycle;
  std::shared_ptr<const std::vector<CycleTables>> wavetable;
  double shapeOS = 2, glideMs = 0;
  int qMask = 0;
  double qGlideMs = 0;
  double scoreDecayMs = 400, scoreLevel = 0.4;
  // The master Output (G7), as a gain on what is heard alone: the page's tone says why.
  double output = 1;
  /* The master Width (12 Nov), on what is heard alone: since 16 Nov each
     note's own, nought every note the same in both ears and one each its own
     quarter turn (`sound` and the Dyad's heard voices say how). */
  double stereoWidth = 0.5;  // half, the owner's default (17 Nov)
  /* What the Width applies to (16 Nov, the owner's): what you hear alone, as
     above, or what is drawn too - then the screen draws the heard mix, the
     speakers are the screen again, the effects run once, and the Width the
     mix is made at is the sound's own, `drawnWidth`, stored with the setup
     (soundWidth), where `stereoWidth` is the player's and is no setup's. */
  bool widthDrawn = false;
  double drawnWidth = 0.5;
  // How long a stage switched in or out mid-sound crossfades, in ms (the page's tone says why).
  double switchMs = kSwitchMs;
  // How many samples a held route's change is walked over (the page's tone's heldRamp, which says why).
  double heldRamp = 128;
};

// A routing, as `setRoutes` copies one: an LFO's index or a held value.
struct Route {
  int index = -1;  // the LFO it reads; -1 is the held value
  double held = 0, heldB = 0;
  int slot = 0;
  double amount = 0, amountB = 0;
  bool unipolar = false;
  bool loop = false;  // the picture's pushes into one slot, combined: glided at the destination
  /* Whether the route can move each hand at all (7 Dec): a depth on it, or on
     one of the loop's parts, that is not nought for that hand. What switches
     a stage in for a hand - its shaper - asks this, not whether the route
     exists: with the lower hand's Picture above nought and the upper's at
     nought, the upper hand's shaper came in on a push that was nought for
     it, and its sound moved (the oversampler's delay; the layering study
     read 1.2 dB on its piano). True for a route that does not say. */
  bool reachA = true, reachB = true;
};

// LOOP_GLIDE_MS: how long the picture's pushes take to arrive, the page's tone says why.
constexpr double kLoopGlideMs = 20;
// Whether the held routes' walk is a smooth step rather than a straight line (Generator::sumRoutes says why).
constexpr bool kHeldSmooth = true;

// S10's report of the last block.
struct Budget {
  double units = 0;
  std::array<int, 2> asked { 1, 1 }, unison { 1, 1 };
  int askedFactor = 2, factor = 2, silenced = 0;
  /* Each note (30 Nov): whether a hand bends each note, and whether the
     governor has stepped that bend down to the base rate - the first thing it
     gives up, before a copy or a voice - which the Plane's line says. */
  bool eachAsked = false, eachLate = false;
  // Orbit's bank stepped down to its first four harmonics (1 Dec), which the Plane's line says.
  bool orbitThin = false;
};

class Generator {
 public:
  static constexpr double kVoiceBudget = 350;
  // What a copy's Scan read costs the model, in its units (voiceCost says how it was fitted).
  static constexpr double kScanCopyCost = 3.5;
  /* What Each note's bend costs a voice (30 Nov), at 2x, 4x and stepped down
     to the base rate (or set to 1x), and the level match's base-rate bend a
     hand: timed natively by core/tests/pieces/budget.py's Each note cases on
     a chord of four and of eight, the plane's own passes it saves counted
     back in, and set at the dear end, as the other terms are - 25 to 27 a
     voice at 2x, 49 at 4x, 5.8 at the base rate. So stepping down saves
     about four fifths, not the nine tenths a bare bend would: a voice's ring
     reads and the fade cost the same at either rate. */
  static constexpr double kEachCost2 = 27, kEachCost4 = 52, kEachCostLate = 6, kEachMatchCost = 3.3;
  static constexpr double kEachFollowMs = 250;
  /* What Spin costs a voice, or a pass of it on a pair (1 Dec): timed
     natively as the Each note terms were, a saw chord of four and of eight in
     two hands with Spin on each note and on the pairs in hertz, against the
     same chord bare, in units of the Plane's own pass at 2x (30): 5.9 a voice
     and 6.6 to 7.2 a pass, three runs each; set at the dear end. The
     prototypes' bench read 7 for the four-section pair and 9 for the six. */
  static constexpr double kSpinCost = 8;
  /* What Orbit costs a voice or a pass (1 Dec): the bank of eight, and the
     bank stepped down to four (the one pair went with the two knobs, the same
     day). Timed as kSpinCost was, a saw
     chord of four and of eight in two hands, five rounds each case beside the
     bare chord and the Plane's own pass: the pair 7 to 9.5 a voice (median
     8), the bank 35 to 50 on four notes (median 36), and on eight, which the
     governor had stepped down, 16.5 to 18 (median 17). Set at the dear end,
     as the other terms are; the prototypes' bench read 7 and 36. */
  /* What the Chorus's Drift, the Delay's shift and its Phosphor fade cost a
     pass (1 Dec, drift.h): each runs once a pair, on the mix, never a voice,
     so it is counted and nothing is stepped down for it. Timed as budget.py
     times, every case once a round in eleven rounds, each in a turned order,
     against the same round's chord, a saw chord of four in units of the
     Plane's own pass at 2x (30): Drift over the Chorus 18 to 18.7 a pass at
     six copies with Wander (its dear end; 14 at four, still), the shift over
     the Delay 8 to 8.3, Phosphor 0.9 to 1.3, three runs each. Set at the
     dear end, as the other terms are. Drift was 40 until each copy's rate
     was set every 16 samples rather than every one (drift.h says why). */
  static constexpr double kDriftCost = 20, kShiftCost = 9, kPhosphorCost = 2;
  static constexpr double kOrbitBankCost = 40, kOrbitBankThinCost = 20;
  /* The rack's terms (4 Dec). What it does once a rack a sample - the drawn
     rack and the heard, whatever the hands - and what it does to each pair
     through it, once a pass: its running cost while any module but a Plane
     runs, each module's tick (its sweep, its coefficients, Rack::tick) and
     each module's step on a pair (Rack::step), the first-made of each type
     by its type's terms and every further one by a further module's, which
     measured dearer, with the Drift, shift and Phosphor terms a
     pass as before (rack_places.h says how each was measured). The ticks
     are paid once a hand while the upper hand has any of the rack its own,
     since every module then ticks twice. Until 4 Dec the first-made were one
     lump of 5.3 a pass while any of them ran, which one of each costs about
     ten times over, so a heavy rack ran past the budget with the governor
     content (the owner's dropouts in Logic). */
  double rackTickCost() const {
    double c = 0;
    for (int k = 0; k < kRackPlaces; k++) c += plane_.ownUnits(k) * kRackTick[k] + plane_.extraUnits(k) * kRackFurtherTick[k];
    return (plane_.rackRuns() ? kRackRunCost : 0) + (plane_.ticksTwice() ? 2 : 1) * c;
  }
  double rackPairCost() const {
    double c = plane_.rackRuns() ? kRackRunPairCost : 0;
    for (int k = 0; k < kRackPlaces; k++) c += plane_.ownUnits(k) * kRackPair[k] + plane_.extraUnits(k) * kRackFurtherPair[k];
    return c + plane_.extraDrift() * kDriftCost + plane_.extraShift() * kShiftCost + plane_.extraPhosphor() * kPhosphorCost;
  }
  // Every key a pedal can hold, and the tails let ring past them: more is made room for as it comes.
  static constexpr std::size_t kVoicesKept = 128 + 2 * kPolyTails;  // and as many again fading out (reconcileVoices)

  Generator(double rate, int slots, std::vector<Lfo>& lfos, std::uint32_t seed = 1)
      : rate_(rate), slots_(slots), lfos_(lfos), random_(seed),
        genMod_(static_cast<std::size_t>(std::max(slots, slot::Used)), 0.0f), genModB_(genMod_),
        loopNow_(genMod_.size(), 0.0), loopNowB_(genMod_.size(), 0.0), loopTo_(genMod_.size(), 0.0), loopToB_(genMod_.size(), 0.0),
        loopOn_(genMod_.size(), 0), loopSeen_(genMod_.size(), 0),
        heldNow_(genMod_.size(), 0.0), heldNowB_(genMod_.size(), 0.0), heldTo_(genMod_.size(), 0.0), heldToB_(genMod_.size(), 0.0),
        heldFrom_(genMod_.size(), 0.0), heldFromB_(genMod_.size(), 0.0), heldMoving_(genMod_.size(), 0),
        env_(rate, a_.env), fenv_(rate, a_.fenv), menv_(rate, a_.menv), plane_(rate), planeH_(rate), ctx_(rate),
        scoreAttack_(1 / std::max(1.0, jsRound(0.002 * rate))),
        shapeL_(2, ctx_.taps2), shapeR_(2, ctx_.taps2),
        noiseL_(random_), noiseR_(random_) {
    ctx_.random = &random_;
    loopLive_.reserve(genMod_.size());  // filled on the audio thread (loopGlideStart), so made room for here
    // Room for a held chord and its tails in each layer, so a note born does not move the list (G8).
    voices_.reserve(kVoicesKept);
    voicesB_.reserve(kVoicesKept);
    fenv_.reset(0);
    menv_.reset(0);
    barsA_.at.fill(-1); barsB_.at.fill(-1);
    plane_.setExtraTones(extraA_.data(), extraB_.data());
    planeH_.setExtraTones(extraA_.data(), extraB_.data());
  }
  Generator(const Generator&) = delete;
  Generator& operator=(const Generator&) = delete;

  Tone& tone() { return a_; }
  const Tone& tone() const { return a_; }
  LayerBSettings& toneB() { return b_; }
  const LayerBSettings& toneB() const { return b_; }

  // --- the page's `set`, by kind of value -----------------------------------

  void set(std::string_view field, double value, int layer = 0) {
    LayerSettings& t = layer == 1 ? static_cast<LayerSettings&>(b_) : a_;
    if (setLayerNumber(t, field, value)) return;
    if (layer == 1) {
      if (setPlaneShape(b_, field, value) || setPlaneTime(b_, field, value)) return;
      if (field == "planeTurn") b_.planeTurn = value;
      // B's own modules by place (R1): a mask, and anything that is not a number is none.
      else if (field == "own") b_.own = std::isfinite(value) ? static_cast<int>(value) & ((1 << kRackSlots) - 1) : 0;
      /* The page's own names for them before R1, which the recorded runs
         (core/tests/golden) still call: the Plane's own as a switch, the time
         modules' as TIME_OWN's bits (1 the phaser, 2 the chorus, 4 the delay,
         8 the reverb, 16 the EQ, 32 Space), each onto its place's bit. */
      else if (field == "planeOwn") b_.own = (b_.own & ~(1 << kRackPlane)) | (value != 0 ? 1 << kRackPlane : 0);
      else if (field == "timeOwn") b_.own = (b_.own & (1 << kRackPlane)) | ownOfTimeOwn(std::isfinite(value) ? static_cast<int>(value) : 0);
      // One order for both hands since R1; B's own call, which restore always made the same as A's, changes nothing.
      else if (field == "fxOrder") {}
      return;
    }
    Tone& a = a_;
    if (setPlaneShape(a, field, value) || setPlaneTime(a, field, value)) return;
    /* The page's old order call (F5b), an index into kFxOrders, which the
       recorded runs still make: the rack's phaser, chorus and delay put in
       that order where they stand. */
    if (field == "fxOrder") { setFxOrder(std::isfinite(value) ? static_cast<int>(value) : 0); return; }
    if (field == "freq") a.freq = value;
    else if (field == "interval") a.interval = static_cast<int>(value);
    else if (field == "octaves") a.octaves = value;
    else if (field == "just") a.just = value != 0;
    else if (field == "pitchBend") a.pitchBend = value;
    else if (field == "vibrato") a.vibrato = value;
    else if (field == "phase") a.phase = value;
    else if (field == "inputMode") a.inputMode = value;
    else if (field == "inputDepth") a.inputDepth = value;
    else if (field == "shapeOS") a.shapeOS = value;
    else if (field == "glideMs") a.glideMs = value;
    else if (field == "qMask") a.qMask = static_cast<int>(value);
    else if (field == "qGlideMs") a.qGlideMs = value;
    else if (field == "menvOwn") a.menvOwn = value != 0;
    else if (field == "menvEvery") a.menvEvery = value != 0;
    else if (field == "menvAttackMs") a.menv.attackMs = value;
    else if (field == "menvDecayMs") a.menv.decayMs = value;
    else if (field == "menvSustain") a.menv.sustain = value;
    else if (field == "menvReleaseMs") a.menv.releaseMs = value;
    else if (field == "menvDelayMs") a.menv.delayMs = value;
    else if (field == "menvHoldMs") a.menv.holdMs = value;
    else if (field == "scoreDecayMs") a.scoreDecayMs = value;
    else if (field == "scoreLevel") a.scoreLevel = value;
    else if (field == "output") a.output = value;
    else if (field == "stereoWidth") a.stereoWidth = value;
    else if (field == "widthDrawn") a.widthDrawn = value != 0;
    else if (field == "drawnWidth") a.drawnWidth = value;
    else if (field == "switchMs") a.switchMs = value;
    else if (field == "heldRamp") a.heldRamp = value;
    else if (field == "planeOS") a.planeOS = value;
  }

  void set(std::string_view field, std::string_view value, int layer = 0) {
    LayerSettings& t = layer == 1 ? static_cast<LayerSettings&>(b_) : a_;
    if (field == "shape") {
      t.noise = noiseNamed(value, t.noiseShape);
      t.shape = shapeNamed(value);
      t.shapeName = std::string(value);
      return;
    }
    if (field == "subShape") { t.subSine = value == "sine"; t.subShapeName = std::string(value); return; }
    /* The drawn envelopes' shapes (18 Nov): parsed into the tone the voices
       read, and kept as given for the face. One that does not read plays the
       old envelope (mseg_shape.h). */
    if (field == "envShape") { t.env.shape.assign(value); t.envShapeText.assign(value.data(), value.size()); return; }
    if (field == "fShape") { t.fenv.shape.assign(value); t.fShapeText.assign(value.data(), value.size()); return; }
    if (field == "menvShape" && layer == 0) { a_.menv.shape.assign(value); a_.menvShapeText.assign(value.data(), value.size()); return; }
  }

  // Copied and clamped; the page ignores a registration that is not nine.
  void setBars(const std::vector<double>& value, int layer = 0) { setBars(value.data(), value.size(), layer); }
  void setBars(const double* value, std::size_t n, int layer = 0) {
    if (n != 9) return;
    LayerSettings& t = layer == 1 ? static_cast<LayerSettings&>(b_) : a_;
    for (std::size_t k = 0; k < 9; k++) {
      const double v = std::isnan(value[k]) ? 0 : value[k];
      t.bars[k] = std::fmax(0.0, std::fmin(8.0, v));
    }
  }
  void setCycle(std::shared_ptr<const CycleTables> c) { a_.cycle = std::move(c); }
  void setWavetable(std::shared_ptr<const std::vector<CycleTables>> w) { a_.wavetable = std::move(w); }
  /* Scan's latest table for a layer, taken at the next tick (the page's
     `scanTable`). Not owned: the caller keeps it alive while it is this, or
     the one the layer is fading from or to (`scanPrev`, `scanNext`), which is
     what ScanTables is for. */
  void setScanTable(const CycleTables* table, int layer = 0) { (layer == 1 ? b_.scanTable : a_.scanTable) = table; }
  const CycleTables* scanTable(int layer) const { return layer == 1 ? b_.scanTable : a_.scanTable; }
  const CycleTables* scanPrev(int layer) const { return layer == 1 ? vxB_.scanPrev : vxA_.scanPrev; }
  const CycleTables* scanNext(int layer) const { return layer == 1 ? vxB_.scanNext : vxA_.scanNext; }

  // The chord: a list of notes, or none for no chord on that layer.
  void setVoices(const std::vector<NoteWant>* list, int layer = 0) {
    if (hushing()) hushed();
    LayerSettings& t = layer == 1 ? static_cast<LayerSettings&>(b_) : a_;
    if (list == nullptr) t.voices.reset(); else t.voices = *list;
    const int before = ctx_.births, againBefore = ctx_.restrikes;
    reconcileVoices(layer == 1 ? voicesB_ : voices_, t.voices ? &*t.voices : nullptr, t, glideFrom_[layer == 1 ? 1 : 0], ctx_);
    for (const auto& v : layer == 1 ? voicesB_ : voices_)
      if (v.born > before || v.restruck > againBefore) struck_[layer == 1 ? 1 : 0] = v.fenv.velocity();
    bool held = false;
    for (const auto& v : voices_) held = held || v.held;
    for (const auto& v : voicesB_) held = held || v.held;
    menvGate(held);
  }

  // Copied into the room the last list left, and the held routes' sums aimed at (the page's setRoutes).
  void setRoutes(const std::vector<Route>& list) {
    routes_ = list;
    heldAim();
  }

  // --- the rest of the worklet's calls --------------------------------------

  // The next block's input, or none.
  void setInput(const float* samples, int length) { inBuf_ = samples; inLen_ = samples ? length : 0; }

  void strike(double hz, double velocity) {
    ScoreVoice* pick = &score_[0];
    for (auto& v : score_) {
      if (v.env == 0) { pick = &v; break; }
      if (v.age > pick->age) pick = &v;
    }
    pick->hz = hz; pick->vel = std::fmax(0.0, std::fmin(1.0, velocity)); pick->attacking = true; pick->age = 0;
    scoreStruck_ = 1;
  }

  /* The page's genReswing, which restore still calls: the pair's phases
     back to nought and the voice's copies with them. Named for the
     pendulums it struck until G2; what is left of it is the waveform's. */
  void reswing() {
    phaseL_ = 0; phaseR_ = 0;
    oscL_.n = 0; oscR_.n = 0;
    // And the dyad's heard voices' (16 Nov), or their oscillators run on where the drawn ones began again.
    for (auto& h : heardDyad_) { h.osc.n = 0; h.oscOld.n = 0; }
    oldOsc_.n = 0; handOscL_.n = 0; handOscR_.n = 0;
    handX_ = 1;
    // And what was fading or sliding: a reswing begins the pair again, with nothing of the last change in it.
    for (auto& g : ghosts_) { g.x = 1; g.now = 0; }
    handScale_ = 1; oldScale_ = 1;
    if (slewLeft_ > 0) { slewLeft_ = 0; freqNow_ = freqAim_; }  // a Glide under way is the player's, and goes on
    /* And the shapers, which ran on through the silence with the old phase in
       their history (9 Dec, the owner's: every note after a gap clicked on
       Harmonic tone in Dyad and Mono, not in Poly, and not at Picture nought).
       Beginning the phase again stepped the wave going into them, and the
       step came out the shaper's latency later - 31 samples, about 0.65 ms -
       when the amp envelope had already opened, where the fold the Picture
       pushes made it a click. They are run over the new wave's own past at
       the next sample, as a Poly voice's is (runOverPast). */
    pastDue_ = true;
  }

  /* A note struck from silence (2 Dec, the owner's, after "Harmonic tone
     still sounds different when playing a single note in Dyad vs in Poly")
     starts its phase at nought, as a Poly voice struck alone always has:
     until then Dyad's and Mono's oscillator ran on between notes, so each
     note from silence began wherever it had got to, and through the Picture
     and a fold that start was most of what told the two modes apart
     (core/tests/pieces/lonenote.py has the shares). Only from silence - the
     amp envelope idle, nothing sounding to step: a note over another, or in
     its release, keeps the phase running, as the slide below (24 Nov) needs.
     No decode pass: the old start depended on how long ago the last note
     was, which no setup could rely on. */
  void gate(bool open, double velocity) {
    if (open && (hushedFirst() || env_.stage() == Mseg::Stage::Idle)) reswing();
    const bool sounding = env_.stage() != Mseg::Stage::Idle;
    const unsigned was = env_.starts(), fwas = fenv_.starts();
    env_.gate(open, velocity); fenv_.gate(open, velocity); menvGate(open);
    if (sounding && env_.starts() != was) envSmooth_.arm(rate_);
    if (sounding && fenv_.starts() != fwas) fenvSmooth_.arm(rate_);
    if (open) struck_[0] = fenv_.velocity();
  }
  /* The velocity of each hand's newest note as its filter's envelope took it
     (23 Nov), nought before any: what the face draws the filter's sweep at,
     so the drawing says what the last note did rather than what a note at
     full velocity would. Dyad's and Mono's a legato note leaves alone, as
     the envelope does. */
  double struck(int layer) const { return struck_[layer == 1 ? 1 : 0]; }
  /* Retrigger (23 Nov): Dyad's and Mono's envelopes struck again over a held
     note, each from where it is (Mseg::restrike), as the Envelope's own does
     on Every note, so an attack climbs from the level it was at rather than
     dropping to nought. */
  void retrigger(double velocity) {
    if (!gated_) return;
    envSmooth_.arm(rate_); fenvSmooth_.arm(rate_);
    env_.restrike(velocity); fenv_.restrike(velocity);
    struck_[0] = fenv_.velocity();
  }
  /* All Sound Off (CC 120, 10 Dec): what is still sounding of the notes cut
     at once, after the keyboard has let them all go - each voice's release,
     the rings and Orbit tails let-go voices left, the dyad's ghosts, the
     amp envelope, and the score's voices - and since 16 Dec (the owner's: a
     panic means silence) the rack's tails too, the delay's repeats, the
     reverb and a Plane's ring on the pair (Rack::silence). Faded over
     kHushMs, after the rack, rather than dropped in a sample, which would
     click, and emptied at the end of the block it reaches nought in; a note
     arriving first empties it at once and plays from silence. All Notes Off
     (123) lets the notes go into their releases and leaves the tails. */
  void soundOff() {
    hushLen_ = std::max(1, static_cast<int>(std::lround(kHushMs * rate_ / 1000)));
    hushLeft_ = hushLen_;
  }
  // A key gone down: the Envelope's own, on Every note, starts its attack again from where it is.
  void noteDown() {
    if (!a_.menvEvery || !menvHeld_) return;
    menv_.reset(menv_.level());
    menv_.gate(true, 1);
  }

  /* A key gone down, for the LFOs (19 Nov): Each note starts one again on
     every key, Each phrase on a key struck with no other down, as the
     Envelope's Each phrase reckons it. */
  void lfoStrike(bool fresh) {
    for (std::size_t k = 0; k < lfos_.size(); k++) {
      Lfo& l = lfos_[k];
      if (!(l.starts == 'n' || (l.starts == 'p' && fresh))) continue;
      /* Begun again from where it was heard (8 Dec): the cycle starts afresh, and what it
         puts out is carried there over kStrikeMs (mseg.h, StrikeSmooth), since the jump from
         wherever it had got to was a step on every sounding voice it moved - 0.0014 on the
         both-ways measure in clicks.py on a tremolo and a filter sweep, against 0.0003
         running free. Poly's sounding voices took it too. */
      if (k < lfoEase_.size()) lfoEase_[k].arm(rate_);
      lfoRestart(l);
    }
  }

  void setGated(bool on) {
    if (on == gated_) return;
    gated_ = on;
    env_.reset(on ? 0 : 1);
    fenv_.reset(0);
    menv_.reset(0);
    menvHeld_ = false;
  }

  // In poly the loudest voice; otherwise the envelope, or one ungated.
  // envelopeLeading: the envelope `envelope` reads - the Envelope's own, the
  // loudest voice's, the one Mono and Dyad play - or none while nothing gates
  // it; the first of equals, as the page's.
  const Mseg* envelopeLeading() const {
    if (a_.menvOwn) return gated_ ? &menv_ : nullptr;
    if (a_.voices) {
      double most = -1;
      const Mseg* lead = nullptr;
      for (const auto& v : voices_) if (v.env.level() > most) { most = v.env.level(); lead = &v.env; }
      for (const auto& v : voicesB_) if (v.env.level() > most) { most = v.env.level(); lead = &v.env; }
      return lead;
    }
    return gated_ ? &env_ : nullptr;
  }
  double envelope() const {
    if (a_.menvOwn) return gated_ ? menv_.level() : 0;  // the Envelope card's own, as the page's
    if (a_.voices) {
      double most = 0;
      for (const auto& v : voices_) most = std::fmax(most, v.env.level());
      for (const auto& v : voicesB_) most = std::fmax(most, v.env.level());
      return most;
    }
    return gated_ ? env_.level() : 1;
  }
  /* Where the drawn envelopes are on their shapes (18 Nov), for the face's
     gold dot: the segment plus how far through its time, as one number
     (segment + progress * 0.999), or -1 while none sounds. `which` is 0 the
     amplifier's and 1 the filter's of a layer's loudest voice (Mono and Dyad
     play the one), and 2 the Envelope card's own while it has one. Held at
     the sustain point it is -(point + 2). */
  double envelopePlace(int which, int layer = 0) const {
    // Held at its sustain point, -(point + 2), so the face can tell it from the start of the segment after.
    const auto place = [](const Mseg& e) {
      return e.segment() < 0 ? -1.0 : e.holding() ? -(e.segment() + 2.0) : e.segment() + 0.999 * e.progress();
    };
    if (which == 2) return a_.menvOwn && gated_ ? place(menv_) : -1;
    if (a_.voices || b_.voices) {
      const auto& list = layer == 1 ? voicesB_ : voices_;
      const Voice* lead = nullptr;
      double most = 0;
      for (const auto& v : list) if (v.env.level() > most) { most = v.env.level(); lead = &v; }
      return lead ? place(which == 1 ? lead->fenv : lead->env) : -1;
    }
    if (!gated_ || layer == 1) return -1;
    return place(which == 1 ? fenv_ : env_);
  }
  // The stage of the envelope `envelope` reads, nought to four as Envelope::Stage
  // counts them, and its velocity: the Envelope card's dot (11 Nov), as the page's.
  int envelopeStage() const {
    const Mseg* lead = envelopeLeading();
    return lead ? static_cast<int>(lead->stage()) : 0;
  }
  double envelopeVelocity() const {
    const Mseg* lead = envelopeLeading();
    return lead ? lead->velocity() : 1;
  }
  bool gated() const { return gated_; }
  /* How late the oversampled stages put what is heard, in samples, as the
     settings stand after the last block (12 Nov): the voice's shaper, 31 at
     either factor (drivetest.py's "the voice 31 samples late"), while A's
     voice shapes or a layered B's does, and the plane's non-linear stage
     after it, 31 more. So nought, 31 or 62. What the stages are asked for,
     not where their crossfades are, and so what a host is told the sound's
     latency is once a setup has loaded (the plugin's reportLatency). A
     shaper run on only while a dropped picture push fades out (18 Dec) is
     a crossfade's, so it is not counted: the host would otherwise be told
     a latency that stands for a quarter of a second after a load. */
  int stageDelay() const {
    const bool shaped = (vxA_.shaping && shapeAskedA_) || (b_.voices.has_value() && vxB_.shaping && shapeAskedB_);
    return (shaped ? (32 * ctx_.shapeFactor - ctx_.shapeFactor) / ctx_.shapeFactor : 0) + plane_.nonlinearDelay();
  }
  double pitch() const { return lastHz_; }
  // The pitch bend where its glide has got to, in semitones: Poly's voices' own pitches leave it out (the brush, step 3).
  double bendNow() const { return bendNow_; }
  const std::vector<Voice>& voices() const { return voices_; }
  const std::vector<Voice>& voicesB() const { return voicesB_; }
  /* Painting (paint.h): the pools for the painter, which gives each voice
     its own tables, and whether their tables move on at Scan's tick. Off,
     nothing a voice holds is read, and the generator is the trace's to the
     bit. */
  std::vector<Voice>& voicesOf(int layer) { return layer == 1 ? voicesB_ : voices_; }
  void setPainting(bool on) { painting_ = on; }
  /* Mono's line and Dyad's pair as the painter sees them (step 2): whether
     the voices are Poly's, how loud the line is - its envelope while it is
     gated or letting go, nought once it has finished - and the pair's
     interval as it sounds now, one for Mono or a unison. */
  bool polyVoices() const { return a_.voices.has_value(); }
  double lineLevel() const { return env_.stage() == Mseg::Stage::Idle ? 0.0 : env_.level(); }
  double lineRatio() const { return dyadRatio_ > 0 ? dyadRatio_ : 1; }
  bool painting() const { return painting_; }
  const Budget& budget() const { return budget_; }
  // How many of Orbit's rings let go are ringing in a hand (orbit.h): for the tests.
  int orbitTails(int l) const { return orbitTails_[static_cast<std::size_t>(l & 1)].n; }
  // Where layer `l`'s voice was in its cycle at the last tick, 0 to 1, or -1 (scanHeadOf).
  double scanHead(int l) const { return scanHead_[l == 1 ? 1 : 0]; }
  static bool cutting(const Voice& v) { return v.gone || v.fade > 0; }

  /* The loop overlay's read-head (P8f): where a layer's voice was in its
     cycle at the moment its table last changed, as a fraction of a turn - the
     place round Scan's circle that sample was read from, since a table's
     index i is the reading's angle 2 pi i / n. The lowest held note's, the
     one the X lane leans onto, or the plain tone's own phase when no note
     sounds (`fallback`, NaN for B, which has none); -1 for nothing. One per
     tick, so drawn at sixty a second it is a stroboscope: it stands still
     on a note at a multiple of 60 Hz and turns at the difference otherwise,
     the voice's real phase sampled where the tables change. The page's
     `scanHeadOf`. */
  static double scanHeadOf(const std::vector<Voice>& pool, double fallback) {
    const Voice* low = nullptr;
    for (const auto& v : pool) if (!cutting(v) && v.freq > 0 && (!low || v.freq < low->freq)) low = &v;
    const double phase = low ? low->phase : fallback;
    if (std::isnan(phase)) return -1;
    const double turns = phase / kTwoPi;
    return turns - std::floor(turns);
  }

  /* The rack's order (free-rack R1), by place: restore.h hands it over from
     the setup's `rack`, between blocks; both racks, the picture's and the
     heard pair's, run it. */
  void setRack(const int* places, int n) {
    plane_.setOrder(places, n); planeH_.setOrder(places, n);
    planesFollow();
    ctx_.inRack = plane_.planeCount() > 1;
  }
  /* And by slot (R4): each module's slot, type and number, the types' own
     slots holding the first-made of each. A module new to the rack takes a
     bank warmed beforehand (warmRack) and waits without one. */
  void setRack(const Rack::Entry* entries, int n) {
    plane_.setOrder(entries, n); planeH_.setOrder(entries, n);
    // The further Planes' states where their Planes now stand (R5), with the order, never at a block's start.
    planesFollow();
    // A further Plane in the rack: a voice born from now takes its sets and is struck for them.
    ctx_.inRack = plane_.planeCount() > 1;
  }
  const Rack& rack() const { return plane_; }
  /* Banks for `count` modules of a type beyond what the racks hold, warmed
     on the calling thread (never the audio thread): two a module, one for
     each of the generator's racks. */
  void warmRack(int kind, int count) const { Rack::warm(rate_, kind, 2 * count, stores_); }
  // The instrument's own stores, which both racks take from first (plane.h's store says why).
  void useStores(Rack::Stores* stores) { stores_ = stores; plane_.useStores(stores); planeH_.useStores(stores); }
  // How many of a type wait for a bank, in either rack.
  int rackWanting(int kind) const { return std::max(plane_.wanting(kind), planeH_.wanting(kind)); }
  /* A further module's setting (R4): the field as `set` names it for a
     type's own, into the tone of the slot the module stands in, each hand's.
     A slot of the types' own is the hands' tones themselves, set by `set`. */
  void setExtra(int slot, std::string_view field, double value, int layer = 0) {
    if (slot < kRackPlaces || slot >= kRackSlots) return;
    auto& t = (layer == 1 ? extraB_ : extraA_)[static_cast<std::size_t>(slot)];
    // A further Plane's shape (R5) by the fields the first's are set by.
    if (!setPlaneTime(t, field, value)) setPlaneShape(t, field, value);
  }
  // A further module's tone back to its defaults, for one new to its slot.
  void clearExtra(int slot) {
    if (slot < kRackPlaces || slot >= kRackSlots) return;
    extraA_[static_cast<std::size_t>(slot)] = PlaneLayerTone {};
    extraB_[static_cast<std::size_t>(slot)] = PlaneLayerTone {};
  }
  const PlaneLayerTone& extraTone(int slot, int layer = 0) const {
    return (layer == 1 ? extraB_ : extraA_)[static_cast<std::size_t>(std::clamp(slot, 0, kRackSlots - 1))];
  }
  // The old `timeOwn` mask (TIME_OWN's bits) as places' bits; the Rotary's (8 Dec) the seventh, 64, as the page's HAND_SECTIONS has it.
  static int ownOfTimeOwn(int timeOwn) {
    static constexpr int kPlaceOfBit[7] = { kRackPhaser, kRackChorus, kRackDelay, kRackReverb, kRackEq, kRackSpace, kRackRotary };
    int own = 0;
    for (int k = 0; k < 7; k++) if (timeOwn & (1 << k)) own |= 1 << kPlaceOfBit[k];
    return own;
  }
  // The rack's phaser, chorus and delay in kFxOrders' order k (one it has not got is the first), where they stand.
  // (The types' own slots only: the recorded runs that call it have one of each.)
  void setFxOrder(int k) {
    const char* order = kFxOrders[k >= 0 && k < kFxOrderCount ? k : 0];
    std::array<Rack::Entry, kRackCap> entries {};
    int n = plane_.count(), three = 0;
    for (int i = 0; i < n; i++) {
      const int s = plane_.at(i);
      entries[static_cast<std::size_t>(i)] = { s, plane_.kindOf(s), plane_.numberOf(s) };
    }
    std::array<Rack::Entry, 3> found {};
    for (int i = 0; i < n; i++) {
      const auto& e = entries[static_cast<std::size_t>(i)];
      if (e.slot >= kRackPlaces || (e.kind != kRackPhaser && e.kind != kRackChorus && e.kind != kRackDelay)) continue;
      if (three < 3) found[static_cast<std::size_t>(three++)] = e;
    }
    if (three != 3) return;
    int m = 0;
    for (int i = 0; i < n && m < 3; i++) {
      auto& e = entries[static_cast<std::size_t>(i)];
      if (e.slot >= kRackPlaces || (e.kind != kRackPhaser && e.kind != kRackChorus && e.kind != kRackDelay)) continue;
      const char c = order[m++];
      const int want = c == 'p' ? kRackPhaser : c == 'c' ? kRackChorus : kRackDelay;
      for (const auto& f : found) if (f.kind == want) e = f;
    }
    setRack(entries.data(), n);
  }

  // Which of the rack's settings a routing runs at rest, from the routes (each its instance's slot).
  RackRouted rackRouted() const {
    RackRouted out;
    const auto mark = [&](int at) {
      // A further module's first param (R4), in its slot.
      for (int s = kRackPlaces; s < kRackSlots; s++) {
        if (at == slot::rack(s, 0)) out.slot0[static_cast<std::size_t>(s)] = true;
        if (at == slot::rack(s, 1)) out.slotTwist[static_cast<std::size_t>(s)] = true;
      }
      if (at == slot::rack(kRackSpace, 0)) out.space = true;
      if (at == slot::rack(kRackRotary, 0)) out.rotary = true;
      if (at == slot::rack(kRackReverb, 0)) out.reverb = true;
      if (at == slot::rack(kRackPlane, 1)) out.twist = true;
      if (at == slot::rack(kRackDelay, 0)) out.echo = true;
      if (at == slot::rack(kRackPhaser, 0)) out.phaser = true;
      if (at == slot::rack(kRackPlane, 2)) out.turn = true;
    };
    for (const auto& r : routes_) mark(r.slot);
    /* And a slot whose picture push is still gliding out (18 Dec): the
       Picture amount at nought drops the stage's routes, and a module the
       push ran at a Mix of nought - the echo, the phaser - stopped in the
       same sample, its wet half cut off mid-sound. It runs on until the push
       has gone, by when its Mix is back at nought and stopping it is silent. */
    for (const int at : loopLive_) if (loopOn_[static_cast<std::size_t>(at)]) mark(at);
    return out;
  }

  // --- S1: a live input through the plane -----------------------------------

  void effect(const float* inL, const float* inR, float* outL, float* outR, int n) {
    const double dt = 1 / rate_;
    loopGlideStart();
    RackRouted routed = rackRouted();
    // The input's one pass: no upper hand's turn, and Space's routing as the last block left it, as it always was here.
    routed.turn = false;
    routed.space = plane_.spaceRouted();
    plane_.setSwitchStep(1000 / (a_.switchMs * rate_), a_.switchMs > 0 ? kSwitchPrime : 0);
    const bool planeOn = plane_.setup(a_, routed);
    if (!switchStarted_) { switchStarted_ = true; plane_.settleSwitch(); }
    for (int i = 0; i < n; i++) {
      lfoStep(lfos_[0], rate_, random_);
      lfoStep(lfos_[1], rate_, random_);
      lfos_[0].value = lfoEase_[0](lfos_[0].value);
      lfos_[1].value = lfoEase_[1](lfos_[1].value);
      sumRoutes();
      if (planeOn) {
        planeTick(dt);
        plane_.step(Rack::A, inL[i], inR[i]);
        outL[i] = static_cast<float>(plane_.x); outR[i] = static_cast<float>(plane_.y);
      } else {
        outL[i] = inL[i]; outR[i] = inR[i];
      }
    }
  }

  // --- the block -------------------------------------------------------------

  /* `asDrawnL`, `asDrawnR`, where given: the drawn pair as it was heard
     before 16 Nov - the lanes summed and the score, at the Output - which the
     instrument's meter reads the limiting of (Instrument::limiting says why). */
  void block(float* outL, float* outR, int n, float* heardL = nullptr, float* heardR = nullptr,
             float* outBL = nullptr, float* outBR = nullptr, float* asDrawnL = nullptr, float* asDrawnR = nullptr) {
    const double dt = 1 / rate_;
    loopGlideStart();
    const bool poly = a_.voices.has_value();
    const bool layered = b_.voices.has_value();
    const double roleGlide = poleFor(4, rate_);
    bool fmRouted = false, syncRouted = false, shapeRouted = false, shapeRoutedB = false, bendRouted = false;
    const RackRouted routed = rackRouted();
    for (const auto& r : routes_) {
      // The bend is phase modulation as FM is, and switches the oscillator on alike.
      if (r.slot == slot::Fm || r.slot == slot::Bend || r.slot == slot::BendAt) fmRouted = true;
      if (r.slot == slot::Bend) bendRouted = true;
      if (r.slot == slot::Sync) syncRouted = true;
      // Each hand's shaper by the routes that reach it, so one hand's push never switches in the other's.
      if (r.slot == slot::Drive || r.slot == slot::Fold) {
        shapeRouted = shapeRouted || r.reachA;
        shapeRoutedB = shapeRoutedB || r.reachB;
      }
    }
    // And each hand's while the picture's push on its shaper is still gliding out, as the rack's modules (rackRouted).
    const bool askedA = shapeRouted || a_.drive > 0 || a_.fold > 0, askedB = shapeRoutedB || b_.drive > 0 || b_.fold > 0;
    for (const int at : loopLive_) {
      const auto s = static_cast<std::size_t>(at);
      if (!loopOn_[s] || (at != slot::Drive && at != slot::Fold)) continue;
      shapeRouted = shapeRouted || loopNow_[s] != 0;
      shapeRoutedB = shapeRoutedB || loopNowB_[s] != 0;
    }
    shapeAskedA_ = askedA;
    shapeAskedB_ = askedB;
    // A sample's walk of a stage's crossfade, the page's `switchStep`.
    const double switchStep = 1000 / (a_.switchMs * rate_);
    const int switchPrime = a_.switchMs > 0 ? kSwitchPrime : 0;
    plane_.setSwitchStep(switchStep, switchPrime);
    const bool planeOn = plane_.setup(a_, routed, layered && b_.own != 0 ? &b_ : nullptr, b_.planeTurn, b_.own, poly, layered);
    /* Each note (30 Nov): a Poly hand whose Plane bends each note before the
       sum. The plane leaves the bend out for it (Plane::shapeSet) and fades it
       out over the switch time while the voices' own fade in (`eachWalk`).
       Live while it is asked or still fading out. */
    const Rack::Shape &shapeA = plane_.shapeOf(false), &shapeB = plane_.shapeOf(true);
    const bool eachA = poly && shapeA.each && shapeA.bends, eachB = layered && shapeB.each && shapeB.bends;
    const bool eachLiveA = eachA || eachW_[0] > 0, eachLiveB = eachB || eachW_[1] > 0;
    /* Spin on each note (1 Dec): a Poly hand whose Spin follows each note's
       pitch runs it on every voice before the sum, and draws what is heard of
       it, as Each note does; faded in and out over the switch time. */
    const bool spinA = poly && shapeA.spinEach, spinB = layered && shapeB.spinEach;
    const bool spinLiveA = spinA || spinW_[0] > 0, spinLiveB = spinB || spinW_[1] > 0;
    // And Orbit on each note (1 Dec), alike.
    const bool orbitA = poly && shapeA.orbitEach, orbitB = layered && shapeB.orbitEach;
    const bool orbitLiveA = orbitA || orbitW_[0] > 0, orbitLiveB = orbitB || orbitW_[1] > 0;
    // The further Planes on each note (R5): what each asks this block.
    planesWanted(poly, layered);
    const bool moreLiveA = moreLive(0), moreLiveB = moreLive(1);
    /* What is heard goes through a plane of its own, set and ticked as the
       picture's (16 Nov): the effects and the shaping act on every note in
       both ears as they act on the figure, and the picture's plane never sees
       the heard pair. Asked only where the heard pair is. */
    const bool heard = heardL != nullptr;
    /* With the Width on what is drawn too, the heard mix is made whether or
       not a heard pair is asked, since it is what is drawn; and it goes
       through the one plane, so there is no second. */
    const bool drawnToo = a_.widthDrawn;
    /* Each note bends only what is heard of each voice, and the screen draws
       that (the owner's call, 30 Nov: one bend a voice rather than two), as
       it does with the Width on what is drawn - so Scan reads the heard
       figure. Hand by hand: a hand that bends each note draws its heard mix.
       The heard pair still has a plane of its own where it is asked, which
       leaves the bend out as the drawn one's does, so the time modules' lines
       go on through a change of mode as they were. */
    const bool drawA = drawnToo || eachLiveA || spinLiveA || orbitLiveA || moreLiveA;
    const bool drawB = drawnToo || eachLiveB || spinLiveB || orbitLiveB || moreLiveB;
    const bool mixing = heard || drawnToo || eachLiveA || eachLiveB || spinLiveA || spinLiveB || orbitLiveA || orbitLiveB
                        || moreLiveA || moreLiveB;
    const bool twoPlanes = heard && !drawnToo;
    planeH_.setSwitchStep(switchStep, switchPrime);
    planeH_.setup(a_, routed, layered && b_.own != 0 ? &b_ : nullptr, b_.planeTurn, b_.own, poly, layered);
    const double dyadBase = intervalRatio(a_.interval, a_.just) * std::pow(2.0, a_.octaves);
    // The upper note counted while the interval has one, not through a crossfade's 30 ms: what
    // the governor asks has to be the same wherever a host's blocks fall.
    govern(fmRouted, syncRouted, shapeRouted, planeOn, mixing, twoPlanes, dyadBase != 1, eachA, eachB, spinA, spinB,
           orbitA ? 2 : 0, orbitB ? 2 : 0, shapeRoutedB);
    voiceFxFor(a_, vxA_, fmRouted, syncRouted, shapeRouted);
    const int wantShape = a_.shapeOS == 4 && govFactor_ == 4 ? 4 : 2;
    if (wantShape != ctx_.shapeFactor) {
      ctx_.shapeFactor = wantShape;
      shapeL_ = Shaper(wantShape, wantShape == 4 ? ctx_.taps4 : ctx_.taps2);
      shapeR_ = Shaper(wantShape, wantShape == 4 ? ctx_.taps4 : ctx_.taps2);
      for (auto& h : heardDyad_) h.shp.reset(wantShape, wantShape == 4 ? ctx_.taps4 : ctx_.taps2);
    }
    voiceFxFor(b_, vxB_, fmRouted, syncRouted, shapeRoutedB);
    // The stages' crossfades start where they are asked on the first block (the page's switchStarted says why).
    if (!switchStarted_) {
      switchStarted_ = true;
      vxA_.shapeW = vxA_.shaping ? 1 : 0;
      vxB_.shapeW = vxB_.shaping ? 1 : 0;
      vxA_.shapeWait = vxB_.shapeWait = 0;
      plane_.settleSwitch();
      planeH_.settleSwitch();
      eachW_ = { eachA ? 1.0 : 0.0, eachB ? 1.0 : 0.0 };
      eachWait_ = { 0, 0 };
      spinW_ = { spinA ? 1.0 : 0.0, spinB ? 1.0 : 0.0 };
      spinWait_ = { 0, 0 };
      orbitW_ = { orbitA ? 1.0 : 0.0, orbitB ? 1.0 : 0.0 };
      orbitHighW_ = { orbitThin_ ? 0.0 : 1.0, orbitThin_ ? 0.0 : 1.0 };
      for (int k = 0; k < moreWants_; k++) {
        const MoreWant& w = moreWant_[static_cast<std::size_t>(k)];
        for (std::size_t l = 0; l < 2; l++) {
          MoreHand& h = more_[static_cast<std::size_t>(w.u)][l];
          h.eachW = w.each[l] ? 1 : 0; h.eachWait = 0;
          h.spinW = w.spin[l] ? 1 : 0; h.spinWait = 0;
          h.orbitW = w.orbit[l] ? 1 : 0; h.orbitHighW = orbitThin_ ? 0 : 1;
        }
      }
    }
    // The bend's offset blocker, and the oscillator held on a second after a bend (the page says why).
    vxA_.dcK = vxB_.dcK = poleFor(1000 / (kTwoPi * kBendDcHz), rate_);
    vxA_.dcHold = a_.warp != 0 || bendRouted ? rate_ : std::fmax(0.0, vxA_.dcHold - n);
    vxB_.dcHold = b_.warp != 0 || bendRouted ? rate_ : std::fmax(0.0, vxB_.dcHold - n);
    if (vxA_.dcHold > 0) vxA_.on = true;
    if (vxB_.dcHold > 0) vxB_.on = true;
    // How much of each layer's voice is Scan this block: the depth, under the running-away hold.
    vxA_.scanW = scanWeight(a_);
    vxB_.scanW = scanWeight(b_);
    ctx_.qMask = a_.qMask;
    ctx_.qGlide = a_.qGlideMs > 0 ? poleFor(a_.qGlideMs, rate_) : 1;
    scoreFade_ = std::exp(-1 / std::fmax(1.0, a_.scoreDecayMs * rate_ / 1000));

    const double octave = std::pow(2.0, a_.octaves);
    const double glide = a_.glideMs > 0 ? poleFor(a_.glideMs, rate_) : 1;
    const double bendGlide = poleFor(kBendGlideMs, rate_);
    const double outGlide = poleFor(kOutputGlideMs, rate_);
    const double levelGlide = poleFor(kLevelGlideMs, rate_);
    if (!freqStarted_) { freqNow_ = a_.freq; freqAim_ = a_.freq; freqStarted_ = true; }
    const int noteSlewSamples = std::max(1, static_cast<int>(jsRound(kNoteSlewMs * rate_ / 1000)));
    const int inMode = inBuf_ != nullptr && inLen_ >= n ? toInt32(a_.inputMode) : 0;
    const double inDepth = a_.inputDepth;

    for (int i = 0; i < n; i++) {
      lfoStep(lfos_[0], rate_, random_);
      lfoStep(lfos_[1], rate_, random_);
      lfos_[0].value = lfoEase_[0](lfos_[0].value);
      lfos_[1].value = lfoEase_[1](lfos_[1].value);
      scanAdvance();
      sumRoutes();
      if (gated_) menv_.step();  // the Envelope card's own, as the page's
      // Each hand's level and cutoff, B's whether or not it is sounding (the page's block says why).
      levelsStep(vxA_, a_, levelGlide);
      levelsStep(vxB_, b_, levelGlide);

      /* A new note at the same interval, with no Glide, slides to its pitch
         over kNoteSlewMs rather than stepping in one sample (24 Nov, the
         owner's clicks on Harmonic tone). The phase always ran on through a
         change, so the wave had no step, but its slope stepped by the ratio of
         the pitches, at whatever level the last note had - and a fold, which
         multiplies the slope by up to eight, made that a scratch on every
         fast change of note. A change of interval is left to step: the
         dyad's handover and its crossfade below find a note by its pitch
         jumping in the same sample as the interval. */
      if (a_.freq != freqAim_) {
        // From silence there is no slope to step: the pitch goes straight there, as it always did.
        const bool sounding = !gated_ || env_.level() > 1e-4;
        /* Not under the key's quantiser either, which owns the way between
           notes as Glide does: a slide there crossed the semitones between,
           and the quantiser, held to forty steps a second, played each one it
           met (keytest.py's glide arrived 18 ms late). */
        slewLeft_ = a_.glideMs <= 0 && !ctx_.qMask && sounding && freqAim_ > 0 && dyadRatio_ != 0 && dyadBase == dyadRatio_
                    ? noteSlewSamples : 0;
        /* Further than an octave, the slide is no way to get there (8 Dec, the
           owner's clicks on Harmonic tone, still in Dyad and Mono and not in
           Poly): two milliseconds across two octaves, through a fold, was a
           burst the both-ways measure in clicks.py read at 0.09 where Poly
           makes 0.013, since Poly's new note never slides - it starts beside
           the old one, which goes on at its own pitch. So a leap is a new
           note beside the old as the dyad's change of interval already makes
           one: the pitch lands at once and the lower place and the right are
           crossfaded over kDyadFadeMs (`noteLeap_`, the handover's path
           below). Within an octave the slide stays: there it measured clean,
           and the crossfade did not (two notes a few semitones apart through
           the fold for 30 ms read 0.004 to 0.016, Poly's own figure). */
        if (slewLeft_ > 0 && std::fabs(std::log2(a_.freq / freqNow_)) > kNoteLeapOctaves) {
          slewLeft_ = 0;
          freqNow_ = a_.freq;
          noteLeap_ = true;
        }
        slewFrom_ = freqNow_;
        freqAim_ = a_.freq;
      }
      // A change of interval mid-slew lands the pitch first, so the dyad below finds its note.
      if (slewLeft_ > 0 && dyadBase != dyadRatio_) { slewLeft_ = 0; freqNow_ = a_.freq; }
      if (slewLeft_ > 0) {
        slewLeft_--;
        freqNow_ = a_.freq + (slewFrom_ - a_.freq) * slewLeft_ / noteSlewSamples;
      } else {
        freqNow_ += (a_.freq - freqNow_) * glide;
      }
      // Pitch bend and the wheel's vibrato, in octaves, glided (the page says why).
      bendNow_ += (a_.pitchBend - bendNow_) * bendGlide;
      vibNow_ += (a_.vibrato - vibNow_) * bendGlide;
      vibPhase_ += kTwoPi * kVibratoHz * dt;
      if (vibPhase_ >= kTwoPi) vibPhase_ -= kTwoPi;
      const double pitchOct = (bendNow_ + (vibNow_ != 0 ? vibNow_ * std::sin(vibPhase_) : 0)) / 12;
      const double level = gated_ ? envSmooth_(env_.step()) : 1;
      const double freq = freqNow_ * std::pow(2.0, mod(slot::Freq) + pitchOct);
      const double amp = vxA_.level * (1 - mod(slot::Amp)) * level;
      const double phase = a_.phase + mod(slot::Phase) * kPi;
      const double ratio = intervalRatio(a_.interval, a_.just) * octave + mod(slot::Ratio) * 0.5;
      const WaveTables bars = tablesFor(a_, barsA_, genMod_);
      const double morphPush = modOr0(slot::Morph) * 1.5;
      const double widthPush = modOr0(slot::Width) * 0.45;
      const double tablePush = modOr0(slot::Table) * 1.5;
      const double amount = shapeAmount(a_, morphPush, widthPush, tablePush);
      const double fmPush = modOr0(slot::Fm) * 5, syncPush = modOr0(slot::Sync) * 3.5;
      vxA_.fmI = std::fmax(0.0, std::fmin(20.0, a_.fmIndex + fmPush));
      vxA_.syncR = std::fmax(1.0, std::fmin(8.0, a_.syncRatio + syncPush));
      vxB_.fmI = std::fmax(0.0, std::fmin(20.0, b_.fmIndex + modBOr0(slot::Fm) * 5));
      vxB_.syncR = std::fmax(1.0, std::fmin(8.0, b_.syncRatio + modBOr0(slot::Sync) * 3.5));
      vxA_.warpA = std::fmax(-0.9, std::fmin(0.9, a_.warp + modOr0(slot::Bend) * 0.9));
      vxB_.warpA = std::fmax(-0.9, std::fmin(0.9, b_.warp + modBOr0(slot::Bend) * 0.9));
      const double bendAtA = a_.warpAt + modOr0(slot::BendAt) * 0.5;
      const double bendAtB = b_.warpAt + modBOr0(slot::BendAt) * 0.5;
      vxA_.warpC = bendAtA - std::floor(bendAtA);
      vxB_.warpC = bendAtB - std::floor(bendAtB);
      vxA_.warpDc = vxA_.warpA != 0 ? besselJ1(vxA_.warpA) * std::sin(kTwoPi * vxA_.warpC) : 0;
      vxB_.warpDc = vxB_.warpA != 0 ? besselJ1(vxB_.warpA) * std::sin(kTwoPi * vxB_.warpC) : 0;
      const double drivePush = modOr0(slot::Drive) * 0.5, foldPush = modOr0(slot::Fold) * 0.5;
      vxA_.vcfPush = modOr0(slot::Vcf) * 3;
      vxB_.vcfPush = modBOr0(slot::Vcf) * 3;
      shapeFade(vxA_, switchStep, switchPrime);
      if (vxA_.shapeRun) setShaping(ctx_.shaping, a_, drivePush, foldPush);

      double xin = 0, fmIn = 1, clockHz = 0;
      bool clockReset = false;
      if (inMode != 0) {
        xin = inBuf_[i];
        if (inMode == 1) fmIn = std::fmax(0.0, 1 + inDepth * 4 * xin);
        else if (inMode == 3) {
          clock_.since++;
          if (clock_.low && xin > kClockHyst) {
            clock_.low = false;
            if (clock_.since >= 2) { clock_.period = clock_.since; clockReset = true; }
            clock_.since = 0;
          } else if (xin < -kClockHyst) clock_.low = true;
          if (clock_.period > 0 && clock_.since <= 2 * clock_.period) clockHz = rate_ / clock_.period;
        }
      }

      double l, r;
      // The heard pair (16 Nov), apart from the drawn one, and the Width it is made at.
      double hl = 0, hr = 0;
      if (mixing || asDrawnL) outputStep(outGlide);
      const double width = widthNow_;
      /* The plane's sample - its radius and twist under their routings - before
         the voices since 30 Nov, which bend each note by it in Each note.
         Nothing between here and the plane's step reads or moves it. */
      if (planeOn || eachLiveA || eachLiveB || moreLiveA || moreLiveB) planeTick(dt, twoPlanes);

      if (poly) {
        ctx_.turnPush = modOr0(slot::Phase) * 2;  // the phase's push in quarters, as the dyad's Phase (voices.h)
        noteLeap_ = false;
        eachWalk(0, eachA, eachLiveA, switchStep, switchPrime);
        spinWalk(0, spinA, spinLiveA, switchStep, switchPrime);
        orbitWalk(0, orbitA, orbitLiveA, switchStep);
        moreWalk(0, switchStep, switchPrime);
        // The quarter turn always (polyRound went 16 Nov): a lone note and an inner voice draw a ring.
        sound(voices_, a_, bars, amount, std::pow(2.0, mod(slot::Freq) + pitchOct), 1 - mod(slot::Amp), dt, roleGlide, vxA_, ctx_,
              true, glide, mixing ? width : -1, &tailsA_);
        l = ctx_.mix[0]; r = ctx_.mix[1];
        hl = ctx_.heard[0]; hr = ctx_.heard[1];
        if (ctx_.each) eachMatch(0, hl, hr);
        if (ctx_.moreCount > 0) moreMatch(0, hl, hr);
      } else {
        const double hz = (clockHz > 0 ? clockHz
                           : ctx_.qMask ? quantise(qA_, freq, ctx_.qMask, ctx_.qHold, ctx_.qGlide) : freq) * fmIn;
        const double prevHz = lastHz_ > 0 ? lastHz_ : hz;
        lastHz_ = hz;
        // The note Spin follows by ratio on a hand with no sum (1 Dec): the lower one.
        plane_.setNoteHz(Rack::A, std::fabs(hz)); planeH_.setNoteHz(Rack::A, std::fabs(hz));
        if (clockReset) { phaseL_ = 0; phaseR_ = 0; }
        /* A change of interval (16 Nov, option A of web/docs/one-to-two-notes.md):
           the right put back in step with the left at the new ratio, and the
           right as it was crossfaded out over kDyadFadeMs at equal power. The
           phases used to run on through a change, so a note let go brought the
           lower note back at whatever angle the two had drifted to, and a dyad
           reached two ways drew two figures; lining them up with no crossfade
           would click. Not on noise, which has no figure to come back to, and
           whose second stream would draw from the random sequence. */
        if (dyadRatio_ == 0) dyadRatio_ = dyadBase;
        if ((dyadBase != dyadRatio_ || noteLeap_) && !a_.noise) {
          /* A note that goes on through the change moves between the dyad's
             two places (16 Nov, the owner's pop): the lower of two let go, and
             the upper is the lone note now, so its pitch is the left's; or a
             note added under a lone one, which is the upper now. The interval
             and the pitch move in the same sample. Until this, the old right
             was crossfaded out at the NEW pitch times the old ratio - the E of
             C2 and E4, let go of its C2, played five times too high for 30 ms -
             and the lower place switched from one note to the other at full,
             over the note it was taking from. So the note that goes on is
             handed over: its own phase carried into its new place, the lower
             place's leaving note and arriving one crossfaded in a straight
             line (two copies of one note sum to it, where equal power would
             swell it by 3 dB), and the right, which is the same note on both
             sides of the change, left to run on. Within a quarter-tone, since
             a just interval's upper note is not the equal-tempered key's. */
          const double was = dyadRatio_;
          /* A leap's filter follows the notes across (8 Dec): the pitch it tracks goes from the
             old note's to the new along the crossfade's curve, as the two swap, rather than in the
             sample the pitch lands. Landing, it took a keytracked cutoff to the new note's at once
             with the old note still at full in it - Felt piano's leaps in Mono dropped the leaving
             note by a third in a sample (0.0036 on the both-ways measure, Poly's sharpest 0.0011). */
          if (noteLeap_ && prevHz > 0 && hz > 0) {
            trackOct_ = trackOct_ * (1 - handCurve(trackX_)) + std::log2(prevHz / hz);
            trackX_ = 0;
          }
          // The ghosts keep their own pitches through the change, as the right's old note does.
          for (auto& g : ghosts_) if (g.x < 1) g.ratio *= prevHz / hz;
          const auto near = [](double a, double b) { return a > 0 && b > 0 && std::fabs(std::log2(a / b)) < 1.0 / 24; };
          const bool down = was != 1 && dyadBase == 1 && near(hz, prevHz * was);
          const bool up = was == 1 && dyadBase != 1 && near(hz * dyadBase, prevHz);
          if (down || up) {
            handOver(prevHz, hz);
            /* The heard upper slots hold the same note on both sides of a
               handover, at the gain the handover gives it - from full leaving,
               from nought arriving. One that lands on another moved it in one
               sample; the difference goes on as a ghost of that note, fading,
               so the sum starts where it was (24 Nov). */
            const double fadeNow = dyadX_ < 1 ? std::sin(kPi / 2 * dyadX_) : 1;
            ghost(Ghost::Upper, was * prevHz / hz, phaseR_, upperGain_ - (down ? fadeNow : 0),
                  heardDyad_[1].osc, heardDyad_[1].osc, heardDyad_[2].osc);
            handDown_ = down; handLower_ = false;
            handOscL_ = oscL_; handOscR_ = heardDyad_[0].osc;
            if (down) {
              // The bass leaving the lower place at its own pitch; the upper note goes on there, at its phase.
              handPhase_ = phaseL_; handRatio_ = prevHz / hz;
              phaseL_ = phaseR_;
            } else {
              /* The lone note leaving the lower place for the upper, where the right already is it.
                 It leaves the left from the left's own phase (10 Dec): it was taken from the
                 right's, which is the same to the bit for a lone note, until the ratio is
                 routed - an LFO or the photocell on gen.ratio runs the right at its own pitch
                 and phase - and then the left jumped to the right's phase at full level on
                 every key struck under a lone note (Tumbling, Jitter and Pendulums bent by
                 the light in the old library, played overlapping in Dyad, 0.36 to 0.97 on
                 strikeover.py's measure against Poly's 0.0023). */
              handPhase_ = phaseL_; handRatio_ = intervalRatio(a_.interval, a_.just) * octave;
              heardDyad_[1].osc = oscL_; heardDyad_[2].osc = heardDyad_[0].osc;
            }
            oscL_.n = 0; heardDyad_[0].osc.n = 0;
            /* A crossfade of the right still under way is let finish, its old
               note kept at its own pitch, which the pitch moving under it would
               otherwise carry off. Until 24 Nov it was ended here at once: a key
               let go within kDyadFadeMs of the one over it went down cut the
               right's old note off at a quarter of its level, a click on every
               fast overlapping run (the owner's, on Harmonic tone). */
            if (dyadX_ < 1) oldRatio_ *= prevHz / hz;
          } else {
            /* The lower note moved with the interval (a third key over a dyad,
               or a new pair), which the right's crossfade below does not
               cover: the left stepped its pitch in one sample, the slope's step
               a fold makes a click (24 Nov, the owner's). So the leaving lower
               note is crossfaded out as a handover's is, the arriving one
               starting at its phase, and the handover's upper gain left alone. */
            if (!near(hz, prevHz)) {
              handOver(prevHz, hz);
              handDown_ = false; handLower_ = true;
              handOscL_ = oscL_; handOscR_ = heardDyad_[0].osc;
              handPhase_ = phaseL_; handRatio_ = prevHz / hz;
              oscL_.n = 0; heardDyad_[0].osc.n = 0;
            }
            /* A crossfade of the right interrupted: its old note goes on fading
               from where it was as a ghost, and the note that was arriving is
               the old one now, from the gain it had (24 Nov). */
            if (dyadX_ < 1) {
              const double out = rightOnHand_ ? 1 - handCurve(dyadX_) : std::cos(kPi / 2 * dyadX_), ratio = oldRatio_ * prevHz / hz;
              ghost(Ghost::Right, ratio, oldPhase_, out * oldScale_, oldOsc_, oldOsc_, oldOsc_);
              if (oldUpper_) ghost(Ghost::Upper, ratio, oldPhase_, out * oldGain_, oldOsc_, heardDyad_[1].oscOld, heardDyad_[2].oscOld);
              oldScale_ = rightOnHand_ ? handCurve(dyadX_) : std::sin(kPi / 2 * dyadX_);
            } else {
              oldScale_ = 1;
            }
            /* The old right at its own pitch against the new, as it was before the change. It
               was an upper note, heard in the upper slots, if the old dyad had one (was != 1),
               not if its pitch differs from the new lower note's (10 Dec, the owner's: two keys
               held under a fast overlapping arpeggio clicked on Harmonic tone in Dyad). Over
               two held keys, a key struck before the last is let go makes the pair the last
               key and the new one, so the old upper note becomes the new lower note: its ratio
               to it is 1, and asked that way the heard upper slots dropped it in one sample,
               a step at full level wherever the rounding of the two pitches made it exactly 1. */
            oldRatio_ = was * prevHz / hz; oldPhase_ = phaseR_; dyadX_ = 0; oldUpper_ = was != 1;
            /* A lone note's leap (8 Dec): the right is the same note as the left on both sides of
               it, so it is crossfaded on the handover's line, in step with the left and with the
               heard right, which is the lower note turned - and its old note is no upper note.
               On the equal-power curve, as a change of interval's right is, a lone note's figure
               was heard apart from its picture for the crossfade's 30 ms (core_tests.py's
               dyad-drawn), and the old note was heard a second time in the upper slots. */
            rightOnHand_ = noteLeap_ && was == 1 && dyadBase == 1;
            if (rightOnHand_) oldUpper_ = false;
            /* From the gain it had: an upper note still arriving by a handover,
               or itself fading in, is faded out from where it got to, not
               from full - which was a step in the heard upper slots (24 Nov). */
            oldGain_ = upperGain_;
            /* A handover still under way goes on for the left alone: its upper
               note, leaving or arriving in the heard upper slots, is the old
               note now, faded from where it got to (24 Nov). */
            if (handX_ < 1 && !handLower_) {
              if (handDown_) oldUpper_ = true;
              handLower_ = true;
            }
            phaseR_ = std::fmod(phaseL_ * dyadBase, kPhaseWrap);
            oldOsc_ = oscR_; oscR_.n = 0;
            for (std::size_t k = 1; k < heardDyad_.size(); k++) { heardDyad_[k].oscOld = heardDyad_[k].osc; heardDyad_[k].osc.n = 0; }
          }
        }
        dyadRatio_ = dyadBase;
        double tracked = 1;  // what the filter's pitch is of the note's, while a leap's crossfade carries it across
        if (trackX_ < 1) {
          trackX_ = std::fmin(1.0, trackX_ + 1000 * dt / kDyadFadeMs);
          tracked = std::exp2(trackOct_ * (1 - handCurve(trackX_)));
        }
        noteLeap_ = false;
        phaseL_ += kTwoPi * hz * dt;
        phaseR_ += kTwoPi * hz * ratio * dt;
        if (phaseL_ >= kPhaseWrap) phaseL_ -= kPhaseWrap;
        if (phaseR_ >= kPhaseWrap) phaseR_ -= kPhaseWrap;
        if (phaseR_ < 0) phaseR_ += kPhaseWrap;
        const double stepL = std::fabs(hz) / rate_;
        const double stepR = std::fabs(hz * ratio) / rate_;
        const bool fading = dyadX_ < 1;
        const double stepOld = std::fabs(hz * oldRatio_) / rate_;
        if (fading) {
          oldPhase_ += kTwoPi * hz * oldRatio_ * dt;
          if (oldPhase_ >= kPhaseWrap) oldPhase_ -= kPhaseWrap;
          dyadX_ = std::fmin(1.0, dyadX_ + 1000 * dt / kDyadFadeMs);
        }
        const double fadeIn = !fading ? 1 : rightOnHand_ ? handCurve(dyadX_) : std::sin(kPi / 2 * dyadX_);
        const double fadeOut = !fading ? 0 : rightOnHand_ ? 1 - handCurve(dyadX_) : std::cos(kPi / 2 * dyadX_);
        /* The handover's line: the lower place's arriving note at `handIn`, its leaving one at 1 - handIn.
           A smooth step since 8 Dec, not a straight line: the line's corners, where the leaving note
           starts to fall at its full level, read 0.0042 on the both-ways measure (clicks.py) in
           Harmonic tone's leaps in Mono, which cross over here (noteLeap_), and 0.0004 smoothed. */
        const bool handing = handX_ < 1;
        const double stepHand = std::fabs(hz * handRatio_) / rate_;
        if (handing) {
          handPhase_ += kTwoPi * hz * handRatio_ * dt;
          if (handPhase_ >= kPhaseWrap) handPhase_ -= kPhaseWrap;
          if (handPhase_ < 0) handPhase_ += kPhaseWrap;
          handX_ = std::fmin(1.0, handX_ + 1000 * dt / kDyadFadeMs);
        }
        const double handIn = handing ? handCurve(handX_) : 1;
        // The plain wave with Scan over it, at a phase: what the dyad's heard voices read.
        const auto plain = [&](double at, double step) {
          const double w = waveAt(a_.shape, at, step, bars, amount);
          return vxA_.scanW > 0 ? scanMix(w, vxA_.scanPrev, vxA_.scanNext, at, step, vxA_.scanX, vxA_.scanW) : w;
        };
        double wl, wr;
        if (a_.noise) {
          wl = noiseStep(noiseL_, a_.noiseShape, phaseL_, stepL, random_);
          wr = noiseStep(noiseR_, a_.noiseShape, phaseR_ + phase, stepR, random_);
        } else if (vxA_.on) {
          wl = oscStep(oscL_, phaseL_, 0, hz, a_, bars, amount, vxA_, rate_);
          wr = oscStep(oscR_, phaseR_, phase, hz * ratio, a_, bars, amount, vxA_, rate_);
          if (fading) wr = fadeIn * wr + fadeOut * oldScale_ * oscStep(oldOsc_, oldPhase_, phase, hz * oldRatio_, a_, bars, amount, vxA_, rate_);
          if (handing) wl = handIn * wl + (1 - handIn) * handScale_ * oscStep(handOscL_, handPhase_, 0, hz * handRatio_, a_, bars, amount, vxA_, rate_);
        } else {
          wl = waveAt(a_.shape, phaseL_, stepL, bars, amount);
          wr = waveAt(a_.shape, phaseR_ + phase, stepR, bars, amount);
          if (vxA_.scanW > 0) {
            wl = scanMix(wl, vxA_.scanPrev, vxA_.scanNext, phaseL_, stepL, vxA_.scanX, vxA_.scanW);
            wr = scanMix(wr, vxA_.scanPrev, vxA_.scanNext, phaseR_ + phase, stepR, vxA_.scanX, vxA_.scanW);
          }
          if (fading) wr = fadeIn * wr + fadeOut * oldScale_ * plain(oldPhase_ + phase, stepOld);
          if (handing) wl = handIn * wl + (1 - handIn) * handScale_ * plain(handPhase_, stepHand);
        }
        // The ghosts: notes whose crossfade was interrupted, each going on to silence from where it was.
        bool ghostUpper = false;
        for (auto& g : ghosts_) {
          if (g.x >= 1) continue;
          g.phase += kTwoPi * hz * g.ratio * dt;
          if (g.phase >= kPhaseWrap) g.phase -= kPhaseWrap;
          if (g.phase < 0) g.phase += kPhaseWrap;
          g.x = std::fmin(1.0, g.x + 1000 * dt / kDyadFadeMs);
          g.now = g.gain * (1 - g.x);
          const double f = hz * g.ratio, at = g.where == Ghost::Right ? phase : 0;
          const double w = vxA_.on ? oscStep(g.osc[0], g.phase, at, f, a_, bars, amount, vxA_, rate_)
                                   : plain(g.phase + at, std::fabs(f) / rate_);
          if (g.where == Ghost::Lower) wl += g.now * w;
          else if (g.where == Ghost::Right) wr += g.now * w;
          else ghostUpper = true;
        }
        // The dyad heard as two voices (16 Nov), before the drawn pair's chain moves on: see `hearDyad`.
        double hu[3] = { 0, 0, 0 };
        const bool upper = dyadBase != 1, upperWas = fading && oldUpper_;
        // The upper place through a handover: the note leaving it (the lower let go) or arriving (one added under).
        const bool upperLeaving = handing && handDown_ && !handLower_;
        // Times the right's crossfade, which a handover now lets finish: one at a time, the gain is either.
        const double upperGain = (handing && !handLower_ ? (handDown_ ? 1 - handIn : handIn) : 1) * fadeIn;
        upperGain_ = upper || upperLeaving ? upperGain : 0;
        const double oldGain = fadeOut * oldGain_;
        if (mixing && !a_.noise) {
          const double turn = width * phase;
          if (vxA_.on) {
            hu[0] = oscStep(heardDyad_[0].osc, phaseL_, turn, hz, a_, bars, amount, vxA_, rate_);
            if (handing) hu[0] = handIn * hu[0] + (1 - handIn) * handScale_ * oscStep(handOscR_, handPhase_, turn, hz * handRatio_, a_, bars, amount, vxA_, rate_);
            for (int s = 1; s <= 2; s++) {
              const double at = s == 1 ? 0 : turn;
              auto& h = heardDyad_[static_cast<std::size_t>(s)];
              if (upper || upperLeaving) hu[s] += upperGain * oscStep(h.osc, phaseR_, at, hz * ratio, a_, bars, amount, vxA_, rate_);
              if (upperWas) hu[s] += oldGain * oscStep(h.oscOld, oldPhase_, at, hz * oldRatio_, a_, bars, amount, vxA_, rate_);
            }
          } else {
            hu[0] = plain(phaseL_ + turn, stepL);
            if (handing) hu[0] = handIn * hu[0] + (1 - handIn) * handScale_ * plain(handPhase_ + turn, stepHand);
            for (int s = 1; s <= 2; s++) {
              const double at = s == 1 ? 0 : turn;
              if (upper || upperLeaving) hu[s] += upperGain * plain(phaseR_ + at, stepR);
              if (upperWas) hu[s] += oldGain * plain(oldPhase_ + at, stepOld);
            }
          }
          for (auto& g : ghosts_) {
            if (g.now == 0) continue;
            const double f = hz * g.ratio, st = std::fabs(f) / rate_;
            if (g.where == Ghost::Lower) {
              hu[0] += g.now * (vxA_.on ? oscStep(g.osc[1], g.phase, turn, f, a_, bars, amount, vxA_, rate_) : plain(g.phase + turn, st));
            } else if (g.where == Ghost::Upper) {
              hu[1] += g.now * (vxA_.on ? oscStep(g.osc[1], g.phase, 0, f, a_, bars, amount, vxA_, rate_) : plain(g.phase, st));
              hu[2] += g.now * (vxA_.on ? oscStep(g.osc[2], g.phase, turn, f, a_, bars, amount, vxA_, rate_) : plain(g.phase + turn, st));
            }
          }
        }
        if (vxA_.shapeRun) {
          if (vxA_.shapeFresh) { shapeL_.clear(); shapeR_.clear(); }
          if (pastDue_ && !a_.noise) {
            runOverPast(shapeL_, ctx_.shaping, a_.shape, phaseL_, hz, rate_, bars, amount, wl);
            runOverPast(shapeR_, ctx_.shaping, a_.shape, phaseR_ + phase, hz * ratio, rate_, bars, amount, wr);
          }
          wl = switchBlend(wl, shapeL_.step(wl, ctx_.shaping), vxA_.shapeW);
          wr = switchBlend(wr, shapeR_.step(wr, ctx_.shaping), vxA_.shapeW);
        }
        if (vxA_.crushing) { wl = crushStep(crushL_, wl, a_, vxA_, rate_); wr = crushStep(crushR_, wr, a_, vxA_, rate_); }
        const double fl = vxA_.filtering && gated_ ? fenvSmooth_(fenv_.step()) : 0;
        if (vxA_.filtering) {
          wl = svfStep(vcfL_, wl, vcfCoef(vcfL_, a_, hz * tracked, fl, vxA_.vcfPush, vxA_.cut, rate_), vxA_.vcfK, a_.vcfType);
          wr = svfStep(vcfR_, wr, vcfCoef(vcfR_, a_, hz * ratio * tracked, fl, vxA_.vcfPush, vxA_.cut, rate_), vxA_.vcfK, a_.vcfType);
        }
        l = amp * wl;
        r = amp * wr;
        if (mixing) {
          if (a_.noise) {
            // Noise has two streams and no note to turn: the right drawn from the left's towards its own.
            const double u = 1 - width;
            hl = l;
            hr = width == 1 ? r : (width * r + u * l) / std::sqrt(width * width + u * u);
          } else {
            bool run[3] = { true, upper || upperWas || upperLeaving || ghostUpper, upper || upperWas || upperLeaving || ghostUpper };
            const double f[3] = { hz * tracked, hz * ratio * tracked, hz * ratio * tracked };
            for (std::size_t s = 0; s < 3; s++) {
              auto& h = heardDyad_[s];
              /* The upper note's slots stop when it has gone. Until 24 Nov they
                 stopped dead, so the shaper's last samples - a fade's tail
                 still in its oversampler, which a fold multiplies by eight
                 near nought - were cut off, and the next upper note resumed
                 from the last one's history: two clicks a dyad (the owner's,
                 on Harmonic tone). So a slot runs on with nothing going in
                 until its chain has emptied, and one coming back from rest
                 starts from nought, as a fresh voice does. */
              if (run[s]) {
                if (!h.ran) { h.shp.clear(); h.cr = Crush {}; h.vcf = VcfState {}; }
                h.tail = kHeardTail;
              } else if (h.tail > 0) {
                h.tail--;
                run[s] = true;
              } else if (vxA_.filtering && std::fabs(h.vcf.ic1) + std::fabs(h.vcf.ic2) > kHeardRing) {
                /* And on past the tail while its filter still rings (8 Dec): a resonant
                   filter low down rings for longer than the tail's 128 samples, and the
                   slot stopped dead in its ring 2.7 ms after a handover, Bass under the
                   pad's upper note let go over a held one (0.0091 on the both-ways
                   measure in Dyad, where Poly's sharpest moment is 0.0055). */
                run[s] = true;
              }
              h.ran = run[s];
              if (!run[s]) continue;
              double w = hu[s];
              if (vxA_.shapeRun) {
                if (vxA_.shapeFresh) h.shp.clear();
                // The heard slots' at their own phases (hu above): the lower note turned, the upper as drawn and turned.
                if (pastDue_ && !a_.noise) {
                  const double turn = width * phase;
                  runOverPast(h.shp, ctx_.shaping, a_.shape, s == 0 ? phaseL_ + turn : s == 1 ? phaseR_ : phaseR_ + turn,
                              s == 0 ? hz : hz * ratio, rate_, bars, amount, w);
                }
                w = switchBlend(w, h.shp.step(w, ctx_.shaping), vxA_.shapeW);
              }
              if (vxA_.crushing) w = crushStep(h.cr, w, a_, vxA_, rate_);
              if (vxA_.filtering) w = svfStep(h.vcf, w, vcfCoef(h.vcf, a_, f[s], fl, vxA_.vcfPush, vxA_.cut, rate_), vxA_.vcfK, a_.vcfType);
              hu[s] = w;
            }
            // The lower note's left is the drawn left: the same phase through the same chain.
            hl = l + amp * (run[1] ? hu[1] : 0);
            hr = amp * (hu[0] + (run[2] ? hu[2] : 0));
          }
        }
      }

      pastDue_ = false;

      if (inMode == 2) {
        const double g = 1 + inDepth * 2 * xin;
        l *= g; r *= g; hl *= g; hr *= g;
      }

      // All Sound Off's fade (soundOff): its gain this sample, on what the rack puts out, below.
      if (hushLeft_ > 0) { hushNow_ = --hushLeft_ / static_cast<double>(hushLen_); if (hushLeft_ == 0) hushNow_ = 0; }
      // A hand muted (23 Nov): the lower hand's sound out before the plane, so neither heard nor drawn.
      if (layered && muteNow_[0] != 1) { const double g = muteNow_[0]; l *= g; r *= g; hl *= g; hr *= g; }

      // What's drawn too: the screen draws the heard mix, and the plane's one pass is the heard pair's.
      // Or the hand bends each note (30 Nov), which draws what is heard of it.
      if (drawA) { l = hl; r = hr; }
      /* Orbit's Mallet in Mono and Dyad (2 Dec): a strike at each start of the
         amp envelope's attack, which the legato rule and Retrigger decide, and
         the lower note it follows, at the note's own phase whatever the
         Phase, as a Poly voice's burst follows the voice and not its turned
         copy: so struck from silence it is Poly's burst (a quarter turn on,
         as first built, read it against Poly's at -0.13). The count is
         followed in Poly too, so changing mode never strikes an old note. */
      if (env_.starts() != strikesSeen_) {
        strikesSeen_ = env_.starts();
        if (!poly) { plane_.strike(Rack::A, env_.velocity()); planeH_.strike(Rack::A, env_.velocity()); }
      }
      if (!poly) { plane_.setNoteStrike(Rack::A, phaseL_, amp); planeH_.setNoteStrike(Rack::A, phaseL_, amp); }
      if (planeOn) {
        plane_.step(Rack::A, l, r); l = plane_.x; r = plane_.y;
        if (twoPlanes) { planeH_.step(Rack::A, hl, hr); hl = planeH_.x; hr = planeH_.y; }
      }
      // All Sound Off's fade on the notes and the rack's tails alike, after the rack (16 Dec).
      if (hushNow_ != 1) { l *= hushNow_; r *= hushNow_; hl *= hushNow_; hr *= hushNow_; }
      // Nothing clamped: the page's block says why.
      outL[i] = static_cast<float>(l);
      outR[i] = static_cast<float>(r);

      // Layer B through its plane whether or not its lanes were asked for,
      // since it is heard either way.
      double bx = 0, by = 0, hbx = 0, hby = 0;
      if (layered) {
        const WaveTables barsOfB = tablesFor(b_, barsB_, genModB_);
        const double amountOfB = shapeAmount(b_, modBOr0(slot::Morph) * 1.5, modBOr0(slot::Width) * 0.45,
                                             modBOr0(slot::Table) * 1.5);
        shapeFade(vxB_, switchStep, switchPrime);
        if (vxB_.shapeRun) setShaping(ctx_.shaping, b_, modBOr0(slot::Drive) * 0.5, modBOr0(slot::Fold) * 0.5);
        eachWalk(1, eachB, eachLiveB, switchStep, switchPrime);
        spinWalk(1, spinB, spinLiveB, switchStep, switchPrime);
        orbitWalk(1, orbitB, orbitLiveB, switchStep);
        moreWalk(1, switchStep, switchPrime);
        ctx_.turnPush = modBOr0(slot::Phase) * 2;  // B's own push on the phase, as A's above
        sound(voicesB_, b_, barsOfB, amountOfB, std::pow(2.0, modB(slot::Freq) + pitchOct), 1 - modB(slot::Amp), dt, roleGlide,
              vxB_, ctx_, true, glide, mixing ? width : -1, &tailsB_);
        bx = ctx_.mix[0]; by = ctx_.mix[1];
        hbx = ctx_.heard[0]; hby = ctx_.heard[1];
        if (ctx_.each) eachMatch(1, hbx, hby);
        if (ctx_.moreCount > 0) moreMatch(1, hbx, hby);
        if (muteNow_[1] != 1) { const double g = muteNow_[1]; bx *= g; by *= g; hbx *= g; hby *= g; }
        if (drawB) { bx = hbx; by = hby; }
        if (planeOn) {
          plane_.step(Rack::B, bx, by, true); bx = plane_.x; by = plane_.y;
          if (twoPlanes) { planeH_.step(Rack::B, hbx, hby, true); hbx = planeH_.x; hby = planeH_.y; }
        }
        if (hushNow_ != 1) { bx *= hushNow_; by *= hushNow_; hbx *= hushNow_; hby *= hushNow_; }
      }
      if (outBL) { outBL[i] = static_cast<float>(bx); outBR[i] = static_cast<float>(by); }

      // The score's voice, heard and not drawn; the page's block says why.
      double scored = 0;
      if (scoreStruck_ > 0) {
        double sum = 0;
        int live = 0;
        for (auto& v : score_) {
          sum += scoreVoice(v);
          if (v.env > 0) live++;
        }
        scored = a_.scoreLevel * sum / 2 * hushNow_;
        if (live == 0) scoreStruck_ = 0;
      }

      /* What is heard: the heard pairs, summed, and the score's voice, at the
         Output (G7). Until 16 Nov this was the lanes, summed, with the Width
         squeezing their side: a note was heard where it was drawn, so a second
         note moved the first between the ears, and a dyad at Width nought could
         cancel. The heard pairs are summed in double, the lanes were in float:
         what is heard is not the picture rounded any more. */
      if (twoPlanes) {
        heardL[i] = static_cast<float>((hl + hbx + scored) * outNow_);
        heardR[i] = static_cast<float>((hr + hby + scored) * outNow_);
      } else if (heard) {
        // What's drawn too: what is heard is the lanes, summed, and the score's voice, as before 16 Nov.
        heardL[i] = static_cast<float>((l + bx + scored) * outNow_);
        heardR[i] = static_cast<float>((r + by + scored) * outNow_);
      }
      if (asDrawnL) {
        asDrawnL[i] = static_cast<float>((outL[i] + bx + scored) * outNow_);
        asDrawnR[i] = static_cast<float>((outR[i] + by + scored) * outNow_);
      }
    }

    if (hushing() && hushLeft_ == 0) hushed();
    for (auto* pool : { &voices_, &voicesB_ }) {
      RingTails* tails = pool == &voices_ ? &tailsA_ : &tailsB_;
      for (std::size_t v = pool->size(); v-- > 0;) {
        const Voice& voice = (*pool)[v];
        if (!voice.held && (voice.env.stage() == Mseg::Stage::Idle || voice.gone)) {
          // Its ring heard out on the left first, where what is heard is asked (RingTail says why).
          if (mixing) tailRing((*pool)[v], tails, quarterOf((*pool)[v], rate_));
          // Its Orbit ring rung out after it, not cut with it (orbit.h, OrbitTails).
          const std::size_t l = pool == &voices_ ? 0 : 1;
          if (orbitW_[l] > 0 && voice.orbitMode != 0 && orbitLoudest(voice.orbit) >= 1e-5)
            orbitTails_[l].keep(voice.orbit, voice.orbitHz, voice.born, ctx_.cutSamples);
          // And each further Plane's (R5) into its own tails.
          if (voice.more) {
            for (int u = 1; u < kRackPlanes; u++) {
              MoreHand& h = more_[static_cast<std::size_t>(u)][l];
              const NoteState& ns = (*voice.more)[static_cast<std::size_t>(u - 1)];
              if (h.orbitW > 0 && ns.orbitMode != 0 && orbitLoudest(ns.orbit) >= 1e-5) h.tails.keep(ns.orbit, ns.orbitHz, voice.born, ctx_.cutSamples);
            }
          }
          retireVoice((*pool)[v], ctx_);
          pool->erase(pool->begin() + static_cast<long>(v));
        }
      }
    }
    // A layer gone quiet has no tails left to hear: its rings back to the spares.
    for (auto* t : { poly ? nullptr : &tailsA_, layered ? nullptr : &tailsB_ }) {
      if (t == nullptr) continue;
      for (auto& tail : t->list)
        if (ctx_.spareRings.size() < ctx_.spareRings.capacity()) ctx_.spareRings.push_back(std::move(tail.ring));
      t->list.clear();
    }
  }

  /* The Output on a pair that is heard and was never the generator's: the
     instrument's input, drawn whole or in bands, whose heard pair is the
     picture (Instrument::render). The same stage as the block's, glide and
     all, so going from the generator to the input and back is one gain that
     never jumps. Not the page's: its live input is not heard. */
  void hear(float* left, float* right, int n) {
    const double glide = poleFor(kOutputGlideMs, rate_);
    for (int i = 0; i < n; i++) {
      outputStep(glide);
      if (right) {
        // No Width: the input has no notes to turn (16 Nov), and its pair is heard as it comes.
        left[i] = static_cast<float>(left[i] * outNow_);
        right[i] = static_cast<float>(right[i] * outNow_);
      } else {
        left[i] = static_cast<float>(left[i] * outNow_);
      }
    }
  }
  /* A hand muted (23 Nov, the owner's): with two hands, the lower's sound or
     the upper's taken out before the plane, so it is neither heard nor drawn
     and Scan reads nothing of it - the picture is the sound. A working aid,
     never a setup's: the face sends it as a hand the instrument does not
     keep (Instrument::control's "handMute"), and nothing restores it. Only
     while the hands are two: alone, the lower hand is the instrument. */
  void setMuted(bool lower, bool upper) { muteTo_ = { lower ? 0.0 : 1.0, upper ? 0.0 : 1.0 }; }
  bool muted(int layer) const { return muteTo_[layer == 1 ? 1 : 0] == 0; }
  // Where the Output's gain has got to, for a harness; and a hand's level and cutoff (layer 1 is B's).
  double outputNow() const { return outNow_; }
  double levelNow(int layer) const { return (layer == 1 ? vxB_ : vxA_).level; }
  double cutNow(int layer) const { return (layer == 1 ? vxB_ : vxA_).cut; }
  /* The Output's gain put where it is asked, with no glide: for an
     instrument opening on a project that was turned down, whose first
     samples - an input heard at once, a note held from the start - would
     otherwise come out at unity for the glide's first tenth of a second. */
  void settleOutput() { outNow_ = a_.output; widthNow_ = widthTarget(); }
  double widthNow() const { return widthNow_; }

 private:
  static constexpr double kBendGlideMs = 5, kVibratoHz = 5.5;  // BEND_GLIDE_MS, VIBRATO_HZ
  // OUTPUT_GLIDE_MS and OUTPUT_SNAP, the page's block's: why there.
  static constexpr double kOutputGlideMs = 20, kOutputSnap = 1e-6;
  void outputStep(double glide) {
    outNow_ += (a_.output - outNow_) * glide;
    if (std::fabs(a_.output - outNow_) < kOutputSnap) outNow_ = a_.output;
    // Each hand's mute on the Output's glide, so a hand goes and comes back without a click.
    for (std::size_t h = 0; h < 2; h++) {
      if (muteNow_[h] == muteTo_[h]) continue;
      muteNow_[h] += (muteTo_[h] - muteNow_[h]) * glide;
      if (std::fabs(muteTo_[h] - muteNow_[h]) < kOutputSnap) muteNow_[h] = muteTo_[h];
    }
    // The Width on the Output's glide and snap (the page's widthNow says why): the sound's own, drawn too.
    const double to = widthTarget();
    widthNow_ += (to - widthNow_) * glide;
    if (std::fabs(to - widthNow_) < kOutputSnap) widthNow_ = to;
  }
  double widthTarget() const { return a_.widthDrawn ? a_.drawnWidth : a_.stereoWidth; }
  // LEVEL_GLIDE_MS, LEVEL_SNAP and CUT_SNAP, and the page's levelsStep, where the page says why.
  static constexpr double kLevelGlideMs = 20, kLevelSnap = 1e-6, kCutSnap = 1e-6;
  static void levelsStep(VoiceFx& vx, const LayerTone& t, double k) {
    if (std::isnan(vx.level)) vx.level = t.amp;
    vx.level += (t.amp - vx.level) * k;
    if (std::fabs(t.amp - vx.level) < kLevelSnap) vx.level = t.amp;
    if (vx.cut == t.vcfCutoff) return;
    if (!(t.vcfCutoff > 0) || !(vx.cut > 0)) {
      vx.cut = vx.cutTo = t.vcfCutoff;
      vx.cutLn = vx.cutToLn = std::log(t.vcfCutoff);
      return;
    }
    if (t.vcfCutoff != vx.cutTo) { vx.cutTo = t.vcfCutoff; vx.cutToLn = std::log(t.vcfCutoff); }
    vx.cutLn += (vx.cutToLn - vx.cutLn) * k;
    if (std::fabs(vx.cutToLn - vx.cutLn) < kCutSnap) { vx.cutLn = vx.cutToLn; vx.cut = t.vcfCutoff; }
    else vx.cut = std::exp(vx.cutLn);
  }
  double outNow_ = 1;  // the Output's gain as it glides, a sample at a time
  // Each hand's mute (23 Nov): where its gain is going, nought muted, and where it has got to.
  std::array<double, 2> muteTo_ { 1, 1 }, muteNow_ { 1, 1 };
  double widthNow_ = 1;  // and the Width's
  static constexpr double kClockHyst = 0.01;

  // JavaScript's `| 0`: towards nought, and a value past 32 bits wrapped.
  static int toInt32(double v) {
    if (!std::isfinite(v)) return 0;
    const double t = std::trunc(v);
    const double m = std::fmod(t, 4294967296.0);
    const double u = m < 0 ? m + 4294967296.0 : m;
    return static_cast<int>(static_cast<std::uint32_t>(u));
  }

  // The plane's echo and chorus, which layer A has in its tone and layer B
  // of its own.
  static bool setPlaneTime(PlaneTimeTone& p, std::string_view field, double v) {
    if (field == "delayMix") p.delayMix = v;
    // Space (30 Nov): the width, the turn in radians, the swing in hertz, the offset in ms, the whole circle.
    else if (field == "spaceWidth") p.spaceWidth = v;
    else if (field == "spaceTurn") p.spaceTurn = v;
    else if (field == "spaceSwingHz") p.spaceSwingHz = v;
    else if (field == "spaceOffsetMs") p.spaceOffsetMs = v;
    else if (field == "spaceFull") p.spaceFull = v != 0;
    // The Rotary (8 Dec): its Mix, Speed and Width as shares, and the brake.
    else if (field == "rotaryMix") p.rotaryMix = v;
    else if (field == "rotarySpeed") p.rotarySpeed = v;
    else if (field == "rotaryWidth") p.rotaryWidth = v;
    else if (field == "rotaryBrake") p.rotaryBrake = v != 0;
    else if (field == "delayMs") p.delayMs = v;
    else if (field == "delayFeedback") p.delayFeedback = v;
    else if (field == "delayPingPong") p.delayPingPong = v != 0;
    else if (field == "delayTone") p.delayTone = v;
    else if (field == "delayLowCut") p.delayLowCut = v;
    else if (field == "delayWidth") p.delayWidth = v;
    else if (field == "delayWow") p.delayWow = v;
    // The Delay's Phosphor fade and its shift in hertz, the Chorus's Drift and its three (1 Dec, drift.h).
    else if (field == "delayPhosphor") p.delayPhosphor = v != 0;
    else if (field == "delayShiftHz") p.delayShiftHz = v;
    else if (field == "chorusDrift") p.chorusDrift = v != 0;
    else if (field == "driftCopies") p.driftCopies = static_cast<int>(v);
    else if (field == "driftWander") p.driftWander = v;
    else if (field == "driftWidth") p.driftWidth = v;
    else if (field == "chorusMix") p.chorusMix = v;
    else if (field == "chorusRate") p.chorusRate = v;
    else if (field == "chorusDepthMs") p.chorusDepthMs = v;
    else if (field == "chorusMs") p.chorusMs = v;
    else if (field == "chorusFeedback") p.chorusFeedback = v;
    else if (field == "phaserMix") p.phaserMix = v;
    else if (field == "phaserRate") p.phaserRate = v;
    else if (field == "phaserDepth") p.phaserDepth = v;
    else if (field == "phaserFeedback") p.phaserFeedback = v;
    else if (field == "reverbMix") p.reverbMix = v;
    else if (field == "reverbSize") p.reverbSize = v;
    else if (field == "reverbTone") p.reverbTone = v;
    else if (field == "reverbPreMs") p.reverbPreMs = v;
    else if (field == "reverbSpread") p.reverbSpread = v;
    // The EQ (17 Nov): gains in dB, frequencies in hertz, the mid's width in octaves.
    else if (field == "eqLow") p.eqLow = v;
    else if (field == "eqLowHz") p.eqLowHz = v;
    else if (field == "eqMid") p.eqMid = v;
    else if (field == "eqMidHz") p.eqMidHz = v;
    else if (field == "eqMidWidth") p.eqMidWidth = v;
    else if (field == "eqHigh") p.eqHigh = v;
    else if (field == "eqHighHz") p.eqHighHz = v;
    else if (field == "eqOn") p.eqOn = v != 0;
    // Its two cuts (23 Nov): where each acts in hertz, and its resonance as a plain Q.
    else if (field == "eqCutLowHz") p.eqCutLowHz = v;
    else if (field == "eqCutLowQ") p.eqCutLowQ = v;
    else if (field == "eqCutHighHz") p.eqCutHighHz = v;
    else if (field == "eqCutHighQ") p.eqCutHighQ = v;
    else return false;
    return true;
  }

  // The plane's shape, which layer A has in its tone and layer B of its own.
  static bool setPlaneShape(PlaneShapeTone& p, std::string_view field, double v) {
    if (field == "planeMirror") p.planeMirror = static_cast<int>(v);
    else if (field == "planeRadius") p.planeRadius = v;
    else if (field == "planeLimit") p.planeLimit = static_cast<int>(v);
    else if (field == "planeScaleX") p.planeScaleX = v;
    else if (field == "planeScaleY") p.planeScaleY = v;
    else if (field == "planeShear") p.planeShear = v;
    else if (field == "planeTwist") p.planeTwist = v;
    else if (field == "planeSnap") p.planeSnap = v;
    // The bend's Soft, nought to one, and Each note (30 Nov).
    else if (field == "planeSoft") p.planeSoft = v;
    else if (field == "planeEach") p.planeEach = v != 0;
    // The type, and Spin's (1 Dec): the rate by note (1) or in hertz (0), its two rates, the hand, the mix and Low keep.
    else if (field == "planeType") p.planeType = static_cast<int>(v);
    else if (field == "spinByNote") p.spinByNote = v != 0;
    else if (field == "spinRatio") p.spinRatio = v;
    else if (field == "spinHz") p.spinHz = v;
    else if (field == "spinHand") p.spinHand = v;
    else if (field == "spinMix") p.spinMix = v;
    else if (field == "spinLowKeep") p.spinLowKeep = v;
    // Orbit's (1 Dec): its Ring and its Colour, each nought to one.
    else if (field == "orbitRing") p.orbitRing = v;
    else if (field == "orbitColour") p.orbitColour = v;
    else if (field == "orbitMallet") p.orbitMallet = v;
    else return false;
    return true;
  }

  // A layer's numeric fields, which both layers have.
  static bool setLayerNumber(LayerSettings& t, std::string_view field, double v) {
    if (field == "amp") t.amp = v;
    else if (field == "attackMs") t.env.attackMs = v;
    else if (field == "decayMs") t.env.decayMs = v;
    else if (field == "sustain") t.env.sustain = v;
    else if (field == "releaseMs") t.env.releaseMs = v;
    else if (field == "fAttackMs") t.fenv.attackMs = v;
    else if (field == "fDecayMs") t.fenv.decayMs = v;
    else if (field == "fSustain") t.fenv.sustain = v;
    else if (field == "fReleaseMs") t.fenv.releaseMs = v;
    // The drawn envelopes' delay and hold (18 Nov), in milliseconds.
    else if (field == "envDelayMs") t.env.delayMs = v;
    else if (field == "envHoldMs") t.env.holdMs = v;
    else if (field == "fDelayMs") t.fenv.delayMs = v;
    else if (field == "fHoldMs") t.fenv.holdMs = v;
    // The filter's envelope's Velocity (23 Nov): how much of its sweep follows how hard the key went, nought to one.
    else if (field == "fVelocity") t.fenv.velAmount = v;
    else if (field == "morph") t.morph = v;
    else if (field == "width") t.width = v;
    else if (field == "table") t.table = v;
    else if (field == "modRatio") t.modRatio = v;
    else if (field == "fmIndex") t.fmIndex = v;
    else if (field == "warp") t.warp = v;
    else if (field == "warpAt") t.warpAt = v;
    else if (field == "scan") t.scan = v;
    else if (field == "scanHold") t.scanHold = v;
    else if (field == "ringMix") t.ringMix = v;
    else if (field == "syncRatio") t.syncRatio = v;
    else if (field == "subLevel") t.subLevel = v;
    else if (field == "subOctave") t.subOctave = static_cast<int>(v);
    else if (field == "unison") t.unison = v;
    else if (field == "unisonCents") t.unisonCents = v;
    else if (field == "drive") t.drive = v;
    else if (field == "fold") t.fold = v;
    else if (field == "crushBits") t.crushBits = v;
    else if (field == "crushHz") t.crushHz = v;
    else if (field == "vcfType") t.vcfType = static_cast<int>(v);
    else if (field == "vcfCutoff") t.vcfCutoff = v;
    else if (field == "vcfQ") t.vcfQ = v;
    else if (field == "vcfTrack") t.vcfTrack = v;
    else if (field == "vcfEnv") t.vcfEnv = v;
    else return false;
    return true;
  }

  /* The page's `Math.max(0, Math.min(1, tone.scan || 0)) * Math.max(0,
     Math.min(1, tone.scanHold)) * SCAN_MOST`: a NaN depth is nought, a NaN
     hold carries through and is not more than nought, so plays no Scan. */
  static double scanWeight(const LayerSettings& t) {
    const double depth = std::isnan(t.scan) ? 0 : t.scan;
    return jsMax(0.0, jsMin(1.0, depth)) * jsMax(0.0, jsMin(1.0, t.scanHold)) * kScanMost;
  }

  /* Scan's tick: kScanRate a second of this core's samples, a sixtieth apart
     however the blocks fall. At each a layer goes from the table it was
     fading to, to the latest it has been given; `scanX` is how far through the
     tick this sample is. The page's `scanAdvance`. */
  void scanAdvance() {
    scanClock_ += 1;
    if (scanClock_ >= scanPer_) {
      scanClock_ -= scanPer_;
      vxA_.scanPrev = vxA_.scanNext; vxA_.scanNext = a_.scanTable;
      vxB_.scanPrev = vxB_.scanNext; vxB_.scanNext = b_.scanTable;
      // Painting: each painted voice from the table it was fading to, to its own latest.
      if (painting_) {
        for (auto* pool : { &voices_, &voicesB_ })
          for (auto& v : *pool) if (v.painted) { v.paintPrev = v.paintNext; v.paintNext = v.paintTable; }
      }
      scanHead_[0] = scanHeadOf(voices_, phaseL_);
      scanHead_[1] = scanHeadOf(voicesB_, NAN);
    }
    vxA_.scanX = vxB_.scanX = scanClock_ / scanPer_;
  }

  // The accumulator read as the page reads it: plainly, or with `|| 0`, which
  // also turns a NaN into nought.
  double mod(int k) const { return genMod_[static_cast<std::size_t>(k)]; }
  double modB(int k) const { return genModB_[static_cast<std::size_t>(k)]; }
  double modOr0(int k) const { const double v = mod(k); return std::isnan(v) ? 0 : v; }
  double modBOr0(int k) const { const double v = modB(k); return std::isnan(v) ? 0 : v; }

  /* loopGlideStart: once a block, the glide's pole for the rate, and which
     slots are walked. Until 18 Dec a slot no push reached forgot where it had
     glided to, so a push that came back started where it was asked (11 Nov);
     the owner chose then that a push from rest fades in instead, since a
     lane lifting the Picture amount off nought clicked on a held chord. The
     fade in and out is the stage's switch, and so goes with switchMs: at
     nought, the parity's handle on the switch as it was, a push starts where
     it is asked and stops at once, as before. */
  void loopGlideStart() {
    loopGlide_ = poleFor(kLoopGlideMs, rate_);
    std::fill(loopSeen_.begin(), loopSeen_.end(), 0);
    for (const auto& route : routes_)
      if (route.loop && route.slot >= 0 && route.slot < slots_) loopSeen_[static_cast<std::size_t>(route.slot)] = 1;
    // A slot is walked while a route asks for it and, once none does, until its push has gone (sumRoutes).
    loopFade_ = a_.switchMs > 0;
    loopLive_.clear();
    for (std::size_t s = 0; s < loopOn_.size(); s++) {
      if (!loopSeen_[s] && !loopFade_) { loopOn_[s] = 0; loopNow_[s] = loopNowB_[s] = 0; }
      if (loopSeen_[s] || loopOn_[s]) loopLive_.push_back(static_cast<int>(s));
    }
  }

  /* HELD_RAMP and the page's heldAim: every held route's sum on a slot,
     walked in a straight line over a block to where the routes put it,
     rather than stepped at the block's top, where on the FM depth a step was
     a click on every note struck (the page says why). */
  void heldAim() {
    std::fill(heldTo_.begin(), heldTo_.end(), 0.0);
    std::fill(heldToB_.begin(), heldToB_.end(), 0.0);
    for (const auto& route : routes_) {
      if (route.index >= 0 || route.loop || route.slot < 0 || route.slot >= slots_) continue;
      const auto s = static_cast<std::size_t>(route.slot);
      heldTo_[s] += route.unipolar ? route.amount * (1 - route.held) / 2 : route.amount * route.held;
      heldToB_[s] += route.unipolar ? route.amountB * (1 - route.heldB) / 2 : route.amountB * route.heldB;
    }
    heldMoves_ = 0;
    const int ramp = static_cast<int>(std::fmax(0.0, jsRound(a_.heldRamp)));
    for (std::size_t s = 0; s < static_cast<std::size_t>(std::max(0, slots_)) && s < heldNow_.size(); s++) {
      if (!heldStarted_ || ramp == 0 || !std::isfinite(heldNow_[s]) || !std::isfinite(heldNowB_[s])) {
        heldNow_[s] = heldTo_[s]; heldNowB_[s] = heldToB_[s];
      }
      if (heldNow_[s] == heldTo_[s] && heldNowB_[s] == heldToB_[s]) continue;
      heldFrom_[s] = heldNow_[s];
      heldFromB_[s] = heldNowB_[s];
      heldMoving_[heldMoves_++] = static_cast<int>(s);
    }
    heldStarted_ = true;
    heldLeft_ = heldMoves_ > 0 ? ramp : 0;
    heldRampN_ = ramp;
  }

  void sumRoutes() {
    /* The walk is a smooth step over the block since 8 Dec, not a straight
       line. The line turned a step at the block's top into a slope, but a
       line has a corner at each end, and on the FM depth a corner is heard:
       in Dyad and Mono, where the voice sounding is the one whose index a
       new note's velocity or envelope moves, Bass under the felt piano's Key
       and Envelope routes read 0.0046 on the both-ways measure (clicks.py)
       where Poly, whose new voice starts from nought, reads nothing, and
       smooth 0.0001. A one-pole after the line rounded the corners as well,
       but never arrived: a block on, the sound was still 0.13 from the
       step's through a fold (core_tests.py's held walk). The smooth step
       arrives where the line did, at the block's end exactly, and is
       steepest in its middle at one and a half times the line's slope. */
    if (heldLeft_ > 0) {
      heldLeft_--;
      const double x = static_cast<double>(heldRampN_ - heldLeft_) / heldRampN_;
      const double c = x * x * (3 - 2 * x);
      for (std::size_t m = 0; m < heldMoves_; m++) {
        const auto s = static_cast<std::size_t>(heldMoving_[m]);
        if (heldLeft_ == 0) { heldNow_[s] = heldTo_[s]; heldNowB_[s] = heldToB_[s]; }
        else if (kHeldSmooth) {
          heldNow_[s] = heldFrom_[s] + (heldTo_[s] - heldFrom_[s]) * c;
          heldNowB_[s] = heldFromB_[s] + (heldToB_[s] - heldFromB_[s]) * c;
        } else {  // the line as it was walked until 8 Dec, a step a sample, to the bit
          heldNow_[s] += (heldTo_[s] - heldFrom_[s]) / heldRampN_;
          heldNowB_[s] += (heldToB_[s] - heldFromB_[s]) / heldRampN_;
        }
      }
    }
    for (std::size_t s = 0; s < genMod_.size(); s++) {
      genMod_[s] = static_cast<float>(heldNow_[s]);
      genModB_[s] = static_cast<float>(heldNowB_[s]);
    }
    for (const auto& route : routes_) {
      if (route.slot < 0 || route.slot >= slots_) continue;  // the page's typed array ignores the write
      if (route.index < 0 && !route.loop) continue;  // held: heldNow_ has it
      const auto s = static_cast<std::size_t>(route.slot);
      const bool osc = route.index >= 0;
      const double o = osc ? lfos_[static_cast<std::size_t>(route.index)].value : 0;
      double value = osc ? o : route.held, valueB = osc ? o : route.heldB;
      /* The picture's push, glided a sample at a time rather than stepped at
         each frame (the page's sumRoutes) - since 18 Dec the push, the read
         at its depth, and not the read alone. The depth is the Picture
         amount's, and gliding only the read let the amount step: a host's
         automation of it moved the push at each block's top, and crossing
         nought made the stage's routes or dropped them whole, so the fold's
         push arrived or left in one sample - a click at every crossing on a
         held chord (core/tests/pieces/picturegrade.py). Now a slot's push
         starts from nought when a route first asks for it, and once none
         does it glides back to nought before the slot rests, so the voice's
         shaper is never switched in or out under a push that jumps (with
         switchMs at nought, the switch as it was, see loopGlideStart). Summed
         over the slot's routes first, so two on one slot glide as one. */
      if (route.loop && !osc) {
        loopTo_[s] += route.unipolar ? route.amount * (1 - value) / 2 : route.amount * value;
        loopToB_[s] += route.unipolar ? route.amountB * (1 - valueB) / 2 : route.amountB * valueB;
        continue;
      }
      genMod_[s] = static_cast<float>(genMod_[s] + (route.unipolar ? route.amount * (1 - value) / 2 : route.amount * value));
      genModB_[s] = static_cast<float>(genModB_[s] + (route.unipolar ? route.amountB * (1 - valueB) / 2 : route.amountB * valueB));
    }
    for (const int at : loopLive_) {
      const auto s = static_cast<std::size_t>(at);
      if (!loopOn_[s] && !loopFade_) { loopNow_[s] = loopTo_[s]; loopNowB_[s] = loopToB_[s]; }
      loopNow_[s] += (loopTo_[s] - loopNow_[s]) * loopGlide_;
      loopNowB_[s] += (loopToB_[s] - loopNowB_[s]) * loopGlide_;
      loopTo_[s] = loopToB_[s] = 0;
      // Gone: no route asks for it and what is left is far under anything heard (a millionth of a slot's span).
      if (!loopSeen_[s] && std::fabs(loopNow_[s]) < 1e-6 && std::fabs(loopNowB_[s]) < 1e-6) {
        loopNow_[s] = loopNowB_[s] = 0;
        loopOn_[s] = 0;
        continue;
      }
      loopOn_[s] = 1;
      genMod_[s] = static_cast<float>(genMod_[s] + loopNow_[s]);
      genModB_[s] = static_cast<float>(genModB_[s] + loopNowB_[s]);
    }
  }

  struct Registration { std::array<double, 9> at {}, weights {}; };

  // The drawbars' weights from the bars and their pushes, worked out again
  // only when a level moves.
  const std::array<double, 9>& registration(const LayerSettings& t, Registration& into, const std::vector<float>& m) {
    bool moved = false;
    for (std::size_t k = 0; k < 9; k++) {
      const double raw = m[static_cast<std::size_t>(slot::Drawbar) + k], push = std::isnan(raw) ? 0 : raw;
      const double level = std::fmax(0.0, std::fmin(8.0, t.bars[k] + push * 8));
      if (level != into.at[k]) { into.at[k] = level; moved = true; }
    }
    if (moved) drawbarWeights(into.at, into.weights);
    return into.weights;
  }

  // What `bars` is for the layer's shape. One drawn cycle for the page: layer
  // B draws with layer A's.
  WaveTables tablesFor(const LayerSettings& t, Registration& into, const std::vector<float>& m) {
    WaveTables w;
    if (t.shapeName == "drawbars") w.weights = &registration(t, into, m);
    else if (t.shapeName == "drawn") w.cycle = a_.cycle.get();
    else if (t.shapeName == "wavetable") w.bank = a_.wavetable.get();
    return w;
  }

  // And the heard pair's plane where `heard`: the block's alone, which sets it up (`effect` has no heard pair of its own).
  void planeTick(double dt, bool heard = false) {
    // Each pushed from its instance's slots (R1), in the order the old slots were read.
    using slot::rack;
    const PlanePushes a { modOr0(rack(kRackPlane, 0)), modOr0(rack(kRackPlane, 1)), modOr0(rack(kRackDelay, 0)),
                          modOr0(rack(kRackDelay, 1)), 0, modOr0(rack(kRackPhaser, 0)), modOr0(rack(kRackDelay, 2)),
                          modOr0(rack(kRackReverb, 0)), modOr0(rack(kRackReverb, 1)), modOr0(rack(kRackReverb, 2)),
                          modOr0(rack(kRackSpace, 0)), modOr0(rack(kRackRotary, 0)), modOr0(rack(kRackRotary, 1)) };
    const PlanePushes b { modBOr0(rack(kRackPlane, 0)), modBOr0(rack(kRackPlane, 1)), modBOr0(rack(kRackDelay, 0)),
                          modBOr0(rack(kRackDelay, 1)), modBOr0(rack(kRackPlane, 2)), modBOr0(rack(kRackPhaser, 0)),
                          modBOr0(rack(kRackDelay, 2)), modBOr0(rack(kRackReverb, 0)), modBOr0(rack(kRackReverb, 1)),
                          modBOr0(rack(kRackReverb, 2)), modBOr0(rack(kRackSpace, 0)), modBOr0(rack(kRackRotary, 0)),
                          modBOr0(rack(kRackRotary, 1)) };
    // And each further module's (R4), from its slot's four by its type, as the types' own are read above.
    for (int k = 0; k < plane_.count(); k++) {
      const int s = plane_.at(k);
      if (s < kRackPlaces) continue;
      const auto at = static_cast<std::size_t>(s);
      const int kind = plane_.kindOf(s);
      const auto pushes = [&](PlanePushes& p, auto read) {
        p = PlanePushes {};
        if (kind == kRackSpace) p.spaceTurn = read(rack(s, 0));
        else if (kind == kRackRotary) { p.rotaryMix = read(rack(s, 0)); p.rotarySpeed = read(rack(s, 1)); }
        else if (kind == kRackPhaser) p.phaser = read(rack(s, 0));
        else if (kind == kRackDelay) { p.echo = read(rack(s, 0)); p.echoTime = read(rack(s, 1)); p.delayTone = read(rack(s, 2)); }
        else if (kind == kRackReverb) { p.reverb = read(rack(s, 0)); p.reverbSize = read(rack(s, 1)); p.reverbTone = read(rack(s, 2)); }
        // A further Plane (R5): its radius and twist; the turn was the first's by history.
        else if (kind == kRackPlane) { p.radius = read(rack(s, 0)); p.twist = read(rack(s, 1)); }
      };
      pushes(pushA_[at], [this](int i) { return modOr0(i); });
      pushes(pushB_[at], [this](int i) { return modBOr0(i); });
    }
    plane_.tick(a_, a, dt, &b_, b, pushA_.data(), pushB_.data());
    if (heard) planeH_.tick(a_, a, dt, &b_, b, pushA_.data(), pushB_.data());
  }

  struct MoreHand {
    BendSettings bend;
    double eachW = 0, pr = 0, pe = 0, pr1 = 0, pe1 = 0;
    int eachWait = 0;
    SpinSettings spin;
    double spinW = 0;
    int spinWait = 0;
    OrbitSettings orbit;
    double orbitW = 0, orbitHighW = 1;
    OrbitTails tails;
  };
  // This block's further Planes on each note: each unit and what it is asked on each hand (planesWanted).
  struct MoreWant { int u = 1; std::array<bool, 2> each {}, spin {}, orbit {}, live {}; };
  std::array<MoreWant, kRackPlanes - 1> moreWant_ {};
  int moreWants_ = 0;
  /* The further Planes' states follow their Planes (R5): a Plane that stands
     in another unit than it did - the first-made deleted, the next taking the
     first's place - takes its fades, tails, level match and every voice's set
     with it, as a module's bank goes with it (R4); a Plane new to a unit starts
     from silence. Asked as the order is set (setRack), between blocks and
     never at a block's start - where it once was, and emptied the Mallet of a
     voice struck between the load and the block - and nothing done unless a
     Plane moved;
     what it copies is plain values in place, so nothing is allocated. Unit 0's
     state is the first-made's own fields, here and in each voice. */
  MoreHand handOfFirst(int l) const {
    const auto k = static_cast<std::size_t>(l);
    MoreHand h;
    h.bend = eachBend_[k]; h.eachW = eachW_[k]; h.pr = eachPr_[k]; h.pe = eachPe_[k]; h.pr1 = eachPr1_[k]; h.pe1 = eachPe1_[k];
    h.eachWait = eachWait_[k]; h.spin = spinOf_[k]; h.spinW = spinW_[k]; h.spinWait = spinWait_[k];
    h.orbit = orbitOf_[k]; h.orbitW = orbitW_[k]; h.orbitHighW = orbitHighW_[k]; h.tails = orbitTails_[k];
    return h;
  }
  void handToFirst(int l, const MoreHand& h) {
    const auto k = static_cast<std::size_t>(l);
    eachBend_[k] = h.bend; eachW_[k] = h.eachW; eachPr_[k] = h.pr; eachPe_[k] = h.pe; eachPr1_[k] = h.pr1; eachPe1_[k] = h.pe1;
    eachWait_[k] = h.eachWait; spinOf_[k] = h.spin; spinW_[k] = h.spinW; spinWait_[k] = h.spinWait;
    orbitOf_[k] = h.orbit; orbitW_[k] = h.orbitW; orbitHighW_[k] = h.orbitHighW; orbitTails_[k] = h.tails;
  }
  static NoteState noteOfFirst(const Voice& v) {
    NoteState n;
    n.bendOs = v.bendOs; n.bendMode = v.bendMode; n.spin = v.spin; n.spinMode = v.spinMode;
    n.orbit = v.orbit; n.orbitMode = v.orbitMode; n.orbitHz = v.orbitHz; n.mallet = v.mallet;
    return n;
  }
  static void noteToFirst(Voice& v, const NoteState& n) {
    v.bendOs = n.bendOs; v.bendMode = n.bendMode; v.spin = n.spin; v.spinMode = n.spinMode;
    v.orbit = n.orbit; v.orbitMode = n.orbitMode; v.orbitHz = n.orbitHz; v.mallet = n.mallet;
  }
  void planesFollow() {
    std::array<int, kRackPlanes> from {};
    bool moved = false;
    for (int u = 0; u < kRackPlanes; u++) {
      const int n = plane_.unitNumber(u);
      from[static_cast<std::size_t>(u)] = u;
      if (n <= 0 || moreNumber_[static_cast<std::size_t>(u)] == n) continue;
      moved = true;
      from[static_cast<std::size_t>(u)] = -1;
      for (int g = 0; g < kRackPlanes; g++) if (moreNumber_[static_cast<std::size_t>(g)] == n) from[static_cast<std::size_t>(u)] = g;
    }
    if (!moved) return;
    std::array<std::array<MoreHand, 2>, kRackPlanes> was = more_;
    for (int l = 0; l < 2; l++) was[0][static_cast<std::size_t>(l)] = handOfFirst(l);
    for (int u = 0; u < kRackPlanes; u++) {
      const int g = from[static_cast<std::size_t>(u)];
      if (g == u) continue;
      for (int l = 0; l < 2; l++) {
        const MoreHand h = g >= 0 ? was[static_cast<std::size_t>(g)][static_cast<std::size_t>(l)] : MoreHand {};
        if (u == 0) handToFirst(l, h); else more_[static_cast<std::size_t>(u)][static_cast<std::size_t>(l)] = h;
      }
      moreNumber_[static_cast<std::size_t>(u)] = plane_.unitNumber(u);
    }
    for (auto* pool : { &voices_, &voicesB_ }) {
      for (auto& v : *pool) {
        std::array<NoteState, kRackPlanes> old;
        old[0] = noteOfFirst(v);
        for (int u = 1; u < kRackPlanes; u++) {
          if (v.more) old[static_cast<std::size_t>(u)] = (*v.more)[static_cast<std::size_t>(u - 1)];
          else old[static_cast<std::size_t>(u)].fresh();
        }
        for (int u = 0; u < kRackPlanes; u++) {
          const int g = from[static_cast<std::size_t>(u)];
          if (g == u) continue;
          NoteState n;
          if (g >= 0) n = old[static_cast<std::size_t>(g)]; else n.fresh();
          if (u == 0) { noteToFirst(v, n); continue; }
          if (!v.more && !ctx_.spareNotes.empty()) {
            v.more = std::move(ctx_.spareNotes.back());
            ctx_.spareNotes.pop_back();
            for (auto& m : *v.more) m.fresh();
          }
          if (v.more) (*v.more)[static_cast<std::size_t>(u - 1)] = n;
        }
      }
    }
  }
  /* What each further Plane asks on each note this block (R5), as the
     first's eachA, spinA and orbitA are worked out: Poly hands only, each
     from its own shape for the hand; live while asked or still fading out. */
  void planesWanted(bool poly, bool layered) {
    moreWants_ = 0;
    for (int k = 1; k < plane_.planeCount() && moreWants_ < kRackPlanes - 1; k++) {
      const int u = plane_.planeUnit(k);
      if (u < 1) continue;
      MoreWant& w = moreWant_[static_cast<std::size_t>(moreWants_++)];
      w.u = u;
      for (int l = 0; l < 2; l++) {
        const bool on = l == 0 ? poly : layered;
        const Rack::Shape& s = plane_.unitShape(u, l == 1);
        const MoreHand& h = more_[static_cast<std::size_t>(u)][static_cast<std::size_t>(l)];
        const auto L = static_cast<std::size_t>(l);
        w.each[L] = on && s.each && s.bends;
        w.spin[L] = on && s.spinEach;
        w.orbit[L] = on && s.orbitEach;
        w.live[L] = w.each[L] || w.spin[L] || w.orbit[L] || h.eachW > 0 || h.spinW > 0 || h.orbitW > 0;
      }
    }
  }
  bool moreLive(int l) const {
    for (int k = 0; k < moreWants_; k++) if (moreWant_[static_cast<std::size_t>(k)].live[static_cast<std::size_t>(l)]) return true;
    return false;
  }
  int moreAsked(int l, int what) const {
    int n = 0;
    for (int k = 0; k < moreWants_; k++) {
      const MoreWant& w = moreWant_[static_cast<std::size_t>(k)];
      const auto L = static_cast<std::size_t>(l);
      n += what == 0 ? w.each[L] : what == 1 ? w.spin[L] : w.orbit[L];
    }
    return n;
  }
  /* A sample's step of each further Plane's fades on a hand (R5), the three
     walks below for each, and the voices' context told which run: the
     first's walks, unit by unit, each over its own state. */
  void moreWalk(int l, double step, int prime) {
    ctx_.moreCount = 0;
    const auto L = static_cast<std::size_t>(l);
    auto& pool = l == 1 ? voicesB_ : voices_;
    for (int k = 0; k < moreWants_; k++) {
      const MoreWant& want = moreWant_[static_cast<std::size_t>(k)];
      if (!want.live[L]) continue;
      const int u = want.u;
      MoreHand& h = more_[static_cast<std::size_t>(u)][L];
      const Rack::Shape& s = plane_.unitShape(u, l == 1);
      VoiceContext::NoteUnit nu;
      nu.unit = u;
      const auto setMode = [&](auto field) {
        for (auto& v : pool) if (v.more) field((*v.more)[static_cast<std::size_t>(u - 1)]);
      };
      // The bend, as eachWalk.
      {
        const bool w = want.each[L];
        bool priming = false;
        if (!w) h.eachWait = 0;
        if (w && h.eachW == 0) {
          if (h.eachWait == 0) {
            h.eachWait = prime + 1;
            setMode([](NoteState& n) { n.bendMode = 0; });
            h.pr = h.pe = h.pr1 = h.pe1 = 0;
          }
          priming = --h.eachWait > 0;
        }
        if (w || h.eachW > 0) {
          if (!priming) h.eachW = w ? std::fmin(1.0, h.eachW + step) : std::fmax(0.0, h.eachW - step);
          if (priming || h.eachW > 0) {
            h.bend = s.bend();
            nu.each = &h.bend; nu.eachW = h.eachW; nu.eachFactor = plane_.factor(); nu.eachLate = eachLate_;
          }
        }
      }
      // Spin, as spinWalk.
      {
        const bool w = want.spin[L];
        bool priming = false;
        if (!w) h.spinWait = 0;
        if (w && h.spinW == 0) {
          if (h.spinWait == 0) { h.spinWait = prime + 1; setMode([](NoteState& n) { n.spinMode = 0; }); }
          priming = --h.spinWait > 0;
        }
        if (w || h.spinW > 0) {
          if (!priming) h.spinW = w ? std::fmin(1.0, h.spinW + step) : std::fmax(0.0, h.spinW - step);
          if (priming || h.spinW > 0) { h.spin = s.spin; nu.spin = &h.spin; nu.spinW = h.spinW; }
        }
      }
      // Orbit, as orbitWalk.
      {
        const bool w = want.orbit[L];
        if (w || h.orbitW > 0) {
          if (w && h.orbitW == 0) setMode([](NoteState& n) { n.orbitMode = 0; });
          h.orbitW = w ? std::fmin(1.0, h.orbitW + step) : std::fmax(0.0, h.orbitW - step);
          h.orbitHighW = orbitThin_ ? std::fmax(0.0, h.orbitHighW - step) : std::fmin(1.0, h.orbitHighW + step);
          if (h.orbitW == 0) h.tails.clear();
          else {
            h.orbit = s.orbit; h.orbit.highW = h.orbitHighW;
            nu.orbit = &h.orbit; nu.orbitW = h.orbitW; nu.orbitHighOut = h.orbitHighW == 0; nu.orbitTails = &h.tails;
          }
        } else {
          h.tails.clear();
        }
      }
      if (nu.each || nu.spin || nu.orbit) ctx_.more[static_cast<std::size_t>(ctx_.moreCount++)] = nu;
    }
  }
  /* Each further Plane's bend matched to Chord's level (R5), as eachMatch
     matches the first's, from its own sums: what went into its bend and what
     came out, followed and the gain applied to the hand's heard pair after
     the first's. A later Plane's Spin or Orbit is linear, so the gain passes
     through it; a later bend is not, and is matched apart, which a level
     match does not mind. */
  void moreMatch(int l, double& x, double& y) {
    const auto L = static_cast<std::size_t>(l);
    for (int k = 0; k < ctx_.moreCount; k++) {
      const VoiceContext::NoteUnit& nu = ctx_.more[static_cast<std::size_t>(k)];
      if (!nu.each) continue;
      MoreHand& h = more_[static_cast<std::size_t>(nu.unit)][L];
      double rx = nu.dry[0], ry = nu.dry[1];
      bendPoint(h.bend, rx, ry);
      h.pr1 += (rx * rx + ry * ry - h.pr1) * eachFollow_;
      h.pe1 += (nu.wet[0] * nu.wet[0] + nu.wet[1] * nu.wet[1] - h.pe1) * eachFollow_;
      h.pr += (h.pr1 - h.pr) * eachFollow_;
      h.pe += (h.pe1 - h.pe) * eachFollow_;
      const double g = std::fmax(0.25, std::fmin(2.0, std::sqrt((h.pr + 1e-12) / (h.pe + 1e-12))));
      const double gw = 1 + (g - 1) * nu.eachW;
      x *= gw; y *= gw;
    }
  }

  /* Each note's fade for a hand (30 Nov), a sample's step, as the plane's own
     stage fades (Plane::step): a bend coming in has its voices' histories
     emptied, runs unheard while they fill (kSwitchPrime), then fades in; and
     its level match starts again. Then the voices' context is told the bend,
     the factor and the fade, or none. */
  void eachWalk(int l, bool want, bool live, double step, int prime) {
    double& w = eachW_[static_cast<std::size_t>(l)];
    int& wait = eachWait_[static_cast<std::size_t>(l)];
    ctx_.each = nullptr;
    if (!live) { wait = 0; return; }
    if (!want) wait = 0;
    bool priming = false;
    if (want && w == 0) {
      if (wait == 0) {
        wait = prime + 1;
        for (auto& v : l == 1 ? voicesB_ : voices_) v.bendMode = 0;
        eachPr_[static_cast<std::size_t>(l)] = 0; eachPe_[static_cast<std::size_t>(l)] = 0;
        eachPr1_[static_cast<std::size_t>(l)] = 0; eachPe1_[static_cast<std::size_t>(l)] = 0;
      }
      priming = --wait > 0;
    }
    if (!priming) w = want ? std::fmin(1.0, w + step) : std::fmax(0.0, w - step);
    if (!priming && w == 0) return;
    eachBend_[static_cast<std::size_t>(l)] = plane_.shapeOf(l == 1).bend();
    ctx_.each = &eachBend_[static_cast<std::size_t>(l)];
    ctx_.eachW = w;
    ctx_.eachFactor = plane_.factor();
    ctx_.eachLate = eachLate_;
  }
  /* Spin's fade on each note for a hand (1 Dec), a sample's step, as Each
     note's: coming in, its voices' states are emptied, it runs unheard while
     their chains fill (kSwitchPrime), then fades in. Then the voices' context
     is told the settings and the fade, or none. */
  void spinWalk(int l, bool want, bool live, double step, int prime) {
    double& w = spinW_[static_cast<std::size_t>(l)];
    int& wait = spinWait_[static_cast<std::size_t>(l)];
    ctx_.spin = nullptr;
    if (!live) { wait = 0; return; }
    if (!want) wait = 0;
    bool priming = false;
    if (want && w == 0) {
      if (wait == 0) {
        wait = prime + 1;
        for (auto& v : l == 1 ? voicesB_ : voices_) v.spinMode = 0;
      }
      priming = --wait > 0;
    }
    if (!priming) w = want ? std::fmin(1.0, w + step) : std::fmax(0.0, w - step);
    if (!priming && w == 0) return;
    spinOf_[static_cast<std::size_t>(l)] = plane_.shapeOf(l == 1).spin;
    ctx_.spin = &spinOf_[static_cast<std::size_t>(l)];
    ctx_.spinW = w;
  }
  /* Orbit's fade on each note for a hand (1 Dec), as Spin's, with no priming:
     a mode's ring starts from silence, which is what a resonator coming in
     sounds like. And the bank's upper four faded out and back by the
     governor's step down (orbitThin_), their rings emptied once out. */
  void orbitWalk(int l, bool want, bool live, double step) {
    double& w = orbitW_[static_cast<std::size_t>(l)];
    double& hw = orbitHighW_[static_cast<std::size_t>(l)];
    ctx_.orbit = nullptr;
    ctx_.orbitTails = nullptr;
    OrbitTails& tails = orbitTails_[static_cast<std::size_t>(l)];
    if (!live) { tails.clear(); return; }
    if (want && w == 0) for (auto& v : l == 1 ? voicesB_ : voices_) v.orbitMode = 0;
    w = want ? std::fmin(1.0, w + step) : std::fmax(0.0, w - step);
    hw = orbitThin_ ? std::fmax(0.0, hw - step) : std::fmin(1.0, hw + step);
    if (w == 0) { tails.clear(); return; }
    ctx_.orbitTails = &tails;
    orbitOf_[static_cast<std::size_t>(l)] = plane_.shapeOf(l == 1).orbit;
    orbitOf_[static_cast<std::size_t>(l)].highW = hw;
    ctx_.orbit = &orbitOf_[static_cast<std::size_t>(l)];
    ctx_.orbitW = w;
    ctx_.orbitHighOut = hw == 0;
  }
  /* Each note's level, matched to Chord's (30 Nov). Bent before the sum, a
     chord is no longer squashed by the bend after it, so Each note comes out
     up to 4.9 dB louder than Chord on a triad through Clip or Fold (the
     study's numbers) and as loud on one note or through Twist or Snap. A
     fixed trim would be wrong by that much one way or the other, so the hand
     is matched as it plays: its unbent heard pair through the same bend at the
     base rate (what Chord would make of it, a little aliased, which a power
     reading does not mind), both powers followed over 100 ms, and the bent
     sum scaled by the root of their ratio, held within -12 and +6 dB and
     faded in with the bend. On one note the two are one bend, so it reads
     unity. Each power through two one-poles of kEachFollowMs in a row: one
     of 100 ms let the chord's own beating through the ratio, a slow tremolo
     whose sidebands read as grit (the sine's dyad through Mirror at -30 dB
     where the bend alone gives the floor, -60), and two of 250 ms take it to
     the bend alone's reading on every sound the study measured. What it
     costs: one base-rate bend a hand (kEachMatchCost), and a level that
     settles on a new chord over about half a second rather than at once. */
  void eachMatch(int l, double& x, double& y) {
    const auto k = static_cast<std::size_t>(l);
    double rx = ctx_.heardDry[0], ry = ctx_.heardDry[1];
    bendPoint(eachBend_[k], rx, ry);
    eachPr1_[k] += (rx * rx + ry * ry - eachPr1_[k]) * eachFollow_;
    eachPe1_[k] += (x * x + y * y - eachPe1_[k]) * eachFollow_;
    eachPr_[k] += (eachPr1_[k] - eachPr_[k]) * eachFollow_;
    eachPe_[k] += (eachPe1_[k] - eachPe_[k]) * eachFollow_;
    const double g = std::fmax(0.25, std::fmin(2.0, std::sqrt((eachPr_[k] + 1e-12) / (eachPe_[k] + 1e-12))));
    const double gw = 1 + (g - 1) * ctx_.eachW;
    x *= gw; y *= gw;
  }

  // --- S10: the governor ------------------------------------------------------

  /* The model was fitted to the page's JavaScript in milliseconds; four of
     its terms were fitted again to the core as WebAssembly, as the site and
     its worklet run it (17 Nov, the owner's call from the listening page,
     web/docs/budget-on-the-core.md): the drawbars dearer, one copy 5.5 to
     9.8 and each of seven 5.3 to 7.8, pink noise 3 to 1.9 and the voice
     filter 4 to 1.4. Each is budget.py's case timed in four runs in node, in
     blocks of 128, and set at the dear end of what the runs gave, since a
     term costed cheaper than it is is the side that glitches. What it costs:
     a drawbar chord of eight in two hands keeps four or five copies rather
     than seven. The other sixteen terms read 0.7 to 1.25 of the median and
     are left as fitted. */
  double voiceCost(const LayerSettings& t, int n, int factor, bool fmRouted, bool syncRouted, bool shapeRouted) const {
    double c = 2.5;
    if (t.noise) c += 1.9;
    else {
      const bool fm = t.fmIndex > 0 || t.warp != 0 || fmRouted, sync = t.syncRatio != 1 || syncRouted;
      const bool ring = t.ringMix > 0, sub = t.subLevel > 0;
      const std::string& s = t.shapeName;
      if (fm || sync || ring || sub || n > 1) {
        const double copy = s == "morph" ? 6.8 : s == "drawbars" ? 7.8 : s == "pulse" ? 2.8 : s == "wavetable" ? 2.2 : 2;
        c += 2.3 + n * (copy + (fm ? 1.9 : 0) + (sync ? 1.6 : 0) + (ring ? 1.3 : 0)) + (sub ? 2.5 : 0);
      } else c += s == "morph" ? 7 : s == "drawbars" ? 9.8 : s == "pulse" ? 2.4 : s == "wavetable" ? 2.5 : 2;
    }
    if (t.drive > 0 || t.fold > 0 || shapeRouted) c += factor == 4 ? 30 : factor == 2 ? 17 : NAN;
    if (t.crushBits > 0 || t.crushHz > 0) c += 2;
    if (t.vcfType > 0) c += 1.4;
    /* Scan (24 Nov): every copy reads two tables a sample while the picture
       moves, which the model did not cost at all, so a unison of seven under
       Scan was costed as seven plain copies and the audio thread ran past its
       deadline with the governor content (the owner's report: the sound
       "almost cuts out"). Fitted natively by budget.py's two Scan cases, a
       saw's one copy and a sine's seven, at the dear end: 3.5 a copy. Counted
       while the hand has a table and a depth, not by the picture's hold,
       which moves continuously and would ask the governor afresh as it did. */
    if (t.scanTable != nullptr && !std::isnan(t.scan) && t.scan > 0 && !t.noise) c += n * kScanCopyCost;  // noise is never scanned
    return c;
  }

  static int liveIn(const std::vector<Voice>& pool) {
    int n = 0;
    for (const auto& v : pool) if (!cutting(v)) n++;
    return n;
  }

  // Releasing before held, inner voices before the outline, and the oldest of a rank.
  /* The pools a block governs: one or both layers' voices. A fixed pair and a
     count rather than a list made each step, which allocated on the audio
     thread twice a step with two hands (G8). */
  struct Pools {
    std::array<std::vector<Voice>*, 2> at {};
    std::size_t n = 0;
    std::vector<Voice>* const* begin() const { return at.data(); }
    std::vector<Voice>* const* end() const { return at.data() + n; }
  };
  Voice* victim(const Pools& pools) {
    Voice* best = nullptr;
    double bestRank = INFINITY;
    for (auto* pool : pools) {
      for (auto& voice : *pool) {
        if (cutting(voice)) continue;
        const double rank = (!voice.held ? 0 : voice.inner ? 1 : 2) * 1e9 + voice.born;
        if (rank < bestRank) { bestRank = rank; best = &voice; }
      }
    }
    return best;
  }

  void govern(bool fmRouted, bool syncRouted, bool shapeRouted, bool planeOn, bool heard, bool twoPlanes, bool dyadUpper,
              bool eachA = false, bool eachB = false, bool spinA = false, bool spinB = false, int orbitA = 0, int orbitB = 0,
              bool shapeRoutedB = false) {
    const bool poly = a_.voices.has_value(), layered = b_.voices.has_value();
    Pools pools;
    if (poly) pools.at[pools.n++] = &voices_;
    if (layered) pools.at[pools.n++] = &voicesB_;
    /* The dyad's two drawn voices, and since 16 Nov what is heard of it: the
       lower note's right, and the upper note's left and right while there is
       one (noise is heard from its drawn pair). Poly's heard pair is one more
       read of each voice's ring, which costs nothing the model can see. */
    int countA = poly ? liveIn(voices_) : 2 + (heard && !a_.noise ? (dyadUpper ? 3 : 1) : 0);
    int countB = layered ? liveIn(voicesB_) : 0;
    const int askedA = unisonAsked(a_), askedB = unisonAsked(b_), askedF = a_.shapeOS == 4 ? 4 : 2;
    // A pass through the plane for each layer's pair, and since 16 Nov again
    // for what is heard of it, which has a plane of its own (planeH_) - but
    // not with the Width on what is drawn too, where the heard mix is drawn.
    const int passes = (1 + (layered ? 1 : 0)) * (twoPlanes ? 2 : 1);
    const double planeCost = plane_.factor() == 1 ? 3.3 : plane_.factor() == 2 ? 30 : plane_.factor() == 4 ? 60 : 0;
    /* Each note (30 Nov): a bend a voice at the Plane's factor, counted per
       voice, and a base-rate bend a hand for its level match. The plane's own
       pass leaves the bend out for that hand, which nonlinearOn says. */
    const int pf = plane_.factor();
    const auto eachCost = [&](bool late) { return pf == 1 ? kEachCostLate : late ? kEachCostLate : pf == 4 ? kEachCost4 : kEachCost2; };
    /* Spin (1 Dec): a pass of it here for each pair it runs on, and on each
       voice of a hand that spins each note. Nothing cheaper keeps its sound,
       so it is not stepped down: it is counted, and the copies and voices
       give way to it as to any other cost of a voice. */
    /* Orbit (1 Dec): the bank of eight a voice, or a pass
       on a pair in Mono and Dyad. Stepped down before a copy or a voice goes:
       the bank's upper four faded out (orbitThin_), which the line says. */
    const auto orbitCost = [&](int kind, bool thin) { return kind == 0 ? 0.0 : thin ? kOrbitBankThinCost : kOrbitBankCost; };
    /* Orbit's rings let go (orbit.h): each as dear as a voice's Orbit, which
       is the same arithmetic less the input, and the first to give way. */
    int tailsA = orbitA != 0 ? orbitTails_[0].ringing() : 0, tailsB = orbitB != 0 ? orbitTails_[1].ringing() : 0;
    /* The further Planes on each note (R5): each a term of a voice's cost as
       the first's are - its bend, Spin and bank - its rings let go as dear as
       a voice's, and a level match a hand for each bend; stepped down with the
       first's, the bends to the base rate and the banks to four, before a copy
       or a voice goes. On the pairs, each runs a pass as the first's does. */
    const int moreEachA = moreAsked(0, 0), moreEachB = layered ? moreAsked(1, 0) : 0;
    const int moreSpinA = moreAsked(0, 1), moreSpinB = layered ? moreAsked(1, 1) : 0;
    const int moreOrbitA = moreAsked(0, 2), moreOrbitB = layered ? moreAsked(1, 2) : 0;
    int moreTails = 0;
    for (int u = 1; u < kRackPlanes; u++)
      for (int l = 0; l < 2; l++) {
        const MoreHand& h = more_[static_cast<std::size_t>(u)][static_cast<std::size_t>(l)];
        if (h.orbitW > 0) moreTails += h.tails.ringing();
      }
    const bool moreEach = moreEachA + moreEachB > 0, moreOrbit = moreOrbitA + moreOrbitB > 0;
    const auto moreVoice = [&](int each, int spin, int orbit, bool late, bool thin) {
      return each * eachCost(late) + spin * kSpinCost + orbit * orbitCost(2, thin);
    };
    const auto tailCost = [&](bool thin) {
      return tailsA * orbitCost(orbitA, thin) + tailsB * orbitCost(orbitB, thin) + moreTails * orbitCost(2, thin);
    };
    const double fixed = (!planeOn ? 0 : passes * ((plane_.nonlinearOn() ? planeCost : 0)
                                                   + (plane_.spinOn() ? kSpinCost : 0)
                                                   + (plane_.driftOn() ? kDriftCost : 0) + (plane_.shiftOn() ? kShiftCost : 0)
                                                   + (plane_.phosphorOn() ? kPhosphorCost : 0)
                                                   + plane_.extraPlaneBends() * planeCost + plane_.extraPlaneSpins() * kSpinCost
                                                   + plane_.extraPlaneOrbits() * kOrbitBankCost
                                                   + (plane_.orbitOn() ? kOrbitBankCost : 0) + rackPairCost())
                                       + (twoPlanes ? 2 : 1) * rackTickCost())
                         + ((eachA ? 1 : 0) + (eachB ? 1 : 0) + moreEachA + moreEachB) * kEachMatchCost;
    const double costA = voiceCost(a_, askedA, askedF, fmRouted, syncRouted, shapeRouted) + (eachA ? eachCost(false) : 0)
                         + (spinA ? kSpinCost : 0) + orbitCost(orbitA, false) + moreVoice(moreEachA, moreSpinA, moreOrbitA, false, false);
    const double costB = voiceCost(b_, askedB, askedF, fmRouted, syncRouted, shapeRoutedB) + (eachB ? eachCost(false) : 0)
                         + (spinB ? kSpinCost : 0) + orbitCost(orbitB, false) + moreVoice(moreEachB, moreSpinB, moreOrbitB, false, false);
    const double tailsAsked = tailCost(false);
    const bool free = ctx_.chordMoved || costA != askedCostA_ || costB != askedCostB_ || fixed != askedFixed_
                      || tailsAsked != askedTails_;
    ctx_.chordMoved = false; askedCostA_ = costA; askedCostB_ = costB; askedFixed_ = fixed; askedTails_ = tailsAsked;
    int nA = askedA, nB = askedB, factor = askedF;
    bool late = false, thin = false;
    if (!free) {
      nA = std::min(nA, vxA_.cap); nB = std::min(nB, vxB_.cap); factor = std::min(factor, govFactor_); late = eachLate_;
      thin = orbitThin_;
    }
    const auto total = [&] {
      return fixed + tailCost(thin) + countA * (voiceCost(a_, nA, factor, fmRouted, syncRouted, shapeRouted) + (eachA ? eachCost(late) : 0)
                               + (spinA ? kSpinCost : 0) + orbitCost(orbitA, thin) + moreVoice(moreEachA, moreSpinA, moreOrbitA, late, thin))
             + countB * (voiceCost(b_, nB, factor, fmRouted, syncRouted, shapeRoutedB) + (eachB ? eachCost(late) : 0)
                         + (spinB ? kSpinCost : 0) + orbitCost(orbitB, thin) + moreVoice(moreEachB, moreSpinB, moreOrbitB, late, thin));
    };
    // A ring let go gives way first, the oldest of the hand with more, faded over the cut.
    while (total() > kVoiceBudget && tailsA + tailsB > 0) {
      const int l = tailsA >= tailsB ? 0 : 1;
      orbitTails_[static_cast<std::size_t>(l)].fadeOldest(ctx_.cutSamples);
      (l == 0 ? tailsA : tailsB)--;
    }
    // Then the further Planes' rings, the first unit's and hand's with any first.
    for (int u = 1; u < kRackPlanes && moreTails > 0 && total() > kVoiceBudget; u++)
      for (int l = 0; l < 2 && moreTails > 0 && total() > kVoiceBudget; l++) {
        OrbitTails& t = more_[static_cast<std::size_t>(u)][static_cast<std::size_t>(l)].tails;
        while (t.ringing() > 0 && moreTails > 0 && total() > kVoiceBudget) { t.fadeOldest(ctx_.cutSamples); moreTails--; }
      }
    if (factor == 4 && total() > kVoiceBudget) factor = 2;
    /* Then Each note down to the base rate, before a copy or a voice goes
       (the owner's, 30 Nov): about a tenth of the cost, and more aliasing on
       a bright sound, which is less to give up than a note. */
    if ((eachA || eachB || moreEach) && pf > 1 && !late && total() > kVoiceBudget) late = true;
    // And Orbit's bank down to its first four harmonics, likewise before a copy or a voice.
    if ((orbitA == 2 || orbitB == 2 || moreOrbit) && !thin && total() > kVoiceBudget) thin = true;
    while (total() > kVoiceBudget) {
      const bool canA = countA > 0 && nA > 1, canB = countB > 0 && nB > 1;
      if (!canA && !canB) break;
      if (canA && (!canB || nA >= nB)) nA--; else nB--;
    }
    while (total() > kVoiceBudget && countA + countB > 1) {
      Voice* voice = victim(pools);
      if (voice == nullptr) break;
      voice->fade = ctx_.cutSamples;
      const bool inA = voice >= voices_.data() && voice < voices_.data() + voices_.size();
      if (inA) countA--; else countB--;
    }
    vxA_.cap = nA; vxB_.cap = nB; govFactor_ = factor; eachLate_ = late && (eachA || eachB || moreEach) && pf > 1;
    orbitThin_ = thin && (orbitA == 2 || orbitB == 2 || moreOrbit);
    int silenced = 0;
    for (auto* pool : pools) for (const auto& v : *pool) if (v.held && cutting(v)) silenced++;
    /* What plays, a hand at a time: the cap, while the hand has voices to play
       it. A hand with none plays nothing thinner than asked, and says so, though
       the cap is kept for the governor's next ask (24 Nov: the face's word on
       the unison stayed after a chord was let go, since nothing frees the cap
       until a chord moves). */
    budget_.units = total(); budget_.asked = { askedA, askedB };
    budget_.unison = { countA > 0 ? nA : askedA, countB > 0 ? nB : askedB };
    budget_.askedFactor = askedF; budget_.factor = factor; budget_.silenced = silenced;
    budget_.eachAsked = eachA || eachB || moreEach; budget_.eachLate = eachLate_;
    budget_.orbitThin = orbitThin_;
  }

  // --- the score's voices -----------------------------------------------------

  struct ScoreVoice { double hz = 0, vel = 0, env = 0, phase = 0; bool attacking = false; long age = 0; };

  double scoreVoice(ScoreVoice& v) const {
    if (v.attacking) {
      v.env += scoreAttack_;
      if (v.env >= 1) { v.env = 1; v.attacking = false; }
    } else if (v.env > 0) {
      v.env *= scoreFade_;
      if (v.env < 1e-5) v.env = 0;
    }
    v.age++;
    if (v.env == 0) return 0;
    v.phase += kTwoPi * v.hz / rate_;
    if (v.phase >= kTwoPi) v.phase -= kTwoPi;
    return v.vel * v.env * std::sin(v.phase);
  }

  double rate_;
  int slots_;
  std::vector<Lfo>& lfos_;
  Random random_;
  Tone a_;
  LayerBSettings b_;
  std::vector<float> genMod_, genModB_;
  /* Where each slot's picture push has glided to, on each hand, and where it
     is going this sample; whether it is still arriving or leaving, and whether
     a route asks for it this block; and the slots doing either, in order. */
  std::vector<double> loopNow_, loopNowB_, loopTo_, loopToB_;
  std::vector<char> loopOn_, loopSeen_;
  std::vector<int> loopLive_;
  double loopGlide_ = 1;
  bool loopFade_ = true;
  bool shapeAskedA_ = false, shapeAskedB_ = false;  // each hand's shaper asked for by its settings or routes, not by a fade-out  // a push from rest fades in and a dropped one out (switchMs above nought)
  // Where each slot's held routes have walked to, where they are going, where they set out from, and which are moving (the page's heldNow).
  std::vector<double> heldNow_, heldNowB_, heldTo_, heldToB_, heldFrom_, heldFromB_;
  int heldRampN_ = 1;  // how many samples the walk under way takes
  std::vector<int> heldMoving_;
  std::size_t heldMoves_ = 0;
  int heldLeft_ = 0;
  bool heldStarted_ = false;
  std::vector<Route> routes_;
  Registration barsA_, barsB_;

  double phaseL_ = 0, phaseR_ = 0;
  // The dyad's change of interval (16 Nov): the ratio it was at, the right as
  // it was and its oscillator, and how far through the crossfade (one is done).
  static constexpr double kDyadFadeMs = 30;
  double dyadRatio_ = 0, oldRatio_ = 1, oldPhase_ = 0, dyadX_ = 1;
  bool oldUpper_ = false;  // whether the right's old note was an upper note, heard as one, when its crossfade began
  bool rightOnHand_ = false;  // whether the right's crossfade is a lone note's leap, on the handover's line
  // The heard upper note's gain last sample, and the old upper's when its crossfade began (24 Nov).
  double upperGain_ = 1, oldGain_ = 1;
  Osc oldOsc_;
  // A note handed between the dyad's places (16 Nov): the lower place's leaving note, its pitch against
  // the new and its oscillators, how far through (one is done), and whether it was the lower let go.
  double handPhase_ = 0, handRatio_ = 1, handX_ = 1;
  // How far the handover's arriving note is in at handX_ of the way: a smooth step, with no corner at either end.
  static double handCurve(double x) { return x * x * (3 - 2 * x); }
  bool handDown_ = false;
  bool handLower_ = false;  // a handover of the lower place alone, the upper's crossfade its own (24 Nov)
  /* The gains a crossfade's leaving note and the right's old note start
     from: one, unless the crossfade before was interrupted, when each is the
     gain the note had reached (24 Nov). */
  double handScale_ = 1, oldScale_ = 1;
  /* A note whose crossfade was interrupted by the next change of the dyad,
     going on to silence from the gain it had over kDyadFadeMs (24 Nov, the
     owner's clicks on Harmonic tone): until then the next change dropped it
     in one sample. In the lower place (the drawn left and the heard lower
     right), the drawn right, or the heard upper slots. Its pitch is a ratio
     to the pair's, carried through each change, as the others' are. */
  struct Ghost {
    enum Where { Lower, Right, Upper } where = Lower;
    double ratio = 1, phase = 0, gain = 0, x = 1, now = 0;
    Osc osc[3];
  };
  std::array<Ghost, 4> ghosts_ {};
  // All Sound Off (soundOff): its fade's length and what is left of it, in samples, and the gain this sample.
  static constexpr double kHushMs = 3;
  int hushLen_ = 1, hushLeft_ = 0;
  double hushNow_ = 1;
  bool hushing() const { return hushLeft_ > 0 || hushNow_ != 1; }
  /* A note come while All Sound Off fades: the cut finished first, so the
     note starts from silence, and true. Asked on gate's first line, beside
     the reset it implies (lonenote.py's null takes that line out whole). */
  bool hushedFirst() {
    if (!hushing()) return false;
    hushed();
    return true;
  }
  // The fade done, or a note come first: everything soundOff names emptied, and the gain back to one.
  void hushed() {
    for (auto* pool : { &voices_, &voicesB_ }) {
      for (auto& v : *pool) retireVoice(v, ctx_);
      pool->clear();
    }
    for (auto* t : { &tailsA_, &tailsB_ }) {
      for (auto& tail : t->list)
        if (ctx_.spareRings.size() < ctx_.spareRings.capacity()) ctx_.spareRings.push_back(std::move(tail.ring));
      t->list.clear();
    }
    for (auto& t : orbitTails_) t.clear();
    for (auto& unit : more_) for (auto& h : unit) h.tails.clear();
    for (auto& g : ghosts_) { g.x = 1; g.now = 0; }
    env_.reset(0); fenv_.reset(0);
    plane_.silence(); planeH_.silence();
    for (auto& v : score_) { v.env = 0; v.attacking = false; }
    scoreStruck_ = 0;
    hushLeft_ = 0;
    hushNow_ = 1;
  }
  // A ghost made: in a free place, or over the quietest, whose drop is the least.
  void ghost(Ghost::Where where, double ratio, double phase, double gain, const Osc& a, const Osc& b, const Osc& c) {
    if (!(std::fabs(gain) > 1e-6)) return;
    Ghost* at = &ghosts_[0];
    for (auto& g : ghosts_) {
      if (g.x >= 1 && g.now == 0) { at = &g; break; }
      if (std::fabs(g.now) < std::fabs(at->now)) at = &g;
    }
    at->where = where; at->ratio = ratio; at->phase = phase; at->gain = gain; at->x = 0; at->now = gain;
    at->osc[0] = a; at->osc[1] = b; at->osc[2] = c;
  }
  /* A new crossfade of the lower place: one still under way leaves its
     leaving note as a ghost, and the note it was bringing in leaves from the
     gain it had reached. */
  void handOver(double prevHz, double hz) {
    if (handX_ < 1) {
      ghost(Ghost::Lower, handRatio_ * prevHz / hz, handPhase_, (1 - handCurve(handX_)) * handScale_, handOscL_, handOscR_, handOscR_);
      handScale_ = handCurve(handX_);
    } else {
      handScale_ = 1;
    }
    handX_ = 0;
  }
  Osc handOscL_, handOscR_;
  /* The dyad heard as two voices (16 Nov): the lower note's right, and the
     upper note's left and right, each with its own oscillator (and the one it
     is crossfading from), shaper, crush and filter. The lower note's left is
     the drawn left. */
  struct HeardVoice {
    Osc osc, oscOld;
    Shaper shp { 2, lowpassTaps(2) };
    Crush cr;
    VcfState vcf;
    bool ran = false;  // whether it ran last sample
    int tail = 0;      // samples it still runs on, emptying, after its note has gone
  };
  /* How long a slot runs on: the shaper's two histories, 32 samples of input
     and 32 of the oversampled, and as long again for the filter's ring. */
  static constexpr int kHeardTail = 128;
  // And how quiet a slot's filter has to be before the slot stops, once its tail is out.
  static constexpr double kHeardRing = 1e-6;
  std::array<HeardVoice, 3> heardDyad_;
  const float* inBuf_ = nullptr;
  int inLen_ = 0;
  struct { bool low = true; long since = 0, period = 0; } clock_;
  bool gated_ = false;
  Mseg env_, fenv_;
  StrikeSmooth envSmooth_, fenvSmooth_;
  std::array<StrikeSmooth, 2> lfoEase_ {};  // each LFO begun again on a note, carried from where it was (lfoStrike)
  std::array<double, 2> struck_ {};
  Mseg menv_;          // the Envelope card's own, one for the generator
  bool menvHeld_ = false;  // and whether it is open, so a gate is sent only on a change
  void menvGate(bool open) {
    if (open == menvHeld_) return;
    menvHeld_ = open;
    menv_.gate(open, 1);
  }
  bool freqStarted_ = false;
  bool switchStarted_ = false;  // the page's switchStarted
  bool pastDue_ = false;  // the shapers to be run over the wave's past at the next sample (reswing says why)
  double freqNow_ = 0;
  // The pitch last asked for, and whether the way to it is a new note's slew (see the loop).
  double freqAim_ = 0, slewFrom_ = 0;
  int slewLeft_ = 0;
  double trackOct_ = 0, trackX_ = 1;  // a leap's filter pitch, octaves off the note's, and how far across
  bool noteLeap_ = false;  // a new note further than kNoteLeapOctaves, crossfaded as a change of interval is
  // A note's slew where nothing glides it: under any glide anyone would hear as one, over the slope's step.
  static constexpr double kNoteSlewMs = 2;
  // How far a new note may slide; further, it is crossfaded in beside the old (see the loop).
  static constexpr double kNoteLeapOctaves = 1;
  std::array<double, 2> glideFrom_ {};  // each layer's last note's pitch, for Poly's glide out of silence
  double bendNow_ = 0, vibNow_ = 0, vibPhase_ = 0;  // the bend and the vibrato as they glide, and its cycle
  VcfState vcfL_, vcfR_;
  std::vector<Voice> voices_, voicesB_;
  RingTails tailsA_, tailsB_;  // each layer's rings let go, heard out on the left (16 Nov)
  Rack::Stores* stores_ = nullptr;
  Rack plane_;
  Rack planeH_;  // what is heard, set and ticked as plane_ is (16 Nov)
  // The further modules' tones (R4), by slot, each hand's, which both racks read; and their pushes this sample.
  std::array<PlaneLayerTone, kRackSlots> extraA_ {}, extraB_ {};
  std::array<PlanePushes, kRackSlots> pushA_ {}, pushB_ {};
  VoiceContext ctx_;
  Quantiser qA_;
  double lastHz_ = 0;
  unsigned strikesSeen_ = 0;  // the amp envelope's starts Orbit's Mallet has struck at (Mseg::starts)
  double scoreAttack_;
  std::array<ScoreVoice, 4> score_;
  double scoreFade_ = 0;
  int scoreStruck_ = 0;
  VoiceFx vxA_, vxB_;
  double scanPer_ = rate_ / kScanRate, scanClock_ = 0;
  std::array<double, 2> scanHead_ { { -1, -1 } };
  double askedCostA_ = -1, askedCostB_ = -1, askedFixed_ = -1, askedTails_ = -1;
  int govFactor_ = 4;
  Budget budget_;
  // Each note (30 Nov): each hand's bend, its fade and priming, its level match's two powers, and the step down.
  std::array<BendSettings, 2> eachBend_ {};
  std::array<double, 2> eachW_ {}, eachPr_ {}, eachPe_ {}, eachPr1_ {}, eachPe1_ {};
  std::array<int, 2> eachWait_ {};
  double eachFollow_ = poleFor(kEachFollowMs, rate_);
  bool eachLate_ = false;
  // Spin on each note (1 Dec): each hand's settings, and its fade and priming.
  std::array<SpinSettings, 2> spinOf_ {};
  std::array<double, 2> spinW_ {};
  std::array<int, 2> spinWait_ {};
  // Orbit on each note (1 Dec): each hand's settings, its fade, the bank's upper four's, and the step down.
  std::array<OrbitSettings, 2> orbitOf_ {};
  std::array<double, 2> orbitW_ {}, orbitHighW_ { 1, 1 };
  std::array<OrbitTails, 2> orbitTails_ {};
  bool orbitThin_ = false;
  /* The further Planes on each note (R5): each unit's state for each hand -
     what the fields above are for the first-made's - by the rack's unit (1
     to 3; 0 is the first's, above), and which Plane, by number, each unit's
     state here belongs to, so a Plane that moves unit (the first-made
     deleted) takes its fades, tails and voices' sets with it (planesFollow). */
  std::array<std::array<MoreHand, 2>, kRackPlanes> more_ {};
  std::array<int, kRackPlanes> moreNumber_ { { 1, 0, 0, 0 } };
  bool painting_ = false;
  Shaper shapeL_, shapeR_;
  Crush crushL_, crushR_;
  Osc oscL_, oscR_;
  NoiseState noiseL_, noiseR_;
};

}  // namespace scope
