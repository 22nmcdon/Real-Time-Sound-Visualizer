// The plugin's shell, run without a host or a web view: notes in, the core's
// generator's sound out, the page served, and the picture the page will draw
// carrying what was played. It prints PASS and FAIL lines in the house
// format and exits non-zero on a failure, like the web suite.
#include <chrono>
#include <sstream>
#include <fstream>
#include <algorithm>
#include <array>
#include <atomic>
#include <thread>
#include <cmath>
#include <functional>
#include <memory>
#include <optional>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <string>
#include <tuple>
#include <vector>

#include <new>

#include "../src/PluginEditor.h"
#include "../src/PluginProcessor.h"
#include "BinaryData.h"

/* Every operator new on a thread that has asked to be counted (G8): the
   audio thread's blocks, here the test's own thread around processBlock. The
   web view's threads, the face's, never ask. Memory comes from malloc, so
   free is the matching release; GCC, seeing the library's news inlined past
   this, calls the pairing mismatched when it is not. */
#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC diagnostic ignored "-Wmismatched-new-delete"
#endif
namespace {
std::atomic<long> blockAllocations { 0 };
thread_local bool countingBlocks = false;
/* And every allocation by any route (A3), for the checks that say so: the
   plain operator new above, and the aligned, nothrow and array forms, and
   malloc, calloc, realloc and the aligned C allocators themselves, which the
   plain count never saw - a container with an over-aligned type, or a C
   library underneath, allocated unseen. `blockAllocations` stays as it was,
   for the checks written against it. The C allocators are counted where the
   C library lets a program put its own in front (glibc: Linux); on macOS
   they are not, which the counted checks say in their detail. */
std::atomic<long> strictAllocations { 0 };
/* And every release, where the C library lets a program see them (glibc):
   a tree freed on the audio thread waits on the allocator's lock as one made
   there does, so the A3 checks count frees too. */
std::atomic<long> strictFrees { 0 };
#if defined(__GLIBC__)
constexpr bool kCountsMalloc = true;
#else
constexpr bool kCountsMalloc = false;
#endif
}  // namespace
#if defined(__GLIBC__)
extern "C" {
void* __libc_malloc(std::size_t);
void* __libc_calloc(std::size_t, std::size_t);
void* __libc_realloc(void*, std::size_t);
void* __libc_memalign(std::size_t, std::size_t);
void __libc_free(void*);
void free(void* p) { if (p && countingBlocks) strictFrees++; __libc_free(p); }
void* malloc(std::size_t n) { if (countingBlocks) strictAllocations++; return __libc_malloc(n); }
void* calloc(std::size_t n, std::size_t k) { if (countingBlocks) strictAllocations++; return __libc_calloc(n, k); }
void* realloc(void* p, std::size_t n) { if (countingBlocks) strictAllocations++; return __libc_realloc(p, n); }
void* memalign(std::size_t a, std::size_t n) { if (countingBlocks) strictAllocations++; return __libc_memalign(a, n); }
void* aligned_alloc(std::size_t a, std::size_t n) { if (countingBlocks) strictAllocations++; return __libc_memalign(a, n); }
int posix_memalign(void** out, std::size_t a, std::size_t n) {
  if (countingBlocks) strictAllocations++;
  void* p = __libc_memalign(a, n);
  if (!p) return 12;  // ENOMEM
  *out = p;
  return 0;
}
}
// The plain operator new's malloc, uncounted by the C allocator's count: it counts itself, once, in both.
static void* rawMalloc(std::size_t n) { return __libc_malloc(n); }
static void* rawAligned(std::size_t a, std::size_t n) { return __libc_memalign(a, n); }
#else
static void* rawMalloc(std::size_t n) { return std::malloc(n); }
static void* rawAligned(std::size_t a, std::size_t n) {
  void* p = nullptr;
  return posix_memalign(&p, a < sizeof(void*) ? sizeof(void*) : a, n) == 0 ? p : nullptr;
}
#endif
void* operator new(std::size_t size) {
  if (countingBlocks) { blockAllocations++; strictAllocations++; }
  if (void* p = rawMalloc(size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new[](std::size_t size) {
  if (countingBlocks) strictAllocations++;
  if (void* p = rawMalloc(size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new(std::size_t size, const std::nothrow_t&) noexcept {
  if (countingBlocks) strictAllocations++;
  return rawMalloc(size ? size : 1);
}
void* operator new[](std::size_t size, const std::nothrow_t&) noexcept {
  if (countingBlocks) strictAllocations++;
  return rawMalloc(size ? size : 1);
}
void* operator new(std::size_t size, std::align_val_t a) {
  if (countingBlocks) strictAllocations++;
  if (void* p = rawAligned(static_cast<std::size_t>(a), size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new[](std::size_t size, std::align_val_t a) {
  if (countingBlocks) strictAllocations++;
  if (void* p = rawAligned(static_cast<std::size_t>(a), size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new(std::size_t size, std::align_val_t a, const std::nothrow_t&) noexcept {
  if (countingBlocks) strictAllocations++;
  return rawAligned(static_cast<std::size_t>(a), size ? size : 1);
}
void* operator new[](std::size_t size, std::align_val_t a, const std::nothrow_t&) noexcept {
  if (countingBlocks) strictAllocations++;
  return rawAligned(static_cast<std::size_t>(a), size ? size : 1);
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }
void operator delete(void* p, const std::nothrow_t&) noexcept { std::free(p); }
void operator delete[](void* p, const std::nothrow_t&) noexcept { std::free(p); }
void operator delete(void* p, std::align_val_t) noexcept { std::free(p); }
void operator delete[](void* p, std::align_val_t) noexcept { std::free(p); }
void operator delete(void* p, std::size_t, std::align_val_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t, std::align_val_t) noexcept { std::free(p); }

namespace {
int failures = 0;
void check(const std::string& name, bool ok, const std::string& detail = {}) {
  std::printf("  %s  %s%s%s\n", ok ? "PASS" : "FAIL", name.c_str(), detail.empty() ? "" : "   ", detail.c_str());
  if (!ok) ++failures;
}
std::string num(double v) { char b[64]; std::snprintf(b, sizeof b, "%.6g", v); return b; }
std::string exact(double v) { char b[64]; std::snprintf(b, sizeof b, "%.12g", v); return b; }
/* The picture stage at nought (P3), as the page's Picture slider sets it. A
   check that holds the plugin to the core's generator, keyboard or matrix by
   themselves - references that draw no picture - or that wants a silence or
   an input passed through untouched, takes the stage out, as it would take
   out any routing its reference does not make. The stage, which is on in
   everything the plugin plays, has its own checks under the picture. */
/* The instrument as a reference renders it: the picture stage at nought, and
   since 5a its limiter off (the harness's `limiter` control, which nothing on
   the page sends), since the references are the core's generator, keyboard
   and matrix, which end before it. What the limiter does is parity's, and the
   loop's renders hold the plugin's output under full scale. */
void unlimited(ScopeProcessor& p) { p.pageControl("limiter", scope::Json::string(std::string_view("0"))); }
void unstaged(ScopeProcessor& p) { p.pageSlider("pictureAmount", u"0"); unlimited(p); }

/* The preset library as it stood before P8g, 268 presets kept whole as a
   corpus of real setups (core/tests/scenarios/library-p8f.json, which parity
   and the page's suites read too). P8g cut the bank to eleven, and nearly
   every preset this file opened on by name went with the rest; a name the
   bank no longer has opens the plugin on its boot preset, silently, which is
   how three checks once went on passing over the wrong sound (P8d). So each
   check opens on the setup it was written against, from here, however the
   bank changes after. A name not in the corpus stops the test, since going on
   would be that silent fallback again. */
const scope::Json* corpusFind(const char* name) {
  static const scope::Json library = [] {
    std::string text;
    if (std::FILE* f = std::fopen(SCOPE_CORPUS, "rb")) {
      char buf[65536];
      for (std::size_t n; (n = std::fread(buf, 1, sizeof buf, f)) > 0;) text.append(buf, n);
      std::fclose(f);
    }
    auto parsed = scope::jsonParse(scope::utf8To16(text));
    if (!parsed) return scope::Json::array();
    /* The corpus is in the names of its day; since the free rack's R1 each
       setup is brought up to version 17 by the pass, as a code of that day is,
       so the instrument reads the instances' names every check here meant. */
    for (auto& section : parsed->a)
      for (auto& entry : section.a[1].a) scope::migrateRack16(entry.a[1]);
    return *parsed;
  }();
  for (const auto& section : library.a)
    for (const auto& entry : section.a[1].a)
      if (scope::utf16To8(entry.a[0].s) == name) return &entry.a[1];
  return nullptr;
}
const scope::Json& corpusSetup(const char* name) {
  if (const scope::Json* found = corpusFind(name)) return *found;
  std::fprintf(stderr, "no preset called \"%s\" in the old library at %s\n", name, SCOPE_CORPUS);
  std::exit(2);
}
// The same, written out for SCOPE_PRESET, which takes a setup as JSON.
// A setup in today's names brought up to version 17 by the free rack's pass (R1), as the page's codec brings its snapshot.
scope::Json migrated16(scope::Json s) { scope::migrateRack16(s); return s; }
std::string corpusText(const char* name) { return scope::utf16To8(scope::jsonStringify(corpusSetup(name))); }
/* What a check that asks for no preset opens on. The plugin opens on the base
   since P8h, a plain still sine; every check here that names nothing was
   written against it opening on Harmonic tone - the defaults and a timebase,
   which the references built from a bare core also start from - so that is
   what SCOPE_PRESET says between the checks that name something else. The
   base itself has a check of its own, which clears it. */
void oldBoot() { setenv("SCOPE_PRESET", corpusText("Harmonic tone").c_str(), 1); }

/* What a host hears of the parameters, as its wrapper does: each change
   gesture's begin (b) and end (e) and each value (v), with the parameter's
   index, in order. Called on whatever thread moves them; here that is the
   test's own. */
struct Heard final : juce::AudioProcessorListener {
  struct Event { char kind; int index; float value; };
  std::vector<Event> events;
  void audioProcessorParameterChanged(juce::AudioProcessor*, int index, float value) override { events.push_back({ 'v', index, value }); }
  void audioProcessorChanged(juce::AudioProcessor*, const ChangeDetails&) override {}
  void audioProcessorParameterChangeGestureBegin(juce::AudioProcessor*, int index) override { events.push_back({ 'b', index, 0 }); }
  void audioProcessorParameterChangeGestureEnd(juce::AudioProcessor*, int index) override { events.push_back({ 'e', index, 0 }); }
  // One parameter's events as letters, "b v v e"; every event's kinds; and all of it, for a failure's detail.
  std::string only(int index) const {
    std::string out;
    for (const auto& e : events) if (e.index == index) out += (out.empty() ? "" : " ") + std::string(1, e.kind);
    return out;
  }
  std::string kinds() const {
    std::string out;
    for (const auto& e : events) out += (out.empty() ? "" : " ") + std::string(1, e.kind);
    return out;
  }
  std::string said() const {
    std::string out;
    for (const auto& e : events) out += std::string(1, e.kind) + std::to_string(e.index) + " ";
    return out.empty() ? "nothing" : out;
  }
  // One gesture and values only inside it: a begin, at least one value, an end, nothing after.
  static bool shaped(const std::string& letters) {
    if (letters.size() < 5 || letters.compare(0, 2, "b ") != 0 || letters.compare(letters.size() - 2, 2, " e") != 0) return false;
    const std::string inside = letters.substr(2, letters.size() - 4);
    return inside.find_first_not_of("v ") == std::string::npos;
  }
  // Every gesture closed and none inside another: begins and ends alternate, ending on an end; how many there were.
  static int balanced(const std::string& letters) {
    int open = 0, count = 0;
    for (const char c : letters) {
      if (c == 'b') { if (open) return -1; open = 1; ++count; }
      if (c == 'e') { if (!open) return -1; open = 0; }
    }
    return open ? -1 : count;
  }
};
}  // namespace

int main() {
  /* A line at a time: under xvfb-run stdout is a pipe, fully buffered, and the
     web view's child processes inherited what was still in the buffer and
     printed it again when they went - each face section's lines two or three
     times over, which made a count of the checks a count of the repeats. */
  std::setvbuf(stdout, nullptr, _IOLBF, 0);
  juce::ScopedJuceInitialiser_GUI juce;
  oldBoot();
  constexpr double rate = 48000;
  constexpr int block = 512;
  /* The instrument's own step, whatever the host's block (6 Nov): what a
     reference writes out as the plugin's once-a-frame work happens every
     `step` frames, not every `block`. */
  constexpr int step = scope::Instrument::kStepFrames;
  ScopeProcessor processor;
  processor.prepareToPlay(rate, block);
  unstaged(processor);

  // Two seconds: a note struck at sample 100 of the first block, let go at one second.
  const int total = static_cast<int>(rate * 2);
  std::vector<float> out, outR;
  out.reserve(static_cast<std::size_t>(total));
  juce::AudioBuffer<float> buffer(2, block);
  /* The picture is taken mid-note, while the note is playing. Taken at the end
     it was silence after the release, which reads the same in any order, and
     a snapshot handed over newest first passed as oldest first. */
  std::vector<float> midNote;
  std::size_t midNoteEnd = 0;
  for (int start = 0; start < total; start += block) {
    buffer.clear();
    juce::MidiBuffer midi;
    if (start == 0) midi.addEvent(juce::MidiMessage::noteOn(1, 69, 1.0f), 100);
    if (start <= rate && rate < start + block) midi.addEvent(juce::MidiMessage::noteOff(1, 69), static_cast<int>(rate) - start);
    processor.processBlock(buffer, midi);
    for (int i = 0; i < block && start + i < total; ++i) {
      out.push_back(buffer.getSample(0, i));
      outR.push_back(buffer.getSample(1, i));
    }
    if (midNote.empty() && start + block >= static_cast<int>(rate / 2)) {
      const auto served = scopeResource("/picture.bin", processor);
      if (served) {
        midNote.resize(served->data.size() / sizeof(float));
        std::memcpy(midNote.data(), served->data.data(), midNote.size() * sizeof(float));
      }
      midNoteEnd = out.size();
    }
  }

  std::printf("\n--- sound ---\n");
  /* The generator by itself, told what the host told the plugin, at the same
     samples: what the plugin plays has to be this, exactly. The engine is
     held to the page by core/tests/core_tests.py; this holds the plugin's own
     part - events at their own sample, the heard pair to the speakers and
     the picture pair to the page. `reference(101)` is the null: the note a
     sample late, which a plugin that moved events to the block's top, or
     anywhere else, could not tell from right. */
  const auto reference = [&](int on) {
    std::vector<scope::Lfo> lfos(2);
    lfos[0].rate = 0.2; lfos[0].depth = 0.5; lfos[1].rate = 0.5; lfos[1].depth = 0.3;
    scope::Generator core(rate, scope::slot::Used, lfos);
    // At its Output and Width, not gliding to them, as the instrument opens (G7; the Width at fifty since 17 Nov).
    core.settleOutput();
    core.setGated(true);
    std::vector<float> heardL(static_cast<std::size_t>(total)), heardR(heardL), picL(heardL), picR(heardL);
    int done = 0;
    const auto run = [&](int to) {
      core.block(picL.data() + done, picR.data() + done, to - done, heardL.data() + done, heardR.data() + done);
      done = to;
    };
    run(on); core.set("freq", juce::MidiMessage::getMidiNoteInHertz(69)); core.gate(true, 1.0);
    run(static_cast<int>(rate)); core.gate(false, 0);
    run(total);
    return std::array<std::vector<float>, 4> { heardL, heardR, picL, picR };
  };
  const auto expected = reference(100), late = reference(101);
  double off = 0, offLate = 0, before = 0, held = 0, tail = 0;
  for (std::size_t i = 0; i < out.size(); ++i) {
    off = std::fmax(off, std::fabs(out[i] - expected[0][i]) + std::fabs(outR[i] - expected[1][i]));
    offLate = std::fmax(offLate, std::fabs(out[i] - late[0][i]));
  }
  for (int i = 0; i < 100; ++i) before = std::fmax(before, std::fabs(out[static_cast<std::size_t>(i)]));
  for (int i = 24000; i < 26000; ++i) held = std::fmax(held, std::fabs(out[static_cast<std::size_t>(i)]));
  for (int i = total - 2000; i < total; ++i) tail = std::fmax(tail, std::fabs(out[static_cast<std::size_t>(i)]));
  check("the plugin plays the core's generator, sample for sample, told at the note's own sample",
        off == 0 && offLate > 1e-3, "off by " + num(off) + "; a sample late would be off by " + num(offLate));
  check("silent until the note, sounding while it is held, and silent once its release is over",
        before == 0 && held > 0.3 && tail == 0, num(before) + ", " + num(held) + ", " + num(tail));

  /* Two keys, the second struck mid-block in another block, and released two
     ways: a note-on at velocity nought, which is how most keyboards send a
     release, and a note-off. The plugin hands the host's bytes to the core's
     keyboard; the reference tells a keyboard and a generator the same notes
     by name, at the same samples, with a release where the plugin got a
     velocity of nought - so the byte path is what is being held. */
  struct Played { std::vector<float> l, r; };
  const auto playDyad = [&](int second, bool routed = false, const char* preset = nullptr, bool morphed = false) {
    ScopeProcessor p;
    if (preset) setenv("SCOPE_PRESET", corpusText(preset).c_str(), 1);
    p.prepareToPlay(rate, block);
    oldBoot();
    unstaged(p);
    if (routed) { p.matrix().add("lfo1", "gen.freq", 0.5); p.matrix().add("midi.key", "gen.amp", 0.6); }
    if (morphed) {
      p.moveSlider("amp", 20); p.storeMorph(false);
      p.moveSlider("amp", 120); p.moveSlider("dl1-mix", 60); p.storeMorph(true);
      p.matrix().add("lfo1", "morph.pos", -1);
    }
    Played got;
    juce::AudioBuffer<float> buf(2, block);
    for (int start = 0; start < total; start += block) {
      buf.clear();
      juce::MidiBuffer m;
      const auto at = [&](int sample, const juce::MidiMessage& msg) {
        if (sample >= start && sample < start + block) m.addEvent(msg, sample - start);
      };
      at(100, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)));
      at(second, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)));
      at(40000, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(0)));
      at(static_cast<int>(rate), juce::MidiMessage::noteOff(1, 57));
      p.processBlock(buf, m);
      for (int i = 0; i < block && start + i < total; ++i) { got.l.push_back(buf.getSample(0, i)); got.r.push_back(buf.getSample(1, i)); }
    }
    return got;
  };
  const auto dyadReference = [&](int second, bool routed = false, const char* preset = nullptr, bool morphed = false,
                                 bool noTables = false) {
    std::vector<scope::Lfo> lfos(2);
    lfos[0].rate = 0.2; lfos[0].depth = 0.5; lfos[1].rate = 0.5; lfos[1].depth = 0.3;
    scope::Generator core(rate, scope::slot::Used, lfos);
    scope::GeneratorNotes notes(core);
    scope::Keyboard keys(notes);
    scope::Matrix matrix;
    scope::CoreSources sources(matrix, core, lfos, keys);
    scope::Brain brain;
    scope::BrainSources brainSources(matrix, brain);
    keys.setPresent(true);
    if (preset) scope::restoreSetup(corpusSetup(preset), brain, core, keys, matrix, lfos);
    if (noTables) { core.setCycle(nullptr); core.setWavetable(nullptr); }  // what the core played before the cycles
    if (routed) { matrix.add("lfo1", "gen.freq", 0.5); matrix.add("midi.key", "gen.amp", 0.6); }
    if (morphed) {
      scope::moveSlider("amp", u"20", brain, core, keys, lfos); scope::morphStore(brain, false);
      scope::moveSlider("amp", u"120", brain, core, keys, lfos); scope::moveSlider("dl1-mix", u"60", brain, core, keys, lfos);
      scope::morphStore(brain, true);
      matrix.add("lfo1", "morph.pos", -1);
    }
    // At its Output and Width, not gliding to them, as the instrument opens (G7; the Width at fifty since 17 Nov).
    core.settleOutput();
    keys.frame();
    std::vector<float> l(static_cast<std::size_t>(total)), r(l), pl(l), pr(l);
    int done = 0;
    // Each step: the keyboard's frame, the matrix's, and the routes held
    // across the step - as the plugin is meant to do it, written out.
    const auto top = [&] {
      keys.frame();
      matrix.setLayered(keys.layersOn());
      matrix.setStrikes(keys.strikes());
      matrix.frame(done * 1000.0 / rate);
      scope::morphStep(brain, core, keys, lfos);
      core.setRoutes(matrix.routes(done * 1000.0 / rate));
    };
    /* A step's work comes before anything at its first sample, as the
       plugin does it: run up to a note that falls on a step's top and the
       step is begun before the note is told. */
    int topped = -1;
    const auto run = [&](int to) {
      while (done < to) {
        if (done % step == 0 && topped != done) { top(); topped = done; }
        const int end = std::min(to, (done / step + 1) * step);
        core.block(pl.data() + done, pr.data() + done, end - done, l.data() + done, r.data() + done);
        done = end;
      }
      if (done % step == 0 && topped != done && done < total) { top(); topped = done; }
    };
    run(100); keys.noteOn(57, 100);
    run(second); keys.noteOn(64, 90);
    run(40000); keys.noteOff(64);
    run(static_cast<int>(rate)); keys.noteOff(57);
    run(total);
    return std::array<std::vector<float>, 4> { l, r, pl, pr };
  };
  const Played dyad = playDyad(1300);
  const auto dyadWant = dyadReference(1300), dyadLate = dyadReference(1301);
  double dyadOff = 0, dyadOffLate = 0;
  for (std::size_t i = 0; i < dyad.l.size(); ++i) {
    dyadOff = std::fmax(dyadOff, std::fabs(dyad.l[i] - dyadWant[0][i]) + std::fabs(dyad.r[i] - dyadWant[1][i]));
    dyadOffLate = std::fmax(dyadOffLate, std::fabs(dyad.l[i] - dyadLate[0][i]) + std::fabs(dyad.r[i] - dyadLate[1][i]));
  }
  /* The null's margin was 1e-3 until 16 Nov: a change of interval now starts
     the dyad's two phases in step (option A), so a key a sample late moves
     the sound less than it did (8e-4); it is still told apart, by far. */
  check("two keys through the plugin are the core's keyboard playing its generator, a velocity of nought a release",
        dyadOff == 0 && dyadOffLate > 1e-4, "off by " + num(dyadOff) + "; the second key a sample late would be off by " + num(dyadOffLate));
  /* With routings: the matrix's routes reach the generator at the top of each
     block, an LFO on the pitch and the key's velocity ducking the level. The
     same notes with no routings are the null - the routes have to be heard. */
  const Played routed = playDyad(1300, true);
  const auto routedWant = dyadReference(1300, true);
  double routedOff = 0, unrouted = 0;
  for (std::size_t i = 0; i < routed.l.size(); ++i) {
    routedOff = std::fmax(routedOff, std::fabs(routed.l[i] - routedWant[0][i]) + std::fabs(routed.r[i] - routedWant[1][i]));
    unrouted = std::fmax(unrouted, std::fabs(routed.l[i] - dyadWant[0][i]));
  }
  check("routed, the plugin is the core's matrix compiling routes for its generator a block at a time",
        routedOff == 0 && unrouted > 0.05, "off by " + num(routedOff) + "; the same notes unrouted differ by " + num(unrouted));

  /* The morph, swept by an LFO through the matrix: amp from 20 to 120 and the
     echo's mix in with it, B stored and LFO 1 pulling the fader back towards
     A. The plugin walks the sliders after the matrix every block; held to the
     core doing the same written out. The same ends with the fader left alone
     are the null - B the whole way, so the sweep has to be heard. */
  const Played morphed = playDyad(1300, false, nullptr, true);
  const auto morphedWant = dyadReference(1300, false, nullptr, true);
  const Played resting = [&] {
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    p.moveSlider("amp", 20); p.storeMorph(false);
    p.moveSlider("amp", 120); p.moveSlider("dl1-mix", 60); p.storeMorph(true);
    Played got;
    juce::AudioBuffer<float> buf(2, block);
    for (int start = 0; start < total; start += block) {
      buf.clear();
      juce::MidiBuffer m;
      const auto at = [&](int sample, const juce::MidiMessage& msg) {
        if (sample >= start && sample < start + block) m.addEvent(msg, sample - start);
      };
      at(100, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)));
      at(1300, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)));
      at(40000, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(0)));
      at(static_cast<int>(rate), juce::MidiMessage::noteOff(1, 57));
      p.processBlock(buf, m);
      for (int i = 0; i < block && start + i < total; ++i) { got.l.push_back(buf.getSample(0, i)); got.r.push_back(buf.getSample(1, i)); }
    }
    return got;
  }();
  double morphOff = 0, unswept = 0;
  for (std::size_t i = 0; i < morphed.l.size(); ++i) {
    morphOff = std::fmax(morphOff, std::fabs(morphed.l[i] - morphedWant[0][i]) + std::fabs(morphed.r[i] - morphedWant[1][i]));
    unswept = std::fmax(unswept, std::fabs(morphed.l[i] - resting.l[i]));
  }
  check("an LFO on the morph's fader walks the sliders in the plugin as the core walks them, block by block",
        morphOff == 0 && unswept > 0.05, "off by " + num(morphOff) + "; the fader left at B differs by " + num(unswept));

  /* The morph's ends stored as the editor stores them (14 Nov): its presses,
     pageClick("morphStoreA") and "morphStoreB", queued as the page's are,
     and then the host automating the Morph parameter with no editor open -
     the Level at 20 at A and 120 at B, so the fader at B is six times as
     loud as at A. Until then the ends lived in the page alone and the
     instrument was never given them: the null is the same presses left
     out, where the fader moves nothing. And kept with the project: the
     state saved after the stores, opened in a fresh plugin, slides the same,
     and the same state with its ends taken out (the bug's project) does
     not. */
  {
    const auto heardAt = [&](ScopeProcessor& p, double pos) {
      p.knob("morph")->setValueNotifyingHost(p.knob("morph")->convertTo0to1(pos));
      juce::AudioBuffer<float> buf(2, block);
      double sum = 0; int n = 0;
      for (int k = 0; k < 40; ++k) {
        juce::MidiBuffer none;
        buf.clear();
        p.processBlock(buf, none);
        if (k < 20) continue;
        for (int i = 0; i < block; ++i) { sum += buf.getSample(0, i) * buf.getSample(0, i); n++; }
      }
      return std::sqrt(sum / n);
    };
    const auto held = [&](ScopeProcessor& p) {
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
      p.processBlock(buf, m);
    };
    const auto stored = [&](ScopeProcessor& p, bool presses) {
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer none;
      p.pageSlider("amp", u"20"); if (presses) p.pageClick("morphStoreA");
      p.processBlock(buf, none);
      p.pageSlider("amp", u"120"); if (presses) p.pageClick("morphStoreB");
      p.processBlock(buf, none);
    };
    const auto slide = [&](ScopeProcessor& p) {
      const double a = heardAt(p, 0);
      const double b = heardAt(p, 100);
      return b / std::fmax(a, 1e-9); };
    ScopeProcessor sent;
    sent.prepareToPlay(rate, block);
    unstaged(sent);
    stored(sent, true);
    juce::MemoryBlock saved;
    sent.getStateInformation(saved);
    held(sent);
    const double sentSlide = slide(sent);
    ScopeProcessor unsent;
    unsent.prepareToPlay(rate, block);
    unstaged(unsent);
    stored(unsent, false);
    held(unsent);
    const double unsentSlide = slide(unsent);
    check("the ends stored by the editor's presses, the host's Morph moves the sound with no editor open: B six times A",
          sentSlide > 4 && sentSlide < 8, num(sentSlide));
    check("null: the same with the presses left out, the fader moves nothing", std::fabs(unsentSlide - 1) < 0.05, num(unsentSlide));
    const auto reopened = [&](const juce::MemoryBlock& state) {
      ScopeProcessor d;
      d.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
      d.prepareToPlay(rate, block);
      unstaged(d);
      held(d);
      return slide(d);
    };
    auto decoded = scope::decodeSetup(std::string_view(static_cast<const char*>(saved.getData()), saved.getSize()));
    const bool hadEnds = decoded.setup.get(u"morphA") != nullptr && decoded.setup.get(u"morphB") != nullptr;
    decoded.setup.erase(u"morphA");
    decoded.setup.erase(u"morphB");
    const auto stripped = scope::encodeSetup(decoded.setup);
    juce::MemoryBlock without;
    if (stripped) without.append(stripped->data(), stripped->size());
    const double keptSlide = reopened(saved), strippedSlide = reopened(without);
    check("and a project saved after the stores reopens with its ends: the Morph slides the same",
          hadEnds && keptSlide > 4 && keptSlide < 8, num(keptSlide));
    check("null: the same project with its ends taken out slides nothing", std::fabs(strippedSlide - 1) < 0.05, num(strippedSlide));
  }

  /* A preset by name, loaded in the plugin through the core's restore: "Wah",
     a ramp through a resonant filter an LFO sweeps. Held to the core told the
     same preset and the same notes directly; the same notes on the preset the
     plugin opens on are the null. */
  const Played wah = playDyad(1300, false, "Wah");
  const auto wahWant = dyadReference(1300, false, "Wah");
  double wahOff = 0, wahVsBoot = 0;
  for (std::size_t i = 0; i < wah.l.size(); ++i) {
    wahOff = std::fmax(wahOff, std::fabs(wah.l[i] - wahWant[0][i]) + std::fabs(wah.r[i] - wahWant[1][i]));
    wahVsBoot = std::fmax(wahVsBoot, std::fabs(wah.l[i] - dyadWant[0][i]));
  }
  check("a preset loaded in the plugin is the core restoring it: \"Wah\", sample for sample",
        wahOff == 0 && wahVsBoot > 0.05, "off by " + num(wahOff) + "; the preset it opens on differs by " + num(wahVsBoot));

  /* "A drawn cycle": the shape is a drawing, its 256 points in the preset's
     code, and restore builds its tables and hands them to the generator.
     Before the cycles were ported the core had no tables and played a sine
     for it, and the same preset with no tables is the null: plugin and core
     restoring alike would agree whether or not either built any. */
  const Played drawn = playDyad(1300, false, "A drawn cycle");
  const auto drawnWant = dyadReference(1300, false, "A drawn cycle");
  const auto drawnSine = dyadReference(1300, false, "A drawn cycle", false, true);
  double drawnOff = 0, drawnVsSine = 0;
  for (std::size_t i = 0; i < drawn.l.size(); ++i) {
    drawnOff = std::fmax(drawnOff, std::fabs(drawn.l[i] - drawnWant[0][i]) + std::fabs(drawn.r[i] - drawnWant[1][i]));
    drawnVsSine = std::fmax(drawnVsSine, std::fabs(drawn.l[i] - drawnSine[0][i]));
  }
  check("a drawn cycle loaded in the plugin plays the tables the core builds from its points",
        drawnOff == 0 && drawnVsSine > 0.05, "off by " + num(drawnOff) + "; with no tables it would differ by " + num(drawnVsSine));

  /* And it is a fifth: the picture's right channel crosses upwards three times
     for the left's two while both keys are held. The one-key run is the null,
     at one to one. */
  const auto ratio = [&](const std::vector<float>& a, const std::vector<float>& b) {
    int ca = 0, cb = 0;
    for (std::size_t i = 4801; i < 38400; ++i) {
      ca += a[i - 1] < 0 && a[i] >= 0;
      cb += b[i - 1] < 0 && b[i] >= 0;
    }
    return ca ? static_cast<double>(cb) / ca : 0.0;
  };
  const double fifth = ratio(dyadWant[2], dyadWant[3]), unison = ratio(expected[2], expected[3]);
  check("and the picture is the fifth the two keys make, its right channel at three to the left's two",
        std::fabs(fifth - 1.5) < 0.01 && std::fabs(unison - 1) < 0.01, num(fifth) + " to one; one key is " + num(unison));

  std::printf("\n--- the clock ---\n");
  /* "Wobble" locks LFO 1 to a quaver: four cycles a second at the page's 120,
     three at a host's 90. A stand-in host plays at 90 from beat 8, then
     stops, then goes away; the same preset with no host is the null. */
  struct Head : juce::AudioPlayHead {
    juce::Optional<PositionInfo> getPosition() const override {
      if (!there) return {};
      PositionInfo p;
      p.setBpm(bpm); p.setPpqPosition(ppq); p.setIsPlaying(playing);
      return p;
    }
    double bpm = 90, ppq = 8;
    bool playing = true, there = true;
  };
  {
    setenv("SCOPE_PRESET", corpusText("Wobble").c_str(), 1);
    ScopeProcessor hosted, alone;
    hosted.prepareToPlay(rate, block); alone.prepareToPlay(rate, block);
    oldBoot();
    Head head;
    hosted.setPlayHead(&head);
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    const auto blocks = [&](ScopeProcessor& p, int n, bool advance) {
      for (int k = 0; k < n; ++k) {
        buf.clear();
        p.processBlock(buf, none);
        if (advance && head.playing) head.ppq += block / rate * head.bpm / 60;
      }
    };
    blocks(hosted, 40, true); blocks(alone, 40, false);
    // The bar where the last step began: the block's top carried on to its last step's first frame.
    const double lastPpq = head.ppq - block / rate * head.bpm / 60 + (block - step) / rate * head.bpm / 60;
    const auto& c = hosted.clock();
    check("under a host at 90 the clock is the host's: its tempo, its position for the bar, and a locked oscillator at its quaver",
          c.from == scope::Clock::From::Host && c.bpm == 90 && c.set == 120 && std::fabs(c.beat(c.now()) - lastPpq) < 1e-9
          && std::fabs(hosted.lfoRate(0) - 3) < 1e-12 && std::fabs(alone.lfoRate(0) - 4) < 1e-12
          && alone.clock().from == scope::Clock::From::Internal,
          "bpm " + num(c.bpm) + ", beat " + num(c.beat(c.now())) + " against " + num(lastPpq) + ", LFO " + num(hosted.lfoRate(0))
          + "; with no host " + num(alone.lfoRate(0)));
    head.playing = false;
    blocks(hosted, 3, true);
    check("the host stopped is the bar stopped where the host says it is",
          !c.running && std::fabs(c.beat(c.now() + 500) - head.ppq) < 1e-9, "beat " + num(c.beat(c.now() + 500)));
    head.there = false;
    blocks(hosted, 60, true);
    check("and a host gone quiet for half a second gives the tempo back to the slider", c.from == scope::Clock::From::Internal
          && c.bpm == 120 && std::fabs(hosted.lfoRate(0) - 4) < 1e-12, "bpm " + num(c.bpm) + ", LFO " + num(hosted.lfoRate(0)));
  }
  /* A MIDI clock through the plugin's bytes: ticks at 150, each at its own
     sample. Stamped at the block's top instead, the ticks in one block would
     land at one time and the tempo come out wrong. */
  {
    setenv("SCOPE_PRESET", corpusText("Wobble").c_str(), 1);
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    oldBoot();
    juce::AudioBuffer<float> buf(2, block);
    const double tickSamples = rate * 60 / 150 / 24;
    double next = 300;
    for (int start = 0; start < static_cast<int>(rate); start += block) {
      buf.clear();
      juce::MidiBuffer m;
      for (; next < start + block; next += tickSamples) {
        const std::uint8_t tick = 0xF8;
        m.addEvent(&tick, 1, static_cast<int>(next) - start);
      }
      p.processBlock(buf, m);
    }
    const auto& c = p.clock();
    check("a MIDI clock at 150 through the plugin's bytes, each tick at its own sample, is a tempo of 150 and LFO 1 at five",
          c.from == scope::Clock::From::Midi && std::fabs(c.bpm - 150) < 0.5 && std::fabs(p.lfoRate(0) - c.bpm / 30) < 1e-12,
          "bpm " + num(c.bpm) + ", LFO " + num(p.lfoRate(0)));
  }

  /* The arpeggiator, in "Intervals in turn": a chord struck over 12 ms is
     gathered, and nothing sounds until the first step, 25 ms after the first
     key - 1,200 samples at 48 kHz. The page strikes it on a timer; the plugin
     strikes it at its own sample, where the next block's top would be 1,536. */
  {
    setenv("SCOPE_PRESET", corpusText("Intervals in turn").c_str(), 1);
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    oldBoot();
    unlimited(p);  // the first sound to the sample: the limiter's lookahead would put it 288 later
    std::vector<float> got;
    juce::AudioBuffer<float> buf(2, block);
    for (int start = 0; start < static_cast<int>(rate); start += block) {
      buf.clear();
      juce::MidiBuffer m;
      const auto at = [&](int sample, const juce::MidiMessage& msg) {
        if (sample >= start && sample < start + block) m.addEvent(msg, sample - start);
      };
      at(100, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)));
      at(100 + 384, juce::MidiMessage::noteOn(1, 60, static_cast<juce::uint8>(100)));
      at(100 + 576, juce::MidiMessage::noteOn(1, 67, static_cast<juce::uint8>(80)));
      p.processBlock(buf, m);
      for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
    }
    std::size_t onset = 0;
    while (onset < got.size() && got[onset] == 0.0f) ++onset;
    const auto loud = [&](std::size_t from, std::size_t to) {
      double most = 0;
      for (std::size_t i = from; i < to && i < got.size(); ++i) most = std::fmax(most, std::fabs(got[i]));
      return most;
    };
    check("an arpeggio's first step sounds 25 ms after the first key, to the sample, and the arpeggio goes on stepping",
          onset >= 1300 && onset < 1303 && loud(1300 + 12000, 1300 + 24000) > 0.05 && loud(36000, 48000) > 0.05,
          "first sound at sample " + std::to_string(onset) + "; later " + num(loud(36000, 48000)));
  }

  std::printf("\n--- MIDI out ---\n");
  /* What the plugin hands back to the host: every message, with its sample
     counted from the start of the run. */
  struct Sent { int sample; std::uint8_t a, b, c; };
  const auto sendOut = [&](const char* preset, const std::vector<std::pair<int, juce::MidiMessage>>& played, int blocksToRun,
                           juce::AudioPlayHead* head = nullptr) {
    setenv("SCOPE_PRESET", corpusText(preset).c_str(), 1);
    auto p = std::make_unique<ScopeProcessor>();
    p->prepareToPlay(rate, block);
    oldBoot();
    if (head) p->setPlayHead(head);
    std::vector<Sent> sent;
    juce::AudioBuffer<float> buf(2, block);
    for (int k = 0; k < blocksToRun; ++k) {
      const int start = k * block;
      buf.clear();
      juce::MidiBuffer m;
      for (const auto& [sample, msg] : played)
        if (sample >= start && sample < start + block) m.addEvent(msg, sample - start);
      p->processBlock(buf, m);
      for (const auto event : m) {
        const auto* d = event.data;
        sent.push_back({ start + event.samplePosition, d[0], event.numBytes > 1 ? d[1] : std::uint8_t(0),
                         event.numBytes > 2 ? d[2] : std::uint8_t(0) });
      }
    }
    return std::make_pair(std::move(p), sent);
  };
  const auto ons = [](const std::vector<Sent>& sent) {
    std::vector<Sent> out;
    for (const auto& e : sent) if ((e.a & 0xF0) == 0x90 && e.c > 0) out.push_back(e);
    return out;
  };
  const auto offs = [](const std::vector<Sent>& sent) {
    std::vector<Sent> out;
    for (const auto& e : sent) if ((e.a & 0xF0) == 0x80) out.push_back(e);
    return out;
  };
  {
    /* The arpeggio sent as it is played: its first step at sample 1300, 25 ms
       after the first key, where the next block's top is 1536; then a quaver
       at 120 apart, 12,000 samples, each at the top of the first of the
       instrument's 128-frame steps on or after its time, as the page steps it
       in its frame (a host block's top, before 6 Nov), with the last step's note
       ended first. Four in the second; and the chord let go at sample 40,000,
       which ends the step sounding there and then, at the release's own
       sample. The host's own notes are not sent back. */
    const auto [p, sent] = sendOut("Intervals in turn", { { 100, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)) },
                                                         { 484, juce::MidiMessage::noteOn(1, 60, static_cast<juce::uint8>(100)) },
                                                         { 676, juce::MidiMessage::noteOn(1, 67, static_cast<juce::uint8>(80)) },
                                                         { 40000, juce::MidiMessage::noteOff(1, 64) },
                                                         { 40000, juce::MidiMessage::noteOff(1, 60) },
                                                         { 40000, juce::MidiMessage::noteOff(1, 67) } }, 94);
    const auto on = ons(sent), off = offs(sent);
    bool stepped = on.size() == 4 && off.size() == 4 && off[3].sample == 40000 && off[3].b == on[3].b;
    for (std::size_t k = 1; stepped && k < on.size(); ++k) {
      const int due = 1300 + static_cast<int>(k) * 12000, top = (due + step - 1) / step * step;
      stepped = on[k].sample == top && off[k - 1].sample == top && off[k - 1].b == on[k - 1].b;
    }
    const bool unechoed = std::none_of(sent.begin(), sent.end(), [](const Sent& e) {
      return e.sample == 100 || e.sample == 484 || e.sample == 676 || (e.sample == 40000 && e.b != 64);
    });
    check("the arpeggio goes out to the host as it is struck: its first step at sample 1300, on channel 1, then a step a quaver, each ending the last, the last ended as the chord is let go",
          !on.empty() && on[0].sample == 1300 && on[0].a == 0x90 && stepped && unechoed,
          on.empty() ? "nothing sent" : "first at " + std::to_string(on[0].sample) + ", " + std::to_string(on.size()) + " steps, "
          + std::to_string(off.size()) + " ended");
  }
  {
    /* The arpeggio on the host's beat (16 Dec, the owner's): while the
       transport plays, its steps land on the host's grid of quavers, at the
       sample each line falls on, at 120 and then at 90, and after a jump in
       the song position on the new position's grid - a jump to beat 32.25
       plays nothing there and its next step at 32.5. The chord's own first
       step is its gathering, 25 ms after the keys, wherever that falls. The
       null: the same performance with no host, whose steps are a quaver from
       the chord and so off the grid a host would have given. */
    struct Moving : juce::AudioPlayHead {
      juce::Optional<PositionInfo> getPosition() const override {
        if (!there) return {};
        PositionInfo p;
        p.setBpm(bpm); p.setPpqPosition(ppq); p.setIsPlaying(true);
        return p;
      }
      double bpm = 120, ppq = 0;
      bool there = true;
    };
    struct Step { int block; int sample; double ppq; };
    const auto arpOnBeat = [&](bool hosted) {
      setenv("SCOPE_PRESET", corpusText("Intervals in turn").c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      Moving head;
      head.there = hosted;
      p.setPlayHead(&head);
      juce::AudioBuffer<float> buf(2, block);
      std::vector<Step> out;
      for (int k = 0; k < 900; ++k) {
        if (k == 400) head.bpm = 90;
        if (k == 650) head.ppq = 32.25;
        buf.clear();
        juce::MidiBuffer m;
        if (k == 10)
          for (const int n : { 60, 64, 67 }) m.addEvent(juce::MidiMessage::noteOn(1, n, static_cast<juce::uint8>(100)), 0);
        p.processBlock(buf, m);
        for (const auto e : m)
          if (e.getMessage().isNoteOn()) out.push_back({ k, e.samplePosition, head.ppq + e.samplePosition / rate * head.bpm / 60 });
        head.ppq += block / rate * head.bpm / 60;
      }
      return out;
    };
    /* On a quaver line to the sample: at the first sample on or after it, so up to one sample's worth of
       beats late at the tempo in force (a line falls between samples once the tempo has changed) and
       never early. */
    const auto onLine = [&](double ppq, double bpm = 120) {
      const double late = ppq * 2 - std::floor(ppq * 2 + 1e-9);
      return late < 1e-9 || late * 0.5 < bpm / 60 / rate + 1e-12;
    };
    const auto hosted = arpOnBeat(true), alone = arpOnBeat(false);
    bool lines = hosted.size() > 20, apart = true, twoTempos = false;
    std::string odd;  // the first step off a line or off a quaver from the last, for the detail
    for (std::size_t k = 1; k < hosted.size(); ++k) {
      const double bpm = hosted[k].block >= 400 ? 90 : 120, sample = bpm / 60 / rate;
      const bool on = onLine(hosted[k].ppq, bpm);
      const bool quaver = !(k > 1 && hosted[k].block < 650) || std::fabs(hosted[k].ppq - hosted[k - 1].ppq - 0.5) <= sample + 1e-12;
      if (odd.empty() && !(on && quaver))
        odd = "; step " + std::to_string(k) + " at block " + std::to_string(hosted[k].block) + " sample "
              + std::to_string(hosted[k].sample) + ", beat " + num(hosted[k].ppq) + " after " + num(hosted[k - 1].ppq);
      lines = lines && on;
      apart = apart && quaver;
      twoTempos = twoTempos || hosted[k].block > 400;
    }
    const auto jumped = std::find_if(hosted.begin(), hosted.end(), [](const Step& s) { return s.block >= 650; });
    const bool jump = jumped != hosted.end() && jumped->ppq >= 32.5 - 1e-9 && jumped->ppq - 32.5 < 90.0 / 60 / rate + 1e-12;
    const double firstAt = hosted.empty() ? -1 : (hosted[0].block * block + hosted[0].sample) / rate;
    check("on a host's transport the arpeggio steps on its beat: after the chord's own first step, every step on a quaver "
          "line of the host's bar to the sample, a quaver apart at 120 and at 90, and after a jump to beat 32.25 the next on 32.5",
          lines && apart && twoTempos && jump && std::fabs(firstAt - (10 * block / rate + 0.025)) < 2 / rate,
          std::to_string(hosted.size()) + " steps, first at " + num(firstAt) + " s, after the jump "
          + (jumped != hosted.end() ? num(jumped->ppq) : std::string("none")) + odd);
    int alongLines = 0;
    for (std::size_t k = 1; k < alone.size(); ++k) alongLines += onLine((alone[k].block * block + alone[k].sample) / rate * 2) ? 1 : 0;
    check("null: with no host the same steps are a quaver from the chord, off the grid a host would give",
          alone.size() > 20 && alongLines == 0, std::to_string(alone.size()) + " steps, " + std::to_string(alongLines) + " on a line");
  }
  {
    /* The crossings' notes and the pluck's, sent here once, were cut in P5:
       notes from the figure's geometry, not from the phosphor. */
  }
  {
    /* "A sine, sung" has the score on, a step a semiquaver, reading the grid
       the plugin draws for itself. Its playhead runs on the bar - and through
       a host's count-in, two beats before the one, it waits: a bar of minus
       two would be column minus eight, and a grid read from there. It sends
       what the grid lights; the same with the spectrogram showing, which no
       beam draws and which leaves the grid dark, sends nothing at all. */
    struct Head : juce::AudioPlayHead {
      juce::Optional<PositionInfo> getPosition() const override {
        PositionInfo p;
        p.setBpm(120); p.setPpqPosition(ppq); p.setIsPlaying(true);
        return p;
      }
      double ppq = -2;
    } head;
    struct Sung { bool on = false, waited = true, followed = true; int counted = 0, ons = 0, col = 0; };
    const auto sing = [&](bool spectrogram) {
      head.ppq = -2;
      setenv("SCOPE_PRESET", corpusText("A sine, sung").c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      p.setPlayHead(&head);
      if (spectrogram) p.pageClick("dispSpect");
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      Sung out;
      for (int k = 0; k < 160; ++k) {
        buf.clear();
        m.clear();
        // A held A3, so there is a sine to draw.
        if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        // Where the block's last step began, which is where the playhead last looked (6 Nov).
        const double at = head.ppq + (block - step) / rate * 2;
        p.processBlock(buf, m);
        for (const auto e : m) out.ons += e.getMessage().isNoteOn() ? 1 : 0;
        if (at < 0) out.waited = out.waited && p.score().col == -1;
        else { out.followed = out.followed && p.score().col == static_cast<int>(std::floor(at * 4 + 1e-9)) % 64; out.counted++; }
        head.ppq += block / rate * 2;
      }
      out.on = p.score().on;
      out.col = p.score().col;
      return out;
    };
    const Sung sung = sing(false), dark = sing(true);
    check("the score's playhead waits through a host's count-in and then follows its bar, a column a semiquaver, and plays the grid the plugin draws; on the spectrogram's dark grid it plays nothing",
          sung.on && sung.waited && sung.followed && sung.counted > 40 && sung.ons > 0 && dark.ons == 0,
          "col " + std::to_string(sung.col) + " at the end, " + std::to_string(sung.counted) + " blocks after the one, "
          + std::to_string(sung.ons) + " notes sent, " + std::to_string(dark.ons) + " on the spectrogram");
  }

  std::printf("\n--- the picture, with the window closed ---\n");
  {
    /* No editor is opened anywhere here: the grid, the photocell and the
       picture's sources are the plugin's own, drawn from its picture ring.
       "The fifth detunes itself" is a held fifth in X-Y whose photocell bends
       the ratio of the figure it draws - a loop through the picture; "Brightness
       opens the ellipse" turns the phase between a held sine's two channels,
       and is heard as the stereo image opening. The first was "Pendulums bent
       by the light" until G2 took the pendulums, which swung with no key
       down; a fifth is gated by the keys, so SCOPE_HOLD_NOTE holds one from
       the start of each run that opens on it, as the standalone's switch
       does for looking at it without a keyboard. Each check against the failure it would show:
       the loop's routings taken away is the null for the loop doing
       anything, and the photocell switched off from the page must be exactly
       that null, picture and sound, since its sources are then not there. */
    struct Run {
      std::vector<float> l, r, picture;
      int frames = 0;
      double lit = 0, most = -1, least = 2, glow = 0, motion = 0;
      bool registered = false, staged = false;
      std::string display;
    };
    const auto run = [&](const char* preset, bool held, int blocks, const std::function<void(ScopeProcessor&)>& before) {
      setenv("SCOPE_PRESET", corpusText(preset).c_str(), 1);
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      oldBoot();
      if (before) before(*p);
      Run out;
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      for (int k = 0; k < blocks; ++k) {
        buf.clear();
        m.clear();
        if (k == 0 && held) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        p->processBlock(buf, m);
        for (int i = 0; i < block; ++i) { out.l.push_back(buf.getSample(0, i)); out.r.push_back(buf.getSample(1, i)); }
        if (k >= blocks / 2) {
          const double reading = p->picture().pictures().photo();
          out.most = std::fmax(out.most, reading);
          out.least = std::fmin(out.least, reading);
          out.glow = std::fmax(out.glow, p->picture().stage().glow());
          out.motion = std::fmax(out.motion, p->picture().stage().motion());
        }
      }
      out.frames = p->picture().phosphor().frames();
      for (const float c : p->picture().phosphor().grid()) out.lit += c;
      out.registered = p->matrix().source("photo.1") && p->matrix().source("picture.round") && p->matrix().source("picture.bored");
      out.staged = p->matrix().source("stage.glow") && p->matrix().source("stage.motion") && p->matrix().source("stage.memory")
                && p->matrix().stage().size() == 4;  // Glow's on the fold, Motion's on the delay, Memory's on the phase and the phaser (P8e); none on the Plane since 2 Dec
      out.display = p->view().screen.display;
      out.picture = p->pictureSnapshot();
      return out;
    };
    const auto most = [](const std::vector<float>& a, const std::vector<float>& b) {
      double worst = a.size() == b.size() ? 0 : 1;
      for (std::size_t i = 0; i < a.size() && i < b.size(); ++i) worst = std::fmax(worst, std::fabs(a[i] - b[i]));
      return worst;
    };
    const int blocks = static_cast<int>(std::ceil(2 * rate / block));  // two seconds
    const char* bent = "The fifth detunes itself";
    setenv("SCOPE_HOLD_NOTE", "57,64", 1);
    const Run looped = run(bent, false, blocks, nullptr);
    const Run open = run(bent, false, blocks, [](ScopeProcessor& p) { p.matrix().remove("photo.1", "gen.ratio"); });
    const Run off = run(bent, false, blocks, [](ScopeProcessor& p) { p.pageClick("photoButton"); });
    const Run yt = run(bent, false, blocks, [](ScopeProcessor& p) { p.pageClick("dispYT"); });
    const double seconds = blocks * static_cast<double>(block) / rate;
    const double want = std::floor(seconds * 1000 / scope::kPictureFrameMs) + 1;
    check("the plugin draws its own picture at the page's sixty frames a second: " + std::to_string(looped.frames) + " in "
          + num(seconds) + " s, not one a block (" + std::to_string(blocks) + ")",
          std::fabs(looped.frames - want) <= 1, "wanted " + num(want));
    check("with the photocell on, its sources and the picture's are there, the grid is lit, and the reading moves",
          looped.registered && looped.lit > 1 && looped.most - looped.least > 0.01,
          "lit " + num(looped.lit) + ", reading " + num(looped.least) + " to " + num(looped.most));
    const double bentApart = most(looped.picture, open.picture);
    check("the loop goes round with no window: the photocell bends the figure the fifth draws, against the same without its routing",
          bentApart > 0.01, "the pictures apart by " + num(bentApart));
    const double offPicture = most(off.picture, open.picture), offSound = most(off.l, open.l) + most(off.r, open.r);
    check("and the photocell switched off from the page is that null exactly, picture and sound, its source gone",
          offPicture == 0 && offSound == 0 && !off.registered && off.most == 0 && off.least == 0,
          "picture off by " + num(offPicture) + ", sound by " + num(offSound));
    check("and Y-T chosen on the page is the plugin's view, drawn into its grid in place of the figure",
          yt.display == "yt" && looped.display == "xy" && std::fabs(yt.lit - looped.lit) > 1,
          "lit " + num(yt.lit) + " against " + num(looped.lit));
    /* Each layer's picture (P6), with no window: split into two sounds in
       X-Y, layer A a fifth turning and layer B one note, each figure laid
       into a grid of its own, and each sound moved by its own picture. The
       fold hears Glow at 0.6 x 0.5 of the stage (0.8 until 11 Nov), so B's sound's fold is 0.3
       of B's glow through B's hold, and A's of A's, and the two are apart.
       The null is B's picture moving A's sound: B's sound then hears none. */
    struct Layered { bool live = true, own = true, apart = false; int lines = 0; };
    const auto layered = [&](const char* movesB) {
      setenv("SCOPE_PRESET", corpusText("Harmonic tone").c_str(), 1);
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      oldBoot();
      p->pageClick("dispXY");
      p->pageClick("midiPoly");
      p->pageClick("tuneEqual");
      p->pageControl("midiLayers", scope::Json::string(std::string_view("split")));
      p->pageControl("pictureMovesB", scope::Json::string(std::string_view(movesB)));
      Layered out;
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      for (int k = 0; k < 4 * blocks; ++k) {
        buf.clear();
        m.clear();
        if (k == 0) for (const int note : { 48, 55, 72 }) m.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
        p->processBlock(buf, m);
        if (k < blocks) continue;
        const auto& layers = p->picture().layers();
        out.live = out.live && layers.live();
        for (const auto& r : p->matrix().lastRoutes()) {
          if (r.index >= 0 || r.slot != scope::slot::Fold) continue;
          // Glow at 0.6 x 0.5 into the fold, the weight its reach since 11 Nov (0.8 until then).
          const auto want = [&](int l) { return 0.3 * layers.stage(l).glow() * layers.stage(l).hold(); };
          out.own = out.own && std::fabs(r.held - want(0)) < 1e-12 && std::fabs(r.heldB - want(1)) < 1e-12;
          out.apart = out.apart || std::fabs(r.held - r.heldB) > 0.01;
          out.lines++;
        }
      }
      return out;
    };
    // On its own notes, so without the fifth held from the start.
    unsetenv("SCOPE_HOLD_NOTE");
    const Layered ownPictures = layered("B"), crossedB = layered("A");
    setenv("SCOPE_HOLD_NOTE", "57,64", 1);
    check("split in X-Y with no window, each layer's figure is a picture of its own and B's sound is moved by B's picture",
          ownPictures.live && ownPictures.own && ownPictures.apart && ownPictures.lines > 100,
          "live " + std::to_string(ownPictures.live) + ", own " + std::to_string(ownPictures.own) + ", apart "
          + std::to_string(ownPictures.apart) + " over " + std::to_string(ownPictures.lines));
    check("and the reading fails with B's picture moving A's sound", crossedB.live && !crossedB.own);
    /* An oscillator on the zoom, sent from the page as its routings: the
       destination is the plugin's, the offset it writes is in the view, and
       the zoom is made again from it after the matrix. Since 22 Nov the zoom
       is only the look (scope/beam.h): the face magnifies by it and the grid
       is laid whole, so the grid is the same as without the oscillator -
       until then it differed, which this held. The lit reading can tell two
       grids apart: X-Y against Y-T, above, differs by more than one. And the
       Clear button, with persistence at infinite so everything drawn stays:
       the frame after it starts the grid again. */
    const Run zoomed = run(bent, false, blocks, [](ScopeProcessor& p) {
      p.pageRoutings("photo.1>gen.ratio@0.300;lfo1>view.zoom@1.000");
    });
    double zoomMod = 0, zoomNow = 0, zoomStep = 0;
    {
      setenv("SCOPE_PRESET", corpusText(bent).c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      p.pageRoutings("photo.1>gen.ratio@0.300;lfo1>view.zoom@1.000");
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      for (int k = 0; k < 40; ++k) { buf.clear(); p.processBlock(buf, m); }
      zoomMod = p.view().zoomMod; zoomNow = p.view().screen.zoom; zoomStep = p.view().zoomStep;
    }
    check("an oscillator on the zoom from the page moves the plugin's zoom and not its grid: the offset in the view, the zoom made again from it, the grid as without it",
          zoomMod != 0 && std::fabs(zoomNow - std::pow(2, (zoomStep + zoomMod) / 4)) < 1e-12 && zoomNow != std::pow(2, zoomStep / 4)
          && std::fabs(zoomed.lit - looped.lit) < 1e-9,
          "offset " + num(zoomMod) + ", zoom " + num(zoomNow) + ", lit " + num(zoomed.lit) + " against " + num(looped.lit));
    /* Everything drawn stays only if what is drawn moves on: the pendulums
       shrank as they ran down and laid each figure inside the last, until G2
       took them. A held fifth draws one dense figure over itself, which
       fills nearly as much at 0.12 as at infinite (390 cells' worth against
       490), and neither an oscillator on its ratio nor one note's circle
       opened and closed by one on its phase did much better (410 against 355
       at 0.04): the cells keep the brightest they were laid at, and what a
       sweep lays was mostly lit already. So these runs hold one note, a
       circle, and let it go a quarter of the way in: its release shrinks
       it, as the pendulums ran down, and then there is nothing. The
       reference is the same at 0.04, which lets the rings go with the
       sound. Each run's Clear is pressed after it, or before
       (`clearFirst`); `early` is what one frame after it lays. */
    const auto swept = [&](const char* persistence, bool clearFirst, double& early) {
      setenv("SCOPE_HOLD_NOTE", "57", 1);
      setenv("SCOPE_PRESET", corpusText(bent).c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      setenv("SCOPE_HOLD_NOTE", "57,64", 1);
      p.pageControl("persistence", scope::Json::string(std::string_view(persistence)));
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      const auto litNow = [&] { double lit = 0; for (const float c : p.picture().phosphor().grid()) lit += c; return lit; };
      // Two blocks: the click at the first one's top, and a frame due in one or the other.
      const auto cleared = [&] {
        p.pageClick("clearButton");
        for (int k = 0; k < 2; ++k) { buf.clear(); p.processBlock(buf, m); }
        early = litNow();
      };
      if (clearFirst) cleared();
      for (int k = 0; k < blocks; ++k) {
        buf.clear();
        juce::MidiBuffer let;
        if (k == blocks / 4) let.addEvent(juce::MidiMessage::noteOff(1, 57), 0);
        p.processBlock(buf, let);
      }
      const double lit = litNow();
      if (!clearFirst) cleared();
      return lit;
    };
    double cleared = 0, fadingCleared = 0;
    const double fading = swept("0.04", false, fadingCleared), kept = swept("-1", false, cleared);
    check("with persistence at infinite the grid keeps everything, and the page's Clear starts it again",
          kept > fading * 2 && cleared < kept / 4, "lit " + num(kept) + " against " + num(fading) + " at 0.04, then " + num(cleared));
    /* The frame the plugin draws by is the page's capture of its picture
       ring as the ring stood at the top of that frame's block - which is the
       ring as the block before left it - at the host's rate, within the
       ring's capacity, left as left. At 20 ms a division the window and the
       trigger's search behind it ask for more than the ring holds, so the
       capture has to give way as the page's does for a short buffer. */
    double frameOff = -1, lastLength = 0, lastAsked = 0;
    int compared = 0;
    {
      setenv("SCOPE_PRESET", corpusText(bent).c_str(), 1);
      ScopeProcessor p;
      /* In blocks of the instrument's own step (6 Nov): a picture frame is
         taken at whichever step it falls due in, and this compares it with
         the ring as the test saw it last, which is only ever between blocks.
         That 512 and 2048 make the same samples is checked on its own. */
      p.prepareToPlay(rate, step);
      oldBoot();
      p.pageSlider("timebase", u"7");
      juce::AudioBuffer<float> buf(2, step);
      juce::MidiBuffer m;
      std::vector<float> before;
      scope::View viewBefore;
      int framesBefore = 0;
      for (int k = 0; k < 60 * block / step; ++k) {
        buf.clear();
        p.processBlock(buf, m);
        if (k > 1 && p.picture().phosphor().frames() != framesBefore) {
          scope::CaptureSource src;
          src.rate = rate; src.capacity = static_cast<double>(ScopeProcessor::kPictureFrames); src.channels = 2;
          src.latest = scope::latestFrom([&](std::size_t n) {
            std::vector<scope::Lane> out(2, scope::Lane(n, 0.0f));
            const std::size_t have = before.size() / 2, take = std::min(n, have);
            for (std::size_t i = 0; i < take; ++i) {
              out[0][n - take + i] = before[(have - take + i) * 2];
              out[1][n - take + i] = before[(have - take + i) * 2 + 1];
            }
            return out;
          });
          const scope::Frame want = scope::capture(viewBefore, src);
          const scope::Frame& got = p.picture().frame();
          // What it asked the ring for and how short it fell, as well as what it drew.
          double off = want.channels.size() == got.channels.size() && want.length == got.length && want.asked == got.asked
                       && want.starved == got.starved ? 0 : 1;
          for (std::size_t c = 0; c < want.channels.size() && c < got.channels.size(); ++c) {
            if (want.channels[c].size() != got.channels[c].size()) { off = 1; continue; }
            for (std::size_t i = 0; i < want.channels[c].size(); ++i) off = std::fmax(off, std::fabs(want.channels[c][i] - got.channels[c][i]));
          }
          frameOff = std::fmax(frameOff, off);
          compared++;
          lastLength = got.length;
          lastAsked = got.asked;
        }
        framesBefore = p.picture().phosphor().frames();
        before = p.pictureSnapshot();
        viewBefore = p.view().capture;
      }
    }
    check("the frame the plugin draws is the page's capture of its ring as the step before left it, at 20 ms a division, sample for sample",
          frameOff == 0 && compared > 20, std::to_string(compared) + " frames, off by " + num(frameOff) + ", the window "
          + num(lastLength) + " long, asked " + num(lastAsked));
    /* The photocell switched from the page mid-run: off, its sources go and
       its reading is nought; on again from off, the loop starts - which it
       can only do if the routes are compiled again once its sources are
       there. And the Clear button leaves the grid to fill again. */
    const auto midRun = [&](bool startOff) {
      setenv("SCOPE_PRESET", corpusText(bent).c_str(), 1);
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      oldBoot();
      if (startOff) p->pageClick("photoButton");
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      for (int k = 0; k < blocks; ++k) {
        if (k == blocks / 2) p->pageClick("photoButton");
        buf.clear();
        p->processBlock(buf, m);
      }
      return p;
    };
    const auto wentOff = midRun(false), cameOn = midRun(true);
    const double cameApart = most(cameOn->pictureSnapshot(), off.picture);
    // Its own source only: since the picture stage the picture's are always
    // there, and this used to require picture.bored gone with it.
    check("the photocell switched off mid-run takes its source away and reads nought, the picture's staying; switched on from off, the loop starts",
          !wentOff->matrix().source("photo.1") && wentOff->matrix().source("picture.bored") && wentOff->picture().pictures().photo() == 0
          && cameOn->matrix().source("photo.1") && cameApart > 0.01, "the picture apart from never on by " + num(cameApart));
    double clearedNow = 0;
    const double refilled = swept("-1", true, clearedNow);
    check("and after a Clear the grid fills again, rather than wiping every frame",
          refilled > clearedNow * 4 && refilled > fading * 2, "lit " + num(clearedNow) + ", then " + num(refilled));
    /* The loop's rules: the photocell and the picture's sources are read as
       the picture's, so their pushes are bounded as one, and each holds a
       depth to its reach - half a destination's span, and boredom 0.3.
       Boredom on the twist, where it was on the pendulums' energy until G2. */
    std::string held;
    bool loopFlags = false;
    {
      setenv("SCOPE_PRESET", corpusText(bent).c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      p.pageRoutings("photo.1>gen.ratio@0.900;picture.bored>gen.twist@-0.900");
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      for (int k = 0; k < 4; ++k) { buf.clear(); p.processBlock(buf, m); }
      held = scope::Matrix::encode(p.matrix().routings());
      const scope::ModSource* photo = p.matrix().source("photo.1");
      const scope::ModSource* round = p.matrix().source("picture.round");
      loopFlags = photo && round && photo->picture() && round->picture();
    }
    check("the photocell and the picture's sources are the loop's, and hold a depth to their reach: half, and boredom 0.3",
          // The twist is the Plane's instance's since the free rack's R1, the page's gen.twist renamed as the instrument takes it.
          loopFlags && held == "photo.1>gen.ratio@0.500;picture.bored>fx.pl1.twist@-0.300", held);
    unsetenv("SCOPE_HOLD_NOTE");
    /* The view's hands as the state keeps them: a display undoes the one
       before, the photocell's switch keeps every press with a hand between
       them, and the Clear button, which leaves nothing behind it, is not
       kept - nor does a view button undo the keyboard's mode, as an unknown
       set once would have. Two presses of the photocell in a row go together
       since the outside review (17 Nov), so a display is pressed between
       them here; edges_cpp holds the pair. */
    std::string viewHands;
    {
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      for (const char* id : { "midiDyad", "photoButton", "dispXY", "photoButton", "dispYT", "clearButton" }) p.pageClick(id);
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      p.processBlock(buf, m);
      const auto decoded = scope::decodeSetup(p.pageState().code);
      const scope::Json* hands = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
      viewHands = hands ? scope::utf16To8(scope::jsonStringify(*hands)) : "none";
    }
    check("the view's buttons are kept as hands, a display undoing the last, every press of the photocell's switch, and no Clear",
          viewHands == "[[\"k\",\"midiDyad\"],[\"k\",\"photoButton\"],[\"k\",\"photoButton\"],[\"k\",\"dispYT\"]]", viewHands);
    const char* ellipse = "Brightness opens the ellipse";
    // The reticle put on the line the held sine draws, at the middle of the
    // screen, by the page's drag; and the stage out, since with it the phase
    // the light turns changes the picture the stage reads, and both channels
    // with it - the loop going round, but not this check's loop.
    const auto centred = [](ScopeProcessor& p) {
      unstaged(p);
      p.pageControl("photoReticle", scope::Json::string(std::string_view("0.5,0.5")));
      // At a hundred, where the right channel is a quarter turn on and the light's phase turns it most (fifty since 17 Nov).
      p.pageSlider("stereoWidth", u"100");
    };
    const Run heard = run(ellipse, true, blocks, centred);
    const Run unheard = run(ellipse, true, blocks, [&](ScopeProcessor& p) { centred(p); p.matrix().remove("photo.1", "gen.phase"); });
    const double opened = most(heard.r, unheard.r), sameLeft = most(heard.l, unheard.l);
    check("and the loop reaches the sound: the light turns the phase of the held sine's right channel, and leaves its left alone",
          opened > 0.05 && sameLeft < opened / 10 && heard.most > 0,
          "right apart by " + num(opened) + ", left by " + num(sameLeft) + ", reading in the second second up to " + num(heard.most));
    /* The picture stage (P3), on in everything the plugin plays: the default
       tone held, with the photocell off and nothing routed by hand, against
       the same with the Picture slider at nought. Its sources there, its four
       routes made, its reads moving in the second second, and the picture
       and sound apart from the unstaged run - which is itself the null, the
       same run twice at nought agreeing exactly, so the difference is the
       stage's and not the run's. Four routes: five from P8e, which put Memory
       on the phaser's amount, until 2 Dec, when the owner took Memory's push
       on the Plane's twist out. */
    const char* tone = "Harmonic tone";
    const Run staged = run(tone, true, blocks, nullptr);
    const Run flat = run(tone, true, blocks, [](ScopeProcessor& p) { unstaged(p); });
    const Run flatAgain = run(tone, true, blocks, [](ScopeProcessor& p) { unstaged(p); });
    const double stagedSound = most(staged.l, flat.l) + most(staged.r, flat.r), stagedPicture = most(staged.picture, flat.picture);
    const double twice = most(flat.l, flatAgain.l) + most(flat.picture, flatAgain.picture);
    check("the picture stage plays in the plugin with the photocell off and nothing routed: its reads move and the tone is not the unstaged one",
          staged.staged && !staged.registered && staged.glow + staged.motion > 0.1 && stagedSound > 0.05 && stagedPicture > 0.01
          && twice == 0,
          "glow up to " + num(staged.glow) + ", motion " + num(staged.motion) + "; sound apart by " + num(stagedSound)
          + ", picture by " + num(stagedPicture) + "; at nought twice, apart by " + num(twice));
    check("and at nought it makes no routes at all", !flat.staged);
    /* The slider moved mid-run, as a hand moves it: the plugin's frame hands
       the matrix the new amount, and the generator's routes are made again
       from it - which the page does by touching its routings in the slider's
       handler, and the core by the amount marking them dirty, so only here
       is the core's own way of doing it seen. The routes counted before the
       move are the null: four since Memory left the Plane (2 Dec), one a
       control. */
    std::size_t before = 0, after = 0;
    {
      setenv("SCOPE_PRESET", corpusText(tone).c_str(), 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < blocks; ++k) {
        juce::MidiBuffer m;
        if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        if (k == blocks / 2) { before = p.matrix().routes(0).size(); p.pageSlider("pictureAmount", u"0"); }
        buf.clear();
        p.processBlock(buf, m);
      }
      after = p.matrix().routes(0).size();
    }
    check("and the slider moved to nought mid-run takes the stage's routes out of what the generator is given",
          before == 4 && after == 0, std::to_string(before) + " routes before, " + std::to_string(after) + " after");
    /* The expression pedal from the host, CC 11, is the Picture amount: a
       quarter of the way down is the stage's routes at a quarter, all the
       way up at full, and the volume (CC 7) moved after it changes nothing -
       its null. Read off the stage's own routes, the amount the frame handed
       the matrix, a frame after each move. The first route is the fold's,
       whose depth since 18 Dec is its weight at the amount's root (matrix.h's
       stageDepth): a quarter is 0.5 * sqrt(0.25), a quarter of its reach on
       the straight line it was until then being 0.125. */
    std::vector<double> swell;
    {
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      juce::AudioBuffer<float> buf(2, block);
      const auto send = [&](int number, int value) {
        juce::MidiBuffer m;
        m.addEvent(juce::MidiMessage::controllerEvent(1, number, value), 0);
        for (int k = 0; k < 4; ++k) { buf.clear(); p.processBlock(buf, m); m.clear(); }
        swell.push_back(p.matrix().stage().empty() ? 0 : p.matrix().stage()[0].amount);
      };
      send(11, 32); send(11, 127); send(7, 10); send(11, 0);
    }
    check("the expression pedal from the host sets the Picture amount; the volume does not",
          swell.size() == 4 && std::fabs(swell[0] - 0.5 * std::sqrt(0.25)) < 1e-12 && std::fabs(swell[1] - 0.5) < 1e-12
          && swell[2] == swell[1] && swell[3] == 0,
          "fold route " + num(swell[0]) + ", " + num(swell[1]) + ", " + num(swell[2]) + ", " + num(swell[3]));
  }

  std::printf("\n--- the sources ---\n");
  /* What the plugin plays, the left channel, for a preset and what the host
     sends; `unrouted` takes one routing away first, for the null. */
  const auto playLeft = [&](const char* preset, const std::vector<std::pair<int, juce::MidiMessage>>& played, int blocksToRun,
                            const char* unroutedFrom = nullptr, const char* unroutedTo = nullptr) {
    // A preset by name, or a setup written out as JSON where the preset is gone.
    ScopeProcessor p;
    if (preset[0] == '{') {
      const auto code = scope::encodeSetup(*scope::jsonParse(scope::utf8To16(preset)));
      if (code) p.setStateInformation(code->data(), static_cast<int>(code->size()));
    } else setenv("SCOPE_PRESET", corpusText(preset).c_str(), 1);
    p.prepareToPlay(rate, block);
    oldBoot();
    if (unroutedFrom) p.matrix().remove(unroutedFrom, unroutedTo);
    std::vector<float> got;
    juce::AudioBuffer<float> buf(2, block);
    for (int k = 0; k < blocksToRun; ++k) {
      const int start = k * block;
      buf.clear();
      juce::MidiBuffer m;
      for (const auto& [sample, msg] : played)
        if (sample >= start && sample < start + block) m.addEvent(msg, sample - start);
      p.processBlock(buf, m);
      for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
    }
    return got;
  };
  const auto apart = [](const std::vector<float>& a, const std::vector<float>& b, std::size_t from, std::size_t to) {
    double most = 0;
    for (std::size_t i = from; i < to && i < a.size() && i < b.size(); ++i) most = std::fmax(most, std::fabs(a[i] - b[i]));
    return most;
  };
  {
    /* "Wheel wah" routes the mod wheel to a band pass. Its routing is loaded
       before the wheel has moved, when there is no such source, and skipped;
       the wheel's first move at sample 20,000 has to bring it in. The same
       chord with the wheel left alone is the null - and the page itself did
       not hear the wheel here until it was fixed for this port. */
    const std::vector<std::pair<int, juce::MidiMessage>> chord { { 100, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) },
                                                                { 120, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)) } };
    auto wheeled = chord;
    wheeled.push_back({ 20000, juce::MidiMessage::controllerEvent(1, 1, 127) });
    const auto still = playLeft("Wheel wah", chord, 80), moved = playLeft("Wheel wah", wheeled, 80);
    const double before = apart(still, moved, 0, 20000), after = apart(still, moved, 20480 + block, 40960);
    check("a routing from the mod wheel loaded before it moved is heard from its first move, and not a sample before",
          before == 0 && after > 0.05, "before " + num(before) + ", after " + num(after));
  }
  {
    /* "Envelope sync sweep": the envelope on the sync, each note starting
       torn and settling. Held to the core told the same, which has the
       envelope as a source too; the same notes with that routing taken away
       are the null. */
    const Played swept = playDyad(1300, false, "Envelope sync sweep");
    const auto sweptWant = dyadReference(1300, false, "Envelope sync sweep");
    const std::vector<std::pair<int, juce::MidiMessage>> dyadNotes {
      { 100, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) }, { 1300, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)) },
      { 40000, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(0)) }, { 48000, juce::MidiMessage::noteOff(1, 57) } };
    const auto plain = playLeft("Envelope sync sweep", dyadNotes, total / block, "env.note", "gen.sync");
    double off = 0;
    for (std::size_t i = 0; i < swept.l.size(); ++i) off = std::fmax(off, std::fabs(swept.l[i] - sweptWant[0][i]) + std::fabs(swept.r[i] - sweptWant[1][i]));
    const double unswept = apart(swept.l, plain, 0, plain.size());
    check("the note envelope as a source sweeps the sync in the plugin as in the core, sample for sample",
          off == 0 && unswept > 0.05, "off by " + num(off) + "; without the routing it differs by " + num(unswept));
  }
  /* The level was held to the picture here - the newest 2048 frames of its
     left channel against a scope::Level of the test's own - until the
     second review's sweep: the instrument followed the level for the source
     F4b cut, and nothing read it after, so it no longer runs it. */

  std::printf("\n--- the hearing ---\n");
  {
    /* "Brightness swirls it": the hearing's brightness on the plane's twist.
       ("Brightness adds points" was the first choice, and showed nothing: the
       star's points are whole, and a brightness of 0.23 held to the
       picture's reach of a half adds less than half a point.) Read a block at a time and held to a scope::HearingSources of
       the test's own, stepped over the picture the page would be handed -
       the newest 4096 frames, left as the trigger's lane and the pair for the
       width - with the held key as its pitch: every value the same, exactly.
       And heard: the same with the routing taken away is the null. */
    const auto listen = [&](bool routed) {
      setenv("SCOPE_PRESET", corpusText("Brightness swirls it").c_str(), 1);
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, step);  // a step a block, so the ring is read between the instrument's steps (6 Nov)
      oldBoot();
      if (!routed) p->matrix().remove("hear.bright", "fx.pl1.twist");  // the Plane's instance's since the free rack's R1
      scope::Matrix ownMatrix;
      scope::HearingSources own(ownMatrix);
      own.hears(true);
      double off = 0;
      std::vector<float> out;
      juce::AudioBuffer<float> buf(2, step);
      for (int k = 0; k < 94 * block / step; ++k) {
        const auto picture = scopeResource("/picture.bin", *p);
        const std::size_t frames = picture->data.size() / sizeof(float) / 2;
        std::vector<float> l(scope::kHearN), r(scope::kHearN);
        for (std::size_t i = 0; i < l.size(); ++i) {
          std::memcpy(&l[i], picture->data.data() + ((frames - l.size() + i) * 2) * sizeof(float), sizeof(float));
          std::memcpy(&r[i], picture->data.data() + ((frames - l.size() + i) * 2 + 1) * sizeof(float), sizeof(float));
        }
        const double now = 1000.0 * k * step / rate;
        own.setNow(now);
        own.step(ownMatrix, true, true, l.data(), l.data(), r.data(), l.size(), rate, k == 0 ? 0 : 1000.0 * step / rate,
                 k * step > 100 ? std::optional<double>(scope::midiHz(57)) : std::nullopt, now);
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 100);
        p->processBlock(buf, m);
        for (int i = 0; i < step; ++i) out.push_back(buf.getSample(0, i));
        const auto& a = p->hearing();
        const auto& b = own.hearing();
        off = std::fmax(off, std::fabs(a.bright - b.bright) + std::fabs(a.pitch - b.pitch) + std::fabs(a.width - b.width)
                             + std::fabs(a.flux - b.flux) + std::fabs(a.bands[0] - b.bands[0]) + std::fabs(a.bands[1] - b.bands[1])
                             + std::fabs(a.bands[2] - b.bands[2]) + std::fabs(a.bands[3] - b.bands[3]));
      }
      return std::make_tuple(off, out, p->hearing().bright, p->hearing().pitch);
    };
    const auto [off, routed, bright, pitch] = listen(true);
    const auto [offU, plain, brightU, pitchU] = listen(false);
    // Read before the headroom (22 Nov, Instrument::kHeadroom): the heard pair is 3.5 dB down, and this bound was set on it at full.
    const double heard = apart(routed, plain, 0, routed.size()) / std::pow(10.0, -3.5 / 20);
    check("the hearing reads the picture as the page would, step by step, the held A3 its pitch; and brightness on the twist is heard",
          off == 0 && bright > 0.1 && std::fabs(pitch - std::log2(220 / scope::kPitchRef) / 2) < 1e-9 && heard > 0.05,
          "off by " + num(off) + ", brightness " + num(bright) + ", pitch " + num(pitch) + "; without the routing it differs by " + num(heard));
  }
  /* "Hits restart the pendulums" was held here: the onset on Swing again,
     refused because what it hears is the generator it would strike. G2 took
     the pendulums and the solid's kick, the two things a hit could strike,
     so the generator has no event destination left to refuse one. */

  std::printf("\n--- the host's parameters, and the state ---\n");
  {
    /* P8a's bank, with P8e's phaser and F7c's strike, softness and twist: the eleven in a group, the morph in one of its own,
       each a slider of the panel in its units, read back from the setup
       loaded: "Stretched echoes" has its echo at 45, the level and the cutoff
       at the page's defaults, the Picture amount where a hand would find it.
       The macros are no longer among them. Indexes are asked of the host's
       own list, so the morph's place is the host's, not this file's. */
    setenv("SCOPE_PRESET", corpusText("Stretched echoes").c_str(), 1);
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    oldBoot();
    std::string names, ids;
    for (auto* parameter : p.getParameters()) {
      auto* ranged = dynamic_cast<juce::RangedAudioParameter*>(parameter);
      names += (names.empty() ? "" : ", ") + parameter->getName(32).toStdString();
      ids += (ids.empty() ? "" : " ") + (ranged ? ranged->getParameterID().toStdString() : std::string("?"))
             + ":" + std::to_string(parameter->getVersionHint());
    }
    const auto& groups = p.getParameterTree().getSubgroups(false);
    std::string grouped;
    for (const auto* g : groups) {
      grouped += (grouped.empty() ? "" : "; ") + g->getName().toStdString() + ":";
      for (const auto* q : g->getParameters(false)) grouped += " " + q->getName(32).toStdString();
    }
    // P9 added the reverb's mix, version 4, before the morph; G7 the master Output, version 5, before the level;
    // and 12 Nov the Width, version 6, after the Output.
    // 18 Nov: the amp envelope's Attack and Release, version 7, appended after the morph so no index before them moved.
    // 19 Nov: LFO 1's Rate, version 8, appended after them, in a group of its own (lfo-drawn.md).
    check("the host's parameters are the loop's fourteen, the morph, the amp envelope's two, then LFO 1's Rate, each one of the panel's sliders, read back from the setup",
          p.getParameters().size() == 18
          && names == "Picture, Scan, Strike, Softness, Persistence, Output, Width, Level, Cutoff, Warp, Plane amount, Delay mix, Phaser mix, Reverb mix, Morph, Attack, Release, LFO 1 rate"
          && p.knob("attack")->get() == 8 && p.knob("release")->get() == 180
          // The base's LFO 1 at 0.2 Hz, its free rate in hundredths, as the panel's slider holds it.
          && p.knob("lfo1rate")->get() == 20 && p.slider("lfoRate0") == 20
          && p.knob("phaser")->get() == 0 && p.knob("reverb")->get() == 0
          // The Output at unity, its slider's top, which no setup moves.
          && p.knob("output")->get() == 100 && p.slider("output") == 100
          // The Width at fifty, the owner's default since 17 Nov.
          && p.knob("width")->get() == 50 && p.slider("stereoWidth") == 50
          // F7c's three, each its own slider: strike and softness differ at
          // the page's defaults (50 and 30), so one wired to the other's fails.
          && p.knob("strike")->get() == p.slider("scanStrike") && p.knob("softness")->get() == p.slider("scanSoft")
          // The twist renamed the Plane amount (1 Dec), on a slider of its own: the type's main amount.
          && p.knob("twist")->get() == p.slider("pl1-amount") && p.knob("strike")->get() != p.slider("scanSoft")
          && p.knob("echo")->get() == 45 && p.knob("level")->get() == 55 && p.knob("cutoff")->get() == 667
          // The Picture at the page's default: 36 since setup version 18 (18 Dec), 60 until then.
          && p.knob("picture")->get() == 36 && p.knob("scan")->get() == 0 && p.knob("bend")->get() == 0,
          names + "; echo " + num(p.knob("echo")->get()) + ", level " + num(p.knob("level")->get()) + ", cutoff "
          + num(p.knob("cutoff")->get()) + ", picture " + num(p.knob("picture")->get()));
    check("the morph is in a group of its own after the bank, and no macro is a parameter any more",
          grouped == "Instrument: Picture Scan Strike Softness Persistence Output Width Level Cutoff Warp Plane amount Delay mix Phaser mix Reverb mix; Setups: Morph; Amp envelope: Attack Release; LFO 1: LFO 1 rate"
          && p.knob("output") == p.getParameters()[5] && p.knob("width") == p.getParameters()[6] && p.knob("level") == p.getParameters()[7]
          && p.knob("phaser") == p.getParameters()[12] && p.knob("reverb") == p.getParameters()[13]
          && p.knob("morph") == p.getParameters()[14] && p.knob("attack") == p.getParameters()[15] && p.knob("release") == p.getParameters()[16]
          && p.knob("lfo1rate") == p.getParameters()[17]
          && ids.find("macro") == std::string::npos
          && ids == "picture:2 scan:2 strike:3 softness:3 persistence:2 output:5 width:6 level:1 cutoff:1 bend:2 twist:3 echo:1 phaser:2 reverb:4 morph:1 attack:7 release:7 lfo1rate:8",
          grouped + " | " + ids);
  }
  /* Every preset this file opens on by name is in the old library it reads
     them from (corpusFind, above). One that was not used to open on the boot
     preset instead, silently: "Brighten, grit, space, swirl" went with the
     macros (P8d) and three checks went on passing or failing over the wrong
     sound, one of them over a voice filter that was off; and "Hits restart
     the pendulums", cut in P5, had left one passing vacuously ever since.
     corpusSetup now stops the test on a name it cannot find, so this is the
     list said once, with the two that were lost as its null. */
  {
    std::string missing;
    for (const char* name : { "Wobble", "Intervals in turn", "A sine, sung", "Harmonic tone", "Brightness opens the ellipse",
                              "Brightness swirls it", "Stretched echoes", "Wah", "The fifth detunes itself",
                              "A drawn cycle", "Wheel wah", "Envelope sync sweep", "Playing, lag X\u2013Y",
                              "Playing, waveform" })
      if (!corpusFind(name)) missing += std::string(missing.empty() ? "" : ", ") + name;
    check("every preset the shell test opens on by name is in the old library it reads them from", missing.empty(), missing);
    check("and the two that were lost before are not, so the look-up can miss",
          !corpusFind("Brighten, grit, space, swirl") && !corpusFind("Hits restart the pendulums"));
  }
  /* The base (P8h): with nothing asked for, the plugin opens on the plain
     sine the page opens on - its state's code reads the base's fields - and
     asked for a setup, on that one instead, which is the null: a check that
     read the base whatever was loaded would fail it. */
  {
    const auto opened = [&](const char* asked) {
      if (asked) setenv("SCOPE_PRESET", asked, 1); else unsetenv("SCOPE_PRESET");
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      p.processBlock(buf, m);
      const auto decoded = scope::decodeSetup(p.pageState().code);
      if (decoded.kind != scope::DecodedSetup::Kind::Read) return std::string("unread");
      const auto field = [&](const char* k) {
        const scope::Json* v = decoded.setup.get(k);
        return v ? scope::utf16To8(scope::jsonStringify(*v)) : std::string("-");
      };
      // The quarter turn's switch (polyRound) went on 16 Nov: always on, and named by no setup.
      return field("shape") + " " + field("midiMode") + " " + field("polyRound") + " " + field("pictureAmount");
    };
    const std::string base = opened(nullptr), other = opened(corpusText("Harmonic tone").c_str());
    check("with nothing asked for, the plugin opens on the base, a plain still sine; asked for another, on that",
          base == "\"sine\" \"poly\" - 0" && other != base, base + " | " + other);
  }
  /* Each of the nine automated from block 20 over the dark saw fifth below
     (`opening`): heard from that block and not a sample before, and its slider
     where the host put it. The same unautomated is the null for both halves,
     and each target is somewhere the slider was not, so a parameter that
     wrote nothing could not pass on its slider. Persistence is only heard
     through what reads the screen, so Scan is turned up for it first; the
     morph needs two ends that differ, stored as a hand would. */
  struct Automated { std::vector<float> got; double before = 0, after = 0; };
  /* The slider each parameter must reach is named here, not looked up in
     kKnobs: read through the processor's own table, a parameter wired to the
     wrong slider was checked on that wrong slider, and passed. */
  /* The sound they are automated over: a dark saw fifth through the voice
     filter, with the echo's time set and drawn in X-Y. It was the preset
     "Brighten, grit, space, swirl" until P8d cut the macros' presets; it is
     written out here now, as that preset's own setup less its macros, and
     handed over as a host would hand a saved state over before the first
     block. Over the boot preset, whose filter is off, the cutoff is not
     heard at all - which is how its loss showed. */
  const auto opening = scope::encodeSetup(*scope::jsonParse(scope::utf8To16(
      R"({"shape":"ramp","freq":220,"interval":7,"timebase":4,"vcfType":1,"vcfCut":480,"delaySync":"1/4",)"
      R"("delayFeedback":40,"display":"xy","persistence":"0.12"})")));
  const auto automated = [&](const char* id, const char* slider, float value, const std::function<void(ScopeProcessor&)>& prep) {
    ScopeProcessor p;
    if (opening) p.setStateInformation(opening->data(), static_cast<int>(opening->size()));
    p.prepareToPlay(rate, block);
    if (prep) prep(p);
    Automated out;
    auto* knob = id ? p.knob(std::string_view(id)) : nullptr;
    out.before = slider ? p.slider(slider) : 0;
    juce::AudioBuffer<float> buf(2, block);
    for (int k = 0; k < 100; ++k) {
      if (k == 20 && knob) knob->setValueNotifyingHost(knob->convertTo0to1(value));
      buf.clear();
      juce::MidiBuffer m;
      if (k == 0) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 100); m.addEvent(juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)), 120); }
      p.processBlock(buf, m);
      for (int i = 0; i < block; ++i) out.got.push_back(buf.getSample(0, i));
    }
    out.after = slider ? p.slider(slider) : 0;
    return out;
  };
  {
    const auto scanOn = [](ScopeProcessor& p) { p.moveSlider("oscScan", 80); };
    // Storing an end puts the fader at it, so the fader goes back to A's end by hand, which walks the sliders back too.
    const auto morphEnds = [](ScopeProcessor& p) {
      p.storeMorph(false);
      p.moveSlider("vcfCut", 950); p.moveSlider("amp", 20); p.storeMorph(true);
      p.moveSlider("morphPos", 0);
    };
    struct Case { const char* id; const char* slider; float value; std::function<void(ScopeProcessor&)> prep; };
    const std::vector<Case> cases {
      { "picture", "pictureAmount", 0, nullptr }, { "scan", "oscScan", 100, nullptr }, { "persistence", "scanMemory", 90, scanOn },
      { "bend", "oscBend", 100, nullptr }, { "cutoff", "vcfCut", 900, nullptr }, { "level", "amp", 20, nullptr },
      { "echo", "dl1-mix", 100, nullptr }, { "phaser", "ph1-mix", 100, nullptr },
      { "reverb", "rv1-mix", 100, nullptr },
      { "morph", "morphPos", 100, morphEnds },
    };
    for (const auto& c : cases) {
      const auto still = automated(nullptr, nullptr, 0, c.prep);
      const auto moved = automated(c.id, c.slider, c.value, c.prep);
      const double early = apart(still.got, moved.got, 0, 20 * block), late = apart(still.got, moved.got, 20 * block, still.got.size());
      check(std::string("automating ") + c.id + " is heard from the block it is moved in, not a sample before, its slider where it was put",
            early == 0 && late > 0.01 && moved.after == c.value && moved.before != c.value,
            "before the move " + num(early) + ", after " + num(late) + "; slider " + num(moved.before) + " then " + num(moved.after));
    }
  }
  /* The master Output (G7), automated to 50 from block 20: heard from that
     block, quieter, a quarter of the same unautomated by the end, and the
     picture the same to the bit - the Output is what is heard and nothing
     else. The picture compared is the ring the page draws and the
     photocell reads, so a gain on the lanes would fail it; the null is the
     Level, automated the same way, which moves both. */
  {
    const auto withPicture = [&](const char* id, float value) {
      ScopeProcessor p;
      if (opening) p.setStateInformation(opening->data(), static_cast<int>(opening->size()));
      p.prepareToPlay(rate, block);
      unlimited(p);  // a quarter to the sample: the Output's, before the limiter, which is not linear
      std::vector<float> got;
      auto* knob = id ? p.knob(std::string_view(id)) : nullptr;
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 200; ++k) {
        if (k == 20 && knob) knob->setValueNotifyingHost(knob->convertTo0to1(value));
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 100); m.addEvent(juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)), 120); }
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
      }
      return std::make_pair(got, p.pictureSnapshot());
    };
    const auto still = withPicture(nullptr, 0), output = withPicture("output", 50), level = withPicture("level", 14);
    const std::size_t end = still.first.size(), tail = end - static_cast<std::size_t>(20 * block);
    bool quarter = true;
    for (std::size_t i = tail; i < end; ++i) quarter = quarter && output.first[i] == 0.25f * still.first[i];
    check("automating the Output is heard from its block, a quarter by the end, and the picture is the same to the bit",
          apart(still.first, output.first, 0, 20 * block) == 0 && apart(still.first, output.first, 20 * block, end) > 0.01 && quarter
          && output.second == still.second,
          "after the move " + num(apart(still.first, output.first, 20 * block, end)));
    check("null: the Level automated as far moves the picture too", level.second != still.second && apart(still.first, level.first, 20 * block, end) > 0.01);
    /* The Width (12 Nov) automated to nought: the picture the same to the
       bit and, once its glide has landed, both channels one, to the bit; the
       null is the same plugin left at its default (fifty since 17 Nov), whose channels differ.
       Since 16 Nov the Width is each note's, before the rack, and the Plane's
       twist, which the picture pushes on the opening sound, turns the pair
       after it: so on the base with the picture off, where nothing turns it. */
    const auto withWidth = [&](bool turned) {
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      if (const auto code = scope::encodeSetup(scope::baseSetup())) p.pageSetup(*code);
      unstaged(p);
      std::vector<float> l, r;
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 200; ++k) {
        if (k == 20 && turned) p.knob("width")->setValueNotifyingHost(p.knob("width")->convertTo0to1(0));
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 100); m.addEvent(juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)), 120); }
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) { l.push_back(buf.getSample(0, i)); r.push_back(buf.getSample(1, i)); }
      }
      return std::make_tuple(l, r, p.pictureSnapshot());
    };
    const auto [wl, wr, wpic] = withWidth(true);
    const auto [sl, sr, spic] = withWidth(false);
    bool mono = true;
    for (std::size_t i = tail; i < wl.size(); ++i) mono = mono && wl[i] == wr[i];
    check("automating the Width to nought puts one channel in both ears, to the bit, and the picture is the same to the bit",
          mono && wpic == spic && apart(wl, wr, 0, 20 * block) > 0.01,
          "before the move " + num(apart(wl, wr, 0, 20 * block)) + ", after " + num(apart(wl, wr, tail, wl.size()))
          + (wpic == spic ? ", the picture the same" : ", the picture moved"));
    check("null: left at its default, fifty, the channels differ", apart(sl, sr, 20 * block, end) > 0.01, num(apart(sl, sr, 20 * block, end)));
  }
  /* Kept with the project, beside the setup and never in it (G7): saved at
     50, a fresh plugin reopens at 50, its parameter with it; a preset then
     loaded leaves it; and a project saved at unity, opened into a plugin
     turned down, is at unity - the plugin's save writes it always. The null
     is that state with the Output taken out, which leaves the turned-down
     plugin where it was: the field is what does it. */
  {
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    const auto stateOf = [&](ScopeProcessor& p) { juce::MemoryBlock m; p.getStateInformation(m); return m; };
    ScopeProcessor a;
    a.prepareToPlay(rate, block);
    a.knob("output")->setValueNotifyingHost(a.knob("output")->convertTo0to1(50));
    a.processBlock(buf, none);
    const auto saved = stateOf(a);
    ScopeProcessor b;
    b.setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    b.prepareToPlay(rate, block);
    const bool reopened = b.knob("output")->get() == 50 && b.slider("output") == 50 && b.tone().output == 0.25;
    b.setCurrentProgram(1);
    b.processBlock(buf, none);
    const bool kept = b.slider("output") == 50 && b.tone().output == 0.25 && b.knob("output")->get() == 50;
    check("the Output is kept with the project: reopened at 50, its parameter with it, and a preset loaded after leaves it",
          reopened && kept, num(b.slider("output")) + ", parameter " + num(b.knob("output")->get()));
    ScopeProcessor u;
    u.prepareToPlay(rate, block);
    u.processBlock(buf, none);
    const auto unity = stateOf(u);
    const auto into = [&](const juce::MemoryBlock& state) {
      ScopeProcessor d;
      d.prepareToPlay(rate, block);
      d.knob("output")->setValueNotifyingHost(d.knob("output")->convertTo0to1(20));
      d.processBlock(buf, none);
      d.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
      d.processBlock(buf, none);
      return d.slider("output");
    };
    auto decoded = scope::decodeSetup(std::string_view(static_cast<const char*>(unity.getData()), unity.getSize()));
    decoded.setup.erase(u"pluginOutput");
    const auto stripped = scope::encodeSetup(decoded.setup);
    juce::MemoryBlock without;
    if (stripped) without.append(stripped->data(), stripped->size());
    const double atUnity = into(unity), atStripped = into(without);
    check("a project saved at unity opens at unity in a plugin turned down", atUnity == 100, num(atUnity));
    check("null: the same state without the Output leaves it turned down", atStripped == 20, num(atStripped));
    // The Width the same way (12 Nov): `pluginWidth`, saved, reopened and kept past a preset.
    ScopeProcessor wa;
    wa.prepareToPlay(rate, block);
    wa.knob("width")->setValueNotifyingHost(wa.knob("width")->convertTo0to1(30));
    wa.processBlock(buf, none);
    const auto wsaved = stateOf(wa);
    ScopeProcessor wb;
    wb.setStateInformation(wsaved.getData(), static_cast<int>(wsaved.getSize()));
    wb.prepareToPlay(rate, block);
    const bool wreopened = wb.knob("width")->get() == 30 && wb.slider("stereoWidth") == 30 && wb.tone().stereoWidth == 0.3;
    wb.setCurrentProgram(1);
    wb.processBlock(buf, none);
    const bool wkept = wb.slider("stereoWidth") == 30 && wb.tone().stereoWidth == 0.3 && wb.knob("width")->get() == 30;
    check("the Width is kept with the project: reopened at 30, its parameter with it, and a preset loaded after leaves it",
          wreopened && wkept, num(wb.slider("stereoWidth")) + ", parameter " + num(wb.knob("width")->get()));
    const auto intoW = [&](const juce::MemoryBlock& state) {
      ScopeProcessor d;
      d.prepareToPlay(rate, block);
      d.knob("width")->setValueNotifyingHost(d.knob("width")->convertTo0to1(20));
      d.processBlock(buf, none);
      d.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
      d.processBlock(buf, none);
      return d.slider("stereoWidth");
    };
    auto wdecoded = scope::decodeSetup(std::string_view(static_cast<const char*>(unity.getData()), unity.getSize()));
    wdecoded.setup.erase(u"pluginWidth");
    const auto wstripped = scope::encodeSetup(wdecoded.setup);
    juce::MemoryBlock wwithout;
    if (wstripped) wwithout.append(wstripped->data(), wstripped->size());
    const double wAtFull = intoW(unity), wAtStripped = intoW(wwithout);
    // Saved at its default, fifty since 17 Nov: a project with no pluginWidth opens there, not at the 20 it was narrowed to.
    check("a project saved at the Width's default opens at it in a plugin narrowed", wAtFull == 50, num(wAtFull));
    /* What the Width applies to, and the sound's own Width (16 Nov): the
       setup's, so kept in the project as the setup is - the switch pressed on
       the page and the sound's Width moved there, saved, and a fresh plugin
       reopened on that state is Drawn too at 40. The host's Width is still
       the player's: moved to 60 there, it moves the listening Width and not
       the sound's. The null: the same plugin saved on Heard reopens on Heard. */
    const auto drawnState = [&](bool drawn) {
      ScopeProcessor da;
      da.prepareToPlay(rate, block);
      if (drawn) da.pageClick("widthDrawn");
      da.pageSlider("soundWidth", u"40");
      da.processBlock(buf, none);
      return stateOf(da);
    };
    const auto reopen = [&](const juce::MemoryBlock& state) {
      auto d = std::make_unique<ScopeProcessor>();
      d->setStateInformation(state.getData(), static_cast<int>(state.getSize()));
      d->prepareToPlay(rate, block);
      d->processBlock(buf, none);
      return d;
    };
    const auto dOn = reopen(drawnState(true)), dOff = reopen(drawnState(false));
    check("the switch on Drawn too and the sound's Width are kept with the project: reopened Drawn too at 40",
          dOn->tone().widthDrawn && dOn->tone().drawnWidth == 0.4 && dOn->slider("soundWidth") == 40,
          std::string(dOn->tone().widthDrawn ? "drawn" : "heard") + " at " + num(dOn->slider("soundWidth")));
    check("null: saved on Heard it reopens on Heard", !dOff->tone().widthDrawn, dOff->tone().widthDrawn ? "drawn" : "heard");
    dOn->knob("width")->setValueNotifyingHost(dOn->knob("width")->convertTo0to1(60));
    dOn->processBlock(buf, none);
    check("and the host's Width is still the player's there: it moves the listening Width to 60 and leaves the sound's at 40",
          dOn->tone().stereoWidth == 0.6 && dOn->tone().drawnWidth == 0.4 && dOn->slider("stereoWidth") == 60,
          num(dOn->tone().stereoWidth) + ", " + num(dOn->tone().drawnWidth));
    check("null: the same state without the Width leaves it narrowed", wAtStripped == 20, num(wAtStripped));
  }
  {
    /* With the layers on, the panel's voice sliders show the layer being
       edited, and so do their parameters: B's level, set on the page, is the
       parameter's while B is shown, A's again once A is - read back as the
       panel turns - and a host move then is A's, B keeping its own. Without
       the read-back the parameter would still say B's 80 over A's slider,
       which is the null this was written against. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p.pageClick("midiPoly");
    p.pageControl("midiLayers", scope::Json::string(std::string_view("layer")));
    /* The header's Editing, and the Generator the upper hand's own (G6):
       linked, as every section starts, the level would be both hands'. */
    p.pageClick("editHandB");
    p.pageClick("linkGen");
    p.pageSlider("amp", u"80");
    p.processBlock(buf, none);
    const float onB = p.knob("level")->get();
    p.pageClick("editHandA");
    p.processBlock(buf, none);
    const float onA = p.knob("level")->get();
    p.knob("level")->setValueNotifyingHost(p.knob("level")->convertTo0to1(30));
    p.processBlock(buf, none);
    check("a layer's parameter shows the layer the panel shows, read back as it turns, and a host move is that layer's alone",
          onB == 80 && onA == 55 && p.tone().amp == 0.3 && p.toneB().amp == 0.8,
          "on B " + num(onB) + ", on A " + num(onA) + "; then A " + num(p.tone().amp) + ", B " + num(p.toneB().amp));
    /* And a host move in the very block the panel turns is the host's, on the
       layer turned to: the read-back leaves a parameter the host has just
       moved alone. Reading every parameter back would put B's 80 over it and
       lose the move - the mutant this was added for. */
    p.pageClick("editHandB");
    p.knob("level")->setValueNotifyingHost(p.knob("level")->convertTo0to1(40));
    p.processBlock(buf, none);
    check("a host move in the block the panel turns is kept, and is the turned-to layer's",
          p.knob("level")->get() == 40 && p.toneB().amp == 0.4 && p.tone().amp == 0.3,
          "parameter " + num(p.knob("level")->get()) + "; B " + num(p.toneB().amp) + ", A " + num(p.tone().amp));
    /* But a page's own move in that block is not the host's (11 Nov: the
       page's value reaches the parameter from the message thread at once,
       ahead of the block): the panel turned after it, the parameter reads
       back the turned-to hand, where keeping it as a host's move would show
       the other hand's 70 while the panel shows A. */
    p.pageSlider("amp", u"70");
    p.pageClick("editHandA");
    p.processBlock(buf, none);
    check("a page's move in the block the panel turns reads back as the turned-to hand's, not kept as the host's",
          p.knob("level")->get() == 30 && p.toneB().amp == 0.7 && p.tone().amp == 0.3,
          "parameter " + num(p.knob("level")->get()) + "; B " + num(p.toneB().amp) + ", A " + num(p.tone().amp));
  }
  {
    /* The state round trip. One plugin loads the dark saw fifth (`opening`),
       has Scan and the echo moved by the host and learns the mod wheel;
       its state, handed to a fresh plugin before it is prepared, is what
       that one loads instead of its own preset. Both then play the same
       notes: the same sound, sample for sample, the same parameters, the
       wheel learned. The fresh plugin without the state is the null. */
    const auto play = [&](ScopeProcessor& p, bool tweak) {
      std::vector<float> got;
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 80; ++k) {
        if (k == 0 && tweak) {
          p.knob("scan")->setValueNotifyingHost(p.knob("scan")->convertTo0to1(70));
          p.knob("echo")->setValueNotifyingHost(p.knob("echo")->convertTo0to1(30));
        }
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0 && tweak) m.addEvent(juce::MidiMessage::controllerEvent(1, 1, 0), 10);
        if (k == 10) { m.addEvent(juce::MidiMessage::noteOn(1, 60, static_cast<juce::uint8>(100)), 50); m.addEvent(juce::MidiMessage::noteOn(1, 67, static_cast<juce::uint8>(90)), 70); }
        if (k == 50) m.addEvent(juce::MidiMessage::noteOff(1, 60), 0);
        p.processBlock(buf, m);
        if (k >= 10) for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
      }
      return got;
    };
    ScopeProcessor a;
    if (opening) a.setStateInformation(opening->data(), static_cast<int>(opening->size()));
    a.prepareToPlay(rate, block);
    const auto heardA = play(a, true);
    juce::MemoryBlock state;
    a.getStateInformation(state);
    ScopeProcessor b, none;
    b.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    b.prepareToPlay(rate, block);
    const float prepared = b.knob("scan")->get();  // loaded by prepareToPlay itself, not left for the first block
    none.prepareToPlay(rate, block);
    const auto heardB = play(b, false), heardNone = play(none, false);
    bool same = true;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i) same = same && a.knob(i)->get() == b.knob(i)->get();
    // "the wheel learned" too, until F4b (7 Nov) cut learning controllers.
    check("a state handed to a fresh plugin is the setup it loads: the same sound, the same parameters",
          apart(heardA, heardB, 0, heardA.size()) == 0 && apart(heardA, heardNone, 0, heardA.size()) > 0.02 && same
          && b.knob("scan")->get() == 70 && b.knob("echo")->get() == 30 && state.getSize() > 20
          && prepared == 70,
          std::to_string(state.getSize()) + " bytes; apart by " + num(apart(heardA, heardB, 0, heardA.size())) + ", from one without it by "
          + num(apart(heardA, heardNone, 0, heardA.size())));
    /* A parameter applies when the host moves it, and not again: the slider
       moved since by something else - the morph, or a hand once the page is
       the plugin's face - stays where it was put. */
    {
      ScopeProcessor d;
      d.prepareToPlay(rate, block);
      juce::AudioBuffer<float> held(2, block);
      juce::MidiBuffer none2;
      d.knob("level")->setValueNotifyingHost(d.knob("level")->convertTo0to1(100));
      d.processBlock(held, none2);
      const double moved = d.slider("amp");
      d.moveSlider("amp", 20);
      d.processBlock(held, none2);
      check("a parameter applies when the host moves it and not again: the slider moved since stays where it was put",
            moved == 100 && d.slider("amp") == 20, num(moved) + ", then " + num(d.slider("amp")));
    }
    /* And handed over while it plays: loaded at the top of the next block,
       the parameters following. */
    ScopeProcessor c;
    c.prepareToPlay(rate, block);
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer m;
    c.processBlock(buf, m);
    const float before = c.knob("scan")->get();
    c.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    const float waiting = c.knob("scan")->get();
    c.processBlock(buf, m);
    check("a state handed over while it plays is loaded at the next block's top, and its parameters follow",
          before == 0 && waiting == 0 && c.knob("scan")->get() == 70 && c.knob("echo")->get() == 30,
          num(before) + ", " + num(waiting) + ", then " + num(c.knob("scan")->get()));
  }

  std::printf("\n--- the page as the plugin's face ---\n");
  {
    /* A slider moved on the page waits for the next block's top, then is a
       hand on that slider: the same sound, sample for sample, as the same
       move made there directly, and the host's parameter for it follows.
       The state the page is shown has it, without counting it as the host's,
       so the page does not apply its own move back to itself; a parameter
       the host moves counts. */
    const auto played = [&](int how) {
      // Over the dark saw fifth the automation checks play over (see `opening`).
      auto p = std::make_unique<ScopeProcessor>();
      if (opening) p->setStateInformation(opening->data(), static_cast<int>(opening->size()));
      p->prepareToPlay(rate, block);
      std::vector<float> got;
      juce::AudioBuffer<float> buf(2, block);
      double waiting = 0;
      ScopeProcessor::PageState before, after;
      for (int k = 0; k < 60; ++k) {
        if (k == 20) {
          before = p->pageState();
          if (how == 1) { p->pageSlider("vcfCut", u"900"); waiting = p->slider("vcfCut"); }
          if (how == 2) p->moveSlider("vcfCut", 900);
        }
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 100); m.addEvent(juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)), 120); }
        p->processBlock(buf, m);
        if (k == 20) after = p->pageState();
        for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
      }
      return std::make_tuple(got, waiting, before, after, std::move(p));
    };
    auto [paged, waiting, before, after, p] = played(1);
    auto [direct, w2, b2, a2, q] = played(2);
    auto [still, w3, b3, a3, r] = played(0);
    const auto decoded = scope::decodeSetup(after.code);
    const scope::Json* moved = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
    const bool says = moved && scope::utf16To8(scope::jsonStringify(*moved)) == "[[\"s\",\"vcfCut\",\"900\"]]";
    check("a slider moved on the page is the same move at the next block's top, sample for sample, its parameter following",
          apart(paged, direct, 0, paged.size()) == 0 && apart(paged, still, 20 * block, paged.size()) > 0.02 && waiting == 480
          && p->knob("cutoff")->get() == 900,
          "apart by " + num(apart(paged, direct, 0, paged.size())) + ", from unmoved by " + num(apart(paged, still, 20 * block, paged.size()))
          + "; before the block " + num(waiting) + ", cutoff parameter " + num(p->knob("cutoff")->get()));
    check("and the state the page is shown carries it, not counted as the host's; a parameter the host moves is counted",
          says && after.version == before.version && after.code != before.code && before.version >= 1,
          "version " + std::to_string(before.version) + " then " + std::to_string(after.version) + (says ? ", vcfCut at 900 in it" : ", not in it"));
    const int was = p->pageState().version, loadsWas = p->pageState().loads;
    p->knob("picture")->setValueNotifyingHost(p->knob("picture")->convertTo0to1(30));
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p->processBlock(buf, none);
    check("a parameter the host moves is counted as the host's, for the page to apply",
          p->pageState().version == was + 1, std::to_string(was) + " then " + std::to_string(p->pageState().version));
    /* As a knob and not a load (F0, 7 Nov): under automation the page
       restored its whole state at every count, four times a second. It
       moves the knobs named here instead, and restores only on a load. */
    const auto knobbed = p->pageState();
    check("and as a knob, not a load: the count of loads stands, and the slider it moved is named for the page to move alone",
          knobbed.loads == loadsWas && knobbed.moved == "pictureAmount",
          "loads " + std::to_string(loadsWas) + " then " + std::to_string(knobbed.loads) + ", moved '" + knobbed.moved + "'");
    juce::MemoryBlock saved;
    p->getStateInformation(saved);
    p->setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    p->processBlock(buf, none);
    const auto reloaded = p->pageState();
    check("a state the host loads is a load: counted, and the knobs moved before it forgotten",
          reloaded.loads == loadsWas + 1 && reloaded.moved.empty() && reloaded.version > knobbed.version,
          "loads " + std::to_string(reloaded.loads) + ", moved '" + reloaded.moved + "'");
  }
  {
    /* A setup loaded on the page - here "Wah"'s, as its code - is loaded in
       the plugin at the next block's top, as the plugin loads a preset: its
       parameters read back from it, and not counted as the host's. A code
       that does not read is refused and nothing is queued. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    const int was = p.pageState().version;
    const auto code = scope::encodeSetup(corpusSetup("Wah"));
    const bool refused = !p.pageSetup("not a code");
    const bool took = code && p.pageSetup(*code);
    const double before = p.slider("vcfCut");
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p.processBlock(buf, none);
    setenv("SCOPE_PRESET", corpusText("Wah").c_str(), 1);
    ScopeProcessor wah;
    wah.prepareToPlay(rate, block);
    oldBoot();
    bool same = true;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i) same = same && p.knob(i)->get() == wah.knob(i)->get();
    check("a setup loaded on the page is loaded at the next block's top as a preset is, its parameters following; a bad code is refused",
          refused && took && before == 667 && p.slider("vcfCut") == wah.slider("vcfCut") && p.slider("vcfCut") != 667 && same
          && p.pageState().version == was,
          "cutoff " + num(before) + " then " + num(p.slider("vcfCut")) + " (Wah's " + num(wah.slider("vcfCut")) + "); version "
          + std::to_string(was) + " then " + std::to_string(p.pageState().version));
  }
  {
    /* A menu, a switch and a button on the page wait for the next block's
       top like a slider, and are each the page's handler there; what the
       plugin does not know - a menu of the view, or no control at all - does
       nothing and is not kept. The state carries them, in order, and a fresh
       plugin given it plays the same, sample for sample, where one without
       it does not. */
    const auto play = [&](ScopeProcessor& p, bool hands) {
      std::vector<float> got;
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 60; ++k) {
        if (k == 0 && hands) {
          p.pageControl("shape", scope::Json::string(std::string_view("square")));
          p.pageControl("dl1-pingPong", scope::Json::boolean(true));
          p.pageClick("tuneEqual");
          p.pageControl("spectroSpan", scope::Json::string(std::string_view("30")));
          p.pageControl("nothing", scope::Json::string(std::string_view("x")));
          p.pageClick("nothing");
        }
        buf.clear();
        juce::MidiBuffer m;
        if (k == 2) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 10); m.addEvent(juce::MidiMessage::noteOn(1, 61, static_cast<juce::uint8>(100)), 30); }
        p.processBlock(buf, m);
        if (k >= 2) for (int i = 0; i < block; ++i) got.push_back(buf.getSample(0, i));
      }
      return got;
    };
    ScopeProcessor a;
    a.prepareToPlay(rate, block);
    const std::string shapeBefore = a.tone().shapeName;
    const int was = a.pageState().version;
    const auto heardA = play(a, true);
    const auto decoded = scope::decodeSetup(a.pageState().code);
    const scope::Json* hands = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
    const std::string kept = hands ? scope::utf16To8(scope::jsonStringify(*hands)) : "none";
    juce::MemoryBlock state;
    a.getStateInformation(state);
    ScopeProcessor b, none;
    b.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    b.prepareToPlay(rate, block);
    none.prepareToPlay(rate, block);
    const auto heardB = play(b, false), heardNone = play(none, false);
    check("a menu, a switch and a button on the page are their handlers in the plugin, and what it does not know is not kept",
          shapeBefore != "square" && a.tone().shapeName == "square" && a.tone().delayPingPong && !a.tone().just
          && kept == "[[\"c\",\"shape\",\"square\"],[\"c\",\"dl1-pingPong\",true],[\"k\",\"tuneEqual\"]]"
          && a.pageState().version == was,
          "shape " + shapeBefore + " then " + a.tone().shapeName + "; kept " + kept);
    check("and the state carries them: a fresh plugin given it plays the same, sample for sample, and one without it does not",
          apart(heardA, heardB, 0, heardA.size()) == 0 && apart(heardA, heardNone, 0, heardA.size()) > 0.02 && b.tone().shapeName == "square"
          && b.tone().delayPingPong && !b.tone().just,
          "apart by " + num(apart(heardA, heardB, 0, heardA.size())) + ", from one without it by " + num(apart(heardA, heardNone, 0, heardA.size())));
  }
  {
    /* LFO 1's Rate as a host knob (19 Nov, lfo-drawn.md, the owner's): the
       host moves the free rate, which plays while the LFO runs in hertz and
       is kept while it follows the tempo, taking over when it is let go, as
       the face's Rate knob does; on that knob's log law, so half the host's
       travel is the geometric middle of 0.01 and 8 Hz, not 4 Hz; and read
       back from a setup that names another rate. The null: the tempo's rate,
       not the knob's, is what plays while it is locked. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    auto* k = p.knob("lfo1rate");
    k->setValueNotifyingHost(k->convertTo0to1(300));
    p.processBlock(buf, none);
    const double free = p.lfoRate(0);
    const float middle = k->convertFrom0to1(0.5f);
    p.pageControl("lfoSync0", scope::Json::string(std::string_view("1/4")));
    p.processBlock(buf, none);
    k->setValueNotifyingHost(k->convertTo0to1(150));
    p.processBlock(buf, none);
    const double locked = p.lfoRate(0);
    p.pageControl("lfoSync0", scope::Json::string(std::string_view("")));
    p.processBlock(buf, none);
    const double back = p.lfoRate(0);
    scope::Json named = scope::baseSetup();
    named.set(u"l0r", scope::Json::number(37));
    if (const auto code = scope::encodeSetup(named)) p.pageSetup(*code);
    p.processBlock(buf, none);
    check("LFO 1's Rate, the host's: it moves the free rate, kept while the LFO follows the tempo and back when let go, on the log law, read back from a setup",
          free == 3 && locked != 1.5 && locked > 0 && back == 1.5 && std::fabs(middle - std::sqrt(800.0f)) < 1 && k->get() == 37 && p.lfoRate(0) == 0.37,
          "free " + num(free) + ", locked " + num(locked) + ", let go " + num(back) + ", the middle " + num(middle) + ", read back " + num(k->get()));
  }
  {
    /* A control moved twice is kept once, at its latest. But LFO 1's rate
       moved while it is synced is its free rate, so a rate between two of
       its sync menu's changes keeps its place, and so does the menu: all
       four come back. (It was the keyboard's drive between two kinds of
       generator, the solid driven and the waveform not, until G2.) */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    // A menu moved twice: the radial menu, to the fold and then the clip (the kaleidoscope's, until it was cut).
    p.pageControl("pl1-limit", scope::Json::string(std::string_view("2")));
    p.pageControl("pl1-limit", scope::Json::string(std::string_view("1")));
    p.pageControl("lfoSync0", scope::Json::string(std::string_view("1/4")));
    p.pageSlider("lfoRate0", u"50");
    p.pageControl("lfoSync0", scope::Json::string(std::string_view("")));
    p.pageSlider("lfoRate0", u"80");
    p.pageClick("tuneJust");
    p.pageClick("tuneEqual");  // the same set of buttons: the later is kept alone
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p.processBlock(buf, none);
    juce::MemoryBlock state;
    p.getStateInformation(state);
    ScopeProcessor q;
    q.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    q.prepareToPlay(rate, block);
    const auto decoded = scope::decodeSetup(p.pageState().code);
    const scope::Json* hands = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
    const std::size_t count = hands && hands->type == scope::Json::Type::Array ? hands->a.size() : 0;
    check("a control moved twice is kept once, a button once for its set, and LFO 1's rate kept in its place between its sync's: all come back",
          p.tone().planeLimit == 1 && q.tone().planeLimit == 1 && count == 6 && p.lfoRate(0) == 0.8 && q.lfoRate(0) == p.lfoRate(0)
          && !q.tone().just,
          std::to_string(count) + " kept; LFO 1 at " + num(p.lfoRate(0)) + " Hz, and " + num(q.lfoRate(0)) + " Hz come back");
    // And a setup loaded starts the list again: what was done to the last one is not done to it.
    const auto code = scope::encodeSetup(corpusSetup("Wah"));
    if (code) p.pageSetup(*code);
    p.processBlock(buf, none);
    const auto after = scope::decodeSetup(p.pageState().code);
    check("a setup loaded starts the list of hands again",
          after.kind == scope::DecodedSetup::Kind::Read && !after.setup.get("pluginHands") && p.tone().planeLimit == 0,
          after.kind == scope::DecodedSetup::Kind::Read && after.setup.get("pluginHands") ? "still listed" : "");
  }
  {
    /* The routings as an edit on the page left them, every digit of the depth
       kept, where a setup code's routings keep three places. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    p.pageRoutings("lfo1>gen.freq@0.123456789012345");
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p.processBlock(buf, none);
    juce::MemoryBlock state;
    p.getStateInformation(state);
    ScopeProcessor q;
    q.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    q.prepareToPlay(rate, block);
    const auto& r = p.matrix().routings();
    const auto& rq = q.matrix().routings();
    check("the routings edited on the page are the plugin's, every digit of the depth kept, and saved so",
          r.size() == 1 && r[0].amount == 0.123456789012345 && rq.size() == 1 && rq[0].amount == 0.123456789012345 && rq[0].destId == "gen.freq",
          std::to_string(r.size()) + " routing" + (r.empty() ? "" : ", depth " + scope::jsNumberToString(r[0].amount))
          + (rq.empty() ? "; none saved" : ", saved " + scope::jsNumberToString(rq[0].amount)));
  }
  {
    /* A state saved before P8d cut the macros: a version-5 setup code with
       two of them set and named, and routed. It loads as its nearest
       survivor - the macros' fields and their routings gone, the rest as
       written - and is saved so. The null is the same state stamped version
       6, which keeps what it says: a routing from a source the instrument has
       not got is kept by name, as one from a controller not yet moved is, so
       only the decode pass can be what dropped them. */
    const auto stateOf = [](int v) {
      const juce::String json = "{\"v\":" + juce::String(v) + ",\"mac1\":40,\"mac3\":100,\"macroNames\":\"Grit|Space\","
                                "\"freq\":330,\"mod\":\"macro.1>gen.vcf@0.700;lfo1>gen.amp@0.400;macro.2>gen.drive@0.800\"}";
      return juce::Base64::toBase64(json).toStdString();
    };
    const auto loaded = [&](int v) {
      const std::string code = stateOf(v);
      ScopeProcessor p;
      p.setStateInformation(code.data(), static_cast<int>(code.size()));
      p.prepareToPlay(rate, block);
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer none;
      p.processBlock(buf, none);
      std::string routes;
      for (const auto& r : p.matrix().routings()) routes += r.sourceId + ">" + r.destId + ";";
      const auto saved = scope::decodeSetup(p.pageState().code);
      const bool read = saved.kind == scope::DecodedSetup::Kind::Read;
      const scope::Json* mod = read ? saved.setup.get("mod") : nullptr;
      const std::string savedMod = mod && mod->type == scope::Json::Type::String ? scope::utf16To8(mod->s) : "";
      const bool fields = read && (saved.setup.get("mac1") || saved.setup.get("macroNames"));
      return std::make_tuple(routes, savedMod, fields, p.tone().freq);
    };
    const auto [routes5, saved5, fields5, freq5] = loaded(5);
    const auto [routes6, saved6, fields6, freq6] = loaded(6);
    check("a state saved with the macros loads without them - their routings and fields gone, the rest as written - and is saved so",
          routes5 == "lfo1>gen.amp;" && saved5.find("macro.") == std::string::npos && saved5.find("lfo1>gen.amp") != std::string::npos
          && !fields5 && freq5 == 330, routes5 + " / " + saved5);
    check("null: the same state marked version 6 keeps its macro routings, so the pass is what dropped them",
          routes6.find("macro.1>gen.vcf") != std::string::npos || saved6.find("macro.1>gen.vcf") != std::string::npos,
          routes6 + " / " + saved6 + (fields6 ? " (fields kept)" : "") + " at " + num(freq6));
  }
  {
    /* A state saved before the menus reached the plugin listed its sliders
       as "id=value;..." in `pluginSliders`. It still loads, and is saved
       again in the list that replaced it. */
    scope::Json old = corpusSetup("Harmonic tone");
    old.set("pluginSliders", scope::Json::string(std::string_view("vcfCut=900;amp=30")));
    const auto code = scope::encodeSetup(old);
    ScopeProcessor p;
    if (code) p.setStateInformation(code->data(), static_cast<int>(code->size()));
    p.prepareToPlay(rate, block);
    const auto decoded = scope::decodeSetup(p.pageState().code);
    const bool gone = decoded.kind == scope::DecodedSetup::Kind::Read && !decoded.setup.get("pluginSliders");
    const scope::Json* hands = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
    const std::string kept = hands ? scope::utf16To8(scope::jsonStringify(*hands)) : "none";
    check("a state saved with the old list of sliders loads them, and is saved in the new list",
          p.slider("vcfCut") == 900 && p.slider("amp") == 30 && gone
          && kept == "[[\"s\",\"vcfCut\",\"900\"],[\"s\",\"amp\",\"30\"]]",
          "cutoff " + num(p.slider("vcfCut")) + ", amp " + num(p.slider("amp")) + "; " + kept);
  }
  {
    /* With the layers on, the upper hand chosen on the page puts layer B on the
       plugin's panel as on the page's, so a slider and a menu moved there are
       B's; A's stay where they were. And it is kept: a fresh plugin given the
       state has B as it was left, and A. Without the button, the same hands
       are A's - the null. */
    const auto layered = [&](bool chooseB) {
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      p->pageClick("midiPoly");
      p->pageControl("midiLayers", scope::Json::string(std::string_view("layer")));
      // The header's Editing and the Generator the hand's own (G6), so the hands below are the one chosen's.
      if (chooseB) p->pageClick("editHandB");
      p->pageClick("linkGen");
      p->pageSlider("amp", u"80");
      p->pageControl("shape", scope::Json::string(std::string_view("square")));
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer none;
      p->processBlock(buf, none);
      return p;
    };
    auto withB = layered(true), withA = layered(false);
    juce::MemoryBlock state;
    withB->getStateInformation(state);
    ScopeProcessor q;
    q.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    q.prepareToPlay(rate, block);
    const auto& a = withB->tone();
    check("with the layers on, B chosen on the page puts B on the plugin's panel: a slider and a menu moved there are B's",
          withB->toneB().amp == 0.8 && withB->toneB().shapeName == "square" && a.amp == 0.55 && a.shapeName != "square"
          && withB->slider("amp") == 80 && withA->tone().amp == 0.8 && withA->toneB().amp != 0.8,
          "B " + num(withB->toneB().amp) + " " + withB->toneB().shapeName + ", A " + num(a.amp) + " " + a.shapeName
          + "; without the button A " + num(withA->tone().amp));
    check("and a fresh plugin given the state has B as it was left, on its panel, and A",
          q.toneB().amp == 0.8 && q.toneB().shapeName == "square" && q.tone().amp == 0.55 && q.slider("amp") == 80,
          "B " + num(q.toneB().amp) + ", A " + num(q.tone().amp) + ", panel " + num(q.slider("amp")));
  }
  {
    /* LFO 2's rate, a slider made when LFO 2 is chosen; and the fade, which
       the page keeps in its own storage and sends whole. Both are kept. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    const double before = p.lfoRate(1);
    p.pageSlider("lfoRate1", u"300");
    p.pageFade(R"({"mode":"both","envs":[{"delay":0.25,"attack":1.5,"attackMid":0.7,"decay":0.4,"decayMid":0.3,"sustain":0.6,)"
               R"("release":3,"releaseMid":0.2,"restart":true,"loop":false},{"attack":0.5}]})");
    p.pageFade("not json");
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    p.processBlock(buf, none);
    juce::MemoryBlock state;
    p.getStateInformation(state);
    ScopeProcessor q;
    q.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    q.prepareToPlay(rate, block);
    const auto& e = p.matrix().fadeEnvelope(0);
    check("LFO 2's rate moved on the page is LFO 2's in the plugin, and kept",
          before == 0.5 && p.lfoRate(1) == 3 && q.lfoRate(1) == 3, num(before) + " then " + num(p.lfoRate(1)) + ", kept " + num(q.lfoRate(1)));
    check("the fade sent from the page is the plugin's, both layers' envelopes, and kept; what does not read is not",
          p.matrix().fadeMode() == scope::FadeMode::Both && e.attack == 1.5 && e.sustain == 0.6 && e.restart
          && p.matrix().fadeEnvelope(1).attack == 0.5 && p.matrix().fadeEnvelope(1).release == 2
          && q.matrix().fadeMode() == scope::FadeMode::Both && q.matrix().fadeEnvelope(0).attack == 1.5,
          "attack " + num(e.attack) + ", B's " + num(p.matrix().fadeEnvelope(1).attack) + "; kept " + num(q.matrix().fadeEnvelope(0).attack));
  }

  std::printf("\n--- the band split ---\n");
  {
    /* The host's input split into the page's four bands (5j): 60 Hz and
       2 kHz together, the one in the Low band and the other in the High mid,
       each far enough from the other's crossover that a band soloed is the
       one tone and not the other. How often the output, or a served lane,
       rises through nought in a second says which tone it is. */
    const auto duo = [&](long long k) {
      const double t = static_cast<double>(k) / rate;
      return static_cast<float>(0.3 * std::sin(2 * 3.14159265358979323846 * 60 * t) + 0.3 * std::sin(2 * 3.14159265358979323846 * 2000 * t));
    };
    const auto rises = [&](const std::vector<float>& x) {
      int n = 0;
      for (std::size_t i = 1; i < x.size(); ++i) if (x[i - 1] < 0 && x[i] >= 0) ++n;
      return n * rate / static_cast<double>(x.size());
    };
    ScopeProcessor split;
    split.enableAllBuses();
    split.prepareToPlay(rate, block);
    unlimited(split);  // the four summed against the input, sample for sample, as the instrument makes them
    long long at = 0;
    // A second of blocks with the duo on both inputs, the output's left kept.
    const auto run = [&](ScopeProcessor& p, int blocks) {
      std::vector<float> out;
      juce::AudioBuffer<float> buf(2, block);
      for (int b = 0; b < blocks; ++b) {
        for (int i = 0; i < block; ++i) { buf.setSample(0, i, duo(at + i)); buf.setSample(1, i, duo(at + i)); }
        juce::MidiBuffer m;
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) out.push_back(buf.getSample(0, i));
        at += block;
      }
      return out;
    };
    const auto rms = [](const std::vector<float>& x) { double sum = 0; for (const float v : x) sum += v * v; return std::sqrt(sum / static_cast<double>(x.size())); };
    const int second = static_cast<int>(rate / block);
    split.pageClick("srcMic");
    split.pageControl("srcBands", scope::Json::string(std::u16string(u"1")));
    run(split, 8);
    const auto whole = run(split, second);
    const auto served = split.pictureServed();
    const std::size_t frames = ScopeProcessor::kPictureFrames;
    std::vector<float> low(frames), highMid(frames);
    // What is heard is the four bands summed - not the input, which second-order crossovers do not add back up to.
    double summed = served.size() == frames * 4 ? 0 : 1;
    for (std::size_t k = 0; k < frames && served.size() == frames * 4; ++k) {
      low[k] = served[k * 4]; highMid[k] = served[k * 4 + 2];
      const double sum = static_cast<double>(served[k * 4]) + served[k * 4 + 1] + served[k * 4 + 2] + served[k * 4 + 3];
      summed = std::fmax(summed, std::fabs(whole[whole.size() - frames + k] - sum));
    }
    check("the host's input split into bands: four lanes served, the Low the 60 Hz and the High mid the 2 kHz, and the four summed heard",
          split.bands() && served.size() == frames * 4 && std::abs(rises(low) - 60) < 8 && std::abs(rises(highMid) - 2000) < 30
            && summed < 1e-6 && rms(whole) > 0.15,
          num(static_cast<double>(served.size() / frames)) + " lanes; " + num(rises(low)) + " Hz and " + num(rises(highMid)) + " Hz served; "
            + "heard " + num(summed) + " from the bands summed, at " + num(rms(whole)) + " RMS to the input's 0.3");
    split.pageControl("laneMix", scope::Json::string(std::u16string(u"1,0,0,0")));
    run(split, 4);
    const auto lowHeard = run(split, second);
    split.pageControl("laneMix", scope::Json::string(std::u16string(u"0,0,1,0")));
    run(split, 4);
    const auto highHeard = run(split, second);
    check("a band soloed on the page is the band heard: the Low alone the 60 Hz, the High mid alone the 2 kHz",
          std::abs(rises(lowHeard) - 60) < 3 && std::abs(rises(highHeard) - 2000) < 10,
          num(rises(lowHeard)) + " Hz and " + num(rises(highHeard)) + " Hz");
    // Kept in the project: a state reopened splits the input again, before anything is pressed.
    juce::MemoryBlock saved;
    split.getStateInformation(saved);
    ScopeProcessor reopened;
    reopened.enableAllBuses();
    reopened.setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    reopened.prepareToPlay(rate, block);
    run(reopened, 2);
    const bool reopenedSplit = reopened.bands() && reopened.pictureServed().size() == frames * 4;
    split.pageClick("srcMic");
    run(split, 2);
    check("the split is kept in the project and comes back with it, and Mic is the input whole again",
          reopenedSplit && !split.bands() && split.drawsInput() && split.pictureServed().size() == frames * 2,
          std::string(reopenedSplit ? "split" : "whole") + " reopened; " + (split.bands() ? "split" : "whole") + " after Mic");
  }

  std::printf("\n--- two layers drawn ---\n");
  {
    /* Poly, split at middle C, a note each side: the page draws a figure
       each, so the plugin serves four lanes, A's pair then B's - the page
       reads the count off the length. Until 5m it served A's pair whatever
       the layout, and layer B was heard and never drawn. Then A against B,
       one pair again: the generator puts A on X and B on Y. */
    ScopeProcessor layered;
    layered.prepareToPlay(rate, block);
    unstaged(layered);
    layered.pageClick("midiPoly");
    layered.pageControl("midiLayers", scope::Json::string(std::u16string(u"split")));
    juce::AudioBuffer<float> buf(2, block);
    const auto blocks = [&](int n, bool notes) {
      for (int b = 0; b < n; ++b) {
        juce::MidiBuffer m;
        if (notes && b == 0) {
          m.addEvent(juce::MidiMessage::noteOn(1, 48, static_cast<juce::uint8>(100)), 0);
          m.addEvent(juce::MidiMessage::noteOn(1, 72, static_cast<juce::uint8>(100)), 0);
        }
        buf.clear();
        layered.processBlock(buf, m);
      }
    };
    blocks(static_cast<int>(rate / block), true);
    const std::size_t frames = ScopeProcessor::kPictureFrames;
    const auto served = layered.pictureServed();
    const auto lane = [&](const std::vector<float>& all, std::size_t count, std::size_t c) {
      std::vector<float> out;
      for (std::size_t k = frames - 8192; k < frames; ++k) out.push_back(all[k * count + c]);
      return out;
    };
    const auto hz = [&](const std::vector<float>& x) {
      int n = 0, first = -1, last = -1;
      for (std::size_t i = 1; i < x.size(); ++i)
        if (x[i - 1] < 0 && x[i] >= 0) { ++n; if (first < 0) first = static_cast<int>(i); last = static_cast<int>(i); }
      return n > 2 ? (n - 1) * rate / (last - first) : 0.0;
    };
    const bool four = served.size() == frames * 4;
    const double a = four ? hz(lane(served, 4, 0)) : 0, b = four ? hz(lane(served, 4, 2)) : 0;
    check("two layers drawn a figure each are served as four lanes: A's pair at its note, B's at its",
          four && std::abs(a - 130.81) < 2 && std::abs(b - 523.25) < 6,
          std::to_string(served.size() / frames) + " lanes; A " + std::to_string(a) + " Hz, B " + std::to_string(b) + " Hz");
    layered.pageControl("midiLayerPair", scope::Json::string(std::u16string(u"against")));
    blocks(4, false);
    const auto against = layered.pictureServed();
    check("and A against B is one pair again", against.size() == frames * 2, std::to_string(against.size() / frames) + " lanes");
  }

  std::printf("\n--- the input ---\n");
  {
    /* The host's input bus, turned on, carrying a saw on the left and a
       triangle on the right - two signals unlike each other and unlike
       anything the generator plays, so the output says which it is. The
       page's Mic and Tone buttons choose what is drawn: the input, through
       the plane, or the generator. */
    const auto saw = [](long long k) { return static_cast<float>(0.5 * (2 * std::fmod(static_cast<double>(k), 100.0) / 100.0 - 1)); };
    const auto tri = [](long long k) { const double u = std::fmod(static_cast<double>(k), 73.0) / 73.0;
                                       return static_cast<float>(0.5 * (u < 0.5 ? 4 * u - 1 : 3 - 4 * u)); };
    struct Fed { double apart = 0, peak = 0; std::vector<float> outL; };
    // Blocks with the input in the buffer, as a host hands it over; how far the output is from the input, and how loud.
    const auto feed = [&](ScopeProcessor& p, long long& at, int blocks, const std::function<void(ScopeProcessor&, int)>& hands) {
      Fed f;
      juce::AudioBuffer<float> buf(2, block);
      for (int b = 0; b < blocks; ++b) {
        if (hands) hands(p, b);
        for (int i = 0; i < block; ++i) { buf.setSample(0, i, saw(at + i)); buf.setSample(1, i, tri(at + i)); }
        juce::MidiBuffer m;
        if (b == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, 1.0f), 0);
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) {
          f.apart = std::fmax(f.apart, std::fabs(buf.getSample(0, i) - saw(at + i)) + std::fabs(buf.getSample(1, i) - tri(at + i)));
          f.peak = std::fmax(f.peak, std::fabs(buf.getSample(0, i)));
          f.outL.push_back(buf.getSample(0, i));
        }
        at += block;
      }
      return f;
    };
    ScopeProcessor fx;
    fx.enableAllBuses();
    fx.prepareToPlay(rate, block);
    unstaged(fx);
    long long at = 0;
    const Fed tone = feed(fx, at, 8, nullptr);
    check("with the input on and the generator drawn, the output is the generator's, not the input",
          !fx.drawsInput() && tone.apart > 0.3 && fx.getTotalNumInputChannels() == 2,
          "apart by " + num(tone.apart) + ", " + std::to_string(fx.getTotalNumInputChannels()) + " inputs");
    // Mic from the page: the input drawn, and heard, exactly, with nothing on the plane.
    const scope::ModSource* pitch = fx.matrix().source("hear.pitch");
    const bool loopBefore = pitch && pitch->picture();
    fx.pageClick("srcMic");
    feed(fx, at, 1, nullptr);
    const bool loopAfter = pitch && pitch->picture();
    const Fed drawn = feed(fx, at, 8, nullptr);
    const auto snapshot = fx.pictureSnapshot();
    double pictured = 0;
    for (std::size_t k = 0; k < 4096; ++k) {
      const long long i = at - 4096 + static_cast<long long>(k);
      const std::size_t s0 = (ScopeProcessor::kPictureFrames - 4096 + k) * 2;
      pictured = std::fmax(pictured, std::fabs(snapshot[s0] - saw(i)) + std::fabs(snapshot[s0 + 1] - tri(i)));
    }
    check("Mic on the page draws the input and hears it, sample for sample, left as left",
          fx.drawsInput() && drawn.apart == 0 && pictured == 0 && drawn.peak > 0.4,
          "output apart by " + num(drawn.apart) + ", picture by " + num(pictured));
    check("and what it hears is no longer a loop through its own sound: the hearing's sources are counted as loops only before",
          loopBefore && !loopAfter, std::string(loopBefore ? "loop" : "not") + " before, " + (loopAfter ? "loop" : "not") + " after");
    // Through the plane: both halves mirrored, the input no longer comes out as it went in (the kaleidoscope, until it was cut).
    // Mirror is Custom's since the Plane's types (1 Dec), so the type first.
    fx.pageControl("pl1-type", scope::Json::string(std::u16string(u"custom")));
    fx.pageControl("pl1-mirror", scope::Json::string(std::u16string(u"3")));
    feed(fx, at, 1, nullptr);
    const long long from = at;
    const Fed folded = feed(fx, at, 8, nullptr);
    check("and through the plane: mirrored, the input comes out folded", folded.apart > 0.1 && folded.peak > 0.1,
          "apart by " + num(folded.apart));
    /* Prepared again while it draws its input - a host changing its rate - it
       still draws it, and still counts what it hears as no loop. */
    {
      ScopeProcessor again2;
      again2.enableAllBuses();
      again2.prepareToPlay(rate, block);
      again2.pageClick("srcMic");
      long long k = 0;
      feed(again2, k, 2, nullptr);
      again2.prepareToPlay(rate / 2, block);
      feed(again2, k, 2, nullptr);
      const scope::ModSource* heard = again2.matrix().source("hear.pitch");
      check("prepared again while drawing its input, it still draws it and still hears no loop",
            again2.drawsInput() && heard && !heard->picture());
    }
    // The state carries the source, and a project reopened draws its input again, through the same plane.
    const auto state = fx.pageState();
    const auto decoded = scope::decodeSetup(state.code);
    const scope::Json* drawnFlag = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginInput") : nullptr;
    juce::MemoryBlock saved;
    fx.getStateInformation(saved);
    ScopeProcessor reopened;
    reopened.enableAllBuses();
    reopened.setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    reopened.prepareToPlay(rate, block);
    long long again = from;
    const Fed second = feed(reopened, again, 8, nullptr);
    double same = second.outL.size() == folded.outL.size() ? 0 : 1;
    for (std::size_t i = 0; i < second.outL.size() && i < folded.outL.size(); ++i) same = std::fmax(same, std::fabs(second.outL[i] - folded.outL[i]));
    check("the state says the input is drawn, and the plugin reopened from it draws its input through the same plane",
          drawnFlag && drawnFlag->type == scope::Json::Type::Bool && drawnFlag->b && reopened.drawsInput() && second.apart > 0.1,
          "reopened apart from the input by " + num(second.apart));
    // Not compared sample for sample with the first: the plane's oscillators have run a different time.
    // Tone from the page: back to the generator - its held note, not the input.
    fx.pageClick("srcTone");
    feed(fx, at, 1, nullptr);
    const Fed back = feed(fx, at, 4, nullptr);
    const auto backDecoded = scope::decodeSetup(fx.pageState().code);
    check("Tone on the page draws the generator again, and the state says nothing of an input",
          !fx.drawsInput() && back.apart > 0.3 && back.peak > 0.05 && backDecoded.kind == scope::DecodedSetup::Kind::Read
          && backDecoded.setup.get("pluginInput") == nullptr, "apart from the input by " + num(back.apart));

    /* The generator's live-input modes: the waveform whose pitch the input's
       FM moves, against the same with the mode off, and the same with the
       input bus off. The null is the mode off, where the input must change
       nothing. On the note every fed run holds, where until G2 it was a
       figure, which played whether or not one was held. */
    const auto played = [&](bool busOn, const char* mode) {
      ScopeProcessor p;
      if (busOn) p.enableAllBuses();
      p.prepareToPlay(rate, block);
      long long k = 0;
      return feed(p, k, 12, [&](ScopeProcessor& q, int b) {
        if (b == 0) q.pageControl("inputMode", scope::Json::string(scope::utf8To16(mode)));
      }).outL;
    };
    const auto most = [](const std::vector<float>& a, const std::vector<float>& b) {
      double m = a.size() == b.size() ? 0 : 1;
      for (std::size_t i = 0; i < a.size() && i < b.size(); ++i) m = std::fmax(m, std::fabs(a[i] - b[i]));
      return m;
    };
    const double moved = most(played(true, "1"), played(false, "1")), still = most(played(true, "0"), played(false, "0"));
    check("drawing the generator, the input reaches it: FM from the input moves the waveform, and with the mode off changes nothing",
          moved > 0.05 && still == 0, "moved " + num(moved) + ", mode off " + num(still));
    /* The band split, the one way left to draw lanes since P5 cut the rack:
       what it hears is never a loop through its own sound, as the generator
       is; a setup loaded over it keeps its four lanes in the view, though a
       setup says two lanes' worth; and the X-Y pair's menus offer the fourth.
       These were the rack's checks, asked of the lanes that remain. */
    {
      const auto split = [&](const std::function<void(ScopeProcessor&)>& then, int blocks) {
        auto p = std::make_unique<ScopeProcessor>();
        p->enableAllBuses();
        p->prepareToPlay(rate, block);
        p->pageClick("srcMic");
        p->pageControl("srcBands", scope::Json::string(std::u16string(u"1")));
        then(*p);
        juce::AudioBuffer<float> b3(2, block);
        for (int b = 0; b < blocks; ++b) { b3.clear(); juce::MidiBuffer m; p->processBlock(b3, m); }
        return p;
      };
      ScopeProcessor own;
      own.prepareToPlay(rate, block);
      juce::AudioBuffer<float> b4(2, block);
      for (int b = 0; b < 2; ++b) { b4.clear(); juce::MidiBuffer m; own.processBlock(b4, m); }
      const scope::ModSource* ownEar = own.matrix().source("hear.pitch");
      const auto banded = split([](ScopeProcessor&) {}, 2);
      const scope::ModSource* splitEar = banded->matrix().source("hear.pitch");
      check("the generator heard is a loop through its own sound, and the band split, an input, is not",
            ownEar && ownEar->picture() && splitEar && !splitEar->picture() && banded->bands() && banded->lanes() == 4,
            std::string(ownEar && ownEar->picture() ? "loop" : "not") + " on the generator, "
            + (splitEar && splitEar->picture() ? "loop" : "not") + " on the split, " + num(banded->lanes()) + " lanes");
      const auto loaded = split([](ScopeProcessor& p) {
        if (const auto code = scope::encodeSetup(corpusSetup("Wah"))) p.pageSetup(*code);
        p.pageControl("xyY", scope::Json::string(std::u16string(u"3"))); }, 4);
      check("a setup loaded over the band split keeps its four lanes in the view, and the pair can take the fourth",
            loaded->view().lanes == 4 && loaded->view().capture.channels.size() == 4 && loaded->view().xy[1] == 3,
            num(loaded->view().lanes) + " lanes, " + num(static_cast<double>(loaded->view().capture.channels.size())) + " rows, the pair's Y "
            + num(loaded->view().xy[1]));
    }
    /* One channel, as the page's worklet takes it: the stereo pair summed and
       halved. The same FM from a mono input bus carrying that mix is the same
       sound to the sample; carrying the left alone, it is not. */
    const auto monoPlayed = [&](bool mix) {
      ScopeProcessor p;
      juce::AudioProcessor::BusesLayout layout;
      layout.inputBuses.add(juce::AudioChannelSet::mono());
      layout.outputBuses.add(juce::AudioChannelSet::stereo());
      p.setBusesLayout(layout);
      p.prepareToPlay(rate, block);
      std::vector<float> outL;
      juce::AudioBuffer<float> buf(2, block);
      for (int b = 0; b < 12; ++b) {
        if (b == 0) p.pageControl("inputMode", scope::Json::string(std::u16string(u"1")));
        buf.clear();
        for (int i = 0; i < block; ++i) {
          const long long k = static_cast<long long>(b) * block + i;
          buf.setSample(0, i, mix ? (saw(k) + tri(k)) * 0.5f : saw(k));
        }
        juce::MidiBuffer m;
        if (b == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, 1.0f), 0);
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) outL.push_back(buf.getSample(0, i));
      }
      return std::make_pair(outL, p.getTotalNumInputChannels());
    };
    /* A mono input drawn: the one channel on both sides, as the page's insert
       makes two identical halves of a mono microphone. */
    {
      ScopeProcessor mono;
      juce::AudioProcessor::BusesLayout layout;
      layout.inputBuses.add(juce::AudioChannelSet::mono());
      layout.outputBuses.add(juce::AudioChannelSet::stereo());
      mono.setBusesLayout(layout);
      mono.prepareToPlay(rate, block);
      unstaged(mono);
      mono.pageClick("srcMic");
      juce::AudioBuffer<float> buf(2, block);
      double apart = 0, peak = 0;
      for (int b = 0; b < 4; ++b) {
        buf.clear();
        for (int i = 0; i < block; ++i) buf.setSample(0, i, saw(static_cast<long long>(b) * block + i));
        juce::MidiBuffer m;
        mono.processBlock(buf, m);
        if (b == 0) continue;
        for (int i = 0; i < block; ++i) {
          const float want = saw(static_cast<long long>(b) * block + i);
          apart = std::fmax(apart, std::fabs(buf.getSample(0, i) - want) + std::fabs(buf.getSample(1, i) - want));
          peak = std::fmax(peak, std::fabs(buf.getSample(1, i)));
        }
      }
      check("a mono input drawn comes out on both sides", apart == 0 && peak > 0.4, "apart by " + num(apart));
    }
    const auto mixed = monoPlayed(true), leftOnly = monoPlayed(false);
    const double asMono = most(played(true, "1"), mixed.first), asLeft = most(played(true, "1"), leftOnly.first);
    check("a stereo input reaches the generator as one channel, the pair summed and halved: a mono bus carrying that is the same sound",
          mixed.second == 1 && asMono == 0 && asLeft > 0.01, "apart by " + num(asMono) + "; the left alone, " + num(asLeft));
  }

  std::printf("\n--- the page and the picture ---\n");
  const auto page = scopeResource("/", processor);
  const std::string head = page ? std::string(reinterpret_cast<const char*>(page->data.data()), 15) : "";
  check("the page is served from inside the plugin, as HTML in UTF-8", page && page->mimeType == "text/html; charset=utf-8"
        && page->data.size() > 100000 && juce::String(head).toLowerCase().startsWith("<!doctype html"),
        page ? std::to_string(page->data.size()) + " bytes" : "none");
  check("and nothing else is: an unknown path is refused", !scopeResource("/elsewhere.js", processor));

  // ASCII throughout, with the script's own characters escaped as script and
  // the markup's as markup - read against the page as it is in the binary,
  // which is the null: that one has characters past ASCII in it.
  std::size_t wide = 0, wideInBinary = 0;
  for (const auto b : page->data) wide += static_cast<unsigned char>(b) > 127 ? 1 : 0;
  for (int i = 0; i < BinaryData::scope_htmlSize; ++i) wideInBinary += static_cast<unsigned char>(BinaryData::scope_html[i]) > 127 ? 1 : 0;
  const std::string served(reinterpret_cast<const char*>(page->data.data()), page->data.size());
  check("the page is served as pure ASCII, the script's middle dot as \\u00B7 and nothing lost",
        // The readout line's joining dot; the colophon's was the witness until F1 took it off the face.
        wide == 0 && wideInBinary > 0 && served.find("bits.join(\" \\u00B7 \")") != std::string::npos,
        std::to_string(wideInBinary) + " bytes past ASCII in the binary, " + std::to_string(wide) + " served");
  const char* mixed = "<p>\xC2\xB7</p><script>'\xE2\x88\x92\xF0\x9F\x8E\xB5'</script>\xC3\x97";
  const std::string sample = asciiPage(mixed, std::strlen(mixed));
  check("and each character in the language it stands in: an entity in markup, an escape in a script, a pair past the first plane",
        sample == "<p>&#xB7;</p><script>'\\u2212\\uD83C\\uDFB5'</script>&#xD7;", sample);

  /* The picture is the generator's picture pair, left as left: the dyad's
     right channel is a quarter-cycle on from its left, so a picture handed
     over swapped, or as the heard pair of one channel twice, is told apart. */
  const std::vector<float>& frames = midNote;
  const std::size_t n = ScopeProcessor::kPictureFrames;
  double mismatch = frames.size() == n * 2 ? 0 : 1, swapped = 0, moving = 0;
  for (std::size_t k = 0; k < n && frames.size() == n * 2; ++k) {
    const std::size_t i = midNoteEnd - n + k;
    moving = std::fmax(moving, std::fabs(expected[2][i]));
    mismatch = std::fmax(mismatch, std::fabs(frames[k * 2] - expected[2][i]) + std::fabs(frames[k * 2 + 1] - expected[3][i]));
    swapped = std::fmax(swapped, std::fabs(frames[k * 2] - expected[3][i]));
  }
  check("the picture is the last " + std::to_string(n) + " frames of the picture pair, oldest first, left as left",
        mismatch <= 0.0 && swapped > 0.1 && moving > 0.25,
        "mismatch " + num(mismatch) + ", swapped would be " + num(swapped) + ", taken at " + num(moving));

  /* The oscillators, served for the page to move the picture's destinations
     with (5s): the plugin's own, as they stand at the picture's newest frame.
     Read across two blocks, each must have moved by exactly its own rate's
     worth of one block - which a copy stepped anywhere else, or LFO 2's read
     as LFO 1's, could not do - and the bytes served must be those values. */
  {
    ScopeProcessor osc;
    osc.prepareToPlay(rate, block);
    juce::AudioBuffer<float> buf(2, block);
    // Ten, then since 5b the clock's twelve and the face's picture, and since 18 Nov the drawn envelopes' five places, read below;
    // since 19 Nov each LFO's drawn levels after them (Instrument::lfoLevels), read at the end of this block;
    // since 23 Nov each hand's newest note's velocity (Instrument::envelopeStruck); since 24 Nov the voice budget; since 8 Dec
    // the Rotary's rotors (Instrument::rotorsServed), last, read at the end of this block.
    constexpr std::size_t kPlacesAt = 10 + scope::Instrument::kClockServed + scope::Instrument::kFaceServed;
    constexpr std::size_t kBudgetAt = kPlacesAt + 5 + scope::Instrument::kLfoLevels + 2;
    constexpr std::size_t kRotorsAt = kBudgetAt + scope::Instrument::kBudgetServed;
    constexpr std::size_t kLfosBin = (kRotorsAt + scope::Instrument::kRotorsServed) * sizeof(double);
    const auto placesServed = [&] {
      const auto r = scopeResource("/lfos.bin", osc);
      std::array<double, 5> v {};
      if (r && r->data.size() == kLfosBin) std::memcpy(v.data(), r->data.data() + kPlacesAt * sizeof(double), sizeof v);
      return v;
    };
    const auto served = [&] {
      // The oscillators' six first; the envelope's four after them since 12 Nov, read below.
      const auto r = scopeResource("/lfos.bin", osc);
      std::array<double, 6> v {};
      if (r && r->data.size() >= 10 * sizeof(double)) std::memcpy(v.data(), r->data.data(), sizeof v);
      return std::make_pair(v, r ? r->data.size() : 0);
    };
    for (int k = 0; k < 3; ++k) { buf.clear(); juce::MidiBuffer m; osc.processBlock(buf, m); }
    const auto [before, size] = served();
    buf.clear();
    juce::MidiBuffer m;
    osc.processBlock(buf, m);
    const auto [after, sizeAfter] = served();
    const double step = scope::kTwoPi * block / rate;
    const double off1 = std::fabs(after[0] - before[0] - osc.lfoRate(0) * step);
    const double off2 = std::fabs(after[3] - before[3] - osc.lfoRate(1) * step);
    const double asOther = std::fabs(after[0] - before[0] - osc.lfoRate(1) * step);
    check("the page is served the plugin's oscillators: each a block on by its own rate, the bytes the values at the newest frame",
          size == kLfosBin && sizeAfter == kLfosBin && off1 < 1e-12 && off2 < 1e-12 && asOther > 1e-4 && before[0] > 0
          && after == osc.lfosServed() && osc.lfoRate(0) != osc.lfoRate(1),
          "LFO 1 off by " + num(off1) + ", LFO 2 by " + num(off2) + "; LFO 1 at LFO 2's rate would be off by " + num(asOther));
    /* And each value in its place. Past two seconds LFO 2, at half a hertz,
       has come round once and drawn a held value, where LFO 1, at a fifth,
       has not; and each value is its sine at its phase. Phase, held and value
       swapped about, or one oscillator's in the other's slots, reads wrong. */
    for (int k = 0; k < 200; ++k) { buf.clear(); juce::MidiBuffer more; osc.processBlock(buf, more); }
    const auto [late, lateSize] = served();
    const double sineOff = std::fmax(std::fabs(late[2] - std::sin(late[0])), std::fabs(late[5] - std::sin(late[3])));
    check("and each one's phase, held value and value in its place: LFO 2 round once and holding, LFO 1 not yet",
          lateSize == kLfosBin && sineOff < 1e-12 && late[1] == 0 && late[4] != 0 && late[3] < late[0]
          && std::fabs(late[0] - std::sin(late[2])) > 1e-3,
          "phases " + num(late[0]) + ", " + num(late[3]) + "; held " + num(late[1]) + ", " + num(late[4])
          + "; values off their sines by " + num(sineOff));
    /* The envelope after them (12 Nov): level, gate, stage and velocity, as
       the instrument has them at the picture's newest frame. A note struck
       at velocity 100 is in its attack or decay with its level under its
       velocity and above nought; let go, it is in its release, still gated,
       the velocity kept. Slots swapped about - the stage read as the level,
       or the velocity as the stage - read a stage that is not a whole
       number or a level past the velocity. The null is the same bytes
       before any note: at rest, stage nought and level nought. */
    const auto envServed = [&] {
      const auto r = scopeResource("/lfos.bin", osc);
      std::array<double, 10> v {};
      if (r && r->data.size() >= sizeof v) std::memcpy(v.data(), r->data.data(), sizeof v);
      return v;
    };
    const auto rest = envServed();
    const auto placesRest = placesServed();
    {
      juce::MidiBuffer m;
      m.addEvent(juce::MidiMessage::noteOn(1, 60, static_cast<juce::uint8>(100)), 0);
      buf.clear(); osc.processBlock(buf, m);
      for (int k = 0; k < 2; ++k) { buf.clear(); juce::MidiBuffer more; osc.processBlock(buf, more); }
    }
    const auto struck = envServed();
    const auto envNow = osc.envelopeServed();
    const auto placesStruck = placesServed();
    const auto placesNow = osc.envelopePlaces();
    {
      juce::MidiBuffer m;
      m.addEvent(juce::MidiMessage::noteOff(1, 60), 0);
      buf.clear(); osc.processBlock(buf, m);
      buf.clear(); juce::MidiBuffer more; osc.processBlock(buf, more);
    }
    const auto letGo = envServed();
    const auto whole = [](double x) { return x == std::floor(x); };
    check("and after them the envelope: struck, in its attack or decay, gated, its level under its velocity; let go, its release",
          (struck[8] == 1 || struck[8] == 2) && struck[7] == 1 && struck[6] > 0 && struck[6] <= struck[9] && struck[9] > 0.5 && struck[9] <= 1
          && letGo[8] == 4 && letGo[7] == 1 && letGo[9] == struck[9] && whole(struck[8]) && whole(letGo[8])
          && std::equal(envNow.begin(), envNow.end(), struck.begin() + 6),
          "struck " + num(struck[6]) + " " + num(struck[7]) + " " + num(struck[8]) + " " + num(struck[9])
          + "; let go " + num(letGo[6]) + " " + num(letGo[7]) + " " + num(letGo[8]) + " " + num(letGo[9]));
    check("null: before any note the same bytes are at rest, stage nought and level nought",
          rest[8] == 0 && rest[6] == 0 && !(rest[8] == 1 || rest[8] == 2),
          num(rest[6]) + " " + num(rest[7]) + " " + num(rest[8]) + " " + num(rest[9]));
    /* And last, since 18 Nov, the drawn envelopes' places, the dot the face
       puts on each drawing: a segment and how far through it, -1 for none.
       Struck, the lower hand's amp and filter envelopes are moving through
       a segment, not yet holding at the sustain (which would read -(point +
       2), under -1), and the upper hand, with no layers,
       and the card, which follows the amp, have none. The null is the same
       bytes before any note, where every place is -1. */
    const auto moving = [](double x) { return x >= 0 && x < 8; };
    check("and last the drawn envelopes' places: struck, the lower hand's two moving through a segment, the rest none",
          moving(placesStruck[0]) && moving(placesStruck[1]) && placesStruck[2] == -1 && placesStruck[3] == -1
          && placesStruck[4] == -1 && placesStruck == placesNow,
          num(placesStruck[0]) + " " + num(placesStruck[1]) + " " + num(placesStruck[2]) + " " + num(placesStruck[3]) + " " + num(placesStruck[4]));
    check("null: before any note every place is none",
          !moving(placesRest[0]) && !moving(placesRest[1]) && placesRest[0] == -1,
          num(placesRest[0]) + " " + num(placesRest[1]));
    /* And since 5b, after the envelope, what the face reads of the clock and
       the picture, in the order the site's brain_readings carries them, so
       the plugin's face shows the instrument's panels, verdict and screen
       and steps none of its own (servedReadings in scope.html): the clock's
       twelve, the oscillators' rates first, then the face's. Each read in
       its place: the rates are the two oscillators' (a fifth and a half,
       not the same), the tempo the slider's 120 and internal, the bar
       running; the verdict a whole number of the five, the stage's hold at
       one with nothing running away. The null is the same bytes read one
       place off, where the rates are a rate and a tempo. */
    const auto tail = [&] {
      const auto r = scopeResource("/lfos.bin", osc);
      std::vector<double> v(kLfosBin / sizeof(double));
      if (r && r->data.size() == kLfosBin) std::memcpy(v.data(), r->data.data(), kLfosBin);
      return v;
    }();
    const auto clockNow = osc.clockServed();
    const auto faceNow = osc.faceServed();
    const std::size_t c = 10, f = 10 + scope::Instrument::kClockServed;
    const bool clockIn = std::equal(clockNow.begin(), clockNow.end(), tail.begin() + c);
    const bool faceIn = std::equal(faceNow.begin(), faceNow.end(), tail.begin() + static_cast<std::ptrdiff_t>(f));
    check("and after the envelope the instrument's clock and the face's picture, each in its place",
          clockIn && faceIn && tail[c] == osc.lfoRate(0) && tail[c + 1] == osc.lfoRate(1) && tail[c] != tail[c + 1]
          && tail[c + 2] == 120 && tail[c + 3] == 120 && tail[c + 4] == 0 && tail[c + 5] == 1
          && whole(tail[f]) && tail[f] >= 0 && tail[f] <= 4 && tail[f + 8] == 1,
          "rates " + num(tail[c]) + " " + num(tail[c + 1]) + ", tempo " + num(tail[c + 2]) + ", verdict " + num(tail[f])
          + ", hold " + num(tail[f + 8]));
    check("null: read one place off, the rates are a rate and a tempo",
          !(tail[c + 1] == osc.lfoRate(0) && tail[c + 2] == osc.lfoRate(1)), num(tail[c + 1]) + " " + num(tail[c + 2]));
    /* And last (19 Nov) each LFO's drawn levels, the line it is on and its
       points' levels this pass (Instrument::lfoLevels), for the editor's random
       points: here neither LFO is drawn, so each says -1 for its line. The
       null: read five places early, where the envelopes' places are, they are
       not the levels. */
    const auto levelsNow = osc.lfoLevels();
    const std::size_t l = kPlacesAt + 5;
    const bool levelsIn = std::equal(levelsNow.begin(), levelsNow.end(), tail.begin() + static_cast<std::ptrdiff_t>(l));
    check("and after the envelopes' places each LFO's drawn levels, neither drawn here",
          levelsIn && tail[l] == -1 && tail[l + 33] == -1, num(tail[l]) + " " + num(tail[l + 33]));
    check("null: read five places early, the levels are not there",
          !std::equal(levelsNow.begin(), levelsNow.end(), tail.begin() + static_cast<std::ptrdiff_t>(l - 5)));
    /* And last (24 Nov) the voice budget, which the face reads to say when the
       governor plays fewer unison copies than asked - the owner's report, and
       nothing the plugin's face could know before. At rest one copy is asked
       of each hand and one plays. Then the plugin is asked for seven copies
       of the drawbars, the dearest shape, and a chord of eight: the copies
       served playing fall below the seven served asked, as the instrument's
       own budget says. The null is one note of it, where all seven play, so
       a budget that always read "fewer" cannot pass. */
    const auto budgetNow = osc.budgetServed();
    const std::size_t g = kBudgetAt;
    check("and after the velocities the voice budget, in its place: one copy asked of each hand and one playing",
          std::equal(budgetNow.begin(), budgetNow.end(), tail.begin() + static_cast<std::ptrdiff_t>(g))
          && tail[g + 1] == 1 && tail[g + 2] == 1 && tail[g + 3] == 1 && tail[g + 4] == 1,
          num(tail[g + 1]) + " " + num(tail[g + 2]) + " " + num(tail[g + 3]) + " " + num(tail[g + 4]));
    const auto budgetUnder = [&](int notes) {
      ScopeProcessor v;
      v.prepareToPlay(rate, block);
      v.pageControl("midiMode", scope::Json::string(std::string_view("poly")));
      v.pageControl("shape", scope::Json::string(std::string_view("drawbars")));
      v.pageControl("oscUnison", scope::Json::string(std::string_view("7")));
      juce::AudioBuffer<float> b(2, block);
      for (int start = 0; start < static_cast<int>(rate / 2); start += block) {
        b.clear();
        juce::MidiBuffer m;
        if (start == 0) for (int k = 0; k < notes; ++k) m.addEvent(juce::MidiMessage::noteOn(1, 48 + 3 * k, static_cast<juce::uint8>(100)), 0);
        v.processBlock(b, m);
      }
      const auto r = scopeResource("/lfos.bin", v);
      std::vector<double> out(kLfosBin / sizeof(double));
      if (r && r->data.size() == kLfosBin) std::memcpy(out.data(), r->data.data(), kLfosBin);
      return std::array<double, 2> { out[g + 1], out[g + 2] };
    };
    const auto heavy = budgetUnder(8), light = budgetUnder(1);
    check("a chord of eight at seven drawbar copies: seven asked, fewer served as playing",
          heavy[0] == 7 && heavy[1] >= 1 && heavy[1] < 7, num(heavy[0]) + " asked, " + num(heavy[1]) + " playing");
    check("null: one note of it, all seven play", light[0] == 7 && light[1] == 7, num(light[0]) + " asked, " + num(light[1]) + " playing");
    /* And last (8 Dec) the Rotary's rotors: the horn's and the drum's rates
       and angles, each -1 while the rack holds no Rotary, as the base's does
       not. Read where the packet ends, so a packet that put them anywhere
       else, or left them out, reads the budget or nothing there; the null
       is the processor's own reading, which must be the same four. */
    const auto rr = scopeResource("/lfos.bin", osc);
    std::array<double, scope::Instrument::kRotorsServed> rotorsTail {};
    if (rr && rr->data.size() == kLfosBin) std::memcpy(rotorsTail.data(), rr->data.data() + kRotorsAt * sizeof(double), sizeof rotorsTail);
    const auto rotorsNow = osc.rotorsServed();
    check("and last the Rotary's rotors, each -1 with none in the rack, as the processor reads them",
          rr && rr->data.size() == kLfosBin && rotorsTail == rotorsNow
          && std::all_of(rotorsTail.begin(), rotorsTail.end(), [](double v) { return v == -1; }),
          num(rotorsTail[0]) + " " + num(rotorsTail[1]) + " " + num(rotorsTail[2]) + " " + num(rotorsTail[3]));
    std::array<double, scope::Instrument::kRotorsServed> budgetThere {};
    if (rr && rr->data.size() == kLfosBin) std::memcpy(budgetThere.data(), rr->data.data() + kBudgetAt * sizeof(double), sizeof budgetThere);
    check("null: read a place earlier, where the budget is, the same four are not there",
          !std::all_of(budgetThere.begin(), budgetThere.end(), [](double v) { return v == -1; }),
          num(budgetThere[0]) + " " + num(budgetThere[1]));
  }

  std::printf("\n--- the picture's grid and the fade's gains (5b's second half) ---\n");
  {
    /* grid.bin: the instrument's grid, 64 by 64 float32s, which the face reads
       in place of a grid of its own. A held fifth in X-Y lights a figure of
       cells; the null is the same plugin before its first block, whose grid
       is dark, so a resource served empty, or the wrong size, cannot pass. */
    ScopeProcessor g;
    g.prepareToPlay(rate, block);
    const auto lit = [&] {
      const auto r = scopeResource("/grid.bin", g);
      int n = -1;
      if (r && r->data.size() == scope::Instrument::kGridServed * sizeof(float)) {
        std::vector<float> cells(scope::Instrument::kGridServed);
        std::memcpy(cells.data(), r->data.data(), r->data.size());
        n = 0;
        for (const float v : cells) if (v > 0.3f) n++;
      }
      return n;
    };
    const int before = lit();
    g.pageClick("dispXY");
    g.pageClick("midiDyad");
    juce::AudioBuffer<float> buf(2, block);
    for (int k = 0; k < 120; ++k) {
      buf.clear();
      juce::MidiBuffer m;
      if (k == 0) { m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0); m.addEvent(juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)), 0); }
      g.processBlock(buf, m);
    }
    const int after = lit();
    check("grid.bin serves the instrument's grid whole: a held fifth in X-Y lights its figure",
          after > 20, std::to_string(after) + " cells lit");
    check("null: the same plugin before its first block serves a dark grid", before == 0, std::to_string(before) + " cells lit");

    /* fade.txt: a line a routing, each layer's gain, which the face's knobs
       and dot read. Empty with the fade off; with it on and a routing made
       after, the routing's line, fading in, its gain between nought and
       one. The null is the fade off, where nothing is served. */
    const auto text = [&] { const auto r = scopeResource("/fade.txt", g); return r ? std::string(reinterpret_cast<const char*>(r->data.data()), r->data.size()) : std::string("?"); };
    const std::string off = text();
    g.pageFade(R"({"mode":"both","envs":[{"attack":2,"release":2},{"attack":2,"release":2}]})");
    g.pageRoutings("lfo1>gen.drive@0.350");
    for (int k = 0; k < 40; ++k) { buf.clear(); juce::MidiBuffer m; g.processBlock(buf, m); }
    const std::string on = text();
    // Its fields: the key, each layer's gain, the depth, the upper hand's (none here), in the setup.
    std::vector<std::string> fields;
    { std::string f; for (const char c : on.substr(0, on.find('\n'))) { if (c == '\t') { fields.push_back(f); f.clear(); } else f += c; } fields.push_back(f); }
    const double gain = fields.size() == 6 ? std::atof(fields[1].c_str()) : -1;
    const double depth = fields.size() == 6 ? std::atof(fields[3].c_str()) : -1;
    check("fade.txt serves each routing's gain as the instrument fades it in",
          fields.size() == 6 && fields[0] == "lfo1>gen.drive" && gain > 0 && gain < 1 && std::fabs(depth - 0.35) < 0.002
          && fields[4].empty() && fields[5] == "1" && on.back() == '\n', "\"" + on.substr(0, 80) + "\"");
    check("null: with the fade off it serves nothing", off.empty(), "\"" + off.substr(0, 40) + "\"");
  }

  std::printf("\n--- the automatic lag ---\n");
  {
    /* The lag lane's lock in the instrument's own picture (5u), with "Playing,
       lag X-Y" and A4 held. With the note not taken as the measurements'
       truth, a quarter period of what the picture plays, as the core's
       estimator hears it on its own - to a part in a hundred thousand, the
       lock being an approach over several readouts where the test's is one
       window, and not the note's exactly, which would be the note read
       anyway; with it taken, a quarter period of 440 Hz exactly. The null is "Playing, waveform", whose lag is off,
       where the lock is never made. */
    const auto lagRun = [&](const char* preset, int note, bool truth) {
      setenv("SCOPE_PRESET", corpusText(preset).c_str(), 1);
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      oldBoot();
      if (!truth) p->pageControl("midiTruth", scope::Json::boolean(false));
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 200; ++k) {
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0 && note > 0) m.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
        p->processBlock(buf, m);
      }
      const auto lock = p->view().capture.lagLock;
      const auto served = p->pictureServed();
      std::vector<float> left(served.size() / 2);
      for (std::size_t i = 0; i < left.size(); ++i) left[i] = served[i * 2];
      scope::PitchScratch scratch;
      /* The last of the picture as served, never more than there is. It read
         the last 9,600 frames of a picture that holds 8,192 (kPictureFrames),
         so the start wrapped round below the buffer: undefined, and on one
         build what lay there happened to be sound and the check passed, while
         on another it was garbage the estimator called 8 kHz. 8,192 frames is
         186 ms, many periods of any note this plays. */
      const std::size_t take = std::min<std::size_t>(left.size(), 9600);
      const auto heard = scope::estimatePeriod(left.data() + left.size() - take, take, rate, scratch);
      return std::make_pair(lock, heard ? 0.25 / heard->hz : -1.0);
    };
    const auto [free, own] = lagRun("Playing, lag X\u2013Y", 69, false);
    const auto [held, unused] = lagRun("Playing, lag X\u2013Y", 69, true);
    const auto [off, unusedOff] = lagRun("Playing, waveform", 69, true);
    (void)unused; (void)unusedOff;
    check("the instrument's own lag locks to a quarter period of what it plays, as its estimator hears the picture",
          free && own > 0 && std::fabs(*free - own) < 1e-5 * own && *free != 0.25 / 440,
          "locked to " + (free ? exact(*free * 1000) : std::string("nothing")) + " ms, the picture's quarter period " + exact(own * 1000)
          + " ms, the note's " + exact(250.0 / 440));
    check("and to A4 held, a quarter period of 440 Hz exactly; and with the lag off it makes no lock",
          held && *held == 0.25 / 440 && !off, (held ? num(*held * 1000) : std::string("nothing")) + " ms; off "
          + (off ? num(*off) : std::string("none")));
  }

  std::printf("\n--- the trigger's mode ---\n");
  {
    /* Normal holds the last frame an edge was found in when nothing triggers
       (5u), so the grid and the photocell read the picture the screen shows:
       A4 held half a second and let go, then a second and a half of silence,
       which has no edge. Normal's frame is still the note - the last of it
       that crossed the trigger's level, late in the release, so small - and
       Auto's is the silence, untriggered; the frame Normal holds is one an
       edge was found in, and says so. Single is held as Normal is. */
    const auto modeRun = [&](const char* button) {
      auto p = std::make_unique<ScopeProcessor>();
      p->prepareToPlay(rate, block);
      unstaged(*p);
      p->pageClick(button);
      juce::AudioBuffer<float> buf(2, block);
      for (int k = 0; k < 188; ++k) {
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 69, static_cast<juce::uint8>(100)), 0);
        if (k == 47) m.addEvent(juce::MidiMessage::noteOff(1, 69), 0);
        p->processBlock(buf, m);
      }
      const auto& frame = p->picture().frame();
      double peak = 0;
      for (const auto& lane : frame.channels) for (const float v : lane) peak = std::fmax(peak, std::fabs(v));
      return std::make_pair(peak, frame.triggered);
    };
    const auto [normal, normalNow] = modeRun("modeNormal");
    const auto [single, singleNow] = modeRun("modeSingle");
    const auto [autoPeak, autoNow] = modeRun("modeAuto");
    check("Normal holds the last triggered frame through a silence with no edge, Single too, where Auto draws the silence",
          normal > 0.01 && single == normal && autoPeak == 0 && normalNow && singleNow && !autoNow,
          "Normal " + num(normal) + ", Single " + num(single) + ", Auto " + num(autoPeak));
  }

  std::printf("\n--- the state in a host's hands ---\n");
  {
    /* What a project keeps, through what hosts do to a plugin as a matter of
       course. A sound of its own first - an old preset with routings on both
       LFOs, and a learned controller - so that losing it to the opening is
       a difference these checks can see. */
    scope::Json own = corpusSetup("Tumbling");
    own.set("cc", scope::Json::string(std::string_view("16:Drawbar 1")));
    const auto ownCode = scope::encodeSetup(own);
    const auto setupOf = [](const std::string& code) {
      const auto d = scope::decodeSetup(code);
      return d.kind == scope::DecodedSetup::Kind::Read ? scope::utf16To8(scope::jsonStringify(d.setup)) : std::string("unread");
    };
    // A held A3 for a quarter of a second, the left channel, from a processor's next block on.
    const auto heldNote = [&](ScopeProcessor& p, int frames) {
      juce::AudioBuffer<float> buf(2, frames);
      std::vector<float> l;
      for (int k = 0; k < static_cast<int>(rate / 4) / frames; ++k) {
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        p.processBlock(buf, m);
        for (int i = 0; i < frames; ++i) l.push_back(buf.getSample(0, i));
      }
      return l;
    };
    const auto apart = [](const std::vector<float>& a, const std::vector<float>& b) {
      double d = a.size() == b.size() ? 0 : 1;
      for (std::size_t i = 0; i < a.size() && i < b.size(); ++i) d = std::fmax(d, std::fabs(a[i] - b[i]));
      return d;
    };

    /* Prepared again - a host's block size changing, its device restarting,
       the plugin reactivated - it keeps its sound. Until 6 Nov it was built
       again on the sound it opens on, and the preset, the routings and the
       learned controllers went; the check that was here asserted only that
       drawing an input survived, which a member outside the setup kept. The
       sound after is held against a plugin reopened from the state saved
       before, prepared at the same block, which is what a project reopened
       plays; the null is the plugin opened on nothing. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    if (ownCode) p.pageSetup(*ownCode);
    heldNote(p, block);
    const std::string before = setupOf(p.pageState().code);
    juce::MemoryBlock saved;
    p.getStateInformation(saved);
    p.prepareToPlay(rate, block / 2);
    const std::string after = setupOf(p.pageState().code);
    const auto replayed = heldNote(p, block / 2);
    ScopeProcessor reopened;
    reopened.setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    reopened.prepareToPlay(rate, block / 2);
    const auto fromSaved = heldNote(reopened, block / 2);
    ScopeProcessor bare;
    bare.prepareToPlay(rate, block / 2);
    const auto opening = heldNote(bare, block / 2);
    check("prepared again at another block size, it keeps its setup - the preset, its routings, the learned controller",
          ownCode && before == after && before.find("Drawbar 1") != std::string::npos && before.find("\"l0d\":\"phase\"") != std::string::npos,
          before == after ? "the same" : "before " + before.substr(0, 120) + " ... after " + after.substr(0, 120));
    check("and plays what the project reopened from its state plays, sample for sample",
          apart(replayed, fromSaved) == 0, "apart by " + num(apart(replayed, fromSaved)));
    check("null: the plugin opened on nothing plays something else", apart(opening, fromSaved) > 0.01,
          "apart by " + num(apart(opening, fromSaved)));

    /* Saved before the first block: a frozen or inactive track, a closed
       device, a host that saves a project it has just opened. The state it
       was handed is what it holds, and what it saves; it used to save
       nothing, which the next opening read as the opening sound. */
    ScopeProcessor early;
    if (ownCode) early.setStateInformation(ownCode->data(), static_cast<int>(ownCode->size()));
    juce::MemoryBlock earlySaved;
    early.getStateInformation(earlySaved);
    const std::string earlyCode(static_cast<const char*>(earlySaved.getData()), earlySaved.getSize());
    // Less the face's window, the master Output (G7) and Width (12 Nov), the program's number (G8) and the version that wrote it (A3), which a saved state carries beside the setup.
    const auto unwindowed = [&](const std::string& code) {
      auto d = scope::decodeSetup(code);
      if (d.kind != scope::DecodedSetup::Kind::Read) return std::string("unread");
      d.setup.erase(u"pluginWindow");
      d.setup.erase(u"pluginOutput");
      d.setup.erase(u"pluginWidth");
      d.setup.erase(u"pluginProgram");
      d.setup.erase(u"pluginVersion");
      return scope::utf16To8(scope::jsonStringify(d.setup));
    };
    /* The version is left out of the comparison above, so it is checked on
       its own: the state saved early says this plugin wrote it, not the
       version of the state it was handed nor nothing (the owner's word,
       16 Dec, given with leaving it out). */
    const auto versionIn = [&](const std::string& code) {
      const auto d = scope::decodeSetup(code);
      if (d.kind != scope::DecodedSetup::Kind::Read) return std::string("unread");
      const scope::Json* v = d.setup.get("pluginVersion");
      return v && v->type == scope::Json::Type::String ? scope::utf16To8(v->s) : std::string("none");
    };
    check("saved before it has played a block, it saves the state it was handed",
          ownCode && !earlyCode.empty() && unwindowed(earlyCode) == unwindowed(*ownCode),
          earlyCode.empty() ? "saved nothing" : unwindowed(earlyCode).substr(0, 120));
    check("and it says this plugin saved it: the version it carries is this one's", versionIn(earlyCode) == SCOPE_PLUGIN_VERSION,
          versionIn(earlyCode) + " against " + SCOPE_PLUGIN_VERSION);
    check("null: that state is not what the opening saves", ownCode && setupOf(*ownCode) != setupOf(bare.pageState().code));

    /* Saved while it plays, as hosts do for autosave and undo, from another
       thread. A save held the lock the audio thread only tries for, for the
       whole of an encode, and the block that found it held came out silent
       and its MIDI was dropped: a note-off in it left the note sounding. A
       note held across hundreds of blocks with a save always under way, and
       let go in the middle of them, must sound in every block it is held
       and be silent by the end. */
    ScopeProcessor busy;
    busy.prepareToPlay(rate, block);
    unstaged(busy);
    std::atomic<bool> stop { false };
    std::atomic<int> saves { 0 };
    std::thread saver([&] {
      while (!stop.load()) { juce::MemoryBlock m; busy.getStateInformation(m); saves.fetch_add(1); }
    });
    juce::AudioBuffer<float> buf(2, block);
    int silent = 0;
    double tail = 0;
    constexpr int blocks = 600, offAt = 300;
    for (int k = 0; k < blocks; ++k) {
      buf.clear();
      juce::MidiBuffer m;
      if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
      if (k == offAt) m.addEvent(juce::MidiMessage::noteOff(1, 57), 0);
      busy.processBlock(buf, m);
      double peak = 0;
      for (int i = 0; i < block; ++i) peak = std::fmax(peak, std::fabs(buf.getSample(0, i)));
      if (k >= 2 && k < offAt && peak == 0) ++silent;
      if (k >= blocks - 20) tail = std::fmax(tail, peak);
    }
    stop.store(true);
    saver.join();
    check("saved again and again from another thread while a note plays, no block goes silent and the note-off is kept",
          saves.load() > 20 && silent == 0 && tail == 0,
          std::to_string(saves.load()) + " saves, " + std::to_string(silent) + " silent blocks while held, " + num(tail) + " at the end");

    /* A drawn cycle's tables are half a million sines and cosines, 7 to 8 ms,
       and a preset with one, or a cycle drawn by hand, had them built on the
       audio thread as it landed. Counted rather than timed: built as each is
       handed over, on the thread that hands it, and none while the blocks
       that load them play. Each cycle one nobody has drawn in this run, so
       neither can have been built already: an old preset's sound carrying a
       sine cubed, then a sine to the fifth drawn by hand. */
    ScopeProcessor drawing;
    drawing.prepareToPlay(rate, block);
    const auto playBlocks = [&](ScopeProcessor& p, int n) {
      juce::AudioBuffer<float> b(2, block);
      for (int k = 0; k < n; ++k) { b.clear(); juce::MidiBuffer m; p.processBlock(b, m); }
    };
    playBlocks(drawing, 2);
    const auto unheard = [](int power) {
      scope::CyclePoints c(scope::kCyclePoints);
      for (std::size_t i = 0; i < c.size(); ++i)
        c[i] = std::pow(std::sin(2 * 3.141592653589793 * static_cast<double>(i) / static_cast<double>(c.size())), power);
      return c;
    };
    scope::Json drawnPreset = corpusSetup("A drawn cycle");
    drawnPreset.set("cycle", scope::Json::string(std::string_view(scope::encodeCycle(unheard(3)))));
    const auto drawnCode = scope::encodeSetup(drawnPreset);
    const long atStart = scope::cycleTablesBuilt().load();
    if (drawnCode) drawing.pageSetup(*drawnCode);
    const long presetHanded = scope::cycleTablesBuilt().load();
    playBlocks(drawing, 3);
    const long presetPlayed = scope::cycleTablesBuilt().load();
    const std::string drawnText = "{\"cycle\":\"" + scope::encodeCycle(unheard(5)) + "\"}";
    drawing.pageControl("drawn", scope::Json::string(std::string_view(drawnText)));
    const long handHanded = scope::cycleTablesBuilt().load();
    playBlocks(drawing, 3);
    const long handPlayed = scope::cycleTablesBuilt().load();
    check("a preset with a drawn cycle, and a cycle drawn by hand, have their tables built as they are handed over and none as the audio thread loads them",
          drawnCode && presetHanded > atStart && presetPlayed == presetHanded && handHanded > presetPlayed && handPlayed == handHanded
          && drawing.tone().shape == scope::Shape::Drawn,
          "built " + std::to_string(presetHanded - atStart) + " handing the preset over, " + std::to_string(presetPlayed - presetHanded)
          + " playing it; " + std::to_string(handHanded - presetPlayed) + " handing the drawing over, " + std::to_string(handPlayed - handHanded) + " playing it");

    /* The tail a host is told: the release, and the echo's repeats until
       they are 60 dB down. Half a second whatever the echo did, before; a
       host that stops a silent track's processing cut the echoes off. */
    /* Since the outside review (17 Nov) the delay is counted at a Mix of
       nought as well, since the Picture's Motion pushes it in from there and
       the Picture amount can leave nought with nothing in the setup saying
       so; and the reverb by its size where it is on. The release alone is
       the null: what a still sine with the delay's Mix at nought used to
       report, and what a host then cut the Picture's echoes off at. */
    ScopeProcessor echoing;
    echoing.prepareToPlay(rate, block);
    playBlocks(echoing, 1);
    const double release = std::fmax(echoing.tone().env.releaseMs, echoing.toneB().env.releaseMs) / 1000;
    const auto repeatsAt = [](double fb) { return std::log(0.001) / std::log(fb); };
    const double dry = echoing.getTailLengthSeconds();
    const double wantDry = release + echoing.tone().delayMs / 1000 * (repeatsAt(echoing.tone().delayFeedback) + 1);
    check("the tail the host is told counts the delay's repeats at a Mix of nought, where the Picture can push it in",
          echoing.tone().delayMix == 0 && std::fabs(dry - wantDry) < 0.01 && std::fabs(dry - release) > 1,
          "told " + num(dry) + " s, wanted " + num(wantDry) + "; the release alone " + num(release));
    echoing.pageSlider("dl1-mix", u"50");
    echoing.pageSlider("dl1-feedback", u"60");
    echoing.pageSlider("dl1-ms", u"375");
    playBlocks(echoing, 2);
    const double wet = echoing.getTailLengthSeconds();
    const double wantWet = release + 0.375 * (repeatsAt(0.6) + 1);
    check("and with the echo on, its repeats until 60 dB down",
          std::fabs(wet - wantWet) < 0.01, "with the echo " + num(wet) + " s, wanted " + num(wantWet));
    check("null: the echo's tail is not the half second it used to be", std::fabs(wet - 0.5) > 1);
    echoing.pageSlider("rv1-mix", u"30");
    echoing.pageSlider("rv1-size", u"80");
    playBlocks(echoing, 2);
    const double verb = echoing.getTailLengthSeconds();
    const double wantVerb = wantWet + echoing.tone().reverbPreMs / 1000 + 0.3 * std::pow(30.0, 0.8);
    check("and the reverb's decay on top, by its size: 4.8 s at 80",
          std::fabs(verb - wantVerb) < 0.01 && verb - wet > 4, "with the reverb " + num(verb) + " s, wanted " + num(wantVerb));

    /* A block of no samples (the outside review, 17 Nov): JUCE's VST3 wrapper
       calls processBlock with none to hand MIDI over, and a note-off there
       was dropped, so the note stuck. The null is the same empty block with
       no note-off, where the note is held. */
    const auto heldAfter = [&](bool off) {
      ScopeProcessor z;
      z.prepareToPlay(rate, block);
      // The base, a still sine whose note is a voice to count; the test's boot sound draws none.
      z.pageSetup(*scope::encodeSetup(scope::baseSetup()));
      playBlocks(z, 1);
      juce::AudioBuffer<float> b(2, block), none(2, 0);
      juce::MidiBuffer on, between;
      on.addEvent(juce::MidiMessage::noteOn(1, 60, 1.0f), 10);
      z.processBlock(b, on);
      if (off) between.addEvent(juce::MidiMessage::noteOff(1, 60), 0);
      z.processBlock(none, between);
      playBlocks(z, 4);
      int held = 0;
      for (const auto* pool : { &z.generator().voices(), &z.generator().voicesB() })
        for (const auto& v : *pool) held += v.held ? 1 : 0;
      return held;
    };
    const int heldOff = heldAfter(true), heldOn = heldAfter(false);
    check("a note-off in a block of no samples lets the note go; null: without it the note is held",
          heldOff == 0 && heldOn == 1, std::to_string(heldOff) + " held after the note-off, " + std::to_string(heldOn) + " without");

    /* Flicking between the hands (the outside review, 17 Nov): each press was
       a hand the state kept for ever, and the state was encoded on the audio
       thread every block that changed anything - 3.5 ms a block after 2,000
       presses. The hands are compacted and the encoding is the reader's, so
       the blocks after 2,000 presses cost what the first did and the state is
       the size it was. Timed over a hundred blocks each end, the slower of two
       tries, against three times the first plus 100 us; before, the end was
       seventy times the start. */
    ScopeProcessor flicking;
    flicking.prepareToPlay(rate, block);
    flicking.pageSetup(*scope::encodeSetup(scope::findPreset("Bass under the pad")->setup));
    playBlocks(flicking, 4);
    /* The size to hold to is taken after the first flick (the fold, 17 Dec):
       the plugin saves a preset with no hands as it came, a code of its own
       fields only, and the first hand turns the save into the whole setup
       folded, which is larger once. What 2,000 more presses must not do is
       grow it. The owner agreed the baseline's move, with the bound kept,
       in the fold's session (17 Dec). */
    flicking.pageClick("editHandB");
    playBlocks(flicking, 1);
    juce::MemoryBlock flickedFrom;
    flicking.getStateInformation(flickedFrom);
    std::vector<double> took;
    for (int k = 1; k < 2001; ++k) {
      flicking.pageClick(k % 2 == 0 ? "editHandB" : "editHandA");
      const auto t0 = std::chrono::steady_clock::now();
      playBlocks(flicking, 1);
      took.push_back(std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - t0).count());
    }
    const auto meanOf = [&](std::size_t from) { double sum = 0; for (std::size_t i = from; i < from + 100; ++i) sum += took[i]; return sum / 100; };
    const double first = meanOf(0), last = meanOf(1900);
    juce::MemoryBlock flickedTo;
    flicking.getStateInformation(flickedTo);
    check("2,001 flicks between the hands leave a block as cheap and the state as small as before them",
          last < 3 * first + 100 && flickedTo.getSize() <= flickedFrom.getSize() + 64,
          "blocks " + num(first) + " us then " + num(last) + " us; state " + std::to_string(flickedFrom.getSize()) + " then "
          + std::to_string(flickedTo.getSize()) + " bytes");
    /* And the state encoded off the audio thread is the state: the hand the
       face edits reopens as left - Upper after an odd number of flicks, where
       a state that kept none of them, or dropped the last, reopens on the
       Lower every instance starts on. */
    ScopeProcessor flickReopened;
    flickReopened.setStateInformation(flickedTo.getData(), static_cast<int>(flickedTo.getSize()));
    flickReopened.prepareToPlay(rate, block);
    check("and it reopens on the hand last chosen, Upper after an odd number of flicks",
          flickReopened.editHand() == 1 && flicking.editHand() == 1, "edit " + std::to_string(flickReopened.editHand()));

    /* The page's queue while the host is not processing (the outside review,
       17 Nov): bounded at kQueueMost, the newest refused past it. The null is
       the same moves under the bound, none refused. */
    ScopeProcessor stalled;
    stalled.prepareToPlay(rate, block);
    const long refusedBefore = stalled.refusedCommands();
    for (std::size_t k = 0; k < ScopeProcessor::kQueueMost - 10; ++k) stalled.pageSlider("vcfCut", u"500");
    const long underBound = stalled.refusedCommands() - refusedBefore;
    for (int k = 0; k < 1000; ++k) stalled.pageSlider("vcfCut", k % 2 ? u"400" : u"300");
    const long overBound = stalled.refusedCommands() - refusedBefore;
    playBlocks(stalled, 2);
    stalled.pageSlider("vcfCut", u"700");
    playBlocks(stalled, 2);
    check("a page moving a knob while the host does not process is held to the queue's bound, and heard again once it plays",
          underBound == 0 && overBound == 990 && stalled.slider("vcfCut") == 700,
          std::to_string(underBound) + " refused under the bound, " + std::to_string(overBound) + " over it; the cutoff then "
          + num(stalled.slider("vcfCut")));

    /* The bank as the host's programs, the plain sine first; choosing one
       loads it; the one already chosen chosen again changes nothing, which
       is what keeps a project whose host re-selects its program as it opens. */
    ScopeProcessor programs;
    programs.prepareToPlay(rate, block);
    const int count = programs.getNumPrograms();
    int organ = -1;
    for (int k = 0; k < count; ++k) if (programs.getProgramName(k) == "Drawbar organ") organ = k;
    programs.setCurrentProgram(organ);
    playBlocks(programs, 1);
    const std::string asOrgan = setupOf(programs.pageState().code);
    const int chosen = programs.getCurrentProgram();
    if (ownCode) programs.setStateInformation(ownCode->data(), static_cast<int>(ownCode->size()));
    playBlocks(programs, 1);
    programs.setCurrentProgram(programs.getCurrentProgram());
    playBlocks(programs, 1);
    const std::string afterReselect = setupOf(programs.pageState().code);
    check("the host sees the bank as programs, the plain sine first, and choosing one loads it",
          count == 1 + static_cast<int>(scope::presets().size()) && programs.getProgramName(0) == "Plain sine" && organ > 0
          && asOrgan.find("drawbars") != std::string::npos && chosen == organ,
          std::to_string(count) + " programs; the organ at " + std::to_string(organ));
    check("and a project restored, then its program chosen again as some hosts do, is kept",
          afterReselect.find("Drawbar 1") != std::string::npos && afterReselect.find("drawbars") == std::string::npos,
          afterReselect.substr(0, 100));

    /* The program's number kept with the project (G8). The organ chosen by
       the host, then edited on the page, which keeps the number; saved;
       reopened as a host reopens a project - showing the organ, with the
       edit, and nothing loaded over it - and then the organ chosen again, as
       some hosts do, which finds it chosen and leaves the edit. The null is
       the same state without the number: it reopens at the plain sine's, and
       the host choosing the organ again loads the bank's organ over the
       edit, which is the bug a project reopened met. */
    {
      const auto stateOf = [](ScopeProcessor& p) { juce::MemoryBlock m; p.getStateInformation(m); return m; };
      const auto fieldOf = [](const juce::MemoryBlock& m, const char16_t* key) {
        const auto d = scope::decodeSetup(std::string_view(static_cast<const char*>(m.getData()), m.getSize()));
        const scope::Json* v = d.kind == scope::DecodedSetup::Kind::Read ? d.setup.get(key) : nullptr;
        return v && v->type == scope::Json::Type::Number ? v->n : -1.0;
      };
      ScopeProcessor a;
      a.prepareToPlay(rate, block);
      a.setCurrentProgram(organ);
      playBlocks(a, 1);
      const double organCut = a.slider("vcfCut");
      a.pageSlider("vcfCut", u"321");
      playBlocks(a, 1);
      const int afterEdit = a.getCurrentProgram();
      const auto saved = stateOf(a);
      auto stripped = scope::decodeSetup(std::string_view(static_cast<const char*>(saved.getData()), saved.getSize()));
      stripped.setup.erase(u"pluginProgram");
      const auto strippedCode = scope::encodeSetup(stripped.setup);
      juce::MemoryBlock without;
      if (strippedCode) without.append(strippedCode->data(), strippedCode->size());
      struct Reopened { int shown; double cut, cutAfterReselect; bool told; };
      const auto reopen = [&](const juce::MemoryBlock& state) {
        ScopeProcessor b;
        b.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
        const int shown = b.getCurrentProgram();  // as a host's controller reads it straight after the state
        b.prepareToPlay(rate, block);
        playBlocks(b, 1);
        const double cut = b.slider("vcfCut");
        const bool told = setupOf(b.pageState().code).find("pluginProgram") != std::string::npos;
        b.setCurrentProgram(organ);
        playBlocks(b, 1);
        return Reopened { shown, cut, b.slider("vcfCut"), told };
      };
      const Reopened kept = reopen(saved), lost = reopen(without);
      check("the program's number is kept with the project: an edited organ reopens showing the organ, with its edit, "
            "and the organ chosen again by the host leaves the edit",
            organ > 0 && afterEdit == organ && fieldOf(saved, u"pluginProgram") == organ && kept.shown == organ
            && kept.cut == 321 && kept.cutAfterReselect == 321 && organCut != 321,
            "saved " + num(fieldOf(saved, u"pluginProgram")) + ", shown " + std::to_string(kept.shown) + ", cutoff "
            + num(kept.cut) + " then " + num(kept.cutAfterReselect) + " (the organ's own " + num(organCut) + ")");
      check("null: the same state without the number reopens at the plain sine's, and the host's choosing the organ loads it over the edit",
            lost.shown == 0 && lost.cut == 321 && lost.cutAfterReselect == organCut,
            "shown " + std::to_string(lost.shown) + ", cutoff " + num(lost.cut) + " then " + num(lost.cutAfterReselect));
      check("and the number is the plugin's, never the setup's: the page of the project reopened is not shown it",
            !kept.told && setupOf(a.pageState().code).find("pluginProgram") == std::string::npos);
      /* A state handed to an instance already playing - a host's own preset,
         its undo - is the whole sound: one that names no program clears the
         number to the first, rather than leaving the organ shown over it. */
      a.setStateInformation(without.getData(), static_cast<int>(without.getSize()));
      check("and a state with no number, handed to an instance showing the organ, shows the first", a.getCurrentProgram() == 0,
            std::to_string(a.getCurrentProgram()));

      /* The page's preset menu moves it: a bank sound loaded there is its
         program, and the host is told; a code pasted or a saved sound leaves
         it, the host told nothing; the plain sine is the first. A host's
         wrapper reads the number as it is told, so what it would read then is
         kept too: told before the number moved, it would read the old one. */
      struct Told final : juce::AudioProcessorListener {
        int programs = 0;
        std::vector<int> read;
        void audioProcessorParameterChanged(juce::AudioProcessor*, int, float) override {}
        void audioProcessorChanged(juce::AudioProcessor* p, const ChangeDetails& d) override {
          if (!d.programChanged) return;
          ++programs;
          read.push_back(p->getCurrentProgram());
        }
      } told;
      ScopeProcessor c;
      c.prepareToPlay(rate, block);
      c.addListener(&told);
      // A bank sound that is not the organ, by place rather than by name: the bank changes by ear.
      int sound = -1;
      for (int k = 1; k < count && sound < 0; ++k) if (k != organ) sound = k;
      const std::string soundChosen = "b:" + c.getProgramName(sound).toStdString();
      const auto codeOf = [&](int program) {
        const auto code = scope::encodeSetup(program == 0 ? scope::baseSetup() : scope::presets()[static_cast<std::size_t>(program - 1)].setup);
        return code ? *code : std::string();
      };
      std::vector<int> shown;
      std::vector<int> toldAt;
      const auto load = [&](int program, const char* chosen) {
        c.pageSetup(codeOf(program), chosen);
        playBlocks(c, 1);
        shown.push_back(c.getCurrentProgram());
        toldAt.push_back(told.programs);
      };
      load(sound, soundChosen.c_str());
      load(organ, "");
      load(organ, "s:Mine");
      load(sound, soundChosen.c_str());
      load(0, "n:Plain sine");
      c.removeListener(&told);
      check("a bank sound loaded on the page is that program, and the host is told; a code or a saved sound leaves the number; New is the first",
            sound > 0 && sound != organ && shown == std::vector<int> { sound, sound, sound, sound, 0 } && toldAt == std::vector<int> { 1, 1, 1, 1, 2 }
            && told.read == std::vector<int> { sound, 0 },
            "shown " + std::to_string(shown[0]) + "," + std::to_string(shown[1]) + "," + std::to_string(shown[2]) + ","
            + std::to_string(shown[3]) + "," + std::to_string(shown[4]) + "; told " + std::to_string(told.programs));
      check("null: a name the bank has not got, or a saved sound with a bank sound's name, is no program",
            ScopeProcessor::programOf("b:No such sound") == -1 && ScopeProcessor::programOf("s" + soundChosen.substr(1)) == -1
            && ScopeProcessor::programOf(soundChosen) == sound && ScopeProcessor::programOf("") == -1);
    }

    /* The face's window: a size that fits a 1366x768 laptop with a host's
       frame round it, and the size it was left at kept with the project. */
    ScopeProcessor windowed;
    windowed.prepareToPlay(rate, block);
    const auto [w0, h0] = windowed.windowSize();
    windowed.setWindowSize(1111, 777);
    playBlocks(windowed, 1);
    juce::MemoryBlock withWindow;
    windowed.getStateInformation(withWindow);
    ScopeProcessor rewindowed;
    rewindowed.setStateInformation(withWindow.getData(), static_cast<int>(withWindow.getSize()));
    rewindowed.prepareToPlay(rate, block);
    playBlocks(rewindowed, 1);
    const auto [w1, h1] = rewindowed.windowSize();
    check("the face opens inside a 1366x768 laptop's screen, and a project reopens it at the size it was left",
          w0 <= 1300 && h0 <= 700 && w0 >= 960 && h0 >= 600 && w1 == 1111 && h1 == 777
          && setupOf(rewindowed.pageState().code).find("pluginWindow") == std::string::npos,
          std::to_string(w0) + "x" + std::to_string(h0) + " at first, reopened " + std::to_string(w1) + "x" + std::to_string(h1));

    /* And the face itself opens at that size. The check above only read the
       number the processor keeps, and the editor overwrote it with 960x600 as
       it was built (setResizeLimits before the size was read), so every face
       opened at the minimum while that check passed. Built here, as a host
       builds it; without a web view it is the editor's message instead of
       the page, at the same size. The null: the minimum is not either size. */
    ScopeProcessor faced;
    faced.prepareToPlay(rate, block);
    const auto [d0, e0] = faced.windowSize();
    std::unique_ptr<juce::AudioProcessorEditor> fresh(faced.createEditor());
    const int freshW = fresh->getWidth(), freshH = fresh->getHeight();
    fresh.reset();
    faced.setWindowSize(1111, 777);
    std::unique_ptr<juce::AudioProcessorEditor> left(faced.createEditor());
    const int leftW = left->getWidth(), leftH = left->getHeight();
    left.reset();
    const auto [kw, kh] = faced.windowSize();
    check("the face opens at the default size, and at the size it was left, and keeps it",
          freshW == d0 && freshH == e0 && leftW == 1111 && leftH == 777 && kw == 1111 && kh == 777,
          "fresh " + std::to_string(freshW) + "x" + std::to_string(freshH) + " (default " + std::to_string(d0) + "x"
          + std::to_string(e0) + "), left " + std::to_string(leftW) + "x" + std::to_string(leftH) + ", kept "
          + std::to_string(kw) + "x" + std::to_string(kh));
    check("null: the default is not the minimum, so a face clamped to it would fail", !(d0 == 960 && e0 == 600),
          std::to_string(d0) + "x" + std::to_string(e0));
  }

  std::printf("\n--- the quarter turn's glides ---\n");
  {
    /* The owner heard a pop going from two notes to one with the quarter turn
       on (6 Nov). A voice wrote its ring only while it was turned, so a note
       that became the lone note again glided in samples written before the
       second note came. Each ear's largest second difference in the 40 ms
       after the second note is let go, against the steady note's: with the
       stale ring the right's was forty times it. The quarter turn is always on
       since 16 Nov, and what is heard is each note in both ears at the Width;
       `width` is where the Width starts, and `switchAt` the block the host's
       Width parameter takes it to a hundred (until 16 Nov, the switch turned on). */
    const auto played = [&](int width, const std::vector<std::pair<int, juce::MidiMessage>>& notes, int switchAt) {
      ScopeProcessor p;
      p.prepareToPlay(rate, 128);
      /* On the plain sine, in poly, which the quarter turn is for: opened on
         the old opening's dyad the switch did nothing, and the first version
         of these checks passed on a sound that never turned - its null below
         is what said so. */
      scope::Json base = scope::baseSetup();
      if (const auto code = scope::encodeSetup(base)) p.pageSetup(*code);
      unstaged(p);
      // Set after the first block: the setup's load reads the parameters back from the panel.
      auto* knob = p.knob(std::string_view("width"));
      std::vector<float> l, r;
      juce::AudioBuffer<float> b(2, 128);
      for (int at = 0; at < static_cast<int>(rate * 1.5); at += 128) {
        b.clear();
        juce::MidiBuffer m;
        for (const auto& [when, msg] : notes) if (at <= when && when < at + 128) m.addEvent(msg, when - at);
        if (at == 128) knob->setValueNotifyingHost(knob->convertTo0to1(static_cast<float>(width)));
        if (switchAt >= 0 && at == switchAt) knob->setValueNotifyingHost(knob->convertTo0to1(100));
        p.processBlock(b, m);
        for (int i = 0; i < 128; ++i) { l.push_back(b.getSample(0, i)); r.push_back(b.getSample(1, i)); }
      }
      return std::make_pair(l, r);
    };
    const auto bend = [](const std::vector<float>& x, int from, int to) {
      double m = 0;
      for (int i = from + 2; i < to; ++i) m = std::fmax(m, std::fabs(x[i] - 2 * x[i - 1] + x[i - 2]));
      return m;
    };
    const int letGo = 48000;
    const std::vector<std::pair<int, juce::MidiMessage>> twoThenOne {
      { 0, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) }, { 24000, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(100)) },
      { letGo, juce::MidiMessage::noteOff(1, 64) } };
    const auto [tl, tr] = played(100, twoThenOne, -1);
    const double steady = std::fmax(bend(tl, letGo + 6720, letGo + 11520), bend(tr, letGo + 6720, letGo + 11520));
    const double change = std::fmax(bend(tl, letGo, letGo + 1920), bend(tr, letGo, letGo + 1920));
    check("with the quarter turn on, letting go of one of two notes makes no pop: no ear bends more than three times the steady note does",
          steady > 0 && change < 3 * steady, "after the change " + num(change) + ", steady " + num(steady));
    // The measure can see a pop: the turned ear (the left since 15 Nov) with a step of a hundredth put in after the change.
    std::vector<float> stepped = tl;
    for (int i = letGo + 500; i < static_cast<int>(stepped.size()); ++i) stepped[static_cast<std::size_t>(i)] += 0.01f;
    check("null: a step of a hundredth in that ear reads as one", bend(stepped, letGo, letGo + 1920) > 3 * steady,
          num(bend(stepped, letGo, letGo + 1920)));

    /* And the turn holds a sine's level: the host's Width taken from nought to
       a hundred under a held note, the turned ear's peak over each period
       through the glide is the steady peak - a note is turned between the
       ears, never narrowed. Until 16 Nov this was the quarter turn's switch
       turned on, where the straight mix of the wave and its quarter-late self
       came down to 0.78 halfway (-2.2 dB). The turned ear is the left since 15
       Nov (the owner's list: the right a quarter late drew the mirror of a
       dyad's ring); read on the right, which is not turned, these two checks
       would hold for nothing, and the null below is what says so. */
    const auto [gl, gr] = played(0, { { 0, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) } }, 24064);
    const int period = static_cast<int>(rate / 220.0);
    double peak = 0, least = 1e9;
    for (int i = 20000; i < 20000 + period; ++i) peak = std::fmax(peak, std::fabs(gl[static_cast<std::size_t>(i)]));
    for (int at = 24064; at < 24064 + 1920; at += period / 4) {
      double m = 0;
      for (int i = at; i < at + period; ++i) m = std::fmax(m, std::fabs(gl[static_cast<std::size_t>(i)]));
      least = std::fmin(least, m);
    }
    check("the host's Width taken up under a held sine turns it in at the sine's level, within a per cent",
          peak > 0.1 && least > 0.99 * peak, "least " + num(least / peak) + " of the steady peak");
    const auto [ol, orr] = played(0, { { 0, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) } }, -1);
    double apart = 0;
    for (int i = 30000; i < 40000; ++i) apart = std::fmax(apart, std::fabs(gl[static_cast<std::size_t>(i)] - ol[static_cast<std::size_t>(i)]));
    check("null: and it has turned - the left is not what it is with the Width left at nought", apart > 0.1, "apart by " + num(apart));
  }

  std::printf("\n--- the hands: pitch bend, the wheel, pressure ---\n");
  {
    /* Pitch bend was parsed and thrown away, the wheel did nothing until it
       was learned and routed, and channel pressure was dropped (the outside
       review, 6 Nov). A held A3 on the plain sine, and what the hands send:
       its pitch read from the periods of the left channel, once the 5 ms
       glide has long settled. */
    struct Heard { std::vector<double> periods; ScopeProcessor* p = nullptr; };
    const auto play = [&](ScopeProcessor& p, const std::vector<std::vector<std::uint8_t>>& sent, int blocks) {
      std::vector<float> l;
      juce::AudioBuffer<float> b(2, block);
      for (int k = 0; k < blocks; ++k) {
        b.clear();
        juce::MidiBuffer m;
        if (k == 0) for (const auto& bytes : sent) m.addEvent(bytes.data(), static_cast<int>(bytes.size()), 0);
        p.processBlock(b, m);
        for (int i = 0; i < block; ++i) l.push_back(b.getSample(0, i));
      }
      // Periods from upward crossings, interpolated, over the second half.
      std::vector<double> periods, ups;
      for (std::size_t i = l.size() / 2 + 1; i < l.size(); ++i)
        if (l[i - 1] < 0 && l[i] >= 0) ups.push_back(static_cast<double>(i - 1) + l[i - 1] / (l[i - 1] - l[i]));
      for (std::size_t i = 1; i < ups.size(); ++i) periods.push_back(ups[i] - ups[i - 1]);
      return periods;
    };
    const auto hz = [&](const std::vector<double>& periods) {
      double sum = 0;
      for (const double t : periods) sum += t;
      return periods.empty() ? 0.0 : rate * static_cast<double>(periods.size()) / sum;
    };
    const auto fresh = [&](ScopeProcessor& p) {
      p.prepareToPlay(rate, block);
      // A lone note in Poly is turned since 16 Nov (polyRound went); its left is read here, as before.
      scope::Json base = scope::baseSetup();
      if (const auto code = scope::encodeSetup(base)) p.pageSetup(*code);
      unstaged(p);
    };
    const std::vector<std::uint8_t> a3 { 0x90, 57, 100 };
    ScopeProcessor still; fresh(still);
    const double plain = hz(play(still, { a3 }, 60));
    ScopeProcessor up; fresh(up);
    const double bentUp = hz(play(up, { a3, { 0xE0, 0x7F, 0x7F } }, 60));
    ScopeProcessor down; fresh(down);
    const double bentDown = hz(play(down, { a3, { 0xE0, 0x00, 0x00 } }, 60));
    ScopeProcessor wide; fresh(wide);
    wide.pageControl("midiBendRange", scope::Json::string(std::u16string(u"12")));
    const double octaveUp = hz(play(wide, { a3, { 0xE0, 0x7F, 0x7F } }, 60));
    const auto centsOf = [](double a, double b) { return 1200 * std::log2(a / b); };
    check("pitch bend bends every note: two semitones up and down by default, an octave with the range at twelve",
          std::fabs(centsOf(plain, 220)) < 1 && std::fabs(centsOf(bentUp, 220) - 200) < 2 && std::fabs(centsOf(bentDown, 220) + 200) < 2
          && std::fabs(centsOf(octaveUp, 220) - 1200) < 2,
          num(plain) + " Hz still, " + num(bentUp) + " up, " + num(bentDown) + " down, " + num(octaveUp) + " at a range of twelve");
    check("null: the note unbent is A3", std::fabs(centsOf(bentUp, plain)) > 150);

    // The wheel, vibrato by default: a third of a semitone either way at the top, five and a half times a second.
    ScopeProcessor wheel; fresh(wheel);
    const auto shaken = play(wheel, { a3, { 0xB0, 1, 127 } }, 400);  // four seconds, so the rate is counted over many cycles
    double most = 0, least = 1e9;
    for (const double t : shaken) { most = std::fmax(most, t); least = std::fmin(least, t); }
    const double swing = centsOf(most, least);  // peak to peak, in cents
    int turns = 0;
    double mean = 0;
    for (const double t : shaken) mean += t;
    mean /= static_cast<double>(shaken.size());
    for (std::size_t i = 1; i < shaken.size(); ++i) if (shaken[i - 1] < mean && shaken[i] >= mean) turns++;
    const double seconds = static_cast<double>(shaken.size()) / 220;
    double stillSwing = 0;
    { double m = 0, n = 1e9; for (const double t : play(still, {}, 60)) { m = std::fmax(m, t); n = std::fmin(n, t); } stillSwing = centsOf(m, n); }
    check("the mod wheel up gives vibrato: a third of a semitone either way, about five and a half times a second",
          swing > 2 * 33.3 * 0.85 && swing < 2 * 33.3 * 1.15 && std::fabs(turns / seconds - 5.5) < 1,
          num(swing) + " cents peak to peak, " + num(turns / seconds) + " a second");
    check("null: with the wheel down the pitch stands", stillSwing < 2, num(stillSwing) + " cents");
    /* The wheel given to the Picture amount instead: half way, half the
       amount, and no vibrato - read against the same note with the amount put
       at half by hand at the same moment, period for period. Until 11 Nov
       this was "under 2 cents peak to peak" alone, which held while a stage
       switched in under a held note clicked: the stage's echo replays its
       own onset 375 ms later, inside this window, and a click echoed at a
       sixtieth moves no upward crossing. Since the stages crossfade the
       onset is a 10 ms slide of the oversamplers' 63 samples, and its echo
       moves one period by 0.19 of a sample - 1 to 5 cents by the timing of
       the echo's opening, 3.09 here, none with the echo's route taken out at
       any timing, and the same to the period with the amount moved by hand.
       So the spread is the Picture amount's, not the wheel's, and what this
       holds is the wheel's: that it adds nothing to it. A block of silence
       first, so both settle the generator before the note, and the hand
       lands where the wheel's message does. The null is the wheel left on
       the vibrato, half way. */
    const std::vector<std::uint8_t> halfWay { 0xB0, 1, 64 };
    ScopeProcessor toPicture; fresh(toPicture);
    toPicture.pageControl("midiWheelTo", scope::Json::string(std::u16string(u"picture")));
    play(toPicture, {}, 1);
    const auto unshaken = play(toPicture, { a3, halfWay }, 60);
    ScopeProcessor byHand; fresh(byHand);
    play(byHand, {}, 1);
    byHand.pageSlider("pictureAmount", u"50");
    const auto handSet = play(byHand, { a3 }, 60);
    ScopeProcessor vibrato; fresh(vibrato);
    play(vibrato, {}, 1);
    const auto vibrated = play(vibrato, { a3, halfWay }, 60);
    const auto apart = [&](const std::vector<double>& a, const std::vector<double>& b) {
      if (a.size() != b.size() || a.empty()) return 1e9;
      double most = 0;
      for (std::size_t i = 0; i < a.size(); ++i) most = std::fmax(most, std::fabs(centsOf(a[i], b[i])));
      return most;
    };
    const auto spread = [&](const std::vector<double>& a) {
      double m = 0, n = 1e9;
      for (const double t : a) { m = std::fmax(m, t); n = std::fmin(n, t); }
      return centsOf(m, n);
    };
    check("given to the Picture amount, the wheel half way sets it near half and shakes nothing the amount itself does not",
          std::fabs(toPicture.slider("pictureAmount") - 50) <= 1 && std::fabs(byHand.slider("pictureAmount") - 50) <= 1
          && apart(unshaken, handSet) < 0.01,
          "amount " + num(toPicture.slider("pictureAmount")) + ", the periods within " + num(apart(unshaken, handSet))
          + " cents of the amount set by hand, whose own spread is " + num(spread(handSet)) + " cents");
    check("null: the wheel half way on the vibrato is told apart from the amount set by hand", apart(vibrated, handSet) > 2,
          num(apart(vibrated, handSet)) + " cents");

    // Pressure: by default nothing. It was a source too until F4b (7 Nov) cut
    // the keyboard's sources but Key; the null is that it is no longer one.
    ScopeProcessor pressed; fresh(pressed);
    const auto held = play(pressed, { a3, { 0xD0, 100 } }, 60);
    const scope::ModSource* pressure = pressed.matrix().source("midi.pressure");
    double m3 = 0, n3 = 1e9;
    for (const double t : held) { m3 = std::fmax(m3, t); n3 = std::fmin(n3, t); }
    check("channel pressure by default moves nothing, and is no longer a source",
          !pressure && centsOf(m3, n3) < 2, num(centsOf(m3, n3)) + " cents" + (pressure ? ", still a source" : ""));
    /* What the wheel is given to is part of the project: saved with it on the
       Picture amount and reopened, the wheel moves the amount there. (A
       setup names only what differs from the defaults, so the default
       vibrato is not looked for in the code.) */
    juce::MemoryBlock saved;
    toPicture.getStateInformation(saved);
    ScopeProcessor reopened;
    reopened.setStateInformation(saved.getData(), static_cast<int>(saved.getSize()));
    reopened.prepareToPlay(rate, block);
    play(reopened, { a3, { 0xB0, 1, 127 } }, 4);
    check("and what the wheel is given to is kept with the project: reopened, it moves the Picture amount still",
          std::fabs(reopened.slider("pictureAmount") - 100) <= 1, "amount " + num(reopened.slider("pictureAmount")));
  }

  std::printf("\n--- a host's automation, walked ---\n");
  {
    /* A host fading Level from 100 to 20 across forty blocks of 512, a value
       a block, as hosts hand automation over. Stepped at each block's top it
       was a staircase of forty, which zippers; it is walked across each
       block's four steps now. The amplitude of a held sine over each step,
       fitted at its own frequency, which is exact for a steady sine: the
       largest move from one step to the next against the whole fade. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    scope::Json base = scope::baseSetup();
    if (const auto code = scope::encodeSetup(base)) p.pageSetup(*code);
    unstaged(p);
    auto* level = p.knob(std::string_view("level"));
    juce::AudioBuffer<float> buf(2, block);
    std::vector<float> l;
    for (int k = 0; k < 80; ++k) {
      // At 100 once the setup has landed, which reads the knobs back from the sliders.
      if (k == 2) level->setValueNotifyingHost(level->convertTo0to1(100));
      if (k >= 20 && k < 60) level->setValueNotifyingHost(level->convertTo0to1(100 - 80.0f * static_cast<float>(k - 19) / 40));
      buf.clear();
      juce::MidiBuffer m;
      if (k == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
      p.processBlock(buf, m);
      for (int i = 0; i < block; ++i) l.push_back(buf.getSample(0, i));
    }
    const double w = 2 * 3.141592653589793 * 220 / rate;
    std::vector<double> amp;
    for (std::size_t at = 0; at + step <= l.size(); at += step) {
      double ss = 0, sc = 0, cc = 0, ys = 0, yc = 0;
      for (int i = 0; i < step; ++i) {
        const double t = static_cast<double>(at + i), s1 = std::sin(w * t), c1 = std::cos(w * t), y = l[at + i];
        ss += s1 * s1; sc += s1 * c1; cc += c1 * c1; ys += y * s1; yc += y * c1;
      }
      const double det = ss * cc - sc * sc, a = (ys * cc - yc * sc) / det, b = (yc * ss - ys * sc) / det;
      amp.push_back(std::hypot(a, b));
    }
    const std::size_t from = 20 * block / step, to = 62 * block / step;
    double most = 0;
    for (std::size_t k = from; k < to; ++k) most = std::fmax(most, std::fabs(amp[k + 1] - amp[k]));
    const double whole = std::fabs(amp[from - 2] - amp[to + 4]);
    /* The slider is in whole units, and the fade is two of them a block, so
       a walk of half a unit a step rounds to a unit every other step: what
       it is held to is a unit at most, where the block's top moved two. That
       is the slider's own grain, which the page's hand has too. */
    const double unit = whole / 80;
    check("a host's fade of Level is walked across the steps: no step moves more than one unit of the slider, where a block's top moved two",
          whole > 0.05 && most < unit * 1.1, "most " + num(most) + " a step, a unit " + num(unit) + ", a block's top " + num(2 * unit));
  }

  std::printf("\n--- whatever the host's block ---\n");
  {
    /* The instrument is the same instrument at any block size a host uses.
       Its once-a-frame work - the matrix, the LFOs' routes, the picture
       stage, the clock - ran once a host block, where the site's worklet
       runs it every 128 frames, so at 512 or 2048 the plugin was another
       instrument and an offline render changed with the buffer (the
       outside review, 6 Nov). The same notes, on an old preset with both
       LFOs routed and the picture stage at its default, at 128, 512 and
       2048 frames a block: the same samples. */
    // Blocks of these sizes in turn: one size, or a host that changes its mind every block.
    const auto render = [&](std::vector<int> sizes) {
      int most = 0;
      for (const int n : sizes) most = std::max(most, n);
      ScopeProcessor p;
      p.prepareToPlay(rate, most);
      scope::Json setup = corpusSetup("Tumbling");
      setup.set("pictureAmount", scope::Json::number(60));
      if (const auto code = scope::encodeSetup(setup)) p.pageSetup(*code);
      std::vector<float> l;
      juce::AudioBuffer<float> b(2, most);
      const int total = 2048 * 48;  // two seconds
      const std::vector<std::pair<int, juce::MidiMessage>> notes {
        { 300, juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)) }, { 30000, juce::MidiMessage::noteOn(1, 64, static_cast<juce::uint8>(90)) },
        { 70000, juce::MidiMessage::noteOff(1, 64) } };
      std::size_t turn = 0;
      for (int at = 0; at < total;) {
        const int frames = std::min(sizes[turn++ % sizes.size()], total - at);
        juce::AudioBuffer<float> piece(b.getArrayOfWritePointers(), 2, frames);
        piece.clear();
        juce::MidiBuffer m;
        for (const auto& [when, msg] : notes) if (at <= when && when < at + frames) m.addEvent(msg, when - at);
        p.processBlock(piece, m);
        for (int i = 0; i < frames; ++i) l.push_back(piece.getSample(0, i));
        at += frames;
      }
      return l;
    };
    const auto small = render({ 128 }), mid = render({ 512 }), big = render({ 2048 }), odd = render({ 100, 441, 7, 2048, 128, 333 });
    const auto apart = [](const std::vector<float>& a, const std::vector<float>& b) {
      double d = a.size() == b.size() ? 0 : 1;
      for (std::size_t i = 0; i < a.size() && i < b.size(); ++i) d = std::fmax(d, std::fabs(a[i] - b[i]));
      return d;
    };
    double peak = 0;
    for (const float v : small) peak = std::fmax(peak, std::fabs(v));
    check("the same notes played at 128, 512 and 2048 frames a block are the same samples",
          peak > 0.1 && apart(small, mid) == 0 && apart(small, big) == 0,
          "512 apart by " + num(apart(small, mid)) + ", 2048 by " + num(apart(small, big)) + "; peak " + num(peak));
    check("and so are blocks that change size every time - 100, 441, 7, 2048, 128, 333 - with the steps carried across them",
          apart(small, odd) == 0, "apart by " + num(apart(small, odd)));
    // The comparison can see a difference: the same render a sample late.
    std::vector<float> late(small.size(), 0.0f);
    for (std::size_t i = 1; i < small.size(); ++i) late[i] = small[i - 1];
    check("null: the same render a sample late is not the same samples", apart(small, late) > 0.01, num(apart(small, late)));
  }

  std::printf("\n--- projects saved before A3 open and sound as they did (A3) ---\n");
  {
    /* The irreversible half of A3: once people have projects, their states
       are a format. plugin/tests/states/ holds states saved by the plugin as
       it was before A3 - a setup with every hand since it was loaded, in
       order (`pluginHands`) - each with what it played, written by this
       section with SCOPE_WRITE_OLD_STATES=1 at c10c897 (the README there
       says how). Each is opened as a host opens a project and played the
       same way: the same notes, the same blocks, a hash of every sample.
       The hashes are this machine's: Linux on x86-64 with this compiler, the
       recordings' own; elsewhere a library's last bit of a sine may differ,
       so there only what follows is held. Then each is saved again by this
       plugin and opened in a fresh one, which must play the same samples:
       a project's state saved and reopened is the same sound, whatever the
       format. The null is each state with its hands taken out, which must
       sound different, so the fixtures can show the hands. */
    const std::string dir = SCOPE_STATES;
    // A project opened, prepared, and four notes held for a second and let go, at a block of 512.
    struct Played { std::uint64_t hash = 1469598103934665603ull; double peak = 0; std::string saved; };
    const auto play = [&](const std::string& state) {
      ScopeProcessor p;
      p.setStateInformation(state.data(), static_cast<int>(state.size()));
      p.prepareToPlay(rate, block);
      juce::AudioBuffer<float> buf(2, block);
      Played r;
      for (int b = 0; b < 160; ++b) {
        juce::MidiBuffer midi;
        if (b == 2) for (const int n : { 48, 55, 64, 72 }) midi.addEvent(juce::MidiMessage::noteOn(1, n, static_cast<juce::uint8>(100)), 17);
        if (b == 96) for (const int n : { 48, 55, 64, 72 }) midi.addEvent(juce::MidiMessage::noteOff(1, n), 300);
        buf.clear();
        p.processBlock(buf, midi);
        for (int c = 0; c < 2; ++c)
          for (int i = 0; i < block; ++i) {
            const float v = buf.getSample(c, i);
            std::uint32_t bits;
            std::memcpy(&bits, &v, sizeof bits);
            for (int k = 0; k < 4; ++k) { r.hash ^= (bits >> (8 * k)) & 0xffu; r.hash *= 1099511628211ull; }
            r.peak = std::fmax(r.peak, std::fabs(static_cast<double>(v)));
          }
      }
      juce::MemoryBlock m;
      p.getStateInformation(m);
      r.saved.assign(static_cast<const char*>(m.getData()), m.getSize());
      return r;
    };
    const auto hex = [](std::uint64_t h) { char b[32]; std::snprintf(b, sizeof b, "%016llx", static_cast<unsigned long long>(h)); return std::string(b); };
    const auto readFile = [](const std::string& path) {
      std::ifstream f(path, std::ios::binary);
      std::stringstream ss;
      ss << f.rdbuf();
      return ss.str();
    };
    if (std::getenv("SCOPE_WRITE_OLD_STATES")) {
      /* The projects, made through the plugin as a host and a face make
         them: a program chosen, then the face's hands and the host's moves
         between blocks. */
      const auto made = [&](const std::function<void(ScopeProcessor&, const std::function<void(int)>&)>& hands) {
        ScopeProcessor p;
        p.prepareToPlay(rate, block);
        juce::AudioBuffer<float> buf(2, block);
        juce::MidiBuffer none;
        const auto blocks = [&](int n) { for (int b = 0; b < n; ++b) { buf.clear(); p.processBlock(buf, none); } };
        blocks(2);
        hands(p, blocks);
        blocks(4);
        juce::MemoryBlock m;
        p.getStateInformation(m);
        // As a plugin before A3 saved it: with no `pluginVersion`, which it did not write.
        auto d = scope::decodeSetup(std::string(static_cast<const char*>(m.getData()), m.getSize()));
        d.setup.erase(u"pluginVersion");
        return scope::encodeSetup(d.setup).value_or("");
      };
      const auto knobTo = [](ScopeProcessor& p, const char* id, float v) { p.knob(id)->setValueNotifyingHost(p.knob(id)->convertTo0to1(v)); };
      const auto text = [](const char* t) { return scope::Json::string(std::string_view(t)); };
      std::vector<std::pair<std::string, std::string>> states;
      // A bank sound edited on the face and by the host: sliders, menus, a switch, an LFO synced and its rate, routings, the fade.
      states.emplace_back("bank-edited", made([&](ScopeProcessor& p, const std::function<void(int)>& blocks) {
        p.setCurrentProgram(3); blocks(2);
        p.pageSlider("vcfCut", u"412"); p.pageSlider("envAttack", u"35"); p.pageSlider("vcfRes", u"40.5");
        p.pageControl("arpMode", text("up")); p.pageControl("arpRate", text("1/16"));
        p.pageControl("quantise", scope::Json::boolean(true)); p.pageControl("keyScale", text("dorian"));
        p.pageControl("lfoSync0", text("1/4")); p.pageSlider("lfoRate0", u"150"); p.pageControl("lfoSync0", text(""));
        p.pageRoutings("lfo1>gen.freq@0.125;lfo2>gen.level@-0.300");
        p.pageFade(R"({"mode":"both","envs":[{"delay":0.25,"attack":1.5,"decay":0.4,"sustain":0.6,"release":3,"restart":true,"loop":false},{"attack":0.5}]})");
        p.pageClick("tuneJust");
        blocks(2);
        for (int b = 0; b < 8; ++b) { knobTo(p, "cutoff", 300.0f + 40.0f * b); knobTo(p, "attack", 20.0f + 5.0f * b); blocks(1); }
        knobTo(p, "lfo1rate", 75); knobTo(p, "echo", 30); knobTo(p, "output", 70); blocks(2);
        p.pageSlider("vcfCut", u"433");
      }));
      // Two hands: split, the upper hand's own filter and plane by presses of Editing and the links, its own sliders, a plane type.
      states.emplace_back("two-hands", made([&](ScopeProcessor& p, const std::function<void(int)>& blocks) {
        p.setCurrentProgram(5); blocks(2);
        p.pageControl("midiLayers", text("split")); blocks(1);
        p.pageClick("editHandB"); p.pageClick("linkVcf"); p.pageSlider("vcfCut", u"250"); p.pageSlider("amp", u"90");
        p.pageClick("pl1-link"); p.pageControl("pl1-type", text("custom")); p.pageControl("pl1-mirror", text("1"));
        p.pageClick("dl1-link"); p.pageSlider("dl1-mix", u"45");
        p.pageClick("editHandA"); p.pageSlider("vcfCut", u"700");
        blocks(2);
        knobTo(p, "level", 80); knobTo(p, "twist", 40); blocks(2);
        p.pageClick("editHandB"); p.pageSlider("oscBend", u"-35"); p.pageClick("editHandA");
      }));
      // Paint, the painting's Persistence from the knob, Crush's grid from the Plane amount, the photocell, a drawn cycle and a morph end.
      states.emplace_back("paint-and-setup-fields", made([&](ScopeProcessor& p, const std::function<void(int)>& blocks) {
        p.setCurrentProgram(1); blocks(2);
        p.pageClick("drawPaint"); blocks(1);
        knobTo(p, "persistence", 40); blocks(2);
        p.pageControl("pl1-type", text("crush")); blocks(1);
        knobTo(p, "twist", 60); blocks(2);
        p.pageClick("photoButton"); p.pageClick("photoButton"); p.pageClick("photoButton");
        scope::CyclePoints c(scope::kCyclePoints);
        for (std::size_t i = 0; i < c.size(); ++i) c[i] = std::pow(std::sin(2 * 3.141592653589793 * static_cast<double>(i) / static_cast<double>(c.size())), 3);
        p.pageControl("drawn", scope::Json::string(std::string_view("{\"cycle\":\"" + scope::encodeCycle(c) + "\"}")));
        p.pageSlider("amp", u"100"); p.pageClick("morphStoreB"); p.pageSlider("amp", u"40");
        blocks(2);
        knobTo(p, "morph", 50); blocks(2);
      }));
      std::ofstream manifest(dir + "/expected.txt");
      manifest << "# name, the hash of what it played on Linux x86-64, its peak; written by SCOPE_WRITE_OLD_STATES=1\n";
      for (const auto& [name, state] : states) {
        std::ofstream(dir + "/" + name + ".state", std::ios::binary) << state;
        const Played r = play(state);
        manifest << name << " " << hex(r.hash) << " " << exact(r.peak) << "\n";
        std::printf("  (wrote %s/%s.state: %zu bytes, played %s, peak %s)\n", dir.c_str(), name.c_str(), state.size(), hex(r.hash).c_str(), num(r.peak).c_str());
      }
    }
    std::ifstream manifest(dir + "/expected.txt");
    std::string line;
    int fixtures = 0;
    while (std::getline(manifest, line)) {
      if (line.empty() || line[0] == '#') continue;
      std::stringstream fields(line);
      std::string name, expected, peakText;
      fields >> name >> expected >> peakText;
      const std::string state = readFile(dir + "/" + name + ".state");
      if (state.empty()) { check("the project " + name + " is there to open", false); continue; }
      ++fixtures;
      const Played first = play(state);
     #if defined(__linux__) && defined(__x86_64__)
      check("the project " + name + ", saved before A3, plays what it played then", hex(first.hash) == expected,
            hex(first.hash) + " against " + expected + "; peak " + num(first.peak) + " against " + peakText);
     #endif
      const Played again = play(first.saved);
      check("and saved again by this plugin and reopened, plays the same samples", again.hash == first.hash && first.peak > 0.01,
            hex(again.hash) + " against " + hex(first.hash));
      /* And what it saved is the plain setup the hands amount to (the fold,
         A3): no hands, today's version, and saved again from the reopened
         project the same bytes - a host that compares a project with what it
         saved before must not find it changed by being opened. Its null is the
         state as it came, which has its hands. */
      {
        const auto folded = scope::decodeSetup(first.saved), came = scope::decodeSetup(state);
        const bool plain = folded.kind == scope::DecodedSetup::Kind::Read && !folded.setup.get("pluginHands")
                        && scope::jsToNumber(folded.setup.get("v")) == scope::kSetupVersion;
        check("and what it saves is folded: a plain setup at today's version with no hands, saved again the same", plain
              && again.saved == first.saved && came.kind == scope::DecodedSetup::Kind::Read && came.setup.get("pluginHands"),
              std::string(plain ? "plain" : "not plain") + (again.saved == first.saved ? ", the same saved again" : ", another state saved again"));
      }
      // The null: the hands taken out, which the fixture must be able to show.
      auto d = scope::decodeSetup(state);
      d.setup.erase(u"pluginHands");
      const auto bare = scope::encodeSetup(d.setup);
      const Played without = play(bare.value_or(""));
      check("null: the same project without its hands sounds different", without.hash != first.hash,
            hex(without.hash) + ", peak " + num(without.peak));
    }
    check("the projects saved before A3 are there", fixtures >= 3, std::to_string(fixtures) + " in " + dir);
  }

  std::printf("\n--- a project from a newer plugin is refused, kept and said (A3) ---\n");
  {
    /* A state written by a newer plugin (setup version 99), with a field this
       one has never heard of and a shape it has not got. Until A3 it loaded:
       the unknown field kept and written back, the shape read as nothing, and
       the sound played at about -19 dB with no word to anyone. The page
       refuses such a code (loadCode); the plugin now does as the page does:
       it plays nothing of it, keeps the bytes so saving the project again
       does not destroy them, and tells the face. The null is the same state
       stamped with today's version, which loads and plays. */
    juce::AudioBuffer<float> buf(2, block);
    const auto stateWith = [](double v) {
      scope::Json setup = scope::Json::object();
      setup.set("v", scope::Json::number(v));
      setup.set("shape", scope::Json::string(std::string_view("hyperwave")));
      setup.set("futureField", scope::Json::number(7));
      setup.set("pictureAmount", scope::Json::number(0));
      return *scope::btoa(scope::jsonStringify(setup));
    };
    struct Opened { double heard = 0; std::string saved; int refused = 0; };
    const auto open = [&](const std::string& state, bool chooseAfter) {
      ScopeProcessor p;
      p.setStateInformation(state.data(), static_cast<int>(state.size()));
      p.prepareToPlay(rate, block);
      Opened r;
      for (int b = 0; b < 40; ++b) {
        juce::MidiBuffer midi;
        // Struck again after the sound is chosen: a note struck while refused is not kept for later.
        if (b == 0 || b == 21) midi.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        if (chooseAfter && b == 20) p.setCurrentProgram(1);
        buf.clear();
        p.processBlock(buf, midi);
        if (b >= 30) for (int i = 0; i < block; ++i) r.heard += std::fabs(buf.getSample(0, i));
      }
      juce::MemoryBlock m;
      p.getStateInformation(m);
      r.saved.assign(static_cast<const char*>(m.getData()), m.getSize());
      r.refused = p.pageState().refused;
      return r;
    };
    const std::string newer = stateWith(99), today = stateWith(scope::kSetupVersion);
    const Opened refused = open(newer, false), played = open(today, false), replaced = open(newer, true);
    check("a state from a newer plugin plays nothing", refused.heard == 0, "heard " + num(refused.heard));
    check("and saved again is the same bytes it was opened with", refused.saved == newer,
          std::to_string(refused.saved.size()) + " bytes against " + std::to_string(newer.size()));
    check("and the face is told which version it was", refused.refused == 99, std::to_string(refused.refused));
    check("null: the same state at today's version loads and plays, and saves as this plugin writes it",
          played.heard > 1 && played.saved != today && played.refused == 0,
          "heard " + num(played.heard) + ", refused " + std::to_string(played.refused));
    check("a sound chosen from the host's list replaces the refused one: it plays, and is what is saved",
          replaced.heard > 1 && replaced.saved != newer && replaced.refused == 0,
          "heard " + num(replaced.heard) + ", refused " + std::to_string(replaced.refused));

    /* And the one rule for a missing version (setupFromSource): a setup
       object written out, as SCOPE_PRESET takes one, with no version is in
       today's names; one stamped is read as a code of that version, every
       pass from there; one stamped newer is not read at all. Until A3 a
       stamped object older than 17 had the 16 -> 17 pass alone, so a
       version 2 full scale - a place in the table of nine - stayed a place,
       read as decibels; the null is the same field with no version, kept. */
    const auto fullScale = [&](const char* written) {
      setenv("SCOPE_PRESET", written, 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      unsetenv("SCOPE_PRESET");
      // The code as saved, read without decodeSetup, whose migration would read the stamp again.
      struct { scope::Json setup; } d;
      if (const auto text = scope::atob(scope::jsTrim(scope::utf8To16(p.pageState().code))))
        if (auto parsed = scope::jsonParse(*text)) d.setup = std::move(*parsed);
      const scope::Json* c = d.setup.type == scope::Json::Type::Object ? d.setup.get("c0s") : nullptr;
      const bool future = d.setup.type == scope::Json::Type::Object && d.setup.get("futureField");
      return std::make_pair(c && c->type == scope::Json::Type::Number ? c->n : -999.0, future);
    };
    const auto stamped = fullScale(R"({"v":2,"c0s":3})"), bare = fullScale(R"({"c0s":3})"),
               ahead = fullScale(R"({"v":99,"futureField":7})"), aheadNull = fullScale(R"({"v":17,"futureField":7})");
    check("a setup written out with a version is read as a code of that version: version 2's full scale, a place, becomes decibels",
          stamped.first == scope::kFullScaleDb[3], num(stamped.first) + " dB");
    check("null: with no version it is today's names, and the same number is kept as decibels", bare.first == 3, num(bare.first));
    check("and one stamped newer than this plugin is not read: the plugin opens on its own sound, without the newer's field",
          !ahead.second && aheadNull.second, std::string(ahead.second ? "kept" : "dropped") + "; at today's version "
          + (aheadNull.second ? "kept" : "dropped"));
  }

  std::printf("\n--- the version: what a host can see moves with it, and a state says which plugin wrote it (A3) ---\n");
  {
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer none;
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    p.processBlock(buf, none);
    juce::MemoryBlock m;
    p.getStateInformation(m);
    const auto raw = [](const std::string& code) {
      scope::Json setup;
      if (const auto text = scope::atob(scope::jsTrim(scope::utf8To16(code))))
        if (auto parsed = scope::jsonParse(*text)) setup = std::move(*parsed);
      return setup;
    };
    const scope::Json saved = raw(std::string(static_cast<const char*>(m.getData()), m.getSize()));
    const scope::Json* by = saved.type == scope::Json::Type::Object ? saved.get("pluginVersion") : nullptr;
    const std::string wrote = by && by->type == scope::Json::Type::String ? scope::utf16To8(by->s) : std::string("none");
    check("a saved state says which plugin wrote it", wrote == SCOPE_PLUGIN_VERSION, wrote + ", this plugin " + SCOPE_PLUGIN_VERSION);
    ScopeProcessor q;
    q.setStateInformation(m.getData(), static_cast<int>(m.getSize()));
    q.prepareToPlay(rate, block);
    const scope::Json opened = raw(q.pageState().code);
    check("and the instrument it opens in is not handed it: it is the project's record, not the sound's",
          opened.type == scope::Json::Type::Object && !opened.get("pluginVersion"));

    /* What a host can see of the plugin - its name, MIDI, buses, the
       parameters with their groups, names, version hints, ranges and laws,
       and the programs - as text, held to plugin/host-face.txt as written at
       this version. Logic caches all of it by the version (PLAN.md,
       "Releasing"), so a change to any of it under the same number is shown
       to Logic as the old plugin. Changed with the version raised, the file
       is written again: SCOPE_WRITE_HOST_FACE=1 when the shell test runs. */
    const auto face = [](ScopeProcessor& x) {
      std::string out;
      const auto line = [&](const std::string& t) { out += t + "\n"; };
      line("name " + x.getName().toStdString());
      line(std::string("midi in ") + (x.acceptsMidi() ? "yes" : "no") + ", out " + (x.producesMidi() ? "yes" : "no"));
      for (const bool in : { true, false })
        for (int b = 0; b < x.getBusCount(in); ++b) {
          const auto* bus = x.getBus(in, b);
          line(std::string(in ? "input " : "output ") + bus->getName().toStdString() + " "
               + bus->getDefaultLayout().getDescription().toStdString() + (bus->isEnabledByDefault() ? "" : ", off at first"));
        }
      for (const auto* g : x.getParameterTree().getSubgroups(false)) {
        line("group " + g->getID().toStdString() + " " + g->getName().toStdString());
        for (auto* param : g->getParameters(false)) {
          const auto* r = dynamic_cast<juce::RangedAudioParameter*>(param);
          if (!r) { line("  parameter (not ranged) " + param->getName(100).toStdString()); continue; }
          const auto& nr = r->getNormalisableRange();
          std::string law;
          for (const float u : { 0.0f, 0.25f, 0.5f, 0.75f, 1.0f }) law += " " + exact(r->convertFrom0to1(u));
          line("  parameter " + r->getParameterID().toStdString() + " '" + r->getName(100).toStdString() + "' since "
               + std::to_string(r->getVersionHint()) + ", " + exact(nr.start) + " to " + exact(nr.end) + " by " + exact(nr.interval)
               + ", default " + exact(r->convertFrom0to1(r->getDefaultValue())) + ", at its quarters" + law);
        }
      }
      line("programs " + std::to_string(x.getNumPrograms()));
      for (int i = 0; i < x.getNumPrograms(); ++i) line("  " + x.getProgramName(i).toStdString());
      return out;
    };
    const std::string seen = face(p);
    std::string kept, keptVersion;
    {
      std::ifstream file(SCOPE_HOST_FACE);
      std::string first;
      std::getline(file, first);
      if (first.rfind("version ", 0) == 0) keptVersion = first.substr(8);
      std::stringstream rest;
      rest << file.rdbuf();
      kept = rest.str();
    }
    if (std::getenv("SCOPE_WRITE_HOST_FACE")) {
      std::ofstream file(SCOPE_HOST_FACE);
      file << "version " << SCOPE_PLUGIN_VERSION << "\n" << seen;
      kept = seen;
      keptVersion = SCOPE_PLUGIN_VERSION;
      std::printf("  (wrote %s at version %s)\n", SCOPE_HOST_FACE, SCOPE_PLUGIN_VERSION);
    }
    const auto firstDifference = [](const std::string& a, const std::string& b) {
      std::stringstream x(a), y(b);
      std::string l, r;
      while (true) {
        const bool more = static_cast<bool>(std::getline(x, l)), moreR = static_cast<bool>(std::getline(y, r));
        if (!more && !moreR) return std::string("none");
        if (!more || !moreR || l != r) return "'" + (more ? l : std::string("(end)")) + "' where the file has '" + (moreR ? r : std::string("(end)")) + "'";
      }
    };
    const bool same = seen == kept;
    check("what a host can see is what plugin/host-face.txt says it was at this version",
          same && keptVersion == SCOPE_PLUGIN_VERSION,
          same && keptVersion == SCOPE_PLUGIN_VERSION ? std::string("version ") + SCOPE_PLUGIN_VERSION
          : !same && keptVersion == SCOPE_PLUGIN_VERSION
              ? "changed without the version: raise project(VERSION) in plugin/CMakeLists.txt, then run with SCOPE_WRITE_HOST_FACE=1; "
                + firstDifference(seen, kept)
              : "the file is version " + keptVersion + " and the plugin " + SCOPE_PLUGIN_VERSION
                + ": run with SCOPE_WRITE_HOST_FACE=1 to write it at this one");
    // The null: one parameter renamed is told from the file.
    std::string renamed = seen;
    if (const auto at = renamed.find("'Picture'"); at != std::string::npos) renamed.replace(at, 9, "'Pictures'");
    check("null: a parameter renamed reads as a change", renamed != seen && renamed != kept, firstDifference(renamed, kept));
  }

  std::printf("\n--- a steady block allocates nothing (G8) ---\n");
  {
    /* The processor as a host runs it, the whole block: the host's MIDI
       collected, the page's queue, the instrument, the MIDI out handed back
       and the state published. Each run is prepared on the bank's split with
       a chord across both hands, played twenty seconds - the picture's meter
       fills its history in fifteen, and only then answers - and counted for
       four hundred blocks, with one MIDI buffer kept as a host's wrapper
       keeps its own and the pitch wheel moving in every block. The null is the same run with the host moving a
       parameter every block, whose hand and the state's encoding for the
       page still allocate, by design: the counter has to see those. */
    struct Steady { long allocations = 0; double heard = 0; int sent = 0; bool hands = false, bands = false; };
    const auto steady = [&](bool input, const std::function<void(ScopeProcessor&)>& set, bool hostMoves) {
      setenv("SCOPE_PRESET", "Bass under the pad", 1);
      ScopeProcessor p;
      if (input) p.enableAllBuses();
      p.prepareToPlay(rate, block);
      oldBoot();
      set(p);
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer midi;
      midi.ensureSize(2048);
      Steady r;
      long long at = 0;
      const int warm = static_cast<int>(20 * rate / block);
      for (int b = 0; b < warm + 400; ++b) {
        const bool counted = b >= warm;
        for (int i = 0; i < block; ++i) {
          const float x = 0.3f * static_cast<float>(std::sin(0.05 * static_cast<double>(at + i)));
          buf.setSample(0, i, x); buf.setSample(1, i, 0.5f * x);
        }
        at += block;
        midi.clear();
        if (b == 0) for (const int note : { 40, 64, 76 }) midi.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
        // And the pitch wheel moving every block after, a hand on it: the host's MIDI through the block, steadily.
        else midi.addEvent(juce::MidiMessage::pitchWheel(1, 8192 + static_cast<int>(3000 * std::sin(b * 0.07))), block / 4);
        if (hostMoves) p.knob("morph")->setValueNotifyingHost(static_cast<float>(0.5 + 0.4 * std::sin(b * 0.05)));
        const long before = blockAllocations.load();
        countingBlocks = counted;
        p.processBlock(buf, midi);
        countingBlocks = false;
        if (!counted) continue;
        r.allocations += blockAllocations.load() - before;
        for (int i = 0; i < block; ++i) r.heard += std::fabs(buf.getSample(0, i)) + std::fabs(buf.getSample(1, i));
        r.sent += midi.getNumEvents();
      }
      const auto heldIn = [](const auto& voices) { return voices && !voices->empty(); };
      r.hands = heldIn(p.tone().voices) && heldIn(p.toneB().voices);
      r.bands = p.bands();
      return r;
    };
    const Steady held = steady(false, [](ScopeProcessor&) {}, false);
    const Steady bands = steady(true, [](ScopeProcessor& p) {
      p.pageClick("srcMic");
      p.pageControl("srcBands", scope::Json::string(std::u16string(u"1")));
    }, false);
    const Steady arp = steady(false, [](ScopeProcessor& p) { p.pageControl("arpMode", scope::Json::string(std::u16string(u"up"))); }, false);
    const Steady moved = steady(false, [](ScopeProcessor&) {}, true);
    /* Until A3 the host moving a parameter every block was this check's
       null, its hand and the state's bookkeeping allocating by design: the
       check was asserting the fault. A3 took the allocations out, and with
       the owner's word (16 Dec) the automated run joins the steady ones;
       the counter's null is now the next section's, a preset loaded from the
       page, counted by the strict counter, which also counts the frees. */
    check("four hundred steady blocks of the processor allocate nothing: both hands held, an input heard in bands, the arpeggio sent out, "
          "and the host moving a parameter every block",
          held.allocations == 0 && bands.allocations == 0 && arp.allocations == 0 && moved.allocations == 0 && held.hands && held.heard > 0
          && bands.bands && bands.heard > 0 && arp.sent > 0 && moved.heard > 0,
          std::to_string(held.allocations) + ", " + std::to_string(bands.allocations) + ", " + std::to_string(arp.allocations) + " and "
          + std::to_string(moved.allocations) + " allocations; " + std::to_string(arp.sent) + " notes sent; heard " + num(held.heard) + ", "
          + num(bands.heard));
  }

  std::printf("\n--- automation and the page's edits allocate nothing, counted every way (A3) ---\n");
  {
    /* The review of 10 Dec: the check above proves a steady block clean and
       its null proves the commonest thing a host does - automate - is not,
       3 to 4 allocations a parameter a block and the state encoded for the
       page on top, and a hand from the page 3 to 19. These count every
       allocation by any route (`strictAllocations`), on the processor as a
       host runs it, warmed as above: each of the eighteen parameters
       automated alone, then all together, every block; and the page's
       edits - a slider, a menu, a switch - one a block, each queued before
       the block that applies it, while the page reads the state four times
       a second as it does (pageState, on this thread between blocks, as the
       message thread would). Loads - a preset, a code, a state, a program -
       and edits to the routings, the rack and a drawing still allocate,
       and are not here: plugin/PLAN.md, A3, says why. The null is a block
       with a preset loaded from the page, which must be seen to allocate. */
    setenv("SCOPE_PRESET", "Bass under the pad", 1);
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    oldBoot();
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer midi;
    midi.ensureSize(2048);
    int b = 0;
    long freed = 0;
    const auto run = [&](int blocks, const std::function<void(int)>& before) {
      long counted = 0;
      for (int k = 0; k < blocks; ++k, ++b) {
        buf.clear();
        midi.clear();
        if (b == 0) for (const int note : { 40, 64, 76 }) midi.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
        before(k);
        // The page's poll, four times a second at 48 kHz in 512s: every 23rd block, before the block, as a reader would.
        if (b % 23 == 0) (void) p.pageState();
        const long at = strictAllocations.load(), freedAt = strictFrees.load();
        countingBlocks = true;
        p.processBlock(buf, midi);
        countingBlocks = false;
        counted += strictAllocations.load() - at;
        freed += strictFrees.load() - freedAt;
      }
      return counted;
    };
    run(static_cast<int>(20 * rate / block), [](int) {});
    freed = 0;
    std::string automated;
    long automatedTotal = 0;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i) {
      const long n = run(60, [&](int k) { p.knob(i)->setValueNotifyingHost(static_cast<float>(0.5 + 0.4 * std::sin(k * 0.11 + i))); });
      automatedTotal += n;
      if (n) automated += std::string(automated.empty() ? "" : ", ") + ScopeProcessor::kKnobs[i].id + " " + std::to_string(n);
    }
    const long together = run(200, [&](int k) {
      for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i)
        p.knob(i)->setValueNotifyingHost(static_cast<float>(0.5 + 0.4 * std::sin(k * 0.07 + 2.0 * i)));
    });
    check("each of the eighteen parameters automated every block allocates nothing, counted every way",
          automatedTotal == 0, automated.empty() ? std::string("none") : automated);
    check("and all eighteen at once", together == 0, std::to_string(together) + " allocations in 200 blocks");
    const long sliders = run(120, [&](int k) {
      // Past a short string's own room (seven units), as a fractional value is: a command freed here would be seen.
      p.pageSlider("vcfCut", scope::utf8To16(std::to_string(400 + (k % 7) * 37) + ".0625"));
    });
    const long menus = run(120, [&](int k) {
      p.pageControl("arpRate", scope::Json::string(std::u16string(k % 2 ? u"1/16" : u"1/8")));
    });
    const long switches = run(120, [&](int k) { p.pageControl("quantise", scope::Json::boolean(k % 2 == 0)); });
    const long freedInEdits = freed;
    check("and the audio thread frees nothing in all of it: no tree, no command, no hand let go of there",
          freedInEdits == 0, std::to_string(freedInEdits) + " frees" + (kCountsMalloc ? "" : "; not counted on this system"));
    check("the page's edits applied on the audio thread allocate nothing: a slider, a menu and a switch, one a block",
          sliders == 0 && menus == 0 && switches == 0,
          std::to_string(sliders) + ", " + std::to_string(menus) + " and " + std::to_string(switches) + " allocations"
          + (kCountsMalloc ? "" : "; malloc not counted on this system"));
    const long loads = run(4, [&](int k) { if (k == 0) p.pageSetup(scope::encodeSetup(scope::presets()[2].setup).value_or("")); });
    check("null: a preset loaded from the page is seen to allocate", loads > 0, std::to_string(loads) + " allocations");
    /* And the counter itself: an aligned new, an array, a nothrow new and a
       malloc are each seen by it, and by the plain count not at all - the
       routes the plain count missed. Opaque calls, so nothing folds them
       away. */
    {
      struct alignas(64) Wide { double v[8]; };
      const long strictBefore = strictAllocations.load(), plainBefore = blockAllocations.load();
      countingBlocks = true;
      auto* wide = new Wide();
      auto* many = new int[3];
      auto* quiet = new (std::nothrow) double(1);
      void* raw = std::malloc(24);
      countingBlocks = false;
      const volatile auto keep = reinterpret_cast<std::uintptr_t>(wide) ^ reinterpret_cast<std::uintptr_t>(many)
                                 ^ reinterpret_cast<std::uintptr_t>(quiet) ^ reinterpret_cast<std::uintptr_t>(raw);
      (void) keep;
      delete wide; delete[] many; delete quiet; std::free(raw);
      const long seen = strictAllocations.load() - strictBefore, plain = blockAllocations.load() - plainBefore;
      check("null: the counter sees an aligned new, an array, a nothrow new and a malloc, which the plain count does not",
            seen == (kCountsMalloc ? 4 : 3) && plain == 0, std::to_string(seen) + " seen, " + std::to_string(plain) + " by the plain count");
    }
    unsetenv("SCOPE_PRESET");
  }

  std::printf("\n--- the level and the cutoff glide a sample at a time (second review, 1.3) ---\n");
  {
    /* A host's step in the level or the cutoff, at a block of 32, 64, 128 and
       512: the same sound to the bit at every one, and no step in it larger
       than the 20 ms glide allows. Until 11 Nov the instrument walked a
       host's move across the 128-sample steps its block held and the
       generator set it at once, so at 512 the level stepped four times and at
       128 or under once, the whole way: what was heard depended on the
       host's buffer, and zippered. A filtered saw held from the start, its
       envelope at sustain long before the move, which lands at 24576 - a
       block's start at every size. */
    setenv("SCOPE_PRESET", R"({"shape":"ramp","vcfType":1,"vcfCut":400,"pictureAmount":0})", 1);
    const int at = 24576, length = 32768;
    struct Run { std::vector<float> left; std::vector<double> level, cut; };
    // `late` puts the move a block later: the null for the comparison across block sizes.
    const auto play = [&](int size, const char* knob, float to, bool late = false) {
      ScopeProcessor p;
      p.prepareToPlay(rate, size);
      juce::AudioBuffer<float> buf(2, size);
      Run run;
      for (int start = 0; start < length; start += size) {
        if (knob && start == at + (late ? size : 0)) p.knob(knob)->setValueNotifyingHost(p.knob(knob)->convertTo0to1(to));
        buf.clear();
        juce::MidiBuffer m;
        if (start == 0) m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
        p.processBlock(buf, m);
        for (int i = 0; i < size; ++i) run.left.push_back(buf.getSample(0, i));
        run.level.push_back(p.generator().levelNow(0));
        run.cut.push_back(p.generator().cutNow(0));
      }
      return run;
    };
    const auto worst = [](const std::vector<float>& a, const std::vector<float>& b) {
      double w = a.size() == b.size() ? 0 : 1;
      for (std::size_t i = 0; i < std::min(a.size(), b.size()); ++i) w = std::fmax(w, std::fabs(static_cast<double>(a[i]) - b[i]));
      return w;
    };
    for (const char* knob : { "level", "cutoff" }) {
      const float to = std::string(knob) == "level" ? 110.0f : 3000.0f;
      const Run r512 = play(512, knob, to), r128 = play(128, knob, to), r64 = play(64, knob, to), r32 = play(32, knob, to);
      const Run still = play(512, nullptr, 0), late = play(32, knob, to, true);
      const double spread = std::fmax(worst(r512.left, r128.left), std::fmax(worst(r512.left, r64.left), worst(r512.left, r32.left)));
      check(std::string("a host's step in the ") + knob + " sounds the same at blocks of 32, 64, 128 and 512, to the bit",
            spread == 0 && worst(r512.left, still.left) > 0.01,
            "apart by " + num(spread) + "; from the unmoved run by " + num(worst(r512.left, still.left)));
      check(std::string("null: the same step a block of 32 later is told apart"), worst(r32.left, late.left) > 1e-4,
            "apart by " + num(worst(r32.left, late.left)));
    }
    /* The glide itself, read off the generator a sample at a time - a host's
       block of one - after the host puts the level from 55 to 110 and the
       cutoff from 400's 200 Hz or so to 3000's: every step at most the pole's
       share of what was left (the level's in gain, the cutoff's in its
       logarithm), the first of them under a thousandth of the whole, and each
       landed where it was put. */
    const double pole = 1 - std::exp(-1 / (0.020 * rate));
    const auto walk = [&](const char* knob, float to, int samples) {
      ScopeProcessor p;
      p.prepareToPlay(rate, 512);
      juce::AudioBuffer<float> big(2, 512), one(2, 1);
      juce::MidiBuffer m;
      m.addEvent(juce::MidiMessage::noteOn(1, 57, static_cast<juce::uint8>(100)), 0);
      for (int k = 0; k < 48; ++k) { big.clear(); p.processBlock(big, m); m.clear(); }
      const bool level = std::string(knob) == "level";
      const auto read = [&] { return level ? p.generator().levelNow(0) : std::log(p.generator().cutNow(0)); };
      std::vector<double> path { read() };
      p.knob(knob)->setValueNotifyingHost(p.knob(knob)->convertTo0to1(to));
      for (int i = 0; i < samples; ++i) { one.clear(); p.processBlock(one, m); path.push_back(read()); }
      const double target = level ? p.tone().amp : std::log(p.tone().vcfCutoff);
      return std::make_pair(path, target);
    };
    /* Whether a path glides: no step more than the pole's share of what was
       left - and the last, the snap onto the target from within a millionth -
       the first small, the last landed. */
    const auto glides = [&](const std::vector<double>& path, double target) {
      double over = 0;
      for (std::size_t i = 1; i < path.size(); ++i)
        over = std::fmax(over, std::fabs(path[i] - path[i - 1]) - pole * std::fabs(target - path[i - 1]) * (1 + 1e-9) - 1e-6);
      const double whole = std::fabs(target - path.front());
      return std::make_tuple(over <= 0 && whole > 0 && std::fabs(path[1] - path[0]) < 1e-3 * whole * 1.1 && path.back() == target,
                             over, whole);
    };
    for (const char* knob : { "level", "cutoff" }) {
      const auto [path, target] = walk(knob, std::string(knob) == "level" ? 110.0f : 3000.0f, 24000);
      const auto [ok, over, whole] = glides(path, target);
      check(std::string("the ") + knob + " glides from where it was a sample at a time, the pole's share a sample, and lands where it was put",
            ok, "over the pole by " + num(over) + " of " + num(whole) + "; first step " + num(path[1] - path[0])
            + ", last " + exact(path.back()) + " for " + exact(target));
      // The null: the same path stepped the whole way at once, as a value set a block at a time is.
      std::vector<double> stepped(path.size(), target);
      stepped[0] = path[0];
      check(std::string("null: the ") + knob + " put at once is no glide", !std::get<0>(glides(stepped, target)));
    }
    oldBoot();
  }

  std::printf("\n--- change gestures on the host's parameters (second review, 1.2) ---\n");
  {
    /* What the host is told, from the processor's side: a page's gesture on
       a host parameter's slider is begun and ended once whatever the page
       sends - begun twice is one, ended twice is one, ended unbegun is none
       - a slider that is no parameter has none, and the editor going ends
       what is open. Read through a listener, as a host's wrapper hears. */
    ScopeProcessor p;
    p.prepareToPlay(rate, block);
    Heard heard;
    p.addListener(&heard);
    const int level = p.knob("level")->getParameterIndex();
    p.pageGesture("amp", true); p.pageGesture("amp", true);
    p.pageSlider("amp", u"70");
    p.pageGesture("amp", false); p.pageGesture("amp", false);
    p.pageGesture("vcfCut", false);
    // The decay, since the attack became a host knob (18 Nov): a knob that is none, whose gesture the host never hears.
    p.pageGesture("envDecay", true); p.pageGesture("envDecay", false);
    check("a page's gesture reaches the host once: begun, the value, ended, however often the page says so",
          heard.only(level) == "b v e" && heard.kinds() == "b v e", heard.said());
    check("null: a gesture with no begin, or ended twice, is not the one shape",
          !Heard::shaped("v e") && !Heard::shaped("b v e e") && !Heard::shaped("b b v e") && !Heard::shaped("b e") && Heard::shaped("b v v e"));
    heard.events.clear();
    p.pageGesture("amp", true);
    p.endGestures();
    p.endGestures();
    check("and one left open is ended once when the face goes", heard.kinds() == "b e", heard.said());
    p.removeListener(&heard);
  }

  std::printf("\n--- the face's right-click (G5b) ---\n");
  {
    /* A right-click on a knob opens the page's own menu, and the web view's
       (Reload, Inspect) is never shown: the page prevents the contextmenu
       event over everything but a text box, and a web view shows its own
       menu only for an event not prevented. The face opened as a host opens
       it, on a window, under a virtual display (xvfb-run -a) with WebKitGTK;
       without a web view the check says so and fails rather than passing by
       not running. What it cannot do is press the X server's right button:
       the web view is a child process's window, out of JUCE's reach, and the
       container has no XTest tool. So the event is the one WebKit itself
       dispatches for a right button pressed - a contextmenu at the knob's
       centre, at whatever is under that point - run in the plugin's own web
       view, through its own page, and what the check reads is whether that
       engine and page prevent it and open the page's menu. The null: the same
       event over the setup code's text box is not prevented, so the web view
       would show its own there, where Paste is wanted. */
    ScopeProcessor faced;
    faced.prepareToPlay(rate, block);
    std::unique_ptr<juce::AudioProcessorEditor> owned(faced.createEditor());
    auto* face = dynamic_cast<ScopeEditor*>(owned.get());
    if (face == nullptr || !face->hasFace()) {
      check("a web view to open the face in (run under xvfb-run -a, with WebKitGTK)", false, "no web view");
    } else {
      owned->addToDesktop(juce::ComponentPeer::windowHasTitleBar);
      owned->setVisible(true);
      // Shared, so an answer that comes after the wait has given up has somewhere to go.
      const auto ask = [&](const juce::String& script, int waitMs) {
        auto answer = std::make_shared<std::optional<juce::String>>();
        face->evaluate(script, [answer](juce::WebBrowserComponent::EvaluationResult r) {
          if (const juce::var* v = r.getResult()) *answer = v->toString();
          else *answer = "error: " + (r.getError() ? r.getError()->message : juce::String("?"));
        });
        for (int waited = 0; !*answer && waited < waitMs; waited += 20)
          juce::MessageManager::getInstance()->runDispatchLoopUntil(20);
        return answer->value_or("no answer");
      };
      juce::String ready;
      for (int k = 0; k < 300 && ready != "true"; ++k)
        ready = ask("String(typeof openControlMenu === 'function' && typeof faceLaidOut !== 'undefined' && !!faceLaidOut"
                    " && !!document.querySelector('[data-mod-dest=\"gen.amp\"] .knob-face'))", 200);
      const juce::String knob = ask(R"js(
        (() => {
          const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
          closeOverlay();
          // Level is in Wave's header since 19 Nov (web/docs/play-band.md): shown there first.
          setBenchTab('play'); setFigSub('wave');
          const r = document.querySelector('[data-mod-dest="gen.amp"] .knob-face').getBoundingClientRect();
          const x = r.left + r.width / 2, y = r.top + r.height / 2, at = document.elementFromPoint(x, y);
          const e = new MouseEvent('contextmenu', { bubbles: true, cancelable: true, composed: true, button: 2, buttons: 2,
                                                    clientX: x, clientY: y, view: window });
          at.dispatchEvent(e);
          const o = document.querySelector('.over.ctx');
          return JSON.stringify({ prevented: e.defaultPrevented, menu: o ? o.querySelector('.over-title').textContent : null,
                                  items: o ? o.querySelectorAll('.ctx-item').length : 0 });
        })())js", 3000);
      const juce::String text = ask(R"js(
        (() => {
          closeOverlay();
          const box = document.getElementById('presetCode');
          const e = new MouseEvent('contextmenu', { bubbles: true, cancelable: true, button: 2, view: window });
          box.dispatchEvent(e);
          return JSON.stringify({ prevented: e.defaultPrevented, menu: !!document.querySelector('.over.ctx') });
        })())js", 3000);
      check("the face opened in the web view, and the page answered", ready == "true", ready.toStdString());
      check("a right-click on the Level knob opens the page's menu, headed Level, and the web view's own is prevented",
            knob.contains("\"prevented\":true") && knob.contains("\"menu\":\"Level\"") && !knob.contains("\"items\":0"),
            knob.toStdString());
      check("null: over the setup code's text box the web view's own menu is left alone, and the page's does not open",
            text.contains("\"prevented\":false") && text.contains("\"menu\":false"), text.toStdString());

      /* Change gestures (second review, 1.2): a hand on one of the host's
         parameters on the face reaches the host inside one gesture - begun,
         the values, ended - so its touch and latch automation record it.
         Driven in the plugin's own web view, through its own page, as the
         right-click above is: the pointer's events as WebKit would dispatch
         them for a drag, and a key's as it would for an arrow, with the
         arrow's own step written as the browser's default does, since a
         dispatched key event takes no default. Between the steps the audio
         thread's blocks run, so a value sent back from there - an echo,
         outside the gesture - is heard too. */
      Heard heard;
      faced.addListener(&heard);
      const int level = faced.knob("level")->getParameterIndex();
      juce::AudioBuffer<float> gbuf(2, block);
      const auto settle = [&](int ms) {
        for (int waited = 0; waited < ms; waited += 20) {
          juce::MidiBuffer none;
          gbuf.clear();
          faced.processBlock(gbuf, none);
          juce::MessageManager::getInstance()->runDispatchLoopUntil(20);
        }
      };
      // A drag on a knob's face, by its input's id: pressed if `down`, `between` run, `ups` steps up, and let go if `up`.
      const auto drag = [&](const char* dest, int ups, bool down, bool up, const char* between = "") {
        return ask(juce::String(R"js(
          (() => {
            closeOverlay();
            const face = document.getElementById('DEST').parentElement.querySelector('.knob-face');
            const r = face.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
            const ev = (type, dy, buttons) => new PointerEvent(type, { bubbles: true, cancelable: true, composed: true, pointerId: 1,
              pointerType: 'mouse', isPrimary: true, button: 0, buttons, clientX: x, clientY: y - dy, view: window });
            window.__dragged = window.__dragged || 0;
            if (DOWN) { window.__dragged = 0; face.dispatchEvent(ev('pointerdown', 0, 1)); }
            BETWEEN;
            for (let k = 1; k <= UPS; k++) face.dispatchEvent(ev('pointermove', 6 * (window.__dragged + k), 1));
            window.__dragged += UPS;
            if (UP) face.dispatchEvent(ev('pointerup', 6 * window.__dragged, 0));
            return face.parentElement.querySelector('input[type=range]').value;
          })())js").replace("DEST", dest).replace("UPS", juce::String(ups)).replace("DOWN", down ? "true" : "false")
                   .replace("UP)", up ? "true)" : "false)").replace("BETWEEN", between), 3000);
      };
      const juce::String before = ask("el.amp.value", 1000);
      settle(200);
      heard.events.clear();
      const juce::String dragged = drag("amp", 5, true, true);
      settle(400);
      check("a knob dragged on the face is one gesture for the host: begun, its values, ended, and nothing after",
            Heard::shaped(heard.only(level)) && heard.only(level).size() >= 9 && dragged != before && Heard::balanced(heard.kinds()) == 1,
            heard.said() + "; Level " + before.toStdString() + " to " + dragged.toStdString());
      heard.events.clear();
      // The decay, since the attack became a host knob (18 Nov).
      drag("envDecay", 5, true, true);
      settle(400);
      const juce::String decay = ask("el.envDecay.value", 1000);
      check("a knob that is no host parameter, dragged, tells the host nothing", heard.events.empty() && decay != "120",
            heard.said() + "; decay at " + decay.toStdString());
      // And the attack, a host knob since 18 Nov, dragged on Play's Amp figure, is one gesture on its own index.
      heard.events.clear();
      ask("showControl('envAttack'), 1", 1000);
      settle(200);
      drag("envAttack", 5, true, true);
      settle(400);
      const int attackIndex = faced.knob("attack")->getParameterIndex();
      check("the amp envelope's attack, dragged, is one gesture for the host on its own parameter",
            Heard::shaped(heard.only(attackIndex)) && Heard::balanced(heard.kinds()) == 1, heard.said());
      heard.events.clear();
      const juce::String keyed = ask(R"js(
        (() => {
          const input = el.amp;
          input.focus();
          for (let k = 0; k < 3; k++) {
            input.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowUp', bubbles: true, cancelable: true }));
            input.stepUp();
            input.dispatchEvent(new Event('input', { bubbles: true }));
          }
          return input.value;
        })())js", 3000);
      settle(800);
      check("three arrow keys on it are one gesture, ended once they have stopped",
            heard.only(level) == "b v v v e", heard.said() + "; Level at " + keyed.toStdString());
      heard.events.clear();
      const juce::String typed = ask(R"js(
        (() => {
          closeOverlay();
          const face = document.querySelector('[data-mod-dest="gen.amp"] .knob-face');
          face.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, button: 2, view: window }));
          document.querySelector('.over.ctx [data-item="type"]').click();
          const box = document.querySelector('.over.ctx .ctx-typed');
          box.value = '0.33';
          box.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
          return el.amp.value;
        })())js", 3000);
      settle(300);
      const std::string typedHeard = heard.only(level);
      heard.events.clear();
      const juce::String reset = ask(R"js(
        (() => {
          closeOverlay();
          const face = document.querySelector('[data-mod-dest="gen.amp"] .knob-face');
          face.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, button: 2, view: window }));
          document.querySelector('.over.ctx [data-item="reset"]').click();
          return el.amp.value;
        })())js", 3000);
      settle(300);
      check("Type a value and Reset are a gesture each round the one value they send, the typing's probes unsent",
            typedHeard == "b v e" && heard.only(level) == "b v e" && typed == "33" && reset == "55",
            typedHeard + " | " + heard.said() + "; typed " + typed.toStdString() + ", reset " + reset.toStdString());
      /* The host's automation moving the knob: the page follows it, and
         nothing comes back - no gesture and no value of its own. Set as a
         host's wrapper sets it, without telling the listeners. */
      heard.events.clear();
      static_cast<juce::AudioProcessorParameter*>(faced.knob("level"))->setValue(faced.knob("level")->convertTo0to1(91));
      settle(900);
      const juce::String followed = ask("el.amp.value", 1000);
      check("automation moving the knob is followed on the face and sends back nothing, no gesture and no value",
            followed == "91" && heard.events.empty(), heard.said() + "; the face at " + followed.toStdString());
      /* A preset loaded while the knob is held: the gesture ends before the
         load reaches the instrument, and the hand still on the knob opens
         another with its next move. Every gesture closed, none inside
         another. */
      heard.events.clear();
      drag("amp", 3, true, false);
      settle(100);
      drag("amp", 3, false, true, "applyPreset('n:' + BASE_NAME)");
      settle(500);
      const int loaded = Heard::balanced(heard.only(level));
      check("a preset loaded mid-drag ends the gesture, and the hand still on the knob begins another: none left open or nested",
            loaded == 2, heard.only(level) + " (" + std::to_string(loaded) + ")");
      /* The null, live: a page whose drag sends no begin is told apart. */
      heard.events.clear();
      ask("window.__gestureBegin = gestureBegin; window.gestureBegin = () => {}; 'off'", 1000);
      drag("amp", 3, true, true);
      settle(300);
      ask("window.gestureBegin = window.__gestureBegin; 'on'", 1000);
      check("null: the face with its begin taken out sends a drag the host cannot record as one gesture",
            !Heard::shaped(heard.only(level)) && heard.only(level).find('v') != std::string::npos, heard.said());
      // And a hand on the knob as the window closes: its gesture is ended as the face goes.
      heard.events.clear();
      drag("amp", 2, true, false);
      settle(200);
      const std::string held = heard.only(level);
      /* Put away as a host closes it: hidden, the web view's child let go of
         its window while the loop still runs, then the editor gone. Taken off
         the desktop straight away, the X server was asked about a window the
         child had already destroyed (BadWindow), which ends the process. */
      owned->setVisible(false);
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      owned.reset();
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      check("a gesture open as the window closes is ended as the face goes",
            held.size() >= 3 && held.compare(0, 1, "b") == 0 && held.find('e') == std::string::npos
            && Heard::balanced(heard.only(level)) == 1, held + " then " + heard.only(level));
      faced.removeListener(&heard);
    }
  }

  std::printf("\n--- Split point learned from a host's note (15 Nov) ---\n");
  {
    /* Learn armed on the face, and the next note a host's, with no key on
       the screen: in the plugin a host's notes reach the instrument and never
       the face, so until 15 Nov nothing learned it. The instrument's keyboard
       learns it now (Keyboard::learnSplit), keeps the point as the face's own
       splitAt hand and tells the face, which shows it and lets Learn go. Run
       in the plugin's own web view, under xvfb-run -a. The null is the old
       path, live: the same face with the instrument never told Learn is
       armed (hostSendLearn taken out), which learns nothing anywhere. */
    struct Learnt { bool face = false; std::string shown; bool kept = false; std::string keys; std::string play; std::string ink; };
    const auto learnRun = [&](bool told) {
      Learnt out;
      ScopeProcessor learner;
      learner.prepareToPlay(rate, block);
      std::unique_ptr<juce::AudioProcessorEditor> owned(learner.createEditor());
      auto* face = dynamic_cast<ScopeEditor*>(owned.get());
      if (face == nullptr || !face->hasFace()) return out;
      out.face = true;
      owned->addToDesktop(juce::ComponentPeer::windowHasTitleBar);
      owned->setVisible(true);
      const auto ask = [&](const juce::String& script, int waitMs) {
        auto answer = std::make_shared<std::optional<juce::String>>();
        face->evaluate(script, [answer](juce::WebBrowserComponent::EvaluationResult r) {
          if (const juce::var* v = r.getResult()) *answer = v->toString();
          else *answer = "error: " + (r.getError() ? r.getError()->message : juce::String("?"));
        });
        for (int waited = 0; !*answer && waited < waitMs; waited += 20)
          juce::MessageManager::getInstance()->runDispatchLoopUntil(20);
        return answer->value_or("no answer");
      };
      // Blocks played as a host plays them, the message loop let run between, so the face's hands and polls get through.
      const auto play = [&](int blocks, int note) {
        for (int k = 0; k < blocks; ++k) {
          juce::AudioBuffer<float> buf(2, block);
          juce::MidiBuffer m;
          if (k == 0 && note >= 0) m.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
          learner.processBlock(buf, m);
          juce::MessageManager::getInstance()->runDispatchLoopUntil(10);
        }
      };
      juce::String ready;
      for (int k = 0; k < 300 && ready != "true"; ++k)
        ready = ask("String(typeof midiNoteOn === 'function' && typeof hostSync !== 'undefined' && hostSync.on"
                    " && !!document.getElementById('midiSplitLearn'))", 200);
      if (ready != "true") { out.shown = "face not ready: " + ready.toStdString(); return out; }
      /* The on-screen keys are the site's (17 Nov): in the plugin their row
         in Settings is hidden and M opens nothing, since a host has its own
         keys and musical typing; the Keyboard's strip stays. M sent as the
         page hears a key, on the document; the null is the site, in
         striptest.py, where the same M opens them. */
      out.keys = ask("(() => { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'm', code: 'KeyM', bubbles: true }));"
                     " return JSON.stringify({ row: el.keysOpenRow.hidden, open: screenKeys.open,"
                     " strip: !!el.midiStrip && el.midiStrip.closest('[data-band]') === el.midiGroup }); })()", 2000).toStdString();
      /* Play in the plugin's face (18 Nov, web/docs/play-figures.md): the band, the settings row and the
         figures, a column; Amp, Filter and Wave along the figures' top; the amp envelope drawn with its
         points to take hold of and its six knobs in their row; and Two hands keeping its place in Dyad.
         Since 19 Nov (web/docs/play-band.md) the band is 140 px (120 compact) with the split row over the
         keys and nothing on them, and Wave's header is the Generator, moved there, not copied. */
      out.play = ask("(() => { setView('bench'); setBenchTab('play'); setFigSub('amp'); paintFigs(true); setMidiMode('poly');"
                     " const pill = () => { const r = el.midiTwoHands.getBoundingClientRect(); return Math.round(r.left) + ',' + Math.round(r.top); };"
                     " const poly = pill(); setMidiMode('dyad'); const dyad = pill(); setMidiMode('poly');"
                     " return JSON.stringify({ column: [...el.benchBody.children].map((c) => c.className.split(' ')[0]).join(','),"
                     " tabs: [...document.querySelectorAll('#figBar [role=tab]')].map((t) => t.dataset.sub).join(','),"
                     " points: el.ampPlot.querySelectorAll('[data-handle]').length > 3, knobs: el.ampKnobs.querySelectorAll('.knob-row').length,"
                     " pill: poly === dyad, scroll: el.benchBody.scrollHeight - el.benchBody.clientHeight <= 1,"
                     " band: Math.round(el.midiGroup.getBoundingClientRect().height / (pageZoom || 1)) === (document.body.dataset.compact !== undefined ? 120 : 140),"
                     " clear: el.midiKindsRow.getBoundingClientRect().bottom <= el.midiStrip.closest('.kb-box').getBoundingClientRect().top + 0.5,"
                     " gen: el.toneRows.parentElement === el.waveGroup && document.querySelectorAll('#shape').length === 1 }); })()", 3000).toStdString();
      /* Ink in the plugin's face (19 Nov, web/docs/ink-figures.md): a figure area alone, Oscillator and
         Shaping along its top; the Oscillator's two channels drawn with its eleven controls in one row, and
         Shaping's curve drawn; nothing scrolled. Drawn in WebKit from the hand's tone, as in the browser. */
      out.ink = ask("(() => { setBenchTab('ink'); window.__ink.setSub('osc'); window.__ink.paint(true);"
                    " const z = pageZoom || 1, R = (n) => n.getBoundingClientRect();"
                    " const rows = new Set([...el.oscGroup.querySelectorAll('.ink-knobs > .menu-row')].map((n) => Math.round(R(n).bottom / z))).size;"
                    " const o = { column: [...el.benchBody.children].map((c) => c.className).join(','),"
                    " tabs: [...document.querySelectorAll('#inkBar [role=tab]')].map((t) => t.dataset.sub).join(','),"
                    " wave: !!el.oscWave.querySelector('[data-left]') && !!el.oscWave.querySelector('[data-right]'),"
                    " knobs: el.oscGroup.querySelectorAll('.ink-knobs > .menu-row').length, rows,"
                    " scroll: el.benchBody.scrollHeight - el.benchBody.clientHeight <= 1 };"
                    " window.__ink.setSub('shp'); window.__ink.paint(true); o.curve = !!el.shpCurve.querySelector('[data-curve]');"
                    " o.scrollShp = el.benchBody.scrollHeight - el.benchBody.clientHeight <= 1;"
                    " window.__ink.setSub('osc'); setBenchTab('play'); return JSON.stringify(o); })()", 3000).toStdString();
      ask(juce::String("(() => { const d = document.getElementById('helpDialog'); if (d && d.open) d.close();")
          + (told ? "" : " window.hostSendLearn = () => {};")
          // In Poly, where a split is (17 Nov: the strip's line names the point there, and only there).
          + " el.midiPoly.click(); el.midiLayers.value = 'split'; el.midiLayers.dispatchEvent(new Event('change'));"
            " el.midiSplitLearn.click(); return el.midiSplitLearn.textContent; })()", 2000);
      play(20, -1);
      play(80, 55);  // G3, from the host
      // The key's name is the strip's line since 17 Nov; Learn's own words only say it is waiting.
      const juce::String shown = ask("JSON.stringify({ point: midi.layers.point, learning: midi.layers.learning,"
                                     " text: el.midiStripLine.textContent })", 2000);
      out.shown = shown.toStdString();
      juce::MemoryBlock saved;
      learner.getStateInformation(saved);
      const auto decoded = scope::decodeSetup(std::string_view(static_cast<const char*>(saved.getData()), saved.getSize()));
      /* The point is the project's splitAt field: the plugin saves the setup
         its hands amount to (the fold, 17 Dec), so the hand that set it is
         folded in. Until the fold this looked for the splitAt hand; the
         owner agreed the change in the fold's session (17 Dec). */
      if (const auto* at = decoded.setup.get(u"splitAt"))
        out.kept = (at->type == scope::Json::Type::Number && at->n == 55) || (at->type == scope::Json::Type::String && at->s == u"55");
      owned->setVisible(false);
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      owned.reset();
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      return out;
    };
    const Learnt told = learnRun(true), untold = learnRun(false);
    if (!told.face) {
      check("a web view to open the face in (run under xvfb-run -a, with WebKitGTK)", false, "no web view");
    } else {
      check("Split point armed on the face and a host's G3 with no key on the screen: the split is G3, shown on the face and kept in the project",
            told.kept && told.shown.find("\"point\":55") != std::string::npos && told.shown.find("\"learning\":false") != std::string::npos
              && told.shown.find("G3 and up") != std::string::npos,
            told.shown + (told.kept ? "; kept" : "; not kept"));
      check("in the plugin the on-screen keys' row is hidden and M opens nothing, and the Keyboard's strip is on Play",
            told.keys == "{\"row\":true,\"open\":false,\"strip\":true}", told.keys);
      check("Play in the plugin is the band, the settings row and the figures, Amp, Filter and Wave, the amp envelope drawn with its six knobs, "
            "Two hands in one place in Poly and Dyad, nothing scrolled, the band its one height with the split row clear of the keys, "
            "and the Generator Wave's header",
            told.play == "{\"column\":\"bench-band,play-set,play-figs\",\"tabs\":\"amp,filter,wave\",\"points\":true,\"knobs\":6,\"pill\":true,\"scroll\":true,"
                         "\"band\":true,\"clear\":true,\"gen\":true}",
            told.play);
      check("Ink in the plugin is its figure area, Oscillator and Shaping, both channels drawn with eleven controls in one row, "
            "Shaping's curve drawn, and neither scrolled",
            told.ink == "{\"column\":\"play-figs ink-figs\",\"tabs\":\"osc,shp\",\"wave\":true,\"knobs\":11,\"rows\":1,\"scroll\":true,"
                        "\"curve\":true,\"scrollShp\":true}",
            told.ink);
      check("null: the instrument never told Learn is armed learns nothing from the host's note, and the face still waits for a key",
            !untold.kept && untold.shown.find("\"point\":60") != std::string::npos && untold.shown.find("\"learning\":true") != std::string::npos,
            untold.shown + (untold.kept ? "; kept" : "; not kept"));
    }
  }

  std::printf("\n--- a host's chord split by notes (16 Nov) ---\n");
  {
    /* The split by notes (web/docs/split-by-notes.md), decided by the core's
       keyboard, so the plugin's hands are the site's. A project that splits
       by notes, Lower: 1, with the upper hand silent (bAmp nought), handed
       over as a host hands a state over; then the host plays C3 E3 G3 and,
       while they are held, A2. The site deals A2 and C3 to the lower hand
       and E3 and G3 to the upper (layertest.py reads the same chord off the
       site's lanes), so only A2 and C3 may be heard. The null is the same
       project split by key at C4, which the instrument would play if it did
       not read the new fields: all four in the lower hand, all four heard. */
    const auto heardOf = [&](const char* by) {
      const std::string json = std::string(R"({"shape":"sine","midiMode":"poly","layers":"split","splitAt":60,"splitBy":")") + by
          + R"(","splitEnd":"lower","splitCount":1,"bAmp":0,"pictureAmount":0,"display":"xy"})";
      const auto code = scope::encodeSetup(*scope::jsonParse(scope::utf8To16(json)));
      ScopeProcessor p;
      if (code) p.setStateInformation(code->data(), static_cast<int>(code->size()));
      p.prepareToPlay(rate, block);
      std::vector<float> mono;
      for (int k = 0; k < 48; ++k) {
        juce::AudioBuffer<float> buf(2, block);
        buf.clear();
        juce::MidiBuffer m;
        if (k == 0) for (const int note : { 48, 52, 55 })
          m.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 10 + note);
        if (k == 4) m.addEvent(juce::MidiMessage::noteOn(1, 45, static_cast<juce::uint8>(100)), 10);
        p.processBlock(buf, m);
        for (int i = 0; i < block; ++i) mono.push_back(buf.getSample(0, i) + buf.getSample(1, i));
      }
      // A Hann-windowed single bin at each note, over the last 16384 samples.
      std::array<double, 4> level {};
      const std::size_t n = 16384, from = mono.size() - n;
      const int notes[4] = { 45, 48, 52, 55 };
      for (int j = 0; j < 4; ++j) {
        const double f = juce::MidiMessage::getMidiNoteInHertz(notes[j]);
        double re = 0, im = 0;
        for (std::size_t i = 0; i < n; ++i) {
          const double w = 0.5 - 0.5 * std::cos(2 * juce::MathConstants<double>::pi * static_cast<double>(i) / static_cast<double>(n - 1));
          const double ph = 2 * juce::MathConstants<double>::pi * f * static_cast<double>(i) / rate;
          re += mono[from + i] * w * std::cos(ph);
          im -= mono[from + i] * w * std::sin(ph);
        }
        level[static_cast<std::size_t>(j)] = std::hypot(re, im) / static_cast<double>(n);
      }
      juce::MemoryBlock saved;
      p.getStateInformation(saved);
      const auto decoded = scope::decodeSetup(std::string_view(static_cast<const char*>(saved.getData()), saved.getSize()));
      const auto* kept = decoded.setup.get(u"splitBy");
      return std::make_pair(level, kept && kept->type == scope::Json::Type::String ? scope::utf16To8(kept->s) : std::string("-"));
    };
    const auto [byNotes, keptNotes] = heardOf("notes");
    const auto [byKey, keptKey] = heardOf("key");
    const auto say = [](const std::array<double, 4>& l) {
      return "A2 " + num(l[0]) + ", C3 " + num(l[1]) + ", E3 " + num(l[2]) + ", G3 " + num(l[3]);
    };
    const auto lowerOnly = [](const std::array<double, 4>& l) {
      const double top = std::fmax(l[0], l[1]);
      return l[0] > 1e-3 && l[1] > 1e-3 && l[2] < top * 0.01 && l[3] < top * 0.01;
    };
    check("a host's C3 E3 G3 and then A2, split by notes with the lowest one counted: A2 and C3 in the lower hand, as the site deals them, and E3 and G3 in the upper, silent here",
          lowerOnly(byNotes) && keptNotes == "notes", say(byNotes) + "; the project keeps splitBy " + keptNotes);
    check("null: the same project split by key at C4 plays all four in the lower hand",
          !lowerOnly(byKey) && byKey[2] > 1e-3 && byKey[3] > 1e-3 && keptKey != "notes", say(byKey) + "; splitBy " + keptKey);

    /* The look-ahead (16 Nov): split by notes the keyboard holds every note
       back 10 ms, so it can deal a chord before any of it sounds, and the
       host is not told (PluginProcessor.h says why). A host's C3 at sample
       40 of the third block, into the same project split by notes and by
       key: the first sample heard is exactly 10 ms of samples later by
       notes, and the host is told the same latency for both. The null is a
       figure that counted the look-ahead, 10 ms more, which the told figure
       must not be. */
    double windowKept = -1;
    const auto onset = [&](const char* by, const char* window = nullptr) {
      const std::string json = std::string(R"({"shape":"sine","midiMode":"poly","layers":"split","splitAt":60,"splitBy":")") + by
          + R"(","splitEnd":"lower","splitCount":1,"pictureAmount":0,"display":"xy")"
          + (window ? std::string(R"(,"splitWindow":)") + window : std::string()) + "}";
      const auto code = scope::encodeSetup(*scope::jsonParse(scope::utf8To16(json)));
      ScopeProcessor p;
      if (code) p.setStateInformation(code->data(), static_cast<int>(code->size()));
      p.prepareToPlay(rate, block);
      int first = -1;
      for (int k = 0; k < 24; ++k) {
        juce::AudioBuffer<float> buf(2, block);
        buf.clear();
        juce::MidiBuffer m;
        if (k == 2) m.addEvent(juce::MidiMessage::noteOn(1, 48, static_cast<juce::uint8>(100)), 40);
        p.processBlock(buf, m);
        for (int i = 0; i < block && first < 0; ++i)
          if (std::fabs(buf.getSample(0, i)) + std::fabs(buf.getSample(1, i)) > 1e-6) first = k * block + i;
      }
      p.reportLatency();
      juce::MemoryBlock saved;
      p.getStateInformation(saved);
      const auto decoded = scope::decodeSetup(std::string_view(static_cast<const char*>(saved.getData()), saved.getSize()));
      const auto* kept = decoded.setup.get(u"splitWindow");
      windowKept = kept && kept->type == scope::Json::Type::Number ? kept->n : -1;
      return std::make_pair(first, p.getLatencySamples());
    };
    const auto [notesAt, notesTold] = onset("notes");
    const auto [keyAt, keyTold] = onset("key");
    const int ahead = static_cast<int>(std::lround(0.010 * rate));
    check("a host's note split by notes sounds exactly 10 ms of samples after the same note split by key",
          keyAt > 2 * block && notesAt - keyAt == ahead,
          "by notes from sample " + std::to_string(notesAt) + ", by key from " + std::to_string(keyAt) + ", 10 ms is " + std::to_string(ahead));
    check("and the host is told the same latency for both: the look-ahead is not reported",
          notesTold == keyTold && notesTold >= 0, "told " + std::to_string(notesTold) + " by notes, " + std::to_string(keyTold) + " by key");
    check("null: a figure that counted the look-ahead would be 10 ms more than the key split's", notesTold != keyTold + ahead,
          std::to_string(keyTold + ahead));
    /* The Chord window (16 Nov) is the project's: one that sets it to 0
       plays a host's note split by notes at once, on the key split's sample,
       and keeps the 0 in its state; one set to 15 waits 15 ms. The null is
       the default's 10 ms, which neither may be. */
    const int zeroAt = onset("notes", "0").first;
    const double zeroKept = windowKept;
    const int fifteenAt = onset("notes", "15").first;
    check("a project with a Chord window of 0 plays a host's note split by notes at once, and keeps the 0",
          zeroAt == keyAt && zeroKept == 0, "from sample " + std::to_string(zeroAt) + ", kept " + num(zeroKept));
    check("and one of 15 waits 15 ms of samples", fifteenAt - keyAt == static_cast<int>(std::lround(0.015 * rate)),
          std::to_string(fifteenAt - keyAt));
    check("null: the default window's 10 ms is neither", zeroAt - keyAt != ahead && fifteenAt - keyAt != ahead);
  }

  std::printf("\n--- the latency told to the host ---\n");
  {
    /* The oversampled stages put the sound 31 samples late each - the
       voice's shaper, then the plane's non-linear stage - and the host is
       told so once a setup has loaded (12 Nov): the bank's base and its
       Settled sounds run neither, a radial clip runs the plane's (Tines at
       the radius did, until the tine sounds left the bank on 30 Nov: a setup
       of it is loaded as the page loads one now), and a Breathing sound's
       picture stage switches the shaper in, for Glow's push on the fold. It
       switched the plane's in too, 62 in all, until the owner took Memory's
       push on the Plane's twist out on 2 Dec (matrix.h's kStageBundles), so a
       Breathing sound is 31 now, the clip's. Loaded as a
       host loads a program, each is read after its tenth of a second and
       told from the message thread, and must be what the instrument's own
       stages say. The null: the Picture amount moved to nought by the host,
       which is no load, takes the stage out - the instrument says nought
       - and the host is still told 31, which is the choice (never per
       block); a report that followed the stages would read nought there. */
    // On the base, as a fresh instance opens: the blocks above leave SCOPE_PRESET naming the corpus's sounds.
    const char* was = std::getenv("SCOPE_PRESET");
    const std::string kept = was ? was : "";
    unsetenv("SCOPE_PRESET");
    ScopeProcessor lat;
    lat.prepareToPlay(rate, block);
    if (was) setenv("SCOPE_PRESET", kept.c_str(), 1);
    juce::AudioBuffer<float> buf(2, block);
    const auto blocks = [&](int n) {
      for (int k = 0; k < n; ++k) { buf.clear(); juce::MidiBuffer m; lat.processBlock(buf, m); }
    };
    const auto program = [&](const std::string& name) {
      for (std::size_t i = 0; i < scope::presets().size(); ++i)
        if (scope::presets()[i].name == name) return static_cast<int>(i) + 1;
      return -1;
    };
    // A program's latency, told: and the stages' own at the same moment.
    const auto told = [&](int index) {
      if (index >= 0) lat.setCurrentProgram(index);
      blocks(12);
      lat.reportLatency();
      // Less the limiter's lookahead (5a), which is told on top of the stages' whatever loads.
      return std::make_pair(lat.getLatencySamples() - lat.limiterLatency(), lat.stageDelayNow());
    };
    const auto base = told(-1);
    const auto breathing = told(program("Harmonic tone"));
    // The radial clip, as Tines at the radius had it, loaded from the page.
    // In today's names, brought up to version 17 before it is encoded, as the page's codec does (the free rack's R1).
    const auto clipCode = scope::encodeSetup(migrated16(*scope::jsonParse(scope::utf8To16(
        R"({"shape":"sine","freq":220,"timebase":3,"midiMode":"poly","oscRatio":1,"oscFm":8,"vcfType":1,"vcfCut":700,)"
        R"("atk":1,"dec":1000,"sus":25,"rel":500,"display":"xy","persistence":"0.3","oscScan":50,"scanStrike":100,)"
        // Custom named (1 Dec): a code made now is not read by the version-16 pass, and Radial is Custom's.
        R"("pictureAmount":0,"planeType":"custom","planeLimit":1,"planeRadius":20})"))));
    const bool clipTaken = clipCode && lat.pageSetup(*clipCode, "");
    const auto tines = clipTaken ? told(-1) : std::make_pair(-1, -1);
    // A Settled sound: the bank's first under that heading, by heading rather than by name.
    std::string settledName;
    for (const auto& p : scope::presets()) if (settledName.empty() && p.section == "Settled") settledName = p.name;
    const auto settled = told(program(settledName));
    const std::string settledCode = lat.pageState().code;  // its setup code, for the page to load below
    const auto pad = told(program("Slow pad"));
    const auto pair = [](std::pair<int, int> p) { return std::to_string(p.first) + " (stages " + std::to_string(p.second) + ")"; };
    // The limiter's lookahead first: 6 ms, as the page's DynamicsCompressorNode has it.
    check("and the limiter's lookahead is told too: 6 ms at this rate",
          lat.limiterLatency() == static_cast<int>(0.006f * static_cast<float>(rate)) && lat.limiterLatency() > 0,
          std::to_string(lat.limiterLatency()) + " frames at " + std::to_string(rate));
    check("the host is told the stages' latency once a setup loads: the base and a Settled sound 0, the radial clip 31, a Breathing sound 31",
          base == std::make_pair(0, 0) && settled == std::make_pair(0, 0) && tines == std::make_pair(31, 31)
          && breathing == std::make_pair(31, 31) && pad == std::make_pair(31, 31),
          "base " + pair(base) + ", " + settledName + " " + pair(settled) + ", the radial clip " + pair(tines)
          + ", Harmonic tone " + pair(breathing) + ", Slow pad " + pair(pad));
    auto* amount = lat.knob("picture");
    static_cast<juce::AudioProcessorParameter*>(amount)->setValue(amount->convertTo0to1(0));
    blocks(40);
    lat.reportLatency();
    const int moved = lat.getLatencySamples() - lat.limiterLatency(), stages = lat.stageDelayNow();
    check("null: the Picture amount taken to nought by the host is no load - the stages go, and the host is still told what the load said",
          stages == 0 && moved == 31, "told " + std::to_string(moved) + ", the stages now " + std::to_string(stages));
    // And a setup the page loads - a preset, a code, an undo step - is a load like a program: the Settled code, told 0 again.
    const bool taken = lat.pageSetup(settledCode, "");
    const auto paged = told(-1);
    check("a setup loaded from the page is read again too: the Settled sound's code, told 0 after the 31 the null left",
          taken && paged == std::make_pair(0, 0), (taken ? "taken, " : "refused, ") + pair(paged));
  }

  std::printf("\n--- the limiter, last on what the host gets (5a) ---\n");
  {
    /* Since stage 5, step 5a the instrument limits and clamps its own output,
       the page's limiter ported (scope/limiter.h), so a host is never handed
       more than full scale: before it, a chord of six sines at full Level in
       Poly reaches 3.7 here without it. The null is the same chord with the limiter off. */
    const auto hot = [&](bool limited) {
      setenv("SCOPE_PRESET", R"({"v":11,"shape":"sine","amp":100,"midiMode":"poly","pictureAmount":0})", 1);
      ScopeProcessor p;
      p.prepareToPlay(rate, block);
      oldBoot();
      if (!limited) unlimited(p);
      juce::AudioBuffer<float> buf(2, block);
      float most = 0;
      for (int k = 0; k < 200; ++k) {
        buf.clear();
        juce::MidiBuffer m;
        if (k == 1) for (const int n : { 45, 52, 57, 61, 64, 69 }) m.addEvent(juce::MidiMessage::noteOn(1, n, 1.0f), 10);
        p.processBlock(buf, m);
        most = std::fmax(most, std::fmax(buf.getMagnitude(0, 0, block), buf.getMagnitude(1, 0, block)));
      }
      return most;
    };
    const float held = hot(true), bare = hot(false);
    check("a chord of six at full Level reaches the host under full scale: under the clamp's ceiling", held > 0.5 && held <= 0.99f,
          "peak " + num(held));
    check("null: the same chord with the limiter off passes full scale", bare > 1, "peak " + num(bare));
  }

  {
    /* auval's "parameters retain value across reset and initialization"
       (17 Nov, the first Mac build): a host sets each parameter, then
       initialises the plugin again - prepareToPlay, as a rate or a device
       changes, and reset - and reads them back. Each came back as the setup's
       own, the host's value thrown away: prepare loaded the instrument's
       setup, which had never been given the host's values (no block had run
       to apply them), and its read-back wrote every parameter from it. In
       Logic that is a knob moved, or automation set, lost to a sample-rate
       change. Asked of a plugin prepared and played, and of one set before it
       was ever prepared, as auval sets them, and - what auval does, and the
       first fix missed (a4e937e: green here, the Mac's auval still red) - of
       one handed a program or a state with no block since, as auval's preset
       and class-info tests leave it: the program waiting won at the next
       prepare over the parameters set after it. Then one block, and the
       instrument's sliders must be where the parameters are, so the setup
       stays in step. The null: a state handed over after the parameters were
       set still wins, as a project's state must. */
    const auto aside = [](float v01) { return v01 < 0.5f ? 0.8f : 0.2f; };
    enum class Before { prepared, nothing, program, state };
    const auto sequence = [&](Before before) {
      ScopeProcessor p;
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      if (before != Before::nothing) { p.prepareToPlay(rate, block); buf.clear(); p.processBlock(buf, m); }
      // Handed over and left waiting: no block runs before the parameters are set.
      if (before == Before::program) p.setCurrentProgram(p.getNumPrograms() - 1);
      if (before == Before::state) {
        juce::MemoryBlock held;
        p.getStateInformation(held);
        p.setStateInformation(held.getData(), static_cast<int>(held.getSize()));
      }
      std::array<float, ScopeProcessor::kKnobs.size()> want {};
      for (std::size_t i = 0; i < want.size(); ++i) {
        auto* k = p.knob(i);
        k->setValueNotifyingHost(aside(k->convertTo0to1(k->get())));
        want[i] = k->get();
      }
      p.prepareToPlay(rate, block);
      p.reset();
      p.releaseResources();
      p.prepareToPlay(rate, block);
      std::string kept, lost, unfollowed;
      for (std::size_t i = 0; i < want.size(); ++i)
        (p.knob(i)->get() == want[i] ? kept : lost) += std::string(ScopeProcessor::kKnobs[i].id) + "=" + num(p.knob(i)->get())
                                                      + (p.knob(i)->get() == want[i] ? " " : " (set " + num(want[i]) + ") ");
      buf.clear(); p.processBlock(buf, m);
      for (std::size_t i = 0; i < want.size(); ++i) {
        const double at = p.slider(ScopeProcessor::kKnobs[i].slider);
        if (std::fabs(at - want[i]) > 1e-4 * (1 + std::fabs(want[i]))) unfollowed += std::string(ScopeProcessor::kKnobs[i].slider) + "=" + num(at) + " ";
      }
      return std::make_pair(lost, unfollowed);
    };
    for (const auto [before, said] : { std::pair { Before::prepared, "on a prepared plugin" },
                                       std::pair { Before::nothing, "before the plugin was prepared" },
                                       std::pair { Before::program, "after a program was chosen, with no block since" },
                                       std::pair { Before::state, "after a state was handed over, with no block since" } }) {
      const auto [lost, unfollowed] = sequence(before);
      check(std::string("every host parameter set ") + said
                + " keeps its value through prepareToPlay, reset and prepareToPlay again (auval), and its slider follows",
            lost.empty() && unfollowed.empty(), "lost: " + lost + "; sliders not there: " + unfollowed);
    }
    ScopeProcessor saved;
    saved.prepareToPlay(rate, block);
    {
      juce::AudioBuffer<float> buf(2, block);
      juce::MidiBuffer m;
      buf.clear(); saved.processBlock(buf, m);
    }
    juce::MemoryBlock state;
    saved.getStateInformation(state);
    ScopeProcessor loaded;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i) loaded.knob(i)->setValueNotifyingHost(aside(saved.knob(i)->convertTo0to1(saved.knob(i)->get())));
    loaded.setStateInformation(state.getData(), static_cast<int>(state.getSize()));
    loaded.prepareToPlay(rate, block);
    std::string differ;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i)
      if (loaded.knob(i)->get() != saved.knob(i)->get()) differ += std::string(ScopeProcessor::kKnobs[i].id) + " ";
    check("null: parameters set and then a state handed over - the state's values win, as a project reopened", differ.empty(),
          "not the state's: " + differ);
  }

  std::printf("\n--- painting (step 2): Trace and Paint, and the painting's Persistence, in the plugin ---\n");
  {
    /* The host's Persistence knob follows whichever the screen draws: in
       Paint it moves the painting's half-life and leaves the trace's, Trace
       pressed reads the knob back to the trace's place, and - auval's
       "parameters retain value across reset and initialization" - a value the
       host set while Paint is shown survives prepareToPlay, reset and
       prepareToPlay again, its slider following. The null: the knob read back
       on switching does move, so a check that it stays put could fail. */
    std::size_t memory = 0;
    for (std::size_t i = 0; i < ScopeProcessor::kKnobs.size(); ++i)
      if (std::string(ScopeProcessor::kKnobs[i].slider) == "scanMemory") memory = i;
    ScopeProcessor painted;
    painted.prepareToPlay(rate, block);
    juce::AudioBuffer<float> buf(2, block);
    juce::MidiBuffer m;
    const auto step = [&](int n) { for (int k = 0; k < n; ++k) { buf.clear(); juce::MidiBuffer none; painted.processBlock(buf, none); } };
    step(2);
    const double traceAt = painted.tracePersistence();
    painted.pageClick("drawPaint");
    step(4);
    auto* knob = painted.knob(memory);
    const float inPaint = knob->get();
    knob->setValueNotifyingHost(knob->convertTo0to1(40.0f));
    step(4);
    const double half = painted.paintPersistence(), traceKept = painted.tracePersistence();
    check("the host's Persistence knob in Paint moves the painting's half-life (6.8 s at 40) and leaves the trace's",
          inPaint == 58.0f && std::fabs(half - 6.8) < 1e-9 && traceKept == traceAt,
          "knob opened at " + num(inPaint) + ", " + num(half) + " s, the trace's " + num(traceKept));
    painted.prepareToPlay(rate, block);
    painted.reset();
    painted.releaseResources();
    painted.prepareToPlay(rate, block);
    step(2);
    check("and keeps it through prepareToPlay, reset and prepareToPlay again (auval), the slider and the half-life following",
          knob->get() == 40.0f && painted.slider("scanMemory") == 40 && std::fabs(painted.paintPersistence() - 6.8) < 1e-9,
          num(knob->get()) + ", slider " + num(painted.slider("scanMemory")) + ", " + num(painted.paintPersistence()) + " s");
    painted.pageClick("dispXY");  // a trace view pressed is the trace again
    step(4);
    const float inTrace = knob->get();
    check("Trace pressed: the knob reads back to the trace's place, and the painting's half-life stays",
          inTrace == static_cast<float>(painted.slider("scanMemory")) && std::fabs(painted.paintPersistence() - 6.8) < 1e-9,
          num(inTrace) + " against the slider's " + num(painted.slider("scanMemory")));
    check("null: the trace's place is not the painting's, so a knob left where Paint had it would fail", inTrace != 40.0f, num(inTrace));
    juce::MemoryBlock held;
    painted.getStateInformation(held);
    ScopeProcessor reopened;
    reopened.setStateInformation(held.getData(), static_cast<int>(held.getSize()));
    reopened.prepareToPlay(rate, block);
    for (int k = 0; k < 2; ++k) { buf.clear(); juce::MidiBuffer none; reopened.processBlock(buf, none); }
    check("a project reopened keeps both Persistences", std::fabs(reopened.paintPersistence() - 6.8) < 1e-9
          && reopened.tracePersistence() == painted.tracePersistence(),
          num(reopened.paintPersistence()) + " s and " + num(reopened.tracePersistence()));
  }
  {
    /* The face in the plugin's web view paints from the strokes the plugin
       serves (paint/COUNT.bin): Paint pressed on the face, a chord from the
       host, and the page asked how far it has read and how it paints - on
       WebKitGTK's graphics, or the core's map drawn plain where it has none -
       and what its frames cost. The null is the count before the chord. */
    ScopeProcessor seen;
    seen.prepareToPlay(rate, block);
    std::unique_ptr<juce::AudioProcessorEditor> owned(seen.createEditor());
    auto* face = dynamic_cast<ScopeEditor*>(owned.get());
    if (face == nullptr || !face->hasFace()) {
      check("a web view to open the face in (run under xvfb-run -a, with WebKitGTK)", false, "no web view");
    } else {
      owned->addToDesktop(juce::ComponentPeer::windowHasTitleBar);
      owned->setVisible(true);
      juce::AudioBuffer<float> buf(2, block);
      const auto clock0 = juce::Time::getMillisecondCounterHiRes();
      double played = 0;
      const auto run = [&](int ms, juce::MidiBuffer* first = nullptr) {
        if (first != nullptr) { buf.clear(); seen.processBlock(buf, *first); played += block; }
        const double until = juce::Time::getMillisecondCounterHiRes() + ms;
        while (juce::Time::getMillisecondCounterHiRes() < until) {
          const double due = (juce::Time::getMillisecondCounterHiRes() - clock0) / 1000.0 * rate;
          while (played < due) { buf.clear(); juce::MidiBuffer m; seen.processBlock(buf, m); played += block; }
          juce::MessageManager::getInstance()->runDispatchLoopUntil(10);
        }
      };
      const auto ask = [&](const juce::String& script, int waitMs) {
        auto answer = std::make_shared<std::optional<juce::String>>();
        face->evaluate(script, [answer](juce::WebBrowserComponent::EvaluationResult r) {
          if (const juce::var* v = r.getResult()) *answer = v->toString();
          else *answer = "error: " + (r.getError() ? r.getError()->message : juce::String("?"));
        });
        for (int waited = 0; !*answer && waited < waitMs; waited += 20) run(20);
        return answer->value_or("no answer");
      };
      juce::String ready;
      for (int k = 0; k < 300 && ready != "true"; ++k)
        ready = ask("String(typeof faceLaidOut !== 'undefined' && !!faceLaidOut && !!state.source && state.source.kind === 'host')", 200);
      ask(R"js((() => { const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
          setControl('oscScan', 60); document.getElementById('drawPaint').click(); return 'paint'; })())js", 1000);
      run(500);
      const juce::String before = ask("String(paintView.since)", 1000);
      juce::MidiBuffer chord;
      for (const int n : { 57, 64, 69 }) chord.addEvent(juce::MidiMessage::noteOn(1, n, static_cast<juce::uint8>(100)), 0);
      run(0, &chord);
      run(2500);
      const juce::String after = ask(R"js(JSON.stringify({ since: paintView.since, mode: paintView.mode, why: paintView.why,
          frames: paintView.timing.frames, ms: paintView.timing.frames ? +(paintView.timing.ms / paintView.timing.frames).toFixed(3) : 0,
          worst: +paintView.timing.worst.toFixed(3), fps: Math.round(state.fps) }))js", 2000);
      std::printf("  (the face in WebKitGTK, painting: %s)\n", after.toRawUTF8());
      check("the face in the plugin's web view paints from the strokes the plugin serves, Paint pressed on it",
            seen.painting() && after.contains("\"since\":") && !after.contains("\"since\":0,") && !after.contains("\"mode\":\"none\""),
            after.toStdString());
      check("null: before the chord it had read none", before == "0", before.toStdString());
      owned->setVisible(false);
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      owned.reset();
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
    }
  }

  std::printf("\n--- the Envelope card's dot, on the plugin's face ---\n");
  {
    /* Until 12 Nov the plugin sent its page none of what the Envelope card's
       dot reads - the envelope's level, gate, stage and velocity - so the
       dot sat at rest whatever was played (the README's entry on the dot,
       11 Nov). They are served now after the oscillators in lfos.bin. Read
       here as a player would see them: the face open, a note from the host
       held for a second and a half and let go, the audio stepped from this
       loop at about its own pace, and every frame the page draws the card's
       dot recorded by the page itself. The stages it passes through, from
       its first attack, must be attack, decay, the hold and the release in
       that order and only forwards, along the card and never back. The null
       is the same note with the page's source told it is never gated, which
       is the page as it was: the same reading must find no attack at all. */
    ScopeProcessor dotted;
    dotted.prepareToPlay(rate, block);
    std::unique_ptr<juce::AudioProcessorEditor> owned(dotted.createEditor());
    auto* face = dynamic_cast<ScopeEditor*>(owned.get());
    if (face == nullptr || !face->hasFace()) {
      check("a web view to open the face in (run under xvfb-run -a, with WebKitGTK)", false, "no web view");
    } else {
      owned->addToDesktop(juce::ComponentPeer::windowHasTitleBar);
      owned->setVisible(true);
      juce::AudioBuffer<float> buf(2, block);
      // The audio, a block at a time, kept level with the clock while the message loop runs.
      const auto clock0 = juce::Time::getMillisecondCounterHiRes();
      double played = 0;
      const auto run = [&](int ms, juce::MidiBuffer* first = nullptr) {
        // A note given is played in the next block whatever the wait: run(0) does no more than that.
        if (first != nullptr) { buf.clear(); dotted.processBlock(buf, *first); played += block; }
        const double until = juce::Time::getMillisecondCounterHiRes() + ms;
        while (juce::Time::getMillisecondCounterHiRes() < until) {
          const double due = (juce::Time::getMillisecondCounterHiRes() - clock0) / 1000.0 * rate;
          while (played < due) {
            buf.clear();
            juce::MidiBuffer m;
            dotted.processBlock(buf, m);
            played += block;
          }
          juce::MessageManager::getInstance()->runDispatchLoopUntil(10);
        }
      };
      const auto ask = [&](const juce::String& script, int waitMs) {
        auto answer = std::make_shared<std::optional<juce::String>>();
        face->evaluate(script, [answer](juce::WebBrowserComponent::EvaluationResult r) {
          if (const juce::var* v = r.getResult()) *answer = v->toString();
          else *answer = "error: " + (r.getError() ? r.getError()->message : juce::String("?"));
        });
        for (int waited = 0; !*answer && waited < waitMs; waited += 20) run(20);
        return answer->value_or("no answer");
      };
      juce::String ready;
      for (int k = 0; k < 300 && ready != "true"; ++k)
        ready = ask("String(typeof faceLaidOut !== 'undefined' && !!faceLaidOut && !!state.source && state.source.kind === 'host'"
                    " && !!el.modStrip.querySelector('[data-source=\"env.note\"] canvas'))", 200);
      // Slow enough to be seen at the frames a virtual display draws: 500 ms up, 600 down to a half, 800 away.
      ask(R"js((() => {
          const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
          for (const [id, v] of [['envAttack', 500], ['envDecay', 600], ['envSustain', 50], ['envRelease', 800]]) setControl(id, v);
          return 'set'; })())js", 1000);
      run(600);
      const auto note = [&](bool on) {
        juce::MidiBuffer m;
        m.addEvent(on ? juce::MidiMessage::noteOn(1, 60, static_cast<juce::uint8>(100)) : juce::MidiMessage::noteOff(1, 60), 0);
        run(0, &m);
      };
      // Each frame the page draws, the card's dot: its stage and how far along the card it is.
      const juce::String record = R"js((() => {
          window.__dot = []; window.__dotOn = true;
          const canvas = el.modStrip.querySelector('[data-source="env.note"] canvas');
          const tick = () => { if (!window.__dotOn) return; const d = canvas._drawn;
            if (d) window.__dot.push([d.stage, +d.dot[0].toFixed(2)]); requestAnimationFrame(tick); };
          requestAnimationFrame(tick); return 'recording'; })())js";
      // From the first attack: the stages in the order met, and the first step back along the card.
      const juce::String read = R"js((() => {
          window.__dotOn = false;
          const t = window.__dot, start = t.findIndex((f) => f[0] === 'attack');
          if (start < 0) return 'never an attack, ' + t.length + ' frames';
          const order = ['attack', 'decay', 'sustain', 'release', 'idle'], seq = [];
          let back = '';
          for (let i = start; i < t.length; i++) {
            if (seq[seq.length - 1] !== t[i][0]) seq.push(t[i][0]);
            if (i > start && !back && order.indexOf(t[i][0]) < order.indexOf(t[i - 1][0])) back = ' back from ' + t[i - 1][0] + ' to ' + t[i][0];
            if (i > start && !back && t[i][1] < t[i - 1][1] - 0.5) back = ' back along the card in ' + t[i][0];
          }
          return seq.join(' ') + back + ', ' + (t.length - start) + ' frames';
        })())js";
      const auto overNote = [&]() {
        ask(record, 1000);
        note(true); run(800);
        // Half-way through the hold, what the page's source has been given: said with the reading, so a failure says why.
        const auto mid = ask("JSON.stringify({ kind: state.source.kind, gated: state.source.gated, level: state.source.envelope,"
                             " stage: state.source.envelopeStage, value: MOD_SOURCES.get('env.note').value(),"
                             " fetches: state.source.timing && state.source.timing.fetches })", 1000);
        run(800);
        note(false); run(1400);
        return ask(read, 1000).toStdString() + "; mid-note " + mid.toStdString();
      };
      const std::string seen = overNote();
      check("over a held note the plugin's Envelope card's dot goes through attack, decay, the hold and the release, only forwards",
            seen.rfind("attack decay sustain release", 0) == 0 && seen.find("back") == std::string::npos, seen);
      ask("window.__gated = Object.getOwnPropertyDescriptor(state.source, 'gated');"
          " Object.defineProperty(state.source, 'gated', { get: () => false, configurable: true }); 'ungated'", 1000);
      run(300);
      const std::string unread = overNote();
      ask("Object.defineProperty(state.source, 'gated', window.__gated); 'gated'", 1000);
      check("null: the same note, the page told nothing is gated as it was before, and the same reading finds no attack",
            unread.rfind("never an attack", 0) == 0, unread);
      owned->setVisible(false);
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      owned.reset();
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
    }
  }

  std::printf("\n--- the rack turned up on the plugin's face is heard ---\n");
  {
    /* The owner turned each rack module to its highest on the face (22 Nov)
       and heard nothing change. The host's automation of the delay's,
       phaser's and reverb's mixes is held above; nothing held the face's own
       way in: a knob moved in the plugin's web view, its value carried by
       the page to the native side, and the core playing it. Here each module
       is turned up on the face as a hand turns it (setControl's input event,
       the EQ by its switch), a bright tone held from the host, and what the
       plugin plays is compared with the module off: each channel's power in
       sixth-of-an-octave bands, which a delay, chorus, phaser, reverb, EQ or
       turn all move and the moment's phase does not. The null
       is the same reading taken twice with nothing moved. */
    ScopeProcessor racked;
    racked.prepareToPlay(rate, block);
    std::unique_ptr<juce::AudioProcessorEditor> owned(racked.createEditor());
    auto* face = dynamic_cast<ScopeEditor*>(owned.get());
    if (face == nullptr || !face->hasFace()) {
      check("a web view to open the face in (run under xvfb-run -a, with WebKitGTK)", false, "no web view");
    } else {
      owned->addToDesktop(juce::ComponentPeer::windowHasTitleBar);
      owned->setVisible(true);
      juce::AudioBuffer<float> buf(2, block);
      const auto clock0 = juce::Time::getMillisecondCounterHiRes();
      double played = 0;
      const auto run = [&](int ms, juce::MidiBuffer* first = nullptr) {
        if (first != nullptr) { buf.clear(); racked.processBlock(buf, *first); played += block; }
        const double until = juce::Time::getMillisecondCounterHiRes() + ms;
        while (juce::Time::getMillisecondCounterHiRes() < until) {
          const double due = (juce::Time::getMillisecondCounterHiRes() - clock0) / 1000.0 * rate;
          while (played < due) { buf.clear(); juce::MidiBuffer m; racked.processBlock(buf, m); played += block; }
          juce::MessageManager::getInstance()->runDispatchLoopUntil(10);
        }
      };
      const auto ask = [&](const juce::String& script, int waitMs) {
        auto answer = std::make_shared<std::optional<juce::String>>();
        face->evaluate(script, [answer](juce::WebBrowserComponent::EvaluationResult r) {
          if (const juce::var* v = r.getResult()) *answer = v->toString();
          else *answer = "error: " + (r.getError() ? r.getError()->message : juce::String("?"));
        });
        for (int waited = 0; !*answer && waited < waitMs; waited += 20) run(20);
        return answer->value_or("no answer");
      };
      juce::String ready;
      for (int k = 0; k < 300 && ready != "true"; ++k)
        ready = ask("String(typeof faceLaidOut !== 'undefined' && !!faceLaidOut && !!state.source && state.source.kind === 'host')", 200);
      ask(R"js((() => { const d = document.getElementById('helpDialog'); if (d && d.open) d.close();
          setControl('shape', 'ramp'); setControl('pictureAmount', 0); return 'ramp'; })())js", 1000);
      run(400);
      // The picture's loop moves a held tone on its own (the Picture amount, 60 in a setup that does not say), so it is still here.
      const juce::String opened = ask("JSON.stringify({ picture: snapshot().pictureAmount, scan: snapshot().oscScan, shape: snapshot().shape })", 1000);
      const int note = 48;
      juce::MidiBuffer on;
      on.addEvent(juce::MidiMessage::noteOn(1, note, static_cast<juce::uint8>(100)), 0);
      run(0, &on);
      run(1000);
      // Half a second of what the plugin plays, as the magnitudes of the tone's partials on each channel (Hann-windowed).
      const auto partials = [&]() {
        std::vector<float> l, r;
        const int blocks = static_cast<int>(0.5 * rate / block);
        for (int k = 0; k < blocks; ++k) {
          buf.clear(); juce::MidiBuffer none; racked.processBlock(buf, none); played += block;
          for (int i = 0; i < block; ++i) { l.push_back(buf.getSample(0, i)); r.push_back(buf.getSample(1, i)); }
        }
        /* Each channel's power in 48 bands, a sixth of an octave each from 60 Hz, summed over a 2 Hz grid of
           Hann-windowed DFT points: a profile that neither the moment's phase nor the note's exact tuning moves.
           A partial read at the note's nominal frequency alone (the first version) moved -29 dB between two
           readings of the same tone, the tone not landing on that frequency exactly. */
        std::vector<double> mags;
        const double tau = 2 * 3.141592653589793;
        for (const auto* x : { &l, &r }) {
          const std::size_t n = x->size();
          std::vector<double> win(n);
          for (std::size_t i = 0; i < n; ++i) win[i] = (*x)[i] * (0.5 - 0.5 * std::cos(tau * i / (n - 1)));
          for (int band = 0; band < 48; ++band) {
            const double lo = 60 * std::pow(2.0, band / 6.0), hi = 60 * std::pow(2.0, (band + 1) / 6.0);
            double power = 0;
            for (double f = lo; f < hi; f += 2) {
              const double c = std::cos(tau * f / rate), sn = std::sin(tau * f / rate);
              double pr = 1, pi = 0, re = 0, im = 0;
              for (std::size_t i = 0; i < n; ++i) {
                re += win[i] * pr; im -= win[i] * pi;
                const double t = pr * c - pi * sn; pi = pr * sn + pi * c; pr = t;
              }
              power += re * re + im * im;
            }
            mags.push_back(std::sqrt(power) / n);
          }
        }
        return mags;
      };
      const auto change = [](const std::vector<double>& a, const std::vector<double>& b) {
        double d = 0, p = 0;
        for (std::size_t i = 0; i < a.size(); ++i) { d += (a[i] - b[i]) * (a[i] - b[i]); p += b[i] * b[i]; }
        return p > 0 ? 10 * std::log10(d / p + 1e-30) : 0.0;
      };
      const auto dry = partials();
      run(300);
      const auto again = partials();
      double level = 0; for (const double m : dry) level = std::max(level, m);
      const double still = change(again, dry);
      check("the face open, the plugin plays the tone held from the host", ready == "true" && level > 0.01,
            ready.toStdString() + "; loudest partial " + num(level));
      check("null: the same reading taken twice with nothing moved hardly changes", still < -40, num(still) + " dB; " + opened.toStdString());
      struct Module { const char* name; const char* up; const char* down; const char* slider; float value; };
      const std::vector<Module> modules {
        { "delay", "setControl(fxControl('delay', 'mix'), 100)", "setControl(fxControl('delay', 'mix'), 0)", "dl1-mix", 100 },
        { "chorus", "setControl(fxControl('chorus', 'mix'), 100)", "setControl(fxControl('chorus', 'mix'), 0)", "ch1-mix", 100 },
        { "phaser", "setControl(fxControl('phaser', 'mix'), 100)", "setControl(fxControl('phaser', 'mix'), 0)", "ph1-mix", 100 },
        { "reverb", "setControl(fxControl('reverb', 'mix'), 100)", "setControl(fxControl('reverb', 'mix'), 0)", "rv1-mix", 100 },
        { "EQ", "setEqOn(true); setControl(fxControl('eq', 'low'), 120); setControl(fxControl('eq', 'mid'), -120); setControl(fxControl('eq', 'high'), 120)", "setEqOn(false)", "eq1-low", 120 },
        // Spin's Mix since the Plane's types (1 Dec): a fresh setup's type, with no Twist of its own.
        { "plane", "setControl(fxControl('plane', 'spinMix'), 100)", "setControl(fxControl('plane', 'spinMix'), 0)", "pl1-spinMix", 100 },
      };
      for (const auto& m : modules) {
        ask(juce::String("(() => { ") + m.up + "; return 'up'; })()", 1000);
        run(900);
        const auto wet = partials();
        const double at = racked.slider(m.slider), moved = change(wet, dry);
        ask(juce::String("(() => { ") + m.down + "; return 'down'; })()", 1000);
        run(700);
        check(std::string("the ") + m.name + " turned up on the plugin's face reaches the processor and changes what it plays",
              at == m.value && moved > -25, std::string(m.slider) + " " + num(at) + "; change against off " + num(moved) + " dB");
      }
      /* The rack moved on the plugin's face (the free rack's R3, 2 Dec): Space's handle given the arrow keys
         in WebKitGTK until it stands under the Reverb, at the bottom. The page's rack box, the hand the
         processor's state keeps and what it plays all follow. The fixture has to be one the order can
         change: a delay and a reverb are both linear and still, so they commute, and swapping them moved
         a held tone's bands by -67 dB, as much as nothing (the first version of this check). Space turned
         and widened, before a reverb whose two channels' tails differ (Spread) and after it, is -10 dB in
         the core. The null is the reading taken twice in one order, above, and the order put back. The face
         names what stands by instance since R4 (3 Dec), since two delays are no longer one name. */
      ask("(() => { setControl(fxControl('space', 'width'), 150); setControl(fxControl('space', 'turn'), 30); "
          "setControl(fxControl('reverb', 'mix'), 60); setControl(fxControl('reverb', 'spread'), 100); return 'up'; })()", 1000);
      run(900);
      const auto inOrder = partials();
      const juce::String moved = ask(R"js((() => {
          setBenchTab('space');
          const h = document.querySelector('.fx-handle[data-fx-move="space"]');
          h.focus();
          for (let i = 0; i < 7; i++) h.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
          return JSON.stringify({ rack: el.rack.value, shown: rackStanding().join(','), focus: document.activeElement === h });
        })())js", 1000);
      run(900);
      const auto reordered = partials();
      std::string kept = "none";
      {
        const auto decoded = scope::decodeSetup(racked.pageState().code);
        const scope::Json* hands = decoded.kind == scope::DecodedSetup::Kind::Read ? decoded.setup.get("pluginHands") : nullptr;
        if (hands) for (const auto& h : hands->a)
          if (h.a.size() == 3 && h.a[1].s == u"rack") kept = scope::utf16To8(h.a[2].s);
      }
      check("a module moved by its handle in WebKit: Space goes past the Reverb to the bottom, the box and the hand the state keep say so",
            moved.contains("\"rack\":\"pl1 eq1 ph1 ch1 dl1 rv1 sp1\"") && moved.contains("\"shown\":\"pl1,eq1,ph1,ch1,dl1,rv1,sp1\"")
            && moved.contains("\"focus\":true") && kept == "pl1 eq1 ph1 ch1 dl1 rv1 sp1", moved.toStdString() + "; kept " + kept);
      const double reorderedBy = change(reordered, inOrder);
      check("and the processor plays the new order: Space after the reverb is another sound", reorderedBy > -30,
            num(reorderedBy) + " dB against today's order");
      ask("(() => { setRack(rackEntriesOf(RACK_DEFAULT)); return 'back'; })()", 1000);
      run(900);
      const double backBy = change(partials(), inOrder);
      check("null: the order put back plays as it did", backBy < -40, num(backBy) + " dB");
      ask("(() => { setControl(fxControl('space', 'width'), 100); setControl(fxControl('space', 'turn'), 0); "
          "setControl(fxControl('reverb', 'mix'), 0); setControl(fxControl('reverb', 'spread'), 0); return 'down'; })()", 1000);
      run(500);
      /* The face in the plugin (22 Nov): Settings shows nothing the host owns - the audio device, the MIDI ports
         and their note, the on-screen keys - and keeps the Chord window; and Browse is in the header at the
         plugin's own size, which is compact, and opens the browser. Read in WebKitGTK, where the site's checks
         (windowtest.py) cannot reach. The null is the same page with its plugin mark taken off, which must show
         the host's sections. */
      const juce::String settings = ask(R"js((() => {
          closeOverlay();
          el.menuButton.click();
          const size = (id) => { const r = document.getElementById(id).getBoundingClientRect(); return r.width * r.height; };
          const shown = () => HOST_OWNS.filter((id) => size(id) > 0);
          const plugin = shown(), chord = size('midiSplitWindowRow') > 0, owns = HOST_OWNS.join(' ');
          delete document.documentElement.dataset.plugin;
          const unmarked = shown();
          document.documentElement.dataset.plugin = '';
          el.menuButton.click();
          const b = el.presetBrowse.getBoundingClientRect();
          el.presetBrowse.click();
          const opened = el.presetDialog.open;
          if (opened) el.presetDialog.close();
          return JSON.stringify({ inPlugin: IN_PLUGIN, plugin, chord, owns, unmarked, browse: Math.round(b.width),
                                  compact: document.body.dataset.compact !== undefined, opened });
        })())js", 3000);
      check("the plugin's Settings shows none of what the host owns, and keeps the Chord window",
            settings.contains("\"inPlugin\":true") && settings.contains("\"plugin\":[]") && settings.contains("\"chord\":true")
            && settings.contains("audioGroup") && settings.contains("midiInRow") && settings.contains("midiOutRow"), settings.toStdString());
      check("null: the same page without its plugin mark shows the host's sections",
            !settings.contains("\"unmarked\":[]"), settings.toStdString());
      check("Browse is in the plugin's header, and opens the browser", settings.contains("\"opened\":true")
            && !settings.contains("\"browse\":0,"), settings.toStdString());
      owned->setVisible(false);
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
      owned.reset();
      juce::MessageManager::getInstance()->runDispatchLoopUntil(300);
    }
  }

  std::printf("\n%s\n", failures ? "FAILED" : "the shell plays, serves the page, and hands it the picture");
  return failures ? 1 : 0;
}
