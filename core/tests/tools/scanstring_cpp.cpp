// Scan String (scope/scanstring.h, 4 Dec), by its own numbers, for
// core/tests/pieces/scanstring.py. Each command prints one line of numbers.
//
//   openloop FRAMES PACE S0 S1 ...   a sound's own readings (FRAMES: 256 points a frame, float64)
//                                    handed to the string at each String in turn, the same readings at
//                                    every step, so the loop's wander is out of it; for each String after
//                                    the first, how far the tables move from the step before's, dB of
//                                    their power (the richest level, as the voice plays it)
//   openpace FRAMES S P0 P1 ...      the same over Pace at one String
//   seed S PACE                      a string sloshing on one reading, forgotten (as a load forgets it),
//                                    then handed another: its first table against that reading at rest,
//                                    worked out here from the law's springs; and a fresh string's, dB
//   dark S PACE [step]               a string on a reading, then two seconds of dark readings
//                                    (scanTables's darkness): the string's level after them over its level
//                                    before, dB - what a note after the silence starts from. `step` is the prototype's way,
//                                    stepping the string on the dark (on nothing) instead: the null
//   freeze S                         a scanned sound at String S held, another setup loaded over it:
//                                    each layer's seeds before the load, and after the freeze
//   paintsteps STEP                  Paint, a sine chord held, at every STEP of String: voice 0's painted
//                                    table's harmonics, each step's distance from the step before's
//   paintborn S                      Paint at String S: a note played and let go until it retires, then a
//                                    chord whose first voice takes its slot: that voice's first painted
//                                    table against its own first reading at rest, the most they differ
//   cost                             ns a step of one string, its coefficients remade, as the audio
//                                    thread pays it
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <random>
#include <string>
#include <vector>

#include "scope/instrument.h"

namespace {
using namespace scope;

constexpr double kRate = 48000;
constexpr int kBlock = 128;

std::string code(const std::string& json) { return *encodeSetup(*jsonParse(utf8To16(json))); }

struct Player {
  Instrument in;
  std::vector<float> l = std::vector<float>(kBlock), r = std::vector<float>(kBlock);
  Player(const std::string& json, bool paint) {
    in.prepare(kRate, kBlock, *Instrument::setup(code(json))->setup);
    if (paint) in.setPainting(true, {});
  }
  void blocks(double seconds, std::vector<std::vector<std::uint8_t>> midi = {}, const std::function<void()>& frame = nullptr) {
    const int n = static_cast<int>(std::round(seconds * kRate / kBlock));
    for (int b = 0; b < n; b++) {
      std::vector<Instrument::Event> ev;
      if (b == 0) for (auto& m : midi) ev.push_back({ 0, m.data(), m.size() });
      in.block(l.data(), r.data(), kBlock, ev.data(), ev.size(), nullptr, nullptr, 0, nullptr);
      if (frame) frame();
    }
  }
};

std::vector<std::array<double, kScanPoints>> readFrames(const char* path) {
  std::vector<std::array<double, kScanPoints>> frames;
  FILE* fp = std::fopen(path, "rb");
  if (!fp) return frames;
  std::array<double, kScanPoints> f {};
  while (std::fread(f.data(), sizeof(double), kScanPoints, fp) == kScanPoints) frames.push_back(f);
  std::fclose(fp);
  return frames;
}

// The tables a string at S and Pace leaves on the frames, the richest level each, a dark frame holding the last.
std::vector<std::vector<double>> openRun(const std::vector<std::array<double, kScanPoints>>& frames, double S, double pace) {
  ScanString string;
  CycleTables t = scanTableSet();
  std::vector<std::vector<double>> out;
  for (const auto& f : frames) {
    const ScanStringIn in { &string, S, pace, 1.0 / kScanRate, 0 };
    if (scanTables(f, t, in)) out.push_back(t.levels[0]);
    else out.push_back(out.empty() ? std::vector<double>(kScanTable, 0.0) : out.back());
  }
  return out;
}

double stepDb(const std::vector<std::vector<double>>& a, const std::vector<std::vector<double>>& b) {
  double d = 0, p = 0;
  for (std::size_t t = 0; t < a.size() && t < b.size(); t++)
    for (std::size_t j = 0; j < a[t].size(); j++) { d += (a[t][j] - b[t][j]) * (a[t][j] - b[t][j]); p += a[t][j] * a[t][j]; }
  return d > 0 && p > 0 ? 10 * std::log10(d / p) : -300;
}

// A reading made of a few harmonics at the given phases, about the screen's mean.
std::array<double, kScanPoints> reading(const std::vector<double>& amps, double turn) {
  std::array<double, kScanPoints> p {};
  for (std::size_t i = 0; i < kScanPoints; i++) {
    double v = 0.3;
    for (std::size_t k = 0; k < amps.size(); k++)
      v += amps[k] * std::cos(2 * kPi * static_cast<double>((k + 1) * i) / kScanPoints + turn * static_cast<double>(k + 1));
    p[i] = v;
  }
  return p;
}

double tableDb(const std::vector<double>& a, const std::vector<double>& b) {
  double d = 0, p = 0;
  for (std::size_t j = 0; j < a.size(); j++) { d += (a[j] - b[j]) * (a[j] - b[j]); p += b[j] * b[j]; }
  return d > 0 ? 10 * std::log10(d / p) : -300;
}

std::vector<double> harmonics(const std::vector<double>& t) {
  const std::size_t n = t.size();
  std::vector<double> h(65, 0);
  for (std::size_t k = 1; k <= 64; k++) {
    double a = 0, b = 0;
    for (std::size_t i = 0; i < n; i++) { const double th = 2 * kPi * static_cast<double>(k * i % n) / n; a += t[i] * std::cos(th); b += t[i] * std::sin(th); }
    h[k] = 2 * std::hypot(a, b) / n;
  }
  return h;
}

const char* const kChordSine = R"({"shape":"sine","midiMode":"poly","oscScan":60,"pictureAmount":50,"atk":2,"dec":300,"sus":80,"rel":300})";
}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) return 2;
  const std::string cmd = argv[1];
  const auto arg = [&](int i, double d) { return argc > i ? std::atof(argv[i]) : d; };
  if (cmd == "openloop" || cmd == "openpace") {
    const auto frames = readFrames(argv[2]);
    const double fixed = std::atof(argv[3]);
    std::vector<std::vector<double>> prev;
    for (int a = 4; a < argc; a++) {
      const double x = std::atof(argv[a]);
      auto cur = cmd == "openloop" ? openRun(frames, x, fixed) : openRun(frames, fixed, x);
      if (!prev.empty()) std::printf("%.3f ", stepDb(cur, prev));
      prev = std::move(cur);
    }
    std::printf("\n");
  } else if (cmd == "seed") {
    const double S = arg(2, 1), pace = arg(3, 0.44);
    const auto A = reading({ 0.4, 0.3, 0.2, 0.15, 0.1, 0.08 }, 0.0), B = reading({ 0.2, 0.35, 0.05, 0.25, 0.12, 0.02 }, 1.3);
    ScanString string;
    CycleTables t = scanTableSet();
    // Sloshing on A, then on a second reading for a few frames so it is far from rest, then forgotten.
    for (int k = 0; k < 120; k++) scanTables(A, t, { &string, S, pace, 1 / kScanRate, 0 });
    for (int k = 0; k < 9; k++) scanTables(B, t, { &string, S, pace, 1 / kScanRate, 0 });
    for (int k = 0; k < 6; k++) scanTables(A, t, { &string, S, pace, 1 / kScanRate, 0 });
    string.unseat();
    scanTables(B, t, { &string, S, pace, 1 / kScanRate, 0 });
    const std::vector<double> after = t.levels[0];
    // B at rest, worked out here: each harmonic at 1 / (1 + T k'^2) of the reading's, T the law's springs at S.
    const ScanStringLaw& law = scanStringLaw();
    const double u = scanStringPath(S, law);
    const double kc = u <= law.leg ? law.springsFrom
                                   : law.springsFrom * std::pow(law.springsTo / law.springsFrom, (u - law.leg) / (1 - law.leg));
    const double T = 1 / (kc * kc);
    std::array<double, kScanPoints> rest {};
    double mean = 0;
    for (double v : B) mean += v;
    mean /= kScanPoints;
    for (std::size_t i = 0; i < kScanPoints; i++) rest[i] = mean;
    for (std::size_t k = 1; k <= 64; k++) {
      double a = 0, b = 0;
      for (std::size_t i = 0; i < kScanPoints; i++) {
        const double th = 2 * kPi * static_cast<double>(k * i) / kScanPoints;
        a += (B[i] - mean) * std::cos(th); b += (B[i] - mean) * std::sin(th);
      }
      const double kk = (kScanPoints / (2 * kPi)) * (kScanPoints / (2 * kPi)) * (2 - 2 * std::cos(2 * kPi * static_cast<double>(k) / kScanPoints));
      const double g = 1 / (1 + T * kk);
      for (std::size_t i = 0; i < kScanPoints; i++) {
        const double th = 2 * kPi * static_cast<double>(k * i) / kScanPoints;
        rest[i] += g * 2 / kScanPoints * (a * std::cos(th) + b * std::sin(th));
      }
    }
    CycleTables r = scanTableSet();
    scanTables(rest, r);
    ScanString fresh;
    CycleTables f = scanTableSet();
    scanTables(B, f, { &fresh, S, pace, 1 / kScanRate, 0 });
    CycleTables plain = scanTableSet();
    scanTables(B, plain);
    // At rest, a fresh string's, and the reading itself (how far the springs move it: the null's size).
    std::printf("%.2f %.2f %.2f %.3f\n", tableDb(after, r.levels[0]), tableDb(after, f.levels[0]), tableDb(plain.levels[0], r.levels[0]), T);
  } else if (cmd == "dark") {
    const double S = arg(2, 1), pace = arg(3, 0.44);
    const bool stepDark = argc > 4 && std::string(argv[4]) == "step";
    const auto A = reading({ 0.4, 0.3, 0.2, 0.15, 0.1, 0.08 }, 0.0);
    std::array<double, kScanPoints> dark {};
    dark.fill(0.3);
    ScanString string;
    CycleTables t = scanTableSet();
    for (int k = 0; k < 240; k++) scanTables(A, t, { &string, S, pace, 1 / kScanRate, 0 });
    // The string's own level: its harmonics as a step on nothing would leave them, read without moving it.
    const auto level = [&](const ScanString& s) {
      ScanString copy = s;
      ScanString::Harmonics a {}, b {};
      copy.step(a, b, S, pace, 0, 0);
      double e = 0;
      for (std::size_t k = 1; k <= ScanString::kTop; k++) e += a[k] * a[k] + b[k] * b[k];
      return e;
    };
    const double before = level(string);
    for (int k = 0; k < 120; k++) {
      if (stepDark) { ScanString::Harmonics a {}, b {}; string.step(a, b, S, pace, 1 / kScanRate, 0); }
      else if (scanTables(dark, t, { &string, S, pace, 1 / kScanRate, 0 })) { std::printf("the dark reading was read\n"); return 1; }
    }
    const double held = level(string);
    std::printf("%.2f\n", 10 * std::log10(std::max(held, 1e-30) / before));
  } else if (cmd == "freeze") {
    const double S = arg(2, 100);
    const std::string s = std::to_string(static_cast<int>(S));
    const std::string a = R"({"shape":"sine","freq":220,"timebase":3,"midiMode":"poly","amp":40,"atk":30,"sus":80,"rel":800,"display":"xy","persistence":"0.12","oscScan":60,"pictureAmount":48,"scanString":)" + s + "}";
    const std::string b = R"({"shape":"ramp","freq":220,"timebase":3,"midiMode":"poly","amp":40,"atk":30,"sus":80,"rel":800,"display":"xy","persistence":"0.12","oscScan":60,"pictureAmount":48,"scanString":)" + s + "}";
    Player p(a, false);
    p.blocks(1.0);
    p.blocks(2.0, { { 0x90, 57, 85 }, { 0x90, 64, 85 }, { 0x90, 69, 85 } });
    const long seeds = p.in.scan().string(0).seeds(), steps = p.in.scan().string(0).steps();
    p.in.apply(*Instrument::setup(code(b)));
    p.blocks(0.2);
    const long during = p.in.scan().string(0).steps();
    p.blocks(0.6);
    std::printf("%ld %ld %ld %ld %ld\n", seeds, steps, during, p.in.scan().string(0).seeds(), p.in.scan().string(0).steps());
  } else if (cmd == "paintsteps") {
    const int step = static_cast<int>(arg(2, 5));
    std::vector<double> prev;
    for (int S = 0; S <= 100; S += step) {
      Player p(std::string(kChordSine).replace(std::string(kChordSine).size() - 1, 1, ",\"scanString\":" + std::to_string(S) + "}"), true);
      p.blocks(1.5, { { 0x90, 57, 100 }, { 0x90, 64, 100 } });
      std::vector<double> h;
      for (const auto& v : p.in.generator().voices())
        if (!v.gone && v.paintTable) { h = harmonics(v.paintTable->levels[0]); break; }
      if (h.empty()) { std::printf("no painted table at %d\n", S); return 1; }
      if (!prev.empty()) {
        double d = 0;
        for (std::size_t k = 1; k < h.size(); k++) d += std::fabs(h[k] - prev[k]);
        std::printf("%.3g ", d);
      }
      prev = h;
    }
    std::printf("\n");
  } else if (cmd == "paintborn") {
    const int S = static_cast<int>(arg(2, 100));
    Player p(std::string(kChordSine).replace(std::string(kChordSine).size() - 1, 1, ",\"scanString\":" + std::to_string(S) + "}"), true);
    p.blocks(1.2, { { 0x90, 52, 100 } });
    p.blocks(1.5, { { 0x80, 52, 0 } });
    double worst = -1;
    int found = 0;
    std::vector<int> seen;
    p.blocks(0.8, { { 0x90, 57, 100 }, { 0x90, 64, 100 } }, [&]() {
      for (const auto& v : p.in.generator().voices()) {
        if (v.gone || !v.paintTable) continue;
        if (std::find(seen.begin(), seen.end(), v.born) != seen.end()) continue;
        seen.push_back(v.born);
        // Its first painted table: its own ring read again (the map stands still between frames), at rest.
        Painter& painter = *p.in.painter();
        painter.field();
        std::array<double, kScanPoints> pts {};
        if (!painter.readRing(painter.layout().ring(v.hz > 0 ? v.hz : v.freq), kScanSoftDefault, pts)) continue;
        ScanString fresh;
        CycleTables t = scanTableSet();
        scanTables(pts, t, { &fresh, S / 100.0, 0.44, 1 / kScanRate, 0 });
        double err = 0;
        for (std::size_t i = 0; i < kScanTable; i++) err = std::max(err, std::fabs(t.levels[0][i] - v.paintTable->levels[0][i]));
        worst = std::max(worst, err);
        found++;
      }
    });
    std::printf("%d %.3g\n", found, worst);
  } else if (cmd == "cost") {
    ScanString string;
    ScanString::Harmonics a {}, b {};
    for (std::size_t k = 1; k <= 6; k++) a[k] = 0.1 * static_cast<double>(k);
    const int n = 20000;
    const auto t0 = std::chrono::steady_clock::now();
    double sink = 0;
    for (int k = 0; k < n; k++) {
      ScanString::Harmonics x = a, y = b;
      string.step(x, y, 1, 0.44, 1 / kScanRate, 0);
      sink += x[1];
    }
    const double ns = std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count() / n;
    std::printf("%.0f %d\n", ns, sink != 0 ? 1 : 0);
  } else {
    return 2;
  }
  return 0;
}
