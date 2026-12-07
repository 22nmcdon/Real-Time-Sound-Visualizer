// Round 6's pianos rendered offline. Study-only.
//
//   piano6_render render MODEL RATE SECONDS NOTES OUT
//   piano6_render cost   MODEL RATE SECONDS NOTES          prints {"work": seconds}
//
// MODEL is "base" (round 5's best as built: round 4's best with the side bound at 6 dB, the knock in the
// mid only and rising with the trim, the halo without the struck key, Bensa as fitted) followed by changes
// joined with '+':
//   k1, k2   the knock 2 or 4 dB under t1's level
//   p        the top's upper partials heard falling at Bensa's ratios to the fundamental (piano2.h's bensaHeard)
//   b        the bass's fundamentals: the strings' own path high-passed at 60 Hz rather than 90, and the
//            board's modes under 70 Hz (the one at 54.5 Hz that filled A1) weighted down to 0.3
//   s        the sustain pedal's string register (piano6.h's PedalBank), and the pedal itself: NOTES may carry
//            "pedal time 0|1" lines; a note let go while the pedal is down rings on until it lifts
//   v        the velocity map Goebl and Bresin used, the Bosendorfer SE's: 2^((v - 52) / 25) m/s, capped by
//            register (6.25 m/s to C2, rising to 7.75 above C6, after Goebl, Bresin and Galembo's maxima)
//   re       a key struck while its note still sounds strikes the same strings again (piano2.h's restrike)
//   st       concert stretch from the model's own B by octave matching (piano6.h's stretchCents)
//   solo=dry, solo=board, solo=halo   one part of the sound alone, for the diagnostic clips: the strings'
//            own path; the board (with its knock and the frame); the undamped treble's halo
// NOTES is a line a note, "onset length key velocity".
#include <chrono>
#include <cstdio>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "piano6.h"
#include "../piano4/trim_table.h"
#include "../piano5/bensa_table.h"

struct Note { double on, len; int key, vel; };

struct HP2 { double b0, b1, b2, a1, a2, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  HP2(double fs, double f) { const double w = 2 * piano::kPi * f / fs, al = std::sin(w) / (2 * 0.7071), c = std::cos(w), a0 = 1 + al;
    b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = (1 + c) / 2 / a0; a1 = -2 * c / a0; a2 = (1 - al) / a0; }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };

int main(int argc, char** argv) {
  if (argc < 6) { std::fprintf(stderr, "see the head of piano5_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = std::atof(argv[4]);
  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };
  // Round 5's best, always.
  const bool e1 = true, e2 = false, e3 = true, t1 = true, t2 = true, t3 = true;
  const double kLevel = has("k2") ? std::pow(10.0, -4 / 20.0) : has("k1") ? std::pow(10.0, -2 / 20.0) : 1.0;
  const bool pRatios = has("+p"), bBass = has("+b");
  const bool soloDry = has("solo=dry"), soloBoard = has("solo=board"), soloHalo = has("solo=halo");
  const double shareFix = -1;
  std::vector<Note> notes;
  struct Pedal { double t; bool down; }; std::vector<Pedal> pedals;
  { std::ifstream in(argv[5]); std::string line;
    while (std::getline(in, line)) {
      std::istringstream ls(line); std::string first; if (!(ls >> first)) continue;
      if (first == "pedal") { Pedal p; int d; ls >> p.t >> d; p.down = d != 0; pedals.push_back(p); }
      else { Note n; n.on = std::atof(first.c_str()); ls >> n.len >> n.key >> n.vel; notes.push_back(n); }
    } }
  const bool sym = has("+s"), vmap = has("+v"), restrike = has("+re"), stretch = has("+st");
  piano6::PedalBank bank(fs); bank.gain = 1.0;
  auto seSpeed = [](int key, int vel) {
    const double cap = 6.25 + 1.5 * std::clamp((key - 36) / 48.0, 0.0, 1.0);
    return std::min(cap, std::pow(2.0, (vel - 52) / 25.0));
  };
  std::size_t nextPedal = 0; bool pedal = false, pedalWas = false;
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double g; };
  std::vector<Live> live;
  piano4::Board4 board(fs, true, true), knockBoard(fs, true, true);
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
          same->v->restrike(n.vel / 127.0, vmap ? seSpeed(n.key, n.vel) : piano2::hammerSpeedFit(n.vel / 127.0));
          same->idx = static_cast<int>(next); next++; changed = true; continue;
        }
      }
      Live l; l.idx = static_cast<int>(next);
      l.v = std::make_unique<piano2::Voice>();
      l.v->topT60 = 1.5; l.v->rigaudB = true; l.v->topHard = 1.5; l.v->topLight = 1.0; l.v->bensa = true;
      if (t3) l.v->bensaShare = shareFix > 0 ? shareFix : piano5::shareOf(n.key);
      l.v->bensaHeard = pRatios;
      if (vmap) l.v->speedOverride = seSpeed(n.key, n.vel);
      if (stretch) l.v->tuneCents = piano6::stretchCents(n.key);
      l.v->start(n.key, n.vel / 127.0, fs, piano2::Hammer::Fit, false);
      l.g = std::pow(10.0, piano4::trimDb(n.key) / 20);
      live.push_back(std::move(l)); next++; changed = true;
    }
    double mono = 0, kn = 0, fin = 0;
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      if (t >= n.on + n.len && !pedal) l.v->release();
      mono += l.g * l.v->step();
      // Round 4 left the blow untrimmed; t1 trims it with the strings (and k3, k6 add to it).
      const double F = l.v->hammerF * (t1 ? l.g * kLevel : 1.0);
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
      double kl, kr; board.step(0.7071 * mono, bl, br); knockBoard.step(kn, kl, kr);
      knockM = 0.5 * (kl + kr); M = 0.5 * (bl + br) + knockM; S = 0.5 * (bl - br);
    } else {
      board.step(0.7071 * mono + kn, bl, br); M = 0.5 * (bl + br); S = 0.5 * (bl - br);
    }
    const double dryPart = dryG * dry, framePart = fr.step(fin);
    const double haloPart = (t2 ? hk.step(0.5 * (bl + br)) : hl.step(0.5 * (bl + br))) + (sym ? bank.step(0.5 * (bl + br) + knockM) : 0.0);
    const double boardM = M;
    M += dryPart + framePart + haloPart;
    if (bound) { bound->read(M, S); S = bound->side(board); }   // with e3 the knock's board has no S to bound
    // The diagnostic solos: one part, everything else silent (the bound still reads the whole).
    if (soloDry) { M = dryPart; S = 0; }
    else if (soloBoard) { M = boardM + framePart; }
    else if (soloHalo) { M = haloPart; S = 0; }
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>((M + S) * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>((M - S) * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
