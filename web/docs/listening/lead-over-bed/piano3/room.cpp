// A stereo float32 file through the instrument's own Reverb (scope/plane.h's Rack, untouched), at
// the setting given, and nothing else of the rack: round 3's "the model in the room" clip. Study-only.
//
//   room IN OUT RATE MIX [SIZE TONE PRE_MS SPREAD]       MIX 0..1, as the setup's rv1.mix / 100
#include <cstdio>
#include <cstdlib>
#include <vector>
#include "scope/plane.h"

int main(int argc, char** argv) {
  if (argc < 5) { std::fprintf(stderr, "room IN OUT RATE MIX [SIZE TONE PRE_MS SPREAD]\n"); return 2; }
  const double rate = std::atof(argv[3]);
  std::FILE* f = std::fopen(argv[1], "rb"); std::vector<float> in;
  float buf[4096]; std::size_t n;
  while ((n = std::fread(buf, sizeof(float), 4096, f)) > 0) in.insert(in.end(), buf, buf + n);
  std::fclose(f);
  scope::Rack rack(rate);
  scope::PlaneTone t;
  t.reverbMix = std::atof(argv[4]);
  if (argc > 5) t.reverbSize = std::atof(argv[5]);
  if (argc > 6) t.reverbTone = std::atof(argv[6]);
  if (argc > 7) t.reverbPreMs = std::atof(argv[7]);
  if (argc > 8) t.reverbSpread = std::atof(argv[8]);
  scope::RackRouted routed{};
  rack.setup(t, routed);
  std::vector<float> out(in.size());
  // As the instrument runs it: setup once, then the rack's parameters ticked a block at a time.
  const int block = 128;
  for (std::size_t i = 0; i + 1 < in.size(); i += 2) {
    if ((i / 2) % block == 0) rack.tick(t, scope::PlanePushes{}, block / rate);
    rack.step(scope::Rack::A, in[i], in[i + 1]);
    out[i] = static_cast<float>(rack.x); out[i + 1] = static_cast<float>(rack.y);
  }
  f = std::fopen(argv[2], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
