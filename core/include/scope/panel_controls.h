// The panel's sliders and menus, as the page's DOM has them when it opens:
// each slider's range, step and starting value, in the order the page lays
// them out, and each menu's options and the one it starts on. Written out from the page by
// core/tests/tools/restore_page.py --controls, and held to it control for
// control by core/tests/core_tests.py, so a slider whose range changes on the page
// and not here is a failure, not a drift.

#pragma once

#include <cstddef>
#include <iterator>
#include <optional>
#include <string>
#include <string_view>

namespace scope {

struct RangeSpec { const char* id; double min, max, step; double value; };
// A menu's options joined by \x1f, or none at all for a menu the page fills
// only once it has something to list (the devices, the MIDI channels).
struct SelectSpec { const char* id; const char* options; const char* value; };

inline constexpr RangeSpec kRanges[] = {
  { "level", -1000, 1000, 1, 0 },
  { "timebase", 0, 8, 1, 7 },
  { "zoom", 0, 24, 1, 0 },
  // How the picture responds (11 Nov): Custom's Rise and Fall, in milliseconds.
  { "pictureRise", 5, 2000, 5, 80 },
  { "pictureFall", 20, 8000, 10, 800 },
  { "pictureAmount", 0, 100, 1, 60 },
  { "freq", 30, 4000, 1, 220 },
  { "amp", 0, 140, 1, 55 },
  // The master Output (G7): the Picture section's corner, never a setup's.
  { "output", 0, 100, 1, 100 },
  // The master Width (12 Nov): beside the Output, never a setup's either.
  { "stereoWidth", 0, 100, 1, 50 },
  // The sound's own Width (16 Nov), in the setup: the Width while it applies to what is drawn too.
  { "soundWidth", 0, 100, 1, 50 },
  { "morph", 0, 300, 1, 150 },
  { "width", 5, 95, 1, 25 },
  { "table", 0, 300, 1, 150 },
  { "phase", 0, 360, 1, 90 },
  { "envAttack", 0, 20000, 1, 8 },
  { "envDecay", 1, 20000, 1, 120 },
  { "envSustain", 0, 100, 0.0009765625, 70 },
  { "envRelease", 1, 20000, 1, 180 },
  // The drawn envelope's delay and hold (18 Nov), in milliseconds.
  { "envDelay", 0, 5000, 1, 0 },
  { "envHold", 0, 5000, 1, 0 },
  { "glide", 0, 500, 1, 0 },
  { "morphPos", 0, 100, 1, 0 },
  { "lfoRate0", 1, 800, 1, 20 },
  // Where in the cycle LFO 1's shape is read (19 Nov), in degrees.
  { "lfoPhase0", 0, 355, 5, 0 },
  { "quantiseGlide", 0, 300, 1, 0 },
  { "tempo", 30, 300, 1, 120 },
  { "ch1Scale", 0, 8, 1, 0 },
  { "ch1Offset", -100, 100, 1, 0 },
  { "ch2Scale", 0, 8, 1, 0 },
  { "ch2Offset", -100, 100, 1, 0 },
  { "lag", 1, 400, 1, 50 },
  { "lagMix", 0, 50, 1, 20 },
  { "acCorner", 5, 200, 1, 100 },
  { "rotate", -50, 50, 1, 0 },
  { "bar0", 0, 8, 1, 0 },
  { "bar1", 0, 8, 1, 0 },
  { "bar2", 0, 8, 1, 8 },
  { "bar3", 0, 8, 1, 7 },
  { "bar4", 0, 8, 1, 4 },
  { "bar5", 0, 8, 1, 0 },
  { "bar6", 0, 8, 1, 0 },
  { "bar7", 0, 8, 1, 0 },
  { "bar8", 0, 8, 1, 0 },
  { "oscFm", 0, 100, 1, 0 },
  { "oscBend", -100, 100, 1, 0 },
  { "oscBendAt", 0, 100, 1, 25 },
  { "oscRing", 0, 100, 1, 0 },
  { "oscSync", 100, 800, 1, 100 },
  { "oscSub", 0, 100, 1, 0 },
  { "oscSpread", 0, 50, 1, 12 },
  { "shpDrive", 0, 100, 1, 0 },
  { "shpFold", 0, 100, 1, 0 },
  { "vcfCut", 0, 1000, 1, 667 },
  { "vcfRes", 0, 100, 1, 0 },
  { "vcfTrack", 0, 100, 1, 0 },
  { "vcfEnvAmt", -100, 100, 1, 0 },
  { "vcfAtk", 0, 20000, 1, 5 },
  { "vcfDec", 1, 20000, 1, 300 },
  { "vcfSus", 0, 100, 1, 30 },
  { "vcfRel", 1, 20000, 1, 300 },
  { "vcfDelay", 0, 5000, 1, 0 },
  { "vcfHold", 0, 5000, 1, 0 },
  { "vcfVel", 0, 100, 1, 100 },
  // The Envelope's own (8 Nov).
  { "menvAtk", 0, 20000, 1, 10 },
  { "menvDec", 1, 20000, 1, 300 },
  { "menvSus", 0, 100, 1, 50 },
  { "menvRel", 1, 20000, 1, 400 },
  { "menvDelay", 0, 5000, 1, 0 },
  { "menvHold", 0, 5000, 1, 0 },
  { "inputDepth", 0, 100, 1, 50 },
  { "oscScan", 0, 100, 1, 0 },
  { "scanStrike", 0, 100, 1, 50 },
  { "scanSoft", 0, 60, 1, 30 },
  // Scan String (4 Dec), in What Scan reads; one knob since 7 Dec, its Pace fixed in the law.
  { "scanString", 0, 100, 1, 0 },
  { "scanMemory", 0, 100, 1, 0 },
  { "filterCutoff", 0, 1000, 1, 566 },
  { "filterRes", 0, 100, 1, 0 },
  { "position", 0, 100, 1, 10 },
  { "holdoff", 0, 50, 1, 0 },
  { "keysVelocity", 1, 127, 1, 100 },
};

inline constexpr SelectSpec kSelects[] = {
  { "device", nullptr, "" },
  /* The envelopes' "Shape..." menus (18 Nov): actions, each choice loading a
     shape into its envelope's fields and the menu going back to its blank, so
     no setup reads them. The amp's and the filter's on Play's figures (the
     popover's one menu until they replaced it, the same day), the Envelope
     card's in its editor; each filled from the start. */
  { "ampShapes", "" "\x1f" "ADSR" "\x1f" "AHDSR" "\x1f" "Pluck" "\x1f" "Swell" "\x1f" "Gate" "\x1f" "Pulse", "" },
  { "vcfShapes", "" "\x1f" "ADSR" "\x1f" "Pluck" "\x1f" "Swell" "\x1f" "Pulse", "" },
  { "menvShapes", "" "\x1f" "ADSR" "\x1f" "AHDSR" "\x1f" "Pluck" "\x1f" "Swell" "\x1f" "Gate" "\x1f" "Pulse", "" },
  { "midiOut", "", "" },
  { "midiOutCh", nullptr, "" },
  { "beamLevel", "off" "\x1f" "subtle" "\x1f" "moderate" "\x1f" "high", "moderate" },
  // Layer B's ink: only the look, which the core never draws, but every
  // menu on the page is the panel's, so a host's view of it is the page's.
  { "traceWidth", "thin" "\x1f" "normal" "\x1f" "thick", "normal" },
  { "bInk", "lane" "\x1f" "accent" "\x1f" "ch1" "\x1f" "ch2" "\x1f" "ch3" "\x1f" "ch4" "\x1f" "ch5", "lane" },
  { "persistence", "0" "\x1f" "0.3" "\x1f" "0.12" "\x1f" "0.04" "\x1f" "-1" "\x1f" "", "0" },
  { "spectroSpan", "2" "\x1f" "5" "\x1f" "10" "\x1f" "30", "5" },
  { "xyX", "0" "\x1f" "1", "0" },
  { "xyY", "0" "\x1f" "1", "1" },
  { "arpMode", "off" "\x1f" "up" "\x1f" "down" "\x1f" "updown" "\x1f" "played" "\x1f" "random", "off" },
  { "arpRate", "1/4" "\x1f" "1/8" "\x1f" "1/16" "\x1f" "1/8t" "\x1f" "1/16t", "1/8" },
  { "arpOctaves", "1" "\x1f" "2" "\x1f" "3", "1" },
  { "midiLayers", "off" "\x1f" "split" "\x1f" "layer", "off" },
  { "midiLayerPair", "each" "\x1f" "against", "each" },
  { "midiSplitBy", "key" "\x1f" "notes", "key" },
  { "midiSplitEnd", "lower" "\x1f" "upper", "lower" },
  { "midiSplitCount", "1" "\x1f" "2" "\x1f" "3" "\x1f" "4" "\x1f" "5" "\x1f" "6", "1" },
  { "midiSplitWindow", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3" "\x1f" "4" "\x1f" "5" "\x1f" "6" "\x1f" "7" "\x1f" "8" "\x1f" "9" "\x1f" "10" "\x1f" "11" "\x1f" "12" "\x1f" "13" "\x1f" "14" "\x1f" "15", "10" },
  { "pictureMovesA", "A" "\x1f" "B" "\x1f" "both", "A" },
  { "pictureMovesB", "B" "\x1f" "A" "\x1f" "both", "B" },
  { "pictureResponds", "change" "\x1f" "level" "\x1f" "both", "change" },
  { "pictureFeel", "snappy" "\x1f" "smooth" "\x1f" "slow" "\x1f" "custom", "smooth" },
  { "scanReadsA", "A" "\x1f" "B" "\x1f" "both", "A" },
  { "scanReadsB", "B" "\x1f" "A" "\x1f" "both", "B" },
  { "midiDrawCount", "2" "\x1f" "3" "\x1f" "4" "\x1f" "5" "\x1f" "6" "\x1f" "7" "\x1f" "8", "2" },
  { "midiDrawWhich", "outer" "\x1f" "lowest" "\x1f" "highest" "\x1f" "recent", "outer" },
  { "midiBendRange", "1" "\x1f" "2" "\x1f" "3" "\x1f" "5" "\x1f" "7" "\x1f" "12" "\x1f" "24", "2" },
  { "midiWheelTo", "vibrato" "\x1f" "picture" "\x1f" "scan" "\x1f" "off", "vibrato" },
  { "midiPressureTo", "vibrato" "\x1f" "picture" "\x1f" "scan" "\x1f" "off", "off" },
  // Expression's Velocity (F4): a view of the Key source's routing onto FM,
  // which reaches the core as that routing; listed because the page has it.
  { "midiVelocityTo", "strike" "\x1f" "fm", "strike" },
  { "shape", "harmonic" "\x1f" "sine" "\x1f" "square" "\x1f" "pulse" "\x1f" "triangle" "\x1f" "ramp" "\x1f" "drawbars" "\x1f" "morph" "\x1f" "drawn" "\x1f" "wavetable" "\x1f" "noise" "\x1f" "pink" "\x1f" "brown" "\x1f" "stepped", "harmonic" },
  { "interval", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3" "\x1f" "4" "\x1f" "5" "\x1f" "6" "\x1f" "7" "\x1f" "8" "\x1f" "9" "\x1f" "10" "\x1f" "11" "\x1f" "12", "0" },
  { "fadeMode", "off" "\x1f" "in" "\x1f" "out" "\x1f" "both", "off" },
  { "lfoShape0", "sine" "\x1f" "triangle" "\x1f" "ramp" "\x1f" "square" "\x1f" "random" "\x1f" "drawn", "sine" },
  // When LFO 1 starts again (19 Nov): free, each note, each phrase.
  { "lfoStarts0", "" "\x1f" "n" "\x1f" "p", "" },
  // The Grid a dragged point snaps to (19 Nov): the editor's view, which nothing in the sound reads.
  { "lfoGrid", "4" "\x1f" "8" "\x1f" "16" "\x1f" "32", "8" },
  { "lfoSync0", "" "\x1f" "4" "\x1f" "2" "\x1f" "1" "\x1f" "1/2" "\x1f" "1/4" "\x1f" "1/8" "\x1f" "1/16" "\x1f" "1/4t" "\x1f" "1/8t", "" },
  { "srcDetail-add", "" "\x1f" "gen.amp" "\x1f" "gen.ratio" "\x1f" "gen.bar0" "\x1f" "gen.bar1" "\x1f" "gen.bar2" "\x1f" "gen.bar3" "\x1f" "gen.bar4" "\x1f" "gen.bar5" "\x1f" "gen.bar6" "\x1f" "gen.bar7" "\x1f" "gen.bar8" "\x1f" "gen.morph" "\x1f" "gen.vcf" "\x1f" "gen.width" "\x1f" "gen.table" "\x1f" "gen.freq" "\x1f" "gen.phase" "\x1f" "gen.fm" "\x1f" "gen.sync" "\x1f" "gen.drive" "\x1f" "gen.fold" "\x1f" "gen.bend" "\x1f" "gen.bendAt" "\x1f" "gen.radius" "\x1f" "gen.twist" "\x1f" "gen.echo" "\x1f" "gen.echoTime" "\x1f" "gen.turn" "\x1f" "gen.phaser" "\x1f" "gen.delayTone" "\x1f" "gen.reverb" "\x1f" "gen.reverbSize" "\x1f" "gen.reverbTone" "\x1f" "gen.spaceTurn" "\x1f" "view.rotate" "\x1f" "view.lag" "\x1f" "filter.cutoff" "\x1f" "filter.res" "\x1f" "trig.position" "\x1f" "morph.pos" "\x1f" "gen.rotaryMix" "\x1f" "gen.rotarySpeed" "\x1f" "view.zoom" "\x1f" "view.scale1" "\x1f" "view.scale2", "" },
  { "keyRoot", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3" "\x1f" "4" "\x1f" "5" "\x1f" "6" "\x1f" "7" "\x1f" "8" "\x1f" "9" "\x1f" "10" "\x1f" "11", "0" },
  { "keyScale", "chromatic" "\x1f" "major" "\x1f" "minor" "\x1f" "dorian" "\x1f" "phrygian" "\x1f" "lydian" "\x1f" "mixolydian" "\x1f" "locrian" "\x1f" "harmonic" "\x1f" "pentatonic" "\x1f" "minorpent" "\x1f" "blues" "\x1f" "whole", "chromatic" },
  { "oscRatio", "0.5" "\x1f" "1" "\x1f" "1.25" "\x1f" "1.3333333333333333" "\x1f" "1.5" "\x1f" "1.6666666666666667" "\x1f" "2" "\x1f" "2.5" "\x1f" "3" "\x1f" "3.5" "\x1f" "4" "\x1f" "5" "\x1f" "7", "1" },
  { "oscUnison", "1" "\x1f" "2" "\x1f" "3" "\x1f" "5" "\x1f" "7", "1" },
  { "oscSubOct", "1" "\x1f" "2", "1" },
  { "oscSubShape", "square" "\x1f" "sine", "square" },
  { "shpBits", "0" "\x1f" "8" "\x1f" "6" "\x1f" "4" "\x1f" "3" "\x1f" "2" "\x1f" "1", "0" },
  { "shpRate", "0" "\x1f" "11025" "\x1f" "8000" "\x1f" "4000" "\x1f" "2000" "\x1f" "1000" "\x1f" "500", "0" },
  { "shpOS", "2" "\x1f" "4", "2" },
  { "vcfType", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3" "\x1f" "4", "0" },
  { "inputMode", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3", "0" },
  { "scoreStep", "1/16" "\x1f" "1/8" "\x1f" "1/4", "1/16" },
  { "scoreVoices", "1" "\x1f" "2" "\x1f" "3" "\x1f" "4", "2" },
  { "scoreLow", "36" "\x1f" "48" "\x1f" "60", "48" },
  { "scoreOctaves", "1" "\x1f" "2" "\x1f" "3" "\x1f" "4", "3" },
  { "filterType", "lowpass" "\x1f" "highpass" "\x1f" "bandpass" "\x1f" "notch", "lowpass" },
  // Enlarge's Trail (G4): only the look, never in a setup, kept here because every menu is.
  { "enlargeTrail", "heard" "\x1f" "half" "\x1f" "short", "heard" },
};

/* The rack's modules' own (the free rack's R2, 2 Dec): each type's sliders
   and menus once, by the name its template gives them, and an instance's
   control its id, a hyphen and that name - "dl1-mix" - as the page makes
   each module from its type's <template>. The panel has the instances of
   kPanelRack, today's seven; rangeSpec and selectSpec find an instance's
   control in its type's table. Held to the page's own controls, instance by
   instance, by core_tests.py, as the rest are. */
inline constexpr RangeSpec kPlaneRanges[] = {
  { "turn", -50, 50, 1, 0 }, { "twist", -100, 100, 1, 0 }, { "radius", 2, 100, 1, 40 },
  { "scaleX", 0, 200, 1, 100 }, { "scaleY", 0, 200, 1, 100 }, { "shear", -100, 100, 1, 0 },
  // The bend's Soft (30 Nov), after the Plane's matrix in its rest.
  { "soft", 0, 100, 1, 0 },
  /* The Plane's type's (1 Dec): Spin's Mix, its rate as hundredths of the
     note or of a hertz, its hand and Low keep in hertz; and the host's Plane
     amount, in halves, never seen. */
  { "spinMix", 0, 100, 1, 0 }, { "spinRatio", -200, 400, 1, 50 }, { "spinHz", -5000, 5000, 1, 0 },
  { "spinHand", 0, 100, 1, 100 }, { "spinLowKeep", 0, 400, 1, 0 }, { "amount", 0, 100, 0.5, 0 },
  // Orbit's knobs (1 Dec): Ring and Colour, and since 2 Dec the Mallet, in hundredths.
  { "orbitRing", 0, 100, 1, 0 }, { "orbitColour", 0, 100, 1, 50 }, { "orbitMallet", 0, 100, 1, 0 },
};
inline constexpr SelectSpec kPlaneSelects[] = {
  { "mirror", "0" "\x1f" "1" "\x1f" "2" "\x1f" "3", "0" },
  { "limit", "0" "\x1f" "1" "\x1f" "2", "0" },
  { "snap", "0" "\x1f" "6" "\x1f" "5", "0" },
  // Where the bend acts (30 Nov): on the chord after the sum, or on each note before it.
  { "mode", "chord" "\x1f" "each", "chord" },
  // The Plane's type (1 Dec), and what Spin's rate is in.
  { "type", "spin" "\x1f" "orbit" "\x1f" "crush" "\x1f" "custom", "spin" },
  { "spinIn", "note" "\x1f" "hz", "note" },
};
// Space (30 Nov): the width in per cent, the turn in degrees, the swing in hundredths of a hertz, the offset in tenths of a ms.
inline constexpr RangeSpec kSpaceRanges[] = {
  { "width", 0, 150, 1, 100 }, { "turn", -45, 45, 1, 0 }, { "swing", 0, 200, 1, 0 }, { "offset", 0, 200, 1, 0 },
};
// Its swing in bars of the tempo, or free at its rate.
inline constexpr SelectSpec kSpaceSelects[] = {
  { "sync", "" "\x1f" "8" "\x1f" "4" "\x1f" "2" "\x1f" "1" "\x1f" "1/2" "\x1f" "1/4", "" },
};
inline constexpr RangeSpec kEqRanges[] = {
  // The EQ (17 Nov): gains in tenths of a dB, each frequency its knob's place, the mid's width in tenths of an octave.
  { "low", -160, 120, 1, 0 }, { "mid", -160, 120, 1, 0 }, { "high", -160, 120, 1, 0 },
  { "lowFreq", 0, 1000, 1, 301 }, { "midFreq", 0, 1000, 1, 567 }, { "midWidth", 2, 40, 1, 10 },
  { "highFreq", 0, 1000, 1, 767 },
  // Its two cuts (23 Nov): each a place on the same law, at 30 Hz and 18 kHz to start since version 15, and its Q in hundredths.
  { "cutLowFreq", 0, 1000, 1, 59 }, { "cutLowQ", 50, 400, 1, 71 }, { "cutHighFreq", 0, 1000, 1, 985 },
  { "cutHighQ", 50, 400, 1, 71 },
};
inline constexpr RangeSpec kPhaserRanges[] = {
  { "mix", 0, 100, 1, 0 }, { "rate", 5, 500, 1, 30 }, { "depth", 0, 100, 1, 70 }, { "feedback", 0, 75, 1, 30 },
};
inline constexpr RangeSpec kChorusRanges[] = {
  { "mix", 0, 100, 1, 0 }, { "rate", 5, 500, 1, 60 }, { "depth", 0, 100, 1, 30 }, { "time", 10, 300, 1, 120 },
  { "feedback", 0, 90, 1, 0 },
  // Drift's (1 Dec): its Width in per cent, its copies and its Wander.
  { "width", 0, 100, 1, 50 }, { "copies", 3, 6, 1, 4 }, { "wander", 0, 100, 1, 0 },
};
// The Chorus's mode (1 Dec).
inline constexpr SelectSpec kChorusSelects[] = { { "mode", "chorus" "\x1f" "drift", "chorus" } };
inline constexpr RangeSpec kDelayRanges[] = {
  { "mix", 0, 100, 1, 0 }, { "ms", 10, 2000, 1, 375 }, { "feedback", 0, 90, 1, 35 },
  // F5c: the repeats' tone, low cut, width and wow.
  { "tone", 0, 100, 1, 100 }, { "lowCut", 0, 100, 1, 0 }, { "width", 0, 200, 1, 100 }, { "wow", 0, 100, 1, 0 },
  // The Delay's shift each repeat (1 Dec), in tenths of a hertz either way.
  { "shift", -300, 300, 1, 0 },
};
inline constexpr SelectSpec kDelaySelects[] = {
  { "sync", "" "\x1f" "1/2" "\x1f" "1/4" "\x1f" "1/8d" "\x1f" "1/8" "\x1f" "1/4t" "\x1f" "1/8t" "\x1f" "1/16", "" },
  // The Delay's fade (1 Dec).
  { "fade", "even" "\x1f" "phosphor", "even" },
};
inline constexpr RangeSpec kReverbRanges[] = {
  { "mix", 0, 100, 1, 0 }, { "size", 0, 100, 1, 40 }, { "tone", 0, 100, 1, 60 }, { "pre", 0, 100, 1, 10 },
  { "spread", 0, 100, 1, 0 },
};
// The Rotary (8 Dec): its Mix, Speed and Width in per cent; its Width at 75 to start, 45 degrees.
inline constexpr RangeSpec kRotaryRanges[] = {
  { "mix", 0, 100, 1, 0 }, { "speed", 0, 100, 1, 0 }, { "width", 0, 100, 1, 75 },
};
struct RackTypeControls {
  const char* code;
  const RangeSpec* ranges; std::size_t rangeCount;
  const SelectSpec* selects; std::size_t selectCount;
};
inline constexpr RackTypeControls kRackControls[] = {
  { "pl", kPlaneRanges, std::size(kPlaneRanges), kPlaneSelects, std::size(kPlaneSelects) },
  { "sp", kSpaceRanges, std::size(kSpaceRanges), kSpaceSelects, std::size(kSpaceSelects) },
  { "eq", kEqRanges, std::size(kEqRanges), nullptr, 0 },
  { "ph", kPhaserRanges, std::size(kPhaserRanges), nullptr, 0 },
  { "ch", kChorusRanges, std::size(kChorusRanges), kChorusSelects, std::size(kChorusSelects) },
  { "dl", kDelayRanges, std::size(kDelayRanges), kDelaySelects, std::size(kDelaySelects) },
  { "rv", kReverbRanges, std::size(kReverbRanges), nullptr, 0 },
  { "ro", kRotaryRanges, std::size(kRotaryRanges), nullptr, 0 },
};
// The instances whose controls the panel has: today's seven, one of each type (R2 changes nothing heard or seen).
inline constexpr const char* kPanelRack[] = { "pl1", "sp1", "eq1", "ph1", "ch1", "dl1", "rv1" };

/* An instance's control id taken apart: the type's controls and the name, for
   any instance of a type ("dl2-mix" since R4, when the rack may hold more
   than one of a type and the panel holds each further module's controls
   under its own id, made as it is first written); none for any other id.
   Nothing is made. */
struct RackControlOf { const RackTypeControls* type; std::string_view name; };
inline std::optional<RackControlOf> rackControlOf(std::string_view id) {
  const std::size_t dash = id.find('-');
  if (dash == std::string_view::npos) return std::nullopt;
  const std::string_view inst = id.substr(0, dash);
  bool held = inst.size() >= 3 && inst.size() <= 6 && inst[2] >= '1' && inst[2] <= '9';
  for (std::size_t i = 3; i < inst.size(); i++) held = held && inst[i] >= '0' && inst[i] <= '9';
  if (!held) return std::nullopt;
  for (const auto& t : kRackControls)
    if (inst.substr(0, 2) == t.code) return RackControlOf { &t, id.substr(dash + 1) };
  return std::nullopt;
}
/* Every slider and menu the panel has, each with its id: the page's own, then
   each instance's. For whatever builds the panel or reads it whole, never on
   the audio thread (it makes the instances' ids). */
template <class F> void forEachRange(F&& f) {
  for (const auto& r : kRanges) f(std::string(r.id), r);
  for (const char* inst : kPanelRack)
    for (const auto& t : kRackControls)
      if (std::string_view(inst).substr(0, 2) == t.code)
        for (std::size_t i = 0; i < t.rangeCount; i++) f(std::string(inst) + "-" + t.ranges[i].id, t.ranges[i]);
}
template <class F> void forEachSelect(F&& f) {
  for (const auto& s : kSelects) f(std::string(s.id), s);
  for (const char* inst : kPanelRack)
    for (const auto& t : kRackControls)
      if (std::string_view(inst).substr(0, 2) == t.code)
        for (std::size_t i = 0; i < t.selectCount; i++) f(std::string(inst) + "-" + t.selects[i].id, t.selects[i]);
}

/* The rack's controls as they were named before they were an instance's
   (R2, 2 Dec): a plugin state saved before keeps its hands on them by these
   names (`pluginHands`, and `pluginSliders` before that), and they are read
   as the first instance's. Frozen: the names were the static modules', and
   no control has been given one since. */
struct RackControlRename { const char* was; const char* is; };
inline constexpr RackControlRename kRackControlRenames[] = {
  { "planeType", "pl1-type" }, { "planeMode", "pl1-mode" }, { "planeAmount", "pl1-amount" },
  { "linkPlane", "pl1-link" }, { "spinIn", "pl1-spinIn" }, { "planeMirror", "pl1-mirror" },
  { "planeLimit", "pl1-limit" }, { "planeSnap", "pl1-snap" }, { "planeOS1", "pl1-os1" }, { "planeOS2", "pl1-os2" },
  { "planeOS4", "pl1-os4" }, { "spinMix", "pl1-spinMix" }, { "spinRatio", "pl1-spinRatio" },
  { "spinHz", "pl1-spinHz" }, { "orbitRing", "pl1-orbitRing" }, { "orbitColour", "pl1-orbitColour" },
  { "planeTwist", "pl1-twist" }, { "spinHand", "pl1-spinHand" }, { "spinLowKeep", "pl1-spinLowKeep" },
  { "planeRadius", "pl1-radius" }, { "planeSoft", "pl1-soft" }, { "planeScaleX", "pl1-scaleX" },
  { "planeScaleY", "pl1-scaleY" }, { "planeShear", "pl1-shear" }, { "planeTurn", "pl1-turn" },
  { "spaceSwing", "sp1-swing" }, { "linkSpace", "sp1-link" }, { "spaceSync", "sp1-sync" },
  { "spaceFull", "sp1-full" }, { "spaceWidth", "sp1-width" }, { "spaceTurn", "sp1-turn" },
  { "spaceOffset", "sp1-offset" }, { "eqOn", "eq1-on" }, { "eqCutLowOn", "eq1-cutLowOn" },
  { "eqLowOn", "eq1-lowOn" }, { "eqMidOn", "eq1-midOn" }, { "eqHighOn", "eq1-highOn" },
  { "eqCutHighOn", "eq1-cutHighOn" }, { "eqThumb", "eq1-thumb" }, { "linkEq", "eq1-link" }, { "eqLow", "eq1-low" },
  { "eqMid", "eq1-mid" }, { "eqHigh", "eq1-high" }, { "eqLowFreq", "eq1-lowFreq" }, { "eqMidFreq", "eq1-midFreq" },
  { "eqMidWidth", "eq1-midWidth" }, { "eqHighFreq", "eq1-highFreq" }, { "eqCutLowFreq", "eq1-cutLowFreq" },
  { "eqCutLowQ", "eq1-cutLowQ" }, { "eqCutHighFreq", "eq1-cutHighFreq" }, { "eqCutHighQ", "eq1-cutHighQ" },
  { "linkPhaser", "ph1-link" }, { "phaserMix", "ph1-mix" }, { "phaserRate", "ph1-rate" },
  { "phaserDepth", "ph1-depth" }, { "phaserFeedback", "ph1-feedback" }, { "linkChorus", "ch1-link" },
  { "chorusMode", "ch1-mode" }, { "chorusMix", "ch1-mix" }, { "chorusRate", "ch1-rate" },
  { "chorusDepth", "ch1-depth" }, { "driftWidth", "ch1-width" }, { "chorusTime", "ch1-time" },
  { "chorusFeedback", "ch1-feedback" }, { "driftCopies", "ch1-copies" }, { "driftWander", "ch1-wander" },
  { "linkDelay", "dl1-link" }, { "delayFade", "dl1-fade" }, { "delaySync", "dl1-sync" },
  { "delayPingPong", "dl1-pingPong" }, { "delayMix", "dl1-mix" }, { "delayMs", "dl1-ms" },
  { "delayFeedback", "dl1-feedback" }, { "delayTone", "dl1-tone" }, { "delayLowCut", "dl1-lowCut" },
  { "delayWidth", "dl1-width" }, { "delayWow", "dl1-wow" }, { "delayShift", "dl1-shift" },
  { "linkReverb", "rv1-link" }, { "reverbMix", "rv1-mix" }, { "reverbSize", "rv1-size" },
  { "reverbTone", "rv1-tone" }, { "reverbPre", "rv1-pre" }, { "reverbSpread", "rv1-spread" },
};
inline std::string_view rackControlRenamed(std::string_view id) {
  for (const auto& r : kRackControlRenames) if (id == r.was) return r.is;
  return id;
}

// The sliders the morph walks (MORPH_IDS), in the order the page found them
// when its script ran - which is not the DOM's order once the Bench has moved
// its sections, and leaves out the sliders made later (the trace scales, the
// LFO's rate) as well as the ones MORPH_SKIP names. The order is what a setup
// code writes an end in, so it is held to the page like the rest.
// Since G8 (11 Nov) without the scope's view - the trigger's level, position
// and holdoff, the timebase and the zoom - which frame the signal rather than
// change it, so a slide between two sounds leaves the screen where the player
// set it; the tempo stays, since it is heard. The page's MORPH_SKIP says more.
inline constexpr const char* kMorphIds[] = {
  // Level in the Generator since G7, after Glide, where the page lays it out.
  "morph", "width", "table", "glide", "amp", "envAttack", "envDecay", "envSustain", "envRelease", "envDelay", "envHold", "quantiseGlide", "tempo",
  // Since 30 Nov the older moves sit in the Plane's rest after Soft; Space follows. Since 1 Dec the line
  // has Spin's Mix and two rates before Custom's Twist, and Spin's rest its Hand and Low keep.
  "lag", "lagMix", "acCorner", "pl1-spinMix", "pl1-spinRatio", "pl1-spinHz", "pl1-orbitRing", "pl1-orbitColour", "pl1-orbitMallet", "pl1-twist", "pl1-spinHand", "pl1-spinLowKeep",
  "pl1-radius", "pl1-soft", "pl1-scaleX", "pl1-scaleY", "pl1-shear",
  "rotate", "pl1-turn", "sp1-width", "sp1-turn", "sp1-swing", "sp1-offset", "eq1-low", "eq1-mid", "eq1-high", "eq1-lowFreq", "eq1-midFreq", "eq1-midWidth", "eq1-highFreq", "eq1-cutLowFreq", "eq1-cutLowQ", "eq1-cutHighFreq", "eq1-cutHighQ", "ph1-mix", "ph1-rate", "ph1-depth", "ph1-feedback", "ch1-mix", "ch1-rate", "ch1-depth",
  // Drift's Width where the Chorus's Depth is on the line, and its Copies and Wander after the rest (1 Dec);
  // the Delay's Shift after Wow.
  "ch1-width", "ch1-time", "ch1-feedback", "ch1-copies", "ch1-wander", "dl1-mix", "dl1-ms", "dl1-feedback",
  "dl1-tone", "dl1-lowCut", "dl1-width", "dl1-wow", "dl1-shift", "rv1-mix", "rv1-size", "rv1-tone", "rv1-pre", "rv1-spread", "bar0", "bar1", "bar2", "bar3",
  "bar4", "bar5", "bar6", "bar7", "bar8", "freq", "phase", "oscFm", "oscBend", "oscBendAt", "oscRing", "oscSync",
  "oscSub", "oscSpread", "shpDrive", "shpFold", "vcfCut", "vcfRes", "vcfTrack", "vcfEnvAmt", "vcfAtk", "vcfDec",
  "vcfSus", "vcfRel", "vcfDelay", "vcfHold", "vcfVel", "inputDepth", "scanString", "filterCutoff", "filterRes",
  // The sound's own Width (16 Nov), in the Picture section after Scan's three: the setup's, so walked.
  "oscScan", "scanStrike", "scanSoft", "soundWidth", "menvAtk", "menvDec", "menvSus", "menvRel", "menvDelay", "menvHold",
};

}  // namespace scope
