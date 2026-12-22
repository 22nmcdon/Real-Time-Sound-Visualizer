// The voices' budget, on the core (stage 5, step 3, batch 6): scope::Generator's
// governor (generator.h, govern and voiceCost) driven as budgettest.py drove
// the page's makeGeneratorCore on ?brain=js - a block of any length at once,
// the voices laid on directly, and what the governor did read back voice by
// voice - and timed natively. core/tests/pieces/budget.py reads it.
//
// A script of lines, done in order:
//
//   gen RATE                   a fresh generator with two still oscillators, as the page's
//                              budgettest made one (`make`)
//   setup JSON                 a fresh generator with the setup (an object) migrated as the
//                              page's loadCorpus migrates the old library (v:7 laid in) and
//                              restored into it by the core's restoreSetup, as a load does
//   preset INDEX               the same with the bank's preset at INDEX (presets.h), as is
//   code JSON                  the same with a setup in its own version, as its `v` says (a
//                              version-17 rack of further modules, which `setup` would read
//                              as version 7's)
//   routes                     the setup's routings, from the core's own matrix, on the generator
//   set FIELD VALUE [LAYER]    a number, true or false, or a word
//   voices LAYER none|null|NOTE/HZ/VEL/ROLE+...
//   run N                      one block of N samples (the governor asks once a block)
//   heard N                    the same, printing the heard pair's left lane: `heard v v ...`
//   budget                     `budget units askedA askedB unisonA unisonB askedFactor factor silenced voicesA voicesB eachAsked eachLate orbitThin`
//   pool                       `pool` then a word a voice, A's then B's: LAYER:NOTE:HELD:CUT, the
//                              last two 0 or 1 (cut is the core's `cutting`: gone or fading); a
//                              voice's role, and so whether it is inner, is the caller's to know
//   shape                      `shape NAME` - layer A's shape, for the scan's count of shapes
//   layered                    `layered 1` when the setup restored splits or layers the keyboard
//   scan DEPTH                 Scan at DEPTH (nought to one) on both layers, reading two tables
//                              that differ - a ramp and a narrow pulse made by scanTables - laid
//                              in turn at every sixtieth of `time`, so every sample reads two as
//                              the instrument's does while the picture moves (24 Nov)
//   time [TRIES]               `time MS`: the best of TRIES (three if not given) one-second
//                              blocks, in milliseconds of this thread's own processor time
//   --bank                     (as the only argument) the bank's preset count
//   --race BLOCK SECONDS S...  (as the arguments) each script's case made, then timed in turn
//                              BLOCK samples at a time: `cycle` lines and a `total` (race, below)
#include <algorithm>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

#include "scope/instrument.h"
#include "scope/presets.h"

namespace {

std::vector<std::string> splitOn(const std::string& text, char sep) {
  std::vector<std::string> out;
  std::string part;
  std::istringstream in(text);
  while (std::getline(in, part, sep)) out.push_back(part);
  return out;
}
double num(const std::string& w) { return std::strtod(w.c_str(), nullptr); }
bool isNumber(const std::string& w) {
  char* end = nullptr;
  std::strtod(w.c_str(), &end);
  return end != w.c_str() && *end == '\0';
}

// A generator and what a setup is restored through, made together and kept together.
struct Rig {
  std::vector<scope::Lfo> lfos;
  std::unique_ptr<scope::Generator> gen;
  std::unique_ptr<scope::GeneratorNotes> notes;
  std::unique_ptr<scope::Keyboard> keys;
  std::unique_ptr<scope::Brain> brain;
  std::unique_ptr<scope::Matrix> matrix;
  std::unique_ptr<scope::CoreSources> sources;
  double rate = 44100;

  void make(double r) {
    sources.reset(); matrix.reset(); keys.reset(); notes.reset(); brain.reset(); gen.reset();
    rate = r;
    // The page's `still()`: a sine at 0.2 Hz with no depth, so no oscillator moves anything.
    lfos.assign(2, scope::Lfo {});
    for (auto& l : lfos) { l.rate = 0.2; l.depth = 0; }
    gen = std::make_unique<scope::Generator>(rate, scope::slot::Used, lfos);
    notes = std::make_unique<scope::GeneratorNotes>(*gen);
    keys = std::make_unique<scope::Keyboard>(*notes);
    brain = std::make_unique<scope::Brain>();
    matrix = std::make_unique<scope::Matrix>();
    sources = std::make_unique<scope::CoreSources>(*matrix, *gen, lfos, *keys);
  }
  void restore(const scope::Json& setup) {
    make(rate);
    /* The rack's further modules take their banks from a store warmed off the
       audio thread (R4), as the plugin's message thread warms it; unwarmed they
       pass the pair through while the governor still costs them, so a timing of
       a rack of further modules read nothing of them (4 Dec). */
    scope::warmRack(rate, setup);
    scope::restoreSetup(setup, *brain, *gen, *keys, *matrix, lfos);
  }
};

const auto cpuMs = [] { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; };

// One script's generator and everything it plays with, so that several can be
// made in one process and timed in turn (`--race`, below).
struct Case {
  Rig rig;
  std::vector<std::vector<float>> bufs = std::vector<std::vector<float>>(6);
  // Scan's two tables, made once; `scanning` once a `scan` line has laid them.
  scope::CycleTables scanA = scope::scanTableSet(), scanB = scope::scanTableSet();
  bool scanning = false;
  Case() { rig.make(44100); }
  void block(long n) {
    for (auto& b : bufs) b.assign(static_cast<std::size_t>(n), 0.0f);
    rig.gen->block(bufs[0].data(), bufs[1].data(), static_cast<int>(n), bufs[2].data(), bufs[3].data(), bufs[4].data(), bufs[5].data());
  }
  // N samples as `time` plays them: with Scan on, a sixtieth of a second at a
  // time, the tables laid in turn. Not timed here; the caller times it.
  void play(long n) {
    for (auto& b : bufs) b.assign(static_cast<std::size_t>(n), 0.0f);
    if (!scanning) { rig.gen->block(bufs[0].data(), bufs[1].data(), static_cast<int>(n), bufs[2].data(), bufs[3].data(), bufs[4].data(), bufs[5].data()); return; }
    // A sixtieth at a time, the tables laid in turn, so the voices fade between two.
    const long part = static_cast<long>(rig.rate) / 60;
    for (long at = 0; at < n; at += part) {
      for (int l = 0; l < 2; l++) rig.gen->setScanTable(++scanTurn % 2 ? &scanB : &scanA, l);
      const long len = std::min(part, n - at);
      const auto u = static_cast<std::size_t>(at);
      rig.gen->block(bufs[0].data() + u, bufs[1].data() + u, static_cast<int>(len), bufs[2].data() + u, bufs[3].data() + u,
                     bufs[4].data() + u, bufs[5].data() + u);
    }
  }
  long scanTurn = 1;
  int line(const std::string& line);   // a script's line: -1 to go on, else the exit code
};

int Case::line(const std::string& line) {
  {
    std::istringstream in(line);
    std::vector<std::string> w;
    for (std::string x; in >> x;) w.push_back(x);
    if (w.empty()) return -1;
    const auto arg = [&](std::size_t k) { return k < w.size() ? w[k] : std::string(); };
    const std::string& cmd = w[0];
    if (cmd == "gen") rig.make(num(arg(1)));
    else if (cmd == "setup") {
      const auto parsed = scope::jsonParse(scope::utf8To16(line.substr(line.find('{'))));
      if (!parsed) { std::fprintf(stderr, "the setup does not read\n"); return 2; }
      scope::Json setup = *parsed;
      setup.set("v", scope::Json::number(7));
      if (!scope::migrateSetup(setup)) { std::printf("refused\n"); return -1; }
      rig.restore(setup);
    } else if (cmd == "code") {
      const auto parsed = scope::jsonParse(scope::utf8To16(line.substr(line.find('{'))));
      if (!parsed) { std::fprintf(stderr, "the setup does not read\n"); return 2; }
      scope::Json setup = *parsed;
      if (!scope::migrateSetup(setup)) { std::printf("refused\n"); return -1; }
      rig.restore(setup);
    } else if (cmd == "preset") {
      const auto& list = scope::presets();
      const auto k = static_cast<std::size_t>(num(arg(1)));
      if (k >= list.size()) { std::fprintf(stderr, "no preset %zu\n", k); return 2; }
      rig.restore(list[k].setup);
    } else if (cmd == "routes") rig.gen->setRoutes(rig.matrix->routes(0));
    else if (cmd == "set") {
      const int layer = arg(3).empty() ? 0 : static_cast<int>(num(arg(3)));
      const std::string v = arg(2);
      if (v == "true" || v == "false") rig.gen->set(arg(1), v == "true" ? 1.0 : 0.0, layer);
      else if (isNumber(v)) rig.gen->set(arg(1), num(v), layer);
      else rig.gen->set(arg(1), std::string_view(v), layer);
    } else if (cmd == "voices") {
      const int layer = static_cast<int>(num(arg(1)));
      if (arg(2) == "null") rig.gen->setVoices(nullptr, layer);
      else {
        std::vector<scope::NoteWant> list;
        if (arg(2) != "none") {
          for (const auto& n : splitOn(arg(2), '+')) {
            const auto f = splitOn(n, '/');
            list.push_back({ static_cast<int>(num(f[0])), num(f[1]), num(f[2]), f[3] });
          }
        }
        rig.gen->setVoices(&list, layer);
      }
    } else if (cmd == "run") block(std::strtol(arg(1).c_str(), nullptr, 10));
    else if (cmd == "heard") {
      block(std::strtol(arg(1).c_str(), nullptr, 10));
      std::printf("heard");
      for (const float v : bufs[2]) std::printf(" %.9g", static_cast<double>(v));
      std::printf("\n");
    } else if (cmd == "budget") {
      const auto& b = rig.gen->budget();
      // And since 30 Nov Each note: asked, and stepped down to the base rate; since 4 Dec Orbit's bank thinned.
      std::printf("budget %.17g %d %d %d %d %d %d %d %zu %zu %d %d %d\n", b.units, b.asked[0], b.asked[1], b.unison[0], b.unison[1],
                  b.askedFactor, b.factor, b.silenced, rig.gen->voices().size(), rig.gen->voicesB().size(),
                  b.eachAsked ? 1 : 0, b.eachLate ? 1 : 0, b.orbitThin ? 1 : 0);
    } else if (cmd == "pool") {
      std::printf("pool");
      for (int l = 0; l < 2; l++)
        for (const auto& v : l ? rig.gen->voicesB() : rig.gen->voices())
          std::printf(" %d:%d:%d:%d", l, v.note, v.held ? 1 : 0, scope::Generator::cutting(v) ? 1 : 0);
      std::printf("\n");
    } else if (cmd == "shape") std::printf("shape %s\n", rig.gen->tone().shapeName.c_str());
    else if (cmd == "layered") std::printf("layered %d\n", rig.keys->settings().layers != scope::LayerMode::Off ? 1 : 0);
    else if (cmd == "scan") {
      std::array<double, scope::kScanPoints> ramp {}, pulse {};
      for (std::size_t i = 0; i < scope::kScanPoints; i++) {
        const double t = static_cast<double>(i) / scope::kScanPoints;
        ramp[i] = 2 * t - 1;
        pulse[i] = t < 0.2 ? 1 : -0.25;
      }
      scope::scanTables(ramp, scanA);
      scope::scanTables(pulse, scanB);
      for (int l = 0; l < 2; l++) {
        rig.gen->set("scan", num(arg(1)), l);
        rig.gen->set("scanHold", 1.0, l);
        rig.gen->setScanTable(&scanA, l);
      }
      scanning = true;
    } else if (cmd == "time") {
      /* The best of several: what the code costs, not what else the machine
         did during one of them. And on this thread's own clock, not the wall
         (20 Nov): on a busy machine every one of five seconds was preempted
         somewhere, a case's wall time took in whatever ran meanwhile, and the
         ratios between cases moved with it - morph x7 read 1.54 of the median
         beside six busy loops, 1.34 alone, against a bound of 1.6. Time the
         thread is not running does not count here. What still does is the
         machine's own contention (a shared cache, a core's other thread),
         which slows everything the same way and the ratios mostly not. */
      const long n = static_cast<long>(rig.rate);
      const int tries = arg(1).empty() ? 3 : std::max(1, static_cast<int>(num(arg(1))));
      double best = 1e300;
      for (int r = 0; r < tries; r++) {
        scanTurn = 1;
        const double t0 = cpuMs();
        play(n);
        const double ms = cpuMs() - t0;
        if (ms < best) best = ms;
      }
      std::printf("time %.4f\n", best);
    } else { std::fprintf(stderr, "unknown command %s\n", cmd.c_str()); return 2; }
  }
  return -1;
}

int script(const char* path) {
  std::ifstream file(path);
  Case c;
  for (std::string line; std::getline(file, line);) {
    const int r = c.line(line);
    if (r >= 0) return r;
  }
  return 0;
}

}  // namespace

/* Several scripts' cases timed in turn in one thread (18 Dec): each made by
   its script (whose `time` lines, if any, are run as written), then played a
   second untimed to warm it, then BLOCK samples each in turn, the order turned
   and reversed every cycle, until each has played SECONDS. A `cycle` line a
   cycle gives each case's processor milliseconds in the order the scripts were
   named; `total` their sums.

   Why in turn: this machine's processors run at one speed or about half of it
   for seconds at a time, whichever process is on them and with nothing else
   of ours running (web/README.md, "The budget check inside a full core run"),
   and the thread's own clock counts the slow seconds in full. Timed a case
   after a case, each case's reading carried its own seconds' speed; timed a
   tenth of a second each in turn, every case lives through the same seconds,
   and the ratio of two totals is the ratio of their work. */
int race(long blockLen, double seconds, int count, char** paths) {
  std::vector<std::unique_ptr<Case>> cases;
  for (int k = 0; k < count; k++) {
    cases.push_back(std::make_unique<Case>());
    std::ifstream file(paths[k]);
    for (std::string line; std::getline(file, line);) {
      const int r = cases.back()->line(line);
      if (r >= 0) return r;
    }
  }
  for (auto& c : cases) c->play(static_cast<long>(c->rig.rate));
  std::vector<double> total(cases.size(), 0.0), one(cases.size(), 0.0);
  const long cycles = std::max(1L, static_cast<long>(seconds * 44100 / static_cast<double>(blockLen)));
  std::vector<std::size_t> order(cases.size());
  for (long cyc = 0; cyc < cycles; cyc++) {
    for (std::size_t k = 0; k < order.size(); k++) order[k] = (k + static_cast<std::size_t>(cyc)) % order.size();
    if (cyc % 2) std::reverse(order.begin(), order.end());
    for (const std::size_t k : order) {
      const double t0 = cpuMs();
      cases[k]->play(blockLen);
      one[k] = cpuMs() - t0;
      total[k] += one[k];
    }
    std::printf("cycle");
    for (const double v : one) std::printf(" %.4f", v);
    std::printf("\n");
  }
  std::printf("total");
  for (const double v : total) std::printf(" %.4f", v);
  std::printf("\n");
  return 0;
}

int main(int argc, char** argv) {
  if (argc < 2) { std::fprintf(stderr, "usage: budget_cpp SCRIPT | --bank | --race BLOCK SECONDS SCRIPT...\n"); return 2; }
  if (std::string(argv[1]) == "--bank") { std::printf("%zu\n", scope::presets().size()); return 0; }
  if (std::string(argv[1]) == "--race" && argc > 4) return race(std::strtol(argv[2], nullptr, 10), num(argv[3]), argc - 4, argv + 4);
  return script(argv[1]);
}
