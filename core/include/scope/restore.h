// A setup loaded into the instrument: the page's `restore`, ported for what
// it does to the sound - both layers of the generator, the keyboard, the
// LFOs, the routings, the key, the quantiser and the tempo,
// the plane, the echo, the arpeggiator, the score and the morph's
// ends - and for the settings it keeps for pieces still to
// come (the photocell). It is held to the page's own `restore`, run in a
// browser, by core/tests/core_tests.py.
//
// The page's `restore` writes each value into a control and fires the
// control's handler, so what a setup means is two things at once: what the
// browser makes of a value written into a slider or a menu, and what the
// handler then does with it. Both are here. `Controls` is the browser's part -
// a slider clamps what it is given to its range and snaps it to its step,
// half-way up, and takes its middle for anything that is not a number; a menu
// given a value it has not got has nothing chosen, and reads "" - for the
// sliders and menus the page has (scope/panel_controls.h). `restoreSetup` is
// the handlers' part, in the order `restore` fires them, each with its law:
// hundredths, tenths, degrees, the cutoff's steps, a resonance as a Q.
//
// What differs from the page, and why, so nobody goes looking:
//
// - The view's half of a setup (the display, the trigger, the channels, the
//   filter, the beam, the panes) is the page's to apply. Its sliders are
//   written into the panel as the page writes them, so the morph can walk
//   them; what they then do is the page's.
// - The drawn cycles' tables are built again only for a slot whose points
//   have changed. The page builds all four on every restore; the tables are
//   the same either way, and each costs some 25 ms.
// - The cycles are the page's from the first restore on: a Brain starts with
//   none, where the page starts with its defaults, and the plugin restores
//   before it plays.
// - "Now", where restore asks for it (setting the tempo re-bases the bar), is
//   the clock's `now()`, which its owner keeps up to date; the page asks
//   `performance.now()`.
// - Two fields the page passes on raw are taken by their truth or their
//   name: `just` (anything truthy is just) and an LFO's shape (any shape the
//   page does not know plays a sine). The page keeps the raw value as well,
//   which only its panel reads. `gen`, the kind of generator, is read by
//   nothing since G2 took the drawings: the waveform is the only kind, and
//   version 10 of the code (setup.h) writes it as that.
// - A legacy LFO destination naming something on Object.prototype ("toString")
//   is not followed; the page would take the function for a destination.

#pragma once

#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "scope/beam.h"     // Screen, what the walk reads
#include "scope/capture.h"
#include "scope/clock.h"
#include "scope/cycles.h"
#include "scope/generator.h"
#include "scope/json.h"
#include "scope/keyboard.h"
#include "scope/lfo.h"
#include "scope/matrix.h"
#include "scope/panel_controls.h"
#include "scope/scan.h"           // scanReadsOf
#include "scope/score.h"
#include "scope/setup.h"

namespace scope {

// --- the browser's part: what a control makes of a value written into it ------

inline const RangeSpec* rangeSpec(std::string_view id) {
  // LFO 2's rate is made when LFO 2 is chosen, as LFO 1's is, and so is not
  // among the sliders the page opened with; it is LFO 1's slider again.
  if (id == "lfoRate1") id = "lfoRate0";
  if (id == "lfoPhase1") id = "lfoPhase0";
  for (const auto& r : kRanges) if (id == r.id) return &r;
  // A rack instance's (R2): its type's, by the name after the instance.
  if (const auto c = rackControlOf(id))
    for (std::size_t i = 0; i < c->type->rangeCount; i++) if (c->name == c->type->ranges[i].id) return &c->type->ranges[i];
  return nullptr;
}
inline const SelectSpec* selectSpec(std::string_view id) {
  for (const auto& s : kSelects) if (id == s.id) return &s;
  if (const auto c = rackControlOf(id))
    for (std::size_t i = 0; i < c->type->selectCount; i++) if (c->name == c->type->selects[i].id) return &c->type->selects[i];
  return nullptr;
}
inline bool selectHas(const SelectSpec& s, std::string_view value) {
  if (!s.options) return false;
  std::string_view all = s.options;
  for (;;) {
    const std::size_t sep = all.find('\x1f');
    if (all.substr(0, sep) == value) return true;
    if (sep == std::string_view::npos) return false;
    all.remove_prefix(sep + 1);
  }
}

// HTML's "valid floating-point number": a minus perhaps, digits and a point
// in either order but not alone, an exponent perhaps. No plus, no space, no
// "Infinity" - all of which JavaScript's Number would take.
inline bool htmlValidFloat(std::string_view s) {
  std::size_t i = 0;
  if (i < s.size() && s[i] == '-') i++;
  std::size_t whole = 0, frac = 0;
  while (i < s.size() && s[i] >= '0' && s[i] <= '9') { i++; whole++; }
  if (i < s.size() && s[i] == '.') {
    i++;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') { i++; frac++; }
    if (frac == 0) return false;
  }
  if (whole == 0 && frac == 0) return false;
  if (i < s.size() && (s[i] == 'e' || s[i] == 'E')) {
    i++;
    if (i < s.size() && (s[i] == '+' || s[i] == '-')) i++;
    std::size_t exp = 0;
    while (i < s.size() && s[i] >= '0' && s[i] <= '9') { i++; exp++; }
    if (exp == 0) return false;
  }
  return i == s.size();
}

// A slider's value sanitised as the browser sanitises it: a valid number,
// else the slider's middle; clamped to its range; snapped to its step from
// its minimum, a tie going up. Every slider the page has steps in whole
// numbers from a whole minimum, so what comes out is a whole number.
/* The step a slider's value lands on. The browser steps in decimal, exactly,
   and a value a hair under a half-step rounds down there: the morph put layer
   B's Turn at 0.05 of the way from 0 to 30, which is 1.4999999999999998, and
   the page's slider said 1. In doubles (v - min) / step was 51.5 against a
   minimum of -50, and with the half added it rounded up to 2 (parity's slider
   operations, 7 Nov, a draw no earlier run had made). So the half-step below
   the step chosen is checked: exact wherever the minimum and the step are, as
   on every whole-numbered slider, and a value under it is the step below. */
inline double rangeStep(const RangeSpec& r, double v) {
  double k = std::floor((v - r.min) / r.step + 0.5);
  if (v < r.min + (k - 0.5) * r.step) k -= 1;
  double snapped = r.min + k * r.step;
  if (snapped > r.max) snapped -= r.step;
  return snapped;
}

inline double rangeSanitise(const RangeSpec& r, std::string_view written) {
  double v = NAN;
  if (htmlValidFloat(written)) v = readDouble(written);
  if (!std::isfinite(v)) v = r.max < r.min ? r.min : r.min + (r.max - r.min) / 2;
  v = std::fmax(r.min, std::fmin(r.max, v));
  const double snapped = rangeStep(r, v);
  return snapped == 0 ? 0 : snapped;  // no minus nought: the browser writes "0"
}

/* The same for a number, which is what the page's text is made from: a
   finite number written as the browser writes it reads back as itself, and
   anything else - NaN, an infinity - is not a valid float and becomes the
   slider's middle. So no text need be made at all, which on the audio thread
   is an allocation saved for every slider the morph's walk or a host
   parameter moves. */
inline double rangeSanitiseNumber(const RangeSpec& r, double v) {
  if (!std::isfinite(v)) v = r.max < r.min ? r.min : r.min + (r.max - r.min) / 2;
  v = std::fmax(r.min, std::fmin(r.max, v));
  const double snapped = rangeStep(r, v);
  return snapped == 0 ? 0 : snapped;
}

// The controls: every slider and menu the page has, holding what the page's
// control would hold - a slider's number, a menu's chosen value or "".
class Controls {
 public:
  /* Every menu's value is given room for any number up front, and so is a
     sixth option's, so writing one later - the persistence, moved by a host
     on the audio thread (P8a) - makes nothing: the writes below assign into
     that room rather than handing a new string over. */
  Controls() {
    forEachRange([&](const std::string& id, const RangeSpec& r) { ranges_[id] = r.value; });
    forEachSelect([&](const std::string& id, const SelectSpec& s) {
      std::string& value = selects_[id];
      value.reserve(kJsNumberRoom);
      value.assign(s.value);
      custom_[id].reserve(kJsNumberRoom);
    });
    // The drawn envelopes' shapes (18 Nov): text boxes, room made for the longest a shape is.
    for (const char* id : kTexts) texts_[id].reserve(640);
  }
  /* The page's text boxes that hold what a setup carries: the drawn
     envelopes' shapes and the LFOs' (19 Nov), written as given (the engine reads what it can of
     one, mseg_shape.h). */
  static constexpr const char* kTexts[] = { "envShape", "vcfShape", "menvShape", "lfoDrawn0", "lfoDrawn1", "rack" };
  // The same written as plain ASCII, nothing made: the morph's walk writes a shape this way on the audio thread.
  bool setTextAscii(const std::string& id, std::string_view written) {
    const auto it = texts_.find(id);
    if (it == texts_.end()) return false;
    keep(it->second, written);
    return true;
  }
  bool setText(const std::string& id, const std::u16string& written) {
    const auto it = texts_.find(id);
    if (it == texts_.end()) return false;
    const std::string v = utf16To8(written);
    keep(it->second, v);
    return true;
  }
  const std::string& text(const std::string& id) const {
    static const std::string none;
    const auto it = texts_.find(id);
    return it == texts_.end() ? none : it->second;
  }
  /* A slider or a menu the panel has not got is refused, and nothing is
     written: false. Each used to look its id up and use what it found, and an
     id the page had and the core did not yet - Scan's three sliders, between
     P7a's page stage and its port - was a null read and a crash in the middle
     of a morph's walk, where now it is a slider that does nothing, which
     parity reports as the difference it is. */
  bool setRange(const std::string& id, std::u16string written) {
    const RangeSpec* r = rangeSpec(id);
    if (!r) return false;
    std::string ascii;
    for (const char16_t c : written) ascii += c < 0x80 ? static_cast<char>(c) : '\x7f';
    ranges_[id] = rangeSanitise(*r, ascii);
    return true;
  }
  // A slider given a number rather than the text of one: the same value, and nothing made.
  bool setRangeNumber(const std::string& id, double v) {
    const RangeSpec* r = rangeSpec(id);
    if (!r) return false;
    ranges_[id] = rangeSanitiseNumber(*r, v);
    return true;
  }
  bool setSelect(const std::string& id, const std::u16string& written) {
    const SelectSpec* s = selectSpec(id);
    const std::string value = utf16To8(written);
    if (id == "xyX" || id == "xyY") { keep(selects_[id], laneOption(value) ? std::string_view(value) : std::string_view()); return true; }
    if (!s) return false;
    const auto custom = custom_.find(id);
    keep(selects_[id], selectHas(*s, value) || (custom != custom_.end() && !value.empty() && value == custom->second)
                           ? std::string_view(value) : std::string_view());
    return true;
  }
  /* The persistence menu's sixth option (P7a), for a time between its five:
     the page writes it the value it shows, and keeps that value when the
     menu goes back to one of the five, so a hand choosing it again finds it.
     Chosen here as well, as setPersistence chooses it. */
  void setCustomOption(const std::string& id, std::string_view value) {
    if (!selectSpec(id)) return;
    keep(custom_[id], value);
    keep(selects_[id], value);
  }
  /* The X-Y pair's two menus hold an option a lane, as the page builds them
     again for whatever is drawn (buildLaneRows), where every other menu's
     options are fixed: a pair on a fourth lane is a value only four lanes -
     two figures, or the band split - have. Two lanes, the generator's pair, until told. */
  void setLanes(int n) { lanes_ = std::max(1, n); }
  /* An id the panel has not got reads as NaN, and a menu's as nothing,
     rather than throwing: these are read on the audio thread, where a
     throw ends the host (the outside review, 17 Nov), and in the page's
     core, built without exceptions, where it aborted. A write to one is
     refused (setRange), so NaN goes nowhere. */
  double range(const std::string& id) const {
    const auto it = ranges_.find(id);
    return it == ranges_.end() ? std::numeric_limits<double>::quiet_NaN() : it->second;
  }
  const std::string& select(const std::string& id) const {
    static const std::string none;
    const auto it = selects_.find(id);
    return it == selects_.end() ? none : it->second;
  }
  // Number() of a menu's value, as a handler reads it.
  double selectNumber(const std::string& id) const { return jsStringToNumber(utf8To16(select(id))); }

 private:
  std::map<std::string, double> ranges_;
  std::map<std::string, std::string> selects_;
  std::map<std::string, std::string> texts_;   // the text boxes (kTexts)
  std::map<std::string, std::string> custom_;  // a menu's option whose value is written as it is shown
  int lanes_ = 2;
  // Written into the room the string has, where an assignment of a new string would have replaced it.
  static void keep(std::string& slot, std::string_view value) { slot.assign(value.data(), value.size()); }
  bool laneOption(const std::string& value) const {
    for (int k = 0; k < lanes_; ++k) if (value == std::to_string(k)) return true;
    return false;
  }
};

// --- the brain's state that a setup sets beyond the generator ----------------------

struct Brain {
  Controls panel;
  int panelLayer = 0;              // which layer the panel's voice controls write
  // What layer A's controls said while B is on the panel, and whether there is any.
  std::vector<std::pair<std::string, std::u16string>> panelKeptA;
  bool keptA = false;
  bool panelHeldOnA = false;  // while a setup is restored, as the page's restore holds it
  double inputMode = 0;            // genInput.mode
  struct LfoSetting { Json shape = Json::string(std::string_view("sine")); double free = 0.2; std::string sync; };
  std::array<LfoSetting, 2> lfo { { { Json::string(std::string_view("sine")), 0.2, "" },
                                    { Json::string(std::string_view("sine")), 0.5, "" } } };
  double keyRoot = 0;
  std::string keyScale = "chromatic";
  bool quantise = false;
  double quantiseGlide = 0;
  Clock clock;  // transport: the tempo, the bar, and the oscillators locked to it
  ScoreState score;
  NoteOut* out = nullptr;  // the MIDI out, where its owner has given one
  struct Arp { std::string mode = "off", rate = "1/8", octaves = "1"; } arp;  // the menus' values
  using MorphEnd = std::vector<std::pair<std::string, double>>;  // every slider the morph walks, in order
  std::optional<MorphEnd> morphA, morphB;
  /* And each end's envelope shapes (18 Nov): the three text boxes', kept
     beside the sliders while the end is (msegBlend walks them). */
  using MorphShapes = std::array<std::string, 3>;
  MorphShapes morphShapesA, morphShapesB;
  double morphPos = 0;
  double morphMod = 0;                     // what the matrix pushes into the fader
  std::optional<double> morphApplied;      // where the sliders were last put, or nothing
  struct Photo { bool on = false; double u = 0.75, v = 0.5; } photo;
  // Scan's softness in cells (P7a), the page's `scan.soft`: the slider's tenths.
  double scanSoft = 3;
  /* What the screen draws (painting, step 2): the trace, or the painting the
     core keeps (paint.h), which Scan and the Picture amount then read - the
     setup's `screenDraws`. And the painting's own Persistence, a half-life
     in seconds (`paintPersistence`): its own value rather than the trace's
     read two ways (the owner, 18 Nov), shown on the one knob while Paint is. */
  std::string draws = "trace";
  double paintPersistence = 16;
  /* A note's strike on the screen (P7b), the page's `scan.strike`: the
     slider's percent as a fraction, a full-velocity note's light; and the
     upper hand's (G6, `scan.strikeB`). */
  double scanStrike = 0.5, scanStrikeB = 0.5;
  /* The hands (G6): which sections the upper hand has its own of, by
     HandSection (the page's handLinks, false there where true here), and the
     Picture section's Amount and Strike on each hand in the sliders' units
     (pictureHands), which the sliders show one of. */
  std::array<bool, 14> handOwn {};
  /* How each hand's picture responds (11 Nov, the-picture-amount.md): what it
     responds to (0 Change, 1 Level, 2 Both), its rise and fall in
     milliseconds, and whether it swells by itself. */
  struct PictureHand {
    double amount = 36, strike = 50;  // the page's STAGE_DEFAULT (36 since setup version 18), and the slider's
    int responds = 0;       // 0 Change, 1 Level, 2 Both: the page's "change", "level", "both"
    int feel = 1;           // 0 Snappy, 1 Smooth, 2 Slow, 3 Custom: the Rise and Fall menu
    double rise = 80, fall = 800;  // Custom's two knobs, in milliseconds
    bool swell = false;
    /* Scan String (4 Dec, scanstring.h), the knob's percent: how much the
       wave hangs from the reading and moves. String nought is today's Scan.
       One knob since 7 Dec: its Pace went from the face and the setup, fixed
       in the law. */
    double string = 0;
  };
  std::array<PictureHand, 2> pictureHands {};
  // What each layer's Scan reads (P7b, cross-scan): the page's `scan.reads`, "A", "B" or "both".
  std::array<std::string, 2> scanReads { { "A", "B" } };
  // Whose sound layer A's picture moves, and B's (P6): "A", "B" or "both" - the page's layerPictures.moves.
  std::array<std::string, 2> pictureMoves { { "A", "B" } };
  /* The view: what the screen is set to draw, as the page's `state` holds it
     - the capture's half and the walk's - with the zoom's step and what is
     pointed at it, the trigger's mode and the spectrogram's span. The
     timebase, the trigger's lane and the X-Y pair are kept as the numbers
     the page keeps, whatever they are, and the capture reads them through
     `captureView`, which holds them to what it can index. `lanes` is the
     source's lane count, the page's `laneCount()`: two, for the generator's
     pair, which is all the plugin draws. `restored` counts setups, which
     start the beam's anchors afresh; `wipe` is the Clear button, for the
     next frame. */
  struct ViewState {
    View capture;
    Screen screen;
    double timebase = 4, trigSource = 0;
    std::array<double, 2> xy { 0, 1 };
    std::string edge = "rising", mode = "auto", analyseAt = "post", measureAt = "pre";
    double zoomStep = 0, zoomMod = 0, spectroSpan = 5;
    int lanes = 2;
    int restored = 0;
    bool wipe = false;
  } view;
  // The plane's shape in the panel's terms, which layer B can have its own of.
  struct PlaneShape {
    double mirror = 0, limit = 0, radius = 0.4, twist = 0, snap = 0, scaleX = 1, scaleY = 1, shear = 0;
    // Each note (1) or Chord (0), and the bend's Soft, nought to one (30 Nov).
    double each = 0, soft = 0;
    /* The type (1 Dec), as plane.h numbers it (kPlaneSpin and the rest), and
       Spin's: the rate by note (1) or in hertz (0), the ratio, the hertz, the
       hand (nought Raw, one Clean), the mix nought to one, and Low keep in hertz. */
    double type = kPlaneSpin, spinByNote = 1, spinRatio = 0.5, spinHz = 0, spinHand = 1, spinMix = 0, spinLowKeep = 0;
    /* And Orbit's (1 Dec): its knobs, Ring and Colour, and since 2 Dec its Mallet, nought to one (orbit.h). */
    double orbitRing = 0, orbitColour = 0.5, orbitMallet = 0;
  };
  struct PlaneState : PlaneShape { double os = 2; } plane;
  // Layer B's own (the page's `planeB`): kept a copy of A's while it has none,
  // and B's turn in turns.
  struct PlaneBState : PlaneShape { bool own = false; double turn = 0; } planeB;
  std::string planeShown;  // which layer's plane the section last showed
  struct EchoState {
    double mix = 0, ms = 375;
    std::string sync;
    double feedback = 0.35;
    bool pingPong = false;
    double tone = 1, lowCut = 0, width = 1, wow = 0;  // F5c
    double chorus = 0, rate = 0.6, depthMs = 3, centreMs = 12, chorusFeedback = 0;
    /* The Delay's fade and shift, the Chorus's mode and Drift's three (1 Dec,
       drift.h): Phosphor or Even, each repeat's shift in hertz, Drift or the
       Chorus, Drift's copies, its Wander and its Width as shares. */
    bool phosphor = false;
    double shiftHz = 0;
    bool drift = false;
    double driftCopies = 4, driftWander = 0, driftWidth = 0.5;
    double phaser = 0, phRate = 0.3, phDepth = 0.7, phFeedback = 0.3;  // P8e
    double rvMix = 0, rvSize = 0.4, rvTone = 0.6, rvPre = 10, rvSpread = 0;  // P9
    // The EQ (17 Nov): each gain in dB, each frequency as its knob's place (0 to 1000 on the cutoff's law since
    // version 14, eqHz), the mid's width in octaves.
    double eqLow = 0, eqLowPos = 301, eqMid = 0, eqMidPos = 567, eqWidth = 1, eqHigh = 0, eqHighPos = 767;
    // Its two cuts (23 Nov): each a place on the same law and a plain Q; since version 15 they start at 30 Hz and
    // 18 kHz, switched off (below), where they had started at their ends, out.
    double eqCutLowPos = 59, eqCutLowQ = 0.71, eqCutHighPos = 985, eqCutHighQ = 0.71;
    bool eqOn = false;  // its switch, a field (17 Nov)
    /* Each band's own switch (23 Nov, the owner's, after the band strip's
       mockup): off, the band is out of the chain whatever its values, which it
       keeps. The three bands start on, so a code from before the switches
       plays as it did; the cuts start off, at a place where switching one on
       acts at once, and migrateSetup's 14 -> 15 pass turns on a cut a code
       had in. eqSend tells the chain an off band as the values it already
       leaves out - a gain of nought, a cut at its end - so the plane's own
       skip is the switch, and an off band is out to the bit. */
    bool eqLowOn = true, eqMidOn = true, eqHighOn = true, eqCutLowOn = false, eqCutHighOn = false;
    /* Space (30 Nov): the width as a share, the turn in degrees, the swing's
       rate in hertz and its sync in bars ("" free), the offset in ms, and
       whether the swing is a whole rotation. */
    double spWidth = 1, spTurn = 0, spSwing = 0, spOffset = 0;
    std::string spSync;
    bool spFull = false;
    // The Rotary (8 Dec): its Mix, Speed and Width as shares, and the brake.
    double roMix = 0, roSpeed = 0, roWidth = 0.75;
    bool roBrake = false;
    std::optional<double> sent;  // the synced time last sent, which only the clock writes
  } echo;
  // Layer B's own echo and chorus (the page's `echoB`), under the plane's
  // switch: kept a copy of A's while B has none, as its plane is.
  EchoState echoB;
  /* The rack (free-rack R1), one for both layers: its instances in the order
     they run, as the setup's `rack` reads (setup.h's rackEntries). What
     plays, and since R3 what the face shows and moves, through its hidden
     `rack` text box (rackMove); an old project's hand on the order menu it
     replaced still reorders the phaser, chorus and delay where they stand
     (rackReorder). A fixed array, so a reorder on the audio thread
     allocates nothing. */
  std::array<RackId, kRackCap> rack { { { kRackPlane, 1 }, { kRackSpace, 1 }, { kRackEq, 1 }, { kRackPhaser, 1 },
                                        { kRackChorus, 1 }, { kRackDelay, 1 }, { kRackReverb, 1 } } };
  int rackCount = kRackToday;  // today's seven: the Rotary comes in by Add (rack_places.h)
  /* Since R4 each entry's slot in the engine (rack_places.h): the first-made
     of a type its type's own, every further module one after them, kept
     through a move and given afresh only when the modules change; and which
     entries are over the ceiling (setup.h's rackOver), which play nothing. */
  std::array<int, kRackCap> rackSlot { { kRackPlane, kRackSpace, kRackEq, kRackPhaser, kRackChorus, kRackDelay, kRackReverb } };
  std::array<bool, kRackCap> rackOverAt {};
  /* The rack's further modules (R4): every module but the first-made of its
     type, by the slot it stands in - its id, each hand's state (EchoState,
     of which its type's part is read) and whether the upper hand has its
     own, its link. The first-made of each type is `echo` and `echoB` above
     and its section's link, as the one module of a type always was, so
     everything that names a type's module - the host's knob, the Picture's
     push, a setup's names from before 17 - names the first-made. */
  // And a further Plane's (R5) its shape for each hand, `pa` and `pb`, where a further time module's is `a` and `b`.
  struct Extra { RackId id; EchoState a, b; bool own = false; PlaneShape pa, pb; };
  std::array<Extra, kRackSlots> extras {};
  int extrasShown = 0;  // which of them the panel shows B of, a bit a slot (extrasSides)
  std::string echoShown;  // which layer's echo the section last showed
  // drawnCycle: the four slots' points, and the tables built from them.
  std::array<CyclePoints, kCycleSlots> cycles;
  std::shared_ptr<const std::vector<CycleTables>> cycleBank;
  std::array<CyclePoints, kCycleSlots> cycleBuiltFrom;  // what the bank's tables were built from
};

// --- the tables restore reads -----------------------------------------------------------

struct ScaleSpec { const char* id; std::vector<int> degrees; };
inline const std::vector<ScaleSpec>& scales() {  // SCALES
  static const std::vector<ScaleSpec> list {
    { "chromatic", { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 } }, { "major", { 0, 2, 4, 5, 7, 9, 11 } },
    { "minor", { 0, 2, 3, 5, 7, 8, 10 } }, { "dorian", { 0, 2, 3, 5, 7, 9, 10 } },
    { "phrygian", { 0, 1, 3, 5, 7, 8, 10 } }, { "lydian", { 0, 2, 4, 6, 7, 9, 11 } },
    { "mixolydian", { 0, 2, 4, 5, 7, 9, 10 } }, { "locrian", { 0, 1, 3, 5, 6, 8, 10 } },
    { "harmonic", { 0, 2, 3, 5, 7, 8, 11 } }, { "pentatonic", { 0, 2, 4, 7, 9 } }, { "minorpent", { 0, 3, 5, 7, 10 } },
    { "blues", { 0, 3, 5, 6, 7, 10 } }, { "whole", { 0, 2, 4, 6, 8, 10 } },
  };
  return list;
}
inline int keyMask(double root, const std::string& scale) {
  const ScaleSpec* found = &scales()[0];
  for (const auto& s : scales()) if (scale == s.id) found = &s;
  int mask = 0;
  for (const int degree : found->degrees) mask |= 1 << static_cast<int>(std::fmod(root + degree, 12));
  return mask;
}
inline bool delaySyncKnown(const std::u16string& s) {
  return s.empty() || s == u"1/2" || s == u"1/4" || s == u"1/8d" || s == u"1/8" || s == u"1/4t" || s == u"1/8t" || s == u"1/16";
}
// cutoffHz is the capture's (scope/capture.h): one law for the trace's filter and the voice's.
inline double resonanceQ(double v) { return std::sqrt(0.5) * std::pow(20 / std::sqrt(0.5), v / 100); }

// MORPH_IDS: the sliders the morph walks, in the page's order.
inline const std::vector<std::string>& morphIds() {
  static const std::vector<std::string> ids(std::begin(kMorphIds), std::end(kMorphIds));
  return ids;
}
inline double morphHome(const std::string& id) { return rangeSpec(id)->value; }

// decodeMorphEnd: "=" and then id:value pairs; nothing for anything else.
template <class Ref>
std::optional<Brain::MorphEnd> decodeMorphEnd(const Json* text, Ref ref) {
  if (!text || text->type != Json::Type::String || text->s.empty() || text->s[0] != u'=') return std::nullopt;
  std::map<std::string, double> given;
  const std::u16string body = text->s.substr(1);
  std::size_t at = 0;
  while (at <= body.size()) {
    const std::size_t end = std::min(body.find(u',', at), body.size());
    const std::u16string part = body.substr(at, end - at);
    const std::size_t colon = part.find(u':');
    const std::string id = utf16To8(part.substr(0, colon));
    if (colon != std::u16string::npos) {
      const std::size_t next = part.find(u':', colon + 1);
      const double value = jsStringToNumber(part.substr(colon + 1, next == std::u16string::npos ? std::u16string::npos : next - colon - 1));
      bool known = false;
      for (const auto& m : morphIds()) if (m == id) known = true;
      if (known && std::isfinite(value)) given[id] = value;
    }
    if (end >= body.size()) break;
    at = end + 1;
  }
  Brain::MorphEnd out;
  for (const auto& id : morphIds()) {
    const auto found = given.find(id);
    out.emplace_back(id, found != given.end() ? found->second : ref(id));
  }
  return out;
}
// encodeMorphEnd: what differs from the reference, after the "=".
template <class Ref>
std::string encodeMorphEnd(const std::optional<Brain::MorphEnd>& end, Ref ref) {
  if (!end) return "";
  std::string out = "=";
  bool first = true;
  for (const auto& [id, value] : *end) {
    if (value == ref(id)) continue;
    out += (first ? "" : ",") + id + ":" + jsNumberToString(value);
    first = false;
  }
  return out;
}

/* The morph's ends' envelope shapes (18 Nov), after the sliders in the same
   text: id, a colon and the shape as encodeURIComponent writes it, so the
   shape's own commas and semicolons do not read as the end's. A shape the end
   does not name is the reference's - none for A, A's for B - as a slider's is. */
constexpr const char* kMorphShapeIds[3] = { "envShape", "vcfShape", "menvShape" };
inline Brain::MorphShapes decodeMorphShapes(const Json* text, const Brain::MorphShapes& ref) {
  Brain::MorphShapes out = ref;
  if (!text || text->type != Json::Type::String || text->s.empty() || text->s[0] != u'=') return out;
  const std::u16string& body = text->s;
  std::size_t at = 1;
  while (at <= body.size()) {
    const std::size_t end = std::min(body.find(u',', at), body.size());
    const std::u16string part = body.substr(at, end - at);
    const std::size_t colon = part.find(u':');
    if (colon != std::u16string::npos) {
      const std::string id = utf16To8(part.substr(0, colon));
      const std::size_t next = part.find(u':', colon + 1);
      const std::u16string value = part.substr(colon + 1, next == std::u16string::npos ? std::u16string::npos : next - colon - 1);
      for (int k = 0; k < 3; k++) {
        if (id != kMorphShapeIds[k]) continue;
        // decodeURIComponent: a % and two hex digits a byte; one malformed, and the page's throws and keeps nothing.
        std::string bytes;
        bool ok = true;
        for (std::size_t i = 0; i < value.size() && ok; i++) {
          const char16_t c = value[i];
          if (c != u'%') { bytes += c < 0x80 ? static_cast<char>(c) : '?'; continue; }
          const auto hex = [](char16_t h) { return h >= u'0' && h <= u'9' ? h - u'0' : h >= u'a' && h <= u'f' ? h - u'a' + 10 : h >= u'A' && h <= u'F' ? h - u'A' + 10 : -1; };
          if (i + 2 >= value.size() + 0 || hex(value[i + 1]) < 0 || hex(value[i + 2]) < 0) { ok = false; break; }
          bytes += static_cast<char>(hex(value[i + 1]) * 16 + hex(value[i + 2]));
          i += 2;
        }
        if (ok) out[static_cast<std::size_t>(k)] = bytes;
      }
    }
    if (end >= body.size()) break;
    at = end + 1;
  }
  return out;
}
// encodeURIComponent of a shape's ASCII, and each that differs from its reference after the sliders' pairs.
inline std::string encodeMorphShapes(std::string text, const Brain::MorphShapes& shapes, const Brain::MorphShapes& ref) {
  for (int k = 0; k < 3; k++) {
    const std::string& v = shapes[static_cast<std::size_t>(k)];
    if (v == ref[static_cast<std::size_t>(k)]) continue;
    text += text.size() > 1 ? "," : "";
    text += kMorphShapeIds[k];
    text += ':';
    static const char* digits = "0123456789ABCDEF";
    for (const char c : v) {
      const bool keep = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || std::string_view("-_.!~*'()").find(c) != std::string_view::npos;
      if (keep) { text += c; continue; }
      const unsigned char u = static_cast<unsigned char>(c);
      text += '%'; text += digits[u >> 4]; text += digits[u & 15];
    }
  }
  return text;
}

// parseRegistration: nine digits among whatever else, each no more than eight.
inline std::optional<std::array<double, 9>> parseRegistrationText(const std::u16string& text) {
  std::array<double, 9> out {};
  std::size_t n = 0;
  for (const char16_t c : text) {
    if (c < u'0' || c > u'9') continue;
    if (n == 9) return std::nullopt;
    out[n++] = std::fmin(8.0, static_cast<double>(c - u'0'));
  }
  if (n != 9) return std::nullopt;
  return out;
}

// One row of LAYER_CONTROLS: the control, the generator's field, its law, and
// the law back from the field to the control, for showing layer B on the panel.
struct LayerControl {
  // Words: a text box's free text (a drawn envelope's shape), where Text is a menu's word.
  const char* id; const char* field; enum Kind { Range, Menu, Text, Words } kind; double (*law)(double); double (*inverse)(double) = nullptr;
};
inline const std::vector<LayerControl>& layerControls() {
  static const auto same = [](double v) { return v; };
  static const auto hundred = [](double v) { return v / 100; };
  static const auto byHundred = [](double v) { return v * 100; };
  static const auto byHundredRound = [](double v) { return jsMathRound(v * 100); };
  static const std::vector<LayerControl> rows {
    { "amp", "amp", LayerControl::Range, hundred, byHundred },
    { "shape", "shape", LayerControl::Text, nullptr },
    { "envAttack", "attackMs", LayerControl::Range, same, same },
    { "envDecay", "decayMs", LayerControl::Range, same, same },
    { "envSustain", "sustain", LayerControl::Range, hundred, byHundred },
    { "envRelease", "releaseMs", LayerControl::Range, same, same },
    // The drawn envelope's delay, hold and shape (18 Nov).
    { "envDelay", "envDelayMs", LayerControl::Range, same, same },
    { "envHold", "envHoldMs", LayerControl::Range, same, same },
    { "envShape", "envShape", LayerControl::Words, nullptr },
    { "bars", "bars", LayerControl::Text, nullptr },
    { "morph", "morph", LayerControl::Range, hundred, byHundredRound },
    { "width", "width", LayerControl::Range, hundred, byHundredRound },
    { "table", "table", LayerControl::Range, hundred, byHundredRound },
    { "oscRatio", "modRatio", LayerControl::Menu, same, same },
    { "oscFm", "fmIndex", LayerControl::Range, [](double v) { return v / 10; }, [](double v) { return jsMathRound(v * 10); } },
    { "oscBend", "warp", LayerControl::Range, [](double v) { return v * 0.009; },
      [](double v) { return jsMathRound(v / 0.009); } },
    { "oscBendAt", "warpAt", LayerControl::Range, hundred, byHundredRound },
    // Scan's depth (P7a), in hundredths of its travel.
    { "oscScan", "scan", LayerControl::Range, hundred, byHundredRound },
    { "oscRing", "ringMix", LayerControl::Range, hundred, byHundredRound },
    { "oscSync", "syncRatio", LayerControl::Range, hundred, byHundredRound },
    { "oscSub", "subLevel", LayerControl::Range, hundred, byHundredRound },
    { "oscSubOct", "subOctave", LayerControl::Menu, same, same },
    { "oscSubShape", "subShape", LayerControl::Text, nullptr },
    { "oscUnison", "unison", LayerControl::Menu, same, same },
    { "oscSpread", "unisonCents", LayerControl::Range, same, same },
    { "shpDrive", "drive", LayerControl::Range, hundred, byHundredRound },
    { "shpFold", "fold", LayerControl::Range, hundred, byHundredRound },
    { "shpBits", "crushBits", LayerControl::Menu, same, same },
    { "shpRate", "crushHz", LayerControl::Menu, same, same },
    { "vcfType", "vcfType", LayerControl::Menu, same, same },
    { "vcfCut", "vcfCutoff", LayerControl::Range, [](double v) { return cutoffHz(v); },
      [](double v) { return jsMathRound(1000 * std::log(v / 20) / std::log(1000.0)); } },
    { "vcfRes", "vcfQ", LayerControl::Range, [](double v) { return resonanceQ(v); },
      [](double v) { return jsMathRound(100 * std::log(v / std::sqrt(0.5)) / std::log(20 / std::sqrt(0.5))); } },
    { "vcfTrack", "vcfTrack", LayerControl::Range, hundred, byHundredRound },
    { "vcfEnvAmt", "vcfEnv", LayerControl::Range, [](double v) { return v / 10; }, [](double v) { return jsMathRound(v * 10); } },
    { "vcfAtk", "fAttackMs", LayerControl::Range, same, same },
    { "vcfDec", "fDecayMs", LayerControl::Range, same, same },
    { "vcfSus", "fSustain", LayerControl::Range, hundred, byHundredRound },
    { "vcfRel", "fReleaseMs", LayerControl::Range, same, same },
    { "vcfDelay", "fDelayMs", LayerControl::Range, same, same },
    { "vcfHold", "fHoldMs", LayerControl::Range, same, same },
    // The filter's envelope's Velocity (23 Nov), in hundredths: how much of the sweep follows the key.
    { "vcfVel", "fVelocity", LayerControl::Range, hundred, byHundredRound },
    { "vcfShape", "fShape", LayerControl::Words, nullptr },
  };
  return rows;
}
inline bool isVoiceControl(std::string_view id) {
  return id.substr(0, 3) == "osc" || id.substr(0, 3) == "shp" || id.substr(0, 3) == "vcf";
}

/* The hands (G6, the-face-second-pass.md), the page's HAND_SECTIONS: each
   section a hand can have its own of, with its link's button, its controls,
   its B fields and the routings' destinations that follow it, in the page's
   order. A section is the upper hand's own while a setup has any of its B
   fields (a rack module's only with bPlane on, as they always were) or a
   routing with its own depth on the upper hand on one of its destinations;
   linked, editing either hand edits both, and the two are one value. The
   page's comment over HAND_SECTIONS says why the link is read off the fields
   rather than stored. */
enum HandSection : int {
  kHandGen, kHandAmpEnv, kHandVcf, kHandOsc, kHandShp, kHandPicture, kHandPlane, kHandPhaser, kHandChorus, kHandDelay,
  kHandReverb, kHandEq, kHandSpace, kHandRotary, kHandSections
};
struct HandSectionSpec {
  const char* name; const char* link; std::vector<std::string_view> controls, fields, dests; int bit;
};
inline const std::array<HandSectionSpec, kHandSections>& handSections() {
  static const std::array<HandSectionSpec, kHandSections> specs { {
    { "gen", "linkGen", { "amp", "shape", "bars", "morph", "width", "table" },
      { "bAmp", "bShape", "bBars", "bMorph", "bWidth", "bTable" },
      { "gen.amp", "gen.morph", "gen.width", "gen.table", "gen.bar0", "gen.bar1", "gen.bar2", "gen.bar3", "gen.bar4",
        "gen.bar5", "gen.bar6", "gen.bar7", "gen.bar8" }, 0 },
    { "ampEnv", "linkAmpEnv", { "envAttack", "envDecay", "envSustain", "envRelease", "envDelay", "envHold", "envShape" },
      { "bAtk", "bDec", "bSus", "bRel", "bEnvDelay", "bEnvHold", "bEnvShape" }, {}, 0 },
    { "vcf", "linkVcf", { "vcfType", "vcfCut", "vcfRes", "vcfTrack", "vcfEnvAmt", "vcfAtk", "vcfDec", "vcfSus", "vcfRel",
                          "vcfDelay", "vcfHold", "vcfShape", "vcfVel" },
      { "bVcf", "bVcfCut", "bVcfRes", "bVcfTrack", "bVcfEnv", "bVcfAtk", "bVcfDec", "bVcfSus", "bVcfRel",
        "bVcfDelay", "bVcfHold", "bVcfShape", "bVcfVel" }, { "gen.vcf" }, 0 },
    { "osc", "linkOsc", { "oscRatio", "oscFm", "oscBend", "oscBendAt", "oscRing", "oscSync", "oscSub", "oscSubOct", "oscSubShape",
                          "oscUnison", "oscSpread" },
      { "bRatio", "bFm", "bBend", "bBendAt", "bRing", "bSync", "bSub", "bSubOct", "bSubShape", "bUnison", "bSpread" },
      { "gen.fm", "gen.sync", "gen.bend", "gen.bendAt" }, 0 },
    { "shp", "linkShp", { "shpDrive", "shpFold", "shpBits", "shpRate" }, { "bDrive", "bFold", "bBits", "bRate" },
      { "gen.drive", "gen.fold" }, 0 },
    { "picture", "linkPicture", { "pictureAmount", "oscScan", "scanStrike", "pictureResponds", "pictureSwell", "pictureFeel", "pictureRise",
                                  "pictureFall", "scanString" },
      { "bPictureAmount", "bScan", "bScanStrike", "bPictureResponds", "bPictureSwell", "bPictureFeel", "bPictureRise", "bPictureFall",
        "bScanString" },
      {}, 0 },
    { "plane", "pl1-link", { "pl1-mirror", "pl1-limit", "pl1-radius", "pl1-twist", "pl1-snap", "pl1-scaleX", "pl1-scaleY",
                              "pl1-shear", "pl1-turn", "pl1-mode", "pl1-soft", "pl1-type", "pl1-spinMix", "pl1-spinIn", "pl1-spinRatio",
                              "pl1-spinHz", "pl1-spinHand", "pl1-spinLowKeep", "pl1-amount", "pl1-orbitRing", "pl1-orbitColour",
                              "pl1-orbitMallet" },
      { "bMirror", "bLimit", "bRadius", "bTwist", "bSnap", "bScaleX", "bScaleY", "bShear", "bTurn", "bPlaneMode", "bPlaneSoft",
        "bPlaneType", "bSpinMix", "bSpinIn", "bSpinRatio", "bSpinHz", "bSpinHand", "bSpinLowKeep", "bOrbitRing", "bOrbitColour", "bOrbitMallet" },
      {}, 0 },
    { "phaser", "ph1-link", { "ph1-mix", "ph1-rate", "ph1-depth", "ph1-feedback" },
      { "bPhaserMix", "bPhaserRate", "bPhaserDepth", "bPhaserFeedback" }, {}, 1 },
    { "chorus", "ch1-link", { "ch1-mix", "ch1-rate", "ch1-depth", "ch1-time", "ch1-feedback", "ch1-mode",
                                "ch1-copies", "ch1-wander", "ch1-width" },
      { "bChorusMix", "bChorusRate", "bChorusDepth", "bChorusTime", "bChorusFeedback", "bChorusMode", "bDriftCopies",
        "bDriftWander", "bDriftWidth" }, {}, 2 },
    { "delay", "dl1-link", { "dl1-mix", "dl1-ms", "dl1-sync", "dl1-feedback", "dl1-pingPong", "dl1-tone", "dl1-lowCut",
                              "dl1-width", "dl1-wow", "dl1-fade", "dl1-shift" },
      { "bDelayMix", "bDelayMs", "bDelaySync", "bDelayFeedback", "bDelayPingPong", "bDelayTone", "bDelayLowCut", "bDelayWidth",
        "bDelayWow", "bDelayFade", "bDelayShift" },
      {}, 4 },
    { "reverb", "rv1-link", { "rv1-mix", "rv1-size", "rv1-tone", "rv1-pre", "rv1-spread" },
      { "bReverbMix", "bReverbSize", "bReverbTone", "bReverbPre", "bReverbSpread" },
      {}, 8 },
    // The EQ (17 Nov), last so every section before it keeps its place.
    { "eq", "eq1-link", { "eq1-low", "eq1-lowFreq", "eq1-mid", "eq1-midFreq", "eq1-midWidth", "eq1-high", "eq1-highFreq", "eq1-on",
                        "eq1-cutLowFreq", "eq1-cutLowQ", "eq1-cutHighFreq", "eq1-cutHighQ",
                        "eq1-cutLowOn", "eq1-lowOn", "eq1-midOn", "eq1-highOn", "eq1-cutHighOn" },
      { "bEqLow", "bEqLowFreq", "bEqMid", "bEqMidFreq", "bEqMidWidth", "bEqHigh", "bEqHighFreq", "bEqOn",
        "bEqCutLowFreq", "bEqCutLowQ", "bEqCutHighFreq", "bEqCutHighQ",
        "bEqCutLowOn", "bEqLowOn", "bEqMidOn", "bEqHighOn", "bEqCutHighOn" }, {}, 16 },
    // Space (30 Nov), after the EQ, so every section before it keeps its place.
    { "space", "sp1-link", { "sp1-width", "sp1-turn", "sp1-swing", "sp1-sync", "sp1-offset", "sp1-full" },
      { "bSpaceWidth", "bSpaceTurn", "bSpaceSwing", "bSpaceSync", "bSpaceOffset", "bSpaceFull" }, {}, 32 },
    // The Rotary (8 Dec), after Space, so every section before it keeps its place.
    { "rotary", "ro1-link", { "ro1-mix", "ro1-speed", "ro1-width", "ro1-brake" },
      { "bRotaryMix", "bRotarySpeed", "bRotaryWidth", "bRotaryBrake" }, {}, 64 },
  } };
  return specs;
}
// The section a control or a routing's destination is in, or none (-1): a shared one.
inline int handSectionOfControl(std::string_view id) {
  for (int k = 0; k < kHandSections; k++)
    for (const auto c : handSections()[static_cast<std::size_t>(k)].controls) if (c == id) return k;
  return -1;
}
inline int handSectionOfDest(std::string_view id) {
  // A rack instance's destination (R1) is its type's section: one instance a type, and the face's module is it.
  static constexpr int kSectionOfPlace[kRackPlaces] = { kHandPlane, kHandSpace, kHandEq, kHandPhaser, kHandChorus, kHandDelay, kHandReverb,
                                                        kHandRotary };
  if (const RackDest d = rackDestOf(id); d.id.place >= 0) return kSectionOfPlace[d.id.place];
  for (int k = 0; k < kHandSections; k++)
    for (const auto d : handSections()[static_cast<std::size_t>(k)].dests) if (d == id) return k;
  return -1;
}
// A further module's destination is no section's: its link is its own (R4, defined with the rack below).
struct Brain;
inline int routingSection(const Brain& b, std::string_view dest);
// linked: none, or a section the hands share.
inline bool handLinked(const std::array<bool, kHandSections>& own, int sec) { return sec < 0 || !own[static_cast<std::size_t>(sec)]; }

// The voice's controls from the panel into one layer, each through its law,
// as `restore` sends layer A's after writing them.
inline void applyVoiceLaws(Generator& gen, const Controls& panel, int layer) {
  for (const auto& row : layerControls()) {
    if (!isVoiceControl(row.id)) continue;
    if (row.kind == LayerControl::Text) { gen.set(row.field, panel.select(row.id), layer); continue; }
    if (row.kind == LayerControl::Words) { gen.set(row.field, panel.text(row.id), layer); continue; }
    const double v = row.kind == LayerControl::Range ? panel.range(row.id) : panel.selectNumber(row.id);
    gen.set(row.field, row.law(v), layer);
  }
}

// A layer's field by the name LAYER_CONTROLS gives it, as the page reads
// `toneB[field]`; the three that are words are not asked for here.
inline double layerFieldValue(const LayerSettings& t, std::string_view f) {
  if (f == "amp") return t.amp;
  if (f == "attackMs") return t.env.attackMs;
  if (f == "decayMs") return t.env.decayMs;
  if (f == "sustain") return t.env.sustain;
  if (f == "releaseMs") return t.env.releaseMs;
  if (f == "morph") return t.morph;
  if (f == "width") return t.width;
  if (f == "table") return t.table;
  if (f == "modRatio") return t.modRatio;
  if (f == "fmIndex") return t.fmIndex;
  if (f == "warp") return t.warp;
  if (f == "warpAt") return t.warpAt;
  if (f == "scan") return t.scan;
  if (f == "ringMix") return t.ringMix;
  if (f == "syncRatio") return t.syncRatio;
  if (f == "subLevel") return t.subLevel;
  if (f == "subOctave") return t.subOctave;
  if (f == "unison") return t.unison;
  if (f == "unisonCents") return t.unisonCents;
  if (f == "drive") return t.drive;
  if (f == "fold") return t.fold;
  if (f == "crushBits") return t.crushBits;
  if (f == "crushHz") return t.crushHz;
  if (f == "vcfType") return t.vcfType;
  if (f == "vcfCutoff") return t.vcfCutoff;
  if (f == "vcfQ") return t.vcfQ;
  if (f == "vcfTrack") return t.vcfTrack;
  if (f == "vcfEnv") return t.vcfEnv;
  if (f == "fAttackMs") return t.fenv.attackMs;
  if (f == "fDecayMs") return t.fenv.decayMs;
  if (f == "fSustain") return t.fenv.sustain;
  if (f == "fReleaseMs") return t.fenv.releaseMs;
  if (f == "envDelayMs") return t.env.delayMs;
  if (f == "envHoldMs") return t.env.holdMs;
  if (f == "fDelayMs") return t.fenv.delayMs;
  if (f == "fHoldMs") return t.fenv.holdMs;
  if (f == "fVelocity") return t.fenv.velAmount;
  return std::nan("");
}

// A layer control's value on the panel as its text, and written back as the
// browser takes it: the drawbars as one registration of nine sliders.
inline std::u16string layerPanelValue(const Controls& panel, const LayerControl& row) {
  if (std::string_view(row.id) == "bars") {
    std::u16string out;
    for (int k = 0; k < 9; k++) out += toU16(jsNumberToString(panel.range("bar" + std::to_string(k))));
    return out;
  }
  if (row.kind == LayerControl::Words) return utf8To16(panel.text(row.id));
  return row.kind == LayerControl::Range ? toU16(jsNumberToString(panel.range(row.id))) : utf8To16(panel.select(row.id));
}
inline void setLayerPanelValue(Controls& panel, const LayerControl& row, const std::u16string& text) {
  if (std::string_view(row.id) == "bars") {
    const auto levels = parseRegistrationText(text);  // el.bars's setter: nine digits or nothing
    if (!levels) return;
    for (int k = 0; k < 9; k++) panel.setRange("bar" + std::to_string(k), toU16(jsNumberToString((*levels)[static_cast<std::size_t>(k)])));
    return;
  }
  if (row.kind == LayerControl::Range) panel.setRange(row.id, text);
  else if (row.kind == LayerControl::Words) panel.setText(row.id, text);
  else panel.setSelect(row.id, text);
}

/* showLayerOnPanel: the layer controls are layer A's, moved between the
   layers rather than copied. Showing B keeps what A's said and writes B's
   tone into them through each one's law back; showing A again puts A's back
   rather than reading the generator, as the page does. The panel's labels
   are the page's. */
inline void showLayerOnPanel(Brain& b, const Generator& gen, int layer) {
  if (layer == b.panelLayer) return;
  if (layer == 1) {
    b.panelKeptA.clear();
    for (const auto& row : layerControls()) b.panelKeptA.push_back({ row.id, layerPanelValue(b.panel, row) });
    const LayerSettings& toneB = gen.toneB();
    for (const auto& row : layerControls()) {
      const std::string_view field = row.field;
      std::u16string text;
      if (field == "shape") text = utf8To16(toneB.shapeName);
      else if (field == "subShape") text = utf8To16(toneB.subShapeName);
      else if (field == "envShape") text = utf8To16(toneB.envShapeText);
      else if (field == "fShape") text = utf8To16(toneB.fShapeText);
      else if (field == "bars") for (const double v : toneB.bars) text += toU16(jsNumberToString(jsMathRound(v)));
      else text = toU16(jsNumberToString(row.inverse(layerFieldValue(toneB, field))));
      setLayerPanelValue(b.panel, row, text);
    }
  } else if (b.keptA) {
    for (const auto& row : layerControls()) {
      for (const auto& [id, text] : b.panelKeptA) if (id == row.id) setLayerPanelValue(b.panel, row, text);
    }
  }
  b.keptA = layer == 1;
  b.panelLayer = layer;
}
static_assert(kHandSections == 14, "Brain::handOwn has a place for each section");
inline bool handLinked(const Brain& b, int sec) { return handLinked(b.handOwn, sec); }

/* handSet: a control on a section with a link, written - both layers while
   the section is linked, with A's kept value following while B is on the
   panel (so showing A again shows what A has); the layer on the panel
   otherwise. The page's handSet. */
inline void keptAFollows(Brain& b, std::string_view id) {
  if (b.panelLayer != 1 || !b.keptA) return;
  for (const auto& row : layerControls()) {
    if (row.id != id) continue;
    for (auto& [kept, text] : b.panelKeptA) if (kept == id) text = layerPanelValue(b.panel, row);
  }
}
inline void handSet(Brain& b, Generator& gen, std::string_view id, std::string_view field, double x) {
  if (!handLinked(b, handSectionOfControl(id))) { gen.set(field, x, b.panelLayer); return; }
  gen.set(field, x, 0); gen.set(field, x, 1);
  keptAFollows(b, id);
}
inline void handSet(Brain& b, Generator& gen, std::string_view id, std::string_view field, std::string_view text) {
  if (!handLinked(b, handSectionOfControl(id))) { gen.set(field, text, b.panelLayer); return; }
  gen.set(field, text, 0); gen.set(field, text, 1);
  keptAFollows(b, id);
}
// The hands a section's controls write: both while it is linked, the one on the face otherwise.
inline bool handWrites(const Brain& b, const Keyboard& keys, int sec, int hand) {
  return handLinked(b, sec) || keys.editLayer() == hand;
}
/* The Picture section's Amount or Strike written (pictureWrite), and the
   section's two sliders onto the hand it shows (syncPictureHand). */
inline void pictureWrite(Brain& b, const Keyboard& keys, bool strike, double v) {
  for (int hand = 0; hand < 2; hand++) {
    if (!handWrites(b, keys, kHandPicture, hand)) continue;
    (strike ? b.pictureHands[static_cast<std::size_t>(hand)].strike : b.pictureHands[static_cast<std::size_t>(hand)].amount) = v;
  }
  b.scanStrike = b.pictureHands[0].strike / 100;
  b.scanStrikeB = b.pictureHands[1].strike / 100;
}
/* How a hand's picture responds (11 Nov): the menus' values as numbers, and
   the Rise and Fall in milliseconds by the menu, the page's PICTURE_FEELS. */
inline int pictureRespondsOf(std::u16string_view v) { return v == u"level" ? 1 : v == u"both" ? 2 : 0; }
inline const char16_t* pictureRespondsName(int r) { return r == 1 ? u"level" : r == 2 ? u"both" : u"change"; }
inline int pictureFeelOf(std::u16string_view v) { return v == u"snappy" ? 0 : v == u"slow" ? 2 : v == u"custom" ? 3 : 1; }
inline const char16_t* pictureFeelName(int f) { return f == 0 ? u"snappy" : f == 2 ? u"slow" : f == 3 ? u"custom" : u"smooth"; }
inline std::array<double, 2> pictureFeelMs(const Brain::PictureHand& h) {
  if (h.feel == 0) return { 20, 250 };
  if (h.feel == 1) return { 80, 800 };
  if (h.feel == 2) return { 400, 3000 };
  return { h.rise, h.fall };
}
// The Picture's other controls (11 Nov), written to the hands its link says.
template <typename Write> inline void pictureWriteWith(Brain& b, const Keyboard& keys, Write write) {
  for (int hand = 0; hand < 2; hand++)
    if (handWrites(b, keys, kHandPicture, hand)) write(b.pictureHands[static_cast<std::size_t>(hand)]);
}
inline void syncPictureHand(Brain& b, const Keyboard& keys) {
  const Brain::PictureHand& hand = b.pictureHands[handLinked(b, kHandPicture) ? 0 : static_cast<std::size_t>(keys.editLayer())];
  b.panel.setRangeNumber("pictureAmount", hand.amount);
  b.panel.setRangeNumber("scanStrike", hand.strike);
  b.panel.setRangeNumber("pictureRise", hand.rise);
  b.panel.setRangeNumber("pictureFall", hand.fall);
  b.panel.setRangeNumber("scanString", hand.string);
  b.panel.setSelect("pictureResponds", pictureRespondsName(hand.responds));
  b.panel.setSelect("pictureFeel", pictureFeelName(hand.feel));
  b.scanStrike = b.pictureHands[0].strike / 100;
  b.scanStrikeB = b.pictureHands[1].strike / 100;
}
// The amount moved by the pedal or the wheel, as the page's slider moved by them: as a hand moves it.
inline void pictureAmountTo(Brain& b, const Keyboard& keys, double v) {
  b.panel.setRangeNumber("pictureAmount", v);
  pictureWrite(b, keys, false, b.panel.range("pictureAmount"));
}
/* B's own rack modules, the generator's `own`, by place (1 << place; R1).
   Until R1 the Plane's was `planeOwn` and the rest `timeOwn`, by the bits
   the sections still carry for the page (1 the phaser ... 32 Space). */
inline int ownMask(const Brain& b) {
  static constexpr std::pair<int, int> kPlaceOf[] = { { kHandPlane, kRackPlane }, { kHandSpace, kRackSpace }, { kHandEq, kRackEq },
                                                      { kHandPhaser, kRackPhaser }, { kHandChorus, kRackChorus },
                                                      { kHandDelay, kRackDelay }, { kHandReverb, kRackReverb },
                                                      { kHandRotary, kRackRotary } };
  int mask = 0;
  for (const auto& [sec, place] : kPlaceOf) if (!handLinked(b, sec)) mask |= 1 << place;
  // And each further module the upper hand has its own of (R4), by its slot's bit.
  for (int s = kRackPlaces; s < kRackSlots; s++)
    if (b.extras[static_cast<std::size_t>(s)].id.place >= 0 && b.extras[static_cast<std::size_t>(s)].own) mask |= 1 << s;
  return mask;
}
// A rack type's hand section, and a section's type (-1 for one that is not a rack module's).
inline int rackSection(int kind) {
  static constexpr int kSec[kRackPlaces] = { kHandPlane, kHandSpace, kHandEq, kHandPhaser, kHandChorus, kHandDelay, kHandReverb, kHandRotary };
  return kind >= 0 && kind < kRackPlaces ? kSec[kind] : -1;
}
inline int rackKindOfSection(int sec) {
  for (int k = 0; k < kRackPlaces; k++) if (rackSection(k) == sec) return k;
  return -1;
}
/* A type's part of a hand's state copied from another's, and whether two are
   the same there: the lists copyHand and handsEqual have always kept, in one
   place now that a further module's link copies and compares its own (R4).
   The Plane's state is its own, and none of it is here. */
inline void echoCopyKind(Brain::EchoState& t, const Brain::EchoState& f, int kind) {
  if (kind == kRackDelay) {
    t.mix = f.mix; t.ms = f.ms; t.sync = f.sync; t.feedback = f.feedback; t.pingPong = f.pingPong;
    t.tone = f.tone; t.lowCut = f.lowCut; t.width = f.width; t.wow = f.wow; t.phosphor = f.phosphor; t.shiftHz = f.shiftHz;
  } else if (kind == kRackChorus) {
    t.chorus = f.chorus; t.rate = f.rate; t.depthMs = f.depthMs; t.centreMs = f.centreMs; t.chorusFeedback = f.chorusFeedback;
    t.drift = f.drift; t.driftCopies = f.driftCopies; t.driftWander = f.driftWander; t.driftWidth = f.driftWidth;
  } else if (kind == kRackPhaser) {
    t.phaser = f.phaser; t.phRate = f.phRate; t.phDepth = f.phDepth; t.phFeedback = f.phFeedback;
  } else if (kind == kRackEq) {
    t.eqLow = f.eqLow; t.eqLowPos = f.eqLowPos; t.eqMid = f.eqMid; t.eqMidPos = f.eqMidPos; t.eqWidth = f.eqWidth;
    t.eqHigh = f.eqHigh; t.eqHighPos = f.eqHighPos; t.eqOn = f.eqOn;
    t.eqCutLowPos = f.eqCutLowPos; t.eqCutLowQ = f.eqCutLowQ; t.eqCutHighPos = f.eqCutHighPos; t.eqCutHighQ = f.eqCutHighQ;
    t.eqLowOn = f.eqLowOn; t.eqMidOn = f.eqMidOn; t.eqHighOn = f.eqHighOn; t.eqCutLowOn = f.eqCutLowOn; t.eqCutHighOn = f.eqCutHighOn;
  } else if (kind == kRackSpace) {
    t.spWidth = f.spWidth; t.spTurn = f.spTurn; t.spSwing = f.spSwing; t.spSync = f.spSync; t.spOffset = f.spOffset; t.spFull = f.spFull;
  } else if (kind == kRackReverb) {
    t.rvMix = f.rvMix; t.rvSize = f.rvSize; t.rvTone = f.rvTone; t.rvPre = f.rvPre; t.rvSpread = f.rvSpread;
  } else if (kind == kRackRotary) {
    t.roMix = f.roMix; t.roSpeed = f.roSpeed; t.roWidth = f.roWidth; t.roBrake = f.roBrake;
  }
}
inline bool echoKindEqual(const Brain::EchoState& e, const Brain::EchoState& f, int kind) {
  if (kind == kRackDelay)
    return f.mix == e.mix && f.ms == e.ms && f.sync == e.sync && f.feedback == e.feedback && f.pingPong == e.pingPong
        && f.tone == e.tone && f.lowCut == e.lowCut && f.width == e.width && f.wow == e.wow
        && f.phosphor == e.phosphor && f.shiftHz == e.shiftHz;
  if (kind == kRackChorus)
    return f.chorus == e.chorus && f.rate == e.rate && f.depthMs == e.depthMs && f.centreMs == e.centreMs
        && f.chorusFeedback == e.chorusFeedback && f.drift == e.drift && f.driftCopies == e.driftCopies
        && f.driftWander == e.driftWander && f.driftWidth == e.driftWidth;
  if (kind == kRackPhaser) return f.phaser == e.phaser && f.phRate == e.phRate && f.phDepth == e.phDepth && f.phFeedback == e.phFeedback;
  if (kind == kRackReverb)
    return f.rvMix == e.rvMix && f.rvSize == e.rvSize && f.rvTone == e.rvTone && f.rvPre == e.rvPre && f.rvSpread == e.rvSpread;
  if (kind == kRackSpace)
    return f.spWidth == e.spWidth && f.spTurn == e.spTurn && f.spSwing == e.spSwing && f.spSync == e.spSync
        && f.spOffset == e.spOffset && f.spFull == e.spFull;
  if (kind == kRackRotary)
    return f.roMix == e.roMix && f.roSpeed == e.roSpeed && f.roWidth == e.roWidth && f.roBrake == e.roBrake;
  if (kind == kRackEq)
    return f.eqLow == e.eqLow && f.eqLowPos == e.eqLowPos && f.eqMid == e.eqMid && f.eqMidPos == e.eqMidPos
        && f.eqWidth == e.eqWidth && f.eqHigh == e.eqHigh && f.eqHighPos == e.eqHighPos && f.eqOn == e.eqOn
        && f.eqCutLowPos == e.eqCutLowPos && f.eqCutLowQ == e.eqCutLowQ && f.eqCutHighPos == e.eqCutHighPos
        && f.eqCutHighQ == e.eqCutHighQ && f.eqLowOn == e.eqLowOn && f.eqMidOn == e.eqMidOn && f.eqHighOn == e.eqHighOn
        && f.eqCutLowOn == e.eqCutLowOn && f.eqCutHighOn == e.eqCutHighOn;
  return true;
}

// The plane section's, defined with the other refreshers below.
inline std::string planeSide(const Brain& b, const Keyboard& keys);
inline bool echoSidesAre(const Brain& b, const Keyboard& keys, const std::string& shown);
inline void syncPlanePanel(Brain& b, const Keyboard& keys);
inline void syncEchoPanel(Brain& b, const Keyboard& keys);
// The further modules' panels (R4), defined with the rack below.
inline int extrasSides(const Brain& b, const Keyboard& keys);
inline void extrasPanel(Brain& b, const Keyboard& keys);
// syncLayerPanel: the layer the keyboard says is being edited, on the panel.
inline void syncLayerPanel(Brain& b, const Generator& gen, const Keyboard& keys) {
  showLayerOnPanel(b, gen, b.panelHeldOnA ? 0 : keys.editLayer());
  // syncPlaneLayer: the plane section says whose plane it shows the moment that changes.
  if (planeSide(b, keys) != b.planeShown) syncPlanePanel(b, keys);
  if (!echoSidesAre(b, keys, b.echoShown)) syncEchoPanel(b, keys);
  if (extrasSides(b, keys) != b.extrasShown) extrasPanel(b, keys);
  syncPictureHand(b, keys);
}

// Layer B's sound: B's own field where the setup gives one, else what the
// setup gives layer A - a number held to its slider's range, a registration
// that does not read falling back to A's sliders - and nothing at all for a
// value that cannot be used.
// The hand on the face copied into the other (G6), defined with the links below.
inline void copyHand(Brain& b, Generator& gen, int sec, int from, int to);
// And the links settled once a setup is in, with them.
inline void linksSettle(Brain& b, Generator& gen, const Matrix& matrix);

template <class Field>
void applyLayerB(const Json& partial, Field s, Generator& gen, const Controls& panel) {
  static const std::pair<const char*, const char*> keys[] = {
    { "amp", "bAmp" }, { "shape", "bShape" }, { "envAttack", "bAtk" }, { "envDecay", "bDec" }, { "envSustain", "bSus" },
    { "envRelease", "bRel" }, { "bars", "bBars" }, { "morph", "bMorph" }, { "width", "bWidth" }, { "table", "bTable" },
    { "oscRatio", "bRatio" }, { "oscFm", "bFm" }, { "oscBend", "bBend" }, { "oscBendAt", "bBendAt" },
    { "oscScan", "bScan" }, { "oscRing", "bRing" }, { "oscSync", "bSync" }, { "oscSub", "bSub" },
    { "oscSubOct", "bSubOct" }, { "oscSubShape", "bSubShape" }, { "oscUnison", "bUnison" }, { "oscSpread", "bSpread" },
    { "shpDrive", "bDrive" }, { "shpFold", "bFold" }, { "shpBits", "bBits" }, { "shpRate", "bRate" }, { "vcfType", "bVcf" },
    { "vcfCut", "bVcfCut" }, { "vcfRes", "bVcfRes" }, { "vcfTrack", "bVcfTrack" }, { "vcfEnvAmt", "bVcfEnv" },
    { "vcfAtk", "bVcfAtk" }, { "vcfDec", "bVcfDec" }, { "vcfSus", "bVcfSus" }, { "vcfRel", "bVcfRel" },
    { "envDelay", "bEnvDelay" }, { "envHold", "bEnvHold" }, { "envShape", "bEnvShape" },
    { "vcfDelay", "bVcfDelay" }, { "vcfHold", "bVcfHold" }, { "vcfShape", "bVcfShape" },
    { "vcfVel", "bVcfVel" },
  };
  static const std::pair<const char*, const char*> fallback[] = {
    { "amp", "amp" }, { "shape", "shape" }, { "envAttack", "atk" }, { "envDecay", "dec" }, { "envSustain", "sus" },
    { "envRelease", "rel" }, { "morph", "morph" },
  };
  for (const auto& row : layerControls()) {
    std::string key, from = row.id;
    for (const auto& [id, k] : keys) if (std::string_view(row.id) == id) key = k;
    for (const auto& [id, f] : fallback) if (std::string_view(row.id) == id) from = f;
    const Json* own = partial.type == Json::Type::Object ? partial.get(key) : nullptr;
    Json raw = own ? *own : (s(from) ? *s(from) : Json());
    const bool missing = !own && !s(from);
    const bool bars = std::string_view(row.id) == "bars";
    if (bars && !parseRegistrationText(missing ? u"" : jsToString(raw))) {
      std::u16string sliders;
      for (int k = 0; k < 9; k++) sliders += toU16(jsNumberToString(panel.range("bar" + std::to_string(k))));
      raw = Json::string(sliders);
    }
    // A number held to its slider's range, as A's is by the slider itself.
    if (row.kind == LayerControl::Range && !missing && raw.type != Json::Type::Null
        && !(raw.type == Json::Type::String && raw.s.empty()) && std::isfinite(jsToNumber(&raw))) {
      const RangeSpec* r = rangeSpec(row.id);
      raw = Json::number(std::fmax(r->min, std::fmin(r->max, jsToNumber(&raw))));
    }
    if (row.kind == LayerControl::Text || row.kind == LayerControl::Words) {
      if (bars) {
        const auto levels = parseRegistrationText(jsToString(raw));
        if (levels) gen.setBars(std::vector<double>(levels->begin(), levels->end()), 1);
      } else if (!missing && raw.type == Json::Type::String) {
        gen.set(row.field, std::string_view(utf16To8(raw.s)), 1);
      }
      continue;
    }
    const double v = missing ? NAN : jsToNumber(&raw);
    if (std::isfinite(v)) gen.set(row.field, row.law(v), 1);
  }
}

/* The panel's refreshers: the sliders written back from the state they show.
   By number rather than by the text of it, which comes to the same value
   (setRangeNumber) and makes nothing, since a slider's handler - the morph's
   walk, a host parameter - calls these on the audio thread. */
/* planeEditsB, planeTarget: which layer's plane the section's controls are -
   B's while B has its own and is the layer on the panel, A's otherwise. */
inline bool planeEditsB(const Brain& b, const Keyboard& keys) {
  return !b.panelHeldOnA && keys.layersOn() && !handLinked(b, kHandPlane) && keys.editLayer() == 1;
}
inline Brain::PlaneShape& planeTarget(Brain& b, const Keyboard& keys) {
  return planeEditsB(b, keys) ? static_cast<Brain::PlaneShape&>(b.planeB) : b.plane;
}
// rackSide: what a module of the rack shows, for knowing when to show it again.
inline std::string rackSide(const Brain& b, const Keyboard& keys, int sec) {
  // While a setup is restored the panel is A's, and says so, so the hand is shown again once it is done.
  return !keys.layersOn() ? "one" : handLinked(b, sec) ? "both" : !b.panelHeldOnA && keys.editLayer() == 1 ? "b" : "a";
}
inline std::string planeSide(const Brain& b, const Keyboard& keys) { return rackSide(b, keys, kHandPlane); }
/* The five modules' sides, the phaser's, the chorus's, the delay's, the
   reverb's and the EQ's, joined by commas, written into `text`. Into a buffer rather than
   made as a string: it is asked every step on the audio thread, and four
   sides joined are past what a string holds without allocating, where each
   side alone is not (G8). */
inline std::string_view echoSides(const Brain& b, const Keyboard& keys, char (&text)[40]) {
  std::size_t n = 0;
  // Seven sides since the Rotary (8 Dec): up to four characters each and six commas, 34, in 40.
  for (const int sec : { kHandPhaser, kHandChorus, kHandDelay, kHandReverb, kHandEq, kHandSpace, kHandRotary }) {
    const std::string side = rackSide(b, keys, sec);
    if (n > 0) text[n++] = ',';
    for (const char c : side) if (n < sizeof text) text[n++] = c;
  }
  return std::string_view(text, n);
}
// Whether the four are what the panel shows.
inline bool echoSidesAre(const Brain& b, const Keyboard& keys, const std::string& shown) {
  char text[40];
  return echoSides(b, keys, text) == shown;
}
inline void planeBFollow(Brain& b) { static_cast<Brain::PlaneShape&>(b.planeB) = b.plane; }
/* The type's word on the face and in a setup, and back (1 Dec). A word it has
   not got is Spin, the setup's default. */
inline double planeTypeOf(std::u16string_view t) {
  return t == u"custom" ? kPlaneCustom : t == u"crush" ? kPlaneCrush : t == u"orbit" ? kPlaneOrbit : kPlaneSpin;
}
inline std::u16string_view planeTypeName(double t) {
  return t == kPlaneCustom ? u"custom" : t == kPlaneCrush ? u"crush" : t == kPlaneOrbit ? u"orbit" : u"spin";
}
/* The Plane amount (1 Dec): the host's one knob on the Plane, the "twist"
   parameter renamed, which keeps its id and place. It is the type's main
   amount, nought to a hundred: Spin's Mix; Orbit's Ring; Crush's grid, off below a quarter,
   6 bits to three quarters and 5 bits above, read back at 0, 50 and 100;
   and in Custom the old Twist on the old knob's law, twist = 2a - 100, so a
   project's automation of it, normalised as a host keeps it, writes the
   twist it always wrote. In halves, so that law reaches every whole twist. */
inline double planeAmountOf(const Brain::PlaneShape& p) {
  if (p.type == kPlaneCustom) return (jsMathRound(p.twist * 100) + 100) / 2;
  if (p.type == kPlaneCrush) return p.snap == 5 ? 100 : p.snap == 6 ? 50 : 0;
  if (p.type == kPlaneOrbit) return jsMathRound(p.orbitRing * 100);
  return jsMathRound(p.spinMix * 100);
}
inline void planeAmountTo(Brain::PlaneShape& p, double a) {
  if (!std::isfinite(a)) return;
  a = std::fmax(0.0, std::fmin(100.0, a));
  if (p.type == kPlaneCustom) p.twist = (2 * a - 100) / 100;
  else if (p.type == kPlaneCrush) p.snap = a < 25 ? 0 : a < 75 ? 6 : 5;
  else if (p.type == kPlaneOrbit) p.orbitRing = jsMathRound(a) / 100;
  else p.spinMix = jsMathRound(a) / 100;
}
// The panel's control the Plane amount is, for the type the panel shows: what a hand on it is kept as.
inline const char* planeAmountControl(const Brain::PlaneShape& p) {
  return p.type == kPlaneCustom ? "pl1-twist" : p.type == kPlaneCrush ? "pl1-snap" : p.type == kPlaneOrbit ? "pl1-orbitRing" : "pl1-spinMix";
}
/* A further Plane's controls on the panel (R5), under its own id, from a
   hand's shape: the first's own, less what a further Plane has not got (the
   matrix, the turn, the host's amount). Ids made in the string's room. */
inline void planePanelWrite(Brain& b, std::string_view inst, const Brain::PlaneShape& p) {
  const auto pct = [](double v) { return jsMathRound(v * 100); };
  const auto n = [](double v) { return toU16(jsNumberToString(v)); };
  std::string id;
  const auto at = [&](const char* name) -> const std::string& { id.assign(inst.data(), inst.size()); id += '-'; id += name; return id; };
  b.panel.setSelect(at("mirror"), n(p.mirror));
  b.panel.setSelect(at("limit"), n(p.limit));
  b.panel.setRangeNumber(at("radius"), pct(p.radius));
  b.panel.setRangeNumber(at("twist"), pct(p.twist));
  b.panel.setSelect(at("snap"), n(p.snap));
  b.panel.setSelect(at("mode"), p.each != 0 ? u"each" : u"chord");
  b.panel.setRangeNumber(at("soft"), pct(p.soft));
  b.panel.setSelect(at("type"), std::u16string(planeTypeName(p.type)));
  b.panel.setRangeNumber(at("spinMix"), pct(p.spinMix));
  b.panel.setSelect(at("spinIn"), p.spinByNote != 0 ? u"note" : u"hz");
  b.panel.setRangeNumber(at("spinRatio"), pct(p.spinRatio));
  b.panel.setRangeNumber(at("spinHz"), pct(p.spinHz));
  b.panel.setRangeNumber(at("spinHand"), pct(p.spinHand));
  b.panel.setRangeNumber(at("spinLowKeep"), jsMathRound(p.spinLowKeep));
  b.panel.setRangeNumber(at("orbitRing"), pct(p.orbitRing));
  b.panel.setRangeNumber(at("orbitColour"), pct(p.orbitColour));
  b.panel.setRangeNumber(at("orbitMallet"), pct(p.orbitMallet));
}
/* A further Plane's slider or menu by its name (R5), into a hand's shape, in
   the units the first's handlers write; false for a name it has not got. */
inline bool planeSetRange(Brain::PlaneShape& p, std::string_view name, double v) {
  if (name == "radius") p.radius = v / 100; else if (name == "twist") p.twist = v / 100; else if (name == "soft") p.soft = v / 100;
  else if (name == "spinMix") p.spinMix = v / 100; else if (name == "spinRatio") p.spinRatio = v / 100;
  else if (name == "spinHz") p.spinHz = v / 100; else if (name == "spinHand") p.spinHand = v / 100;
  else if (name == "spinLowKeep") p.spinLowKeep = v; else if (name == "orbitRing") p.orbitRing = v / 100;
  else if (name == "orbitColour") p.orbitColour = v / 100; else if (name == "orbitMallet") p.orbitMallet = v / 100;
  else if (name == "amount") planeAmountTo(p, v);
  else return false;
  return true;
}
inline bool planeSetChoice(Brain::PlaneShape& p, std::string_view name, const std::string& text) {
  const double number = jsStringToNumber(utf8To16(text));
  if (name == "mirror") p.mirror = number; else if (name == "limit") p.limit = number; else if (name == "snap") p.snap = number;
  else if (name == "mode") p.each = text == "each" ? 1 : 0;
  else if (name == "type") p.type = planeTypeOf(utf8To16(text));
  else if (name == "spinIn") p.spinByNote = text == "hz" ? 0 : 1;
  else return false;
  return true;
}
// Whether two hands' shapes are one, a further Plane's part (no matrix or turn): linksSettle's.
inline bool planeShapeEqual(const Brain::PlaneShape& p, const Brain::PlaneShape& q) {
  return p.mirror == q.mirror && p.limit == q.limit && p.radius == q.radius && p.twist == q.twist && p.snap == q.snap
      && p.each == q.each && p.soft == q.soft && p.type == q.type && p.spinByNote == q.spinByNote && p.spinRatio == q.spinRatio
      && p.spinHz == q.spinHz && p.spinHand == q.spinHand && p.spinMix == q.spinMix && p.spinLowKeep == q.spinLowKeep
      && p.orbitRing == q.orbitRing && p.orbitColour == q.orbitColour && p.orbitMallet == q.orbitMallet;
}
inline void syncPlanePanel(Brain& b, const Keyboard& keys) {
  const auto pct = [](double v) { return jsMathRound(v * 100); };
  const auto n = [](double v) { return toU16(jsNumberToString(v)); };
  b.planeShown = planeSide(b, keys);
  const Brain::PlaneShape& p = planeTarget(b, keys);
  b.panel.setRangeNumber("pl1-turn", pct(b.planeB.turn));
  b.panel.setSelect("pl1-mirror", n(p.mirror));
  b.panel.setSelect("pl1-limit", n(p.limit));
  b.panel.setRangeNumber("pl1-radius", pct(p.radius));
  b.panel.setRangeNumber("pl1-twist", pct(p.twist));
  b.panel.setSelect("pl1-snap", n(p.snap));
  b.panel.setRangeNumber("pl1-scaleX", pct(p.scaleX));
  b.panel.setRangeNumber("pl1-scaleY", pct(p.scaleY));
  b.panel.setRangeNumber("pl1-shear", pct(p.shear));
  b.panel.setSelect("pl1-mode", p.each != 0 ? u"each" : u"chord");
  b.panel.setRangeNumber("pl1-soft", pct(p.soft));
  b.panel.setSelect("pl1-type", std::u16string(planeTypeName(p.type)));
  b.panel.setRangeNumber("pl1-spinMix", pct(p.spinMix));
  b.panel.setSelect("pl1-spinIn", p.spinByNote != 0 ? u"note" : u"hz");
  b.panel.setRangeNumber("pl1-spinRatio", pct(p.spinRatio));
  b.panel.setRangeNumber("pl1-spinHz", pct(p.spinHz));
  b.panel.setRangeNumber("pl1-spinHand", pct(p.spinHand));
  b.panel.setRangeNumber("pl1-spinLowKeep", jsMathRound(p.spinLowKeep));
  b.panel.setRangeNumber("pl1-orbitRing", pct(p.orbitRing));
  b.panel.setRangeNumber("pl1-orbitColour", pct(p.orbitColour));
  b.panel.setRangeNumber("pl1-orbitMallet", pct(p.orbitMallet));
  b.panel.setRangeNumber("pl1-amount", planeAmountOf(p));
}
// A's echo's time in force, or B's own.
inline double delayTimeMs(const Brain& b, const Brain::EchoState& e) {
  const double beats = delayBeats(e.sync);
  return beats > 0 ? std::fmin(2000, beats * 60000 / b.clock.bpm) : e.ms;
}
inline double delayTimeMs(const Brain& b) { return delayTimeMs(b, b.echo); }
/* Space's swing in hertz (30 Nov): its rate, or with a sync a swing every so
   many bars of the clock's tempo - "1/2" and "1/4" a half and a quarter of a
   bar - as the delay's time follows the tempo. */
inline double spaceSyncBars(const std::string& sync) {
  if (sync.empty()) return 0;
  const auto slash = sync.find('/');
  if (slash == std::string::npos) return jsStringToNumber(utf8To16(sync));
  return jsStringToNumber(utf8To16(sync.substr(0, slash))) / jsStringToNumber(utf8To16(sync.substr(slash + 1)));
}
inline double spaceSwingHz(const Brain& b, const Brain::EchoState& e) {
  const double bars = spaceSyncBars(e.spSync);
  return bars > 0 && std::isfinite(bars) && b.clock.bpm > 0 ? b.clock.bpm / 60 / (4 * bars) : e.spSwing;
}
// echoBFollow, echoTarget: B's own echo a copy of A's, and which of the two
// the section's controls write - the plane's choice, one switch for both.
inline void echoBFollow(Brain& b) {
  const std::optional<double> sent = b.echoB.sent;
  b.echoB = b.echo;
  b.echoB.sent = sent;
}
// Which hand's module a control in the rack writes (G6): B's own while the module is and B is edited.
inline Brain::EchoState& echoTarget(Brain& b, const Keyboard& keys, int sec) {
  return !b.panelHeldOnA && keys.layersOn() && !handLinked(b, sec) && keys.editLayer() == 1 ? b.echoB : b.echo;
}
/* A module's sliders and menus on the panel from a hand's state, its type's
   part, each id the instance's ("dl1" for the first-made, as the brain names
   it, and a further module's own): the first-made's for every type
   (syncEchoPanel), and since R4 a further module's (extraPanel). An id of up
   to fifteen characters is made in the string's own room, so the first-made's
   - the morph's walk comes through here - make nothing. */
inline void echoPanelWrite(Brain& b, std::string_view inst, int kind, const Brain::EchoState& e) {
  std::string id;
  const auto at = [&](const char* name) -> const std::string& { id.assign(inst.data(), inst.size()); id += '-'; id += name; return id; };
  const auto put = [&](const char* name, double v) { b.panel.setRangeNumber(at(name), v); };
  if (kind == kRackDelay) {
    put("mix", jsMathRound(e.mix * 100));
    put("ms", !e.sync.empty() ? jsMathRound(delayTimeMs(b, e)) : e.ms);
    put("feedback", jsMathRound(e.feedback * 100));
    put("tone", jsMathRound(e.tone * 100));
    put("lowCut", jsMathRound(e.lowCut * 100));
    put("width", jsMathRound(e.width * 100));
    put("wow", jsMathRound(e.wow * 100));
    put("shift", jsMathRound(e.shiftHz * 10));
    b.panel.setSelect(at("fade"), e.phosphor ? u"phosphor" : u"even");
  } else if (kind == kRackChorus) {
    put("mix", jsMathRound(e.chorus * 100));
    put("rate", jsMathRound(e.rate * 100));
    put("depth", jsMathRound(e.depthMs * 10));
    put("time", jsMathRound(e.centreMs * 10));
    put("feedback", jsMathRound(e.chorusFeedback * 100));
    b.panel.setSelect(at("mode"), e.drift ? u"drift" : u"chorus");
    put("copies", jsMathRound(e.driftCopies));
    put("wander", jsMathRound(e.driftWander * 100));
    put("width", jsMathRound(e.driftWidth * 100));
  } else if (kind == kRackPhaser) {
    put("mix", jsMathRound(e.phaser * 100));
    put("rate", jsMathRound(e.phRate * 100));
    put("depth", jsMathRound(e.phDepth * 100));
    put("feedback", jsMathRound(e.phFeedback * 100));
  } else if (kind == kRackReverb) {
    put("mix", jsMathRound(e.rvMix * 100));
    put("size", jsMathRound(e.rvSize * 100));
    put("tone", jsMathRound(e.rvTone * 100));
    put("pre", jsMathRound(e.rvPre));
    put("spread", jsMathRound(e.rvSpread * 100));
  } else if (kind == kRackEq) {
    put("low", jsMathRound(e.eqLow * 10));
    put("lowFreq", e.eqLowPos);
    put("mid", jsMathRound(e.eqMid * 10));
    put("midFreq", e.eqMidPos);
    put("midWidth", jsMathRound(e.eqWidth * 10));
    put("high", jsMathRound(e.eqHigh * 10));
    put("highFreq", e.eqHighPos);
    put("cutLowFreq", e.eqCutLowPos);
    put("cutLowQ", jsMathRound(e.eqCutLowQ * 100));
    put("cutHighFreq", e.eqCutHighPos);
    put("cutHighQ", jsMathRound(e.eqCutHighQ * 100));
  } else if (kind == kRackSpace) {
    put("width", jsMathRound(e.spWidth * 100));
    put("turn", jsMathRound(e.spTurn));
    put("swing", jsMathRound(e.spSwing * 100));
    put("offset", jsMathRound(e.spOffset * 10));
    b.panel.setSelect(at("sync"), utf8To16(e.spSync));
  } else if (kind == kRackRotary) {
    put("mix", jsMathRound(e.roMix * 100));
    put("speed", jsMathRound(e.roSpeed * 100));
    put("width", jsMathRound(e.roWidth * 100));
  }
}
// The time a synced echo shows is the tempo's, and its slider stands still.
inline void syncEchoPanel(Brain& b, const Keyboard& keys) {
  // Each module the hand it shows (G6): four targets where there was one.
  char sides[40];
  b.echoShown.assign(echoSides(b, keys, sides));  // into the room it has: a morph walking the delay comes through here
  echoPanelWrite(b, "dl1", kRackDelay, echoTarget(b, keys, kHandDelay));
  echoPanelWrite(b, "ch1", kRackChorus, echoTarget(b, keys, kHandChorus));
  echoPanelWrite(b, "ph1", kRackPhaser, echoTarget(b, keys, kHandPhaser));
  echoPanelWrite(b, "rv1", kRackReverb, echoTarget(b, keys, kHandReverb));
  echoPanelWrite(b, "eq1", kRackEq, echoTarget(b, keys, kHandEq));
  echoPanelWrite(b, "sp1", kRackSpace, echoTarget(b, keys, kHandSpace));
  // The Rotary's only while the rack holds one: it is not one of today's seven, whose controls the panel always has.
  bool rotary = false;  // a plain look, since rackFirstNumber is below and this is asked on the audio thread
  for (int k = 0; k < b.rackCount; k++) rotary = rotary || b.rack[static_cast<std::size_t>(k)].place == kRackRotary;
  if (rotary) echoPanelWrite(b, "ro1", kRackRotary, echoTarget(b, keys, kHandRotary));
}
/* The EQ's frequencies from their knobs' places (17 Nov), the page's EQ_BANDS:
   four octaves from 40 Hz for the low shelf, six from 125 Hz for the mid, four
   from 1 kHz for the high shelf, so the middle of each knob is 160 Hz, 1 kHz
   and 4 kHz. In octaves, so a knob turned is a musical distance wherever it is. */
/* Each band's frequency from its knob's place (22 Nov, setup version 14): the
   whole audible range for every band, 20 Hz to 20 kHz on the voice filter's
   cutoff law (cutoffHz, a thousand steps over three decades), so the high
   shelf can be taken to the top and the low one to the bottom. Until then
   each band had a span of its own over a hundred steps - 40 to 640 Hz, 125 Hz
   to 8 kHz, 1 to 16 kHz - which migrateSetup's 13 -> 14 pass turns into this
   law's places exactly (eqPlaceOfOldSpan, setup.h). The bands may cross: each
   is its own filter, and the response is their product whichever way round
   they stand. The band is kept in the signature for the face's sake, which
   asks by band. */
inline double eqHz(int /*band*/, double pos) { return cutoffHz(std::fmax(0.0, std::fmin(1000.0, pos))); }
inline void eqSend(Generator& gen, const Brain::EchoState& e, int layer) {
  // A band switched off (23 Nov) is told as what the chain already leaves out: a gain of nought, a cut at its end.
  gen.set("eqLow", e.eqLowOn ? e.eqLow : 0, layer); gen.set("eqLowHz", eqHz(0, e.eqLowPos), layer);
  gen.set("eqMid", e.eqMidOn ? e.eqMid : 0, layer); gen.set("eqMidHz", eqHz(1, e.eqMidPos), layer);
  gen.set("eqMidWidth", e.eqWidth, layer);
  gen.set("eqHigh", e.eqHighOn ? e.eqHigh : 0, layer); gen.set("eqHighHz", eqHz(2, e.eqHighPos), layer);
  gen.set("eqCutLowHz", e.eqCutLowOn ? eqHz(3, e.eqCutLowPos) : 20, layer); gen.set("eqCutLowQ", e.eqCutLowQ, layer);
  gen.set("eqCutHighHz", e.eqCutHighOn ? eqHz(4, e.eqCutHighPos) : 20000, layer); gen.set("eqCutHighQ", e.eqCutHighQ, layer);
  gen.set("eqOn", e.eqOn ? 1 : 0, layer);
}

inline void spaceSend(const Brain& b, Generator& gen, const Brain::EchoState& e, int layer) {
  gen.set("spaceWidth", e.spWidth, layer); gen.set("spaceTurn", e.spTurn * kPi / 180, layer);
  gen.set("spaceSwingHz", spaceSwingHz(b, e), layer); gen.set("spaceOffsetMs", e.spOffset, layer);
  gen.set("spaceFull", e.spFull ? 1 : 0, layer);
}

// The Rotary's (8 Dec), a layer's.
inline void rotarySend(Generator& gen, const Brain::EchoState& e, int layer) {
  gen.set("rotaryMix", e.roMix, layer); gen.set("rotarySpeed", e.roSpeed, layer);
  gen.set("rotaryWidth", e.roWidth, layer); gen.set("rotaryBrake", e.roBrake ? 1 : 0, layer);
}

// The Delay's fade and shift and the Chorus's mode and Drift (1 Dec), a layer's.
inline void modesSend(Generator& gen, const Brain::EchoState& e, int layer) {
  gen.set("delayPhosphor", e.phosphor ? 1 : 0, layer); gen.set("delayShiftHz", e.shiftHz, layer);
  gen.set("chorusDrift", e.drift ? 1 : 0, layer); gen.set("driftCopies", e.driftCopies, layer);
  gen.set("driftWander", e.driftWander, layer); gen.set("driftWidth", e.driftWidth, layer);
}

// syncPlane, syncEcho, syncCrossings, syncQuantiser: the state written to the
// generator whole.
// Layer B's, into layer B; following A's while it has none of its own.
inline void syncPlaneB(Brain& b, Generator& gen) {
  b.planeB.own = !handLinked(b, kHandPlane);
  if (!b.planeB.own) planeBFollow(b);
  const Brain::PlaneBState& p = b.planeB;
  gen.set("own", ownMask(b), 1);
  gen.set("planeMirror", p.mirror, 1); gen.set("planeLimit", p.limit, 1); gen.set("planeRadius", p.radius, 1);
  gen.set("planeTwist", p.twist * kTwoPi, 1); gen.set("planeSnap", p.snap, 1);
  gen.set("planeScaleX", p.scaleX, 1); gen.set("planeScaleY", p.scaleY, 1); gen.set("planeShear", p.shear, 1);
  gen.set("planeTurn", p.turn * kTwoPi, 1);
  gen.set("planeEach", p.each, 1); gen.set("planeSoft", p.soft, 1);
  gen.set("planeType", p.type, 1); gen.set("spinByNote", p.spinByNote, 1); gen.set("spinRatio", p.spinRatio, 1);
  gen.set("spinHz", p.spinHz, 1); gen.set("spinHand", p.spinHand, 1); gen.set("spinMix", p.spinMix, 1);
  gen.set("spinLowKeep", p.spinLowKeep, 1);
  gen.set("orbitRing", p.orbitRing, 1); gen.set("orbitColour", p.orbitColour, 1); gen.set("orbitMallet", p.orbitMallet, 1);
}
inline void syncPlane(Brain& b, Generator& gen) {
  syncPlaneB(b, gen);
  const Brain::PlaneState& p = b.plane;
  gen.set("planeMirror", p.mirror); gen.set("planeLimit", p.limit); gen.set("planeRadius", p.radius);
  gen.set("planeOS", p.os); gen.set("planeTwist", p.twist * kTwoPi);
  gen.set("planeSnap", p.snap); gen.set("planeScaleX", p.scaleX); gen.set("planeScaleY", p.scaleY);
  gen.set("planeShear", p.shear);
  gen.set("planeEach", p.each); gen.set("planeSoft", p.soft);
  gen.set("planeType", p.type); gen.set("spinByNote", p.spinByNote); gen.set("spinRatio", p.spinRatio);
  gen.set("spinHz", p.spinHz); gen.set("spinHand", p.spinHand); gen.set("spinMix", p.spinMix);
  gen.set("spinLowKeep", p.spinLowKeep);
  gen.set("orbitRing", p.orbitRing); gen.set("orbitColour", p.orbitColour); gen.set("orbitMallet", p.orbitMallet);
}
/* The rack with its phaser, chorus and delay in `order` (one of kFxOrders'
   letters) where the three stand: the face's order menu before R3, which a
   plugin project saved then may keep a hand on. A rack without all three, or
   an order that is not three letters, keeps its order. In place: nothing
   allocated. */
inline void rackLay(Brain& b, const std::vector<RackId>& entries);
inline void rackReorder(Brain& b, const std::string& order) {
  std::array<int, 3> at {};
  int n = 0;
  for (int i = 0; i < b.rackCount; i++) {
    const int p = b.rack[static_cast<std::size_t>(i)].place;
    if ((p == kRackPhaser || p == kRackChorus || p == kRackDelay) && n < 3) at[static_cast<std::size_t>(n++)] = i;
  }
  if (n != 3 || order.size() != 3) return;
  std::array<RackId, 3> three {};
  int m = 0;
  for (const char c : order) {
    const int place = c == 'p' ? kRackPhaser : c == 'c' ? kRackChorus : kRackDelay;
    for (const int i : at) if (b.rack[static_cast<std::size_t>(i)].place == place && m < 3) three[static_cast<std::size_t>(m++)] = b.rack[static_cast<std::size_t>(i)];
  }
  if (m != 3) return;
  std::vector<RackId> list(b.rack.begin(), b.rack.begin() + b.rackCount);
  for (int k = 0; k < 3; k++) list[static_cast<std::size_t>(at[static_cast<std::size_t>(k)])] = three[static_cast<std::size_t>(k)];
  // Laid out again (R4), so each instance keeps its slot as it moves, as a hand on the box does.
  rackLay(b, list);
}
// The rack as the face's `rack` text box holds it: its instances in order, apart by spaces.
inline std::u16string rackShown(const Brain& b) {
  return rackText(std::vector<RackId>(b.rack.begin(), b.rack.begin() + b.rackCount));
}
/* The rack moved by a hand (R3): the face's `rack` text box, the instances
   in their new order. Read by the ["rack"] rule, as a code's is, so a Plane
   named below another module is pinned back to the top (decision 9) and a
   repeat or a second of a type is dropped. Only an order of the instances
   the rack already holds is taken: which instances there are is R4's Add
   and Delete, which tell the matrix too, so a text naming any other set is
   refused and the rack stays as it was. The page's rackMoveOf is this. The
   text is parsed, as a hand's text always is; the order goes into the fixed
   array, and the blocks after make nothing. */
inline void rackLay(Brain& b, const std::vector<RackId>& entries);
inline bool rackMove(Brain& b, const std::u16string& text) {
  const Json given = Json::string(text);
  const std::vector<RackId> entries = rackEntries(&given);
  if (static_cast<int>(entries.size()) != b.rackCount) return false;
  for (const auto& e : entries) {
    bool held = false;
    for (int k = 0; k < b.rackCount; k++)
      held = held || (b.rack[static_cast<std::size_t>(k)].place == e.place && b.rack[static_cast<std::size_t>(k)].number == e.number);
    if (!held) return false;
  }
  // Each module keeps its slot (R4), so a move tells the matrix nothing.
  rackLay(b, entries);
  return true;
}
/* The rack's order to both generators' racks, each module with its slot (a
   fixed array: nothing allocated). A module over the ceiling is left out,
   so it plays nothing; the face says so on its line. */
inline void rackSend(const Brain& b, Generator& gen) {
  std::array<Rack::Entry, kRackCap> entries {};
  int n = 0;
  for (int k = 0; k < b.rackCount; k++) {
    if (b.rackOverAt[static_cast<std::size_t>(k)]) continue;
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    entries[static_cast<std::size_t>(n++)] = { b.rackSlot[static_cast<std::size_t>(k)], r.place, r.number };
  }
  gen.setRack(entries.data(), n);
}
// Layer B's, into layer B, following A's while it has none of its own.
inline void syncEchoB(Brain& b, Generator& gen) {
  // Each module the hands share follows A's (G6); B's own of the rest are its own.
  Brain::EchoState& f = b.echoB;
  const Brain::EchoState& a = b.echo;
  if (handLinked(b, kHandDelay)) {
    f.mix = a.mix; f.ms = a.ms; f.sync = a.sync; f.feedback = a.feedback; f.pingPong = a.pingPong;
    f.tone = a.tone; f.lowCut = a.lowCut; f.width = a.width; f.wow = a.wow;
    f.phosphor = a.phosphor; f.shiftHz = a.shiftHz;
  }
  if (handLinked(b, kHandChorus)) {
    f.chorus = a.chorus; f.rate = a.rate; f.depthMs = a.depthMs; f.centreMs = a.centreMs; f.chorusFeedback = a.chorusFeedback;
    f.drift = a.drift; f.driftCopies = a.driftCopies; f.driftWander = a.driftWander; f.driftWidth = a.driftWidth;
  }
  if (handLinked(b, kHandPhaser)) { f.phaser = a.phaser; f.phRate = a.phRate; f.phDepth = a.phDepth; f.phFeedback = a.phFeedback; }
  if (handLinked(b, kHandReverb)) {
    f.rvMix = a.rvMix; f.rvSize = a.rvSize; f.rvTone = a.rvTone; f.rvPre = a.rvPre; f.rvSpread = a.rvSpread;
  }
  if (handLinked(b, kHandEq)) {
    f.eqLow = a.eqLow; f.eqLowPos = a.eqLowPos; f.eqMid = a.eqMid; f.eqMidPos = a.eqMidPos; f.eqWidth = a.eqWidth;
    f.eqHigh = a.eqHigh; f.eqHighPos = a.eqHighPos; f.eqOn = a.eqOn;
    f.eqCutLowPos = a.eqCutLowPos; f.eqCutLowQ = a.eqCutLowQ; f.eqCutHighPos = a.eqCutHighPos; f.eqCutHighQ = a.eqCutHighQ;
    f.eqLowOn = a.eqLowOn; f.eqMidOn = a.eqMidOn; f.eqHighOn = a.eqHighOn; f.eqCutLowOn = a.eqCutLowOn; f.eqCutHighOn = a.eqCutHighOn;
  }
  if (handLinked(b, kHandSpace)) {
    f.spWidth = a.spWidth; f.spTurn = a.spTurn; f.spSwing = a.spSwing; f.spSync = a.spSync; f.spOffset = a.spOffset; f.spFull = a.spFull;
  }
  if (handLinked(b, kHandRotary)) { f.roMix = a.roMix; f.roSpeed = a.roSpeed; f.roWidth = a.roWidth; f.roBrake = a.roBrake; }
  gen.set("own", ownMask(b), 1);
  const Brain::EchoState& e = b.echoB;
  gen.set("delayMix", e.mix, 1); gen.set("delayMs", delayTimeMs(b, e), 1); gen.set("delayFeedback", e.feedback, 1);
  gen.set("delayPingPong", e.pingPong ? 1 : 0, 1); gen.set("chorusMix", e.chorus, 1); gen.set("chorusRate", e.rate, 1);
  gen.set("delayTone", e.tone, 1); gen.set("delayLowCut", e.lowCut, 1); gen.set("delayWidth", e.width, 1); gen.set("delayWow", e.wow, 1);
  gen.set("chorusDepthMs", e.depthMs, 1); gen.set("chorusMs", e.centreMs, 1);
  gen.set("chorusFeedback", e.chorusFeedback, 1);
  modesSend(gen, e, 1);
  gen.set("phaserMix", e.phaser, 1); gen.set("phaserRate", e.phRate, 1); gen.set("phaserDepth", e.phDepth, 1);
  gen.set("phaserFeedback", e.phFeedback, 1);
  gen.set("reverbMix", e.rvMix, 1); gen.set("reverbSize", e.rvSize, 1); gen.set("reverbTone", e.rvTone, 1);
  gen.set("reverbPreMs", e.rvPre, 1); gen.set("reverbSpread", e.rvSpread, 1);
  eqSend(gen, e, 1);
  spaceSend(b, gen, e, 1);
  rotarySend(gen, e, 1);
}
inline void syncEcho(Brain& b, Generator& gen) {
  syncEchoB(b, gen);
  const Brain::EchoState& e = b.echo;
  gen.set("delayMix", e.mix); gen.set("delayMs", delayTimeMs(b)); gen.set("delayFeedback", e.feedback);
  gen.set("delayPingPong", e.pingPong ? 1 : 0); gen.set("chorusMix", e.chorus); gen.set("chorusRate", e.rate);
  gen.set("delayTone", e.tone); gen.set("delayLowCut", e.lowCut); gen.set("delayWidth", e.width); gen.set("delayWow", e.wow);
  gen.set("chorusDepthMs", e.depthMs); gen.set("chorusMs", e.centreMs); gen.set("chorusFeedback", e.chorusFeedback);
  modesSend(gen, e, 0);
  gen.set("phaserMix", e.phaser); gen.set("phaserRate", e.phRate); gen.set("phaserDepth", e.phDepth);
  gen.set("phaserFeedback", e.phFeedback);
  gen.set("reverbMix", e.rvMix); gen.set("reverbSize", e.rvSize); gen.set("reverbTone", e.rvTone);
  gen.set("reverbPreMs", e.rvPre); gen.set("reverbSpread", e.rvSpread);
  eqSend(gen, e, 0);
  spaceSend(b, gen, e, 0);
  rotarySend(gen, e, 0);
  rackSend(b, gen);
}
// --- the rack's further modules (free-rack R4, web/docs/free-rack.md) --------------------

inline std::vector<RackId> rackList(const Brain& b) { return std::vector<RackId>(b.rack.begin(), b.rack.begin() + b.rackCount); }
// An instance's entry in the rack, or -1.
inline int rackIndex(const Brain& b, int place, int number) {
  for (int k = 0; k < b.rackCount; k++)
    if (b.rack[static_cast<std::size_t>(k)].place == place && b.rack[static_cast<std::size_t>(k)].number == number) return k;
  return -1;
}
// The number of a type's first-made, the lowest the rack holds of it, or 0 for none.
inline int rackFirstNumber(const Brain& b, int place) {
  int first = 0;
  for (int k = 0; k < b.rackCount; k++) {
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    if (r.place == place && (first == 0 || r.number < first)) first = r.number;
  }
  return first;
}
// An instance id read from ASCII ("dl2"), as setup.h's rackIdOf, nothing made.
inline RackId rackIdAscii(std::string_view id) {
  RackId out;
  if (id.size() < 3 || id.size() > 6) return out;
  int place = -1;
  for (int p = 0; p < kRackPlaces; p++) if (id.substr(0, 2) == kRackCodes[p]) place = p;
  if (place < 0 || id[2] < '1' || id[2] > '9') return out;
  int n = 0;
  for (std::size_t i = 2; i < id.size(); i++) {
    if (id[i] < '0' || id[i] > '9') return out;
    n = n * 10 + (id[i] - '0');
  }
  return { place, n };
}
/* A control's instance, its entry and slot where the rack holds it, and the
   name after the dash ("mix"); place -1 for an id that is not a module's.
   Nothing is made. */
struct RackControlHere { int index = -1, slot = -1, place = -1, number = 0; std::string_view name; };
inline RackControlHere rackControlHere(const Brain& b, std::string_view id) {
  RackControlHere out;
  const std::size_t dash = id.find('-');
  if (dash == std::string_view::npos) return out;
  const RackId r = rackIdAscii(id.substr(0, dash));
  if (r.place < 0) return out;
  out.place = r.place; out.number = r.number; out.name = id.substr(dash + 1);
  out.index = rackIndex(b, r.place, r.number);
  if (out.index >= 0) out.slot = b.rackSlot[static_cast<std::size_t>(out.index)];
  return out;
}
/* A rack control's id as the brain names it (R4): the first-made of a type
   under its type's code and 1, whatever its number - "dl1-mix" for a dl2
   that is the first delay the rack holds - so every handler, panel value and
   host parameter that names a type's module goes on naming its first-made,
   as the one module of a type always was; a further module under its own.
   None where the id is already so. The instrument turns an id back to the
   module's own before it keeps a hand on it (rackRealId), so nothing stored
   ever names a module by a number it has not got. */
inline std::optional<std::string> rackCanonical(const Brain& b, std::string_view id) {
  const RackControlHere c = rackControlHere(b, id);
  if (c.slot < 0 || c.slot >= kRackPlaces || c.number == 1) return std::nullopt;
  return std::string(kRackCodes[c.place]) + "1-" + std::string(c.name);
}
inline std::string rackRealId(const Brain& b, const std::string& id) {
  if (id.size() < 4 || id[2] != '1' || id[3] != '-') return id;
  const RackId r = rackIdAscii(std::string_view(id).substr(0, 3));
  if (r.place < 0 || rackIndex(b, r.place, 1) >= 0) return id;
  const int first = rackFirstNumber(b, r.place);
  return first == 0 ? id : std::string(kRackCodes[r.place]) + std::to_string(first) + id.substr(3);
}
// A further module's slot for a control id, or -1 (the first-made's, or none the rack holds).
inline int extraSlotOf(const Brain& b, std::string_view id) {
  const RackControlHere c = rackControlHere(b, id);
  return c.slot >= kRackPlaces ? c.slot : -1;
}
inline std::string rackInstText(const RackId& id) { return std::string(kRackCodes[id.place]) + std::to_string(id.number); }
/* The section a routing's destination follows, knowing the rack: a type's
   module's only for its first-made, a further module's none (its link is
   its own, extraSetLink and linksSettle read its routings by its id). */
inline int routingSection(const Brain& b, std::string_view dest) {
  if (const RackDest d = rackDestOf(dest); d.id.place >= 0)
    return rackFirstNumber(b, d.id.place) == d.id.number ? handSectionOfDest(dest) : -1;
  return handSectionOfDest(dest);
}

// Which hand's state a further module's controls write: B's own while it is and B is edited, as echoTarget.
inline bool extraEditsB(const Brain& b, const Keyboard& keys, int slot) {
  return !b.panelHeldOnA && keys.layersOn() && b.extras[static_cast<std::size_t>(slot)].own && keys.editLayer() == 1;
}
inline Brain::EchoState& extraTarget(Brain& b, const Keyboard& keys, int slot) {
  Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
  return extraEditsB(b, keys, slot) ? x.b : x.a;
}
// A further module's sliders and menus on the panel, under its own id.
inline Brain::PlaneShape& extraPlaneTarget(Brain& b, const Keyboard& keys, int slot) {
  Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
  return extraEditsB(b, keys, slot) ? x.pb : x.pa;
}
inline void extraPanel(Brain& b, const Keyboard& keys, int slot) {
  const Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
  if (x.id.place < 0) return;
  if (x.id.place == kRackPlane) { planePanelWrite(b, rackInstText(x.id), extraPlaneTarget(b, keys, slot)); return; }
  echoPanelWrite(b, rackInstText(x.id), x.id.place, extraTarget(b, keys, slot));
}
/* Every further module's; and which of them show B (a bit a slot), so the
   panel is written again only when that changes (syncLayerPanel). */
inline int extrasSides(const Brain& b, const Keyboard& keys) {
  int sides = 0;
  for (int s = kRackPlaces; s < kRackSlots; s++) if (extraEditsB(b, keys, s)) sides |= 1 << s;
  return sides;
}
inline void extrasPanel(Brain& b, const Keyboard& keys) {
  for (int s = kRackPlaces; s < kRackSlots; s++) extraPanel(b, keys, s);
  b.extrasShown = extrasSides(b, keys);
}
/* A slider of a further module's, by its name, into a hand's state, in the
   state's units; false for a name its type has not got. The first-made's
   handler reads the same table (sliderInput), so the two cannot part. */
inline bool echoSetRange(Brain::EchoState& e, int kind, std::string_view name, double v) {
  if (kind == kRackDelay) {
    if (name == "mix") e.mix = v / 100; else if (name == "ms") e.ms = v; else if (name == "feedback") e.feedback = v / 100;
    else if (name == "tone") e.tone = v / 100; else if (name == "lowCut") e.lowCut = v / 100;
    else if (name == "width") e.width = v / 100; else if (name == "wow") e.wow = v / 100; else if (name == "shift") e.shiftHz = v / 10;
    else return false;
  } else if (kind == kRackChorus) {
    if (name == "copies") e.driftCopies = v; else if (name == "wander") e.driftWander = v / 100;
    else if (name == "width") e.driftWidth = v / 100; else if (name == "mix") e.chorus = v / 100;
    else if (name == "rate") e.rate = v / 100; else if (name == "depth") e.depthMs = v / 10;
    else if (name == "time") e.centreMs = v / 10; else if (name == "feedback") e.chorusFeedback = v / 100;
    else return false;
  } else if (kind == kRackPhaser) {
    if (name == "mix") e.phaser = v / 100; else if (name == "rate") e.phRate = v / 100;
    else if (name == "depth") e.phDepth = v / 100; else if (name == "feedback") e.phFeedback = v / 100;
    else return false;
  } else if (kind == kRackReverb) {
    if (name == "mix") e.rvMix = v / 100; else if (name == "size") e.rvSize = v / 100; else if (name == "tone") e.rvTone = v / 100;
    else if (name == "pre") e.rvPre = v; else if (name == "spread") e.rvSpread = v / 100;
    else return false;
  } else if (kind == kRackEq) {
    if (name == "low") e.eqLow = v / 10; else if (name == "lowFreq") e.eqLowPos = v; else if (name == "mid") e.eqMid = v / 10;
    else if (name == "midFreq") e.eqMidPos = v; else if (name == "midWidth") e.eqWidth = v / 10;
    else if (name == "high") e.eqHigh = v / 10; else if (name == "highFreq") e.eqHighPos = v;
    else if (name == "cutLowFreq") e.eqCutLowPos = v; else if (name == "cutLowQ") e.eqCutLowQ = v / 100;
    else if (name == "cutHighFreq") e.eqCutHighPos = v; else if (name == "cutHighQ") e.eqCutHighQ = v / 100;
    else return false;
  } else if (kind == kRackSpace) {
    if (name == "width") e.spWidth = v / 100; else if (name == "turn") e.spTurn = v;
    else if (name == "swing") e.spSwing = v / 100; else if (name == "offset") e.spOffset = v / 10;
    else return false;
  } else if (kind == kRackRotary) {
    if (name == "mix") e.roMix = v / 100; else if (name == "speed") e.roSpeed = v / 100; else if (name == "width") e.roWidth = v / 100;
    else return false;
  } else return false;
  return true;
}
/* And a menu or a switch of a module's, by its name: a word (`text`) or a
   switch's state (`checked`). Whether it asks the panel written again: the
   menus whose value shows elsewhere (the synced time, the fade, the mode). */
enum class EchoChoice { None, Set, SetShown };
inline EchoChoice echoSetChoice(Brain::EchoState& e, int kind, std::string_view name, const std::string& text, bool checked) {
  if (kind == kRackDelay) {
    if (name == "sync") { e.sync = text; return EchoChoice::SetShown; }
    if (name == "pingPong") { e.pingPong = checked; return EchoChoice::Set; }
    if (name == "fade") { e.phosphor = text == "phosphor"; return EchoChoice::SetShown; }
  } else if (kind == kRackChorus) {
    if (name == "mode") { e.drift = text == "drift"; return EchoChoice::SetShown; }
  } else if (kind == kRackSpace) {
    if (name == "sync") { e.spSync = text; return EchoChoice::SetShown; }
    if (name == "full") { e.spFull = checked; return EchoChoice::Set; }
  } else if (kind == kRackRotary) {
    if (name == "brake") { e.roBrake = checked; return EchoChoice::Set; }
  } else if (kind == kRackEq) {
    if (name == "on") { e.eqOn = checked; return EchoChoice::Set; }
    bool* band = name == "lowOn" ? &e.eqLowOn : name == "midOn" ? &e.eqMidOn : name == "highOn" ? &e.eqHighOn
               : name == "cutLowOn" ? &e.eqCutLowOn : name == "cutHighOn" ? &e.eqCutHighOn : nullptr;
    if (band) { *band = checked; return EchoChoice::Set; }
  }
  return EchoChoice::None;
}
/* A further module's settings into the generator, each hand's, in the
   fields the types' own are told in (syncEcho), for the slot it stands in;
   B's a copy of A's while it has none of its own, as echoB is. */
inline void extraSend(Brain& b, Generator& gen, int slot) {
  Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
  if (x.id.place < 0) return;
  if (!x.own) { const std::optional<double> sent = x.b.sent; x.b = x.a; x.b.sent = sent; }
  // A further Plane (R5): its shape, by the fields the first's is told in (syncPlane), less the matrix and the turn.
  if (x.id.place == kRackPlane) {
    if (!x.own) x.pb = x.pa;
    for (int layer = 0; layer < 2; layer++) {
      const Brain::PlaneShape& p = layer == 0 ? x.pa : x.pb;
      const auto set = [&](std::string_view f, double v) { gen.setExtra(slot, f, v, layer); };
      set("planeMirror", p.mirror); set("planeLimit", p.limit); set("planeRadius", p.radius); set("planeTwist", p.twist * kTwoPi);
      set("planeSnap", p.snap); set("planeEach", p.each); set("planeSoft", p.soft); set("planeType", p.type);
      set("spinByNote", p.spinByNote); set("spinRatio", p.spinRatio); set("spinHz", p.spinHz); set("spinHand", p.spinHand);
      set("spinMix", p.spinMix); set("spinLowKeep", p.spinLowKeep);
      set("orbitRing", p.orbitRing); set("orbitColour", p.orbitColour); set("orbitMallet", p.orbitMallet);
    }
    return;
  }
  for (int layer = 0; layer < 2; layer++) {
    const Brain::EchoState& e = layer == 0 ? x.a : x.b;
    const auto set = [&](std::string_view f, double v) { gen.setExtra(slot, f, v, layer); };
    switch (x.id.place) {
      case kRackDelay:
        set("delayMix", e.mix); set("delayMs", delayTimeMs(b, e)); set("delayFeedback", e.feedback);
        set("delayPingPong", e.pingPong ? 1 : 0); set("delayTone", e.tone); set("delayLowCut", e.lowCut);
        set("delayWidth", e.width); set("delayWow", e.wow); set("delayPhosphor", e.phosphor ? 1 : 0); set("delayShiftHz", e.shiftHz);
        break;
      case kRackChorus:
        set("chorusMix", e.chorus); set("chorusRate", e.rate); set("chorusDepthMs", e.depthMs); set("chorusMs", e.centreMs);
        set("chorusFeedback", e.chorusFeedback); set("chorusDrift", e.drift ? 1 : 0); set("driftCopies", e.driftCopies);
        set("driftWander", e.driftWander); set("driftWidth", e.driftWidth);
        break;
      case kRackPhaser:
        set("phaserMix", e.phaser); set("phaserRate", e.phRate); set("phaserDepth", e.phDepth); set("phaserFeedback", e.phFeedback);
        break;
      case kRackReverb:
        set("reverbMix", e.rvMix); set("reverbSize", e.rvSize); set("reverbTone", e.rvTone); set("reverbPreMs", e.rvPre);
        set("reverbSpread", e.rvSpread);
        break;
      case kRackEq:
        set("eqLow", e.eqLowOn ? e.eqLow : 0); set("eqLowHz", eqHz(0, e.eqLowPos)); set("eqMid", e.eqMidOn ? e.eqMid : 0);
        set("eqMidHz", eqHz(1, e.eqMidPos)); set("eqMidWidth", e.eqWidth); set("eqHigh", e.eqHighOn ? e.eqHigh : 0);
        set("eqHighHz", eqHz(2, e.eqHighPos)); set("eqCutLowHz", e.eqCutLowOn ? eqHz(3, e.eqCutLowPos) : 20);
        set("eqCutLowQ", e.eqCutLowQ); set("eqCutHighHz", e.eqCutHighOn ? eqHz(4, e.eqCutHighPos) : 20000);
        set("eqCutHighQ", e.eqCutHighQ); set("eqOn", e.eqOn ? 1 : 0);
        break;
      case kRackSpace:
        set("spaceWidth", e.spWidth); set("spaceTurn", e.spTurn * kPi / 180); set("spaceSwingHz", spaceSwingHz(b, e));
        set("spaceOffsetMs", e.spOffset); set("spaceFull", e.spFull ? 1 : 0);
        break;
      case kRackRotary:
        set("rotaryMix", e.roMix); set("rotarySpeed", e.roSpeed); set("rotaryWidth", e.roWidth); set("rotaryBrake", e.roBrake ? 1 : 0);
        break;
      default: break;
    }
  }
}
inline void extrasSync(Brain& b, Generator& gen) {
  for (int s = kRackPlaces; s < kRackSlots; s++) extraSend(b, gen, s);
  gen.set("own", ownMask(b), 1);
}
/* The rack's instances for the matrix, each with its slot - those over the
   ceiling too, whose routings reach a slot the engine does not step, so a
   move that brings one back under it needs nothing told. */
inline std::vector<RackPlaced> rackPlaced(const Brain& b) {
  std::vector<RackPlaced> out;
  for (int k = 0; k < b.rackCount; k++) {
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    out.push_back({ r.place, r.number, b.rackSlot[static_cast<std::size_t>(k)] });
  }
  return out;
}
/* The rack's entries set from a list, with their slots - a module the rack
   held keeps its slot, a further module new to it takes the first free one
   after the types' own, and a first-made stands in its type's - and which
   are over the ceiling. The further modules' state is the caller's. */
inline void rackLay(Brain& b, const std::vector<RackId>& entries) {
  const std::array<RackId, kRackCap> was = b.rack;
  const std::array<int, kRackCap> wasSlot = b.rackSlot;
  const int wasCount = b.rackCount;
  std::array<bool, kRackSlots> taken {};
  b.rackCount = 0;
  for (const auto& e : entries) {
    if (b.rackCount == kRackCap) break;
    b.rack[static_cast<std::size_t>(b.rackCount++)] = e;
  }
  std::array<int, kRackCap> slot {};
  slot.fill(-1);
  for (int k = 0; k < b.rackCount; k++) {
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    if (rackFirstNumber(b, r.place) == r.number) { slot[static_cast<std::size_t>(k)] = r.place; continue; }
    for (int j = 0; j < wasCount; j++) {
      const int s = wasSlot[static_cast<std::size_t>(j)];
      if (was[static_cast<std::size_t>(j)].place == r.place && was[static_cast<std::size_t>(j)].number == r.number
          && s >= kRackPlaces && !taken[static_cast<std::size_t>(s)]) { slot[static_cast<std::size_t>(k)] = s; taken[static_cast<std::size_t>(s)] = true; }
    }
  }
  for (int k = 0; k < b.rackCount; k++) {
    if (slot[static_cast<std::size_t>(k)] >= 0) continue;
    for (int s = kRackPlaces; s < kRackSlots; s++)
      if (!taken[static_cast<std::size_t>(s)]) { slot[static_cast<std::size_t>(k)] = s; taken[static_cast<std::size_t>(s)] = true; break; }
  }
  b.rackSlot = slot;
  const std::vector<bool> over = rackOver(rackList(b));
  b.rackOverAt.fill(false);
  for (int k = 0; k < b.rackCount; k++) b.rackOverAt[static_cast<std::size_t>(k)] = over[static_cast<std::size_t>(k)];
}
/* A hand's text for the rack's modules read (R4): the rack's ids, then, after
   a bar, each copy as `copy=original` ("pl1 eq1 dl1 dl2|dl2=dl1"). The ids by
   the ["rack"] rule; a copy whose ids do not read, or whose copy is not in
   the rack, is dropped. */
struct RackEditText { std::vector<RackId> entries; std::vector<std::pair<RackId, RackId>> copies; };
inline RackEditText rackEditRead(const std::u16string& text) {
  RackEditText out;
  const std::size_t bar = text.find(u'|');
  const Json ids = Json::string(text.substr(0, bar));
  out.entries = rackEntries(&ids);
  if (bar == std::u16string::npos) return out;
  std::size_t at = bar + 1;
  while (at < text.size()) {
    std::size_t end = text.find(u' ', at);
    if (end == std::u16string::npos) end = text.size();
    const std::u16string_view part = std::u16string_view(text).substr(at, end - at);
    const std::size_t eq = part.find(u'=');
    if (eq != std::u16string_view::npos) {
      const RackId to = rackIdOf(part.substr(0, eq)), from = rackIdOf(part.substr(eq + 1));
      if (to.place >= 0 && from.place == to.place) out.copies.push_back({ to, from });
    }
    at = end + 1;
  }
  return out;
}
/* The rack's modules changed by a hand (R4): Add, Delete and Duplicate, which
   the face sends as one text (rackEditRead) and never through the `rack` box,
   which takes only an order of the modules it holds (rackMove). Each module
   the rack held keeps its state, both hands' and its link; one new to it
   starts where its type does, or as a copy of the module it names, both
   hands, link and all (decision 5 - its routings are copied by the face,
   which sends them). The first-made of each type is `echo`'s and its
   section's, so when it goes the next takes its place there, and the
   Picture's push and the host's knob go with it (decisions 3 and 4); a type
   none is left of starts again. A Plane new to the rack starts as a Plane
   does. Then the matrix, the engine and the panel are told, the `rack` box
   with them. Every module may go, the Plane included. */
inline bool rackEdit(Brain& b, Generator& gen, const Keyboard& keys, Matrix& matrix, const std::u16string& text) {
  const RackEditText edit = rackEditRead(text);
  // Each module's state as it was; a Plane's (R5) its shape for each hand, the first's out of `plane` and `planeB`.
  struct Held { RackId id; Brain::EchoState a, b; bool own = false; Brain::PlaneShape pa, pb; };
  std::vector<Held> held;
  bool hadPlane = false;
  for (int k = 0; k < b.rackCount; k++) {
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    if (r.place == kRackPlane) hadPlane = true;
    const int s = b.rackSlot[static_cast<std::size_t>(k)];
    if (s < kRackPlaces) {
      held.push_back({ r, b.echo, b.echoB, !handLinked(b, rackSection(r.place)), b.plane, b.planeB });
    } else {
      const Brain::Extra& x = b.extras[static_cast<std::size_t>(s)];
      held.push_back({ r, x.a, x.b, x.own, x.pa, x.pb });
    }
  }
  const auto find = [&](const RackId& id) -> const Held* {
    for (const auto& h : held) if (h.id.place == id.place && h.id.number == id.number) return &h;
    return nullptr;
  };
  std::vector<Held> next;
  bool plane = false;
  for (const auto& e : edit.entries) {
    if (e.place == kRackPlane) plane = true;
    if (const Held* h = find(e)) { next.push_back(*h); continue; }
    const Held* from = nullptr;
    for (const auto& [to, src] : edit.copies) if (to.place == e.place && to.number == e.number) from = find(src);
    Held h = from ? *from : Held {};
    h.id = e;
    next.push_back(h);
  }
  // A Plane new to the rack starts as a Plane does: its shape at rest, the hands linked.
  if (plane && !hadPlane) {
    static_cast<Brain::PlaneShape&>(b.plane) = Brain::PlaneShape {};
    static_cast<Brain::PlaneShape&>(b.planeB) = Brain::PlaneShape {};
    b.planeB.turn = 0;
    b.handOwn[static_cast<std::size_t>(kHandPlane)] = false;
  }
  rackLay(b, edit.entries);
  for (auto& x : b.extras) x = Brain::Extra {};
  /* The first-made Plane's shape and link (R5): the one that was, or, the
     first deleted, the next's, which takes its place as a delay's does
     below. A Plane new to a rack that had none started as a Plane does. */
  if (plane && hadPlane) {
    const int first = rackFirstNumber(b, kRackPlane);
    for (const auto& n : next) {
      if (n.id.place != kRackPlane || n.id.number != first) continue;
      static_cast<Brain::PlaneShape&>(b.plane) = n.pa;
      static_cast<Brain::PlaneShape&>(b.planeB) = n.pb;
      b.handOwn[static_cast<std::size_t>(kHandPlane)] = n.own;
    }
  }
  const Brain::EchoState start {};
  for (int kind = kRackSpace; kind < kRackPlaces; kind++) {
    const int first = rackFirstNumber(b, kind);
    const Held* h = nullptr;
    for (const auto& n : next) if (n.id.place == kind && n.id.number == first) h = &n;
    echoCopyKind(b.echo, h ? h->a : start, kind);
    echoCopyKind(b.echoB, h ? h->b : start, kind);
    b.handOwn[static_cast<std::size_t>(rackSection(kind))] = h && h->own;
  }
  for (int k = 0; k < b.rackCount; k++) {
    const int s = b.rackSlot[static_cast<std::size_t>(k)];
    if (s < kRackPlaces) continue;
    const RackId& r = b.rack[static_cast<std::size_t>(k)];
    for (const auto& n : next) {
      if (n.id.place != r.place || n.id.number != r.number) continue;
      Brain::Extra& x = b.extras[static_cast<std::size_t>(s)];
      x.id = r; x.a = n.a; x.b = n.b; x.own = n.own; x.pa = n.pa; x.pb = n.pb;
      gen.clearExtra(s);
    }
  }
  b.planeB.own = !handLinked(b, kHandPlane);
  /* The matrix's destinations for the new rack, and its routes compiled now,
     with the edit, rather than at the next block's top: what they make -
     small strings, as a setup's load makes - is the edit's, and the blocks
     after make nothing (block_alloc_cpp's rackedit). */
  matrix.setRack(rackPlaced(b));
  matrix.compileNow();
  syncPlane(b, gen);
  syncEcho(b, gen);  // which hands the rack to both racks (rackSend)
  extrasSync(b, gen);
  syncPlanePanel(b, keys);
  syncEchoPanel(b, keys);
  extrasPanel(b, keys);
  b.panel.setText("rack", rackShown(b));
  return true;
}
/* A module's settings as its instance fields (R4), in the setup's units -
   the page's snapshot's, which restore reads back - A's, and B's own with
   ".b" while the upper hand has its own: what a copy holds when it is made,
   written into the setup the state is made from (Instrument::rackEditFrom). */
inline Json echoFields(int kind, const Brain::EchoState& e) {
  Json o = Json::object();
  const auto n = [&](const char* p, double v) { o.set(p, Json::number(v)); };
  const auto w = [&](const char* p, std::string_view v) { o.set(p, Json::string(v)); };
  const auto f = [&](const char* p, bool v) { o.set(p, Json::boolean(v)); };
  if (kind == kRackDelay) {
    n("mix", jsMathRound(e.mix * 100)); n("ms", e.ms); w("sync", e.sync); n("feedback", jsMathRound(e.feedback * 100));
    f("pingPong", e.pingPong); n("tone", jsMathRound(e.tone * 100)); n("lowCut", jsMathRound(e.lowCut * 100));
    n("width", jsMathRound(e.width * 100)); n("wow", jsMathRound(e.wow * 100)); w("fade", e.phosphor ? "phosphor" : "even");
    n("shift", jsMathRound(e.shiftHz * 10));
  } else if (kind == kRackChorus) {
    n("mix", jsMathRound(e.chorus * 100)); n("rate", jsMathRound(e.rate * 100)); n("depth", jsMathRound(e.depthMs * 10));
    n("time", jsMathRound(e.centreMs * 10)); n("feedback", jsMathRound(e.chorusFeedback * 100));
    w("mode", e.drift ? "drift" : "chorus"); n("copies", e.driftCopies); n("wander", jsMathRound(e.driftWander * 100));
    n("width", jsMathRound(e.driftWidth * 100));
  } else if (kind == kRackPhaser) {
    n("mix", jsMathRound(e.phaser * 100)); n("rate", jsMathRound(e.phRate * 100)); n("depth", jsMathRound(e.phDepth * 100));
    n("feedback", jsMathRound(e.phFeedback * 100));
  } else if (kind == kRackReverb) {
    n("mix", jsMathRound(e.rvMix * 100)); n("size", jsMathRound(e.rvSize * 100)); n("tone", jsMathRound(e.rvTone * 100));
    n("pre", e.rvPre); n("spread", jsMathRound(e.rvSpread * 100));
  } else if (kind == kRackEq) {
    n("low", jsMathRound(e.eqLow * 10)); n("lowFreq", e.eqLowPos); n("mid", jsMathRound(e.eqMid * 10)); n("midFreq", e.eqMidPos);
    n("midWidth", jsMathRound(e.eqWidth * 10)); n("high", jsMathRound(e.eqHigh * 10)); n("highFreq", e.eqHighPos);
    n("cutLowFreq", e.eqCutLowPos); n("cutLowQ", jsMathRound(e.eqCutLowQ * 100)); n("cutHighFreq", e.eqCutHighPos);
    n("cutHighQ", jsMathRound(e.eqCutHighQ * 100)); f("cutLowOn", e.eqCutLowOn); f("lowOn", e.eqLowOn); f("midOn", e.eqMidOn);
    f("highOn", e.eqHighOn); f("cutHighOn", e.eqCutHighOn); f("on", e.eqOn);
  } else if (kind == kRackSpace) {
    n("width", jsMathRound(e.spWidth * 100)); n("turn", e.spTurn); n("swing", jsMathRound(e.spSwing * 100)); w("sync", e.spSync);
    n("offset", jsMathRound(e.spOffset * 10)); f("full", e.spFull);
  } else if (kind == kRackRotary) {
    n("mix", jsMathRound(e.roMix * 100)); n("speed", jsMathRound(e.roSpeed * 100)); n("width", jsMathRound(e.roWidth * 100));
    f("brake", e.roBrake);
  }
  return o;
}
// A module's state, each hand's, and whether the upper hand has its own: the first-made's or a further one's.
inline bool rackModuleOwn(const Brain& b, const RackId& id) {
  const int k = rackIndex(b, id.place, id.number);
  if (k < 0) return false;
  const int s = b.rackSlot[static_cast<std::size_t>(k)];
  return s < kRackPlaces ? !handLinked(b, rackSection(id.place)) : b.extras[static_cast<std::size_t>(s)].own;
}
/* A Plane's shape as its instance fields (R5), the page's rackEchoFields for
   a Plane: the first's units, no matrix and no turn. */
inline Json planeFields(const Brain::PlaneShape& p) {
  Json o = Json::object();
  const auto n = [&](const char* k, double v) { o.set(k, Json::number(v)); };
  const auto w = [&](const char* k, std::u16string_view v) { o.set(k, Json::string(std::u16string(v))); };
  n("mirror", p.mirror); n("limit", p.limit); n("radius", jsMathRound(p.radius * 100)); n("twist", jsMathRound(p.twist * 100));
  n("snap", p.snap); w("mode", p.each != 0 ? u"each" : u"chord"); n("soft", jsMathRound(p.soft * 100));
  w("type", planeTypeName(p.type)); n("spinMix", jsMathRound(p.spinMix * 100)); w("spinIn", p.spinByNote != 0 ? u"note" : u"hz");
  n("spinRatio", jsMathRound(p.spinRatio * 100)); n("spinHz", jsMathRound(p.spinHz * 100)); n("spinHand", jsMathRound(p.spinHand * 100));
  n("spinLowKeep", jsMathRound(p.spinLowKeep)); n("orbitRing", jsMathRound(p.orbitRing * 100));
  n("orbitColour", jsMathRound(p.orbitColour * 100)); n("orbitMallet", jsMathRound(p.orbitMallet * 100));
  return o;
}
inline Json rackModuleFields(const Brain& b, const RackId& id) {
  Json out = Json::object();
  const int k = rackIndex(b, id.place, id.number);
  if (k < 0) return out;
  const int s = b.rackSlot[static_cast<std::size_t>(k)];
  if (id.place == kRackPlane) {
    const Brain::PlaneShape& pa = s < kRackPlaces ? static_cast<const Brain::PlaneShape&>(b.plane) : b.extras[static_cast<std::size_t>(s)].pa;
    const Brain::PlaneShape& pb = s < kRackPlaces ? static_cast<const Brain::PlaneShape&>(b.planeB) : b.extras[static_cast<std::size_t>(s)].pb;
    const std::u16string inst = rackIdText(id.place, id.number) + u".";
    for (const auto& [p, v] : planeFields(pa).o) out.set(inst + p, v);
    if (rackModuleOwn(b, id)) for (const auto& [p, v] : planeFields(pb).o) out.set(inst + p + u".b", v);
    return out;
  }
  const Brain::EchoState& a = s < kRackPlaces ? b.echo : b.extras[static_cast<std::size_t>(s)].a;
  const Brain::EchoState& bb = s < kRackPlaces ? b.echoB : b.extras[static_cast<std::size_t>(s)].b;
  const std::u16string inst = rackIdText(id.place, id.number) + u".";
  for (const auto& [p, v] : echoFields(id.place, a).o) out.set(inst + p, v);
  if (rackModuleOwn(b, id)) for (const auto& [p, v] : echoFields(id.place, bb).o) out.set(inst + p + u".b", v);
  return out;
}
/* A further module's link pressed (R4), as setLink does a section's: the hand
   on the face copied into the other, and linking drops the other hand's own
   depths on the module's routings. */
inline void extraSetLink(Brain& b, Generator& gen, const Keyboard& keys, Matrix* matrix, int slot, bool on) {
  Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
  if (x.id.place < 0 || x.own == !on) return;
  const int from = keys.editLayer();
  if (x.id.place == kRackPlane) (from == 0 ? x.pb : x.pa) = from == 0 ? x.pa : x.pb;
  else echoCopyKind(from == 0 ? x.b : x.a, from == 0 ? x.a : x.b, x.id.place);
  x.own = !on;
  if (matrix) {
    const std::string prefix = "fx." + rackInstText(x.id) + ".";
    if (on) {
      std::vector<Routing> next;
      for (Routing r : matrix->kept()) {
        if (r.destId.rfind(prefix, 0) == 0 && r.amountB) {
          const double depth = from == 1 ? *r.amountB : r.amount;
          r.amountB.reset();
          r.amount = depth;
          if (depth == 0) continue;
        }
        next.push_back(std::move(r));
      }
      matrix->keep(next, matrix->silent(), false);
    } else {
      matrix->touch();
    }
  }
  extrasSync(b, gen);
  extrasPanel(b, keys);
}

inline void syncQuantiser(const Brain& b, Generator& gen) {
  gen.set("qMask", b.quantise ? keyMask(b.keyRoot, b.keyScale) : 0);
  gen.set("qGlideMs", b.quantiseGlide);
}

// The two oscillators the clock can lock, each with the note value it is
// locked to. Whoever holds both the Brain and the oscillators says so once;
// restore says it again, which costs nothing.
inline void linkClock(Brain& b, std::vector<Lfo>& lfos) {
  b.clock.locks = { { &lfos[0], &b.lfo[0].sync }, { &lfos[1], &b.lfo[1].sync } };
  // The bar's one puts the score back to its first column; Stop lets its notes go.
  Brain* brain = &b;
  b.clock.onAnchor = [brain] { brain->score.last = -1; brain->score.steps = 0; };
  b.clock.onStop = [brain] { scoreStop(brain->score, brain->out); };
}
// MIDI's real-time bytes as the keyboard hands them on, to the clock, at the
// time of the event that carried them.
class ClockIn : public RealtimeIn {
 public:
  explicit ClockIn(Clock& clock) : clock_(clock) {}
  void at(double ms) { when_ = ms; }
  void realtime(int status) override { clock_.realtime(status, when_); }

 private:
  Clock& clock_;
  double when_ = 0;
};
// delayFollows: under a MIDI clock, a synced delay's time sent again only once
// the tempo has moved it more than kDelaySyncSlack from the time last sent -
// the clock's estimate moves with every tick's jitter, and each new time
// glided the read head, so the repeats were never still (the page says more).
// And not before the clock has a beat of ticks to take its mean over.
constexpr double kDelaySyncSlack = 0.02;      // DELAY_SYNC_SLACK
constexpr std::size_t kDelaySyncTicks = 25;   // DELAY_SYNC_TICKS, a beat's 24 gaps
inline bool delayFollows(const Clock& clock, double ms, const std::optional<double>& sent) {
  if (!sent) return true;
  if (clock.from != Clock::From::Midi) return ms != *sent;
  return clock.ticks.size() >= kDelaySyncTicks && std::fabs(ms - *sent) > *sent * kDelaySyncSlack;
}
// clockStep, whole: the clock's own step, then a delay in note values sent
// again when the tempo has moved it - and whether it was.
inline bool clockFrame(Brain& b, Generator& gen, double now) {
  b.clock.step(now);
  bool sent = false;
  if (!b.echo.sync.empty()) {
    const double ms = delayTimeMs(b);
    if (delayFollows(b.clock, ms, b.echo.sent)) { b.echo.sent = ms; gen.set("delayMs", ms); sent = true; }
  }
  // And layer B's own, while its delay is its own (G6).
  if (!handLinked(b, kHandDelay) && !b.echoB.sync.empty()) {
    const double ms = delayTimeMs(b, b.echoB);
    if (delayFollows(b.clock, ms, b.echoB.sent)) { b.echoB.sent = ms; gen.set("delayMs", ms, 1); sent = true; }
  }
  /* Space's swing in bars follows the tempo too (30 Nov), every frame: its
     phase runs on through a change of rate, so a jittering clock moves the
     swing's speed and never steps it, and nothing glides to need the slack. */
  if (!b.echo.spSync.empty()) gen.set("spaceSwingHz", spaceSwingHz(b, b.echo));
  if (!handLinked(b, kHandSpace) && !b.echoB.spSync.empty()) gen.set("spaceSwingHz", spaceSwingHz(b, b.echoB), 1);
  // And each further delay and Space in note values or bars (R4), each hand's as the first-made's.
  for (int s = kRackPlaces; s < kRackSlots; s++) {
    Brain::Extra& x = b.extras[static_cast<std::size_t>(s)];
    for (int layer = 0; layer < 2; layer++) {
      if (layer == 1 && !x.own) continue;
      Brain::EchoState& e = layer == 0 ? x.a : x.b;
      if (x.id.place == kRackDelay && !e.sync.empty()) {
        const double ms = delayTimeMs(b, e);
        if (delayFollows(b.clock, ms, e.sent)) {
          e.sent = ms;
          gen.setExtra(s, "delayMs", ms, layer);
          if (!x.own) gen.setExtra(s, "delayMs", ms, 1);
          sent = true;
        }
      }
      if (x.id.place == kRackSpace && !e.spSync.empty()) {
        gen.setExtra(s, "spaceSwingHz", spaceSwingHz(b, e), layer);
        if (!x.own) gen.setExtra(s, "spaceSwingHz", spaceSwingHz(b, e), 1);
      }
    }
  }
  return sent;
}
// setTempo, with the slider it writes.
inline void setTempo(Brain& b, double bpm, double at) {
  b.clock.setTempo(bpm, at);
  b.panel.setRangeNumber("tempo", b.clock.set);
}
// clockTap, with the slider a tap's tempo writes.
inline void tapTempo(Brain& b, double at) {
  b.clock.tap(at);
  b.panel.setRangeNumber("tempo", b.clock.set);
}

// cycleSend(true): every slot's tables, to the generator - the drawn cycle
// for both layers (layer B plays layer A's) and the bank for the wavetable.
inline void cycleSend(Brain& b, Generator& gen) {
  if (!b.cycleBank || b.cycleBuiltFrom != b.cycles) {
    auto bank = std::make_shared<std::vector<CycleTables>>();
    for (std::size_t k = 0; k < kCycleSlots; k++) {
      const bool same = b.cycleBank && b.cycleBuiltFrom[k] == b.cycles[k];
      if (same) { bank->push_back((*b.cycleBank)[k]); continue; }
      // Built ahead where it could be (CycleCache), and only then here.
      const auto ahead = CycleCache::shared().take(b.cycles[k]);
      bank->push_back(ahead ? *ahead : cycleTables(b.cycles[k]));
    }
    b.cycleBank = bank;
    b.cycleBuiltFrom = b.cycles;
  }
  gen.setCycle(std::shared_ptr<const CycleTables>(b.cycleBank, &(*b.cycleBank)[0]));
  gen.setWavetable(b.cycleBank);
}

// --- the handlers' part, in restore's order -------------------------------------------------

// --- the view ---------------------------------------------------------------------------

// setZoom: the step held to the slider's range, and the zoom it and what is
// pointed at it make, in quarter-steps of a doubling.
inline void setZoom(Brain& b, double step) {
  Brain::ViewState& w = b.view;
  w.zoomStep = jsMax(0, jsMin(24, step));
  w.screen.zoom = std::pow(2, (w.zoomStep + w.zoomMod) / 4);
}

// setTrigSource: held to the lanes there are.
inline void setTrigSource(Brain& b, double index) {
  b.view.trigSource = jsMax(0, jsMin(index, b.view.lanes - 1));
}

// fitChannels' hold on the trigger's lane and the pair: neither past the
// lanes there are, and the pair never one lane twice.
inline void fitView(Brain& b) {
  Brain::ViewState& w = b.view;
  const double n = w.lanes;
  if (w.trigSource >= n) w.trigSource = 0;
  w.xy = { jsMin(w.xy[0], n - 1), jsMin(w.xy[1], n - 1) };
  if (w.xy[0] == w.xy[1]) w.xy[1] = std::fmod(w.xy[0] + 1, std::fmax(2.0, n));
}

// relaneForLag: the pair and the trigger held to the lanes, and the lanes'
// rows built again from what they hold - each scale at the detent nearest its
// decibels (fsDetent), each offset in whole hundredths.
inline void relane(Brain& b) {
  fitView(b);
  const View& v = b.view.capture;
  for (std::size_t i = 0; i < 2 && i < v.channels.size(); i++) {
    std::size_t best = 0;
    for (std::size_t k = 1; k < 9; k++) {
      if (std::fabs(kFullScaleDb[k] - v.channels[i].fsDb) < std::fabs(kFullScaleDb[best] - v.channels[i].fsDb)) best = k;
    }
    const std::string lane = "ch" + std::to_string(i + 1);
    b.panel.setRange(lane + "Scale", toU16(jsNumberToString(static_cast<double>(best))));
    b.panel.setRange(lane + "Offset", toU16(jsNumberToString(jsMathRound(v.channels[i].offset * 100))));
  }
}

/* Number(x.toPrecision(4)), as the page rounds Persistence's slider to a
   fraction: four significant figures of the exact value, a tie going to the
   larger, read back as the nearest double. glibc's printf writes the exact
   decimal expansion of a double, so eighty digits of it decide the rounding;
   to_chars at a precision is the same expansion in any locale (chars.h). */
inline double jsToPrecision4(double x) {
  if (!std::isfinite(x) || x == 0) return x;
  char buf[128];
  writeDouble(buf, sizeof buf, std::fabs(x), std::chars_format::scientific, 80);
  const char* e = std::strchr(buf, 'e');
  int exponent = std::atoi(e + 1);
  long n = (buf[0] - '0') * 1000L + (buf[2] - '0') * 100L + (buf[3] - '0') * 10L + (buf[4] - '0');
  if (buf[5] >= '5') n++;
  if (n == 10000) { n = 1000; exponent++; }
  std::snprintf(buf, sizeof buf, "%lde%d", n, exponent - 3);
  const double v = readDouble(buf);
  return x < 0 ? -v : v;
}

/* Persistence as Scan's slider shows it (P7a): how long a stroke takes to
   fade to half at sixty frames a second, on a log scale from 20 ms to ten
   seconds, Off below and Infinite above. The page's memoryHalfLife,
   memoryOfSlider and memorySliderOf. */
constexpr double kMemoryLeast = 0.02, kMemoryMost = 10;
inline double memoryHalfLife(double p) { return -1 / (60 * std::log2(1 - p)); }
inline double memoryOfSlider(double m) {
  if (m <= 0) return 0;
  if (m >= 100) return -1;
  const double h = kMemoryLeast * std::pow(kMemoryMost / kMemoryLeast, (m - 1) / 98);
  return jsToPrecision4(1 - std::pow(2.0, -1 / (60 * h)));
}
inline double memorySliderOf(double p) {
  if (p == 0) return 0;
  if (p < 0) return 100;
  const double h = memoryHalfLife(jsMin(0.999, p));
  return jsMax(1, jsMin(99, jsMathRound(1 + 98 * std::log(h / kMemoryLeast) / std::log(kMemoryMost / kMemoryLeast))));
}

/* setPersistence: the screen's persistence, its menu and Scan's slider, one
   field. The menu shows one of its five when the value is one, and otherwise
   its sixth option, written as the value; the page's comment says why. */
inline void setPersistence(Brain& b, double p) {
  p = std::isfinite(p) ? p : 0;
  b.view.screen.persistence = p;
  /* Nothing made, since a host moves this on the audio thread (P8a). The
     value is written once, as the page would show it, into a buffer; an
     option is the value when it is that text, which is Number(option) ===
     p, since a double's shortest text is its own (and -0 writes "0", as
     0 === -0; the five are written as JS writes them). The sixth option
     takes the text into the room the panel keeps for it. */
  char written[kJsNumberRoom];
  const std::string_view text(written, jsNumberToChars(p, written));
  bool found = false;
  if (const SelectSpec* spec = selectSpec("persistence")) {
    std::string_view options = spec->options;
    while (!found) {
      const std::size_t cut = options.find('\x1f');
      // The sixth option is the one with no value until it is given one.
      if (!options.substr(0, cut).empty() && options.substr(0, cut) == text) found = true;
      if (cut == std::string_view::npos) break;
      options.remove_prefix(cut + 1);
    }
  }
  if (found) b.panel.setSelect("persistence", toU16(text));
  else b.panel.setCustomOption("persistence", text);
  // The knob shows the trace's only while the trace is shown (painting, step 2).
  if (b.draws != "paint") b.panel.setRangeNumber("scanMemory", memorySliderOf(p));
}

/* Painting's Persistence on Scan's knob (step 2): a half-life from a second
   to two minutes on a log scale, nought to a hundred, so 16 s, where it
   starts, sits at 58. The page's paintOfSlider and paintSliderOf. A value is
   kept to a tenth of a second, as the reading shows it. */
constexpr double kPaintLeast = 1, kPaintMost = 120, kPaintDefault = 16;
inline double paintOfSlider(double m) {
  const double x = jsMax(0, jsMin(100, std::isfinite(m) ? m : 0)) / 100;
  return jsMathRound(10 * kPaintLeast * std::pow(kPaintMost / kPaintLeast, x)) / 10;
}
inline double paintSliderOf(double h) {
  const double v = std::isfinite(h) && h > 0 ? h : kPaintDefault;
  return jsMax(0, jsMin(100, jsMathRound(100 * std::log(v / kPaintLeast) / std::log(kPaintMost / kPaintLeast))));
}
/* setPaintPersistence: the value, and the knob when Paint is shown. Held to
   the field's range, a second to two minutes. */
inline void setPaintPersistence(Brain& b, double h) {
  b.paintPersistence = std::isfinite(h) ? jsMax(kPaintLeast, jsMin(kPaintMost, h)) : kPaintDefault;
  if (b.draws == "paint") b.panel.setRangeNumber("scanMemory", paintSliderOf(b.paintPersistence));
}
/* setDraws: the trace or the painting, and the Persistence knob put where the
   one shown has it - the trace's persistence untouched either way. */
inline void setDraws(Brain& b, const std::string& mode) {
  b.draws = mode == "paint" ? "paint" : "trace";
  b.panel.setRangeNumber("scanMemory", b.draws == "paint" ? paintSliderOf(b.paintPersistence)
                                                          : memorySliderOf(b.view.screen.persistence));
}

// setDisplay: X-Y with no persistence is a thin scribble, so it is nudged once, on the way in.
inline void setDisplay(Brain& b, const std::string& mode) {
  Brain::ViewState& w = b.view;
  w.screen.display = mode;
  if (mode == "xy" && w.screen.persistence == 0) setPersistence(b, 0.12);
}

// The view as the capture and the walk read it: the page's numbers held to
// what they can index - a timebase off the table, or a lane that is not a
// whole number, is the default rather than a read past the end - and the
// pair and the analysis tap carried across.
inline const View& captureView(Brain& b) {
  Brain::ViewState& w = b.view;
  const auto index = [](double x, double top, int otherwise) {
    return std::isfinite(x) && x == std::floor(x) && x >= 0 && x <= top ? static_cast<int>(x) : otherwise;
  };
  w.capture.timebase = index(w.timebase, static_cast<double>(kTimebase.size() - 1), 4);
  w.capture.trigSource = index(w.trigSource, kMaxLanes - 1, 0);
  w.capture.rising = w.edge == "rising";
  w.capture.shaping = w.analyseAt == "post";
  w.capture.measurePost = w.measureAt == "post";
  w.screen.xyPair = { index(w.xy[0], kMaxLanes - 1, 0), index(w.xy[1], kMaxLanes - 1, 1) };
  return w.capture;
}

// The cycles drawn by hand, as a setup carries them: slot one ("cycle") and
// the rest ("cycles"), each its default when it says nothing. A setup's, and
// the instrument's `drawn` control, since a drawing is neither a slider nor
// a preset and reached the plugin by neither.
inline void restoreCycles(const Json* first, const Json* rest, Brain& brain, Generator& gen) {
  const auto one = decodeCycle(first);
  brain.cycles[0] = one ? *one : cycleDefault(0);
  decodeCycleSlots(rest, brain.cycles);
  cycleSend(brain, gen);
}

// The Expression menus' value for each place, as the page's menus hold them.
inline std::u16string expressName(Keyboard::Express e) {
  switch (e) {
    case Keyboard::Express::Vibrato: return u"vibrato";
    case Keyboard::Express::Picture: return u"picture";
    case Keyboard::Express::Scan: return u"scan";
    case Keyboard::Express::Off: return u"off";
  }
  return u"off";
}

/* A hand's rack state read from a setup by today's names (the first-made's,
   as faceSetupOf names them, and since R4 a further module's, read off its
   instance fields under the same names, extraFace): A's by the table's rules
   (`field`), and B's own where the setup gives one (`own`), each type's while
   it is the upper hand's own (`linked`, by type), else A's. */
template <class Field>
void echoReadA(Brain::EchoState& e, Field field) {
  const auto fieldNum = [&](std::string_view key) { return field(key).n; };
  const auto fieldStr = [&](std::string_view key) { return field(key).s; };
  const auto fieldFlag = [&](std::string_view key) { return field(key).b; };
  e.mix = fieldNum("delayMix") / 100;
  e.ms = jsMathRound(fieldNum("delayMs"));
  e.sync = utf16To8(fieldStr("delaySync"));
  e.feedback = fieldNum("delayFeedback") / 100;
  e.pingPong = fieldFlag("delayPingPong");
  e.tone = fieldNum("delayTone") / 100;
  e.lowCut = fieldNum("delayLowCut") / 100;
  e.width = fieldNum("delayWidth") / 100;
  e.wow = fieldNum("delayWow") / 100;
  e.chorus = fieldNum("chorusMix") / 100;
  e.rate = fieldNum("chorusRate") / 100;
  e.depthMs = fieldNum("chorusDepth") / 10;
  e.centreMs = fieldNum("chorusTime") / 10;
  e.chorusFeedback = fieldNum("chorusFeedback") / 100;
  // The modes (1 Dec): additive, so a code without them is Even, unshifted and the Chorus, as it played.
  e.phosphor = fieldStr("delayFade") == u"phosphor"; e.shiftHz = fieldNum("delayShift") / 10;
  e.drift = fieldStr("chorusMode") == u"drift"; e.driftCopies = fieldNum("driftCopies");
  e.driftWander = fieldNum("driftWander") / 100; e.driftWidth = fieldNum("driftWidth") / 100;
  e.phaser = fieldNum("phaserMix") / 100;
  e.phRate = fieldNum("phaserRate") / 100;
  e.phDepth = fieldNum("phaserDepth") / 100;
  e.phFeedback = fieldNum("phaserFeedback") / 100;
  e.rvMix = fieldNum("reverbMix") / 100;
  e.rvSize = fieldNum("reverbSize") / 100;
  e.rvTone = fieldNum("reverbTone") / 100;
  e.rvPre = fieldNum("reverbPre");
  e.rvSpread = fieldNum("reverbSpread") / 100;
  e.eqLow = fieldNum("eqLow") / 10; e.eqLowPos = fieldNum("eqLowFreq");
  e.eqMid = fieldNum("eqMid") / 10; e.eqMidPos = fieldNum("eqMidFreq"); e.eqWidth = fieldNum("eqMidWidth") / 10;
  e.eqHigh = fieldNum("eqHigh") / 10; e.eqHighPos = fieldNum("eqHighFreq");
  e.eqCutLowPos = fieldNum("eqCutLowFreq"); e.eqCutLowQ = fieldNum("eqCutLowQ") / 100;
  e.eqCutHighPos = fieldNum("eqCutHighFreq"); e.eqCutHighQ = fieldNum("eqCutHighQ") / 100;
  e.eqOn = fieldFlag("eqOn");
  e.eqLowOn = fieldFlag("eqLowOn"); e.eqMidOn = fieldFlag("eqMidOn"); e.eqHighOn = fieldFlag("eqHighOn");
  e.eqCutLowOn = fieldFlag("eqCutLowOn"); e.eqCutHighOn = fieldFlag("eqCutHighOn");
  // Space (30 Nov): additive, so a code without it is at rest, as it played.
  e.spWidth = fieldNum("spaceWidth") / 100; e.spTurn = fieldNum("spaceTurn"); e.spSwing = fieldNum("spaceSwing") / 100;
  e.spSync = utf16To8(fieldStr("spaceSync")); e.spOffset = fieldNum("spaceOffset") / 10; e.spFull = fieldFlag("spaceFull");
  // The Rotary (8 Dec): additive, a code without it holding no Rotary at all.
  e.roMix = fieldNum("rotaryMix") / 100; e.roSpeed = fieldNum("rotarySpeed") / 100; e.roWidth = fieldNum("rotaryWidth") / 100;
  e.roBrake = fieldFlag("rotaryBrake");
}
template <class Own, class Linked>
void echoReadB(Brain::EchoState& f, const Brain::EchoState& e, Own own, Linked linked) {
  // By A's rules, the twins in the table; a sync the menu has not got is
  // A's, as every other field of B's is (it was Free until 7 Nov).
  const auto slide = [&](std::string_view key, double scale, double a) { const auto v = own(key); return v ? v->n / scale : a; };
  // Each module B's own while its link says so (G6): until then all of them, with the plane.
  if (!linked(kRackDelay)) {
    f.mix = slide("bDelayMix", 100, e.mix);
    const auto ms = own("bDelayMs");
    f.ms = ms ? jsMathRound(ms->n) : e.ms;
    const auto sync = own("bDelaySync");
    f.sync = sync ? utf16To8(sync->s) : e.sync;
    f.feedback = slide("bDelayFeedback", 100, e.feedback);
    const auto ping = own("bDelayPingPong");
    f.pingPong = ping ? ping->b : e.pingPong;
    f.tone = slide("bDelayTone", 100, e.tone);
    f.lowCut = slide("bDelayLowCut", 100, e.lowCut);
    f.width = slide("bDelayWidth", 100, e.width);
    f.wow = slide("bDelayWow", 100, e.wow);
    const auto fade = own("bDelayFade");
    f.phosphor = fade ? fade->s == u"phosphor" : e.phosphor;
    f.shiftHz = slide("bDelayShift", 10, e.shiftHz);
  }
  if (!linked(kRackChorus)) {
    f.chorus = slide("bChorusMix", 100, e.chorus);
    f.rate = slide("bChorusRate", 100, e.rate);
    f.depthMs = slide("bChorusDepth", 10, e.depthMs);
    f.centreMs = slide("bChorusTime", 10, e.centreMs);
    f.chorusFeedback = slide("bChorusFeedback", 100, e.chorusFeedback);
    const auto mode = own("bChorusMode");
    f.drift = mode ? mode->s == u"drift" : e.drift;
    f.driftCopies = slide("bDriftCopies", 1, e.driftCopies);
    f.driftWander = slide("bDriftWander", 100, e.driftWander);
    f.driftWidth = slide("bDriftWidth", 100, e.driftWidth);
  }
  if (!linked(kRackPhaser)) {
    f.phaser = slide("bPhaserMix", 100, e.phaser);
    f.phRate = slide("bPhaserRate", 100, e.phRate);
    f.phDepth = slide("bPhaserDepth", 100, e.phDepth);
    f.phFeedback = slide("bPhaserFeedback", 100, e.phFeedback);
  }
  if (!linked(kRackReverb)) {
    f.rvMix = slide("bReverbMix", 100, e.rvMix);
    f.rvSize = slide("bReverbSize", 100, e.rvSize);
    f.rvTone = slide("bReverbTone", 100, e.rvTone);
    f.rvPre = slide("bReverbPre", 1, e.rvPre);
    f.rvSpread = slide("bReverbSpread", 100, e.rvSpread);
  }
  if (!linked(kRackEq)) {
    f.eqLow = slide("bEqLow", 10, e.eqLow);
    f.eqLowPos = slide("bEqLowFreq", 1, e.eqLowPos);
    f.eqMid = slide("bEqMid", 10, e.eqMid);
    f.eqMidPos = slide("bEqMidFreq", 1, e.eqMidPos);
    f.eqWidth = slide("bEqMidWidth", 10, e.eqWidth);
    f.eqHigh = slide("bEqHigh", 10, e.eqHigh);
    f.eqHighPos = slide("bEqHighFreq", 1, e.eqHighPos);
    f.eqCutLowPos = slide("bEqCutLowFreq", 1, e.eqCutLowPos);
    f.eqCutLowQ = slide("bEqCutLowQ", 100, e.eqCutLowQ);
    f.eqCutHighPos = slide("bEqCutHighFreq", 1, e.eqCutHighPos);
    f.eqCutHighQ = slide("bEqCutHighQ", 100, e.eqCutHighQ);
    const auto on = own("bEqOn");
    f.eqOn = on ? on->b : e.eqOn;
    // Each band's switch (23 Nov), the lower hand's where the upper has none of its own.
    const auto ownFlag = [&](const char* key, bool a) { const auto v = own(key); return v ? v->b : a; };
    f.eqLowOn = ownFlag("bEqLowOn", e.eqLowOn); f.eqMidOn = ownFlag("bEqMidOn", e.eqMidOn);
    f.eqHighOn = ownFlag("bEqHighOn", e.eqHighOn); f.eqCutLowOn = ownFlag("bEqCutLowOn", e.eqCutLowOn);
    f.eqCutHighOn = ownFlag("bEqCutHighOn", e.eqCutHighOn);
  }
  if (!linked(kRackSpace)) {
    f.spWidth = slide("bSpaceWidth", 100, e.spWidth);
    f.spTurn = slide("bSpaceTurn", 1, e.spTurn);
    f.spSwing = slide("bSpaceSwing", 100, e.spSwing);
    f.spOffset = slide("bSpaceOffset", 10, e.spOffset);
    const auto sync = own("bSpaceSync");
    f.spSync = sync ? utf16To8(sync->s) : e.spSync;
    const auto full = own("bSpaceFull");
    f.spFull = full ? full->b : e.spFull;
  }
  if (!linked(kRackRotary)) {
    f.roMix = slide("bRotaryMix", 100, e.roMix);
    f.roSpeed = slide("bRotarySpeed", 100, e.roSpeed);
    f.roWidth = slide("bRotaryWidth", 100, e.roWidth);
    const auto brake = own("bRotaryBrake");
    f.roBrake = brake ? brake->b : e.roBrake;
  }
}
/* A further module's instance fields under today's face names (R4): its
   "dl2.mix" as delayMix and "dl2.mix.b" as bDelayMix, by the face's map, so
   echoReadA and echoReadB read it as they read the first-made. */
inline Json extraFace(const Json& setup, const RackId& id) {
  Json out = Json::object();
  if (setup.type != Json::Type::Object) return out;
  const std::u16string inst = rackIdText(id.place, id.number);
  forFaceRenames([&](const RackRename& r) {
    if (std::string_view(r.code) != kRackCodes[id.place]) return;
    const std::u16string key = inst + u"." + toU16(r.param);
    if (*r.a) if (const Json* v = setup.get(key)) out.set(r.a, *v);
    if (const Json* v = setup.get(key + u".b")) out.set(r.b, *v);
  });
  return out;
}

inline void restoreSetup(const Json& partialIn, Brain& brain, Generator& gen, Keyboard& keys, Matrix& matrix,
                         std::vector<Lfo>& lfos) {
  /* The setup as today's face reads it (free-rack R1): each instance of the
     rack under its static module's name, its order as `fxOrder` too, and the
     routings and the morph's ends under today's names (setup.h's
     faceSetupOf), with the face's defaults; the rack that plays is read from
     the setup itself. The matrix is given the rack's instances first, so its
     routings land on them. */
  const Json partial = faceSetupOf(partialIn);
  const Json& defaults = faceDefaults();
  // The rack's modules laid out first, each with its slot (R4), so the matrix's routings land on them.
  rackLay(brain, rackEntries(partialIn.type == Json::Type::Object ? partialIn.get("rack") : nullptr));
  for (auto& x : brain.extras) x = Brain::Extra {};
  matrix.setRack(rackPlaced(brain));
  std::vector<Routing> routedAll;  // the setup's routings, each with its upper hand's own depth, read for the links
  const bool given = partial.type == Json::Type::Object;
  // s = Object.assign({}, DEFAULTS, partial): the setup's own field, else the default.
  const auto s = [&](std::string_view key) -> const Json* {
    if (given) if (const Json* v = partial.get(key)) return v;
    return defaults.get(key);
  };
  const auto num = [&](std::string_view key) { return jsToNumber(s(key)); };
  const auto str = [&](std::string_view key) -> std::u16string { const Json* v = s(key); return v ? jsToString(*v) : u"undefined"; };
  // The controls say layer A while a setup is being written into them, held
  // there until it is done, and then whatever the keyboard says.
  struct HeldOnA {
    Brain& b; const Generator& gen; const Keyboard& keys;
    ~HeldOnA() { b.panelHeldOnA = false; syncLayerPanel(b, gen, keys); }
  } held { brain, gen, keys };
  brain.panelHeldOnA = true;
  showLayerOnPanel(brain, gen, 0);
  /* The hands' links (G6), the page's linksOfSetup: a section is the upper
     hand's own where the setup has any of its B fields - a rack module's only
     while bPlane is on, as they always were - or a routing with its own depth
     on the upper hand on one of its destinations. First, since the rack's B
     fields are read by them below; settled at the end on the values loaded
     (linksSettle), linked wherever every B value is A's. */
  {
    const auto falsy = [](const Json* v) {
      return !v || v->type == Json::Type::Null || (v->type == Json::Type::Bool && !v->b)
          || (v->type == Json::Type::Number && (v->n == 0 || std::isnan(v->n))) || (v->type == Json::Type::String && v->s.empty());
    };
    std::vector<Routing>& routed = routedAll;
    const Json* mod = given ? partialIn.get("mod") : nullptr;
    if (!falsy(mod)) routed = Matrix::decode(utf16To8(jsToString(*mod)));
    const Json* modB = given ? partialIn.get("modB") : nullptr;
    if (!falsy(modB)) Matrix::applyB(routed, utf16To8(jsToString(*modB)));
    const Json* bPlane = given ? partial.get("bPlane") : nullptr;
    const bool rackOwn = bPlane && bPlane->type == Json::Type::Bool && bPlane->b;
    for (int sec = 0; sec < kHandSections; sec++) {
      const HandSectionSpec& spec = handSections()[static_cast<std::size_t>(sec)];
      bool own = false;
      if (given && (sec < kHandPlane || rackOwn))
        for (const auto key : spec.fields) if (partial.get(key)) own = true;
      for (const auto& r : routed) if (r.amountB && routingSection(brain, r.destId) == sec) own = true;
      brain.handOwn[static_cast<std::size_t>(sec)] = own;
    }
    brain.planeB.own = brain.handOwn[kHandPlane];
  }
  // Menus and ranges are the table's (field, below), not written here: they
  // were, beside the page's, until 7 Nov (schema.h has why).
  Controls& panel = brain.panel;
  const auto setA = [&](std::string_view field, double v) { gen.set(field, v, 0); };
  // A field by its rule in the table (setupField), and as text for a control.
  const auto field = [&](std::string_view key) { return setupField(s(key), key); };
  const auto fieldNum = [&](std::string_view key) { return field(key).n; };
  const auto fieldText = [&](std::string_view key) { return toU16(jsNumberToString(field(key).n)); };
  const auto fieldStr = [&](std::string_view key) { return field(key).s; };
  const auto fieldFlag = [&](std::string_view key) { return field(key).b; };
  // Layer B's own (setupOwn): only what the setup itself says.
  const auto own = [&](std::string_view key) { return setupOwn(given ? partial.get(key) : nullptr, key); };

  // The panel's own values first, each as its control takes it.
  panel.setSelect("shape", str("shape"));
  {
    const std::u16string bars = str("bars");
    const auto levels = parseRegistrationText(bars);
    const std::u16string use = levels ? bars : jsToString(*defaults.get("bars"));
    const auto set = *parseRegistrationText(use);
    for (int k = 0; k < 9; k++) panel.setRange("bar" + std::to_string(k), toU16(jsNumberToString(set[static_cast<std::size_t>(k)])));
  }
  panel.setRange("morph", std::isfinite(num("morph")) ? str("morph") : u"150");
  panel.setRange("width", fieldText("width"));
  panel.setRange("table", fieldText("table"));
  panel.setRange("freq", str("freq"));
  panel.setRange("amp", str("amp"));
  panel.setSelect("interval", str("interval"));
  panel.setRange("phase", str("phase"));
  panel.setSelect("inputMode", fieldText("inputMode"));
  panel.setRange("inputDepth", str("inputDepth"));
  restoreCycles(s("cycle"), s("cycles"), brain, gen);
  {
    const double mode = panel.selectNumber("inputMode");
    brain.inputMode = mode == 0 || std::isnan(mode) ? 0 : mode;
    setA("inputMode", brain.inputMode);
  }
  panel.setRange("envAttack", str("atk"));
  panel.setRange("envDecay", str("dec"));
  panel.setRange("envSustain", str("sus"));
  panel.setRange("envRelease", str("rel"));
  panel.setRange("glide", str("glide"));
  // The drawn envelopes (18 Nov): the delay and hold by their rule, and the shapes as text, anything else none.
  panel.setRange("envDelay", fieldText("envDelay"));
  panel.setRange("envHold", fieldText("envHold"));
  const auto textOf = [&](std::string_view key) {
    const Json* v = s(key);
    return v && v->type == Json::Type::String ? v->s : std::u16string();
  };
  panel.setText("envShape", textOf("envShape"));
  panel.setText("vcfShape", textOf("vcfShape"));
  panel.setText("menvShape", textOf("menvShape"));

  // The sliders' handlers, as `restore` fires them.
  setA("freq", panel.range("freq"));
  setA("amp", panel.range("amp") / 100);
  setA("phase", panel.range("phase") * kPi / 180);
  setA("inputDepth", panel.range("inputDepth") / 100);
  setA("attackMs", panel.range("envAttack"));
  setA("decayMs", panel.range("envDecay"));
  setA("sustain", panel.range("envSustain") / 100);
  setA("releaseMs", panel.range("envRelease"));
  setA("envDelayMs", panel.range("envDelay"));
  setA("envHoldMs", panel.range("envHold"));
  gen.set("envShape", std::string_view(panel.text("envShape")), 0);
  setA("glideMs", panel.range("glide"));
  setA("morph", panel.range("morph") / 100);
  setA("width", panel.range("width") / 100);
  setA("table", panel.range("table") / 100);
  gen.set("shape", panel.select("shape"), 0);
  {
    std::vector<double> bars;
    for (int k = 0; k < 9; k++) bars.push_back(std::fmin(8.0, panel.range("bar" + std::to_string(k))));
    gen.setBars(bars, 0);
  }

  // The voice's oscillator, shaping and filter: sliders held to their range,
  // menus to their options, then each through its law.
  // OSC_RANGES and OSC_MENUS: the voice's fields the table gives a range, or
  // its control's own options.
  for (const auto& [key, row] : setupFields().o) {
    const std::string id = utf16To8(key);
    if (id.rfind("osc", 0) != 0 && id.rfind("shp", 0) != 0 && id.rfind("vcf", 0) != 0) continue;
    if (row.a.size() < 2) continue;
    const std::u16string& kind = row.a[1].a[0].s;
    if (kind == u"within") panel.setRange(id, fieldText(id));
    else if (kind == u"options") {
      const std::u16string want = str(id);
      const SelectSpec* spec = selectSpec(id);
      panel.setSelect(id, selectHas(*spec, utf16To8(want)) ? want : jsToString(*defaults.get(id)));
    }
  }
  panel.setSelect("shpOS", fieldText("shpOS"));
  setA("shapeOS", panel.selectNumber("shpOS"));
  applyVoiceLaws(gen, panel, 0);

  setA("interval", panel.selectNumber("interval"));

  // A reswing - the pair's phases from nought - and the tuning, as the page
  // passes them. The kind went before the reswing until G2; there is one.
  gen.reswing();
  {
    const Json* j = s("just");
    const bool truthy = j && !(j->type == Json::Type::Null || (j->type == Json::Type::Bool && !j->b)
                               || (j->type == Json::Type::Number && (j->n == 0 || std::isnan(j->n)))
                               || (j->type == Json::Type::String && j->s.empty()));
    setA("just", truthy ? 1 : 0);
  }
  // The quarter turn (P8g) is always on since 16 Nov: an old code's `polyRound`, either way, is read by nothing.
  /* What the Width applies to, and the sound's own Width (16 Nov), additive:
     a code from before them hears its Width on what is heard alone, and keeps
     a hundred for the sound's, which nothing reads until the switch is on. */
  setA("widthDrawn", fieldFlag("widthDrawn") ? 1 : 0);
  panel.setRange("soundWidth", fieldText("soundWidth"));
  setA("drawnWidth", std::fmax(0.0, std::fmin(1.0, panel.range("soundWidth") / 100)));
  {
    // Expression (6 Nov), as the page's restore reads it: a range on the menu's list, or two.
    const double range = fieldNum("bendRange");
    const auto wheel = Keyboard::expressNamed(fieldStr("wheelTo"), Keyboard::Express::Vibrato);
    const auto press = Keyboard::expressNamed(fieldStr("pressureTo"), Keyboard::Express::Off);
    keys.setExpression(range, wheel, press);
    brain.panel.setSelect("midiBendRange", toU16(jsNumberToString(range)));
    brain.panel.setSelect("midiWheelTo", expressName(wheel));
    brain.panel.setSelect("midiPressureTo", expressName(press));
    setA("pitchBend", keys.bend() * range);
    if (wheel != Keyboard::Express::Vibrato && press != Keyboard::Express::Vibrato) setA("vibrato", 0);
  }

  // The keyboard.
  Keyboard::Settings k = keys.settings();
  {
    const std::u16string mode = fieldStr("midiMode");
    k.mode = mode == u"mono" ? NoteMode::Mono : mode == u"poly" ? NoteMode::Poly : NoteMode::Dyad;
  }
  const auto rule = [&](std::string_view key) {
    const std::u16string which = fieldStr(key);
    if (which == u"lowest") return DrawWhich::Lowest;
    if (which == u"highest") return DrawWhich::Highest;
    if (which == u"recent") return DrawWhich::Recent;
    return DrawWhich::Outer;
  };
  const auto count = [&](std::string_view key) {
    const double v = num(key);
    return std::fmax(2, std::fmin(kPolyVoices, v == 0 || std::isnan(v) ? 2 : v));
  };
  k.draws[0] = { count("midiDrawCount"), rule("midiDrawWhich") };
  k.draws[1] = { count("midiDrawCountB"), rule("midiDrawWhichB") };
  {
    const std::u16string layers = fieldStr("layers");
    k.layers = layers == u"split" ? LayerMode::Split : layers == u"layer" ? LayerMode::Layer : LayerMode::Off;
  }
  {
    const Json* at = s("splitAt");
    k.point = at && at->type == Json::Type::Number && std::isfinite(at->n) && at->n == std::floor(at->n)
            ? static_cast<int>(std::fmax(0, std::fmin(127, at->n))) : 60;
  }
  k.against = fieldStr("layerPair") == u"against";
  /* The split by notes (16 Nov). Three fields beside splitAt rather than a new
     meaning for it, with defaults that are the key split, so a code from
     before them is the split it always was and no decode pass is needed. */
  k.by = fieldStr("splitBy") == u"notes" ? SplitBy::Notes : SplitBy::Key;
  k.countUpper = fieldStr("splitEnd") == u"upper";
  {
    const double n = fieldNum("splitCount");
    k.count = std::isfinite(n) ? static_cast<int>(std::fmax(1, std::fmin(kSplitCountMost, std::trunc(n)))) : 1;
  }
  // The Chord window (16 Nov), additive as the three before it: a code without it waits the default ten.
  k.window = chordWindowOf(fieldNum("splitWindow"));
  // Whose sound each layer's picture moves: a value the menu has not got is the layer's own.
  for (int l = 0; l < 2; l++) {
    const Json* v = s(l == 0 ? "pictureMovesA" : "pictureMovesB");
    const std::string own = l == 0 ? "A" : "B";
    brain.pictureMoves[static_cast<std::size_t>(l)] = pictureMovesOf(v && v->type == Json::Type::String ? utf16To8(v->s) : own, own);
    panel.setSelect(l == 0 ? "pictureMovesA" : "pictureMovesB", toU16(brain.pictureMoves[static_cast<std::size_t>(l)]));
  }

  // Layer B: its own field where the setup gives one, else layer A's.
  applyLayerB(partial, s, gen, panel);
  /* A section the hands share is one value (G6): B as A, as A's controls now
     hold it, whatever the generator held before - the page's restore does
     the same after its B loop. */
  for (const int sec : { kHandGen, kHandAmpEnv, kHandVcf, kHandOsc, kHandShp, kHandPicture })
    if (handLinked(brain, sec)) copyHand(brain, gen, sec, 0, 1);

  k.polyJust = fieldFlag("midiPolyJust");
  // Math.min and Math.max carry a NaN through, where fmin and fmax drop it.
  brain.photo.u = jsMax(0, jsMin(1, num("photoU")));
  brain.photo.v = jsMax(0, jsMin(1, num("photoV")));
  if (!std::isfinite(brain.photo.u)) brain.photo.u = 0.75;
  if (!std::isfinite(brain.photo.v)) brain.photo.v = 0.5;
  brain.photo.on = fieldFlag("photoOn");
  // The picture stage's amount, only when the setup names it: it is the
  // player's, and a preset that does not say leaves it where the hand left
  // it (the page's restoreInto). Held as the slider holds it, and the
  // default rather than the range's middle for a value that is not a number.
  if (const Json* named = partial.type == Json::Type::Object ? partial.get("pictureAmount") : nullptr) {
    const double want = jsToNumber(named);
    panel.setRangeNumber("pictureAmount", std::isfinite(want) ? want : rangeSpec("pictureAmount")->value);
    brain.pictureHands[0].amount = panel.range("pictureAmount");
  }
  /* The upper hand's (G6): its own where the Picture is its own and the
     setup gives one, by its rule and held as the slider holds it; else the
     lower hand's as it now stands. The sliders show their hand once the
     restore is done (syncLayerPanel). */
  {
    const auto amountB = handLinked(brain, kHandPicture) ? std::nullopt : own("bPictureAmount");
    brain.pictureHands[1].amount = amountB ? rangeSanitiseNumber(*rangeSpec("pictureAmount"), amountB->n) : brain.pictureHands[0].amount;
  }
  k.hold = fieldFlag("midiHold");
  k.retrig = fieldFlag("midiRetrig");
  k.truth = fieldFlag("midiTruth");
  k.follow = fieldFlag("midiFollow");
  keys.setSettings(k);
  keys.panel() = { panel.range("freq"), static_cast<int>(panel.selectNumber("interval")) };
  keys.apply();

  // The LFOs, the key, the quantiser and the tempo.
  for (int i = 0; i < 2; i++) {
    const std::string key = "l" + std::to_string(i);
    Brain::LfoSetting& l = brain.lfo[static_cast<std::size_t>(i)];
    const Json* shape = s(key + "s");
    l.shape = shape ? *shape : Json();
    /* A rate that does not read as a finite number - text, an object, an
       infinity - reads as the field's default (2 Dec), as a shape that is
       not one reads as a sine: no face or codec ever wrote one, and a NaN
       rate made every LFO sample NaN, which crashed the host on the
       frequency and pushed a clamped destination to its end. */
    const double rate = jsToNumber(s(key + "r"));
    l.free = (std::isfinite(rate) ? rate : setupDefaults().get(key + "r")->n) / 100;
    const std::u16string sync = str(key + "y");
    l.sync = syncBeats(utf16To8(sync)) > 0 ? utf16To8(sync) : "";
    Lfo& lfo = lfos[static_cast<std::size_t>(i)];
    /* The drawn shape, its Phase and when it starts again (19 Nov,
       lfo-drawn.md): additive fields, so an old setup has their defaults and
       plays as it did. The text first and the shape after it, so a drawn
       shape starts from its drawn levels rather than being adopted from
       whatever played before. */
    lfo.wantsDrawn = lfo.drawn = lfo.random = false;
    const Json* drawnText = s(key + "m");
    lfo.setDrawn(drawnText && drawnText->type == Json::Type::String ? std::string_view(utf16To8(drawnText->s)) : std::string_view());
    const double deg = jsToNumber(s(key + "p"));
    lfo.setPhase0(std::isfinite(deg) ? std::fmod(std::fmod(deg, 360) + 360, 360) / 360 : 0);
    const std::string starts = utf16To8(str(key + "t"));
    lfo.starts = starts == "n" ? 'n' : starts == "p" ? 'p' : 0;
    lfo.setShape(shape && shape->type == Json::Type::String ? utf16To8(shape->s) : "sine");
    lfo.rate = l.free;
    lfo.depth = jsToNumber(s(key + "a")) / 100;
  }
  {
    const Json* root = s("keyRoot");
    brain.keyRoot = root && root->type == Json::Type::Number && std::isfinite(root->n) && root->n == std::floor(root->n)
                  ? std::fmod(std::fmod(root->n, 12) + 12, 12) : 0;
    brain.keyScale = utf16To8(fieldStr("keyScale"));
    brain.quantise = fieldFlag("quant");
    const double glide = num("qGlide");
    brain.quantiseGlide = std::fmax(0, std::fmin(300, glide == 0 || std::isnan(glide) ? 0 : glide));
    const double bpm = num("bpm");
    linkClock(brain, lfos);
    setTempo(brain, bpm == 0 || std::isnan(bpm) ? 120 : bpm, brain.clock.now());
    clockFrame(brain, gen, brain.clock.now());
  }
  setA("qMask", brain.quantise ? keyMask(brain.keyRoot, brain.keyScale) : 0);
  setA("qGlideMs", brain.quantiseGlide);
  panel.setRange("quantiseGlide", toU16(jsNumberToString(brain.quantiseGlide)));  // syncKeyPanel

  // The Envelope's own (8 Nov): its switch and its four sliders, and A's tone
  // given what the sliders hold, as the page's restore and syncMenv do.
  setA("menvOwn", fieldFlag("menvOwn") ? 1 : 0);
  setA("menvEvery", fieldFlag("menvEvery") ? 1 : 0);
  for (const auto& [id, field, scale] : { std::tuple<const char*, const char*, double>{ "menvAtk", "menvAttackMs", 1 },
                                          { "menvDec", "menvDecayMs", 1 }, { "menvSus", "menvSustain", 100 },
                                          { "menvRel", "menvReleaseMs", 1 }, { "menvDelay", "menvDelayMs", 1 },
                                          { "menvHold", "menvHoldMs", 1 } }) {
    panel.setRangeNumber(id, fieldNum(id));
    setA(field, panel.range(id) / scale);
  }
  gen.set("menvShape", std::string_view(panel.text("menvShape")), 0);

  // The score and the arpeggiator: kept for their pieces.
  brain.score.on = fieldFlag("scoreOn");
  brain.score.step = utf16To8(fieldStr("scoreStep"));
  brain.score.voices = jsMathRound(fieldNum("scoreVoices"));
  brain.score.low = fieldNum("scoreLow");
  brain.score.octaves = jsMathRound(fieldNum("scoreOctaves"));
  if (!brain.score.on) scoreStop(brain.score, brain.out);
  {
    brain.arp.mode = utf16To8(fieldStr("arpMode"));
    brain.arp.rate = utf16To8(fieldStr("arpRate"));
    brain.arp.octaves = jsNumberToString(jsMathRound(fieldNum("arpOctaves")));
  }
  keys.setArp(brain.arp.mode, brain.arp.rate, jsStringToNumber(toU16(brain.arp.octaves)));  // arpSet

  // The morph's ends (the macros beside them went in P8d).
  {
    brain.morphA = decodeMorphEnd(s("morphA"), morphHome);
    const auto refB = [&](const std::string& id) {
      if (brain.morphA) for (const auto& [mid, v] : *brain.morphA) if (mid == id) return v;
      return morphHome(id);
    };
    brain.morphB = decodeMorphEnd(s("morphB"), refB);
    brain.morphShapesA = decodeMorphShapes(s("morphA"), Brain::MorphShapes {});
    brain.morphShapesB = decodeMorphShapes(s("morphB"), brain.morphShapesA);
    brain.morphPos = fieldNum("morphPos") / 100;
    panel.setRange("morphPos", toU16(jsNumberToString(jsMathRound(brain.morphPos * 100))));
    brain.morphApplied.reset();
  }

  // The plane and the echo.
  {
    Brain::PlaneState& p = brain.plane;
    p.mirror = fieldNum("planeMirror");
    p.limit = fieldNum("planeLimit");
    p.radius = fieldNum("planeRadius") / 100;
    p.os = fieldNum("planeOS");
    p.twist = fieldNum("planeTwist") / 100;
    p.snap = fieldNum("planeSnap");
    p.scaleX = fieldNum("planeScaleX") / 100;
    p.scaleY = fieldNum("planeScaleY") / 100;
    p.shear = fieldNum("planeShear") / 100;
    // Each note and Soft (30 Nov): additive, so a code without them is Chord at Soft nought, as it played.
    p.each = fieldStr("planeMode") == u"each" ? 1 : 0;
    p.soft = fieldNum("planeSoft") / 100;
    // The type and Spin's (1 Dec): additive beside version 16's pass, which names an older bend's type.
    p.type = planeTypeOf(fieldStr("planeType"));
    p.spinMix = fieldNum("spinMix") / 100;
    p.spinByNote = fieldStr("spinIn") == u"hz" ? 0 : 1;
    p.spinRatio = fieldNum("spinRatio") / 100;
    p.spinHz = fieldNum("spinHz") / 100;
    p.spinHand = fieldNum("spinHand") / 100;
    p.spinLowKeep = fieldNum("spinLowKeep");
    /* Orbit's two knobs (1 Dec): additive, and they replace the six it had
       for the morning it was on testing - a code with those has them dropped
       as unknown fields, and Orbit at a Ring of nought, off (web/README.md). */
    p.orbitRing = fieldNum("orbitRing") / 100;
    p.orbitColour = fieldNum("orbitColour") / 100;
    p.orbitMallet = fieldNum("orbitMallet") / 100;  // additive (2 Dec): a code without it is at nought, today's Orbit
    /* Layer B's own plane: not in the defaults, so a field the setup lacks
       is A's; with it off, B follows A. */
    Brain::PlaneBState& q = brain.planeB;
    planeBFollow(brain);
    q.turn = 0;
    // B's own while the Plane is the upper hand's own (G6; until then while bPlane said so).
    if (q.own) {
      // B's own where it has a usable one, by A's rule, else A's as it stands.
      const auto menu = [&](std::string_view key, double a) { const auto v = own(key); return v ? v->n : a; };
      const auto slide = [&](std::string_view key, double a) { const auto v = own(key); return v ? v->n / 100 : a; };
      q.mirror = menu("bMirror", p.mirror);
      q.limit = menu("bLimit", p.limit);
      q.radius = slide("bRadius", p.radius);
      q.twist = slide("bTwist", p.twist);
      q.snap = menu("bSnap", p.snap);
      q.scaleX = slide("bScaleX", p.scaleX);
      q.scaleY = slide("bScaleY", p.scaleY);
      q.shear = slide("bShear", p.shear);
      q.turn = slide("bTurn", 0);
      if (const auto m = own("bPlaneMode")) q.each = m->s == u"each" ? 1 : 0;
      q.soft = slide("bPlaneSoft", p.soft);
      if (const auto t = own("bPlaneType")) q.type = planeTypeOf(t->s);
      q.spinMix = slide("bSpinMix", p.spinMix);
      if (const auto m = own("bSpinIn")) q.spinByNote = m->s == u"hz" ? 0 : 1;
      q.spinRatio = slide("bSpinRatio", p.spinRatio);
      q.spinHz = slide("bSpinHz", p.spinHz);
      q.spinHand = slide("bSpinHand", p.spinHand);
      q.spinLowKeep = menu("bSpinLowKeep", p.spinLowKeep);
      q.orbitRing = slide("bOrbitRing", p.orbitRing);
      q.orbitColour = slide("bOrbitColour", p.orbitColour);
      q.orbitMallet = slide("bOrbitMallet", p.orbitMallet);
    }
    setA("planeMirror", p.mirror); setA("planeLimit", p.limit); setA("planeRadius", p.radius); setA("planeOS", p.os);
    setA("planeTwist", p.twist * kTwoPi); setA("planeSnap", p.snap);
    setA("planeScaleX", p.scaleX); setA("planeScaleY", p.scaleY); setA("planeShear", p.shear);
    setA("planeEach", p.each); setA("planeSoft", p.soft);
    setA("planeType", p.type); setA("spinByNote", p.spinByNote); setA("spinRatio", p.spinRatio); setA("spinHz", p.spinHz);
    setA("spinHand", p.spinHand); setA("spinMix", p.spinMix); setA("spinLowKeep", p.spinLowKeep);
    setA("orbitRing", p.orbitRing); setA("orbitColour", p.orbitColour); setA("orbitMallet", p.orbitMallet);
    syncPlaneB(brain, gen);
    syncPlanePanel(brain, keys);
  }
  {
    Brain::EchoState& e = brain.echo;
    echoReadA(e, field);
    setA("delayMix", e.mix);
    setA("delayMs", delayTimeMs(brain));
    setA("delayFeedback", e.feedback);
    setA("delayPingPong", e.pingPong ? 1 : 0);
    setA("delayTone", e.tone); setA("delayLowCut", e.lowCut); setA("delayWidth", e.width); setA("delayWow", e.wow);
    setA("chorusMix", e.chorus); setA("chorusRate", e.rate); setA("chorusDepthMs", e.depthMs);
    setA("chorusMs", e.centreMs); setA("chorusFeedback", e.chorusFeedback);
    modesSend(gen, e, 0);
    setA("phaserMix", e.phaser); setA("phaserRate", e.phRate); setA("phaserDepth", e.phDepth);
    setA("phaserFeedback", e.phFeedback);
    setA("reverbMix", e.rvMix); setA("reverbSize", e.rvSize); setA("reverbTone", e.rvTone);
    setA("reverbPreMs", e.rvPre); setA("reverbSpread", e.rvSpread);
    eqSend(gen, e, 0);
    spaceSend(brain, gen, e, 0);
    rotarySend(gen, e, 0);
    /* Layer B's own echo and chorus, with its plane (bPlane): a field the
       setup lacks is A's, as B's plane's are. */
    echoBFollow(brain);
    {
      Brain::EchoState& f = brain.echoB;
      echoReadB(f, e, own, [&](int kind) { return handLinked(brain, rackSection(kind)); });
    }
    syncEchoB(brain, gen);
    syncEchoPanel(brain, keys);
    /* The further modules (R4), each read off its instance fields as the
       first-made is off today's names (extraFace), B's its own where the
       setup gives any of its B fields with bPlane on, as a type's module's
       are, or a routing on it has its own depth on the upper hand; settled
       with the rest at the end (linksSettle). */
    {
      const Json* bPlane = given ? partial.get("bPlane") : nullptr;
      const bool rackOwnB = bPlane && bPlane->type == Json::Type::Bool && bPlane->b;
      for (int k = 0; k < brain.rackCount; k++) {
        const int slot = brain.rackSlot[static_cast<std::size_t>(k)];
        if (slot < kRackPlaces) continue;
        Brain::Extra& x = brain.extras[static_cast<std::size_t>(slot)];
        x = Brain::Extra {};
        x.id = brain.rack[static_cast<std::size_t>(k)];
        const Json face = extraFace(partialIn, x.id);
        const auto fieldX = [&](std::string_view key) { const Json* v = face.get(key); return setupField(v ? v : defaults.get(key), key); };
        /* A further Plane (R5), as the first is read above: its shape off its
           fields by the first's names, B's own where it gives any of its B
           fields with bPlane on or a routing on it has its own upper depth. */
        if (x.id.place == kRackPlane) {
          Brain::PlaneShape& p = x.pa;
          p.mirror = fieldX("planeMirror").n; p.limit = fieldX("planeLimit").n; p.radius = fieldX("planeRadius").n / 100;
          p.twist = fieldX("planeTwist").n / 100; p.snap = fieldX("planeSnap").n;
          p.each = fieldX("planeMode").s == u"each" ? 1 : 0; p.soft = fieldX("planeSoft").n / 100;
          p.type = planeTypeOf(fieldX("planeType").s); p.spinMix = fieldX("spinMix").n / 100;
          p.spinByNote = fieldX("spinIn").s == u"hz" ? 0 : 1; p.spinRatio = fieldX("spinRatio").n / 100;
          p.spinHz = fieldX("spinHz").n / 100; p.spinHand = fieldX("spinHand").n / 100; p.spinLowKeep = fieldX("spinLowKeep").n;
          p.orbitRing = fieldX("orbitRing").n / 100; p.orbitColour = fieldX("orbitColour").n / 100;
          p.orbitMallet = fieldX("orbitMallet").n / 100;
          x.pb = x.pa;
          bool ownB = false;
          if (rackOwnB)
            forFaceRenames([&](const RackRename& r) { if (std::string_view(r.code) == "pl" && face.get(r.b)) ownB = true; });
          const std::string prefix = "fx." + rackInstText(x.id) + ".";
          for (const auto& r : routedAll) if (r.amountB && r.destId.rfind(prefix, 0) == 0) ownB = true;
          x.own = ownB;
          if (ownB) {
            Brain::PlaneShape& q = x.pb;
            const auto own = [&](std::string_view key) { return setupOwn(face.get(key), key); };
            const auto menu = [&](std::string_view key, double a) { const auto v = own(key); return v ? v->n : a; };
            const auto slide = [&](std::string_view key, double a) { const auto v = own(key); return v ? v->n / 100 : a; };
            q.mirror = menu("bMirror", p.mirror); q.limit = menu("bLimit", p.limit); q.radius = slide("bRadius", p.radius);
            q.twist = slide("bTwist", p.twist); q.snap = menu("bSnap", p.snap);
            if (const auto m = own("bPlaneMode")) q.each = m->s == u"each" ? 1 : 0;
            q.soft = slide("bPlaneSoft", p.soft);
            if (const auto t = own("bPlaneType")) q.type = planeTypeOf(t->s);
            q.spinMix = slide("bSpinMix", p.spinMix);
            if (const auto m = own("bSpinIn")) q.spinByNote = m->s == u"hz" ? 0 : 1;
            q.spinRatio = slide("bSpinRatio", p.spinRatio); q.spinHz = slide("bSpinHz", p.spinHz);
            q.spinHand = slide("bSpinHand", p.spinHand); q.spinLowKeep = menu("bSpinLowKeep", p.spinLowKeep);
            q.orbitRing = slide("bOrbitRing", p.orbitRing); q.orbitColour = slide("bOrbitColour", p.orbitColour);
            q.orbitMallet = slide("bOrbitMallet", p.orbitMallet);
          }
          continue;
        }
        echoReadA(x.a, fieldX);
        x.b = x.a;
        bool ownB = false;
        if (rackOwnB)
          forFaceRenames([&](const RackRename& r) { if (std::string_view(r.code) == kRackCodes[x.id.place] && face.get(r.b)) ownB = true; });
        const std::string prefix = "fx." + rackInstText(x.id) + ".";
        for (const auto& r : routedAll) if (r.amountB && r.destId.rfind(prefix, 0) == 0) ownB = true;
        x.own = ownB;
        const auto ownX = [&](std::string_view key) { return setupOwn(face.get(key), key); };
        echoReadB(x.b, x.a, ownX, [&](int kind) { return kind != x.id.place || !x.own; });
      }
    }
    extrasSync(brain, gen);
    extrasPanel(brain, keys);
    // The rack (R1) that plays, after the echoes so both layers are told, and (R3) the face's text box of it.
    panel.setText("rack", rackShown(brain));
    rackSend(brain, gen);
  }

  // The routings: the setup's list, or the old enum when it has none.
  {
    const Json* mod = given ? partialIn.get("mod") : nullptr;
    std::vector<Routing> list;
    if (mod) {
      const bool falsy = mod->type == Json::Type::Null || (mod->type == Json::Type::Bool && !mod->b)
                      || (mod->type == Json::Type::Number && (mod->n == 0 || std::isnan(mod->n)))
                      || (mod->type == Json::Type::String && mod->s.empty());
      if (!falsy) list = Matrix::decode(utf16To8(jsToString(*mod)));
      // And each routing's own depth on the upper hand (G6), as the page's applyRoutingsB.
      if (const Json* modB = partialIn.get("modB")) {
        const bool none = modB->type == Json::Type::Null || (modB->type == Json::Type::Bool && !modB->b)
                       || (modB->type == Json::Type::Number && (modB->n == 0 || std::isnan(modB->n)))
                       || (modB->type == Json::Type::String && modB->s.empty());
        if (!none) Matrix::applyB(list, utf16To8(jsToString(*modB)));
      }
    } else {
      for (int i = 0; i < 2; i++) {
        const std::u16string name = str("l" + std::to_string(i) + "d");
        static const std::pair<const char16_t*, const char*> legacy[] = {
          { u"phase", "gen.phase" }, { u"ratio", "gen.ratio" }, { u"detail", "gen.detail" }, { u"tumble", "gen.tumble" },
          { u"depth", "gen.depth" }, { u"freq", "gen.freq" }, { u"amp", "gen.amp" },
        };
        /* A depth that does not read as a number makes no routing, as
           Matrix::decode drops a routing whose depth does not (2 Dec): until
           then it was pushed as NaN, which reached the output limiter on any
           live destination and crashed the host there. On the three that
           reach nothing since G2 it played the plain sound, and still does. */
        const double depth = jsToNumber(s("l" + std::to_string(i) + "a")) / 100;
        for (const auto& [word, dest] : legacy) {
          if (name == word && std::isfinite(depth)) list.push_back({ "lfo" + std::to_string(i + 1), dest, depth, 0, std::nullopt });
        }
      }
    }
    // And the sources silenced (G5b), held aside with their routings: the
    // page's silentIds, whose `if (!text)` is the same falsiness as the list's.
    std::vector<std::string> silent;
    if (const Json* ids = s("modSilent")) {
      const bool falsy = ids->type == Json::Type::Null || (ids->type == Json::Type::Bool && !ids->b)
                      || (ids->type == Json::Type::Number && (ids->n == 0 || std::isnan(ids->n)))
                      || (ids->type == Json::Type::String && ids->s.empty());
      if (!falsy) silent = Matrix::silentIds(utf16To8(jsToString(*ids)));
    }
    matrix.keep(list, silent, true);
  }
  // buildSourceDetail: the chosen source's rate slider, made again from where
  // its LFO is (the first LFO, which is the source the page opens on).
  {
    const Brain::LfoSetting& l = brain.lfo[0];
    panel.setRange("lfoRate0", toU16(jsNumberToString(jsMathRound((l.sync.empty() ? lfos[0].rate : l.free) * 100))));
    // And its Phase, made again from the LFO as the page makes it (19 Nov).
    panel.setRange("lfoPhase0", toU16(jsNumberToString(jsMathRound(lfos[0].phase0 * 360))));
  }

  // The view's half: its sliders are written, and what they do is the page's.
  panel.setRange("timebase", str("timebase"));
  panel.setRange("level", str("level"));
  panel.setRange("position", str("position"));
  panel.setRange("holdoff", str("holdoff"));
  panel.setRange("ch1Scale", str("c0s"));
  panel.setRange("ch1Offset", str("c0o"));
  panel.setRange("ch2Scale", str("c1s"));
  panel.setRange("ch2Offset", str("c1o"));
  panel.setRange("acCorner", str("acHz"));
  panel.setRange("lagMix", toU16(jsNumberToString(jsMathRound(jsMax(0, jsMin(0.5, num("lagMix") / 100)) * 100))));
  panel.setRange("lag", toU16(jsNumberToString(jsMathRound(num("lagMs") * 10))));
  panel.setRange("rotate", str("rotate"));
  panel.setRange("filterCutoff", str("fCut"));
  panel.setRange("filterRes", str("fRes"));
  panel.setRange("zoom", toU16(jsNumberToString(jsMax(0, jsMin(24, num("zoom"))))));  // setZoom

  // And what the page's restore leaves in its state, which is what the screen draws by.
  {
    Brain::ViewState& w = brain.view;
    View& v = w.capture;
    const auto truthy = [&](std::string_view key) { const Json* x = s(key); return x && jsTruthy(*x); };
    const auto text = [&](std::string_view key) { return utf16To8(str(key)); };
    w.timebase = num("timebase");
    v.level = num("level") / 1000;
    v.position = num("position") / 100;
    v.holdoffMs = num("holdoff") / 10;
    w.edge = text("edge");
    setTrigSource(brain, num("trig"));
    w.mode = text("trigMode");
    v.channels.resize(2);
    for (int i = 0; i < 2; i++) {
      const std::string key = "c" + std::to_string(i);
      View::Channel& c = v.channels[static_cast<std::size_t>(i)];
      c.on = truthy(key + "on");
      c.ac = truthy(key + "ac");
      c.fsDb = num(key + "s");
      c.offset = num(key + "o") / 100;
    }
    v.midSide = truthy("midSide");
    v.acHz = panel.range("acCorner") / 10;
    v.lagOn = truthy("lagOn") && !truthy("midSide");
    v.lagMs = num("lagMs");
    v.rotate = num("rotate") / 100;
    v.filter.on = truthy("fOn");
    v.filter.type = text("fType");
    v.filter.cutoff = num("fCut");
    v.filter.res = num("fRes");
    w.analyseAt = text("fSee");
    w.measureAt = text("mSee");
    v.lagLock.reset();
    v.lagAuto = truthy("lagAuto");
    w.xy = { num("xy0"), num("xy1") };
    relane(brain);
    Screen& sc = w.screen;
    sc.beam = text("beam");
    sc.beamXY = truthy("beamXY");
    sc.beamYT = truthy("beamYT");
    w.restored++;  // beamRefs.clear()
    // Persistence after the display, because switching to X-Y nudges it.
    setDisplay(brain, text("display"));
    setPersistence(brain, num("persistence"));
    // What the screen draws and the painting's Persistence (step 2), after the trace's, which the knob shows otherwise.
    setPaintPersistence(brain, fieldNum("paintPersistence"));
    setDraws(brain, utf16To8(field("screenDraws").s));
    // Scan's softness, in tenths of a cell, held to its slider.
    {
      panel.setRange("scanSoft", fieldText("scanSoft"));
      brain.scanSoft = panel.range("scanSoft") / 10;
      // The strike, held to its slider, and what each layer's Scan reads (P7b).
      panel.setRange("scanStrike", fieldText("scanStrike"));
      // Each hand's (G6), as the Amount is: the upper's own, or the lower's.
      brain.pictureHands[0].strike = panel.range("scanStrike");
      const auto strikeB = handLinked(brain, kHandPicture) ? std::nullopt : own("bScanStrike");
      brain.pictureHands[1].strike = strikeB ? rangeSanitiseNumber(*rangeSpec("scanStrike"), strikeB->n) : brain.pictureHands[0].strike;
      brain.scanStrike = brain.pictureHands[0].strike / 100;
      brain.scanStrikeB = brain.pictureHands[1].strike / 100;
      /* How each hand's picture responds (11 Nov), by the same rule: the
         upper's own where the Picture is its own and the setup gives one. */
      {
        const bool linkedPicture = handLinked(brain, kHandPicture);
        Brain::PictureHand &a = brain.pictureHands[0], &h = brain.pictureHands[1];
        const auto ownOf = [&](std::string_view key) { return linkedPicture ? std::nullopt : own(key); };
        a.responds = pictureRespondsOf(fieldStr("pictureResponds"));
        a.swell = fieldFlag("pictureSwell");
        a.feel = pictureFeelOf(fieldStr("pictureFeel"));
        panel.setRange("pictureRise", fieldText("pictureRise"));
        panel.setRange("pictureFall", fieldText("pictureFall"));
        a.rise = panel.range("pictureRise");
        a.fall = panel.range("pictureFall");
        const auto responds = ownOf("bPictureResponds"), swell = ownOf("bPictureSwell"), feel = ownOf("bPictureFeel");
        const auto rise = ownOf("bPictureRise"), fall = ownOf("bPictureFall");
        h.responds = responds ? pictureRespondsOf(responds->s) : a.responds;
        h.swell = swell ? swell->b : a.swell;
        h.feel = feel ? pictureFeelOf(feel->s) : a.feel;
        h.rise = rise ? rangeSanitiseNumber(*rangeSpec("pictureRise"), rise->n) : a.rise;
        h.fall = fall ? rangeSanitiseNumber(*rangeSpec("pictureFall"), fall->n) : a.fall;
        /* Scan String (4 Dec), additive: an older setup has none, and loads at nought.
           A code that names scanPace or bScanPace (testing's, 4 to 7 Dec) is read
           without them: the pace is the law's, where Pace 44 stood. */
        panel.setRange("scanString", fieldText("scanString"));
        a.string = panel.range("scanString");
        const auto string = ownOf("bScanString");
        h.string = string ? rangeSanitiseNumber(*rangeSpec("scanString"), string->n) : a.string;
        panel.setSelect("pictureResponds", pictureRespondsName(a.responds));
        panel.setSelect("pictureFeel", pictureFeelName(a.feel));
      }
      for (int l = 0; l < 2; l++) {
        const std::string own = l == 0 ? "A" : "B";
        const Json* v = s(l == 0 ? "scanReadsA" : "scanReadsB");
        brain.scanReads[static_cast<std::size_t>(l)] = scanReadsOf(v && v->type == Json::Type::String ? utf16To8(v->s) : own, own);
        panel.setSelect(l == 0 ? "scanReadsA" : "scanReadsB", toU16(brain.scanReads[static_cast<std::size_t>(l)]));
      }
    }
    w.spectroSpan = num("span");
    setZoom(brain, num("zoom"));
  }
  // The links settled on what was loaded (G6): linked wherever the hands are one.
  linksSettle(brain, gen, matrix);
}

}  // namespace scope

namespace scope {

// --- a slider moved: its handler ---------------------------------------------------------

/* The master Output's law (G7), the page's outputGain: the knob's fraction
   squared, so its upper half is the last 12 dB and its lower half the rest,
   as a monitor's volume tapers - 71 is -6 dB, 50 is -12 - with unity at the
   top, where it starts. */
inline double outputGain(double v) {
  const double x = std::fmax(0.0, std::fmin(1.0, v / 100));
  return x * x;
}

// What the page's "input" handler for a slider does with its new value, for
// every slider whose handler reaches the sound or a setting a setup carries -
// a hand on it, or the morph walking it. The view's sliders do the view's
// work, which is the page's; their values are the panel's all the same.
inline void sliderInput(const std::string& id, Brain& b, Generator& gen, Keyboard& keys, std::vector<Lfo>& lfos) {
  const double v = b.panel.range(id);
  const int layer = b.panelLayer;
  // A section's control writes both hands while it is linked, the one on the panel otherwise (G6).
  const auto layerSet = [&](std::string_view field, double x) { handSet(b, gen, id, field, x); };
  if (id == "freq") { gen.set("freq", v); keys.panel().freq = v; }
  else if (id == "amp") layerSet("amp", v / 100);
  // The master Output (G7): both hands', on what is heard alone, and never a setup's.
  else if (id == "output") gen.set("output", outputGain(v), 0);
  // The master Width (12 Nov), the same: the knob's fraction, a straight line.
  else if (id == "stereoWidth") gen.set("stereoWidth", std::fmax(0.0, std::fmin(1.0, v / 100)), 0);
  // The sound's own Width (16 Nov), the setup's, read while the Width is on what is drawn too.
  else if (id == "soundWidth") gen.set("drawnWidth", std::fmax(0.0, std::fmin(1.0, v / 100)), 0);
  else if (id == "morph" || id == "width" || id == "table") layerSet(id, v / 100);
  else if (id == "phase") gen.set("phase", v * kPi / 180);
  else if (id == "envAttack") layerSet("attackMs", v);
  else if (id == "envDecay") layerSet("decayMs", v);
  else if (id == "envSustain") layerSet("sustain", v / 100);
  else if (id == "envRelease") layerSet("releaseMs", v);
  else if (id == "envDelay") layerSet("envDelayMs", v);
  else if (id == "envHold") layerSet("envHoldMs", v);
  // The generator's, read on layer A alone (G6): written there whichever hand is on the panel.
  else if (id == "glide") gen.set("glideMs", v, 0);
  // The Picture section's Amount and Strike, on each hand it is on (G6).
  else if (id == "pictureAmount") pictureWrite(b, keys, false, v);
  else if (id == "inputDepth") gen.set("inputDepth", v / 100);
  else if (id == "lfoRate0" || id == "lfoRate1") {
    const std::size_t i = id.back() == '1' ? 1 : 0;
    b.lfo[i].free = v / 100;
    if (b.lfo[i].sync.empty()) lfos[i].rate = b.lfo[i].free;
  }
  // Where in the cycle the shape is read (19 Nov), in degrees.
  else if (id == "lfoPhase0" || id == "lfoPhase1") lfos[id.back() == '1' ? 1 : 0].setPhase0(std::fmod(std::fmod(v, 360) + 360, 360) / 360);
  else if (id == "quantiseGlide") { b.quantiseGlide = v; syncQuantiser(b, gen); }
  // The Envelope's own times, as syncMenv sends them.
  else if (id == "menvAtk") gen.set("menvAttackMs", v);
  else if (id == "menvDec") gen.set("menvDecayMs", v);
  else if (id == "menvSus") gen.set("menvSustain", v / 100);
  else if (id == "menvRel") gen.set("menvReleaseMs", v);
  else if (id == "menvDelay") gen.set("menvDelayMs", v);
  else if (id == "menvHold") gen.set("menvHoldMs", v);
  // Scan's softness in tenths of a cell, and its Persistence, which is the screen's.
  else if (id == "scanSoft") b.scanSoft = v / 10;
  else if (id == "scanStrike") pictureWrite(b, keys, true, v);
  // How the picture responds (11 Nov): Custom's Rise and Fall.
  else if (id == "pictureRise") pictureWriteWith(b, keys, [v](Brain::PictureHand& h) { h.rise = v; });
  else if (id == "pictureFall") pictureWriteWith(b, keys, [v](Brain::PictureHand& h) { h.fall = v; });
  // Scan String (4 Dec), each hand's own under the Picture's link.
  else if (id == "scanString") pictureWriteWith(b, keys, [v](Brain::PictureHand& h) { h.string = v; });
  // The one knob, the Persistence of whichever the screen draws (painting, step 2).
  else if (id == "scanMemory") { if (b.draws == "paint") setPaintPersistence(b, paintOfSlider(v)); else setPersistence(b, memoryOfSlider(v)); }
  else if (id == "morphPos") b.morphPos = v / 100;
  else if (id == "tempo") setTempo(b, v, b.clock.now());
  else if (id.size() == 4 && id.compare(0, 3, "bar") == 0) {
    // The nine read into an array and handed over as one, nothing made: the morph walks them.
    static constexpr const char* barIds[] { "bar0", "bar1", "bar2", "bar3", "bar4", "bar5", "bar6", "bar7", "bar8" };
    std::array<double, 9> bars {};
    for (std::size_t k = 0; k < 9; k++) bars[k] = b.panel.range(barIds[k]);
    if (!handLinked(b, kHandGen)) gen.setBars(bars.data(), bars.size(), layer);
    else { gen.setBars(bars.data(), bars.size(), 0); gen.setBars(bars.data(), bars.size(), 1); keptAFollows(b, "bars"); }
  }
  else if (id == "pl1-radius" || id == "pl1-twist" || id == "pl1-scaleX" || id == "pl1-scaleY" || id == "pl1-shear"
           || id == "pl1-soft") {
    Brain::PlaneShape& p = planeTarget(b, keys);
    double& field = id == "pl1-radius" ? p.radius : id == "pl1-twist" ? p.twist
                  : id == "pl1-scaleX" ? p.scaleX : id == "pl1-scaleY" ? p.scaleY : id == "pl1-soft" ? p.soft : p.shear;
    field = v / 100;
    syncPlanePanel(b, keys);
    syncPlane(b, gen);
  }
  // Spin's (1 Dec), each in its own units: the ratio and the hertz in hundredths, Low keep in hertz.
  // Orbit's (1 Dec): Ring and Colour, and since 2 Dec the Mallet, in hundredths.
  else if (id == "pl1-orbitRing" || id == "pl1-orbitColour" || id == "pl1-orbitMallet") {
    Brain::PlaneShape& p = planeTarget(b, keys);
    (id == "pl1-orbitRing" ? p.orbitRing : id == "pl1-orbitColour" ? p.orbitColour : p.orbitMallet) = v / 100;
    syncPlanePanel(b, keys);
    syncPlane(b, gen);
  }
  else if (id == "pl1-spinMix" || id == "pl1-spinRatio" || id == "pl1-spinHz" || id == "pl1-spinHand" || id == "pl1-spinLowKeep") {
    Brain::PlaneShape& p = planeTarget(b, keys);
    if (id == "pl1-spinLowKeep") p.spinLowKeep = v;
    else (id == "pl1-spinMix" ? p.spinMix : id == "pl1-spinRatio" ? p.spinRatio : id == "pl1-spinHz" ? p.spinHz : p.spinHand) = v / 100;
    syncPlanePanel(b, keys);
    syncPlane(b, gen);
  }
  // The Plane amount (1 Dec): the host's knob, the type's main amount (planeAmountTo says how).
  else if (id == "pl1-amount") {
    planeAmountTo(planeTarget(b, keys), v);
    syncPlanePanel(b, keys);
    syncPlane(b, gen);
  }
  // B's alone, whichever layer is on the panel.
  else if (id == "pl1-turn") { b.planeB.turn = v / 100; syncPlanePanel(b, keys); syncPlane(b, gen); }
  /* A rack module's slider, the first-made's of its type (the brain names it
     "dl1-mix" whatever its number, rackCanonical), into each module's own
     target (G6), by echoSetRange's table, which a further module's reads too. */
  else if (const RackId r = id.size() > 4 && id[3] == '-' ? rackIdAscii(std::string_view(id).substr(0, 3)) : RackId {};
           r.place > kRackPlane && r.number == 1
           && echoSetRange(echoTarget(b, keys, rackSection(r.place)), r.place, std::string_view(id).substr(4), v)) {
    syncEchoPanel(b, keys);
    syncEcho(b, gen);
  }
  // The view's sliders, each as the page's handler reads it.
  else if (id == "timebase") b.view.timebase = v;
  else if (id == "level") b.view.capture.level = v / 1000;
  else if (id == "position") b.view.capture.position = v / 100;
  else if (id == "holdoff") b.view.capture.holdoffMs = v / 10;
  else if (id == "ch1Scale" || id == "ch2Scale" || id == "ch1Offset" || id == "ch2Offset") {
    View::Channel& c = b.view.capture.channels[id[2] == '2' ? 1 : 0];
    // The scale's detent, by its index in the table, as the page's handler has it.
    if (id[3] == 'S') { const Json at = Json::number(v); c.fsDb = fullScaleAt(&at).value_or(NAN); }
    else c.offset = v / 100;
  }
  else if (id == "acCorner") b.view.capture.acHz = v / 10;
  else if (id == "lag") b.view.capture.lagMs = v / 10;
  else if (id == "rotate") b.view.capture.rotate = v / 100;
  else if (id == "filterCutoff") b.view.capture.filter.cutoff = v;
  else if (id == "filterRes") b.view.capture.filter.res = v;
  else if (id == "zoom") setZoom(b, v);
  else {
    for (const auto& row : layerControls()) {
      if (id == row.id && isVoiceControl(row.id) && row.kind == LayerControl::Range) layerSet(row.field, row.law(v));
    }
  }
  (void)layer;
}

// A hand on a slider: the value written as the browser takes it, then the
// slider's handler.
/* A further module's slider (R4), under its own id, into its own target and
   on to its slot. */
inline void extraSlider(const std::string& id, int slot, Brain& b, Generator& gen, const Keyboard& keys) {
  const RackControlHere c = rackControlHere(b, id);
  if (c.place == kRackPlane ? !planeSetRange(extraPlaneTarget(b, keys, slot), c.name, b.panel.range(id))
                            : !echoSetRange(extraTarget(b, keys, slot), c.place, c.name, b.panel.range(id))) return;
  extraPanel(b, keys, slot);
  extraSend(b, gen, slot);
}
inline void moveSlider(const std::string& id, std::u16string written, Brain& b, Generator& gen, Keyboard& keys,
                       std::vector<Lfo>& lfos) {
  // The first-made of a type under the name the brain gives it, and a further module by its own (R4).
  if (const auto canon = rackCanonical(b, id)) { moveSlider(*canon, std::move(written), b, gen, keys, lfos); return; }
  if (const int s = extraSlotOf(b, id); s >= 0) { if (b.panel.setRange(id, std::move(written))) extraSlider(id, s, b, gen, keys); return; }
  if (b.panel.setRange(id, std::move(written))) sliderInput(id, b, gen, keys, lfos);
}
/* The number a slider reads its text as, before its range is applied: what
   Controls::setRange reads - a character past ASCII as nothing a number has,
   then the browser's valid-float rule - and NaN for text that is none, which
   the range then takes as its middle. So setRange(id, text) and
   setRangeNumber(id, sliderTextNumber(text)) leave the slider at the same
   value by construction (rangeSanitise is rangeSanitiseNumber after this
   read). It lets the page's slider text be read where its command is made,
   on the plugin's message thread, and the slider moved by number on the
   audio thread, which then makes nothing (A3): a text past a short string's
   own room was copied, read and freed there. */
inline double sliderTextNumber(const std::u16string& written) {
  std::string ascii;
  for (const char16_t c : written) ascii += c < 0x80 ? static_cast<char>(c) : '\x7f';
  return htmlValidFloat(ascii) ? readDouble(ascii) : NAN;
}
// moveSlider, by that number: the same slider moved, by the same handler, with no text.
inline void moveSliderNumber(const std::string& id, double v, Brain& b, Generator& gen, Keyboard& keys, std::vector<Lfo>& lfos) {
  if (const auto canon = rackCanonical(b, id)) { moveSliderNumber(*canon, v, b, gen, keys, lfos); return; }
  if (const int s = extraSlotOf(b, id); s >= 0) { if (b.panel.setRangeNumber(id, v)) extraSlider(id, s, b, gen, keys); return; }
  if (b.panel.setRangeNumber(id, v)) sliderInput(id, b, gen, keys, lfos);
}
// And to a number, as a host parameter moves it: the slider's value as the
// text of that number would leave it, with no text made.
inline void moveSliderTo(const std::string& id, double value, Brain& b, Generator& gen, Keyboard& keys,
                         std::vector<Lfo>& lfos) {
  if (b.panel.setRangeNumber(id, value)) sliderInput(id, b, gen, keys, lfos);
}

// --- a menu or a switch changed: its handler ----------------------------------------------

/* What the page's "change" handler for a menu, a checkbox or a text box does,
   for each one that reaches the sound or a setting a setup carries: a hand on
   it, sent from the page in the plugin (stage 3). A menu's value is written as
   the browser would take it - one it has not got reads "" - and a switch is
   its new state. The view's do the view's work, which is the page's.

   What is not here yet, and why: the fade's menus and envelope, which live in
   the page's own storage rather than in a setup; layer B's editing, which
   swaps the panel between the layers (the panel here always writes layer A);
   and the MIDI out's port, which in the plugin is the host's. */
/* A further module's menu or switch (R4), by echoSetChoice's table: false
   for a name its type has not got. */
inline bool extraChoice(const std::string& id, int slot, const std::u16string& written, bool checked, Brain& b, Generator& gen,
                        const Keyboard& keys) {
  const RackControlHere c = rackControlHere(b, id);
  const bool menu = selectSpec(id) != nullptr;
  if (menu) b.panel.setSelect(id, written);
  const std::string text = menu ? b.panel.select(id) : utf16To8(written);
  // A further Plane's menu (R5); its shape shown again, as the first's always is.
  if (c.place == kRackPlane) {
    if (!planeSetChoice(extraPlaneTarget(b, keys, slot), c.name, text)) return false;
    extraPanel(b, keys, slot);
    extraSend(b, gen, slot);
    return true;
  }
  const EchoChoice done = echoSetChoice(extraTarget(b, keys, slot), c.place, c.name, text, checked);
  if (done == EchoChoice::None) return false;
  if (done == EchoChoice::SetShown) extraPanel(b, keys, slot);
  extraSend(b, gen, slot);
  return true;
}
inline bool controlChange(const std::string& id, const std::u16string& written, bool checked, Brain& b, Generator& gen,
                          Keyboard& keys, std::vector<Lfo>& lfos) {
  if (const auto canon = rackCanonical(b, id)) return controlChange(*canon, written, checked, b, gen, keys, lfos);
  if (const int s = extraSlotOf(b, id); s >= 0) return extraChoice(id, s, written, checked, b, gen, keys);
  Controls& panel = b.panel;
  // A menu takes only a value it has; one it has not got reads "". LFO 2's
  // menus are made when it is chosen, from the lists LFO 1's are.
  const bool menu = selectSpec(id) != nullptr;
  const SelectSpec* like = selectSpec(id == "lfoShape1" ? "lfoShape0" : id == "lfoSync1" ? "lfoSync0" : id == "lfoStarts1" ? "lfoStarts0" : "");
  if (menu) panel.setSelect(id, written);
  const std::u16string value = menu ? utf8To16(panel.select(id))
                             : like ? (selectHas(*like, utf16To8(written)) ? written : u"") : written;
  const std::string text = utf16To8(value);
  const double number = jsStringToNumber(value);
  const auto orElse = [](double v, double d) { return v == 0 || std::isnan(v) ? d : v; };
  Keyboard::Settings k = keys.settings();

  // The generator.
  if (id == "interval") { gen.set("interval", number, 0); keys.panel().interval = static_cast<int>(number); }
  else if (id == "inputMode") { b.inputMode = orElse(number, 0); gen.set("inputMode", b.inputMode, 0); }
  else if (id == "shape") handSet(b, gen, id, "shape", text);
  // The drawn envelopes' shapes (18 Nov), text boxes: the hands' as any section's control, the Envelope's its own.
  else if (id == "envShape" || id == "vcfShape") { panel.setText(id, written); handSet(b, gen, id, id == "envShape" ? "envShape" : "fShape", utf16To8(written)); }
  else if (id == "menvShape") { panel.setText(id, written); gen.set("menvShape", std::string_view(utf16To8(written)), 0); }
  else if (id == "shpOS") gen.set("shapeOS", number, 0);
  else if (isVoiceControl(id) && menu) {
    for (const auto& row : layerControls()) {
      if (row.id != id) continue;
      if (row.kind == LayerControl::Text) handSet(b, gen, id, row.field, text);
      else handSet(b, gen, id, row.field, row.law(number));
    }
  }
  // The plane and the echo.
  else if (id == "pl1-mirror" || id == "pl1-limit" || id == "pl1-snap") {
    Brain::PlaneShape& p = planeTarget(b, keys);
    (id == "pl1-mirror" ? p.mirror : id == "pl1-limit" ? p.limit : p.snap) = number;
    syncPlanePanel(b, keys); syncPlane(b, gen);
  }
  // Chord or Each note (30 Nov): a word, so not `number`.
  else if (id == "pl1-mode") {
    planeTarget(b, keys).each = text == "each" ? 1 : 0;
    syncPlanePanel(b, keys); syncPlane(b, gen);
  }
  // The type and Spin's rate's unit (1 Dec): words too.
  else if (id == "pl1-type") {
    planeTarget(b, keys).type = planeTypeOf(utf8To16(text));
    syncPlanePanel(b, keys); syncPlane(b, gen);
  }
  else if (id == "pl1-spinIn") {
    planeTarget(b, keys).spinByNote = text == "hz" ? 0 : 1;
    syncPlanePanel(b, keys); syncPlane(b, gen);
  }
  else if (id == "dl1-sync") { echoTarget(b, keys, kHandDelay).sync = text; syncEchoPanel(b, keys); syncEcho(b, gen); }
  // Space's swing in bars, and its whole rotation (30 Nov).
  else if (id == "sp1-sync") { echoTarget(b, keys, kHandSpace).spSync = text; syncEchoPanel(b, keys); syncEcho(b, gen); }
  else if (id == "sp1-full") { echoTarget(b, keys, kHandSpace).spFull = checked; syncEcho(b, gen); }
  // The Rotary's brake (8 Dec), a switch, as Space's whole rotation is.
  else if (id == "ro1-brake") { echoTarget(b, keys, kHandRotary).roBrake = checked; syncEcho(b, gen); }
  /* The rack's order (R3), one for both layers whichever is on the panel: the
     face's text box, any module anywhere but the Planes, which stay on top.
     A text the rack will not take leaves it as it was, and the box says so. */
  else if (id == "rack") {
    rackMove(b, written);
    panel.setText("rack", rackShown(b));
    syncEcho(b, gen);  // which hands the rack to both racks (rackSend)
  }
  /* The order menu the text box replaced (F5b to R2), which a plugin project
     saved before R3 can keep a hand on: its letters reorder the phaser, chorus
     and delay where they stand, as it always did; one it never had is the
     first order, as the menu read it. */
  else if (id == "fxOrder") {
    bool known = false;
    for (int k = 0; k < kFxOrderCount; k++) known = known || text == kFxOrders[k];
    rackReorder(b, known ? text : std::string(kFxOrders[0]));
    panel.setText("rack", rackShown(b));
    syncEcho(b, gen);
  }
  else if (id == "dl1-pingPong") { echoTarget(b, keys, kHandDelay).pingPong = checked; syncEcho(b, gen); }
  // The Delay's fade and the Chorus's mode (1 Dec), each module's own target; a value the menu has not got is the first.
  else if (id == "dl1-fade") { echoTarget(b, keys, kHandDelay).phosphor = text == "phosphor"; syncEchoPanel(b, keys); syncEcho(b, gen); }
  else if (id == "ch1-mode") { echoTarget(b, keys, kHandChorus).drift = text == "drift"; syncEchoPanel(b, keys); syncEcho(b, gen); }
  // The EQ's switch, a field (17 Nov), as the ping-pong is: the module's own target.
  else if (id == "eq1-on") { echoTarget(b, keys, kHandEq).eqOn = checked; syncEcho(b, gen); }
  // Each band's own switch (23 Nov), the same way.
  else if (id == "eq1-lowOn" || id == "eq1-midOn" || id == "eq1-highOn" || id == "eq1-cutLowOn" || id == "eq1-cutHighOn") {
    Brain::EchoState& e = echoTarget(b, keys, kHandEq);
    (id == "eq1-lowOn" ? e.eqLowOn : id == "eq1-midOn" ? e.eqMidOn : id == "eq1-highOn" ? e.eqHighOn
     : id == "eq1-cutLowOn" ? e.eqCutLowOn : e.eqCutHighOn) = checked;
    syncEcho(b, gen);
  }
  // The key and the quantiser.
  else if (id == "keyRoot") { b.keyRoot = number; syncQuantiser(b, gen); }
  else if (id == "keyScale") { b.keyScale = text; syncQuantiser(b, gen); }
  else if (id == "quantise") { b.quantise = checked; syncQuantiser(b, gen); }
  // The keyboard. The layer being edited is A's, as the panel here is.
  else if (id == "midiDrawCount") keys.setDraw(0, jsMax(2, jsMin(kPolyVoices, orElse(number, 2))), k.draws[0].which);
  else if (id == "midiDrawWhich") keys.setDraw(0, k.draws[0].count, drawWhichNamed(text));
  else if (id == "midiPolyJust") keys.setPolyJust(checked);
  else if (id == "midiLayers") keys.setLayers(text == "split" ? LayerMode::Split : text == "layer" ? LayerMode::Layer : LayerMode::Off);
  else if (id == "midiLayerPair") keys.setPair(text == "against");
  // The split by notes (16 Nov): which way the split decides, and the end it counts and how many.
  else if (id == "midiSplitBy") keys.setSplitBy(text == "notes" ? SplitBy::Notes : SplitBy::Key);
  else if (id == "midiSplitEnd") keys.setSplitCount(text == "upper", k.count);
  else if (id == "midiSplitCount") keys.setSplitCount(k.countUpper, static_cast<int>(orElse(number, 1)));
  // Not orElse, which reads nought as unset: nought is the window that waits for nothing.
  else if (id == "midiSplitWindow") keys.setSplitWindow(text.empty() ? kChordWindowDefault : number);
  // The split point learned from a key on the face (after stage 5): Learn is the face's, the point the instrument's.
  else if (id == "splitAt") keys.setSplitPoint(written.empty() ? NAN : number);
  else if (id == "pictureMovesA") b.pictureMoves[0] = pictureMovesOf(text, "A");
  // How the picture responds (11 Nov), on the hands the Picture's link says.
  else if (id == "pictureResponds") pictureWriteWith(b, keys, [&](Brain::PictureHand& h) { h.responds = pictureRespondsOf(toU16(text)); });
  else if (id == "pictureFeel") pictureWriteWith(b, keys, [&](Brain::PictureHand& h) { h.feel = pictureFeelOf(toU16(text)); });
  else if (id == "pictureSwell") pictureWriteWith(b, keys, [&](Brain::PictureHand& h) { h.swell = checked; });
  else if (id == "pictureMovesB") b.pictureMoves[1] = pictureMovesOf(text, "B");
  else if (id == "scanReadsA") b.scanReads[0] = scanReadsOf(text, "A");
  else if (id == "scanReadsB") b.scanReads[1] = scanReadsOf(text, "B");
  else if (id == "midiHold") keys.setHold(checked);
  else if (id == "midiRetrig") keys.setRetrig(checked);
  // Expression's menus (6 Nov): a vibrato no longer given to stops, as the page's expressionLetGo has it.
  else if (id == "midiBendRange" || id == "midiWheelTo" || id == "midiPressureTo") {
    double range = keys.bendRange();
    auto wheel = keys.wheelTo(), press = keys.pressureTo();
    if (id == "midiBendRange") { const Json t = Json::string(std::string_view(text)); range = jsToNumber(&t); }
    else if (id == "midiWheelTo") wheel = Keyboard::expressNamed(value, Keyboard::Express::Off);
    else press = Keyboard::expressNamed(value, Keyboard::Express::Off);
    keys.setExpression(range, wheel, press);
    if (id == "midiBendRange") gen.set("pitchBend", keys.bend() * range, 0);
    else if (wheel != Keyboard::Express::Vibrato && press != Keyboard::Express::Vibrato) gen.set("vibrato", 0, 0);
  }
  else if (id == "midiTruth") { k.truth = checked; keys.setSettings(k); }
  else if (id == "midiFollow") { k.follow = checked; keys.setSettings(k); }
  // The arpeggiator and the score.
  else if (id == "arpMode") {
    // arpSet reads all three menus. The other two are the brain's, which a
    // setup restores without writing the panel's copies of them.
    b.arp.mode = text;
    keys.setArp(b.arp.mode, b.arp.rate, jsStringToNumber(toU16(b.arp.octaves)));
  }
  else if (id == "arpRate") { b.arp.rate = text; keys.setArpRate(text); }
  else if (id == "arpOctaves") { b.arp.octaves = text; keys.setArpOctaves(number); }
  else if (id == "scoreOn") { b.score.on = checked; if (!b.score.on) scoreStop(b.score, b.out); }
  else if (id == "menvOwn") gen.set("menvOwn", checked ? 1 : 0);
  else if (id == "scoreStep") b.score.step = text;
  else if (id == "scoreVoices") b.score.voices = orElse(number, 1);
  else if (id == "scoreLow") b.score.low = orElse(number, 48);
  else if (id == "scoreOctaves") b.score.octaves = orElse(number, 3);
  // The oscillators: a shape, and a note value to lock to, which starts it on the beat.
  else if (id == "lfoShape0" || id == "lfoShape1") {
    const std::size_t i = id.back() == '1' ? 1 : 0;
    b.lfo[i].shape = Json::string(value);
    lfos[i].setShape(text);
  }
  // The drawn shape's text (19 Nov), a text box the editor writes, and when it starts again.
  else if (id == "lfoDrawn0" || id == "lfoDrawn1") { panel.setText(id, written); lfos[id.back() == '1' ? 1 : 0].setDrawn(utf16To8(written)); }
  else if (id == "lfoStarts0" || id == "lfoStarts1") lfos[id.back() == '1' ? 1 : 0].starts = text == "n" ? 'n' : text == "p" ? 'p' : 0;
  else if (id == "lfoSync0" || id == "lfoSync1") {
    const std::size_t i = id.back() == '1' ? 1 : 0;
    Brain::LfoSetting& l = b.lfo[i];
    if (l.sync.empty()) l.free = lfos[i].rate;  // what to go back to
    l.sync = text;
    if (l.sync.empty()) lfos[i].rate = l.free;
    b.clock.step(b.clock.now());
    if (!l.sync.empty()) { lfoRestart(lfos[i]); lfos[i].epoch++; }
  }
  // The view's switches and menus.
  else if (id == "ch1On" || id == "ch2On" || id == "ch1Ac" || id == "ch2Ac") {
    View::Channel& c = b.view.capture.channels[id[2] == '2' ? 1 : 0];
    (id[3] == 'O' ? c.on : c.ac) = checked;
  }
  // Mid and side and the lag both rewrite lane two: the one just thrown wins.
  else if (id == "midSide") {
    View& v = b.view.capture;
    v.midSide = checked;
    if (v.midSide && v.lagOn) { v.lagOn = false; relane(b); }
  }
  else if (id == "lagOn") {
    View& v = b.view.capture;
    v.lagOn = checked;
    if (v.lagOn && v.midSide) v.midSide = false;
    v.lagLock.reset();  // the old lock belonged to whatever was playing before
    relane(b);
  }
  else if (id == "filterOn") b.view.capture.filter.on = checked;
  else if (id == "filterType") b.view.capture.filter.type = text;
  else if (id == "beamLevel") b.view.screen.beam = text;
  else if (id == "beamXY") b.view.screen.beamXY = checked;
  else if (id == "beamYT") b.view.screen.beamYT = checked;
  else if (id == "persistence") setPersistence(b, jsStringToNumber(value));
  // The painting's Persistence in seconds (step 2), as a hand on the knob in Paint is kept.
  else if (id == "paintPersistence") setPaintPersistence(b, jsStringToNumber(value));
  else if (id == "xyX" || id == "xyY") {
    Brain::ViewState& w = b.view;
    const std::size_t which = id == "xyY" ? 1 : 0;
    w.xy[which] = jsStringToNumber(value);
    // Two of the same lane is the diagonal, always, whatever it is doing.
    if (w.xy[0] == w.xy[1]) w.xy[which ? 0 : 1] = std::fmod(w.xy[which] + 1, w.lanes);
  }
  // The reticle, moved: "u,v", each held to the screen, as the page splits
  // it - no comma is a u and a v that is not a number at all.
  else if (id == "photoReticle") {
    const std::size_t comma = value.find(u',');
    b.photo.u = jsMax(0, jsMin(1, jsStringToNumber(value.substr(0, comma))));
    b.photo.v = comma == std::u16string::npos ? NAN : jsMax(0, jsMin(1, jsStringToNumber(value.substr(comma + 1))));
  }
  else return false;
  return true;
}

/* setLink (G6), the page's: the hand on the face copied into the other -
   unlinked, as the other's start; linked, so the two are one value again -
   then the link, and linking drops the other hand's own routing depths on
   the section, a routing only the other hand had with them. Then B's own
   rack told to the generator and the panels shown again (handsChanged). */
inline void copyHand(Brain& b, Generator& gen, int sec, int from, int to) {
  if (from == to) return;
  if (sec == kHandPlane) {
    Brain::PlaneShape& planeB = b.planeB;
    if (from == 0) planeB = static_cast<const Brain::PlaneShape&>(b.plane);
    else static_cast<Brain::PlaneShape&>(b.plane) = static_cast<const Brain::PlaneShape&>(planeB);
    // A's turn is the screen's rotation, shared; B's own starts at none and goes when the two are one again.
    b.planeB.turn = 0;
    return;
  }
  if (sec >= kHandPhaser) {
    echoCopyKind(from == 0 ? b.echoB : b.echo, from == 0 ? b.echo : b.echoB, rackKindOfSection(sec));
    return;
  }
  if (sec == kHandPicture) b.pictureHands[static_cast<std::size_t>(to)] = b.pictureHands[static_cast<std::size_t>(from)];
  // The voice's controls: the panel shows `from`, so its values are the ones to copy.
  for (const auto& row : layerControls()) {
    if (handSectionOfControl(row.id) != sec) continue;
    if (std::string_view(row.id) == "bars") {
      std::vector<double> bars;
      for (int k = 0; k < 9; k++) bars.push_back(b.panel.range("bar" + std::to_string(k)));
      gen.setBars(bars, to);
    } else if (row.kind == LayerControl::Text) {
      gen.set(row.field, std::string_view(b.panel.select(row.id)), to);
    } else if (row.kind == LayerControl::Words) {
      gen.set(row.field, std::string_view(b.panel.text(row.id)), to);
    } else {
      gen.set(row.field, row.law(row.kind == LayerControl::Range ? b.panel.range(row.id) : b.panel.selectNumber(row.id)), to);
    }
    if (to == 0 && b.panelLayer == 1 && b.keptA)
      for (auto& [kept, text] : b.panelKeptA) if (kept == row.id) text = layerPanelValue(b.panel, row);
  }
}
/* handsEqual, linksSettle (the owner's call on G6): a section with B fields
   is the hand's own only where one of B's values, as restore made it,
   differs from A's, or a routing on it has its own depth on the upper hand;
   where every B value is A's it loads linked. The page's, which says why. */
inline bool handsEqual(const Brain& b, const Generator& gen, int sec) {
  if (sec == kHandPlane) {
    const Brain::PlaneShape &p = b.plane, &q = b.planeB;
    return q.mirror == p.mirror && q.limit == p.limit && q.radius == p.radius && q.twist == p.twist && q.snap == p.snap
        && q.scaleX == p.scaleX && q.scaleY == p.scaleY && q.shear == p.shear && b.planeB.turn == 0
        && q.each == p.each && q.soft == p.soft && q.type == p.type && q.spinByNote == p.spinByNote
        && q.spinRatio == p.spinRatio && q.spinHz == p.spinHz && q.spinHand == p.spinHand && q.spinMix == p.spinMix
        && q.spinLowKeep == p.spinLowKeep && q.orbitRing == p.orbitRing && q.orbitColour == p.orbitColour
        && q.orbitMallet == p.orbitMallet;
  }
  if (sec >= kHandPhaser) return echoKindEqual(b.echo, b.echoB, rackKindOfSection(sec));
  if (sec == kHandPicture) {
    const Brain::PictureHand &p = b.pictureHands[0], &q = b.pictureHands[1];
    if (p.amount != q.amount || p.strike != q.strike || p.responds != q.responds || p.feel != q.feel || p.rise != q.rise
        || p.fall != q.fall || p.swell != q.swell || p.string != q.string) return false;
  }
  const LayerSettings &a = gen.tone(), &t = gen.toneB();
  for (const auto& row : layerControls()) {
    if (handSectionOfControl(row.id) != sec) continue;
    const std::string_view field = row.field;
    if (field == "shape") { if (a.shapeName != t.shapeName) return false; }
    else if (field == "subShape") { if (a.subShapeName != t.subShapeName) return false; }
    else if (field == "bars") { if (a.bars != t.bars) return false; }
    else if (field == "envShape") { if (a.envShapeText != t.envShapeText) return false; }
    else if (field == "fShape") { if (a.fShapeText != t.fShapeText) return false; }
    else if (!(layerFieldValue(a, field) == layerFieldValue(t, field))) return false;
  }
  return true;
}
inline void linksSettle(Brain& b, Generator& gen, const Matrix& matrix) {
  bool moved = false;
  for (int sec = 0; sec < kHandSections; sec++) {
    if (handLinked(b, sec) || !handsEqual(b, gen, sec)) continue;
    bool routed = false;
    for (const auto& r : matrix.kept()) if (r.amountB && routingSection(b, r.destId) == sec) routed = true;
    if (routed) continue;
    b.handOwn[static_cast<std::size_t>(sec)] = false;
    moved = true;
  }
  // And each further module (R4), by its own state and the routings on its own id.
  for (int s = kRackPlaces; s < kRackSlots; s++) {
    Brain::Extra& x = b.extras[static_cast<std::size_t>(s)];
    if (x.id.place < 0 || !x.own) continue;
    if (x.id.place == kRackPlane ? !planeShapeEqual(x.pa, x.pb) : !echoKindEqual(x.a, x.b, x.id.place)) continue;
    const std::string prefix = "fx." + rackInstText(x.id) + ".";
    bool routed = false;
    for (const auto& r : matrix.kept()) if (r.amountB && r.destId.rfind(prefix, 0) == 0) routed = true;
    if (routed) continue;
    x.own = false;
    moved = true;
  }
  if (!moved) return;
  syncPlane(b, gen);
  syncEcho(b, gen);
  extrasSync(b, gen);
}
inline void handsChanged(Brain& b, Generator& gen, const Keyboard& keys) {
  b.planeB.own = !handLinked(b, kHandPlane);
  syncPlane(b, gen);
  syncEcho(b, gen);
  extrasSync(b, gen);
  syncPlanePanel(b, keys);
  syncEchoPanel(b, keys);
  extrasPanel(b, keys);
  syncPictureHand(b, keys);
}
inline void setLink(Brain& b, Generator& gen, const Keyboard& keys, Matrix* matrix, int sec, bool on) {
  if (handLinked(b, sec) == on) return;
  const int from = keys.editLayer(), to = 1 - from;
  copyHand(b, gen, sec, from, to);
  b.handOwn[static_cast<std::size_t>(sec)] = !on;
  if (matrix) {
    if (on) {
      std::vector<Routing> next;
      for (Routing r : matrix->kept()) {
        if (routingSection(b, r.destId) == sec && r.amountB) {
          const double depth = from == 1 ? *r.amountB : r.amount;
          r.amountB.reset();
          r.amount = depth;
          if (depth == 0) continue;
        }
        next.push_back(std::move(r));
      }
      matrix->keep(next, matrix->silent(), false);
    } else {
      matrix->touch();
    }
  }
  handsChanged(b, gen, keys);
}

// What the page's buttons that reach the sound do when pressed. Each answers
// whether it knew the control, so the plugin keeps only what did something.
// The matrix, where it is given, for a link's routings (G6).
inline bool controlClick(const std::string& id, Brain& b, Generator& gen, Keyboard& keys, Matrix* matrix = nullptr) {
  // The first-made of a type under the brain's name for it, and a further module's link (R4).
  if (const auto canon = rackCanonical(b, id)) return controlClick(*canon, b, gen, keys, matrix);
  if (const int s = extraSlotOf(b, id); s >= 0) {
    const RackControlHere c = rackControlHere(b, id);
    // The oversampling on a further Plane's line (R5) is every Plane's: the first's buttons.
    if (c.place == kRackPlane && (c.name == "os1" || c.name == "os2" || c.name == "os4"))
      return controlClick("pl1-" + std::string(c.name), b, gen, keys, matrix);
    if (c.name != "link") return false;
    extraSetLink(b, gen, keys, matrix, s, b.extras[static_cast<std::size_t>(s)].own);
    return true;
  }
  // A section's link (G6): pressed, the other way.
  for (int sec = 0; sec < kHandSections; sec++) {
    if (id != handSections()[static_cast<std::size_t>(sec)].link) continue;
    setLink(b, gen, keys, matrix, sec, !handLinked(b, sec));
    return true;
  }
  if (id == "tuneJust" || id == "tuneEqual") gen.set("just", id == "tuneJust" ? 1 : 0, 0);
  // What the Width applies to (16 Nov): what you hear, or what is drawn too.
  else if (id == "widthHeard" || id == "widthDrawn") gen.set("widthDrawn", id == "widthDrawn" ? 1 : 0, 0);
  else if (id == "midiDyad") keys.setMode(NoteMode::Dyad);
  else if (id == "midiMono") keys.setMode(NoteMode::Mono);
  else if (id == "midiPoly") keys.setMode(NoteMode::Poly);
  /* The header's Editing (G6), and the Keyboard's Edit A / B it replaced,
     which a project saved before it may still have among its hands. */
  else if (id == "editHandA" || id == "editHandB" || id == "midiEditA" || id == "midiEditB") {
    keys.setEdit(id.back() == 'B' ? 1 : 0);
    syncLayerPanel(b, gen, keys);
  }

  else if (id == "menvPhrase" || id == "menvEvery") gen.set("menvEvery", id == "menvEvery" ? 1 : 0);
  else if (id == "pl1-os1" || id == "pl1-os2" || id == "pl1-os4") {
    b.plane.os = id.back() - '0';
    syncPlanePanel(b, keys); syncPlane(b, gen);
  }
  // Together, A and B (setPlaneLayer) were here until G6: each module's link now.
  // The view's buttons.
  /* The trace's views, each pressed the trace again since Paint joined their
     switch (painting, step 2): the draws first, so the knob is the trace's
     as the display's nudge to its persistence lands. */
  else if (id == "dispYT" || id == "dispXY" || id == "dispSpect") {
    setDraws(b, "trace");
    setDisplay(b, id == "dispYT" ? "yt" : id == "dispXY" ? "xy" : "spect");
  }
  // Paint (painting, step 2); and Trace, the switch's first try's, kept for a hand that names it.
  else if (id == "drawTrace" || id == "drawPaint") setDraws(b, id == "drawPaint" ? "paint" : "trace");
  else if (id == "edgeRising" || id == "edgeFalling") b.view.edge = id == "edgeRising" ? "rising" : "falling";
  else if (id == "modeAuto" || id == "modeNormal" || id == "modeSingle") b.view.mode = id == "modeAuto" ? "auto" : id == "modeNormal" ? "normal" : "single";
  else if (id == "lagAuto" || id == "lagManual") {
    b.view.capture.lagAuto = id == "lagAuto";
    if (b.view.capture.lagAuto) b.view.capture.lagLock.reset();
  }
  else if (id == "seeDry" || id == "seeWet") b.view.analyseAt = id == "seeDry" ? "pre" : "post";
  else if (id == "measurePre" || id == "measurePost") b.view.measureAt = id == "measurePre" ? "pre" : "post";
  else if (id == "layStack" || id == "layOver") b.view.screen.stack = id == "layStack";
  else if (id.size() == 11 && id.compare(0, 10, "trigSource") == 0 && id[10] >= '0' && id[10] <= '5') setTrigSource(b, id[10] - '0');
  else if (id == "photoButton") b.photo.on = !b.photo.on;
  else if (id == "clearButton") b.view.wipe = true;
  else return false;
  return true;
}

// The fade as the page keeps it, {mode, envs}, which the page in the plugin
// sends whole when it is saved (fadeFromHost): a mode it has not got is off,
// and an envelope not given is the default. Each number as the page's
// Number() takes it, so null is nought; restart and loop only if true.
inline void fadeFromPage(Matrix& matrix, const Json& value) {
  const Json* mode = value.isObject() ? value.get("mode") : nullptr;
  const std::u16string m = mode && mode->type == Json::Type::String ? mode->s : u"off";
  matrix.setFade(m == u"in" ? FadeMode::In : m == u"out" ? FadeMode::Out : m == u"both" ? FadeMode::Both : FadeMode::Off);
  const Json* envs = value.isObject() ? value.get("envs") : nullptr;
  for (int i = 0; i < 2; i++) {
    const Json* env = envs && envs->type == Json::Type::Array && static_cast<std::size_t>(i) < envs->a.size()
                      ? &envs->a[static_cast<std::size_t>(i)] : nullptr;
    FadePart p;
    // An envelope that is not an object is the default; an array is an
    // object to the page's typeof, with nothing in it.
    if (!env || !(env->isObject() || env->type == Json::Type::Array)) {
      const FadeEnvelope d;  // ENV_DEFAULT
      p.delay = d.delay; p.attack = d.attack; p.attackMid = d.attackMid; p.decay = d.decay; p.decayMid = d.decayMid;
      p.sustain = d.sustain; p.release = d.release; p.releaseMid = d.releaseMid; p.restart = d.restart; p.loop = d.loop;
    } else {
      const auto number = [&](std::string_view k, std::optional<double>& into) {
        if (const Json* v = env->isObject() ? env->get(k) : nullptr) into = jsToNumber(v);
      };
      // The page fills a missing attack or release from seconds with ??, to
      // which null is missing too.
      const bool seconds = env->isObject() && env->get("seconds") != nullptr;
      const auto timed = [&](std::string_view k, std::optional<double>& into) {
        const Json* v = env->isObject() ? env->get(k) : nullptr;
        if (v && !(seconds && v->type == Json::Type::Null)) into = jsToNumber(v);
      };
      number("delay", p.delay); timed("attack", p.attack); number("attackMid", p.attackMid); number("decay", p.decay);
      number("decayMid", p.decayMid); number("sustain", p.sustain); timed("release", p.release);
      number("releaseMid", p.releaseMid); number("seconds", p.seconds); number("inSeconds", p.inSeconds);
      number("outSeconds", p.outSeconds); number("inMid", p.inMid); number("outMid", p.outMid);
      if (const Json* v = env->isObject() ? env->get("restart") : nullptr) p.restart = v->type == Json::Type::Bool && v->b;
      if (const Json* v = env->isObject() ? env->get("loop") : nullptr) p.loop = v->type == Json::Type::Bool && v->b;
    }
    matrix.setFadeEnvelope(p, i);
  }
}

// --- the morph ----------------------------------------------------------------------------

// morphCapture: every slider the morph walks, as it stands.
inline Brain::MorphEnd morphCapture(const Brain& b) {
  Brain::MorphEnd out;
  for (const auto& id : morphIds()) out.emplace_back(id, b.panel.range(id));
  return out;
}

// morphStore: storing an end puts the fader at it, so storing moves nothing.
inline void morphStore(Brain& b, bool endB) {
  (endB ? b.morphB : b.morphA) = morphCapture(b);
  auto& shapes = endB ? b.morphShapesB : b.morphShapesA;
  for (int k = 0; k < 3; k++) shapes[static_cast<std::size_t>(k)] = b.panel.text(kMorphShapeIds[k]);
  b.morphPos = endB ? 1 : 0;
  b.morphApplied = b.morphPos + b.morphMod;
  b.panel.setRange("morphPos", toU16(jsNumberToString(b.morphPos * 100)));
}

// The fader's own slider moved.
inline void morphFader(Brain& b) { b.morphPos = b.panel.range("morphPos") / 100; }

// morphStep, once a frame after the matrix: only when where the fader stands
// has moved, each slider that differs between the ends walked to its blend
// and its handler fired if the browser's value moved. Frequency is walked in
// ratio, so half-way from 220 to 880 is 440.
inline void morphStep(Brain& b, Generator& gen, Keyboard& keys, std::vector<Lfo>& lfos) {
  if (!b.morphA || !b.morphB) return;
  const double t = jsMax(0, jsMin(1, b.morphPos + b.morphMod));
  if (b.morphApplied && std::fabs(t - *b.morphApplied) < 1e-4) return;
  b.morphApplied = t;
  for (std::size_t k = 0; k < b.morphA->size(); k++) {
    const auto& [id, va] = (*b.morphA)[k];
    const double vb = (*b.morphB)[k].second;
    if (va == vb) continue;
    const double want = id == "freq" && va > 0 && vb > 0 ? va * std::pow(vb / va, t) : va + (vb - va) * t;
    const double before = b.panel.range(id);
    // The page writes String(want) into the slider; the number is what that text reads back as.
    b.panel.setRangeNumber(id, want);
    if (b.panel.range(id) != before) sliderInput(id, b, gen, keys, lfos);
  }
  /* The envelopes' shapes (18 Nov): walked point by point where the two have
     as many, else changed at half-way (msegBlend), into a buffer and the
     room the text box and the tone already have, so nothing is made. */
  for (int k = 0; k < 3; k++) {
    const std::string& a = b.morphShapesA[static_cast<std::size_t>(k)];
    const std::string& z = b.morphShapesB[static_cast<std::size_t>(k)];
    if (a == z) continue;
    char buf[kMsegTextRoom];
    const std::string_view want(buf, msegBlend(a, z, t, buf, sizeof buf));
    const std::string id = kMorphShapeIds[k];
    if (b.panel.text(id) == want) continue;
    b.panel.setTextAscii(id, want);
    if (k < 2) handSet(b, gen, id, k == 0 ? "envShape" : "fShape", want);
    else gen.set("menvShape", want, 0);
  }
}

// The fader as a destination the matrix moves. The macros were sources here
// until P8d, and the threshold and the pluck it struck until P5.
class BrainSources {
 public:
  BrainSources(Matrix& matrix, Brain& b) {
    ModDest d;
    d.id = "morph.pos"; d.kind = DestKind::Visual; d.span = 1; d.min = 0; d.max = 1;
    Brain* brain = &b;
    d.base = [brain] { return brain->morphPos; };
    d.set = [brain](double offset) { brain->morphMod = offset; };
    matrix.registerDest(std::move(d));
  }
  BrainSources(const BrainSources&) = delete;
  BrainSources& operator=(const BrainSources&) = delete;
};

}  // namespace scope
