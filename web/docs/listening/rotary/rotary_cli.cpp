// The prototype run offline: a pair of float32 samples in, the speaker's pair out.
//
//   rotary_cli IN OUT [key=value ...] [@SECONDS:key=value ...]
//   rotary_cli --probe xover OUT                 the crossover's two branches' impulse responses
//   rotary_cli --bench SECONDS [key=value ...]   the cost: nanoseconds a sample on noise
//
// IN and OUT are interleaved little-endian float32 at `rate` (48000 unless given). A
// setting is any of Settings' fields by name; one after @t is set at that moment of
// the run, which is how the study switches speed. The run is the same to the bit
// every time: there is no clock but the samples.

#include <chrono>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <random>
#include <string>
#include <vector>

#include "rotary.h"

using rotary::Settings;

static bool setField(Settings& s, const std::string& k, double v) {
  std::map<std::string, double*> d = {
    { "mix", &s.mix }, { "speed", &s.speed }, { "speedPush", &s.speedPush }, { "width", &s.width }, { "drive", &s.drive }, { "driveTop", &s.driveTop }, { "driveCurve", &s.driveCurve },
    { "hornSlow", &s.hornSlow }, { "hornFast", &s.hornFast }, { "drumSlow", &s.drumSlow }, { "drumFast", &s.drumFast },
    { "hornRise", &s.hornRise }, { "hornFall", &s.hornFall }, { "drumRise", &s.drumRise }, { "drumFall", &s.drumFall },
    { "hornR", &s.hornR }, { "micD", &s.micD }, { "xover", &s.xover }, { "split", &s.split }, { "drumMs", &s.drumMs },
    { "hornFloor", &s.hornFloor }, { "drumFloor", &s.drumFloor }, { "reflect", &s.reflect }, { "drumReflect", &s.drumReflect },
    { "back", &s.back }, { "side", &s.side },
  };
  std::map<std::string, bool*> b = {
    { "brake", &s.brake }, { "horn", &s.horn }, { "mono", &s.mono }, { "amp", &s.amp }, { "spaced", &s.spaced }, { "doppler", &s.doppler }, { "level", &s.level }, { "drum", &s.drum },
    { "reflections", &s.reflections }, { "pointInward", &s.pointInward }, { "noSplit", &s.noSplit },
  };
  if (d.count(k)) { *d[k] = v; return true; }
  if (b.count(k)) { *b[k] = v != 0; return true; }
  return false;
}

struct Change { double t; std::string k; double v; };

static void parse(int from, int argc, char** argv, Settings& s, double& rate, std::vector<Change>& later) {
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
    if (!setField(s, k, v)) { std::fprintf(stderr, "no such setting: %s\n", k.c_str()); std::exit(2); }
  }
}

int main(int argc, char** argv) {
  if (argc >= 3 && std::strcmp(argv[1], "--probe") == 0) {
    // The crossover alone, rotors aside: the impulse into the mono sum, the drum's
    // branch on the left and the horn's on the right, as the step makes them.
    Settings s; double rate = 48000; std::vector<Change> later;
    parse(4, argc, argv, s, rate, later);
    rotary::Rotary r; r.make(rate, s);
    const int n = 1 << 15;
    std::vector<float> out(2 * n);
    for (int i = 0; i < n; i++) {
      const double m = i == 0 ? 1 : 0;
      auto& c = r.cab[0];
      const double lo = c.lpB.step(c.lpA.step(m));
      const double hi = -c.hpB.step(c.hpA.step(m));
      out[2 * i] = static_cast<float>(lo); out[2 * i + 1] = static_cast<float>(hi);
    }
    FILE* f = std::fopen(argv[3], "wb"); std::fwrite(out.data(), 4, out.size(), f); std::fclose(f);
    return 0;
  }
  if (argc >= 3 && std::strcmp(argv[1], "--bench") == 0) {
    Settings s; double rate = 48000; std::vector<Change> later;
    parse(3, argc, argv, s, rate, later);
    const double seconds = std::atof(argv[2]);
    rotary::Rotary r; r.make(rate, s);
    std::mt19937 g(7); std::normal_distribution<double> nd(0, 0.1);
    const int n = static_cast<int>(rate);
    std::vector<double> x(2 * n);
    for (auto& v : x) v = nd(g);
    double sink = 0;
    const int rounds = static_cast<int>(seconds);
    // One second of warming first, then the timed rounds.
    for (int i = 0; i < n; i++) { double L = x[2 * i], R = x[2 * i + 1]; r.step(s, L, R); sink += L; }
    // The process's own CPU time, which a virtual machine's stolen time is not
    // charged to, and the least of the rounds: the speaker's cost, not its neighbours'.
    double ns = 1e30;
    for (int k = 0; k < rounds; k++) {
      timespec a{}, b{};
      clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &a);
      for (int i = 0; i < n; i++) { double L = x[2 * i], R = x[2 * i + 1]; r.step(s, L, R); sink += L + R; }
      clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &b);
      ns = std::min(ns, ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / n);
    }
    std::printf("%.3f ns/sample %.5f core %g\n", ns, ns * rate * 1e-9, sink * 1e-30);
    return 0;
  }
  if (argc < 3) { std::fprintf(stderr, "rotary_cli IN OUT [key=value ...] [@t:key=value ...]\n"); return 2; }
  Settings s; double rate = 48000; std::vector<Change> later;
  parse(3, argc, argv, s, rate, later);
  FILE* f = std::fopen(argv[1], "rb");
  if (!f) { std::perror(argv[1]); return 1; }
  std::vector<float> x;
  float buf[4096];
  size_t got;
  while ((got = std::fread(buf, 4, 4096, f)) > 0) x.insert(x.end(), buf, buf + got);
  std::fclose(f);
  rotary::Rotary r; r.make(rate, s);
  const size_t n = x.size() / 2;
  size_t next = 0;
  std::sort(later.begin(), later.end(), [](const Change& a, const Change& b) { return a.t < b.t; });
  for (size_t i = 0; i < n; i++) {
    while (next < later.size() && later[next].t * rate <= static_cast<double>(i)) { setField(s, later[next].k, later[next].v); next++; }
    double L = x[2 * i], R = x[2 * i + 1];
    r.step(s, L, R);
    x[2 * i] = static_cast<float>(L); x[2 * i + 1] = static_cast<float>(R);
  }
  f = std::fopen(argv[2], "wb"); std::fwrite(x.data(), 4, x.size(), f); std::fclose(f);
  return 0;
}
