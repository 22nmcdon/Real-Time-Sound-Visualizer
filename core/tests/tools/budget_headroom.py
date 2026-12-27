"""The heavy rack's headroom on real hardware: one command, PASS or FAIL (20 Dec).

    python3 core/tests/tools/budget_headroom.py [RUNS]

Builds budget_cpp natively from core/ and holds the governor to where this
computer's own timings say the budget runs out, as budget.py's heavy-rack clause
did until 20 Dec: the heavy rack in two hands (a three-copy saw in Poly with
Space, EQ, Phaser, Chorus, two Delays and Reverb), the chord grown a note a hand
at a time; the governor's first step down against the note at which the rack's
measured cost (each case's best over eleven rounds, in the Plane's units) plus
what the governor asks of the voices passes 350. The governor may step down a
note or two early, never later: later is a dropout.

That clause left the core's tests because the cloud machines they run on change
speed by half from second to second and by a third from hour to hour, so its
measure moved by more than a note (web/README.md, "The budget check inside a full
core run"). On a computer whose speed holds it is a measure, so it is run here:
plugin/MAC.md's Logic checklist, step 10, on the Mac and later the Raspberry Pi 5.
It measures RUNS times (five if not given) and judges the median, printing every
run so a spread can be seen; a spread of more than a note between runs means
the computer was busy, and is said.

PIECES_INCLUDE=DIR judges a copy of the core instead (as the pieces do), which is
how its null is shown: a governor thinning against 372 rather than 350 FAILs.
Exit status 0 on PASS, 1 on FAIL.
"""
import json, os, statistics, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget_standin as T
from pieces import budget as B

FOUR = ("base", "plane2x", "heavybare", "heavy")


def measure():
    """One run: the heavy rack's cost over the bare hands, in the Plane's units, each case at its best over the rounds."""
    best = {}
    for r in range(B.ROUNDS):
        order = FOUR[r % 4:] + FOUR[:r % 4]
        for n in (order if r % 2 == 0 else order[::-1]):
            best[n] = min(best.get(n, 1e300), T.go(T.rack_script(T.rack_cases[n], ["time 3"])).times[0])
    return 60 * (best["heavy"] - best["heavybare"]) / max(1e-9, best["plane2x"] - best["base"])


def first_given(script_of):
    for n in range(1, 13):
        if B.thinned(T.go(script_of(n)).budgets[0]): return n
    return 13


if __name__ == "__main__":
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    voices = [T.go(["code " + json.dumps(T.bare)] + T.hands(n, True) + ["run 128"] * 4 + ["budget"]).budgets[0]["units"] for n in range(1, 13)]
    gov = first_given(lambda n: ["code " + json.dumps(T.heavy)] + T.hands(n, True) + ["run 128"] * 4 + ["budget"])
    runs_out = lambda cost: next((n for n in range(1, 13) if voices[n - 1] + cost > 350), 13)
    costs = []
    for k in range(runs):
        costs.append(measure())
        print("run %d: the heavy rack measures %.1f; the budget runs out at %d notes a hand" % (k + 1, costs[-1], runs_out(costs[-1])), flush=True)
    cost = statistics.median(costs)
    meas = runs_out(cost)
    print("the governor first steps down at %d notes a hand; the median measure, %.1f, runs the budget out at %d" % (gov, cost, meas))
    if len({runs_out(c) for c in costs}) > 1:
        print("note: the runs disagree on the note (%s); this computer's speed moved while it was measured, so close what else is running and run it again"
              % sorted({runs_out(c) for c in costs}))
    ok = meas - 2 <= gov <= meas
    print(("PASS" if ok else "FAIL") + ": the governor steps down no later than this computer's measure says it must, and at most two notes a hand early"
          + ("" if ok else " (measure %d, governor %d)" % (meas, gov)))
    sys.exit(0 if ok else 1)
