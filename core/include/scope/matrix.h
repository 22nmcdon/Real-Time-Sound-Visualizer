// The modulation matrix, ported from web/scope.html: sources and destinations
// registered by id, routings between them with a depth each, the reach a
// picture source may move a destination and the one total the loop may push
// into it, the fades that ease a routing in when it arrives and out when it
// leaves and ease the stepped sources through their envelopes, the events
// fired once a frame, the picture's destinations summed once a frame, and the
// routes compiled for the generator, read and faded once a block.
//
// It is held to what the page's own functions answered by core/tests/core_tests.py, which drives
// both through the same routings, values and times and compares the routes,
// the events and the picture's offsets each frame.
//
// What differs from the page, and why, so nobody goes looking:
//
// - The page reads `performance.now()` wherever it needs the time. Here the
//   time is handed in - to `frame` and `routes` - so a block knows when it is
//   and two runs of the same thing agree.
// - The page keeps a routing's fades and its events by the routing OBJECT: a
//   preset's load makes new objects, and an edit keeps the old one. Here each
//   routing carries a serial number, given when it is made and kept through an
//   edit, which is the same thing said with a number.
// - The page asks `layersOn()` of the keyboard and `midi.strikesBy` for the
//   notes struck per layer; here the brain hands both over (`setLayered`,
//   `setStrikes`).
// - What only the page's panel reads - the fade's last ramp, for the dot on
//   the drawing - is not kept.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <functional>
#include <limits>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include "scope/generator.h"
#include "scope/text.h"

namespace scope {

// A source as the matrix sees it. The flags are the page's: an event source
// counts hits rather than holding a level, a picture source closes the loop,
// a stepped source moves only when a note does, `reach` is the most of a
// destination's span a source may move it (nought for no limit), and `index`
// is an LFO the per-sample loop reads for itself.
class ModSource {
 public:
  explicit ModSource(std::string sourceId) : id(std::move(sourceId)) {}
  virtual ~ModSource() = default;
  virtual double value() const = 0;
  virtual int count() const { return 0; }
  // Whether it is the picture's, asked each time: the page's is a getter for a
  // source whose answer depends on what it watches or hears.
  virtual bool picture() const { return fromPicture; }
  /* What it gives one layer's sound, for a source that answers per layer
     (`perLayered`: the stage's reads, while each layer has a picture of its
     own) - the page's optional `perLayer`. Asked only while the matrix is
     told the layers have pictures; anything else is its value. */
  virtual double perLayer(int layer) const { (void)layer; return value(); }
  std::string id;
  bool event = false, fromPicture = false, stepped = false, reachVaries = false, perLayered = false;
  double reach = 0;
  int index = -1;
};

enum class DestKind { Audio, Visual, Event };

// A destination: one of the generator's slots, a property of the picture
// written as an offset once a frame, or something struck.
struct ModDest {
  std::string id;
  DestKind kind = DestKind::Audio;
  int slot = 0;
  bool unipolar = false;
  double span = 0, min = 0, max = 0;
  std::function<double()> base;
  std::function<void(double)> set;
  std::function<void(double)> fire;
};

// GEN_DESTS: the generator's destinations, each on its slot of the routings'
// accumulator. Amplitude only ever ducks. The drawings' seven (the figure's
// detail, the solid's spin rate, perspective and three spins, and the
// pendulums' energy) went in G2, and their slots with nothing on them.
inline std::vector<ModDest> genDests() {
  std::vector<ModDest> out;
  const auto add = [&](std::string id, int at, bool unipolar = false) {
    ModDest d;
    d.id = std::move(id); d.slot = at; d.unipolar = unipolar;
    out.push_back(std::move(d));
  };
  add("gen.freq", slot::Freq); add("gen.amp", slot::Amp, true); add("gen.phase", slot::Phase);
  add("gen.ratio", slot::Ratio);
  for (int k = 0; k < 9; k++) add("gen.bar" + std::to_string(k), slot::Drawbar + k);
  add("gen.morph", slot::Morph);
  add("gen.fm", slot::Fm); add("gen.sync", slot::Sync); add("gen.drive", slot::Drive); add("gen.fold", slot::Fold);
  add("gen.vcf", slot::Vcf);
  add("gen.width", slot::Width); add("gen.table", slot::Table);
  add("gen.bend", slot::Bend); add("gen.bendAt", slot::BendAt);
  /* The eleven that were a module's - gen.radius, gen.twist, gen.turn,
     gen.echo, gen.echoTime, gen.delayTone, gen.phaser, gen.reverb and its
     size and tone, gen.spaceTurn - are the rack's instances' since R1
     (rackDests, below), and a code's are renamed by setup.h's version-17
     pass. */
  return out;
}

/* The rack's destinations (free-rack R1): each instance's, "fx.<id>.<param>",
   on its place's slots, for the instances a rack holds - given as (place,
   number) - so a routing to an instance the rack does not hold reaches
   nothing, as one to any destination not registered. The params a type
   takes a routing on are kRackDestParamNames' (setup.h's kRackDestParams). */
inline constexpr const char* kRackDestParamNames[kRackPlaces][4] = {
  { "radius", "twist", "turn", nullptr }, { "turn", nullptr, nullptr, nullptr }, { nullptr, nullptr, nullptr, nullptr },
  { "mix", nullptr, nullptr, nullptr }, { nullptr, nullptr, nullptr, nullptr }, { "mix", "time", "tone", nullptr },
  { "mix", "size", "tone", nullptr }, { "mix", "speed", nullptr, nullptr },
};
inline std::string rackInstanceId(int place, int number) { return std::string(kRackCodes[place]) + std::to_string(number); }
/* An instance the rack holds, with the engine's slot it stands in (R4,
   setup.h's rackSlotsOf): its destinations are that slot's. */
struct RackPlaced { int place = 0, number = 1, slot = 0; };
inline std::vector<ModDest> rackDests(const std::vector<RackPlaced>& instances) {
  std::vector<ModDest> out;
  for (const auto& in : instances) {
    if (in.slot < 0 || in.slot >= kRackSlots) continue;
    for (int k = 0; k < 4; k++) {
      const char* param = kRackDestParamNames[in.place][k];
      if (!param) continue;
      ModDest d;
      d.id = "fx." + rackInstanceId(in.place, in.number) + "." + param;
      d.slot = slot::rack(in.slot, k);
      out.push_back(std::move(d));
    }
  }
  return out;
}
// Today's seven, as a rack with no `rack` field holds them, each in its type's slot (not the Rotary: kRackToday).
inline std::vector<RackPlaced> rackDefaultInstances() {
  std::vector<RackPlaced> out;
  for (int p = 0; p < kRackToday; p++) out.push_back({ p, 1, p });
  return out;
}

// A routing: a source, a destination and a depth. The serial is the page's
// object identity - new for a new routing or a preset's, kept through an edit.
// `amountB` is the upper hand's own depth (G6, the hands), where it has one:
// on a control of a section each hand has its own of, the lower hand's is
// `amount` and the upper's this; none is the upper at the lower's, which is
// what every routing meant before G6 (the page's routingDepthB).
struct Routing {
  std::string sourceId, destId;
  double amount = 0;
  long serial = 0;
  std::optional<double> amountB;
  std::string key() const { return sourceId + ">" + destId; }  // routeKey
  double depthB() const { return amountB ? *amountB : amount; }
};

enum class FadeMode { Off, In, Out, Both };

// One layer's envelope, as the page's `fade.envs` holds it.
struct FadeEnvelope {
  double delay = 0, attack = 2, attackMid = 0.5, decay = 0.5, decayMid = 0.5, sustain = 1;
  double release = 2, releaseMid = 0.5;
  bool restart = false, loop = false;
};

// What `setFadeEnvelope` is handed: any of the envelope's numbers, and the
// names a fade stored before the envelope had (seconds for both, in and out).
struct FadePart {
  std::optional<double> delay, attack, attackMid, decay, decayMid, sustain, release, releaseMid;
  std::optional<double> seconds, inSeconds, outSeconds, inMid, outMid;
  std::optional<bool> restart, loop;
};

constexpr double kLoopTotal = 0.5;  // LOOP_TOTAL
inline double clampLoop(double v) { return std::fmax(-kLoopTotal, std::fmin(kLoopTotal, v)); }

// routingAllowed: an event reaches only an event, and never from the picture.
inline bool routingAllowed(const ModSource* source, const ModDest* dest) {
  if (!source || !dest) return false;
  if (source->event != (dest->kind == DestKind::Event)) return false;
  if (source->event && source->picture()) return false;
  return true;
}

// The picture stage's routes (P3), STAGE_BUNDLES: each read on the controls
// it pushes, at a weight the one Picture amount scales. They are not the
// setup's routings - nothing stores them and no fade eases them - but they are
// heard as routings are, from picture sources, so the loop's bounds hold.
/* `rooted`: the route's depth follows the square root of the amount, not
   the amount (18 Dec, the loop rule's "Graded"). The fold is a gentle
   saturation below a twelfth of its travel and folds above it, so a push
   in proportion to the amount did little for the first half of the knob
   and most of its work in the last fifth: on Harmonic tone's held chord the
   last tenth moved the sound nine times as far as the first, and a lane
   drawn from 0 to 100 was quiet and then sudden. Under the root each tenth
   moves it about as far as the next (core/tests/pieces/picturegrade.py).
   The other routes' laws are near straight already, and stay in proportion;
   rooting them too bent Slow pad, which Memory moves, the other way. Both
   ends are where they were: nothing at nought, the same top at 100. A square
   root and not a power, because std::sqrt and the page's Math.sqrt are both
   exactly rounded, so the page's copy of the routes is the core's to the bit. */
struct StageBundle { const char* source; const char* dest; double weight; bool rooted; };
inline constexpr StageBundle kStageBundles[] = {
  { "stage.glow", "gen.fold", 0.5, true },
  /* A module's push names its type and param, "fx.@<code>.<param>", and
     lands on the first-made instance of the type the rack holds - the lowest
     number (free-rack decision 4) - or, with none, on nothing (Matrix::setRack). */
  { "stage.motion", "fx.@dl.mix", 0.5, false },
  /* Memory pushes nothing on the Plane (2 Dec, the owner's). Until then it
     pushed the Plane's old Twist at 0.3, on every sound with a Picture
     amount, so the twist stage - oversampled, and 31 samples (about 0.65 ms
     at 48 kHz) late - ran on nearly every sound there was, every Breathing
     preset among them, and since the Plane's types (1 Dec) acted before the
     type in all of them. Without it, a sound bends on the Plane only where
     its own settings or a routing ask. A Breathing sound is still 31 samples
     late, not on time: Glow's push on the fold switches the voice's shaper
     in, oversampled as the twist was, and that half of the 62 it had stays.
     It changed every sound with a Picture amount: Memory's figure
     is no longer turned at its rim, only phased (the two pushes below). The
     twist's slot is still every type's, for an older setup's routing on it
     (plane.h's shapeSet). */
  { "stage.memory", "gen.phase", 0.3, false },
  { "stage.memory", "fx.@ph.mix", 0.3, false },
};
// stageDepth: a route's depth at a Picture amount (nought to one).
inline double stageDepth(const StageBundle& b, double amount) { return b.weight * (b.rooted ? std::sqrt(amount) : amount); }
inline bool isStageKey(const std::string& key) { return key.rfind("stage.", 0) == 0; }

// routingAmount: a picture source's depth, held within its reach.
inline double routingAmount(const ModSource* source, double amount) {
  if (!source || !(source->reach > 0)) return amount;
  return std::fmax(-source->reach, std::fmin(source->reach, amount));
}

/* fadeTravel: how far along its stretch a fade is at a share t of its time,
   on the drawn envelopes' one bend law (18 Nov, the owner's; mseg_shape.h):
   a one-pole aimed past its end, the aim chosen so half the time gives the
   stored midpoint - k = 2 ln(mid / (1 - mid)), and the travel
   (1 - e^-kt) / (1 - e^-k), straight at a midpoint of a half. Until then a
   power of t (t^(ln mid / ln 0.5)), which met the same midpoint but started
   a quick curve vertical and a slow one flat, and drew a bend unlike the
   envelopes' at the same number - up to 0.06 of the fall at 0.9. A fade at
   its default midpoints, a half, is straight either way and has not moved. */
inline double fadeTravel(double t, double mid) {
  if (t >= 1) return 1;
  if (t <= 0) return 0;
  const double k = 2 * std::log(mid / (1 - mid));
  if (std::fabs(k) < 1e-9) return t;
  return (1 - std::exp(-k * t)) / (1 - std::exp(-k));
}

class Matrix {
 public:
  Matrix() {
    for (auto& d : genDests()) registerDest(std::move(d));
    setRack(rackDefaultInstances());
    routes_.reserve(64);
  }

  // --- what there is ----------------------------------------------------------

  void registerSource(ModSource* source) {
    sources_[source->id] = source;
  }
  void unregisterSource(const std::string& id) { sources_.erase(id); }
  void registerDest(ModDest dest) {
    const auto at = destIndex_.find(dest.id);
    if (at != destIndex_.end()) { dests_[at->second] = std::move(dest); return; }
    destIndex_[dest.id] = dests_.size();
    dests_.push_back(std::move(dest));
  }
  const std::vector<ModDest>& dests() const { return dests_; }
  /* The rack the routings reach (free-rack R1), as (place, number) for each
     instance it holds, and since R4 its slot: the destinations of the last
     rack go and this one's come, and the Picture's pushes land on the
     first-made of each type, so they move to the next when it is deleted, or
     to nothing. Done where a setup loads or the rack's modules change, never
     per sample: it makes strings. */
  void setRack(const std::vector<RackPlaced>& instances) {
    std::vector<ModDest> kept;
    for (auto& d : dests_) if (d.id.rfind("fx.", 0) != 0) kept.push_back(std::move(d));
    dests_ = std::move(kept);
    destIndex_.clear();
    for (std::size_t i = 0; i < dests_.size(); ++i) destIndex_[dests_[i].id] = i;
    for (auto& d : rackDests(instances)) registerDest(std::move(d));
    for (std::size_t i = 0; i < std::size(kStageBundles); ++i) {
      std::string dest = kStageBundles[i].dest;
      if (dest.rfind("fx.@", 0) == 0) {
        const std::string code = dest.substr(4, 2), param = dest.substr(7);
        int first = 0, place = -1;
        for (const auto& in : instances)
          if (code == kRackCodes[in.place] && (first == 0 || in.number < first)) { first = in.number; place = in.place; }
        dest = place < 0 ? std::string() : "fx." + rackInstanceId(place, first) + "." + param;
      }
      stageDest_[i] = std::move(dest);
      if (i < stage_.size()) stage_[i].destId = stageDest_[i];
    }
    gateSeen_.clear();
    dirty_ = true;
  }
  /* The routes compiled now if anything changed, rather than at the next
     block's top (R4: a rack edit's, so what compiling makes is the edit's). */
  void compileNow() { if (dirty_) compile(); }
  // Where a Picture push lands now: its bundle's destination, resolved (setRack).
  const std::string& stageDest(std::size_t i) const { return stageDest_[i]; }

  // --- the routings -------------------------------------------------------------

  const std::vector<Routing>& routings() const { return routings_; }
  void add(std::string sourceId, std::string destId, double amount) {
    routings_.push_back({ std::move(sourceId), std::move(destId), amount, ++serial_, std::nullopt });
    touch();
  }
  void remove(std::string_view sourceId, std::string_view destId) {
    routings_.erase(std::remove_if(routings_.begin(), routings_.end(), [&](const Routing& r) {
      return r.sourceId == sourceId && r.destId == destId;
    }), routings_.end());
    touch();
  }
  // An edit keeps the routing, as the page's object is kept.
  void setAmount(std::string_view sourceId, std::string_view destId, double amount) {
    for (auto& r : routings_) {
      if (r.sourceId == sourceId && r.destId == destId) { r.amount = amount; break; }
    }
    touch();
  }
  // The upper hand's own depth on a routing (G6), as the page sets `amountB`.
  void setAmountB(std::string_view sourceId, std::string_view destId, double amount) {
    for (auto& r : routings_) {
      if (r.sourceId == sourceId && r.destId == destId) { r.amountB = amount; break; }
    }
    touch();
  }
  // The page's list after an edit there - one added, dropped or given a new
  // depth - as the list now stands. A routing that was already there keeps
  // what it was, its serial among it, as the page's object is kept. The
  // page's list never names a pair twice, since adding one already there
  // only sets its depth; one that did would be two routings with one serial.
  void setRoutings(const std::vector<Routing>& list) {
    std::vector<Routing> next;
    for (const auto& r : list) {
      const auto had = std::find_if(routings_.begin(), routings_.end(), [&](const Routing& o) {
        return o.sourceId == r.sourceId && o.destId == r.destId;
      });
      next.push_back({ r.sourceId, r.destId, r.amount, had != routings_.end() ? had->serial : ++serial_, r.amountB });
    }
    routings_ = std::move(next);
    touch();
  }
  // A preset's routings: every one new, and landed - whole at once, whatever
  // the fade (the page's restore calls fadeLand).
  void load(const std::vector<Routing>& list) {
    routings_.clear();
    for (const auto& r : list) routings_.push_back({ r.sourceId, r.destId, r.amount, ++serial_, r.amountB });
    touch();
    land();
  }

  // --- a silence (Routings' switch, G5a; stored since G5b) ----------------------
  // The page's `held`: the routings of the sources Routings has silenced, out
  // of what the matrix hears and kept with where each stood in the whole list,
  // so a setup or a project saved with a source silent keeps its routings.
  // The matrix's own work never reads them, as the page's lifted functions
  // never do (core/tests/tools/matrix_js.mjs): what it hears is routings_.
  struct Held { Routing routing; std::size_t at; };
  // silentIds: a setup's `modSilent` - ids joined by commas, an empty part naming nothing.
  static std::vector<std::string> silentIds(std::string_view text) {
    std::vector<std::string> out;
    std::size_t at = 0;
    while (at <= text.size()) {
      const std::size_t end = std::min(text.find(',', at), text.size());
      if (end > at) out.emplace_back(text.substr(at, end - at));
      if (end >= text.size()) break;
      at = end + 1;
    }
    return out;
  }
  // Every routing, heard and held, and the sources silenced: the heard to
  // the matrix (as a setup's, every one new, or as an edit's, each kept that
  // was there), the rest held. silenceSource in turn: a source silenced
  // twice, or with nothing in the list, is not silenced.
  void keep(const std::vector<Routing>& kept, const std::vector<std::string>& ids, bool fresh) {
    held_.clear();
    silent_.clear();
    for (const auto& id : ids) {
      if (std::find(silent_.begin(), silent_.end(), id) != silent_.end()) continue;
      if (std::none_of(kept.begin(), kept.end(), [&](const Routing& r) { return r.sourceId == id; })) continue;
      silent_.push_back(id);
    }
    std::vector<Routing> heard;
    for (std::size_t i = 0; i < kept.size(); ++i) {
      if (silenced(kept[i].sourceId)) held_.push_back({ kept[i], i }); else heard.push_back(kept[i]);
    }
    if (fresh) load(heard); else setRoutings(heard);
  }
  bool silenced(std::string_view id) const {
    return std::find(silent_.begin(), silent_.end(), id) != silent_.end();
  }
  const std::vector<std::string>& silent() const { return silent_; }
  // routingsKept: the heard with each held one put back where it stood.
  std::vector<Routing> kept() const {
    std::vector<Routing> out = routings_;
    std::vector<Held> all = held_;
    std::stable_sort(all.begin(), all.end(), [](const Held& a, const Held& b) { return a.at < b.at; });
    for (const auto& h : all) out.insert(out.begin() + static_cast<std::ptrdiff_t>(std::min(h.at, out.size())), h.routing);
    return out;
  }

  // touchRoutings: stored within reach, except for a source whose reach
  // depends on what is playing, which keeps what was asked.
  void touch() {
    dirty_ = true;
    touches_++;
    for (auto& r : routings_) {
      const ModSource* s = source(r.sourceId);
      if (s && s->reach > 0 && !s->reachVaries) {
        r.amount = routingAmount(s, r.amount);
        if (r.amountB) r.amountB = routingAmount(s, *r.amountB);
      }
    }
    // A fade holds the page's routing object itself, so a depth changed since
    // the last frame is the depth that fades out if the routing goes before
    // the next one. Here the fade holds a copy, brought up to date by serial.
    for (auto& g : gains_) {
      for (const auto& r : routings_) if (r.serial == g.routing.serial) { g.routing.amount = r.amount; g.routing.amountB = r.amountB; break; }
    }
  }

  // encodeRoutings: "src>dest@0.400;..." with three places.
  static std::string encode(const std::vector<Routing>& list) {
    std::string out;
    for (const auto& r : list) {
      if (!out.empty()) out += ";";
      out += r.sourceId + ">" + r.destId + "@" + jsToFixed(r.amount, 3);
    }
    return out;
  }
  /* encodeRoutingsB (G6): the upper hand's own depths, in `mod`'s grammar, as
     the setup's `modB` keeps them: only the routings that have one. */
  static std::string encodeB(const std::vector<Routing>& list) {
    std::string out;
    for (const auto& r : list) {
      if (!r.amountB) continue;
      if (!out.empty()) out += ";";
      out += r.sourceId + ">" + r.destId + "@" + jsToFixed(*r.amountB, 3);
    }
    return out;
  }
  // applyRoutingsB: `modB` onto the list `mod` made, each to the first routing of its pair with none yet.
  static void applyB(std::vector<Routing>& list, std::string_view text) {
    for (const auto& b : decode(text)) {
      for (auto& r : list) {
        if (r.sourceId != b.sourceId || r.destId != b.destId) continue;
        if (!r.amountB) r.amountB = b.amount;
        break;
      }
    }
  }
  // decodeRoutings: each part `src>dest@amount`, anything else skipped.
  static std::vector<Routing> decode(std::string_view text) {
    std::vector<Routing> out;
    std::size_t at = 0;
    while (at <= text.size()) {
      const std::size_t end = std::min(text.find(';', at), text.size());
      std::string_view part = text.substr(at, end - at);
      while (!part.empty() && isSpace(part.front())) part.remove_prefix(1);
      while (!part.empty() && isSpace(part.back())) part.remove_suffix(1);
      const std::size_t gt = part.find('>');
      const std::size_t atSign = gt == std::string_view::npos ? gt : part.find('@', gt + 1);
      if (gt != std::string_view::npos && gt > 0 && atSign != std::string_view::npos && atSign > gt + 1
          && part.substr(0, gt).find('>') == std::string_view::npos
          && part.substr(gt + 1, atSign - gt - 1).find('@') == std::string_view::npos
          && isAmount(part.substr(atSign + 1))) {
        out.push_back({ std::string(part.substr(0, gt)), std::string(part.substr(gt + 1, atSign - gt - 1)),
                        jsNumber(part.substr(atSign + 1)), 0, std::nullopt });
      }
      if (end >= text.size()) break;
      at = end + 1;
    }
    return out;
  }

  // --- the fades ----------------------------------------------------------------

  // setFade: a new mode starts from where things are - every routing fully
  // on, nothing left fading. A time is both the attack and the release.
  void setFade(FadeMode mode, std::optional<double> seconds = std::nullopt) {
    if (seconds) {
      FadePart p;
      p.seconds = seconds;
      setFadeEnvelope(p, 0);
      setFadeEnvelope(p, 1);
    }
    if (mode != mode_) {
      mode_ = mode;
      stepFade_.clear();
      last_ = {};
      settle();
    }
  }
  FadeMode fadeMode() const { return mode_; }

  // fadeLand: a sound loaded lands (the owner's call, 11 Nov). Every routing
  // in it whole at once, every one the last sound had and this has not gone
  // with no ghost to fade out; the stepped sources left where they are, since
  // a load does not move a held note. Until then a preset's routings faded in
  // over the fade's attack, and playing straight after a switch was playing
  // a sound that was neither.
  void land() {
    if (mode_ == FadeMode::Off) return;
    settle();
  }

  // setFadeEnvelope: each number clamped, the old names taken as the new.
  void setFadeEnvelope(const FadePart& part, int layer = 0) {
    FadeEnvelope& env = envs_[layer == 1 ? 1 : 0];
    FadePart p = part;
    if (p.seconds) {
      if (!p.attack) p.attack = p.seconds;
      if (!p.release) p.release = p.seconds;
    }
    if (p.inSeconds && !p.attack) p.attack = p.inSeconds;
    if (p.outSeconds && !p.release) p.release = p.outSeconds;
    if (p.inMid && !p.attackMid) p.attackMid = p.inMid;
    if (p.outMid && !p.releaseMid) p.releaseMid = p.outMid;
    const auto within = [](const std::optional<double>& v, double lo, double hi, double dflt) {
      return v && std::isfinite(*v) ? std::fmax(lo, std::fmin(hi, *v)) : dflt;
    };
    env.delay = within(p.delay, 0, kDelayMax, env.delay);
    env.attack = within(p.attack, kFadeMin, kFadeMax, env.attack);
    env.decay = within(p.decay, kFadeMin, kFadeMax, env.decay);
    env.release = within(p.release, kFadeMin, kFadeMax, env.release);
    env.sustain = within(p.sustain, 0, 1, env.sustain);
    env.attackMid = within(p.attackMid, kBendMin, kBendMax, env.attackMid);
    env.decayMid = within(p.decayMid, kBendMin, kBendMax, env.decayMid);
    env.releaseMid = within(p.releaseMid, kBendMin, kBendMax, env.releaseMid);
    if (p.restart) env.restart = *p.restart;
    if (p.loop) env.loop = *p.loop;
  }
  const FadeEnvelope& fadeEnvelope(int layer) const { return envs_[layer == 1 ? 1 : 0]; }

  // The time, for what is asked between frames: the page reads its clock
  // wherever it is asked, and how much is heard depends on it.
  void setTime(double now) { now_ = now; }
  void setLayered(bool on) { layered_ = on; }
  // Whether each layer has a picture of its own this block (layerPictures.live).
  void setLayerPictures(bool on) { pictured_ = on; }
  void setStrikes(std::array<int, 2> strikes) { strikes_ = strikes; }

  // fadeGain: how much of a routing is on, for one layer. The stage's are
  // always all on: they are not made or dropped, so there is nothing to ease.
  double fadeGain(const std::string& key, int layer = 0) const {
    if (mode_ == FadeMode::Off || isStageKey(key)) return 1;
    const Gain* entry = gain(key);
    if (!entry) return fadesIn() ? 0 : 1;
    return rampAt(entry->ramps[static_cast<std::size_t>(layer)], now_);
  }

  /* Where the fade drawing's dot is on a layer (5b), as the page's
     fadeDotStep reads fade.last: the stage (-1 none, 0 delay, 1 attack,
     2 peak, 3 decay, 4 sustain, 5 release, 6 rest), how far along it, and
     the level. The ramp or gate is looked up again by its key, since the
     page's fade.last is the object itself and sees it change; one gone
     (a ghost arrived, a source forgotten) is read as it last stood. */
  struct Dot { int stage = -1; double t = 0, level = 0; };
  Dot dot(int layer) const {
    const Last& last = last_[layer == 1 ? 1 : 0];
    if (mode_ == FadeMode::Off || last.kind == Last::Kind::None) return {};
    const std::size_t k = layer == 1 ? 1 : 0;
    if (last.kind == Last::Kind::Gate) {
      const auto found = stepFade_.find(last.key);
      return gateDot(found != stepFade_.end() ? found->second.gates[k] : last.gate);
    }
    const Gain* entry = gain(last.key);
    const Ramp& ramp = entry ? entry->ramps[k] : last.ramp;
    const double t = (now_ - ramp.at) / rampMs(ramp), level = rampAt(ramp, now_);
    if (ramp.arriving) return t < 1 ? Dot { 1, t, level } : Dot { 2, 1, level };
    return t < 1 ? Dot { 5, t, level } : Dot { 6, 1, 0 };
  }
  /* Each routing's gain as it stands, in the order the page's Map has them,
     ghosts fading out among them: the key, each layer's gain, the routing,
     and whether it is in the setup (5b, what the face's fadeGain and
     routingsHeard read). */
  template <class F> void eachGain(F f) const {
    for (const auto& g : gains_) f(g.key, rampAt(g.ramps[0], now_), rampAt(g.ramps[1], now_), g.routing, inSetup(g.key));
  }

  // routingsHeard: the routings in the setup, the stage's, and those fading out.
  const std::vector<Routing>& heard() const {
    if ((!fadesOut() || gains_.empty()) && stage_.empty()) return routings_;
    heard_ = routings_;
    heard_.insert(heard_.end(), stage_.begin(), stage_.end());
    if (!fadesOut() || gains_.empty()) return heard_;
    for (const auto& g : gains_) {
      if (inSetup(g.key)) continue;
      bool sounding = false;
      for (const auto& ramp : g.ramps) if (ramp.to > 0 || !rampDone(ramp, now_)) sounding = true;
      if (sounding) heard_.push_back(g.routing);
    }
    return heard_;
  }
  std::size_t fading() const { return gains_.size(); }
  /* routedFrom: whether any routing heard at `now` comes from a source whose
     id starts with `prefix` - what the hearing asks before it listens. The
     walk of `heard` without its copy, so the audio thread can ask it every
     step, and at a time of its own rather than the last frame's. */
  bool routedFrom(std::string_view prefix, double now) const {
    const auto from = [&](const Routing& r) { return r.sourceId.compare(0, prefix.size(), prefix) == 0; };
    for (const auto& r : routings_) if (from(r)) return true;
    for (const auto& r : stage_) if (from(r)) return true;
    if (!fadesOut()) return false;
    for (const auto& g : gains_) {
      if (inSetup(g.key) || !from(g.routing)) continue;
      for (const auto& ramp : g.ramps) if (ramp.to > 0 || !rampDone(ramp, now)) return true;
    }
    return false;
  }

  // stageRoutings: the stage's routes at each hand's Picture amount (nought
  // to one; G6), made again only when one changes, the upper hand's its own
  // depth while the two differ, and none while both are nought.
  void setStageAmount(double amount, double amountB) {
    if (amount == stageAt_ && amountB == stageAtB_) return;
    stageAt_ = amount;
    stageAtB_ = amountB;
    /* Only the depths moved, as a wheel or a pedal moves them many times a
       second: the five routes as they stand and the compiled ones with
       them, so a step of the amount on the audio thread makes no strings
       and compiles nothing. The page makes its routings afresh and
       compiles them, which gives the same routes; parity's `wheel` runs
       hold the two together. Made and dropped as before when the amounts
       arrive at nought or leave it. */
    if ((amount > 0 || amountB > 0) && !stage_.empty()) {
      for (std::size_t i = 0; i < stage_.size(); ++i) {
        stage_[i].amount = stageDepth(kStageBundles[i], amount);
        if (amountB != amount) stage_[i].amountB = stageDepth(kStageBundles[i], amountB); else stage_[i].amountB.reset();
      }
      if (stageGate_) { dirty_ = true; return; }  // the gate's zeros are made where the routes are compiled
      if (dirty_) return;  // compiled from these at the next block anyway
      for (auto& c : compiled_) {
        if (c.parts.empty()) continue;
        bool perHand = false;
        for (auto& part : c.parts) {
          if (part.stage >= 0) {
            const Routing& r = stage_[static_cast<std::size_t>(part.stage)];
            part.amount = routingAmount(part.source, r.amount);
            part.amountB = routingAmount(part.source, r.depthB());
          }
          if (part.amountB != part.amount) perHand = true;
        }
        c.perHand = perHand;
      }
      return;
    }
    stage_.clear();
    if (amount > 0 || amountB > 0) {
      long serial = 0;
      for (const auto& b : kStageBundles) {
        Routing r { b.source, stageDest_[stage_.size()], stageDepth(b, amount), --serial, std::nullopt };
        if (amountB != amount) r.amountB = stageDepth(b, amountB);
        stage_.push_back(std::move(r));
      }
    }
    dirty_ = true;
  }
  void setStageAmount(double amount) { setStageAmount(amount, amount); }

  /* Off means off - a render's question, not the instrument's (the picture
     reach audit, web/docs/listening/off-means-off/). `gate` answers, for a
     destination the Picture amount pushes, which hands' modules are switched
     off: 1 the lower's, 2 the upper's, 3 both. While one is given, the
     stage's push onto a hand whose module is off is ignored, and onto a
     module off in both hands is not routed at all, so the stage does not
     run. Nothing in the instrument sets it: core/tests/tools/render_cpp.cpp's
     `offmeansoff` does, and with none given every route is what it was.
     `regate` asks it again, once a block, and compiles again only when an
     answer changed. */
  void setStageGate(std::function<int(const std::string&)> gate) {
    stageGate_ = std::move(gate);
    gateSeen_.clear();
    dirty_ = true;
  }
  void regate() {
    if (!stageGate_) return;
    std::vector<int> now;
    for (const auto& d : stageDest_) now.push_back(stageGate_(d));
    if (now != gateSeen_) { gateSeen_ = std::move(now); dirty_ = true; }
  }
  const std::vector<Routing>& stage() const { return stage_; }
  // How many times the routings have been touched, for a harness to read.
  int touches() const { return touches_; }
  bool dirty() const { return dirty_; }

  // --- once a frame ---------------------------------------------------------------

  // fadeStep, fireEvents and the picture's destinations, in the page's order.
  void frame(double now) {
    now_ = now;
    fadeStep();
    fireEvents();
    applyVisual();
  }

  // --- once a block ---------------------------------------------------------------

  // workletRoutes: compiled if anything changed, each held source read, each
  // depth at its fade - the routes as the generator takes them.
  const std::vector<Route>& routes(double now) {
    now_ = now;
    if (dirty_) compile();
    const bool layered = mode_ != FadeMode::Off && layered_;
    routes_.clear();
    for (auto& c : compiled_) {
      Route r;
      r.index = c.index;
      /* Layer B's held value when B has its own depths, or while each layer
         has a picture of its own and the source answers per layer - which a
         loop route always does, as the page's combined source has `perLayer`. */
      if (c.index < 0 && c.parts.empty()) {
        c.held = sourceNow(*c.source, 0);
        c.heldB = layered || (pictured_ && c.source->perLayered) ? sourceNow(*c.source, 1) : c.held;
      } else if (c.index < 0) {
        c.held = loopValue(c, 0);
        // B's own while a part has a depth of its own on the upper hand (G6).
        c.heldB = layered || pictured_ || c.perHand ? loopValue(c, 1) : c.held;
      }
      // B's depth is A's, worked out as it always was, unless the routing has its own (G6).
      c.amount = c.loop ? c.full : c.full * fadeGain(c.key, 0);
      c.amountB = c.loop ? c.amount : c.fullB * fadeGain(c.key, layered ? 1 : 0);
      r.held = c.index < 0 ? c.held : 0;
      r.heldB = c.index < 0 ? c.heldB : 0;
      r.slot = c.slot;
      r.amount = c.amount;
      r.amountB = c.amountB;
      r.unipolar = c.unipolar;
      r.loop = c.loop;
      /* Which hands the route can move (Route::reachA says why): by its
         depths before the fade, which walks them in time and must not switch
         a stage in and out as it does; a loop route by its parts', each
         hand's Picture amount among them, read here since a move of the
         amount rewrites them in place. */
      if (c.loop) {
        r.reachA = r.reachB = false;
        for (const auto& part : c.parts) {
          r.reachA = r.reachA || part.amount != 0;
          r.reachB = r.reachB || part.amountB != 0;
        }
      } else {
        r.reachA = c.full != 0;
        r.reachB = c.fullB != 0;
      }
      routes_.push_back(r);
    }
    return routes_;
  }

  // The routes the last block was given, for a harness to read.
  const std::vector<Route>& lastRoutes() const { return routes_; }

  // sourceNow: a stepped source as one layer hears it - the value it last had
  // while notes were down, times where that layer's envelope has got to. Any
  // other source is its value.
  double sourceNow(const ModSource& source, int layer = 0) {
    // A source that answers per layer is asked for this layer's sound.
    const double target = source.perLayered && pictured_ ? source.perLayer(layer) : source.value();
    if (mode_ == FadeMode::Off || !source.stepped) return target;
    auto found = stepFade_.find(source.id);
    if (found == stepFade_.end()) {
      Stepped st;
      st.last = target;
      st.strikes = strikes_;
      for (int l = 0; l < 2; l++) {
        st.values[static_cast<std::size_t>(l)] = still(target, l);
        st.gates[static_cast<std::size_t>(l)] = { target != 0, -kInf, 0, l };
      }
      found = stepFade_.emplace(source.id, st).first;
    }
    Stepped& st = found->second;
    if (target != st.last) {
      const bool opens = st.last == 0, closes = target == 0;
      for (int l = 0; l < 2; l++) {
        Ramp& value = st.values[static_cast<std::size_t>(l)];
        if (opens) { value = still(target, l); gateSet(st.gates[static_cast<std::size_t>(l)], true, source.id); }
        else if (closes) { value = still(rampAt(value, now_), l); gateSet(st.gates[static_cast<std::size_t>(l)], false, source.id); }
        else {
          const bool arriving = std::fabs(target) > std::fabs(rampAt(value, now_));
          if (arriving ? fadesIn() : fadesOut()) rampTo(value, target, arriving);
          else value = still(target, l);
        }
      }
      st.last = target;
    }
    for (int l = 0; l < 2; l++) {
      const auto k = static_cast<std::size_t>(l);
      if (strikes_[k] == st.strikes[k]) continue;
      st.strikes[k] = strikes_[k];
      if (envs_[k].restart && target != 0) gateSet(st.gates[k], true, source.id);
    }
    const auto k = static_cast<std::size_t>(layer);
    return rampAt(st.values[k], now_) * gatePhase(st.gates[k]).level;
  }

 private:
  static constexpr double kInf = std::numeric_limits<double>::infinity();
  // FADE_LIMITS
  static constexpr double kFadeMin = 0.05, kFadeMax = 10, kDelayMax = 5, kBendMin = 0.1, kBendMax = 0.9;

  struct Ramp { double from = 0, to = 0, at = -kInf; bool arriving = true; int layer = 0; };
  struct Gate { bool on = false; double at = -kInf, from = 0; int layer = 0; };
  struct Phase { double level; };
  struct Gain { std::string key; std::array<Ramp, 2> ramps; Routing routing; };
  struct Stepped {
    double last = 0;
    std::array<int, 2> strikes { 0, 0 };
    std::array<Ramp, 2> values;
    std::array<Gate, 2> gates;
  };
  // `stage` is which of the stage's routes a part is, or -1 for any other.
  struct LoopPart { const ModSource* source; std::string key; double amount; bool unipolar; double amountB; int stage = -1; };
  struct Compiled {
    int index = -1;
    const ModSource* source = nullptr;
    std::vector<LoopPart> parts;  // the loop's routes into one slot, as one
    bool loop = false;
    bool perHand = false;  // a part with its own depth on the upper hand (G6)
    double held = 0, heldB = 0;
    int slot = 0;
    std::string key;
    double full = 0, fullB = 0, amount = 0, amountB = 0;
    bool unipolar = false;
  };

  static bool isSpace(char c) { return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f' || c == '\v'; }
  // The page's /-?[\d.]+/ for the depth.
  static bool isAmount(std::string_view s) {
    if (!s.empty() && s.front() == '-') s.remove_prefix(1);
    if (s.empty()) return false;
    for (const char c : s) if (!(c == '.' || (c >= '0' && c <= '9'))) return false;
    return true;
  }

 public:
  // A source or a destination by its id, or none: the threshold looks up what
  // it watches.
  const ModSource* source(const std::string& id) const {
    const auto at = sources_.find(id);
    return at == sources_.end() ? nullptr : at->second;
  }
  const ModDest* dest(const std::string& id) const {
    const auto at = destIndex_.find(id);
    return at == destIndex_.end() ? nullptr : &dests_[at->second];
  }

 private:
  bool fadesIn() const { return mode_ == FadeMode::In || mode_ == FadeMode::Both; }
  bool fadesOut() const { return mode_ == FadeMode::Out || mode_ == FadeMode::Both; }
  bool inSetup(const std::string& key) const {
    for (const auto& r : routings_) if (r.key() == key) return true;
    return false;
  }
  const Gain* gain(const std::string& key) const {
    for (const auto& g : gains_) if (g.key == key) return &g;
    return nullptr;
  }

  // The ramps and gates of the page's fades, with the time handed in.
  static Ramp still(double value, int layer) { return { value, value, -kInf, true, layer }; }
  // Every routing fully on and nothing fading: setFade's start from where
  // things are, and a load's landing. Keyed as the page's Map is: a pair
  // twice over is one entry, where the first of them stood, holding the last.
  void settle() {
    gains_.clear();
    for (const auto& r : routings_) {
      const std::string key = r.key();
      Gain* entry = nullptr;
      for (auto& g : gains_) if (g.key == key) { entry = &g; break; }
      if (entry) *entry = { key, { still(1, 0), still(1, 1) }, r };
      else gains_.push_back({ key, { still(1, 0), still(1, 1) }, r });
    }
    dirty_ = true;
  }
  double rampMs(const Ramp& ramp) const {
    const FadeEnvelope& env = envs_[static_cast<std::size_t>(ramp.layer)];
    return (ramp.arriving ? env.attack : env.release) * 1000;
  }
  double rampAt(const Ramp& ramp, double now) const {
    const FadeEnvelope& env = envs_[static_cast<std::size_t>(ramp.layer)];
    const double t = (now - ramp.at) / rampMs(ramp);
    return ramp.from + (ramp.to - ramp.from) * fadeTravel(t, ramp.arriving ? env.attackMid : env.releaseMid);
  }
  bool rampDone(const Ramp& ramp, double now) const { return now - ramp.at >= rampMs(ramp); }
  void rampTo(Ramp& ramp, double to, bool arriving) {
    ramp.from = rampAt(ramp, now_);
    ramp.to = to; ramp.arriving = arriving; ramp.at = now_;
  }
  Phase gatePhase(const Gate& gate) const {
    const FadeEnvelope& env = envs_[static_cast<std::size_t>(gate.layer)];
    if (!std::isfinite(now_ - gate.at)) return { gate.on ? env.sustain : 0 };
    if (!gate.on) {
      const double t = (now_ - gate.at) / (env.release * 1000);
      if (!fadesOut() || t >= 1) return { 0 };
      return { gate.from * (1 - fadeTravel(t, env.releaseMid)) };
    }
    if (!fadesIn()) return { env.sustain };
    double ms = now_ - gate.at;
    const double wait = env.delay * 1000, rise = env.attack * 1000, fall = env.decay * 1000;
    if (ms < wait) return { gate.from };
    ms -= wait;
    double start = gate.from;
    // Round again from the sustain level, once the first attack and decay are done.
    if (env.loop && ms >= rise + fall) { ms = std::fmod(ms, rise + fall); start = env.sustain; }
    if (ms < rise) return { start + (1 - start) * fadeTravel(ms / rise, env.attackMid) };
    ms -= rise;
    if (ms < fall) return { 1 + (env.sustain - 1) * fadeTravel(ms / fall, env.decayMid) };
    return { env.sustain };
  }
  // gatePhase with the stage and the share the page's returns, for the dot.
  Dot gateDot(const Gate& gate) const {
    const FadeEnvelope& env = envs_[static_cast<std::size_t>(gate.layer)];
    if (!std::isfinite(now_ - gate.at)) return gate.on ? Dot { 4, 0, env.sustain } : Dot { 6, 1, 0 };
    if (!gate.on) {
      const double t = (now_ - gate.at) / (env.release * 1000);
      if (!fadesOut() || t >= 1) return { 6, 1, 0 };
      return { 5, t, gate.from * (1 - fadeTravel(t, env.releaseMid)) };
    }
    if (!fadesIn()) return { 4, 0, env.sustain };
    double ms = now_ - gate.at;
    const double wait = env.delay * 1000, rise = env.attack * 1000, fall = env.decay * 1000;
    if (ms < wait) return { 0, ms / wait, gate.from };
    ms -= wait;
    double start = gate.from;
    if (env.loop && ms >= rise + fall) { ms = std::fmod(ms, rise + fall); start = env.sustain; }
    if (ms < rise) return { 1, ms / rise, start + (1 - start) * fadeTravel(ms / rise, env.attackMid) };
    ms -= rise;
    if (ms < fall) return { 3, ms / fall, 1 + (env.sustain - 1) * fadeTravel(ms / fall, env.decayMid) };
    return { 4, 0, env.sustain };
  }
  void gateSet(Gate& gate, bool on, const std::string& id) {
    gate.from = gatePhase(gate).level;
    gate.on = on; gate.at = now_;
    // The one the drawing's dot follows: whatever started last on its layer (the page's fade.last).
    Last& last = last_[gate.layer == 1 ? 1 : 0];
    last.kind = Last::Kind::Gate; last.key = id; last.gate = gate;
  }
  // The same for a routing's gain, which the page's rampTo notes as it starts.
  void noteRamp(const std::string& key, const Ramp& ramp) {
    Last& last = last_[ramp.layer == 1 ? 1 : 0];
    last.kind = Last::Kind::Ramp; last.key = key; last.ramp = ramp;
  }

  // fadeStep: each pair in the setup towards one, each ghost towards nought;
  // a ghost arrived on both layers is forgotten and the routes recompiled.
  void fadeStep() {
    if (mode_ == FadeMode::Off) return;
    for (const auto& r : routings_) {
      const std::string key = r.key();
      Gain* entry = nullptr;
      for (auto& g : gains_) if (g.key == key) { entry = &g; break; }
      if (!entry) { gains_.push_back({ key, { still(0, 0), still(0, 1) }, r }); entry = &gains_.back(); }
      entry->routing = r;
      for (auto& ramp : entry->ramps) {
        if (ramp.to == 1) continue;
        if (fadesIn()) { rampTo(ramp, 1, true); noteRamp(key, ramp); }
        else ramp = still(1, ramp.layer);
      }
    }
    for (std::size_t i = 0; i < gains_.size();) {
      Gain& g = gains_[i];
      if (inSetup(g.key)) { i++; continue; }
      if (!fadesOut()) { gains_.erase(gains_.begin() + static_cast<std::ptrdiff_t>(i)); dirty_ = true; continue; }
      for (auto& ramp : g.ramps) if (ramp.to != 0) { rampTo(ramp, 0, false); noteRamp(g.key, ramp); }
      if (rampDone(g.ramps[0], now_) && rampDone(g.ramps[1], now_)) {
        gains_.erase(gains_.begin() + static_cast<std::ptrdiff_t>(i));
        dirty_ = true;
        continue;
      }
      i++;
    }
  }

  // fireEvents: an event routing fires once for each new count its source
  // reaches, and never for the count it found when it was made.
  void fireEvents() {
    for (const auto& r : routings_) {
      const ModDest* d = dest(r.destId);
      if (!d || d->kind != DestKind::Event) continue;
      const ModSource* s = source(r.sourceId);
      if (!s || !s->event) continue;
      const int now = s->count();
      const auto seen = eventSeen_.find(r.serial);
      const bool fresh = seen == eventSeen_.end();
      const int was = fresh ? 0 : seen->second;
      eventSeen_[r.serial] = now;
      if (fresh || was == now) continue;
      if (r.amount != 0 && routingAllowed(s, d) && d->fire) d->fire(r.amount);
    }
  }

  // The picture's destinations, summed and written as offsets: everything the
  // loop pushes into one bounded as one, and the value kept to its range.
  void applyVisual() {
    const std::vector<Routing>& list = heard();
    for (const auto& d : dests_) {
      if (d.kind != DestKind::Visual) continue;
      double sum = 0, loop = 0;
      for (const auto& r : list) {
        if (r.destId != d.id) continue;
        const ModSource* s = source(r.sourceId);
        if (s && routingAllowed(s, &d)) {
          const double push = sourceNow(*s) * routingAmount(s, r.amount) * fadeGain(r.key());
          if (s->picture()) loop += push; else sum += push;
        }
      }
      sum += clampLoop(loop);
      const double base = d.base ? d.base() : 0;
      const double want = std::fmax(d.min, std::fmin(d.max, base + sum * d.span));
      if (d.set) d.set(want - base);
    }
  }

  // compileRoutes: the generator's routes, once per change. A routing whose
  // source or destination is not registered is skipped, not dropped.
  void compile() {
    compiled_.clear();
    std::vector<std::pair<int, std::vector<LoopPart>>> loopBySlot;
    const std::vector<Routing> list = heard();
    // The stage's routes stand after the setup's in what is heard, when there are any.
    const std::size_t stageFrom = stage_.empty() ? list.size() : routings_.size();
    for (std::size_t at = 0; at < list.size(); ++at) {
      const Routing& r = list[at];
      const ModSource* s = source(r.sourceId);
      const ModDest* d = dest(r.destId);
      if (!s || !d) continue;
      if (d->kind != DestKind::Audio) continue;
      if (!routingAllowed(s, d)) continue;
      if (s->picture()) {
        const int stage = at >= stageFrom && at < stageFrom + stage_.size() ? static_cast<int>(at - stageFrom) : -1;
        double partA = routingAmount(s, r.amount), partB = routingAmount(s, r.depthB());
        if (stage >= 0 && stageGate_) {
          const int off = stageGate_(r.destId);
          if ((off & 3) == 3) continue;
          if (off & 1) partA = 0;
          if (off & 2) partB = 0;
        }
        auto slotAt = std::find_if(loopBySlot.begin(), loopBySlot.end(), [&](const auto& e) { return e.first == d->slot; });
        if (slotAt == loopBySlot.end()) { loopBySlot.push_back({ d->slot, {} }); slotAt = loopBySlot.end() - 1; }
        slotAt->second.push_back({ s, r.key(), partA, d->unipolar, partB, stage });
        continue;
      }
      const double amount = routingAmount(s, r.amount);
      Compiled c;
      c.index = s->index; c.source = s; c.slot = d->slot; c.key = r.key();
      c.full = amount; c.fullB = routingAmount(s, r.depthB()); c.amount = amount; c.unipolar = d->unipolar;
      compiled_.push_back(std::move(c));
    }
    // The loop's routes into one slot, combined before they cross into the
    // per-sample loop, so their total is bounded as a picture destination's is.
    for (auto& [at, parts] : loopBySlot) {
      Compiled c;
      c.slot = at; c.full = 1; c.fullB = 1; c.amount = 1; c.loop = true;
      for (const auto& part : parts) if (part.amountB != part.amount) c.perHand = true;
      c.parts = std::move(parts);
      compiled_.push_back(std::move(c));
    }
    dirty_ = false;
  }
  /* The loop's routes into one slot as one layer's sound hears them: while
     the layers have pictures, each part that answers per layer asks for this
     layer's, at this layer's depth (the page's combined `perLayer`); else
     every part's value at layer A's depth, as the page's `value` - which is
     what layer B was given before P6 too. */
  double loopValue(const Compiled& c, int layer) const {
    double total = 0;
    for (const auto& part : c.parts) {
      const double v = pictured_ && part.source->perLayered ? part.source->perLayer(layer) : part.source->value();
      const double amount = (layer == 1 ? part.amountB : part.amount) * fadeGain(part.key, pictured_ || c.perHand ? layer : 0);
      total += part.unipolar ? amount * (1 - v) / 2 : amount * v;
    }
    return clampLoop(total);
  }

  std::map<std::string, ModSource*> sources_;
  std::vector<ModDest> dests_;
  std::map<std::string, std::size_t> destIndex_;
  std::vector<Routing> routings_;
  std::vector<Held> held_;
  std::vector<std::string> silent_;
  long serial_ = 0;
  FadeMode mode_ = FadeMode::Off;
  std::array<FadeEnvelope, 2> envs_ {};
  std::vector<Gain> gains_;  // in the order the page's Map has them
  std::map<std::string, Stepped> stepFade_;
  // What the fade drawing's dot follows on each layer (the page's fade.last): a gain's ramp or a stepped source's gate, by its key.
  struct Last { enum class Kind { None, Ramp, Gate } kind = Kind::None; std::string key; Ramp ramp; Gate gate; };
  std::array<Last, 2> last_ {};
  std::map<long, int> eventSeen_;
  std::vector<Compiled> compiled_;
  std::vector<Route> routes_;
  mutable std::vector<Routing> heard_;
  std::vector<Routing> stage_;
  std::array<std::string, std::size(kStageBundles)> stageDest_ {};
  double stageAt_ = -1, stageAtB_ = -1;  // no amount yet, so the first is made
  std::function<int(const std::string&)> stageGate_;  // a render's off means off; none in the instrument
  std::vector<int> gateSeen_;
  std::array<int, 2> strikes_ { 0, 0 };
  bool layered_ = false;
  bool pictured_ = false;
  bool dirty_ = true;
  int touches_ = 0;
  double now_ = 0;
};

}  // namespace scope
