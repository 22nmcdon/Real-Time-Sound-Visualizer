#!/usr/bin/env python3
"""Every comparison in the web suites that a NaN or a short answer can pass.

compare.py says why: Python's max() and min() drop a NaN that is not first,
and zip() judges the shorter of two answers. This finds them mechanically, by
the suites' syntax rather than by reading, because the review of 10 Dec found
34 suites by reading and a grep found more:

- a builtin max() or min() whose arguments take a difference or an abs() - an
  accumulation of how far apart two things are, or of how loud one is;
- a zip() of two or more sequences without strict=True, unless it pairs a
  sequence with a slice of itself (zip(x, x[1:]) is one answer, and cannot be
  short against itself);
- in the JavaScript the suites send the page, `if (d > worst) worst = d`,
  which drops a NaN as Python's max() does (Math.max() does not).

A clamp - max(0.0, x), min(1.0, x) - is not counted, though it drops a NaN
the same way: it bounds a value rather than judging it, and finding the clamps
that bound a page's answer is a later batch's.

A site that is right as it stands says why on its line, after `# compare:`
(`// compare:` in the JavaScript).
Run with --list to print every site, marked or not.
"""
import ast, os, re, sys, warnings
warnings.simplefilter("ignore", SyntaxWarning)

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"compare.py", "comparelint.py", "run.py"}
JS_GREATER = re.compile(r"if\s*\(\s*([\w.]+)\s*>\s*(\w+)\s*\)\s*\{?\s*\2\s*=\s*\1\b")


def _takes_difference(node):
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "abs": return True
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Sub): return True
    return False


def _base(node):
    while isinstance(node, (ast.Subscript, ast.Attribute)): node = node.value
    return ast.dump(node)


def _self_pair(args):
    # zip(x, x[1:]), zip(x[:-1], x[1:]): one sequence against itself.
    return len(args) == 2 and _base(args[0]) == _base(args[1]) and (
        isinstance(args[0], ast.Subscript) or isinstance(args[1], ast.Subscript))


def sites(path):
    src = open(path).read()
    lines = src.splitlines()
    out = []
    tree = ast.parse(src, path)
    # worst = max(worst, d): an accumulation, whatever d is.
    accumulating = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) \
                and n.value.func.id in ("max", "min"):
            names = {t.id for t in n.targets if isinstance(t, ast.Name)}
            if any(isinstance(a, ast.Name) and a.id in names for a in n.value.args): accumulating.add(id(n.value))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            clamp = any(isinstance(a, ast.Constant) or (isinstance(a, ast.UnaryOp) and isinstance(a.operand, ast.Constant))
                        for a in n.args)
            if n.func.id in ("max", "min") and not clamp and (any(_takes_difference(a) for a in n.args) or id(n) in accumulating):
                out.append((n.lineno, "%s() over differences" % n.func.id))
            elif n.func.id == "zip" and len(n.args) >= 2 and not any(k.arg == "strict" for k in n.keywords) \
                    and not _self_pair(n.args):
                out.append((n.lineno, "zip() without strict"))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and "\n" in n.value:
            for k, line in enumerate(n.value.splitlines()):
                if JS_GREATER.search(line):
                    out.append((n.lineno + k, "JavaScript `if (d > worst) worst = d`"))
    seen, res = set(), []
    for ln, what in sorted(out):
        if (ln, what) in seen: continue
        seen.add((ln, what))
        text = lines[ln - 1] if ln <= len(lines) else ""
        res.append((ln, what, "# compare:" in text or "// compare:" in text, text.strip()))
    return res


def main(argv):
    listing = "--list" in argv
    files = sorted(f for f in os.listdir(HERE) if f.endswith(".py") and f not in SKIP)
    open_sites, marked = [], 0
    for f in files:
        for ln, what, ok, text in sites(os.path.join(HERE, f)):
            if ok: marked += 1
            else: open_sites.append((f, ln, what, text))
            if listing: print("%s%s:%d  %s   %s" % ("  ok  " if ok else "      ", f, ln, what, text[:120]))
    suites = sorted({s[0] for s in open_sites})
    print("\n%d sites a NaN or a short answer can pass, in %d files; %d marked as right" % (len(open_sites), len(suites), marked))
    if not listing:
        for f, ln, what, text in open_sites:
            print("  FAIL  %s:%d  %s   %s" % (f, ln, what, text[:100]))
    return 1 if open_sites else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
