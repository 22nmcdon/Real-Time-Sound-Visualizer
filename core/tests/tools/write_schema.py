"""Write core/include/scope/schema.h out from the page's SETUP_FIELDS and RACK_TYPES.

Since the free rack's R1 (1 Dec) the table is the setup's as version 17 has it,
the page's SETUP_FIELDS: its face's FACE_FIELDS less every field RACK_BINDINGS
binds to an instance (those are the instances' now, read by RACK_TYPES), with
`fxOrder`'s place taken by `rack`. The page derives it; this derives it again
from the face's table and requires the two to agree, and a face row that
RACK_TYPES disagrees with is an error here, so the face's rows for the
modules cannot drift from the types while both exist (until R2).

The table is read the way the core's tests read DEFAULTS - lifted out of
web/scope.html by setup_page.mjs, and stringified as the page evaluates it -
and written in pieces of 6000 characters, as presets.h is, since the whole
may outgrow what MSVC takes in one string literal. core_tests.py holds the
compiled header to the page character for character, so a field, default or
rule changed on the page and not written out here is a failure there rather
than a drift.

    python3 core/tests/tools/write_schema.py           write it
    python3 core/tests/tools/write_schema.py --check   say whether it is current

It also writes core/include/scope/defaults_frozen.h (A3, 16 Dec): each setup
version's defaults - every field's and every rack type's parameters' - from
17 on, added once for a version and never changed after. A code stores only
what differs from the defaults, so a default changed under a version already
out would change every saved sound that relied on it; migrateSetup gives a
code from an older version its own version's defaults first. A default
changed here without stepping kSetupVersion stops this script, and the core's
tests fail until the version is stepped: the version is the promise.
"""
import collections, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = os.path.join(HERE, "..", "..", "include", "scope", "schema.h")
FROZEN = os.path.join(HERE, "..", "..", "include", "scope", "defaults_frozen.h")
SETUP_H = os.path.join(HERE, "..", "..", "include", "scope", "setup.h")
FIRST_FROZEN = 17
PIECE = 6000

TOP = """// The setup's fields: SETUP_FIELDS in web/scope.html as the page evaluates
// it - each field's default (null for layer B's, which have none: a field a
// code lacks is A's) and the rule restore reads it by. The page says what
// each rule means, beside the table; setup.h reads them the same way.
//
// Written out by core/tests/tools/write_schema.py, never by hand, and held
// to the page character for character by core/tests/core_tests.py. That is what
// it is for: the menus and ranges were written into restore.h once each,
// beside the page's, and after the kaleidoscope's removal layer B's snap
// here still offered 1 to 4 bits that the page had dropped (7 Nov).

#pragma once

namespace scope {

inline const char* const kSetupFieldsPieces[] = {
"""
MIDDLE = """};

// The rack's types (free-rack R1): RACK_TYPES as the page evaluates it - each
// type's code and its parameters, each [default, rule] in the table's grammar.
inline const char* const kRackTypesPieces[] = {
"""
BOTTOM = """};

}  // namespace scope
"""


def page_fields():
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("fields\nracktypes\nrackdefault\nfacebindings\nfacefields\n")
        path = f.name
    try:
        out = subprocess.run(["node", os.path.join(HERE, "setup_page.mjs"), path], check=True,
                             capture_output=True, text=True).stdout.strip()
    finally:
        os.unlink(path)
    lines = out.split("\n")
    if len(lines) != 5 or not lines[0].startswith("{") or ")fields\"" in out:
        sys.exit("the page's SETUP_FIELDS did not come back as JSON: %r" % out[:80])
    return lines


def core_tables(lines):
    """The core's table and RACK_TYPES, as text, from the page's five lines:
    SETUP_FIELDS, RACK_TYPES, RACK_DEFAULT, RACK_FACE_BINDINGS (the frozen RACK_BINDINGS and
    the instance fields born since) and FACE_FIELDS."""
    table = json.loads(lines[0], object_pairs_hook=collections.OrderedDict)
    types = json.loads(lines[1], object_pairs_hook=collections.OrderedDict)
    default = json.loads(lines[2])
    bindings = json.loads(lines[3])
    fields = json.loads(lines[4], object_pairs_hook=collections.OrderedDict)
    codes = {t["code"]: t for t in types.values()}
    for old, inst in bindings.items():
        code, param = inst.split(".")[0][:2], inst.split(".")[1]
        row = codes[code]["params"][param]
        if not inst.endswith(".b") and fields[old] != row:
            sys.exit("SETUP_FIELDS.%s is %r and RACK_TYPES' %s is %r" % (old, fields[old], inst, row))
    out = collections.OrderedDict()
    for key, row in fields.items():
        if key == "fxOrder": out["rack"] = [default, ["rack"]]
        elif key not in bindings: out[key] = row
    if out != table:
        sys.exit("the page's SETUP_FIELDS is not its FACE_FIELDS less the instances' fields: %r"
                 % sorted(set(out) ^ set(table))[:8])
    compact = lambda x: json.dumps(x, separators=(",", ":"), ensure_ascii=False)
    return compact(table), compact(types)


def header_for(lines):
    table, types = core_tables(lines)
    piece = lambda text, tag: "".join('  R"%s(%s)%s",\n' % (tag, text[i:i + PIECE], tag) for i in range(0, len(text), PIECE))
    return TOP + piece(table, "fields") + MIDDLE + piece(types, "rack") + BOTTOM


FROZEN_TOP = """// Each setup version's defaults, from 17 on: every field's default the table
// gives (layer B's, which have none, left out) and every rack type's
// parameters' defaults, by the type's code. A version's are added once, when
// it is the setup's version, and never changed: a code stores only what
// differs from the defaults, so a default changed under a version already
// out would silently change every saved sound that relied on it.
// migrateSetup (setup.h) gives a code from an older version its own
// version's defaults before it is read by today's.
//
// Written out by core/tests/tools/write_schema.py, never by hand. It refuses
// to change a version already here; core_tests.py fails when today's
// defaults are not kSetupVersion's here, and when a version is missing.

#pragma once

namespace scope {

inline const char* const kFrozenDefaultsPieces[] = {
"""
FROZEN_BOTTOM = """};

}  // namespace scope
"""


def setup_version(path=SETUP_H):
    import re
    m = re.search(r"constexpr int kSetupVersion = (\d+);", open(path, encoding="utf-8").read())
    return int(m.group(1))


def defaults_of(table_text, types_text):
    """A version's defaults from the core's table and RACK_TYPES, as text."""
    table = json.loads(table_text, object_pairs_hook=collections.OrderedDict)
    types = json.loads(types_text, object_pairs_hook=collections.OrderedDict)
    fields = collections.OrderedDict((k, row[0]) for k, row in table.items() if row[0] is not None)
    rack = collections.OrderedDict((t["code"], collections.OrderedDict((p, row[0]) for p, row in t["params"].items()))
                                   for t in types.values())
    return collections.OrderedDict([("fields", fields), ("rack", rack)])


def read_frozen(path=FROZEN):
    """The versions already frozen, by version (a string), in order."""
    import re
    if not os.path.exists(path): return collections.OrderedDict()
    text = "".join(re.findall(r'R"frozen\((.*?)\)frozen"', open(path, encoding="utf-8").read(), re.S))
    return json.loads(text, object_pairs_hook=collections.OrderedDict) if text else collections.OrderedDict()


def frozen_header(frozen):
    text = json.dumps(frozen, separators=(",", ":"), ensure_ascii=False)
    return FROZEN_TOP + "".join('  R"frozen(%s)frozen",\n' % text[i:i + PIECE] for i in range(0, len(text), PIECE)) + FROZEN_BOTTOM


def frozen_with_today(lines, version, frozen):
    """The frozen table with today's defaults as `version`'s - or an exit
    saying why not: a version already frozen whose defaults differ, or a
    version skipped."""
    today = defaults_of(*core_tables(lines))
    have = frozen.get(str(version))
    if have is not None and have != today:
        changed = [k for k in today["fields"] if have["fields"].get(k) != today["fields"][k]]
        changed += [k for k in have["fields"] if k not in today["fields"]]
        changed += ["%s.%s" % (c, p) for c in today["rack"] for p in today["rack"][c]
                    if have["rack"].get(c, {}).get(p) != today["rack"][c][p]]
        sys.exit("a default changed under setup version %d, whose defaults are frozen (%s): step kSetupVersion and "
                 "SETUP_VERSION, so codes saved at %d keep theirs" % (version, ", ".join(changed[:6]) or "a field gone", version))
    missing = [v for v in range(FIRST_FROZEN, version) if str(v) not in frozen]
    if missing:
        sys.exit("setup versions %s have no frozen defaults: each version is frozen while it is the setup's" % missing)
    out = collections.OrderedDict(frozen)
    out[str(version)] = today
    return out


def main():
    lines = page_fields()
    want = header_for(lines)
    want_frozen = frozen_header(frozen_with_today(lines, setup_version(), read_frozen()))
    if "--check" in sys.argv:
        have = open(HEADER, encoding="utf-8").read() if os.path.exists(HEADER) else ""
        have_frozen = open(FROZEN, encoding="utf-8").read() if os.path.exists(FROZEN) else ""
        ok = have == want and have_frozen == want_frozen
        print("current" if ok else "stale")
        sys.exit(0 if ok else 1)
    with open(HEADER, "w", encoding="utf-8", newline="\n") as f:
        f.write(want)
    with open(FROZEN, "w", encoding="utf-8", newline="\n") as f:
        f.write(want_frozen)
    print("wrote %s and %s" % (os.path.normpath(HEADER), os.path.normpath(FROZEN)))


if __name__ == "__main__":
    main()
