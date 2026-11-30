// What each candidate costs a voice in Each note (30 Nov): one voice's bend at
// 2x, today's (bend.h's bendPoint in its BendOversampler) against the
// prototype's (proto::typePoint, with its follower, in the same oversampler).
// Run once with no PROTO_TYPE for today's stages, then once a type; prints
// nanoseconds a base-rate sample. study.py builds and runs it, three times
// each, and keeps the quickest.
//
//   g++ -std=c++17 -O2 -I core/include -I web/docs/listening/simple-plane bench.cpp
#include <chrono>
#include <cstdio>
#include <vector>

#include "proto.h"
#include "scope/bend.h"
#include "scope/plane.h"

using namespace scope;

template <class F> static double timeIt(F&& f, int n) {
  const auto t0 = std::chrono::steady_clock::now();
  for (int i = 0; i < n; i++) f(i);
  return std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count() / n;
}

int main() {
  const int n = 1000000;
  std::vector<double> xs(4096), ys(4096);
  for (int i = 0; i < 4096; i++) { xs[i] = 0.3 * std::sin(i * 0.0287) + 0.1 * std::sin(i * 0.0359); ys[i] = 0.3 * std::cos(i * 0.0287) + 0.1 * std::sin(i * 0.051); }
  const auto taps = lowpassTaps(2);
  double sink = 0;
  BendOversampler os; os.reset(2, taps);
  if (!proto::on()) {
    struct St { const char* name; BendSettings b; };
    BendSettings mirror; mirror.mirror = 2;
    BendSettings snap; snap.snap = 1.0 / 16;
    BendSettings foldSoft; foldSoft.limit = 2; foldSoft.radius = 0.2; foldSoft.soft = 1;
    BendSettings twist; twist.twist = 3.14159;
    BendSettings snapSoft = snap; snapSoft.soft = 0.4;
    for (const St& st : { St { "mirrorY", mirror }, St { "snap", snap }, St { "snapSoft40", snapSoft }, St { "foldSoft100", foldSoft }, St { "twist", twist } }) {
      const BendSettings b = st.b;
      const double t = timeIt([&](int i) { os.step(xs[i & 4095], ys[i & 4095], [&b](double& x, double& y) { bendPoint(b, x, y); }); sink += os.outX; }, n);
      std::printf("%s %.2f\n", st.name, t);
    }
  } else {
    proto::Follow fol;
    const double rate = 48000;
    const double t = timeIt([&](int i) {
      const double x = xs[i & 4095], y = ys[i & 4095];
      fol.update(x, y, rate); proto::cur() = &fol;
      os.step(x, y, [](double& px, double& py) { proto::typePoint(px, py); });
      sink += os.outX;
    }, n);
    std::printf("type %.2f\n", t);
  }
  std::fprintf(stderr, "%g\n", sink);
}
