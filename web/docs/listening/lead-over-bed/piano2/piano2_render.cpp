// Round 2's pianos rendered offline (piano2.h). Study-only.
//
//   piano2_render render MODEL RATE SECONDS NOTES OUT
//   piano2_render probe  MODEL RATE KEY VELOCITY FORCE_OUT [LOG10K]   prints one line of JSON
//   piano2_render cost   MODEL RATE SECONDS NOTES               prints seconds of work, the voices, the rest
//
// MODEL is pulse, power, hc, stulov or fit (the strings and that hammer), or full-power, full-hc,
// full-stulov or full-fit (that hammer and the rest of the piano: sympathetic strings, phantoms, the damper's
// landing, the 32-resonance board). The first four are heard through round 1's ten-resonance
// board, so the hammers differ from each other and from round 1's C only in hammer and strings.
// NOTES is a line a note, "onset length key velocity", or "pedal time 0|1" for the sustain pedal.
#include <chrono>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "piano2.h"

struct Note { double on, len; int key, vel; };
struct Pedal { double t; bool down; };

static piano2::Hammer lawOf(const std::string& m) {
  if (m.find("pulse") != std::string::npos) return piano2::Hammer::Pulse;
  if (m.find("fit") != std::string::npos) return piano2::Hammer::Fit;
  if (m.find("stulov") != std::string::npos) return piano2::Hammer::Stulov;
  if (m.find("hc") != std::string::npos) return piano2::Hammer::HC;
  return piano2::Hammer::Power;
}

int main(int argc, char** argv) {
  if (argc < 4) { std::fprintf(stderr, "see the head of piano2_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]);
  const piano2::Hammer law = lawOf(model);
  const bool full = model.rfind("full", 0) == 0;
  // For the measures: "-nop" leaves the phantoms out, "-nos" the sympathetic strings.
  const bool noPhantom = model.find("-nop") != std::string::npos, noSympathy = model.find("-nos") != std::string::npos;

  if (verb == "probe") {
    piano2::Probe pr; piano2::Voice v;
    if (argc > 7) v.fitOverride = std::atof(argv[7]);   // fit_hammer.py's trial felt
    v.start(std::atoi(argv[4]), std::atof(argv[5]) / 127.0, fs, law, full, &pr);
    for (int i = 0; i < static_cast<int>(0.08 * fs); i++) v.step();
    std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(pr.force.data(), sizeof(float), pr.force.size(), f); std::fclose(f);
    std::printf("{\"strings\":%d,\"units\":%zu,\"R\":%.4f,\"M\":%.5f,\"K\":%.4g,\"p\":%.3f,\"vIn\":%.4f,\"vOut\":%.4f,\"peak\":%.4f,\"squeeze\":%.4g,\"contacts\":[",
                v.strings, v.u.size(), v.R, v.felt.M, v.felt.K, v.felt.p, pr.vIn, pr.vOut, pr.peak, pr.maxSqueeze);
    for (std::size_t i = 0; i < pr.contacts.size(); i++) std::printf("%s[%.7f,%.7f]", i ? "," : "", pr.contacts[i].first, pr.contacts[i].second);
    std::printf("]}\n");
    return 0;
  }

  const double secs = std::atof(argv[4]);
  std::vector<Note> notes; std::vector<Pedal> pedals;
  { std::ifstream in(argv[5]); std::string line;
    while (std::getline(in, line)) {
      std::istringstream ls(line); std::string first; if (!(ls >> first)) continue;
      if (first == "pedal") { Pedal p; int d; ls >> p.t >> d; p.down = d != 0; pedals.push_back(p); }
      else { Note n; n.on = std::atof(first.c_str()); ls >> n.len >> n.key >> n.vel; notes.push_back(n); }
    } }
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double gl, gr; bool off = false; };
  std::vector<Live> live;
  piano::Soundboard sbL(fs), sbR(fs);
  piano2::Board bL(fs), bR(fs);
  piano2::Sympathy sym; if (full) sym.make(fs);
  // The sympathetic strings sit on one bridge; heard panned by key as the voices are.
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0, nextPedal = 0; bool pedal = false;
  std::array<bool, 88> freeS{}; std::array<bool, 88> wasFree{};
  const auto t0 = std::chrono::steady_clock::now();
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    while (nextPedal < pedals.size() && pedals[nextPedal].t <= t) pedal = pedals[nextPedal++].down;
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      Live l; l.idx = static_cast<int>(next);
      const double p = piano::panOf(n.key);
      l.gl = std::cos((p + 1) * piano::kPi / 4); l.gr = std::sin((p + 1) * piano::kPi / 4);
      l.v = std::make_unique<piano2::Voice>(); l.v->noPhantom = noPhantom; l.v->quiet = model.find("-quiet") != std::string::npos; l.v->start(n.key, n.vel / 127.0, fs, law, full);
      live.push_back(std::move(l)); next++;
    }
    double L = 0, R = 0, bridge = 0;
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      if (t >= n.on + n.len) l.off = true;
      if (l.off && !pedal) l.v->release();
      const double y = l.v->step();
      L += l.gl * y; R += l.gr * y; bridge += l.v->bridgeForce;
    }
    if (full && !noSympathy) {
      for (int k = 0; k < 88; k++) freeS[static_cast<std::size_t>(k)] = pedal || k + 21 >= 89;
      for (auto& l : live) if (!l.v->released) freeS[static_cast<std::size_t>(l.v->key - 21)] = false;
      for (std::size_t k = 0; k < 88; k++) { if (wasFree[k] && !freeS[k]) sym.damp(k); wasFree[k] = freeS[k]; }
      const double ys = sym.step(bridge, freeS);
      L += 0.7071 * ys; R += 0.7071 * ys;
    }
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.v->done; }), live.end());
    if (full) { L += 0.5 * bL.step(L); R += 0.5 * bR.step(R); }
    else { L += 0.5 * sbL.step(L); R += 0.5 * sbR.step(R); }
    // Bridge force is in newtons; this puts a forte middle C near round 1's level before matching.
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>(L * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>(R * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
