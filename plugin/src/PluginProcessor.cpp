#include "PluginProcessor.h"

#include <string_view>

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <limits>

#include "PluginEditor.h"

ScopeProcessor::ScopeProcessor()
    /* An input bus, off until a host turns it on: with it, the plugin can be
       an effect - drawing its input through the plane, and hearing it - and
       its generator can take the input for its live-input modes. */
    : AudioProcessor(BusesProperties().withInput("Input", juce::AudioChannelSet::stereo(), false)
                                      .withOutput("Output", juce::AudioChannelSet::stereo(), true)) {
  /* The rack's banks are warmed here, on the message thread, before anything
     that needs them is queued (the free rack's R4, Instrument::warmRack, each instance into its own store): the audio
     thread that applies a setup or a rack edit takes them and makes nothing. */
  instrument_.warmsItself = false;
  /* Four groups, so a host that shows them - most do, as folders or
     sections - puts the morph apart from the bank it plays with. The first
     two came first; the two after, the amp envelope's and LFO 1's, are
     appended so no index before them moves. */
  auto main = std::make_unique<juce::AudioProcessorParameterGroup>("loop", "Instrument", "|");
  auto setups = std::make_unique<juce::AudioProcessorParameterGroup>("setups", "Setups", "|");
  /* And the amp envelope's two (18 Nov), a group after the Setups: a host
     lists the parameters in the groups' order, so in the Instrument group
     they would have moved the Morph's index from 14 to 16, and automation a
     host stored by index would have gone to the wrong knob. */
  auto envelope = std::make_unique<juce::AudioProcessorParameterGroup>("envelope", "Amp envelope", "|");
  // And LFO 1's Rate (19 Nov), a group after the envelope's for the same reason: nothing before it moves.
  auto lfo = std::make_unique<juce::AudioProcessorParameterGroup>("lfo", "LFO 1", "|");
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    const auto* spec = scope::rangeSpec(kKnobs[i].slider);
    const bool rate = std::string_view(kKnobs[i].slider) == "lfoRate0";
    const float lo = static_cast<float>(spec->min), hi = static_cast<float>(spec->max), step = static_cast<float>(spec->step);
    /* An LFO's rate on its knob's log law (19 Nov): a host's slider spends
       as much of its travel on 0.01 to 0.1 Hz as on 0.8 to 8, where a
       straight one gave the slow tenth of the range a hundredth of its
       travel. Snapped to the slider's step, hundredths of a hertz. */
    auto range = rate ? juce::NormalisableRange<float>(lo, hi,
                          [](float a, float b, float u) { return a * std::pow(b / a, u); },
                          [](float a, float b, float v) { return std::log(v / a) / std::log(b / a); },
                          [step](float a, float b, float v) { return juce::jlimit(a, b, a + std::round((v - a) / step) * step); })
                      : juce::NormalisableRange<float>(lo, hi, step,
                          // The envelope's times on their knobs' square-root law; everything else straight.
                          std::string_view(kKnobs[i].slider).rfind("env", 0) == 0 ? 0.5f : 1.0f);
    auto knob = std::make_unique<juce::AudioParameterFloat>(
        juce::ParameterID { kKnobs[i].id, kKnobs[i].version }, kKnobs[i].name, range, static_cast<float>(spec->value));
    knobs_[i] = knob.get();
    // Applied as made, so a host's set before the first prepare reads as the host's (prepareToPlay).
    applied_[i] = knob->get();
    const bool env = std::string_view(kKnobs[i].slider).rfind("env", 0) == 0;
    (rate ? lfo : env ? envelope : kKnobs[i].main ? main : setups)->addChild(std::move(knob));
  }
  addParameterGroup(std::move(main));
  addParameterGroup(std::move(setups));
  addParameterGroup(std::move(envelope));
  addParameterGroup(std::move(lfo));
  moved_.reserve(kKnobs.size());
  // The state's room, for the audio thread's publishing and the reader's taking (A3).
  published_.moved.reserve(4096);
  published_.parts.hands.reserve(scope::Instrument::kHandRoom);
  published_.parts.retired.reserve(4 * scope::Instrument::kHandRoom);
  reading_.hands.reserve(scope::Instrument::kHandRoom);
  reading_.retired.reserve(4 * scope::Instrument::kHandRoom);
  for (auto& set : pageSet_) set.store(std::numeric_limits<float>::quiet_NaN());
  // What the out sends goes to the host's MIDI out, at its sample.
  instrument_.hooks.midiOut = [this](const std::uint8_t* bytes, int length, int sample) { outgoing_.addEvent(bytes, length, sample); };
  /* A slider moved on the page has its host parameter follow in pageSlider,
     on the message thread, rather than here (the instrument's sliderMoved,
     on the audio thread), which it did until the gestures: JUCE's VST3
     wrapper takes a gesture only from the message thread and passes a value
     from this thread on through the audio's own changes, so a gesture's end
     could reach the host before its last value. */
  // A setup loaded: the parameters read back from the panel, so the host shows what it set.
  instrument_.hooks.loaded = [this] { readBack(keep_); };
}

void ScopeProcessor::readBack(Keep keep) {
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    /* One the host has moved keeps the host's value, and is applied to its
       slider by the next block as any host move is (applied_ made NaN, so
       that block cannot take it for one already applied). Moved since it was
       last applied, or - over a state or program handed over - since that
       was handed over, which is the host's later word. One the page has just
       set is not the host's, and reads back like any other. */
    const float now = knobs_[i]->get();
    const bool hosts = keep == Keep::sinceApplied ? now != applied_[i] && now != pageSet_[i].load()
                     : keep == Keep::sinceHandOver ? now != handedTaken_[i]
                     : false;
    if (hosts) { applied_[i] = std::numeric_limits<float>::quiet_NaN(); continue; }
    const auto v = static_cast<float>(instrument_.slider(kKnobs[i].slider));
    knobs_[i]->setValueNotifyingHost(knobs_[i]->convertTo0to1(v));
    applied_[i] = knobs_[i]->get();
  }
  panelLayer_ = instrument_.panelLayer();
  drawsPaint_ = instrument_.drawsPaint();
  planeAmount_ = instrument_.slider("pl1-amount");
}

bool ScopeProcessor::queue(std::optional<scope::Instrument::Command> command) {
  if (!command) return false;
  dropSpent();  // the last ones the audio thread applied, let go of here (A3)
  const juce::SpinLock::ScopedLockType lock(queueLock_);
  /* Bounded (the outside review, 17 Nov): a host that stops calling
     processBlock - a track frozen or disabled, a device gone - leaves the
     page's commands here with nothing taking them, and a page dragging a
     knob sends dozens a second. Past kQueueMost the newest is refused, as a
     command the instrument cannot take is: the page's slider then does not
     move its host parameter either (pageSlider), and the next move once
     the host plays again puts the control where the hand left it. Refusing
     the newest rather than dropping the oldest keeps what is queued in the
     order it was made, which a click that reads a slider queued before it
     depends on. */
  if (queue_.size() >= kQueueMost) { refused_.fetch_add(1, std::memory_order_relaxed); return false; }
  queue_.push_back(std::move(*command));
  return true;
}

void ScopeProcessor::pageSlider(const std::string& id, const std::u16string& text) {
  if (!queue(scope::Instrument::slider(id, text))) return;
  /* One of the host's parameters follows now, inside whatever gesture the
     page has opened round the move. The value it will hold is noted first,
     so an audio thread that finds it there before the slider's command has
     reached it knows it for the page's. */
  followKnob(id, scope::jsNumber(scope::utf16To8(text)));
}

// A host parameter put where the page's move leaves its slider, noted as the page's.
void ScopeProcessor::followKnob(const std::string& id, double value) {
  if (!std::isfinite(value)) return;
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    if (id != kKnobs[i].slider) continue;
    const float to = knobs_[i]->convertTo0to1(static_cast<float>(value));
    pageSet_[i].store(knobs_[i]->convertFrom0to1(to));
    knobs_[i]->setValueNotifyingHost(to);
  }
}

void ScopeProcessor::pageGesture(const std::string& id, bool begin) {
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    if (id != kKnobs[i].slider || gesture_[i] == begin) continue;
    gesture_[i] = begin;
    if (begin) knobs_[i]->beginChangeGesture();
    else knobs_[i]->endChangeGesture();
  }
}

void ScopeProcessor::endGestures() {
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    if (!gesture_[i]) continue;
    gesture_[i] = false;
    knobs_[i]->endChangeGesture();
  }
}
/* A drawing made by hand arrives a few times a second while it is drawn, and
   a drawn cycle's tables are milliseconds to build: built here, on the
   message thread, so the audio thread finds them made (CycleCache). */
void ScopeProcessor::pageControl(const std::string& id, scope::Json value) {
  if (id == "drawn" && value.type == scope::Json::Type::String)
    if (const auto part = scope::jsonParse(value.s)) scope::warmCycles(*part);
  // A rack's modules changed (R4): the banks of any it adds warmed here, as a drawing's tables are.
  if (id == "rackEdit" && value.type == scope::Json::Type::String) instrument_.warmRack(rate_.load(), scope::rackEditRead(value.s).entries);
  queue(scope::Instrument::control(id, std::move(value)));
}
void ScopeProcessor::pageClick(const std::string& id) {
  if (!queue(scope::Instrument::click(id))) return;
  /* Storing an end of the morph puts its fader there (Instrument::keepMorph),
     so the host's Morph follows, as it follows the page's own move of the
     fader: left where it was, a host that then moved it to where it already
     read changed nothing, and the fader stayed at the end just stored. */
  if (id == "morphStoreA" || id == "morphStoreB") followKnob("morphPos", id == "morphStoreB" ? 100 : 0);
}
void ScopeProcessor::pageFade(std::string_view json) { queue(scope::Instrument::fade(json)); }
void ScopeProcessor::pageRoutings(std::string_view text) { queue(scope::Instrument::routings(text)); }
// A preset from the page: its drawn cycles built here first, as a drawing's are.
bool ScopeProcessor::pageSetup(std::string_view code, std::string_view chosen) {
  const auto decoded = scope::decodeSetup(code);
  if (decoded.kind == scope::DecodedSetup::Kind::Read) { scope::warmCycles(decoded.setup); instrument_.warmRack(rate_.load(), decoded.setup); }
  if (!queue(scope::Instrument::setup(code))) return false;
  // A sound chosen on the face replaces a refused project (A3).
  if (newer_.load() != 0) {
    const juce::SpinLock::ScopedLockType lock(stateLock_);
    endRefusal();
  }
  /* A bank sound, or the plain sine, chosen on the page is that program for
     the host too, told at once so its list follows. Set before the host is
     told: a host answering with the same program finds it already chosen,
     which is nothing (setCurrentProgram), rather than loading the bank's
     version over a setup the page may have moved on from. */
  const int program = programOf(chosen);
  if (program >= 0 && program != program_.load()) {
    program_.store(program);
    updateHostDisplay(juce::AudioProcessorListener::ChangeDetails().withProgramChanged(true));
  }
  return true;
}

int ScopeProcessor::programOf(std::string_view chosen) {
  // The base's name is the page's BASE_NAME, as getProgramName has it.
  if (chosen == "n:Plain sine") return 0;
  if (chosen.substr(0, 2) != "b:") return -1;
  const auto& bank = scope::presets();
  for (std::size_t i = 0; i < bank.size(); ++i)
    if (bank[i].name == chosen.substr(2)) return 1 + static_cast<int>(i);
  return -1;
}

/* The state as the audio thread last published it, encoded here, on the
   reader's thread (the outside review, 17 Nov): the audio thread copies the
   setup and its hands (Instrument::stateSetup) and hands the copy over; the
   encoding, which was 48 us a block on a bank preset and milliseconds once
   the hands had grown, is done once per state by whichever reader finds it
   new, under a lock no audio thread takes. */
ScopeProcessor::PageState ScopeProcessor::pageState() const {
  const std::lock_guard<std::mutex> reading(readerLock_);
  bool fresh = false;
  {
    /* The parts taken by swapping lists: the audio thread's are left the
       reader's emptied ones, with their room (A3). */
    const juce::SpinLock::ScopedLockType lock(publishLock_);
    if (published_.fresh) {
      auto& from = published_.parts;
      std::swap(reading_.hands, from.hands);
      std::swap(reading_.retired, from.retired);
      reading_.setup = std::move(from.setup);
      reading_.drawsInput = from.drawsInput;
      reading_.bands = from.bands;
      reading_.output = from.output;
      reading_.width = from.width;
      published_.fresh = false;
      fresh = true;
      read_.version = published_.version;
      read_.loads = published_.loads;
      read_.moved = published_.moved;
    }
  }
  if (fresh) {
    const auto code = scope::encodeSetup(scope::Instrument::stateSetupOf(reading_));
    read_.code = code ? *code : std::string();
    /* Let go of under the lock the audio thread publishes under, so a tree
       it finds counted more than once is one it is not the last to hold
       (Instrument::publishParts); then room made again for the next. */
    {
      const juce::SpinLock::ScopedLockType lock(publishLock_);
      reading_.setup.reset();
      reading_.hands.clear();
      reading_.retired.clear();
    }
    reading_.hands.reserve(scope::Instrument::kHandRoom);
    reading_.retired.reserve(4 * scope::Instrument::kHandRoom);
  }
  read_.refused = static_cast<int>(newer_.load());
  return read_;
}

void ScopeProcessor::takePage() {
  {
    /* Not waited for: a page mid-push leaves its commands for the next
       block. Those applied last time go back as spent first, and while the
       message thread has not let go of the ones before them, new ones wait
       (A3): this thread only ever swaps lists, never frees a command. */
    const juce::SpinLock::ScopedTryLockType lock(queueLock_);
    if (!lock.isLocked()) return;
    if (!taken_.empty()) {
      if (!spent_.empty()) return;
      std::swap(taken_, spent_);
    }
    std::swap(queue_, taken_);
  }
  for (const auto& command : taken_) {
    instrument_.apply(command);
    // A setup from the page - a preset, a code, an undo step - is a load: the latency is read again after it.
    if (command.kind == scope::Instrument::Command::Setup) latencyIn_ = kLatencyAfter;
  }
  // Handed back now where it can be; otherwise at the top of the next block, above.
  const juce::SpinLock::ScopedTryLockType lock(queueLock_);
  if (lock.isLocked() && spent_.empty()) std::swap(taken_, spent_);
}

/* The commands the audio thread has applied, let go of here: on the message
   thread, from the queue as a command arrives and from the timer, ten times
   a second. Swapped out under the lock and freed after it. */
void ScopeProcessor::dropSpent() {
  std::vector<scope::Instrument::Command> spent;
  {
    const juce::SpinLock::ScopedLockType lock(queueLock_);
    std::swap(spent, spent_);
  }
}

void ScopeProcessor::reportLatency() {
  const int want = latencyWanted_.load();
  if (want >= 0 && want != getLatencySamples()) setLatencySamples(want);
}

/* The state for the readers - the page and the host's save - published by
   its parts (A3): records copied into lists with their room made, the setup
   and any value a command brought by pointer, the moved knobs' names into
   text kept from block to block. Nothing is made or freed here; the setup
   is made of the parts and encoded by the reader (pageState). Until A3 this
   copied the whole setup as a tree, about 316 fields, every block that
   changed anything, and freed the last one, on the audio thread. */
void ScopeProcessor::publish(bool wait) {
  if (!instrument_.changed()) return;
  const auto hand = [&] {
    if (!instrument_.publishParts(published_.parts)) return false;  // no room until the reader comes
    instrument_.hostMovedInto(published_.moved);
    published_.version = instrument_.hostVersion();
    published_.loads = instrument_.hostLoads();
    published_.fresh = true;
    return true;
  };
  if (wait) {
    const juce::SpinLock::ScopedLockType lock(publishLock_);
    if (!hand()) return;
  } else {
    const juce::SpinLock::ScopedTryLockType lock(publishLock_);
    if (!lock.isLocked() || !hand()) return;  // the page is reading it; again next block
  }
  instrument_.published();
}

/* Never the audio thread's work, and never its lock for longer than a copy.
   A state handed over and not yet loaded is the state: saved before the first
   block - a frozen or inactive track, a closed device - this used to write
   nothing, and the project reopened on the opening sound. Otherwise the code
   the audio thread last published, which is what the page reads too. While
   blocks run it is at most a block behind; when they stop - a stopped
   transport some hosts stop processing for, a bypassed or suspended track -
   it is the last block's, and a command the page sent since waits in the
   queue for the next block, unsaved. It used to encode the instrument here, holding the
   lock processBlock only tries for, and every block that found it held came
   out silent with its MIDI dropped; hosts save for autosave and undo, and a
   lost note-off stuck the note (6 Nov). */
void ScopeProcessor::getStateInformation(juce::MemoryBlock& out) {
  std::optional<scope::Json> waiting;
  {
    const juce::SpinLock::ScopedLockType lock(stateLock_);
    /* A project from a newer plugin, refused (A3): saved as it came, byte for
       byte, so the project opened here and saved again still opens in the
       plugin that wrote it. */
    if (newer_.load() != 0) { out.append(refusedBytes_.data(), refusedBytes_.size()); return; }
    waiting = pending_;
  }
  std::string code;
  if (waiting) {
    if (const auto encoded = scope::encodeSetup(*waiting)) code = *encoded;
  } else {
    code = pageState().code;
  }
  // The face's window, which is the plugin's and not the setup's.
  if (!code.empty()) {
    auto decoded = scope::decodeSetup(code);
    if (decoded.kind == scope::DecodedSetup::Kind::Read && decoded.setup.type == scope::Json::Type::Object) {
      /* Folded (A3): the hands on the setup since it was loaded made into
         the plain setup they amount to, at full precision, in an instrument
         of its own on this thread (scope::Instrument::foldState) - never the
         one playing. A project reopened is then a setup a later version
         migrates as it migrates any, where hands in the controls' units would
         be replayed over the migrated setup in their old meaning. A state
         waiting to load, an old project's with its hands, is folded the same
         way. Projects saved before A3 still open as they did: their hands are
         replayed on loading, and the next save folds them. */
      {
        const std::lock_guard<std::mutex> folding(foldLock_);
        if (code != foldedFrom_) {
          foldedTo_ = scope::Instrument::foldState(decoded.setup, rate_.load());
          foldedFrom_ = code;
        }
        decoded.setup = foldedTo_;
      }
      const auto [w, h] = windowSize();
      decoded.setup.set("pluginWindow", scope::Json::string(std::string_view(std::to_string(w) + "x" + std::to_string(h))));
      /* And the master Output (G7), always, at unity too: the instrument
         writes it only where it is not unity, and a project saved at unity
         must reopen at unity in an instance that was turned down. Read off
         its parameter, which follows the slider and is safe to read here,
         where the instrument is the audio thread's. A state waiting to load
         that names its own keeps it. */
      if (!decoded.setup.get("pluginOutput"))
        decoded.setup.set("pluginOutput", scope::Json::number(static_cast<double>(knob(std::string_view("output"))->get())));
      // And the Width (12 Nov), always, for the same reason.
      if (!decoded.setup.get("pluginWidth"))
        decoded.setup.set("pluginWidth", scope::Json::number(static_cast<double>(knob(std::string_view("width"))->get())));
      // And the program's number (G8), which the instrument never sees, always: a project reopens showing it.
      decoded.setup.set("pluginProgram", scope::Json::number(static_cast<double>(program_.load())));
      /* And which plugin wrote it (A3), always: the setup's own `v` says
         what its fields mean, this says which build made them, for whoever
         has to answer for a project later. Read by nothing on loading. */
      decoded.setup.set("pluginVersion", scope::Json::string(std::string_view(SCOPE_PLUGIN_VERSION)));
      if (const auto encoded = scope::encodeSetup(decoded.setup)) code = *encoded;
    }
  }
  out.append(code.data(), code.size());
}

void ScopeProcessor::setCurrentProgram(int index) {
  if (index < 0 || index >= getNumPrograms() || index == program_.load()) return;
  program_.store(index);
  const scope::Json& setup = index == 0 ? scope::baseSetup() : scope::presets()[static_cast<std::size_t>(index - 1)].setup;
  scope::warmCycles(setup);
  instrument_.warmRack(rate_.load(), setup);
  const juce::SpinLock::ScopedLockType lock(stateLock_);
  pending_ = setup;
  endRefusal();
  handOver();
}

// A sound chosen in place of a refused project (A3): the project's bytes let go, the instrument heard again. Under stateLock_.
void ScopeProcessor::endRefusal() {
  newer_.store(0);
  std::string().swap(refusedBytes_);
}

// The parameters as a state or program is handed over: what the host sets after this is its later word (readBack).
void ScopeProcessor::handOver() {
  for (std::size_t i = 0; i < kKnobs.size(); ++i) handedOver_[i] = knobs_[i]->get();
}

const juce::String ScopeProcessor::getProgramName(int index) {
  // The base's name is the page's BASE_NAME; the core keeps the setup and not the name.
  if (index == 0) return "Plain sine";
  if (index < 0 || index >= getNumPrograms()) return {};
  return juce::String(scope::presets()[static_cast<std::size_t>(index - 1)].name);
}

void ScopeProcessor::setStateInformation(const void* data, int size) {
  const std::string_view bytes(static_cast<const char*>(data), static_cast<std::size_t>(size));
  const auto decoded = scope::decodeSetup(bytes);
  if (decoded.kind != scope::DecodedSetup::Kind::Read) return;
  /* From a newer plugin (A3): not loaded, since its new fields would be
     dropped and any whose meaning changed read the old way, which is what
     the version is there to stop - the page refuses such a code the same
     way. Nothing of it is read, the plugin's own fields included, as their
     meaning is the newer plugin's too. The instrument is silent while it
     stands rather than playing what it had: a project that opens on another
     sound, bounced unheard into a mix, is the worse failure. */
  if (scope::setupIsNewer(decoded.setup)) {
    const juce::SpinLock::ScopedLockType lock(stateLock_);
    pending_.reset();
    refusedBytes_.assign(bytes.data(), bytes.size());
    newer_.store(scope::jsToNumber(decoded.setup.get("v")));
    return;
  }
  scope::Json setup = decoded.setup;
  if (setup.type == scope::Json::Type::Object) {
    if (const scope::Json* window = setup.get("pluginWindow"); window && window->type == scope::Json::Type::String) {
      const std::string text = scope::utf16To8(window->s);
      const auto x = text.find('x');
      if (x != std::string::npos) {
        const int w = std::atoi(text.substr(0, x).c_str()), h = std::atoi(text.substr(x + 1).c_str());
        if (w >= 960 && h >= 600 && w <= 2560 && h <= 1600) setWindowSize(w, h);
      }
    }
    setup.erase("pluginWindow");
    /* The program it was saved at (G8): shown again, not loaded - the setup
       is what sounds, and is whatever the program became. A state from
       before has none and opens at the plain sine's number, as every project
       did; one that names a program the bank has not got, the same. */
    int program = 0;
    if (const scope::Json* saved = setup.get("pluginProgram"); saved && saved->type == scope::Json::Type::Number
        && saved->n >= 0 && saved->n < getNumPrograms() && saved->n == std::floor(saved->n))
      program = static_cast<int>(saved->n);
    program_.store(program);
    setup.erase("pluginProgram");
    setup.erase("pluginVersion");  // which plugin wrote it (A3): the project's record, nothing to play
  }
  scope::warmCycles(setup);  // here rather than as the audio thread loads it
  instrument_.warmRack(rate_.load(), setup);  // and the rack's banks (R4)
  const juce::SpinLock::ScopedLockType lock(stateLock_);
  pending_ = std::move(setup);
  endRefusal();
  handOver();
}

bool ScopeProcessor::isBusesLayoutSupported(const BusesLayout& layouts) const {
  // A stereo out, and an input of one channel, two, or none.
  const auto in = layouts.getMainInputChannelSet();
  return layouts.getMainOutputChannelSet() == juce::AudioChannelSet::stereo()
      && (in.isDisabled() || in == juce::AudioChannelSet::mono() || in == juce::AudioChannelSet::stereo());
}

void ScopeProcessor::prepareToPlay(double sampleRate, int samplesPerBlock) {
  rate_.store(sampleRate);
  outgoing_.clear();
  outgoing_.ensureSize(2048);
  const auto most = static_cast<std::size_t>(std::max(64, samplesPerBlock));
  inL_.assign(most, 0.0f); inR_.assign(most, 0.0f);
  /* Room for a block's MIDI, a dense controller sweep's worth, so a block
     that brings the host's notes allocates nothing (G8); more than this in
     one block is made room for as it comes. */
  events_.reserve(1024);
  /* The sound the page opens on: its boot preset, loaded as the page loads
     it. SCOPE_PRESET names another, for looking at one in the standalone, or
     is a setup written out as JSON - which is how the shell test opens on the
     presets P8g cut, from the old library it keeps as a corpus. Read once,
     here, and never on the audio thread. */
  const char* wanted = std::getenv("SCOPE_PRESET");
  std::optional<scope::Json> written;
  if (wanted && wanted[0] == '{') written = scope::jsonParse(scope::utf8To16(wanted));
  /* A setup object written in the source, not a code: with no version it is
     in today's names and takes the 16 -> 17 pass alone, and with one it is
     read as a code of that version, one from a newer plugin not at all
     (setupFromSource has the rule, A3). */
  if (written && !scope::setupFromSource(*written)) written.reset();
  const scope::Preset* preset = wanted && !written ? scope::findPreset(wanted) : nullptr;
  {
    /* A state the host handed over and not yet loaded wins. Then, prepared
       again - a host's rate or block size changing, its device restarting,
       the plugin reactivated - the sound it has, read back from its own state
       code as a project reopened reads it: preset, routings, the hands on
       them since, learned controllers. It used to be built again on the
       opening sound every time (6 Nov). With neither, the base the page opens
       on too (P8h). */
    const juce::SpinLock::ScopedLockType lock(stateLock_);
    std::optional<scope::Json> current;
    if (!pending_ && instrument_.prepared()) {
      const auto decoded = scope::decodeSetup(instrument_.stateCode());
      if (decoded.kind == scope::DecodedSetup::Kind::Read) current = decoded.setup;
    }
    /* A parameter the host has set keeps the host's value through the load,
       and reaches the instrument with the first block, as any host move does
       (auval, 17 Nov). The setup loaded here has never been given it - no
       block has run since it was set - so reading every parameter back from
       it put each one the host had set back to the setup's, and auval failed
       "parameters retain value across reset and initialization"; in Logic, a
       knob moved or automation set was lost to a change of rate. Set since
       it was last applied; or, with a state or program waiting, since that
       was handed over: the state wins over what the host set before it, as
       a project reopened must, and not over what it set after. That second
       half was the first fix's miss (a4e937e): auval chooses each factory
       preset, with no block after, before it sets the parameters, and the
       program left waiting won over them. */
    if (pending_) handedTaken_ = handedOver_;
    keep_ = pending_ ? Keep::sinceHandOver : Keep::sinceApplied;
    const scope::Json& setup = pending_ ? *pending_ : current ? *current : written ? *written : preset ? preset->setup : scope::baseSetup();
    instrument_.warmRack(sampleRate, setup);  // the banks at the new rate, before the instrument is made at it (R4)
    instrument_.prepare(sampleRate, samplesPerBlock, setup);
    keep_ = Keep::none;
    pending_.reset();
  }
  tail_.store(instrument_.tailSeconds());
  // Prepared is loaded: its latency is read after its first blocks, and told from the timer.
  latencyIn_ = kLatencyAfter;
  startTimerHz(10);
  publish(true);  // for a page that asks before the first block
  /* For looking at it without a keyboard: SCOPE_HOLD_NOTE=57 holds A3 from
     the start, and SCOPE_HOLD_NOTE=57,64 a fifth on it, so the standalone has
     something to draw. Read once, here, and never on the audio thread. */
  if (const char* held = std::getenv("SCOPE_HOLD_NOTE")) {
    for (const auto& note : juce::StringArray::fromTokens(held, ",", ""))
      instrument_.keyboard().noteOn(note.getIntValue(), 127);
  }
}

void ScopeProcessor::processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi) {
  juce::ScopedNoDenormals noDenormals;
  /* A project from a newer plugin, refused (A3): nothing of it, and nothing
     else either, until a sound is chosen. The page's commands wait. */
  if (newer_.load(std::memory_order_relaxed) != 0) {
    buffer.clear();
    midi.clear();
    return;
  }
  /* A state waiting for this thread is taken here and loaded, which
     allocates, as a preset's load does. The lock guards only the hand-over:
     found held - a state being handed over, or a save copying one - the
     state waits a block and this one plays. It used to guard the whole
     instrument against a save, and a block that found it held was silence
     with its MIDI dropped (6 Nov). */
  std::optional<scope::Json> arrived;
  {
    const juce::SpinLock::ScopedTryLockType lock(stateLock_);
    if (lock.isLocked() && pending_) { arrived = std::move(pending_); pending_.reset(); handedTaken_ = handedOver_; }
  }
  if (arrived) {
    keep_ = Keep::sinceHandOver;
    instrument_.load(*arrived, true);
    keep_ = Keep::none;
    latencyIn_ = kLatencyAfter;
  }
  takePage();
  // The host's transport, where it gives one.
  std::optional<scope::Instrument::Transport> transport;
  if (auto* head = getPlayHead()) {
    if (const auto position = head->getPosition()) {
      if (const auto bpm = position->getBpm()) {
        const auto ppq = position->getPpqPosition();
        transport = scope::Instrument::Transport { *bpm, ppq.hasValue() ? std::optional<double>(*ppq) : std::nullopt,
                                                   position->getIsPlaying() };
      }
    }
  }
  /* The panel turned to the other layer - by the page's edit switch, or by
     the layers going off: the sliders a layer has now show that layer, so
     their parameters read back, or the host would show A's cutoff while its
     next move wrote B's. */
  if (instrument_.panelLayer() != panelLayer_) readBack(Keep::sinceApplied);
  /* Trace and Paint switched (painting, step 2): the Persistence knob shows
     the other one's value now, so it reads back as a layer turned does. */
  else if (instrument_.drawsPaint() != drawsPaint_) readBack(Keep::sinceApplied);
  /* The Plane amount is the type's main amount (1 Dec): a type chosen, or its
     Mix or Twist moved on the face, moves it with no move of its own slider,
     so it reads back when it differs from what was last read back. */
  else if (!(instrument_.slider("pl1-amount") == planeAmount_)) readBack(Keep::sinceApplied);
  // Each parameter the host has moved since the last block, to its slider.
  moved_.clear();
  for (std::size_t i = 0; i < kKnobs.size(); ++i) {
    const float v = knobs_[i]->get();
    if (v == applied_[i]) continue;
    applied_[i] = v;
    /* The page's own move, set by pageSlider and reaching the slider through
       the queue: no hand of the host's. Seen once, the note is spent, so a
       host that later moves the parameter to the same value is heard: kept,
       a store of B (followKnob, at 100) left every later host move to 100
       taken for the page's, and the Morph automated back to B stayed at A.
       Spent only if the page has not noted another value meanwhile. */
    float noted = pageSet_[i].load();
    if (v == noted) { pageSet_[i].compare_exchange_strong(noted, std::numeric_limits<float>::quiet_NaN()); continue; }
    moved_.push_back({ kKnobs[i].slider, v });
  }
  /* The host's MIDI, as bytes at their samples, not JUCE's reading of them:
     the keyboard is the page's `midiBytes` ported. Collected first, as the
     instrument runs the generator up to each. */
  events_.clear();
  for (const auto event : midi)
    events_.push_back({ event.samplePosition, event.data, static_cast<std::size_t>(event.numBytes) });
  const int frames = buffer.getNumSamples();
  /* The input, copied out before anything is written: a host hands the
     input over in the same buffer the output goes back in. */
  const int inputs = getTotalNumInputChannels();
  std::optional<scope::Instrument::Input> input;
  if (inputs > 0) {
    const auto n = static_cast<std::size_t>(frames);
    if (inL_.size() < n) { inL_.resize(n); inR_.resize(n); }
    std::copy(buffer.getReadPointer(0), buffer.getReadPointer(0) + frames, inL_.begin());
    if (inputs > 1) std::copy(buffer.getReadPointer(1), buffer.getReadPointer(1) + frames, inR_.begin());
    input = scope::Instrument::Input { inL_.data(), inputs > 1 ? inR_.data() : nullptr };
  }
  auto* right = buffer.getNumChannels() > 1 ? buffer.getWritePointer(1) : nullptr;
  instrument_.block(buffer.getWritePointer(0), right, frames, events_.data(), events_.size(), transport ? &*transport : nullptr,
                    moved_.data(), moved_.size(), input ? &*input : nullptr);
  /* The host's notes are spent; what goes back is what the out sent. Copied
     into the host's buffer rather than swapped with it, so ours keeps the
     room prepare made: swapped, it was the host's next block, and a host
     handing over a buffer with no room left the arpeggio's next step to
     allocate here (G8). The host's buffer is the host's to size, as JUCE's
     wrappers do. */
  midi.clear();
  if (!outgoing_.isEmpty()) midi.addEvents(outgoing_, 0, -1, 0);
  outgoing_.clear();
  if (instrument_.changed()) tail_.store(instrument_.tailSeconds());
  // Once the matrix has made the stages' routes after a load: how late they put the sound.
  if (latencyIn_ >= 0) {
    latencyIn_ -= frames;
    // And the limiter's lookahead (5a), which is always there: 288 frames at 48 kHz.
    if (latencyIn_ < 0) latencyWanted_.store(instrument_.stageDelay() + instrument_.latency());
  }
  publish(false);
}

juce::AudioProcessorEditor* ScopeProcessor::createEditor() { return new ScopeEditor(*this); }

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter() { return new ScopeProcessor(); }
