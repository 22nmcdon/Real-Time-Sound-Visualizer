"""Which keys drive which of the board's six points: piano7.h's Regions::place and piano8.h's nearest, in Python for
the page's diagram and words. Checked against the C++ by its own anchors (the asserts)."""
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def name(k): return "%s%d" % (NAMES[k % 12], k // 12 - 1)
def clamp(x, a, b): return max(a, min(b, x))

def place(k):
    """(a, b, t), points numbered 1 to 6 as the page does (the code's 0 to 5)."""
    if k <= 42:
        u = clamp((k - 21) / 21.0, 0, 1) * 1.2 - 0.1
        return 1, 2, clamp((u - 0.2) / 0.6, 0, 1)
    u, at = (k - 43) / 65.0, (0.1, 0.37, 0.63, 0.9)
    j = 0
    while j < 2 and u > at[j + 1]: j += 1
    return 3 + j, 4 + j, clamp((u - at[j]) / (at[j + 1] - at[j]), 0, 1)

def runs(f):
    """Consecutive keys with the same answer from f, as (first, last, answer)."""
    out = []
    for k in range(21, 109):
        v = f(k)
        if out and out[-1][2] == v: out[-1][1] = k
        else: out.append([k, k, v])
    return out

def interpolated():
    def f(k):
        a, b, t = place(k)
        return ("%d" % a) if t == 0 else ("%d" % b) if t == 1 else "%d-%d" % (a, b)
    return runs(f)

def nearest():
    def f(k):
        a, b, t = place(k)
        return "%d" % (a if t < 0.5 else b)
    return runs(f)

assert place(21) == (1, 2, 0) and place(42)[2] == 1 and place(43)[:2] == (3, 4) and place(43)[2] == 0 and place(108)[2] == 1
if __name__ == "__main__":
    for r in interpolated(): print("interp", name(r[0]), name(r[1]), r[2])
    for r in nearest(): print("nearest", name(r[0]), name(r[1]), r[2])
