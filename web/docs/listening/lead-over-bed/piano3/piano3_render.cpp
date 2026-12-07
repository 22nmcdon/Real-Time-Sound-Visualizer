// Round 3's pianos rendered offline: round 2's Fitted and one change at a time. Study-only.
//
//   piano3_render render MODEL RATE SECONDS NOTES OUT
//   piano3_render cost   MODEL RATE SECONDS NOTES          prints {"work": seconds}
//
// MODEL is "fit" followed by changes joined with '+', any of:
//   knock    the hammer's force also drives the board directly (the frame's path), in place of
//            round 2's laid-on knock burst, which Fitted never had and Full's sounded like a click
//   board    the dense shared board (piano3.h, 256 modes, stereo) in place of round 1's ten
//   toploss  the top's aftersound shortened, C5 down to 1.5 s at C7, and its loss filter fitted up
//            to the eighth partial rather than 4 kHz (piano2.h's topT60)
//   unison   the unison's mistuning 0.3 to 2 cents a key (piano2.h's unisonWide)
//   stretch  the top's inharmonicity by Rigaud, David and Daudet's law from middle C up
//   voiced   the top's felt hardened from C5 up, 1.5 decades an octave and a half (piano2.h's topHard)
//   wide     each key panned by its place along the bridge, A0 at -0.9 to C8 at +0.9
// e.g. "fit", "fit+board", "fit+knock+board+toploss+wide". NOTES as piano2_render's (no pedal here).
#include <chrono>
#include <cstdio>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "piano3.h"

struct Note { double on, len; int key, vel; };

int main(int argc, char** argv) {
  if (argc < 6) { std::fprintf(stderr, "see the head of piano3_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = std::atof(argv[4]);
  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };
  const bool knock = has("knock"), dense = has("board"), toploss = has("toploss"), unison = has("unison"), wide = has("wide"), stretch = has("stretch"), voiced = has("voiced");
  std::vector<Note> notes;
  { std::ifstream in(argv[5]); Note n; while (in >> n.on >> n.len >> n.key >> n.vel) notes.push_back(n); }
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double gl, gr; };
  std::vector<Live> live;
  piano::Soundboard sbL(fs), sbR(fs);
  std::unique_ptr<piano3::DenseBoard> board; if (dense) board = std::make_unique<piano3::DenseBoard>(fs);
  // The dense board's level: its power gain on white noise made one, so it stands as loud as the
  // strings' own sound, which it is heard beside (on a real piano it is all that is heard; the dry
  // stays because the strings' bridge force is what round 1 and 2 were judged on).
  double bScale = 1;
  if (board) { double e = 0; for (int i = 0; i < piano3::DenseBoard::N; i++) {
      const double r2 = board->pr[i] * board->pr[i] + board->pi[i] * board->pi[i];
      e += 0.5 * (board->gl[i] * board->gl[i] + board->gr[i] * board->gr[i]) / (1 - r2) / 2; }
    bScale = 1 / std::sqrt(e); }
  // The knock's share: the hammer's force onto the frame and board, a tenth of it as the force on
  // the bridge is counted. 0.1 first: with the dense board it put C7's attack 1.4 dB from all knock,
  // as loud as round 2's laid-on burst the owner heard as a click; 0.03 is about 10 dB under that.
  constexpr double kKnock = 0.03;
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0;
  const auto t0 = std::chrono::steady_clock::now();
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      Live l; l.idx = static_cast<int>(next);
      const double p = wide ? 0.9 * ((n.key - 21) / 87.0 * 2 - 1) : piano::panOf(n.key);
      l.gl = std::cos((p + 1) * piano::kPi / 4); l.gr = std::sin((p + 1) * piano::kPi / 4);
      l.v = std::make_unique<piano2::Voice>();
      if (toploss) l.v->topT60 = 1.5;
      l.v->unisonWide = unison; l.v->rigaudB = stretch; if (voiced) { l.v->topHard = 1.5; l.v->topLight = 1.0; }
      l.v->start(n.key, n.vel / 127.0, fs, piano2::Hammer::Fit, false);
      live.push_back(std::move(l)); next++;
    }
    double L = 0, R = 0, kn = 0, mono = 0;
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      if (t >= n.on + n.len) l.v->release();
      const double y = l.v->step();
      L += l.gl * y; R += l.gr * y; mono += y;
      if (knock) kn += kKnock * l.v->hammerF;
    }
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.v->done; }), live.end());
    if (board) {
      double bl, br; board->step(0.7071 * mono + kn, bl, br);
      L += bScale * bl; R += bScale * br;
    } else {
      // Round 1's board, as Fitted heard it; the knock into it on both sides.
      L += 0.5 * sbL.step(L + kn); R += 0.5 * sbR.step(R + kn);
    }
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>(L * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>(R * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
