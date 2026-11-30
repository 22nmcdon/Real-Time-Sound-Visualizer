// What each prototype would cost a voice, and what each Hilbert pair leaves of
// the wrong sideband (30 Nov).
//
// Cost: each type's step timed on this machine against the Plane's own step at
// 2x through Mirror, which the governor's model costs at 30 units
// (generator.h's govern), so a type's units are 30 times its time over the
// Plane's - the Plane and Space study's method (its bench.cpp).
//
// Image: a sine at each frequency through Clean Spin at +7 Hz; the power left
// at the frequency less 7 Hz under the power at the frequency plus 7, by a
// single-bin DFT over the last second of three, with a Hann window.
//
//   g++ -std=c++17 -O2 -I core/include -I web/docs/listening/plane-prototypes bench.cpp
//   ./a.out cost | ./a.out image | ./a.out null    (null: the image read off the wanted sideband, which must not be small)
#include <chrono>
#include <cstdio>
#include <cstring>
#include <vector>

#include "proto.h"
#include "scope/plane.h"

using namespace scope;

template <class F> static double timeIt(F&& f, int n) {
  const auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < n; i++) f(i);
  return std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count() / n;
}

static double dftPower(const std::vector<double>& x, double hz, double rate) {
  double re = 0, im = 0;
  const std::size_t n = x.size();
  for (std::size_t i = 0; i < n; i++) {
    const double w = 0.5 - 0.5 * std::cos(proto::kTau * i / (n - 1));
    re += w * x[i] * std::cos(proto::kTau * hz * i / rate);
    im -= w * x[i] * std::sin(proto::kTau * hz * i / rate);
  }
  return re * re + im * im;
}

int main(int argc, char** argv) {
  const double rate = 48000;
  const std::string what = argc > 1 ? argv[1] : "cost";
  if (what == "image" || what == "null") {
    for (int sec : { 4, 6 }) {
      for (double hz : { 12.0, 16.0, 20.0, 25.0, 30.0, 40.0, 60.0, 110.0, 440.0, 1760.0, 7040.0 }) {
        proto::SpinSettings s; s.rateHz = 7; s.hand = 1; s.sections = sec;
        proto::SpinState st;
        std::vector<double> out;
        const int n = static_cast<int>(3 * rate);
        for (int i = 0; i < n; i++) {
          double x = 0.3 * std::sin(proto::kTau * hz * i / rate), y = x;
          proto::spinStep(s, st, 0, rate, x, y);
          if (i >= n - static_cast<int>(rate)) out.push_back(x);
        }
        const double want = dftPower(out, hz + 7, rate), image = dftPower(out, what == "null" ? hz + 7 : hz - 7, rate);
        std::printf("%d %g %.1f\n", sec, hz, 10 * std::log10(image / want + 1e-30));
      }
    }
    return 0;
  }
  const int n = 1000000;
  std::vector<double> xs(4096), ys(4096);
  for (int i = 0; i < 4096; i++) { xs[i] = 0.5 * std::sin(i * 0.0287) + 0.2 * std::sin(i * 0.0359); ys[i] = 0.5 * std::cos(i * 0.0287) + 0.2 * std::sin(i * 0.051); }
  double sink = 0;
  Plane plane(48000);
  PlaneTone t;
  t.planeOS = 2; t.planeMirror = 3;
  plane.setSwitchStep(1, 0);
  plane.setup(t, false, false);
  plane.settleSwitch();
  PlanePushes p;
  plane.tick(t, p, 1.0 / 48000);
  const double yard = timeIt([&](int i) { plane.step(Plane::A, xs[i & 4095], ys[i & 4095]); sink += plane.x; }, n);
  std::printf("plane-2x-mirror %.2f 30.0\n", yard);
  const auto row = [&](const char* name, auto&& f) {
    const double ns = timeIt(f, n);
    std::printf("%s %.2f %.1f\n", name, ns, 30 * ns / yard);
  };
  const auto spin = [&](const char* name, proto::SpinSettings s) {
    proto::SpinState st;
    row(name, [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::spinStep(s, st, 220, rate, x, y); sink += x; });
  };
  proto::SpinSettings s; s.ratio = 0.5; s.hand = 1;
  spin("spin-clean-4", s);
  s.sections = 6; spin("spin-clean-6", s); s.sections = 4;
  s.hand = 0; spin("spin-raw", s); s.hand = 1;
  s.lowKeep = 80; spin("spin-lowkeep", s); s.lowKeep = 0;
  s.feedback = 0.7; s.timeMs = 120; spin("vortex", s);
  const auto orbit = [&](const char* name, proto::OrbitSettings o) {
    proto::OrbitState st;
    row(name, [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::orbitStep(o, st, 220, rate, x, y); sink += x; });
  };
  proto::OrbitSettings o; o.pitch = 3; o.hand = 1;
  orbit("orbit", o);
  o.shape = 1; orbit("axis", o);
  o.shape = 2; o.pitch = 1; orbit("orbit-bank-8", o);
  for (int pet : { 3, 7 }) {
    proto::RosetteSettings r; r.petals = pet;
    proto::RosetteState st;
    char name[32]; std::snprintf(name, sizeof name, "rosette-%d", pet);
    row(name, [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::rosetteStep(r, st, 220, rate, x, y); sink += x; });
  }
  row("power-2", [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::powerStep(2, x, y); sink += x; });
  {
    proto::AfterglowState st;
    row("afterglow", [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::afterglowStep(st, rate, x, y); sink += x; });
  }
  {
    proto::DriftState st;
    row("drift-4", [&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; proto::driftStep(st, rate, x, y); sink += x; });
  }
  std::fprintf(stderr, "%g\n", sink);
}
