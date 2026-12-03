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
"""
import collections, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = os.path.join(HERE, "..", "..", "include", "scope", "schema.h")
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


def main():
    want = header_for(page_fields())
    if "--check" in sys.argv:
        have = open(HEADER, encoding="utf-8").read() if os.path.exists(HEADER) else ""
        print("current" if have == want else "stale")
        sys.exit(0 if have == want else 1)
    with open(HEADER, "w", encoding="utf-8", newline="\n") as f:
        f.write(want)
    print("wrote %s" % os.path.normpath(HEADER))


if __name__ == "__main__":
    main()
