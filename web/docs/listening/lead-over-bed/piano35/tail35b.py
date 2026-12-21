"""Round 35, after the owner's answers: the pedalled chord's tail with String only, each card of the set the owner heard as worst
added to the base alone and then one after another (tail35.py's measure and its null).

    python3 web/docs/listening/lead-over-bed/piano35/tail35b.py
"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); sys.argv = ["x"]
import numpy as np, tail35 as T; M = T.M
from multiprocessing import Pool
B = "24=2,28=2,39=2,40=2"
CARDS = [("hammer 49=1", "49=1"), ("dispersion 50=1", "50=1"), ("stretch 50=2", "50=2"), ("unisons 50=3", "50=3"), ("trims 34 51=1", "51=1"), ("strike 52=2", "52=2")]
def run(a):
    lab, sw = a; x = M.run(M.MODEL, T.CH, 3.3, sw); L, R = x[:, 0], x[:, 1]; return lab, T.flux(0.5 * (L + R)), T.flux(L - R)
cases = [("string only, base", B + ",15=1")] + [("string only + " + l, B + ",15=1," + s) for l, s in CARDS]
cum = B + ",15=1"; 
for l, s in CARDS:
    if s.startswith("50=") and "50=" in cum: cum = ",".join(p for p in cum.split(",") if not p.startswith("50="))
    cum += "," + s; cases.append(("string only, cumulative to " + l, cum))
cases += [("whole, owner's set", B + ",49=1,50=3,51=1,52=2")]
if __name__ == "__main__":
 with Pool(4) as p:
    for lab, m, s in p.map(run, cases): print("%-46s mono %.2f  side %.2f" % (lab, m, s), flush=True)
