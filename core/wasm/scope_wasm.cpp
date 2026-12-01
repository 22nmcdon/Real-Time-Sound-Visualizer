// The core in WebAssembly (stage 5): the generator behind a plain C interface
// the page's worklet calls, so the worklet can run the compiled core in place
// of `makeGeneratorCore`. Built by core/wasm/build.py with clang's own wasm32
// target and the WASI libc, with no runtime of anyone else's around it: the
// page instantiates the bare module and supplies the three WASI calls the
// C library's abort path imports.
//
// The interface is the JavaScript core's, spelt for a boundary that passes
// only numbers. A setting goes over as its field's name and its value as JSON
// in a scratch buffer, and is read by the core's own `jsonParse`; JavaScript
// writes a number in its shortest round-trip form, so nothing is lost on the
// way. The routes go over as seven doubles each. The oscillators are the
// worklet's objects, which are the truth on that side: their every number is
// written in before a block and read back out after it, so a restart the
// worklet makes by setting a phase to nought is simply the phase.
//
// Exceptions are off and the C++ library's `operator new` would throw, which
// a module without an exception runtime cannot link; allocation failure here
// is the end of the module, as it is of the worklet.

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <memory>
#include <string>
#include <vector>

#include "scope/generator.h"
#include "scope/instrument.h"
#include "scope/picture.h"
#include "scope/scan.h"
#include "scope/setup.h"
#include "scope/json.h"
#include "scope/text.h"

void* operator new(std::size_t n) {
  void* p = std::malloc(n ? n : 1);
  if (!p) std::abort();
  return p;
}
void* operator new[](std::size_t n) { return operator new(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }
// And what the library's string conversions reach for to throw, which here
// can only end the module.
extern "C" void* __cxa_allocate_exception(std::size_t) { std::abort(); }
extern "C" void __cxa_throw(void*, void*, void (*)(void*)) { std::abort(); }

#define EXPORT(name) extern "C" __attribute__((export_name(#name)))

namespace {

std::vector<scope::Lfo> lfos;
std::unique_ptr<scope::Generator> core;
std::vector<char> text;        // a field's name, then its value as JSON
std::vector<double> numbers;   // the routes, seven to one
std::vector<float> lanes;      // seven of a block each: the picture's pair, the heard pair, B's pair, the input
std::size_t laneLength = 0;
std::vector<double> state;     // what the worklet sends back with its samples

// The picture's own sources (stage 5d), for the page's main thread: the
// phosphor grid the renderer's walks deposit into, and the photocell, meter
// and slewed values read from it. Their own, beside any generator.
std::unique_ptr<scope::Phosphor> phosphor;
std::unique_ptr<scope::PictureSources> pictures;
std::vector<float> pairLanes;  // the drawn pair, left then right
scope::PairShape pairShape;
std::vector<double> pictureState;

std::vector<double> numberList(const scope::Json& v) {
  std::vector<double> out;
  if (v.type == scope::Json::Type::Array) for (const auto& x : v.a) out.push_back(x.type == scope::Json::Type::Number ? x.n : 0);
  return out;
}

double numberAt(const scope::Json& v, std::string_view key, double otherwise) {
  const scope::Json* x = v.type == scope::Json::Type::Object ? v.get(key) : nullptr;
  return x && x->type == scope::Json::Type::Number ? x->n : otherwise;
}

scope::CycleTables tablesOf(const scope::Json& v) {
  scope::CycleTables t;
  t.most = numberAt(v, "most", 0);
  if (const scope::Json* levels = v.type == scope::Json::Type::Object ? v.get("levels") : nullptr) {
    if (levels->type == scope::Json::Type::Array) for (const auto& level : levels->a) t.levels.push_back(numberList(level));
  }
  return t;
}

// The tables as numbers rather than JSON: a wavetable bank is a megabyte and
// more as text, and the page sends it with every preset, so the text cost a
// tenth of a second a preset that a copy does not. A table is its harmonic
// ceiling, how many levels, then each level's length and samples.
struct Reader {
  const double* at;
  const double* end;
  double next() { return at < end ? *at++ : 0; }
  std::size_t count() { const double n = next(); return n > 0 ? static_cast<std::size_t>(n) : 0; }
  std::vector<double> list() {
    std::vector<double> out(std::min(count(), static_cast<std::size_t>(end - at)));
    for (auto& v : out) v = next();
    return out;
  }
  scope::CycleTables tables() {
    scope::CycleTables t;
    t.most = next();
    for (std::size_t k = count(); k > 0 && at < end; k--) t.levels.push_back(list());
    return t;
  }
};

}  // namespace

// A scratch buffer for text in, at least `bytes` long; where it lives may move
// when it grows, so the worklet asks for it each time.
EXPORT(scope_text) char* scopeText(int bytes) {
  if (text.size() < static_cast<std::size_t>(bytes)) text.resize(static_cast<std::size_t>(bytes));
  return text.data();
}
EXPORT(scope_numbers) double* scopeNumbers(int count) {
  if (numbers.size() < static_cast<std::size_t>(count)) numbers.resize(static_cast<std::size_t>(count));
  return numbers.data();
}

EXPORT(scope_make) void scopeMake(double rate, int slots, int lfoCount, unsigned seed) {
  lfos.assign(static_cast<std::size_t>(lfoCount), scope::Lfo {});
  core = std::make_unique<scope::Generator>(rate, slots, lfos, seed);
}

// set(field, value, layer): the field's name in the first `fieldBytes` of the
// text, its value as JSON in the `valueBytes` after. Returns 0 when the value
// was not JSON at all.
EXPORT(scope_set) int scopeSet(int fieldBytes, int valueBytes, int layer) {
  const std::string field(text.data(), static_cast<std::size_t>(fieldBytes));
  const auto parsed = scope::jsonParse(scope::utf8To16(std::string_view(text.data() + fieldBytes, static_cast<std::size_t>(valueBytes))));
  if (!parsed) return 0;
  const scope::Json& v = *parsed;
  using T = scope::Json::Type;
  if (field == "voices") {
    if (v.type == T::Null) { core->setVoices(nullptr, layer); return 1; }
    std::vector<scope::NoteWant> list;
    if (v.type == T::Array) {
      for (const auto& n : v.a) {
        scope::NoteWant w;
        w.note = static_cast<int>(numberAt(n, "note", 60));
        w.freq = numberAt(n, "freq", 261.63);
        w.velocity = numberAt(n, "velocity", 1);
        const scope::Json* role = n.type == T::Object ? n.get("role") : nullptr;
        if (role && role->type == T::String) w.role = scope::utf16To8(role->s);
        list.push_back(std::move(w));
      }
    }
    core->setVoices(&list, layer);
    return 1;
  }
  if (field == "bars") { core->setBars(numberList(v), layer); return 1; }
  if (field == "cycle") {
    core->setCycle(v.type == T::Object ? std::make_shared<scope::CycleTables>(tablesOf(v)) : nullptr);
    return 1;
  }
  if (field == "wavetable") {
    if (v.type != T::Array) { core->setWavetable(nullptr); return 1; }
    auto bank = std::make_shared<std::vector<scope::CycleTables>>();
    for (const auto& t : v.a) bank->push_back(tablesOf(t));
    core->setWavetable(bank);
    return 1;
  }
  // The solid's spin and a figure's path, which G2 took, are no field of the generator's now: an array or
  // an object for a field it does not know is passed by, as a number or a word for one is.
  if (v.type == T::Number) core->set(field, v.n, layer);
  else if (v.type == T::Bool) core->set(field, v.b ? 1.0 : 0.0, layer);
  else if (v.type == T::String) core->set(field, std::string_view(scope::utf16To8(v.s)), layer);
  return 1;
}

// cycle or wavetable (`which` 0 or 1) from the first `count` of the numbers
// buffer, in the shapes above; a count of nought is none. A figure's path was
// `which` 2 until G2 took the figures, and is passed by.
EXPORT(scope_tables) void scopeTables(int which, int count) {
  Reader r { numbers.data(), numbers.data() + count };
  if (which == 0) {
    core->setCycle(count ? std::make_shared<scope::CycleTables>(r.tables()) : nullptr);
  } else if (which == 1) {
    if (!count) { core->setWavetable(nullptr); return; }
    auto bank = std::make_shared<std::vector<scope::CycleTables>>();
    for (std::size_t k = r.count(); k > 0 && r.at < r.end; k--) bank->push_back(r.tables());
    core->setWavetable(bank);
  }
}

/* Scan's latest table for a layer (P7a), as the page's brain reads it from
   its phosphor once a screen frame: the shape `scope_tables` reads a drawn
   cycle in, or none for a count of nought. Copied into one of the layer's
   four, never one the generator is reading, as the instrument does with the
   tables it reads itself. */
std::unique_ptr<std::array<scope::ScanTables, 2>> scanPools;
EXPORT(scope_scan) void scopeScan(int layer, int count) {
  const int l = layer == 1 ? 1 : 0;
  if (!count) { core->setScanTable(nullptr, l); return; }
  if (!scanPools) scanPools = std::make_unique<std::array<scope::ScanTables, 2>>();
  scope::CycleTables* into = (*scanPools)[static_cast<std::size_t>(l)].fresh(core->scanTable(l), core->scanPrev(l), core->scanNext(l));
  Reader r { numbers.data(), numbers.data() + count };
  *into = r.tables();
  core->setScanTable(into, l);
}

// setRoutes: `count` routes, seven numbers each in the numbers buffer - index
// (below nought for a held value), held, held on B, slot, amount, amount on B,
// and the flags: one for unipolar, two for the picture's pushes combined.
EXPORT(scope_routes) void scopeRoutes(int count) {
  std::vector<scope::Route> list;
  for (int i = 0; i < count; i++) {
    const double* r = numbers.data() + 7 * i;
    scope::Route route;
    route.index = static_cast<int>(r[0]);
    route.held = r[1]; route.heldB = r[2]; route.slot = static_cast<int>(r[3]);
    route.amount = r[4]; route.amountB = r[5]; route.unipolar = (static_cast<int>(r[6]) & 1) != 0;
    route.loop = (static_cast<int>(r[6]) & 2) != 0;
    list.push_back(route);
  }
  core->setRoutes(list);
}

EXPORT(scope_gate) void scopeGate(int open, double velocity) { core->gate(open != 0, velocity); }
EXPORT(scope_noteDown) void scopeNoteDown() { core->noteDown(); }
EXPORT(scope_gated) void scopeGated(int on) { core->setGated(on != 0); }
EXPORT(scope_strike) void scopeStrike(double hz, double velocity) { core->strike(hz, velocity); }
EXPORT(scope_reswing) void scopeReswing() { core->reswing(); }

// An oscillator as the worklet holds it, written in before a block; its
// shape by name in the text, when it has changed.
EXPORT(scope_lfo) void scopeLfo(int i, double rate, double depth, double phase, double held, double value) {
  scope::Lfo& l = lfos[static_cast<std::size_t>(i)];
  l.rate = rate; l.depth = depth; l.phase = phase; l.held = held; l.value = value;
}
EXPORT(scope_lfo_shape) void scopeLfoShape(int i, int bytes) {
  lfos[static_cast<std::size_t>(i)].setShape(std::string_view(text.data(), static_cast<std::size_t>(bytes)));
}

// The lanes for a block of `n`: the picture's pair, the heard pair, B's pair,
// and the input, `n` floats each, in that order.
EXPORT(scope_lanes) float* scopeLanes(int n) {
  laneLength = static_cast<std::size_t>(n);
  if (lanes.size() < 7 * laneLength) lanes.resize(7 * laneLength);
  return lanes.data();
}

// `given` says which the caller has: 1 an input, 2 the heard pair, 4 B's
// pair. One it has not got is passed as none, as the JavaScript core is
// passed null - the main thread draws without the heard pair.
EXPORT(scope_block) void scopeBlock(int n, int given) {
  float* l = lanes.data();
  const std::size_t m = laneLength;
  const bool heard = given & 2, pairB = given & 4;
  core->setInput(given & 1 ? l + 6 * m : nullptr, n);
  core->block(l, l + m, n, heard ? l + 2 * m : nullptr, heard ? l + 3 * m : nullptr,
              pairB ? l + 4 * m : nullptr, pairB ? l + 5 * m : nullptr);
}

// A live input's pair through the plane, the effects worklet's call: the
// input in the first two lanes, the result in the next two.
EXPORT(scope_effect) void scopeEffect(int n) {
  float* l = lanes.data();
  const std::size_t m = laneLength;
  core->effect(l, l + m, l + 2 * m, l + 3 * m, n);
}

// --- the picture's own sources (5d) -----------------------------------------

EXPORT(picture_make) void pictureMake() {
  phosphor = std::make_unique<scope::Phosphor>();
  pictures = std::make_unique<scope::PictureSources>();
}
EXPORT(picture_fade) void pictureFade(double persistence, int wipe) { phosphor->fade(persistence, wipe != 0); }
EXPORT(picture_blank) void pictureBlank() { phosphor->blank(); }
EXPORT(picture_segment) void pictureSegment(double px, double py, double pw, double ph, double x0, double y0, double x1,
                                            double y1, double level) {
  phosphor->segment(scope::Plot { px, py, pw, ph }, x0, y0, x1, y1, level);
}
// A polyline from the numbers buffer: `count` xs, then `count` ys, then, when
// `hasSteps`, the beam's `count` steps.
EXPORT(picture_deposit) void pictureDeposit(double px, double py, double pw, double ph, int count, int hasSteps) {
  const std::size_t n = static_cast<std::size_t>(count);
  std::vector<int> steps;
  if (hasSteps) {
    steps.resize(n);
    for (std::size_t i = 0; i < n; i++) steps[i] = static_cast<int>(numbers[2 * n + i]);
  }
  phosphor->deposit(scope::Plot { px, py, pw, ph }, numbers.data(), numbers.data() + n, n, hasSteps ? steps.data() : nullptr);
}
EXPORT(picture_read) double pictureRead(double u, double v) { return phosphor->read(u, v); }
EXPORT(picture_cells) float* pictureCells() { return phosphor->cells(); }
EXPORT(picture_lanes) float* pictureLanes(int n) {
  if (pairLanes.size() < 2 * static_cast<std::size_t>(n)) pairLanes.resize(2 * static_cast<std::size_t>(n));
  return pairLanes.data();
}
// The drawn pair's shape from the `n` samples a lane in the picture lanes,
// turned, scaled and offset as the page draws them.
EXPORT(picture_shape) void pictureShape(int n, double gx, double gy, double ox, double oy, double spin) {
  const std::size_t m = static_cast<std::size_t>(n);
  pairShape = scope::shapeOfPair(pairLanes.data(), pairLanes.data() + m, m, gx, gy, ox, oy, spin);
}
// photoStep, from the page's photocell as it stands: on, where, and the value
// it last slewed to.
EXPORT(picture_photo) void picturePhoto(int on, double u, double v, double value, double elapsed, int spect) {
  pictures->on = on != 0;
  pictures->u = u; pictures->v = v;
  pictures->carry(value, pictures->values());
  pictures->photoStep(*phosphor, elapsed, spect != 0);
}
// pictureStep, from the page's slewed values as they stand, with the shape
// last made or none.
EXPORT(picture_step) void pictureStep(int on, int hasShape, double elapsed, int spect, double limiting, double round,
                                      double cover, double change, double novelty, double signedArea, double bored) {
  pictures->on = on != 0;
  pictures->carry(pictures->photo(), scope::PictureValues { round, cover, change, novelty, signedArea, bored });
  pictures->pictureStep(*phosphor, hasShape ? &pairShape : nullptr, elapsed, spect != 0, limiting);
}
EXPORT(picture_reset_meter) void pictureResetMeter() { pictures->resetMeter(); }
// The photocell's value and reading, the slewed values and their targets,
// boredom's level, the meter's readings, its depth and verdict (nought
// listening, one running away, two settled, three cycling, four wandering),
// the fades so far, the roundness, and the last shape.
EXPORT(picture_state) double* pictureStateOut() {
  const auto& v = pictures->values();
  const auto& r = pictures->raw();
  const auto& m = pictures->meter();
  const std::string said = m.verdict();
  const double verdict = said == "running away" ? 1 : said == "settled" ? 2 : said == "cycling" ? 3 : said == "wandering" ? 4 : 0;
  pictureState.assign({ pictures->photo(), pictures->photoRaw(), v.round, v.cover, v.change, v.novelty, v.signed_,
                        v.bored, r.round, r.cover, r.change, r.novelty, r.signed_, r.bored, pictures->bored(),
                        m.coverage(), m.lit(), m.change(), m.novelty(), static_cast<double>(m.depth()), verdict,
                        static_cast<double>(phosphor->frames()), phosphor->moments().roundness(), pairShape.signed_ });
  return pictureState.data();
}

// --- setup codes (5e) ---------------------------------------------------------
// Text crosses as UTF-16 code units, the page's own strings as they are, so a
// lone surrogate in a name survives the trip that UTF-8 would not.

std::u16string setupIn, setupOut;

EXPORT(setup_text) char16_t* setupText(int units) {
  setupIn.resize(static_cast<std::size_t>(units));
  return setupIn.data();
}
EXPORT(setup_out) const char16_t* setupOutText() { return setupOut.data(); }
EXPORT(setup_out_length) int setupOutLength() { return static_cast<int>(setupOut.size()); }

// encodeSetup: the snapshot as JSON in the text; the code into the out text,
// and its length, or -1 where the page's `btoa` throws (a unit past 0xFF).
// The JSON always parses - JSON.stringify wrote it - so a failure to is the
// same -1 rather than a case of its own nobody could reach.
/* Until the page's own batch of the free rack's R1, the page speaks today's
   face's names (delayMix, fxOrder, gen.echo): its snapshot is a version-16
   setup, brought up to date here by the core's own pass before it is
   encoded, and a setup read is handed back in those names (faceSetupOf),
   stamped 16 as the face it is. The page's batch moves this into the page's
   snapshot and restore, and takes it out of here. */
EXPORT(setup_encode) int setupEncode() {
  auto snap = scope::jsonParse(setupIn);
  if (!snap) return -1;
  if (snap->type == scope::Json::Type::Object) {
    const scope::Json* v = snap->get("v");
    if (!v || (v->type == scope::Json::Type::Number && v->n == 16)) {
      snap->set("v", scope::Json::number(16));
      scope::migrateSetup(*snap);
      if (!v) snap->erase("v");
    }
  }
  const auto code = scope::encodeSetup(*snap);
  if (!code) return -1;
  setupOut.assign(code->begin(), code->end());
  return static_cast<int>(setupOut.size());
}
// decodeSetup: the code in the text; nought for one that does not read, one
// for one the page's migration throws on, two for a setup read, written into
// the out text as JSON.
EXPORT(setup_decode) int setupDecode() {
  const auto decoded = scope::decodeSetup(setupIn);
  if (decoded.kind == scope::DecodedSetup::Kind::Unreadable) return 0;
  if (decoded.kind == scope::DecodedSetup::Kind::Throws) return 1;
  scope::Json face = scope::faceSetupOf(decoded.setup);
  if (face.type == scope::Json::Type::Object)
    if (const scope::Json* v = face.get("v"); v && v->type == scope::Json::Type::Number && v->n == scope::kSetupVersion)
      face.set("v", scope::Json::number(16));
  setupOut = scope::jsonStringify(face);
  return 2;
}

// What goes back with the samples: the envelope, the budget, six places
// where the drawing's readings were - the first two the envelope's stage and
// velocity since 11 Nov, for the Envelope card's dot, the rest noughts - the
// pitch layer A last played, two more
// where the kick on the spin and the swing's envelope were, and each
// oscillator's phase, held value and value. The noughts keep every reading
// after them where the page reads it: G2 took the drawings, and moving the
// oscillators' places would be a second change on both sides with nothing to
// show for it, and silent if one side missed it.
EXPORT(scope_state) double* scopeState() {
  const auto& b = core->budget();
  state.assign({ core->envelope(), b.units,
                 static_cast<double>(b.asked[0]), static_cast<double>(b.asked[1]), static_cast<double>(b.unison[0]),
                 static_cast<double>(b.unison[1]), static_cast<double>(b.askedFactor), static_cast<double>(b.factor),
                 static_cast<double>(b.silenced), scope::Generator::kVoiceBudget,
                 static_cast<double>(core->envelopeStage()), core->envelopeVelocity(), 0, 0,
                 0, 0, core->pitch(), 0, 0 });
  for (const auto& l : lfos) state.insert(state.end(), { l.phase, l.held, l.value });
  // Last, so the oscillators' places do not move: each layer's read-head (P8f).
  state.insert(state.end(), { core->scanHead(0), core->scanHead(1) });
  return state.data();
}

// --- the instrument (5f) ------------------------------------------------------
// The whole of it, brain and all, as the plugin plays it (scope/instrument.h):
// for the site's second arrangement, where the page is the instrument's face
// as it is the plugin's and the instrument runs in a worklet. The page's
// hands arrive as the plugin's native functions take them - a slider by id
// and value, a setup as a code, a menu's or a text box's value, a switch as
// true or false, a button, the routings, the fade - each its text in UTF-16
// as setup codes are; what the page plays arrives as MIDI bytes, which go to
// the instrument at the top of the next block, as a host's would at sample
// nought. What comes back: the heard pair and the picture pair, what the
// instrument sends to a MIDI port, and its state when that has changed.

namespace {
std::unique_ptr<scope::Instrument> instrument;
std::u16string brainIn, brainOut;
std::vector<std::uint8_t> midiIn;            // the bytes of every message waiting
std::vector<std::size_t> midiLengths;        // and each one's length
std::vector<scope::Instrument::Event> midiEvents;
/* When each waiting message came, in the audio context's milliseconds, or
   below nought where the page did not say; and the time of the block about
   to run, from the worklet. How early a message came is how long before its
   block it arrived, less the least of that seen lately: what is left is the
   wait the browser added to each one, without the output's latency or the
   two clocks' offset, which are the same for every message and would only
   push the bar back. The least is let go after a second with no timed
   message, so a clock that comes again later, or a device whose latency
   changed, starts afresh. */
std::vector<double> midiTimes;
double blockAt = -1, earliest = -1, earliestAt = -1;
constexpr double kMostEarlyMs = 250;  // past this the time is taken as wrong, not early
std::vector<std::uint8_t> midiOut;           // each message sent, its length first
/* How much of midiOut the last block handed the worklet, which it read as the
   call returned: only that much is let go at the next block's top. Until 15
   Nov the whole list was emptied there, so a message sent from a control's
   handler - applied between blocks, after the worklet had read the list -
   was lost before any block could carry it (a Stop's panic waited for the
   next step for that reason). */
std::size_t midiOutTaken = 0;
// Eight lanes of a block: the heard pair, then the picture's six (a pair, two, or the band split's four).
constexpr std::size_t kBrainLanes = 2 + scope::Instrument::kRingLanes;
std::vector<float> brainLanes;
std::size_t brainLength = 0;
// Six of a block: the input's lanes, of which the instrument reads left and right.
std::vector<float> brainInput;

std::string brainAscii(std::size_t from) { return scope::utf16To8(brainIn.substr(std::min(from, brainIn.size()))); }
}  // namespace

EXPORT(brain_text) char16_t* brainText(int units) {
  brainIn.resize(static_cast<std::size_t>(units));
  return brainIn.data();
}

// Made at a rate and a block size, loaded with the setup code in the text as
// the plugin loads the preset it opens on. One when the code read; nought
// when it did not, and the instrument is made on the defaults.
EXPORT(brain_make) int brainMake(double rate, int block) {
  instrument = std::make_unique<scope::Instrument>();
  instrument->hooks.midiOut = [](const std::uint8_t* bytes, int length, int) {
    midiOut.push_back(static_cast<std::uint8_t>(length));
    midiOut.insert(midiOut.end(), bytes, bytes + length);
  };
  midiIn.clear(); midiLengths.clear(); midiTimes.clear(); midiOut.clear();
  auto setup = scope::Instrument::setup(brainAscii(0));
  instrument->prepare(rate, block, setup ? *setup->setup : scope::Json::object());
  /* What making it sent (the MIDI out's All Notes Off as its port is chosen)
     is let go, as it always was: the page's own port menu sends its own panic
     when a port is chosen, and a page that opens should not send one unasked. */
  midiOut.clear(); midiOutTaken = 0;
  return setup ? 1 : 0;
}

// A slider: its id in the first `idUnits` of the text, the value the browser holds after.
EXPORT(brain_slider) int brainSlider(int idUnits) {
  const auto command = scope::Instrument::slider(scope::utf16To8(brainIn.substr(0, static_cast<std::size_t>(idUnits))),
                                                 brainIn.substr(static_cast<std::size_t>(idUnits)));
  if (command) instrument->apply(*command);
  return command ? 1 : 0;
}
// A setup, as a code.
EXPORT(brain_setup) int brainSetup() {
  const auto command = scope::Instrument::setup(brainAscii(0));
  if (command) instrument->apply(*command);
  return command ? 1 : 0;
}
// A menu, a switch or a text box: its id in the first `idUnits`, then for
// `kind` nought its value as text, one a switch off and two a switch on.
EXPORT(brain_control) void brainControl(int idUnits, int kind) {
  const std::string id = scope::utf16To8(brainIn.substr(0, static_cast<std::size_t>(idUnits)));
  instrument->apply(scope::Instrument::control(id, kind == 0 ? scope::Json::string(brainIn.substr(static_cast<std::size_t>(idUnits)))
                                                             : scope::Json::boolean(kind == 2)));
}
EXPORT(brain_click) void brainClick() { instrument->apply(scope::Instrument::click(brainAscii(0))); }
EXPORT(brain_routings) void brainRoutings() { instrument->apply(scope::Instrument::routings(brainAscii(0))); }
EXPORT(brain_fade) int brainFade() {
  const auto command = scope::Instrument::fade(brainAscii(0));
  if (command) instrument->apply(*command);
  return command ? 1 : 0;
}

// One MIDI message, of one to three bytes, for the top of the next block, and
// when it came in the audio context's milliseconds, or below nought.
EXPORT(brain_midi) void brainMidi(int a, int b, int c, int length, double at) {
  const std::uint8_t bytes[3] = { static_cast<std::uint8_t>(a), static_cast<std::uint8_t>(b), static_cast<std::uint8_t>(c) };
  const std::size_t n = static_cast<std::size_t>(std::clamp(length, 1, 3));
  midiIn.insert(midiIn.end(), bytes, bytes + n);
  midiLengths.push_back(n);
  midiTimes.push_back(at >= 0 ? at : -1);
}

// The audio context's time of the next block's first frame, in milliseconds.
EXPORT(brain_now) void brainNow(double ms) { blockAt = ms; }

EXPORT(brain_lanes) float* brainLanesAt(int n) {
  brainLength = static_cast<std::size_t>(n);
  if (brainLanes.size() < kBrainLanes * brainLength) brainLanes.resize(kBrainLanes * brainLength);
  return brainLanes.data();
}

// Where a block's input goes, six lanes of n.
EXPORT(brain_input) float* brainInputAt(int n) {
  const std::size_t most = scope::Instrument::kRingLanes * static_cast<std::size_t>(n);
  if (brainInput.size() < most) brainInput.resize(most);
  return brainInput.data();
}

// One block of n frames: the heard pair into lanes 0 and 1, the picture's six
// into 2 to 7; with `given` lanes of input - one a mono input, two a pair;
// a rack's more were read until P5 cut the rack. Returns how many bytes of MIDI went out, each message its
// length and then its bytes, read with brain_midi_out.
EXPORT(brain_block) int brainBlock(int n, int given) {
  const std::size_t frames = static_cast<std::size_t>(n);
  if (brainLanes.size() < kBrainLanes * frames) brainLanes.resize(kBrainLanes * frames);
  brainLength = frames;
  midiEvents.clear();
  std::size_t at = 0;
  for (std::size_t i = 0; i < midiLengths.size(); ++i) {
    double early = 0;
    if (blockAt >= 0 && midiTimes[i] >= 0) {
      const double late = blockAt - midiTimes[i];
      if (earliest < 0 || late < earliest || blockAt - earliestAt > 1000) earliest = late;
      earliestAt = blockAt;
      early = std::clamp(late - earliest, 0.0, kMostEarlyMs);
    }
    midiEvents.push_back({ 0, midiIn.data() + at, midiLengths[i], early });
    at += midiLengths[i];
  }
  midiOut.erase(midiOut.begin(), midiOut.begin() + static_cast<std::ptrdiff_t>(std::min(midiOutTaken, midiOut.size())));
  float* lanes = brainLanes.data();
  const int count = std::clamp(given, 0, scope::Instrument::kRingLanes);
  if (brainInput.size() < scope::Instrument::kRingLanes * frames) brainInput.resize(scope::Instrument::kRingLanes * frames);
  const scope::Instrument::Input input { brainInput.data(), count >= 2 ? brainInput.data() + frames : nullptr };
  instrument->block(lanes, lanes + frames, n, midiEvents.data(), midiEvents.size(), nullptr, nullptr, 0, count ? &input : nullptr);
  for (int c = 0; c < scope::Instrument::kRingLanes; ++c)
    instrument->latestLane(c, lanes + (2 + static_cast<std::size_t>(c)) * frames, frames);
  midiIn.clear(); midiLengths.clear(); midiTimes.clear();
  blockAt = -1;
  midiOutTaken = midiOut.size();
  return static_cast<int>(midiOut.size());
}
EXPORT(brain_midi_out) const std::uint8_t* brainMidiOut() { return midiOut.data(); }
// What the page reads off the generator, as scope_state gives it for the
// page's own: the envelope, whether it is gated, the budget, and six places
// where the drawing's readings were until G2 (kept so nothing after them
// moves, as in scope_state; the first two the envelope's stage and velocity
// since 11 Nov, for the Envelope card's dot) - for the meters and the readouts, which with
// the instrument playing had nothing to read and stood at nought. Then
// each oscillator's phase, held value and value, for the page's picture to
// be moved by the oscillators that move the sound rather than by copies of
// its own, started at another moment and never in step. Last, each layer's
// picture (P6): whether the layers have their own, then for A and for B the
// raw coverage and change and the stage's three reads and its hold - which
// the page cannot see otherwise, the instrument's grids being its own - and
// whose sound each picture moves, nought for A, one for B, two for both.
std::vector<double> brainRead;
std::array<const void*, 2> scanSeen {};
std::array<double, 2> scanStamp {};
std::array<double, 128> scanThumb {};
EXPORT(brain_readings) double* brainReadings() {
  const auto& g = instrument->generator();
  const auto& b = g.budget();
  brainRead.assign({ g.envelope(), g.gated() ? 1.0 : 0.0, b.units,
                     static_cast<double>(b.asked[0]), static_cast<double>(b.asked[1]), static_cast<double>(b.unison[0]),
                     static_cast<double>(b.unison[1]), static_cast<double>(b.askedFactor), static_cast<double>(b.factor),
                     static_cast<double>(b.silenced), scope::Generator::kVoiceBudget,
                     static_cast<double>(g.envelopeStage()), g.envelopeVelocity(),
                     // Each note (30 Nov) in two of the noughts: asked, and stepped down by the governor.
                     b.eachAsked ? 1.0 : 0.0, b.eachLate ? 1.0 : 0.0,
                     // And Orbit's bank stepped down to four (1 Dec), in the next.
                     b.orbitThin ? 1.0 : 0.0, 0 });
  for (const auto& o : instrument->lfos()) brainRead.insert(brainRead.end(), { o.phase, o.held, o.value });
  const auto& layers = instrument->layerPictures();
  brainRead.push_back(layers.live() ? 1.0 : 0.0);
  for (int l = 0; l < 2; l++) {
    const auto& raw = layers.pictures(l).raw();
    const auto& st = layers.stage(l);
    brainRead.insert(brainRead.end(), { raw.cover, raw.change, st.glow(), st.motion(), st.memory(), st.hold() });
  }
  for (const auto& m : layers.moves) brainRead.push_back(m == "A" ? 0 : m == "B" ? 1 : 2);
  /* Last, the loop overlay's (P8f): each picture's Scan path - whether it
     has one, its centre and radius in fractions of the grid - then each
     layer's pictures read (A as 1, B as 2) and its read-head, then a stamp
     for each layer's playing table that moves when the table does, so the
     page asks for the table's points (brain_scan_table) only then. */
  const auto& sc = instrument->scan();
  for (const auto& p : sc.paths) {
    if (p) brainRead.insert(brainRead.end(), { 1.0, p->cx, p->cy, p->r });
    else brainRead.insert(brainRead.end(), { 0.0, 0.0, 0.0, 0.0 });
  }
  for (int l = 0; l < 2; l++) brainRead.insert(brainRead.end(), { static_cast<double>(sc.reads[static_cast<std::size_t>(l)]), g.scanHead(l) });
  for (int l = 0; l < 2; l++) {
    const void* now = g.scanNext(l);
    if (now != scanSeen[static_cast<std::size_t>(l)]) { scanSeen[static_cast<std::size_t>(l)] = now; scanStamp[static_cast<std::size_t>(l)] += 1; }
    brainRead.push_back(scanStamp[static_cast<std::size_t>(l)]);
  }
  /* And since 5a the instrument's clock and its limiter (Instrument::
     clockServed): each oscillator's rate, the tempo in force and the
     slider's, where it comes from, whether the bar runs and where it is, the
     score's on, column and steps; then the limiter's reduction and what the
     meter is handed. */
  for (const double v : instrument->clockServed()) brainRead.push_back(v);
  /* And the instrument's own picture meter (5a), the shared picture's: its
     verdict (nought listening, one settled, two cycling, three wandering,
     four running away), its change this frame, and the change as the eye
     sees it at the verdict's rate - for the face's verdict, and harmonytest. */
  /* Since 5b the rest of what the face shows of the instrument's picture
     (Instrument::faceServed), the meter's three first, where 5a put them:
     the photocell, the shared stage's reads and hold, the picture's
     sources, the offsets on the screen's own destinations and the figures
     laid out - the same numbers the plugin serves its page in lfos.bin. */
  for (const double v : instrument->faceServed()) brainRead.push_back(v);
  // Last, the drawn envelopes' places (18 Nov, Instrument::envelopePlaces), so nothing before them moves.
  for (const double v : instrument->envelopePlaces()) brainRead.push_back(v);
  // And each LFO's drawn levels this pass (19 Nov, Instrument::lfoLevels), after them for the same reason.
  for (const double v : instrument->lfoLevels()) brainRead.push_back(v);
  // And after them each hand's newest note's velocity (23 Nov, Instrument::envelopeStruck), for the filter's sweep.
  for (const double v : instrument->envelopeStruck()) brainRead.push_back(v);
  return brainRead.data();
}
/* The table layer `layer`'s voice is playing - the one it fades to at each
   tick, the newest - as every fourth point of its richest level, 128 for the
   overlay's thumbnail; all nought when it has none yet. */
EXPORT(brain_scan_table) double* brainScanTable(int layer) {
  const scope::CycleTables* t = instrument->generator().scanNext(layer == 1 ? 1 : 0);
  for (std::size_t i = 0; i < scanThumb.size(); i++)
    scanThumb[i] = t && !t->levels.empty() && t->levels[0].size() >= 4 * scanThumb.size() ? t->levels[0][4 * i] : 0;
  return scanThumb.data();
}
/* The picture's grid and the fade's gains, as the plugin serves them to its
   page (Instrument::gridServed, fadeServed; 5b's second half): the grid's
   cells into a copy the page views, the fade's lines into a text of their
   own, apart from the state's, and their length. */
std::array<float, scope::Instrument::kGridServed> gridCopy {};
std::array<char, scope::Instrument::kFadeText> fadeCopy {};
EXPORT(brain_grid) float* brainGrid() { instrument->gridServed(gridCopy.data()); return gridCopy.data(); }
EXPORT(brain_fade_gains) int brainFadeGains() { return static_cast<int>(instrument->fadeServed(fadeCopy.data(), fadeCopy.size())); }
EXPORT(brain_fade_gains_out) const char* brainFadeGainsOut() { return fadeCopy.data(); }
/* The painting (step 2), as the plugin serves it to its page: whether the
   core is painting; the strokes laid since the count the page last had
   (Instrument::paintServed), kStampFloats floats a stamp, how many, and the count
   the first of them is; and the map, thickness then wetness, for a face that
   draws it plain. */
std::array<float, scope::Instrument::kPaintServed * scope::Instrument::kStampFloats> paintCopy {};
std::array<float, scope::Instrument::kPaintMapServed> paintMapCopy {};
double paintFrom = 0;
EXPORT(brain_painting) int brainPainting() { return instrument->painting() ? 1 : 0; }
EXPORT(brain_paint_count) double brainPaintCount() { return static_cast<double>(instrument->paintCount()); }
EXPORT(brain_paint) int brainPaint(double since) {
  std::uint64_t from = 0;
  const std::size_t n = instrument->paintServed(since > 0 ? static_cast<std::uint64_t>(since) : 0, paintCopy.data(),
                                                scope::Instrument::kPaintServed, from);
  paintFrom = static_cast<double>(from);
  return static_cast<int>(n);
}
// The brush's base width, internal (paint-width): for the cost of each width as WebAssembly, and nothing stores it.
EXPORT(brain_paint_width) void brainPaintWidth(double width) { instrument->setPaintWidth(width); }
EXPORT(brain_paint_from) double brainPaintFrom() { return paintFrom; }
EXPORT(brain_paint_stamps) float* brainPaintStamps() { return paintCopy.data(); }
EXPORT(brain_paint_map) float* brainPaintMap() { instrument->paintMapServed(paintMapCopy.data()); return paintMapCopy.data(); }

// How many lanes the picture has now: two, or four.
EXPORT(brain_picture_lanes) int brainPictureLanes() { return instrument->pictureLanes(); }

// The state for the page, when it has changed: the code into the out text and
// its length, the instrument told it is published; or -1, unchanged.
EXPORT(brain_state) int brainState() {
  if (!instrument->changed()) return -1;
  const std::string code = instrument->stateCode();
  brainOut.assign(code.begin(), code.end());
  instrument->published();
  return static_cast<int>(brainOut.size());
}
EXPORT(brain_out) const char16_t* brainOutText() { return brainOut.data(); }
// How many of the state's changes came from the host rather than the page.
EXPORT(brain_version) int brainVersion() { return instrument->hostVersion(); }
