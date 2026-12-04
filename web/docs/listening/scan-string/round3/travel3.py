"""Each round-3 law closed loop at every 5% on the four sounds, one realisation a step: motion, tremolo and
regularity along the travel, and whether the loop pulls any step back into a regular swing.
    python3 round3/travel3.py LAW...   -> round3/travel3.json"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import explore as E, laws

STORE = os.path.join(HERE, "travel3.json")
XS = [round(k * 0.05, 2) for k in range(21)]

if __name__ == "__main__":
    J = [(s, "%s:%g" % (n, x), laws.env(n, x)) for n in sys.argv[1:] for x in XS for s in E.SOUNDS]
    with Pool(4) as p: res = p.map(E.one, J)
    old = json.load(open(STORE)) if os.path.exists(STORE) else {}
    for r in res:
        n, x = r["name"].split(":")
        old.setdefault(n, {}).setdefault(r["sound"], {})[x] = r["hold1"]
    json.dump(old, open(STORE, "w"), default=float)
    for r in res: print(E.show(r), flush=True)
