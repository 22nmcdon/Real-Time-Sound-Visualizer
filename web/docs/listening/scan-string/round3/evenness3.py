"""Round 3's evenness check: round 2's evenness.py (round 1's open-loop ladder) for the round-3 laws, kept
apart from round 2's record.   python3 round3/evenness3.py   -> round3/openloop3.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "round2")); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import evenness  # builds openloop against the current sstring.h
from openloop import ladder

if __name__ == "__main__":
    res = {law: {s: ladder(s, law) for s in ["sine", "saw", "pad", "crossed"]}
           for law in ["even", "slow", "spread", "wander", "drift", "slow15", "spread15", "wander15", "drift15"]}
    json.dump(res, open(os.path.join(HERE, "openloop3.json"), "w"))
    for law, r in res.items():
        for s, v in r.items(): print(law.ljust(9), s.ljust(8), "smallest %6.1f largest %6.1f spread %5.1f" % (min(v), max(v), max(v) - min(v)))
