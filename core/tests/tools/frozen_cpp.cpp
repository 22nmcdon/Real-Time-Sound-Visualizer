// The frozen defaults (A3, 16 Dec): core/include/scope/defaults_frozen.h and
// migrateSetup's use of it.
//
//   frozen_cpp today          the versions frozen, and whether this version's
//                             row is today's defaults, field for field and
//                             parameter for parameter
//   frozen_cpp decode CODE... each code decoded, one line of JSON each
//
// core_tests.py runs `decode` on a core whose setup version has been stepped
// and one default changed (a mutant), so a code from the version before is
// seen to keep the default it was written under.
#include <cstdio>
#include <string>

#include "scope/setup.h"

using namespace scope;

static int today() {
  std::string versions;
  for (const auto& [v, row] : frozenDefaults().o) versions += (versions.empty() ? "" : ",") + utf16To8(v);
  const Json* now = frozenDefaultsAt(kSetupVersion);
  std::string differ;
  if (!now) differ = "missing";
  else {
    const Json* fields = now->get("fields");
    // Every field the table gives a default, and nothing else.
    for (const auto& [key, d] : setupDefaults().o) {
      const Json* f = fields->get(key);
      if (!f || !strictEquals(*f, d)) differ += " " + utf16To8(key);
    }
    for (const auto& [key, d] : fields->o)
      if (!setupDefaults().get(key)) differ += " " + utf16To8(key);
    const Json* rack = now->get("rack");
    std::size_t types = 0;
    for (int p = 0; p < kRackPlaces; p++) {
      const Json* type = rackTypes()[static_cast<std::size_t>(p)];
      const Json* frozen = rack->get(type->get("code")->s);
      if (!frozen) { differ += " " + std::string(kRackCodes[p]); continue; }
      ++types;
      const Json* params = type->get("params");
      for (const auto& [param, row] : params->o) {
        const Json* f = frozen->get(param);
        if (!f || !strictEquals(*f, row.a[0])) differ += " " + std::string(kRackCodes[p]) + "." + utf16To8(param);
      }
      for (const auto& [param, d] : frozen->o)
        if (!params->get(param)) differ += " " + std::string(kRackCodes[p]) + "." + utf16To8(param);
    }
    if (types != rack->o.size()) differ += " types";
  }
  std::printf("version %d frozen %s\n%s\n", kSetupVersion, versions.c_str(), differ.empty() ? "agree" : ("differ" + differ).c_str());
  return 0;
}

int main(int argc, char** argv) {
  if (argc < 2) return 2;
  const std::string mode = argv[1];
  if (mode == "today") return today();
  if (mode == "decode") {
    for (int i = 2; i < argc; i++) {
      const auto d = decodeSetup(std::string_view(argv[i]));
      std::printf("%s\n", d.kind == DecodedSetup::Kind::Read ? utf16To8(jsonStringify(d.setup)).c_str() : "unread");
    }
    return 0;
  }
  return 2;
}
