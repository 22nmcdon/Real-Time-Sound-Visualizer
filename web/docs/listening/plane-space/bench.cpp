// What Each note would cost (30 Nov): the Plane's own step against one voice's
// bend, Soft and not, timed on this machine, so the governor's units can be read
// off the model's own number for the Plane (30 at 2x, 60 at 4x, 3.3 at 1x a pass,
// generator.h's govern). Prints, for each stage and factor, nanoseconds a sample
// for the Plane's step and for proto::BendOS at Soft 0 and at Soft 1.
//
//   g++ -std=c++17 -O2 -I core/include -I web/docs/listening/plane-space bench.cpp
#include <chrono>
#include <cstdio>
#include <vector>

#include "proto.h"
#include "scope/plane.h"

using namespace scope;

static double timeIt(auto&& f, int n) {
  const auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < n; i++) f(i);
  return std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count() / n;
}

int main() {
  const int n = 2000000;
  std::vector<double> xs(4096), ys(4096);
  for (int i = 0; i < 4096; i++) { xs[i] = 0.5 * std::sin(i * 0.0287) + 0.2 * std::sin(i * 0.0359); ys[i] = 0.5 * std::cos(i * 0.0287) + 0.2 * std::sin(i * 0.051); }
  struct St { const char* name; int mirror, limit; double radius, twist, snap; };
  const St stages[] = { { "mirror", 3, 0, 0.4, 0, 0 }, { "clip", 0, 1, 0.2, 0, 0 }, { "fold", 0, 2, 0.2, 0, 0 },
                        { "twist", 0, 0, 0.4, 3.14159, 0 }, { "snap", 0, 0, 0.4, 0, 2.0 / 32 } };
  double sink = 0;
  for (int f : { 1, 2, 4 }) {
    for (const auto& st : stages) {
      Plane plane(48000);
      PlaneTone t;
      t.planeOS = f; t.planeMirror = st.mirror; t.planeLimit = st.limit; t.planeRadius = st.radius;
      t.planeTwist = st.twist; t.planeSnap = st.snap > 0 ? 5 : 0;
      plane.setSwitchStep(1, 0);
      plane.setup(t, false, false);
      plane.settleSwitch();
      PlanePushes p;
      plane.tick(t, p, 1.0 / 48000);
      const double tp = timeIt([&](int i) { plane.step(Plane::A, xs[i & 4095], ys[i & 4095]); sink += plane.x; }, n);
      const auto taps = lowpassTaps(f == 4 ? 4 : 2);
      double tb[2];
      for (int s = 0; s < 2; s++) {
        proto::Bend b; b.mirror = st.mirror; b.limit = st.limit; b.radius = st.radius; b.twist = st.twist; b.snap = st.snap; b.soft = s;
        proto::BendOS os; os.setFactor(f);
        tb[s] = timeIt([&](int i) { double x = xs[i & 4095], y = ys[i & 4095]; os.step(b, taps, x, y); sink += x; }, n);
      }
      std::printf("%d %s %.2f %.2f %.2f\n", f, st.name, tp, tb[0], tb[1]);
    }
  }
  std::fprintf(stderr, "%g\n", sink);
}
