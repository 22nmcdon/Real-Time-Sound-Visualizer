"""Round 37: the board's knock mapped across the keyboard - for every key, what the board's modes beside its fundamental give its attack.

    python3 web/docs/listening/lead-over-bed/piano37/knockmap37.py     # knockmap37.json

knock37.py found C5's attack carrying a burst from the mode 42 cents above its fundamental, within 4-6 dB of the note at 8-16 ms. Here
every key from C3 to C7 at v80, String only: the note as it is, less the note with every board mode within 6 per cent of its fundamental
moved 6 per cent further from it (switches 59 and 58), the difference's power against the note's own in 2 ms windows (knock37's
reading): its strongest over 2-32 ms (the knock), when, and the same over 64-128 ms (what the modes give the sustained note), and the
board modes that were within 6 per cent, with their loss factors. A key whose knock stands well over its sustain has a burst at the
strike that then goes: the owner's wood block.
Null: knock37's (a note less itself reads nothing).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano33")); sys.path.insert(0, os.path.join(LOB, "piano36"))
import measure33 as M, ringmap36 as RM
B = "24=2,28=2,39=2,40=2"
def prof(y, z):
    on = int(np.argmax(np.abs(y) > 0.01 * np.abs(y).max())); d = (y - z)[on:]; y = y[on:]
    r = lambda x, a: np.mean(x[int(a * M.FS / 1000):int((a + 2) * M.FS / 1000)] ** 2)
    return np.array([10 * np.log10(r(d, a) / r(y, a) + 1e-30) for a in range(0, 128, 2)])
def one(k):
    f0 = M.hz(k); ln = ["0.1 0.6 %d 80\n" % k]
    p = prof(M.run(M.MODEL, ln, 0.35, B + ",15=1").mean(1), M.run(M.MODEL, ln, 0.35, B + ",15=1,59=%.3f,58=6" % f0).mean(1))
    early = p[1:16]; j = int(np.argmax(early)); near = [(round(float(f), 1), round(float(e) * 100, 2)) for f, e in zip(RM.MF, RM.ME) if abs(f / f0 - 1) < 0.06]
    return M.nm(k), {"knock_db": float(early[j]), "knock_ms": 2 * (j + 1), "sustain_db": float(np.mean(p[32:64])), "modes_within_6pc": near}
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: R = dict(p.map(one, range(48, 97)))
    for n, r in R.items():
        flag = " <-- knock" if r["knock_db"] > -10 and r["knock_db"] > r["sustain_db"] + 3 else ""
        print("%-4s knock %+6.1f dB at %2d ms, sustain %+6.1f dB; modes within 6%%: %s%s" % (n, r["knock_db"], r["knock_ms"], r["sustain_db"], r["modes_within_6pc"], flag))
    json.dump(R, open(os.path.join(HERE, "knockmap37.json"), "w"), indent=1)
