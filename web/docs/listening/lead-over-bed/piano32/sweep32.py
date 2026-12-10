"""Round 32's sweep: round 31's (piano31/sweep31.py, its rule as corrected by the ear), on the new base and with each of this round's
fixes, at both points, the paths measured again (both fixes change the board's path at the point).

    python3 web/docs/listening/lead-over-bed/piano32/sweep32.py            # sweep32.json, flags32.json
    python3 web/docs/listening/lead-over-bed/piano32/sweep32.py --flags
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(LOB, "piano31")); sys.path.insert(0, os.path.join(LOB, "piano30")); import sweep31 as S31, sweep30 as W
C5 = json.load(open(os.path.join(HERE, "c5fix32.json"))); A2 = json.load(open(os.path.join(HERE, "a2fix32.json")))
BASE = "24=2,28=2"
CONFIGS = {"player": [("base", BASE), ("C5 fix", C5["player"]["switches"]), ("A2 fix", A2["player"]["switches"])],
           "audience": [("base", BASE), ("C5 fix", BASE + ",32=3"), ("A2 fix", A2["audience"]["switches"])]}
def main():
    J = os.path.join(HERE, "sweep32.json"); con = json.load(open(os.path.join(LOB, "piano30", "sweep30.json")))["contacts"]["crossfaded"]["mf"]
    if "--flags" not in sys.argv:
        R = json.load(open(J)) if os.path.exists(J) else {"runs": {}}
        for pt, model in (("player", W.M.MODEL), ("audience", W.M.AUD)):
            for name, sw in CONFIGS[pt]:
                key = "%s|%s" % (pt, name)
                if key in R["runs"]: continue
                R["runs"][key] = S31.run(model, sw, True); json.dump(R, open(J, "w"), default=float); print(key, "done", flush=True)
    R = json.load(open(J)); out = {"configs": CONFIGS, "points": {}}
    for pt in ("player", "audience"):
        P = {}; base = None
        for name, sw in CONFIGS[pt]:
            mf = {int(k): v for k, v in R["runs"]["%s|%s" % (pt, name)].items()}; F = W.flag_all(S31.measures(mf, con)); fl = S31.flagged(F)
            P[name] = {"flags": F, "flagged": fl}
            if name == "base": base = fl
            pairs = lambda f: {(k, m[0], m[1]) for k, ms in f.items() for m in ms}
            P[name]["cleared"] = sorted(pairs(base) - pairs(fl)); P[name]["added"] = sorted(pairs(fl) - pairs(base))
            print(pt, "%-7s" % name, len(fl), "keys; cleared", P[name]["cleared"] if name != "base" else "", "added", P[name]["added"] if name != "base" else "", flush=True)
        out["points"][pt] = P
    json.dump(out, open(os.path.join(HERE, "flags32.json"), "w"), default=float)
if __name__ == "__main__": main()
