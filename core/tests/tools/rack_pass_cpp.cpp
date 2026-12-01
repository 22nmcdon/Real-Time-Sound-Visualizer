// The free rack's version-17 pass (scope/setup.h's migrateRack16) on JSON read
// from a file: the page's preset library ([[section, [[name, setup, ...], ...],
// ...], ...]) with each preset's setup brought up to date, or, with --setup, one
// setup. As the page's JSON.stringify writes it (the core's own), so
// write_presets.py writes presets.h through it and core_tests.py holds the page's
// bank to the core's through it, character for character.
//
//   rack_pass_cpp LIBRARY.json        the library, each setup migrated
//   rack_pass_cpp --setup SETUP.json  one setup, migrated
//   --face before either              the other way: each setup in today's names (faceSetupOf),
//                                     for the pieces that read the bank out of presets.h

#include <cstdio>
#include <fstream>
#include <sstream>
#include <string>

#include "scope/setup.h"

int main(int argc, char** argv) {
  const bool face = argc > 1 && std::string(argv[1]) == "--face";
  if (face) { argv++; argc--; }
  const bool one = argc == 3 && std::string(argv[1]) == "--setup";
  if (argc != 2 && !one) { std::fprintf(stderr, "usage: rack_pass_cpp [--face] LIBRARY.json | --setup SETUP.json\n"); return 2; }
  std::ifstream in(argv[one ? 2 : 1]);
  std::stringstream text;
  text << in.rdbuf();
  auto parsed = scope::jsonParse(scope::utf8To16(text.str()));
  if (!parsed) { std::fprintf(stderr, "not JSON\n"); return 1; }
  scope::Json& all = *parsed;
  const auto through = [face](scope::Json& setup) {
    if (face) setup = scope::faceSetupOf(setup);
    else scope::migrateRack16(setup);
  };
  if (one) through(all);
  else
    for (auto& section : all.a)
      for (auto& preset : section.a[1].a) through(preset.a[1]);
  std::printf("%s\n", scope::utf16To8(scope::jsonStringify(all)).c_str());
  return 0;
}
