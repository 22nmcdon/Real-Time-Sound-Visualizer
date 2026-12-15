// What the plugin's message thread reads of the instrument while its audio
// thread plays, under ThreadSanitizer (10 Dec, the review's A1): the picture
// ring, the grid, the paint ring and map, the fade's text, and whether it
// paints or splits its input into bands. Built with -fsanitize=thread, it
// reports any value both threads touch without an atomic between them - a
// data race, which the C++ memory model leaves undefined however well the
// hardware behaves. Until 10 Dec the picture ring was plain floats and the
// two switches plain bools.
//
//   served_tsan_cpp SECONDS
//
// The audio thread plays a chord in Paint, then in the trace, for SECONDS of
// audio, as fast as it can; the reader copies everything above in a loop
// until it stops. Prints the reader's copies and the audio's blocks, so a run
// that read nothing is told apart; ThreadSanitizer prints its warnings and
// exits non-zero after if there was any.
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <vector>

#include "scope/instrument.h"
#include "scope/presets.h"

int main(int argc, char** argv) {
  const double seconds = argc > 1 ? std::atof(argv[1]) : 2;
  scope::Instrument ins;
  scope::Json setup = scope::baseSetup();
  setup.set("midiMode", scope::Json::string(std::string_view("poly")));
  ins.prepare(48000, 256, setup);
  std::atomic<bool> done { false };
  long reads = 0;
  std::thread reader([&] {
    std::vector<float> grid(scope::Instrument::kGridServed), map(scope::Instrument::kPaintMapServed);
    std::vector<float> stamps(64 * scope::Instrument::kStampFloats);
    std::vector<char> fade(scope::Instrument::kFadeText);
    std::uint64_t since = 0, from = 0;
    while (!done.load()) {
      const auto pic = ins.pictureServed();
      const auto snap = ins.pictureSnapshot();
      float l[64], r[64];
      ins.latest(l, r, 64);
      ins.gridServed(grid.data());
      ins.paintMapServed(map.data());
      const std::size_t n = ins.paintServed(since, stamps.data(), 64, from);
      since = from + n;
      ins.fadeServed(fade.data(), fade.size());
      reads += static_cast<long>(pic.size() > 0) + static_cast<long>(snap.size() > 0) + ins.painting() + ins.bands() + ins.lanes();
    }
  });
  std::vector<float> left(256), right(256);
  const std::uint8_t chord[3][3] = { { 0x90, 57, 100 }, { 0x90, 64, 100 }, { 0x90, 69, 100 } };
  std::vector<scope::Instrument::Event> ev;
  for (const auto& m : chord) ev.push_back({ 0, m, 3 });
  const int blocks = static_cast<int>(seconds * 48000 / 256);
  for (int k = 0; k < blocks; k++) {
    // Paint for the first half and the trace for the second, so both switches move while the reader reads.
    if (k == 0) ins.apply(scope::Instrument::click("drawPaint"));
    if (k == blocks / 2) ins.apply(scope::Instrument::click("drawTrace"));
    ins.block(left.data(), right.data(), 256, ev.data(), ev.size(), nullptr, nullptr, 0);
    ev.clear();
  }
  done.store(true);
  reader.join();
  std::printf("%ld %d\n", reads > 0 ? 1L : 0L, blocks);
  return 0;
}
