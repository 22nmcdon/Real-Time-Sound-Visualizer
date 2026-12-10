"""Round 32's measures: C5's knock with each candidate, by round 27's and 28's tables; and A2.

    python3 web/docs/listening/lead-over-bed/piano32/study32.py c5     # study32.json's "c5"
    python3 web/docs/listening/lead-over-bed/piano32/study32.py a2     # study32.json's "a2"

The base is everything accepted: the crossfaded hammer (24=2) and the dampers tapered to 1.5 s (28=2).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano30", "piano28", "piano27", "piano25"): sys.path.insert(0, os.path.join(LOB, d))
import sweep30 as W, measure27 as M, study28 as S
BASE = "24=2,28=2"; J = os.path.join(HERE, "study32.json"); FILL = ",19=8.174,20=515.09,21=9.798"
def tob(model, k, sw, solo):
    x = W.render(model, k, ("15=1," if solo else "") + sw, 70, 1.0).mean(1); lb = M.lowband(x, k); rd = M.read(x); return lb - rd["body"], lb, rd["body"]
def c5():
    V = [("base", BASE), ("unison along the bridge", BASE + ",31=1"), ("unison and across the bridge", BASE + ",31=2"), ("trim above the split", BASE + ",32=1"),
         ("trim above the split + round 28's fill", BASE + ",32=1" + FILL), ("round 28's fill (rung 2)", BASE + FILL)]
    out = {}
    for name, sw in V:
        r = {"switches": sw}
        for solo in (True, False):
            t = {M.nm(k): tob(M.MODEL, k, sw, solo) for k in range(69, 77)}
            r["thud_" + ("solo" if solo else "full")] = {k: v[0] for k, v in t.items()}
            if solo: r["thud_abs_solo"] = {k: v[1] for k, v in t.items()}
        r["ep"] = S.ep(M.MODEL, sw); r["loud"] = {M.nm(k): S.loud(S.note(M.MODEL, k, sw)) for k in range(69, 77)}
        r["trill"] = {p: S.trill(M.MODEL, sw, a, b)["mean |step|"] for p, (a, b) in (("B4-C5", (71, 72)), ("C5-D5", (72, 74)), ("C#5-D5", (73, 74)), ("C#5-C5", (73, 72)))}
        out[name] = r; ts = r["thud_solo"]
        print("%-40s thud/body solo: %s | EP C5 %.1f C#5 %.1f | loud C5 %.1f C#5 %.1f (B4 %.1f D5 %.1f) | trill %s" % (name, " ".join("%s %.1f" % kv for kv in ts.items()), r["ep"]["C5"], r["ep"]["C#5"], r["loud"]["C5"], r["loud"]["C#5"], r["loud"]["B4"], r["loud"]["D5"], {p: round(v, 1) for p, v in r["trill"].items()}), flush=True)
    return out
def main():
    R = json.load(open(J)) if os.path.exists(J) else {}
    R[sys.argv[1]] = {"c5": c5}[sys.argv[1]]() if sys.argv[1] == "c5" else a2()
    json.dump(R, open(J, "w"), indent=1, default=float)
def a2():
    """A2 (45) among F#2 to C3: the round-30 sweep's measures, the board from its place and its neighbours', the trims, the hammer."""
    out = {}; ks = range(42, 49)
    for k in ks:
        a = W.key_solo(M.MODEL, k, BASE, 70); b = W.key_full(M.MODEL, k, BASE, 70); c = W.key_path(M.MODEL, k, BASE, a["fp"])
        x = W.render(M.MODEL, k, "15=1," + BASE, 70, 1.0).mean(1); lb = M.lowband(x, k); rd = M.read(x)
        out[M.nm(k)] = {**a, **b, **c, "thud_abs_solo": lb, "body_solo": rd["body"]}
        r = out[M.nm(k)]; print(M.nm(k), "thud solo %.1f (abs %.1f, body %.1f) full %.1f onset %.1f loud %.1f bright %.2f board f0 %.0f/%.0f room %.0f/%.0f" % (r["thud_solo"], lb, rd["body"], r["thud_full"], r["onset"], r["loud"], r["bright"], r["board1_L"], r["board1_R"], r["room1_L"], r["room1_R"]), flush=True)
    return out
if __name__ == "__main__": main()
