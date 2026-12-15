// What a silence costs after a sound through the complex plane's engine (10
// Dec, the review's A1), built without flush-to-zero, as the site's
// WebAssembly is: the Hilbert pair's sections held only their last answers
// off the subnormals, and a silence after any sound left most of their
// states decaying into subnormals and staying there.
//
//   subnormal_cpp hilbert   the Hilbert pair alone: a second of a tone, ten of silence, and how many of its
//                           48 states are subnormal after
//   subnormal_cpp cost      the instrument in Mono with Spin at full on the pair, the Delay shifting its repeats
//                           and the Chorus in Drift: ten seconds of silence after a note, timed, against ten
//                           seconds of the same instrument's silence before any note, the fastest of three each
//
// One line each: `hilbert COUNT` or `cost AFTER_MS BEFORE_MS`.
#include <chrono>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "scope/analytic.h"
#include "scope/instrument.h"
#include "scope/presets.h"

namespace {
bool subnormal(double v) { return v != 0 && std::fabs(v) < 2.2250738585072014e-308; }

double timed(scope::Instrument& ins, double seconds) {
  constexpr int kBlock = 128;
  std::vector<float> l(kBlock), r(kBlock);
  const int blocks = static_cast<int>(seconds * 48000 / kBlock);
  const auto t0 = std::chrono::steady_clock::now();
  for (int k = 0; k < blocks; k++) ins.block(l.data(), r.data(), kBlock, nullptr, 0, nullptr, nullptr, 0);
  return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
}
}  // namespace

int main(int argc, char** argv) {
  const std::string what = argc > 1 ? argv[1] : "hilbert";
  if (what == "hilbert") {
    scope::Hilbert h;
    for (int i = 0; i < 48000; i++) h.step(0.5 * std::sin(i * 0.05));
    for (int i = 0; i < 480000; i++) h.step(0);
    int n = 0;
    for (int k = 0; k < scope::Hilbert::kSections; k++) {
      const auto i = static_cast<std::size_t>(k);
      for (double v : { h.px1[i], h.px2[i], h.py1[i], h.py2[i], h.lx1[i], h.lx2[i], h.ly1[i], h.ly2[i] }) n += subnormal(v);
    }
    std::printf("hilbert %d\n", n);
    return 0;
  }
  const auto str = [](const char* s) { return scope::Json::string(std::string_view(s)); };
  double after = HUGE_VAL, before = HUGE_VAL;
  for (int run = 0; run < 3; run++) {
    scope::Instrument ins;
    ins.prepare(48000, 128, scope::baseSetup());
    ins.apply(scope::Instrument::control("midiMode", str("mono")));
    ins.apply(scope::Instrument::control("pl1-type", str("spin")));
    ins.apply(*scope::Instrument::slider("pl1-spinMix", u"100"));
    ins.apply(*scope::Instrument::slider("dl1-mix", u"40"));
    ins.apply(*scope::Instrument::slider("dl1-shift", u"70"));
    ins.apply(*scope::Instrument::slider("dl1-tone", u"40"));
    ins.apply(*scope::Instrument::slider("dl1-lowCut", u"40"));
    ins.apply(scope::Instrument::control("ch1-mode", str("drift")));
    ins.apply(*scope::Instrument::slider("ch1-mix", u"50"));
    before = std::fmin(before, timed(ins, 10));
    constexpr int kBlock = 128;
    std::vector<float> l(kBlock), r(kBlock);
    const std::uint8_t on[3] = { 0x90, 57, 100 }, off[3] = { 0x80, 57, 0 };
    const scope::Instrument::Event down { 0, on, 3 }, up { 0, off, 3 };
    ins.block(l.data(), r.data(), kBlock, &down, 1, nullptr, nullptr, 0);
    timed(ins, 1);
    ins.block(l.data(), r.data(), kBlock, &up, 1, nullptr, nullptr, 0);
    timed(ins, 5);  // the release and the delay's repeats rung out, into silence
    after = std::fmin(after, timed(ins, 10));
  }
  std::printf("cost %.3f %.3f\n", after, before);
  return 0;
}
