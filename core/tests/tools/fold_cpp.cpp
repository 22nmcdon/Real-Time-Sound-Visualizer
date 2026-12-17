// The fold's round trip (A3, fold.h): a saved state with its hands, opened
// as a project opens it - the setup restored and the hands replayed - against
// the same state folded into a plain setup, encoded, decoded and opened in a
// fresh instrument. Both are played the same notes and must make the same
// samples, every one, to the bit; and the reopened one folded again must
// give the same code, which is what a project saved twice must do.
//
//   fold_cpp state FILE...        each file a saved state's bytes (plugin/tests/states)
//   fold_cpp random SEED COUNT    COUNT states made from SEED: a bank sound and hands on it
//                                 of every kind, sliders at any value a host can give
//   fold_cpp print FILE           the folded setup of one state, as JSON
//   fold_cpp unfolded FILE...     the null: the state opened with its hands dropped and
//                                 compared the same way, which must differ
//
// Out, a line each: `same NAME` or `differ NAME why`, then `cases N differ M`.
#include <cmath>
#include <cstdio>
#include <fstream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

#include "scope/instrument.h"
#include "scope/presets.h"

namespace {

using scope::Json;

// Four notes struck, held and let go over a second and a half, with the picture's lanes: what the shell test plays.
std::vector<float> play(scope::Instrument& in) {
  const int n = 128;
  std::vector<float> all;
  std::vector<float> lanes(8 * n);
  const std::uint8_t on[4][3] = { { 0x90, 57, 100 }, { 0x90, 64, 90 }, { 0x90, 69, 80 }, { 0x90, 72, 110 } };
  const std::uint8_t off[4][3] = { { 0x80, 57, 0 }, { 0x80, 64, 0 }, { 0x80, 69, 0 }, { 0x80, 72, 0 } };
  for (int block = 0; block < 560; block++) {
    std::vector<scope::Instrument::Event> events;
    if (block == 4) for (const auto& m : on) events.push_back({ 0, m, 3 });
    if (block == 300) for (const auto& m : off) events.push_back({ 0, m, 3 });
    in.block(lanes.data(), lanes.data() + n, n, events.data(), events.size(), nullptr, nullptr, 0, nullptr);
    for (int c = 0; c < scope::Instrument::kRingLanes; ++c)
      in.latestLane(c, lanes.data() + (2 + static_cast<std::size_t>(c)) * n, static_cast<std::size_t>(n));
    all.insert(all.end(), lanes.begin(), lanes.end());
  }
  return all;
}

std::string encoded(const Json& j) {
  const auto c = scope::encodeSetup(j);
  return c ? *c : std::string();
}

// One state through the round trip; empty when it holds, else why not.
std::string roundTrip(const Json& state, bool dropHands) {
  Json opened = state;
  if (dropHands) { opened.erase("pluginHands"); opened.erase("pluginSliders"); }
  scope::Instrument replayed;
  replayed.prepare(48000, 128, opened);
  /* A routing a fade hand came before fades in when its hands are replayed,
     where the folded state, a sound loaded, lands it whole (Matrix::land, the
     owner's rule of 11 Nov): the fold is right, and the replay is held to it. */
  replayed.landRoutings();
  const std::string code = encoded(scope::Instrument::foldState(state, 48000));
  const auto decoded = scope::decodeSetup(code);
  if (decoded.kind != scope::DecodedSetup::Kind::Read) return "the folded code does not read";
  scope::Instrument folded;
  folded.prepare(48000, 128, decoded.setup);
  /* Saved again as the plugin saves: its live state - the folded setup and
     the hands since, a fade's and Editing's among them - folded afresh. */
  const std::string again = encoded(scope::Instrument::foldState(folded.stateSetup(), 48000));
  const auto a = play(replayed), b = play(folded);
  for (std::size_t k = 0; k < a.size(); k++) {
    if (std::memcmp(&a[k], &b[k], sizeof(float)) != 0) {
      char why[160];
      std::snprintf(why, sizeof why, "sample %zu of block %zu, lane %zu: %.9g against %.9g", k % 128, k / (8 * 128),
                    (k / 128) % 8, static_cast<double>(a[k]), static_cast<double>(b[k]));
      return why;
    }
  }
  if (again != code) {
    // The fields that moved, by name, so a failure says where to look.
    const Json one = decoded.setup, two = scope::decodeSetup(again).setup;
    std::string why = "folded again it is another code:";
    for (const auto& [k, v] : one.o) {
      const Json* w = two.get(k);
      if (!w || scope::jsonStringify(*w) != scope::jsonStringify(v))
        why += " " + scope::utf16To8(k) + "=" + scope::utf16To8(scope::jsonStringify(v)) + "->" + (w ? scope::utf16To8(scope::jsonStringify(*w)) : "none");
    }
    for (const auto& [k, w] : two.o) if (!one.get(k)) why += " " + scope::utf16To8(k) + "=none->" + scope::utf16To8(scope::jsonStringify(w));
    if (std::getenv("FOLD_SHOW")) why += "\n  " + scope::utf16To8(scope::jsonStringify(one)) + "\n  " + scope::utf16To8(scope::jsonStringify(two));
    return why;
  }
  return "";
}

std::string readFile(const char* path) {
  std::ifstream f(path, std::ios::binary);
  std::stringstream s;
  s << f.rdbuf();
  return s.str();
}

// --- random states ----------------------------------------------------------------

const char* const kSwitches[] = {
  "sp1-full", "dl1-pingPong", "eq1-on", "ro1-brake", "eq1-cutLowOn", "eq1-lowOn", "eq1-midOn", "eq1-highOn", "eq1-cutHighOn",
  "quantise", "midiPolyJust", "pictureSwell", "midiHold", "midiRetrig", "midiTruth", "midiFollow", "scoreOn", "menvOwn",
  "ch1On", "ch1Ac", "ch2On", "ch2Ac", "midSide", "lagOn", "filterOn", "beamXY", "beamYT",
};
// The face's buttons the plugin hears (the page's HOST_CLICKS), less its transport and its input.
const char* const kClicks[] = {
  "tuneJust", "tuneEqual", "widthHeard", "widthDrawn", "midiDyad", "midiMono", "midiPoly", "pl1-os1", "pl1-os2", "pl1-os4",
  "menvPhrase", "menvEvery", "morphStoreA", "morphStoreB", "editHandA", "editHandB", "editHandB", "editHandA", "linkGen",
  "linkAmpEnv", "linkVcf", "linkOsc", "linkShp", "linkPicture", "pl1-link", "sp1-link", "ph1-link", "ch1-link", "dl1-link",
  "rv1-link", "eq1-link", "ro1-link", "dispYT", "dispXY", "dispSpect", "drawPaint", "edgeRising", "edgeFalling", "modeAuto",
  "modeNormal", "lagAuto", "lagManual", "seeDry", "seeWet", "measurePre", "measurePost", "trigSource0", "trigSource1",
  "photoButton",
};
const char* const kTexts[][2] = {
  { "lfoDrawn0", "1;0,0,l;.25,1,s;.5,-.5,m.3;.75,.2,h,r" }, { "lfoDrawn1", "1;0,-1,l;.5,1,l" },
  { "lfoStarts0", "n" }, { "lfoStarts1", "p" }, { "lfoShape0", "drawn" }, { "lfoShape1", "square" },
  { "lfoSync0", "1/4" }, { "lfoSync1", "" }, { "rack", "pl1 sp1 eq1 ph1 dl1 ch1 rv1" },
};

Json randomState(std::mt19937& rng) {
  const auto pick = [&](std::size_t n) { return static_cast<std::size_t>(std::uniform_int_distribution<std::size_t>(0, n - 1)(rng)); };
  const auto chance = [&](double p) { return std::uniform_real_distribution<double>(0, 1)(rng) < p; };
  const auto& bank = scope::presets();
  Json state = pick(5) == 0 ? scope::baseSetup() : bank[pick(bank.size())].setup;
  state = scope::decodeSetup(encoded(state)).setup;
  /* Fields between a slider's steps, which no hand can make - every slider
     holds to its step - and a setup can carry: written by hand, or by a
     later face. restore reads them as they are, so the fold must write them
     back as they are, where a whole percent, or layer B's rounded inverse,
     would move them. Its null is fold.h written either way. */
  static const std::pair<const char*, double> kBetween[] = {
    { "dl1.mix", 100 }, { "dl1.feedback", 90 }, { "pl1.radius", 100 }, { "pl1.twist", 100 }, { "ch1.rate", 100 },
    { "rv1.size", 100 }, { "eq1.low", 120 }, { "sp1.width", 100 }, { "bVcfCut", 1000 }, { "bVcfRes", 100 }, { "bFm", 100 },
    { "bBend", 100 }, { "bAmp", 100 }, { "bMorph", 300 }, { "dl1.mix.b", 100 },
  };
  if (chance(0.5)) {
    for (int k = 0; k < 3; k++) {
      const auto& [key, most] = kBetween[pick(std::size(kBetween))];
      state.set(key, Json::number(std::uniform_real_distribution<double>(0, most)(rng)));
      if (std::string_view(key).find(".b") != std::string_view::npos) state.set("bPlane", Json::boolean(true));
    }
  }
  // Routings' sources and destinations, from the bank's own.
  std::vector<std::pair<std::string, std::string>> pairs;
  for (const auto& p : bank)
    if (const Json* mod = p.setup.get("mod"); mod && mod->type == Json::Type::String)
      for (const auto& r : scope::Matrix::decode(scope::utf16To8(mod->s))) pairs.emplace_back(r.sourceId, r.destId);
  std::vector<const scope::RangeSpec*> ranges;
  for (const auto& r : scope::kRanges) ranges.push_back(&r);
  std::vector<const scope::SelectSpec*> selects;
  for (const auto& s : scope::kSelects) if (s.options && s.options[0]) selects.push_back(&s);
  Json hands = Json::array();
  const int count = 5 + static_cast<int>(pick(60));
  for (int h = 0; h < count; h++) {
    Json hand = Json::array();
    const auto put = [&](std::string_view kind, std::string_view id) {
      hand.a.push_back(Json::string(kind)); hand.a.push_back(Json::string(id));
    };
    const std::size_t what = pick(20);
    if (what < 9) {
      const scope::RangeSpec* r = ranges[pick(ranges.size())];
      double v = std::uniform_real_distribution<double>(r->min, r->max)(rng);
      // Half on the slider's step, as a hand moves it, and half anywhere, as a host's automation does.
      if (chance(0.5) && r->step > 0) v = r->min + std::round((v - r->min) / r->step) * r->step;
      put("s", r->id); hand.a.push_back(Json::string(scope::jsNumberToString(v)));
    } else if (what < 12) {
      const scope::SelectSpec* s = selects[pick(selects.size())];
      std::vector<std::string> options;
      std::string_view all = s->options;
      while (true) {
        const std::size_t cut = all.find('\x1f');
        if (!all.substr(0, cut).empty()) options.emplace_back(all.substr(0, cut));
        if (cut == std::string_view::npos) break;
        all.remove_prefix(cut + 1);
      }
      if (options.empty()) continue;
      put("c", s->id); hand.a.push_back(Json::string(std::string_view(options[pick(options.size())])));
    } else if (what < 14) {
      put("c", kSwitches[pick(std::size(kSwitches))]); hand.a.push_back(Json::boolean(chance(0.5)));
    } else if (what < 16) {
      put("k", kClicks[pick(std::size(kClicks))]);
    } else if (what < 17) {
      const auto& t = kTexts[pick(std::size(kTexts))];
      put("c", t[0]); hand.a.push_back(Json::string(std::string_view(t[1])));
    } else if (what < 19 && !pairs.empty()) {
      // Routings with every digit a host's automation could give, some with the upper hand's own, some silent.
      std::string list, upper, silent;
      const int n = static_cast<int>(pick(4));
      for (int k = 0; k < n; k++) {
        const auto& [src, dst] = pairs[pick(pairs.size())];
        const double depth = std::uniform_real_distribution<double>(-1, 1)(rng) * (chance(0.2) ? 1e-6 : 1);
        list += (list.empty() ? "" : ";") + src + ">" + dst + "@" + scope::fold_detail::plainNumber(depth);
        if (chance(0.3)) upper += (upper.empty() ? "" : ";") + src + ">" + dst + "@" + scope::fold_detail::plainNumber(depth / 3);
        if (chance(0.15)) silent = src;
      }
      put("r", ""); hand.a.push_back(Json::string(std::string_view(list + "|" + silent + "|" + upper)));
    } else {
      const char* modes[] = { "off", "in", "out", "both" };
      Json env = Json::object();
      env.set("attack", Json::number(std::uniform_real_distribution<double>(0, 2000)(rng)));
      env.set("release", Json::number(std::uniform_real_distribution<double>(0, 4000)(rng)));
      env.set("sustain", Json::number(std::uniform_real_distribution<double>(0, 1)(rng)));
      env.set("loop", Json::boolean(chance(0.3)));
      Json fade = Json::object();
      fade.set("mode", Json::string(std::string_view(modes[pick(4)])));
      Json envs = Json::array();
      envs.a.push_back(env);
      fade.set("envs", envs);
      put("f", ""); hand.a.push_back(fade);
    }
    hands.a.push_back(hand);
  }
  state.set("pluginHands", hands);
  return state;
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 3) { std::fprintf(stderr, "usage: fold_cpp state|unfolded|print FILE... | random SEED COUNT\n"); return 2; }
  const std::string mode = argv[1];
  int cases = 0, differ = 0;
  const auto report = [&](const std::string& name, const std::string& why) {
    cases++;
    if (why.empty()) std::printf("same %s\n", name.c_str());
    else { differ++; std::printf("differ %s %s\n", name.c_str(), why.c_str()); }
  };
  if (mode == "print") {
    const auto decoded = scope::decodeSetup(readFile(argv[2]));
    std::printf("%s\n", scope::utf16To8(scope::jsonStringify(scope::Instrument::foldState(decoded.setup, 48000))).c_str());
    return 0;
  }
  if (mode == "state" || mode == "unfolded") {
    for (int i = 2; i < argc; i++) {
      const auto decoded = scope::decodeSetup(readFile(argv[i]));
      if (decoded.kind != scope::DecodedSetup::Kind::Read) { report(argv[i], "does not read"); continue; }
      report(argv[i], roundTrip(decoded.setup, mode == "unfolded"));
    }
  } else if (mode == "random") {
    std::mt19937 rng(static_cast<unsigned>(std::atoi(argv[2])));
    const int count = argc > 3 ? std::atoi(argv[3]) : 10;
    for (int i = 0; i < count; i++) {
      const Json state = randomState(rng);
      const std::string why = roundTrip(state, false);
      report("random-" + std::to_string(i), why);
      if (!why.empty() && std::getenv("FOLD_SHOW")) std::printf("  %s\n", encoded(state).c_str());
    }
  } else if (mode == "shrink") {
    // The fewest hands of random case INDEX of SEED that still differ in the samples: where to look.
    std::mt19937 rng(static_cast<unsigned>(std::atoi(argv[2])));
    Json state;
    for (int i = 0; i <= std::atoi(argv[3]); i++) state = randomState(rng);
    Json hands = *state.get("pluginHands");
    const auto sounds = [&](const Json& h) {
      Json s = state;
      s.set("pluginHands", h);
      const std::string why = roundTrip(s, false);
      return why.rfind("sample", 0) == 0;
    };
    for (std::size_t k = hands.a.size(); k-- > 0;) {
      Json fewer = hands;
      fewer.a.erase(fewer.a.begin() + static_cast<std::ptrdiff_t>(k));
      if (sounds(fewer)) hands = fewer;
    }
    Json s = state;
    s.set("pluginHands", hands);
    std::printf("%s\n%s\n", scope::utf16To8(scope::jsonStringify(hands)).c_str(), roundTrip(s, false).c_str());
    return 0;
  } else { std::fprintf(stderr, "unknown mode %s\n", mode.c_str()); return 2; }
  std::printf("cases %d differ %d\n", cases, differ);
  return 0;
}
