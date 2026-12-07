// Round 4's pianos rendered offline. Study-only.
//
//   piano4_render render MODEL RATE SECONDS NOTES OUT
//   piano4_render cost   MODEL RATE SECONDS NOTES          prints {"work": seconds}
//
// MODEL is "base" (round 3's best, centred: Fitted with the force knock, the dense board, the top dying
// sooner, its stretch and its voicing, every key in the middle) followed by changes joined with '+':
//   rad     (a) the board's outputs weighted by its radiation efficiency, a 90 Hz high pass on the
//           strings' own path, and the per-key level trim (trim_table.h); "rad-notrim" without the trim
//   bensa   (b) the top's loss per partial from Bensa et al. (piano2.h's bensa)
//   frame   (c) the hammer's force into the board by a frame share rising from C5, and the frame and
//           keybed bank (piano4.h's Frame)
//   halo    (d) the undamped treble's halo, G#6 to C8 (piano4.h's Halo), driven by the board
//   ms      (e) the board heard as mid and side: L = M + S, R = M - S
// NOTES is a line a note, "onset length key velocity".
#include <chrono>
#include <cstdio>
#include <fstream>
#include <memory>
#include <string>
#include "piano4.h"
#include "trim_table.h"

struct Note { double on, len; int key, vel; };

// A second-order Butterworth high pass (RBJ), for the strings' own path.
struct HP2 { double b0, b1, b2, a1, a2, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  HP2(double fs, double f) { const double w = 2 * piano::kPi * f / fs, al = std::sin(w) / (2 * 0.7071), c = std::cos(w), a0 = 1 + al;
    b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = (1 + c) / 2 / a0; a1 = -2 * c / a0; a2 = (1 - al) / a0; }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };

int main(int argc, char** argv) {
  if (argc < 6) { std::fprintf(stderr, "see the head of piano4_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = std::atof(argv[4]);
  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };
  const bool rad = has("rad"), trim = rad && !has("notrim"), bensa = has("bensa"), frame = has("frame"), halo = has("halo"), ms = has("ms");
  std::vector<Note> notes;
  { std::ifstream in(argv[5]); Note n; while (in >> n.on >> n.len >> n.key >> n.vel) notes.push_back(n); }
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double g; };
  std::vector<Live> live;
  piano4::Board4 board(fs, rad, ms);
  piano4::Frame fr(fs); piano4::Halo hl(fs);
  HP2 hpDry(fs, 90.0);
  // Round 3's knock: 0.03 of the hammer's force into the board, every key. The frame share (c) adds to
  // it from C5, rising to 0.15 more at C8, and feeds the frame and keybed bank a fiftieth of the force.
  constexpr double kKnock = 0.03, kFrameShare = 0.15, kFrameBank = 0.02;
  // The halo's coupling. 0.02 first; it slowed C7's own fundamental from Bensa's rate to 55 dB/s in the best,
  // since the struck key's own halo strings ring with it, and 0.005 lets it back to 60 (0.002, 70).
  hl.gain = 0.005;
  const double dryG = std::cos(piano::kPi / 4);   // the middle, as panOf(60) put round 3's middle C
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0;
  const auto t0 = std::chrono::steady_clock::now();
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      Live l; l.idx = static_cast<int>(next);
      l.v = std::make_unique<piano2::Voice>();
      l.v->topT60 = 1.5; l.v->rigaudB = true; l.v->topHard = 1.5; l.v->topLight = 1.0; l.v->bensa = bensa;
      l.v->start(n.key, n.vel / 127.0, fs, piano2::Hammer::Fit, false);
      l.g = trim ? std::pow(10.0, piano4::trimDb(n.key) / 20) : 1.0;
      live.push_back(std::move(l)); next++;
    }
    double mono = 0, kn = 0, fin = 0;
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      if (t >= n.on + n.len) l.v->release();
      mono += l.g * l.v->step();
      // The trim is the strings' radiated level; the hammer's blow on the frame is not trimmed with it.
      const double F = l.v->hammerF;
      kn += kKnock * F;
      if (frame) { const double share = std::clamp((l.v->key - 72) / 36.0, 0.0, 1.0); kn += kFrameShare * share * F; fin += kFrameBank * F; }
    }
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.v->done; }), live.end());
    const double dry = rad ? hpDry.step(mono) : mono;
    double bl, br; board.step(0.7071 * mono + kn, bl, br);
    double L = dryG * dry + bl, R = dryG * dry + br;
    if (frame) { const double y = fr.step(fin); L += y; R += y; }
    if (halo) { const double y = hl.step(0.5 * (bl + br)); L += y; R += y; }
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>(L * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>(R * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
