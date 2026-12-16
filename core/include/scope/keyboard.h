// The keyboard, ported from the `midi` functions in web/scope.html: the held
// stack and its three rules (velocity nought is a release, a note does not
// stack twice, a panic empties it), the sustain pedal, learned controllers,
// the bytes a port sends, and what the stack tells the generator - the dyad's
// interval, a mono line, the chord on one layer or two with each layer's draw
// rule, the gate, and how the figures are laid out. And the keyboard's own
// sources: the key, the pedal, and what the hands are doing.
//
// It is held to what the page's own functions answered by core/tests/core_tests.py, which drives
// both through the same notes and compares every call each makes of the
// generator, and the sources and the stack after each.
//
// What differs from the page, and why, so nobody goes looking:
//
// - The page reads and writes the panel's controls (`el.freq`, `el.interval`):
//   a note moves the frequency slider and the interval menu with it. Here
//   they are `Panel`, which the brain owns now that the setup is in the core.
// - Until 10 Nov the page asked `keyboardPresent()` - a port or the screen's
//   keys - before it gated the generator, and it asks whether the source can
//   lay out two figures. Here both are flags. The first (`setPresent`) is yes
//   on both hosts now, since the site waits for a note as the plugin does;
//   the instrument's `keyboardPresent` control still sets it, which only
//   parity's fixtures do, for a generator heard with no note, and the page's
//   keyboard has no counterpart to hold it to. The second (`setLayable`) the
//   instrument sets itself: no while it draws its input, whole or split into bands, since
//   layer B's figure has nowhere to go. (And while it drew a rack, until P5
//   cut the rack.)
// - Notes always play the waveform. Until G2 (9 Nov) a switch said whether
//   they played each kind of generator, and another whether a drawing was
//   played at the note's pitch; both went with the drawings, and the
//   waveform's switch had been on in every setup that left it alone.
// - The arpeggiator's first step waits 25 ms for the rest of the chord, on a
//   timer in the page. The core has no timers: the keyboard keeps its wakes
//   (`arpWake`), and its owner calls `wakeArp` at each one's time - the
//   plugin at its own sample, the page a frame or so late. "Now", where the
//   page asks `performance.now()`, is what the owner last said (`setNow`),
//   and the tempo the steps count in is the clock's (`setTempo`).
// - The arpeggiator's random walk draws from the core's own generator, seeded,
//   where the page asks `Math.random`; the parity seeds the page's alike.
// - The stack is reserved for every note there is, so a note never makes it
//   grow. The chord handed to the generator is a list, and the generator
//   copies it into the one it keeps, which grows only for a chord larger
//   than any before it; the voices it makes take what retired voices left
//   (G8), so a note struck on the audio thread allocates nothing.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <functional>
#include <limits>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "scope/generator.h"
#include "scope/json.h"

namespace scope {

inline double midiHz(double note) { return 440 * std::pow(2.0, (note - 69) / 12); }

// The range a Mono or Dyad note is played in: the audio range, which MIDI's notes (8.2 Hz to 12.5 kHz) are inside.
constexpr double kNoteLowestHz = 1, kNoteHighestHz = 20000;
constexpr int kPolyVoices = 8;     // POLY_VOICES: held notes sounding at once, per layer

// One pair of figures, two (a layer each), or layer A against layer B as one.
enum class Layout { One, Each, Against };
inline const char* layoutName(Layout l) { return l == Layout::Each ? "each" : l == Layout::Against ? "against" : "one"; }

// What the keyboard plays: the calls the page's `genSet` and the tone
// source's gate make, and the few settings the keyboard reads back. (A key
// reswung a pitched harmonograph, and the keyboard read the tone for which
// kind was playing, until G2 took the drawings.)
class NoteTarget {
 public:
  virtual ~NoteTarget() = default;
  virtual bool hasVoices(int layer) const = 0;
  virtual void set(std::string_view field, double value) = 0;  // layer A's
  virtual void setVoices(const std::vector<NoteWant>* list, int layer) = 0;
  virtual void gate(bool open, double velocity) = 0;
  // A key gone down (8 Nov): the page's midiApplyNotesTo tells the generator.
  virtual void noteDown() = 0;
  /* A key gone down, for the LFOs that start again on one (19 Nov): `fresh`
     when no other key was down, which is the first of a phrase. Told whether
     or not the generator waits for notes, as a restart is the LFO's, not the
     envelope's. */
  virtual void lfoStrike(bool fresh) { (void)fresh; }
  /* Retrigger (23 Nov): in Dyad and Mono a key gone down over a held one
     strikes the amplifier's and the filter's envelopes again at its own
     velocity, where the legato rule would leave them alone. */
  virtual void retrigger(double velocity) { (void)velocity; }
  // All Sound Off (CC 120): what is still sounding of the notes, tails and all, cut at once.
  virtual void soundOff() {}
  virtual void setGated(bool on) = 0;
  virtual bool gated() const = 0;
  // Where the note envelope has got to, `env.note`'s reading while gated: the Key's release reads it (heard).
  virtual double envelope() const = 0;
  virtual Layout layout() const = 0;
  virtual void setLayout(Layout next) = 0;
};

// The generator as the keyboard's target, which is all the plugin needs; the
// layout is the tone source's in the page, and is kept here beside it.
class GeneratorNotes : public NoteTarget {
 public:
  explicit GeneratorNotes(Generator& g) : g_(g) {}
  bool hasVoices(int layer) const override {
    return layer == 1 ? g_.toneB().voices.has_value() : g_.tone().voices.has_value();
  }
  void set(std::string_view field, double value) override { g_.set(field, value, 0); }
  void setVoices(const std::vector<NoteWant>* list, int layer) override { g_.setVoices(list, layer); }
  void gate(bool open, double velocity) override { g_.gate(open, velocity); }
  void noteDown() override { g_.noteDown(); }
  void lfoStrike(bool fresh) override { g_.lfoStrike(fresh); }
  void retrigger(double velocity) override { g_.retrigger(velocity); }
  void soundOff() override { g_.soundOff(); }
  void setGated(bool on) override { g_.setGated(on); }
  bool gated() const override { return g_.gated(); }
  double envelope() const override { return g_.envelope(); }
  Layout layout() const override { return layout_; }
  void setLayout(Layout next) override { layout_ = next; }

 private:
  Generator& g_;
  Layout layout_ = Layout::One;
};

// Where notes go out: the MIDI out the score and the arpeggiator send on. A
// note sent says whether it went (no port, or past the rate limit, is no).
class NoteOut {
 public:
  virtual ~NoteOut() = default;
  virtual bool noteOut(int note, double velocity, double now) = 0;
  virtual void noteOutOff(int note) = 0;
};

// MIDI's real-time messages - clock, start, continue, stop - which belong to
// the clock rather than to the keyboard, and are handed on as they arrive.
class RealtimeIn {
 public:
  virtual ~RealtimeIn() = default;
  virtual void realtime(int status) = 0;
};

// The panel's controls the keyboard moves and reads: the page's sliders.
struct Panel {
  double freq = 220;
  int interval = 0;
};

/* A held note, and since the split by notes (16 Nov) the hand it was dealt
   when it started: 0 the lower, 1 the upper. Kept on the note, not worked out
   from it, because by notes a hand is not a function of the pitch - it is
   where the note ranked among those held as it began, which nothing after
   changes. An arpeggio's step is a copy of a held note, a few octaves up, and
   keeps that note's hand. Read only while the split is by notes.
   `gather` (16 Nov) is which gather the note started in: the notes that
   arrive within the Chord window of a gather's first are one struck chord, ranked
   together by pitch rather than in the order the fingers happened to land
   (split-by-notes.md, "A struck chord").
   `strike` (7 Dec) is which strike of its key this is, counted from one: a
   note is its key and its strike, not its pitch. Under the sustain pedal a
   key comes up and its note stays, and until 7 Dec striking it again was the
   same pitch held, so nothing struck - "its latched", the owner's. The count
   is what a voice that allocates by key and strikes its own strings again (a
   piano) would want, and it is a counter a key, so it costs nothing. */
/* `stolen`: a Poly note pushed out of its layer's eight by a newer one
   (10 Dec). It stays held - the hands, the pedal, the arpeggio and the
   sources still count it - but never sounds again: before, letting go of
   any newer note brought it back into the eight, and a fresh voice was
   born for it in attack while its key was still down. */
struct Held { int note; double velocity; int hand = 0; int gather = 0; int strike = 0; bool stolen = false; };

enum class NoteMode { Dyad, Mono, Poly };
enum class DrawWhich { Outer, Lowest, Highest, Recent };
enum class LayerMode { Off, Split, Layer };
/* How a split decides a hand (16 Nov): at a key, as it always did, or by the
   notes held - the lowest few, or the highest few, are the counted hand. */
enum class SplitBy { Key, Notes };
// How many notes a split by notes counts at the most: the owner's six (split-by-notes.md).
inline constexpr int kSplitCountMost = 6;
/* The split by notes' Chord window (the owner's, 16 Nov): how long every note
   waits there, in whole milliseconds, and so how far apart a chord's notes can
   land and still be dealt as one. Ten by default because a tight block chord
   lands within about ten, a 5-pin MIDI cable takes about one a note (three
   bytes at 31 250 baud) and a roll a player means as a roll is slower; and
   because the wait is latency on every note in that mode, which a player
   feels by 25. Fifteen at the most, for a player who spreads a chord wider
   and will take the wait. Nought waits for nothing and deals strictly as the
   notes come. Its own figure, not the arpeggiator's kArpGather: that one
   waits once a phrase, for a chord to start stepping from. */
inline constexpr int kChordWindowDefault = 10;
inline constexpr int kChordWindowMost = 15;
inline int chordWindowOf(double ms) {
  return std::isfinite(ms) ? static_cast<int>(std::fmax(0, std::fmin(kChordWindowMost, std::trunc(ms)))) : kChordWindowDefault;
}

inline DrawWhich drawWhichNamed(std::string_view w) {
  return w == "lowest" ? DrawWhich::Lowest : w == "highest" ? DrawWhich::Highest
       : w == "recent" ? DrawWhich::Recent : DrawWhich::Outer;
}

// The count is a number, not an integer: a setup can give 2.35, the page
// keeps it, and its `slice` reads it as slice reads anything, by truncation.
struct DrawRule { double count = 2; DrawWhich which = DrawWhich::Outer; };

class Keyboard {
 public:
  explicit Keyboard(NoteTarget& target, RealtimeIn* realtime = nullptr) : t_(target), realtime_(realtime) {
    notes_.reserve(128);
    notesBefore_.reserve(128);
    sustained_.reserve(128);
    ahead_.reserve(256);
    wakes_.reserve(256);
    pitches_.reserve(256);
    for (auto& list : chord_) list.reserve(kPolyVoices);
    inner_.reserve(kPolyVoices);
    /* The arpeggio's working (10 Dec): until then each list grew on its first
       step, on the audio thread. Every key held, at the most octaves a setup
       takes (three) with one to spare, and up-and-back nearly doubling it;
       the step is a note and the lowest, and one note goes out at a time. */
    arpSaved_.reserve(128);
    arpBase_.reserve(128);
    arpSeq_.reserve(2 * 128 * 4);
    arp_.current.reserve(2);
    arp_.sent.reserve(4);
  }

  // --- the stack ------------------------------------------------------------

  /* The split by notes looks ahead (the owner's decision, 16 Nov,
     split-by-notes.md): while it deals the hands, every note, every release
     and the pedal wait the Chord window from their own arrival and then happen in
     the order they came, so a roll, a grace note or a run keeps its gaps to
     the sample, only later. A struck chord's notes reach the keyboard a
     millisecond or two apart in whatever order the fingers land; waiting
     means every note that arrives within the window of a gather's first is
     known before that first sounds, so the gather is dealt as one chord, by
     pitch, and no note is ever moved once it sounds - which is what left a
     moved note ringing on in the other hand's sound (the ghost) when the
     gather sounded at once and dealt again. Everything else - the key split,
     every other mode, the arpeggiator's own steps - plays at once. The
     arrivals are kept in `ahead_` and played at the keyboard's wakes, which
     the instrument serves at their sample. A Chord window of nought looks
     ahead not at all: every note is played at once, each its own gather,
     dealt strictly as it comes. */
  bool lookingAhead() const {
    return layers_.window > 0 && layersOn() && layers_.mode == LayerMode::Split && layers_.by == SplitBy::Notes;
  }

  // midiNoteOn
  void noteOn(int note, double velocity) {
    if (velocity == 0) { noteOff(note); return; }
    if (lookingAhead()) { wait(Ahead::On, note, velocity); return; }
    catchUp();
    start(note, velocity, -1, 0);
  }

  // midiNoteOff. Under the pedal the key comes up and the note does not.
  void noteOff(int note) {
    if (lookingAhead()) { wait(Ahead::Off, note, 0); return; }
    catchUp();
    stop(note);
  }

  /* midiSetPedal: half-way and past is down, as MIDI has it for a switch.
     Split by notes it waits with the notes, so a key let go just before the
     pedal goes down is still let go, as it was played. */
  void setPedal(double value) {
    if (lookingAhead()) { wait(Ahead::Pedal, 0, value); return; }
    catchUp();
    pedal(value);
  }

  // midiPanic. What the pedal was holding goes; the pedal stays where it is.
  void panic() {
    ahead_.clear();  // nothing waiting plays after a panic
    sustained_.clear();
    if (notes_.empty()) return;
    notes_.clear();
    applyNotes();
  }

  /* midiControl: 123 (All Notes Off) is a panic, the notes let go into their
     releases; 120 (All Sound Off) the same and their sound cut at once, tails
     and all; 121 resets the controllers; 64 is the pedal, 11 the Picture
     amount and 1 the wheel; nothing is learned since F4b (the page's says
     why). Until 10 Dec 120 was 123 and 121 was ignored. */
  void control(int number, int raw) {
    if (number == 123) { panic(); return; }
    if (number == 120) { panic(); t_.soundOff(); return; }
    if (number == 121) { resetControllers(); return; }
    if (number == 64) { setPedal(raw / 127.0); return; }
    // 11, the expression pedal, is also the Picture amount (the page's
    // midiControl says why); whoever keeps the panel is told.
    if (number == 11 && onSwell_) onSwell_(raw / 127.0 * 100);
    // 1, the mod wheel, is what Expression's Wheel menu gives it to (6 Nov).
    if (number == 1) { wheel_ = raw / 127.0; express(wheelTo_, wheel_); }
  }

  /* Expression (6 Nov): the page's midiPitchBend, midiPressure and the
     menus that say what the wheel and pressure are given to. */
  enum class Express { Vibrato, Picture, Scan, Off };
  static Express expressNamed(std::u16string_view name, Express fallback) {
    if (name == u"vibrato") return Express::Vibrato;
    if (name == u"picture") return Express::Picture;
    if (name == u"scan") return Express::Scan;
    if (name == u"off") return Express::Off;
    return fallback;
  }
  void pitchBend(int lsb, int msb) {
    const int v = ((msb << 7) | lsb) - 8192;
    bend_ = v / (v < 0 ? 8192.0 : 8191.0);
    t_.set("pitchBend", bend_ * bendRange_);
  }
  void pressure(int raw) { pressure_ = raw / 127.0; express(pressureTo_, pressure_); }
  /* Reset All Controllers (CC 121), as MIDI's RP-015 has it for what this
     keyboard hears: the bend to its centre, the pedal up, and the wheel and
     pressure to nought - each only if it has moved from there, so a wheel
     never moved (below nought, wheel()) does not write its menu's control,
     which may be the Picture amount. The expression pedal (11) is left where
     it is, against RP-015's full: here it is the Picture amount, a setting,
     and full would be a sound of its own rather than a controller at rest. */
  void resetControllers() {
    if (bend_ != 0) pitchBend(0, 64);
    if (sustain_ || pedalTarget_ != 0) setPedal(0);
    if (wheel_ > 0) { wheel_ = 0; express(wheelTo_, 0); }
    if (pressure_ != 0) pressure(0);
  }
  /* midiExpress: vibrato is the generator's, set here as the page's genSet
     sets it; the Picture amount and Scan's depth are the panel's sliders,
     which whoever keeps the panel is told, as the expression pedal's is. */
  static constexpr double kVibratoMost = 1.0 / 3;  // VIBRATO_MOST, in semitones at the top
  void express(Express to, double value) {
    if (to == Express::Vibrato) t_.set("vibrato", value * kVibratoMost);
    else if ((to == Express::Picture || to == Express::Scan) && onExpress_) onExpress_(to, value);
  }
  void setExpression(double bendRange, Express wheel, Express pressure) {
    bendRange_ = bendRange; wheelTo_ = wheel; pressureTo_ = pressure;
  }
  double bendRange() const { return bendRange_; }
  double bend() const { return bend_; }
  Express wheelTo() const { return wheelTo_; }
  Express pressureTo() const { return pressureTo_; }
  /* Where the wheel and channel pressure are, nought to one, whatever their
     menus give them to: the brush reads both in Paint (step 3), as well as
     what Expression's menus say. The wheel is below nought until it moves. */
  double wheel() const { return wheel_; }
  double pressureNow() const { return pressure_; }
  void setExpress(std::function<void(Express, double)> f) { onExpress_ = std::move(f); }

  // midiBytes, with running status, and a real-time byte taken as a message of
  // its own wherever it lands - between a note and its velocity included.
  void bytes(const std::uint8_t* data, std::size_t length) {
    for (std::size_t i = 0; i < length;) {
      int status = data[i];
      if (status >= 0xf8) { tick(status); i++; continue; }
      if (status >= 0x80) {
        i++;
        running_ = status < 0xf0 ? status : 0;
      } else {
        status = running_;
        if (!status) { i++; continue; }
      }
      const int kind = status & 0xf0;
      if (kind < 0x80) { i += 1; continue; }
      const std::size_t need = kind == 0xc0 || kind == 0xd0 ? 1 : 2;
      int got[2] = { 0, 0 };
      std::size_t have = 0;
      while (have < need && i < length) {
        const int d = data[i];
        if (d >= 0xf8) { tick(d); i++; continue; }
        if (d >= 0x80) break;
        got[have++] = d; i++;
      }
      if (have < need) {
        if (i >= length) return;
        continue;
      }
      if (kind == 0xd0) { pressure(got[0]); continue; }
      if (need == 1) continue;
      if (kind == 0x90) noteOn(got[0], got[1]);
      else if (kind == 0x80) noteOff(got[0]);
      else if (kind == 0xb0) control(got[0], got[1]);
      else if (kind == 0xe0) pitchBend(got[0], got[1]);
    }
  }

  // --- once a frame ---------------------------------------------------------

  /* midiApplyGate, as the page's frame has it: the gate and the chord derived
     again. The pedal and pressure walked here first (midiSmooth), for the
     sources F4b cut, and for nothing from then until the second review. */
  void frame() { applyGate(); }

  // --- the panel's handlers -------------------------------------------------

  void setMode(NoteMode m) { mode_ = m; applyNotes(); }
  void setDraw(int layer, double count, DrawWhich which) {
    DrawRule& d = draws_[layer == 1 ? 1 : 0];
    d.count = std::fmax(2, std::fmin(kPolyVoices, count == 0 || std::isnan(count) ? 2 : count));
    d.which = which;
    applyNotes();
  }
  void setPolyJust(bool on) { polyJust_ = on; applyNotes(); }
  void setLayers(LayerMode m) {
    layers_.mode = m;
    layers_.learning = false;
    syncLayers();
    applyNotes();
  }
  void learnSplit() { layers_.learning = !layers_.learning; }
  /* Learn armed or let go by the face (15 Nov), as a state rather than a
     toggle, so a face and an instrument cannot disagree about which way it is
     after a message lost or sent twice. The plugin's host notes reach the
     keyboard and never the face, so the keyboard learns from them itself. */
  void learnSplit(bool on) { layers_.learning = on; }
  // How many points have been learned from a key here: the instrument keeps each as the face's splitAt hand.
  int learned() const { return learned_; }
  /* The split point the face learned (after stage 5): the face hears the next
     key and sends the note, before the note itself, so the key that set the
     split is in the upper hand, as the page's own keyboard put it. A point
     that is not a whole note is left alone, as a setup's splitAt is. */
  void setSplitPoint(double note) {
    if (!std::isfinite(note) || note != std::floor(note)) return;
    layers_.point = static_cast<int>(std::fmax(0, std::fmin(127, note)));
    layers_.learning = false;
    applyNotes();
  }
  void setPair(bool against) { layers_.against = against; syncLayers(); applyNotes(); }
  /* The split by notes' own controls (16 Nov). Moving one deals the held
     notes again, as if struck in the order they were: a count turned with a
     chord held is heard at once, where keeping their hands would make the
     control do nothing until the next note. That is the control acting, not
     a note: no note's start ever moves another note's hand. */
  void setSplitBy(SplitBy by) { layers_.by = by; layers_.learning = false; redeal(); applyNotes(); }
  void setSplitCount(bool upper, int count) {
    layers_.countUpper = upper;
    layers_.count = std::max(1, std::min(kSplitCountMost, count));
    redeal();
    applyNotes();
  }
  /* The Chord window (16 Nov): changing it deals nothing; what waits plays when it is due, and
     a window of nought plays it ahead of the next arrival (catchUp). */
  void setSplitWindow(double ms) { layers_.window = chordWindowOf(ms); }
  int splitWindow() const { return layers_.window; }
  SplitBy splitBy() const { return layers_.by; }
  bool splitCountUpper() const { return layers_.countUpper; }
  int splitCount() const { return layers_.count; }
  // The hand a held note plays in while split: 0 the lower, 1 the upper.
  int handOf(const Held& h) const { return layers_.by == SplitBy::Notes ? h.hand : h.note >= layers_.point ? 1 : 0; }
  void setHold(bool on) { hold_ = on; }
  void setRetrig(bool on) { retrig_ = on; }
  void setPresent(bool on) { present_ = on; }
  // Whether the generator is on its own, to lay out a figure for each layer: not while the input is drawn.
  void setLayable(bool on) { layable_ = on; }
  Panel& panel() { return panel_; }

  // --- the arpeggiator: Stage K5 ---------------------------------------------

  void setNow(double ms) { now_ = ms; }
  /* The tempo the steps count in. A change rebases the arpeggio where it
     stands, as the clock rebases its bar (clock.h): until 10 Dec the steps
     were counted from the first key at today's tempo, so a tempo halved
     mid-run put the next step as far ahead as the run had already gone (7.4 s
     after a minute at 120 dropped to 66), and one raised played every step
     it now seemed to owe at once. The instrument says the tempo once a step,
     so under a MIDI clock, whose tempo is the mean of its last two dozen
     ticks, this rebases a little every tick and the steps follow it smoothly. */
  void setTempo(double bpm) {
    if (bpm == bpm_) return;
    arpRebase();
    bpm_ = bpm;
  }
  void setOut(NoteOut* out) { out_ = out; }

  // arpSet: the menus' values. Switched with keys down, the generator is given
  // what it should now have. Switched off once a step has played, what is
  // held is struck, as a step is (11 Nov; the page's arpSet says why): a
  // setup loaded over held keys left them on the last step's envelope.
  void setArp(std::string mode, std::string rate, double octaves) {
    const bool stepped = !arp_.current.empty();
    arp_.mode = std::move(mode);
    arp_.rate = std::move(rate);
    arp_.octaves = octaves == 0 || std::isnan(octaves) ? 1 : octaves;
    if (arp_.start) { offSent(); arp_.start.reset(); }
    arp_.index = -1;
    arp_.current.clear();
    if (stepped && !arpActive() && !notes_.empty()) {
      std::swap(notes_, arpSaved_);
      notes_.clear();
      applyNotesTo();
      std::swap(notes_, arpSaved_);
    }
    applyNotes();
  }
  // The rate and octaves menus' own handlers: the field and nothing else,
  // where the mode's handler (arpSet) starts the arpeggio afresh.
  void setArpRate(std::string rate) {
    if (rate == arp_.rate) return;
    arpRebase();  // a new step length from where the arpeggio stands, as a new tempo is
    arp_.rate = std::move(rate);
    // On the host's beat, the grid line it stands past counted in the new step, so the change plays nothing at once.
    if (hostBeat_) lastLine_ = std::floor(beatAt(now_) / arpStepBeats() + 1e-9);
  }

  /* The host's beat (16 Dec, the owner's): while a host's transport plays,
     the instrument hands the keyboard where its bar is, in beats, once a step
     (`beat` at `now_`), and none otherwise - stopped, no host (the site), or a
     MIDI clock. On it the arpeggio's steps land on the host's grid of note
     values, at the sample each line falls on (arpPlan), so every playback
     and bounce of a region plays the same steps (the loop rule,
     web/docs/decisions/loop-rule.md); a jump in the song position puts the
     next step on the new position's grid, with nothing owed. The first step
     still plays when the chord has gathered, since the key is the player's
     and is played the same on every bounce, and the next is the first line
     at least half a step after it, so a key struck just before a line does
     not flam. Off it, the arpeggio runs free on the audio clock (arpPos),
     picking up from its last step either way. */
  void setBeat(std::optional<double> beat) {
    const bool was = hostBeat_.has_value();
    if (beat) {
      hostBeat_ = *beat;
      hostBeatAt_ = now_;
      if (!was && arp_.start && arp_.steps > 0) {
        lastLine_ = std::floor(*beat / arpStepBeats() + 1e-9);
        lastStepBeat_ = *beat - (now_ - lastStepMs_) * bpm_ / 60000;
      }
    } else {
      hostBeat_.reset();
      if (was && arp_.start && arp_.steps > 0) {
        // Free again from the last step: the next due a step after it, at the latest at once.
        arp_.at = now_;
        arp_.pos = arp_.steps - 1 + std::fmin(1.0, std::fmax(0.0, (now_ - lastStepMs_) / arpStepMs()));
      }
    }
  }
  bool onHostBeat() const { return hostBeat_.has_value(); }
  /* On the host's beat, the next grid line's time as a wake, if it falls
     before `horizonMs` from now: the step plays at its sample, not at the
     next step's top. Asked once a step, after arpTick. */
  void arpPlan(double horizonMs) {
    if (!hostBeat_ || !arpActive() || !arp_.start || arp_.steps == 0 || notes_.empty()) return;
    const double line = (lastLine_ + 1) * arpStepBeats();
    const double at = hostBeatAt_ + (line - *hostBeat_) * 60000 / bpm_;
    if (!(at > now_) || !(at < now_ + horizonMs) || at == planned_) return;
    planned_ = at;
    wakes_.push_back(at);
  }
  void setArpOctaves(double octaves) { arp_.octaves = octaves == 0 || std::isnan(octaves) ? 1 : octaves; }
  bool arpActive() const { return arp_.mode != "off"; }
  // The step in beats, from the rate menu (a quaver for anything it has not got).
  double arpStepBeats() const {
    static const std::pair<const char*, double> rates[] = {
      { "1/4", 1 }, { "1/8", 0.5 }, { "1/16", 0.25 }, { "1/8t", 1.0 / 3 }, { "1/16t", 1.0 / 6 },
    };
    for (const auto& [id, b] : rates) if (arp_.rate == id) return b;
    return 0.5;
  }
  // arpStepMs: the step in milliseconds at the tempo in force.
  double arpStepMs() const { return arpStepBeats() * 60000 / bpm_; }
  // The host's bar at `t`, from the beat it last gave and the tempo in force.
  double beatAt(double t) const { return hostBeat_ ? *hostBeat_ + (t - hostBeatAt_) * bpm_ / 60000 : 0; }
  /* Where the arpeggio is, in steps: `pos` at `at`, moving at the step in
     force from there. With the tempo and the step unchanged since the first
     key, `at` is that key's start and `pos` nought, so the count is the time
     since it over the step, exactly as it was: steps a minute on land where
     the clock says, not a sum of rounded steps. Rebased where it stands
     when either changes, so neither stalls nor bursts it. This is the
     arpeggio free on the audio clock - with no host, a host stopped, or a
     MIDI clock; while a host's transport plays it steps on the host's beat
     instead (setBeat, 16 Dec, the owner's). */
  double arpPos(double now) const { return arp_.pos + (now - arp_.at) / arpStepMs(); }
  void arpRebase() {
    if (!arp_.start || !(now_ > arp_.at)) return;  // inside the gather the first step is still due at its time
    arp_.pos = arpPos(now_);
    arp_.at = now_;
  }
  // arpTick: the step that is due, if one is.
  void arpTick(double now) {
    if (!arpActive() || !arp_.start) return;
    if (notes_.empty()) { arpStop(); return; }
    if (now < *arp_.start) return;
    if (hostBeat_) { arpTickOnBeat(now); return; }
    const double due = std::floor(arpPos(now));
    if (due < arp_.steps) return;
    arp_.steps = due + 1;
    arpStep(now);
  }
  // A step on the host's beat (setBeat says how): the gathered chord's first, then each grid line crossed.
  void arpTickOnBeat(double now) {
    const double b = beatAt(now), sb = arpStepBeats(), line = std::floor(b / sb + 1e-9);
    if (arp_.steps == 0) {
      arp_.steps = 1;
      lastLine_ = line;
      lastStepBeat_ = b;
      arpStep(now);
      return;
    }
    if (line == lastLine_) return;
    /* The song position jumped - back, or on past the next line, as a host's
       loop or a click on its ruler does: a step at once if it landed on a
       line (a loop back to the bar), else at the next line, nothing owed. */
    const bool jumped = b < lastStepBeat_ || line > lastLine_ + 1;
    lastLine_ = line;
    if (jumped && b / sb - line > 1e-6) return;
    if (!jumped && b - lastStepBeat_ < 0.5 * sb - 1e-9) return;  // too soon after the last step: the next line
    arp_.steps++;
    lastStepBeat_ = b;
    arpStep(now);
  }
  // The page's timer: when the first step is due, if one is waiting.
  std::optional<double> arpWake() const {
    if (wakes_.empty()) return std::nullopt;
    return *std::min_element(wakes_.begin(), wakes_.end());
  }
  void wakeArp() {
    const auto at = std::min_element(wakes_.begin(), wakes_.end());
    const double when = *at;
    wakes_.erase(at);
    while (!ahead_.empty() && !(when < ahead_.front().at)) playAhead();
    arpTick(when);
  }
  struct ArpState {
    std::string mode = "off", rate = "1/8";
    double octaves = 1;
    std::vector<Held> current;
    int index = -1;
    std::optional<double> start;
    double steps = 0;
    double at = 0, pos = 0;  // arpPos's anchor: `pos` steps at `at` ms
    bool stepping = false;
    std::vector<int> sent;
  };
  const ArpState& arp() const { return arp_; }
  // The voices the generator was last given, each layer's, with their roles (what the face's harmony line reads, 5b).
  const std::array<std::vector<NoteWant>, 2>& chord() const { return chord_; }

  // --- what a setup carries -------------------------------------------------

  // The keyboard's part of a setup, written as `restore` writes the page's
  // `midi` fields: all at once, the split's learning cancelled, and nothing
  // applied until `apply`.
  struct Settings {
    NoteMode mode = NoteMode::Dyad;
    std::array<DrawRule, 2> draws {};
    LayerMode layers = LayerMode::Off;
    int point = 60;
    bool against = false, polyJust = false, hold = false, truth = true, follow = false;
    // The split by notes (16 Nov): a setup without its fields is a split by key, as every code before it was.
    SplitBy by = SplitBy::Key;
    bool countUpper = false;
    int count = 1;
    int window = kChordWindowDefault;
    // Dyad's and Mono's Retrigger (23 Nov), last so the order above is kept: a setup without it is legato, as every code before it.
    bool retrig = false;
  };
  Settings settings() const {
    return { mode_, draws_, layers_.mode, layers_.point, layers_.against, polyJust_, hold_, truth_, follow_,
             layers_.by, layers_.countUpper, layers_.count, layers_.window, retrig_ };
  }
  void setSettings(const Settings& s) {
    mode_ = s.mode; draws_ = s.draws; layers_.mode = s.layers; layers_.point = s.point; layers_.against = s.against;
    layers_.learning = false; polyJust_ = s.polyJust; hold_ = s.hold; truth_ = s.truth; follow_ = s.follow;
    layers_.by = s.by; layers_.countUpper = s.countUpper; layers_.count = std::max(1, std::min(kSplitCountMost, s.count));
    layers_.window = chordWindowOf(s.window);
    retrig_ = s.retrig;
    // A setup loaded over held keys deals them by its own split, as a control moved would.
    redeal();
  }
  // midiApplyNotes: what `restore` ends the keyboard with, so what is under
  // the hands outranks what the setup asked for.
  void apply() { applyNotes(); }

  // --- what it says ---------------------------------------------------------

  const std::vector<Held>& notes() const { return notes_; }
  const std::vector<int>& sustained() const { return sustained_; }
  bool sustain() const { return sustain_; }
  int splitPoint() const { return layers_.point; }
  bool learning() const { return layers_.learning; }
  std::array<int, 2> strikes() const { return strikes_; }
  std::array<int, 2> interval() const { return { interval_.index, interval_.octaves }; }
  struct PolyCount { int sounding = 0, drawn = 0, held = 0; };
  PolyCount polyCount() const { return poly_; }

  // Key, the one keyboard source left since F4b (velocity, Expression's FM).
  double key() const { return key_; }
  /* The Key as a routing hears it, the page's keyHeard (12 Nov): the newest
     held key's velocity, and once every key is up the last one's while the
     note envelope is above nought (env.note's reading), so a velocity routed
     to FM rings out with its note rather than leaving a bare sine for the
     release, which the quarter turn puts in one ear. key() stays the gate. */
  double heard() const {
    if (key_ > 0 || struck_ <= 0) return key_;
    return t_.gated() && t_.envelope() > 0 ? struck_ : 0;
  }

  // layersOn: two layers, in poly with the generator alone.
  bool layersOn() const { return layers_.mode != LayerMode::Off && layable_ && polyWanted(); }
  /* Which layer the panel shows (editLayer): B only while there is one, so
     no control writes into a layer nobody hears. The A and B buttons choose,
     and whoever keeps the panel is told whenever the layers are worked out
     again, as the page's syncLayers shows the layer on the panel first. */
  int editLayer() const { return layersOn() && layers_.edit == 1 ? 1 : 0; }
  void setEdit(int layer) { layers_.edit = layer == 1 ? 1 : 0; if (onLayers_) onLayers_(); }
  // The hand chosen, whether or not there are two to choose between (G6: a project keeps it).
  int edit() const { return layers_.edit; }
  void setLayerPanel(std::function<void()> f) { onLayers_ = std::move(f); }
  /* Who lays a note's strike on the screen (P7b): the page's midiNoteOn calls
     scanStrike, which is the picture's, so the keyboard only says the note,
     its velocity as a fraction and the layers it is in. */
  void setStrike(std::function<void(int, double, int)> f) { onStrike_ = std::move(f); }
  // The layers a note is in, as scanStrike picks them: A alone without layers, its half in a split, both layered.
  int layersOf(int note) const {
    if (!layersOn()) return 1;
    if (layers_.mode == LayerMode::Split) {
      if (layers_.by == SplitBy::Key) return note >= layers_.point ? 2 : 1;
      for (const auto& h : notes_) if (h.note == note) return h.hand + 1;
      return 1;
    }
    return 3;
  }
  void setSwell(std::function<void(double)> f) { onSwell_ = std::move(f); }

 private:
  struct Interval { int index = 0, octaves = 0; };
  struct Layers {
    LayerMode mode = LayerMode::Off; int point = 60; bool against = false; bool learning = false; int edit = 0;
    SplitBy by = SplitBy::Key; bool countUpper = false; int count = 1; int window = kChordWindowDefault;
  };
  int learned_ = 0;

  /* The hand a note starting now is dealt by notes, among the `n` held before
     it: its rank from the counted end. Rank, not "fill the counted hand
     first" (split-by-notes.md says why): with Lower: 1 and C3 holding the
     lower hand, an A2 struck under it is the lowest note held, so it is the
     lower hand's too, and C3 stays where it was. Fewer held than the count
     follows: every note is within the count of the end. */
  int dealt(int note, const Held* held, std::size_t n) const {
    int beyond = 0;  // held notes nearer the counted end than this one
    for (std::size_t i = 0; i < n; i++) if (layers_.countUpper ? held[i].note > note : held[i].note < note) beyond++;
    const bool counted = beyond < layers_.count;
    return layers_.countUpper ? (counted ? 1 : 0) : (counted ? 0 : 1);
  }
  /* A note's hand among every other note held now: how a note starting is
     dealt, and with it the notes of its gather, which started together. */
  int dealtAmong(const Held& h) const {
    int beyond = 0;
    for (const auto& o : notes_) if (&o != &h && (layers_.countUpper ? o.note > h.note : o.note < h.note)) beyond++;
    return layers_.countUpper ? (beyond < layers_.count ? 1 : 0) : (beyond < layers_.count ? 0 : 1);
  }
  /* Every held note dealt again in the order it was struck, each ranked among
     those struck before it and those of its own gather, so a chord struck at
     once is dealt again as one. */
  void redeal() {
    for (std::size_t i = 0; i < notes_.size(); i++) {
      int beyond = 0;
      for (std::size_t j = 0; j < notes_.size(); j++) {
        if (j == i || (j > i && notes_[j].gather != notes_[i].gather)) continue;
        if (layers_.countUpper ? notes_[j].note > notes_[i].note : notes_[j].note < notes_[i].note) beyond++;
      }
      const bool counted = beyond < layers_.count;
      notes_[i].hand = layers_.countUpper ? (counted ? 1 : 0) : (counted ? 0 : 1);
    }
  }
  /* What waits in the look-ahead: a note, a release or the pedal, the moment
     it is due (its arrival and the Chord window), and for a note, once its gather
     is dealt, the gather and its hand. */
  struct Ahead {
    enum Kind { On, Off, Pedal };
    Kind kind; int note; double value; double at; int gather; int hand;
  };
  void wait(Ahead::Kind kind, int note, double value) {
    ahead_.push_back({ kind, note, value, now_ + layers_.window, 0, -1 });
    wakes_.push_back(now_ + layers_.window);
  }
  /* The look-ahead's first arrival, played. A note not yet dealt opens a
     gather and deals it: the notes waiting undealt are exactly those that
     arrived within the Chord window of this one, since this one arrived first and
     is due now - so the window is timed from the gather's first note rather
     than sliding (a fast run is not one long chord), and half open (a note
     arriving as the first sounds, at the same sample, waits for the next).
     Each is ranked among the notes held now and the rest of its gather, by
     pitch. */
  void playAhead() {
    if (ahead_.front().kind == Ahead::On && ahead_.front().hand < 0) dealGather();
    const Ahead a = ahead_.front();
    ahead_.erase(ahead_.begin());
    if (a.kind == Ahead::On) start(a.note, a.value, a.hand, a.gather);
    else if (a.kind == Ahead::Off) stop(a.note);
    else pedal(a.value);
  }
  /* What waits, played now, in order: a control has left the split by notes
     and something arrives to be played at once, which must not pass what came
     before it (a release overtaking its own note would leave the note held). */
  void catchUp() { while (!ahead_.empty()) playAhead(); }
  void dealGather() {
    gather_++;
    for (auto& a : ahead_) if (a.kind == Ahead::On && a.hand < 0) a.gather = gather_;
    // Every pitch held or gathered, once: a key held and struck again in the gather is one note.
    pitches_.clear();
    for (const auto& h : notes_) if (!holds(pitches_, h.note)) pitches_.push_back(h.note);
    for (const auto& a : ahead_) if (a.kind == Ahead::On && a.gather == gather_ && !holds(pitches_, a.note)) pitches_.push_back(a.note);
    for (auto& a : ahead_) {
      if (a.kind != Ahead::On || a.gather != gather_) continue;
      int beyond = 0;
      for (const int p : pitches_) if (layers_.countUpper ? p > a.note : p < a.note) beyond++;
      const bool counted = beyond < layers_.count;
      a.hand = layers_.countUpper ? (counted ? 1 : 0) : (counted ? 0 : 1);
    }
  }

  /* A note starting, in a hand already dealt (`hand` 0 or 1, from the
     look-ahead) or, played at once, dealt now. */
  void start(int note, double velocity, int hand, int gather) {
    // Struck again under the pedal: held by a finger now.
    forget(sustained_, note);
    // The split point is learned from a key, and the key still plays.
    // Learn is the key split's: by notes there is no point to learn.
    if (layers_.learning && layers_.by == SplitBy::Key) { layers_.point = note; layers_.learning = false; learned_++; }
    const auto at = find(note);
    if (at != notes_.end()) notes_.erase(at);
    if (hand < 0) {
      /* Played at once (not split by notes), a note still keeps its gather
         and a hand by notes, since a control moved to the split by notes
         deals what is held by its gathers (redeal): ranked among every note
         held, a pedal-held key included, and the notes of its own gather
         that came before it dealt again with it. Nothing here is heard. */
      if (!(now_ < gatherUntil_)) { gather_++; gatherUntil_ = now_ + layers_.window; }
      notes_.push_back({ note, velocity / 127, 0, gather_, strikeOf(note) });
      for (auto& h : notes_) if (h.gather == gather_) h.hand = dealtAmong(h);
    } else notes_.push_back({ note, velocity / 127, hand, gather, strikeOf(note) });
    // Counted for the layer it is in: split, a bass note restarts only the bass's fade.
    if (layersOn() && layers_.mode == LayerMode::Split) strikes_[handOf(notes_.back())]++;
    else { strikes_[0]++; strikes_[1]++; }
    applyNotes();
    // And on the screen, where Scan reads (P7b): the layers the note is in, A's as 1 and B's as 2.
    if (onStrike_) onStrike_(note, velocity / 127, layersOf(note));
  }

  // The key's next strike, counted from one (Held::strike); a key outside MIDI's range is always its first.
  int strikeOf(int note) {
    if (note < 0 || note > 127) return 1;
    return ++keyStrikes_[static_cast<std::size_t>(note)];
  }

  void stop(int note) {
    const auto at = find(note);
    if (at == notes_.end()) return;
    if (sustain_) { remember(sustained_, note); return; }
    notes_.erase(at);
    applyNotes();
  }

  void pedal(double value) {
    pedalTarget_ = std::fmax(0.0, std::fmin(1.0, value));
    const bool down = pedalTarget_ >= 64.0 / 127;
    if (down != sustain_) {
      sustain_ = down;
      if (!down && !sustained_.empty()) {
        for (std::size_t i = notes_.size(); i-- > 0;) {
          if (holds(sustained_, notes_[i].note)) notes_.erase(notes_.begin() + static_cast<std::ptrdiff_t>(i));
        }
        sustained_.clear();
        applyNotes();
      }
    }
  }

  std::vector<Held>::iterator find(int note) {
    return std::find_if(notes_.begin(), notes_.end(), [note](const Held& h) { return h.note == note; });
  }
  static bool holds(const std::vector<int>& set, int note) { return std::find(set.begin(), set.end(), note) != set.end(); }
  static void remember(std::vector<int>& set, int note) { if (!holds(set, note)) set.push_back(note); }
  static void forget(std::vector<int>& set, int note) {
    const auto at = std::find(set.begin(), set.end(), note);
    if (at != set.end()) set.erase(at);
  }
  std::pair<int, int> range() const {
    int lo = notes_[0].note, hi = notes_[0].note;
    for (const auto& h : notes_) { lo = std::min(lo, h.note); hi = std::max(hi, h.note); }
    return { lo, hi };
  }
  void tick(int status) { if (realtime_) realtime_->realtime(status); }

  // polyWanted: chords, while there is a keyboard to play them.
  bool polyWanted() const { return mode_ == NoteMode::Poly && present_; }

  // polyHz: equal by default; just is every note on a small ratio to the lowest.
  double polyHz(int note, int root) const {
    if (!polyJust_) return midiHz(note);
    const int semitones = note - root;
    return midiHz(root) * intervalRatio(semitones % 12, true) * std::pow(2.0, std::floor(semitones / 12.0));
  }

  // layerNotes then polyVoices: up to eight of the layer's notes, each with its role.
  void polyVoices(int layer, std::vector<NoteWant>& out) const {
    out.clear();
    const int which = layer == 1 ? 1 : 0;
    std::array<Held, kPolyVoices> sounding {};
    std::size_t count = 0;
    {
      const bool on = layersOn();
      std::array<Held, 128> mine {};
      std::size_t n = 0;
      if (!on) { if (which == 0) for (const auto& h : notes_) if (!h.stolen) mine[n++] = h; }
      else if (layers_.mode == LayerMode::Layer) for (const auto& h : notes_) { if (!h.stolen) mine[n++] = h; }
      else for (const auto& h : notes_) if (!h.stolen && handOf(h) == which) mine[n++] = h;
      const std::size_t from = n > kPolyVoices ? n - kPolyVoices : 0;
      for (std::size_t i = from; i < n; i++) sounding[count++] = mine[i];
    }
    if (count == 0) return;
    std::array<Held, kPolyVoices> byPitch = sounding;
    // Eight at the most, so an insertion sort; GCC's std::sort on an array this
    // short trips its own bounds warning. The notes are distinct, so any sort
    // gives the page's order.
    for (std::size_t i = 1; i < count; i++) {
      for (std::size_t j = i; j > 0 && byPitch[j - 1].note > byPitch[j].note; j--) std::swap(byPitch[j - 1], byPitch[j]);
    }
    const DrawRule& draw = draws_[static_cast<std::size_t>(which)];
    // n as the page has it, then as slice takes it: whole, by truncation.
    const double nRaw = std::fmin(std::fmax(2.0, draw.count), static_cast<double>(count));
    const std::size_t n = static_cast<std::size_t>(std::trunc(nRaw));
    const std::size_t outerTail = static_cast<std::size_t>(std::trunc(nRaw - 1));

    std::array<int, kPolyVoices> drawn {};
    std::size_t drawnCount = 0;
    if (draw.which == DrawWhich::Lowest) for (std::size_t i = 0; i < n; i++) drawn[drawnCount++] = byPitch[i].note;
    else if (draw.which == DrawWhich::Highest) for (std::size_t i = count - n; i < count; i++) drawn[drawnCount++] = byPitch[i].note;
    else if (draw.which == DrawWhich::Recent) for (std::size_t i = count - n; i < count; i++) drawn[drawnCount++] = sounding[i].note;
    else if (nRaw < 2) drawn[drawnCount++] = byPitch[0].note;
    else {
      drawn[drawnCount++] = byPitch[0].note;
      for (std::size_t i = count - outerTail; i < count; i++) drawn[drawnCount++] = byPitch[i].note;
    }
    const auto isDrawn = [&](int note) {
      for (std::size_t i = 0; i < drawnCount; i++) if (drawn[i] == note) return true;
      return false;
    };
    int bass = drawn[0];
    for (std::size_t i = 0; i < drawnCount; i++) bass = std::min(bass, drawn[i]);
    const int root = byPitch[0].note;
    const bool against = layersOn() && layers_.against;
    for (std::size_t i = 0; i < count; i++) {
      const Held& held = sounding[i];
      NoteWant v;
      v.note = held.note;
      v.strike = held.strike;
      v.velocity = held.velocity;
      v.freq = polyHz(held.note, root);
      // While the input is drawn, whole or in bands, the generator's figure is not: every note on both sides (the page's polyVoices).
      v.role = !layable_ ? "xy"
             : !isDrawn(held.note) ? "u"
             : against ? (which == 1 ? "yonly" : "xonly")
             : count == 1 ? "xy"
             : held.note == bass ? "x" : "y";
      out.push_back(std::move(v));
    }
  }

  /* Each layer's notes past its eight, the oldest, marked stolen, so they
     stay out when a newer note is let go. Layered, both layers hold every
     note; split, each its hand's. */
  void steal() {
    const bool split = layersOn() && layers_.mode != LayerMode::Layer;
    std::array<int, 2> sounding { 0, 0 };
    for (auto h = notes_.rbegin(); h != notes_.rend(); ++h) {
      if (h->stolen) continue;
      int& count = sounding[static_cast<std::size_t>(split ? handOf(*h) : 0)];
      if (count < kPolyVoices) count++; else h->stolen = true;
    }
  }

  // midiApplyPoly. An empty list rather than none while the layers are on:
  // layer B exists and is silent, which is not the same as no layer B. With
  // the arpeggiator on, asked for by the chord's own bookkeeping, this is the
  // arpeggio's note rather than the whole of what is held.
  void applyPoly() {
    if (arpActive() && !arp_.stepping) { arpApply(); return; }
    steal();
    polyVoices(0, chord_[0]);
    t_.setVoices(&chord_[0], 0);
    const bool on = layersOn();
    if (on) polyVoices(1, chord_[1]); else chord_[1].clear();
    if (on) t_.setVoices(&chord_[1], 1);
    int drawn = 0;
    for (const auto& list : chord_) for (const auto& v : list) if (v.role != "u") drawn++;
    poly_ = { static_cast<int>(chord_[0].size() + chord_[1].size()), drawn, static_cast<int>(notes_.size()) };
  }

  // syncPoly: whether there is a chord, asked every time rather than stored.
  void syncPoly() {
    const bool want = polyWanted();
    if (!want && t_.hasVoices(0)) t_.setVoices(nullptr, 0);
    else if (want && !t_.hasVoices(0)) applyPoly();
    syncLayers();
  }

  // syncLayers: the layers, derived as the chord is, and how they are drawn.
  void syncLayers() {
    if (onLayers_) onLayers_();
    const bool on = layersOn();
    if (on != t_.hasVoices(1)) {
      if (!on) t_.setVoices(nullptr, 1);
      if (polyWanted()) applyPoly();
    }
    const Layout want = !on ? Layout::One : layers_.against ? Layout::Against : Layout::Each;
    if (t_.layout() != want) t_.setLayout(want);
  }

  // midiApplyGate: gated while there is a keyboard to play it. Only the
  // change opens it here.
  void applyGate() {
    syncPoly();
    const bool on = present_;
    const bool was = t_.gated();
    t_.setGated(on);
    if (on && !was && !notes_.empty()) t_.gate(true, notes_.back().velocity);
  }

  // midiGateNotes: the note events themselves, immediately.
  void gateNotes() {
    if (!t_.gated()) return;
    const bool held = !notes_.empty();
    t_.gate(held, held ? notes_.back().velocity : 0);
  }

  // midiApplyNotes: with the arpeggiator on, the stack stays the hands' and
  // the generator is shown the arpeggio instead.
  void applyNotes() {
    if (arpActive() && !arp_.stepping) {
      key_ = notes_.empty() ? 0 : notes_.back().velocity;
      if (!notes_.empty()) struck_ = key_;
      arpHeld();
      return;
    }
    applyNotesTo();
  }

  // arpSequence: the notes the arpeggio walks, from what is held.
  void arpSequence(std::vector<Held>& seq) const {
    seq.clear();
    std::vector<Held>& base = arpBase_;
    base = notes_;
    /* By note, keeping the order notes came in for a note held twice, as the
       page's sort does: an insertion sort, which needs nothing beyond the
       list, where std::stable_sort asks the allocator for a buffer - every
       step of the arpeggio, on the audio thread (G8). A dozen notes at most. */
    if (arp_.mode != "played") {
      for (std::size_t i = 1; i < base.size(); ++i) {
        const Held h = base[i];
        std::size_t j = i;
        for (; j > 0 && h.note < base[j - 1].note; --j) base[j] = base[j - 1];
        base[j] = h;
      }
    }
    for (int o = 0; o < arp_.octaves; o++) for (const auto& h : base) seq.push_back({ h.note + 12 * o, h.velocity, h.hand, h.gather, h.strike });
    if (arp_.mode == "down") std::reverse(seq.begin(), seq.end());
    // Up and back without playing either end twice in a row.
    if (arp_.mode == "updown" && seq.size() > 2) {
      for (std::size_t i = seq.size() - 1; i-- > 1;) seq.push_back(seq[i]);
    }
  }
  // arpApply: the generator shown the step, struck - nothing, then the
  // step's notes - and the hands' stack put back.
  void arpApply() {
    arp_.stepping = true;
    std::swap(notes_, arpSaved_);
    notes_.clear();
    applyNotesTo();
    notes_ = arp_.current;
    applyNotesTo();
    std::swap(notes_, arpSaved_);
    arp_.stepping = false;
  }
  void offSent() {
    for (const int note : arp_.sent) if (out_) out_->noteOutOff(note);
    arp_.sent.clear();
  }
  void arpStep(double now) {
    arpSequence(arpSeq_);
    if (arpSeq_.empty()) return;
    const int len = static_cast<int>(arpSeq_.size());
    arp_.index = arp_.mode == "random" ? static_cast<int>(std::floor(random_.next() * len)) : (arp_.index + 1) % len;
    const Held pick = arpSeq_[static_cast<std::size_t>(arp_.index)];
    Held low = notes_[0];
    for (const auto& h : notes_) if (h.note < low.note) low = h;
    arp_.current.clear();
    if (mode_ == NoteMode::Dyad && pick.note != low.note) arp_.current.push_back(low);
    arp_.current.push_back(pick);
    arpApply();
    offSent();
    if (out_ && out_->noteOut(pick.note, pick.velocity, now)) arp_.sent.push_back(pick.note);
    lastStepMs_ = now;
  }
  void arpStop() {
    arp_.start.reset();
    arp_.index = -1;
    arp_.current.clear();
    offSent();
    arpApply();
  }
  // arpHeld: the hands changed. Start once the first key has gathered its
  // chord, stop on the last.
  void arpHeld() {
    if (notes_.empty()) { if (arp_.start) arpStop(); else arpApply(); return; }
    if (!arp_.start) {
      arp_.start = now_ + kArpGather;
      arp_.at = *arp_.start;
      arp_.pos = 0;
      arp_.steps = 0;
      arp_.index = -1;
      wakes_.push_back(now_ + kArpGather);
    }
  }

  // midiApplyNotesTo: what the stack - or the arpeggio standing in for it -
  // tells the generator.
  void applyNotesTo() {
    key_ = notes_.empty() ? 0 : notes_.back().velocity;
    if (!notes_.empty()) struck_ = key_;
    applyGate();
    gateNotes();
    /* A note held now that was not last time is a key gone down: by its key
       and its strike (Held::strike), so a key struck again under the pedal is
       one, where by pitch alone it was the note already held. `again` is that
       case, a key struck while its own note still sounds. */
    bool struck = false, again = false;
    for (const auto& n : notes_) {
      bool had = false, same = false;
      for (const auto& b : notesBefore_) {
        if (b.first != n.note) continue;
        had = true;
        same = same || b.second == n.strike;
      }
      struck = struck || !same;
      again = again || (had && !same);
    }
    const bool fresh = notesBefore_.empty();
    if (struck) t_.lfoStrike(fresh);
    notesBefore_.clear();
    for (const auto& n : notes_) notesBefore_.push_back({ n.note, n.strike });
    if (struck && t_.gated()) t_.noteDown();
    /* Retrigger: a key over a held one, in Dyad or Mono, strikes the
       envelopes afresh (the first of a phrase opened them already). A key
       struck again while its own note sounds does whether or not Retrigger
       is on (7 Dec): legato to the pitch already sounding is no change at
       all, so without it the key would do nothing, which is the latch the
       owner found under the pedal. Poly strikes a new voice for it instead
       (voices.h, by the strike). */
    if ((retrig_ || again) && struck && !fresh && t_.gated() && !polyWanted() && !notes_.empty())
      t_.retrigger(notes_.back().velocity);
    if (polyWanted()) { applyPoly(); return; }
    if (notes_.empty()) return;

    // midiPair: the two most recent, ordered by pitch.
    int low = notes_.back().note, high = -1;
    if (notes_.size() > 1) {
      const int a = notes_[notes_.size() - 2].note, b = notes_.back().note;
      low = std::min(a, b);
      high = std::max(a, b);
    }
    const int lead = mode_ == NoteMode::Mono ? notes_.back().note : low;
    const double hz = midiHz(lead);

    if (mode_ == NoteMode::Dyad) {
      // One note is a unison, unless Hold keeps the last interval above it.
      if (high >= 0) {
        const int semis = std::max(0, high - low);  // midiInterval
        interval_ = semis <= 12 ? Interval { semis, 0 } : Interval { semis % 12, semis / 12 };
      } else if (!hold_) interval_ = Interval {};
      t_.set("interval", interval_.index);
      t_.set("octaves", interval_.octaves);
      panel_.interval = interval_.index;
    } else {
      t_.set("interval", panel_.interval);
      t_.set("octaves", 0);
    }

    /* The note at its own pitch, as Poly plays it. Until 10 Dec this was
       clamped to the Frequency knob's 30 to 4000 Hz, so the control and the
       signal agreed, and A0 played 151 cents sharp, C8 79 flat and note 127
       nearly twenty semitones flat. The knob still shows the nearest it can
       (its reading at its end while a note is past it); the signal is held
       only to the audio range, which every note there is falls inside, as a
       guard for whatever reaches here. */
    t_.set("freq", std::fmax(kNoteLowestHz, std::fmin(kNoteHighestHz, hz)));
    panel_.freq = jsRound(std::fmax(30.0, std::fmin(4000.0, hz)));
  }

  NoteTarget& t_;
  RealtimeIn* realtime_;
  std::vector<Held> notes_;      // the held stack, most recent last
  std::vector<int> sustained_;   // keys up and still sounding, in the order they came up
  std::array<std::vector<NoteWant>, 2> chord_;
  mutable std::vector<NoteWant> inner_;  // the Inner source's scratch
  std::array<int, 2> strikes_ { 0, 0 };
  std::vector<std::pair<int, int>> notesBefore_;  // the notes the generator was last given, each key and strike (midiNotesBefore)
  std::array<int, 128> keyStrikes_ {};  // how many times each key has been struck (Held::strike)
  NoteMode mode_ = NoteMode::Dyad;
  std::array<DrawRule, 2> draws_ {};
  Layers layers_;
  bool polyJust_ = false, hold_ = false, present_ = true, layable_ = true, retrig_ = false;
  bool truth_ = true, follow_ = false;  // the note as the measurements' truth; kept for the setup
  double pedalTarget_ = 0;
  bool sustain_ = false;
  double bendRange_ = 2, bend_ = 0;  // Expression (6 Nov)
  double wheel_ = -1, pressure_ = 0;  // as they were last moved, for the brush (step 3)
  Express wheelTo_ = Express::Vibrato, pressureTo_ = Express::Off;
  double key_ = 0, struck_ = 0;
  Interval interval_;
  PolyCount poly_;
  Panel panel_;
  int running_ = 0;
  // The arpeggiator, and what it needs from outside: the time, the tempo, the
  // out, its random walk, and its timers.
  static constexpr double kArpGather = 25;  // ARP_GATHER: how long the first key waits for the chord
  int gather_ = 0;
  double gatherUntil_ = -std::numeric_limits<double>::infinity();
  std::vector<Ahead> ahead_;  // what waits in the look-ahead, in the order it arrived
  std::vector<int> pitches_;  // dealGather's scratch
  std::function<void()> onLayers_;  // the panel's syncLayerPanel
  std::function<void(int, double, int)> onStrike_;  // the instrument's scanStrike (P7b)
  std::function<void(double)> onSwell_;  // the Picture slider, from the expression pedal
  std::function<void(Express, double)> onExpress_;  // the Picture amount or Scan's depth, from the wheel or pressure
  ArpState arp_;
  double now_ = 0, bpm_ = 120;
  // The host's beat (setBeat): where its bar was at `hostBeatAt_`; the grid line last passed, and the last step's beat and time.
  std::optional<double> hostBeat_;
  double hostBeatAt_ = 0, lastLine_ = 0, lastStepBeat_ = 0, lastStepMs_ = 0, planned_ = -1;
  NoteOut* out_ = nullptr;
  Random random_ { 1 };
  std::vector<double> wakes_;
  std::vector<Held> arpSaved_, arpSeq_;
  mutable std::vector<Held> arpBase_;
};

}  // namespace scope
