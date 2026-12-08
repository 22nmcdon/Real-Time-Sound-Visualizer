"""Round 11's update, the owner's second answers (8 Dec): the thump at -20 dB, and the key noise at last.

    python3 web/docs/listening/lead-over-bed/piano11/study11d.py    # thump11d.json, audio/td*
    python3 web/docs/listening/lead-over-bed/piano11/page11.py      # index.html

The owner: Askenfelt's level "sounds closer, but let's try -20 dB", and "I honestly don't even really notice the key noise". So the
thump at -20 beside -15 (and on Askenfelt's scale), and the key noise at that thump: off, as now, 6 and 12 dB louder, each read for
how much of a note's first 100 ms it is (the noise on less the noise off, against the note) and against the core's click rule.
Kept in its own file so it cannot race study11c.py's saves into results11.json.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common11 as C11
import study10 as S10
import study7 as S7
import study11c as S11C
S10.C10 = C11
C = C11.C; FS = C11.FS

def share(on, off, ts, w=0.1):
    """What the key noise adds: the difference's energy against the note's, in the w s after each event, the mean in dB."""
    d = on - off
    return float(np.mean([10 * math.log10(S11C.e(d, t, t + w) / S11C.e(off, t, t + w)) for t in ts]))

# ---- the null: a difference of nothing is nothing, and a copy at half level reads -6 dB ----
_x = np.random.default_rng(1).standard_normal(FS)
assert share(_x, _x, [0.1]) < -200 and abs(share(1.5 * _x, _x, [0.1]) - (-6.02)) < 0.01

def main():
    out = {"clips": {}}
    NB = "r11+hr=bs1"; S7.C7.AUDIO = C11.AUDIO; ph = C.phrase()
    def put(cid, x, label, kind, what, target): out["clips"][cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    def pair(prefix, m, label):
        ns, secs = S10.middle_run(70); xm = C11.any_piano(m, ns, secs); xp = C11.any_piano(m, ph)
        put(prefix + "-mid", xm, label, "midmf", "The middle, mf", -29); put(prefix + "-ph", xp, label, "alone", "The phrase", -23)
        return (ns, secs, xm), xp
    pair("td20", NB + "+kn=-20+vt=vbs1", "-20 dB")
    out["thump_20"] = S11C.thump(NB + "+kn=-20+vt=vbs1")
    out["askenfelt_20"] = S11C.askenfelt("+kn=-20")
    KB = NB + "+kn=-20"
    KL = [(KB, "Key noise off"), (KB + "+noise", "As now"), (KB + "+noise+noise6", "6 dB louder"), (KB + "+noise+noise12", "12 dB louder")]
    out["key_labels"] = KL; out["key"] = {}
    base = None
    for i, (m, label) in enumerate(KL):
        (ns, secs, xm), xp = pair("tk%d" % i, m + "+vt=vbs1", label)
        y = xm.sum(1)
        if base is None: base = y
        ons = [n[0] for n in ns]; offs = [n[0] + n[1] for n in ns]
        out["key"][m] = {"onset_db": share(y, base, ons) if i else None, "release_db": share(y, base, offs) if i else None,
                         "clicks_mid": S7.clicks_of(xm, ns), "clicks_phrase": S7.clicks_of(xp, ph)}
        print(label, out["key"][m], flush=True)
    json.dump(out, open(os.path.join(HERE, "thump11d.json"), "w"), indent=1, default=float)
    print("done", flush=True)

if __name__ == "__main__":
    main()
