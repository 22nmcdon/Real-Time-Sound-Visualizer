// The preset library as the page ships it: each section's name and what it
// plays on, and each preset's name, setup and the line that says what to
// listen for. Written out from the page's PRESETS (the JSON below, as the page
// evaluates it) and held to it by core/tests/core_tests.py, preset for preset and
// field for field, so a preset changed on the page and not here is a failure,
// not a drift.
//
// In pieces rather than one literal: the whole is past what MSVC takes in one
// string, and the Windows build is still to come. They are joined and read
// once, the first time the library is asked for.

#pragma once

#include <string>
#include <string_view>
#include <vector>

#include "scope/json.h"

namespace scope {

struct Preset {
  std::string section, kind;  // the section's name, and "generator" or "display"
  std::string name;
  Json setup;
  std::u16string blurb;
  // What to listen for and what to watch for (8 Nov): the page's two short
  // lines, held so the library comes back out of the core as the page has it.
  std::u16string listen, watch;
};

inline const std::vector<Preset>& presets() {
  static const std::vector<Preset> list = [] {
    static const char* const pieces[] = {
      R"preset([["Settled",[["Tine piano",{"shape":"sine","freq":220,"timebase":3,"midiMode":"poly","oscRatio":1,"oscFm":8,"vcfType":1,"vcfCut":700,"atk":1,"dec":1000,"sus":25,"rel":500,"mod":"env.note>gen.fm@0.400;midi.key>gen.fm@0.300","display":"xy","persistence":"0.3","oscScan":50,"scanStrike":100,"pictureAmount":0},"An electric piano after the Rhodes: it barks when struck, harder the harder you play, and mellows as it rings, half its wave read back off its own figure. Each key strikes the figure where Scan reads it, so the tone flares and settles as the light fades, and a held chord goes still.",["A bark on the strike that mellows as it rings","The figure flares where each key lands, then goes still"]],["Tines at the radius",{"shape":"sine","freq":220,"timebase":3,"midiMode":"poly","oscRatio":1,"oscFm":8,"vcfType":1,"vcfCut":700,"atk":1,"dec":1000,"sus":25,"rel":500,"display":"xy","persistence":"0.3","oscScan":50,"scanStrike":100,"pictureAmount":0,"planeLimit":1,"planeRadius":20},"A sine with its FM at one to one through a gentle low pass, held inside a circle of 0.2 by Radial clip: every loud part is rounded off towards the circle, so it plays quieter and distorted. Each key strikes the figure where Scan reads it, so the tone breaks up as it lands and settles as the light fades, and a held chord goes still.",["A quieter, broken-up bark that settles as it rings","The figure held inside a small circle, then still"]],["Drawbar organ",{"shape":"drawbars","bars":"888000000","freq":220,"timebase":6,"midiMode":"poly","atk":2,"dec":120,"sus":100,"rel":80,"display":"xy","persistence":"0.3","oscScan":14,"scanStrike":100,"pictureAmount":0},"The first three drawbars all the way out, the jazz organist's registration, with a little of the wave read off the screen. Every key strikes the figure, so the tone clicks brighter for a moment, as an organ's percussion does, and then holds.",["A click of percussion on each key, then a steady tone","A moment's brightening on the figure that settles at once"]],["Felt piano",{"shape":"triangle","freq":220,"timebase":3,"midiMode":"poly","amp":50,"vcfType":1,"vcfCut":551,"vcfTrack":60,"vcfEnvAmt":12,"vcfAtk":0,"vcfDec":900,"vcfSus":10,"vcfRel":400,"vcfVel":70,"atk":2,"dec":1800,"sus":30,"rel":700,"chorusMix":12,"chorusRate":20,"chorusDepth":15,"eqOn":true,"eqLow":30,"eqLowFreq":318,"eqHigh":-50,"eqHighFreq":799,"eqCutLowOn":true,"eqCutLowFreq":117,"display":"xy","persistence":"0.3","oscScan":22,"scanStrike":70,"pictureAmount":0},"A triangle through a gentle low pass that opens a little on each key, more the harder it is played, with a touch of chorus, a warm low shelf and the top rolled off: a felted piano with no grit in it. A little of its wave is read off its own figure, so each key brightens the tone for a moment as it strikes the screen, and a held chord comes to rest.",["A soft, round piano tone, brighter the harder you play","A rounded ring that brightens as a key lands"]],["Plucked wire",{"shape":"pulse","width":30,"freq":220,"timebase":3,"midiMode":"poly","amp":55,"vcfType":1,"vcfCut":371,"vcfRes":30,"vcfTrack":50,"vcfEnvAmt":34,"vcfAtk":0,"vcfDec":160,"vcfSus":0,"vcfRel":200,"vcfVel":45,"atk":1,"dec":600,"sus":8,"rel":300,"delayMix":24,"delaySync":"1/8d","delayFeedback":32,"delayPingPong":true,"delayTone":55,"delayLowCut":30,"bpm":100,"eqOn":true,"eqCutLowOn":true,"eqCutLowFreq":259,"eqMid":25,"eqMidFreq":680,"display":"xy","persistence":"0.3","oscScan":35,"scanStrike":100,"pictureAmount":0},"A narrow pulse plucked through a resonant low pass whose own envelope snaps shut in a fifth of a second, so every note is a pluck rather than a tone, with a dotted-eighth echo thrown from side to side. Every key strikes the figure where Scan reads it, so the pluck flares as it lands and settles as it dies.",["A bright pluck that rings off into its echoes","Each pluck flashes on the figure, then fades"]],["Round bass",{"shape":"square","freq":110,"timebase":5,"midiMode":"mono","glide":40,"midiRetrig":true,"amp":55,"oscSub":45,"oscSubOct":1,"oscSubShape":"sine","vcfType":1,"vcfCut":347,"vcfRes":25,"vcfTrack":30,"vcfEnvAmt":22,"vcfAtk":0,"vcfDec":260,"vcfSus":15,"vcfRel":150,"vcfVel":60,"atk":2,"dec":700,"sus":70,"rel":120,"eqOn":true,"eqCutLowOn":true,"eqCutLowFreq":68,"eqLow":25,"eqLowFreq":218,"eqMid":-30,"eqMidFreq":414,"eqMidWidth":14,"display":"xy","persistence":"0.3","oscScan":25,"scanStrike":80,"pictureAmount":0},"One voice at a time, gliding between notes: a square with a sine an octave under it, through a low pass that bites on each note and closes to a round tone, the low end lifted and the boxy middle taken out. A little of its wave is read off its own figure, so each note kicks as it lands and then holds still.",["A round mono bass with a soft bite on each note","A low figure that kicks as each note lands"]],["Velocity brass",{"shape":"ramp","freq":220,"timebase":3,"midiMode":"poly","amp":45,"vcfType":1,"vcfCut":401,"vcfRes":18,"vcfTrack":50,"vcfEnvAmt":34,"vcfAtk":70,"vcfDec":600,"vcfSus":35,"vcfRel":300,"vcfVel":100,"atk":25,"dec":500,"sus":80,"rel":260,"reverbMix":12,"reverbSize":35,"eqOn":true,"eqMid":25,"eqMidFreq":615,"eqCutHighOn":true,"eqCutHighFreq":884,"display":"xy","persistence":"0.3","oscScan":20,"scanStrike":60,"pictureAmount":0},"A pair of saws through a low pass whose own envelope sweeps up three and a half octaves and back, and all of that sweep follows the key: played softly it is a mellow horn, played hard it blares. A little of its wave is read off its own figure, so the strike flares with the sweep, and a held chord settles as the filter does.",["Soft notes mellow, hard notes blare open","The figure flares wider the harder you play"]],["Bass under the tine piano",{"shape":"sine","freq":110,"timebase":6,"midiMode":"poly","layers":"split","splitAt":55,"layerPair":"each","atk":2,"dec":500,"sus":70,"rel":150,"bShape":"sine","bRatio":1,"bFm":8,"bVcf":1,"bVcfCut":700,"bAtk":1,"bDec":1000,"bSus":25,"bRel":500,"mod":"env.note>gen.fm@0.400;midi.key>gen.fm)preset",
      R"preset(@0.300","display":"xy","persistence":"0.3","oscScan":20,"bScan":45,"scanStrike":100,"pictureAmount":0},"Split at G3: a round sine bass under the left hand, the tine piano over the right, each hand drawing its own figure. Every note flares where it strikes its figure and comes to rest, the bass more gently than the keys.",["A round bass under the piano, each settling as held","Two figures, one a hand, each coming to rest"]]],"generator"],["Breathing",[["Harmonic tone",{"timebase":3,"pictureAmount":96,"pictureSwell":true},"A sine with a little of its third harmonic, the colour of a flute or a soft organ pipe, with the picture stage at its default and its Swell on. How much of the screen is lit folds it, and the picture breathes while it is held, so a held note keeps moving until you let go.",["A soft, flute-like tone that keeps shifting while held","The figure folding over itself until you let go"]],["Slow pad",{"shape":"ramp","freq":220,"timebase":3,"midiMode":"poly","amp":28,"vcfType":1,"vcfCut":560,"vcfRes":15,"atk":200,"dec":800,"sus":80,"rel":1500,"display":"xy","persistence":"0.12","oscScan":60,"scanStrike":40,"pictureAmount":100},"A low-passed saw that swells in slowly, with the picture at full. As a held chord's figure repeats itself, Memory pushes the phaser and the twist, which open the figure out and change what Scan reads off it, so the chord keeps turning over until you let go.",["A slow swell that keeps turning over under the hand","The figure opening out as it repeats itself"]],["Turning fifths",{"shape":"sine","freq":220,"timebase":3,"midiMode":"poly","amp":40,"just":false,"atk":30,"dec":600,"sus":80,"rel":800,"display":"xy","persistence":"0.12","oscScan":60,"scanStrike":60,"pictureAmount":48},"Sines in equal temperament, whose fifths are a hair narrow of still. Play fifths: the figure turns at the rate they beat, and the wave Scan reads off it turns with it, so a held fifth breathes. Lower down it turns slower.",["A held fifth breathing at the rate it beats","The figure turning, slower the lower you play"]],["Tidal glass",{"shape":"wavetable","table":170,"freq":220,"timebase":3,"midiMode":"poly","amp":30,"vcfType":1,"vcfCut":651,"vcfRes":10,"atk":700,"dec":1200,"sus":85,"rel":1300,"phaserMix":30,"phaserRate":12,"phaserDepth":60,"phaserFeedback":35,"reverbMix":22,"reverbSize":55,"reverbTone":50,"reverbSpread":40,"eqOn":true,"eqCutLowOn":true,"eqCutLowFreq":218,"eqHigh":30,"eqHighFreq":826,"display":"xy","persistence":"0.12","oscScan":55,"scanStrike":30,"pictureAmount":80,"pictureSwell":true},"A wavetable pad that swells in over most of a second, through a slow phaser and a little reverb, bright at the top. Most of its wave is read off its own figure, and the picture, with its Swell on, pushes the figure as it repeats, so a held chord keeps turning over, slowly, until you let go.",["A glassy pad that swells and turns while held","The figure folding slowly in and out of itself"]],["Bass under the pad",{"shape":"ramp","freq":110,"timebase":4,"midiMode":"poly","layers":"split","splitAt":55,"layerPair":"each","amp":45,"bAmp":40,"vcfType":1,"vcfCut":450,"vcfRes":30,"vcfEnvAmt":20,"vcfDec":250,"vcfSus":20,"atk":2,"dec":400,"sus":70,"rel":200,"bShape":"ramp","bVcf":1,"bVcfCut":560,"bVcfRes":15,"bAtk":200,"bDec":800,"bSus":80,"bRel":1500,"display":"xy","persistence":"0.12","oscScan":30,"bScan":60,"scanStrike":40,"pictureAmount":100,"pictureSwell":true},"Split at G3: a filtered saw bass under the left hand, its filter opening on every note, and the slow pad over the right, each drawn as its own figure and each moved by its own picture, so both keep moving while you hold them.",["A bass whose filter opens on every note, under the pad","Both hands' figures moving for as long as they are held"]],["Crossed hands",{"shape":"sine","freq":110,"timebase":4,"display":"xy","persistence":"0.0255","midiMode":"poly","layers":"split","splitAt":60,"layerPair":"each","oscScan":100,"bScan":100,"scanReadsA":"B","scanReadsB":"A","bShape":"sine","bRatio":1,"pictureAmount":96,"pictureMovesA":"B","pictureMovesB":"A"},"Each hand's sound is read from, and moved by, the other hand's picture: the left hand's wave is the right hand's figure and the right's is the left's, so neither can be played without the other answering, and a chord held in each half keeps changing. Run the right hand harder and faster and the left hand's chord swells, louder and brighter. Hold the pedal and it goes on as long as you like.",["Each hand changing the other's tone","Two figures answering each other, never settling"]]],"generator"]])preset",
    };
    std::string text;
    for (const char* piece : pieces) text += piece;
    std::vector<Preset> out;
    const Json library = *jsonParse(utf8To16(text));  // held: a range over a temporary's member dangles
    for (const auto& section : library.a) {
      const std::string name = utf16To8(section.a[0].s);
      const std::string kind = section.a.size() > 2 ? utf16To8(section.a[2].s) : "";
      for (const auto& entry : section.a[1].a) {
        const bool lined = entry.a.size() > 3 && entry.a[3].a.size() == 2;
        out.push_back({ name, kind, utf16To8(entry.a[0].s), entry.a[1], entry.a.size() > 2 ? entry.a[2].s : u"",
                        lined ? entry.a[3].a[0].s : u"", lined ? entry.a[3].a[1].s : u"" });
      }
    }
    return out;
  }();
  return list;
}

// findPreset, for a built-in: by name, or nothing.
inline const Preset* findPreset(std::string_view name) {
  for (const auto& p : presets()) if (p.name == name) return &p;
  return nullptr;
}

// The base (P8h): what the instrument opens on and a new setup starts from -
// the page's BASE_SETUP, written out with the bank and held to it by parity.
inline const Json& baseSetup() {
  static const Json base = *jsonParse(utf8To16(
      R"base({"shape":"sine","midiMode":"poly","pictureAmount":0,"display":"xy","persistence":"0.3","timebase":3})base"));
  return base;
}

}  // namespace scope
