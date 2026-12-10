// Whether the arpeggio's first steps allocate (10 Dec, the review's A1): its
// working lists - the held stack it keeps aside, the sequence it walks, the
// sort's copy, the step's notes and what went out - grew on their first use,
// which was a step on the audio thread. block_alloc_cpp counts a steady block
// after twenty seconds, by which time they had all grown, so it could not see
// this; here the counting starts with the first block after the prepare.
//
//   arpalloc_cpp MODE OCTAVES   MODE an arpeggio (up, updown, ...) or off
//
// A chord of six held from the first block, played for three seconds (a
// dozen steps at 120 in quavers), every operator new on this thread counted
// from the first block. One line: the allocations, and the steps the
// arpeggio took, so a run that stepped nothing is told apart. With the
// arpeggio off the same blocks are the null's floor.
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <string>
#include <vector>

#include "scope/instrument.h"
#include "scope/presets.h"

#pragma GCC diagnostic ignored "-Wmismatched-new-delete"

namespace {
std::atomic<long> allocations { 0 };
thread_local bool counting = false;
}

void* operator new(std::size_t size) {
  if (counting) allocations++;
  if (void* p = std::malloc(size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new[](std::size_t size) { return operator new(size); }
void* operator new(std::size_t size, const std::nothrow_t&) noexcept {
  if (counting) allocations++;
  return std::malloc(size ? size : 1);
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }

int main(int argc, char** argv) {
  const std::string mode = argc > 1 ? argv[1] : "up";
  const std::string octaves = argc > 2 ? argv[2] : "1";
  scope::Json setup = scope::baseSetup();
  setup.set("midiMode", scope::Json::string(std::string_view("poly")));
  setup.set("arpOctaves", scope::Json::number(std::atof(octaves.c_str())));
  scope::Instrument ins;
  ins.prepare(48000, 512, setup);
  std::vector<float> l(512), r(512);
  static const std::uint8_t chord[6][3] = { { 0x90, 48, 100 }, { 0x90, 52, 100 }, { 0x90, 55, 100 },
                                            { 0x90, 60, 100 }, { 0x90, 64, 100 }, { 0x90, 67, 100 } };
  static const std::uint8_t lift[6][3] = { { 0x80, 48, 0 }, { 0x80, 52, 0 }, { 0x80, 55, 0 },
                                           { 0x80, 60, 0 }, { 0x80, 64, 0 }, { 0x80, 67, 0 } };
  std::vector<scope::Instrument::Event> ev;
  ev.reserve(16);
  const auto play = [&](const std::uint8_t (*msgs)[3], double seconds) {
    for (int m = 0; m < 6; m++) ev.push_back({ 0, msgs[m], 3 });
    for (int k = 0; k < static_cast<int>(seconds * 48000 / 512); k++) {
      ins.block(l.data(), r.data(), 512, ev.data(), ev.size(), nullptr, nullptr, 0);
      ev.clear();
    }
  };
  /* Everything else the chord makes on its first use - its voices, the
     chord's list, the picture's first frames - made first, uncounted: the
     same chord held with the arpeggio off and let go. Then the arpeggio on,
     as the face's menu sets it, and the chord again, counted from its first
     block: what is left is the arpeggio's own. */
  play(chord, 3);
  play(lift, 1);
  ins.apply(scope::Instrument::control("arpMode", scope::Json::string(std::string_view(mode))));
  counting = true;
  play(chord, 3);
  counting = false;
  std::printf("%ld %g\n", allocations.load(), ins.keyboard().arp().steps);
  return 0;
}
