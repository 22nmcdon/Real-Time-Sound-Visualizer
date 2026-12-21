"""Round 37, after the owner described the boom ("maybe 1 millisecond after the initial sound ... a hollow wood block getting hit"):
what the board's modes beside C5 add to its attack, millisecond by millisecond.

    python3 web/docs/listening/lead-over-bed/piano37/knock37.py     # knock37.json

A 5 ms window cannot tell a 536 Hz burst from C5's 523 Hz fundamental, so the modes' part is taken by subtraction: String only at v80
and v110, the note as it is less the same note with the modes at 536.2 and 560.2 Hz moved 6 per cent (switch 58), which leaves exactly
what those modes give; and, beside it, less the note with the board's loss floored at 2 per cent (switch 54, round 36's card). Each
difference's power in 2 ms windows from the onset, against the note's own in the same window (dB), for B4, C5, C#5 and D5.
Null: a note less itself reads nothing (under -200 dB).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano33")); import measure33 as M
B = "24=2,28=2,39=2,40=2"; AT = (0, 1, 2, 4, 8, 16, 32, 64)
def part(y, z):
    on = int(np.argmax(np.abs(y) > 0.01 * np.abs(y).max())); d = (y - z)[on:]; y = y[on:]
    r = lambda x, a: np.mean(x[int(a * M.FS / 1000):int((a + 2) * M.FS / 1000)] ** 2)
    return [float(10 * np.log10(r(d, a) / r(y, a) + 1e-30)) for a in AT]
def one(a):
    k, v, alt = a; ln = ["0.1 0.6 %d %d\n" % (k, v)]
    return M.nm(k), v, alt, part(M.run(M.MODEL, ln, 0.3, B + ",15=1").mean(1), M.run(M.MODEL, ln, 0.3, B + ",15=1," + alt).mean(1))
def nulls():
    y = M.run(M.MODEL, ["0.1 0.6 72 80\n"], 0.3, B + ",15=1").mean(1); r = part(y, y); assert max(r) < -200, r; return max(r)
if __name__ == "__main__":
    print("null: a note less itself, at most %.0f dB" % nulls())
    from multiprocessing import Pool
    out = {}
    with Pool(4) as p:
        for n, v, alt, l in p.map(one, [(k, v, alt) for k in (71, 72, 73, 74) for v in (80, 110) for alt in ("58=6", "54=2")]):
            out.setdefault(n, {})["v%d less %s" % (v, alt)] = dict(zip(map(str, AT), l))
            print("%-4s v%-3d less %-5s at %s ms: %s" % (n, v, alt, ",".join(map(str, AT)), " ".join("%+.0f" % x for x in l)), flush=True)
    json.dump(out, open(os.path.join(HERE, "knock37.json"), "w"), indent=1)
