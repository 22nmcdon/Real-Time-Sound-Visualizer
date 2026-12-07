// Round 9's pianos rendered offline. Study-only. Round 8's renderer with the board rebuilt from the owner's research.
//
//   piano9_render render MODEL RATE SECONDS NOTES OUT
//   piano9_render modes  MODEL RATE                       prints the board's modes: {"f": [...], "eta": [...]}
//   piano9_render phi    MODEL RATE                       prints each key's drive of each mode, A0 to C8: {"phi": [[...], ...]}
//   piano9_render cost     MODEL RATE SECONDS NOTES          prints {"work": seconds}
//
// MODEL is "base" - round 6's base (round 5's best) with p, the same strings struck again, and the knock at its
// original level tapered above C4 by kTaper dB an octave - followed by changes joined with '+':
//   notaper  the knock at its original level everywhere (round 5's t1, round 6's k0)
//   regions  each key drives the board at its own point along its bridge (piano7.h's Regions)
//   balanced with regions: under 300 Hz the base's drive, above it each mode at each point only its sign, each key its
//            nearest point (piano8.h)
//   dense=N  the board's modes above 300 Hz N times as dense, at the same power (piano8.h's densify; a question only)
//   eta2     the board's loss factor flat at 2 per cent, each mode's from 1 to 3 (piano9.h, change 1)
//   alloc    the research's allocation of the 256 modes (piano9.h, change 2)
//   plate=K  each key drives the board through the plate model's table at rank K, 16, 24 or 88 (whole) (change 3)
//   voiced   each key trimmed by voicing9.h, fitted so that it sounds as loud as the base's (change 4)
//   seed=N   with regions: round 7's regions with another phase draw (piano8.h's SeededRegions)
//   phantom  the bass's phantom partials (piano2.h's phantomOnly)
//   duplex   the strings' undamped rear lengths (piano7.h's Duplex)
//   refl     the lid, the rim and the floor (piano7.h's Reflections)
//   vrange   touch over 0.25 to 7 m/s (0.25 x 28^(v / 127)), where the base's map runs 0.5 to 6
//   noise    round 2's key and damper noise at a quarter of its level, timed by touch (the optional study)
//   d        the bass's upper partials lose as Bensa et al.'s do (piano2.h's bassBensa)
//   i        the bass's inharmonicity as published, its dispersion fitted over 20 partials (piano2.h's bassB)
// NOTES is a line a note, "onset length key velocity", or "pedal time 0|1".
#include <chrono>
#include <cstdio>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "piano9.h"
#include "plate9_table.h"
#include "voicing9.h"
#include "../piano4/trim_table.h"
#include "../piano5/bensa_table.h"

struct Note { double on, len; int key, vel; };

struct HP2 { double b0, b1, b2, a1, a2, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  HP2(double fs, double f) { const double w = 2 * piano::kPi * f / fs, al = std::sin(w) / (2 * 0.7071), c = std::cos(w), a0 = 1 + al;
    b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = (1 + c) / 2 / a0; a1 = -2 * c / a0; a2 = (1 - al) / a0; }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };

int main(int argc, char** argv) {
  const bool info = argc >= 4 && (std::string(argv[1]) == "modes" || std::string(argv[1]) == "phi");
  if (argc < 6 && !info) { std::fprintf(stderr, "see the head of piano5_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = info ? 0.0 : std::atof(argv[4]);
  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };
  // Round 5's best, always.
  const bool e1 = true, e2 = false, e3 = true, t1 = true, t2 = true, t3 = true;
  const double kLevel = 1.0;
  const bool pRatios = true, bBass = false;
  const bool taper = !has("notaper"), regions = has("regions"), balanced = has("balanced"), phantom = has("phantom"), duplex = has("duplex"),
             refl = has("refl"), vrange = has("vrange"), noise = has("noise"), dBass = has("+d"), iBass = has("+i");
  const bool soloDry = has("solo=dry"), soloBoard = has("solo=board"), soloHalo = has("solo=halo");
  const double shareFix = -1;
  std::vector<Note> notes;
  struct Pedal { double t; bool down; }; std::vector<Pedal> pedals;
  if (!info) { std::ifstream in(argv[5]); std::string line;
    while (std::getline(in, line)) {
      std::istringstream ls(line); std::string first; if (!(ls >> first)) continue;
      if (first == "pedal") { Pedal p; int d; ls >> p.t >> d; p.down = d != 0; pedals.push_back(p); }
      else { Note n; n.on = std::atof(first.c_str()); ls >> n.len >> n.key >> n.vel; notes.push_back(n); }
    } }
  const bool sym = false, vmap = false, restrike = true, stretch = false;
  // The knock's taper: the original level to C4, then down kTaper dB an octave (round 7, change 1; the page says why).
  constexpr double kTaper = 2.5;
  auto taperOf = [&](int key) { return taper && key > 60 ? std::pow(10.0, -kTaper * (key - 60) / 12.0 / 20.0) : 1.0; };
  auto speedOf = [&](int vel) { return vrange ? 0.25 * std::pow(28.0, vel / 127.0) : piano2::hammerSpeedFit(vel / 127.0); };
  std::unique_ptr<piano7::Regions> rg; piano7::Duplex dx(fs); dx.gain = 1.0; piano7::Reflections rf(fs);
  piano6::PedalBank bank(fs); bank.gain = 1.0;
  auto seSpeed = [](int key, int vel) {
    const double cap = 6.25 + 1.5 * std::clamp((key - 36) / 48.0, 0.0, 1.0);
    return std::min(cap, std::pow(2.0, (vel - 52) / 25.0));
  };
  std::size_t nextPedal = 0; bool pedal = false, pedalWas = false;
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double g; };
  std::vector<Live> live;
  piano4::Board4 board(fs, true, true), knockBoard(fs, true, true);
  { const auto dp = model.find("dense="); if (dp != std::string::npos) piano8::densify(board, std::stoi(model.substr(dp + 6)), fs); }
  piano9::rebuild(board, has("eta2"), has("alloc"), fs);
  piano9::PlateDrive plate; const bool voiced = has("voiced");
  { const auto pp = model.find("plate=");
    if (pp != std::string::npos) {
      const int K = std::stoi(model.substr(pp + 6));
      if (K == 16) plate.set(16, plate9::U16, plate9::B16); else if (K == 24) plate.set(24, plate9::U24, plate9::B24); else plate.set(88, plate9::U88, plate9::B88);
      if (board.m.size() != static_cast<std::size_t>(plate9::kModes)) { std::fprintf(stderr, "plate: the table is for %d modes, the board has %zu\n", plate9::kModes, board.m.size()); return 2; }
    } }
  if (verb == "modes") {
    std::printf("{\"f\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) std::printf("%s%.6f", i ? ", " : "", board.m.f[i]);
    std::printf("], \"eta\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) {
      const double r = std::sqrt(board.m.pr[i] * board.m.pr[i] + board.m.pi[i] * board.m.pi[i]);
      std::printf("%s%.6f", i ? ", " : "", -std::log(r) * fs / (piano::kPi * board.m.f[i]));
    }
    std::printf("], \"gm\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) std::printf("%s%.8g", i ? ", " : "", board.gm[i] * board.scale);
    std::printf("]}\n"); return 0;
  }
  if (verb == "phi") {
    // Each key's push on each mode, as the renderer gives it: ones for one point; round 7's and 8's regions by their
    // placing; the plate through its rank. The bass's force (below) is not in it: this is the map, not the drive.
    std::unique_ptr<piano7::Regions> r7;
    if (has("regions")) r7 = has("balanced") ? std::make_unique<piano8::BalancedRegions>(board) : std::make_unique<piano7::Regions>(board);
    std::printf("{\"phi\": [");
    for (int key = 21; key <= 108; key++) {
      std::printf("%s[", key > 21 ? ", " : "");
      int a = 0, b = 0; double t = 0;
      if (r7) { if (has("balanced")) piano8::BalancedRegions::place(key, a, b, t); else piano7::Regions::place(key, a, b, t); }
      for (std::size_t i = 0; i < board.m.size(); i++) {
        double w = 1;
        if (r7) w = (1 - t) * r7->c[a][i] + t * r7->c[b][i];
        else if (plate.K) { w = 0; for (int k = 0; k < plate.K; k++) w += plate.U[(key - 21) * plate.K + k] * plate.B[i * plate.K + k]; }
        std::printf("%s%.6g", i ? ", " : "", w);
      }
      std::printf("]");
    }
    std::printf("]}\n"); return 0;
  }
  piano4::Frame fr(fs); piano4::Halo hl(fs); piano5::HaloKeyed hk(fs);
  hl.gain = 0.005; hk.gain = 0.005;
  HP2 hpDry(fs, bBass ? 60.0 : 90.0);
  if (bBass) for (auto* bd : { &board, &knockBoard }) for (std::size_t i = 0; i < bd->m.size(); i++) if (bd->m.f[i] < 70) bd->gm[i] *= 0.3;
  std::unique_ptr<piano5::SideBound> bound;
  if (e1 || e2) bound = std::make_unique<piano5::SideBound>(fs, e2 ? 10.0 : 6.0);
  constexpr double kKnock = 0.03, kFrameShare = 0.15, kFrameBank = 0.02;   // round 4's
  const double dryG = std::cos(piano::kPi / 4);
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0; std::vector<int> sounding;
  const auto t0 = std::chrono::steady_clock::now();
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    bool changed = false;
    while (nextPedal < pedals.size() && pedals[nextPedal].t <= t) pedal = pedals[nextPedal++].down;
    if (pedal != pedalWas) { changed = true; pedalWas = pedal; }
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      if (restrike) {
        // The same key still sounding: strike its strings again rather than starting a fresh set.
        Live* same = nullptr; for (auto& l : live) if (l.v->key == n.key && !l.v->done) same = &l;
        if (same) {
          same->v->restrike(n.vel / 127.0, vmap ? seSpeed(n.key, n.vel) : speedOf(n.vel));
          same->idx = static_cast<int>(next); next++; changed = true; continue;
        }
      }
      Live l; l.idx = static_cast<int>(next);
      l.v = std::make_unique<piano2::Voice>();
      l.v->topT60 = 1.5; l.v->rigaudB = true; l.v->topHard = 1.5; l.v->topLight = 1.0; l.v->bensa = true;
      if (t3) l.v->bensaShare = shareFix > 0 ? shareFix : piano5::shareOf(n.key);
      l.v->bensaHeard = pRatios;
      if (vmap) l.v->speedOverride = seSpeed(n.key, n.vel);
      if (vrange) l.v->speedOverride = speedOf(n.vel);
      l.v->phantomOnly = phantom; l.v->bassBensa = dBass; l.v->bassB = iBass;
      if (noise) { l.v->noiseScale = 0.25; l.v->noPhantom = true; }
      if (stretch) l.v->tuneCents = piano6::stretchCents(n.key);
      l.v->start(n.key, n.vel / 127.0, fs, piano2::Hammer::Fit, noise);
      l.g = std::pow(10.0, (piano4::trimDb(n.key) + (voiced ? plate9::voicingDb(n.key) : 0.0)) / 20);
      live.push_back(std::move(l)); next++; changed = true;
    }
    double mono = 0, kn = 0, fin = 0, xr[piano7::Regions::kPoints] = {};
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      if (t >= n.on + n.len && !pedal) l.v->release();
      const double yv = l.g * l.v->step(); mono += yv;
      if (regions) { int a, b; double tt; if (balanced) piano8::BalancedRegions::place(l.v->key, a, b, tt); else piano7::Regions::place(l.v->key, a, b, tt); xr[a] += 0.7071 * yv * (1 - tt); xr[b] += 0.7071 * yv * tt; }
      // The table is the drive as heard: the bass bridge's map 10 dB lower in mobility, its heavier strings pushing 10 dB
      // harder (plate9.py), so a bass key drives the board about as the base's does.
      if (plate.K) plate.add(l.v->key, 0.7071 * yv);
      // Round 4 left the blow untrimmed; t1 trims it with the strings (and k3, k6 add to it).
      const double F = l.v->hammerF * (t1 ? l.g * kLevel : 1.0) * taperOf(l.v->key);
      kn += kKnock * F;
      const double share = std::clamp((l.v->key - 72) / 36.0, 0.0, 1.0);
      kn += kFrameShare * share * F; fin += kFrameBank * F;
    }
    const std::size_t before = live.size();
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.v->done; }), live.end());
    if (changed || live.size() != before) {
      sounding.clear(); for (auto& l : live) sounding.push_back(l.v->key);
      if (t2) hk.mute(sounding);
      if (sym) bank.set(pedal, sounding);
    }
    const double dry = hpDry.step(mono);
    double bl, br, M, S, knockM = 0;
    if (e3) {
      double kl, kr;
      if (regions) { if (!rg) {
          const auto sp = model.find("seed=");
          if (sp != std::string::npos) rg = std::make_unique<piano8::SeededRegions>(board, static_cast<uint32_t>(std::stoul(model.substr(sp + 5))));
          else rg = balanced ? std::make_unique<piano8::BalancedRegions>(board) : std::make_unique<piano7::Regions>(board);
        } piano7::stepRegions(board, *rg, xr, bl, br); }
      else if (plate.K) plate.step(board, bl, br);
      else board.step(0.7071 * mono, bl, br);
      knockBoard.step(kn, kl, kr);
      knockM = 0.5 * (kl + kr); M = 0.5 * (bl + br) + knockM; S = 0.5 * (bl - br);
    } else {
      board.step(0.7071 * mono + kn, bl, br); M = 0.5 * (bl + br); S = 0.5 * (bl - br);
    }
    const double dryPart = dryG * dry, framePart = fr.step(fin);
    const double haloPart = (t2 ? hk.step(0.5 * (bl + br)) : hl.step(0.5 * (bl + br))) + (sym ? bank.step(0.5 * (bl + br) + knockM) : 0.0);
    const double boardM = M;
    M += dryPart + framePart + haloPart + (duplex ? dx.step(0.5 * (bl + br)) : 0.0);
    if (bound) { bound->read(M, S); S = bound->side(board); }   // with e3 the knock's board has no S to bound
    // The diagnostic solos: one part, everything else silent (the bound still reads the whole).
    if (soloDry) { M = dryPart; S = 0; }
    else if (soloBoard) { M = boardM + framePart; }
    else if (soloHalo) { M = haloPart; S = 0; }
    if (refl) rf.step(M, S);
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>((M + S) * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>((M - S) * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
