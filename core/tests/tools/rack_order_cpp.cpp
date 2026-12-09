// Every order the free rack allows (R3), each run through the rack and
// through its stages one by one, for core/tests/pieces/rackorder.py.
//
// The rack is given a Plane first, pinned (decision 9), and then the six
// other modules in each of their 720 orders. The same pair - a diagonal line,
// one signal on both channels, which every turn, fold, twist and comb leaves
// visibly changed - goes through it, and through seven racks of one module
// each, chained in that order, sample by sample. Each rack is set up and
// ticked alike, so each one-module rack is that stage as the full rack runs
// it. A stage that read anything of another's, or a rack that ran its list in
// any order but the one it was given, would part the two.
//
//   rack_order_cpp            one line: orders, the worst difference, how many distinct outputs
//   rack_order_cpp <places>   one order's output's hash and the worst difference, places as digits ("0123456")
//   rack_order_cpp add RACK CODE...   where Add (R4) puts each type CODE ("dl") in RACK (setup.h's rackAddAt), a line each
//   rack_order_cpp twice MS [REF]     R4: two delays in one rack - the first-made in its type's slot, the
//                                      second after them at MS - against two racks of one delay each, chained,
//                                      the second's at REF (MS when left out): the worst difference, and the
//                                      most either output reaches, so a run that played nothing is seen
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>
#include <algorithm>

#include "scope/plane.h"
#include "scope/generator.h"
#include "scope/setup.h"

namespace {

constexpr double kRate = 48000;
constexpr long kSamples = 9000;

scope::PlaneTone tone() {
  scope::PlaneTone t;
  t.planeType = scope::kPlaneCustom;
  t.planeTwist = 0.6; t.planeMirror = 1; t.planeRadius = 0.5; t.planeLimit = 2;
  t.spaceWidth = 1.3; t.spaceTurn = 0.35;
  t.eqOn = true; t.eqLow = 6; t.eqMid = -8; t.eqHigh = 4;
  t.phaserMix = 0.6; t.phaserRate = 0.7;
  t.chorusMix = 0.5; t.chorusMs = 9;
  t.delayMix = 0.45; t.delayMs = 6; t.delayFeedback = 0.55;
  t.reverbMix = 0.3; t.reverbSize = 0.3;
  return t;
}

struct Run { std::vector<double> out; };

// The pair through `racks`, chained in their order, each racks[k] given `orders[k]`.
std::vector<double> run(const std::vector<std::vector<int>>& orders) {
  const scope::PlaneTone t = tone();
  std::vector<scope::Rack> racks;
  racks.reserve(orders.size());
  for (std::size_t k = 0; k < orders.size(); k++) {
    racks.emplace_back(kRate);
    racks.back().setOrder(orders[k].data(), static_cast<int>(orders[k].size()));
  }
  std::vector<double> out;
  out.reserve(static_cast<std::size_t>(kSamples) * 2);
  const scope::RackRouted routed;
  const scope::PlanePushes pushes;
  for (long i = 0; i < kSamples; i++) {
    if (i % 128 == 0) for (auto& r : racks) r.setup(t, routed);
    const double di = static_cast<double>(i);
    const double ph = std::fmod(di * 196 / kRate, 1.0);
    // The diagonal: one signal on both channels, a ramp with a little of its octave, and silence after a while for the tails.
    double x = i < 6000 ? 0.6 * (2 * ph - 1) + 0.2 * std::sin(2 * scope::kTwoPi * 196 * di / kRate + 0.3) : 0;
    double y = x;
    for (auto& r : racks) {
      r.tick(t, pushes, 1 / kRate);
      r.step(scope::Rack::A, x, y);
      x = r.x; y = r.y;
    }
    out.push_back(x); out.push_back(y);
  }
  return out;
}

double worst(const std::vector<double>& a, const std::vector<double>& b) {
  double w = 0;
  for (std::size_t i = 0; i < a.size(); i++) w = std::max(w, std::fabs(a[i] - b[i]));
  return w;
}

std::uint64_t hashOf(const std::vector<double>& v) {
  std::uint64_t h = 1469598103934665603ull;
  for (const double d : v) {
    std::uint64_t bits;
    static_assert(sizeof bits == sizeof d, "");
    __builtin_memcpy(&bits, &d, sizeof bits);
    h = (h ^ bits) * 1099511628211ull;
  }
  return h;
}

// The order whole, and as one rack a module, chained.
std::pair<std::vector<double>, double> both(const std::vector<int>& order) {
  std::vector<std::vector<int>> one;
  for (const int p : order) one.push_back({ p });
  const std::vector<double> whole = run({ order }), chained = run(one);
  return { whole, worst(whole, chained) };
}

/* Two delays, the second a further module in its own slot with its own tone
   and its own bank from the store, through one rack; and the same two as two
   racks of one delay each, chained, each the first-made in its type's slot. */
std::pair<double, double> twice(double ms, double ref) {
  scope::PlaneTone t = tone();
  t.delayMs = 6;
  scope::PlaneTone second = t;
  second.delayMs = ref;
  std::array<scope::PlaneLayerTone, scope::kRackSlots> extraA {}, extraB {};
  // The first slot after the types' own, wherever that is as types are added (the Rotary, 8 Dec, moved it from 7).
  extraA[scope::kRackPlaces] = t; extraA[scope::kRackPlaces].delayMs = ms;
  scope::Rack::warm(kRate, scope::kRackDelay, 2);
  scope::Rack one(kRate), first(kRate), next(kRate);
  one.setExtraTones(extraA.data(), extraB.data());
  const scope::Rack::Entry two[2] = { { scope::kRackDelay, scope::kRackDelay, 1 }, { scope::kRackPlaces, scope::kRackDelay, 2 } };
  one.setOrder(two, 2);
  const int delay[1] = { scope::kRackDelay };
  first.setOrder(delay, 1); next.setOrder(delay, 1);
  const scope::RackRouted routed;
  const scope::PlanePushes pushes;
  double w = 0, most = 0;
  for (long i = 0; i < kSamples; i++) {
    if (i % 128 == 0) { one.setup(t, routed); first.setup(t, routed); next.setup(second, routed); }
    const double di = static_cast<double>(i), ph = std::fmod(di * 196 / kRate, 1.0);
    const double v = i < 6000 ? 0.6 * (2 * ph - 1) + 0.2 * std::sin(2 * scope::kTwoPi * 196 * di / kRate + 0.3) : 0;
    one.tick(t, pushes, 1 / kRate);
    one.step(scope::Rack::A, v, v);
    first.tick(t, pushes, 1 / kRate);
    first.step(scope::Rack::A, v, v);
    next.tick(second, pushes, 1 / kRate);
    next.step(scope::Rack::A, first.x, first.y);
    w = std::max({ w, std::fabs(one.x - next.x), std::fabs(one.y - next.y) });
    most = std::max(most, std::fabs(one.x));
  }
  return { w, most };
}

}  // namespace

int main(int argc, char** argv) {
  if (argc > 2 && std::string(argv[1]) == "twice") {
    const double ms = std::atof(argv[2]), ref = argc > 3 ? std::atof(argv[3]) : ms;
    const auto [w, most] = twice(ms, ref);
    std::printf("twice %.17g %.17g\n", w, most);
    return 0;
  }
  if (argc > 2 && std::string(argv[1]) == "add") {
    const scope::Json rack = scope::Json::string(std::string_view(argv[2]));
    const std::vector<scope::RackId> entries = scope::rackEntries(&rack);
    for (int k = 3; k < argc; k++)
      std::printf("%d\n", scope::rackAddAt(entries, scope::rackPlaceOfCode(scope::toU16(argv[k]))));
    return 0;
  }
  if (argc > 1) {
    std::vector<int> order;
    for (const char* c = argv[1]; *c; c++) order.push_back(*c - '0');
    const auto [whole, w] = both(order);
    std::printf("%016llx %.17g\n", static_cast<unsigned long long>(hashOf(whole)), w);
    return 0;
  }
  std::vector<int> rest { scope::kRackSpace, scope::kRackEq, scope::kRackPhaser, scope::kRackChorus, scope::kRackDelay,
                          scope::kRackReverb };
  std::sort(rest.begin(), rest.end());
  int orders = 0;
  double w = 0;
  std::vector<std::uint64_t> hashes;
  do {
    std::vector<int> order { scope::kRackPlane };
    order.insert(order.end(), rest.begin(), rest.end());
    const auto [whole, d] = both(order);
    w = std::max(w, d);
    hashes.push_back(hashOf(whole));
    orders++;
  } while (std::next_permutation(rest.begin(), rest.end()));
  std::sort(hashes.begin(), hashes.end());
  const long distinct = std::unique(hashes.begin(), hashes.end()) - hashes.begin();
  std::printf("orders %d worst %.17g distinct %ld\n", orders, w, distinct);
  return 0;
}
