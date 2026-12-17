#!/usr/bin/env python3
"""Write web/README.md's table of suites from run.py's list, or check it.

    python3 web/tools/write_suite_table.py            # write the table
    python3 web/tools/write_suite_table.py --check    # say whether the README agrees

The suites are listed once, in `SUITES` at the top of web/tests/run.py: each
suite's name, its command, whether it is serial and why, and one line of what
it holds, which every run prints. The README's table was written by hand
beside it, and by the review of 10 Dec it named 60 of 132 suites and several
that had gone, which is what two lists kept by hand do. So the table is now
run.py's, written here between two marker comments, and `--check` (run.py's
`suites`) fails when the two differ, naming the first row that does. What it
cost: the hand-written rows said more than run.py's lines in a few places
(the hands, the ring, Enlarge); those details are in each suite's own
docstring and in the README's dated entries, where they were found.

`--check` carries its own null: it plants a table with one suite left out and
one row's words changed, and fails unless the comparison sees both.
"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
README = os.path.join(ROOT, "web", "README.md")
RUN = os.path.join(ROOT, "web", "tests", "run.py")
BEGIN = "<!-- suites: written by web/tools/write_suite_table.py from tests/run.py's SUITES; do not edit by hand -->"
END = "<!-- /suites -->"


def suites():
    spec = importlib.util.spec_from_file_location("run_suites", RUN)
    module = importlib.util.module_from_spec(spec)
    argv = sys.argv
    sys.argv = [RUN]
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = argv
    return module.SUITES


def cell(text):
    # A pipe would end the cell; a newline would end the row.
    return text.replace("|", "\\|").replace("\n", " ")


def table(rows):
    out = ["| suite | file | runs | what it holds |", "|---|---|---|---|"]
    for name, cmd, kind, blurb in rows:
        out.append("| `%s` | `%s` | %s | %s |" % (name, os.path.basename(cmd[1]), cell(kind), cell(blurb)))
    return "\n".join(out)


def block(rows):
    return BEGIN + "\n" + table(rows) + "\n" + END


def current(text):
    a, b = text.find(BEGIN), text.find(END)
    if a < 0 or b < a or text.count(BEGIN) != 1 or text.count(END) != 1:
        return None
    return text[a:b + len(END)]


def first_difference(want, have):
    """The first line that differs between the wanted block and the README's, or None."""
    if have is None:
        return "the README has no table between the markers (or has two)"
    w, h = want.split("\n"), have.split("\n")
    for k in range(max(len(w), len(h))):
        a = w[k] if k < len(w) else "(nothing)"
        b = h[k] if k < len(h) else "(nothing)"
        if a != b:
            return "line %d of the table: run.py says\n    %s\n  the README says\n    %s" % (k + 1, a, b)
    return None


def main(argv):
    rows = suites()
    want = block(rows)
    text = open(README, encoding="utf-8").read()
    have = current(text)
    if "--check" not in argv:
        if have is None:
            sys.exit("web/README.md has no table between the markers to replace")
        open(README, "w", encoding="utf-8").write(text.replace(have, want))
        print("wrote %d suites into web/README.md" % len(rows))
        return 0
    bad = 0
    # The null: a table with one suite left out, and one with one row's words
    # changed, must each be seen. A comparison that passed these would pass
    # anything.
    dropped = block(rows[:len(rows) // 2] + rows[len(rows) // 2 + 1:])
    reworded = want.replace(cell(rows[0][3]), cell(rows[0][3]) + " (planted)", 1)
    for what, planted in (("a suite left out", dropped), ("a row's words changed", reworded)):
        if first_difference(want, planted) is None:
            print("  FAIL  the null: %s was not seen" % what)
            bad += 1
        else:
            print("  PASS  the null: %s is seen" % what)
    why = first_difference(want, have)
    if why:
        print("  FAIL  web/README.md's table of suites is not run.py's (run web/tools/write_suite_table.py): " + why)
        bad += 1
    else:
        print("  PASS  web/README.md's table of suites is run.py's: %d suites, each once, in its order" % len(rows))
    print("\n" + ("all suite-table checks pass" if not bad else "%d suite-table check(s) failed" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
