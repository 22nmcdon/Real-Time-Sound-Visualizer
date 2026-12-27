"""The heavy rack's cost against the model's, timed in races against a reference (20 Dec).

A candidate for budget.py's heavy-rack clause: the heavy rack in two hands, the
same hands bare, the model check's reference case (pieces/budget.py's
REFERENCE) and the Plane's pass at 2x with its base, all timed in turn in one
process (budget_cpp --race), a second each, in eleven rounds turned as the
check's are. Every round's totals are kept, so the ratio can be read several
ways on the same readings:

  ratio vs the reference   (heavy - bare) / reference, over the model's
                           (asked heavy - asked bare) / asked reference
  ratio vs the Plane       60 (heavy - bare) / (plane2x - base), over the
                           model's asked rack (the clause as it was, raced)

    python3 core/tests/tools/budget_ratio.py OUT.json [REPS]

Appends to OUT.json, so runs spread across a day gather in one file.
"""
import json, os, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget_standin as T
from pieces import budget as B

NAMES = ("heavy", "heavybare", "plane2x", "base")


def scripts():
    out = {n: T.rack_script(T.rack_cases[n], []) for n in NAMES}
    ref = B.CASES[B.REFERENCE]
    per = 1
    for k in range(1, 9):
        b = T.go(["gen 44100"] + B.setall(ref) + ["voices 0 " + B.chord(48, n=k), "voices 1 " + B.chord(48, n=k), "run 128", "budget"]).budgets[0]
        if B.thinned(b): break
        per = k
    out["ref"] = ["gen 44100"] + B.setall(ref) + ["voices 0 " + B.chord(48, n=per), "voices 1 " + B.chord(48, n=per), "run 4410"]
    asked = {n: T.go(s + ["budget"]).budgets[0]["units"] for n, s in out.items()}
    return out, asked


if __name__ == "__main__":
    path, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
    sc, asked = scripts()
    names = list(sc)
    files = {n: B.script_file(T.kit, sc[n]) for n in names}
    data = json.load(open(path)) if os.path.exists(path) else {"asked": asked, "runs": []}
    for _ in range(reps):
        rounds = []
        for r in range(B.ROUNDS):
            order = names[r % len(names):] + names[:r % len(names)]
            if r % 2: order = order[::-1]
            rounds.append(dict(zip(order, B.race(T.kit, [files[n] for n in order], 2))))
        data["runs"].append({"t": time.time(), "rounds": rounds})
        with open(path, "w") as f: json.dump(data, f)
        print("run %d done" % len(data["runs"]), flush=True)
