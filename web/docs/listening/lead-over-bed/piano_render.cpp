// The study's piano prototypes rendered offline (piano.h): a note list in, a
// float32 stereo file out. Study-only, like piano.h.
//
//   piano_render MODEL RATE SECONDS NOTES OUT     MODEL is modal, board or guide
//
// NOTES is a line a note: onset in seconds, length in seconds, key, velocity 0-127.
// Each note pans by its key (a piano heard from the player's bench, low on the
// left), the same law for all three models so they differ only in the voice.
#include <cstdio>
#include <fstream>
#include <memory>
#include <string>
#include "piano.h"

struct Note { double on, len; int key, vel; };

int main(int argc, char** argv) {
  if (argc < 6) { std::fprintf(stderr, "piano_render MODEL RATE SECONDS NOTES OUT\n"); return 2; }
  const std::string model = argv[1];
  const double fs = std::atof(argv[2]), secs = std::atof(argv[3]);
  std::vector<Note> notes; { std::ifstream in(argv[4]); Note n; while (in >> n.on >> n.len >> n.key >> n.vel) notes.push_back(n); }
  const bool guide = model == "guide", board = model == "board" || guide;
  struct Live { int idx; std::unique_ptr<piano::ModalVoice> m; std::unique_ptr<piano::GuideVoice> g; double gl, gr; };
  std::vector<Live> live;
  piano::Soundboard sbL(fs), sbR(fs);
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0;
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      Live l; l.idx = static_cast<int>(next);
      const double v = n.vel / 127.0, p = piano::panOf(n.key);
      l.gl = std::cos((p + 1) * piano::kPi / 4); l.gr = std::sin((p + 1) * piano::kPi / 4);
      if (guide) { l.g = std::make_unique<piano::GuideVoice>(); l.g->start(n.key, v, fs); }
      else { l.m = std::make_unique<piano::ModalVoice>(); l.m->start(n.key, v, fs, board); }
      live.push_back(std::move(l)); next++;
    }
    double L = 0, R = 0;
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      const bool off = t >= n.on + n.len;
      double y;
      if (l.g) { if (off) l.g->release(); y = l.g->step(); }
      else { if (off) l.m->release(); y = l.m->step(); }
      L += l.gl * y; R += l.gr * y;
    }
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.g ? l.g->done : l.m->done; }), live.end());
    if (board) { L += 0.5 * sbL.step(L); R += 0.5 * sbR.step(R); }
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>(L * 0.1);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>(R * 0.1);
  }
  std::FILE* f = std::fopen(argv[5], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
