// The setup as the page keeps it: one flat object of every control in its own
// units, `DEFAULTS` for a page just opened, and the setup code that carries
// what differs from them - `encodeSetup`, `decodeSetup` and the migrations
// that bring an old code up to date (`migrateSetup`). Ported from
// web/scope.html and held to the page's own functions, code for code, by
// core/tests/core_tests.py.
//
// The setup is a `Json` object rather than a struct, because that is what the
// page's is, and what a code holds: a code can carry a field from a later
// version, a field of the wrong type, or no field at all, and the page keeps
// each as it is given. What a field MEANS is `restore`'s business, which is
// the next piece of the port.
//
// `DEFAULTS` is written out below as the page evaluates it, and the parity
// harness holds it to the page key for key and value for value, so a default
// changed on the page and not here is a failure rather than a drift.
//
// The migrations read old codes with JavaScript's coercions, because an old
// code is whatever an old page wrote and a hand can have edited it since: a
// trigger lane given as "1" or [1] reads as lane one, a full scale given as
// "3" reads as the fourth detent, and a level given as text multiplies as a
// number. The page's script is strict, so a code that decodes to a bare
// number, string or `true` throws when the migration stamps its version on
// it; `decodeSetup` says so rather than inventing a setup. Two corners are
// not followed: a full-scale field naming a method of Array.prototype other
// than `length` (the page would read a function), and the key `__proto__`.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <initializer_list>
#include <vector>
#include <cstdlib>
#include <optional>
#include <string>
#include <string_view>

#include "scope/json.h"
#include "scope/rack_places.h"
#include "scope/schema.h"
#include "scope/defaults_frozen.h"

namespace scope {

/* SETUP_VERSION. 18 (18 Dec): the Picture amount's default went from 60 to
   36, so the fold of a new setup is what 60 gave before the fold's route
   followed the amount's root. No field moved, so 17 has no pass of its own:
   a 17 code is given 17's frozen defaults (defaults_frozen.h), all but the
   amount itself, which a setup that leaves out leaves where the player has
   it (fillFrozenDefaults says why); the page and the core always name it. */
constexpr int kSetupVersion = 18;
constexpr double kFullScaleDb[9] = { 0, -3, -6, -12, -18, -24, -30, -40, -50 };  // FULL_SCALE_DB

// The table (schema.h, SETUP_FIELDS on the page), parsed once.
inline const Json& setupFields() {
  static const Json fields = [] {
    std::string text;
    for (const char* piece : kSetupFieldsPieces) text += piece;
    return *jsonParse(utf8To16(text));
  }();
  return fields;
}

// DEFAULTS: every field the table gives a default, in its order.
inline const Json& setupDefaults() {
  static const Json defaults = [] {
    Json d = Json::object();
    for (const auto& [key, row] : setupFields().o)
      if (row.a[0].type != Json::Type::Null) d.set(key, row.a[0]);
    return d;
  }();
  return defaults;
}

// --- JavaScript's coercions, for the migrations ---------------------------------

// StringToNumber: JavaScript's white space trimmed, nothing is nought, the
// infinities by name, hex, octal and binary integers, or a decimal literal.
inline double jsStringToNumber(const std::u16string& raw) {
  const std::u16string s = jsTrim(raw);
  if (s.empty()) return 0;
  if (s == u"Infinity" || s == u"+Infinity") return HUGE_VAL;
  if (s == u"-Infinity") return -HUGE_VAL;
  if (s.size() > 2 && s[0] == u'0') {
    int base = s[1] == u'x' || s[1] == u'X' ? 16 : s[1] == u'o' || s[1] == u'O' ? 8 : s[1] == u'b' || s[1] == u'B' ? 2 : 0;
    if (base) {
      double v = 0;
      for (std::size_t i = 2; i < s.size(); i++) {
        const char16_t c = s[i];
        const int d = c >= u'0' && c <= u'9' ? c - u'0' : c >= u'a' && c <= u'f' ? c - u'a' + 10 : c >= u'A' && c <= u'F' ? c - u'A' + 10 : 99;
        if (d >= base) return NAN;
        v = v * base + d;
      }
      return v;
    }
  }
  std::size_t i = 0;
  if (s[i] == u'+' || s[i] == u'-') i++;
  std::size_t digits = 0;
  while (i < s.size() && s[i] >= u'0' && s[i] <= u'9') { i++; digits++; }
  if (i < s.size() && s[i] == u'.') {
    i++;
    while (i < s.size() && s[i] >= u'0' && s[i] <= u'9') { i++; digits++; }
  }
  if (digits == 0) return NAN;
  if (i < s.size() && (s[i] == u'e' || s[i] == u'E')) {
    i++;
    if (i < s.size() && (s[i] == u'+' || s[i] == u'-')) i++;
    std::size_t exp = 0;
    while (i < s.size() && s[i] >= u'0' && s[i] <= u'9') { i++; exp++; }
    if (exp == 0) return NAN;
  }
  if (i != s.size()) return NAN;
  return readDouble(toAscii(s));
}

// ToString, for the values JSON can hold: an array joined with commas (a
// null in it as nothing), any other object "[object Object]".
inline std::u16string jsToString(const Json& v) {
  switch (v.type) {
    case Json::Type::Null: return u"null";
    case Json::Type::Bool: return v.b ? u"true" : u"false";
    case Json::Type::Number: return toU16(jsNumberToString(v.n));
    case Json::Type::String: return v.s;
    case Json::Type::Array: {
      std::u16string out;
      for (std::size_t i = 0; i < v.a.size(); i++) {
        if (i) out += u',';
        if (v.a[i].type != Json::Type::Null) out += jsToString(v.a[i]);
      }
      return out;
    }
    case Json::Type::Object: return u"[object Object]";
  }
  return u"";
}

// ToNumber, through ToPrimitive for an array or an object; nothing at all
// (a missing field) is NaN.
inline double jsToNumber(const Json* v) {
  if (!v) return NAN;
  switch (v->type) {
    case Json::Type::Null: return 0;
    case Json::Type::Bool: return v->b ? 1 : 0;
    case Json::Type::Number: return v->n;
    case Json::Type::String: return jsStringToNumber(v->s);
    default: return jsStringToNumber(jsToString(*v));
  }
}

// ToBoolean: false, nought, NaN, the empty string and null are false, and
// everything else - an array, an object, the string "false" - is true.
inline bool jsTruthy(const Json& v) {
  switch (v.type) {
    case Json::Type::Null: return false;
    case Json::Type::Bool: return v.b;
    case Json::Type::Number: return v.n != 0 && !std::isnan(v.n);
    case Json::Type::String: return !v.s.empty();
    default: return true;
  }
}

// FULL_SCALE_DB[key]: a detent by its index as a property key, its length by
// name, and nothing for anything else.
inline std::optional<double> fullScaleAt(const Json* key) {
  if (!key) return std::nullopt;
  const std::u16string k = jsToString(*key);
  if (k == u"length") return 9.0;
  if (k.size() == 1 && k[0] >= u'0' && k[0] <= u'8') return kFullScaleDb[k[0] - u'0'];
  return std::nullopt;
}

inline double jsMax(double a, double b) { return std::isnan(a) || std::isnan(b) ? NAN : (a > b ? a : b); }
inline double jsMin(double a, double b) { return std::isnan(a) || std::isnan(b) ? NAN : (a < b ? a : b); }
// --- the rack as instances (free-rack R1, 1 Dec; web/docs/free-rack.md) ---------
//
// A setup names its modules in `rack`, a string of instance ids in the order
// they run - a type's code and a number for life ("dl1") - and each
// instance's settings are flat fields scoped by its id (`dl1.mix`), the
// upper hand's own with ".b" after (`dl1.mix.b`), read by the type's rule
// and, missing or unusable, the lower hand's value: the twins' rule,
// generalised. RACK_TYPES (schema.h, the page's) is each type's code and
// parameters; the places below are the core's own and never stored.
//
// Two choices the design left, taken here. R1 builds no module on the fly
// (the warmed pool that would let it is R4's), so a rack holds at most one
// instance of each type: a second is dropped, as an unknown or malformed
// entry is, and R4 lifts that with the pool. And the Plane's oversampling
// (`planeOS`) and the screen's turn (`rotate`) stay the setup's, one each:
// the governor steps the one factor, and the screen is one screen.

/* The places of the core's instance table, one a type in R1, in today's
   order; a place's number is never stored (timeOwn's bits, the routings'
   accumulator) and its order is RACK_DEFAULT's. */
// (rack_places.h: RackPlace and kRackCodes.)
inline constexpr const char* kRackDefault = "pl1 sp1 eq1 ph1 ch1 dl1 rv1";  // RACK_DEFAULT

// RACK_TYPES, parsed once: by place, the type's row (its code and params).
inline const std::array<const Json*, kRackPlaces>& rackTypes() {
  static const Json types = [] {
    std::string text;
    for (const char* piece : kRackTypesPieces) text += piece;
    return *jsonParse(utf8To16(text));
  }();
  static const std::array<const Json*, kRackPlaces> byPlace = [] {
    std::array<const Json*, kRackPlaces> out {};
    for (const auto& [name, row] : types.o)
      for (int p = 0; p < kRackPlaces; p++)
        if (row.get("code")->s == toU16(kRackCodes[p])) out[static_cast<std::size_t>(p)] = &row;
    return out;
  }();
  return byPlace;
}
inline int rackPlaceOfCode(std::u16string_view code) {
  for (int p = 0; p < kRackPlaces; p++) if (code == toU16(kRackCodes[p])) return p;
  return -1;
}
// A param's [default, rule], or none.
inline const Json* rackParam(int place, std::u16string_view param) {
  if (place < 0 || place >= kRackPlaces) return nullptr;
  return rackTypes()[static_cast<std::size_t>(place)]->get("params")->get(std::u16string(param));
}

// An instance id read: its place (type) and number, or place -1 for one malformed.
struct RackId { int place = -1; int number = 0; };
inline RackId rackIdOf(std::u16string_view id) {
  RackId out;
  if (id.size() < 3 || id.size() > 6) return out;
  const int place = rackPlaceOfCode(id.substr(0, 2));
  if (place < 0 || id[2] < u'1' || id[2] > u'9') return out;
  int n = 0;
  for (std::size_t i = 2; i < id.size(); i++) {
    if (id[i] < u'0' || id[i] > u'9') return out;
    n = n * 10 + (id[i] - u'0');
  }
  return { place, n };
}
inline std::u16string rackIdText(int place, int number) { return toU16(kRackCodes[place]) + toU16(std::to_string(number)); }

/* The ["rack"] rule: the ids read entry by entry, apart on white space; an
   entry of an unknown type, a malformed one or one repeated is dropped, and
   so is every Plane past the fourth (R5's cap, kRackPlanes; one in R4) and
   every entry past the sixteenth (decision 7's cap); the Planes are moved to
   the top (decision 9) in the order they were made - by number, so the
   first-made is always the first to act. Until R4 a second of any type was
   dropped too. Anything
   but a string is the default. So a hand-edited code still plays something,
   as a bad value in a `within` field falls back to its default. */
inline std::vector<RackId> rackEntries(const Json* v) {
  std::u16string text = v && v->type == Json::Type::String ? v->s : toU16(kRackDefault);
  std::vector<RackId> out;
  int planes = 0;
  std::size_t at = 0;
  const auto space = [](char16_t c) { return c == u' ' || c == u'\t' || c == u'\n' || c == u'\r' || c == u'\f' || c == u'\v'; };
  while (at < text.size()) {
    while (at < text.size() && space(text[at])) at++;
    std::size_t end = at;
    while (end < text.size() && !space(text[end])) end++;
    if (end > at) {
      const RackId id = rackIdOf(std::u16string_view(text).substr(at, end - at));
      bool repeated = false;
      for (const auto& e : out) repeated = repeated || (e.place == id.place && e.number == id.number);
      if (id.place >= 0 && !repeated && !(id.place == kRackPlane && planes == kRackPlanes) && static_cast<int>(out.size()) < kRackCap) {
        if (id.place == kRackPlane) planes++;
        out.push_back(id);
      }
    }
    at = end;
  }
  const auto top = std::stable_partition(out.begin(), out.end(), [](const RackId& r) { return r.place == kRackPlane; });
  std::stable_sort(out.begin(), top, [](const RackId& a, const RackId& b) { return a.number < b.number; });
  return out;
}
inline std::u16string rackText(const std::vector<RackId>& entries) {
  std::u16string out;
  for (const auto& e : entries) { if (!out.empty()) out += u' '; out += rackIdText(e.place, e.number); }
  return out;
}
// The instance of a place in a rack, or none: its first-made, the lowest number it holds of the type.
inline std::optional<RackId> rackInstance(const std::vector<RackId>& entries, int place) {
  std::optional<RackId> out;
  for (const auto& e : entries) if (e.place == place && (!out || e.number < out->number)) out = e;
  return out;
}
inline bool rackFirstMade(const std::vector<RackId>& entries, const RackId& id) {
  const auto first = rackInstance(entries, id.place);
  return first && first->number == id.number;
}
/* The engine's slot of each entry (R4, rack_places.h): the first-made of a
   type its type's own place, every further module a slot after them, in the
   rack's order. Worked out afresh whenever the rack changes - a module keeps
   its lines through a change of slot, since the engine knows it by its type
   and number - and never stored. */
inline std::vector<int> rackSlotsOf(const std::vector<RackId>& entries) {
  std::vector<int> out;
  int next = kRackPlaces;
  for (const auto& e : entries) out.push_back(rackFirstMade(entries, e) ? e.place : next++);
  return out;
}
/* The ceiling (R4, decision 7): from which entry on the rack is over it -
   its further modules, as many from the end of the chain as must go for
   the rest to cost no more than kRackCeiling at the worst passes, the types'
   own first-made never counted - or the rack's length where it is not. The
   core plays such a module as nothing and the face says so on its line;
   the page's rackOverOf is this. Over is a property of the rack alone, not of
   any setting, so a module switched on later cannot take a rack over. */
/* Whether a module is the rack's by right, never counted against the ceiling:
   its type's first-made - but not the Rotary's (8 Dec, the owner's). One of
   each of the seven types at the worst passes is what the ceiling was set
   against on 5 Dec (rack_places.h); with the Rotary as an eighth by right, one
   of each asked 260 of the 350 there, and with a plain note a hand the
   governor could not bring it under. So the Rotary, first-made or not, is
   charged its further share like any further module, and the ceiling stays
   132. What it costs: a Rotary takes 64 of the 132, so beside it one further
   reverb no longer fits, and a Rotary after enough further modules plays
   nothing, as they would. */
inline bool rackByRight(const std::vector<RackId>& entries, const RackId& e) {
  return e.place != kRackRotary && rackFirstMade(entries, e);
}
inline std::vector<bool> rackOver(const std::vector<RackId>& entries) {
  std::vector<bool> over(entries.size(), false);
  double cost = 0;
  for (const auto& e : entries) if (!rackByRight(entries, e)) cost += kRackWorstPasses * kRackCost[e.place];
  for (std::size_t k = entries.size(); k-- > 0 && cost > kRackCeiling;) {
    if (rackByRight(entries, entries[k])) continue;
    over[k] = true;
    cost -= kRackWorstPasses * kRackCost[entries[k].place];
  }
  return over;
}
// What the further modules that are not over leave of the ceiling.
inline double rackRoom(const std::vector<RackId>& entries) {
  const std::vector<bool> over = rackOver(entries);
  double cost = 0;
  for (std::size_t k = 0; k < entries.size(); k++)
    if (!over[k] && !rackByRight(entries, entries[k])) cost += kRackWorstPasses * kRackCost[entries[k].place];
  return kRackCeiling - cost;
}
/* Whether a module of a type may be added (Add's menu greys it otherwise):
   room under the cap, fewer than four Planes (R5; one in R4), and room under the ceiling - a
   type the rack has none of yet is its first-made, which the ceiling does
   not count - but for the Rotary (rackByRight). The page's rackFits. */
inline bool rackFits(const std::vector<RackId>& entries, int place) {
  if (static_cast<int>(entries.size()) >= kRackCap) return false;
  const bool has = rackInstance(entries, place).has_value();
  // Planes (R5) by their own cap: each is costed on each note by the governor, never by the ceiling.
  if (place == kRackPlane) return std::count_if(entries.begin(), entries.end(), [](const RackId& r) { return r.place == kRackPlane; }) < kRackPlanes;
  return (!has && place != kRackRotary) || kRackWorstPasses * kRackCost[place] <= rackRoom(entries) + 1e-9;
}

/* Where Add (R4) will put a new instance of `place` in a rack: the rules
   today's order had, become defaults (decision 2; web/docs/free-rack.md,
   sections 5 and 6), written down at R3, when the rules stopped binding a
   move. Each type goes where today's order would put it - before the first
   module today's order puts after it, or at the end where there is none -
   so a Plane goes at the foot of the Planes pinned at the top, Space after
   them, the EQ before the phaser, chorus and delay, those three before the
   first Reverb, and a Reverb at the end. The answer is the index to insert
   at. Nothing calls it until R4; pieces/rackorder.py holds it (and mutates
   today's ranks by their text, which is kept as it was). */
inline int rackRankToday(int place) {
  return place == kRackPlane ? 0 : place == kRackSpace ? 1 : place == kRackEq ? 2 : place == kRackReverb ? 4 : 3;
}
/* The Rotary (8 Dec) after the phaser, chorus and delay and before the first
   Reverb, the room the cabinet plays into (web/docs/rotary-speaker.md): today's
   ranks doubled, so it has a step of its own between them. */
inline int rackRank(int place) { return place == kRackRotary ? 7 : 2 * rackRankToday(place); }
inline int rackAddAt(const std::vector<RackId>& entries, int place) {
  for (std::size_t k = 0; k < entries.size(); k++)
    if (rackRank(entries[k].place) > rackRank(place)) return static_cast<int>(k);
  return static_cast<int>(entries.size());
}

/* An instance field's key read: "<id>.<param>" or "<id>.<param>.b", with
   the param one of its type's. Anything else is none. */
struct RackKey { RackId id; std::u16string param; bool b = false; };
inline std::optional<RackKey> rackKeyOf(std::u16string_view key) {
  const std::size_t dot = key.find(u'.');
  if (dot == std::u16string_view::npos) return std::nullopt;
  const RackId id = rackIdOf(key.substr(0, dot));
  if (id.place < 0) return std::nullopt;
  std::u16string_view rest = key.substr(dot + 1);
  bool b = false;
  if (rest.size() > 2 && rest.substr(rest.size() - 2) == u".b") { b = true; rest = rest.substr(0, rest.size() - 2); }
  if (!rackParam(id.place, rest)) return std::nullopt;
  return RackKey { id, std::u16string(rest), b };
}

/* The frozen map from today's fields to the instances version 17 made of
   them: written once, reviewed, and never changed, since a code from before
   17 means exactly these names forever. RACK_BINDINGS on the page is held to
   it by core_tests.py. A's old name, empty for the Plane's turn, which only
   the upper hand ever had (bTurn: the lower hand's is the screen's). */
struct RackRename { const char* code; const char* param; const char* a; const char* b; };
inline constexpr RackRename kRackRenames16[] = {
  { "pl", "mirror", "planeMirror", "bMirror" },
  { "pl", "limit", "planeLimit", "bLimit" },
  { "pl", "radius", "planeRadius", "bRadius" },
  { "pl", "twist", "planeTwist", "bTwist" },
  { "pl", "snap", "planeSnap", "bSnap" },
  { "pl", "scaleX", "planeScaleX", "bScaleX" },
  { "pl", "scaleY", "planeScaleY", "bScaleY" },
  { "pl", "shear", "planeShear", "bShear" },
  { "pl", "mode", "planeMode", "bPlaneMode" },
  { "pl", "soft", "planeSoft", "bPlaneSoft" },
  { "pl", "type", "planeType", "bPlaneType" },
  { "pl", "spinMix", "spinMix", "bSpinMix" },
  { "pl", "spinIn", "spinIn", "bSpinIn" },
  { "pl", "spinRatio", "spinRatio", "bSpinRatio" },
  { "pl", "spinHz", "spinHz", "bSpinHz" },
  { "pl", "spinHand", "spinHand", "bSpinHand" },
  { "pl", "spinLowKeep", "spinLowKeep", "bSpinLowKeep" },
  { "pl", "orbitRing", "orbitRing", "bOrbitRing" },
  { "pl", "orbitColour", "orbitColour", "bOrbitColour" },
  { "pl", "turn", "", "bTurn" },
  { "sp", "width", "spaceWidth", "bSpaceWidth" },
  { "sp", "turn", "spaceTurn", "bSpaceTurn" },
  { "sp", "swing", "spaceSwing", "bSpaceSwing" },
  { "sp", "sync", "spaceSync", "bSpaceSync" },
  { "sp", "offset", "spaceOffset", "bSpaceOffset" },
  { "sp", "full", "spaceFull", "bSpaceFull" },
  { "eq", "low", "eqLow", "bEqLow" },
  { "eq", "lowFreq", "eqLowFreq", "bEqLowFreq" },
  { "eq", "mid", "eqMid", "bEqMid" },
  { "eq", "midFreq", "eqMidFreq", "bEqMidFreq" },
  { "eq", "midWidth", "eqMidWidth", "bEqMidWidth" },
  { "eq", "high", "eqHigh", "bEqHigh" },
  { "eq", "highFreq", "eqHighFreq", "bEqHighFreq" },
  { "eq", "cutLowFreq", "eqCutLowFreq", "bEqCutLowFreq" },
  { "eq", "cutLowQ", "eqCutLowQ", "bEqCutLowQ" },
  { "eq", "cutHighFreq", "eqCutHighFreq", "bEqCutHighFreq" },
  { "eq", "cutHighQ", "eqCutHighQ", "bEqCutHighQ" },
  { "eq", "cutLowOn", "eqCutLowOn", "bEqCutLowOn" },
  { "eq", "lowOn", "eqLowOn", "bEqLowOn" },
  { "eq", "midOn", "eqMidOn", "bEqMidOn" },
  { "eq", "highOn", "eqHighOn", "bEqHighOn" },
  { "eq", "cutHighOn", "eqCutHighOn", "bEqCutHighOn" },
  { "eq", "on", "eqOn", "bEqOn" },
  { "ph", "mix", "phaserMix", "bPhaserMix" },
  { "ph", "rate", "phaserRate", "bPhaserRate" },
  { "ph", "depth", "phaserDepth", "bPhaserDepth" },
  { "ph", "feedback", "phaserFeedback", "bPhaserFeedback" },
  { "ch", "mix", "chorusMix", "bChorusMix" },
  { "ch", "rate", "chorusRate", "bChorusRate" },
  { "ch", "depth", "chorusDepth", "bChorusDepth" },
  { "ch", "time", "chorusTime", "bChorusTime" },
  { "ch", "feedback", "chorusFeedback", "bChorusFeedback" },
  { "ch", "mode", "chorusMode", "bChorusMode" },
  { "ch", "copies", "driftCopies", "bDriftCopies" },
  { "ch", "wander", "driftWander", "bDriftWander" },
  { "ch", "width", "driftWidth", "bDriftWidth" },
  { "dl", "mix", "delayMix", "bDelayMix" },
  { "dl", "ms", "delayMs", "bDelayMs" },
  { "dl", "sync", "delaySync", "bDelaySync" },
  { "dl", "feedback", "delayFeedback", "bDelayFeedback" },
  { "dl", "pingPong", "delayPingPong", "bDelayPingPong" },
  { "dl", "tone", "delayTone", "bDelayTone" },
  { "dl", "lowCut", "delayLowCut", "bDelayLowCut" },
  { "dl", "width", "delayWidth", "bDelayWidth" },
  { "dl", "wow", "delayWow", "bDelayWow" },
  { "dl", "fade", "delayFade", "bDelayFade" },
  { "dl", "shift", "delayShift", "bDelayShift" },
  { "rv", "mix", "reverbMix", "bReverbMix" },
  { "rv", "size", "reverbSize", "bReverbSize" },
  { "rv", "tone", "reverbTone", "bReverbTone" },
  { "rv", "pre", "reverbPre", "bReverbPre" },
  { "rv", "spread", "reverbSpread", "bReverbSpread" }
};

/* The face's names for instance fields born after version 17 (the Mallet, 2
   Dec, the first): read and written by the face as the frozen map's are
   (faceRows, faceSetupOf), but never by the 16 -> 17 pass, since no code
   before 17 had them. The page's RACK_BINDINGS_SINCE. */
inline constexpr RackRename kRackFaceSince[] = {
  { "pl", "orbitMallet", "orbitMallet", "bOrbitMallet" },
  // The Rotary (8 Dec), a type no code before 17 could hold.
  { "ro", "mix", "rotaryMix", "bRotaryMix" },
  { "ro", "speed", "rotarySpeed", "bRotarySpeed" },
  { "ro", "width", "rotaryWidth", "bRotaryWidth" },
  { "ro", "brake", "rotaryBrake", "bRotaryBrake" },
};
// The face's whole map: the frozen one and what came after it.
template <class F> void forFaceRenames(F f) {
  for (const auto& r : kRackRenames16) f(r);
  for (const auto& r : kRackFaceSince) f(r);
}
/* And the routings' destinations: the eleven that were a module's become the
   instance's, by the module's own parameter name. */
inline constexpr const char* kRackDestRenames16[][2] = {
  { "gen.radius", "fx.pl1.radius" }, { "gen.twist", "fx.pl1.twist" }, { "gen.turn", "fx.pl1.turn" },
  { "gen.spaceTurn", "fx.sp1.turn" }, { "gen.phaser", "fx.ph1.mix" }, { "gen.echo", "fx.dl1.mix" },
  { "gen.echoTime", "fx.dl1.time" }, { "gen.delayTone", "fx.dl1.tone" }, { "gen.reverb", "fx.rv1.mix" },
  { "gen.reverbSize", "fx.rv1.size" }, { "gen.reverbTone", "fx.rv1.tone" },
};
// The routings' destination params each type takes, in its slots' order (four at most a place).
inline constexpr const char* kRackDestParams[kRackPlaces][4] = {
  { "radius", "twist", "turn", nullptr }, { "turn", nullptr, nullptr, nullptr }, { nullptr, nullptr, nullptr, nullptr },
  { "mix", nullptr, nullptr, nullptr }, { nullptr, nullptr, nullptr, nullptr }, { "mix", "time", "tone", nullptr },
  { "mix", "size", "tone", nullptr }, { "mix", "speed", nullptr, nullptr },
};
// A destination "fx.<id>.<param>": its place, number and the param's slot within the place, or place -1.
struct RackDest { RackId id; int param = -1; };
inline RackDest rackDestOf(std::string_view dest) {
  RackDest out;
  if (dest.substr(0, 3) != "fx.") return out;
  const std::size_t dot = dest.find('.', 3);
  if (dot == std::string_view::npos) return out;
  const RackId id = rackIdOf(toU16(dest.substr(3, dot - 3)));
  if (id.place < 0) return out;
  const std::string_view param = dest.substr(dot + 1);
  for (int k = 0; k < 4; k++) {
    const char* p = kRackDestParams[id.place][k];
    if (p && param == p) return { id, k };
  }
  return out;
}

/* A routings text (`src>dest@amount;...`) with each destination renamed by
   `rename`, everything else as it was to the character. The destination is
   what follows the first arrow up to the next "@", as the matrix reads it. */
template <class Rename>
std::u16string renameRoutingDests(const std::u16string& text, Rename rename) {
  std::u16string out;
  std::size_t at = 0;
  while (true) {
    const std::size_t end = text.find(u';', at);
    std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
    const std::size_t arrow = part.find(u'>');
    if (arrow != std::u16string::npos) {
      const std::size_t amp = part.find(u'@', arrow + 1);
      const std::u16string dest = part.substr(arrow + 1, amp == std::u16string::npos ? std::u16string::npos : amp - arrow - 1);
      if (auto to = rename(dest)) part = part.substr(0, arrow + 1) + *to + (amp == std::u16string::npos ? u"" : part.substr(amp));
    }
    out += part;
    if (end == std::u16string::npos) break;
    out += u';';
    at = end + 1;
  }
  return out;
}
// A morph end's text ("=id:value,...", its shapes after) with each id renamed by `rename`.
template <class Rename>
std::u16string renameMorphIds(const std::u16string& text, Rename rename) {
  if (text.empty() || text[0] != u'=') return text;
  std::u16string out = u"=";
  std::size_t at = 1;
  while (true) {
    const std::size_t end = text.find(u',', at);
    std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
    const std::size_t colon = part.find(u':');
    if (auto to = rename(part.substr(0, colon))) part = *to + (colon == std::u16string::npos ? u"" : part.substr(colon));
    out += part;
    if (end == std::u16string::npos) break;
    out += u',';
    at = end + 1;
  }
  return out;
}
// Today's routing destinations and morph ids to the instances' (the pass's, and a hand's text from before 17).
inline std::optional<std::u16string> rackDestRenamed16(const std::u16string& dest) {
  for (const auto& r : kRackDestRenames16) if (dest == toU16(r[0])) return toU16(r[1]);
  return std::nullopt;
}
/* The face's names for destinations of modules born after 17 (8 Dec, the
   Rotary's first): read and written by the face as the frozen eleven are, the
   first-made's under a face name and a further one's under its own, but never
   by the 16 -> 17 pass, since no code before 17 had them, as kRackFaceSince is
   for fields. The page's RACK_DEST_SINCE. */
inline constexpr const char* kRackDestSince[][2] = {
  { "gen.rotaryMix", "fx.ro1.mix" }, { "gen.rotarySpeed", "fx.ro1.speed" },
};
// The face's whole map of destinations, the frozen eleven and what came after: what a face's routing text is read by.
inline std::optional<std::u16string> rackDestFaceRenamed(const std::u16string& dest) {
  if (auto r = rackDestRenamed16(dest)) return r;
  for (const auto& r : kRackDestSince) if (dest == toU16(r[0])) return toU16(r[1]);
  return std::nullopt;
}
inline std::optional<std::u16string> rackMorphRenamed16(const std::u16string& id) {
  if (id == u"planeTurn") return std::u16string(u"pl1.turn");
  for (const auto& r : kRackRenames16)
    if (*r.a && id == toU16(r.a)) return toU16(r.code) + u"1." + toU16(r.param);
  return std::nullopt;
}

// --- reading a field by its rule (the page's setupField and setupOwn) ------------

// The rule a field is read by; a twin's is its A field's.
/* Today's face's rows for the rack's fields (R1), which faceSetupOf names:
   each A field its instance's type's row, and each B field a twin of its A
   field (the Plane's bTurn the turn's own rule, as it always was: B's
   alone). The order is the setup's own `rack` since R3, which the face
   shows and moves; the menu of six it had, `fxOrder`, went. Nothing stores
   these. */
inline const Json& faceRows() {
  static const Json rows = [] {
    Json out = Json::object();
    forFaceRenames([&](const RackRename& r) {
      const Json& row = *rackParam(rackPlaceOfCode(toU16(r.code)), toU16(r.param));
      if (*r.a) out.set(r.a, row);
      Json b = Json::array();
      b.a.push_back(Json::null());
      if (*r.a) {
        Json twin = Json::array();
        twin.a.push_back(Json::string(std::string_view("twin")));
        twin.a.push_back(Json::string(std::string_view(r.a)));
        b.a.push_back(twin);
      } else b.a.push_back(row.a[1]);
      out.set(r.b, b);
    });
    return out;
  }();
  return rows;
}
// And DEFAULTS as today's face has them: the setup's, and each face row's that has one.
inline const Json& faceDefaults() {
  static const Json defaults = [] {
    Json d = setupDefaults();
    for (const auto& [key, row] : faceRows().o)
      if (row.a[0].type != Json::Type::Null) d.set(key, row.a[0]);
    return d;
  }();
  return defaults;
}

// A field's row, [default, rule]: the table's, today's face's, or an instance field's type's param (free-rack R1).
inline const Json* setupRow(std::string_view key) {
  if (const Json* row = setupFields().get(key)) return row;
  if (const Json* row = faceRows().get(key)) return row;
  if (const auto k = rackKeyOf(utf8To16(key))) return rackParam(k->id.place, k->param);
  return nullptr;
}
inline const Json& setupRule(std::string_view key) {
  const Json& rule = setupRow(key)->a[1];
  if (rule.a[0].s == u"twin") return setupRow(utf16To8(rule.a[1].s))->a[1];
  return rule;
}

// Whether a rule takes a value: Array.includes for a menu (a number or a
// string, the same and equal), Number.isFinite(Number(v)) for a range, a
// boolean for a switch. A rule with no reading here is the caller's own.
inline bool setupTakes(const Json& rule, const Json* v) {
  const std::u16string& kind = rule.a[0].s;
  if (kind == u"menu") {
    if (!v) return false;
    for (const Json& x : rule.a[1].a)
      if (x.type == v->type && ((x.type == Json::Type::Number && x.n == v->n) || (x.type == Json::Type::String && x.s == v->s)))
        return true;
    return false;
  }
  if (kind == u"within") return std::isfinite(jsToNumber(v));
  if (kind == u"flag") return v && v->type == Json::Type::Bool;
  std::abort();
}

inline Json setupHeld(const Json& rule, const Json* v) {
  if (rule.a[0].s == u"within") return Json::number(std::fmax(rule.a[1].n, std::fmin(rule.a[2].n, jsToNumber(v))));
  return *v;
}

// The merged setup's value v for key, by its rule, or the default where the
// rule will not take it. A switch is on only for true, or off only for false
// where its default is on.
inline Json setupField(const Json* v, std::string_view key) {
  // The rack's order by its own rule, ["rack"]: what is left of it read entry by entry.
  if (key == "rack") return Json::string(rackText(rackEntries(v)));
  const Json& dflt = setupRow(key)->a[0];
  const Json& rule = setupRule(key);
  if (rule.a[0].s == u"flag") {
    const bool given = v && v->type == Json::Type::Bool;
    return Json::boolean(dflt.b ? !(given && !v->b) : (given && v->b));
  }
  return setupTakes(rule, v) ? setupHeld(rule, v) : dflt;
}

// Layer B's own, or nothing where it is missing or unusable: the caller then
// has A's value as it stands.
inline std::optional<Json> setupOwn(const Json* v, std::string_view key) {
  const Json& rule = setupRule(key);
  if (!setupTakes(rule, v)) return std::nullopt;
  return setupHeld(rule, v);
}

inline double jsMathRound(double x) {
  if (!std::isfinite(x)) return x;
  const double r = std::floor(x);
  return x - r >= 0.5 ? r + 1 : r;
}

// --- the code -----------------------------------------------------------------------

// encodeSetup: what differs from the defaults - and the Picture amount
// always, since a restore leaves an amount a setup does not name where it was,
// and a code saved at the default would otherwise not say it (the page's
// encodeSetupHere has why) - stamped with the version, as base64 without its
// padding. Nothing for a setup with a unit past 0xFF in it, where the
// browser's `btoa` throws.
inline std::optional<std::string> encodeSetup(const Json& snap) {
  const Json& defaults = setupDefaults();
  Json diff = Json::object();
  diff.set("v", Json::number(kSetupVersion));
  for (const auto& [key, value] : snap.o) {
    const Json* d = defaults.get(key);
    // An instance field at its type's default is not written (free-rack R1): a module at rest costs its id alone.
    if (!d) if (const auto k = rackKeyOf(key)) if (!k->b) d = &rackParam(k->id.place, k->param)->a[0];
    if (!d || !strictEquals(value, *d) || key == u"pictureAmount") diff.set(key, value);
  }
  auto code = btoa(jsonStringify(diff));
  if (!code) return std::nullopt;
  while (!code->empty() && code->back() == '=') code->pop_back();
  return code;
}

// migrateSetup, in the page's order - each pass reads the field as the
// version before it wrote it. False where the page would throw. The page's
// own copy, which this was ported from and held to, went with its codec in
// stage 5's step 6, and its reasons for each pass are written out here now.
// The ORDER is the part to be careful with: the first pass reads the stored
// full scale as a position in the table, because that is what it was in a
// version 1 setup, and the second turns that position into decibels - run the
// other way round, the first would read a decibel value as an index.
/* An EQ band's place on its knob before setup version 14 - a hundred over a
   span of its own, held to the knob's ends as restore held it - as the place
   on today's knob that is the same frequency: 20 Hz to 20 kHz over a
   thousand, unrounded. The old law was 40, 125 or 1000 Hz times two to the
   power of 4, 6 or 4 octaves times the place over a hundred, so the new
   place is a thousand thirds of log10(from / 20) + octaves * place / 100 *
   log10(2). Written with the logarithms as constants and nothing from the
   maths library but fma: the place is stored, and the site's compiled core
   and the plugin's native one must write it to the same last digit. pow and
   log10 differ in their last bit between the two libraries (18 of 630
   places did), and a multiply and an add may be fused into one rounding on
   one target and not another (GCC with -ffp-contract=fast fused them even
   in separate statements), so the one multiply-add is an explicit fma,
   which IEEE rounds once everywhere. */
inline double eqPlaceOfOldSpan(int band, double place) {
  static const double kLog10From[3] = { 0.3010299956639812, 0.7958800173440752, 1.6989700043360187 };  // log10(from / 20)
  static const double kOctaves[3] = { 4, 6, 4 };
  constexpr double kLog10Two = 0.3010299956639812;
  const double p = std::fmax(0.0, std::fmin(100.0, place)) / 100;
  const double octaves = kOctaves[band] * p;
  const double above = std::fma(octaves, kLog10Two, kLog10From[band]);
  return above * 1000 / 3;
}

/* A setup from a newer instrument (A3): stamped with a version past this
   one's. migrateSetup leaves it as it is, having no pass for it, so a
   reader that took it would drop the fields it does not know and read any
   whose meaning changed the old way - a plugin playing such a project at
   about -19 dB with no word said, until A3. The page refuses such a code
   (loadCode), and so does the plugin (setStateInformation); both read the
   version as `Number(setup.v)` does. */
inline bool setupIsNewer(const Json& setup) {
  if (setup.type != Json::Type::Object) return false;
  const double v = jsToNumber(setup.get("v"));
  return std::isfinite(v) && v > kSetupVersion;
}

/* What a missing "v" means: one rule, decided by what the bytes are (A3).
   A CODE - anything read by decodeSetup: a pasted code, the plugin's saved
   state - with no version predates the stamp, which every encoder since the
   first has written (encodeSetup here, the page's before it), so it is
   version 1 and every pass runs. A SETUP OBJECT written in the source - the
   bank, the shell test's corpus, a test's partial setup - is not a code: it
   carries no version because it is kept in today's names by the tests that
   hold it to the page, and takes only the 16 -> 17 pass, as the page's
   encodeSetup does with a snapshot that names none. The other way, a code
   with no version read as today's, was rejected: it would read a real code
   from before the stamp - the trigger level an amplitude, the full scale a
   table position - in today's units, the fault the version exists to stop.
   An object that names a version is a code's contents and is read as one,
   which is what this does: the plugin's SCOPE_PRESET read a stamped object
   older than 17 with the 16 -> 17 pass alone, and one newer as today's. */
inline void migrateRack16(Json& setup);
inline bool migrateSetup(Json& setup);

/* Each version's defaults (defaults_frozen.h, A3), parsed once; and one
   version's, or none for a version before 17 or past this one. */
inline const Json& frozenDefaults() {
  static const Json frozen = [] {
    std::string text;
    for (const char* piece : kFrozenDefaultsPieces) text += piece;
    return *jsonParse(utf8To16(text));
  }();
  return frozen;
}
inline const Json* frozenDefaultsAt(int version) { return frozenDefaults().get(std::to_string(version)); }

/* A code stores what differs from its version's defaults, so a field it
   does not name meant that version's default. Where a later version's
   default differs, the field is written into the code as the default it
   meant, before anything reads it by today's: the fields first, `rack`
   among them, and then each of the code's modules' parameters by its type.
   `then` and `now` are two versions' rows of the frozen table. Only a field
   the code does not name is filled: one it names with a value its rule
   refuses falls back to today's default, as it always has - a hand-edited
   code, not one a page or plugin wrote. A field whose default is gone
   today is filled too, for the pass that reads it to find it. */
inline void fillFrozenDefaults(Json& setup, const Json& then, const Json& now) {
  if (setup.type != Json::Type::Object) return;
  const Json* thenFields = then.get("fields");
  const Json* nowFields = now.get("fields");
  for (const auto& [key, was] : thenFields->o) {
    /* The Picture amount is the player's: a setup that leaves it out leaves
       it where the hand has it (restoreSetup), so its absence never meant
       the version's default and is not filled. Found on 21 Dec, when 18
       moved that default and a display preset loaded over a microphone
       started folding it at 60. */
    if (key == u"pictureAmount") continue;
    if (setup.get(key)) continue;
    const Json* is = nowFields->get(key);
    if (!is || !strictEquals(*is, was)) setup.set(key, was);
  }
  const Json* thenRack = then.get("rack");
  const Json* nowRack = now.get("rack");
  for (const RackId& id : rackEntries(setup.get("rack"))) {
    const std::u16string code = toU16(kRackCodes[id.place]);
    const Json* params = thenRack->get(code);
    if (!params) continue;
    const Json* nowParams = nowRack->get(code);
    const std::u16string prefix = rackIdText(id.place, id.number) + u".";
    for (const auto& [param, was] : params->o) {
      const std::u16string key = prefix + param;
      if (setup.get(key)) continue;
      const Json* is = nowParams ? nowParams->get(param) : nullptr;
      if (!is || !strictEquals(*is, was)) setup.set(key, was);
    }
  }
}
inline bool setupFromSource(Json& setup) {
  if (setup.type != Json::Type::Object) return false;
  if (!setup.get("v")) { migrateRack16(setup); return true; }
  if (setupIsNewer(setup)) return false;
  return migrateSetup(setup);
}

inline bool migrateSetup(Json& setup) {
  const bool falsy = setup.type == Json::Type::Null || (setup.type == Json::Type::Bool && !setup.b)
                  || (setup.type == Json::Type::Number && (setup.n == 0 || std::isnan(setup.n)))
                  || (setup.type == Json::Type::String && setup.s.empty());
  if (falsy) return true;
  const bool object = setup.type == Json::Type::Object || setup.type == Json::Type::Array;
  const Json* none = nullptr;
  const auto field = [&](std::string_view k) { return setup.type == Json::Type::Object ? setup.get(k) : none; };
  const double v = jsToNumber(field("v"));
  if (v >= kSetupVersion) return true;
  if (!object) return false;  // the stamp below, on a primitive, in strict mode

  // 1 -> 2: the trigger level, an amplitude then, a fraction of full scale now:
  // that amplitude times the lane's gain, which is where the line sat on the
  // graticule. Only lanes one and two have a stored full scale, since only
  // they had a row in the format; a trigger that watched a rack lane kept its
  // number, right for the common case of a rack at nought dBFS.
  if (!(v >= 2)) {
    const Json* given = field("trig");
    const Json lane = given ? *given : *setupDefaults().get("trig");
    const std::u16string key = u"c" + jsToString(lane) + u"s";
    const Json* stored = setup.type == Json::Type::Object ? setup.get(key) : nullptr;
    const Json storedValue = stored ? *stored : Json::number(0);
    const bool onDetent = jsToNumber(&lane) <= 1 && fullScaleAt(&storedValue).has_value();
    const Json index = onDetent ? storedValue : Json::number(0);
    const double gain = std::pow(10.0, -*fullScaleAt(&index) / 20);
    const Json* level = field("level");
    if (level && gain != 1) {
      setup.set("level", Json::number(jsMax(-1000, jsMin(1000, jsMathRound(jsToNumber(level) * gain)))));
    }
  }
  // 2 -> 3: full scale, a position in the table of nine then, decibels now. The
  // nine map to the nine numbers the table held, so a setup on a detent stays on it.
  if (!(v >= 3)) {
    for (const char* key : { "c0s", "c1s" }) {
      const Json* stored = field(key);
      if (!stored) continue;
      const auto db = fullScaleAt(stored);
      setup.set(key, Json::number(db ? *db : 0));
    }
  }
  // 3 -> 4: the radial clip's yes or no became the limit's nought, one or two.
  if (!(v >= 4)) {
    const Json* clip = field("planeClip");
    if (clip && clip->type == Json::Type::Bool && clip->b) setup.set("planeLimit", Json::number(1));
    if (setup.type == Json::Type::Object) setup.erase("planeClip");
  }
  // 4 -> 5: crossings, the threshold and the pluck cut (P5), which made notes
  // from the beam's geometry rather than from the phosphor - their fields, and
  // any routing from the threshold or to the pluck, which would otherwise be
  // kept by name and hang there naming nothing; each other one as written.
  if (!(v >= 5) && setup.type == Json::Type::Object) {
    for (const char* key : { "crossOn", "crossX", "crossY", "crossNoteX", "crossNoteY", "crossDecay", "crossLevel",
                             "threshWatch", "threshLevel", "pluckNote" }) setup.erase(key);
    const Json* mod = field("mod");
    if (mod && mod->type == Json::Type::String && !mod->s.empty()) {
      const std::u16string& text = mod->s;
      std::u16string kept;
      bool first = true;
      std::size_t at = 0;
      while (true) {
        const std::size_t end = text.find(u';', at);
        const std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
        const std::u16string p = jsTrim(part);
        const bool fromThreshold = p.rfind(u"threshold>", 0) == 0;
        const bool toPluck = p.find(u">gen.pluck@") != std::u16string::npos;
        if (!fromThreshold && !toPluck) { if (!first) kept += u';'; kept += part; first = false; }
        if (end == std::u16string::npos) break;
        at = end + 1;
      }
      setup.set("mod", Json::string(kept));
    }
  }
  // 5 -> 6: the macros cut (P8d) - their values and names, and every routing
  // from one; nothing moved a macro, so none to one. The rest as written.
  if (!(v >= 6) && setup.type == Json::Type::Object) {
    for (const char* key : { "mac1", "mac2", "mac3", "mac4", "macroNames" }) setup.erase(key);
    const Json* mod = field("mod");
    if (mod && mod->type == Json::Type::String && !mod->s.empty()) {
      const std::u16string& text = mod->s;
      std::u16string kept;
      bool first = true;
      std::size_t at = 0;
      while (true) {
        const std::size_t end = text.find(u';', at);
        const std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
        const std::u16string p = jsTrim(part);
        const bool fromMacro = p.size() >= 8 && p.compare(0, 6, u"macro.") == 0 && p[6] >= u'1' && p[6] <= u'4' && p[7] == u'>';
        if (!fromMacro) { if (!first) kept += u';'; kept += part; first = false; }
        if (end == std::u16string::npos) break;
        at = end + 1;
      }
      setup.set("mod", Json::string(kept));
    }
  }
  // 6 -> 7: the latch cut (P8h), a day after it was built: any rule for when a
  // latched chord gives way to the next has to guess from timing which notes
  // belong together, and an arpeggiated chord defeats every guess, where the
  // sustain pedal is told. Its field goes rather than staying, read by nothing.
  if (!(v >= 7) && setup.type == Json::Type::Object) setup.erase("midiLatch");
  // 7 -> 8: the kaleidoscope cut, and Snap below five bits (7 Nov) - the owner
  // found the one harsh whatever it drew, and the coarser grids silent (under
  // half a step rounds to nought) or harsh. Its fields go, and a snap of one
  // to four bits is five, the coarsest kept, so a sound saved crushed stays crushed.
  if (!(v >= 8) && setup.type == Json::Type::Object) {
    setup.erase("planeKaleido");
    setup.erase("bKaleido");
    for (const char* key : { "planeSnap", "bSnap" }) {
      const Json* s = setup.get(key);
      if (s && s->type == Json::Type::Number && s->n >= 1 && s->n <= 4) setup.set(key, Json::number(5));
    }
  }
  // 8 -> 9: the matrix's sources cut to the modulation cards' and the parked
  // ones (F4b, 7 Nov): learned controllers, with the names a code kept for
  // them, and the keyboard's pedal, pressure and four readings of the notes,
  // and the level, each a second way to something the face does once. Their
  // routings go (the page's pattern was CUT_SOURCE), so a code says what it
  // plays; Key stays, as velocity, Expression's FM.
  if (!(v >= 9) && setup.type == Json::Type::Object) {
    setup.erase("cc");
    const Json* mod = field("mod");
    if (mod && mod->type == Json::Type::String && !mod->s.empty()) {
      const std::u16string& text = mod->s;
      std::u16string kept;
      bool first = true;
      std::size_t at = 0;
      const auto from = [](const std::u16string& p, const char16_t* id) {
        const std::u16string head = std::u16string(id) + u">";
        return p.compare(0, head.size(), head) == 0;
      };
      while (true) {
        const std::size_t end = text.find(u';', at);
        const std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
        const std::u16string p = jsTrim(part);
        // cc. and one or more digits, then the arrow: /^cc\.\d+>/.
        std::size_t d = 3;
        while (d < p.size() && p[d] >= u'0' && p[d] <= u'9') d++;
        const bool fromController = p.size() > 4 && p.compare(0, 3, u"cc.") == 0 && d > 3 && d < p.size() && p[d] == u'>';
        const bool cutSource = fromController || from(p, u"midi.pedal") || from(p, u"midi.pressure")
          || from(p, u"notes.count") || from(p, u"notes.spread") || from(p, u"notes.top") || from(p, u"notes.inner")
          || from(p, u"env.live");
        if (!cutSource) { if (!first) kept += u';'; kept += part; first = false; }
        if (end == std::u16string::npos) break;
        at = end + 1;
      }
      setup.set("mod", Json::string(kept));
    }
  }
  // 9 -> 10: the drawings cut (G2, 9 Nov) - the harmonograph, the figures,
  // the solids and the second generator. A code that named one as its kind
  // loads as the waveform, their fields go, and so does every routing from
  // one of their sources or to one of their destinations (the page's pattern
  // beside CUT_SOURCE). Read as that pattern reads a routing: the source is
  // what comes before the first arrow, the destination what follows it up
  // to the next "@" - so a destination that only begins with one of these,
  // or a source that ends with one, is another and stays.
  if (!(v >= 10) && setup.type == Json::Type::Object) {
    // Anything but "wave", missing included, is the waveform: `setup.gen !== "wave"` on the page.
    const Json* gen = setup.get("gen");
    if (!(gen && gen->type == Json::Type::String && gen->s == u"wave")) setup.set("gen", Json::string(std::string_view("wave")));
    for (const char* key : { "figure", "detail", "figureRate", "figText", "figPath", "figDrawn", "swingRate", "decay",
                             "detune", "swingDrive", "inputFrom", "gen2Figure", "gen2Rate", "model", "spinX", "spinY",
                             "spinZ", "spinRate", "depth", "midiDrive", "midiPlay", "ring" }) setup.erase(key);
    const Json* mod = field("mod");
    if (mod && mod->type == Json::Type::String && !mod->s.empty()) {
      const std::u16string& text = mod->s;
      std::u16string kept;
      bool first = true;
      std::size_t at = 0;
      static const char16_t* const sources[] = { u"draw.swing", u"draw.pendulum", u"draw.turnX", u"draw.turnY",
                                                 u"draw.turnZ", u"draw.facing" };
      static const char16_t* const dests[] = { u"gen.detail", u"gen.tumble", u"gen.depth", u"gen.swing", u"gen.spinX",
                                               u"gen.spinY", u"gen.spinZ", u"gen.reswing", u"gen.kick" };
      while (true) {
        const std::size_t end = text.find(u';', at);
        const std::u16string part = text.substr(at, end == std::u16string::npos ? std::u16string::npos : end - at);
        const std::u16string p = jsTrim(part);
        const std::size_t arrow = p.find(u'>');
        bool cut = false;
        if (arrow != std::u16string::npos) {
          for (const char16_t* id : sources) cut = cut || p.compare(0, arrow, id) == 0;
          for (const char16_t* id : dests) {
            const std::u16string head = std::u16string(id) + u"@";
            cut = cut || p.compare(arrow + 1, head.size(), head) == 0;
          }
        }
        if (!cut) { if (!first) kept += u';'; kept += part; first = false; }
        if (end == std::u16string::npos) break;
        at = end + 1;
      }
      setup.set("mod", Json::string(kept));
    }
  }
  /* 10 -> 11 (12 Nov): a stored Picture amount scaled to the push it meant.
     Since 11 Nov the amount's routes reach their top at 100, each weight its
     reach, where the fold's and the echo's were 0.8 and clamped from 62.5: the
     same number pushed five eighths as hard, so every code that named an
     amount played more weakly than it was saved (the owner's 47 as a 29). So
     it is scaled by 0.8 / 0.5, and anything already clamped is the top. Exact
     for the fold and the echo, which carry the swell; Memory's three routes
     had weights of their own and come out a little stronger or weaker below
     their old clamps, not worth a second field. A host's automation of the
     knob is not a code, and is not moved. */
  if (!(v >= 11)) {
    for (const char* key : { "pictureAmount", "bPictureAmount" }) {
      const Json* amount = field(key);
      if (amount && amount->type == Json::Type::Number) setup.set(key, Json::number(jsMin(100, amount->n * (0.8 / 0.5))));
    }
  }
  /* 11 -> 12 (17 Nov): the EQ's switch became a field, `eqOn`, where it had
     been a view over the three gains - on while any was off nought. A code
     from before says nothing of it, so it is on where the gains said it was.
     A pass rather than a default read two ways: a code made since leaves
     eqOn out when it is off (encodeSetup writes what differs from the
     defaults), and an EQ switched off keeps its curve, so "no eqOn and a
     gain off nought" means on only in a code older than the field. The
     upper hand's the same, where the code gave it any gain of its own; a
     gain it lacks is the lower's, as restore reads it. */
  if (!(v >= 12) && setup.type == Json::Type::Object) {
    const auto gainOff = [&](const char* own, const char* a) {
      const Json* g = setup.get(own);
      if (!g && a) g = setup.get(a);
      return g && g->type == Json::Type::Number && std::isfinite(g->n) && jsMathRound(g->n) != 0;
    };
    // Written only where it is not what a code without it already reads (off, and the upper's the lower's),
    // so an old code with no EQ comes up to date as it was written.
    const bool a = gainOff("eqLow", nullptr) || gainOff("eqMid", nullptr) || gainOff("eqHigh", nullptr);
    if (!setup.get("eqOn") && a) setup.set("eqOn", Json::boolean(true));
    if (!setup.get("bEqOn") && (setup.get("bEqLow") || setup.get("bEqMid") || setup.get("bEqHigh"))) {
      const bool b = gainOff("bEqLow", "eqLow") || gainOff("bEqMid", "eqMid") || gainOff("bEqHigh", "eqHigh");
      if (b != a) setup.set("bEqOn", Json::boolean(b));
    }
  }
  /* 12 -> 13 (18 Nov): the envelopes became drawn shapes (mseg.h), each a
     string beside its knobs - `envShape`, `vcfShape`, `menvShape` - whose
     points are relative to them. A code from before has none, and its
     envelopes were the old ADSR, which is exactly the shape written here:
     the attack and decay aimed a fifth of their fall past their ends and the
     release 0.2 under silence, with no delay or hold, which plays what the
     old envelope played to the bit (core/tests/pieces/mseg.py). A pass rather
     than reading "no shape" as the old one, so that an empty shape's meaning
     stays free: a new sound's default bends can be chosen by ear later
     without moving a saved one. The upper hand's too, where the code has any
     of that section's own (a B field the lower's would otherwise answer). */
  if (!(v >= 13) && setup.type == Json::Type::Object) {
    static const char16_t* const kOld = u"1;A>p.2;D>p.2;R>a.2";
    for (const char* key : { "envShape", "vcfShape", "menvShape" })
      if (!setup.get(key)) setup.set(key, Json::string(kOld));
    const auto any = [&](std::initializer_list<const char*> keys) {
      for (const char* k : keys) if (setup.get(k)) return true;
      return false;
    };
    if (!setup.get("bEnvShape") && any({ "bAtk", "bDec", "bSus", "bRel" })) setup.set("bEnvShape", Json::string(kOld));
    if (!setup.get("bVcfShape") && any({ "bVcf", "bVcfCut", "bVcfRes", "bVcfTrack", "bVcfEnv", "bVcfAtk", "bVcfDec", "bVcfSus", "bVcfRel" }))
      setup.set("bVcfShape", Json::string(kOld));
  }
  /* 13 -> 14 (22 Nov): each EQ band's frequency moves across the whole
     audible range (the owner: the high shelf would not go to the right). Its
     knob had been a hundred places over a span of the band's own - four
     octaves from 40 Hz for the low shelf, six from 125 Hz for the mid, four
     from 1 kHz for the high shelf - and is now a thousand over 20 Hz to
     20 kHz, the voice filter's cutoff law (eqHz, restore.h). So a stored
     place is turned into the hertz it meant and that into the new law's
     place, unrounded, so it plays the same frequency to the last bit the
     law can carry (core/tests/core_tests.py feeds it every old place). A
     pass rather than a second reading of the number: a 50 would otherwise
     be 160 Hz or 28 Hz depending on nothing it says. An old code that
     leaves a band out meant its middle, 160 Hz, 1 kHz or 4 kHz, which the
     new defaults (301, 567, 767) miss by up to eight cents, so where the
     code has any of the EQ's fields the middle's own place is written; one
     with none has the EQ off and flat, where no frequency is heard. The
     upper hand's only where it has its own: one it lacks is the lower's, as
     restore reads it, and an unusable one stays unusable for the same
     reason. */
  if (!(v >= 14) && setup.type == Json::Type::Object) {
    static const char* const kAt[3] = { "eqLowFreq", "eqMidFreq", "eqHighFreq" };
    static const char* const kAtB[3] = { "bEqLowFreq", "bEqMidFreq", "bEqHighFreq" };
    bool any = false;
    for (const char* k : { "eqLow", "eqLowFreq", "eqMid", "eqMidFreq", "eqMidWidth", "eqHigh", "eqHighFreq", "eqOn",
                           "bEqLow", "bEqLowFreq", "bEqMid", "bEqMidFreq", "bEqMidWidth", "bEqHigh", "bEqHighFreq", "bEqOn" })
      if (setup.get(k)) any = true;
    for (int band = 0; band < 3; ++band) {
      const Json* a = setup.get(kAt[band]);
      const double p = jsToNumber(a);
      if (a && std::isfinite(p)) setup.set(kAt[band], Json::number(eqPlaceOfOldSpan(band, p)));
      else if (any) setup.set(kAt[band], Json::number(eqPlaceOfOldSpan(band, 50)));
      const Json* b = setup.get(kAtB[band]);
      const double q = jsToNumber(b);
      if (b && std::isfinite(q)) setup.set(kAtB[band], Json::number(eqPlaceOfOldSpan(band, q)));
    }
  }
  /* 14 -> 15 (23 Nov): each EQ band has its own switch, and the cuts start
     switched off at 30 Hz and 18 kHz, where switching one on acts at once
     (the owner's, after the band strip's mockup). Until then a cut started
     at its end of the range, 20 Hz or 20 kHz, where it is out, and was in
     anywhere else: so a cut a code had in - its place read as restore reads
     it, the knob's ends held, and away from its end - is switched on and
     keeps its place, and one at its end, or left out, or not a number,
     which restore read as the end it started at, is off. An off cut's
     stored end is taken out rather than kept, so it lands on the new start
     and switching it on does something; it is not heard either way. A pass
     rather than a default read two ways: since 15 a code leaves an off
     switch out, so "no eqCutLowOn" means off, and a cut that was in has to
     say so. The three bands' switches start on and need nothing: a code from
     before them had every band in. The upper hand's only where it has its own
     place: one it lacks is the lower's, place and switch, as restore reads it,
     which was in exactly when the lower's was. */
  if (!(v >= 15) && setup.type == Json::Type::Object) {
    static const char* const kAt[2] = { "eqCutLowFreq", "eqCutHighFreq" };
    static const char* const kOn[2] = { "eqCutLowOn", "eqCutHighOn" };
    static const char* const kAtB[2] = { "bEqCutLowFreq", "bEqCutHighFreq" };
    static const char* const kOnB[2] = { "bEqCutLowOn", "bEqCutHighOn" };
    /* In, as restore and the chain read it: a number held to the knob's ends,
       in hertz on the cutoff's law (capture.h's cutoffHz, written out), and
       past this cut's end by the chain's own test - so a place a hair off
       the end, whose hertz rounds to the end, is out here as it was there. */
    const auto in = [](const Json* at, int cut) {
      const double p = jsToNumber(at);
      if (!at || !std::isfinite(p)) return false;
      const double hz = 20 * std::pow(1000.0, std::fmax(0.0, std::fmin(1000.0, p)) / 1000);
      return cut == 0 ? hz > 20 : hz < 20000;
    };
    for (int cut = 0; cut < 2; ++cut) {
      if (in(setup.get(kAt[cut]), cut)) setup.set(kOn[cut], Json::boolean(true));
      else setup.erase(kAt[cut]);
      if (const Json* b = setup.get(kAtB[cut])) {
        if (in(b, cut)) setup.set(kOnB[cut], Json::boolean(true));
        else { setup.set(kOnB[cut], Json::boolean(false)); setup.erase(kAtB[cut]); }
      }
    }
  }
  /* 15 -> 16 (1 Dec, the owner's, after the Plane prototypes): the Plane has
     a type, Spin, Orbit or Crush, one at a time, and a setup's default is
     Spin at a Mix of nought, which is no Plane. Today's bends - Mirror,
     Radial, the Twist knob, Snap beside any of them, and Each note - are
     played from now on only by the hidden type Custom, which runs them as
     they always ran; Crush is the Snap alone, with its Soft and where it
     acts, the same arithmetic to the bit. So a code from before the type
     that uses them says which: Custom where it has any of Mirror, Radial,
     the Twist knob, a routing on the Twist (left on Spin it would move a
     knob the face no longer shows, though it would still sound), or Each
     note with no Snap (the Picture's push on the Twist, which every type
     keeps, acts on each note there); Crush where it has the Snap and none of
     those; and nothing, the default, where it has none. A pass rather than
     a default read two ways: since 16 a code with a Twist away from nought
     and no type is Spin with a Twist nobody hears, which is a sound of its
     own. Each value read as restore reads it - a menu held to its options,
     a slider to its range - so a value restore would have dropped decides
     nothing. The upper hand's where it has any of its own: its own values,
     else the lower's, as restore reads it, and written only where that
     differs from the lower's, so a hand that was one stays linked. */
  if (!(v >= 16) && setup.type == Json::Type::Object) {
    const auto num = [&](const Json* j) { const double x = jsToNumber(j); return j && std::isfinite(x) ? x : 0.0; };
    const auto menuIn = [](double x, std::initializer_list<double> opts) {
      for (const double o : opts) if (x == o) return x;
      return 0.0;
    };
    const Json* mod = setup.get("mod");
    const bool twistRouted = mod && mod->type == Json::Type::String && mod->s.find(u">gen.twist@") != std::u16string::npos;
    struct Bends { double mirror, limit, twist, snap; bool each; };
    const auto typeOf = [&](const Bends& b) -> const char* {
      if (b.mirror != 0 || b.limit != 0 || b.twist != 0 || twistRouted) return "custom";
      if (b.snap != 0) return "crush";
      return b.each ? "custom" : nullptr;
    };
    const auto each = [](const Json* j) { return j && j->type == Json::Type::String && j->s == u"each"; };
    const Bends a { menuIn(num(setup.get("planeMirror")), { 1, 2, 3 }), menuIn(num(setup.get("planeLimit")), { 1, 2 }),
                    std::fmax(-100.0, std::fmin(100.0, num(setup.get("planeTwist")))),
                    menuIn(num(setup.get("planeSnap")), { 5, 6 }), each(setup.get("planeMode")) };
    const char* typeA = typeOf(a);
    if (typeA) setup.set("planeType", Json::string(std::string_view(typeA)));
    bool ownB = false;
    for (const char* k : { "bMirror", "bLimit", "bTwist", "bSnap", "bPlaneMode" }) if (setup.get(k)) ownB = true;
    if (ownB) {
      const auto pick = [&](const char* k, double av, std::initializer_list<double> opts, bool menu) {
        const Json* j = setup.get(k);
        if (!j || !std::isfinite(jsToNumber(j))) return av;
        return menu ? menuIn(num(j), opts) : std::fmax(-100.0, std::fmin(100.0, num(j)));
      };
      const Json* bm = setup.get("bPlaneMode");
      const Bends b { pick("bMirror", a.mirror, { 1, 2, 3 }, true), pick("bLimit", a.limit, { 1, 2 }, true),
                      pick("bTwist", a.twist, {}, false), pick("bSnap", a.snap, { 5, 6 }, true),
                      bm && bm->type == Json::Type::String ? each(bm) : a.each };
      const char* typeB = typeOf(b);
      const std::string_view nameA = typeA ? typeA : "spin", nameB = typeB ? typeB : "spin";
      if (nameA != nameB) setup.set("bPlaneType", Json::string(nameB));
    }
  }
  /* 16 -> 17 (1 Dec, the free rack's R1, web/docs/free-rack.md): the rack
     became a list of instances. The order - `fxOrder`, one of six orders of
     the phaser, chorus and delay between the fixed Plane, Space and EQ and
     the fixed Reverb - is written as `rack`, and only where it is not
     today's (no `fxOrder`, "pcd", or one restore would not take, which is
     the default); `fxOrder` goes. Every module field and its upper hand's
     twin is renamed to its instance's by the frozen map above, moved as it
     is, so restore reads it as it read it (a pass moves values, it does not
     judge them); its place among the keys kept. The routings' destinations
     that were a module's, in `mod` and `modB`, and the morph's ends' slider
     ids, are renamed likewise; `modSilent` names sources and is untouched.
     A pass rather than reading both names: nothing could tell them apart
     but the version, and a field that is missing means the same in both. */
  if (!(v >= 17) && setup.type == Json::Type::Object) migrateRack16(setup);
  /* Here the code is in its version's names, or 17's if it is older (whose
     defaults it is read by, as it always was: those before 17 are history
     the repository has, and nothing was lost by them before they were
     frozen). Its version's defaults are written in where today's differ
     (A3), and the passes from 18 on go below this, each reading the code
     as complete in the names of the version before it. */
  {
    const int at = v >= 17 ? static_cast<int>(v) : 17;
    const Json* then = frozenDefaultsAt(at);
    const Json* now = frozenDefaultsAt(kSetupVersion);
    if (then && now && at < kSetupVersion) fillFrozenDefaults(setup, *then, *now);
  }
  if (setup.type == Json::Type::Object) setup.set("v", Json::number(kSetupVersion));
  return true;
}

/* The 16 -> 17 pass alone, for a setup in today's names that carries no
   version - a preset as the page writes it, a test's setup - which the
   harnesses bring up to date this way, as a code from before 17 is. */
inline void migrateRack16(Json& setup) {
  if (setup.type != Json::Type::Object) return;
  {
    if (const Json* order = setup.get("fxOrder")) {
      static const char* const kOrders[] = { "pcd", "pdc", "cpd", "cdp", "dpc", "dcp" };
      for (const char* o : kOrders) {
        if (!(order->type == Json::Type::String && order->s == toU16(o)) || std::string_view(o) == "pcd") continue;
        std::u16string rack = u"pl1 sp1 eq1";
        for (const char* c = o; *c; c++) rack += *c == 'p' ? u" ph1" : *c == 'c' ? u" ch1" : u" dl1";
        rack += u" rv1";
        // In fxOrder's place, so the keys stand as they did.
        for (auto& kv : setup.o) if (kv.first == u"fxOrder") { kv.first = u"rack"; kv.second = Json::string(rack); }
      }
      setup.erase("fxOrder");
    }
    for (auto& kv : setup.o) {
      for (const auto& r : kRackRenames16) {
        const std::u16string at = toU16(r.code) + u"1." + toU16(r.param);
        if (*r.a && kv.first == toU16(r.a)) { kv.first = at; break; }
        if (kv.first == toU16(r.b)) { kv.first = at + u".b"; break; }
      }
    }
    for (const char* key : { "mod", "modB" }) {
      const Json* text = setup.get(key);
      if (text && text->type == Json::Type::String && !text->s.empty())
        setup.set(key, Json::string(renameRoutingDests(text->s, rackDestRenamed16)));
    }
    for (const char* key : { "morphA", "morphB" }) {
      const Json* text = setup.get(key);
      if (text && text->type == Json::Type::String) setup.set(key, Json::string(renameMorphIds(text->s, rackMorphRenamed16)));
    }
  }
}

/* A morph end's rack slider written as the field it is (R2): the face names
   one by its control, "dl1-mix", and a setup by its instance's field,
   "dl1.mix", which faceSetupOf turns back. None for any other id. The page's
   rackMorphField. */
inline std::optional<std::u16string> rackMorphField(const std::u16string& id) {
  const std::size_t dash = id.find(u'-');
  if (dash == std::u16string::npos || rackIdOf(std::u16string_view(id).substr(0, dash)).place < 0) return std::nullopt;
  return id.substr(0, dash) + u"." + id.substr(dash + 1);
}

/* The setup as today's face reads it (R1): each instance in the rack under
   the name of the static module its type is, the rack as it is (since R3,
   when the face took any order and its menu of six went), the routings
   under today's names, and the morph's ends naming the face's sliders, the first
   instances' controls since R2 ("pl1-twist") - the binding of the version-17 setup
   onto a face that is still today's seven modules, written once. The core's
   restore reads its face (restore.h's Brain) through it, and until the
   page's own batch so does the page, through its codec (scope_wasm.cpp).
   `rack` stays, for what plays; an instance not in the rack has no field
   here, so the face shows that module at its start, and it plays nothing.
   A field of an instance the rack does not hold is left out. Since R4 only
   the first-made of each type - the lowest number the rack holds of it - is
   under today's names: every further module keeps its instance fields
   ("dl2.mix"), routings ("fx.dl2.mix") and morph ids, which the face reads
   as they are. */
inline Json faceSetupOf(const Json& setup) {
  if (setup.type != Json::Type::Object) return setup;
  const std::vector<RackId> rack = rackEntries(setup.get("rack"));
  const auto inRack = [&](const RackId& id) {
    for (const auto& e : rack) if (e.place == id.place && e.number == id.number) return true;
    return false;
  };
  const auto first = [&](const RackId& id) { return rackFirstMade(rack, id); };
  Json out = Json::object();
  for (const auto& [key, value] : setup.o) {
    if (const auto k = rackKeyOf(key)) {
      if (!inRack(k->id)) continue;
      if (!first(k->id)) { out.set(key, value); continue; }
      const Json& v = value;  // a structured binding is not captured before C++20
      forFaceRenames([&](const RackRename& r) {
        if (toU16(r.code) != toU16(kRackCodes[k->id.place]) || k->param != toU16(r.param)) return;
        if (k->b) out.set(toU16(r.b), v);
        else if (*r.a) out.set(toU16(r.a), v);
      });
      continue;
    }
    /* Today's names in a version-17 setup mean nothing - the pass renamed
       every one it met - so they are dropped here rather than read as the
       face's: a name is read one way. */
    if (key == u"fxOrder" || faceRows().get(key)) continue;
    out.set(key, value);
  }
  const auto destBack = [&](const std::u16string& dest) -> std::optional<std::u16string> {
    const RackDest d = rackDestOf(utf16To8(dest));
    if (d.id.place < 0 || !inRack(d.id) || !first(d.id)) return std::nullopt;
    const std::u16string one = u"fx." + rackIdText(d.id.place, 1) + dest.substr(dest.find(u'.', 3));
    for (const auto& r : kRackDestRenames16) if (one == toU16(r[1])) return toU16(r[0]);
    for (const auto& r : kRackDestSince) if (one == toU16(r[1])) return toU16(r[0]);
    return std::nullopt;
  };
  /* A morph end names sliders, and since R2 the face's rack sliders are its
     instances' controls: a field of an instance in the rack comes back as the
     face's control for it, the first of its type's ("dl1-mix"), where the face
     has one - the page's morphBack, to the character. */
  const auto morphBack = [&](const std::u16string& id) -> std::optional<std::u16string> {
    const auto k = rackKeyOf(id);
    if (!k || k->b || !inRack(k->id) || !first(k->id)) return std::nullopt;
    bool face = k->id.place == kRackPlane && k->param == u"turn";
    forFaceRenames([&](const RackRename& r) {
      if (toU16(r.code) == toU16(kRackCodes[k->id.place]) && k->param == toU16(r.param) && *r.a) face = true;
    });
    if (!face) return std::nullopt;
    return rackIdText(k->id.place, 1) + u"-" + k->param;
  };
  for (const char* key : { "mod", "modB" }) {
    const Json* text = out.get(key);
    if (text && text->type == Json::Type::String && !text->s.empty()) out.set(key, Json::string(renameRoutingDests(text->s, destBack)));
  }
  for (const char* key : { "morphA", "morphB" }) {
    const Json* text = out.get(key);
    if (text && text->type == Json::Type::String) out.set(key, Json::string(renameMorphIds(text->s, morphBack)));
  }
  return out;
}

// decodeSetup: nothing for a code that does not read, `throws` for one the
// page's migration throws on, and otherwise the setup brought up to date.
struct DecodedSetup {
  enum class Kind { Unreadable, Throws, Read } kind = Kind::Unreadable;
  Json setup;
};
// The code as the page's string holds it, UTF-16 (stage 5e: the page hands
// its codes over as they are). A code is base64, so anything past Latin-1 in
// it makes it unreadable however it crosses; this saves the round trip.
inline DecodedSetup decodeSetup(const std::u16string& code) {
  DecodedSetup out;
  const auto text = atob(jsTrim(code));
  if (!text) return out;
  auto parsed = jsonParse(*text);
  if (!parsed) return out;
  // A code that reads as null is one the page cannot load: its decode hands
  // back null, which is what it says for a code that does not read at all.
  if (parsed->type == Json::Type::Null) return out;
  out.setup = std::move(*parsed);
  out.kind = migrateSetup(out.setup) ? DecodedSetup::Kind::Read : DecodedSetup::Kind::Throws;
  return out;
}
inline DecodedSetup decodeSetup(std::string_view code) { return decodeSetup(utf8To16(code)); }

}  // namespace scope
