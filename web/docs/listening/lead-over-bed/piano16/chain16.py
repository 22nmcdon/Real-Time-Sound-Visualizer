"""Round 16's fitting order (run once; each step's table or json is what the study reads): rung 4's loudness voicing, the brightness
anchored on it, the loudness voicing under the default brightness, and the anchor re-read on that voicing (round 15 found its anchor
drifting with the voicing it was found on: if the player's share has moved more than 0.3 dB, solve and fit once more)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common16 as C16, voice16 as V, anchor16 as AN
K2 = "r16+land=0+bucz=0+dxg=-30+bankpair+bankc=3"; K4 = K2 + "+tone=t16"
def main():
    if not os.path.exists(os.path.join(C16.TABLES, "vt_n4.txt")): print("n4", V.fit(K4, "n4"), flush=True)
    AN.main(K4 + "+vt=n4"); a = json.load(open(os.path.join(HERE, "anchor16.json")))
    b, w = a["positions"][2]; K5 = K4 + AN.tok(b, w); print("n5", V.fit(K5, "n5"), flush=True)
    got = AN.share(C16.any_piano(K5 + "+vt=n5", C16.C.phrase()))[0]; want = a["r14"]["want"]["player"][0]; drift = got - want
    log = {"first": a, "drift_after_fit": drift}
    if abs(drift) > 0.3:
        AN.main(K4 + "+vt=n5"); a = json.load(open(os.path.join(HERE, "anchor16.json"))); b, w = a["positions"][2]; K5 = K4 + AN.tok(b, w)
        print("n5 again", V.fit(K5, "n5"), flush=True); log["second"] = a
        log["drift_after_second"] = AN.share(C16.any_piano(K5 + "+vt=n5", C16.C.phrase()))[0] - want
    json.dump(log, open(os.path.join(HERE, "chain16.json"), "w"), indent=1); print(json.dumps({k: v for k, v in log.items() if k.startswith("drift")}))
if __name__ == "__main__": main()
