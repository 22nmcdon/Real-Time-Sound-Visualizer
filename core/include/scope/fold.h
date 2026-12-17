// The setup of everything that is playing, at full precision: the fold (A3,
// plugin/PLAN.md, "The plugin's state"). A saved state used to be the setup
// loaded and every hand on it since, replayed on opening; it is now this - a
// plain setup at kSetupVersion with every hand folded in - so a later pass
// that changes a field's meaning migrates the state as it migrates any
// setup, which hands in the controls' units could not be.
//
// It is the page's snapshot() and snapshotFace() (web/scope.html) written
// over the core's state, field for field - but not to the page's precision.
// The page writes most module fields as whole percents and routing depths to
// three places, which is fine for a setup the page made from its own sliders
// and loses what a host's automation or the plugin's hands put there (a
// Plane amount in halves of a percent, a depth with every digit). So every
// number here is written as the value restoreSetup turns back into exactly
// the double the state holds: where restore divides by a hundred, the number
// whose hundredth is that double (`exactly`), found and checked rather than
// assumed. The proof is the round trip, core_tests.py's "the fold": a state
// folded, reopened and played makes the same samples as its hands replayed.
//
// What is not the core's - the screen's panes, its ink, the graticule, which
// the face keeps and never sends the plugin as hands - is the setup loaded's,
// as it always was in a saved state.
#pragma once

#include <cmath>
#include <limits>
#include <string>
#include <vector>

#include "scope/restore.h"

namespace scope {

namespace fold_detail {

/* The number restore reads back as `target` through `law`: the plain guess
   (the state's value times what restore divides by) when it comes back
   exactly, which is nearly always; else the nearest few doubles either side
   of it. A shorter number is tried first, so a slider's whole percent is
   written as one - the face reads the field too, and shows 40 rather than
   40.00000000000001. A double no number reaches is written as the guess, and
   the round trip's check says so. */
template <class Law>
double exactly(double target, double guess, Law law) {
  if (!std::isfinite(guess) || !std::isfinite(target)) return guess;
  for (const double scale : { 1.0, 10.0, 100.0, 1e3, 1e4, 1e6 }) {
    const double r = std::round(guess * scale) / scale;
    if (law(r) == target) return r;
  }
  if (law(guess) == target) return guess;
  double up = guess, down = guess;
  for (int k = 0; k < 64; ++k) {
    up = std::nextafter(up, std::numeric_limits<double>::infinity());
    if (law(up) == target) return up;
    down = std::nextafter(down, -std::numeric_limits<double>::infinity());
    if (law(down) == target) return down;
  }
  return guess;
}
// The commonest law: restore divides by `by`.
inline double over(double target, double by) { return exactly(target, target * by, [by](double v) { return v / by; }); }

/* A number as plain decimal digits, never an exponent: a routing's depth in
   `mod` (Matrix::decode takes digits, a point and a sign, and drops a routing
   written "1e-7"). Its shortest text, with an exponent's point moved by hand,
   which is the same number to any reader. */
inline std::string plainNumber(double v) {
  std::string s = jsNumberToString(v);
  const std::size_t e = s.find('e');
  if (e == std::string::npos) return s;
  const bool negative = s[0] == '-';
  std::string mantissa = s.substr(negative ? 1 : 0, e - (negative ? 1 : 0));
  const int exp = std::stoi(s.substr(e + 1));
  std::string digits;
  int point = 0;  // digits before the point in the mantissa
  for (const char c : mantissa) {
    if (c == '.') continue;
    digits += c;
  }
  const std::size_t dot = mantissa.find('.');
  point = static_cast<int>(dot == std::string::npos ? mantissa.size() : dot) + exp;
  std::string out;
  if (point <= 0) out = "0." + std::string(static_cast<std::size_t>(-point), '0') + digits;
  else if (point >= static_cast<int>(digits.size())) out = digits + std::string(static_cast<std::size_t>(point) - digits.size(), '0');
  else out = digits.substr(0, static_cast<std::size_t>(point)) + "." + digits.substr(static_cast<std::size_t>(point));
  return negative ? "-" + out : out;
}
inline std::string routingsText(const std::vector<Routing>& list, bool upper) {
  std::string out;
  for (const auto& r : list) {
    if (upper && !r.amountB) continue;
    if (!out.empty()) out += ";";
    out += r.sourceId + ">" + r.destId + "@" + plainNumber(upper ? *r.amountB : r.amount);
  }
  return out;
}

/* A rack module's fields under the face's names (forFaceRenames), A's and,
   while the upper hand has its own, B's: what echoReadA and echoReadB, and
   the plane's reading in restoreSetup, read back. `first` is the first-made
   Plane, which has the matrix and B's turn a further one has not. */
inline void echoFace(Json& o, int kind, const Brain::EchoState& e, bool b) {
  const auto n = [&](const char* a, const char* bn, double v) { o.set(b ? bn : a, Json::number(v)); };
  const auto w = [&](const char* a, const char* bn, std::string_view v) { o.set(b ? bn : a, Json::string(v)); };
  const auto f = [&](const char* a, const char* bn, bool v) { o.set(b ? bn : a, Json::boolean(v)); };
  if (kind == kRackDelay) {
    n("delayMix", "bDelayMix", over(e.mix, 100)); n("delayMs", "bDelayMs", e.ms); w("delaySync", "bDelaySync", e.sync);
    n("delayFeedback", "bDelayFeedback", over(e.feedback, 100)); f("delayPingPong", "bDelayPingPong", e.pingPong);
    n("delayTone", "bDelayTone", over(e.tone, 100)); n("delayLowCut", "bDelayLowCut", over(e.lowCut, 100));
    n("delayWidth", "bDelayWidth", over(e.width, 100)); n("delayWow", "bDelayWow", over(e.wow, 100));
    w("delayFade", "bDelayFade", e.phosphor ? "phosphor" : "even"); n("delayShift", "bDelayShift", over(e.shiftHz, 10));
  } else if (kind == kRackChorus) {
    n("chorusMix", "bChorusMix", over(e.chorus, 100)); n("chorusRate", "bChorusRate", over(e.rate, 100));
    n("chorusDepth", "bChorusDepth", over(e.depthMs, 10)); n("chorusTime", "bChorusTime", over(e.centreMs, 10));
    n("chorusFeedback", "bChorusFeedback", over(e.chorusFeedback, 100));
    w("chorusMode", "bChorusMode", e.drift ? "drift" : "chorus"); n("driftCopies", "bDriftCopies", e.driftCopies);
    n("driftWander", "bDriftWander", over(e.driftWander, 100)); n("driftWidth", "bDriftWidth", over(e.driftWidth, 100));
  } else if (kind == kRackPhaser) {
    n("phaserMix", "bPhaserMix", over(e.phaser, 100)); n("phaserRate", "bPhaserRate", over(e.phRate, 100));
    n("phaserDepth", "bPhaserDepth", over(e.phDepth, 100)); n("phaserFeedback", "bPhaserFeedback", over(e.phFeedback, 100));
  } else if (kind == kRackReverb) {
    n("reverbMix", "bReverbMix", over(e.rvMix, 100)); n("reverbSize", "bReverbSize", over(e.rvSize, 100));
    n("reverbTone", "bReverbTone", over(e.rvTone, 100)); n("reverbPre", "bReverbPre", e.rvPre);
    n("reverbSpread", "bReverbSpread", over(e.rvSpread, 100));
  } else if (kind == kRackEq) {
    n("eqLow", "bEqLow", over(e.eqLow, 10)); n("eqLowFreq", "bEqLowFreq", e.eqLowPos);
    n("eqMid", "bEqMid", over(e.eqMid, 10)); n("eqMidFreq", "bEqMidFreq", e.eqMidPos);
    n("eqMidWidth", "bEqMidWidth", over(e.eqWidth, 10)); n("eqHigh", "bEqHigh", over(e.eqHigh, 10));
    n("eqHighFreq", "bEqHighFreq", e.eqHighPos); n("eqCutLowFreq", "bEqCutLowFreq", e.eqCutLowPos);
    n("eqCutLowQ", "bEqCutLowQ", over(e.eqCutLowQ, 100)); n("eqCutHighFreq", "bEqCutHighFreq", e.eqCutHighPos);
    n("eqCutHighQ", "bEqCutHighQ", over(e.eqCutHighQ, 100)); f("eqOn", "bEqOn", e.eqOn);
    f("eqCutLowOn", "bEqCutLowOn", e.eqCutLowOn); f("eqLowOn", "bEqLowOn", e.eqLowOn); f("eqMidOn", "bEqMidOn", e.eqMidOn);
    f("eqHighOn", "bEqHighOn", e.eqHighOn); f("eqCutHighOn", "bEqCutHighOn", e.eqCutHighOn);
  } else if (kind == kRackSpace) {
    n("spaceWidth", "bSpaceWidth", over(e.spWidth, 100)); n("spaceTurn", "bSpaceTurn", e.spTurn);
    n("spaceSwing", "bSpaceSwing", over(e.spSwing, 100)); w("spaceSync", "bSpaceSync", e.spSync);
    n("spaceOffset", "bSpaceOffset", over(e.spOffset, 10)); f("spaceFull", "bSpaceFull", e.spFull);
  } else if (kind == kRackRotary) {
    n("rotaryMix", "bRotaryMix", over(e.roMix, 100)); n("rotarySpeed", "bRotarySpeed", over(e.roSpeed, 100));
    n("rotaryWidth", "bRotaryWidth", over(e.roWidth, 100)); f("rotaryBrake", "bRotaryBrake", e.roBrake);
  }
}
inline void planeFace(Json& o, const Brain::PlaneShape& p, bool b, bool first) {
  const auto n = [&](const char* a, const char* bn, double v) { o.set(b ? bn : a, Json::number(v)); };
  const auto w = [&](const char* a, const char* bn, std::u16string_view v) { o.set(b ? bn : a, Json::string(std::u16string(v))); };
  n("planeMirror", "bMirror", p.mirror); n("planeLimit", "bLimit", p.limit); n("planeRadius", "bRadius", over(p.radius, 100));
  n("planeTwist", "bTwist", over(p.twist, 100)); n("planeSnap", "bSnap", p.snap);
  if (first) {
    n("planeScaleX", "bScaleX", over(p.scaleX, 100)); n("planeScaleY", "bScaleY", over(p.scaleY, 100));
    n("planeShear", "bShear", over(p.shear, 100));
  }
  w("planeMode", "bPlaneMode", p.each != 0 ? u"each" : u"chord"); n("planeSoft", "bPlaneSoft", over(p.soft, 100));
  w("planeType", "bPlaneType", planeTypeName(p.type)); n("spinMix", "bSpinMix", over(p.spinMix, 100));
  w("spinIn", "bSpinIn", p.spinByNote != 0 ? u"note" : u"hz"); n("spinRatio", "bSpinRatio", over(p.spinRatio, 100));
  n("spinHz", "bSpinHz", over(p.spinHz, 100)); n("spinHand", "bSpinHand", over(p.spinHand, 100));
  n("spinLowKeep", "bSpinLowKeep", p.spinLowKeep); n("orbitRing", "bOrbitRing", over(p.orbitRing, 100));
  n("orbitColour", "bOrbitColour", over(p.orbitColour, 100)); n("orbitMallet", "bOrbitMallet", over(p.orbitMallet, 100));
}
// A module's face fields as its instance's, "dl2.mix" and "dl2.mix.b", by the face's map.
inline void instanceFields(Json& out, const RackId& id, const Json& face) {
  const std::u16string inst = rackIdText(id.place, id.number) + u".";
  forFaceRenames([&](const RackRename& r) {
    if (std::string_view(r.code) != kRackCodes[id.place]) return;
    if (r.a[0]) if (const Json* v = face.get(r.a)) out.set(inst + toU16(r.param), *v);
    if (const Json* v = face.get(r.b)) out.set(inst + toU16(r.param) + u".b", *v);
  });
}

}  // namespace fold_detail

/* The fold: `loaded` is the setup the state was loaded from (the fields the
   core keeps nothing of are its), and the rest is the core's state. */
inline Json foldSetup(const Json& loaded, const Brain& b, const Generator& gen, const Keyboard& keys, const Matrix& matrix,
                      const std::vector<Lfo>& lfos) {
  using fold_detail::exactly;
  using fold_detail::over;
  Json out = Json::object();
  const auto num = [&](const char* k, double v) { out.set(k, Json::number(v)); };
  const auto str = [&](const char* k, std::string_view v) { out.set(k, Json::string(v)); };
  const auto u16 = [&](const char* k, const std::u16string& v) { out.set(k, Json::string(v)); };
  const auto flag = [&](const char* k, bool v) { out.set(k, Json::boolean(v)); };
  const Controls& panel = b.panel;
  const Tone& tone = gen.tone();
  /* Layer A's controls, wherever they are: on the panel, or kept aside while
     the panel shows B (the page's `a`). */
  const auto a = [&](const char* id) -> std::u16string {
    if (b.panelLayer == 1 && b.keptA)
      for (const auto& [kid, text] : b.panelKeptA) if (kid == id) return text;
    for (const auto& row : layerControls())
      if (std::string_view(row.id) == id) return layerPanelValue(panel, row);
    return toU16(jsNumberToString(panel.range(id)));
  };
  const auto aNum = [&](const char* id) { return jsStringToNumber(a(id)); };

  str("gen", "wave");
  u16("shape", a("shape"));
  u16("bars", a("bars"));
  num("morph", aNum("morph")); num("width", aNum("width")); num("table", aNum("table"));
  for (const char* id : { "oscRatio", "oscFm", "oscBend", "oscBendAt", "oscRing", "oscScan", "oscSync", "oscSub", "oscSubOct",
                          "oscUnison", "oscSpread", "shpDrive", "shpFold", "shpBits", "shpRate", "vcfType", "vcfCut", "vcfRes",
                          "vcfTrack", "vcfEnvAmt", "vcfAtk", "vcfDec", "vcfSus", "vcfRel", "envDelay", "envHold", "vcfDelay",
                          "vcfHold", "vcfVel" })
    num(id, aNum(id));
  u16("oscSubShape", a("oscSubShape"));
  u16("envShape", a("envShape"));
  u16("vcfShape", a("vcfShape"));
  num("amp", aNum("amp"));
  num("atk", aNum("envAttack")); num("dec", aNum("envDecay")); num("sus", aNum("envSustain")); num("rel", aNum("envRelease"));
  num("scanSoft", panel.range("scanSoft"));
  num("shpOS", panel.selectNumber("shpOS"));
  num("freq", panel.range("freq"));
  num("interval", panel.selectNumber("interval"));
  flag("just", tone.just);
  num("phase", panel.range("phase"));
  num("inputMode", b.inputMode);
  num("inputDepth", panel.range("inputDepth"));
  str("cycle", cycleIsDefault(b.cycles[0], 0) ? std::string() : encodeCycle(b.cycles[0]));
  str("cycles", encodeCycleSlots(b.cycles));
  num("menvDelay", panel.range("menvDelay")); num("menvHold", panel.range("menvHold"));
  str("menvShape", panel.text("menvShape"));
  num("glide", panel.range("glide"));

  // The LFOs: the setting's free rate and the oscillator's depth, phase, drawn shape and start.
  for (int i = 0; i < 2; i++) {
    const std::string key = "l" + std::to_string(i);
    const Brain::LfoSetting& l = b.lfo[static_cast<std::size_t>(i)];
    const Lfo& lfo = lfos[static_cast<std::size_t>(i)];
    out.set(key + "s", l.shape);
    out.set(key + "r", Json::number(over(l.free, 100)));
    out.set(key + "a", Json::number(over(lfo.depth, 100)));
    out.set(key + "y", Json::string(std::string_view(l.sync)));
    std::string drawn = panel.text("lfoDrawn" + std::to_string(i));
    if (drawn.empty() && lfo.pts.n > 0) {
      char text[700];
      drawn.assign(text, std::min(sizeof text - 1, lfoShapeWrite(lfo.pts, text, sizeof text)));
    }
    out.set(key + "m", Json::string(std::string_view(drawn)));
    out.set(key + "p", Json::number(exactly(lfo.phase0, lfo.phase0 * 360,
                                            [](double d) { return std::fmod(std::fmod(d, 360) + 360, 360) / 360; })));
    out.set(key + "t", Json::string(std::string_view(lfo.starts == 'n' ? "n" : lfo.starts == 'p' ? "p" : "")));
  }

  num("keyRoot", b.keyRoot); str("keyScale", b.keyScale); flag("quant", b.quantise); num("qGlide", b.quantiseGlide);
  num("bpm", b.clock.set);
  flag("scoreOn", b.score.on); str("scoreStep", b.score.step); num("scoreVoices", b.score.voices);
  num("scoreLow", b.score.low); num("scoreOctaves", b.score.octaves);
  str("arpMode", b.arp.mode); str("arpRate", b.arp.rate); num("arpOctaves", jsStringToNumber(toU16(b.arp.octaves)));
  {
    // The morph's ends as keepMorph writes them, every digit, and the fader where it stands.
    const auto refB = [&b](const std::string& id) {
      if (b.morphA) for (const auto& [mid, v] : *b.morphA) if (mid == id) return v;
      return morphHome(id);
    };
    const auto fields = [](const std::string& text) { return renameMorphIds(toU16(text), rackMorphField); };
    u16("morphA", fields(encodeMorphShapes(encodeMorphEnd(b.morphA, morphHome), b.morphShapesA, Brain::MorphShapes {})));
    u16("morphB", fields(encodeMorphShapes(encodeMorphEnd(b.morphB, refB), b.morphShapesB, b.morphShapesA)));
    num("morphPos", over(b.morphPos, 100));
  }
  {
    // Heard and held, each depth every digit; and which sources are silent.
    const std::vector<Routing> kept = matrix.kept();
    str("mod", fold_detail::routingsText(kept, false));
    str("modB", fold_detail::routingsText(kept, true));
    std::string silent;
    for (const auto& id : matrix.silent()) { if (!silent.empty()) silent += ","; silent += id; }
    str("modSilent", silent);
  }

  // The view.
  {
    const Brain::ViewState& w = b.view;
    const View& v = w.capture;
    str("display", w.screen.display);
    str("persistence", jsNumberToString(w.screen.persistence));
    str("screenDraws", b.draws); num("paintPersistence", b.paintPersistence);
    str("span", jsNumberToString(w.spectroSpan));
    num("zoom", w.zoomStep);
    num("timebase", w.timebase);
    num("level", over(v.level, 1000));
    str("edge", w.edge);
    num("trig", w.trigSource);
    num("position", over(v.position, 100));
    num("holdoff", over(v.holdoffMs, 10));
    str("trigMode", w.mode);
    for (int i = 0; i < 2 && static_cast<std::size_t>(i) < v.channels.size(); i++) {
      const View::Channel& c = v.channels[static_cast<std::size_t>(i)];
      const std::string key = "c" + std::to_string(i);
      out.set(key + "on", Json::boolean(c.on)); out.set(key + "ac", Json::boolean(c.ac));
      out.set(key + "s", Json::number(c.fsDb)); out.set(key + "o", Json::number(over(c.offset, 100)));
    }
    flag("midSide", v.midSide);
    num("acHz", panel.range("acCorner"));
    /* The lag's switch as the view holds it, which is off while Mid/Side is on
       whatever the switch said: restore reads it the same way, so the sound
       and the picture are the same, and the switch shows off. */
    flag("lagOn", v.lagOn); num("lagMs", v.lagMs); flag("lagAuto", v.lagAuto);
    num("lagMix", panel.range("lagMix"));
    num("rotate", over(v.rotate, 100));
    flag("fOn", v.filter.on); str("fType", v.filter.type); num("fCut", v.filter.cutoff); num("fRes", v.filter.res);
    str("fSee", w.analyseAt); str("mSee", w.measureAt);
    num("xy0", w.xy[0]); num("xy1", w.xy[1]);
    str("beam", w.screen.beam); flag("beamXY", w.screen.beamXY); flag("beamYT", w.screen.beamYT);
  }

  // The keyboard and Expression.
  {
    const Keyboard::Settings k = keys.settings();
    str("midiMode", k.mode == NoteMode::Mono ? "mono" : k.mode == NoteMode::Poly ? "poly" : "dyad");
    flag("midiHold", k.hold); flag("midiRetrig", k.retrig); flag("midiTruth", k.truth); flag("midiFollow", k.follow);
    flag("midiPolyJust", k.polyJust);
    const auto which = [](DrawWhich d) {
      return d == DrawWhich::Lowest ? "lowest" : d == DrawWhich::Highest ? "highest" : d == DrawWhich::Recent ? "recent" : "outer";
    };
    num("midiDrawCount", k.draws[0].count); str("midiDrawWhich", which(k.draws[0].which));
    num("midiDrawCountB", k.draws[1].count); str("midiDrawWhichB", which(k.draws[1].which));
    str("layers", k.layers == LayerMode::Split ? "split" : k.layers == LayerMode::Layer ? "layer" : "off");
    num("splitAt", k.point); str("layerPair", k.against ? "against" : "each");
    str("splitBy", k.by == SplitBy::Notes ? "notes" : "key"); str("splitEnd", k.countUpper ? "upper" : "lower");
    num("splitCount", k.count); num("splitWindow", k.window);
    num("bendRange", keys.bendRange());
    u16("wheelTo", expressName(keys.wheelTo())); u16("pressureTo", expressName(keys.pressureTo()));
  }
  flag("widthDrawn", tone.widthDrawn);
  num("soundWidth", panel.range("soundWidth"));
  str("pictureMovesA", b.pictureMoves[0]); str("pictureMovesB", b.pictureMoves[1]);
  flag("photoOn", b.photo.on); num("photoU", b.photo.u); num("photoV", b.photo.v);

  // The Picture section, each hand's (G6): the upper's only while it is its own.
  {
    const Brain::PictureHand& p = b.pictureHands[0];
    num("pictureAmount", p.amount); num("scanStrike", p.strike);
    str("scanReadsA", b.scanReads[0]); str("scanReadsB", b.scanReads[1]);
    u16("pictureResponds", pictureRespondsName(p.responds)); flag("pictureSwell", p.swell);
    u16("pictureFeel", pictureFeelName(p.feel)); num("pictureRise", p.rise); num("pictureFall", p.fall);
    num("scanString", p.string);
    if (!handLinked(b, kHandPicture)) {
      const Brain::PictureHand& q = b.pictureHands[1];
      num("bPictureAmount", q.amount); num("bScanStrike", q.strike); u16("bPictureResponds", pictureRespondsName(q.responds));
      flag("bPictureSwell", q.swell); u16("bPictureFeel", pictureFeelName(q.feel));
      num("bPictureRise", q.rise); num("bPictureFall", q.fall); num("bScanString", q.string);
    }
  }

  // The Envelope's own.
  flag("menvOwn", tone.menvOwn); flag("menvEvery", tone.menvEvery);
  for (const char* id : { "menvAtk", "menvDec", "menvSus", "menvRel" }) num(id, panel.range(id));

  /* The rack: its order, and each module's fields as its instance's - the
     first-made of a type from the section's state, a further one from its
     own - B's own with ".b" while the upper hand has it. bPlane says B has
     anything of its own in the rack, without which restore reads none of
     B's fields there. */
  u16("rack", rackShown(b));
  num("planeOS", b.plane.os);
  bool anyOwn = false;
  for (int place = 0; place < kRackPlaces; place++) if (!handLinked(b, rackSection(place))) anyOwn = true;
  for (int k = 0; k < b.rackCount; k++) {
    const RackId& id = b.rack[static_cast<std::size_t>(k)];
    const int slot = b.rackSlot[static_cast<std::size_t>(k)];
    Json face = Json::object();
    if (slot < kRackPlaces) {
      const bool own = !handLinked(b, rackSection(id.place));
      if (id.place == kRackPlane) {
        fold_detail::planeFace(face, b.plane, false, true);
        if (own) {
          fold_detail::planeFace(face, b.planeB, true, true);
          face.set("bTurn", Json::number(over(b.planeB.turn, 100)));
        }
      } else {
        fold_detail::echoFace(face, id.place, b.echo, false);
        if (own) fold_detail::echoFace(face, id.place, b.echoB, true);
      }
    } else {
      const Brain::Extra& x = b.extras[static_cast<std::size_t>(slot)];
      if (x.own) anyOwn = true;
      if (id.place == kRackPlane) {
        fold_detail::planeFace(face, x.pa, false, false);
        if (x.own) fold_detail::planeFace(face, x.pb, true, false);
      } else {
        fold_detail::echoFace(face, id.place, x.a, false);
        if (x.own) fold_detail::echoFace(face, id.place, x.b, true);
      }
    }
    fold_detail::instanceFields(out, id, face);
  }
  flag("bPlane", anyOwn);

  /* Layer B's voice, each section's only while it is the upper hand's own
     (snapshotLayerB): the generator's value as the number applyLayerB's law
     turns back into it, the words as given. */
  {
    const LayerBSettings& t = gen.toneB();
    static const std::pair<const char*, const char*> keysB[] = {
      { "amp", "bAmp" }, { "shape", "bShape" }, { "envAttack", "bAtk" }, { "envDecay", "bDec" }, { "envSustain", "bSus" },
      { "envRelease", "bRel" }, { "bars", "bBars" }, { "morph", "bMorph" }, { "width", "bWidth" }, { "table", "bTable" },
      { "oscRatio", "bRatio" }, { "oscFm", "bFm" }, { "oscBend", "bBend" }, { "oscBendAt", "bBendAt" },
      { "oscScan", "bScan" }, { "oscRing", "bRing" }, { "oscSync", "bSync" }, { "oscSub", "bSub" },
      { "oscSubOct", "bSubOct" }, { "oscSubShape", "bSubShape" }, { "oscUnison", "bUnison" }, { "oscSpread", "bSpread" },
      { "shpDrive", "bDrive" }, { "shpFold", "bFold" }, { "shpBits", "bBits" }, { "shpRate", "bRate" }, { "vcfType", "bVcf" },
      { "vcfCut", "bVcfCut" }, { "vcfRes", "bVcfRes" }, { "vcfTrack", "bVcfTrack" }, { "vcfEnvAmt", "bVcfEnv" },
      { "vcfAtk", "bVcfAtk" }, { "vcfDec", "bVcfDec" }, { "vcfSus", "bVcfSus" }, { "vcfRel", "bVcfRel" },
      { "envDelay", "bEnvDelay" }, { "envHold", "bEnvHold" }, { "envShape", "bEnvShape" },
      { "vcfDelay", "bVcfDelay" }, { "vcfHold", "bVcfHold" }, { "vcfShape", "bVcfShape" }, { "vcfVel", "bVcfVel" },
    };
    for (const auto& row : layerControls()) {
      if (handLinked(b, handSectionOfControl(row.id))) continue;
      const char* key = nullptr;
      for (const auto& [id, k] : keysB) if (std::string_view(row.id) == id) key = k;
      if (!key) continue;
      const std::string_view field = row.field;
      if (field == "shape") { str(key, t.shapeName); continue; }
      if (field == "subShape") { str(key, t.subShapeName); continue; }
      if (field == "envShape") { str(key, t.envShapeText); continue; }
      if (field == "fShape") { str(key, t.fShapeText); continue; }
      if (field == "bars") {
        std::string text;
        for (const double v : t.bars) text += jsNumberToString(v);
        str(key, text);
        continue;
      }
      const double value = layerFieldValue(t, field);
      const RangeSpec* r = rangeSpec(row.id);
      const auto law = [&](double v) {
        // applyLayerB holds a number to its slider's range before its law.
        return row.law(r && row.kind == LayerControl::Range ? std::fmax(r->min, std::fmin(r->max, v)) : v);
      };
      const double guess = row.inverse ? row.inverse(value) : value;
      // The inverse rounds to the slider's step; the number the law turns back exactly is found from there.
      double want = exactly(value, guess, law);
      if (law(want) != value && row.kind == LayerControl::Range) {
        // A law that is not a scale (the cutoff's, the resonance's): its exact inverse, then the nearest that lands.
        const double lo = r ? r->min : -1e9, hi = r ? r->max : 1e9;
        double x0 = lo, x1 = hi;
        for (int k = 0; k < 200 && x0 < x1; k++) {
          const double mid = x0 + (x1 - x0) / 2;
          if (mid == x0 || mid == x1) break;
          if ((law(mid) < value) == (law(hi) > law(lo))) x0 = mid; else x1 = mid;
        }
        const double found = exactly(value, x1, law);
        if (law(found) == value) want = found;
        else if (law(x0) == value) want = x0;
      }
      num(key, want);
    }
  }
  /* Then the loaded setup's fields the core keeps nothing of, after the
     rest, so the fields come in one order whatever order the setup loaded
     had them in: a project saved, reopened and saved again is the same
     bytes, which a host comparing them to know whether it changed needs.
     Not its rack's instance fields, its B fields or the plugin's own, which
     were all made afresh above from what is playing - a module deleted since
     must not come back with its old settings, nor a hand linked since with
     its own - nor the old LFO enum, which a setup with `mod` never reads. */
  if (loaded.type == Json::Type::Object) {
    for (const auto& [key, value] : loaded.o) {
      if (out.get(key)) continue;
      const std::string k = utf16To8(key);
      if (k.rfind("plugin", 0) == 0 || k == "bPlane" || k == "l0d" || k == "l1d") continue;
      if (k.size() > 1 && k[0] == 'b' && k[1] >= 'A' && k[1] <= 'Z') continue;
      if (k.find('.') != std::string::npos) continue;
      out.set(key, value);
    }
  }
  return out;
}

}  // namespace scope
