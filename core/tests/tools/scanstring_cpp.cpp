// Scan String (scope/scanstring.h, 4 Dec), by its own numbers, for
// core/tests/pieces/scanstring.py. Each command prints one line of numbers.
//
//   openloop FRAMES S0 S1 ...        a sound's own readings (FRAMES: 256 points a frame, float64)
//                                    handed to the string at each String in turn, the same readings at
//                                    every step, so the loop's wander is out of it; for each String after
//                                    the first, how far the tables move from the step before's, dB of
//                                    their power (the richest level, as the voice plays it)
//   seed S [nought]                  a string sloshing on one reading, forgotten (as a load forgets it, or by
//                                    String at nought for a few frames),
//                                    then handed another: its first table against that reading at rest,
//                                    worked out here from the law's springs; and a fresh string's, dB
//   dark S [step]                    a string swinging between two readings, then two seconds of dark
//                                    readings (scanTables's darkness): how far its shape moved, dB of itself -
//                                    what a note after the silence starts from - how much its modes are still
//                                    moving after, and how much they were as the dark came `step` is the prototype's way,
//                                    stepping the string on the dark (on nothing) instead: the null
//   wander S                         the rate's wander: the octaves it spans on a reading whose brightness drifts,
//                                    and on the same reading held still
//   law                              the pull where the first leg ends, Hz, and the octaves its rate wanders either
//                                    way: fixed since Pace went (7 Dec), where Pace 44 stood
//   calm S                           a string at rest on one reading handed the same reading turned (its brightness,
//                                    so its rate, unchanged) and held: the most any of harmonics 1 to 16 passes its
//                                    new rest, a fraction of how far it had to go. At a String low on the first leg
//                                    every mode is over 1.5 Hz, held at critical, so none should pass it
//   hands [same]                     the two hands' strings on one reading: the most their tables differ
//   paintfreeze                      Paint in Mono, a note held, a setup loaded: the painted strings' seeds
//                                    before and after, and whether it is still painting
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

// The tables a string at S leaves on the frames, the richest level each, a dark frame holding the last.
std::vector<std::vector<double>> openRun(const std::vector<std::array<double, kScanPoints>>& frames, double S) {
  ScanString string;
  CycleTables t = scanTableSet();
  std::vector<std::vector<double>> out;
  for (const auto& f : frames) {
    const ScanStringIn in { &string, S, 1.0 / kScanRate, 0 };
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
  if (cmd == "openloop") {
    const auto frames = readFrames(argv[2]);
    std::vector<std::vector<double>> prev;
    for (int a = 3; a < argc; a++) {
      auto cur = openRun(frames, std::atof(argv[a]));
      if (!prev.empty()) std::printf("%.3f ", stepDb(cur, prev));
      prev = std::move(cur);
    }
    std::printf("\n");
  } else if (cmd == "seed") {
    const double S = arg(2, 1);
    const auto A = reading({ 0.4, 0.3, 0.2, 0.15, 0.1, 0.08 }, 0.0), B = reading({ 0.2, 0.35, 0.05, 0.25, 0.12, 0.02 }, 1.3);
    ScanString string;
    CycleTables t = scanTableSet();
    // Sloshing on A, then on a second reading for a few frames so it is far from rest, then forgotten.
    for (int k = 0; k < 120; k++) scanTables(A, t, { &string, S, 1 / kScanRate, 0 });
    for (int k = 0; k < 9; k++) scanTables(B, t, { &string, S, 1 / kScanRate, 0 });
    for (int k = 0; k < 6; k++) scanTables(A, t, { &string, S, 1 / kScanRate, 0 });
    // Forgotten as a load forgets it, or, with `nought`, by String turned to nought for a few frames and up again.
    if (argc > 3 && std::string(argv[3]) == "nought") for (int k = 0; k < 5; k++) scanTables(A, t, { &string, 0, 1 / kScanRate, 0 });
    else string.unseat();
    scanTables(B, t, { &string, S, 1 / kScanRate, 0 });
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
    scanTables(B, f, { &fresh, S, 1 / kScanRate, 0 });
    CycleTables plain = scanTableSet();
    scanTables(B, plain);
    // At rest, a fresh string's, and the reading itself (how far the springs move it: the null's size).
    std::printf("%.2f %.2f %.2f %.3f\n", tableDb(after, r.levels[0]), tableDb(after, f.levels[0]), tableDb(plain.levels[0], r.levels[0]), T);
  } else if (cmd == "dark") {
    const double S = arg(2, 1);
    const bool stepDark = argc > 3 && std::string(argv[3]) == "step";
    const auto A = reading({ 0.4, 0.3, 0.2, 0.15, 0.1, 0.08 }, 0.0), B = reading({ 0.2, 0.35, 0.05, 0.25, 0.12, 0.02 }, 1.3);
    std::array<double, kScanPoints> dark {};
    dark.fill(0.3);
    ScanString string;
    CycleTables t = scanTableSet();
    /* On A, then on B for a moment, so it is swinging when the dark comes: a string seeded on one steady reading
       sits at rest on it and never moves, and could not show what the dark does to a velocity (4 Dec, the
       mutation pass: a dark that kept the velocity passed on that fixture). */
    for (int k = 0; k < 240; k++) scanTables(A, t, { &string, S, 1 / kScanRate, 0 });
    for (int k = 0; k < 12; k++) scanTables(B, t, { &string, S, 1 / kScanRate, 0 });
    const double swinging = string.moving();
    // The string's own shape: its harmonics as a step on nothing would leave them, read without moving it.
    const auto shape = [&](const ScanString& s) {
      ScanString copy = s;
      ScanString::Harmonics a {}, b {};
      copy.step(a, b, S, 0, 0);
      std::vector<double> h;
      for (std::size_t k = 1; k <= ScanString::kTop; k++) { h.push_back(a[k]); h.push_back(b[k]); }
      return h;
    };
    const auto before = shape(string);
    for (int k = 0; k < 120; k++) {
      if (stepDark) { ScanString::Harmonics a {}, b {}; string.step(a, b, S, 1 / kScanRate, 0); }
      else if (scanTables(dark, t, { &string, S, 1 / kScanRate, 0 })) { std::printf("the dark reading was read\n"); return 1; }
    }
    // How far the shape moved in the dark, dB of itself; how much the modes are still moving; and before the dark.
    std::printf("%.2f %.3g %.3g\n", tableDb(shape(string), before), string.moving(), swinging);
  } else if (cmd == "wander") {
    /* The rate's wander: a reading whose brightness drifts - its upper harmonics swelling and fading over 8 s -
       for 40 s at String S, and the same reading held still. Printed: the octaves the rate spans over the last
       30 s, drifting and still. */
    const double S = arg(2, 1);
    const auto span = [&](bool drifting) {
      ScanString string;
      CycleTables t = scanTableSet();
      double lo = 1e9, hi = -1e9;
      for (int k = 0; k < 40 * 60; k++) {
        const double b = drifting ? 0.5 + 0.5 * std::sin(2 * kPi * k / (8.0 * 60)) : 0.5;
        const auto r = reading({ 0.4, 0.2, 0.3 * b, 0.25 * b, 0.2 * b, 0.15 * b }, 0.0);
        scanTables(r, t, { &string, S, 1 / kScanRate, 0 });
        if (k >= 10 * 60) { lo = std::min(lo, std::log2(string.rate())); hi = std::max(hi, std::log2(string.rate())); }
      }
      return hi - lo;
    };
    std::printf("%.3f %.3f\n", span(true), span(false));
  } else if (cmd == "law") {
    const ScanStringLaw& law = scanStringLaw();
    std::printf("%.17g %.6f\n", law.pull, scanStringWander(law.pull, law));
  } else if (cmd == "calm") {
    const double S = arg(2, 0.1);
    // One reading's harmonics, and the same turned: each harmonic moves, the powers (so the brightness, so the rate) do not.
    const auto harm = [](double turn) {
      std::array<ScanString::Harmonics, 2> h {};
      for (std::size_t k = 1; k <= 16; k++) {
        const double amp = 0.4 / static_cast<double>(k);
        h[0][k] = amp * std::cos(turn * static_cast<double>(k));
        h[1][k] = amp * std::sin(turn * static_cast<double>(k));
      }
      return h;
    };
    const auto A = harm(0), B = harm(1.3);
    ScanString string;
    auto x = A;
    string.step(x[0], x[1], S, 1 / kScanRate, 0);  // seeded at rest on A
    const auto from = x;
    std::vector<std::array<ScanString::Harmonics, 2>> path;
    for (int k = 0; k < 600; k++) { auto y = B; string.step(y[0], y[1], S, 1 / kScanRate, 0); path.push_back(y); }
    const auto& rest = path.back();
    double most = 0;
    for (std::size_t c = 0; c < 2; c++)
      for (std::size_t k = 1; k <= 16; k++) {
        const double gap = from[c][k] - rest[c][k];
        if (std::fabs(gap) < 1e-6) continue;
        for (const auto& y : path) most = std::max(most, -(y[c][k] - rest[c][k]) / gap);
      }
    std::printf("%.3g %.3g\n", most, string.rate());
  } else if (cmd == "hands") {
    /* The two hands' strings on one drifting reading, the lower's and the upper's (or, with `same`, the lower's
       twice): the most their tables differ. Each hand's harmonics are spread differently, so they never swing alike. */
    const bool same = argc > 2 && std::string(argv[2]) == "same";
    ScanString a, b;
    CycleTables ta = scanTableSet(), tb = scanTableSet();
    double most = 0;
    for (int k = 0; k < 10 * 60; k++) {
      const double x = 0.5 + 0.5 * std::sin(2 * kPi * k / (3.0 * 60));
      const auto r = reading({ 0.4, 0.3 * x, 0.2, 0.15 * x, 0.1, 0.08 * x }, 0.3 * x);
      scanTables(r, ta, { &a, 1, 1 / kScanRate, 0 });
      scanTables(r, tb, { &b, 1, 1 / kScanRate, same ? 0 : 1 });
      for (std::size_t i = 0; i < kScanTable; i++) most = std::max(most, std::fabs(ta.levels[0][i] - tb.levels[0][i]));
    }
    std::printf("%.3g\n", most);
  } else if (cmd == "paintfreeze") {
    /* Paint at String 100 in Mono, a note held, a setup loaded over it: the painted strings' seeds before and after
       the freeze. In Mono it is the line's string, which only the instrument's forgetting reaches (Poly's voices
       forget theirs as readRings passes them frozen). */
    const auto mono = [](std::string j) { return j.replace(j.find("\"poly\""), 6, "\"mono\""); };
    Player p(mono(std::string(kChordSine).replace(std::string(kChordSine).size() - 1, 1, ",\"scanString\":100}")), true);
    p.blocks(1.5, { { 0x90, 57, 100 } });
    const auto seeds = [&]() {
      long n = 0;
      if (const Painter* painter = p.in.painter()) {
        for (std::size_t k = 0; k < kPaintBrushes; k++) n += painter->slotString(k).seeds();
        n += painter->lineString().seeds();
      }
      return n;
    };
    const long before = seeds();
    p.in.apply(*Instrument::setup(code(mono(std::string(kChordSine).replace(std::string(kChordSine).size() - 1, 1, ",\"scanString\":100,\"screenDraws\":\"paint\"}")))));
    p.blocks(0.8);
    std::printf("%ld %ld %d\n", before, seeds(), p.in.painting() ? 1 : 0);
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
        scanTables(pts, t, { &fresh, S / 100.0, 1 / kScanRate, 0 });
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
      string.step(x, y, 1, 1 / kScanRate, 0);
      sink += x[1];
    }
    const double ns = std::chrono::duration<double, std::nano>(std::chrono::steady_clock::now() - t0).count() / n;
    std::printf("%.0f %d\n", ns, sink != 0 ? 1 : 0);
  } else {
    return 2;
  }
  return 0;
}
