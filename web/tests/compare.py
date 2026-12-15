"""Comparisons that cannot be fooled by a NaN or a short answer.

Python's max() keeps what it has when the next value is NaN, because every
comparison with NaN is false: `worst = max(worst, abs(a - b))` with a NaN
difference leaves worst where it was, and a page that answers NaN for every
sample passes `worst < 1e-9` (or `worst == 0`). A NaN that comes first is kept
instead and then hides every later difference. zip() stops at the shorter of
its two, so an answer of three samples where 4800 were asked for is judged on
three. The review of 10 Dec found both across the web suites; the core's own
worst() (core/tests/core_tests.py) was mended for exactly this on 16 Nov, and
this is the same rule for the page's suites:

- NaN against a number is infinitely wrong; NaN against NaN is the same.
- Two sequences of different lengths are infinitely apart.
- A peak, or any one-sided measure of an answer, is NaN when a value in it is
  NaN, so that it fails a check whichever way the check points: NaN < x,
  NaN > x and NaN == x are all false. A difference is infinite rather than NaN
  because the reviewer asked for it, and because a check that wants a
  difference large (a null) is not passed by a NaN on the other side of it -
  the main check beside it fails first.

JavaScript's Math.max() is not affected: it returns NaN when any argument is
NaN, and so do numpy's max() and np.abs(). Only the Python builtins are, and
they are what this replaces.
"""
import math

INF = float("inf")


def _nan(x):
    return isinstance(x, float) and math.isnan(x)


def _num(x):
    # None, a string or a dict where a number was asked for is an answer that
    # did not come: as wrong as a NaN.
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return float("nan")
    return float(x)


def apart(x, y):
    """|x - y|, with NaN against a number infinite and NaN against NaN nought."""
    x, y = _num(x), _num(y)
    if x == y: return 0.0
    if math.isnan(x) and math.isnan(y): return 0.0
    if math.isnan(x) or math.isnan(y): return INF
    return abs(x - y)


def worse(so_far, d):
    """The running worst: max(so_far, d), with a NaN in either infinite."""
    so_far, d = _num(so_far), _num(d)
    if math.isnan(so_far) or math.isnan(d): return INF
    return d if d > so_far else so_far


def worst(a, b, rel=False):
    """The largest |a[i] - b[i]|, over two sequences of the same length.

    A length mismatch is infinite. With rel, each difference is over |b[i]|,
    and a nought in b against anything but nought is infinite."""
    a, b = list(a), list(b)
    if len(a) != len(b): return INF
    out = 0.0
    for x, y in zip(a, b):
        d = apart(x, y)
        if rel and d:
            y = abs(_num(y))
            d = d / y if y else INF
        out = worse(out, d)
    return out


def most(values, default=0.0):
    """max() of numbers, NaN if any is NaN (or not a number), so that it fails
    a check whichever way the check compares it."""
    out = None
    for v in values:
        v = _num(v)
        if math.isnan(v): return float("nan")
        if out is None or v > out: out = v
    return default if out is None else out


def least(values, default=0.0):
    """min() of numbers, NaN if any is NaN; see most()."""
    out = None
    for v in values:
        v = _num(v)
        if math.isnan(v): return float("nan")
        if out is None or v < out: out = v
    return default if out is None else out


def peak(values, default=0.0):
    """The largest |v|, NaN if any is NaN."""
    return most((abs(_num(v)) for v in values), default)


def pairs(a, b):
    """zip() that refuses two lengths: a short answer is a failure, not a
    shorter comparison. Raises ValueError, which ends the suite red."""
    return zip(a, b, strict=True)


def _self_test():
    # The helper's null: each of these is a wrong answer the old idiom passed.
    nan = float("nan")
    bad = []
    def want(name, ok):
        if not ok: bad.append(name)
    want("worst([nan],[0]) fails a tolerance", not (worst([nan], [0]) < 1e-9))
    want("worst([1],[1,2]) fails a tolerance", not (worst([1], [1, 2]) < 1e-9))
    want("a NaN after a number is not dropped", worst([1, nan], [1, 2]) == INF)
    want("a NaN before a number does not hide it", worst([nan, 5], [0, 0]) == INF)
    want("worse() keeps a NaN difference", worse(0.0, nan) == INF and worse(nan, 0.0) == INF)
    want("None where a number was asked is wrong", worst([None], [0]) == INF)
    want("NaN against NaN is the same", worst([nan], [nan]) == 0)
    want("equal answers are nought apart", worst([1, 2.5], [1, 2.5]) == 0)
    want("the difference itself", worst([1, 2], [1, 2.25]) == 0.25)
    want("relative to the second", worst([2], [4], rel=True) == 0.5)
    want("a peak with a NaN fails both ways", not (peak([0, nan]) < 1) and not (peak([0, nan]) > 0.5))
    want("most and least", most([1, 3, 2]) == 3 and least([1, 3, 2]) == 1)
    try:
        list(pairs([1], [1, 2])); want("pairs refuses two lengths", False)
    except ValueError:
        pass
    # And the idiom this replaces, to show the test can tell: it passes both.
    old = 0.0
    for x, y in zip([nan], [0]): old = max(old, abs(x - y))
    want("(the old idiom passes an all-NaN answer, which is why)", old == 0)
    return bad


if __name__ == "__main__":
    import sys
    bad = _self_test()
    for b in bad: print("  FAIL  " + b)
    print("  PASS  compare.py's own checks" if not bad else "")
    sys.exit(1 if bad else 0)
