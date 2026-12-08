// The Rotary (scope/rotary.h) run alone on a file, as the study's prototype
// was (web/docs/listening/rotary/rotary_cli.cpp), so core/tests/pieces/rotary.py
// can hold the core to the prototype sample for sample and to the study's
// measures, each with its null.
//
//   rotary_cpp IN OUT [key=value ...] [@SECONDS:key=value ...]
//   rotary_cpp --probe xover OUT [key=value ...]   the crossover's two branches' impulse responses
//   rotary_cpp --bench SECONDS [key=value ...]     the cost: nanoseconds a sample on noise
//
// IN and OUT are interleaved little-endian float32 pairs at `rate` (48000 unless
// given). A setting is a RotarySettings field (mix, speed, width, brake, and
// speedPush, mixPush for a routing's push) or a RotaryModel field by name; one
// after @t is set at that moment, which is how a run switches speed. The model's
// are for the measures' known-wrong cases; the instrument plays kRotaryModel.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <map>
#include <random>
#include <string>
#include <vector>

#include "scope/rotary.h"

using scope::RotaryModel;
using scope::RotarySettings;

struct Run { RotarySettings s; RotaryModel m; double speedPush = 0, mixPush = 0; };

static bool setField(Run& r, const std::string& k, double v) {
  RotarySettings& s = r.s;
  RotaryModel& m = r.m;
  std::map<std::string, double*> d = {
    { "mix", &s.mix }, { "speed", &s.speed }, { "width", &s.width }, { "speedPush", &r.speedPush }, { "mixPush", &r.mixPush },
    { "hornSlow", &m.hornSlow }, { "hornFast", &m.hornFast }, { "drumSlow", &m.drumSlow }, { "drumFast", &m.drumFast },
    { "hornRise", &m.hornRise }, { "hornFall", &m.hornFall }, { "drumRise", &m.drumRise }, { "drumFall", &m.drumFall },
    { "hornR", &m.hornR }, { "micD", &m.micD }, { "xover", &m.xover }, { "split", &m.split }, { "drumMs", &m.drumMs },
    { "hornFloor", &m.hornFloor }, { "drumFloor", &m.drumFloor }, { "reflect", &m.reflect }, { "drumReflect", &m.drumReflect },
    { "back", &m.back }, { "side", &m.side },
  };
  std::map<std::string, bool*> b = {
    { "brake", &s.brake }, { "doppler", &m.doppler }, { "level", &m.level }, { "drum", &m.drum }, { "horn", &m.horn },
    { "reflections", &m.reflections }, { "pointInward", &m.pointInward }, { "noSplit", &m.noSplit },
  };
  if (d.count(k)) { *d[k] = v; return true; }
  if (b.count(k)) { *b[k] = v != 0; return true; }
  return false;
}

struct Change { double t; std::string k; double v; };

static void parse(int from, int argc, char** argv, Run& r, double& rate, std::vector<Change>& later) {
  for (int i = from; i < argc; i++) {
    std::string a = argv[i];
    double t = -1;
    if (a[0] == '@') { const auto c = a.find(':'); t = std::atof(a.substr(1, c - 1).c_str()); a = a.substr(c + 1); }
    const auto e = a.find('=');
    if (e == std::string::npos) { std::fprintf(stderr, "not a setting: %s\n", argv[i]); std::exit(2); }
    const std::string k = a.substr(0, e);
    const double v = std::atof(a.substr(e + 1).c_str());
    if (k == "rate") { rate = v; continue; }
    if (t >= 0) { later.push_back({ t, k, v }); continue; }
    if (!setField(r, k, v)) { std::fprintf(stderr, "no such setting: %s\n", k.c_str()); std::exit(2); }
  }
}

int main(int argc, char** argv) {
  // A run with nothing said is the speaker all wet, as the prototype's default was.
  Run r; r.s.mix = 1;
  double rate = 48000;
  std::vector<Change> later;
  if (argc >= 4 && std::strcmp(argv[1], "--probe") == 0) {
    parse(4, argc, argv, r, rate, later);
    scope::RotaryCabinets p; p.make(rate, r.m);
    auto& c = p.cab[0];
    const int n = 1 << 15;
    std::vector<float> out(2 * n);
    for (int i = 0; i < n; i++) {
      const double x = i == 0 ? 1 : 0;
      out[2 * i] = static_cast<float>(c.lpB.step(c.lpA.step(x)));
      out[2 * i + 1] = static_cast<float>(-c.hpB.step(c.hpA.step(x)));
    }
    FILE* f = std::fopen(argv[3], "wb"); std::fwrite(out.data(), 4, out.size(), f); std::fclose(f);
    return 0;
  }
  if (argc >= 3 && std::strcmp(argv[1], "--bench") == 0) {
    parse(3, argc, argv, r, rate, later);
    const int rounds = std::max(1, std::atoi(argv[2]));
    scope::RotaryState st; const scope::RotaryConst k0 = scope::rotaryConst(rate, r.m);
    scope::RotaryCabinets p; p.make(rate, r.m);
    std::mt19937 g(7); std::normal_distribution<double> nd(0, 0.1);
    const int n = static_cast<int>(rate);
    std::vector<double> x(2 * static_cast<std::size_t>(n));
    for (auto& v : x) v = nd(g);
    double sink = 0, ns = 1e30;
    for (int k = -1; k < rounds; k++) {
      timespec a {}, b {};
      clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &a);
      for (int i = 0; i < n; i++) {
        double L = x[2 * static_cast<std::size_t>(i)], R = x[2 * static_cast<std::size_t>(i) + 1];
        scope::rotaryTick(r.s, st, k0, r.speedPush, r.mixPush, r.m);
        scope::rotaryStep(st, k0, p, L, R, r.m);
        sink += L + R;
      }
      clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &b);
      // The first round warms; the least of the rest, in the process's own time, is the speaker's cost.
      if (k >= 0) ns = std::min(ns, ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / n);
    }
    std::printf("%.3f ns/sample %.5f core %g\n", ns, ns * rate * 1e-9, sink * 1e-30);
    return 0;
  }
  if (argc < 3) { std::fprintf(stderr, "rotary_cpp IN OUT [key=value ...] [@t:key=value ...]\n"); return 2; }
  parse(3, argc, argv, r, rate, later);
  FILE* f = std::fopen(argv[1], "rb");
  if (!f) { std::perror(argv[1]); return 1; }
  std::vector<float> x;
  float buf[4096];
  std::size_t got;
  while ((got = std::fread(buf, 4, 4096, f)) > 0) x.insert(x.end(), buf, buf + got);
  std::fclose(f);
  scope::RotaryState st; const scope::RotaryConst k0 = scope::rotaryConst(rate, r.m);
  scope::RotaryCabinets p; p.make(rate, r.m);
  std::sort(later.begin(), later.end(), [](const Change& a, const Change& b) { return a.t < b.t; });
  std::size_t next = 0;
  const std::size_t n = x.size() / 2;
  for (std::size_t i = 0; i < n; i++) {
    while (next < later.size() && later[next].t * rate <= static_cast<double>(i)) { setField(r, later[next].k, later[next].v); next++; }
    double L = x[2 * i], R = x[2 * i + 1];
    scope::rotaryTick(r.s, st, k0, r.speedPush, r.mixPush, r.m);
    if (st.live) scope::rotaryStep(st, k0, p, L, R, r.m);
    x[2 * i] = static_cast<float>(L); x[2 * i + 1] = static_cast<float>(R);
  }
  f = std::fopen(argv[2], "wb"); std::fwrite(x.data(), 4, x.size(), f); std::fclose(f);
  return 0;
}
