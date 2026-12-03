"""Nought is today to the bit, under each of round 2's laws: the patched copy (which also counts notes for
(b)) at a knob of nought against the stock core, on the long phrase of each sound and the sine; and the
null, a ten-thousandth, which must differ.   -> round2/rest2.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import common as C, laws, long as LG

out = []
for law in ("calm", "swing"):
    for s in ("crossed", "pad", "fifths", "saw", "sine"):
        L = LG.script(s)
        stock = C.raw_bytes(L, "stock")
        r = {"law": law, "sound": s, "at_nought": C.raw_bytes(L, "proto", laws.LAWS[law](0)) == stock,
             "null_differs": C.raw_bytes(L, "proto", laws.LAWS[law](1e-4)) != stock}
        print(r, flush=True); out.append(r)
assert all(r["at_nought"] and r["null_differs"] for r in out)
json.dump(out, open(os.path.join(HERE, "rest2.json"), "w"), indent=0)
