// scope::restoreSetup through the same setups as restore_page.py, one JSON
// line per setup in the same shape, and the same operations on the sliders,
// the morph, the menus, the switches and the buttons (see that
// file). The page's sources are registered as stand-ins with their reach, so
// a stored depth is held as the page holds it.
//   restore_cpp <setups> <sources.json>
#include <cstdio>
#include <fstream>
#include <memory>
#include <string>
#include <vector>

#include "scope/presets.h"
#include "scope/restore.h"

namespace {
using scope::Json;
Json num(double v) { return Json::number(v); }
Json str(const std::string& v) { return Json::string(std::string_view(v)); }
Json flag(bool v) { return Json::boolean(v); }

class StandIn : public scope::ModSource {
 public:
  explicit StandIn(std::string id) : ModSource(std::move(id)) {}
  double value() const override { return 0; }
};

Json layerJson(const scope::LayerSettings& t) {
  Json o = Json::object();
  o.set("shape", str(t.shapeName)); o.set("amp", num(t.amp));
  o.set("attackMs", num(t.env.attackMs)); o.set("decayMs", num(t.env.decayMs));
  o.set("sustain", num(t.env.sustain)); o.set("releaseMs", num(t.env.releaseMs));
  Json bars = Json::array();
  for (const double b : t.bars) bars.a.push_back(num(b));
  o.set("bars", bars);
  o.set("morph", num(t.morph)); o.set("width", num(t.width)); o.set("table", num(t.table));
  o.set("modRatio", num(t.modRatio)); o.set("fmIndex", num(t.fmIndex));
  o.set("warp", num(t.warp)); o.set("warpAt", num(t.warpAt)); o.set("ringMix", num(t.ringMix));
  o.set("scan", num(t.scan)); o.set("scanHold", num(t.scanHold));
  o.set("syncRatio", num(t.syncRatio)); o.set("subLevel", num(t.subLevel)); o.set("subOctave", num(t.subOctave));
  o.set("subShape", str(t.subShapeName)); o.set("unison", num(t.unison)); o.set("unisonCents", num(t.unisonCents));
  o.set("drive", num(t.drive)); o.set("fold", num(t.fold)); o.set("crushBits", num(t.crushBits)); o.set("crushHz", num(t.crushHz));
  o.set("vcfType", num(t.vcfType)); o.set("vcfCutoff", num(t.vcfCutoff)); o.set("vcfQ", num(t.vcfQ));
  o.set("vcfTrack", num(t.vcfTrack)); o.set("vcfEnv", num(t.vcfEnv));
  o.set("fAttackMs", num(t.fenv.attackMs)); o.set("fDecayMs", num(t.fenv.decayMs));
  o.set("fSustain", num(t.fenv.sustain)); o.set("fReleaseMs", num(t.fenv.releaseMs));
  return o;
}

/* The EQ (17 Nov) is printed only with --eq, a third argument: its fields
   and its sliders in every line would have made every restore run recorded
   from the page's JavaScript, before the EQ, differ from the core's by keys
   alone, and rewriting them would have handed the core its own answers in
   their place. core_tests.py's EQ section asks for them, and holds them to
   the page as it is now. */
bool gEq = false;

// Layer B's, with its own plane, echo and chorus.
Json layerBJson(const scope::LayerBSettings& t) {
  Json o = layerJson(t);
  o.set("delayMix", num(t.delayMix)); o.set("delayMs", num(t.delayMs));
  o.set("delayFeedback", num(t.delayFeedback)); o.set("delayPingPong", flag(t.delayPingPong));
  o.set("delayTone", num(t.delayTone)); o.set("delayLowCut", num(t.delayLowCut));
  o.set("delayWidth", num(t.delayWidth)); o.set("delayWow", num(t.delayWow));
  o.set("chorusMix", num(t.chorusMix)); o.set("chorusRate", num(t.chorusRate)); o.set("chorusDepthMs", num(t.chorusDepthMs));
  o.set("chorusMs", num(t.chorusMs)); o.set("chorusFeedback", num(t.chorusFeedback));
  o.set("phaserMix", num(t.phaserMix)); o.set("phaserRate", num(t.phaserRate)); o.set("phaserDepth", num(t.phaserDepth));
  o.set("phaserFeedback", num(t.phaserFeedback));
  o.set("reverbMix", num(t.reverbMix)); o.set("reverbSize", num(t.reverbSize)); o.set("reverbTone", num(t.reverbTone));
  o.set("reverbPreMs", num(t.reverbPreMs)); o.set("reverbSpread", num(t.reverbSpread));
  // The EQ (17 Nov), in the generator's units, with --eq (gEq has why).
  if (gEq) {
    o.set("eqLow", num(t.eqLow)); o.set("eqLowHz", num(t.eqLowHz)); o.set("eqMid", num(t.eqMid));
    o.set("eqMidHz", num(t.eqMidHz)); o.set("eqMidWidth", num(t.eqMidWidth)); o.set("eqHigh", num(t.eqHigh));
    o.set("eqHighHz", num(t.eqHighHz)); o.set("eqOn", flag(t.eqOn));
    // Its two cuts (23 Nov).
    o.set("eqCutLowHz", num(t.eqCutLowHz)); o.set("eqCutLowQ", num(t.eqCutLowQ));
    o.set("eqCutHighHz", num(t.eqCutHighHz)); o.set("eqCutHighQ", num(t.eqCutHighQ));
  }
  // B's own rack modules by place since the free rack's R1 (the page recorded planeOwn and timeOwn; core_tests maps them).
  o.set("own", num(t.own)); o.set("planeTurn", num(t.planeTurn));
  o.set("planeMirror", num(t.planeMirror)); o.set("planeRadius", num(t.planeRadius)); o.set("planeLimit", num(t.planeLimit));
  o.set("planeScaleX", num(t.planeScaleX)); o.set("planeScaleY", num(t.planeScaleY)); o.set("planeShear", num(t.planeShear));
  o.set("planeTwist", num(t.planeTwist)); o.set("planeSnap", num(t.planeSnap));
  return o;
}

Json toneJson(const scope::Tone& t) {
  Json o = layerJson(t);
  o.set("freq", num(t.freq)); o.set("interval", num(t.interval));
  o.set("octaves", num(t.octaves)); o.set("just", flag(t.just)); o.set("phase", num(t.phase));
  o.set("pitchBend", num(t.pitchBend)); o.set("vibrato", num(t.vibrato));
  // The kind and the drawings' fields were here too until G2: the tone has none of them now.
  o.set("inputMode", num(t.inputMode)); o.set("inputDepth", num(t.inputDepth));
  o.set("shapeOS", num(t.shapeOS));
  o.set("glideMs", num(t.glideMs)); o.set("qMask", num(t.qMask)); o.set("qGlideMs", num(t.qGlideMs));
  o.set("scoreDecayMs", num(t.scoreDecayMs)); o.set("scoreLevel", num(t.scoreLevel));
  // The Output (G7): never a setup's, so a restore leaves it where a hand put it, on both sides.
  o.set("output", num(t.output));
  // And the Width (12 Nov), the same.
  o.set("stereoWidth", num(t.stereoWidth));
  // How long a switched stage crossfades (11 Nov): no setup's either, so a restore leaves it.
  o.set("switchMs", num(t.switchMs));
  o.set("heldRamp", num(t.heldRamp));
  o.set("planeMirror", num(t.planeMirror)); o.set("planeRadius", num(t.planeRadius)); o.set("planeOS", num(t.planeOS));
  o.set("planeLimit", num(t.planeLimit)); o.set("planeScaleX", num(t.planeScaleX)); o.set("planeScaleY", num(t.planeScaleY));
  o.set("planeShear", num(t.planeShear)); o.set("planeTwist", num(t.planeTwist));
  o.set("planeSnap", num(t.planeSnap)); o.set("delayMix", num(t.delayMix)); o.set("delayMs", num(t.delayMs));
  o.set("delayFeedback", num(t.delayFeedback)); o.set("delayPingPong", flag(t.delayPingPong));
  o.set("delayTone", num(t.delayTone)); o.set("delayLowCut", num(t.delayLowCut));
  o.set("delayWidth", num(t.delayWidth)); o.set("delayWow", num(t.delayWow));
  o.set("chorusMix", num(t.chorusMix)); o.set("chorusRate", num(t.chorusRate)); o.set("chorusDepthMs", num(t.chorusDepthMs));
  o.set("chorusMs", num(t.chorusMs)); o.set("chorusFeedback", num(t.chorusFeedback));
  o.set("phaserMix", num(t.phaserMix)); o.set("phaserRate", num(t.phaserRate)); o.set("phaserDepth", num(t.phaserDepth));
  o.set("phaserFeedback", num(t.phaserFeedback));
  o.set("reverbMix", num(t.reverbMix)); o.set("reverbSize", num(t.reverbSize)); o.set("reverbTone", num(t.reverbTone));
  o.set("reverbPreMs", num(t.reverbPreMs)); o.set("reverbSpread", num(t.reverbSpread));
  // The EQ (17 Nov), in the generator's units, with --eq (gEq has why).
  if (gEq) {
    o.set("eqLow", num(t.eqLow)); o.set("eqLowHz", num(t.eqLowHz)); o.set("eqMid", num(t.eqMid));
    o.set("eqMidHz", num(t.eqMidHz)); o.set("eqMidWidth", num(t.eqMidWidth)); o.set("eqHigh", num(t.eqHigh));
    o.set("eqHighHz", num(t.eqHighHz)); o.set("eqOn", flag(t.eqOn));
    // Its two cuts (23 Nov).
    o.set("eqCutLowHz", num(t.eqCutLowHz)); o.set("eqCutLowQ", num(t.eqCutLowQ));
    o.set("eqCutHighHz", num(t.eqCutHighHz)); o.set("eqCutHighQ", num(t.eqCutHighQ));
  }
  o.set("menvOwn", flag(t.menvOwn)); o.set("menvEvery", flag(t.menvEvery)); o.set("menvAttackMs", num(t.menv.attackMs)); o.set("menvDecayMs", num(t.menv.decayMs));
  o.set("menvSustain", num(t.menv.sustain)); o.set("menvReleaseMs", num(t.menv.releaseMs));
  return o;
}

const char* modeName(scope::NoteMode m) { return m == scope::NoteMode::Mono ? "mono" : m == scope::NoteMode::Poly ? "poly" : "dyad"; }
const char* whichName(scope::DrawWhich w) {
  return w == scope::DrawWhich::Lowest ? "lowest" : w == scope::DrawWhich::Highest ? "highest" : w == scope::DrawWhich::Recent ? "recent" : "outer";
}
}  // namespace

int main(int argc, char** argv) {
  // The panel's table as the core has it, in restore_page.py --controls's shape.
  if (argc == 2 && std::string(argv[1]) == "--controls") {
    Json ranges = Json::object(), selects = Json::object();
    // Every one the panel has, the rack's instances' by their ids (R2).
    scope::forEachRange([&](const std::string& id, const scope::RangeSpec& r) {
      Json o = Json::object();
      o.set("min", num(r.min)); o.set("max", num(r.max)); o.set("step", num(r.step)); o.set("value", num(r.value));
      ranges.set(std::string_view(id), o);
    });
    scope::forEachSelect([&](const std::string& id, const scope::SelectSpec& sel) {
      Json o = Json::object(), options = Json::array();
      std::string_view all = sel.options ? sel.options : "";
      for (; sel.options;) {
        const std::size_t sep = all.find('\x1f');
        options.a.push_back(Json::string(all.substr(0, sep)));
        if (sep == std::string_view::npos) break;
        all.remove_prefix(sep + 1);
      }
      o.set("options", options); o.set("value", Json::string(std::string_view(sel.value)));
      selects.set(std::string_view(id), o);
    });
    Json out = Json::object();
    Json morph = Json::array();
    for (const char* id : scope::kMorphIds) morph.a.push_back(Json::string(std::string_view(id)));
    out.set("ranges", ranges); out.set("selects", selects); out.set("morph", morph);
    std::printf("%s\n", scope::utf16To8(scope::jsonStringify(out)).c_str());
    return 0;
  }
  // The library as the core has it, in the page's PRESETS shape.
  if (argc == 2 && std::string(argv[1]) == "--base") {
    std::printf("%s\n", scope::utf16To8(scope::jsonStringify(scope::baseSetup())).c_str());
    return 0;
  }
  if (argc == 2 && std::string(argv[1]) == "--library") {
    Json out = Json::array();
    for (const auto& p : scope::presets()) {
      if (out.a.empty() || scope::utf16To8(out.a.back().a[0].s) != p.section) {
        Json section = Json::array();
        section.a.push_back(str(p.section)); section.a.push_back(Json::array());
        if (!p.kind.empty()) section.a.push_back(str(p.kind));
        out.a.push_back(section);
      }
      Json entry = Json::array();
      entry.a.push_back(str(p.name)); entry.a.push_back(p.setup); entry.a.push_back(Json::string(p.blurb));
      if (!p.listen.empty() || !p.watch.empty()) {
        Json lines = Json::array();
        lines.a.push_back(Json::string(p.listen)); lines.a.push_back(Json::string(p.watch));
        entry.a.push_back(lines);
      }
      out.a.back().a[1].a.push_back(entry);
    }
    std::printf("%s\n", scope::utf16To8(scope::jsonStringify(out)).c_str());
    return 0;
  }
  if (argc < 3) { std::fprintf(stderr, "usage: restore_cpp <setups> <sources.json> [--eq]\n"); return 2; }
  gEq = argc > 3 && std::string(argv[3]) == "--eq";
  std::vector<scope::Lfo> lfos(2);
  lfos[0].rate = 0.2; lfos[0].depth = 0.5; lfos[1].rate = 0.5; lfos[1].depth = 0.3;
  lfos[0].phase = lfos[1].phase = 1;  // as restore_page.py leaves the page's
  scope::Generator gen(48000, scope::slot::Used, lfos);
  scope::GeneratorNotes notes(gen);
  scope::Keyboard keys(notes);
  // The page in the harness has no keyboard plugged in, and since 10 Nov its
  // gate, its chord and its layers no longer ask: told nothing, as the
  // plugin's and the site's instrument are, the keyboard here is present.
  scope::Matrix matrix;
  scope::Brain brain;
  keys.setLayerPanel([&] { scope::syncLayerPanel(brain, gen, keys); });
  std::vector<std::unique_ptr<StandIn>> standIns;
  {
    std::ifstream f(argv[2]);
    std::string text((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    const auto list = scope::jsonParse(scope::utf8To16(text));
    for (const auto& s : list->a) {
      auto in = std::make_unique<StandIn>(scope::utf16To8(s.get("id")->s));
      in->reach = s.get("reach")->n;
      in->reachVaries = s.get("varies")->b;
      in->event = s.get("event")->b;
      matrix.registerSource(in.get());
      standIns.push_back(std::move(in));
    }
  }
  std::ifstream file(argv[1]);
  double held = 0;  // what the matrix pushes the fader by each frame
  for (std::string line; std::getline(file, line);) {
    if (line.empty()) continue;
    const auto setup = scope::jsonParse(scope::utf8To16(line));
    const Json* op = setup->isObject() ? setup->get("op") : nullptr;
    brain.morphMod = held;  // the frame before each line, as restore_page.py has it
    scope::morphStep(brain, gen, keys, lfos);
    if (op) {
      const std::string what = scope::utf16To8(op->s);
      /* The scenarios name the rack's controls as the page did when they were recorded, before R2 made
         them the instances' (2 Dec); read as the first instance's, as a plugin state saved then is
         (rackControlRenamed), so the recordings' inputs, and the runs they key, stay as they are. */
      const std::string id = setup->get("id") ? std::string(scope::rackControlRenamed(scope::utf16To8(setup->get("id")->s))) : std::string();
      const Json* value = setup->get("value");
      const std::u16string written = value ? scope::jsToString(*value) : u"undefined";
      if (what == "slider") scope::moveSlider(id, written, brain, gen, keys, lfos);
      else if (what == "store") scope::morphStore(brain, setup->get("end")->s == u"b");
      else if (what == "pos") {
        brain.panel.setRange("morphPos", written);
        scope::morphFader(brain);
        scope::morphStep(brain, gen, keys, lfos);
      } else if (what == "mod") { brain.morphMod = value->n; scope::morphStep(brain, gen, keys, lfos); }
      else if (what == "hold") { held = brain.morphMod = value->n; scope::morphStep(brain, gen, keys, lfos); }
      else if (what == "step") scope::morphStep(brain, gen, keys, lfos);
      else if (what == "change") {
        const bool checked = value && value->type == Json::Type::Bool && value->b;
        scope::controlChange(id, written, checked, brain, gen, keys, lfos);
      } else if (what == "click") scope::controlClick(id, brain, gen, keys, &matrix);
      else if (what == "fade") scope::fadeFromPage(matrix, value ? *value : Json::null());
      // The screen's keys open or shut, which moved whether the layers were on
      // until 10 Nov; the page's frame still runs, and nothing else here moves.
      else if (what == "keys") keys.frame();
    } else {
      /* A setup in today's names, as the page's restore was handed it, brought
         up to date by the free rack's version-17 pass as a code from before it is. */
      Json given = *setup;
      const Json* v = given.type == Json::Type::Object ? given.get("v") : nullptr;
      if (!(v && v->type == Json::Type::Number && v->n >= 17)) scope::migrateRack16(given);
      scope::restoreSetup(given, brain, gen, keys, matrix, lfos);
    }
    /* The lanes a layout draws, as the page's frame has them (syncLayers,
       buildLaneRows, fitChannels) and the instrument's layOutPicture: four
       while each hand draws a figure, else two. Until 10 Nov no keyboard
       here meant no layers, and two lanes always; with the layers on for a
       split with no keyboard, the X-Y menus offer four on the page. */
    {
      const int lanes = notes.layout() == scope::Layout::Each ? 4 : 2;
      if (brain.view.lanes != lanes) {
        brain.view.lanes = lanes;
        brain.panel.setLanes(lanes);
        brain.view.capture.channels.resize(static_cast<std::size_t>(lanes));
        scope::fitView(brain);
      }
    }

    Json out = Json::object();
    out.set("error", Json::null());
    out.set("a", toneJson(gen.tone()));
    // The rack's order (R1), by its instances' codes: the page recorded an index into kFxOrders.
    {
      std::string order;
      for (int k = 0; k < gen.rack().count(); k++) order += std::string(order.empty() ? "" : " ") + scope::kRackCodes[gen.rack().kindOf(gen.rack().at(k))];
      out.set("rack", str(order));
    }
    out.set("b", layerBJson(gen.toneB()));
    const auto k = keys.settings();
    Json midi = Json::object();
    midi.set("mode", str(modeName(k.mode)));
    Json draws = Json::array();
    for (const auto& d : k.draws) { Json o = Json::object(); o.set("count", num(d.count)); o.set("which", str(whichName(d.which))); draws.a.push_back(o); }
    midi.set("draws", draws);
    Json layers = Json::object();
    layers.set("mode", str(k.layers == scope::LayerMode::Split ? "split" : k.layers == scope::LayerMode::Layer ? "layer" : "off"));
    layers.set("point", num(k.point)); layers.set("pair", str(k.against ? "against" : "each"));
    midi.set("layers", layers);
    midi.set("polyJust", flag(k.polyJust)); midi.set("hold", flag(k.hold));
    midi.set("truth", flag(k.truth)); midi.set("follow", flag(k.follow));
    midi.set("bendRange", num(keys.bendRange()));
    midi.set("wheelTo", str(scope::utf16To8(scope::expressName(keys.wheelTo()))));
    midi.set("pressureTo", str(scope::utf16To8(scope::expressName(keys.pressureTo()))));
    out.set("midi", midi);
    Json panel = Json::object();
    panel.set("freq", str(scope::jsNumberToString(keys.panel().freq)));
    panel.set("interval", str(brain.panel.select("interval")));
    panel.set("keysInterval", num(keys.panel().interval));
    out.set("panel", panel);
    Json lfoList = Json::array();
    for (int i = 0; i < 2; i++) {
      Json o = Json::object();
      o.set("shape", brain.lfo[static_cast<std::size_t>(i)].shape);
      o.set("rate", num(lfos[static_cast<std::size_t>(i)].rate)); o.set("depth", num(lfos[static_cast<std::size_t>(i)].depth));
      o.set("free", num(brain.lfo[static_cast<std::size_t>(i)].free)); o.set("sync", str(brain.lfo[static_cast<std::size_t>(i)].sync));
      o.set("phase", num(lfos[static_cast<std::size_t>(i)].phase)); o.set("epoch", num(lfos[static_cast<std::size_t>(i)].epoch));
      const scope::Lfo& plays = lfos[static_cast<std::size_t>(i)];
      o.set("plays", plays.random ? str("random") : num(scope::waveAt(plays.shape, 1)));
      lfoList.a.push_back(o);
    }
    out.set("lfos", lfoList);
    out.set("mod", str(scope::Matrix::encode(matrix.routings())));
    out.set("kept", str(scope::Matrix::encode(matrix.kept())));
    // The upper hand's own depths (G6), as modB writes them.
    out.set("keptB", str(scope::Matrix::encodeB(matrix.kept())));
    {
      // The hands (G6): the sections the upper hand has its own of, and the Picture section's two on each.
      Json hands = Json::object(), own = Json::array(), picture = Json::array();
      for (int k = 0; k < scope::kHandSections; k++)
        if (brain.handOwn[static_cast<std::size_t>(k)]) own.a.push_back(str(scope::handSections()[static_cast<std::size_t>(k)].name));
      for (const auto& h : brain.pictureHands) { Json p = Json::array(); p.a.push_back(num(h.amount)); p.a.push_back(num(h.strike)); picture.a.push_back(p); }
      hands.set("own", own); hands.set("picture", picture); hands.set("edit", num(keys.edit()));
      out.set("hands", hands);
    }
    {
      Json silent = Json::array();
      for (const auto& id : matrix.silent()) silent.a.push_back(str(id));
      out.set("silent", silent);
    }
    Json key = Json::object();
    key.set("root", num(brain.keyRoot)); key.set("scale", str(brain.keyScale)); key.set("quantise", flag(brain.quantise));
    key.set("glide", num(brain.quantiseGlide)); key.set("bpm", num(brain.clock.set));
    out.set("key", key);
    Json score = Json::object();
    score.set("on", flag(brain.score.on)); score.set("step", str(brain.score.step)); score.set("voices", num(brain.score.voices));
    score.set("low", num(brain.score.low)); score.set("octaves", num(brain.score.octaves));
    out.set("score", score);
    Json arp = Json::object();
    arp.set("mode", str(brain.arp.mode)); arp.set("rate", str(brain.arp.rate)); arp.set("octaves", str(brain.arp.octaves));
    out.set("arp", arp);
    Json arpPlays = Json::object();
    arpPlays.set("mode", str(keys.arp().mode)); arpPlays.set("rate", str(keys.arp().rate));
    arpPlays.set("octaves", num(keys.arp().octaves));
    out.set("arpPlays", arpPlays);
    {
      Json fade = Json::object(), envs = Json::array();
      const auto mode = matrix.fadeMode();
      fade.set("mode", str(mode == scope::FadeMode::In ? "in" : mode == scope::FadeMode::Out ? "out" : mode == scope::FadeMode::Both ? "both" : "off"));
      for (int i = 0; i < 2; i++) {
        const auto& e = matrix.fadeEnvelope(i);
        Json o = Json::object();
        o.set("delay", num(e.delay)); o.set("attack", num(e.attack)); o.set("attackMid", num(e.attackMid));
        o.set("decay", num(e.decay)); o.set("decayMid", num(e.decayMid)); o.set("sustain", num(e.sustain));
        o.set("release", num(e.release)); o.set("releaseMid", num(e.releaseMid));
        o.set("restart", flag(e.restart)); o.set("loop", flag(e.loop));
        envs.a.push_back(o);
      }
      fade.set("envs", envs);
      out.set("fade", fade);
    }
    out.set("panelLayer", num(brain.panelLayer));
    Json menus = Json::object();
    for (const char* id : { "shape", "oscRatio", "oscSubOct", "oscSubShape", "oscUnison", "shpBits", "shpRate", "vcfType",
                            "pl1-mirror", "pl1-limit", "pl1-snap" })
      menus.set(std::string_view(id), str(brain.panel.select(id)));
    out.set("menus", menus);
    Json morph = Json::object();
    morph.set("a", str(scope::encodeMorphEnd(brain.morphA, scope::morphHome)));
    morph.set("b", str(scope::encodeMorphEnd(brain.morphB, [&](const std::string& id) {
      if (brain.morphA) for (const auto& [mid, v] : *brain.morphA) if (mid == id) return v;
      return scope::morphHome(id);
    })));
    morph.set("pos", num(brain.morphPos));
    out.set("morph", morph);
    Json photo = Json::object();
    photo.set("on", flag(brain.photo.on)); photo.set("u", num(brain.photo.u)); photo.set("v", num(brain.photo.v));
    out.set("photo", photo);
    // Scan's softness as the brain holds it, and the persistence menu's value, its sixth option included (P7a).
    Json scan = Json::object();
    scan.set("soft", num(brain.scanSoft)); scan.set("persistence", str(brain.panel.select("persistence")));
    // P7b's: the strike as a fraction and what each layer's Scan reads, the brain's own and not the panel's.
    scan.set("strike", num(brain.scanStrike)); scan.set("strikeB", num(brain.scanStrikeB));
    Json reads = Json::array();
    for (const auto& r : brain.scanReads) reads.a.push_back(str(r));
    scan.set("reads", reads);
    out.set("scan", scan);
    {
      Json moves = Json::array();
      for (const auto& m : brain.pictureMoves) moves.a.push_back(str(m));
      for (const char* id : { "pictureMovesA", "pictureMovesB" }) moves.a.push_back(str(brain.panel.select(id)));
      out.set("pictureMoves", moves);
    }
    {
      const auto& w = brain.view;
      const auto& v = w.capture;
      Json view = Json::object();
      view.set("timebase", num(w.timebase)); view.set("level", num(v.level)); view.set("position", num(v.position));
      view.set("holdoffMs", num(v.holdoffMs)); view.set("edge", str(w.edge)); view.set("trigSource", num(w.trigSource));
      view.set("mode", str(w.mode));
      Json lanes = Json::array();
      for (std::size_t i = 0; i < 2; i++) {
        Json c = Json::object();
        c.set("on", flag(v.channels[i].on)); c.set("ac", flag(v.channels[i].ac));
        c.set("fsDb", num(v.channels[i].fsDb)); c.set("offset", num(v.channels[i].offset));
        lanes.a.push_back(c);
      }
      view.set("channels", lanes);
      view.set("midSide", flag(v.midSide)); view.set("acHz", num(v.acHz)); view.set("lagOn", flag(v.lagOn));
      view.set("lagMs", num(v.lagMs)); view.set("lagAuto", flag(v.lagAuto)); view.set("rotate", num(v.rotate));
      Json filter = Json::object();
      filter.set("on", flag(v.filter.on)); filter.set("type", str(v.filter.type));
      filter.set("cutoff", num(v.filter.cutoff)); filter.set("res", num(v.filter.res));
      view.set("filter", filter);
      view.set("analyseAt", str(w.analyseAt)); view.set("measureAt", str(w.measureAt));
      Json xy = Json::array(); xy.a.push_back(num(w.xy[0])); xy.a.push_back(num(w.xy[1]));
      view.set("xy", xy);
      view.set("beam", str(w.screen.beam)); view.set("beamXY", flag(w.screen.beamXY)); view.set("beamYT", flag(w.screen.beamYT));
      view.set("display", str(w.screen.display)); view.set("persistence", num(w.screen.persistence));
      view.set("span", num(w.spectroSpan)); view.set("zoomStep", num(w.zoomStep)); view.set("zoom", num(w.screen.zoom));
      view.set("stack", flag(w.screen.stack));
      out.set("view", view);
    }
    Json ranges = Json::object();
    scope::forEachRange([&](const std::string& id, const scope::RangeSpec&) {
      if (id == "lfoRate0") return;
      if (!gEq && id.substr(0, 2) == "eq") return;
      ranges.set(std::string_view(id), num(brain.panel.range(id)));
    });
    out.set("ranges", ranges);
    {
      const auto sums = [](const std::vector<double>& v) {
        double a = 0, b = 0;
        for (std::size_t i = 0; i < v.size(); i++) { a += v[i] * static_cast<double>(i + 1); b += v[i] * v[i]; }
        Json o = Json::array(); o.a.push_back(num(a)); o.a.push_back(num(b));
        return o;
      };
      const auto digest = [&](const scope::CycleTables* c) {
        if (!c) return Json::null();
        Json o = Json::object(), levels = Json::array();
        o.set("most", num(c->most));
        for (const auto& t : c->levels) {
          Json row = Json::array();
          row.a.push_back(num(static_cast<double>(t.size())));
          for (const auto& x : sums(t).a) row.a.push_back(x);
          row.a.push_back(num(t[0])); row.a.push_back(num(t[517]));
          levels.a.push_back(row);
        }
        o.set("levels", levels);
        return o;
      };
      Json cycles = Json::object(), codes = Json::array(), points = Json::array(), bank = Json::array();
      codes.a.push_back(str(scope::cycleIsDefault(brain.cycles[0], 0) ? "" : scope::encodeCycle(brain.cycles[0])));
      codes.a.push_back(str(scope::encodeCycleSlots(brain.cycles)));
      for (const auto& slot : brain.cycles) points.a.push_back(sums(slot));
      if (gen.tone().wavetable) for (const auto& c : *gen.tone().wavetable) bank.a.push_back(digest(&c));
      cycles.set("codes", codes); cycles.set("points", points);
      cycles.set("cycle", digest(gen.tone().cycle.get())); cycles.set("bank", bank);
      out.set("cycles", cycles);
      // The figures made of strokes - the word, the path, the drawing, and which was sent - until G2.
    }
    const auto& p = brain.plane;
    Json plane = Json::object();
    plane.set("mirror", num(p.mirror)); plane.set("limit", num(p.limit)); plane.set("radius", num(p.radius)); plane.set("os", num(p.os));
    plane.set("twist", num(p.twist)); plane.set("snap", num(p.snap));
    plane.set("scaleX", num(p.scaleX)); plane.set("scaleY", num(p.scaleY)); plane.set("shear", num(p.shear));
    out.set("plane", plane);
    const auto& q = brain.planeB;
    Json planeB = Json::object();
    planeB.set("own", flag(q.own)); planeB.set("mirror", num(q.mirror)); planeB.set("limit", num(q.limit));
    planeB.set("radius", num(q.radius)); planeB.set("twist", num(q.twist));
    planeB.set("snap", num(q.snap)); planeB.set("scaleX", num(q.scaleX)); planeB.set("scaleY", num(q.scaleY));
    planeB.set("shear", num(q.shear)); planeB.set("turn", num(q.turn));
    out.set("planeB", planeB);
    const auto echoJson = [&](const scope::Brain::EchoState& e) {
      Json echo = Json::object();
      echo.set("mix", num(e.mix)); echo.set("ms", num(e.ms)); echo.set("sync", str(e.sync)); echo.set("feedback", num(e.feedback));
      echo.set("pingPong", flag(e.pingPong)); echo.set("chorus", num(e.chorus)); echo.set("rate", num(e.rate));
      echo.set("tone", num(e.tone)); echo.set("lowCut", num(e.lowCut)); echo.set("width", num(e.width)); echo.set("wow", num(e.wow));
      echo.set("depthMs", num(e.depthMs)); echo.set("centreMs", num(e.centreMs)); echo.set("chorusFeedback", num(e.chorusFeedback));
      echo.set("phaser", num(e.phaser)); echo.set("phRate", num(e.phRate)); echo.set("phDepth", num(e.phDepth));
      echo.set("phFeedback", num(e.phFeedback));
      // The EQ's (17 Nov), as the page's echo holds it, with --eq.
      if (gEq) {
        echo.set("eqLow", num(e.eqLow)); echo.set("eqLowPos", num(e.eqLowPos)); echo.set("eqMid", num(e.eqMid));
        echo.set("eqMidPos", num(e.eqMidPos)); echo.set("eqWidth", num(e.eqWidth)); echo.set("eqHigh", num(e.eqHigh));
        echo.set("eqHighPos", num(e.eqHighPos)); echo.set("eqOn", flag(e.eqOn));
        echo.set("eqCutLowPos", num(e.eqCutLowPos)); echo.set("eqCutLowQ", num(e.eqCutLowQ));
        echo.set("eqCutHighPos", num(e.eqCutHighPos)); echo.set("eqCutHighQ", num(e.eqCutHighQ));
        // Each band's switch (23 Nov).
        echo.set("eqCutLowOn", flag(e.eqCutLowOn)); echo.set("eqLowOn", flag(e.eqLowOn)); echo.set("eqMidOn", flag(e.eqMidOn));
        echo.set("eqHighOn", flag(e.eqHighOn)); echo.set("eqCutHighOn", flag(e.eqCutHighOn));
      }
      return echo;
    };
    out.set("echo", echoJson(brain.echo));
    out.set("echoB", echoJson(brain.echoB));
    std::printf("%s\n", scope::utf16To8(scope::jsonStringify(out)).c_str());
  }
  return 0;
}
