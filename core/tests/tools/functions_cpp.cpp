// The C++ ports through the same list of calls as functions_js.mjs, one
// result line per call. See that file for the language.
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <sstream>
#include <string>
#include <vector>

#include <map>

#include "scope/cycles.h"
#include "scope/lfo.h"
#include "scope/noise.h"
#include "scope/osc.h"
#include "scope/plane.h"
#include "scope/screen.h"
#include "scope/voice.h"
#include "scope/voices.h"
#include "scope/wave.h"

namespace {
std::vector<std::string> splitOn(const std::string& text, char sep) {
  std::vector<std::string> out;
  std::string part;
  std::istringstream in(text);
  while (std::getline(in, part, sep)) out.push_back(part);
  return out;
}
std::vector<double> numbers(const std::string& text) {
  std::vector<double> out;
  for (const auto& w : splitOn(text, ',')) out.push_back(std::strtod(w.c_str(), nullptr));
  return out;
}
scope::CycleTables tables(const std::string& text) {  // "most:t0;t1;..."
  const auto colon = text.find(':');
  scope::CycleTables c;
  c.most = std::strtod(text.substr(0, colon).c_str(), nullptr);
  for (const auto& t : splitOn(text.substr(colon + 1), ';')) {
    std::vector<double> table = numbers(t);
    c.levels.push_back(table);
  }
  return c;
}
double num(const std::string& w) { return std::strtod(w.c_str(), nullptr); }
void show(const std::vector<double>& values) {
  for (std::size_t i = 0; i < values.size(); i++) std::printf(i ? " %.17g" : "%.17g", values[i]);
  std::printf("\n");
}
}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) { std::fprintf(stderr, "usage: functions_cpp <calls>\n"); return 2; }
  std::ifstream file(argv[1]);
  for (std::string line; std::getline(file, line);) {
    std::istringstream in(line);
    std::vector<std::string> w;
    for (std::string word; in >> word;) w.push_back(word);
    if (w.empty()) continue;
    const std::string& name = w[0];
    if (name == "noiseRun") {
      scope::Noise shape = scope::Noise::White;
      scope::noiseNamed(w[1], shape);
      const double hz = num(w[4]), rate = num(w[5]);
      scope::Random random(static_cast<std::uint32_t>(num(w[2])));
      scope::NoiseState z(random);
      std::vector<double> out;
      double phase = 0;
      for (long i = 0; i < static_cast<long>(num(w[3])); i++) {
        phase += scope::kTwoPi * hz / rate;
        if (phase >= scope::kPhaseWrap) phase -= scope::kPhaseWrap;
        out.push_back(scope::noiseStep(z, shape, phase, hz / rate, random));
      }
      show(out);
      continue;
    }
    if (name == "oscRun") {
      std::map<std::string, std::string> p;
      for (std::size_t i = 1; i < w.size(); i++) { const auto eq = w[i].find('='); p[w[i].substr(0, eq)] = w[i].substr(eq + 1); }
      auto d = [&](const char* k) { return num(p[k]); };
      scope::VoiceTone t;
      t.shape = scope::shapeNamed(p["shape"]);
      t.fmIndex = d("fm"); t.modRatio = d("mod"); t.ringMix = d("ring"); t.syncRatio = d("sync");
      t.subLevel = d("sub"); t.subOctave = static_cast<int>(d("suboct")); t.subSine = d("subsine") == 1;
      t.unison = d("n"); t.unisonCents = d("cents");
      t.warp = d("warp"); t.warpAt = d("at");
      std::array<double, 9> weights {};
      scope::WaveTables bars;
      if (p["bars"] != "-") { const auto v = numbers(p["bars"]); for (std::size_t k = 0; k < 9; k++) weights[k] = v[k]; bars.weights = &weights; }
      scope::Osc o;
      scope::VoiceFx x;
      const bool fmr = d("fmr") == 1, syncr = d("syncr") == 1;
      scope::voiceFxFor(t, x, fmr, syncr, false);
      const double rate = d("rate");
      const long samples = static_cast<long>(d("samples")), flip = static_cast<long>(d("flip"));
      std::vector<double> out;
      double base = 0;
      for (long i = 0; i < samples; i++) {
        if (i == flip) { t.unison = d("n2"); scope::voiceFxFor(t, x, fmr, syncr, false); }
        const double hz = d("hz") + (d("hz2") - d("hz")) * static_cast<double>(i) / static_cast<double>(samples);
        x.fmI = d("fm");
        x.syncR = d("sync") + d("sweep") * static_cast<double>(i) / static_cast<double>(samples);
        const double at = d("at") + d("atsweep") * static_cast<double>(i) / static_cast<double>(samples);
        x.warpA = d("warp"); x.warpC = at - std::floor(at);
        base += scope::kTwoPi * hz / rate;
        if (base >= scope::kPhaseWrap) base -= scope::kPhaseWrap;
        out.push_back(scope::oscStep(o, base, d("offset"), hz, t, bars, d("amount"), x, rate));
      }
      show(out);
      continue;
    }
    if (name == "voicesRun") {
      std::map<std::string, std::string> p;
      for (std::size_t i = 1; i < w.size(); i++) { const auto eq = w[i].find('='); p[w[i].substr(0, eq)] = w[i].substr(eq + 1); }
      auto d = [&](const char* k) { return num(p[k]); };
      const double rate = d("rate");
      scope::LayerTone t;
      t.noise = scope::noiseNamed(p["shape"], t.noiseShape);
      t.shape = scope::shapeNamed(p["shape"]);
      t.amp = d("amp");
      t.env = { d("a"), d("d"), d("s"), d("r") };
      t.fenv = { d("fa"), d("fd"), d("fs"), d("fr") };
      t.vcfType = static_cast<int>(d("vtype")); t.vcfCutoff = d("vcut"); t.vcfQ = d("vq");
      t.vcfTrack = d("vtrack"); t.vcfEnv = d("venv");
      t.drive = d("drive"); t.fold = d("fold"); t.crushBits = d("cbits"); t.crushHz = d("chz");
      t.unison = d("n"); t.unisonCents = d("cents");
      t.fmIndex = d("fm"); t.modRatio = d("mod"); t.ringMix = d("ring"); t.syncRatio = d("sync");
      t.subLevel = d("sub"); t.subOctave = static_cast<int>(d("suboct")); t.subSine = d("subsine") == 1;
      t.width = d("width"); t.table = d("table"); t.morph = d("morph");
      t.warp = d("warp"); t.warpAt = d("wat");
      std::array<double, 9> weights {};
      scope::WaveTables bars;
      if (p["bars"] != "-") { const auto v = numbers(p["bars"]); for (std::size_t k = 0; k < 9; k++) weights[k] = v[k]; bars.weights = &weights; }
      scope::Random random(static_cast<std::uint32_t>(d("seed")));
      scope::VoiceContext c(rate);
      c.random = &random;
      c.qMask = static_cast<int>(d("qmask")); c.qGlide = d("qglide"); c.shapeFactor = static_cast<int>(d("factor"));
      scope::VoiceFx x;
      scope::voiceFxFor(t, x, d("fmr") == 1, d("syncr") == 1, d("shr") == 1);
      x.fmI = t.fmIndex; x.syncR = t.syncRatio; x.vcfPush = d("vpush"); x.warpA = t.warp; x.warpC = t.warpAt;
      // The shaper at rest, in or out, as a block leaves it once its crossfade is through (11 Nov).
      x.shapeW = x.shaping ? 1 : 0; x.shapeRun = x.shaping;
      scope::setShaping(c.shaping, t, d("dp"), d("fp"));
      std::map<long, std::vector<std::string>> events;
      for (const auto& e : splitOn(p["ev"], ';')) {
        const auto colon = e.find(':');
        events[std::strtol(e.substr(0, colon).c_str(), nullptr, 10)].push_back(e.substr(colon + 1));
      }
      std::vector<scope::Voice> voices;
      std::vector<double> out;
      double glideFrom = 0;  // the layer's last note, as the generator keeps it
      const long samples = static_cast<long>(d("samples"));
      for (long i = 0; i < samples; i++) {
        for (const auto& what : events[i]) {
          if (what == "null") scope::reconcileVoices(voices, nullptr, t, glideFrom, c);
          else if (what.rfind("cut:", 0) == 0) {
            const auto k = static_cast<std::size_t>(num(what.substr(4)));
            if (k < voices.size()) voices[k].fade = c.cutSamples;
          } else if (what.rfind("factor:", 0) == 0) {
            c.shapeFactor = static_cast<int>(num(what.substr(7)));
          } else if (what.rfind("set:", 0) == 0) {
            const auto f = splitOn(what, ':');
            const double v = num(f[2]);
            const std::map<std::string, double*> fields {
              { "attackMs", &t.env.attackMs }, { "decayMs", &t.env.decayMs }, { "sustain", &t.env.sustain },
              { "releaseMs", &t.env.releaseMs }, { "fAttackMs", &t.fenv.attackMs }, { "fDecayMs", &t.fenv.decayMs },
              { "fSustain", &t.fenv.sustain }, { "fReleaseMs", &t.fenv.releaseMs }, { "vcfCutoff", &t.vcfCutoff },
              { "vcfEnv", &t.vcfEnv }, { "vcfTrack", &t.vcfTrack }, { "amp", &t.amp },
            };
            const auto at = fields.find(f[1]);
            if (at == fields.end()) { std::fprintf(stderr, "no field %s\n", f[1].c_str()); return 2; }
            *at->second = v;
          } else {
            std::vector<scope::NoteWant> list;
            if (what != "none") {
              for (const auto& n : splitOn(what, '+')) {
                const auto f = splitOn(n, '/');
                list.push_back({ static_cast<int>(num(f[0])), num(f[1]), num(f[2]), f[3] });
              }
            }
            scope::reconcileVoices(voices, &list, t, glideFrom, c);
          }
        }
        const double bend = d("bend") + (d("bend2") - d("bend")) * static_cast<double>(i) / static_cast<double>(samples);
        // A voice reads its hand's level and cutoff as the generator glides them; here there is no glide to read.
        x.level = t.amp; x.cut = t.vcfCutoff;
        scope::sound(voices, t, bars, d("amount"), bend, d("duck"), 1 / rate, d("glide"), x, c, false, d("pglide"));
        out.insert(out.end(), c.mix.begin(), c.mix.end());
      }
      show(out);
      continue;
    }
    if (name == "lagLockRun") {
      // The core's lagLockUpdate through the steps functions_js.mjs reads; see there.
      std::map<std::string, std::string> p;
      for (std::size_t i = 1; i < w.size(); i++) { const auto eq = w[i].find('='); p[w[i].substr(0, eq)] = w[i].substr(eq + 1); }
      const double rate = num(p["rate"]);
      scope::Random random(static_cast<std::uint32_t>(num(p["seed"])));
      scope::View v;
      v.lagOn = p["on"] == "1"; v.lagAuto = p["auto"] == "1";
      bool truth = p["truth"] == "1";
      scope::PitchScratch scratch;
      const double step = scope::jsMathRound(0.2 * rate);
      std::vector<double> values;
      std::string signal = "s";
      scope::CaptureSource source;
      source.rate = rate;
      source.capacity = num(p["cap"]);
      source.latest = scope::latestFrom([&](std::size_t n) {
        std::vector<scope::Lane> lanes(1, scope::Lane(n, 0.0f));
        const double end = (static_cast<double>(values.size()) + 1) * step;
        const auto f = splitOn(signal, ':');
        for (std::size_t k = 0; k < n; k++) {
          const double t = (end - static_cast<double>(n) + static_cast<double>(k)) / rate;
          double x = 0;
          if (f[0] == "t") x = num(f[2]) * std::sin(2 * M_PI * num(f[1]) * t);
          else if (f[0] == "tn") x = num(f[2]) * std::sin(2 * M_PI * num(f[1]) * t) + num(f[3]) * (random.next() * 2 - 1);
          else if (f[0] == "c") { for (const auto& hz : splitOn(f[1], ',')) x += 0.2 * std::sin(2 * M_PI * num(hz) * t); }
          else if (f[0] == "n") x = num(f[1]) * (random.next() * 2 - 1);
          lanes[0][k] = static_cast<float>(x);
        }
        return lanes;
      });
      for (const auto& s : splitOn(p["steps"], ';')) {
        if (s == "on" || s == "off") v.lagOn = s == "on";
        else if (s == "auto" || s == "manual") v.lagAuto = s == "auto";
        else if (s == "truth" || s == "lie") truth = s == "truth";
        else if (s == "reset") v.lagLock.reset();
        else {
          const bool key = s.rfind("k:", 0) == 0;
          signal = key ? "s" : s;
          std::optional<double> played;
          if (key && truth) played = scope::midiHz(num(s.substr(2)));
          scope::lagLockUpdate(v, source, played, scratch);
        }
        values.push_back(v.lagLock ? *v.lagLock : -1);
      }
      show(values);
      continue;
    }
    if (name == "planeRun") {
      std::map<std::string, std::string> p;
      for (std::size_t i = 1; i < w.size(); i++) { const auto eq = w[i].find('='); p[w[i].substr(0, eq)] = w[i].substr(eq + 1); }
      auto d = [&](const std::string& k) { return num(p[k]); };
      const double rate = d("rate");
      scope::PlaneTone t;
      /* Each hand's order, an index into kFxOrders, as the page's tone held one
         a hand before the free rack (R1). The run is made by two racks, each
         stepping one pair through the order that pair's hand ran - B's own
         where B has a time module of its own, else A's - and both set and
         ticked alike, so each is the old plane's state for its pair. */
      int fxA = 0, fxB = 0;
      const std::map<std::string, std::function<void(double)>> fields {
        { "planeMirror", [&](double v) { t.planeMirror = static_cast<int>(v); } },
        { "planeRadius", [&](double v) { t.planeRadius = v; } }, { "planeOS", [&](double v) { t.planeOS = v; } },
        { "planeLimit", [&](double v) { t.planeLimit = static_cast<int>(v); } },
        { "planeScaleX", [&](double v) { t.planeScaleX = v; } }, { "planeScaleY", [&](double v) { t.planeScaleY = v; } },
        { "planeShear", [&](double v) { t.planeShear = v; } }, { "planeTwist", [&](double v) { t.planeTwist = v; } },
        { "planeSnap", [&](double v) { t.planeSnap = v; } },
        { "delayMix", [&](double v) { t.delayMix = v; } }, { "delayMs", [&](double v) { t.delayMs = v; } },
        { "delayFeedback", [&](double v) { t.delayFeedback = v; } },
        { "delayPingPong", [&](double v) { t.delayPingPong = v != 0; } },
        { "delayTone", [&](double v) { t.delayTone = v; } }, { "delayLowCut", [&](double v) { t.delayLowCut = v; } },
        { "delayWidth", [&](double v) { t.delayWidth = v; } }, { "delayWow", [&](double v) { t.delayWow = v; } },
        { "chorusMix", [&](double v) { t.chorusMix = v; } }, { "chorusRate", [&](double v) { t.chorusRate = v; } },
        { "chorusDepthMs", [&](double v) { t.chorusDepthMs = v; } }, { "chorusMs", [&](double v) { t.chorusMs = v; } },
        { "chorusFeedback", [&](double v) { t.chorusFeedback = v; } },
        { "phaserMix", [&](double v) { t.phaserMix = v; } }, { "phaserRate", [&](double v) { t.phaserRate = v; } },
        { "phaserDepth", [&](double v) { t.phaserDepth = v; } },
        { "phaserFeedback", [&](double v) { t.phaserFeedback = v; } },
        { "fxOrder", [&](double v) { fxA = static_cast<int>(v); } },
        { "reverbMix", [&](double v) { t.reverbMix = v; } }, { "reverbSize", [&](double v) { t.reverbSize = v; } },
        { "reverbTone", [&](double v) { t.reverbTone = v; } }, { "reverbPreMs", [&](double v) { t.reverbPreMs = v; } },
        { "reverbSpread", [&](double v) { t.reverbSpread = v; } },
        // The EQ (17 Nov): a gain of nought, as a run that names none has, leaves a band out.
        { "eqLow", [&](double v) { t.eqLow = v; } }, { "eqLowHz", [&](double v) { t.eqLowHz = v; } },
        { "eqMid", [&](double v) { t.eqMid = v; } }, { "eqMidHz", [&](double v) { t.eqMidHz = v; } },
        { "eqMidWidth", [&](double v) { t.eqMidWidth = v; } }, { "eqHigh", [&](double v) { t.eqHigh = v; } },
        { "eqHighHz", [&](double v) { t.eqHighHz = v; } }, { "eqOn", [&](double v) { t.eqOn = v != 0; } },
      };
      for (const auto& [k, set] : fields) set(d(k));
      /* The EQ's cuts (23 Nov), only where a run names them: one that names
         none has them at their ends, out, as the engine's defaults are - read
         as nought, a high cut would sit at 10 Hz and silence every run made
         before it. */
      const std::map<std::string, std::function<void(double)>> cuts {
        { "eqCutLowHz", [&](double v) { t.eqCutLowHz = v; } }, { "eqCutLowQ", [&](double v) { t.eqCutLowQ = v; } },
        { "eqCutHighHz", [&](double v) { t.eqCutHighHz = v; } }, { "eqCutHighQ", [&](double v) { t.eqCutHighQ = v; } },
      };
      for (const auto& [k, set] : cuts) if (p.count(k)) set(d(k));
      // Layer B's own shape, as the page's run holds it.
      scope::PlaneLayerTone b;
      bool bown = d("bown") == 1;
      double bturn = d("bTurn");
      const std::map<std::string, std::function<void(double)>> bfields {
        { "bown", [&](double v) { bown = v == 1; } }, { "bTurn", [&](double v) { bturn = v; } },
        { "bMirror", [&](double v) { b.planeMirror = static_cast<int>(v); } },
        { "bRadius", [&](double v) { b.planeRadius = v; } },
        { "bLimit", [&](double v) { b.planeLimit = static_cast<int>(v); } },
        { "bScaleX", [&](double v) { b.planeScaleX = v; } }, { "bScaleY", [&](double v) { b.planeScaleY = v; } },
        { "bShear", [&](double v) { b.planeShear = v; } }, { "bTwist", [&](double v) { b.planeTwist = v; } },
        { "bSnap", [&](double v) { b.planeSnap = v; } },
        { "bDelayMix", [&](double v) { b.delayMix = v; } }, { "bDelayMs", [&](double v) { b.delayMs = v; } },
        { "bDelayFeedback", [&](double v) { b.delayFeedback = v; } },
        { "bDelayPingPong", [&](double v) { b.delayPingPong = v != 0; } },
        { "bDelayTone", [&](double v) { b.delayTone = v; } }, { "bDelayLowCut", [&](double v) { b.delayLowCut = v; } },
        { "bDelayWidth", [&](double v) { b.delayWidth = v; } }, { "bDelayWow", [&](double v) { b.delayWow = v; } },
        { "bChorusMix", [&](double v) { b.chorusMix = v; } }, { "bChorusRate", [&](double v) { b.chorusRate = v; } },
        { "bChorusDepthMs", [&](double v) { b.chorusDepthMs = v; } }, { "bChorusMs", [&](double v) { b.chorusMs = v; } },
        { "bChorusFeedback", [&](double v) { b.chorusFeedback = v; } },
        { "bPhaserMix", [&](double v) { b.phaserMix = v; } }, { "bPhaserRate", [&](double v) { b.phaserRate = v; } },
        { "bPhaserDepth", [&](double v) { b.phaserDepth = v; } },
        { "bPhaserFeedback", [&](double v) { b.phaserFeedback = v; } },
        { "bFxOrder", [&](double v) { fxB = static_cast<int>(v); } },
        { "bReverbMix", [&](double v) { b.reverbMix = v; } }, { "bReverbSize", [&](double v) { b.reverbSize = v; } },
        { "bReverbTone", [&](double v) { b.reverbTone = v; } }, { "bReverbPreMs", [&](double v) { b.reverbPreMs = v; } },
        { "bReverbSpread", [&](double v) { b.reverbSpread = v; } },
        { "bEqLow", [&](double v) { b.eqLow = v; } }, { "bEqLowHz", [&](double v) { b.eqLowHz = v; } },
        { "bEqMid", [&](double v) { b.eqMid = v; } }, { "bEqMidHz", [&](double v) { b.eqMidHz = v; } },
        { "bEqMidWidth", [&](double v) { b.eqMidWidth = v; } }, { "bEqHigh", [&](double v) { b.eqHigh = v; } },
        { "bEqHighHz", [&](double v) { b.eqHighHz = v; } }, { "bEqOn", [&](double v) { b.eqOn = v != 0; } },
      };
      for (const auto& [k, set] : bfields) set(d(k));
      const std::map<std::string, std::function<void(double)>> bcuts {
        { "bEqCutLowHz", [&](double v) { b.eqCutLowHz = v; } }, { "bEqCutLowQ", [&](double v) { b.eqCutLowQ = v; } },
        { "bEqCutHighHz", [&](double v) { b.eqCutHighHz = v; } }, { "bEqCutHighQ", [&](double v) { b.eqCutHighQ = v; } },
      };
      for (const auto& [k, set] : bcuts) if (p.count(k)) set(d(k));
      std::map<long, std::vector<std::pair<std::string, double>>> events;
      for (const auto& e : splitOn(p["ev"], ';')) {
        if (e.empty()) continue;
        const auto f = splitOn(e, ':');
        events[std::strtol(f[0].c_str(), nullptr, 10)].push_back({ f[1], num(f[2]) });
      }
      scope::Rack plane(rate), planeB(rate);
      const auto order = [](int k, scope::Rack& r) {
        const char* o = scope::kFxOrders[k >= 0 && k < scope::kFxOrderCount ? k : 0];
        // Today's seven (kRackToday): the Rotary is not among them.
        int places[scope::kRackToday] = { scope::kRackPlane, scope::kRackSpace, scope::kRackEq, 0, 0, 0, scope::kRackReverb };
        for (int i = 0; i < 3; i++) places[3 + i] = o[i] == 'p' ? scope::kRackPhaser : o[i] == 'c' ? scope::kRackChorus : scope::kRackDelay;
        r.setOrder(places, scope::kRackToday);
      };
      std::vector<double> out;
      bool on = false;
      const double tw = scope::kTwoPi;
      std::array<std::array<std::array<double, 2>, 3>, 4> eqz {};  // eqat's bands' states, each pair's two channels
      for (long i = 0; i < static_cast<long>(d("samples")); i++) {
        const auto ev = events.find(i);
        if (ev != events.end()) {
          for (const auto& [field, value] : ev->second) {
            if (fields.count(field)) fields.at(field)(value); else bfields.at(field)(value);
          }
        }
        if (i % 128 == 0 || ev != events.end()) {
          // `town`, B's own time modules (timeOwn), where a run names it; all of them otherwise, as before.
          const int town = p.count("town") ? static_cast<int>(d("town")) & 63 : 63;
          scope::RackRouted routed;
          routed.twist = d("twr") == 1; routed.echo = d("ecr") == 1; routed.turn = d("btr") == 1;
          routed.phaser = d("phr") == 1; routed.reverb = d("rvr") == 1;
          const int own = (1 << scope::kRackPlane) | scope::Generator::ownOfTimeOwn(town);
          order(fxA, plane);
          order(bown && town != 0 ? fxB : fxA, planeB);
          const bool onA = plane.setup(t, routed, bown ? &b : nullptr, bturn, own);
          const bool onB = planeB.setup(t, routed, bown ? &b : nullptr, bturn, own);
          on = onA || onB;
        }
        const double di = static_cast<double>(i);
        const double rp = static_cast<float>(d("rpush") * std::sin(di * 0.0031));
        const double tp = static_cast<float>(d("tpush") * std::sin(di * 0.0047 + 1));
        const double ep = static_cast<float>(d("epush") * std::sin(di * 0.0023 + 2));
        const double etp = static_cast<float>(d("etpush") * std::sin(di * 0.0013 + 3));
        const double brp = static_cast<float>(d("brpush") * std::sin(di * 0.0029 + 0.5));
        const double btp = static_cast<float>(d("btpush") * std::sin(di * 0.0041 + 1.5));
        const double bup = static_cast<float>(d("bturnpush") * std::sin(di * 0.0017 + 0.7));
        const double bep = static_cast<float>(d("bepush") * std::sin(di * 0.0019 + 2.5));
        const double betp = static_cast<float>(d("betpush") * std::sin(di * 0.0011 + 3.5));
        const double pp = static_cast<float>(d("ppush") * std::sin(di * 0.0037 + 4));
        const double bpp = static_cast<float>(d("bppush") * std::sin(di * 0.0033 + 4.5));
        const double dtp = static_cast<float>(d("dtpush") * std::sin(di * 0.0027 + 5));
        const double bdtp = static_cast<float>(d("bdtpush") * std::sin(di * 0.0021 + 5.5));
        const double rvp = static_cast<float>(d("rvpush") * std::sin(di * 0.0026 + 6));
        const double rvsp = static_cast<float>(d("rvspush") * std::sin(di * 0.0018 + 6.5));
        const double rvtp = static_cast<float>(d("rvtpush") * std::sin(di * 0.0022 + 7));
        const double brvp = static_cast<float>(d("brvpush") * std::sin(di * 0.0024 + 7.5));
        const double brvsp = static_cast<float>(d("brvspush") * std::sin(di * 0.0016 + 8));
        const double brvtp = static_cast<float>(d("brvtpush") * std::sin(di * 0.002 + 8.5));
        double x = 0.7 * std::sin(tw * 220 * di / rate) + 0.25 * std::sin(tw * 661 * di / rate);
        double y = 0.5 * std::sin(tw * 330 * di / rate + 0.4);
        if (d("inp") == 1) { x = -0.375; y = 0.625; }
        if (d("inp") == 2 && i >= 200) { x = 0; y = 0; }
        // The same asymmetric burst on both channels, as the page's run (P9).
        // Two partials, 250 Hz and 4 kHz, the same on both channels (23 Nov): what the EQ's cuts keep and take.
        if (d("inp") == 4) x = y = 0.4 * std::sin(tw * 250 * di / rate) + 0.4 * std::sin(tw * 4000 * di / rate);
        if (d("inp") == 3) {
          const double ph = std::fmod(di * 220 / rate, 1.0);
          x = y = i < 2400 ? 0.6 * (2 * ph - 1) + 0.2 * std::sin(2 * tw * 220 * di / rate + 0.3) : 0;
        }
        /* `eqat=pre` or `eqat=post` (17 Nov): the EQ's three bands, made from the
           run's own eq fields by Plane::eqBand, put on each pair outside the
           plane - before it, or after it - with the plane's own EQ left at
           nought (the run names none), so a check can say where in the plane
           the EQ sits by which of the two the plane's own answer is. */
        const std::string eqat = p.count("eqat") ? p["eqat"] : "";
        const auto outside = [&](double& u, double& v, int pair) {
          auto& z = eqz;
          const double g[3] = { d("xLow"), d("xMid"), d("xHigh") }, f[3] = { d("xLowHz"), d("xMidHz"), d("xHighHz") };
          for (int k = 0; k < 3; k++) {
            if (g[k] == 0) continue;
            const auto c = scope::Rack::eqBand(k, g[k], f[k], d("xMidWidth"), rate);
            for (int ch = 0; ch < 2; ch++) {
              auto& st = z[static_cast<std::size_t>(2 * pair + ch)][static_cast<std::size_t>(k)];
              double& s = ch == 0 ? u : v;
              const double o = c[0] * s + st[0];
              st[0] = c[1] * s - c[3] * o + st[1]; st[1] = c[2] * s - c[4] * o;
              if (std::fabs(st[0]) < 1e-30) st[0] = 0;
              if (std::fabs(st[1]) < 1e-30) st[1] = 0;
              s = o;
            }
          }
        };
        double bx = 0.8 * y, by = 1.1 * x;
        if (eqat == "pre") { outside(x, y, 0); outside(bx, by, 1); }
        // Off, the pair as it came, and B's as it always was here (y, x), so no recorded run moves.
        if (!on && eqat.empty()) { out.insert(out.end(), { x, y, y, x }); continue; }
        if (!on) {
          if (eqat == "post") { outside(x, y, 0); outside(bx, by, 1); }
          out.insert(out.end(), { x, y, bx, by }); continue;
        }
        for (auto* r : { &plane, &planeB })
          r->tick(t, { rp, tp, ep, etp, 0, pp, dtp, rvp, rvsp, rvtp }, 1 / rate, &b,
                  { brp, btp, bep, betp, bup, bpp, bdtp, brvp, brvsp, brvtp });
        plane.step(scope::Rack::A, x, y);
        double ax = plane.x, ay = plane.y;
        // Each layer's pair once: since P4 there is no heard pair of its own.
        planeB.step(scope::Rack::B, bx, by, true);
        double qx = planeB.x, qy = planeB.y;
        if (eqat == "post") { outside(ax, ay, 0); outside(qx, qy, 1); }
        out.insert(out.end(), { ax, ay, qx, qy });
      }
      show(out);
      continue;
    }
    // Not functions_js's: a run of waveAt with the phase carried as aliastest.py
    // carried it on the page (stage 5, step 3, batch 2; core/tests/pieces/),
    // `waveRun shape hz samples rate corrected amount points`: corrected 1
    // passes the step, 0 passes nought (the code before band-limiting, the
    // control); points "-" or 256 values, a drawn cycle made into its tables.
    if (name == "waveRun") {
      const double inc = scope::kTwoPi * num(w[2]) / num(w[4]), dt = num(w[5]) == 1 ? num(w[2]) / num(w[4]) : 0;
      scope::CycleTables cycle;
      scope::WaveTables bars;
      if (w[7] != "-") { cycle = scope::cycleTables(numbers(w[7])); bars.cycle = &cycle; }
      const scope::Shape shape = scope::shapeNamed(w[1]);
      std::vector<double> out;
      double a = 0;
      for (long i = 0; i < static_cast<long>(num(w[3])); i++) {
        out.push_back(scope::waveAt(shape, a, dt, bars, num(w[6])));
        a += inc;
        if (a >= scope::kTwoPi) a -= scope::kTwoPi;
      }
      show(out);
      continue;
    }
    if (name == "hypot") {
      show({ w.size() == 3 ? scope::jsHypot({ num(w[1]), num(w[2]) }) : scope::jsHypot({ num(w[1]), num(w[2]), num(w[3]) }) });
      continue;
    }
    if (name == "lfoRun") {
      scope::Lfo lfo;
      lfo.setShape(w[1]);
      lfo.rate = num(w[2]);
      scope::Random random(static_cast<std::uint32_t>(num(w[3])));
      std::vector<double> out;
      for (long i = 0; i < static_cast<long>(num(w[4])); i++) out.push_back(scope::lfoStep(lfo, num(w[5]), random));
      show(out);
      continue;
    }
    if (name == "lowpassTaps") { show(scope::lowpassTaps(static_cast<int>(num(w[1])))); continue; }
    if (name == "shapeRun") {
      const int factor = static_cast<int>(num(w[1]));
      scope::VoiceTone t; t.drive = num(w[2]); t.fold = num(w[3]);
      scope::Shaping sh; scope::setShaping(sh, t, num(w[4]), num(w[5]));
      scope::Shaper shaper(factor, scope::lowpassTaps(factor));
      std::vector<double> out;
      for (const double x : numbers(w[6])) out.push_back(shaper.step(x, sh));
      show(out);
      continue;
    }
    if (name == "crushRun") {
      scope::VoiceTone t; t.crushHz = num(w[1]); t.crushBits = num(w[2]);
      const double rate = num(w[3]);
      scope::VoiceFx x; scope::voiceFxFor(t, x, false, false, false);
      scope::Crush z;
      std::vector<double> out;
      for (const double v : numbers(w[4])) out.push_back(scope::crushStep(z, v, t, x, rate));
      show(out);
      continue;
    }
    if (name == "vcfRun") {
      scope::VoiceTone t; t.vcfCutoff = num(w[1]); t.vcfEnv = num(w[2]); t.vcfTrack = num(w[3]); t.vcfQ = num(w[4]);
      const int type = static_cast<int>(num(w[5]));
      t.vcfType = type;
      const double note = num(w[6]), rate = num(w[7]), push = num(w[8]), k = 1 / std::fmax(0.1, t.vcfQ);
      const auto xs = numbers(w[9]), envs = numbers(w[10]);
      scope::VcfState st;
      std::vector<double> out;
      const std::string field = w.size() > 11 ? w[11] : "";
      for (std::size_t i = 0; i < xs.size(); i++) {
        if (i == 80) {
          if (field == "cutoff") t.vcfCutoff = num(w[12]);
          else if (field == "env") t.vcfEnv = num(w[12]);
          else if (field == "track") t.vcfTrack = num(w[12]);
        }
        out.push_back(scope::svfStep(st, xs[i], scope::vcfCoef(st, t, note, envs[i], push, t.vcfCutoff, rate), k, type));
      }
      show(out);
      continue;
    }
    if (name == "cycleOf") show({ scope::cycleOf(num(w[1])) });
    else if (name == "polyBlep") show({ scope::polyBlep(num(w[1]), num(w[2])) });
    else if (name == "polyBlamp") show({ scope::polyBlamp(num(w[1]), num(w[2])) });
    else if (name == "drawbarGain") show({ scope::drawbarGain(num(w[1])) });
    else if (name == "drawbarWeights") {
      const auto v = numbers(w[1]);
      std::array<double, 9> levels {}, out {};
      for (std::size_t k = 0; k < 9; k++) levels[k] = v[k];
      scope::drawbarWeights(levels, out);
      show({ out.begin(), out.end() });
    } else if (name == "intervalRatio") show({ scope::intervalRatio(static_cast<int>(num(w[1])), num(w[2]) == 1) });
    else if (name == "svfG") show({ scope::svfG(num(w[1]), num(w[2])) });
    // `biquad TYPE HZ Q RATE`: the picture filter's coefficients (capture.h),
    // b0 b1 b2 a1 a2. Not parity's: core/tests/pieces/filter.py's (stage 5,
    // step 3, batch 4), for the law against the cookbook's response.
    else if (name == "biquad") {
      const auto c = scope::biquadCoefficients(w[1], num(w[2]), num(w[3]), num(w[4]));
      show({ c.b0, c.b1, c.b2, c.a1, c.a2 });
    }
    // The EQ's band (17 Nov): `eqBand band db hz widthOct rate`, band 0 the low shelf, 1 the mid, 2 the high shelf;
    // 3 the low cut and 4 the high cut (23 Nov), their plain Q in widthOct's place.
    else if (name == "eqBand") {
      const auto c = scope::Rack::eqBand(static_cast<int>(num(w[1])), num(w[2]), num(w[3]), num(w[4]), num(w[5]));
      show({ c[0], c[1], c[2], c[3], c[4] });
    }
    // And the mid's Q for a width in octaves, as the node is given it.
    else if (name == "eqQ") show({ scope::Rack::eqWidthQ(num(w[1])) });
    else if (name == "svfRun") {
      scope::SvfState s;
      std::vector<double> out;
      for (const double x : numbers(w[4])) out.push_back(scope::svfStep(s, x, num(w[1]), num(w[2]), static_cast<int>(num(w[3]))));
      show(out);
    }
    // `svfSweep N Q RATE`: the voice filter's low pass on a seeded noise
    // (Park and Miller's), its cutoff swept every sample from 50 Hz to 18 kHz
    // three thousand times a second, as vcftest.py swept the page's own
    // svfStep until stage 5's step 6. The largest output and whether every
    // sample was finite. Not parity's: core/tests/pieces/vcf.py's.
    else if (name == "svfSweep") {
      scope::SvfState s;
      const int n = static_cast<int>(num(w[1]));
      const double q = num(w[2]), rate = num(w[3]);
      double most = 0, seed = 7, finite = 1;
      for (int i = 0; i < n; i++) {
        seed = std::fmod(seed * 16807, 2147483647.0);
        const double x = seed / 2147483647.0 * 2 - 1;
        const double fc = 50 * std::pow(360.0, 0.5 + 0.5 * std::sin(2 * std::acos(-1.0) * 3000 * i / rate));
        const double y = scope::svfStep(s, x, scope::svfG(fc, rate), 1 / q, 1);
        if (!std::isfinite(y)) finite = 0;
        most = std::max(most, std::fabs(y));
      }
      show({ most, finite });
    } else if (name == "cycleRead") {
      const auto c = tables(w[1].substr(2));
      show({ scope::cycleRead(&c, num(w[2]), num(w[3])) });
    } else if (name == "waveAt") {
      scope::WaveTables bars;
      std::array<double, 9> weights {};
      scope::CycleTables cycle;
      std::vector<scope::CycleTables> bank;
      if (w[4].rfind("T:", 0) == 0) { cycle = tables(w[4].substr(2)); bars.cycle = &cycle; }
      else if (w[4].rfind("B:", 0) == 0) {
        for (const auto& c : splitOn(w[4].substr(2), '!')) bank.push_back(tables(c));
        bars.bank = &bank;
      } else if (w[4] != "-") {
        const auto v = numbers(w[4]);
        for (std::size_t k = 0; k < 9; k++) weights[k] = v[k];
        bars.weights = &weights;
      }
      show({ scope::waveAt(scope::shapeNamed(w[1]), num(w[2]), num(w[3]), bars, num(w[5])) });
    } else { std::fprintf(stderr, "unknown call %s\n", name.c_str()); return 2; }
  }
  return 0;
}
