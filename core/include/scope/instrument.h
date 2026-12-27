// The whole instrument as the plugin plays it: the core's generator, and over
// it the brain - the keyboard, the matrix and every source, the clock, the
// score, the hearing, the picture the photocell reads - with the page as its
// face. It was the plugin's processor until the site wanted to run the same
// brain (plugin/PLAN.md, stage 5f); everything here is what the processor
// did that is not JUCE's, so the plugin and the site's worklet are two thin
// owners of one instrument and cannot come to disagree about what a hand on
// the page does.
//
// What stays with the owner, because only it knows: the host's parameters
// (it hands over the ones moved since the last block, and is told when a
// slider it follows has moved or a setup has loaded), the host's transport,
// the MIDI that arrives and where what is sent goes, and any locking. The
// instrument is single-threaded; the plugin queues the page's commands under
// a lock and applies them at the top of a block, and the worklet, whose
// messages already arrive between blocks, applies them as they come.

#pragma once

#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <atomic>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "scope/generator.h"
#include "scope/hearing.h"
#include "scope/keyboard.h"
#include "scope/lfo.h"
#include "scope/limiter.h"
#include "scope/matrix.h"
#include "scope/restore.h"
#include "scope/fold.h"
#include "scope/paint.h"
#include "scope/scan.h"
#include "scope/screen.h"
#include "scope/sources.h"

namespace scope {

/* The rack's banks warmed for a rack (R4, plane.h's store): for every module
   of a type beyond the first, whose banks each rack makes for itself, a bank
   for each of the generator's two racks. On the calling thread, which must
   not be an audio thread: the plugin's message thread before it queues a
   setup or a rack edit, the worklet between its blocks (warmsItself). */
inline void warmRack(double rate, const std::vector<RackId>& entries, Rack::Stores* into = nullptr) {
  std::array<int, kRackPlaces> count {};
  for (const auto& e : entries) if (e.place >= 0 && e.place < kRackPlaces) count[static_cast<std::size_t>(e.place)]++;
  for (int k = 0; k < kRackPlaces; k++)
    if (count[static_cast<std::size_t>(k)] > 1) Rack::warm(rate, k, 2 * (count[static_cast<std::size_t>(k)] - 1), into);
}
inline void warmRack(double rate, const Json& setup, Rack::Stores* into = nullptr) {
  warmRack(rate, rackEntries(setup.type == Json::Type::Object ? setup.get("rack") : nullptr), into);
}

class Instrument {
 public:
  /* The last `kPictureFrames` of what was played, left and right, for the
     page to draw. About 170 ms at 48 kHz: enough for the scope's longer
     timebases and for the readout's analysis, at 64 KB a fetch. 2048 was a
     twentieth of a second, shorter than a 5 ms/div screen. */
  static constexpr std::size_t kPictureFrames = 8192;
  /* The picture, drawn here for the photocell and the picture's sources so
     their loops go on with the window closed (stage 4): captured from the
     picture ring by the view the page set, at the page's sixty frames a
     second of audio time, on a canvas of the size the page's trace usually
     is. The grid depends on that size only through the Y-T walk's peak bars,
     one a pixel; X-Y draws on a square however wide the canvas. */
  static constexpr Canvas kCanvas { 846, 534, false, 0 };

  /* What the instrument tells its owner. `midiOut`: bytes the page would send
     to a MIDI port, at the sample of the block that sent them. `sliderMoved`:
     a slider moved by the page, for a host parameter on it to follow.
     `loaded`: a setup loaded, for the host's parameters to read back. */
  struct Hooks {
    std::function<void(const std::uint8_t* bytes, int length, int sample)> midiOut;
    std::function<void(const std::string& id, double value)> sliderMoved;
    std::function<void()> loaded;
    /* The heard pair as it stands before the limiter (5a), for a harness
       that holds the limiter to the page's: a block's piece at a time, both
       channels. Nothing that plays sets it. */
    std::function<void(const float* left, const float* right, int frames)> beforeLimit;
  };
  // The host's transport for a block, where it gives one.
  struct Transport { double bpm = 120; std::optional<double> ppq; bool playing = false; };
  /* A MIDI message at its sample in the block, and how many milliseconds
     before that sample it really came, where its owner knows better than
     the sample says. A host places each message at its own sample, so the
     plugin leaves it at nought; the site's worklet can only hand a message
     over at the top of the next block, which is late by however long the
     browser held it, so the page sends each one's time with it and the
     bridge works this out (10 Nov). Only the clock reads it: a tick timed
     by its block was off by up to a callback's worth, the tempo it was read
     from swung by more than the delay's slack, and a synced delay's read
     head glided back and forth - Sync warbled on the site and not in parity,
     which times its ticks exactly. */
  struct Event { int sample; const std::uint8_t* data; std::size_t size; double earlyMs = 0; };
  // A host parameter moved since the last block: a hand on its slider.
  struct HostSlider { const char* id; double value; };
  /* A block's input: what a host's input bus or a page's microphone hands
     over, its right channel null for a mono input. It also carried a rack's
     lanes until P5 cut the rack: a host plays files, each track its own
     instance. */
  struct Input {
    const float* left;
    const float* right;
  };
  // The most lanes the ring keeps: the page's MAX_LANES.
  static constexpr int kRingLanes = kMaxLanes;
  /* The band split's four bands, as the page's BANDS has them: a highpass at
     the lower edge, a lowpass at the upper, nought for none. */
  static constexpr int kBandCount = 4;
  static constexpr std::array<std::array<double, 2>, kBandCount> kBandEdges { { { 0, 120 }, { 120, 800 }, { 800, 4000 }, { 4000, 0 } } };

  /* One hand from the page: a slider moved (by id and the value the browser
     holds), a setup loaded (a preset, a code), a menu, a switch or a text box
     changed (its value as text, a switch's as true or false), a button
     pressed, the routings as an edit left them, the fade sent whole. Made by
     the functions below, which refuse what could not be done - a slider the
     panel has not got, a code that does not read, a fade that is not JSON -
     so the owner can say so at once rather than a block later. */
  /* A menu's, a switch's or a text box's value, the routings' text and the
     fade's JSON are made once, by whoever makes the command - the plugin's
     message thread - and held by pointer (A3): the hand that keeps it shares
     it, so the audio thread that applies the command copies a pointer, not a
     tree, and never frees one (the owner hands spent commands back). */
  struct Command {
    enum Kind { Slider, Setup, Control, Click, Routings, Fade } kind;
    std::string id; std::u16string text; std::shared_ptr<const Json> value; std::optional<Json> setup;
    double number = 0;  // a slider's text as the slider reads it, read where the command is made (sliderTextNumber)
  };
  /* Text of a fixed size, for a hand's key and id (A3): what a hand names
     is a control's id - eighteen characters at the longest - so a hand is
     a record made and moved without allocating. A name past kCap would be
     cut; none comes near it. */
  struct FixedText {
    static constexpr std::size_t kCap = 64;
    std::array<char, kCap> chars {};
    std::uint8_t length = 0;
    FixedText() = default;
    FixedText(std::string_view v) { assign(v); }  // NOLINT: made from a name wherever a name is
    void assign(std::string_view v) {
      length = static_cast<std::uint8_t>(std::min(v.size(), kCap));
      std::memcpy(chars.data(), v.data(), length);
    }
    std::string_view view() const { return { chars.data(), length }; }
  };
  /* One hand on the setup since it was loaded, as the state keeps it: what
     `remember` compares it by (its key - "s:vcfCut", "c:arpRate",
     "k:hand#3", "r", "f"), and what is written out for it, [kind, id] and
     its value. A fixed record since A3: a slider's value kept as its number
     and written as the browser writes it when the state is read, a menu's
     pick as text, and a value that came with a command - a switch, a text
     box, the routings, the fade - by the command's pointer. Until A3 each
     hand was a JSON tree made on the audio thread, three or four
     allocations a parameter a block under a host's automation. */
  struct Hand {
    static constexpr std::size_t kText = FixedText::kCap;
    enum Value : std::uint8_t { None, Number, Text, Shared };
    FixedText key;
    char kind = 'k';
    FixedText id;
    Value value = None;
    double number = 0;
    FixedText text;
    std::shared_ptr<const Json> shared;
    static Hand ofPress(std::string_view key, std::string_view id) { Hand h; h.key = key; h.kind = 'k'; h.id = id; return h; }
    static Hand ofNumber(std::string_view key, char kind, std::string_view id, double v) {
      Hand h; h.key = key; h.kind = kind; h.id = id; h.value = Number; h.number = v; return h;
    }
    static Hand ofText(std::string_view key, char kind, std::string_view id, std::string_view v) {
      Hand h; h.key = key; h.kind = kind; h.id = id; h.value = Text; h.text = v; return h;
    }
    static Hand ofShared(std::string_view key, char kind, std::string_view id, std::shared_ptr<const Json> v) {
      Hand h; h.key = key; h.kind = kind; h.id = id; h.value = Shared; h.shared = std::move(v); return h;
    }
    // As the saved state writes it: [kind, id] and its value. The reader's work, never the audio thread's.
    Json json() const {
      Json out = Json::array();
      out.a.push_back(Json::string(std::string_view(&kind, 1)));
      out.a.push_back(Json::string(id.view()));
      if (value == Number) out.a.push_back(Json::string(std::string_view(jsNumberToString(number))));
      else if (value == Text) out.a.push_back(Json::string(text.view()));
      else if (value == Shared) out.a.push_back(shared ? *shared : Json::null());
      return out;
    }
  };
  /* The state as the audio thread hands it over (A3): the setup loaded,
     shared and never copied there; the hands as records; what the state
     carries beside the setup; and the trees no hand holds any more, for the
     reader to let go of. `stateSetupOf` makes the setup of it, on the
     reader's thread. */
  struct StateParts {
    std::shared_ptr<const Json> setup;
    std::vector<Hand> hands;
    std::vector<std::shared_ptr<const Json>> retired;
    bool drawsInput = false, bands = false;
    double output = 100, width = 100;
  };
  static constexpr std::size_t kHandRoom = 1024;

  static std::optional<Command> slider(const std::string& id, const std::u16string& text) {
    if (!rangeSpec(id)) return std::nullopt;
    return Command { Command::Slider, id, text, {}, std::nullopt, sliderTextNumber(text) };
  }
  static std::optional<Command> setup(std::string_view code) {
    auto decoded = decodeSetup(code);
    if (decoded.kind != DecodedSetup::Kind::Read) return std::nullopt;
    return Command { Command::Setup, {}, {}, {}, std::move(decoded.setup) };
  }
  static Command control(const std::string& id, Json value) {
    return { Command::Control, id, {}, std::make_shared<const Json>(std::move(value)), std::nullopt };
  }
  static Command click(const std::string& id) { return { Command::Click, id, {}, {}, std::nullopt }; }
  static Command routings(std::string_view text) {
    std::u16string units = utf8To16(text);
    auto shared = std::make_shared<const Json>(Json::string(units));
    return { Command::Routings, {}, std::move(units), std::move(shared), std::nullopt };
  }
  static std::optional<Command> fade(std::string_view json) {
    const auto parsed = jsonParse(utf8To16(json));
    if (!parsed) return std::nullopt;
    return Command { Command::Fade, {}, {}, std::make_shared<const Json>(*parsed), std::nullopt };
  }

  Hooks hooks;

  bool prepared() const { return brain_ != nullptr; }
  double rate() const { return rate_; }

  /* Everything made again for a rate and a block size, and `setup` loaded as
     the host's (a project's state, or the preset it opens on). */
  void prepare(double sampleRate, int samplesPerBlock, const Json& setup) {
    rate_ = sampleRate;
    // The state's bookkeeping's room, made here so a hand on the audio thread makes nothing (A3).
    hands_.reserve(kHandRoom);
    retired_.reserve(kHandRoom);
    hostMoved_.reserve(64);
    // The page's two LFOs as it starts them.
    lfos_.assign(2, Lfo {});
    lfos_[0].rate = 0.2; lfos_[0].depth = 0.5;
    lfos_[1].rate = 0.5; lfos_[1].depth = 0.3;
    scan_ = std::make_unique<ScanReader>();  // its tables made here, off the audio thread
    // The painter too (paint.h): a few megabytes, made here so switching to Paint on the audio thread makes nothing.
    painter_ = std::make_unique<Painter>(paintParams_);
    paintOn_ = false;
    paintHeld_ = { { 1, 1 } };
    // The default cycles' tables, and the setup's own, built here rather than
    // by a load on the audio thread later (CycleCache).
    for (int k = 0; k < static_cast<int>(kCycleSlots); k++) CycleCache::shared().warm(cycleDefault(k));
    warmCycles(setup);
    core_ = std::make_unique<Generator>(sampleRate, slot::Used, lfos_);
    core_->useStores(&rackStores_);
    notes_ = std::make_unique<GeneratorNotes>(*core_);
    brain_ = std::make_unique<Brain>();
    clockIn_ = std::make_unique<ClockIn>(brain_->clock);
    keyboard_ = std::make_unique<Keyboard>(*notes_, clockIn_.get());
    learnedSeen_ = 0;
    // The layer the panel shows follows the keyboard, as the page's syncLayers has it.
    keyboard_->setLayerPanel([this] { syncLayerPanel(*brain_, *core_, *keyboard_); });
    // A note strikes the screen where Scan reads (P7b).
    keyboard_->setStrike([this](int note, double velocity, int layers) { scanStrike(note, velocity, layers); });
    // The expression pedal is the Picture amount, held as the slider holds it.
    // A known limitation: the plugin's page is not told, so its slider stays
    // where the hand left it while the sound follows the foot. Telling it as a
    // host parameter is told - a kept hand, hostVersion and hostMoved - would
    // now move just that knob on the page, which restored its whole setup at
    // every count until 7 Nov; what is left is a kept hand at a pedal's
    // message rate, dozens a second, each allocating on the audio thread.
    // On the hand or hands the Picture section's Amount is on (G6), as the page's slider moved by it.
    keyboard_->setSwell([this](double amount) { pictureAmountTo(*brain_, *keyboard_, amount); });
    /* The wheel or pressure given to the Picture amount, as the expression
       pedal sets it, or to Scan's depth, as a hand on its slider (6 Nov);
       the bend and the vibrato the keyboard sets on the generator itself.
       None is a hand on the setup, being where the hands are. */
    keyboard_->setExpress([this](Keyboard::Express to, double v) {
      if (to == Keyboard::Express::Picture) pictureAmountTo(*brain_, *keyboard_, v * 100);
      else if (to == Keyboard::Express::Scan) scope::moveSliderTo("oscScan", v * 100, *brain_, *core_, *keyboard_, lfos_);
    });
    matrix_ = std::make_unique<Matrix>();
    sources_ = std::make_unique<CoreSources>(*matrix_, *core_, lfos_, *keyboard_);
    /* What it hears is the picture, the generator's unless it is drawing its
       input: while it is the generator's, every hearing source is a loop,
       with the picture's reach, and the onset is refused anything it could
       strike. Which source is drawn outlives a prepare, as a host's input
       does. */
    hearing_ = std::make_unique<HearingSources>(*matrix_);
    hearing_->hears(!drawsInput_);
    nowMs_ = 0;
    lastBlockMs_ = 0;
    stepPos_ = 0;
    stepStartMs_ = 0;
    ramps_ = {};
    linkClock(*brain_, lfos_);
    /* The page's MIDI out, a port chosen once and for good: the owner's MIDI
       out is always there, and whether anything listens to it is the owner's
       business. Channel 1, the page's default; the page's menu for it is not
       the instrument's yet. */
    midiOut_ = std::make_unique<MidiOut>([this](const std::uint8_t* bytes, int length) {
      if (hooks.midiOut) hooks.midiOut(bytes, length, outAt_);
    });
    midiOut_->choose(true, 0);
    brain_->out = midiOut_.get();
    keyboard_->setOut(midiOut_.get());
    Generator* gen = core_.get();
    strike_ = [gen](double hz, double velocity) { gen->strike(hz, velocity); };
    brainSources_ = std::make_unique<BrainSources>(*matrix_, *brain_);
    // The view's destinations before any setup, so a preset's routings onto them are heard.
    pictureRun_ = std::make_unique<PictureRun>(*matrix_, *brain_);
    pictureSource_.rate = sampleRate;
    /* The capture ring and the bands' filter memory start empty, as a project
       reopened starts. Prepared again - a host's rate or device changing - the
       ring held the picture from before, at the rate from before, and the new
       phosphor drew it: the sound parted from the same state reopened 22 ms in
       (the shell test, 6 Nov). */
    for (auto& v : picture_) v = 0.0f;
    pictureAt_.store(0);
    bandMemory_ = {};
    bandFilters();
    pictureSource_.capacity = static_cast<double>(kPictureFrames);
    pictureSource_.channels = 2;
    lanesServed_.store(2, std::memory_order_relaxed);
    pictureSource_.lanes = false;
    /* The latest n frames of the ring, oldest first, nought before the start
       of what it holds - which the capacity says it never asks for - into
       lanes the caller keeps. A lane count other than the one they have is
       a change in what is drawn, a hand on the face, and makes its lanes
       then, with room for the most a capture asks; otherwise this only
       writes (G8). */
    captureMost_ = captureMost(sampleRate, static_cast<double>(kPictureFrames));
    pictureSource_.latest = [this](std::size_t n, std::vector<Lane>& out) {
      const auto lanes = static_cast<std::size_t>(pictureSource_.channels);
      if (out.size() != lanes) {
        out.resize(lanes);
        for (auto& lane : out) lane.reserve(captureMost_);
      }
      for (std::size_t c = 0; c < lanes; ++c) {
        out[c].resize(n);
        latestLane(static_cast<int>(c), out[c].data(), n);
      }
    };
    /* A host is always a keyboard, so the generator is gated from the start -
       silent until a note - which is what the page's first frame does. Derived
       by the keyboard, not set here. Until 10 Nov the site's page said when it
       had no keyboard (the `keyboardPresent` control), and the generator then
       played with no note; the site is silent until a note now too, so no
       page sends it, and only parity's fixtures for a generator heard without
       a note do. */
    keyboard_->setPresent(true);
    load(setup, true);
    /* The capture's room, for as many lanes as the setup draws: made here so
       the first frame on the audio thread makes nothing (G8). */
    pictureRun_->reserve(notes_->layout() == Layout::Each || bands_ ? 4 : 2, sampleRate, static_cast<double>(kPictureFrames));
    // Opening at the Output and the Width it was saved at, not gliding to them (G7).
    core_->settleOutput();
    keyboard_->frame();
    changed_ = true;
    hearL_.assign(kHearN, 0.0f);
    hearR_.assign(kHearN, 0.0f);
    const auto size = static_cast<std::size_t>(std::max(64, samplesPerBlock));
    pictureL_.assign(size, 0.0f); pictureR_.assign(size, 0.0f); spare_.assign(size, 0.0f); mono_.assign(size, 0.0f);
    pictureBL_.assign(size, 0.0f); pictureBR_.assign(size, 0.0f);
    meterL_.assign(size, 0.0f); meterR_.assign(size, 0.0f);
    meterLimiter_.prepare(sampleRate);
    meterLimiter_.settle();  // not at the node's -14 dB, which read as "running away" for the first frames (Limiter::settle)
    /* The limiter starts settled, as the page's node stands after a silence, its lookahead empty
       (15 Dec, the owner's): the node's own opening pulled the first 50 ms of a note down by up
       to 2.5 dB and read -14.3 dB for two seconds (Limiter::settle says why). */
    limiter_.prepare(sampleRate);
    limiter_.settle();
  }

  /* How late the instrument puts its sound, in frames: the limiter's
     lookahead (5a), which a host is told so it can line the track up. */
  int latency() const { return limiter_.latency(); }
  /* How hard the limiter works, in dB, as the page's `monitorLimiting` reads
     its chains: nought or below, the node's reduction (nought from the
     start since 15 Dec, the limiter opening settled). */
  float limiterReduction() const { return limiter_.reduction(); }
  /* What the picture's meter is handed (16 Nov): the reduction the drawn
     pair would have needed, as it was heard before every note was heard in
     both ears - the lanes summed, the score, at the Output - from a limiter
     of its own that is never heard. Every note in both ears is louder than a
     leaned note was, and a held chord works the heard limiter up to two and a
     half decibels harder; handed that, the meter's running-away verdict, and
     the push it holds, would move with how wide you listen (on a loud chord
     on Bass under the pad it did, where the picture had not). So the loop
     reads the picture's own loudness, at any Width. */
  double limiting() const { return limiterOn_ ? std::fmin(0.0, static_cast<double>(meterLimiter_.reduction())) : 0.0; }

  /* Whether the instrument warms the rack's banks itself as a setup or a rack
     edit arrives (R4): true where the thread that applies them may make
     things - the site's worklet between its blocks, a harness, an offline
     render - and false in the plugin, whose audio thread applies them, and
     which warms on its message thread before it queues them (warmRack). */
  bool warmsItself = true;
  /* The banks a setup's rack or a rack edit wants, warmed into this
     instrument's own stores (10 Dec) on the calling thread, never the audio
     thread: what the plugin's message thread calls, for its own instance,
     at the rate it is about to play at. The free `warmRack` warms the
     process's store, which any rack takes from after its own. */
  void warmRack(double rate, const Json& setup) { scope::warmRack(rate, setup, &rackStores_); }
  void warmRack(double rate, const std::vector<RackId>& entries) { scope::warmRack(rate, entries, &rackStores_); }
  // A setup loaded as a preset is: the core restored, the hands on it since put back.
  void load(const Json& setup, bool fromHost) {
    if (warmsItself) warmRack(rate_, setup);  // this instrument's own
    setup_ = setup;
    hands_.clear();
    restoreSetup(setup_, *brain_, *core_, *keyboard_, *matrix_, lfos_);
    /* The hand the face is editing is not the setup's (G6), and a load leaves
       it where it is: kept as the first hand, so the hands after it that
       move a hand's own control go back to that hand when a project opens. */
    if (keyboard_->edit() == 1) {
      char key[32];
      std::snprintf(key, sizeof key, "k:hand#%d", ++presses_);
      remember(Hand::ofPress(key, "editHandB"));
    }
    // Nothing read for a quarter of a second while it lands, as the page's restoreInto opens with scanFreeze -
    // for a layer with a table to go on playing; one with none reads at once (ScanReader::freeze says why).
    scan_->freeze(nowMs_);
    /* The sliders moved since this setup was first loaded, as a state saved
       before the menus reached the plugin wrote them: "id=value;...", put back
       as hands on them. One saved since has none of these, and its hands
       follow in `pluginHands`. */
    if (const Json* moved = setup_.type == Json::Type::Object ? setup_.get("pluginSliders") : nullptr) {
      if (moved->type == Json::Type::String) {
        const std::string text = utf16To8(moved->s);
        std::size_t at = 0;
        while (at < text.size()) {
          const std::size_t end = std::min(text.find(';', at), text.size());
          const std::string pair = text.substr(at, end - at);
          const std::size_t eq = pair.find('=');
          const std::string slider(rackControlRenamed(eq != std::string::npos ? pair.substr(0, eq) : std::string()));
          if (eq != std::string::npos && rangeSpec(slider)) moveTo(slider, toU16(pair.substr(eq + 1)), false);
          at = end + 1;
        }
      }
    }
    /* A folded state's links and where its morph was applied (A3,
       foldedState): what the setup restored cannot say, put back before any
       hand, as they stood when the state was folded or its setup last
       changed. Kept in the setup, so the state made from it says them too,
       and the face reads them there (hostApply). */
    if (const Json* own = setup_.type == Json::Type::Object ? setup_.get("pluginOwn") : nullptr) ownFrom(*own);
    if (const Json* at = setup_.type == Json::Type::Object ? setup_.get("pluginMorphAt") : nullptr)
      if (at->type == Json::Type::Number && std::isfinite(at->n)) brain_->morphApplied = at->n;
    if (const Json* hands = setup_.type == Json::Type::Object ? setup_.get("pluginHands") : nullptr) {
      if (hands->type == Json::Type::Array) for (const auto& hand : hands->a) replay(hand);
    }
    /* A state saved folded (A3) has no hands: the setup is all of it but
       the two things no setup carries, the fade the face last sent and
       which hand the face edits, each put back as the hand it was. */
    if (const Json* fade = setup_.type == Json::Type::Object ? setup_.get("pluginFade") : nullptr) fadeTo(*fade);
    if (const Json* edit = setup_.type == Json::Type::Object ? setup_.get("pluginEdit") : nullptr)
      if (edit->type == Json::Type::Number && edit->n == 1 && keyboard_->edit() != 1) press("editHandB");
    // A saved state says which source was drawn; a preset or a code from the page says nothing, and changes nothing.
    if (const Json* drawn = setup_.type == Json::Type::Object ? setup_.get("pluginInput") : nullptr)
      drawFrom(drawn->type == Json::Type::Bool && drawn->b);
    if (const Json* split = setup_.type == Json::Type::Object ? setup_.get("pluginBands") : nullptr)
      drawBands(split->type == Json::Type::Bool && split->b);
    /* The master Output (G7), which a saved state carries beside the setup,
       as it carries the input: a project reopens at the level it was heard
       at. A preset or a code says nothing, and leaves it where it is - which
       is the point of its being no setup's: loading a sound must not change
       how loud you are listening. Not a hand, so no hand clears it. */
    if (const Json* out = setup_.type == Json::Type::Object ? setup_.get("pluginOutput") : nullptr) {
      if (out->type == Json::Type::Number) scope::moveSliderTo("output", out->n, *brain_, *core_, *keyboard_, lfos_);
      setup_.erase("pluginOutput");
    }
    // And the Width (12 Nov), `pluginWidth`, kept and read the same way.
    if (const Json* w = setup_.type == Json::Type::Object ? setup_.get("pluginWidth") : nullptr) {
      if (w->type == Json::Type::Number) scope::moveSliderTo("stereoWidth", w->n, *brain_, *core_, *keyboard_, lfos_);
      setup_.erase("pluginWidth");
    }
    setupShared();
    // A setup restores two lanes' worth of view; the band split has four, and keeps them.
    if (bands_) { brain_->view.capture.channels.resize(static_cast<std::size_t>(kBandCount)); fitView(*brain_); }
    if (hooks.loaded) hooks.loaded();
    changed_ = true;
    // A load, from anywhere, is a fresh start for the knobs the host has moved.
    hostMoved_.clear();
    if (fromHost) { hostVersion_++; hostLoads_++; }
  }

  // One of the page's hands, done now: the owner calls it at the top of a block.
  void apply(const Command& command) {
    /* A hand is applied between blocks, so whatever it sends to the MIDI out
       - a Stop's panic, the arpeggiator's last note ended by its menu or a
       setup - goes at the next block's first sample, not where the last
       block's last step left the out, which can be past a shorter block's end. */
    outAt_ = 0;
    switch (command.kind) {
      case Command::Setup: load(*command.setup, false); break;
      case Command::Slider: moveToRead(command.id, command.number, false); break;
      case Command::Control: change(command.id, *command.value, command.value); break;
      case Command::Click: press(command.id); break;
      case Command::Routings: route(command.text, command.value); break;
      case Command::Fade: fadeTo(*command.value, command.value); break;
    }
  }

  /* One block, in steps of 128 frames whatever the host's block (6 Nov): the
     page's once-a-frame work at the top of each step, then the generator up
     to each MIDI event, the event, and on. The steps fall on every 128th
     frame of the instrument's life and carry across the host's blocks, so a
     block of 100 or 441 frames is as good as one of 2048: the same samples
     come out. They used to be the host's blocks, so the matrix, the LFOs'
     routes, the picture stage and the clock stepped once a host block, and
     at 512 or 2048 the plugin was another instrument than the site, whose
     worklet steps every 128, and an offline render changed with the
     buffer. A host's parameter moved is walked from where it stood to where
     it was put across the steps its block holds, rather than stepped at
     the block's top, and kept as one hand at the end. `right` may be null;
     `transport` is null where the host gives none, and is the block's first
     frame's, carried on to each step's. */
  static constexpr int kStepFrames = 128;  // the site's worklet's block
  void block(float* left, float* right, int frames, const Event* events, std::size_t eventCount, const Transport* transport,
             const HostSlider* sliders, std::size_t sliderCount, const Input* input = nullptr) {
    const int firstStep = stepPos_ == 0 ? 0 : kStepFrames - stepPos_;
    const int steps = firstStep < frames ? (frames - firstStep + kStepFrames - 1) / kStepFrames : 0;
    for (std::size_t i = 0; i < sliderCount; ++i) rampTo(sliders[i].id, sliders[i].value, std::max(1, steps));
    /* A block of no frames still brings its events: JUCE's VST3 wrapper
       hands MIDI over in a processBlock of none, and the loop below, which
       plays a piece at a time, played nothing and dropped them, so a
       note-off there left the note held (the outside review, 17 Nov). Each
       goes to the clock and the keyboard at the block's first frame, as
       play does; an arpeggiator's wake waits for a block with room for it. */
    if (frames <= 0) {
      const double now = stepStartMs_ + 1000.0 * stepPos_ / rate_;
      for (std::size_t k = 0; k < eventCount; ++k) {
        outAt_ = 0;
        keyboard_->setNow(now);
        clockIn_->at(now - events[k].earlyMs);
        keyboard_->bytes(events[k].data, events[k].size);
      }
      if (keyboard_->learned() != learnedSeen_) keepLearned();
      return;
    }
    int pos = 0;
    std::size_t e = 0;
    while (pos < frames) {
      if (stepPos_ == 0) {
        if (transport) {
          Transport now = *transport;
          // On to this step's first frame, while it plays; stopped, the host's position stands.
          if (now.ppq && now.playing) *now.ppq += pos / rate_ * now.bpm / 60;
          step(&now, pos);
        } else {
          step(nullptr, pos);
        }
      }
      const int n = std::min(kStepFrames - stepPos_, frames - pos);
      std::size_t upTo = e;
      if (pos + n >= frames) upTo = eventCount;
      else while (upTo < eventCount && events[upTo].sample < pos + n) ++upTo;
      Input shifted { nullptr, nullptr };
      if (input) shifted = Input { input->left + pos, input->right ? input->right + pos : nullptr };
      input_ = input ? &shifted : nullptr;
      play(left + pos, right ? right + pos : nullptr, n, events + e, upTo - e, pos);
      input_ = nullptr;
      e = upTo;
      pos += n;
      stepPos_ = (stepPos_ + n) % kStepFrames;
    }
  }

 private:
  // The once-a-frame work, at the top of a step `at` frames into the host's block.
  void step(const Transport* transport, int at) {
    /* The page's once-a-frame work, once a block and before it: the
       keyboard's controllers walk and its gate and chord are worked out
       again, the matrix steps its fades, fires its events and compiles its
       routes, the morph walks its sliders, and the generator holds those
       routes across the block, as the worklet does. First of all the clock,
       as in the page's frame: the host's transport where it gives one, then
       the clock's step, which sets the locked oscillators' rates. */
    brain_->clock.setNow(nowMs_);
    if (transport) brain_->clock.host(transport->bpm, transport->ppq, transport->playing, nowMs_);
    clockFrame(*brain_, *core_, nowMs_);
    /* The host's parameters, each as a hand on its slider: the slider set by
       the number, as the text of it would set it, and its handler run, all
       without allocating (5v). Keeping the hand for the state still does, as
       the state's publishing at the block's end does (PLAN.md, 5v). */
    stepRamps();
    /* The level was followed here, over the last 2048 frames of the picture,
       for the source F4b cut; nothing read it after, and the second review's
       sweep took it out (the meter is the page's own). The hearing, from the
       last 4096 frames, its held key the lowest the
       hands hold. Once a block where the page's is once a frame. It was made
       with room for this window, so it allocates nothing here (5t). And only
       while a routing heard comes from it: the family is parked, and its
       transform every block was about five points of a core on the plain
       sine for readings nothing read (second review, part 2). Asked at this
       step's time, as the page asks at its frame's. */
    const bool heard = matrix_->routedFrom("hear.", nowMs_);
    std::optional<double> heldHz;
    if (heard) {
      window(hearL_, &hearR_);
      if (!keyboard_->notes().empty()) {
        int low = keyboard_->notes().front().note;
        for (const auto& held : keyboard_->notes()) low = std::min(low, held.note);
        heldHz = midiHz(low);
      }
    }
    hearing_->hears(hearsItself());
    hearing_->setNow(nowMs_);
    hearing_->step(*matrix_, running_, heard, hearL_.data(), hearL_.data(), hearR_.data(), hearL_.size(), rate_, lastBlockMs_, heldHz, nowMs_);
    keyboard_->setNow(nowMs_);
    keyboard_->setTempo(brain_->clock.bpm);
    keyboard_->frame();
    outAt_ = at;  // what is sent before the step's events is sent at its top
    /* The score's step, the arpeggio's and the events, in the page's frame's
       order: once a step, as the page does them once a frame, so a note-off
       due inside a step goes at the next step's top - 2.7 ms late at most,
       where the page's frames are 17 ms apart. The score
       reads the grid drawn here, as the last picture frame left it. */
    scoreTick(brain_->score, nowMs_, running_, brain_->clock, pictureRun_->phosphor().grid().data(),
              keyMask(brain_->keyRoot, brain_->keyScale), strike_, midiOut_.get());
    /* The arpeggio on the host's beat while a host's transport plays, and
       free on the audio clock otherwise (Keyboard::setBeat, 16 Dec, the
       owner's): then the step due this frame, if one is, and the next grid
       line's wake if it falls inside this step, so it plays at its sample. */
    {
      const Clock& c = brain_->clock;
      keyboard_->setBeat(c.from == Clock::From::Host && c.running ? std::optional<double>(c.beat(nowMs_)) : std::nullopt);
    }
    keyboard_->arpTick(nowMs_);
    keyboard_->arpPlan(1000.0 * kStepFrames / rate_);
    /* The picture's frame, when a sixtieth of a second of audio has gone: the
       capture, and the photocell and the picture's sources stepped from the
       grid the last frame left, before the matrix reads them - with the
       limiter's reduction as the last step left it, as the page's meter
       reads its chain's node (5a; nought until then). Its capture and its
       walk allocated as they went, a known cost on this thread from 5v
       until G8: the capture now writes into frames kept from frame to frame
       and the walk points at its figures rather than copying them, so a
       steady frame allocates nothing (parity's block_alloc_cpp). */
    const bool pictureFrame = pictureRun_->due(nowMs_);
    if (pictureFrame) {
      // Painting (paint.h): the switch as the setup has it, then the brushes and the map, so the stage reads this frame's paint.
      if ((brain_->draws == "paint") != paintOn_) switchPaint(!paintOn_);
      // Clear wipes the painting too, while it is shown (the trace's grid is wiped at the draw, which reads the same press).
      if (paintOn_ && brain_->view.wipe) painter_->clear();
      if (paintOn_) paintFrame();
      pictureRun_->before(*matrix_, pictureSource_, limiting());
      if (paintOn_) paintScanFrame(); else scanFrame();
    }
    matrix_->setLayered(keyboard_->layersOn());
    matrix_->setStrikes(keyboard_->strikes());
    // Whether each layer's sound is moved by its own picture (P6): as the frame's step left it, for the frame's destinations.
    matrix_->setLayerPictures(pictureRun_->layers().live());
    matrix_->frame(nowMs_);
    /* After the matrix, so a source on the fader is already counted. The walk
       moves sliders by number and fires their handlers, none of which
       allocates (5v). It stays here, on the audio thread, rather than going
       to the message thread: here it moves in step with the audio, live or
       in a host's offline render, where the message thread does not. */
    morphStep(*brain_, *core_, *keyboard_, lfos_);
    // The zoom made again from what the matrix wrote, and the frame's deposits, as the page draws after its matrix.
    pictureRun_->afterMatrix();
    if (pictureFrame) {
      // One canvas while painting: the hands' own pictures are the trace's (painting-design.md).
      pictureRun_->setLayered(keyboard_->layersOn() && !paintOn_);
      pictureRun_->draw(pictureSource_, kCanvas);  // held under Stop (5a): nothing faded or laid
      // And the readout's: the automatic lag locked to the held note while the note is the truth, else to what is heard.
      std::optional<double> played;
      if (keyboard_->settings().truth && !keyboard_->notes().empty()) {
        int low = keyboard_->notes().front().note;
        for (const auto& held : keyboard_->notes()) low = std::min(low, held.note);
        played = midiHz(low);
      }
      pictureRun_->readout(pictureSource_, played);
    }
    // And as the draw left it, for the routes: the page's routes read it after its frame's draw.
    matrix_->setLayerPictures(pictureRun_->layers().live());
    matrix_->regate();
    core_->setRoutes(matrix_->routes(nowMs_));
    stepStartMs_ = nowMs_;
    lastBlockMs_ = 1000.0 * kStepFrames / rate_;
    nowMs_ += lastBlockMs_;
  }

  // A piece of a step, `frames` long, `offset` frames into the host's block,
  // its events' samples counted from the block's top.
  void play(float* left, float* right, int frames, const Event* events, std::size_t eventCount, int offset) {
    // Each event at its own sample, not at the top of the block: the
    // generator is run up to it, told, and run on. The arpeggiator's first
    // step, which the page strikes on a timer once the chord has gathered,
    // is struck the same way at the sample its time falls on.
    int done = 0;
    const double blockMs = stepStartMs_ + 1000.0 * stepPos_ / rate_;  // this piece's first sample
    const auto wakesUntil = [&](int until) {
      /* Where in the piece a wake falls, in samples. The clock is milliseconds
         summed block by block, so a wake due on a sample (a note the split by
         notes holds back 10 ms, 480 samples at 48 kHz) comes out a hair either
         side of it; within a millionth of a sample it is on it, so it plays at
         that sample and on the same side of a step as a message there would. */
      const auto placed = [&](double wake) {
        const double x = (wake - blockMs) * rate_ / 1000, whole = std::round(x);
        return std::fabs(x - whole) < 1e-6 ? whole : x;
      };
      for (auto wake = keyboard_->arpWake(); wake && placed(*wake) < frames; wake = keyboard_->arpWake()) {
        const int at = std::clamp(static_cast<int>(std::ceil(placed(*wake))), done, frames);
        if (at > until) break;
        render(left, right, done, at);
        done = at;
        outAt_ = offset + std::min(at, frames - 1);  // a wake in the piece's last fraction of a sample rounds up past its end
        keyboard_->setNow(*wake);
        keyboard_->wakeArp();
      }
    };
    for (std::size_t e = 0; e < eventCount; ++e) {
      const Event& event = events[e];
      const int at = std::clamp(event.sample - offset, done, frames);
      wakesUntil(at);
      render(left, right, done, at);
      done = at;
      outAt_ = offset + at;
      keyboard_->setNow(blockMs + 1000.0 * at / rate_);
      /* The bytes, not anyone's reading of them: the keyboard is the page's
         `midiBytes` ported, so a note-on at velocity nought, a controller,
         the pedal and a panic all mean here what they mean on the page. A
         chord handed to the generator is copied into the list it keeps, and
         its voices take what retired ones left, so a note allocates nothing
         (G8) unless it makes a chord larger than any before it. */
      clockIn_->at(blockMs + 1000.0 * at / rate_ - event.earlyMs);  // a clock byte at its own time
      keyboard_->bytes(event.data, event.size);
    }
    wakesUntil(frames);
    render(left, right, done, frames);
    if (keyboard_->learned() != learnedSeen_) keepLearned();
  }

  /* A split point the keyboard learned from a note it was handed (15 Nov):
     in the plugin, a host's note, which reaches the instrument and never the
     face. Kept as the face's own hand on it, `splitAt`, so a project reopened
     splits there, and told to the face as a hand the host moved - its
     version counted and the id among the moved - so the face, which polls
     the state and moves only what the host moved, shows the point and lets
     Learn go. On the site the face hears every note first and sends the
     point before the note (hostSendSplit), which lets the keyboard's Learn
     go, so this never runs there. A hand allocates, and this is the audio
     thread's: once a press of Learn, which a player makes by hand. */
  void keepLearned() {
    learnedSeen_ = keyboard_->learned();
    remember(Hand::ofNumber("c:splitAt", 'c', "splitAt", static_cast<double>(keyboard_->splitPoint())));
    changed_ = true;
    hostVersion_++;
    if (std::find(hostMoved_.begin(), hostMoved_.end(), "splitAt") == hostMoved_.end()) hostMoved_.emplace_back("splitAt");
  }

  /* A host parameter's walk: from where its slider stands to the value put,
     over the steps of the block it came in. Moved by number, which
     allocates nothing (5v); kept as a hand once, at its end. A new value for
     one still walking walks on from where it has got to. */
  struct Ramp { const char* id = nullptr; double from = 0, to = 0; int steps = 0, done = 0; };
  void rampTo(const char* id, double to, int steps) {
    /* The level, the cutoff and the Output glide a sample at a time in the
       generator (its levelsStep and outputStep), so a host's move of one is
       put whole at the next step and the glide is all its smoothing. Walked
       across the block's steps as well, it was a walk at a block of 512 and
       none at 128, so what was heard depended on the host's buffer, which
       the steps exist to stop (second review, 1.3). The others still walk:
       a hand on them sets the block's value, with nothing per sample under
       it. */
    if (std::strcmp(id, "amp") == 0 || std::strcmp(id, "vcfCut") == 0 || std::strcmp(id, "output") == 0
        || std::strcmp(id, "stereoWidth") == 0) steps = 1;
    Ramp* r = nullptr;
    for (auto& x : ramps_) if (x.id && std::strcmp(x.id, id) == 0) { r = &x; break; }
    if (!r) for (auto& x : ramps_) if (!x.id) { r = &x; break; }
    if (!r) { moveToNumber(id, to); return; }  // more at once than there is room for: stepped, as before
    *r = Ramp { id, brain_->panel.range(id), to, steps, 0 };
  }
  void stepRamps() {
    for (auto& r : ramps_) {
      if (!r.id) continue;
      r.done++;
      if (r.done >= r.steps) { moveToNumber(r.id, r.to); r.id = nullptr; continue; }
      scope::moveSliderTo(r.id, r.from + (r.to - r.from) * r.done / r.steps, *brain_, *core_, *keyboard_, lfos_);
    }
  }

 public:

  /* Whether the state the page is shown has changed since it was last
     published - a hand, a load, a controller learned - and, once the owner
     has published it, that it has. Two calls rather than one so an owner
     that could not publish this time (the plugin, when the page is reading)
     is asked again next block. */
  bool changed() {
    return changed_;
  }
  void published() { changed_ = false; }
  // How many changes came from the host rather than the page: a load, a parameter moved.
  int hostVersion() const { return hostVersion_; }
  /* How many of them were loads, and which sliders the host has moved since
     the last load, joined by commas: so the page, its count moved and no new
     load, moves those knobs and restores nothing (hostPull on the page has
     why). */
  int hostLoads() const { return hostLoads_; }
  std::string hostMoved() const {
    std::string out;
    hostMovedInto(out);
    return out;
  }
  // The same into text its owner keeps, which allocates only past the room it has (A3).
  void hostMovedInto(std::string& out) const {
    out.clear();
    for (const auto& id : hostMoved_) { if (!out.empty()) out += ','; out += id; }
  }

  /* The setup code of everything that can have changed: the setup loaded,
     the hands on it since, the controllers learned. */
  std::string stateCode() const {
    const auto code = encodeSetup(stateSetup());
    return code ? *code : std::string();
  }
  /* The same before it is encoded, which is all of it the audio thread
     makes: the plugin's publish hands over its parts (A3) and whichever
     reader asks - the page, or the host's save - builds and encodes it (the
     outside review, 17 Nov - encoding on every block that changed
     anything was 48 us on a bank preset, and milliseconds once the hands had
     grown). */
  Json stateSetup() const {
    StateParts parts;
    copyParts(parts);
    return stateSetupOf(parts);
  }
  /* The state's parts as they stand, into `into`, which holds no tree (A3):
     the setup by pointer, each hand copied as a record - a pointer's count
     moved, no tree - and the values beside. Allocates nothing while
     `into.hands` has room for the hands, which its owner makes once. */
  void copyParts(StateParts& into) const {
    into.hands.clear();
    into.setup = setupShared_;
    for (const auto& h : hands_) into.hands.push_back(h);
    into.drawsInput = drawsInput_;
    into.bands = bands_;
    into.output = brain_ ? brain_->panel.range("output") : rangeSpec("output")->value;
    into.width = brain_ ? brain_->panel.range("stereoWidth") : rangeSpec("stereoWidth")->value;
  }
  /* The same for an owner that publishes it to another thread, under a lock
     that thread lets go of its own copies under too, so a count read here
     is the count. What `into` held from the last time is let go of: a tree
     something else still holds by a count's decrement, and one it was the
     last to hold moved to `into.retired`, with the trees no hand holds any
     more, for the reader to free. False, and nothing touched, where there
     is not the room for them: the reader has not come, and this waits. */
  bool publishParts(StateParts& into) {
    const auto last = [](const std::shared_ptr<const Json>& p) { return p && p.use_count() == 1; };
    std::size_t lasts = last(into.setup) ? 1 : 0;
    for (const auto& h : into.hands) if (last(h.shared)) lasts++;
    if (into.retired.size() + lasts + retired_.size() > into.retired.capacity()) return false;
    const auto letGo = [&](std::shared_ptr<const Json>& p) {
      if (last(p)) into.retired.push_back(std::move(p));
      else p.reset();
    };
    letGo(into.setup);
    for (auto& h : into.hands) letGo(h.shared);
    copyParts(into);
    for (auto& r : retired_) into.retired.push_back(std::move(r));
    retired_.clear();
    return true;
  }
  // The setup of the parts, as the state is saved and the page shown it: on the reader's thread.
  static Json stateSetupOf(const StateParts& parts) {
    Json setup = parts.setup && parts.setup->type == Json::Type::Object ? *parts.setup : Json::object();
    if (!parts.hands.empty()) {
      Json list = Json::array();
      for (const auto& h : parts.hands) list.a.push_back(h.json());
      setup.set("pluginHands", list);
    }
    if (parts.drawsInput) setup.set("pluginInput", Json::boolean(true));
    if (parts.bands) setup.set("pluginBands", Json::boolean(true));
    // The Output beside it, where it is not where it starts; the plugin's own save writes it always.
    if (parts.output != rangeSpec("output")->value) setup.set("pluginOutput", Json::number(parts.output));
    if (parts.width != rangeSpec("stereoWidth")->value) setup.set("pluginWidth", Json::number(parts.width));
    return setup;
  }
  /* The state as a project saves it since A3: a plain setup with every hand
     folded in (fold.h), and beside it what no setup carries - the source
     drawn, the Output and Width, the fade the face last sent, and which hand
     the face edits. On the reader's thread, never the audio thread's: it
     makes a whole setup. */
  Json foldedState() const {
    Json out = foldSetup(setup_, *brain_, *core_, *keyboard_, *matrix_, lfos_);
    if (drawsInput_) out.set("pluginInput", Json::boolean(true));
    if (bands_) out.set("pluginBands", Json::boolean(true));
    const double output = brain_->panel.range("output"), width = brain_->panel.range("stereoWidth");
    if (output != rangeSpec("output")->value) out.set("pluginOutput", Json::number(output));
    if (width != rangeSpec("stereoWidth")->value) out.set("pluginWidth", Json::number(width));
    // The fade is the last the face sent, whole (fadeFromPage reads every part of it), so that one is all of it.
    for (auto h = hands_.rbegin(); h != hands_.rend(); ++h)
      if (h->kind == 'f') { out.set("pluginFade", h->shared ? *h->shared : Json::null()); break; }
    if (keyboard_->edit() == 1) out.set("pluginEdit", Json::number(1));
    /* And which sections and modules the upper hand has its own of. A setup
       says so only by carrying B's fields, and restore links again every
       section whose two hands are equal (linksSettle), so a section unlinked
       and not yet moved - or linked with a routing that keeps its own depth
       there - came back the other way, and a knob turned after reopening
       moved one hand where it had moved both, or both where one. */
    Json own = Json::array();
    for (int sec = 0; sec < kHandSections; sec++)
      if (brain_->handOwn[static_cast<std::size_t>(sec)])
        own.a.push_back(Json::string(std::string_view(handSections()[static_cast<std::size_t>(sec)].name)));
    for (int k = 0; k < brain_->rackCount; k++) {
      const int slot = brain_->rackSlot[static_cast<std::size_t>(k)];
      if (slot >= kRackPlaces && brain_->extras[static_cast<std::size_t>(slot)].own)
        own.a.push_back(Json::string(std::string_view(rackInstText(brain_->rack[static_cast<std::size_t>(k)]))));
    }
    out.set("pluginOwn", own);
    /* And where the morph was last applied. A setup's fader is walked to on
       loading (restore forgets where it was applied, morphStep), which puts
       back every slider the ends name - right for a sound chosen, and wrong
       for a project whose sliders were moved after an end was stored: they
       went back to the end's values on reopening. */
    if (brain_->morphApplied) out.set("pluginMorphAt", Json::number(*brain_->morphApplied));
    return out;
  }
  /* The routings landed whole, as a sound loaded lands (Matrix::land): for
     the fold's round trip, whose replayed side otherwise fades in routings a
     fade hand came before, where the folded side, a sound loaded, lands
     them - the owner's rule (11 Nov) that the replay predates. */
  void landRoutings() { matrix_->land(); }
  /* The upper hand's own sections and modules as a folded state names them
     (foldedState): each exactly as named, the rest linked. Linking here
     copies nothing: a linked section's two hands are already one in the
     state it was folded from, and restore read B's as A's where the setup
     carried none. */
  void ownFrom(const Json& own) {
    if (own.type != Json::Type::Array) return;
    const auto named = [&](std::string_view name) {
      for (const auto& v : own.a) if (v.type == Json::Type::String && utf16To8(v.s) == name) return true;
      return false;
    };
    for (int sec = 0; sec < kHandSections; sec++)
      brain_->handOwn[static_cast<std::size_t>(sec)] = named(handSections()[static_cast<std::size_t>(sec)].name);
    for (int k = 0; k < brain_->rackCount; k++) {
      const int slot = brain_->rackSlot[static_cast<std::size_t>(k)];
      if (slot >= kRackPlaces)
        brain_->extras[static_cast<std::size_t>(slot)].own = named(rackInstText(brain_->rack[static_cast<std::size_t>(k)]));
    }
    handsChanged(*brain_, *core_, *keyboard_);
  }
  /* A saved state folded (A3): one with hands - or the sliders a state from
     before the menus listed - opened in an instrument of its own and read
     back as foldedState. One with none is its setup already, exactly, and is
     saved as it was handed, with the fields beside the setup moved to the
     end in foldedState's order: the live state of a project reopened and not
     touched lists them in another, and saving it as it stood made other
     bytes of the same sound, which a host comparing a project with what it
     saved takes for a change. Made on whatever thread asks - the plugin's
     message thread as it saves - and never touches an instrument that is
     playing. */
  static Json foldState(const Json& state, double rate) {
    if (state.type != Json::Type::Object) return state;
    if (!state.get("pluginHands") && !state.get("pluginSliders")) {
      Json out = Json::object();
      for (const auto& [key, value] : state.o) if (utf16To8(key).rfind("plugin", 0) != 0) out.set(key, value);
      for (const char* key : { "pluginInput", "pluginBands", "pluginOutput", "pluginWidth", "pluginFade", "pluginEdit", "pluginOwn",
                               "pluginMorphAt" })
        if (const Json* v = state.get(key)) out.set(key, *v);
      for (const auto& [key, value] : state.o) if (!out.get(key)) out.set(key, value);
      return out;
    }
    Instrument scratch;
    scratch.prepare(rate > 0 ? rate : 48000, 512, state);
    return scratch.foldedState();
  }
  // How many hands the state keeps, for a harness: what remember compacts.
  std::size_t handCount() const { return hands_.size(); }

  // Scan's reading (P7a), for a harness: the paths, the holds, the freeze.
  const ScanReader& scan() const { return *scan_; }

  /* The picture ring, oldest first, left and right interleaved, so the page
     reads it as a window of time. Written by the audio thread; read by the
     plugin's message thread, and the read can tear across a block boundary,
     which a picture redrawn sixty times a second survives and a measurement
     would not. */
  std::vector<float> pictureSnapshot() const {
    std::vector<float> out(kPictureFrames * 2);
    const std::size_t at = pictureAt_.load(std::memory_order_acquire);
    for (std::size_t k = 0; k < kPictureFrames; ++k) {
      const std::size_t from = ((at + k) % kPictureFrames) * kRingLanes;
      out[k * 2] = picture_[from];
      out[k * 2 + 1] = picture_[from + 1];
    }
    return out;
  }
  /* The picture as the plugin serves it to its page: the whole ring, oldest
     first, as many lanes as the picture has interleaved - two, four, or the
     band split's - so the page, which knows how many frames the ring is,
     reads the lane count off the length. Two lanes are pictureSnapshot's. */
  std::vector<float> pictureServed() const {
    const std::size_t lanes = static_cast<std::size_t>(std::clamp(lanesServed_.load(std::memory_order_relaxed), 1, kRingLanes));
    std::vector<float> out(kPictureFrames * lanes);
    const std::size_t at = pictureAt_.load(std::memory_order_acquire);
    for (std::size_t k = 0; k < kPictureFrames; ++k) {
      const std::size_t from = ((at + k) % kPictureFrames) * kRingLanes;
      for (std::size_t c = 0; c < lanes; ++c) out[k * lanes + c] = picture_[from + c];
    }
    return out;
  }
  // The last n frames of the picture into two lanes, oldest first.
  void latest(float* left, float* right, std::size_t n) const { latestLane(0, left, n); latestLane(1, right, n); }
  // The last n frames of one lane of the picture, oldest first.
  void latestLane(int lane, float* out, std::size_t n) const {
    const std::size_t at = pictureAt_.load(std::memory_order_relaxed), take = std::min(n, kPictureFrames);
    const std::size_t c = static_cast<std::size_t>(std::clamp(lane, 0, kRingLanes - 1));
    for (std::size_t k = 0; k < n - take; ++k) out[k] = 0.0f;
    for (std::size_t k = 0; k < take; ++k) out[n - take + k] = picture_[((at + kPictureFrames - take + k) % kPictureFrames) * kRingLanes + c];
  }
  // The generator, for what the page reads off it: its envelope, gate and budget.
  const Generator& generator() const { return *core_; }

  /* Painting (paint.h, web/docs/painting-design.md): on, the core paints
     from the voices and Scan and the Picture amount read the paint map in
     place of the trace; off, nothing of it runs and the instrument is the
     trace's to the bit. Since step 2 it follows the setup's `screenDraws`
     (the Trace / Paint switch) at the next picture frame. This sets that
     and, for the offline renders and the pieces, the painter's own settings
     - drying, the layout's - making it again, so call it after prepare and
     before playing, off the audio thread. */
  void setPainting(bool on, const PaintParams& params = {}) {
    paintParams_ = params;
    if (paintOn_) switchPaint(false);
    painter_ = std::make_unique<Painter>(params);
    setPaintPersistence(*brain_, params.fade);
    setDraws(*brain_, on ? "paint" : "trace");
    if (on) switchPaint(true);
  }
  /* The brush's base width (PaintParams::width, paint-width, 18 Nov): internal,
     for the owner to judge three widths by; nothing stores it. Keeps the
     painting, so it may be set while playing. */
  void setPaintWidth(double width) {
    if (!(std::isfinite(width) && width > 0)) return;
    paintParams_.width = width;
    painter_->setWidth(width);
  }
  const Painter* painter() const { return paintOn_ ? painter_.get() : nullptr; }
  Painter* painter() { return paintOn_ ? painter_.get() : nullptr; }
  bool painting() const { return paintOn_; }
  // Each layer's picture (P6), for the page's readings and a harness.
  const LayerPictures& layerPictures() const { return pictureRun_->layers(); }
  // The two oscillators, which move the picture's destinations on the page as well as the sound here.
  const std::vector<Lfo>& lfos() const { return lfos_; }
  /* The same, as they stood when the picture's newest frame was written, for
     a reader on another thread: each oscillator's phase, held value and value.
     The plugin's page moves the picture's destinations with these, as the
     site's page does with the ones the worklet posts, so an oscillator routed
     to both moves the picture and the sound in step. */
  std::array<double, 6> lfosServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, 6> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = lfosServed_[i].load(std::memory_order_relaxed);
    return out;
  }
  /* The generator's envelope as it stood at the picture's newest frame -
     its level, whether it is gated (one or nought), its stage (nought to
     four, as Envelope::Stage counts them) and its velocity - for the
     Envelope card's dot on the plugin's page (12 Nov), which until then was
     sent none of it and never moved. The site's page has the same four from
     brain_readings. Published with the oscillators, so as cheaply: four
     relaxed stores a block, nothing allocated and nothing waited on. */
  std::array<double, 4> envelopeServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, 4> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = envServed_[i].load(std::memory_order_relaxed);
    return out;
  }
  /* And the drawn envelopes' places (18 Nov, Generator::envelopePlace),
     served after everything else so no reading before them moves: the lower
     hand's amplifier's and filter's, the upper's, and the card's own. */
  std::array<double, 5> envelopePlaces() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, 5> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = envServed_[4 + i].load(std::memory_order_relaxed);
    return out;
  }
  /* And each hand's newest note's velocity (23 Nov, Generator::struck),
     nought before any, served last of all so nothing before it moves: the
     filter's sweep is drawn at it. */
  std::array<double, 2> envelopeStruck() const {
    pictureAt_.load(std::memory_order_acquire);
    return { envServed_[9].load(std::memory_order_relaxed), envServed_[10].load(std::memory_order_relaxed) };
  }
  /* And the first-made Rotary's rotors (8 Dec, rotary.h), served after the
     budget so nothing before them moves: the horn's and the drum's rates in
     hertz and their angles in radians, all -1 while the rack holds no Rotary,
     so the face draws the rotors and says what they are doing from the core's
     own, routings and inertia and all. */
  static constexpr std::size_t kRotorsServed = 4;
  std::array<double, kRotorsServed> rotorsServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, kRotorsServed> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = rotors_[i].load(std::memory_order_relaxed);
    return out;
  }
  /* And the voice budget (24 Nov, the owner's unison report), served after
     the velocities so nothing before it moves: the units it counts, each
     hand's copies asked and playing, the shaper's oversampling asked and
     given, and the held notes let go - Generator::budget, as the site's
     brain_readings has carried it since stage 5. The face says when the
     governor plays fewer copies than asked, which in the plugin it had no
     way to know. */
  static constexpr std::size_t kBudgetServed = 11;
  std::array<double, kBudgetServed> budgetServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, kBudgetServed> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = envServed_[11 + i].load(std::memory_order_relaxed);
    return out;
  }
  /* And each LFO's drawn levels this pass (19 Nov, lfo-drawn.md), after the
     envelopes' places so nothing before them moves: for each, the point
     whose line it is on (-1 while its shape is not drawn), then the level
     every point has this pass, so the editor draws a random point where it
     will land and the line the dot rides is the one the core plays. */
  static constexpr std::size_t kLfoLevels = 2 * (1 + kLfoMaxPoints);
  std::array<double, kLfoLevels> lfoLevels() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, kLfoLevels> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = lfoLevels_[i].load(std::memory_order_relaxed);
    return out;
  }

  /* The instrument's clock as it stood at the picture's newest frame (5a),
     for the face's clock and score panels, which read the page's own until
     5b: each oscillator's rate in hertz (locked or free, as the clock left
     it), the tempo in force (the host's in the plugin, a MIDI clock's, or
     the slider's), the slider's tempo kept beneath it, where it comes from
     (nought the slider, one a MIDI clock, two the host), whether the bar is
     running, where the bar is in beats, and the score: on, its column (the
     playhead, -1 before its first step) and its steps. Then the limiter's
     reduction as the node reports it and what the meter is handed. Published
     with the oscillators, as cheaply. */
  static constexpr std::size_t kClockServed = 12;
  std::array<double, kClockServed> clockServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, kClockServed> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = clockServed_[i].load(std::memory_order_relaxed);
    return out;
  }
  /* What the face shows of the instrument's picture (5b), as it stood at the
     picture's newest frame, so the face reads the instrument's and steps no
     picture of its own: the picture meter's verdict (nought listening, one
     settled, two cycling, three wandering, four running away), its change a
     frame and as the eye sees it; the photocell's slewed value and its
     reading under the reticle; the shared picture stage's Glow, Motion,
     Memory and hold; the picture's six sources (round, cover, change,
     novelty, signed, bored); the offsets the matrix wrote on the screen's own
     destinations (the turn, the lag, the trace filter's cutoff and
     resonance, the zoom, the trigger point, each lane's full scale), which
     the face draws with in place of a matrix of its own; and how many
     figures the screen lays out. Published with the oscillators, as
     cheaply. The site's page has the same from brain_readings, the plugin's
     after the clock in lfos.bin.

     Then (5b's second half) the rest the face used to work out for itself:
     the full scale of lanes three to six; the morph fader's offset; the
     arpeggio's notes sounding (or -1); the hearing's pitch, brightness,
     width, flux, four bands, onset count and whether it rests; where the
     fade drawing's dot is on each layer (Matrix::dot: stage, share, level);
     and the outline of each layer's voices and of both, low and high, which
     the harmony line names; and how many windows the hearing has heard. */
  static constexpr std::size_t kFaceServed = 54;
  std::array<double, kFaceServed> faceServed() const {
    pictureAt_.load(std::memory_order_acquire);
    std::array<double, kFaceServed> out {};
    for (std::size_t i = 0; i < out.size(); ++i) out[i] = faceServed_[i].load(std::memory_order_relaxed);
    return out;
  }
  /* The picture's grid as it stood at its newest frame (5b's second half):
     what the face's photocell lands on, the score and the loop overlay draw
     over and every test of the grid reads, in place of a grid the page
     faded and deposited for itself. The site's page reads the phosphor's
     own cells (brain_grid), the plugin's this copy (grid.bin), kept so the
     editor's thread reads a whole frame, never one half laid. */
  static constexpr std::size_t kGridServed = static_cast<std::size_t>(kPhosphorN) * kPhosphorN;
  /* Into out, kGridServed floats; false if a frame was being written throughout.

     The three copies served this way (the grid, the paint map, the fade) are
     seqlocks: an odd count while the audio thread writes. Each side has a
     fence where the count alone is not enough (10 Dec, for the plugin on an
     M4, whose ARM64 reorders what x86 does not): the writer's release fence
     after the first count keeps the values it writes from being seen before
     the count went odd, and the reader's acquire fence before its second
     look keeps the values it copied from being read after it. Without them
     a reader could pass both looks with a copy half of one frame and half
     the next - an acquire on the second load orders only what comes after
     it, and an acq_rel increment only what came before. */
  bool gridServed(float* out) const {
    for (int tries = 0; tries < 4; ++tries) {
      const unsigned before = gridSeq_.load(std::memory_order_acquire);
      if (before & 1u) continue;
      for (std::size_t i = 0; i < kGridServed; ++i) out[i] = gridServed_[i].load(std::memory_order_relaxed);
      std::atomic_thread_fence(std::memory_order_acquire);  // the copy before the second look (seqlockServed says why)
      if (gridSeq_.load(std::memory_order_relaxed) == before) return true;
    }
    return false;
  }
  /* The painting's strokes for the face (painting, step 2): every stamp the
     painter lays, twenty floats each - where, which way, its width and
     pressure, when, how far it went, its eight bristle groups' loads, and
     its brush, hand, ink and note, and its kind with its two numbers (PaintStamp) - into a ring of the last
     kPaintServed, counted from the first. The face asks for those after the
     count it last had, and paints the look from them on the graphics card;
     the site's page through brain_paint, the plugin's through paint/N.bin. A
     face that falls more than the ring behind takes what is left. */
  static constexpr std::size_t kPaintServed = 4096, kStampFloats = 23;
  std::uint64_t paintCount() const { return paintCount_.load(std::memory_order_acquire); }
  /* The stamps from `since` (or the oldest still kept) to now into `out`,
     room for `room` stamps of kStampFloats; how many, and where they began. */
  std::size_t paintServed(std::uint64_t since, float* out, std::size_t room, std::uint64_t& from) const {
    const std::uint64_t now = paintCount_.load(std::memory_order_acquire);
    from = std::max(since, now > kPaintServed ? now - kPaintServed : 0);
    if (from > now) from = now;
    const std::size_t n = static_cast<std::size_t>(std::min<std::uint64_t>(now - from, room));
    for (std::size_t k = 0; k < n; k++) {
      const std::size_t at = static_cast<std::size_t>((from + k) % kPaintServed) * kStampFloats;
      for (std::size_t f = 0; f < kStampFloats; f++) out[k * kStampFloats + f] = paintRing_[at + f].load(std::memory_order_relaxed);
    }
    /* Overwritten while it was copied: what is left whole is from the oldest
       the writer has not reached - counted by its claim, which it makes
       before it writes (publishPaint), read after the copy. */
    std::atomic_thread_fence(std::memory_order_acquire);
    const std::uint64_t after = paintWriting_.load(std::memory_order_relaxed);
    if (after > from + kPaintServed) {
      const std::uint64_t lost = after - kPaintServed - from;
      if (lost >= n) return 0;
      for (std::size_t k = 0; k + lost < n; k++)
        for (std::size_t f = 0; f < kStampFloats; f++) out[k * kStampFloats + f] = out[(k + lost) * kStampFloats + f];
      from += lost;
      return n - static_cast<std::size_t>(lost);
    }
    return n;
  }
  /* And the map, for a face with no graphics card to paint on, which draws
     it plain: thickness then wetness, 128 by 128 each, as it stood a few
     frames ago (written every third), a whole one or false. */
  static constexpr std::size_t kPaintMapServed = 2 * PaintMap::kCells;
  bool paintMapServed(float* out) const {
    for (int tries = 0; tries < 4; ++tries) {
      const unsigned before = paintMapSeq_.load(std::memory_order_acquire);
      if (before & 1u) continue;
      for (std::size_t i = 0; i < kPaintMapServed; ++i) out[i] = paintMap_[i].load(std::memory_order_relaxed);
      std::atomic_thread_fence(std::memory_order_acquire);
      if (paintMapSeq_.load(std::memory_order_relaxed) == before) return true;
    }
    return false;
  }

  /* The fade's gains as the face reads them (5b): one line a routing,
     ghosts among them, in the matrix's order - its key, each layer's gain,
     its depth and the upper hand's (or nothing), and 1 if it is in the setup
     - tab-separated, empty while the fade is off. Kept the same way. */
  static constexpr std::size_t kFadeText = 4096;
  std::size_t fadeServed(char* out, std::size_t room) const {
    for (int tries = 0; tries < 4; ++tries) {
      const unsigned before = fadeSeq_.load(std::memory_order_acquire);
      if (before & 1u) continue;
      const std::size_t n = std::min(room, fadeLength_.load(std::memory_order_relaxed));
      for (std::size_t i = 0; i < n; ++i) out[i] = fadeServed_[i].load(std::memory_order_relaxed);
      std::atomic_thread_fence(std::memory_order_acquire);
      if (fadeSeq_.load(std::memory_order_relaxed) == before) return n;
    }
    return 0;
  }
  // How many lanes the picture has: two, or four for a figure a layer or the band split.
  int pictureLanes() const { return lanesServed_.load(std::memory_order_relaxed); }
  // How late the oversampled stages put the sound, as the setup stands (Generator::stageDelay).
  int stageDelay() const { return core_ ? core_->stageDelay() : 0; }

  /* How long the sound goes on after the last note, for a host that stops
     processing a silent track (the plugin's getTailLengthSeconds): the
     longer release of the two hands, then the delay's repeats until they are
     60 dB down, then the reverb's decay to the same, since the reverb is the
     end of the chain and rings on what the delay sends it. At most a minute.

     The delay is counted always, at the longer of the two hands' times and
     feedbacks where B has its own (the outside review, 17 Nov): the Picture's
     Motion pushes its level in from a Mix of nought (kStageBundles), and the
     Picture amount can leave nought at any moment - the expression pedal,
     the wheel or pressure given to it - with nothing in the setup changing
     to say so; and a rack switch only sets a Mix to nought. Counted only on
     its Mix, as it was, a host cut the Picture's echoes off. A routing on the
     delay's time can lengthen it, so with one the longest time the knob
     has is taken. The reverb is counted by its size (plane.h's law, 0.3 s
     to 9 s), the larger of the two hands', where either Mix is up or a
     routing reaches its level, and at the size a routing on it can push to.
     The cost: a still sine with neither on reports three seconds of tail it
     will never use, which a host spends processing silence. Since the free
     rack's R1 over the rack's list: a delay or a reverb the rack does not
     hold adds nothing, and a routing counts by its instance's destination. */
  double tailSeconds() const {
    const Tone& a = core_->tone();
    const LayerBSettings& b = core_->toneB();
    bool timeRouted = false, reverbRouted = false, sizeRouted = false;
    const auto look = [&](const std::vector<Routing>& list) {
      for (const auto& r : list) {
        const RackDest d = rackDestOf(r.destId);
        if (d.id.place == kRackDelay && d.param == 1) timeRouted = true;
        if (d.id.place == kRackReverb && d.param == 0) reverbRouted = true;
        if (d.id.place == kRackReverb && d.param == 1) sizeRouted = true;
      }
    };
    look(matrix_->routings());
    look(matrix_->stage());
    const bool bOwnDelay = (b.own & (1 << kRackDelay)) != 0, bOwnReverb = (b.own & (1 << kRackReverb)) != 0;
    const Rack& rack = core_->rack();
    double tail = std::fmax(a.env.releaseMs, b.env.releaseMs) / 1000;
    const auto repeats = [](double feedback) {
      const double fb = std::fmax(0.0, std::fmin(0.9, feedback));
      return fb > 0 ? std::log(0.001) / std::log(fb) : 1;
    };
    double delayMs = a.delayMs, feedback = a.delayFeedback;
    if (bOwnDelay) { delayMs = std::fmax(delayMs, b.delayMs); feedback = std::fmax(feedback, b.delayFeedback); }
    if (timeRouted) delayMs = std::fmax(delayMs, 2000.0);
    if (rack.has(kRackDelay)) tail += delayMs / 1000 * (repeats(feedback) + 1);
    if (rack.has(kRackReverb) && (a.reverbMix > 0 || (bOwnReverb && b.reverbMix > 0) || reverbRouted)) {
      double size = bOwnReverb ? std::fmax(a.reverbSize, b.reverbSize) : a.reverbSize;
      if (sizeRouted) size += 0.5;
      size = std::fmax(0.0, std::fmin(1.0, size));
      const double pre = (bOwnReverb ? std::fmax(a.reverbPreMs, b.reverbPreMs) : a.reverbPreMs) / 1000;
      tail += pre + Rack::reverbT60(size);
    }
    /* The further delays and reverbs (R4) ring after the first-made's, each
       by the same reckoning on its own tone, added since they are chained;
       the upper hand's tone counted where that module is the hand's own. */
    for (int k = 0; k < rack.count(); k++) {
      const int slot = rack.at(k), kind = rack.kindOf(slot);
      if (slot < kRackPlaces || (kind != kRackDelay && kind != kRackReverb)) continue;
      const PlaneTimeTone& ea = core_->extraTone(slot, 0);
      const bool own = (b.own & (1 << slot)) != 0;
      const PlaneTimeTone& eb = own ? core_->extraTone(slot, 1) : ea;
      if (kind == kRackDelay) {
        const double ms = timeRouted ? std::fmax(2000.0, std::fmax(ea.delayMs, eb.delayMs)) : std::fmax(ea.delayMs, eb.delayMs);
        tail += ms / 1000 * (repeats(std::fmax(ea.delayFeedback, eb.delayFeedback)) + 1);
      } else if (ea.reverbMix > 0 || eb.reverbMix > 0 || reverbRouted) {
        double size = std::fmax(ea.reverbSize, eb.reverbSize) + (sizeRouted ? 0.5 : 0);
        size = std::fmax(0.0, std::fmin(1.0, size));
        tail += std::fmax(ea.reverbPreMs, eb.reverbPreMs) / 1000 + Rack::reverbT60(size);
      }
    }
    return std::fmin(60.0, tail);
  }

  // What the owners and their tests read.
  const Tone& tone() const { return core_->tone(); }
  const LayerSettings& toneB() const { return core_->toneB(); }
  Keyboard& keyboard() { return *keyboard_; }
  const Keyboard& keyboard() const { return *keyboard_; }
  Matrix& matrix() { return *matrix_; }
  /* Off means off, for a render only (Matrix::setStageGate says what it
     does): no setup field and nothing on the face sets it. A module is off
     as its switch leaves it - the page's fxOn read backwards: the delay and
     the phaser at a Mix of nought, the Plane with every one of its shaping
     controls at rest and the screen unturned (and the upper hand's own turn
     at nought, while it has a plane of its own). What that costs: a Mix
     turned to nought by hand, a host knob or a routing's base is "off" too,
     since the switch keeps no state of its own to tell them apart. The upper
     hand's module is its own only where its link says (its place's bit of
     `own`), else the lower's. The destination is the Picture's push as the
     matrix resolved it, the first-made instance of its type (R1). */
  void setOffMeansOff(bool on) {
    if (!on) { matrix_->setStageGate(nullptr); return; }
    matrix_->setStageGate([this](const std::string& dest) {
      const Tone& a = core_->tone();
      const LayerBSettings& b = core_->toneB();
      const auto shapeAtRest = [](const PlaneShapeTone& t) {
        return t.planeMirror == 0 && t.planeLimit == 0 && t.planeTwist == 0 && t.planeSnap == 0
            && t.planeScaleX == 1 && t.planeScaleY == 1 && t.planeShear == 0;
      };
      const bool unturned = brain_->view.capture.rotate == 0;
      bool offA = false, offB = false;
      const RackDest d = rackDestOf(dest);
      const auto own = [&](int place) { return (b.own & (1 << place)) != 0; };
      if (d.id.place == kRackDelay && d.param == 0) {
        offA = !(a.delayMix > 0);
        offB = own(kRackDelay) ? !(b.delayMix > 0) : offA;
      } else if (d.id.place == kRackPhaser && d.param == 0) {
        offA = !(a.phaserMix > 0);
        offB = own(kRackPhaser) ? !(b.phaserMix > 0) : offA;
      } else if (d.id.place == kRackPlane && d.param == 1) {
        offA = shapeAtRest(a) && unturned;
        offB = own(kRackPlane) ? shapeAtRest(b) && b.planeTurn == 0 && unturned : offA;
      } else {
        return 0;  // the fold and the phase are no rack module's: the Picture pushes them as ever
      }
      return (offA ? 1 : 0) | (offB ? 2 : 0);
    });
  }
  const Hearing& hearing() const { return hearing_->hearing(); }
  const Clock& clock() const { return brain_->clock; }
  const ScoreState& score() const { return brain_->score; }
  const PictureRun& picture() const { return *pictureRun_; }
  // The routes the generator was last given, and the figures the screen lays out, for a harness.
  const std::vector<Route>& routes() const { return matrix_->lastRoutes(); }
  std::size_t figures() const { return brain_->view.screen.figures.size(); }
  const Brain::ViewState& view() const { return brain_->view; }
  bool drawsInput() const { return drawsInput_; }
  // How many lanes the input is drawn as: the band split's four, or none.
  int lanes() const { return bands_ ? kBandCount : 0; }
  bool bands() const { return bands_; }
  double bandGain(int lane) const { return bandGain_[static_cast<std::size_t>(lane)]; }
  double lfoRate(int i) const { return lfos_[static_cast<std::size_t>(i)].rate; }
  double slider(const char* id) const { return brain_->panel.range(id); }
  // A menu's value on the panel, as a slider's: a harness's way to what the face shows.
  const std::string& menu(const char* id) const { return brain_->panel.select(id); }
  // And a text box's (the rack's, R3).
  const std::string& text(const char* id) const { return brain_->panel.text(id); }
  /* Which layer the panel's voice controls write: the plugin's host
     parameters on those controls read back when it changes, since the same
     slider then shows the other layer's value. */
  int panelLayer() const { return brain_->panelLayer; }
  /* The screen's two Persistences (painting, step 2): the trace's, as its
     menu holds it, and the painting's, a half-life in seconds - kept apart,
     the one knob showing whichever the screen draws. And what it draws. */
  double tracePersistence() const { return brain_->view.screen.persistence; }
  double paintPersistence() const { return brain_->paintPersistence; }
  bool drawsPaint() const { return brain_->draws == "paint"; }
  /* A hand on a slider that is not remembered, and an end of the morph
     stored: the plugin's shell test's way in. */
  void moveSlider(const std::string& id, double value) {
    scope::moveSlider(id, jsToString(Json::number(value)), *brain_, *core_, *keyboard_, lfos_);
  }
  void storeMorph(bool endB) { morphStore(*brain_, endB); }

 private:
  // A slider moved, by the host's parameter or the page, and remembered as
  // moved since the setup was loaded.
  /* A host parameter's move: the slider moved by the number, with no text
     made, which is the same value the text would have left (5v). Then kept
     as a hand, which still allocates - the state's bookkeeping, on this
     thread with the state's publishing (PLAN.md, 5v). */
  void moveToNumber(const std::string& id, double value) {
    scope::moveSliderTo(id, value, *brain_, *core_, *keyboard_, lfos_);
    keepSlider(id, true);
  }
  void moveTo(const std::string& idIn, const std::u16string& text, bool fromHost) {
    moveToRead(idIn, sliderTextNumber(text), fromHost);
  }
  // The same with the text already read as the slider reads it (A3): the page's command, read on the owner's thread.
  void moveToRead(const std::string& idIn, double value, bool fromHost) {
    // The first-made of a type under the brain's name for it (R4), which its panel value is kept under.
    const std::string id = rackCanonical(*brain_, idIn).value_or(idIn);
    scope::moveSliderNumber(id, value, *brain_, *core_, *keyboard_, lfos_);
    keepSlider(id, fromHost);
  }
  /* An end of the morph stored from the panel as it stands, the fader put at
     it, and both ends written into the setup the state is made from - B
     against A, as a code has it, so storing A again rewrites B's
     differences. The fader is kept as a hand on its slider, which replaces
     any earlier one and tells the host's Morph parameter where it is now. */
  void keepMorph(bool endB) {
    morphStore(*brain_, endB);
    if (setup_.type != Json::Type::Object) setup_ = Json::object();
    const Brain& b = *brain_;
    const auto refB = [&b](const std::string& id) {
      if (b.morphA) for (const auto& [mid, v] : *b.morphA) if (mid == id) return v;
      return morphHome(id);
    };
    /* And each end's envelope shapes, after its sliders (18 Nov), as the page's encodeMorphEnd writes them;
       the rack's sliders as their instances' fields (R2), as the page's snapshot writes them. */
    const auto fields = [](const std::string& text) { return renameMorphIds(toU16(text), rackMorphField); };
    setup_.set("morphA", Json::string(fields(encodeMorphShapes(encodeMorphEnd(b.morphA, morphHome), b.morphShapesA,
                                                               Brain::MorphShapes {}))));
    setup_.set("morphB", Json::string(fields(encodeMorphShapes(encodeMorphEnd(b.morphB, refB), b.morphShapesB,
                                                               b.morphShapesA))));
    setup_.set("morphPos", Json::number(endB ? 100 : 0));
    // Applied where it now stands: the setup restored and the hands after it replayed must not walk it again.
    if (brain_->morphApplied) setup_.set("pluginMorphAt", Json::number(*brain_->morphApplied));
    setupShared();
    keepSlider("morphPos", false);
  }
  void keepSlider(const std::string& id, bool fromHost) {
    /* Kept under the module's own id (R4): a host's knob names a type's
       first-made as "dl1-mix" whatever its number, which a project reopened
       must find under the number it has (restore.h's rackRealId). The panel
       and the host's parameters go on reading it under the brain's name. */
    const std::string real = rackRealId(*brain_, id);
    /* The Output is not a hand on the setup (G7): the state carries it as
       `pluginOutput`, beside the setup, so a load - which clears the hands -
       never takes it back to unity. Its host parameter and the page still
       follow it as any other slider's. The Width (12 Nov) is kept the same
       way, as `pluginWidth`. */
    if (id == "output" || id == "stereoWidth") {
      changed_ = true;
      if (fromHost) {
        hostVersion_++;
        if (std::find(hostMoved_.begin(), hostMoved_.end(), id) == hostMoved_.end()) hostMoved_.push_back(id);
      } else if (hooks.sliderMoved) {
        hooks.sliderMoved(id, brain_->panel.range(id));
      }
      return;
    }
    /* Each hand a fixed record (A3), its number kept as a number and written
       as the browser writes it only when the state is read: nothing here
       allocates, so a host automating a knob costs the audio thread no
       allocation. The Persistence knob while Paint is shown (step 2) is the
       painting's own value, kept as that value - a hand of its own, so the
       trace's Persistence moved later, on the same knob, does not take its
       place among the hands, and a state reopened has both. */
    char key[Hand::kText + 3];
    if (id == "scanMemory" && brain_->draws == "paint") {
      remember(Hand::ofNumber("c:paintPersistence", 'c', "paintPersistence", brain_->paintPersistence));
    } else if (id == "pl1-amount") {
      /* The Plane amount (1 Dec) is kept as the control it moved, the type's
         own on the face - Spin's Mix, Custom's Twist, Crush's grid - so a
         state reopened has the value where the face has it, and a type chosen
         later is not handed an amount meant for another. */
      const Brain::PlaneShape& p = planeTarget(*brain_, *keyboard_);
      const std::string control = planeAmountControl(p);
      if (control == "pl1-snap") {
        std::snprintf(key, sizeof key, "c:%s", control.c_str());
        remember(Hand::ofText(key, 'c', control, brain_->panel.select(control)));
      } else {
        std::snprintf(key, sizeof key, "s:%s", control.c_str());
        remember(Hand::ofNumber(key, 's', control, brain_->panel.range(control)));
      }
    } else {
      std::snprintf(key, sizeof key, "s:%s", real.c_str());
      remember(Hand::ofNumber(key, 's', real, brain_->panel.range(id)));
    }
    changed_ = true;
    if (fromHost) {
      hostVersion_++;
      if (std::find(hostMoved_.begin(), hostMoved_.end(), id) == hostMoved_.end()) hostMoved_.push_back(id);
      return;
    }
    // Moved on the page: a host parameter on that slider follows it.
    if (hooks.sliderMoved) hooks.sliderMoved(id, brain_->panel.range(id));
  }

  // The page's other hands: done here, and remembered if they did anything.
  void change(const std::string& id, const Json& value, std::shared_ptr<const Json> kept = nullptr) {
    const std::u16string text = value.type == Json::Type::String ? value.s : u"";
    const bool checked = value.type == Json::Type::Bool && value.b;
    if (id == "srcBands") { drawBands(text == u"1"); return; }
    if (id == "laneMix") { mixFrom(utf16To8(text)); return; }
    /* Whether there is a keyboard to wait for, which the site's page knows
       (a MIDI port or the screen's keys) and the plugin never says, being
       always one. Not a hand on the setup: it is where the instrument is
       playing, not what it plays. The gate follows at the next block. */
    if (id == "keyboardPresent") { keyboard_->setPresent(text != u"0"); return; }
    /* Learn armed or let go on the face (15 Nov), so the keyboard learns the
       split from whatever note comes next, a host's included. Not a hand: a
       project reopened is not waiting for a key, and the point learned is
       kept as one (keepLearned). */
    if (id == "splitLearn") { keyboard_->learnSplit(text == u"1"); return; }
    /* How long a stage switched in or out crossfades (the generator's
       `switchMs`), in milliseconds: parity's handle on the switch as it
       was, at nought, which is the null for its check that the wheel on the
       Picture amount no longer clicks. Nothing on the page sends it. */
    if (id == "switchMs") { core_->set("switchMs", jsNumber(utf16To8(text))); return; }
    /* And how many samples a held route's change is walked over (the
       generator's `heldRamp`): at nought, the step at a block's top as it
       was, the null for notetest.py's check that a note no longer clicks
       where a route on its FM depth catches up with it. */
    if (id == "heldRamp") { core_->set("heldRamp", jsNumber(utf16To8(text))); return; }
    if (id == "drawn") { drawnFrom(text); return; }
    /* The limiter switched off, "0", or on again: a harness's handle (5a),
       the null for the check that the plugin's output never passes full
       scale. Nothing on the page sends it. */
    if (id == "limiter") { limiterOn_ = text != u"0"; return; }
    /* The site's Stop and Run (5a, the page's setRunning): stopped, the
       picture the instrument reads is held - nothing captured, faded or
       struck into it - while the notes go on sounding, so Scan plays a held
       picture and the timbre stands until Run. The score lets go of its
       notes, and the hearing holds its readings, as the page's do. Not a
       hand on the setup: where the scope is, not what it plays. The plugin
       has no Stop and never sends it. */
    if (id == "scopeRunning") {
      const bool was = running_;
      running_ = text != u"0";
      pictureRun_->hold(!running_);
      /* Stopping the scope stops everything it sent (K4, the page's
         setRunning until stage 5): at the next step the score's notes end,
         as scoreTick finds the scope stopped, and then every note the MIDI
         out still has sounding and All Notes Off, in that order, as the
         page's own score and MIDI out did. Until 14 Nov the page sent its
         All Notes Off before the instrument's note-offs and the instrument
         sent none of its own. Sent here, at once, since 15 Nov: the panic
         ends every note the MIDI out has sounding, the score's among them,
         before its All Notes Off, so the order is the same as when it waited
         for the step, and the score's own note-offs at the step find nothing
         left sounding and send nothing. It waited until the site's module
         stopped emptying its list of what was sent at each block's top,
         which lost anything sent between blocks; at the top of the next
         block now, as anything a handler sends is. */
      if (was && !running_) midiOut_->panic();
      return;
    }
    /* A hand muted (23 Nov): "0" to "3", the lower hand's bit and the
       upper's. Not kept, so neither the state nor a project nor undo carries
       it, and a host reopening a project hears both hands. */
    if (id == "handMute") {
      const int bits = static_cast<int>(jsStringToNumber(text));
      core_->setMuted((bits & 1) != 0, (bits & 2) != 0);
      return;
    }
    // The rack's modules changed (R4): folded into the setup, not kept as a hand (rackEditFrom says why).
    if (id == "rackEdit") { rackEditFrom(text); return; }
    if (!controlChange(id, text, checked, *brain_, *core_, *keyboard_, lfos_)) return;
    /* The rack's text box (R3) is kept as the rack it made, not as it was
       sent: a text the rack refused, or one naming a Plane lower, plays the
       order the box now says, and a project reopened has to replay that.
       Anything else is kept as it came - a switch as true or false, the rest
       as its text - and by the command's own pointer where it came with one
       (A3), so a menu or a switch from the page makes nothing here. A value
       that was neither is kept as the empty text it was read as. */
    char key[Hand::kText + 3];
    std::snprintf(key, sizeof key, "c:%s", id.c_str());
    if (id == "rack") remember(Hand::ofShared(key, 'c', id, std::make_shared<const Json>(Json::string(std::string_view(brain_->panel.text("rack"))))));
    else if (value.type != Json::Type::Bool && value.type != Json::Type::String) remember(Hand::ofText(key, 'c', id, ""));
    else remember(Hand::ofShared(key, 'c', id, kept ? std::move(kept) : std::make_shared<const Json>(value)));
    changed_ = true;
  }

  /* The rack's modules changed by a hand (R4): Add, Delete, Duplicate, one
     text (restore.h's rackEditRead). Kept in the setup the state is made
     from, as a drawing is, rather than as a hand: a hand replayed on a later
     setup would add or copy again, and a copy has to carry what its original
     held when it was made, which the hands after it may since have moved.
     So the setup's rack becomes the rack now; a module gone takes its fields
     and every hand on its controls with it; a copy's fields are written from
     what it holds (rackModuleFields); and the hand on the order's box goes,
     since the setup's rack now says the order too. */
  void rackEditFrom(const std::u16string& text) {
    const RackEditText edit = rackEditRead(text);
    if (warmsItself) warmRack(rate_, edit.entries);  // this instrument's own
    const std::vector<RackId> before = rackList(*brain_);
    if (!rackEdit(*brain_, *core_, *keyboard_, *matrix_, text)) return;
    const std::vector<RackId> after = rackList(*brain_);
    if (setup_.type != Json::Type::Object) setup_ = Json::object();
    /* The links a folded state named are the rack's as it was: from here the
       setup's own fields say them, as they did before the fold - a copy's
       upper hand its own where it carries B's fields - and a link a hand
       pressed since is that hand's. */
    setup_.erase("pluginOwn");
    const auto held = [&](const RackId& r) {
      for (const auto& a : after) if (a.place == r.place && a.number == r.number) return true;
      return false;
    };
    for (const auto& r : before) {
      if (held(r)) continue;
      const std::u16string fields = rackIdText(r.place, r.number) + u".";
      for (auto it = setup_.o.begin(); it != setup_.o.end();) it = it->first.rfind(fields, 0) == 0 ? setup_.o.erase(it) : std::next(it);
      const std::string controls = utf16To8(rackIdText(r.place, r.number)) + "-";
      forget([&](const Hand& h) { return h.key.view().size() > 2 && h.key.view().substr(2, controls.size()) == controls; });
    }
    for (const auto& [to, from] : edit.copies) {
      (void)from;
      if (!held(to)) continue;
      for (auto& [key, value] : rackModuleFields(*brain_, to).o) setup_.set(key, value);
      if (rackModuleOwn(*brain_, to)) setup_.set("bPlane", Json::boolean(true));
    }
    setup_.set("rack", Json::string(rackShown(*brain_)));
    setupShared();
    forget([](const Hand& h) { return h.key.view() == "c:rack"; });
    changed_ = true;
  }

  /* What is drawn by hand - the cycles - as the setup's own fields in one
     JSON object: "cycle", "cycles", either. A drawing is neither a slider
     moved nor a preset loaded, so it reached the instrument by neither: on
     the site and in the plugin, a cycle drawn on the panel was never heard.
     Kept in the setup the state is made from, rather than as a hand, so a
     project reopened draws it again by the same restore that a preset does.
     A figure drawn on the screen ("figDrawn") came this way too until G2
     took the figures; one sent now is not kept. */
  void drawnFrom(const std::u16string& text) {
    const auto part = jsonParse(text);
    if (!part || part->type != Json::Type::Object) return;
    if (setup_.type != Json::Type::Object) setup_ = Json::object();
    for (const char* key : { "cycle", "cycles" })
      if (const Json* v = part->get(key)) setup_.set(key, *v);
    if (part->get("cycle") || part->get("cycles"))
      restoreCycles(setup_.get("cycle"), setup_.get("cycles"), *brain_, *core_);
    setupShared();
    changed_ = true;
  }

  void press(const std::string& id) {
    if (id == "srcTone" || id == "srcMic") { if (bands_) { bands_ = false; drawLanes(0); } drawFrom(id == "srcMic"); return; }
    /* The bar's Start and Stop (5b), the page's transportStart and
       transportStop: the one, now, and the synced oscillators restarted; or
       the bar standing where it is and the score letting go. Not kept, as
       the page keeps none of it in a setup: the transport is playing, not
       the patch. In a host whose transport plays, the host's next block
       says again whether the bar runs. */
    if (id == "transportPlay") {
      Clock& c = brain_->clock;
      if (c.running) c.stop(c.now());
      else c.start(c.now());
      return;
    }
    /* A tap that made a tempo (5b): the page works the tempo out from its
       taps' gaps and sends it as the tempo slider, then this, the rest of
       the page's clockTap - the locked oscillators back to the top, and the
       tap the one while the bar runs. Not kept, as a press of Start is not. */
    if (id == "tempoTap") {
      Clock& c = brain_->clock;
      c.restart();
      if (c.running) c.anchor(c.now());
      return;
    }
    /* The morph's two ends stored (after stage 5): until 14 Nov they lived in
       the face alone, which walked them and sent each slider as a hand, so
       in the plugin a host automating the fader with the editor shut moved
       nothing, and a project reopened had no ends. Stored here, they are the
       setup's own fields, as a preset's ends are, rather than a hand: a
       press replayed after the hands would capture the sliders as they
       ended, not as they were when it was pressed. */
    if (id == "morphStoreA" || id == "morphStoreB") { keepMorph(id == "morphStoreB"); return; }
    if (!controlClick(id, *brain_, *core_, *keyboard_, matrix_.get())) return;
    // The Clear button wipes the next frame and leaves nothing to keep.
    if (id == "clearButton") return;
    /* The buttons come in sets of which one is on: pressing one undoes the
       last of its set. The photocell's is a switch, each press undoing the
       one before, so every press is kept - two taken out would be the
       photocell left as it was, and one taken out the other way round. */
    static const std::pair<const char*, const char*> sets[] {
      { "tune", "tune" }, { "planeOS", "planeOS" }, { "midiEdit", "midiEdit" }, { "midi", "midiMode" }, { "disp", "disp" },
      { "edge", "edge" }, { "mode", "trigMode" }, { "lag", "lagAuto" }, { "see", "see" }, { "measure", "measure" },
      { "lay", "lay" }, { "trigSource", "trigSource" },
    };
    // Written into a fixed buffer (A3): a press makes nothing.
    char key[Hand::kText + 3];
    std::snprintf(key, sizeof key, "k:photoButton#%d", ++presses_);
    for (const auto& [prefix, name] : sets) if (id.rfind(prefix, 0) == 0) { std::snprintf(key, sizeof key, "k:%s", name); break; }
    /* The hands (G6): which hand the face edits, and each section's link.
       Every press is kept, and none is made redundant by a later one, since
       a hand on a control after it went to the hand it chose (remember). */
    if (id.rfind("editHand", 0) == 0 || id.rfind("link", 0) == 0) std::snprintf(key, sizeof key, "k:hand#%d", presses_);
    remember(Hand::ofPress(key, id));
    changed_ = true;
  }

  /* The page's routings after an edit: every routing, and since G5b, after a
     bar, the sources Routings has silenced (hostRoutingsText), whose
     routings are kept and not heard. The hand keeps the text whole, so a
     project saved while a source is silent has its routings back when it
     opens. A text with no bar is one from before, every routing heard. */
  void route(const std::u16string& units, std::shared_ptr<const Json> kept = nullptr) {
    const std::string text = utf16To8(units);
    // Since G6, after a second bar, the upper hand's own depths, as `modB` has them.
    /* A text whose destinations are today's face's names, which every face
       sends until the page's own batch of the free rack, and every project
       saved before it keeps among its hands: its module destinations renamed
       to the instances' as setup.h's version-17 pass renames a code's. One
       meaning either way - gen.echo has named nothing else - so this reads
       no name two ways. The silenced sources between the bars are sources. */
    const std::string renamed = utf16To8(renameRoutingDests(utf8To16(text), rackDestFaceRenamed));
    const std::size_t bar = renamed.find('|');
    const std::size_t bar2 = bar == std::string::npos ? bar : renamed.find('|', bar + 1);
    std::vector<Routing> list = Matrix::decode(std::string_view(renamed).substr(0, bar));
    if (bar2 != std::string::npos) {
      const std::string b = utf16To8(renameRoutingDests(utf8To16(renamed.substr(bar2 + 1)), rackDestFaceRenamed));
      Matrix::applyB(list, b);
    }
    matrix_->keep(list,
                  bar == std::string::npos ? std::vector<std::string>()
                                           : Matrix::silentIds(std::string_view(renamed).substr(bar + 1, bar2 == std::string::npos ? std::string::npos : bar2 - bar - 1)),
                  false);
    remember(Hand::ofShared("r", 'r', "", kept ? std::move(kept) : std::make_shared<const Json>(Json::string(units))));
    changed_ = true;
  }

  void fadeTo(const Json& value, std::shared_ptr<const Json> kept = nullptr) {
    fadeFromPage(*matrix_, value);
    remember(Hand::ofShared("f", 'f', "", kept ? std::move(kept) : std::make_shared<const Json>(value)));
    changed_ = true;
  }

  /* Which source is drawn: the input, or the generator. Not a hand on the
     setup - a setup has never said which source is playing, and a preset
     lands on whatever is - so a load leaves it where it is, and the state
     carries it beside the setup, as `pluginInput`, for a project reopened. */
  void drawFrom(bool input) {
    if (input == drawsInput_) return;
    drawsInput_ = input;
    // What it hears is its own sound only while that is the generator's: a loop then, and not otherwise.
    hearing_->hears(!input);
    keyboard_->setLayable(!bands_ && !drawsInput_);
    changed_ = true;
  }

  /* The page's view of a layout (syncLayers, buildLaneRows, fitChannels,
     sourceFigures, layerTurnsItself), for the grid the instrument draws
     itself: four lanes and a figure each, or two and the one pair the menus
     chose; and layer B's figure left to its own turn while it has a plane
     of its own and is drawn as a figure of its own. Until this the grid was
     given neither, so it walked layer A's pair alone, and the photocell and
     the picture's sources in the plugin never saw layer B (or, until G2,
     the second generator). Worked out every block, and written only when
     it changes: the lanes' vector can grow, which allocates, once, the
     first time two figures are drawn - and the capture makes its two
     lanes more then (G8), a hand on the face rather than a steady block. */
  void layOutPicture(Layout lay) {
    const int lanes = lay == Layout::Each ? 4 : 2;
    Brain::ViewState& w = brain_->view;
    // The lanes' settings too: a setup restores two lanes' worth of them.
    if (w.lanes != lanes || w.capture.channels.size() != static_cast<std::size_t>(lanes)) {
      w.lanes = lanes;
      brain_->panel.setLanes(lanes);
      w.capture.channels.resize(static_cast<std::size_t>(lanes));
      fitView(*brain_);
    }
    const bool each = lay == Layout::Each;
    if (each != !w.screen.figures.empty()) {
      w.screen.figures.clear();
      if (each) w.screen.figures = { { 0, 1 }, { 2, 3 } };
    }
    w.screen.ownTurn = keyboard_->layersOn() && brain_->planeB.own && lay != Layout::Against;
  }

  /* The lanes the input is drawn as: the band split's four, or none - the
     generator, or the input whole. A rack of the page's files, with the
     generator and the live input as lanes of it, was the other way to have
     lanes until P5 cut it. */
  void drawLanes(int lanes) {
    /* A rack replaced the input rather than sitting over it, and the band
       split still does: leaving it is the input whole (drawBands). */
    if (lanes > 0) drawsInput_ = false;
    // The view's lanes, as the page's fitChannels has them: the trigger's lane and the pair held to them.
    brain_->view.lanes = lanes > 0 ? lanes : 2;
    brain_->panel.setLanes(lanes > 0 ? lanes : 2);
    auto& channels = brain_->view.capture.channels;
    channels.resize(static_cast<std::size_t>(std::max(2, lanes)));
    fitView(*brain_);
    pictureSource_.channels = lanes > 0 ? lanes : 2;
    lanesServed_.store(pictureSource_.channels, std::memory_order_relaxed);
    pictureSource_.lanes = lanes > 0;
    // Two layers are two figures, and an input has no layers: a split is kept, not applied (layersOn).
    keyboard_->setLayable(lanes == 0 && !drawsInput_);
    changed_ = true;
  }
  /* The band split: the input, split by the page's four crossovers into a
     set of four lanes, each one signal - the two channels filtered apart
     and halved together, as the page's analysers take a stereo band - and
     what is heard the bands' two channels summed, each band at the gain the
     page's mixer gives it, so a band soloed is the part you are looking at.
     Kept in the state, as the input is: a host's input split is how that
     project is played. Off, it is the input whole again. */
  void drawBands(bool on) {
    if (on == bands_) return;
    if (on) {
      bands_ = true;
      drawLanes(kBandCount);
      bandGain_.fill(1.0);
      for (auto& band : bandMemory_) for (auto& channel : band) for (auto& stage : channel) stage = BiquadMemory {};
    } else {
      bands_ = false;
      drawLanes(0);
      drawFrom(true);
    }
    changed_ = true;
  }
  /* The page's mixer, "g0,g1,...": each lane's gain, mute and solo already in
     it, taken as sent - nothing the page's mixer makes is below nought, and
     a gain that was would only turn its band over. Not a hand: the mixer is
     the page's. */
  void mixFrom(const std::string& text) {
    std::size_t at = 0;
    for (std::size_t lane = 0; lane < bandGain_.size() && at <= text.size(); ++lane) {
      const std::size_t end = std::min(text.find(',', at), text.size());
      const double gain = jsStringToNumber(toU16(text.substr(at, end - at)));
      if (std::isfinite(gain)) bandGain_[lane] = gain;
      at = end + 1;
    }
  }
  /* One band's filters for a rate: the page's Butterworth crossovers as its
     BiquadFilterNodes make them (biquadNodeCoefficients), not as the page's
     own JavaScript biquad would, since the page's band split is the nodes. */
  void bandFilters() {
    for (int b = 0; b < kBandCount; ++b) {
      const auto& edge = kBandEdges[static_cast<std::size_t>(b)];
      bandHp_[static_cast<std::size_t>(b)] = edge[0] > 0 ? biquadNodeCoefficients("highpass", edge[0], kButterworthQDb, rate_) : Biquad {};
      bandLp_[static_cast<std::size_t>(b)] = edge[1] > 0 ? biquadNodeCoefficients("lowpass", edge[1], kButterworthQDb, rate_) : Biquad {};
    }
  }
  /* One sample of one band of one channel: the highpass and then the lowpass,
     each as the browser's BiquadFilterNode runs it - coefficients and memory
     in doubles, every output rounded to a float sample before it is
     remembered or passed on - with a stage the band has not got passing its
     input straight through. */
  float bandStep(int band, int channel, float x) {
    auto& memory = bandMemory_[static_cast<std::size_t>(band)][static_cast<std::size_t>(channel)];
    const auto& edge = kBandEdges[static_cast<std::size_t>(band)];
    if (edge[0] > 0) x = memory[0].step(bandHp_[static_cast<std::size_t>(band)], x);
    if (edge[1] > 0) x = memory[1].step(bandLp_[static_cast<std::size_t>(band)], x);
    return x;
  }
  // Whether what it hears is its own sound: the generator's, and not an input's, whole or split.
  bool hearsItself() const { return !bands_ && !drawsInput_; }

  // A hand put back from a saved state, as the page sends it.
  void replay(const Json& hand) {
    if (hand.type != Json::Type::Array || hand.a.size() < 2 || hand.a[0].type != Json::Type::String
        || hand.a[1].type != Json::Type::String) return;
    const std::u16string kind = hand.a[0].s;
    // A state saved before R2 named the rack's controls as the static modules' (rackControlRenamed).
    const std::string id(rackControlRenamed(utf16To8(hand.a[1].s)));
    const Json* value = hand.a.size() > 2 ? &hand.a[2] : nullptr;
    const std::u16string text = value && value->type == Json::Type::String ? value->s : u"";
    /* A hand on a further module the rack does not hold reaches nothing and
       is dropped (R4): "dl2-mix" from a project whose second delay was
       deleted. "dl1-..." is the first-made's, whatever its number. */
    if (rackControlOf(id) && id.compare(2, 2, "1-") != 0) {
      int place = -1;
      for (int k = 0; k < kRackPlaces; k++) if (id.compare(0, 2, kRackCodes[k]) == 0) place = k;
      const int number = std::atoi(id.c_str() + 2);
      if (place < 0 || rackIndex(*brain_, place, number) < 0) return;
    }
    if (kind == u"s" && rangeSpec(id)) moveTo(id, text, false);
    else if (kind == u"c" && value) change(id, *value);
    else if (kind == u"k") press(id);
    else if (kind == u"r") route(text);
    else if (kind == u"f") fadeTo(value ? *value : Json::null());
  }

  // A hand remembered, in place of an earlier one it makes redundant.
  void remember(Hand hand) {
    /* Presses that choose which hand the face edits, and the photocell's
       switch, are never made redundant by the search below, so a player
       flicking between the hands grew the list without end: 2,000 flicks
       were 48 KB of state code, built and encoded on the audio thread on
       every block that changed anything (the outside review, 17 Nov). Each
       press of Editing only says which hand the hands after it go to - the
       keyboard's edit, set by nothing else (Keyboard::setEdit) - so one
       straight after another leaves the earlier saying nothing, and one that
       chooses the hand already chosen says nothing itself: the hand chosen
       before any is A, or the editHandB a load keeps first. Two presses of
       the photocell in a row leave it as it was, and go together. A link's
       press is not compacted: linking copies one hand into the other, so
       two presses are not none. */
    const auto pressed = [](const Hand& h) { return h.kind == 'k' && h.value == Hand::None ? h.id.view() : std::string_view(); };
    const auto editChoice = [&](const Hand& h) {
      const auto id = pressed(h);
      return id == "editHandA" ? 0 : id == "editHandB" ? 1 : -1;
    };
    if (const int chosen = editChoice(hand); chosen >= 0) {
      if (!hands_.empty() && editChoice(hands_.back()) >= 0) dropHand(hands_.size() - 1);
      int before = 0;
      for (std::size_t i = hands_.size(); i-- > 0;) if (const int c = editChoice(hands_[i]); c >= 0) { before = c; break; }
      // A press holds no value (Hand::None), so returning here lets go of nothing.
      if (chosen == before) return;
    } else if (pressed(hand) == "photoButton" && !hands_.empty() && pressed(hands_.back()) == "photoButton") {
      hands_.back().shared.reset();  // a press: nothing held, so nothing freed
      hands_.pop_back();
      return;
    }
    /* A hand on a control the list already has makes the earlier one
       redundant: what the control says now is the later. Not when a hand
       between them is on a control whose handler reads this one, or this
       one's reads it - an LFO's rate moved while it is synced is its free
       rate - since the earlier one's effect would then be put back in a
       different place. (The kind menu, the keyboard's drive and play, which
       were for the kind chosen at the time, and the figure and its path went
       with the drawings in G2.) */
    // Fixed lists of fixed names (A3): the search makes nothing.
    static constexpr std::array<std::array<std::string_view, 3>, 7> reads { {
      { "c:lfoSync0", "s:lfoRate0", "" }, { "c:lfoSync1", "s:lfoRate1", "" }, { "c:delaySync", "s:delayMs", "" },
      { "c:arpMode", "c:arpRate", "c:arpOctaves" },
      // The view's: the pair's two menus keep it off one lane twice, mid and side and the lag turn each other off,
      // and a display of X-Y reads the persistence.
      { "c:xyX", "c:xyY", "" }, { "c:midSide", "c:lagOn", "" }, { "k:disp", "c:persistence", "" },
    } };
    const auto related = [&](std::string_view a, std::string_view b) {
      if (a == b) return false;
      for (const auto& set : reads) {
        if (std::find(set.begin(), set.end(), a) != set.end() && std::find(set.begin(), set.end(), b) != set.end()) return true;
      }
      return false;
    };
    const std::string_view key = hand.key.view();
    for (std::size_t i = hands_.size(); i-- > 0;) {
      if (related(hands_[i].key.view(), key)) break;
      /* Nor across a press that chose a hand or a link (G6): a slider moved
         before it was another hand's, or both hands', and the one after it
         does not say what that one did. */
      if (hands_[i].key.view().substr(0, 7) == "k:hand#") break;
      if (hands_[i].key.view() == key) { dropHand(i); break; }
    }
    /* Room is made for kHandRoom hands when the instrument is made; past
       that the list grows, which allocates, once each time it doubles. */
    hands_.push_back(std::move(hand));
  }
  // A hand taken out of the list, what it held handed to whoever reads the state to let go of (retire).
  void dropHand(std::size_t i) {
    retire(std::move(hands_[i].shared));
    hands_.erase(hands_.begin() + static_cast<std::ptrdiff_t>(i));
  }
  template <typename Drop> void forget(Drop drop) {
    for (std::size_t i = hands_.size(); i-- > 0;) if (drop(hands_[i])) dropHand(i);
  }
  /* A value no hand holds any more, kept until the state's reader takes it
     (stateParts), so the last owner of a tree is never the audio thread: a
     tree freed there waits on the allocator's lock as one made there does.
     Past the room made for them, let go here - a burst of edits from the
     page between two reads, which a hand does at its own pace. */
  void retire(std::shared_ptr<const Json> value) {
    if (!value) return;
    if (retired_.size() < retired_.capacity()) retired_.push_back(std::move(value));
  }

  /* Scan's frame (P7a), the page's scanStep: after the picture's step, so
     the hold is this frame's, and from the grid the last frame's draw left -
     each layer's own while the layers draw a picture each, the one screen
     otherwise. A layer at no depth forgets its path; one at any depth sends
     its hold when it has moved by more than the page's 0.005, and a new
     table unless the setup is still landing or the path reads darkness.
     Here, unlike the page, the frame is a sixtieth of a second of audio, so
     what a tick plays does not depend on a screen (scan.h). */
  /* Painting's frame (paint.h): each sounding voice's brush moved and laid,
     the map dried and faded, and the reads the stage takes measured. */
  void paintFrame() {
    painter_->setFade(brain_->paintPersistence);
    /* The player's controllers on the brush (step 3): the pedal, the wheel,
       pressure and the bend, read in Paint whatever Expression's menus give
       the wheel and pressure to, so in Paint they do both. Mono's and Dyad's
       pitch is the generator's own, the bend in it already; the painter is
       told the bend in every mode all the same, for its pull on the paint,
       and moves only Poly's voices by it. */
    PaintControls hands;
    hands.pedal = keyboard_->sustain();
    hands.wheel = keyboard_->wheel();
    hands.pressure = keyboard_->pressureNow();
    hands.bend = std::exp2(core_->bendNow() / 12);
    painter_->setControls(hands);
    std::size_t n = 0;
    if (core_->polyVoices()) {
      std::vector<Voice>* pools[2] = { &core_->voicesOf(0), &core_->voicesOf(1) };
      n = Painter::notesOf(pools, paintNotes_.data(), paintNotes_.size(), 0, painter_->controls().bend);
    } else {
      /* Mono's line or Dyad's pair (step 2): a brush for the lower note and,
         while the pair is apart, one for the upper, each a stroke like any
         note's; a note struck again is a new brush (lineId_), which the
         painter joins to the line's stroke when it is struck alone soon
         enough (PaintParams::chain), so a melody is one stroke. */
      const double hz = core_->pitch(), level = core_->lineLevel(), ratio = core_->lineRatio();
      const auto noteOf = [](double f) { return f > 0 ? static_cast<int>(std::lround(69 + 12 * std::log2(f / 440))) : 0; };
      if (hz > 0 && level > 0) {
        paintNotes_[n++] = { 0, -1 - 2 * lineId_, noteOf(hz), hz, std::clamp(level, 0.0, 1.0), core_->gated() };
        if (ratio != 1) paintNotes_[n++] = { 0, -2 - 2 * lineId_, noteOf(hz * ratio), hz * ratio, std::clamp(level, 0.0, 1.0), core_->gated() };
      }
    }
    painter_->frame(paintNotes_.data(), n, nowMs_, pictureRun_->elapsed());
    publishPaint();
  }

  // The frame's stamps into the face's ring, and every third frame the map (paintServed, paintMapServed).
  void publishPaint() {
    std::uint64_t count = paintCount_.load(std::memory_order_relaxed);
    /* The stamps about to be written claimed first (10 Dec): a reader that
       copies a slot this overwrites sees the claim after its copy (its fence
       and this one), and drops what it took. Until then the count moved only
       after the slots were written, so a copy of the oldest stamps made
       while they were overwritten was taken whole. */
    paintWriting_.store(count + painter_->stamps().size(), std::memory_order_relaxed);
    std::atomic_thread_fence(std::memory_order_release);
    for (const PaintStamp& st : painter_->stamps()) {
      const std::size_t at = static_cast<std::size_t>(count % kPaintServed) * kStampFloats;
      const float row[kStampFloats] = { st.x, st.y, st.dx, st.dy, st.w, st.p, st.t, st.per,
                                        st.load[0], st.load[1], st.load[2], st.load[3], st.load[4], st.load[5], st.load[6], st.load[7],
                                        static_cast<float>(st.serial), static_cast<float>(st.hand), static_cast<float>(st.ink), static_cast<float>(st.note),
                                        static_cast<float>(st.kind), st.a, st.b };
      for (std::size_t f = 0; f < kStampFloats; f++) paintRing_[at + f].store(row[f], std::memory_order_relaxed);
      count++;
    }
    paintCount_.store(count, std::memory_order_release);
    if (++paintFrames_ % 3 != 0) return;
    const PaintMap& m = painter_->map();
    paintMapSeq_.fetch_add(1, std::memory_order_relaxed);
    std::atomic_thread_fence(std::memory_order_release);  // gridServed says why
    for (std::size_t i = 0; i < PaintMap::kCells; ++i) {
      paintMap_[i].store(m.thick[i], std::memory_order_relaxed);
      paintMap_[PaintMap::kCells + i].store(m.wet[i], std::memory_order_relaxed);
    }
    paintMapSeq_.fetch_add(1, std::memory_order_release);
  }

  /* Trace to Paint or back (step 2). On: the stage reads the paint, and no
     voice plays a trace table until its brush has read. Off: the voices let
     go of their own tables, so the layer's are played again from the next
     frame's Scan, and the stage reads the trace. Nothing made or freed. */
  void switchPaint(bool on) {
    paintOn_ = on;
    pictureRun_->paintWith(on ? &painter_->reads() : nullptr);
    core_->setPainting(on);
    core_->setScanTable(nullptr, 0); core_->setScanTable(nullptr, 1);
    if (!on) {
      for (int layer = 0; layer < 2; layer++)
        for (auto& v : core_->voicesOf(layer)) { v.painted = false; v.paintTable = v.paintPrev = v.paintNext = nullptr; }
    }
    paintHeld_ = { { 1, 1 } };
    painter_->forgetStrings();
  }
  /* And Scan's, while painting: each voice reads the ring at its own pitch
     into its own table, at its layer's depth; each layer's hold sent as the
     trace's Scan sends it, from the one stage (one canvas). */
  void paintScanFrame() {
    std::vector<Voice>* pools[2] = { &core_->voicesOf(0), &core_->voicesOf(1) };
    const std::array<double, 2> depth { { core_->tone().scan, keyboard_->layersOn() ? core_->toneB().scan : 0.0 } };
    const double hold = pictureRun_->stage().hold();
    for (int layer = 0; layer < 2; layer++) {
      if (!(depth[static_cast<std::size_t>(layer)] > 0)) continue;
      double& held = paintHeld_[static_cast<std::size_t>(layer)];
      if (std::fabs(hold - held) > 0.005 || (hold == 1 && held != 1)) { held = hold; core_->set("scanHold", hold, layer); }
    }
    const bool frozen = nowMs_ < scan_->frozenUntil;
    // Each hand's Scan String (4 Dec), a string a voice in Poly and one for the line.
    const std::array<double, 2> string { { brain_->pictureHands[0].string / 100, brain_->pictureHands[1].string / 100 } };
    const double dt = pictureRun_->elapsed() / 1000;
    if (frozen) painter_->forgetStrings();
    if (core_->polyVoices()) painter_->readRings(pools, depth, brain_->scanSoft, frozen, string, dt);
    else if (depth[0] > 0 && !frozen && core_->pitch() > 0) {
      // Mono's and Dyad's one table: the lower note's ring (Painter::readLine).
      if (CycleTables* t = painter_->readLine(0, -1 - 2 * lineId_, core_->pitch(), brain_->scanSoft, core_->scanTable(0),
                                              core_->scanPrev(0), core_->scanNext(0), { nullptr, string[0], dt, 0 }))
        core_->setScanTable(t, 0);
    }
  }

  void scanFrame() {
    scan_->frame(*core_, brain_->view.screen.display == "spect", keyboard_->layersOn() ? 2 : 1, scanIn(),
                 pictureRun_->elapsed(), brain_->scanSoft, nowMs_);
  }

  /* What Scan is handed, a frame's reading and a strike alike: each layer's
     depth and what it reads (P7b), and the two pictures - each layer's own
     grid and hold while the layers draw a picture each, the one screen and
     the shared stage's hold otherwise. */
  ScanInput<float> scanIn() const {
    const PictureRun& run = *pictureRun_;
    const LayerPictures& layers = run.layers();
    ScanInput<float> in = scanInput<float>(layers.live(), { core_->tone().scan, core_->toneB().scan }, brain_->scanReads,
                            run.stage().hold(), { layers.stage(0).hold(), layers.stage(1).hold() },
                            run.phosphor().grid().data(), { layers.layerGrid(0).grid().data(), layers.layerGrid(1).grid().data() },
                            run.phosphor().grid().size());
    // Each hand's Scan String (4 Dec): the Picture's, per hand as its Strike is.
    for (std::size_t l = 0; l < 2; l++) in.string[l] = brain_->pictureHands[l].string / 100;
    return in;
  }

  /* Notes strike the screen (P7b), the page's scanStrike: the keyboard's
     note-on hands the note, its velocity as a fraction and its layers, and
     the light is laid at once into the grids the next frame fades and reads
     - each layer's own picture while they draw one each, and the shown
     screen - through the last frame's graticule, as the page lays it
     through `plot`. Notes the arpeggiator and the score play do not strike,
     as on the page: they reach the generator without passing noteOn. */
  void scanStrike(int note, double velocity, int layers) {
    if (!pictureRun_ || !scan_ || !running_) return;  // stopped, the picture is held (5a)
    /* Painting: the strike is the brush's impact - its dip and its press -
       at the velocity times the hand's Strike, as the trace's light is. */
    if (paintOn_ && !core_->polyVoices()) lineId_++;  // Mono's or Dyad's next note: a brush of its own
    if (paintOn_) {
      const int hand = (layers & 2) && !(layers & 1) ? 1 : 0;
      painter_->strike(note, velocity * (hand == 1 ? brain_->scanStrikeB : brain_->scanStrike), layers, nowMs_);
    }
    PictureRun& run = *pictureRun_;
    const Plot plot = run.plot();
    // Each hand at its own Strike (G6).
    scan_->strike(note, velocity, layers, brain_->scanStrike, brain_->view.screen.display == "spect", scanIn(), plot,
                  [&](int picture, double x0, double y0, double x1, double y1, double level) {
                    Phosphor* grid = picture < 0 ? &run.phosphor() : run.layers().grid(static_cast<std::size_t>(picture));
                    if (grid) grid->segment(plot, x0, y0, x1, y1, level);
                  }, brain_->scanStrikeB);
  }

  /* Render [from, to) of the block into the output and the picture ring.
     Drawing the input, the input goes through the plane - the page's
     effects worklet, `effect` - and what comes out is both the picture and
     what is heard, as the page's analysers and its monitor chain both hang
     off the insert's output; with no input given, silence goes through, so
     the oscillators the effect steps go on stepping. Drawing the generator,
     the input is the generator's, for its live-input modes, as one channel:
     the two summed and halved, which is how the page's worklet takes a
     stereo input on its one-channel input. */
  /* The picture's newest frame made known, with the oscillators as they
     stand at it: the oscillators first, so a reader that sees the frame sees
     them too. Each value is whole; the six together may be a block apart,
     which on the page is a frame's worth of nothing. */
  void publish(std::size_t ring) {
    for (std::size_t i = 0; i < 2 && i < lfos_.size(); ++i) {
      lfosServed_[i * 3].store(lfos_[i].phase, std::memory_order_relaxed);
      lfosServed_[i * 3 + 1].store(lfos_[i].held, std::memory_order_relaxed);
      lfosServed_[i * 3 + 2].store(lfos_[i].value, std::memory_order_relaxed);
    }
    envServed_[0].store(core_->envelope(), std::memory_order_relaxed);
    envServed_[1].store(core_->gated() ? 1.0 : 0.0, std::memory_order_relaxed);
    envServed_[2].store(static_cast<double>(core_->envelopeStage()), std::memory_order_relaxed);
    envServed_[3].store(core_->envelopeVelocity(), std::memory_order_relaxed);
    // And where the drawn envelopes are on their shapes (18 Nov): each hand's amplifier's and filter's, then the card's own.
    envServed_[4].store(core_->envelopePlace(0, 0), std::memory_order_relaxed);
    envServed_[5].store(core_->envelopePlace(1, 0), std::memory_order_relaxed);
    envServed_[6].store(core_->envelopePlace(0, 1), std::memory_order_relaxed);
    envServed_[7].store(core_->envelopePlace(1, 1), std::memory_order_relaxed);
    envServed_[8].store(core_->envelopePlace(2), std::memory_order_relaxed);
    // And each hand's newest note's velocity as its filter's envelope took it (23 Nov), for the sweep's drawing.
    envServed_[9].store(core_->struck(0), std::memory_order_relaxed);
    envServed_[10].store(core_->struck(1), std::memory_order_relaxed);
    // And the voice budget (24 Nov), for the face's word on a unison played thinner than asked.
    {
      const Budget& b = core_->budget();
      const double budget[kBudgetServed] = { b.units, static_cast<double>(b.asked[0]), static_cast<double>(b.unison[0]),
                                             static_cast<double>(b.asked[1]), static_cast<double>(b.unison[1]),
                                             static_cast<double>(b.askedFactor), static_cast<double>(b.factor),
                                             static_cast<double>(b.silenced),
                                             // Each note (30 Nov): asked, and stepped down to the base rate.
                                             b.eachAsked ? 1.0 : 0.0, b.eachLate ? 1.0 : 0.0,
                                             // Orbit's bank stepped down to four (1 Dec), last, so nothing before it moves.
                                             b.orbitThin ? 1.0 : 0.0 };
      for (std::size_t i = 0; i < kBudgetServed; ++i) envServed_[11 + i].store(budget[i], std::memory_order_relaxed);
    }
    {
      const RotaryState* ro = core_->rack().rotaryA();
      const double rotors[kRotorsServed] = { ro ? ro->hornHz : -1, ro ? ro->drumHz : -1, ro ? ro->hornAngle : -1, ro ? ro->drumAngle : -1 };
      for (std::size_t i = 0; i < kRotorsServed; ++i) rotors_[i].store(rotors[i], std::memory_order_relaxed);
    }
    for (std::size_t i = 0; i < 2 && i < lfos_.size(); ++i) {
      const Lfo& l = lfos_[i];
      const std::size_t at = i * (1 + kLfoMaxPoints);
      lfoLevels_[at].store(l.drawn ? static_cast<double>(l.segI) : -1.0, std::memory_order_relaxed);
      for (std::size_t k = 0; k < static_cast<std::size_t>(kLfoMaxPoints); ++k)
        lfoLevels_[at + 1 + k].store(l.lv[k], std::memory_order_relaxed);
    }
    const Clock& c = brain_->clock;
    const double clock[kClockServed] = {
      lfos_.size() > 0 ? lfos_[0].rate : 0, lfos_.size() > 1 ? lfos_[1].rate : 0, c.bpm, c.set,
      c.from == Clock::From::Midi ? 1.0 : c.from == Clock::From::Host ? 2.0 : 0.0, c.running ? 1.0 : 0.0, c.beat(nowMs_),
      brain_->score.on ? 1.0 : 0.0, static_cast<double>(brain_->score.col), brain_->score.steps,
      static_cast<double>(limiter_.reduction()), limiting(),
    };
    for (std::size_t i = 0; i < kClockServed; ++i) clockServed_[i].store(clock[i], std::memory_order_relaxed);
    if (pictureRun_) {
      const PictureRun& run = *pictureRun_;
      const PictureSources& pics = run.pictures();
      const PictureMeter& meter = pics.meter();
      const std::string verdict = meter.verdict();  // a literal's length, inside the string's own room: nothing allocated
      const PictureStage& st = run.stage();
      const PictureValues& pv = pics.values();
      const View& v = brain_->view.capture;
      const auto fs = [&v](std::size_t i) { return v.channels.size() > i ? v.channels[i].fsMod : 0.0; };
      const Hearing& h = hearing_->hearing();
      const Keyboard::ArpState& arp = keyboard_->arp();
      const Matrix::Dot dotA = matrix_->dot(0), dotB = matrix_->dot(1);
      // outlineOf: the lowest of the voices drawn across, the highest drawn up.
      const auto outline = [this](int which, double& low, double& high) {
        low = 0; high = 0;
        for (int l = 0; l < 2; l++) {
          if (which != 2 && which != l) continue;
          for (const auto& v : keyboard_->chord()[static_cast<std::size_t>(l)]) {
            if ((v.role == "x" || v.role == "xonly") && (low == 0 || v.freq < low)) low = v.freq;
            if ((v.role == "y" || v.role == "yonly") && v.freq > high) high = v.freq;
          }
        }
      };
      double lines[6];
      outline(0, lines[0], lines[1]); outline(1, lines[2], lines[3]); outline(2, lines[4], lines[5]);
      const double face[kFaceServed] = {
        verdict == "settled" ? 1.0 : verdict == "cycling" ? 2.0 : verdict == "wandering" ? 3.0 : verdict == "running away" ? 4.0 : 0.0,
        meter.change(), meter.seenRate(),
        pics.photo(), pics.photoRaw(),
        st.glow(), st.motion(), st.memory(), st.hold(),
        pv.round, pv.cover, pv.change, pv.novelty, pv.signed_, pv.bored,
        v.rotateMod, v.lagMod, v.cutoffMod, v.resMod, brain_->view.zoomMod, v.positionMod, fs(0), fs(1),
        static_cast<double>(brain_->view.screen.figures.size()),
        fs(2), fs(3), fs(4), fs(5),
        brain_->morphMod,
        arp.current.size() > 0 ? static_cast<double>(arp.current[0].note) : -1.0,
        arp.current.size() > 1 ? static_cast<double>(arp.current[1].note) : -1.0,
        h.pitch, h.bright, h.width, h.flux, h.bands[0], h.bands[1], h.bands[2], h.bands[3],
        static_cast<double>(h.onset.count), h.idle ? 1.0 : 0.0,
        static_cast<double>(dotA.stage), dotA.t, dotA.level, static_cast<double>(dotB.stage), dotB.t, dotB.level,
        lines[0], lines[1], lines[2], lines[3], lines[4], lines[5],
        static_cast<double>(h.runs),
      };
      for (std::size_t i = 0; i < kFaceServed; ++i) faceServed_[i].store(face[i], std::memory_order_relaxed);
      const auto& cells = run.phosphor().grid();
      gridSeq_.fetch_add(1, std::memory_order_relaxed);
      std::atomic_thread_fence(std::memory_order_release);  // gridServed says why
      for (std::size_t i = 0; i < kGridServed; ++i) gridServed_[i].store(cells[i], std::memory_order_relaxed);
      gridSeq_.fetch_add(1, std::memory_order_release);
    }
    {
      /* Into a buffer of the block's own: no allocation on the audio thread.
         The numbers through writeDouble rather than %.17g, which a host's
         comma-decimal locale would write as 0,5 for the page to misread. */
      char text[kFadeText];
      std::size_t n = 0;
      bool full = false;
      if (matrix_->fadeMode() != FadeMode::Off) {
        matrix_->eachGain([&](const std::string& key, double g0, double g1, const Routing& r, bool inSetup) {
          if (full) return;
          char b[32], c0[32], c1[32], a[32];
          const auto g17 = [](char* out, double x) { writeDouble(out, 32, x, std::chars_format::general, 17); };
          if (r.amountB) g17(b, *r.amountB); else b[0] = '\0';
          g17(c0, g0); g17(c1, g1); g17(a, r.amount);
          const int wrote = std::snprintf(text + n, kFadeText - n, "%s\t%s\t%s\t%s\t%s\t%d\n",
                                          key.c_str(), c0, c1, a, b, inSetup ? 1 : 0);
          // A line that would not fit is left off whole, and so is every one after it.
          if (wrote < 0 || static_cast<std::size_t>(wrote) >= kFadeText - n) { full = true; return; }
          n += static_cast<std::size_t>(wrote);
        });
      }
      fadeSeq_.fetch_add(1, std::memory_order_relaxed);
      std::atomic_thread_fence(std::memory_order_release);  // gridServed says why
      for (std::size_t i = 0; i < n; ++i) fadeServed_[i].store(text[i], std::memory_order_relaxed);
      fadeLength_.store(n, std::memory_order_relaxed);
      fadeSeq_.fetch_add(1, std::memory_order_release);
    }
    pictureAt_.store(ring, std::memory_order_release);
  }
  void render(float* left, float* right, int from, int to) {
    // In pieces no longer than the buffers made for them: a host may hand
    // over a bigger block than it said it would.
    const int most = static_cast<int>(pictureL_.size());
    for (int at = from; at < to; at += most) {
      const int n = std::min(most, to - at);
      float* heardR = right ? right + at : spare_.data();
      const float* inL = input_ ? input_->left + at : nullptr;
      const float* inR = input_ ? (input_->right ? input_->right + at : inL) : nullptr;
      if (bands_) {
        /* The band split: the input split into four lanes, each one signal,
           and what is heard the bands summed at the page's mixer's gains.
           The generator runs all the same, since it steps the oscillators
           every modulation reads; nothing of it is heard. */
        // Its heard pair is not asked for: what is heard here is the bands', at the Output below.
        core_->block(pictureL_.data(), pictureR_.data(), n);
        std::size_t ring = pictureAt_.load(std::memory_order_relaxed);
        for (int k = 0; k < n; ++k) {
          RingValue* row = &picture_[ring * kRingLanes];
          const float xl = inL ? inL[k] : 0.0f, xr = inR ? inR[k] : xl;
          double hl = 0, hr = 0;
          for (int c = 0; c < kRingLanes; ++c) {
            if (c >= kBandCount) { row[c] = 0.0f; continue; }
            const float yl = bandStep(c, 0, xl), yr = bandStep(c, 1, xr);
            row[c] = (yl + yr) * 0.5f;
            hl += bandGain_[static_cast<std::size_t>(c)] * yl;
            hr += bandGain_[static_cast<std::size_t>(c)] * yr;
          }
          left[at + k] = static_cast<float>(hl);
          heardR[k] = static_cast<float>(hr);
          ring = (ring + 1) % kPictureFrames;
        }
        publish(ring);
        core_->hear(left + at, heardR, n);  // the Output, on what is heard and never on the bands drawn
        limit(left + at, heardR, n, left + at, heardR);
        continue;
      }
      if (drawsInput_) {
        if (!inL) { std::fill(spare_.begin(), spare_.begin() + n, 0.0f); inL = inR = spare_.data(); }
        core_->effect(inL, inR, pictureL_.data(), pictureR_.data(), n);
        std::copy(pictureL_.begin(), pictureL_.begin() + n, left + at);
        std::copy(pictureR_.begin(), pictureR_.begin() + n, heardR);
        // The Output (G7), on the copy that is heard: the picture is what came out of the plane.
        core_->hear(left + at, heardR, n);
      } else {
        if (inL) {
          for (int k = 0; k < n; ++k) mono_[static_cast<std::size_t>(k)] = input_->right ? (inL[k] + inR[k]) * 0.5f : inL[k];
          core_->setInput(mono_.data(), n);
        }
        core_->block(pictureL_.data(), pictureR_.data(), n, left + at, heardR, pictureBL_.data(), pictureBR_.data(),
                     meterL_.data(), meterR_.data());
        core_->setInput(nullptr, 0);
      }
      /* The figures the generator lays out, as the page's tone source lays
         them out (getLatestWindow): layer A's pair alone; A's and B's as two
         pairs ("each"), four lanes; or one pair with B's added, clamped
         ("against") - where the generator has already put A on X and B on
         Y, and B's own pair is silent, so the sum is the page's and changes
         nothing. The keyboard works the layout out, as the page's
         syncLayers does. Until 5m the pair was A's whatever the layout, so
         in the plugin and on the site layer B (and the second generator,
         until G2) were heard and never drawn. */
      const Layout lay = drawsInput_ ? Layout::One : notes_->layout();
      pictureSource_.channels = lay == Layout::Each ? 4 : 2;
      lanesServed_.store(pictureSource_.channels, std::memory_order_relaxed);
      layOutPicture(lay);
      std::size_t ring = pictureAt_.load(std::memory_order_relaxed);
      for (int k = 0; k < n; ++k) {
        RingValue* row = &picture_[ring * kRingLanes];
        const std::size_t i = static_cast<std::size_t>(k);
        if (lay == Layout::Against) {
          row[0] = std::fmax(-1.0f, std::fmin(1.0f, pictureL_[i] + pictureBL_[i]));
          row[1] = std::fmax(-1.0f, std::fmin(1.0f, pictureR_[i] + pictureBR_[i]));
        } else {
          row[0] = pictureL_[i];
          row[1] = pictureR_[i];
        }
        row[2] = lay == Layout::Each ? pictureBL_[i] : 0.0f;
        row[3] = lay == Layout::Each ? pictureBR_[i] : 0.0f;
        // Lanes past these, nought: nothing stale to read in rows the band split last wrote.
        for (int c = 4; c < kRingLanes; ++c) row[c] = 0.0f;
        ring = (ring + 1) % kPictureFrames;
      }
      publish(ring);
      if (drawsInput_) limit(left + at, heardR, n, left + at, heardR);
      else limit(left + at, heardR, n, meterL_.data(), meterR_.data());
    }
  }

  /* The heard pair through the page's limiter and clamp (5a), last of all:
     after the Output and the Width, which the generator's `hear` and its
     heard pair have already put on, and never on the picture, which is what
     came out before them. */
  /* And the meter's limiter on `asDrawnL`, `asDrawnR` (see `limiting`):
     where what is heard is the picture - the input, drawn whole or in bands -
     the heard pair itself, read before the heard limiter changes it. */
  void limit(float* left, float* right, int n, const float* asDrawnL, const float* asDrawnR) {
    if (hooks.beforeLimit) hooks.beforeLimit(left, right, n);
    if (limiterOn_) {
      if (asDrawnL != meterL_.data()) {
        std::copy(asDrawnL, asDrawnL + n, meterL_.begin());
        std::copy(asDrawnR, asDrawnR + n, meterR_.begin());
      }
      meterLimiter_.process(meterL_.data(), meterR_.data(), n);
      limiter_.process(left, right, n);
      for (int k = 0; k < n; k++) { left[k] *= kHeadroom; right[k] *= kHeadroom; }
    }
  }

  /* The headroom (22 Nov, the first release for testers): the limiter's
     output 3.5 dB down, its clamp's ceiling with it, so nothing the
     instrument plays comes out over about -3.6 dBFS. Until then a plain sine
     chord came out at the clamp, 0.99 - the owner's bounce of the base, a
     six-note chord, peaked at -0.1 dB, and distorted a Mac mini's own
     speaker - since the limiter's make-up gain (1.7 dB, Chromium's at -3 dB
     and 20:1) lifts what it holds back up to its ceiling, and every bank
     sound but one met it on a big chord. A gain after the limiter, rather
     than the limiter's threshold lowered or the voices' gain staged: it
     changes how loud everything is and nothing else - which notes are
     limited, by how much, the meter that reads it, the picture and so Scan
     are all as they were, and the limiter stays Chromium's to the bit
     (limiter_page.py) - where a lower threshold would have pressed single
     notes of the base that it leaves alone, and the voices' gain would have
     moved the picture, which is drawn before the Output. The cost: what was
     never limited is 3.5 dB quieter too, which the Output and the listener's
     volume give back. Part of the limiter's stage, so a harness that turns
     the limiter off (`limiter`, "0") hears the pair as it was. */
  static constexpr float kHeadroom = 0.66834391756861456f;  // 10^(-3.5/20)

  /* The last of the picture, the page's screen, for the hearing to read: its
     left channel, and its right for the width. The band split's, as the page
     reads lanes: the trigger's lane, and for the width the X-Y pair's other
     lane. */
  void window(std::vector<float>& left, std::vector<float>* right) const {
    const int a = bands_ ? std::clamp(static_cast<int>(brain_->view.trigSource), 0, kBandCount - 1) : 0;
    const int b = bands_ ? std::clamp(static_cast<int>(brain_->view.xy[1]), 0, kBandCount - 1) : 1;
    latestLane(a, left.data(), left.size());
    if (right) latestLane(b, right->data(), right->size());
  }

  double rate_ = 48000;
  std::vector<float> hearL_, hearR_;
  std::unique_ptr<HearingSources> hearing_;  // what it hears of itself, as sources
  std::unique_ptr<PictureRun> pictureRun_;
  // Scan's paths and tables (P7a): the generator reads the tables, which are made in prepare.
  std::unique_ptr<ScanReader> scan_;
  // Painting (paint.h): made by setPainting, nothing while the trace is shown; and each layer's hold as last sent.
  std::unique_ptr<Painter> painter_;
  PaintParams paintParams_;
  // Read by the plugin's message thread (painting(), bands(), lanes()), so atomic: a plain bool read there raced (10 Dec).
  std::atomic<bool> paintOn_ { false };
  int lineId_ = 0;  // Mono's and Dyad's notes counted, each a brush of its own
  std::array<PaintNote, kPaintNotesMost> paintNotes_ {};
  // What the face reads of the painting (paintServed, paintMapServed): made with the instrument, a few hundred kilobytes.
  std::unique_ptr<std::array<std::atomic<float>, kPaintServed * kStampFloats>> paintRingStore_ =
      std::make_unique<std::array<std::atomic<float>, kPaintServed * kStampFloats>>();
  std::array<std::atomic<float>, kPaintServed * kStampFloats>& paintRing_ = *paintRingStore_;
  std::atomic<std::uint64_t> paintCount_ { 0 }, paintWriting_ { 0 };
  std::unique_ptr<std::array<std::atomic<float>, kPaintMapServed>> paintMapStore_ =
      std::make_unique<std::array<std::atomic<float>, kPaintMapServed>>();
  std::array<std::atomic<float>, kPaintMapServed>& paintMap_ = *paintMapStore_;
  std::atomic<unsigned> paintMapSeq_ { 0 };
  unsigned paintFrames_ = 0;
  std::array<double, 2> paintHeld_ { { 1, 1 } };
  CaptureSource pictureSource_;
  /* Its lane count again, for the plugin's message thread, which serves the
     ring (pictureServed) while the audio thread may change how many lanes it
     has: a plain int read on one thread and written on another is a data
     race (the outside review, 17 Nov). Written beside every write of
     `channels`; the ring itself tears across a block, as pictureSnapshot
     says, which a picture survives. */
  std::atomic<int> lanesServed_ { 2 };
  std::size_t captureMost_ = 0;  // the most a capture asks of the ring, which its lanes are made room for

  std::vector<Lfo> lfos_;
  /* The rack's banks warmed for this instrument (plane.h's store), declared
     before the generator whose racks take from them, so they outlive it. */
  Rack::Stores rackStores_;
  std::unique_ptr<Generator> core_;
  std::unique_ptr<GeneratorNotes> notes_;
  std::unique_ptr<Keyboard> keyboard_;
  int learnedSeen_ = 0;  // the keyboard's learned() last kept as a hand
  std::unique_ptr<Matrix> matrix_;
  std::unique_ptr<CoreSources> sources_;
  std::unique_ptr<Brain> brain_;  // what a setup sets beyond the generator
  std::unique_ptr<ClockIn> clockIn_;  // MIDI's real-time bytes, to the brain's clock
  std::unique_ptr<BrainSources> brainSources_;  // the morph's fader as a destination
  std::unique_ptr<MidiOut> midiOut_;  // to the owner, through `hooks.midiOut`
  Strike strike_;  // the score's notes, struck in the generator's score voice
  int outAt_ = 0;  // the sample in the block that what the out sends now is sent at
  int stepPos_ = 0;          // frames into the current 128-frame step
  double stepStartMs_ = 0;   // where the current step began, in the matrix's time
  std::array<Ramp, 16> ramps_ {};  // host parameters walking across a block's steps
  Json setup_;     // the setup loaded
  /* Every hand on the setup since it was loaded, in order: a slider, a menu,
     a switch, a button, the routings. Saved with it as `pluginHands`, each
     [kind, id, value], and put back in order when the state is loaded. A
     hand on a control already in the list takes the earlier one's place at
     the end - unless a hand between them is one whose handler reads it. */
  std::vector<Hand> hands_;
  /* The setup loaded as the state is made from it, shared (A3): made again
     only when the setup changes - a load, a drawing, the rack's modules, a
     morph's end stored - each of which makes things anyway, and handed to
     the state's reader by pointer. Its own plugin fields taken out, as the
     state writes them from what is playing. */
  std::shared_ptr<const Json> setupShared_ = std::make_shared<const Json>(Json::object());
  void setupShared() {
    Json setup = setup_.type == Json::Type::Object ? setup_ : Json::object();
    for (const char* key : { "pluginSliders", "pluginHands", "pluginInput", "pluginBands", "pluginOutput", "pluginWidth",
                             "pluginFade", "pluginEdit" })
      setup.erase(key);
    setupShared_ = std::make_shared<const Json>(std::move(setup));
  }
  std::vector<std::shared_ptr<const Json>> retired_;  // trees no hand holds, for the state's reader (retire)
  int presses_ = 0;  // the photocell's button, each press its own hand
  int hostVersion_ = 0;
  int hostLoads_ = 0;
  std::vector<std::string> hostMoved_;  // the sliders the host has moved since the last load
  bool changed_ = false;
  double nowMs_ = 0, lastBlockMs_ = 0;  // the matrix's clock: audio time, not the wall's
  std::vector<float> pictureL_, pictureR_, spare_, mono_;  // a block's worth, made in prepare
  std::vector<float> pictureBL_, pictureBR_;  // layer B's pair, as the generator draws it
  std::vector<float> meterL_, meterR_;  // the drawn pair as it was heard, for the meter's limiter (16 Nov)
  const Input* input_ = nullptr;  // this block's, while it is rendered
  bool drawsInput_ = false;       // drawing the input rather than the generator
  std::atomic<bool> bands_ { false };  // the input split into four bands, drawn as lanes (atomic: paintOn_ says why)
  // The alignment's delay lines, a frame of every lane at a time, and how far back each lane is read.
  // A biquad's memory as the browser keeps it: doubles, fed and feeding back float samples.
  struct BiquadMemory {
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    float step(const Biquad& c, float x) {
      const float y = static_cast<float>(c.b0 * x + c.b1 * x1 + c.b2 * x2 - c.a1 * y1 - c.a2 * y2);
      x2 = x1; x1 = x; y2 = y1; y1 = y;
      return y;
    }
  };
  std::array<Biquad, kBandCount> bandHp_ {}, bandLp_ {};
  std::array<std::array<std::array<BiquadMemory, 2>, 2>, kBandCount> bandMemory_ {};  // band, channel, stage
  std::array<double, kBandCount> bandGain_ { 1, 1, 1, 1 };
  /* Written sample by sample on the audio thread and copied whole by the
     plugin's message thread (pictureServed): each value atomic (10 Dec), so
     the copy may mix two blocks, as it always could, but never reads a value
     mid-write, which with plain floats was a data race, however well it
     behaved on the hardware. A relaxed store or load of an aligned float is
     the plain instruction on x86, ARM64 and WebAssembly. */
  struct RingValue {
    std::atomic<float> v { 0.0f };
    RingValue& operator=(float x) { v.store(x, std::memory_order_relaxed); return *this; }
    operator float() const { return v.load(std::memory_order_relaxed); }
  };
  std::array<RingValue, kPictureFrames * kRingLanes> picture_ {};
  std::atomic<std::size_t> pictureAt_ { 0 };
  std::array<std::atomic<double>, 6> lfosServed_ {};
  std::array<std::atomic<double>, 11 + kBudgetServed> envServed_ {};
  std::array<std::atomic<double>, kLfoLevels> lfoLevels_ {};
  std::array<std::atomic<double>, kRotorsServed> rotors_ {};
  std::array<std::atomic<double>, kClockServed> clockServed_ {};
  std::array<std::atomic<double>, kFaceServed> faceServed_ {};
  std::array<std::atomic<float>, kGridServed> gridServed_ {};
  std::atomic<unsigned> gridSeq_ { 0 };
  std::array<std::atomic<char>, kFadeText> fadeServed_ {};
  std::atomic<std::size_t> fadeLength_ { 0 };
  std::atomic<unsigned> fadeSeq_ { 0 };
  Limiter limiter_;          // the page's limiter and clamp, on the heard pair (5a)
  Limiter meterLimiter_;     // the same on the drawn pair as heard, never heard: what the meter reads (`limiting`)
  bool limiterOn_ = true;    // off only for a harness's null
  bool running_ = true;      // the site's Stop and Run (5a)
};

}  // namespace scope
