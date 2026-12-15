// Two instruments in one process, each with two further Delays (10 Dec, the
// review's A1): whether each finds its own banks, as two plugin instances in
// one host must.
//
//   rackstore_cpp own      each warmed as the plugin warms it now, into its own store (Instrument::warmRack)
//   rackstore_cpp shared   each warmed into the process's store (the free scope::warmRack), as the plugin did
//
// The plugin warms on its message thread and never on the audio thread
// (warmsItself false), then prepares, which loads the setup and sets the
// rack's order; a further module that finds no bank waits, playing nothing.
// Until 10 Dec the store was the process's, and warming stopped once it held
// as many banks as asked, so the second instance warmed nothing and the first
// took them all. One line: each instrument's Delays waiting for a bank, and
// how loud each one's further Delays are, as the most its heard pair moves
// once the dry note has gone (the echoes alone).
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "scope/instrument.h"
#include "scope/presets.h"

int main(int argc, char** argv) {
  const std::string how = argc > 1 ? argv[1] : "own";
  const double rate = 48000;
  const int block = 256;
  scope::Json setup = scope::baseSetup();
  // Only the further Delays echo: the first-made's Mix at nought, dl2's and dl3's at full, a long time apart from the note.
  setup.set("rack", scope::Json::string(std::string_view("pl1 sp1 eq1 ph1 ch1 dl1 dl2 dl3 rv1")));
  setup.set("dl2.mix", scope::Json::number(100));
  setup.set("dl3.mix", scope::Json::number(100));
  setup.set("dl2.ms", scope::Json::number(300));
  setup.set("dl3.ms", scope::Json::number(450));
  setup.set("rel", scope::Json::number(20));
  scope::Instrument a, b;
  for (auto* ins : { &a, &b }) {
    ins->warmsItself = false;
    if (how == "own") ins->warmRack(rate, setup); else scope::warmRack(rate, setup);
  }
  // Prepared one after the other, as a host opens two instances: the second's order is set after the first has taken its banks.
  for (auto* ins : { &a, &b }) ins->prepare(rate, block, setup);
  std::vector<float> l(block), r(block);
  for (auto* ins : { &a, &b }) {
    const std::uint8_t on[3] = { 0x90, 60, 100 }, off[3] = { 0x80, 60, 0 };
    std::vector<scope::Instrument::Event> ev { { 0, on, 3 } };
    double echo = 0;
    for (int k = 0; k < static_cast<int>(1.5 * rate / block); k++) {
      if (k == static_cast<int>(0.1 * rate / block)) ev.push_back({ 0, off, 3 });
      ins->block(l.data(), r.data(), block, ev.data(), ev.size(), nullptr, nullptr, 0);
      ev.clear();
      // The note is let go at 0.1 s with a 20 ms release: from 0.2 s on, what is heard is the echoes.
      if (k * block > 0.2 * rate) for (int i = 0; i < block; i++) echo = std::fmax(echo, std::fabs(l[i]) + std::fabs(r[i]));
    }
    std::printf("%d %.6f ", ins->generator().rackWanting(scope::kRackDelay), echo);
  }
  std::printf("\n");
  return 0;
}
