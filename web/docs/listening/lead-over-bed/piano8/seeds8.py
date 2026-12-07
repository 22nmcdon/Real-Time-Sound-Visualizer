"""Is C3's bump the regions' or the phase draw's? Round 7's regions under three other draws: each key's L1 - max against
the base, A0 to B4. If the bump moves to other keys with the draw, it is the draw's accident.

    python3 web/docs/listening/lead-over-bed/piano8/seeds8.py      # seeds8.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano4"))
import common8 as C8, measures4 as M4, bass8 as B
SEEDS = [0x7f4a7c15, 0x1234567, 0x9e3779b9, 0x2545f491]   # the first is round 7's own: it must read as r8+regions does
KEYS = list(range(21, 72))
def l1(model, k): return M4.l1_less_max(C8.any_piano(model, [(0.0, 1.5, k, 80)], 1.5).sum(1), B.hz(k), B.B7.B_law(k))
base = {k: l1("r8", k) for k in KEYS}
out = {}
for s in SEEDS:
    out[str(s)] = {str(k): l1("r8+regions+seed=%d" % s, k) - base[k] for k in KEYS}
# the null: round 7's own seed must give round 7's regions exactly
assert all(abs(out[str(SEEDS[0])][str(k)] - (l1("r8+regions", k) - base[k])) < 1e-9 for k in (43, 48)), "the seed's null"
assert any(abs(out[str(SEEDS[1])][str(k)] - out[str(SEEDS[0])][str(k)]) > 3 for k in KEYS), "another draw must differ somewhere"
json.dump(out, open(os.path.join(HERE, "seeds8.json"), "w"), indent=1)
for s, d in out.items():
    top = sorted(d.items(), key=lambda kv: -abs(kv[1]))[:4]
    print(hex(int(s)), "C3 %+.0f G2 %+.0f" % (d["48"], d["43"]), "furthest:", [(int(k), round(v)) for k, v in top])
